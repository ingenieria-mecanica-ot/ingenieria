"""Placas del cilindro para el Rexroth CDT3MP1/80/36/100, LY 105 (perno inferior Ø28 en la horquilla de 40; ojo superior con rótula, 28 de ancho, perno Ø40).
Superior: EN7 a ⅞" (afuera de la placa del anclaje) y una segunda rama de ⅝" por adentro, con un separador entre las dos; perno a doble corte.
Inferior: la EN11 de hoy con agujero de 29 y un disco EN13 por cada cara.
Fuerza: M131 y M132, RISA V27 Pistón, máximo ×ν de una sola combinación. Resistencia AISC 360-22 (mismas fórmulas de memorias/carro/lib/pivotes.py); fatiga, rango del caso I sin ν.
El modelo de cilindro no está definido (D-CR35): sirve para dibujar, no para cortar. Uso: python3 soporte_rexroth.py [N en kN]"""
import sys, math, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'memorias/carro/lib'))
import pivotes as P
N = float(sys.argv[1]) if len(sys.argv) > 1 else 60.7
T, TE, SEP, OJO = 15.88, 22.23, 31.75, 28.0                     # rama interior y EN11 ⅝", EN7 ⅞"; separador = dos ⅝"; ancho del ojo
DS, DHS, RS = 40.0, 41.0, 50.0                                  # perno y agujero superior, lóbulo
DI, DHI, RI, RD, TD = 28.0, 29.0, 36.0, 32.0, 9.53              # perno, agujero, radio de EN11 y de EN13, espesor del disco
XE = 625.4                                                      # cara interior de EN7, sobre la placa del anclaje (STEP V8)
X_OJO = XE - SEP / 2; J = (SEP - OJO) / 2                       # eje del ojo y luz por lado
SUP, INF = np.array([1870.55, 210.0]), np.array([1440.0, -255.0]); BUL = np.array([[1911.25, 459.3], [1961.25, 545.9], [1997.85, 409.3], [2047.85, 495.9]])
e = (SUP - INF) / np.linalg.norm(SUP - INF)
R = {}
def pon(k, u): R[k] = float(u)
# 1) ramas de arriba: media fuerza en cada una más lo que da la luz del ojo si se arrima a una rama (palanca entre ramas)
l = SEP + (T + TE) / 2; f = .5 + (J + (TE - T) / 4) / l                                     # fracción de la rama más cargada
for n, u in P.oreja(N * f, DS, DHS, [(T, RS - DHS / 2)], RS - DHS / 2).items(): pon('rama superior: ' + n, u)
a = T / 2 + J + OJO / 4; M = N / 2 * a / 1e3                    # flexión del perno: apoyos en el medio de cada rama, carga en los cuartos del ojo
pon('perno Ø40: corte', N * f / (.75 * .563 * P.FUP * math.pi * DS ** 2 / 4 / 1e3)); pon('perno Ø40: flexión', M / (.9 * P.FYP * DS ** 3 / 6 / 1e6))
# 2) separador a las dos ramas: filete de 6 en los dos cantos largos (90) de cada cara
a6, h, b = 6 * .707, 40.0, 90.0; V = N * f * 1e3; m = V * (SEP / 2 + T / 2)
q = math.hypot(V / (2 * b), m / h / b); pon('filete z6 del separador', q / (.75 * .6 * 482 * a6))
# 3) EN7 arriba del separador: toda la fuerza con la excentricidad al eje del ojo; ancho = el largo del separador, sin abrir (EN7 tiene 190 ahí)
exc = XE + TE / 2 - X_OJO; W = 90.0
pon('EN7 sobre el separador: axil y flexión fuera del plano (H1-1)', (lambda Pr, Mr: Pr + 8 / 9 * Mr if Pr >= .2 else Pr / 2 + Mr)(N * 1e3 / (.9 * P.FY * W * TE), N * 1e3 * exc / (.9 * P.FY * W * TE ** 2 / 4)))
# 4) bulones: fuerza en el plano con su excentricidad, y momento fuera del plano sobre las dos filas
F = -N * e; c = BUL.mean(0); fila = abs((BUL - c) @ e); s = 2 * fila.min()
vb, tb = P.bulones_plano(F[0], F[1], SUP, BUL, 0.0, N * exc, s)
for n, u in P.m20(vb, tb, TE).items(): pon(n, u)
print('corte y tracción por bulón', round(vb, 1), round(tb, 1), 'kN; separación entre filas', round(s, 1))
# 5) abajo: EN11 con dos discos
cap = [(T, RI - DHI / 2), (TD, RD - DHI / 2), (TD, RD - DHI / 2)]
for n, u in P.oreja(N, DI, DHI, cap, RD - DHI / 2).items(): pon('EN11 con dos EN13: ' + n, u)
for n, u in P.oreja(N, DI, DHI, [(T, RI - DHI / 2)], RI - DHI / 2).items(): pon('EN11 sola: ' + n, u)
luz = (40 - T - 2 * TD) / 2; brazo = 10 + luz + (T + 2 * TD) / 4      # horquilla de EW 20 por rama
for n, u in P.pasador(N, DI, brazo / 2).items(): pon('perno Ø28: ' + n, u)
print('eje del ojo x', round(X_OJO, 1), 'luz por lado', round(J, 2), 'excentricidad a EN7', round(exc, 1), 'luz de la horquilla de abajo por lado', round(luz, 2), 'inclinación', round(math.degrees(math.atan((612.5 - X_OJO) / 539)), 2), '°')
for k, u in sorted(R.items(), key=lambda z: -z[1]): print(f'{u:.2f}', k)
dN = 4.8                                                         # rango de la fuerza en el caso I, sin ν (cilindro_sin_traba.py)
print('fatiga, EN7 en el pie del separador: rango', round(dN * 1e3 / W / TE + dN * 1e3 * exc * 6 / W / TE ** 2, 1), 'MPa')
