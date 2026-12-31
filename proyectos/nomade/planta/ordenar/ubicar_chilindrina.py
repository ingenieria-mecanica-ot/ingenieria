"""Busca posición y giro en planta de la Chilindrina para que el tambor descargue en la tolva inferior del elevador.
Superficies muestreadas cada PASO mm y distancia al vecino más próximo: una luz informada tiene un error de hasta PASO."""
import pickle, re, sys
import numpy as np
from scipy.spatial import cKDTree
B, PASO = r"C:\ingenieria\planta-20261230" + "\\", 25.0
TAMBOR = np.array([-13182.0, 1954.5])            # centro del tambor motriz en la posición guardada (X, Z)
BOCA = np.array([(-12188.0 - 11438.0) / 2, (381.7 + 1429.0) / 2])


def unicos(i):
    i = i.astype(np.int64) + 2**20
    k = np.unique((i[:, 0] << 42) | (i[:, 1] << 21) | i[:, 2])
    return np.stack([k >> 42, (k >> 21) & (2**21 - 1), k & (2**21 - 1)], 1) - 2**20


def muestra(W, paso=PASO):
    out = []
    W = W.reshape(-1, 3, 3).astype(float)
    N = np.ceil(np.linalg.norm(W - np.roll(W, 1, 1), axis=2).max(1) / paso).clip(1, 800)
    N = (2 ** np.ceil(np.log2(N))).astype(int)                              # potencias de 2: pocos tamaños distintos
    for n in np.unique(N):
        t = W[N == n]
        i, j = np.meshgrid(range(n + 1), range(n + 1))
        k = i + j <= n
        u, v = (i[k] / n)[None, :, None], (j[k] / n)[None, :, None]
        for q in np.array_split(t, max(1, len(t) * u.size // 4_000_000 + 1)):
            out.append(unicos(np.round((q[:, :1] * (1 - u - v) + q[:, 1:2] * u + q[:, 2:] * v).reshape(-1, 3) / (paso / 2))))
    return unicos(np.concatenate(out)) * (paso / 2)


def antecamara():
    W = np.concatenate([w for _, w in pickle.load(open(B + "antec.pkl", "rb"))])
    return np.stack([W[..., 2] - 11819.8, W[..., 1], 15874.8 - W[..., 0]], -1)


def poner(P, g, centro):
    """Gira g grados alrededor del eje vertical del tambor y lleva el tambor a centro (X, Z). g=0: la cinta avanza hacia -Z."""
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g))
    x, z = P[:, 0] - TAMBOR[0], P[:, 2] - TAMBOR[1]
    return np.stack([c * x + s * z + centro[0], P[:, 1], -s * x + c * z + centro[1]], -1)


def avance(g):
    return np.array([-np.sin(np.radians(g)), -np.cos(np.radians(g))])


def sin_pico(n, w):
    """Las bases SKF SNL 524 traen una cara dañada que se malla como un pico de 1.8 m; la pieza real no pasa de 0.41 m."""
    w = w.reshape(-1, 3, 3)
    if "SNL 524 - base" not in n:
        return w
    return w[np.abs(w - np.median(w.reshape(-1, 3), 0)).max((1, 2)) < 300]


def cargar():
    X = [(n, sin_pico(n, w)) for n, w in pickle.load(open(B + "planta.pkl", "rb"))]
    ch = muestra(np.concatenate([w.reshape(-1, 3, 3) for n, w in X if n.startswith("10.09")]))
    S = {}
    for n, w in X:
        if n.startswith("10.09") or not w.size:
            continue
        s = "Tolva inferior" if "Tolva de carga" in n else n.split("/")[0]
        S.setdefault(s, []).append(w.reshape(-1, 3, 3))
    S = {k: muestra(np.concatenate(v)) for k, v in S.items()}
    S["Antecámara real"] = muestra(antecamara())
    return ch, S


def main():
    import os
    if not os.path.exists(B + "muestras.pkl"):
        pickle.dump(cargar(), open(B + "muestras.pkl", "wb"))
    ch, S = pickle.load(open(B + "muestras.pkl", "rb"))
    S = {k: v for k, v in S.items() if "Acopio" not in k}
    print("puntos", len(ch), {k: len(v) for k, v in S.items()}, flush=True)
    K = {k: cKDTree(v) for k, v in S.items()}
    o, h = np.array([-45000.0, -500.0, -30000.0]), 100.0                      # rejilla de ocupación para el primer filtro
    G = np.zeros((600, 60, 600), bool)
    for v in S.values():
        i = np.unique(((v - o) / h).astype(int), axis=0)
        i = i[((i >= 0) & (i < G.shape)).all(1)]
        G[tuple(i.T)] = True
    grueso = np.unique(np.round(ch / 100).astype(int), axis=0) * 100.0

    def ocupados(P):
        i = ((P - o) / h).astype(int)
        i = i[((i >= 0) & (i < G.shape)).all(1)]
        return G[tuple(i.T)].sum()
    print("rejilla lista", len(grueso), flush=True)
    for base in (0, 90, 180, 270):
        R = []
        for dg in np.arange(-20, 20.1, 0.5):
            g = base + dg
            d = avance(g)
            for s in np.arange(-300, 1501, 50):                              # eje del tambor, antes del centro de la boca
                P = poner(grueso, g, BOCA - d * s)
                n = ocupados(P)
                R.append((n, abs(dg), s, g))
        R.sort()
        print("== giro base", base, "| menos choques:", [(int(n), g, int(s)) for n, _, s, g in R[:4]], flush=True)
        for n, _, s, g in R[:2]:
            P = poner(ch, g, BOCA - avance(g) * s)
            m = {k: (int(min(1500, float(t.query(P, distance_upper_bound=1500, workers=-1)[0].min()))), int((t.query(P, distance_upper_bound=15, workers=-1)[0] < 15).sum())) for k, t in K.items()}
            print("  g", g, "s", int(s), {k[:18]: v for k, v in m.items() if v[0] < 1500}, "caja", P.min(0).round().tolist(), P.max(0).round().tolist(), flush=True)


if __name__ == "__main__":
    main()
