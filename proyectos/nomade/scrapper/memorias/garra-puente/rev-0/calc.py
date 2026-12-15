"""Memoria de la garra antivuelco del puente contra el riel A75: montura flotante de dos mordazas de PL 1" cortadas en J,
unidas por un bulón M20 10.9 con buje, colgada de una oreja de PL 1" soldada al extremo de la testera. Formato C (D-89).
Tiro = reacción vertical negativa del apoyo en RISA V19_Roz con la punta apoyada (ISO 5049-1 §3.3.2, D-TR42).
Resistencias AISC 360-22 (D-98). Unidades: N, mm, MPa. Uso: python3 calc.py"""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
from fc import fm, paso, chequeo, al, portada, documento
C = json.load(open(HERE.parents[1] / 'antivuelco/cargas_antivuelco_roz.json'))
# ---------------- demanda: reacción vertical mínima de un apoyo (una sola combinación)
RY, POS, NUDO, LC = min((r[1], p, n, lc) for p, d in C.items() for n, R in d['R'].items() for lc, r in R.items())
assert RY < 0 and int(LC) >= 69                       # solo se levanta en las combinaciones de vuelco (69-93)
F, NU = -RY * 1e3, 1.2
N_LEV = sorted({lc for d in C.values() for R in d['R'].values() for lc, r in R.items() if r[1] < 0}, key=int)
# ---------------- geometría (esquemática, S-052) y materiales
K, B3 = 75.0, 45.0                                     # A75: ancho de la cabeza y del alma (DIN 536-1 t.1)
T, BS, HL, PL, JG = 25.4, 25.0, 20.0, 12.0, 2.5        # mordaza: espesor (largo sobre el riel), ancho del vástago, alto y vuelo del labio; juego lateral por lado
D_B, GAP = 20.0, K + 2 * JG                            # bulón M20; luz entre mordazas
H_O, E_O, Z_O = 120.0, 55.0, 6.0                       # oreja: alto del cordón, distancia del bulón a la cara de la testera, cateto del filete
FY, FU, FEXX, FNT, FNV = 225.0, 340.0, 480.0, 780.0, 470.0   # F-24 16<e<=40 (IRAM t.1); E70; Group 150 (AISC t.J3.2; D-93)
ENG_MIN, WEB_MIN = K / 2 - (GAP / 2 - PL) - JG, (GAP / 2 - PL) - B3 / 2 - JG
assert ENG_MIN > 5 and WEB_MIN > 2
# ---------------- verificaciones (todo el tiro en una sola mordaza: lado seguro)
S_L = 6 * F * PL / (T * HL**2)                         # labio, voladizo desde la cara del vástago, carga en la punta
E_S = PL + BS / 2
S_S = F / (BS * T) + 6 * F * E_S / (T * BS**2)         # vástago: tracción + flexión
L_B = GAP + BS
M_B = F * L_B / 4                                      # bulón simplemente apoyado en los ejes de los vástagos, oreja al centro
S_B = 32 * M_B / (math.pi * D_B**3)
A_B = math.pi * D_B**2 / 4
V_B = F / 2
R_AP = 0.75 * 2.4 * D_B * T * FU                       # aplastamiento del agujero de la mordaza (J3-6a)
AW = 2 * 0.707 * Z_O * H_O; SW = 2 * 0.707 * Z_O * H_O**2 / 6
F_W = math.hypot(F / AW, F * E_O / SW)
RN_W = 0.75 * 0.60 * FEXX
CH = [('Labio de la mordaza, flexión (AISC F11)', S_L / (0.9 * FY), S_L, 0.9 * FY, FY * NU / S_L),
      ('Vástago de la mordaza, tracción y flexión (AISC F11)', S_S / (0.9 * FY), S_S, 0.9 * FY, FY * NU / S_S),
      ('Bulón M20, flexión (criterio C-4)', S_B / (0.75 * FNT), S_B, 0.75 * FNT, FNT * NU / S_B),
      ('Bulón M20, corte doble (AISC J3.7)', (V_B / A_B) / (0.75 * FNV), V_B / A_B, 0.75 * FNV, FNV * NU / (V_B / A_B)),
      ('Agujero de la mordaza, aplastamiento (AISC J3.11)', F / R_AP, F / (D_B * T), R_AP / (D_B * T), R_AP / 0.75 * NU / F),
      ('Filete de la oreja a la testera (AISC J2.4)', F_W / RN_W, F_W, RN_W, 0.60 * FEXX * NU / F_W)]
GOB = max(range(len(CH)), key=lambda i: CH[i][1])
assert all(c[1] < 1 for c in CH)
MPa = lambda x, d=1: fm(x, d) + r"\,\mathrm{MPa}"
MPt = lambda x, d=1: "$" + MPa(x, d) + "$"
kN = lambda x: fm(x / 1e3, 2) + r"\,\mathrm{kN}"
COMB = f"{POS[:-3]}, LC {LC}"
fil = "".join(("\\textbf{" + n + "}" if i == GOB else n) + " & " + MPt(d) + " & " + MPt(cp, 0) + " & "
              + (("\\textbf{" + fm(u, 2) + "}") if i == GOB else fm(u, 2)) + " & " + fm(fs, 1) + " & \\okbox\\\\\n"
              for i, (n, u, d, cp, fs) in enumerate(CH))
XI, XO, XT = GAP / 2, GAP / 2 + BS, GAP / 2 - PL
CORTE = r"""\begin{tikzpicture}[x=0.6mm,y=0.6mm,font=\scriptsize]
\fill[gray!30] (-37.5,-35) rectangle (37.5,0); \fill[gray!30] (-22.5,-75) rectangle (22.5,-35);
\draw (-22.5,-75) -- (-22.5,-35) -- (-37.5,-35) -- (-37.5,0) -- (37.5,0) -- (37.5,-35) -- (22.5,-35) -- (22.5,-75);
\node at (0,-17) {cabeza A75}; \node at (0,-60) {alma};
\foreach \s in {1,-1} {
 \fill[green!30!gray!40] (\s*""" + f"{XO}" + r""",70) -- (\s*""" + f"{XO}" + r""",-60) -- (\s*""" + f"{XT}" + r""",-60) -- (\s*""" + f"{XT}" + r""",-40) -- (\s*""" + f"{XI}" + r""",-40) -- (\s*""" + f"{XI}" + r""",70) -- cycle;
 \draw (\s*""" + f"{XO}" + r""",70) -- (\s*""" + f"{XO}" + r""",-60) -- (\s*""" + f"{XT}" + r""",-60) -- (\s*""" + f"{XT}" + r""",-40) -- (\s*""" + f"{XI}" + r""",-40) -- (\s*""" + f"{XI}" + r""",70) -- cycle;}
\fill[gray!55] (-12.7,15) rectangle (12.7,110); \draw (-12.7,15) rectangle (12.7,110); \node[above] at (0,110) {oreja, a la testera};
\fill[white] (""" + f"{-XI}" + r""",28) rectangle (""" + f"{XI}" + r""",52); \draw (""" + f"{-XI}" + r""",28) rectangle (""" + f"{XI}" + r""",52);
\fill[black!70] (-88,35) rectangle (88,45); \fill[black!70] (-96,30) rectangle (-88,50); \fill[black!70] (""" + f"{XO}" + r""",30) rectangle (""" + f"{XO + 16}" + r""",50);
\node[right] at (90,60) {bulón M20 con buje}; \node[left] at (""" + f"{-XO}" + r""",0) {mordaza};
\draw[red,thick,-stealth] (""" + f"{XT + 2}" + r""",-28) -- (""" + f"{XT + 2}" + r""",-40) node[pos=0,above] {$F$};
\draw[|<->|] (""" + f"{XT}" + r""",-66) -- node[below] {$a=""" + fm(PL, 0) + r"""$} (""" + f"{XI}" + r""",-66);
\draw[|<->|] (""" + f"{XI}" + r""",-80) -- node[below] {$b_s=""" + fm(BS, 0) + r"""$} (""" + f"{XO}" + r""",-80);
\draw[|<->|] (""" + f"{-XO - 6}" + r""",-60) -- node[left] {$h_l=""" + fm(HL, 0) + r"""$} (""" + f"{-XO - 6}" + r""",-40);
\draw[|<->|] (""" + f"{-XI}" + r""",78) -- node[above] {$""" + fm(GAP, 0) + r"""$} (""" + f"{XI}" + r""",78);
\draw[|<->|] (-37.5,6) -- node[above] {$k=75$} (37.5,6);
\end{tikzpicture}"""
tx = [r"""\section{Objeto, alcance y revisiones}
Se verifica la garra antivuelco del puente: una montura que abraza la cabeza del riel A75 y cuelga del extremo de la testera. Impide que una rueda se levante cuando la punta del redler queda apoyada.

La rueda tiene """ + fm(12.5, 1) + r"""\,mm de juego lateral por lado sobre el riel y la cabeza sobresale 15\,mm del alma. Un gancho fijo a la testera no engancha en todas las posiciones. Por eso la montura es flotante: se guía en la cabeza del riel y se desliza de costado sobre su bulón.

Fuera del alcance: la pared de la testera donde se suelda la oreja (Proveedor) y la fatiga, porque la garra solo trabaja con cargas especiales (C-2).
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 15 dic 2026 & Emisión\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Rige las cargas: combinaciones tal como las reporta RISA V19\_Roz, ya multiplicadas por $\nu$ (Decisión interna D-65, D-TR31); §3.3.2, punta apoyada con el peso completo (Decisión interna D-TR42)\\
AISC 360-22 & Resistencia: F11 (flexión de chapas), J3.7 y tabla J3.2 (bulón), J3.11 (aplastamiento), J2.4 (filete) (Decisión interna D-98)\\
IRAM-IAS U 500-503 & F-24, chapa de 1″ ($16<e\le40$)\\
DIN 536-1 & Medidas del riel A75\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item C-1. Tiro de la garra: la reacción vertical negativa del apoyo en el Modelo estructural, en una sola combinación. La garra está más afuera que la rueda, así que su tiro real es algo menor.
\item C-2. El apoyo solo se levanta en las combinaciones """ + " y ".join(N_LEV) + r""" (vuelco con la punta apoyada). En los casos I, II y III queda comprimido: la garra no trabaja en servicio y no se verifica a fatiga.
\item C-3. Todo el tiro se asigna a una sola mordaza y a la punta de su labio (lado seguro).
\item C-4. La AISC no trae la flexión de un bulón. Se limita la tensión elástica de flexión del bulón, sin contar el buje, a la tensión nominal de tracción de la tabla J3.2 con $\phi=0{,}75$. Bulón 10.9 tomado como Group 150 (Decisión interna D-93).
\item C-5. Filete de la oreja: tensiones elásticas de corte y de flexión compuestas, contra la resistencia del filete sin el aumento por dirección.
\end{itemize}

\section{Datos de entrada}
\begin{center}""" + CORTE + r"""\\[2pt]{\footnotesize Corte transversal al riel en la garra (mm). Geometría esquemática (Supuesto S-052). Enganche del labio bajo la cabeza: """ + fm(ENG_MIN, 0) + r""" a """ + fm(ENG_MIN + 2 * JG, 0) + r"""\,mm; luz mínima al alma: """ + fm(WEB_MIN, 0) + r"""\,mm.}\end{center}

\section{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$F$ & Tiro de la garra, con $\nu$ & """ + kN(F).replace(r"\,\mathrm{kN}", r"\,kN") + r""" & Modelo estructural\\
$k$ & Ancho de la cabeza del A75 & """ + fm(K, 0) + r"""\,mm & Norma (DIN 536-1 t.1)\\
$t$ & Espesor de la mordaza y de la oreja (1″) & """ + fm(T, 1) + r"""\,mm & Supuesto S-052\\
$a$ & Vuelo del labio & """ + fm(PL, 0) + r"""\,mm & Supuesto S-052\\
$h_l$ & Alto del labio & """ + fm(HL, 0) + r"""\,mm & Supuesto S-052\\
$b_s$ & Ancho del vástago de la mordaza & """ + fm(BS, 0) + r"""\,mm & Supuesto S-052\\
$e_s$ & Brazo del tiro al eje del vástago, $a+b_s/2$ & """ + fm(E_S, 1) + r"""\,mm & Supuesto S-052\\
$d$ & Diámetro del bulón M20 10.9 & """ + fm(D_B, 0) + r"""\,mm & Supuesto S-052\\
$l_b$ & Luz del bulón entre ejes de vástagos & """ + fm(L_B, 0) + r"""\,mm & Supuesto S-052\\
$h_o,\ e_o,\ z$ & Oreja: largo del cordón, brazo del bulón a la testera y cateto & """ + fm(H_O, 0) + " / " + fm(E_O, 0) + " / " + fm(Z_O, 0) + r"""\,mm & Supuesto S-052\\
$F_y,\ F_u$ & F-24, $16<e\le40$ & """ + fm(FY, 0) + " / " + fm(FU, 0) + r"""\,MPa & Norma (IRAM-IAS U 500-503 t.1)\\
$F_{nt},\ F_{nv}$ & Bulón Group 150: tracción y corte nominales & """ + fm(FNT, 0) + " / " + fm(FNV, 0) + r"""\,MPa & Norma (AISC t.J3.2)\\
$F_{EXX}$ & Metal de aporte clase 70 & """ + fm(FEXX, 0) + r"""\,MPa & Decisión interna D-94\\
$\nu$ & Coeficiente de la combinación & """ + fm(NU, 1) + r""" & Norma (ISO §5)\\
$\phi$ & Factor de resistencia: flexión 0,90; bulón, aplastamiento y filete 0,75 & --- & Norma (AISC)\\
\bottomrule\end{tabularx}\end{center}

\section{Resumen de verificaciones}
Todas con la combinación """ + COMB + r""", apoyo """ + NUDO + r""".
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X r r r r c@{}}\toprule
Verificación & Demanda & Capacidad & DCR & FS & \\\midrule
""" + fil + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize FS: factor de seguridad global limpio: resistencia nominal sin $\phi$ sobre la tensión sin $\nu$.}

\section{Demanda}
"""]
tx.append(paso('Tiro de la garra', al(r"F=|R_Y|=\boxed{" + kN(F) + "}"), f"Modelo estructural RISA V19\\_Roz: {COMB}, apoyo {NUDO}",
               'Única reacción vertical negativa de los cuatro apoyos en las siete posiciones del carro (C-1).'))
tx.append(r"\section{Verificaciones}" + "\n")
c = CH[0]; tx.append(chequeo(c[0], COMB, MPt(c[2]), MPt(c[3], 0), c[1]))
tx.append(paso('Flexión del labio', al(r"\sigma_l=\frac{6\,F\,a}{t\,h_l^{\,2}}", r"\sigma_l=\frac{6\cdot" + fm(F, 0) + r"\cdot" + fm(PL, 0) + "}{" + fm(T, 1) + r"\cdot" + fm(HL, 0) + r"^2}=\boxed{" + MPa(S_L) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11 con el módulo elástico; C-3', 'El labio es un voladizo desde la cara del vástago, cortado de la misma chapa.'))
c = CH[1]; tx.append(chequeo(c[0], COMB, MPt(c[2]), MPt(c[3], 0), c[1]))
tx.append(paso('Tracción y flexión del vástago', al(r"\sigma_s=\frac{F}{b_s\,t}+\frac{6\,F\,e_s}{t\,b_s^{\,2}}", r"\sigma_s=\frac{" + fm(F, 0) + "}{" + fm(BS, 0) + r"\cdot" + fm(T, 1) + r"}+\frac{6\cdot" + fm(F, 0) + r"\cdot" + fm(E_S, 1) + "}{" + fm(T, 1) + r"\cdot" + fm(BS, 0) + r"^2}=\boxed{" + MPa(S_S) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11, suma elástica (lado seguro); C-3', 'El tiro es excéntrico respecto del eje del vástago.'))
c = CH[2]; tx.append(chequeo(c[0], COMB, MPt(c[2]), MPt(c[3], 0), c[1]))
tx.append(paso('Flexión del bulón', al(r"M_b=\frac{F\,l_b}{4}\qquad\sigma_b=\frac{32\,M_b}{\pi\,d^3}", r"M_b=\frac{" + fm(F, 0) + r"\cdot" + fm(L_B, 0) + r"}{4}=" + fm(M_B / 1e3, 0) + r"\,\mathrm{N\,m}", r"\sigma_b=\boxed{" + MPa(S_B) + r"}\le\phi F_{nt}=" + MPa(0.75 * FNT, 0)),
               'Criterio C-4; AISC 360-22 t.J3.2', 'La oreja se desliza sobre el buje: el caso peor es con la oreja al centro.'))
c = CH[3]; tx.append(chequeo(c[0], COMB, MPt(c[2]), MPt(c[3], 0), c[1]))
tx.append(paso('Corte del bulón', al(r"f_v=\frac{F/2}{\pi d^2/4}", r"f_v=\frac{" + fm(V_B, 0) + "}{" + fm(A_B, 0) + r"}=\boxed{" + MPa(V_B / A_B) + r"}\le\phi F_{nv}=" + MPa(0.75 * FNV, 0)),
               'AISC 360-22 J3.7 (J3-1), t.J3.2, rosca en el plano de corte', 'Dos planos de corte, uno en cada mordaza.'))
c = CH[4]; tx.append(chequeo(c[0], COMB, MPt(c[2]), MPt(c[3], 0), c[1]))
tx.append(paso('Aplastamiento del agujero', al(r"\phi R_n=\phi\,2{,}4\,d\,t\,F_u", r"\phi R_n=0{,}75\cdot2{,}4\cdot" + fm(D_B, 0) + r"\cdot" + fm(T, 1) + r"\cdot" + fm(FU, 0) + r"=\boxed{" + kN(R_AP) + r"}\ge F=" + kN(F)),
               'AISC 360-22 J3.11 (J3-6a); C-3', 'Todo el tiro en el agujero de una mordaza.'))
c = CH[5]; tx.append(chequeo(c[0], COMB, MPt(c[2]), MPt(c[3], 0), c[1]))
tx.append(paso('Filete de la oreja', al(r"f=\sqrt{\left(\frac{F}{2\cdot0{,}707\,z\,h_o}\right)^2+\left(\frac{6\,F\,e_o}{2\cdot0{,}707\,z\,h_o^{\,2}}\right)^2}", r"f=\sqrt{" + fm(F / AW, 1) + "^2+" + fm(F * E_O / SW, 1) + r"^2}=\boxed{" + MPa(F_W) + r"}\le\phi\,0{,}60\,F_{EXX}=" + MPa(RN_W, 0)),
               'AISC 360-22 J2.4 (J2-4), t.J2.5; C-5', 'Dos filetes verticales, uno por cara de la oreja; el tiro es excéntrico respecto de la testera.'))
tx.append(r"""\section{Detalle y piezas}
\begin{itemize}\itemsep0pt
\item Cuatro garras, una en cada extremo de testera.
\item Dos mordazas iguales por garra, cortadas en J de chapa de 1″ F-24 en una sola pieza, sin soldadura.
\item Un bulón M20 10.9 con tuerca y un buje de caño entre las mordazas. El bulón se aprieta contra el buje; la oreja queda libre de costado.
\item Una oreja de chapa de 1″ con agujero para el buje, soldada al extremo de la testera con filete """ + fm(Z_O, 0) + r""" por las dos caras.
\item Juego vertical entre labio y cabeza del riel: 5\,mm. La montura se arma desde arriba, sin sacar el puente del riel.
\end{itemize}

\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item S-052 (Supuesto): geometría de la garra y posición de la oreja en la testera, esquemáticas. Faltan el plano del extremo de la testera (Proveedor) y el cotejo de las medidas del A75 con el PDF de la DIN 536-1.
\item Pared de la testera bajo la oreja: sin verificar (Proveedor).
\item Paso de la montura sobre las grampas del riel y los topes de fin de vía: a comprobar con el CAD de la vía.
\end{itemize}
""")
porta = portada([(x[0], x[1]) for x in CH], GOB, [('Rige', 'ISO 5049-1:1994: cargas'), ('Resistencias', 'AISC 360-22 (LRFD)')],
                'memorias/garra-puente/rev-0/calc.py', 'S-052 (geometría esquemática de la garra y de la oreja; medidas del A75 a cotejar).')
vals = dict(titulo='Garra antivuelco del puente', subtitulo='Scrapper · montura flotante sobre la cabeza del riel A75',
            titulo_corto='Garra antivuelco del puente', rev='0', fecha='15 de diciembre de 2026')
rc, err, ovf = documento(HERE, 'memoria-garra-puente', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf, COMB, NUDO, round(F), N_LEV, [(n[:20], round(u, 2)) for n, u, *_ in CH], ENG_MIN, WEB_MIN)
