"""Método de la fuerza uniforme generalizado (barras no ortogonales), Tamboli 3.ª ed., fig. 2.20.
Comprueba equilibrio y reproduce el ejemplo de la fig. 2.24 (kips, pulgadas: unidades del libro)."""
from math import sin, cos, tan, atan, radians, hypot, isclose


def ufm(P, th, g, eb, ec, beta):
    """th: ángulo de la diagonal con la vertical; g: inclinación de la barra «columna» (rad)."""
    a = eb*(tan(th) - tan(g)) - ec/cos(g) + beta*(cos(g)*tan(th) - sin(g))
    r = hypot(a + eb*tan(g) + beta*sin(g) + ec/cos(g), eb + beta*cos(g))
    return dict(alpha=a, r=r, Vb=eb/r*P, Hb=(a + eb*tan(g))/r*P, Vc=beta*cos(g)/r*P,
                Hc=(beta*sin(g) + ec/cos(g))/r*P)


if __name__ == '__main__':
    for g in (0.0, 0.2, 0.31):                                   # equilibrio en general
        f = ufm(100, radians(50), g, 60, 60, 150)
        assert isclose(f['Hb'] + f['Hc'], 100*sin(radians(50))) and isclose(f['Vb'] + f['Vc'], 100*cos(radians(50)))
    th, g = atan(0.7454), radians(17.7)
    f = ufm(920, th, g, 7, 7, 55.07)
    print({k: round(v, 1) for k, v in f.items()})
    assert abs(f['alpha'] - 18.0) < 0.1                          # el libro: alpha = 18,0
    M, L = 569, 70                                               # par en el borde: fuerza equivalente
    print('Vs =', round(M/(L/2), 1), ' N_equiv =', round(86.6 + 2*M/(L/2), 1))   # el libro: 16,2 y 119
