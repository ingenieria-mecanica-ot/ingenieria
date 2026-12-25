"""Arma desde cero los modelos de IDEA StatiCa de los nudos del carro con los datos de spec_carro.py.
Los materiales IRAM y el tubo 80x80 salen de un modelo del puente ya armado (la API no crea materiales propios). Cada modelo se hace en dos pasos: barras y un caso de prueba por la API;
exportar a IOM, poner ahi todos los casos (la API descuenta de un cupo por operacion) e importar; despues placas, cortes y cordones.
Uso: python armar_carro.py <carpeta de trabajo> <carpeta de datos> <carpeta de salida> <NC-xx> [...]"""
import json, os, re, sys
W, DAT, SAL = sys.argv[1:4]; QUIEN = sys.argv[4:]; sys.argv = [sys.argv[0], W, os.path.join(DAT, 'cargas'), SAL]
import servicio; servicio.arrancar()
import api, armar, bridas
X = 'xyz'; DONANTE = os.path.join(W, 'V23n', 'Extremo superior - V23.ideaCon'); PL = json.load(open(os.path.join(W, 'plantillas_ops.json')))
e = lambda v: dict(zip(X, v)); cruz = armar.cruz


def barra(w, sec, primera):
    x, y = w['x'], w['y']; z = cruz(x, y)
    return dict(name=w['barra'], crossSectionId=sec[w['B']], isContinuous=w['continua'], connectedBy='begin', mirrorY=False, mirrorZ=False, isBearing=primera, active=True,
                position=dict(definedBy='lcs', origin=e(w['origen']), axisX=e(x), axisY=e(y), axisZ=e(z), betaDirection=0., gamaPitch=0., alphaRotation=0., offsetEx=0., offsetEy=0., offsetEz=0., align='none'), model=dict(modelTypeEnum='loadedInXYZ', forcesIn='node', x=0.))


def poner(C, kind, q):
    r = api.req('POST', f'{C}/operations/{kind}', q)
    if not r['addedWithoutIssues']: print('   AVISO', kind, q.get('name'), str(r['issues'])[:200])
    return r['operation']['id']


def corte(C, nombre, barra, por, cateto=0, **k):
    q = json.loads(json.dumps(PL['cut'][0])); q.pop('id'); wd = dict(q['websWeld'], size=cateto / 1e3, type='filletFront'); q.update(name=nombre, member=dict(kind='member', memberId=barra), cutBy=por, websWeld=wd, flangesWeld=dict(wd), **k)
    return poner(C, 'cut', q)


def hacer(nc):
    g = json.load(open(os.path.join(DAT, nc + '.json'), encoding='utf-8')); casos = json.load(open(os.path.join(DAT, 'cargas', nc + '.json'), encoding='utf-8'))
    ms = sorted(g['miembros'], key=lambda w: ('contra' in w) + 2 * ('punta' in w))                      # primero la que pasa, despues las que apoyan, al final las diagonales
    pid = api.abrir(DONANTE); P = f'/projects/{pid}'; viejas = [c['id'] for c in api.req('GET', P + '/connections')]
    q = next(c for c in api.req('GET', P + '/materials/cross-sections') if c['name'].startswith('50x50')); d = json.loads(json.dumps(q['definition'])); d['dimensions'][2]['value'] = d['dimensions'][3]['value'] = .93 * .0032
    s50 = api.req('POST', P + '/materials/cross-sections/parametric', dict(d, name='50x50x3.2 (t dis. 2.98)')); sec = {50: s50['id'], 80: next(c['id'] for c in api.req('GET', P + '/materials/cross-sections') if c['name'].startswith('80x80'))}
    k = api.req('POST', P + '/connections', dict(name=nc)); C = f"{P}/connections/{k['id']}"; [api.req('DELETE', f'{P}/connections/{v}', raw=True) for v in viejas]
    for i, w in enumerate(ms): api.req('POST', C + '/members', barra(w, sec, i == 0))
    M = {m['name']: m for m in api.req('GET', C + '/members')}; cero = dict(n=1000., vy=0., vz=0., mx=0., my=0., mz=0.)
    api.req('POST', C + '/load-effects', dict(name='prueba', active=True, isPercentage=False, memberLoadings=[dict(memberId=M[w['barra']]['id'], position=x[0], sectionLoad=cero) for w in ms for x in w['ends']]))
    t = api.req('GET', C + '/export-iom', raw=True).decode('utf-8-sig'); api.cerrar(pid)
    b = open(os.path.join(W, 'iom', 'Extremo superior_mat.xml'), encoding='utf-8').read(); mats = re.findall(r'<MatSteel xsi:type.*?</MatSteel>', b, re.S); u = re.findall(r'<MatSteel xsi:type.*?</MatSteel>', t, re.S)
    hay = {re.search('<Name>(.*?)<', m)[1] for m in u}; t = t.replace(u[-1], u[-1] + ''.join(re.sub(r'<Id>\d+</Id>', f'<Id>{80 + i}</Id>', m, count=1) for i, m in enumerate(mats) if re.search('<Name>(.*?)<', m)[1] not in hay), 1)      # F-24 y F-36 para las placas
    t, espera = armar.cargas_iom(t, list(M.values()), casos); f = os.path.join(W, 'iom', nc + '_carro.xml'); open(f, 'w', encoding='utf-8').write(t)
    pid = api.importar(f); P = f'/projects/{pid}'; pr = api.req('GET', P)['projectInfo']; pr['steelEdition'] = 'AISC_360_22_LRFD'; api.req('PUT', P, pr)
    C = f"{P}/connections/{api.req('GET', P + '/connections')[0]['id']}"; I = {m['name']: m for m in api.req('GET', C + '/members')}; av = []
    def lejos(m, i):                                                       # de una barra continua la API da el origen en su punta: se compara solo a traves del eje
        d = [m['position']['origin'][c] - i['position']['origin'][c] for c in X]; u = [m['position']['axisX'][c] for c in X]; s = sum(p * q for p, q in zip(d, u)) if m['isContinuous'] else 0
        return max([abs(p - s * q) for p, q in zip(d, u)] + [abs(m['position'][a][c] - i['position'][a][c]) for a in ('axisX', 'axisY') for c in X]) + (m['isContinuous'] != i['isContinuous'])
    for n, m in M.items():
        if lejos(m, I[n]) > 1e-5: I[n].update(position=m['position'], isContinuous=m['isContinuous'], connectedBy='begin'); api.req('PUT', C + '/members', I[n]); av.append(n)
    I = {m['name']: m for m in api.req('GET', C + '/members')}; assert max(lejos(M[n], I[n]) for n in M) < 1e-5, 'barras mal puestas'
    le = api.req('GET', C + '/load-effects?isPercentage=false'); nom = {m['id']: n for n, m in I.items()}; peor = 0
    for i, l in enumerate(le):
        for q in l['memberLoadings']: peor = max(peor, max(abs(a - b) for a, b in zip([q['sectionLoad'][c] for c in ('n', 'vy', 'vz', 'mx', 'my', 'mz')], espera[nom[q['memberId']], q['position']][i])))
    ac = {m['name']: m['id'] for m in api.req('GET', P + '/materials/steel')}; mw = (api.req('GET', P + '/materials/welding') or [api.req('POST', P + '/materials/welding', dict(mprlName='E70xx'))])[0]['id']; F24 = next(v for n, v in ac.items() if n.startswith('F-24'))
    pch = json.loads(json.dumps(next(q for q in PL['stiffening-plate'] if q['name'] == 'GUSS4'))); pch['materialId'] = F24; pco = json.loads(json.dumps(PL['weld'][0])); pco['weld']['materialId'] = mw; PL['cut'][0]['websWeld'].pop('materialId', None); bridas.ids.clear()
    for w in ms:
        if 'contra' in w: corte(C, f"Corte {w['barra']}", I[w['barra']]['id'], dict(kind='member', memberId=I[w['contra']]['id']), w['filete'], cuttingMethod='boundingBox', extendMember=False)
    pid_ch = {}
    for c in g['chapas']:
        pid_ch[c['ranura']] = i = bridas.chapa(C, f"{c['nombre']} {c['ranura']}", c['V'], c['t'], pch), c
        for b, h, L in c['apoyos']: bridas.cordon(C, f"W {c['nombre']} {c['ranura']}/{b}", i[0], ('m', I[b]['id']), h, pco)
    for w in ms:
        if 'punta' not in w: continue
        q = json.loads(json.dumps(PL['work-plane'][0])); q.pop('id'); q['name'] = f"Plano {w['barra']}"; q['origin'] = dict(e([v * w['punta'] for v in w['x']]), id=0); q['normalVector'] = e(w['x']); wp = poner(C, 'work-plane', q)
        corte(C, f"Punta {w['barra']}", I[w['barra']]['id'], dict(kind='workPlane', operationId=wp), cuttingMethod='boundingBox', extendMember=True)
        i, c = pid_ch[w['barra']]; corte(C, f"Ranura {w['barra']}", I[w['barra']]['id'], dict(kind='plateOfOperation', operationId=i, plateSubIndex=1), c['filete'], cuttingMethod='surface', extendMember=False)
    os.makedirs(SAL, exist_ok=True); L = bridas.largos(C, list(bridas.ids)); api.guardar(pid, os.path.join(SAL, nc + ' - V15.ideaCon'))
    print(nc, '|', len(le), 'de', len(casos), 'casos, dif. de carga', round(peor, 2), '| corregidas', av, '|', armar.resumen(C))
    for c in g['chapas']:
        for b, h, l in c['apoyos']:
            x = L.get(f"W {c['nombre']} {c['ranura']}/{b}", 0) * 1e3
            if abs(x - l) > 12: print('   LARGO', c['nombre'], b, 'cordon', round(x, 1), 'STEP', l)
    api.cerrar(pid)


for n in QUIEN:
    try: hacer(n)
    except Exception as x: print(n, 'ERROR', type(x).__name__, str(x)[:400])
    sys.stdout.flush()
