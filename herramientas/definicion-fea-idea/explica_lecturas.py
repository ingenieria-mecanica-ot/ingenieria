"""Figura que explica tres lecturas del FEA con numeros de NS-2 (malla fina, RISA V24). Esquemas, no a escala. Uso: python explica_lecturas.py <salida.png>"""
import sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as P, Rectangle as R
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 12})
BA, CH, CO, F1, V, G = '#a9c7dd', '#3f6f94', '#f0b429', '#b0372b', '#0a6836', '#5d6670'
fig, ax = plt.subplots(1, 3, figsize=(19, 6.6)); fig.subplots_adjust(.015, .03, .985, .9, .06)
for a in ax: a.set_aspect('equal'); a.axis('off'); a.set_xlim(-10, 10); a.set_ylim(-8.6, 9)
def fl(a, p, q, t='', c=F1, dx=0, dy=0, ha='center', w=3):
    a.annotate('', q, p, arrowprops=dict(arrowstyle='-|>', color=c, lw=w, mutation_scale=22)); a.text(p[0] + dx, p[1] + dy, t, color=c, ha=ha, va='center', weight='bold')
def tit(a, t): a.set_title(t, loc='left', fontsize=15, weight='bold', color='#1d2329')

a = ax[0]; tit(a, '8. Los dos cordones de una chapa')
a.add_patch(R((-9, -2.4), 18, 2.4, fc=BA, ec='k')); a.add_patch(R((-1, .12), 2, 6.6, fc=CH, ec='k'))
for s in (-1, 1): a.add_patch(P([(s, .06), (s * 3, .06), (s, 2.1)], fc=CO, ec='k'))
a.text(0, 5.2, 'chapa', color='w', ha='center', rotation=90, va='center'); a.text(0, -1.2, 'pared del larguero', ha='center', va='center')
a.text(-3.2, 2.2, 'cordón A', ha='right'); a.text(3.2, 2.2, 'cordón B', ha='left')
fl(a, (-3.1, .9), (-7.4, .9)); fl(a, (3.1, .9), (7.4, .9)); a.text(-9.4, 1.35, '40,0 kN', color=F1, weight='bold', va='bottom'); a.text(9.4, 1.35, '39,8 kN', color=F1, weight='bold', ha='right', va='bottom')
fl(a, (-2.2, 5.6), (-2.2, 3.3), '12,8 kN', V, dy=.5, dx=-1.2); fl(a, (2.2, 5.6), (2.2, 3.3), '12,1 kN', V, dy=.5, dx=1.2)
a.text(0, -3.1, 'Rojo: iguales y opuestas. Al sumar los dos cordones quedan en 0,2 kN.\nVerde: la fuerza que la chapa le pasa al larguero. Se suma: 24,9 kN.\n\nJuntos (norma y memoria): uso 0,42.\nPor separado (cuenta también lo rojo): uso 0,95.', ha='center', va='top', linespacing=1.5)

a = ax[1]; tit(a, '28. Momentos en la punta de las diagonales')
a.add_patch(R((-9, -1.6), 18, 1.6, fc=BA, ec='k')); a.add_patch(P([(-4.5, 0), (5, 0), (5, 2.2), (2.2, 4.6), (-1.5, 3)], fc=CH, ec='k')); a.text(-.6, 1, 'chapa', color='w', ha='center')
a.add_patch(P([(1, 3.2), (2.5, 1.7), (8.3, 7.4), (6.8, 8.9)], fc=BA, ec='k')); a.text(-8.8, -.8, 'larguero', va='center'); a.text(4.3, 5.1, 'diagonal', rotation=45, ha='center', va='center')
fl(a, (8.9, 5.9), (6.7, 3.7), '', V); a.text(8.3, 4.0, 'fuerza', color=V, weight='bold', ha='left')
a.annotate('', (3.6, 7.9), (6.0, 3.0), arrowprops=dict(arrowstyle='-|>', color=F1, lw=3, mutation_scale=22, connectionstyle='arc3,rad=.75')); a.text(2.6, 8.1, 'momento', color=F1, weight='bold', ha='right')
a.text(0, -2.2, 'Uso a fatiga de esa chapa', ha='center', weight='bold')
for x, t in ((1.6, 'Memoria'), (6.2, 'FEA')): a.text(x, -3.3, t, ha='center', weight='bold')
for y, t, m, f in ((-4.4, 'Sin momento (D-107)', '0,43', '0,32'), (-5.5, 'Con momento de RISA', '1,09', '0,58')):
    a.text(-9, y, t); a.text(1.6, y, m, ha='center', color=F1 if m > '1' else 'k', weight='bold'); a.text(6.2, y, f, ha='center', weight='bold')
a.text(0, -6.5, 'El mismo nudo se informa de las dos formas.\nVerifica la primera; la segunda es control.', ha='center', va='top', linespacing=1.5)

a = ax[2]; tit(a, '29. Cuánta fuerza pasa por el corte')
a.add_patch(R((-9, -1.6), 18, 1.6, fc=BA, ec='k')); a.add_patch(R((-9, -1.6), 2.6, 10, fc=BA, ec='k')); a.add_patch(P([(-6.4, 0), (6.5, 0), (6.5, 1.6), (1.6, 7.4), (-6.4, 7.4)], fc=CH, ec='k'))
a.add_patch(P([(-1.3, 3.5), (.4, 1.8), (6.4, 7.2), (4.7, 8.9)], fc=BA, ec='k')); a.text(3.6, 6.2, '91 kN', color=F1, weight='bold', rotation=42, ha='center', va='center')
a.plot([-3.7, 2.3], [5.3, -.05], color=F1, lw=3, ls='--'); a.text(-4.3, 4.6, 'corte', color='w', weight='bold', ha='center')
fl(a, (-1.2, 2.2), (-3.9, -.2 + .6), '', 'w'); a.text(-4.6, 1.6, '73 kN', color='w', weight='bold', ha='center')
fl(a, (3.2, 3.1), (4.6, .3), '', CO); fl(a, (-1.2, 5.2), (-6.1, 6.2), '', CO); a.text(5.3, 1.6, '18 kN', color=CO, weight='bold', ha='center')
a.text(0, -2.2, 'La memoria manda los 91 kN por el corte.\nEn el FEA pasan 73; los otros 18 llegan a los bordes\nsin cruzarlo (amarillo, camino indicativo).\n\nSi se informa el uso con 73 sin aclararlo, parece que sobra\nmás de lo que sobra. Por eso se escribe siempre\ncuánto pasa y cuánto falta.', ha='center', va='top', linespacing=1.5)
fig.text(.015, .012, 'Nudo inferior NS-2, RISA V24, FEA con malla fina, a verificar. Esquemas sin escala.', color=G, fontsize=11)
fig.savefig(sys.argv[1], dpi=110, facecolor='white')
