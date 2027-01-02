"""Recorrido del puente (X) y del carro (Z) contra lo que está quieto. Mallas reales; resolución de la grilla CEL mm.
Puente: desde la posición actual. Fin de recorrido SUPUESTO: la misma distancia al extremo del riel que hoy (250 mm)."""
import numpy as np, json, pickle, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
PA = 'C:/ingenieria/planta-20261230/'; CEL = 20.0
P = json.load(open(PA + 'colisiones-piezas.json', encoding='utf-8')); MA = pickle.load(open(PA + 'mallas.pkl', 'rb'))
B = np.array([p['b'] for p in P]); LO, HI = np.minimum(B[:, :3], B[:, 3:]), np.maximum(B[:, :3], B[:, 3:])
FINES = {'vía del modelo, 12 m': 8468.0, 'playón de 24 m (R-15)': 20468.0}


def malla(i):
    p = P[i]; m = MA.get((p['p'], p['cfg']))
    if m is None: return None
    T = np.array(p['T']); return m.astype(float) @ T[:9].reshape(3, 3) * T[12] + T[9:12] * 1000


def puntos(T, paso):
    """Puntos sobre los triángulos cada 'paso' como mucho: n a lo largo y m a lo ancho del lado más corto (rinde con triángulos finos)."""
    L = np.linalg.norm(np.roll(T, -1, 1) - T, axis=2); c = L.argmin(1); r = np.arange(len(T))         # lado corto: vértices c, c+1
    B_, C_, A_ = T[r, c], T[r, (c + 1) % 3], T[r, (c + 2) % 3]
    n = np.ceil(L.max(1) / paso).astype(int).clip(1); m = np.ceil(L.min(1) / paso).astype(int).clip(1); n, m = (2 ** np.ceil(np.log2(q)).astype(int) for q in (n, m)); O = [T.reshape(-1, 3)]          # pocos tamaños: menos vueltas
    for u, v in np.unique(np.stack([n, m], 1), axis=0):
        k = (n == u) & (m == v); i, j = np.meshgrid(np.arange(1, u + 1) / u, np.arange(v + 1) / v); i, j = i.ravel()[:, None], j.ravel()[:, None]
        for t in np.array_split(np.nonzero(k)[0], max(1, k.sum() * len(i) // 2000000)):
            O.append((A_[t, None] + i * ((B_[t] - A_[t])[:, None] + j * (C_[t] - B_[t])[:, None])).reshape(-1, 3))
    return np.concatenate(O)


def grupo(i):
    r = P[i]['r']
    if '10.03 - Scrapper' not in P[i]['s']: return 'quieto'
    return 'via' if '10.03.03' in r else 'carro' if '10.04' in r else 'ct movil' if '10.07.02' in r else 'puente'


G = [grupo(i) for i in range(len(P))]
nom = lambda i: ' / '.join(x[:46] for x in (P[i]['r'].split('/')[1:] or [P[i]['s']])[-2:])


def recorte(T, lo, hi):
    return T[((T.max(1) >= lo) & (T.min(1) <= hi)).all(1)]


def libre_x(i, j, sentido=1, dz=0.0):
    """Avance en X que le queda a la pieza i antes de tocar la j (mm); None si en X nunca se cruzan."""
    a, b = malla(i), malla(j)
    if a is None or b is None: return 'sin malla'
    a = a + [0, 0, dz]; lo, hi = np.maximum(a.min((0, 1)), b.min((0, 1))), np.minimum(a.max((0, 1)), b.max((0, 1))); lo[0], hi[0] = -1e9, 1e9
    a, b = recorte(a, lo, hi), recorte(b, lo, hi)
    if not len(a) or not len(b): return None
    pa, pb = puntos(a, CEL * .7), puntos(b, CEL * .7); D = {}
    for k, x in zip(map(tuple, np.floor(pa[:, 1:] / CEL).astype(int)), pa[:, 0] * sentido): D[k] = max(D.get(k, -1e9), x)
    g = [x - D[k] for k, x in zip(map(tuple, np.floor(pb[:, 1:] / CEL).astype(int)), pb[:, 0] * sentido) if k in D and x - D[k] > -CEL]
    return round(min(g)) if g else None


if __name__ == '__main__':
    print(collections.Counter(G)); mov = [i for i, g in enumerate(G) if g in ('puente', 'ct movil', 'carro')]; qui = [i for i, g in enumerate(G) if g == 'quieto' and 'Carpa' not in P[i]['s'] and 'Acopio' not in P[i]['s']]
    for g in ('puente', 'ct movil', 'carro'): k = [i for i in mov if G[i] == g]; print(g, 'caja', LO[k].min(0).round(), HI[k].max(0).round())
    C = []
    for i in mov:
        q = np.array(qui); k = (np.minimum(HI[i, 1:], HI[q, 1:]) - np.maximum(LO[i, 1:], LO[q, 1:]) > 0).all(1) & (HI[q, 0] > LO[i, 0]) & (LO[q, 0] - HI[i, 0] < 20468)
        C += [(i, int(j)) for j in q[k]]
    print('candidatos en X', len(C), collections.Counter((G[i], P[j]['s'][:28]) for i, j in C)); json.dump(C, open(PA + 'recorrido-x-pares.json', 'w'))
