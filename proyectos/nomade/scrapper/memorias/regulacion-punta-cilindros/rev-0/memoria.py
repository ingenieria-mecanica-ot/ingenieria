"""Memoria de cálculo: cilindros hidráulicos de regulación de la punta del redler (opción pistón), formato C.

Fuerzas: Modelo estructural RISA-3D V14 pistón (M131/M132), leídas con carro/v10.py.
Cilindros y bomba: catálogos Moro Hidráulica (rubro 7 Rev. 1; bombas) y cotización 0001-00061588 (18/12/2026).
Geometría del vínculo: carro/agarre_superior.py (D-CR9) y STEP 10.04 V3.
Uso: python3 memoria.py  (escribe y compila salida/memoria-cilindros-regulacion.tex)
"""
import math, os, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[5]
CARRO = REPO / "proyectos/nomade/scrapper/carro"
sys.path.insert(0, str(CARRO))
os.chdir(CARRO)
import v10, dim_v10, hidraulica_regulacion as H, agarre_superior as AS  # noqa: E402
PLANTILLA = REPO / "plantillas" / "plantilla_memoria.tex"
SAL = AQUI / "salida"


def fm(x, d=1):
    return f"{x:,.{d}f}".replace(",", "\u2009").replace(".", "{,}").replace("\u2009", "\\,")


# =============================================================== datos
O = H.main()
D9, d9 = H.CIL['70009']; D8, d8 = H.CIL['70008']
Ap9, Aa9, Ap8, Aa8 = O['70009']['Ap'], O['70009']['Aa'], O['70008']['Ap'], O['70008']['Aa']
P_REC, P_MAX, P_ENS = H.P_REC, H.P_MAX, H.P_ENS              # MPa (catálogo pág. 2 y 7: 120/160/240 kg/cm²)
P_BOMBA = 300 * 0.1                                          # MPa (bomba 60133: 300 bar, catálogo de bombas pág. 10)
Lc, La = H.L_HOY                                             # 520 / 723 mm entre pernos (catálogo pág. 7)
L0, dL = H.L_PROP, H.CARRERA                                 # 633,5 (agarre superior, D-CR9) y ±30,6 (regulación ±65 en la punta)
E = [x for m in ('M131', 'M132') for x in v10.esf('P14', m)]
F1 = max(-x[2] for x in E if x[0] == 76)                     # MONT-1 pesos, sin ν
F2 = max(-x[2] for x in E if x[0] == 77)                     # MONT-2 pesos + incrustación, sin ν
Nmin = min(-x[2] for x in E)                                 # mínimo en todas las combinaciones (tracción > 0)
LC = v10.leer('P14')['lc']
r = max((x for x in E if x[0] not in (76, 77)), key=lambda x: -x[2])
Fs_nu, comb_s = -r[2], LC[r[0]]
nu_s = 1.2                                                    # caso III (ISO 5049-1)
Fs = Fs_nu / nu_s
assert comb_s.startswith('III') and Nmin > 0

# traba: 2 planchuelas 2½″ × ½″ F-24, agujero Ø22 (M20)
bT, tT, dh = 63.5, 12.7, 22.0
FyT = dim_v10.FY(tT)                                          # 235 MPa (IRAM-IAS U 500-42, t ≤ 16)
An = 2 * (bT - dh) * tT
sig_n = Fs_nu * 1e3 / An
Fp, MU, NUT = dim_v10.F_M20, dim_v10.MU, dim_v10.NU_T[nu_s]
V_b = Fs_nu / 2 / nu_s                                        # por M20 (1 por planchuela y extremo), sin ν
T_b = Fp * MU / NUT
# compresión hipotética de la traba (control AISC 360-22 E3)
r_g = tT / math.sqrt(12)
lam = L0 / r_g
Fe = math.pi ** 2 * 200000 / lam ** 2
Fcr = (0.658 ** (FyT / Fe)) * FyT if FyT / Fe <= 2.25 else 0.877 * Fe
Pc = 2 * 0.9 * Fcr * bT * tT / 1e3

# cálculos hidráulicos
p_reg = F2 * 1e3 / Aa9                                        # MPa, regular con MONT-2
p_desc = 2 * F2 * 1e3 / Aa9                                   # MPa, un cilindro con las dos cargas
p_serv = Fs * 1e3 / Aa9                                       # MPa, si el aceite sostuviera el servicio
p_reg8, p_desc8 = F2 * 1e3 / Aa8, 2 * F2 * 1e3 / Aa8
px = F2 * 1e3 / Aa9; pB = (F2 * 1e3 + px * Ap8) / Aa8         # serie 70009 → 70008 acortando
V_mm = 2 * Aa9 / 1e3                                          # cm³ por mm (dos cilindros, cámara anular)
n_b = 2 * dL * V_mm / 25                                      # bombeadas de 25 cc para todo el rango

CHK = [  # (id, título, demanda, capacidad, unidad, combinación)
    ('C1', 'Presión para regular (70009)', p_reg, P_REC, 'MPa', 'MONT-2 · sin $\\nu$'),
    ('C2', 'Un cilindro con las dos cargas', p_desc, P_MAX, 'MPa', 'MONT-2 · sin $\\nu$'),
    ('C3', 'Presión de la bomba de mano', p_desc, P_BOMBA, 'MPa', 'MONT-2 · sin $\\nu$'),
    ('C4', 'Carrera del cilindro', dL, min(L0 - Lc, La - L0), 'mm', 'regulación $\\pm65$ mm en la punta'),
    ('C5', 'Traba: sección neta', sig_n, FyT, 'MPa', f'{comb_s} · caso III · $\\times\\nu$'),
    ('C6', 'Traba: deslizamiento del M20', V_b, T_b, 'kN', f'{comb_s} · caso III · sin $\\nu$'),
    ('C7', 'Traba a compresión (control)', Fs_nu, Pc, 'kN', 'no ocurre; se verifica igual'),
]
gob = max(range(len(CHK)), key=lambda i: CHK[i][2] / CHK[i][3])
for c in CHK:
    assert c[2] <= c[3], c

U = {'MPa': r'\MPa', 'kN': r'\kN', 'mm': r'\mm'}
def caja(x, un, d=2): return rf"\boxed{{{fm(x, d)}{U[un]}}}"
def al(*l): return r"\par\vspace{3pt}\hspace*{1.4em}$\displaystyle\begin{aligned}" + "\\\\[2pt]\n".join(l) + r"\end{aligned}$\par\vspace{2pt}"
def paso(t, eq, ref="", exp=""): return f"\\paso{{{t}}}{{{exp}}}{{{eq}}}{{{ref}}}\n"
def chequeo(cid):
    c = next(c for c in CHK if c[0] == cid)
    d = 1 if c[4] != 'MPa' else 2
    return (f"\\chequeo{{{c[0]} · {c[1]}}}{{{c[5]}}}{{${fm(c[2], d)}{U[c[4]]}$}}{{${fm(c[3], d)}{U[c[4]]}$}}"
            f"{{{fm(c[2] / c[3], 2)}}}{{\\okbox}}\n")

# =============================================================== esquemas (TikZ)
TK = r"""
\tikzset{lin/.style={line width=0.9pt},pil/.style={dashed,line width=0.6pt},
 cil/.style={draw,line width=0.9pt,fill=acero!12},vb/.style={draw,line width=0.8pt,fill=white},
 rot/.style={font=\scriptsize,align=center},pres/.style={line width=1.6pt,bad},ret/.style={line width=1.2pt,rueda}}
% cilindro horizontal: \cilindro{x}{y}{etiqueta}{relleno anular}
\newcommand{\cilindro}[4]{\begin{scope}[shift={(#1,#2)}]
 \fill[#4] (0.15,-0.35) rectangle (2.6,0.35);
 \draw[cil,fill=none] (0,-0.4) rectangle (3,0.4); \fill[acero] (2.6,-0.4) rectangle (2.75,0.4);
 \draw[line width=2pt,acero] (2.75,0) -- (4.1,0); \draw[lin] (4.1,0) circle (0.12);\draw[lin] (-0.12,0) circle (0.12);
 \node[rot,above] at (1.5,0.4) {#3};\end{scope}}
% válvula de bloqueo doble pilotada (dos retenciones con piloto cruzado)
\newcommand{\bloqueo}[2]{\begin{scope}[shift={(#1,#2)}]
 \draw[vb] (-0.55,-0.55) rectangle (0.55,0.55);
 \foreach \x in {-0.25,0.25}{\draw[lin] (\x,-0.55)--(\x,-0.12); \draw[lin] (\x,0.12)--(\x,0.55); \draw[lin] (\x,0.07) circle (0.07); \draw[lin] (\x-0.1,-0.07)--(\x,0.03)--(\x+0.1,-0.07);}
 \draw[pil] (-0.25,-0.35)--(0.25,-0.05); \draw[pil] (0.25,-0.35)--(-0.25,-0.05);\end{scope}}
% llave de paso
\newcommand{\llave}[3]{\begin{scope}[shift={(#1,#2)}]\draw[vb] (-0.22,-0.22) rectangle (0.22,0.22);
 \ifnum#3=1 \draw[lin] (0,-0.22)--(0,0.22);\else \draw[lin] (-0.12,0)--(0.12,0);\fi\end{scope}}
% acople rápido
\newcommand{\acople}[3]{\begin{scope}[shift={(#1,#2)}]\draw[lin] (-0.12,-0.1)--(0,0)--(-0.12,0.1);
 \ifnum#3=1 \draw[lin] (0.12,-0.1)--(0,0)--(0.12,0.1);\else \draw[lin] (0.3,-0.1)--(0.18,0)--(0.3,0.1);\fi\end{scope}}
"""


def circuito(modo):
    """modo 'reg': regulando (acortando); 'serv': trabado, bomba desacoplada."""
    reg = modo == 'reg'
    A = 'bad!25' if reg else 'black!8'      # cámara anular cargada al regular
    g = [r"\begin{tikzpicture}[x=1cm,y=1cm]"]
    # bomba de mano + depósito + manómetro
    if reg:
        g += [r"\draw[vb] (0,0) circle (0.45); \draw[lin,fill=black] (0,0.42)--(-0.15,0.15)--(0.15,0.15)--cycle;",
              r"\draw[lin] (-0.6,-1.4) -- (-0.6,-1.8) -- (0.6,-1.8) -- (0.6,-1.4); \draw[lin] (0,-0.45)--(0,-1.6);",
              r"\node[rot,left] at (-0.55,0) {bomba de mano\\doble efecto\\Moro 60133};",
              r"\node[rot,below] at (0,-1.8) {depósito 5 l};",
              r"\draw[lin] (0.45,0) -- (1.6,0); \draw[vb] (1.0,0.55) circle (0.28); \draw[lin] (1.0,0)--(1.0,0.27); \draw[lin,->] (0.85,0.45)--(1.15,0.7);",
              r"\node[rot,below] at (1.05,-0.1) {manómetro\\0--250 bar};",
              r"\draw[lin] (0,0.45) -- (0,1.6) -- (1.6,1.6);",
              r"\acople{1.75}{0}{1} \acople{1.75}{1.6}{1}"]
    else:
        g += [r"\node[rot,draw,dashed,inner sep=4pt] at (0.3,0.8) {bomba y mangueras\\retiradas};",
              r"\acople{1.75}{0}{0} \acople{1.75}{1.6}{0}"]
    # dos ramas, una por cilindro
    for k, y in enumerate((3.2, -1.6)):
        lado = '+x' if k == 0 else '$-$x'
        gA, gB = ('pres', 'ret') if reg else ('lin', 'lin')
        g += [rf"\draw[{gB}] (1.9,1.6) -- (3,1.6) -- (3,{y+0.25}) -- (3.6,{y+0.25});",
              rf"\draw[{gA}] (1.9,0) -- (2.6,0) -- (2.6,{y-0.25}) -- (3.6,{y-0.25});" if True else "",
              rf"\llave{{3.85}}{{{y+0.25}}}{{1}} \llave{{3.85}}{{{y-0.25}}}{{1}}",
              rf"\draw[lin] (4.07,{y+0.25}) -- (4.9,{y+0.25}); \draw[lin] (4.07,{y-0.25}) -- (4.9,{y-0.25});",
              rf"\bloqueo{{5.45}}{{{y}}}",
              rf"\draw[{gB}] (6.0,{y+0.25}) -- (6.6,{y+0.25}) -- (6.6,{y+0.4});",
              rf"\draw[{gA}] (6.0,{y-0.25}) -- (8.9,{y-0.25}) -- (8.9,{y+0.4});",
              rf"\cilindro{{6.4}}{{{y+0.8}}}{{cilindro Moro 70009, lado {lado}}}{{{A}}}",
              # traba en paralelo
              rf"\draw[line width=2.2pt,{'black!35' if reg else 'ok'}] (6.28,{y+1.9}) -- (10.62,{y+1.9});",
              rf"\fill[{'black!35' if reg else 'ok'}] (7.2,{y+1.9}) circle (0.09) (9.7,{y+1.9}) circle (0.09);",
              rf"\draw[lin] (6.28,{y+0.8}) -- (6.28,{y+1.9}); \draw[lin] (10.62,{y+0.8}) -- (10.62,{y+1.9});",
              rf"\node[rot,above] at (8.45,{y+1.95}) {{traba 2 PL 2½″×½″ + M20 ({'floja' if reg else 'apretada: toma la carga'})}};"]
    g += [r"\node[rot,right] at (11.0,4.3) {torre\\del carro};", r"\node[rot,right] at (11.0,-0.8) {};"]
    if reg:
        g += [r"\draw[pres] (4.2,-3.0) -- (4.8,-3.0); \node[rot,right] at (4.8,-3.0) {presión (sostiene la carga)};",
              r"\draw[ret] (9.0,-3.0) -- (9.6,-3.0); \node[rot,right] at (9.6,-3.0) {retorno};"]
    g.append(r"\end{tikzpicture}")
    return "\n".join(g)


def vinculo():
    """Vínculo regulable visto de costado: punta del redler, cilindro y traba en paralelo."""
    return r"""\begin{tikzpicture}[x=0.9cm,y=0.9cm]
\fill[acero!15] (-0.6,-0.6) rectangle (0.6,4.2); \node[rot] at (0,4.45) {torre del carro (tubo 50$\times$50)};
\fill[nueva!15] (8.2,2.4) rectangle (11.5,3.4); \node[rot] at (9.85,3.65) {redler (Tercero)};
\draw[lin] (0,0.6) circle (0.12); \draw[lin] (8.6,2.9) circle (0.12);
\node[rot,left] at (-0.15,0.35) {oreja EN-35\\perno Ø25};\node[rot,below right] at (8.6,2.7) {lengua PL 1″\\perno Ø25};
\draw[cil] (0.25,0.72) -- (4.9,1.72) -- (4.75,2.4) -- (0.1,1.4) -- cycle;
\draw[line width=2.5pt,acero] (4.85,2.05) -- (8.5,2.85);
\node[rot,rotate=12.5] at (2.6,1.55) {cilindro 70009};
\draw[line width=2.2pt,ok] (0.05,0.25) -- (8.7,2.45); \fill[ok] (1.2,0.5) circle (0.1) (7.6,2.21) circle (0.1);
\node[rot,ok!70!black,rotate=14.3,below] at (4.5,1.2) {traba: 2 planchuelas + M20 en colisos con escala grabada};
\draw[{Stealth}-{Stealth},bad,line width=1pt] (2.0,-0.3) -- (7.0,0.8); \node[rot,bad,below right] at (5.5,0.35) {$L_0=633{,}5\pm30{,}6$ mm entre pernos};
\draw[-{Stealth},bad,line width=1.2pt] (9.85,2.4) -- (9.85,1.2); \node[rot,bad,right] at (9.9,1.4) {la punta tira:\\el vínculo siempre\\trabaja a tracción};
\end{tikzpicture}"""


# =============================================================== texto
tx = []
tx.append(r"""
\section{Objeto, alcance y funcionamiento}
Esta memoria verifica el sistema hidráulico que regula la altura de la punta del redler en la opción pistón del carro: dos cilindros Moro, uno por lado, entre la torre del carro y el agarre superior del redler, y la traba mecánica que queda en paralelo con cada cilindro.

\textbf{Cómo funciona.} Los cilindros solo se usan en el montaje. Con la traba floja, la bomba de mano mueve los dos cilindros a la vez; cuando las dos escalas de la traba marcan lo mismo se aprietan los M20 de la traba, se descomprimen los cilindros y la traba toma la carga de servicio (Decisión interna D-CR1). En servicio no queda nada hidráulico cargado.

\textbf{Fuera del alcance:} la oreja de la torre, la lengua del agarre superior y sus soldaduras (dimensionamiento del carro con RISA V14), el redler (Tercero) y la fatiga.
\begin{figure}[H]\centering""" + vinculo() + r"""
\caption{Vínculo regulable de un lado (esquemático, sin escala). El cilindro y la traba unen los mismos dos pernos.}\label{fig:vinculo}\end{figure}
""")
tx.append(r"""
\section{Normas y fuentes}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule
Fuente & Uso\\\midrule
ISO 5049-1:1994 & Rige: casos de carga y coeficientes $\nu$ (ya aplicados por el Modelo estructural); sección neta (§5.3); bulones pretensados (§6.3, tablas 12 y 16)\\
ANSI/AISC 360-22 & Control: pandeo de la traba (E3), solo como control de un caso que no ocurre\\
Fabricante: Moro Hidráulica & Catálogo rubro 7 Rev.~1 (cilindros; págs.~2 y 7), catálogo de bombas (pág.~10), cotización 0001-00061588 (18/12/2026)\\
Power \& Motion, \emph{Fluid Power Basics}, Book~2 cap.~22 & Fuente secundaria: métodos de sincronismo; carga descentrada en paralelo; retenciones pilotadas para paradas a mitad de carrera\\
hydraulic-cylinders.net & Fuente secundaria (texto de fabricante): cilindros en serie (\emph{rephasing})\\\bottomrule
\end{tabularx}\end{center}
ISO 4413:2010 (seguridad de sistemas hidráulicos) e ISO/TS 13725:2021 (pandeo de cilindros) aplican al tema pero no están en la bibliografía y no se usan en esta memoria.
""")
tx.append(r"""
\section{Datos de entrada}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule
Símbolo & Dato & Valor & Origen\\\midrule
$D,\ d$ & Diámetro de pistón y de vástago, Moro 70009 & $""" + f"{fm(D9,1)} / {fm(d9,1)}" + r"""\mm$ & Fabricante, pág.~7\\
$L_c,\ L_a$ & Largo entre pernos cerrado y abierto & $""" + f"{fm(Lc,0)} / {fm(La,0)}" + r"""\mm$ & Fabricante, pág.~7\\
$p_{rec},\ p_{max}$ & Presión recomendada y máxima para ciclo continuo (120 y 160 kg/cm²) & $""" + f"{fm(P_REC,2)} / {fm(P_MAX,2)}" + r"""\MPa$ & Fabricante, págs.~2 y 7\\
$p_b$ & Presión máxima de la bomba de mano 60133 (doble efecto, 25 cm³ por bombeada) & $""" + f"{fm(P_BOMBA,1)}" + r"""\MPa$ & Fabricante (bombas, pág.~10)\\
$L_0$ & Largo entre pernos al medio de la regulación & $""" + f"{fm(L0,1)}" + r"""\mm$ & CAD + D-CR9\\
$\Delta L$ & Carrera pedida para $\pm65\mm$ en la punta & $""" + f"\\pm{fm(dL,1)}" + r"""\mm$ & \texttt{carro/regulacion\_v10.py}\\
$F_{M2}$ & Tracción por cilindro al regular (pesos + incrustación) & $""" + f"{fm(F2,1)}" + r"""\kN$ & Modelo estructural V14, MONT-2, sin $\nu$\\
$F_{M1}$ & Ídem, solo pesos & $""" + f"{fm(F1,1)}" + r"""\kN$ & Modelo estructural V14, MONT-1\\
$N_{min}$ & Esfuerzo mínimo en el vínculo, todas las combinaciones & $""" + f"{fm(Nmin,1)}" + r"""\kN$\ (tracción) & Modelo estructural V14\\
$F_s$ & Tracción máxima de servicio en el vínculo & $""" + f"{fm(Fs_nu,1)}" + r"""\kN$\ $\times\nu$ & Modelo estructural V14, """ + comb_s + r"""\\
$b,\ t,\ d_h$ & Planchuela de la traba y agujero (M20) & $""" + f"{fm(bT,1)} / {fm(tT,1)} / {fm(dh,0)}" + r"""\mm$ & Decisión interna (traba D-CR1)\\
$F_y$ & Fluencia F-24, $t\le16\mm$ & $""" + f"{fm(FyT,0)}" + r"""\MPa$ & IRAM-IAS U 500-42, tabla 1\\
$F_p,\ \mu$ & Pretensado del M20 10.9 y rozamiento & $""" + f"{fm(Fp,0)}\\kN\\ /\\ {fm(MU,1)}" + r"""$ & ISO 5049-1 §6.3\\\bottomrule
\end{tabularx}\end{center}
""")
tx.append(r"""
\section{Resumen de verificaciones}
\begin{center}\small\begin{tabular}{@{}l l r r c@{}}\toprule
ID & Verificación & Demanda & Capacidad & DCR\\\midrule
""" + "".join(f"{'\\textbf{'+c[0]+'}' if i == gob else c[0]} & {'\\textbf{'+c[1]+'}' if i == gob else c[1]} & ${fm(c[2], 1 if c[4]!='MPa' else 2)}{U[c[4]]}$ & ${fm(c[3], 1 if c[4]!='MPa' else 2)}{U[c[4]]}$ & {fm(c[2]/c[3],2)}\\\\\n" for i, c in enumerate(CHK)) + r"""\bottomrule\end{tabular}\end{center}
Todas verifican. La que gobierna es la del cilindro que toma solo las dos cargas (C2): por eso se elige el 70009 y no el 70008.
""")
tx.append(r"""
\section{Circuito hidráulico}
\textbf{Componentes (por carro).} Una bomba de mano doble efecto con palanca de inversión (Moro 60133) y un manómetro de 0 a 250 bar. Dos mangueras con acople rápido hasta una T, con una rama por cilindro y una llave de paso por línea. En cada cilindro, una válvula de bloqueo doble pilotada atornillada en sus dos puertos: si se suelta la bomba o se corta una manguera, el cilindro no se mueve. Las válvulas, el manómetro, las mangueras y los adaptadores de ½″ NPT (cilindro) a ⅜″ BSP (bomba) no figuran en los catálogos de Moro y se compran aparte.

\textbf{Por qué en paralelo y no en serie.} Los dos cilindros reciben aceite de la misma bomba. Las dos cargas son casi iguales y el redler une las dos puntas, así que se mueven juntos; si uno se adelanta, el redler se tuerce y lo frena. La altura final no la asegura el aceite sino la traba: las dos llevan la misma escala grabada, cada 5\,mm junto al coliso, y se confirma con un nivel en la punta. Con la llave de un lado cerrada se corrige el otro.
\begin{figure}[H]\centering""" + circuito('reg') + r"""
\caption{Montaje: se acorta el vínculo (sube la punta). La carga tira de los vástagos y la presión queda en la cámara anular (rojo). La traba está floja.}\label{fig:montaje}\end{figure}
\begin{figure}[H]\centering""" + circuito('serv') + r"""
\caption{Servicio: traba apretada (verde), cilindros descomprimidos y bomba retirada. Las llaves quedan abiertas o se sacan los cilindros (son herramienta de montaje).}\label{fig:servicio}\end{figure}
\textbf{Secuencia en cada montaje.}
\begin{enumerate}[nosep]
\item Conectar la bomba, abrir las cuatro llaves y aflojar los M20 de las dos trabas.
\item Bombear de a poco (\,""" + fm(V_mm / 1e0, 1) + r"""\,cm³ por milímetro de los dos cilindros: una bombeada mueve unos """ + fm(25 / V_mm, 0) + r"""\,mm), mirando las dos escalas.
\item Si un lado se adelanta, cerrar sus llaves y corregir el otro.
\item Con las dos escalas iguales y el nivel de la punta controlado, apretar los M20 de las dos trabas.
\item Invertir la palanca y dar presión del lado opuesto hasta que el manómetro caiga a cero: las válvulas pilotadas abren y la carga pasa a la traba.
\item Desacoplar la bomba. Si los cilindros se dejan montados, con las llaves abiertas.
\end{enumerate}
""")
# --- demanda
tx.append(r"""
\section{Demanda}
El Modelo estructural representa cada vínculo como una barra articulada (D38,1). En todas las combinaciones (casos I, II, III y montaje) trabaja a tracción: la punta del redler tira del agarre superior.
""" + paso("Tracción mínima", al(rf"N_{{min}}={fm(Nmin,1)}\kN > 0"), "Modelo estructural V14, M131/M132", "Si fuera negativa el vástago se comprimiría y habría que verificar su pandeo; no ocurre.")
+ paso("Tracción al regular", al(rf"F_{{M2}}={fm(F2,1)}\kN\quad (F_{{M1}}={fm(F1,1)}\kN)"), "Modelo estructural V14, MONT-2 y MONT-1, sin $\\nu$", "Pesos propios más incrustación; es la fuerza que sostiene cada cilindro mientras se regula.")
+ paso("Tracción de servicio", al(rf"F_s={fm(Fs_nu,1)}\kN\ (\times\nu=1{{,}}2)\quad\Rightarrow\quad F_s/\nu={fm(Fs,1)}\kN"), f"Modelo estructural V14, {comb_s}", "La toma la traba, no el cilindro (D-CR1)."))

# --- verificaciones
tx.append(r"\section{Verificaciones}" + "\n")
tx.append(chequeo('C1') + paso("Área anular del 70009", al(r"A_a=\frac{\pi}{4}\,(D^2-d^2)", rf"=\frac{{\pi}}{{4}}\,({fm(D9,1)}^2-{fm(d9,1)}^2)={fm(Aa9,0)}\mmc"), "Fabricante, pág. 7",
      "La carga tira del vástago: la sostiene el aceite de la cámara del lado del vástago.")
      + paso("Presión para regular", al(r"p=\frac{F_{M2}}{A_a}", rf"=\frac{{{fm(F2*1e3,0)}}}{{{fm(Aa9,0)}}}={caja(p_reg,'MPa')}\ ({fm(p_reg*10,0)}\,\mathrm{{bar}})"), "",
             "Se compara con la presión recomendada para ciclo continuo.")
      + paso("Resultado", al(rf"\frac{{p}}{{p_{{rec}}}}=\frac{{{fm(p_reg,2)}}}{{{fm(P_REC,2)}}}={fm(p_reg/P_REC,2)}\ \le 1\quad\text{{\cumple}}",
             rf"\text{{con el 70008: }}{fm(p_reg8,2)}\MPa\ ({fm(p_reg8/P_REC,2)}\ \text{{de }}p_{{rec}})"), "Fabricante, págs. 2 y 7"))
tx.append(chequeo('C2') + paso("Carga descentrada", al(r"p_1=\frac{2\,F_{M2}}{A_a}", rf"=\frac{{2\cdot{fm(F2*1e3,0)}}}{{{fm(Aa9,0)}}}={caja(p_desc,'MPa')}\ ({fm(p_desc*10,0)}\,\mathrm{{bar}})"),
      "Power \\& Motion, Book 2 cap. 22 (fuente secundaria)",
      "En paralelo, si un lado se traba o la carga se corre, un solo cilindro puede tomar las dos cargas.")
      + paso("Resultado", al(rf"\frac{{p_1}}{{p_{{max}}}}=\frac{{{fm(p_desc,2)}}}{{{fm(P_MAX,2)}}}={fm(p_desc/P_MAX,2)}\ \le 1\quad\text{{\cumple}}",
             rf"\text{{con el 70008: }}{fm(p_desc8,2)}\MPa > p_{{max}}\quad\text{{\nocumple}}"), "Fabricante, págs. 2 y 7"))
tx.append(chequeo('C3') + paso("Presión de la bomba", al(rf"p_1={fm(p_desc,2)}\MPa\ \le\ p_b={fm(P_BOMBA,1)}\MPa\quad\text{{\cumple}}"), "Fabricante (bombas, pág. 10)",
      "La bomba tiene que poder dar la presión del caso más cargado."))
tx.append(chequeo('C4') + paso("Recorrido disponible desde el medio", al(rf"\min(L_0-L_c,\ L_a-L_0)=\min({fm(L0-Lc,1)},\ {fm(La-L0,1)})={fm(min(L0-Lc,La-L0),1)}\mm",
      rf"\Delta L={fm(dL,1)}\mm\ \le\ {fm(min(L0-Lc,La-L0),1)}\mm\quad\text{{\cumple}}"), "Fabricante, pág. 7; CAD",
      "La regulación de $\\pm65$ mm en la punta pide $\\pm30{,}6$ mm de cilindro."))
tx.append(chequeo('C5') + paso("Área neta de las dos planchuelas", al(r"A_n=2\,(b-d_h)\,t", rf"=2\,({fm(bT,1)}-{fm(dh,0)})\cdot{fm(tT,1)}={fm(An,0)}\mmc"), "",
      "La traba toma toda la tracción de servicio.")
      + paso("Tensión", al(rf"\sigma=\frac{{F_s}}{{A_n}}=\frac{{{fm(Fs_nu*1e3,0)}}}{{{fm(An,0)}}}={caja(sig_n,'MPa')}\ \le F_y={fm(FyT,0)}\MPa\quad\text{{\cumple}}"), "ISO 5049-1 §5.3"))
tx.append(chequeo('C6') + paso("Corte por bulón", al(r"V=\frac{F_s}{2\,\nu}", rf"=\frac{{{fm(Fs_nu,1)}}}{{2\cdot1{{,}}2}}={fm(V_b,1)}\kN"), "",
      "Un M20 por planchuela y por extremo, pretensado: la traba no debe deslizar en los colisos.")
      + paso("Resistencia al deslizamiento", al(r"T=\frac{F_p\,\mu}{\nu_T}", rf"=\frac{{{fm(Fp,0)}\cdot{fm(MU,1)}}}{{{fm(NUT,1)}}}={caja(T_b,'kN')}\ \ge V\quad\text{{\cumple}}"),
             "ISO 5049-1 §6.3, tabla 12 (agujero ovalado: a confirmar)"))
tx.append(chequeo('C7') + paso("Esbeltez de una planchuela", al(r"\frac{L}{r}=\frac{L_0}{t/\sqrt{12}}", rf"=\frac{{{fm(L0,1)}}}{{{fm(r_g,2)}}}={fm(lam,0)}"), "",
      "Si alguna vez el vínculo se comprimiera, la traba no debe pandear. No ocurre ($N_{min}>0$); es un control de robustez.")
      + paso("Tensión crítica", al(rf"F_e=\frac{{\pi^2E}}{{(L/r)^2}}={fm(Fe,1)}\MPa", rf"F_{{cr}}=0{{,}}877\,F_e={fm(Fcr,1)}\MPa"), "AISC 360-22 ec. E3-3 ($F_y/F_e>2{,}25$)")
      + paso("Resistencia de las dos planchuelas", al(rf"\phi P_n=2\cdot0{{,}}9\,F_{{cr}}\,b\,t={caja(Pc,'kN',1)}\ \ge F_s={fm(Fs_nu,1)}\kN\quad\text{{\cumple}}"), "AISC 360-22 E1 y E3 (control)"))
tx.append(r"""
\section{Alternativa descartada: cilindros compensados en serie}
La cotización trae un 70009 y un 70008. Son un par para conectar en serie: el aceite que sale de la cámara anular del primero entra en la cámara de pistón del segundo, y por eso esas dos áreas tienen que ser iguales.
""" + paso("Áreas del par", al(rf"A_{{a}}^{{70009}}={fm(Aa9,0)}\mmc\ \approx\ A_{{p}}^{{70008}}={fm(Ap8,0)}\mmc"), "Fabricante, pág. 7; hydraulic-cylinders.net",
           "Con dos cilindros iguales en serie, el segundo recorrería solo $A_a/A_p=0{,}70$ del primero.")
+ paso("Acortar con las dos cargas tirando", al(r"p_x=\frac{F_{M2}}{A_a^{70009}}" + rf"={fm(px,2)}\MPa", r"p_B=\frac{F_{M2}+p_x\,A_p^{70008}}{A_a^{70008}}" + rf"={fm(pB,2)}\MPa > p_{{max}}"),
       "equilibrio de cada pistón", "Las presiones se suman: la bomba tendría que superar el máximo continuo.")
+ r"""Al alargar, la carga arrastra a los dos cilindros y la cámara entre ellos queda en depresión: cavita y hace falta una válvula de contrabalance. Además, las fugas internas desfasan los cilindros y el par solo se re-sincroniza llegando a fin de carrera, mientras que acá se regula a mitad de carrera (Power \& Motion, Book 2 cap. 22). \textbf{No verifica.}
""")
tx.append(r"""
\section{Supuestos y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Tema & Qué falta & Estado\\\midrule
Perno del 70009 & El catálogo da la horquilla (28) pero no el perno; el vástago es Ø42. Se usó el perno Ø25 y el ojo Ø26 del 70008 & a confirmar con el Fabricante\\
Diferencia entre lados & Diferencia máxima de altura admisible entre los dos lados al regular & a definir (Decisión interna o corrida del Modelo estructural)\\
Colisos de la traba & ISO 5049-1 tabla 12 no trata agujeros ovalados & a confirmar\\
Válvulas y accesorios & Bloqueo doble pilotado, manómetro, mangueras, adaptadores ½″ NPT / ⅜″ BSP & a cotizar (Proveedor)\\\bottomrule
\end{tabularx}\end{center}
\textbf{Pendiente:} revisión independiente.
""")

# =============================================================== documento
pre = PLANTILLA.read_text(encoding="utf-8").split(r"\begin{document}")[0]
for k_, v in dict(titulo="Cilindros de regulación de la punta del redler", subtitulo="Carro del redler · opción pistón",
                  titulo_corto="Cilindros de regulación", rev="0", fecha="21 de diciembre de 2026").items():
    pre = pre.replace(rf"\VAR{{{k_}}}", v)
CAB = r"""
\usepackage{needspace}
\definecolor{banda}{HTML}{EEF4EF}
\newcommand{\okbox}{\fcolorbox{ok}{white}{\scriptsize\bfseries\textcolor{ok}{OK}}}
\newcommand{\chequeo}[6]{\par\needspace{16\baselineskip}\bigskip\noindent
  {\setlength{\fboxsep}{6pt}\colorbox{banda}{\begin{minipage}{\dimexpr\linewidth-12pt}
  \begin{tabularx}{\linewidth}{@{}X l l c c@{}}
  {\large\bfseries #1} & {\scriptsize\color{black!60}Demanda} & {\scriptsize\color{black!60}Capacidad} & {\scriptsize\color{black!60}DCR} & \\[-1pt]
  {\footnotesize\itshape\color{black!65}#2} & {\small #3} & {\small #4} & \textbf{#5} & #6
  \end{tabularx}\end{minipage}}}\par\nopagebreak\medskip}
\newcommand{\paso}[4]{\par\noindent\begin{minipage}{\linewidth}\textbf{\small #1}\par
  \ifx&#2&\else{\small\color{black!75}#2\par}\fi #3
  \ifx&#4&\else\hfill{\footnotesize\itshape\color{black!60}#4}\par\fi\end{minipage}\par\medskip}
""" + TK
porta = r"""\begin{document}
\begin{titlepage}\centering
\IfFileExists{marca/laurus-logo-sin-bajada.pdf}{\includegraphics[width=4.5cm]{marca/laurus-logo-sin-bajada.pdf}\\[0.6cm]}{\vspace*{2.0cm}}
{\color{grua}\rule{\linewidth}{3pt}}\\[10pt]
{\Huge\bfseries \TipoDoc}\\[6pt]{\LARGE \Titulo}\\[4pt]{\large \Subtitulo}\\[8pt]
{\color{grua}\rule{\linewidth}{3pt}}\\[1.0cm]
\small\begin{tabular}{@{}p{7.2cm}cc@{}}\toprule Verificación & DCR & Estado\\\midrule
""" + "".join(f"{('\\textbf{'+c[0]+' · '+c[1]+'}') if i==gob else c[0]+' · '+c[1]} & {fm(c[2]/c[3],2)} & \\cumple\\\\\n" for i, c in enumerate(CHK)) + r"""\bottomrule\end{tabular}\\[0.8cm]
\normalsize\begin{tabular}{rl}
Cargas & ISO 5049-1:1994 (RISA-3D V14 pistón)\\
Cilindros y bomba & Moro Hidráulica (catálogos y cotización 0001-00061588)\\
Cálculo & \texttt{memorias/regulacion-punta-cilindros/rev-0/memoria.py}\\
Elaboró & \Autor\\ Revisión & \Rev{} --- \FechaRev\\
\end{tabular}\vfill
\fcolorbox{warn}{warn!8}{\begin{minipage}{0.88\linewidth}\small\raggedright
\textcolor{warn}{\textbf{CONTIENE PUNTOS A CONFIRMAR}} (sección~\ref{sec:sup}): perno del 70009, diferencia admisible entre lados, colisos de la traba y accesorios. Pendiente de revisión independiente.
\end{minipage}}
\end{titlepage}
\tableofcontents\newpage
"""
doc = pre + CAB + porta + "".join(tx) + r"""
\section{Control de revisiones}
\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 21/12/2026 & Emisión\\\bottomrule\end{tabular}
\end{document}
"""
SAL.mkdir(exist_ok=True)
(SAL / "memoria-cilindros-regulacion.tex").write_text(doc, encoding="utf-8")
env = {**os.environ, "TEXINPUTS": f".:{REPO / 'plantillas'}:"}
for _ in range(2):
    rc = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "memoria-cilindros-regulacion.tex"],
                        cwd=SAL, env=env, stdout=subprocess.PIPE, text=True, errors="ignore")
print("pdflatex rc", rc.returncode, [l for l in rc.stdout.splitlines() if l.startswith("!")][:3])
print("DCR", [(c[0], round(c[2] / c[3], 3)) for c in CHK])
