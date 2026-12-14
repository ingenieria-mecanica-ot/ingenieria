"""Memoria tope de fin de vía del puente, Rev. 2 (14 dic 2026): concepto A (D-TR13), tope abulonado a fricción sobre el patín del A75, sin agujerear el riel.
Cambios frente a la Rev. 1 (revisión independiente del 14/12, hallazgos H1–H15, y respuestas del responsable del 14/12).
Segunda revisión independiente (R2-1 a R2-16): I-7 con la menor relación σw/Rp (Fe 430), I-8 e I-9 declaradas, rango de k con la barra rígida,
  mitad traccionada del palanqueo, l_g con el hueco, Rm máx. 1200 para la tuerca, taco en voladizo, filetes calce–placa, aplastamiento J.3.10,
  bordes con láser o plasma, cabeza del bulón abajo, supuestos S-006 y S-T07–S-T09, cotas en figuras.
Cambios frente a la Rev. 1:
  F = 0,25·P de las 2 ruedas de un riel (I-2 rechazada); F-24 con IRAM-IAS U 500-503 tabla 1 (I-5 rechazada: 225 MPa para 16 < e ≤ 40);
  postes de 400 a lo largo del riel, taco bajo (centro a 135), barra y placa base de 1½″, calce de ⅜″ con contacto en su borde exterior,
  bulón a 30 de los bordes de la barra y a 60 del extremo, voladizo y palanqueo de la placa base (H1), momento local con (1−k)·Fp·c (H5),
  torsión en los filetes poste–base (H6), μ útil con la pendiente real del ala (DIN 536-1, H7), ΔN en un solo bulón (H8),
  N_a interpolada (H13), sentido de la placa en el riel (H10), figuras de corte, vista lateral con cuerpo libre y planta (H11).
Rige ISO 5049-1:1994 (§3.3.4, §3.3.7, §5.3, §6.1, §6.3; tablas 10, 12, 13, 14 y 16 leídas el 14/12).
Material: IRAM-IAS U 500-503:2012 tabla 1 (leída el 14/12). Control: CIRSOC 301-2018 J.2, J.3.4, J.3.8, J.3.9 (tablas J.3.1 y J.3.4 leídas el 14/12).
Comparación: Shigley 9.ª ed. tablas 9-2 y 9-4, ec. (3-40). Barrido de rosca: método del proyecto (memoria BPJ Rev. 1; VDI 2230 secundaria, S-T06).
Cargas: reacciones Y de RISA V19_V2 (contrapeso 35 kN), de reacciones_xyz_v19.json (memoria de motores Rev. 2), divididas por ν.
Unidades: N, mm, MPa. Uso: python3 calc.py"""
import sys, json, shutil, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE.parents[1] / '_cargas-v19'))
import memlib
memlib.PLANT = REPO / 'plantillas'
from memlib import fm, pct, estado, fila, build

# ---------------- cargas: ruedas sin ν (casos I, II y servicio)
RX = json.load(open(HERE.parents[1] / 'motores-traslacion-puente/rev-2/reacciones_xyz_v19.json'))
CASO = {**{lc: ('I', 1.5) for lc in range(8, 18)}, **{lc: ('II', 1.33) for lc in range(18, 54)}, **{lc: ('S', 1.0) for lc in (94, 95, 96)}}
RIEL = {'x+': ('N1', 'N393'), 'x−': ('N2', 'N392')}
PR = None
for pos, Rp in RX.items():
    for lc in CASO:
        rr = Rp[str(lc)]
        for riel, (a, b) in RIEL.items():
            p = (rr[a][1] + rr[b][1]) / CASO[lc][1]
            if PR is None or p > PR['P']:
                PR = dict(P=p, pos=pos, lc=lc, caso=CASO[lc][0], riel=riel)
P_III = max((Rp[str(lc)][a][1] + Rp[str(lc)][b][1]) / 1.2 for Rp in RX.values() for lc in range(54, 69) if str(lc) in Rp for a, b in RIEL.values())
MU_BLOQ = 0.25                                    # ISO 5049-1 §3.3.4
F = MU_BLOQ * PR['P'] * 1e3                       # N por tope: las 2 ruedas del riel bloqueadas (D-TR13, I-2)
NU_III, NUT_III = 1.2, 1.1                        # ISO §5.3 (caso III) y tabla 13
V_50HZ = 24.7                                     # m/min a 50 Hz (memoria de motores Rev. 2)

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
T_CAL, T_POST, T_TACO = 9.525, 31.75, 31.75   # ⅜″, 1¼″, 1¼″
L_BASE, B_BASE = 400.0, 420.0            # placa base: largo × ancho (z de −210 a 210)
H_RIEL, B_PATIN = 85.0, 200.0            # A75: h1, b1 (DIN 536-1 tabla 1)
B2, F2, F3 = 90.0, 15.4, 11.0            # A75: b2, f2, f3 (DIN 536-1 tabla 1 y figura 1)
TAN_ALA = (F2 - F3) / (B_PATIN / 2 - B2 / 2)     # pendiente de la cara superior del ala
Z_AR, Z_BUL, Z_BAR_EXT = 90.0, 120.0, 150.0      # arista interior de la barra, bulón, borde exterior de la barra
Z_CAL = (132.0, 150.0)                   # calce, soldado a la placa base; la barra apoya en su borde exterior
DZ_TOL = 2.0                             # juego del agujero (1) + corte (1)
H_ALA_AR = F3 + TAN_ALA * (B_PATIN / 2 - Z_AR)   # espesor del ala bajo la arista
X_BUL = (60.0, 340.0)                    # bulones desde el frente de la placa (lado testera)
L_BAR = 400.0
Z_POST = 170.0; L_POST = 400.0; H_POST, B_POST_TOP = 165.0, 120.0
Y_TACO = (H_RIEL + 20.0, H_RIEL + 80.0)  # taco: 20 sobre el hongo (fondo del cajón, STEP) hasta 80
Y_C = sum(Y_TACO) / 2                    # resultante del contacto, sobre la cara superior de la placa base
Z_TACO = (120.0, 220.0)
Z_PARED, T_PARED = 156.0, 15.875         # almas de la testera (STEP, S-T01)
A_FIL, A_FIL_T = 8.0, 10.0              # filetes poste–base y taco–poste
D_B, P_R, D2, D3 = 20.0, 2.5, 18.376, 16.933
D_AG = 22.0
N_BUL, FP, AS, RM_B = 4, 155e3, 245.0, 1040.0    # ISO tabla 14; Rm mín. 1040 (memoria BPJ)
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
def sum_ta(k): return k * (N_BUL * FP - dN) * (MU + MU_SUP) / NUT_III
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
# ---------------- 6) poste (1¼″ × 400): flexión, corte y torsión por la excentricidad del contacto
Z_CONT = (Z_TACO[0] + Z_PARED) / 2; E_T = Z_POST - Z_CONT
V_P = F; M_P = M_T
SIG_P = M_P / (T_POST * L_POST ** 2 / 6); TAU_P = 1.5 * V_P / (T_POST * L_POST)
TAU_T = V_P * E_T / (L_POST * T_POST ** 2) * (3 + 1.8 / (L_POST / T_POST))    # Shigley ec. (3-40)
SIG_CP = math.sqrt(SIG_P ** 2 + 3 * (TAU_P + TAU_T) ** 2); U_POST = SIG_CP / SA_III
# ---------------- 7) filetes poste–base (2 × 400): flexión, corte y torsión (H6); ISO §6.1 con tabla 10 escalada (I-7)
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
A_FIL_C = 6.0                                                                # filetes calce–placa base (2 × 400)
F_CAL = F * MU_SUP / (MU + MU_SUP)                                           # fricción de la cara superior que pasa por el calce
TAU_CAL = F_CAL / (2 * A_FIL_C / math.sqrt(2) * L_BAR); U_CAL = math.sqrt(2) * TAU_CAL / SW['corte']   # ISO §6.1: sqrt(2·τ²) contra σw
RN_APL = min(1.2 * (B_EF / 2 - D_AG / 2), 2.4 * D_B) * T_BAR * RA_MIN; U_APL = F * NU_III / (0.75 * RN_APL)   # CIRSOC J.3.10, un solo bulón
# ---------------- 10) rosca: rompe antes el bulón (I-6)
A_SN = math.pi * D_B * (P_R / 2 + (D_B - D2) * math.tan(math.radians(30))) / P_R
A_SG = math.pi * D3 * (P_R / 2 + (D2 - D3) * math.tan(math.radians(30))) / P_R
F_ROT = AS * RM_B
FU_TUERCA_MIN = AS * RM_B_MAX / (0.6 * A_SN * (M_TUERCA - P_R))
L_REQ_B = F_ROT / (0.6 * RM_B * A_SG) + P_R; U_ROSCA_B = L_REQ_B / M_TUERCA
U_ROT = (FP + dN) / F_ROT
L_BUL_MIN = LG + M_TUERCA + 2 * P_R; L_BUL = 120.0
# ---------------- 11) control CIRSOC 301 (cargas × 1,2 contra φ·Rn)
DU, TB_C, PHI_D, FEXX, PHI_W = 1.13, 178e3, 1.0, 480.0, 0.75
FU = F * NU_III
KSC = 1 - dN * NU_III / (DU * TB_C)
RSTR = PHI_D * DU * 1.0 * TB_C * K * (MU + MU_SUP) * (N_BUL - 1 + KSC)
U_CIR_DESL = FU / (RSTR * K_LO / K)                  # mismo k peor que la ISO
q_u = NU_III * math.hypot(V_P / (2 * L_POST) + TAU_WT * a_g, M_P / (2 * L_POST ** 2 / 6))
U_CIR_W = q_u / (PHI_W * 0.6 * FEXX * a_g)
# ---------------- 12) posición en el riel
X_RUEDA_FRENTE = 219.0
X_MIN_EXTREMO = 1000.0 - X_RUEDA_FRENTE - T_TACO     # cara frontal de la placa (detrás del taco) al extremo del riel
assert 170 < PR['P'] < 185 and abs(K - 0.5) < 1e-9 and min(BORDES) >= 26 and dN_P_UP < dN_P and L_BUL >= L_BUL_MIN and 0.07 < TAN_ALA < 0.09
UMAX = max(U_DESL_LO, U_NA, U_BAR, U_BAR_LO, U_BAR_V, U_BASE, U_BASE_E, U_POST, U_W, U_WT, U_CANTO, U_ALMA, U_ROSCA_B, U_ROT, U_TACO, U_CAL)
assert UMAX < 1

# ---------------- memoria
(HERE / 'marca').mkdir(exist_ok=True)
shutil.copy(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf', HERE / 'marca')
shutil.copy(REPO / 'plantillas/shigley-tikz.sty', HERE)
P_ = dict(titulo='Tope de fin de vía del puente', subtitulo='Concepto A: tope abulonado a fricción sobre el patín del riel A75 — ISO 5049-1 con cargas RISA V19\\_V2',
          titulo_corto='Tope de fin de vía del puente', rev='2', fecha='14 de diciembre de 2026', norma_base='ISO 5049-1:1994 §3.3, §5.3, §6.1 y §6.3',
          normas_compl='IRAM-IAS U 500-503; CIRSOC 301 (control); Shigley; DIN 536-1',
          origen_cargas='RISA V19\\_V2 (CP 35\\,kN): ruedas / $\\nu$',
          origen_geometria='Propuesta; testera: STEP «10.03 - Scrapper 2»; riel: DIN 536-1',
          scripts='\\texttt{calc.py}',
          objeto=('Verificar el tope de fin de vía del puente, concepto A elegido por el responsable (D-TR13): lo que detiene la testera si el puente llega al extremo del riel con los motores andando. '
                  'Se monta en cada mudanza sin agujerear el riel ni tocar la testera, que está en producción.'),
          fuera_alcance='final de carrera eléctrico y lógica del variador (control, de terceros); garra antivuelco; vía, durmientes y anclaje longitudinal del riel (memoria de la vía).',
          recomendacion=(f"Tope de chapas F-24 (placa base y barras de 1½″, postes y tacos de 1¼″, calces de ⅜″) apretado al patín del A75 con 4 bulones ISO 7412 M20×{fm(L_BUL,0)} 10.9, tuerca ISO 4775 y 2 arandelas ISO 7416, pretensados a 155\\,kN. "
                         f"Fuerza de diseño {fm(F/1e3,1)}\\,kN por tope. Uso máximo {pct(UMAX)}: verifica en todos los modos calculados. "
                         "Queda sin criterio normativo el asiento de la arista de la barra sobre el ala; se reaprieta al par después de la primera llegada al tope."))
B = {}
B['CASOS'] = [fila('Deslizamiento del tope sobre el patín', 'ISO §6.3.1: $T\\le\\sum T_a$'), fila('Tracción adicional en bulones', 'ISO §6.3.2, tabla 16'),
              fila('Barra, placa base, poste y filetes', 'ISO §5.3 y §6.1, tabla 10'), fila('Rosca', 'Rompe antes el bulón (I-6)'), fila('Contacto con la testera', 'Canto del alma')]
B['RESUMEN_PORTADA'] = [fila('Deslizamiento (ISO §6.3), peor tolerancia', pct(U_DESL_LO), estado(U_DESL_LO)), fila('Tracción adicional en el bulón', pct(U_NA), estado(U_NA)),
                        fila('Barra de mordaza, sección neta', pct(U_BAR_LO), estado(U_BAR_LO)), fila('Placa base: local + voladizo', pct(U_BASE), estado(U_BASE)),
                        fila('Filetes poste–base con torsión', pct(U_W), estado(U_W)), fila('Rosca del bulón', pct(U_ROSCA_B), estado(U_ROSCA_B))]
B['REVISIONES'] = [fila('0', '11 de diciembre de 2026', 'Primera emisión: propuesta de tope sobre el patín, con RISA V19\\_V2.'),
                   fila('1', '14 de diciembre de 2026', 'Revisión independiente del 11/12: fuerza $\\mu\\sum P$, arista, sección neta, rosca, placa base, torsión del poste, pared medida.'),
                   fila('2', P_['fecha'], 'Revisión independiente del 14/12 (H1--H15) y respuestas del responsable: concepto A (D-TR13), $F=\\mu P_{riel}$, F-24 por IRAM, postes de 400, barra y placa base de 1½″, calce de ⅜″, bordes de 30, voladizo y palanqueo de la placa, torsión en filetes, pendiente real del ala, $N_a$ interpolada, figuras. Segunda revisión independiente: I-7 a I-9, rango de $k$, taco, calce y aplastamiento, cabeza del bulón abajo, supuestos.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§3.3.4, §3.3.7, §5.3, §6.1 y tabla 10, §6.3 y tablas 12, 13, 14 y 16', 'Leída 14/12'),
                     fila('IRAM-IAS U 500-503:2012', 'Tabla 1: F-24, $R_{p}$ y $R_a$ por espesor', 'Leída 14/12'),
                     fila('CIRSOC 301-2018', 'J.2 (filete), J.3.4 y tabla J.3.4, J.3.8, J.3.9, tabla J.3.1', 'Leído 14/12'),
                     fila('Shigley, 9.ª ed. (esp.)', 'Tablas 9-2 (caso 2) y 9-4; ec. (3-40)', 'Leído 14/12'),
                     fila('DIN 536-1:1991', 'Tabla 1 y figura 1, A75: $h_1$, $b_1$, $b_2$, $f_2$, $f_3$', 'Leída 14/12'),
                     fila('Kulak, Fisher, Struik, 2.ª ed. (2001)', '§17.3 (Bouwman, fig.~17.8) y §17.5, ec.~17.5', 'Leído 14/12; control'),
                     fila('VDI 2230 (secundaria)', 'Área de corte de la rosca', 'Vía BPJ (S-T06)')]
B['INTERPRETACIONES'] = ['\\item I-1 (aprobada, D-TR13): llegada al tope con motores = bloqueo de ISO §3.3.4, caso III, $\\mu=0{,}25$; sin efecto paragolpes por §3.3.7 (' + fm(V_50HZ / 60, 2) + '\\,m/s a 50\\,Hz $<0{,}5$\\,m/s). Condición: variador $\\le60$\\,Hz.',
                         '\\item I-2 (D-TR13): una testera sola contra el tope no se considera («no debería suceder»). $F=0{,}25\\,P$ de las 2 ruedas del riel.',
                         '\\item I-3 (aprobada): en ISO §6.1 las tensiones del filete se escalan por $\\sigma_a/\\sigma_w$ de tabla 10, también la de corte.',
                         '\\item I-4 (aprobada): $\\mu=0{,}30$ de tabla 12 con las caras cepilladas y desengrasadas en cada mudanza.',
                         '\\item I-5 (rechazada; D-TR13): el F-24 lleva los valores de la IRAM-IAS U 500-503: $R_p=225\\MPa$ para $16<e\\le40$.',
                         '\\item I-6 (aprobada): siempre rompe antes el bulón que la rosca.',
                         '\\item I-7 (aprobada, D-TR14: la peor relación): la tabla 10 de ISO da $\\sigma_w$ para Fe 360 y Fe 430, no para F-24. Se toma la menor relación $\\sigma_w/R_p$ de la tabla (Fe 430, filete caso III: $153/275=' + fm(R_W, 3) + '$) por la fluencia IRAM: $\\sigma_w=' + fm(SW['trac'], 1) + '$\\,MPa. Con la relación del Fe 360 sería ' + fm(SW_ALT['trac'], 1) + '\\,MPa.',
                         '\\item I-8 (aprobada con control por Kulak, D-TR14): palanqueo de la placa base por el poste exterior: placa rígida que gira contra el borde opuesto del patín (mitad comprimida) o sobre el borde del patín (mitad traccionada). La norma no da método.',
                         '\\item I-9 (aprobada, D-TR14): $N_a$ de ISO tabla 16 (chapas macizas, §6.3.2) aplicada a un paquete con hueco bajo la barra (' + fm(H_AIRE, 1) + '\\,mm): extrapolación.']
B['TABLA_DATOS'] = [fila('Carga de las 2 ruedas de un riel', f"{fm(PR['P'],1)}\\,kN sin $\\nu$", f"RISA V19\\_V2, {PR['pos'].replace('_',' ')}, LC {PR['lc']} (caso {PR['caso']})"),
                    fila('Coeficiente de bloqueo', '$\\mu=0{,}25$', 'ISO §3.3.4'),
                    fila('Chapas F-24', f"$R_p$ 225 ($16<e\\le40$), 235 ($e\\le16$); $R_a\\ge{fm(RA_MIN,0)}$", 'IRAM-IAS U 500-503 tabla 1'),
                    fila('Bulones', f"ISO 7412 M20×{fm(L_BUL,0)} 10.9, 155\\,kN, 610\\,N·m", 'ISO tabla 14'),
                    fila('Rozamiento', f"$\\mu=0{{,}}30$; cara sobre el ala {fm(MU_SUP,3)}", 'ISO tabla 12 (I-4: extrapolado a acero de riel); H7'),
                    fila('Riel A75', f"$h_1=85$, $b_1=200$, $b_2=90$, $f_2=15{{,}}4$, $f_3=11$; pendiente del ala {fm(TAN_ALA,3)}", 'DIN 536-1 tabla 1'),
                    fila('Testera', 'almas 5/8″ en $\\pm156$; cara frontal a 219 del eje de rueda; fondo del cajón 20 sobre el hongo', 'STEP «10.03 - Scrapper 2»')]

FIG_CORTE = r"""
\begin{figure}[H]\centering
\begin{tikzpicture}[scale=0.017]
\draw[thick] (-210,-38.1) rectangle (210,0); \fill[pattern=north east lines] (-210,-38.1) rectangle (210,0);
\draw[thick] (-100,0) -- (100,0) -- (100,11) -- (45,15.4) -- (22.5,22) -- (22.5,45.5) -- (37.5,50) -- (37.5,85) -- (-37.5,85) -- (-37.5,50) -- (-22.5,45.5) -- (-22.5,22) -- (-45,15.4) -- (-100,11) -- cycle;
\foreach \s in {-1,1}{
  \draw[thick] (\s*132,0) rectangle (\s*150,9.525);
  \draw[thick,rotate around={\s*-2.17:(\s*90,11.8)}] (\s*90,11.8) rectangle (\s*150,49.9);
  \draw[dashdotted] (\s*120,-60) -- (\s*120,90);
  \draw[thick] (\s*154,0) rectangle (\s*186,165);
  \draw (\s*120,-38.1) -- (\s*120,-38.1);
}
\fill (90,11.8) circle (3); \fill (150,9.5) circle (3);
\draw[<->] (-100,-70) -- (100,-70) node[midway,below]{\scriptsize $b_1=200$};
\draw[<->] (120,-100) -- (-120,-100) node[midway,below]{\scriptsize bulones a 240};
\draw[<->] (-210,-130) -- (210,-130) node[midway,below]{\scriptsize placa base 420 × 1½″};
\draw[<->] (90,110) -- (120,110) node[midway,above]{\scriptsize 30}; \draw[<->] (120,110) -- (150,110) node[midway,above]{\scriptsize 30};
\draw[<->] (0,135) -- (90,135) node[midway,above]{\scriptsize 90};
\draw[<->] (154,190) -- (186,190) node[midway,above]{\scriptsize poste 1¼″}; \draw[<->] (0,225) -- (170,225) node[midway,above]{\scriptsize 170};
\draw[<->] (240,0) -- (240,85) node[midway,right]{\scriptsize 85};
\end{tikzpicture}
\caption{Corte transversal por un bulón [mm]. Barra de 60 × 1½″ apoyada en el ala por su arista interior ($z=90$, punto) y en el borde exterior del calce de 18 × ⅜″ ($z=132$ a 150, punto); bulón a 30 de cada borde de la barra. Postes de 1¼″ con eje en $z=170$. Riel según DIN 536-1 (ala de $f_3=11$ a $f_2=15{,}4$).}
\end{figure}
"""
FIG_LADO = r"""
\begin{figure}[H]\centering
\begin{tikzpicture}[scale=0.016]
\fill[pattern=north east lines] (0,-38.1) rectangle (400,0); \draw[thick] (0,-38.1) rectangle (400,0);
\draw[thick] (0,0) -- (400,0) -- (400,165) -- (280,165) -- cycle;
\draw[thick] (400,105) rectangle (431.75,165);
\draw[thick,fill=gray!20] (431.75,105) rectangle (520,260) node[pos=0.5]{\scriptsize testera};
\draw[dashdotted] (340,-80) -- (340,60); \draw[dashdotted] (60,-80) -- (60,60);
\draw[->,very thick] (470,135) -- (436,135) node[above right]{\scriptsize $F$};
\draw[->,thick] (340,-95) -- (340,-60) node[pos=0,below]{\scriptsize $\Delta N_x$};
\draw[<->] (60,-130) -- (340,-130) node[midway,below]{\scriptsize $b=280$};
\draw[<->] (0,-160) -- (400,-160) node[midway,below]{\scriptsize placa base y barra 400};
\draw[<->] (-30,0) -- (-30,135) node[midway,left]{\scriptsize $y_C=135$};
\draw[<->] (0,-100) -- (60,-100) node[midway,below]{\scriptsize 60};
\draw[dashed] (-10,135) -- (431,135); \draw[<->] (380,0) -- (380,165) node[midway,left]{\scriptsize 165}; \draw[<->] (280,185) -- (400,185) node[midway,above]{\scriptsize 120}; \node[right] at (452,90) {\scriptsize taco 105--165}; \draw[->,thick] (20,40) -- (20,5) node[pos=0,above]{\scriptsize $D$};
\end{tikzpicture}
\caption{Vista lateral y cuerpo libre [mm]. La testera empuja el taco con $F$ a 135 sobre la cara superior de la placa base (20 a 80 sobre el hongo del riel). El vuelco $M=F\,y_C$ tracciona el bulón del frente ($\Delta N_x=M/b$) y comprime el patín atrás; $D$ es la resultante de la mitad comprimida del pie del poste, que hace palanca sobre la placa base (I-8). La placa base va desde la cara del taco hacia el extremo del riel.}
\end{figure}
"""
FIG_PLANTA = r"""
\begin{figure}[H]\centering
\begin{tikzpicture}[scale=0.016]
\fill[gray!25] (-150,-100) rectangle (560,100);
\draw[thick] (0,-210) rectangle (400,210); \draw (-150,-100) -- (560,-100); \draw (-150,100) -- (560,100);
\draw[thick] (0,-37.5) -- (560,-37.5); \draw[thick] (0,37.5) -- (560,37.5);
\foreach \s in {-1,1}{ \draw[thick] (0,\s*90) rectangle (400,\s*150); \draw[thick] (0,\s*154) rectangle (400,\s*186); \draw[thick] (400,\s*120) rectangle (431.75,\s*220);
  \foreach \x in {60,340}{ \draw (\x,\s*120) circle (11); } }
\draw[<->] (0,-250) -- (60,-250) node[midway,below]{\scriptsize 60}; \draw[<->] (60,-250) -- (340,-250) node[midway,below]{\scriptsize 280}; \draw[<->] (340,-250) -- (400,-250) node[midway,below]{\scriptsize 60};
\draw[<->] (-40,-120) -- (-40,120); \node[fill=white,inner sep=1pt] at (-75,160) {\scriptsize 240}; \draw[dashed] (0,156) -- (560,156); \draw[dashed] (0,-156) -- (560,-156);
\node at (-100,0) {\scriptsize \rotatebox{90}{extremo del riel}}; \node at (520,0) {\scriptsize \rotatebox{90}{hacia el puente}};
\end{tikzpicture}
\caption{Planta [mm]. Placa base 400 × 420, barras 400 × 60 sobre el patín (gris), postes de 400 en $z=\pm170$ y tacos de 100 contra las almas de la testera ($z=\pm156$). La cara del taco va a $\ge""" + fm(X_MIN_EXTREMO + T_TACO, 0) + r"""$ del extremo del riel; la placa ocupa de """ + fm(X_MIN_EXTREMO, 0) + r""" a """ + fm(X_MIN_EXTREMO - L_BASE, 0) + r"""\,mm del extremo.}
\end{figure}
"""
body = r"""
% =====================================================================
\section{Concepto y geometría}
% =====================================================================
\begin{enumerate}
\item \textbf{Apoya en la cara frontal de la testera, frente a las almas.} El cajón está 20\,mm sobre el hongo y su cara frontal 219\,mm delante del eje de la rueda (STEP): un taco sobre el hongo chocaría con el cajón. Los tacos (1¼″, 60 de alto, de 20 a 80 sobre el hongo) tocan la cara frontal sobre las almas de 5/8″.
\item \textbf{No agujerea el riel.} Placa base bajo el patín y dos barras de mordaza encima, unidas con 4 bulones M20 10.9 pretensados por fuera del patín.
\item \textbf{Concepto A (D-TR13) frente a la Rev.~1:} postes a lo largo de toda la placa (400 en lugar de 250), taco más bajo ($y_C=135$ en lugar de 175), barra y placa base de 1½″, calce de ⅜″ soldado a la placa base, bulón a 30 de los bordes y a 60 del extremo de la barra.
\end{enumerate}
""" + FIG_CORTE + FIG_LADO + FIG_PLANTA + r"""
% =====================================================================
\section{Fuerza de diseño}
% =====================================================================
ISO 5049-1 §3.3.4: con ruedas bloqueadas, $\mu=0{,}25$. Cada tope frena las 2 ruedas de su riel (D-TR13). Mayor carga de las 2 ruedas de un riel, sin $\nu$, en los casos I, II y servicio:
\[
P=\resultado{""" + fm(PR['P'], 1) + r"""\,\text{kN}}\quad(\text{""" + PR['pos'].replace('_', ' ') + r""", LC """ + str(PR['lc']) + r"""});\qquad F=0{,}25\cdot""" + fm(PR['P'], 1) + r"""=\resultado{""" + fm(F / 1e3, 1) + r"""\,\text{kN}}
\]
Las combinaciones de caso III de RISA (LC 54--68, máximo """ + fm(P_III, 1) + r"""\,kN) no se usan: el bloqueo ya es la carga especial y las cargas especiales no se combinan entre sí. Es carga especial (caso III): $\nu=1{,}2$ en el acero (§5.3), $\nu_T=1{,}1$ al deslizamiento (tabla 13). F-24 de 1¼″ y 1½″: $R_p=225\MPa$ (IRAM tabla 1), $\sigma_{a,I}=150$ y $\sigma_{a,III}=187{,}5\MPa$.

\begin{table}[H]\centering\small\caption{Factores de la verificación.}
\begin{tabular}{@{}p{3cm}p{2cm}p{6cm}p{2.4cm}@{}}\toprule
Factor & Valor & Origen y función & ¿Entra?\\\midrule
$\nu$ de RISA & I 1,5; II 1,33 & Se quita para obtener la carga real de rueda & No (se divide)\\
$\mu$ de bloqueo & 0,25 & ISO §3.3.4 & Sí\\
$\nu_{III}$ & 1,2 & ISO §5.3: $\sigma_a=R_p/1{,}2$ & Sí\\
$\nu_T$ & 1,1 & ISO tabla 13, caso III & Sí\\
$\mu$ de rozamiento & 0,30 & ISO tabla 12 (I-4) & Sí\\
$\phi$, $D_u$ & 1,0; 1,13 & CIRSOC J.3.8 & Control\\\bottomrule
\end{tabular}\end{table}

% =====================================================================
\section{Cargas sobre los bulones}
% =====================================================================
Vuelco longitudinal: $M=F\,y_C=""" + fm(M_T / 1e6, 2) + r"""$\,kN·m. Lado seguro (H8): un solo taco cargado y todo el vuelco en un bulón del frente, $\Delta N_x=M/b=""" + fm(dN_X / 1e3, 1) + r"""$\,kN.

Palanqueo transversal (H1, I-8): el poste está en $z=170$, por fuera del bulón ($z=120$). El pie del poste reparte $M$ en forma triangular; cada mitad da $D=M/(2L/3)=""" + fm(D_P / 1e3, 1) + r"""$\,kN. La placa base, rígida, gira contra el borde opuesto del patín ($z=-100$):
\[
\Delta N_p=D\,\frac{z_{poste}+100}{z_{bul}+100}=""" + fm(D_P / 1e3, 1) + r"""\cdot\frac{270}{220}=""" + fm(dN_P / 1e3, 1) + r"""\,\text{kN}
\]
La mitad traccionada ($D$ hacia arriba) hace girar la placa sobre el borde del patín ($z=100$) y carga el bulón opuesto con a lo sumo $D\cdot70/220=""" + fm(dN_P_UP / 1e3, 1) + r"""$\,kN, menos que $\Delta N_p$. \textbf{Control por Kulak (I-8).} Kulak §17.5, ec.~17.5 (Douty y McGuire), fuerza de palanca $Q$ en una unión T con placa de espesor $t$, ancho por bulón $w$, $a$ del bulón al punto de palanca y $b$ del bulón a la cara del alma: $Q/T=\left[\tfrac12-\tfrac{w t^4}{30 a b^2 A_b}\right]\big/\left[\tfrac ab\left(\tfrac a{3b}+1\right)+\tfrac{w t^4}{6 a b^2 A_b}\right]$. Con $t=""" + fm(T_BASE, 1) + r"""$, $w=""" + fm(W_K, 0) + r"""$, $a=""" + fm(A_K, 0) + r"""$ (borde del patín), $b=""" + fm(B_K, 0) + r"""$ (cara del poste) y $A_b=""" + fm(AB_K, 0) + r"""$\,mm²: $w t^4/(a b^2 A_b)=""" + fm(TERM_K, 1) + r"""$, el numerador es negativo y $Q=""" + fm(Q_T_K, 0) + r"""$: la placa es rígida frente al bulón y no hay palanca adicional. Coincide con los ensayos de Bouwman que cita Kulak §17.3 (fig.~17.8b): con ala de 32\,mm y bulones de 20\,mm a 70\,mm del alma, prácticamente no aumenta la fuerza en el bulón hasta la separación. La ec.~17.5 es para uniones T simétricas: aquí se usa como control del modelo rígido, que da más carga y es el que se verifica.

Lado seguro, $\Delta N_x$ y $\Delta N_p$ en el mismo bulón: $\Delta N=""" + fm(dN / 1e3, 1) + r"""$\,kN. ISO tabla 16, M20, caso III (I-9), interpolada en $l_g=""" + fm(LG, 1) + r"""$\,mm: $N_a=""" + fm(NA / 1e3, 1) + r"""$\,kN.
\[
\Delta N\le N_a:\quad """ + fm(dN / 1e3, 1) + r"""\le""" + fm(NA / 1e3, 1) + r"""\quad(\resultado{""" + pct(U_NA) + r"""})\quad""" + estado(U_NA) + r"""
\]

% =====================================================================
\section{Deslizamiento del tope sobre el patín}
% =====================================================================
La barra apoya en la arista ($z=90$) y en el borde exterior del calce ($z=150$). El calce de ⅜″ es más bajo que el ala bajo la arista (""" + fm(H_ALA_AR, 1) + r"""\,mm): la barra baja hacia afuera con pendiente """ + fm(PEND_BAR, 3) + r""", menor que la del ala (""" + fm(TAN_ALA, 3) + r""", DIN 536-1), así que solo toca el ala en la arista y el calce en su borde. La barra es rígida: si se corre $s=\pm2$\,mm (S-T04), se corren la arista y su borde exterior, y el apoyo exterior queda en $\min(150,\,150+s)$. Fracción del apriete sobre el patín:
\[
k=\frac{c}{a+c}=\frac{""" + fm(c_, 0) + r"""}{""" + fm(a_, 0) + r"""+""" + fm(c_, 0) + r"""}=""" + fm(K, 3) + r"""\qquad(s=\pm2\,\text{mm: }""" + fm(K_LO, 3) + r"""\text{ a }""" + fm(K_HI, 3) + r""")
\]
Cara superior sobre el ala inclinada (H7): el contacto tiene que tomar además el empuje lateral $k\,F_p\tan\theta$, así que el $\mu$ útil en $x$ es $\sqrt{\mu^2-\tan^2\theta}=""" + fm(MU_SUP, 3) + r"""$. ISO §6.3.2, con el bulón más cargado descargado por $\Delta N$:
\[
\sum T_a=k\,(4F_p-\Delta N)\,\frac{\mu+\mu_{sup}}{\nu_T}\]\[=""" + fm(K_LO, 3) + r"""\cdot(620-""" + fm(dN / 1e3, 1) + r""")\cdot\frac{0{,}30+""" + fm(MU_SUP, 3) + r"""}{1{,}1}=""" + fm(sum_ta(K_LO) / 1e3, 1) + r"""\,\text{kN}\ \ge\ F\quad(\resultado{""" + pct(U_DESL_LO) + r"""})\quad""" + estado(U_DESL_LO) + r"""
\]
Con $k$ nominal: """ + pct(U_DESL) + r""".

% =====================================================================
\section{Barra de mordaza y placa base}
% =====================================================================
\textbf{Bordes (H2, H9).} Bulón a """ + fm(BORDES[0], 0) + r""" y """ + fm(BORDES[1], 0) + r"""\,mm de los bordes de la barra y a """ + fm(BORDES[2], 0) + r"""\,mm de su extremo: cumple CIRSOC tabla J.3.4 para borde cortado a soplete, plasma o láser (26\,mm; cizallado pediría 34): \textbf{los bordes de la barra se cortan con láser o plasma} (nota de plano). Ancho que colabora: arandela de Ø37 (S-T09) más difusión a 45° en el espesor (criterio de la Rev.~1), $37+2\cdot38{,}1=""" + fm(B_EF, 1) + r"""$\,mm, entero también en el bulón del extremo ($""" + fm(B_EF / 2, 1) + r"""\le60$); neto $b_n=""" + fm(B_NET, 1) + r"""$\,mm.

\textbf{Barra.} Estado permanente, $\sigma_a$ del caso I (lado seguro):
\[
\sigma=\frac{F_p\,a\,c/(a+c)}{b_n\,t^2/6}=""" + fm(SIG_BAR, 0) + r"""\MPa\ (\text{arista 2\,mm adentro: }""" + fm(SIG_BAR_LO, 0) + r""")\ \le150\MPa\quad(\resultado{""" + pct(U_BAR_LO) + r"""})\quad""" + estado(U_BAR_LO) + r"""
\]
Corte: $V=\max(k,1-k)F_p=""" + fm(V_BAR / 1e3, 1) + r"""$\,kN, $\tau=""" + fm(TAU_BAR, 1) + r"""\MPa$ contra $150/\sqrt3$ (""" + pct(U_BAR_V) + r""").

\textbf{Placa base en la línea de bulones (H1, H5).} Momento local del calce, $(1-k)\,F_p\,c=""" + fm(M_LOC / 1e6, 3) + r"""$\,kN·m sobre $b_n$: $\sigma=""" + fm(SIG_LOC, 0) + r"""\MPa$. Voladizo del poste, $D\,(170-120)$ sobre media placa menos un agujero ($""" + fm(L_POST / 2 - D_AG, 0) + r"""$\,mm): $\sigma=""" + fm(SIG_VOL_B, 0) + r"""\MPa$. Suma contra $\sigma_{a,I}$ (lado seguro):
\[
\sigma=""" + fm(SIG_LOC + SIG_VOL_B, 0) + r"""\le150\MPa\quad(\resultado{""" + pct(U_BASE) + r"""})\quad""" + estado(U_BASE) + r"""
\]
En el borde del patín ($z=100$), $D\cdot70$ sobre 200\,mm: $\sigma=""" + fm(SIG_VOL_E, 0) + r"""\MPa\le187{,}5$ (""" + pct(U_BASE_E) + r""").

\textbf{Arista sobre el ala y borde del calce (no verificado).} Son contactos en línea que asientan localmente y bajan el pretensado del que depende el deslizamiento; las normas del proyecto no dan criterio. Medida propuesta: chaflán de 2\,mm en la arista y reapriete al par después de la primera llegada al tope y en cada mudanza. Pendiente del responsable.

% =====================================================================
\section{Poste, tacos y filetes}
% =====================================================================
Lado seguro: un solo taco toma toda $F$. Contacto con la testera: franja del taco frente a la cara frontal, de $z=120$ a 156, centrada en $z=""" + fm(Z_CONT, 0) + r"""$: torsión $T=F\,e$, $e=""" + fm(E_T, 0) + r"""$\,mm (si apoyara solo sobre el alma, $e$ sería de 6 a 14: lado seguro).

\textbf{Poste} (1¼″ × 400): $M=""" + fm(M_P / 1e6, 2) + r"""$\,kN·m, $\sigma=""" + fm(SIG_P, 1) + r"""\MPa$; $\tau=1{,}5V/(tL)+\tau_t=""" + fm(TAU_P + TAU_T, 1) + r"""\MPa$ (Shigley ec. 3-40); $\sigma_{cp}=""" + fm(SIG_CP, 1) + r"""\le187{,}5\MPa$ (""" + pct(U_POST) + r""") """ + estado(U_POST) + r""".

\textbf{Filetes poste--placa base} (2 × 400, lado 8, $a=""" + fm(a_g, 2) + r"""$). Torsión con el momento polar del grupo (H6): $\tau_T=T\,r/(a\,J_u)=""" + fm(TAU_WT, 1) + r"""\MPa$. ISO §6.1 con $\sigma_w$ de tabla 10 escalada (I-7, """ + fm(SW['trac'], 1) + r"""\,MPa):
\[
\sigma_\perp=""" + fm(SIG_W, 1) + r""";\ \ \tau=""" + fm(TAU_W, 1) + r""";\ \ \sigma_{wcp}=""" + fm(SIG_WCP, 1) + r"""\le187{,}5\MPa\quad(\resultado{""" + pct(U_W) + r"""})\quad""" + estado(U_W) + r"""
\]
Shigley (tabla 9-2 caso 2, con la torsión): $\tau=""" + fm(TAU_SH, 1) + r"""\MPa$ contra $0{,}30\cdot482=144{,}6$ (""" + pct(U_SH) + r""").

\textbf{Taco--poste.} Canto del poste: $F/(t\,h)$, """ + pct(U_CANTO) + r""". Dos filetes verticales de 60, lado 10, toman $F\,e$ como par: """ + pct(U_WT) + r""" """ + estado(max(U_WT, U_CANTO)) + r""".

\textbf{Taco en voladizo} desde la cara del poste ($z=154$) hasta el contacto: $\sigma=""" + fm(SIG_TACO, 1) + r"""\MPa$ (""" + pct(U_TACO) + r""") """ + estado(U_TACO) + r""".

\textbf{Calce--placa base.} El calce pasa a la placa la fricción de la cara superior de la barra, $F\,\mu_{sup}/(\mu+\mu_{sup})=""" + fm(F_CAL / 1e3, 1) + r"""$\,kN, con 2 filetes de 6 y 400: $\tau=""" + fm(TAU_CAL, 1) + r"""\MPa$ (""" + pct(U_CAL) + r""") """ + estado(U_CAL) + r""".

\textbf{Testera.} Todo $F$ por el canto de un alma de 5/8″ y 60 de alto (material de la testera sin certificado: F-24, S-T07): $\sigma=""" + fm(SIG_ALMA, 1) + r"""\MPa\le187{,}5$ (""" + pct(U_ALMA) + r""") """ + estado(U_ALMA) + r""".

% =====================================================================
\section{Bulones, tuerca y rosca}
% =====================================================================
ISO 7412 M20 10.9, tuerca ISO 4775 ($m=18$) y 2 arandelas ISO 7416 de 4\,mm (S-T09), \textbf{cabeza abajo y tuerca sobre la barra}: bajo el patín quedan placa, arandela y cabeza ($\approx55\le60$\,mm de S-T02); con la tuerca abajo serían 67 y no entra. La llave queda a $\approx11$\,mm del poste: verificar en el CAD el acceso para 610\,N·m. Agarre con el hueco bajo la barra en el bulón: $38{,}1+""" + fm(H_AIRE, 1) + r"""+38{,}1+2\cdot4=""" + fm(LG, 1) + r"""$\,mm; largo mínimo con la tuerca y 2 hilos: """ + fm(L_BUL_MIN, 1) + r"""\,mm $\Rightarrow$ \textbf{M20×""" + fm(L_BUL, 0) + r"""}. Pretensado 155\,kN, 610\,N·m (tabla 14). Bulones y tuercas nuevos en cada mudanza (criterio antiaflojamiento del proyecto).

\textbf{Barrido (I-6).} $F_{rot}=A_s\,R_m=""" + fm(F_ROT / 1e3, 1) + r"""$\,kN. $A_{SN}=""" + fm(A_SN, 1) + r"""$ y $A_{SG}=""" + fm(A_SG, 1) + r"""\,\text{mm}^2/\text{mm}$ (S-T06). Rosca del bulón: $L_{req}=""" + fm(L_REQ_B, 1) + r"""\le18$ (""" + pct(U_ROSCA_B) + r""") """ + estado(U_ROSCA_B) + r""". Tuerca, con el $R_m$ máximo del 10.9 (1200, ISO §6.3.1.3), para que rompa antes el bulón: $F_u\ge""" + fm(FU_TUERCA_MIN, 0) + r"""\MPa$ (S-T05). Bulón: $(F_p+\Delta N)/F_{rot}=""" + pct(U_ROT) + r"""$.

% =====================================================================
\section{Posición en el riel}
% =====================================================================
La rueda va a $\ge1{,}0$\,m del extremo del riel (S-006, a verificar en la memoria de la vía) y queda 219\,mm detrás de la cara del taco: la cara del taco va a $\ge""" + fm(X_MIN_EXTREMO + T_TACO, 0) + r"""$\,mm del extremo y la placa base ocupa de """ + fm(X_MIN_EXTREMO, 0) + r""" a """ + fm(X_MIN_EXTREMO - L_BASE, 0) + r"""\,mm del extremo (H10), en el tramo sin durmiente de S-T02. Interfaz con la vía: el extremo del riel recibe $F$ longitudinal; su anclaje es de la memoria de la vía.

% =====================================================================
\section{Control CIRSOC 301}
% =====================================================================
Criterio del proyecto (casos ISO $\times\nu$ contra $\phi R_n$, CLAUDE.md del subproyecto): $F_u=\nu_{III}\,F=""" + fm(FU / 1e3, 1) + r"""$\,kN. J.3.8 con $D_u=1{,}13$, $T_b=178$\,kN (tabla J.3.1), $\phi=1$, $k$ y las dos caras ($0{,}30+""" + fm(MU_SUP, 3) + r"""$); J.3.9: $k_{sc}=""" + fm(KSC, 3) + r"""$ en el bulón más cargado y $k$ peor: uso """ + pct(U_CIR_DESL) + r""". Filete J.2 ($\phi=0{,}75$, E70): """ + pct(U_CIR_W) + r""". J.3.10, aplastamiento de la barra con $F_u$ en un solo bulón: """ + pct(U_APL) + r""".
"""
B['TABLA_RESUMEN'] = [fila('Fuerza de diseño', f"{fm(F/1e3,1)} kN ($\\mu P_{{riel}}$, sin $\\nu$)", '—'),
                      fila('Deslizamiento ($k$ nom. / peor)', f"{pct(U_DESL)} / {pct(U_DESL_LO)}", estado(U_DESL_LO)), fila('Tracción adicional', pct(U_NA), estado(U_NA)),
                      fila('Barra: flexión neta / corte', f"{pct(U_BAR_LO)} / {pct(U_BAR_V)}", estado(max(U_BAR_LO, U_BAR_V))),
                      fila('Placa base: bulón / borde', f"{pct(U_BASE)} / {pct(U_BASE_E)}", estado(max(U_BASE, U_BASE_E))),
                      fila('Poste con torsión', pct(U_POST), estado(U_POST)), fila('Filetes poste–base con torsión', pct(U_W), estado(U_W)),
                      fila('Taco–poste: filetes / canto', f"{pct(U_WT)} / {pct(U_CANTO)}", estado(max(U_WT, U_CANTO))), fila('Canto del alma de la testera', pct(U_ALMA), estado(U_ALMA)),
                      fila('Rosca / carga del bulón', f"{pct(U_ROSCA_B)} / {pct(U_ROT)}", estado(max(U_ROSCA_B, U_ROT))),
                      fila('Arista sobre el ala', 'no verificado', '—'),
                      fila('CIRSOC: deslizamiento / filete', f"{pct(U_CIR_DESL)} / {pct(U_CIR_W)}", estado(max(U_CIR_DESL, U_CIR_W))),
                      fila('Shigley: filete poste–base', pct(U_SH), estado(U_SH)), fila('FS deslizamiento', fm(1 / (U_DESL_LO * NUT_III), 2), '—')]
B['PENDIENTES'] = ['\\item Acceso de la llave a la tuerca junto al poste (CAD).',
                   '\\item Asiento de la arista y del borde del calce: sin criterio normativo; chaflán de 2\\,mm y reapriete (decide el responsable).',
                   '\\item Memoria de la vía: anclaje longitudinal del extremo del riel para $F$; tramo sin durmiente (S-T02).',
                   '\\item Certificado de las tuercas ISO 4775 clase 10 (S-T05).', '\\item Final de carrera y límite de 60\\,Hz del variador (I-1): control, de terceros.',
                   '\\item Revisión independiente de esta revisión y revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{calc.py}: cargas desde \\texttt{reacciones\\_xyz\\_v19.json} (memoria de motores Rev.~2), cálculo y memoria, con autocontrol (\\texttt{assert}).']
B['CHECKLIST'] = [fila('Datos cotejados', 'RISA V19\\_V2, STEP, DIN 536-1, IRAM-IAS U 500-503'), fila('Cláusulas', 'ISO, IRAM, CIRSOC, Shigley y DIN leídos el 14/12'),
                  fila('Unidades', 'N, mm, MPa'), fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', '$F\\approx\\tfrac18$ del peso del puente'),
                  fila('Revisión independiente', 'A hacer (Rev.~2)'), fila('Supuestos', 'S-006, S-033, S-T04 a S-T09 en supuestos.csv')]
SUP = [dict(id='S-T01', dato='Almas de la testera', valor='5/8″ (15,875 mm), cara en ±156', fuente='STEP «10.03 - Scrapper 2» (13/12)', impacto='Contacto del taco', estado='cerrado'),
       dict(id='S-T02', dato='Tramo libre bajo el riel', valor='≥ 450 mm sin durmiente, ≥ 60 mm bajo el patín', fuente='Responsable 13/12', impacto='Montaje del tope', estado='cerrado'),
       dict(id='S-T04', dato='Posición de la arista de la barra', valor='z = 90 ± 2 mm', fuente='Propuesta; juego del agujero y corte', impacto='Apriete k', estado='a verificar'),
       dict(id='S-T05', dato='Material de la tuerca ISO 4775', valor='clase 10, Fu ≥ ' + fm(FU_TUERCA_MIN, 0) + ' MPa', fuente='Certificado del lote', impacto='Barrido de la tuerca', estado='a verificar'),
       dict(id='S-T06', dato='Área de corte de la rosca', valor='VDI 2230', fuente='Fuente secundaria (memoria BPJ)', impacto='Barrido', estado='a verificar'),
       dict(id='S-T07', dato='Material de la testera', valor='F-24 (sin certificado)', fuente='Lado seguro; pedir al proveedor', impacto='Canto del alma', estado='a verificar'),
       dict(id='S-T08', dato='Tracción adicional admisible de ISO tabla 16 con hueco bajo la barra', valor=fm(NA / 1e3, 1) + ' kN', fuente='I-9 (extrapolación)', impacto='Tracción adicional', estado='a verificar'),
       dict(id='S-T09', dato='Arandela ISO 7416 M20 y tuerca ISO 4775', valor='Ø37 × 4; m = 18', fuente='Familia de bulones del proyecto; norma de producto no leída', impacto='Ancho que colabora, agarre', estado='a verificar'),
       dict(id='S-006', dato='Rueda a ≥ 1,0 m del extremo del riel', valor='1000 mm', fuente='Memoria de la vía Rev. 5', impacto='Posición del tope', estado='a verificar'),
       dict(id='S-033', dato='Estructura del reporte RISA', valor='leída por formato', fuente='supuestos.csv', impacto='Cargas de rueda', estado='a verificar')]
build(str(HERE), 'memoria-topes-fin-via-puente-rev2', P_, B, body, dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
print(f"P={PR} F={F/1e3:.1f} tan={TAN_ALA:.3f} hAr={H_ALA_AR:.2f} k={K:.3f}[{K_LO:.3f},{K_HI:.3f}] musup={MU_SUP:.3f} dNx={dN_X/1e3:.1f} D={D_P/1e3:.1f} dNp={dN_P/1e3:.1f} lg={LG:.1f} Na={NA/1e3:.1f} "
      f"U: desl {U_DESL:.3f}/{U_DESL_LO:.3f} Na {U_NA:.3f} bar {U_BAR:.3f}/{U_BAR_LO:.3f} v {U_BAR_V:.3f} base {U_BASE:.3f} (loc {SIG_LOC:.0f} vol {SIG_VOL_B:.0f}) borde {U_BASE_E:.3f} post {U_POST:.3f} "
      f"w {U_W:.3f} tauT {TAU_WT:.1f} sh {U_SH:.3f} wt {U_WT:.3f} canto {U_CANTO:.3f} alma {U_ALMA:.3f} rosca {U_ROSCA_B:.3f} rot {U_ROT:.3f} cir {U_CIR_DESL:.3f}/{U_CIR_W:.3f} Lmin {L_BUL_MIN:.1f} UMAX {UMAX:.3f}")
