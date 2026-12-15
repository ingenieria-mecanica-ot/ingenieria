"""Memoria de los topes laterales de la barra de rodadura del carro (cuadrado 5/8" x 200 soldado en todo el perímetro al ala
del HEB 120), formato C (D-89, D-95, D-96). Empuje lateral H = |V_Z| de RISA V19_Roz (D-TR31) + giro de traslación del carro
(D-TR22), todo en un solo tope y en su punta (lado seguro). Estática AISC 360-22 J2.4 (rige, D-98) e ISO 5049-1 §6.1 y
tablas 6 y 10 (control); fatiga ISO 5049-1 §7, caso I, tabla 21 clase C K3 (D-TR34). Geometría: D-TR35.
Unidades: N, mm, MPa. Uso: python3 calc.py"""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
from fc import fm, paso, chequeo, al, portada, documento
# ---------------- demanda: misma lectura que la memoria de la sujeción de la barra (filas por posición, LC y riel)
_S = HERE.parents[1] / 'sujecion-barra-carro/rev-0/calc.py'
_g = {'__file__': str(_S)}
exec(_S.read_text(encoding='utf-8').split('FV = NU_D42')[0], _g)
R = list(_g['filas']())
ST = max(R, key=lambda d: d['H'])                                     # estática: mayor H ×ν (todos los casos)
FA = max((d for d in R if d['caso'] == 'I'), key=lambda d: d['H'] / d['nu'])   # fatiga: caso I sin ν (ISO §7)
CV = json.load(open(HERE.parents[1] / 'fatiga-barras/rev-9/curvas_iso5049_t20_t21.json'))
SIG_D = CV['C_t_K3'][CV['kappa'].index(0)]      # ISO t.21 (pág. 36), clase C, Fe 360, K3, κ = 0
# ---------------- geometría (D-TR35)
B, L, T_F = 15.875, 200.0, 11.0                 # tope □5/8" × 200; ala del HEB 120 (STEP 10.03)
W_O, W_I = 6.0, 5.0                             # filete exterior y puntas 6 (G8); interior 5 (AISC t.J2.4, ala 11 → mín. 5)
LUZ = 6.0                                       # luz barra–tope por lado: filete interior 5 + 1
E = B                                           # empuje en el borde superior del tope (lado seguro)
A_O, A_I = 0.7071 * W_O, 0.7071 * W_I
W_P = min(W_O, B / 4)                           # AISC J2.2b(c): puntas de largo < 4w, cateto efectivo ≤ L/4
A_P = 0.7071 * W_P
FY, FEXX, PHI = 235.0, 480.0, 0.75              # F-24 (IRAM-IAS U 500-42, D-94); E70 (D-94); AISC J2.4
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}
SA = {'I': 160.0, 'II': 180.0, 'III': 200.0}    # ISO t.6, Fe 360
SW = {'I': 113.0, 'II': 127.0, 'III': 141.0}    # ISO t.10, filete, tracción transversal
# ---------------- grupo de cordones (método elástico): x a lo largo del tope, y transversal
A_TOT = L * (A_O + A_I) + 2 * B * A_P           # área de garganta total
IP = L * (A_O + A_I) * (B / 2)**2 + (A_O + A_I) * L**3 / 12 + 2 * B * A_P * (L / 2)**2 + 2 * A_P * B**3 / 12   # momento polar del grupo [mm⁴]
def tens(H):
    """tensiones en la garganta más exigida (cordón interior, en la punta): corte directo, torsión en el plano y vuelco"""
    tv = H / A_TOT                                # corte directo, en y
    Tz = H * L / 2                                # empuje en la punta del tope: torsión en el plano del ala
    tx_, ty_ = Tz * (B / 2) / IP, Tz * (L / 2) / IP
    tau = math.hypot(tx_, tv + ty_)               # corte resultante en la garganta
    sig = H * E / (B * L * A_I)                   # vuelco: par de los cordones largos, brazo b; el interior (menor) en tracción
    return tv, tx_, ty_, tau, sig
tvS, txS, tyS, TAU_S, SIG_S = tens(ST['H'])
_, _, _, TAU_F, SIG_F = tens(FA['H'] / FA['nu'])
# AISC J2.4: resultante por unidad de garganta contra φ 0,60 F_EXX (kds = 1, lado seguro)
F_S = math.hypot(TAU_S, SIG_S); RN = PHI * 0.60 * FEXX; U_AISC = F_S / RN
# ISO §6.1: σwcp = √(σ'² + 2τ²) ≤ σa, con σ' = σ·σa/σw; esfuerzo ×ν contra la admisible ×ν
c = ST['caso']; SIGP = SIG_S * SA[c] / SW[c]; SWCP = math.sqrt(SIGP**2 + 2 * TAU_S**2); U_ISO = SWCP / (NU[c] * SA[c])
# fatiga: resultante en la garganta contra la curva de tracción K3 (la más baja que aplica a la soldadura, lado seguro)
F_F = math.hypot(TAU_F, SIG_F); U_FAT = F_F / SIG_D
# AISC J2.4 User Note: metal base sin chequeo para filetes. Ala del HEB: aplastamiento bajo el borde exterior del tope (control)
CH = [('Filetes del tope, estática (AISC J2.4)', U_AISC), ('Filetes del tope, estática (ISO §6.1, control)', U_ISO),
      ('Filetes del tope, fatiga (ISO t.21, K3)', U_FAT)]
GOB = max(range(3), key=lambda i: CH[i][1])
assert all(x[1] < 1 for x in CH) and W_P <= W_O and LUZ > W_I
MPt = lambda x, d=1: "$" + fm(x, d) + r"\,\mathrm{MPa}$"
kN = lambda x: fm(x / 1e3, 2) + r"\,\mathrm{kN}"
MPa = lambda x, d=1: fm(x, d) + r"\,\mathrm{MPa}"
ESQ = r"""\begin{tikzpicture}[x=1.05mm,y=1.05mm,font=\footnotesize]
\fill[gray!15] (-60,-11) rectangle (60,0); \draw (-60,-11) rectangle (60,0); \node[below] at (-35,-11) {ala HEB 120, $t_f=11$};
\fill[gray!35] (-28.6,0) rectangle (28.6,57.15); \draw (-28.6,0) rectangle (28.6,57.15); \node at (0,40) {barra □2¼″};
\foreach \s in {1,-1}{
 \fill[gray!55] (\s*34.6,0) rectangle (\s*50.5,15.9); \draw (\s*34.6,0) rectangle (\s*50.5,15.9);
 \fill[black] (\s*50.5,0) -- (\s*56.5,0) -- (\s*50.5,6) -- cycle;
 \fill[black] (\s*34.6,0) -- (\s*29.6,0) -- (\s*34.6,5) -- cycle;}
\draw[<->] (28.6,22) -- (34.6,22) node[midway,above] {6};
\draw[<->] (34.6,-15) -- (50.5,-15) node[midway,below] {15,9};
\draw[<->] (54,0) -- (54,15.9) node[midway,right] {15,9};
\draw[->,thick,red] (20,12) -- (33.6,12) node[pos=0,left] {$H$};
\node[right] at (57,4) {$z_o=6$}; \node[left] at (25,4) {$z_i=5$};
\end{tikzpicture}"""
tx = [r"""\section{Objeto, alcance y revisiones}
Se verifican los topes laterales que guían la barra maciza □2¼″ del carro del redler sobre el ala superior del HEB 120 del puente: la soldadura de cada tope al ala bajo el empuje lateral de las ruedas, estática y fatiga.

Fuera del alcance: la fatiga del ala del HEB en el extremo de cada tope (detalle 344 de la ISO 5049-1, tabla 18), que es fatiga del puente y va en su memoria; la sujeción vertical de la barra (memoria de la sujeción).
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 2 dic 2026 & Emisión\\
1 & 8 dic 2026 & Cargas RISA V19\\
2 & 15 dic 2026 & Cargas RISA V19\_Roz; soldadura en todo el perímetro\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Rige: cargas y combinaciones (tal como las reporta RISA V19\_Roz, ya multiplicadas por $\nu$; Decisión interna D-65, D-TR31), soldadura §6.1 y tablas 6 y 10, fatiga §7 y tabla 21\\
AISC 360-22 & Resistencia de los filetes, J2.2b y J2.4 (Decisión interna D-98)\\
IRAM-IAS U 500-42 & Material F-24 de tope y ala (Decisión interna D-94)\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item C-1. Empuje lateral $H$ = mayor $|V_Z|$ de las dos ruedas de un riel más el giro de traslación del carro, por combinación (Decisión interna D-TR22).
\item C-2. Un solo tope toma todo $H$, aplicado en la punta del tope y en su borde superior (lado seguro: sin reparto entre topes ni con las tope-grapas, y con el mayor brazo posible).
\item C-3. Grupo de cordones por el método elástico: corte directo y torsión en el plano repartidos en toda la garganta; el vuelco lo toman los dos cordones largos con brazo $b$, y gobierna el interior, de menor garganta.
\item C-4. Fatiga con las fuerzas del caso I (ISO §7), sin $\nu$; cada tope solo recibe empuje hacia afuera, $\kappa=0$; tensión resultante en la garganta contra la curva de tracción K3, la más baja que aplica (Decisión interna D-TR34).
\end{itemize}

\section{Datos de entrada}
\begin{center}""" + ESQ + r"""\\[2pt]{\footnotesize Corte transversal en un par de topes (cotas en mm). Filetes ISO 2553: exterior y puntas $z$ 6, interior $z$ 5.}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$b$ & Lado del tope □⅝″ (ancho y alto) & """ + fm(B, 2) + r"""\,mm & Decisión interna D-TR35\\
$L$ & Largo del tope & """ + fm(L, 0) + r"""\,mm & Decisión interna D-TR35\\
$z_o$ & Cateto del filete exterior y de las puntas & """ + fm(W_O, 0) + r"""\,mm & Decisión interna D-TR35\\
$z_i$ & Cateto del filete interior & """ + fm(W_I, 0) + r"""\,mm & D-TR35; AISC t.J2.4\\
$l$ & Luz entre barra y tope, por lado & """ + fm(LUZ, 0) + r"""\,mm & Decisión interna D-TR35\\
$t_f$ & Espesor del ala del HEB 120 & """ + fm(T_F, 0) + r"""\,mm & CAD (STEP 10.03)\\
$F_y$ & F-24 & """ + fm(FY, 0) + r"""\,MPa & Norma (IRAM-IAS U 500-42 t.1)\\
$F_{EXX}$ & Electrodo E70 & """ + fm(FEXX, 0) + r"""\,MPa & Decisión interna D-94\\
$\sigma_a,\ \sigma_w$ & Admisibles Fe 360, caso """ + c + r""" & """ + fm(SA[c], 0) + " / " + fm(SW[c], 0) + r"""\,MPa & Norma (ISO t.6 y t.10)\\
$\sigma_D$ & Fatiga, clase C, Fe 360, K3, $\kappa=0$ & """ + fm(SIG_D, 1) + r"""\,MPa & Norma (ISO t.21, pág. 36)\\
\bottomrule\end{tabularx}\end{center}

\section{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Símbolo & Significado & Unidad & Origen\\\midrule
$H$ & Empuje lateral sobre un tope & N & Modelo estructural; criterio C-1\\
$V_Z,\ H_g$ & Empuje de la rueda en RISA; empuje por el giro del carro & N & Modelo estructural; D-TR22\\
$e$ & Altura de aplicación de $H$ sobre el ala ($=b$) & mm & Criterio C-2\\
$a$ & Garganta de un filete, $0{,}707\,z$ & mm & AISC J2.2a\\
$z_p$ & Cateto efectivo de las puntas, $\min(z_o;\ b/4)$ & mm & AISC J2.2b(c)\\
$A_w$ & Área de garganta del grupo & mm$^2$ & Cálculo\\
$I_p$ & Momento polar del grupo & mm$^4$ & Cálculo\\
$\tau,\ \sigma$ & Corte y tracción en la garganta del filete interior & MPa & Cálculo\\
$\nu$ & Coeficiente de amplificación ISO (1,5 / 1,33 / 1,2) & --- & Norma (ISO §5)\\
$\phi$ & Factor de resistencia AISC & --- & Norma (AISC J2.4)\\
\bottomrule\end{tabularx}\end{center}

\section{Resumen de verificaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l r r r c@{}}\toprule
Verificación & Estado & Demanda & Capacidad & DCR & \\\midrule
""" + f"{CH[0][0]} & {ST['p']}, LC {ST['lc']} & ${MPa(F_S)}$ & ${MPa(RN, 0)}$ & {fm(U_AISC, 2)} & \\okbox\\\\\n{CH[1][0]} & {ST['p']}, LC {ST['lc']} & ${MPa(SWCP)}$ & ${MPa(NU[c] * SA[c], 0)}$ & {fm(U_ISO, 2)} & \\okbox\\\\\n\\textbf{{{CH[2][0]}}} & {FA['p']}, LC {FA['lc']} & ${MPa(F_F)}$ & ${MPa(SIG_D)}$ & \\textbf{{{fm(U_FAT, 2)}}} & \\okbox\\\\\n" + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize Factor de seguridad global limpio de la estática ISO: $\nu/\mathrm{DCR}=""" + fm(NU[c] / U_ISO, 1) + r"""$.}

\section{Demanda}
"""]
tx.append(paso('Empuje lateral, estática', al(r"H=|V_Z|+\nu\,H_g", r"H=" + kN(ST['Hr']) + "+" + fm(ST['nu'], 2) + r"\cdot" + kN(ST['hg']), r"H=\boxed{" + kN(ST['H']) + "}"),
               f"Modelo estructural RISA V19\\_Roz: {ST['p']}, LC {ST['lc']}, caso {c}, riel {ST['riel']}", 'Mayor empuje de una sola combinación, con $\\nu$ (criterio C-1).'))
tx.append(paso('Empuje lateral, fatiga', al(r"H_f=\frac{H}{\nu}", r"H_f=\frac{" + kN(FA['H']) + "}{" + fm(FA['nu'], 1) + "}", r"H_f=\boxed{" + kN(FA['H'] / FA['nu']) + "}"),
               f"Modelo estructural: {FA['p']}, LC {FA['lc']}, caso I", 'Fuerzas del caso I sin $\\nu$ (ISO §7; criterio C-4).'))
tx.append(r"\section{Verificaciones}" + "\n")
tx.append(paso('Grupo de cordones', al(r"z_p=\min\left(z_o;\ \frac{b}{4}\right)=" + fm(W_P, 2) + r"\,\mathrm{mm}",
               r"A_w=L\,(a_o+a_i)+2\,b\,a_p=\boxed{" + fm(A_TOT, 0) + r"\,\mathrm{mm^2}},\quad I_p=\boxed{" + fm(IP / 1e6, 2) + r"\cdot10^{6}\,\mathrm{mm^4}}"),
               'AISC 360-22 J2.2b(c); criterio C-3', 'Las puntas miden menos que $4z$: su cateto efectivo se limita a $b/4$.'))
tx.append(chequeo(CH[0][0], f"{ST['p']}, LC {ST['lc']}", MPt(F_S), MPt(RN, 0), U_AISC))
tx.append(paso('Corte en la garganta', al(r"\tau=\sqrt{\left(\frac{T\,b/2}{I_p}\right)^2+\left(\frac{H}{A_w}+\frac{T\,L/2}{I_p}\right)^2},\quad T=H\,\frac{L}{2}",
               r"\tau=\sqrt{" + fm(txS, 2) + "^2+(" + fm(tvS, 2) + "+" + fm(tyS, 2) + r")^2}=\boxed{" + MPa(TAU_S, 2) + "}"),
               'Criterio C-3', 'Corte directo más torsión en el plano por el empuje en la punta.'))
tx.append(paso('Tracción por el vuelco en el filete interior', al(r"\sigma=\frac{H\,e}{b\,L\,a_i}", r"\sigma=\frac{" + fm(ST['H'], 0) + r"\cdot" + fm(E, 2) + "}{" + fm(B, 2) + r"\cdot" + fm(L, 0) + r"\cdot" + fm(A_I, 2) + r"}=\boxed{" + MPa(SIG_S, 2) + "}"),
               'Criterio C-3', 'Par de los dos cordones largos con brazo $b$.'))
tx.append(paso('Resistencia del filete', al(r"f=\sqrt{\tau^2+\sigma^2}\ \le\ \phi\,0{,}60\,F_{EXX}", r"f=" + MPa(F_S, 1) + r"\ \le\ 0{,}75\cdot0{,}60\cdot" + fm(FEXX, 0) + r"=\boxed{" + MPa(RN, 0) + "}"),
               'AISC 360-22 J2.4 ($k_{ds}=1$)', 'Resultante por unidad de garganta. Metal base: la J2.4 no lo exige en filetes (User Note).'))
tx.append(chequeo(CH[1][0], f"{ST['p']}, LC {ST['lc']}", MPt(SWCP), MPt(NU[c] * SA[c], 0), U_ISO))
tx.append(paso('Tensión de comparación en la soldadura', al(r"\sigma_{wcp}=\sqrt{\left(\sigma\,\frac{\sigma_a}{\sigma_w}\right)^2+2\,\tau^2}\ \le\ \nu\,\sigma_a",
               r"\sigma_{wcp}=\sqrt{\left(" + fm(SIG_S, 2) + r"\cdot\frac{" + fm(SA[c], 0) + "}{" + fm(SW[c], 0) + r"}\right)^2+2\cdot" + fm(TAU_S, 2) + r"^2}=\boxed{" + MPa(SWCP, 1) + r"}\le" + MPa(NU[c] * SA[c], 0)),
               f'ISO 5049-1 §6.1, t.6 y t.10 (Fe 360, caso {c})', 'Esfuerzo con $\\nu$ contra la admisible sin dividir por $\\nu$.'))
tx.append(chequeo(CH[2][0], f"{FA['p']}, LC {FA['lc']}", MPt(F_F), MPt(SIG_D), U_FAT))
tx.append(paso('Tensión de fatiga en la garganta', al(r"f_f=\sqrt{\tau_f^2+\sigma_f^2}", r"f_f=\sqrt{" + fm(TAU_F, 2) + "^2+" + fm(SIG_F, 2) + r"^2}=\boxed{" + MPa(F_F, 1) + r"}\le\sigma_D=" + MPa(SIG_D)),
               'ISO 5049-1 §7 y t.21: clase C, K3, $\\kappa=0$ (Decisión interna D-TR34)', 'De 0 al máximo en cada pasada (criterio C-4).'))
tx.append(r"""\section{Detalle y piezas}
\begin{center}\small\begin{tabular}{@{}llr@{}}\toprule Pieza & Medidas [mm] & Cantidad\\\midrule
Tope, cuadrado F-24 & □⅝″ × 200 & 2 cada 500\,mm de riel\\\bottomrule\end{tabular}\end{center}
\begin{itemize}\itemsep0pt
\item Luz de """ + fm(LUZ, 0) + r"""\,mm entre la barra y cada tope; se ubican con un calce de """ + fm(LUZ, 0) + r"""\,mm y la barra puesta.
\item Filete continuo en todo el perímetro: exterior y puntas $z$ 6, interior $z$ 5, soldado antes de montar la barra definitiva.
\item Calidad especial con inspección visual (Decisión interna D-TR34).
\end{itemize}

\section{Pendientes}
\begin{itemize}\itemsep0pt
\item Fatiga del ala del HEB en el extremo de cada tope (detalle 344): en la memoria de fatiga del puente, con cargas V19\_Roz.
\end{itemize}
""")
porta = portada([(x[0], x[1]) for x in CH], GOB, [('Rige', 'ISO 5049-1:1994: cargas y fatiga'), ('Resistencias', 'AISC 360-22 (LRFD)')],
                'memorias/topes-barra-rodadura/rev-2/calc.py', '')
vals = dict(titulo='Topes laterales de la barra del carro', subtitulo='Scrapper · cuadrado ⅝″ soldado en todo el perímetro al ala del HEB 120',
            titulo_corto='Topes de la barra del carro', rev='2', fecha='15 de diciembre de 2026')
rc, err, ovf = documento(HERE, 'memoria-topes-barra-rodadura', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf, [round(x[1], 2) for x in CH], round(F_S, 1), round(SWCP, 1), round(F_F, 1))
