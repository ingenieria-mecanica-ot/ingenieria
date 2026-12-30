"""Esquemas HOY / PROPUESTA de los dos agarres del redler (vista desde adentro del carro y corte por el eje del perno). Contornos del STEP V9. Uso: python3 esquema_agarres_redler.py <carpeta>"""
import sys, json, pathlib, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
A = pathlib.Path(__file__).resolve().parent; C = json.load(open(A / 'datos-cad19/contornos_agarres_v9.json')); OUT = pathlib.Path(sys.argv[1])
T = np.array([.5, .8660254]); U = np.array([.8660254, -.5])                    # ejes de la placa en (y, z): transversal y largo, desde el perno
G, NV, RJ, AZ, CL = '#c9cdc9', '#7fb58a', '#e58b7b', '#8fb3d9', '#ece9df'
def cont(k, pin, x0=None):
    r = []
    for o in C:
        if k in o['n']:
            w = max(o['w'], key=lambda w: np.ptp(np.array(w)[:, 0])); q = np.array(w) - pin; r.append((np.c_[q @ T, q @ U], o['x'], [np.array(v) - pin for v in o['w'] if v is not w]))
    return r
def cerca(L, r=420): return [o for o in L if np.linalg.norm(o[0].mean(0)) < r]
def pol(ax, q, c, z=2, al=1, ls='-'): ax.add_patch(Polygon(q, fc=c, ec='#222', lw=1, zorder=z, alpha=al, ls=ls))
def rec(ax, x0, x1, y0, y1, c, z=2, h=None): ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=c, ec='#222', lw=1, zorder=z, hatch=h))
def nota(ax, s, p, t, c='#222'): ax.annotate(s, p, t, fontsize=9.5, color=c, ha='center', va='center', zorder=20, arrowprops=dict(arrowstyle='-|>', lw=.9, color=c), bbox=dict(fc='white', ec='none', pad=1))
def fin(ax, t, xl, yl):
    ax.set_aspect('equal'); ax.set_xlim(*xl); ax.set_ylim(*yl); ax.axis('off'); ax.set_title(t, fontsize=12, weight='bold')
BUL = np.array([(68.8, 151.8), (168.8, 151.8), (68.8, 251.8), (168.8, 251.8)])
def recorta(q, eje, lim, r=20):                                                 # corta el contorno en q[eje] <= lim y redondea las esquinas nuevas
    from shapely.geometry import Polygon as S, box
    b = [-999, -999, 999, 999]; b[2 + eje] = lim; return np.array(S(q).intersection(box(*b)).buffer(-r).buffer(r).exterior.coords)
def bulones(ax, H):
    for h in H: ax.add_patch(Circle(h, 16, fc='#9aa19b', ec='#222', zorder=6)); ax.add_patch(Circle(h, 10, fc='#7d857f', ec='#222', lw=.6, zorder=7))
def soldadura(ax, x0, x1, r=20):                                                 # perno en una placa: x0 cara del lado de la carga (chaflán de 12 a 45°, relleno al ras), x1 cara libre (filete de 10)
    for s in (1, -1):
        ax.add_patch(Polygon([(x0, s * (r + 12)), (x0 + 12, s * r), (x0, s * r)], fc='#d98b3a', ec='#222', lw=.8, zorder=11)); ax.add_patch(Polygon([(x1, s * r), (x1 + 10, s * r), (x1, s * (r + 10))], fc='#333', ec='#222', lw=.8, zorder=11))
def seeger(ax, x, r=20):                                                          # x: cara contra la pieza; la ranura va hacia la punta
    for s in (1, -1): rec(ax, x - 1.75, x, min(s * (r - 1.25), s * (r + 5)), max(s * (r - 1.25), s * (r + 5)), '#222', 12)

# ---------------- inferior ----------------
P = np.array([800., 750.]); en1, en2 = cerca(cont('EN1_', P))[0], cerca(cont('EN2_', P))[0]; an = cerca(cont('Anclaje', P))[0]; top = cerca(cont('EN5_', P)) + cerca(cont('EN6_', P))
H = np.array([(q - P) @ np.c_[T, U] for q in np.array([(965.9, 734.5), (1015.9, 821.1), (1052.5, 684.5), (1102.5, 771.1)])])
f, ax = plt.subplots(2, 2, figsize=(15, 15), height_ratios=[1.25, 1])
for i, tit in enumerate(('HOY', 'PROPUESTA')):
    a = ax[0, i]; pol(a, en2[0] if not i else recorta(en2[0], 0, 210), G, 2); bulones(a, H); pol(a, en1[0], '#dfe3df', 8, .93)
    if not i:
        for t in top: pol(a, t[0], RJ, 5)
        a.add_patch(Circle((0, 0), 30, fc=RJ, ec='#222', zorder=9)); nota(a, 'topes soldados contra\nel borde de la placa del redler', top[0][0].mean(0), (330, 330)); nota(a, '', top[-1][0].mean(0), (290, 318)); nota(a, 'disco soldado en la\npunta del perno', (-20, 15), (-170, 90))
    else:
        a.add_patch(Circle((0, 0), 24, fc='#222', ec='#222', zorder=9)); nota(a, 'Seeger de 40', (-20, 12), (-170, 90)); nota(a, 'sin topes', (15, 205), (-110, 270)); nota(a, 'sin la oreja\ndel tope', (210, 255), (330, 290))
    a.add_patch(Circle((0, 0), 20 if i == 0 else 18.75, fc=AZ, ec='#222', zorder=10)); nota(a, 'EN2, placa abulonada\nal redler', (185, 215), (345, 170)); nota(a, 'EN1, placa que atraviesa\nel larguero del carro', (40, -110), (230, -130))
    fin(a, tit + ': vista desde adentro del carro', (-260, 440), (-330, 400))
    a = ax[1, i]
    rec(a, 607.7, 620.4, -52, -20.5, '#dfe3df'); rec(a, 607.7, 620.4, 20.5, 95, '#dfe3df'); rec(a, 625.4, 641.3, -47, 130, G)
    for s in (1, -1): rec(a, 622.2, 625.4, *sorted((s * 20.25, s * 30)), '#e8c86a', 4)
    tip = 589.3 if i == 0 else 593.3
    soldadura(a, 625.4, 641.3)
    rec(a, tip, 653.3, -20, 20, AZ, 10)
    if not i:
        for s in (1, -1): rec(a, 595.4, 601.7, *sorted((s * 20.25, s * 30)), RJ, 11)
        nota(a, 'disco soldado:\nno se desarma', (598, 26), (572, 66)); nota(a, '64', (621, 0), (621, 0))
    else: seeger(a, 601.7); nota(a, 'Seeger\nen ranura', (600.8, 25), (572, 62)); nota(a, '60', (623, 0), (623, 0))
    nota(a, '6 mm de luz', (604.7, -24), (577, -44)); nota(a, 'arandela: recibe el\nempuje de costado', (623.8, -29), (598, -76)); nota(a, 'filete de 10\npor afuera', (645, -24), (676, -46)); nota(a, 'chaflán de 12 × 45°\nrelleno y al ras', (629, 26), (672, 52)); nota(a, 'EN2 15.88', (641, 90), (670, 100)); nota(a, 'EN1 12.7', (608, 85), (580, 100))
    fin(a, 'Corte por el eje del perno', (550, 705), (-90, 135))
f.suptitle('Agarre inferior (pivote del redler)', fontsize=15, weight='bold'); f.tight_layout(); f.savefig(OUT / 'agarre-inferior-hoy-propuesta.png', dpi=110); plt.close(f)

# ---------------- superior ----------------
P = np.array([1873., 214.9]); en7 = cerca(cont('EN7_', P))[0]; ra = cerca(cont('EN18_', P))[0]; se = cerca(cont('EN19_', P))[0]; top = cerca(cont('EN6_', P)); an = cerca(cont('Anclaje', P))[0]
H = np.array([(q - P) @ np.c_[T, U] for q in np.array([(1912.6, 464.4), (1962.2, 551.2), (1999.4, 414.8), (2049., 501.6)])])
f, ax = plt.subplots(2, 2, figsize=(15, 16), height_ratios=[1.25, 1])
for i, tit in enumerate(('HOY', 'PROPUESTA')):
    a = ax[0, i]; pol(a, (en7[0] if not i else recorta(en7[0], 0, H[:, 0].max() + 40))[:, ::-1], G, 2); sw = lambda q: np.asarray(q)[..., ::-1]
    bulones(a, sw(H))
    if not i:
        for t in top: pol(a, sw(t[0]), RJ, 5)
        pol(a, sw(se[0]), '#d9a59a', 7); pol(a, sw(ra[0]), RJ, 8, .85); nota(a, 'topes', sw(top[0][0].mean(0)), (-150, 300)); nota(a, '', sw(top[1][0].mean(0)), (-140, 288)); nota(a, 'rama interior, termina en punta', sw(ra[0][0]) * .92, (195, 40)); nota(a, 'separador', sw(se[0]).mean(0), (190, 110))
    else: nota(a, 'sin rama interior,\nsin separador y sin topes', (15, 105), (-165, 130))
    a.add_patch(Circle((0, 0), 20, fc=AZ, ec='#222', zorder=10)); nota(a, 'EN7, placa abulonada\nal redler', sw(en7[0].mean(0)) + [45, 35], (215, 230))
    fin(a, tit + ': vista desde adentro del carro', (-260, 300), (-80, 420))
    a = ax[1, i]; te = 22.23 if not i else 15.88
    rec(a, 625.4, 625.4 + te, -47, 165, G); rec(a, 609.5, 625.4, 130, 165, CL, 2)
    a.add_patch(Rectangle((595.5, -36), 28, 72, fc='#5f8fc0', ec='#222', zorder=5)); a.add_patch(Rectangle((601, -100), 17, 64, fc='#5f8fc0', ec='#222', zorder=4))
    nota(a, 'placa del redler', (612, 150), (575, 158)); nota(a, 'ojo del cilindro', (603, -30), (570, -62))
    if not i:
        rec(a, 577.8, 593.7, -47, 110, RJ); rec(a, 593.7, 609.5, 70, 110, '#d9a59a'); rec(a, 609.5, 625.4, 70, 110, '#d9a59a'); rec(a, 570.7, 654.7, -20, 20, AZ, 10); seeger(a, 577.1); a.add_patch(Rectangle((648.3, 18.75), 1.75, 6.25, fc='#222', zorder=12)); a.add_patch(Rectangle((648.3, -25), 1.75, 6.25, fc='#222', zorder=12))
        nota(a, 'separador:\ndos chapas\napiladas', (601, 105), (560, 118)); nota(a, 'rama\ninterior', (580, 50), (552, 55)); nota(a, 'EN7\n22.23 F-24', (647, 80), (678, 90)); nota(a, '84', (613, 0), (613, 0)); nota(a, 'dos Seeger', (649, -24), (678, -45))
    else:
        soldadura(a, 625.4, 641.3)
        rec(a, 585.3, 653.3, -20, 20, AZ, 10); seeger(a, 593.6); nota(a, 'Seeger', (592.8, 25), (565, 55)); nota(a, 'EN7\n15.88 F-36', (641, 80), (674, 90)); nota(a, 'filete de 10\npor afuera', (645, -24), (676, -50)); nota(a, 'chaflán de 12 × 45°\nrelleno y al ras', (629, 26), (674, 50)); nota(a, '68', (619, 0), (619, 0))
    fin(a, 'Corte por el eje del perno', (535, 700), (-105, 170))
f.suptitle('Agarre superior (cilindro con redler)', fontsize=15, weight='bold'); f.tight_layout(); f.savefig(OUT / 'agarre-superior-hoy-propuesta.png', dpi=110)

# ---------------- superior: tres formas de sujetar el perno ----------------
plt.close(f); f, ax = plt.subplots(1, 3, figsize=(19, 8.5))
def ojo(a, d=0): a.add_patch(Rectangle((595.5 - d, -36), 28, 72, fc='#5f8fc0', ec='#222', zorder=5)); a.add_patch(Rectangle((601 - d, -100), 17, 64, fc='#5f8fc0', ec='#222', zorder=4))
for a in ax: rec(a, 609.5, 625.4, 130, 165, CL); ojo(a, 4.1 if a is ax[2] else 0); nota(a, 'placa del redler', (612, 150), (570, 158))
a = ax[0]; rec(a, 625.4, 641.3, -47, 165, G); soldadura(a, 625.4, 641.3); rec(a, 585.3, 653.3, -20, 20, AZ, 10); seeger(a, 593.6)
nota(a, 'chaflán relleno', (629, 26), (668, 50)); nota(a, 'filete', (645, -24), (668, -45)); nota(a, 'un Seeger', (592.8, 25), (562, 50)); fin(a, 'A. Perno soldado (recomendada)', (535, 700), (-105, 170))
a = ax[1]; rec(a, 625.4, 647.6, -47, 165, G); rec(a, 577.8, 593.7, -47, 125, G); rec(a, 593.7, 625.4, 70, 110, '#dfe3df'); rec(a, 570.7, 654.7, -20, 20, AZ, 10); seeger(a, 577.1)
for y in (18.75, -25): rec(a, 648.3, 650.05, y, y + 6.25, '#222', 12)
for x, d in ((625.4, -6), (593.7, 6)):
    for y, e in ((110, 6), (70, -6)): a.add_patch(Polygon([(x, y), (x + d, y), (x, y + e)], fc='#333', zorder=11))
nota(a, 'separador de una pieza,\nsoldado a las dos placas', (603, 90), (552, 48)); nota(a, 'perno suelto,\ndos Seeger', (650, -22), (676, -48)); fin(a, 'B. Horquilla con perno suelto', (535, 700), (-105, 170))
a = ax[2]; rec(a, 625.4, 641.3, -47, 165, G); rec(a, 581.2, 625.4, -20, 20, AZ, 10); rec(a, 619.4, 625.4, -30, 30, AZ, 11); rec(a, 625.4, 676, -18, 18, AZ, 10); rec(a, 645.3, 671, -28, 28, '#9aa19b', 11); rec(a, 641.3, 645.3, -33, 33, '#e8c86a', 11); seeger(a, 589.5)
nota(a, 'resalte torneado', (622, 28), (585, 62)); nota(a, 'tuerca M36,\nmuy apretada', (660, 27), (680, 62)); fin(a, 'C. Perno con resalte y tuerca', (535, 700), (-105, 170))
f.suptitle('Agarre superior: tres formas de sujetar el perno', fontsize=15, weight='bold'); f.tight_layout(); f.savefig(OUT / 'agarre-superior-formas-de-sujetar-el-perno.png', dpi=100)
