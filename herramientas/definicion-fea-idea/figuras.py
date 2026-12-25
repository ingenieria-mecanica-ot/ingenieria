"""Copia las figuras de referencia a fea/img e idea/img (JPG de 1600 px) y dibuja los dos graficos tipo de IDEA StatiCa.
Uso: python figuras.py <carpeta con las imagenes entregadas (…/scrapper/idea)>. Los numeros salen de RESULTADOS-modelos.md y de ns2-inferior/RESULTADOS.md § 4."""
import re, sys
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
A = Path(__file__).resolve().parent; R = A.parents[1] / 'proyectos/nomade/scrapper'; E = Path(sys.argv[1]); IM = R / 'simulacion/ns2-inferior/imagenes'
C = {f'fea/img/{f.stem}': f for f in sorted(IM.glob('*.png'))} | {'fea/img/armado': E / 'fea-modelos-armados.png', 'fea/img/malla-ns1': E / 'fea-malla-ns1-nueva.png', 'fea/img/mapeada': E / 'fea-malla-mapeada-y-libre.png',
     'fea/img/iiw': E / 'fea-validacion-iiw.png', 'fea/img/lectura': E / 'fea-ns2-hoja-de-lectura.png'} | {f'idea/img/{f.stem}': f for f in sorted((E / 'imagenes').glob('lamina-*.png'))}
for d, f in C.items():
    im = Image.open(f).convert('RGB'); im.thumbnail((1600, 2400)); im.save(A / f'{d}.jpg', quality=84, optimize=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False}); import matplotlib.ticker as mt; COMA = mt.FuncFormatter(lambda v, _: f'{v:.1f}'.replace('.', ',')); num = lambda s: float(s.replace(',', '.'))
filas = lambda t, a, b: [[c.strip() for c in l.strip('|\n').split('|')] for l in t[t.index(a):t.index(b)].splitlines() if l.startswith('|')][2:]
# 1. uso por cordon segun cada metodo
F = filas((R / 'simulacion/ns2-inferior/RESULTADOS.md').read_text(), '## 4.', 'IDEA da más'); y = np.arange(len(F)); fig, ax = plt.subplots(figsize=(11, 6.2), dpi=150)
for k, (n, c, m) in enumerate((('Memoria', '#5d6670', 's'), ('FEA, cordones de la chapa en grupo', '#0a6836', 'o'), ('FEA, cada cordón por separado', '#80c342', 'D'), ('IDEA StatiCa, elemento más cargado', '#d85a30', '^'))): ax.plot([num(f[k + 1]) for f in F], y, m, color=c, ms=8, label=n)
for i, f in enumerate(F): v = [num(q) for q in f[1:]]; ax.plot([min(v), max(v)], [i, i], color='#d8dcd9', lw=5, zorder=0)
ax.set_yticks(y, [f[0] for f in F]); ax.invert_yaxis(); ax.xaxis.set_major_formatter(COMA); ax.set_xlim(0, 1); ax.set_xlabel('Uso del cordón (1 = límite)'); ax.legend(frameon=False, loc='lower right'); ax.set_title('Nudo NS-2: el mismo cordón según cada método (57 casos, RISA V23)', loc='left', weight='bold'); fig.tight_layout(); fig.savefig(A / 'idea/img/cordones.png'); plt.close(fig)
# 2. uso de soldaduras en IDEA contra el uso de la memoria
t = (R / 'idea/RESULTADOS-modelos.md').read_text(); P = [(f[0], f[3], f[6]) for f in filas(t, '## Puente', '## Carro')] + [(f[0], f[2], f[5]) for f in filas(t, '## Carro', '¹ IDEA')]; Q = []
for n, s, m in P:
    a, b = re.match(r'\d+,\d', s), re.fullmatch(r'(?:NS-\w+ |UA-\w+ )?(\d,\d\d)', m)                # solo filas con un unico uso de memoria
    if a and b: Q.append((n, num(a[0]) / 100, num(b[1])))
fig, ax = plt.subplots(figsize=(11, 6.2), dpi=150); ax.axhspan(.74, .78, color='#d85a30', alpha=.15); ax.plot([0, 1], [0, 1], '--', color='#5d6670', lw=1); ax.scatter([q[2] for q in Q], [q[1] for q in Q], s=55, color='#0a6836', zorder=3)
ax.text(.01, .79, 'Meseta plástica del cordón, cerca de 75 %', ha='left', va='bottom', color='#b0372b'); ax.text(.9, .95, 'mismo uso', ha='right', color='#5d6670'); ax.xaxis.set_major_formatter(COMA); ax.yaxis.set_major_formatter(COMA); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_xlabel('Uso máximo en la memoria, a resistencia'); ax.set_ylabel('Uso de soldaduras en IDEA StatiCa')
ax.set_title(f'Uso en IDEA contra uso en la memoria ({len(Q)} modelos con un solo uso de memoria)', loc='left', weight='bold'); fig.tight_layout(); fig.savefig(A / 'idea/img/meseta.png'); plt.close(fig)
# 3. tabla de resultados del puente
T = [[f[0], f[2], f[3].replace(' ¹', ''), f[4], f[5]] for f in filas(t, '## Puente', '## Carro')]; fig, ax = plt.subplots(figsize=(11, 6.2), dpi=150); ax.axis('off')
q = ax.table(T, colLabels=['Unión del puente', 'Casos', 'Soldaduras %', 'Bulones %', 'Def. plástica %'], loc='center', cellLoc='center', colWidths=[.4, .1, .16, .14, .2]); q.auto_set_font_size(False); q.set_fontsize(11); q.scale(1, 1.55)
for (i, k), c in q.get_celld().items():
    c.set_edgecolor('#d8dcd9'); c.set_facecolor('#e9ebe7' if i == 0 else 'white')
    if i and k == 3 and T[i - 1][3] == '98,6': c.set_facecolor('#f6d5c9')
fig.savefig(A / 'idea/img/tabla.png'); plt.close(fig)
