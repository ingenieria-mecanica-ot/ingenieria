"""Lámina comparativa de los tres Lentax que sirven. Uso: python3 lamina_opciones.py <carpeta de vistas>"""
import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
O = Path(sys.argv[1])
fig, ax = plt.subplots(3, 3, figsize=(19, 15.4)); fig.subplots_adjust(.005, .035, .995, .965, .01, .03)
for i, (o, t) in enumerate((('kl2', '1. KL2 en ángulo recto (recomendado)'), ('f2', '2. F2T3 acostado, tomado de su oreja'), ('b2', '3. Sinfín BLOC2 B2-150'))):
    for r, a in enumerate(('', '_abajo', '_arriba')):
        x = ax[r][i]; x.imshow(plt.imread(O / f'{o}{a}.png')); x.axis('off')
    ax[0][i].set_title(t, fontsize=16, color='#0A6836', weight='bold', loc='left')
fig.text(.01, .01, 'CONCEPTO, no es para fabricar. KL2 y B2-150 ESQUEMÁTICOS, con medidas de los catálogos Lentax 722 y 423. F2T3: DXF de Lentax, sin la brida. Naranja: pieza nueva. Verde: igual que hoy.', fontsize=12)
fig.savefig(O / 'tres-lentax.png', dpi=100); fig.savefig(O / 'tres-lentax.pdf', dpi=120)
