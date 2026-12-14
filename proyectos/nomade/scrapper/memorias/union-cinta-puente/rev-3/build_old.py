"""Rev. 3 (9 dic 2026): clase C, sin rozamiento, chapa vertical ½″ en todos (κ real del fijo). Arma memoria_union_cinta_puente_rev0.tex con el preámbulo de la plantilla del proyecto
(claude/plantilla-memoria-calculo.tex) y los resultados de calc_u6_rev0.py (checks.json)."""
import json, subprocess, math as m
from pathlib import Path
HERE = Path(__file__).parent
D = json.load(open(HERE/"checks.json"))
C = {c["id"]: c for c in D["checks"]}

def fm(x, d=2):
    return f"{x:,.{d}f}".replace(",", "@").replace(".", "{,}").replace("@", "\\,")
def pct(u):
    s = f"{fm(u*100,0)}\\,\\%"
    return f"\\textcolor{{bad}}{{{s}}}" if u > 1 else (f"\\textcolor{{warn}}{{{s}}}" if u > 0.9 else s)
def est(u):
    return "\\cumple" if u <= 1 else "\\nocumple"

PRE = r"""\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\DeclareUnicodeCharacter{03BB}{\ensuremath{\lambda}}
\DeclareUnicodeCharacter{03BD}{\ensuremath{\nu}}
\DeclareUnicodeCharacter{03BA}{\ensuremath{\kappa}}
\DeclareUnicodeCharacter{03C3}{\ensuremath{\sigma}}
\DeclareUnicodeCharacter{03C4}{\ensuremath{\tau}}
\DeclareUnicodeCharacter{03BC}{\ensuremath{\mu}}
\DeclareUnicodeCharacter{03C6}{\ensuremath{\phi}}
\DeclareUnicodeCharacter{0394}{\ensuremath{\Delta}}
\DeclareUnicodeCharacter{03B2}{\ensuremath{\beta}}
\DeclareUnicodeCharacter{03B7}{\ensuremath{\eta}}
\DeclareUnicodeCharacter{2264}{\ensuremath{\le}}
\DeclareUnicodeCharacter{2265}{\ensuremath{\ge}}
\DeclareUnicodeCharacter{2248}{\ensuremath{\approx}}
\DeclareUnicodeCharacter{2192}{\ensuremath{\rightarrow}}
\DeclareUnicodeCharacter{2212}{\ensuremath{-}}
\DeclareUnicodeCharacter{2032}{\ensuremath{'}}
\DeclareUnicodeCharacter{2033}{\ensuremath{''}}
\DeclareUnicodeCharacter{00BD}{\ensuremath{\tfrac12}}
\DeclareUnicodeCharacter{2080}{\ensuremath{_0}}
\DeclareUnicodeCharacter{00D8}{\O}
\DeclareUnicodeCharacter{2009}{\,}
\usepackage[a4paper,margin=2.2cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{booktabs,tabularx,array,longtable}
\usepackage{xcolor}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,calc,patterns,decorations.pathmorphing,positioning}
\usepackage{pgfplots}
\pgfplotsset{compat=1.17}
\usepackage{caption}
\usepackage{float}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage[hidelinks]{hyperref}
\usepackage{titlesec}
\definecolor{acero}{HTML}{5B6670}
\definecolor{rueda}{HTML}{3D7FC4}
\definecolor{motor}{HTML}{D9772B}
\definecolor{union}{HTML}{8A63C9}
\definecolor{guia}{HTML}{2F9E7A}
\definecolor{ok}{HTML}{2C7A4B}
\definecolor{bad}{HTML}{B0372B}
\definecolor{warn}{HTML}{9A6200}
\definecolor{grua}{HTML}{E2A400}
\definecolor{nueva}{HTML}{D85A30}
\renewcommand{\figurename}{Figura}
\renewcommand{\tablename}{Tabla}
\renewcommand{\contentsname}{Índice}
\renewcommand{\today}{7~de~diciembre~de~2026}
\captionsetup{font=small,labelfont=bf}
\titleformat{\section}{\Large\bfseries}{\color{grua}\rule[-2pt]{4pt}{14pt}\hspace{6pt}\color{black}\thesection}{0.6em}{}
\setlength{\parskip}{4pt}\setlength{\parindent}{0pt}
\setlength{\headheight}{14pt}
\newcommand{\Rev}{1}
\pagestyle{fancy}\fancyhf{}
\lhead{\small Memoria de cálculo — Unión cinta–puente — Rev. \Rev}
\rhead{\small F. Allegri}
\cfoot{\small \thepage}
\newcommand{\cumple}{\textcolor{ok}{\textbf{Verifica}}}
\newcommand{\nocumple}{\textcolor{bad}{\textbf{No verifica}}}
\newcommand{\ejemplo}{\textcolor{warn}{\textsuperscript{(s)}}}
\newcommand{\kN}{\,\mathrm{kN}}
\newcommand{\mm}{\,\mathrm{mm}}
\newcommand{\MPa}{\,\mathrm{MPa}}
\tikzset{dim/.style={<->,>={Stealth[length=1.6mm]},thin},
         carga/.style={-{Stealth[length=2.6mm]},very thick,bad},
         pz/.style={draw=acero,fill=acero!18,line width=0.5pt},
         pn/.style={draw=nueva!80!black,fill=nueva!35,line width=0.5pt}}
"""

def check_block(c):
    eqs = "\\\\\n".join(c["eqs"])
    s = f"\\paragraph{{{c['id']} · {c['titulo']}}} \\textit{{{c['ref']}}}.\n"
    if c["nota"]:
        import re as _re
        n = c["nota"].replace("ν_T", "NUT").replace("ν_B", "NUB")
        n = _re.sub(r"([A-Za-z0-9]+(?:_[A-Za-z0-9]+)+\.py)", lambda mm: "\\texttt{" + mm.group(1).replace("_", "\\_") + "}", n)
        _G = {"σ": "\\sigma", "τ": "\\tau", "κ": "\\kappa", "ν": "\\nu"}
        n = _re.sub(r"([στκν])_([A-Za-z0-9]+)", lambda mm: f"${_G[mm.group(1)]}_{{{mm.group(2)}}}$", n)
        n = _re.sub(r"\b([A-Za-z])_([A-Za-z0-9]+)", lambda mm: f"${mm.group(1)}_{{{mm.group(2)}}}$", n)
        n = n.replace("NUT", "$\\nu_T$").replace("NUB", "$\\nu_B$")
        n = n.replace("×ν", "×$\\nu$").replace("ν_B", "$\\nu_B$")
        s += n.replace("%", "\\%").replace("≤", "$\\le$").replace("≥", "$\\ge$").replace("σ₀", "$\\sigma_0$").replace("$\\nu$_{T}$","$\\nu_T$").replace("ν$_{B}$","$\\nu_B$").replace("μ", "$\\mu$").replace("ℓ", "$\\ell$").replace("κ", "$\\kappa$") + "\n"
    s += "\\begin{gather*}\n" + eqs + "\n\\end{gather*}\n"
    if c["U"] > 0:
        s += f"\\(U=\\boxed{{{fm(c['U'],2)}}}\\) \\quad {est(c['U'])}\n"
    return s

stat = [c for c in D["checks"] if c["tipo"] == "estática"]
fat = [c for c in D["checks"] if c["tipo"] == "fatiga"]
_U = {c["id"]: c["U"] for c in fat}
grupos = []
for c in stat:
    if c["grupo"] not in grupos: grupos.append(c["grupo"])

# ---------------------------------------------------------------- esquema 2D: corte transversal (cero: cara del poste lado HEB, cara superior del TS)
s_ = 0.032   # cm por mm
def P(x, y): return f"({x*s_:.3f},{y*s_:.3f})"
esq = [r"\begin{tikzpicture}[font=\scriptsize]"]
# TS (corte, eje X a lo largo del TS: se ve de costado como faja de 80)
esq.append(rf"\draw[pz] {P(-230,-80)} rectangle {P(150,0)};")
esq.append(rf"\node[acero] at {P(-200,-40)} {{TS 80×80×6,35}};")
# poste
esq.append(rf"\draw[pz] {P(-80,0)} rectangle {P(0,165.3)}; \draw[acero,dashed] {P(-73.65,0)}--{P(-73.65,165.3)} {P(-6.35,0)}--{P(-6.35,165.3)};")
esq.append(rf"\node[acero,rotate=90] at {P(-40,85)} {{poste 80×80×6,35}};")
# cartelas
esq.append(rf"\draw[pz] {P(0,15)}--{P(15,0)}--{P(100,0)}--{P(100,10)}--{P(0,90)}--cycle;")
esq.append(rf"\draw[pz] {P(-80,15)}--{P(-95,0)}--{P(-180,0)}--{P(-180,10)}--{P(-80,90)}--cycle;")
esq.append(rf"\node at {P(45,25)} {{P3}}; \node at {P(-125,25)} {{P3}};")
# asiento
esq.append(rf"\draw[pz] {P(-80,165.3)} rectangle {P(10,178)}; \node at {P(-40,171.6)} {{P2a ½″}};")
# chapa vertical
esq.append(rf"\draw[pz] {P(-12.7,178)} rectangle {P(0,268)}; \node[rotate=90] at {P(-6.35,235)} {{P2b ½″}};")
# calces
esq.append(rf"\draw[fill=gray!40] {P(-73,178)} rectangle {P(-13.2,183)};")
# UPN 140 (cinta): alma vertical a 0,5 de la chapa, ala inferior sobre calces
ux = -13.2
esq.append(rf"\draw[draw=rueda,fill=rueda!15] {P(ux,183)}--{P(ux,323)}--{P(ux-60,323)}--{P(ux-60,313)}--{P(ux-7,313)}--{P(ux-7,193)}--{P(ux-60,193)}--{P(ux-60,183)}--cycle;")
esq.append(rf"\node[rueda] at {P(ux-40,250)} {{UPN 140 (cinta)}};")
# bulón
esq.append(rf"\draw[pn] {P(ux-30,222)} rectangle {P(16,232)}; \draw[pn] {P(0,215)} rectangle {P(8,239)};")
esq.append(rf"\node[nueva!70!black,right] at {P(18,227)} {{M20 + arandela-placa 8}};")
# cargas
esq.append(rf"\draw[carga] {P(-80,225.5)}--{P(-22,225.5)} node[pos=0,left]{{$F_t$}};")
esq.append(rf"\draw[carga] {P(-45,330)}--{P(-45,286)} node[pos=0,above]{{$F_v$}};")
# cotas (desde caras)
esq.append(rf"\draw[dim] {P(60,0)}--{P(60,165.3)} node[midway,right]{{165,3}};")
esq.append(rf"\draw[dim] {P(85,0)}--{P(85,178)} node[midway,right]{{178}};")
esq.append(rf"\draw[dim] {P(120,0)}--{P(120,225.5)} node[midway,right]{{$e_F=225{{,}}5$}};")
esq.append(rf"\draw[dim] {P(0,-95)}--{P(100,-95)} node[midway,below]{{100}};")
esq.append(rf"\draw[dim] {P(-80,-95)}--{P(0,-95)} node[midway,below]{{80}};")
esq.append(rf"\draw[dim] {P(30,178)}--{P(30,268)} node[midway,right]{{90}};")
esq.append(rf"\draw[thick,grua] {P(0,-20)}--{P(0,350)}; \node[grua!70!black,above] at {P(0,350)} {{cero: cara del poste lado HEB}};")
esq.append(r"\end{tikzpicture}")
ESQ1 = "\n".join(esq)

# ---------------------------------------------------------------- esquema 2D: costado, cubrejunta HOY vs PROPUESTA
def cost(x0, hc, titulo, col):
    L = [rf"\begin{{scope}}[xshift={x0}cm]",
         rf"\draw[pz] {P(-150,-80)} rectangle {P(150,0)}; \node[acero] at {P(-110,-40)} {{TS}};",
         rf"\draw[pz] {P(-40,0)} rectangle {P(40,165.3)};",
         rf"\draw[{col}] {P(-25,-60)} rectangle {P(25,hc)};",
         rf"\node at {P(0,hc/2-10)} {{P5}};",
         rf"\draw[dim] {P(60,0)}--{P(60,hc)} node[midway,right]{{{int(hc)}}};",
         rf"\draw[dim] {P(60,-60)}--{P(60,0)} node[midway,right]{{60}};",
         rf"\draw[dim] {P(-25,-95)}--{P(25,-95)} node[midway,below]{{50}};",
         rf"\draw[carga] {P(-120,225)}--{P(-45,225)} node[pos=0,above]{{$H$ (a 225)}};",
         rf"\node[font=\small\bfseries] at {P(0,275)} {{{titulo}}};",
         r"\end{scope}"]
    return "\n".join(L)
ESQ2 = "\\begin{tikzpicture}[font=\\scriptsize,scale=0.85]\n" + cost(0, 60, "HOY", "pz") + "\n" + cost(9.5, 90, "PROPUESTA", "pn") + "\n\\end{tikzpicture}"

# ---------------------------------------------------------------- gráfico de fatiga (t.21, clase C, Fe 360) con puntos
_CV = json.load(open(HERE/"curvas_iso5049_t20_t21.json"))
_PR = json.load(open(HERE/"postes_risa.json"))
UK4 = {g: max(x["U_K4"] for k, x in _PR.items() if k[-1] in "123" and (k.split("|")[0] in ("M306", "M308")) == (g == "fijo")) for g in ("fijo", "desl")}
def curve(key):
    return " ".join(f"({k:.2f},{v:.1f})" for k, v in zip(_CV["kappa"], _CV[key]))
import re
def _num(pat, txt):
    m_ = re.search(pat, txt)
    return float(m_.group(1).replace("{,}", ".")) if m_ else None
marks = []
for cid in ("F1", "F2", "F5", "F5b", "F6", "F6b", "F10", "F10b", "F11", "F12", "F12b"):
    e = C[cid]["eqs"][0]
    k = _num(r"\\kappa=(-?[0-9{},]+)", e)
    smax = _num(r"\\sigma_\{max\}=(-?[0-9{},]+)", e)
    if smax is None:
        k = k or 0.0; smax = _num(r"=([0-9{},]+)\\ \\text\{MPa", e)
    marks.append((cid, k, abs(smax)))
PLOT = [r"\begin{tikzpicture}\begin{axis}[width=13cm,height=7.5cm,xmin=-1,xmax=1,ymin=0,ymax=170,grid=both,grid style={gray!20},",
        r"xlabel={$\kappa=\sigma_{min}/\sigma_{max}$},ylabel={$|\sigma_{max}|$ [MPa]},legend pos=north west,legend style={font=\scriptsize},tick label style={font=\small}]",
        rf"\addplot[thick,union] coordinates {{{curve('C_t_K3')}}}; \addlegendentry{{K3, tracción}}",
        rf"\addplot[thick,rueda] coordinates {{{curve('C_t_K4')}}}; \addlegendentry{{K4, tracción}}",
        rf"\addplot[thick,dashed,union] coordinates {{{curve('C_c_K3')}}}; \addlegendentry{{K3, compresión}}",
        rf"\addplot[thick,dashed,rueda] coordinates {{{curve('C_c_K4')}}}; \addlegendentry{{K4, compresión}}"]
for cid, k, s in marks:
    col = "bad" if cid == "F6h" else "black"
    PLOT.append(rf"\addplot[only marks,mark=*,mark size=2pt,{col}] coordinates {{({k:.3f},{s:.1f})}}; \node[font=\scriptsize,anchor=south west,{col}] at (axis cs:{k:.3f},{s:.1f}) {{{cid}}};")
PLOT.append(r"\end{axis}\end{tikzpicture}")
PLOT = "\n".join(PLOT)

# ---------------------------------------------------------------- tablas
res = []
for c in D["checks"]:
    if c["U"] == 0: continue
    res.append(f"{c['id']} & {c['titulo']} & {c['ref']} & {pct(c['U'])}{' ('+fm(c['U'],3)+')' if 0.995<c['U']<1.01 else ''} & {est(c['U'])}\\\\")
RES = "\n".join(res)

body = r"""
\begin{document}
\begin{titlepage}\centering
\vspace*{2.5cm}
{\color{grua}\rule{\linewidth}{3pt}}\\[10pt]
{\Huge\bfseries Memoria de cálculo}\\[6pt]
{\LARGE Unión cinta–puente (apoyos de la cinta)}\\[4pt]
{\large Puente de la cinta de arena con carro redler · opción R2}\\[8pt]
{\color{grua}\rule{\linewidth}{3pt}}\\[1.5cm]
\begin{tabular}{rl}
Norma base & ISO 5049-1:1994 (método de tensiones admisibles)\\
Complementarias & CIDECT 3 (ed.\ española), IRAM-IAS U 500-503:2012, AISC 360-22 (J3.2)\\
Cargas & RISA-3D, corrida del 30/11/2026 (envolvente ×$\nu$)\\
Elaboró & Federico Allegri\\
Revisión & 1 — 7~de~diciembre~de~2026\\
\end{tabular}
\vfill
\begin{minipage}{0.88\linewidth}\small
\textcolor{warn}{\textbf{CONTIENE UN DATO A VERIFICAR}} (S19-1, nivel de cargas de fatiga) y un punto para IDEA (excentricidad de la cubrejunta). Resultado: la unión verifica con cubrejunta 50\,×\,150, asiento y chapa vertical ½″, bulón M20×60 y contacto alma--chapa repartido.
\end{minipage}
\end{titlepage}
\tableofcontents
\newpage

\section{Objeto, alcance y cambios}
Esta memoria verifica la unión entre la cinta (UPN 140) y el puente (TS 80×80×6,35) en los 22 apoyos: 20 deslizantes y 2 fijos en la punta del puente (RISA $x=-10\,313$). Cubre las piezas nuevas, sus soldaduras, los bulones y los efectos locales en lo existente: cara y pared del TS, y alma de la UPN de la cinta. Las cargas de interfaz son las de RISA; no se recalcula el puente.

\textbf{Cambios de la Rev.\ 1 respecto de la Rev.\ 0}
\begin{enumerate}[leftmargin=1.4em,itemsep=1pt]
\item Cubrejunta 50\,×\,150 adoptada en los 22 apoyos (decisión de F.\ Allegri, 07/12). Diagonal y poste 50×50 descartados.
\item Contacto alma--chapa vertical repartido en 214\,×\,85 (criterio de F.\ Allegri: chapa y alma planas). Se eliminan las cotas de contacto concentrado.
\item Nueva F10: fatiga del asiento en el pie de los filetes de la chapa vertical.
\item S6 con la tensión real del TS: $\sigma_0=-106{,}2\MPa$ (máximo de todas las transversales 80×80, memoria del puente ISO 5049 Rev.\ 0). $f(n)<1$: se aplica la tabla 12 de CIDECT 3 tal cual; desaparece la interpretación I19-1.
\item Cerrados por F.\ Allegri (07/12): acero de tubos, acero y agujeros de la UPN de la cinta, arandela-placa de 8 mm.
\item Correcciones de la revisión independiente de la Rev.\ 0 (detalle 452 en F6, brazo 80 en cubrejuntas, corte de $H$ en frentes, peso del fijo en el asiento, $\tau_D=84$, F9).
\end{enumerate}

\section{Normas y documentos de referencia}
\begin{table}[H]\centering\small
\begin{tabularx}{\linewidth}{@{}>{\bfseries}p{3.4cm}X>{\raggedright\arraybackslash}p{3.2cm}@{}}
\toprule
Norma & Uso en esta memoria & Estado\\\midrule
ISO 5049-1:1994 & §5.3 y t.6 (admisibles), §5.4 y t.7–8 (pandeo), §6.1 y t.9–10 (soldaduras), §6.2 y t.11 (bulones), §6.3 y t.12–14 (HSFG), §7, t.18, t.20, t.23 (fatiga) & Leída en la sesión (PDF del proyecto)\\
IRAM-IAS U 500-503:2012 & t.1: F-24, $R_e=235\MPa$ ($e\le16$), $R_m$ 340–510 & Leída (PDF del proyecto)\\
CIDECT 3 (ed.\ española) & t.3 y t.12: uniones de placa y T sobre RHS & Leída (imagen de página, Drive)\\
AISC 360-22 & J3.2: espesor de arandela-placa sobre ovalado largo ($\ge5/16''$) & Fuente secundaria (S19-4)\\
CIRSOC 304 & t.6.1: socavación $\le0{,}25$ en filetes K3 (nota de planos) & Nota de planos\\
\bottomrule
\end{tabularx}
\end{table}
\textbf{Método.} Cargas de la envolvente RISA ya multiplicadas por $\nu$ (1{,}5 / 1{,}33 / 1{,}2 según caso I/II/III), comparadas con $R_p=235\MPa$. Es equivalente a $\sigma\le\sigma_a=R_p/\nu$ de §5.3. Para filetes se usa el menor de $\sigma_{w}\cdot\nu$ de la tabla 10 (Fe 360): $\min(113\cdot1{,}5;\,127\cdot1{,}33;\,141\cdot1{,}2)=""" + fm(D["w_lim"],1) + r"""\MPa$. Para el bulón sin pretensar se usa la fila 5.6 de la tabla 11 como cota inferior (10.9 no está tabulado): $\tau\le""" + fm(D["b_tau"],1) + r"""\MPa$.

\section{Datos de entrada}
\begin{table}[H]\centering\footnotesize
\begin{tabularx}{\linewidth}{@{}p{5.6cm}>{\raggedleft\arraybackslash}p{4.0cm}X@{}}
\toprule
Magnitud & Valor & Origen\\\midrule
Acero de chapas (F-24) & $R_p=235\MPa$ & IRAM-IAS U 500-503 t.1\\
Acero de tubos 80×80 y 120×120 & $\ge235\MPa$\ejemplo & S19-2\\
Poste 80×80×6,35 & $A=1769$, $I=1{,}550\cdot10^6$, $S=38\,750$ & Numérico, $r=2t$ (S18-1)\\
UPN 140 (cinta) & $h=140$, $b=60$, $t_w=7$ & STEP FLB Rev.\ L (corte en $x=3000$)\\
Alturas sobre la cara del TS & poste 165,3; asiento 178; ala 183 & STEP 10.03 + CAD de la unión\\
Peso de la cinta, deslizante / fijo & $F_v=16{,}8$ / $27{,}2\kN$ & RISA (envolvente / Excel por posición)\\
Empuje transversal & $F_t=10{,}9\kN$ a $e_F=225{,}5$ & RISA\\
Levantamiento (deslizantes) & $5{,}7\kN$ (cota) / $1{,}1\kN$ & RISA (envolvente vieja / Excel)\\
Rozamiento, deslizante / fijo & $H=8{,}3$ / $17{,}1\kN$ a $e_H=225$ & $\mu=0{,}30$ (ISO t.12), Rev.\ 6\\
Servicio (fatiga) & ×$\nu$/1,5\ejemplo & S19-1\\
\bottomrule
\end{tabularx}
\end{table}

\begin{figure}[H]\centering
""" + ESQ1 + r"""
\caption{Corte transversal del apoyo (esquemático, cotas en mm desde la cara superior del TS y la cara del poste lado HEB). Gris: piezas de la unión; azul: cinta; naranja: bulón y arandela-placa.}
\end{figure}

\section{Verificación estática}
""" + "\n".join(
    f"\\subsection{{{g}}}\n" + "\n".join(check_block(c) for c in stat if c["grupo"] == g) for g in grupos) + r"""

\section{Verificación a fatiga}
\textbf{Clase C} (ISO 5049-1 §7.2.1, leída: más de $6\cdot10^5$ ciclos). La cláusula asigna la clase por la cantidad de ciclos que ve cada barra \emph{y cada unión}. Esta unión ve la barrida del carro y los movimientos del puente, igual que las barras (fatiga de barras Rev.~9: $\approx7{,}3\cdot10^5$); clase confirmada por F.~Allegri el 09/12/2026. Fuerzas de caso I sin mayorar (§7.1): las combinaciones de RISA traen $\nu=1{,}5$ en el caso I; la carga de fatiga es caso I / 1,5. \textbf{Sin rozamiento} cinta–puente: RISA no lo modela y, por decisión del responsable (09/12), no se suma a mano; queda pendiente en el apoyo fijo.

\textbf{Curvas.} Tabla 21 (Fe 360, clase C; la tabla 20 es la clase B), lectura digital de la memoria de fatiga de barras Rev.~9 (supuesto S-025): $\sigma_D(\kappa=-1)=""" + fm(_CV["C_t_K3"][0],1) + r"""\MPa$ (K3) y $""" + fm(_CV["C_t_K4"][0],1) + r"""\MPa$ (K4); entre puntos, interpolación lineal. Tabla 24 (corte, clase C, Fe 360), leída en la sesión sobre la página 39 del PDF: soldaduras $\tau_D(-1)\approx58\MPa$ y metal base $\approx67\MPa$; se adoptan 56 y 65 (lectura menos 3\,\%). Casos constructivos de la tabla 18: 345 y 342 (K3, \textbf{solo con filete de calidad especial}), 452 (K4).\par\textbf{Sensibilidad a la calidad del filete.} Con filetes de calidad estándar en las cubrejuntas (caso 449, K4) con las mismas tensiones de RISA el uso pasa a F1 = """ + fm(UK4["fijo"],2) + r""" y F2 = """ + fm(UK4["desl"],2) + r""" (postes\_risa.py, K4). La calidad especial sigue en planos como nota (CIRSOC 304 t.6.1).\par\textbf{Chapa vertical del fijo.} En la Rev.~3 preliminar se tomó $\kappa=0$ (de 0 al máximo) y la chapa de ½″ daba 1,18; por eso se propuso 5/8″. Con RISA la fuerza transversal del fijo en caso I no se invierte ni baja a cero (\texttt{iface\_fijo.py}): con el rango real ($\kappa\approx0{,}77$) la chapa de ½″ verifica (F6) y el refuerzo no hace falta. Supuesto: el mínimo del ciclo es el de las combinaciones de caso I de RISA (S-U07).\par\textbf{Cubrejuntas.} Con las tensiones de RISA en las estaciones 1 a 3 del poste (F1, F2) el pie del fin de la cubrejunta verifica con la cubrejunta actual (50×120, 60 sobre el poste): la PROPUESTA de la Rev.~2 (50×150) ya no hace falta y la pieza queda como está en producción.\par\textbf{Filete asiento–poste (F12).} El caso constructivo de la tabla 18 para este filete no se leyó en la sesión: se adopta K4, el más severo de los filetes (SUPUESTO S-U01, a confirmar).

\begin{figure}[H]\centering
""" + PLOT + r"""
\caption{Tabla 21 (clase C, Fe 360): $\sigma_D$ en tracción (llena) y compresión (trazos), con los puntos verificados en valor absoluto.}
\end{figure}

""" + "\n".join(check_block(c) for c in fat) + r"""



\section{Resumen de resultados}
{\footnotesize
\begin{longtable}{@{}lp{5.6cm}p{4.4cm}rl@{}}
\toprule
ID & Verificación & Norma & Uso & Estado\\\midrule
""" + RES + r"""
\bottomrule
\end{longtable}}

\section{Registro de supuestos y pendientes}\label{sec:sup}
{\footnotesize
\begin{longtable}{@{}p{1.1cm}p{3.6cm}p{3.2cm}p{4.2cm}p{2.2cm}@{}}
\toprule
ID & Dato & Valor adoptado & Impacto & Estado\\\midrule
S15-3 & Tipo de LC & 8--68 I--III, 69--93 VU, 94--96 S1/S3/S4 & Lista LC de RISA (Drive, Datos RISA) & Cerrado\\
S18-1 & Radio de esquina de los tubos & $r_{ext}=2t$ (ASTM A500), definido por F.\ Allegri & Propiedades del poste & Cerrado\\
S18-2 & Carga del ala sobre el asiento & Uniforme en 180 (decisión de contacto repartido) & S9 & Cerrado\\
S19-1 & Fuerzas de caso I para fatiga & Envolvente ×$\nu$ / 1,5 & F1--F10: si la envolvente la gobierna el caso II o III queda del lado inseguro & \textbf{A verificar con el export de RISA}\\
S19-2/4/5 & Acero de tubos y de la UPN, agujeros, arandela-placa & F-24 / aceptado / 8 mm & --- & Cerrado (F.\ Allegri)\\
S19-3 & Tensión del TS bajo el poste & $\sigma_0=-106{,}2\MPa$ (cota) & S6 & Cerrado (memoria del puente)\\
S15-1/2 & Postes de la junta central y ejes del saliente & --- & Solo el levantamiento (S13, S14 con cota 5,7 kN) & \textbf{A verificar con el export de RISA}\\
I18-1 & ISO §6.2.2 & Bulón deslizante sin pretensar: sin carga cíclica & S13, F8 & Aprobada 04/12\\
\bottomrule
\end{longtable}}

\textbf{Pendientes antes de emitir}
\begin{enumerate}[leftmargin=1.4em]
\item Export de RISA (sin correr): fuerzas de postes y salientes de los 22 apoyos por LC, para S19-1 y S15-1/2.
\item IDEA StatiCa: excentricidad de la cubrejunta de un solo lado (ISO t.18 caso 345) y tensión en su extremo.
\item Notas de plano: filete de calidad especial en los K3; caras de rozamiento del par fijo sin pintura.
\item Revisión independiente de esta revisión.
\end{enumerate}
\end{document}
"""
(HERE/"_old.tex").write_text(PRE + body, encoding="utf-8")
raise SystemExit
for _ in range(2):
    r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "memoria_union_cinta_puente_rev0.tex"], cwd=HERE, capture_output=True)
print(r.returncode)
