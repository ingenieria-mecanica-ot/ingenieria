"""Carro a lo largo del puente (Z). Carrera R-13: centro del carro de -9247 a +8791 (o espejado), SUPUESTO: centro = mitad de su caja en Z."""
from recorridos import *
car = [i for i, g in enumerate(G) if g == 'carro']; pts = {i: puntos(malla(i), 15.0) for i in car if malla(i) is not None}; zc = (LO[car, 2].min() + HI[car, 2].max()) / 2; print('centro actual', round(zc), 'X', LO[car, 0].min().round(), HI[car, 0].max().round())
qui = [i for i, g in enumerate(G) if g == 'quieto' and 'Carpa' not in P[i]['s'] and 'Acopio' not in P[i]['s'] and 'Arco' not in P[i]['s']]
x = max([HI[j, 0] for j in qui if 'Torre' in P[j]['s'] or 'Elevador' in P[j]['s']] ); print('cara más saliente de torre/elevador X', {s: max(HI[j, 0] for j in qui if s in P[j]['s'] and LO[j, 1] < 5451).round() for s in ('Torre', 'Elevador')})
# 2) contra arcos y carpa en cualquier X: silueta del carro (Y-Z) en los extremos contra la silueta de arcos y la tela
A = np.concatenate(list(pts.values())); S = {'arcos': np.concatenate([puntos(np.load(PA + f'arco{n}-tri.npy').astype(float), 15.0) for n in (1, 2)]), 'carpa': puntos((lambda c: c[(c[..., 0].max(1) > -9900) & (c[..., 0].min(1) < 16000)])(np.load(PA + 'carpa-planta.npy')), 40.0)}
yb = np.floor(A[:, 1] / 50).astype(int)
for n, Q in S.items():
    q = np.floor(Q[:, 1] / 50).astype(int)
    for ext, lado in ((9247, 1), (8791, 1), (-9247, -1), (-8791, -1)):
        z = A[:, 2] - zc + ext; g = []
        for y in np.unique(yb):
            b = lado * Q[q == y, 2]; b = b[b > 0]
            if len(b): g.append((b.min() - (lado * z[yb == y]).max(), y * 50))
        g.sort(); print(n, 'carro con centro en Z', ext, 'luz horizontal mínima', round(g[0][0]), 'mm a altura', g[0][1])
