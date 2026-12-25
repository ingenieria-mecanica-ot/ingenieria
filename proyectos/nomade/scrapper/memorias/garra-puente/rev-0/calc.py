"""Memoria de la garra antivuelco del puente contra el riel A75 (D-TR56, D-TR57): una chapa de 1" cortada en C que abraza la cabeza
del riel. Cuelga de un bulón M30 10.9 de rosca total, paralelo al riel, que atraviesa una placa F-24 y queda trabado con una tuerca
a cada lado de la placa. La placa se apoya en dos planchuelas soldadas al frente de la testera sobre sus almas. La C corre libre
sobre el bulón por una ranura horizontal. Sin buje y sin roscas hechas en taller.
Formato C (D-89). Tiro = reacción vertical negativa del apoyo en RISA V19_Roz con la punta apoyada (ISO 5049-1 §3.3.2, D-TR42).
Resistencias AISC 360-22 (D-98). Testera y riel medidos en el STEP del 15 dic 2026. Unidades: N, mm, MPa. Uso: python3 calc.py"""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
from fc import fm, paso, chequeo, al, portada, documento
ALT = HERE.parent / 'alternativas/calc.py'
V = {'__file__': str(ALT)}
SRC = ALT.read_text(encoding='utf-8').split('TEX = r')[0]
for a, b in (("T, BS, A, HL, JG, HB = 25.4, 30.0, 12.0, 16.0, 2.5, 60.0", "T, BS, A, HL, JG, HB = 25.4, 40.0, 12.0, 16.0, 2.5, 100.0"),  # C de 1", pierna 40, puente 100
             ("Y_LIP, Y_BR, D, DH = -43.0, 10.0, 20.0, 22.0", "Y_LIP, Y_BR, D, DH = -43.0, 10.0, 30.0, 33.0"),                          # bulón M30
             ("json.dump(res, open(HERE / 'res.json', 'w'), indent=1)", ""), ("assert all(v < 1", "assert all(v < 9")):
    assert SRC.count(a) == 1; SRC = SRC.replace(a, b)       # el registro de la comparación (res.json) no se toca
exec(SRC, V)                                                # geometría de la C, tiro, empuje y tensiones del labio y la pierna
g = lambda k: V[k]
C = g('C')
# ---------------- demanda: todos los apoyos que se levantan (reacción vertical negativa), cada uno con su propia combinación
CASOS = sorted(((-r[1] * 1e3, abs(r[2]) * 1e3, abs(r[0]) * 1e3, p, n, lc) for p, d in C.items() for n, R in d['R'].items()
                for lc, r in R.items() if r[1] < 0), key=lambda c: -c[0])
F0 = g('F'); assert abs(F0 - CASOS[0][0]) < 1e-6         # el script base trae el mayor tiro
N_LEV = sorted({c[5] for c in CASOS}, key=int)
T, BS, A, HL, HB, ZS, XT, XI, D, DH, K, B3, H2, H3, JG = (g(k) for k in ('T', 'BS', 'A', 'HL', 'HB', 'ZS', 'XT', 'XI', 'D', 'DH', 'K', 'B3', 'H2', 'H3', 'JG'))
FY, FU, FNT, FNV, FEXX, Ab = (g(k) for k in ('FY', 'FU', 'FNT', 'FNV', 'FEXX', 'Ab'))
# ---------------- fijación a la testera (STEP "Testera Puente + Via + Durmiente", 15 dic 2026; y desde el tope del riel, x desde su eje)
Z_WI, Z_WO, T_W = 131.0, 181.0, 15.9          # caras exteriores de las almas; espesor de almas, alas y diafragma
Y_W, Y_F = 6.9, 20.9                          # borde inferior de las almas y cara inferior del ala inferior
TP, HP, Y_P = 19.05, 110.0, 21.0              # placa PL ¾" F-24: espesor, alto, borde inferior (a la altura del ala inferior: debajo no hay diafragma)
PK, BK, EK = 63.5, 25.4, 6.0                  # planchuelas 2½" × 1": profundidad, ancho, borde exterior a 6 de la cara exterior del alma
XK1, XK2 = -Z_WI + EK + BK, Z_WO - EK - BK   # caras interiores de las planchuelas: la placa va en T entre ellas, a ras de su frente
BP = LP = XK2 - XK1; AP = -XK1; BPB = LP - AP # ancho y luz de la placa; distancia del bulón a cada apoyo
E_T = EK + BK - T_W                           # filete interior de la planchuela: distancia a la cara interior del alma
FL_R = 12.5                                   # juego lateral de la rueda a cada lado: garganta 100 sobre cabeza 75 (Decisión interna D-03; Norma DIN 536-1)
FL = 15.0                                     # flotación lateral de la C a cada lado
WS, LSL = DH, D + 2 * FL + 2.0                # ranura del puente de la C: alto y largo
TN, KH, SW, DW, GP, LB = 25.6, 18.7, 46.0, 42.75, 1.0, 110.0   # tuerca M30 (alto), cabeza (alto), entrecaras, diámetro de apoyo, luz a cada lado de la C, largo
P_R, D3 = 3.5, 25.706
SAL = LB - (GP + T + GP + TN + TP + TN)       # punta del bulón fuera de la tuerca trasera
ZW = 6.0; LW = HP                             # filetes verticales: cateto y largo
FY_T, FU_T = 235.0, 340.0                     # chapa de la testera, F-24 e <= 16 (Supuesto S-054)
T_A, K_T = 100.0, 0.18                        # par de apriete de las tuercas (N m); coeficiente de par, bulón lubricado (Shigley t.8-15): da la mayor tracción
Y_PIE = -64.1                                 # acuerdo alma-patín del A75 a 25,5 del eje (CAD), C corrida contra el alma
YH = g('Y_BR') + HB / 2; Y_LIP = g('Y_LIP')
E_S = (LSL - D) / 2                                                    # recorrido del bulón en la ranura, a cada lado
assert HP + Y_P - YH >= 38 and YH - Y_P >= 38 and E_S >= FL_R + JG     # bordes del agujero (AISC t.J3.4M, M30); la flotación cubre el juego
assert SAL >= 2 * P_R and PK - TP >= TN + SAL + 2 and EK >= ZW               # 2 hilos fuera; la punta no toca la testera; filete exterior sobre el diafragma
S_N2 = T * (HB**3 - WS**3) / (6 * HB); L_C = (HB - WS) / 2; S_LIG = T * L_C**2 / 6
LZ, LY = (WS + DW) / 2, 2 * math.sqrt((DW / 2)**2 - (WS / 2)**2)       # palancas del apoyo de la cabeza o la tuerca sobre los ligamentos
J_PIE = Y_LIP - HL - Y_PIE                                             # holgura vertical del fondo del labio al acuerdo del patín
R_AP = 0.75 * min(2.0 * D * T * FU, 1.0 * L_C * T * FU)                # ranura larga normal a la fuerza (J3-6e, J3-6f)
F_A = T_A * 1e3 / (K_T * D)                                            # tracción del bulón por el apriete de las tuercas
EB = TN + GP + T / 2; EP = TP / 2 + EB
S3 = math.pi * D3**3 / 32; A3 = math.pi * D3**2 / 4
AL_P = 1 / (3 + 1.8 / (BS / T))                                        # Shigley ec. (3-40)
AL_K = 1 / (3 + 1.8 / (HP / BK))
AW = 0.707 * ZW; SWG = 2 * AW * LW**2 / 6; R_W = 0.75 * 0.6 * FEXX
R_MB = min(1.0 * 0.6 * FY_T, 0.75 * 0.6 * FU_T) * T_W                  # metal base del diafragma por mm de cordón (J4-3, J4-4)
YHP = YH - Y_P; LC_P = Y_P + HP - YH - DH / 2                         # agujero de la placa: altura desde su borde inferior; borde libre sobre el agujero
Y_PN = (HP * HP / 2 - DH * YHP) / (HP - DH)                            # placa en su plano, sección neta en el agujero: baricentro,
I_PN = TP * (HP**3 / 12 + HP * (HP / 2 - Y_PN)**2 - DH**3 / 12 - DH * (YHP - Y_PN)**2)   # inercia
C_PN = max(Y_PN, HP - Y_PN)                                            # y fibra más alejada
B_ST = max(YHP - DH / 2, HP - YHP - DH / 2); AL_PL = 1 / (3 + 1.8 / (B_ST / TP))   # franja mayor junto al agujero; toda la torsión en ella
AWG = 2 * AW * HP; IPW = 2 * AW * (HP**3 / 12 + HP * (TP / 2)**2)      # filetes de la placa a una planchuela: dos líneas verticales a ±t_p/2
R_PA = 0.75 * min(1.2 * LC_P * TP * FU, 2.4 * D * TP * FU)             # aplastamiento y desgarro del agujero de la placa (J3-6a, J3-6b)


def ev(F, FZ):
    """Todas las tensiones para un tiro F y una fuerza a lo largo del riel FZ (N)."""
    k = F / F0
    H = g('H') * k
    s_lab0 = g('s_lab') * k + H / (T * HL)                              # flexión y axil del labio en su plano
    s_labz = 6 * FZ * A / (HL * T**2)                                   # F_z en la punta: flexión del labio fuera del plano
    s_lab = s_lab0 + s_labz
    M_P = F * (A + BS / 2) + H * ZS; s_pie = g('s_pie') * k
    s_zp = 6 * FZ * ZS / (BS * T**2); s_pie2 = s_pie + s_zp             # pierna en su eje débil
    T_S = FZ * (A + BS / 2); t_pie = T_S / (AL_P * BS * T**2)           # torsión de la pierna
    M0 = g('M0') * k; M0E = M0 + F * E_S; s_pu_in = M0E / S_N2
    M_Z = FZ * (YH - Y_LIP); M_ZY = FZ * XI
    R_Z = M_Z / LZ + M_ZY / LY                                          # apoyo de la cabeza o la tuerca sobre los ligamentos
    s_pu_out = M_Z / ((2 * (XI + BS) - LSL) * T**2 / 6); s_pu = s_pu_in + s_pu_out
    M_C = M0; s_lig_in = F * LSL / 4 / S_LIG + M_C / S_N2
    s_lig_out = (R_Z + FZ) * LSL / 4 / (L_C * T**2 / 6); s_lig = s_lig_in + s_lig_out
    f_v = F / Ab
    M_BX = F * EB + M_Z; M_B = math.hypot(M_BX, M_ZY)                   # bulón: voladizo desde la cara de la placa
    s_b = M_B / S3 + (F_A + FZ) / A3
    M_PL = F * AP * BPB / LP; s_pli = M_PL * C_PN / I_PN                # placa: en su plano, sección neta
    M_PO = FZ * AP * BPB / LP + M_ZY * max(AP, BPB) / LP; s_plo = M_PO / ((HP - DH) * TP**2 / 6)   # fuera de su plano, sección neta
    s_pl = s_pli + s_plo
    T_X = F * EP + M_Z; T_PL = T_X * BPB / LP; t_pl = T_PL / (AL_PL * B_ST * TP**2) + F * BPB / LP / ((HP - DH) * TP)   # torsión del tramo corto en la franja mayor + corte directo en la sección neta
    V_S = F * BPB / LP; N_S = FZ * BPB / LP + M_ZY / LP                 # planchuela del lado corto: corte y normal al diafragma
    M_S = V_S * (PK - TP / 2) + T_PL                                    # momento sobre los filetes de la planchuela al diafragma
    f_v1 = V_S / (2 * AW * LW); f_n1 = N_S / (2 * AW * LW) + M_S / SWG; f_w = math.hypot(f_v1, f_n1)
    f_w2 = math.hypot(V_S / AWG + T_PL * TP / 2 / IPW, N_S / AWG + T_PL * HP / 2 / IPW)   # placa a planchuela: reparto elástico polar
    t_pk = T_PL / (AL_K * HP * BK**2) + V_S / (HP * BK)               # planchuela en voladizo: torsión + corte directo
    s_pk = (N_S / (HP * BK) + V_S * PK / (BK * HP**2 / 6) + M_ZY * BPB / LP / (HP * BK**2 / 6))   # normal, flexión en su plano y fuera de él
    q_w = f_v1 * AW; q_n = f_n1 * AW; s_t = 6 * q_n * E_T / T_W**2      # diafragma: corte a lo largo del filete y flexión local
    return {k_: v for k_, v in locals().items() if k_ != 'k'}


NS = [dict(ev(c[0], c[1]), F=c[0], FP=c[0], FZ=c[1], RX=c[2], POS=c[3], NUDO=c[4], LC=c[5]) for c in CASOS]
FIL = [('Labio de la C, flexión y axil en dos ejes (AISC F11 y H2)', 's_lab', 0.9 * FY, FY),
       ('Pierna de la C, tracción y flexión en dos ejes (AISC D2, F11 y H2)', 's_pie2', 0.9 * FY, FY),
       ('Pierna de la C, corte por torsión (AISC H3.3)', 't_pie', 0.9 * 0.6 * FY, 0.6 * FY),
       ('Puente de la C en la ranura, flexión en y fuera del plano (AISC F11 y H2)', 's_pu', 0.9 * FY, FY),
       ('Ligamento sobre la ranura, flexión en y fuera del plano (AISC F11 y H2)', 's_lig', 0.9 * FY, FY),
       ('Puente de la C, aplastamiento y desgarro en la ranura (AISC J3.11)', 'F', R_AP, R_AP / 0.75),
       ('Bulón M30, corte simple (AISC J3.7)', 'f_v', 0.75 * FNV, FNV),
       ('Bulón M30, flexión en dos ejes y tracción (Interpretación I-G1)', 's_b', 0.75 * FNT, FNT),
       ('Placa, flexión en y fuera del plano (AISC F11 y H2)', 's_pl', 0.9 * FY, FY),
       ('Placa, corte por torsión (AISC H3.3)', 't_pl', 0.9 * 0.6 * FY, 0.6 * FY),
       ('Placa, aplastamiento y desgarro en el agujero (AISC J3.11)', 'FP', R_PA, R_PA / 0.75),
       ('Filetes de la planchuela a la testera (AISC J2.4)', 'f_w', R_W, 0.6 * FEXX),
       ('Filetes de la placa a la planchuela (AISC J2.4)', 'f_w2', R_W, 0.6 * FEXX),
       ('Diafragma de la testera junto al filete, corte (AISC J4.2)', 'q_w', R_MB, R_MB / 0.75),
       ('Diafragma de la testera bajo el filete interior, flexión local (AISC F11)', 's_t', 0.9 * FY_T, FY_T),
       ('Planchuela, corte por torsión y corte directo (AISC H3.3, G)', 't_pk', 0.9 * 0.6 * FY, 0.6 * FY),
       ('Planchuela, axil y flexión en dos ejes (AISC D2, F11 y H2)', 's_pk', 0.9 * FY, FY)]
CH, CK = [], []
for n, key, cp, rn in FIL:
    kk = max(range(len(NS)), key=lambda i: NS[i][key])
    d = NS[kk][key]
    if key == 'F': d, cp, rn = d / (D * T), cp / (D * T), rn / (D * T)
    if key == 'FP': d, cp, rn = d / (D * TP), cp / (D * TP), rn / (D * TP)
    if key == 'q_w': d, cp, rn = d / T_W, cp / T_W, rn / T_W
    CH.append((n, d, cp, rn)); CK.append(kk)
U = [d / c for _, d, c, _ in CH]; GOB = max(range(len(CH)), key=lambda i: U[i]); assert max(U) < 1 and J_PIE > 4
MPa = lambda x, d=1: fm(x, d) + r"\,\mathrm{MPa}"
MPt = lambda x, d=1: "$" + MPa(x, d) + "$"
kN = lambda x: fm(x / 1e3, 2) + r"\,\mathrm{kN}"
cb = lambda kk: f"{NS[kk]['POS'][:-3].replace('_', ' ').replace('IZQUIERDA', 'IZQ.').replace('DERECHA', 'DER.')}, {NS[kk]['NUDO']}, LC {NS[kk]['LC']}"
fil = "".join(("\\textbf{" + n + "}" if i == GOB else n) + " & " + cb(CK[i]) + " & " + MPt(d) + " & " + MPt(cp, 0) + " & "
              + (("\\textbf{" + fm(U[i], 2) + "}") if i == GOB else fm(U[i], 2)) + " & " + fm(d / rn, 2) + " & " + fm(rn / d, 1) + " & \\okbox\\\\\n"
              for i, (n, d, cp, rn) in enumerate(CH))
dem = "".join(f"{c[3][:-3].replace('_', ' ')} & {c[4]} & {c[5]} & {fm(c[0] / 1e3, 2)} & {fm(c[1] / 1e3, 2)} & {fm(c[2] / 1e3, 2)} & {fm(NS[i]['H'] / 1e3, 2)}\\\\\n"
              for i, c in enumerate(CASOS))
globals().update(NS[0])                                                # valores de la figura y de la nomenclatura: el mayor tiro
# ---------------- esquema: vista de frente (desde la punta del riel) y corte por el eje del riel
XO, YB, YT, YL, YBR = XI + BS, g('Y_LIP') - HL, g('Y_BR') + HB, g('Y_LIP'), g('Y_BR')
cp_ = f"({-XO},{YT}) -- ({XO},{YT}) -- ({XO},{YB}) -- ({XT},{YB}) -- ({XT},{YL}) -- ({XI},{YL}) -- ({XI},{YBR}) -- ({-XI},{YBR}) -- ({-XI},{YL}) -- ({-XT},{YL}) -- ({-XT},{YB}) -- ({-XO},{YB}) -- cycle"
co = lambda a, b, t, pos='below': rf"\draw[stealth-stealth] {a} -- node[{pos},inner sep=1.5pt] {{{t}}} {b};"
YC = 170.0
FR = (rf"\fill[gray!15] ({-Z_WI},{Y_W}) rectangle ({-Z_WI + T_W},{YC}); \fill[gray!15] ({Z_WO - T_W},{Y_W}) rectangle ({Z_WO},{YC}); \fill[gray!15] ({-Z_WI + T_W},{Y_F}) rectangle ({Z_WO - T_W},{YC});"
      rf"\draw ({-Z_WI},{YC}) -- ({-Z_WI},{Y_W}) -- ({-Z_WI + T_W},{Y_W}) -- ({-Z_WI + T_W},{Y_F}) -- ({Z_WO - T_W},{Y_F}) -- ({Z_WO - T_W},{Y_W}) -- ({Z_WO},{Y_W}) -- ({Z_WO},{YC});"
      rf"\node[anchor=north] at ({(Z_WO - Z_WI) / 2},{YC - 4}) {{frente de la testera}};"
      + g('RIEL') +
      rf"\fill[gray!35] ({XK1},{Y_P}) rectangle ({XK2},{Y_P + HP}); \draw ({XK1},{Y_P}) rectangle ({XK2},{Y_P + HP}); \node at ({XK2 - 50},{Y_P + HP - 10}) {{placa ¾''}};"
      rf"\draw[dashed] ({-Z_WI + EK},{Y_P}) rectangle ({-Z_WI + EK + BK},{Y_P + HP}) ({Z_WO - EK - BK},{Y_P}) rectangle ({Z_WO - EK},{Y_P + HP});"
      rf"\fill[gray!55,fill opacity=.85] {cp_}; \draw[thick] {cp_}; \node[anchor=east] at ({-XO - 3},{YB + 12}) {{C, PL 1''}};"
      rf"\draw[fill=white] ({-(LSL - WS) / 2},{YH - WS / 2}) -- ({(LSL - WS) / 2},{YH - WS / 2}) arc(-90:90:{WS / 2}) -- ({-(LSL - WS) / 2},{YH + WS / 2}) arc(90:270:{WS / 2}) -- cycle;"
      rf"\draw[fill=black!70] (0,{YH}) +(0:{SW / 2 / math.cos(math.pi / 6):.2f}) \foreach \a in {{60,120,...,300}} {{ -- +(\a:{SW / 2 / math.cos(math.pi / 6):.2f}) }} -- cycle;"
      rf"\draw[dash dot,gray] (0,{YC}) -- (0,-90);"
      + co(f"({-XO},{YB - 8})", f"({XO},{YB - 8})", f"{2 * XO:.0f}") + co(f"({-XT},{YB - 24})", f"({XT},{YB - 24})", f"{2 * XT:.0f}")
      + co(f"({XO + 8},{YB})", f"({XO + 8},{YT})", f"{YT - YB:.0f}", 'right')
      + co(f"({-Z_WI},{YC + 8})", f"(0,{YC + 8})", f"{Z_WI:.0f}", 'above') + co(f"(0,{YC + 8})", f"({Z_WO},{YC + 8})", f"{Z_WO:.0f}", 'above')
      + co(f"({-Z_WI - 10},0)", f"({-Z_WI - 10},{Y_P})", f"{Y_P:.0f}", 'left') + co(f"({-Z_WI - 10},{Y_P})", f"({-Z_WI - 10},{Y_P + HP})", f"{HP:.0f}", 'left')
      + co(f"({-Z_WI},{Y_P - 8})", f"({-Z_WI + EK},{Y_P - 8})", f"{EK:.0f}") + co(f"({-Z_WI + EK},{Y_P - 8})", f"({-Z_WI + EK + BK},{Y_P - 8})", fm(BK, 1)))
X0 = PK; X1 = X0 + TN + GP + T + GP
LA = (rf"\fill[gray!25] (-60,-85) rectangle ({X1 + KH + 20},0); \draw (-60,0) -- ({X1 + KH + 20},0); \node[anchor=west] at ({X1 + KH + 24},-60) {{riel A75}};"
      rf"\fill[gray!15] (-60,{Y_F}) rectangle (0,{Y_F + T_W}); \fill[gray!15] ({-T_W},{Y_F + T_W}) rectangle (0,{YC}); \draw (-60,{Y_F}) -- (0,{Y_F}) -- (0,{YC}); \draw (-60,{Y_F + T_W}) -- ({-T_W},{Y_F + T_W}) -- ({-T_W},{YC}); \node[anchor=east] at ({-T_W - 4},{YC - 12}) {{testera}};"
      rf"\draw[dashed] (0,{Y_P}) rectangle ({PK},{Y_P + HP}); \node[anchor=east,align=right] at ({-T_W - 4},{Y_P + 40}) {{planchuela\\(atrás)}}; \draw ({-T_W - 3},{Y_P + 40}) -- ({PK / 2},{Y_P + 50});"
      rf"\fill[gray!35] ({PK - TP},{Y_P}) rectangle ({X0},{Y_P + HP}); \draw ({PK - TP},{Y_P}) rectangle ({X0},{Y_P + HP});"
      rf"\fill[gray!55] ({X1 - GP - T},{YB}) rectangle ({X1 - GP},{YT}); \draw[thick] ({X1 - GP - T},{YB}) rectangle ({X1 - GP},{YT});"
      rf"\fill[black!70] ({PK - TP - TN - SAL},{YH - D / 2}) rectangle ({X1},{YH + D / 2}); \fill[black!70] ({X1},{YH - SW / 2}) rectangle ({X1 + KH},{YH + SW / 2});"
      rf"\fill[black!45] ({PK - TP - TN},{YH - SW / 2}) rectangle ({PK - TP},{YH + SW / 2}); \fill[black!45] ({X0},{YH - SW / 2}) rectangle ({X0 + TN},{YH + SW / 2});"
      rf"\node[anchor=west] at ({X1 + KH + 4},{YH + 30}) {{M30$\times${LB:.0f} 10.9}};"
      rf"\node[anchor=west] at ({X1 + KH + 4},{YH + 6}) {{2 tuercas M30}};"
      + co(f"(0,{YB - 8})", f"({PK},{YB - 8})", fm(PK, 2)) + co(f"({PK - TP},{Y_P + HP + 8})", f"({X0},{Y_P + HP + 8})", fm(TP, 2), 'above')
      + rf"\draw ({PK - TP},{Y_P + HP - 6}) -- ({PK - 30},{Y_P + HP + 40}) -- ({PK - 75},{Y_P + HP + 40}); \fill ({PK - 52},{Y_P + HP + 40}) -- ({PK - 46},{Y_P + HP + 40}) -- ({PK - 52},{Y_P + HP + 34}) -- cycle; \fill ({PK - 52},{Y_P + HP + 40}) -- ({PK - 46},{Y_P + HP + 40}) -- ({PK - 52},{Y_P + HP + 46}) -- cycle; \node[anchor=south] at ({PK - 66},{Y_P + HP + 40}) {{6}};"
      + rf"\draw (0,{Y_P + 8}) -- ({-35},{Y_P - 25}) -- ({-80},{Y_P - 25}); \fill ({-57},{Y_P - 25}) -- ({-51},{Y_P - 25}) -- ({-57},{Y_P - 31}) -- cycle; \fill ({-57},{Y_P - 25}) -- ({-51},{Y_P - 25}) -- ({-57},{Y_P - 19}) -- cycle; \node[anchor=south] at ({-71},{Y_P - 25}) {{6}};" + co(f"({X1 - GP - T},{YT + 8})", f"({X1 - GP},{YT + 8})", fm(T, 2), 'above')
      + co(f"(0,{YB - 26})", f"({X1 + KH},{YB - 26})", fm(X1 + KH, 0)))
FIG = r"\begin{tikzpicture}[x=0.205mm,y=0.205mm,font=\scriptsize]\begin{scope}" + FR + r"\end{scope}\begin{scope}[xshift=78mm]" + LA + r"\end{scope}\end{tikzpicture}"
tx = [r"""\section{Objeto, alcance y revisiones}
Se verifica la garra antivuelco del puente. Impide que una rueda se levante del riel A75 cuando la punta del redler queda apoyada.

La garra es una chapa cortada en C que abraza la cabeza del riel. Cuelga de un bulón paralelo al riel que atraviesa una placa y queda trabado con una tuerca a cada lado de ella. La placa se apoya en dos planchuelas soldadas al frente de la testera, sobre sus almas. La C corre suelta sobre el bulón por una ranura horizontal: así sigue el juego lateral de la rueda. En la mudanza se saca el bulón y la testera se levanta con grúa.

Fuera del alcance: la fatiga, porque la garra no trabaja en servicio (C-2).
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 21 dic 2026 & Emisión\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Rige las cargas: §3.3.2, punta apoyada con el peso completo (Decisión interna D-TR42); combinación tal como la reporta el Modelo estructural (Decisión interna D-TR31)\\
AISC 360-22 & Resistencia: D2 (tracción), F11 (flexión de chapas), H2 (suma de tensiones), H3.3(b) (corte por torsión), J2.4 y tabla J2.4 (filetes), J3.3(f) y J3.11 (ranura larga normal a la carga), J3.7 y tabla J3.2 (bulón), J4.2 (metal base) (Decisión interna D-98)\\
IRAM-IAS U 500-503 & F-24 en la C, la placa, las planchuelas y la testera (tabla 1, con el espesor de cada chapa)\\
Shigley, 9.ª ed. & §8-8, ec. (8-27) y tabla 8-15: tracción por par de apriete (fuente secundaria)\\
Shigley, 9.ª ed. & §3-12, ec. (3-40): tensión de corte por torsión en una sección rectangular (fuente secundaria)\\
DIN 536-1 & Riel A75\\\bottomrule\end{tabularx}\end{center}
Interpretaciones aplicadas: I-G1 (flexión del bulón contra $\phi F_{nt}$), I-G2 (ranura larga fuera de la tabla J3.3M) e I-G3 (bulón ISO 10.9 como Group 150). Su texto, en la sección de supuestos.
\begin{itemize}\itemsep0pt
\item C-1. Tiro de la garra: la reacción vertical negativa de cada apoyo que se levanta en el Modelo estructural, con las otras reacciones del mismo apoyo y la misma combinación. Cada verificación se hace con todos esos casos y se informa el que la gobierna, sin mezclar combinaciones.
\item C-2. El apoyo solo se levanta en las combinaciones """ + " y ".join(N_LEV) + r""" (vuelco con la punta apoyada). En las demás queda comprimido: la garra no trabaja en servicio y no se verifica a fatiga.
\item C-3. Todo el tiro se asigna a un solo labio y a su punta. Es una envolvente, no un estado en equilibrio: la C cuelga de un bulón y en la realidad gira hasta apoyar los dos labios, con la mitad del tiro en cada uno y los empujes $H$ opuestos y equilibrados entre sí. Para el bulón y la fijación solo cuentan las resultantes, que son las mismas: $F$ vertical, $F_z$ a lo largo del riel y sus momentos.
\item C-4. La cara inferior de la cabeza del riel es inclinada. El labio recibe además un empuje horizontal que lo abre, igual al tiro por la pendiente de esa cara. No se cuenta el rozamiento.
\item C-5. Flexión de chapas con el módulo elástico (lado seguro respecto de AISC F11). Tensiones normales de distinto origen se suman en la fibra más cargada (H2).
\item C-6. El bulón se calcula como voladizo desde la cara de la placa, con la sección del fondo de la rosca (lado seguro). La C no toma momentos: todos los que llegan a ella pasan al conjunto cabeza, bulón y tuerca. La tracción de las tuercas y la de $F_z$ se suman a la flexión.
\item C-7. Las roscas son solo las del bulón y las tuercas, de norma de producto: el barrido no se calcula (Decisión interna D-TR50).
\item C-8. Filetes de cada planchuela al diafragma y de la placa a cada planchuela: solo los dos verticales, con reparto elástico del momento y sin el aumento por dirección de la carga (lado seguro). La planchuela del lado corto de la placa toma la parte mayor de las fuerzas.
\item C-9. La reacción a lo largo del riel del mismo apoyo y combinación, $F_z$, entra entera por la punta de un labio (lado seguro). Flexiona el labio y la pierna fuera de su plano, tuerce la pierna y flexiona el puente fuera de su plano. La C devuelve su momento apoyándose en la cabeza o en la tuerca sobre los ligamentos de la ranura; el bulón lo recibe entero (C-6). $F_z$ puede superar el rozamiento $\mu F$ que el riel puede pasar a la C (0,25 por ISO §3.3.4): en ese caso el resto no tiene receptor en la C y lo toman las otras ruedas del puente. Igual se toma entera en la C, tal como la reporta el Modelo estructural, del lado seguro para la garra (Decisión interna D-TR58).
\item C-10. Puente de la C: el bulón en el extremo de la ranura, del lado opuesto al labio cargado. Ligamento sobre la ranura: el bulón al centro, como tramo simplemente apoyado de largo $l_r$.
\item C-11. Las tuercas se aprietan con par controlado; la tracción que dejan en el bulón sale de $T=K\,F\,d$ con $K=0{,}2$ (Shigley t.8-15, bulón lubricado: el menor $K$ habitual, que da la mayor tracción). La C no queda apretada.
\item C-12. La placa es una viga simplemente apoyada en los ejes de las planchuelas. El tiro la flexiona en su plano; $F_z$ y el momento $M_y$ del bulón, fuera de él; el momento $M_x$ del bulón la tuerce, repartido entre los dos tramos en proporción inversa a su largo.
\item C-13. La reacción transversal $R_x$ del apoyo la toman las pestañas de la rueda: la C flota $e_s$ a cada lado, más que el juego de la rueda, y no la recibe. Con la garra puesta la rueda sube a lo sumo """ + fm(J_PIE, 1) + r"""\,mm y su pestaña baja 24\,mm bajo el tope del riel (CAD): sigue enganchada.
\item C-14. El diafragma de la testera (chapa frontal entre almas), bajo el filete interior de la planchuela, se toma como voladizo desde la cara interior del alma. La placa y las planchuelas arrancan a la altura del ala inferior: debajo no hay diafragma.
\end{itemize}

\section{Datos de entrada}
\begin{center}""" + FIG + r"""\\[2pt]{\footnotesize Vista desde la punta del riel y corte por el eje del riel (mm). Testera y riel: CAD. Enganche del labio bajo la cabeza: """ + fm(K / 2 - XT - JG, 0) + r""" a """ + fm(K / 2 - XT + JG, 0) + r"""\,mm. Luz mínima del labio al alma: """ + fm(XT - B3 / 2 - JG, 0) + r"""\,mm.}\end{center}

\section{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$F,\ F_z,\ R_x$ & Tiro de la garra; reacciones a lo largo del riel y transversal del mismo apoyo y combinación & tabla & Modelo estructural\\
$H$ & Empuje que abre el labio (C-4) & tabla & Cálculo\\
$k,\ b_3$ & A75: ancho de la cabeza y del alma & """ + fm(K, 0) + " / " + fm(B3, 0) + r"""\,mm & CAD; Norma (DIN 536-1)\\
$h_3,\ h_2$ & A75: altura de la cara inferior de la cabeza, en el borde y en el alma & """ + fm(H3, 0) + " / " + fm(H2, 1) + r"""\,mm & CAD; Norma (DIN 536-1)\\
$j_r$ & Juego lateral de la rueda a cada lado (garganta 100 sobre cabeza 75) & """ + fm(FL_R, 1) + r"""\,mm & Decisión interna D-03; Norma (DIN 536-1)\\
$t$ & Espesor de la C (1″) & """ + fm(T, 2) + r"""\,mm & Supuesto S-052\\
$a,\ h_l$ & Labio: vuelo y alto & """ + fm(A, 0) + " / " + fm(HL, 0) + r"""\,mm & Supuesto S-052\\
$b_s$ & Ancho de la pierna & """ + fm(BS, 0) + r"""\,mm & Supuesto S-052\\
$z_s$ & Altura del labio al arranque de la pierna & """ + fm(ZS, 0) + r"""\,mm & Supuesto S-052\\
$h_b$ & Alto del puente de la C & """ + fm(HB, 0) + r"""\,mm & Supuesto S-052\\
$x_t$ & Distancia de la punta del labio al eje del riel & """ + fm(XT, 0) + r"""\,mm & Supuesto S-052\\
\bottomrule\end{tabularx}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$h_r,\ l_r$ & Ranura del puente de la C: alto y largo & """ + fm(WS, 0) + " / " + fm(LSL, 0) + r"""\,mm & Supuesto S-052\\
$e_s$ & Recorrido del bulón en la ranura, $(l_r-d)/2$ & """ + fm(E_S, 0) + r"""\,mm & Cálculo\\
$l_c$ & Distancia libre de la ranura al borde del puente & """ + fm(L_C, 0) + r"""\,mm & Cálculo\\
$m,\ s,\ d_w$ & Tuerca M30: alto, entrecaras y diámetro de la cara de apoyo & """ + fm(TN, 1) + " / " + fm(SW, 0) + " / " + fm(DW, 2) + r"""\,mm & Supuesto S-052 (Proveedor)\\
$T_a,\ K$ & Par de apriete y coeficiente de par & """ + fm(T_A, 0) + " N m / " + fm(K_T, 1) + r""" & Supuesto S-052; Shigley ec. (8-27)\\
$d,\ d_3,\ p$ & Bulón M30: diámetro nominal, de fondo de rosca y paso & """ + fm(D, 0) + " / " + fm(D3, 2) + " / " + fm(P_R, 1) + r"""\,mm & Supuesto S-058\\
$e_b$ & Brazo del tiro sobre el bulón, $m+1+t/2$ & """ + fm(EB, 1) + r"""\,mm & Cálculo (C-6)\\
$t_p,\ h_p$ & Placa: espesor (¾″) y alto & """ + fm(TP, 2) + " / " + fm(HP, 0) + r"""\,mm & Supuesto S-052\\
$p_k,\ b_k,\ e_k$ & Planchuelas: profundidad (2½″), ancho (1″), borde a la cara del alma & """ + fm(PK, 2) + " / " + fm(BK, 1) + " / " + fm(EK, 0) + r"""\,mm & Supuesto S-052\\
$L,\ a_p$ & Ancho de la placa entre planchuelas; distancia del bulón al apoyo cercano & """ + fm(LP, 1) + " / " + fm(AP, 1) + r"""\,mm & CAD; Cálculo\\
$y_b-y_l,\ x_i$ & Altura del bulón sobre el labio; brazo del labio al bulón & """ + fm(YH - Y_LIP, 0) + " / " + fm(XI, 1) + r"""\,mm & Cálculo\\
\bottomrule\end{tabularx}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$z,\ l_w$ & Filetes verticales de cada planchuela: cateto y largo & """ + fm(ZW, 0) + " / " + fm(LW, 0) + r"""\,mm & Supuesto S-052\\
$e_t$ & Distancia del filete interior de la planchuela a la cara interior del alma, $e_k+b_k-t_t$ & """ + fm(E_T, 1) + r"""\,mm & Cálculo; CAD\\
$F_{y,t},\ F_{u,t}$ & Chapa de la testera, F-24 & """ + fm(FY_T, 0) + " / " + fm(FU_T, 0) + r"""\,MPa & Supuesto S-054\\
$t_t$ & Espesor del diafragma y de las almas de la testera & """ + fm(T_W, 1) + r"""\,mm & CAD\\
$F_y,\ F_u$ & F-24 de la C (1″) y de la placa (¾″): $F_y$ para $16<e\le40$, $F_u$ para $3\le e\le100$ & """ + fm(FY, 0) + " / " + fm(FU, 0) + r"""\,MPa & Norma (IRAM-IAS U 500-503 t.1)\\
$F_{nt},\ F_{nv}$ & Bulón Group 150: tracción y corte nominales & """ + fm(FNT, 0) + " / " + fm(FNV, 0) + r"""\,MPa & Norma (AISC t.J3.2); Interpretación I-G3\\
$F_{EXX}$ & Electrodo E70 & """ + fm(FEXX, 0) + r"""\,MPa & Decisión interna D-94\\
$\phi$ & Factor de resistencia: chapas 0,90; bulón, ranura, filete y metal base 0,75 & --- & Norma (AISC)\\
\bottomrule\end{tabularx}\end{center}

\clearpage
\section{Resumen de verificaciones}
Cada verificación con la combinación que la gobierna entre los apoyos que se levantan (C-1). Control con ISO 5049-1, lado a lado: las combinaciones LC 89 y 90 (VU-III2a y VU-III2b) del Modelo estructural llevan $\nu=1{,}2$ en todas las cargas salvo L6, con $\nu=1{,}0$. El uso ISO es la demanda contra la resistencia nominal sin $\phi$ (columna «Uso sin $\phi$»); el factor de seguridad limpio queda entre $1/\text{uso}$ y $1{,}2/\text{uso}$ y se informa la cota inferior.
\begin{center}\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabularx}{\linewidth}{@{}X l r r r r r c@{}}\toprule
Verificación & Combinación & Demanda & Capacidad & DCR & Uso sin $\phi$ & FS $\ge$ & \\\midrule
""" + fil + r"""\bottomrule\end{tabularx}\end{center}

\section{Demanda}
"""]
tx.append(r"""\begin{center}\small\begin{tabular}{@{}l l l r r r r@{}}\toprule
Posición del carro & Apoyo & LC & $F$ (kN) & $|F_z|$ (kN) & $|R_x|$ (kN) & $H$ (kN)\\\midrule
""" + dem + r"""\bottomrule\end{tabular}\\[2pt]{\footnotesize Modelo estructural RISA V19\_Roz: todos los apoyos con reacción vertical negativa (C-1). $F=|R_y|$; $F_z$, $R_x$: reacciones del mismo apoyo y combinación.}\end{center}
""")
tx.append(paso('Empuje que abre el labio', al(r"H=F\,\frac{h_2-h_3}{(k-b_3)/2}", "H=" + fm(F, 0) + r"\cdot\frac{" + fm(H2, 1) + "-" + fm(H3, 0) + "}{(" + fm(K, 0) + "-" + fm(B3, 0) + r")/2}=\boxed{" + kN(H) + "}"),
               'Criterio C-4', 'La cara inclinada de la cabeza empuja el labio hacia afuera. Valor para el mayor tiro; las demás filas de la tabla, en proporción.'))
ZF = lambda: fm(FZ, 0)
tx.append(r"\section{Verificaciones}" + "\n")
def hd(i):
    globals().update(NS[CK[i]])
    return chequeo(CH[i][0], cb(CK[i]), MPt(CH[i][1]), MPt(CH[i][2], 0), U[i])
tx.append(hd(0)); tx.append(paso('Flexión y axil del labio', al(r"\sigma_l=\frac{6\,(F\,a+H\,h_l/2)}{t\,h_l^{\,2}}+\frac{H}{t\,h_l}+\frac{6\,F_z\,a}{h_l\,t^{2}}", r"\sigma_l=" + fm(s_lab0, 1) + "+" + fm(s_labz, 1) + r"=\boxed{" + MPa(s_lab) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11 y H2; C-3, C-5, C-9', r'El labio es un voladizo desde la cara de la pierna: el tiro y el empuje lo flexionan en su plano y $F_z$, en su punta, fuera de él.'))
tx.append(hd(1)); tx.append(paso('Tracción y flexión de la pierna en dos ejes', al(r"M_s=F\,(a+b_s/2)+H\,z_s\qquad\sigma_s=\frac{F}{b_s\,t}+\frac{6\,M_s}{t\,b_s^{\,2}}+\frac{6\,F_z\,z_s}{b_s\,t^{2}}", r"M_s=" + fm(M_P / 1e3, 0) + r"\,\mathrm{N\,m}\qquad\sigma_s=" + fm(s_pie, 1) + "+" + fm(s_zp, 1) + r"=\boxed{" + MPa(s_pie2) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 D2, F11 y H2 (H2-1); C-5, C-9', 'Sección en el arranque de la pierna, bajo el puente.'))
tx.append(hd(2)); tx.append(paso('Torsión de la pierna', al(r"T_s=F_z\,(a+b_s/2)\qquad\alpha_s=\frac{1}{3+1{,}8/(b_s/t)}\qquad\tau_s=\frac{T_s}{\alpha_s\,b_s\,t^{2}}", r"T_s=" + ZF() + r"\cdot" + fm(A + BS / 2, 0) + "=" + fm(T_S / 1e3, 0) + r"\,\mathrm{N\,m}\qquad\alpha_s=" + fm(AL_P, 3), r"\tau_s=\boxed{" + MPa(t_pie) + r"}\le\phi\,0{,}6\,F_y=" + MPa(0.54 * FY, 0)),
               'AISC 360-22 H3.3(b); Shigley ec. (3-40); C-9', r'$F_z$ en la punta del labio tuerce la pierna con el brazo hasta su eje.'))
tx.append(hd(3)); tx.append(paso('Flexión del puente en la ranura', al(r"M_0=F\,(x_t+e_s)+H\,(z_s+h_b/2)\qquad S_n=\frac{t\,(h_b^{\,3}-h_r^{\,3})}{6\,h_b}\qquad \sigma_p=\frac{M_0}{S_n}+\frac{F_z\,(y_b-y_l)}{(2x_o-l_r)\,t^2/6}", r"M_0=" + fm(M0E / 1e3, 0) + r"\,\mathrm{N\,m}\qquad S_n=" + fm(S_N2, 0) + r"\,\mathrm{mm^3}", r"\sigma_p=" + fm(s_pu_in, 1) + "+" + fm(s_pu_out, 1) + r"=\boxed{" + MPa(s_pu) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11 y H2; C-3, C-5, C-9, C-10', r'Tiro de un solo labio con el bulón corrido $e_s$ al extremo de la ranura, más la flexión fuera del plano por $F_z$ sobre la sección neta ($2x_o$: ancho de la C).'))
tx.append(hd(4)); tx.append(paso('Apoyo de la cabeza o de la tuerca sobre los ligamentos', al(r"l_z=\frac{h_r+d_w}{2}\qquad l_y=2\sqrt{(d_w/2)^2-(h_r/2)^2}\qquad R_z=\frac{F_z\,(y_b-y_l)}{l_z}+\frac{F_z\,x_i}{l_y}", r"R_z=\frac{" + ZF() + r"\cdot" + fm(YH - Y_LIP, 0) + "}{" + fm(LZ, 1) + r"}+\frac{" + ZF() + r"\cdot" + fm(XI, 1) + "}{" + fm(LY, 1) + r"}=\boxed{" + kN(R_Z) + "}"),
               'Criterio C-9', r'La C devuelve el momento de $F_z$ apoyándose en la cabeza o en la tuerca, sobre los ligamentos de arriba y abajo de la ranura.'))
tx.append(paso('Flexión del ligamento sobre la ranura', al(r"M_c=F\,x_t+H\,(z_s+h_b/2)\qquad\sigma_g=\frac{F\,l_r/4}{t\,l_c^{\,2}/6}+\frac{M_c}{S_n}+\frac{(R_z+F_z)\,l_r/4}{l_c\,t^2/6}", r"M_c=" + fm(M_C / 1e3, 0) + r"\,\mathrm{N\,m}\qquad\sigma_g=" + fm(F * LSL / 4 / S_LIG, 1) + "+" + fm(M_C / S_N2, 1) + "+" + fm(s_lig_out, 1) + r"=\boxed{" + MPa(s_lig) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11 y H2; C-9, C-10', r'El bulón al centro de la ranura (C-10): $M_c$ es el momento del puente sin el corrimiento $e_s$. La tuerca o la cabeza apoyan sobre el ligamento fuera del plano.'))
tx.append(hd(5)); tx.append(paso('Aplastamiento y desgarro del puente', al(r"\phi R_n=\phi\,\min(2{,}0\,d\,t\,F_u;\ 1{,}0\,l_c\,t\,F_u)", r"\phi R_n=0{,}75\cdot\min(" + fm(2.0 * D * T * FU / 1e3, 0) + r";\ " + fm(L_C * T * FU / 1e3, 0) + r")\,\mathrm{kN}=\boxed{" + kN(R_AP) + r"}\ge F=" + kN(F)),
               'AISC 360-22 J3.3(f), J3.11a(2), (J3-6e) y (J3-6f); Interpretación I-G2', 'Ranura larga con el largo normal a la fuerza.'))
tx.append(hd(6)); tx.append(paso('Corte del bulón', al(r"f_v=\frac{F}{\pi d^2/4}", r"f_v=\frac{" + fm(F, 0) + "}{" + fm(Ab, 0) + r"}=\boxed{" + MPa(f_v) + r"}\le\phi F_{nv}=" + MPa(0.75 * FNV, 0)),
               'AISC 360-22 J3.7 (J3-1), t.J3.2, rosca en el plano de corte; Interpretación I-G3', 'Un plano de corte, en la cara de la tuerca delantera.'))
tx.append(hd(7)); tx.append(paso('Momentos sobre el bulón en la cara de la placa', al(r"M_x=F\,e_b+F_z\,(y_b-y_l)\qquad M_y=F_z\,x_i\qquad M_b=\sqrt{M_x^2+M_y^2}", r"M_x=" + fm(F, 0) + r"\cdot" + fm(EB, 1) + "+" + ZF() + r"\cdot" + fm(YH - Y_LIP, 0) + "=" + fm(M_BX / 1e3, 0) + r"\,\mathrm{N\,m}\qquad M_y=" + fm(M_ZY / 1e3, 0) + r"\,\mathrm{N\,m}\qquad M_b=\boxed{" + fm(M_B / 1e3, 0) + r"\,\mathrm{N\,m}}"),
               'Criterios C-6 y C-9', r'La C no toma momentos alrededor de ejes horizontales ni del vertical: todos pasan al conjunto cabeza, bulón y tuerca. Los dos términos de $M_x$ se suman (el signo de $F_z$ cambia entre combinaciones).'))
tx.append(paso('Flexión y tracción del bulón', al(r"F_a=\frac{T_a}{K\,d}\qquad\sigma_b=\frac{32\,M_b}{\pi\,d_3^{\,3}}+\frac{4\,(F_a+F_z)}{\pi\,d_3^{\,2}}", r"F_a=" + kN(F_A), r"\sigma_b=" + fm(M_B / S3, 1) + "+" + fm((F_A + FZ) / A3, 1) + r"=\boxed{" + MPa(s_b) + r"}\le\phi F_{nt}=" + MPa(0.75 * FNT, 0)),
               'Interpretación I-G1; AISC 360-22 t.J3.2; Shigley ec. (8-27); C-6, C-11', 'Sección del fondo de la rosca; el apriete de las tuercas y $F_z$ traccionan el bulón.'))
tx.append(hd(8)); tx.append(paso('Flexión de la placa en y fuera de su plano', al(r"M_p=F\,\frac{a_p\,(L-a_p)}{L}\qquad M_o=F_z\,\frac{a_p\,(L-a_p)}{L}+M_y\,\frac{\max(a_p;\,L-a_p)}{L}", r"\sigma_{pl}=\frac{M_p\,c_p}{I_p}+\frac{6\,M_o}{(h_p-d_h)\,t_p^{\,2}}", r"M_p=" + fm(M_PL / 1e3, 0) + r"\,\mathrm{N\,m}\qquad I_p=" + fm(I_PN / 1e3, 0) + r"\cdot10^3\,\mathrm{mm^4}\qquad c_p=" + fm(C_PN, 1) + r"\,\mathrm{mm}", r"M_o=" + fm(M_PO / 1e3, 0) + r"\,\mathrm{N\,m}", r"\sigma_{pl}=" + fm(s_pli, 1) + "+" + fm(s_plo, 1) + r"=\boxed{" + MPa(s_pl) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11 y H2; C-12', r'Sección neta en el agujero ($I_p$, $c_p$: inercia y fibra más alejada de la sección neta). El tiro flexiona la placa en su plano; $F_z$ y $M_y$, fuera de él.'))
tx.append(hd(9)); tx.append(paso('Torsión de la placa', al(r"T_p=\left[F\,\left(\frac{t_p}{2}+e_b\right)+F_z\,(y_b-y_l)\right]\frac{L-a_p}{L}\\ \alpha_p=\frac{1}{3+1{,}8/(b_f/t_p)}\qquad\tau_{pl}=\frac{T_p}{\alpha_p\,b_f\,t_p^{\,2}}+\frac{F\,(L-a_p)/L}{(h_p-d_h)\,t_p}", r"T_p=" + fm(T_PL / 1e3, 0) + r"\,\mathrm{N\,m}\qquad\alpha_p=" + fm(AL_PL, 3), r"\tau_{pl}=\boxed{" + MPa(t_pl) + r"}\le\phi\,0{,}6\,F_y=" + MPa(0.54 * FY, 0)),
               'AISC 360-22 H3.3(b); Shigley ec. (3-40); C-12', r'El momento $M_x$ del bulón tuerce la placa; la parte del tramo corto, toda en la franja mayor junto al agujero, de ancho $b_f=' + fm(B_ST, 1) + r'$\,mm (lado seguro).'))
tx.append(hd(10)); tx.append(paso('Aplastamiento y desgarro del agujero de la placa', al(r"\phi R_n=\phi\,\min(1{,}2\,l_{c,p}\,t_p\,F_u;\ 2{,}4\,d\,t_p\,F_u)", r"\phi R_n=0{,}75\cdot\min(" + fm(1.2 * LC_P * TP * FU / 1e3, 0) + r";\ " + fm(2.4 * D * TP * FU / 1e3, 0) + r")\,\mathrm{kN}=\boxed{" + kN(R_PA) + r"}\ge F=" + kN(F)),
               'AISC 360-22 J3.11a(1), (J3-6a) y (J3-6b)', r'El tiro sube el bulón contra el borde superior del agujero; $l_{c,p}$: distancia libre del agujero al borde superior de la placa.'))
tx.append(hd(11)); tx.append(paso('Fuerzas en la planchuela del lado corto', al(r"V_s=F\,\frac{L-a_p}{L}\qquad N_s=F_z\,\frac{L-a_p}{L}+\frac{M_y}{L}\qquad M_s=V_s\left(p_k-\frac{t_p}{2}\right)+T_p", r"V_s=" + kN(V_S) + r"\qquad N_s=" + kN(N_S) + r"\qquad M_s=" + fm(M_S / 1e3, 0) + r"\,\mathrm{N\,m}"),
               'Criterios C-8 y C-12', r'$V_s$ baja paralelo a los filetes; $N_s$ es normal al diafragma; $M_s$ tracciona los filetes arriba y los comprime abajo.'))
tx.append(paso('Tensión en la garganta de los filetes de la planchuela al diafragma', al(r"f_w=\sqrt{\left(\frac{V_s}{2\cdot0{,}707\,z\,l_w}\right)^2+\left(\frac{N_s}{2\cdot0{,}707\,z\,l_w}+\frac{6\,M_s}{2\cdot0{,}707\,z\,l_w^{\,2}}\right)^2}", r"f_w=\sqrt{" + fm(f_v1, 1) + r"^2+" + fm(f_n1, 1) + r"^2}=\boxed{" + MPa(f_w) + r"}\le\phi\,0{,}6\,F_{EXX}=" + MPa(R_W, 0)),
               'AISC 360-22 J2.4 (J2-4), t.J2.5; C-8', 'Dos filetes verticales por planchuela, sin el aumento por dirección de la carga.'))
tx.append(hd(12)); tx.append(paso('Tensión en la garganta de los filetes de la placa', al(r"I_w=2\cdot0{,}707\,z\left(\frac{h_p^{\,3}}{12}+h_p\,\frac{t_p^{\,2}}{4}\right)", r"f_{w2}=\sqrt{\left(\frac{V_s}{2\cdot0{,}707\,z\,h_p}+\frac{T_p\,t_p/2}{I_w}\right)^2+\left(\frac{N_s}{2\cdot0{,}707\,z\,h_p}+\frac{T_p\,h_p/2}{I_w}\right)^2}", r"f_{w2}=\boxed{" + MPa(f_w2) + r"}\le\phi\,0{,}6\,F_{EXX}=" + MPa(R_W, 0)),
               'AISC 360-22 J2.4 (J2-4), t.J2.5; C-8', r'La placa va en T entre las planchuelas, con un filete en cada cara. Reparto elástico polar del par $T_p$, en el punto más alejado.'))
tx.append(hd(13)); tx.append(paso('Corte del diafragma junto al filete', al(r"f_v=\frac{V_s}{2\cdot0{,}707\,z\,l_w}\qquad\tau_t=\frac{0{,}707\,z\,f_v}{t_t}", r"\tau_t=\frac{" + fm(AW, 2) + r"\cdot" + fm(f_v1, 1) + "}{" + fm(T_W, 1) + r"}=\boxed{" + MPa(q_w / T_W) + r"}\le\min(1{,}0\cdot0{,}6\,F_{y,t};\ 0{,}75\cdot0{,}6\,F_{u,t})=" + MPa(R_MB / T_W, 0)),
               'AISC 360-22 J4.2 (J4-3) y (J4-4); Supuesto S-054', 'Corte del metal base del diafragma a lo largo del filete; la componente normal se verifica como flexión local.'))
tx.append(hd(14)); tx.append(paso('Flexión local del diafragma bajo el filete interior', al(r"q_n=0{,}707\,z\left(\frac{N_s}{2\cdot0{,}707\,z\,l_w}+\frac{6\,M_s}{2\cdot0{,}707\,z\,l_w^{\,2}}\right)\qquad\sigma_t=\frac{6\,q_n\,e_t}{t_t^{\,2}}", r"q_n=" + fm(q_n, 0) + r"\,\mathrm{N/mm}\qquad\sigma_t=\boxed{" + MPa(s_t) + r"}\le\phi F_{y,t}=" + MPa(0.9 * FY_T, 0)),
               'AISC 360-22 F11; C-14', r'El filete interior cae $e_t$ fuera de la cara del alma: el diafragma trabaja como voladizo desde el alma.'))
tx.append(hd(15)); tx.append(paso('Torsión y corte de la planchuela', al(r"\alpha_k=\frac{1}{3+1{,}8/(h_p/b_k)}\qquad\tau_k=\frac{T_p}{\alpha_k\,h_p\,b_k^{\,2}}+\frac{V_s}{h_p\,b_k}", r"\tau_k=\boxed{" + MPa(t_pk) + r"}\le\phi\,0{,}6\,F_y=" + MPa(0.54 * FY, 0)),
               'AISC 360-22 H3.3(b) y G; Shigley ec. (3-40)', r'La planchuela es un voladizo de $p_k$ desde el diafragma: recibe la torsión $T_p$ de la placa y el corte $V_s$.'))
tx.append(hd(16)); tx.append(paso('Axil y flexión de la planchuela', al(r"\sigma_k=\frac{N_s}{h_p\,b_k}+\frac{6\,V_s\,p_k}{b_k\,h_p^{\,2}}+\frac{6\,M_y\,(L-a_p)/L}{h_p\,b_k^{\,2}}", r"\sigma_k=\boxed{" + MPa(s_pk) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 D2, F11 y H2', r'Sección en el arranque, junto al diafragma.'))
tx.append(r"""\section{Detalle y piezas}
\begin{itemize}\itemsep0pt
\item Cuatro garras, una en cada extremo de testera.
\item C: chapa de 1″ F-24 de """ + fm(2 * XO, 0) + r""" $\times$ """ + fm(YT - YB, 0) + r"""\,mm, cortada en una pieza, con una ranura horizontal de """ + fm(WS, 0) + r""" $\times$ """ + fm(LSL, 0) + r"""\,mm al centro del puente.
\item Placa: chapa de ¾″ F-24 de """ + fm(BP, 0) + r""" $\times$ """ + fm(HP, 0) + r"""\,mm (de eje a eje de las planchuelas) con un agujero de """ + fm(DH, 0) + r"""\,mm en el eje del riel, a """ + fm(YH - Y_P, 0) + r"""\,mm de su borde inferior; el borde inferior a """ + fm(Y_P, 0) + r"""\,mm sobre el riel.
\item Dos planchuelas de 2½″ $\times$ 1″ $\times$ """ + fm(HP, 0) + r"""\,mm F-24, verticales, soldadas al frente de la testera sobre cada alma, con su borde exterior a """ + fm(EK, 0) + r"""\,mm de la cara exterior del alma, con filete de """ + fm(ZW, 0) + r"""\,mm en los dos lados. Las planchuelas y la placa arrancan """ + fm(Y_P, 0) + r"""\,mm sobre el riel, a la altura del ala inferior. La placa va en T entre las caras interiores de las planchuelas, a ras de su frente, con filete del mismo cateto en sus dos caras. El hueco entre planchuelas queda abierto arriba y abajo para la llave de la tuerca trasera.
\item Bulón M30 $\times$ """ + fm(LB, 0) + r""" clase 10.9 de rosca total (ISO 4017) y dos tuercas M30 clase 10 (ISO 4032), una a cada lado de la placa, apretadas con """ + fm(T_A, 0) + r"""\,N\,m. La punta sale """ + fm(SAL, 1) + r"""\,mm de la tuerca trasera y queda a """ + fm(PK - TP - TN - SAL, 1) + r"""\,mm de la testera: la testera no se agujerea.
\item Montaje, en este orden: (1) se pasa el bulón por la ranura de la C; (2) se pone una laina de 2\,mm contra la C y se enrosca la tuerca delantera hasta apretar la C y la laina contra la cabeza; (3) se pasa la punta por la placa, hasta que la tuerca delantera apoye en ella, y se pone la tuerca trasera; (4) con llaves fijas se sostienen la cabeza y la tuerca delantera y se aprieta la tuerca trasera con """ + fm(T_A, 0) + r"""\,N\,m (llave fija de """ + fm(SW, 0) + r"""\,mm o pie de cuervo, desde arriba o abajo del hueco entre planchuelas); (5) se retira la laina. Queda 1\,mm de luz a cada lado y la C se corre """ + fm(E_S, 0) + r"""\,mm a cada lado.
\item Mudanza: se aflojan las tuercas, se saca el bulón y la testera se levanta con grúa. La C queda sobre el riel y sale por su punta al desarmar la vía.
\item El conjunto sobresale """ + fm(X1 + KH, 0) + r"""\,mm del frente de la testera.
\item Holgura vertical del fondo del labio al acuerdo alma--patín del riel: """ + fm(J_PIE, 1) + r"""\,mm (CAD).
\end{itemize}

\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item S-052 (Supuesto): medidas de la C, de la placa y de las planchuelas, a confirmar en el CAD; medidas comerciales del bulón y de las tuercas y par de apriete (Proveedor).
\item S-053 (Supuesto): posición lateral del riel respecto de la testera (131 / 181\,mm al eje), tomada del CAD.
\item S-054 (Supuesto): chapa de la testera F-24 (Proveedor).
\item S-059 (Supuesto): soldaduras del diafragma a las almas de la testera capaces de llevar las fuerzas de la garra (Fabricante).
\item S-058 (Supuesto): geometría de la rosca M30 (fondo de rosca) y medidas de la cabeza y la tuerca, de fuente secundaria.
\item I-G3 (Interpretación): bulón ISO 4017 clase 10.9 con las resistencias del Group 150 de la tabla J3.2 (equivalente métrico de ASTM F3125 A490M).
\item I-G1 (Interpretación): flexión del bulón limitada a $\phi F_{nt}$ de la tabla J3.2 con $\phi=0{,}75$; AISC F11 trata redondos de acero estructural, no bulones.
\item I-G2 (Interpretación): ranura larga normal a la carga (J3.3(f)) con medidas fuera de la tabla J3.3M; se verifica con J3.11 usando el diámetro del bulón.
\item Paso de la C sobre las grampas y juntas del riel: a comprobar con el CAD de la vía. Los tacos del tope de fin de vía apoyan en la testera de 140 a 200\,mm sobre el riel, 9\,mm por encima de la placa; el taco de 3″ deja 12,7\,mm entre las planchuelas y el poste del tope (Decisión interna D-TR59).
\item Arrancamiento del riel y de los durmientes con el tiro de la garra: fuera de esta memoria (memoria de la vía).
\end{itemize}
""")
porta = portada([(c[0], u) for c, u in zip(CH, U)], GOB, [('Rige', 'ISO 5049-1:1994: cargas'), ('Resistencias', 'AISC 360-22 (LRFD)')],
                'memorias/garra-puente/rev-0/calc.py', 'S-052, S-053, S-054, S-058, S-059; I-G1, I-G2 e I-G3; paso por las grampas.')
vals = dict(titulo='Garra antivuelco del puente', subtitulo='Scrapper · chapa 1″ en C sobre la cabeza del riel A75, colgada de un bulón M30',
            titulo_corto='Garra antivuelco del puente', rev='0', fecha='21 de diciembre de 2026')
rc, err, ovf = documento(HERE, 'memoria-garra-puente', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf, [(c[0][:14], round(u, 2)) for c, u in zip(CH, U)])
