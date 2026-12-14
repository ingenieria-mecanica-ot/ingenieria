"""Ejes locales de RISA y fuerza de cada extremo de barra sobre el nudo, en ejes globales (x luz, y vertical, z lateral).
Convención (misma que _cargas-v19/iface.py): x local de I a J; barra vertical: z = ±Z global; si no, z = x × Y.
Se controla por equilibrio de nudos libres en controles() (el residuo tiene que ser ~0)."""
import numpy as np
from cargas import topologia
Y = np.array([0, 1., 0]); Z = np.array([0, 0, 1.])
NUD, BAR = topologia()


def ejes(m, N=NUD, M=BAR):
    I, J, _ = M[m]
    x = N[J] - N[I]; x = x / np.linalg.norm(x)
    if abs(abs(x @ Y) - 1) < 1e-6:
        z = Z if x @ Y > 0 else -Z; y = np.cross(z, x)
    else:
        z = np.cross(x, Y); z /= np.linalg.norm(z); y = np.cross(z, x)
    return x, y, z


def sobre_nudo(v, m, e):
    """Fuerza y momento (globales) que el extremo e de la barra m ejerce SOBRE el nudo, con v = (N,Vy,Vz,T,My,Mz) de RISA."""
    x, y, z = ejes(m); sg = -1 if e == 'I' else 1
    return sg * (v[0] * x + v[1] * y + v[2] * z), sg * (v[3] * x + v[4] * y + v[5] * z)


def controles(E, nudos=('N204', 'N46', 'N13'), lcs=(8, 30, 60)):
    for n in nudos:
        for lc in lcs:
            F = np.zeros(3); Mo = np.zeros(3)
            for m, (I, J, s) in BAR.items():
                for e, nn in (('I', I), ('J', J)):
                    if nn == n and (lc, m, e) in E:
                        f, mm = sobre_nudo(E[(lc, m, e)], m, e); F += f; Mo += mm
            print(n, lc, 'residuo F', np.round(F, 3), 'M', np.round(Mo, 3))


if __name__ == '__main__':
    from cargas import extremos
    controles(extremos()['CENTRADO_40'])


def tubo(b, t, n=4000):
    """Tubo cuadrado con radio exterior 2t e interior t (criterio del proyecto, copia de _cargas-v19/v19lib.tubo):
    A, I, S por integración numérica de la sección."""
    ro, ri = 2 * t, t
    x = (np.arange(n) + 0.5) / n * b - b / 2
    X, Yg = np.meshgrid(x, x)
    def dentro(h, r):
        qx, qy = np.abs(X) - (h - r), np.abs(Yg) - (h - r)
        return (np.abs(X) <= h) & (np.abs(Yg) <= h) & ~((qx > 0) & (qy > 0) & (qx**2 + qy**2 > r**2))
    m = dentro(b / 2, ro) & ~dentro(b / 2 - t, ri)
    dA = (b / n) ** 2
    A = m.sum() * dA; I = (Yg[m] ** 2).sum() * dA
    return dict(A=A, I=I, S=I / (b / 2))
