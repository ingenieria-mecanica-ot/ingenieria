# HOY al lado de PROPUESTA: bulones de los alojamientos, vista de frente y corte por un bulón. Medidas de testera.py
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Circle, Rectangle; from math import cos, sin, radians
V, N, G = '#0a6836', '#d85a30', '#33404a'
fg, ax = plt.subplots(2, 2, figsize=(11, 9.6), gridspec_kw={'height_ratios': [1.35, 1]})
def rec(a, x0, x1, y0, y1, c): a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=c, ec=G, lw=1))
for j, (t, d, ag, ar, e, k, c, uso) in enumerate((('HOY: 6 M12 a 20 N·m', 12, 13.5, 24, 19, 7.5, G, '0.94, no verifica'), ('PROPUESTA: 8 M12 a 15 N·m', 12, 13.5, 24, 19, 7.5, N, '0.70, verifica'))):
    a = ax[0][j]; a.set_title(t, fontsize=14, weight='bold', color=c); a.add_patch(Circle((0, 0), 111, fc='#e6ebee', ec=G, lw=1.6)); a.add_patch(Circle((0, 0), 46, fc='white', ec=G))
    a.add_patch(Circle((0, 0), 93, fill=False, ec=G, ls='-.', lw=.7))
    for q in ([60 * i for i in range(6)] if j == 0 else [22.5 + 45 * i for i in range(8)]):
        p = (93 * cos(radians(q)), 93 * sin(radians(q))); a.add_patch(Circle(p, ar / 2, fc='white', ec=c, lw=1.4)); a.add_patch(Circle(p, d / 2, fc=c, ec=c))
    a.set_xlim(-125, 125); a.set_ylim(-140, 118); a.set_aspect('equal'); a.axis('off'); a.text(0, -130, 'Tapa Ø222, círculo de bulones Ø186' + (', agujeros girados 22.5°' if j else ''), ha='center', fontsize=10.5, color=G)
    b = ax[1][j]                                                     # corte: x = desde la cara de la pared, y = radio
    rec(b, -19.05, 0, 80, 125, '#cfd8dc'); rec(b, -30, 0, 70, 80, '#a9cdb9'); rec(b, 0, 12, 70, 111, '#a9cdb9'); rec(b, 12.2, 24.2, 46, 111, '#e6ebee'); rec(b, 5.4, 12.2, 64, 69.9, '#e6ebee')
    rec(b, 0, 24.2, 93 - ag / 2, 93 + ag / 2, 'white'); rec(b, -13.5, 26.7, 93 - d / 2, 93 + d / 2, c); rec(b, 24.2, 26.7, 93 - ar / 2, 93 + ar / 2, 'white'); rec(b, 26.7, 26.7 + k, 93 - e / 2, 93 + e / 2, c)
    b.annotate('', (32, 111) if 0 else (-24, 111), (-24, 93), arrowprops=dict(arrowstyle='<->', color=G)); b.plot([-26, 0], [93, 93], color=G, lw=.6, ls='-.'); b.plot([-26, 0], [111, 111], color=G, lw=.6); b.text(-25.5, 102, '18', ha='right', va='center', fontsize=10)
    for x, y, s, xy in ((-22, 131, 'pared de 19.05', (-10, 121)), (2, 119, 'alojamiento', (6, 108)), (25, 119, 'tapa', (20, 108)), (39, 78, f'M{d}', (29, 90))): b.annotate(s, xy, (x, y), fontsize=10.5, color=G, arrowprops=dict(arrowstyle='-', color=G, lw=.7))
    b.text(4, 36, f'Fatiga de los bulones: {uso}', ha='center', fontsize=12.5, weight='bold', color=c); b.set_xlim(-42, 52); b.set_ylim(32, 135); b.set_aspect('equal'); b.axis('off')
fg.suptitle('Bulones de los alojamientos de rodamientos (medidas en mm; arriba, de frente; abajo, corte por un bulón, igual en los dos)', fontsize=12, color=V)
fg.tight_layout(); fg.savefig('/mnt/project-files/scrapper/carro/testera-nueva/propuesta-8m12/bulones-alojamiento-hoy-propuesta.png', dpi=170); fg.savefig('/tmp/f.png', dpi=75)
