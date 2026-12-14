"""Propuesta de formato de memoria, iteración B (13/12/2026): cartela G8 del nudo A.

Formato: la plantilla de la oficina (plantillas/plantilla_memoria.tex, su preámbulo
tal cual) más la anatomía de los reportes de CalcBook: hoja de resumen con datos
por pieza al lado del esquema, diagrama de fuerzas en las interfaces, cabecera
de cada verificación con demanda, capacidad y uso, y cada paso con su pictograma
(la pieza o el área que se calcula, resaltada) y la referencia debajo.

Contenido: nudo A de la rama claude/project-thread-mct6xt (verif_A.py,
resultados.json, Rev. 0 del 9 dic), con las resistencias pasadas a AISC 360-22
(decisión de Fede del 13 dic). Las cláusulas citadas se leyeron en esta sesión
(J2.4, tabla J2.5, J4.1, J4.4, J4.5, E3 y DG 29 para el ancho de Whitmore).
Es un estudio de formato: no reemplaza a la memoria del nudo A.

Uso: python3 g8.py  (escribe y compila memoria-G8-formatoB.tex en ./salida)
"""
import math, os, subprocess
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[2]
PLANTILLA = REPO / "plantillas" / "plantilla_memoria.tex"
SAL = AQUI / "salida"


def fm(x, d=1):
    s = f"{x:,.{d}f}".replace(",", "\u2009").replace(".", "{,}")
    return s.replace("\u2009", "\\,")


def pc(u):
    return fm(100 * u, 0) + "\\,\\%"


# ------------------------------------------------------------------ datos (STEP 7 dic y verif_A.py)
E, Fy, Fu, FEXX = 200000.0, 235.0, 370.0, 480.0           # MPa; Fu y FEXX: supuestos S-B2 y S-12
t, LG, HG = 6.35, 186.33, 144.47                           # cartela G8 1/4"
bP, tP, Lov, th = 80.0, 6.35, 80.0, 43.6                    # Pratt 80x80x6,35, solape, ángulo
bC, tC, BCh, tCh = 50.0, 4.8, 120.0, 6.35                   # columna y cordón
h_w = 6.0; a_w = 0.707 * h_w                               # filete (supuesto S-B1)
K, Lfree = 1.2, 77.0                                       # interpretación I-B2
nu = 1.5                                                   # caso I (ISO 5049-1)
# estados que gobiernan (resultados.json del nudo A)
Nt = dict(N=89.29310899503946, est="DER40 · LC 8 · caso I · nudo N15 · barra M266")
Nc = dict(N=91.15115132021097, est="IZC27,5 · LC 11 · caso I · nudo N18 · barra M455")
sig_w, tau_w = -31.724228800898167, 25.684450615917363     # filete G8, IZC27,5 LC 11 N18
iso_w = 0.2281875104089662                                 # control ISO 5049-1 del filete (Rev. 0)

# ------------------------------------------------------------------ cálculo
bW = (bP - tP) + 2 * Lov * math.tan(math.radians(30))
Aw = bW * t
Rn_ty = Fy * Aw / 1000; phiR_ty = 0.90 * Rn_ty
r = t / math.sqrt(12); Lc = K * Lfree; esb = Lc / r
Fe = math.pi**2 * E / esb**2
Fn = 0.658**(Fy / Fe) * Fy if esb <= 4.71 * math.sqrt(E / Fy) else 0.877 * Fe
Pn = Fn * Aw / 1000; phiPn = 0.90 * Pn
Agv = 2 * Lov * t; Anv = Agv; Ant = (bP - tP) * t
bs1 = (0.6 * Fu * Anv + Fu * Ant) / 1000; bs2 = (0.6 * Fy * Agv + Fu * Ant) / 1000
Rn_bs = min(bs1, bs2); phiR_bs = 0.75 * Rn_bs
fw = math.hypot(sig_w, tau_w); Fnw = 0.60 * FEXX; phiFnw = 0.75 * Fnw
assert abs(bW - 166.026) < 1e-2 and abs(phiR_ty - 222.98) < 0.05 and abs(phiR_bs - 237.22) < 0.05

# fuerzas en las interfaces: grupo de soldaduras en L, método elástico, en el plano del nudo
u = np.array([math.cos(math.radians(th)), math.sin(math.radians(th))])
Fg = -Nc["N"] * u                          # Pratt comprimida empuja la cartela hacia el nudo
x0, y0, x1, y1 = bC / 2, BCh / 2, bC / 2 + LG, BCh / 2 + HG
A = 2 * a_w * (LG + HG)
C = 2 * a_w * (LG * np.array([(x0 + x1) / 2, y0]) + HG * np.array([x0, (y0 + y1) / 2])) / A
Jp = 2 * a_w * (LG * (y0 - C[1])**2 + LG**3 / 12 + LG * ((x0 + x1) / 2 - C[0])**2
                + HG**3 / 12 + HG * ((y0 + y1) / 2 - C[1])**2 + HG * (x0 - C[0])**2)
M = (-C[0]) * Fg[1] - (-C[1]) * Fg[0]
e = abs(-C[0] * u[1] + C[1] * u[0])
def resultante(P, s):
    q = (Fg / A + M / Jp * np.c_[-(P - C)[:, 1], (P - C)[:, 0]]) * 2 * a_w
    return np.trapezoid(q, s, axis=0)
s1 = np.linspace(x0, x1, 4001); R1 = resultante(np.c_[s1, np.full_like(s1, y0)], s1)
s2 = np.linspace(y0, y1, 4001); R2 = resultante(np.c_[np.full_like(s2, x0), s2], s2)
assert np.allclose(R1 + R2, Fg, atol=1e-3)
Hb, Vb, Hc, Vc = abs(R1[0]), abs(R1[1]), abs(R2[0]), abs(R2[1])

chk = [  # título, demanda, capacidad, unidad, estado, resistencia nominal (para FS)
    ("Whitmore: fluencia", Nt["N"], phiR_ty, "kN", Nt["est"], Rn_ty),
    ("Whitmore: pandeo", Nc["N"], phiPn, "kN", Nc["est"], Pn),
    ("Bloque de corte", Nt["N"], phiR_bs, "kN", Nt["est"], Rn_bs),
    ("Filetes cartela (grupo en L)", fw, phiFnw, "MPa", Nc["est"], Fnw),
]
gob = max(range(len(chk)), key=lambda i: chk[i][1] / chk[i][2])

# ------------------------------------------------------------------ dibujo
UNIT = 0.0125  # cm por mm en los pictogramas
def base(esc, cotas=False, extra="", clip=None):
    """Nudo en alzado: cordón, columna, cartela G8 y Pratt. Coordenadas en mm, origen en el punto de trabajo."""
    sP0, sP1 = 163.9, 330.0
    n = np.array([-u[1], u[0]])
    p = lambda s, k: "({:.1f},{:.1f})".format(*(s * u + k * n))
    pr = [p(sP0, -40), p(sP1, -40), p(sP1, 40), p(sP0, 40)]
    g = []
    g.append(rf"\begin{{tikzpicture}}[x={esc}cm,y={esc}cm,font=\scriptsize]")
    if clip: g.append(rf"\clip {clip};")
    g.append(r"\fill[acero!12] (-90,-60) rectangle (300,60); \draw[acero,thick] (-90,60) -- (300,60) (-90,-60) -- (300,-60);")
    g.append(r"\fill[acero!12] (-25,60) rectangle (25,290); \draw[acero,thick] (-25,60) -- (-25,290) (25,60) -- (25,290);")
    g.append(rf"\filldraw[fill=nueva!22,draw=nueva!80!black,thick] ({x0},{y0}) rectangle ({x1:.1f},{y1:.1f});")
    g.append(r"\filldraw[fill=union!35,fill opacity=0.55,draw=union!70!black,thick] " + " -- ".join(pr) + " -- cycle;")
    g.append(rf"\draw[dash dot,thin,black!60] (-60,{-60*u[1]/u[0]:.1f}) -- {p(360,0)};")
    g.append(r"\draw[dash dot,thin,black!60] (-90,0) -- (300,0) (0,-60) -- (0,300);")
    g.append(r"\fill (0,0) circle (4.5);")
    if cotas:
        g.append(rf"\draw[dim] ({x0},{y0+12}) -- ({x1:.1f},{y0+12}) node[pos=0.3,above] {{$L^{{G8}}={fm(LG,1)}$}};")
        g.append(rf"\draw[dim] ({x1+16:.1f},{y0}) -- ({x1+16:.1f},{y1:.1f}) node[midway,right] {{$H^{{G8}}={fm(HG,1)}$}};")
        g.append(rf"\draw[thin] (70,0) arc (0:{th}:70) node[pos=0.55,right] {{$\theta^{{PR}}={fm(th,1)}^\circ$}};")
        g.append(r"\node[anchor=north east] at (-4,-4) {P.T.};")
        g.append(r"\node[rotate=90,anchor=south] at (-27,220) {columna $50\times50\times4{,}8$};")
        g.append(r"\node at (215,-30) {cordón $120\times120\times6{,}35$};")
        g.append(rf"\node[union!60!black,anchor=south west] at {p(330,-30)} {{Pratt $80\times80\times6{{,}}35$}};")
        g.append(r"\node[nueva!70!black] at (70,120) {\textbf{G8}};")
    g.append(extra)
    g.append(r"\end{tikzpicture}")
    return "\n".join(g)

n_ = np.array([-u[1], u[0]]); P = lambda s, k: "({:.1f},{:.1f})".format(*(s * u + k * n_))
sW = 163.9; sE = sW + Lov
ico_whit = (rf"\draw[bad,very thick] {P(sW,-bW/2)} -- {P(sW,bW/2)};"
            rf"\draw[bad,thin,dashed] {P(sE,-(bP-tP)/2)} -- {P(sW,-bW/2)} {P(sE,(bP-tP)/2)} -- {P(sW,bW/2)};"
            rf"\node[bad,anchor=north] at {P(sW+5,-bW/2-6)} {{$b_W$}};")
ico_bloque = (rf"\draw[bad,very thick] {P(sE,-(bP-tP)/2)} -- {P(sW,-(bP-tP)/2)} -- {P(sW,(bP-tP)/2)} -- {P(sE,(bP-tP)/2)};"
              rf"\node[bad,anchor=east] at {P(sW-4,0)} {{$A_{{nt}}$}}; \node[bad,anchor=south west] at {P(sE-20,(bP-tP)/2+4)} {{$A_{{gv}}$}};")
ico_lpandeo = (rf"\draw[bad,very thick] {P(sW,0)} -- {P(sW-Lfree,0)};"
               rf"\node[bad,anchor=north west] at {P(sW-Lfree/2,-6)} {{$L$}};")
ico_sold = (rf"\draw[bad,line width=3pt] ({x0},{y0}) -- ({x1:.1f},{y0}) ({x0},{y0}) -- ({x0},{y1:.1f});"
            rf"\fill[black] ({C[0]:.1f},{C[1]:.1f}) circle (4); \node[anchor=south west] at ({C[0]:.1f},{C[1]:.1f}) {{C}};")
def flecha(x, y, dx, dy, txt, pos):
    return rf"\draw[carga] ({x:.1f},{y:.1f}) -- ++({dx:.1f},{dy:.1f}) node[{pos},black,fill=white,inner sep=1pt] {{{txt}}};"
k = 1.4  # mm de flecha por kN
fuerzas = "".join([
    rf"\draw[-{{Stealth[length=2.6mm]}},very thick,ok] {P(400,0)} -- {P(330,0)};",
    rf"\node[ok!70!black,anchor=south west] at {P(380,6)} {{$N^{{PR}}={fm(Nc['N'],1)}\kN$}};",
    flecha((x0 + x1) / 2, y0 - 3, -Hb * k, 0, rf"$H_b={fm(Hb,1)}\kN$", "below"),
    flecha((x0 + x1) / 2 + 30, y0, 0, -Vb * k, rf"$V_b={fm(Vb,1)}\kN$", "right"),
    flecha(x0 - 3, (y0 + y1) / 2, -Hc * k, 0, rf"$H_c={fm(Hc,1)}\kN$", "left"),
    flecha(x0 - 3, y1 - 12, 0, -Vc * k, rf"$V_c={fm(Vc,1)}\kN$", "left"),
    ico_sold,
])

# ------------------------------------------------------------------ bloques LaTeX
CAB = r"""
% --- bloques del formato B
\newcommand{\estadoOK}{\fcolorbox{ok}{ok!8}{\scriptsize\bfseries\textcolor{ok}{VERIFICA}}}
\newcommand{\estadoNO}{\fcolorbox{bad}{bad!8}{\scriptsize\bfseries\textcolor{bad}{NO VERIFICA}}}
% \cabecera{título}{estado de carga}{demanda}{capacidad}{uso}{estado}
\newcommand{\cabecera}[6]{\par\medskip\noindent
  {\setlength{\fboxsep}{5pt}\colorbox{black!4}{\begin{minipage}{\dimexpr\linewidth-10pt}
  \begin{tabularx}{\linewidth}{@{}X r r r c@{}}
  \textbf{\large #1} & \scriptsize Demanda & \scriptsize Capacidad & \scriptsize Uso & \\
  \scriptsize\itshape #2 & \textbf{#3} & \textbf{#4} & \textbf{#5} & #6
  \end{tabularx}\end{minipage}}}\par\nopagebreak\smallskip}
% \paso{título}{ecuación}{pictograma}{referencia}
\newcommand{\paso}[4]{\par\noindent
  \begin{minipage}[t]{0.66\linewidth}\vspace{0pt}\textbf{#1}\par\vspace{-2pt}#2\end{minipage}\hfill
  \begin{minipage}[t]{0.32\linewidth}\vspace{0pt}\raggedleft #3\par\vspace{1pt}
  {\footnotesize\itshape\textcolor{grua!80!black}{#4}}\end{minipage}\par\vspace{4pt}
  {\color{black!10}\hrule}\vspace{4pt}}
\newcommand{\sinico}{}
% \grupo{título} encabeza un grupo de datos de una pieza
\newcommand{\grupo}[1]{\multicolumn{3}{@{}l}{\textbf{#1}}\\[-1pt]\cmidrule(r){1-3}}
"""

def paso(tit, eq, ico, ref):
    return f"\\paso{{{tit}}}{{{eq}}}{{{ico}}}{{{ref}}}\n"

def al(*lineas):
    return "\\vspace{-6pt}\\begin{align*}" + "\\\\\n".join(lineas) + "\\end{align*}"

def cab(i):
    t_, d, c, un, est, _ = chk[i]
    return (f"\\cabecera{{{t_}}}{{{est}}}{{${fm(d,1)}\\,\\mathrm{{{un}}}$}}"
            f"{{${fm(c,1)}\\,\\mathrm{{{un}}}$}}{{{pc(d/c)}}}{{{'\\estadoOK' if d <= c else '\\estadoNO'}}}\n")

def factores(i, rn_txt, phi):
    t_, d, c, un, est, Rn = chk[i]
    return (r"\paso{Desglose de factores (D-65/D-66)}{\small\begin{tabularx}{\linewidth}{@{}XXXXXX@{}}\toprule"
            r" RISA $\times\nu$ & sin $\nu$ & " + rn_txt + r" & $\phi$ & uso & FS global\\\midrule "
            f"{fm(d,1)} & {fm(d/nu,1)} & {fm(Rn,1)} & {phi} & {pc(d/c)} & {fm(Rn/(d/nu),2)}\\\\\\bottomrule\\end{{tabularx}}}}"
            r"{\sinico}{FS global $=R_n/(\text{RISA}/\nu)$, $\nu=1{,}5$ (caso I)}" + "\n")

pic = lambda extra: base(0.0125, extra=extra, clip="(-45,-25) rectangle (335,300)")

tx = []
# -------- hoja 1: resumen de diseño
tx.append(r"""\section*{Resumen de diseño}\addcontentsline{toc}{section}{Resumen de diseño}
\begin{tabularx}{\linewidth}{@{}l>{\raggedright\arraybackslash}X l>{\raggedright\arraybackslash}X@{}}\toprule
Cargas & ISO 5049-1:1994, casos I a III & Modelo & RISA-3D V19, LC 8 a 68\\
Resistencias & AISC 360-22 (LRFD) & Pieza & Cartela G8, nudo inferior A\\
Control & ISO 5049-1, lado a lado & Unidades & SI (mm, kN, MPa)\\
Esfuerzos & RISA, ya $\times\nu$ (D-65) & Geometría & STEP 10.03, 7 dic 2026\\\bottomrule
\end{tabularx}

\subsection*{Información de las piezas}
\noindent\begin{minipage}[t]{0.50\linewidth}\vspace{0pt}\centering
""" + base(0.0175, cotas=True) + r"""
\end{minipage}\hfill
\begin{minipage}[t]{0.46\linewidth}\vspace{0pt}\small
\begin{tabular}{@{}l r l@{}}
\grupo{Cartela G8 (chapa ¼″, F-24)}
$t^{G8}$ & """ + fm(t, 2) + r""" & mm\\ $L^{G8}\times H^{G8}$ & """ + f"{fm(LG,1)} $\\times$ {fm(HG,1)}" + r""" & mm\\
$F_y$ / $F_u$ & """ + f"{fm(Fy,0)} / {fm(Fu,0)}" + r"""\supu{S-B2} & MPa\\[3pt]
\grupo{Diagonal Pratt (ranurada sobre G8)}
$b^{PR}\times t^{PR}$ & """ + f"{fm(bP,0)} $\\times$ {fm(tP,2)}" + r""" & mm\\ $L_{ov}^{PR}$ (solape) & """ + fm(Lov, 0) + r""" & mm\\
$\theta^{PR}$ & """ + fm(th, 1) + r""" & $^\circ$\\[3pt]
\grupo{Filetes de G8 (cara y columna)}
$h^{w}$ / $a^{w}$ & """ + f"{fm(h_w,1)} / {fm(a_w,2)}" + r"""\supu{S-B1} & mm\\ $F_{EXX}$ (E70) & """ + fm(FEXX, 0) + r"""\supu{S-12} & MPa\\[3pt]
\grupo{Columna y cordón}
$b^{col}\times t^{col}$ & """ + f"{fm(bC,0)} $\\times$ {fm(tC,1)}" + r""" & mm\\ $B^{ch}\times t^{ch}$ & """ + f"{fm(BCh,0)} $\\times$ {fm(tCh,2)}" + r""" & mm\\
\end{tabular}
\end{minipage}

\smallskip\noindent{\footnotesize Superíndices: G8 = cartela; PR = diagonal Pratt; col = columna; ch = cordón; w = filete. P.T. = punto de trabajo (nudo de RISA), donde se cortan los ejes.}

\subsection*{Resultados}
\begin{tabularx}{\linewidth}{@{}X l r r r c@{}}\toprule
Verificación & Estado que gobierna & Demanda & Capacidad & Uso & \\\midrule
""")
for i, (t_, d, c, un, est, _) in enumerate(chk):
    b = (lambda s: f"\\textbf{{{s}}}") if i == gob else (lambda s: s)
    tx.append(f"{b(t_)} & \\scriptsize {est.split(' · ')[0]}, {est.split(' · ')[1]} & {b(fm(d,1))} {un} & {b(fm(c,1))} {un} & {b(pc(d/c))} & {'\\estadoOK' if d <= c else '\\estadoNO'}\\\\\n")
tx.append(r"""\bottomrule\end{tabularx}
{\footnotesize En negrita, la que gobierna. Control ISO 5049-1 del filete (Rev.~0 del nudo A): """ + pc(iso_w) + r""". Pared del cordón y de la columna bajo G8: quedan en CIRSOC 302 8.2.2 (Rev.~0, 60\,\% y 45\,\%) hasta leer AISC 360-22 cap.~K.}


\section{Fuerzas en las interfaces de la cartela}
La fuerza de la Pratt entra a G8 por el solape y sale por los dos filetes: contra la cara superior del cordón ($b$) y contra la columna ($c$). El reparto sale del método elástico de grupo de soldaduras (interpretación I-B6), con la fuerza aplicada sobre el eje de la Pratt, que pasa a $e=""" + fm(e, 1) + r"""\mm$ del centroide C del grupo.
\begin{center}""" + base(0.021, extra=fuerzas) + r"""\end{center}
\noindent\begin{minipage}[t]{0.53\linewidth}\vspace{0pt}
""" + al(rf"A &= 2\,a^w\,(L^{{G8}}+H^{{G8}}) = 2\cdot{fm(a_w,2)}\,({fm(LG,1)}+{fm(HG,1)}) = {fm(A,0)}\mmc",
         rf"J &= I_x+I_y = {fm(Jp/1e6,2)}\cdot10^6\mm^4",
         rf"M_C &= N^{{PR}}\,e = {fm(Nc['N'],1)}\cdot{fm(e,1)} = {fm(abs(M)/1000,2)}\kNm") + r"""
\end{minipage}\hfill
\begin{minipage}[t]{0.42\linewidth}\vspace{0pt}\small
\begin{tabular}{@{}l r r@{}}\toprule Interfaz & paralela & normal\\\midrule
Cara del cordón & $H_b=""" + fm(Hb, 1) + r"""$ & $V_b=""" + fm(Vb, 1) + r"""$\\
Cara de la columna & $V_c=""" + fm(Vc, 1) + r"""$ & $H_c=""" + fm(Hc, 1) + r"""$\\\bottomrule\end{tabular}\\[2pt]
{\footnotesize kN; estado """ + Nc["est"] + r""". En el plano del nudo; la verificación de los filetes usa las tensiones 3D de verif\_A.py.}
\end{minipage}

\section{Verificaciones}
""")
# -------- 1 Whitmore tracción
tx.append(cab(0))
tx.append(paso("Ancho de Whitmore",
    al(r"b_W &= (b^{PR}-t^{G8}) + 2\,L_{ov}^{PR}\tan 30^\circ",
       rf"&= ({fm(bP,0)}-{fm(t,2)}) + 2\,({fm(Lov,0)})\tan30^\circ = {fm(bW,1)}\mm"),
    pic(ico_whit), "AISC DG 29 (ejemplos), según Manual AISC parte 9 [fuente secundaria]"))
tx.append(paso("Área de la sección de Whitmore",
    al(r"A_W &= b_W\,t^{G8}", rf"&= ({fm(bW,1)})({fm(t,2)}) = {fm(Aw,0)}\mmc"), r"\sinico", "Geometría"))
tx.append(paso("Resistencia de diseño a fluencia",
    al(r"\phi R_n &= \phi\,F_y\,A_W", rf"&= 0{{,}}90\,({fm(Fy,0)})({fm(Aw,0)})/1000 = \boxed{{{fm(phiR_ty,1)}\kN}}"),
    r"\sinico", "AISC 360-22 J4.1(a), ec. (J4-1)"))
tx.append(factores(0, r"$R_n$", "0,90"))
# -------- 2 pandeo
tx.append(cab(1))
tx.append(paso("Esbeltez de la cartela",
    al(r"r &= t^{G8}/\sqrt{12} = " + fm(r, 2) + r"\mm",
       rf"L_c/r &= K\,L/r = {fm(K,1)}\,({fm(Lfree,0)})/{fm(r,2)} = {fm(esb,1)} > 25"),
    pic(ico_lpandeo), "AISC 360-22 J4.4(b): rige el cap. E. $K$ y $L$: I-B2"))
tx.append(paso("Tensión crítica de pandeo",
    al(r"F_e &= \frac{\pi^2E}{(L_c/r)^2} = \frac{\pi^2\,(200\,000)}{" + fm(esb, 1) + r"^2} = " + fm(Fe, 0) + r"\MPa",
       r"F_n &= 0{,}658^{F_y/F_e}\,F_y = 0{,}658^{" + fm(Fy / Fe, 3) + r"}\,(" + fm(Fy, 0) + r") = " + fm(Fn, 1) + r"\MPa"),
    r"\sinico", r"AISC 360-22 E3, ec. (E3-4) y (E3-2), con $L_c/r\le4{,}71\sqrt{E/F_y}$"))
tx.append(paso("Resistencia de diseño a compresión",
    al(r"\phi_c P_n &= 0{,}90\,F_n\,A_W", rf"&= 0{{,}}90\,({fm(Fn,1)})({fm(Aw,0)})/1000 = \boxed{{{fm(phiPn,1)}\kN}}"),
    r"\sinico", "AISC 360-22 E1 y E3, ec. (E3-1)"))
tx.append(factores(1, r"$P_n$", "0,90"))
# -------- 3 bloque de corte
tx.append(cab(2))
tx.append(paso("Áreas del bloque",
    al(rf"A_{{gv}} &= A_{{nv}} = 2\,L_{{ov}}^{{PR}}\,t^{{G8}} = 2\,({fm(Lov,0)})({fm(t,2)}) = {fm(Agv,0)}\mmc",
       rf"A_{{nt}} &= (b^{{PR}}-t^{{G8}})\,t^{{G8}} = ({fm(bP,0)}-{fm(t,2)})({fm(t,2)}) = {fm(Ant,0)}\mmc"),
    pic(ico_bloque), "Geometría; soldado: área neta = bruta"))
tx.append(paso("Resistencia de diseño a bloque de corte",
    al(r"R_n &= \min\left(0{,}60F_uA_{nv}+U_{bs}F_uA_{nt};\ 0{,}60F_yA_{gv}+U_{bs}F_uA_{nt}\right)",
       rf"&= \min\left({fm(bs1,1)};\ {fm(bs2,1)}\right) = {fm(Rn_bs,1)}\kN \qquad (U_{{bs}}=1)",
       rf"\phi R_n &= 0{{,}}75\,({fm(Rn_bs,1)}) = \boxed{{{fm(phiR_bs,1)}\kN}}"),
    r"\sinico", "AISC 360-22 J4.3, ec. (J4-5)"))
tx.append(factores(2, r"$R_n$", "0,75"))
# -------- 4 filetes
tx.append(cab(3))
tx.append(paso("Tensión en la garganta del punto más cargado",
    al(r"f_w &= \sqrt{\sigma^2+\tau^2}", rf"&= \sqrt{{({fm(sig_w,1)})^2+({fm(tau_w,1)})^2}} = {fm(fw,1)}\MPa"),
    pic(ico_sold), "Grupo en L, método elástico (I-B6); $\\sigma$ y $\\tau$ de verif\\_A.py"))
tx.append(paso("Resistencia de diseño del filete por unidad de garganta",
    al(r"\phi F_{nw}\,k_{ds} &= 0{,}75\,(0{,}60\,F_{EXX})\,(1{,}0)", rf"&= 0{{,}}75\,(0{{,}}60)({fm(FEXX,0)}) = \boxed{{{fm(phiFnw,1)}\MPa}}"),
    r"\sinico", "AISC 360-22 J2.4(a), ec. (J2-4), tabla J2.5; $k_{ds}=1$ por J2.4(a)(3)"))
tx.append(factores(3, r"$F_{nw}$", "0,75"))
tx.append(r"""
\section{Pendientes de esta propuesta}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item Esquema de factores ISO 5049-1 $\to$ AISC 360-22 (ASD propuesto): acá se muestra el de D-65/D-66.
\item Pared del cordón y de la columna bajo G8 en AISC 360-22 cap.~K (no leído en esta sesión).
\item Supuestos S-B1 (filete 6~mm), S-B2 ($F_u$) y S-12 ($F_{EXX}$) siguen abiertos, como en la Rev.~0.
\end{itemize}
""")

titulo = "Cartela G8 del nudo inferior A"
pre = PLANTILLA.read_text(encoding="utf-8").split(r"\begin{document}")[0]
for k_, v in dict(titulo=titulo, subtitulo="Puente recuperador Scrapper --- propuesta de formato B",
                  titulo_corto="Nudo A, cartela G8 (formato B)", rev="B", fecha="13 de diciembre de 2026").items():
    pre = pre.replace(rf"\VAR{{{k_}}}", v)
doc = pre + CAB + r"""\begin{document}
\begin{center}\IfFileExists{marca/laurus-logo-sin-bajada.pdf}{\includegraphics[width=3.2cm]{marca/laurus-logo-sin-bajada.pdf}}{}\\[4pt]
{\LARGE\bfseries Memoria de cálculo}\\[2pt]{\large """ + titulo + r"""}\\[2pt]
{\small Puente recuperador Scrapper · Rev.~B (propuesta de formato) · 13 de diciembre de 2026 · F.~Allegri}\end{center}
\noindent\fcolorbox{warn}{warn!8}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule}{\small\textbf{PROPUESTA DE FORMATO --- CONTIENE SUPUESTOS A VERIFICAR} (S-B1, S-B2, S-12). Datos y esfuerzos de la Rev.~0 del nudo A; resistencias pasadas a AISC 360-22. No reemplaza a la memoria del nudo A ni pasó revisión independiente.}}
""" + "".join(tx) + r"\end{document}" + "\n"

SAL.mkdir(exist_ok=True)
(SAL / "memoria-G8-formatoB.tex").write_text(doc, encoding="utf-8")
env = {**os.environ, "TEXINPUTS": f".:{REPO / 'plantillas'}:"}
for _ in range(2):
    subprocess.run(["pdflatex", "-interaction=nonstopmode", "memoria-G8-formatoB.tex"], cwd=SAL, env=env,
                   stdout=subprocess.DEVNULL)
print(SAL / "memoria-G8-formatoB.pdf", "| usos:", [pc(d / c) for _, d, c, *_ in chk],
      "| interfaces:", [round(x, 1) for x in (Hb, Vb, Hc, Vc)])
