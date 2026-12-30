"""Memoria del tope de fin de vía del puente, formato C (D-89, D-95, D-96): tope abulonado a fricción sobre el patín del
riel A75, sin agujerear el riel (concepto A, D-TR13). Cargas ISO 5049-1 (§3.3.4 bloqueo, caso III); bulones pretensados ISO §6.3
(tablas 12 a 16); resistencias AISC 360-22 LRFD (D-98): F11, J2.4, J3.10, J4.2, J7. Material IRAM-IAS U 500-503 tabla 1.
Cargas: reacciones Y de RISA V28 Pistón (D-TR31) de _cargas-v28/puente.json, divididas por ν.
Unidades: N, mm, MPa. Uso: python3 calc.py"""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC')); SK = HERE.parents[5] / 'plugin/skills/memoria-calculo'; sys.path.insert(0, str(SK))
import fc, re, subprocess, esquemas as es
from fc import fm, paso, chequeo, al, portada, documento
# ---------------- cargas: ruedas sin ν (casos I, II y servicio)
RX = {p: {lc: {n: q['R'][n][lc] for n in q['R']} for lc in q['R']['N1']} for p, q in json.load(open(HERE.parents[1] / '_cargas-v28/puente.json')).items()}
CASO = {**{lc: ('I', 1.5) for lc in range(8, 18)}, **{lc: ('II', 1.33) for lc in (*range(18, 54), *range(97, 133))}, **{lc: ('III', 1.2) for lc in range(54, 69)}, **{lc: ('S', 1.0) for lc in (94, 95, 96)}}
RIEL = {'x+': ('N1', 'N393'), 'x−': ('N2', 'N392')}
PR = None
for pos, Rp in RX.items():
    for lc in CASO:
        if str(lc) not in Rp: continue
        rr = Rp[str(lc)]
        for riel, (a, b) in RIEL.items():
            p = (rr[a][1] + rr[b][1]) / CASO[lc][1]
            if PR is None or p > PR['P']:
                PR = dict(P=p, pos=pos, lc=lc, caso=CASO[lc][0], riel=riel)
P_III = max((Rp[str(lc)][a][1] + Rp[str(lc)][b][1]) / 1.2 for Rp in RX.values() for lc in range(54, 69) if str(lc) in Rp for a, b in RIEL.values())
MU_BLOQ = 0.25                                    # ISO 5049-1 §3.3.4
F = MU_BLOQ * PR['P'] * 1e3                       # N por tope: las 2 ruedas del riel bloqueadas (D-TR13, I-2)
NU_III, NUT_III = 1.2, 1.1                        # ISO §5.3 (caso III) y tabla 13
V_50HZ = 24.7                                     # m/min a 50 Hz (memoria de motores)

# ---------------- material (IRAM-IAS U 500-503:2012 tabla 1, F-24)
RP_40, RP_16, RA_MIN = 225.0, 235.0, 340.0       # 16 < e ≤ 40; e ≤ 16; Ra mín. 3 ≤ e ≤ 100
SA_I, SA_III = RP_40 / 1.5, RP_40 / NU_III        # ISO §5.3: σa = Rp0,2/ν
SW_360 = dict(corte=141.0, trac=141.0, comp=163.0)  # ISO tabla 10, Fe 360 (Rp 235), caso III, filete
SW_430 = dict(corte=153.0, trac=153.0, comp=176.0)  # ISO tabla 10, Fe 430 (Rp 275), caso III, filete
R_W = min(SW_360['trac'] / 235.0, SW_430['trac'] / 275.0)   # I-7: menor relación σw/Rp de la tabla
SW = {k: SW_430[k] / 275.0 * RP_40 for k in SW_430}         # I-7: con la fluencia IRAM del espesor soldado
SW_ALT = {k: SW_360[k] / 235.0 * RP_40 for k in SW_360}     # sensibilidad: relación del Fe 360

# ---------------- geometría propuesta A [mm]; z desde el eje del riel, y desde la cara superior de la placa base (= apoyo del patín), x desde el frente
T_BASE = T_BAR = 38.1                    # 1½″
T_CAL, T_POST, T_TACO = 9.525, 31.75, 76.2    # ⅜″, 1¼″, 3″
L_BASE, B_BASE = 500.0, 420.0            # placa base: largo × ancho (z de −210 a 210)
H_RIEL, B_PATIN = 85.0, 200.0            # A75: h1, b1 (DIN 536-1 tabla 1)
B2, F2, F3 = 90.0, 15.4, 11.0            # A75: b2, f2, f3 (DIN 536-1 tabla 1 y figura 1)
TAN_ALA = (F2 - F3) / (B_PATIN / 2 - B2 / 2)     # pendiente de la cara superior del ala
Z_AR, Z_BUL, Z_BAR_EXT = 90.0, 120.0, 150.0      # arista interior de la barra, bulón, borde exterior de la barra
Z_CAL = (132.0, 150.0)                   # calce, soldado a la placa base; la barra apoya en su borde exterior
DZ_TOL = 2.0                             # juego del agujero (1) + corte (1)
H_ALA_AR = F3 + TAN_ALA * (B_PATIN / 2 - Z_AR)   # espesor del ala bajo la arista
X_BUL = (60.0, 440.0)                    # bulones desde el frente de la placa (lado testera)
L_BAR = 500.0
Z_POST = 170.0; L_POST = 500.0; H_POST, B_POST_TOP = 285.0, 120.0
Y_TACO = (H_RIEL + 140.0, H_RIEL + 200.0)  # taco: de 140 a 200 sobre el hongo (D-TR59)
Y_C = sum(Y_TACO) / 2                    # resultante del contacto, sobre la cara superior de la placa base
Z_TACO = (110.0, 210.0)
Z_PAREDES, T_PARED = (131.0, 181.0), 15.875   # caras exteriores de las almas a cada lado del eje del riel (Supuesto S-053, CAD)
Z_PARED = Z_PAREDES[0]                  # lado más desfavorable: contacto más lejos del poste
A_FIL, A_FIL_T = 8.0, 14.0              # filetes poste–base y taco–poste
D_B, P_R, D2, D3 = 20.0, 2.5, 18.376, 16.933
D_AG = 22.0
N_BUL, FP, AS, RM_B = 4, 155e3, 245.0, 1000.0    # ISO tabla 14; Rm mín. 1000 (ISO §6.3.1.3)
RM_B_MAX = 1200.0                                # ISO §6.3.1.3: 10.9 con Rm de 1000 a 1200 (para la tuerca, I-6)
M_TUERCA, T_ARAND = 18.0, 4.0
MU = 0.30                                # ISO tabla 12, superficies simplemente preparadas (I-4)

# ---------------- 1) apriete: barra apoyada en la arista (z 90) y en el borde exterior del calce (z 150)
a_, c_ = Z_BUL - Z_AR, Z_CAL[1] - Z_BUL
def kk(s_):                      # barra rígida de 60 corrida s_: arista en 90+s_, borde exterior en min(150, 150+s_)
    za, ze = Z_AR + s_, min(Z_CAL[1], Z_BAR_EXT + s_)
    return (ze - Z_BUL) / (ze - za)
K = kk(0.0); K_LO, K_HI = min(kk(-DZ_TOL), kk(DZ_TOL)), max(kk(-DZ_TOL), kk(DZ_TOL))
PEND_BAR = (H_ALA_AR - T_CAL) / (Z_CAL[1] - Z_AR)          # la barra baja hacia afuera menos que el ala: no toca el ala más allá de la arista
assert T_CAL < H_ALA_AR and PEND_BAR < TAN_ALA
BORDES = (Z_BUL - Z_AR, Z_BAR_EXT - Z_BUL, X_BUL[0])
# ---------------- 2) cargas del tope sobre los bulones (lado seguro: un solo taco cargado y los dos efectos en el mismo bulón, H8)
M_T = F * Y_C
BRAZO = X_BUL[1] - X_BUL[0]
dN_X = M_T / BRAZO                                   # vuelco longitudinal, un solo bulón
D_P = M_T / (2 * L_POST / 3)                         # resultante de cada mitad del pie del poste (distribución triangular)
dN_P = D_P * (Z_POST + B_PATIN / 2) / (Z_BUL + B_PATIN / 2)   # palanqueo: placa rígida que gira contra el borde opuesto del patín
dN_P_UP = D_P * (Z_POST - B_PATIN / 2) / (Z_BUL + B_PATIN / 2)   # mitad traccionada: gira sobre el borde del patín z = 100 (cota del bulón opuesto)
dN = dN_X + dN_P
# control Kulak (Guide 2.ª ed., §17.5, ec. 17.5, Douty–McGuire): palanqueo de T-stub; a: bulón–punto de palanca (borde del patín z 100), b: bulón–cara del poste (z 154)
A_K, B_K, W_K, AB_K = Z_BUL - B_PATIN / 2, Z_POST - T_POST / 2 - Z_BUL, L_POST / 2, math.pi * D_B ** 2 / 4
TERM_K = W_K * T_BASE ** 4 / (A_K * B_K ** 2 * AB_K)
Q_T_K = max(0.0, (0.5 - TERM_K / 30) / ((A_K / B_K) * (A_K / (3 * B_K) + 1) + TERM_K / 6))
H_AIRE = H_ALA_AR - PEND_BAR * (Z_BUL - Z_AR)          # hueco entre placa base y barra en el bulón
LG = T_BAR + H_AIRE + T_BASE + 2 * T_ARAND
TAB16 = [(88, 76.3), (94, 79.0), (100, 82.0)]       # ISO tabla 16, M20, caso III [mm, kN]
def interp(x, t):
    for (x0, y0), (x1, y1) in zip(t, t[1:]):
        if x0 <= x <= x1: return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise ValueError(x)
NA = interp(LG, TAB16) * 1e3
U_NA = dN / NA
# ---------------- 3) deslizamiento ISO §6.3: cara inferior μ 0,30; cara superior sobre el ala inclinada μ útil en x (H7)
MU_SUP = math.sqrt(MU ** 2 - TAN_ALA ** 2)
def sum_ta(k): return k * N_BUL * (FP - NA) * (MU + MU_SUP) / NUT_III   # ISO §6.3.2 al pie de la letra: se resta N_a admisible en cada bulón
U_DESL, U_DESL_LO = F / sum_ta(K), F / sum_ta(K_LO)
# ---------------- 4) barra: flexión neta y corte (estado permanente: σa del caso I)
B_EF = 37.0 + 2 * T_BAR; B_NET = B_EF - D_AG
assert B_EF / 2 <= X_BUL[0]                          # colabora todo el ancho también en el bulón del extremo (H2)
W_NET = B_NET * T_BAR ** 2 / 6
def m_bar(za): a, c = Z_BUL - za, Z_CAL[1] - Z_BUL; return FP * a * c / (a + c)
SIG_BAR, SIG_BAR_LO = m_bar(Z_AR) / W_NET, max(m_bar(Z_AR - DZ_TOL), m_bar(Z_AR + DZ_TOL)) / W_NET
V_BAR = max(K, 1 - K) * FP; TAU_BAR = 1.5 * V_BAR / (B_NET * T_BAR)
U_BAR, U_BAR_LO, U_BAR_V = SIG_BAR / SA_I, SIG_BAR_LO / SA_I, TAU_BAR / (SA_I / math.sqrt(3))
# ---------------- 5) placa base: (a) local en el bulón, (1−k)·Fp·c (H5); (b) voladizo del poste (H1); suma en la línea de bulones
M_LOC = (1 - K) * FP * c_
SIG_LOC = M_LOC / (B_NET * T_BASE ** 2 / 6)
W_VOL_B = (L_POST / 2 - D_AG) * T_BASE ** 2 / 6      # mitad del poste, menos un agujero
SIG_VOL_B = D_P * (Z_POST - Z_BUL) / W_VOL_B
SIG_VOL_E = D_P * (Z_POST - B_PATIN / 2) / ((L_POST / 2) * T_BASE ** 2 / 6)   # en el borde del patín, sin bulón (lado seguro)
U_BASE = (SIG_LOC + SIG_VOL_B) / SA_I                # suma con σa del caso I: lado seguro
U_BASE_E = SIG_VOL_E / SA_III
# ---------------- 6) poste (1¼″ × 500): flexión, corte y torsión por la excentricidad del contacto
Z_CONT = max(Z_TACO[0], Z_PARED - T_PARED) / 2 + min(Z_TACO[1], Z_PARED) / 2; E_T = Z_POST - Z_CONT   # centro del contacto taco–alma
assert Z_TACO[0] <= Z_PAREDES[0] - T_PARED and Z_TACO[1] >= Z_PAREDES[1]   # el taco toma el alma entera de los dos lados
V_P = F; M_P = M_T
SIG_P = M_P / (T_POST * L_POST ** 2 / 6); TAU_P = 1.5 * V_P / (T_POST * L_POST)
TAU_T = V_P * E_T / (L_POST * T_POST ** 2) * (3 + 1.8 / (L_POST / T_POST))    # Shigley ec. (3-40)
SIG_CP = math.sqrt(SIG_P ** 2 + 3 * (TAU_P + TAU_T) ** 2); U_POST = SIG_CP / SA_III
# ---------------- 7) filetes poste–base (2 × 500): flexión, corte y torsión (H6); ISO §6.1 con tabla 10 escalada (I-7)
a_g = A_FIL / math.sqrt(2)
SIG_W = M_P / (2 * a_g * L_POST ** 2 / 6); TAU_WV = V_P / (2 * a_g * L_POST)
J_U = 2 * (L_POST ** 3 / 12 + L_POST * (T_POST / 2) ** 2)                   # momento polar del grupo de 2 líneas [mm³]
TAU_WT = V_P * E_T * math.hypot(L_POST / 2, T_POST / 2) / (a_g * J_U)
TAU_W = TAU_WV + TAU_WT                                                      # suma en el extremo, lado seguro
SIG_WCP = math.sqrt((SIG_W * SA_III / SW['trac']) ** 2 + 2 * (TAU_W * SA_III / SW['corte']) ** 2)
U_W = SIG_WCP / SA_III
A_SH = 1.414 * A_FIL * L_POST; I_SH = 0.707 * A_FIL * L_POST ** 3 / 6        # Shigley tabla 9-2, caso 2
TAU_SH = math.hypot(V_P / A_SH + TAU_WT, M_P * (L_POST / 2) / I_SH)
U_SH = TAU_SH / (0.30 * 482.0)                                               # tabla 9-4, E70
# ---------------- 8) taco–poste: contacto en el canto del poste; 2 filetes verticales toman F·e como par
H_TACO = Y_TACO[1] - Y_TACO[0]
F_FIL_T = V_P * E_T / T_POST
U_WT = F_FIL_T / (A_FIL_T / math.sqrt(2) * H_TACO) / SW['trac']
U_CANTO = V_P / (T_POST * H_TACO) / SA_III
# ---------------- 9) testera: todo F por el canto de un alma de 5/8″ (lado seguro)
SIG_ALMA = V_P / (T_PARED * H_TACO); U_ALMA = SIG_ALMA / SA_III
SIG_TACO = V_P * (Z_POST - T_POST / 2 - Z_CONT) / (H_TACO * T_TACO ** 2 / 6); U_TACO = SIG_TACO / SA_III   # taco en voladizo desde la cara del poste
A_FIL_C = 6.0                                                                # filetes calce–placa base (2 × 500)
F_CAL = F * MU_SUP / (MU + MU_SUP)                                           # fricción de la cara superior que pasa por el calce
TAU_CAL = F_CAL / (2 * A_FIL_C / math.sqrt(2) * L_BAR); U_CAL = math.sqrt(2) * TAU_CAL / SW['corte']   # ISO §6.1: sqrt(2·τ²) contra σw
RN_APL = min(1.2 * (B_EF / 2 - D_AG / 2), 2.4 * D_B) * T_BAR * RA_MIN; U_APL = F * NU_III / (0.75 * RN_APL)   # AISC J3.11, un solo bulón
# ---------------- 10) rosca: rompe antes el bulón (I-6)
A_SN = math.pi * D_B * (P_R / 2 + (D_B - D2) * math.tan(math.radians(30))) / P_R
A_SG = math.pi * D3 * (P_R / 2 + (D2 - D3) * math.tan(math.radians(30))) / P_R
F_ROT = AS * RM_B
FU_TUERCA_MIN = AS * RM_B_MAX / (0.6 * A_SN * (M_TUERCA - P_R))
L_REQ_B = F_ROT / (0.6 * RM_B * A_SG) + P_R; U_ROSCA_B = L_REQ_B / M_TUERCA
U_ROT = (FP + dN) / F_ROT
L_BUL_MIN = LG + M_TUERCA + 2 * P_R; L_BUL = 120.0
# ---------------- 11) AISC J3.9/J3.10 deslizamiento (cargas × 1,2 contra φ·Rn); Du = 1,0 con Tb = apriete instalado (D-TR50)
DU, TB_C, PHI_D, FEXX, PHI_W = 1.0, 155e3, 1.0, 480.0, 0.75
FU_D = F * NU_III
KSC = 1 - dN * NU_III / (DU * TB_C)
RSTR = PHI_D * DU * 1.0 * TB_C * K * (MU + MU_SUP) * (N_BUL - 1 + KSC)
U_CIR_DESL = FU_D / (RSTR * K_LO / K)                  # mismo k peor que la ISO
q_u = NU_III * math.hypot(V_P / (2 * L_POST) + TAU_WT * a_g, M_P / (2 * L_POST ** 2 / 6))
U_CIR_W = q_u / (PHI_W * 0.6 * FEXX * a_g)
# ---------------- 12) posición en el riel
X_RUEDA_FRENTE = 219.0
X_MIN_EXTREMO = 1000.0 - X_RUEDA_FRENTE - T_TACO     # cara frontal de la placa (detrás del taco) al extremo del riel
assert 170 < PR['P'] < 195 and abs(K - 0.5) < 1e-9 and min(BORDES) >= 26 and dN_P_UP < dN_P and L_BUL >= L_BUL_MIN and 0.07 < TAN_ALA < 0.09
UMAX = max(U_DESL_LO, U_CIR_DESL, U_BAR, U_BAR_LO, U_BAR_V, U_BASE, U_BASE_E, U_POST, U_W, U_WT, U_CANTO, U_ALMA, U_ROT, U_TACO, U_CAL)
assert UMAX < 1

# ---------------- resistencias AISC 360-22 LRFD (D-98); apriete con ν del caso I (criterio C-10)
FY, FU, FY16 = RP_40, RA_MIN, RP_16          # IRAM-IAS U 500-503 t.1: 16 < e ≤ 40 / e ≤ 16
NU_I = 1.5
PHI_B, PHI_V, PHI_C = 0.90, 1.00, 0.90
ZS = 1.5                                       # Z/S de una sección rectangular (F11: Mn = Fy Z ≤ 1,6 Fy S)
M_BAR_U = NU_I * max(m_bar(Z_AR - DZ_TOL), m_bar(Z_AR), m_bar(Z_AR + DZ_TOL))
PMN_BAR = PHI_B * FY * B_NET * T_BAR ** 2 / 4
V_BAR_U = NU_I * V_BAR; PVN_BAR = PHI_V * 0.6 * FY * B_NET * T_BAR
SIG_BASE_U = NU_I * SIG_LOC + NU_III * SIG_VOL_B; PF_BASE = PHI_B * ZS * FY
SIG_BASE_EU = NU_III * SIG_VOL_E
SIG_P_U = NU_III * SIG_P; TAU_P_U = NU_III * (TAU_P + TAU_T); PV_P = PHI_V * 0.6 * FY
RW8 = PHI_W * 0.6 * FEXX * 0.707 * A_FIL; RBM8 = PHI_W * 0.6 * FU * A_FIL
RW10 = PHI_W * 0.6 * FEXX * 0.707 * A_FIL_T
RW6 = PHI_W * 0.6 * FEXX * 0.707 * A_FIL_C
Q_T_U = NU_III * F_FIL_T / H_TACO
Q_C_U = NU_III * F_CAL / (2 * L_BAR)
V_U = NU_III * V_P
PRN_CANTO = PHI_C * FY * T_POST * H_TACO          # J4.4: compresión de elemento de unión, fluencia (L/r ≤ 25)
PRN_ALMA = PHI_C * FY16 * T_PARED * H_TACO
SIG_TACO_U = NU_III * SIG_TACO
# bulón en estado de aplastamiento (J3.9: la unión de deslizamiento crítico también se verifica así): todo F en corte, 4 bulones, 1 plano
AB = math.pi * D_B ** 2 / 4; FU_BU = 1000.0
FNT, FNV, PHI_BU = 0.75 * FU_BU, 0.450 * FU_BU, 0.75   # AISC Tabla J3.2 (partes roscadas, rosca en el plano de corte)
V_BU = NU_III * F / N_BUL; FRV = V_BU / AB
FNT_P = min(1.3 * FNT - FNT / (PHI_BU * FNV) * FRV, FNT)   # J3.7
T_BU = NU_III * dN
# (título, DCR, ν de la demanda, φ, control ISO o None)
CH = [
    ('Deslizamiento sobre el patín (AISC J3.9)', U_CIR_DESL, NU_III, PHI_D, F / sum_ta(K_LO)),
    ('Largo del bulón, tuerca completa', L_BUL_MIN / L_BUL, 1.0, 1.0, None),
    ('Bulón: corte (AISC J3.6)', V_BU / (PHI_BU * FNV * AB), NU_III, PHI_BU, None),
    ('Bulón: tracción con corte (AISC J3.7)', T_BU / (PHI_BU * FNT_P * AB), NU_III, PHI_BU, None),
    ('Barra: flexión por el apriete (AISC F11)', M_BAR_U / PMN_BAR, NU_I, PHI_B, U_BAR_LO),
    ('Barra: corte (AISC J4.2)', V_BAR_U / PVN_BAR, NU_I, PHI_V, U_BAR_V),
    ('Barra: aplastamiento en el agujero (AISC J3.11)', U_APL, NU_III, 0.75, None),
    ('Placa base en la línea de bulones (AISC F11)', SIG_BASE_U / PF_BASE, NU_III, PHI_B, U_BASE),
    ('Placa base en el borde del patín (AISC F11)', SIG_BASE_EU / PF_BASE, NU_III, PHI_B, U_BASE_E),
    ('Poste: flexión (AISC F11)', SIG_P_U / PF_BASE, NU_III, PHI_B, U_POST),
    ('Poste: corte y torsión (AISC J4.2)', TAU_P_U / PV_P, NU_III, PHI_V, U_POST),
    ('Filete poste–base: aporte (AISC J2.4)', U_CIR_W, NU_III, PHI_W, U_W),
    ('Filete poste–base: metal base (AISC J2.4)', q_u / RBM8, NU_III, PHI_W, U_W),
    ('Filete taco–poste (AISC J2.4)', Q_T_U / RW10, NU_III, PHI_W, U_WT),
    ('Canto del poste: compresión (AISC J4.4)', V_U / PRN_CANTO, NU_III, PHI_C, U_CANTO),
    ('Alma de la testera: compresión (AISC J4.4)', V_U / PRN_ALMA, NU_III, PHI_C, U_ALMA),
    ('Taco: flexión (AISC F11)', SIG_TACO_U / PF_BASE, NU_III, PHI_B, U_TACO),
    ('Filete calce–placa base (AISC J2.4)', Q_C_U / RW6, NU_III, PHI_W, U_CAL),
]
GOB = max(range(len(CH)), key=lambda i: max(CH[i][1], CH[i][4] or 0))
assert all(c[1] < 1 and (c[4] or 0) < 1 for c in CH)

# ---------------- memoria (formato C)
def kN(x, d=1): return fm(x / 1e3, d) + r"\,\mathrm{kN}"
def MPa(x, d=1): return fm(x, d) + r"\,\mathrm{MPa}"
LCN = f"combinación {PR['lc']} (caso {PR['caso']}), posición «{PR['pos'].split(' · ')[0].capitalize()}»"
FIG_CORTE = r"""
\begin{figure}[H]\centering
\begin{tikzpicture}[x=0.17mm,y=0.17mm]
\draw[thick] (-210,-38.1) rectangle (210,0); \fill[pattern=north east lines] (-210,-38.1) rectangle (210,0);
\draw[thick] (-100,0) -- (100,0) -- (100,11) -- (45,15.4) -- (22.5,22) -- (22.5,45.5) -- (37.5,50) -- (37.5,85) -- (-37.5,85) -- (-37.5,50) -- (-22.5,45.5) -- (-22.5,22) -- (-45,15.4) -- (-100,11) -- cycle;
\foreach \s in {-1,1}{
  \draw[thick] (\s*132,0) rectangle (\s*150,9.525);
  \draw[thick,rotate around={\s*-2.17:(\s*90,11.8)}] (\s*90,11.8) rectangle (\s*150,49.9);
  \draw[dashdotted] (\s*120,-60) -- (\s*120,90);
  \draw[thick] (\s*154,0) rectangle (\s*186,285);
  \draw (\s*120,-38.1) -- (\s*120,-38.1);
}
\fill (90,11.8) circle (3); \fill (150,9.5) circle (3);
\draw[<->] (-100,-70) -- (100,-70) node[midway,below]{\scriptsize $b_1=200$};
\draw[<->] (120,-100) -- (-120,-100) node[midway,below]{\scriptsize bulones a 240};
\draw[<->] (-210,-130) -- (210,-130) node[midway,below]{\scriptsize placa base 420 × 1½″};
\draw[<->] (90,110) -- (120,110) node[midway,above]{\scriptsize 30}; \draw[<->] (120,110) -- (150,110) node[midway,above]{\scriptsize 30};
\draw[<->] (0,135) -- (90,135) node[midway,above]{\scriptsize 90};
\draw[<->] (154,300) -- (186,300) node[midway,above]{\scriptsize poste 1¼″}; \draw[<->] (0,335) -- (170,335) node[midway,above]{\scriptsize 170};
\draw[<->] (240,0) -- (240,85) node[midway,right]{\scriptsize 85};
\end{tikzpicture}
\caption{Corte transversal por un bulón [mm]. Barra de 60 × 1½″ apoyada en el ala por su arista interior ($z=90$, punto) y en el borde exterior del calce de 18 × ⅜″ ($z=132$ a 150, punto); bulón a 30 de cada borde de la barra. Postes de 1¼″ con eje en $z=170$. Riel según DIN 536-1 (ala de $f_3=11$ a $f_2=15.4$).}
\end{figure}
"""
FIG_LADO = r"""
\begin{figure}[H]\centering
% esq:dcl
\begin{tikzpicture}[x=0.15mm,y=0.15mm]
\fill[pattern=north east lines] (0,-38.1) rectangle (500,0); \draw[thick] (0,-38.1) rectangle (500,0);
\draw[thick] (0,0) -- (500,0) -- (500,285) -- (380,285) -- cycle;
\draw[thick] (500,225) rectangle (576.2,285);
\draw[thick,fill=gray!20] (576.2,105) rectangle (664,400); \node at (620,330) {\scriptsize testera};
\draw[dashdotted] (440,-80) -- (440,60); \draw[dashdotted] (60,-80) -- (60,60);
\draw[->,very thick] (570,255) -- (536,255) node[above right]{\scriptsize $F$};
\draw[->,thick] (440,-95) -- (440,-60) node[pos=0,below]{\scriptsize $\Delta N_x$};
\draw[<->] (60,-130) -- (440,-130) node[midway,below]{\scriptsize $b=380$};
\draw[<->] (0,-160) -- (500,-160) node[midway,below]{\scriptsize placa base y barra 500};
\draw[<->] (-30,0) -- (-30,255) node[midway,left]{\scriptsize $y_C=255$};
\draw[<->] (0,-100) -- (60,-100) node[midway,below]{\scriptsize 60};
\draw[dashed] (-10,255) -- (531,255); \draw[<->] (480,0) -- (480,285) node[midway,left]{\scriptsize 285}; \draw[<->] (380,305) -- (500,305) node[midway,above]{\scriptsize 120}; \node[right] at (622,255) {\scriptsize taco 225--285}; \draw[->,thick] (20,40) -- (20,5) node[pos=0,above]{\scriptsize $D$};
\end{tikzpicture}
\caption{Vista lateral y cuerpo libre [mm]. La testera empuja el taco con $F$ a 255 sobre la cara superior de la placa base (140 a 200 sobre el hongo del riel). El vuelco $M=F\,y_C$ tracciona el bulón del frente ($\Delta N_x=M/b$) y comprime el patín atrás; $D$ es la resultante de la mitad comprimida del pie del poste, que hace palanca sobre la placa base (criterio C-8). La placa base va desde la cara del taco hacia el extremo del riel.}
\end{figure}
"""
FIG_PLANTA = r"""
\begin{figure}[H]\centering
\begin{tikzpicture}[x=0.15mm,y=0.15mm]
\fill[gray!25] (-150,-100) rectangle (560,100);
\draw[thick] (0,-210) rectangle (500,210); \draw (-150,-100) -- (660,-100); \draw (-150,100) -- (660,100);
\draw[thick] (0,-37.5) -- (660,-37.5); \draw[thick] (0,37.5) -- (660,37.5);
\foreach \s in {-1,1}{ \draw[thick] (0,\s*90) rectangle (500,\s*150); \draw[thick] (0,\s*154) rectangle (500,\s*186); \draw[thick] (500,\s*110) rectangle (576.2,\s*210);
  \foreach \x in {60,440}{ \draw (\x,\s*120) circle (11); } }
\draw[<->] (0,-250) -- (60,-250) node[midway,below]{\scriptsize 60}; \draw[<->] (60,-250) -- (440,-250) node[midway,below]{\scriptsize 380}; \draw[<->] (440,-250) -- (500,-250) node[midway,below]{\scriptsize 60};
\draw[<->] (-40,-120) -- (-40,120); \node[fill=white,inner sep=1pt] at (-75,160) {\scriptsize 240}; \draw[dashed] (0,181) -- (700,181); \draw[dashed] (0,-131) -- (700,-131);
\node at (-100,0) {\scriptsize \rotatebox{90}{extremo del riel}}; \node at (520,0) {\scriptsize \rotatebox{90}{hacia el puente}};
\end{tikzpicture}
\caption{Planta [mm]. Placa base 500 × 420, barras 500 × 60 sobre el patín (gris), postes de 500 en $z=\pm170$ y tacos de 100 contra las almas de la testera ($z=131$ y 181, Supuesto S-053). La cara del taco va a $\ge""" + fm(X_MIN_EXTREMO + T_TACO, 0) + r"""$ del extremo del riel; la placa ocupa de """ + fm(X_MIN_EXTREMO, 0) + r""" a """ + fm(X_MIN_EXTREMO - L_BASE, 0) + r"""\,mm del extremo.}
\end{figure}
"""
tx = []
tx.append(r"""\section{Objeto, alcance y revisiones}
Se verifica el tope de fin de vía del puente: detiene la testera si el puente llega al extremo del riel A75 con los motores andando. Va abulonado a fricción sobre el patín del riel, sin agujerearlo (concepto A, decisión interna D-TR13). Hay uno por riel, en cada extremo de la vía.

Cada tope tiene una placa base de 1½″ bajo el patín, dos barras de 60 × 1½″ sobre el patín (una a cada lado del hongo), cuatro bulones M20 10.9 pretensados que aprietan barras y placa contra el patín, dos postes de 1¼″ soldados a la placa base y un taco de 3″ en cada poste, contra las almas de la testera.
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 22 dic 2026 & Emisión\\
1 & 28 dic 2026 & Emisión con cargas del modelo anterior\\ 2 & 30 dic 2026 & Cargas RISA V28 y esquemas por verificación\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Cargas (§3.3.4 bloqueo de la traslación, caso III, $\nu=1.2$, §5.3). Control: bulones pretensados (§6.3, tablas 12 a 16) y resistencias (§6.1).\\
AISC 360-22 & Resistencias LRFD de placas, barras y soldaduras: F11, J2.4, J3.6, J3.7, J3.11, J4.2, J4.4 (decisión interna D-98); deslizamiento por J3.9 y J3.10. Rige.\\
IRAM-IAS U 500-503:2012 & F-24, tabla 1: $F_y=""" + fm(FY16, 0) + r"""$\,MPa ($e\le16$), $""" + fm(FY, 0) + r"""$\,MPa ($16<e\le40$); $F_u\ge""" + fm(FU, 0) + r"""$\,MPa.\\
DIN 536-1 & Geometría del riel A75 (tabla 1).\\
Kulak (2.ª ed.) & Control del palanqueo de la placa base (§17.5, ec. 17.5).\\\bottomrule
\end{tabularx}\end{center}
\textbf{Criterios de cálculo} (decisiones internas D-TR13, D-TR14, D-TR33):
\begin{itemize}\small
\item \textbf{C-1}: la llegada al tope con los motores andando es el bloqueo de la traslación de ISO §3.3.4 (caso III): la fuerza es $\mu P$ con $\mu=0.25$. No hay efecto paragolpes (§3.3.7): la velocidad es menor que 0.5\,m/s (""" + fm(V_50HZ / 60, 2) + r"""\,m/s a 50\,Hz; el variador se limita a 60\,Hz, 0.49\,m/s, decisión interna D-TR33).
\item \textbf{C-2}: el tope recibe las 2 ruedas de un riel; una testera sola contra el tope no se considera.
\item \textbf{C-3}: las cargas de rueda son las de RISA divididas por $\nu$; se toma la mayor suma de las 2 ruedas de un riel en todos los casos (I, II, III y servicio).
\item \textbf{C-4}: $\mu=0.30$ de la tabla 12 (superficies simplemente preparadas), con las caras cepilladas y desengrasadas en cada mudanza, extendido al acero del riel A75; en la cara superior, sobre el ala inclinada del riel, se usa la parte útil en la dirección del riel.
\item \textbf{C-5}: el F-24 lleva los valores de la IRAM-IAS U 500-503 para su espesor.
\item \textbf{C-6}: el barrido de la rosca no se calcula: lo cubre la tuerca de norma de producto, compatible con el bulón 10.9 y con certificado del fabricante (Decisión interna D-TR50, por analogía con AISC 360-22 A3.3, que lista tuercas ASTM). Se verifica que la tuerca quede entera sobre la rosca con 2 hilos fuera (Decisión interna D-TR59); no se suman las tolerancias del patín.
\item \textbf{C-7}: barra rígida apoyada en la arista interior sobre el ala y en el borde exterior del calce; la fracción $k$ del apriete que llega al patín sale de esa palanca.
\item \textbf{C-8}: palanqueo de la placa base: placa rígida que gira contra el borde opuesto del patín; control con Kulak.
\item \textbf{C-9}: en el control ISO, $N_a$ de la tabla 16 (chapas macizas) se aplica al paquete con el hueco bajo la barra (""" + fm(H_AIRE, 1) + r"""\,mm).
\item \textbf{C-10}: el apriete de los bulones es una acción permanente: en AISC se mayora con $\nu=1.5$ (caso I); lo que viene de la fuerza del tope, con $\nu=1.2$ (caso III).
\end{itemize}

\section{Datos de entrada}
""" + FIG_CORTE + FIG_LADO + FIG_PLANTA + r"""
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule Dato & Valor & Origen\\\midrule
Riel A75 & $h_1=85$, $b_1=200$, $b_2=90$, $f_2=15.4$, $f_3=11$\,mm; pendiente del ala """ + fm(TAN_ALA, 3) + r""" & DIN 536-1 tabla 1\\
Testera & almas de 15.875\,mm con su cara exterior a 131 y 181\,mm del eje del riel; cara frontal a 219\,mm del eje de la rueda & Supuesto S-053; CAD (STEP 10.03, medido)\\
Placa base, barras & 1½″ (38.1\,mm); placa 500 × 420, barras 500 × 60 & Decisión interna D-TR13\\
Postes, tacos, calce & 1¼″ × 500 × 285; tacos 3″ × 100 × 60; calce ⅜″ × 18 × 500 & Decisión interna D-TR13\\
Bulones & 4 × M20 10.9, $F_p=155$\,kN, $M_a=610$\,N\,m, $A_s=245\,\mathrm{mm^2}$, $R_m\ge1000$\,MPa & ISO tabla 14 y §6.3.1.3; Decisión interna D-TR50\\
Rozamiento & $\mu=0.30$; cara superior $\mu'=""" + fm(MU_SUP, 3) + r"""$ & ISO tabla 12; criterio C-4\\
Filetes & poste--base 8, taco--poste 14, calce 6\,mm; E70 ($F_{EXX}=480$\,MPa) & Decisión interna D-TR13 (catetos); D-94 (electrodo)\\\bottomrule
\end{tabularx}\end{center}

\subsection{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule Símbolo & Significado & Origen\\\midrule
$P$ & Carga vertical de las 2 ruedas de un riel, sin $\nu$ & Modelo estructural\\
$F$ & Fuerza del tope ($\mu P$, $\mu=0.25$) & ISO §3.3.4\\
$\nu$, $\nu_t$ & Factor de amplificación de cargas (caso I 1.5; III 1.2) y de deslizamiento (caso III 1.1) & ISO §5.3, tabla 13\\
$\phi$ & Factor de resistencia & AISC 360-22\\
$F_p$, $A_s$, $R_m$ & Apriete, sección resistente y resistencia del bulón M20 10.9 & ISO tabla 14, §6.3.1.3\\
$N_a$, $\Delta N$ & Tracción adicional admisible y la que agrega el tope a un bulón & ISO tabla 16 (control ISO); cálculo\\
$k$ & Fracción del apriete que comprime el patín & Criterio C-7\\
$\mu$, $\mu'$ & Rozamiento en la cara inferior y útil en la cara superior (ala inclinada) & ISO tabla 12; criterio C-4\\
$y_C$, $b$ & Altura del contacto del taco y distancia entre bulones a lo largo del riel & CAD; Decisión interna D-TR13\\
$D$ & Resultante de la mitad comprimida del pie del poste & Cálculo (criterio C-8)\\
$z_a$, $z_b$, $z_e$, $z_p$ & Arista de la barra, bulón, borde exterior del calce y eje del poste, desde el eje del riel & Decisión interna D-TR13\\
$b_n$, $t$ & Ancho neto colaborante y espesor de la barra o placa & Cálculo; Decisión interna D-TR13\\
$F_y$, $F_u$ & Fluencia y resistencia del F-24 para el espesor & IRAM-IAS U 500-503 t.1\\
$q_u$ & Fuerza por unidad de largo del filete, con $\nu$ & Cálculo\\
$l_{min}$, $l$, $m$, $p$ & Largo mínimo y largo del bulón; alto de la tuerca; paso de la rosca (2.5\,mm) & Cálculo; ISO 4775 (Decisión interna D-TR50)\\
$l_g$ & Largo apretado: barra, hueco, placa base y 2 arandelas & CAD; Decisión interna D-TR13\\
$R_u$ & Fuerza del tope con $\nu$ ($1.2F$) & Cálculo\\
$D_u$, $T_b$, $h_f$, $n_s$ & Multiplicador de pretensión, pretensión, factor de rellenos y planos de deslizamiento & AISC J3.9; Decisión interna D-TR50\\
$k_{sc}$, $T_u$, $n_b$ & Reducción por tracción, tracción con $\nu$ en el bulón y bulones que la llevan & AISC J3.10\\
$\Delta N$ & Tracción que el tope agrega al bulón más cargado & Cálculo\\
$\sum T_a$ & Fuerza transmisible por rozamiento (control ISO) & ISO §6.3.2\\
$k$, $s$ & Fracción del apriete que llega al patín; tolerancia de posición de la barra ($\pm2$\,mm) & Criterio C-7; Decisión interna D-TR50\\
$n$ & Cantidad de bulones (4) & CAD\\
$F_{nt}$, $F_{nv}$, $f_{rv}$, $F_{ub}$, $A_b$ & Tensiones nominales de tracción y corte, corte actuante, resistencia y área nominal del bulón & AISC J3.6, J3.7, tabla J3.2\\
$a$, $c$, $L_p$, $d_h$ & Garganta del filete, brazo, largo del poste y diámetro del agujero & CAD; Decisión interna D-TR13\\\bottomrule
\end{tabularx}\end{center}

\section{Resumen}
\begin{center}\small\begin{tabular}{@{}lrrrr@{}}\toprule Verificación & DCR & Sin $\phi$ & FS limpio & ISO (control)\\\midrule
""" + "".join((r"\textbf{" + c[0] + "}" if i == GOB else c[0]) + " & " + fm(c[1], 2) + " & " + fm(c[1] * c[3], 2) + " & " + (fm(c[2] / (c[1] * c[3]), 1) if 'rosca' not in c[0] else '---') + " & " + (fm(c[4], 2) if c[4] is not None else "---") + r"\\" + "\n" for i, c in enumerate(CH)) + r"""\bottomrule\end{tabular}\end{center}
DCR: demanda con $\nu$ de la ISO sobre la capacidad de la norma que rige (con $\phi$ en AISC). Sin $\phi$: DCR por $\phi$. FS limpio: resistencia nominal sobre la demanda sin $\nu$ ($\nu/(\phi\,\mathrm{DCR})$). ISO (control): la misma pieza por ISO 5049-1 §5.3 y §6.1 ($\sigma_a=R_p/\nu$; filetes con tabla 10 escalada, decisiones internas D-TR13 y D-TR14), lado a lado.

Verifica: la mayor relación es """ + fm(max(CH[GOB][1], CH[GOB][4] or 0), 2) + r""" (""" + CH[GOB][0] + r"""). Fuera de la tabla, la tracción total del bulón con el apriete: $(F_p+\Delta N)/(A_s R_m)=""" + fm(U_ROT, 2) + r"""$ (control físico, sin cláusula).

\section{Demanda}
""")
tx.append(paso('Carga de las 2 ruedas de un riel', al(r"P=\frac{R_{Y,1}+R_{Y,2}}{\nu}", r"P=\boxed{" + kN(PR['P'] * 1e3) + "}"),
               'Modelo estructural RISA V28 Pistón; ' + LCN + '; criterio C-3', 'La mayor suma de un riel en todos los casos, sin $\\nu$.'))
tx.append(paso('Fuerza del tope', al(r"F=\mu\,P", r"F=0.25\cdot" + kN(PR['P'] * 1e3), r"F=\boxed{" + kN(F) + "}"),
               'ISO 5049-1 §3.3.4; criterios C-1 y C-2', 'Las 2 ruedas del riel patinan contra el tope.'))
tx.append(paso('Vuelco del tope', al(r"M=F\,y_C", r"M=" + kN(F) + r"\cdot" + fm(Y_C, 0) + r"\,\mathrm{mm}", r"M=\boxed{" + fm(M_T / 1e6, 2) + r"\,\mathrm{kN\,m}}"),
               'CAD (altura del taco)', '$y_C$: centro del taco sobre la cara superior de la placa base.'))
tx.append(paso('Tracción del bulón del frente por el vuelco', al(r"\Delta N_x=\frac{M}{b}", r"\Delta N_x=\frac{" + fm(M_T / 1e6, 2) + r"\,\mathrm{kN\,m}}{" + fm(BRAZO, 0) + r"\,\mathrm{mm}}", r"\Delta N_x=\boxed{" + kN(dN_X) + "}"),
               'Equilibrio; un solo bulón (lado seguro)', '$b$: distancia entre bulones en la dirección del riel.'))
tx.append(paso('Palanqueo del poste sobre la placa base', al(r"D=\frac{M}{2L_p/3}", r"\Delta N_p=D\,\frac{z_p+b_1/2}{z_b+b_1/2}", r"D=\frac{" + fm(M_T / 1e6, 2) + r"\,\mathrm{kN\,m}}{2\cdot" + fm(L_POST, 0) + r"/3}=" + kN(D_P) + r",\quad \Delta N_p=" + kN(D_P) + r"\cdot\frac{" + fm(Z_POST, 0) + "+100}{" + fm(Z_BUL, 0) + r"+100}=\boxed{" + kN(dN_P) + "}"),
               'Criterio C-8; control Kulak §17.5: $q/T=' + fm(Q_T_K, 3) + '$', '$D$: resultante de la mitad comprimida del pie del poste (distribución triangular).'))
tx.append(paso('Tracción adicional del bulón', al(r"\Delta N=\Delta N_x+\Delta N_p", r"\Delta N=\boxed{" + kN(dN) + "}"), 'Los dos efectos en el mismo bulón (lado seguro)', 'Lo que el tope agrega a la tracción del bulón más cargado.'))
tx.append(r"\section{Verificaciones}" + "\n")
def H(i, comb, dem, cap): return chequeo(CH[i][0], comb, dem, cap, CH[i][1])
tx.append(H(0, 'caso III', r"$R_u=" + kN(FU_D) + "$", r"$\phi R_n=" + kN(RSTR * K_LO / K) + "$"))
tx.append(paso('Reducción por tracción', al(r"k_{sc}=1-\frac{T_u}{D_u T_b n_b}", r"k_{sc}=1-\frac{1.2\cdot" + fm(dN / 1e3, 2) + r"}{1.0\cdot155\cdot1}=\boxed{" + fm(KSC, 3) + "}"), 'AISC J3.10 (ec. J3-5a)', 'Solo el bulón más cargado recibe la tracción del tope; los otros tres, $k_{sc}=1$.'))
tx.append(paso('Resistencia por bulón y plano', al(r"R_n=\mu\,D_u\,h_f\,T_b\,n_s"), 'AISC J3.9 (ec. J3-4)', 'Fórmula de la norma: un coeficiente $\\mu$ por plano de rozamiento.'))
tx.append(paso('Resistencia al deslizamiento', al(r"\phi R_n=\phi\,D_u\,h_f\,T_b\,k\,(\mu+\mu')\sum k_{sc}", r"\phi R_n=1.0\cdot1.0\cdot1\cdot155\cdot" + fm(K_LO, 3) + r"\,(0.30+" + fm(MU_SUP, 3) + r")\,(3+" + fm(KSC, 3) + r")=\boxed{" + kN(RSTR * K_LO / K) + "}"), 'AISC J3.9 (ec. J3-4), agujero estándar; Decisión interna D-TR50', 'Dos planos con su propio $\\mu$; $T_b$ = apriete instalado de 155\\,kN con $D_u=1.0$; fracción $k$ del apriete que llega al patín.'))
tx.append(r"\noindent\textbf{Control ISO 5049-1 §6.3.2}\par" + "\n")
tx.append(paso('Fracción del apriete sobre el patín', al(r"k=\frac{z_e-z_b}{z_e-z_a}", r"k=" + fm(K, 3) + r";\ \text{con } s=\pm2\,\mathrm{mm}:\ k_{min}=\boxed{" + fm(K_LO, 3) + "}"), 'Criterio C-7; Decisión interna D-TR50', 'Parte del apriete que comprime el patín; el resto se apoya en el calce.'))
tx.append(paso('Fuerza transmisible', al(r"\sum T_a=\frac{k\,n\,(F_p-N_a)\,(\mu+\mu')}{\nu_t}", r"\sum T_a=\frac{" + fm(K_LO, 3) + r"\cdot4\,(155-" + fm(NA / 1e3, 1) + r")\,(0.30+" + fm(MU_SUP, 3) + r")}{" + fm(NUT_III, 1) + "}", r"\sum T_a=\boxed{" + kN(sum_ta(K_LO)) + "}"),
               'ISO §6.3.2 (se resta $N_a$ de cada bulón), tablas 12 a 16', 'Dos caras de rozamiento: placa base bajo el patín y barras sobre el ala.'))
tx.append(r"\noindent\small Control ISO: DCR " + fm(F / sum_ta(K_LO), 2) + r".\normalsize" + "\n")
tx.append(H(1, 'geometría', r"$l_{min}=" + fm(L_BUL_MIN, 1) + r"\,\mathrm{mm}$", r"$l=" + fm(L_BUL, 0) + r"\,\mathrm{mm}$"))
tx.append(paso('Largo mínimo del bulón', al(r"l_{min}=l_g+m+2p", r"l_{min}=" + fm(LG, 1) + r"+18+2\cdot2.5=\boxed{" + fm(L_BUL_MIN, 1) + r"\,\mathrm{mm}}"), 'Decisión interna D-TR59; criterio C-6', 'La punta del bulón pasa la cara de la tuerca, con dos hilos de margen: el bulón desarrolla su resistencia.'))
tx.append(H(2, 'caso III, estado de aplastamiento', r"$V_u=" + kN(V_BU) + "$", r"$\phi R_n=" + kN(PHI_BU * FNV * AB) + "$"))
tx.append(paso('Corte de un bulón', al(r"V_u=\frac{1.2\,F}{n}", r"\phi R_n=0.75\cdot0.450\,F_{ub}\,A_b", r"V_u=\boxed{" + kN(V_BU) + "}"), 'AISC J3.6, Tabla J3.2; J3.9', 'Toda la fuerza del tope en corte, como si deslizara: estado de aplastamiento de la unión de deslizamiento crítico.'))
tx.append(H(3, 'caso III', r"$T_u=" + kN(T_BU) + "$", r"$\phi R_n=" + kN(PHI_BU * FNT_P * AB) + "$"))
tx.append(paso('Tracción con corte', al(r"F'_{nt}=1.3F_{nt}-\frac{F_{nt}}{\phi F_{nv}}f_{rv}\le F_{nt}", r"F'_{nt}=\boxed{" + MPa(FNT_P, 0) + "}"), 'AISC J3.7 (ec. J3-3a)', 'La tracción del bulón es la adicional del tope, $1.2\\,\\Delta N$.'))
tx.append(H(4, 'apriete ×1.5', r"$M_u=" + fm(M_BAR_U / 1e6, 2) + r"\,\mathrm{kN\,m}$", r"$\phi M_n=" + fm(PMN_BAR / 1e6, 2) + r"\,\mathrm{kN\,m}$"))
tx.append(paso('Momento en la barra', al(r"M_u=\nu\,F_p\,\frac{a\,c}{a+c}", r"\phi M_n=0.9\,F_y\,\frac{b_n t^2}{4}", r"b_n=" + fm(B_NET, 1) + r"\,\mathrm{mm}"),
               'AISC F11; criterio C-10', 'Ancho colaborante: 37 + 2t, menos el agujero de 22.'))
bx = lambda x: r"\boxed{" + x + "}"
Nmm = lambda x: fm(x, 0) + r"\,\mathrm{N/mm}"
tx.append(H(5, 'apriete ×1.5', r"$V_u=" + kN(V_BAR_U) + "$", r"$\phi V_n=" + kN(PVN_BAR) + "$"))
tx.append(paso('Corte en la barra', al(r"V_u=\nu\,\max(k,\,1-k)\,F_p=1.5\cdot" + fm(max(K, 1 - K), 2) + r"\cdot155=" + bx(kN(V_BAR_U))), 'Estática; criterio C-10', 'La barra es una viga corta apoyada en la arista del ala y en el calce; el bulón la carga en el medio. El corte es la mayor de las dos reacciones.'))
tx.append(paso('Resistencia al corte', al(r"\phi V_n=\phi\,0.6\,F_y\,b_n\,t=1.0\cdot0.6\cdot" + fm(FY, 0) + r"\cdot" + fm(B_NET, 1) + r"\cdot" + fm(T_BAR, 1) + "=" + bx(kN(PVN_BAR))), 'AISC J4.2 (ec. J4-3)', 'Fluencia por corte de la sección neta de la barra, con el mismo ancho colaborante $b_n$ de la flexión.'))
tx.append(H(6, 'caso III', r"$R_u=" + kN(F * NU_III) + "$", r"$\phi R_n=" + kN(0.75 * RN_APL) + "$"))
tx.append(paso('Fuerza sobre un agujero', al(r"R_u=\nu\,F=1.2\cdot" + fm(F / 1e3, 1) + "=" + bx(kN(F * NU_III))), 'Criterio C-3', 'Si la unión llegara a deslizar, se supone que un solo bulón toma toda la fuerza del tope (lado seguro).'))
tx.append(paso('Resistencia al aplastamiento y al desgarro', al(r"l_c=\frac{b_{ef}}{2}-\frac{d_h}{2}=" + fm(B_EF / 2 - D_AG / 2, 1) + r"\,\mathrm{mm}", r"\phi R_n=\phi\,\min(1.2\,l_c,\ 2.4\,d)\,t\,F_u=0.75\cdot" + fm(min(1.2 * (B_EF / 2 - D_AG / 2), 2.4 * D_B), 1) + r"\cdot" + fm(T_BAR, 1) + r"\cdot" + fm(RA_MIN, 0) + "=" + bx(kN(0.75 * RN_APL))), 'AISC J3.11 (ec. J3-6a y J3-6c)', 'Manda el menor entre aplastar el borde del agujero y desgarrar el material hasta el borde de la barra.'))
tx.append(H(7, 'apriete y caso III', r"$\sigma_u=" + MPa(SIG_BASE_U) + "$", r"$\phi F_y Z/S=" + MPa(PF_BASE) + "$"))
tx.append(paso('Tensión en la línea de bulones', al(r"\sigma_u=1.5\,\frac{(1-k)F_p\,c}{b_n t^2/6}+1.2\,\frac{D\,(z_p-z_b)}{(L_p/2-d_h)\,t^2/6}", r"\sigma_u=1.5\cdot" + fm(SIG_LOC, 1) + r"+1.2\cdot" + fm(SIG_VOL_B, 1) + r"=\boxed{" + MPa(SIG_BASE_U) + "}"),
               'AISC F11 ($M_n=F_yZ$, $Z/S=1.5$); criterio C-10', 'Flexión local del bulón más el voladizo del poste, sumadas (lado seguro).'))
tx.append(H(8, 'caso III', r"$\sigma_u=" + MPa(SIG_BASE_EU) + "$", r"$\phi F_y Z/S=" + MPa(PF_BASE) + "$"))
tx.append(paso('Fuerza del pie del poste', al(r"D=\frac{F\,y_C}{2L_p/3}=\frac{" + fm(F / 1e3, 1) + r"\cdot" + fm(Y_C, 0) + r"}{2\cdot" + fm(L_POST, 0) + "/3}=" + bx(kN(D_P))), 'Estática', 'El vuelco del poste se reparte en su pie como un triángulo: una mitad aprieta la placa base y la otra la levanta. $D$ es la resultante de cada mitad.'))
tx.append(paso('Tensión en el borde del patín', al(r"\sigma_u=\nu\,\frac{D\,(z_p-b_1/2)}{(L_p/2)\,t^2/6}=1.2\cdot\frac{" + fm(D_P, 0) + r"\cdot" + fm(Z_POST - B_PATIN / 2, 0) + "}{" + fm(L_POST / 2, 0) + r"\cdot" + fm(T_BASE, 1) + "^2/6}=" + bx(MPa(SIG_BASE_EU)), r"\phi F_y\,Z/S=0.9\cdot" + fm(FY, 0) + r"\cdot1.5=" + bx(MPa(PF_BASE))), 'AISC F11 ($M_n=F_yZ$, $Z/S=1.5$)', 'La placa base vuela desde el borde del patín hasta el poste, con $D$ en la punta.'))
tx.append(H(9, 'caso III', r"$\sigma_u=" + MPa(SIG_P_U) + "$", r"$\phi F_y Z/S=" + MPa(PF_BASE) + "$"))
tx.append(paso('Flexión del poste en su pie', al(r"\sigma_u=\nu\,\frac{F\,y_C}{t_p\,L_p^2/6}=1.2\cdot\frac{" + fm(F, 0) + r"\cdot" + fm(Y_C, 0) + "}{" + fm(T_POST, 2) + r"\cdot" + fm(L_POST, 0) + "^2/6}=" + bx(MPa(SIG_P_U))), 'AISC F11', 'El poste es una chapa de canto, empotrada en la placa base, con la fuerza del taco a la altura $y_C$.'))
tx.append(H(10, 'caso III', r"$\tau_u=" + MPa(TAU_P_U) + "$", r"$\phi\,0.6F_y=" + MPa(PV_P) + "$"))
tx.append(paso('Corte directo', al(r"\tau_V=1.5\,\frac{F}{t_p\,L_p}=1.5\cdot\frac{" + fm(F, 0) + "}{" + fm(T_POST, 2) + r"\cdot" + fm(L_POST, 0) + "}=" + bx(MPa(TAU_P, 2))), 'Shigley, tabla 3-2 (sección rectangular)', 'Máximo del corte en una sección rectangular.'))
tx.append(paso('Corte por torsión', al(r"\tau_T=\frac{F\,e_t}{L_p\,t_p^2}\left(3+\frac{1.8}{L_p/t_p}\right)=\frac{" + fm(F, 0) + r"\cdot" + fm(E_T, 1) + "}{" + fm(L_POST, 0) + r"\cdot" + fm(T_POST, 2) + r"^2}\left(3+\frac{1.8}{" + fm(L_POST / T_POST, 1) + r"}\right)=" + bx(MPa(TAU_T, 2))), 'Shigley, ec. (3-40)', 'El taco toca el alma de la testera a $e_t$ del plano del poste: esa excentricidad lo tuerce.'))
tx.append(paso('Suma mayorada y resistencia', al(r"\tau_u=\nu\,(\tau_V+\tau_T)=1.2\cdot(" + fm(TAU_P, 2) + "+" + fm(TAU_T, 2) + ")=" + bx(MPa(TAU_P_U)), r"\phi\,0.6\,F_y=1.0\cdot0.6\cdot" + fm(FY, 0) + "=" + bx(MPa(PV_P))), 'AISC J4.2 (ec. J4-3)', 'Los dos cortes se suman en el mismo punto (lado seguro).'))
tx.append(H(11, 'caso III', r"$q_u=" + Nmm(q_u) + "$", r"$\phi r_n=" + Nmm(PHI_W * 0.6 * FEXX * a_g) + "$"))
tx.append(paso('Fuerza por mm de filete', al(r"q_V=\frac{F}{2L_p}+\tau_{wT}\,a_g=" + fm(V_P / (2 * L_POST) + TAU_WT * a_g, 0) + r"\,\mathrm{N/mm}", r"q_M=\frac{F\,y_C}{2\,L_p^2/6}=" + fm(M_P / (2 * L_POST ** 2 / 6), 0) + r"\,\mathrm{N/mm}", r"q_u=\nu\sqrt{q_V^2+q_M^2}=" + bx(Nmm(q_u))), 'Método elástico de líneas', 'Dos filetes de 500, uno a cada lado del poste. $q_V$: corte y torsión. $q_M$: vuelco, máximo en el extremo. $a_g$: garganta.'))
tx.append(paso('Resistencia del aporte', al(r"\phi r_n=\phi\,0.6\,F_{EXX}\,a_g=0.75\cdot0.6\cdot" + fm(FEXX, 0) + r"\cdot" + fm(a_g, 2) + "=" + bx(Nmm(PHI_W * 0.6 * FEXX * a_g))), 'AISC J2.4 (ec. J2-4), tabla J2.5', 'Filete de cateto ' + fm(A_FIL, 0) + ' con alambre de 480\\,MPa, sin el aumento por dirección.'))
tx.append(H(12, 'caso III', r"$q_u=" + Nmm(q_u) + "$", r"$\phi r_n=" + Nmm(RBM8) + "$"))
tx.append(paso('Resistencia del metal base', al(r"\phi r_n=\phi\,0.6\,F_u\,w=0.75\cdot0.6\cdot" + fm(FU, 0) + r"\cdot" + fm(A_FIL, 0) + "=" + bx(Nmm(RBM8))), 'AISC J4.2 (ec. J4-4)', 'Rotura por corte de la chapa en la cara del cateto $w$, con la misma fuerza por mm.'))
tx.append(H(13, 'caso III', r"$q_u=" + Nmm(Q_T_U) + "$", r"$\phi r_n=" + Nmm(RW10) + "$"))
tx.append(paso('Fuerza por mm de filete', al(r"q_u=\nu\,\frac{F\,e_t}{t_p\,h_t}=1.2\cdot\frac{" + fm(F, 0) + r"\cdot" + fm(E_T, 1) + "}{" + fm(T_POST, 2) + r"\cdot" + fm(H_TACO, 0) + "}=" + bx(Nmm(Q_T_U))), 'Estática; criterio C-3', 'La fuerza pasa del taco al poste por contacto. Los 2 filetes verticales, separados el espesor del poste, toman como par la excentricidad $e_t$.'))
tx.append(paso('Resistencia del filete', al(r"\phi r_n=0.75\cdot0.6\cdot" + fm(FEXX, 0) + r"\cdot0.707\cdot" + fm(A_FIL_T, 0) + "=" + bx(Nmm(RW10))), 'AISC J2.4 (ec. J2-4)', 'Filete de cateto ' + fm(A_FIL_T, 0) + '.'))
tx.append(H(14, 'caso III', r"$V_u=" + kN(V_U) + "$", r"$\phi P_n=" + kN(PRN_CANTO) + "$"))
tx.append(paso('Compresión del canto del poste', al(r"V_u=\nu\,F=" + bx(kN(V_U)), r"\phi P_n=\phi\,F_y\,t_p\,h_t=0.9\cdot" + fm(FY, 0) + r"\cdot" + fm(T_POST, 2) + r"\cdot" + fm(H_TACO, 0) + "=" + bx(kN(PRN_CANTO))), 'AISC J4.4 (ec. J4-6)', 'El taco apoya contra el canto del poste en la altura $h_t$ del taco.'))
tx.append(H(15, 'caso III', r"$V_u=" + kN(V_U) + "$", r"$\phi P_n=" + kN(PRN_ALMA) + "$"))
tx.append(paso('Compresión del alma de la testera', al(r"\phi P_n=\phi\,F_y\,t_w\,h_t=0.9\cdot" + fm(FY16, 0) + r"\cdot" + fm(T_PARED, 3) + r"\cdot" + fm(H_TACO, 0) + "=" + bx(kN(PRN_ALMA))), 'AISC J4.4 (ec. J4-6); decisión interna D-TR50', 'Toda la fuerza entra por el canto de un alma de la testera, de espesor $t_w$ (lado seguro).'))
tx.append(H(16, 'caso III', r"$\sigma_u=" + MPa(SIG_TACO_U) + "$", r"$\phi F_y Z/S=" + MPa(PF_BASE) + "$"))
tx.append(paso('Flexión del taco', al(r"\sigma_u=\nu\,\frac{F\,l_t}{h_t\,t_t^2/6}=1.2\cdot\frac{" + fm(F, 0) + r"\cdot" + fm(Z_POST - T_POST / 2 - Z_CONT, 1) + "}{" + fm(H_TACO, 0) + r"\cdot" + fm(T_TACO, 1) + "^2/6}=" + bx(MPa(SIG_TACO_U))), 'AISC F11', 'El taco vuela desde la cara del poste hasta el centro del contacto con el alma: $l_t$.'))
tx.append(H(17, 'caso III', r"$q_u=" + Nmm(Q_C_U) + "$", r"$\phi r_n=" + Nmm(RW6) + "$"))
tx.append(paso('Fuerza por mm de filete', al(r"q_u=\nu\,\frac{F\,\mu'}{\mu+\mu'}\cdot\frac{1}{2L_b}=1.2\cdot\frac{" + fm(F, 0) + r"\cdot" + fm(MU_SUP, 3) + "}{" + fm(MU + MU_SUP, 3) + r"}\cdot\frac{1}{2\cdot" + fm(L_BAR, 0) + "}=" + bx(Nmm(Q_C_U))), 'Estática', 'La parte del rozamiento que actúa en la cara de arriba del patín llega a la placa base por la barra y el calce.'))
tx.append(paso('Resistencia del filete', al(r"\phi r_n=0.75\cdot0.6\cdot" + fm(FEXX, 0) + r"\cdot0.707\cdot" + fm(A_FIL_C, 0) + "=" + bx(Nmm(RW6))), 'AISC J2.4 (ec. J2-4)', 'Filete de cateto ' + fm(A_FIL_C, 0) + ' a cada lado del calce.'))
tx.append(r"""\noindent\small Poste: torsión por la excentricidad del contacto (""" + fm(E_T, 1) + r"""\,mm) con Shigley ec.~(3-40). Alma de la testera con $F_y=""" + fm(FY16, 0) + r"""$\,MPa (Decisión interna D-TR50). Taco en voladizo desde la cara del poste. Contacto taco--testera por fluencia a compresión (cantos cortados, sin mecanizar). La capacidad local de la testera más allá del alma la confirma el Proveedor (Decisión interna D-TR50).\normalsize

\section{Supuestos y pendientes}\label{sec:sup}
\begin{itemize}\small
\item S-V02 (pendiente): fijación W14 del riel a los durmientes. Con las ruedas patinando contra el tope, su rozamiento empuja el riel hacia el puente con la misma fuerza con que el tope lo empuja hacia la punta (criterio C-1): el riel queda en equilibrio. Falta la ficha del Proveedor, con la resistencia longitudinal por durmiente y la versión para el patín del A75. La ficha de un Fabricante de W14 (voestalpine, 2023) da 9\,kN como mínimo, sin aclarar por qué unidad; si fuera por durmiente, 6 durmientes sostendrían los 46.9\,kN sin contar ese equilibrio.
\item S-053 (Supuesto): las almas de la testera tienen su cara exterior a 131 y 181\,mm del eje del riel (CAD). El taco cubre el alma entera de los dos lados; se verifica el lado de 131, el más lejano al poste.
\end{itemize}
\section{Detalle constructivo y lista de piezas}
\begin{center}\small\begin{tabular}{@{}llr@{}}\toprule Pieza & Medidas [mm] & Por tope\\\midrule
Placa base F-24 & 1½″ × 500 × 420 & 1\\
Barra F-24 & 1½″ × 60 × 500 & 2\\
Calce F-24 & ⅜″ × 18 × 500 & 2\\
Poste F-24 & 1¼″ × 500 × 285 & 2\\
Taco F-24 & 3″ × 100 × 60 & 2\\
Bulón ISO 4014 M20 × """ + fm(L_BUL, 0) + r""" 10.9 & ---  & 4\\
Tuerca ISO 4775 M20 clase 10 & ---  & 4\\
Arandela ISO 7416 M20 & ---  & 8\\\bottomrule
\end{tabular}\end{center}
Bulones cabeza abajo, tuerca sobre la barra; apriete con llave dinamométrica a 610\,N\,m, bulones nuevos en cada mudanza. La cara del taco queda a """ + fm(X_MIN_EXTREMO + T_TACO, 0) + r"""\,mm o más del extremo del riel (la rueda a 1000\,mm o más del extremo, decisión interna D-TR33). Libre bajo el patín: 60\,mm o más, y 450\,mm o más sin durmiente en la zona de la placa (Decisión interna).

\textbf{Pendiente fuera de esta memoria:} la fuerza del tope pasa al riel y de él a sus fijaciones y a la vía; con el tope cargado son """ + fm(F / 1e3, 1) + r"""\,kN a lo largo de cada riel. Ese camino de carga queda \textbf{abierto} hasta definir la fijación del riel al durmiente (pendiente S-V02).

""")
porta = portada([(c[0], c[1]) for c in CH], GOB, [('Cargas', 'ISO 5049-1:1994: cargas y combinaciones'), ('Rige', 'AISC 360-22 (LRFD)'), ('Control', 'ISO 5049-1:1994 §6.3')],
                'memorias/topes-fin-via-puente/rev-4/calc.py', 'S-053 (posición lateral de las almas de la testera), S-V02 (ficha de la fijación W14 del riel).')
vals = dict(titulo='Tope de fin de vía del puente', subtitulo='Scrapper · tope abulonado a fricción sobre el patín del riel A75',
            titulo_corto='Tope de fin de vía del puente', rev='2', fecha='30 de diciembre de 2026')
def pt(rojo):
    """Vista lateral del tope: placa base, barra sobre el patín, bulones, poste, taco y testera. En rojo, la parte que se verifica."""
    e = es.E(5.6, -30, 800, 'pt'); c = lambda k: es.R if k == rojo else es.N
    e.rec(0, -38, 500, 0, c=c('base')).rec(0, 12, 500, 50, c=c('barra')).pol([(0, 50), (500, 50), (500, 285), (380, 285)], c=c('poste')).rec(500, 225, 576, 285, c=c('taco')).rec(576, 105, 664, 400, c=c('testera')).tex(672, 330, 'testera', 'west')
    for x in (60, 440): e.linea((x, -60), (x, 75), c=c('bulon'), e='very thick' if rojo == 'bulon' else 'thin')
    if rojo == 'fp': e.linea((0, 50), (500, 50), c=es.R, e='ultra thick')
    if rojo == 'ft': e.linea((500, 225), (500, 285), c=es.R, e='ultra thick')
    if rojo == 'canto': e.linea((576, 225), (576, 285), c=es.R, e='ultra thick')
    if rojo == 'patin': e.linea((0, 12), (500, 12), c=es.R, e='ultra thick')
    return e.fle((660, 255), (578, 255)).tex(620, 262, '$F$', 'south', es.R).out()
PIC = ['patin', 'bulon', 'bulon', 'bulon', 'barra', 'barra', 'barra', 'base', 'base', 'poste', 'poste', 'fp', 'fp', 'ft', 'canto', 'testera', 'taco', 'base']
def completar(t):
    from control_memoria import args
    out, i = [], 0
    for k, m in enumerate(re.finditer(r'\\chequeo(?![a-zA-Z])', t)):
        j = args(t, m.end(), 6)[1]; out.append(t[i:j] + r'\begin{center}' + pt(PIC[k]) + r'\end{center}' + '\n'); i = j
    return ''.join(out) + t[i:]
T = "%% contenido: union\n" + "".join(tx); assert len(CH) == len(PIC)
fc.CAB += es.MACRO
rc, err, ovf = documento(HERE, 'memoria-tope-fin-via-puente', vals, porta, completar(T))
print('pdflatex', rc, err[:3], 'overfull', ovf)
print('AVISOS', es.AVISOS)
sys.exit(subprocess.run([sys.executable, str(SK / 'control_memoria.py'), str(HERE / 'memoria-tope-fin-via-puente.tex')]).returncode)
