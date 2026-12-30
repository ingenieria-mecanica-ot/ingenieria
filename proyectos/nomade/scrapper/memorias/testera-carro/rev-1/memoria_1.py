"""Memoria 1 de la testera del carro: rueda, eje, rodamientos, chavetas, alojamientos y pared. Formato C.
Cada resultado escrito se controla contra la fila de calculo.py. Uso: python3 memoria_1.py"""
import sys, io, contextlib
from math import pi, sqrt, hypot
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / '_formatoC'))
with contextlib.redirect_stdout(io.StringIO()): import calculo as c
import equilibrio as eq
from fc import fm, chequeo, al, portada, documento
import esq1 as esq, re
n, nt, t, OUT = c.n, c.nt, c.t, H / 'memoria-1'
X = r'\cdot '
def u(x, un, d=2): return fm(x, d) + r"\,\mathrm{" + un + "}"
def box(x, un, d=2): return r"\boxed{" + u(x, un, d) + "}"
def m(x): return '$' + x + '$'
USA = []; HM_ = c.Hm
def fila(clave, dem=None, cap=None):
    """Fila de calculo.R; si se pasan demanda y capacidad escritas en la memoria, tienen que coincidir."""
    r = [x for x in c.R if x[1].startswith(clave)]; assert len(r) == 1, (clave, len(r)); r = r[0]
    for a, b in ((dem, r[2]), (cap, r[3])): assert a is None or abs(a / b - 1) < 2e-3, (clave, a, b)
    USA.append((clave, r[5])); return r
UN = lambda s: s.replace('·', r'\cdot ')
def ban(tit, clave, comb, dem=None, cap=None, d=2, fs=None):
    r = fila(clave, dem, cap); TX.append(chequeo(tit, comb, m(u(r[2], UN(r[4]), d)), m(u(r[3], UN(r[4]), d)), r[5])); CHQ.append((tit, r[5])); FSG.append(fs[0] / (fs[1] * r[5]) if fs else None)
def cb(f): return f"RISA V28, {f['p'].replace(' · ', ', ').replace('Piston', 'pistones').capitalize()}, combinación {f['lc']}, rueda {f['m']}"
TX, CHQ, FSG = [esq.MACRO], [], []; P = lambda *a, **k: TX.append(re.sub(r'\{(% esq:)', r'{\n\1', FIG.paso(CHQ[-1][0] if CHQ else '', *a, **k)))
SN = lambda S, nr=1.2e6, C=1.1, FTH=31, cat='E': esq.sn(C, nr, S, max(6900 * (C / nr)**(1 / 3), FTH), FTH, cat)
CH_ = lambda pre, caso: {(pre, 'Presión'): lambda: esq.chaveta(caso, 'cubo'), (pre, 'Corte'): lambda: esq.chaveta(caso, 'corte'), (pre, 'Apoyo'): lambda: esq.chaveta(caso, 'eje')}
RO_ = lambda pre: {(pre, 'Carga radial'): lambda: esq.rodam('R', 1), (pre, 'Empuje'): lambda: esq.rodam('A', 1), (pre, 'Carga equivalente'): lambda: esq.rodam('P', 1), (pre, 'Capacidad'): lambda: esq.vida(Pq, 264, n.RPM)}
FIG = esq.Figuras({                                                  # (verificación, paso): esquema
    ('', 'Par de placa'): esq.placa, ('', 'Par con la rueda'): esq.patina, ('', 'A lo largo'): esq.axial, ('', 'En vertical'): esq.vertical, ('', 'Momento respecto'): esq.momento, ('', 'Reacción mayor'): lambda: esq.reac2('R'), ('', 'Reacción de servicio'): lambda: esq.reac2('R'), ('', 'Momento en el eje'): lambda: esq.reac2('M'),
    ('Rueda: presión', 'Carga equivalente'): lambda: esq.rueda_riel('P'), ('Rueda: presión', 'Carga admisible'): lambda: esq.rueda_riel('K'), ('Cubo', 'Presión'): lambda: esq.cubo('p'), ('Cubo', 'Tensión'): lambda: esq.cubo('s'),
    ('Extracción', 'Fuerza'): lambda: esq.extractor('F'), ('Extracción', 'Resistencia de los'): lambda: esq.extractor('b'), ('Extracción', 'Resistencia de la rosca'): lambda: esq.extractor('r'), ('Rueda: flexión', 'Tensión'): esq.pestana,
    ('Extracción', 'Factor de forma'): esq.escalon,
    ('Eje: resistencia con la rueda', 'Flexión'): lambda: esq.corte_eje(esq.ZC, 50, '$M_{pt}$', '$T_r$', sb, tau), ('Eje: resistencia con la rueda', 'Tensión'): lambda: esq.mohr(sb, tau), ('Eje: resistencia con el par', 'Par'): esq.patina, ('Eje: resistencia con el par', 'Flexión'): lambda: esq.corte_eje(esq.ZC, 50, '$M_m$', '$T_h$', sb_, ta_),
    ('Eje: torsión más corte', 'Corte'): lambda: esq.corte_v(tau, tv), ('Eje: fatiga de torsión', 'Suma'): lambda: esq.corte_v(tp, tvf, f'{ec.DD[sT]:.0f}', '$V$', '$T_p$'), **CH_('Chaveta de la rueda', 'rueda'), ('Cubo de la rueda en el chavetero', 'Presión'): lambda: esq.chaveta('rueda', 'cubo'), **CH_('Chaveta del reductor', 'reductor'), **RO_('Rodamiento del lado'), **RO_('Rodamiento de la punta'),
    ('Anillo', 'Presión'): esq.seeger, ('Rodamientos: carga', 'Carga'): lambda: esq.rodam('0', 1), ('Arandela', 'Fuerza'): lambda: esq.arandela('F'), ('Arandela', 'Resistencia'): lambda: esq.arandela('t'), ('Tornillo de la punta del eje: tracción', 'Resistencia'): lambda: esq.arandela('b'), ('Tornillo de la punta del eje: barrido', 'Resistencia'): lambda: esq.arandela('r'),
    ('Pared: flexión del puente', 'Momento'): lambda: esq.pared('puente'), ('Pared: aplastamiento', 'Resistencia'): esq.apoyo_espiga, ('Pared: desgarro', 'Resistencia'): lambda: esq.pared('desg'), ('Pared: flexión hacia', 'Momento'): lambda: esq.pared_planta('M', s1, s2),
    ('Pared: fatiga', 'Rango de tensión'): esq.pie_cordon, ('Pared: fatiga', 'Rango admisible'): lambda: SN(r[2]), ('Pared: fatiga', 'Rueda motriz'): lambda: esq.pared_planta('m', s1, s2, '$A$'), ('Pared: control', 'Rango de tensión'): esq.soporte_pared, ('Pared: control', 'Rango admisible'): lambda: SN(c.S_PM[2], .575e6),
    ('Bulones M12 del alojamiento', 'Tracción'): esq.vuelco, ('Bulones M8 de la cabecera: desl', 'Fuerza'): lambda: esq.cabecera_m8('V'), ('Bulones M8 de la cabecera: desl', 'Resistencia'): lambda: esq.cabecera_m8('fr'), ('Bulones M8 de la cabecera: barrido', 'Resistencia'): lambda: esq.cabecera_m8('r'),
    ('Bulones M12: apriete', 'Precarga'): lambda: esq.precarga('F'), ('Bulones M12: apriete', 'Fuerza'): lambda: esq.precarga('suma'), ('Bulones M12: barrido', 'Resistencia'): lambda: esq.precarga('rosca'), ('Aro', 'Apriete'): lambda: esq.precarga('aro'), ('Bulones M12: junta', 'Fuerza'): lambda: esq.circulo8('T'), ('Bulones M12: fatiga', 'Rango'): lambda: esq.precarga('At'), ('Bulones M12: control', 'Rango'): lambda: SN(c.P12II * 1e3 / c.AT12, .575e6, .39, 48, 'G'),
    ('Alojamiento: resalte', 'Flexión'): lambda: esq.flexion('resalte'), ('Alojamiento: brida', 'Flexión'): lambda: esq.flexion('brida'), ('Tapas', 'Flexión'): lambda: esq.flexion('tapa')})

# --- demanda
L, SO, MRR = n.L, nt.RS + nt.RA, nt.MR
MOV = nt.MB                                                       # kN·m, cota
gN, gR, gH = n.gN, n.gR, n.gH; e2 = n.e2[2]; FT = n.FT_; (zm, rm, km), (zp, rp, kp_) = (max(c.AX2, key=lambda v: v[1][i]) for i in (1, 2)); z0 = max(n.F, key=lambda z: (z['R'] + 3 * z['H']) / z['nu'])
fcub, frod, fcam, fpun = (FT[k][2] for k in ('cubo', 'rodamiento', 'cambio', 'punta'))
CASOS = {}
for f, uso in ((gN, 'rueda'), (gR, 'pared'), (gH, 'empuje lateral'), (e2, 'par con la rueda patinando'), (fcub, 'eje'), (z0, 'carga estática'), (zm, 'vida, rodamiento del motor'), (zp, 'vida, rodamiento de la punta'), (fpun, 'punta del eje')):
    CASOS.setdefault((f['p'], f['lc'], f['m']), (f, []))[1].append(uso)
assert all((z['p'], z['lc'], z['m']) == (fcub['p'], fcub['lc'], fcub['m']) for z in (frod,))
def reac(f, nu, T):
    N, Hh, Lx = f['N'] / nu, f['H'] / nu, max(f['Lo'] / nu, 2 * T / 200)
    k = f['nu'] / nu; V = N / 2 + Hh * 100 / L + k * (SO + MRR * 1e3 / L) if f['mot'] else N / 2 + Hh * 100 / L
    return N, Hh, Lx, V, hypot(V, Lx / 2), hypot(N, Lx)

TX.append(r"""\section{Objeto, alcance y revisiones}
Se verifica el conjunto de rueda de la testera del carro del redler: rueda Ø200, eje, rodamientos, chavetas, alojamientos y paredes del cajón que los reciben. Son cuatro conjuntos por carro. Dos llevan motorreductor (ruedas M508 y M511) y dos son conducidos.

Fuera del alcance: el cajón, la garra antivuelco y el soporte del motorreductor, que tienen memoria propia; el riel y su viga.
\begin{center}\small\begin{tabular}{llp{0.6\linewidth}}\toprule Revisión & Fecha & Alcance\\\midrule 0 & 29 de diciembre de 2026 & Primera emisión\\ 1 & 30 de diciembre de 2026 & Los dos rodamientos sujetos a lo largo; arandela de la punta; 8 M12 por alojamiento; equilibrio del eje\\ 2 & 30 de diciembre de 2026 & Círculo de Mohr en el eje; fuerzas del motorreductor de la memoria del soporte, Rev. 2\\\bottomrule\end{tabular}\end{center}

\section{Normas, criterios e interpretaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Documento & Uso en esta memoria\\\midrule
CMAA 70-2015 & Rueda (4.13.3), rodamientos (4.8.2) y eje (4.11.4). Tensiones admisibles: se compara la carga sin el factor $\nu$\\
AISC 360-22 (LRFD) & Pared, alojamiento, tapas y bulones, con la carga multiplicada por $\nu$; fatiga por el apéndice 3, sin $\nu$\\
ISO 5049-1 & Factor $\nu$ de cada caso de carga, ya incluido en los esfuerzos de RISA: 1.50 caso I, 1.33 caso II, 1.20 caso III\\
Peterson, 3.ª ed. & Factores de forma del eje, como pide la CMAA 70\\
Shigley, 11.ª ed. SI & Calado, chavetas y control del eje\\
NSK, ficha 22216EAE4 e informe técnico E728 & Capacidades, factores y rigidez del rodamiento\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep1pt
\item \textbf{Clase F de la CMAA} (Decisión interna D-CR38). Es la más exigente: fija la vida de 40\,000\,h.
\item \textbf{Qué decide en el eje} (Decisión interna D-CR50): la CMAA 70. El resultado con Shigley se informa al final como control.
\item \textbf{Par de cálculo} (Decisión interna D-CR50): fatiga y vida con el par de placa del motor; resistencia con el par que hace patinar la rueda, que es el mayor que el riel puede devolver.
\item \textbf{Fatiga con el empuje lateral.} El empuje dobla la punta del eje, porque una parte pasa por el motorreductor al soporte. En la punta decide el empuje del caso I de la ISO 5049-1, el de servicio normal. Además se controla como si la mayor oblicuidad del carro actuara en todas las vueltas: ese control no lo pide la norma de cargas, se informa aparte y se compara con 1.00 (Decisión interna D-CR53).
\item \textbf{Factores.} Cada uno se aplica una sola vez. Lo nuevo se dimensiona hasta un DCR de 0.80.
\end{itemize}

\section{Datos de entrada}
\begin{center}@@corte_conjunto@@\\{\small\itshape Corte por el eje de la rueda, conjunto con motorreductor. Geometría del CAD.}\end{center}
\subsection{Piezas y materiales}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l p{3.9cm} X p{2.9cm}@{}}\toprule Pieza & Medida (mm) & Material & Origen\\\midrule
Rueda & Ø200, garganta 65, cubo Ø130 & Acero de 262 BHN, $S_y\ge430$\,MPa & CAD\\
Eje & Ø85 en la rueda, Ø80 en rodamientos, Ø50 en la punta & SAE 4140 bonificado, $S_u\ge850$ y $S_y\ge600$\,MPa & Exigencia de la sección de fabricación, S-CR27\\
Rodamientos & $80\times140\times33$ & NSK 22216EAE4, juego C3 & Decisión interna D-CR50\\
Chavetas & $22\times14\times60$ y $14\times9\times107$ & SAE 1045, $S_y\ge430$\,MPa & Decisión interna D-CR50\\
Alojamiento & espiga Ø160, aro Ø222 & F-36, $F_y=325$, $F_u=490$\,MPa & IRAM-IAS U 500-503:2012, tabla 1\\
Pared del cajón & 19.05 de espesor & F-36, $F_y=345$, $F_u=490$\,MPa & IRAM-IAS U 500-503:2012, tabla 1\\
Tapas de los rodamientos & 12 de espesor & F-36, $F_y=345$\,MPa & IRAM-IAS U 500-503:2012, tabla 1\\
Bulones & M8, M10 y M12 & Clase 8.8, $F_{nt}=0.75\cdot800=600$\,MPa & AISC 360-22, tabla J3.2\\\bottomrule\end{tabularx}\end{center}
\begin{center}@@plano_eje@@\\{\small\itshape Eje con motorreductor. El eje conducido es igual hasta el segundo asiento de Ø80.}\end{center}
\subsection{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Símbolo & Qué es & Valor & Origen\\\midrule
$N$ & Fuerza vertical en la rueda & tabla de la sección 5 & RISA V28\\
$H$ & Empuje lateral en la rueda & tabla de la sección 5 & RISA V28\\
$F_x$ & Fuerza a lo largo del riel: la mayor entre RISA y $2T/D$ & kN & RISA V28 y par\\
$\nu$ & Factor del caso de carga & 1.50, 1.33, 1.20 o 1.00 & ISO 5049-1\\
$D$ & Diámetro de rodadura & 200\,mm & CAD\\
$L$ & Distancia entre centros de rodamientos & """ + fm(L, 1) + r"""\,mm & CAD\\
$S$ & Fuerza del motorreductor sobre el eje, con su peso & """ + fm(SO, 1) + r"""\,kN & Cota, sección 5.2\\
$M_r$ & Momento del motorreductor sobre el eje, en el rodamiento del motor & """ + fm(MRR, 2) + r"""\,kN·m & Cota, sección 5.2\\
$M_m$ & Ese momento en la cara del eje hueco & """ + fm(MOV, 2) + r"""\,kN·m & Cota, sección 5.2\\
$T_p$, $T_r$ & Par de placa y par con la rueda patinando & sección 5.3 & Lentax 723 y RISA\\
$n$ & Giro de la rueda a 20\,m/min & """ + fm(n.RPM, 2) + r"""\,rpm & Decisión interna D-43\\
$K_t$, $K_{ts}$ & Factores de forma a flexión y a torsión & sección 7 & Peterson\\
DCR & Demanda dividida por capacidad & -- & --\\\bottomrule\end{tabularx}\end{center}
""")
IR = len(TX); TX.append('')                                       # acá va el resumen
# --- sección demanda
tabla = ''.join(f"{f['p'].replace(' · Piston', '').capitalize()} & {lc} & {mm} & {fm(f['nu'], 2)} & {fm(f['N'], 2)} & {fm(f['H'], 2)} & {fm(f['Lo'], 2)} & {', '.join(us)}\\\\\n" for (p, lc, mm), (f, us) in CASOS.items())
TX.append(r"""\section{Demanda: de dónde sale cada fuerza}
\subsection{Fuerzas en la rueda}
Las fuerzas son las del modelo estructural del puente completo, RISA V28 con pistones, en las siete posiciones del carro. Se toman del vínculo que representa cada rueda (M508 a M511), sin superponer posiciones. Los valores incluyen $\nu$ y cada verificación usa una sola combinación. 

El empuje lateral $H$ se arma con dos partes. La primera es la fuerza de RISA a través del riel: la de la propia rueda o la suma de las dos ruedas del mismo eje, la que sea mayor. Se cuenta así porque puede tocar el riel una sola pestaña, y el rozamiento de la otra rueda no se descuenta.

La segunda sale del giro del carro. La fuerza a lo largo del riel sin motores, $F_{x,2}$, actúa a 1.5\,m del riel que frena o empuja y tiende a girar el carro. Las ruedas lo frenan con un par separado 2.5\,m:
\[H_g=\left(\left|F_{x,2}-F_{ob}\right|+0.03\,N_2\right)\frac{1.5}{2.5}\]
$F_{x,2}$ y $N_2$ son la suma de las dos ruedas del riel sin motores. $F_{ob}$ es lo que la oblicuidad pone en $F_{x,2}$: se descuenta porque RISA ya la aplica también como empuje lateral. El término 0.03 es la resistencia a la rodadura de ISO 5049-1 y vale solo con el carro en marcha. $H_g$ se suma en todas las combinaciones, también con el carro quieto y el redler excavando. La columna $H$ ya lo incluye.

Las combinaciones 69 a 93 son las de vuelco: llevan $\nu$ en las cargas que vuelcan y 1.00 en los pesos. En la tabla figuran con $\nu=1.00$. Se incluyen aunque no son de resistencia, porque dan la rueda más cargada y con ella el mayor par antes de patinar.
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l c c c c c c X@{}}\toprule Posición & Comb. & Rueda & $\nu$ & $N$ (kN) & $H$ (kN) & $F_x$ RISA (kN) & Gobierna\\\midrule
""" + tabla + r"""\bottomrule\end{tabularx}\end{center}
\subsection{Fuerzas del motorreductor sobre el eje}
El KL2 se toma del eje, por su eje hueco, y del soporte abulonado al cajón. Al quedar tomado en dos lugares, el soporte y el eje se empujan entre sí cuando la rueda se carga, y esa fuerza no sale de la estática. El KL2 además va apretado al eje por la arandela de la punta, y una parte del empuje lateral pasa por él al soporte. Todo se calcula en la memoria del soporte, con las rigideces de las piezas. En esta memoria se usan cotas superiores de esos resultados, sin """ + r"""$\nu$:
\begin{center}\small\begin{tabular}{@{}lcc@{}}\toprule Qué recibe el eje & Calculado & Cota usada\\\midrule
Fuerza $S$, rueda patinando, caso I (kN) & """ + fm(c.O['Fpat'], 2) + ' & ' + fm(SO, 2) + r"""\\ Momento en la cara del eje hueco, rueda patinando (kN·m) & """ + fm(c.O['Mbocapat'], 3) + ' & ' + fm(c.nt.MP, 2) + r"""\\ Momento $M_r$ en el rodamiento del motor, casos I y II, par de placa (kN·m) & """ + fm(c.O['Mrodserv'], 3) + ' & ' + fm(MRR, 2) + r"""\\ Momento $M_m$ en la cara del eje hueco, casos I y II, par de placa (kN·m) & """ + fm(c.O['Mbocaserv'], 3) + ' & ' + fm(MOV, 2) + r"""\\ Momento en la cara del eje hueco, empuje del caso I (kN·m) & """ + fm(c.O['Mbocaser1'], 3) + r""" & el calculado\\\bottomrule\end{tabular}\end{center}
""")
TX.append(r"\subsection{Pares}" + "\n")
P('Par de placa', al(r"T_p=9550\,\frac{P}{n_m}\,i", r"T_p=9550\cdot\frac{1.5}{1410}\cdot42.72=" + box(n.T_PLACA, r'N\cdot m', 0)), 'Shigley 11.ª, ec. 3-44; motor de 1.5 kW a 1410 rpm y reducción 42.72, Lentax 723, pág. 20', 'Par que entrega el motor a su potencia nominal, ya reducido, sin descontar pérdidas; el catálogo da 414. Se usa a fatiga y para la vida.')
g_ = n.gT
P('Par con la rueda patinando', al(r"T_r=\mu\,N\,\frac{D}{2}", r"T_r=0.25\cdot" + fm(g_['N'], 2) + X + "100=" + box(n.T_PAT, r'N\cdot m', 0)), 'ISO 5049-1, 3.3.4 ($\\mu=0.25$); ' + cb(g_), 'Ningún par mayor puede pasar por la rueda, porque patina. Se usa a resistencia.')
_, elc, _, eN, eH, es, eam, eap, ered, evp, evm = eq.out[0][:11]
TX.append(r"\subsection{Equilibrio del eje con su rueda}" + "\n" + r"""El eje motriz y su rueda se aíslan como un solo cuerpo. Se dibujan todas las fuerzas que recibe, en valores de servicio, y se controla que cierren. En rojo, lo que empuja: el riel ($N$, $H$) y el motorreductor. En azul, lo que sostiene: los dos rodamientos y, a lo largo del eje, el soporte del motor.
\begin{center}""" + esq.equilibrio(L) + r"""\\{\small\itshape Con las dos flechas de cada rodamiento se lee lo que el rodamiento le hace al eje.}\end{center}
""")
P('A lo largo del eje', al(r"H=F_z+A_1+A_2\,:\quad " + fm(eH, 2) + r"\approx" + fm(es, 2) + "+" + fm(eap, 2) + "+" + fm(eam, 2) + r"\,\mathrm{kN}"), 'Estática; RISA V28, combinación ' + str(elc), 'Es la primera fila de la tabla, la que se dibuja. El reparto entre los tres sale de sus rigideces, en la memoria del soporte.')
P('En vertical', al(r"N=V_1+V_2+S\,:\quad " + fm(eN, 2) + r"\approx" + fm(evp, 2) + "+" + fm(evm, 2) + "+" + fm(-ered, 2) + r"\,\mathrm{kN}"), 'Estática', '$S$ es lo que el motorreductor carga hacia abajo sobre el eje.')
MSe = eH * .1 + (evp - evm) * L / 2e3
P('Momento respecto del centro de la rueda', al(r"H\cdot0.100+(V_1-V_2)\,\frac L2=M_S\,:\quad " + fm(eH * .1, 3) + ('+' if evp > evm else '-') + fm(abs(evp - evm) * L / 2e3, 3) + "=" + fm(MSe, 3) + r"\,\mathrm{kN\cdot m}"), 'Estática', '$M_S$ es el momento del motorreductor, con $S$ llevada al centro de la rueda. Su valor propio, por la memoria del soporte, es el mismo: la diferencia es menor que 0.03.')
TX.append(r"\begin{center}\small\setlength\tabcolsep{4pt}\begin{tabular}{@{}lccccccccc@{}}\toprule Caso y armado & Comb. & $N$ & $H$ & $F_z$ & $A_2$ motor & $A_1$ punta & $S$ & $V_1$ & $V_2$\\\midrule" + "\n" + ''.join(f"{o[0]}, {o[2]} & {o[1]} & " + ' & '.join(fm(x, 2) for x in (o[3], o[4], o[5], o[6], o[7], -o[8], o[9], o[10])) + r"\\" + "\n" for o in eq.out) + r"\bottomrule\end{tabular}\end{center}" + "\nFuerzas en kN, sin $\\nu$. Con el empuje al revés, $H$ y lo que lo sostiene van con signo negativo; esas filas están cuando dan más que el armado dibujado. En los casos I y II, el mayor empuje sobre el soporte es de " + fm(c.FZ[1.], 2) + "\\,kN; en las combinaciones de vuelco llega a " + fm(max(c.SVZ.values()), 2) + "\\,kN y se usa en la resistencia del eje. El empuje nunca llega entero al soporte: se reparte entre los dos rodamientos y el soporte.\n")
TX.append(r"\subsection{Reacciones y momentos en el eje}" + "\n" + r"""El eje se separa de la rueda y del motorreductor. En rojo, lo que recibe de ellos; en azul, lo que sostiene. Debajo, lo que pasa por cada sección al cortar el eje ahí. Fuerzas en kN y momentos en kN·m, en servicio, para la primera fila de la tabla anterior.
\begin{center}""" + esq.dcl_eje(eN, eH, es, eam, eap, -ered, evp, evm, MSe, n.T_PLACA / 1e3) + r"""\\{\small\itshape $C$ es el momento del motorreductor llevado a la cara del eje hueco: $C=S\cdot0.1564-M_S$, con signo.}\end{center}
La sección más exigida es la del centro de la rueda. La cuenta que sigue toma ahí una cota mayor, porque suma todos los términos con el mismo sentido.
""")
N, Hh, Lx, V, R, Nr = reac(gR, 1., gR['T'])
assert abs(R - gR['R']) < .01
P('Reacción mayor en el rodamiento del lado del motor, para la pared', al(r"R=\sqrt{\left[\frac N2+\frac{H\,D/2}{L}+\nu\,S+\nu\,\frac{M_r}{L}\right]^2+\left(\frac{F_x}{2}\right)^2}",
  r"R=\sqrt{\left[" + fm(N / 2, 2) + "+" + fm(Hh * 100 / L, 2) + "+" + fm(gR['nu'] * SO, 2) + "+" + fm(gR['nu'] * MRR * 1e3 / L, 2) + r"\right]^2+" + fm(Lx / 2, 2) + "^2}=" + box(R, 'kN')), 'Estática, con $\\nu$; ' + cb(gR), 'Momentos respecto del otro rodamiento. $S$ y $M_r$ están sin $\\nu$, así que se multiplican por él. $F_x=2T/D=\\mu N=' + fm(Lx, 2) + '$\\,kN, con el par que hace patinar a esta rueda.')
nu = fcub['nu']; N, Hh, Lx, V, R, Nr = reac(fcub, nu, n.T_PLACA); MC = (Nr * L / 4 + Hh * 200 / 4 + MOV * 1e3 / 2) / 1e3
assert abs(R - fcub['r'][0]) < .01 and abs(MC * 1e3 - fcub['r'][1]) < 1
P('Reacción de servicio en el rodamiento del lado del motor', al(r"R_s=\sqrt{\left[" + fm(N / 2, 2) + "+" + fm(Hh * 100 / L, 2) + "+" + fm(SO, 2) + "+" + fm(MRR * 1e3 / L, 2) + r"\right]^2+" + fm(Lx / 2, 2) + "^2}=" + box(R, 'kN')),
  'Misma expresión, sin $\\nu$; ' + cb(fcub), r'Con $N/\nu=' + fm(N, 2) + r'$, $H/\nu=' + fm(Hh, 2) + r'$ y $F_x/\nu=' + fm(Lx, 2) + r'$\,kN.'); RS_ = R
P('Momento en el eje bajo la rueda', al(r"M_c=\frac{\sqrt{N^2+F_x^2}\;L}{4}+\frac{H\,D}{4}+\frac{M_m}{2}", r"M_c=\left(\frac{" + fm(Nr, 2) + X + fm(L, 1) + r"}{4}+\frac{" + fm(Hh, 2) + r"\cdot200}{4}+\frac{" + fm(MOV * 1e3, 0) + r"}{2}\right)10^{-3}=" + box(MC, r'kN\cdot m', 3)),
  'Viga simplemente apoyada; ' + cb(fcub), 'Cada término es el momento en el centro de la rueda. Se suman con el mismo sentido, que es lo más desfavorable.')

g12 = c.G12; H12 = g12['H']; mv, me = g12['R'] * c.E_ROD / 1e3, H12 * c.ra * c.s1 / 1e3; Tb = (mv + me) / .372
YB = [93 * sen for sen in (0.92388, 0.38268)]; TI = [(mv + me) * y / (4 * .093 * 93) for y in YB]; assert abs(4 * sum(a * y for a, y in zip(TI, YB)) / 1e3 - (mv + me)) < 1e-4 and TI[0] <= Tb
TX.append(r"""\subsection{Cuerpos libres de las demás piezas}
Cada pieza se saca del conjunto y se dibuja sola, con todo lo que recibe. En rojo, lo que le llega de la pieza anterior; en azul, lo que le devuelve la siguiente. Lo que sale en azul de una pieza entra en rojo en la otra, con el mismo valor y sentido contrario. Fuerzas en kN y momentos en kN·m.

\textbf{Rueda}, en servicio, con el par de placa. El riel empuja y el eje sostiene.
\begin{center}""" + esq.dcl_rueda(eN, eH, n.T_PLACA / 100, n.T_PLACA / 1e3) + r"""\end{center}
""")
P('Equilibrio de la rueda', al(r"\textstyle\sum M_{largo}=H\,\frac D2-" + fm(eH * .1, 3) + r"=0\,,\qquad\sum M_{giro}=F_x\,\frac D2-T=" + fm(n.T_PLACA / 100, 2) + r"\cdot0.100-" + fm(n.T_PLACA / 1e3, 3) + "=0"), 'Estática', 'En vertical y a lo largo, cada fuerza del riel tiene enfrente la del eje.')
TX.append(r"""\textbf{Alojamiento con su rodamiento y su tapa}, con $\nu$, """ + cb(g12) + r""". La pared lo sostiene por la espiga y por los 8 M12.
\begin{center}""" + esq.dcl_aloj(g12['R'], mv, me, Tb, H12) + r"""\end{center}
""")
P('Reparto entre los ocho bulones', al(r"T_i=\frac{(M_v+M_e)\,y_i}{4\,r^2}\,:\quad" + fm(TI[0], 2) + r"\ \text{y}\ " + fm(TI[1], 2) + r"\,\mathrm{kN}", r"\textstyle\sum T_i\,y_i=4\,(" + fm(TI[0], 2) + r"\cdot0.0859+" + fm(TI[1], 2) + r"\cdot0.0356)=" + fm(mv + me, 3) + r"\,\mathrm{kN\cdot m}"), 'Estática; grupo de bulones con giro alrededor de su centro', r'$M_v=' + fm(mv, 3) + '$ sale de que el rodamiento no cae en el medio de la pared; $M_e=' + fm(me, 3) + r'$, del empuje lateral. $y_i$ es la altura de cada bulón. En la verificación se usa la cota $T_u=(M_v+M_e)/(4r)=' + fm(Tb, 2) + r'$\,kN.')
TX.append(r"""\textbf{Pared del cajón}, con $\nu$. De frente, """ + cb(gR) + r"""; en planta, """ + cb(gH) + r""".
\begin{center}""" + esq.dcl_pared(gR['R'], c.Hm, c.ra, c.rb, c.s1, c.s2) + r"""\end{center}
\textbf{Tapa del rodamiento}, con $\nu$. Los ocho bulones se cuentan como el más cargado y el aro del rodamiento devuelve lo mismo.
\begin{center}""" + esq.dcl_tapa(c.F12, H12) + r"""\end{center}
""")

# --- rueda
TX.append(r"\section{Rueda}" + "\n" + r"La presión de contacto entre la rueda y la barra (Hertz) y la verificación completa de la CMAA 4.13.3 con todas las posiciones del carro están en la memoria «Rueda del carro sobre la barra de rodadura». Acá se repite solo la fila que gobierna, para dimensionar la rueda." + "\n\n" + r"\begin{center}@@plano_rueda@@\\{\small\itshape Rueda. Cotas en milímetros, del CAD.}\end{center}" + "\n")
ban('Rueda: presión sobre el riel y vida', 'Rueda Ø200', cb(gN))
P('Carga equivalente', al(r"P_e=\frac N\nu\,K_{wl}\,,\qquad K_{wl}=K_{wt}\,C_s\,S_m", r"C_s=1+\frac{n-31.5}{328.5}=1+\frac{" + fm(n.RPM, 2) + r"-31.5}{328.5}=" + fm(n.CS, 4), r"K_{wl}=1.00\cdot" + fm(n.CS, 4) + r"\cdot1.45=" + fm(n.KW, 3) + r"\ge0.95", r"P_e=\frac{" + fm(gN['N'], 2) + "}{" + fm(gN['nu'], 2) + r"}\cdot" + fm(n.KW, 3) + "=" + box(n.PN * n.KW, 'kN')),
  'CMAA 70-2015, 4.13.3.2 a 4.13.3.5 y tabla 4.13.3-3, clase F', r'$S_m=1.45$ y $K_{wl,\min}=0.95$ son los de la clase F. Se toma $K_{wt}=1$, su valor máximo: supone que la rueda trabaja siempre con la carga mayor.')
P('Carga admisible', al(r"P=D\,W\,K\,,\qquad K=1300\left(\frac{BHN}{260}\right)^{0.33}", r"K=1300\left(\frac{262}{260}\right)^{0.33}=" + fm(n.K, 1) + r"\,\mathrm{lb/in^2}", r"P=\frac{200}{25.4}\cdot\frac{57.15-6}{25.4}\cdot" + fm(n.K, 1) + r"\,\mathrm{lb}=" + box(n.P_AD, 'kN')),
  'CMAA 70-2015, 4.13.3', 'La fórmula está en pulgadas y libras. $W$ es el ancho de apoyo: la barra de 57.15 menos sus dos chaflanes de 3.')
ban('Cubo de la rueda: calado con la interferencia máxima', 'Cubo de la rueda: calado', 'Montaje, ajuste H7/p6', fs=(1.5, 1))
P('Presión de calado', al(r"p=\frac{E\,\delta}{2\,d}\left(1-\frac{d^2}{d_o^2}\right)", r"p=\frac{200\,000\cdot0.059}{2\cdot85}\left(1-\frac{85^2}{130^2}\right)=" + box(c.P_CAL, 'MPa', 1)), 'Shigley 11.ª, ec. 7-40, eje macizo; $\\delta$ de H7/p6 en Ø85', 'Presión entre el eje de Ø85 y el cubo de Ø130 con el eje más grande y el agujero más chico.')
P('Tensión en el borde del agujero', al(r"\sigma_t=p\,\frac{d_o^2+d^2}{d_o^2-d^2}=" + fm(c.P_CAL, 1) + r"\cdot\frac{130^2+85^2}{130^2-85^2}=" + u(c.S_T, 'MPa', 1), r"\sigma'=\sqrt{\sigma_t^2+p^2+\sigma_t\,p}=" + box(c.S_CUB, 'MPa', 1) + r"\le\frac{F_y}{1.5}=\frac{345}{1.5}=230\,\mathrm{MPa}"), 'Shigley 11.ª, ec. 7-45 y 7-47, von Mises', 'La radial es $-p$. Se cuenta con 345\\,MPa de fluencia, valor bajo para un acero de 262 BHN.')
ban('Extracción de la rueda: tracción de los 4 M10', 'Extractor de la rueda', 'Desarme', fs=(1, .75))
P('Fuerza para sacar la rueda', al(r"F_e=f\,p\,\pi\,d\,l", r"F_e=0.15\cdot" + fm(c.P_CAL, 1) + X + r"\pi\cdot85\cdot70\cdot10^{-3}=" + box(c.F_EX, 'kN', 1)), 'Shigley 11.ª, ec. 7-48; $f=0.15$, Exigencia de la sección de fabricación, S-CR64', 'Rozamiento en todo el largo del cubo con la interferencia máxima.')
P('Resistencia de los cuatro bulones', al(r"\phi R_n=4\cdot0.75\,F_{nt}\,A_b=4\cdot0.75\cdot600\cdot" + fm(pi * 25, 1) + r"\cdot10^{-3}=" + box(fila('Extractor de la rueda', c.F_EX)[3], 'kN', 1)), 'AISC 360-22, J3.7, ec. J3-1', 'Tracción de los cuatro tornillos M10 clase 8.8 que empujan el cubo.'); USA.pop()
ban('Rueda: flexión de la pestaña por el empuje lateral', 'Pestaña de la rueda', cb(gH))
hs_ = gH['H'] / gH['nu'] * 1e3
P('Tensión en la raíz de la pestaña', al(r"\sigma=\frac{6\,(H/\nu)\,h}{2h\,t^2}=\frac{6\cdot" + fm(hs_, 0) + r"\cdot14}{28\cdot20^2}=" + box(hs_ * 84 / 11200, 'MPa', 1) + r"\le\frac{S_u}{5}=170\,\mathrm{MPa}"), 'Voladizo; admisible de la CMAA 70-2015, 4.11.4.1', 'Pestaña de altura $h=14$ y espesor $t=20$. Se cuenta un ancho de dos veces la altura.')
ban('Extracción de la rueda: barrido de la rosca en el cubo', 'Extractor: barrido', 'Desarme', fs=(1, .75))
P('Resistencia de la rosca', al(r"\phi R_n=4\cdot0.75\cdot0.6\,F_u\,(0.875\,\pi\,d\,l_e)", r"\phi R_n=4\cdot0.75\cdot0.6\cdot490\cdot0.875\,\pi\cdot10\cdot20\cdot10^{-3}=" + box(4 * .75 * .6 * 490 * .875 * pi * 200 / 1e3, 'kN', 1)), 'AISC 360-22, J4.2, ec. J4-4', 'Corte del cubo en el diámetro de la rosca, con 20\\,mm roscados. Se cuenta con $F_u=490$\\,MPa.')

# --- eje
kp = nt.KP; W = lambda d: pi * d**3 / 32
K_ = lambda s: fm(kp[s][0], 2) + ' & ' + fm(kp[s][1], 2)
TX.append(r"""\section{Eje}
La CMAA pide dos controles: resistencia en toda sección y fatiga donde la forma cambia. Se revisan seis secciones. El escalón entre el asiento de Ø80 y el Ø60 de la salida no gobierna: tiene menos momento que el hombro del rodamiento y más diámetro que la punta.
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l c c c X@{}}\toprule Sección & $d$ (mm) & $K_t$ & $K_{ts}$ & Origen de los factores\\\midrule
Bajo la rueda & 85 & """ + K_('cubo') + r""" & Aro calado con reacción, acero de 310 BHN: Peterson, tabla 5.1, caso 2b\\
Escalón Ø85 a Ø80 & 80 & """ + K_('escalon') + r""" & Peterson, gráficos 3.10 y 3.12, radio 1.5\\
Collar, Ø100 a Ø90 & 90 & """ + K_('hombro') + r""" & Peterson, gráficos 3.10 y 3.12, radio 1.5\\
Hombro del rodamiento & 80 & """ + K_('rodamiento') + r""" & Aro calado, igual que bajo la rueda\\
Escalón Ø60 a Ø50 & 50 & """ + K_('cambio') + r""" & Peterson, gráficos 3.10 y 3.12, radio 1.5\\
Chavetero del reductor & 50 & """ + K_('punta') + r""" & Radio de fondo 1.0 ($r/d=0.02$): Peterson, gráficos 5.1 y 5.2\\\bottomrule\end{tabularx}\end{center}
""")
D_, d_ = 60., 50.; tt = 5.; q = tt / 1.5
P('Factor de forma del escalón Ø60 a Ø50, a flexión', al(r"K_t=C_1+C_2\left(\frac{2t}{D}\right)+C_3\left(\frac{2t}{D}\right)^2+C_4\left(\frac{2t}{D}\right)^3", r"\frac tr=\frac{5}{1.5}=" + fm(q, 2) + r",\quad\frac{2t}{D}=\frac{10}{60}=0.167\;\Rightarrow\;K_t=" + box(kp['cambio'][0], '', 2)), 'Peterson 3.ª, gráfico 3.10; radio 1.5, Exigencia de la sección de fabricación, S-CR48', 'Se muestra este escalón como ejemplo. $C_1$ a $C_4$ son los polinomios del gráfico para $t/r$ entre 2 y 20.')
def mohr_(sb, tau): P('Estado de tensión en la superficie', al(r"\sigma_{1,2}=\frac{\sigma_b}{2}\pm\sqrt{\left(\frac{\sigma_b}{2}\right)^2+\tau^2}=" + fm(sb / 2 + hypot(sb / 2, tau), 1) + r"\ \text{y}\ " + fm(sb / 2 - hypot(sb / 2, tau), 1) + r"\,\mathrm{MPa}", r"\tau_{max}=\sqrt{\left(\frac{\sigma_b}{2}\right)^2+\tau^2}=" + box(hypot(sb / 2, tau), 'MPa', 1)), 'Shigley 11.ª, sección 3-6, ec. 3-13 y 3-14', 'Estado plano en el punto más alejado del eje neutro: flexión y torsión juntas. Se informa; decide la tensión equivalente de la norma.', esq.mohr(sb, tau))
COB0 = r'Mayor de los casos I y II, sin $\nu$'
ban('Eje: resistencia con la rueda patinando', 'Eje: resistencia, rueda', cb(e2) + ', punta de Ø50', fs=(5, 1))
MPT = c.nt.MP; sb, tau = MPT * 1e6 / W(50), n.T_PAT * 1e3 / 2 / W(50)
P('Flexión y torsión en la punta', al(r"\sigma_b=\frac{32\,M_{pt}}{\pi d^3}=\frac{32\cdot" + fm(MPT * 1e3, 1) + r"\cdot10^3}{\pi\cdot50^3}=" + u(sb, 'MPa', 1), r"\tau=\frac{16\,T_r}{\pi d^3}=\frac{16\cdot" + fm(n.T_PAT, 0) + r"\cdot10^3}{\pi\cdot50^3}=" + u(tau, 'MPa', 1)), 'Shigley 11.ª, sección 3-10 y 3-12', r'La punta de Ø50 es la sección más chica y lleva todo el par. $M_{pt}$ es la cota del momento con la rueda patinando, con el empuje que acompaña a ese caso. Las combinaciones de vuelco se controlan aparte, cada una con el par y el empuje de su propia rueda.')
P('Tensión combinada', al(r"\sigma'=\sqrt{\sigma_b^2+3\,\tau^2}=\sqrt{" + fm(sb, 1) + r"^2+3\cdot" + fm(tau, 1) + "^2}=" + box(hypot(sb, sqrt(3) * tau), 'MPa', 1) + r"\le\frac{S_u}{5}=\frac{850}{5}=170\,\mathrm{MPa}"), 'CMAA 70-2015, 4.11.4.1 (e); Shigley 11.ª, sección 3-6', 'La norma compara la tensión equivalente de flexión y torsión con un quinto de la rotura.')
fila('Eje: resistencia, rueda', hypot(sb, sqrt(3) * tau), 170.); USA.pop()
_, Mh, Th, sh_, _, zh = c.SEV; ban('Eje: resistencia con el par y el empuje de cada rueda', 'Eje: resistencia, mayor empuje', cb(zh) + ', punta de Ø50', fs=(5, 1)); sb_, ta_ = Mh * 1e6 / W(50), Th * 1e3 / 2 / W(50)
P('Par que hace patinar a esa rueda', al(r"T_h=\mu\,\frac N\nu\,\frac D2=0.25\cdot" + fm(zh['N'] / zh['nu'], 2) + r"\cdot100=" + box(Th, r'N\cdot m', 0)), 'ISO 5049-1, 3.3.4 ($\\mu=0.25$); ' + cb(zh), 'Se probaron las ruedas con motor de más carga y de más empuje, también las de vuelco, cada una con su par y su empuje. Esta es la que más tensión da.')
P('Flexión, torsión y tensión combinada', al(r"\sigma_b=\frac{32\cdot" + fm(Mh * 1e3, 1) + r"\cdot10^3}{\pi\cdot50^3}=" + u(sb_, 'MPa', 1) + r"\,,\quad\tau=\frac{16\cdot" + fm(Th, 0) + r"\cdot10^3}{\pi\cdot50^3}=" + u(ta_, 'MPa', 1), r"\sigma'=\sqrt{\sigma_b^2+3\,\tau^2}=" + box(hypot(sb_, sqrt(3) * ta_), 'MPa', 1) + r"\le\frac{S_u}{5}=170\,\mathrm{MPa}"), 'CMAA 70-2015, 4.11.4.1 (e)', 'El momento en la cara del eje hueco es de ' + fm(Mh, 3) + r'\,kN·m, con ' + fm(sh_, 2) + r'\,kN de empuje sobre el soporte (memoria del soporte).')
fila('Eje: resistencia, mayor empuje', hypot(sb_, sqrt(3) * ta_), 170.); USA.pop(); mohr_(sb_, ta_)
ban('Eje: torsión más corte con la rueda patinando', 'Eje: torsión más corte', cb(e2) + ', punta de Ø50', fs=(5, 1))
A50 = pi * 625; tv = 4 / 3 * SO * 1e3 / A50; fila('Eje: torsión más corte', tau + tv); USA.pop()
P('Corte transversal y suma', al(r"\tau_V=1.33\,\frac{S}{A}=1.33\cdot\frac{" + fm(SO * 1e3, 0) + "}{" + fm(A50, 0) + "}=" + u(tv, 'MPa', 1), r"\tau+\tau_V=" + fm(tau, 1) + "+" + fm(tv, 1) + "=" + box(tau + tv, 'MPa', 1) + r"\le\frac{S_u}{5\sqrt3}=" + u(170 / sqrt(3), 'MPa', 1)), 'CMAA 70-2015, 4.11.4.1 (d) y (e)', 'El corte transversal se suma a la torsión en el eje neutro.')
CI1, COB = r'Empuje del caso I, sin $\nu$', r'Control: mayor oblicuidad en todas las vueltas, sin $\nu$'
def fatiga(tit, clave, k, f, d, M, nom, exp, comb=None):          # el corte se dibuja en la sección que se verifica
    zc = {'cubo': 0., 'rodamiento': esq.ZR - 16.5, 'cambio': esq.ZC, 'punta': esq.ZC + 60}[k]
    ban(tit, clave, comb or cb(f) + ', sin $\\nu$')
    s, ta = M * 1e6 / W(d), (n.T_PLACA if k != 'escalon' else 0) * 1e3 / 2 / W(d); a, b = kp[k]; r = sqrt((a * s)**2 + 3 * (b * ta)**2)
    assert comb == CI1 or abs(r / FT[k][0] - 1) < 2e-3, (k, r, FT[k][0])
    P('Tensiones ' + nom, al(r"\sigma_b=\frac{32\cdot" + fm(M, 3) + r"\cdot10^6}{\pi\cdot" + fm(d, 0) + r"^3}=" + u(s, 'MPa', 1) + r"\,,\qquad\tau=\frac{16\cdot" + fm(n.T_PLACA, 0) + r"\cdot10^3}{\pi\cdot" + fm(d, 0) + "^3}=" + u(ta, 'MPa', 1)), 'Shigley 11.ª, sección 3-10 y 3-12', exp, esq.corte_eje(zc, d, '$M$', '$T_p$', s, ta))
    P('Tensión de fatiga', al(r"\sqrt{(K_t\,\sigma_b)^2+3\,(K_{ts}\,\tau)^2}=\sqrt{(" + fm(a, 2) + X + fm(s, 1) + r")^2+3\,(" + fm(b, 2) + X + fm(ta, 1) + ")^2}=" + box(r, 'MPa', 1), r"\frac{S_e}{K_c}=\frac{0.36\cdot850}{1.25}=244.8\,\mathrm{MPa}"), 'CMAA 70-2015, 4.11.4.2 (c)', r'La flexión se invierte en cada vuelta. Se cuenta la torsión también como invertida. $S_e=0.36\,S_u\,K_{sc}$, con $K_{sc}=1.0$ para eje mecanizado, tratado e inspeccionado (tabla 4.11.1-1), y $K_c=1.25$ para la clase F.', '% esq:fatiga\n' + esq.ciclo(fr'$+{a * s:.0f}$', fr'$-{a * s:.0f}$'))
fatiga('Eje: fatiga bajo la rueda', 'Eje: fatiga bajo la rueda', 'cubo', fcub, 85., MC, 'en Ø85', 'Momento $M_c$ de la sección 5.5 y par de placa.')
MR = (RS_ * 16.5 + MOV * 1e3) / 1e3
r = fila('Eje: fatiga en el hombro del rodamiento'); USA.pop()
fatiga('Eje: fatiga en el hombro del rodamiento', 'Eje: fatiga en el hombro del rodamiento', 'rodamiento', frod, 80., MR, 'en Ø80', r'El hombro está a 16.5\,mm del centro del rodamiento: $M=R_s\cdot16.5+M_m=(' + fm(RS_, 2) + r'\cdot16.5+' + fm(MOV * 1e3, 0) + r')\,10^{-3}=' + fm(MR, 3) + r'$\,kN·m.')
M1 = c.O['Mbocaser1']; fatiga('Eje: fatiga en el escalón Ø60 a Ø50', 'Eje: fatiga en el escalón de la punta', 'cambio', fcam, 50., M1, 'en Ø50', 'Momento del motorreductor con el empuje del caso I y par de placa.', CI1)
fatiga('Eje: control en el escalón Ø60 a Ø50', 'Eje: control en el escalón', 'cambio', fcam, 50., MOV, 'en Ø50', 'Cota $M_m$ del momento, con la mayor oblicuidad, y par de placa.', COB)
fatiga('Eje: fatiga en el chavetero del reductor', 'Eje: fatiga en el chavetero', 'punta', fpun, 50., M1, 'en Ø50', 'Se cuenta el momento entero de la cara del eje hueco, aunque baja hacia la punta.', CI1)
fatiga('Eje: control en el chavetero del reductor', 'Eje: control en el chavetero', 'punta', fpun, 50., MOV, 'en Ø50', 'Cota $M_m$ del momento, con la mayor oblicuidad, y par de placa.', COB)
ec = c.ec
ft_ = max(((kS_ * n.tens(f, False)[s_][1] + kT_ * 4 / 3 * ec.corte(f, s_, False) * 1e3 / (pi * ec.DD[s_]**2 / 4), s_, f) for s_ in ec.DD for (kT_, kS_) in [n.KFAT[s_]] for f in n.C12 if f['mot'] or s_ not in ('punta', 'cambio')), key=lambda z: z[0])
sT, fT = ft_[1], ft_[2]; kTt, kSt = n.KFAT[sT]; tp = n.tens(fT, False)[sT][1]; tvf = 4 / 3 * ec.corte(fT, sT, False) * 1e3 / (pi * ec.DD[sT]**2 / 4)
ban('Eje: fatiga de torsión más corte', 'Eje: fatiga de torsión', cb(fT) + ', ' + ec.NOM[sT].lower() + ', sin $\\nu$')
fila('Eje: fatiga de torsión', kSt * tp + kTt * tvf); USA.pop()
P('Corte transversal en Ø' + f'{ec.DD[sT]:.0f}', al(r"\tau_V=\frac{4}{3}\,\frac{V}{A}=\frac{4}{3}\cdot\frac{" + fm(ec.corte(fT, sT, False) * 1e3, 0) + "}{" + fm(pi * ec.DD[sT]**2 / 4, 0) + "}=" + box(tvf, 'MPa', 1)), 'Corte de una sección circular maciza', 'Es el mayor corte a los costados de la sección, en el eje neutro. Como $V$ se toma toda la carga de la rueda de un solo lado: es una cota, porque la carga se reparte entre los dos rodamientos.')
P('Suma de los dos cortes', al(r"K_{ts}\,\tau+K_{sv}\,\tau_V=" + fm(kSt, 2) + r"\cdot" + fm(tp, 1) + "+" + fm(kTt, 2) + r"\cdot" + fm(tvf, 1) + "=" + box(kSt * tp + kTt * tvf, 'MPa', 1) + r"\le\frac{S_e}{K_c\sqrt3}=" + u(n.SE / n.KC / sqrt(3), 'MPa', 1)), 'CMAA 70-2015, 4.11.4.2 (b); $K_{sv}$, Supuesto S-CR65', 'Se usa el factor de flexión también para el corte transversal.')
EJ = c.EJ
TX.append(r"""\subsection{Todas las secciones, y control con Shigley}
Las seis secciones cumplen los cuatro controles de la CMAA, contados con la mayor oblicuidad en todas las vueltas. Las dos últimas columnas son el factor de seguridad según Shigley, con 99.9\,\% de confiabilidad (Decisión interna D-CR50). Son informativas: la referencia es 2.0 a fatiga y 1.5 a fluencia.
\begin{center}\small\begin{tabular}{@{}l cccc c cc@{}}\toprule & \multicolumn{4}{c}{DCR con la CMAA 70} && \multicolumn{2}{c}{Factor con Shigley}\\\cmidrule{2-5}\cmidrule{7-8}
Sección & Combinada & Tors.+corte & Fat. comb. & Fat. tors. && Fatiga & Fluencia\\\midrule
""" + ''.join(f"{a} & {' & '.join(fm(x, 2) for x in us)} && {fm(sh[0], 2)} & {fm(sh[1], 2)}\\\\\n" for a, us, sh in EJ) + r"""\bottomrule\end{tabular}\end{center}
El factor de fatiga de Shigley queda por debajo de 2.0 en """ + str(sum(q[2][0] < 2 for q in EJ)) + r""" de las seis secciones. Supone que la carga mayor, con la mayor oblicuidad, actúa en todas las vueltas y que la torsión se invierte. Con esa hipótesis el menor es """ + fm(min(q[2][0] for q in EJ), 2) + r""", """ + min(EJ, key=lambda q: q[2][0])[0].lower() + r""". Con la carga de servicio normal (caso I de la ISO 5049-1) sube a 1.06 bajo la rueda y a 1.17 en el chavetero. Decide la CMAA 70, que las seis secciones cumplen.
""")

# --- chavetas
TX.append(r"\needspace{16\baselineskip}\section{Chavetas}" + "\n")
t_ = c.t; assert (t_.LCR, t_.LCD) == (60, 100)
for tit, cl, d, h, l, ref, exp in (('Chaveta de la rueda, 22 × 14 × 60', 'Chaveta de la rueda', 85, c.HCR, 38, 'Shigley 11.ª, sección 7-7; DIN 6885 (catálogo OPAC)', r'Lleva las dos puntas redondas: el largo útil es $60-22=38$\,mm. Apoya menos en el cubo: $h^{\prime}=14-9-0.8=4.2$\,mm, donde 0.8 es el chaflán comercial máximo. No se cuenta el par que pasa por el calado.'),
                              ('Chaveta del reductor, 14 × 9 × 107', 'Chaveta del reductor', 50, c.HCD, 100, 'Shigley 11.ª, sección 7-7; Lentax 723; DIN 6885 (catálogo OPAC)', r'La punta de adentro es redonda y la de afuera, recta: el largo útil es $107-7=100$\,mm. Apoya menos en el eje hueco: $h^{\prime}=9-5.5-0.6=2.9$\,mm, donde 0.6 es el chaflán comercial máximo.')):
    ban(tit + ': aplastamiento', cl, cb(g_), fs=(1.5, 1)); s = n.T_PAT * 1e3 / (d / 2) / (h * l); fila(cl, s, 430 / 1.5); USA.pop()
    P('Presión sobre el costado', al(r"\sigma=\frac{2\,T_r}{d\,h'\,l}=\frac{2\cdot" + fm(n.T_PAT, 0) + r"\cdot10^3}{" + f"{d}" + X + fm(h, 1) + X + f"{l}" + "}=" + box(s, 'MPa', 1) + r"\le\frac{S_y}{1.5}=\frac{430}{1.5}=" + u(430 / 1.5, 'MPa', 1)), ref, exp)
    b = 22 if d == 85 else 14; sc = n.T_PAT * 1e3 / (d / 2) / (b * l); cap = .577 * 430 / 1.5; assert sc / cap < .5
    P('Corte de la chaveta', al(r"\tau=\frac{2\,T_r}{d\,b\,l}=\frac{2\cdot" + fm(n.T_PAT, 0) + r"\cdot10^3}{" + f"{d}" + X + f"{b}" + X + f"{l}" + "}=" + box(sc, 'MPa', 1) + r"\le\frac{0.577\,S_y}{1.5}=" + u(cap, 'MPa', 1)), 'Shigley 11.ª, sección 7-7', 'DCR ' + fm(sc / cap, 2) + '. No gobierna.')
    he, xe = (9 - 1.2, r'9-1.2') if d == 85 else (5.5 - 1.2, r'5.5-1.2'); se_ = n.T_PAT * 1e3 / (d / 2) / (he * l)
    P('Apoyo del lado del eje', al(r"\sigma=\frac{2\cdot" + fm(n.T_PAT, 0) + r"\cdot10^3}{" + f"{d}" + X + "(" + xe + ")" + X + f"{l}" + "}=" + box(se_, 'MPa', 1)), 'Shigley 11.ª, sección 7-7; radio de fondo, Exigencia de la sección de fabricación, S-CR48', 'DCR ' + fm(se_ / (430 / 1.5), 2) + r'. No gobierna. El chaflán de 1.2 va solo en las aristas de este lado, para librar el radio de 1.0 a 1.1 del chavetero.')
    if d == 85: ban('Cubo de la rueda en el chavetero: aplastamiento', 'Cubo de la rueda en el chavetero', cb(g_), fs=(1.5, 1)); fila('Cubo de la rueda en el chavetero', s, c.FYRU / 1.5); USA.pop(); P('Presión sobre el cubo', al(r"\sigma=\frac{2\,T_r}{d\,h'\,l}=" + box(s, 'MPa', 1) + r"\le\frac{S_y}{1.5}=\frac{430}{1.5}=" + u(c.FYRU / 1.5, 'MPa', 1)), 'Shigley 11.ª, sección 7-7; exigencia de compra D-CR61', 'La chaveta aprieta el cubo con la misma presión. El cubo tiene que ser tan resistente como la chaveta: es una exigencia de compra.')
    else: TX.append('El costado del chavetero en el eje hueco lo dimensiona el fabricante del motorreductor para su par.\n\n')

# --- rodamientos
kv = c.kv; TX.append(r"""\section{Rodamientos}
\textbf{Disposición de los rodamientos.} El catálogo SKF \emph{Rodamientos} (págs. 70 a 78) describe tres: fijo y libre, ajustada, en la que cada rodamiento frena un sentido, y flotante. Se adopta que los dos sujeten el eje, como en la ajustada, que SKF indica para ejes cortos y con rodamientos de contacto angular o de rodillos cónicos. Para los oscilantes SKF indica las otras dos. No se usan porque el motorreductor, abulonado al cajón, también sujeta al eje: todo lo que el eje se corre lo empuja contra el soporte, que no lo resiste a fatiga (1.07 veces lo admisible con uno libre y 1.38 en flotante, con 0.2 de juego). A cambio, la distancia entre los dos rodamientos se ajusta en el armado.

\textbf{Sellado.} Cada alojamiento lleva un retén SKF 90×110×10 HMSA10 contra la rueda, y la tapa del lado del motor, otro. El labio con resorte mira hacia afuera, porque lo principal es que no entre arena (catálogos SKF \emph{Rodamientos}, pág. 197, y \emph{Sellos}, pág. 22). Un resalte de 3\,mm del lado de afuera no los deja salir. Entre cada tapa y su alojamiento va un O-ring Parker 2-257, de 148.82 × 3.53, que cierra la luz bajo la brida. La ranura está en el alojamiento, para no debilitar la tapa. Con 2.7 de profundidad y la luz de 0.05 a 0.30, el O-ring queda aplastado entre 15 y 22\,\%, dentro del 12 a 25\,\% que pide el catálogo Parker (\emph{O-Ring}, pág. 2) para uso estático.

Son dos rodamientos oscilantes de rodillos por rueda. Los dos tienen el aro exterior sujeto entre el resalte del alojamiento y el centrado de la tapa, así que cada uno puede tomar empuje lateral. No llevan láminas ni regulación. La distancia entre los dos rodamientos en el eje y en el cajón puede diferir hasta $\pm0.10$\,mm: $\pm0.06$ de medida y 0.07 de dilatación, repartida a los dos lados (Exigencia de la sección de fabricación, S-CR67). El juego interno del rodamiento absorbe esa diferencia. Para cumplirla no se acotan todas las piezas: la brida de un solo alojamiento por rueda, el del lado de la vía, llega con 0.5\,mm de más en su cara de apoyo, y se tornea a medida una vez medida la diferencia con el conjunto presentado. El centrado de cada tapa aprieta el aro exterior y deja una luz de 0.05 a 0.30 bajo la brida: el centrado mide $6.8^{+0.05}_{0}$, el fondo del alojamiento $39.6^{\;0}_{-0.05}$ y el aro $33^{\;0}_{-0.15}$ (SKF, tabla de tolerancias normales). Por eso los 8 M12 se aprietan a 15\,N·m, con fijador de rosca, y no con la precarga de tabla: todo el apriete pasa por el aro de la tapa. Los bulones del soporte a la pared se aprietan al final, con el carro apoyado en sus ruedas. Datos de la ficha NSK 22216EAE4: $C=264$\,kN, $C_0=275$\,kN, $e=0.22$, $Y_2=4.6$, $Y_3=3.1$, $Y_0=3$.
""")
def det(z, i, k):                                                  # caso que da la carga equivalente mayor de reparte
    o = []
    for sg in (1, -1):
        for i_ in ((None, 0, 1) if z['mot'] else (None,)):
            for cl in (.06, .12):
                for er, u0 in ((x, w) for x in (-c.E_ARM, 0., c.E_ARM) for w in ((-c.U_AR, c.U_AR) if z['mot'] else (0.,))):
                    s_, a, b, F1, F2, v1, v2, Lx, bq = c.rueda(z, k, sg, i_, cl, er, u0); f, A, v, hx = ((F2, a, v2, Lx + bq[2]), (F1, b, v1, Lx + bq[3]))[i - 1]
                    o.append((c._P(f, abs(A)), f, abs(A), sg, i_ is not None, cl, er, z['N'] / z['nu'], z['H'] / z['nu'], hx, abs(s_), v))
    return max(o)
for i, z, k, cl_, nom, lado in ((1, zm, km, 'Rodamiento 22216 del lado del motor', 'Rodamiento del lado del motor', 'motor'), (2, zp, kp_, 'Rodamiento 22216 de la punta', 'Rodamiento de la punta', 'punta')):
    Pq, Fq, Aq, sg, e_, clr, er, N, Hh, Lx, Fz, vv = det(z, i, k); ban(nom + ': vida de 40 000 h', cl_, cb(z) + ', sin $\\nu$', Pq * kv, 264.)
    y = 1 if (i == 1) == (sg > 0) else -1; rr = vv - N / 2 - y * Hh * 100 / L; ts = [fm(N / 2, 2), ('+' if y > 0 else '-') + fm(Hh * 100 / L, 2)] + ([('+' if rr > 0 else '-') + fm(abs(rr), 2)] if e_ else [])
    P('Carga radial', al(r"R=\sqrt{\left[\frac{N}{2\nu}\pm\frac{H\,D/2}{\nu L}" + (r"+R_r" if e_ else '') + r"\right]^2+R_x^2}", r"R=\sqrt{\left[" + ''.join(ts) + r"\right]^2+" + fm(Lx, 2) + "^2}=" + box(Fq, 'kN')), 'Estática', (r'$R_r$ es lo que el motorreductor suma o resta a este rodamiento, con su fuerza, su momento y el empuje que recibe el soporte (memoria del soporte). ' if e_ else '') + r'$R_x$ es la carga a lo largo del riel. Se prueban los dos sentidos del empuje y, en la rueda con motor, el motorreductor cargando, descargando o sin tocar el rodamiento. Se redondea a 0.1\,kN.')
    P('Empuje que toma', al(r"A_i(u)=\sum_{42}Q\sin8.2^\circ\,,\quad Q=\left(\frac{\delta\,l_w^{0.8}}{7.7\cdot10^{-5}}\right)^{1/0.9}\,,\quad\delta=(v\cos\varphi-\tfrac{j}{2})\cos8.2^\circ+u\sin8.2^\circ", r"A_1(u)+A_2(u)" + ('+F_z' if z['mot'] else '') + r"=\frac H\nu=" + u(Hh, 'kN') + r"\;\Rightarrow\;A=" + box(Aq, 'kN')), 'NSK E728, §5.7 ec. (1); reparto en la memoria del soporte, sección 5.3', 'Cada rodillo da una fuerza según lo que se aplasta, con el eje bajado $v$ y corrido $u$; $j$ es el juego radial. Se busca el $u$ que equilibra el empuje, con $v$ dado por la carga radial. Reparto del empuje entre los dos rodamientos' + (' y el soporte, que toma ' + fm(Fz, 2) + r'\,kN' if z['mot'] else '') + f'. Es el peor de los casos de armado, con el empuje en los dos sentidos y el soporte más rígido y más blando; por eso puede no ser una fila de la tabla de la sección 5: juego de {clr:.2f} y error de {er:+.2f}' + r'\,mm.' + (' Supera al empuje de la rueda porque el error de armado aprieta un rodamiento contra el otro.' if Aq > Hh else ''))
    gr = Aq > .22 * Fq
    P('Carga equivalente', al(r"\frac{A}{R}=" + fm(Aq / Fq, 2) + (r">" if gr else r"\le ") + r"e=0.22", (r"P=0.67\,R+Y_2\,A=0.67\cdot" + fm(Fq, 2) + r"+4.6\cdot" if gr else r"P=R+Y_3\,A=" + fm(Fq, 2) + r"+3.1\cdot") + fm(Aq, 2) + "=" + box(Pq, 'kN')), 'NSK, ficha 22216EAE4', 'Carga radial sola que daría la misma vida. Los factores dependen de la relación entre empuje y carga radial.')
    P('Capacidad necesaria', al(r"C_{nec}=P\left(\frac{60\,n\,L_h}{10^6}\right)^{3/10}=" + fm(Pq, 2) + r"\left(\frac{60\cdot" + fm(n.RPM, 2) + r"\cdot40\,000}{10^6}\right)^{0.3}=" + box(Pq * kv, 'kN', 1) + r"\le C=264\,\mathrm{kN}"), 'CMAA 70-2015, 4.8.2 y tabla 4.8.2-1; Shigley 11.ª, ec. 11-3', r'Se supone la carga mayor en las 40\,000\,h, sin descontar las horas con menos carga. Con esa carga la vida calculada es de ' + fm(40000 * (264 / Pq / kv)**(10 / 3), 0) + r'\,h.')
AR = pi / 4 * (80**2 - 76.5**2)
ban('Anillo de retención: ranura del eje', 'Anillo de retención', cb(gH), HM_ * 1e3 / AR)
P('Presión en la ranura', al(r"\sigma=\frac{H}{\frac{\pi}{4}\,(80^2-76.5^2)}=\frac{" + fm(HM_ * 1e3, 0) + "}{" + fm(AR, 0) + "}=" + box(HM_ * 1e3 / AR, 'MPa', 1) + r"\le0.5\,S_y=300\,\mathrm{MPa}"), 'Shigley 11.ª, capítulo 3; apoyo del anillo en un solo lado', 'Se cuenta que un solo rodamiento toma todo el empuje lateral y lo pasa al eje por el anillo de Ø80 × 2.5.')
ban('Rodamientos: carga estática', 'Rodamiento 22216: carga', cb(z0) + ', sin $\\nu$')
N, Hh, Lx, V, R0, _ = reac(z0, z0['nu'], z0['T'] / z0['nu']); P0 = R0 + 3 * Hh
P('Carga estática y reserva', al(r"P_0=R+Y_0\,H=" + fm(R0, 2) + r"+3.0\cdot" + fm(Hh, 2) + "=" + box(P0, 'kN'), r"s_0=\frac{C_0}{P_0}=\frac{275}{" + fm(P0, 2) + "}=" + fm(275 / P0, 2) + r"\ge3"), 'NSK, ficha 22216EAE4; reserva de 3, Decisión interna D-CR50', 'Se suman la reacción mayor de un lado y todo el empuje, como si cayeran en el mismo rodamiento.'); fila('Rodamiento 22216: carga', P0); USA.pop()

ban('Arandela de la punta del eje: flexión', 'Arandela de la punta', 'Montaje a 30\\,N·m más empuje con 1.33', fs=(1, .9))
P('Fuerza en la arandela', al(r"F=\frac{T}{K\,d}+1.33\,F_z=\frac{30}{0.12\cdot16}+1.33\cdot" + fm(c.FZ[1.], 2) + "=" + box(c.Q_AR, 'kN')), 'Shigley 11.ª, ec. 8-27; $F_z$, memoria del soporte', r'Tornillo M16 × 50 clase 8.8 con fijador de rosca. Se adopta $K=0.12$, cota baja: con más rozamiento la fuerza es menor. El empuje se suma entero al apriete, del lado seguro.')
P('Resistencia', al(r"\phi F_n=0.9\cdot2\pi\,\frac{F_y\,t^2}{4}\,\frac{r_e-r_i}{r_e-r_c}=0.9\cdot2\pi\cdot\frac{235\cdot10^2}{4}\cdot10^{-3}=" + box(c.FN_AR, 'kN')), 'Trabajos virtuales, mecanismo plástico de placa anular', r'Arandela Ø70 × 10 de F-24, agujero Ø17, apoyada en su borde exterior $r_e=35$. La cabeza se cuenta en el borde del agujero, $r_c=r_i=8.5$, que es lo más desfavorable.')
ban('Tornillo de la punta del eje: tracción', 'Tornillo M16 de la punta del eje: tracción', 'Montaje más empuje con 1.33', c.Q_AR, .75 * 600 * pi * 64 / 1e3, fs=(1, .75)); P('Resistencia', al(r"\phi R_n=0.75\cdot600\cdot201.1\cdot10^{-3}=" + box(.75 * 600 * pi * 64 / 1e3, 'kN')), 'AISC 360-22, J3.7, tabla J3.2', 'Tracción del tornillo M16 clase 8.8.')
br_ = .45 * 850 * .875 * pi * 16 * 30 / 1e3; ban('Tornillo de la punta del eje: barrido de rosca', 'Tornillo M16 de la punta del eje: barrido', 'Montaje más empuje con 1.33', c.Q_AR, br_, fs=(1, .75)); P('Resistencia de la rosca del eje', al(r"\phi R_n=0.75\cdot0.6\cdot850\cdot0.875\,\pi\cdot16\cdot30\cdot10^{-3}=" + box(br_, 'kN', 1)), 'AISC 360-22, J4.2, ec. J4-4', 'Quedan 30\\,mm de rosca dentro del eje: 50 menos 10 de arandela y 10 de retiro de la punta.')

# --- alojamiento y pared
R = gR['R']; LCP = 58.; TX.append(r"""\section{Alojamiento y pared del cajón}
El alojamiento entra con una espiga de Ø160 en la pared de 19.05 y se toma con 8 M12. La fuerza vertical pasa por apoyo de la espiga; los bulones toman el vuelco y el empuje lateral. En el plano, la pared se cuenta con 12.7\,mm de espesor, porque el resto queda para la rosca y el asiento.
\begin{center}@@plano_pared@@\\{\small\itshape Pared lateral. Cotas en milímetros, del CAD.}\end{center}
""")
ban('Pared: flexión del puente sobre el agujero', 'Pared, contada con 12.7: puente', cb(gR), fs=(1.5, .9))
MP, MN = R * .160 / 4, 345 * 12.7 * LCP**2 / 4e6
P('Momento y resistencia', al(r"M_u=\frac{R\,d}{4}=\frac{" + fm(R, 2) + r"\cdot0.160}{4}=" + box(MP, r'kN\cdot m'), r"\phi M_n=0.9\,F_y\,\frac{t\,h^2}{4}=0.9\cdot345\cdot\frac{12.7\cdot58^2}{4}\cdot10^{-6}=" + box(.9 * MN, r'kN\cdot m')), 'AISC 360-22, F11, ec. F11-1', r'El material que queda arriba del agujero, de $h=138-80=58$\,mm, trabaja como viga apoyada en sus costados.'); fila('Pared, contada con 12.7: puente', MP, .9 * MN); USA.pop()
ban('Pared: aplastamiento bajo la espiga', 'Pared, contada con 12.7: aplas', cb(gR), fs=(1.5, .75))
P('Resistencia de contacto', al(r"\phi R_n=0.75\cdot1.8\,F_y\,d\,l=0.75\cdot1.8\cdot345\cdot160\cdot12.5\cdot10^{-3}=" + box(.75 * 1.8 * 345 * 2, 'kN', 1)), 'AISC 360-22, J7, ec. J7-1', 'Contacto de la espiga de Ø160 en un largo de 12.5.'); fila('Pared, contada con 12.7: aplas', R, .75 * 1.8 * 345 * 2); USA.pop()
ban('Pared: desgarro sobre el agujero', 'Pared, contada con 12.7: desg', cb(gR), fs=(1.5, .75))
P('Resistencia al desgarro', al(r"\phi R_n=0.75\cdot1.2\,l_c\,t\,F_u=0.75\cdot1.2\cdot58\cdot12.7\cdot490\cdot10^{-3}=" + box(.75 * 1.2 * 58 * 12.7 * .49, 'kN', 1)), 'AISC 360-22, J3.11a, ec. J3-6c', 'Desgarro de la chapa entre el borde del agujero y el borde libre.'); fila('Pared, contada con 12.7: desg', R, .75 * 1.2 * 58 * 12.7 * .49); USA.pop()
HM, HS = c.Hm, c.HS; s1, s2, ra, rb = c.s1, c.s2, c.ra, c.rb
ban('Pared: flexión hacia afuera por el empuje lateral', 'Pared de 19.05: flexión', cb(gH), fs=(1.33, .9))
assert abs(max(ra * (s1 - 111), rb * (s2 - 111)) / 1e3 - c.mb) < 1e-9 and rb * (s2 - 111) >= ra * (s1 - 111)
P('Momento junto al alojamiento', al(r"M_u=H\,\frac{s_1}{s_1+s_2}\,(s_2-111)=" + fm(HM, 2) + r"\cdot\frac{182}{372}\,(190-111)\cdot10^{-3}=" + box(HM * c.mb, r'kN\cdot m'), r"\phi M_n=0.9\,F_y\,\frac{h\,t^2}{4}=0.9\cdot345\cdot\frac{243\cdot19.05^2}{4}\cdot10^{-6}=" + box(.9 * 345 * 243 * 19.05**2 / 4e6, r'kN\cdot m')), 'AISC 360-22, F11; Supuesto S-CR49',
  r'$H=' + fm(HM, 2) + r'$\,kN. El alojamiento de Ø222 es rígido. La pared trabaja a sus costados como una placa apoyada en el diafragma ($s_1=182$) y en la cabecera ($s_2=190$).')
ban('Pared: fatiga al pie del cordón con el alma', 'Pared: pie del cordón', 'Empuje lateral invertido y rango del cajón, sin $\\nu$')
r = fila('Pared: pie del cordón'); USA.pop(); s1_ = c.SL(c.mw)
P('Rango de tensión', al(r"S_H=\frac{2\,H_s\,m}{h\,t^2/6}=\frac{2\cdot" + fm(HS * 1e3, 0) + X + fm(c.mw * 1e3, 2) + r"}{243\cdot19.05^2/6}=" + u(s1_, 'MPa', 1), r"S=S_H+S_C=" + fm(s1_, 1) + "+" + fm(r[2] - s1_, 1) + "=" + box(r[2], 'MPa', 1)), 'Estática; $S_C$ de la memoria del cajón', r'El empuje de servicio, $H_s=' + fm(HS, 2) + r'$\,kN, cambia de sentido: el rango es el doble. $m$ es el brazo hasta el pie del cordón de Ø236. $S_C$ es el rango que trae a ese punto el cajón.')
P('Rango admisible', al(r"F_{SR}=6900\left(\frac{C_f}{n_{SR}}\right)^{0.333}=6900\left(\frac{1.1}{1.2\cdot10^6}\right)^{1/3}=" + box(c.fsr('E'), 'MPa', 1) + r"\ge F_{TH}=31\,\mathrm{MPa}"), r'AISC 360-22, apéndice 3, ec. A-3-1M, categoría E', r'$1.2\cdot10^6$ ciclos, Decisión interna D-CR18.')
P('Rueda motriz, caso I', al(r"S=S_A+S_S+S_C=" + fm(c.S_LA[1], 1) + "+" + fm(c.S_SO[1], 1) + "+" + fm(c.S_CJ, 1) + "=" + box(c.S_PM[1], 'MPa', 1)), 'Estática y memoria del soporte', r'En las ruedas con motor el empuje se reparte: $S_A$ es lo que da el rodamiento y $S_S$, lo que dobla la pared el soporte del motorreductor. Es menor que en la rueda sin motor, que gobierna.')
ban('Pared: control con la oblicuidad invertida en cada movimiento', 'Pared: control', 'Rueda con motor, sin $\\nu$')
P('Rango de tensión', al(r"S_A=S_H\,\frac{\Delta A}{2\,H_s}=" + fm(s1_, 1) + r"\cdot\frac{" + fm(c.RA2[2], 2) + r"}{2\cdot" + fm(HS, 2) + "}=" + u(c.S_LA[2], 'MPa', 1), r"S_S=\frac{6\,\beta_v\,\Delta M}{b\,t^2}=\frac{6\cdot" + fm(c.FMP, 3) + r"\cdot" + fm(c.O['SM'] / 1e3, 0) + r"\cdot10^3}{243\cdot19.05^2}=" + u(c.S_SO[2], 'MPa', 1), r"S=S_A+S_S+S_C=" + box(c.S_PM[2], 'MPa', 1)), 'Estática y memoria del soporte', r'$\Delta A$ y $\Delta M$ son los rangos del empuje del rodamiento y del momento del soporte al invertir la oblicuidad. El momento se va hacia los dos apoyos de la pared, el diafragma y la cabecera; como viga apoyada, la parte mayor es $\beta_v=190/372$. $b=243$ es el alto de la pared (Supuesto S-CR49).')
P('Rango admisible', al(r"F_{SR}=6900\left(\frac{1.1}{0.575\cdot10^6}\right)^{1/3}=" + box(6900 * (1.1 / .575e6)**(1 / 3), 'MPa', 1)), 'AISC 360-22, apéndice 3, ec. A-3-1M, categoría E', 'La norma de cargas cuenta la fatiga con el caso I. Este control agrega la oblicuidad del caso II en $0.575\\cdot10^6$ movimientos.')
g12 = c.G12; ban('Bulones M12 del alojamiento: tracción', '8 M12 del alojamiento', cb(g12), fs=(g12['nu'], .75)); H12 = g12['H']
mv, me = g12['R'] * c.E_ROD / 1e3, H12 * ra * s1 / 1e3; Tb = (mv + me) / .372; assert abs(Tb - c.TV12) < 1e-6
P('Tracción en el bulón más cargado', al(r"T_u=\frac{M_v+M_e}{4\,r}=\frac{" + fm(mv, 3) + "+" + fm(me, 3) + r"}{4\cdot0.093}=" + box(Tb, 'kN'), r"\phi R_n=0.75\cdot600\cdot\frac{\pi\cdot12^2}{4}\cdot10^{-3}=" + box(.75 * 600 * pi * 36 / 1e3, 'kN')), 'AISC 360-22, J3.7, ec. J3-1',
  r'$M_v=R\cdot1.575=' + fm(g12['R'], 2) + r'\cdot1.575\cdot10^{-3}$\,kN·m, porque el centro del rodamiento está a 1.575 del medio de la pared. $M_e=H\,\frac{s_2}{s_1+s_2}\,s_1$ es el momento que la pared le devuelve por el empuje. Ocho bulones en un círculo de radio 93, girados 22.5° para que ninguno caiga contra el borde de abajo de la pared. El rodamiento es oscilante y no transmite momento: el vuelco $H\cdot100$ de la rueda llega como fuerza radial y ya está en $R$.')
ban('Bulones M8 de la cabecera: deslizamiento', 'M8 de la cabecera más', cb(gH), fs=(1.33, 1)); br = hypot(81 - 9.525, 108); q1, q2 = HM * rb / 2, HM * rb * 138 / (4 * br)
P('Fuerza en el bulón más cargado', al(r"V_u=\frac{H\,\beta}{2}+\frac{H\,\beta\,e}{4\,\rho}=" + fm(q1, 2) + "+" + fm(q2, 2) + "=" + box(q1 + q2, 'kN')), 'Estática', r'$\beta=s_1/(s_1+s_2)=' + fm(rb, 3) + r'$ es la parte del empuje que llega a la cabecera, $e=138$ su altura y $\rho=' + fm(br, 1) + r'$\,mm el radio de los cuatro bulones.')
P('Resistencia al deslizamiento', al(r"\phi R_n=1.00\,\mu\,D_u\,h_f\,T_b\,n_s=0.30\cdot1.13\cdot1.0\cdot" + fm(c.TB8, 2) + r"\cdot1=" + box(.30 * 1.13 * c.TB8, 'kN')), 'AISC 360-22, J3.9, ec. J3-4, superficie clase A', r'$T_b=0.7\,F_u\,A_s=0.7\cdot830\cdot36.6\cdot10^{-3}$\,kN es el pretensado. La tabla J3.1M empieza en M12: se aplica su misma regla, 0.7 de la rotura.'); fila('M8 de la cabecera más', q1 + q2, .30 * 1.13 * c.TB8); USA.pop()
ban('Bulones M8 de la cabecera: barrido de rosca en el canto', 'M8 de la cabecera: barrido', 'Montaje, con el pretensado', fs=(1, .75))
P('Resistencia de la rosca', al(r"\phi R_n=0.75\cdot0.6\cdot490\cdot0.875\,\pi\cdot8\cdot16\cdot10^{-3}=" + box(.75 * .6 * 490 * .875 * pi * .128, 'kN', 1) + r"\ge T_b=" + u(c.TB8, 'kN')), 'AISC 360-22, J4.2, ec. J4-4', 'Roscados en el canto de la pared. Se cuentan 16 de los 25\\,mm.')
ban('Bulones M12: apriete, vuelco y empuje', '8 M12: precarga', cb(g12), fs=(g12['nu'], .75)); T12 = fm(c.T12, 0)
P('Precarga con ' + T12 + '\\,N·m', al(r"F_{i,max}=\frac{T}{K\,d}=\frac{" + T12 + r"}{0.12\cdot12}=" + u(c.FA12, 'kN'), r"F_{i,min}=\frac{" + T12 + r"}{0.20\cdot12}=" + box(c.FI12, 'kN')), 'Shigley 11.ª, ec. 8-27 y tabla 8-15', 'La tapa aprieta el aro exterior y su brida no apoya. La mayor precarga carga la tapa y el resalte; la menor es la que mantiene apretada la junta.')
P('Fuerza en el bulón más cargado', al(r"T_{12}=F_{i,max}+T_u+\frac H8=" + fm(c.FA12, 2) + "+" + fm(c.TV12, 2) + "+" + fm(H12 / 8, 2) + "=" + box(c.F12, 'kN')), 'Estática', r'$T_u$ es la tracción por vuelco del chequeo anterior. Se suman enteras, sin descontar lo que la precarga alivia. Resistencia: $\phi R_n=50.89$\,kN.')
ban('Bulones M12: barrido de rosca en la pared', '8 M12: barrido', cb(g12), fs=(g12['nu'], .75))
P('Resistencia de la rosca', al(r"\phi R_n=0.75\cdot0.6\cdot490\cdot0.875\,\pi\cdot12\cdot12\cdot10^{-3}=" + box(.75 * .6 * 490 * .875 * pi * .144, 'kN', 1) + r"\ge T_{12}"), 'AISC 360-22, J4.2, ec. J4-4', 'La rosca está en la pared de 19.05. Se cuentan 12\\,mm roscados.')
ban('Aro del rodamiento: apriete mínimo', '8 M12: el aro sigue', cb(gH), fs=(1.33, 1))
P('Apriete mínimo', al(r"H\le8\,F_{i,min}\quad" + fm(HM, 2) + r"\le" + box(8 * c.FI12, 'kN')), 'Estática', 'Con la menor precarga, el empuje lateral no despega la tapa del aro.')
ban('Bulones M12: junta sin separación', '8 M12: la junta', cb(c.GO12) + r', sin $\nu$', fs=(1, 1)); zo = c.GO12; ro, ao = zo['R'] / zo['nu'], c.AO12; mo = (ro * c.E_ROD / 1e3 + ao * ra * s1 / 1e3) / .372
P('Fuerza en el bulón más cargado, en servicio', al(r"P_s=\frac{M_v+M_e}{4\,r}+\frac{A}{8}=" + fm(mo, 2) + "+" + fm(ao / 8, 2) + "=" + box(c.P12II, 'kN') + r"\le F_{i,min}=" + u(c.FI12, 'kN')), 'Estática', r'$A=' + fm(ao, 2) + r'$\,kN es el empuje que toma ese rodamiento, de la sección 9, y $R=' + fm(ro, 1) + r'$\,kN su carga radial.')
gI = c.GI12; ban('Bulones M12: fatiga', '8 M12: fatiga', cb(gI) + r', sin $\nu$')
P('Rango de tensión', al(r"P=\frac{M_v+M_e}{4\,r}+\frac{H}{8}=" + u(c.P12, 'kN') + r"\,,\qquad A_t=\frac{\pi}{4}(d-0.9382\,p)^2=\frac{\pi}{4}(12-0.9382\cdot1.75)^2=" + u(c.AT12, 'mm^2', 1), r"S=\frac{P}{A_t}=" + box(c.P12 * 1e3 / c.AT12, 'MPa', 1) + r"\le\max\left(6900\left(\frac{0.39}{1.2\cdot10^6}\right)^{1/3},\,48\right)=" + u(c.FSG(1.2e6), 'MPa', 1)), 'AISC 360-22, apéndice 3, 3.4(b), ec. A-3-1M y A-3-7M; tabla A-3.1, caso 8.5', r'La junta no lleva la precarga de la tabla J3.1M: toda la carga se le asigna al bulón. Empuje del caso I, todo en un rodamiento.')
ban('Bulones M12: control con la mayor oblicuidad en cada movimiento', '8 M12: control', COB, fs=(1, 1))
P('Rango y capacidad', al(r"S=\frac{P_s}{A_t}=\frac{" + fm(c.P12II * 1e3, 0) + "}{" + fm(c.AT12, 1) + "}=" + box(c.P12II * 1e3 / c.AT12, 'MPa', 1) + r"\,,\qquad F_{SR}=6900\left(\frac{0.39}{0.575\cdot10^6}\right)^{1/3}=" + box(c.FSG(.575e6), 'MPa', 1)), 'AISC 360-22, apéndice 3', 'No lo pide la norma de cargas. Tampoco se cuenta la precarga, que mantiene cerrada la junta y baja el rango real.')
ban('Alojamiento: resalte del rodamiento', 'Alojamiento: resalte', cb(g12), fs=(g12["nu"], .9)); f1 = 6 * 8 * c.F12 * 1e3 * 8 / (pi * 134 * 100)
P('Flexión del resalte', al(r"\sigma=\frac{6\,(8\,T_{12})\,a}{\pi\,d_a\,t^2}=\frac{6\cdot8\cdot" + fm(c.F12 * 1e3, 0) + r"\cdot8}{\pi\cdot134\cdot10^2}=" + box(f1, 'MPa', 1) + r"\le0.9\cdot325=292.5\,\mathrm{MPa}"), 'AISC 360-22, F11, módulo elástico', 'El aro exterior empuja en Ø134 contra un resalte de 10 de espesor. Los ocho bulones se cuentan como el más cargado. Fluencia del F-36 para una pieza de partida de 63 a 80 de espesor.'); fila('Alojamiento: resalte', f1); USA.pop()
ban('Alojamiento: brida con la ranura del O-ring', 'Alojamiento: brida', cb(g12), fs=(g12["nu"], .9)); f3 = 4 * 8 * c.F12 * 1e3 * 18 / (pi * 150 * 9.3**2)
P('Flexión de la brida bajo la ranura', al(r"\sigma=\frac{4\,(8\,T_{12})\,a}{\pi\,d_r\,t_r^2}=\frac{4\cdot8\cdot" + fm(c.F12 * 1e3, 0) + r"\cdot18}{\pi\cdot150\cdot9.3^2}=" + box(f3, 'MPa', 1) + r"\le0.9\cdot325=292.5\,\mathrm{MPa}"), 'AISC 360-22, F11, ec. F11-1, módulo plástico', r'La ranura del O-ring mide 2.7 de profundidad y quedan $t_r=12-2.7=9.3$. La pared del alojamiento tira de la brida en su medio, $d_r=150$. La brida apoya contra la pared del cajón, como máximo, en el círculo de los bulones: brazo de 18.'); fila('Alojamiento: brida', f3); USA.pop()
ban('Tapas: flexión por el apriete y el empuje', 'Tapas de F-36: aro', cb(g12), fs=(g12["nu"], .9)); f2 = 4 * 8 * c.F12 * 1e3 * 26 / (pi * 130 * 144)
P('Flexión del aro de 12', al(r"\sigma=\frac{4\,(8\,T_{12})\,a}{\pi\,d_a\,t^2}=\frac{4\cdot8\cdot" + fm(c.F12 * 1e3, 0) + r"\cdot26}{\pi\cdot130\cdot12^2}=" + box(f2, 'MPa', 1) + r"\le0.9\cdot345=310.5\,\mathrm{MPa}"), 'AISC 360-22, F11, ec. F11-1, módulo plástico', 'El rodamiento empuja la tapa en Ø134 y los bulones la toman en Ø186: brazo 26. La línea de flexión se cuenta en Ø130, más corta (conservador). Los ocho bulones se cuentan como el más cargado.'); fila('Tapas de F-36: aro', f2); USA.pop()

# --- cobertura: ninguna fila de estos grupos queda afuera
falta = [r[1] for r in c.R if r[0] in ('Rueda y eje', 'Alojamiento y pared') and not any(r[1].startswith(k) for k, _ in USA)]; assert not falta, falta
NOR = [i for i, (a, _) in enumerate(CHQ) if not a.startswith(('Eje: control', 'Pared: control', 'Bulones M12: control'))]; assert max(CHQ[i][1] for i in NOR) <= .80
gob = max([i for i in range(len(CHQ)) if 'control' not in CHQ[i][0]], key=lambda i: CHQ[i][1]); assert max(x for _, x in CHQ) <= 1.
TX[IR] = (r"""\section{Resumen de verificaciones}
Las """ + str(len(CHQ)) + r""" verificaciones cumplen. El límite adoptado para diseño nuevo es 0.80 y lo cumple todo lo que piden las normas. Los controles con la mayor oblicuidad en todos los movimientos no los pide la norma de cargas: se informan aparte y se comparan con 1.00 (Decisión interna D-CR53). El mayor es """ + (lambda q: q[0][0].lower() + q[0][1:] + ', ' + fm(q[1], 2))(max((q for q in CHQ if q[0].startswith(('Eje: control', 'Pared: control', 'Bulones M12: control'))), key=lambda q: q[1])) + r""". Gobierna: """ + (CHQ[gob][0][0].lower() + CHQ[gob][0][1:]) + r""".
\begin{center}\small\begin{tabular}{@{}p{10.0cm}ccc@{}}\toprule Verificación & DCR & FS & Estado\\\midrule
""" + ''.join((r'\textbf{' + a + '}' if i == gob else a) + f' & {fm(d, 2)} & ' + ('--' if FSG[i] is None else fm(FSG[i], 1)) + ' & ' + r'\cumple\\' + '\n' for i, (a, d) in enumerate(CHQ)) + r"""\bottomrule\end{tabular}\end{center}
FS es el factor de seguridad global: la resistencia del material sin reducir, dividida por el esfuerzo sin $\nu$. En las filas de AISC vale $\nu/(\phi\,\mathrm{DCR})$. En el eje se mide contra la rotura y en las chavetas y el cubo, contra la fluencia. En fatiga, vida y presión de la rueda no se define.
""")
TX.append(r"""\section{Exigencias de fabricación y montaje}
Son condiciones de plano, de compra y de armado (Decisión interna D-CR60). El cálculo vale si se cumplen.
\begin{itemize}\itemsep1pt
\item \textbf{SAE 4140 bonificado, $S_u\ge850$ y $S_y\ge600$\,MPa:} Exigir certificado de material y dureza, e inspección del eje terminado: el $K_{sc}=1.0$ de la CMAA lo requiere.
\item \textbf{Rueda de 262 BHN o más, con fluencia $S_y\ge430$\,MPa en el cubo:} Exigir certificado con la fluencia medida en el cubo; con 345 el chavetero no llega al 0.80 (Decisión interna D-CR61).
\item \textbf{Garganta de la rueda de 65 sobre barra de 57.15: juego total de 7.85:} Controlar la trocha al montar. La CMAA 4.13.4 recomienda 19 a 25\,mm para ruedas de puente.
\item \textbf{Radio 1.5 en los cambios de diámetro y 1.0 a 1.1 en el fondo de los chaveteros del eje:} Acotar en el plano y controlar al recibir.
\item \textbf{Diferencia de hasta $\pm0.10$\,mm entre los dos rodamientos, con la dilatación incluida. Al apretar el soporte a la pared, 8\,kN o más en cada rodamiento y 1\,kN de costado como máximo:} Medir y anotar la diferencia en el armado; rodar el carro unos metros antes de apretar.
\item \textbf{Rozamiento de 0.15 para sacar la rueda:} Si no sale con los 4 M10, se calienta el cubo.
\end{itemize}
\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X@{}}\toprule ID & Supuesto & Cómo se cierra\\\midrule
S-CR31 & Bajo la rueda, el calado y el chavetero se cuentan con un solo factor de 3.9 & El ensayo de Peterson es sobre un eje de Ø50; se extiende a Ø80 y Ø85. Los de 90 a 125 dan de 3 a 4. El chavetero termina a 5 del collar: Peterson, §5.2.5, da hasta 10\,\% más a torsión y nada a flexión, y el DCR es """ + fm([d for a, d in CHQ if a.startswith('Eje: fatiga') and 'rueda' in a][0], 2) + r"""\\
S-CR49 & La pared se apoya en el diafragma y en la cabecera; no se cuenta la tapa superior & Se verifica con el equilibrio de la pared; el reparto entre diafragma y cabecera sale de la estática\\
S-CR65 & Factor de forma a corte transversal igual al de flexión & Contrastar con el gráfico de corte transversal de Peterson\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep1pt
\item \textbf{Ciclos de fatiga:} $1.2\cdot10^6$ es la extensión al carro del valor del puente (D-CR18), a confirmar.
\item \textbf{Anillo de retención de Ø80:} la compra pide una carga axial admisible de """ + fm(c.Hm, 1) + r"""\,kN o más, con $\nu$ incluido.
\item \textbf{Velocidad:} la vida vale con el variador limitado a 20\,m/min (48\,Hz). A 50\,Hz el carro va a 20.7\,m/min y el DCR del rodamiento del lado del motor sube un 1\,\%.
\item \textbf{Grasa:} falta elegirla y calcular la relación de viscosidad $\kappa$ a """ + fm(n.RPM, 0) + r"""\,rpm. La vida calculada supone lubricación limpia.
\item \textbf{Tolerancia de largo} del casquillo que ajusta el anillo Seeger del rodamiento de la punta: se define en el plano.
\end{itemize}
\section{Referencias}
\begin{enumerate}\itemsep1pt
\item CMAA Specification No. 70, 2015, secciones 4.8, 4.11 y 4.13.
\item ANSI/AISC 360-22, \emph{Specification for Structural Steel Buildings}, capítulos F y J y apéndice 3.
\item ISO 5049-1, cargas y casos de carga.
\item Pilkey y Pilkey, \emph{Peterson's Stress Concentration Factors}, 3.ª ed., 2008: gráficos 3.10, 3.12, 5.1 y 5.2, tabla 5.1.
\item Budynas y Nisbett, \emph{Shigley's Mechanical Engineering Design}, 11.ª ed. SI, 2021: capítulos 3, 6, 7 y 11.
\item NSK, ficha de producto 22216EAE4, 2025.
\item Lentax, catálogo 723, línea KL.
\item IRAM-IAS U 500-503:2012, tabla 1.
\item SKF, catálogos \emph{Rodamientos} y \emph{Sellos}.
\item Parker, catálogo \emph{O-Ring}.
\end{enumerate}
""")
for f_ in ('corte_conjunto', 'plano_eje', 'plano_rueda', 'plano_pared'): TX[:] = [x.replace(f'@@{f_}@@', getattr(esq, f_)()) for x in TX]
FIG.control()
if __name__ == '__main__':
    top = sorted(range(len(CHQ)), key=lambda i: -CHQ[i][1])[:12]; ix = sorted(top)
    po = portada([CHQ[i] for i in ix], ix.index(gob), [('Rige', 'CMAA 70-2015 y AISC 360-22'), ('Cargas', 'RISA V28, pistones, con ISO 5049-1')], 'memorias/testera-carro/rev-1/memoria\\_1.py',
                 'S-CR31 y S-CR65, factores de forma; S-CR49, apoyo de la pared.')
    rc, err, ovf = documento(OUT, 'memoria-rueda-eje-testera-carro', dict(titulo='Rueda, eje y rodamientos de la testera del carro', subtitulo='Carro del redler · conjunto de rueda Ø200, con y sin motorreductor', titulo_corto='Rueda y eje de la testera del carro', rev='2', fecha='30 de diciembre de 2026'), po, ''.join(TX))
    tx_ = OUT / 'memoria-rueda-eje-testera-carro.tex'; tx_.write_text('%% contenido: eje, pieza, fatiga\n' + tx_.read_text().replace('{center}% esq:', '{center}\n% esq:'))
    print('pdflatex', rc, err[:3], 'overfull', ovf, len(CHQ), CHQ[gob])
