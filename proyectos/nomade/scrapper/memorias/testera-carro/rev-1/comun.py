"""Piezas comunes de las memorias 2 a 4 de la testera: cada resultado escrito se controla contra su fila de calculo.py."""
import sys, io, contextlib, re
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / '_formatoC'))
with contextlib.redirect_stdout(io.StringIO()): import calculo as c
from fc import fm, paso, chequeo, al, portada, documento
import esquemas as esq
X = r'\cdot '
def u(x, un, d=2): return fm(x, d) + r"\,\mathrm{" + un.replace('·', r'\cdot ') + "}"
def box(x, un, d=2): return r"\boxed{" + u(x, un, d) + "}"
def m(x): return '$' + x + '$'
class Memoria:
    def __init__(s, figs=None, contenido=''): s.T, s.C, s.FS, s.U, s.D = [esq.MACRO], [], [], [], []; s.F = esq.Figuras(figs or {}); s.q = ''; s.cont = contenido
    def t(s, x):
        if '\\section' in x: s.q = ''
        s.T.append(x)
    def P(s, *a, **k): s.T.append(re.sub(r'\{(% esq:)', r'{\n\1', s.F.paso(s.q, *a, **k)))      # la marca del esquema tiene que empezar el renglón
    def fila(s, clave, dem=None, cap=None):
        r = [x for x in c.R if x[1].startswith(clave)]; assert len(r) == 1, (clave, len(r)); r = r[0]
        for a, b in ((dem, r[2]), (cap, r[3])): assert a is None or abs(a / b - 1) < 2e-3, (clave, a, b)
        s.U.append(r[1]); return r
    def ban(s, tit, clave, comb, dem=None, cap=None, fs=None, d=2, exacta=False):
        """fs = (nu, phi) en las verificaciones a resistencia: FS global = nu / (phi · DCR). exacta: la clave es el nombre entero de la fila."""
        r = [x for x in c.R if x[1] == clave][0] if exacta else s.fila(clave, dem, cap)
        if exacta: assert all(a is None or abs(a / b - 1) < 2e-3 for a, b in ((dem, r[2]), (cap, r[3]))), (clave, dem, cap, r); s.U.append(clave)
        s.T.append(chequeo(tit, comb, m(u(r[2], r[4], d)), m(u(r[3], r[4], d)), r[5])); s.C.append((tit, r[5])); s.FS.append(fs[0] / (fs[1] * r[5]) if fs else None); s.D.append((comb, m(u(r[2], r[4], d)), m(u(r[3], r[4], d)))); s.q = tit
    def resumen(s):
        g = max([i for i in range(len(s.C)) if 'control con oblicuidad' not in s.C[i][0]], key=lambda i: s.C[i][1]); ct = [i for i, (x, _) in enumerate(s.C) if 'control con oblicuidad' in x]; assert all(d <= (1. if i in ct else .80) for i, (_, d) in enumerate(s.C)); s.g = g
        B = lambda i, x: r'\textbf{' + x + '}' if i == g else x
        return (r"""\section{Resumen de verificaciones}
Las """ + str(len(s.C)) + r""" verificaciones cumplen. El límite adoptado para diseño nuevo es un DCR de 0.80""" + (r""". Los controles con la mayor oblicuidad en cada movimiento no los pide la norma de cargas: se informan aparte y se comparan con 1.00 (Decisión interna D-CR53)""" if any(s.C[i][1] > .80 for i in ct) else '') + r""". Gobierna: """ + s.C[g][0][0].lower() + s.C[g][0][1:] + r""".
\begin{center}\footnotesize\setlength{\tabcolsep}{3pt}\begin{longtable}{@{}>{\raggedright\arraybackslash}p{4.0cm}>{\raggedright\arraybackslash}p{3.3cm}rrccc@{}}\toprule Verificación & Estado de carga que gobierna & Demanda & Capacidad & DCR & FS & Estado\\\midrule\endhead
""" + ''.join(B(i, a) + ' & ' + s.D[i][0] + ' & ' + s.D[i][1] + ' & ' + s.D[i][2] + ' & ' + B(i, fm(d, 2)) + ' & ' + ('--' if s.FS[i] is None else fm(s.FS[i], 1)) + r' & \cumple\\' + '\n' for i, (a, d) in enumerate(s.C)) + r"""\bottomrule\end{longtable}\end{center}
DCR es la demanda dividida por la capacidad. FS es el factor de seguridad global: la resistencia sin reducir dividida por el esfuerzo sin el factor de carga $\nu$. En fatiga no se define.
""")
    def cubre(s, grupos, menos=()):
        f = [r[1] for r in c.R if r[0] in grupos and r[1] not in s.U and not r[1].startswith(tuple(menos) or '\0')]; assert not f, f
    def emite(s, carpeta, nombre, vals, rige, script, sup, nmax=12, rev='0', fecha='29 de diciembre de 2026'):
        top = sorted(sorted(range(len(s.C)), key=lambda i: -s.C[i][1])[:nmax]); po = portada([s.C[i] for i in top], top.index(s.g), rige, 'memorias/testera-carro/rev-1/' + script.replace('_', r'\_'), sup)
        for x in getattr(s, 'pend', ()):                            # verificación que espera una decisión: no se informa como cumplida
            i = po.index(x); j = po.index(r'\cumple', i); po = po[:j] + 'Pendiente' + po[j + 7:]; k = [q for q, y in enumerate(s.T) if r'\chequeo{' + x in y]; assert len(k) == 1; s.T[k[0]] = s.T[k[0]].replace(r'\okbox', r'{\scriptsize\bfseries PENDIENTE}', 1)
        rc, err, ovf = documento(H / carpeta, nombre, dict(rev=rev, fecha=fecha, **vals), po, ('\n%% contenido: ' + s.cont + '\n' if s.cont else '') + ''.join(s.T))
        print('pdflatex', rc, err[:3], 'overfull', ovf, len(s.C), s.C[s.g]); s.F.control()
REV = r"""\begin{center}\small\begin{tabular}{lll}\toprule Revisión & Fecha & Alcance\\\midrule 0 & 29 de diciembre de 2026 & Primera emisión\\\bottomrule\end{tabular}\end{center}
"""
REV1 = REV.replace('Primera emisión' + chr(92) * 2, 'Primera emisión' + chr(92) * 2 + ' 1 & 30 de diciembre de 2026 & Los dos rodamientos del eje sujetos a lo largo; empuje lateral en el eje hueco y en el soporte' + chr(92) * 2).replace('{lll}', '{llp{95mm}}')
REV2 = REV1.replace(chr(92) + 'bottomrule', ' 2 & 30 de diciembre de 2026 & Desarrollo completo: cuerpos libres, diagramas de esfuerzos y tensiones en cada sección' + chr(92) * 2 + chr(92) + 'bottomrule')
def fig(f, w, pie): return r"\begin{center}\includegraphics[width=" + str(w) + r"\linewidth]{" + f + r"}\\{\small\itshape " + pie + "}\\end{center}\n"
CI = r'Rango de servicio, sin $\nu$'
def fatiga(ks): return r"""\subsection{Rangos admisibles de fatiga}
Se usan en todas las verificaciones de fatiga, con $n_{SR}=1.2\cdot10^6$ ciclos (Decisión interna D-CR18).
""" + paso('Categorías por tensión normal', al(r"F_{SR}=6900\left(\frac{C_f}{n_{SR}}\right)^{0.333}\ge F_{TH}", *[r"\text{" + k + r"}:\;" + r"6900\left(\frac{" + fm(c.CF[k[0] + ("'" if len(k) > 1 else '')], 2) + r"}{1.2\cdot10^6}\right)^{1/3}=" + box(c.fsr(k), 'MPa', 1) for k in ks]), 'AISC 360-22, apéndice 3, ec. A-3-1M y tabla A-3.1', r'La letra es la categoría del detalle: cuanto más brusco el cambio de forma, menor el rango admisible.') + paso('Garganta de un filete, categoría F', al(r"F_{SR}=690\left(\frac{1.5}{n_{SR}}\right)^{0.167}=690\left(\frac{1.5}{1.2\cdot10^6}\right)^{0.167}=" + box(c.fsr('F'), 'MPa', 1) + r"\ge55\,\mathrm{MPa}"), 'AISC 360-22, apéndice 3, ec. A-3-2M', 'Rango admisible del corte en la garganta de cualquier filete.')
FATIGA = fatiga(('C', 'D', 'E', "E'"))

SECCION = r"""\begin{center}\begin{tikzpicture}[x=0.17mm,y=0.17mm,font=\scriptsize]
\fill[gray!35] (-90,220) rectangle (90,226.35) (-90,-6.35) rectangle (90,0) (-85.4,0) rectangle (-80.6,220) (80.6,0) rectangle (85.4,220);
\draw (-90,220) rectangle (90,226.35) (-90,-6.35) rectangle (90,0) (-85.4,0) rectangle (-80.6,220) (80.6,0) rectangle (85.4,220);
\draw[dashdotted] (-125,110) -- (125,110) node[right] {centro, $y_g=110$};
\draw[|<->|] (-90,255) -- node[above] {180} (90,255); \draw[|<->|] (-83,-30) -- node[below=2pt] {166 entre ejes de almas} (83,-30); \draw[|<->|] (-150,0) -- node[left] {220} (-150,220);
\draw (90,223) -- (135,235) node[right] {tapa superior, 6.35}; \draw (85.4,60) -- (135,50) node[right] {alma, 4.8}; \draw (90,-3) -- (135,-15) node[right] {fondo, 6.35};
\end{tikzpicture}\\{\small\itshape Sección del cajón, en milímetros.}\end{center}
"""
