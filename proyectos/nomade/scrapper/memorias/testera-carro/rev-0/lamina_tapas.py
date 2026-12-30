"""Lámina del cabezal con alojamientos embutidos: conjunto cerrado, corte y orden de armado. Uso: python3 lamina_tapas.py <carpeta de vistas> <captura FORVIS>"""
import sys, pickle, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.path import Path as MP; from matplotlib.patches import PathPatch
O = Path(sys.argv[1]); C = pickle.load(open(O / 'tap_corte.pkl', 'rb')); plt.rcParams['hatch.linewidth'] = .5
ST = (('Rueda', '#e6a49c', '//'), ('Eje', '#c9d6e2', ''), ('Rodamiento', '#f7d64a', ''), ('Reten', '#222', ''), ('Seeger', '#222', ''), ('Chaveta', '#444', ''), ('Casquillo', '#5dade2', '\\\\\\'), ('Reductor', '#b9cfe4', ''), ('Tornillo', '#777', ''), ('Bulones', '#777', ''), ('Caja', '#f3c9a5', '\\\\'), ('Tapa superior', '#a9cdb6', ''), ('Tapa', '#e8b07f', '//'), ('Barra', '#ccc', ''), ('HEB', '#e4e4e4', ''))
est = lambda n: next(((c, h) for p, c, h in ST if n.startswith(p)), ('#a9cdb6', '//'))
fig = plt.figure(figsize=(24, 21)); T = dict(fontsize=21, color='#0A6836', weight='bold', loc='left')
def foto(r, n, t):
    x = fig.add_axes(r); x.imshow(plt.imread(n)); x.axis('off'); x.set_title(t, **T); return x
foto((.01, .60, .38, .36), O / 'tap_cerrada.png', 'Cómo queda: cajón cerrado y tapa')
foto((.40, .60, .32, .36), O / 'tap_motor.png', 'Lado del motor')
x = foto((.74, .62, .25, .30), sys.argv[2], 'La guía: FORVIS'); im = plt.imread(sys.argv[2]); h, w = im.shape[:2]; x.set_xlim(w * .49, w * .90); x.set_ylim(h * .335, h * .085)
a = fig.add_axes((.01, .04, .53, .53)); Z = ('Rodam', 'Reten', 'Seeger', 'Chaveta', 'Tornillo')
for n in sorted(C, key=lambda n: [p in n for p in Z]):
    for ws in C[n]:
        v = [p for q in ws for p in q]; c = [q for u in ws for q in [1] + [2] * (len(u) - 2) + [79]]; fc, hh = est(n)
        a.add_patch(PathPatch(MP(v, c), fc=fc, ec='#222', lw=.9, hatch=hh))
a.plot((640, 1115), (0, 0), color='#c00', lw=.8, dashes=(14, 3, 3, 3)); a.set_xlim(1135, 560); a.set_ylim(-190, 212); a.set_aspect('equal'); a.axis('off')
a.set_title('Corte por la rueda', **T)
def g(n, p, q, t, ha='center'):
    a.annotate('', p, q, arrowprops=dict(arrowstyle='-', lw=1.1)); a.plot(*p, 'o', ms=5, color='#111')
    a.text(*q, f'{n}', fontsize=15, weight='bold', color='w', ha='center', va='center', bbox=dict(boxstyle='circle', fc='#0A6836', ec='none')); a.text(q[0] + (12 if ha == 'right' else -12 if ha == 'left' else 0), q[1] + (0 if ha != 'center' else 20 if q[1] > 0 else -20), t, fontsize=14, ha=ha, va='center', linespacing=1.25)
g(1, (690, 74), (672, 172), 'Alojamiento embutido:\nel mismo en los dos lados')
g(2, (652, 40), (622, 95), 'Tapa plana,\n6 M12', 'left')
g(3, (681, 55), (622, 40), 'Rodamiento\nFIJO', 'left')
g(4, (664, -39), (622, -40), 'Anillo\nSeeger', 'left')
g(5, (826, 55), (880, 165), 'Rodamiento FLOTANTE', 'right')
g(6, (788, 47), (788, 172), 'Collar: ubica la rueda')
g(7, (706, -40), (640, -160), 'Casquillo y retén', 'left')
g(8, (860, -36), (872, -172), 'Casquillo del reductor', 'right')
b = foto((.55, .10, .44, .44), O / 'tap_armado.png', 'Armado')
fig.text(.56, .045, '1. La rueda entra por la punta.   2. El eje entra desde el lado del motor, ya armado con su alojamiento.\n3. Del otro lado van casquillo, alojamiento, rodamiento, anillo y tapa.   4. Reductor y tapa de cabecera.', fontsize=15.5, linespacing=1.5)
fig.text(.01, .012, 'CONCEPTO, no es para fabricar. Reductor KL2 ESQUEMÁTICO, con medidas del catálogo Lentax 723. Criterios: Shigley 11.ª ed., 7-3, 7-7 y 11-12.', fontsize=14)
fig.savefig(O / 'alojamientos-embutidos.png', dpi=90); fig.savefig(O / 'alojamientos-embutidos.pdf', dpi=120)
