"""Arma un .ideaCon por union a partir del modelo de noviembre exportado a IOM: materiales IRAM (materiales_iom.py) y cargas
de RISA (cargas_nudos.py) escritas dentro del IOM, para no gastar una llamada de la API por caso.

Signos (medidos sobre 13 modelos exportados): la API da la fuerza y el momento que el resto de la barra aplica sobre la union,
en ejes de la barra. En el IOM las mismas magnitudes son esfuerzos internos: extremo End (+N -Qy -Qz +Mx -My +Mz), Begin al reves.
Uso: python armar.py <carpeta de trabajo> <carpeta con las cargas .json> <carpeta de salida> [modelo ...]"""
import json, os, re, subprocess, sys
import servicio; servicio.arrancar()
import api, ajustar_cad, bridas, cordones

W, CAR, SAL = sys.argv[1:4]
VER = os.environ.get('IDEA_VERSION', 'V24')                        # rotulo de los archivos: V24, V24 con momentos...
AQUI = os.path.dirname(os.path.abspath(__file__)); X = 'xyz'
F36 = {'BLT + BS': ['SP1', 'SP3'], 'Base refuerzo': ['SP1'], 'UP I': []}
CAD = {'Nudo 1': 'NS-2', 'Nudo 2': 'NS-1', 'Extremo superior': 'NS-7b', 'Extremo superior con refuerzo': 'NS-7a', 'Punta del voladizo': 'NS-9', 'Base refuerzo': 'UA-7', 'BLT + BS': 'BLT', 'UP I': 'UP-I'}
INICIO = {'UP I': {b + l: (d, s * .119) for b, d in (('DP', 164.5), ('DB', 156.0), ('DV', 114.0)) for l, s in (('A', 1), ('B', -1))}}      # NS-10b
SG = (1, -1, -1, 1, -1, 1); CMP = ('N', 'Qy', 'Qz', 'Mx', 'My', 'Mz')
cruz = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def locales(m, b, nudo=(0, 0, 0)):
    """(n, vy, vz, mx, my, mz) de la API para la barra m del modelo con la accion global b sobre el nudo."""
    p = m['position']; r = [nudo[k] - p['origin'][c] for k, c in enumerate(X)]; F = b['F']; T = b['M']
    if m['isContinuous']: s = sum(u * p['axisX'][c] for u, c in zip(r, X)); r = [u - s * p['axisX'][c] for u, c in zip(r, X)]      # la API da el origen en la punta: solo vale el corrimiento transversal
    if any(T) or m['isContinuous']: T = [u + v for u, v in zip(T, cruz(r, F))]
    ej = [[p[a][c] for c in X] for a in ('axisX', 'axisY', 'axisZ')]
    return [sum(x * y for x, y in zip(v, u)) for v in (F, T) for u in ej]


def seccion(pos, casos):
    s = ''.join('<SectionResultBase xsi:type="ResultOfInternalForces"><Loading><LoadingType>LoadCase</LoadingType><Id>%d</Id><Items><ResultOfLoadingItem>'
                '<Coefficient>1</Coefficient></ResultOfLoadingItem></Items></Loading>%s</SectionResultBase>' % (i + 1, ''.join(f'<{k}>{v:.2f}</{k}>' for k, v in zip(CMP, c))) for i, c in enumerate(casos))
    return f'<ResultBase xsi:type="ResultOnSection"><AbsoluteRelative>Relative</AbsoluteRelative><Position>{pos}</Position><Results>{s}</Results></ResultBase>'


def cargas_iom(t, miembros, casos):
    ids = {n: i for i, n in re.findall(r'<Member1D>\s*<Id>(\d+)</Id>\s*<Name>(.*?)</Name>', t)}; espera = {}
    lc = re.search(r'<LoadCase>\s*(<LoadCase>.*?</LoadCase>)', t, re.S)[1]
    t = re.sub(r'(<LoadCase>\s*)<LoadCase>.*</LoadCase>(\s*</LoadCase>)', lambda q: q[1] + ''.join(re.sub(r'<Name>.*?</Name>', f"<Name>{c['nombre']}</Name>", re.sub(r'<Id>\d+</Id>', f'<Id>{i + 1}</Id>', lc, count=1), count=1) for i, c in enumerate(casos)) + q[2], t, count=1, flags=re.S)
    bl = ''
    for m in miembros:
        v = {}
        for ex in ('Begin', 'End'):
            L = []
            for c in casos:
                b = [b for b in c['barras'] if b['barra'] == m['name'] and b['extremo'] == ex]
                L.append(locales(m, b[0], (b[0].get('xn', 0), 0, 0)) if b else [0] * 6)
            v[ex] = [[(s if ex == 'End' else -s) * q for s, q in zip(SG, l)] for l in L]; espera[m['name'], ex] = L
        ps = (('0.4999999', 'Begin'), ('0.5000001', 'End')) if m['isContinuous'] else (('0', 'End'), ('1', 'End'))
        bl += f"<ResultOnMember><Member><MemberType>Member1D</MemberType><Id>{ids[m['name']]}</Id></Member><ResultType>InternalForces</ResultType><LocalSystemType>Principle</LocalSystemType><Results>" + ''.join(seccion(p, v[e]) for p, e in ps) + '</Results></ResultOnMember>'
    t, n = re.subn(r'<ResultOnMember>.*</ResultOnMember>', lambda q: bl, t, count=1, flags=re.S); assert n == 1, 'el IOM no trae resultados'
    return t, espera


def resumen(C):
    d = json.loads(api.req('GET', C + '/export-iom-connection-data', raw=True, hdr={'Accept': 'application/json'}))
    q = {'soldaduras': len(d.get('welds') or []), 'grupos de bulones': len(d.get('boltGrids') or [])}
    hay = set(re.findall(r'<WeldData>.*?<Name>(.*?)</Name>', api.req('GET', C + '/export-iom', raw=True).decode('utf-8-sig'), re.S))
    q['RECORTES CON CATETO 0'] = [c['name'] for c in api.req('GET', C + '/operations/cut') if c['active'] and (c.get('websWeld') or {}).get('type') not in (None, 'noWeld') and not c['websWeld']['size'] and c['cutBy']['kind'] != 'workPlane']
    q['CORDONES SIN MATERIAL'] = [w['name'] for w in api.req('GET', C + '/operations/weld') if w['active'] and w['name'] not in hay]
    q['placas'] = {p['name']: round(p['thickness'] * 1e3, 2) for p in d.get('plates') or []}; q['barras'] = len(d.get('beams') or [])
    return q


# modelo sin cargas ni resultados en su IOM: se usa otro de igual forma y se le cambia el perfil
GEMELO = {'Cruce transversal C50': ('Cruce vertical C80', 'Cruce horizontal C50')}


def reponer(C, P, D, nombre):
    """Vuelve a poner los cordones que la importacion pierde o deja sin borde, tomados del modelo original."""
    ops = {o['name']: o['id'] for o in api.req('GET', C + '/operations')}; nom = {o['id']: o['name'] for o in D['ops']}; mw = api.req('GET', P + '/materials/welding')[0]['id']
    mi = {m['name']: m['id'] for m in api.req('GET', C + '/members')}; mo = {m['id']: m['name'] for m in D['m']}
    hay = set(re.findall(r'<WeldData>.*?<Name>(.*?)</Name>', api.req('GET', C + '/export-iom', raw=True).decode('utf-8-sig'), re.S))
    for q in D['weld']:
        if q['name'] in hay: continue
        q = json.loads(json.dumps(q)); q.pop('id'); q['weld']['materialId'] = mw
        for f in ('firstMemberOrPlate', 'secondMemberOrPlate'):
            if q[f].get('operationId'): q[f]['operationId'] = ops[nom[q[f]['operationId']]]
            if q[f].get('memberId'): q[f]['memberId'] = mi[mo[q[f]['memberId']]]
        if q['name'] in ops: q['id'] = ops[q['name']]
        r = api.req('PUT' if 'id' in q else 'POST', C + '/operations/weld', q); print('   repuesto', q['name'], q['weld']['size'], r['addedWithoutIssues'], str(r['issues'])[:150] if r['issues'] else '')


def enderezar(miembros, casos):
    """El refuerzo R lleva solo axil (D-124): su eje es la direccion de esa fuerza en RISA, que es la del CAD. En los modelos de origen estaba girado 3 grados y el axil dejaba corte."""
    for m in miembros:
        if m['name'] != 'R': continue
        F = max((b['F'] for c in casos for b in c['barras'] if b['barra'] == 'R'), key=lambda f: sum(v * v for v in f)); n = sum(v * v for v in F) ** .5; p = m['position']
        u = [v / n for v in F]; s = 1 if sum(a * p['axisX'][c] for a, c in zip(u, X)) > 0 else -1; u = [s * v for v in u]; z = cruz(u, [p['axisY'][c] for c in X]); n = sum(v * v for v in z) ** .5; z = [v / n for v in z]
        for a, v in (('axisX', u), ('axisZ', z), ('axisY', cruz(z, u))): p[a] = dict(zip(X, v))
        return m


def restituir(C, orig, nombre):
    """La importacion convierte barras pasantes en barras de un solo lado con el origen en la punta. Las devuelve a como estan en el modelo de origen y pone la testera, no el refuerzo, como barra de apoyo."""
    n = 0
    for k in api.req('GET', C + '/members'):
        o = next(m for m in orig if m['name'] == k['name'])
        if o['isContinuous'] == k['isContinuous']: continue
        a = sum(o['position']['origin'][c] * o['position']['axisX'][c] for c in X); k['position']['origin'].update({c: a * o['position']['axisX'][c] for c in X}) if k['name'] == 'R' or o['isContinuous'] else None
        k['isContinuous'] = o['isContinuous']; k['connectedBy'] = o['connectedBy']; api.req('PUT', C + '/members', k); n += 1
    ms = {m['name']: m for m in api.req('GET', C + '/members')}
    for m in orig: assert ms[m['name']]['isContinuous'] == m['isContinuous'], m['name']
    if nombre == 'Base refuerzo': api.req('PUT', C + f"/members/{ms['Testera']['id']}/set-bearing-member")
    return n


def hacer(nombre):
    base, perf = GEMELO.get(nombre, (nombre, None)); ent = os.path.join(W, 'iom', base + '__1.xml')
    if perf:
        cs = r'(<CrossSection xsi:type.*?<Id>)(\d+)(</Id>.*?</CrossSection>)'; t = open(ent, encoding='utf-8-sig').read()
        a = re.findall(cs, t, re.S); b = re.findall(cs, open(os.path.join(W, 'iom', perf + '__1.xml'), encoding='utf-8-sig').read(), re.S); assert len(a) == len(b) == 1
        t = t.replace(''.join(a[0]), b[0][0] + a[0][1] + b[0][2]); ent = os.path.join(W, 'iom', nombre + '_gem.xml'); open(ent, 'w', encoding='utf-8').write(t)
    D = json.load(open(os.path.join(W, 'origen.json')))[base + '__1']; casos = json.load(open(os.path.join(CAR, nombre + '.json'), encoding='utf-8'))
    eje = enderezar(D['m'], casos)
    sal = os.path.join(W, 'iom', nombre + '_mat.xml')
    subprocess.run([sys.executable, os.path.join(AQUI, 'materiales_iom.py'), ent, sal, *F36.get(nombre, [])], check=True)
    t, espera = cargas_iom(open(sal, encoding='utf-8-sig').read(), D['m'], casos); open(sal, 'w', encoding='utf-8').write(t)
    pid = api.importar(sal); P = f'/projects/{pid}'; pr = api.req('GET', P)['projectInfo']; pr['steelEdition'] = 'AISC_360_22_LRFD'; api.req('PUT', P, pr)
    C = f"{P}/connections/{api.req('GET', P + '/connections')[0]['id']}"; M = {m['name']: m for m in api.req('GET', C + '/members')}; av = []
    for m in D['m']:
        k = M[m['name']]; dif = max(abs(m['position'][a][c] - k['position'][a][c]) for a in ('origin', 'axisX', 'axisZ') for c in X)
        if dif > 1e-4: av.append(f"{m['name']} corrida {dif * 1e3:.1f}"); 
    ops = {o['name'] for o in api.req('GET', C + '/operations')}; falt = [o['name'] for o in D['ops'] if o['name'] not in ops]
    if eje:
        k = M[eje['name']]; av.append(f"{eje['name']} girada {max(abs(k['position']['axisX'][c] - eje['position']['axisX'][c]) for c in X):.4f}"); k['position'].update({a: eje['position'][a] for a in ('axisX', 'axisY', 'axisZ')}); api.req('PUT', C + '/members', k)
        q = next(m for m in api.req('GET', C + '/members') if m['id'] == k['id']); assert max(abs(q['position'][a][c] - eje['position'][a][c]) for a in ('axisX', 'axisZ') for c in X) < 1e-4, 'la barra no giro'
    av.append(f"{restituir(C, D['m'], nombre)} barras restituidas")
    le = api.req('GET', C + '/load-effects?isPercentage=false'); peor = 0; nom = {m['id']: n for n, m in M.items()}
    for i, l in enumerate(le):
        for q in l['memberLoadings']:
            peor = max(peor, max(abs(a - b) for a, b in zip([q['sectionLoad'][c] for c in ('n', 'vy', 'vz', 'mx', 'my', 'mz')], espera[nom[q['memberId']], q['position']][i])))
    bridas.antes(C, nombre)
    if nombre in CAD: print('   CAD', *ajustar_cad.ajustar(C, os.path.join(AQUI, 'cad', CAD[nombre] + '.json'), inicio=INICIO.get(nombre), rala=nombre in ('Nudo 2', 'Extremo superior', 'Extremo superior con refuerzo')), sep='\n     ')
    reponer(C, P, D, nombre); bridas.despues(C, nombre); print('   catetos', cordones.aplicar(P, C)); os.makedirs(SAL, exist_ok=True); api.guardar(pid, os.path.join(SAL, f'{nombre} - {VER}.ideaCon'))
    print(nombre, '|', len(le), 'de', len(casos), 'casos, dif. de carga', round(peor, 2), '|', av, '| faltan', falt, '| ops', len(ops), 'de', len(D['ops']), resumen(C)); api.cerrar(pid)


if __name__ == '__main__':
    for n in sys.argv[4:]:
        try: hacer(n)
        except Exception as e: print(n, 'ERROR', type(e).__name__, str(e)[:300])
