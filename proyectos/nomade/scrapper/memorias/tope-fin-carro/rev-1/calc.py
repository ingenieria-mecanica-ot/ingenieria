"""Memoria del tope de fin de carrera del carro del redler: chapa 3/4" x 120 con una cartela central 3/4" hacia la punta, sobre el alma del HEB, soldada con z9
sobre el ala superior del HEB 120 del puente, en el tramo sin barra, 13 mm después del final de la barra (D-TR53, D-TR62), contra la tapa de cabecera de la testera del carro con un taco de poliuretano como almohadilla (D-TR69).
Formato C (D-89, D-95). Fuerza: ISO 5049-1 §3.3.4 (mu = 0,25) sobre la mayor suma de las 2 ruedas de un riel de RISA V28 Pistón
dividida por nu (criterios del tope de fin de vía del puente, D-TR13 / D-TR33). Sin efecto de paragolpes: v < 0,5 m/s (§3.3.7).
Resistencias AISC 360-22 LRFD (D-98, D-TR50): F9, F11, J2.4, J4.2, J10.1 a J10.3, H1.2; control ISO 5049-1 §5.3 y §6.1 lado a lado (D-65).
Unidades: N, mm, MPa. Uso: python3 calc.py"""
import sys, json, math, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
SK = HERE.parents[5] / 'plugin/skills/memoria-calculo'; sys.path.insert(0, str(SK))
import fc, subprocess, esquemas as es
from fc import fm, paso, chequeo, al, portada, documento

# ---------------- demanda: cargas de rueda del carro, RISA V28 Pistón (vínculos M508–M511; lectura de la memoria de potencia del carro)
C = json.load(open(HERE.parents[1] / '_cargas-v28/carro.json'))
def NU(lc):
    if 94 <= lc <= 96: return 1.0                      # servicio
    return 1.5 if lc < 18 else 1.33 if lc < 54 or lc >= 97 else 1.2   # I, II, III, II con rozamiento (97–132)
CASO = lambda lc: 'servicio' if 94 <= lc <= 96 else 'I' if lc < 18 else 'II' if lc < 54 else 'III' if lc < 69 else 'II'
RIEL = {'z = +750': ('M508', 'M511'), 'z = -750': ('M509', 'M510')}
FILAS = [dict(P=(C[pos]['E'][a][lcs]['I'][0] + C[pos]['E'][b][lcs]['I'][0]) / NU(int(lcs)), pos=pos, lc=int(lcs), caso=CASO(int(lcs)), riel=riel)
         for pos in C for lcs in C[pos]['E']['M508'] if int(lcs) <= 68 or 97 <= int(lcs) <= 132 for riel, (a, b) in RIEL.items()]
PR = max(FILAS, key=lambda d: d['P'])
PR2 = max((d for d in FILAS if d['lc'] not in (54, 55)), key=lambda d: d['P'])     # sin la punta del redler apoyada (BLC 25)
MU_BLOQ = 0.25                    # ISO 5049-1 §3.3.4
F = MU_BLOQ * PR['P'] * 1e3       # N, sin ν
NU_III = 1.2                      # ISO §5.3, caso III (D-65: la demanda lleva el ν de la ISO)
FU_T = NU_III * F
# velocidad: motorreductor Lentax KL2 (memoria de potencia del carro): 1410 rpm a 50 Hz, i = 42.72, rueda Ø200
V50 = 1410.0 / 42.72 * math.pi * 0.200 / 60
F_LIM = 60.0                      # Hz, Decisión interna D-TR56 (como el puente, S-T11)
V_MAX = V50 * F_LIM / 50.0
assert V_MAX < 0.5


# ---------------- geometría y material
H, BF, TF, TW, RR = 120.0, 120.0, 11.0, 6.5, 12.0    # HEB 120: h, b, t_f, t_w (CAD, STEP 10.03); r (Fabricante, catálogo HEB)
A_HEB, ZX_HEB, SX_HEB = 3400.0, 165.2e3, 144.1e3     # mm², mm³ (Fabricante, catálogo HEB 120)
HB = 57.15                       # barra □2¼″ sobre el ala (CAD)
Z_CARC = 100.0 - 95.0            # luz tapa de cabecera de la testera–cabeza de la barra (CAD de la testera propia: rodadura Ø200, recorte de la tapa a −95 del eje)
L_CARC, R_PEST = 1440.0 + 19.05 - 1250.0, 114.0    # eje de la rueda a la cara de la tapa de cabecera (punta del cajón 1440 + tapa 19.05 − eje 1250); radio de la pestaña Ø228 (CAD de la testera propia)
L_LIBRE = 100.0                  # HEB sin barra en la punta (CAD, D-TR48)
T, B = 19.05, 120.0              # chapa ¾″ × 120 (D-TR53): ancho del ala, para que el brazo de la garra del carro pase por fuera
TG, DG, DG_T = 19.05, 58.0, 30.0   # 1 cartela ¾″ central, sobre el alma del HEB, hacia la punta: 58 sobre el ala, 30 en el borde de arriba (D-TR53, D-TR62)
WG = 8.0                         # filete z8 a cada lado de la cartela (D-TR53; mínimo de AISC tabla J2.4 para ¾″ = 19,05 > 19 mm)
E = 120.0                        # alto de la chapa sobre el ala superior (D-TR53)
L_LUZ = 13.0                     # luz entre el final de la barra y la chapa: cateto del filete z9 + 4 mm (D-TR53, D-TR62)
X_P = L_LIBRE - L_LUZ            # cara de la chapa a la punta del HEB
W = 9.0                          # filete z9 de la chapa y la cartela sobre el ala (D-TR53, D-TR62)
A_G = 0.707 * W
FY, FU = 225.0, 340.0            # chapa F-24, 16 < e ≤ 40 (IRAM-IAS U 500-503 t.1; C-5 del tope del puente)
FY16 = 235.0                     # HEB 120, e ≤ 16 (ídem)
E_S = 200000.0                   # MPa, módulo de elasticidad (AISC 360-22, nomenclatura)
FEXX = 480.0                     # alambre clase 70
PHI_B, PHI_V, PHI_W, PHI_R, PHI_C = 0.90, 1.00, 0.75, 0.75, 0.90
SA_III, SA_III16 = FY / NU_III, FY16 / NU_III       # ISO §5.3: σa = Rp0,2/ν
SW_TRAC = 153.0 / 275.0 * FY     # ISO tabla 10, filete, caso III, escalada con la fluencia del espesor (Interpretación I-7, D-TR14)
assert X_P - T - DG >= W and L_LUZ >= W and L_CARC - R_PEST > 0 and E > HB + Z_CARC   # la cartela no pasa la punta; la pestaña no toca la chapa

# ---------------- verificaciones
# 1) chapa + cartela como te con el alma comprimida (F9), en la línea del ala superior (C-7)
def SEC(d):
    a1, a2 = B * T, TG * d
    yc = (a1 * T / 2 + a2 * (T + d / 2)) / (a1 + a2)                 # desde la cara interior de la chapa
    ix = B * T ** 3 / 12 + a1 * (yc - T / 2) ** 2 + TG * d ** 3 / 12 + a2 * (T + d / 2 - yc) ** 2
    iy = T * B ** 3 / 12 + d * TG ** 3 / 12
    j = (B * T ** 3 + d * TG ** 3) / 3
    return yc, ix, iy, j, ix / (T + d - yc)
YC_T, IX_T, IY_T, J_T, SC_T = SEC(DG)
MU_P = FU_T * E
MY_T = FY * SC_T                                                  # (F9-3) con S en la punta comprimida; Mp = My (F9-4)
LB = E                                                            # voladizo: de la línea del ala al borde de arriba
BB = -2.3 * ((T + DG) / LB) * math.sqrt(IY_T / J_T)               # (F9-12)
MCR = 1.95 * E_S / LB * math.sqrt(IY_T * J_T) * (BB + math.sqrt(1 + BB ** 2))   # (F9-10)
LAM_G, LAM_P = (T + DG) / TG, 0.84 * math.sqrt(E_S / FY)         # F9.4 (a): d = alto de la te, t_w = espesor de la cartela
assert LAM_G <= LAM_P                                             # Fcr = Fy (F9-17)
MN = min(MY_T, MCR, FY * SC_T)                                  # F9.1, F9.2 (F9-13), F9.4 (F9-16)
U_FLEX = MU_P / (PHI_B * MN)
I_FLEX = (F * E / SC_T) / SA_III
# la cartela se afina hacia arriba: control en otras alturas (mismo M = Fu (e - z))
U_AFIN = max(FU_T * (E - z) / (PHI_B * FY * SEC(DG - (DG - DG_T) * z / E)[4]) for z in range(0, int(E), 5))
assert U_AFIN <= U_FLEX + 1e-9
# 1b) chapa a cada lado de la cartela: voladizo desde su cara, media fuerza a b/4 del eje, faja del alto de contacto (C-8, I-TC3)
A_S, B_LOC = B / 4 - TG / 2, E - (HB + Z_CARC)          # presión uniforme en una huella simétrica de ancho ≤ b: brazo máximo b/4
MU_LOC = FU_T / 2 * A_S
Z_LOC, S_LOC = B_LOC * T ** 2 / 4, B_LOC * T ** 2 / 6
MN_LOC = min(FY * Z_LOC, 1.5 * FY * S_LOC)                        # AISC 360-22 (F11-1)
U_LOC = MU_LOC / (PHI_B * MN_LOC)
# 1b') taco de poliuretano (D-TR69): 2 bulones M10 pasantes en la chapa, a Y_B del eje, a media altura de la banda de contacto
E_TP, D_B, D_H, Y_B, D_REC, H_REC = 25.0, 10.0, 11.0, 30.0, 30.0, 16.0
Z_B = (HB + Z_CARC + E) / 2
assert abs(Y_B - B / 4) < 1e-9                                    # si solo tocan las cabezas, el brazo es el mismo a_s de la flexión local
B_NET = B_LOC - (D_H + 2)                                         # B4.3b
MU_AG = FU_T / B * (B / 2 - Y_B) ** 2 / 2                         # presión uniforme en b, del borde al eje del bulón
MN_AG = min(FY * B_NET * T ** 2 / 4, 1.5 * FY * B_NET * T ** 2 / 6)
U_AG = MU_AG / (PHI_B * MN_AG)
AFG, AFN = B * T, (B - 2 * (D_H + 2)) * T
assert FU * AFN >= FY * AFG and FY / FU <= 0.8                    # F13.1 (a)
LUZ_LL = Y_B - 9.8 - (TG / 2 + WG)                                # punta de la tuerca M10 (17 entre caras) al pie del filete z8
assert LUZ_LL > 0
I_LOC = (F / 2 * A_S / S_LOC) / SA_III
I_AG = (MU_AG / NU_III / (B_NET * T ** 2 / 6)) / SA_III
# 1c) filete cartela–chapa: flujo de corte V Q / I, repartido en 2 filetes
Q_T = B * T * (YC_T - T / 2)
Q_G = FU_T * Q_T / IX_T / 2
RW_G = PHI_W * 0.6 * FEXX * 0.707 * WG
U_FG = Q_G / RW_G
# 2) chapa: corte
VN = 0.6 * FY * B * T
U_CORTE = FU_T / (PHI_V * VN)
I_CORTE = (1.5 * F / (B * T)) / (SA_III / math.sqrt(3))
# 3) filete de la chapa y la cartela sobre el ala: grupo de líneas, método elástico (C-4); x desde la cara de la chapa hacia la punta
LIN_B = [(0.0, B), (T, B - TG), (T + DG, TG)]                   # líneas transversales: (x, largo)
LW = sum(l for _, l in LIN_B) + 2 * DG                           # + 2 líneas longitudinales al pie de la cartela
XB = (sum(x * l for x, l in LIN_B) + 2 * DG * (T + DG / 2)) / LW
IW = sum(l * (x - XB) ** 2 for x, l in LIN_B) + 2 * (DG ** 3 / 12 + DG * (T + DG / 2 - XB) ** 2)
assert T < XB < T + DG
C_MAX = max(XB, T + DG - XB)                                      # fibra más alejada: punta de la cartela (compresión) o cara de la chapa
Q_M, Q_V = MU_P * C_MAX / IW, FU_T / LW
Q_U = math.hypot(Q_M, Q_V)                                       # N/mm, fibra más alejada (momento + corte)
RW = PHI_W * 0.6 * FEXX * A_G                                    # sin aumento direccional (C-4)
U_FIL = Q_U / RW
I_FIL = (Q_U / NU_III / A_G) / SW_TRAC
# 4) ala y alma del HEB bajo el par: tracción en la cara de la chapa, compresión al pie de la cartela (J10)
qx = lambda x: MU_P * (XB - x) / IW
T_U = B * qx(0) + (B - TG) * qx(T) + 2 * (MU_P / IW) * (XB - T) ** 2 / 2
C_U = 2 * (MU_P / IW) * (T + DG - XB) ** 2 / 2 + TG * (-qx(T + DG))
assert abs(T_U - C_U) / T_U < 1e-6                                # el par no tiene resultante vertical
LB_C = T + DG - XB                                               # largo de apoyo de la compresión
TR, BR, CR, WR = 9.525, 55.0, 15.0, 6.0  # rigidizadores de extremo: PL 3/8", ancho, recorte del radio, filete (Decisión interna D-TR55)
HR = H - 2 * TF                                                  # alto libre entre alas
assert BR <= (BF - TW) / 2 and CR >= RR
assert BR + TW / 2 >= B / 3 and TR >= max(T / 2, BR / 16)       # AISC J10.8 (a) y (b)
K_HEB = TF + RR                                                  # k: cara exterior del ala al pie del radio
assert X_P < 10 * TF                                             # J10.1: a menos de 10 tf de la punta, Rn al 50 %
RN1 = 0.5 * 6.25 * FY16 * TF ** 2
U_J1 = T_U / (PHI_B * RN1)
X_C = X_P - (XB + T + DG) / 2                                    # compresión: centro de la zona comprimida a la punta
assert X_C <= H / 2
RN2 = FY16 * TW * (2.5 * K_HEB + LB_C)                           # (J10-3)
RN2T = FY16 * TW * (2.5 * K_HEB + XB)                           # (J10-3) para la tracción: largo XB desde la cara de la chapa
U_J2 = max(C_U / RN2, T_U / RN2T)
RN3 = (0.40 * TW ** 2 * (1 + (4 * LB_C / H - 0.2) * (TW / TF) ** 1.5) if LB_C / H > 0.2
       else 0.40 * TW ** 2 * (1 + 3 * (LB_C / H) * (TW / TF) ** 1.5)) * math.sqrt(E_S * FY16 * TF / TW)   # (J10-5b) / (J10-5a)
U_J3 = C_U / (0.75 * RN3)
# 4b) panel del alma del HEB bajo el par (J10.6), con alpha Pr = Fu como axial del HEB
PY_H = FY16 * A_HEB
assert FU_T <= 0.4 * PY_H                                         # (J10-9)
RN6 = 0.60 * FY16 * H * TW
U_J6 = T_U / (PHI_B * RN6)
# 5) HEB 120 en la punta: tracción y flexión (H1.2, con Pc = φt Pn de D2); la fuerza entra 180 mm sobre su eje (C-6)
PU_H, MU_H = FU_T, FU_T * (H / 2 + E)
PN_H, MN_H = PHI_B * FY16 * A_HEB, PHI_B * FY16 * ZX_HEB
R_H = PU_H / PN_H
U_HEB = R_H + 8 / 9 * MU_H / MN_H if R_H >= 0.2 else R_H / 2 + MU_H / MN_H
I_HEB = (F / A_HEB + F * (H / 2 + E) / SX_HEB) / SA_III16

CH = [  # (título, DCR, φ, control ISO)
    ('Chapa y cartela: flexión (AISC F9)', U_FLEX, PHI_B, I_FLEX),
    ('Chapa junto a la cartela: flexión local (AISC F11)', U_LOC, PHI_B, I_LOC),
    ('Filete cartela–chapa (AISC J2.4)', U_FG, PHI_W, None),
    ('Chapa: corte (AISC J4.2)', U_CORTE, PHI_V, I_CORTE),
    ('Filete sobre el ala del HEB (AISC J2.4)', U_FIL, PHI_W, I_FIL),
    ('Ala del HEB: flexión local (AISC J10.1)', U_J1, PHI_B, None),
    ('Alma del HEB: fluencia local (AISC J10.2)', U_J2, 1.0, None),
    ('Alma del HEB: aplastamiento (AISC J10.3)', U_J3, 0.75, None),
    ('Alma del HEB: corte del panel (AISC J10.6)', U_J6, PHI_B, None),
    ('HEB 120 en la punta: tracción y flexión (AISC H1.2)', U_HEB, PHI_B, I_HEB),
    ('Chapa en los agujeros del taco (AISC F11, B4.3b)', U_AG, PHI_B, I_AG)]
IM = lambda c: c[3] if c[3] is not None else 0.0
GOB = max(range(len(CH)), key=lambda i: CH[i][1])           # AISC rige (D-TR50)
assert all(max(c[1], IM(c)) < 1 for c in CH)

def kN(x, d=1): return fm(x / 1e3, d) + r"\,\mathrm{kN}"
COMB = "combinación " + str(PR['lc']) + ", posición «" + PR['pos'].split(' · ')[0].capitalize() + "»"

# ---------------- esquema: vista lateral de la punta (mm); x a lo largo del riel desde la punta del HEB, y desde la cara superior del ala
YC = HB + Z_CARC; YR = HB + 100
ESQ = r"""\begin{tikzpicture}[x=0.225mm,y=0.225mm,font=\scriptsize]
\fill[gray!18] (-300,-120) rectangle (""" + f"{X_P:.0f}" + r""",0); \draw (-300,-120) -- (""" + f"{X_P:.0f}" + r""",-120) -- (""" + f"{X_P:.0f}" + r""",0) -- (-300,0); \draw (-300,-11) -- (""" + f"{X_P:.0f}" + r""",-11) (-300,-109) -- (""" + f"{X_P:.0f}" + r""",-109);
\fill[gray!40] (-300,0) rectangle (-""" + f"{L_LUZ:.0f}" + r""",57.15); \draw (-300,0) -- (-""" + f"{L_LUZ:.0f}" + r""",0) -- (-""" + f"{L_LUZ:.0f}" + r""",57.15) -- (-300,57.15);
\fill[gray!55] (19.05,0) -- (""" + f"{T + DG:.2f}" + r""",0) -- (""" + f"{T + DG_T:.2f}" + r""",120) -- (19.05,120) -- cycle; \draw (19.05,0) -- (""" + f"{T + DG:.2f}" + r""",0) -- (""" + f"{T + DG_T:.2f}" + r""",120) -- (19.05,120);
\fill[black!70] (0,0) rectangle (19.05,120);
\draw[thick] (-300,""" + f"{YC:.1f}" + r""") -- (-25,""" + f"{YC:.1f}" + r""") -- (-25,""" + f"{YR + 144.35:.1f}" + r""") -- (-300,""" + f"{YR + 144.35:.1f}" + r""");
\draw (-234,""" + f"{YR:.1f}" + r""") circle (100); \draw[dashed] (-234,""" + f"{YR:.1f}" + r""") circle (114);
\draw[dash dot,red!70!black] (-234,40) -- (-234,""" + f"{YC + 240:.0f}" + r""");
\fill[orange!45] (-25,""" + f"{YC:.1f}" + r""") rectangle (0,120); \draw (-25,""" + f"{YC:.1f}" + r""") rectangle (0,120);
\draw[thin] (-12,110) -- (25,235); \node[anchor=west] at (25,235) {taco de poliuretano 25};
\draw[-latex,red,thick] (-85,105) -- (-27,105); \node[red,above] at (-55,105) {$F$};
\node[anchor=west] at (-290,""" + f"{YR + 125:.0f}" + r""") {testera del carro};
\node at (-210,-60) {HEB 120}; \node at (-205,28) {barra □2¼″};
\node[anchor=west] at (150,90) {chapa ¾″ × 120}; \draw[thin] (10,90) -- (150,90);
\node[anchor=west] at (150,55) {cartela central ¾″, z8 a cada lado}; \draw[thin] (60,55) -- (150,55);
\node[anchor=west] at (150,20) {z9 sobre el ala}; \draw[thin] (""" + f"{T + DG:.0f}" + r""",3) -- (150,20);
\foreach \x in {-234,-25,-""" + f"{L_LUZ:.0f}" + r""",0,""" + f"{X_P:.0f}" + r"""} \draw[thin] (\x,-125) -- (\x,-200);
\draw[|<->|,thin] (-234,-150) -- node[below] {209} (-25,-150); \draw[|<->|,thin] (-25,-150) -- node[above] {25} (0,-150); \draw[|<->|,thin] (0,-150) -- node[below] {""" + fm(X_P, 0) + r"""} (""" + f"{X_P:.0f}" + r""",-150);
\draw[|<->|,thin] (-""" + f"{L_LUZ:.0f}" + r""",-185) -- (0,-185); \node[below left] at (-""" + f"{L_LUZ:.0f}" + r""",-187) {""" + fm(L_LUZ, 0) + r"""};
\draw[|<->|,thin] (112,0) -- (112,120); \node[anchor=east] at (110,108) {120}; \draw[thin] (""" + f"{T + DG_T:.2f}" + r""",120) -- (117,120);
\draw[thin] (0,120) -- (0,175) (19.05,120) -- (19.05,175) (""" + f"{T + DG_T:.2f}" + r""",120) -- (""" + f"{T + DG_T:.2f}" + r""",150);
\draw[|<->|,thin] (19.05,145) -- node[above] {30} (""" + f"{T + DG_T:.2f}" + r""",145); \draw[|<->|,thin] (0,165) -- (19.05,165); \node[anchor=west] at (22,167) {19.05};
\draw[thin] (""" + f"{T + DG:.2f}" + r""",0) -- (""" + f"{T + DG:.2f}" + r""",-35); \draw[|<->|,thin] (19.05,-25) -- node[below] {""" + fm(DG, 0) + r"""} (""" + f"{T + DG:.2f}" + r""",-25);
\draw[|<->|,thin] (-120,57.15) -- node[left] {5} (-120,""" + f"{YC:.1f}" + r""");
\end{tikzpicture}"""

FSL = [NU_III / (c[1] * c[2]) for c in CH]
ISO = lambda c: fm(c[3], 2) if c[3] is not None else '---'
tx = [r"""%% contenido: union
\section{Objeto, alcance y revisiones}
Se verifica el tope de fin de carrera del carro del redler en cada punta del riel del carro: una chapa con una cartela central soldada sobre el ala superior del HEB 120 del puente, encima de su alma, en el tramo sin barra de la punta, que frena la testera del carro por su tapa de cabecera, a través de un taco de poliuretano abulonado a la chapa. Hay un tope por riel y por punta (4 por puente).

Fuera del alcance: la testera del carro, que tiene sus memorias.
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 28 dic 2026 & Emisión\\
1 & 28 dic 2026 & Emisión con cargas RISA V26\\ 2 & 30 dic 2026 & Testera del carro de diseño propio, motorreductor KL2 y cargas RISA V28\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Cargas: bloqueo de la traslación §3.3.4 ($\mu=0.25$), caso III con $\nu=1.2$ (§5.3); paragolpes §3.3.7. Control lado a lado: $\sigma_a=R_{p0.2}/\nu$ (§5.3) y filetes por la tabla 10 (Decisión interna D-65)\\
AISC 360-22 & Rige: resistencias LRFD D2, F9, F11, H1.2, J2.4, J4.2, J10.1 a J10.3 y J10.6 a J10.8; agujeros B4.3b y F13.1 (Decisión interna D-98, D-TR50)\\
IRAM-IAS U 500-503 & F-24 por espesor, tabla 1: chapa y cartela $16<e\le40$; HEB $e\le16$ ($F_u=340$\,MPa, menor que los 360 de U 500-42: lado seguro)\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item I-TC1. La chapa con la cartela central se verifica como una te con el alma comprimida (F9): el ala es la chapa y el alma, la cartela. El pandeo local de la cartela se verifica con $d$ igual al alto total de la te. Interpretación I-TC1 (Decisión interna D-TR55).
\item I-TC2. Largo sin arriostrar $L_b$: el voladizo desde la línea del ala superior hasta el borde de arriba. Interpretación I-TC2 (Decisión interna D-TR55).
\item I-TC3. Flexión local de la chapa a cada lado de la cartela: voladizo desde la cara de la cartela, con presión uniforme del taco en una huella simétrica respecto de la cartela, de ancho hasta $b$: media fuerza a $b/4$ del eje como máximo y una faja del alto de la banda de contacto. El taco es simétrico respecto de la cartela y sus bulones están a $b/4$ del eje: si el golpe entra solo por las cabezas, el brazo es el mismo. Interpretación I-TC3 (Decisión interna D-TR55).
\item I-TC4. Filete sobre el ala por el método elástico de líneas, con el momento fuera del plano del grupo; el par resultante (tracción en la cara de la chapa, compresión al pie de la cartela) se toma como la doble fuerza concentrada de J10 (J10.1, J10.2 con $l_b=\bar x$ para la tracción, J10.3 y J10.6 con el alto del HEB como $d_c$). Interpretación I-TC4 (Decisión interna D-TR55).
\end{itemize}
\begin{itemize}\itemsep0pt
\item C-1. La llegada al tope con los motores andando se toma como el bloqueo de la traslación de ISO §3.3.4 (caso III): la fuerza es $\mu P$ con $\mu=0.25$ (Interpretación I-2, Decisión interna D-TR13). La velocidad no llega a 0.5\,m/s (paso «Velocidad del carro»), por lo que la ISO 5049-1 §3.3.7 no pide considerar paragolpes. El taco de poliuretano solo ablanda el contacto (Decisión interna D-TR69): no se le atribuye energía ni reducción de la fuerza, y el tope verifica con $F$ aunque el taco falte o se aplaste.
\item C-2. El tope recibe las 2 ruedas de un riel; $P$ es la mayor suma de las 2 ruedas de un riel de RISA V28 Pistón dividida por $\nu$, en todas las combinaciones (Decisión interna D-CR46, D-TR33).
\item C-3. La fuerza se aplica en el borde superior de la chapa (el contacto del taco con la tapa de cabecera va de """ + fm(YC, 0) + r""" a """ + fm(E, 0) + r"""\,mm sobre el ala): mayor brazo.
\item C-4. Filete sobre el ala: I-TC4. El grupo de líneas (cara de la chapa, dorso a cada lado de la cartela, pie y punta de la cartela) toma el momento y el corte, sin contar el apoyo de la chapa sobre el ala y sin aumento direccional de J2.4. La compresión entra al ala justo sobre el alma del HEB.
\item C-5. Golpe ocasional: sin verificación de fatiga.
\item C-6. RISA V28 Pistón ya lleva al puente la inercia del carro contra el tope (BLC 16) y el bloqueo de sus ruedas (BLC 22, LC 62 y 63). El tope cambia por dónde entra esa fuerza: se verifica aquí el HEB en la punta (Modelo estructural).
\item C-7. Sección de la te: I-TC1; largo sin arriostrar: I-TC2.
\item C-8. Flexión local de la chapa a cada lado de la cartela: I-TC3.
\item C-9. La chapa va """ + fm(L_LUZ, 0) + r"""\,mm después del final de la barra, en el tramo de """ + fm(L_LIBRE, 0) + r"""\,mm sin barra de la punta del HEB: al tocar, la rueda queda sobre la barra, lejos de su final (Decisión interna D-TR53, D-TR62). La luz deja lugar al filete z9 de la cara de la chapa sin tocar la barra.
\item C-10. Las verificaciones del ala y el alma del HEB (J10.1, J10.2, J10.3 y J10.6) no llevan control lado a lado: la ISO 5049-1 no tiene una verificación de fuerzas concentradas sobre el perfil.
\item C-11. Tamaño mínimo de filete, AISC 360-22 tabla J2.4: cartela–chapa, parte más delgada ¾″ = 19.05\,mm $>$ 19\,mm, mínimo 8\,mm; chapa y cartela sobre el ala, parte más delgada $t_f=11$\,mm, mínimo 5\,mm. Se usa z8 en el primero y z9 en el segundo.
\end{itemize}

\section{Datos de entrada}
\begin{center}""" + ESQ + r"""\\[2pt]{\footnotesize Vista lateral de la punta del riel del carro con la testera del carro contra el tope (mm). La chapa va sobre el ala, en el tramo sin barra; cotas desde la cara interior de la chapa. El taco de poliuretano va entre la carcasa y la chapa, en la banda de contacto.}\end{center}
\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}l X r >{\raggedright\arraybackslash}p{38mm}@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$P$ & Mayor suma de las 2 ruedas de un riel, sin $\nu$ & """ + fm(PR['P'], 1) + r"""\,kN & Modelo estructural (""" + COMB + r""")\\
$n_m$, $i$ & Motor a 50\,Hz y reducción & 1410\,rpm; 42.72 & Fabricante (Lentax KL2, catálogo 723)\\
$f_{max}$ & Frecuencia máxima del variador del carro & """ + fm(F_LIM, 0) + r"""\,Hz & Decisión interna D-TR56\\
$t\times b$ & Chapa del tope & """ + fm(T, 2) + r""" × """ + fm(B, 0) + r"""\,mm & Decisión interna D-TR53\\
$t_c$; $d_c$, $d_{c,s}$ & Cartela central: espesor; ancho en la línea del ala y en el borde de arriba & """ + fm(TG, 1) + "; " + fm(DG, 0) + ", " + fm(DG_T, 0) + r"""\,mm & Decisión interna D-TR53, D-TR62\\
$w_c$ & Filete cartela–chapa, a cada lado & """ + fm(WG, 0) + r"""\,mm & Decisión interna D-TR53\\
$e$ & Alto de la chapa sobre el ala superior & """ + fm(E, 0) + r"""\,mm & Decisión interna D-TR53\\
$l_g$, $x_p$ & Luz barra–chapa; cara de la chapa a la punta del HEB & """ + fm(L_LUZ, 0) + ", " + fm(X_P, 0) + r"""\,mm & Decisión interna D-TR53, D-TR62\\
$w$ & Filete de la chapa y la cartela sobre el ala & """ + fm(W, 0) + r"""\,mm & Decisión interna D-TR53, D-TR62\\
\bottomrule\end{tabularx}\end{center}
\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}l X r >{\raggedright\arraybackslash}p{38mm}@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$h_b$ & Barra □2¼″ sobre el ala & """ + fm(HB, 2) + r"""\,mm & CAD\\
$l_l$ & HEB sin barra en la punta & """ + fm(L_LIBRE, 0) + r"""\,mm & CAD (Decisión interna D-TR48)\\
$e_t$; $y_b$; $d_h$ & Taco: espesor; bulón al eje de la cartela; agujero en la chapa & """ + fm(E_TP, 0) + "; " + fm(Y_B, 0) + "; " + fm(D_H, 0) + r"""\,mm & Decisión interna D-TR69\\
$s_c$ & Luz tapa de cabecera–cabeza de la barra & """ + fm(Z_CARC, 1) + r"""\,mm & Supuesto S-TR03\\
$l_c$, $r_p$ & Eje de la rueda a la cara de la tapa de cabecera; radio de la pestaña & """ + fm(L_CARC, 0) + ", " + fm(R_PEST, 1) + r"""\,mm & Supuesto S-TR03\\
$h$, $b_f$, $t_f$, $t_w$ & HEB 120 & 120, 120, """ + fm(TF, 0) + ", " + fm(TW, 1) + r"""\,mm & CAD\\
$r$, $A$, $Z_x$, $S_x$ & HEB 120 & 12\,mm; 34.0\,cm²; 165.2 y 144.1\,cm³ & Fabricante (catálogo HEB)\\
$F_y^{ch}$, $F_u^{m}$; $F_y^{H}$ & F-24: chapa y cartela ($16<e\le40$), fluencia y rotura; HEB ($e\le16$), fluencia & """ + fm(FY, 0) + ", " + fm(FU, 0) + "; " + fm(FY16, 0) + r"""\,MPa & Norma (U 500-503 t.1)\\
$E$ & Módulo de elasticidad del acero & 200\,000\,MPa & Norma (AISC 360-22, nomenclatura)\\
$F_{EXX}$ & Alambre clase 70 & """ + fm(FEXX, 0) + r"""\,MPa & Decisión interna D-94\\
$\sigma_{w}$ & Filete, tracción, caso III, ISO t.10 escalada & """ + fm(SW_TRAC, 1) + r"""\,MPa & Norma; I-7 (D-TR14)\\\bottomrule\end{tabularx}\end{center}

\subsection{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l >{\raggedright\arraybackslash}p{38mm}@{}}\toprule Símbolo & Significado & Unidad & Origen\\\midrule
$P$ & Mayor suma de las 2 ruedas de un riel, sin $\nu$ & kN & Modelo estructural\\
$\mu$ & Rozamiento de bloqueo de la traslación & -- & Norma (ISO §3.3.4)\\
$\nu$ & Coeficiente de mayoración, caso III & -- & Norma (ISO §5.3)\\
$F$, $F_u$ & Fuerza contra el tope, sin y con $\nu$ & kN & Cálculo\\
$n_m$, $i$, $D$ & Motor a 50\,Hz, reducción y diámetro de rodadura & rpm, --, mm & Fabricante (Lentax); CAD\\
$f_{max}$, $v$ & Frecuencia máxima del variador y velocidad del carro & Hz, m/s & Decisión interna D-TR56; cálculo\\
$e_t$, $y_b$, $d_h$ & Espesor del taco; bulón del taco al eje de la cartela; agujero & mm & Decisión interna D-TR69\\
$b_n$ & Alto neto de la faja en los agujeros & mm & Norma (AISC B4.3b)\\
$A_{fg}$, $A_{fn}$; $Y_t$ & Área bruta y neta de la chapa como ala de la te; coeficiente de F13.1 & mm², -- & Norma (AISC F13.1)\\
$t$, $b$ & Espesor y ancho de la chapa & mm & Decisión interna D-TR53\\
$t_c$, $d_c$, $d_{c,s}$ & Espesor de la cartela; ancho en la línea del ala y en el borde de arriba & mm & Decisión interna D-TR53, D-TR62\\
$a_s$ & Brazo de media fuerza a la cara de la cartela, $b/4-t_c/2$ & mm & I-TC3\\
$w$, $w_c$ & Filete sobre el ala y filete cartela–chapa & mm & Decisión interna D-TR53, D-TR62\\
$e$, $l_g$, $x_p$ & Alto de la chapa; luz barra–chapa; cara de la chapa a la punta del HEB & mm & Decisión interna D-TR53, D-TR62\\
$h_b$, $l_l$ & Alto de la barra y largo del HEB sin barra en la punta & mm & CAD\\
$s_c$, $l_c$, $r_p$ & Luz tapa de cabecera–barra; eje de la rueda a la tapa; radio de la pestaña & mm & Supuesto S-TR03\\
$h$, $b_f$, $t_f$, $t_w$, $r$ & HEB 120: alto, ancho, alas, alma, radio de acuerdo & mm & CAD; Fabricante\\
$A$, $Z_x$, $S_x$ & HEB 120: área, módulos plástico y elástico & mm², mm³ & Fabricante\\
$F_y^{ch}$, $F_y^{H}$, $F_u^{m}$ & Fluencia de la chapa y la cartela, fluencia del HEB, rotura del F-24 & MPa & Norma (U 500-503 t.1)\\
$E$ & Módulo de elasticidad & MPa & Norma (AISC 360-22)\\
$F_{EXX}$ & Resistencia del alambre & MPa & Decisión interna D-94\\\bottomrule\end{tabularx}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l >{\raggedright\arraybackslash}p{38mm}@{}}\toprule Símbolo & Significado & Unidad & Origen\\\midrule
$M_u$ & Momento mayorado en la sección verificada & kN\,m & Cálculo\\
$\bar y$, $I_x$, $S_c$ & Te chapa + cartela: baricentro desde la cara interior, inercia y módulo a la punta de la cartela & mm, mm$^4$, mm³ & Cálculo\\
$I_y$, $J$ & Te: inercia lateral y constante de torsión & mm$^4$ & Cálculo\\
$d$ & Alto total de la te, $t+d_c$ & mm & AISC F9\\
$L_b$, $B$ & Largo sin arriostrar y coeficiente de (F9-12) & mm, -- & I-TC2; AISC F9\\
$M_p$, $M_y$, $M_{cr}$, $M_n$ & Momento plástico, de fluencia, de pandeo lateral y nominal & kN\,m & AISC F9\\
$F_{cr}$ & Tensión crítica de pandeo local de la cartela & MPa & AISC F9.4\\
$b_s$ & Faja de chapa a cada lado de la cartela: alto de la banda de contacto & mm & I-TC3\\
$Q$, $q_c$ & Momento estático de la chapa y fuerza por mm en cada filete cartela–chapa & mm³, N/mm & Cálculo\\
$V_n$ & Resistencia nominal a corte de la chapa & kN & AISC J4.2\\
$L_w$, $\bar x$, $I_w$ & Grupo de filetes sobre el ala: largo, baricentro desde la cara de la chapa, inercia por mm de garganta & mm, mm, mm³ & Cálculo\\
$q_u$ & Fuerza por mm de filete en la cara de la chapa & N/mm & Cálculo\\
$T_u$, $C_u$, $l_b$ & Tracción y compresión del par sobre el ala; largo de apoyo de la compresión & kN, kN, mm & Cálculo\\
$k$ & Cara exterior del ala al pie del radio del HEB, $t_f+r$ & mm & Fabricante\\
$r_n$, $R_n$ & Resistencia del filete por mm; resistencia nominal a fuerza concentrada & N/mm, kN & AISC J2.4, J10\\
$k_{ds}$ & Aumento direccional del filete (se toma 1) & -- & AISC J2.4; C-4\\
$P_u$, $P_n$ & Tracción mayorada y nominal del HEB & kN & AISC D2, H1.2\\
$\phi$ & Factor de resistencia AISC & -- & Norma\\
$\sigma_a$, $\sigma_w$ & Tensión admisible ISO, $R_{p0.2}/\nu$, y del filete (tabla 10) & MPa & Norma (ISO §5.3, t.10)\\\bottomrule\end{tabularx}\end{center}

\section{Resumen}
\begin{center}\small\begin{tabular}{@{}lrrrr@{}}\toprule Verificación & DCR & Sin $\phi$ & FS limpio & ISO (control)\\\midrule
""" + "".join((r"\textbf{" + c[0] + "}" if i == GOB else c[0]) + " & " + fm(c[1], 2) + " & " + fm(c[1] * c[2], 2) + " & " + fm(FSL[i], 1) + " & " + ISO(c) + r"\\" + "\n" for i, c in enumerate(CH)) + r"""\bottomrule\end{tabular}\end{center}
DCR: demanda con $\nu=1.2$ sobre $\phi R_n$. Sin $\phi$: DCR por $\phi$. FS limpio: $R_n$ sobre la demanda sin $\nu$. ISO (control): tensión con la fuerza sin $\nu$ sobre $\sigma_a=R_{p0.2}/\nu$ (en filetes, sobre la tabla 10). Todas las verificaciones con """ + COMB + r""".

\section{Demanda}
"""]
tx.append(paso('Fuerza contra el tope', al(r"F=\mu\,P", r"F=0.25\cdot" + fm(PR['P'], 1) + r"\,\mathrm{kN}", r"F=\boxed{" + kN(F, 1) + "}"), 'ISO 5049-1 §3.3.4; C-1, C-2', 'Las 2 ruedas del riel bloqueadas, con los motores andando.'))
tx.append(paso('Fuerza mayorada', al(r"F_u=\nu\,F", r"F_u=1.2\cdot" + kN(F, 1), r"F_u=\boxed{" + kN(FU_T, 1) + "}"), 'ISO 5049-1 §5.3 (caso III); Decisión interna D-65', 'Demanda para las resistencias LRFD.'))
tx.append(paso('Velocidad del carro', al(r"v=\frac{n_m}{i}\,\frac{\pi\,D}{60}\,\frac{f_{max}}{50}", r"v=\frac{1410}{42.72}\cdot\frac{\pi\cdot0.200}{60}\cdot\frac{" + fm(F_LIM, 0) + r"}{50}", r"v=\boxed{" + fm(V_MAX, 2) + r"\,\mathrm{m/s}}<0.5\,\mathrm{m/s}"), 'ISO 5049-1 §3.3.7; Decisión interna D-TR56', 'Por debajo de 0.5 m/s la ISO no pide considerar el efecto de paragolpes en la estructura.'))
tx.append(paso('Posición de la rueda al tocar', al(r"l_c+e_t-l_g=" + fm(L_CARC, 0) + "+" + fm(E_TP, 0) + "-" + fm(L_LUZ, 0) + r"=\boxed{" + fm(L_CARC + E_TP - L_LUZ, 0) + r"\,\mathrm{mm}}", r"l_c-r_p=\boxed{" + fm(L_CARC - R_PEST, 1) + r"\,\mathrm{mm}}"), 'CAD; Fabricante; C-9', 'Con el taco sin comprimir, el eje de la rueda queda ' + fm(L_CARC + E_TP - L_LUZ, 0) + ' mm antes del final de la barra; sin taco, a ' + fm(L_CARC - L_LUZ, 0) + ' mm. Aun sin taco, la pestaña no toca la chapa.'))
tx.append(r"\section{Verificaciones}" + "\n")
tx.append(chequeo(CH[0][0], COMB, r"$" + fm(MU_P / 1e6, 2) + r"\,\mathrm{kN\,m}$", r"$" + fm(PHI_B * MN / 1e6, 2) + r"\,\mathrm{kN\,m}$", U_FLEX))
tx.append(paso('Momento en la línea del ala', al(r"M_u=F_u\,e", r"M_u=" + fm(FU_T, 0) + r"\cdot" + fm(E, 0), r"M_u=\boxed{" + fm(MU_P / 1e6, 2) + r"\,\mathrm{kN\,m}}"), 'C-3', 'La chapa y la cartela trabajan en voladizo desde la línea del ala superior.'))
tx.append(paso('Sección te: chapa más cartela', al(r"\bar y=\frac{b\,t\,\frac{t}{2}+t_c\,d_c\,(t+\frac{d_c}{2})}{b\,t+t_c\,d_c}=\boxed{" + fm(YC_T, 1) + r"\,\mathrm{mm}}",
                                                     r"I_x=\boxed{" + fm(IX_T / 1e6, 3) + r"\cdot10^6\,\mathrm{mm^4}},\quad S_c=\frac{I_x}{t+d_c-\bar y}=\boxed{" + fm(SC_T / 1e3, 1) + r"\cdot10^3\,\mathrm{mm^3}}"),
                    'Geometría; C-7, I-TC1', 'El baricentro se mide desde la cara interior de la chapa; la punta de la cartela es la fibra comprimida.'))
tx.append(paso('Fluencia', al(r"M_p=M_y=F_y^{ch}\,S_c", r"M_y=" + fm(FY, 0) + r"\cdot" + fm(SC_T, 0), r"M_y=\boxed{" + fm(MY_T / 1e6, 2) + r"\,\mathrm{kN\,m}}"), 'AISC 360-22 (F9-3), (F9-4)', 'Alma comprimida: el momento plástico se limita al de fluencia.'))
tx.append(paso('Pandeo lateral', al(r"B=-2.3\,\frac{d}{L_b}\sqrt{\frac{I_y}{J}}=-2.3\cdot\frac{" + fm(T + DG, 2) + "}{" + fm(LB, 0) + r"}\sqrt{\frac{" + fm(IY_T, 0) + "}{" + fm(J_T, 0) + r"}}=" + fm(BB, 2),
                                     r"M_{cr}=\frac{1.95\,E}{L_b}\sqrt{I_y\,J}\,\left(B+\sqrt{1+B^2}\right)=\boxed{" + fm(MCR / 1e6, 0) + r"\,\mathrm{kN\,m}}\gg M_y"),
                    'AISC 360-22 (F9-10), (F9-12), (F9-13); I-TC2', 'Voladizo corto y ancho: el pandeo lateral no gobierna.'))
tx.append(paso('Pandeo local de la cartela', al(r"\frac{d}{t_c}=\frac{t+d_c}{t_c}=\frac{" + fm(T + DG, 2) + "}{" + fm(TG, 1) + r"}=" + fm(LAM_G, 2) + r"\le0.84\sqrt{\frac{E}{F_y^{ch}}}=" + fm(LAM_P, 1),
                                                   r"F_{cr}=F_y^{ch}\ \Rightarrow\ M_n=F_{cr}\,S_c=\boxed{" + fm(FY * SC_T / 1e6, 2) + r"\,\mathrm{kN\,m}}"),
                    'AISC 360-22 F9.4 (a), (F9-16), (F9-17); I-TC1', 'La cartela es un alma con borde libre; d es el alto total de la te.'))
tx.append(paso('Resistencia a flexión', al(r"\phi M_n=0.9\,\min(M_y;\ M_{cr};\ F_{cr}S_c)", r"\phi M_n=\boxed{" + fm(PHI_B * MN / 1e6, 2) + r"\,\mathrm{kN\,m}}"), 'AISC 360-22 F9', 'El pandeo local del ala (F9.3) no aplica: la chapa está traccionada. Hacia arriba la cartela se afina a ' + fm(DG_T, 0) + r' mm y el momento baja a cero: la mayor relación está en la línea del ala (' + fm(U_AFIN, 2) + ').'))
tx.append(paso('Control ISO', al(r"\frac{F\,e/S_c}{\sigma_a}=\frac{" + fm(F * E / SC_T, 1) + "}{" + fm(SA_III, 1) + r"}=\boxed{" + fm(I_FLEX, 2) + "}"), 'ISO 5049-1 §5.3'))
tx.append(chequeo(CH[1][0], COMB, r"$" + fm(MU_LOC / 1e6, 3) + r"\,\mathrm{kN\,m}$", r"$" + fm(PHI_B * MN_LOC / 1e6, 3) + r"\,\mathrm{kN\,m}$", U_LOC))
tx.append(paso('Momento en la chapa junto a la cartela', al(r"M_u=\frac{F_u}{2}\,a_s,\quad a_s=\frac{b}{4}-\frac{t_c}{2}=" + fm(A_S, 2) + r"\,\mathrm{mm}", r"M_u=\frac{" + fm(FU_T, 0) + r"}{2}\cdot" + fm(A_S, 2), r"M_u=\boxed{" + fm(MU_LOC / 1e6, 3) + r"\,\mathrm{kN\,m}}"), 'I-TC3'))
tx.append(paso('Resistencia de la faja', al(r"\phi M_n=\phi\,F_y^{ch}\,\frac{b_s\,t^2}{4}\le\phi\,1.5\,F_y^{ch}\,\frac{b_s\,t^2}{6},\quad b_s=" + fm(B_LOC, 1) + r"\,\mathrm{mm}", r"\phi M_n=\boxed{" + fm(PHI_B * MN_LOC / 1e6, 3) + r"\,\mathrm{kN\,m}}"), 'AISC 360-22 (F11-1); I-TC3', 'Faja del alto de la banda de contacto con la carcasa.'))
tx.append(paso('Control ISO', al(r"\frac{6\,(F/2)\,a_s/(b_s\,t^2)}{\sigma_a}=\frac{" + fm(F / 2 * A_S / S_LOC, 1) + "}{" + fm(SA_III, 1) + r"}=\boxed{" + fm(I_LOC, 2) + "}"), 'ISO 5049-1 §5.3'))
tx.append(chequeo(CH[2][0], COMB, r"$" + fm(Q_G, 0) + r"\,\mathrm{N/mm}$", r"$" + fm(RW_G, 0) + r"\,\mathrm{N/mm}$", U_FG))
tx.append(paso('Flujo de corte entre chapa y cartela', al(r"Q=b\,t\,(\bar y-t/2)=\boxed{" + fm(Q_T, 0) + r"\,\mathrm{mm^3}}",
                                                         r"q_c=\frac{F_u\,Q}{2\,I_x}=\frac{" + fm(FU_T, 0) + r"\cdot" + fm(Q_T, 0) + r"}{2\cdot" + fm(IX_T, 0) + r"}=\boxed{" + fm(Q_G, 0) + r"\,\mathrm{N/mm}}"),
                    'Resistencia de materiales', 'Dos filetes: uno a cada lado de la cartela.'))
tx.append(paso('Resistencia del filete', al(r"\phi r_n=\phi\,0.6\,F_{EXX}\,0.707\,w_c", r"\phi r_n=0.75\cdot0.6\cdot" + fm(FEXX, 0) + r"\cdot0.707\cdot" + fm(WG, 0), r"\phi r_n=\boxed{" + fm(RW_G, 0) + r"\,\mathrm{N/mm}}"), 'AISC 360-22 (J2-4), $k_{ds}=1$', 'Corte longitudinal: la tabla 10 de la ISO no se aplica como control en esta fila.'))
tx.append(chequeo(CH[3][0], COMB, "$" + kN(FU_T) + "$", "$" + kN(PHI_V * VN) + "$", U_CORTE))
tx.append(paso('Corte de la chapa', al(r"\phi V_n=\phi\,0.6\,F_y^{ch}\,b\,t", r"\phi V_n=1.0\cdot0.6\cdot" + fm(FY, 0) + r"\cdot" + fm(B, 0) + r"\cdot" + fm(T, 2), r"\phi V_n=\boxed{" + kN(PHI_V * VN) + "}"), 'AISC 360-22 (J4-3)'))
tx.append(chequeo(CH[4][0], COMB, r"$" + fm(Q_U, 0) + r"\,\mathrm{N/mm}$", r"$" + fm(RW, 0) + r"\,\mathrm{N/mm}$", U_FIL))
tx.append(paso('Grupo de filetes sobre el ala', al(r"L_w=b+(b-t_c)+t_c+2d_c=\boxed{" + fm(LW, 0) + r"\,\mathrm{mm}},\quad \bar x=\boxed{" + fm(XB, 1) + r"\,\mathrm{mm}}",
                                                r"I_w=\textstyle\sum l\,(x-\bar x)^2+2\left[\frac{d_c^3}{12}+d_c\,(t+\frac{d_c}{2}-\bar x)^2\right]=\boxed{" + fm(IW / 1e6, 3) + r"\cdot10^6\,\mathrm{mm^3}}"),
                    'Método elástico; C-4', 'Cara de la chapa, dorso a cada lado de la cartela, pie y punta de la cartela; $x$ desde la cara de la chapa.'))
tx.append(paso('Fuerza por mm en la fibra más alejada', al(r"c_{max}=\max(\bar x;\ t+d_c-\bar x)=" + fm(C_MAX, 1) + r"\,\mathrm{mm}", r"q_u=\sqrt{\left(\frac{M_u\,c_{max}}{I_w}\right)^2+\left(\frac{F_u}{L_w}\right)^2}=\sqrt{" + fm(Q_M, 0) + r"^2+" + fm(Q_V, 0) + r"^2}=\boxed{" + fm(Q_U, 0) + r"\,\mathrm{N/mm}}"), 'Equilibrio; C-4'))
tx.append(paso('Resistencia del filete', al(r"\phi r_n=\phi\,0.6\,F_{EXX}\,0.707\,w", r"\phi r_n=0.75\cdot0.6\cdot" + fm(FEXX, 0) + r"\cdot0.707\cdot" + fm(W, 0), r"\phi r_n=\boxed{" + fm(RW, 0) + r"\,\mathrm{N/mm}}"), 'AISC 360-22 (J2-4), $k_{ds}=1$'))
tx.append(paso('Control ISO', al(r"\frac{q_u/(\nu\,0.707\,w)}{\sigma_w}=\frac{" + fm(Q_U / NU_III / A_G, 1) + "}{" + fm(SW_TRAC, 1) + r"}=\boxed{" + fm(I_FIL, 2) + "}"), 'ISO 5049-1 §6.1, tabla 10; I-7'))
tx.append(chequeo(CH[5][0], COMB, "$" + kN(T_U) + "$", "$" + kN(PHI_B * RN1) + "$", U_J1))
tx.append(paso('Par sobre el ala', al(r"T_u=C_u=\textstyle\int_{q>0} q\,dl=\boxed{" + kN(T_U) + r"},\quad l_b=t+d_c-\bar x=\boxed{" + fm(LB_C, 1) + r"\,\mathrm{mm}}"), 'Método elástico; C-4', 'La tracción está en la cara de la chapa; la compresión, al pie de la cartela, sobre el alma.'))
tx.append(paso('Flexión local del ala', al(r"\phi R_n=0.9\cdot0.5\cdot6.25\,F_y^{H}\,t_f^2=0.9\cdot0.5\cdot6.25\cdot" + fm(FY16, 0) + r"\cdot" + fm(TF, 0) + r"^2=\boxed{" + kN(PHI_B * RN1) + "}"), 'AISC 360-22 J10.1 (J10-1)', 'La carga cubre todo el ancho del ala y está a ' + fm(X_P, 0) + ' mm de la punta, menos que $10\\,t_f$: resistencia al 50\\,\\%.'))
tx.append(chequeo(CH[6][0], COMB, "$" + kN(C_U) + "$", "$" + kN(min(RN2, RN2T)) + "$", U_J2))
tx.append(paso('Fluencia local del alma', al(r"\phi R_n=1.0\,F_y^{H}\,t_w\,(2.5\,k+l_b)=" + fm(FY16, 0) + r"\cdot" + fm(TW, 1) + r"\cdot(2.5\cdot" + fm(K_HEB, 0) + "+" + fm(LB_C, 1) + r")=\boxed{" + kN(RN2) + "}",
                                               r"\text{tracción, } l_b=\bar x:\ \phi R_n=" + fm(FY16, 0) + r"\cdot" + fm(TW, 1) + r"\cdot(2.5\cdot" + fm(K_HEB, 0) + "+" + fm(XB, 1) + r")=\boxed{" + kN(RN2T) + "}"),
                    'AISC 360-22 J10.2 (J10-3)', 'J10.2 rige para las dos fuerzas del par, a menos del alto del perfil de la punta (compresión a ' + fm(X_C, 0) + ' mm).'))
tx.append(chequeo(CH[7][0], COMB, "$" + kN(C_U) + "$", "$" + kN(0.75 * RN3) + "$", U_J3))
tx.append(paso('Aplastamiento del alma', al(r"\frac{l_b}{d}=" + fm(LB_C / H, 2) + r">0.2",
                                             r"\phi R_n=0.75\cdot0.40\,t_w^2\left[1+\left(\frac{4\,l_b}{d}-0.2\right)\left(\frac{t_w}{t_f}\right)^{1.5}\right]\sqrt{\frac{E\,F_y^{H}\,t_f}{t_w}}=\boxed{" + kN(0.75 * RN3) + "}"),
                    'AISC 360-22 J10.3 (J10-5b), $Q_f=1$', 'Compresión a menos de d/2 de la punta. El pandeo lateral del alma (J10.4) es solo para fuerzas simples: no aplica a un par.'))
tx.append(chequeo(CH[8][0], COMB, "$" + kN(T_U) + "$", "$" + kN(PHI_B * RN6) + "$", U_J6))
tx.append(paso('Corte del panel del alma', al(r"\alpha P_r=F_u=" + kN(FU_T) + r"\le0.4\,P_y=0.4\,F_y^{H}A=" + kN(0.4 * PY_H),
                                               r"\phi R_n=0.9\cdot0.60\,F_y^{H}\,d_c\,t_w=0.9\cdot0.60\cdot" + fm(FY16, 0) + r"\cdot" + fm(H, 0) + r"\cdot" + fm(TW, 1) + r"=\boxed{" + kN(PHI_B * RN6) + "}"),
                    'AISC 360-22 J10.6 (J10-9); I-TC4', 'El par sobre el ala corta el panel del alma del HEB.'))
tx.append(chequeo(CH[9][0], COMB, "$" + fm(MU_H / 1e6, 2) + r"\,\mathrm{kN\,m}$", "$" + fm(MN_H / 1e6, 1) + r"\,\mathrm{kN\,m}$", U_HEB))
tx.append(paso('Tracción y flexión del HEB', al(r"\frac{P_u}{\phi P_n}=\frac{" + fm(PU_H / 1e3, 1) + "}{" + fm(PN_H / 1e3, 0) + r"}=" + fm(R_H, 3),
                                              r"\frac{P_u}{2\phi P_n}+\frac{M_u}{\phi M_n}=" + fm(R_H / 2, 3) + "+" + r"\frac{" + fm(FU_T, 0) + r"\cdot" + fm(H / 2 + E, 0) + "}{" + fm(MN_H, 0) + r"}=\boxed{" + fm(U_HEB, 2) + "}"),
                    'AISC 360-22 H1.2 con (H1-1b); D2 (D2-1); C-6'))
tx.append(chequeo(CH[10][0], COMB, "$" + fm(MU_AG / 1e6, 3) + r"\,\mathrm{kN\,m}$", "$" + fm(PHI_B * MN_AG / 1e6, 3) + r"\,\mathrm{kN\,m}$", U_AG))
tx.append(paso('Flexión de la faja en la línea del bulón', al(r"M_u=\frac{F_u}{b}\,\frac{(b/2-y_b)^2}{2}=\boxed{" + fm(MU_AG / 1e6, 3) + r"\,\mathrm{kN\,m}}", r"b_n=b_s-(d_h+2)=" + fm(B_LOC, 1) + "-" + fm(D_H + 2, 0) + r"=\boxed{" + fm(B_NET, 1) + r"\,\mathrm{mm}}", r"\phi M_n=\phi\,F_y^{ch}\,\frac{b_n\,t^2}{4}\le\phi\,1.5\,F_y^{ch}\,\frac{b_n\,t^2}{6}=\boxed{" + fm(PHI_B * MN_AG / 1e6, 3) + r"\,\mathrm{kN\,m}}"), 'AISC 360-22 F11.1 (F11-1), B4.3b', 'Dos agujeros de ' + fm(D_H, 0) + ' mm para los bulones M10 del taco, a ' + fm(Y_B, 0) + ' mm del eje de la cartela.'))
tx.append(paso('Agujeros en el ala traccionada de la te', al(r"F_u^{m}A_{fn}=" + fm(FU * AFN / 1e3, 0) + r"\,\mathrm{kN}\ \ge\ Y_t\,F_y^{ch}A_{fg}=" + fm(FY * AFG / 1e3, 0) + r"\,\mathrm{kN}"), 'AISC 360-22 F13.1 (a), $Y_t=1$', 'La chapa es el ala traccionada de la te. La rotura en los agujeros no aplica y no se reduce la flexión de la chapa con la cartela.'))
tx.append(r"""\section{Taco de poliuretano}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Dato & Valor\\\midrule
Pieza & Poliuretano macizo, 90 Shore A, """ + fm(B, 0) + r""" de ancho × """ + fm(B_LOC, 0) + r""" de alto × """ + fm(E_TP, 0) + r"""\,mm de espesor (1 por tope, 4 en total)\\
Posición & Cara de la chapa del lado de la barra, a ras del borde superior y de los bordes laterales de la chapa\\
Fijación & 2 bulones M10 × 50 clase 8.8 con 2 arandelas y tuerca autofrenante, a """ + fm(Y_B, 0) + r"""\,mm del eje de la cartela y a """ + fm(E - Z_B, 0) + r"""\,mm del borde superior de la chapa\\
Alojamiento & Ø""" + fm(D_REC, 0) + " × " + fm(H_REC, 0) + r"""\,mm de profundidad en el taco: la cabeza queda hundida unos 7\,mm\\
Agujeros en la chapa & 2 × Ø""" + fm(D_H, 0) + r"""\,mm\\\bottomrule\end{tabularx}\end{center}
La fuerza $F$ llega por contacto: los bulones solo sostienen el taco. El taco es una pieza de desgaste y se repone sin tocar la soldadura. El tope verifica sin él.
""")
tx.append(r"""\section{Rigidizadores de extremo del HEB}
La punta del HEB no tiene otra restricción al giro alrededor de su eje: se dispone un par de rigidizadores transversales de todo el alto, a ras de la punta (AISC 360-22 J10.7). Pieza: PL ⅜″ F-24 de $b_r=""" + fm(BR, 0) + r"""$\,mm de ancho y $h_r=h-2t_f=""" + fm(HR, 0) + r"""$\,mm de alto, con las esquinas internas recortadas """ + fm(CR, 0) + r"""\,mm por el radio de unión; filete z""" + fm(WR, 0) + r""" al alma y a las dos alas, de los dos lados. Sus dimensiones cumplen J10.8:
\[ b_r+\frac{t_w}{2}=""" + fm(BR + TW / 2, 1) + r"""\,\mathrm{mm}\ \ge\ \frac{b}{3}=""" + fm(B / 3, 1) + r"""\,\mathrm{mm}\qquad\text{(J10.8 a)}\]
\[ t_r=""" + fm(TR, 2) + r"""\,\mathrm{mm}\ \ge\ \max\!\left(\frac{t}{2};\ \frac{b_r}{16}\right)=""" + fm(max(T / 2, BR / 16), 2) + r"""\,\mathrm{mm}\qquad\text{(J10.8 b)}\]
\[ h_r=h-2t_f\quad\text{(todo el alto: J10.7 y J10.8 c)}\]
Verifica.
""")
tx.append(r"""\section{Condiciones para la testera del carro}
\begin{itemize}\itemsep0pt
\item Ninguna pieza de la testera ni del motorreductor puede sobresalir de la tapa de cabecera entre """ + fm(YC, 0) + r""" y """ + fm(E, 0) + r"""\,mm sobre el ala del HEB: el golpe debe darlo la tapa de cabecera. Los 4 bulones M8 de esa tapa quedan a 71.5\,mm del centro, fuera del ancho del taco (60\,mm a cada lado).
\end{itemize}
\section{Supuestos y pendientes}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item Supuesto S-TR03, a verificar: medidas de la testera propia del carro que tocan el tope. Cara de la tapa de cabecera a """ + fm(L_CARC, 0) + r"""\,mm del eje de la rueda, luz de """ + fm(Z_CARC, 0) + r"""\,mm con la cabeza de la barra y pestaña de radio """ + fm(R_PEST, 0) + r"""\,mm. Salen de la geometría de cálculo de la testera (memoria de la testera del carro, Decisión interna D-CR37), que todavía no se cotejó con el CAD terminado.
\item Tope dibujado en el CAD del puente.
\end{itemize}
""")
porta = portada([(x[0], x[1]) for x in CH], GOB, [('Cargas', 'ISO 5049-1:1994'), ('Rige', 'AISC 360-22 (LRFD)')],
                'memorias/tope-fin-carro/rev-1/calc.py', 'S-TR03 (medidas de la testera propia que tocan el tope).')
vals = dict(titulo='Tope de fin de carrera del carro', subtitulo='Scrapper · chapa ¾″ con una cartela central ¾″ sobre el ala superior del HEB 120, en el tramo sin barra, con taco de poliuretano, contra la tapa de cabecera de la testera del carro',
            titulo_corto='Tope del carro', rev='2', fecha='30 de diciembre de 2026')
json.dump(dict(F=F, L_LIBRE=L_LIBRE, L_LUZ=L_LUZ, T=T, B=B, E=E, W=W, TG=TG, DG=DG, DG_T=DG_T, WG=WG, L_CARC=L_CARC, E_TP=E_TP, Y_B=Y_B, Z_B=Z_B, D_H=D_H, D_REC=D_REC, H_REC=H_REC, HB=HB, Z_CARC=Z_CARC, TR=TR, BR=BR, CR=CR, WR=WR), open(HERE / 'valores.json', 'w'))
def tp(rojo='', ancho=4.4, n='tope'):
    """Vista lateral de la punta: ala y alma del HEB, chapa y cartela. rojo: parte que se verifica."""
    e = es.E(ancho, -45, 115, n); c = lambda k: es.R if k in rojo else es.N
    e.rec(-40, -TF, X_P, 0, c=c('ala')).linea((-40, -60), (X_P, -60), (X_P, -TF), c=c('alma'), e='thin').tex(30, -38, 'alma', c=c('alma'))
    e.rec(0, 0, T, E, c=c('chapa')).pol([(T, 0), (T + DG, 0), (T + DG_T, E), (T, E)], c=c('cartela'))
    if 'fg' in rojo: e.linea((T, 4), (T, E - 4), c=es.R, e='ultra thick')
    if 'fa' in rojo: e.linea((0, 0), (T + DG, 0), c=es.R, e='ultra thick')
    if 'heb' in rojo: e.linea((X_P, -60), (X_P, 0), c=es.R, e='ultra thick')
    return e.fle((-24, E - 3), (0, E - 3), '$F_u$')
def f_dcl():
    e = tp(ancho=7.5, n='dcl'); x1 = T + DG
    e.fle((x1 + 22, 3), (0, 3), c=es.Z).tex(x1 + 24, 3, '$F_u$ (corte en el filete)', 'west', es.Z).fle((4, -18), (4, 0), c=es.Z).tex(2, -20, '$T_u$', 'north east', es.Z).fle((x1 - 6, 0), (x1 - 6, -18), c=es.Z).tex(x1 - 4, -20, '$C_u$', 'north west', es.Z)
    return '% esq:dcl\n' + e.out()
ISO = r'Control con la ISO 5049-1: la tensión sin mayorar se compara con la admisible, que ya lleva el coeficiente $\nu$.'
EXP = {'Control ISO': [ISO, ISO, ISO],
       'Momento en la chapa junto a la cartela': ['Cada mitad de la chapa trabaja como un voladizo que sale de la cartela y lleva la mitad de la fuerza.'],
       'Corte de la chapa': ['Resistencia al corte de la sección de la chapa en su base, sobre el ala.'],
       'Fuerza por mm en la fibra más alejada': ['El filete sobre el ala toma el corte y el momento de la fuerza; se suma lo que le toca al milímetro más cargado.'],
       'Resistencia del filete': ['Resistencia de 1 mm de filete, por la garganta.'],
       'Tracción y flexión del HEB': ['La fuerza del tope tira del HEB a lo largo y, por actuar sobre el ala, también lo flexiona; se suman los dos efectos.']}
PIC = ['chapa cartela', 'chapa', 'fg', 'chapa', 'fa', 'ala', 'alma', 'alma', 'alma', 'heb', 'chapa']
def completar(t):
    """Cuerpo libre antes de las verificaciones y, en cada una, la parte que se verifica en rojo."""
    from control_memoria import args
    t = t.replace(r"\section{Verificaciones}", r"\begin{center}" + '\n' + f_dcl() + r"\end{center}{\footnotesize Cuerpo libre de la chapa con su cartela. Rojo: fuerza del taco. Azul: lo que devuelve el ala del HEB por los filetes: corte, tracción del lado del carro y compresión en la punta de la cartela.}" + '\n' + r"\section{Verificaciones}", 1)
    for tit, exps in EXP.items():
        for x in exps:
            for cmd in ('paso', 'pasofig'):
                k = '\\' + cmd + '{' + tit + '}{}'
                if k in t: t = t.replace(k, k[:-1] + x + '}', 1); break
            else: raise SystemExit('sin paso: ' + tit)
    out, i = [], 0
    for k, m in enumerate(re.finditer(r'\\chequeo(?![a-zA-Z])', t)):
        j = args(t, m.end(), 6)[1]; out.append(t[i:j] + r'\begin{center}' + tp(PIC[k]).out() + r'\end{center}' + '\n'); i = j
    return ''.join(out) + t[i:]
fc.CAB += es.MACRO
rc, err, ovf = documento(HERE, 'memoria-tope-fin-carro', vals, porta, completar("".join(tx)))
print('P', round(PR['P'], 1), PR['lc'], 'P2', round(PR2['P'], 1), PR2['lc'], 'F', round(F / 1e3, 1), 'v', round(V_MAX, 3), 'pdflatex', rc, err[:2], 'overfull', ovf,
      [(n[:22], round(u, 2), iso and round(iso, 2)) for n, u, _, iso in CH], 'afin', round(U_AFIN, 2), 'Mcr/My', round(MCR / MY_T))
print('AVISOS', es.AVISOS)
sys.exit(subprocess.run([sys.executable, str(SK / 'control_memoria.py'), str(HERE / 'memoria-tope-fin-carro.tex')]).returncode)
