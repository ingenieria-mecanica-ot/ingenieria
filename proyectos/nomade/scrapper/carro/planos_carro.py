"""Planos de detalle del carro del redler (V10 final) en LaTeX/TikZ con shigley-tikz (D-74).

Cotas desde bordes de pieza; soldaduras dibujadas en su rincón y acotadas con símbolo ISO 2553 (sistema A);
rótulos con el texto del lado opuesto a la flecha. Geometría esquemática para el CAD, sin calcular.
Uso: python3 planos_carro.py [salida]   (por defecto ../artefactos/carro-redler/planos/)
"""
import os, sys
from tikz_plano import P
import detalle_componentes as d

H = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, '..', 'artefactos', 'carro-redler', 'planos')
f = d.f
TF, TW, HW, BF, BI, ZC = d.TF, d.TW, d.HW, d.BF, d.BI, d.ZC
T1 = d.T1


# ----------------------------------------------------------------------------- 1. testera
def testera_corte():
    """Corte A-A por un bloque DRS (plano del eje de la rueda). Horizontal: desde el plano de la rueda hacia el lado motor (+)."""
    p = P('testera_corte_A', 40)                 # 1:2,5
    yt, ya = d.DRS_TOP, d.DRS_TOP - HW
    zi0, zi1 = ZC - BI / 2, ZC + BI / 2          # caras interiores de las almas
    # riel (ajeno)
    yb = -d.R_RUEDA
    p.rect(-60, yb - d.BARRA_H - d.ALA_HEB, 120, d.ALA_HEB, 'ajena')
    p.rect(-3.25, yb - d.BARRA_H - 60, 6.5, 60 - d.ALA_HEB, 'ajena')
    p.rect(-57.15 / 2, yb - d.BARRA_H, 57.15, d.BARRA_H, 'ajena')
    # bloque DRS (ajeno, en vista) y rueda
    p.rect(d.DRS_X0, -93.2, d.DRS_X1 - d.DRS_X0, d.DRS_TOP + 93.2, 'ajena')
    p.rect(-50.5, -d.R_RUEDA, 101, 2 * d.R_RUEDA, 'sg/oculta')
    p.texto((d.DRS_X0 + 10, -60), 'bloque DRS 200', 'west', italic=True)
    # cajón: ala superior y almas en corte
    p.rect(ZC - BF / 2, yt, BF, TF, 'corte')
    p.rect(zi0 - TW, ya, TW, HW, 'corte inv'); p.rect(zi1, ya, TW, HW, 'corte inv')
    # centradores y bulones de la unión K
    for xb in (-d.PAT_A / 2, d.PAT_A / 2):
        p.rect(xb - d.PASADOR_D / 2, yt - 29, d.PASADOR_D, 29 + TF, 'sg/oculta')
        p.rect(xb - 12, yt + TF, 24, 10, 'hex')
        p.eje((xb, yt - 45), (xb, yt + TF + 22))
    # agujero Ø80 del eje en el alma del lado motor (oculto en el corte)
    p.linea((zi1 - 2, 40), (zi1 + TW + 2, 40), 'sg/oculta'); p.linea((zi1 - 2, -40), (zi1 + TW + 2, -40), 'sg/oculta')
    p.eje((-110, 0), (zi1 + 60, 0))
    p.eje((0, -d.R_RUEDA - 70), (0, yt + TF + 30))
    # soldaduras: ala superior a cada alma, filete exterior (único rincón accesible: el interior lo ocupa el bloque)
    p.filete((zi0 - TW, yt), (-1, 0), (0, -1), 4); p.filete((zi1 + TW, yt), (1, 0), (0, -1), 4)
    p.sold((zi1 + TW + 2, yt - 2), 1.3, -0.9, 'a', 'z4', cola='E70 · K3')
    p.sold((zi0 - TW - 2, yt - 2), -1.3, -0.9, 'a', 'z4')
    # cotas desde caras de pieza
    p.cota((ZC - BF / 2, yt + TF), (ZC + BF / 2, yt + TF), 1.4, f(BF, 0))
    p.cota((zi0, ya), (zi1, ya), -0.7, f(BI, 0))
    p.cota((zi0 - TW, ya), (zi0, ya), -1.5, f(TW, 2), 'above left')
    p.cota((d.DRS_X0, yt - 29), (-d.PAT_A / 2, yt - 29), -0.6, f(-d.PAT_A / 2 - d.DRS_X0, 1))
    p.cota((-d.PAT_A / 2, yt + TF + 10), (d.PAT_A / 2, yt + TF + 10), 0.6, f(d.PAT_A, 0))
    p.cota((zi0, -75), (d.DRS_X0, -75), 0.01, f(d.DRS_X0 - zi0, 2), 'right=4mm')
    p.cota((zi1 + TW, ya), (zi1 + TW, yt), -0.8, f(HW, 0))
    p.cota((zi1 + TW, yt), (zi1 + TW, yt + TF), -0.8, f(TF, 1))
    p.cota((zi1 + TW, 0), (zi1 + TW, yt), -1.9, f(yt, 0))
    p.rotulo('4 × M16 10.9 desde arriba\\\\(unión «K» del bloque)', (d.PAT_A / 2 + 12, yt + TF + 5), 1.6, 0.9)
    p.rotulo('centrador Ø34,6 en agujero Ø36\\\\del ala superior', (-d.PAT_A / 2 - d.PASADOR_D / 2, yt - 15), -1.6, 0.9)
    p.rotulo('agujero Ø80 en el alma\\\\(paso del eje motriz)', (zi1 + TW, -40), 2.4, -0.6)
    p.rotulo('barra □2¼″ sobre HEB 120', (28, yb - d.BARRA_H / 2), 2.2, -0.5)
    p.texto((ZC, yt + TF + 75), '\\textbf{Corte A-A} (por el eje de la rueda) · esc. 1:2,5', 'south')
    p.texto((zi0 - 40, -150), 'adentro (centro del carro)', 'east', italic=True); p.texto((zi1 + 40, -150), 'afuera: lado motor', 'west', italic=True)
    return p


def testera_elev():
    """Elevación de una testera vista desde afuera (lado libre). u: a lo largo del riel desde el centro; v: desde el eje de la rueda."""
    p = P('testera_elev', 5)                     # 1:20
    yt, ya = d.DRS_TOP, d.DRS_TOP - HW
    L2, xr, tp = d.L_TEST / 2, d.X_RUEDA, 12.7
    yb = ya - TW
    # riel (ajeno)
    p.rect(-L2 - 150, -d.R_RUEDA - d.BARRA_H, d.L_TEST + 300, d.BARRA_H, 'ajena')
    p.rect(-L2 - 150, -d.R_RUEDA - d.BARRA_H - 120, d.L_TEST + 300, 120 - d.BARRA_H * 0, 'fantasma')
    # cajón: placas de extremo, alma (vista), ala superior, tramos de ala inferior
    p.rect(-L2 + tp, ya, d.L_TEST - 2 * tp, HW)
    p.rect(-L2, yt, d.L_TEST, TF)
    for a, b in ((-L2 + tp, -xr - 180), (-xr + 180, xr - 180), (xr + 180, L2 - tp)):
        p.rect(a, yb, b - a, TW)
    for xe in (-L2, L2 - tp):
        p.rect(xe, yb, tp, yt + TF - yb)
    # bloques DRS (ocultos), ruedas, diafragmas (ocultos)
    for x0 in (-xr, xr):
        p.rect(x0 - 170, -93.2, 340, d.DRS_TOP + 93.2, 'sg/oculta')
        p.circ((x0, 0), d.R_RUEDA, 'sg/oculta', fill=None)
        p.eje((x0, -d.R_PEST - 30), (x0, yt + TF + 40))
        for xd in (x0 - 180, x0 + 180 - TW):
            p.rect(xd, ya, TW, HW, 'sg/oculta')
    # columnas y diagonales del carro que apoyan sobre el ala superior (ajenas, cortadas)
    import math
    yo = yt + TF
    for sx in (-1, 1):
        p.rect(sx * 612.5 - 40, yo, 80, 160, 'ajena')
        ang = math.atan2(700, 637.5); c = 40 / math.sin(ang)
        x1, x2 = sx * xr - c, sx * xr + c
        dx = 160 / math.tan(ang)
        p.pieza([(x1, yo), (x2, yo), (x2 - sx * dx, yo + 160), (x1 - sx * dx, yo + 160)], 'ajena')
        p.filete((sx * 612.5 - 40, yo), (-1, 0), (0, 1), 25); p.filete((sx * 612.5 + 40, yo), (1, 0), (0, 1), 25)
    p.sold((612.5 + 40, yo + 5), 1.2, 0.9, 'a', 'z4', todo_alrededor=True, cola='columna y diagonal')
    # garra (en primer plano, lado libre): pierna PL 1″ en la punta
    y_lab = -(d.R_RUEDA + d.BARRA_H + d.ALA_HEB) - d.LUZ_GARRA - 6 - T1
    for sx in (-1, 1):
        g0, g1 = sorted((sx * d.X_GARRA[0], sx * d.X_GARRA[1]))
        p.rect(g0, y_lab, g1 - g0, yt + TF - y_lab, 'nueva')
        for xb in (g0 + 60, g1 - 60):
            for yy in (yt - 40, yt - 140):
                p.circ((xb, yy), 11)
    # soldaduras: placa de extremo todo alrededor; ala inferior a las almas (exterior)
    p.filete((L2 - tp, yb), (-1, 0), (0, -1), 25)
    p.sold((L2 - tp - 5, yb - 2), 0.9, -1.0, 'a', 'z4', todo_alrededor=True, cola='placa de extremo')
    # cotas desde bordes
    p.cota((-L2, yt + TF), (L2, yt + TF), 2.4, f(d.L_TEST, 0))
    p.cota((-L2, yt + TF), (-xr, yt + TF), 1.6, f(L2 - xr, 0))
    p.cota((-xr, yt + TF), (xr, yt + TF), 1.6, f(2 * xr, 0) + ' (ejes de rueda)')
    p.cota((-xr, yt + TF), (-612.5, yt + TF), 0.8, f(xr - 612.5, 1))
    p.cota((-L2 + tp, yb), (-xr - 180, yb), -1.3, f(L2 - tp - xr - 180, 1))
    p.cota((-xr - 180, yb), (-xr + 180, yb), -1.3, '360')
    p.cota((-xr + 180, yb), (xr - 180, yb), -1.3, f(2 * xr - 360, 0))
    p.cota((d.X_GARRA[0], y_lab), (d.X_GARRA[1], y_lab), -0.7, f(d.X_GARRA[1] - d.X_GARRA[0], 0))
    p.cota((L2, yb), (L2, yt + TF), -1.0, f(yt + TF - yb, 1))
    p.rotulo('bloque DRS embutido (oculto) entre 2 diafragmas PL 3/16″;\\\\ala inferior abierta 360 para embutirlo desde abajo', (-xr - 120, -40), -0.4, -2.8)
    p.rotulo('garra antivuelco (lado exterior)', (d.X_GARRA[0] + 10, y_lab + 20), -2.0, -0.7)
    p.rotulo('barra □2¼″', (-L2 - 100, -d.R_RUEDA - 15), -0.6, 0.6)
    p.texto((0, -760), '\\textbf{Elevación de la testera} (vista desde afuera; en la testera z = +750 los motorreductores van de este lado y no se dibujan) · esc. 1:20', 'north')
    return p


def testera_corte_B():
    """Corte B-B entre ruedas: cajón cerrado."""
    p = P('testera_corte_B', 40)
    yt, ya = d.DRS_TOP, d.DRS_TOP - HW
    zi0, zi1 = -BI / 2, BI / 2
    p.rect(-BF / 2, yt, BF, TF, 'corte')
    p.rect(zi0 - TW, ya, TW, HW, 'corte inv'); p.rect(zi1, ya, TW, HW, 'corte inv')
    # ala inferior del mismo ancho que la superior: sobresale 4,25 por lado y deja el rincón exterior para el filete
    # (el interior del cajón cerrado no es accesible)
    p.rect(-BF / 2, ya - TW, BF, TW, 'corte')
    for sx in (-1, 1):
        p.filete((sx * (BI / 2 + TW), yt), (sx, 0), (0, -1), 4)
        p.filete((sx * (BI / 2 + TW), ya), (sx, 0), (0, 1), 4)
    p.sold((zi1 + TW + 1, yt - 1), 1.2, -0.8, 'a', 'z4', cola='E70 · K3')
    p.sold((zi1 + TW + 1, ya + 1), 1.2, 0.8, 'a', 'z4')
    p.eje((0, ya - 40), (0, yt + TF + 30))
    p.cota((-BF / 2, yt + TF), (BF / 2, yt + TF), 0.9, f(BF, 0))
    p.cota((-BF / 2, ya - TW), (BF / 2, ya - TW), -0.8, f(BF, 0))
    p.cota((zi0, ya + 30), (zi1, ya + 30), 0.01, f(BI, 0))
    p.cota((zi0 - TW, ya - TW), (zi0 - TW, yt + TF), 1.0, f(HW + TF + TW, 1))
    p.texto((0, yt + TF + 85), '\\textbf{Corte B-B} (cajón cerrado, entre ruedas y en las puntas) · esc. 1:2,5', 'south')
    p.texto((0, (ya + yt) / 2), 'sección para RISA:\\\\A = 52,4 cm², I = 4475 cm⁴\\\\41,1 kg/m', 'center', italic=True)
    return p


def arco(c, r, a0, a1, n=24):
    import math
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ----------------------------------------------------------------------------- 2. eje estriado
EJE = dict(x0=-53.0, x1=35.0)
EJE['x2'] = ZC + BI / 2 + TW + 20                # cara exterior del alma del lado motor + 20 de luz al reductor
EJE['x3'] = EJE['x2'] + 225


def eje():
    x0, x1, x2, x3 = EJE['x0'], EJE['x1'], EJE['x2'], EJE['x3']
    p = P('eje', 25)                             # 1:4
    p.rect(x0, -25, x1 - x0, 50, 'nueva')
    for xx in range(int(x0) + 4, int(x1), 6):
        p.linea((xx, -25), (xx, 25), 'sg/fina')
    p.linea((x0, 23.05), (x1, 23.05), 'sg/oculta'); p.linea((x0, -23.05), (x1, -23.05), 'sg/oculta')
    p.rect(x1, -25, x3 - x1, 50, 'nueva')
    k0 = x2 + 12
    p.rect(k0, 25 - 5.5, 200, 5.5, 'corte fina')                # chavetero 14 × 5,5 (DIN 6885 A, 14×9)
    for xe in (x0, x3):
        p.rect(xe - (0 if xe == x0 else 32), -8, 32, 16, 'sg/oculta')     # agujero roscado M16 × 32
    p.eje((x0 - 25, 0), (x3 + 25, 0))
    p.cota((x0, 25), (x1, 25), 0.9, '88 estriado')
    p.cota((x1, 25), (x2, 25), 0.9, f(x2 - x1, 1))
    p.cota((x2, 25), (x3, 25), 0.9, '225')
    p.cota((x0, -25), (x3, -25), -0.9, f(x3 - x0, 1))
    p.cota((x3 - 13 - 200, 25), (x3 - 13, 25), 1.7, '200 chavetero')
    p.cota((x3 - 13, 25), (x3, 25), 1.7, '13', 'above right')
    p.cota((x3, -25), (x3, 25), -0.9, 'Ø50 k6')
    p.cota((x0, -23.05), (x0, 23.05), 0.9, 'Ø46,1')
    p.rotulo('estriado igual al eje F de Demag:\\\\24 dientes, Ø50/46,1\\\\(probable DIN 5480 W 50×2×24)', (x0 + 40, -20), -0.4, -1.6)
    p.rotulo('agujero roscado M16 × 32\\\\en cada punta', (x3 - 16, -8), 0.6, -1.3)
    p.texto(((x0 + x3) / 2, -170), '\\textbf{Eje motriz} (2) · SAE 4140 bonificado 28–32 HRC · esc. 1:4', 'north')
    # corte C-C por el chavetero
    c = (x3 + 110, 0)
    p.pieza(arco(c, 25, 90 + 16.3, 360 + 90 - 16.3) + [(c[0] + 7, c[1] + 25 - 5.5), (c[0] - 7, c[1] + 25 - 5.5)], 'corte')
    p.cota((c[0] - 7, c[1] + 27), (c[0] + 7, c[1] + 27), 0.6, '14')
    p.cota((c[0] + 25, c[1] + 19.5), (c[0] + 25, c[1] + 25), -0.6, '5,5')
    p.texto((c[0], -40), 'C-C', 'north')
    return p


# ----------------------------------------------------------------------------- 3. unión motor–testera
# Lentax F2T3 PH_HB3 (STEP): eje hueco Ø50 H7 a 160 bajo el eje del motor; cubo del eje hueco de x −8 a 222 (Ø100);
# caja de x 22 a 216; cara de las patas 130,9 bajo el eje hueco; 10 agujeros Ø14,3 en la cara de patas.
# w: desde el plano de la rueda hacia el lado motor; v: desde el eje de la rueda.
LX = dict(w_cubo=EJE['x2'])                      # el cubo del eje hueco arranca en la punta del asiento del eje
LX['w_caja0'] = LX['w_cubo'] + 6; LX['w_caja1'] = LX['w_cubo'] + 200; LX['w_motor1'] = LX['w_cubo'] + 562
V_PATA = -130.9
TPL, TCA = 15.875, 9.525                         # PL ⅝″ y ⅜″
W_ALMA = ZC + BI / 2 + TW                        # cara exterior del alma del lado motor
W_RESP = W_ALMA + TPL                            # cara exterior del respaldo de la ménsula
V_RESP = (70.0, V_PATA - TPL)                    # respaldo: de +70 a la cara inferior del asiento
W_ASI = W_ALMA + 240.0                           # punta del asiento
PATAS_W = [LX['w_cubo'] + 222 - 179, LX['w_cubo'] + 222 - 24]   # agujeros de pata (x 179 y 24 del STEP)


def motor_corte():
    p = P('motor_testera_corte', 20)             # 1:5
    yt, ya = d.DRS_TOP, d.DRS_TOP - HW
    zi0, zi1 = ZC - BI / 2, ZC + BI / 2
    # bloque y riel
    p.rect(d.DRS_X0, -93.2, d.DRS_X1 - d.DRS_X0, d.DRS_TOP + 93.2, 'ajena')
    p.rect(-60, -d.R_RUEDA - d.BARRA_H - d.ALA_HEB, 120, d.ALA_HEB, 'ajena'); p.rect(-28.6, -d.R_RUEDA - d.BARRA_H, 57.2, d.BARRA_H, 'ajena')
    p.rect(-3.25, -d.R_RUEDA - d.BARRA_H - 120, 6.5, 120 - d.ALA_HEB, 'ajena')
    # cajón en corte
    p.rect(ZC - BF / 2, yt, BF, TF, 'corte'); p.rect(zi0 - TW, ya, TW, HW, 'corte inv')
    p.pieza([(zi1, ya), (zi1 + TW, ya), (zi1 + TW, -40), (zi1, -40)], 'corte inv'); p.pieza([(zi1, 40), (zi1 + TW, 40), (zi1 + TW, yt), (zi1, yt)], 'corte inv')
    # ménsula: respaldo (con agujero Ø80), asiento y cartela (vista, detrás del corte)
    p.pieza([(W_ALMA, V_RESP[1]), (W_RESP, V_RESP[1]), (W_RESP, -40), (W_ALMA, -40)], 'corte')
    p.pieza([(W_ALMA, 40), (W_RESP, 40), (W_RESP, V_RESP[0]), (W_ALMA, V_RESP[0])], 'corte')
    p.pieza([(W_RESP, V_PATA - TPL), (W_ASI, V_PATA - TPL), (W_ASI, V_PATA), (W_RESP, V_PATA)], 'corte')
    p.pieza([(W_RESP, V_PATA), (W_RESP + 180, V_PATA), (W_RESP, V_PATA + 100)], 'nueva')
    # eje propio y Lentax (contorno del STEP)
    p.rect(EJE['x0'], -25, EJE['x3'] - EJE['x0'], 50, 'chapa vista')
    p.rect(LX['w_cubo'], -50, 230, 100, 'fantasma')
    p.rect(LX['w_caja0'], V_PATA, 194, 299.1 - V_PATA, 'fantasma')
    p.rect(LX['w_caja1'], 59, LX['w_motor1'] - LX['w_caja1'], 200, 'fantasma')
    p.eje((LX['w_caja1'] - 20, 159), (LX['w_motor1'] + 20, 159))
    p.eje((-90, 0), (EJE['x3'] + 40, 0))
    # bulones de pata
    for wb in PATAS_W:
        p.rect(wb - 6, V_PATA - TPL - 14, 12, TPL + 14 + 12, 'bulon v')
        p.eje((wb, V_PATA - TPL - 30), (wb, V_PATA + 30))
    # soldaduras
    p.filete((W_ALMA, V_RESP[0]), (0, 1), (1, 0), 4)
    p.sold((W_ALMA + 2, V_RESP[0] + 2), -2.6, 2.4, 'a', 'z4', cola='3 lados')
    for v0, dv in ((V_PATA, 1), (V_PATA - TPL, -1)):
        p.filete((W_RESP, v0), (1, 0), (0, dv), 6)
    p.sold((W_RESP + 3, V_PATA - TPL - 3), 0.6, -2.4, 'b', 'z6', cola='asiento · E70 · K3')
    p.sold((W_RESP + 1, V_PATA + 60), 5.0, -0.4, 'b', 'z6', cola='cartela')
    # cotas desde caras
    p.cota((W_ALMA, V_RESP[1]), (W_RESP, V_RESP[1]), -0.6, '15,9')
    p.cota((W_RESP, V_RESP[1]), (W_ASI, V_RESP[1]), -0.6, f(W_ASI - W_RESP, 1))
    p.cota((W_RESP, V_RESP[1]), (PATAS_W[0], V_RESP[1]), -1.3, f(PATAS_W[0] - W_RESP, 1))
    p.cota((PATAS_W[0], V_RESP[1]), (PATAS_W[1], V_RESP[1]), -1.3, f(PATAS_W[1] - PATAS_W[0], 0))
    p.cotav((W_ASI, V_PATA), (ZC + BF / 2, yt + TF), W_ASI + 45, f(yt + TF - V_PATA, 1))
    p.cotav((W_RESP, V_RESP[0]), (ZC + BF / 2, yt), W_RESP + 15, f(yt - V_RESP[0], 0), 'left')
    p.cota((W_RESP, V_PATA), (W_RESP, V_PATA + 100), 0.5, '100')
    p.cota((W_ALMA + 20, -40), (W_ALMA + 20, 40), 0.01, 'Ø80', 'right=2mm')
    p.rotulo('Lentax F2T3 + IEC 90L\\\\(contorno del STEP)', (LX['w_caja1'] + 150, 259), 0.6, 0.8)
    p.rotulo('eje hueco Ø50 H7\\\\sobre el asiento Ø50 k6', (LX['w_cubo'] + 150, 25), 3.6, 0.2)
    p.rotulo('respaldo PL ⅝″\\\\(agujero Ø80)', (W_RESP, 55), 1.2, 3.6)
    p.rotulo('asiento PL ⅝″', (W_ASI - 5, V_PATA - TPL / 2), 1.2, 0.4)
    p.rotulo('pata: M12 8.8 + buje elástico\\\\(agujeros Ø14,3 del STEP)', (PATAS_W[1] + 6, V_PATA - TPL - 10), 1.6, -1.2)
    p.rotulo('bloque DRS', (-30, -60), -1.8, -0.4)
    p.texto((250, -330), '\\textbf{Unión motor–testera, corte por el eje motriz} (u = 0) · esc. 1:5', 'north')
    return p


def motor_planta():
    """Planta del asiento de la ménsula (u horizontal a lo largo del riel, w vertical desde la cara del alma)."""
    p = P('motor_testera_planta', 25)
    B2 = 160.0
    p.rect(-B2, 0, 2 * B2, TPL, 'nueva')                           # respaldo visto de canto
    p.rect(-B2, TPL, 2 * B2, W_ASI - W_RESP, 'nueva')               # asiento
    for su in (-1, 1):
        p.rect(-B2 if su < 0 else B2 - TCA, TPL, TCA, 180, 'corte')
    for wb in PATAS_W:
        for ub in (-80, 80):
            p.circ((ub, wb - W_ALMA), 7.15)
            p.circ((ub, wb - W_ALMA), 20, 'sg/oculta', fill=None)
    p.eje((0, -20), (0, W_ASI - W_ALMA + 20))
    p.rect(-129.5, LX['w_cubo'] + 222 - 187 - W_ALMA, 259, 171, 'fantasma')
    p.cota((-B2, W_ASI - W_ALMA), (B2, W_ASI - W_ALMA), 0.9, f(2 * B2, 0))
    p.cota((-80, W_ASI - W_ALMA), (80, W_ASI - W_ALMA), 0.4, '160')
    p.cota((B2, TPL), (B2, PATAS_W[0] - W_ALMA), -0.9, f(PATAS_W[0] - W_RESP, 1))
    p.cota((B2, PATAS_W[0] - W_ALMA), (B2, PATAS_W[1] - W_ALMA), -0.9, f(PATAS_W[1] - PATAS_W[0], 0))
    p.cota((B2, TPL), (B2, W_ASI - W_ALMA), -1.8, f(W_ASI - W_RESP, 1))
    p.cota((-B2, TPL), (-B2, TPL + 180), 0.6, '180')
    p.rotulo('cartela PL ⅜″ (2)', (-B2 + TCA / 2, TPL + 120), -0.9, 0.4)
    p.rotulo('4 agujeros Ø14 + buje elástico Ø40', (80 + 20, PATAS_W[1] - W_ALMA), 0.9, 0.9)
    p.texto((0, -40), '\\textbf{Planta del asiento} · esc. 1:4 · alma abajo; pata del Lentax en trazo y punto', 'north')
    return p


# ----------------------------------------------------------------------------- 4. garra antivuelco
def garra():
    """Corte por la garra (x entre 1440 y 1700). Horizontal: z del carro (testera z = +750); vertical: desde el eje de la rueda."""
    p = P('garra', 40)                           # 1:2,5
    yt, ya = d.DRS_TOP, d.DRS_TOP - HW
    zc = d.Z_RIEL + ZC                           # el lado motor (+ZC) queda hacia afuera del carro
    zo0, zo1 = zc + BI / 2, zc + BI / 2 + TW     # alma exterior
    zi0, zi1 = zc - BI / 2 - TW, zc - BI / 2     # alma interior
    y_ala = -(d.R_RUEDA + d.BARRA_H + d.ALA_HEB)
    y_lab = y_ala - d.LUZ_GARRA - 6 - T1
    zp0, zp1 = zc + BF / 2, zc + BF / 2 + T1     # pierna: apoya en los cantos de las alas (sobresalen 4,25 del alma)
    zl0, zl1 = d.G_LABIO_IN, zp1 + 10            # labio, pasa 10 por fuera de la pierna
    # cajón cerrado en corte
    p.rect(zc - BF / 2, yt, BF, TF, 'corte'); p.rect(zc - BF / 2, ya - TW, BF, TW, 'corte')
    p.rect(zi0, ya, TW, HW, 'corte inv'); p.rect(zo0, ya, TW, HW, 'corte inv')
    # riel (ajeno)
    p.rect(d.Z_RIEL - 60, y_ala, 120, d.ALA_HEB, 'ajena'); p.rect(d.Z_RIEL - 28.6, y_ala + d.ALA_HEB, 57.2, d.BARRA_H, 'ajena')
    p.rect(d.Z_RIEL - 3.25, y_ala - 80, 6.5, 80, 'ajena')
    # garra: labio y pierna en corte, patín de bronce
    p.rect(zl0, y_lab, zl1 - zl0, T1, 'corte inv')
    p.rect(zp0, y_lab + T1, T1, yt + TF - y_lab - T1, 'corte')
    p.rect(zl0, y_lab + T1, d.G_PUNTA_ALA + 3 - zl0, 6, 'perfil')       # patín: termina antes del filete z10
    # bujes pasantes y bulones M20
    for yy in (yt - 40, yt - 140):
        p.rect(zi0, yy - 16.85, zp0 - zi0, 33.7, 'sg/oculta')          # buje: de la cara del alma interior al canto de las alas
        p.rect(zi0 - 18, yy - 15, 18, 30, 'hex'); p.rect(zp1, yy - 15, 18, 30, 'hex')
        p.eje((zi0 - 35, yy), (zp1 + 35, yy))
    # soldaduras: pierna sobre el labio (doble filete), bujes a las almas
    p.filete((zp0, y_lab + T1), (0, 1), (-1, 0), 10); p.filete((zp1, y_lab + T1), (0, 1), (1, 0), 10)
    p.sold((zp1 + 2, y_lab + T1 + 2), 1.6, -1.6, 'b', 'z10', cola='E70 · K3')
    p.sold((zi0, yt - 140 + 17), -1.4, -1.6, 'a', 'z4', todo_alrededor=True, cola='buje a las dos almas')
    p.filete((zc - BF / 2 + 4.25, ya), (-1, 0), (0, 1), 4)
    # cotas desde caras
    p.cota((zp1, y_lab + T1), (zp1, yt + TF), -1.8, f(yt + TF - y_lab - T1, 1))
    p.cota((zp1, yt - 40), (zp1, yt + TF), -0.9, f(TF + 40, 1))
    p.cota((zp1, yt - 140), (zp1, yt - 40), -0.9, '100')
    p.cota((zl0, y_lab), (zp0, y_lab), -0.7, f(zp0 - zl0, 1))
    p.cota((zp0, y_lab), (zp1, y_lab), -0.7, '25,4')
    p.cota((zp1, y_lab), (zl1, y_lab), -0.7, '10', 'below right')
    p.cotah((zl0, y_lab + T1 + 6), (d.G_PUNTA_ALA, y_ala), y_ala + d.ALA_HEB + 40, f(d.G_PUNTA_ALA - zl0, 0))
    p.cotav((d.G_PUNTA_ALA + 10, y_lab + T1 + 6), (d.G_PUNTA_ALA, y_ala), d.G_PUNTA_ALA - 40, '5', 'left')
    p.rotulo('pierna PL 1″', (zp1, 60), 2.6, 0)
    p.rotulo('labio PL 1″', (zl0 + 15, y_lab + 5), 0.4, -1.8)
    p.rotulo('patín de bronce 6\\\\(M8 avellanados)', (zl0 + 8, y_lab + T1 + 3), -2.4, -2.4)
    p.rotulo('M20 10.9 pasante + buje\\\\Ø33,7 × 4,5 entre almas', (zi0 - 18, yt - 40), -1.3, 0.9)
    p.rotulo('HEB 120 + barra □2¼″', (d.Z_RIEL - 50, y_ala + 5), -1.8, -0.6)
    p.texto((zc, -260), '\\textbf{Garra antivuelco, corte en la punta de la testera} (4) · esc. 1:2,5', 'north')
    return p


# ----------------------------------------------------------------------------- 5. unión regulable
def _agujeros_patron(p):
    for sx in (-50, 50):
        for sy in (-50, 50):
            p.circ((sx, sy), 11)
    p.eje((-125, 0), (125, 0)); p.eje((0, 125), (0, -40))


def enganche_piston():
    p = P('enganche_piston', 25)
    pts = [(-100, 100), (100, 100), (100, -100), (55, -200)] + arco((0, -200), 55, 0, -180) + [(-55, -200), (-100, -100)]
    p.pieza(pts, 'nueva')
    p.rect(-100, -100, 200, 200, 'sg/oculta')
    _agujeros_patron(p)
    p.circ((0, -200), 13); p.eje((0, -170), (0, -275)); p.eje((-75, -200), (75, -200))
    p.cota((-100, 100), (100, 100), 0.6, '200')
    p.cota((-100, 100), (-50, 100), 1.2, '50') ; p.cota((-50, 100), (50, 100), 1.2, '100')
    p.cotav((100, 100), (0, -200), 160, '300')
    p.cotav((100, 100), (100, 50), 125, '50', 'left'); p.cotav((100, 50), (100, -50), 125, '100', 'left')
    p.diam((0, -200), 13, -35, 'Ø26 (perno Ø25)', 1.4)
    p.diam((0, -200), 55, 215, 'R55', 0.8)
    p.rotulo('4 × Ø22 · M20 10.9 pretensados\\\\a la placa ⅝″ del fabricante (oculta)', (-50, -50), -1.6, -1.7)
    p.texto((0, -310), '\\textbf{Placa de enganche superior, variante Pistón} · PL 1″ F-24 · 2 · esc. 1:4', 'north')
    return p


def enganche_tensores():
    p = P('enganche_tensores', 25)
    e1, e2 = (-55, -190), (25, -300)
    pts = [(-100, 100), (100, 100), (100, -100), (70, -300)] + arco(e2, 45, 0, -180) + arco(e1, 45, -60, -180) + [(-100, 100)]
    p.pieza(pts, 'nueva')
    p.rect(-100, -100, 200, 200, 'sg/oculta')
    _agujeros_patron(p)
    for e in (e1, e2):
        p.circ(e, 11.5); p.eje((e[0] - 55, e[1]), (e[0] + 55, e[1])); p.eje((e[0], e[1] + 30), (e[0], e[1] - 60))
    p.cota((-100, 100), (100, 100), 0.6, '200')
    p.cotav((100, 100), e1, 160, '290'); p.cotav((100, 100), e2, 230, '400')
    p.cotah((-100, -100), e1, -380, '45', 'below'); p.cotah(e1, e2, -380, '80', 'below')
    p.diam(e1, 11.5, 150, 'Ø23 · tensor corto 1″ × 6″', 1.6)
    p.diam(e2, 11.5, -30, 'Ø23 · tensor largo 1″ × 18″', 1.4)
    p.diam(e2, 45, 230, 'R45', 0.7)
    p.texto((0, -420), '\\textbf{Placa de enganche superior, variante Tensores} · PL 1″ F-24 · 2 · esc. 1:4', 'north')
    return p


def pivote():
    """Vista A (corte por el perno) y vista B (de costado, a lo largo del perno). Horquilla soldada sobre una base PL ⅝″ en el tubo del carro."""
    p = P('pivote', 25)
    G, HP, HB, RB = 27.0, 150.0, 60.0, 15.875     # separación, eje del perno sobre la base, radio superior, base
    # --- vista A
    p.rect(-40, -80, 80, 80, 'corte')                                           # tubo 80×80 en corte
    p.rect(-40 + 4.75, -80 + 4.75, 80 - 9.5, 80 - 9.5, 'ajena')
    p.rect(-80, 0, 160, RB, 'corte')                                           # base PL ⅝″
    for sx in (-1, 1):
        x0 = G / 2 if sx > 0 else -G / 2 - T1
        p.rect(x0, RB, T1, HP + HB, 'corte inv')
    p.rect(-G / 2 + 0.8, RB + HP - 120, T1, 200, 'nueva')                      # placa de enganche inferior (corte no)
    p.rect(-G / 2 - T1 - 20, RB + HP - 20, G + 2 * T1 + 40, 40, 'bulon')        # perno Ø40
    p.rect(-G / 2 - T1 - 30, RB + HP - 30, 10, 60, 'bulon')                     # cabeza Ø60 × 10
    p.eje((-110, RB + HP), (110, RB + HP)); p.eje((0, -95), (0, RB + HP + HB + 25))
    # soldaduras: base al tubo (todo alrededor), chapas de horquilla a la base (½V desde afuera, penetración completa)
    p.filete((40, 0), (1, 0), (0, -1), 6); p.filete((-40, 0), (-1, 0), (0, -1), 6)
    p.filete((G / 2 + T1, RB), (1, 0), (0, 1), 8); p.filete((-G / 2 - T1, RB), (-1, 0), (0, 1), 8)
    p.sold((41, -2), 1.4, -1.0, 'a', 'z4', todo_alrededor=True, cola='base al tubo')
    p.sold((G / 2 + T1 + 1, RB + 3), 1.8, 0.8, 'a', '', tipo='hv', cola='½V pen. completa, desde afuera')
    p.cotah((-G / 2, RB + HP + HB), (G / 2, RB + HP + HB), RB + HP + HB + 25, '27')
    p.cotah((-G / 2 - T1, RB + HP + HB), (-G / 2, RB + HP + HB), RB + HP + HB + 55, '25,4')
    p.cotah((-80, 0), (80, 0), -110, '160', 'below')
    p.cotav((-G / 2 - T1, RB), (-G / 2 - T1, RB + HP), -95, '150', 'left')
    p.rotulo('perno Ø40 SAE 4140, cabeza Ø60 × 10;\\\\placa de retención con 2 M10 del otro lado', (-G / 2 - T1 - 25, RB + HP + 30), -1.2, 1.2)
    p.rotulo('placa de enganche inferior PL 1″\\\\(ojo Ø41, a la placa del fabricante)', (0, RB + HP + 75), 1.5, 1.4)
    p.rotulo('tubo del carro 80×80', (-40, -60), -1.0, -0.6)
    p.texto((0, -150), 'Vista A (corte por el perno)', 'north')
    # --- vista B, desplazada
    ox = 560
    p.rect(ox - 150, -80, 300, 80, 'ajena')
    p.rect(ox - 80, 0, 160, RB, 'nueva')
    pts = [(ox - 60, RB), (ox + 60, RB), (ox + 60, RB + HP)] + arco((ox, RB + HP), HB, 0, 180) + [(ox - 60, RB + HP)]
    p.pieza(pts, 'nueva')
    p.circ((ox, RB + HP), 20.5)
    p.eje((ox - 80, RB + HP), (ox + 80, RB + HP)); p.eje((ox, RB + HP - 80), (ox, RB + HP + HB + 20))
    p.cotah((ox - 60, RB + 40), (ox + 60, RB + 40), RB + 40, '120')
    p.cotav((ox + 60, RB), (ox + 60, RB + HP), ox + 120, '150')
    p.diam((ox, RB + HP), 20.5, -40, 'Ø41', 1.0)
    p.diam((ox, RB + HP), HB, 45, 'R60', 0.8)
    p.texto((ox, -150), 'Vista B (horquilla de costado)', 'north')
    p.texto((ox / 2, -200), '\\textbf{Pivote del agarre inferior} (2) · horquilla 2 × PL 1″ y base PL ⅝″ F-24 · esc. 1:4', 'north')
    return p


def oreja():
    p = P('oreja', 25)
    L, R = 160.0, 40.0
    p.rect(-80, -100, 80, 200, 'ajena')                    # tubo del nudo, vista
    pts = [(0, -60), (L - R * 0.6, -60)] + arco((L, 0), R, -110, 110) + [(L - R * 0.6, 60), (0, 60)]
    p.pieza(pts, 'nueva')
    p.circ((L, 0), 11.5)
    p.eje((-95, 0), (L + R + 25, 0)); p.eje((L, -55), (L, 55))
    p.filete((0, 60), (1, 0), (0, 1), 8); p.filete((0, -60), (1, 0), (0, -1), 8)
    p.sold((2, -62), 1.4, -0.9, 'b', 'z6', cola='E70 · K3')
    p.cotah((0, 60), (L, 0), 95, f(L, 0) + ' (cilindro: 400)')
    p.cotav((L - R * 0.6, -60), (L - R * 0.6, 60), 70, '120', 'left, yshift=5mm')
    p.diam((L, 0), 11.5, -50, 'Ø23 tensor · Ø26 cilindro', 1.3)
    p.diam((L, 0), R, 40, 'R40', 0.7)
    p.rotulo('tubo del nudo de la torre', (-40, -80), -0.8, -0.5)
    p.texto((40, -140), '\\textbf{Oreja de la torre} · PL 1″ F-24 en el eje del vínculo · esc. 1:4', 'north')
    return p


# ----------------------------------------------------------------------------- 6. canasto
def canasto():
    p = P('canasto', 5)                          # 1:20
    t80, t50, piso = 80.0, 50.0, 6.35
    y0 = 700.0                                   # eje de los tubos del fondo (RISA)
    yp = y0 + t80 / 2 + piso                     # cara superior del piso
    p.rect(-612.5 - 40, y0 - 40, 1225 + 80, t80, 'ajena')
    for xx in (-612.5, 612.5):
        p.rect(xx - 25, y0 + 40, t50, 3000 - 25 - y0 - 40, 'ajena')
    p.rect(-612.5 - 25, 3000 - 25, 1225 + 50, t50, 'ajena')
    p.rect(-612.5 - 40, y0 + 40, 1225 + 80, piso, 'corte fina')
    y = yp
    for i in range(d.N_LOSAS):
        p.rect(-d.LX / 2, y, d.LX, d.LH, 'nueva'); y += d.LH
    y_top = y
    for i in range(2):
        p.rect(-d.LX / 2, y, d.LX, 25.4, 'perfil'); y += 25.4
    p.rect(-450, 3025, 900, 12.7, 'nueva')                                   # traba superior
    for xb in (-300, 300):
        p.rect(xb - 8, y, 16, 3025 + 12.7 + 20 - y, 'bulon v')
    p.linea((-700, yp + d.N_LOSAS * d.LH / 2), (700, yp + d.N_LOSAS * d.LH / 2), 'eje')
    p.sold((612.5 + 40, y0 + 40 + 3), 1.2, 0.8, 'a', 'z4', der='4 × 50 (150)', largo_cm=2.4, cola='piso, 2 lados')
    p.cotav((d.LX / 2, yp), (d.LX / 2, y_top), 612.5 + 160, f'{d.N_LOSAS} × {f(d.LH, 0)} = {f(d.N_LOSAS * d.LH, 0)}')
    p.cotav((d.LX / 2, y), (612.5, 3000 - 25), 612.5 + 160, f(3000 - 25 - y, 1) + ' libre al techo', 'right')
    p.cotav((-d.LX / 2, yp), (-700, yp + d.N_LOSAS * d.LH / 2), -612.5 - 150, f(d.N_LOSAS * d.LH / 2, 0) + ' al CG', 'left')
    p.cotah((-612.5 + 25, y_top - 200), (-d.LX / 2, y_top - 200), y_top - 200, f(612.5 - 25 - d.LX / 2, 1))
    p.cotah((-d.LX / 2, yp), (d.LX / 2, yp), yp + 80, f(d.LX, 0))
    p.rotulo('piso PL ¼″ sobre el marco inferior', (-400, y0 + 40 + 3), -1.0, -1.0)
    p.rotulo('traba: 2 planchuelas 2″ × ½″\\\\con 2 M16 de apriete c/u', (-300, 3025 + 12.7), -1.2, 0.7)
    p.rotulo('losa H-25 1100 × 600 × 310', (0, yp + 2.5 * d.LH), 2.0, 0.3)
    p.rotulo('chapas de ajuste PL 1″ (0 a 2)', (300, y_top + 25), 2.4, 0.6)
    p.texto((0, 380), '\\textbf{Canasto y contrapeso, elevación} · esc. 1:20 · cotas desde la cara del piso', 'north')
    return p


def canasto_planta():
    p = P('canasto_planta', 12.5)                # 1:8
    zc = 0.0
    zf = 350.0                                   # mitad de 700 entre ejes de postes
    for xx in (-612.5, 612.5):
        for zz in (-zf, zf):
            p.rect(xx - 25, zz - 25, 50, 50, 'corte')
    p.rect(-612.5 - 25, -zf - 25, 1225 + 50, 700 + 50, 'sg/oculta')
    p.rect(-d.LX / 2, -d.LZ / 2, d.LX, d.LZ, 'nueva')
    gz = zf - 25 - 11                            # cara de la guía
    for xx in (-612.5, 612.5):
        for sz in (-1, 1):
            z0 = sz * (zf - 25) - (11 if sz > 0 else 0)
            p.rect(xx - 30, z0, 60, 11, 'perfil')
    p.cotah((-612.5 + 25, zf + 25), (612.5 - 25, zf + 25), zf + 90, f(1225 - 50, 0) + ' libre entre postes')
    p.cotah((-d.LX / 2, -d.LZ / 2), (d.LX / 2, -d.LZ / 2), -zf - 90, f(d.LX, 0), 'below')
    p.cotav((612.5 + 25, -zf + 25), (612.5 + 25, zf - 25), 612.5 + 110, f(700 - 50, 0) + ' libre', 'right')
    p.cotav((-d.LX / 2, -d.LZ / 2), (-d.LX / 2, d.LZ / 2), -d.LX / 2 - 25, f(d.LZ, 0), 'left')
    p.rotulo('guía UHMW 11 × 60 × 300, 2 M8 al poste', (612.5 - 30, zf - 25 - 5), -1.8, 0.9)
    p.rotulo('poste 50×50 del canasto', (-612.5 - 25, -zf), -0.9, -0.6)
    p.texto((0, -zf - 160), '\\textbf{Canasto, planta en el nivel de las losas} · esc. 1:8', 'north')
    return p


FIGS = [testera_elev, testera_corte, testera_corte_B, eje, motor_corte, motor_planta, garra, enganche_piston, enganche_tensores, pivote, oreja, canasto, canasto_planta]

if __name__ == '__main__':
    for fn in FIGS:
        p = fn()
        print(p.nombre, p.compilar(OUT))
