"""Memoria 3 de la testera del carro: soporte del motorreductor. Formato C. Uso: python3 memoria_3.py"""
from math import pi, sqrt, hypot, floor, log10
import numpy as np
from comun import *
import esq3 as e3
n, nt, g, O, OD, TN, TP = c.n, c.nt, c.t, c.O, c.OD, c.TN, c.TP
W = nt.W; Ab = pi * 64; T3, T2 = 'Caso III: peso con 1.50 y par con la rueda patinando con 1.20', 'Caso II: peso, par de placa y empuje lateral con 1.33'
Tc = lambda k: (T3, 1.2) if OD[k]['caso'] == 'III' else (T2, 1.33)
SV = lambda v: r"\begin{Bmatrix}" + r"\\".join(v) + r"\end{Bmatrix}"
def ci(x, d=2):                                                    # número en notación científica para LaTeX
    if x == 0: return '0'
    e = int(np.floor(np.log10(abs(x)))); return fm(x, d) if -2 <= e < 5 else fm(x / 10.**e, d) + r"\cdot10^{" + str(e) + "}"
def mat(A):
    f_ = lambda x: '0' if x == 0 else f"{x * 1e6:.{max(0, 4 - int(floor(log10(abs(x * 1e6)))))}f}"
    return r"10^{-6}\begin{bmatrix}" + r"\\".join('&'.join(f_(0. if abs(x) < 1e-9 * sqrt(abs(A[k][k] * A[j][j])) else float(x)) for j, x in enumerate(f)) for k, f in enumerate(A)) + r"\end{bmatrix}"
bx, bz, bv, bh, tn, hn, xm, ys, ZP = c.bx, c.bz, c.bv, c.bh, c.tn, c.hn, c.xm, c.ys, c.ZP; TT = g.S_T; YF, YA, BF, EF, BA, EA, BB = c.YF, c.YA, c.BF, c.EF, c.BA, c.EA, c.BB
FTH = {'B': 110, 'C': 69, 'D': 48, "E'": 18, 'G': 48}; NC = 1.2e6
CFm = {'B': 12., 'C': 4.4, 'D': 2.2, "E'": .39, 'G': .39}
SNf = lambda cat, S: esq.sn(CFm[cat], NC, S, max(6900 * (CFm[cat] / NC)**(1 / 3), FTH[cat]), FTH[cat], cat)
def mh(sx, txy): return esq.elemento(sx, txy, ancho=2.6) + '\\\\[2pt]\n' + esq.mohr(sx, txy, ancho=4.6)
OB_ = r'Control: mayor oblicuidad invertida en cada movimiento, sin $\nu$'
# --- esfuerzos de cada verificación, del caso que le da el máximo
def marco_(k):                                                     # sección de la chapa horizontal que gobierna la clave k
    d = OD[k]; S = {'raiz': c.SRz, 'cordon': c.S1, 'fila': c.SA}[d['sec']]; return d, S, d['qm'], d['sm']
def secfig(k):
    d, S, q, sm = marco_(k); mm = sm[3]; return e3.sec_T(S, [(-TT / 2, -mm * (TT / 2 + S[2]), 'A'), (S[2], 0., 'G'), (TT / 2 + hn, mm * (TT / 2 + hn - S[2]), 'C')], ag=18. if d['sec'] == 'fila' else 0.)
def cara_(k):
    p = OD[k]['pr']; q = abs(c.en(p, (g.X0, YF, ZP))); Mf = q[3] / 2 + q[4] / (2 * EF) * (YF - g.YP); N_ = q[1] / 2 + q[5] / (2 * EF); Mi = q[0] / 2 * (YF - YA)
    return q, Mf, N_, Mi, Mf / (BF * TT**2 / 6) + N_ / (BF * TT) + Mi / (TT * BF**2 / 6), q[0] / 2 / (BF * TT)
def pie_(k):
    p = OD[k]['pr']; q = abs(c.en(p, (xm, g.YP + c.WS, ZP))); return q, q[3] / (bh * TT**2 / 6) + q[1] / (bh * TT) + q[5] / (TT * bh**2 / 6), q[0] / (bh * TT) + 3 * q[4] / (bh * TT**2)
def tiros(k):                                                      # tiro de cada pata, kN: {(lado, fila): T}
    d = OD[k]; f = d['f']; C_ = c.soporte(g.ZGE + d['Lf'])[0]; o = {}
    for s_, K_ in c.marcos(g.ZGE + d['Lf']).items(): m_ = c.en(K_ @ (C_ @ d['pr']), (xm + s_ * bv / 2, g.YP, g.ZK))[3]; r_ = f[1] / 2 + s_ * f[5] / bx; o[s_, 0] = max(r_ / 2 + m_ / bz, 0.) / 1e3; o[s_, 1] = max(r_ / 2 - m_ / bz, 0.) / 1e3
    return o
kF = max(('Enervio', 'Efila', 'Eraiz'), key=O.get); kE = max(('Rcordon', 'Rfila'), key=O.get)
def cordfig(k):
    a = OD[k]['a']; mx, tz = a[3] - a[2] * c.yc_, a[5] + a[0] * c.yc_
    f = lambda x, y: hypot(abs(a[2]) / c.LC + abs(mx * (y - c.yc_)) / c.ICx + abs(a[4] * x) / c.ICy, abs(a[0]) / c.LC + abs(tz * (y - c.yc_)) / (c.ICx + c.ICy), abs(a[1]) / c.LC + abs(tz * x) / (c.ICx + c.ICy))
    return e3.cordones(c.CD, max((P_ for l in c.CD for P_ in l), key=lambda P_: f(*P_)))
FIGS = {('Chapa entre patas y nervios: flexión', 'Flexión'): lambda: e3.pie_nervios(O['Epata']), ('Chapa entre patas y nervios: fatiga', 'Rango'): lambda: SNf('B', c.SVR),
        ('Fuerza a lo largo', 'Fuerza a lo largo'): lambda: e3.empuje(5.6), ('Fuerza sobre el eje hueco', 'Fuerza radial'): lambda: e3.dcl_reductor(W, abs(OD['Fpat']['T']), OD['Fpat']['q'] / 1e3, nt.XG, 5.4),
        ('Bulones de las patas: tracción', 'Tracción'): lambda: e3.patas(tiros('Epata')), ('Patas: que no', 'Tracción'): lambda: e3.patas(tiros('Epata')), ('Bulones de las patas: fatiga', 'Tracción'): lambda: e3.patas(tiros('Hpata')), ('Bulones de las patas: fatiga', 'Control'): lambda: SNf('G', c.SGL), ('Bulones de las patas: tracción', 'Palanca'): lambda: e3.palanca(), ('Bulones de las patas: fatiga', 'Parte'): lambda: e3.conos(),
        ('Patas: deslizamiento', 'Fuerza'): lambda: e3.patas(tiros('Epata')),
        ('Chapa horizontal con sus nervios: flexión', 'Tensiones'): lambda: secfig(kF), ('Chapa horizontal con sus nervios: flexión', 'Estado de tensión'): lambda: mh(*MH['hor']), ('Chapa horizontal con sus nervios: torsión', 'Corte'): lambda: e3.sec_T(c.S1, [(-TT / 2, 0., 'A'), (TT / 2 + hn, 0., 'C')]),
        ('Raíz de los filetes', 'Rango en la chapa'): lambda: secfig('Rraiz'), ('Raíz de los filetes', 'Rango admisible'): lambda: SNf('C', O['Rraiz']), ('Donde termina', 'Rango en la chapa'): lambda: secfig(kE), ('Donde termina', 'Rango admisible'): lambda: SNf("E'", O[kE]),
        ('Chapa horizontal en la primera fila', 'Rango'): lambda: SNf('D', O['Rfila']), ('Nervio', 'Rango'): lambda: SNf('B', O['Rnervio']),
        ('Cordones contra la cara vertical: resistencia', 'Fuerza'): lambda: cordfig('Ecord'), ('Cordones contra la cara vertical: fatiga', 'Rango'): lambda: cordfig('Rcord'),
        ('Cordones entre nervio y chapa horizontal: resistencia', 'Fuerza'): lambda: secfig('Eras') if 0 else e3.sec_T(c.S1, [(-TT / 2, 0., 'A'), (c.S1[2], 0., 'G'), (TT / 2 + hn, 0., 'C')]), ('Cordones entre nervio y chapa horizontal: fatiga', 'Rango'): lambda: e3.sec_T(c.S1, [(-TT / 2, 0., 'A'), (c.S1[2], 0., 'G'), (TT / 2 + hn, 0., 'C')]),
        ('Cara vertical junto a los suplementos: flexión', 'Esfuerzos'): lambda: e3.franja(YF, YA, cara_('Ecara')[2], cara_('Ecara')[1]), ('Cara vertical junto a los suplementos: flexión', 'Estado'): lambda: mh(*cara_('Ecara')[4:]),
        ('Cara vertical junto a los suplementos: fatiga', 'Esfuerzos'): lambda: e3.franja(YF, YA, cara_('Rcara')[2], cara_('Rcara')[1]), ('Cara vertical junto a los suplementos: fatiga', 'Rango'): lambda: SNf('B', O['Rcara']),
        ('Cara vertical junto a los suplementos: control', 'Esfuerzos'): lambda: e3.franja(YF, YA, cara_('Scara')[2], cara_('Scara')[1]),
        ('Cara vertical en el pie de los cordones: flexión', 'Tensiones'): lambda: mh(*pie_('Epie')[1:]), ('Cara vertical en el pie de los cordones: fatiga', 'Tensiones'): lambda: SNf('C', O['Rpie']), ('Cara vertical en el pie de los cordones: control', 'Tensiones'): lambda: mh(*pie_('Spie')[1:]),
        ('Bulones a la pared: corte', 'Corte'): lambda: e3.bulones_pared(O['EV'], O['ET']), ('Bulones a la pared: tracción', 'Tracción'): lambda: e3.bulones_pared(O['EV'], O['ET']), ('Rosca M16', 'Pretensado'): lambda: e3.rosca(), ('Aplastamiento', 'Resistencia'): lambda: e3.bulones_pared(O['EV'], O['ET']),
        ('Bulones a la pared: deslizamiento', 'Resistencia'): lambda: e3.bulones_pared(O['EV'], O['ET']), ('Alma en los agujeros', 'Rango'): lambda: e3.alma(0)}
M = Memoria(FIGS, 'union, pieza, fatiga'); P, t, ban, fila = M.P, M.t, M.ban, M.fila; MH = {}
t(r"""\section{Objeto, alcance y revisiones}
Se verifica el soporte que toma al motorreductor Lentax KL2 por sus cuatro patas, en la testera motriz del carro del redler. Son dos por carro. También se calcula la fuerza que ese soporte le aplica al eje de la rueda.

Fuera del alcance, con memoria propia: eje y rodamientos; cajón de la testera; garra antivuelco.
""" + REV2 + r"""
\section{Normas, criterios e interpretaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Documento & Uso en esta memoria\\\midrule
AISC 360-22 (LRFD) & Resistencia de chapas, cordones y bulones; fatiga por el apéndice 3\\
ISO 5049-1 & Factores de carga: 1.50 en el peso y en la carga de rueda, 1.33 con el empuje de la oblicuidad, 1.20 en el par con la rueda patinando. Fatiga con el caso I (7.1)\\
Lentax, catálogo 723 & Peso, medidas, montaje con patas y eje hueco, y fuerza radial admisible\\
NSK, informe técnico E728 & Cuánto cede el rodamiento, radial y a lo largo\\
Shigley, 11.ª ed. & Método: flexibilidad de barras por el teorema de Castigliano (capítulo 4) y círculo de Mohr (capítulo 3)\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep1pt
\item \textbf{Un solo cuerpo tomado en dos lugares.} El reductor está sostenido por el eje de la rueda y por el soporte. La estática no alcanza para saber cuánto toma cada uno: se compara cuánto cede cada lado (sección 5).
\item \textbf{Envolvente.} Se combinan los dos sentidos de marcha, la rueda cargada o descargada, la luz de armado y el eje con su rigidez, tres y diez veces más flexible. Cada verificación usa un solo caso, con todos sus esfuerzos simultáneos.
\item \textbf{Empuje lateral.} El KL2 va apretado al eje por la arandela de la punta y se mueve con él. Los dos rodamientos toman casi todo el empuje de la rueda; al soporte le llega una parte (sección 5).
\item \textbf{Fatiga.} Decide el caso I, sin factor de carga. Además se controla la cara vertical como si la mayor oblicuidad del carro se invirtiera en cada movimiento.
\end{itemize}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X@{}}\toprule ID & Interpretación & Criterio adoptado\\\midrule
I-01 & El soporte es una chapa en L con un agujero grande. La norma no da un reparto para esa pieza & Se calcula como dos marcos en L de barras, uno por nervio, unidos por la carcasa rígida del reductor. Las barras se resuelven con las expresiones de viga\\
I-02 & Dónde queda fija la cara vertical & En el borde de los suplementos, que los bulones pretensados aprietan contra la pared. Se verifica que la unión no desliza ni se separa\\
I-03 & Bulones de las patas a fatiga, con carcasa de fundición & La carcasa es de fundición, y AISC 360-22 (apéndice 3.4) solo descuenta el pretensado si todo lo apretado es de acero. El bulón se calcula con la rigidez de la junta de Shigley (sección 8-11), que sí contempla la fundición. Con la regla de AISC al pie de la letra el uso es """ + fm(c.SGL / 48, 2) + r""" (Supuesto S-CR71, a decidir)\\
I-04 & Reparto del par del motor entre las cuatro patas & Entero como cupla entre los dos lados, sin contar la torsión propia de cada media chapa\\
I-05 & Fatiga donde termina el cordón del nervio, en el chaflán & Caso 3.3 de la tabla A-3.1, categoría E' (Decisión interna D-CR57)\\
I-06 & Chapa horizontal entre los bulones de las patas y los nervios & La chapa se dobla en el borde del bulón y se apoya en los nervios. A los bulones se les suma la palanca que puede hacer el pie contra la chapa. Ancho por bulón: un brazo a cada lado, cortado en el borde de la chapa\\\bottomrule\end{tabularx}\end{center}

\section{Datos de entrada}
\begin{center}""" + e3.plano_soporte() + r"""\\{\small\itshape Soporte del motorreductor. Cotas en milímetros, del CAD.}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l l X l@{}}\toprule Pieza & Medida (mm) & Función & Material\\\midrule
Cara vertical & 12.7, 340 de ancho, agujero Ø230 & Rodea la tapa del rodamiento y se abulona a la pared del cajón & F-24\\
Chapa horizontal & 12.7, 270 de ancho & Recibe las cuatro patas del KL2 & F-24\\
Nervios, dos & $9.5\times30$ por abajo, a 10 de los bordes & Rigidizan la chapa horizontal & F-24\\
Cordones & filetes de 6 en todo el contacto & Unen las cuatro chapas & E70\\
Bulones a la pared, cuatro & M16 8.8 a $\pm140$ y $\pm55$ del eje & Pasan la fuerza al cajón, roscados en 19.05 & Clase 8.8\\
Bulones de las patas, cuatro & M16 8.8 a $150\times165$ & Toman el motorreductor & Clase 8.8\\\bottomrule\end{tabularx}\end{center}
\begin{center}\small\begin{tabular}{@{}llll@{}}\toprule Material & $F_y$ (MPa) & $F_u$ (MPa) & Origen\\\midrule
F-24, hasta 16\,mm & 235 & 360 & IRAM-IAS U 500-42:2000, tabla 1\\
F-36, pared del cajón & 345 & 490 & IRAM-IAS U 500-503:2012, tabla 1\\
E70, aporte & -- & 480 & AISC 360-22, tabla J2.5\\
Bulón 8.8 & -- & $F_{nt}=600$, $F_{nv}=360$ & AISC 360-22, tabla J3.2\\\bottomrule\end{tabular}\end{center}
\subsection{Nomenclatura}
\begin{center}\footnotesize\begin{longtable}{@{}l p{7.0cm} l p{3.9cm}@{}}\toprule Símbolo & Qué es & Unidad & Origen\\\midrule\endhead
$G$ & Peso del motorreductor, """ + fm(W, 3) + r""" & kN & Fabricante: Lentax 723\\
$x_G$ & Del eje de la rueda al centro de gravedad del KL2, a lo largo del riel, """ + fm(nt.XG, 1) + r""" & mm & Fabricante: Lentax 723\\
$T_p$, $T_r$ & Par de placa, """ + fm(TN, 0) + r""", y par con la rueda patinando, """ + fm(TP, 0) + r""" & N·m & Memoria de la rueda y el eje\\
$H$ & Empuje lateral de la rueda, a lo largo del eje, sin $\nu$ & kN & Modelo estructural: RISA V28\\
$x$, $y$, $z$ & A lo largo del riel, hacia arriba y a lo largo del eje & -- & Convención\\
K & Punto donde se cruzan el eje de la rueda y el plano medio del reductor & -- & CAD\\
$\delta$ & Cuánto se mueve el eje respecto de la pared, en K & mm, rad & Cálculo, sección 5\\
$C_s$, $C_e$ & Flexibilidad del soporte y del eje: cuánto ceden en K por unidad de fuerza & mm/N & Cálculo, sección 5\\
$q$ & Fuerzas y momentos que el eje le hace al reductor, en K & N, N·mm & Cálculo, sección 5\\
$p_0$, $p$ & Fuerzas de afuera sobre el reductor y parte que pasa al soporte, en K & N, N·mm & Cálculo, sección 5\\
$F_z$ & Parte del empuje lateral que llega al soporte & kN & Cálculo, sección 5\\
$l_f$ & Tramo libre de la chapa horizontal, de la cara vertical a la primera fila de patas & mm & CAD\\
$b_x$, $b_z$ & Distancia entre bulones de las patas: 150 y 165 & mm & Fabricante: Lentax 723\\
$A^{T}$, $c^{T}$, $I^{T}$ & Área, baricentro e inercia de media chapa horizontal con su nervio & mm$^2$, mm, mm$^4$ & CAD\\
$b^{F}$, $e^{F}$ & Ancho de la franja de la cara vertical al costado del agujero y su distancia al eje & mm & CAD\\
$\sigma$, $\tau$ & Tensión normal y de corte & MPa & Cálculo\\
$S$, $F_{SR}$ & Rango de tensión en servicio y rango admisible & MPa & Norma: AISC 360-22, apéndice 3\\
$n_{SR}$ & Ciclos de fatiga: $1.2\cdot10^6$ & -- & Decisión interna D-CR18\\
DCR & Demanda dividida por capacidad & -- & --\\\bottomrule\end{longtable}\end{center}
"""); IR = len(M.T); t('')
# --- demanda
d = OD['Fpat']; L4 = np.ix_(c.LIB, c.LIB); CS, CE, q, dl = d['C'][L4], c.CE * d['k'], d['q'], d['d']; e0 = c.ext(W * 1e3, d['T'] * 1e3, d['p'][2]); r0 = (d['C'] @ e0)[c.LIB] - dl; pS = d['p']
assert np.allclose(np.linalg.solve(CS + CE, r0), q)
t(r"""\section{Demanda: de dónde sale cada fuerza}
\subsection{Fuerzas de afuera sobre el motorreductor}
Son dos: el peso $G$ y la reacción al par del motor. El par que la rueda recibe por el eje hueco vuelve, igual y contrario, sobre la carcasa. Lo equilibran el eje, en K, y el soporte, por las patas.
\begin{center}
""" + e3.dcl_reductor(W, abs(d['T']), q / 1e3, nt.XG) + r"""\\{\small\itshape Motorreductor suelto, visto desde la cola del motor, con la rueda patinando. Rojo: fuerzas de afuera (kN, N·m). Azul: lo que le hacen el eje y el soporte.}\end{center}
\subsection{Movimiento del eje}
Cuando la rueda se carga, el eje baja respecto de la pared: cede el rodamiento, cede la pared y se curva el eje. El soporte está fijo a la pared y no lo acompaña. Entonces el eje empuja al reductor y el reductor empuja al soporte.
""")
DB, DW, TH, FH = c.DB, c.DW, c.TH_, c.FH; rN = max(c.Nw) - min(c.Nw); rk = g.ZK - c.ZR
P('Corrimiento del rodamiento', al(r"\delta_r=7.7\cdot10^{-5}\,\frac{Q^{0.9}}{l_w^{0.8}}\;\text{por rodillo}\;\Rightarrow\;\Delta\delta_r=" + box(DB - .005, 'mm', 4)), 'Fabricante: NSK E728, sección 5.7, ec. (1)', r'Dos hileras de 21 rodillos de 12\,mm y 8.2°, con juego de hasta 0.12\,mm y hasta el 60\,\% de la carga en un rodamiento. Vale entre la menor y la mayor carga de una rueda motriz, ' + fm(min(c.Nw), 2) + ' y ' + fm(max(c.Nw), 2) + r'\,kN (Modelo estructural: RISA V28, casos I y II sin $\nu$).', fig=e3.mov('r'))
P('Giro del eje en el rodamiento', al(r"\theta=\frac{\Delta N\,(3L^2-b^2)}{48\,E\,I}=\frac{" + fm(rN * 1e3, 0) + r"\,(3\cdot139.8^2-70^2)}{48\cdot200\,000\cdot\pi\,85^4/64}=" + r"\boxed{" + ci(TH) + r"\,\mathrm{rad}}"), 'Viga apoyada con carga repartida en el cubo', r'Entre rodamientos hay 139.8\,mm y el cubo mide 70\,mm.', fig=e3.mov('t'))
P('Lo que cede el alojamiento', al(r"\sigma_r=\frac{2Q}{\pi\,t\,r}\cos\varphi\;\Rightarrow\;\delta=\frac{2Q}{\pi E}\sum\frac{1}{t}\ln\frac{r_2}{r_1}", r"\delta=\frac{2\cdot" + fm(c.QA_, 0) + r"}{\pi\cdot200\,000}\left(\frac{1}{12}\ln\frac{93}{70}+\frac{1}{19.05}\ln\frac{190}{93}\right)=" + box(c.DA_, 'mm', 4) + r"\le\delta_a=0.005"), 'Cálculo, por energía de deformación', r'El rodamiento empuja media circunferencia. La fuerza se abre en abanico, solo con compresión radial, por el ala del alojamiento hasta sus bulones y por la pared hasta el diafragma. Ese reparto cumple el equilibrio: $\int\sigma_r\cos\varphi\,t\,r\,d\varphi=Q$; el real cede menos. Es una estimación, porque parte del abanico cruza el borde del agujero del alma; se adopta 3.5 veces ese valor. $Q$ es el 60\,\% de la variación de carga de la rueda. Se adopta 0.005\,mm.', fig=e3.abanico())
Aw = 220 * 19.05; Iw = 19.05 * 220**3 / 12; wf, wc = c.QA_ * 140**3 / (3 * 200e3 * Iw), 1.2 * c.QA_ * 140 / (77e3 * Aw); assert wf + wc <= DW
P('Lo que cede la pared junto a los bulones', al(r"\delta=\frac{Q\,a^3}{3EI}+\frac{1.2\,Q\,a}{GA}", r"\delta=\frac{" + fm(c.QA_, 0) + r"\cdot140^3}{3\cdot200\,000\cdot" + ci(Iw) + r"}+\frac{1.2\cdot" + fm(c.QA_, 0) + r"\cdot140}{77\,000\cdot" + fm(Aw, 0) + "}=" + fm(wf, 4) + "+" + fm(wc, 4) + "=" + box(wf + wc, 'mm', 4) + r"\le\delta_w=0.006"), 'Cálculo, viga empotrada con corte', r'La pared, de $220\times19.05$, se toma fija en los bulones de adentro del soporte, a $a=140$\,mm de la rueda. Los de afuera acompañan el movimiento, así que la cuenta da de más.', fig=e3.mov('k'))
P('Movimiento del eje en K', al(r"\delta_y=\Delta\delta_r+\delta_a+\delta_w+\theta\,z_K=" + fm(DB - .005, 4) + r"+0.005+0.006+" + ci(TH) + r"\cdot" + fm(rk, 1) + "=" + box(DB + DW + TH * rk, 'mm', 4), r"\delta_x=" + fm(FH, 4) + r"\,\delta_y=" + box(FH * (DB + DW + TH * rk), 'mm', 4)), 'Cálculo', r'$\delta_a$ y $\delta_w$ son cotas de lo que ceden el alojamiento y la pared. $z_K$ va del rodamiento a K. A lo largo del riel el eje se mueve en proporción a la fuerza de tracción.', fig=e3.mov('k'))
P('Luz de armado', al(r"h=0.03\,\mathrm{mm}\;\Rightarrow\;\theta_x=\frac{0.03}{2\cdot55}\,,\quad\theta_y=\frac{0.03}{2\cdot140}"), 'Exigencia de montaje (sección 13)', 'Luz máxima entre el soporte y la pared en una fila de bulones, que se cierra al apretar. Se prueba en los cuatro sentidos.', fig=e3.mov('h'))
zg, rg_, kg = max(((z, r, k) for z, r, k in c.AX2 if z['mot'] and k == 1.), key=lambda v: v[1][0])
t(r"""\subsection{Empuje lateral que llega al soporte}
Con un empuje de costado, el eje se corre hasta que los rodillos inclinados del rodamiento de ese lado lo frenan. El reductor se corre con él y dobla el soporte. El empuje se reparte entre los dos rodamientos y el soporte.
\begin{center}
""" + e3.empuje().replace('% esq:dcl', '% esq:dcl') + r"""\\{\small\itshape Eje suelto, visto de costado. Rojo: empuje de la rueda. Azul: lo que toman los dos rodamientos y el soporte.}\end{center}
""")
P('Equilibrio a lo largo del eje', al(r"H=A_1(u)+A_2(u)+k_s\,(u-u_0)\,,\qquad F_z=k_s\,(u-u_0)"), 'Estática y compatibilidad', r'$u$ es el corrimiento del eje y $u_0$, el que tenía al apretar el soporte. $A_1$ y $A_2$ son lo que dan los rodamientos, con la fuerza por rodillo de la NSK E728.')
P('Error de armado', al(r"e=\pm0.10\,\mathrm{mm}\,,\qquad |u_0|=" + box(c.U_AR, 'mm')), 'Exigencias de fabricación y montaje (sección 13)', r'$e$ es la diferencia entre las distancias de los dos rodamientos en el eje y en el cajón, con la dilatación incluida. Se prueban los dos extremos y el centro, con el juego interno entre 0.06 y 0.12\,mm.')
t(r"""\subsection{Flexibilidad del soporte: dos marcos en L}
La chapa horizontal tiene un nervio en cada borde. Cada nervio, con media chapa horizontal y la parte de la cara vertical que tiene arriba, forma un marco en L de tres barras. Los dos marcos trabajan en paralelo, unidos por la carcasa del reductor (Interpretación I-01).
\begin{center}
""" + e3.marcos(YA, YF, EA, BA, BB, g.PZ[0] - g.ZGE) + r"""\\{\small\itshape Los dos marcos. Rojo: ejes de las barras 1, 2 y 3. Azul: carcasa del reductor, rígida, que lleva las fuerzas de K a las patas.}\end{center}
\begin{center}\small\begin{tabular}{@{}clcccc@{}}\toprule Barra & Tramo & $L$ (mm) & $A$ (mm$^2$) & $I$ (mm$^4$) & $J$ (mm$^4$)\\\midrule
1 & Al costado del agujero: $""" + fm(BA, 1) + r"""\times12.7$ & """ + fm(YF - YA, 1) + ' & ' + fm(BA * TT, 0) + ' & ' + fm(BA * TT**3 / 12, 0) + ' & ' + fm(BA * TT**3 / 3, 0) + r"""\\
2 & Debajo del agujero: $135\times12.7$ & """ + fm(YA - ys, 1) + ' & ' + fm(BB * TT, 0) + ' & ' + fm(BB * TT**3 / 12, 0) + ' & ' + fm(BB * TT**3 / 3, 0) + r"""\\
3 & Media chapa horizontal con su nervio & $l_f+6.35$ & """ + fm(c.S1[0] + c.S1[1], 0) + ' & ' + fm(c.S1[3], 0) + ' & ' + fm((BB * TT**3 + hn * tn**3) / 3, 0) + r"""\\\bottomrule\end{tabular}\end{center}
""")
P('Lo que cede una barra', al(r"C_{ij}=\int_0^L\left(\frac{N_iN_j}{EA}+\frac{M_iM_j}{EI}+\frac{T_iT_j}{GJ}+\frac{1.2\,V_iV_j}{GA}\right)ds"), 'Shigley 11.ª ed., capítulo 4, teorema de Castigliano', r'$N_i$, $M_i$, $T_i$ y $V_i$ son el axial, el flector, el torsor y el corte que una fuerza unitaria $i$ aplicada en K produce en la barra. $E=200\,000$ y $G=77\,000$\,MPa.')
P('Marcos en paralelo', al(r"K_m=\left(C_1+C_2+C_3\right)^{-1}\,,\qquad C_s=\left(K_{izq}+K_{der}\right)^{-1}", r"k_s=" + box(c.KS[1.] / 1e3, 'kN/mm', 1)), 'Barras en serie dentro del marco; marcos en paralelo', r'$k_s$ es la rigidez del soporte a lo largo del eje, con el reductor unido al eje. Con el eje tres y diez veces más flexible baja a ' + fm(c.KS[3.] / 1e3, 1) + ' y ' + fm(c.KS[10.] / 1e3, 1) + r'\,kN/mm.')
P('Tramo libre de la chapa horizontal', al(r"l_f=" + u(g.PZ[0] - g.ZGE, 'mm', 1) + r"\;\text{hasta el primer bulón}\,,\qquad l_f=" + u(g.PZ[0] - 17.5 - g.ZGE, 'mm', 1) + r"\;\text{hasta el borde del pie}"), 'CAD del KL2 y del soporte', 'El pie puede sujetar la chapa desde su borde o recién en el bulón. Se resuelven los dos casos y cada verificación usa el peor. La que gobierna la flexión sale con ' + fm(OD[kF]['Lf'], 1) + '\\,mm.')
P('Empuje sobre el soporte', al(r"H=" + u(zg['H'] / zg['nu'], 'kN') + r"\;\Rightarrow\;F_z=" + box(c.FZ[1.], 'kN') + r"\,,\qquad u-u_0=\frac{F_z}{k_s}=" + u(c.FZ[1.] / c.KS[1.] * 1e3, 'mm')), 'Modelo estructural: RISA V28, mayor de los casos I y II', 'Solo con el caso I, el soporte recibe ' + fm(c.FZ1[1.], 2) + r'\,kN. Su rango es ' + fm(c.FR[1.], 2) + r'\,kN entre dos estados cualesquiera y ' + fm(c.FRT[1.], 2) + r'\,kN entre estados de traslación.')
t(r"""\subsection{Reparto entre el eje y el soporte}
Entre el eje y el reductor hay cinco esfuerzos: dos fuerzas, dos momentos y la fuerza a lo largo, que ya se conoce. Los otros cuatro salen de una condición: en K, el soporte y el eje se mueven lo mismo.
""")
P('Condición de compatibilidad', al(r"(C_s+C_e)\,q=C_s\,p_0-\delta\,,\qquad p=p_0-q"), 'Método de las fuerzas; Shigley 11.ª ed., capítulo 4', r'$p_0$ reúne el peso, el par y el empuje, llevados a K. La carcasa se toma rígida. $C_e$ es la flexibilidad del eje entre el rodamiento y K.')
P('Caso que da la mayor fuerza en el eje', al(r"C_s=" + mat(CS), r"C_e=" + mat(CE)), 'Unidades: mm, N y rad', 'Filas y columnas: fuerza en $x$, fuerza en $y$, momento en $x$ y momento en $y$. Rueda patinando, eje con su rigidez.')
t(r"\small" + al(r"C_s\,p_0-\delta=" + SV([ci(float(x), 4) for x in r0]) + r"\;\Rightarrow\;q=" + SV([fm(q[0] / 1e3, 2) + r"\,\mathrm{kN}", fm(q[1] / 1e3, 2) + r"\,\mathrm{kN}", fm(q[2] / 1e6, 3) + r"\,\mathrm{kN\cdot m}", fm(q[3] / 1e6, 3) + r"\,\mathrm{kN\cdot m}"])) + r"\normalsize" + "\n\n")
t(r"""\begin{center}\small\begin{tabular}{@{}lc@{}}\toprule Causa, por separado & Fuerza en el eje (kN)\\\midrule
Movimiento del eje por la carga de la rueda & """ + fm(c.PDT, 1) + r"""\\ Par de placa & """ + fm(c.PPT, 1) + r"""\\ Par con la rueda patinando & """ + fm(c.PPP, 1) + r"""\\ Luz de armado de 0.03\,mm & """ + fm(c.PLZ, 1) + r"""\\\bottomrule\end{tabular}\\{\small\itshape Las causas se suman como vectores, con el peso.}\end{center}
\subsection{Cuerpo libre del soporte}
El soporte recibe $p$ del reductor y lo pasa a la pared por los cuatro bulones. Se muestra el mismo caso, con la rueda patinando.
""")
wS = -c.en(pS, (g.X0, 0., ZP)); zk = g.ZK - ZP
t(r"\begin{center}" + "\n" + e3.dcl_soporte(pS, wS) + r"\\{\small\itshape Soporte suelto, visto de costado. Rojo: lo que le hace el reductor en K. Azul: lo que le devuelve la pared, en el centro de los cuatro bulones (kN, kN·m).}\end{center}" + "\n")
P('Equilibrio del soporte', al(r"\sum F_y=p_y+R_y=" + fm(pS[1] / 1e3, 2) + ("+" if wS[1] >= 0 else "") + fm(wS[1] / 1e3, 2) + r"=0\,,\qquad\sum F_z=p_z+R_z=" + fm(pS[2] / 1e3, 2) + ("+" if wS[2] >= 0 else "") + fm(wS[2] / 1e3, 2) + "=0", r"\sum M_x=m_x-p_y\,z_K+M_x=" + fm(pS[3] / 1e6, 3) + ("-" if pS[1] >= 0 else "+") + fm(abs(pS[1]) / 1e3, 2) + r"\cdot" + fm(zk / 1e3, 4) + ("+" if wS[3] >= 0 else "") + fm(wS[3] / 1e6, 3) + "=" + fm((pS[3] - pS[1] * zk + wS[3]) / 1e6, 3)), 'Estática', r'Momentos respecto del centro de los cuatro bulones; $z_K=' + fm(zk, 2) + r'$\,mm. En $x$ y en los otros dos momentos se procede igual.')
assert abs(pS[3] - pS[1] * zk + wS[3]) < 1.
# reparto entre los marcos y diagramas
dF = OD[kF]; sF = dF['marco']; pm = dF['pm']; LfF = dF['Lf']; xa, xr = g.X0 + sF * EA, xm + sF * bv / 2; L1, L2, L3 = YF - YA, YA - ys, g.ZGE + LfF - ZP
Mx = lambda P_: c.en(pm, P_)[3] / 1e3
CUR = [('N', 'kN', [(0, pm[1] / 1e3), (L1 + L2, pm[1] / 1e3), (L1 + L2, pm[2] / 1e3), (L1 + L2 + L3, pm[2] / 1e3)]), ('V', 'kN', [(0, pm[2] / 1e3), (L1 + L2, pm[2] / 1e3), (L1 + L2, pm[1] / 1e3), (L1 + L2 + L3, pm[1] / 1e3)]),
       ('M', 'N·m', [(0, Mx((xa, YF, ZP))), (L1, Mx((xa, YA, ZP))), (L1 + L2, Mx((xr, ys, ZP))), (L1 + L2 + L3, Mx((xr, ys, g.ZGE + LfF)))])]
t(r"""\subsection{Esfuerzos internos de cada marco}
Los dos marcos se mueven igual en K, porque la carcasa es rígida. Cada uno toma la parte de $p$ que le toca por su rigidez.
""")
P('Parte de cada marco', al(r"p_m=K_m\,C_s\,p\,,\qquad p_{izq}+p_{der}=p"), 'Marcos en paralelo', 'Dentro de cada marco los esfuerzos de una sección salen por estática: son $p_m$ llevado de K a esa sección.')
t(r"\begin{center}" + "\n" + esq.diagramas(CUR, ancho=11., marcas=[(0, 'A'), (L1 + L2, 'B'), (L1 + L2 + L3, 'C')], viga=dict(apoyo='izq')) + r"\\{\small\itshape Marco más cargado, en el caso que gobierna la flexión de la chapa horizontal. A: borde de los suplementos. B: rincón entre la cara vertical y la chapa horizontal. C: primera fila de patas. Abscisa en mm, a lo largo de las barras 1, 2 y 3.}\end{center}" + "\n")
row = lambda nom, v: f"{nom} & {fm(v[0] / 1e3, 2)} & {fm(v[1] / 1e3, 2)} & {fm(v[2] / 1e3, 2)} & {fm(v[3] / 1e3, 0)} & {fm(v[4] / 1e3, 0)} & {fm(v[5] / 1e3, 0)}\\\\\n"
t(r"""\subsection{Esfuerzos de cada verificación}
La tabla da, para cada verificación, los esfuerzos del caso que la gobierna, llevados a su sección. Los de resistencia llevan el factor de carga; los rangos de fatiga, no. Al pasar de una sección a otra los momentos cambian con el brazo: por ejemplo, $M_x$ cambia en $F_z$ por la diferencia de altura y en $F_y$ por la distancia a lo largo del eje. Las filas de las patas están en el plano de apoyo del pie.
\begin{center}\footnotesize\setlength{\tabcolsep}{4pt}\begin{tabular}{@{}l cccccc@{}}\toprule Sección y verificación & $F_x$ (kN) & $F_y$ (kN) & $F_z$ (kN) & $M_x$ (N·m) & $M_y$ (N·m) & $M_z$ (N·m)\\\midrule
""" + row('Patas, resistencia', OD['Epata']['f']) + row('Patas, rango con tracción', OD['Hpata']['f']) + row('Patas, deslizamiento', OD['Edesl']['f']) + row('Chapa horizontal, un marco', dF['qm']) + row('Un marco, rango en la raíz', OD['Rraiz']['qm']) + row('Un marco, rango en la primera fila', OD['Rfila']['qm'])
  + row('Cordones contra la cara vertical', OD['Ecord']['a']) + row('Cordones, rango', OD['Rcord']['a']) + row('Cara vertical, suplementos', c.en(OD['Ecara']['pr'], (g.X0, YF, ZP))) + row('Cara vertical, suplementos, rango', c.en(OD['Rcara']['pr'], (g.X0, YF, ZP)))
  + row('Cara vertical, pie de los cordones', c.en(OD['Epie']['pr'], (xm, g.YP + 6, ZP))) + row('Bulones a la pared, corte', OD['EV']['w']) + row('Bulones a la pared, tracción', OD['ET']['w']) + r"""\bottomrule\end{tabular}\end{center}
""")
t(fatiga(('B', 'C', 'D', "E'")))
# --- eje hueco
t(r"\section{Verificaciones: eje hueco del reductor}" + "\n")
ban('Fuerza a lo largo del eje hueco del KL2', 'Fuerza a lo largo del eje hueco', 'Mayor empuje de los casos I y II, sin $\\nu$', c.FZ[1.], 7.52)
P('Fuerza a lo largo', al(r"F_z=" + fm(c.FZ[1.], 2) + r"\,\mathrm{kN}\le7.52\,\mathrm{kN}"), 'Fabricante: Lentax 723, pág. 16, KL2 de eje hueco, 21 a 40 rpm (752\\,daN)', 'Es la parte del empuje lateral que llega al soporte y cruza el reductor.')
ban('Fuerza sobre el eje hueco del KL2', 'Fuerza sobre el eje hueco', 'Rueda patinando, sin $\\nu$', hypot(q[0], q[1]) / 1e3, 18.8)
P('Fuerza radial', al(r"F=\sqrt{q_x^2+q_y^2}=\sqrt{" + fm(abs(q[0]) / 1e3, 2) + "^2+" + fm(abs(q[1]) / 1e3, 2) + "^2}=" + box(hypot(q[0], q[1]) / 1e3, 'kN') + r"\le18.8\,\mathrm{kN}"), 'Fabricante: Lentax 723, pág. 16, KL2 de eje hueco, 21 a 40 rpm', 'Con el par de placa el máximo es ' + fm(O['Fserv'], 2) + r'\,kN.')
P('Fuerzas y momento juntos', al(r"M_K=" + u(O['Kserv'], 'kN·m') + r"\;\text{en servicio}\,,\qquad M_K=" + u(O['Kpat'], 'kN·m') + r"\;\text{con la rueda patinando}"), 'Compatibilidad, sección 5', 'Además de la fuerza, el eje le hace al eje hueco un momento, en el centro de su largo. El catálogo solo da fuerzas admisibles, aplicadas en el centro de la punta de eje: no da un momento admisible ni dice cuánto baja una fuerza en presencia de la otra. Por eso queda como Supuesto S-CR70, a confirmar con el fabricante.')
# --- patas
t(r"\section{Verificaciones: patas del motorreductor}" + "\n")
def pata(k):
    f = OD[k]['f']; s_, r_, m_ = OD[k]['pt']; T_ = max(r_ / 2 + abs(m_) / bz, 0.) / 1e3
    return al(r"R=\frac{F_y}{2}\pm\frac{M_z}{b_x}=\frac{" + fm(f[1] / 1e3, 2) + r"}{2}" + ("+" if s_ * f[5] >= 0 else "-") + r"\frac{" + fm(abs(f[5]) / 1e6, 3) + r"}{0.150}=" + u(r_ / 1e3, 'kN'), r"T=\frac{R}{2}+\frac{|M_x^{m}|}{b_z}=\frac{" + fm(r_ / 1e3, 2) + r"}{2}+\frac{" + fm(abs(m_) / 1e6, 3) + r"}{0.165}=" + box(T_, 'kN')), T_
tx, v = pata('Epata'); ban('Bulones de las patas: tracción', 'M16 8.8 de las patas', Tc('Epata')[0], c.TTP, .75 * 600 * Ab / 1e3, fs=(Tc('Epata')[1], .75))
P('Tracción en el bulón más cargado', tx, 'Estática; Interpretación I-04', r'$R$ es lo que tira un lado, con el par $M_z$ como cupla entre los dos lados. $M_x^{m}$ es el momento del marco de ese lado, en el plano de apoyo de las patas: lo equilibran sus dos bulones, a $b_z$ entre sí. El dibujo da el tiro de los cuatro, en kN.')
P('Palanca del pie contra la chapa', al(r"\frac QT=\frac{b'}{a'}=\frac{" + fm(c.BP_, 1) + r"}{1.25\cdot" + fm(c.BPN, 1) + "+8}=" + u(c.QPT, '', 2), r"T+Q=" + fm(v, 2) + X + fm(1 + c.QPT, 2) + "=" + box(c.TTP, 'kN')), 'Tamboli, capítulo 2; Interpretación I-06', "Cuando la pata tira, la chapa se dobla y el pie puede hacer tope más allá del bulón. Ese apoyo $Q$ se suma al tiro. Se toma entero, como si el nervio no tomara momento. $b$ va del bulón al nervio; $a'$, del borde del bulón al apoyo, con el tope de $1.25\\,b$.")
P('Resistencia', al(r"\phi R_n=0.75\,F_{nt}\,A_b=0.75\cdot600\cdot" + fm(Ab, 1) + r"\cdot10^{-3}=" + box(.75 * 600 * Ab / 1e3, 'kN')), 'Norma: AISC 360-22, J3.7, ec. J3-1 y tabla J3.2', 'Resistencia a tracción de un M16 8.8.')
ban('Patas: que no se separen de la chapa', 'Patas: tracción contra', Tc('Epata')[0], c.TTP, 91.); P('Tracción contra pretensado', al(r"T=" + fm(c.TTP, 2) + r"\,\mathrm{kN}\le T_b=91\,\mathrm{kN}"), 'Norma: AISC 360-22, tabla J3.1M, M16 grupo 120', 'Mientras el tiro no supere el pretensado, la pata no se despega de la chapa.')
tx, vh = pata('Hpata'); K1, K2, K3 = (q / 1e3 for q in c.KM_); ban('Bulones de las patas: fatiga', 'M16 de las patas: fatiga', CI, c.SGP, c.SGA / 2); P('Tracción que va y viene', tx, 'Misma expresión, en servicio, con el peso y la luz de armado', 'En cada ciclo el tiro va de cero a este valor. La parte del ciclo que comprime la pata pasa por contacto.')
P('Parte que llega al bulón', al(r"k=\frac{0.5774\,\pi E d}{\ln\frac{(1.155h+D-d)(D+d)}{(1.155h+D+d)(D-d)}}\,,\quad k_m=\left(\frac1{" + fm(K1, 0) + r"}+\frac1{" + fm(K2, 0) + r"}+\frac1{" + fm(K3, 0) + r"}\right)^{-1}=" + fm(c.KMP / 1e3, 0) + r"\,\mathrm{kN/mm}", r"k_b=\frac{A_b\,E}{l}=\frac{201.1\cdot207}{" + fm(c.LG_, 1) + "}=" + fm(c.KBA / 1e3, 0) + r"\,\mathrm{kN/mm}\,,\quad C=\frac{k_b}{k_b+k_m}=" + box(c.CBP, '', 3)), 'Shigley 11.ª, secciones 8-4 y 8-5; tabla 8-8; Interpretación I-03', 'La junta apretada se reparte la carga con el bulón según su rigidez. Se apilan tres conos: media junta en la fundición del pie ($E=100$\\,GPa), la chapa de acero y el resto en fundición. El bulón se cuenta con la caña entera, sin rosca, que lo hace más rígido.')
P('Amplitud y resistencia', al(r"\sigma_a=\frac{C\,(T+Q)}{2\,A_t}=\frac{" + fm(c.CBP, 3) + X + fm(vh * (1 + c.QPT) * 1e3, 0) + r"}{2\cdot157}=" + box(c.SGP, 'MPa', 1) + r"\,,\quad\sigma_i=\frac{91\,000}{157}=" + u(c.SIP, 'MPa', 0), r"S_a=\frac{S_e\,(S_{ut}-\sigma_i)}{S_{ut}+S_e}=\frac{129\,(830-" + fm(c.SIP, 0) + r")}{830+129}=" + u(c.SGA, 'MPa', 1) + r"\,,\quad\frac{S_a}{2}=" + box(c.SGA / 2, 'MPa', 1)), 'Shigley 11.ª, ec. 8-35 y 8-38, tabla 8-17', 'Con la palanca incluida. $S_e=129$\\,MPa es la resistencia a fatiga de un M16 8.8 de rosca laminada. El factor 2 es el que usa el proyecto en los mecanismos.')
P('Control con la regla literal de AISC', al(r"S=\frac{T+Q}{A_t}=\frac{" + fm(vh * (1 + c.QPT) * 1e3, 0) + "}{157}=" + box(c.SGL, 'MPa', 1) + r"\,,\quad F_{TH}=48\,\mathrm{MPa}\,,\quad\frac{S}{F_{TH}}=" + fm(c.SGL / 48, 2)), 'AISC 360-22, apéndice 3.4 y tabla A-3.1, categoría G', 'Si lo apretado no es todo de acero, la norma manda contar toda la carga y la palanca en el bulón, como si no hubiera pretensado. Es una cota: mientras la junta no se separe, el bulón recibe solo la parte $C$. Que decida una regla o la otra queda como Supuesto S-CR71.')
f = OD['Edesl']['f']; r2 = bx**2 + bz**2; vx, vz = (abs(f[0]) / 4 + abs(f[4]) * bz / 2 / r2) / 1e3, (abs(f[2]) / 4 + abs(f[4]) * bx / 2 / r2) / 1e3; Vd = hypot(vx, vz); Rd = .85 * .30 * 1.13 * 91. * (1 - O['Epata'] / (1.13 * 91.))
ban('Patas: deslizamiento sobre la chapa', 'Patas: deslizamiento', Tc('Edesl')[0], Vd, Rd, fs=(Tc('Edesl')[1], .85))
P('Fuerza en el bulón más cargado', al(r"V_x=\frac{F_x}{4}+\frac{M_y\,b_z/2}{b_x^2+b_z^2}=" + fm(abs(f[0]) / 4e3, 2) + "+" + fm(abs(f[4]) * bz / 2 / r2 / 1e3, 2) + "=" + u(vx, 'kN'), r"V_z=\frac{F_z}{4}+\frac{M_y\,b_x/2}{b_x^2+b_z^2}=" + fm(abs(f[2]) / 4e3, 2) + "+" + fm(abs(f[4]) * bx / 2 / r2 / 1e3, 2) + "=" + u(vz, 'kN'), r"V=\sqrt{V_x^2+V_z^2}=" + box(Vd, 'kN')), 'Grupo de bulones, método elástico', r'$b_x^2+b_z^2$ es la suma de los cuadrados de las cuatro distancias al centro. Las partes de cada dirección se suman con el mismo sentido.')
P('Resistencia', al(r"\phi R_n=0.85\,\mu\,D_u\,T_b\left(1-\frac{T}{D_u\,T_b}\right)=0.85\cdot0.30\cdot1.13\cdot91\left(1-\frac{" + fm(O['Epata'], 2) + r"}{1.13\cdot91}\right)=" + box(Rd, 'kN')), 'Norma: AISC 360-22, J3.9, ec. J3-4, y J3.10, ec. J3-5a', r'Superficie clase A y $\phi=0.85$, por los agujeros holgados del pie. $T$ es la mayor tracción, aunque no sea del mismo caso.')
# --- chapa horizontal
t(r"\section{Verificaciones: chapa horizontal y nervios}" + "\n")
def secc(k):
    d_, S, qm, sm = marco_(k); hh = S[1] / tn; ag = 18. if d_['sec'] == 'fila' else 0.; A_ = S[0] + S[1]; Wy = TT * (BB**3 - ag**3) / 6 / BB if ag else TT * BB**2 / 6; sn_ = abs(qm[2]) / A_ + abs(qm[4]) / Wy; assert abs(sn_ - sm[2]) < 1e-6
    geo = al(r"A^{T}=" + fm(S[0], 0) + "+" + fm(S[1], 0) + "=" + u(A_, 'mm^2', 0) + r"\,,\quad c^{T}=\frac{" + fm(S[1], 0) + r"\,(6.35+" + ('10+' if d_['sec'] == 'raiz' else '') + fm(hh / 2, 1) + ")}{" + fm(A_, 0) + "}=" + u(S[2], 'mm'), r"I^{T}=\sum\left(\frac{b\,h^3}{12}+A\,e^2\right)=" + box(S[3], 'mm^4', 0))
    ten = al(r"\sigma_N=\frac{F_z}{A^{T}}+\frac{M_y}{W_y}=\frac{" + fm(abs(qm[2]), 0) + "}{" + fm(A_, 0) + r"}+\frac{" + ci(abs(qm[4]), 1) + "}{" + fm(Wy, 0) + "}=" + u(sn_, 'MPa'), r"\sigma_A=\frac{M_x\,(6.35+c^{T})}{I^{T}}+\sigma_N=\frac{" + ci(abs(qm[3]), 2) + r"\cdot" + fm(TT / 2 + S[2], 2) + "}{" + fm(S[3], 0) + "}+" + fm(sn_, 2) + "=" + box(sm[0], 'MPa', 1),
             r"\sigma_C=\frac{M_x\,(6.35+30-c^{T})}{I^{T}}+\sigma_N=\frac{" + ci(abs(qm[3]), 2) + r"\cdot" + fm(TT / 2 + hn - S[2], 2) + "}{" + fm(S[3], 0) + "}+" + fm(sn_, 2) + "=" + box(sm[1], 'MPa', 1))
    return geo, ten, {'raiz': 'en la raíz, contra la cara vertical, con el nervio recortado por el chaflán', 'cordon': 'donde termina el chaflán del nervio', 'fila': 'en la primera fila de patas, con el agujero Ø18 descontado'}[d_['sec']], d_, S, qm, sm
geo, ten, donde, d_, S, qm, sm = secc(kF); JT = (BB * TT**3 + hn * tn**3) / 3; tt = abs(qm[5]) * TT / JT; MH['hor'] = (max(sm[:2]), tt)
ban('Chapa horizontal con sus nervios: flexión', 'Chapa horizontal con sus nervios: flexión', Tc(kF)[0], max(sm[:2]), 211.5, fs=(Tc(kF)[1], .9))
P('Sección', geo, 'CAD', 'Media chapa horizontal, de $135\\times12.7$, con su nervio de 9.5. Gobierna la sección ' + donde + '. G es su baricentro, a $c^{T}$ bajo el plano medio de la chapa.')
P('Tensiones en los puntos de la sección', ten, 'Flexión compuesta de viga; esfuerzos del marco más cargado', 'A es la cara de arriba de la chapa y C, el borde de abajo del nervio. La parte pareja $\\sigma_N$ se suma en valor absoluto en los dos, del lado seguro. El dibujo da la parte de flexión, en MPa.')
c0, r0_, _ = esq.principales(max(sm[:2]), tt)
P('Estado de tensión del punto más cargado', al(r"\tau=\frac{M_z\,t}{J}=\frac{" + ci(abs(qm[5]), 2) + r"\cdot12.7}{" + fm(JT, 0) + "}=" + u(tt, 'MPa'), r"\sigma_{1,2}=\frac{\sigma}{2}\pm\sqrt{\left(\frac{\sigma}{2}\right)^2+\tau^2}=" + fm(c0 + r0_, 1) + r"\;\text{y}\;" + fm(c0 - r0_, 1) + r"\,\mathrm{MPa}", r"\sigma=" + box(max(sm[:2]), 'MPa', 1) + r"\le\phi F_y=0.90\cdot235=211.5\,\mathrm{MPa}"), 'Shigley 11.ª ed., capítulo 3, círculo de Mohr; Norma: AISC 360-22, F', 'El corte de torsión es chico y casi no cambia las tensiones principales. La norma compara la tensión normal con la de fluencia.')
dT = OD['Etors']; qT = dT['qm']; ban('Chapa horizontal con sus nervios: torsión', 'Chapa horizontal con sus nervios: corte de torsión', Tc('Etors')[0], abs(qT[5]) * TT / JT, .9 * .6 * 235, fs=(Tc('Etors')[1], .9))
P('Corte por torsión', al(r"J=\frac{135\cdot12.7^3+30\cdot9.5^3}{3}=" + u(JT, 'mm^4', 0), r"\tau=\frac{M_z\,t}{J}=\frac{" + ci(abs(qT[5]), 2) + r"\cdot12.7}{" + fm(JT, 0) + "}=" + box(abs(qT[5]) * TT / JT, 'MPa') + r"\le0.90\cdot0.6\cdot235=126.9\,\mathrm{MPa}"), 'Torsión de sección abierta de pared delgada; Norma: AISC 360-22, H3.3', 'El momento $M_z$ que le queda a cada marco lo toma por torsión propia la media chapa con su nervio.')
geo, ten, donde, d_, S, qm, sm = secc('Rraiz'); ban('Raíz de los filetes de la chapa horizontal: fatiga', 'Chapa horizontal, raíz', CI, sm[0])
P('Rango en la chapa', ten, 'Misma expresión, con el rango de servicio', 'Sección ' + donde + '. Decide el punto A, en la chapa: ahí están los dos filetes contra la cara vertical.')
P('Rango admisible en la raíz de dos filetes', al(r"R_{FIL}=\frac{0.103+1.24\,(w/t)}{t^{0.167}}=\frac{0.103+1.24\cdot(6/12.7)}{12.7^{0.167}}=" + fm(c._rf, 3), r"F_{SR}=6900\,R_{FIL}\left(\frac{4.4}{1.2\cdot10^6}\right)^{0.333}=" + box(c._rf * 6900 * (4.4 / 1.2e6)**(1 / 3), 'MPa', 1)), "Norma: AISC 360-22, apéndice 3, ec. A-3-5M y A-3-6M, categoría C''", 'La curva del dibujo es la de la categoría C; el factor $R_{FIL}$ la baja.')
geo, ten, donde, d_, S, qm, sm = secc(kE); ban('Donde termina el cordón del nervio: fatiga', 'Chapa horizontal donde termina', CI, sm[0])
P('Rango en la chapa', ten, 'Misma expresión, con el rango de servicio', 'El cordón entre nervio y chapa termina en el chaflán, a 10\\,mm de la cara vertical. Se usa el mayor rango de todo el tramo libre: sección ' + donde + '.')
P('Rango admisible', al(r"F_{SR}=6900\left(\frac{0.39}{1.2\cdot10^6}\right)^{0.333}=" + box(c.fsr("E'"), 'MPa', 1)), "Norma: AISC 360-22, tabla A-3.1, caso 3.3, categoría E'; Interpretación I-05", 'Extremo de un cordón longitudinal: es el detalle de la tabla más parecido, con su categoría más baja.')
geo, ten, donde, d_, S, qm, sm = secc('Rfila'); ban('Chapa horizontal en la primera fila de patas: fatiga', 'Chapa horizontal en la primera', CI, sm[0])
P('Rango de tensión', ten, 'Norma: AISC 360-22, tabla A-3.1, categoría D', 'Sección neta en el agujero Ø18 de la pata.')
dn = OD['Rnervio']; ban('Nervio, borde de abajo: fatiga', 'Nervio, borde de abajo', CI, dn['sm'][1])
geo, ten, donde, d_, S, qm, sm = secc('Rnervio'); P('Rango de tensión', ten, 'Norma: AISC 360-22, tabla A-3.1, categoría B', 'Punto C de la sección ' + donde + ', con el caso que más lo carga, que no es el mismo de la chapa. El borde es metal base, sin cordones.')
vp, vr = O['Epata'], O['Rpata']; ban('Chapa entre patas y nervios: flexión', 'Chapa entre patas y nervios: flexión', Tc('Epata')[0], c.SPN, 211.5, fs=(Tc('Epata')[1], .9))
P('Brazo y ancho', al(r"b=\frac{" + fm(bv, 1) + r"-150-9.5}{2}=" + u(c.BPN, 'mm', 1) + r"\,,\quad b'=b-\frac{16}{2}=" + u(c.BP_, 'mm', 1) + r"\,,\quad w_b=b+" + fm(g.S_Z - g.PZ[1], 1) + "=" + box(c.WPN, 'mm', 1)), 'CAD; Interpretación I-06; Tamboli, capítulo 2', "El pie del KL2 es macizo, de 28\\,mm, y llega casi hasta los nervios. Cuando empuja hacia abajo la fuerza pasa por contacto junto al nervio. Cuando tira, lo hace por los bulones: ese es el caso que dobla la chapa. $b'$ va del borde del bulón a la cara del nervio. El otro nervio cierra el equilibrio: con la chapa apoyada en los dos, el momento en el borde del bulón es " + fm((c.BPN + c.tn / 2 - 8) * (c.bv - c.BPN - c.tn / 2 + 8) / c.bv, 1) + r"\,$T$, menor que el que se usa.")
P('Flexión de la chapa hacia el nervio', al(r"\sigma_x=\frac{4\,T\,b'}{w_b\,t^2}=\frac{4\cdot" + fm(vp * 1e3, 0) + X + fm(c.BP_, 1) + "}{" + fm(c.WPN, 1) + r"\cdot12.7^2}=" + box(c.SVE, 'MPa', 1)), 'AISC 360-22, F11 (módulo plástico)', '$T$ es el mayor tiro de un bulón de las patas.')
P('Las dos flexiones juntas', al(r"\sigma_e=\sqrt{\sigma_x^2+\sigma_z^2+\sigma_x\,\sigma_z}=\sqrt{" + fm(c.SVE, 1) + "^2+" + fm(O['Efila'], 1) + "^2+" + fm(c.SVE, 1) + X + fm(O['Efila'], 1) + "}=" + box(c.SPN, 'MPa', 1) + r"\le211.5\,\mathrm{MPa}"), 'Von Mises, tensión plana', r'$\sigma_z$ es la mayor tensión de la chapa como ala del marco, en la primera fila de patas. Se toma con signo opuesto, que es lo peor.')
ban('Chapa entre patas y nervios: fatiga', 'Chapa entre patas y nervios: fatiga', CI, c.SVR)
P('Rango de tensión', al(r"S=\frac{6\,T_r\,b'}{w_b\,t^2}=\frac{6\cdot" + fm(vr * 1e3, 0) + X + fm(c.BP_, 1) + "}{" + fm(c.WPN, 1) + r"\cdot12.7^2}=" + box(c.SVR, 'MPa', 1) + r"\le F_{SR}=" + u(c.fsr('B'), 'MPa', 1)), 'Norma: AISC 360-22, tabla A-3.1, caso 2.1, categoría B', 'Los bulones están pretensados y la unión no desliza, así que vale la sección bruta. $T_r$ es el tiro con el rango completo de servicio.')
# --- cordones
t(r"\section{Verificaciones: cordones}" + "\n")
LC, yc, ICx, ICy, CD = c.LC, c.yc_, c.ICx, c.ICy, c.CD
t(r"""\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Cordón & Une & Cateto y largo (mm) & Símbolo\\\midrule
C1 & Chapa horizontal con la cara vertical, arriba y abajo & 6, $2\times270$ & filete, los dos lados\\
C2 & Cada nervio con la cara vertical, bajo el chaflán & 6, $4\times20$ & filete, los dos lados\\
C3 & Cada nervio con la chapa horizontal & 6, corrido menos 10 del chaflán & filete, los dos lados\\\bottomrule\end{tabularx}\end{center}
""")
P('Resistencia por milímetro: aporte y metal base de las dos piezas', al(r"\text{aporte}:\;\phi r_w=0.75\cdot0.6\cdot480\cdot0.707\cdot5=" + box(.45 * 480 * .707 * 5, 'N/mm', 1), r"\text{nervio de 9.5, dos filetes}:\;0.75\cdot0.6\cdot360\cdot\frac{9.5}{2}=" + u(.45 * 360 * 4.75, 'N/mm', 1), r"\text{chapas de 12.7, dos filetes}:\;0.75\cdot0.6\cdot360\cdot\frac{12.7}{2}=" + u(.45 * 360 * 6.35, 'N/mm', 0)), 'Norma: AISC 360-22, J2.2b(c), J2.4 y J4.2', r'Los cordones C2 miden 20\,mm, menos de cuatro catetos. Por eso se cuentan con un cateto de un cuarto de su largo, 5\,mm, en todo el grupo contra la cara vertical. Cada chapa reparte su espesor entre sus dos filetes. Decide el menor de los tres.')
P('Grupo de cordones contra la cara vertical', al(r"L_w=" + u(LC, 'mm', 0) + r"\,,\quad \bar y_w=" + u(yc, 'mm') + r"\,,\quad I_x=" + u(ICx, 'mm^3', 0) + r"\,,\quad I_y=" + u(ICy, 'mm^3', 0)), 'Cordones como líneas; Manual AISC, parte 8', 'Dos cordones de 270 en la chapa horizontal y cuatro de 20 en los nervios.')
def cor(k):
    a = OD[k]['a']; mx, tz = a[3] - a[2] * yc, a[5] + a[0] * yc
    f = lambda x, y: (abs(a[2]) / LC + abs(mx * (y - yc)) / ICx + abs(a[4] * x) / ICy, abs(a[0]) / LC + abs(tz * (y - yc)) / (ICx + ICy), abs(a[1]) / LC + abs(tz * x) / (ICx + ICy))
    z = max((f(x, y) for l in CD for x, y in l), key=lambda v: hypot(*v)); return al(r"r_n=\frac{F_z}{L_w}+\frac{M_x\,y}{I_x}+\frac{M_y\,x}{I_y}=" + u(z[0], 'N/mm', 1), r"r_x=\frac{F_x}{L_w}+\frac{M_z\,y}{I_x+I_y}=" + u(z[1], 'N/mm', 1) + r"\,,\quad r_y=\frac{F_y}{L_w}+\frac{M_z\,x}{I_x+I_y}=" + u(z[2], 'N/mm', 1), r"r=\sqrt{r_n^2+r_x^2+r_y^2}=" + box(hypot(*z), 'N/mm', 1)), hypot(*z)
tx, v = cor('Ecord'); ban('Cordones contra la cara vertical: resistencia', 'Cordones de 6 contra la cara vertical', Tc('Ecord')[0], v, .45 * 480 * .707 * 5, fs=(Tc('Ecord')[1], .75), exacta=True); P('Fuerza en el punto más cargado', tx, 'Método elástico; Manual AISC, parte 8', 'Esfuerzos de la fila «cordones contra la cara vertical» de la tabla. En rojo, el punto más cargado.')
tx, v = cor('Rcord'); ban('Cordones contra la cara vertical: fatiga', 'Cordones de 6 contra la cara vertical: fatiga', CI, v / (.707 * 5)); P('Rango en la garganta', tx, 'Misma expresión, con el rango de servicio', 'Fuerza por milímetro en el mismo punto del grupo, con el rango.'); P('Tensión', al(r"S=\frac{r}{0.707\cdot5}=\frac{" + fm(v, 1) + r"}{0.707\cdot5}=" + box(v / .707 / 5, 'MPa', 1) + r"\le F_{SR}=" + u(c.fsr('F'), 'MPa', 1)), 'Norma: AISC 360-22, tabla A-3.1, categoría F', 'Corte en la garganta de 5\\,mm, contra el rango admisible.')
def tir(k, v): qn = O[k + 'pata'] * 1e3 / c.WPN / 2; w_ = hypot(v, qn); return w_, al(r"r_t=\frac{T}{2\,w_b}=\frac{" + fm(O[k + 'pata'] * 1e3, 0) + "}{2\cdot" + fm(c.WPN, 1) + "}=" + u(qn, 'N/mm', 1) + r"\,,\quad r'=\sqrt{r^2+r_t^2}=" + box(w_, 'N/mm', 1))
def ras(k): d_ = OD[k]; a = d_['qc']; v = abs(a[1]) * c.S1[0] * c.S1[2] / c.S1[3] / 2 * d_['Lf'] / (d_['Lf'] - 10); return al(r"r=\frac{F_y^{m}\,A_1\,c^{T}}{2\,I^{T}}\cdot\frac{l_f}{l_f-10}=\frac{" + fm(abs(a[1]), 0) + r"\cdot" + fm(c.S1[0], 0) + X + fm(c.S1[2], 3) + r"}{2\cdot" + fm(c.S1[3], 0) + r"}\cdot" + fm(d_['Lf'] / (d_['Lf'] - 10), 3) + "=" + box(v, 'N/mm', 1)), v
tx, v = ras('Eras'); vt, tt_ = tir('E', v); ban('Cordones entre nervio y chapa horizontal: resistencia', 'Cordones de 6 entre nervio y chapa horizontal: rasante y tiro', Tc('Eras')[0], vt, 769.5, fs=(Tc('Eras')[1], .75)); P('Fuerza rasante', tx, 'Flujo de corte de viga, en dos filetes', r'$F_y^{m}$ es el corte del marco y $A_1$, el área de la media chapa. El último factor concentra la fuerza del tramo libre en el cordón que queda fuera del chaflán. La resistencia es la del nervio.'); P('Con el tiro de la pata', tt_, 'Estática; Interpretación I-06', 'La chapa cuelga del nervio por estos dos cordones. $T$ es el tiro mayor de un bulón, aunque no sea del mismo caso.')
tx, v = ras('Rras'); vt, tt_ = tir('R', v); ban('Cordones entre nervio y chapa horizontal: fatiga', 'Cordones de 6 entre nervio y chapa horizontal: fatiga', CI, vt / .707 / 6); P('Rango', tx, 'Misma expresión, con el rango de servicio', 'Fuerza rasante por milímetro, con el rango del corte del marco.'); P('Con el tiro de la pata', tt_, 'Estática; Interpretación I-06', 'Con el rango del tiro.'); P('Tensión', al(r"S=\frac{" + fm(vt, 1) + r"}{0.707\cdot6}=" + box(vt / .707 / 6, 'MPa', 1) + r"\le F_{SR}=" + u(c.fsr('F'), 'MPa', 1)), 'Norma: AISC 360-22, tabla A-3.1, categoría F', 'Corte en la garganta de 6\\,mm, contra el rango admisible.')
# --- cara vertical
t(r"""\section{Verificaciones: cara vertical}
Al costado del agujero la cara vertical queda reducida a dos franjas. Cada franja lleva la mitad de las fuerzas. Los momentos que giran una franja respecto de la otra pasan como una cupla de fuerzas entre las dos (Interpretación I-02).
""")
def car(k, vm):
    q_, Mf, N_, Mi, sg, ta = cara_(k)
    a1 = al(r"N=\frac{F_y}{2}+\frac{M_z}{2\,e^{F}}=\frac{" + fm(q_[1], 0) + r"}{2}+\frac{" + ci(q_[5], 2) + r"}{2\cdot" + fm(EF, 1) + "}=" + u(N_, 'N', 0), r"M=\frac{M_x}{2}+\frac{M_y}{2\,e^{F}}\,h=\frac{" + ci(q_[3], 2) + r"}{2}+\frac{" + ci(q_[4], 2) + r"}{2\cdot" + fm(EF, 1) + r"}\cdot" + fm(YF - g.YP, 0) + "=" + u(Mf, 'N\\,mm', 0), r"M_i=\frac{F_x}{2}\,a=\frac{" + fm(q_[0], 0) + r"}{2}\cdot" + fm(YF - YA, 0) + "=" + u(Mi, 'N\\,mm', 0))
    a2 = al(r"\sigma=\frac{6\,M}{b^{F}t^2}+\frac{N}{b^{F}t}+\frac{6\,M_i}{t\,(b^{F})^2}=\frac{6\cdot" + fm(Mf, 0) + "}{" + fm(BF, 1) + r"\cdot12.7^2}+\frac{" + fm(N_, 0) + "}{" + fm(BF, 1) + r"\cdot12.7}+\frac{6\cdot" + fm(Mi, 0) + r"}{12.7\cdot" + fm(BF, 1) + "^2}=" + u(sg, 'MPa', 1), r"\tau=\frac{F_x}{2\,b^{F}t}=" + u(ta, 'MPa', 1),
            (r"\sigma_{eq}=\sqrt{\sigma^2+3\,\tau^2}=" + box(sqrt(sg**2 + 3 * ta**2), 'MPa', 1)) if vm else (r"S=\frac{\sigma}{2}+\sqrt{\left(\frac{\sigma}{2}\right)^2+\tau^2}=" + box(sg / 2 + hypot(sg / 2, ta), 'MPa', 1)))
    return a1, a2, sqrt(sg**2 + 3 * ta**2) if vm else sg / 2 + hypot(sg / 2, ta)
EX1 = r'Sección en el borde de abajo de los suplementos. $b^{F}=' + fm(BF, 1) + r'$ y $e^{F}=' + fm(EF, 1) + r'$\,mm. $h$ es la altura sobre la chapa horizontal y $a$, lo que sobresale la franja al costado del agujero.'
a1, a2, v = car('Ecara', True); ban('Cara vertical junto a los suplementos: flexión', 'Cara vertical junto a los bulones a la pared: flexión', Tc('Ecara')[0], v, 211.5, fs=(Tc('Ecara')[1], .9)); P('Esfuerzos de una franja', a1, 'Estática', EX1)
P('Estado de tensión en la cara de la franja', a2, 'Shigley 11.ª ed., capítulo 3; Norma: AISC 360-22, F11, $\\phi F_y=211.5$\\,MPa', 'Las tres partes de $\\sigma$ se suman en la esquina de la franja. La tensión equivalente es la de la energía de distorsión.')
a1, a2, v = car('Rcara', False); ban('Cara vertical junto a los suplementos: fatiga', 'Cara vertical junto a los bulones a la pared: fatiga', CI, v); P('Esfuerzos de una franja', a1, 'Estática, con el rango de servicio', 'Las mismas expresiones, con el rango de cada esfuerzo.'); P('Rango de la tensión principal', a2, 'Norma: AISC 360-22, tabla A-3.1, caso 2.1, categoría B', 'Metal base junto a una unión de deslizamiento crítico: los bulones van pretensados y se verifica que no deslicen.')
a1, a2, v = car('Scara', False); ban('Cara vertical junto a los suplementos: control con oblicuidad', 'Cara vertical, control con oblicuidad invertida en cada movimiento: junto', OB_, v); P('Esfuerzos de una franja', a1, 'Estática', 'Rango con el empuje lateral invertido en cada movimiento.'); P('Rango de la tensión principal', a2, 'Norma: AISC 360-22, tabla A-3.1, categoría B, con $0.575\\cdot10^6$ ciclos', 'El rango admisible sube, porque los ciclos son menos.')
def pie(k, vm):
    q_, sg, ta = pie_(k)
    return al(r"\sigma=\frac{6\,M_x}{b\,t^2}+\frac{F_y}{b\,t}+\frac{6\,M_z}{t\,b^2}=\frac{6\cdot" + ci(q_[3], 2) + r"}{270\cdot12.7^2}+\frac{" + fm(q_[1], 0) + r"}{270\cdot12.7}+\frac{6\cdot" + ci(q_[5], 2) + r"}{12.7\cdot270^2}=" + u(sg, 'MPa', 1), r"\tau=\frac{F_x}{b\,t}+\frac{3\,M_y}{b\,t^2}=\frac{" + fm(q_[0], 0) + r"}{270\cdot12.7}+\frac{3\cdot" + ci(q_[4], 2) + r"}{270\cdot12.7^2}=" + u(ta, 'MPa', 1),
              (r"\sigma_{eq}=\sqrt{\sigma^2+3\,\tau^2}=" + box(sqrt(sg**2 + 3 * ta**2), 'MPa', 1)) if vm else (r"S=\frac{\sigma}{2}+\sqrt{\left(\frac{\sigma}{2}\right)^2+\tau^2}=" + box(sg / 2 + hypot(sg / 2, ta), 'MPa', 1))), sqrt(sg**2 + 3 * ta**2) if vm else sg / 2 + hypot(sg / 2, ta)
tx, v = pie('Epie', True); ban('Cara vertical en el pie de los cordones: flexión', 'Cara vertical en el pie de los cordones: flexión', Tc('Epie')[0], v, 211.5, fs=(Tc('Epie')[1], .9)); P('Tensiones y estado del punto', tx, 'Flexión y torsión de sección rectangular; Norma: AISC 360-22, F11', 'Debajo del agujero la cara vertical está entera: sección de $270\\times12.7$, a 6\\,mm sobre la chapa horizontal. $M_y$ la tuerce.')
tx, v = pie('Rpie', False); ban('Cara vertical en el pie de los cordones: fatiga', 'Cara vertical en el pie de los cordones: fatiga', CI, v); P('Tensiones y rango principal', tx, 'Norma: AISC 360-22, tabla A-3.1, categoría C', 'Pie de un filete transversal.')
tx, v = pie('Spie', False); ban('Cara vertical en el pie de los cordones: control con oblicuidad', 'Cara vertical, control con oblicuidad invertida en cada movimiento: pie', OB_, v); P('Tensiones y rango principal', tx, 'Norma: AISC 360-22, tabla A-3.1, categoría C, con $0.575\\cdot10^6$ ciclos', 'Rango con el empuje lateral invertido en cada movimiento.')
# --- unión con la pared
t(r"\section{Verificaciones: unión con la pared}" + "\n")
w = OD['EV']['w']; EV = (hypot(w[0], w[1]) / 4 + abs(w[5]) / (4 * c.LB4)) / 1e3; w2 = OD['ET']['w']; ET = (abs(w2[2]) / 4 + abs(w2[3]) / 220 + abs(w2[4]) / 560) / 1e3
ban('Bulones a la pared: corte', 'M16 a la pared: corte', Tc('EV')[0], EV, .945 * .75 * 360 * Ab / 1e3, fs=(Tc('EV')[1], .75)); P('Corte en el bulón más cargado', al(r"V=\frac{\sqrt{F_x^2+F_y^2}}{4}+\frac{M_z}{4\,r}=\frac{" + fm(hypot(w[0], w[1]) / 1e3, 2) + r"}{4}+\frac{" + fm(abs(w[5]) / 1e6, 3) + r"}{4\cdot0.1504}=" + box(EV, 'kN')), 'Estática; grupo de bulones, método elástico', r'$r$ es la distancia de cada bulón al centro del grupo, 150.4\,mm.')
P('Resistencia', al(r"\phi R_n=0.945\cdot0.75\,F_{nv}\,A_b=0.945\cdot0.75\cdot360\cdot" + fm(Ab, 1) + r"\cdot10^{-3}=" + box(.945 * .75 * 360 * Ab / 1e3, 'kN')), 'Norma: AISC 360-22, J3.7 y J5.2', 'El 0.945 descuenta los 9.6\\,mm de relleno entre el soporte y la pared: alma de 4.8 más suplemento de 4.8.')
fn = min(600., 780 - 600 / 270 * EV * 1e3 / Ab); ban('Bulones a la pared: tracción con corte', 'M16 a la pared: tracción', Tc('ET')[0], ET, .75 * fn * Ab / 1e3, fs=(Tc('ET')[1], .75)); P('Tracción y resistencia', al(r"T=\frac{F_z}{4}+\frac{M_x}{4\cdot55}+\frac{M_y}{4\cdot140}=\frac{" + fm(abs(w2[2]) / 1e3, 2) + r"}{4}+\frac{" + fm(abs(w2[3]) / 1e6, 3) + r"\cdot10^3}{220}+\frac{" + fm(abs(w2[4]) / 1e6, 3) + r"\cdot10^3}{560}=" + box(ET, 'kN'), r"F'_{nt}=1.3\cdot600-\frac{600}{0.75\cdot360}\,\frac{V}{A_b}=" + u(780 - 600 / 270 * EV * 1e3 / Ab, 'MPa', 0) + r"\le600\;\Rightarrow\;\phi R_n=" + u(.75 * fn * Ab / 1e3, 'kN')), 'Norma: AISC 360-22, J3.8, ec. J3-3a', 'Tiro del bulón más cargado. La tracción admisible baja con el corte simultáneo.')
rr = .45 * 490 * .875 * pi * 256 / 1e3; ban('Rosca M16 en la pared: barrido', 'M16: barrido de rosca en la pared', Tc('ET')[0], 91 + ET, rr, fs=(1, .75)); P('Pretensado más tracción', al(r"91+" + fm(ET, 2) + "=" + box(91 + ET, 'kN') + r"\,,\quad\phi R_n=0.75\cdot0.6\cdot490\cdot0.875\,\pi\cdot16\cdot16\cdot10^{-3}=" + box(rr, 'kN')), 'Norma: AISC 360-22, J4.2, ec. J4-4', 'Roscados en la pared de 19.05, F-36. Se cuentan 16\\,mm de rosca.')
br = .75 * min(2.4 * 16 * 12.7 * 360, 1.2 * 21 * 12.7 * 360) / 1e3; ban('Aplastamiento y desgarro de la cara vertical', 'M16 a la pared: aplastamiento', Tc('EV')[0], EV, br, fs=(Tc('EV')[1], .75)); P('Resistencia', al(r"\phi R_n=0.75\cdot1.2\,l_c\,t\,F_u=0.75\cdot1.2\cdot21\cdot12.7\cdot360\cdot10^{-3}=" + box(br, 'kN')), 'Norma: AISC 360-22, J3.11a, ec. J3-6c', 'El borde está a 30\\,mm del centro del agujero, así que la distancia libre es 21\\,mm. El aplastamiento da más.')
sl = .85 * .50 * 1.13 * .85 * 91 * (1 - ET / 1.13 / 91); ban('Bulones a la pared: deslizamiento', 'M16 a la pared, caras', Tc('EV')[0], EV, sl, fs=(Tc('EV')[1], .85)); P('Resistencia', al(r"\phi R_n=0.85\cdot0.50\cdot1.13\cdot0.85\cdot91\left(1-\frac{" + fm(ET, 2) + r"}{1.13\cdot91}\right)=" + box(sl, 'kN')), 'Norma: AISC 360-22, J3.9, ec. J3-4, y J3.10', 'Caras granalladas sin pintar, clase B. Se usa un factor de resistencia de 0.85 y otro de 0.85 por los dos rellenos entre caras.')
# --- alma del cajón
t(r"\section{Verificaciones: alma del cajón en los agujeros del soporte}" + "\n"); xb = g.X0 - g.S_B[0]; ub = c.U(max(g.XF - xb, 1.)); A_ = 2 * 220 * 4.8 + 1143 * (1 + ub); dN = c.dN / 1.5; dV = c.DV; sl_ = c.sh(xb, ub, 100.)
y0 = (2112 * 110 + 1143 * 223.175 - 1143 * ub * 3.175) / A_; I_ = 9.6 * 220**3 / 12 + 2112 * (110 - y0)**2 + 1143 * (223.175 - y0)**2 + 1143 * ub * (3.175 + y0)**2; mo = dV * (g.X0 - xb) / 1e3 + 4 * TN / 1e3
def sa(y): return (dN * 1e3 / A_ + mo * 1e6 * abs(y - y0) / I_ + sl_) * 220 / 184
ysa = max((-55 - g.YI, 55 - g.YI), key=sa); ban('Alma en los agujeros Ø18: fatiga', 'Alma en los agujeros Ø18, toda', CI, sa(ysa))
P('Rango de tensión', al(r"S=\left[\frac{\Delta N}{A}+\frac{(\Delta V\cdot0.140+4\,T_p)\,|y-y_g|}{I}+S_L\right]\frac{220}{220-36}", r"S=\left[\frac{" + fm(dN * 1e3, 0) + "}{" + fm(A_, 0) + r"}+\frac{" + fm(mo, 2) + r"\cdot10^6\cdot" + fm(abs(ysa - y0), 1) + "}{" + fm(I_ / 1e6, 2) + r"\cdot10^6}+" + fm(sl_, 1) + r"\right]\cdot1.196=" + box(sa(ysa), 'MPa', 1)), 'Norma: AISC 360-22, tabla A-3.1, categoría D', r'Sección del cajón a 140\,mm del eje de la rueda, con toda la fuerza en el alma. De la memoria del cajón salen $\Delta N=' + fm(dN, 2) + r'$ y $\Delta V=' + fm(dV, 2) + r'$\,kN y $S_L=' + fm(sl_, 1) + r'$\,MPa, la tensión por el empuje lateral. El par varía $2\,T_p$ entre arranque y frenado; se cuenta doble, $4\,T_p$, porque entra entero por un alma. El baricentro está a ' + fm(y0, 1) + r'\,mm del borde de abajo.')
M.pend = ['Bulones de las patas: fatiga']; M.T[IR] = M.resumen(); vieja = f'Las {len(M.C)} verificaciones cumplen.'; assert vieja in M.T[IR]
M.T[IR] = M.T[IR].replace(vieja, f'De las {len(M.C)} verificaciones, {len(M.C) - 1} cumplen y una queda pendiente: la fatiga de los bulones de las patas. Con la rigidez de la junta (Shigley) el uso es {fm(c.SGP / (c.SGA / 2), 2)} y cumple; con la regla de AISC al pie de la letra es {fm(c.SGL / 48, 2)} y no cumple. La regla que decide es el Supuesto S-CR71, y hasta definirla esta memoria no habilita a fabricar el soporte.')
i_ = M.T[IR].index('Bulones de las patas: fatiga'); j_ = M.T[IR].index(r'\cumple', i_); M.T[IR] = M.T[IR][:j_] + 'Pendiente' + M.T[IR][j_ + len(r'\cumple'):]
t(r"""\section{Exigencias de fabricación y montaje}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X@{}}\toprule N.º & Exigencia & Cómo se controla\\\midrule
1 & Luz de hasta 0.03\,mm entre el soporte y sus suplementos & Sonda al montar, con el carro sobre sus cuatro ruedas\\
2 & Diferencia de hasta $\pm0.10$\,mm entre las distancias de los dos rodamientos en el eje y en el cajón & Medir en el armado y tornear a medida el alojamiento del lado de la vía\\
3 & Los bulones del soporte a la pared se aprietan al final, con el carro apoyado en sus ruedas & Rodar el carro unos metros antes de apretar\\
4 & Suplementos de chapa bajo las patas, antes de apretar & Sonda bajo cada pata\\
5 & Bulones de las patas apretados a 91\,kN. La fatiga de esos bulones depende del apriete & Método de apriete controlado y marca en cada tuerca; repaso después de las primeras horas de marcha\\\bottomrule\end{tabularx}\end{center}
Origen: Decisión interna D-CR60. El pedido del KL2 informa la fuerza sobre el eje hueco: """ + fm(O['Fserv'], 1) + r"""\,kN en servicio y """ + fm(O['Fpat'], 1) + r"""\,kN con la rueda patinando, en cualquier dirección, y hasta """ + fm(c.FZ[1.], 1) + r"""\,kN a lo largo del eje, todo a la vez que un momento de """ + fm(O['Kserv'], 2) + r"""\,kN·m en servicio y """ + fm(O['Kpat'], 2) + r"""\,kN·m patinando.
\section{Supuestos vigentes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X@{}}\toprule ID & Supuesto & Cómo se cierra\\\midrule
S-CR70 & El eje hueco del KL2 admite el momento $M_K$ junto con las dos fuerzas & Confirmación escrita de Lentax con el pedido, para los valores de la sección anterior\\
S-CR71 & La fatiga de los bulones de las patas la decide la rigidez de la junta (Shigley) y no la regla de AISC para juntas sin pretensar & Con una Decisión interna. Con la regla de AISC el uso es """ + fm(c.SGL / 48, 2) + r""" y hay que cambiar el soporte\\\bottomrule\end{tabularx}\end{center}
\section{Referencias}
\begin{enumerate}\itemsep1pt
\item ANSI/AISC 360-22, \emph{Specification for Structural Steel Buildings}, capítulos F, H y J y apéndice 3.
\item ISO 5049-1, cargas y casos de carga.
\item Lentax, catálogo 723, línea KL: págs. 5, 7, 16, 17, 20 y 50.
\item Tamboli, \emph{Handbook of Structural Steel Connection Design and Details}, 3.ª ed., capítulo 2 (fuente secundaria).
\item NSK, informe técnico E728, sección 5.7.
\item Budynas y Nisbett, \emph{Shigley's Mechanical Engineering Design}, 11.ª ed. SI, 2021, capítulos 3 y 4.
\end{enumerate}
""")
M.cubre((c.SO,))
if __name__ == '__main__':
    M.emite('memoria-3', 'memoria-soporte-motorreductor-carro', dict(titulo='Soporte del motorreductor del carro', subtitulo='Carro del redler · testera motriz, Lentax KL2 tomado por sus cuatro patas', titulo_corto='Soporte del motorreductor del carro'),
            [('Rige', 'AISC 360-22 (LRFD)'), ('Cargas', 'Lentax 723, RISA V28 e ISO 5049-1')], 'memoria_3.py', 'S-CR70, momento sobre el eje hueco del KL2; S-CR71, regla de fatiga de los bulones de las patas', rev='2', fecha='30 de diciembre de 2026')
