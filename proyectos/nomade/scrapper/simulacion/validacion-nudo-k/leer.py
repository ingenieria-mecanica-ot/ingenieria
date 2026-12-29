"""Factor de concentracion (tension de punto caliente / tension nominal axil de la diagonal o del cordon) del nudo en K, contra Ladendorf y otros (2024), fig. 5, geometria 3.
Lectura de CIDECT 8: tension normal al borde de la union, entre 0,4 y 1,4 espesores, extrapolada con parabola. Uso: python leer.py <malla.npz> <u.rmed> [mas pares]"""
import json, sys
import numpy as np, h5py, pyvista as pv
from pathlib import Path
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ns10-superior')); from reducir import dN

mu = 210000 / 2.6; lam = 210000 * .3 / (1.3 * .4); r2 = 2 ** .5
NOD = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, 0, 0], [.5, .5, 0], [0, .5, 0], [0, 0, .5], [0, .5, .5], [.5, 0, .5]])      # orden de gmsh
PUB = dict(conv=dict(R=(3.13, 4.96), RG=(7.55, None)), v2=dict(R=(2.61, 3.84), RG=(2.62, None)))
T0, T1, X1, TB = 6., 4., 12.5 + 40 * r2, 6.


def campo(x, con, u):
    S = np.zeros((len(x), 3, 3)); c = np.zeros(len(x))
    for a in range(10):
        J = np.einsum('ka,nkb->nab', dN(NOD[a]), x[con]); g = np.einsum('nab,kb->nka', np.linalg.inv(J), dN(NOD[a])); H = np.einsum('nki,nkj->nij', g, u[con])
        np.add.at(S, con[:, a], mu * (H + H.transpose(0, 2, 1)) + lam * np.trace(H, axis1=1, axis2=2)[:, None, None] * np.eye(3)); np.add.at(c, con[:, a], 1)
    return S / np.maximum(c, 1)[:, None, None]


OPC = [a for a in sys.argv if a[0] == '-']; ARG = [a for a in sys.argv[1:] if a[0] != '-']      # -v: perfil completo
for mal, corr in zip(ARG[::2], ARG[1::2]):
    D = json.load(open(mal.replace('.npz', '.json'))); tipo = D['tipo']; m = np.load(mal); x, con = m['x'], m['con']; RO, RB = D['FR'] * T0, D['FR'] * T1
    piso = lambda z: -(RO - np.sqrt(RO ** 2 - np.clip(z - (50 - RO), 0, RO) ** 2))      # cara superior del cordon con su esquina
    with h5py.File(corr) as f:
        L = []; f.visititems(lambda n, o: L.append(o[()]) if n.endswith('NOE/COO') else None); d, i = cKDTree(L[0].reshape(3, -1).T).query(x); assert d[np.unique(con)].max() < 1e-4
        U = {k: next(iter(f[f'CHA/{k:_<8}DEPL'][sorted(f[f'CHA/{k:_<8}DEPL'])[0] + '/NOE'].values()))['CO'][()].reshape(3, -1).T[i] for k in ('R', 'RG')}
    v = pv.UnstructuredGrid(np.c_[np.full(len(con), 10), con[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]].ravel(), np.full(len(con), 24), x)
    for k in U: v[k] = campo(x, con, U[k]).reshape(-1, 9)
    # contorno exterior de la seccion de la diagonal: w (hacia el lado de abajo) y z
    a = np.linspace(0, np.pi / 2, 9); c = 40 - RB; lin = np.linspace
    w = np.r_[lin(-c, c, 0), np.full(12, -40.), -c - RB * np.cos(a), lin(-c, c, 24)[1:-1], c + RB * np.sin(a), np.full(12, 40.)]
    z = np.r_[lin(0, c, 12)[:12] * .98, c + RB * np.sin(a), np.full(22, 40.), c + RB * np.cos(a), lin(c, 0, 12) * .98]
    nw = np.r_[np.full(12, -1.), -np.cos(a), np.zeros(22), np.sin(a), np.full(12, 1.)]; nz = np.r_[np.zeros(12), np.sin(a), np.ones(22), np.cos(a), np.zeros(12)]
    lib = np.ones(len(w), bool) if tipo == 'conv' else ~((np.abs(np.abs(w) - 40) < 1e-6) & (z < TB / 2 + 2.5))      # en v2 la cartela tapa el centro de las caras
    P = []      # (zona, puntos, direccion, normal exterior)
    for sx, lado in ((-1, 'izq'), (1, 'der')):
        eje = np.array([sx / r2, 1 / r2, 0]); per = np.array([sx / r2, -1 / r2, 0]); y0 = piso(z); base = np.c_[sx * (X1 + r2 * w + y0), y0, z]
        s = lin(.4 * T1, 1.4 * T1, 11)
        for j in np.flatnonzero(lib): P.append((f'diagonal {lado}', base[j] + s[:, None] * eje, np.tile(eje, (11, 1)), np.tile(nw[j] * per + [0, 0, nz[j]], (11, 1)), (round(w[j]), round(z[j]))))
        t = np.gradient(np.c_[base[:, 0], z], axis=0); n = np.c_[sx * np.abs(t[:, 1]) * np.sign(nw + 1e-12), np.abs(t[:, 0])]; n /= np.linalg.norm(n, axis=1)[:, None]
        q = lin(0, 14, 1401); s = lin(.4 * T0, 1.4 * T0, 11)
        for j in np.flatnonzero(lib):
            zz = z[j] + q * n[j, 1]; ok = zz < 49.99; p = np.c_[base[j, 0] + q * n[j, 0], piso(np.minimum(zz, 50)), zz][ok]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
            if l[-1] < s[-1]: continue
            pp = np.array([np.interp(s, l, p[:, e]) for e in range(3)]).T; tt = np.gradient(p, l, axis=0); tt = np.array([np.interp(s, l, tt[:, e]) for e in range(3)]).T
            nn = np.cross(np.cross(tt, [0, 1., 0]), tt); nn /= np.linalg.norm(nn, axis=1)[:, None]; P.append((f'cordon {lado}', pp, tt, nn, (round(base[j, 0]), round(z[j]))))
        if tipo == 'v2':
            for zz in (0., 1.5, 2.9):
                s = lin(.4 * T0, 1.4 * T0, 11); P.append((f'cordon {lado}', np.c_[sx * (225 + s), 0 * s, 0 * s + zz], np.tile([sx * 1., 0, 0], (11, 1)), np.tile([0, 1., 0], (11, 1)), ('punta cartela', zz)))
                s = lin(.4 * T1, 1.4 * T1, 11)
                for ww, (xx, yy) in ((-40, (154 + 4.243, 150 - 4.243)), (40, (211.8, 86.2))): P.append((f'diagonal {lado}', np.array([sx * xx, yy, zz]) + s[:, None] * eje, np.tile(eje, (11, 1)), np.tile(np.sign(ww) * per, (11, 1)), ('punta cartela', ww, zz)))
            for xx in lin(130, 222, 24):
                s = lin(.4 * T0, 1.4 * T0, 11); P.append((f'cordon {lado}', np.c_[0 * s + sx * xx, 0 * s, TB / 2 + s], np.tile([0, 0, 1.], (11, 1)), np.tile([0, 1., 0], (11, 1)), ('canto cartela', round(xx))))
    h = pv.PolyData(np.concatenate([p - .03 * n + [0, 0, 1e-3] for _, p, _, n, _ in P])).sample(v, tolerance=.05); ok = h['vtkValidPointMask'].reshape(len(P), 11).all(1); assert ok.mean() > .97, ok.mean()
    print(f'{mal}: {len(x)} nodos, radio {D["FR"]} t, puntos fuera {int((~ok).sum())}')
    for k in U:
        S = h[k].reshape(len(P), 11, 3, 3); sc = []
        for j, (zona, p, t, n, _) in enumerate(P):
            l = np.linspace(.4, 1.4, 11); sc.append(np.polyval(np.polyfit(l, np.einsum('ni,nij,nj->n', t, S[j], t), 2), 0) if ok[j] else 0)
        sc = np.array(sc)
        if '-v' in OPC and k == 'R':
            for zona in ('diagonal izq', 'diagonal der', 'cordon izq', 'cordon der'): print('   ', zona, ' '.join(f'{P[j][4]}:{sc[j]:.1f}'.replace(' ', '') for j in range(len(P)) if P[j][0] == zona))
        for i_, pza in enumerate(('cordon', 'diagonal')):
            b = PUB[tipo][k][i_]; J = [j for j in range(len(P)) if P[j][0].startswith(pza)]; o_ = sorted(J, key=lambda j: -abs(sc[j]))[:3]
            if b: print(f'  {k} {pza}: {abs(sc[o_[0]]):.2f} (publicado {b}, {abs(sc[o_[0]]) / b - 1:+.0%}); ' + ' | '.join(f'{P[j][0].split()[1]} {P[j][4]} {sc[j]:.2f}' for j in o_))
