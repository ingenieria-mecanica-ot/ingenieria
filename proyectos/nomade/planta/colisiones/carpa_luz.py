"""Luz y penetración contra la cara interior de la carpa. Interior: lo que ve un rayo desde el eje de la carpa (Z=0, Y=3 m) en el plano de cada X.
Positivo = luz libre; negativo = se pasa de la cara interior (distancia a la tela más cercana)."""
import numpy as np
from scipy.spatial import cKDTree
from recorridos import puntos as densifica
PA = 'C:/ingenieria/planta-20261230/'
C = np.load(PA + 'carpa-planta.npy')


TELA = densifica(C, 60.0); ARBOL = cKDTree(TELA); EJE = np.array([0.0, 3000.0, 0.0]); LIM = (-19000.0, 18500.0)


def dentro(P):
    """True si el segmento desde el eje (mismo X, recortado a LIM) hasta el punto no corta la tela."""
    ok = np.ones(len(P), bool); O = np.repeat(EJE[None], len(P), 0); O[:, 0] = P[:, 0].clip(*LIM); D = P - O
    lo, hi = np.minimum(O, P), np.maximum(O, P); a, e1, e2 = C[:, 0], C[:, 1] - C[:, 0], C[:, 2] - C[:, 0]; tl, th = C.min(1), C.max(1)
    for k in range(len(P)):
        c = np.nonzero(((th >= lo[k]) & (tl <= hi[k])).all(1))[0]
        if not len(c): continue
        h = np.cross(D[k], e2[c]); d = (e1[c] * h).sum(1); d = np.where(abs(d) < 1e-9, np.nan, d); s = O[k] - a[c]; u = (s * h).sum(1) / d; q = np.cross(s, e1[c]); v = (D[k] * q).sum(1) / d; t = (e2[c] * q).sum(1) / d
        ok[k] = not ((u >= 0) & (v >= 0) & (u + v <= 1) & (t >= 0) & (t <= 1)).any()
    return ok


def exacta(p):
    """Distancia exacta del punto p a la tela."""
    a, b, c = C[:, 0], C[:, 1], C[:, 2]; N = np.cross(b - a, c - a); N /= np.linalg.norm(N, axis=1)[:, None].clip(1e-9); h = ((p - a) * N).sum(1); q = p - h[:, None] * N
    ins = np.ones(len(C), bool); e = np.full(len(C), np.inf)
    for u, v in ((a, b), (b, c), (c, a)):
        ins &= (np.cross(v - u, q - u) * N).sum(1) >= -1e-9; w = v - u; t = (((p - u) * w).sum(1) / (w * w).sum(1).clip(1e-9)).clip(0, 1); e = np.minimum(e, np.linalg.norm(p - u - t[:, None] * w, axis=1))
    return float(np.where(ins, abs(h), e).min())


def luz(T, paso=80.0, cerca=2500.0):
    """(luz mínima con signo en mm, punto, fracción afuera de los puntos cercanos) de una malla en coordenadas de planta."""
    P = np.unique(densifica(T, paso).round(0), axis=0); d, _ = ARBOL.query(P, workers=8); k = np.argsort(d); k = k[d[k] < cerca]
    if not len(k): j = d.argmin(); return round(exacta(P[j])), P[j].tolist(), 0.0
    if len(k) > 5000: k = np.r_[k[:1500], k[1500:][:: max(1, (len(k) - 1500) // 3500)]]
    ins = dentro(P[k]); s = np.where(ins, d[k], -d[k]); j = s.argmin()
    return round((1 if ins[j] else -1) * exacta(P[k][j])), P[k][j].tolist(), round(float((~ins).mean()), 3)


if __name__ == '__main__':
    print('autocontrol', dentro(np.array([[0, 3000, 5000.], [0, 14000, 14000.], [0, 20000, 0.], [25000, 1500, 11000.], [-15000, 1500, 18000.]])), 'esperado T F F F T')
    for n in ('arco1', 'arco2', 'acopio'):
        T = np.load(PA + n + '-tri.npy').astype(float)
        for l, m in (('Z+', T[..., 2].mean(1) > 0), ('Z-', T[..., 2].mean(1) < 0)): print(n, l, luz(T[m]))
