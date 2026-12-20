"""Contornos en el plano y–z (vista de costado del pórtico, x = +612,5) de las piezas del nudo del pivote
y de la esquina del lado del contrapeso, sacados de la malla del STEP «10.04 - Carro Redler - Tensores» (19 dic).
Uso: python contornos_nudo.py mT.json T.json salida.json
mT.json: malla de step_malla.py; T.json: inventario de step_inventario.py.
Salida: contornos HOY (y, z) en mm y la chapa PROPUESTA del nudo (EN-30 agrandada)."""
import sys, json, base64, collections
import numpy as np

m = json.load(open(sys.argv[1])); inv = json.load(open(sys.argv[2]))


def malla(i):
    e = m['inst'][i]; p = m['protos'][e['n']]
    V = np.frombuffer(base64.b64decode(p['v']), np.float32).reshape(-1, 3).astype(float)
    F = np.frombuffer(base64.b64decode(p['f']), np.int32).reshape(-1, 3)
    M = np.array(e['m']).reshape(3, 4)
    return V @ M[:, :3].T + M[:, 3], F


def contornos(i):
    """Lazos de borde de las caras con normal +x (chapas en el plano y–z)."""
    V, F = malla(i); A = V[F]
    n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]
    idx, P, E = {}, [], collections.Counter()

    def g(j):
        k = tuple(np.round(V[j, 1:], 1))
        if k not in idx: idx[k] = len(P); P.append(k)
        return idx[k]
    for t in F[n[:, 0] > 0.95]:
        a, b, c = (g(j) for j in t)
        for u, w in ((a, b), (b, c), (c, a)): E[(min(u, w), max(u, w))] += 1
    ady = collections.defaultdict(list)
    for (u, w), c in E.items():
        if c == 1: ady[u].append(w); ady[w].append(u)
    vis, L = set(), []
    for s in ady:
        if s in vis: continue
        lazo, cur, prev = [s], s, None; vis.add(s)
        while True:
            sig = [w for w in ady[cur] if w != prev and w not in vis]
            if not sig: break
            prev, cur = cur, sig[0]; vis.add(cur); lazo.append(cur)
        L.append(simplificar([P[k] for k in lazo]))
    return sorted(L, key=lambda l: -abs(area(l)))


def area(l):
    return 0.5 * sum(l[i - 1][0] * l[i][1] - l[i][0] * l[i - 1][1] for i in range(len(l)))


def simplificar(l, tol=0.3):
    out = []
    for i, p in enumerate(l):
        a, b, c = np.array(l[i - 1]), np.array(p), np.array(l[(i + 1) % len(l)])
        u, v = b - a, c - b
        if abs(u[0] * v[1] - u[1] * v[0]) > tol * np.linalg.norm(c - a): out.append([round(float(p[0]), 1), round(float(p[1]), 1)])
    return out


def envolvente(P):
    P = sorted(set(map(tuple, P)))
    def h(pts):
        o = []
        for p in pts:
            while len(o) >= 2 and (o[-1][0] - o[-2][0]) * (p[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (p[0] - o[-2][0]) <= 0: o.pop()
            o.append(p)
        return o
    return [list(p) for p in h(P)[:-1] + h(P[::-1])[:-1]]


def buscar(nombre, bb0):
    return next(i for i, e in enumerate(inv) if nombre in e['n'] and all(abs(a - b) < 2 for a, b in zip(e['bb'][:3], bb0)))


i_en30 = buscar('EN-30', (601, 540, 675)); i_g1 = buscar('G1', (609, 740, 564)); i_g5 = buscar('G5', (609, 490, -881))
i_diag = buscar('50x50', (588, 760, -305))
# eje de la diagonal 50×50 (componentes principales de la malla)
V, _ = malla(i_diag); Q = V[:, 1:]; c = Q.mean(0); d = np.linalg.svd(Q - c)[2][0]
d = d if d[0] > 0 else -d; nrm = np.array([d[1], -d[0]]) if d[1] < 0 else np.array([-d[1], d[0]])
t = (Q - c) @ d; w = (Q - c) @ nrm; c0 = c + (w.max() + w.min()) / 2 * nrm
pie = c0 + t.min() * d

en30 = contornos(i_en30)
# chapa propuesta: EN-30 + cartela de esquina (bajo la viga, contra la columna) + tramo sobre la viga que toma la diagonal
SOLAPE, MEDIO = 130.0, 37.0        # largo de la diagonal sobre la chapa; semiancho de la chapa a cada lado del eje (25 + 12 para el filete)
banda = [pie + s * d + k * MEDIO * nrm for s in (0.0, SOLAPE) for k in (-1, 1)]
# contorno: pie de la cartela contra la cara de la columna (y 460, z 710), recta hasta el borde de la banda de la diagonal,
# borde superior hasta el arco de la oreja (lado del perno), oreja tal cual hasta su base y vuelta por la cara de la columna
b = [list(map(float, np.round(p, 1))) for p in banda]      # (s=0, -), (s=0, +), (s=L, -), (s=L, +)
lado = min(b, key=lambda p: p[1])                          # vértice más alejado del nudo, del lado de abajo de la diagonal
arr = max((p for p in b if p != lado), key=lambda p: p[0])  # vértice superior de la banda
oreja = [p for p in en30[0] if p[1] >= 743.0]
k = next(j for j, p in enumerate(oreja) if p == [849.5, 743.3]); oreja = oreja[k:] + oreja[:k]
# borde inferior recto (Fede, 20 dic): la chapa baja dentro de la columna hasta el pie de la cartela (y 460) en una sola recta,
# sin escalón entre la oreja y la cartela; el redondeo de la esquina exterior se corre con ella
oreja = [[p[0] - 80.0, p[1]] if p[0] < 560.0 else p for p in oreja]
nueva = [[460.0, 710.0], lado, arr] + oreja

out = dict(
    fuente='STEP 10.04 - Carro Redler - Tensores (19 dic), malla de step_malla.py; plano y–z en x = +612,5',
    en30=en30, g1=contornos(i_g1), g5=contornos(i_g5),
    diag=dict(eje_d=[round(float(x), 4) for x in d], normal=[round(float(x), 4) for x in nrm], pie=[round(float(x), 1) for x in pie],
              alto_total=round(float(t.max() - t.min()), 1), ancho=50.0),
    viga=dict(y=[660.0, 740.0], z=[-1875.0, 790.0]), col_mas=dict(y=[189.0, 660.0], z=[710.0, 790.0]), col_menos=dict(y=[189.0, 660.0], z=[-790.0, -710.0]),
    nodo=[700.0, 750.0], perno=[800.0, 750.0, 40.5],
    en30_nueva=nueva, solape=SOLAPE, medio=MEDIO,
    g5_espejo=[[p[0], -1500.0 - p[1]] for p in contornos(i_g5)[0]],
)
# orejas de la regulación (Tensores; en Pistones EN-35 y EN-37 son las mismas)
out['reg'] = {k: contornos(buscar(nm, bb)) for k, nm, bb in (
    ('en35_inf', 'EN-35', (637.5, 1300, -375)), ('en35_sup', 'EN-35', (637.5, 2000, -375)),
    ('en37', 'EN-37', (638.1, 1834, 233)), ('en12', 'EN-12', (625.4, 1843, 341)))}
json.dump(out, open(sys.argv[3], 'w'), indent=1)
print('pie de la diagonal', out['diag']['pie'], 'chapa nueva', len(nueva), 'vértices')
print('nueva', nueva)
print('g5', out['g5'][0]); print('g5 espejo', out['g5_espejo'])
