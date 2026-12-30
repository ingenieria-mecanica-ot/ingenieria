# Esquema de las tres formas de sujetar el eje a lo largo (sin escala). Los números salen de juego_axial.py
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as p
from matplotlib.patches import Rectangle as R, Ellipse
G, V, O, A, N = '#c9d1cd', '#0a6836', '#d85a30', '#8fb8de', '#1c2b24'
f, ax = p.subplots(1, 3, figsize=(16.5, 5.6))
def b(a, x, y, w, h, c, **k): a.add_patch(R((x, y), w, h, fc=c, ec=N, lw=1, **k))
def rod(a, x, izq, der):                       # izq/der: separación del tope, o None si no hay tope
    for s in (1, -1):
        y = 1.0 if s > 0 else -2.3
        b(a, x - .7, y, 1.4, 1.3, A)
        for d in (-.33, .33): a.add_patch(Ellipse((x + d, y + .65), .5, .75, angle=-12 * s * (1 if d > 0 else -1), fc='white', ec=N, lw=1))
        yb = 2.3 if s > 0 else -2.9
        b(a, x - 1.5, yb, 3, .6, G)
        yt = 1.95 if s > 0 else -2.3
        for q, sg in ((izq, -1), (der, 1)):
            if q is None: continue
            x0 = x + sg * (.7 + q); b(a, min(x0, x0 + sg * .45), yt, .45, .35, V if q == 0 else O)
T = [('HOY', 'Uno sujeto y el otro suelto', (None, None), (0, 0), 'El eje se corre 0.4 mm.\nEl soporte recibe 7.9 kN.\nNo verifica: KL2 1.05, chapa del soporte 1.31.', '#b3261e'),
     ('JUEGO LIBRE EXTRA', 'Flotante, 0.2 mm (SKF, fig. 16)', (.28, None), (None, .28), 'El soporte recibe de 4.7 a 7.9 kN,\nsegún dónde haya quedado el eje\nal abulonar el motor.', '#a05a00'),
     ('RECOMENDADA', 'Los dos sujetos, sin juego extra', (0, 0), (0, 0), 'El soporte recibe hasta 4.4 kN.\nVerifica: KL2 0.58, chapa del soporte 0.75.\nEl juego lo trae el rodamiento.', V)]
for a, (t, s, m, q, r, c) in zip(ax, T):
    b(a, -1.2, -1, 13.2, 2, '#e8ecea'); b(a, 4.6, -3.1, 2.2, 6.2, G); a.text(5.7, 0, 'Rueda', ha='center', va='center', fontsize=12)
    b(a, -4.2, -1.9, 3, 3.8, '#dfe5e2'); a.text(-2.7, 0, 'Motor-\nreductor', ha='center', va='center', fontsize=11)
    b(a, -4.2, -2.25, 4.5, .35, O if t == 'HOY' else G); b(a, -.05, -3.3, .35, 1.4, O if t == 'HOY' else G); a.text(-2.4, -2.85, 'Soporte del motor', ha='center', fontsize=11)
    rod(a, 1.8, *m); rod(a, 9.8, *q)
    a.text(1.8, 3.15, 'Lado del motor', ha='center', fontsize=11); a.text(9.8, 3.15, 'Punta', ha='center', fontsize=11)
    a.set_title(t, fontsize=16, weight='bold', color=c, pad=8); a.text(3.9, 4.15, s, ha='center', fontsize=13)
    a.text(3.9, -5.9, r, ha='center', fontsize=13, linespacing=1.45); a.set_xlim(-4.6, 12.4); a.set_ylim(-6.1, 4.8); a.set_aspect('equal'); a.axis('off')
f.text(.5, .02, 'Verde: tope pegado al rodamiento. Naranja: tope con juego; pieza que no verifica. Esquema sin escala. Usos con límite 0.80: KL2 a lo largo (catálogo) y chapa junto a los bulones a la pared (resistencia).', ha='center', fontsize=11.5)
p.subplots_adjust(left=.01, right=.99, top=.88, bottom=.07, wspace=.04)
import sys; p.savefig(sys.argv[1], dpi=130)
