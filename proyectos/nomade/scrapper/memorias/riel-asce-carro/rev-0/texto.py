"""Texto y esquemas de la memoria del riel ASCE. Los números salen de calc.py. Uso: python3 texto.py"""
from calc import *
from seccion_asce import ancho
MP = lambda x, d=1: "$" + fm(x, d) + r"\,\mathrm{MPa}$"
KN = lambda x, d=1: "$" + fm(x / 1e3, d) + r"\,\mathrm{kN}$"
c_ = lambda f: f"{f['p'].replace(' · ', ', ')}, LC {f['lc']}"
def riel_tikz(p, n=140):
    ys = [p['H'] * i / n for i in range(n + 1)]; d = [(ancho(p, min(max(y, .01), p['H'] - .01)) / 2, y) for y in ys]
    pts = d + [(-x, y) for x, y in reversed(d)]
    return " -- ".join(f"({x:.2f},{y:.2f})" for x, y in pts) + " -- cycle"
HEB = r"\filldraw[fill=gray!15] (-60,-11) rectangle (60,0); \filldraw[fill=gray!15] (-3.25,-45) rectangle (3.25,-11);"
HOY = (r"\begin{scope}" + HEB + r"\filldraw[fill=gray!35] (-28.6,0) rectangle (28.6,57.15); \foreach \s in {1,-1}{\filldraw[fill=gray!60] (\s*34.6,0) rectangle (\s*50.5,15.9);}"
       r"\node at (0,30) {\begin{tabular}{c}barra\\□2¼″\end{tabular}}; \draw[|<->|] (-70,0) -- node[left] {57,2} (-70,57.15); \draw[|<->|] (-60,-52) -- node[below] {120} (60,-52);"
       r"\draw[stealth-] (45,16) -- (62,34) node[above] {tope ⅝″}; \node[font=\bfseries] at (0,132) {HOY}; \end{scope}")
def CL(s):
    q = lambda *a: " -- ".join(f"({s*x:.1f},{y})" for x, y in a) + " -- cycle"
    return (r"\filldraw[fill=red!25] " + q((60, 0), (98.1, 0), (98.1, -12.7), (60, -12.7)) + r"; \fill[black] " + q((57, 0), (63, 0), (60, -5.5)) + r"; \fill[black] " + q((57, -11), (63, -11), (60, -5.5))
            + r"; \filldraw[fill=red!12] " + q((55.2, 0), (86.7, 0), (86.7, 14), (55.2, 14)) + r"; \filldraw[fill=red!12] " + q((38, 13), (44, 17), (82, 17), (82, 26), (42, 26), (36, 20)) + r"; \filldraw[fill=gray!60] " + q((64, 26), (78, 26), (78, 33), (64, 33)) + ";")
PRO = (r"\begin{scope}[xshift=80mm]" + HEB + CL(1) + CL(-1) + r"\filldraw[fill=gray!35] " + riel_tikz(P) + r"; \node[font=\tiny] at (0,82) {ASCE 50};"
       r"\draw[|<->|] (-104,0) -- node[left] {98,4} (-104,98.43); \draw[|<->|] (-98.1,-52) -- node[below] {196,2} (98.1,-52); \draw[|<->|] (-27,102) -- node[above] {54,0} (27,102);"
       r"\draw[stealth-] (73,33) -- (66,56) node[above] {\begin{tabular}{c}clip M12\\soldable\end{tabular}}; \draw[stealth-] (80,-12.7) -- (80,-28) node[below] {aleta 1½″ × ½″}; \node[font=\bfseries] at (0,132) {PROPUESTA}; \end{scope}")
SEC = r"\begin{tikzpicture}[x=0.42mm,y=0.42mm,font=\scriptsize]" + HOY + PRO + r"\end{tikzpicture}"
PLA = r"""\begin{tikzpicture}[x=0.42mm,y=0.42mm,font=\scriptsize]
\fill[gray!12] (-130,-60) rectangle (130,60); \draw (-130,-60) -- (130,-60) (-130,60) -- (130,60);
\fill[gray!35] (-130,-49.2) rectangle (130,49.2); \draw (-130,-49.2) -- (130,-49.2) (-130,49.2) -- (130,49.2); \draw (-130,-27) -- (130,-27) (-130,27) -- (130,27); \node at (-80,0) {ASCE 50};
\foreach \s in {1,-1}{\filldraw[fill=red!25] (-75,\s*60) -- (75,\s*60) -- (36.9,\s*98.1) -- (-36.9,\s*98.1) -- cycle; \draw[line width=1.6pt] (-75,\s*60) -- (75,\s*60);
 \filldraw[fill=red!12] (-20,\s*38) rectangle (20,\s*86.7); \draw (0,\s*70) circle (6);}
\draw[|<->|] (-75,103) -- node[above] {150} (75,103); \draw[|<->|] (140,60) -- node[right] {38,1} (140,98.1); \draw[stealth-] (60,75) -- (95,100) node[right] {45°, puntas amoladas};
\end{tikzpicture}"""
uso = lambda u, g: ("\\textbf{" + fm(u, 2) + "}") if g else fm(u, 2)
GOB = max(range(len(CH)), key=lambda i: CH[i][1])
dem = [(MP(W50['q1'], 2), MP(1.38 * PL_D, 2), 'caso II'), (MP(W50['q2'], 2), MP(PL_D * C1 * C2, 2), 'caso I'), (KN(G_H['H']), KN(CAP_L, 0), c_(G_H)), (MP(s_a), MP(PHI_B), c_(G_T)), (MP(s_f), MP(PHI_B), c_(G_T)),
       (MP(s_c), MP(PHI_B), c_(G_C)), (MP(G_V[0]), MP(PHI_B), c_(G_V[3])), (KN(G_N['N']), KN(R_YP, 0), c_(G_N)), (KN(G_N['N']), KN(R_CP, 0), c_(G_N)), (MP(s_r), MP(PHI_B), c_(G_H)), (MP(s_w), MP(R_W, 0), f"{G_L[1].replace(' · ', ', ')}, LC {G_L[2]}"), (MP(abs(F3[4])), MP(F3[6]), f"caso I, {F3[7]}, $x={fm(F3[2], 0)}$"), (MP(abs(F5[4])), MP(F5[6]), f"caso I, {F5[7]}, $x={fm(F5[2], 0)}$")]
res = "".join(f"{('\\textbf{' + n + '}') if i == GOB else n} & {c} & {d} & {k} & {uso(u, i == GOB)} & {'\\okbox' if u <= 1 else '\\nobox'}\\\\\n" for i, ((n, u), (d, k, c)) in enumerate(zip(CH, dem)))
cmp_ = "".join(f"{k} & {fm(KG[a]['riel'], 1)} & {fm(KG[a]['z'], 1)} & {fm(RU[k]['b'], 1)} & {fm(RU[k]['juego'], 1)} & {fm(RU[k]['u1'], 2)} & {fm(RU[k]['u2'], 2)} & {fm(RU[k]['f2'], 2)} & {fm(B_AS[k], 0) if k in B_AS else '--'}\\\\\n" for k, a in [('□2¼″', 'hoy')] + [(x, x) for x in TAB])
tx = [r"""\section{Objeto, alcance y revisiones}
Se evalúa cambiar la barra maciza □2¼″ que guía las ruedas del carro del redler por un riel ASCE de 50, 55 o 60\,lb/yd, sujeto al HEB 120 del puente con clips de base soldada y tapa abulonada. El riel ASCE figura como posibilidad en la Decisión interna D-TR6; la solución vigente es la barra (D-TR7, D-TR48). Se verifica la rueda sobre cada riel y, para el riel elegido, el clip, su asiento y el HEB.

Fuera del alcance: el tope de fin de carrera y la garra antivuelco del carro sobre el riel nuevo, que se rediseñan si se adopta el cambio (sección~\ref{sec:cambia}).
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 22 dic 2026 & Emisión\\\bottomrule\end{tabular}\end{center}

\section{Resultado}
\begin{itemize}\itemsep1pt
\item \textbf{Riel y rueda:} los tres rieles verifican con la Demag DRS 200 y con la FORVIS. El ASCE 60 no hace falta por resistencia; con la Demag deja solo """ + fm(RU['ASCE 60']['juego'], 1) + r"""\,mm de juego. El ASCE 50 deja """ + fm(W50['juego'], 1) + r"""\,mm.
\item \textbf{Fijación con clip soldable sobre el HEB 120: no verifica.} El clip pide """ + fm(B_AS[RI], 0) + r"""\,mm de asiento y el ala tiene 120: hay que agregar una aleta a cada lado. El filete del clip cae sobre el ala del HEB y la lleva a DCR """ + fm(F5[0], 2) + r""" a fatiga. La punta de la aleta, aun a 45° y amolada, da """ + fm(F3[0], 2) + r""".
\item \textbf{Riel junto a la unión central:} el voladizo de """ + fm(X_J, 0) + r"""\,mm desde el último clip da a flexión lateral DCR """ + fm(s_r / PHI_B, 2) + r""" con la fluencia del F-24 (Supuesto S-061): no verifica. El tramo entre clips, cada """ + fm(S_MAX, 0) + r"""\,mm, da """ + fm(G_H['H'] * S_MAX / 4 / SE['Sy'] / PHI_B, 2) + r""".
\item \textbf{Barra □2¼″ con topes ⅝″:} el mismo control de fatiga del ala da """ + fm(FT[0], 2) + r""" (caso 344, K3) y verifica.
\item \textbf{Conclusión:} se mantiene la barra. Un riel ASCE sobre este HEB necesita una fijación que no suelde sobre el ala (sección~\ref{sec:cambia}).
\end{itemize}
\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}X >{\raggedright\arraybackslash}p{37mm} r r r c@{}}\toprule Verificación (ASCE 50) & Combinación & Demanda & Capacidad & DCR & \\\midrule
""" + res + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize DCR: relación demanda/capacidad; verifica si es $\le1$. LC: número de combinación del Modelo estructural.}

\needspace{12\baselineskip}\section{Esquemas}
\begin{center}""" + SEC + r"""\\{\footnotesize Corte transversal [mm]. En rojo, lo que se agrega. La forma del clip es esquemática.}\\[8pt]""" + PLA + r"""\\{\footnotesize Planta de una estación con sus dos aletas [mm]. Línea gruesa: soldadura a tope de la aleta con el canto del ala.}\end{center}
""", r"""
\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Documento & Uso\\\midrule
FEM 2.131 (1997) & §4-2.4.1: presión de la rueda sobre el riel, carga máxima y desgaste\\
AISC 360-22 & Resistencias: F11, J2.4, J10.2 y J10.3\\
ISO 5049-1:1994 & Cargas y factores $\nu$; fatiga: §7, tablas 18 y 21\\
Tablas Kimes Steel y Harmer Steel & Medidas y peso de los rieles ASCE\\
Fichas de clips: Atlantic Track, Gantrail, Gantrex y voestalpine & Clips soldables: ancho de asiento y carga lateral\\
Catálogo Demag 20872244 & Rueda DRS 200: Ø200, banda de 65\,mm, 10\,t\\
RISA-3D V22 & Fuerzas de rueda y esfuerzos del HEB: variantes Tensores y Pistón, 7 posiciones del carro cada una (20 dic 2026)\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item C-1. En FEM las cargas van sin $\nu$. En AISC se usan ya multiplicadas por $\nu$, como las reporta el Modelo estructural.
\item C-2. El empuje $H$ se aplica en lo alto del hongo y lo toma entero un clip, sin contar el rozamiento del riel con el ala. Incluye el giro del carro (memoria de sujeción de la barra), sumado con el mismo signo.
\item C-3. El riel vuelca sobre el canto de su pie; el clip del lado contrario lo retiene. El tirón de la rueda se carga entero en ese clip.
\item C-4. Las cargas se reparten a 45° en el ala hasta el pie del radio del alma.
\item C-5. El riel trabaja entre clips como tramo simplemente apoyado, con la carga en el medio, y en voladizo hasta la junta central: la eclisa no se cuenta para el momento lateral.
\item C-6. Para el riel se usa la fluencia del F-24, porque su grado no está definido (Supuesto S-061).
\item C-7. La fatiga del ala usa el recorrido de tensión de la misma sección entre las 7 posiciones del carro y las combinaciones de caso I.
\item C-8. Los casos de fatiga con «special quality» se aplican con inspección visual (Decisión interna D-TR41).
\item C-10. La tensión en el borde de cada soldadura se obtiene del esfuerzo de la estación más cercana del Modelo estructural y del corte que reporta en ella ($dM/dx=-V$), sin pasar por la rueda.
\item C-11. El filete del clip sobre el ala es el caso 444 (parte plana con filete, K4). La unión de la aleta, a tope y con puntas a 45°, se asimila al caso 341 (K3), cuyo texto habla de filete (Interpretación).
\item C-12. La curva de la tabla 21 está leída del gráfico: un DCR a menos de 2\,\% de 1 no se distingue del límite.
\item C-9. El canto del hongo es de 5/16″ en el catálogo Harmer y de 5/32″ en el plano del riel. Se usa el mayor, que deja menos ancho útil.
\end{itemize}

\section{Nomenclatura y datos}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$h_r$, $b_r$ & Alto y ancho del pie del ASCE 50 & """ + fm(HR, 2) + r"""\,mm & Tabla del riel\\
$l$ & Ancho del hongo del ASCE 50 & """ + fm(P['HW'], 2) + r"""\,mm & Tabla del riel\\
$r$ & Radio del canto del hongo & """ + fm(R_MAX, 2) + r"""\,mm & Harmer, 5/16″ (C-9)\\
$S_y$ & Módulo lateral del ASCE 50 & """ + fm(SE['Sy'] / 1e3, 1) + r"""\,cm³ & Cálculo con las cotas (seccion\_asce.py)\\
$b_f$, $t_f$, $t_w$ & Ala y alma del HEB 120 & 120 / 11 / 6,5\,mm & CAD\\
$k$ & Cara del ala al pie del radio & """ + fm(K_D, 0) + r"""\,mm & CAD\\
$L_a$ & Largo de la aleta contra el ala & """ + fm(LA, 0) + r"""\,mm & Diseño\\
$A$, $W_z$, $W_y$ & Área y módulos del HEB 120 & 32,8\,cm²; 139,6 y 52,8\,cm³ & Modelo estructural\\
$s$ & Mayor distancia entre clips & """ + fm(S_MAX, 0) + r"""\,mm & Diseño\\
$b$ & Ancho útil del riel & """ + fm(W50['b'], 1) + r"""\,mm & FEM 4-2.4.1.2\\
$D$ & Diámetro de la rueda & 200\,mm & Fabricante\\
$p_L$ & Presión límite, rueda Demag / FORVIS & 5,6 / 7,2\,MPa & FEM T.4-2.4.1.3\\
$C_1$, $C_2$ & Coeficientes de velocidad y de horas & """ + fm(C1, 2) + " / " + fm(C2, 2) + r""" & FEM T.4-2.4.1.4 y .5\\
$P_{mean}$ & Carga media de la rueda, sin $\nu$ & kN & Modelo estructural\\
$N$, $H$ & Carga vertical (positiva aprieta) y empuje lateral de una rueda & kN & Modelo estructural\\
$T$ & Tirón en el clip por el vuelco del riel & kN & Cálculo\\
$F_y$, $F_{EXX}$ & Fluencia del F-24 y resistencia del electrodo & 235 / 480\,MPa & Norma; Decisión interna\\\bottomrule\end{tabularx}\end{center}
""", r"""
\section{Comparación de rieles}
\begin{center}\small\begin{tabular}{@{}lrrrrrrrr@{}}\toprule
Riel & Peso & Alto & $b$ & Juego & Carga & Desgaste & Desgaste & Asiento del\\
 & [kg/m] & [mm] & [mm] & [mm] & Demag & Demag & FORVIS & clip [mm]\\\midrule
""" + cmp_ + r"""\bottomrule\end{tabular}\end{center}
{\footnotesize Carga y desgaste: DCR. Juego: 65\,mm de banda menos el hongo, total de los dos lados. Con el canto de 5/32″ del plano del riel el desgaste Demag baja a """ + ", ".join(f"{fm(RUm[k]['u2'], 2)} ({k})" for k in TAB) + r""".}

El catálogo de Demag no publica un juego lateral mínimo. El ASCE 55 deja el mismo juego que la barra; el 50 lo aumenta; el 60 lo reduce a """ + fm(RU['ASCE 60']['juego'], 1) + r"""\,mm, que deben absorber la tolerancia de trocha y la de rectitud del riel. La confirmación queda pendiente con Demag (Supuesto S-060).

\subsection*{Ancho de asiento que pide cada clip}
\begin{center}\small\begin{tabular}{@{}lrrrrr@{}}\toprule
Clip & Suma sobre el pie & ASCE 50 & ASCE 55 & ASCE 60 & Carga lateral\\
 & [mm] & [mm] & [mm] & [mm] & [kN]\\\midrule
""" + "".join(f"{n} & {fm(d, 1)} & " + " & ".join(fm(TAB[k]['B'] + d, 0) for k in ('ASCE 50', 'ASCE 55', 'ASCE 60')) + f" & {q}\\\\\n" for n, d, q in (('Atlantic Track X1-12-H (M12)', 75, 65), ('Gantrail 1112/10 (M12)', 76, 65), ('Gantrex RailLok W10', 88.9, 67), ('voestalpine VA K16 (M16)', 122, 140), ('voestalpine VA 105 (M16)', 118, 120), ('voestalpine VA 206 (2 M20)', 140, 300), ('voestalpine VA 205 (M16)', 180, 165))) + r"""\bottomrule\end{tabular}\end{center}
El ala del HEB 120 tiene 120\,mm: ningún clip apoya entero. El cálculo sigue con el de menor asiento.

\section{Demanda}
""" + paso('Empuje lateral con el giro del carro', al(r"H=|V_Z|+\nu\,H_g", r"H=" + fm((G_H['H'] - G_H['hg']) / 1e3, 2) + "+" + fm(G_H['nu'], 2) + r"\cdot" + fm(G_H['hg'] / G_H['nu'] / 1e3, 2) + r"=\boxed{" + fm(G_H['H'] / 1e3, 2) + r"\,\mathrm{kN}}"), 'Modelo estructural; giro $H_g$: memoria de sujeción de la barra (Decisión interna D-TR22)', c_(G_H)) + paso('Carga media de la rueda', al(r"P_{mean}=\frac{P_{min}+2P_{max}}{3}", r"P_{mean,I}=\frac{" + fm(PI[1], 1) + r"+2\cdot" + fm(PI[2], 1) + r"}{3}=\boxed{" + fm(PI[0], 1) + r"\,\mathrm{kN}}", r"P_{mean,II}=\frac{" + fm(PII[1], 1) + r"+2\cdot" + fm(PII[2], 1) + r"}{3}=\boxed{" + fm(PII[0], 1) + r"\,\mathrm{kN}}"), 'FEM 4-2.4.1.1', f"Rueda {RUEDA[PI[3]]}. Mínimo y máximo de la rueda en el caso, sin $\\nu$.")
 + paso('Vuelco del riel', al(r"T=\frac{H\,h_r-N\,b_r/2}{b_r}", r"T=\frac{" + fm(G_T['H'] / 1e3, 2) + r"\cdot" + fm(HR, 1) + ("+" if G_T['N'] < 0 else "-") + fm(abs(G_T['N']) / 1e3, 2) + r"\cdot" + fm(BR / 2, 1) + "}{" + fm(BR, 1) + r"}=\boxed{" + fm(G_T['T'] / 1e3, 1) + r"\,\mathrm{kN}}"), 'Equilibrio; C-2, C-3', f"Peor combinación: {c_(G_T)} (accidental). En el caso I el mayor tirón es {fm(T_I / 1e3, 2)} kN: despreciable para la fatiga del clip.")
 + r"""
\needspace{20\baselineskip}\section{Verificaciones del ASCE 50}
""" + chequeo(CH[0][0], RUEDA[PII[3]] + ', caso II', dem[0][0], dem[0][1], CH[0][1]) + paso('Presión y límite', al(r"b=l-\tfrac43 r=" + fm(P['HW'], 2) + r"-\tfrac43\cdot" + fm(R_MAX, 2) + "=" + fm(W50['b'], 1) + r"\,\mathrm{mm}", r"q=\frac{P_{mean,II}}{b\,D}=\boxed{" + fm(W50['q1'], 2) + r"\,\mathrm{MPa}}\le1{,}38\,p_L=" + fm(1.38 * PL_D, 2)), 'FEM 4-2.4.1, ec. (1)', 'Hongo convexo.')
 + chequeo(CH[1][0], RUEDA[PI[3]] + ', caso I', dem[1][0], dem[1][1], CH[1][1]) + paso('Presión y límite', al(r"q=\frac{P_{mean,I}}{b\,D}=\boxed{" + fm(W50['q2'], 2) + r"\,\mathrm{MPa}}\le p_L\,C_1\,C_2=" + fm(PL_D * C1 * C2, 2)), 'FEM 4-2.4.1, ec. (2)', f"{fm(T_C, 0)}\\,h de traslación en la vida, clase {clase(T_C)} (Decisión interna D-TR9), 20\\,m/min.")
 + chequeo(CH[2][0], c_(G_H), dem[2][0], dem[2][1], CH[2][1]) + paso('Empuje sobre un clip', al(r"H_{max}=\boxed{" + fm(G_H['H'] / 1e3, 2) + r"\,\mathrm{kN}}\le65\,\mathrm{kN}"), 'Fabricante', 'La soldadura de la base sigue la ficha del clip adoptado. El tirón admisible no figura en las fichas (Supuesto S-062).')
 + chequeo(CH[3][0], c_(G_T), dem[3][0], dem[3][1], CH[3][1]) + paso('Flexión y corte directo en la unión', al(r"\sigma=\frac{T\,e_a+H\,e_h}{L_a t_f^2/6}+\frac{H}{L_a t_f}", r"\sigma=\frac{" + fm(G_T['T'], 0) + r"\cdot" + fm(XT - BF / 2, 1) + "+" + fm(G_T['H'], 0) + r"\cdot" + fm(E_H, 1) + "}{" + fm(S_A, 0) + r"}+\frac{" + fm(G_T['H'], 0) + "}{" + fm(LA * TF, 0) + r"}=\boxed{" + fm(s_a, 1) + r"\,\mathrm{MPa}}\le0{,}9F_y"), 'AISC J2.4 y F11', '$e_a$: del canto del ala al borde exterior del clip. $e_h$: del medio del ala a lo alto del pie del riel. Tope de penetración completa: gobierna el metal base. Se suman tirón y empuje en el mismo clip (lado seguro).')
 + chequeo(CH[4][0], c_(G_T), dem[4][0], dem[4][1], CH[4][1]) + paso('Flexión local del ala', al(r"b_e=L_a+2\,e_1=" + fm(B_F, 0) + r"\,\mathrm{mm}", r"\sigma=\frac{T\,e_f}{b_e t_f^2/6}=\frac{" + fm(G_T['T'], 0) + r"\cdot" + fm(XT - XR, 1) + "}{" + fm(B_F * TF**2 / 6, 0) + r"}=\boxed{" + fm(s_f, 1) + r"\,\mathrm{MPa}}\le0{,}9F_y"), 'AISC F11; C-4', '$e_1=' + fm(BF / 2 - XR, 1) + '$\\,mm: del canto del ala al pie del radio. $e_f=' + fm(XT - XR, 1) + '$\\,mm: del borde del clip al pie del radio. Momento elástico.')
 + chequeo(CH[5][0], c_(G_C), dem[5][0], dem[5][1], CH[5][1]) + paso('Flexión local del ala', al(r"b_e=2h_r+2\,(b_r/2-x_r)=" + fm(B_C, 0) + r"\,\mathrm{mm}", r"\sigma=\frac{(N+T)(b_r/2-x_r)}{b_e t_f^2/6}=\boxed{" + fm(s_c, 1) + r"\,\mathrm{MPa}}\le0{,}9F_y"), 'AISC F11; C-4', '$x_r=' + fm(XR, 2) + '$\\,mm: del eje del alma al pie del radio. El riel reparte la rueda a 45° en su alto.')
 + chequeo(CH[6][0], c_(G_V[3]), dem[6][0], dem[6][1], CH[6][1]) + paso('Tensión combinada en el pie del radio', al(r"\sigma_e=\sqrt{\sigma_x^2-\sigma_x\sigma_t+\sigma_t^2}=\sqrt{(" + fm(G_V[1], 1) + r")^2-(" + fm(G_V[1], 1) + r")(" + fm(G_V[2], 1) + r")+(" + fm(G_V[2], 1) + r")^2}", r"\sigma_e=\boxed{" + fm(G_V[0], 1) + r"\,\mathrm{MPa}}\le0{,}9F_y"), 'Von Mises; AISC F11', '$\\sigma_t$: flexión transversal del ala. $\\sigma_x$: tensión a lo largo del HEB en la rueda, misma combinación. Peor signo.')
 + chequeo(CH[7][0], c_(G_N), dem[7][0], dem[7][1], CH[7][1]) + paso('Fluencia local del alma', al(r"\phi R_n=1{,}0\,F_y t_w(2{,}5k+l_b)=235\cdot6{,}5\cdot2{,}5\cdot" + fm(K_D, 0) + r"=\boxed{" + fm(R_YP / 1e3, 1) + r"\,\mathrm{kN}}"), 'AISC ec. J10-3', 'Rueda junto a la junta central o a la punta del HEB, con $l_b=0$. Lejos de las puntas la capacidad es el doble (J10-2).')
 + chequeo(CH[8][0], c_(G_N), dem[8][0], dem[8][1], CH[8][1]) + paso('Aplastamiento del alma', al(r"\phi R_n=0{,}75\cdot0{,}40\,t_w^2\sqrt{\frac{E F_y t_f}{t_w}}=\boxed{" + fm(R_CP / 1e3, 1) + r"\,\mathrm{kN}}"), 'AISC ec. J10-5a', 'Junto a la punta, con $l_b=0$ y $Q_f=1$.')
 + chequeo(CH[9][0], c_(G_H), dem[9][0], dem[9][1], CH[9][1]) + paso('Flexión lateral del riel', al(r"M=\max\left(\tfrac{H\,s}{4};\ H\,c\right)=\max\left(" + fm(G_H['H'] * S_MAX / 4e6, 2) + r";\ " + fm(G_H['H'] * X_J / 1e6, 2) + r"\right)\,\mathrm{kN\,m}", r"\sigma=\frac{M}{S_y}=\frac{" + fm(M_R, 0) + "}{" + fm(SE['Sy'], 0) + r"}=\boxed{" + fm(s_r, 1) + r"\,\mathrm{MPa}}\le0{,}9F_y"), 'C-5, C-6', f'$c={fm(X_J, 0)}$\\,mm: del primer clip a la junta central.')
 + chequeo(CH[10][0], dem[10][2], dem[10][0], dem[10][1], CH[10][1]) + paso('Retén contra el corrimiento a lo largo', al(r"\tau=\sqrt{\left(\frac{F_L}{2\,l\,a}\right)^2+\left(\frac{F_L\,y}{(t+a)\,l\,a}\right)^2}", r"\tau=\boxed{" + fm(s_w, 1) + r"\,\mathrm{MPa}}\le0{,}75\cdot0{,}6\,F_{EXX}"), 'AISC J2.4', f"El clip deja correr el riel a lo largo. En la punta de cada riel se suelda al ala una planchuela de ¾″ ($t$) y {fm(LR, 0)}\\,mm de ancho ($l$), con filete 6 en las dos caras ($a=0{{,}}707\\cdot6$). Toma la fuerza de las dos ruedas del riel, $F_L={fm(G_L[0] / 1e3, 1)}$\\,kN, a $y=20$\\,mm del ala. No se suelda al riel.")
 + chequeo(CH[11][0], dem[11][2], dem[11][0], dem[11][1], CH[11][1]) + paso('Recorrido de tensión en el canto del ala', al(r"\sigma=\frac{N_x}{A}+\frac{M_z}{W_z}+\frac{M_y}{W_y}", r"\sigma_{max}=\boxed{" + fm(F3[4], 1) + r"\,\mathrm{MPa}},\quad\kappa=\frac{\sigma_{min}}{\sigma_{max}}=" + fm(F3[5], 2), r"\sigma_D(K_3)=" + fm(F3[6], 1) + r"\,\mathrm{MPa},\qquad\sigma_D(K_4)=" + fm(F4[6], 1) + r"\,\mathrm{MPa}"), 'ISO 5049-1 t.18 y t.21, clase C', f"Barra {F3[1]}, riel $z=+750$, en la punta de la aleta (C-10), caso I sin $\\nu$; negativo es compresión. Con puntas a 45° y amoladas, caso 341 (K3). Con puntas rectas, caso 441 (K4): DCR {fm(F4[0], 2)}.")
 + chequeo(CH[12][0], dem[12][2], dem[12][0], dem[12][1], CH[12][1]) + paso('Tensión en el ala bajo el filete del clip', al(r"\sigma_{max}=\boxed{" + fm(F5[4], 1) + r"\,\mathrm{MPa}},\quad\kappa=" + fm(F5[5], 2), r"\sigma_D(K_4)=" + fm(F5[6], 1) + r"\,\mathrm{MPa}"), 'ISO 5049-1 t.18, caso 444; t.21, clase C; C-11', f"El filete interior del clip queda sobre el ala. No verifica en {N5} de las {4 * len(POS)} estaciones de clips. Aun con calidad K3 daría {fm(F6[0], 2)}, sin margen.") + r"""
\section{Disposición}
\begin{itemize}\itemsep0pt
\item """ + f"{len(POS)} pares de clips por media vía de 10\\,800\\,mm: {N_CL} clips y {N_CL} aletas en total." + r"""
\item Eje de cada par, desde la junta central [mm]: """ + "; ".join(fm(x, 1) for x in POS) + r""". Paso de 1025 entre 631,5 y 9856,5.
\item Las aletas quedan a más de 20\,mm de las chapas de cierre del canto del HEB (CAD, 16 dic 2026).
\item Soldadura de la aleta: tope en doble V con el canto del ala. La cara de arriba se amola al ras, porque el clip apoya encima.
\item El clip apoya sobre el ala y la aleta, con """ + fm((B_TOT - B_AS[RI]) / 2, 1) + r"""\,mm por lado para su filete.
\item Los largos de riel de catálogo son 33 y 40 pies en el ASCE 60. En el ASCE 50 y el 55 la tabla no da largo estándar. Una media vía de 10,8\,m pide riel de 40 pies o una junta con eclisas.
\end{itemize}

\section{Comparación con la barra y consecuencias}\label{sec:cambia}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X@{}}\toprule & Barra □2¼″ & ASCE 50 con clip\\\midrule
Fatiga del ala del HEB & """ + fm(FT[0], 2) + r""", extremo del tope ⅝″ (caso 344, K3) & """ + fm(F5[0], 2) + r""", filete del clip (caso 444, K4)\\
Fijación & 64 topes ⅝″ con doble bisel, 12 tope-grapas & """ + f"{N_CL} aletas y {N_CL} clips comprados" + r"""\\
Agujeros en el riel & 36, Ø para M12, a través del macizo & solo los de la eclisa\\
Peso del riel (43,2\,m) & """ + fm(25.64 * L_T, 0) + r"""\,kg & """ + fm(P['kgm'] * L_T, 0) + r"""\,kg, más """ + fm(KG_AL, 0) + r"""\,kg de aletas y clips\\
Cambio del riel gastado & abulonado, entre topes soldados & se aflojan los clips\\
Altura de rodadura & 57\,mm & """ + fm(HR, 0) + r"""\,mm (+""" + fm(HR - 57.15, 0) + r""")\\
Empuje sobre el eje del HEB & """ + fm(BZ_H, 0) + r"""\,mm & """ + fm(BZ_N, 0) + r"""\,mm; el Modelo estructural usa """ + fm(BZ_R, 0) + r"""\\\bottomrule\end{tabularx}\end{center}
Para usar un riel ASCE sobre este HEB, la fijación no debe soldar sobre el ala. La opción a desarrollar es una brida abulonada: una planchuela arriba, que pisa el pie del riel, y otra abajo, que toma el ala, con los bulones por fuera del canto. No suelda ni agujerea el HEB, pero ocupa el lugar de la garra. En ese caso, además:
\begin{itemize}\itemsep0pt
\item \textbf{Retén de la punta:} ocupa 31\,mm con sus filetes y no entra en la luz actual entre la barra y el tope (12\,mm).
\item \textbf{Sin verificar:} la flexión transversal del alma del riel por el empuje en el hongo y la torsión del riel entre clips. La tensión longitudinal del HEB es la del Modelo estructural y no incluye el giro del carro. El rediseño tendría que cubrirlas; la fijación ya no verifica a fatiga sin ellas.
\item \textbf{Modelo estructural:} el empuje de la rueda sube de 100 a """ + fm(BZ_N, 0) + r"""\,mm sobre el eje del HEB. Aumenta su torsión en la misma proporción y suma tensión de alabeo, no incluida en esta memoria. Requiere una corrida nueva.
\item \textbf{Garra del carro:} las aletas ocupan el lugar bajo el ala donde engancha. Pasa a tomar el hongo del riel, con """ + fm((P['HW'] - P['W']) / 2, 1) + r"""\,mm de vuelo por lado. El tiro máximo de una rueda es """ + fm(-min(f['N'] for f in filas) / 1e3, 1) + r"""\,kN.
\item \textbf{Tope de fin de carrera del carro:} sube """ + fm(HR - 57.15, 0) + r"""\,mm el punto de choque y debe recalcularse.
\item \textbf{Regulación de altura del redler:} absorbe la subida o se baja el carro.
\end{itemize}

\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X@{}}\toprule ID & Dato & Valor adoptado\\\midrule
S-060 & Juego mínimo de la rueda Demag de banda 65 & Se acepta un juego igual o mayor al de la barra (7,9\,mm)\\
S-061 & Grado y fluencia del riel ASCE & $F_y\ge235$\,MPa. Falta el certificado del proveedor\\
S-062 & Tirón admisible del clip M12 & $\ge""" + fm(G_T['T'] / 1e3, 1) + r"""$\,kN por clip. Las fichas no lo dan\\\bottomrule\end{tabularx}\end{center}
"""]
ports = portada([(n, u) for n, u in CH], GOB, [('Cargas', 'RISA-3D V22, Tensores y Pistón'), ('Normas', 'FEM 2.131; AISC 360-22; ISO 5049-1 (fatiga)')], 'memorias/riel-asce-carro/rev-0/calc.py', 'S-060 (juego de la rueda), S-061 (grado del riel), S-062 (tirón del clip).')
rc, err, ovf = documento(HERE, 'memoria-riel-asce-carro', dict(titulo='Riel ASCE con clip soldable para el carro', subtitulo='Scrapper · reemplazo de la barra □2¼″ sobre el HEB 120', titulo_corto='Riel ASCE del carro', rev='0', fecha='22 de diciembre de 2026', clave=''), ports, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf)
