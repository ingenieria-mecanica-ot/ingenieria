"""Detalles de las bridas del puente a la testera que el modelo de noviembre no trae o trae con otra medida: posicion de los bulones,
espesor de la chapa de la cruz vertical, nervios y catetos. Medidas: CAD (cad/BLT.json), memorias UA-5, UA-6, UA-7, NS-8 y D-132, D-136."""
import json, os, re
import api, ajustar_cad

AQUI = os.path.dirname(os.path.abspath(__file__)); X = 'xyz'
MOD = lambda p: (-p[0] / 1e3, -p[2] / 1e3, p[1] / 1e3)                  # ejes del CAD (nudo NS-8) -> ejes del modelo
sub = lambda a, b: [i - j for i, j in zip(a, b)]
dot = lambda a, b: sum(i * j for i, j in zip(a, b))


def unidad(v): n = dot(v, v) ** .5; return [i / n for i in v]


def antes(C, nombre):
    if nombre != 'BLT + BS': return
    for q in api.req('GET', C + '/operations/stiffening-plate'):
        if q['name'] == 'GUSS4': q['thickness'] = .0127; api.req('PUT', C + '/operations/stiffening-plate', q)
    for q in api.req('GET', C + '/operations/bolt-grid'):                 # UA-5: centro del grupo 12,5 mm sobre el eje del larguero
        P = {'Bolts 1': (95, 72.5), 'Bolts 2': (46.27, 107.5)}.get(q['name'])
        if not P: continue
        q['geometry']['userPositions'] = [dict(x=s * P[0] / 1e3, y=(12.5 + u * P[1]) / 1e3, gridIndex=0) for u in (-1, 1) for s in (-1, 1)]
        r = api.req('PUT', C + '/operations/bolt-grid', q); print('   ', q['name'], 'a las posiciones de UA-5', r['addedWithoutIssues'], r['issues'] or '')


def chapa(C, nombre, V, t, plantilla):
    """Chapa plana nueva de contorno V (m, ejes del modelo, en el plano medio)."""
    x = unidad(sub(V[1], V[0])); w = sub(V[2], V[0]); y = unidad([a - dot(w, x) * b for a, b in zip(w, x)]); z = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]
    q = json.loads(json.dumps(plantilla)); q.pop('id'); q['name'] = nombre; q['thickness'] = t; e = lambda v: dict(zip(X, v))
    q['polygonData'] = 'M ' + ' L '.join(f'{dot(sub(v, V[0]), x):.7f} {dot(sub(v, V[0]), y):.7f}' for v in V) + ' Z'
    q['positioning']['coordinateSystem'] = dict(origin=dict(e(V[0]), id=0), xAxis=e(x), yAxis=e(y), zAxis=e(z))
    r = api.req('POST', C + '/operations/stiffening-plate', q); print('   ', nombre, r['addedWithoutIssues'], r['issues'] or ''); return r['operation']['id']


def cordon(C, nombre, a, contra, cateto, plantilla):
    """Filete doble del borde de la chapa a contra la chapa ('o', id) o contra la pared de la barra ('m', id) que toque."""
    for cara in ([1] if contra[0] == 'o' else [0, 1, 2, 3, 4]):
        q = json.loads(json.dumps(plantilla)); q.pop('id', None); q['name'] = nombre; q['placement'] = 'edgeToSurface'; q['firstMemberOrPlate'] = dict(operationId=a, plateSubIndex=1); q['firstPlateEdgeIndex'] = [1]
        q['secondMemberOrPlate'] = dict(operationId=contra[1], plateSubIndex=1) if contra[0] == 'o' else dict(memberId=contra[1], plateSubIndex=cara)
        q['weld'].update(size=cateto / 1e3 * api.GARG, type='doubleFillet')
        if ids.get(nombre): q['id'] = ids[nombre]
        r = api.req('PUT' if 'id' in q else 'POST', C + '/operations/weld', q); ids[nombre] = r['operation']['id']
        if r['addedWithoutIssues']: print('   ', nombre, 'cara', cara, 'ok'); return
    print('   ', nombre, 'SIN CORDON', r['issues'])


ids = {}


def largos(C, nombres):
    t = api.req('GET', C + '/export-iom', raw=True).decode('utf-8-sig'); L = {}
    for w in re.findall(r'<WeldData>.*?</WeldData>', t, re.S):
        n = re.search('<Name>(.*?)</Name>', w); p = [[float(c) for c in q] for q in re.findall(r'<X>(.*?)</X>\s*<Y>(.*?)</Y>\s*<Z>(.*?)</Z>', w)][:2]
        if n and n[1] in nombres: L[n[1]] = dot(sub(*p), sub(*p)) ** .5
    return L


def despues(C, nombre):
    ids.clear(); W = api.req('GET', C + '/operations/weld')
    for q in W:                                                          # base roscada contra la testera: 8 mm en las tres bridas
        if q['weld']['size'] == .012: q['weld']['size'] = .008 * api.GARG; api.req('PUT', C + '/operations/weld', q)
    if nombre == 'Extremo superior con refuerzo':                        # la importacion pierde el corte con filete de la chapa del refuerzo contra el ala del riel
        pl = {q['name']: q['id'] for q in api.req('GET', C + '/operations/stiffening-plate')}; m = {q['name']: q['id'] for q in api.req('GET', C + '/members')}
        cordon(C, 'W RP/Larguero HEB', pl['RP'], ('m', m['Larguero HEB']), 6, next(q for q in W if 'GussetP' in q['name']))
    if nombre != 'BLT + BS': return
    # la importacion mezcla los bordes de la base contra la testera: un filete en cada tramo recto (los chaflanes, sin contar, como en UA-5 y UA-6)
    for g in (('Weld1', 'Weld2', 'Weld3', 'Weld4'), ('Weld5', 'Weld6', 'Weld7', 'Weld8')):
        for ind in ((1, 3, 5, 7), (2, 4, 6, 8), (1, 2, 3, 4)):               # con las esquinas en arco solo se cuentan los cuatro lados rectos
            for vuelta in (0, 1):                                        # la segunda vuelta limpia los choques pasajeros de la primera
                for i, n in enumerate(g):
                    q = next(q for q in W if q['name'] == n); q['firstPlateEdgeIndex'] = [ind[i]]; q['weld'].update(type='filletFront', size=.008 * api.GARG); r = api.req('PUT', C + '/operations/weld', q)
            L = largos(C, g)
            if len(L) == 4 and min(L.values()) > .1: print('    base-testera', {k: round(v * 1e3) for k, v in L.items()}); break
        else: print('    base-testera SIN CERRAR', L)
    pl = {q['name']: q for q in api.req('GET', C + '/operations/stiffening-plate')}; m = {q['name']: q['id'] for q in api.req('GET', C + '/members')}
    pratt = next(n for n in ('GUSS1', 'GUSS2') if abs(pl[n]['positioning']['coordinateSystem']['zAxis']['x']) > .99)
    q = next(q for q in W if q['name'].startswith(pratt) and 'GeneralPlate' in q['name']); q['weld']['size'] = .008 * api.GARG; api.req('PUT', C + '/operations/weld', q)
    tipo = next(q for q in W if q['name'].startswith('GUSS1') and 'GeneralPlate' in q['name'])
    # nervios del CAD bajo la columna de la cruz vertical y la chapa del saliente (65 x 65 x 12,7)
    cruz = next(n for n in ('GUSS3', 'GUSS4') if abs(pl[n]['positioning']['coordinateSystem']['zAxis']['z']) < .01 and abs(pl[n]['positioning']['coordinateSystem']['zAxis']['y']) > .99)
    for i, c in enumerate([c for c in json.load(open(os.path.join(AQUI, 'cad', 'BLT.json')))['chapas'] if len(c['v']) == 6 and max(p[1] for p in c['v']) < 310 and min(p[1] for p in c['v']) > 240 and max(p[2] for p in c['v']) - min(p[2] for p in c['v']) < 70 and max(p[0] for p in c['v']) - min(p[0] for p in c['v']) < 70]):
        V = [MOD([a + n * c['t'] / 2 for a, n in zip(p, c['normal'])]) for p in c['v']]; k = chapa(C, f'NERVIO{i + 1}', V, .0127, pl['GUSS4'])
        cordon(C, f'W NERVIO{i + 1}/BS-G', k, ('o', pl['SP4']['id']), 6, tipo)
        cordon(C, f'W NERVIO{i + 1}/apoyo', k, ('o', pl[cruz]['id']) if min(abs(v[0]) for v in V) > .1 else ('m', m['CT']), 6, tipo)
    CARA = -.1878 - .00635                                               # cara exterior de BLT-G en el modelo (el cajon de la testera es 9 mm mas alto que el real)
    for n in ('GUSS1', 'GUSS2'):
        q = pl[n]; P, O, x, y = ajustar_cad.glob(q); y0 = max(p[1] for p in P); P = [[p[0], CARA * 1e3 - (y0 - p[1] if y0 - p[1] > 1 else 0) if y0 - p[1] < 11 else p[1], p[2]] for p in P]      # la arista contra la placa y su chaflan de 10 se corren juntos: si no, el chaflan queda alineado y el cordon toma solo esos 10 mm
        q['polygonData'] = 'M ' + ' L '.join(f'{dot(sub(p, O), x) / 1e3:.7f} {dot(sub(p, O), y) / 1e3:.7f}' for p in P) + ' Z'; r = api.req('PUT', C + '/operations/stiffening-plate', q); print('   ', n, 'hasta la placa', r['addedWithoutIssues'], r['issues'] or '')
    # nervios BLT-G3 (D-136; todavia no estan en el STEP del 24 dic): 60 x 120, recorte 15, punta 20; bajo el larguero y en su cara exterior
    P = [(75, 0), (120, 0), (120, 20), (60, 120), (60, 15)]; cara = lambda u, w, s: (0, CARA - w / 1e3, -u / 1e3) if s else (-LADO * u / 1e3, CARA - w / 1e3, 0)
    g = pl['GUSS2' if pratt == 'GUSS1' else 'GUSS1']; LADO = 1 if sum(p[0] for p in ajustar_cad.glob(g)[0]) > 0 else -1
    for n, s in (('BLT-G3 abajo', 1), ('BLT-G3 afuera', 0)):
        k = chapa(C, n, [cara(u, w, s) for u, w in P], .0127, pl['GUSS4']); cordon(C, f'W {n}/BLT-G', k, ('o', pl['SP2']['id']), 6, tipo); cordon(C, f'W {n}/larguero', k, ('m', m['Larguero']), 6, tipo)
