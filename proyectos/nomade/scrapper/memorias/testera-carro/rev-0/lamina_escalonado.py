"""Lámina del cabezal con eje escalonado: corte con la función de cada resalte, despiece y salida por la punta. Uso: python3 lamina_escalonado.py <carpeta de vistas>"""
import sys, pickle, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.path import Path as MP; from matplotlib.patches import PathPatch
O = Path(sys.argv[1]); C = pickle.load(open(O / 'esc_corte.pkl', 'rb')); plt.rcParams['hatch.linewidth'] = .5
ST = (('Rueda', '#e6a49c', '//'), ('Eje', '#c9d6e2', ''), ('Rodamiento', '#f7d64a', ''), ('Reten', '#222', ''), ('Chaveta', '#444', ''), ('Casquillo', '#5dade2', '\\\\\\'), ('Placa de la p', '#5dade2', '\\\\\\'), ('Reductor', '#b9cfe4', ''), ('Tornillo', '#777', ''), ('Bulones', '#777', ''), ('Caja', '#f3c9a5', '\\\\'), ('Tapa superior', '#a9cdb6', ''), ('Tapa', '#e8b07f', '//'), ('Barra', '#ccc', ''), ('HEB', '#e4e4e4', ''))
est = lambda n: next(((c, h) for p, c, h in ST if n.startswith(p)), ('#a9cdb6', '//'))
fig = plt.figure(figsize=(21, 20.5)); G = fig.add_gridspec(2, 2, left=.01, right=.99, top=.965, bottom=.03, hspace=.05, wspace=.02, height_ratios=(1.75, 1)); T = dict(fontsize=20, color='#0A6836', weight='bold', loc='left')
a = fig.add_subplot(G[0, :]); Z = ('Rodam', 'Reten', 'Chaveta', 'Tornillo')
for n in sorted(C, key=lambda n: [p in n for p in Z]):
    for ws in C[n]:
        v = [p for w in ws for p in w]; c = [q for w in ws for q in [1] + [2] * (len(w) - 2) + [79]]; fc, h = est(n)
        a.add_patch(PathPatch(MP(v, c), fc=fc, ec='#222', lw=.9, hatch=h))
a.plot((625, 1115), (0, 0), color='#c00', lw=.8, dashes=(14, 3, 3, 3)); a.set_xlim(1175, 530); a.set_ylim(-190, 212); a.set_aspect('equal'); a.axis('off')
a.set_title('Eje propio escalonado: qué función cumple cada resalte', **T)
def g(n, p, q, t, ha='center'):
    a.annotate('', p, q, arrowprops=dict(arrowstyle='-', lw=1.1)); a.plot(*p, 'o', ms=5, color='#111')
    a.text(*q, f'{n}', fontsize=15, weight='bold', color='w', ha='center', va='center', bbox=dict(boxstyle='circle', fc='#0A6836', ec='none')); a.text(q[0] + (11 if ha == 'right' else -11 if ha == 'left' else 0), q[1] + (0 if ha != 'center' else 17 if q[1] > 0 else -17), t, fontsize=13.5, ha=ha, va='center', linespacing=1.25)
g(1, (797, 46), (800, 178), 'Collar Ø100:\nubica la rueda')
g(2, (697, 40), (697, 178), 'Casquillo: aprieta la rueda\ncontra el collar')
g(3, (646, 32), (606, 150), 'Placa con 3 M10:\nun solo apriete fija\nrodamiento, casquillo\ny rueda', 'left')
g(4, (662, 58), (606, 85), 'Rodamiento FIJO:\ntoma el empuje\nen los dos sentidos', 'left')
g(5, (832, 58), (905, 165), 'Rodamiento FLOTANTE:\n2 mm libres de cada lado', 'right')
g(6, (812, 41), (930, 118), 'Resalte Ø85: apoya el aro.\nEl extractor tira de la caja', 'right')
g(7, (862, -36), (905, -165), 'Casquillo: el M16 aprieta reductor\ny rodamiento contra el resalte', 'right')
g(8, (1040, 24), (1105, 118), 'Chaveta 14 × 9 × 75\n(menor que 1.5 d)')
g(9, (1083, -28), (1105, -135), 'Placa y M16: sujetan\nel reductor al eje')
g(10, (702, -49), (606, -60), 'Retenes contra la arena:\ntrabajan sobre el casquillo\ny sobre el resalte', 'left')
for i, (n, t) in enumerate((('esc_despiece.png', 'Despiece: todo entra desde las puntas hacia el collar'), ('esc_sale.png', 'La rueda sale por la punta, armada con sus rodamientos'))):
    x = fig.add_subplot(G[1, i]); x.imshow(plt.imread(O / n)); x.axis('off'); x.set_title(t, **T)
fig.text(.01, .012, 'CONCEPTO, no es para fabricar. Reductor KL2 ESQUEMÁTICO, con medidas del catálogo Lentax 723. Criterios: Shigley 11.ª ed., secciones 7-3, 7-7 y 11-12.', fontsize=14)
fig.savefig(O / 'eje-escalonado.png', dpi=100); fig.savefig(O / 'eje-escalonado.pdf', dpi=120)
