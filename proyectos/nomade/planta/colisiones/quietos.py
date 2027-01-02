"""Luces mínimas entre sistemas quietos vecinos (mallas), y cruces reales a la carpa de las piezas que la tocan por caja."""
from recorridos import *
from scipy.spatial import cKDTree
import itertools
S = collections.defaultdict(list)
for i, p in enumerate(P):
    if 'Carpa' not in p['s'] and 'Plano' not in p['s']: S[p['s']].append(i)
for a, b in itertools.combinations(sorted(S), 2):
    if 'Acopio' in a + b: continue
    ia, ib = np.array(S[a]), np.array(S[b])           # distancia entre cajas: descarta lo lejano y ordena
    D = np.linalg.norm(np.maximum(0, np.maximum(LO[ia][:, None] - HI[ib][None], LO[ib][None] - HI[ia][:, None])), axis=2); m = 1500.0; q = None; o = np.dstack(np.unravel_index(np.argsort(D, axis=None)[:4000], D.shape))[0]; A = {}
    for x, y in o:
        if D[x, y] >= m: break
        i, j = int(ia[x]), int(ib[y])
        for k in (i, j):
            if k not in A: t = malla(k); A[k] = t
        if A[i] is None or A[j] is None: continue
        pa, pb = recorte(A[i], LO[j] - m, HI[j] + m), recorte(A[j], LO[i] - m, HI[i] + m)
        if not len(pa) or not len(pb): continue
        pa, pb = puntos(pa, 25.0), puntos(pb, 25.0); pa = pa[((pa >= LO[j] - m) & (pa <= HI[j] + m)).all(1)]; pb = pb[((pb >= LO[i] - m) & (pb <= HI[i] + m)).all(1)]
        if not len(pa) or not len(pb): continue
        d, k = cKDTree(pb).query(pa, distance_upper_bound=m)
        if d.min() < m: h = d.argmin(); m = float(d[h]); q = (i, j, pa[h].round().tolist(), pb[k[h]].round().tolist())
        if m < 5: break
    if q: print(f'{a[:26]} | {b[:26]}: {m:.0f} mm entre {nom(q[0])} y {nom(q[1])} en {q[2]}', flush=True)
