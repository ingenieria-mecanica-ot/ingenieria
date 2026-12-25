"""Lleva un modelo importado de IDEA a la geometria del CAD (cad/<nudo>.json, de puntas_cad.py): puntas de tubo y contorno de chapas."""
import itertools, json, os
import api

X = 'xyz'
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
GIROS = [[[s[i] if p[i] == j else 0 for j in range(3)] for i in range(3)] for p in itertools.permutations(range(3)) for s in itertools.product((1, -1), repeat=3)]
ap = lambda Q, v: [dot(f, v) for f in Q]


def giro(cad, M):
    """Giro o espejo del CAD al modelo que mejor superpone los ejes de las barras."""
    sal = []
    for m in M.values():
        a = [m['position']['axisX'][c] for c in X]; sal.append(a)
        if m['isContinuous']: sal.append([-q for q in a])
    mejor = None
    for Q in GIROS:
        e = sum(1 - max(dot(ap(Q, b['eje']), a) for a in sal) for b in cad['barras'])
        # y las chapas del CAD tienen que caer cerca de las del modelo: se usa el centro de barras cortas como desempate en ajustar()
        if mejor is None or e < mejor[0] - 1e-6: mejor = (e, [Q])
        elif abs(e - mejor[0]) < 1e-6: mejor[1].append(Q)
    return mejor


def glob(q):
    cs = q['positioning']['coordinateSystem']; O, x, y = ([cs[k][c] * f for c in X] for k, f in (('origin', 1e3), ('xAxis', 1), ('yAxis', 1)))
    t = q['polygonData'].split(); P = []; j = 0
    while j < len(t):
        n = {'M': 0, 'L': 0, 'A': 5, 'Z': None}[t[j]]; j += 1
        if n is None: continue
        j += n                                                       # un arco se toma como chaflan entre sus extremos, como en el CAD
        u, v = float(t[j]) * 1e3, float(t[j + 1]) * 1e3; j += 2; P.append([O[i] + u * x[i] + v * y[i] for i in range(3)])
    P = [p for i, p in enumerate(P) if max(abs(a - b) for a, b in zip(p, P[i - 1])) > 4]      # el importador parte esquinas en dos vertices casi iguales
    return P, O, x, y


def ajustar(C, archivo, omitir=(), inicio=None, rala=False):
    """inicio: {barra: (distancia mm, x del nudo m)} cuando el modelo tiene dos nudos y las puntas no se leen por direccion."""
    cad = json.load(open(archivo)); M = {m['name']: m for m in api.req('GET', C + '/members')}; av = []
    err, Qs = giro(cad, M)
    if err > .02: av.append(f'ejes del CAD y del modelo difieren {err:.3f}')
    ch = [q for q in api.req('GET', C + '/operations/stiffening-plate') if q['name'] not in omitir]
    med = lambda P: [sum(p[i] for p in P) / len(P) for i in range(3)]; dist = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b)) ** .5
    G = {q['name']: glob(q) for q in ch}
    def costo(Q): return sum(min([dist(med(g[0]), med([ap(Q, v) for v in c['v']])) for c in cad['chapas']] + [500]) for g in G.values() if g)
    Q = min(Qs, key=costo)
    # puntas de tubo: los dos planos de corte de cada tubo a la distancia del CAD; el segundo corte (con separacion) sobra
    pl = {q['id']: q for q in api.req('GET', C + '/operations/work-plane')}; hechos = set()
    for q in api.req('GET', C + '/operations/cut'):
        w = q['cutBy'].get('operationId')
        if w not in pl: continue
        m = next(m for m in M.values() if m['id'] == q['member']['memberId']); d = [m['position']['axisX'][c] for c in X]
        b = max(cad['barras'], key=lambda b: dot(ap(Q, b['eje']), d)); xn = 0
        if inicio: b = dict(b, punta=inicio[m['name']][0]); xn = inicio[m['name']][1]
        elif dot(ap(Q, b['eje']), d) < .995: av.append(f"{m['name']}: sin barra en el CAD"); continue
        p = pl[w]; s = 1 if dot([p['normalVector'][c] for c in X], d) > 0 else -1
        for i, c in enumerate(X): p['origin'][c] = d[i] * b['punta'] / 1e3 + (xn if i == 0 else 0); p['normalVector'][c] = s * d[i]
        r = api.req('PUT', C + '/operations/work-plane', p); hechos.add((m['name'], b['punta']))
        if q['offset']: q['active'] = False; api.req('PUT', C + '/operations/cut', q)
    # recortes contra otra barra, sin cordon: con la punta ya fijada por el plano sobran, y al importarlos el tubo pierde los cordones de su ranura
    for q in api.req('GET', C + '/operations/cut'):
        n = next(n for n, m in M.items() if m['id'] == q['member']['memberId']); w = q.get('websWeld') or {}
        if q['active'] and q['cutBy']['kind'] == 'member' and n in {h[0] for h in hechos} and (w.get('type') in (None, 'noWeld') or not w.get('size')):
            q['active'] = False; api.req('PUT', C + '/operations/cut', q); av.append(f"{q['name']} ({n}) sin uso")
    for q in ch:
        P, O, x, y = G[q['name']]; n = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]
        op = [(dist(med(P), med(v)), v, c) for c in cad['chapas'] for v in [[ap(Q, p) for p in c['v']]] if abs(dot(ap(Q, c['normal']), n)) > .999 and abs(c['t'] - q['thickness'] * 1e3) < .1]
        if not op or min(op, key=lambda o: o[0])[0] > 60: av.append(q['name'] + ': sin chapa en el CAD'); continue
        k = len(P); d0, V, c = min((o for o in op if o[0] <= 60), key=lambda o: (len(o[1]) != k, o[0]))
        # la chapa lateral del riel (R-ALA) esta en el modelo entre las alas, 5,2 mm mas adentro que en el CAD (S-ID1): el borde de la cartela la sigue
        V = [[p[0], p[1] * 61.18 / 66.35 if abs(abs(p[1]) - 66.35) < .6 else p[1], p[2]] for p in V] if rala else V
        if len(V) != k: av.append(f"{q['name']}: {k} vertices, en el CAD {len(V)}"); continue
        sep = dot([a - b for a, b in zip(V[0], O)], n); fuera = min(abs(sep - c['t'] / 2), abs(sep + c['t'] / 2))
        W = min(([V[(s * i + j) % k] for i in range(k)] for s in (1, -1) for j in range(k)), key=lambda W: sum(dist(a, b) for a, b in zip(P, W)))
        L = [(dot([a - b for a, b in zip(w, O)], x) / 1e3, dot([a - b for a, b in zip(w, O)], y) / 1e3) for w in W]
        cor = max(dist(a, [O[i] + 1e3 * (u * x[i] + v * y[i]) for i in range(3)]) for a, (u, v) in zip(P, L))
        if cor < 1: continue                                             # ya coincide; se conservan las esquinas redondeadas
        q['polygonData'] = 'M ' + ' L '.join(f'{u:.7f} {v:.7f}' for u, v in L) + ' Z'
        r = api.req('PUT', C + '/operations/stiffening-plate', q); av.append(f"{q['name']} ajustada, vertice hasta {cor:.1f} mm" + (f', plano corrido {fuera:.1f}' if fuera > 1 else '') + ('' if r['addedWithoutIssues'] else ' CON AVISOS ' + str(r['issues'])[:120]))
    return sorted(hechos), av
