"""Memoria de la garra antivuelco del puente contra el riel A75 (D-TR56, D-TR57): una chapa de ¾" cortada en C que abraza la cabeza
del riel. Cuelga de un bulón M24 10.9 de rosca total, paralelo al riel, que atraviesa una placa F-24 y queda trabado con una tuerca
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
for a, b in (("T, BS, A, HL, JG, HB = 25.4, 30.0, 12.0, 16.0, 2.5, 60.0", "T, BS, A, HL, JG, HB = 19.05, 40.0, 12.0, 16.0, 2.5, 100.0"),  # C de ¾", pierna 40, puente 100
             ("Y_LIP, Y_BR, D, DH = -43.0, 10.0, 20.0, 22.0", "Y_LIP, Y_BR, D, DH = -43.0, 10.0, 24.0, 26.0"),                          # bulón M24
             ("json.dump(res, open(HERE / 'res.json', 'w'), indent=1)", ""), ("assert all(v < 1", "assert all(v < 9")):
    assert SRC.count(a) == 1; SRC = SRC.replace(a, b)       # el registro de la comparación (res.json) no se toca
exec(SRC, V)                                                # geometría de la C, tiro, empuje y tensiones del labio y la pierna
g = lambda k: V[k]
C = g('C')
RY, POS, NUDO, LC = min((r[1], p, n, lc) for p, d in C.items() for n, R in d['R'].items() for lc, r in R.items())
F, H = g('F'), g('H'); assert abs(F + RY * 1e3) < 1e-6
N_LEV = sorted({lc for d in C.values() for R in d['R'].values() for lc, r in R.items() if r[1] < 0}, key=int)
T, BS, A, HL, HB, ZS, XT, XI, D, DH, K, B3, H2, H3, JG = (g(k) for k in ('T', 'BS', 'A', 'HL', 'HB', 'ZS', 'XT', 'XI', 'D', 'DH', 'K', 'B3', 'H2', 'H3', 'JG'))
FY, FU, FNT, FNV, FEXX, Ab, Sb, S_net, M0 = (g(k) for k in ('FY', 'FU', 'FNT', 'FNV', 'FEXX', 'Ab', 'Sb', 'S_net', 'M0'))
s_lab = g('s_lab') + H / (T * HL)                           # flexión del labio más el axil del empuje
s_pie = g('s_pie')
M_P = F * (A + BS / 2) + H * ZS
# ---------------- fijación a la testera (STEP "Testera Puente + Via + Durmiente", 15 dic 2026; y desde el tope del riel, z desde su eje)
Z_WI, Z_WO, T_W = 131.0, 181.0, 15.9          # caras exteriores de las almas; espesor de almas, alas y tapa
Y_W, Y_F = 6.0, 20.0                          # borde inferior de las almas y cara inferior del ala inferior
TP, HP, Y_P = 19.05, 110.0, 10.0              # placa PL ¾" F-24: espesor, alto, borde inferior; ancho = entre caras exteriores de las almas
BP = Z_WI + Z_WO
PK, BK = 31.75, 25.4                          # planchuelas 1¼" × 1": profundidad (separación placa-testera) y ancho, sobre cada alma
FL_R = 12.5                                   # juego lateral de la rueda a cada lado: garganta 100 sobre cabeza 75 (Decisión interna D-03; Norma DIN 536-1)
FL = 15.0                                     # flotación lateral de la C a cada lado
WS, LSL = DH, D + 2 * FL + 2.0                # ranura del puente de la C: alto y largo
TN, KH, SW, GP, LB = 21.5, 15.0, 36.0, 1.0, 90.0   # tuerca M24 (alto), cabeza (alto), entrecaras, luz a cada lado de la C, largo del bulón
P_R, D2, D3 = 3.0, 22.051, 20.319
SAL = LB - (GP + T + GP + TN + TP + TN)       # punta del bulón fuera de la tuerca trasera
ZW = 6.0; LW = HP                             # filetes verticales de cada planchuela: cateto y largo
FZ = C[POS]['R'][NUDO][LC][2] * 1e3          # reacción a lo largo del riel en el mismo apoyo y combinación
FY_T, FU_T = 235.0, 340.0                     # chapa de la testera, F-24 e <= 16 (Supuesto S-054)
T_A, K_T = 100.0, 0.2                         # par de apriete de las tuercas (N m); coeficiente de par
Y_PIE = -64.1                                 # acuerdo alma-patín del A75 a 25,5 del eje (CAD), C corrida contra el alma
YH = g('Y_BR') + HB / 2
E_S = (LSL - D) / 2                                                    # recorrido del bulón en la ranura, a cada lado
assert HP + Y_P - YH >= 26 and YH - Y_P >= 26 and E_S >= FL_R + JG     # bordes del agujero; la flotación cubre el juego de la rueda
assert SAL >= 2 * P_R and PK >= TN + SAL + 2                           # RCSC §2.3.2: 2 hilos fuera de la tuerca; la punta no toca la testera
# ---------------- C
S_N2 = T * (HB**3 - WS**3) / (6 * HB)
M0E = M0 + F * E_S; s_pu_in = M0E / S_N2                               # bulón en el extremo de la ranura, del lado opuesto al labio cargado
M_Z = FZ * (YH - g('Y_LIP')); M_ZY = FZ * XI                           # F_z en la punta del labio: momento fuera del plano y giro alrededor del eje vertical
R_Z = (M_Z + M_ZY) / SW                                                # cupla de contacto de la C contra la cabeza y la tuerca (palanca = entrecaras)
s_pu_out = M_Z / ((2 * (XI + BS) - LSL) * T**2 / 6)                    # sección neta de la C a la altura de la ranura, fuera del plano
s_pu = s_pu_in + s_pu_out
L_C = (HB - WS) / 2
S_LIG = T * L_C**2 / 6; s_lig_in = F * LSL / 4 / S_LIG + M0 / S_N2     # ligamento sobre la ranura: bulón al centro, tramo simple
s_lig_out = (R_Z + FZ) * LSL / 4 / (L_C * T**2 / 6)                   # la tuerca o la cabeza apoyan sobre el ligamento (fuera del plano)
s_lig = s_lig_in + s_lig_out
s_zp = 6 * FZ * ZS / (BS * T**2); s_pie2 = s_pie + s_zp                # la fuerza a lo largo del riel flexa la pierna en su eje débil
J_PIE = (g('Y_LIP') - HL - Y_PIE)                                      # holgura vertical del fondo del labio al acuerdo del patín
R_AP = 0.75 * min(2.0 * D * T * FU, 1.0 * L_C * T * FU)                # ranura larga normal a la fuerza (J3-6e, J3-6f)
# ---------------- bulón
F_A = T_A * 1e3 / (K_T * D)                                            # tracción del bulón por el apriete de las tuercas
f_v = F / Ab
EB = TN + GP + T / 2; M_B = F * EB; S3 = math.pi * D3**3 / 32; A3 = math.pi * D3**2 / 4
s_b = M_B / S3 + (F_A + FZ + R_Z) / A3                                 # voladizo desde la cara de la placa; sección de fondo de rosca
# ---------------- placa entre planchuelas (viga simplemente apoyada en los ejes de las planchuelas)
LP = BP - BK; AP = Z_WI - BK / 2; BPB = LP - AP                        # luz y distancias del bulón a cada apoyo
M_PL = F * AP * BPB / LP; s_pl = M_PL / (TP * HP**2 / 6)               # flexión en el plano de la placa, bajo el bulón
EP = TP / 2 + EB; T_PL = F * EP * BPB / LP                             # torsión de la placa en el tramo corto (cupla F·e)
AL_T = 1 / 3 - 0.21 * TP / HP * (1 - (TP / HP)**4 / 12)                # Roark t.10.1 caso 4: rectángulo, tau = T / (alpha b t^2)
t_pl = T_PL / (AL_T * HP * TP**2)
# ---------------- filetes de la planchuela más cargada a la testera y de la placa a la planchuela
F_S = F * BPB / LP                                                     # parte del tiro que va a la planchuela del lado corto
EW = PK + TP + EB; AW = 0.707 * ZW
f_w = math.hypot(F_S / (2 * AW * LW), F_S * EW / (2 * AW * LW**2 / 6))
R_W = 0.75 * 0.6 * FEXX
q_w = f_w * AW; R_MB = min(1.0 * 0.6 * FY_T, 0.75 * 0.6 * FU_T) * T_W   # metal base de la tapa sobre el alma, por mm de cordón (J4-3, J4-4)
CH = [('Labio de la C, flexión y axil (AISC F11 y H2)', s_lab, 0.9 * FY, FY),
      ('Pierna de la C, tracción y flexión en dos ejes (AISC D2, F11 y H2)', s_pie2, 0.9 * FY, FY),
      ('Puente de la C en la ranura, flexión en y fuera del plano (AISC F11 y H2)', s_pu, 0.9 * FY, FY),
      ('Ligamento sobre la ranura, flexión en y fuera del plano (AISC F11 y H2)', s_lig, 0.9 * FY, FY),
      ('Puente de la C, aplastamiento y desgarro en la ranura (AISC J3.11)', F / (D * T), R_AP / (D * T), R_AP / 0.75 / (D * T)),
      ('Bulón M24, corte simple (AISC J3.7)', f_v, 0.75 * FNV, FNV),
      ('Bulón M24, flexión y tracción (Interpretación I-G1)', s_b, 0.75 * FNT, FNT),
      ('Placa entre planchuelas, flexión (AISC F11)', s_pl, 0.9 * FY, FY),
      ('Placa entre planchuelas, torsión (AISC H3.3)', t_pl, 0.9 * 0.6 * FY, 0.6 * FY),
      ('Filetes de la planchuela a la testera (AISC J2.4)', f_w, R_W, 0.6 * FEXX),
      ('Tapa de la testera sobre el alma, junto al filete (AISC J4.2)', q_w / T_W, R_MB / T_W, 0.6 * FY_T)]
U = [d / c for _, d, c, _ in CH]; GOB = max(range(len(CH)), key=lambda i: U[i]); assert max(U) < 1 and J_PIE > 4
MPa = lambda x, d=1: fm(x, d) + r"\,\mathrm{MPa}"
MPt = lambda x, d=1: "$" + MPa(x, d) + "$"
kN = lambda x: fm(x / 1e3, 2) + r"\,\mathrm{kN}"
COMB = f"{POS[:-3]}, LC {LC}"
fil = "".join(("\\textbf{" + n + "}" if i == GOB else n) + " & " + MPt(d) + " & " + MPt(cp, 0) + " & "
              + (("\\textbf{" + fm(U[i], 2) + "}") if i == GOB else fm(U[i], 2)) + " & " + fm(d / rn, 2) + " & \\okbox\\\\\n"
              for i, (n, d, cp, rn) in enumerate(CH))
# ---------------- esquema: vista de frente (desde la punta del riel) y corte por el eje del riel
XO, YB, YT, YL, YBR = XI + BS, g('Y_LIP') - HL, g('Y_BR') + HB, g('Y_LIP'), g('Y_BR')
cp_ = f"({-XO},{YT}) -- ({XO},{YT}) -- ({XO},{YB}) -- ({XT},{YB}) -- ({XT},{YL}) -- ({XI},{YL}) -- ({XI},{YBR}) -- ({-XI},{YBR}) -- ({-XI},{YL}) -- ({-XT},{YL}) -- ({-XT},{YB}) -- ({-XO},{YB}) -- cycle"
co = lambda a, b, t, pos='below': rf"\draw[stealth-stealth] {a} -- node[{pos},inner sep=1.5pt] {{{t}}} {b};"
YC = 170.0
FR = (rf"\fill[gray!15] ({-Z_WI},{Y_W}) rectangle ({-Z_WI + T_W},{YC}); \fill[gray!15] ({Z_WO - T_W},{Y_W}) rectangle ({Z_WO},{YC}); \fill[gray!15] ({-Z_WI + T_W},{Y_F}) rectangle ({Z_WO - T_W},{YC});"
      rf"\draw ({-Z_WI},{YC}) -- ({-Z_WI},{Y_W}) -- ({-Z_WI + T_W},{Y_W}) -- ({-Z_WI + T_W},{Y_F}) -- ({Z_WO - T_W},{Y_F}) -- ({Z_WO - T_W},{Y_W}) -- ({Z_WO},{Y_W}) -- ({Z_WO},{YC});"
      rf"\node[anchor=north] at ({(Z_WO - Z_WI) / 2},{YC - 4}) {{frente de la testera}};"
      + g('RIEL') +
      rf"\fill[orange!35] ({-Z_WI},{Y_P}) rectangle ({Z_WO},{Y_P + HP}); \draw ({-Z_WI},{Y_P}) rectangle ({Z_WO},{Y_P + HP}); \node at ({Z_WO - 50},{Y_P + HP - 10}) {{placa ¾''}};"
      rf"\draw[dashed] ({-Z_WI + BK},{Y_P}) -- ({-Z_WI + BK},{Y_P + HP}) ({Z_WO - BK},{Y_P}) -- ({Z_WO - BK},{Y_P + HP});"
      rf"\fill[green!35!gray!45,fill opacity=.85] {cp_}; \draw[thick] {cp_}; \node[anchor=east] at ({-XO - 3},{YB + 12}) {{C, PL ¾''}};"
      rf"\draw[fill=white] ({-(LSL - WS) / 2},{YH - WS / 2}) -- ({(LSL - WS) / 2},{YH - WS / 2}) arc(-90:90:{WS / 2}) -- ({-(LSL - WS) / 2},{YH + WS / 2}) arc(90:270:{WS / 2}) -- cycle;"
      rf"\draw[fill=black!70] (0,{YH}) +(0:{SW / 2 / math.cos(math.pi / 6):.2f}) \foreach \a in {{60,120,...,300}} {{ -- +(\a:{SW / 2 / math.cos(math.pi / 6):.2f}) }} -- cycle;"
      rf"\draw[dash dot,gray] (0,{YC}) -- (0,-90);"
      + co(f"({-XO},{YB - 8})", f"({XO},{YB - 8})", f"{2 * XO:.0f}") + co(f"({-XT},{YB - 24})", f"({XT},{YB - 24})", f"{2 * XT:.0f}")
      + co(f"({XO + 8},{YB})", f"({XO + 8},{YT})", f"{YT - YB:.0f}", 'right')
      + co(f"({-Z_WI},{YC + 8})", f"(0,{YC + 8})", f"{Z_WI:.0f}", 'above') + co(f"(0,{YC + 8})", f"({Z_WO},{YC + 8})", f"{Z_WO:.0f}", 'above')
      + co(f"({-Z_WI - 10},0)", f"({-Z_WI - 10},{Y_P})", f"{Y_P:.0f}", 'left') + co(f"({-Z_WI - 10},{Y_P})", f"({-Z_WI - 10},{Y_P + HP})", f"{HP:.0f}", 'left')
      + co(f"({-Z_WI},{Y_P - 8})", f"({-Z_WI + BK},{Y_P - 8})", f"{BK:.0f}"))
X0 = PK + TP; X1 = X0 + TN + GP + T + GP
LA = (rf"\fill[gray!25] (-60,-85) rectangle ({X1 + KH + 20},0); \draw (-60,0) -- ({X1 + KH + 20},0); \node[anchor=west] at ({X1 + KH + 24},-60) {{riel A75}};"
      rf"\fill[gray!15] (-60,{Y_F}) rectangle (0,{Y_F + T_W}); \fill[gray!15] ({-T_W},{Y_F + T_W}) rectangle (0,{YC}); \draw (-60,{Y_F}) -- (0,{Y_F}) -- (0,{YC}); \draw (-60,{Y_F + T_W}) -- ({-T_W},{Y_F + T_W}) -- ({-T_W},{YC}); \node[anchor=east] at ({-T_W - 4},{YC - 12}) {{testera}};"
      rf"\draw[dashed] (0,{Y_P}) rectangle ({PK},{Y_P + HP}); \node[anchor=east,align=right] at ({-T_W - 4},{Y_P + 40}) {{planchuela\\(atrás)}}; \draw ({-T_W - 3},{Y_P + 40}) -- ({PK / 2},{Y_P + 50});"
      rf"\fill[orange!35] ({PK},{Y_P}) rectangle ({X0},{Y_P + HP}); \draw ({PK},{Y_P}) rectangle ({X0},{Y_P + HP});"
      rf"\fill[green!35!gray!45] ({X1 - GP - T},{YB}) rectangle ({X1 - GP},{YT}); \draw[thick] ({X1 - GP - T},{YB}) rectangle ({X1 - GP},{YT});"
      rf"\fill[black!70] ({PK - TN - SAL + TN},{YH - D / 2}) rectangle ({X1},{YH + D / 2}); \fill[black!70] ({X1},{YH - SW / 2}) rectangle ({X1 + KH},{YH + SW / 2});"
      rf"\fill[black!45] ({PK - TN},{YH - SW / 2}) rectangle ({PK},{YH + SW / 2}); \fill[black!45] ({X0},{YH - SW / 2}) rectangle ({X0 + TN},{YH + SW / 2});"
      rf"\node[anchor=west] at ({X1 + KH + 4},{YH + 30}) {{M24$\times${LB:.0f} 10.9}};"
      rf"\node[anchor=west] at ({X1 + KH + 4},{YH + 6}) {{2 tuercas M24}};"
      + co(f"(0,{YB - 8})", f"({PK},{YB - 8})", fm(PK, 2)) + co(f"({PK},{Y_P + HP + 8})", f"({X0},{Y_P + HP + 8})", fm(TP, 2), 'above') + co(f"({X1 - GP - T},{YT + 8})", f"({X1 - GP},{YT + 8})", fm(T, 2), 'above')
      + co(f"(0,{YB - 26})", f"({X1 + KH},{YB - 26})", fm(X1 + KH, 0)))
FIG = r"\begin{tikzpicture}[x=0.22mm,y=0.22mm,font=\scriptsize]\begin{scope}" + FR + r"\end{scope}\begin{scope}[xshift=82mm]" + LA + r"\end{scope}\end{tikzpicture}"
tx = [r"""\section{Objeto, alcance y revisiones}
Se verifica la garra antivuelco del puente. Impide que una rueda se levante del riel A75 cuando la punta del redler queda apoyada.

La garra es una chapa cortada en C que abraza la cabeza del riel. Cuelga de un bulón paralelo al riel que atraviesa una placa y queda trabado con una tuerca a cada lado de ella. La placa se apoya en dos planchuelas soldadas al frente de la testera, sobre sus almas. La C corre suelta sobre el bulón por una ranura horizontal: así sigue el juego lateral de la rueda. En la mudanza se saca el bulón y la testera se levanta con grúa.

Fuera del alcance: la fatiga, porque la garra no trabaja en servicio (C-2).
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 21 dic 2026 & Emisión\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Rige las cargas: §3.3.2, punta apoyada con el peso completo (Decisión interna D-TR42); combinación tal como la reporta el Modelo estructural (Decisión interna D-TR31)\\
AISC 360-22 & Resistencia: D2 (tracción), F11 (flexión de chapas), H2 (suma de tensiones), H3.3 (torsión), J2.4 y tabla J2.4 (filetes), J3.3(f) y J3.11 (ranura larga normal a la carga), J3.7 y tabla J3.2 (bulón), J4.2 (metal base) (Decisión interna D-98)\\
RCSC 2020, §2.3.2 & Largo del bulón: punta fuera de la tuerca con dos hilos (Decisión interna D-TR50)\\
IRAM-IAS U 500-503 & F-24 en la C, la placa, las planchuelas y la testera\\
Shigley, 9.ª ed. & §8-8, ec. (8-27) y criterio $K=0{,}2$: tracción por par de apriete (fuente secundaria)\\
Roark, 7.ª ed. & Tabla 10.1, caso 4: torsión de una sección rectangular (fuente secundaria)\\
DIN 536-1 & Riel A75\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item C-1. Tiro de la garra: la reacción vertical negativa del apoyo en el Modelo estructural, en una sola combinación.
\item C-2. El apoyo solo se levanta en las combinaciones """ + " y ".join(N_LEV) + r""" (vuelco con la punta apoyada). En las demás queda comprimido: la garra no trabaja en servicio y no se verifica a fatiga.
\item C-3. Todo el tiro se asigna a un solo labio y a su punta. Es una envolvente: la C cuelga de un bulón y en la realidad gira hasta apoyar los dos labios, con la mitad del tiro en cada uno.
\item C-4. La cara inferior de la cabeza del riel es inclinada. El labio recibe además un empuje horizontal que lo abre, igual al tiro por la pendiente de esa cara. No se cuenta el rozamiento.
\item C-5. Flexión de chapas con el módulo elástico (lado seguro respecto de AISC F11). Tensiones normales de distinto origen se suman en la fibra más cargada (H2).
\item C-6. El bulón se calcula como voladizo desde la cara de la placa, con la C apoyada contra la cabeza y con la sección del fondo de la rosca (lado seguro). La tracción de las tuercas y la de $F_z$ se suman a la flexión.
\item C-7. Las roscas son solo las del bulón y las tuercas, de norma de producto: el barrido no se calcula (Decisión interna D-TR50).
\item C-8. Filetes de cada planchuela: solo los dos verticales, con reparto elástico del momento y sin el aumento por dirección de la carga (lado seguro). La planchuela del lado corto de la placa toma la parte mayor del tiro.
\item C-9. La reacción a lo largo del riel del mismo apoyo y combinación, $F_z$, entra entera por la punta de un labio (lado seguro). Flexiona la pierna en su eje débil y el puente fuera de su plano, y la C la devuelve contra la cabeza o la tuerca como una cupla de palanca igual a la entrecaras $s$; esa cupla tracciona el bulón y carga el ligamento fuera del plano.
\item C-10. Puente de la C: el bulón en el extremo de la ranura, del lado opuesto al labio cargado. Ligamento sobre la ranura: el bulón al centro, como tramo simplemente apoyado de largo $l_r$.
\item C-11. Las tuercas se aprietan con par controlado; la tracción que dejan en el bulón sale de $T=K\,F\,d$ con $K=0{,}2$ (bulón sin condición indicada). La C no queda apretada.
\item C-12. La placa es una viga simplemente apoyada en los ejes de las planchuelas, con el tiro en el bulón (flexión en su plano) y la cupla del tiro por su brazo hasta la C (torsión, toda en el tramo corto, lado seguro).
\end{itemize}

\section{Datos de entrada}
\begin{center}""" + FIG + r"""\\[2pt]{\footnotesize Vista desde la punta del riel y corte por el eje del riel (mm). Testera y riel: CAD. Enganche del labio bajo la cabeza: """ + fm(K / 2 - XT - JG, 0) + r""" a """ + fm(K / 2 - XT + JG, 0) + r"""\,mm. Luz mínima del labio al alma: """ + fm(XT - B3 / 2 - JG, 0) + r"""\,mm.}\end{center}

\section{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$F$ & Tiro de la garra & """ + fm(F / 1e3, 2) + r"""\,kN & Modelo estructural\\
$F_z$ & Reacción a lo largo del riel, mismo apoyo y combinación & """ + fm(FZ / 1e3, 2) + r"""\,kN & Modelo estructural\\
$H$ & Empuje que abre el labio (C-4) & """ + fm(H / 1e3, 2) + r"""\,kN & Cálculo\\
$k,\ b_3$ & A75: ancho de la cabeza y del alma & """ + fm(K, 0) + " / " + fm(B3, 0) + r"""\,mm & CAD; Norma (DIN 536-1)\\
$h_3,\ h_2$ & A75: altura de la cara inferior de la cabeza, en el borde y en el alma & """ + fm(H3, 0) + " / " + fm(H2, 1) + r"""\,mm & CAD; Norma (DIN 536-1)\\
$j_r$ & Juego lateral de la rueda a cada lado (garganta 100 sobre cabeza 75) & """ + fm(FL_R, 1) + r"""\,mm & Decisión interna D-03; Norma (DIN 536-1)\\
$t$ & Espesor de la C (¾″) & """ + fm(T, 2) + r"""\,mm & Supuesto S-052\\
$a,\ h_l$ & Labio: vuelo y alto & """ + fm(A, 0) + " / " + fm(HL, 0) + r"""\,mm & Supuesto S-052\\
$b_s$ & Ancho de la pierna & """ + fm(BS, 0) + r"""\,mm & Supuesto S-052\\
$z_s$ & Altura del labio al arranque de la pierna & """ + fm(ZS, 0) + r"""\,mm & Supuesto S-052\\
$h_b$ & Alto del puente de la C & """ + fm(HB, 0) + r"""\,mm & Supuesto S-052\\
$x_t$ & Distancia de la punta del labio al eje del riel & """ + fm(XT, 0) + r"""\,mm & Supuesto S-052\\
\bottomrule\end{tabularx}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$h_r,\ l_r$ & Ranura del puente de la C: alto y largo & """ + fm(WS, 0) + " / " + fm(LSL, 0) + r"""\,mm & Supuesto S-052\\
$e_s$ & Recorrido del bulón en la ranura a cada lado, $(l_r-d)/2\ge j_r+$ juego del labio & """ + fm(E_S, 0) + r"""\,mm & Cálculo\\
$l_c$ & Distancia libre de la ranura al borde del puente & """ + fm(L_C, 0) + r"""\,mm & Cálculo\\
$m,\ s$ & Tuerca M24: alto y entrecaras & """ + fm(TN, 1) + " / " + fm(SW, 0) + r"""\,mm & Supuesto S-052 (Proveedor)\\
$T_a,\ K$ & Par de apriete de las tuercas y coeficiente de par & """ + fm(T_A, 0) + " N m / " + fm(K_T, 1) + r""" & Supuesto S-052; Shigley ec. (8-27)\\
$d,\ d_3,\ p$ & Bulón M24: diámetro nominal, de fondo de rosca y paso & """ + fm(D, 0) + " / " + fm(D3, 2) + " / " + fm(P_R, 1) + r"""\,mm & Supuesto S-058 (perfil métrico, fuente secundaria)\\
$e_b$ & Brazo del tiro sobre el bulón: de la cara de la placa al plano medio de la C, $m+1+t/2$ & """ + fm(EB, 1) + r"""\,mm & Cálculo (C-6)\\
$t_p,\ h_p,\ b_p$ & Placa: espesor (¾″), alto y ancho (entre caras exteriores de las almas) & """ + fm(TP, 2) + " / " + fm(HP, 0) + " / " + fm(BP, 0) + r"""\,mm & Supuesto S-052; CAD\\
$p_k,\ b_k$ & Planchuelas: profundidad (1¼″) y ancho (1″), una sobre cada alma & """ + fm(PK, 2) + " / " + fm(BK, 1) + r"""\,mm & Supuesto S-052\\
$L,\ a_p$ & Luz de la placa entre ejes de planchuelas y distancia del bulón al apoyo cercano & """ + fm(LP, 1) + " / " + fm(AP, 1) + r"""\,mm & CAD; Cálculo\\
\bottomrule\end{tabularx}\end{center}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$z,\ l_w$ & Filetes verticales de cada planchuela: cateto y largo & """ + fm(ZW, 0) + " / " + fm(LW, 0) + r"""\,mm & Supuesto S-052\\
$e_w$ & Brazo del tiro sobre los filetes de la planchuela & """ + fm(EW, 1) + r"""\,mm & Cálculo\\
$F_{y,t},\ F_{u,t}$ & Chapa de la testera, F-24 & """ + fm(FY_T, 0) + " / " + fm(FU_T, 0) + r"""\,MPa & Supuesto S-054\\
$t_t$ & Espesor de la tapa y de las almas de la testera & """ + fm(T_W, 1) + r"""\,mm & CAD\\
$F_y,\ F_u$ & F-24 de ¾″: $F_y$ para $16<e\le40$, $F_u$ para $3\le e\le100$ & """ + fm(FY, 0) + " / " + fm(FU, 0) + r"""\,MPa & Norma (IRAM-IAS U 500-503 t.1)\\
$F_{nt},\ F_{nv}$ & Bulón Group 150: tracción y corte nominales & """ + fm(FNT, 0) + " / " + fm(FNV, 0) + r"""\,MPa & Norma (AISC t.J3.2); Decisión interna D-93\\
$F_{EXX}$ & Electrodo E70 & """ + fm(FEXX, 0) + r"""\,MPa & Decisión interna D-94\\
$\phi$ & Factor de resistencia: chapas 0,90; bulón, ranura, filete y metal base 0,75 & --- & Norma (AISC)\\
\bottomrule\end{tabularx}\end{center}

\section{Resumen de verificaciones}
Todas con la combinación """ + COMB + r""", apoyo """ + NUDO + r""".
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X r r r r c@{}}\toprule
Verificación & Demanda & Capacidad & DCR & Uso sin $\phi$ & \\\midrule
""" + fil + r"""\bottomrule\end{tabularx}\end{center}

\section{Demanda}
"""]
tx.append(paso('Tiro de la garra', al(r"F=|R_Y|=\boxed{" + kN(F) + "}"), f"Modelo estructural RISA V19\\_Roz: {COMB}, apoyo {NUDO}",
               'Mayor reacción vertical negativa de los cuatro apoyos en las siete posiciones del carro (C-1).'))
tx.append(paso('Empuje que abre el labio', al(r"H=F\,\frac{h_2-h_3}{(k-b_3)/2}", "H=" + fm(F, 0) + r"\cdot\frac{" + fm(H2, 1) + "-" + fm(H3, 0) + "}{(" + fm(K, 0) + "-" + fm(B3, 0) + r")/2}=\boxed{" + kN(H) + "}"),
               'Criterio C-4', 'La cara inclinada de la cabeza empuja el labio hacia afuera.'))
tx.append(paso('Cupla de $F_z$ sobre la cabeza o la tuerca', al(r"R_z=\frac{F_z\,(y_b-y_l)+F_z\,x_i}{s}", r"R_z=\frac{" + fm(FZ, 0) + r"\cdot" + fm(YH - g('Y_LIP'), 0) + "+" + fm(FZ, 0) + r"\cdot" + fm(XI, 1) + "}{" + fm(SW, 0) + r"}=\boxed{" + kN(R_Z) + "}"),
               'Criterio C-9', r'$y_b-y_l$: altura del bulón sobre la punta del labio; $x_i$: brazo horizontal del labio al eje del bulón.'))
tx.append(r"\section{Verificaciones}" + "\n")
hd = lambda i: chequeo(CH[i][0], COMB, MPt(CH[i][1]), MPt(CH[i][2], 0), U[i])
tx.append(hd(0)); tx.append(paso('Flexión y axil del labio', al(r"\sigma_l=\frac{6\,(F\,a+H\,h_l/2)}{t\,h_l^{\,2}}+\frac{H}{t\,h_l}", r"\sigma_l=" + fm(s_lab - H / (T * HL), 1) + "+" + fm(H / (T * HL), 1) + r"=\boxed{" + MPa(s_lab) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11 y H2; C-3, C-5', 'El labio es un voladizo desde la cara de la pierna; el empuje lo flexiona y lo tracciona.'))
tx.append(hd(1)); tx.append(paso('Tracción y flexión de la pierna en dos ejes', al(r"M_s=F\,(a+b_s/2)+H\,z_s\qquad\sigma_s=\frac{F}{b_s\,t}+\frac{6\,M_s}{t\,b_s^{\,2}}+\frac{6\,F_z\,z_s}{b_s\,t^{2}}", r"M_s=" + fm(F, 0) + r"\cdot" + fm(A + BS / 2, 0) + "+" + fm(H, 0) + r"\cdot" + fm(ZS, 0) + "=" + fm(M_P / 1e3, 0) + r"\,\mathrm{N\,m}", r"\sigma_s=" + fm(s_pie, 1) + "+" + fm(s_zp, 1) + r"=\boxed{" + MPa(s_pie2) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 D2, F11 y H2 (H2-1); C-5, C-9', 'Sección en el arranque de la pierna, bajo el puente.'))
tx.append(hd(2)); tx.append(paso('Flexión del puente en la ranura', al(r"M_0=F\,(x_t+e_s)+H\,(z_s+h_b/2)\qquad S_n=\frac{t\,(h_b^{\,3}-h_r^{\,3})}{6\,h_b}\qquad \sigma_p=\frac{M_0}{S_n}+\frac{F_z\,(y_b-y_l)}{(2x_o-l_r)\,t^2/6}", r"M_0=" + fm(M0E / 1e3, 0) + r"\,\mathrm{N\,m}\qquad S_n=" + fm(S_N2, 0) + r"\,\mathrm{mm^3}", r"\sigma_p=" + fm(s_pu_in, 1) + "+" + fm(s_pu_out, 1) + r"=\boxed{" + MPa(s_pu) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11 y H2; C-3, C-5, C-9, C-10', r'Tiro de un solo labio con el bulón corrido $e_s$ al extremo de la ranura, más la flexión fuera del plano por $F_z$ sobre la sección neta ($2x_o$: ancho de la C).'))
tx.append(hd(3)); tx.append(paso('Flexión del ligamento sobre la ranura', al(r"\sigma_g=\frac{F\,l_r/4}{t\,l_c^{\,2}/6}+\frac{M_0}{S_n}+\frac{(R_z+F_z)\,l_r/4}{l_c\,t^2/6}", r"\sigma_g=" + fm(F * LSL / 4 / S_LIG, 1) + "+" + fm(M0 / S_N2, 1) + "+" + fm(s_lig_out, 1) + r"=\boxed{" + MPa(s_lig) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11 y H2; C-9, C-10', 'El bulón apoya en el borde superior de la ranura; la tuerca o la cabeza apoyan sobre el ligamento fuera del plano.'))
tx.append(hd(4)); tx.append(paso('Aplastamiento y desgarro del puente', al(r"\phi R_n=\phi\,\min(2{,}0\,d\,t\,F_u;\ 1{,}0\,l_c\,t\,F_u)", r"\phi R_n=0{,}75\cdot\min(" + fm(2.0 * D * T * FU / 1e3, 0) + r";\ " + fm(L_C * T * FU / 1e3, 0) + r")\,\mathrm{kN}=\boxed{" + kN(R_AP) + r"}\ge F=" + kN(F)),
               'AISC 360-22 J3.3(f), J3.11a(2), (J3-6e) y (J3-6f); Interpretación I-G2', 'Ranura larga con el largo normal a la fuerza.'))
tx.append(hd(5)); tx.append(paso('Corte del bulón', al(r"f_v=\frac{F}{\pi d^2/4}", r"f_v=\frac{" + fm(F, 0) + "}{" + fm(Ab, 0) + r"}=\boxed{" + MPa(f_v) + r"}\le\phi F_{nv}=" + MPa(0.75 * FNV, 0)),
               'AISC 360-22 J3.7 (J3-1), t.J3.2, rosca en el plano de corte', 'Un plano de corte, en la cara de la tuerca delantera.'))
tx.append(hd(6)); tx.append(paso('Flexión y tracción del bulón', al(r"M_b=F\,e_b\qquad F_a=\frac{T_a}{K\,d}\qquad\sigma_b=\frac{32\,M_b}{\pi\,d_3^{\,3}}+\frac{4\,(F_a+F_z+R_z)}{\pi\,d_3^{\,2}}", r"M_b=" + fm(F, 0) + r"\cdot" + fm(EB, 1) + "=" + fm(M_B / 1e3, 0) + r"\,\mathrm{N\,m}\qquad F_a=" + kN(F_A), r"\sigma_b=" + fm(M_B / S3, 1) + "+" + fm((F_A + FZ + R_Z) / A3, 1) + r"=\boxed{" + MPa(s_b) + r"}\le\phi F_{nt}=" + MPa(0.75 * FNT, 0)),
               'Interpretación I-G1; AISC 360-22 t.J3.2; Shigley ec. (8-27); C-6, C-9, C-11', 'El bulón sale en voladizo de la placa; las tuercas y la cupla de $F_z$ lo traccionan.'))
tx.append(hd(7)); tx.append(paso('Flexión de la placa', al(r"M_p=F\,\frac{a_p\,(L-a_p)}{L}\qquad\sigma_{pl}=\frac{6\,M_p}{t_p\,h_p^{\,2}}", r"M_p=" + fm(F, 0) + r"\cdot\frac{" + fm(AP, 1) + r"\cdot" + fm(LP - AP, 1) + "}{" + fm(LP, 1) + "}=" + fm(M_PL / 1e3, 0) + r"\,\mathrm{N\,m}", r"\sigma_{pl}=\boxed{" + MPa(s_pl) + r"}\le\phi F_y=" + MPa(0.9 * FY, 0)),
               'AISC 360-22 F11; C-12', 'Flexión en el plano de la placa, bajo el bulón.'))
tx.append(hd(8)); tx.append(paso('Torsión de la placa', al(r"T_p=F\,\left(\frac{t_p}{2}+e_b\right)\frac{L-a_p}{L}\qquad\tau_{pl}=\frac{T_p}{\alpha\,h_p\,t_p^{\,2}}", r"T_p=" + fm(T_PL / 1e3, 0) + r"\,\mathrm{N\,m}\qquad\alpha=" + fm(AL_T, 3), r"\tau_{pl}=\boxed{" + MPa(t_pl) + r"}\le\phi\,0{,}6\,F_y=" + MPa(0.9 * 0.6 * FY, 0)),
               'AISC 360-22 H3.3; Roark t.10.1 caso 4; C-12', 'La cupla del tiro por su brazo hasta la C tuerce la placa; toda va al tramo corto.'))
tx.append(hd(9)); tx.append(paso('Tensión en la garganta de los filetes de la planchuela', al(r"F_s=F\,\frac{L-a_p}{L}\qquad f_w=\sqrt{\left(\frac{F_s}{2\cdot0{,}707\,z\,l_w}\right)^2+\left(\frac{6\,F_s\,e_w}{2\cdot0{,}707\,z\,l_w^{\,2}}\right)^2}", r"F_s=" + kN(F_S), r"f_w=\sqrt{" + fm(F_S / (2 * AW * LW), 1) + r"^2+" + fm(F_S * EW / (2 * AW * LW**2 / 6), 1) + r"^2}=\boxed{" + MPa(f_w) + r"}\le\phi\,0{,}6\,F_{EXX}=" + MPa(R_W, 0)),
               'AISC 360-22 J2.4 (J2-4), t.J2.5; C-8', 'El tiro baja paralelo a los filetes y los flexiona fuera del plano con el brazo hasta la C. Los filetes de la placa a la planchuela tienen el mismo cateto y menor brazo.'))
tx.append(hd(10)); tx.append(paso('Corte de la tapa junto al filete', al(r"\tau_t=\frac{0{,}707\,z\,f_w}{t_t}", r"\tau_t=\frac{" + fm(AW, 2) + r"\cdot" + fm(f_w, 1) + "}{" + fm(T_W, 1) + r"}=\boxed{" + MPa(q_w / T_W) + r"}\le\min(1{,}0\cdot0{,}6\,F_{y,t};\ 0{,}75\cdot0{,}6\,F_{u,t})=" + MPa(R_MB / T_W, 0)),
               'AISC 360-22 J4.2 (J4-3) y (J4-4); Supuesto S-054', 'La planchuela apoya sobre la tapa justo encima del alma: la fuerza baja por el alma.'))
tx.append(r"""\section{Detalle y piezas}
\begin{itemize}\itemsep0pt
\item Cuatro garras, una en cada extremo de testera.
\item C: chapa de ¾″ F-24 de """ + fm(2 * XO, 0) + r""" $\times$ """ + fm(YT - YB, 0) + r"""\,mm, cortada en una pieza, con una ranura horizontal de """ + fm(WS, 0) + r""" $\times$ """ + fm(LSL, 0) + r"""\,mm al centro del puente.
\item Placa: chapa de ¾″ F-24 de """ + fm(BP, 0) + r""" $\times$ """ + fm(HP, 0) + r"""\,mm con un agujero de """ + fm(DH, 0) + r"""\,mm en el eje del riel, a """ + fm(YH - Y_P, 0) + r"""\,mm de su borde inferior; el borde inferior a """ + fm(Y_P, 0) + r"""\,mm sobre el riel.
\item Dos planchuelas de 1¼″ $\times$ 1″ $\times$ """ + fm(HP, 0) + r"""\,mm F-24, verticales, soldadas al frente de la testera justo sobre cada alma (a ras de su cara exterior) con filete de """ + fm(ZW, 0) + r"""\,mm en los dos lados; la placa se suelda al frente de las planchuelas con el mismo filete. El hueco entre planchuelas queda abierto arriba y abajo para la llave de la tuerca trasera.
\item Bulón M24 $\times$ """ + fm(LB, 0) + r""" clase 10.9 de rosca total (ISO 4017) y dos tuercas M24 clase 10 (ISO 4032), una a cada lado de la placa, apretadas con """ + fm(T_A, 0) + r"""\,N\,m. La punta sale """ + fm(SAL, 1) + r"""\,mm de la tuerca trasera y queda a """ + fm(PK - TN - SAL, 1) + r"""\,mm de la testera: la testera no se agujerea.
\item Montaje: la C se apoya contra la cabeza del bulón y se calza una laina de 2\,mm entre la C y la tuerca delantera; se aprietan las tuercas y se retira la laina. Queda 1\,mm de luz a cada lado y la C se corre """ + fm(E_S, 0) + r"""\,mm a cada lado.
\item Mudanza: se aflojan las tuercas, se saca el bulón y la testera se levanta con grúa. La C queda sobre el riel y sale por su punta al desarmar la vía.
\item El conjunto sobresale """ + fm(X1 + KH, 0) + r"""\,mm del frente de la testera.
\item Holgura vertical del fondo del labio al acuerdo alma--patín del riel: """ + fm(J_PIE, 1) + r"""\,mm (CAD).
\end{itemize}

\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item S-052 (Supuesto): medidas de la C, de la placa y de las planchuelas, a confirmar en el CAD; medidas comerciales del bulón y de las tuercas y par de apriete (Proveedor).
\item S-053 (Supuesto): posición lateral del riel respecto de la testera (131 / 181\,mm al eje), tomada del CAD.
\item S-054 (Supuesto): chapa de la testera F-24 (Proveedor).
\item S-058 (Supuesto): geometría de la rosca M24 (fondo de rosca), de fuente secundaria.
\item I-G1 (Interpretación): flexión del bulón limitada a $\phi F_{nt}$ de la tabla J3.2 con $\phi=0{,}75$; AISC F11 trata redondos de acero estructural, no bulones.
\item I-G2 (Interpretación): ranura larga normal a la carga (J3.3(f)) con medidas fuera de la tabla J3.3M; se verifica con J3.11 usando el diámetro del bulón.
\item Control lado a lado con ISO 5049-1 y factor de seguridad limpio: falta el $\nu$ de la combinación """ + LC + r""".
\item Paso de la C por el tope de fin de vía y sobre las grampas y juntas del riel: a comprobar con el CAD de la vía.
\item Arrancamiento del riel y de los durmientes con el tiro de la garra: fuera de esta memoria (memoria de la vía).
\end{itemize}
""")
porta = portada([(c[0], u) for c, u in zip(CH, U)], GOB, [('Rige', 'ISO 5049-1:1994: cargas'), ('Resistencias', 'AISC 360-22 (LRFD)')],
                'memorias/garra-puente/rev-0/calc.py', 'S-052, S-053, S-054, S-058; I-G1 e I-G2; control ISO; paso por el tope de fin de vía y las grampas.')
vals = dict(titulo='Garra antivuelco del puente', subtitulo='Scrapper · chapa ¾″ en C sobre la cabeza del riel A75, colgada de un bulón M24',
            titulo_corto='Garra antivuelco del puente', rev='0', fecha='21 de diciembre de 2026')
rc, err, ovf = documento(HERE, 'memoria-garra-puente', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf, COMB, NUDO, [(c[0][:14], round(u, 2)) for c, u in zip(CH, U)])
