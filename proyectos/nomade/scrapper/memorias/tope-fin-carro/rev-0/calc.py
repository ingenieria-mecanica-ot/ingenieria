"""Memoria del tope de fin de carrera del carro del redler: chapa 3/4" x 120 con dos cartelas 1/2" por fuera, soldada con filete z8
en el contorno de la punta del HEB 120 del puente, contra el bloque de rueda Demag DRS 200 con paragolpes de poliuretano (D-TR49, D-TR51, D-TR52).
Formato C (D-89, D-95). Fuerza: ISO 5049-1 §3.3.4 (mu = 0,25) sobre la mayor suma de las 2 ruedas de un riel de RISA V19_Roz
dividida por nu (criterios del tope de fin de vía del puente, D-TR13 / D-TR33). Paragolpes de poliuretano por la falla del control (D-TR51); v < 0,5 m/s (§3.3.7).
Resistencias AISC 360-22 LRFD (D-98, D-TR50): F9, F11, J2.4, J4.1, J4.2, H1.1; control ISO 5049-1 §5.3 y §6.1 lado a lado (D-65).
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
# energía por paragolpes: masa del carro de LC 94 (servicio, 4 ruedas) y el riel más cargado (D-TR51)
SERV = [(pos, sum(d['P'] for d in FILAS if d['pos'] == pos and d['lc'] == 94), max(d['P'] for d in FILAS if d['pos'] == pos and d['lc'] == 94)) for pos in C]
POS_S, P_TOT, P_RIEL = max(SERV, key=lambda t: t[2] / t[1])
M_CARRO = P_TOT * 1e3 / 9.81      # kg
FR_RIEL = P_RIEL / P_TOT
E_PG = 0.5 * M_CARRO * FR_RIEL * V_MAX ** 2   # J

# ---------------- geometría y material
H, BF, TF, TW, RR = 120.0, 120.0, 11.0, 6.5, 12.0    # HEB 120: h, b, t_f, t_w (CAD, STEP 10.03); r (Fabricante, catálogo HEB)
A_HEB, ZX_HEB, SX_HEB = 3400.0, 165.2e3, 144.1e3     # mm², mm³ (Fabricante, catálogo HEB 120)
HB = 57.15                       # barra □2¼″ sobre el ala (CAD)
Z_CARC = 100.0 - 93.2            # luz carcasa DRS 200–cabeza de la barra (Fabricante, STEP: rodadura Ø200, carcasa hasta −93,2 del eje)
L_CARC, R_PEST = 170.0, 123.6    # eje de la rueda a la cara de la carcasa; radio de la pestaña (Fabricante, STEP)
L_LIBRE = 100.0                  # HEB sin barra en la punta (CAD, D-TR48)
T, B = 19.05, 120.0              # chapa ¾″ × 120 (D-TR52): ancho del ala, para que el brazo de la garra del carro pase por fuera
TG, DG, DG_T, INS = 12.7, 80.0, 30.0, 10.0   # 2 cartelas ½″ por fuera: 80 hasta el ala superior, 30 en el borde de arriba, 10 adentro del borde (D-TR52)
YG = B / 2 - INS - TG / 2         # eje de cada cartela desde el eje de la chapa
WG = 6.0                         # filete z6 a cada lado de cada cartela (D-TR52; G8 del taller)
E, E_INF = 120.0, 15.0           # chapa sobre el ala superior y bajo el ala inferior (D-TR49)
HP = H + E + E_INF               # alto total de la chapa
W = 8.0                          # filete z8 en el contorno del HEB (D-TR49)
A_G = 0.707 * W
FY, FU = 225.0, 340.0            # chapa F-24, 16 < e ≤ 40 (IRAM-IAS U 500-503 t.1; C-5 del tope del puente)
FY16 = 235.0                     # HEB 120 y cartelas, e ≤ 16 (ídem)
E_S = 200000.0                   # MPa, módulo de elasticidad (AISC 360-22, nomenclatura)
FEXX = 480.0                     # alambre clase 70
PHI_B, PHI_V, PHI_W, PHI_R, PHI_C = 0.90, 1.00, 0.75, 0.75, 0.90
SA_III, SA_III16 = FY / NU_III, FY16 / NU_III       # ISO §5.3: σa = Rp0,2/ν
SW_TRAC = 153.0 / 275.0 * FY     # ISO tabla 10, filete, caso III, escalada con la fluencia del espesor (Interpretación I-7, D-TR14)
assert L_CARC > L_LIBRE and L_CARC - R_PEST > 0 and E > HB + Z_CARC

# ---------------- verificaciones
# 1) chapa + 2 cartelas como te con el alma comprimida (F9), en la línea del ala superior (C-7)
def SEC(d):
    a1, a2 = B * T, 2 * TG * d
    yc = (a1 * T / 2 + a2 * (T + d / 2)) / (a1 + a2)                 # desde la cara interior de la chapa
    ix = B * T ** 3 / 12 + a1 * (yc - T / 2) ** 2 + 2 * TG * d ** 3 / 12 + a2 * (T + d / 2 - yc) ** 2
    iy = T * B ** 3 / 12 + 2 * (d * TG ** 3 / 12 + d * TG * YG ** 2)
    j = (B * T ** 3 + 2 * d * TG ** 3) / 3
    return yc, ix, iy, j, ix / (T + d - yc)
YC_T, IX_T, IY_T, J_T, SC_T = SEC(DG)
MU_P = FU_T * E
MY_T = FY * SC_T                                                  # (F9-3) con S en la punta comprimida; Mp = My (F9-4)
LB = E                                                            # voladizo: de la línea del ala al borde de arriba
BB = -2.3 * ((T + DG) / LB) * math.sqrt(IY_T / J_T)               # (F9-12)
MCR = 1.95 * E_S / LB * math.sqrt(IY_T * J_T) * (BB + math.sqrt(1 + BB ** 2))   # (F9-10)
LAM_G, LAM_P = (T + DG) / TG, 0.84 * math.sqrt(E_S / FY16)       # F9.4 (a): d = alto de la te, t_w = espesor de cada cartela
assert LAM_G <= LAM_P                                             # Fcr = Fy (F9-17)
MN = min(MY_T, MCR, FY16 * SC_T)                                  # F9.1, F9.2 (F9-13), F9.4 (F9-16)
U_FLEX = MU_P / (PHI_B * MN)
I_FLEX = (F * E / SC_T) / SA_III
# la cartela se afina hacia arriba: control en otras alturas (mismo M = Fu (e - z))
U_AFIN = max(FU_T * (E - z) / (PHI_B * FY * SEC(DG - (DG - DG_T) * z / E)[4]) for z in range(0, int(E), 5))
assert U_AFIN <= U_FLEX + 1e-9
# 1b) chapa entre cartelas: fuerza puntual en el centro de la luz entre ejes de cartelas, faja del alto de contacto (C-8)
L_LOC, B_LOC = 2 * YG, E - (HB + Z_CARC)
MU_LOC = FU_T * L_LOC / 4
Z_LOC, S_LOC = B_LOC * T ** 2 / 4, B_LOC * T ** 2 / 6
MN_LOC = min(FY * Z_LOC, 1.5 * FY * S_LOC)                        # AISC 360-22 (F11-1)
U_LOC = MU_LOC / (PHI_B * MN_LOC)
I_LOC = (F * L_LOC / 4 / S_LOC) / SA_III
# 1c) filete cartela–chapa: flujo de corte V Q / I, repartido en 4 filetes
Q_T = B * T * (YC_T - T / 2)
Q_G = FU_T * Q_T / IX_T / 4
RW_G = PHI_W * 0.6 * FEXX * 0.707 * WG
U_FG = Q_G / RW_G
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
# 5) HEB 120 en la punta: tracción y flexión (H1.2, con Pc = φt Pn de D2); la fuerza entra 180 mm sobre su eje (C-6)
PU_H, MU_H = FU_T, FU_T * (H / 2 + E)
PN_H, MN_H = PHI_B * FY16 * A_HEB, PHI_B * FY16 * ZX_HEB
R_H = PU_H / PN_H
U_HEB = R_H + 8 / 9 * MU_H / MN_H if R_H >= 0.2 else R_H / 2 + MU_H / MN_H
I_HEB = (F / A_HEB + F * (H / 2 + E) / SX_HEB) / SA_III16

CH = [  # (título, DCR, φ, control ISO)
    ('Chapa y cartelas: flexión (AISC F9)', U_FLEX, PHI_B, I_FLEX),
    ('Chapa entre cartelas: flexión local (AISC F11)', U_LOC, PHI_B, I_LOC),
    ('Filete cartela–chapa (AISC J2.4)', U_FG, PHI_W, None),
    ('Chapa: corte (AISC J4.2)', U_CORTE, PHI_V, I_CORTE),
    ('Filete chapa–HEB (AISC J2.4)', U_FIL, PHI_W, I_FIL),
    ('Metal base: alma del HEB (AISC J4.1)', U_ALMA, PHI_B if R_ALMA_Y <= R_ALMA_R else PHI_R, I_ALMA),
    ('HEB 120 en la punta: tracción y flexión (AISC H1.2)', U_HEB, PHI_B, I_HEB)]
IM = lambda c: c[3] if c[3] is not None else 0.0
GOB = max(range(len(CH)), key=lambda i: CH[i][1])           # AISC rige (D-TR50)
assert all(max(c[1], IM(c)) < 1 for c in CH)

def kN(x, d=1): return fm(x / 1e3, d) + r"\,\mathrm{kN}"
COMB = f"{PR['pos'].title()}, LC {PR['lc']}"

# ---------------- esquema: vista lateral de la punta (mm); x a lo largo del riel desde la punta del HEB, y desde la cara superior del ala
YC = HB + Z_CARC; YR = HB + 100
ESQ = r"""\begin{tikzpicture}[x=0.24mm,y=0.24mm,font=\scriptsize]
\fill[gray!18] (-300,-120) rectangle (0,0); \draw (-300,-120) -- (0,-120) -- (0,0) -- (-300,0); \draw (-300,-11) -- (0,-11) (-300,-109) -- (0,-109);
\fill[gray!40] (-300,0) rectangle (-100,57.15); \draw (-300,0) -- (-100,0) -- (-100,57.15) -- (-300,57.15);
\fill[gray!55] (19.05,-135) -- (99.05,-135) -- (99.05,0) -- (49.05,120) -- (19.05,120) -- cycle; \draw (19.05,-135) -- (99.05,-135) -- (99.05,0) -- (49.05,120) -- (19.05,120);
\fill[black!70] (0,-135) rectangle (19.05,120);
\draw[thick] (-340,""" + f"{YC:.1f}" + r""") rectangle (0,""" + f"{YC + 231.2:.1f}" + r""");
\draw (-170,""" + f"{YR:.1f}" + r""") circle (100); \draw[dashed] (-170,""" + f"{YR:.1f}" + r""") circle (123.6);
\draw[dash dot,red!70!black] (-170,40) -- (-170,""" + f"{YC + 240:.0f}" + r""");
\draw[-latex,red,thick] (-60,105) -- (-2,105); \node[red,above] at (-30,105) {$F$};
\node[anchor=west] at (-335,""" + f"{YC + 215:.0f}" + r""") {carcasa DRS 200};
\node at (-210,-60) {HEB 120}; \node at (-205,28) {barra □2¼″};
\node[anchor=west] at (150,-60) {z8 en el contorno del HEB}; \draw[thin] (0,-60) -- (150,-60);
\node[anchor=west] at (150,-100) {chapa ¾″ × 120}; \draw[thin] (10,-100) -- (150,-100);
\node[anchor=west] at (150,-25) {2 cartelas ½″, z6 a cada lado}; \draw[thin] (70,-25) -- (150,-25);
\foreach \x in {-170,-100,0} \draw[thin] (\x,-140) -- (\x,-200);
\draw[|<->|,thin] (-170,-170) -- node[below] {170} (0,-170); \draw[|<->|,thin] (-100,-195) -- node[below] {100} (0,-195);
\draw[|<->|,thin] (125,0) -- node[right] {120} (125,120); \draw[|<->|,thin] (125,-135) -- node[right] {15} (125,-120);
\draw[thin] (99.05,0) -- (130,0) (0,-135) -- (0,-160) (19.05,120) -- (19.05,175) (49.05,120) -- (49.05,150) (99.05,-135) -- (99.05,-160);
\draw[|<->|,thin] (0,-150) -- (19.05,-150); \node[below left] at (12,-152) {19,05}; \draw[|<->|,thin] (19.05,165) -- node[above] {30} (49.05,165);
\draw[|<->|,thin] (19.05,-150) -- node[below] {80} (99.05,-150);
\draw[|<->|,thin] (-120,57.15) -- node[left] {6,8} (-120,""" + f"{YC:.1f}" + r""");
\end{tikzpicture}"""

FSL = [NU_III / (c[1] * c[2]) for c in CH]
ISO = lambda c: fm(c[3], 2) if c[3] is not None else '---'
tx = [r"""\section{Objeto, alcance y revisiones}
Se verifica el tope de fin de carrera del carro del redler en cada punta del riel del carro: una chapa con dos cartelas soldada a la punta del HEB 120 del puente que frena el bloque de rueda Demag DRS 200 por el frente de su carcasa, a través de un paragolpes de poliuretano. Hay un tope por riel y por punta (4 por puente).

Fuera del alcance: el bloque DRS 200 (Fabricante), el paragolpes (Proveedor) y la testera del carro.
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 16 dic 2026 & Emisión\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Cargas: bloqueo de la traslación §3.3.4 ($\mu=0{,}25$), caso III con $\nu=1{,}2$ (§5.3); paragolpes §3.3.7. Control lado a lado: $\sigma_a=R_{p0,2}/\nu$ (§5.3) y filetes por la tabla 10 (Decisión interna D-65)\\
AISC 360-22 & Rige: resistencias LRFD D2, F9, F11, H1.2, J2.4, J4.1 y J4.2 (Decisión interna D-98, D-TR50)\\
IRAM-IAS U 500-503 & F-24 por espesor, tabla 1: chapa $16<e\le40$; HEB y cartelas $e\le16$ ($F_u=340$\,MPa, menor que los 360 de U 500-42: lado seguro)\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item I-TC1. La chapa con las dos cartelas (sección en $\pi$, que F9 no trata en forma explícita) se verifica como una te con el alma comprimida: el ala es la chapa y el alma, las dos cartelas; el pandeo local se verifica en cada cartela con su espesor y $d$ igual al alto total. Con dos aceros (chapa $F_y^{ch}$, cartelas $F_y^{H}$) la fluencia usa el menor (lado seguro). Interpretación a aprobar (Decisión interna D-TR52).
\item I-TC2. Largo sin arriostrar $L_b$: el voladizo desde la línea del ala superior hasta el borde de arriba. Interpretación a aprobar (D-TR52).
\item I-TC3. Flexión local de la chapa entre cartelas: viga simplemente apoyada en los ejes de las cartelas, con toda la fuerza en el centro y una faja del alto de la banda de contacto (lado seguro si la huella del paragolpes cumple S-057). Interpretación a aprobar (D-TR52).
\end{itemize}
\begin{itemize}\itemsep0pt
\item C-1. La llegada al tope con los motores andando se toma como el bloqueo de la traslación de ISO §3.3.4 (caso III): la fuerza es $\mu P$ con $\mu=0{,}25$ (Interpretación I-2, Decisión interna D-TR13). La velocidad no llega a 0,5\,m/s (paso «Velocidad del carro»), pero el tope lleva un paragolpes de poliuretano para el caso de falla del control (Decisión interna D-TR51): absorbe la energía cinética del carro a la velocidad máxima y no transmite más que $F$ (Supuesto S-057).
\item C-2. El tope recibe las 2 ruedas de un riel; $P$ es la mayor suma de las 2 ruedas de un riel de RISA V19\_Roz dividida por $\nu$, en todas las combinaciones (Decisión interna D-TR31, D-TR33). Gobierna una combinación con la punta del redler apoyada (BLC 25); sin ella, $P=""" + fm(PR2['P'], 1) + r"""$\,kN (LC """ + str(PR2['lc']) + r"""): lado seguro.
\item C-3. La fuerza se aplica en el borde superior de la chapa (el contacto del paragolpes con la carcasa va de """ + fm(YC, 0) + r""" a """ + fm(E, 0) + r"""\,mm sobre el ala): mayor brazo.
\item C-4. Filete en el contorno del HEB por el método elástico, solo con las soldaduras (sin contar el apoyo de la chapa contra la punta del HEB) y sin aumento direccional de J2.4 (carga fuera del plano del grupo).
\item C-5. Golpe ocasional: sin verificación de fatiga.
\item C-6. RISA V19\_Roz ya lleva al puente la inercia del carro contra el tope (BLC 16) y el bloqueo de sus ruedas (BLC 22, LC 62 y 63). El tope cambia por dónde entra esa fuerza: se verifica aquí el HEB en la punta (Modelo estructural).
\item C-7. Sección de la te: I-TC1; largo sin arriostrar: I-TC2.
\item C-8. Flexión local de la chapa entre cartelas: I-TC3.
\end{itemize}

\section{Datos de entrada}
\begin{center}""" + ESQ + r"""\\[2pt]{\footnotesize Vista lateral de la punta del riel del carro con el bloque DRS 200 contra el tope (mm). Cotas desde la cara interior de la chapa. El paragolpes va entre la carcasa y la chapa, en la banda de contacto (no se dibuja; Supuesto S-057).}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$P$ & Mayor suma de las 2 ruedas de un riel, sin $\nu$ & """ + fm(PR['P'], 1) + r"""\,kN & Modelo estructural (""" + COMB + r""")\\
$n_m$, $i$ & Motor a 50\,Hz y reducción & 1420\,rpm; 49,64 & Fabricante (Lentax F1T3)\\
$f_{max}$ & Frecuencia máxima del variador del carro & """ + fm(F_LIM, 0) + r"""\,Hz & Supuesto S-056\\
$t\times b$ & Chapa del tope & """ + fm(T, 2) + r""" × """ + fm(B, 0) + r"""\,mm & Decisión interna D-TR52\\
$t_c$; $d_c$, $d_{c,s}$ & Cartelas (2): espesor; ancho en la línea del ala y en el borde de arriba & """ + fm(TG, 1) + "; " + fm(DG, 0) + ", " + fm(DG_T, 0) + r"""\,mm & Decisión interna D-TR52\\
$y_c$ & Eje de cada cartela desde el eje de la chapa (10\,mm adentro del borde) & """ + fm(YG, 2) + r"""\,mm & Decisión interna D-TR52\\
$w_c$ & Filete cartela–chapa, a cada lado & """ + fm(WG, 0) + r"""\,mm & Decisión interna D-TR52\\
$e$, $e_i$ & Chapa sobre el ala superior y bajo el ala inferior & """ + fm(E, 0) + ", " + fm(E_INF, 0) + r"""\,mm & Decisión interna D-TR49\\
$w$ & Filete en el contorno del HEB & """ + fm(W, 0) + r"""\,mm & Decisión interna D-TR49\\
\bottomrule\end{tabularx}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$h_b$ & Barra □2¼″ sobre el ala & """ + fm(HB, 2) + r"""\,mm & CAD\\
$l_l$ & HEB sin barra en la punta & """ + fm(L_LIBRE, 0) + r"""\,mm & CAD (Decisión interna D-TR48)\\
$s_c$ & Luz carcasa DRS–cabeza de la barra & """ + fm(Z_CARC, 1) + r"""\,mm & Fabricante (STEP DRS 200)\\
$l_c$, $r_p$ & Eje de la rueda a la cara de la carcasa; radio de la pestaña & """ + fm(L_CARC, 0) + ", " + fm(R_PEST, 1) + r"""\,mm & Fabricante (STEP DRS 200)\\
$h$, $b_f$, $t_f$, $t_w$ & HEB 120 & 120, 120, """ + fm(TF, 0) + ", " + fm(TW, 1) + r"""\,mm & CAD\\
$r$, $A$, $Z_x$, $S_x$ & HEB 120 & 12\,mm; 34,0\,cm²; 165,2 y 144,1\,cm³ & Fabricante (catálogo HEB)\\
$F_y^{ch}$, $F_u^{m}$; $F_y^{H}$ & F-24: chapa ($16<e\le40$), fluencia y rotura; HEB y cartelas ($e\le16$), fluencia & """ + fm(FY, 0) + ", " + fm(FU, 0) + "; " + fm(FY16, 0) + r"""\,MPa & Norma (U 500-503 t.1)\\
$E$ & Módulo de elasticidad del acero & 200\,000\,MPa & Norma (AISC 360-22, nomenclatura)\\
$F_{EXX}$ & Alambre clase 70 & """ + fm(FEXX, 0) + r"""\,MPa & Decisión interna D-94\\
$\sigma_{w}$ & Filete, tracción, caso III, ISO t.10 escalada & """ + fm(SW_TRAC, 1) + r"""\,MPa & Norma; I-7 (D-TR14)\\\bottomrule\end{tabularx}\end{center}

\noindent\textbf{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Símbolo & Significado & Unidad & Origen\\\midrule
$P$ & Mayor suma de las 2 ruedas de un riel, sin $\nu$ & kN & Modelo estructural\\
$\mu$ & Rozamiento de bloqueo de la traslación & -- & Norma (ISO §3.3.4)\\
$\nu$ & Coeficiente de mayoración, caso III & -- & Norma (ISO §5.3)\\
$F$, $F_u$ & Fuerza contra el tope, sin y con $\nu$ & kN & Cálculo\\
$n_m$, $i$, $D$ & Motor a 50\,Hz, reducción y diámetro de rodadura & rpm, --, mm & Fabricante (Lentax, Demag)\\
$f_{max}$, $v$ & Frecuencia máxima del variador y velocidad del carro & Hz, m/s & Supuesto S-056; cálculo\\
$m$, $f_r$, $E_k$ & Masa del carro, parte sobre un riel y energía por paragolpes & kg, --, J & Modelo estructural; cálculo\\
$t$, $b$ & Espesor y ancho de la chapa & mm & Decisión interna D-TR52\\
$t_c$, $d_c$, $d_{c,s}$ & Espesor de cada cartela; ancho en la línea del ala y en el borde de arriba & mm & Decisión interna D-TR52\\
$y_c$ & Eje de cada cartela desde el eje de la chapa & mm & Decisión interna D-TR52\\
$w$, $w_c$ & Filete en el contorno del HEB y filete cartela–chapa & mm & Decisión interna D-TR49, D-TR52\\
$e$, $e_i$ & Chapa sobre el ala superior y bajo el ala inferior & mm & Decisión interna D-TR49\\
$h_b$, $l_l$ & Alto de la barra y largo del HEB sin barra en la punta & mm & CAD\\
$s_c$, $l_c$, $r_p$ & Luz carcasa–barra; eje de la rueda a la carcasa; radio de la pestaña & mm & Fabricante (STEP DRS 200)\\
$h$, $b_f$, $t_f$, $t_w$, $r$ & HEB 120: alto, ancho, alas, alma, radio de acuerdo & mm & CAD; Fabricante\\
$A$, $Z_x$, $S_x$ & HEB 120: área, módulos plástico y elástico & mm², mm³ & Fabricante\\
$F_y^{ch}$, $F_y^{H}$, $F_u^{m}$ & Fluencia de la chapa, fluencia del HEB y de las cartelas, rotura del F-24 & MPa & Norma (U 500-503 t.1)\\
$E$ & Módulo de elasticidad & MPa & Norma (AISC 360-22)\\
$F_{EXX}$ & Resistencia del alambre & MPa & Decisión interna D-94\\\bottomrule\end{tabularx}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule Símbolo & Significado & Unidad & Origen\\\midrule
$M_u$ & Momento mayorado en la sección verificada & kN\,m & Cálculo\\
$\bar y$, $I_x$, $S_c$ & Te chapa + cartelas: baricentro desde la cara interior, inercia y módulo a la punta de las cartelas & mm, mm$^4$, mm³ & Cálculo\\
$I_y$, $J$ & Te: inercia lateral y constante de torsión & mm$^4$ & Cálculo\\
$d$ & Alto total de la te, $t+d_c$ & mm & AISC F9\\
$L_b$, $B$ & Largo sin arriostrar y coeficiente de (F9-12) & mm, -- & I-TC2; AISC F9\\
$M_p$, $M_y$, $M_{cr}$, $M_n$ & Momento plástico, de fluencia, de pandeo lateral y nominal & kN\,m & AISC F9\\
$F_{cr}$ & Tensión crítica de pandeo local de la cartela & MPa & AISC F9.4\\
$b_s$ & Faja de chapa entre cartelas: alto de la banda de contacto & mm & I-TC3\\
$Q$, $q_c$ & Momento estático de la chapa y fuerza por mm en cada filete cartela–chapa & mm³, N/mm & Cálculo\\
$V_n$ & Resistencia nominal a corte de la chapa & kN & AISC J4.2\\
$L_w$, $I_w$, $l_a$ & Grupo de filetes del contorno: largo, inercia por mm de garganta, largo en cada cara del alma & mm, mm³, mm & Cálculo\\
$q_u$, $q_a$ & Fuerza por mm de filete en la fibra superior y en el alma (dos filetes) & N/mm & Cálculo\\
$r_n$, $R$ & Resistencia del filete y del metal base por mm & N/mm & AISC J2.4, J4.1\\
$k_{ds}$ & Aumento direccional del filete (se toma 1) & -- & AISC J2.4; C-4\\
$P_u$, $P_n$ & Tracción mayorada y nominal del HEB & kN & AISC D2, H1.2\\
$\phi$ & Factor de resistencia AISC & -- & Norma\\
$\sigma_a$, $\sigma_w$ & Tensión admisible ISO, $R_{p0,2}/\nu$, y del filete (tabla 10) & MPa & Norma (ISO §5.3, t.10)\\\bottomrule\end{tabularx}\end{center}

\section{Resumen}
\begin{center}\small\begin{tabular}{@{}lrrrr@{}}\toprule Verificación & DCR & Sin $\phi$ & FS limpio & ISO (control)\\\midrule
""" + "".join((r"\textbf{" + c[0] + "}" if i == GOB else c[0]) + " & " + fm(c[1], 2) + " & " + fm(c[1] * c[2], 2) + " & " + fm(FSL[i], 1) + " & " + ISO(c) + r"\\" + "\n" for i, c in enumerate(CH)) + r"""\bottomrule\end{tabular}\end{center}
DCR: demanda con $\nu=1{,}2$ sobre $\phi R_n$. Sin $\phi$: DCR por $\phi$. FS limpio: $R_n$ sobre la demanda sin $\nu$. ISO (control): tensión con la fuerza sin $\nu$ sobre $\sigma_a=R_{p0,2}/\nu$ (en filetes, sobre la tabla 10). Todas las verificaciones con """ + COMB + r""".

\section{Demanda}
"""]
tx.append(paso('Fuerza contra el tope', al(r"F=\mu\,P", r"F=0{,}25\cdot" + fm(PR['P'], 1) + r"\,\mathrm{kN}", r"F=\boxed{" + kN(F, 1) + "}"), 'ISO 5049-1 §3.3.4; C-1, C-2', 'Las 2 ruedas del riel bloqueadas, con los motores andando.'))
tx.append(paso('Fuerza mayorada', al(r"F_u=\nu\,F", r"F_u=1{,}2\cdot" + kN(F, 1), r"F_u=\boxed{" + kN(FU_T, 1) + "}"), 'ISO 5049-1 §5.3 (caso III); Decisión interna D-65', 'Demanda para las resistencias LRFD.'))
tx.append(paso('Velocidad del carro', al(r"v=\frac{n_m}{i}\,\frac{\pi\,D}{60}\,\frac{f_{max}}{50}", r"v=\frac{1420}{49{,}64}\cdot\frac{\pi\cdot0{,}200}{60}\cdot\frac{" + fm(F_LIM, 0) + r"}{50}", r"v=\boxed{" + fm(V_MAX, 2) + r"\,\mathrm{m/s}}<0{,}5\,\mathrm{m/s}"), 'ISO 5049-1 §3.3.7; Supuesto S-056', 'Por debajo de 0,5 m/s la ISO no pide considerar el efecto de paragolpes en la estructura.'))
tx.append(paso('Energía a absorber por el paragolpes', al(r"m=\frac{\sum P_{94}}{g}=\frac{" + fm(P_TOT, 1) + r"\,\mathrm{kN}}{9{,}81}=\boxed{" + fm(M_CARRO, 0) + r"\,\mathrm{kg}},\quad f_r=\boxed{" + fm(FR_RIEL * 100, 1) + r"\,\%}",
                                                                r"E_k=\tfrac12\,m\,f_r\,v^2=\tfrac12\cdot" + fm(M_CARRO, 0) + r"\cdot" + fm(FR_RIEL, 3) + r"\cdot" + fm(V_MAX, 3) + r"^2=\boxed{" + fm(E_PG, 0) + r"\,\mathrm{J}}"),
                    'ISO 5049-1 §3.3.7; Modelo estructural (LC 94, ' + POS_S.title() + '); Decisión interna D-TR51', 'Masa del carro con el redler en servicio y la parte que llega a un riel: dato para el Proveedor del paragolpes (S-057).'))
tx.append(paso('Posición de la rueda al tocar', al(r"l_c=" + fm(L_CARC, 0) + r"\,\mathrm{mm}>l_l=" + fm(L_LIBRE, 0) + r"\,\mathrm{mm}", r"l_c-r_p=\boxed{" + fm(L_CARC - R_PEST, 1) + r"\,\mathrm{mm}}"), 'CAD; Fabricante', 'Contacto directo carcasa–chapa: la rueda queda sobre la barra y la pestaña no toca la chapa. El espesor del paragolpes aleja más la rueda de la punta.'))
tx.append(r"\section{Verificaciones}" + "\n")
tx.append(chequeo(CH[0][0], COMB, r"$" + fm(MU_P / 1e6, 2) + r"\,\mathrm{kN\,m}$", r"$" + fm(PHI_B * MN / 1e6, 2) + r"\,\mathrm{kN\,m}$", U_FLEX))
tx.append(paso('Momento en la línea del ala', al(r"M_u=F_u\,e", r"M_u=" + fm(FU_T, 0) + r"\cdot" + fm(E, 0), r"M_u=\boxed{" + fm(MU_P / 1e6, 2) + r"\,\mathrm{kN\,m}}"), 'C-3', 'La chapa y las cartelas trabajan en voladizo desde la línea del ala superior.'))
tx.append(paso('Sección te: chapa más dos cartelas', al(r"\bar y=\frac{b\,t\,\frac{t}{2}+2\,t_c\,d_c\,(t+\frac{d_c}{2})}{b\,t+2\,t_c\,d_c}=\boxed{" + fm(YC_T, 1) + r"\,\mathrm{mm}}",
                                                     r"I_x=\boxed{" + fm(IX_T / 1e6, 3) + r"\cdot10^6\,\mathrm{mm^4}},\quad S_c=\frac{I_x}{t+d_c-\bar y}=\boxed{" + fm(SC_T / 1e3, 1) + r"\cdot10^3\,\mathrm{mm^3}}"),
                    'Geometría; C-7, I-TC1', 'El baricentro se mide desde la cara interior de la chapa; la punta de las cartelas es la fibra comprimida.'))
tx.append(paso('Fluencia', al(r"M_p=M_y=F_y^{ch}\,S_c", r"M_y=" + fm(FY, 0) + r"\cdot" + fm(SC_T, 0), r"M_y=\boxed{" + fm(MY_T / 1e6, 2) + r"\,\mathrm{kN\,m}}"), 'AISC 360-22 (F9-3), (F9-4)', 'Alma comprimida: el momento plástico se limita al de fluencia.'))
tx.append(paso('Pandeo lateral', al(r"B=-2{,}3\,\frac{d}{L_b}\sqrt{\frac{I_y}{J}}=-2{,}3\cdot\frac{" + fm(T + DG, 2) + "}{" + fm(LB, 0) + r"}\sqrt{\frac{" + fm(IY_T, 0) + "}{" + fm(J_T, 0) + r"}}=" + fm(BB, 2),
                                     r"M_{cr}=\frac{1{,}95\,E}{L_b}\sqrt{I_y\,J}\,\left(B+\sqrt{1+B^2}\right)=\boxed{" + fm(MCR / 1e6, 0) + r"\,\mathrm{kN\,m}}\gg M_y"),
                    'AISC 360-22 (F9-10), (F9-12), (F9-13); I-TC2', 'Voladizo corto y ancho: el pandeo lateral no gobierna.'))
tx.append(paso('Pandeo local de las cartelas', al(r"\frac{d}{t_c}=\frac{t+d_c}{t_c}=\frac{" + fm(T + DG, 2) + "}{" + fm(TG, 1) + r"}=" + fm(LAM_G, 2) + r"\le0{,}84\sqrt{\frac{E}{F_y^{H}}}=" + fm(LAM_P, 1),
                                                   r"F_{cr}=F_y^{H}\ \Rightarrow\ M_n=F_{cr}\,S_c=\boxed{" + fm(FY16 * SC_T / 1e6, 2) + r"\,\mathrm{kN\,m}}"),
                    'AISC 360-22 F9.4 (a), (F9-16), (F9-17); I-TC1', 'Cada cartela es un alma con borde libre; d es el alto total de la te.'))
tx.append(paso('Resistencia a flexión', al(r"\phi M_n=0{,}9\,\min(M_y;\ M_{cr};\ F_{cr}S_c)", r"\phi M_n=\boxed{" + fm(PHI_B * MN / 1e6, 2) + r"\,\mathrm{kN\,m}}"), 'AISC 360-22 F9', 'El pandeo local del ala (F9.3) no aplica: la chapa está traccionada. Hacia arriba la cartela se afina a ' + fm(DG_T, 0) + r' mm y el momento baja a cero: la mayor relación está en la línea del ala (' + fm(U_AFIN, 2) + ').'))
tx.append(paso('Control ISO', al(r"\frac{F\,e/S_c}{\sigma_a}=\frac{" + fm(F * E / SC_T, 1) + "}{" + fm(SA_III, 1) + r"}=\boxed{" + fm(I_FLEX, 2) + "}"), 'ISO 5049-1 §5.3'))
tx.append(chequeo(CH[1][0], COMB, r"$" + fm(MU_LOC / 1e6, 3) + r"\,\mathrm{kN\,m}$", r"$" + fm(PHI_B * MN_LOC / 1e6, 3) + r"\,\mathrm{kN\,m}$", U_LOC))
tx.append(paso('Momento en la chapa entre cartelas', al(r"M_u=\frac{F_u\,(2\,y_c)}{4}", r"M_u=\frac{" + fm(FU_T, 0) + r"\cdot" + fm(L_LOC, 1) + "}{4}", r"M_u=\boxed{" + fm(MU_LOC / 1e6, 3) + r"\,\mathrm{kN\,m}}"), 'I-TC3'))
tx.append(paso('Resistencia de la faja', al(r"\phi M_n=\phi\,F_y^{ch}\,\frac{b_s\,t^2}{4}\le\phi\,1{,}5\,F_y^{ch}\,\frac{b_s\,t^2}{6},\quad b_s=" + fm(B_LOC, 1) + r"\,\mathrm{mm}", r"\phi M_n=\boxed{" + fm(PHI_B * MN_LOC / 1e6, 3) + r"\,\mathrm{kN\,m}}"), 'AISC 360-22 (F11-1); I-TC3', 'Faja del alto de la banda de contacto con la carcasa.'))
tx.append(paso('Control ISO', al(r"\frac{6\,F\,(2y_c)/(4\,b_s\,t^2)}{\sigma_a}=\frac{" + fm(F * L_LOC / 4 / S_LOC, 1) + "}{" + fm(SA_III, 1) + r"}=\boxed{" + fm(I_LOC, 2) + "}"), 'ISO 5049-1 §5.3'))
tx.append(chequeo(CH[2][0], COMB, r"$" + fm(Q_G, 0) + r"\,\mathrm{N/mm}$", r"$" + fm(RW_G, 0) + r"\,\mathrm{N/mm}$", U_FG))
tx.append(paso('Flujo de corte entre chapa y cartelas', al(r"Q=b\,t\,(\bar y-t/2)=\boxed{" + fm(Q_T, 0) + r"\,\mathrm{mm^3}}",
                                                         r"q_c=\frac{F_u\,Q}{4\,I_x}=\frac{" + fm(FU_T, 0) + r"\cdot" + fm(Q_T, 0) + r"}{4\cdot" + fm(IX_T, 0) + r"}=\boxed{" + fm(Q_G, 0) + r"\,\mathrm{N/mm}}"),
                    'Resistencia de materiales', 'Cuatro filetes: uno a cada lado de cada cartela.'))
tx.append(paso('Resistencia del filete', al(r"\phi r_n=\phi\,0{,}6\,F_{EXX}\,0{,}707\,w_c", r"\phi r_n=0{,}75\cdot0{,}6\cdot" + fm(FEXX, 0) + r"\cdot0{,}707\cdot" + fm(WG, 0), r"\phi r_n=\boxed{" + fm(RW_G, 0) + r"\,\mathrm{N/mm}}"), 'AISC 360-22 (J2-4), $k_{ds}=1$', 'Corte longitudinal: la tabla 10 de la ISO no se aplica como control en esta fila.'))
tx.append(chequeo(CH[3][0], COMB, "$" + kN(FU_T) + "$", "$" + kN(PHI_V * VN) + "$", U_CORTE))
tx.append(paso('Corte de la chapa', al(r"\phi V_n=\phi\,0{,}6\,F_y^{ch}\,b\,t", r"\phi V_n=1{,}0\cdot0{,}6\cdot" + fm(FY, 0) + r"\cdot" + fm(B, 0) + r"\cdot" + fm(T, 2), r"\phi V_n=\boxed{" + kN(PHI_V * VN) + "}"), 'AISC 360-22 (J4-3)'))
tx.append(chequeo(CH[4][0], COMB, r"$" + fm(Q_U, 0) + r"\,\mathrm{N/mm}$", r"$" + fm(RW, 0) + r"\,\mathrm{N/mm}$", U_FIL))
tx.append(paso('Grupo de filetes', al(r"L_w=2b_f+4\,\tfrac{b_f-t_w-2r}{2}+2\,(h-2t_f-2r)=\boxed{" + fm(LW, 0) + r"\,\mathrm{mm}}",
                                       r"I_w=\textstyle\sum l\,y^2+2\,\frac{l_a^3}{12}=\boxed{" + fm(IW / 1e6, 3) + r"\cdot10^6\,\mathrm{mm^3}}"), 'Método elástico; C-4', 'Contorno del HEB 120: caras exterior e interior de cada ala y las dos caras del alma. Las puntas de las alas quedan a ras de la chapa: sin filete.'))
tx.append(paso('Fuerza por mm en la fibra superior', al(r"q_u=\frac{F_u}{L_w}+\frac{F_u\,(h/2+e)\,h/2}{I_w}", r"q_u=\frac{" + fm(FU_T, 0) + "}{" + fm(LW, 0) + r"}+\frac{" + fm(FU_T, 0) + r"\cdot" + fm(H / 2 + E, 0) + r"\cdot" + fm(H / 2, 0) + "}{" + fm(IW, 0) + "}", r"q_u=\boxed{" + fm(Q_U, 0) + r"\,\mathrm{N/mm}}"), 'Equilibrio'))
tx.append(paso('Resistencia del filete', al(r"\phi r_n=\phi\,0{,}6\,F_{EXX}\,0{,}707\,w", r"\phi r_n=0{,}75\cdot0{,}6\cdot" + fm(FEXX, 0) + r"\cdot0{,}707\cdot" + fm(W, 0), r"\phi r_n=\boxed{" + fm(RW, 0) + r"\,\mathrm{N/mm}}"), 'AISC 360-22 (J2-4), $k_{ds}=1$'))
tx.append(paso('Control ISO', al(r"\frac{q_u/(\nu\,0{,}707\,w)}{\sigma_w}=\frac{" + fm(Q_U / NU_III / A_G, 1) + "}{" + fm(SW_TRAC, 1) + r"}=\boxed{" + fm(I_FIL, 2) + "}"), 'ISO 5049-1 §6.1, tabla 10; I-7'))
tx.append(chequeo(CH[5][0], COMB, r"$" + fm(Q_ALMA, 0) + r"\,\mathrm{N/mm}$", r"$" + fm(min(R_ALMA_Y, R_ALMA_R), 0) + r"\,\mathrm{N/mm}$", U_ALMA))
tx.append(paso('Alma con un filete en cada cara', al(r"q_a=2\,q_u=\boxed{" + fm(Q_ALMA, 0) + r"\,\mathrm{N/mm}}",
                                                    r"\phi R=\min(0{,}9\,F_y^{H}\,t_w;\ 0{,}75\,F_u^{m}\,t_w)=\min(" + fm(R_ALMA_Y, 0) + r";\ " + fm(R_ALMA_R, 0) + r")=\boxed{" + fm(min(R_ALMA_Y, R_ALMA_R), 0) + r"\,\mathrm{N/mm}}"),
                    'AISC 360-22 (J4-1), (J4-2)', 'Lado seguro: la fuerza de la fibra superior en toda el alma.'))
tx.append(chequeo(CH[6][0], COMB, "$" + fm(MU_H / 1e6, 2) + r"\,\mathrm{kN\,m}$", "$" + fm(MN_H / 1e6, 1) + r"\,\mathrm{kN\,m}$", U_HEB))
tx.append(paso('Tracción y flexión del HEB', al(r"\frac{P_u}{\phi P_n}=\frac{" + fm(PU_H / 1e3, 1) + "}{" + fm(PN_H / 1e3, 0) + r"}=" + fm(R_H, 3),
                                              r"\frac{P_u}{2\phi P_n}+\frac{M_u}{\phi M_n}=" + fm(R_H / 2, 3) + "+" + r"\frac{" + fm(FU_T, 0) + r"\cdot" + fm(H / 2 + E, 0) + "}{" + fm(MN_H, 0) + r"}=\boxed{" + fm(U_HEB, 2) + "}"),
                    'AISC 360-22 H1.2 con (H1-1b); D2 (D2-1); C-6'))
tx.append(r"""\section{Condiciones para la testera del carro}
\begin{itemize}\itemsep0pt
\item Ninguna pieza de la testera ni del motorreductor puede sobresalir del frente de la carcasa del DRS 200 entre """ + fm(YC, 0) + r""" y """ + fm(E, 0) + r"""\,mm sobre el ala del HEB: el golpe debe darlo la carcasa.
\end{itemize}
\section{Supuestos}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item S-057: el paragolpes de poliuretano absorbe por lo menos la energía del carro a la velocidad máxima y no transmite más que $F=""" + kN(F, 1) + r"""$ (sin $\nu$); apoya con una huella de por lo menos """ + fm(E - YC, 0) + r"""\,mm de alto, centrada entre las cartelas, en la banda de la carcasa. A confirmar con la curva fuerza–compresión del Proveedor (Decisión interna D-TR51).
\item S-056: el variador del carro no pasa de """ + fm(F_LIM, 0) + r"""\,Hz.
\end{itemize}
\section{Pendientes}
\begin{itemize}\itemsep0pt
\item Curva fuerza–compresión, energía, huella y fijación del paragolpes del Proveedor para S-057; con los agujeros de fijación definidos se verifican la faja entre cartelas con los agujeros descontados y el corte por rotura (AISC J4.2).
\item Tope dibujado en el CAD del puente y verificado contra la testera del carro cuando tenga CAD.
\end{itemize}
""")
porta = portada([(x[0], x[1]) for x in CH], GOB, [('Cargas', 'ISO 5049-1:1994'), ('Rige', 'AISC 360-22 (LRFD)')],
                'memorias/tope-fin-carro/rev-0/calc.py', 'S-056, S-057')
vals = dict(titulo='Tope de fin de carrera del carro', subtitulo='Scrapper · chapa ¾″ con dos cartelas ½″ en la punta del HEB 120, con paragolpes, contra el bloque DRS 200',
            titulo_corto='Tope del carro', rev='0', fecha='16 de diciembre de 2026')
rc, err, ovf = documento(HERE, 'memoria-tope-fin-carro', vals, porta, "".join(tx))
print('P', round(PR['P'], 1), PR['lc'], 'P2', round(PR2['P'], 1), PR2['lc'], 'F', round(F / 1e3, 1), 'v', round(V_MAX, 3), 'pdflatex', rc, err[:2], 'overfull', ovf,
      [(n[:22], round(u, 2), iso and round(iso, 2)) for n, u, _, iso in CH], 'afin', round(U_AFIN, 2), 'Mcr/My', round(MCR / MY_T))
