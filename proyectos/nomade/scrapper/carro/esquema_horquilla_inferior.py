"""Esquema HOY / PROPUESTA del agarre inferior del redler con horquilla abulonada y perno suelto. Contornos del STEP V9 y de memorias/carro/lib/horquilla.py. Uso: python3 esquema_horquilla_inferior.py <carpeta>"""
import sys, pathlib, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Rectangle, Circle
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely import affinity
A = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(A.parent / 'memorias/carro/lib')); import horquilla as Q
OUT = pathlib.Path(sys.argv[1]); T = np.array([.5, .8660254]); U = np.array([.8660254, -.5]); p = np.array([800., 750.])
glob = lambda q: p + np.array([t * T + u * U for t, u in q]); rnd = lambda g, r: g.buffer(-r).buffer(2 * r).buffer(-r)
G, VD, AZ, RJ = '#c9cdc9', '#a9d3b0', '#8fb3d9', '#e58b7b'
EN1 = Polygon([(873.67, 526.86), (879.07, 532.62), (880.98, 541.41), (849.47, 757.23), (842.65, 776.09), (828.96, 790.76), (817.08, 796.99), (736.44, 824.85), (480, 825), (470.57, 822.64), (463.37, 816.11), (460, 805), (460.03, 703.24), (462.17, 696.27), (467.2, 690.99), (813.46, 496.42), (826.46, 496.92)])
EN2 = Polygon(glob(Q.P)); B = [(-76, 210), (-16, 210), (-76, 330), (-16, 330)]; H = [(68.8, 151.8), (168.8, 151.8), (68.8, 251.8), (168.8, 251.8)]
T50 = Polygon([(1342, -305), (760, 609), (802, 636), (1384, -278)])                                      # diagonal 50×50 (STEP V9, corte en x 600)
sup = rnd(Polygon(glob([(14, 180), (-106, 180), (-106, 360), (14, 360)])), 15)                        # suplemento: rectángulo de 120 × 180 con radios de 15, arriba de la placa del larguero (sin muesca)
ram = unary_union([sup, Point(*p).buffer(40)]).convex_hull                                            # rama interior: bordes rectos tangentes al extremo redondo
gira = lambda g, a: affinity.rotate(g, a, origin=tuple(p))
bar = unary_union([gira(sup, g) for g in np.arange(-5, .1, .5)]).buffer(6).convex_hull                # barrido del suplemento, cilindro de 539 a 639, con 6 mm de luz
def corte(al):                                                                                       # muesca de dos bordes rectos a escuadra que contiene el barrido, girada al grados
    u = np.cos(np.radians(al)) * U + np.sin(np.radians(al)) * T; t = np.cos(np.radians(al)) * T - np.sin(np.radians(al)) * U; q = np.array(bar.exterior.coords) - p; o = p + (q @ u).min() * u + (q @ t).min() * t
    return Polygon([o, o + 900 * t, o + 900 * t + 900 * u, o + 900 * u])
LT = [__import__('shapely.geometry').geometry.LineString(T50.exterior.coords[k:k + 2]) for k in (0, 2)]                  # bordes largos de la diagonal: filetes sobre la placa del larguero
AL = min(np.arange(-30, 30.1, 1), key=lambda al: (-sum(l.intersection(EN1.difference(corte(al))).length for l in LT), EN1.intersection(corte(al)).area)); E1 = EN1   # sin muesca: el suplemento pasa por arriba de la placa del larguero
EN2N = rnd(unary_union([Polygon(glob([q for q in Q.P if not (q[0] > 225 and q[1] > 130)])), sup]).convex_hull, 15)
if __name__ == '__main__':
    print('luz suplemento-diagonal: abierto %.1f, cerrado %.1f; rama-diagonal cerrado %.1f' % (sup.distance(T50), gira(sup, -5).distance(T50), gira(ram, -5).distance(T50)))
    print('ángulo del corte', AL); print('luz placa del larguero-suplemento en el giro: %.1f; borde del agujero %.1f; área EN1 %.0f a %.0f; EN2 %.0f a %.0f mm2' % (min(gira(sup, g).distance(E1) for g in np.arange(-5, .1, .5)), E1.exterior.distance(Point(*p)) - 20.25, EN1.area, E1.area, EN2.area, EN2N.area))
    print('filete de la diagonal sobre EN1, por borde:', [(round(l.intersection(EN1).length), round(l.intersection(E1).length)) for l in (__import__('shapely.geometry').geometry.LineString(T50.exterior.coords[k:k + 2]) for k in range(4))])
def pol(a, g, c, z, al=1, ls='-'): a.add_patch(MP(np.array(g.exterior.coords)[:, ::-1], fc=c, ec='#222', lw=1, zorder=z, alpha=al, ls=ls))
def nota(a, s, q, t): a.annotate(s, q, t, fontsize=10, ha='center', va='center', zorder=30, arrowprops=dict(arrowstyle='-|>', lw=.9), bbox=dict(fc='white', ec='none', pad=1))
def bul(a, L, c='#9aa19b'):
    for q in glob(L): a.add_patch(Circle(q[::-1], 16, fc=c, ec='#222', zorder=12)); a.add_patch(Circle(q[::-1], 10, fc='#7d857f', ec='#222', lw=.6, zorder=13))
def rec(a, x0, x1, y0, y1, c, z=3): a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=c, ec='#222', lw=1, zorder=z))
def placa(a, x0, x1, lo, hi, c, z=3): rec(a, x0, x1, lo, -20.5, c, z); rec(a, x0, x1, 20.5, hi, c, z)
def seeger(a, x, d):
    for s in (1, -1): rec(a, min(x, x + d * 1.75), max(x, x + d * 1.75), min(s * 18.75, s * 26), max(s * 18.75, s * 26), '#222', 14)
f, ax = plt.subplots(2, 2, figsize=(16, 16), height_ratios=[1.15, 1])
for i, tit in enumerate(('HOY', 'PROPUESTA')):
    a = ax[0, i]; a.add_patch(MP([(801, 660), (801, 740), (420, 740), (420, 660)], fc='white', ec='#222', zorder=1)); a.add_patch(MP(np.array(T50.exterior.coords)[:, ::-1], fc='white', ec='#222', zorder=1))
    pol(a, EN2 if not i else EN2N, G, 2); pol(a, EN1 if not i else E1, '#dfe3df', 4, .93); bul(a, H)
    if i: pol(a, ram, VD, 6, .9); bul(a, B, '#8fbf9a'); a.add_patch(Circle((750, 800), 25, fill=False, ec='#222', lw=3, zorder=15)); nota(a, 'rama interior\n15.88', (700, 850), (560, 1000)); nota(a, '4 M20 nuevos', glob([B[2]])[0][::-1], (455, 1010)); nota(a, 'placa del larguero,\nsin cambios', (560, 830), (470, 800)); nota(a, 'placa del redler,\nensanchada con borde recto', (720, 1000), (470, 1120)); nota(a, 'Seeger', (750, 825), (810, 870))
    else: a.add_patch(Circle((750, 800), 30, fc=RJ, ec='#222', zorder=9)); nota(a, 'disco soldado', (750, 825), (800, 880)); nota(a, 'placa del larguero', (600, 800), (480, 800)); nota(a, 'placa del redler\n(lleva además topes y oreja)', (760, 960), (560, 1050))
    a.add_patch(Circle((750, 800), 20, fc=AZ, ec='#222', zorder=16)); nota(a, 'larguero', (500, 700), (500, 700)); nota(a, 'diagonal 50×50', (480, 880), (470, 905))
    a.set_aspect('equal'); a.set_xlim(410, 1010); a.set_ylim(640, 1160); a.axis('off'); a.set_title(tit + ': vista desde adentro del carro', fontsize=13, weight='bold')
    a = ax[1, i]; rec(a, 572.5, 652.5, -140, -60, 'white', 1); rec(a, 578.85, 646.15, -133.65, -66.35, 'white', 1); nota(a, 'larguero 80×80', (640, -100), (690, -112))
    placa(a, 607.7, 620.4, -152, 48 if not i else 70, '#dfe3df'); placa(a, 625.4, 641.3, -47, 215 if not i else 360, G); rec(a, 609.5, 625.4, 215, 250, '#ece9df', 2) if not i else None; rec(a, 625.4, 641.3, 215, 250, G) if not i else None; rec(a, 622.2, 625.4, 20.25, 30, '#e8c86a', 5); rec(a, 622.2, 625.4, -30, -20.25, '#e8c86a', 5)
    nota(a, 'placa del redler', (633, 235), (690, 240)); nota(a, 'placa del larguero', (614, -50), (560, -40) if i else (560, 60))
    if not i:
        rec(a, 589.3, 653.3, -20, 20, AZ, 10); rec(a, 595.4, 601.7, 20.25, 30, RJ, 11); rec(a, 595.4, 601.7, -30, -20.25, RJ, 11)
        for s in (1, -1): a.add_patch(MP([(625.4, s * 32), (637.4, s * 20), (625.4, s * 20)], fc='#d98b3a', ec='#222', zorder=11)); a.add_patch(MP([(641.3, s * 20), (651.3, s * 20), (641.3, s * 30)], fc='#333', zorder=11))
        nota(a, 'disco soldado', (598, 27), (560, 110)); nota(a, 'perno soldado,\nen voladizo', (647, 0), (695, 20))
    else:
        placa(a, 587.3, 603.2, -40, 360, VD); rec(a, 603.2, 625.4, 180, 360, '#cfe3d2'); rec(a, 603.2, 607.7, 20.25, 30, '#e8c86a', 5); rec(a, 603.2, 607.7, -30, -20.25, '#e8c86a', 5); rec(a, 579, 650, -20, 20, AZ, 10); seeger(a, 587.3, -1); seeger(a, 641.3, 1)
        for y in (210, 330): rec(a, 587.3, 641.3, y - 10, y + 10, '#b9c0ba', 8); rec(a, 571.3, 587.3, y - 16, y + 16, '#9aa19b', 9); rec(a, 641.3, 654.3, y - 16, y + 16, '#9aa19b', 9)
        nota(a, 'suplemento\n22.23', (614, 270), (614, 270)); nota(a, 'rama\ninterior', (595, 70), (545, 80)); nota(a, 'perno suelto Ø40\ncon dos Seeger', (647, -22), (700, -45)); nota(a, 'M20,\nsin soldadura', (655, 210), (700, 190)); nota(a, 'arandelas', (605.4, 26), (560, 30))
    a.set_aspect('equal'); a.set_xlim(500, 750); a.set_ylim(-160, 390); a.axis('off'); a.set_title('Corte por el eje del perno', fontsize=13, weight='bold')
f.suptitle('Agarre inferior (pivote del redler): horquilla abulonada con perno suelto', fontsize=16, weight='bold'); f.tight_layout(rect=(0, 0, 1, .97)); f.savefig(OUT / 'inferior-horquilla-abulonada.png', dpi=95)
