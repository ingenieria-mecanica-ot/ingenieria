# NO VIGENTE: esta memoria y su PDF son del montaje anterior; rige numeros.py hasta rehacerla.
"""Memoria en formato C del cabezal de la testera del carro. Números: numeros.py. Uso: python3 calc.py"""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / '_formatoC')); sys.path.insert(0, str(H))
from fc import fm, paso, chequeo, al, portada, documento
import numeros as n
C = {c[0]: c for c in n.CH}
ES = lambda t: t.replace(' · ', ', ').replace('Piston', 'Pistón').replace('IZQUIERDA', 'Izquierda').replace('DERECHA', 'Derecha').replace('CENTRADO', 'Centrado').replace('CENTRO', 'centro').replace('RUEDA', 'Rueda').replace('IZQUIERDO', 'izquierdo').replace('DERECHO', 'derecho')
def est(c):
    f = c[1]
    if c[0].startswith('Cajón'): return f"RISA V15, {n.gC['v'].replace('Piston', 'Pistón')}, {n.gC['comb']}, rueda {n.gC['rueda']}"
    if c[0].startswith('Puerta'): return 'Golpe contra el tope, caso III'
    return f"RISA V22, {ES(f['p'])}, LC {f['lc']}, {f['m']}"
def u(x, un, d=1): return fm(x / 1e3, 2) + r'\,\mathrm{kN\,m}' if un == 'kN·mm' else fm(x, 2 if un == '–' else d) + {'kN': r'\,\mathrm{kN}', 'MPa': r'\,\mathrm{MPa}', 'N/mm': r'\,\mathrm{N/mm}', 'N·mm/mm': r'\,\mathrm{N\,mm/mm}', '–': ''}[un]
def ban(k, t=None): c = C[k]; return chequeo(t or k, est(c), '$' + u(c[2], c[4]) + '$', '$' + u(c[3], c[4]) + '$', c[5])
def fin(k): c = C[k]; return paso('Relación demanda / capacidad y factor de seguridad limpio', al(r"\mathrm{DCR} &= \frac{" + u(c[2], c[4]) + "}{" + u(c[3], c[4]) + r"} = \resultado{" + fm(c[5], 2) + r"}\qquad \mathrm{FS} = " + fm(c[6], 1)), 'FS: resistencia sin reducir dividida por la demanda sin ν')
kN = lambda x, d=1: fm(x, d) + r'\,\mathrm{kN}'; mm = lambda x, d=0: fm(x, d) + r'\,\mathrm{mm}'; kNm = lambda x, d=2: fm(x / 1e3, d) + r'\,\mathrm{kN\,m}'; MP = lambda x, d=0: fm(x, d) + r'\,\mathrm{MPa}'
R, gR = n.gR['R'], n.gR; t = []
fil = ''.join((r'\textbf{' + c[0] + '}' if c is max(n.CH, key=lambda c: c[5]) else c[0]) + f" & ${u(c[2], c[4])}$ & ${u(c[3], c[4])}$ & {fm(c[5], 2)} & {fm(c[6], 1)}\\\\\n" for c in n.CH)
CORTE = r"""\begin{tikzpicture}[x=0.48mm,y=0.48mm,font=\scriptsize]
\begin{scope}[shift={(-750,0)}]
\fill[gray!25] (690,-168.15) rectangle (810,-157.15); \draw (690,-168.15) rectangle (810,-157.15); \draw (746.75,-195) -- (746.75,-168.15) (753.25,-195) -- (753.25,-168.15);
\fill[gray!12] (721.4,-157.15) rectangle (778.6,-100); \draw (721.4,-157.15) rectangle (778.6,-100); \node at (750,-128) {□2¼″};
\fill[gray!35] (697.5,-114) rectangle (717.5,114) (782.5,-114) rectangle (802.5,114); \fill[gray!20] (717.5,-100) rectangle (782.5,100);
\draw (697.5,-114) rectangle (717.5,114) (782.5,-114) rectangle (802.5,114) (717.5,-100) -- (782.5,-100) (717.5,100) -- (782.5,100);
\fill[yellow!45!orange!50] (648,-32.5) rectangle (846.7,32.5) (708.5,-40) rectangle (792.5,40) (792.5,-44) rectangle (797.5,44) (797.5,-37.5) rectangle (816.7,37.5) (846.7,-25) rectangle (930,25);
\draw (648,-32.5) rectangle (846.7,32.5) (708.5,-40) rectangle (792.5,40) (792.5,-44) rectangle (797.5,44) (797.5,-37.5) rectangle (816.7,37.5) (846.7,-25) rectangle (930,25);
\foreach \s in {1,-1}{\begin{scope}[yscale=\s]
\fill[blue!20] (655.5,32.5) rectangle (686.5,60) (816.7,32.5) rectangle (847.7,60); \draw (655.5,32.5) rectangle (686.5,60) (816.7,32.5) rectangle (847.7,60);
\fill[orange!45] (656.6,60) rectangle (670.6,100) (670.6,60) rectangle (686.5,75) (686.5,47.5) rectangle (700.5,75) (640.6,60) rectangle (656.6,100) (832.6,60) rectangle (846.6,100) (816.7,60) rectangle (832.6,75) (802.7,47.5) rectangle (816.7,75) (846.6,60) rectangle (862.6,100);
\draw (656.6,60) rectangle (670.6,100) (670.6,60) rectangle (686.5,75) (686.5,47.5) rectangle (700.5,75) (640.6,60) rectangle (656.6,100) (832.6,60) rectangle (846.6,100) (816.7,60) rectangle (832.6,75) (802.7,47.5) rectangle (816.7,75) (846.6,60) rectangle (862.6,100);\end{scope}}
\fill[green!30!gray!50] (670.6,75) rectangle (683.3,138) (816.7,75) rectangle (832.6,138) (670.6,-105) rectangle (683.3,-75) (816.7,-105) rectangle (832.6,-75) (666,110) rectangle (670.6,138) (832.6,110) rectangle (837.4,138) (662,138) rectangle (842,144.35);
\draw (670.6,75) rectangle (683.3,138) (816.7,75) rectangle (832.6,138) (670.6,-105) rectangle (683.3,-75) (816.7,-105) rectangle (832.6,-75) (666,110) rectangle (670.6,138) (832.6,110) rectangle (837.4,138) (662,138) rectangle (842,144.35);
\draw[dash dot] (640,0) -- (940,0); \draw[red,thick,-stealth] (750,-99) -- (750,-60) node[midway,right] {$N$};
\draw[|<->|] (671,158) -- node[above] {161,2} (832.2,158); \draw[|<->|] (717.5,-215) -- node[below] {65} (782.5,-215);
\draw[|<->|] (620,-100) -- node[left] {Ø200} (620,100); \node[right] at (874,60) {caja, 6 M12}; \draw (873,60) -- (846.6,85); \node[right] at (874,40) {rodamiento 22213}; \draw (873,40) -- (844.5,48);
\node[right] at (850,120) {lateral F-36}; \draw (849,120) -- (828,115); \node[left] at (640,120) {alma 4,8}; \draw (641,120) -- (668,120); \node at (895,0) {Ø50}; \node at (750,0) {Ø80};
\end{scope}\end{tikzpicture}"""
LADO = r"""\begin{tikzpicture}[x=0.17mm,y=0.17mm,font=\scriptsize]
\begin{scope}[shift={(-700,0)}]
\fill[gray!20] (690,-157.15) rectangle (1480,-100); \draw (690,-157.15) rectangle (1480,-100);
\fill[green!30!gray!35] (700,-82) -- (1140,-82) -- (1140,0) arc (180:0:110) -- (1360,-82) -- (1427.6,-82) -- (1427.6,138) -- (700,138) -- cycle; \draw (700,-82) -- (1140,-82) -- (1140,0) arc (180:0:110) -- (1360,-82) -- (1427.6,-82) -- (1427.6,138) -- (700,138) -- cycle;
\draw[dashed] (1072.4,-105) rectangle (1427.6,138); \draw (700,138) rectangle (1440,144.35); \draw (993,144.35) rectangle (1213,172.95); \node at (1103,186) {brida de la diagonal};
\fill[orange!45] (1250,0) circle (100); \draw (1250,0) circle (100) (1250,0) circle (32.5); \foreach \a in {30,90,...,330} \draw (1250,0) ++(\a:88) circle (6);
\fill[orange!25] (780,-179) rectangle (1040,130); \draw (780,-179) rectangle (1040,130); \foreach \x/\y in {830/-45,990/-45,830/85,990/85} \draw (\x,\y) circle (16);
\fill[orange!45] (1440.3,-95) rectangle (1456.2,144.35); \draw (1440.3,-95) rectangle (1456.2,144.35); \node at (910,20) {garra PL 15,9}; \node[right] at (1460,60) {puerta 15,9};
\draw[|<->|] (1103,215) -- node[above] {147} (1250,215); \draw[|<->|] (830,-205) -- node[below] {160} (990,-205); \draw[|<->|] (660,-45) -- node[left] {130} (660,85); \draw[|<->|] (1140,-205) -- node[below] {220} (1360,-205);
\end{scope}\end{tikzpicture}"""
t.append(r"""\section{Objeto y alcance}
Se verifica el cabezal de la testera del carro del redler: el extremo del cajón donde van la rueda, el eje, los rodamientos, el accionamiento, la garra antivuelco y la puerta. El mismo diseño vale para los cuatro extremos; el motorreductor va en los dos de la testera $z = +750$.

Queda fuera la fatiga de los cordones y de las chapas (sección~\ref{sec:sup}). El ala del HEB 120 y la barra del riel tienen memoria propia.
\begin{center}\includegraphics[width=\linewidth]{hoy-propuesta.png}\end{center}
\section{Normas y criterios}
\begin{center}\small\begin{tabularx}{\linewidth}{lX}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Cargas y combinaciones (en RISA, con el factor $\nu$: 1,5; 1,33; 1,2 para los casos I, II y III) y rozamiento rueda--riel, 3.3.4\\
AISC 360-22 & Rige chapas, cordones y bulones: demanda $\times\nu$ contra $\phi R_n$\\
CMAA 70-2015 & Rige rueda (4.13.3), eje (4.11.4) y rodamientos (4.8.2), con las cargas sin $\nu$ porque la norma excluye el impacto. La edición vigente es la 2025 (D-CR24)\\
IRAM-IAS U 500-42 & Chapas F-24 ($F_y$ 235, $F_u$ 360 MPa) y F-36 ($F_y$ 355, $F_u$ 490 MPa)\\
Shigley 11.ª ed.; Peterson 3.ª ed. & Manuales: ajuste a presión y chaveta; factores de concentración de tensiones\\\bottomrule\end{tabularx}\end{center}
\section{Datos de entrada}
\begin{center}""" + CORTE + r"""\\[4pt]{\small Corte por el eje de la rueda (medidas en mm).}\\[10pt]""" + LADO + r"""\\[4pt]{\small Vista lateral desde el lado del motor.}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{lXl}\toprule Pieza & Medida y material & Origen\\\midrule
Rueda & Ø200, garganta 65, pestañas Ø228, dureza 262 BHN & D-CR25\\
Eje & Ø80 en la rueda, Ø75 en el retén, Ø65 en rodamientos, Ø50 en el reductor; SAE 4140 bonificado, $\sigma_u$ 850 MPa & Supuesto S-CR27\\
Rodamientos & 22213, $C$ 221 kN, $C_0$ 230 kN, a 161,2 mm entre centros & Fabricante (NSK)\\
Laterales & 12,7 y 15,9 mm, F-36, agujero Ø150, de $x$ 1072 a 1428 & Diseño\\
Almas y tapa & 4,8 mm y 6,35 mm, F-24; recorte Ø220 en el alma & CAD y diseño\\
Cajas & torneadas Ø200, espiga Ø150, 6 M12 × 45 8.8 en Ø176; tapa de 16 & Diseño\\
Brazo del reductor & chapa 195 × 15,9, F-24; 165 mm del eje al perno M16 & Supuesto S-CR28\\
Motorreductor & Lentax F2T3, 1,5 kW, $i$ 44,23; 101 kg a 266,8 mm del rodamiento & Supuesto S-CR29\\
Garra & chapa 15,9, F-24, 260 mm de ancho, 4 M20 8.8 & Diseño\\
Puerta & chapa 15,9, F-24, luz 133,4 mm entre laterales & Diseño\\\bottomrule\end{tabularx}\end{center}
\section{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{lXll}\toprule Símbolo & Qué es & Unidad & Origen\\\midrule
$N$, $H$ & Carga vertical y lateral de la rueda; $H$ incluye el giro del carro (casos con traslación) & kN & RISA V22\\
$\nu$ & Factor de la combinación & -- & ISO 5049-1\\
$R$ & Reacción en el rodamiento del lado del motor & kN & Cálculo\\
$T$, $F_b$ & Par en la rueda y fuerza en el brazo de reacción & kN m, kN & Cálculo\\
$\phi$ & Factor de resistencia & -- & AISC 360-22\\
$a$, $w$ & Cateto y garganta $0{,}707\,a$ del filete & mm & Diseño\\
$q$ & Fuerza por unidad de largo del cordón & N/mm & Cálculo\\
$F_{EXX}$ & Resistencia del electrodo E70, 480 & MPa & D-94\\
DCR, FS & Demanda sobre capacidad; seguridad sin $\nu$ ni $\phi$ & -- & Cálculo\\\bottomrule\end{tabularx}\end{center}
\section{Resumen de verificaciones}
{\small\begin{longtable}{@{}p{7.4cm}rrcc@{}}\toprule Verificación & Demanda & Capacidad & DCR & FS\\\midrule\endhead
""" + fil + r"""\bottomrule\end{longtable}}
\section{Ficha del cabezal y demanda}
\begin{center}\small\begin{tabularx}{\linewidth}{lXl}\toprule Interfaz & Cómo pasa la fuerza & Fuerza\\\midrule
Rueda -- eje & Chaveta 20 × 12 × 75; ajuste H7/k6 & $N$, $H$, $T$\\
Eje -- cajas & Rodamientos; $H$ entra por uno solo & $R$, $H$\\
Caja -- lateral & $R$ por apoyo de la espiga; $H$ por los M12 & $R$, $H$\\
Lateral -- alma & Cordón sobre el borde del recorte Ø220, concéntrico con la rueda & $R$\\
Alma y tapa -- brida & Corte y flexión del cajón hasta la brida, a 147 mm & $N$, $N\cdot147$\\
Reductor -- alma & Brazo, perno M16, oreja apoyada en el diafragma & $F_b$\\
Garra -- alma & 4 M20 roscados en una placa interior F-36 & tiro\\\bottomrule\end{tabularx}\end{center}
""")
Rn = gR
t.append(paso('Par en la rueda motriz', al(r"T_{placa} &= 9550\,\frac{P}{n}\,i = 9550\cdot\frac{1{,}5}{1420}\cdot44{,}23 = " + fm(n.T_PLACA, 0) + r"\,\mathrm{N\,m}", r"T_{pat} &= \mu\,N\,\frac{D}{2} = 0{,}25\cdot" + kN(gR['N']) + r"\cdot0{,}100\,\mathrm{m} = \resultado{" + kNm(gR['T']) + "}"), 'ISO 5049-1, 3.3.4 (rozamiento 0,25)', 'La rueda no puede pasar más par que el que la hace patinar. Ese tope cubre el arranque y el freno y es el que se usa en las chapas.'))
t.append(paso('Fuerza en el brazo y reacción en el rodamiento', al(r"F_b &= \frac{T_{pat}}{165} = " + kN(gR['fb'], 2), r"R &= \frac{N}{2} + \frac{H\,D/2}{161{,}2} + F_b\left(1+\frac{111{,}8}{161{,}2}\right) + G\left(1+\frac{266{,}8}{161{,}2}\right)", r"R &= " + ' + '.join(fm(x, 1) for x in (gR['N'] / 2, gR['H'] * 100 / n.L, gR['fb'] * (1 + n.X_BRA / n.L), n.G_MOT * (1 + n.X_MOT / n.L))) + r" = \resultado{" + kN(R) + "}"), 'Equilibrio del eje, ' + est(C['Alma: fluencia por corte']), 'Los cuatro términos se suman con el mismo signo, del lado seguro.'))
t.append(r"\section{Chapas, cordones y bulones (AISC 360-22)}" + '\n')
k = 'Lateral: flexión del puente sobre el agujero'
t.append(ban(k) + paso('Momento en el puente', al(r"M &= \frac{R\cdot150}{4} = \resultado{" + kNm(n.M_PU) + "}"), 'Viga apoyada de 150 mm con la carga en el centro', 'Sobre el agujero quedan 63 mm de chapa. Se toma como viga simplemente apoyada, sin contar la caja ni la tapa.')
 + paso('Resistencia', al(r"\phi M_n &= 0{,}9\,F_y\,\frac{t\,h^2}{4} = 0{,}9\cdot355\cdot\frac{12{,}7\cdot63^2}{4} = \resultado{" + kNm(.9 * n.MN_PU) + "}"), 'AISC 360-22 F11.1') + fin(k))
k = 'Lateral: desgarro sobre el agujero'
t.append(ban(k) + paso('Resistencia al desgarro', al(r"\phi R_n &= 0{,}75\cdot1{,}2\,l_c\,t\,F_u = 0{,}75\cdot1{,}2\cdot63\cdot12{,}7\cdot490 = \resultado{" + kN(.75 * n.TOR) + "}"), 'AISC 360-22 J3.11, ec. J3-6c') + fin(k))
k = 'Lateral: aplastamiento de la espiga'
t.append(ban(k) + paso('Resistencia al aplastamiento', al(r"\phi R_n &= 0{,}75\cdot1{,}8\,F_y\,d\,l = 0{,}75\cdot1{,}8\cdot355\cdot150\cdot12{,}5 = \resultado{" + kN(.75 * n.BRG) + "}"), 'AISC 360-22 J7, ec. J7-1') + fin(k))
k = 'Cordón lateral–alma: metal de aporte'
t.append(ban(k, 'Cordón lateral--alma, filete de 5') + paso('Demanda por unidad de largo', al(r"q &= \frac{R}{\pi\cdot220/2} = \resultado{" + u(n.q, 'N/mm') + "}"), 'Solo la media circunferencia superior', 'El cordón sigue el borde del recorte, concéntrico con la rueda: no hay excentricidad en el plano. Los demás bordes también se sueldan y no se cuentan.')
 + paso('Tres resistencias del cordón', al(r"\text{aporte: } 0{,}75\cdot0{,}6\,F_{EXX}\,0{,}707\,a &= " + u(.75 * n.QW, 'N/mm'), r"\text{alma: } 0{,}75\cdot0{,}6\,F_u\,t &= 0{,}75\cdot0{,}6\cdot360\cdot4{,}8 = " + u(.75 * n.QA, 'N/mm'), r"\text{lateral: } 0{,}75\cdot0{,}6\cdot490\cdot12{,}7 &= " + u(.75 * n.QL, 'N/mm')), 'AISC 360-22 J2.4 (tabla J2.5) y J4.2') + fin(k))
k = 'Alma: fluencia por corte'
t.append(ban(k) + paso('Resistencia', al(r"\phi V_n &= 1{,}0\cdot0{,}6\,F_y\,h\,t = 0{,}6\cdot235\cdot220\cdot4{,}8 = \resultado{" + kN(n.VA) + "}"), 'AISC 360-22 J4.2, ec. J4-3', 'Un alma lleva toda la reacción de su rodamiento hasta la brida.') + fin(k))
c = n.gC; k = 'Cajón junto a la rueda: axial y flexión'
t.append(ban(k) + paso('Sección resistente', al(r"A &= " + fm(n.A_S, 0) + r"\,\mathrm{mm^2}\qquad W_v = " + fm(n.W_V / 1e3, 1) + r"\,\mathrm{cm^3}\qquad W_h = " + fm(n.W_H / 1e3, 1) + r"\,\mathrm{cm^3}"), 'Dos almas de 220 × 4,8 y tapa de 180 × 6,35', 'No se cuentan los laterales ni el fondo, que termina antes de la rueda.')
 + paso('Tensión', al(r"\sigma &= \frac{N_x}{A} + \frac{N\cdot0{,}147 + M_1}{W_v} + \frac{M_2}{W_h}", r"\sigma &= " + ' + '.join((fm(c['Nx'] * 1e3 / n.A_S, 1), fm((c['mloc'] + max(c['my'], c['mz'])) * 1e6 / n.W_V, 1), fm(min(c['my'], c['mz']) * 1e6 / n.W_H, 1))) + r" = \resultado{" + MP(c['sig'], 1) + "}"), 'RISA V15: esfuerzos y reacción de la misma combinación', f"$N = {kN(c['N'])}$, $N_x = {kN(c['Nx'])}$, $M_1 = {fm(max(c['my'], c['mz']), 2)}$ y $M_2 = {fm(min(c['my'], c['mz']), 2)}$ kN m. El momento mayor se pone en el eje débil, del lado seguro.")
 + paso('Capacidad', al(r"\phi F_y &= 0{,}9\cdot235 = \resultado{211{,}5\,\mathrm{MPa}}"), 'AISC 360-22 F1, primera fluencia') + fin(k))
k = 'Bulones M12 de la caja: tracción'; b = n.gB
t.append(ban(k) + paso('Tracción por bulón', al(r"T_b &= \frac{H}{6} + \frac{2\,R\cdot7{,}55}{6\cdot88} = \frac{" + fm(b['H'], 1) + r"}{6} + \frac{2\cdot" + fm(b['R'], 1) + r"\cdot7{,}55}{528} = \resultado{" + kN(n.TB, 2) + "}"), 'Equilibrio de la caja', 'La reacción apoya en la espiga; a los bulones les queda la fuerza lateral y el momento de 7,55 mm entre el centro del rodamiento y el de la espiga.')
 + paso('Bulón y rosca en el lateral F-36', al(r"\phi R_{n,b} &= 0{,}75\cdot0{,}75\cdot800\cdot113{,}1 = " + kN(.75 * n.FT), r"\phi R_{n,r} &= 0{,}75\cdot0{,}6\,F_u\cdot0{,}875\,\pi\,d\,L_e = " + kN(.75 * n.BAR) + r"\quad (L_e = d = 12\,\mathrm{mm})"), 'AISC 360-22 J3.7 (tabla J3.2) y J4.2', 'El barrido de la rosca no gobierna.') + fin(k))
k = 'Brazo de reacción: flexión de la chapa'
t.append(ban(k) + paso('Momento y resistencia', al(r"M &= F_b\cdot165 = \resultado{" + kNm(n.M_BR) + "}", r"\phi M_n &= 0{,}9\cdot235\cdot\frac{195\cdot15{,}9^2}{4} = \resultado{" + kNm(.9 * n.MN_BR) + "}"), 'AISC 360-22 F11.1', 'Voladizo entero desde el eje hasta el perno, sin contar la ayuda de la carcasa.') + fin(k))
k = 'Lengüeta del perno: flexión'
t.append(ban(k, 'Perno, lengüeta y oreja del brazo') + paso('Lengüeta de 12,7 y perno M16', al(r"M &= F_b\cdot25 = " + kNm(n.M_LEN, 3) + r"\qquad \phi M_n = 0{,}9\cdot235\cdot\frac{50\cdot12{,}7^2}{4} = " + kNm(.9 * n.MN_LEN, 3), r"\phi R_{n,M16} &= " + kN(.75 * n.FT16) + r" \gg F_b = " + kN(n.FB)), 'AISC 360-22 F11.1 y J3.7')
 + paso('Cordones de la oreja, 2 filetes de 5 × 142', al(r"q &= \sqrt{\left(\frac{F_b}{2h}\right)^2 + \left(\frac{6\,F_b\,e}{2h^2}\right)^2} = " + u(n.q_or, 'N/mm') + r" \le " + u(.75 * n.QW, 'N/mm'), r"2q &= " + u(2 * n.q_or, 'N/mm') + r" \le " + u(.75 * n.QA, 'N/mm') + r"\ \text{(alma)}"), 'AISC 360-22 J2.4 y J4.2; $e$ = 62,6 mm', 'La oreja va alineada con el diafragma del cajón, que toma el momento en su plano.') + fin(k))
g = n.gG; k = 'Garra: flexión de la pierna y del labio'
t.append(ban(k, 'Garra antivuelco y sus bulones') + paso('Momento en la garra', al(r"M &= F\cdot e = " + kN(n.FG, 2) + r"\cdot" + mm(n.E_G, 1) + r" = \resultado{" + kNm(n.M_G, 3) + "}"), 'Tiro de las dos ruedas del mismo riel, sobre una sola garra', 'El labio toma el ala del HEB a 12,5 mm de su borde; el brazo llega al medio de la chapa.')
 + paso('Chapa', al(r"\phi M_n &= 0{,}9\cdot235\cdot\frac{260\cdot15{,}9^2}{4} = \resultado{" + kNm(.9 * n.MN_G) + "}"), 'AISC 360-22 F11.1')
 + paso('Bulones M20, rosca y cordón de la placa interior', al(r"V_b &= " + kN(n.V20, 2) + r",\quad T_b = " + kN(n.T20, 2) + r"\ \Rightarrow\ \text{corte + tracción} = " + fm(n.INT20, 2), r"\phi R_{n,rosca} &= " + kN(.75 * n.BAR20) + r"\qquad q = " + u(n.q_g, 'N/mm') + r" \le " + u(.75 * n.QA, 'N/mm')), 'AISC 360-22 J3.7, J3.8 y J4.2', 'La suma lineal es más severa que la ecuación J3-3a.') + fin(k))
k = 'Puerta de punta: golpe del paragolpe'
t.append(ban(k) + paso('Momento y resistencia', al(r"M &= \frac{F_t\,L}{8} = \frac{31{,}2\cdot133{,}4}{8} = \resultado{" + kNm(n.M_T, 3) + "}", r"\phi M_n &= 0{,}9\cdot235\cdot\frac{56\cdot15{,}9^2}{4} = \resultado{" + kNm(.9 * n.MN_T, 3) + "}"), 'AISC 360-22 F11.1; 26 kN del paragolpe (S-057) por 1,2', 'Solo trabaja la franja de 56 mm que toca el paragolpe, apoyada en los dos laterales.') + fin(k))
t.append(r"\section{Rueda, eje y rodamientos (CMAA 70-2015)}" + '\n')
k = 'Rueda: presión y vida (CMAA 4.13.3, clase F)'
t.append(ban(k) + paso('Carga equivalente', al(r"P_{eq} &= N\,C_s\,S_m = " + kN(n.PN) + r"\cdot" + fm(n.CS, 3) + r"\cdot1{,}45 = \resultado{" + kN(n.PN * n.KW) + "}"), 'CMAA 70-2015 4.13.3; clase F (Supuesto S-CR26)', f"La rueda gira a {fm(n.RPM, 1)} rpm. La carga se toma siempre máxima.")
 + paso('Carga admisible', al(r"P &= D\,W\,K,\quad K = 1300\left(\frac{262}{260}\right)^{0{,}33}", r"P &= 7{,}87\,\mathrm{in}\cdot2{,}01\,\mathrm{in}\cdot" + fm(n.K, 0) + r"\,\mathrm{psi} = \resultado{" + kN(n.P_AD) + "}"), 'CMAA 70-2015 4.13.3; W: barra 57,15 menos dos radios de 3 mm') + fin(k))
o, f = n.FT_['cubo'][1], n.FT_['cubo'][2]; k = 'Eje: fatiga bajo el cubo de la rueda'
t.append(ban(k) + paso('Tensiones nominales con el par de placa', al(r"M &= \frac{N\,161{,}2}{4} + \frac{H\,D}{4} + \frac{M_{mot}}{2} = " + kNm(f['r'][1]), r"\sigma_B &= \frac{32\,M}{\pi\,80^3} = " + MP(o[0], 1) + r"\qquad \tau_T = \frac{16\,T}{\pi\,80^3} = " + MP(o[1], 1)), 'CMAA 70-2015 4.11.4.1')
 + paso('Tensión amplificada', al(r"\sigma_F &= \sqrt{(K_B\,\sigma_B)^2 + 3\,(K_T\,\tau_T)^2} = \resultado{" + MP(n.FT_['cubo'][0], 1) + "}"), 'CMAA 4.11.4.2; $K_B = K_T = 3{,}9$: Peterson, 3.ª ed., 5.5', 'El 3,9 es de ensayos de aro montado a presión con carga a través del aro, en acero aleado de 310 BHN. Supera al del chavetero solo (2,14 y 3,0). Se toma el mayor de los dos (Interpretación S-CR31).')
 + paso('Admisible', al(r"\frac{\sigma_e}{K_c} &= \frac{0{,}36\cdot850\cdot1{,}0}{1{,}25} = \resultado{" + MP(n.SE / 1.25, 1) + "}"), 'CMAA 4.11.1 y 4.11.4.2, clase F')
 + paso('Otras secciones', al(*[r"\text{" + tt + r": } \sigma_F &= " + MP(n.FT_[s][0], 1) + r"\ \Rightarrow\ " + fm(n.FT_[s][0] / 244.8, 2) for s, tt in (('escalon', 'escalón Ø80 a Ø65'), ('hombro', 'hombro Ø75'), ('rodamiento', 'hombro Ø65'), ('punta', 'chavetero Ø50'))]), 'Shigley 11.ª ed., tabla 7-1: 2,7 y 2,2; 2,14 y 3,0', 'Con radio de acuerdo de 1,3 mm en los escalones.') + fin(k))
k = 'Eje: caso extremo, rueda patinando'
t.append(ban(k) + paso('Tensión combinada', al(r"\sigma &= \sqrt{\sigma_B^2 + 3\tau_T^2} = \resultado{" + MP(n.e2[0], 1) + r"}\le\frac{\sigma_u}{5} = 170\,\mathrm{MPa}"), 'CMAA 70-2015 4.11.4.1', 'Todas las combinaciones, incluidos caso III y vuelco, con la rueda patinando. Gobierna la sección ' + {'punta': 'Ø50', 'cubo': 'Ø80', 'rodamiento': 'Ø65', 'hombro': 'Ø75', 'escalon': 'Ø65'}[n.e2[1]] + f". Con el par de placa la relación baja a {fm(C['Eje: estático, par de placa (CMAA 4.11.4.1)'][5], 2)}.") + fin(k))
k = 'Chaveta de la rueda 20 × 12 × 75: aplastamiento'
t.append(ban(k, 'Chaveta de la rueda') + paso('Aplastamiento', al(r"\sigma &= \frac{T_{pat}/(d/2)}{(h/2)\,l} = \frac{" + fm(n.T_PAT / 40 * 1e3, 0) + r"}{6\cdot55} = \resultado{" + MP(n.S_CHR, 1) + r"}\le0{,}5\cdot310\,\mathrm{MPa}"), 'Shigley 11.ª ed., 7-7 y tabla 7-6; límite 0,5 $F_y$ adoptado de CMAA 4.11.5', 'Par sin ν con la rueda patinando. SAE 1045 laminado, $F_y$ 310 MPa (Shigley, tabla A-20). Al largo de 75 se le descuentan las puntas redondas.') + fin(k))
k = 'Chavetas del reductor, dos de 14 × 9: aplastamiento'
t.append(ban(k, 'Chavetas del reductor') + paso('Aplastamiento', al(r"\sigma &= \frac{" + fm(n.F_CH0 * 1e3, 0) + r"}{4{,}5\cdot(51+46{,}5)} = \resultado{" + MP(n.S_CH, 1) + r"}\le155\,\mathrm{MPa}"), 'Shigley 11.ª ed., 7-7; medida del chavetero: Supuesto S-CR32', 'El eje hueco del Lentax apoya en dos bandas de 68 mm; va una chaveta en cada una, de 65 y 60,5 mm.') + fin(k))
k = 'Tapa de la caja: empuje lateral'
t.append(ban(k) + paso('Momento por unidad de largo', al(r"m &= \frac{H}{\pi\cdot120}\cdot28 = " + fm(n.M_TA, 0) + r"\,\mathrm{N\,mm/mm} \le 0{,}9\cdot235\cdot\frac{16^2}{4} = " + fm(.9 * n.MN_TA, 0) + r"\,\mathrm{N\,mm/mm}"), 'AISC 360-22 F11.1', 'El aro del rodamiento empuja la tapa en Ø120 y los bulones la sostienen en Ø176.') + fin(k))
k = 'Rodamiento 22213: vida (CMAA 4.8.2, clase F)'; f = n.gP
t.append(ban(k) + paso('Carga equivalente y capacidad necesaria', al(r"P &= R + 2{,}8\,H \ \text{ó}\ 0{,}67R + 4{,}2H = " + kN(n.PQ), r"C_{nec} &= P\left(\frac{60\,n\,L_h}{10^6}\right)^{0{,}3} = \resultado{" + kN(n.CR) + "}"), 'CMAA 4.8.2: 40 000 h; Fabricante: $Y$ 2,8 y 4,2', f"Reacción {fm(f['r'][0], 1)} kN. La vida con la carga siempre máxima es {fm(n.L10, 0)} h.")
 + paso('Carga estática', al(r"P_0 &= " + kN(n.gP0['R'] + 4.2 * n.gP0['H']) + r" \le C_0 = 230\,\mathrm{kN}"), 'Fabricante; factor 4,2 tomado del lado seguro') + fin(k))
SUP = [('S-CR26', 'Clase de servicio F, la más exigente de la CMAA.'), ('S-CR27', 'Eje de SAE 4140 bonificado con $\\sigma_u$ de 850 MPa, con certificado. Con SAE 1045 no verifica a fatiga.'), ('S-CR28', 'El Lentax F2T3 admite ir colgado del eje, con el brazo tomado de sus patas a 165 mm. A confirmar con el Fabricante.'), ('S-CR29', 'Motorreductor de 101 kg a 266,8 mm del rodamiento.'), ('S-CR30', 'Garganta de la rueda de 65 mm.'), ('S-CR31', 'Factor de fatiga de 3,9 bajo la rueda: el mayor entre el del ajuste y el del chavetero. No hay ensayo de los dos juntos.'), ('S-CR32', 'Chavetero del reductor de 14 × 9 y fijación de la punta del eje. A confirmar con el Fabricante.'), ('S-CR33', 'Ajustes de los asientos y medidas de anillo y retenes. A confirmar con los catálogos.'), ('S-057', 'Fuerza del paragolpe, 26 kN.')]
t.append(r"""\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{lX}\toprule ID & Supuesto\\\midrule
""" + ''.join(f"{a} & {b}\\\\\n" for a, b in SUP) + r"""\bottomrule\end{tabularx}\end{center}
Pendientes:
\begin{itemize}
\item Fatiga de los cordones y de las chapas del cabezal, con los ciclos del carro.
\item La brida de la diagonal conserva sus bulones y su posición; su memoria (UC-03) debe repetirse con la base de 28,6 mm.
\end{itemize}
\section{Propuestas}
\begin{enumerate}
\item Reemplazar los bloques Demag por este cabezal (recomendado).
\item Eje: SAE 4140 bonificado (recomendado). Con SAE 1045 (570 MPa) la fatiga bajo la rueda da DCR """ + fm(n.FT_['cubo'][0] / (.36 * 570 * .75 / 1.25), 2) + r""".
\item Rueda con chaveta y ajuste H7/k6 (recomendado): el eje entra por la pared y la rueda por la punta. La rueda a presión no se puede montar con las paredes cerradas.
\item Puerta de punta de 15,9 mm (recomendado); con 9,5 mm la franja del paragolpe no verifica (DCR """ + fm(n.M_T / (.9 * 235 * 56 * 9.525**2 / 4 / 1e3), 2) + r""").
\end{enumerate}
\section{Revisiones}
Rev. 0 --- 28 de diciembre de 2026 --- Emisión.
""")
gob = max(range(len(n.CH)), key=lambda i: n.CH[i][5])
sel = sorted(sorted(range(len(n.CH)), key=lambda i: -n.CH[i][5])[:12])
if __name__ == '__main__':
    porta = portada([(n.CH[i][0], n.CH[i][5]) for i in sel], sel.index(gob), [('Cargas', 'ISO 5049-1:1994 (RISA V22 y V15)'), ('Resistencias', 'AISC 360-22 y CMAA 70-2015')], 'memorias/testera-carro/rev-0/numeros.py', ', '.join(a for a, _ in SUP) + '. Falta la fatiga de los cordones.')
    print(documento(H, 'memoria-testera-carro', dict(titulo='Cabezal de la testera del carro', subtitulo='Scrapper · carro del redler, rueda Ø200 integrada al cajón', titulo_corto='Cabezal de la testera del carro', rev='0', fecha='28 de diciembre de 2026'), porta, ''.join(t)))
