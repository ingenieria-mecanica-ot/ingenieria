"""Memoria 03 — Unión cinta–puente, Rev. 6 (14 dic 2026, formato C de D-89; opción B de D-87). Base Rev. 5 (10 dic 2026): geometría final de los STEP UCP Fijo/Móvil del 10/12 20:59,
RISA V19_V2 + V19_Roz, ISO 5049-1 (rige), CIRSOC 301-2018 (control) y Shigley 9.ª ed. (control), desarrollo completo.
Uso: python build.py  (corre calc.py dos veces y figuras.py; arma la memoria con plantillas/plantilla_memoria.tex)."""
import json, re, sys, os, subprocess
from pathlib import Path
_H = Path(__file__).resolve().parent
sys.path.insert(0, str(_H.parent.parent / '_cargas-v19'))
import memlib
memlib.PLANT = _H.parents[5] / 'plantillas'
from memlib import fm, pct, estado, fila, build

ENV = dict(os.environ, PYTHONIOENCODING='utf-8')
subprocess.run([sys.executable, 'calc.py'], check=True, capture_output=True, cwd=_H, env=ENV)
subprocess.run([sys.executable, 'calc.py'], check=True, capture_output=True, cwd=_H, env=dict(ENV, DATOS='V19_Roz'))
D = json.load(open(_H / 'checks_v5.json', encoding='utf-8'))
DR = json.load(open(_H / 'checks_v5_roz.json', encoding='utf-8'))
KV = {c['id']: c for c in D['checks']}; KR = {c['id']: c for c in DR['checks']}
SHV = {s['id']: s for s in D['SH']}; SHR = {s['id']: s for s in DR['SH']}
def _pick(i):                       # una sola corrida y combinación por verificación: la que da el mayor uso
    v, r = KV.get(i), KR.get(i)
    if r is None or (v is not None and (v['tipo'] == 'fatiga' or v['U'] >= r['U'])):
        return dict(v, fuente='V19\\_V2')
    return dict(r, fuente='V19\\_Roz', titulo=r['titulo'].replace('V19_Roz', 'V19\\_Roz'), nota=r['nota'].replace('RISA V19_Roz', 'RISA V19\\_Roz').replace('RISA V2', 'RISA V19\\_Roz').replace(' Sin rozamiento cinta–puente (D-61).', ''))
K = {i: _pick(i) for i in set(KV) | set(KR) if not i.startswith('R')}
def SHp(i):                         # Shigley: el menor n de las dos corridas
    a, b = SHV.get(i), SHR.get(i)
    return min([x for x in (a, b) if x], key=lambda s: s['n'])
geo = D['geo']; FAT = D['FAT']
subprocess.run([sys.executable, 'figuras.py', ','.join(['F6bC', 'S10', 'S9gbC', 'F12', 'S9fbC', 'F3', 'S15', 'F11', 'S10P', 'F10bC', 'S1', 'S9gA', 'F1', 'S4', 'S9fA', 'S11bC'])],
               check=True, capture_output=True, cwd=_H, env=ENV)

def tx(s, dec=False):
    s = s or ''
    for a, b in (('&', r'\&'), ('%', r'\%'), ('#', r'\#')):
        s = s.replace(a, b)
    s = re.sub(r'([\w\-]+)\.(json|py)\b', lambda m: r'\texttt{' + m.group(1).replace('_', r'\_') + '.' + m.group(2) + '}', s)
    s = re.sub(r"([A-Za-zσταβκνφ]+'*)_([A-Za-z0-9]+(?:,[a-z]+)?)", lambda m: r'\ensuremath{' + m.group(1) + '_{' + m.group(2) + '}}', s)
    if dec:
        s = re.sub(r'§(\d+)\.(\d+)(?:\.(\d+))?', lambda m_: '§' + m_.group(0)[1:].replace('.', '\u2024'), s)
        s = re.sub(r'(\d)\.(\d)', r'\1{,}\2', s)
    return s.replace('\u2024', '.')
UNI = r"""\usepackage{newunicodechar}
\newunicodechar{σ}{\ensuremath{\sigma}}\newunicodechar{τ}{\ensuremath{\tau}}\newunicodechar{κ}{\ensuremath{\kappa}}
\newunicodechar{ν}{\ensuremath{\nu}}\newunicodechar{φ}{\ensuremath{\phi}}\newunicodechar{√}{\ensuremath{\surd}}\newunicodechar{π}{\ensuremath{\pi}}\newunicodechar{μ}{\ensuremath{\mu}}
\newunicodechar{≤}{\ensuremath{\le}}\newunicodechar{≥}{\ensuremath{\ge}}\newunicodechar{²}{\ensuremath{^2}}
\newunicodechar{³}{\ensuremath{^3}}\newunicodechar{⁴}{\ensuremath{^4}}\newunicodechar{÷}{\ensuremath{\div}}
\newunicodechar{−}{\ensuremath{-}}\newunicodechar{·}{\ensuremath{\cdot}}\newunicodechar{×}{\ensuremath{\times}}
\newunicodechar{→}{\ensuremath{\to}}\newunicodechar{″}{\ensuremath{''}}\newunicodechar{±}{\ensuremath{\pm}}
\newunicodechar{½}{\ensuremath{\tfrac12}}\newunicodechar{′}{\ensuremath{'}}
\renewcommand{\Autor}{Borrador (Claude); revisa F.~Allegri}
\tikzset{pz/.style={draw=acero,fill=acero!18,line width=0.5pt},pn/.style={draw=nueva!80!black,fill=nueva!35,line width=0.5pt},
 upn/.style={draw=black!60,fill=black!4,line width=0.4pt,dashed},ct/.style={<->,>=stealth,line width=0.3pt},
 fz/.style={->,>=stealth,line width=0.9pt,draw=blue!60!black},rx/.style={->,>=stealth,line width=0.9pt,draw=red!60!black}}"""

# ---------------------------------------------------------------- configuración final
GRP = json.load(open(_H / 'grapa.json', encoding='utf-8'))
for c_ in GRP['checks']:
    K[c_['id']] = dict(c_, tipo='fatiga' if c_['id'] in ('G8', 'G12b', 'G12f') else 'estática', Uc=None, FS=None, nu_cota=False,
                       fuente='V19\\_V2 / V19\\_Roz', grupo='Deslizante B')
AI = json.load(open(_H / 'aisc.json', encoding='utf-8'))
NUEVOS = ('G13', 'G14', 'G15', 'S15t', 'S15bs', 'S15g')
for i_, t_ in (('G13', 'Bulón de la grapa: corte si desliza (respaldo)'), ('G14', 'Agujero de la grapa y del asiento: aplastamiento y desgarro'),
               ('G15', 'Grapa ½″: punzonado bajo la arandela'), ('S15t', 'Bulones del fijo: tracción con palanca'),
               ('S15bs', 'Chapa vertical ½″ del fijo: bloque de corte'), ('S15g', 'Fijo: separación y bordes de los agujeros')):
    K[i_] = dict(id=i_, titulo=t_, ref=AI[i_]['ref'], eq=AI[i_]['eq'], U=AI[i_]['dcr'], tipo='estática', Uc=None, FS=None, nu_cota=False,
                 nota='Modo agregado en la Rev. 6 con AISC 360-22 (ISO 5049-1 no lo trata aparte).', comb=(K['S15'].get('comb', '') if i_.startswith('S15') else K['G3'].get('comb', '')),
                 fuente='V19\\_Roz', grupo='Deslizante B')
FIJO = ['S1', 'K1', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S8b', 'S10', 'S10P', 'S15', 'S15t', 'S15bs', 'S15g',
        'S9A', 'S9cA', 'S9dA', 'S9eA', 'S9fA', 'S9gA', 'S11A', 'S12A', 'F1', 'F3', 'F9', 'F11', 'F12', 'F5A', 'F6A', 'F10A']
DESL = ['S2', 'K2', 'S4b', 'S10b', 'S9bC', 'S9cbC', 'S9ebC', 'S9fbC', 'S9gbC', 'S11bC', 'S12bC',
        'F2', 'F12b', 'F5bC', 'F6bC', 'F10bC'] + [c_['id'] for c_ in GRP['checks'] if c_['id'] != 'G12c'] + ['G13', 'G14', 'G15']
REC = [K[i] for i in FIJO + DESL if i in K and K[i]['U'] > 0]
est_ = [c for c in REC if c['tipo'] != 'fatiga']; fat_ = [c for c in REC if c['tipo'] == 'fatiga']
cs, cf = max(est_, key=lambda c: c['U']), max(fat_, key=lambda c: c['U'])
Us, Uf = cs['U'], cf['U']
NOV = [c for c in REC if c['U'] > 1]
uF = max(K[i]['U'] for i in FIJO if i in K); uD = max(K[i]['U'] for i in DESL if i in K)
c = lambda i: K[i]
CAB = r"""
\usepackage{needspace}\usepackage{tabularx}\usepackage{longtable}
\definecolor{banda}{HTML}{EEF4EF}
\providecolor{ok}{HTML}{0A6836}\providecolor{bad}{HTML}{B3261E}
\newcommand{\okbox}{\fcolorbox{ok}{white}{\scriptsize\bfseries\textcolor{ok}{OK}}}
\newcommand{\nobox}{\fcolorbox{bad}{white}{\scriptsize\bfseries\textcolor{bad}{NO}}}
\newcommand{\chequeo}[6]{\par\needspace{14\baselineskip}\bigskip\noindent
  {\setlength{\fboxsep}{6pt}\colorbox{banda}{\begin{minipage}{\dimexpr\linewidth-12pt}
  \begin{tabularx}{\linewidth}{@{}X l l c c@{}}
  {\bfseries #1} & {\scriptsize\color{black!60}Demanda} & {\scriptsize\color{black!60}Capacidad} & {\scriptsize\color{black!60}DCR} & \\[-1pt]
  {\footnotesize\itshape\color{black!65}#2} & {\small #3} & {\small #4} & \textbf{#5} & #6
  \end{tabularx}\end{minipage}}}\par\nopagebreak\medskip}
\newcommand{\paso}[4]{\par\noindent\begin{minipage}{\linewidth}\textbf{\small #1}\par
  \ifx&#2&\else{\small\color{black!75}#2\par}\fi #3
  \ifx&#4&\else\par\hfill{\footnotesize\itshape\color{black!60}#4}\par\fi\end{minipage}\par\medskip}
"""
_NUM = r'(-?\d+(?:[.,]\d+)?)'
def _dc(eq):
    """Demanda y capacidad del final de la ecuación: '... = X [unidad] ≤ [símbolo = ... =] Y [unidad]' (la última desigualdad)."""
    eq = eq or ''
    m_ = list(re.finditer(r'=\s*' + _NUM + r'\s*(MPa|kN|mm|N)?\s*(?:≤|<=)', eq))
    if not m_:
        return None
    d_, ud = m_[-1].group(1), m_[-1].group(2)
    seg = re.sub(r'\s\([^()]*(?:\([^()]*\)[^()]*)*\)\s*$', '', eq[m_[-1].end():].split(';')[0])
    cs_ = list(re.finditer(r'(?:^|=)\s*' + _NUM + r'\s*(MPa|kN|mm|N)?\s*$', seg.strip())) or list(re.finditer(r'=\s*' + _NUM + r'\s*(MPa|kN|mm|N)?', seg))
    if not cs_:
        return None
    c_, uc = cs_[-1].group(1), cs_[-1].group(2)
    return float(d_.replace(',', '.')), float(c_.replace(',', '.')), (ud or uc or '')
def _comb(k_):
    if k_.get('comb'):
        return tx(k_['comb'].replace('_', r'\_'), True)
    m_ = re.search(r'\(([^()]*LC[^()]*)\)', k_.get('nota') or '')
    return (tx(m_.group(1), True) + ' · ' if m_ else '') + f"corrida {k_['fuente']}" + (f", caso {k_['caso']}" if k_.get('caso') else '')
def chk(i, sh=None):
    """Formato C (D-89) con AISC 360-22 rigiendo (D-92): banda AISC; paso con la fórmula AISC y la ISO 5049-1 de control."""
    k_ = K[i]; a_ = AI.get(i); U_ = k_['U']
    if a_ is None or k_['tipo'] == 'fatiga':        # fatiga: rige ISO 5049-1 (D-92)
        dc_ = _dc(k_['eq'])
        dem, cap = (f"{fm(dc_[0], 1)}~{dc_[2]}", f"{fm(dc_[1], 1)}~{dc_[2]}") if dc_ else ('—', '—')
        D_ = U_; ref_ = k_['ref']; eq_ = tx(k_['eq'], True); ctl = ''
    else:
        _cl = lambda x: re.sub(r'\b([A-K]\d{1,2})\.(\d{1,2})', '\\1\u2024\\2', x)
        dem, cap, D_ = a_['dem'], a_['cap'], a_['dcr']; ref_ = _cl(a_['ref']); eq_ = tx(_cl(a_['eq']), True)
        ctl = '' if i in NUEVOS else f"\\par\\hspace*{{1.2em}}\\textit{{Control ISO 5049-1}} ({tx(k_['ref'], True)}): {tx(k_['eq'], True)} — uso {fm(U_, 2)}."
    band = f"\\chequeo{{{i} — {tx(k_['titulo'])}}}{{{_comb(k_)}}}{{{dem}}}{{{cap}}}{{{fm(D_, 2)}}}{{{'\\okbox' if D_ <= 1 else '\\nobox'}}}\n"
    extra = []
    if k_.get('FS'): extra.append(f"FS limpio ISO {('$\\ge$' if k_.get('nu_cota') and k_['tipo'] != 'fatiga' else '')}{fm(k_['FS'], 2)}")
    if sh: extra.append(f"Shigley $n={fm(SHp(sh)['n'], 2)}$")
    nota = ' '.join(x for x in (tx(a_['nota'], True) if a_ else '', tx(k_.get('nota', ''), True)) if x) + ((' Controles: ' + '; '.join(extra) + '.') if extra else '')
    return band + f"\\paso{{Fórmula, valores y resultado}}{{{nota}}}{{\\par\\hspace*{{1.2em}}{eq_}{ctl}\\par}}{{{tx(ref_, False)}}}\n"
def eqv(i):
    return tx(K[i]['eq'], True)
def res(i, sh=None):
    k_ = K[i]
    s = f"Uso {'CIRSOC 302 (sin φ)' if k_['ref'].startswith('CIRSOC') else 'ISO'} {fm(k_['U'], 2)} — {estado(k_['U'])}"
    if k_['Uc'] is not None:
        s += f"; uso CIRSOC {fm(k_['Uc'], 2)}"
    if k_['FS']:
        s += f"; FS limpio {('$\\ge$' if k_['nu_cota'] and k_['tipo'] != 'fatiga' else '')}{fm(k_['FS'], 2)}"
    if sh:
        s += f"; Shigley $n={fm(SHp(sh)['n'], 2)}$"
    return f"\\par\\noindent\\fbox{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep-2\\fboxrule\\relax}}{{\\small {s}. Corrida {k_['fuente']}. {tx(k_['nota'], True)}}}}}\\par\\medskip "

# ---------------------------------------------------------------- esquemas TikZ (DCL)
DCL_APOYO = r"""
\begin{figure}[H]\centering
\includegraphics[page=1,width=0.78\linewidth]{dcl-union-cinta-puente.pdf}
\caption{DCL del apoyo deslizante en corte transversal (STEP UCP Móvil del 10/12 con las chapas de ½″ de D-75; formato plano, shigley-tikz). El ala de la UPN apoya sobre el calce; el alma, contra la cara interior de la chapa vertical. El empuje $F_t$ entra por contacto. Dibujo de la cabeza común (Rev. 5): en la opción B no hay bulón por el alma y el retroceso lo toma la grapa por rozamiento (G3, sección de la grapa). Debajo, los esfuerzos de la punta del poste que da RISA. Cotas en mm desde bordes de pieza.}\label{fig:dclapoyo}
\end{figure}"""
DCL_CHAPA = r"""
\begin{figure}[H]\centering
\includegraphics[page=2,width=0.95\linewidth]{dcl-union-cinta-puente.pdf}
\caption{DCL de la chapa vertical de ½″ (D-75) como voladizo empotrado en el asiento, en los dos sentidos de $F_t$. Contacto repartido entre la cara del calce y el borde superior (S-U11); retroceso tomado por el bulón en tracción, a $h_b=50$ (STEP 10/12).}\label{fig:dclchapa}
\end{figure}"""
DCL_ASIENTO = r"""
\begin{figure}[H]\centering
\includegraphics[page=3,width=0.72\linewidth]{dcl-union-cinta-puente.pdf}
\caption{DCL del asiento de ½″ (D-75) en corte transversal (x del dibujo = $-z$ del STEP; el calce va de $z=-10{,}5$ a $+9{,}5$ y la chapa de 24,5 a 37,2): el peso de la cinta llega por el calce a $e_v$ del plano medio de la chapa vertical (S-U14) y baja a las paredes del poste. Con esta resultante se arman la faja entre paredes (S9e), la flexión local de la pata horizontal (S9f) y la torsión de los voladizos (S9c).}\label{fig:dclasiento}
\end{figure}"""
FIGS = lambda f, cap, lab, w='0.92': f"\\begin{{figure}}[H]\\centering\\includegraphics[width={w}\\linewidth]{{fig/{f}}}\\caption{{{cap}}}\\label{{fig:{lab}}}\\end{{figure}}"

def _u(c_, b_, borde):
    return fm(next(r['U'] for r in D['SENS'] if r['caso'] == c_ and r['b'] == b_ and (r['e'] > 79) == borde), 2)
TABLA_SENS = (r"\begin{center}\small\begin{tabular}{@{}lcccc@{}}\toprule Chapa vertical del deslizante & $b=200$, repartido & $b=180$, repartido & $b=137$, repartido & $b=137$, en el borde\\\midrule" + "\n"
              + "\n".join(f"{c_} & {_u(c_, 200, False)} & {_u(c_, 180, False)} & {_u(c_, 137, False)} & {_u(c_, 137, True)}\\\\" for c_ in ('6,35 filete (452, K4)', '6,35 bisel en K (352, K3)', '½″ filete (452, K4)'))
              + "\n\\bottomrule\\end{tabular}\\end{center}")
# ---------------------------------------------------------------- cuerpo
sh6 = SHp('SHF6bC'); f6 = FAT['F6bC']
def _dcr(i):
    return AI[i]['dcr'] if i in AI and K[i]['tipo'] != 'fatiga' else K[i]['U']
def _tabla_dcr():
    filas = []
    for nom, ids in (('Fijos (2)', FIJO), ('Deslizantes (20), opción B', DESL)):
        L_ = [K[i] for i in ids if i in K and K[i]['U'] and K[i]['U'] > 0]
        for tipo_, tt_ in (('estática', 'estática, AISC 360-22 rige'), ('fatiga', 'fatiga, ISO 5049-1 rige')):
            M_ = [k_ for k_ in L_ if (k_['tipo'] == 'fatiga') == (tipo_ == 'fatiga')]
            if not M_: continue
            g_ = max(M_, key=lambda k_: _dcr(k_['id']))['id']
            filas.append(f"\\multicolumn{{5}}{{@{{}}l}}{{\\small\\bfseries {nom}: {tt_}}}\\\\\\cmidrule(r){{1-5}}")
            for k_ in sorted(M_, key=lambda k_: -_dcr(k_['id'])):
                B_ = (lambda t: f"\\textbf{{{t}}}") if k_['id'] == g_ else (lambda t: t)
                D_ = _dcr(k_['id']); iso_ = '—' if k_['id'] in NUEVOS or tipo_ == 'fatiga' else fm(k_['U'], 2)
                filas.append(f"{B_(k_['id'])} & {B_(tx(k_['titulo']))} & {B_(fm(D_, 2))} & {iso_} & {'\\okbox' if D_ <= 1 else '\\nobox'}\\\\")
    return (r"\begin{center}\footnotesize\begin{longtable}{@{}l p{0.62\linewidth} r r c@{}}\toprule ID & Verificación & DCR & ISO & \\\midrule\endhead" + "\n"
            + "\n".join(filas) + "\n" + r"\bottomrule\end{longtable}\end{center}")
body = r"""
% =====================================================================
\section{Resumen de verificaciones (formato C)}
% =====================================================================
DCR: relación demanda/capacidad (\emph{demand-to-capacity ratio}). Estática (D-92): rige AISC 360-22 LRFD, con los esfuerzos de RISA tal como salen ($\times\nu$ de la ISO, sin factores de carga LRFD) contra $\phi R_n$; la columna ISO es el uso de control de la ISO 5049-1. Fatiga: rige ISO 5049-1. En negrita, el que gobierna cada grupo. Cada chequeo usa una sola corrida, poste y combinación (la que lo gobierna), indicada en su banda. La demanda y la capacidad de cada chequeo están en su banda y el desarrollo en su paso. En la ISO, G6 vale 1,00 porque el borde es exactamente el mínimo adoptado (30 = 1,5\,$d$); en AISC es 26/30 = 0,87 (t.J3.4M). G6 no entra en el máximo estático porque es una regla de detalle.
""" + _tabla_dcr() + r"""
% =====================================================================
\section{Cargas}
% =====================================================================
Corridas finales (D-67): RISA V19\_V2, 7 posiciones del carro con contrapeso 35~kN, y V19\_Roz, con el rozamiento cinta–puente de la ISO 5049-1 §3.2.5 ($\mu=0{,}25$, caso II; BLC 41 con $F=0{,}25\,(N+|F_t|)$ en cada poste deslizante, sumado con $+1{,}33$ en las 36 combinaciones de caso II, LC 18–53, y con $-1{,}33$ en sus copias, LC 97–132). En cada poste, $N$ y $|F_t|$ son los máximos de servicio de esa posición en LC 94–96 (pueden venir de combinaciones distintas) y $F$ se aplica igual en todas las combinaciones del caso II: es una cota de la fuerza de rozamiento, no la de cada combinación (SUPUESTO S-U21, aceptado por el responsable el 10/12). El caso se cargó en RISA en las 7 posiciones (6 corridas del 10/12, 19:12–19:27, y RUEDA DER – CENTRO IZQUIERDO del 11/12, 09:33; modelos generados con \texttt{generar\_r3d\_roz.py} y abiertos, controlados y resueltos en RISA por el responsable). Con las 7, la combinación que gobierna el fijo es M308, LC 115, RUEDA DER – CENTRO IZQUIERDO. Los esfuerzos se toman tal como los reporta RISA (normas §6.8), sin modelos propios: \textbf{poste, filetes, cubrejuntas y pared del TS} con los esfuerzos de barra de cada poste (bloque 8, estaciones 1–2 en la base y 4–5 en el asiento) y de la TS (bloque 9); \textbf{asiento, chapa vertical y bulones} con la fuerza que la punta del poste ejerce sobre la cinta.

\textbf{Factores.} RISA ya trae el $\nu$ de la ISO 5049-1 (1,5 / 1,33 / 1,2 en los casos I / II / III). La ISO 5049-1 §5.3 define la tensión admisible como $\sigma_a=R_{p0,2}/\nu$; esta memoria compara el esfuerzo $\times\nu$ con $R_{p0,2}$ sin dividir, que es la misma desigualdad (D-65). Cada verificación usa \textbf{una sola combinación} (corrida, poste, LC) y se informa cuál; nunca se combinan máximos de combinaciones distintas. Fatiga: cargas del caso I sin $\nu$ (§7.1), es decir $\div1{,}5$.

\textbf{Sentido de $F_t$.} En los LC del caso I la fuerza transversal cambia de signo en los deslizantes: la UPN empuja la chapa vertical (contacto) o tira de ella (bulón en tracción). Como el sentido de empuje depende de qué lado de la cinta está la chapa, se calculan los dos y se informa el peor.

% =====================================================================
\section{Geometría final}
% =====================================================================
Medida de los STEP \textit{UCP – Fijo} y \textit{UCP – Movil} (11/12 14:31), con el canto exterior del deslizante llevado de 95 a 98 por D-87 (1,5\,$d$ al borde; el CAD de Fede se actualiza: pendiente), con el eje del poste como origen:
\begin{itemize}[nosep]
\item Poste 80×80×6,35: 190,95 sobre la cara del TS en los 22 apoyos (D-75). El modelo de RISA tiene los deslizantes de 197,3: 6,35 mm de diferencia en la altura de la punta (S-U18).
\item Asiento ½″: 100 × 200 en los fijos (el cálculo de la cabeza usa 94, del lado seguro) y 148 × 200 en los deslizantes ($x=-50$ a $+98$). Los chequeos de la cabeza de los deslizantes (S9*b, S12b, F5b, F6b, F10b) también usan 94: cota.
\item Chapa vertical 80 × 200 × ½″ en los 22 apoyos (D-75), cara interior a 24,5 del eje (alma de la UPN), chapa láser.
\item Calce 20 × 180 × 6,35 de $-10{,}5$ a $+9{,}5$ del eje: a 15 de la cara interior de la chapa, con filete 5 a los dos lados.
\item Fijos: 2 M20×50 ISO 7412 10.9 pretensados a 50 sobre el asiento y a $\pm60$. Deslizantes (opción B): grapa ½″ 78×64 soldada al suplemento ¾″ 60,5×80 (2 filetes de 8), 1 M20×75 ISO 7412 10.9 pretensado vertical en $x=68$; chapa vertical lisa, sin agujero.
\item Cartelas G10 de 65×65×6,35 con despunte 10×10 y chaflán 32,5 (STEP, pieza 10.03.01.02): filetes de 55 contra el TS y el poste; cubrejuntas 50×150×6,35.
\end{itemize}
""" + DCL_APOYO + r"""

% =====================================================================
\section{Normas, método y lectura de las cláusulas}
% =====================================================================
Estática: rige AISC 360-22 LRFD (D-92, Fede 14/12), leída el 14/12 para esta revisión: A3.3, B4.2, E3, F1, F11, H3.1, J2.4 (t.J2.4, t.J2.5), J3.3, J3.5 (t.J3.4M), J3.7–J3.11 (t.J3.1M, t.J3.2), J4.1–J4.4, J10.2, J10.10, K2.3. Cargas, fatiga y control estático: ISO 5049-1:1994, releída el 10/12: §3.2.5, §4 (t.4), §5.1–§5.3 (t.5, t.6), §5.4.3 (t.7), §6.1 (t.10), §6.2 (t.11), §6.3.1 (t.12, t.13), §6.3.2, §7.1, §7.2.1–§7.2.4 (t.18) y §7.3 (t.21). Control lado a lado: CIRSOC 301-2018 (D-66) y Shigley, \textit{Diseño en ingeniería mecánica}, 9.ª ed. en español (D-63), capítulos 6 y 9 leídos el 10/12: ec.~(6-8), (6-18), (6-19) y t.6-2, (6-20), (6-25), (6-26), (6-46), (6-54); t.9-2 a t.9-5 y §9-7. Material: IRAM-IAS U 500-503:2012 t.1, F-24: $R_{p0,2}=235\MPa$ ($e\le16$), $R_m=340$–$470\MPa$ ($3\le e\le100$). Electrodo E70: Shigley t.9-3, $S_{ut}=482$, $S_y=393\MPa$.

\textbf{Cómo se usa Shigley.} Como control, con cargas de servicio (esfuerzo de RISA $\div\nu$) y factor de seguridad $n$: metal base $n=S_y/\sigma$; filetes $\tau=\sqrt{\tau'^2+\tau''^2}$ con las propiedades de la t.9-2 y $n=0{,}577\,S_y/\tau$; fatiga a vida infinita con $S_e=k_ak_bk_ck_dk_eS'_e$, superficie ``como sale de la forja'' (§9-7), $K_{fs}=2{,}0$ (t.9-5, «a tope en T, con esquinas agudas»: la unión chapa–asiento es una T; el 1,5 de «filete transversal, en la punta» daría menos, del lado inseguro) sobre $\sigma_a$ y $\sigma_m$, y Goodman modificado (6-46). La ISO es más severa en fatiga porque su caso K4 ya incluye la muesca, los defectos y las tensiones residuales de una soldadura de calidad normal; Shigley no.

% =====================================================================
\section{Chapa vertical}
% =====================================================================
""" + DCL_CHAPA + FIGS('fig_dce.pdf', 'DCE de la chapa vertical por unidad de $F_t$: corte y momento en la altura. El momento en el pie es $F_t\\,e_c$ con el empuje y $F_t\\,h_b$ con el retroceso.', 'dce') + r"""
\subsection{Estática (S11)}
Voladizo empotrado en el asiento, ancho $L=200$:
\[ \sigma=\frac{M}{W}=\frac{F_t\,e_c}{L\,t^2/6}\qquad\text{(ISO 5049-1 §5.3: } \sigma\,\nu\le R_{p0,2}\text{)} \]
""" + chk('S11bC', 'SH11bC') + r"""
""" + chk('S11A', 'SH11A') + r"""
Shigley (deslizante): """ + tx(SHp('SH11bC')['eq'], True) + r""".

\subsection{Fatiga (F6): ISO 5049-1 §7}
\begin{enumerate}[nosep]
\item \textbf{Cargas} (§7.1): caso I, $F_t\div1{,}5$, todos los LC del caso I de cada poste.
\item \textbf{Tensión} en el pie de los filetes, en los dos sentidos: $\sigma=F_t\,e_c/W$ (empuje) y $\sigma=F_t\,h_b/W$ (retroceso), $W=L\,t^2/6$.
\item \textbf{Relación} $\kappa=\sigma_{min}/\sigma_{max}$ (§7.2.2) del mismo poste.
\item \textbf{Clase} C (§7.2.1, más de $6\times10^5$ ciclos; D-60). \textbf{Caso constructivo} 452 de la t.18: doble filete que une piezas sometidas a flexión y corte, grupo K4.
\item \textbf{Admisible} $\sigma_D$ de la t.21 (tracción, Fe 360) para ese $\kappa$; verifica si $|\sigma_{max}|\le\sigma_D$.
\end{enumerate}
""" + chk('F6bC') + r"""
""" + chk('F6A') + r"""
Shigley (deslizante, vida infinita): """ + tx(sh6['eq'], True) + r""". Con Shigley la chapa tiene margen ($n_f>3$); con la ISO, no. Rige la ISO.

""" + FIGS('fig_t21.pdf', 'ISO 5049-1 t.21 (clase C, Fe 360), curvas K3 y K4 relevadas, con los puntos verificados: cada símbolo es la $|\\sigma_{max}|$ de servicio del poste que gobierna, y la línea punteada llega a su $\\sigma_D$.', 't21') + r"""

% =====================================================================
\section{Asiento}
% =====================================================================
""" + DCL_ASIENTO + r"""
El asiento y la chapa vertical forman una sección en L de 200 sobre el poste (soldada en los dos rincones). Con la combinación de cada verificación:
\begin{itemize}[nosep]
\item Voladizo de 60 a flexión vertical (S9): $\sigma=\dfrac{q\,l^2/2}{S_L}$, $q=F_v/180$, $l=60$.
\item Torsión de cada voladizo (S9c): $T=\dfrac{|M_y|}{200}\,60+q\,60\,e_v$, $\tau=\dfrac{T\,t}{J}$, $J=\dfrac{(b+h)\,t^3}{3}$.
\item Momento longitudinal (S9d), por equilibrio: el $M_z$ entra por el par de bulones a $\pm60$ ($F_b=|M_z|/120$) y cada fuerza carga un voladizo a 20 de la cara del poste: $\sigma=\dfrac{F_b\cdot20}{S_L}=\dfrac{|M_z|}{6\,S_L}$ (en el deslizante $M_z=0$).
\item Faja entre las paredes del poste (S9e): $\sigma=\dfrac{6\,q\,e_v\,(L_s-e_v)}{L_s\,t^2}$.
\item Flexión local de la pata horizontal (S9f): $\sigma=\dfrac{6\,q\,e_v}{t^2}$.
\item Interacción con la misma combinación (S9g): $\sigma_{cp}=\sqrt{\sigma^2+3\tau^2}\le R_{p0,2}$ (ISO §5.3).
\end{itemize}
""" + ''.join(f"{chk(i)}" for i in ('S9fbC', 'S9ebC', 'S9cbC', 'S9gbC', 'S9fA', 'S9gA')) + r"""

% =====================================================================
\section{Soldaduras de la cabeza}
% =====================================================================
\subsection{Filetes chapa vertical–asiento (S12, F5)}
ISO 5049-1 §6.1: la tensión en la garganta por el par $F_t\,\max(e_c,h_b)$ con brazo $z=t+w_{ext}/3+w_{int}/3$, más el corte $F_t/(L\,(a_{ext}+a_{int}))$, combinadas con el valor de comparación del §6.1 contra la t.10 (filete, Fe 360: 113 / 127 / 141 MPa en I / II / III).
""" + ''.join(f"{chk(i, s)}" for i, s in (('S12bC', 'SH12bC'), ('S12A', 'SH12A'))) + r"""
Shigley (t.9-2, patrón 3: dos líneas de 200 separadas $t$): """ + tx(SHp('SH12bC')['eq'], True) + r""".

""" + ''.join(f"{chk(i, s)}" for i, s in (('F5bC', 'SHF5bC'), ('F5A', 'SHF5A'))) + r"""

\subsection{Filete asiento–poste (S10, S10P, F12)}

\begin{figure}[H]\centering
\includegraphics[page=4,width=0.78\linewidth]{dcl-union-cinta-puente.pdf}
\caption{Filete asiento–poste del fijo (W6) en planta: contorno del poste 80×80 con el filete de 6 en todo el perímetro (D-69) y la distribución lineal de $\sigma_w$ por $M_y$ y $M_z$, más $N$.}\label{fig:w6}
\end{figure}
Grupo de líneas sobre el contorno del 80×80 (partes planas; en el fijo, 6 en todo el perímetro con las esquinas, D-69): $\sigma_w=\left(-\dfrac{N}{L_w}\pm\dfrac{M_y\,c}{I_w}\pm\dfrac{M_z\,c}{I_w}\right)\Big/a$, $\tau_w=\left(\dfrac{|V|}{L_w}+\dfrac{|T|\,r}{J_w}\right)\Big/a$; comparación $\sqrt{\sigma_w^2+2\tau_w^2}$ contra la t.10 (ISO §6.1).
""" + ''.join(f"{chk(i, s)}" for i, s in (('S10', 'SH10'), ('S10P', None), ('S10b', None), ('F12', None), ('F12b', None)) if i in K) + r"""
Shigley (t.9-2, patrón 6, rectángulo 80×80): """ + tx(SHp('SH10')['eq'], True) + r""".

% =====================================================================
\section{Deslizante adoptado: grapa abulonada (D-87)}
% =====================================================================
Adoptado por el responsable el 11/12 (D-87). La opción A (bulón 4.6 sin pretensar por chapa y alma, en colisa) no cumple ISO 5049-1 §6.2.2 ni CIRSOC 301 J.1.10(d) y J.3.1(b): recibe levantamiento y retroceso alternados con vibración (ver DESCARTES). La UPN se retiene con una grapa de ½″ (78×64) soldada con 2 filetes de 8 a un suplemento de ¾″ (60,5×80), apretados contra el asiento ½″ ampliado a 148×200 por 1 M20×75 ISO 7412 10.9 pretensado a 68 del eje del poste (30 al canto, 1,5\,$d$). Las tres piezas son de corte láser. Cada verificación usa la combinación de RISA (V19\_V2 o V19\_Roz) que la gobierna, con levantamiento, retroceso y fuerza a lo largo de esa misma combinación; en el bulón y el rozamiento, esfuerzo $\times\nu$ dividido por $\nu$ contra $N_a$ y $T_a$, como en S15. Supuestos e interpretaciones: S-U25 (la cinta toma el par del levantamiento excéntrico), S-U26 (juego ISO 7412 + 4775 + 7416; M20×75), S-U27 (UPN F-24), S-U28 (caras sin pintura), I-R6a e I-R6b (G3). En la figura, HOY es la opción A descartada.
\begin{figure}[H]\centering
\includegraphics[width=\linewidth]{grapa-union-cinta-puente.pdf}
\caption{HOY (bulón por el alma, sin pretensar) y PROPUESTA (grapa abulonada pretensada), corte transversal, formato plano.}\label{fig:grapa}
\end{figure}
""" + ''.join(chk(c_['id']) for c_ in GRP['checks']) + r"""

% =====================================================================
\section{Bulones}
% =====================================================================

\begin{figure}[H]\centering
\includegraphics[page=5,width=0.8\linewidth]{dcl-union-cinta-puente.pdf}
\caption{Bulones del fijo: chapa vertical de frente. Cada bulón toma $V_y/2$ a lo largo de la cinta y $M_z/120$ del par de la punta del poste (bulones a $\pm60$, a 50 del asiento).}\label{fig:bulones}
\end{figure}
\textbf{Fijo: 2 M20 10.9 pretensados a $\pm60$} (ISO 5049-1 §6.3.1, §6.3.2, t.12 y t.13). Al pie de la letra: fuerza transmisible por rozamiento $T_a=(F-N_a)\,\mu\,n/\nu_T$ con $F=0{,}7\,R_{p0,2}\,A_s$, $\mu=0{,}30$ (t.12, superficies limpias), $n=1$ plano, $\nu_T$ de la t.13 (1,4 / 1,25 / 1,1), y la tracción adicional admisible $N_a=0{,}12\,R_{p0,2}\,A_s/(\nu_a\,\varphi)$ con $\varphi=0{,}40$ (t.15, $l_g/d\approx1{,}4$: 12,7 + 7 del alma + 2 arandelas de 4, SUPUESTO S-U20). Se compara la fuerza de servicio por bulón $R/\nu$ con $T_a$ y $N/\nu$ con $N_a$. Fuerza por bulón: $R=\sqrt{(V_y/2)^2+(M_z/120)^2}$; tracción $N=|V_z|/2+|M_y|/(2\,h_b)$.
""" + chk('S15') + r"""

\textbf{Deslizante (opción B, D-87): 1 M20×75 ISO 7412 10.9 pretensado} en la grapa, a 68 del eje del poste y 30 del canto exterior (1,5\,$d$, Shigley §8-12; CIRSOC t.J.3.4 = 26 de control). Aprieta grapa ½″ + suplemento ¾″ + asiento ½″ con 2 arandelas ISO 7416 de 4 y tuerca ISO 4775 ($l=52{,}45$; sobresalen 4,55: Shigley t.8-7, ec.~8-14). Toma el levantamiento por palanca de la nariz (G2) y el retroceso de $F_t$ por rozamiento suplemento–asiento sin pintura (G3, ISO §6.3.1, $\mu=0{,}30$). La opción A (bulón 4.6 sin pretensar en colisa, D-76) quedó descartada: no cumple ISO 5049-1 §6.2.2 ni CIRSOC 301 J.1.10(d).
Verificaciones G2 y G3 en la sección de la grapa.

\textbf{Modos de la unión B: qué cubre esta revisión y qué queda abierto (normas §6.6 y §15.1):}
\begin{enumerate}[nosep]
\item Corte del bulón si desliza (G13), aplastamiento y desgarro de la grapa y del asiento (G14) y punzonado de la grapa bajo la arandela (G15): verificados con AISC 360-22 J3.7, J3.11 y J4.2.
\item Metal base de los filetes W10: AISC 360-22 J2.4 dice que no hace falta verificarlo en filetes. Mínimo de la t.J2.4 de AISC: 6 (chapa más delgada ½″ y más gruesa ¾″ caen en el mismo rango); el filete es de 8: cumple.
\item \textbf{Abierto:} barrido de rosca del M20 con la tuerca ISO 4775 (H 18). AISC A3.3 lo cubre con la tuerca ASTM A563 compatible; para la bulonería ISO falta leer ISO 898-2 o ISO 4775 (no están en la biblioteca). Depende de I-R6d.
\item Filetes: mínimo de la t.J2.4 de AISC con la chapa más delgada (6,35 → 3; ½″ → 5); todos los filetes (5, 6 y 8) cumplen. Máximo de J2.2b: no aplica, ningún filete va sobre un canto de chapa. Grapa: tracción y corte combinados (J3.8) no hacen falta, la tracción es 6,65 kN frente a 184 kN de capacidad (menos del 30 %, nota de J3.8).
\item \textbf{Abierto:} método de apriete del pretensado. AISC remite a la \emph{Specification for Structural Joints} (RCSC), no leída en la sesión; la ISO 5049-1 §6.3.1 pide apriete controlado.
\end{enumerate}

\textbf{Agujeros: tamaño, separación y distancias a borde} (CIRSOC 301-2018 J.3.2–J.3.5, leídas el 10/12; la ISO 5049-1 no las regula).
\begin{center}\small\begin{tabular}{@{}lllll@{}}\toprule
Agujero & Exigencia & Valor exigido & STEP 11/12 & Estado\\\midrule
Fijo, Ø22 (M20) & t.J.3.3, normal & 22 & 22 & \cumple\\
Fijo, separación & J.3.3, $3d$ & 60 & 120 & \cumple\\
Fijo, al borde superior & t.J.3.4, borde cortado térmicamente & 26 & 30 & \cumple\\
Fijo, a los extremos & t.J.3.4 & 26 & 40 & \cumple\\
Fijo, bordes a 1,5\,$d$ (Shigley §8-12, D-87) & $1{,}5\,d$ & 30 & 30 / 40 & \cumple\\
Deslizante B, Ø22 & t.J.3.3, normal & 22 & 22 & \cumple\\
Deslizante B, al canto exterior (grapa, suplemento, asiento) & D-87: $1{,}5\,d$ (Shigley §8-12); t.J.3.4 = 26 de control & 30 & 30 & \cumple\\
Deslizante B, hacia el ala (suplemento desde $x=37{,}5$) & ídem & 30 & 30,5 & \cumple\\
Deslizante B, a lo largo de la cinta (grapa 64 / suplemento 80) & ídem & 30 & 32 / 40 & \cumple\\
\bottomrule\end{tabular}\end{center}
Bordes cortados con láser (D-84). Rige 1,5\,$d$ = 30 en todos los bordes (D-87, Shigley §8-12); la CIRSOC 301 t.J.3.4 (26 con borde cortado térmicamente) queda como control y la ISO 5049-1 no da mínimo. Ya no hay agujeros ovalados: la opción B usa agujeros normales Ø22.


% =====================================================================
\section{Orden de módulos de la cinta}
% =====================================================================
La cinta real (STEP por módulo de F.~Allegri, 14/12; armado «CT MOVIL – REAL») tiene 1 módulo de 6 m, 2 de 3 m y 4 de 2 m, intercambiables. Se probaron todos los órdenes (105) con cada módulo derecho o girado, contra los 22 apoyos (z del puente: $\pm119$ y luego cada 2050, hasta $\pm$10\,369; la cinta va de $z=-9086$ a $+10\,914$, plana). Criterios: chapa de empalme (450 de largo, por fuera del alma) a $\ge325$ del eje del apoyo, para no tocar la chapa vertical (200); diagonales del bastidor sin tapar el bulón de la unión, que no se mueve (Fede 14/12); soportes de retorno fuera del asiento (se pueden correr).
\begin{center}\small\begin{tabular}{@{}ll@{}}\toprule
Orden adoptado, del tensor ($z=-9086$) al motriz & 2 – 2 – 6 (girado 180°) – 2 – 3 – 2 – 3\\
Empalme más cercano a un apoyo & 355 (mín. 325): ninguno toca la chapa vertical\\
Diagonales sobre el bulón & solo en +4219: pasa por encima de la cabeza, tapa 16 en planta; se aprieta la tuerca (abajo)\\
Soportes de retorno sobre el asiento & −4219 (correr 21 hacia el tensor), +6269 (145 hacia el motriz), +8319 (129 hacia el tensor)\\
\bottomrule\end{tabular}\end{center}
Scripts: \texttt{modulos/orden\_libre.py} (todos los órdenes), \texttt{modulos/retorno.py} (soportes de retorno) y el control sobre el armado real (14/12), que coincide.
% =====================================================================
\section{Poste, cartelas, cubrejuntas y TS}
% =====================================================================
""" + ''.join(f"{chk(i)}" for i in ('S1', 'S2', 'K1', 'K2', 'S3', 'S4', 'S4b', 'S5', 'S6', 'S7', 'S8', 'S8b', 'F1', 'F2', 'F3', 'F9', 'F11') if i in K) + r"""

% =====================================================================
\section{Sensibilidad y alternativas para F6}
% =====================================================================
La tensión de la chapa vertical es $\sigma\propto e/(b\,t^2)$ y el admisible de fatiga K4 clase C con $\kappa<0$ ronda los 30~MPa. La revisión independiente señaló dos datos que el cálculo no puede fijar y que mueven F6: \textbf{el ancho efectivo $b$} con que la chapa toma el retroceso, que entra por un solo bulón y su arandela (S-U17: el cálculo usa $b=200$; abriendo a 45° desde la arandela de 80 resulta $\approx180$, y desde la arandela del bulón $\approx137$), y \textbf{la posición del contacto} en el empuje (S-U11: repartido o en el borde superior, brazo 80). Con esta tabla el responsable eligió ½″ en los deslizantes (D-75): es la única opción que verifica en todo el rango, sin depender de S-U11 ni de S-U17.
""" + FIGS('fig_sens.pdf', 'Uso a fatiga F6 del deslizante según el largo (ancho efectivo) $L$ de la chapa vertical: 6,35 con el bulón a 50 (STEP 10/12) y a 45, descartadas, y ½″ (adoptada, D-75). Escalado de la tensión de calc.py con $\\sigma\\propto 1/(L\\,t^2)$ y $\\kappa$ de la misma combinación. La tabla siguiente agrega la posición del contacto y el bisel en K.', 'sens') + TABLA_SENS + r"""
\begin{enumerate}[nosep]
\item \textbf{Deslizante de ½″ (adoptada, D-75)}: verifica en todo el rango (peor """ + fm(max(r['U'] for r in D['SENS'] if r['caso'].startswith('½')), 2) + r"""). Es la única que cierra sin depender de S-U11 ni de S-U17.
\item \textbf{Bisel en K} (caso 352, K3; lámina de detalles): verifica con contacto repartido o con $b\ge180$; con $b=137$ y contacto en el borde da """ + fm(max(r['U'] for r in D['SENS'] if 'bisel' in r['caso']), 2) + r""". Depende de los dos supuestos.
\item Bajar el bulón a 45 o alargar la chapa a 220: descartadas. Con un solo bulón el ancho efectivo no crece con el largo, y el brazo no es el único término que gobierna.
\end{enumerate}

% =====================================================================
\section{Control del relevamiento de las curvas de fatiga}
% =====================================================================
Las curvas K3 y K4 de la t.21 que usa el cálculo (\texttt{curvas\_iso5049\_t20\_t21.json}, S-025) se cotejaron contra la página escaneada de la norma (biblioteca, página 36): grilla calibrada en $\sigma=0$ y 200~MPa y en $\kappa=-1,0,+1$, lectura por columnas de píxeles fuera de las líneas de grilla y de los rótulos (\texttt{\_relevar\_t21.py}).
""" + FIGS('fig_relev.pdf', 'Curvas usadas en el cálculo y puntos leídos del escaneo de la t.21.', 'relev') + r"""
"""

# ---------------------------------------------------------------- portada, tablas, supuestos
_EA = [i for i in FIJO + DESL if i in K and K[i]['tipo'] != 'fatiga' and K[i]['U'] and i in AI and i not in ('G6', 'S15g')]
csA = max(_EA, key=_dcr); UsA = _dcr(csA)
P = dict(titulo='Unión cinta–puente (apoyos de la cinta)',
         subtitulo='Opción B (D-87) · STEP UCP 11/12 y CT Movil real 14/12 · formato C (D-89) · RISA V19\\_V2 y V19\\_Roz · AISC 360-22 rige (D-92), ISO 5049-1 de control y en fatiga · BORRADOR: a verificar',
         titulo_corto='Unión cinta–puente', rev='6', fecha='14 de diciembre de 2026',
         norma_base='AISC 360-22 LRFD (rige la estática, D-92); ISO 5049-1:1994 (cargas, rige la fatiga)',
         normas_compl='ISO 5049-1 (control estático), CIRSOC 301-2018 y 302, code check de RISA y Shigley 9.ª ed. (control)',
         origen_cargas='RISA V19\\_V2 (7 corridas, 35 kN) y V19\\_Roz (rozamiento, 7 posiciones)',
         origen_geometria='STEP UCP – Fijo y UCP – Movil (11/12 14:31, canto a 98 por D-87) y CT MOVIL – REAL (14/12)',
         scripts='\\texttt{calc.py}, \\texttt{figuras.py} y \\texttt{build.py} (carpeta \\texttt{rev-6}; datos de \\texttt{calc.py} y \\texttt{grapa.py})',
         objeto=('Verificar la unión entre la cinta (UPN 140) y el puente (TS 80×80×6,35) en los 22 apoyos con la geometría final de los STEP del 10/12, '
                 'con las corridas finales de RISA (V19\\_V2) y con el rozamiento cinta–puente corrido en RISA (V19\\_Roz). '
                 'Cada pieza con su diagrama de cuerpo libre, la fórmula, la cláusula, los valores y el resultado por AISC 360-22 LRFD (rige, D-92), con la ISO 5049-1 de control y en fatiga.'),
         fuera_alcance='la cinta y su larguero (tercero); el control con IDEA StatiCa (licencia pendiente).',
         recomendacion=(f"Configuración adoptada (D-75, D-87): 20 deslizantes y 2 fijos (M306/M308, extremo H, sobre la testera), \\textbf{{chapa vertical 80×200 de ½″ en los 22; asiento ½″ 100×200 en los fijos y 148×200 en los deslizantes}}, calce 20×180×6,35 con doble filete, poste de 190,95, "
                        "en los deslizantes grapa ½″ 78×64 soldada al suplemento ¾″ 60,5×80 (2 filetes de 8) con 1 M20×75 ISO 7412 10.9 pretensado a 30 del canto (opción B, D-87; la opción A con bulón 4.6 sin pretensar queda descartada por ISO §6.2.2 y CIRSOC J.1.10(d)), y 2 M20×50 ISO 7412 10.9 pretensados en los fijos a 50 del asiento, con el alma de la UPN sin pintura (S-U28). Orden de módulos de la cinta: 2-2-6 (girado)-2-3-2-3 desde el tensor (§ Orden de módulos). "
                        f"Máximo estático AISC {fm(UsA, 2)} ({csA}); máximo ISO de control {fm(Us, 2)} ({cs['id']}{': regla de detalle, borde exactamente igual al mínimo adoptado' if cs['id'] == 'G6' else ''}), máximo a fatiga {fm(Uf, 2)} ({cf['id']}). "
                        "Fijar los 22 apoyos no conviene (corrida V19\\_V2\\_Fijo: el larguero de la cinta llega a 3,29). "
                        "\\textbf{{Estado: a verificar hasta la segunda revisión independiente}} (normas §15.1); supuestos de cálculo definidos por el responsable (D-77)."))
B = {}
B['CASOS'] = [fila('Deslizantes (20)', 'asiento 148×200 y chapa lisa 80×200 de ½″; calce 20×180×6,35; grapa ½″ 78×64 + suplemento ¾″ 60,5×80 soldados; 1 M20×75 10.9 pretensado (D-87)'),
              fila('Fijos (2, extremo H)', 'asiento 100×200 (el cálculo usa 94, lado seguro) y chapa 80×200 de ½″; calce 20×180; 2 M20×50 10.9 pretensados a ±60, a 50'),
              fila('Común', 'poste 80×80×6,35; cartelas G10 65×65 (despunte 10, chaflán 32,5) y cubrejuntas 50×150 del tubo 120')]
B['RESUMEN_PORTADA'] = [fila('Estática, AISC 360-22 (máximo)', pct(UsA), estado(UsA)), fila('Estática, ISO 5049-1 de control (máximo)', pct(Us), estado(Us)), fila('Fatiga (máximo, clase C)', pct(Uf), estado(Uf))]
B['REVISIONES'] = [fila('0–3', '5 al 9 de diciembre de 2026', 'Ver Rev. 4.'),
                   fila('4', '10 de diciembre de 2026', 'RISA V19\\_V2 y V19\\_Roz; opción C; 1 bulón en deslizantes (D-71); fijos de ½″ (D-72).'),
                   fila('5', P['fecha'], 'Geometría final de los STEP del 10/12 (asiento 94, chapa 80, calce 20×180 a 15 de la chapa, bulones a 50) con ½″ en los 22 apoyos y poste de 190,95 (D-75); bulón del deslizante sin pretensar (D-76). '
                        'Retroceso de $F_t$ por el bulón en la fatiga de la chapa vertical. W7 del fijo = 6. Control Shigley lado a lado. Curvas de fatiga cotejadas con el escaneo. Desarrollo completo con DCL y DCE.'),
                   fila('6', P['fecha'], 'Opción B adoptada (D-87): grapa soldada al suplemento con 1 M20 pretensado en los deslizantes; opción A a descartes. Bordes a 1,5\\,$d$; largos de bulón por Shigley (M20×75 y M20×50). Orden de módulos de la cinta con el STEP real. Formato C (D-89): resumen con DCR y una banda por chequeo. Los chequeos de la chapa vertical del deslizante con retroceso (S11b, S12b, F5b, F6b, F10b) quedan como cota: con B la chapa solo recibe el empuje.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§3.2.5; §4 t.4; §5.1–5.3 t.5–6; §5.4.3 t.7; §6.1 t.10; §6.2 t.11; §6.3 t.12–13; §7.1–7.3, t.18 y t.21 (clase C)', 'Rige'),
                     fila('CIRSOC 301-2018', 'F.1 ($\\phi_b=0{,}90$), F.11.1, t.J.2.5 ($\\phi=0{,}60$)', 'Control (D-66)'),
                     fila('AISC 360-22 LRFD', 'J2.4 (t.J2.4, t.J2.5), J3.4 (t.J3.4M), J3.7, J3.9, J3.10, J3.11, t.J3.1M, t.J3.2, J4.1–J4.4, J7, J10.2, J10.10, E3, F1, F11, H3.1, A3.3', 'Rige la estática de la unión (D-92)'),
                     fila('AISC 360 (code check de RISA)', 'cap. H', 'Postes (D-68)'),
                     fila('Shigley 9.ª ed.', 'cap. 6: (6-8), (6-18)–(6-20), (6-25), (6-26), (6-46), (6-54), t.6-2; cap. 9: t.9-2 a t.9-5, §9-7', 'Control (D-63)'),
                     fila('CIRSOC 302-2005', 'cap. 8', 'Pared del TS'),
                     fila('IRAM-IAS U 500-503:2012', 't.1: F-24, $R_{p0,2}=235$, $R_m=340$–$470\\MPa$', 'Material'),
                     fila('CIRSOC 301-2018', 'J.3.2–J.3.5, t.J.3.3–J.3.5; t.J.2.4 (filete mínimo); §A.3.2 (bulonería admitida)', 'Agujeros, bordes, filetes'),
                     fila('ISO 5049-1:1994 (bulones pretensados)', '§6.3.1–6.3.2, t.12–t.16; t.24 (corte en soldaduras, clase C)', 'Control estático; rige la fatiga'),
                     fila('Shigley 9.ª ed., cap. 8', '§8-3 y ec. 8-14 (largo de rosca), t.8-7 (largo del bulón), §8-12 (1,5\\,$d$ al borde)', 'Criterio (D-87)'),
                     fila('ISO 7412, ISO 4775, ISO 7416', 'bulón, tuerca y arandela 10.9 (vía CIRSOC 301 §A.3.2)', 'Producto (textos no leídos)'),
                     fila('IRAM-IAS U 500-509-2', 'UPN 140: ala con pendiente 8 \\%, $t_1=7{,}6$', 'Geometría de la cinta')]
B['INTERPRETACIONES'] = ['\\item Factores: esfuerzo $\\times\\nu$ contra $R_{p0,2}$ (equivale a $\\sigma\\le R_{p0,2}/\\nu$ del §5.3). — D-65, D-66.',
                         '\\item Bulones pretensados: §6.3.2 al pie de la letra ($T_a$ con $N_a$ y $\\nu_T$). — Norma.',
                         '\\item Bulón no calibrado del deslizante (§6.2.2, D-76): \\textbf{descartado} con la opción A; la opción B (D-87) usa un bulón 10.9 pretensado. — D-87.',
                         '\\item G3: toda la fuerza a lo largo de RISA a la grapa, aplicada en la nariz (I-R6a), e interacción lineal deslizamiento–giro con el radio medio del anillo bajo la arandela (I-R6b). — \\textbf{A confirmar por el responsable}.',
                         '\\item I-R6c: chapas en L y tensión combinada $\\sigma$–$\\tau$ (S9d, S9g): AISC 360-22 no da fórmula propia; se compara la tensión equivalente con $\\phi_b F_y$ (sin el 1,5 de F11). — \\textbf{A confirmar}.',
                         '\\item I-R6d: bulones ISO 7412 10.9 + tuerca ISO 4775 + arandelas ISO 7416 (CIRSOC 301 §A.3.2) tomados como Group 150 de AISC (la nota de la t.J3.1M equipara A490M con 1040 MPa). AISC A3.3 solo lista bulonería ASTM (F3125, A563, F436). Pretensado de cálculo $T_b=154$ kN (0,7·$R_{p0,2}$·$A_s$ del procedimiento ISO), menor que los 179 kN de la t.J3.1M. — \\textbf{A decidir por el responsable}.',
                         '\\item I-R6e: caras del TS (S6, S7). AISC 360-22 no trae tabla de chapa–tubo rectangular (cap. K2 solo cubre tubos redondos); J10.10 pide líneas de fluencia y punzonado. Se usa el $R_n$ de CIRSOC 302 §8.2 (b) y §8.1 (b)(2) con los $\\phi$ de AISC (J4.5, J10.2). — \\textbf{A confirmar}.',
                         '\\item I-R6f: clase A de AISC J3.9 ($\\mu=0{,}30$, \\emph{unpainted clean mill scale}) aplicada a las caras amoladas y cepilladas sin pintura (S-U28). Con $\\mu=0{,}20$ S15 daría 0,82. — \\textbf{A confirmar}.',
                         '\\item I-R6g: cartela G10 con $K=1{,}0$ (extremos soldados); con $K=1{,}2$ S8 da 0,25. — \\textbf{A confirmar}.',
                         '\\item Fatiga en clase C (§7.2.1). — D-60.',
                         '\\item Contacto UPN–chapa repartido (S-U11), peso en el centro del calce (S-U14), y ancho efectivo 200 (S-U17). — Definidos por el responsable (D-77, 10/12).',
                         '\\item Valor de comparación del §6.1: se usa $\\sqrt{\\sigma^2+2\\tau^2}\\le\\sigma_w$ en lugar de $\\sqrt{\\bar\\sigma^2+2\\tau^2}\\le\\sigma_a$ con $\\bar\\sigma=\\sigma\\,\\sigma_a/\\sigma_w$ (del lado seguro). — Criterio de esta memoria.',
                         '\\item Material con los datos de IRAM-IAS U 500-503 t.1 (F-24); las tablas de la ISO por grado se entran con la columna Fe 360 (mismo $R_{p0,2}=235$); el $R_m$ mínimo de F-24 (340) es menor que el de Fe 360 (360). — D-78 (Fede, 10/12).',
                         '\\item Rozamiento corrido en RISA en las 7 posiciones (V19\\_Roz), con la fuerza por poste de S-U21. — D-70.',
                         '\\item S6: $k_p$ con la tensión de la barra M42 en la misma corrida y LC que $F_c$ (bloque 9). — Resuelto (2.ª revisión).']
B['TABLA_DATOS'] = [fila('Acero (F-24)', '$R_{p0,2}=235$, $R_m\\ge340\\MPa$', 'IRAM-IAS U 500-503:2012 t.1'),
                    fila('Electrodo E70', '$S_{ut}=482$, $S_y=393\\MPa$; $F_{EXX}=480$', 'Shigley t.9-3; S-U09 cerrado'),
                    fila('Contacto UPN–chapa', f"$e_c={fm(geo['e_c'], 1)}$ sobre el asiento", 'de la cara del calce (6,35) al borde (80)'),
                    fila('Bulones', f"$h_b={fm(geo['h_b'], 0)}$ sobre el asiento", 'STEP 10/12'),
                    fila('Peso de la cinta, fijo / deslizante', f"$F_v={fm(D['Fv']['fijo']/1e3, 1)}$ / ${fm(D['Fv']['desl']/1e3, 1)}\\kN$ (×$\\nu$)", 'RISA V19\\_V2'),
                    fila('Empuje transversal, fijo / deslizante', f"$F_t={fm(D['Ft']['fijo']/1e3, 2)}$ / ${fm(D['Ft']['desl']/1e3, 2)}\\kN$ (×$\\nu$)", 'RISA V19\\_V2')]
def _fr(c_):
    shid = {'S11bC': 'SH11bC', 'S11A': 'SH11A', 'S12bC': 'SH12bC', 'S12A': 'SH12A', 'S10': 'SH10', 'F6bC': 'SHF6bC', 'F6A': 'SHF6A', 'F5bC': 'SHF5bC', 'F5A': 'SHF5A'}.get(c_['id'])
    return fila(f"{{\\footnotesize {c_['id']}}}", f"{{\\footnotesize {tx(c_['titulo'])}: ISO {pct(c_['U'])}" + (f"; Shigley $n={fm(SHp(shid)['n'], 1)}$" if shid else '') + "}",
                f"{{\\footnotesize {estado(c_['U'])}}}")
B['TABLA_RESUMEN'] = [_fr(c_) for c_ in sorted(REC, key=lambda c_: -c_['U'])]
B['PENDIENTES'] = ['\\item Interpretaciones I-R6a a I-R6g (G3, chapas en L, bulonería ISO como Group 150 de AISC y $T_b$, caras del TS, clase A de las caras amoladas, K de la cartela): decisión del responsable.',
                   '\\item Barrido de rosca del M20 con la tuerca ISO 4775 (H 18): abierto. Falta ISO 898-2 o ISO 4775 en la biblioteca (o la tuerca ASTM A563 si se pasa a bulonería ASTM).',
                   '\\item Método de apriete del pretensado: AISC remite a la \\emph{Specification for Structural Joints} (RCSC), no leída en la sesión.',
                   '\\item Torsión del TS (S5): $T_r/T_c = 0{,}32 > 0{,}20$, AISC H3.2 pide la interacción (H3-6) con P, M y V de la barra M42 en la misma combinación; falta ese reporte de RISA.',
                   '\\item Bloque de corte en el alma de la UPN de los fijos: falta la distancia de los agujeros al ala en el CAD.',
                   '\\item CAD de los deslizantes con el canto a 98 (asiento 148, suplemento 60,5, grapa 78) y fijos con M20×50.',
                   '\\item Correr en el CAD los 3 soportes de retorno sobre el asiento (−4219, +6269, +8319; § Orden de módulos).',
                   '\\item S-U21 (fuerza de rozamiento por poste): confirmación del responsable.',
                   '\\item Límite de flecha del puente y de la punta del redler: no definido en el registro (dato a pedir).',
                   '\\item Control con IDEA StatiCa del fijo cuando vuelva la licencia.',
                   '\\item Revisión del responsable (la revisión independiente del 14/12 está incorporada; quedan sus puntos abiertos de esta lista).']
B['SCRIPTS'] = ['\\item \\texttt{\\_genera\\_calc.py} y \\texttt{\\_shigley\\_block.py}: arman \\texttt{calc.py} de la Rev.~5 desde la Rev.~4 (cambios trazables).',
                '\\item \\texttt{calc.py}: todas las verificaciones (\\texttt{checks\\_v5.json}; con \\texttt{DATOS=V19\\_Roz}, \\texttt{checks\\_v5\\_roz.json}).',
                '\\item \\texttt{grapa.py}: verificaciones ISO de la grapa del deslizante B (\\texttt{grapa.json}).',
                '\\item \\texttt{aisc\\_union.py}: verificación AISC 360-22 que rige la estática (\\texttt{aisc.json}).',
                '\\item \\texttt{\\_relevar\\_t21.py}: control del relevamiento de la t.21. \\texttt{figuras.py}: figuras. \\texttt{build.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados', 'Hecho (RISA V19\\_V2 y V19\\_Roz; STEP 10/12)'),
                  fila('Cláusulas leídas en la sesión', 'Hecho: AISC 360-22 el 14/12; ISO 5049-1, Shigley 9.ª ed. e IRAM-IAS U 500-503 el 10/12. No leídas: RCSC, ISO 898-2, ISO 4775'),
                  fila('Unidades', 'Hecho'), fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho'),
                  fila('Revisión independiente', '14/12 (Rev.~6 con AISC): incorporada; quedan abiertos los puntos de Pendientes'), fila('Registro de supuestos', 'Actualizado; I-R6a a I-R6g a decidir por el responsable')]
SUP = [dict(id='I-R6a–g', dato='Interpretaciones de la Rev. 6 con AISC (G3, chapas en L, bulonería ISO como Group 150 y $T_b$, caras del TS, clase A, K de la cartela)', valor='ver Criterios', fuente='AISC 360-22, leída 14/12', impacto='G3, S6, S7, S8, S9d, S9g, S15', estado='a definir'),
       dict(id='S-025', dato='Curvas de fatiga t.21 (clase C)', valor='relevadas; K4 dif. ≤ 0,9 MPa, K3 ≤ 5,2', fuente='ISO 5049-1 t.21, cotejo 10/12', impacto='fatiga', estado='a verificar'),
       dict(id='S-U26', dato='Juego de bulonería y largos', valor='ISO 7412 10.9 + ISO 4775 (H 18) + 2 ISO 7416 (4); M20×75 deslizante, M20×50 fijo', fuente='CIRSOC 301 §A.3.2; Shigley t.8-7 y ec. 8-14 (D-87)', impacto='G2, G3, S15', estado='cerrado'),
       dict(id='S-U27', dato='Material de la UPN 140 de la cinta', valor='F-24 ($R_{p0,2}=235$)', fuente='Fede 11/12', impacto='G9, G11', estado='cerrado'),
       dict(id='S-U28', dato='Caras de rozamiento', valor='suplemento–asiento y alma de la UPN en los fijos sin pintura (amolar y cepillar 200×80, sellar después)', fuente='ISO 5049-1 §6.3.1 (Fede 11/12)', impacto='G3, S15', estado='cerrado'),
       dict(id='S-U19', dato='Equivalencia F-24 (IRAM) y Fe 360 (ISO 630) para las tablas de la ISO', valor='$R_{p0,2}=235$ en los dos ($e\\le16$)', fuente='IRAM-IAS U 500-503 t.1; D-78 (Fede)', impacto='todas', estado='cerrado'),
       dict(id='S-U20', dato='Largo de apriete de los bulones del fijo', valor='$l_g=27{,}7$ (12,7 + 7 + 2×4): $\\varphi=0{,}40$', fuente='arandelas de 4 mm (Fede, D-78)', impacto='S15', estado='cerrado'),
       dict(id='S-U01', dato='Casos constructivos de la t.18', valor='452 (K4) chapa y asiento–poste; 331, 342, 345 (K3)', fuente='t.18 leída el 10/12', impacto='fatiga', estado='a verificar'),
       dict(id='S-U04', dato='Carga del asiento', valor='uniforme en los 180 del calce', fuente='criterio', impacto='S9', estado='a verificar'),
       dict(id='S-U11', dato='Contacto UPN–chapa vertical', valor='repartido de 6,35 a 80', fuente='criterio; definido por el responsable (D-77)', impacto='S11, S12, F5, F6, F10', estado='cerrado'),
       dict(id='S-U12', dato='Reparto de $M_z$ entre voladizos', valor='por equilibrio: par de bulones a ±60, $M=|M_z|/6$', fuente='resuelto por equilibrio (Fede 10/12)', impacto='S9d, S9g', estado='cerrado'),
       dict(id='S-U14', dato='Posición del peso sobre el calce', valor='centro del calce: $e_v=31{,}35$ (½″, D-75)', fuente='STEP 10/12; definido por el responsable (D-77)', impacto='S9*', estado='cerrado'),
       dict(id='S-U21', dato='Fuerza de rozamiento del BLC 41 por poste', valor='$F=0{,}25\\,(N+|F_t|)$ con $N$ y $|F_t|$ máximos de servicio (LC 94–96) de cada posición, igual en todas las combinaciones del caso II', fuente='cargas\\_rozamiento.py; revisión independiente 10/12', impacto='S10, S15, S1, S4, S5 (fijo)', estado='cerrado (aceptado por Fede, 10/12)'),
       dict(id='S-U17', dato='Ancho efectivo de la chapa vertical para el retroceso (un bulón)', valor='200; con ½″ verifica aun con 137 (F6 0,53)', fuente='a definir por el responsable; definido por el responsable (D-77)', impacto='F5, F6, F10, S11, S12', estado='cerrado'),
       dict(id='S-U18', dato='Largo de los postes deslizantes en RISA', valor='197,3 en el modelo; 190,95 en el diseño (D-75)', fuente='insignificante (Fede, D-78)', impacto='esfuerzos de los postes', estado='cerrado'),
       dict(id='S-U02', dato='Corte en soldaduras, clase C, t.24', valor='56 / 65 MPa ($\\kappa=-1$)', fuente='lectura de la pág. 39', impacto='F3, F9', estado='a verificar'),
       dict(id='S-U03', dato='Sección del poste 80×80×6,35', valor='$r_{ext}=2t$', fuente='STEP', impacto='S1, S2, S7, F1, F2', estado='a verificar'),
       dict(id='S-U05', dato='Acero de los tubos (y de las chapas cortadas del tubo 120)', valor='$f_y\\ge235\\MPa$, equivalente a Fe 360 de la ISO', fuente='IRAM-IAS U 500-2592', impacto='todas', estado='a verificar'),
       dict(id='S-U08', dato='Esfuerzos de RISA con el método de análisis directo', valor='0,8\,EA y 0,8\,$\tau_b$\,EI', fuente='D-65', impacto='estáticas', estado='a verificar'),
       dict(id='S-U10', dato='Cara plana del tubo 120×120×6,35', valor='94,6 con $r_{ext}=½″$ (asiento 94)', fuente='dato de F. Allegri', impacto='asiento del deslizante', estado='cerrado')]

build(str(_H), 'memoria-union-cinta-puente-rev6', P, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP, extra_preamble=UNI + CAB)
print('AISC', UsA, csA, '| estática', Us, cs['id'], '| fatiga', Uf, cf['id'], '| fijo', uF, '| desl', uD, '| no verifican', [c_['id'] for c_ in NOV])
