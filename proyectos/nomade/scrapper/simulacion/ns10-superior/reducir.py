"""Lee los 42 desplazamientos unitarios (u.rmed) y los reduce: fuerza y momento que cada cordon entrega a cada pieza, por carga unitaria,
matriz de flexibilidad de las seis secciones cargadas, y reaccion de la septima. Las fuerzas salen de los nodos (integral de B^T sigma en el cordon), no de tensiones promediadas.
Uso: python reducir.py <carpeta de la corrida> <carpeta de la malla> <salida.json>"""
import json, sys
import h5py
import numpy as np
from scipy.spatial import cKDTree

E, NU = 200000., .3
G4 = [(a, b, c) for a, b, c in ((.1381966011250105,) * 3, (.5854101966249685, .1381966011250105, .1381966011250105), (.1381966011250105, .5854101966249685, .1381966011250105), (.1381966011250105, .1381966011250105, .5854101966249685))]
D = np.zeros((6, 6)); lam, mu = E * NU / (1 + NU) / (1 - 2 * NU), E / 2 / (1 + NU); D[:3, :3] = lam; D[range(3), range(3)] += 2 * mu; D[range(3, 6), range(3, 6)] = mu


def dN(p):
    """Derivadas de las 10 funciones de forma, orden de gmsh (los dos ultimos nodos de lado van cruzados respecto de otros programas)."""
    x, y, z = p; l = np.array([1 - x - y - z, x, y, z]); dl = np.array([[-1., -1, -1], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
    return np.vstack([(4 * l[i] - 1) * dl[i] for i in range(4)] + [4 * (l[i] * dl[j] + l[j] * dl[i]) for i, j in ((0, 1), (1, 2), (0, 2), (0, 3), (2, 3), (1, 3))])


def tension(X, U):
    """Elementos (n,10,3) y desplazamientos (n,10,3): por punto de Gauss, gradientes, volumen y tension (n,3,3)."""
    for p in G4:
        J = np.einsum('ka,nkb->nab', dN(p), X); w = np.linalg.det(J) / 24; g = np.einsum('nab,kb->nka', np.linalg.inv(J), dN(p))
        H = np.einsum('nki,nkj->nij', g, U); e = (H + H.transpose(0, 2, 1)) / 2; yield g, w, 2 * mu * e + lam * np.trace(e, axis1=1, axis2=2)[:, None, None] * np.eye(3)


def nodales(X, U): return sum(np.einsum('nka,nab,n->nkb', g, s, w) for g, w, s in tension(X, U))


def cargar(corr, mal):
    m = np.load(mal + '/malla.npz'); x = m['x']; r = {}                  # MED guarda primero todas las X, despues las Y y las Z
    with h5py.File(corr + '/malla.med') as f:
        L = []; f.visititems(lambda n, o: L.append(o[()]) if n.endswith('NOE/COO') else None); assert len(L) == 1; r['x'] = L[0].reshape(3, -1).T
    with h5py.File(corr + '/u.rmed') as f: g = f['CHA/R_______DEPL']; r['u'] = np.array([next(iter(g[p + '/NOE'].values()))['CO'][()].reshape(3, -1).T for p in sorted(g)])
    assert len(r['u']) == 42
    d, i = cKDTree(r['x']).query(x[np.unique(m['con'])]); assert d.max() < 1e-4, d.max()
    k = np.zeros(len(x), int); k[np.unique(m['con'])] = i; return x, m['con'], m['pieza'], list(m['nombres']), r['u'], k


if __name__ == '__main__':
    x, con, pz, nom, u, k = cargar(sys.argv[1], sys.argv[2]); SEC = json.load(open(sys.argv[2] + '/secciones.json'))
    ORD = ['RIEL_C', 'COL', 'TRANS', 'PRATT', 'CRUZV', 'CRUZH', 'RUEDA']; pie = {n: np.unique(con[pz == i]) for i, n in enumerate(nom)}; vol = [i for i, n in enumerate(nom) if n.startswith('w_')]
    nodos = {}
    for g, s in SEC.items():
        t = np.unique(con); nodos[g] = t[np.abs(x[t, s['plano']] - s['centro'][s['plano']]) < 1e-3]; nodos[g] = np.intersect1d(nodos[g], pie['RIEL' if g[:4] == 'RIEL' or g == 'RUEDA' else g])
    IF = {}; F = np.zeros((42, 42)); R = np.zeros((6, 42)); FN = []
    for c in range(42):
        f = nodales(x[con], u[c][k][con]); tot = np.zeros_like(x); np.add.at(tot, con, f); FN.append(tot)
        q = np.setdiff1d(np.unique(con), nodos['RIEL_L']); libre = np.setdiff1d(q, np.concatenate([nodos[g] for g in ORD]))
        if c == 0: print('residuo en nodos libres', np.abs(tot[libre]).max())
        n = nodos['RIEL_L']; R[:, c] = [*tot[n].sum(0), *np.cross(x[n], tot[n]).sum(0)]
        for i in vol:
            fw = np.zeros_like(x); np.add.at(fw, con[pz == i], f[pz == i])
            for j, n in enumerate(nom):
                if j == i or n.startswith('w_'): continue
                t = np.intersect1d(pie[nom[i]], pie[n], assume_unique=True)
                if len(t) > 6: IF.setdefault(nom[i] + '>' + n, np.zeros((6, 42)))[:, c] = [*-fw[t].sum(0), *-np.cross(x[t], fw[t]).sum(0)]    # accion del cordon sobre la pieza, momento respecto del origen
    C = np.array([[(FN[i] * u[j][k]).sum() - (FN[i][nodos['RIEL_L']] * u[j][k][nodos['RIEL_L']]).sum() for j in range(42)] for i in range(42)])
    # equilibrio de cada carga unitaria con la reaccion
    P = np.zeros((6, 42))
    for a, g in enumerate(ORD):
        c = np.array(SEC[g]['centro']); P[:3, 6 * a:6 * a + 3] = np.eye(3); P[3:, 6 * a + 3:6 * a + 6] = np.eye(3); P[3:, 6 * a:6 * a + 3] = np.cross(c, np.eye(3)).T
    print('equilibrio (fuerza, momento/1000 mm)', np.abs(P + R)[:3].max(), np.abs(P + R)[3:].max() / 1e3, 'simetria', np.abs(C - C.T).max() / np.abs(C).max())
    json.dump(dict(orden=ORD, C=C.tolist(), R=R.tolist(), IF={a: b.tolist() for a, b in IF.items()}), open(sys.argv[3], 'w')); print(len(IF), 'interfaces')
