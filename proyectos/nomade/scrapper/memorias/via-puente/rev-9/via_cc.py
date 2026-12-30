"""Vía del puente: riel como viga sobre apoyo elástico continuo, con fórmulas cerradas.
Fuente: Roark's Formulas for Stress and Strain, 7.ª ed., §8.5 y tabla 8.6 (caso 10: carga en viga infinita; caso 1: carga a la
distancia a de un extremo libre). Signos de Roark: flecha positiva hacia arriba, momento positivo si comprime la fibra superior."""
from math import exp, cos, sin, cosh, sinh, pi

E_AC, I_R = 210e9, 531e-8            # Pa, m4 (riel A75, DIN 536-1)

def beta(kl):                        # tabla 8.5, notación: beta = (b_o k_o / 4EI)^(1/4), con b_o k_o = kl [N/m2]
    return (kl / (4 * E_AC * I_R)) ** 0.25

def infinita(W, b, x):
    """Caso 10. x = distancia a la carga. Devuelve (flecha hacia abajo [m], momento [N m], + comprime arriba)."""
    u = b * abs(x)
    return W / (8 * E_AC * I_R * b**3) * exp(-u) * (cos(u) + sin(u)), W / (4 * b) * exp(-u) * (cos(u) - sin(u))

def extremo(W, b, a, x):
    """Caso 1, extremo izquierdo libre, carga a la distancia a del extremo; x desde el extremo. Mismas salidas."""
    EI = E_AC * I_R
    A1, A2 = 0.5 * exp(-b * a) * cos(b * a), 0.5 * exp(-b * a) * (sin(b * a) - cos(b * a))
    yA, tA = -W / (EI * b**3) * A1, -W / (EI * b**2) * A2
    u = b * x; F1, F2 = cosh(u) * cos(u), cosh(u) * sin(u) + sinh(u) * cos(u); F3, F4 = sinh(u) * sin(u), cosh(u) * sin(u) - sinh(u) * cos(u)
    y, M = yA * F1 + tA / (2 * b) * F2, -yA * 2 * EI * b**2 * F3 - tA * EI * b * F4
    if x > a:
        v = b * (x - a)
        M += -W / (2 * b) * (cosh(v) * sin(v) + sinh(v) * cos(v)); y += -W / (4 * EI * b**3) * (cosh(v) * sin(v) - sinh(v) * cos(v))
    return -y, M

if __name__ == '__main__':           # control: lejos del extremo, el caso 1 da lo mismo que el caso 10 (Roark: beta·a > 3)
    b = beta(36e6); a = 6 / b
    for d in (0, 0.3, 1.0):
        p, q = extremo(1e5, b, a, a + d), infinita(1e5, b, d)
        assert abs(p[0] - q[0]) < 2e-3 * q[0] + 1e-9 and abs(p[1] - q[1]) < 2e-3 * abs(infinita(1e5, b, 0)[1]), (d, p, q)
    print('control caso 1 = caso 10: bien')
