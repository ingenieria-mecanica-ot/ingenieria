"""Memoria 4 de la testera del carro: garra antivuelco. Formato C. Uso: python3 memoria_4.py"""
from math import pi, sqrt, hypot
from comun import *
import esq4 as e4
FIGS = {('', 'Equilibrio de la garra'): lambda: e4.garra('dcl', F, F / 2, MG / 130, MG / 1e3, 6.2), ('Pierna y labio', 'Momento'): lambda: e4.garra('M', F, M=MG / 1e3), ('Cordón entre', 'Fuerza'): lambda: e4.garra('w', F),
        ('Bulones M16: corte', 'Corte'): lambda: e4.garra('V'), ('Bulones M16: tracción', 'Tracción'): lambda: e4.garra('T'), ('Rosca M16', 'Pretensado'): lambda: e4.garra('r'), ('Pierna: aplastamiento', 'Resistencia'): e4.frente,
        ('Bulones M16: deslizamiento', 'Resistencia'): lambda: e4.garra('d'), ('Cordones de la barra', 'Fuerza'): lambda: e4.garra('b'), ('Barra roscada: flexión', 'Momento'): lambda: e4.garra('fb'), ('Alma entre la punta', 'Tensión'): lambda: e4.garra('al'),
        ('Cajón: flexión', 'Tensión'): lambda: e4.voladizo(c.n.FG), ('Alma en la punta', 'Rango'): lambda: SNf('C', SV['b']), ('Alma en los agujeros', 'Rango'): lambda: SNf('D', SV['h']),
        ('Ala del riel', 'Tensión'): lambda: e4.riel('ala', c.FG), ('Alma del riel', 'Tensión'): lambda: e4.riel('alma', c.FG)}
SV = {}; SNf = lambda cat, S: esq.sn(c.CF[cat], c.NC, S, c.fsr(cat), c.TH[cat], cat)
M = Memoria(FIGS, 'union, fatiga'); P, t, ban, fila = M.P, M.t, M.ban, M.fila; n, g, TN = c.n, c.t, c.TN
gG = n.gG; F0, F, MG, eg = n.FG, c.FG, c.MG, c.eg; LG = g.G_LG; Ab = pi * 64; ey = c.ey; I, A, yg = c.Ic, c.AS, c.yg
CV = f"RISA V28, {gG['p'].replace(' · Piston', '').capitalize()}, combinación {gG['lc']} (vuelco)"; FS1 = lambda phi: (1., phi)
t(r"""\section{Objeto, alcance y revisiones}
Se verifica la garra que impide que el carro del redler se levante del riel. Hay una junto a cada rueda, a 990 del centro de la testera; es igual en la testera motriz y en la conducida. También se verifica el riel de apoyo, un HEB 120, donde la garra lo toma.

Fuera del alcance, con memoria propia: cajón de la testera; soporte del motorreductor; rueda y eje. Tampoco se verifica acá la fijación del HEB 120 al puente, que recibe el tiro de la garra, $F$, hacia arriba.
""" + REV.replace("Primera emisión" + chr(92) * 2, "Primera emisión" + chr(92) * 2 + " 1 & 30 de diciembre de 2026 & Cuerpo libre de la garra y un esquema por verificación" + chr(92) * 2) + r"""
\section{Normas, criterios e interpretaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Documento & Uso en esta memoria\\\midrule
ISO 5049-1 & Cargas y combinaciones de vuelco\\
AISC 360-22 (LRFD) & Resistencia de chapas, cordones y bulones; fatiga del cajón por el apéndice 3\\
IRAM-IAS U 500-42 & Chapas F-24 ($F_y=235$, $F_u=360$\,MPa) y F-36 ($F_y=345$, $F_u=490$\,MPa, de 16 a 40\,mm)\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep1pt
\item \textbf{Combinaciones de vuelco.} Llevan $\nu$ en las cargas que vuelcan y 1.00 en los pesos que sostienen. No se agrega otro factor. El FS informado es entonces $1/(\phi\,\mathrm{DCR})$.
\item \textbf{Una sola garra.} Se cuenta el tiro de las dos ruedas de una testera sobre una sola garra. Es una cota.
\item \textbf{La garra no trabaja en servicio.} Hay luz entre el labio y el ala del riel, 7.8\,mm con la barra del riel de 57.15: solo toca si una rueda se levanta. Por eso no se verifica a fatiga. Sí se verifica a fatiga el alma del cajón, porque los agujeros y los cordones de la garra están en una zona cargada.
\end{itemize}

\section{Datos de entrada}
""" + r"\begin{center}" + e4.plano() + r"\\{\small\itshape Garra antivuelco con su unión al alma del cajón. Cotas en milímetros, del CAD.}\end{center}"  + r"""
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l l X l@{}}\toprule Pieza & Medida (mm) & Función & Material\\\midrule
Pierna & $12.7\times150$ & Baja del cajón hasta debajo del ala del riel & F-24\\
Labio & $12.7\times150$ & Toma el ala del riel desde abajo & F-24\\
Bulones, dos & M16 8.8, uno sobre otro a 130 & Unen la pierna al cajón & Clase 8.8\\
Barra roscada & $48\times19.05\times186$ & Recibe los bulones, soldada por dentro al alma & F-36\\
Alma del cajón & 4.8 & Queda entre la barra y la pierna & F-24\\
Riel de apoyo & HEB 120: ala de 11, alma de 6.5 & La garra lo toma por el ala superior & F-24\\\bottomrule\end{tabularx}\end{center}
\subsection{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Símbolo & Qué es & Valor & Origen\\\midrule
$F_0$ & Levantamiento de las ruedas de una testera & """ + fm(F0, 2) + r"""\,kN & RISA V28\\
$F$ & Tiro sobre la garra & sección 5 & Estática\\
$e$ & Del plano medio de la pierna a la punta del labio & """ + fm(eg, 2) + r"""\,mm & CAD\\
$M$ & Momento de la garra, $F\,e$ & sección 5 & Estática\\
$l$ & Largo de la garra a lo largo del riel & 150\,mm & CAD\\
$T_p$ & Par de placa en la rueda & """ + fm(TN, 0) + r"""\,N·m & Memoria de la rueda\\
$A$, $I$, $y_g$ & Área, inercia y altura del centro del cajón & """ + fm(A, 0) + r"""\,mm², """ + fm(I / 1e6, 2) + r"""$\cdot10^6$\,mm$^4$, 110\,mm & CAD\\
DCR & Demanda dividida por capacidad & -- & --\\\bottomrule\end{tabularx}\end{center}
"""); IR = len(M.T); t('')
e_ = {q: n.d[gG['p']]['E'][q][str(gG['lc'])]['I'][0] for q in ('M509', 'M510')}
t(r"""\section{Demanda: de dónde sale cada fuerza}
El vuelco intenta levantar una punta de la testera. La testera gira apoyada en la rueda de la otra punta, y la garra tira hacia abajo para impedirlo.
""" + "\\begin{center}\n" + e4.vuelco(F0, F) + r"""\\{\small\itshape Testera a punto de volcar, de costado. En rojo, la fuerza que reporta RISA en la rueda que se levanta; en azul, las reacciones (kN).}\end{center}
""")
P('Levantamiento', al(r"F_0=\sum\max(0,-N)=" + "+".join(fm(max(0., -v), 2) for v in e_.values()) + "=" + box(F0, 'kN')), CV + ', ruedas M509 y M510', 'Es el mayor de las siete posiciones del carro y de todas las combinaciones.')
P('Tiro sobre la garra', al(r"F=F_0\,\frac{2500}{1250+990}=" + fm(F0, 3) + r"\cdot1.116=" + box(F, 'kN')), 'Estática, momentos respecto de la otra rueda', 'La garra está más cerca del apoyo que la rueda, así que tira más que el levantamiento.')
P('Momento sobre la pierna', al(r"M=F\,e=" + fm(F, 3) + X + fm(eg, 2) + "=" + box(MG, 'N·m', 1)), 'Estática', 'El ala del riel empuja el labio a un costado de la pierna. Se cuenta el contacto en la punta del labio, que es el peor caso para la garra. Para el riel, el peor caso es el contacto en el borde del ala y se usa ese.')
P('Equilibrio de la garra', al(r"\sum F_y:\;F-2\,V=" + fm(F, 2) + r"-2\cdot" + fm(F / 2, 2) + "=0", r"\sum M:\;F\,e-T\cdot130=" + fm(MG, 1) + "-" + fm(MG / 130, 3) + r"\cdot130=0"), 'Estática', 'La garra se aísla. En rojo, lo que le hace el ala del riel; en azul, lo que le devuelven los dos bulones: corte $V$ y una cupla de tracción y compresión $T$ (kN).')
t(FATIGA)
t(r"\section{Garra y sus bulones}" + "\n"); mp = .9 * 235 * 150 * 12.7**2 / 4 / 1e6
ban('Pierna y labio: flexión', 'Pierna y labio', CV, MG / 1e3, mp, FS1(.9)); P('Momento y resistencia', al(r"M=" + fm(MG / 1e3, 3) + r"\,\mathrm{kN\cdot m}\,,\quad\phi M_n=0.9\,F_y\,\frac{l\,t^2}{4}=0.9\cdot235\cdot\frac{150\cdot12.7^2}{4}\cdot10^{-6}=" + box(mp, 'kN·m')), 'AISC 360-22, F11, ec. F11-1', 'El labio y la pierna reciben el mismo momento en la esquina.')
q = (F / 300 + MG / (12.7 * 150)) * 1e3; r5 = .45 * 480 * .707 * 5
ban('Cordón entre labio y pierna, dos filetes de 5: resistencia', 'Labio–pierna', CV, q, r5, FS1(.75)); P('Fuerza por milímetro', al(r"r=\frac{F}{2\,l}+\frac{M}{t\,l}=\frac{" + fm(F * 1e3, 0) + r"}{300}+\frac{" + fm(MG * 1e3, 0) + r"}{12.7\cdot150}=" + box(q, 'N/mm', 1)), 'Estática', 'El momento se toma como una cupla entre los dos filetes, separados el espesor del labio.')
P('Resistencia', al(r"\phi r_w=0.75\cdot0.6\cdot480\cdot0.707\cdot5=" + box(r5, 'N/mm', 1), r"\text{chapa de 12.7, dos filetes}:\;0.75\cdot0.6\cdot360\cdot\frac{12.7}{2}=" + u(.45 * 360 * 6.35, 'N/mm', 0)), 'AISC 360-22, J2.4, ec. J2-3, y J4.2, ec. J4-4', 'Vale la garganta, que es menor.')
V1, T1 = F / 2, MG / (2 * ey)
ban('Bulones M16: corte', 'M16 8.8: corte del bulón', CV, V1, .945 * .75 * 360 * Ab / 1e3, FS1(.75)); P('Corte por bulón y resistencia', al(r"V=\frac F2=" + box(V1, 'kN') + r"\,,\quad\phi R_n=0.945\cdot0.75\cdot360\cdot" + fm(Ab, 1) + r"\cdot10^{-3}=" + box(.945 * .75 * 360 * Ab / 1e3, 'kN')), 'AISC 360-22, J3.7, ec. J3-1, y J5.2', 'El 0.945 descuenta los 9.6\\,mm de relleno, alma más suplemento, entre la pierna y la barra: $1-0.0154\\,(t-6)$.')
fn = min(600., 780 - 600 / 270 * V1 * 1e3 / Ab); nb = [r for r in c.R if r[0] == c.GA and r[1] == 'M16 8.8: tracción con corte'][0]
def ban3(tit, nom, dem, cap, fs, comb=CV):                         # filas con el mismo nombre en otro grupo
    r = [r for r in c.R if r[0] == c.GA and r[1].startswith(nom)]; assert len(r) == 1, (nom, len(r)); r = r[0]; assert abs(dem / r[2] - 1) < 2e-3 and abs(cap / r[3] - 1) < 2e-3, (nom, dem, cap, r)
    M.U.append(r[1]); M.T.append(chequeo(tit, comb, m(u(r[2], r[4])), m(u(r[3], r[4])), r[5])); M.C.append((tit, r[5])); M.FS.append(fs[0] / fs[1] / r[5]); M.D.append((comb, m(u(r[2], r[4])), m(u(r[3], r[4])))); M.q = tit
ban3('Bulones M16: tracción con corte', 'M16 8.8: tracción', T1, .75 * fn * Ab / 1e3, FS1(.75)); P('Tracción por bulón', al(r"T=\frac{M}{130}=\frac{" + fm(MG, 1) + "}{130}=" + box(T1, 'kN')), 'Estática', 'El momento lo toman los dos bulones como una cupla.')
P('Resistencia', al(r"F'_{nt}=1.3\cdot600-\frac{600}{0.75\cdot360}\,\frac{V}{A_b}=" + u(780 - 600 / 270 * V1 * 1e3 / Ab, 'MPa', 0) + r"\le600\;\Rightarrow\;\phi R_n=0.75\cdot600\,A_b=" + box(.75 * fn * Ab / 1e3, 'kN')), 'AISC 360-22, J3.8, ec. J3-3a', 'La tracción admisible baja si el bulón lleva corte a la vez. Acá el corte es chico y no la reduce.')
rr = .45 * 490 * .875 * pi * .256; ban3('Rosca M16 en la barra: barrido', 'M16: barrido', 91 + T1, rr, FS1(.75)); P('Pretensado más tracción', al(r"91+" + fm(T1, 2) + "=" + box(91 + T1, 'kN') + r"\,,\quad\phi R_n=0.75\cdot0.6\cdot490\cdot0.875\,\pi\cdot16\cdot16\cdot10^{-3}=" + box(rr, 'kN')), 'AISC 360-22, J4.2, ec. J4-4, y tabla J3.1M', 'Se cuentan 16 de los 19\\,mm roscados.')
br = .75 * 1.2 * 21 * 12.7 * 360 / 1e3; ban3('Pierna: aplastamiento y desgarro', 'M16: aplastamiento', V1, br, FS1(.75)); P('Resistencia', al(r"\phi R_n=0.75\cdot1.2\,l_c\,t\,F_u=0.75\cdot1.2\cdot21\cdot12.7\cdot360\cdot10^{-3}=" + box(br, 'kN')), 'AISC 360-22, J3.11a, ec. J3-6c', 'El borde está a 30: $l_c=30-9$.')
sl = .85 * .50 * 1.13 * .85 * 91 * (1 - T1 / 1.13 / 91); ban3('Bulones M16: deslizamiento', 'M16 pretensados', V1, sl, FS1(.85)); P('Resistencia', al(r"\phi R_n=0.85\cdot0.50\cdot1.13\cdot0.85\cdot91\left(1-\frac{" + fm(T1, 2) + r"}{1.13\cdot91}\right)=" + box(sl, 'kN')), 'AISC 360-22, J3.9, ec. J3-4, y J3.10', 'Caras granalladas sin pintar, clase B, con $h_f=0.85$ por los dos rellenos. Se cuenta $\\phi=0.85$, menor que el de agujeros estándar.')
# --- barra y alma
t(r"\section{Barra roscada y alma del cajón}" + "\n" + SECCION); lb = 186.; q = F / (2 * lb) * 1e3 + MG * 1e3 / (lb**2 / 3)
ban('Cordones de la barra con el alma, filete de 4: resistencia', 'Barras roscadas–alma', CV, q, .45 * 480 * .707 * 4, FS1(.75)); P('Fuerza por milímetro', al(r"r=\frac{F}{2\,l_b}+\frac{3\,M}{l_b^2}=\frac{" + fm(F * 1e3, 0) + r"}{2\cdot186}+\frac{3\cdot" + fm(MG * 1e3, 0) + r"}{186^2}=" + box(q, 'N/mm', 1), r"\phi r_w=0.75\cdot0.6\cdot480\cdot0.707\cdot4=" + u(.45 * 480 * .707 * 4, 'N/mm', 1)), 'Estática; AISC 360-22, J2.4 y J4.2', r'Dos cordones de 186. Las dos partes se suman como si fueran paralelas. El alma de 4.8 resiste 778\,N/mm y la barra, más.')
a_, b_ = g.G_Y[0] - g.YI, g.YS - g.G_Y[1]; MB = T1 * 1e3 * 130 / 220 * max(a_, b_); cb_ = .9 * 345 * 34 * 19.05**2 / 4
ban('Barra roscada: flexión entre fondo y tapa', 'Barra roscada vertical', CV, MB, cb_, FS1(.9), 0) if 0 else ban('Barra roscada: flexión entre fondo y tapa', 'Barra roscada vertical', CV, MB, cb_, FS1(.9), 0)
P('Momento y resistencia', al(r"M_b=T\,\frac{130}{220}\,a=" + fm(T1 * 1e3, 0) + r"\cdot0.591\cdot" + fm(max(a_, b_), 0) + "=" + box(MB, r'N·mm', 0), r"\phi M_n=0.9\cdot345\cdot\frac{(48-14)\cdot19.05^2}{4}=" + box(cb_, 'N·mm', 0)), 'AISC 360-22, F11', r'La cupla de los bulones llega a la tapa y al fondo como dos fuerzas horizontales, iguales y opuestas, de $T\cdot130/220=' + fm(T1 * 130 / 220, 2) + r'$\,kN. $a$ es la distancia mayor del bulón al apoyo.')
dl = max(g.YS - g.BG_Y[1], g.BG_Y[0] - g.YI); sw = T1 * 1e3 * 130 / 220 * dl / (48 * 4.8**2 / 4)
ban('Alma entre la punta de la barra y la tapa: flexión', 'Alma entre la punta', CV, sw, 211.5, FS1(.9)); P('Tensión', al(r"\sigma=\frac{T\cdot0.591\cdot" + fm(dl, 0) + r"}{48\cdot4.8^2/4}=\frac{" + fm(T1 * 1e3 * 130 / 220 * dl, 0) + "}{" + fm(48 * 4.8**2 / 4, 1) + "}=" + box(sw, 'MPa', 1) + r"\le0.9\cdot235"), 'AISC 360-22, F11', f'La barra termina a {fm(dl, 0)} de la tapa. Ese tramo lo salva el alma sola, contada en el ancho de la barra.')
sc = F0 * (1250 - 990) * 1e3 * (226.35 - yg) / I; ban('Cajón: flexión por el tiro de la garra', 'Cajón: flexión por el tiro', CV, sc, 211.5, FS1(.9)); P('Tensión', al(r"\sigma=\frac{F_0\,(1250-990)\,(226.35-y_g)}{I}=\frac{" + fm(F0 * 1e3, 0) + r"\cdot260\cdot" + fm(226.35 - yg, 1) + "}{" + fm(I / 1e6, 2) + r"\cdot10^6}=" + box(sc, 'MPa', 1)), 'AISC 360-22, F', 'Con la rueda en el aire, el tramo entre la rueda y la garra trabaja en voladizo.')
dN = c.dN / 1.5; dV = c.DV; mo = dV * .1467 + 4 * TN / 1e3; s0 = lambda h: dN * 1e3 / A + (mo + c.MG2) * 1e6 * h / I + c.sh(1103.3)
assert abs((g.X0 - 1103.3) / 1e3 - .1467) < 1e-6
hb = max(abs(y - g.YI - yg) for y in g.BG_Y); hh = max(abs(y - g.YI - yg) for y in (g.G_Y[0] - 9, g.G_Y[1] + 9)); s1 = s0(hb); sh = s0(hh) * c.KN * 220 / 184; SV.update(b=s1, h=sh)
def fq(h): return r"\frac{" + fm(dN * 1e3, 0) + "}{" + fm(A, 0) + r"}+\frac{(" + fm(mo, 2) + "+" + fm(c.MG2, 2) + r")\cdot10^6\cdot" + fm(h, 0) + "}{" + fm(I / 1e6, 2) + r"\cdot10^6}+" + fm(c.sh(1103.3), 1)
ban('Alma en la punta de la barra: fatiga', 'Alma junto a la barra', CI, s1); P('Rango de tensión', al(r"S=\frac{\Delta N}{A}+\frac{(\Delta V\cdot0.147+4\,T_p+\Delta M_{RISA})\,|y-y_g|}{I}+S_L", "S=" + fq(hb) + "=" + box(s1, 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría C; RISA V20 y V28', r'$\Delta N$, $\Delta V$, el criterio y $S_L$, la tensión por el empuje lateral, son los de la memoria del cajón. $\Delta M_{RISA}=' + fm(c.MG2, 2) + r'$\,kN·m es el rango del momento de RISA llevado por estática a $x=990$.')
ban('Alma en los agujeros Ø18: fatiga', 'Alma en los Ø18 de la garra', CI, sh); P('Rango en la sección neta', al(r"S=\left[" + fq(hh) + r"\right]" + fm(c.KN, 3) + r"\cdot\frac{220}{184}=" + box(sh, 'MPa', 1)), 'AISC 360-22, tabla A-3.1, categoría D', 'Se descuentan los dos agujeros, en la inercia y en la altura del alma.')
# --- riel
t(r"""\section{Riel de apoyo HEB 120}
El labio tira hacia arriba de una sola ala del riel. Se cuenta el peor caso: el labio apoya en el borde del ala, a 60 del centro, y trabaja solo el largo de la garra, 150.
"""); s1 = F * 1e3 * 56.75 / (150 * 121 / 4); sn = F * 1e3 / (150 * 6.5); s2 = F * 1e3 * 60 / (150 * 6.5**2 / 4) / (1 - (sn / 211.5)**2)
ban('Ala del riel: flexión', 'Ala del riel', CV, s1, 211.5, FS1(.9)); P('Tensión', al(r"\sigma=\frac{F\,(60-3.25)}{l\,t_f^2/4}=\frac{" + fm(F * 1e3, 0) + r"\cdot56.75}{150\cdot11^2/4}=" + box(s1, 'MPa', 1) + r"\le0.9\cdot235"), 'AISC 360-22, F11', 'Ala en voladizo desde la cara del alma.')
ban('Alma del riel: flexión por el tiro de un solo lado', 'Alma del riel', CV, s2, 211.5, FS1(.9)); P('Tracción del alma', al(r"\sigma_N=\frac{F}{l\,t_w}=\frac{" + fm(F * 1e3, 0) + r"}{150\cdot6.5}=" + box(sn, 'MPa', 1)), 'AISC 360-22, D2', 'El tiro del labio cuelga del alma del riel en el largo de la garra.')
P('Tensión', al(r"\sigma=\frac{F\cdot60}{l\,t_w^2/4}\cdot\frac{1}{1-\left(\sigma_N/\phi F_y\right)^2}=\frac{" + fm(F * 1e3, 0) + r"\cdot60}{150\cdot6.5^2/4}\cdot\frac{1}{1-(" + fm(sn, 1) + "/211.5)^2}=" + box(s2, 'MPa', 1) + r"\le0.9\cdot235"), 'AISC 360-22, F11', 'El alma toma entero el momento del ala, sin abrirlo a lo largo del riel. La tracción ocupa una franja del centro del espesor y le quita al alma una parte muy chica del momento plástico: es el equilibrio de la sección rectangular en fluencia.')
M.T[IR] = M.resumen()
t(r"""\section{Supuestos vigentes y pendientes}\label{sec:sup}
No hay supuestos abiertos propios de esta memoria.
\section{Exigencias de fabricación y montaje}
\begin{itemize}\itemsep1pt
\item Queda por verificar la fijación del riel HEB 120 al puente con el tiro $F$ de la garra hacia arriba, aplicado en el borde del ala. No es parte de la testera.
\item En la testera motriz, los dos bulones de la garra se aprietan antes de montar el motorreductor. Después quedan 40\,mm y solo entra una llave fija.
\item Controlar en el montaje que el labio no toque el ala del riel con el carro apoyado.
\item Bulones M16 pretensados a 91\,kN, con las caras de apoyo granalladas y sin pintar.
\end{itemize}
\section{Referencias}
\begin{enumerate}\itemsep1pt
\item ANSI/AISC 360-22, \emph{Specification for Structural Steel Buildings}, capítulos F y J y apéndice 3.
\item ISO 5049-1, cargas y casos de carga.
\item IRAM-IAS U 500-42, chapas de acero.
\end{enumerate}
""")
fil = [r for r in c.R if r[0] == c.GA]; assert len(M.C) == len(fil), (len(M.C), len(fil), [r[1] for r in fil if r[1] not in M.U])
if __name__ == '__main__':
    M.emite('memoria-4', 'memoria-garra-antivuelco-carro', dict(titulo='Garra antivuelco del carro', subtitulo='Carro del redler · garra de la testera y su apoyo en el riel HEB 120', titulo_corto='Garra antivuelco del carro'),
            [('Rige', 'AISC 360-22 (LRFD)'), ('Cargas', 'RISA V28 y V20, pistones, con ISO 5049-1')], 'memoria_4.py', '', rev='1', fecha='30 de diciembre de 2026')
