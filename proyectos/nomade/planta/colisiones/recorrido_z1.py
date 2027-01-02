"""Carro a lo largo del puente (Z). Carrera R-13: centro del carro de -9247 a +8791 (o espejado), SUPUESTO: centro = mitad de su caja en Z."""
from recorridos import *
car = [i for i, g in enumerate(G) if g == 'carro']; pts = {i: puntos(malla(i), 15.0) for i in car if malla(i) is not None}; zc = (LO[car, 2].min() + HI[car, 2].max()) / 2; print('centro actual', round(zc), 'X', LO[car, 0].min().round(), HI[car, 0].max().round())
qui = [i for i, g in enumerate(G) if g == 'quieto' and 'Carpa' not in P[i]['s'] and 'Acopio' not in P[i]['s'] and 'Arco' not in P[i]['s']]
# 1) con el puente donde está: avance libre del carro en +Z y -Z
X0, NX, NY = -13000.0, 480, 300
cel = lambda p: (np.floor((p[:, 0] - X0) / CEL).astype(int), np.floor(p[:, 1] / CEL).astype(int))
def en(p): k, y = cel(p); m = (k >= 0) & (k < NX) & (y >= 0) & (y < NY); return (k * NY + y)[m], p[m, 2]
qx = [j for j in qui if HI[j, 0] > LO[car, 0].min() and LO[j, 0] < HI[car, 0].max() and LO[j, 1] < HI[car, 1].max()]; EST = {}
for j in qx:
    m = malla(j)
    if m is not None: m = recorte(m, np.array([-9950., -1e5, -1e5]), np.array([-3900., 5500., 1e5]))
    if m is not None and len(m): EST[j] = en(puntos(m, 15.0))
for sg in (1, -1):
    R = []
    for i, a in pts.items():
        D = np.full(NX * NY, -np.inf); k, z = en(a); np.maximum.at(D, k, sg * z)
        for j, (kb, zb) in EST.items():
            if LO[j, 0] > HI[i, 0] or HI[j, 0] < LO[i, 0] or LO[j, 1] > HI[i, 1] or HI[j, 1] < LO[i, 1] or (sg > 0 and HI[j, 2] < LO[i, 2]) or (sg < 0 and LO[j, 2] > HI[i, 2]): continue
            g = sg * zb - D[kb]; g = g[np.isfinite(g) & (g > -CEL)]
            if len(g): R.append((round(float(g.min())), i, j))
    R.sort(); vis = {}
    for d, i, j in R: vis.setdefault(P[j]['s'], (d, nom(i)[-55:], nom(j)[-55:]))
    print('carro hacia', '+Z' if sg > 0 else '-Z', flush=True); [print('   ', s[:28], v) for s, v in vis.items()]
