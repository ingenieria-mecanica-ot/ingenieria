"""Tension de punto caliente del nudo en T contra CIDECT 8 (p. 71 a 74 y tabla E.1). Tension normal al pie del filete, promediada en nodos por pieza,
leida entre 0,4 y 1,4 espesores del pie y extrapolada al pie con una parabola (ap. C, p. 94). La tension nominal es 1 MPa: la lectura es el factor (SCF).
Uso: python leer.py <malla.npz> <u.rmed> [mas pares]"""
import json, sys
import numpy as np, h5py, pyvista as pv
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ns10-superior')); from reducir import dN, mu, lam

NOD = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, 0, 0], [.5, .5, 0], [0, .5, 0], [0, 0, .5], [0, .5, .5], [.5, 0, .5]])      # orden de gmsh
D = json.load(open(Path(sys.argv[1]).parent / 'datos.json')); W, R0 = D['W'], D['R0']; PIE = 70 + W; T0, T1 = 12.5, 5.
FLEX = dict(A=0, E=0, B=0, C=.99, D=1.64)      # factor publicado por flexion del tubo que recibe
CID = dict(A=(10.3, 10.3), E=(10.3, 10.3), B=(4.5, 4.5), C=(7.79, 4.27 + .99 * 1.76), D=(5.59, 2.07 + 1.64 * 1.76))      # publicado, y sin el minimo de 2,0 en la flexion del cordon


def linea(k, s, q):
    """Puntos a distancia s del pie y direccion de la tension. q: posicion a lo largo del lado (62,5 = donde empieza la esquina de la barra)."""
    def piso(x):                                                   # cara superior del cordon, con su esquina redondeada
        a = np.clip((x - (100 - R0)) / R0, 0, 1); return -R0 * (1 - np.sqrt(1 - a ** 2))
    if k in 'AE': p = [70, W, q] if k == 'A' else [q, W, 70]; return np.array(p) + s[:, None] * [0, 1, 0], np.tile([0., 1, 0], (len(s), 1))
    if k == 'B': l = 100 - R0 - PIE; a = np.maximum(s - l, 0) / R0; return np.c_[PIE + np.minimum(s, l) + R0 * np.sin(a), -R0 * (1 - np.cos(a)), 0 * s + q], np.c_[np.cos(a), -np.sin(a), 0 * s]
    if k == 'D': return np.c_[0 * s + q, 0 * s, PIE + s], np.tile([0., 0, 1], (len(s), 1))
    u = np.linspace(0, 30, 3001); f = lambda u: np.c_[62.5 + (7.5 + W + u) / 2 ** .5, piso(62.5 + (7.5 + W + u) / 2 ** .5), 62.5 + (7.5 + W + u) / 2 ** .5]
    p = f(u); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; r = np.array([np.interp(s, L, p[:, i]) for i in range(3)]).T; t = np.gradient(p, u, axis=0); t = np.array([np.interp(s, L, t[:, i]) for i in range(3)]).T
    return r, t / np.linalg.norm(t, axis=1)[:, None]


for mal, corr in zip(sys.argv[1::2], sys.argv[2::2]):
    m = np.load(mal); x, con, pz, nom = m['x'], m['con'], m['pieza'], [str(n) for n in m['nombres']]
    with h5py.File(corr) as f: L = []; f.visititems(lambda n, o: L.append(o[()]) if n.endswith('NOE/COO') else None)
    from scipy.spatial import cKDTree
    d, i = cKDTree(L[0].reshape(3, -1).T).query(x); assert d.max() < 1e-4; T = {}
    for caso in ('R', 'RF'):
        with h5py.File(corr) as f:
            g = f.get(f'CHA/{caso:_<8}DEPL')
            if g is None: continue
            u = next(iter(g[sorted(g)[0] + '/NOE'].values()))['CO'][()].reshape(3, -1).T[i]
        G = {}
        for n in ('CORDON', 'BARRA'):
            e = con[pz == nom.index(n)]; S = np.zeros((len(x), 3, 3)); c = np.zeros(len(x)); mx = np.full(len(x), -1e9); mn = -mx
            for a in range(10):
                J = np.einsum('ka,nkb->nab', dN(NOD[a]), x[e]); g_ = np.einsum('nab,kb->nka', np.linalg.inv(J), dN(NOD[a])); H = np.einsum('nki,nkj->nij', g_, u[e]); s = mu * (H + H.transpose(0, 2, 1)) + lam * np.trace(H, axis1=1, axis2=2)[:, None, None] * np.eye(3)
                np.add.at(S, e[:, a], s); np.add.at(c, e[:, a], 1); np.maximum.at(mx, e[:, a], s[:, 1, 1]); np.minimum.at(mn, e[:, a], s[:, 1, 1])
            ok = c > 0; S[ok] /= c[ok][:, None, None]; v = pv.UnstructuredGrid(np.c_[np.full(len(e), 10), e[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]].ravel(), np.full(len(e), 24), x); v['S'] = S.reshape(-1, 9); G[n] = v
        for k in 'AEBCD':
            t, n = (T1, 'BARRA') if k in 'AE' else (T0, 'CORDON'); s = np.linspace(.4 * t, 1.4 * t, 21); r = []
            for q in (0., 20, 40, 55, 62.5) if k != 'C' else (0.,):
                p, dr = linea(k, s, q); c = np.array([35., 40, 35]) if n == 'CORDON' else None
                den = np.array([-1., 0, 0]) if k == 'A' else np.array([0, 0, -1.]) if k == 'E' else None
                if den is None: den = np.cross(dr, np.cross([0, -1., 0], dr)); den /= np.linalg.norm(den, axis=1)[:, None]
                h = pv.PolyData(p + .02 * den + ([1e-4, 0, 1e-4])).sample(G[n], tolerance=.05); assert h['vtkValidPointMask'].all(), (k, q)
                r.append(np.polyval(np.polyfit(s, np.einsum('ni,nij,nj->n', dr, h['S'].reshape(-1, 3, 3), dr), 2), 0))
            T[caso, k] = np.array(r)
    print(f'{mal}: {len(x)} nodos, cateto {W}, radio {R0}')
    for k in 'AEBCD':
        tot = T['R', k]; j = int(np.argmax(np.abs(tot))); b = CID[k][1]; l = f'  linea {k}: total {tot[j]:6.2f} (publicado {b:5.2f}, {tot[j] / b - 1:+.0%})'
        if ('RF', k) in T: fl = T['RF', k][j]; l += f'   flexion del tubo {fl:5.2f} (publicado {FLEX[k]})   axil solo {tot[j] - 1.76 * fl:5.2f} (publicado {b - 1.76 * FLEX[k]:5.2f})'
        print(l, '  a lo largo: ' + ' '.join(f'{v:.2f}' for v in tot))
