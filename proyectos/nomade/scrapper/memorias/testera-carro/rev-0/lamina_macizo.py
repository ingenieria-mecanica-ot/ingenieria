"""Lámina: eje hueco contra eje macizo clavado en la rueda. Uso: python3 lamina_macizo.py <carpeta de vistas> [recorte del catálogo GH]"""
import sys, pickle, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.path import Path as MP; from matplotlib.patches import PathPatch
O = Path(sys.argv[1]); G = len(sys.argv) > 2
def color(n):
    for k, c in (('Rueda', '#c0392b'), ('Reten', '#222'), ('Rodamiento', '#f1c40f'), ('Eje', '#8fa3b5'), ('Reductor', '#8db4d6'), ('Chaveta', '#111'), ('Separador', '#d9d9d9'), ('Seeger', '#111'), ('Barra', '#bbb'), ('HEB', '#ddd'), ('Tornillo', '#555'), ('Tap', '#e59866'), ('Caja', '#e59866'), ('Alma', '#0A6836')):
        if n.startswith(k): return c
    return '#7fb394'
def corte(ax, o):
    C = pickle.load(open(O / f'{o}_corte.pkl', 'rb'))
    for n in sorted(C, key=lambda n: ('Rodam' in n, 'Reten' in n, 'Chaveta' in n, 'Tornillo' in n)):
        for ws in C[n]:
            v = [p for w in ws for p in w]; c = [q for w in ws for q in [1] + [2] * (len(w) - 2) + [79]]
            ax.add_patch(PathPatch(MP(v, c), fc=color(n), ec='#222', lw=.7))
    ax.set_xlim(1100, 625); ax.set_ylim(-215, 190); ax.set_aspect('equal'); ax.axis('off')
def rot(ax, t, p, q): ax.annotate(t, p, q, fontsize=12.5, ha='center', va='center', arrowprops=dict(arrowstyle='-', lw=1), bbox=dict(fc='white', ec='none', pad=1))
fig = plt.figure(figsize=(20, 14.6)); gs = fig.add_gridspec(2, 6, left=.01, right=.99, top=.95, bottom=.05, hspace=.08, wspace=.05, height_ratios=(1.25, 1))
a, b = fig.add_subplot(gs[0, :3]), fig.add_subplot(gs[0, 3:]); T = dict(fontsize=17, color='#0A6836', weight='bold', loc='left')
corte(a, 'kl2'); a.set_title('Antes: reductor de eje hueco (corte)', **T); corte(b, 'mac'); b.set_title('Ahora: eje macizo clavado en la rueda (corte)', **T)
rot(a, 'eje nuestro', (850, 0), (935, 165)); rot(a, 'rodamiento', (832, 47), (870, 185)); rot(a, 'rueda', (751, 75), (751, 175)); rot(a, 'reductor', (1010, 60), (1060, 150))
rot(b, 'eje del reductor', (858, -10), (925, 165)); rot(b, 'rodamiento', (832, 55), (870, 185)); rot(b, 'rueda con cubo', (751, 70), (751, 175)); rot(b, 'reductor', (1010, 60), (1060, 150)); rot(b, 'tornillo M16', (745, 0), (690, -150))
for i, (f, t) in enumerate((('mac.png', 'Eje macizo: conjunto'), ('mac_abajo.png', 'Eje macizo: planchuela con un bulón por punta'))):
    x = fig.add_subplot(gs[1, 2 * i:2 * i + 2]); x.imshow(plt.imread(O / f)); x.axis('off'); x.set_title(t, **T)
if G: x = fig.add_subplot(gs[1, 4:]); x.imshow(plt.imread(sys.argv[2])); x.axis('off'); x.set_title('GH: el mismo principio (catálogo, pág. 3)', **T)
fig.text(.01, .015, 'CONCEPTO, no es para fabricar. KL2 ESQUEMÁTICO, con medidas del catálogo Lentax 723. En los cortes: rojo, rueda; amarillo, rodamientos; azul, reductor; naranja, cajas y tapas; verde, cajón.', fontsize=12.5)
fig.savefig(O / 'eje-macizo-y-eje-hueco.png', dpi=100); fig.savefig(O / 'eje-macizo-y-eje-hueco.pdf', dpi=120)
