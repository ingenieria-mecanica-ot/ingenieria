"""Arma los dos archivos de IDEA de la union central superior con cargas RISA V24, geometria del CAD y materiales IRAM.

Parte del modelo «UP S» de noviembre exportado a IOM con los materiales y las secciones cambiados (ups_mat.xml); el
original no se toca. Correcciones sobre lo importado:
  1. posiciones de barra del original (la importacion corre el origen de las cuatro diagonales de techo y Pratt);
  2. cinco cordones que la importacion pierde (Soldadura6 y Weld9 a Weld12);
  3. placas, bulones y extremos de tubo a las medidas de los STEP UA-2, UA-4 y NS-10a del 24 dic 2026;
  4. placa roscada en F-36 y edicion AISC 360-22 LRFD.
Uso: python armar_ups.py <carpeta de trabajo> <cargas_ups.json> <carpeta de salida>"""
import json, os, re, sys
import api, cordones

W, CARGAS, SAL = sys.argv[1:4]; VER = os.environ.get('IDEA_VERSION', 'V24')                        # rotulo de los archivos
X = 'xyz'
# extremo del tubo sobre su eje, desde el nudo X = +-119 mm (NS-10a: DBA 150.0, DPA 164.5, DVA 118.5)
INICIO = {'DBA': .150, 'DBB': .150, 'DPA': .1645, 'DPB': .1645, 'DVA': .1185, 'DVB': .1185}
PLANOS = {'DBA': (8, 10), 'DBB': (13, 15), 'DVA': (18, 20), 'DVB': (23, 25), 'DPA': (28, 30), 'DPB': (33, 35)}
# por placa y eje global: (min hoy, max hoy, min CAD, max CAD) en mm
S = lambda a, b, c, d: (a / 1e3, b / 1e3, c / 1e3, d / 1e3)
MED = {
    'SP1': {2: S(-800, -60, -810, -70)}, 'SP2': {2: S(-800, -60, -810, -70)}, 'SP3': {2: S(-800, -60, -810, -70)},
    'LATA': {0: S(78.5, 368.5, 69, 369)}, 'LATB': {0: S(-368.5, -78.5, -369, -69)},
    'RIGA': {0: S(340.8, 347.2, 315.8, 322.2), 2: S(-49, 49, -47, 47)}, 'RIGB': {0: S(-347.2, -340.8, -322.2, -315.8), 2: S(-49, 49, -47, 47)}}
# La chapa R-ALA (LATA, LATB) queda 5,2 mm mas adentro que en el CAD (Y 54,8-61,2 en vez de 60-66,4), como en el modelo de
# noviembre: en el CAD el cordon es de esquina entre su canto y el borde del ala, y con las laminas de IDEA en esa posicion
# la chapa queda suelta (singularidad). Con ella se corren R-ALA/G5 y el nervio del riel.


def mapear(q, med):
    """Lleva la placa (origen y contorno, ejes locales paralelos a los globales) de las medidas viejas a las del CAD."""
    cs = q['positioning']['coordinateSystem']; f = {i: (lambda v, m=m: m[2] + (v - m[0]) * (m[3] - m[2]) / (m[1] - m[0])) for i, m in med.items()}
    O = [cs['origin'][c] for c in X]; N = [f[i](O[i]) if i in f else O[i] for i in range(3)]
    ej = []
    for a in ('xAxis', 'yAxis'):
        v = [cs[a][c] for c in X]; i = max(range(3), key=lambda k: abs(v[k])); assert abs(v[i]) > .9999, (q['name'], a, v)
        ej.append((i, 1 if v[i] > 0 else -1))
    def loc(k, v):
        i, s = ej[k]
        return s * ((f[i](O[i] + s * v) if i in f else O[i] + s * v) - N[i])
    t = q['polygonData'].split(); o = []; j = 0
    while j < len(t):
        n = {'M': 0, 'L': 0, 'A': 5, 'Z': None}[t[j]]; o.append(t[j]); j += 1
        if n is None: continue
        o += t[j:j + n]; j += n; o += [repr(round(loc(0, float(t[j])), 7)), repr(round(loc(1, float(t[j + 1])), 7))]; j += 2
    q['polygonData'] = ' '.join(o)
    for c, v in zip(X, N): cs['origin'][c] = v


def poner(C, kind, q, metodo='PUT'):
    r = api.req(metodo, f'{C}/operations/{kind}', q)
    if not r['addedWithoutIssues']: print('AVISO', kind, q.get('name'), str(r['issues'])[:300])
    return r


def modelo():
    pid = api.importar(os.path.join(W, 'ups_mat.xml')); P = f'/projects/{pid}'
    pr = api.req('GET', P)['projectInfo']; pr['steelEdition'] = 'AISC_360_22_LRFD'; api.req('PUT', P, pr)
    C = f"{P}/connections/{api.req('GET', P + '/connections')[0]['id']}"
    orig, _ = json.load(open(os.path.join(W, 'miembros.json')))
    for m in orig:
        if m['name'] not in ('LA', 'LB'): api.req('PUT', C + '/members', m)
    for q in api.req('GET', C + '/operations/work-plane'):
        for b, ids in PLANOS.items():
            if q['id'] in ids:
                m = next(m for m in orig if m['name'] == b); d = [m['position']['axisX'][c] for c in X]; n0 = [q['normalVector'][c] for c in X]
                s = 1 if ids.index(q['id']) else -1
                for i, c in enumerate(X):
                    q['origin'][c] = (.119 * (1 if b[-1] == 'A' else -1) if i == 0 else 0) + d[i] * INICIO[b]; q['normalVector'][c] = s * d[i]
                poner(C, 'work-plane', q)
    for q in api.req('GET', C + '/operations/cut'):                         # segundo corte importado: 20 mm mas corto que el CAD
        if q['cutBy'].get('operationId') in {v[1] for v in PLANOS.values()}: q['active'] = False; poner(C, 'cut', q)
    acero = {m['name']: m['id'] for m in api.req('GET', P + '/materials/steel')}; print(acero)
    for q in api.req('GET', C + '/operations/stiffening-plate'):
        if q['name'] in MED: mapear(q, MED[q['name']])
        elif q['name'] == 'SP7': q['materialId'] = next(v for k, v in acero.items() if k.startswith('F-36'))
        else: continue
        poner(C, 'stiffening-plate', q)
    for q in api.req('GET', C + '/operations/bolt-grid'):
        if q['name'] == 'Bolts 1': assert len(q['geometry']['userPositions']) == 20; q['coordinateSystem']['origin']['z'] -= .010; poner(C, 'bolt-grid', q)
    ops = {o['name']: o['id'] for o in api.req('GET', C + '/operations')}
    nom = json.load(open(os.path.join(W, 'ops_nombre.json'))); mw = api.req('GET', P + '/materials/welding')[0]['id']
    for q in json.load(open(os.path.join(W, 'soldaduras_orig.json'))):
        q.pop('id'); q['weld']['materialId'] = mw; q['active'] = True
        for f in ('firstMemberOrPlate', 'secondMemberOrPlate'):
            if q[f].get('operationId'): q[f]['operationId'] = ops[nom[str(q[f]['operationId'])]]
        if q['name'] in ops: q['id'] = ops[q['name']]                    # la importacion deja Weld10 y Weld12 sin borde definido
        poner(C, 'weld', q, 'PUT' if q['name'] in ops else 'POST')
    return pid, C


def cargar(C, momentos):
    M = {m['id']: m for m in api.req('GET', C + '/members')}; pos = {}
    for l in api.req('GET', C + '/load-effects')[0]['memberLoadings']: pos[l['memberId']] = l['position']
    api.req('DELETE', C + '/load-effects', raw=True); n = 0
    cruz = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    for q in json.load(open(CARGAS, encoding='utf-8')):
        if q['solo_M'] and not momentos: continue
        L = []
        for i, m in M.items():
            b = q['barras'][m['name']]; F = b['F']; p = m['position']; nudo = [.119 if m['name'][-1] == 'A' else -.119, 0, 0]
            r = [nudo[k] - p['origin'][c] for k, c in enumerate(X)]                                   # del origen de la barra al nudo
            T = [u + v for u, v in zip(b['M'], cruz(r, F))]
            if b['diagonal'] and not momentos: T = [0, 0, 0]                                           # D-107
            ej = [[p[a][c] for c in X] for a in ('axisX', 'axisY', 'axisZ')]; e = lambda v: [round(sum(x * y for x, y in zip(v, u)), 2) for u in ej]
            L.append(dict(memberId=i, position=pos[i], sectionLoad=dict(zip(('n', 'vy', 'vz', 'mx', 'my', 'mz'), e(F) + e(T)))))
        api.req('POST', C + '/load-effects', dict(name=q['nombre'], active=True, isPercentage=False, memberLoadings=L)); n += 1
    return n


if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True)
    for mom, suf in ((False, 'sin momentos en diagonales (D-107)'), (True, 'con momentos de RISA')):
        pid, C = modelo(); n = cargar(C, mom); f = os.path.join(SAL, f'Union central superior - {VER} - {suf}.ideaCon')
        print('   catetos', cordones.aplicar(f'/projects/{pid}', C)); api.guardar(pid, f); print(n, 'casos ->', f); api.cerrar(pid)
