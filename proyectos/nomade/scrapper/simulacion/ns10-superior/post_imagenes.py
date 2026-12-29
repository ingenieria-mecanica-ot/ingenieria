"""Imagenes del post proceso de NS-10 superior, con el dibujo de ../ns2-inferior/post_imagenes.py.
Uso: xvfb-run -a python post_imagenes.py "<carpeta de mallas>/{}" (a, b y c) <carpeta con post_{t}.npz> <estados.json> <carpeta de salida> [i01,i02,...]"""
import importlib.util as iu, json, sys
from pathlib import Path
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ)); import lectura
s = iu.spec_from_file_location('post_base', AQ.parent / 'ns2-inferior/post_imagenes.py'); P = iu.module_from_spec(s); s.loader.exec_module(P)
np, pv, W, plt = P.np, P.pv, P.W, P.plt
CAR = {'cruz': 'Carro CENTRADO, nudo N372, LC 11', 'diagonal': 'Rueda izquierda en el centro derecho, nudo N36, LC 13', 'rueda': 'Rueda izquierda en el centro derecho, nudo N526, LC 12'}
FIN = '. Tensores, RISA V26 (x\u03bd), sin momentos en las diagonales.'; F = lambda e: P.campo('c', e); ESP = {'G5': 1, 'G9': 0, 'G1': 2}
TB = ' Blanco y negro: cortes donde se lee.'


def lineas(g):
    C = lectura.L.cortes(*P.malla('c'))
    def f(p):
        for (c, k), v in C.items():
            if c == g:
                q = W(v[1][:, 1])
                for sg in (1, -1): d = W(np.eye(3)[ESP[g]] * 6 * sg); p.add_mesh(pv.lines_from_points(q + d), color='white', line_width=6); p.add_mesh(pv.lines_from_points(q + 1.05 * d), color='black', line_width=2.5)
    return f


def i01():
    R = F('rueda'); m = max(np.linalg.norm(p[2], axis=1).max() for p in R.values())
    ori = lambda p: [p.add_mesh(P.solido(R[n]).extract_surface(nonlinear_subdivision=1).extract_feature_edges(45), color='#888888', line_width=1.5) for n in R if not n.startswith('w_')]
    P.hoja([P.dibujar(R, list(R), P.ISO, 'u', 60, lim=(0, m), extra=ori, zoom=.95)], '1. Deformada de NS-10 superior con la rueda del carro encima, ampliada 60 veces', CAR['rueda'] + FIN + f'\nGris: sin carga. Máximo {m:.2f} mm, respecto del extremo fijo del riel.', '01-deformada.png', ancho=13, barra=('Desplazamiento total (mm)', 0, m, False))
def i02():
    P.hoja([P.dibujar(F(e), list(F(e)), P.ISO, zoom=.95) for e in CAR], '2. Tensión en el nudo completo', 'Una sola combinación en cada figura. Malla fina, 805 561 nodos. Tensores, RISA V26 (x\u03bd), sin momentos en las diagonales.', '02-tension-nudo.png', [f'{a}) {t}' for a, t in zip('ABC', CAR.values())], ancho=24)
def chapa(g, e, vista, tit, sal, zoom=1.2):
    R = F(e); P.hoja([P.dibujar(R, [n for n in R if n == g or n.startswith(f'w_{g}_')], vista, extra=lineas(g), zoom=zoom), P.dibujar(R, [n for n in R if n == g or n.startswith(f'w_{g}_')], (tuple(-np.array(vista[0])), vista[1]), extra=lineas(g), zoom=zoom)], tit, CAR[e] + FIN + TB, sal, ['Una cara', 'La otra cara'], ancho=18)
def i03(): chapa('G5', 'cruz', (tuple(W([0, 1., 0])), tuple(W([1., 0, 0]))), '3. Chapa de la cruz horizontal, la más exigida del nudo, sola con sus cordones', '03-chapa-cruz-horizontal.png')
def i04(): chapa('G9', 'diagonal', (tuple(W([1., 0, 0])), (0, 0, 1)), '4. Chapa de la diagonal, sola con sus cordones', '04-chapa-diagonal.png')
def i05():
    R = F('rueda'); P.hoja([P.dibujar(R, ['RIEL', 'RP', 'RALA'] + [n for n in R if 'RP_' in n or 'RALA_riel' in n], v) for v in (P.ISO, ((1., 1.15, .75), (0, 0, 1)))], '5. Riel con su chapa lateral y sus rigidizadores, con la rueda encima', CAR['rueda'] + FIN + '\nLas otras piezas están ocultas. Junto a los agujeros del empalme no se lee: sus bulones no están en el modelo y esa unión se verifica aparte.', '05-riel.png', ['Desde un lado', 'Desde el otro'], ancho=20)
def i06():
    im = [P.dibujar(P.campo(t, 'cruz'), ['G5'] + [n for n in P.campo(t, 'cruz') if n.startswith('w_G5_')], (tuple(W([0, 1., 0])), tuple(W([1., 0, 0]))), malla_=True, tam=(1300, 1100)) for t in 'abc']; m = [P.campo(t, 'cruz')['G5'][4].max() for t in 'abc']
    P.hoja(im, '6. Chapa de la cruz horizontal con las tres mallas', CAR['cruz'] + FIN + ' Sólo cambia el máximo pegado al cordón, que no se usa para verificar.', '06-tres-mallas.png', [f'{n}: máximo {v:.0f} MPa' for n, v in zip(('Gruesa', 'Media', 'Fina'), m)], ancho=20)
def i07():
    J = [json.load(open(AQ / f'resultados/cmp_{t}_v26.json'))['sin M']['fea'] for t in 'abc']; f, ax = plt.subplots(figsize=(13, 6.4), dpi=130)
    K = {'G5.whitmore': 'Chapa de la cruz horizontal, corte A', 'col_G9.NM': 'Pared de la columna, fuerza y momento', 'TI.pared': 'Chapa lateral del riel bajo la transversal', 'rala_G5.NM': 'Chapa lateral del riel, fuerza y momento', 'G5.base_viga~grupo': 'Metal base, cruz horizontal con chapa lateral', 'G9.whitmore': 'Chapa de la diagonal, corte A', 'G5.filete_viga~grupo': 'Cordones, cruz horizontal con chapa lateral'}
    y0 = 9
    for i, (k, n) in enumerate(sorted(K.items(), key=lambda t: -J[2][t[0]][0])):
        v = [j[k][0] for j in J]; y0 = min(v[2], y0 - .022); ax.plot((1, 2, 3), v, 'o-', lw=2, color=plt.cm.tab10(i)); ax.text(3.06, y0, f'{n}: {v[2]:.2f}', va='center', fontsize=11, color=plt.cm.tab10(i))
    ax.set(xlim=(.85, 5.1), ylim=(.1, .6), ylabel='Uso', xticks=(1, 2, 3), xticklabels=('gruesa\n258 mil nodos', 'media\n388 mil', 'fina\n806 mil')); ax.spines[['top', 'right']].set_visible(False)
    f.suptitle('7. Los usos que se verifican no cambian con la malla', x=.012, ha='left', fontsize=18, weight='bold'); f.tight_layout(); f.savefig(P.OUT / '07-convergencia.png'); print('07')
def i08():
    L = [l.strip('| \n').split(' | ') for l in open(AQ / 'RESULTADOS.md', encoding='utf-8')]; i = next(k for k, l in enumerate(L) if l[0] == 'Verificación'); T = []
    for l in L[i + 2:]:
        if len(l) != 4: break
        v = [float(a) if a[0] == '0' else None for a in l[1:]]
        if max(q or 0 for q in v) >= .25: T.append((l[0].replace(' ¹', ''), *v))
    f, ax = plt.subplots(figsize=(15, .42 * len(T) + 2.2), dpi=130)
    for j, (c, m, n, sz) in enumerate((('#0b2e59', 'o', 'Memoria', 10), ('#e8590c', 'D', 'FEA', 8), ('#e8590c', 'o', 'FEA, cada cordón por separado (sólo dato)', 9))):
        q = [(t[1 + j], -k) for k, t in enumerate(T) if t[1 + j] is not None]; ax.plot(*zip(*q), m, color=c, ms=sz, mfc='none' if j == 2 else c, label=n, zorder=3)
    for k, t in enumerate(T):
        if None not in t[1:3]: ax.plot(t[1:3], (-k, -k), color='#b8c0c8', lw=3)
    ax.axvline(1, color='#c92a2a', lw=2); ax.text(.99, .6, 'límite', color='#c92a2a', ha='right'); ax.set(yticks=[-k for k in range(len(T))], yticklabels=[t[0] for t in T], xlim=(0, 1.05), ylim=(-len(T) + .4, 1), xlabel='Uso'); ax.grid(axis='x', alpha=.3); ax.spines[['top', 'right', 'left']].set_visible(False); ax.legend(frameon=False, loc='lower right', bbox_to_anchor=(.93, 0), fontsize=11.5)
    f.suptitle('8. FEA contra la memoria, a resistencia (el mayor de las 14 corridas RISA V26)', x=.012, ha='left', fontsize=17, weight='bold'); f.tight_layout(); f.savefig(P.OUT / '08-fea-contra-memoria.png'); print('08')
if __name__ == '__main__':
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 else sorted(n for n in globals() if n[0] == 'i' and n[1:].isdigit())): globals()[k]()
