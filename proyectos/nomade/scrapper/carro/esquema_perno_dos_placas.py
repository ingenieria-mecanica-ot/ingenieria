"""Esquemas de los agarres del redler con perno suelto apoyado en dos placas (HOY / PROPUESTA). Uso: python3 esquema_perno_dos_placas.py <carpeta>"""
import pathlib, re, math
exec(re.split(r'# -+ inferior', (pathlib.Path(__file__).resolve().parent / 'esquema_agarres_redler.py').read_text(encoding='utf-8'))[0])
VD = '#a9d3b0'
def sgr(ax, x, d):                                                               # d = +1: anillo hacia +x desde la cara x
    for s in (1, -1): rec(ax, min(x, x + d * 1.75), max(x, x + d * 1.75), min(s * 18.75, s * 26), max(s * 18.75, s * 26), '#222', 12)
def placa(ax, x0, x1, a, b, c, z=3):                                             # placa con agujero del perno
    rec(ax, x0, x1, a, -20.5, c, z); rec(ax, x0, x1, 20.5, b, c, z)
def m20(ax, x0, x1, y):
    rec(ax, x0, x1, y - 10, y + 10, '#b9c0ba', 8); rec(ax, x0 - 16, x0, y - 16, y + 16, '#9aa19b', 9); rec(ax, x1, x1 + 13, y - 16, y + 16, '#9aa19b', 9)
f, ax = plt.subplots(1, 3, figsize=(21, 9), width_ratios=[1, 1, 1.05])
for i in (0, 1):
    a = ax[i]
    a.add_patch(Rectangle((572.5, -140), 80, 80, fc='white', ec='#222', zorder=1)); a.add_patch(Rectangle((578.85, -133.65), 67.3, 67.3, fc='white', ec='#222', zorder=1)); nota(a, 'larguero 80×80', (640, -100), (690, -112))
    placa(a, 607.7, 620.4, -152, 48, '#dfe3df'); placa(a, 625.4, 641.3, -47, 100, G); [rec(a, 622.2, 625.4, *sorted((s * 20.25, s * 30)), '#e8c86a', 4) for s in (1, -1)]
    nota(a, 'EN2 (redler)', (633, 80), (680, 88)); nota(a, 'EN1', (614, 42), (596, 68)); nota(a, 'arandela', (623.8, -28), (668, -52))
    if not i:
        rec(a, 563, 572.5, -130, -70, '#dfe3df'); rec(a, 589.3, 653.3, -20, 20, AZ, 10); soldadura(a, 625.4, 641.3); [rec(a, 595.4, 601.7, *sorted((s * 20.25, s * 30)), RJ, 11) for s in (1, -1)]
        nota(a, 'disco soldado', (598, 27), (566, 48)); nota(a, 'perno soldado\nen voladizo', (647, 0), (687, 8)); rec(a, 505, 563, -125, -75, 'white', 2); nota(a, 'EN17, cierra\nel travesaño', (568, -128), (540, -148))
        fin(a, 'HOY', (505, 725), (-160, 110))
    else:
        placa(a, 559.8, 572.5, -130, 40, VD); rec(a, 551, 650, -20, 20, AZ, 10); sgr(a, 559.8, -1); sgr(a, 641.3, 1)
        nota(a, 'EN17 agrandada:\nsegundo apoyo', (566, -45), (530, -62)); nota(a, 'Seeger', (558.9, 24), (535, 48)); nota(a, 'Seeger', (642.2, 24), (683, 44)); nota(a, 'perno suelto Ø40,\nacero 1045', (585, 0), (596, 0)); rec(a, 505, 559.8, -125, -75, 'white', 2); nota(a, 'travesaño 50×50', (532, -100), (532, -100))
        fin(a, 'PROPUESTA', (505, 725), (-160, 110))
a = ax[2]; P0 = np.array([800., 750.]); g = lambda k: next(o for o in C if k in o['n'] and np.ptp(np.array(max(o['w'], key=lambda w: np.ptp(np.array(w)[:, 0])))[:, 0]) > 100 and abs(np.array(o['w'][0])[:, 1].mean() - 750) < 260)
w = lambda k: np.array(max(g(k)['w'], key=lambda w: np.ptp(np.array(w)[:, 0])))[:, ::-1]
q2 = np.array([800, 750]) + np.array([(t * T + u * U) for t, u in recorta(np.c_[(w('EN2_')[:, ::-1] - P0) @ T, (w('EN2_')[:, ::-1] - P0) @ U], 0, 210)]); pol(a, q2[:, ::-1], G, 2); pol(a, w('EN1_'), '#dfe3df', 4, .9)
a.add_patch(Rectangle((380, 660), 410, 80, fc='white', ec='#222', zorder=5, alpha=.95))
t = np.linspace(0, math.pi, 30) if 'math' in globals() else np.linspace(0, np.pi, 30); e = np.r_[[(790, 670), (790, 800)], np.c_[750 + 40 * np.cos(t), 800 + 40 * np.sin(t)], [(700, 760), (642.5, 730), (642.5, 670)]]
pol(a, e, VD, 7); a.add_patch(Rectangle((655, 675), 50, 50, fill=False, ec='#222', ls='--', zorder=8)); a.add_patch(Circle((750, 800), 20, fc=AZ, ec='#222', zorder=9)); a.add_patch(Circle((750, 800), 25, fill=False, ec='#222', lw=3, zorder=9))
bulones(a, [(734.5, 965.9), (821.1, 1015.9), (684.5, 1052.5), (771.1, 1102.5)])
nota(a, 'EN17 agrandada', (715, 745), (850, 700)); nota(a, 'travesaño 50×50', (668, 690), (560, 625)); nota(a, 'larguero', (430, 700), (430, 700)); nota(a, 'EN1', (560, 830), (500, 800)); nota(a, 'EN2, sin topes\nni oreja', (650, 1010), (520, 1060))
fin(a, 'PROPUESTA: vista desde adentro del carro', (370, 930), (600, 1190))
f.suptitle('Agarre inferior: perno suelto apoyado en dos placas del carro', fontsize=16, weight='bold'); f.tight_layout(rect=(0, 0, 1, .97)); f.savefig(OUT / 'inferior-perno-en-dos-placas.png', dpi=95); plt.close(f)

f, ax = plt.subplots(1, 3, figsize=(21, 9), width_ratios=[1, 1, 1.05])
P0 = np.array([1873., 214.9]); en7 = cerca(cont('EN7_', P0))[0]; H = np.array([(q - P0) @ np.c_[T, U] for q in np.array([(1912.6, 464.4), (1962.2, 551.2), (1999.4, 414.8), (2049., 501.6)])]); an = 186
for i in (0, 1):
    a = ax[i]; te = 22.23 if not i else 15.88
    placa(a, 625.4, 625.4 + te, -47 if not i else -40, 215, G); rec(a, 609.5, 625.4, an, 215, CL, 2); a.add_patch(Rectangle((595.5, -36), 28, 72, fc='#5f8fc0', ec='#222', zorder=5)); a.add_patch(Rectangle((601, -90), 17, 54, fc='#5f8fc0', ec='#222', zorder=4))
    nota(a, 'placa del redler', (612, 202), (570, 206)); nota(a, 'ojo del cilindro', (602, -30), (560, -58)); nota(a, 'EN7', (625 + te / 2, 170), (675, 180))
    if not i:
        placa(a, 577.8, 593.7, -47, 110, RJ); rec(a, 593.7, 609.5, 70, 110, '#d9a59a'); rec(a, 609.5, 625.4, 70, 110, '#d9a59a'); rec(a, 570.7, 654.7, -20, 20, AZ, 10); sgr(a, 577.1, -1); sgr(a, 647.6, 1)
        nota(a, 'separador de\ndos chapas,\nsoldado', (610, 90), (560, 140)); nota(a, 'rama\nen punta', (585, 50), (548, 62)); fin(a, 'HOY', (520, 710), (-95, 220))
    else:
        placa(a, 577.8, 593.7, -40, 174, VD); rec(a, 593.7, 625.4, 54, 174, '#cfe3d2', 3); rec(a, 569, 650, -20, 20, AZ, 10); sgr(a, 577.8, -1); sgr(a, 641.3, 1); m20(a, 577.8, 641.3, 84); m20(a, 577.8, 641.3, 144)
        nota(a, 'suplemento\nde una pieza', (608, 112), (608, 112)); nota(a, 'rama interior\nredondeada', (585, 40), (545, 42)); nota(a, '2 M20,\nsin soldadura', (562, 80), (537, 104)); nota(a, 'Seeger', (642, 24), (676, 38)); fin(a, 'PROPUESTA', (520, 710), (-95, 220))
a = ax[2]; q = recorta(en7[0], 0, H[:, 0].max() + 40); pol(a, q[:, ::-1], G, 2); bulones(a, H[:, ::-1])
t = np.linspace(np.pi, 2 * np.pi, 30); r = np.r_[np.c_[40 * np.cos(t), 40 * np.sin(t)], [(40, 159), (35.6, 169.6), (25, 174), (-25, 174), (-35.6, 169.6), (-40, 159)]]; pol(a, r, VD, 5); a.add_patch(Circle((0, 0), 20, fc=AZ, ec='#222', zorder=9)); a.add_patch(Circle((0, 0), 25, fill=False, ec='#222', lw=3, zorder=9)); bulones(a, [(0, 84), (0, 144)])
nota(a, 'rama interior', (-30, 110), (-150, 110)); nota(a, '2 M20 nuevos', (0, 80), (120, 60)); nota(a, 'EN7 y sus 4 M20\nal redler', H.mean(0)[::-1], (150, 330)); fin(a, 'PROPUESTA: vista desde adentro del carro', (-230, 230), (-60, 390))
f.suptitle('Agarre superior: horquilla abulonada con perno suelto', fontsize=16, weight='bold'); f.tight_layout(rect=(0, 0, 1, .97)); f.savefig(OUT / 'superior-horquilla-abulonada.png', dpi=95)
