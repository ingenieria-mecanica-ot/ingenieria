"""Figura de la hoja de lectura de NS-2: cortes y puntos donde se lee, medidos sobre la malla. Uso: python hoja_lectura.py <malla.npz> <salida.png>"""
import sys
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

m = np.load(sys.argv[1]); x, con, pz, nom = m['x'], m['con'], m['pieza'], [str(n) for n in m['nombres']]
caja = lambda n, ij: (lambda q: q[:, ij])(x[np.unique(con[pz == nom.index(n)])])
S9 = lambda n: 1.5 * (4.75 if 'col' in n or 'CRUZ' in n else 6.35)             # 1,5 catetos de cada cordon (D-146)
# chapa, ejes del dibujo (a: a lo largo del tubo que recibe, b: perpendicular), signos, barra, cordones de la barra, cordones de borde, titulo, rotulos, contorno
CH = [('G8P', (2, 1), (1, 1), (.725, .689), 'w_PRATT_P', ('w_G8P_riel_a', 'w_G8P_col_a'), 'Chapa de la diagonal (G8)', ('larguero 120×120', 'columna 50×50'), (60, 25), 80, 440),
      ('G5P', (2, 0), (1, -1), (.807, .59), 'w_CRUZH_P', ('w_G5P_riel_a', 'w_G5P_trans_a'), 'Chapa de la cruz horizontal (G5)', ('larguero 120×120', 'transversal 80×80'), (60, 40), 50, 400),
      ('G4', (0, 1), (-1, 1), (.61, .793), 'w_CRUZV', ('w_G4_trans_a', 'w_G4_col_a'), 'Chapa de la cruz vertical (G3)', ('transversal 80×80', 'columna 50×50'), (40, 25), 50, 400)]
fig, ax = plt.subplots(1, 3, figsize=(21, 8.6), dpi=120); R = {}
for a, (g, ij, sg, u, barra, bordes, tit, tub, (eb, ec), B, _) in zip(ax, CH):
    P = lambda n: caja(n, list(ij)) * sg; u = np.array(u) / np.hypot(*u); v = np.array([-u[1], u[0]]); q = P(g)
    from scipy.spatial import ConvexHull
    lim = q.max(0) + 45
    a.add_patch(Rectangle((-5, eb - 200), 500, 200, fc='#d5dde5', ec='#33415c')); a.add_patch(Rectangle((ec - 200, eb), 200, 500, fc='#d5dde5', ec='#33415c'))
    a.add_patch(Polygon(q[ConvexHull(q).vertices], fc='#b7d3b5', ec='#2f5d3a', lw=1.6))
    for n in bordes: c = P(n); a.add_patch(Rectangle(c.min(0), *np.ptp(c, axis=0), fc='#d9480f', ec='none', alpha=.9))
    w = np.vstack([P(f'{barra}_{k}_a') for k in 'pm']); s = w @ u; s0, s1 = s.min(), s.max(); assert s0 > 0
    t = np.array([[s0, -B / 2], [s1 + 60, -B / 2], [s1 + 60, B / 2], [s0, B / 2]]); a.add_patch(Polygon(t[:, :1] * u + t[:, 1:] * v, fc='#9fb4c7', ec='#33415c', alpha=.45))
    for k in 'pm': c = P(f'{barra}_{k}_a'); a.add_patch(Polygon(c[ConvexHull(c).vertices], fc='#d9480f', ec='none', alpha=.9))
    # corte A: a 1,5 catetos del arranque de los cordones de la barra, en el ancho de Whitmore (30 grados) recortado por los tubos
    Lw = s1 - s0; sA = s0 - S9(barra); bw = np.linspace(-B / 2 - Lw * np.tan(np.pi / 6), B / 2 + Lw * np.tan(np.pi / 6), 2001); pt = sA * u + bw[:, None] * v; ok = (pt[:, 1] > eb) & (pt[:, 0] > ec); pt = pt[ok]
    a.plot(*pt[[0, -1]].T, color='#c2255c', lw=4); a.annotate('A', pt[len(pt) // 2], color='white', weight='bold', fontsize=15, ha='center', va='center', bbox=dict(boxstyle='circle', fc='#c2255c', ec='none'))
    cr, cc = P(bordes[0]), P(bordes[1]); yb, xb = cr[:, 1].max() + S9(bordes[0]), cc[:, 0].max() + S9(bordes[1])
    a.plot([cr[:, 0].min(), cr[:, 0].max()], [yb] * 2, '--', color='#1c3faa', lw=3); a.annotate('B', (cr[:, 0].max() - 14, yb), color='white', weight='bold', fontsize=15, ha='center', va='center', bbox=dict(boxstyle='circle', fc='#1c3faa', ec='none'))
    a.plot([xb] * 2, [cc[:, 1].min(), cc[:, 1].max()], '--', color='#1c3faa', lw=3); a.annotate('B', (xb, cc[:, 1].max() - 14), color='white', weight='bold', fontsize=15, ha='center', va='center', bbox=dict(boxstyle='circle', fc='#1c3faa', ec='none'))
    # corte C: tubo que recibe, a 1,5 catetos de la punta de la chapa
    for p, d in (((cr[:, 0].max() + S9(bordes[0]), eb), (0, -1)), ((ec, cc[:, 1].max() + S9(bordes[1])), (-1, 0))):
        p = np.array(p); e = p + 38 * np.array(d); a.plot(*np.c_[p, e], color='#2b8a3e', lw=4); a.annotate('C', e, color='white', weight='bold', fontsize=15, ha='center', va='center', bbox=dict(boxstyle='circle', fc='#2b8a3e', ec='none'))
    a.text(lim[0] - 62, eb - 52, tub[0], fontsize=12.5, ha='right'); a.text(ec - 40, lim[1] - 52, tub[1], fontsize=12.5, rotation=90, va='top', ha='right')
    a.set_xlim(ec - 65, lim[0]); a.set_ylim(eb - 65, lim[1]); a.set_aspect('equal'); a.axis('off'); a.set_title(tit, fontsize=16)
    R[g] = dict(A_a_mm_del_nudo=round(sA, 1), A_ancho=round(float(np.ptp(bw[ok])), 1), B_desde_tubo=(round(yb - eb, 1), round(xb - ec, 1)))
fig.legend(handles=[plt.Line2D([], [], color=c, lw=4, ls=l, label=t) for c, l, t in (('#d9480f', '-', 'Cordones de 6,35 y 4,75 mm: fuerza total de cada uno'), ('#c2255c', '-', 'A: chapa, corte al final de la barra (ancho de Whitmore)'),
           ('#1c3faa', '--', 'B: chapa, a 1,5 catetos del pie del cordón'), ('#2b8a3e', '-', 'C: tubo que recibe, a 1,5 catetos de la punta de la chapa'))], loc='lower center', ncol=2, fontsize=14, frameon=False)
fig.subplots_adjust(left=.01, right=.99, top=.93, bottom=.12, wspace=.03); fig.savefig(sys.argv[2]); print(R)
