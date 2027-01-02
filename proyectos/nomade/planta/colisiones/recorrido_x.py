"""Avance en X de puente, CT Móvil y carro hasta tocar cada sistema quieto: perfiles en una grilla Y–Z de 20 mm."""
from recorridos import *
Y0, Z0, NY, NZ = -500.0, -14000.0, 800, 1400
def celdas(T):
    p = puntos(T, 15.0); iy, iz = ((p[:, 1] - Y0) / CEL).astype(int), ((p[:, 2] - Z0) / CEL).astype(int); m = (iy >= 0) & (iy < NY) & (iz >= 0) & (iz < NZ)
    return iy[m] * NZ + iz[m], p[m, 0]
C = json.load(open(PA + 'recorrido-x-pares.json')); J = collections.defaultdict(list)
for j in sorted({j for _, j in C}): J[P[j]['s']].append(j)
SAL = []
for s, js in J.items():
    F = np.full(NY * NZ, np.inf); sin = []
    for j in js:
        m = malla(j)
        if m is None: sin.append(j); continue
        k, x = celdas(m); np.minimum.at(F, k, x)
    W = collections.defaultdict(list)
    for i in sorted({i for i, j in C if j in js}):
        m = malla(i)
        if m is None: W[G[i], 'sin malla'].append(i); continue
        k, x = celdas(m); g = F[k] - x; g = g[np.isfinite(g) & (g > -CEL)]
        if len(g): W[G[i], 'toca'].append((round(float(g.min())), i))
    for (g, t), L in W.items():
        if t == 'toca': L.sort(); SAL.append((s, g, L)); print(f'{g} contra {s}: primer contacto a {L[0][0]} mm; piezas que tocan {len(L)}'); [print('    ', d, nom(i), 'Y', LO[i, 1].round(), HI[i, 1].round(), 'Z', LO[i, 2].round(), HI[i, 2].round()) for d, i in L[:4]]
        else: print(g, 'sin malla', len(L), collections.Counter(nom(i)[:40] for i in L).most_common(4))
json.dump(SAL, open(PA + 'recorrido-x.json', 'w'))
