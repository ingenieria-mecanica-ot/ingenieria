"""Memoria 3 de la testera del carro: soporte del motorreductor. Formato C. Uso: python3 memoria_3.py"""
from math import pi, sqrt, hypot
import numpy as np
from comun import *
M = Memoria(); P, t, ban, fila = M.P, M.t, M.ban, M.fila; n, nt, g, O, OD, TN, TP = c.n, c.nt, c.t, c.O, c.OD, c.TN, c.TP
W = nt.W; Ab = pi * 64; T3, T2 = 'Resistencia: peso con 1.50 y par patinando con 1.20', r'Resistencia: peso, par de placa y empuje lateral con 1.33'
Tc = lambda k: (T3, 1.2) if OD[k]['caso'] == 'III' else (T2, 1.33)
SV = lambda v: r"\begin{Bmatrix}" + r"\\".join(v) + r"\end{Bmatrix}"
def ci(x, d=2):                                                    # número en notación científica para LaTeX
    if x == 0: return '0'
    e = int(np.floor(np.log10(abs(x)))); return fm(x, d) if -2 <= e < 5 else fm(x / 10.**e, d) + r"\cdot10^{" + str(e) + "}"
def mat(A): return r"\begin{bmatrix}" + r"\\".join('&'.join(ci(float(x), 2) for x in f) for f in A) + r"\end{bmatrix}"
t(r"""\section{Objeto, alcance y revisiones}
Se verifica el soporte que toma al motorreductor Lentax KL2 por sus cuatro patas, en la testera motriz del carro del redler. Son dos por carro. También se calcula la fuerza que ese soporte le mete al eje de la rueda.

Fuera del alcance, con memoria propia: eje y rodamientos; cajón de la testera; garra antivuelco.
""" + REV1 + r"""
\section{Normas, criterios e interpretaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Documento & Uso en esta memoria\\\midrule
AISC 360-22 (LRFD) & Resistencia de chapas, cordones y bulones; fatiga por el apéndice 3\\
ISO 5049-1 & Factores de carga: 1.50 en el peso y en la carga de rueda, 1.33 con el empuje de la oblicuidad, 1.20 en el par con la rueda patinando. Fatiga con el caso I (7.1)\\
Lentax, catálogo 723 & Peso, medidas, montaje con patas y eje hueco, y fuerza radial admisible\\
NSK, informe técnico E728 & Cuánto cede el rodamiento, radial y a lo largo\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep1pt
\item \textbf{Un solo cuerpo tomado en dos lugares.} El reductor está sostenido por el eje de la rueda y por el soporte. La estática no alcanza para saber cuánto toma cada uno: hace falta comparar cuánto cede cada lado. Se calcula en la sección 5.
\item \textbf{Envolvente.} Se combinan los dos sentidos de marcha, la rueda cargada o descargada, la luz de armado y el eje con su rigidez, tres y diez veces más flexible. Cada verificación toma el caso que le da el máximo, con todos sus esfuerzos simultáneos.
\item \textbf{Empuje lateral.} El KL2 va apretado al eje por la arandela de la punta, así que se mueve con él a lo largo. Los dos rodamientos sujetan el eje en ese sentido y toman casi todo el empuje de la rueda; al soporte le llega una parte, que se calcula en la sección 5.
\item \textbf{Fatiga con el empuje.} Decide el empuje del caso I. Además se controla la cara vertical como si la mayor oblicuidad del carro se invirtiera en cada movimiento, $0.575\cdot10^6$ veces.
\item \textbf{Modelo de placa.} La flexibilidad del soporte y las tensiones de la cara vertical, que tiene un agujero grande y dos apoyos, salen de un modelo de láminas propio (\texttt{placa.py}). Las demás verificaciones son por estática.
\item \textbf{Bulones de las patas a fatiga.} La carcasa es de fundición. La AISC no da reparto para esa unión, así que el bulón se cuenta con toda la tracción que varía, sin descontar nada por el pretensado.
\end{itemize}

\section{Datos de entrada}
""" + fig('soporte.pdf', .95, 'Soporte del motorreductor. Cotas en milímetros, del CAD.') + r"""
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l l X l@{}}\toprule Pieza & Medida (mm) & Función & Material\\\midrule
Cara vertical & 12.7, 340 de ancho, agujero Ø230 & Rodea la tapa del rodamiento y se abulona a la pared del cajón & F-24\\
Chapa horizontal & 12.7, 270 de ancho & Recibe las cuatro patas del KL2 & F-24\\
Nervios, dos & $9.5\times30$ por abajo, a 10 de los bordes & Rigidizan la chapa horizontal & F-24\\
Cordones & filetes de 6 en todo el contacto & Unen las cuatro chapas & E70\\
Bulones a la pared, cuatro & M16 8.8 a $\pm140$ y $\pm55$ del eje & Pasan la fuerza al cajón, roscados en 19.05 & Clase 8.8\\
Bulones de las patas, cuatro & M16 8.8 a $150\times165$ & Toman el motorreductor & Clase 8.8\\\bottomrule\end{tabularx}\end{center}
F-24: $F_y=235$, $F_u=360$\,MPa. F-36 de la pared: $F_u=490$\,MPa. F-24 según IRAM-IAS U 500-42:2000 (Decisión interna D-94) y F-36 según IRAM-IAS U 500-503:2012, tabla 1 de cada una.
\subsection{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Símbolo & Qué es & Valor & Origen\\\midrule
$G$ & Peso del motorreductor & """ + fm(W, 3) + r"""\,kN & Lentax 723\\
$x_G$ & Del eje de la rueda al centro de gravedad del KL2, a lo largo del riel & """ + fm(nt.XG, 1) + r"""\,mm & Lentax 723\\
$T_p$, $T_r$ & Par de placa y par con la rueda patinando & """ + fm(TN, 0) + r""" y """ + fm(TP, 0) + r"""\,N·m & Memoria de la rueda\\
$H$ & Empuje lateral de la rueda, a lo largo del eje, sin $\nu$ & """ + fm(c.HMOT, 2) + r"""\,kN & RISA V28\\
$F_z$ & Parte del empuje que llega al soporte & sección 5 & Cálculo\\
$x$, $y$, $z$ & A lo largo del riel, hacia arriba y a lo largo del eje & -- & Convención\\
$\delta$ & Cuánto se mueve el eje respecto de la pared & sección 5 & Cálculo\\
$C_s$, $C_e$ & Flexibilidad del soporte y del eje: cuánto ceden por unidad de fuerza & sección 5 & Cálculo\\
$q$ & Fuerzas y momentos entre el reductor y el eje & sección 5 & Cálculo\\
$I_h$, $W_h$ & Inercia y módulo de la chapa horizontal con sus nervios & sección 6 & CAD\\
$W_r$ & El mismo módulo en la raíz, con los nervios recortados por el chaflán & sección 6 & CAD\\
$W_b$ & Módulo de un borde de la chapa con su nervio recortado & sección 6 & CAD\\
DCR & Demanda dividida por capacidad & -- & --\\\bottomrule\end{tabularx}\end{center}
"""); IR = len(M.T); t('')
# --- demanda
d = OD['Fpat']; L4 = np.ix_(c.LIB, c.LIB); CS, CE, q, dl = d['C'][L4], c.CE * d['k'], d['q'], d['d']; e0 = c.ext(W * 1e3, d['T'] * 1e3, d['p'][2]); r0 = (d['C'] @ e0)[c.LIB] - dl
assert np.allclose(np.linalg.solve(CS + CE, r0), q)
t(r"""\section{Demanda: de dónde sale cada fuerza}
\subsection{Fuerzas de afuera}
Son dos: el peso $G$ y la reacción al par del motor. El par que la rueda recibe por el eje hueco vuelve, igual y contrario, sobre la carcasa. El soporte lo toma y lo pasa a la pared del cajón.
\begin{center}\begin{tikzpicture}[x=0.17mm,y=0.17mm,font=\scriptsize]
\fill[blue!8] (-130,-180) rectangle (130,150); \draw (-130,-180) rectangle (130,150); \draw (0,0) circle (30); \node at (-60,60) {KL2};
\fill[gray!35] (-170,-192.7) rectangle (100,-180); \draw (-170,-192.7) rectangle (100,-180); \draw (-150,-192.7) rectangle (-140.5,-222.7); \draw (71,-192.7) rectangle (80.5,-222.7);
\draw[red,thick,-stealth] (-169,60) -- (-169,-60) node[below] {$G$}; \draw[red,thick,-stealth] (60,0) arc (0:270:60); \node[red] at (95,-50) {$T$};
\draw[blue,thick,-stealth] (0,0) -- (0,110) node[right] {$q_y$}; \draw[blue,thick,-stealth] (0,0) -- (105,0) node[above] {$q_x$};
\draw[blue,thick,-stealth] (-110,-300) -- (-110,-230) node[at start,below] {soporte}; \draw[blue,thick,-stealth] (40,-230) -- (40,-300) node[below] {soporte};
\draw[|<->|] (-169,185) -- node[above] {$x_G=169$} (0,185);
\end{tikzpicture}\\{\small\itshape Motorreductor suelto, visto desde la cola del motor. En rojo, las fuerzas de afuera; en azul, las que le hacen el eje ($q$) y el soporte.}\end{center}
\subsection{Movimiento del eje}
Cuando la rueda se carga, el eje baja un poco respecto de la pared: cede el rodamiento, cede la pared y se curva el eje. El soporte está fijo a la pared y no lo acompaña. Entonces el eje empuja al reductor y el reductor empuja al soporte.
""")
DB, DW, TH, FH = c.DB, c.DW, c.TH_, c.FH; rN = max(c.Nw) - min(c.Nw)
P('Corrimiento del rodamiento', al(r"\delta_r=7.7\cdot10^{-5}\,\frac{Q^{0.9}}{l_w^{0.8}}\;\text{por rodillo}\;\Rightarrow\;\Delta\delta_r=" + box(DB - .005, 'mm', 4)), 'NSK E728, sección 5.7, ec. (1); Supuesto S-CR58', r'Se reparte la carga entre 2 hileras de 21 rodillos de 12\,mm de largo y 8.2° de inclinación, con juego de hasta 0.12\,mm y hasta el 60\,\% de la carga en un rodamiento. Vale entre la menor y la mayor carga de rueda, ' + fm(min(c.Nw), 2) + ' y ' + fm(max(c.Nw), 2) + r'\,kN. La primera es de la testera conducida: una rueda motriz varía mucho menos, y contar toda la diferencia es del lado seguro.')
P('Giro del eje en el rodamiento', al(r"\theta=\frac{\Delta N\,(3L^2-b^2)}{48\,E\,I}=\frac{" + fm(rN * 1e3, 0) + r"\,(3\cdot139.8^2-70^2)}{48\cdot200\,000\cdot\pi\,85^4/64}=" + r"\boxed{" + ci(TH) + r"\,\mathrm{rad}}"), 'Viga apoyada con carga repartida en el cubo', r'$L=139.8$ entre rodamientos y $b=70$ de cubo.')
rk = g.ZK - c.ZR
P('Movimiento del eje en el centro del reductor', al(r"\delta_y=\Delta\delta_r+0.005+0.006+\theta\,z_K=" + fm(DB - .005, 4) + r"+0.005+0.006+" + ci(TH) + r"\cdot" + fm(rk, 1) + "=" + box(DB + DW + TH * rk, 'mm', 4), r"\delta_x=" + fm(FH, 4) + r"\,\delta_y=" + box(FH * (DB + DW + TH * rk), 'mm', 4)), 'Supuesto S-CR58; tracción: $2T_p/(D\\,\\Delta N)$', r'0.005 y 0.006 son cotas de lo que ceden el alojamiento y la pared. $z_K=' + fm(rk, 1) + r'$\,mm va del rodamiento al centro del reductor. A lo largo del riel el eje se mueve en proporción a la fuerza de tracción.')
P('Luz de armado', al(r"h=0.03\,\mathrm{mm}\;\Rightarrow\;\theta_x=\frac{0.03}{2\cdot55}\,,\quad\theta_y=\frac{0.03}{2\cdot140}"), 'Supuesto S-CR59, requisito de montaje', 'Luz máxima entre el soporte y la pared en una fila de bulones, que se cierra al apretar. Se prueba en los cuatro sentidos.')
zg, rg_, kg = max(((z, r, k) for z, r, k in c.AX2 if z['mot'] and k == 1.), key=lambda v: v[1][0])
t(r"""\subsection{Empuje lateral que llega al soporte}
Cuando la rueda recibe un empuje de costado, el eje se corre hasta que los rodillos inclinados del rodamiento de ese lado lo frenan. El reductor se corre con él y dobla el soporte. El empuje se reparte entonces entre los dos rodamientos y el soporte, según lo que resiste cada uno.
\\begin{center}\\begin{tikzpicture}[x=0.2mm,y=0.2mm,font=\\scriptsize]
\\draw[fill=gray!15] (-150,-10) rectangle (260,10); \\draw[fill=gray!40] (-35,-70) rectangle (35,70); \\node at (0,85) {rueda};
\\foreach \\x/\\n in {-70/punta,70/motor} {\\draw[fill=blue!15] (\\x-16,10) rectangle (\\x+16,45) (\\x-16,-45) rectangle (\\x+16,-10); \\node at (\\x*1.35,58) {\\n};}
\\draw[fill=blue!8] (150,-50) rectangle (250,50); \\node at (200,30) {KL2}; \\draw[thick] (130,-90) -- (130,-55) (130,-75) -- (240,-75) (240,-75) -- (240,-50); \\node[below] at (185,-78) {soporte};
\\draw[red,thick,-stealth] (-10,-95) -- (60,-95) node[right] {$H$}; \\draw[blue,thick,stealth-] (-125,-28) -- (-86,-28) node[at start,left] {$A_1$}; \\draw[blue,thick,stealth-] (88,-28) -- (125,-28) node[right=-1pt] {$A_2$}; \\draw[blue,thick,stealth-] (255,-62) -- (300,-62) node[right] {$F_z$};
\\end{tikzpicture}\\\\{\\small\\itshape Eje visto de costado. En rojo, el empuje de la rueda; en azul, lo que toman los dos rodamientos y el soporte.}\\end{center}
""".replace('\\\\', '\\'))
P('Equilibrio a lo largo del eje', al(r"H=A_1(u)+A_2(u)+k_s\,(u-u_0)\,,\qquad F_z=k_s\,(u-u_0)"), 'Estática y compatibilidad', r'$u$ es el corrimiento del eje y $u_0$, el que ya tenía al apretar el soporte contra la pared. $A_1$ y $A_2$ son lo que dan los rodamientos, con la fuerza por rodillo de la NSK E728 y los rodillos a 8.2°.')
P('Rigidez del soporte a lo largo del eje', al(r"k_s=\frac{1}{C_{zz}-C_{zr}\,(C_s+C_e)^{-1}\,C_{rz}}=" + box(c.KS[1.] / 1e3, 'kN/mm', 1)), 'Modelo de placa', 'Con el eje unido al reductor. Con el eje tres y diez veces más flexible baja a ' + fm(c.KS[3.] / 1e3, 1) + ' y ' + fm(c.KS[10.] / 1e3, 1) + r'\,kN/mm, y el soporte toma menos.')
P('Error de armado', r'La distancia entre los dos rodamientos en el eje y en el cajón puede diferir hasta $\pm0.10$\,mm, con la dilatación del eje incluida. Se prueban los dos extremos y el centro, con el juego interno del rodamiento montado entre 0.06 y 0.12\,mm.', 'Requisito de fabricación, Supuesto S-CR67')
P('Corrimiento al apretar el soporte', al(r'|u_0|=' + box(c.U_AR, 'mm')), 'Requisito de montaje, Supuesto S-CR67', r'Los bulones del soporte a la pared se aprietan con el carro apoyado en sus ruedas: cada rodamiento lleva 8\,kN o más y queda, como máximo, 1\,kN de empuje lateral. Los rodillos cargados centran el eje. Antes de apretar se rueda el carro unos metros, para soltar el empuje que haya quedado.')
P('Empuje sobre el soporte', al(r"H=" + u(zg['H'] / zg['nu'], 'kN') + r"\;\Rightarrow\;F_z=" + box(c.FZ[1.], 'kN') + r"\,,\qquad u-u_0=\frac{F_z}{k_s}=" + u(c.FZ[1.] / c.KS[1.] * 1e3, 'mm')), 'Mayor de los casos I y II', 'Solo con el empuje del caso I, el soporte recibe ' + fm(c.FZ1[1.], 2) + r'\,kN, y su rango es ' + fm(c.FR[1.], 2) + r'\,kN entre dos estados cualesquiera y ' + fm(c.FRT[1.], 2) + r'\,kN entre estados de traslación. En los de traslación se suma el par del motor; con el carro frenado, el par del freno, ' + fm(c.TFR, 0) + r'\,N·m.')
t(r"""\subsection{Reparto entre el eje y el soporte}
Entre el eje y el reductor hay cinco esfuerzos: $q_x$, $q_y$, $m_x$, $m_y$ y la fuerza a lo largo, $F_z$, que ya se conoce. Los otros cuatro se obtienen con una condición: en el centro del reductor, el soporte y el eje tienen que moverse lo mismo.
""")
P('Condición', al(r"(C_s+C_e)\,q=C_s\,p_0-\delta"), 'Método de las fuerzas; Shigley 11.ª, capítulo 4', r'$p_0$ son el peso y el par, llevados al centro del reductor, y el empuje $F_z$, que entra por la arandela de la punta, en el eje. $C_s$ es la del modelo de placa del soporte; la carcasa se toma rígida. $C_e$ es la del eje entre el rodamiento y el reductor.')
P('Caso que da la mayor fuerza en el eje', al(r"C_s=" + mat(CS), r"C_e=" + mat(CE)), 'Unidades: mm, N y rad', 'Orden de filas y columnas: $x$, $y$, giro en $x$, giro en $y$. Rueda patinando, eje con su rigidez.')
t(r"\small" + al(r"C_s\,p_0-\delta=" + SV([ci(float(x), 3) for x in r0]) + r"\;\Rightarrow\;q=" + SV([fm(q[0] / 1e3, 2) + r"\,\mathrm{kN}", fm(q[1] / 1e3, 2) + r"\,\mathrm{kN}", fm(q[2] / 1e6, 3) + r"\,\mathrm{kN\cdot m}", fm(q[3] / 1e6, 3) + r"\,\mathrm{kN\cdot m}"])) + r"\normalsize" + "\n\n")
ban('Fuerza a lo largo del eje hueco del KL2', 'Fuerza a lo largo del eje hueco', 'Mayor empuje de los casos I y II, sin factor', c.FZ[1.], 7.52)
P('Fuerza a lo largo', al(r"F_z=" + fm(c.FZ[1.], 2) + r"\,\mathrm{kN}\le7.52\,\mathrm{kN}"), 'Lentax 723, KL2 de eje hueco, 21 a 40 rpm')
ban('Fuerza sobre el eje hueco del KL2', 'Fuerza sobre el eje hueco', 'Rueda patinando, sin factor', hypot(q[0], q[1]) / 1e3, 18.8)
P('Fuerza radial', al(r"F=\sqrt{q_x^2+q_y^2}=\sqrt{" + fm(abs(q[0]) / 1e3, 2) + "^2+" + fm(abs(q[1]) / 1e3, 2) + "^2}=" + box(hypot(q[0], q[1]) / 1e3, 'kN') + r"\le18.8\,\mathrm{kN}"), 'Lentax 723, pág. 16, KL2 de eje hueco, 21 a 40 rpm', 'Con el par de placa el máximo es ' + fm(O['Fserv'], 2) + r'\,kN.')
t(r"""\begin{center}\small\begin{tabular}{@{}lc@{}}\toprule Causa, por separado & Fuerza en el eje (kN)\\\midrule
Movimiento del eje por la carga de la rueda & """ + fm(c.PDT, 1) + r"""\\ Par de placa & """ + fm(c.PPT, 1) + r"""\\ Par con la rueda patinando & """ + fm(c.PPP, 1) + r"""\\ Luz de armado de 0.03\,mm & """ + fm(c.PLZ, 1) + r"""\\\bottomrule\end{tabular}\\{\small\itshape Las causas se suman como vectores, con el peso.}\end{center}
\subsection{Esfuerzos que recibe el soporte}
Lo que no toma el eje lo toma el soporte: $p=p_0-q$. En cada sección se llevan esas fuerzas por estática. La tabla da los del caso que gobierna cada verificación. Las fuerzas son de la carga factorizada, y los rangos de fatiga, sin factor.
""")
fz = lambda k: OD[k]; row = lambda nom, k, s: f"{nom} & {fm(fz(k)[s][0] / 1e3, 2)} & {fm(fz(k)[s][1] / 1e3, 2)} & {fm(fz(k)[s][2] / 1e3, 2)} & {fm(fz(k)[s][3] / 1e3, 0)} & {fm(fz(k)[s][4] / 1e3, 0)} & {fm(fz(k)[s][5] / 1e3, 0)}\\\\\n"
t(r"""\begin{center}\footnotesize\setlength{\tabcolsep}{4pt}\begin{tabular}{@{}l cccccc@{}}\toprule Sección & $F_x$ (kN) & $F_y$ (kN) & $F_z$ (kN) & $M_x$ (N·m) & $M_y$ (N·m) & $M_z$ (N·m)\\\midrule
""" + row('Patas, resistencia', 'Epata', 'f') + row('Patas, rango con tracción', 'Hpata', 'f') + row('Patas, deslizamiento', 'Edesl', 'f') + row('Primera fila de patas, resistencia', 'Efila', 'b') + row('Primera fila de patas, rango', 'Rfila', 'b') + row('Chapa horizontal en la raíz, resistencia', 'Ecord', 'a') + row('Chapa horizontal en la raíz, rango', 'Rcord', 'a') + row('Cara vertical, pie de los cordones, resistencia', 'Eplegado', 'e') + row('Cara vertical, pie de los cordones, rango', 'Rplegado', 'e') + row('Cara vertical, eje de la rueda, resistencia', 'Ecara', 'w') + row('Cara vertical, eje de la rueda, rango', 'Rcara', 'w') + row('Bulones a la pared, corte', 'EV', 'w') + r"""\bottomrule\end{tabular}\end{center}
En la raíz, $M_x$ cambia de signo cerca de la cara vertical. Para no quedar del lado inseguro se le suma un tercio del momento de la primera fila de patas.
""")
t(fatiga(('B', 'C', 'D', "E'")))
# --- patas
t(r"\section{Patas y chapa horizontal}" + "\n")
bx, bz, bv, bh, tn, hn, WT, IT, yb_, _a, _n = c.bx, c.bz, c.bv, c.bh, c.tn, c.hn, c.WT, c.IT, c.yb_, c._a, c._n
bh = g.S_X[1] - g.S_X[0]; A1, A2 = bh * g.S_T, 2 * tn * hn; Tf = lambda k: (abs(OD[k]['f'][1]) / 4 + abs(OD[k]['f'][3]) / (2 * bz) + abs(OD[k]['f'][5]) / bx * (1 + OD[k]['Lf'] / 2 / bz)) / 1e3
def pata(k):
    f, Lf = OD[k]['f'], OD[k]['Lf']; return al(r"T=\frac{F_y}{4}+\frac{M_x}{2\,b_z}+\frac{M_z}{b_x}\left(1+\frac{l_f}{2\,b_z}\right)", r"T=\frac{" + fm(abs(f[1]) / 1e3, 2) + r"}{4}+\frac{" + fm(abs(f[3]) / 1e6, 3) + r"}{2\cdot0.165}+\frac{" + fm(abs(f[5]) / 1e6, 3) + r"}{0.150}\left(1+\frac{" + fm(Lf, 1) + r"}{2\cdot165}\right)=" + box(Tf(k), 'kN'))
ban('Bulones de las patas: tracción', 'M16 8.8 de las patas', Tc('Epata')[0], Tf('Epata'), .75 * 600 * Ab / 1e3, fs=(Tc('Epata')[1], .75))
P('Tracción en el bulón más cargado', pata('Epata'), 'Estática', 'Bulones a $b_x=150$ y $b_z=165$. El par lo toma entero la primera fila, más la cupla que la empotra. $l_f$ es el tramo libre hasta la cara vertical.')
P('Resistencia', al(r"\phi R_n=0.75\,F_{nt}\,A_b=0.75\cdot600\cdot" + fm(Ab, 1) + r"\cdot10^{-3}=" + box(.75 * 600 * Ab / 1e3, 'kN')), 'AISC 360-22, J3.7, ec. J3-1 y tabla J3.2')
ban('Patas: que no se separen de la chapa', 'Patas: tracción contra', Tc('Epata')[0], Tf('Epata'), 91.); P('Tracción contra pretensado', al(r"T=" + fm(Tf('Epata'), 2) + r"\,\mathrm{kN}\le T_b=91\,\mathrm{kN}"), 'AISC 360-22, tabla J3.1M, M16 grupo 120')
ban('Bulones de las patas: fatiga', 'M16 de las patas: fatiga', CI, Tf('Hpata') * 1e3 / 157, 48.); P('Parte del ciclo que tracciona el bulón', pata('Hpata'), 'Misma expresión, con el rango de servicio')
P('Rango en la rosca', al(r"S=\frac{T}{A_s}=\frac{" + fm(Tf('Hpata') * 1e3, 0) + "}{157}=" + box(Tf('Hpata') * 1e3 / 157, 'MPa', 1), r"F_{SR}=6900\left(\frac{0.39}{1.2\cdot10^6}\right)^{0.333}=" + fm(6900 * (.39 / 1.2e6)**(1 / 3), 1) + r"\;\Rightarrow\;F_{TH}=48\,\mathrm{MPa}"), 'AISC 360-22, apéndice 3, tabla A-3.1, caso 8.5, categoría G', 'Vale el umbral, porque es mayor. La parte del ciclo que comprime la pata pasa por contacto.')
f = OD['Edesl']['f']; Vd = hypot(f[0] / 4, abs(f[4]) / (2 * hypot(bx, bz)), f[2] / 4) / 1e3; Rd = .85 * .30 * 1.13 * 91. * (1 - Tf('Epata') / (1.13 * 91.))
ban('Patas: deslizamiento sobre la chapa', 'Patas: deslizamiento', Tc('Edesl')[0], Vd, Rd, fs=(Tc('Edesl')[1], .85))
P('Fuerza por bulón', al(r"V=\sqrt{\left(\frac{F_x}{4}\right)^2+\left(\frac{M_y}{2\,d}\right)^2+\left(\frac{F_z}{4}\right)^2}=\sqrt{" + fm(abs(f[0]) / 4e3, 2) + "^2+" + fm(abs(f[4]) / 2 / hypot(bx, bz) / 1e3, 2) + "^2+" + fm(abs(f[2]) / 4e3, 2) + "^2}=" + box(Vd, 'kN')), 'Estática', r'$d=\sqrt{150^2+165^2}=223$\,mm.')
P('Resistencia', al(r"\phi R_n=0.85\,\mu\,D_u\,T_b\left(1-\frac{T}{D_u\,T_b}\right)=0.85\cdot0.30\cdot1.13\cdot91\left(1-\frac{" + fm(Tf('Epata'), 2) + r"}{1.13\cdot91}\right)=" + box(Rd, 'kN')), 'AISC 360-22, J3.9, ec. J3-4, y J3.10, ec. J3-5a', r'Superficie clase A y $\phi=0.85$, por los agujeros holgados del pie. $T$ es la mayor tracción, aunque no sea del mismo caso.')
P('Sección de la chapa horizontal con sus nervios', al(r"\bar y=\frac{A_n\,(12.7+30)/2}{A_h+A_n}=\frac{" + fm(A2, 0) + r"\cdot21.35}{" + fm(A1, 0) + "+" + fm(A2, 0) + "}=" + u(yb_, 'mm'), r"I_h=\sum\left(\frac{b\,h^3}{12}+A\,e^2\right)=" + box(IT, r'mm^4', 0) + r"\,,\quad W_h=\frac{I_h}{12.7/2+30-\bar y}=" + box(WT, 'mm^3', 0)), 'CAD', r'$A_h=270\cdot12.7$ y $A_n=2\cdot9.5\cdot30$.')
P('Sección en la raíz, con el chaflán de los nervios', al(r"A_{nr}=2\cdot9.5\cdot20=" + fm(c._nr, 0) + r"\,\mathrm{mm^2}\,,\quad \bar y_r=\frac{A_{nr}\,(12.7+30+10)/2}{A_h+A_{nr}}=" + u(c._yr, 'mm'), r"I_r=\sum\left(\frac{b\,h^3}{12}+A\,e^2\right)=" + u(c.ITR, 'mm^4', 0) + r"\,,\quad W_r=\frac{I_r}{12.7/2+30-\bar y_r}=" + box(c.WTR, 'mm^3', 0), r"y_b=\frac{9.5\cdot42.7\cdot21.35-9.5\cdot10\cdot17.7}{9.5\cdot32.7}=" + u(c._c, 'mm') + r"\,,\quad W_b=\frac{I_b}{42.7-y_b}=\frac{" + fm(c.WBT * max(c._c, c._h - c._c), 0) + r"}{42.7-y_b}=" + box(c.WBT, 'mm^3', 0)), 'CAD', r'Contra la cara vertical, cada nervio tiene un chaflán de $10\times10$ en el rincón: quedan 20 de sus 30\,mm. $W_r$ es la misma sección con ese descuento. $W_b$ es el de un borde, de 9.5 de ancho y 42.7 de alto, también con el descuento. En la raíz, $A=A_h+A_{nr}$.')
def hor(k, s, net):
    x, y = OD[k][s], float(OD[k]['mt']); W2 = g.S_T * (bh**2 / 6 - (36 * 75.**2 * 2 / bh if net else 0)); a = abs(x[3]) / WT * bh / (bh - 36) if net else abs(x[3]) / c.WTR; b = abs(x[4]) / W2
    z = abs(x[2]) / (A1 + A2 - 36 * g.S_T if net else A1 + c._nr); return a, y, b, a + y + b + z, W2, z
mt_ = lambda k: r"\sigma_T=\frac{M_z}{" + fm(bv, 1) + r"}\,\frac{l_f}{2\,W_b}=" + u(float(OD[k]['mt']), 'MPa', 2)
def hv(k, s, net, cap=None):
    a, y, b, tot, W2, z = hor(k, s, net); x = OD[k][s]
    return al(mt_(k), r"\sigma=\frac{M_x}{" + ("W_h" if net else "W_r") + "}" + (r"\cdot\frac{270}{270-36}" if net else '') + r"+\sigma_T+\frac{M_y}{W_y}+\frac{F_z}{A}=\frac{" + ci(abs(x[3]), 1) + "}{" + fm(WT if net else c.WTR, 0) + "}" + (r"\cdot1.154" if net else '') + "+" + fm(y, 2) + r"+\frac{" + ci(abs(x[4]), 1) + "}{" + fm(W2, 0) + "}+" + fm(z, 2) + "=" + box(tot, 'MPa', 1)), tot
tx, v = hv('Efila', 'b', True); ban('Chapa horizontal en la primera fila de patas: flexión', 'Chapa horizontal con sus nervios', Tc('Efila')[0], v, 211.5, fs=(Tc('Efila')[1], .9))
P('Tensión', tx, 'AISC 360-22, F, suma elástica; $\\phi F_y=0.90\\cdot235$', 'Se descuentan los dos agujeros Ø18. El par $M_z$ lo toman los dos bordes con su nervio, como dos vigas empotradas en las puntas. En la raíz, contra la cara vertical, da ' + fm(O['Echapa'], 1) + r'\,MPa.')
tx, v = hv('Rfila', 'b', True); ban('Chapa horizontal en la primera fila de patas: fatiga', 'Chapa horizontal en la primera', CI, v); P('Rango de tensión', tx, 'AISC 360-22, tabla A-3.1, categoría D')
tx, v = hv('Rchapa', 'a', False); ban('Raíz de los filetes de la chapa horizontal: fatiga', 'Chapa horizontal, raíz', CI, v); P('Rango en la chapa', tx, 'Misma expresión, contra la cara vertical')
P('Rango admisible en la raíz de dos filetes', al(r"R_{FIL}=\frac{0.103+1.24\,(w/t)}{t^{0.167}}=\frac{0.103+1.24\cdot(6/12.7)}{12.7^{0.167}}=" + fm(c._rf, 3), r"F_{SR}=6900\,R_{FIL}\left(\frac{4.4}{1.2\cdot10^6}\right)^{0.333}=" + box(c._rf * 6900 * (4.4 / 1.2e6)**(1 / 3), 'MPa', 1)), "AISC 360-22, apéndice 3, ec. A-3-5M y A-3-6M, categoría C''")
ban('Donde termina el cordón del nervio: fatiga', 'Chapa horizontal donde termina', CI, v); P('Rango en la chapa', al(r"S=" + box(v, 'MPa', 1)), 'Raíz de los filetes, misma expresión', r'El cordón que une el nervio con la chapa horizontal termina en el chaflán, a 10\,mm de la cara vertical. Se usa el rango de la raíz, que es mayor.')
P('Rango admisible', al(r"F_{SR}=6900\left(\frac{0.39}{1.2\cdot10^6}\right)^{0.333}=" + box(c.fsr("E'"), 'MPa', 1)), "AISC 360-22, tabla A-3.1, caso 3.3, categoría E'; Interpretación S-CR68", "La norma describe el extremo de un cordón longitudinal en un agujero de acceso. Es el detalle más parecido, con su categoría más baja.")
# --- cordones
t(r"\section{Cordones}" + "\n")
LC, yc, ICx, ICy, CD = c.LC, c.yc_, c.ICx, c.ICy, c.CD
P('Resistencia por milímetro', al(r"\phi r_w=0.75\cdot0.6\cdot480\cdot0.707\cdot5=" + box(.45 * 480 * .707 * 5, 'N/mm', 1), r"\text{nervio de 9.5, compartido por dos filetes}:\;0.75\cdot0.6\cdot360\cdot\frac{9.5}{2}=" + u(.45 * 360 * 4.75, 'N/mm', 1), r"\text{chapas de 12.7, dos filetes}:\;0.75\cdot0.6\cdot360\cdot\frac{12.7}{2}=" + u(.45 * 360 * 6.35, 'N/mm', 0)), 'AISC 360-22, J2.2b(c), J2.4 y J4.2', r'Los cordones de los nervios miden 20\,mm, menos de cuatro catetos ($4\cdot6=24$). Por eso se cuentan con un cateto de un cuarto de su largo, 5\,mm, y ese valor se usa en todo el grupo contra la cara vertical. En los cordones entre nervio y chapa horizontal, de cateto 6, vale la del nervio.')
P('Grupo de cordones contra la cara vertical', al(r"L_w=" + u(LC, 'mm', 0) + r"\,,\quad \bar y_w=" + u(yc, 'mm') + r"\,,\quad I_x=" + u(ICx, 'mm^3', 0) + r"\,,\quad I_y=" + u(ICy, 'mm^3', 0)), 'Cordones como líneas; Manual AISC, parte 8', 'Dos cordones de 270 en la chapa horizontal y cuatro de 20 en los nervios, que pierden 10 en el chaflán.')
def cor(k):
    a = OD[k]['a']; mx, tz = a[3] - a[2] * yc, a[5] + a[0] * yc
    f = lambda x, y: (abs(a[2]) / LC + abs(mx * (y - yc)) / ICx + abs(a[4] * x) / ICy, abs(a[0]) / LC + abs(tz * (y - yc)) / (ICx + ICy), abs(a[1]) / LC + abs(tz * x) / (ICx + ICy))
    z = max((f(x, y) for l in CD for x, y in l), key=lambda v: hypot(*v)); return al(r"r_n=\frac{F_z}{L_w}+\frac{M_x\,y}{I_x}+\frac{M_y\,x}{I_y}=" + u(z[0], 'N/mm', 1), r"r_x=\frac{F_x}{L_w}+\frac{M_z\,y}{I_x+I_y}=" + u(z[1], 'N/mm', 1) + r"\,,\quad r_y=\frac{F_y}{L_w}+\frac{M_z\,x}{I_x+I_y}=" + u(z[2], 'N/mm', 1), r"r=\sqrt{r_n^2+r_x^2+r_y^2}=" + box(hypot(*z), 'N/mm', 1)), hypot(*z)
def ban2(tit, nom, comb, dem, cap, fs=None):                       # filas cuyo nombre es comienzo de otra
    r = [r for r in c.R if r[1] == nom]; assert len(r) == 1; r = r[0]; assert abs(dem / r[2] - 1) < 2e-3 and abs(cap / r[3] - 1) < 2e-3, (nom, dem, cap, r)
    M.U.append(nom); M.T.append(chequeo(tit, comb, m(u(r[2], r[4])), m(u(r[3], r[4])), r[5])); M.C.append((tit, r[5])); M.FS.append(fs[0] / fs[1] / r[5] if fs else None)
tx, v = cor('Ecord'); ban2('Cordones contra la cara vertical: resistencia', 'Cordones de 6 contra la cara vertical', Tc('Ecord')[0], v, .45 * 480 * .707 * 5, (Tc('Ecord')[1], .75)); P('Fuerza en el punto más cargado', tx, 'Método elástico')
tx, v = cor('Rcord'); ban('Cordones contra la cara vertical: fatiga', 'Cordones de 6 contra la cara vertical: fatiga', CI, v / (.707 * 5)); P('Rango en la garganta', tx, 'Misma expresión, con el rango'); P('Tensión', al(r"S=\frac{r}{0.707\cdot5}=\frac{" + fm(v, 1) + r"}{0.707\cdot5}=" + box(v / .707 / 5, 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría F')
def ras(k): a = OD[k]['a']; Q = A1 * yb_; v = (abs(a[1]) + 2 * abs(a[5]) / bv) * Q / IT / 4 * OD[k]['Lf'] / (OD[k]['Lf'] - 10); return al(r"r=\left(F_y+\frac{2\,M_z}{b_v}\right)\frac{A_h\,\bar y}{4\,I_h}\cdot\frac{l_f}{l_f-10}=\left(" + fm(abs(a[1]), 0) + r"+\frac{2\cdot" + fm(abs(a[5]), 0) + "}{" + fm(bv, 1) + r"}\right)\frac{" + fm(A1, 0) + X + fm(yb_, 3) + r"}{4\cdot" + fm(IT, 0) + r"}\cdot" + fm(OD[k]['Lf'] / (OD[k]['Lf'] - 10), 3) + "=" + box(v, 'N/mm', 1)), v
tx, v = ras('Eras'); ban('Cordones entre nervio y chapa horizontal: resistencia', 'Cordones de 6 entre nervio y chapa horizontal: rasante', Tc('Eras')[0], v, 769.5, fs=(Tc('Eras')[1], .75)); P('Fuerza rasante', tx, 'Flujo de corte $VQ/I$, en cuatro filetes', r'$b_v=' + fm(bv, 1) + r'$\,mm es la distancia entre nervios. El último factor reparte la fuerza del tramo libre $l_f$ en el cordón que queda fuera del chaflán.')
tx, v = ras('Rras'); ban('Cordones entre nervio y chapa horizontal: fatiga', 'Cordones de 6 entre nervio y chapa horizontal: fatiga', CI, v / .707 / 6); P('Rango', tx, 'Misma expresión'); P('Tensión', al(r"S=\frac{" + fm(v, 1) + r"}{0.707\cdot6}=" + box(v / .707 / 6, 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría F')
# --- cara vertical
t(r"\section{Cara vertical y unión con la pared}" + "\n"); cv = c.PL['conv']
t(r"""\subsection{Modelo de placa}
La cara vertical trabaja como una placa con un agujero de Ø230, tomada a los dos costados por los suplementos y sus bulones. Se modela el soporte entero con láminas planas triangulares (flexión DKT y membrana de deformación constante): cara vertical, chapa horizontal y nervios, en el plano medio de cada chapa. El chaflán de los nervios no se modela: baja la rigidez un 0.6\,\% y cambia menos de 1\,\% la tensión en el pie de los cordones. Los suplementos de $51\times154$ se toman empotrados y la carcasa del KL2, rígida. Las cargas entran en el punto donde se cruzan el eje de la rueda y el plano medio del reductor.
\begin{center}\footnotesize\begin{tabular}{@{}cccc@{}}\toprule Malla (mm) & Rigidez a lo largo (kN/mm) & Pie de los cordones (MPa/kN) & Junto a los bulones (MPa/kN)\\\midrule
""" + '\\\\\n'.join(f'{x[0]:.1f} & {x[1]:.2f} & {x[2]:.1f} & {x[3]:.1f}' for x in cv) + r"""\\\bottomrule\end{tabular}\\{\small\itshape Convergencia, con 1\,kN a lo largo del eje y el reductor sin tomar por el eje. Se usa la malla de 5\,mm.}\end{center}
""" + fig('placa.pdf', .72, 'Cara vertical, tensión equivalente en el caso que gobierna la resistencia (MPa). Vista desde el motor; en gris, los suplementos.'))
def vm_(k):
    p = OD[k]['pr']; return [np.sqrt(S[:, 0]**2 + S[:, 1]**2 - S[:, 0] * S[:, 1] + 3 * S[:, 2]**2) if k[0] == 'E' else abs(S[:, 0] + S[:, 1]) / 2 + np.hypot((S[:, 0] - S[:, 1]) / 2, S[:, 2]) for S in (c.PL['sup'] @ p, c.PL['inf'] @ p)]
def placa_(k, z):                                                  # máximo, y sus tensiones en el punto
    p = OD[k]['pr']; v_ = vm_(k); j = int(np.argmax([(x * z).max() for x in v_])); i = int(np.argmax(v_[j] * z)); S = (c.PL['sup'], c.PL['inf'])[j][i] @ p; return float(v_[j][i]), S, c.PL['ce'][i]
def pl(k, z):
    v, S, xy = placa_(k, z); f = r"\sigma=\sqrt{\sigma_x^2+\sigma_y^2-\sigma_x\sigma_y+3\tau^2}" if k[0] == 'E' else r"S=\left|\frac{\sigma_x+\sigma_y}{2}\right|+\sqrt{\left(\frac{\sigma_x-\sigma_y}{2}\right)^2+\tau^2}"
    return al(r"\sigma_x=" + fm(S[0], 1) + r"\,,\quad\sigma_y=" + fm(S[1], 1) + r"\,,\quad\tau=" + fm(S[2], 1) + r"\,\mathrm{MPa}", f + "=" + box(v, 'MPa', 1)), v, f'Punto a {abs(xy[0]):.0f} al costado y {abs(xy[1]):.0f} por ' + ('debajo' if xy[1] < 0 else 'encima') + ' del centro del agujero.'
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection
fg, ax = plt.subplots(figsize=(6.2, 4.6)); pc = PolyCollection(c.PL['tri'], array=np.maximum(*vm_('Ecara')), cmap='YlOrRd', edgecolors='face', linewidths=.1); ax.add_collection(pc)
for x in (-140, 140):
    ax.add_patch(plt.Rectangle((x - 25.5, -77), 51, 154, fill=False, ec='.35', lw=1.2))
    for y in (-55, 55): ax.add_patch(plt.Circle((x, y), 8, fc='white', ec='.35', lw=1))
ax.set_xlim(-180, 180); ax.set_ylim(-180, 95); ax.set_aspect('equal'); ax.set_xlabel('x, a lo largo del riel (mm)'); ax.set_ylabel('y (mm)'); [ax.spines[k].set_visible(False) for k in ('top', 'right')]; fg.colorbar(pc, ax=ax, label='MPa', shrink=.8); fg.tight_layout(); fg.savefig(H / 'memoria-3/placa.pdf'); plt.close(fg)
OB_ = r'Control: mayor oblicuidad invertida en cada movimiento, sin $\nu$'; PIE, CARA, CARF = c.PL['pie'], c.CARA, c.CARF
tx, v, nt_ = pl('Eplegado', PIE); ban('Cara vertical en el pie de los cordones: flexión', 'Cara vertical en el pie de los cordones: flexión', Tc('Eplegado')[0], v, 211.5, fs=(Tc('Eplegado')[1], .9)); P('Tensión equivalente', tx, 'Modelo de placa; AISC 360-22, F11, $\\phi F_y=211.5$\\,MPa', nt_)
tx, v, nt_ = pl('Rplegado', PIE); ban('Cara vertical en el pie de los cordones: fatiga', 'Cara vertical en el pie de los cordones: fatiga', CI, v); P('Rango principal', tx, 'AISC 360-22, tabla A-3.1, categoría C', nt_)
tx, v, nt_ = pl('Splegado', PIE); ban('Cara vertical en el pie de los cordones: control con oblicuidad', 'Cara vertical, control con oblicuidad invertida en cada movimiento: pie', OB_, v); P('Rango principal', tx, 'AISC 360-22, tabla A-3.1, categoría C, con $0.575\\cdot10^6$ ciclos', nt_)
tx, v, nt_ = pl('Ecara', CARA); ban('Cara vertical junto a los bulones: flexión', 'Cara vertical junto a los bulones a la pared: flexión', Tc('Ecara')[0], v, 211.5, fs=(Tc('Ecara')[1], .9)); P('Tensión equivalente', tx, 'Modelo de placa; AISC 360-22, F11', nt_ + ' Es el pico contra el borde del suplemento.')
tx, v, nt_ = pl('Rcara', CARF); ban('Cara vertical junto a los bulones: fatiga', 'Cara vertical junto a los bulones a la pared: fatiga', CI, v); P('Rango principal', tx, 'AISC 360-22, tabla A-3.1, caso 2.1, categoría B; Supuesto S-CR62', nt_ + ' Se lee a más de 5\\,mm del borde del suplemento: ahí el modelo empotra la placa y la tensión crece sin límite al afinar la malla. Los bulones van pretensados y se verifica que no deslicen.')
tx, v, nt_ = pl('Scara', CARF); ban('Cara vertical junto a los bulones: control con oblicuidad', 'Cara vertical, control con oblicuidad invertida en cada movimiento: junto', OB_, v); P('Rango principal', tx, 'AISC 360-22, tabla A-3.1, caso 2.1, categoría B, con $0.575\\cdot10^6$ ciclos', nt_)
w = OD['EV']['w']; EV = (hypot(w[0], w[1]) / 4 + abs(w[5]) / (4 * c.LB4)) / 1e3; w2 = OD['ET']['w']; ET = (abs(w2[2]) / 4 + abs(w2[3]) / 220 + abs(w2[4]) / 560) / 1e3
ban('Bulones a la pared: corte', 'M16 a la pared: corte', Tc('EV')[0], EV, .945 * .75 * 360 * Ab / 1e3, fs=(Tc('EV')[1], .75)); P('Corte en el bulón más cargado', al(r"V=\frac{\sqrt{F_x^2+F_y^2}}{4}+\frac{M_z}{4\,r}=\frac{" + fm(hypot(w[0], w[1]) / 1e3, 2) + r"}{4}+\frac{" + fm(abs(w[5]) / 1e6, 3) + r"}{4\cdot0.1504}=" + box(EV, 'kN')), 'Estática', r'$r=\sqrt{140^2+55^2}=150.4$\,mm.')
P('Resistencia', al(r"\phi R_n=0.945\cdot0.75\,F_{nv}\,A_b=0.945\cdot0.75\cdot360\cdot" + fm(Ab, 1) + r"\cdot10^{-3}=" + box(.945 * .75 * 360 * Ab / 1e3, 'kN')), 'AISC 360-22, J3.7 y J3.2', 'El 0.945 descuenta los 9.6\\,mm de relleno entre el soporte y la pared, alma de 4.8 más suplemento de 4.8: $1-0.0154\\,(t-6)$, J5.2.')
fn = min(600., 780 - 600 / 270 * EV * 1e3 / Ab); ban('Bulones a la pared: tracción con corte', 'M16 a la pared: tracción', Tc('ET')[0], ET, .75 * fn * Ab / 1e3, fs=(Tc('ET')[1], .75)); P('Tracción y resistencia', al(r"T=\frac{F_z}{4}+\frac{M_x}{4\cdot55}+\frac{M_y}{4\cdot140}=\frac{" + fm(abs(w2[2]) / 1e3, 2) + r"}{4}+\frac{" + fm(abs(w2[3]) / 1e6, 3) + r"\cdot10^3}{220}+\frac{" + fm(abs(w2[4]) / 1e6, 3) + r"\cdot10^3}{560}=" + box(ET, 'kN'), r"F'_{nt}=1.3\cdot600-\frac{600}{0.75\cdot360}\,\frac{V}{A_b}=" + u(780 - 600 / 270 * EV * 1e3 / Ab, 'MPa', 0) + r"\le600\;\Rightarrow\;\phi R_n=" + u(.75 * fn * Ab / 1e3, 'kN')), 'AISC 360-22, J3.8, ec. J3-3a')
rr = .45 * 490 * .875 * pi * 256 / 1e3; ban('Rosca M16 en la pared: barrido', 'M16: barrido de rosca en la pared', Tc('ET')[0], 91 + ET, rr, fs=(1, .75)); P('Pretensado más tracción', al(r"91+" + fm(ET, 2) + "=" + box(91 + ET, 'kN') + r"\,,\quad\phi R_n=0.75\cdot0.6\cdot490\cdot0.875\,\pi\cdot16\cdot16\cdot10^{-3}=" + box(rr, 'kN')), 'AISC 360-22, J4.2, ec. J4-4', 'Roscados en la pared de 19.05, F-36. Se cuentan 16\\,mm de rosca.')
br = .75 * min(2.4 * 16 * 12.7 * 360, 1.2 * 21 * 12.7 * 360) / 1e3; ban('Aplastamiento y desgarro de la cara vertical', 'M16 a la pared: aplastamiento', Tc('EV')[0], EV, br, fs=(Tc('EV')[1], .75)); P('Resistencia', al(r"\phi R_n=0.75\cdot1.2\,l_c\,t\,F_u=0.75\cdot1.2\cdot21\cdot12.7\cdot360\cdot10^{-3}=" + box(br, 'kN')), 'AISC 360-22, J3.11a, ec. J3-6c', 'El borde está a 30: $l_c=30-9$. El aplastamiento, $2.4\\,d\\,t\\,F_u$, es mayor.')
sl = .85 * .50 * 1.13 * .85 * 91 * (1 - ET / 1.13 / 91); ban('Bulones a la pared: deslizamiento', 'M16 a la pared, caras', Tc('EV')[0], EV, sl, fs=(Tc('EV')[1], .85)); P('Resistencia', al(r"\phi R_n=0.85\cdot0.50\cdot1.13\cdot0.85\cdot91\left(1-\frac{" + fm(ET, 2) + r"}{1.13\cdot91}\right)=" + box(sl, 'kN')), 'AISC 360-22, J3.9, ec. J3-4, y J3.10', 'Caras granalladas sin pintar, clase B. Se cuenta $\\phi=0.85$, menor que el de agujeros estándar, y $h_f=0.85$ por los dos rellenos entre caras.')
# --- alma del cajón
t(r"\section{Alma del cajón en los agujeros del soporte}" + "\n"); xb = g.X0 - g.S_B[0]; ub = c.U(max(g.XF - xb, 1.)); A_ = 2 * 220 * 4.8 + 1143 * (1 + ub); dN = c.dN / 1.5; dV = c.DV; sl_ = c.sh(xb, ub, 100.)
y0 = (2112 * 110 + 1143 * 223.175 - 1143 * ub * 3.175) / A_; I_ = 9.6 * 220**3 / 12 + 2112 * (110 - y0)**2 + 1143 * (223.175 - y0)**2 + 1143 * ub * (3.175 + y0)**2; mo = dV * (g.X0 - xb) / 1e3 + 4 * TN / 1e3
def sa(y): return (dN * 1e3 / A_ + mo * 1e6 * abs(y - y0) / I_ + sl_) * 220 / 184
ys = max((-55 - g.YI, 55 - g.YI), key=sa); ban('Alma en los agujeros Ø18: fatiga', 'Alma en los agujeros Ø18, toda', CI, sa(ys))
P('Rango de tensión', al(r"S=\left[\frac{\Delta N}{A}+\frac{(\Delta V\cdot0.140+4\,T_p)\,|y-y_g|}{I}+S_L\right]\frac{220}{220-36}", r"S=\left[\frac{" + fm(dN * 1e3, 0) + "}{" + fm(A_, 0) + r"}+\frac{" + fm(mo, 2) + r"\cdot10^6\cdot" + fm(abs(ys - y0), 1) + "}{" + fm(I_ / 1e6, 2) + r"\cdot10^6}+" + fm(sl_, 1) + r"\right]\cdot1.196=" + box(sa(ys), 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría D', r'Sección a 140 del eje de la rueda, con toda la fuerza en el alma. $\Delta N$, $\Delta V$, el criterio y $S_L$, la tensión por el empuje lateral, son los de la memoria del cajón. $A$, $y_g=' + fm(y0, 1) + r'$ e $I$ cuentan la parte ' + fm(ub, 3) + ' del fondo.')
M.T[IR] = M.resumen()
t(r"""\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X@{}}\toprule ID & Supuesto & Cómo se cierra\\\midrule
S-CR58 & Corrimiento del rodamiento con su alojamiento: """ + fm(DB, 4) + r"""\,mm & Confirmar lo que cede el alojamiento, contado en 0.005\\
S-CR59 & Luz de hasta 0.03\,mm entre el soporte y sus suplementos & Medir con sonda al montar, con el carro sobre sus cuatro ruedas\\
S-CR62 & Suplementos empotrados en el modelo de placa, sin leer los 5\,mm contra su borde a fatiga & Inspección visual de ese borde en el mantenimiento\\
S-CR68 & Fatiga donde termina el cordón del nervio, en el chaflán: caso 3.3 de la tabla A-3.1, categoría E' & Aceptar la interpretación; es la categoría más baja que da ese caso\\
S-CR67 & Error de armado de hasta $\pm0.10$\,mm entre los dos rodamientos, con la dilatación incluida; al apretar el soporte a la pared, 8\,kN o más en cada rodamiento y 1\,kN de costado como máximo & Medir la diferencia en el armado y tornear a medida un alojamiento; rodar el carro unos metros antes de apretar\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep1pt
\item \textbf{Pedido del KL2:} informar la fuerza sobre el eje hueco, """ + fm(O['Fserv'], 1) + r"""\,kN en servicio y """ + fm(O['Fpat'], 1) + r"""\,kN con la rueda patinando, en cualquier dirección, y hasta """ + fm(c.FZ[1.], 1) + r"""\,kN a lo largo del eje. El catálogo pide consultar cuando la fuerza no va hacia la base.
\item \textbf{Montaje:} los bulones del soporte a la pared se aprietan al final, con el carro apoyado en sus ruedas. Si se aprietan con el eje en el aire y corrido a un lado, el soporte recibe más empuje que el calculado. La base pide suplementos de chapa bajo las patas antes de apretar. Los dos bulones del lado del motor tienen 27\,mm para la llave.
\end{itemize}
\section{Referencias}
\begin{enumerate}\itemsep1pt
\item ANSI/AISC 360-22, \emph{Specification for Structural Steel Buildings}, capítulos F, H y J y apéndice 3.
\item ISO 5049-1, cargas y casos de carga.
\item Lentax, catálogo 723, línea KL: págs. 5, 7, 16, 17, 20 y 50.
\item NSK, informe técnico E728, sección 5.7.
\item Budynas y Nisbett, \emph{Shigley's Mechanical Engineering Design}, 11.ª ed. SI, 2021.
\end{enumerate}
""")
M.cubre((c.SO,))
if __name__ == '__main__':
    M.emite('memoria-3', 'memoria-soporte-motorreductor-carro', dict(titulo='Soporte del motorreductor del carro', subtitulo='Carro del redler · testera motriz, Lentax KL2 tomado por sus cuatro patas', titulo_corto='Soporte del motorreductor del carro'),
            [('Rige', 'AISC 360-22 (LRFD)'), ('Cargas', 'Lentax 723, RISA V28 e ISO 5049-1')], 'memoria_3.py', 'corrimiento del rodamiento, luz y error de armado, y borde de los suplementos.', rev='1', fecha='30 de diciembre de 2026')
