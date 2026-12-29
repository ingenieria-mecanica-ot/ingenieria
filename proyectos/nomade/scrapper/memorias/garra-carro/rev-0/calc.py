"""Memoria de la garra antivuelco del carro del redler: gancho de PL ½" con patín de 150 mm bajo el ala superior del
HEB 120. Formato C (D-89). Tiro = tracción de los vínculos de rueda M508-M511 de RISA V26, con la punta
del redler sin apoyar (D-CR7). Resistencias AISC 360-22 (D-98); ISO §5.3 de control. La aritmética es la de
memorias/antivuelco/garra_carro_v26.py. La fijación a la testera queda fuera (testera sin diseñar). Uso: python3 calc.py"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC')); sys.path.insert(0, str(HERE.parents[1] / 'antivuelco'))
from fc import fm, paso, chequeo, al, portada, documento
import garra_carro_v26 as G
P = G.propuesta(); A = P['ala']
FY_A, FY_G, PHI = 235.0, 235.0, 0.90            # F-24, e <= 16 (IRAM-IAS U 500-503 t.1); AISC F1/F11
F_A, F_M, NU_A, NU_M = A['F'] * 1e3, P['F'] * 1e3, G.NU[A['g']], P['nu']
E_F, L_EF, E_L, E_P, T, LP, TF = A['e_f'], A['L_eff'], P['e_l'], P['e_p'], G.T_PL, G.LP, G.TF
POS_M, B_M, LC_M = P['pos'], P['b'], P['lc']
ES = lambda t: t.replace(' · ', ', ').replace('Piston', 'Pistón')
C_A, C_M = f"{ES(A['pos'])}, LC {A['lc']}", f"{ES(POS_M)}, LC {LC_M}"
S_YM = 6 * F_M * E_F / (L_EF * TF**2)             # flexión local AISC con el tiro máximo (su combinación peor)
S_Y, S_X, S_CP, S_L, S_P = A['sy'], A['sx'], A['scp'], P['labio'], P['pierna']
CH = [('Ala del HEB, flexión local bajo el patín (AISC F11)', S_YM / (PHI * FY_A), C_M, S_YM, PHI * FY_A, FY_A * NU_M / S_YM),
      ('Ala del HEB, tensión de comparación (ISO §5.3, control)', S_CP / FY_A, C_A, S_CP, FY_A, FY_A * NU_A / S_CP),
      ('Labio de la garra, flexión (AISC F11)', S_L / (PHI * FY_G), C_M, S_L, PHI * FY_G, FY_G * NU_M / S_L),
      ('Pierna de la garra, tracción y flexión (AISC F11)', S_P / (PHI * FY_G), C_M, S_P, PHI * FY_G, FY_G * NU_M / S_P)]
GOB = max(range(len(CH)), key=lambda i: CH[i][1])
assert all(c[1] < 1 for c in CH) and P['luz_bulones'] > 0 and P['luz_punta'] > 0
MPa = lambda x, d=1: fm(x, d) + r"\,\mathrm{MPa}"
MPt = lambda x, d=1: "$" + MPa(x, d) + "$"
kN = lambda x: fm(x / 1e3, 1) + r"\,\mathrm{kN}"
fil = "".join(("\\textbf{" + n + "}" if i == GOB else n) + " & " + c + " & " + MPt(d) + " & " + MPt(cp, 0) + " & "
              + (("\\textbf{" + fm(u, 2) + "}") if i == GOB else fm(u, 2)) + " & " + fm(fs, 1) + " & \\okbox\\\\\n"
              for i, (n, u, c, d, cp, fs) in enumerate(CH))
CORTE = r"""\begin{tikzpicture}[x=0.55mm,y=0.55mm,font=\scriptsize]
\fill[gray!25] (-60,-11) rectangle (60,0); \draw (-60,-11) rectangle (60,0);
\fill[gray!25] (-3.25,-70) rectangle (3.25,-11); \draw (-3.25,-70) -- (-3.25,-11) (3.25,-11) -- (3.25,-70);
\fill[gray!10] (-28.6,0) rectangle (28.6,57.2); \draw (-28.6,0) rectangle (28.6,57.2); \node at (0,28) {barra □2¼″};
\fill[green!30!gray!40] (35,-28.7) -- (91.4,-28.7) -- (91.4,60) -- (78.7,60) -- (78.7,-16) -- (35,-16) -- cycle;
\draw (78.7,60) -- (78.7,-16) -- (35,-16) -- (35,-28.7) -- (91.4,-28.7) -- (91.4,60);
\draw[red,thick,-stealth] (49.5,-16) -- (49.5,-2) node[midway,left] {$F$};
\draw[|<->|] (15.25,-76) -- node[below] {$e_f=""" + fm(E_F, 1) + r"""$} (49.5,-76);
\draw[|<->|] (49.5,-48) -- node[below] {$e_l=""" + fm(E_L, 1) + r"""$} (82.6,-48);
\draw[|<->|] (98,-28.7) -- node[right] {$t=12{,}7$} (98,-16);
\draw[|<->|] (-66,-11) -- node[left] {$t_f=11$} (-66,0);
\node[right] at (91.4,30) {pierna, a la testera}; \node[below] at (60,-52) {labio con patín}; \node[left] at (-10,-45) {HEB 120};
\end{tikzpicture}"""
tx = [r"""\section{Objeto, alcance y revisiones}
Se verifica la garra antivuelco del carro del redler y el ala superior del HEB 120 del puente donde la garra engancha. La garra impide que las ruedas de un riel se levanten en las combinaciones de vuelco.

Fuera del alcance: la fijación de la garra a la testera del carro y la testera misma, que no tienen diseño; la fatiga (C-2).
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 22 dic 2026 & Emisión\\
1 & 28 dic 2026 & Emisión con cargas RISA V26\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Rige las cargas: combinaciones tal como las reporta RISA V26, ya multiplicadas por $\nu$ (Decisión interna D-65); §5.3, tensión de comparación, de control\\
AISC 360-22 & Resistencia: F11 (flexión de chapas) y tabla J2.5 (soldadura de penetración completa: gobierna el metal base) (Decisión interna D-98)\\
IRAM-IAS U 500-503 & F-24: ala del HEB y chapa de ½″ ($e\le16$)\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item C-1. Tiro: la tracción del vínculo de cada rueda en el Modelo estructural, por combinación. La punta del redler no apoya sobre la pila (Decisión interna D-CR7). El empuje lateral lo toma la pestaña de la rueda: la luz vertical de la garra debe ser menor que el alto de la pestaña, para que no salga de la barra.
\item C-2. En los casos I y II ninguna rueda se levanta: la garra no trabaja en servicio y no se verifica a fatiga.
\item C-3. Una sola garra toma el tiro de las dos ruedas de su riel, en la misma combinación. No hace falta igualar el juego entre garras.
\item C-4. El tiro entra al ala en el centro del contacto, con el carro corrido hacia afuera, y se reparte a 45° hasta el pie del radio del alma (Decisión interna D-TR23).
\item C-5. La tensión longitudinal del HEB en la sección de la garra se toma del Modelo estructural, en la misma combinación, interpolada entre las estaciones del reporte.
\end{itemize}

\section{Datos de entrada}
\begin{center}""" + CORTE + r"""\\[2pt]{\footnotesize Corte transversal en la garra (mm). Geometría esquemática de la garra y de la testera: el carro no tiene CAD (Supuesto S-042).}\end{center}

\section{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$F$ & Tiro de las dos ruedas de un riel, sobre una garra, con $\nu$ & kN & Modelo estructural\\
$L_p$ & Largo del patín & """ + fm(LP, 0) + r"""\,mm & Supuesto S-042\\
$t$ & Espesor de la chapa de la garra (½″) & """ + fm(T, 1) + r"""\,mm & Supuesto S-042\\
$t_f$ & Espesor del ala del HEB 120 & """ + fm(TF, 0) + r"""\,mm & CAD (STEP 10.03)\\
$e_f$ & Brazo del tiro hasta el pie del radio del alma & """ + fm(E_F, 1) + r"""\,mm & CAD y C-4\\
$L_{ef}$ & Largo de ala que colabora, $L_p+2e_f$ & """ + fm(L_EF, 0) + r"""\,mm & C-4\\
$e_l$ & Brazo del tiro hasta la cara de la pierna & """ + fm(E_L, 1) + r"""\,mm & Supuesto S-042\\
$e_p$ & Brazo del tiro hasta el plano medio de la pierna & """ + fm(E_P, 1) + r"""\,mm & Supuesto S-042\\
$x_g$ & Distancia de la garra al eje de la rueda, hacia afuera & 260\,mm & Supuesto S-042\\
$F_y$ & Fluencia de F-24: ala / chapa de ½″ & """ + fm(FY_A, 0) + " / " + fm(FY_G, 0) + r"""\,MPa & Norma (IRAM-IAS U 500-503 t.1)\\
$\sigma_x$ & Tensión longitudinal del HEB en la garra & MPa & Modelo estructural (C-5)\\
$\sigma_y$ & Flexión local transversal del ala & MPa & AISC F11\\
$\sigma_{cp}$ & Tensión de comparación & MPa & ISO §5.3\\
$\nu$ & Coeficiente de la combinación & """ + fm(NU_M, 1) + r""" & Norma (ISO §5)\\
$\phi$ & Factor de resistencia a flexión & """ + fm(PHI, 2) + r""" & Norma (AISC F1)\\
\bottomrule\end{tabularx}\end{center}

\section{Resumen de verificaciones}
\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}X >{\raggedright\arraybackslash}p{42mm} r r r r c@{}}\toprule
Verificación & Combinación & Demanda & Capacidad & DCR & FS & \\\midrule
""" + fil + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize FS: factor de seguridad global limpio: fluencia sin $\phi$ sobre la tensión sin $\nu$.}

\section{Demanda}
"""]
tx.append(paso('Tiro máximo sobre una garra', al(r"F=\boxed{" + kN(F_M) + "}"), f"Modelo estructural RISA V26: {C_M}, vínculos {B_M} y {G.SIDE[B_M][0]}",
               'Mayor suma de la tracción de las dos ruedas de un riel. Es la que dimensiona el labio y la pierna.'))
tx.append(paso('Tiro en la combinación que gobierna el ala', al(r"F=\boxed{" + kN(F_A) + r"}\qquad\sigma_x=\boxed{" + MPa(S_X) + "}"),
               f"Modelo estructural: {C_A}, vínculo {A['b']}", 'El ala se verifica con el tiro y la tensión longitudinal de una misma combinación.'))
tx.append(r"\section{Verificaciones}" + "\n")
tx.append(chequeo(CH[0][0], C_M, MPt(S_YM), MPt(PHI * FY_A, 0), CH[0][1]))
tx.append(paso('Flexión local del ala', al(r"\sigma_y=\frac{6\,F\,e_f}{L_{ef}\,t_f^{\,2}}", r"\sigma_y=\frac{6\cdot" + fm(F_M, 0) + r"\cdot" + fm(E_F, 1) + "}{" + fm(L_EF, 0) + r"\cdot" + fm(TF, 0) + r"^2}=\boxed{" + MPa(S_YM) + r"}\le\phi F_y=" + fm(PHI, 2) + r"\cdot" + fm(FY_A, 0) + "=" + MPa(PHI * FY_A, 0)),
               'AISC 360-22 F11 con el módulo elástico; C-4', 'El ala trabaja como voladizo desde el pie del radio del alma. Se usa el tiro máximo de la garra.'))
tx.append(chequeo(CH[1][0], C_A, MPt(S_CP), MPt(FY_A, 0), CH[1][1]))
tx.append(paso('Tensión de comparación', al(r"\sigma_{cp}=\sqrt{\sigma_x^2+\sigma_y^2+|\sigma_x\,\sigma_y|}", r"\sigma_{cp}=\sqrt{" + fm(S_X, 1) + "^2+" + fm(S_Y, 1) + "^2+" + fm(S_X, 1) + r"\cdot" + fm(S_Y, 1) + r"}=\boxed{" + MPa(S_CP) + r"}\le F_y=" + MPa(FY_A, 0)),
               'ISO 5049-1 §5.3; D-65', 'Tensiones con $\\nu$ contra la fluencia sin dividir. Se toman con signos opuestos, que es lo más desfavorable.'))
tx.append(chequeo(CH[2][0], C_M, MPt(S_L), MPt(PHI * FY_G, 0), CH[2][1]))
tx.append(paso('Flexión del labio en su raíz', al(r"\sigma_l=\frac{6\,F\,e_l}{L_p\,t^{2}}", r"\sigma_l=\frac{6\cdot" + fm(F_M, 0) + r"\cdot" + fm(E_L, 1) + "}{" + fm(LP, 0) + r"\cdot" + fm(T, 1) + r"^2}=\boxed{" + MPa(S_L) + r"}\le\phi F_y=" + MPa(PHI * FY_G, 0)),
               'AISC 360-22 F11; tabla J2.5', 'La unión labio–pierna es de penetración completa: gobierna el metal base.'))
tx.append(chequeo(CH[3][0], C_M, MPt(S_P), MPt(PHI * FY_G, 0), CH[3][1]))
tx.append(paso('Tracción y flexión de la pierna', al(r"\sigma_p=\frac{F}{L_p\,t}+\frac{6\,F\,e_p}{L_p\,t^{2}}", r"\sigma_p=\frac{" + fm(F_M, 0) + "}{" + fm(LP, 0) + r"\cdot" + fm(T, 1) + r"}+\frac{6\cdot" + fm(F_M, 0) + r"\cdot" + fm(E_P, 1) + "}{" + fm(LP, 0) + r"\cdot" + fm(T, 1) + r"^2}=\boxed{" + MPa(S_P) + r"}\le\phi F_y=" + MPa(PHI * FY_G, 0)),
               'AISC 360-22 F11, suma elástica (lado seguro)', 'El tiro es excéntrico respecto del plano medio de la pierna.'))
tx.append(r"""\section{Detalle y piezas}
\begin{itemize}\itemsep0pt
\item Cuatro garras, una por fuera de cada rueda. Gancho de chapa de ½″ F-24 con patín de """ + fm(LP, 0) + r"""\,mm; unión labio–pierna de penetración completa.
\item Presión media sobre el patín: """ + fm(P['patin_p'], 1) + r"""\,MPa. Luz del labio a las cabezas del empalme del riel: """ + fm(P['luz_bulones'], 1) + r"""\,mm; de la pierna a la punta del ala: """ + fm(P['luz_punta'], 1) + r"""\,mm.
\end{itemize}

\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item S-042 (Supuesto): geometría de la garra y posición respecto de la testera, esquemáticas; el carro no tiene CAD.
\item Fijación de la garra a la testera del carro y verificación de la testera: sin diseñar.
\item Paso del labio junto a las tope-grapas de la barra y a las cabezas del empalme del riel: a comprobar con el CAD del carro.
\end{itemize}
""")
porta = portada([(x[0], x[1]) for x in CH], GOB, [('Rige', 'ISO 5049-1:1994: cargas'), ('Resistencias', 'AISC 360-22 (LRFD)')],
                'memorias/garra-carro/rev-0/calc.py', 'S-042 (geometría esquemática de la garra; el carro no tiene CAD). Falta la fijación a la testera.')
vals = dict(titulo='Garra antivuelco del carro', subtitulo='Scrapper · gancho de chapa de ½″ bajo el ala superior del HEB 120',
            titulo_corto='Garra antivuelco del carro', rev='1', fecha='28 de diciembre de 2026')
rc, err, ovf = documento(HERE, 'memoria-garra-carro', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf, [(n[:26], round(u, 2)) for n, u, *_ in CH], C_M, C_A)
