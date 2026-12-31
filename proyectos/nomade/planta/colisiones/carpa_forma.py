"""Forma real de la carpa en coordenadas de planta (mm), desde carpa.stl (pulgadas, corrido a positivos en y, z) y la posición del componente."""
import numpy as np
PA = 'C:/ingenieria/planta-20261230/'
d = open(PA + 'carpa.stl', 'rb').read(); n = int.from_bytes(d[80:84], 'little')
T = np.frombuffer(d[84:], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), count=n)['v'].astype(float) * 25.4
x, y, z = T[..., 0], T[..., 1] - 34063.2, T[..., 2] - 1165.0
P = np.stack([y + 12963.0, z + 1165.0, x - 19750.0], axis=-1)
np.save(PA + 'carpa-planta.npy', P)
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    V = P.reshape(-1, 3); print(V.min(0).round(1), V.max(0).round(1), 'esperado -21100.2 0 -15839.6 / 20830.7 15176.5 15883.6')
    f, A = plt.subplots(2, 2, figsize=(15, 11)); C = P[:, [0, 1, 2, 0]]
    def dib(ax, i, j, s):
        s_ = np.nonzero(s)[0]; L = C[s_][:, :, [i, j]]; ax.plot(*np.concatenate([np.r_[q, [[np.nan] * 2]] for q in L]).T, lw=.25, color='k'); ax.set_aspect('equal'); ax.grid(alpha=.4)
    dib(A[0, 0], 2, 1, np.ones(len(P), bool)); A[0, 0].set_title('frente: Z, Y'); dib(A[0, 1], 0, 1, np.ones(len(P), bool)); A[0, 1].set_title('costado: X, Y'); dib(A[1, 0], 0, 2, np.ones(len(P), bool)); A[1, 0].invert_yaxis(); A[1, 0].set_title('planta: X, Z')
    m = P[..., 0].mean(1); dib(A[1, 1], 2, 1, abs(m) < 1500); A[1, 1].set_title('corte |X|<1500')
    plt.tight_layout(); plt.savefig(PA + 'q.png', dpi=75)
