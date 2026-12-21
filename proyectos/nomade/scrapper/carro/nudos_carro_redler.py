"""Nudos carro–redler con horquilla, lengua y perno a doble corte, con los ejes concurrentes (pedido de Fede, 21 dic,
con la foto de referencia de la base articulada).

Lámina 1, nudo inferior (pivote):
  - corte por el plano vertical que contiene el eje del perno, visto desde la cabeza del redler (u = x − 612,5, y);
  - vista lateral desde afuera del carro (z, y).
Lámina 2, nudo superior: la vista de la propuesta de agarre_superior.py (corte horizontal por los ojos).

Geometría del STEP «10.04 - Carro Redler - Tensores 2» (21 dic). Anclaje 4xM20 del redler (Tercero): placa ⅝″ en
x 609,5–625,4; agujeros Ø22 en (y, z) = (966, 734), (1016, 820), (1052, 684), (1102, 770). Perno pivote en (800, 750).
Esquemático para mostrar la idea: lo que se fabrica sale del CAD.
Uso: python3 nudos_carro_redler.py [carpeta_salida]
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tikz_plano import P
import agarre_superior as AS

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'artefactos', 'carro-redler', 'planos')
f = lambda v, d=0: f'{v:.{d}f}'.replace('.', ',')

X0 = 612.5
T1, T58, T34 = 25.4, 15.9, 19.05
PLACA_U = (609.5 - X0, 625.4 - X0)            # placa ⅝″ del anclaje del redler (Tercero), u −3 a 12,9
PLACA_Y, PLACA_Z = (891.0, 1186.0), (611.0, 906.0)
M20 = [(966, 734), (1016, 820), (1052, 684), (1102, 770)]
PIN = (800.0, 750.0)                           # (y, z)
D_P, R_L = 40.0, 50.0
# horquilla del lado del redler (ramas PL 1″, separador PL ¾″ que hace de tope contra el canto inferior de la placa ⅝″)
EN2_U = (PLACA_U[1], PLACA_U[1] + T1)         # rama exterior = placa de enganche, abulonada al anclaje
SEP_U = (EN2_U[0] - T34, EN2_U[0])            # separador ¾″
INT_U = (SEP_U[0] - T1, SEP_U[0])             # rama interior
LEN_U = (sum(SEP_U) / 2 - T58 / 2, sum(SEP_U) / 2 + T58 / 2)   # lengua ⅝″ de la estructura, centrada en la horquilla
SEP_Y = (PLACA_Y[0] - 31.0, PLACA_Y[0] - 1.0)  # separador: 1 mm (laina) bajo el canto de la placa ⅝″
TOPE_Y = (PLACA_Y[1] + 1.0, PLACA_Y[1] + 1.0 + T34)   # tope superior ¾″ sobre el canto de arriba
SEP_Z = (675.0, 825.0)                         # separador: 150 de largo, centrado en el ojo (no toca la lengua)
LARG_Y, LARG_ZE = (660.0, 740.0), 790.0        # larguero 80×80 (cara superior y 740, extremo z 790)
assert PIN[0] + R_L < SEP_Y[0] - 5              # la lengua gira sin tocar el separador
assert 871 - (SEP_Z[0] - 537) / (732 - 537) * (871 - 846.6) < SEP_Y[0] - 5   # el borde de la lengua pasa debajo del separador
assert abs(sum(LEN_U) / 2) < 4                  # excentricidad de la lengua respecto del plano de la estructura < 4 mm
assert LEN_U[0] - SEP_U[0] > 1 and SEP_U[1] - LEN_U[1] > 1   # luz > 1 mm por lado


def corte_inferior(p):
    """Corte por el plano z = 750 (eje del perno), visto desde la cabeza del redler. Horizontal u, vertical y."""
    q = lambda uu, y: (uu, y)
    # estructura: larguero 80×80 en corte, oreja (lengua) ⅝″ y rigidizadores ⅜″
    p.rect(-40, LARG_Y[0], 80, 80, 'corte'); p.rect(-40 + 6.35, LARG_Y[0] + 6.35, 80 - 12.7, 80 - 12.7, 'ajena')
    p.rect(LEN_U[0], LARG_Y[1], T58, PIN[0] + R_L - LARG_Y[1], 'corte')
    p.rect(-40, LARG_Y[1], LEN_U[0] + 40, 50, 'corte fina'); p.rect(LEN_U[1], LARG_Y[1], 40 - LEN_U[1], 50, 'corte fina')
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
    p.eje(q(0, LARG_Y[0] - 20), q(0, TOPE_Y[1] + 30))
    # bulones M20 del anclaje (ejes, fuera del plano del corte)
    for y in sorted({y for y, z in M20}):
        p.linea(q(-60, y), q(EN2_U[1] + 30, y), 'sg/oculta')
    p.filete(q(LEN_U[0], LARG_Y[1]), (-1, 0), (0, 1), 6); p.filete(q(LEN_U[1], LARG_Y[1]), (1, 0), (0, 1), 6)
    p.sold(q(LEN_U[1] + 3, LARG_Y[1] + 3), 1.8, 0.2, 'a', 'z6', cola='lengua al larguero, 2 lados, 330')
    p.sold(q(SEP_U[1] + 1, SEP_Y[1] - 3), 2.6, 1.0, 'a', 'z8', cola='separador a las dos ramas')
    # rótulos
    p.rotulo('larguero 80×80×6,35\\\\(estructura)', q(-40, 700), -1.8, -0.6)
    p.rotulo('LENGUA ⅝″ de la estructura\\\\sobre el larguero, sin ranuras', q(LEN_U[1], 760), 3.4, -1.6)
    p.rotulo('rigidizadores ⅜″ a las almas', q(-30, 765), -2.6, -0.2)
    p.rotulo('perno Ø40 a doble corte', q(INT_U[0] - 14, PIN[0] + 20), -2.4, 1.0)
    p.rotulo('rama interior PL 1″', q(INT_U[0], 870), -2.4, 2.2)
    p.rotulo('separador PL ¾″ × 150 = tope\\\\(laina 1 mm al canto de la placa ⅝″)', q(SEP_U[1], SEP_Y[0] + 10), 2.0, 0.0)
    p.rotulo('rama exterior = placa de enganche PL 1″\\\\4 M20 10.9 al anclaje', q(EN2_U[1], 1050), 1.6, 0.0)
    p.rotulo('tope superior PL ¾″', q(EN2_U[0], TOPE_Y[1]), 1.6, 0.6)
    p.rotulo('placa ⅝″ y escuadras\\\\del anclaje del redler (Tercero)', q(-60, PLACA_Y[1] - 50), -1.6, 0.8)
    p.cotah(q(LEN_U[0], LARG_Y[0] - 20), q(LEN_U[1], LARG_Y[0] - 20), LARG_Y[0] - 30, f(T58, 1), 'below')
    p.cotah(q(SEP_U[0], SEP_Y[1]), q(SEP_U[1], SEP_Y[1]), TOPE_Y[1] + 50, f(T34, 2), 'above')
    p.cotav(q(40, LARG_Y[1]), q(40, PIN[0]), 75, f(PIN[0] - LARG_Y[1]), 'right')
    p.cotav(q(40, PIN[0] + R_L), q(40, SEP_Y[0]), 75, f(SEP_Y[0] - PIN[0] - R_L), 'right')
    p.texto(q(-20, LARG_Y[0] - 90), '\\textbf{A. Nudo inferior: corte por el eje del perno}\\\\visto desde la cabeza del redler', 'north')


def vista_inferior(p, ox):
    """Vista lateral desde afuera del carro: horizontal z (crece hacia la derecha), vertical y."""
    q = lambda z, y: (ox + z, y)
    # estructura
    p.pieza([q(440, LARG_Y[0]), q(LARG_ZE, LARG_Y[0]), q(LARG_ZE, LARG_Y[1]), q(440, LARG_Y[1])], 'nueva')
    p.pieza([q(710, 560), q(790, 560), q(790, LARG_Y[0]), q(710, LARG_Y[0])], 'nueva')
    zz = lambda zp: LARG_ZE - zp
    ojo = q(PIN[1], PIN[0])
    pts = [q(zz(0), 740), q(zz(330), 740), q(zz(285), 820), q(zz(253), 871)]
    p.polilinea(pts, 'sg/visible')
    p.o.append(f'\\draw[sg/visible] {_t(q(zz(253), 871))} -- {_t((ox + PIN[1] - 18, PIN[0] + 46.6))};')
    p.o.append(f'\\draw[sg/visible] {_t((ox + PIN[1] - 18, PIN[0] + 46.6))} arc[start angle=111, end angle=-90, radius={R_L}];')
    p.o.append(f'\\draw[sg/visible] {_t((ox + PIN[1], PIN[0] - R_L))} -- {_t((ox + PIN[1] + 40, PIN[0] - R_L))};')
    # diagonal 50×50 (eje por el cruce larguero–columna)
    a = math.atan2(0.537, 0.8436); ux, uy = -math.cos(a), math.sin(a); n = (-uy, ux)
    nodo = (750.0, 700.0)
    for w in (-25, 25):
        s0, s1 = 151.5, 560.0
        p.linea(q(nodo[0] + s0 * ux + w * n[0], nodo[1] + s0 * uy + w * n[1]), q(nodo[0] + s1 * ux + w * n[0], nodo[1] + s1 * uy + w * n[1]))
    p.linea(q(nodo[0] + 151.5 * ux - 25 * n[0], nodo[1] + 151.5 * uy - 25 * n[1]), q(nodo[0] + 151.5 * ux + 25 * n[0], nodo[1] + 151.5 * uy + 25 * n[1]))
    # redler: placa del anclaje (detrás) y placa de enganche (adelante)
    p.rect(ox + PLACA_Z[0], PLACA_Y[0], PLACA_Z[1] - PLACA_Z[0], PLACA_Y[1] - PLACA_Y[0], 'oculta')
    p.pieza([q(605, SEP_Y[1] + 1 - 30), q(905, SEP_Y[1] + 1 - 30), q(905, TOPE_Y[1]), q(605, TOPE_Y[1])], 'nueva')
    p.rect(ox + SEP_Z[0], SEP_Y[0], SEP_Z[1] - SEP_Z[0], SEP_Y[1] - SEP_Y[0], 'oculta')
    p.pieza([q(PIN[1] - R_L, PIN[0]), q(PIN[1] - R_L, SEP_Y[0]), q(PIN[1] + R_L, SEP_Y[0]), q(PIN[1] + R_L, PIN[0])], 'nueva')
    p.o.append(f'\\draw[sg/visible, fill=sgChapa!70] {_t((ox + PIN[1] + R_L, PIN[0]))} arc[start angle=0, end angle=-180, radius={R_L}];')
    for y, z in M20:
        p.circ(q(z, y), 11, 'sg/visible', 'white')
    p.circ(ojo, D_P / 2, 'sg/visible', 'white'); p.eje(q(PIN[1] - 70, PIN[0]), q(PIN[1] + 70, PIN[0])); p.eje(q(PIN[1], PIN[0] - 70), q(PIN[1], PIN[0] + 70))
    p.rotulo('placa de enganche PL 1″ (rama exterior)\\\\4 M20 10.9 en el patrón del redler', q(890, 1120), 1.4, 0.4)
    p.rotulo('placa ⅝″ del redler (Tercero), detrás', q(PLACA_Z[0], 1170), -1.6, 0.9)
    p.rotulo('lengua ⅝″ sobre el larguero\\\\(detrás de la rama)', q(zz(270), 790), -2.2, 0.2)
    p.rotulo('diagonal 50×50 con ranura 17,9 × 100', q(nodo[0] + 300 * ux, nodo[1] + 300 * uy), -1.0, 1.0)
    p.rotulo('larguero 80×80', q(500, 680), -1.0, -1.0)
    p.rotulo('columna 80×80', q(710, 600), -1.6, -0.4)
    p.cotah(q(PIN[1], 560), q(LARG_ZE, 560), 540, '40', 'below')
    p.texto(q(680, 470), '\\textbf{B. Nudo inferior: vista desde afuera del carro}', 'north')


def _t(pt):
    return f'({pt[0]:.2f},{pt[1]:.2f})'


def lamina_inferior():
    p = P('nudo_inferior_horquilla', 20.0)          # 1:5
    corte_inferior(p)
    vista_inferior(p, 0.0)   # z del STEP directo: la vista queda a la derecha del corte (u < 100)
    return p


def lamina_superior():
    p = P('nudo_superior_horquilla', 12.5)          # 1:8
    AS.vista(p, 0.0, True)
    # horquillas del tensor o del cilindro (Fabricante) abrazando cada lengua, perno a doble corte
    for zo, t in ((AS.Z_OJO, 'horquilla del tensor o del cilindro\\\\(Fabricante), perno a doble corte'),
                  (AS.FIJO[1], 'horquilla del otro extremo')):
        for s in (-1, 1):
            p.rect(s * (T1 / 2 + 1) + (0 if s > 0 else -12), zo - 45, 12, 90, 'ajena')
        p.rect(-T1 / 2 - 20, zo - 11, T1 + 40, 22, 'nueva')
        p.rotulo(t, (-T1 / 2 - 13, zo - 40), -2.6, -2.4) if zo > 0 else p.rotulo(t, (T1 / 2 + 13, zo + 40), 2.0, 0.8)
    p.texto((0, -560), '\\textbf{C. Nudo superior: corte horizontal por los ojos, visto desde arriba}\\\\'
                       'lengua del redler (arriba) y oreja de la torre (abajo); las horquillas son las del tensor o del cilindro', 'north')
    return p


if __name__ == '__main__':
    for p in (lamina_inferior(), lamina_superior()):
        print(p.nombre, p.compilar(OUT))
