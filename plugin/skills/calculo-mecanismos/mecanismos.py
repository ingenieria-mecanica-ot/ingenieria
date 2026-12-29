"""Formulas de mecanismos con su cita. SI: N, mm, MPa, rpm. Uso: python3 mecanismos.py corre los controles contra los ejemplos de los libros.
CMAA = CMAA 70-2015. Shigley = 11a edicion SI. SKF = catalogo Rolling bearings, 2018. Peterson = 2a edicion, 1997."""
from math import pi, sqrt

# --- clase de servicio (CMAA): vida L10h 4.8.2, Kc tabla 4.11.1-2, Sm y Kwl minimo tabla 4.13.3-3
CLASE = {'A': (1250, 1.0, .80, .75), 'B': (2500, 1.015, .90, .75), 'C': (5000, 1.03, 1.0, .80),
         'D': (10000, 1.06, 1.12, .85), 'E': (20000, 1.125, 1.25, .90), 'F': (40000, 1.25, 1.45, .95)}

# --- rueda y riel (CMAA 4.13.3)
def rueda(P, Pmin, D, W, bhn, v, clase):
    """P y Pmin: carga maxima y minima de rueda, sin impacto (N). D: rodadura, W: ancho util del riel (mm), v en m/min.
    Pmin: solo la carga muerta (4.1.1), no el minimo de RISA con viento.
    Kw de la 4.1: (2 max + min) / (3 max). Devuelve (Pe, Padm, uso, rpm, Kwl)."""
    K = 5 * bhn if bhn <= 260 else 1300 * (bhn / 260)**.33                # psi
    Padm = D * W * K * .00689476                                         # N
    rpm = v * 1000 / (pi * D); Kw = (2 * P + Pmin) / (3 * P)
    Cs = (1 + (rpm - 31.5) / 360)**2 if rpm <= 31.5 else 1 + (rpm - 31.5) / 328.5
    Kwl = max(Kw * Cs * CLASE[clase][2], CLASE[clase][3])
    return P * Kwl, Padm, P * Kwl / Padm, rpm, Kwl

# --- eje: Shigley cap. 6 y 7
KA = {'rectificado': (1.38, -.067), 'mecanizado': (3.04, -.217), 'laminado': (38.6, -.650), 'forjado': (54.9, -.758)}   # tabla 6-2
KE = {50: 1., 90: .897, 95: .868, 99: .814, 99.9: .753}                                                                 # tabla 6-4
def limite_fatiga(Sut, d, acabado='mecanizado', conf=99.9):
    """Se = ka kb ke Se' (ec. 6-10, 6-17 a 6-19). Eje que gira, a flexion. Confiabilidad del departamento: 99.9 %."""
    a, b = KA[acabado]; ka = min(a * Sut**b, 1.)                          # la curva no se usa por encima de 1
    if not 7.62 <= d <= 254: raise ValueError('d fuera de la ec. 6-19: 7.62 a 254 mm')
    kb = 1.24 * d**-.107 if d <= 51 else 1.51 * d**-.157
    return ka * kb * KE[conf] * min(.5 * Sut, 700.)
def Kf(Kt, r, Sut, torsion=False):
    """Kf = 1 + (Kt - 1) / (1 + raiz(a / r)) (ec. 6-32 a 6-36)."""
    if not 340 <= Sut <= (1500 if torsion else 1700): raise ValueError('Sut fuera de las ec. 6-35 y 6-36')
    c = (.958, 1.83e-3, 1.43e-6, 4.11e-10) if torsion else (1.24, 2.25e-3, 1.60e-6, 4.11e-10)
    return 1 + (Kt - 1) / (1 + (c[0] - c[1] * Sut + c[2] * Sut**2 - c[3] * Sut**3) / sqrt(r))
def goodman(d, Sut, Se, kf, kfs, Ma=0., Mm=0., Ta=0., Tm=0., di=0.):
    """Factor de seguridad a fatiga, DE-Goodman (ec. 7-6 y 7-7). N·mm. di: agujero de un eje hueco."""
    A = sqrt(4 * (kf * Ma)**2 + 3 * (kfs * Ta)**2); B = sqrt(4 * (kf * Mm)**2 + 3 * (kfs * Tm)**2)
    return pi * d**3 * (1 - (di / d)**4) / 16 / (A / Se + B / Sut)
def diametro(n, Sut, Se, kf, kfs, Ma=0., Mm=0., Ta=0., Tm=0.):
    """Diametro minimo (ec. 7-8). Se depende de d: se itera."""
    return (n / goodman(1., Sut, Se, kf, kfs, Ma, Mm, Ta, Tm))**(1 / 3)
def fluencia(d, Sy, kf, kfs, M, T, di=0.):
    """Factor de seguridad a fluencia con el maximo (ec. 7-15 y 7-16). M y T: medio mas alternado."""
    k = d**3 * (1 - (di / d)**4) * pi; return Sy / sqrt((32 * kf * M / k)**2 + 3 * (16 * kfs * T / k)**2)

# --- eje: CMAA 4.11.4
def cmaa_estatico(Su, sD, sB, tT, tV):
    """Usos: axial y flexion, torsion y corte, combinado (4.11.4.1 e). Tensiones nominales sin impacto.
    Su: rotura promedio. tV = 1.33 V/A en eje macizo y 2 V/A en eje hueco."""
    return (sD + sB) / (Su / 5), (tT + tV) / (Su / 5 / sqrt(3)), sqrt((sD + sB)**2 + 3 * tT**2) / (Su / 5)
def cmaa_fatiga(Sum, Sy, clase, Ksc, KT, KS, sR, tR, sav=0., tav=0.):
    """Uso a fatiga (4.11.4.2 d; con sav = tav = 0 es la c). KT y KS de Peterson (4.1.4). Ksc: 1.4, 1.0 o 0.75. Sum: rotura minima."""
    se = .36 * Sum * Ksc
    return sqrt((sav * se / Sy + KT * sR)**2 + 3 * (tav * se / Sy + KS * tR)**2) / (se / CLASE[clase][1])
def cmaa_fatiga_corte(Sum, clase, Ksc, KST, KSV, tT, tV):
    """Uso a fatiga de torsion mas corte transversal (4.11.4.2 b)."""
    return (KST * tT + KSV * tV) * CLASE[clase][1] * sqrt(3) / (.36 * Sum * Ksc)

def cmaa_diametro(Su, Sum, clase, Ksc, KT, KS, M, T, uso=.8):
    """Diametro minimo de un eje macizo, el que decide: (estatico 4.11.4.1 e, fatiga 4.11.4.2 c con todo alternado). M y T en N mm.
    Falta controlar despues el corte (cmaa_estatico y cmaa_fatiga_corte) y las demas secciones."""
    f = lambda a, b, adm: (16 / pi * sqrt(4 * (a * M)**2 + 3 * (b * T)**2) / (adm * uso))**(1 / 3)
    return f(1, 1, Su / 5), f(KT, KS, .36 * Sum * Ksc / CLASE[clase][1])

# --- rodamiento (SKF, cap. B.3)
def vida(C, P, rpm, rodillos=True):
    """L10h en horas."""
    return 1e6 / (60 * rpm) * (C / P)**(10 / 3 if rodillos else 3)
def baja_velocidad(d, D, rpm):
    """Alerta de baja velocidad, n·dm < 10 000: calcular kappa. Con kappa < 0.1 se elige por carga estatica, no por horas (B.3)."""
    return rpm * (d + D) / 2 < 10000

# --- chaveta (Shigley 7-7)
def chaveta(T, d, b, ha, Sy, n):
    """Largo util minimo por corte y por aplastamiento. ha: altura real de apoyo, la menor entre eje y cubo.
    Es h/2 solo si el chavetero entra media altura. Sy: el menor de chaveta, eje y cubo (criterio propio; el libro usa la chaveta)."""
    F = 2 * T / d; return F * n / (.577 * Sy * b), F * n / (Sy * ha)

# --- ajuste prensado (Shigley 7-8, ec. 7-39 a 7-49), mismo acero
def ajuste(delta, d, do, di, L, f, E=207e3):
    """delta: interferencia en diametro. Devuelve (presion, fuerza axial, par, von Mises en el agujero del cubo).
    Von Mises junta la tangencial con la radial -p (ec. 7-47); se compara con Sy del cubo. El eje hueco se controla aparte."""
    p = E * delta / (2 * d**3) * (do**2 - d**2) * (d**2 - di**2) / (do**2 - di**2); st = p * (do**2 + d**2) / (do**2 - d**2)
    return p, pi * f * p * L * d, pi / 2 * f * p * L * d**2, sqrt(st**2 + st * p + p**2)

# --- motor de traslacion (CMAA 5.2.9.1.2.1)
def motor(m, v, a, f, Kt, Ks, E=.9, Nr_Nf=1.):
    """m en kg, v en m/min, a en m/s2, f en lb/ton (tabla D), Ks (tabla E, segun clase y mando). Potencia en kW.
    Vale para el carro tambien al aire libre (5.2.9.1.2.4). El puente al aire libre: el mayor entre esta y motor_viento."""
    W, V, A = m / 907.185, v / .3048, a / .3048
    return (f + 2000 * A * (1.05 + A / 7.5) / (32.2 * E)) / (33000 * Kt) * W * V * Ks * Nr_Nf * .7457
def motor_viento(m, v, f, Ks, area, p=239.4, E=.9):
    """Puente al aire libre: 0.75 (HPfr + HPw) Ks (5.2.9.1.2.3). area en m2, p en Pa; 239.4 = 5 lb/ft2, si no hay velocidad de viento."""
    W, V = m / 907.185, v / .3048
    return .75 * (W * V * f / 33000 + p / 47.8803 * area / .3048**2 * V / (33000 * E)) * Ks * .7457

if __name__ == '__main__':
    ok = lambda x, y, tol=.01: abs(x / y - 1) <= tol or exit(f'No coincide: {x} contra {y}')
    Se = limite_fatiga(724, 27.94, conf=99); ok(Se, 186.75)                                                             # Shigley, ej. 7-1
    ok(goodman(27.94, 724, Se, 1.58, 1.37, Ma=142354.8, Tm=124278.), 1.52)
    ok(diametro(1.52, 724, Se, 1.58, 1.37, Ma=142354.8, Tm=124278.), 27.94)
    ok(Kf(1.68, 2.79, 724), 1.58, .02); ok(Kf(1.42, 2.79, 724, True), 1.37, .02)                               # q se lee de un grafico
    a, b = chaveta(30e6 / (2 * pi * 600 / 60), 36.513, 9.525, 9.525 / 2, 372, 1.5); ok(a, 19.05, .02); ok(b, 22.1, .02)      # ej. 7-6
    ok(rueda(1., 1., 10 * 25.4, 1.25 * 25.4, 260, 20, 'C')[1] / 4.44822, 10 * 1.25 * 1300)                     # P = D W K
    ok(vida(100, 100, 1e6 / 60), 1.); ok(cmaa_fatiga(570, 310, 'A', 1., 1., 1., .36 * 570, 0), 1.)
    p, Fa, T, sh = ajuste(.05, 50, 100, 0, 50, .1); ok(p, 77.625); ok(T, Fa * 25)                                    # p = E delta / 2d (1 - d2/do2)
    ok(ajuste(.05, 85, 130, 0, 50, .1)[3] / ajuste(.05, 85, 130, 0, 50, .1)[0], 3.117)
    ok(fluencia(27.94, 565.39, 1.58, 1.37, 142354.8, 124278.), 4.50)                                          # ej. 7-1
    ok(cmaa_estatico(500, 0, 100, 50, 0)[2], 1.3229); ok(cmaa_fatiga_corte(500, 'A', 1., 1., 1., 180 / sqrt(3), 0), 1.)
    de, df = cmaa_diametro(600, 570, 'F', .75, 1.8, 1.5, 3e6, 1e6); s = lambda d: (32 * 3e6 / pi / d**3, 16 * 1e6 / pi / d**3)
    ok(cmaa_estatico(600, 0, *s(de), 0)[2], .8); ok(cmaa_fatiga(570, 310, 'F', .75, 1.8, 1.5, *s(df)), .8)
    F = 20000 * (9.80665 * 15 / 2000 + .1 * (1.05 + .1 / .3048 / 7.5) / .9)                                   # la misma cuenta, con fuerzas en N
    ok(motor(20000, 20, .1, 15, 1.5, 1.), F * 20 / 60 / 1.5 / 1000)
    ok(motor_viento(20000, 20, 15, 1., 10), .75 * (20000 * 9.80665 * 15 / 2000 + 2394 / .9) * 20 / 60 / 1000)
    assert baja_velocidad(80, 140, 32) and not baja_velocidad(80, 140, 1500)
    print('Controles: bien')
