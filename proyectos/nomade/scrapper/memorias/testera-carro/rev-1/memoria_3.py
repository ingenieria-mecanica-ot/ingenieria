"""Memoria 3 de la testera del carro: soporte del motorreductor. Formato C. Uso: python3 memoria_3.py"""
from math import pi, sqrt, hypot
import numpy as np
from comun import *
M = Memoria(); P, t, ban, fila = M.P, M.t, M.ban, M.fila; n, nt, g, O, OD, TN, TP = c.n, c.nt, c.t, c.O, c.OD, c.TN, c.TP
W = nt.W; Ab = pi * 64; T_ = 'Resistencia: peso con 1.50 y par patinando con 1.20'
SV = lambda v: r"\begin{Bmatrix}" + r"\\".join(v) + r"\end{Bmatrix}"
def ci(x, d=2):                                                    # número en notación científica para LaTeX
    if x == 0: return '0'
    e = int(np.floor(np.log10(abs(x)))); return fm(x, d) if -2 <= e < 5 else fm(x / 10.**e, d) + r"\cdot10^{" + str(e) + "}"
def mat(A): return r"\begin{bmatrix}" + r"\\".join('&'.join(ci(float(x), 2) for x in f) for f in A) + r"\end{bmatrix}"
t(r"""\section{Objeto, alcance y revisiones}
Se verifica el soporte que toma al motorreductor Lentax KL2 por sus cuatro patas, en la testera motriz del carro del redler. Son dos por carro. También se calcula la fuerza que ese soporte le mete al eje de la rueda.

Fuera del alcance, con memoria propia: eje y rodamientos; cajón de la testera; garra antivuelco.
""" + REV + r"""
\section{Normas, criterios e interpretaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Documento & Uso en esta memoria\\\midrule
AISC 360-22 (LRFD) & Resistencia de chapas, cordones y bulones; fatiga por el apéndice 3\\
ISO 5049-1 & Factores de carga: 1.50 en el peso y en la carga de rueda, 1.20 en el par con la rueda patinando\\
Lentax, catálogo 723 & Peso, medidas, montaje con patas y eje hueco, y fuerza radial admisible\\
NSK, informe técnico E728 & Corrimiento radial del rodamiento\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep1pt
\item \textbf{Un solo cuerpo tomado en dos lugares.} El reductor está sostenido por el eje de la rueda y por el soporte. La estática no alcanza para saber cuánto toma cada uno: hace falta comparar cuánto cede cada lado. Se calcula en la sección 5.
\item \textbf{Envolvente.} Se combinan los dos sentidos de marcha, la rueda cargada o descargada, la luz de armado y el eje con su rigidez, tres y diez veces más flexible. Cada verificación toma el caso que le da el máximo, con todos sus esfuerzos simultáneos.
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
F-24: $F_y=235$, $F_u=360$\,MPa. F-36 de la pared: $F_u=490$\,MPa. Chapas según IRAM-IAS U 500-42.
\subsection{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Símbolo & Qué es & Valor & Origen\\\midrule
$G$ & Peso del motorreductor & """ + fm(W, 3) + r"""\,kN & Lentax 723\\
$x_G$ & Del eje de la rueda al centro de gravedad del KL2, a lo largo del riel & """ + fm(nt.XG, 1) + r"""\,mm & Lentax 723\\
$T_p$, $T_r$ & Par de placa y par con la rueda patinando & """ + fm(TN, 0) + r""" y """ + fm(TP, 0) + r"""\,N·m & Memoria de la rueda\\
$x$, $y$, $z$ & A lo largo del riel, hacia arriba y a lo largo del eje & -- & Convención\\
$\delta$ & Cuánto se mueve el eje respecto de la pared & sección 5 & Cálculo\\
$C_s$, $C_e$ & Flexibilidad del soporte y del eje: cuánto ceden por unidad de fuerza & sección 5 & Cálculo\\
$q$ & Fuerzas y momentos entre el reductor y el eje & sección 5 & Cálculo\\
$I_h$, $W_h$ & Inercia y módulo de la chapa horizontal con sus nervios & sección 6 & CAD\\
DCR & Demanda dividida por capacidad & -- & --\\\bottomrule\end{tabularx}\end{center}
"""); IR = len(M.T); t('')
# --- demanda
d = OD['Fpat']; L4 = np.ix_(c.LIB, c.LIB); CS, CE, q, dl = d['C'][L4], c.CE * d['k'], d['q'], d['d']; e0 = c.ext(W * 1e3, d['T'] * 1e3); r0 = (d['C'] @ e0)[c.LIB] - dl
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
P('Giro del eje en el rodamiento', al(r"\theta=\frac{\Delta N\,(3L^2-b^2)}{48\,E\,I}=\frac{" + fm(rN * 1e3, 0) + r"\,(3\cdot141.8^2-70^2)}{48\cdot200\,000\cdot\pi\,85^4/64}=" + r"\boxed{" + ci(TH) + r"\,\mathrm{rad}}"), 'Viga apoyada con carga repartida en el cubo', r'$L=141.8$ entre rodamientos y $b=70$ de cubo.')
rk = g.ZK - c.ZR
P('Movimiento del eje en el centro del reductor', al(r"\delta_y=\Delta\delta_r+0.005+0.006+\theta\,z_K=" + fm(DB - .005, 4) + r"+0.005+0.006+" + ci(TH) + r"\cdot" + fm(rk, 1) + "=" + box(DB + DW + TH * rk, 'mm', 4), r"\delta_x=" + fm(FH, 4) + r"\,\delta_y=" + box(FH * (DB + DW + TH * rk), 'mm', 4)), 'Supuesto S-CR58; tracción: $2T_p/(D\\,\\Delta N)$', r'0.005 y 0.006 son cotas de lo que ceden el alojamiento y la pared. $z_K=' + fm(rk, 1) + r'$\,mm va del rodamiento al centro del reductor. A lo largo del riel el eje se mueve en proporción a la fuerza de tracción.')
P('Luz de armado', al(r"h=0.03\,\mathrm{mm}\;\Rightarrow\;\theta_x=\frac{0.03}{2\cdot55}\,,\quad\theta_y=\frac{0.03}{2\cdot140}"), 'Supuesto S-CR59, requisito de montaje', 'Luz máxima entre el soporte y la pared en una fila de bulones, que se cierra al apretar. Se prueba en los cuatro sentidos.')
t(r"""\subsection{Reparto entre el eje y el soporte}
El eje hueco desliza y gira libre sobre el eje. Entre los dos quedan cuatro esfuerzos: $q_x$, $q_y$, $m_x$ y $m_y$. Se obtienen con una condición: en el centro del reductor, el soporte y el eje tienen que moverse lo mismo.
""")
P('Condición', al(r"(C_s+C_e)\,q=C_s\,p_0-\delta"), 'Método de las fuerzas; Shigley 11.ª, capítulo 4', r'$p_0$ son el peso y el par, llevados al centro del reductor. $C_s$ suma la cara vertical y la chapa horizontal con sus nervios, a flexión, corte y torsión; la carcasa se toma rígida. $C_e$ es la del eje entre el rodamiento y el reductor.')
P('Caso que da la mayor fuerza en el eje', al(r"C_s=" + mat(CS), r"C_e=" + mat(CE)), 'Unidades: mm, N y rad', 'Orden de filas y columnas: $x$, $y$, giro en $x$, giro en $y$. Rueda patinando, eje con su rigidez.')
t(r"\small" + al(r"C_s\,p_0-\delta=" + SV([ci(float(x), 3) for x in r0]) + r"\;\Rightarrow\;q=" + SV([fm(q[0] / 1e3, 2) + r"\,\mathrm{kN}", fm(q[1] / 1e3, 2) + r"\,\mathrm{kN}", fm(q[2] / 1e6, 3) + r"\,\mathrm{kN\cdot m}", fm(q[3] / 1e6, 3) + r"\,\mathrm{kN\cdot m}"])) + r"\normalsize" + "\n\n")
ban('Fuerza sobre el eje hueco del KL2', 'Fuerza sobre el eje hueco', 'Rueda patinando, sin factor', hypot(q[0], q[1]) / 1e3, 18.8)
P('Fuerza radial', al(r"F=\sqrt{q_x^2+q_y^2}=\sqrt{" + fm(abs(q[0]) / 1e3, 2) + "^2+" + fm(abs(q[1]) / 1e3, 2) + "^2}=" + box(hypot(q[0], q[1]) / 1e3, 'kN') + r"\le18.8\,\mathrm{kN}"), 'Lentax 723, pág. 16, KL2 de eje hueco, 21 a 40 rpm', 'Con el par de placa el máximo es ' + fm(O['Fserv'], 2) + r'\,kN.')
t(r"""\begin{center}\small\begin{tabular}{@{}lc@{}}\toprule Causa, por separado & Fuerza en el eje (kN)\\\midrule
Movimiento del eje por la carga de la rueda & """ + fm(c.PDT, 1) + r"""\\ Par de placa & """ + fm(c.PPT, 1) + r"""\\ Par con la rueda patinando & """ + fm(c.PPP, 1) + r"""\\ Luz de armado de 0.03\,mm & """ + fm(c.PLZ, 1) + r"""\\\bottomrule\end{tabular}\\{\small\itshape Las causas se suman como vectores, con el peso.}\end{center}
\subsection{Esfuerzos que recibe el soporte}
Lo que no toma el eje lo toma el soporte: $p=p_0-q$. En cada sección se llevan esas fuerzas por estática. La tabla da los del caso que gobierna cada verificación. Las fuerzas son de la carga factorizada, y los rangos de fatiga, sin factor.
""")
fz = lambda k: OD[k]; row = lambda nom, k, s: f"{nom} & {fm(fz(k)[s][0] / 1e3, 2)} & {fm(fz(k)[s][1] / 1e3, 2)} & {fm(fz(k)[s][3] / 1e3, 0)} & {fm(fz(k)[s][4] / 1e3, 0)} & {fm(fz(k)[s][5] / 1e3, 0)}\\\\\n"
t(r"""\begin{center}\small\begin{tabular}{@{}l ccccc@{}}\toprule Sección & $F_x$ (kN) & $F_y$ (kN) & $M_x$ (N·m) & $M_y$ (N·m) & $M_z$ (N·m)\\\midrule
""" + row('Patas, resistencia', 'Epata', 'f') + row('Patas, rango con tracción', 'Hpata', 'f') + row('Patas, deslizamiento', 'Edesl', 'f') + row('Primera fila de patas, resistencia', 'Efila', 'b') + row('Primera fila de patas, rango', 'Rfila', 'b') + row('Chapa horizontal en la raíz, resistencia', 'Ecord', 'a') + row('Chapa horizontal en la raíz, rango', 'Rcord', 'a') + row('Cara vertical, pie de los cordones, resistencia', 'Eplegado', 'e') + row('Cara vertical, pie de los cordones, rango', 'Rplegado', 'e') + row('Cara vertical, eje de la rueda, resistencia', 'Ecara', 'w') + row('Cara vertical, eje de la rueda, rango', 'Rcara', 'w') + row('Bulones a la pared, corte', 'EV', 'w') + r"""\bottomrule\end{tabular}\end{center}
En la raíz, $M_x$ cambia de signo cerca de la cara vertical. Para no quedar del lado inseguro se le suma un tercio del momento de la primera fila de patas.
""")
t(FATIGA)
# --- patas
t(r"\section{Patas y chapa horizontal}" + "\n")
bx, bz, bv, bh, tn, hn, WT, IT, yb_, _a, _n = c.bx, c.bz, c.bv, c.bh, c.tn, c.hn, c.WT, c.IT, c.yb_, c._a, c._n
bh = g.S_X[1] - g.S_X[0]; A1, A2 = bh * g.S_T, 2 * tn * hn; Tf = lambda k: (abs(OD[k]['f'][1]) / 4 + abs(OD[k]['f'][3]) / (2 * bz) + abs(OD[k]['f'][5]) / bx * (1 + OD[k]['Lf'] / 2 / bz)) / 1e3
def pata(k):
    f, Lf = OD[k]['f'], OD[k]['Lf']; return al(r"T=\frac{F_y}{4}+\frac{M_x}{2\,b_z}+\frac{M_z}{b_x}\left(1+\frac{l_f}{2\,b_z}\right)", r"T=\frac{" + fm(abs(f[1]) / 1e3, 2) + r"}{4}+\frac{" + fm(abs(f[3]) / 1e6, 3) + r"}{2\cdot0.165}+\frac{" + fm(abs(f[5]) / 1e6, 3) + r"}{0.150}\left(1+\frac{" + fm(Lf, 1) + r"}{2\cdot165}\right)=" + box(Tf(k), 'kN'))
ban('Bulones de las patas: tracción', 'M16 8.8 de las patas', T_, Tf('Epata'), .75 * 600 * Ab / 1e3, fs=(1.2, .75))
P('Tracción en el bulón más cargado', pata('Epata'), 'Estática', 'Bulones a $b_x=150$ y $b_z=165$. El par lo toma entero la primera fila, más la cupla que la empotra. $l_f$ es el tramo libre hasta la cara vertical.')
P('Resistencia', al(r"\phi R_n=0.75\,F_{nt}\,A_b=0.75\cdot600\cdot" + fm(Ab, 1) + r"\cdot10^{-3}=" + box(.75 * 600 * Ab / 1e3, 'kN')), 'AISC 360-22, J3.7, ec. J3-1 y tabla J3.2')
ban('Patas: que no se separen de la chapa', 'Patas: tracción contra', T_, Tf('Epata'), 91.); P('Tracción contra pretensado', al(r"T=" + fm(Tf('Epata'), 2) + r"\,\mathrm{kN}\le T_b=91\,\mathrm{kN}"), 'AISC 360-22, tabla J3.1M, M16 grupo 120')
ban('Bulones de las patas: fatiga', 'M16 de las patas: fatiga', CI, Tf('Hpata') * 1e3 / 157, 48.); P('Parte del ciclo que tracciona el bulón', pata('Hpata'), 'Misma expresión, con el rango de servicio')
P('Rango en la rosca', al(r"S=\frac{T}{A_s}=\frac{" + fm(Tf('Hpata') * 1e3, 0) + "}{157}=" + box(Tf('Hpata') * 1e3 / 157, 'MPa', 1), r"F_{SR}=6900\left(\frac{0.39}{1.2\cdot10^6}\right)^{0.333}=" + fm(6900 * (.39 / 1.2e6)**(1 / 3), 1) + r"\;\Rightarrow\;F_{TH}=48\,\mathrm{MPa}"), 'AISC 360-22, apéndice 3, tabla A-3.1, caso 8.5, categoría G', 'Vale el umbral, porque es mayor. La parte del ciclo que comprime la pata pasa por contacto.')
f = OD['Edesl']['f']; Vd = hypot(f[0] / 4, abs(f[4]) / (2 * hypot(bx, bz))) / 1e3; Rd = .85 * .30 * 1.13 * 91. * (1 - Tf('Epata') / (1.13 * 91.))
ban('Patas: deslizamiento sobre la chapa', 'Patas: deslizamiento', T_, Vd, Rd, fs=(1.2, .85))
P('Fuerza por bulón', al(r"V=\sqrt{\left(\frac{F_x}{4}\right)^2+\left(\frac{M_y}{2\,d}\right)^2}=\sqrt{" + fm(abs(f[0]) / 4e3, 2) + "^2+" + fm(abs(f[4]) / 2 / hypot(bx, bz) / 1e3, 2) + "^2}=" + box(Vd, 'kN')), 'Estática', r'$d=\sqrt{150^2+165^2}=223$\,mm. $F_z=0$, porque el eje hueco desliza.')
P('Resistencia', al(r"\phi R_n=0.85\,\mu\,D_u\,T_b\left(1-\frac{T}{D_u\,T_b}\right)=0.85\cdot0.30\cdot1.13\cdot91\left(1-\frac{" + fm(Tf('Epata'), 2) + r"}{1.13\cdot91}\right)=" + box(Rd, 'kN')), 'AISC 360-22, J3.9, ec. J3-4, y J3.10, ec. J3-5a', r'Superficie clase A y $\phi=0.85$, por los agujeros holgados del pie. $T$ es la mayor tracción, aunque no sea del mismo caso.')
P('Sección de la chapa horizontal con sus nervios', al(r"\bar y=\frac{A_n\,(12.7+30)/2}{A_h+A_n}=\frac{" + fm(A2, 0) + r"\cdot21.35}{" + fm(A1, 0) + "+" + fm(A2, 0) + "}=" + u(yb_, 'mm'), r"I_h=\sum\left(\frac{b\,h^3}{12}+A\,e^2\right)=" + box(IT, r'mm^4', 0) + r"\,,\quad W_h=\frac{I_h}{12.7/2+30-\bar y}=" + box(WT, 'mm^3', 0)), 'CAD', r'$A_h=270\cdot12.7$ y $A_n=2\cdot9.5\cdot30$.')
def hor(k, s, net):
    x, y = OD[k][s], float(OD[k]['mt']); W2 = g.S_T * (bh**2 / 6 - (36 * 75.**2 * 2 / bh if net else 0)); a = abs(x[3]) / WT * (bh / (bh - 36) if net else 1); b = abs(x[4]) / W2
    return a, y, b, a + y + b, W2
mt_ = lambda k: r"\sigma_T=\frac{M_z}{" + fm(bv, 1) + r"}\,\frac{l_f}{2}\,\frac{6}{t_n\,(h_n+t)^2}=" + u(float(OD[k]['mt']), 'MPa', 2)
def hv(k, s, net, cap=None):
    a, y, b, tot, W2 = hor(k, s, net); x = OD[k][s]
    return al(mt_(k), r"\sigma=\frac{M_x}{W_h}" + (r"\cdot\frac{270}{270-36}" if net else '') + r"+\sigma_T+\frac{M_y}{W_y}=\frac{" + ci(abs(x[3]), 1) + "}{" + fm(WT, 0) + "}" + (r"\cdot1.154" if net else '') + "+" + fm(y, 2) + r"+\frac{" + ci(abs(x[4]), 1) + "}{" + fm(W2, 0) + "}=" + box(tot, 'MPa', 1)), tot
tx, v = hv('Efila', 'b', True); ban('Chapa horizontal en la primera fila de patas: flexión', 'Chapa horizontal con sus nervios', T_, v, 211.5, fs=(1.2, .9))
P('Tensión', tx, 'AISC 360-22, F, suma elástica; $\\phi F_y=0.90\\cdot235$', 'Se descuentan los dos agujeros Ø18. El par $M_z$ lo toman los dos bordes con su nervio, como dos vigas empotradas en las puntas. En la raíz, contra la cara vertical, da ' + fm(O['Echapa'], 1) + r'\,MPa.')
tx, v = hv('Rfila', 'b', True); ban('Chapa horizontal en la primera fila de patas: fatiga', 'Chapa horizontal en la primera', CI, v); P('Rango de tensión', tx, 'AISC 360-22, tabla A-3.1, categoría D')
tx, v = hv('Rchapa', 'a', False); ban('Raíz de los filetes de la chapa horizontal: fatiga', 'Chapa horizontal, raíz', CI, v); P('Rango en la chapa', tx, 'Misma expresión, contra la cara vertical')
P('Rango admisible en la raíz de dos filetes', al(r"R_{FIL}=\frac{0.103+1.24\,(w/t)}{t^{0.167}}=\frac{0.103+1.24\cdot(6/12.7)}{12.7^{0.167}}=" + fm(c._rf, 3), r"F_{SR}=6900\,R_{FIL}\left(\frac{4.4}{1.2\cdot10^6}\right)^{0.333}=" + box(c._rf * 6900 * (4.4 / 1.2e6)**(1 / 3), 'MPa', 1)), "AISC 360-22, apéndice 3, ec. A-3-5M y A-3-6M, categoría C''")
# --- cordones
t(r"\section{Cordones}" + "\n")
LC, yc, ICx, ICy, CD = c.LC, c.yc_, c.ICx, c.ICy, c.CD
P('Resistencia por milímetro', al(r"\phi r_w=0.75\cdot0.6\cdot480\cdot0.707\cdot6=" + u(.45 * 480 * .707 * 6, 'N/mm', 0), r"\text{nervio de 9.5, compartido por dos filetes}:\;0.75\cdot0.6\cdot360\cdot\frac{9.5}{2}=" + box(.45 * 360 * 4.75, 'N/mm', 1), r"\text{chapas de 12.7, dos filetes}:\;0.75\cdot0.6\cdot360\cdot\frac{12.7}{2}=" + u(.45 * 360 * 6.35, 'N/mm', 0)), 'AISC 360-22, J2.4 y J4.2', 'Vale la menor, la del nervio, para todos.')
P('Grupo de cordones contra la cara vertical', al(r"L_w=" + u(LC, 'mm', 0) + r"\,,\quad \bar y_w=" + u(yc, 'mm') + r"\,,\quad I_x=" + u(ICx, 'mm^3', 0) + r"\,,\quad I_y=" + u(ICy, 'mm^3', 0)), 'Cordones como líneas; Manual AISC, parte 8', 'Dos cordones de 270 en la chapa horizontal y cuatro de 30 en los nervios.')
def cor(k):
    a = OD[k]['a']; mx, tz = a[3] - a[2] * yc, a[5] + a[0] * yc
    f = lambda x, y: (abs(mx * (y - yc)) / ICx + abs(a[4] * x) / ICy, abs(a[0]) / LC + abs(tz * (y - yc)) / (ICx + ICy), abs(a[1]) / LC + abs(tz * x) / (ICx + ICy))
    z = max((f(x, y) for l in CD for x, y in l), key=lambda v: hypot(*v)); return al(r"r_n=\frac{M_x\,y}{I_x}+\frac{M_y\,x}{I_y}=" + u(z[0], 'N/mm', 1), r"r_x=\frac{F_x}{L_w}+\frac{M_z\,y}{I_x+I_y}=" + u(z[1], 'N/mm', 1) + r"\,,\quad r_y=\frac{F_y}{L_w}+\frac{M_z\,x}{I_x+I_y}=" + u(z[2], 'N/mm', 1), r"r=\sqrt{r_n^2+r_x^2+r_y^2}=" + box(hypot(*z), 'N/mm', 1)), hypot(*z)
def ban2(tit, nom, comb, dem, cap, fs=None):                       # filas cuyo nombre es comienzo de otra
    r = [r for r in c.R if r[1] == nom]; assert len(r) == 1; r = r[0]; assert abs(dem / r[2] - 1) < 2e-3 and abs(cap / r[3] - 1) < 2e-3, (nom, dem, cap, r)
    M.U.append(nom); M.T.append(chequeo(tit, comb, m(u(r[2], r[4])), m(u(r[3], r[4])), r[5])); M.C.append((tit, r[5])); M.FS.append(fs[0] / fs[1] / r[5] if fs else None)
tx, v = cor('Ecord'); ban2('Cordones contra la cara vertical: resistencia', 'Cordones de 6 contra la cara vertical', T_, v, 769.5, (1.2, .75)); P('Fuerza en el punto más cargado', tx, 'Método elástico')
tx, v = cor('Rcord'); ban('Cordones contra la cara vertical: fatiga', 'Cordones de 6 contra la cara vertical: fatiga', CI, v / (.707 * 6)); P('Rango en la garganta', tx, 'Misma expresión, con el rango'); P('Tensión', al(r"S=\frac{r}{0.707\,w}=\frac{" + fm(v, 1) + r"}{0.707\cdot6}=" + box(v / .707 / 6, 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría F')
def ras(k): a = OD[k]['a']; Q = A1 * yb_; v = (abs(a[1]) + 2 * abs(a[5]) / bv) * Q / IT / 4; return al(r"r=\left(F_y+\frac{2\,M_z}{b_v}\right)\frac{A_h\,\bar y}{4\,I_h}=\left(" + fm(abs(a[1]), 0) + r"+\frac{2\cdot" + fm(abs(a[5]), 0) + "}{" + fm(bv, 1) + r"}\right)\frac{" + fm(A1, 0) + X + fm(yb_, 3) + r"}{4\cdot" + fm(IT, 0) + "}=" + box(v, 'N/mm', 1)), v
tx, v = ras('Eras'); ban('Cordones entre nervio y chapa horizontal: resistencia', 'Cordones de 6 entre nervio y chapa horizontal: rasante', T_, v, 769.5, fs=(1.2, .75)); P('Fuerza rasante', tx, 'Flujo de corte $VQ/I$, en cuatro filetes', r'$b_v=' + fm(bv, 1) + r'$\,mm es la distancia entre nervios.')
tx, v = ras('Rras'); ban('Cordones entre nervio y chapa horizontal: fatiga', 'Cordones de 6 entre nervio y chapa horizontal: fatiga', CI, v / .707 / 6); P('Rango', tx, 'Misma expresión'); P('Tensión', al(r"S=\frac{" + fm(v, 1) + r"}{0.707\cdot6}=" + box(v / .707 / 6, 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría F')
# --- cara vertical
t(r"\section{Cara vertical y unión con la pared}" + "\n"); bn = 2 * (tn + 2 * g.S_T)
def pie(k): e = OD[k]['e']; z = abs(e[3]) / (bn * g.S_T**2 / 6), abs(e[5]) / (g.S_T * bh**2 / 6), abs(e[1]) / bh / g.S_T; return al(r"\sigma=\frac{6\,M_x}{b_n\,t^2}+\frac{6\,M_z}{t\,b^2}+\frac{F_y}{b\,t}=" + "+".join(fm(q_, 2) for q_ in z) + "=" + box(sum(z), 'MPa', 1)), sum(z)
tx, v = pie('Eplegado'); ban('Cara vertical en el pie de los cordones: flexión', 'Cara vertical en el pie de los cordones: flexión', T_, v, 211.5, fs=(1.2, .9)); P('Tensión', tx, 'AISC 360-22, F11; $\\phi F_y=211.5$\\,MPa', r'El momento $M_x$ solo se cuenta en el ancho de los dos nervios, $b_n=2\,(9.5+2\cdot12.7)=' + fm(bn, 1) + r'$\,mm; lo demás, en $b=270$.')
tx, v = pie('Rplegado'); ban('Cara vertical en el pie de los cordones: fatiga', 'Cara vertical en el pie de los cordones: fatiga', CI, v); P('Rango', tx, 'AISC 360-22, tabla A-3.1, categoría C')
xn = c.xn[1]; bl = g.S_W - xn - 18; fe = 1 + 2 * (g.X0 - c.xm) / (g.S_W + xn)
def cara(k): e, w = OD[k]['e'], OD[k]['w']; z = abs(e[3]) * fe / (2 * bl * g.S_T**2 / 6), abs(w[5]) / (bl * g.S_T * (g.S_W + xn)), (abs(w[1]) + abs(w[0])) / (2 * bl * g.S_T); return al(r"\sigma=\frac{6\,M_x\,k_e}{2\,b_c\,t^2}+\frac{M_z}{b_c\,t\,z}+\frac{F_x+F_y}{2\,b_c\,t}=" + "+".join(fm(q_, 1) for q_ in z) + "=" + box(sum(z), 'MPa', 1)), sum(z)
tx, v = cara('Ecara'); ban('Cara vertical a los costados del agujero de la tapa: flexión', 'Cara vertical a los costados del agujero de la tapa', T_, v, 211.5, fs=(1.2, .9)); P('Tensión', tx, 'AISC 360-22, F y H1, suma elástica', r'Cada costado queda con $b_c=170-' + fm(xn, 0) + r'-18=' + fm(bl, 1) + r'$\,mm a la altura de los bulones. $z=' + fm(g.S_W + xn, 0) + r'$\,mm separa los dos costados y $k_e=' + fm(fe, 3) + r'$ cuenta que la chapa horizontal está corrida 35\,mm.')
tx, v = cara('Rcara'); ban('Cara vertical a los costados del agujero de la tapa: fatiga', 'Cara vertical a los costados del agujero: fatiga', CI, v); P('Rango', tx, 'AISC 360-22, tabla A-3.1, categoría D; Supuesto S-CR62')
w = OD['EV']['w']; EV = (hypot(w[0], w[1]) / 4 + abs(w[5]) / (4 * c.LB4)) / 1e3; w2 = OD['ET']['w']; ET = (abs(w2[3]) / 220 + abs(w2[4]) / 560) / 1e3
ban('Bulones a la pared: corte', 'M16 a la pared: corte', T_, EV, .945 * .75 * 360 * Ab / 1e3, fs=(1.2, .75)); P('Corte en el bulón más cargado', al(r"V=\frac{\sqrt{F_x^2+F_y^2}}{4}+\frac{M_z}{4\,r}=\frac{" + fm(hypot(w[0], w[1]) / 1e3, 2) + r"}{4}+\frac{" + fm(abs(w[5]) / 1e6, 3) + r"}{4\cdot0.1504}=" + box(EV, 'kN')), 'Estática', r'$r=\sqrt{140^2+55^2}=150.4$\,mm.')
P('Resistencia', al(r"\phi R_n=0.945\cdot0.75\,F_{nv}\,A_b=0.945\cdot0.75\cdot360\cdot" + fm(Ab, 1) + r"\cdot10^{-3}=" + box(.945 * .75 * 360 * Ab / 1e3, 'kN')), 'AISC 360-22, J3.7 y J3.2', 'El 0.945 descuenta los 9.6\\,mm de relleno entre el soporte y la pared, alma de 4.8 más suplemento de 4.8: $1-0.0154\\,(t-6)$, J5.2.')
fn = min(600., 780 - 600 / 270 * EV * 1e3 / Ab); ban('Bulones a la pared: tracción con corte', 'M16 a la pared: tracción', T_, ET, .75 * fn * Ab / 1e3, fs=(1.2, .75)); P('Tracción y resistencia', al(r"T=\frac{M_x}{4\cdot55}+\frac{M_y}{4\cdot140}=\frac{" + fm(abs(w2[3]) / 1e6, 3) + r"\cdot10^3}{220}+\frac{" + fm(abs(w2[4]) / 1e6, 3) + r"\cdot10^3}{560}=" + box(ET, 'kN'), r"F'_{nt}=1.3\cdot600-\frac{600}{0.75\cdot360}\,\frac{V}{A_b}=" + u(780 - 600 / 270 * EV * 1e3 / Ab, 'MPa', 0) + r"\le600\;\Rightarrow\;\phi R_n=" + u(.75 * fn * Ab / 1e3, 'kN')), 'AISC 360-22, J3.8, ec. J3-3a')
rr = .45 * 490 * .875 * pi * 256 / 1e3; ban('Rosca M16 en la pared: barrido', 'M16: barrido de rosca en la pared', T_, 91 + ET, rr, fs=(1, .75)); P('Pretensado más tracción', al(r"91+" + fm(ET, 2) + "=" + box(91 + ET, 'kN') + r"\,,\quad\phi R_n=0.75\cdot0.6\cdot490\cdot0.875\,\pi\cdot16\cdot16\cdot10^{-3}=" + box(rr, 'kN')), 'AISC 360-22, J4.2, ec. J4-4', 'Roscados en la pared de 19.05, F-36. Se cuentan 16\\,mm de rosca.')
br = .75 * min(2.4 * 16 * 12.7 * 360, 1.2 * 21 * 12.7 * 360) / 1e3; ban('Aplastamiento y desgarro de la cara vertical', 'M16 a la pared: aplastamiento', T_, EV, br, fs=(1.2, .75)); P('Resistencia', al(r"\phi R_n=0.75\cdot1.2\,l_c\,t\,F_u=0.75\cdot1.2\cdot21\cdot12.7\cdot360\cdot10^{-3}=" + box(br, 'kN')), 'AISC 360-22, J3.11a, ec. J3-6c', 'El borde está a 30: $l_c=30-9$. El aplastamiento, $2.4\\,d\\,t\\,F_u$, es mayor.')
sl = .85 * .50 * 1.13 * .85 * 91 * (1 - ET / 1.13 / 91); ban('Bulones a la pared: deslizamiento', 'M16 a la pared, caras', T_, EV, sl, fs=(1.2, .85)); P('Resistencia', al(r"\phi R_n=0.85\cdot0.50\cdot1.13\cdot0.85\cdot91\left(1-\frac{" + fm(ET, 2) + r"}{1.13\cdot91}\right)=" + box(sl, 'kN')), 'AISC 360-22, J3.9, ec. J3-4, y J3.10', 'Caras granalladas sin pintar, clase B. Se cuenta $\\phi=0.85$, menor que el de agujeros estándar, y $h_f=0.85$ por los dos rellenos entre caras.')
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
S-CR62 & Tensiones junto al agujero Ø230 calculadas como viga, sin concentración local & Elementos finitos\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep1pt
\item \textbf{Pedido del KL2:} informar la fuerza sobre el eje hueco, """ + fm(O['Fserv'], 1) + r"""\,kN en servicio y """ + fm(O['Fpat'], 1) + r"""\,kN con la rueda patinando, en cualquier dirección. El catálogo pide consultar cuando la fuerza no va hacia la base.
\item \textbf{Montaje:} la base pide suplementos de chapa bajo las patas antes de apretar. Los dos bulones del lado del motor tienen 27\,mm para la llave.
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
            [('Rige', 'AISC 360-22 (LRFD)'), ('Cargas', 'Lentax 723, RISA V28 e ISO 5049-1')], 'memoria_3.py', 'corrimiento del rodamiento, luz de armado y tensiones junto al agujero de la tapa.')
