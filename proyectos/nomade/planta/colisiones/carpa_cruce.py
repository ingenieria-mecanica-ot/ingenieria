"""Piezas que cortan la membrana real de la carpa: caja de la pieza contra triángulos (ejes separadores)."""
import numpy as np, json, collections, sys
sys.stdout.reconfigure(encoding='utf-8')
PA = 'C:/ingenieria/planta-20261230/'


def corta(lo, hi, T):
    """Índices de los triángulos T (n,3,3) que tocan la caja lo..hi."""
    k = np.nonzero(((T.max(1) >= lo) & (T.min(1) <= hi)).all(1))[0]
    if not len(k): return k
    c, h = (lo + hi) / 2, (hi - lo) / 2; V = T[k] - c; E = np.roll(V, -1, 1) - V; ok = np.ones(len(k), bool)
    N = np.cross(E[:, 0], E[:, 1]); ok &= abs((N * V[:, 0]).sum(1)) <= (abs(N) * h).sum(1) + 1e-6
    for a in range(3):
        for e in range(3):
            A = np.cross(np.eye(3)[a], E[:, e]); p = np.einsum('nij,nj->ni', V, A); r = (abs(A) * h).sum(1)
            ok &= (p.min(1) <= r) & (p.max(1) >= -r)
    return k[ok]


if __name__ == '__main__':
    T = np.load(PA + 'carpa-planta.npy'); Z = json.load(open(PA + 'colisiones-piezas.json', encoding='utf-8')); R = collections.defaultdict(list)
    for p in Z:
        if 'Carpa' in p['s'] or 'Plano' in p['s']: continue
        b = np.array(p['b']).reshape(2, 3); lo, hi = b.min(0), b.max(0); k = corta(lo, hi, T)
        if len(k): R[p['s']].append((p['i'], len(k)))
    json.dump(R, open(PA + 'carpa-cruces.json', 'w'))
    for s, L in R.items():
        B = np.array([Z[i]['b'] for i, _ in L]); lo = np.minimum(B[:, :3], B[:, 3:]); hi = np.maximum(B[:, :3], B[:, 3:])
        print(f"{s[:36]:36} {len(L):4} piezas tocan la tela; zona X {lo[:,0].min():.0f}..{hi[:,0].max():.0f} Y {lo[:,1].min():.0f}..{hi[:,1].max():.0f} Z {lo[:,2].min():.0f}..{hi[:,2].max():.0f}")
