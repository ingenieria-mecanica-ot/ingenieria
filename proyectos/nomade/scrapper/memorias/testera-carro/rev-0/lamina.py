"""Lámina HOY / opción A / opción B. Uso: python3 lamina.py <salida>"""
import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
O = Path(sys.argv[1])
fig, ax = plt.subplots(2, 3, figsize=(19, 10.6)); fig.subplots_adjust(.005, .035, .995, .93, .01, .05)
for j, (n, t) in enumerate((('hoy', 'HOY: bloque Demag DRS 200 y eje estriado'), ('A', 'OPCIÓN A: eje hueco, brazo y tacos de goma'), ('B', 'OPCIÓN B: eje macizo, soporte y acople'))):
    for i, k in enumerate(('', '_corte')):
        a = ax[i][j]; a.imshow(plt.imread(O / f'{n}{k}.png')); a.axis('off')
        a.set_title(t if not i else 'corte por el eje de la rueda', fontsize=15 if not i else 12, color='#0A6836' if not i else '#444', weight='bold' if not i else 'normal', loc='left')
fig.text(.01, .012, 'Naranja: pieza nueva. Verde: igual que hoy. Amarillo: eje y rodamientos. Azul: Lentax F2T3. HOY: STEP «10.04 - Carro Redler - Pistones V8» (24 dic 2026).', fontsize=11.5)
fig.savefig(O / 'testera-hoy-A-B.png', dpi=120); fig.savefig(O / 'testera-hoy-A-B.pdf', dpi=120); fig.savefig(O / 'hoy-propuesta.jpg', dpi=100, pil_kwargs=dict(quality=86))
