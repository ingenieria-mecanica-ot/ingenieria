"""Planos D-74 de la testera final del carro (geometría de testera_final.py; cotas desde bordes de pieza).

Media testera (simétrica respecto de x = 0). x desde el centro del carro a lo largo del riel; y desde la cara
inferior de las almas; z transversal desde el eje de la testera. Espesores marcados «a verificar» en
testera_final.json siguen a verificar: el plano es para el CAD, no para fabricar.
Uso: python3 testera_final_planos.py [salida]   (por defecto ../artefactos/carro-redler/planos/)
"""
import os, sys, json
from tikz_plano import P

H = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, '..', 'artefactos', 'carro-redler', 'planos')
T = json.load(open(os.path.join(H, 'testera_final.json'), encoding='utf-8'))
X_FIN, X_INS = T['x_fin'], T['x_ins']
X_INT = 1428.0
G0, G1 = T['x_garra']
IN = 25.4
HW, TW, BW = 220.0, 4.8, 180.0          # alma (alto, espesor), ancho de alas
T18, T18I, TEX = IN / 4, IN / 2, 3 * IN / 8
T26, T27 = 28.6, 22.2
BI = 162.0                               # luz libre entre almas
X03 = 1070.0                             # fin del ala inferior TT-03 (diafragma TT-05)
X26 = (612.5 - 100, 612.5 + 100)         # taco de columna
X27 = (958.0, 1198.0)                    # taco de diagonal
XB = (1080.0, 1420.0)                    # bloque DRS 200 B (CAD)


def f(v, n=1):
    return f'{v:.{n}f}'.replace('.', ',').rstrip('0').rstrip(',') if n else f'{v:.0f}'


def elev():
    p = P('testera_final_elev', 10)      # 1:10
    # almas (vista), ala inferior, alas superiores
    p.rect(0, 0, X_INT, HW)
    p.rect(0, -TW, X03, TW)
    p.rect(0, HW, X_INS, T18)
    p.rect(X_INS, HW, X_INT - X_INS, T18I)
    p.rect(X_INT, -TW, TEX, HW + T18I + TW)           # chapa de extremo ⅜″
    # tacos roscados
    p.rect(X26[0], HW + T18, X26[1] - X26[0], T26)
    p.rect(X27[0], HW + T18I, X27[1] - X27[0], T27)
    # nervios y diafragma (ocultos)
    for xn in (0, 612.5):
        p.rect(xn - TW / 2, 0, TW, HW, 'sg/oculta')
    p.rect(X03 - TW, 0, TW, HW, 'sg/oculta')
    # bloque DRS (ajeno, oculto) y rueda
    p.rect(XB[0], -93.2, XB[1] - XB[0], HW + 93.2, 'sg/oculta')
    p.circ((1250, 0), 100, 'sg/oculta', fill=None)
    p.eje((1250, -130), (1250, HW + 80)); p.eje((0, -60), (0, HW + 80)); p.eje((612.5, -30), (612.5, HW + 80))
    # garra (lado exterior, esquemática)
    p.rect(G0, HW - 317, G1 - G0, 317, 'nueva')
    # soldaduras
    p.sold((X_INS, HW + T18I), 0.6, 0.9, 'a', 'HV', tipo='hv')
    p.filete((X_INT, HW + T18I), (1, 0), (0, 1), 6)
    p.sold((X_INT, -TW), 1.2, -1.0, 'a', 'z4', todo_alrededor=True, cola='chapa de extremo')
    # cotas desde bordes
    yc = HW + T18I + T27
    p.cota((0, yc), (X_FIN, yc), 2.4, f(X_FIN, 1) + ' (media testera)')
    p.cota((0, yc), (X_INS, yc), 1.6, f(X_INS, 0))
    p.cota((X_INS, yc), (X_INT, yc), 1.6, f(X_INT - X_INS, 0))
    p.cota((X26[0], HW + T18 + T26), (X26[1], HW + T18 + T26), 0.6, '200')
    p.cota((0, -TW), (X03, -TW), -2.4, f(X03, 0) + ' (TT-03)')
    p.cota((G0, HW - 317), (G1, HW - 317), -0.6, f(G1 - G0, 0))
    p.cota((0, HW - 317), (G0, HW - 317), -0.6, f(G0, 0))
    p.cotav((X_FIN, 0), (X_FIN, HW), X_FIN + 60, '220')
    p.rotulo('TT-18 ¼″ (tramo central)', (150, HW + T18), 0.6, 0.5)
    p.rotulo('TT-18I ½″ (inserto)', (1400, HW + T18I), 0.6, 0.2)
    p.rotulo('TT-26 taco de columna 200 × 28,6', (X26[0] + 30, HW + T18 + T26), -0.4, 0.9)
    p.rotulo('TT-27 taco de diagonal 240 × 22,2', (X27[1] - 20, HW + T18I + T27), 0.4, 0.9)
    p.rotulo('TT-10 chapa de extremo ⅜″\\\\(diafragma contra el bloque)', (X_INT + TEX, 120), 1.2, 0.3)
    p.rotulo('bloque DRS 200 B (oculto)', (XB[1] - 30, -80), 0.3, -1.4)
    p.rotulo('garra TT-11/12 ⅝″ (esquemática)', (G0 + 20, HW - 290), -0.6, -0.45)
    p.rotulo('nervios TT-29 (x 0 y 612,5) · diafragma TT-05 (x 1070)', (612.5, 30), -1.6, -0.9)
    p.texto((700, -330), '\\textbf{Testera del carro: elevación de media testera} (vista desde afuera, simétrica en x = 0) · esc. 1:10 · HV: penetración total, E70 · espesores a verificar', 'north')
    return p


def planta():
    p = P('testera_final_planta', 10)
    p.rect(0, -BW / 2, X_INS, BW)
    p.rect(X_INS, -BW / 2, X_INT - X_INS, BW)
    p.rect(X_INT, -BW / 2, TEX, BW)
    p.rect(X26[0], -75, X26[1] - X26[0], 150, 'sg/oculta')
    p.rect(X27[0], -75, X27[1] - X27[0], 150, 'sg/oculta')
    for x in (537.5, 687.5, 983.1, 1173.1):
        for z in (-45, 45):
            p.circ((x, z), 10)
    for x in (1112.5, 1387.5):
        for z in (-32.5, 32.5):
            p.circ((x, z), 9)
    for z in (-32.5, 32.5):
        p.circ((1112.5, z), 14, 'sg/oculta', fill=None)
    p.eje((-30, 0), (X_FIN + 40, 0))
    for x in (612.5, 1250):
        p.eje((x, -110), (x, 110))
    yb = BW / 2
    p.cotah((0, yb), (537.5, yb), yb + 40, '537,5')
    p.cotah((537.5, yb), (687.5, yb), yb + 40, '150')
    p.cotah((X_INS, yb), (983.1, yb), yb + 40, '33,1')
    p.cotah((983.1, yb), (1173.1, yb), yb + 40, '190')
    p.cotah((X_INT, -yb), (1387.5, -yb), -yb - 40, '40,5', 'below')
    p.cotah((1112.5, -yb), (1387.5, -yb), -yb - 40, '275', 'below')
    p.cotah((X_INS, -yb), (1112.5, -yb), -yb - 40, '162,5', 'below')
    p.cotav((1173.1, 45), (1173.1, -45), 1210, '90')
    p.cotav((1387.5, 32.5), (1387.5, -32.5), X_FIN + 25, '65')
    p.cotav((X_FIN, yb), (X_FIN, -yb), X_FIN + 70, '180')
    p.rotulo('4 × Ø20 en TT-18 (M16 del taco de columna)', (537.5, 45), -0.3, 1.3)
    p.rotulo('4 × Ø20 en TT-18I (M16 del taco de diagonal)', (983.1, 45), 0.6, 1.3)
    p.rotulo('4 × Ø18 pasantes: M16 del bloque DRS\\\\(rosca a confirmar con el proveedor)', (1387.5, -32.5), 0.6, -1.0)
    p.rotulo('2 × Ø28 en TT-27 (acceso a los M16 interiores)', (1112.5, -32.5), -0.3, -1.6)
    p.texto((700, -300), '\\textbf{Testera del carro: planta del ala superior} (media testera; z desde el eje de la testera) · esc. 1:10', 'north')
    return p


if __name__ == '__main__':
    for fn in (elev, planta):
        q = fn()
        print(q.nombre, q.compilar(OUT))
