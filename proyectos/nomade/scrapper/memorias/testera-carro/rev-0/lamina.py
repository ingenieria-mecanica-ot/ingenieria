"""Lámina HOY / PROPUESTA. Uso: python3 lamina.py <salida>"""
import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
O = Path(sys.argv[1])
fig, ax = plt.subplots(2, 3, figsize=(19, 10.6)); fig.subplots_adjust(.005, .035, .995, .95, .01, .06)
for a, n, t, c in ((ax[0][0], 'hoy', 'HOY: bloque Demag DRS 200 y eje estriado', '#444'), (ax[0][1], 'P', 'PROPUESTA: brida del Lentax con bujes de goma', '#0A6836'), (ax[0][2], 'agarre', 'PROPUESTA sin el motorreductor: brida, pernos y bujes', '#0A6836'),
                   (ax[1][0], 'hoy_corte', 'HOY: corte por el eje de la rueda', '#444'), (ax[1][1], 'P_corte', 'PROPUESTA: corte por el eje de la rueda', '#0A6836'), (ax[1][2], 'entra', 'PROPUESTA: la rueda armada entra por abajo', '#0A6836')):
    a.imshow(plt.imread(O / f'{n}.png')); a.axis('off'); a.set_title(t, fontsize=14, color=c, weight='bold', loc='left')
fig.text(.01, .012, 'Naranja: pieza nueva. Verde: igual que hoy. Amarillo: eje, rodamientos y pernos. Azul: Lentax F2T3. HOY: STEP «10.04 - Carro Redler - Pistones V8» (24 dic 2026).', fontsize=11.5)
fig.savefig(O / 'testera-hoy-y-propuesta.pdf', dpi=120); fig.savefig(O / 'hoy-propuesta.jpg', dpi=100, pil_kwargs=dict(quality=86))
