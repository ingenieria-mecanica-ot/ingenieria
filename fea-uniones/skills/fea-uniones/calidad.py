"""Control de calidad de una malla de tetraedros de 10 nodos (malla.npz). Uso: python calidad.py <malla.npz> [...]
Superposicion: toda cara es de uno o dos elementos y el volumen por elementos coincide con el que encierra la superficie. Limites de Gokhale, p. 129 y 130."""
import sys
import numpy as np
from scipy.spatial import cKDTree


def dN(p):
    """Derivadas de las 10 funciones de forma, orden de gmsh (los dos ultimos nodos de lado van cruzados respecto de otros programas)."""
    x, y, z = p; l = np.array([1 - x - y - z, x, y, z]); dl = np.array([[-1., -1, -1], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
    return np.vstack([(4 * l[i] - 1) * dl[i] for i in range(4)] + [4 * (l[i] * dl[j] + l[j] * dl[i]) for i, j in ((0, 1), (1, 2), (0, 2), (0, 3), (2, 3), (1, 3))])


NOD = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, 0, 0], [.5, .5, 0], [0, .5, 0], [0, 0, .5], [0, .5, .5], [.5, 0, .5]]); CARA = ((1, 2, 3), (0, 3, 2), (0, 1, 3), (0, 2, 1))
for f in sys.argv[1:]:
    z = np.load(f); x, c, pz, nom = z['x'], z['con'], z['pieza'], np.array([str(n) for n in z['nombres']]); v = x[c[:, :4]]; X = x[c]
    J = np.array([np.linalg.det(np.einsum('ka,nkb->nab', dN(p), X)) for p in NOD]); assert (np.sign(J) == np.sign(J[0, 0])).all() , 'jacobiano con cambio de signo'; J = abs(J)
    jac = J.min(0) / J.max(0); V = abs(np.einsum('ij,ij->i', np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), v[:, 3] - v[:, 0])) / 6
    Lm = np.array([np.linalg.norm(v[:, i] - v[:, j], axis=1) for i in range(4) for j in range(i)]); n = np.array([np.cross(v[:, b] - v[:, a], v[:, d] - v[:, a]) for a, b, d in CARA]); A = np.linalg.norm(n, axis=2) / 2
    col = (3 * V / A).min(0) / Lm.max(0) / (2 / 3) ** .5; r = 3 * V / A.sum(0); est = r * 24 ** .5 / Lm.max(0)                                                            # colapso y estiramiento (1 = regular)
    M = v[:, 1:] - v[:, :1]; cc = np.linalg.solve(M, (M ** 2).sum(2)[..., None] / 2)[..., 0]; R = np.linalg.norm(cc, axis=1); sk = 1 - V / (8 * 3 ** .5 / 27 * R ** 3)                    # sesgo volumetrico
    n = n / (2 * A[..., None]); s = np.sign(np.einsum('fnk,nk->fn', n, v.mean(1) - np.array([v[:, a] for a, _, _ in CARA])[0])); n = n * np.array([np.sign(np.einsum('nk,nk->n', n[i], v[:, i] - v[:, CARA[i][0]])) for i in range(4)])[..., None]
    di = np.degrees(np.arccos(np.clip([-(n[i] * n[j]).sum(1) for i in range(4) for j in range(i)], -1, 1)))
    F = np.sort(np.concatenate([c[:, list(q)] for q in CARA]), 1); u, k = np.unique(F, axis=0, return_counts=True)
    # volumen encerrado por la superficie de la malla (teorema de la divergencia, caras rectas) contra la suma de elementos
    o = np.concatenate([np.einsum('nk,nk->n', v[:, a], n[i]) * -A[i] / 3 for i, (a, _, _) in enumerate(CARA)]); ex = (k[np.unique(F, axis=0, return_inverse=True)[1].ravel()] == 1); vol = o[ex].sum()
    w = np.char.startswith(nom[pz], 'w'); t = len(c)
    us = np.unique(c); dup = len(cKDTree(x[us]).query_pairs(1e-4)); rep = t - len(np.unique(np.sort(c[:, :4], 1), axis=0)); assert not dup and not rep, f'{dup} nodos coincidentes, {rep} elementos repetidos'
    print(f'{f}: {t} elementos\n  caras con mas de dos elementos {int((k > 2).sum())}; volumen encerrado / suma de elementos {vol / V.sum():.6f}')
    for q, val, mal in (('jacobiano min/max >= 0,5', jac, jac < .5), ('colapso >= 0,1', col, col < .1), ('estiramiento >= 0,2', est, est < .2), ('sesgo volumetrico <= 0,7', sk, sk > .7), ('diedros 10 a 160 grados', di.min(0), (di.min(0) < 10) | (di.max(0) > 160))):
        print(f'  {q:26s} fuera {int(mal.sum()):6d} ({mal.mean():.2%}), en cordones {int((mal & w).sum()):5d}; mediana {np.median(val):.2f}, peor {val.max() if "sesgo" in q else val.min():.3f}')
