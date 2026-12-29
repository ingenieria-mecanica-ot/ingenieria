"""Memoria 2 de la testera del carro: cajón, cordones y base del larguero. Formato C. Uso: python3 memoria_2.py"""
from math import pi, sqrt, hypot
import re
from comun import *
M = Memoria(); P, t, ban, fila = M.P, M.t, M.ban, M.fila; n, g, TN = c.n, c.t, c.TN
rg = lambda L: max(L) - min(L)
dV, dN = rg(c.Nw), c.dN / 1.5; A, I, yg, y1 = c.AS, c.Ic, c.yg, 226.35; X1 = g.X0 - 1103.3; Mpar = 4 * TN / 1e3
F_E, F_Ep, F_F, F_C = (m(u(c.fsr(k), 'MPa', 1)) for k in ('E', "E'", 'F', 'C'))
e = lambda x: x.replace(' · Piston', '').capitalize()
fr = lambda a, b: r"\frac{" + a + "}{" + b + "}"
t(r"""\section{Objeto, alcance y revisiones}
Se verifica el cajón soldado de la testera del carro del redler, con sus cordones y la base roscada donde se abulona el larguero. El carro lleva dos testeras: la motriz, con los dos motorreductores, y la conducida. El cajón es el mismo en las dos.

Fuera del alcance, con memoria propia: rueda, eje, rodamientos y alojamientos; soporte del motorreductor; garra antivuelco.
""" + REV + r"""
\section{Normas, criterios e interpretaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Documento & Uso en esta memoria\\\midrule
ISO 5049-1 & Cargas, casos y factor $\nu$: 1.50 caso I, 1.33 caso II, 1.20 caso III\\
AISC 360-22 (LRFD) & Resistencia, con la carga multiplicada por $\nu$; fatiga por el apéndice 3, sin $\nu$\\
IRAM-IAS U 500-42 & Chapas F-24 ($F_y=235$, $F_u=360$\,MPa) y F-36 ($F_y=345$, $F_u=490$\,MPa, de 16 a 40\,mm)\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep1pt
\item \textbf{Esfuerzos} (Decisión interna D-CR46): RISA V20 del carro para el cajón y las barras que llegan; RISA V28 del puente para las cargas de rueda. Se usan como salen del reporte.
\item \textbf{Rango de fatiga} (Decisión interna D-CR18): diferencia entre la mayor y la menor carga, dividida por $\nu$. Es una cota, porque junta el extremo mayor y el menor de todas las posiciones.
\item \textbf{Dos caminos en paralelo.} Junto a la rueda la fuerza baja por el alma y por la pared lateral. La estática da el total, no el reparto. Se verifica con toda la fuerza en el alma y, después, con toda la parte de la pared en la pared. Cualquier reparto real queda entre los dos.
\item \textbf{Par del motor.} Entra por el soporte abulonado al alma de afuera: se cuenta entero en ella.
\item \textbf{Ancho del fondo que trabaja cerca de su punta} (Interpretación): el factor $U$ de AISC 360-22, tabla D3.1, caso 4, se usa también a fatiga.
\end{itemize}

\section{Datos de entrada}
""" + fig('alma.pdf', 1.0, 'Alma de afuera de la testera motriz. Cotas en milímetros, del CAD.') + SECCION + r"""
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l l X l@{}}\toprule Pieza & Medida (mm) & Función & Acero\\\midrule
Tapa superior & $180\times6.35$ & Recibe las bridas de la columna y de la diagonal & F-24\\
Almas, dos & $220\times4.8$, separadas 166 entre ejes & Llevan el corte y la flexión & F-24\\
Fondo & $180\times6.35$, termina a 100 del eje de rueda & Cierra el cajón & F-24\\
Paredes laterales, dos & 19.05, soldadas a las almas junto a la rueda & Reciben los alojamientos & F-36\\
Tapa de cabecera & 19.05 & Recibe el golpe contra el tope & F-36\\
Base del larguero & $220\times220\times22.23$ & Cuatro M16 para el larguero, solo en la conducida & F-36\\\bottomrule\end{tabularx}\end{center}
\subsection{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Símbolo & Qué es & Valor & Origen\\\midrule
$A$, $I$ & Área e inercia del cajón: tapa, dos almas y fondo & """ + fm(A, 0) + r"""\,mm², """ + fm(I / 1e6, 2) + r"""$\cdot10^6$\,mm$^4$ & CAD\\
$y_g$ & Altura del centro de la sección sobre el fondo & """ + fm(yg, 1) + r"""\,mm & CAD\\
$\Delta N$ & Rango de la fuerza axial del cajón, sin $\nu$ & """ + fm(dN, 2) + r"""\,kN & RISA V20\\
$\Delta V$ & Rango de la carga de rueda, sin $\nu$ & """ + fm(dV, 2) + r"""\,kN & RISA V28\\
$T_p$ & Par de placa del motorreductor en la rueda & """ + fm(TN, 0) + r"""\,N·m & Lentax 723\\
$R$ & Reacción mayor del rodamiento sobre la pared & """ + fm(n.gR['R'], 2) + r"""\,kN & Memoria de la rueda\\
$w$ & Cateto de un filete & mm & CAD\\
$x$ & Distancia al centro de la testera; la rueda está en 1250 & mm & CAD\\
DCR & Demanda dividida por capacidad & -- & --\\\bottomrule\end{tabularx}\end{center}
"""); IR = len(M.T); t('')
# --- demanda
t(r"""\section{Demanda: de dónde sale cada fuerza}
La rueda empuja hacia arriba en la punta del cajón. La diagonal y la columna lo empujan hacia abajo, y el cajón trabaja a flexión entre la rueda y esas barras. Al cortarlo en una sección $x$ aparecen tres fuerzas internas: axial $N$, corte $V$ y momento $M$.
\begin{center}\begin{tikzpicture}[x=0.075mm,y=0.075mm,font=\scriptsize]
\fill[gray!18] (100,0) rectangle (1440,220); \draw (100,0) rectangle (1440,220); \draw[dashdotted] (100,110) -- (1500,110);
\draw (1250,82) circle (118); \draw[red,thick,-stealth] (1250,-420) -- (1250,-45) node[at start,right] {$V$ rueda (RISA V28)};
\draw[blue,thick,-stealth] (1103,520) -- (1103,230) node[at start,above] {diagonal}; \draw[blue,thick,-stealth] (612,520) -- (612,230) node[at start,above] {columna};
\draw[dashed,thick] (850,-90) -- (850,310) node[above] {corte en $x$};
\draw[|<->|] (850,-170) -- node[below] {$1250-x$} (1250,-170);
\end{tikzpicture}\\{\small\itshape Media testera. En rojo, la fuerza de afuera; en azul, las barras que llegan.}\end{center}
\begin{center}\begin{tikzpicture}[x=0.09mm,y=0.09mm,font=\scriptsize]
\fill[gray!18] (850,0) rectangle (1440,220); \draw (850,0) -- (1440,0) -- (1440,220) -- (850,220); \draw[very thick,blue] (850,-15) -- (850,235);
\draw (1250,82) circle (118); \draw[red,thick,-stealth] (1250,-300) -- (1250,-45) node[at start,right] {rueda}; \draw[red,thick,-stealth] (1103,440) -- (1103,230) node[at start,above] {diagonal};
\draw[blue,thick,-stealth] (840,110) -- (680,110) node[left] {$N$}; \draw[blue,thick,-stealth] (835,190) -- (835,30) node[below] {$V$}; \draw[blue,thick,-stealth] (800,-40) arc (220:140:230); \node[blue] at (715,215) {$M$};
\end{tikzpicture}\\{\small\itshape Lo que queda a la derecha del corte. En azul, las fuerzas internas: son las que la otra parte le hace a esta para que quede en equilibrio.}\end{center}
""")
P('Rango axial', al(r"\Delta N=\frac{N_{max}-N_{min}}{\nu}=\frac{" + fm(c.dN, 2) + r"}{1.50}=" + box(dN, 'kN')), 'RISA V20, barras M2 y M4, combinaciones del caso I', 'Diferencia entre las combinaciones de servicio en un mismo extremo del cajón.')
P('Rango de la carga de rueda', al(r"\Delta V=" + fm(max(c.Nw), 2) + "-" + fm(min(c.Nw), 2) + "=" + box(dV, 'kN')), 'RISA V28, siete posiciones del carro, casos I y II, sin $\\nu$')
P('Rango de tensión en una sección', al(r"S(x,y)=\frac{\Delta N}{A}+\frac{\left[\Delta V\,(1250-x)+4\,T_p+\Delta M_{RISA}\right]\,|y-y_g|}{I}"), 'Resistencia de materiales; AISC 360-22, apéndice 3 §3.1', r'$2\,T_p$ es el rango del par entre arranque y frenado. Se duplica porque entra por un alma sola. $\Delta M_{RISA}$ es el momento del modelo en la sección; entre la rueda y la diagonal vale cero.')
t(FATIGA)
# --- cajón
t(r"\section{Cajón}" + "\n")
gc = n.gC; As, Wv, Wh, _ = n.sec(); Tm = n.T_CAJ
comb = f"RISA V20, combinación {gc['comb']}, rueda {gc['rueda']}"
ban('Cajón junto a la rueda: axial, flexión y par del motor', 'Junto a la rueda', comb, fs=(1.5, .9))
ml, mo, mi = gc['mloc'], max(gc['my'], gc['mz']), min(gc['my'], gc['mz']); sg = gc['Nx'] * 1e3 / As + (ml + mo) * 1e6 / Wv + Tm * 1e3 / Wv + mi * 1e6 / Wh; fila('Junto a la rueda', sg, 211.5); M.U.pop()
P('Momento de la rueda en la brida de la diagonal', al(r"M_r=V\,(1250-1103)=" + fm(gc['N'], 2) + r"\cdot0.147=" + box(ml, 'kN·m')), 'Estática', 'Carga de rueda y esfuerzos de la misma combinación.')
P('Tensión', al(r"\sigma=\frac NA+\frac{M_r+M_o+T_r}{W_v}+\frac{M_h}{W_h}", r"\sigma=\frac{" + fm(gc['Nx'] * 1e3, 0) + "}{" + fm(As, 0) + r"}+\frac{(" + fm(ml, 2) + "+" + fm(mo, 2) + "+" + fm(Tm / 1e3, 2) + r")\cdot10^6}{" + fm(Wv, 0) + r"}+\frac{" + fm(mi, 2) + r"\cdot10^6}{" + fm(Wh, 0) + "}=" + box(sg, 'MPa', 1), r"\phi F_y=0.90\cdot235=211.5\,\mathrm{MPa}"), 'AISC 360-22, F y H1, suma elástica', r'Sección de dos almas y tapa, sin contar el fondo. $M_o$ y $M_h$ son los momentos de RISA y $T_r$ el par con la rueda patinando.')
def sec_fat(tit, clave, cat, exp, izq, val, ref=''):
    ban(tit, clave, CI); fila(clave, val); M.U.pop(); P('Rango de tensión', al(izq + "=" + box(val, 'MPa', 1) + r"\le F_{SR}=" + u(c.fsr(cat), 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría ' + cat + ref, exp)
S = lambda x, y, Ms=0., par=Mpar, k=1.: (dN * 1e3 / A + (dV * (g.X0 - x) / 1e3 + par + Ms) * 1e6 * abs(y - yg) / I * k)
def izq(x, y, Ms=0., par=Mpar): return r"S=\frac{" + fm(dN * 1e3, 0) + "}{" + fm(A, 0) + r"}+\frac{(" + fm(dV * (g.X0 - x) / 1e3, 2) + "+" + fm(par, 2) + ("+" + fm(Ms, 2) if Ms else '') + r")\cdot10^6\cdot" + fm(abs(y - yg), 1) + "}{" + fm(I / 1e6, 2) + r"\cdot10^6}"
sec_fat('Tapa en el extremo de la brida de la columna: fatiga', 'Tapa en el extremo de la brida de la columna', "E'", r'La brida de 28.6 termina de golpe sobre la tapa, en $x=722.5$. El momento de la rueda se toma en la diagonal, donde es máximo, y se le suma $\Delta M_{RISA}=' + fm(c.MR, 2) + r'$\,kN·m.', izq(1103.3, y1, c.MR), S(1103.3, y1, c.MR))
KN = 1 - sum(18 * g.T_AL * (y - g.YI - yg)**2 for y in g.G_Y) / I
v = dN * 1e3 / A + (dV * X1 / 1e3 + Mpar + c.Mc_) * 1e6 * (y1 - yg) / I / KN
sec_fat('Tapa en el extremo de adentro de la brida de la diagonal: fatiga', 'Tapa en el extremo de adentro', "E'", r'En $x=993$. Los dos agujeros Ø18 de la garra están casi en la misma sección: se descuentan de la inercia con el factor ' + fm(KN, 3) + r'. $\Delta M_{RISA}=' + fm(c.Mc_, 2) + r'$\,kN·m.',
        r"S=\frac{" + fm(dN * 1e3, 0) + "}{" + fm(A, 0) + r"}+\frac{(" + fm(dV * X1 / 1e3, 2) + "+" + fm(Mpar, 2) + "+" + fm(c.Mc_, 2) + r")\cdot10^6\cdot" + fm(y1 - yg, 1) + "}{" + fm(KN, 3) + X + fm(I / 1e6, 2) + r"\cdot10^6}", v)
v = dN * 1e3 / A + (dV * .037 + 2 * TN / 1e3) * 1e6 * (y1 - yg) / I
sec_fat('Tapa en el extremo de afuera de la brida de la diagonal: fatiga', 'Tapa en el extremo de la brida de 28.6', "E'", 'La rueda está a 37\\,mm de ese extremo. Acá el par entra repartido en las dos almas, por la tapa.',
        r"S=\frac{" + fm(dN * 1e3, 0) + "}{" + fm(A, 0) + r"}+\frac{(" + fm(dV * .037, 2) + "+" + fm(2 * TN / 1e3, 2) + r")\cdot10^6\cdot" + fm(y1 - yg, 1) + "}{" + fm(I / 1e6, 2) + r"\cdot10^6}", v)
sec_fat('Extremo de la pared lateral: fatiga', 'Extremo de la pared lateral', 'E', 'Donde empieza la chapa de 19.05, en el fondo. El momento se toma en el eje de la brida de la diagonal, donde es máximo.', izq(1103.3, -6.35), S(1103.3, -6.35))
# toda la fuerza en el alma
def sw(x, w): a_ = [(2 * 220 * 4.8, 110.), (180 * 6.35, 223.175), (180 * 6.35 * w, -3.175)]; A_ = sum(a for a, _ in a_); y0 = sum(a * b for a, b in a_) / A_; return A_, y0, 2 * 4.8 * 220**3 / 12 + sum(a * (b - y0)**2 for a, b in a_)
UL = c.U(c.LF)
t(r"\subsection{Primer extremo: toda la fuerza en el alma}" + "\n" + r"El fondo termina en $x=1150$ y la pared empieza en $x=1068$. En esos 82\,mm el fondo le entrega su fuerza al alma. En esta sección la pared se cuenta en cero." + "\n\n")
P('Parte del fondo que trabaja donde empieza la pared', al(r"U=\frac{3\,l^2}{3\,l^2+b^2}\left(1-\frac{\bar x}{l}\right)=\frac{3\cdot82^2}{3\cdot82^2+180^2}\left(1-\frac{2.4}{82}\right)=" + box(UL, '', 3)), 'AISC 360-22, tabla D3.1, caso 4; Interpretación', r'$l$ es el largo de los dos cordones hasta la punta del fondo y $b$ su ancho.')
for tit, cl, x, w, exp in (('Alma donde empieza la pared: fatiga', 'Alma donde empieza la pared', g.XL, UL, 'Sección con la parte $U$ del fondo. Se mira el borde inferior del alma.'), ('Alma donde termina el fondo: fatiga', 'Alma donde termina el fondo', g.XF, 0., 'Sección de dos almas y tapa, sin fondo. Se mira el borde inferior del alma.')):
    a_, y0, i_ = sw(x, w); mo = dV * (g.X0 - x) / 1e3
    sec_fat(tit, cl, 'E', exp + f' $A={fm(a_, 0)}$\\,mm², $y_g={fm(y0, 1)}$\\,mm, $I={fm(i_ / 1e6, 2)}' + r'\cdot10^6$\,mm$^4$.', r"S=\frac{" + fm(dN * 1e3, 0) + "}{" + fm(a_, 0) + r"}+\frac{(" + fm(mo, 2) + "+" + fm(Mpar, 2) + r")\cdot10^6\cdot" + fm(y0, 1) + "}{" + fm(i_ / 1e6, 2) + r"\cdot10^6}", dN * 1e3 / a_ + (mo + Mpar) * 1e6 * y0 / i_)
ban('Fondo–alma bajo la pared, filete de 4: fatiga', 'Fondo–alma, tramo', CI)
a_, y0, i_ = sw(g.XL, UL); sf = dN * 1e3 / a_ + (dV * .182 + Mpar) * 1e6 * (y0 + 3.175) / i_; FF = sf * 180 * 6.35 * UL; fila('Fondo–alma, tramo', FF / (2 * 82 * .707 * 4)); M.U.pop()
P('Fuerza que entrega el fondo', al(r"F_f=S_f\,b\,t\,U=" + fm(sf, 1) + r"\cdot180\cdot6.35\cdot" + fm(UL, 3) + r"\cdot10^{-3}=" + box(FF / 1e3, 'kN')), 'Estática', '$S_f$ es el rango en el medio del fondo, en la misma sección.')
P('Rango en la garganta', al(r"S=\frac{F_f}{2\,l\cdot0.707\,w}=\frac{" + fm(FF, 0) + r"}{2\cdot82\cdot0.707\cdot4}=" + box(FF / (2 * 82 * .707 * 4), 'MPa', 1) + r"\le F_{SR}=" + u(c.fsr('F'), 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría F')
# otro extremo del primero: media vuelta Ø236 y tapa
GR = 'Grupo de cordones por el método elástico; Manual AISC, parte 8'
ban('Pared: cordón de Ø236 y cordón de la tapa, toda la fuerza en el alma: fatiga', 'Pared: Ø236 y tapa', CI)
P('Fuerzas que pasan del alma a cada pared', al(r"N_1=\frac{\Delta N}{2}=" + u(c.N2 / 1e3, 'kN') + r"\,,\quad V_1=\frac{\Delta V}{2}=" + u(c.V2 / 1e3, 'kN'), r"M_1=V_1\cdot118+2\,T_p=" + fm(c.V2 / 1e3, 2) + r"\cdot0.118+" + fm(2 * TN / 1e3, 2) + "=" + box(c.M2 / 1e6, 'kN·m')), 'Estática, sección en $x=1132$', 'Hasta donde empieza el agujero de Ø236 la pared no tomó nada. Toda la fuerza pasa por media vuelta de filete de 4.5 y por el filete de 6 contra la tapa.')
sm, ag = max((c.grupo_cord(c.G0, s * c.N2, c.V2, c.M2, c.XH, c.yn) for s in (1, -1)), key=lambda z: z[0]); fila('Pared: Ø236 y tapa', sm); M.U.pop()
P('Rango en la garganta más cargada', al(r"S=\max\sqrt{\left(\frac{N_1}{A_w}-\frac{M\,y}{J_w}\right)^2+\left(\frac{V_1}{A_w}+\frac{M\,x}{J_w}\right)^2}=" + box(sm, 'MPa', 1) + r"\le F_{SR}=" + u(c.fsr('F'), 'MPa', 1)), GR, f'$A_w={fm(ag, 0)}$\\,mm² es el área de gargantas y $J_w$ su momento polar. $M$ se lleva al baricentro del grupo. El máximo sale de recorrer 600 puntos del cordón en el script.')
# segundo extremo
t(r"\subsection{Segundo extremo: la pared toma toda su parte}" + "\n")
P('Sección completa junto al rincón de la pared', al(r"A_c=" + fm(c.A_, 0) + r"\,\mathrm{mm^2}\,,\quad y_c=" + fm(c.y0, 1) + r"\,\mathrm{mm}\,,\quad I_c=" + fm(c.I_ / 1e6, 2) + r"\cdot10^6\,\mathrm{mm^4}", r"M_x=\Delta V\,(1250-1177)+4\,T_p=" + fm(dV * .073, 2) + "+" + fm(Mpar, 2) + "=" + box(c.Mx / 1e6, 'kN·m')), 'CAD y estática, $x=1177$', 'Dos almas con el agujero de Ø236 descontado, dos paredes de 19.05 y la tapa.')
ban('Rincón R25 amolado de la pared: cajón más empuje lateral, fatiga', 'Rincón R25', CI); s1 = dN * 1e3 / c.A_ + c.Mx * c.y0 / c.I_; s2 = c.SR - s1
mr = c.ra * (g.XE - g.XL); P('Flexión hacia afuera en el rincón', al(r"S_H=\frac{2\,H_s\,m}{h\,t^2/6}=\frac{2\cdot" + fm(c.HS * 1e3, 0) + X + fm(mr, 1) + r"}{220\cdot19.05^2/6}=" + box(2 * c.HS * 1e3 * mr / (220 * 19.05**2 / 6), 'MPa', 1), r"m=\frac{s_2}{s_1+s_2}\,(1177-1068)=\frac{190}{372}\cdot109=" + u(mr, 'mm', 1)), 'Estática; Supuesto S-CR49', r'$s_1=182$ y $s_2=190$ son las distancias de la rueda al diafragma y a la cabecera.'); assert abs(2 * c.HS * 1e3 * mr / (220 * 19.05**2 / 6) - s2) < .1
P('Rango de tensión', al(r"S=\frac{\Delta N}{A_c}+\frac{M_x\,y_c}{I_c}+S_H=" + fm(dN * 1e3 / c.A_, 1) + "+" + fm(c.Mx * c.y0 / c.I_, 1) + "+" + fm(s2, 1) + "=" + box(c.SR, 'MPa', 1) + r"\le F_{SR}=" + u(c.fsr('C'), 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría C', r'$S_H$ es la flexión de la pared fuera de su plano. El empuje lateral de servicio, $H_s=' + fm(c.HS, 2) + r'$\,kN, cambia de sentido y el rango es el doble. El momento se reparte entre el diafragma y la cabecera (Supuesto S-CR49).')
ban('Cordones que le entregan la fuerza a la pared: fatiga', 'Pared: entrega de la fuerza', CI)
P('Parte de la pared', al(r"N_p=\frac{A_p}{2}\left[\frac{\Delta N}{A_c}+\frac{M_x\,(y_c-110)}{I_c}\right]=" + u(c.Np / 1e3, 'kN') + r"\,,\quad M_p=M_x\frac{I_p}{I_c}=" + u(c.Mp_ / 1e6, 'kN·m') + r"\,,\quad V_p=" + u(c.Vp / 1e3, 'kN')), 'Reparto por rigidez de la sección', r'$A_p/2=19.05\cdot220$ e $I_p$ son los de una pared. $V_p$ es el corte repartido por el área que lo toma.')
sm = fila('Pared: entrega de la fuerza')[2]; M.U.pop()
P('Rango en la garganta más cargada', al(r"S=\max\sqrt{\left(\frac{N_p}{A_w}-\frac{M\,y}{J_w}\right)^2+\left(\frac{V_p}{A_w}+\frac{M\,x}{J_w}\right)^2}=" + box(sm, 'MPa', 1) + r"\le F_{SR}=" + u(c.fsr('F'), 'MPa', 1)), GR, f'Tres cordones: vertical de 4.5 en 220, tapa de 6 en {fm(c.Lp, 0)} y fondo de 5 en 82. $A_w={fm(c.Ag, 0)}$\\,mm², $J_w={fm(c.Jg / 1e6, 2)}\\cdot10^6$\\,mm$^4$ y $M={fm(c.MT / 1e6, 2)}$\\,kN·m en el baricentro.')
# estáticas del cajón
ban('Brida de la diagonal de 28.6: flexión entre almas', 'Brida de la diagonal de 28.6', 'RISA V20, diagonales M169 a M172', fs=(1.5, .9))
P('Momento por milímetro de largo', al(r"m_u=\frac{q\,b}{4}=\frac{" + fm(c.QC, 1) + r"\cdot166}{4}\cdot10^{-3}=" + box(c.QC * 166 / 4e3, 'kN·mm/mm', 2), r"\phi m_n=0.9\,F_y\,\frac{t^2}{4}=0.9\cdot345\cdot\frac{28.6^2}{4}\cdot10^{-3}=" + box(.9 * 345 * 28.6**2 / 4e3, 'kN·mm/mm', 2)), 'AISC 360-22, F11, ec. F11-1', r'La cartela de la diagonal apoya en el centro y las almas están a 83 de cada lado. $q$ es la fuerza por milímetro con su momento, en 220 de largo.')
ban('Tapa de cabecera: golpe contra el tope', 'Tapa de cabecera', 'Caso III, paragolpe', fs=(1.2, .9)); F = n.F_T; mu = F * (149.3 / 4 - 7) / 1e3; fila('Tapa de cabecera', mu); M.U.pop()
P('Momento y resistencia', al(r"M_u=F\left(\frac{l}{4}-\frac{a}{8}\right)=" + fm(F, 2) + r"\left(\frac{149.3}{4}-\frac{56}{8}\right)10^{-3}=" + box(mu, 'kN·m'), r"\phi M_n=0.9\cdot345\cdot\frac{56\cdot19.05^2}{4}\cdot10^{-6}=" + box(.9 * 345 * 56 * 19.05**2 / 4e6, 'kN·m')), 'AISC 360-22, F11; fuerza de la memoria del tope de fin del carro', r'$F=1.20\cdot26.6$\,kN repartida en 56 de ancho; $l=149.3$ es la luz entre paredes.')
# --- cordones
t(r"\section{Cordones}" + "\n" + r"Cada filete se controla en su garganta y en las dos piezas que une. El electrodo es E70 ($F_{EXX}=480$\,MPa)." + "\n\n")
aw = lambda w: .75 * .6 * 480 * .707 * w; ab = .75 * .6 * 360 * 4.8
P('Resistencias por milímetro de cordón', al(r"\phi r_w=0.75\cdot0.6\,F_{EXX}\cdot0.707\,w:\quad w=4:\;" + fm(aw(4), 0) + r"\,,\;\;w=4.5:\;" + fm(aw(4.5), 0) + r"\,,\;\;w=5:\;" + fm(aw(5), 0) + r"\ \mathrm{N/mm}", r"\text{alma de 4.8, F-24}:\;0.75\cdot0.6\cdot360\cdot4.8=" + fm(ab, 0) + r"\ \mathrm{N/mm}", r"\text{tapa o fondo de 6.35, F-24}:\;0.75\cdot0.6\cdot360\cdot6.35=" + fm(.75 * .6 * 360 * 6.35, 0) + r"\ \mathrm{N/mm}", r"\text{pared de 19.05, F-36}:\;0.75\cdot0.6\cdot490\cdot19.05=" + fm(.75 * .6 * 490 * 19.05, 0) + r"\ \mathrm{N/mm}"), 'AISC 360-22, J2.4, ec. J2-3 y J4.2, ec. J4-4', 'En todos los cordones con el alma, la tapa o la pared, la garganta es lo más débil.')
fR = n.gR; cR = f"RISA V28, {e(fR['p'])}, combinación {fR['lc']}, rueda {fR['m']}"; q = fR['R'] * 1e3 / (110 * pi)
ban('Pared–alma, media vuelta de Ø236, filete de 4.5: resistencia', 'Pared–alma, media vuelta', cR, q, aw(4.5), fs=(1.5, .75))
P('Fuerza por milímetro', al(r"q=\frac{R}{\pi\,d/2}=\frac{" + fm(fR['R'] * 1e3, 0) + r"}{\pi\cdot220/2}=" + box(q, 'N/mm', 1)), 'Estática', 'Solo trabaja la media vuelta de arriba. Se cuenta con Ø220, menor que el real.')
ban('Pared–alma: fatiga de la garganta', 'Pared–alma: fatiga de la garganta', CI, q / 1.5 / (.707 * 4.5)); P('Rango en la garganta', al(r"S=\frac{q/\nu}{0.707\,w}=\frac{" + fm(q / 1.5, 1) + r"}{0.707\cdot4.5}=" + box(q / 1.5 / (.707 * 4.5), 'MPa', 1) + r"\le" + u(c.fsr('F'), 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría F', 'Se cuenta la reacción mayor completa, como si la rueda se descargara del todo.')
ban('Pared–alma: fatiga del alma', 'Pared–alma: fatiga del alma', CI, q / 1.5 / 4.8); P('Rango en el alma', al(r"S=\frac{q/\nu}{t}=\frac{" + fm(q / 1.5, 1) + r"}{4.8}=" + box(q / 1.5 / 4.8, 'MPa', 1) + r"\le" + u(c.fsr('C'), 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría C')
va, b_, co, x = max(c.D, key=lambda d: c.qb(d[3])); cD = f'RISA V20, diagonal {b_}, combinación {co}'
def Q(x): return abs(x['N']) / 440 * 1e3, abs(x['Mz']) * 1e6 * 3 / 220**2, (abs(x['My']) + abs(x['T'])) * 1e6 / (166 * 220), hypot(x['Vy'], x['Vz']) / 440 * 1e3
z = Q(x); assert abs(sum(z) - c.QB) < 1e-6
ban('Alma–tapa superior bajo la brida de la diagonal, filete de 4: resistencia', 'Alma–tapa superior bajo', cD, sum(z), aw(4), fs=(1.5, .75))
P('Fuerza por milímetro', al(r"q=\frac{N}{2\,l}+\frac{3\,M_z}{l^2}+\frac{M_y+T}{b\,l}+\frac{V}{2\,l}=" + "+".join(fm(k, 1) for k in z) + "=" + box(sum(z), 'N/mm', 1)), 'Estática', r'Dos cordones de $l=220$ separados $b=166$. $N=' + fm(abs(x['N']), 2) + r'$\,kN, $M_z=' + fm(abs(x['Mz']), 3) + r'$, $M_y=' + fm(abs(x['My']), 3) + r'$ y $T=' + fm(abs(x['T']), 3) + r'$\,kN·m, $V=' + fm(hypot(x['Vy'], x['Vz']), 2) + r'$\,kN. Las cuatro partes se suman como si fueran paralelas.')
Lr = max(c.RG.values(), key=lambda L: c.qb({k: rg([x[k] for x in L]) for k in L[0]})); z = Q({k: rg([x[k] for x in Lr]) for k in Lr[0]})
ban('Alma–tapa superior: fatiga de la garganta', 'Alma–tapa superior: fatiga', CI, sum(z) / 1.5 / (.707 * 4)); P('Rango en la garganta', al(r"S=\frac{q_r/\nu}{0.707\,w}=\frac{" + fm(sum(z), 1) + r"/1.50}{0.707\cdot4}=" + box(sum(z) / 1.5 / (.707 * 4), 'MPa', 1) + r"\le" + u(c.fsr('F'), 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría F', r'$q_r$ sale de la misma expresión, con el rango de cada esfuerzo entre las combinaciones del caso I.')
ban('Brida de la diagonal–tapa, contorno, filete de 5: resistencia', 'Brida de la diagonal–tapa', cD, c.QB, aw(5), fs=(1.5, .75)); P('Fuerza por milímetro', al(r"q=" + box(c.QB, 'N/mm', 1)), 'Verificación anterior', 'Se usa la misma fuerza por milímetro, contada solo en los dos lados de 220.')
fH = n.gH; q = c.Hm * c.rb * 1e3 / 150
ban('Pared–tapa superior, filete de 6: empuje lateral', 'Pared–tapa superior', f"RISA V28, {e(fH['p'])}, combinación {fH['lc']}, rueda {fH['m']}", q, aw(5), fs=(1.33, .75)); P('Fuerza por milímetro', al(r"q=\frac{H\,\beta}{l}=\frac{" + fm(c.Hm * 1e3, 0) + X + fm(c.rb, 3) + "}{150}=" + box(q, 'N/mm', 1)), 'Estática; Supuesto S-CR49', r'Parte del empuje lateral que va hacia la cabecera, tomada en 150 de largo. La capacidad se cuenta con un cateto de 5.')
# --- base del larguero
t(r"\section{Base del larguero, testera conducida}" + "\n" + r"El larguero se abulona con 4 M16 a una base de 22.23 soldada entre la tapa y el fondo. La base no se suelda al alma, así que la fuerza va a la tapa y al fondo." + "\n" + fig('base-roscada.pdf', .92, 'Base roscada del larguero. Cotas en milímetros, del CAD.'))
bx = [(k, co, x, c.bl(x)) for k, L in c.LG.items() for co, x in L]; HB, EB = c.HB, c.EB
kb, co, x, b = max(bx, key=lambda z: z[3][2]); mz, my = abs(x['Mz']) + abs(x['Vy']) * EB, abs(x['My']) + abs(x['Vz']) * EB; cb_ = f'RISA V20, larguero {kb[1]}, combinación {co}'
ban('Base–tapa superior, filete de 4: resistencia', 'Base–tapa superior', cb_, b[2], aw(4), fs=(1.5, .75))
bb = (g.YS - c.YC) / HB
P('Momentos en la cara del alma', al(r"M_v=M_z+V_y\,e=" + fm(abs(x['Mz']), 3) + "+" + fm(abs(x['Vy']), 2) + X + fm(EB, 4) + "=" + u(mz, 'kN·m', 3), r"M_h=M_y+V_z\,e=" + fm(abs(x['My']), 3) + "+" + fm(abs(x['Vz']), 2) + X + fm(EB, 4) + "=" + u(my, 'kN·m', 3)), 'Estática', r'$e$ es la distancia del eje de la testera a la cara del alma.')
P('Tiro en la tapa', al(r"F_t=N\,(1-\beta)+\frac{M_v}{h}=" + fm(abs(x['N']), 2) + r"\cdot" + fm(1 - bb, 3) + r"+\frac{" + fm(mz, 3) + "}{0.220}=" + box(b[0], 'kN')), 'Estática', r'$\beta=' + fm(bb, 3) + r'$ es la parte de $N$ que va al fondo, según la altura del centro de los bulones. $h=220$.')
f = my * 1e6 * 3 / 220**2; h_ = hypot(x['Vy'], x['Vz']) * 1e3 / 440 + abs(x['T']) * 1e6 / (220 * HB)
P('Fuerza por milímetro', al(r"q=\sqrt{\left(\frac{F_t}{l}+\frac{3\,M_h}{l^2}\right)^2+\left(\frac{V}{2\,l}+\frac{T}{l\,h}\right)^2}=\sqrt{(" + fm(b[0] * 1e3 / 220, 1) + "+" + fm(f, 1) + ")^2+" + fm(h_, 1) + "^2}=" + box(b[2], 'N/mm', 1)), 'Estática, $l=220$')
b2 = max(bx, key=lambda z: z[3][3]); ban('Base–fondo, filete de 4: resistencia', 'Base–fondo, filete', f'RISA V20, larguero {b2[0][1]}, combinación {b2[1]}', b2[3][3], aw(4), fs=(1.5, .75)); P('Fuerza por milímetro', al(r"F_t'=N\,\beta+\frac{M_v}{h}=" + u(b2[3][1], 'kN') + r"\;\Rightarrow\;q=" + box(b2[3][3], 'N/mm', 1)), 'Misma expresión, con la parte del fondo')
qf = max(b[3] for b in c.QL); ban('Base–fondo: fatiga de la garganta', 'Base–fondo: fatiga', CI, qf / 1.5 / (.707 * 4)); P('Rango en la garganta', al(r"S=\frac{q_r/\nu}{0.707\,w}=\frac{" + fm(qf, 1) + r"/1.50}{0.707\cdot4}=" + box(qf / 1.5 / (.707 * 4), 'MPa', 1) + r"\le" + u(c.fsr('F'), 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría F', 'Con el rango de cada esfuerzo entre las combinaciones del caso I.')
kb, co, x, b = max(bx, key=lambda z: z[3][4]); mz, my = abs(x['Mz']) + abs(x['Vy']) * EB, abs(x['My']) + abs(x['Vz']) * EB; cb_ = f'RISA V20, larguero {kb[1]}, combinación {co}'; Ab = pi * 64
ban('Bulones M16 8.8: tracción con corte', 'M16 8.8: tracción con corte' if False else 'M16 8.8: tracción con corte', cb_, fs=(1.5, .75)) if sum(r[1] == 'M16 8.8: tracción con corte' for r in c.R) == 1 else None
r = [r for r in c.R if r[0] == 'Base del larguero' and r[1].startswith('M16 8.8')][0]
if r[1] not in M.U: M.T.append(chequeo('Bulones M16 8.8: tracción con corte', cb_, m(u(r[2], 'kN')), m(u(r[3], 'kN')), r[5])); M.C.append(('Bulones M16 8.8: tracción con corte', r[5])); M.FS.append(1.5 / .75 / r[5]); M.U.append(r[1])
Tb = abs(x['N']) / 4 + mz / .232 + my / .328; assert abs(Tb - r[2]) < 1e-6; Fn = min(600, 780 - 600 / 270 * c.VB4 * 1e3 / Ab)
P('Tracción en el bulón más cargado', al(r"T_u=\frac N4+\frac{M_v}{2\cdot0.116}+\frac{M_h}{2\cdot0.164}=" + "+".join(fm(k, 2) for k in (abs(x['N']) / 4, mz / .232, my / .328)) + "=" + box(Tb, 'kN')), 'Estática', 'Bulones separados 116 en vertical y 164 en horizontal.')
P('Resistencia con el corte presente', al(r"F'_{nt}=1.3\,F_{nt}-\frac{F_{nt}}{\phi F_{nv}}\,f_{rv}\le F_{nt}\;\Rightarrow\;" + u(Fn, 'MPa', 0), r"\phi R_n=0.75\cdot" + fm(Fn, 0) + X + fm(Ab, 1) + r"\cdot10^{-3}=" + box(.75 * Fn * Ab / 1e3, 'kN')), 'AISC 360-22, J3.8, ec. J3-3a', r'Corte por bulón de ' + fm(c.VB4, 2) + r'\,kN, con la rosca en el plano de corte: $F_{nv}=0.45\cdot800=360$\,MPa.')
assert abs(.75 * Fn * Ab / 1e3 / r[3] - 1) < 1e-3
rc_ = .75 * .6 * 490 * .875 * pi * 256 / 1e3
ban('Rosca M16 en la base: barrido', 'M16: barrido de la rosca en la base', cb_, 91 + Tb, rc_, fs=(1, .75)); P('Pretensado más tracción', al(r"T=T_b+T_u=91+" + fm(Tb, 2) + "=" + box(91 + Tb, 'kN'), r"\phi R_n=0.75\cdot0.6\cdot490\cdot0.875\,\pi\cdot16\cdot16\cdot10^{-3}=" + box(rc_, 'kN')), 'AISC 360-22, J4.2, ec. J4-4 y tabla J3.1M', 'Se cuentan 16 de los 22\\,mm roscados. Sumar el pretensado entero es conservador.')
a1, a2 = g.YS - g.BL_Y[1], g.BL_Y[1] - g.YI; mu = 2 * Tb * a1 * a2 / HB / 1e3; cap = .9 * 345 * 188 * 22.23**2 / 4e6
ban('Base de 22.23: flexión entre tapa y fondo', 'Base de 22.23', cb_, mu, cap, fs=(1.5, .9)); P('Momento y resistencia', al(r"M_u=2\,T_u\,\frac{a_1\,a_2}{h}=2\cdot" + fm(Tb, 2) + r"\cdot\frac{44\cdot176}{220}\cdot10^{-3}=" + box(mu, 'kN·m'), r"\phi M_n=0.9\cdot345\cdot\frac{(220-32)\cdot22.23^2}{4}\cdot10^{-6}=" + box(cap, 'kN·m')), 'AISC 360-22, F11, ec. F11-1', 'Viga apoyada en la tapa y en el fondo, con la fila de dos bulones de arriba. Se descuentan los dos agujeros.')
sec_fat('Fondo en el extremo de la base: fatiga', 'Fondo en el extremo de la base', "E'", r'En $x=722.5$, igual que la tapa en el extremo de la brida de la columna.', izq(1103.3, -6.35, c.MR), S(1103.3, -6.35, c.MR))
t(r"\subsection{Diafragma de la columna}" + "\n" + r"El par que la base le mete a la tapa y al fondo pasa a las almas por un diafragma interior, en $x=612.5$. El diafragma se suelda al fondo desde afuera, por un agujero alargado de $42\times20$ sobre una platina." + "\n" + fig('diafragma.pdf', .5, 'Diafragma con su platina. Cotas en milímetros, del CAD.'))
per = 44 + 20 * pi; kb, co, x, _ = max(bx, key=lambda z: c.lg(z[2])); mz = abs(x['Mz']) + abs(x['Vy']) * EB
ban('Fondo–platina del diafragma, filete de 4: resistencia', 'Fondo–platina del diafragma', f'RISA V20, larguero {kb[1]}, combinación {co}', mz / .22 / 2 * 1e3 / per, aw(4), fs=(1.5, .75))
P('Fuerza por milímetro', al(r"q=\frac{M_v}{2\,h\,p}=\frac{" + fm(mz * 1e3, 0) + r"}{2\cdot0.220\cdot" + fm(per, 1) + "}=" + box(mz / .22 / 2 * 1e3 / per, 'N/mm', 1)), 'Flujo de corte en sección cerrada (Bredt)', r'La mitad del tiro pasa por el diafragma y la otra mitad ya está en las almas. $p=2\cdot22+20\,\pi$ es el contorno del agujero.')
r = fila('Fondo–platina: fatiga'); M.U.pop(); ban('Fondo–platina: fatiga de la garganta', 'Fondo–platina: fatiga', CI); P('Rango en la garganta', al(r"S=\frac{q_r/\nu}{0.707\,w}=\frac{" + fm(r[2] * 1.5 * .707 * 4, 1) + r"/1.50}{0.707\cdot4}=" + box(r[2], 'MPa', 1) + r"\le" + u(c.fsr('F'), 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría F')
sf = S(1103.3, -6.35, c.MR); ban('Fondo en el agujero alargado, sección neta: fatiga', 'Fondo en el agujero alargado', CI, sf * 180 / 138); P('Rango en la sección neta', al(r"S=S_{fondo}\,\frac{b}{b-42}=" + fm(sf, 1) + r"\cdot\frac{180}{138}=" + box(sf * 180 / 138, 'MPa', 1) + r"\le" + u(c.fsr('E'), 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría E')
M.T[IR] = M.resumen()
t(r"""\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X@{}}\toprule ID & Supuesto & Cómo se cierra\\\midrule
S-CR49 & La pared se apoya en el diafragma y en la cabecera; no se cuenta la tapa superior & Equilibrio controlado; el reparto real pide elementos finitos\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep1pt
\item \textbf{Control con IDEA StatiCa} de los nudos de la diagonal, de la columna y del larguero: pendiente.
\item \textbf{Categorías de fatiga:} valen con los cordones terminados sin socavaduras y el rincón R25 amolado, como pide el plano.
\end{itemize}
\section{Referencias}
\begin{enumerate}\itemsep1pt
\item ANSI/AISC 360-22, \emph{Specification for Structural Steel Buildings}, capítulos D, F, H y J y apéndice 3.
\item AISC, \emph{Steel Construction Manual}, 15.ª ed., parte 8: grupos de cordones excéntricos.
\item ISO 5049-1, cargas y casos de carga.
\item IRAM-IAS U 500-42, chapas de acero.
\item Lentax, catálogo 723, línea KL.
\end{enumerate}
""")
M.cubre(('Cordones', 'Cajón', 'Base del larguero'))
if __name__ == '__main__':
    M.emite('memoria-2', 'memoria-cajon-testera-carro', dict(titulo='Cajón de la testera del carro', subtitulo='Carro del redler · cajón soldado, cordones y base del larguero', titulo_corto='Cajón de la testera del carro'),
            [('Rige', 'AISC 360-22 (LRFD)'), ('Cargas', 'RISA V20 y V28, pistones, con ISO 5049-1')], 'memoria_2.py', 'reparto del empuje lateral en la pared.')
