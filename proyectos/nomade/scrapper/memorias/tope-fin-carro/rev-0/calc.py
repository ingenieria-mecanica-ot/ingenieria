"""Memoria del tope de fin de carrera del carro del redler: chapa 1 1/4" x 120 soldada con filete z8 en el contorno
de la punta del HEB 120 del puente, contra el frente de la carcasa del bloque de rueda Demag DRS 200 (Decisión interna D-TR49).
Formato C (D-89, D-95). Fuerza: ISO 5049-1 §3.3.4 (mu = 0,25) sobre la mayor suma de las 2 ruedas de un riel de RISA V19_Roz
dividida por nu (criterios del tope de fin de vía del puente, D-TR13 / D-TR33). Sin efecto paragolpes (§3.3.7, v < 0,5 m/s).
Resistencias AISC 360-22 LRFD (D-98): F11, J2.4, J4.1, J4.2, H1.1; control ISO 5049-1 §5.3 y §6.1 lado a lado (D-65).
Unidades: N, mm, MPa. Uso: python3 calc.py"""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
from fc import fm, paso, chequeo, al, portada, documento

# ---------------- demanda: cargas de rueda del carro, RISA V19_Roz (vínculos M508–M511; lectura de la memoria de potencia del carro)
C = json.load(open(HERE.parents[1] / 'potencia-traslacion-carro/rev-0/cargas_carro_v19v2.json'))
def NU(lc):
    if 94 <= lc <= 96: return 1.0                      # servicio
    return 1.5 if lc < 18 else 1.33 if lc < 54 else 1.2 if lc < 69 else 1.33   # I, II, III, II con rozamiento (97–132)
CASO = lambda lc: 'servicio' if 94 <= lc <= 96 else 'I' if lc < 18 else 'II' if lc < 54 else 'III' if lc < 69 else 'II'
RIEL = {'z = +750': ('M508', 'M511'), 'z = -750': ('M509', 'M510')}
FILAS = [dict(P=(C[pos]['E'][a][lcs]['I'][0] + C[pos]['E'][b][lcs]['I'][0]) / NU(int(lcs)), pos=pos, lc=int(lcs), caso=CASO(int(lcs)), riel=riel)
         for pos in C for lcs in C[pos]['E']['M508'] for riel, (a, b) in RIEL.items()]
PR = max(FILAS, key=lambda d: d['P'])
PR2 = max((d for d in FILAS if d['lc'] not in (54, 55)), key=lambda d: d['P'])     # sin la punta del redler apoyada (BLC 25)
MU_BLOQ = 0.25                    # ISO 5049-1 §3.3.4
F = MU_BLOQ * PR['P'] * 1e3       # N, sin ν
NU_III = 1.2                      # ISO §5.3, caso III (D-65: la demanda lleva el ν de la ISO)
FU_T = NU_III * F
# velocidad: motorreductor Lentax F1T3 (memoria de potencia del carro): 1420 rpm a 50 Hz, i = 49,64, rueda Ø200
V50 = 1420.0 / 49.64 * math.pi * 0.200 / 60
F_LIM = 60.0                      # Hz, Supuesto S-056 (como el puente, S-T11)
V_MAX = V50 * F_LIM / 50.0
assert V_MAX < 0.5

# ---------------- geometría y material
H, BF, TF, TW, RR = 120.0, 120.0, 11.0, 6.5, 12.0    # HEB 120: h, b, t_f, t_w (CAD, STEP 10.03); r (Fabricante, catálogo HEB)
A_HEB, ZX_HEB, SX_HEB = 3400.0, 165.2e3, 144.1e3     # mm², mm³ (Fabricante, catálogo HEB 120)
HB = 57.15                       # barra □2¼″ sobre el ala (CAD)
Z_CARC = 100.0 - 93.2            # luz carcasa DRS 200–cabeza de la barra (Fabricante, STEP: rodadura Ø200, carcasa hasta −93,2 del eje)
L_CARC, R_PEST = 170.0, 123.6    # eje de la rueda a la cara de la carcasa; radio de la pestaña (Fabricante, STEP)
L_LIBRE = 100.0                  # HEB sin barra en la punta (CAD, D-TR48)
T, B = 31.75, 120.0              # chapa 1¼″ × 120 (D-TR49): ancho del ala, para que el brazo de la garra del carro pase por fuera
E, E_INF = 120.0, 15.0           # chapa sobre el ala superior y bajo el ala inferior (D-TR49)
HP = H + E + E_INF               # alto total de la chapa
W = 8.0                          # filete z8 en el contorno del HEB (D-TR49)
A_G = 0.707 * W
FY, FU = 225.0, 340.0            # chapa F-24, 16 < e ≤ 40 (IRAM-IAS U 500-503 t.1; C-5 del tope del puente)
FY16 = 235.0                     # HEB 120, e ≤ 16 (ídem)
FEXX = 480.0                     # alambre clase 70
PHI_B, PHI_V, PHI_W, PHI_R, PHI_C = 0.90, 1.00, 0.75, 0.75, 0.90
SA_III, SA_III16 = FY / NU_III, FY16 / NU_III       # ISO §5.3: σa = Rp0,2/ν
SW_TRAC = 153.0 / 275.0 * FY     # ISO tabla 10, filete, caso III, escalada con la fluencia del espesor (Interpretación I-7, D-TR14)
assert L_CARC > L_LIBRE and L_CARC - R_PEST > 0 and E > HB + Z_CARC

# ---------------- verificaciones
# 1) chapa: flexión en la línea del ala superior (F11)
MU_P = FU_T * E
ZP, SP = B * T ** 2 / 4, B * T ** 2 / 6
MN = min(FY * ZP, 1.5 * FY * SP)                                  # AISC 360-22 (F11-1)
U_FLEX = MU_P / (PHI_B * MN)
I_FLEX = (F * E / SP) / SA_III
# 2) chapa: corte
VN = 0.6 * FY * B * T
U_CORTE = FU_T / (PHI_V * VN)
I_CORTE = (1.5 * F / (B * T)) / (SA_III / math.sqrt(3))
# 3) filete en el contorno: grupo de líneas, método elástico, tracción + momento respecto del baricentro del HEB (C-4)
L_INT = (BF - TW - 2 * RR) / 2
LIN = [(BF, H / 2)] * 2 + [(L_INT, H / 2 - TF)] * 4               # caras exteriores e interiores de las alas (largo, |y|)
L_PUNTA = 0.0                                                    # puntas de ala a ras de la chapa: sin filete (sin rincón)
L_ALMA = H - 2 * TF - 2 * RR                                     # cada cara del alma
LW = sum(l for l, _ in LIN) + 2 * L_ALMA
IW = sum(l * y ** 2 for l, y in LIN) + 2 * L_ALMA ** 3 / 12
M_W = FU_T * (H / 2 + E)
Q_U = FU_T / LW + M_W * (H / 2) / IW                             # N/mm, fibra superior
RW = PHI_W * 0.6 * FEXX * A_G                                    # sin aumento direccional (C-4)
U_FIL = Q_U / RW
I_FIL = (Q_U / NU_III / A_G) / SW_TRAC
# 4) metal base: alma del HEB con un filete en cada cara (lado seguro: q de la fibra superior)
Q_ALMA = 2 * Q_U
R_ALMA_Y, R_ALMA_R = PHI_B * FY16 * TW, PHI_R * FU * TW           # J4.1 (a) y (b), por mm
U_ALMA = Q_ALMA / min(R_ALMA_Y, R_ALMA_R)
I_ALMA = (Q_ALMA / NU_III / TW) / SA_III16
# 5) HEB 120 en la punta: tracción y flexión (H1.1); la fuerza entra 180 mm sobre su eje (C-6)
PU_H, MU_H = FU_T, FU_T * (H / 2 + E)
PN_H, MN_H = PHI_B * FY16 * A_HEB, PHI_B * FY16 * ZX_HEB
R_H = PU_H / PN_H
U_HEB = R_H + 8 / 9 * MU_H / MN_H if R_H >= 0.2 else R_H / 2 + MU_H / MN_H
I_HEB = (F / A_HEB + F * (H / 2 + E) / SX_HEB) / SA_III16

CH = [  # (título, DCR, φ, control ISO)
    ('Chapa: flexión sobre el ala (AISC F11)', U_FLEX, PHI_B, I_FLEX),
    ('Chapa: corte (AISC J4.2)', U_CORTE, PHI_V, I_CORTE),
    ('Filete chapa–HEB (AISC J2.4)', U_FIL, PHI_W, I_FIL),
    ('Metal base: alma del HEB (AISC J4.1)', U_ALMA, PHI_B if R_ALMA_Y <= R_ALMA_R else PHI_R, I_ALMA),
    ('HEB 120 en la punta: tracción y flexión (AISC H1.1)', U_HEB, PHI_B, I_HEB)]
GOB = max(range(len(CH)), key=lambda i: max(CH[i][1], CH[i][3]))
assert all(max(c[1], c[3]) < 1 for c in CH)

def kN(x, d=1): return fm(x / 1e3, d) + r"\,\mathrm{kN}"
COMB = f"{PR['pos'].title()}, LC {PR['lc']}"

# ---------------- esquema: vista lateral de la punta (mm); x a lo largo del riel desde la punta del HEB, y desde la cara superior del ala
YC = HB + Z_CARC; YR = HB + 100
ESQ = r"""\begin{tikzpicture}[x=0.26mm,y=0.26mm,font=\scriptsize]
\fill[gray!18] (-300,-120) rectangle (0,0); \draw (-300,-120) -- (0,-120) -- (0,0) -- (-300,0); \draw (-300,-11) -- (0,-11) (-300,-109) -- (0,-109);
\fill[gray!40] (-300,0) rectangle (-100,57.15); \draw (-300,0) -- (-100,0) -- (-100,57.15) -- (-300,57.15);
\fill[black!70] (0,-135) rectangle (31.75,120);
\draw[thick] (-340,""" + f"{YC:.1f}" + r""") rectangle (0,""" + f"{YC + 231.2:.1f}" + r""");
\draw (-170,""" + f"{YR:.1f}" + r""") circle (100); \draw[dashed] (-170,""" + f"{YR:.1f}" + r""") circle (123.6);
\draw[dash dot,red!70!black] (-170,40) -- (-170,""" + f"{YC + 240:.0f}" + r""");
\draw[-latex,red,thick] (-60,105) -- (-2,105); \node[red,above] at (-30,105) {$F$};
\node[anchor=west] at (-335,""" + f"{YC + 215:.0f}" + r""") {carcasa DRS 200};
\node at (-210,-60) {HEB 120}; \node at (-205,28) {barra □2¼″};
\draw[thin] (31.75,-60) -- (95,-60) -- (130,-60); \node[above] at (122,-60) {z8}; \node[anchor=west] at (40,-82) {contorno del HEB};
\node[anchor=west] at (40,-110) {chapa 1¼″ × 120};
\foreach \x in {-170,-100,0} \draw[thin] (\x,-140) -- (\x,-200);
\draw[|<->|,thin] (-170,-170) -- node[below] {170} (0,-170); \draw[|<->|,thin] (-100,-195) -- node[below] {100} (0,-195);
\draw[|<->|,thin] (60,0) -- node[right] {120} (60,120); \draw[|<->|,thin] (60,-135) -- node[right] {15} (60,-120);
\draw[|<->|,thin] (0,140) -- node[above] {31,75} (31.75,140);
\draw[|<->|,thin] (-120,57.15) -- node[left] {6,8} (-120,""" + f"{YC:.1f}" + r""");
\end{tikzpicture}"""

FSL = [NU_III / (c[1] * c[2]) for c in CH]
tx = [r"""\section{Objeto, alcance y revisiones}
Se verifica el tope de fin de carrera del carro del redler en cada punta del riel del carro: una chapa soldada a la punta del HEB 120 del puente que frena el bloque de rueda Demag DRS 200 por el frente de su carcasa. Hay un tope por riel y por punta (4 por puente).

Fuera del alcance: el bloque DRS 200 (Fabricante) y la testera del carro.
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 16 dic 2026 & Emisión\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Rige: cargas; bloqueo de la traslación §3.3.4 ($\mu=0{,}25$), caso III con $\nu=1{,}2$ (§5.3); efecto paragolpes §3.3.7. Control lado a lado: $\sigma_a=R_{p0,2}/\nu$ (§5.3) y filetes por la tabla 10 (Decisión interna D-65)\\
AISC 360-22 & Resistencias LRFD: F11, H1.1, J2.4, J4.1 y J4.2 (Decisión interna D-98)\\
IRAM-IAS U 500-503 & F-24, tabla 1: chapa $16<e\le40$, HEB $e\le16$\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item C-1. La llegada al tope con los motores andando se toma como el bloqueo de la traslación de ISO §3.3.4 (caso III): la fuerza es $\mu P$ con $\mu=0{,}25$ (Interpretación I-2, Decisión interna D-TR13). No hay efecto paragolpes (§3.3.7): la velocidad no llega a 0,5\,m/s (paso «Velocidad del carro»).
\item C-2. El tope recibe las 2 ruedas de un riel; $P$ es la mayor suma de las 2 ruedas de un riel de RISA V19\_Roz dividida por $\nu$, en todas las combinaciones (Decisión interna D-TR31, D-TR33). Gobierna una combinación con la punta del redler apoyada (BLC 25); sin ella, $P=""" + fm(PR2['P'], 1) + r"""$\,kN (LC """ + str(PR2['lc']) + r"""): lado seguro.
\item C-3. La fuerza se aplica en el borde superior de la chapa (el contacto con la carcasa va de """ + fm(YC, 0) + r""" a """ + fm(E, 0) + r"""\,mm sobre el ala): mayor brazo.
\item C-4. Filete en el contorno del HEB por el método elástico, solo con las soldaduras (sin contar el apoyo de la chapa contra la punta del HEB) y sin aumento direccional de J2.4 (carga fuera del plano del grupo).
\item C-5. Golpe ocasional: sin verificación de fatiga.
\item C-6. RISA V19\_Roz ya lleva al puente la inercia del carro contra el tope (BLC 16) y el bloqueo de sus ruedas (BLC 22, LC 62 y 63). El tope cambia por dónde entra esa fuerza: se verifica aquí el HEB en la punta (Modelo estructural).
\end{itemize}

\section{Datos de entrada}
\begin{center}""" + ESQ + r"""\\[2pt]{\footnotesize Vista lateral de la punta del riel del carro con el bloque DRS 200 contra el tope (mm). Cotas desde la cara interior de la chapa.}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$P$ & Mayor suma de las 2 ruedas de un riel, sin $\nu$ & """ + fm(PR['P'], 1) + r"""\,kN & Modelo estructural (""" + COMB + r""")\\
$n_m$, $i$ & Motor a 50\,Hz y reducción & 1420\,rpm; 49,64 & Fabricante (Lentax F1T3)\\
$f_{max}$ & Frecuencia máxima del variador del carro & """ + fm(F_LIM, 0) + r"""\,Hz & Supuesto S-056\\
$t\times b$ & Chapa del tope & """ + fm(T, 2) + r""" × """ + fm(B, 0) + r"""\,mm & Decisión interna D-TR49\\
$e$, $e_i$ & Chapa sobre el ala superior y bajo el ala inferior & """ + fm(E, 0) + ", " + fm(E_INF, 0) + r"""\,mm & Decisión interna D-TR49\\
$w$ & Filete en el contorno del HEB & """ + fm(W, 0) + r"""\,mm & Decisión interna D-TR49\\
$h_b$ & Barra □2¼″ sobre el ala & """ + fm(HB, 2) + r"""\,mm & CAD\\
$l_l$ & HEB sin barra en la punta & """ + fm(L_LIBRE, 0) + r"""\,mm & CAD (Decisión interna D-TR48)\\
$s_c$ & Luz carcasa DRS–cabeza de la barra & """ + fm(Z_CARC, 1) + r"""\,mm & Fabricante (STEP DRS 200)\\
$l_c$, $r_p$ & Eje de la rueda a la cara de la carcasa; radio de la pestaña & """ + fm(L_CARC, 0) + ", " + fm(R_PEST, 1) + r"""\,mm & Fabricante (STEP DRS 200)\\
$h$, $b_f$, $t_f$, $t_w$ & HEB 120 & 120, 120, """ + fm(TF, 0) + ", " + fm(TW, 1) + r"""\,mm & CAD\\
$r$, $A$, $Z_x$, $S_x$ & HEB 120 & 12\,mm; 34,0\,cm²; 165,2 y 144,1\,cm³ & Fabricante (catálogo HEB)\\
$F_y$, $F_u$ & F-24: chapa ($16<e\le40$); HEB ($e\le16$) & """ + fm(FY, 0) + ", " + fm(FU, 0) + "; " + fm(FY16, 0) + r"""\,MPa & Norma (U 500-503 t.1)\\
$F_{EXX}$ & Alambre clase 70 & """ + fm(FEXX, 0) + r"""\,MPa & Decisión interna D-94\\
$\sigma_{w}$ & Filete, tracción, caso III, ISO t.10 escalada & """ + fm(SW_TRAC, 1) + r"""\,MPa & Norma; Interpretación I-7 (D-TR14)\\\bottomrule\end{tabularx}\end{center}

\noindent\textbf{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule Símbolo & Significado & Unidad\\\midrule
$F$, $F_u$ & Fuerza contra el tope, sin y con $\nu$ & kN\\
$M_u$ & Momento en la línea del ala superior, con $\nu$ & kN\,m\\
$L_w$, $I_w$ & Largo y momento de inercia del grupo de filetes (por mm de garganta) & mm, mm³\\
$q_u$ & Fuerza por mm de filete en la fibra más traccionada, con $\nu$ & N/mm\\
$\phi$ & Factor de resistencia AISC & --\\
$\sigma_a$ & Tensión admisible ISO, $R_{p0,2}/\nu$ & MPa\\\bottomrule\end{tabularx}\end{center}

\section{Resumen}
\begin{center}\small\begin{tabular}{@{}lrrrr@{}}\toprule Verificación & DCR & Sin $\phi$ & FS limpio & ISO (control)\\\midrule
""" + "".join((r"\textbf{" + c[0] + "}" if i == GOB else c[0]) + " & " + fm(c[1], 2) + " & " + fm(c[1] * c[2], 2) + " & " + fm(FSL[i], 1) + " & " + fm(c[3], 2) + r"\\" + "\n" for i, c in enumerate(CH)) + r"""\bottomrule\end{tabular}\end{center}
DCR: demanda con $\nu=1{,}2$ sobre $\phi R_n$. Sin $\phi$: DCR por $\phi$. FS limpio: $R_n$ sobre la demanda sin $\nu$. ISO (control): tensión con la fuerza sin $\nu$ sobre $\sigma_a=R_{p0,2}/\nu$ (en filetes, sobre la tabla 10). Todas las verificaciones con """ + COMB + r""".

\section{Demanda}
"""]
tx.append(paso('Fuerza contra el tope', al(r"F=\mu\,P", r"F=0{,}25\cdot" + fm(PR['P'], 1) + r"\,\mathrm{kN}", r"F=\boxed{" + kN(F, 1) + "}"), 'ISO 5049-1 §3.3.4; C-1, C-2', 'Las 2 ruedas del riel bloqueadas, con los motores andando.'))
tx.append(paso('Fuerza mayorada', al(r"F_u=\nu\,F", r"F_u=1{,}2\cdot" + kN(F, 1), r"F_u=\boxed{" + kN(FU_T, 1) + "}"), 'ISO 5049-1 §5.3 (caso III); Decisión interna D-65', 'Demanda para las resistencias LRFD.'))
tx.append(paso('Velocidad del carro', al(r"v=\frac{n_m}{i}\,\frac{\pi\,D}{60}\,\frac{f_{max}}{50}", r"v=\frac{1420}{49{,}64}\cdot\frac{\pi\cdot0{,}200}{60}\cdot\frac{" + fm(F_LIM, 0) + r"}{50}", r"v=\boxed{" + fm(V_MAX, 2) + r"\,\mathrm{m/s}}<0{,}5\,\mathrm{m/s}"), 'ISO 5049-1 §3.3.7; Supuesto S-056', 'Sin efecto paragolpes.'))
tx.append(paso('Posición de la rueda al tocar', al(r"l_c=" + fm(L_CARC, 0) + r"\,\mathrm{mm}>l_l=" + fm(L_LIBRE, 0) + r"\,\mathrm{mm}", r"l_c-r_p=\boxed{" + fm(L_CARC - R_PEST, 1) + r"\,\mathrm{mm}}"), 'CAD; Fabricante', 'La rueda queda sobre la barra y la pestaña no toca la chapa.'))
tx.append(r"\section{Verificaciones}" + "\n")
tx.append(chequeo(CH[0][0], COMB, r"$" + fm(MU_P / 1e6, 2) + r"\,\mathrm{kN\,m}$", r"$" + fm(PHI_B * MN / 1e6, 2) + r"\,\mathrm{kN\,m}$", U_FLEX))
tx.append(paso('Momento en la línea del ala', al(r"M_u=F_u\,e", r"M_u=" + fm(FU_T, 0) + r"\cdot" + fm(E, 0), r"M_u=\boxed{" + fm(MU_P / 1e6, 2) + r"\,\mathrm{kN\,m}}"), 'C-3'))
tx.append(paso('Resistencia a flexión', al(r"\phi M_n=\phi\,F_y\,Z\le\phi\,1{,}5\,F_y\,S,\quad Z=\frac{b\,t^2}{4}", r"\phi M_n=0{,}9\cdot" + fm(FY, 0) + r"\cdot\frac{" + fm(B, 0) + r"\cdot" + fm(T, 2) + r"^2}{4}", r"\phi M_n=\boxed{" + fm(PHI_B * MN / 1e6, 2) + r"\,\mathrm{kN\,m}}"), 'AISC 360-22 (F11-1)'))
tx.append(paso('Control ISO', al(r"\frac{6\,F\,e/(b\,t^2)}{\sigma_a}=\frac{" + fm(F * E / SP, 1) + "}{" + fm(SA_III, 1) + r"}=\boxed{" + fm(I_FLEX, 2) + "}"), 'ISO 5049-1 §5.3'))
tx.append(chequeo(CH[1][0], COMB, "$" + kN(FU_T) + "$", "$" + kN(PHI_V * VN) + "$", U_CORTE))
tx.append(paso('Corte de la chapa', al(r"\phi V_n=\phi\,0{,}6\,F_y\,b\,t", r"\phi V_n=1{,}0\cdot0{,}6\cdot" + fm(FY, 0) + r"\cdot" + fm(B, 0) + r"\cdot" + fm(T, 2), r"\phi V_n=\boxed{" + kN(PHI_V * VN) + "}"), 'AISC 360-22 (J4-3)'))
tx.append(chequeo(CH[2][0], COMB, r"$" + fm(Q_U, 0) + r"\,\mathrm{N/mm}$", r"$" + fm(RW, 0) + r"\,\mathrm{N/mm}$", U_FIL))
tx.append(paso('Grupo de filetes', al(r"L_w=2b_f+4\,\tfrac{b_f-t_w-2r}{2}+2\,(h-2t_f-2r)=\boxed{" + fm(LW, 0) + r"\,\mathrm{mm}}",
                                       r"I_w=\textstyle\sum l\,y^2+2\,\frac{l_a^3}{12}=\boxed{" + fm(IW / 1e6, 3) + r"\cdot10^6\,\mathrm{mm^3}}"), 'Método elástico; C-4', 'Contorno del HEB 120: caras exterior e interior de cada ala y las dos caras del alma. Las puntas de las alas quedan a ras de la chapa: sin filete.'))
tx.append(paso('Fuerza por mm en la fibra superior', al(r"q_u=\frac{F_u}{L_w}+\frac{F_u\,(h/2+e)\,h/2}{I_w}", r"q_u=\frac{" + fm(FU_T, 0) + "}{" + fm(LW, 0) + r"}+\frac{" + fm(FU_T, 0) + r"\cdot" + fm(H / 2 + E, 0) + r"\cdot" + fm(H / 2, 0) + "}{" + fm(IW, 0) + "}", r"q_u=\boxed{" + fm(Q_U, 0) + r"\,\mathrm{N/mm}}"), 'Equilibrio'))
tx.append(paso('Resistencia del filete', al(r"\phi r_n=\phi\,0{,}6\,F_{EXX}\,0{,}707\,w", r"\phi r_n=0{,}75\cdot0{,}6\cdot" + fm(FEXX, 0) + r"\cdot0{,}707\cdot" + fm(W, 0), r"\phi r_n=\boxed{" + fm(RW, 0) + r"\,\mathrm{N/mm}}"), 'AISC 360-22 (J2-4), $k_{ds}=1$'))
tx.append(paso('Control ISO', al(r"\frac{q_u/(\nu\,0{,}707\,w)}{\sigma_w}=\frac{" + fm(Q_U / NU_III / A_G, 1) + "}{" + fm(SW_TRAC, 1) + r"}=\boxed{" + fm(I_FIL, 2) + "}"), 'ISO 5049-1 §6.1, tabla 10; I-7'))
tx.append(chequeo(CH[3][0], COMB, r"$" + fm(Q_ALMA, 0) + r"\,\mathrm{N/mm}$", r"$" + fm(min(R_ALMA_Y, R_ALMA_R), 0) + r"\,\mathrm{N/mm}$", U_ALMA))
tx.append(paso('Alma con un filete en cada cara', al(r"q_a=2\,q_u=\boxed{" + fm(Q_ALMA, 0) + r"\,\mathrm{N/mm}}",
                                                    r"\phi R=\min(0{,}9\,F_y\,t_w;\ 0{,}75\,F_u\,t_w)=\min(" + fm(R_ALMA_Y, 0) + r";\ " + fm(R_ALMA_R, 0) + r")=\boxed{" + fm(min(R_ALMA_Y, R_ALMA_R), 0) + r"\,\mathrm{N/mm}}"),
                    'AISC 360-22 (J4-1), (J4-2)', 'Lado seguro: la fuerza de la fibra superior en toda el alma.'))
tx.append(chequeo(CH[4][0], COMB, "$" + fm(MU_H / 1e6, 2) + r"\,\mathrm{kN\,m}$", "$" + fm(MN_H / 1e6, 1) + r"\,\mathrm{kN\,m}$", U_HEB))
tx.append(paso('Tracción y flexión del HEB', al(r"\frac{P_u}{\phi P_n}=\frac{" + fm(PU_H / 1e3, 1) + "}{" + fm(PN_H / 1e3, 0) + r"}=" + fm(R_H, 3),
                                              r"\frac{P_u}{2\phi P_n}+\frac{M_u}{\phi M_n}=" + fm(R_H / 2, 3) + "+" + r"\frac{" + fm(FU_T, 0) + r"\cdot" + fm(H / 2 + E, 0) + "}{" + fm(MN_H, 0) + r"}=\boxed{" + fm(U_HEB, 2) + "}"),
                    'AISC 360-22 (H1-1b); C-6'))
tx.append(r"""\section{Condiciones para la testera del carro}
\begin{itemize}\itemsep0pt
\item Ninguna pieza de la testera ni del motorreductor puede sobresalir del frente de la carcasa del DRS 200 entre """ + fm(YC, 0) + r""" y """ + fm(E, 0) + r"""\,mm sobre el ala del HEB: el golpe debe darlo la carcasa.
\end{itemize}
\section{Supuestos}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item S-055: el frente de la carcasa de fundición del DRS 200 admite $F=""" + kN(F, 1) + r"""$ (sin $\nu$) por contacto directo con acero, sin paragolpes, en la banda de """ + fm(E - YC, 0) + r"""\,mm (sin chaflanes que la achiquen). A confirmar con el Fabricante.
\item S-056: el variador del carro no pasa de """ + fm(F_LIM, 0) + r"""\,Hz.
\end{itemize}
\section{Pendientes}
\begin{itemize}\itemsep0pt
\item Confirmación del Fabricante para S-055.
\item Tope dibujado en el CAD del puente y verificado contra la testera del carro cuando tenga CAD.
\end{itemize}
""")
porta = portada([(x[0], max(x[1], x[3])) for x in CH], GOB, [('Rige', 'ISO 5049-1:1994: cargas'), ('Resistencias', 'AISC 360-22 (LRFD)')],
                'memorias/tope-fin-carro/rev-0/calc.py', 'S-055, S-056')
vals = dict(titulo='Tope de fin de carrera del carro', subtitulo='Scrapper · chapa 1¼″ soldada a la punta del HEB 120 contra el bloque DRS 200',
            titulo_corto='Tope del carro', rev='0', fecha='16 de diciembre de 2026')
rc, err, ovf = documento(HERE, 'memoria-tope-fin-carro', vals, porta, "".join(tx))
print('P', round(PR['P'], 1), PR['lc'], 'P2', round(PR2['P'], 1), PR2['lc'], 'F', round(F / 1e3, 1), 'v', round(V_MAX, 3), 'pdflatex', rc, err[:2], 'overfull', ovf,
      [(n[:22], round(u, 2), round(iso, 2)) for n, u, _, iso in CH])
