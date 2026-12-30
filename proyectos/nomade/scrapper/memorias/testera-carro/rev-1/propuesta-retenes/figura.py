"""HOY y PROPUESTA del apoyo de los retenes, lado del motor. Cotas de testera.py; z = 0 en la cara de afuera de la pared; r = radio."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
V, G, N, A, R = '#0a6836', '#c9ced3', '#8d949b', '#bcd2ea', '#d85a30'
fig, axs = plt.subplots(1, 2, figsize=(15, 6.6), sharey=True)
def pol(ax, p, c, h=None, z=2): ax.add_patch(Polygon(p, closed=True, fc=c, ec='#222', lw=1.1, hatch=h, zorder=z))
def ret(ax, a):                                      # 90 x 110 x 10 HMSA10: cara cerrada a la izquierda si s = 1 (lado de la rueda)
    s, z0 = a; f = lambda z: z0 + s * z              # z: desde la cara cerrada hacia el rodamiento
    pol(ax, [(f(0), 55), (f(10), 55), (f(10), 52.6), (f(2.4), 52.6), (f(2.4), 48.6), (f(8.2), 48.6), (f(8.6), 46.6), (f(6.2), 45), (f(3.6), 47), (f(1.6), 47), (f(.2), 45.2), (f(0), 46.5)], '#4a9a63', z=5)
    ax.plot([f(6.6)], [49.6], 'o', ms=6, mfc='w', mec='#222', zorder=6)
for ax, new in zip(axs, (0, 1)):
    ax.set_title('PROPUESTA: resalte del lado de afuera' if new else 'HOY: solo el apriete de la goma', fontsize=15, color=V if new else '#333', weight='bold', pad=12)
    pol(ax, [(-46, 65), (-46, 42.5), (-60, 42.5), (-60, 65)], '#e3d9c4'); ax.text(-53, 56, 'Rueda', ha='center', rotation=90, fontsize=11)
    pol(ax, [(-60, 42.5), (-46, 42.5), (-46, 50), (-42, 50), (-42, 45), (-27.6, 45), (-27.6, 40), (5.4, 40), (5.4, 34), (-60, 34)], N); ax.text(-30, 37, 'Eje', ha='center', color='w', fontsize=12)
    pol(ax, [(5.4, 34), (5.4, 45), (34, 45), (34, 34)], '#b5bbc1'); ax.text(20, 38.5, 'Casquillo Ø90', ha='center', fontsize=11)
    pol(ax, [(-27.6, 40), (5.4, 40), (5.4, 47), (-27.6, 47)], A); pol(ax, [(-27.6, 70), (5.4, 70), (5.4, 63.5), (-27.6, 63.5)], A)
    for c in (-19, -3): ax.add_patch(plt.matplotlib.patches.FancyBboxPatch((c - 5.5, 49), 11, 12.5, boxstyle='round,pad=0,rounding_size=2', fc='#e4eef8', ec='#222', zorder=3))
    ax.text(-11, 66, 'Rodamiento 22216', ha='center', fontsize=10, zorder=9)
    e = -42.9 if new else -39.6
    al = [(12, 82), (12, 70), (-27.6, 70), (-27.6, 64), (-29.6, 64), (-29.6, 55)] + ([(-39.9, 55), (-39.9, 51), (e, 51)] if new else [(e, 55)]) + [(e, 80), (0, 80), (0, 82)]
    pol(ax, al, G); ax.text(-13, 75, 'Alojamiento', ha='center', fontsize=11)
    pol(ax, [(12.2, 82), (24.2, 82)] + ([(24.2, 48), (21.2, 48), (21.2, 55), (10.9, 55)] if new else [(24.2, 55), (14.2, 55), (14.2, 46), (12.2, 46)]) + ([(10.9, 64)] if new else [(12.2, 64)]) + [(5.4, 64), (5.4, 69.9), (12.2, 69.9)], '#f0c4b0'); ax.text(18.2, 74, 'Tapa', ha='center', rotation=90, fontsize=11)
    ret(ax, (1, -39.9 if new else -39.6)); ret(ax, (-1, 21.2 if new else 24.2))
    if new:
        for x0, r0, r1 in ((-42.9, 51, 55), (21.2, 48, 55)): ax.add_patch(plt.Rectangle((x0, r0), 3, r1 - r0, fc=R, ec='#222', zorder=6))
        ax.annotate('Resalte de 3\nØ interior 102', (-41.4, 54.5), (-55, 76), color=R, fontsize=12, weight='bold', ha='center', arrowprops=dict(arrowstyle='->', color=R, lw=1.8), zorder=10); ax.annotate('Resalte de 3\nØ interior 96', (23.6, 52), (36, 60), color=R, fontsize=12, weight='bold', ha='center', arrowprops=dict(arrowstyle='->', color=R, lw=1.8), zorder=10)
    else:
        for (x, y), t, tx in (((-40, 51), 'Sin tope: puede\ncorrerse y tocar\nla rueda', (-53, 75)), ((24.6, 51), 'Sin tope:\npuede salirse', (35, 62))): ax.annotate(t, (x, y), tx, color='#b3261e', fontsize=12, weight='bold', ha='center', arrowprops=dict(arrowstyle='->', color='#b3261e', lw=1.8), zorder=10)
        ax.annotate('El resalte está\ndel lado equivocado', (13.2, 47.5), (-12, 27), color='#b3261e', fontsize=11, ha='center', arrowprops=dict(arrowstyle='->', color='#b3261e', lw=1.4), zorder=10)
    ax.set_xlim(-64, 45); ax.set_ylim(25, 84); ax.set_aspect('equal'); ax.axis('off')
fig.text(.5, .05, 'Corte por arriba del eje, lado del motor, en escala. En verde, el retén SKF 90×110×10 HMSA10: el labio con resorte mira al rodamiento; el labio contra el polvo, hacia afuera.', ha='center', fontsize=11.5)
fig.tight_layout(rect=(0, .07, 1, 1)); fig.savefig('/mnt/project-files/scrapper/carro/testera-nueva/retenes/retenes-hoy-propuesta.png', dpi=130)
