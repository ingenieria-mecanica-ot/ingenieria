"""Lámina comparativa: F2T3 con brida / KL2 con un solo apoyo. Uso: python3 lamina_kl2.py <carpeta de vistas>"""
import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
O = Path(sys.argv[1]); G, V = '#444', '#0A6836'
fig, ax = plt.subplots(2, 3, figsize=(19, 10.6)); fig.subplots_adjust(.005, .045, .995, .95, .01, .06)
for a, n, t, c in ((ax[0][0], 'A', 'ANTERIOR: F2T3 con brida y cuatro bujes', G), (ax[0][1], 'K', 'NUEVA: KL2 en ángulo recto', V), (ax[0][2], 'K_abajo', 'NUEVA: un solo apoyo con dos tacos de goma', V),
                   (ax[1][0], 'A_arriba', 'ANTERIOR: vista de arriba', G), (ax[1][1], 'K_arriba', 'NUEVA: vista de arriba', V), (ax[1][2], 'K_sale', 'NUEVA: la rueda armada sale por la punta', V)):
    a.imshow(plt.imread(O / f'{n}.png')); a.axis('off'); a.set_title(t, fontsize=14, color=c, weight='bold', loc='left')
fig.text(.01, .014, 'CONCEPTO, no es para fabricar. KL2 y motor 90 L ESQUEMÁTICOS, con medidas del catálogo Lentax 722 (pág. 32). F2T3: DXF de Lentax. Naranja: pieza nueva. Verde: igual que hoy.', fontsize=11.5)
fig.savefig(O / 'comparacion-f2t3-y-kl2.png', dpi=110); fig.savefig(O / 'comparacion-f2t3-y-kl2.pdf', dpi=120)
