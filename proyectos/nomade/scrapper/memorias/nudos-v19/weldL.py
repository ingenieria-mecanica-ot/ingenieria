"""Cordón de la cartela G8 como grupo en L: filete doble contra la cara (cordón o ala del riel)
más filete doble contra la columna 50×50 (método elástico de grupo de soldaduras, línea de
garganta). Coordenadas desde el nudo de RISA O: x a lo largo del puente (signo s del lado de
la Pratt), y vertical (sy = +1 nudo A, chapa sobre la cara; sy = -1 nudo B, chapa bajo el ala).
Todas las tensiones en MPa, F en kN, M en kN·m.
"""
import numpy as np
X, Yv, Z = np.eye(3)
L1, L2, x0, yf = 186.33, 144.47, 25.0, 60.0   # cara, columna, media columna, cara desde O (STEP)


def grupo(a):
    # segmentos (p0, p1) en el plano (x, y) con s = sy = +1
    seg = [((x0, yf), (x0 + L1, yf)), ((x0, yf), (x0, yf + L2))]
    Ls = np.array([L1, L2]); mid = np.array([[(p[0] + q[0]) / 2, (p[1] + q[1]) / 2] for p, q in seg])
    c = (Ls[:, None] * mid).sum(0) / Ls.sum()
    A = 2 * a * Ls.sum()
    Ix = 2 * a * (L1 * (yf - c[1])**2 + L2**3 / 12 + L2 * (mid[1, 1] - c[1])**2)   # sobre eje x por c
    Iy = 2 * a * (L1**3 / 12 + L1 * (mid[0, 0] - c[0])**2 + L2 * (x0 - c[0])**2)
    return c, A, Ix, Iy, Ix + Iy


PTS = [('cara', x0, yf), ('cara', x0 + L1, yf), ('col', x0, yf + L2)]


def tens(F, M, s, sy, a):
    """Lista de (sigma, tau) en los extremos del grupo; sigma + tracción normal a la cara del filete."""
    c, A, Ix, Iy, J = grupo(a)
    C = np.array([s * c[0], sy * c[1], 0.0])
    MC = M + np.cross(-C, F) / 1000
    fx, fy, fz = F @ X * 1e3, F @ Yv * 1e3, F @ Z * 1e3
    mz, mx, my = MC @ Z * 1e6, MC @ X * 1e6, MC @ Yv * 1e6
    out = []
    for kind, px, py in PTS:
        dx, dy = s * (px - c[0]), sy * (py - c[1])            # del centroide al punto, ejes globales
        vx = fx / A - mz * dy / J                             # en el plano de la chapa
        vy = fy / A + mz * dx / J
        vz = fz / A + mx * dy / Ix - my * dx / Iy             # fuera del plano
        if kind == 'cara':      # normal a la cara: vertical; la chapa tira de la cara si vy*sy > 0
            out.append((vy * sy, np.hypot(vx, vz)))
        else:                   # normal a la columna: x; la chapa tira de la columna si vx*s > 0
            out.append((vx * s, np.hypot(vy, vz)))
    return out, MC


if __name__ == '__main__':
    c, A, Ix, Iy, J = grupo(0.707 * 4.5)
    d = abs(c[0] * 0.690 - c[1] * 0.724)
    print('centroide', c.round(1), 'distancia del eje de la Pratt al centroide (mm)', round(d, 1))


def reparto(F, M, s, sy, a):
    """Fuerzas (kN) que el grupo en L pasa a cada pared, normales a ella, con el mismo reparto
    elástico: cara completa, mitad más cargada de la cara y cara de la columna (+ = tira de la pared)."""
    c, A, Ix, Iy, J = grupo(a)
    C = np.array([s * c[0], sy * c[1], 0.0])
    MC = M + np.cross(-C, F) / 1000
    fx, fy, mz = F @ X * 1e3, F @ Yv * 1e3, MC @ Z * 1e6
    q = lambda px: 2 * a * (fy / A + mz * s * (px - c[0]) / J) * sy     # N/mm sobre la cara
    def integ(p0, p1):     # q es lineal: trapecio exacto
        return (q(p0) + q(p1)) / 2 * (p1 - p0) / 1e3
    h1, h2 = integ(x0, x0 + L1 / 2), integ(x0 + L1 / 2, x0 + L1)
    ymid = yf + L2 / 2
    Pcol = 2 * a * L2 * (fx / A - mz * sy * (ymid - c[1]) / J) * s / 1e3
    return h1 + h2, max(abs(h1), abs(h2)), Pcol
