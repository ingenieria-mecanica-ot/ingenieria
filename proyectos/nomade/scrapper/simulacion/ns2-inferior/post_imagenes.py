"""Imagenes del post proceso de NS-2 a partir de los desplazamientos de post_campos.py.
Tension: von Mises del tensor promediado por nodo dentro de cada pieza (nunca entre piezas distintas). Escala fija hasta 220 MPa; lo que la pasa se pinta de magenta.
Uso: xvfb-run -a python post_imagenes.py "<carpeta de mallas>/{}" (a, b y c, cada una con malla.npz) <carpeta con post_{t}.npz> <estados.json> <carpeta de salida> [imagenes]"""
import json, sys
from functools import lru_cache
from pathlib import Path
import numpy as np, pyvista as pv
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ns10-superior'))
from reducir import dN, D
MA, CA, EST, OUT = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])), Path(sys.argv[4]); OUT.mkdir(exist_ok=True)
W = lambda a: np.asarray(a)[..., [0, 2, 1]] * [-1, 1, 1]                                    # ejes de RISA (y vertical) a la vista, con z vertical
FY = 220.; VTK = [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]; ESQ = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1.]]); LADO = ((0, 1), (1, 2), (0, 2), (0, 3), (2, 3), (1, 3))
CAR = {'diagonal': 'Carro IZQUIERDA-CENTRO, nudo N18, LC 8, tensores (RISA V24, x\u03bd)', 'cruz': 'Carro CENTRADO, nudo N13, LC 11, tensores (RISA V24, x\u03bd)'}


@lru_cache(None)
def malla(t):
    z = np.load(f'{MA.format(t)}/malla.npz'); return z['x'], z['con'], z['pieza'], [str(n) for n in z['nombres']]


@lru_cache(None)
def campo(t, e):
    """{pieza: (x, conectividad local, desplazamiento, tensor promediado (n,3,3), von Mises)}"""
    x, con, pz, nom = malla(t); u = np.load(f'{CA}/post_{t}.npz')[e].astype(float); R = {}; lam, mu = D[0, 1], D[3, 3]
    for i, n in enumerate(nom):
        c = con[pz == i]; ids, c = np.unique(c, return_inverse=True); c = c.reshape(-1, 10); X, U = x[ids][c], u[ids][c]; S = np.zeros((len(c), 10, 3, 3))
        for k in range(4):
            B = dN(ESQ[k]); g = np.einsum('nab,kb->nka', np.linalg.inv(np.einsum('ka,nkb->nab', B, X)), B); H = np.einsum('nki,nkj->nij', g, U); E = (H + H.transpose(0, 2, 1)) / 2
            S[:, k] = 2 * mu * E + lam * np.trace(E, axis1=1, axis2=2)[:, None, None] * np.eye(3)
        for k, (a, b) in enumerate(LADO): S[:, 4 + k] = (S[:, a] + S[:, b]) / 2
        V = np.abs(np.linalg.det(X[:, 1:4] - X[:, :1])); T = np.zeros((len(ids), 3, 3)); w = np.zeros(len(ids)); np.add.at(T, c, S * V[:, None, None, None]); np.add.at(w, c, V[:, None]); T /= w[:, None, None]
        d = T - np.trace(T, axis1=1, axis2=2)[:, None, None] / 3 * np.eye(3); R[n] = (x[ids], c, u[ids], T, np.sqrt(1.5 * (d ** 2).sum((1, 2))))
    return R


def solido(P, amp=0):
    x, c, u, T, vm = P; g = pv.UnstructuredGrid(np.c_[np.full(len(c), 10), c[:, VTK]].ravel(), np.full(len(c), 24), W(x + amp * u)); g['vm'] = vm; g['u'] = np.linalg.norm(u, axis=1); return g


def dibujar(R, piezas, vista, esc='vm', amp=0, zoom=1.2, foco=None, tam=(1700, 1250), lim=(0, FY), malla_=False, corte=None, extra=None):
    p = pv.Plotter(off_screen=True, window_size=tam); p.set_background('white')
    for n in piezas:
        g = solido(R[n], amp)
        if corte: g = g.clip(normal=corte[0], origin=corte[1], crinkle=False)
        if g.n_cells == 0: continue
        s = g.extract_surface(nonlinear_subdivision=0 if corte else 1)
        p.add_mesh(s, scalars=esc, clim=lim, cmap='turbo', n_colors=11, above_color='magenta' if esc == 'vm' else None, show_scalar_bar=False, smooth_shading=False, ambient=.45, diffuse=.6)
        p.add_mesh(s.extract_feature_edges(45), color='black', line_width=1.6)
        if malla_: p.add_mesh(g.extract_surface(nonlinear_subdivision=0), style='wireframe', color='#222222', line_width=.6, opacity=.45)
    if extra: extra(p)
    p.enable_parallel_projection(); p.view_vector(vista[0], vista[1]); 
    if foco is not None: p.set_focus(W(foco))
    p.camera.zoom(zoom); im = p.screenshot(return_img=True); p.close(); a = np.argwhere((im < 250).any(2)); (i, j), (k, l) = a.min(0), a.max(0); return im[max(i - 15, 0):k + 15, max(j - 15, 0):l + 15]


def hoja(ims, tit, sub, sal, tits=None, barra=('Tensión de von Mises (MPa)', 0, FY, True), ancho=15):
    n = len(ims); f, ax = plt.subplots(1, n, figsize=(ancho, ancho * ims[0].shape[0] / ims[0].shape[1] / n + 2.1), dpi=130, squeeze=False)
    for a, im, t in zip(ax[0], ims, tits or [''] * n): a.imshow(im); a.axis('off'); a.set_title(t, fontsize=13)
    H = f.get_figheight(); f.subplots_adjust(left=.01, right=.99, top=1 - (1.05 if not tits else 1.35) / H, bottom=.95 / H, wspace=.02)
    f.text(.012, 1 - .38 / H, tit, fontsize=18, weight='bold'); f.text(.012, 1 - .54 / H, sub, fontsize=12.5, color='#444', va='top')
    if barra:
        cm = plt.get_cmap('turbo', 11); cm.set_over('magenta'); c = f.colorbar(plt.cm.ScalarMappable(plt.Normalize(barra[1], barra[2]), cm), cax=f.add_axes((.25, .52 / H, .5, .17 / H)), orientation='horizontal', extend='max' if barra[3] else 'neither')
        c.set_label(barra[0] + ('   |   magenta: pasa 220 MPa en cálculo elástico' if barra[3] else ''), fontsize=11.5); c.set_ticks(np.linspace(barra[1], barra[2], 12)); c.ax.set_xticklabels([f'{v:.0f}' if barra[2] > 20 else f'{v:.2f}' for v in np.linspace(barra[1], barra[2], 12)])
    f.savefig(OUT / sal); plt.close(f); print(sal)


ISO = ((1.0, -1.15, .75), (0, 0, 1)); T3 = 'c'
def todo(R): return list(R)
def i01():
    R = campo('c', 'diagonal'); m = max(np.linalg.norm(P[2], axis=1).max() for P in R.values()); amp = 60
    ori = lambda p: [p.add_mesh(solido(R[n]).extract_surface(nonlinear_subdivision=1).extract_feature_edges(45), color='#888888', line_width=1.5) for n in R if not n.startswith('w_')]
    hoja([dibujar(R, todo(R), ISO, 'u', amp, lim=(0, m), extra=ori)], '1. Deformada del nudo NS-2, ampliada 60 veces', CAR['diagonal'] + f'. Gris: forma sin carga. Máximo ' + f'{m:.2f}' + ' mm, respecto del extremo fijo del larguero.', '01-deformada.png', barra=('Desplazamiento total (mm)', 0, m, False))
def i02():
    hoja([dibujar(campo('c', e), todo(campo('c', e)), ISO) for e in ('diagonal', 'cruz')], '2. Tensión en el nudo completo', 'Una sola combinación en cada figura. Malla fina, 732 068 nodos.', '02-tension-nudo.png', ['A) ' + CAR['diagonal'][:-15], 'B) ' + CAR['cruz'][:-15]], ancho=20)

def lineas(gs):
    from lectura import cortes
    z = malla('c'); C = cortes(*z)
    def f(p):
        for (g, k), c in C.items():
            if g in gs:
                q = W(c[1][:, 1]); d = W(np.array([6., 0, 0]) if g[:2] == 'G8' else np.array([0, 6., 0]))
                p.add_mesh(pv.lines_from_points(q + d), color='white', line_width=6); p.add_mesh(pv.lines_from_points(q + 1.05 * d), color='black', line_width=2.5)
    return f
TB = '. Blanco y negro: cortes donde se lee (A en la punta de la barra, B a 1.5 catetos del cordón).'
def i03():
    R = campo('c', 'diagonal'); g = [n for n in R if n[:2] == 'G8' or 'G8' in n]
    hoja([dibujar(R, g, ((-1, 0, 0), (0, 0, 1)), extra=lineas(('G8P', 'G8M')), tam=(2000, 1000), zoom=1.3)], '3. Chapas de las diagonales, solas con sus cordones', CAR['diagonal'] + TB, '03-chapas-diagonales.png')
def i04():
    R = campo('c', 'cruz'); g = [n for n in R if n[:2] == 'G5' or 'G5' in n]
    hoja([dibujar(R, g, ((0, 0, 1), (1, 0, 0)), extra=lineas(('G5P', 'G5M')), tam=(2000, 1000), zoom=1.1)], '4. Chapas de la cruz horizontal, vistas desde arriba', CAR['cruz'] + TB, '04-chapas-cruz-horizontal.png')
def i05():
    v = ((0.25, -.55, 1), (0, 0, 1)); h = [dibujar(campo('c', e), ['RIEL'], v, zoom=1.0, tam=(1500, 1500)) for e in ('diagonal', 'cruz')]
    hoja(h, '5. Larguero 120×120 solo: pared superior donde apoyan las chapas de las diagonales', 'Las otras piezas están ocultas. La pared superior flexiona junto a la chapa que tira de ella.', '05-larguero.png', ['A) ' + CAR['diagonal'][:-15], 'B) ' + CAR['cruz'][:-15]], ancho=20)
def i06():
    R = campo('c', 'diagonal'); g = [n for n in R if n in ('RIEL', 'G8M') or n.startswith('w_G8M_riel')]; c = (W([0, 0, 1.]), W([0, 0, -195.]))
    im = [dibujar(R, g, (W([0, 0, 1.]), (0, 0, 1)), corte=(c[0], c[1]), zoom=1.2, tam=(1400, 1400)), dibujar(R, g, (W([0, 0, 1.]), (0, 0, 1)), corte=(c[0], c[1]), zoom=11, foco=[0, 62, -195.], tam=(1400, 1400))]
    hoja(im, '6. Corte del larguero a 88 mm de su extremo, por la chapa de la diagonal traccionada', CAR['diagonal'] + '. Se ve la luz de raíz: la fuerza pasa sólo por los cordones.', '06-corte-larguero.png', ['Sección completa', 'Acercamiento a los dos cordones de 6.35 mm'], ancho=18)
def i07():
    im = [dibujar(campo(t, 'diagonal'), ['RIEL'] + [n for n in campo(t, 'diagonal') if 'G8M_riel' in n], (W([.35, 1, -.5]), (0, 0, 1)), foco=[0, 60, -205.], zoom=5.5, malla_=True, tam=(1300, 1100)) for t in 'abc']
    m = [max(P[4].max() for n, P in campo(t, 'diagonal').items() if n == 'RIEL') for t in 'abc']
    hoja(im, '7. Punta de la chapa sobre el larguero, con las tres mallas', CAR['diagonal'] + '. La zona magenta es igual en las tres: es flexión real de la pared. Sólo cambia el máximo pegado al cordón.', '07-tres-mallas.png', [f'{n}: máximo {v:.0f} MPa' for n, v in zip(('Gruesa', 'Media', 'Fina'), m)], ancho=20)
def i08():
    from scipy.interpolate import griddata
    f, ax = plt.subplots(1, 2, figsize=(15, 6.4), dpi=130); d = np.linspace(0, 40, 81)
    for t, c, l in zip('abc', ('#9aa5b1', '#3b7dd8', '#0b2e59'), ('gruesa', 'media', 'fina')):
        x, _, _, T, _ = campo(t, 'diagonal')['RIEL']; yi = np.unique(x[(abs(x[:, 0]) < 30) & (x[:, 1] > 45), 1].round(2))[0]
        for y, est, n in ((60., '-', 'exterior'), (yi, '--', 'interior')):
            m = (abs(x[:, 1] - y) < .03) & (abs(x[:, 0]) < 52) & (x[:, 2] < -170) & (x[:, 2] > -220); s = griddata(x[m][:, [0, 2]], T[m, 0, 0], np.c_[9.525 + d, np.full(81, -195.)]); ax[0].plot(d, s, est, color=c, lw=2, label=f'cara {n}, malla {l}')
    ax[0].axhspan(-220, 220, color='#2f9e44', alpha=.08); ax[0].axhline(0, color='#888', lw=.8); ax[0].set(xlabel='Distancia al pie del cordón (mm)', ylabel='Tensión transversal a la chapa (MPa)', title='Pared superior del larguero, a 195 mm del centro del nudo (N18, LC 8)'); ax[0].text(39.5, 205, 'fluencia del tubo, 220 MPa', ha='right', va='top', color='#2f9e44'); ax[0].legend(frameon=False, fontsize=9.5)
    J = [json.load(open(Path(__file__).parent / f'resultados/cmp_{t}.json'))['sin M']['fea'] for t in 'abc']
    K = {'cordon_sup_G8.NM': 'Pared bajo la chapa, con el momento', 'G8.filete_viga': 'Cordón chapa diagonal–larguero', 'G8.filete_tubo': 'Cordón diagonal–chapa', 'G5.whitmore': 'Chapa cruz horizontal, corte A', 'G8.whitmore': 'Chapa diagonal, corte A', 'cordon_sup_G8': 'Pared del larguero bajo la chapa', 'G8.filete_tubo~grupo': 'Cordones diagonal–chapa, juntos', 'G5.filete_viga': 'Cordón chapa cruz horizontal–larguero'}
    for i, (k, n) in enumerate(K.items()): v = [j[k][0] for j in J]; ax[1].plot((1, 2, 3), v, 'o-', lw=2, color=plt.cm.tab10(i)); ax[1].text(3.06, v[2] + {'G8.filete_tubo': -.008, 'cordon_sup_G8': .002, 'G5.filete_viga': .01, 'G8.filete_tubo~grupo': -.01, 'G5.whitmore': .012, 'G8.filete_viga': .008}.get(k, 0), f'{n}: ' + f'{v[2]:.2f}', va='center', fontsize=10.5, color=plt.cm.tab10(i))
    ax[1].set(xlim=(.85, 5.1), ylim=(.2, .9), title='Usos que se verifican: no cambian con la malla', ylabel='Uso', yticks=(.2, .4, .6, .8), xticks=(1, 2, 3), xticklabels=('gruesa\n260 mil nodos', 'media\n400 mil', 'fina\n732 mil'))
    for a in ax: a.spines[['top', 'right']].set_visible(False)
    ax[1].yaxis.set_major_formatter(lambda v, p: f'{v:.1f}'); f.suptitle('8. Convergencia de malla y flexión de la pared', x=.012, ha='left', fontsize=18, weight='bold'); f.tight_layout(); f.savefig(OUT / '08-convergencia.png'); print('08')
def i09():
    L = [l.strip('| \n').split(' | ') for l in open(Path(__file__).parent / 'RESULTADOS.md', encoding='utf-8')]; i = next(k for k, l in enumerate(L) if l[0] == 'Verificación'); F = []
    for l in L[i + 2:]:
        if len(l) != 4: break
        v = [float(a.replace(',', '.')) if a[0] == '0' else None for a in l[1:]]
        if max(v[:2]) >= .25: F.append((l[0].replace('Metal base (chapa o pared, la menor) junto a los cordones, ', 'Metal base, '), *v))
    f, ax = plt.subplots(figsize=(15, .42 * len(F) + 2.2), dpi=130)
    for k, (n, m, g, s) in enumerate(F):
        y = -k; ax.plot((m, g), (y, y), color='#b8c0c8', lw=3, zorder=1); ax.plot(m, y, 'o', color='#0b2e59', ms=10, label='Memoria' if not k else None); ax.plot(g, y, 'D', color='#e8590c', ms=8, label='FEA' if not k else None)
        if s: ax.plot(s, y, 'o', mfc='none', color='#e8590c', ms=9, label='FEA, cada cordón por separado' if n == next(q[0] for q in F if q[3]) else None)
    ax.axvline(1, color='#c92a2a', lw=2); ax.text(.99, .6, 'límite', color='#c92a2a', ha='right'); ax.set(yticks=[-k for k in range(len(F))], yticklabels=[q[0] for q in F], xlim=(0, 1.05), xlabel='Uso', ylim=(-len(F) + .4, 1)); ax.xaxis.set_major_formatter(lambda v, p: f'{v:.1f}'); ax.grid(axis='x', alpha=.3); ax.spines[['top', 'right', 'left']].set_visible(False); ax.legend(frameon=False, loc='lower right', bbox_to_anchor=(.93, 0), fontsize=11.5)
    f.suptitle('9. FEA contra la memoria, a resistencia (el mayor de las 14 corridas RISA V24)', x=.012, ha='left', fontsize=17, weight='bold'); f.tight_layout(); f.savefig(OUT / '09-fea-contra-memoria.png'); print('09')
if __name__ == '__main__':
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 else sorted(n for n in globals() if n[0] == 'i' and n[1:].isdigit())): globals()[k]()
