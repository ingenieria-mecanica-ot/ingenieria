"""Memoria de los topes laterales de la barra de rodadura del carro: cuadrado 5/8" x 200 soldado al ala del HEB 120 con
doble bisel (K) de 6,5 mm por lado, enrasado del lado de la barra, y filete en las puntas (D-TR39). Formato C (D-89,
D-95, D-96). Empuje lateral H = |V_Z| de RISA V28 Pistón + giro del carro (D-CR58), repartido a lo largo
del tope y aplicado en su borde superior (D-TR35). Estática AISC 360-22 J2.5 y J4.1 (rige, D-98) e ISO 5049-1 §6.1 y tablas
6 y 10 (control); fatiga AISC 360-22 apéndice 3 (rige, D-122 y D-CR18), casos 5.6 y 8.2; ISO 5049-1 §7 de control, tablas 18 (caso 351, K3), 21 y 24. Unidades: N, mm, MPa. Uso: python3 calc.py"""
import re, sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
SK = HERE.parents[5] / 'plugin/skills/memoria-calculo'; sys.path.insert(0, str(SK))
import fc, subprocess, esquemas as es
from fc import fm, paso, chequeo, al, portada, documento
# ---------------- demanda: misma lectura que la memoria de la sujeción de la barra (filas por posición, LC y riel)
_S = HERE.parents[1] / 'sujecion-barra-carro/rev-1/calc.py'
_g = {'__file__': str(_S)}
exec(_S.read_text(encoding='utf-8').split('FV = NU_D42')[0], _g)
R = list(_g['filas']()); pos = lambda r: r['p'].split(' · ')[0].capitalize().replace('Rueda der - centro izquierdo', 'Rueda der.–centro izq.')
for _d in R: _d['p'] = pos(_d)
ST = max(R, key=lambda d: d['H'])                                               # estática: mayor H ×ν
FA = max((d for d in R if d['caso'] == 'I'), key=lambda d: d['H'] / d['nu'])    # fatiga: caso I sin ν (ISO §7)
CV = json.load(open(HERE.parents[1] / 'fatiga-barras/rev-9/curvas_iso5049_t20_t21.json'))
K0 = CV['kappa'].index(0)
SIG_D = CV['C_t_K4'][K0]        # ISO t.21 (pág. 36), clase C, Fe 360, K4, κ = 0 (ala)
SIG_D3 = CV['C_t_K3'][K0]       # ídem K3 (doble bisel, caso 351)
TAU_D = 98.0                    # ISO t.24 (pág. 39), clase C, Fe 360, κ = 0 (lectura del gráfico de la norma)
# ---------------- geometría y material (D-TR35, D-94, D-78)
B, L, T_F = 15.875, 200.0, 11.0
T_W = 6.5                       # alma del HEB 120 (STEP 10.03)
W_P, LUZ, E = 6.0, 6.0, 15.875  # filete de las puntas; luz barra–tope por lado; brazo del empuje = b
BISEL = 6.5                     # profundidad MÍNIMA de cada bisel a 45° (nominal de plano 7), uno por lado (D-TR39)
RAIZ = B - 2 * BISEL            # talón central máximo (nominal de plano 1,9): no se cuenta como fundido; < 3 mm (ISO t.9)
W_E = BISEL                     # garganta efectiva de cada bisel = su profundidad (AISC t.J2.1, GMAW plana/horizontal)
assert RAIZ < 3.0 and RAIZ < 0.2 * B
FEXX = 480.0                    # metal de aporte clase 70 (D-94)
FU = 340.0                      # F-24 laminado, Rm mínimo: IRAM-IAS U 500-503 t.1 (D-78)
FY = 235.0                      # F-24 laminado, e ≤ 16: IRAM-IAS U 500-503 t.1 (D-78)
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}
SA = {'I': 160.0, 'II': 180.0, 'III': 200.0}    # ISO t.6, Fe 360 (D-78)
SWT = {'I': 140.0, 'II': 160.0, 'III': 180.0}   # ISO t.10 fila «K-weld, current quality» (talón < 3 mm, t.9)
SWS = {'I': 113.0, 'II': 127.0, 'III': 141.0}   # ISO t.10, corte, todas las soldaduras
# ---------------- tensiones en la unión (sección b × L del pie del tope = dos gargantas de bisel, w = 6,5)
def tens(H):
    M = H * E                               # par de vuelco
    sig = 6 * M * B / (L * (B**3 - RAIZ**3))   # flexión de las dos gargantas (sección b × L menos el talón t × L)
    tau = H / (2 * W_E * L)                 # corte en las dos gargantas
    sal = 6 * (H * (E + T_F / 2) / L) / T_F**2   # flexión local del ala, par respecto de su plano medio
    return M, sig, tau, sal
M_S, SIG_S, TAU_S, SAL_S = tens(ST['H'])
M_F, SIG_F, TAU_F, SAL_F = tens(FA['H'] / FA['nu'])
c = ST['caso']
RN_S, RN_V = 0.80 * 0.60 * FEXX, 0.75 * 0.60 * FEXX   # AISC t.J2.5, penetración parcial: tracción normal φ 0,80; corte φ 0,75
RN_AL = 0.90 * FY                               # AISC F11, momento elástico (lado seguro)
RN_MB = min(0.90 * FY, 0.75 * FU)               # AISC J4.1: el menor entre fluencia (a) y rotura (b)
U_AS, U_AV, U_ALA, U_MB = SIG_S / RN_S, TAU_S / RN_V, SAL_S / RN_AL, SIG_S / RN_MB
SWB_S = 6 * ST['H'] * (B + T_F / 2) / (L * T_W**2)   # flexión transversal del alma, sin reparto a lo largo; solo el par que entra por el tope
U_ALM = SWB_S / RN_AL
U_FAL = SAL_F / SIG_D           # fatiga del ala en el pie de la soldadura, K4 (lado seguro)
SIGP = SIG_S * SA[c] / SWT[c]; TAUP = TAU_S * SA[c] / SWS[c]
SWCP = math.sqrt(SIGP**2 + 2 * TAUP**2); U_ISO = SWCP / (NU[c] * SA[c])
U_FS, U_FT = SIG_F / SIG_D3, TAU_F / TAU_D
# fatiga AISC 360-22, apéndice 3 (rige): pie del bisel, categoría C con umbral; raíz del bisel, C' sin umbral (A-3-3M); corte en la garganta, F
N_SR = 2 * 1.2e6                # 1,2e6 pasadas de la vida (operacion/REQUISITOS.md, D-125); en cada una pasan 2 ruedas por el tope
F_TH_C, F_TH_F = 69.0, 55.0     # t.A-3.1, categoría C; (A-3-2M), categoría F
R_PJP = min(1.0, (1.12 - 1.01 * RAIZ / B) / B**0.167)      # (A-3-4M), sin filete de refuerzo (w = 0)
FSR_R = 6900 * R_PJP * (4.4 / N_SR)**0.333                 # (A-3-3M)
SIG_PL = SIG_F * (B**3 - RAIZ**3) / B**3                   # tensión en la sección entera del tope (la norma la pide sobre la chapa)
U_A_AL, U_A_R, U_A_T = SAL_F / F_TH_C, SIG_PL / FSR_R, TAU_F / F_TH_F
CH = [('Bisel, tracción por vuelco (AISC J2.5)', U_AS), ('Bisel, corte (AISC J2.5)', U_AV),
      ('Ala del HEB, flexión local (AISC F11)', U_ALA), ('Metal base junto al bisel (AISC J4.1)', U_MB), ('Bisel, comparación (ISO §6.1, control)', U_ISO),
      ('Fatiga del ala en el pie del bisel (AISC ap. 3, cat. C)', U_A_AL), ('Fatiga de la raíz del bisel (AISC ap. 3, cat. C′)', U_A_R),
      ('Fatiga del bisel, corte (AISC ap. 3, cat. F)', U_A_T),
      ('Fatiga del bisel, tracción (ISO t.21, K3, control)', U_FS), ('Fatiga del bisel, corte (ISO t.24, control)', U_FT),
      ('Fatiga del ala en el pie (ISO t.21, K4, control)', U_FAL)]
GOB = max((i for i in range(len(CH)) if 'control' not in CH[i][0]), key=lambda i: CH[i][1])   # gobierna la norma que rige; la ISO va de control
assert all(x[1] < 1 for x in CH) and LUZ > 0
MPa = lambda x, d=1: fm(x, d) + r"\,\mathrm{MPa}"
MPt = lambda x, d=1: "$" + MPa(x, d) + "$"
kN = lambda x: fm(x / 1e3, 2) + r"\,\mathrm{kN}"
CORTE = r"""\begin{tikzpicture}[x=1.05mm,y=1.05mm,font=\footnotesize]
\fill[gray!15] (-60,-11) rectangle (60,0); \draw (-60,-11) rectangle (60,0); \node[below] at (-35,-11) {ala HEB 120, $t_f=11$};
\fill[gray!35] (-28.6,0) rectangle (28.6,57.15); \draw (-28.6,0) rectangle (28.6,57.15); \node at (0,40) {barra □2¼″};
\foreach \s in {1,-1}{
 \fill[gray!55] (\s*34.6,6.5) -- (\s*34.6,15.9) -- (\s*50.5,15.9) -- (\s*50.5,6.5) -- (\s*44,0) -- (\s*41.1,0) -- cycle;
 \fill[black] (\s*44,0) -- (\s*50.5,6.5) -- (\s*52.5,0) -- cycle; \fill[black] (\s*41.1,0) -- (\s*34.6,6.5) -- (\s*34.6,0) -- cycle;
 \draw (\s*34.6,0) -- (\s*34.6,15.9) -- (\s*50.5,15.9) -- (\s*50.5,6.5);}
\draw[<->] (28.6,22) -- (34.6,22) node[midway,above] {6};
\draw[<->] (34.6,-15) -- (50.5,-15) node[midway,below] {15.9};
\draw[<->] (57,0) -- (57,15.9) node[midway,right] {15.9};
\draw[->,thick,red] (22,15.9) -- (34.6,15.9) node[pos=0,left] {$H$};
\node[above] at (52.5,16.5) {K 2 × 6.5; talón 2.9};
\end{tikzpicture}"""
PLANTA = r"""\begin{tikzpicture}[x=0.55mm,y=0.55mm,font=\footnotesize]
\fill[gray!35] (-20,-28.6) rectangle (240,28.6); \draw (-20,-28.6) -- (240,-28.6) (-20,28.6) -- (240,28.6); \node at (230,0) {barra};
\foreach \s in {1,-1}{\fill[gray!55] (0,\s*34.6) rectangle (200,\s*50.5); \draw (0,\s*34.6) rectangle (200,\s*50.5);
 \draw[line width=1.6pt] (0,\s*50.5) -- (200,\s*50.5) (0,\s*34.6) -- (200,\s*34.6); \draw[line width=1pt] (0,\s*34.6) -- (0,\s*50.5) (200,\s*34.6) -- (200,\s*50.5);}
\draw[<->] (0,62) -- (200,62) node[midway,above] {$L=200$};
\foreach \x in {10,30,...,190}{\draw[->,red] (\x,28.6) -- (\x,33.6);}
\node[red,right] at (205,31) {$H/L$};
\node[right] at (205,50.5) {doble bisel K};
\node[right] at (205,40) {filete 6 en puntas};
\end{tikzpicture}"""
pts = " ".join(f"({k},{v})" for k, v in zip(CV['kappa'], CV['C_t_K4']))
pts3 = " ".join(f"({k},{v})" for k, v in zip(CV['kappa'], CV['C_t_K3']))
GRAF = r"""\begin{tikzpicture}[x=40mm,y=0.4mm,font=\footnotesize]
\draw[->] (-1,0) -- (1.08,0) node[right] {$\kappa$}; \draw[->] (-1,0) -- (-1,130) node[above] {$\sigma_D$ [MPa]};
\foreach \k in {-1,-0.5,0,0.5,1}{\draw (\k,0) -- (\k,-2) node[below] {\k};}
\foreach \v in {0,50,100}{\draw (-1,\v) -- (-1.02,\v) node[left] {\v};}
\draw[thick] plot coordinates {""" + pts + r"""}; \draw[thick,dashed] plot coordinates {""" + pts3 + r"""};
\fill[red] (0,""" + f"{SIG_D3}" + r""") circle (1.2pt) node[above right] {K3: $\sigma_D=""" + fm(SIG_D3, 1) + r"""$};
\fill[red] (0,""" + f"{SIG_D}" + r""") circle (1.2pt) node[above right] {K4: $\sigma_D=""" + fm(SIG_D, 1) + r"""$};
\fill[orange] (0,""" + f"{SAL_F:.2f}" + r""") circle (1.2pt) node[left] {$\sigma_{al,f}=""" + fm(SAL_F, 1) + r"""$};
\fill[blue] (0,""" + f"{SIG_F:.2f}" + r""") circle (1.2pt) node[right] {$\sigma_f=""" + fm(SIG_F, 1) + r"""$};
\end{tikzpicture}"""
_n = ST['nu']
FSL = [0.60 * FEXX * _n / SIG_S, 0.60 * FEXX * _n / TAU_S, FY * _n / SAL_S, FY * _n / SIG_S, NU[c] / U_ISO, 1 / U_A_AL, 1 / U_A_R, 1 / U_A_T, 1 / U_FS, 1 / U_FT, 1 / U_FAL]   # FS limpio: AISC y fatiga 1/DCR; ISO ν/DCR
fil = "".join(("\\textbf{" + n + "}" if i == GOB else n) + " & " + comb + " & " + d + " & " + cp + " & " + (("\\textbf{" + fm(u, 2) + "}") if i == GOB else fm(u, 2)) + " & " + fm(FSL[i], 1) + " & \\okbox\\\\\n"
              for i, ((n, u), comb, d, cp) in enumerate(zip(CH,   # 8 chequeos
              [f"{ST['p']}, LC {ST['lc']}"] * 5 + [f"{FA['p']}, LC {FA['lc']}"] * 6,
              [MPt(SIG_S), MPt(TAU_S), MPt(SAL_S), MPt(SIG_S), MPt(SWCP), MPt(SAL_F), MPt(SIG_PL), MPt(TAU_F), MPt(SIG_F), MPt(TAU_F), MPt(SAL_F)],
              [MPt(RN_S, 0), MPt(RN_V, 0), MPt(RN_AL, 0), MPt(RN_MB, 0), MPt(NU[c] * SA[c], 0), MPt(F_TH_C, 0), MPt(FSR_R), MPt(F_TH_F, 0), MPt(SIG_D3), MPt(TAU_D, 0), MPt(SIG_D)])))
tx = [r"""%% contenido: union, fatiga
\section{Objeto, alcance y revisiones}
Se verifican los topes laterales que guían la barra maciza □2¼″ del carro del redler sobre el ala superior del HEB 120 del puente: la unión soldada de cada tope al ala, el tope y el ala bajo el empuje lateral de las ruedas, en estática y fatiga.

Fuera del alcance: la fatiga del ala del HEB en el extremo de cada tope (ISO 5049-1 t.18, caso 344), que pertenece a la memoria de fatiga del puente; la sujeción vertical de la barra (memoria de la sujeción).
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 2 dic 2026 & Emisión\\
1 & 8 dic 2026 & Emisión\\
2 & 22 dic 2026 & Emisión con cargas RISA V22\\
3 & 28 dic 2026 & Emisión con cargas RISA V26\\
4 & 30 dic 2026 & Cargas RISA V28, giro del carro según D-CR58 y fatiga por AISC\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Rige: cargas y combinaciones tal como las reporta RISA V28 Pistón, ya multiplicadas por $\nu$ (Decisión interna D-65, D-CR46); control de la soldadura (§6.1, tablas 6 y 10) y de la fatiga (§7, tablas 18, 21 y 24)\\
AISC 360-22 & Rige la resistencia y la fatiga (Decisiones internas D-98, D-122 y D-CR18). Fatiga: apéndice 3, §3.3, tabla A-3.1 casos 5.6 y 8.2, ecuaciones A-3-1M a A-3-4M. Resistencia: J2.5 (bisel de penetración parcial), t.J2.1 (garganta efectiva), t.J2.3 (garganta mínima), J4.1 (metal base) y F11 (Decisión interna D-98)\\
IRAM-IAS U 500-503 & F-24 laminado del tope y del ala (Decisión interna D-78, D-94)\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item C-1. Empuje lateral $H$ = mayor $|V_Z|$ de las dos ruedas de un riel o de las dos ruedas de su eje, más el giro del carro, por combinación (Decisión interna D-CR58).
\item C-2. Un solo tope toma todo $H$, repartido a lo largo del tope (la barra es recta y mucho más rígida que el tope) y aplicado en su borde superior, $e=b$; sin reparto con las tope-grapas (Decisión interna D-TR36).
\item C-3. Sección resistente: dos gargantas, una por bisel, de $w=6.5$\,mm cada una por $L$ (profundidad mínima; el plano pide 7\,mm nominal); el talón central máximo $t=b-2w=2.9$\,mm no se cuenta como fundido; se verifica como penetración parcial (AISC t.J2.5); los filetes de las puntas no se cuentan. Soldadura MIG/MAG (GMAW) con mezcla argón--CO$_2$ en posición plana u horizontal: para un bisel a 45° la garganta efectiva es la profundidad del bisel, sin descuento (AISC t.J2.1); mínimo de la t.J2.3 para el ala de 11\,mm: 5\,mm (Decisiones internas D-TR38 y D-TR39).
\item C-4. ISO §6.1 con la fila «K-weld, current quality» de la tabla 10: el talón de 2.9\,mm queda por debajo de los 3\,mm y de $0.2\,b$ que la tabla 9 admite sin soldar en la raíz; F-24 entra por la columna Fe 360 (mismo $R_{p0.2}$; $R_m$ mínimo 340 contra 360) (Decisiones internas D-78 y D-TR39).
\item C-7. Fatiga por AISC, apéndice 3, con las fuerzas del caso I sin $\nu$ y el rango de 0 al máximo. Pie del bisel sobre el ala y sobre el tope: categoría C del caso 5.6, con el umbral de vida indefinida. Raíz del bisel: categoría C′ del mismo caso, que no tiene umbral; se cuentan 2 ruedas por pasada y 1.2 millones de pasadas en la vida (Decisión interna D-125). Corte en la garganta: categoría F, caso 8.2, con su umbral. La asignación de casos es la Interpretación I-TB1.
\item C-5. Control de fatiga por ISO §7 con las mismas fuerzas; clase C, la más severa del §7.2.1 (lado seguro); cada tope recibe empuje solo hacia afuera: $\kappa=0$. Doble bisel: casos 351 y 352 de la tabla 18 («Double bevel continuous welds perpendicular to the stress direction between parts which cross» y «Double bevel continuous weld connecting parts submitted to bending and shearing stresses»), los dos K3, con solo inspección visual (Decisión interna D-TR41); tracción contra la tabla 21 y corte contra la tabla 24, por separado. Ala del HEB en el pie del bisel: flexión local transversal contra K4 de la tabla 21 (lado seguro) (Decisión interna D-TR36).
\item C-6. La soldadura del lado de la barra queda enrasada con la cara interior del tope, para que la barra no apoye sobre ella; los topes se sueldan sin la barra puesta, ubicados con plantilla (Decisión interna D-TR39).
\end{itemize}

\section{Datos de entrada}
\begin{center}""" + CORTE + r"""\\[2pt]{\footnotesize Corte transversal en un par de topes (mm). Doble bisel de 6.5 mm por lado; la soldadura interior queda enrasada con la cara del tope.}\\[6pt]
""" + PLANTA + r"""\\[2pt]{\footnotesize Planta de un tope (mm): empuje repartido y soldaduras. Pares cada 1212.5\,mm a lo largo del riel (D-TR48).}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$b$ & Lado del tope □⅝″ (ancho y alto) & """ + fm(B, 2) + r"""\,mm & Decisión interna D-TR35\\
$L$ & Largo del tope & """ + fm(L, 0) + r"""\,mm & Decisión interna D-TR35\\
$l$ & Luz entre barra y tope, por lado & """ + fm(LUZ, 0) + r"""\,mm & Decisión interna D-TR35\\
$F_{EXX}$ & Metal de aporte clase 70 (alambre MIG/MAG) & """ + fm(FEXX, 0) + r"""\,MPa & Decisión interna D-94\\
$F_u$ & Resistencia a tracción mínima de F-24 & """ + fm(FU, 0) + r"""\,MPa & Norma (IRAM-IAS U 500-503 t.1)\\
$z_p$ & Filete de las puntas & """ + fm(W_P, 0) + r"""\,mm & Decisión interna D-TR35\\
$t_f$ & Espesor del ala del HEB 120 & """ + fm(T_F, 0) + r"""\,mm & CAD (STEP 10.03)\\
$F_y$ & F-24 laminado, $e\le16$ & """ + fm(FY, 0) + r"""\,MPa & Norma (IRAM-IAS U 500-503 t.1)\\
$\sigma_a$ & Admisible Fe 360, caso """ + c + r""" & """ + fm(SA[c], 0) + r"""\,MPa & Norma (ISO t.6)\\
$\sigma_{w},\ \tau_{w}$ & Admisibles de soldadura, caso """ + c + r""" & """ + fm(SWT[c], 0) + " / " + fm(SWS[c], 0) + r"""\,MPa & Norma (ISO t.10)\\
$\sigma_D$ & Fatiga, clase C, Fe 360, $\kappa=0$: K3 (doble bisel) / K4 (ala) & """ + fm(SIG_D3, 1) + " / " + fm(SIG_D, 1) + r"""\,MPa & Norma (ISO t.21, pág. 36)\\
$\tau_D$ & Fatiga en corte, clase C, $\kappa=0$ & """ + fm(TAU_D, 0) + r"""\,MPa & Norma (ISO t.24, pág. 39)\\
\bottomrule\end{tabularx}\end{center}

\section{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Símbolo & Significado & Unidad & Origen\\\midrule
$H,\ H_f$ & Empuje lateral sobre un tope, estático ($\times\nu$) y de fatiga (caso I, sin $\nu$) & N & Modelo estructural; D-TR22\\
$V_Z,\ H_g$ & Empuje de la rueda en RISA; empuje por el giro del carro & N & Modelo estructural; D-CR58\\
$e$ & Altura de aplicación de $H$ sobre el ala ($=b$) & mm & Decisión interna D-TR35\\
$M$ & Par de vuelco del tope, $H\,e$ & N\,mm & Equilibrio del tope\\
$w$ & Garganta efectiva de cada bisel: su profundidad & """ + fm(W_E, 1) + r"""\,mm & Decisión interna D-TR39\\
$t$ & Talón central sin soldar, $b-2w$ & """ + fm(RAIZ, 2) + r"""\,mm & Decisión interna D-TR39\\
$\sigma,\ \tau$ & Tracción y corte en la garganta $w\times L$ del bisel & MPa & AISC t.J2.5\\
$\sigma_{al,f}$ & Flexión local del ala con $H_f$ & MPa & ISO §7\\
$\sigma_{al}$ & Flexión local del ala del HEB & MPa & AISC F11\\
$\sigma_{wcp}$ & Tensión de comparación de la soldadura & MPa & ISO §6.1\\
$\sigma_f,\ \tau_f$ & Tracción y corte de fatiga & MPa & ISO §7\\
$\nu$ & Coeficiente de amplificación (1,5 / 1.33 / 1,2) & --- & Norma (ISO §5)\\
$\kappa$ & Relación entre tensión mínima y máxima del ciclo & --- & Norma (ISO §7)\\
$\phi$ & Factor de resistencia AISC (garganta: 0.80 tracción, 0.75 corte; metal base 0.90 fluencia y 0.75 rotura; flexión del ala 0,90) & --- & Norma (AISC t.J2.5, J4.1, F1)\\
\bottomrule\end{tabularx}\end{center}

\section{Resumen de verificaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l r r r r c@{}}\toprule
Verificación & Combinación & Demanda & Capacidad & DCR & FS & \\\midrule
""" + fil + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize FS: factor de seguridad global limpio, sin $\nu$ ni $\phi$ que se puedan sacar: AISC: resistencia nominal sin $\phi$ sobre la tensión sin $\nu$; ISO $\nu/\mathrm{DCR}$; fatiga $1/\mathrm{DCR}$ (ya sin $\nu$).}

\section{Demanda}
"""]
tx.append(paso('Empuje lateral, estática', al(r"H=|V_Z|+H_g", r"H=" + kN(ST['Hr']) + "+" + kN(ST['hg']), r"H=\boxed{" + kN(ST['H']) + r"}\quad(H/\nu=" + kN(ST['H'] / ST['nu']) + ")"),
               f"Modelo estructural RISA V28 Pistón: {ST['p']}, LC {ST['lc']}, caso {c}, riel {ST['riel']}", 'Mayor empuje de una sola combinación, con $\\nu$ (C-1).'))
tx.append(paso('Empuje lateral, fatiga', al(r"H_f=\frac{H}{\nu}", r"H_f=\frac{" + kN(FA['H']) + "}{" + fm(FA['nu'], 1) + "}", r"H_f=\boxed{" + kN(FA['H'] / FA['nu']) + "}"),
               f"Modelo estructural: {FA['p']}, LC {FA['lc']}, caso I", 'Fuerzas del caso I sin $\\nu$ (ISO §7; C-5).'))
tx.append(paso('Par de vuelco', al(r"M=H\,e", r"M=" + fm(ST['H'], 0) + r"\cdot" + fm(E, 2) + r"=\boxed{" + fm(M_S / 1e3, 1) + r"\,\mathrm{kN\,mm}}"), 'Equilibrio del tope; C-2', 'El empuje en el borde superior da el mayor brazo.'))
def tope(rojo='', ancho=3.6, fz=False):
    """Corte del tope sobre el ala: cuadrado, dos biseles y ala. rojo: parte que se verifica."""
    e = es.E(ancho, -22, 30, 'tope'); b = B
    e.rer(-20, -T_F, 28, 0).rec(0, 0, b, b)
    for x, sg in ((0, 1), (b, -1)): e.pol([(x, 0), (x + sg * BISEL, 0), (x, BISEL)], f='fill=black!55')
    if 'bisel' in rojo: [e.pol([(x, 0), (x + sg * BISEL, 0), (x, BISEL)], c=es.R, f='fill=red!60') for x, sg in ((0, 1), (b, -1))]
    if 'ala' in rojo: e.rec(-6, -T_F, b + 6, 0, c=es.R)
    if 'base' in rojo: e.linea((0, 0), (0, BISEL), c=es.R, e='very thick').linea((b, 0), (b, BISEL), c=es.R, e='very thick')
    if fz: e.fle((-14, b - 1), (0, b - 1), '$H$')
    return e
def f_dcl():
    e = tope(ancho=6.5, fz=True); b = B
    e.fle((1.5, -9), (1.5, 0), c=es.Z).fle((b - 1.5, 0), (b - 1.5, -9), c=es.Z).tex(b / 2, -13, 'par $M=H\\,e$ en los biseles', 'north', es.Z).fle((b + 9, 2), (b, 2), c=es.Z).tex(b + 10, 2, '$H$', 'west', es.Z)
    return '% esq:dcl\n' + e.out()
tx.append(r"\begin{center}" + '\n' + f_dcl() + r"\end{center}{\footnotesize Cuerpo libre del tope, en corte. Rojo: empuje de la barra. Azul: lo que devuelven los dos biseles.}" + '\n\n')
tx.append(r"\section{Verificaciones}" + "\n")
PIC = ['bisel', 'bisel', 'ala', 'base', 'bisel', 'ala', 'bisel', 'bisel', 'bisel', 'bisel', 'ala']
def completar(t):
    """Cada verificación lleva su dibujo, con la parte que se verifica en rojo."""
    from control_memoria import args
    out, i = [], 0
    for k, m in enumerate(re.finditer(r'\\chequeo(?![a-zA-Z])', t)):
        j = args(t, m.end(), 6)[1]; out.append(t[i:j] + r'\begin{center}' + tope(PIC[k], fz=True).out() + r'\end{center}' + '\n'); i = j
    return ''.join(out) + t[i:]
tx.append(chequeo(CH[0][0], f"{ST['p']}, LC {ST['lc']}", MPt(SIG_S), MPt(RN_S, 0), U_AS))
tx.append(paso('Tracción en la garganta del bisel', al(r"\sigma=\frac{6\,M\,b}{L\,(b^3-t^3)}", r"\sigma=\frac{6\cdot" + fm(M_S, 0) + r"\cdot" + fm(B, 2) + "}{" + fm(L, 0) + r"\cdot(" + fm(B, 2) + "^3-" + fm(RAIZ, 2) + r"^3)}=\boxed{" + MPa(SIG_S, 1) + r"}\le\phi\,0.60\,F_{EXX}=0.80\cdot0.60\cdot" + fm(FEXX, 0) + "=" + MPa(RN_S, 0)),
               'AISC 360-22 t.J2.5, penetración parcial, tracción normal al eje; C-3', 'Flexión de las dos gargantas por el par de vuelco: sección $b\\times L$ sin el talón central $t\\times L$.'))
tx.append(chequeo(CH[1][0], f"{ST['p']}, LC {ST['lc']}", MPt(TAU_S), MPt(RN_V, 0), U_AV))
tx.append(paso('Corte en la garganta del bisel', al(r"\tau=\frac{H}{2\,w\,L}", r"\tau=\frac{" + fm(ST['H'], 0) + r"}{2\cdot" + fm(W_E, 2) + r"\cdot" + fm(L, 0) + r"}=\boxed{" + MPa(TAU_S, 2) + r"}\le\phi\,0.60\,F_{EXX}=0.75\cdot0.60\cdot" + fm(FEXX, 0) + "=" + MPa(RN_V, 0)),
               'AISC 360-22 t.J2.5, penetración parcial, corte', 'Corte directo repartido en la garganta.'))
tx.append(chequeo(CH[2][0], f"{ST['p']}, LC {ST['lc']}", MPt(SAL_S), MPt(RN_AL, 0), U_ALA))
tx.append(paso('Flexión local del ala', al(r"\sigma_{al}=\frac{6\,H\,(e+t_f/2)/L}{t_f^{\,2}}", r"\sigma_{al}=\frac{6\cdot" + fm(ST["H"] * (E + T_F / 2) / L, 0) + "}{" + fm(T_F, 0) + r"^2}=\boxed{" + MPa(SAL_S, 1) + r"}\le\phi\,F_y=" + MPa(RN_AL, 0)),
               'AISC 360-22 F11 con el módulo elástico de una franja unitaria (lado seguro; D-TR36)', 'El par respecto del plano medio del ala, por unidad de largo, entra al ala como franja de ancho unitario.'))
tx.append(chequeo(CH[3][0], f"{ST['p']}, LC {ST['lc']}", MPt(SIG_S), MPt(RN_MB, 0), U_MB))
tx.append(paso('Metal base en la cara de fusión', al(r"\sigma\le\min(0.90\,F_y;\ 0.75\,F_u)", r"\sigma=\boxed{" + MPa(SIG_S, 1) + r"}\le\min(0.90\cdot" + fm(FY, 0) + r";\ 0.75\cdot" + fm(FU, 0) + ")=" + MPa(RN_MB, 0)),
               'AISC 360-22 t.J2.5 y J4.1: fluencia (a) y rotura (b); $F_y$ y $F_u$ de IRAM-IAS U 500-503', 'Se toma la tensión de la garganta, mayor que la de la cara de fusión (lado seguro).'))
tx.append(chequeo(CH[4][0], f"{ST['p']}, LC {ST['lc']}", MPt(SWCP), MPt(NU[c] * SA[c], 0), U_ISO))
tx.append(paso('Tensión de comparación', al(r"\sigma_{wcp}=\sqrt{\left(\sigma\,\frac{\sigma_a}{\sigma_w}\right)^2+2\left(\tau\,\frac{\sigma_a}{\tau_w}\right)^2}\le\nu\,\sigma_a",
               r"\sigma_{wcp}=\sqrt{\left(" + fm(SIG_S, 2) + r"\cdot\frac{" + fm(SA[c], 0) + "}{" + fm(SWT[c], 0) + r"}\right)^2+2\left(" + fm(TAU_S, 2) + r"\cdot\frac{" + fm(SA[c], 0) + "}{" + fm(SWS[c], 0) + r"}\right)^2}=\boxed{" + MPa(SWCP, 1) + r"}\le" + MPa(NU[c] * SA[c], 0)),
               f'ISO 5049-1 §6.1, t.6 y t.10 (Fe 360, caso {c}); C-4', 'Esfuerzo con $\\nu$ contra la admisible sin dividir por $\\nu$; el corte se lleva a la escala de $\\sigma_a$ como la tracción (lado seguro).'))
tx.append(chequeo(CH[5][0], f"{FA['p']}, LC {FA['lc']}", MPt(SAL_F), MPt(F_TH_C, 0), U_A_AL))
tx.append(paso('Rango de tensión del ala en el pie del bisel', al(r"\sigma_{al,f}=\frac{6\,H_f\,(e+t_f/2)/L}{t_f^{\,2}}", r"\sigma_{al,f}=\frac{6\cdot" + fm(FA["H"] / FA["nu"] * (E + T_F / 2) / L, 0) + "}{" + fm(T_F, 0) + r"^2}=\boxed{" + MPa(SAL_F, 1) + r"}\le F_{TH}=" + MPa(F_TH_C, 0)),
               'AISC 360-22 ap. 3 §3.3(a) y t.A-3.1 caso 5.6, categoría C; C-7', 'Flexión local del ala en el pie de la soldadura, de 0 al máximo en cada pasada. Por debajo del umbral la vida es indefinida.'))
tx.append(chequeo(CH[6][0], f"{FA['p']}, LC {FA['lc']}", MPt(SIG_PL), MPt(FSR_R), U_A_R))
tx.append(paso('Rango de tensión en la sección del tope', al(r"\sigma_{f}=\frac{6\,H_f\,e}{L\,b^{2}}", r"\sigma_{f}=\frac{6\cdot" + fm(FA['H'] / FA['nu'], 0) + r"\cdot" + fm(E, 2) + "}{" + fm(L, 0) + r"\cdot" + fm(B, 2) + r"^2}=\boxed{" + MPa(SIG_PL, 1) + "}"),
               'AISC 360-22 ap. 3 §3.3(c)(2)', 'La norma pide la tensión sobre la sección de la chapa que tira, sin descontar el talón.'))
tx.append(paso('Reducción por la raíz sin soldar', al(r"R_{PJP}=\frac{1.12-1.01\,(2a/t_p)+1.24\,(w/t_p)}{t_p^{\,0.167}}\le1", r"R_{PJP}=\frac{1.12-1.01\cdot" + fm(RAIZ, 2) + "/" + fm(B, 2) + r"+0}{" + fm(B, 2) + r"^{0.167}}=\boxed{" + fm(R_PJP, 3) + "}"),
               'AISC 360-22 ap. 3, ec. A-3-4M', '$2a$ es el talón central sin soldar y $t_p$ el espesor del tope; no hay filete de refuerzo ($w=0$).'))
tx.append(paso('Rango admisible en la raíz', al(r"F_{SR}=6900\,R_{PJP}\left(\frac{4.4}{n_{SR}}\right)^{0.333}", r"F_{SR}=6900\cdot" + fm(R_PJP, 3) + r"\left(\frac{4.4}{" + fm(N_SR / 1e6, 1) + r"\cdot10^{6}}\right)^{0.333}=\boxed{" + MPa(FSR_R, 1) + r"}\ge\sigma_f"),
               'AISC 360-22 ap. 3, ec. A-3-3M, categoría C′; C-7', 'Sin umbral: depende de los ciclos. $n_{SR}=2\\cdot1.2\\cdot10^{6}$.'))
tx.append(chequeo(CH[7][0], f"{FA['p']}, LC {FA['lc']}", MPt(TAU_F), MPt(F_TH_F, 0), U_A_T))
tx.append(paso('Rango de corte en la garganta', al(r"\tau_f=\frac{H_f}{2\,w\,L}", r"\tau_f=\frac{" + fm(FA['H'] / FA['nu'], 0) + r"}{2\cdot" + fm(W_E, 2) + r"\cdot" + fm(L, 0) + r"}=\boxed{" + MPa(TAU_F, 2) + r"}\le" + MPa(F_TH_F, 0)),
               'AISC 360-22 ap. 3 §3.3(b), ec. A-3-2M, y t.A-3.1 caso 8.2, categoría F; C-7', 'El menor rango admisible de la categoría F es 55\\,MPa.'))
tx.append(chequeo(CH[8][0], f"{FA['p']}, LC {FA['lc']}", MPt(SIG_F), MPt(SIG_D3), U_FS))
tx.append(paso('Fatiga del bisel en tracción', al(r"\sigma_f=\frac{6\,H_f\,e\,b}{L\,(b^3-t^3)}", r"\sigma_f=\frac{6\cdot" + fm(FA['H'] / FA['nu'], 0) + r"\cdot" + fm(E, 2) + r"\cdot" + fm(B, 2) + "}{" + fm(L, 0) + r"\cdot(" + fm(B, 2) + "^3-" + fm(RAIZ, 2) + r"^3)}=\boxed{" + MPa(SIG_F, 1) + r"}\le\sigma_D=" + MPa(SIG_D3)),
               'ISO 5049-1 §7, t.18 caso 351 (K3), t.21 clase C, $\\kappa=0$; Decisión interna D-TR41', 'De 0 al máximo en cada pasada (C-5).'))
tx.append(r"\begin{center}" + "\n% esq:fatiga\n" + GRAF + r"\\[2pt]{\footnotesize ISO 5049-1 t.21, clase C, Fe 360: K3 (trazo) con el punto del bisel (azul) y K4 (línea llena) con el punto del ala (naranja).}\end{center}" + "\n")
tx.append(chequeo(CH[9][0], f"{FA['p']}, LC {FA['lc']}", MPt(TAU_F), MPt(TAU_D, 0), U_FT))
tx.append(paso('Fatiga del bisel en corte', al(r"\tau_f=\frac{H_f}{2\,w\,L}", r"\tau_f=\frac{" + fm(FA['H'] / FA['nu'], 0) + r"}{2\cdot" + fm(W_E, 2) + r"\cdot" + fm(L, 0) + r"}=\boxed{" + MPa(TAU_F, 2) + r"}\le\tau_D=" + MPa(TAU_D, 0)),
               'ISO 5049-1 §7, t.24 clase C, $\\kappa=0$', 'Corte por separado (C-5).'))
tx.append(chequeo(CH[10][0], f"{FA['p']}, LC {FA['lc']}", MPt(SAL_F), MPt(SIG_D), U_FAL))
tx.append(paso('Fatiga del ala en el pie del bisel', al(r"\sigma_{al,f}=\frac{6\,H_f\,(e+t_f/2)/L}{t_f^{\,2}}", r"\sigma_{al,f}=\frac{6\cdot" + fm(FA["H"] / FA["nu"] * (E + T_F / 2) / L, 0) + "}{" + fm(T_F, 0) + r"^2}=\boxed{" + MPa(SAL_F, 1) + r"}\le\sigma_D=" + MPa(SIG_D)),
               'ISO 5049-1 §7, t.21 clase C, K4, $\\kappa=0$ (lado seguro; C-5)', 'Flexión local transversal del ala en el pie de la soldadura.'))
tx.append(r"""\section{Detalle y piezas}
\begin{center}\small\begin{tabular}{@{}llr@{}}\toprule Pieza & Medidas [mm] & Cantidad\\\midrule
Tope, cuadrado F-24 & □⅝″ × 200 & 2 cada 1212.5\,mm de riel\\\bottomrule\end{tabular}\end{center}
\begin{itemize}\itemsep0pt
\item Doble bisel (K) a 45° de 7\,mm por lado (mínimo 6,5), con talón central de 1.9\,mm (máximo 2,9), a lo largo de los 200\,mm; filete 6 en las dos puntas. Proceso MIG/MAG con mezcla argón--CO$_2$, en posición plana u horizontal.
\item Soldadura interior enrasada con la cara interior del tope (se amola lo que sobresalga); luz de """ + fm(LUZ, 0) + r"""\,mm entre barra y tope. Los topes se sueldan sin la barra puesta, ubicados con plantilla.
\end{itemize}

\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item Interpretación I-TB1, a confirmar: la tabla A-3.1 del AISC no trae un tope lateral soldado al ala. Se asigna el caso 5.6 (junta de penetración parcial transversal a la tensión: pie en categoría C y raíz en C′) al doble bisel, el mismo caso al ala en el pie de la soldadura y el caso 8.2 (categoría F) al corte en la garganta.
\item Sin supuestos abiertos de datos. En el control por ISO, los casos 351 y 352 de la tabla 18 y la fila «K-weld» de la tabla 10 se aplican con solo inspección visual, sin el ensayo no destructivo de laminación del ala que la tabla 9 pide para la «K-weld» (Decisión interna D-TR41).
\item Efectos locales en el alma del HEB 120 (flexión transversal bajo el empuje lateral de la rueda): fuera del alcance de esta memoria. El empuje está aplicado sobre el HEB en el Modelo estructural y el HEB lleva rigidizadores; los efectos locales quedan fuera del alcance de esta memoria (Decisión interna D-TR40).
\item Combinar la flexión local del ala con la tensión longitudinal global del HEB 120 (RISA) y la fatiga del ala en el extremo de cada tope (caso 344): memoria de fatiga del puente.
\end{itemize}
""")
porta = portada([(x[0], x[1]) for x in CH], GOB, [('Cargas', 'ISO 5049-1:1994, RISA V28 Pistón'), ('Resistencia y fatiga', 'AISC 360-22 (LRFD y apéndice 3); ISO de control')],
                'memorias/topes-barra-rodadura/rev-3/calc.py', '')
vals = dict(titulo='Topes laterales de la barra del carro', subtitulo='Scrapper · cuadrado ⅝″ soldado al ala del HEB 120 con doble bisel',
            titulo_corto='Topes de la barra del carro', rev='4', fecha='30 de diciembre de 2026')
fc.CAB += es.MACRO
rc, err, ovf = documento(HERE, 'memoria-topes-barra-rodadura', vals, porta, completar("".join(tx)))
print('pdflatex', rc, err[:3], 'overfull', ovf, [(n[:22], round(u, 2)) for n, u in CH])
print('AVISOS', es.AVISOS)
sys.exit(subprocess.run([sys.executable, str(SK / 'control_memoria.py'), str(HERE / 'memoria-topes-barra-rodadura.tex')]).returncode)
