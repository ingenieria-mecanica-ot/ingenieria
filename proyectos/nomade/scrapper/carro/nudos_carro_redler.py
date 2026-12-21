"""Nudos carro–redler con horquilla, lengua y perno a doble corte, con los ejes concurrentes (pedido de Fede, 21 dic,
con la foto de referencia de la base articulada). El mismo concepto en los dos nudos: la HORQUILLA va del lado del
redler (rama exterior = placa abulonada al anclaje del redler, rama interior paralela, separador que hace de tope
contra el canto de la placa ⅝″ del redler) y la LENGUA del lado de la estructura o del tensor / cilindro.

Lámina 1, nudo inferior (pivote): la lengua es la placa ⅝″ pasante por el larguero y la columna (concepto del puente,
Fede 21 dic 15:04), con ranuras de t + 2.
  A. corte por el plano vertical que contiene el eje del perno (u = x − 612,5, y);
  B. vista lateral desde afuera del carro (z, y).
Lámina 2, nudo superior: la lengua es el ojo del tensor o la rótula ER05 del cilindro.
  C. corte horizontal por el eje del perno (u, z), visto desde arriba.

Geometría del STEP «10.04 - Carro Redler - Tensores 2» (21 dic). Anclaje 4xM20 del redler (Tercero): placa ⅝″ en
x 609,5–625,4; agujeros Ø22 abajo en (y, z) = (966, 734), (1016, 820), (1052, 684), (1102, 770). Perno pivote en
(800, 750). Contorno de la placa pasante: `datos-cad19/contornos_nudo.json` (en30_nueva), vértice superior bajado a
y 872 para que pase bajo el separador. Esquemático para mostrar la idea: lo que se fabrica sale del CAD.
Uso: python3 nudos_carro_redler.py [carpeta_salida]
"""
import os, sys, json, math
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from tikz_plano import P
import agarre_superior as AS

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, '..', 'artefactos', 'carro-redler', 'planos')
f = lambda v, d=0: f'{v:.{d}f}'.replace('.', ',')
_t = lambda pt: f'({pt[0]:.2f},{pt[1]:.2f})'

X0 = 612.5
T1, T58, T34 = 25.4, 15.9, 19.05
PLACA_U = (609.5 - X0, 625.4 - X0)            # placa ⅝″ del anclaje del redler (Tercero), u −3 a 12,9
PLACA_Y = (891.0, 1186.0)
M20 = [(966, 734), (1016, 820), (1052, 684), (1102, 770)]
PIN = (800.0, 750.0)                           # (y, z)
D_P, R_L = 40.0, 50.0
# horquilla inferior del lado del redler
EN2_U = (PLACA_U[1], PLACA_U[1] + T1)         # rama exterior = placa de enganche, abulonada al anclaje
SEP_U = (EN2_U[0] - T34, EN2_U[0])            # separador ¾″
INT_U = (SEP_U[0] - T1, SEP_U[0])             # rama interior
LEN_U = (sum(SEP_U) / 2 - T58 / 2, sum(SEP_U) / 2 + T58 / 2)   # placa pasante ⅝″ (lengua), centrada en la horquilla
SEP_Y = (PLACA_Y[0] - 31.0, PLACA_Y[0] - 1.0)  # separador: 1 mm (laina) bajo el canto de la placa ⅝″
SEP_Z = (700.0, 800.0)                         # separador: 100 de largo, centrado en el ojo
TOPE_Y = (PLACA_Y[1] + 1.0, PLACA_Y[1] + 1.0 + T34)   # tope superior ¾″ sobre el canto de arriba
LARG_Y, LARG_ZE = (660.0, 740.0), 790.0        # larguero 80×80 (cara superior y 740, extremo z 790)
COL_Z = (710.0, 790.0)
C = json.load(open(os.path.join(H, 'datos-cad19', 'contornos_nudo.json')))
PLACA = [(y, z) for y, z in C['en30_nueva']]
PLACA[2] = (872.0, PLACA[2][1])                # vértice superior de la toma de la diagonal (882 → 872)


def y_borde(z):
    """Altura del borde superior de la placa pasante entre el vértice (872; 532) y el lóbulo (850; 743)."""
    (y0, z0), (y1, z1) = PLACA[2], PLACA[3]
    return y0 + (z - z0) / (z1 - z0) * (y1 - y0)


assert PIN[0] + R_L < SEP_Y[0] - 5                          # el lóbulo de la placa gira sin tocar el separador
assert y_borde(SEP_Z[0]) < SEP_Y[0] - 4                      # el borde de la placa pasa debajo del separador
assert abs(sum(LEN_U) / 2) < 4                               # excentricidad respecto del plano de la estructura < 4 mm
assert LEN_U[0] - SEP_U[0] > 1 and SEP_U[1] - LEN_U[1] > 1   # luz > 1 mm por lado


def tubo_corte(p, u0, y0, w, h, t=6.35, ranura=None):
    p.rect(u0, y0, w, h, 'corte'); p.rect(u0 + t, y0 + t, w - 2 * t, h - 2 * t, 'ajena')
    if ranura:                                                # ranura de la placa pasante (blanca)
        p.rect(ranura[0], y0, ranura[1] - ranura[0], h, 'ajena')


def corte_inferior(p):
    """A. Corte por el plano z = 750 (eje del perno), visto desde la cabeza del redler. Horizontal u, vertical y."""
    q = lambda uu, y: (uu, y)
    rn = (LEN_U[0] - 1, LEN_U[1] + 1)
    # estructura: larguero y columna 80×80 en corte (el plano z = 750 corta a los dos), placa ⅝″ pasante
    tubo_corte(p, -40, LARG_Y[0], 80, 80, ranura=rn)
    tubo_corte(p, -40, 520, 80, LARG_Y[0] - 520, ranura=rn)
    p.rect(LEN_U[0], 540, T58, PIN[0] + R_L - 540, 'corte')
    # redler (Tercero): placa ⅝″ y escuadras del anclaje
    p.rect(PLACA_U[0], PLACA_Y[0], PLACA_U[1] - PLACA_U[0], PLACA_Y[1] - PLACA_Y[0], 'ajena')
    p.rect(-103, PLACA_Y[0] + 20, 100 - 3, 60, 'ajena'); p.rect(-103, PLACA_Y[1] - 80, 100 - 3, 60, 'ajena')
    # horquilla del lado del redler
    p.rect(EN2_U[0], PIN[0] - R_L, T1, TOPE_Y[1] - (PIN[0] - R_L), 'corte inv')
    p.rect(INT_U[0], PIN[0] - R_L, T1, SEP_Y[1] - (PIN[0] - R_L), 'corte inv')
    p.rect(SEP_U[0], SEP_Y[0], T34, SEP_Y[1] - SEP_Y[0], 'corte inv')
    p.rect(PLACA_U[0], TOPE_Y[0], EN2_U[0] - PLACA_U[0], T34, 'corte inv')
    # perno Ø40 a doble corte, cabeza del lado interior
    p.rect(INT_U[0] - 14, PIN[0] - 30, 14, 60, 'nueva')
    p.rect(INT_U[0], PIN[0] - D_P / 2, EN2_U[1] + 26 - INT_U[0], D_P, 'nueva')
    p.rect(EN2_U[1] + 4, PIN[0] - 30, 22, 60, 'nueva')
    p.eje(q(INT_U[0] - 25, PIN[0]), q(EN2_U[1] + 40, PIN[0]))
    p.eje(q(0, 500), q(0, TOPE_Y[1] + 30))
    for y in sorted({y for y, z in M20}):
        p.linea(q(-60, y), q(EN2_U[1] + 30, y), 'sg/oculta')
    for y in (LARG_Y[1], LARG_Y[0]):                          # placa a las caras del larguero, 2 lados
        p.filete(q(LEN_U[0] - 1, y), (-1, 0), (0, 1 if y == LARG_Y[1] else -1), 6)
        p.filete(q(LEN_U[1] + 1, y), (1, 0), (0, 1 if y == LARG_Y[1] else -1), 6)
    p.sold(q(LEN_U[1] + 3, LARG_Y[1] + 3), 2.2, 0.0, 'a', 'z6', cola='placa a larguero y columna')
    p.sold(q(SEP_U[1] + 1, SEP_Y[1] - 3), 2.6, 1.0, 'a', 'z8', cola='separador a las dos ramas')
    p.rotulo('larguero 80×80×6,35', q(-40, 710), -2.0, 0.2)
    p.rotulo('columna 80×80×6,35', q(-40, 580), -2.0, -0.2)
    p.rotulo('PLACA ⅝″ PASANTE = lengua\\\\ranura 17,9 en el larguero y la columna', q(LEN_U[1], 600), 3.0, -1.6)
    p.rotulo('perno Ø40 a doble corte', q(INT_U[0] - 14, PIN[0] + 20), -2.4, 1.0)
    p.rotulo('rama interior PL 1″', q(INT_U[0], 870), -2.4, 2.2)
    p.rotulo('separador PL ¾″ × 100 = tope\\\\(laina 1 mm al canto de la placa ⅝″)', q(SEP_U[1], SEP_Y[0] + 10), 2.0, 0.0)
    p.rotulo('rama exterior = placa de enganche PL 1″\\\\4 M20 10.9 al anclaje', q(EN2_U[1], 1050), 1.6, 0.0)
    p.rotulo('tope superior PL ¾″', q(EN2_U[0], TOPE_Y[1]), 1.6, 0.6)
    p.rotulo('placa ⅝″ y escuadras\\\\del anclaje del redler (Tercero)', q(-60, PLACA_Y[1] - 50), -1.6, 0.8)
    p.cotah(q(SEP_U[0], SEP_Y[1]), q(SEP_U[1], SEP_Y[1]), TOPE_Y[1] + 50, f(T34, 2), 'above')
    p.cotav(q(40, PIN[0] + R_L), q(40, SEP_Y[0]), 75, f(SEP_Y[0] - PIN[0] - R_L), 'right')
    p.texto(q(-20, 430), '\\textbf{A. Nudo inferior: corte por el eje del perno}\\\\visto desde la cabeza del redler', 'north')


def vista_inferior(p, ox):
    """B. Vista lateral desde afuera del carro: horizontal z, vertical y."""
    q = lambda z, y: (ox + z, y)
    p.pieza([q(440, LARG_Y[0]), q(LARG_ZE, LARG_Y[0]), q(LARG_ZE, LARG_Y[1]), q(440, LARG_Y[1])], 'nueva')
    p.pieza([q(COL_Z[0], 420), q(COL_Z[1], 420), q(COL_Z[1], LARG_Y[0]), q(COL_Z[0], LARG_Y[0])], 'nueva')
    p.pieza([q(z, y) for y, z in PLACA], 'nueva')
    # diagonal 50×50 (eje por el cruce larguero–columna)
    a = math.atan2(0.537, 0.8436); ux, uy = -math.cos(a), math.sin(a); n = (-uy, ux)
    nodo = (750.0, 700.0)
    for w in (-25, 25):
        p.linea(q(nodo[0] + 151.5 * ux + w * n[0], nodo[1] + 151.5 * uy + w * n[1]), q(nodo[0] + 560 * ux + w * n[0], nodo[1] + 560 * uy + w * n[1]))
    p.linea(q(nodo[0] + 151.5 * ux - 25 * n[0], nodo[1] + 151.5 * uy - 25 * n[1]), q(nodo[0] + 151.5 * ux + 25 * n[0], nodo[1] + 151.5 * uy + 25 * n[1]))
    # redler: placa del anclaje (detrás) y rama exterior (adelante)
    p.rect(ox + 611, PLACA_Y[0], 295, PLACA_Y[1] - PLACA_Y[0], 'oculta')
    p.pieza([q(605, SEP_Y[0]), q(905, SEP_Y[0]), q(905, TOPE_Y[1]), q(605, TOPE_Y[1])], 'nueva')
    p.rect(ox + SEP_Z[0], SEP_Y[0], SEP_Z[1] - SEP_Z[0], SEP_Y[1] - SEP_Y[0], 'oculta')
    p.pieza([q(PIN[1] - R_L, PIN[0]), q(PIN[1] - R_L, SEP_Y[0]), q(PIN[1] + R_L, SEP_Y[0]), q(PIN[1] + R_L, PIN[0])], 'nueva')
    p.o.append(f'\\draw[sg/visible, fill=sgChapa!70] {_t(q(PIN[1] + R_L, PIN[0]))} arc[start angle=0, end angle=-180, radius={R_L}];')
    for y, z in M20:
        p.circ(q(z, y), 11, 'sg/visible', 'white')
    p.circ(q(PIN[1], PIN[0]), D_P / 2, 'sg/visible', 'white')
    p.eje(q(PIN[1] - 70, PIN[0]), q(PIN[1] + 70, PIN[0])); p.eje(q(PIN[1], PIN[0] - 70), q(PIN[1], PIN[0] + 70))
    p.rotulo('rama exterior PL 1″\\\\4 M20 10.9 en el patrón del redler', q(890, 1120), 1.4, 0.4)
    p.rotulo('placa ⅝″ del redler (Tercero), detrás', q(611, 1170), -1.6, 0.9)
    p.rotulo('placa ⅝″ pasante: toma el perno\\\\y la diagonal, baja por la columna', q(560, 760), -2.6, 0.4)
    p.rotulo('diagonal 50×50 con ranura 17,9 × 100', q(nodo[0] + 300 * ux, nodo[1] + 300 * uy), -1.0, 1.0)
    p.rotulo('larguero 80×80', q(480, 670), -1.0, -1.0)
    p.rotulo('columna 80×80', q(COL_Z[0], 450), -1.6, -0.2)
    p.texto(q(680, 340), '\\textbf{B. Nudo inferior: vista desde afuera del carro}', 'north')


# ------------------------------------------------------------------ nudo superior
ZP = (334.0, 628.0)                            # placa ⅝″ del anclaje superior del redler (Tercero), z
Z_OJO = AS.Z_OJO                               # 210, 124 debajo del canto inferior de la placa
EN8_U = EN2_U
SEPS_U = (EN8_U[0] - T1, EN8_U[0])             # separador PL 1″: luz 25,4 para el ojo del tensor / la rótula ER05 (22)
INTS_U = (SEPS_U[0] - T1, SEPS_U[0])
SEPS_Z = (ZP[0] - 31.0, ZP[0] - 1.0)
TOPES_Z = (ZP[1] + 1.0, ZP[1] + 1.0 + T34)
OJO_ANCHO = 22.0                               # rótula ER05 del cilindro (ALECAR pág. 23); ojo del tensor: confirmar
assert Z_OJO + R_L < SEPS_Z[0] - 5
assert abs(sum(SEPS_U) / 2) < 1                # horquilla centrada en el plano de la estructura


def corte_superior(p):
    """C. Corte horizontal por el eje del perno superior, visto desde arriba: u horizontal, z vertical."""
    q = lambda uu, z: (uu, z)
    p.rect(AS.u(AS.ANCL[0]), ZP[0], 100, ZP[1] - ZP[0], 'ajena')
    p.rect(PLACA_U[0], ZP[0], PLACA_U[1] - PLACA_U[0], ZP[1] - ZP[0], 'ajena')
    p.rect(EN8_U[0], Z_OJO - R_L, T1, TOPES_Z[1] - (Z_OJO - R_L), 'corte inv')
    p.rect(INTS_U[0], Z_OJO - R_L, T1, SEPS_Z[1] - (Z_OJO - R_L), 'corte inv')
    p.rect(SEPS_U[0], SEPS_Z[0], T1, SEPS_Z[1] - SEPS_Z[0], 'corte inv')
    p.rect(PLACA_U[0], TOPES_Z[0], EN8_U[0] - PLACA_U[0], T34, 'corte inv')
    # ojo del tensor o rótula del cilindro entre las ramas, y su barra hacia la torre
    p.rect(-OJO_ANCHO / 2, Z_OJO - 45, OJO_ANCHO, 90, 'ajena')
    p.rect(-10, -219.0, 20, Z_OJO - 45 + 219.0, 'fantasma')
    # perno a doble corte
    p.rect(INTS_U[0] - 12, Z_OJO - 25, 12, 50, 'nueva')
    p.rect(INTS_U[0], Z_OJO - 15, EN8_U[1] + 22 - INTS_U[0], 30, 'nueva')
    p.rect(EN8_U[1] + 3, Z_OJO - 25, 19, 50, 'nueva')
    p.eje(q(0, -430), q(0, TOPES_Z[1] + 30)); p.eje(q(INTS_U[0] - 25, Z_OJO), q(EN8_U[1] + 40, Z_OJO))
    # torre: oreja pasante y horquilla del otro extremo
    p.rect(-T1 / 2, -395.0, T1, 176.0, 'corte')
    tubo_corte(p, -25, -375, 50, 50, t=3.2, ranura=(-T1 / 2 - 1, T1 / 2 + 1))
    for s in (-1, 1):
        p.rect(s * (T1 / 2 + 1) + (0 if s > 0 else -12), AS.FIJO[1] - 45, 12, 90, 'ajena')
    p.rect(-T1 / 2 - 20, AS.FIJO[1] - 11, T1 + 40, 22, 'nueva')
    p.sold(q(SEPS_U[1] + 1, SEPS_Z[1] - 3), 2.6, 1.0, 'a', 'z8', cola='separador a las dos ramas')
    p.rotulo('placa ⅝″ y anclaje\\\\del redler (Tercero)', q(-60, 600), -1.6, 0.6)
    p.rotulo('rama exterior EN8 PL 1″\\\\4 M20 10.9 al anclaje', q(EN8_U[1], 480), 1.6, 0.0)
    p.rotulo('tope PL ¾″', q(EN8_U[0], TOPES_Z[1]), 1.6, 0.6)
    p.rotulo('separador PL 1″ × 100 = tope\\\\(laina 1 mm al canto de la placa ⅝″)', q(SEPS_U[1], SEPS_Z[0] + 10), 2.2, -0.6)
    p.rotulo('rama interior PL 1″', q(INTS_U[0], 290), -2.4, 0.6)
    p.rotulo('ojo del tensor o rótula ER05\\\\del cilindro (Fabricante)', q(-OJO_ANCHO / 2, Z_OJO - 30), -2.8, -1.0)
    p.rotulo('perno a doble corte', q(EN8_U[1] + 22, Z_OJO), 1.6, -0.6)
    p.rotulo('tensor o cilindro', q(10, 0), 1.6, 0.0)
    p.rotulo('oreja de la torre PL 1″ pasante\\\\ranura 27,4 en el tubo 50×50', q(T1 / 2, -250), 1.6, -0.4)
    p.rotulo('horquilla del otro extremo\\\\(tensor) o montaje H (cilindro)', q(-T1 / 2 - 13, AS.FIJO[1] + 40), -2.6, 0.6)
    p.cotah(q(SEPS_U[0], SEPS_Z[1]), q(SEPS_U[1], SEPS_Z[1]), TOPES_Z[1] + 45, f(T1, 1), 'above')
    p.texto(q(0, -470), '\\textbf{C. Nudo superior: corte horizontal por el eje del perno, visto desde arriba}\\\\'
                        'misma horquilla del lado del redler que en el nudo inferior', 'north')


def lamina_inferior():
    p = P('nudo_inferior_horquilla', 20.0)          # 1:5
    corte_inferior(p)
    vista_inferior(p, 0.0)
    return p


def lamina_superior():
    p = P('nudo_superior_horquilla', 12.5)          # 1:8
    corte_superior(p)
    return p


if __name__ == '__main__':
    for p in (lamina_inferior(), lamina_superior()):
        print(p.nombre, p.compilar(OUT))
