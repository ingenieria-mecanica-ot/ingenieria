"""Memoria de cálculo: cilindros hidráulicos de regulación de la punta del redler (opción pistón), formato C.

Fuerzas: Modelo estructural RISA-3D V14 pistón (M131/M132), leídas con carro/v10.py.
Cilindros: catálogo ALECAR «Cilindros Normalizados», línea 6020 (ISO 6020/2). Alternativa y bomba: catálogos Moro Hidráulica y cotización 0001-00061588.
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
sys.path.insert(0, str(Path(__file__).resolve().parent)); from circuito_iso import circuito, tabla_componentes  # símbolos ISO 1219-1
PLANTILLA = REPO / "plantillas" / "plantilla_memoria.tex"
SAL = AQUI / "salida"


def fm(x, d=1):
    return f"{x:,.{d}f}".replace(",", "\u2009").replace(".", "{,}").replace("\u2009", "\\,")


# =============================================================== datos
O = H.main()
D9, d9 = H.CIL['70009']; D8, d8 = H.CIL['70008']
Ap9, Aa9, Ap8, Aa8 = O['70009']['Ap'], O['70009']['Aa'], O['70008']['Ap'], O['70008']['Aa']
P_REC, P_MAX, P_ENS = H.P_REC, H.P_MAX, H.P_ENS              # MPa, Moro (catálogo pág. 2: 120/160/240 kg/cm²)
AL = H.ALECAR; Dc, dc = AL['D'], AL['d']                      # ALECAR 6020 80/36 (pág. 19)
Aa = math.pi / 4 * (Dc ** 2 - dc ** 2); Ap = math.pi / 4 * Dc ** 2
P_NOM, P_MXA = AL['p_nom'], AL['p_max']                       # 16 / 21 MPa (pág. 18)
Aa63 = O['6020-63/28']['Aa']
P_BOMBA = 300 * 0.1                                          # MPa (bomba 60133: 300 bar, catálogo de bombas pág. 11)
Lc, La = AL['Lc'], AL['La']                                  # 524 / 744 mm entre pernos (XC + CE + carrera, págs. 22–23)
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
p_reg = F2 * 1e3 / Aa                                         # MPa, regular con MONT-2
p_desc = 2 * F2 * 1e3 / Aa                                    # MPa, un cilindro con las dos cargas
p_serv = Fs * 1e3 / Aa                                        # MPa, si el aceite sostuviera el servicio
p_desc63 = 2 * F2 * 1e3 / Aa63                                # 6020 63/28 (alternativa)
p_desc9 = 2 * F2 * 1e3 / Aa9                                  # Moro 70009 (alternativa)
J_v = math.pi * dc ** 4 / 64; E_v = H.E_ALECAR
P_pd = H.pandeo_alecar(La) / 1e3                              # kN, retiro de tapa del catálogo (S = 3, Sk = l)
px = F2 * 1e3 / Aa9; pB = (F2 * 1e3 + px * Ap8) / Aa8         # serie 70009 → 70008 acortando
V_mm = 2 * Aa / 1e3                                          # cm³ por mm (dos cilindros, cámara anular)
n_b = 2 * dL * V_mm / 25                                      # bombeadas de 25 cc para todo el rango

CHK = [  # (id, título, demanda, capacidad, unidad, combinación)
    ('C1', 'Presión para regular', p_reg, P_NOM, 'MPa', 'MONT-2 · sin $\\nu$'),
    ('C2', 'Un cilindro con las dos cargas', p_desc, P_NOM, 'MPa', 'MONT-2 · sin $\\nu$'),
    ('C3', 'Presión de la bomba de mano', p_desc, P_BOMBA, 'MPa', 'MONT-2 · sin $\\nu$'),
    ('C4', 'Carrera del cilindro', dL, min(L0 - Lc, La - L0), 'mm', 'regulación $\\pm65$ mm en la punta'),
    ('C5', 'Traba: sección neta', sig_n, FyT, 'MPa', f'{comb_s} · caso III · $\\times\\nu$'),
    ('C6', 'Traba: deslizamiento del M20', V_b, T_b, 'kN', f'{comb_s} · caso III · sin $\\nu$'),
    ('C7', 'Traba a compresión (control)', Fs_nu, Pc, 'kN', 'no ocurre; se verifica igual'),
    ('C8', 'Pandeo del vástago (control)', F2, P_pd, 'kN', 'no ocurre; se verifica igual'),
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


def vinculo():
    """Vínculo regulable visto de costado: cilindro y traba en paralelo entre los mismos dos pernos (esquemático)."""
    return r"""\begin{tikzpicture}[x=0.9cm,y=0.9cm]
\fill[acero!15] (-0.7,-1.4) rectangle (0.5,4.2); \node[rot,anchor=south] at (-0.1,4.25) {torre del carro (tubo 50$\times$50)};
\fill[nueva!15] (8.3,2.7) rectangle (11.6,3.7); \node[rot,anchor=south] at (9.95,3.75) {redler (Tercero)};
\begin{scope}[shift={(0,0.6)},rotate=14.98]
 % cilindro: cuerpo y vástago sobre el eje entre pernos (L = 8,9 en el esquema)
 \draw[cil] (0.3,-0.32) rectangle (4.9,0.32); \draw[lin] (0,0) -- (0.3,0);
 \draw[line width=2.6pt,acero] (4.9,0) -- (8.78,0);
 \node[rot,transform shape] at (2.6,0) {cilindro ALECAR 6020 80/36};
 % traba: planchuela paralela, unida a los mismos pernos
 \draw[line width=2.4pt,ok] (0,0) -- (0,-0.75) -- (8.9,-0.75) -- (8.9,0);
 \fill[ok!70!black] (1.3,-0.75) circle (0.1) (7.6,-0.75) circle (0.1);
 \node[rot,ok!60!black,below,transform shape] at (4.45,-0.85) {traba: 2 planchuelas + M20 en colisos, escala grabada};
 % cota entre pernos
 \draw[lin,thin] (0,0.15) -- (0,1.1); \draw[lin,thin] (8.9,0.15) -- (8.9,1.1);
 \draw[{Stealth}-{Stealth},bad,line width=0.8pt] (0,0.95) -- (8.9,0.95);
 \node[rot,bad,above,transform shape] at (4.45,0.95) {$L_0=633{,}5\pm30{,}6$ mm entre pernos};
 \draw[lin,fill=white] (0,0) circle (0.12); \draw[lin,fill=white] (8.9,0) circle (0.12);
\end{scope}
\node[rot,anchor=east] at (-0.8,0.6) {oreja EN-35\\perno Ø28};
\node[rot,anchor=west] at (11.7,3.2) {lengua PL 1″\\perno Ø28};
\draw[-{Stealth},bad,line width=1.2pt] (10.6,2.7) -- (10.6,1.4); \node[rot,bad,anchor=west] at (10.7,1.8) {la punta tira:\\el vínculo siempre\\trabaja a tracción};
\end{tikzpicture}"""


# =============================================================== texto
tx = []
tx.append(r"""
\section{Objeto, alcance y funcionamiento}
Esta memoria verifica el sistema hidráulico que regula la altura de la punta del redler en la opción pistón del carro: dos cilindros ALECAR de la línea 6020 (ISO 6020/2), uno por lado, entre la torre del carro y el agarre superior del redler, y la traba mecánica que queda en paralelo con cada cilindro.

\textbf{Cómo funciona.} Los cilindros solo se usan en el montaje. Con la traba floja, la bomba de mano mueve los dos cilindros a la vez; cuando las dos escalas de la traba marcan lo mismo se aprietan los M20 de la traba, se descomprimen los cilindros y la traba toma la carga de servicio (Decisión interna D-CR1). En servicio no queda nada hidráulico cargado.

\textbf{Fuera del alcance:} la oreja de la torre, la lengua del agarre superior y sus soldaduras (dimensionamiento del carro con RISA V14), el redler (Tercero) y la fatiga.
\begin{figure}[H]\centering""" + vinculo() + r"""
\caption{Vínculo regulable de un lado (esquemático, sin escala). El cilindro y la traba unen los mismos dos pernos.}\label{fig:vinculo}\end{figure}
""")
tx.append(r"""
\section{Normas y fuentes}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule
Fuente & Uso\\\midrule
ISO 5049-1:1994 & Rige: casos de carga y coeficientes $\nu$ (ya aplicados por el Modelo estructural); sección neta (§5.1); bulones pretensados (§6.3, tablas 12, 13 y 14)\\
ANSI/AISC 360-22 & Control: pandeo de la traba (E3), solo como control de un caso que no ocurre\\
Fabricante: ALECAR & Catálogo «Alecar Cilindros Normalizados», línea 6020 (ISO 6020/2): págs.~18 a 23; pandeo: retiro de tapa\\
Fabricante: Moro Hidráulica & Catálogo de bombas (pág.~11); cilindros (rubro 7 Rev.~1, págs.~2 y 8) y cotización 0001-00061588 (18/12/2026), solo para las alternativas\\
Power \& Motion, \emph{Fluid Power Basics}, Book~2 cap.~22 & Fuente secundaria: métodos de sincronismo; carga descentrada en paralelo; retenciones pilotadas para paradas a mitad de carrera\\
hydraulic-cylinders.net & Fuente secundaria (texto de fabricante): cilindros en serie (\emph{rephasing})\\\bottomrule
\end{tabularx}\end{center}
ISO 4413:2010 (seguridad de sistemas hidráulicos) e ISO/TS 13725:2021 (pandeo de cilindros) aplican al tema pero no están en la bibliografía y no se usan en esta memoria.
""")
tx.append(r"""
\section{Datos de entrada}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule
Símbolo & Dato & Valor & Origen\\\midrule
$D,\ d$ & Diámetro de pistón y de vástago, ALECAR CD 6020 H 80/36/220 & $""" + f"{fm(Dc,0)} / {fm(dc,0)}" + r"""\mm$ & Fabricante (ALECAR), pág.~19\\
$s$ & Carrera (de libre elección, centra $L_0$ en el recorrido) & $""" + f"{fm(AL['carrera'],0)}" + r"""\mm$ & Fabricante, pág.~18; Decisión interna\\
$X_C,\ C_E$ & Perno trasero (montaje H, ISO MP1) a cara del vástago; horquilla EH06 & $""" + f"{fm(AL['XC'],0)} / {fm(AL['CE'],0)}" + r"""\mm$ & Fabricante, págs.~22 y 23\\
$L_c,\ L_a$ & Largo entre pernos cerrado y abierto: $X_C+C_E+s$ y $L_c+s$ & $""" + f"{fm(Lc,0)} / {fm(La,0)}" + r"""\mm$ & Fabricante, págs.~22 y 23\\
$\varnothing$ & Pernos de las dos horquillas (CD f8, CK H9); ranura CB = CM & $""" + f"{fm(AL['CD'],0)}\\ /\\ {fm(AL['CB'],0)}" + r"""\mm$ & Fabricante, págs.~22 y 23\\
$p_{nom},\ p_{max}$ & Presión nominal y máxima de trabajo, línea 6020 & $""" + f"{fm(P_NOM,1)} / {fm(P_MXA,1)}" + r"""\MPa$ & Fabricante, pág.~18\\
$E$ & Módulo del acero para el pandeo del vástago ($2{,}1\cdot10^6$\,kg/cm²) & $""" + f"{fm(E_v,0)}" + r"""\MPa$ & Fabricante, retiro de tapa\\
$p_b$ & Presión máxima de la bomba de mano 60133 (doble efecto, 25 cm³ por bombeada) & $""" + f"{fm(P_BOMBA,1)}" + r"""\MPa$ & Fabricante (bombas, pág.~11)\\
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
Todas verifican. La relación más alta es la de la traba a compresión (C7), un control de un caso que no ocurre. En el cilindro gobierna el que toma solo las dos cargas (C2): por eso se elige el pistón de 80 y no el de 63 (sección~\ref{sec:alt}).
""")
tx.append(r"""
\section{Circuito hidráulico}
El circuito se dibuja con los símbolos de ISO 1219-1 y se ordena según ISO 1219-2:1995 §4.3.5: la fuente de energía abajo a la izquierda, los elementos de mando hacia arriba y los actuadores arriba. Cada componente lleva un código; la tabla siguiente los identifica.
""" + tabla_componentes() + r"""
\textbf{Cómo trabaja.} La bomba manual (1.2) manda aceite por el distribuidor de palanca (1.5). En la posición A el aceite entra a la cámara anular (línea A) y sale de la cámara del pistón (línea B) al depósito: el vínculo se acorta y la punta sube. En cada cilindro, el bloqueo doble pilotado (5) retiene el aceite cuando no se bombea: si se suelta la palanca o se corta una manguera, el cilindro no se mueve. Cada antirretorno del bloqueo abre solo con presión en la línea opuesta (pilotaje cruzado, línea de trazos). La limitadora (1.4) corta la presión de la bomba (300 bar) a 150 bar, por debajo de la presión nominal del cilindro (160 bar) y por encima de lo que pide un cilindro con las dos cargas (""" + fm(p_desc*10,0) + r""" bar, C2).

\textbf{Por qué en paralelo y no en serie.} Los dos cilindros reciben aceite de la misma bomba. Las dos cargas son casi iguales y el redler une las dos puntas, así que se mueven juntos; si uno se adelanta, el redler se tuerce y lo frena. La altura final no la asegura el aceite sino la traba (7): las dos llevan la misma escala grabada, cada 5\,mm junto al coliso, y se confirma con un nivel en la punta. Con las llaves (4) de un lado cerradas se corrige el otro.
\begin{figure}[H]\centering""" + circuito('reg') + r"""
\caption{Montaje, regulando: distribuidor en la posición A (casilla resaltada). La carga tira de los vástagos y la presión queda en la cámara anular (rojo). La traba está floja.}\label{fig:montaje}\end{figure}
\begin{figure}[H]\centering""" + circuito('serv') + r"""
\caption{Fin del montaje: traba apretada (verde), cilindros sin presión, grupo de bomba desacoplado. Después se retiran los cilindros.}\label{fig:servicio}\end{figure}
\textbf{Secuencia en cada montaje.}
\begin{enumerate}[nosep]
\item Acoplar el grupo de bomba (2), abrir las cuatro llaves (4) y aflojar los M20 de las dos trabas.
\item Palanca en la posición A y bombear de a poco (""" + fm(V_mm / 1e0, 1) + r"""\,cm³ por milímetro de los dos cilindros: una bombeada mueve unos """ + fm(25 / V_mm, 0) + r"""\,mm), mirando las dos escalas.
\item Si un lado se adelanta, cerrar sus llaves y seguir con el otro.
\item Soltar la palanca: vuelve al centro y los bloqueos (5) retienen el aceite. Con las dos escalas iguales y el nivel controlado, apretar los M20 de las dos trabas.
\item Descargar los cilindros: palanca en la posición B y bombear despacio solo hasta que el manómetro (3) marque cero. La presión en la línea B abre los antirretornos de la línea A, la cámara anular se vacía al depósito y la carga pasa a la traba.
\item Palanca al centro (A, B y T unidos: todo a cero), desacoplar (2) y retirar los cilindros: en servicio no queda aceite en el camino de la carga (Decisión interna D-CR1).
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
tx.append(chequeo('C1') + paso("Área anular", al(r"A_a=\frac{\pi}{4}\,(D^2-d^2)", rf"=\frac{{\pi}}{{4}}\,({fm(Dc,0)}^2-{fm(dc,0)}^2)={fm(Aa,0)}\mmc"), "Fabricante, pág. 19 (A3 = 40,07 cm²)",
      "La carga tira del vástago: la sostiene el aceite de la cámara del lado del vástago.")
      + paso("Presión para regular", al(r"p=\frac{F_{M2}}{A_a}", rf"=\frac{{{fm(F2*1e3,0)}}}{{{fm(Aa,0)}}}={caja(p_reg,'MPa')}\ ({fm(p_reg*10,0)}\,\mathrm{{bar}})"), "",
             "Se compara con la presión nominal de la línea.")
      + paso("Resultado", al(rf"\frac{{p}}{{p_{{nom}}}}=\frac{{{fm(p_reg,2)}}}{{{fm(P_NOM,1)}}}={fm(p_reg/P_NOM,2)}\ \le 1\quad\text{{\cumple}}"), "Fabricante, pág. 18"))
tx.append(chequeo('C2') + paso("Carga descentrada", al(r"p_1=\frac{2\,F_{M2}}{A_a}", rf"=\frac{{2\cdot{fm(F2*1e3,0)}}}{{{fm(Aa,0)}}}={caja(p_desc,'MPa')}\ ({fm(p_desc*10,0)}\,\mathrm{{bar}})"),
      "Power \\& Motion, Book 2 cap. 22 (fuente secundaria)",
      "En paralelo, si un lado se traba o la carga se corre, un solo cilindro puede tomar las dos cargas.")
      + paso("Resultado", al(rf"\frac{{p_1}}{{p_{{nom}}}}=\frac{{{fm(p_desc,2)}}}{{{fm(P_NOM,1)}}}={fm(p_desc/P_NOM,2)}\ \le 1\quad\text{{\cumple}}"), "Fabricante, pág. 18"))
tx.append(chequeo('C3') + paso("Presión de la bomba", al(rf"p_1={fm(p_desc,2)}\MPa\ \le\ p_b={fm(P_BOMBA,1)}\MPa\quad\text{{\cumple}}"), "Fabricante (bombas, pág. 11)",
      "La bomba tiene que poder dar la presión del caso más cargado."))
tx.append(chequeo('C4') + paso("Recorrido disponible desde el medio", al(rf"\min(L_0-L_c,\ L_a-L_0)=\min({fm(L0-Lc,1)},\ {fm(La-L0,1)})={fm(min(L0-Lc,La-L0),1)}\mm",
      rf"\Delta L={fm(dL,1)}\mm\ \le\ {fm(min(L0-Lc,La-L0),1)}\mm\quad\text{{\cumple}}"), "Fabricante, págs. 22 y 23; CAD",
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
tx.append(chequeo('C8') + paso("Inercia del vástago", al(r"J=\frac{\pi\,d^4}{64}", rf"=\frac{{\pi\cdot{fm(dc,0)}^4}}{{64}}={fm(J_v,0)}\,\mathrm{{mm}}^4"), "",
      "El vínculo nunca se comprime ($N_{min}>0$); si el vástago empujara durante el montaje, no debe pandear. Control de robustez.")
      + paso("Carga máxima a compresión", al(r"F=\frac{\pi^2\,E\,J}{S\,S_k^2}", rf"=\frac{{\pi^2\cdot{fm(E_v,0)}\cdot{fm(J_v,0)}}}{{3\cdot{fm(La,0)}^2}}={caja(P_pd,'kN',1)}"),
             "Fabricante, retiro de tapa (caso 2: $S_k=l=L_a$, $S=3$)",
             "Dos extremos articulados; se toma el largo abierto, el más desfavorable.")
      + paso("Resultado", al(rf"\frac{{F_{{M2}}}}{{F}}=\frac{{{fm(F2,1)}}}{{{fm(P_pd,1)}}}={fm(F2/P_pd,2)}\ \le 1\quad\text{{\cumple}}"), ""))
tx.append(r"""
\section{Alternativas evaluadas}\label{sec:alt}
\begin{center}\small\begin{tabular}{@{}l r r l@{}}\toprule
Cilindro & $A_a$ [mm²] & $p_1$ (C2) & Resultado\\\midrule
ALECAR 6020 63/28 & """ + fm(Aa63,0) + " & $" + fm(p_desc63,2) + r"\MPa$ & " + fm(p_desc63/P_NOM,2) + r""" de $p_{nom}$: \nocumple\\
\textbf{ALECAR 6020 80/36} & """ + fm(Aa,0) + " & $" + fm(p_desc,2) + r"\MPa$ & " + fm(p_desc/P_NOM,2) + r""" de $p_{nom}$: \cumple\\
Moro 70009 (76,2/42) & """ + fm(Aa9,0) + " & $" + fm(p_desc9,2) + r"\MPa$ & " + fm(p_desc9/P_MAX,2) + r""" del máximo continuo de Moro (157 bar)\\\bottomrule
\end{tabular}\end{center}
El Moro 70009 también verifica, pero su catálogo no da el perno ni la conexión del cilindro. La línea ALECAR 6020 trae todas las cotas (ISO 6020/2), los accesorios, la conexión G~¾ y el criterio de pandeo.
""")
tx.append(r"""
\subsection*{Cilindros compensados en serie (descartada)}
La cotización de Moro trae un 70009 y un 70008. Son un par para conectar en serie: el aceite que sale de la cámara anular del primero entra en la cámara de pistón del segundo, y por eso esas dos áreas tienen que ser iguales.
""" + paso("Áreas del par", al(rf"A_{{a}}^{{70009}}={fm(Aa9,0)}\mmc\ \approx\ A_{{p}}^{{70008}}={fm(Ap8,0)}\mmc"), "Fabricante, pág. 8; hydraulic-cylinders.net",
           "Con dos cilindros iguales en serie, el segundo recorrería solo $A_a/A_p=0{,}70$ del primero.")
+ paso("Acortar con las dos cargas tirando", al(r"p_x=\frac{F_{M2}}{A_a^{70009}}" + rf"={fm(px,2)}\MPa", r"p_B=\frac{F_{M2}+p_x\,A_p^{70008}}{A_a^{70008}}" + rf"={fm(pB,2)}\MPa > p_{{max}}"),
       "equilibrio de cada pistón", "Las presiones se suman: la bomba tendría que superar el máximo continuo.")
+ r"""Al alargar, la carga arrastra a los dos cilindros y la cámara entre ellos queda en depresión: cavita y hace falta una válvula de contrabalance. Además, las fugas internas desfasan los cilindros y el par solo se re-sincroniza llegando a fin de carrera, mientras que acá se regula a mitad de carrera (Power \& Motion, Book 2 cap. 22). \textbf{No verifica.}
""")
tx.append(r"""
\section{Supuestos y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
ID & Supuesto & Estado\\\midrule
S-CR12 & Cilindro ALECAR CD 6020 H 80/36/220 con horquilla de vástago EH06 (la Decisión interna D-CR3 fija el Moro 70008; elección pendiente) & a definir\\
S-CR13 & Largo entre pernos $X_C+C_E+s$ armado con las cotas ISO 6020/2 del catálogo; la oreja de la torre y la lengua pasan a perno Ø28 en ranura de 40\,mm (con suplementos) & a confirmar con plano del Fabricante\\
S-CR14 & Diferencia máxima de altura admisible entre los dos lados al regular & a definir\\
S-CR15 & Traba: 2 PL 2½″ × ½″ y un M20 10.9 por planchuela y extremo, un plano de rozamiento; geometría de los colisos sin definir (ISO 5049-1 tabla 12 no trata agujeros ovalados) & a definir\\
S-CR16 & El grupo 60133 incluye la limitadora (1.4) y el distribuidor 4/3 con centro A, B y T unidos; limitadora tarada a 150 bar & a confirmar con el Fabricante\\
S-CR17 & Relación de pilotaje del bloqueo (5): fija la presión en B para descargar y el empuje transitorio $A_p\,p_B$ sobre la traba & a confirmar con el Proveedor\\
S-CR18 & Carrera $\pm30{,}6$\,mm y fuerzas del Modelo estructural V14 calculadas con el vínculo de 678\,mm; el agarre superior de 633,5\,mm (D-CR9) pide una corrida nueva & a verificar\\\bottomrule
\end{tabularx}\end{center}
Además se compran aparte: bloqueos dobles pilotados, manómetro, mangueras y adaptadores G~¾ BSPP (cilindro) a ⅜″ BSP (bomba) (Proveedor).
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
\usepackage{iso1219-tikz}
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
Cilindros & ALECAR, línea 6020 (ISO 6020/2)\\ Bomba & Moro Hidráulica 60133\\
Cálculo & \texttt{memorias/regulacion-punta-cilindros/rev-0/memoria.py}\\
Elaboró & \Autor\\ Revisión & \Rev{} --- \FechaRev\\
\end{tabular}\vfill
\fcolorbox{warn}{warn!8}{\begin{minipage}{0.88\linewidth}\small\raggedright
\textcolor{warn}{\textbf{CONTIENE SUPUESTOS A VERIFICAR}} (sección~\ref{sec:sup}): S-CR12 a S-CR18.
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
