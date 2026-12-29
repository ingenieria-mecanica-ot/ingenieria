"""Selección del cilindro de regulación en el catálogo Bosch Rexroth RE 17051, ed. 2022-10 (serie CDT3, tirantes, ISO 6020-2).
Demanda: memoria regulacion-punta-cilindros (C2, un cilindro con las dos cargas) y recorrido entre pernos del visor (606.4 a 660.7 mm)."""
import math
F, LMIN, LMAX, P = 10.89 * math.pi / 4 * (80**2 - 36**2) / 1e3, 606.4, 660.7, 160.   # kN sin ν; mm; bar nominal
CAT = {  # Ø pistón: (XC de MP1 p.27, vástagos p.7, (rosca KK, CH y Fadm de la CGKA p.34), carrera admisible por pandeo a 160 bar y 0° p.41, por vástago)
    63: (200, (28, 36, 45), ('M20x1.5', 85, 39.9), (150, 375, 555)),
    80: (229, (36, 45, 56), ('M27x2', 105, 57.6), (210, 470, 685)),
    100: (257, (45, 56, 70), ('M33x2', 130, 90.4), (280, 590, 855))}
print('tiro necesario', round(F, 1), 'kN sin ν')
for D, (XC, rods, (kk, ch, fadm), pan) in CAT.items():
    for d, lim in zip(rods, pan):
        T = math.pi / 4 * (D**2 - d**2) * P / 1e4
        for X in (180, 200, 220):
            c, a = XC + ch + X, XC + ch + 2 * X
            if D == 80 and d == 36 or X == 200:
                print(D, d, X, 'uso', round(F / T, 2), 'bar', round(F / T * P), 'rótula', round(F / fadm, 2), 'cerrado', c, 'abierto', a, 'margen', round(LMIN - c, 1), round(a - LMAX, 1), 'pandeo', X <= lim)
c = 229 + 105 + 200; assert c < LMIN and c + 200 > LMAX and F / 64.1 < .8 and 200 <= 210

# Configurador de Bosch Rexroth (29 dic 2026): código válido CDT3MP1/80/36/200Z3X/B11CFUMWWWWW.
# Su cálculo técnico, con 150 bar, 43.7 kN de tiro y de empuje, 0° y uso cuasiestático:
#   presión de tiro 109 bar (igual a la de este script); factores de seguridad: pandeo 6.8 con la carga
#   y 4.0 con 150 bar; flexión 4.6 y 3.3; cabeza articulada 3.6 y 2.1; ciclos sin restricción.
# El CAD se pide en el mismo sitio con un formulario (nombre, correo y empresa).
