"""Armado de memorias en formato C con plantillas/plantilla_memoria.tex Rev. 2 (ESTANDAR-MEMORIA.md).

Uso:  d = Doc(titulo, subtitulo, corto, rev='0', fecha='22 de diciembre de 2026')
      d.portada(filas, normas, origen_cargas, origen_geom, script, supuestos)
      d.add(texto); d.compilar(carpeta, nombre)
"""
import os, re, shutil, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[6]
PLANTILLA = REPO / 'plantillas' / 'plantilla_memoria.tex'
sys.path.insert(0, str(REPO / 'plugin/skills/memoria-calculo'))
import control_memoria, esquemas


def fm(x, d=1):
    """Número con punto decimal y espacio fino de miles (para LaTeX)."""
    s = f"{x:,.{d}f}".replace(',', '\u2009')
    return s.replace('\u2009', '\\,')


def pc(u, d=0):
    return fm(100 * u, d) + '\\,\\%'


def esc(s):
    return str(s).replace('_', '\\_').replace('&', '\\&').replace('%', '\\%')


def al(*lineas):
    """Bloque de ecuaciones alineadas (fórmulas solo en bloque, §7.10)."""
    return (r"\par\vspace{3pt}\hspace*{1.4em}$\displaystyle\begin{aligned}" + "\\\\[2pt]\n".join(lineas)
            + r"\end{aligned}$\par\vspace{2pt}")


def paso(tit, eq, ref='', exp='', fig=None):
    if fig:
        return f"\\pasoesq{{{tit}}}{{{exp}}}{{{eq}}}{{{ref}}}{{{fig}}}\n"
    return f"\\paso{{{tit}}}{{{exp}}}{{{eq}}}{{{ref}}}\n"


def chequeo(tit, comb, dem, cap, dcr):
    ok = r'\okbox' if dcr <= 1.0 + 1e-9 else r'\nobox'
    return f"\\chequeo{{{tit}}}{{{comb}}}{{{dem}}}{{{cap}}}{{{fm(dcr, 2)}}}{{{ok}}}\n"


def estado(u):
    return r'\cumple' if u <= 1.0 + 1e-9 else r'\nocumple'


def tabla(cab, filas, spec, caption=None, label=None, size='small'):
    """Tabla booktabs; las filas ya vienen con & y sin \\\\ final. Más de 26 filas: longtable, que se parte entre páginas."""
    if 'raggedright' not in spec: spec = spec.replace('p{', r'>{\raggedright\arraybackslash}p{')
    if len(filas) > 26:
        cab = cab + r'\\\midrule'
        t = [rf"{{\{size}\begin{{longtable}}{{{spec}}}"]
        t.append((rf"\caption{{{caption}}}" + (rf"\label{{{label}}}" if label else '') + r'\\') if caption else '')
        t.append(r'\toprule ' + cab + r'\endfirsthead \toprule ' + cab + r'\endhead \bottomrule\endfoot')
        return '\n'.join(t + [f + r'\\' for f in filas]) + '\n\\end{longtable}}\n'
    t = [f"\\begin{{table}}[H]\\centering\\{size}"]
    if caption:
        t.append(f"\\caption{{{caption}}}" + (f"\\label{{{label}}}" if label else ''))
    t.append(f"\\begin{{tabular}}{{{spec}}}\\toprule")
    t.append(cab + r'\\\midrule')
    t += [f + r'\\' for f in filas]
    t.append(r'\bottomrule\end{tabular}\end{table}')
    return '\n'.join(t) + '\n'


def _genero(s):
    """Concordancia de los textos armados con el nombre de la pieza («junto a la riel» -> «junto al riel»)."""
    f, m = '(placa|columna|transversal)', '(riel|cordón|larguero)'
    for a, b in ((rf'\bdel {f}\b', r'de la \1'), (rf'\bal {f}\b', r'a la \1'), (rf'\bel {f}\b', r'la \1'),
                 (rf'\bde la {m}\b', r'del \1'), (rf'\ba la {m}\b', r'al \1'), (rf'\bla {m}\b', r'el \1')):
        s = re.sub(a, b, s)
    return s


def punto(t):
    """Coma decimal a punto en el texto y en los rótulos; las coordenadas de los dibujos no se tocan."""
    t = t.replace('{,}', '.'); n = lambda s: re.sub(r'(?<![\d.,])(\d+),(\d+)(?![\d.,])', r'\1.\2', s)
    P = re.split(r'(\\begin\{tikzpicture\}.*?\\end\{tikzpicture\})', t, flags=re.S)
    return ''.join(re.sub(r'(node(?:\[[^]]*\])?(?: at \([^)]*\))? *\{)([^{}]*)\}', lambda m: m[1] + n(m[2]) + '}', p) if i % 2 else n(p) for i, p in enumerate(P))


class Doc:
    def __init__(self, titulo, subtitulo, corto, rev='0', fecha='22 de diciembre de 2026'):
        txt = PLANTILLA.read_text(encoding='utf-8')
        pre, resto = txt.split(r'\begin{document}', 1)
        self.mac = resto.split(r'\begin{titlepage}', 1)[0] + esquemas.MACRO     # macros del formato C (después de begin{document})
        for k, v in dict(titulo=titulo, subtitulo=subtitulo, titulo_corto=corto, rev=rev, fecha=fecha).items():
            pre = pre.replace(rf'\VAR{{{k}}}', v)
        self.pre = pre
        self.tx = []
        self.port, self.contenido = '', 'union, fatiga'

    def portada(self, filas, normas, cargas, geom, script, supuestos):
        """filas: [(verificación, dcr, gobierna?)]; supuestos: texto (vacío si no hay)."""
        f = ''.join(f"{('\\textbf{' + v + '}') if g else v} & {fm(u, 2)} & {estado(u)}\\\\\n" for v, u, g in filas)
        sup = ''
        if supuestos:
            sup = (r"\fcolorbox{warn}{warn!8}{\begin{minipage}{0.88\linewidth}\small\raggedright"
                   r"\textcolor{warn}{\textbf{CONTIENE SUPUESTOS A VERIFICAR}} (sección~\ref{sec:sup}): "
                   + supuestos + r"\end{minipage}}")
        self.port = (r"""\begin{document}""" + self.mac + r"""
\begin{titlepage}
\centering
\IfFileExists{marca/laurus-logo-sin-bajada.pdf}{\includegraphics[width=4.5cm]{marca/laurus-logo-sin-bajada.pdf}\\[0.6cm]}{\vspace*{2.0cm}}
{\color{grua}\rule{\linewidth}{3pt}}\\[10pt]
{\Huge\bfseries \TipoDoc}\\[6pt]
{\LARGE \Titulo}\\[4pt]
{\large \Subtitulo}\\[8pt]
{\color{grua}\rule{\linewidth}{3pt}}\\[0.8cm]
\small
\begin{tabular}{@{}p{8.6cm}cc@{}}\toprule
Verificación & DCR & Estado\\\midrule
""" + f + r"""\bottomrule\end{tabular}\\[0.6cm]
\normalsize
\begin{tabular}{rl}
""" + f"Normas & {normas}\\\\\nCargas & {cargas}\\\\\nGeometría & {geom}\\\\\nCálculo & \\texttt{{{esc(script)}}}\\\\\n"
            + r"""Elaboró & \Autor\\
Revisión & \Rev{} --- \FechaRev\\
\end{tabular}
\vfill
""" + sup + r"""
\end{titlepage}
\tableofcontents
\newpage
""")

    def add(self, s):
        self.tx.append(s)

    def compilar(self, carpeta, nombre):
        import memfatiga
        return compilar_tex(f'%% contenido: {self.contenido}\n' + punto(_genero(memfatiga.insertar(self.pre + self.port + ''.join(self.tx) + '\n\\end{document}\n', nombre))), carpeta, nombre)


def compilar_tex(doc, carpeta, nombre):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    for f in ('shigley-tikz.sty',):
        if (REPO / 'plantillas' / f).exists():
            shutil.copy(REPO / 'plantillas' / f, carpeta / f)
    if not (carpeta / 'marca').exists() and (REPO / 'plantillas' / 'marca').exists():
        shutil.copytree(REPO / 'plantillas' / 'marca', carpeta / 'marca')
    (carpeta / f'{nombre}.tex').write_text(doc, encoding='utf-8')
    env = {**os.environ, 'TEXINPUTS': f".:{REPO / 'plantillas'}:"}
    for _ in range(2):
        rc = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', f'{nombre}.tex'],
                            cwd=carpeta, env=env, stdout=subprocess.PIPE, text=True, errors='ignore')
    err = [l for l in rc.stdout.splitlines() if l.startswith('!')]
    if not err:
        mal, avi = control_memoria.control_archivo(carpeta / f'{nombre}.tex'); print(f'{nombre}: ' + (f'NO CUMPLE la forma ({len(mal)})' if mal else 'cumple la forma'), *mal[:12], *avi[:3], sep='\n   ')
    pisa = [x for x in esquemas.AVISOS if x[2] == 'pisa']; sobre, lam = esquemas.control_imagen() if esquemas.FIGS else ([], None)
    print(f'   esquemas: {len(esquemas.FIGS)} dibujos; rótulos sobre líneas: {sobre or "ninguno"}; rótulos encimados: {pisa or "ninguno"}; lámina: {lam}/ctl_b.pdf')
    if pisa or sobre: err = err + [f'esquemas con rótulos superpuestos: {len(pisa) + len(sobre)}']
    esquemas.FIGS.clear(); esquemas.AVISOS.clear()
    for ext in ('aux', 'log', 'out', 'toc'):
        (carpeta / f'{nombre}.{ext}').unlink(missing_ok=True)
    return rc.returncode, err
