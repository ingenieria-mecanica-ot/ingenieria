"""Lámina HOY / PROPUESTA con rótulos. Uso: python3 lamina.py <salida>"""
import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
O = Path(sys.argv[1]); I = lambda n: plt.imread(O / n)
P = lambda z, y: (700 - (z - 950) * 1100/660, 550 - (y - 20) * 1100/660)
fig, ax = plt.subplots(2, 2, figsize=(17, 13.2)); fig.subplots_adjust(.01, .035, .99, .925, .02, .07)
def rot(a, xy, t, xt, c='#222'): a.annotate(t, xy, xytext=xt, fontsize=11, color=c, ha='center', va='center', arrowprops=dict(arrowstyle='-|>', lw=1, color=c), bbox=dict(fc='white', ec=c, lw=.7, boxstyle='round,pad=.25'))
for a, n, t in ((ax[0][0], 'hoy_corte.png', 'HOY: corte por el eje de la rueda (bloque Demag DRS 200)'), (ax[0][1], 'prop_corte.png', 'PROPUESTA: corte por el eje de la rueda'),
                (ax[1][0], 'hoy.png', 'HOY: extremo de la testera motriz'), (ax[1][1], 'prop_sin_motor.png', 'PROPUESTA: mismo extremo, sin el motorreductor')):
    a.imshow(I(n)); a.axis('off'); a.set_title(t, fontsize=14, color='#0A6836', weight='bold', loc='left')
a = ax[0][0]
rot(a, P(750, 100), 'Bloque Demag', (1230, 110)); rot(a, P(845, -200), 'Ménsula del motor (3 chapas)', (420, 1040)); rot(a, P(970, 5), 'Eje estriado Demag', (520, 930))
a = ax[0][1]
rot(a, P(750, 90), 'Rueda Ø200, acero 262 BHN,\ndoble pestaña', (1240, 90)); rot(a, P(980, 0), 'Eje Ø75 / Ø65 / Ø50\nen una pieza', (400, 1030)); rot(a, P(652, -60), 'Caja de rodamiento torneada\n(4 iguales por testera)', (1275, 800)); rot(a, P(829, 50), 'Rodamiento 22213', (930, 190)); rot(a, P(960, -146), 'Brazo de reacción', (300, 860)); rot(a, P(835, -190), 'Garra antivuelco', (800, 1060))
a = ax[1][1]
rot(a, (390, 330), 'Garra con 4 M20 cortos,\nroscados en una placa interior', (420, 90)); rot(a, (1180, 560), 'Puerta abulonada: la rueda\nsale rodando por la punta', (1180, 170)); rot(a, (690, 215), 'Brida de la diagonal,\nen el mismo lugar', (790, 90)); rot(a, (520, 620), 'Oreja del brazo', (300, 960)); rot(a, (1155, 760), 'Barrevía', (1300, 1010)); rot(a, (110, 215), 'Tapa superior\núnica de 6,35', (95, 90))
fig.suptitle('Cabezal de la testera del carro del redler · CONCEPTO, a verificar', fontsize=17, weight='bold', y=.975)
fig.text(.01, .012, 'Naranja: pieza nueva. Verde: igual que hoy. Amarillo: eje y rodamientos. Azul: Lentax F2T3 del CAD. Geometría de HOY: STEP «10.04 - Carro Redler - Pistones V8» (24 dic 2026).', fontsize=11)
fig.savefig(O / 'cabezal-hoy-y-propuesta.png', dpi=130); fig.savefig(O / 'cabezal-hoy-y-propuesta.pdf', dpi=130)
