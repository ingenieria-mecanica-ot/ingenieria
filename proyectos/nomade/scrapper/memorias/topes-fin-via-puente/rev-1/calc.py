"""Memoria tope de fin de vía del puente, Rev. 1 (14 dic 2026): tope abulonado a fricción sobre el patín del riel A75, sin agujerear el riel.
Cambios frente a la Rev. 0 (revisión independiente del 11/12, hallazgos T1–T14):
  fuerza con una sola testera contra el tope (μ·ΣP de las 4 ruedas), contacto de la barra fijado por su arista (z = 90),
  sección neta y corte de la barra, barrido de rosca y especificación de bulón, tuerca y arandelas, placa base, torsión del poste,
  soldadura taco–poste, pared de la testera medida en el STEP (S-T01), posición del tope en el riel, ksc de J.3.9 sin /2,
  comparación Shigley con su propia admisible (tabla 9-4).
Rige ISO 5049-1:1994 (§3.3.4, §3.3.7, §5.3, §6.1, §6.3, tablas 4, 10, 12, 13, 14, 15 y 16; leídas el 11/12).
Control lado a lado: CIRSOC 301-2018 J.3.1, J.3.8, J.3.9 y J.2 (leídos el 11/12). Comparación final: Shigley 9.ª ed. §9-4, tabla 9-2 y tabla 9-4,
ec. (3-40) (leídos el 14/12). Barrido de rosca: método del proyecto (memoria BPJ Rev. 1, VDI 2230 como fuente secundaria, S-5).
Cargas: reacciones verticales Y de RISA V19_V2 (contrapeso 35 kN), de la memoria de motores (reacciones_xyz_v19.json), divididas por ν.
Unidades: N, mm, MPa. Uso: python3 calc.py"""
import sys, json, shutil, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE.parents[1] / '_cargas-v19'))
import memlib
memlib.PLANT = REPO / 'plantillas'
from memlib import fm, pct, estado, fila, build

# ---------------- cargas: ruedas sin ν (casos I, II y servicio: estados en que el puente anda)
RX = json.load(open(HERE.parents[1] / 'motores-traslacion-puente/rev-2/reacciones_xyz_v19.json'))
CASO = {**{lc: ('I', 1.5) for lc in range(8, 18)}, **{lc: ('II', 1.33) for lc in range(18, 54)}, **{lc: ('S', 1.0) for lc in (94, 95, 96)}}
RUEDAS = ('N1', 'N2', 'N392', 'N393')
RIEL = {'x+': ('N1', 'N393'), 'x−': ('N2', 'N392')}
PT = PR = None
for pos, Rp in RX.items():
    for lc, (caso, nu) in CASO.items():
        rr = Rp[str(lc)]
        s = sum(rr[n][1] for n in RUEDAS) / nu
        if PT is None or s > PT['P']:
            PT = dict(P=s, pos=pos, lc=lc, caso=caso)
        for riel, (a, b) in RIEL.items():
            p = (rr[a][1] + rr[b][1]) / nu
            if PR is None or p > PR['P']:
                PR = dict(P=p, pos=pos, lc=lc, riel=riel)
MU_BLOQ = 0.25                                    # ISO 5049-1 §3.3.4
F = MU_BLOQ * PT['P'] * 1e3                       # N: una testera llega primero y el tope toma la adherencia de las 4 ruedas (T6)
F_R0 = MU_BLOQ * PR['P'] * 1e3                    # N: criterio de la Rev. 0 (las dos testeras juntas), solo referencia
NU_III, NUT_III = 1.2, 1.1                        # ISO §5.3 (caso III) y tabla 13 (deslizamiento, caso III)
M_N, I_TOT, R_RUEDA = 36.47, 30 * 58 / 38, 125.0  # memoria de motores Rev. 2: TEM MS112M1-4, 5,5 kW a 1440 rpm
F_MOT_N = 4 * M_N * 1e3 * I_TOT / R_RUEDA         # N, 4 motores a par nominal, η = 1 (techo de los motores)
V_TRAB, V_50HZ = 20.0, 24.7                       # m/min: R-06 y velocidad a 50 Hz (memoria de motores Rev. 2)

# ---------------- geometría propuesta [mm]  (el tope está en diseño: propuesta de esta memoria)
T_BASE, T_BAR, T_CAL, T_POST, T_TACO = 31.75, 31.75, 12.7, 31.75, 31.75   # 1¼″ y ½″
L_BASE, B_BASE = 400.0, 420.0          # placa base: largo (sobre el riel) × ancho
H_RIEL, B_PATIN = 85.0, 200.0          # A75: h1 y b1 (DIN 536-1 tabla 1)
Z_PIE, Z_BUL, Z_CAL = 90.0, 112.0, 135.0  # arista interior de la barra (contacto), bulón y calce, desde el eje del riel
Z_BAR = (90.0, 150.0)                  # barra de mordaza: de la arista interior al borde exterior
DZ_TOL = 2.0                           # mm: juego del agujero Ø22 (1) + tolerancia de corte (1)
X_BUL = (40.0, 360.0)                  # bulones de cada lado, desde el borde delantero de la placa base
Z_POST = 170.0                         # eje del poste (cara de la testera en ±156)
L_POST = 250.0                         # largo del poste sobre la placa base
Y_C = H_RIEL + 90.0                    # altura de la resultante en el taco sobre la placa base
H_TACO, B_TACO = 100.0, 100.0          # taco: alto × ancho (z de 120 a 220)
Z_PARED, T_PARED = 156.0, 15.875       # testera: cara exterior de las almas y espesor (STEP «10.03 - Scrapper 2», TS80 - Alma: 5/8″)
A_FIL = 8.0                            # lado de los filetes
D_B, P_R, D2, D3 = 20.0, 2.5, 18.376, 16.933   # M20×2,5: d, paso, d2, d3 (ISO 724/261 a través de la memoria BPJ)
D_AG = 22.0                            # agujero
N_BUL, FP, AS, RM_B = 4, 155e3, 245.0, 1040.0  # M20 10.9: ISO tabla 14 (F = 155 kN, As = 245 mm², 610 N·m); Rm 1040 (memoria BPJ)
M_TUERCA, T_ARAND = 18.0, 4.0          # tuerca ISO 4775 M20 (m = 18) y arandela ISO 7416 (4 mm): familia de bulones del proyecto
MU = 0.30                              # ISO tabla 12, superficies simplemente preparadas (extrapolación: ver I-4)
N_SUP = 2                              # cara superior e inferior del patín
RP_PL = 235.0                          # F-24 (IRAM-IAS U 500-503 tabla 1), ≤ 40 mm; equivalente a Fe 360 de ISO (I-5)
W_FIL_III = dict(corte=141.0, trac=141.0, comp=163.0)   # ISO tabla 10, Fe 360, caso III, filete
SA_I, SA_III = RP_PL / 1.5, RP_PL / NU_III

# ---------------- 1) apriete efectivo sobre el patín: barra apoyada en su arista interior (z = 90) y en el calce
def kpie(zp): return (Z_CAL - Z_BUL) / (Z_CAL - zp)
a_, c_ = Z_BUL - Z_PIE, Z_CAL - Z_BUL
K_PIE = kpie(Z_PIE)
K_LO, K_HI = kpie(Z_PIE - DZ_TOL), kpie(Z_PIE + DZ_TOL)
# ---------------- 2) momento del tope: bulones traseros a tracción y apoyo delantero de la placa base contra la cara inferior del patín
M_T = F * Y_C
BRAZO = X_BUL[1] - X_BUL[0]
dN_TRAS = M_T / BRAZO / 2              # N por bulón trasero
R_PATIN = M_T / BRAZO                  # N, empuje hacia arriba de la placa base contra el patín (lo toma el riel)
# ---------------- 3) deslizamiento ISO §6.3.1/§6.3.2
LG = T_BAR + T_CAL + T_BASE + 2 * T_ARAND
NA = 71.2e3                            # ISO tabla 16, M20, caso III, l_g = 76 mm (la tabla llega a 76; N_a crece con l_g: lado seguro)
def sum_ta(k): return sum(k * (FP - (dN_TRAS if i >= 2 else 0)) * MU * N_SUP / NUT_III for i in range(N_BUL))
U_DESL, U_DESL_LO = F / sum_ta(K_PIE), F / sum_ta(K_LO)
U_NA = dN_TRAS / NA
# ---------------- 4) barra de mordaza: flexión (sección neta) y corte por el apriete; estado permanente, σa del caso I (lado seguro)
B_EF = 37.0 + 2 * T_BAR                # arandela Ø37 + 45° a cada lado
B_NET = B_EF - D_AG
def m_bar(zp): a, c = Z_BUL - zp, Z_CAL - Z_BUL; return FP * a * c / (a + c)
W_NET = B_NET * T_BAR ** 2 / 6
SIG_BAR = m_bar(Z_PIE) / W_NET; SIG_BAR_LO = m_bar(Z_PIE - DZ_TOL) / W_NET
SIG_BAR_BR = m_bar(Z_PIE) / (B_EF * T_BAR ** 2 / 6)     # sección bruta (Rev. 0), referencia
V_BAR = max(K_PIE, 1 - K_PIE) * FP
TAU_BAR = 1.5 * V_BAR / (B_NET * T_BAR)
U_BAR, U_BAR_LO, U_BAR_V = SIG_BAR / SA_I, SIG_BAR_LO / SA_I, TAU_BAR / (SA_I / math.sqrt(3))
# ---------------- 5) placa base: (a) flexión local bajo el bulón (apoyos: borde del patín z = 100 y calce z = 135); (b) flexión global por M_T
a_b = Z_BUL - B_PATIN / 2
M_BASE = FP * a_b * c_ / (a_b + c_)
SIG_BASE = M_BASE / (B_NET * T_BASE ** 2 / 6); U_BASE = SIG_BASE / SA_I
SIG_BASE_G = M_T / (B_BASE * T_BASE ** 2 / 6); U_BASE_G = SIG_BASE_G / SA_III      # cota: todo M_T en el ancho de la placa
# ---------------- 6) poste: el taco de un solo lado puede tomar toda F (testera que llega cruzada): lado seguro
V_P = F; M_P = V_P * Y_C
Z_CONT = (Z_POST - B_TACO / 2 + Z_PARED) / 2           # centro de la franja de contacto con la testera
E_T = Z_POST - Z_CONT                                   # excentricidad del contacto respecto del eje del poste
SIG_P = M_P / (T_POST * L_POST ** 2 / 6); TAU_P = 1.5 * V_P / (T_POST * L_POST)
TAU_T = V_P * E_T / (L_POST * T_POST ** 2) * (3 + 1.8 / (L_POST / T_POST))   # Shigley ec. (3-40)
SIG_CP = math.sqrt(SIG_P ** 2 + 3 * (TAU_P + TAU_T) ** 2)                      # ISO §5.3; suma de τ en el mismo punto, lado seguro
U_POST = SIG_CP / SA_III
# ---------------- 7) filetes poste–placa base (2 filetes de L_POST): ISO §6.1 y tabla 10
a_g = A_FIL / math.sqrt(2)
SIG_W = M_P / (2 * a_g * L_POST ** 2 / 6); TAU_W = V_P / (2 * a_g * L_POST)
SIG_WCP = math.sqrt((SIG_W * SA_III / W_FIL_III['trac']) ** 2 + 2 * (TAU_W * SA_III / W_FIL_III['corte']) ** 2)
U_W = SIG_WCP / SA_III
A_SH = 1.414 * A_FIL * L_POST; I_SH = 0.707 * A_FIL * L_POST ** 3 / 6           # Shigley tabla 9-2, caso 2
TAU_SH = math.hypot(V_P / A_SH, M_P * (L_POST / 2) / I_SH)
TAU_ADM_SH = 0.30 * 482.0                                                       # Shigley tabla 9-4: 0,30 Sut del electrodo E70 (482 MPa)
U_SH = TAU_SH / TAU_ADM_SH
# ---------------- 8) taco–poste: el taco apoya por contacto en el canto del poste; los 2 filetes verticales toman el momento F·e
F_FIL_T = V_P * E_T / T_POST                     # N por filete (par de filetes separados t_poste)
SIG_WT = F_FIL_T / (a_g * H_TACO); U_WT = SIG_WT / W_FIL_III['trac']
SIG_CANTO = V_P / (T_POST * H_TACO); U_CANTO = SIG_CANTO / SA_III          # aplastamiento del canto del poste
# ---------------- 9) contacto con la testera (almas de 5/8″ medidas en el STEP)
B_CONT = Z_PARED - (Z_POST - B_TACO / 2)
SIG_CONT = V_P / (B_CONT * H_TACO)
SIG_ALMA = V_P / (T_PARED * H_TACO); U_ALMA = SIG_ALMA / SA_III              # todo F por el canto del alma (lado seguro)
# ---------------- 10) rosca: método del proyecto (memoria BPJ Rev. 1): que rompa antes el bulón que la rosca
A_SN = math.pi * D_B * (P_R / 2 + (D_B - D2) * math.tan(math.radians(30))) / P_R    # tuerca (rosca interior), mm²/mm
A_SG = math.pi * D3 * (P_R / 2 + (D2 - D3) * math.tan(math.radians(30))) / P_R      # bulón (rosca exterior), mm²/mm
F_ROT = AS * RM_B
FU_TUERCA_MIN = F_ROT / (0.6 * A_SN * (M_TUERCA - P_R))          # resistencia mínima del material de la tuerca
L_REQ_B = F_ROT / (0.6 * RM_B * A_SG) + P_R; U_ROSCA_B = L_REQ_B / M_TUERCA
F_MAX_B = FP + dN_TRAS; U_ROT = F_MAX_B / F_ROT
L_BUL_MIN = LG + M_TUERCA + 2 * P_R
L_BUL = 110.0
# ---------------- 11) control CIRSOC 301 (cargas × 1,2 del caso III contra φ·Rn)
DU, TB_C, PHI_D = 1.13, 178e3, 1.0
FU = F * NU_III
KSC_TRAS = 1 - dN_TRAS * NU_III / (DU * TB_C)                    # J.3.9: Tu de un bulón / (Du·Tb), sin el /2 de la Rev. 0 (T9)
RSTR = [PHI_D * DU * MU * 1.0 * TB_C * N_SUP * K_PIE * (KSC_TRAS if i >= 2 else 1) for i in range(N_BUL)]
U_CIR_DESL = FU / sum(RSTR); U_CIR_DESL_155 = FU / (sum(RSTR) * 155 / 178)
FEXX, PHI_W = 480.0, 0.75                                         # E70 (R-16)
q_u = NU_III * math.hypot(V_P / (2 * L_POST), M_P / (2 * L_POST ** 2 / 6))
U_CIR_W = q_u / (PHI_W * 0.6 * FEXX * a_g)
# ---------------- 12) posición en el riel e interfaz con la vía
X_RUEDA_FRENTE = 219.0                 # eje de rueda a la cara frontal de la testera: (3032 − 2594)/2 (STEP)
X_MIN_EXTREMO = 1000.0 - X_RUEDA_FRENTE  # cara del taco al extremo del riel, para la rueda a ≥ 1,0 m (S-006)
V_MPS = V_50HZ / 60
assert 200 < PT['P'] < 280 and 0.45 < K_PIE < 0.55 and abs(K_PIE - 0.511) < 0.001
assert abs(A_SN - 55.0) < 0.1 and abs(T_PARED - 15.875) < 1e-9 and L_BUL >= L_BUL_MIN
UMAX = max(U_DESL_LO, U_NA, U_BAR, U_BAR_LO, U_BAR_V, U_BASE, U_BASE_G, U_POST, U_W, U_WT, U_CANTO, U_ALMA, U_ROSCA_B, U_ROT)
assert UMAX < 1

# ---------------- memoria
(HERE / 'marca').mkdir(exist_ok=True)
shutil.copy(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf', HERE / 'marca')
P_ = dict(titulo='Tope de fin de vía del puente', subtitulo='Tope abulonado a fricción sobre el patín del riel A75 — ISO 5049-1 con cargas RISA V19\\_V2',
          titulo_corto='Tope de fin de vía del puente', rev='1', fecha='14 de diciembre de 2026', norma_base='ISO 5049-1:1994 §3.3, §5.3, §6.1 y §6.3',
          normas_compl='CIRSOC 301-2018 (control); Shigley; DIN 536-1',
          origen_cargas='RISA V19\\_V2 (CP 35\\,kN): ruedas / $\\nu$',
          origen_geometria='Propuesta; testera: STEP «10.03 - Scrapper 2»',
          scripts='\\texttt{calc.py}',
          objeto=('Proponer y verificar el tope de fin de vía del puente: lo que detiene la testera si el puente llega al extremo del riel con los motores andando. '
                  'Pieza simple, que se monta y se mueve en cada mudanza sin agujerear el riel ni tocar la testera, que está en producción.'),
          fuera_alcance='final de carrera eléctrico y lógica del variador (control, de terceros); garra antivuelco; vía, durmientes y anclaje longitudinal del riel (memoria de la vía).',
          recomendacion=(f"Tope de chapas de 1¼″ y ½″ (F-24) apretado al patín del A75 con 4 bulones ISO 7412 M20×110 10.9, tuerca ISO 4775 y 2 arandelas ISO 7416, pretensados a 155\\,kN, sin agujerear el riel. "
                         f"Fuerza de diseño {fm(F/1e3,1)}\\,kN (una testera contra el tope con las 4 ruedas al límite de adherencia, $\\mu=0{{,}}25$). Uso máximo {pct(UMAX)}: verifica en todos los modos calculados. "
                         "Quedan sin cerrar el asiento de la arista de la barra sobre el patín, la rugosidad del patín para $\\mu=0{,}30$ y la aprobación de las interpretaciones I-1 a I-6."))
B = {}
B['CASOS'] = [fila('Deslizamiento del tope sobre el patín', 'ISO §6.3.1: $T\\le\\sum T_a$'), fila('Tracción adicional en bulones', 'ISO §6.3.2, tabla 16'),
              fila('Barra, placa base, poste y filetes', 'ISO §5.3 y §6.1, tabla 10'), fila('Rosca', 'Rompe antes el bulón (método BPJ)'), fila('Contacto con la testera', 'Aplastamiento del canto del alma')]
B['RESUMEN_PORTADA'] = [fila('Deslizamiento (ISO §6.3), peor tolerancia', pct(U_DESL_LO), estado(U_DESL_LO)), fila('Barra de mordaza, sección neta', pct(U_BAR), estado(U_BAR)),
                        fila('Poste con torsión (ISO §5.3)', pct(U_POST), estado(U_POST)), fila('Filetes poste–base (ISO §6.1)', pct(U_W), estado(U_W)),
                        fila('Rosca del bulón (rompe antes el bulón)', pct(U_ROSCA_B), estado(U_ROSCA_B))]
B['REVISIONES'] = [fila('0', '11 de diciembre de 2026', 'Primera emisión: propuesta de tope sobre el patín, con RISA V19\\_V2.'),
                   fila('1', P_['fecha'], 'Revisión independiente (11/12): fuerza con una sola testera ($\\mu\\sum P$), barra con contacto por su arista en $z=90$ y sección neta, corte, rosca y especificación de bulón, placa base, torsión del poste, soldadura taco--poste, pared medida (5/8″), posición en el riel, $k_{sc}$ corregido, admisible propia de Shigley.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§3.3.4 ($\\mu=0{,}25$); §3.3.7 (sin paragolpes bajo 0,5\\,m/s); tabla 4 (caso III); §5.3; §6.1 y tabla 10; §6.3, tablas 12 a 16', 'Leída el 11/12 (.md Docling)'),
                     fila('CIRSOC 301-2018', 'J.3.1 (tabla J.3.1), J.3.8 (ec. J.3.4), J.3.9 (ec. J.3.5), J.2 (tabla J.2.5)', 'Leído el 11/12; control lado a lado'),
                     fila('Shigley, 9.ª ed. (esp.)', '§9-4, tablas 9-2 (caso 2) y 9-4; ec. (3-40)', 'Leído el 11/12 y el 14/12; comparación'),
                     fila('DIN 536-1:1991', 'Tabla 1, A75: $h_1=85$, $b_1=200$', 'Leída el 9/12'),
                     fila('VDI 2230 (fuente secundaria)', 'Área de corte de la rosca por mm de engrane', 'Vía la memoria BPJ Rev.~1 (S-5)')]
B['INTERPRETACIONES'] = ['\\item I-1: la llegada al tope con los motores andando se trata como el bloqueo de ISO §3.3.4 (carga especial, caso III), con $\\mu=0{,}25$ sobre la carga de las ruedas. Por §3.3.7 no hay efecto de paragolpes: a 50\\,Hz el puente anda a ' + fm(V_50HZ, 1) + '\\,m/min = ' + fm(V_MPS, 2) + '\\,m/s < 0,5\\,m/s (con el variador a 60\\,Hz, 0,49\\,m/s). Condición: el variador no pasa de 60\\,Hz. — Estado: a confirmar.',
                         '\\item I-2: una testera puede llegar antes que la otra (puente cruzado). El tope de ese lado recibe la adherencia de las 4 ruedas, $\\mu\\sum P$, que es el techo físico: la fuerza que el otro lado le pasa por el puente no puede superar la adherencia de sus ruedas. Con las dos testeras juntas cada tope recibiría $\\mu P_{riel}=' + fm(F_R0 / 1e3, 1) + '$\\,kN (criterio de la Rev.~0). — Estado: a confirmar.',
                         '\\item I-3: en ISO §6.1 la comparación se arma con las tensiones del filete escaladas por $\\sigma_a/\\sigma_w$ de tabla 10, también la de corte (lado seguro). — Estado: a confirmar.',
                         '\\item I-4: $\\mu=0{,}30$ de ISO tabla 12 vale para aceros ISO 630 con caras planas simplemente preparadas. Acá una cara es el patín del A75 (690--880\\,MPa), inclinado: se extrapola. Condición de montaje: cepillar con cepillo de acero y desengrasar las caras de contacto del patín, la barra y la placa base en cada mudanza. — Estado: a confirmar.',
                         '\\item I-5: F-24 (IRAM-IAS U 500-503) se toma como Fe 360 para la tabla 10 de ISO: tienen el mismo límite de fluencia (235\\,MPa). — Estado: a confirmar.',
                         '\\item I-6: barrido de rosca con el método de la memoria BPJ Rev.~1 (rompe antes el bulón, $0{,}6\\,F_u$, área de VDI 2230): es el criterio del proyecto (D-19, área nominal). — Estado: a confirmar para la tuerca.']
B['TABLA_DATOS'] = [fila('Carga de las 4 ruedas', f"{fm(PT['P'],1)}\\,kN sin $\\nu$", f"RISA V19\\_V2, {PT['pos'].replace('_',' ')}, LC {PT['lc']} (caso {PT['caso']})"),
                    fila('Coeficiente de bloqueo', '$\\mu=0{,}25$', 'ISO §3.3.4'),
                    fila('Bulones', 'ISO 7412 M20×110 10.9, $F=155$\\,kN, 610\\,N·m', 'ISO tabla 14; familia del proyecto'),
                    fila('Tuerca y arandelas', 'ISO 4775 ($m=18$); 2 ISO 7416 (4\\,mm)', 'Familia del proyecto'),
                    fila('Rozamiento', '$\\mu=0{,}30$, 2 caras', 'ISO tabla 12 (I-4)'),
                    fila('Chapas', 'F-24, $R_{p0,2}=235\\MPa$', 'IRAM-IAS U 500-503'),
                    fila('Riel A75', '$h_1=85$, $b_1=200\\mm$', 'DIN 536-1 tabla 1'),
                    fila('Testera', 'almas 5/8″ (15,875) en $\\pm156$; caja 3032 de largo; ruedas a 2594', 'STEP «10.03 - Scrapper 2», TS80 - Alma, Diafragma y Tapa (13/12)')]
body = r"""
% =====================================================================
\section{Por qué este tope}
% =====================================================================
\begin{enumerate}
\item \textbf{No puede tocar la rueda.} El fondo del cajón de la testera queda a 20\,mm sobre el hongo del riel y la cara frontal está """ + fm(X_RUEDA_FRENTE, 0) + r"""\,mm delante del eje de la rueda: $(3032-2594)/2$ (STEP). Un taco sobre el hongo chocaría antes con el cajón. Por eso el tope apoya en la cara frontal de la testera.
\item \textbf{Apoya frente a las almas.} Las almas del cajón son chapas de 5/8″ (15,875\,mm, medidas en el STEP) con la cara exterior en $z=\pm156$. Los tacos apoyan sobre el canto de cada alma: la fuerza entra directo a las almas.
\item \textbf{No agujerea el riel.} El A75 es acero de 690 a 880\,MPa y el taller no agujerea macizos. El tope se aprieta al patín con dos barras de mordaza y 4 bulones que pasan por fuera del patín. Se desarma y se mueve en cada mudanza; los bulones se cambian en cada rearmado (D-09).
\end{enumerate}

\begin{figure}[H]\centering
\begin{tikzpicture}[scale=0.016]
\fill[pattern=north east lines] (-210,0) rectangle (210,31.75);
\draw[thick] (-210,0) rectangle (210,31.75);
\draw[thick] (-100,31.75) -- (100,31.75) -- (100,42.75) -- (22.5,60) -- (22.5,77) -- (37.5,85) -- (37.5,116.75) -- (-37.5,116.75) -- (-37.5,85) -- (-22.5,77) -- (-22.5,60) -- (-100,42.75) -- cycle;
\foreach \s in {-1,1}{
  \draw[thick] (\s*90,46.5) rectangle (\s*150,78.25);
  \draw[thick] (\s*125,31.75) rectangle (\s*145,44.45);
  \draw[dashdotted] (\s*112,-20) -- (\s*112,96);
  \draw[thick] (\s*154,31.75) rectangle (\s*186,256.75);
}
\fill (90,46.5) circle (3);
\draw[<->] (-100,-40) -- (100,-40) node[midway,below]{\scriptsize $b_1=200$};
\draw[<->] (112,-70) -- (-112,-70) node[midway,below]{\scriptsize bulones a 224};
\draw[<->] (-210,-100) -- (210,-100) node[midway,below]{\scriptsize placa base 420 × 1¼″};
\draw[<->] (240,31.75) -- (240,116.75) node[midway,right]{\scriptsize $h_1=85$};
\draw[<->] (0,140) -- (90,140) node[midway,above]{\scriptsize 90};
\draw[<->] (154,290) -- (186,290) node[midway,above]{\scriptsize poste 1¼″};
\end{tikzpicture}
\caption{Corte transversal por la fila de bulones [mm]. La barra de mordaza (60 × 1¼″) apoya en el patín por su arista interior, a 90\,mm del eje del riel (punto negro), y en el calce de ½″ por fuera del bulón. Los postes (1¼″, eje a 170) están en la parte delantera de la placa base y se dibujan proyectados. Riel esquemático (DIN 536-1).}
\end{figure}

% =====================================================================
\section{Fuerza de diseño}
% =====================================================================
ISO 5049-1 §3.3.4: con ruedas bloqueadas, el rozamiento entre ruedas motrices y riel se toma $\mu=0{,}25$. Las 4 ruedas del puente son motrices. Si una testera llega antes que la otra, el tope de ese lado frena todo el puente: su fuerza no puede superar la adherencia de las 4 ruedas (I-2). La mayor carga de las 4 ruedas, sin $\nu$, en los casos I, II y servicio de RISA V19\_V2 es
\[
\sum P=\resultado{""" + fm(PT['P'], 1) + r"""\,\text{kN}}\quad(\text{""" + PT['pos'].replace('_', ' ') + r""", LC """ + str(PT['lc']) + r"""})
\]
\[
F=\mu\sum P=0{,}25\cdot""" + fm(PT['P'], 1) + r"""=\resultado{""" + fm(F / 1e3, 1) + r"""\,\text{kN}}
\]
Los 4 motores a par nominal empujan $4\,M_N\,i/r=""" + fm(F_MOT_N / 1e3, 1) + r"""$\,kN con $\eta=1$ (memoria de motores Rev.~2); con el par de arranque y el límite de corriente del variador, que no están en el registro, podrían llegar a la adherencia. Se toma la adherencia, que es el techo físico (lado seguro). Es carga especial: caso III, $\nu=1{,}2$ en el acero (§5.3) y $\nu_T=1{,}1$ al deslizamiento (tabla 13). Con las dos testeras juntas la fuerza por tope sería """ + fm(F_R0 / 1e3, 1) + r"""\,kN (Rev.~0).

\begin{table}[H]\centering\small\caption{Factores de la verificación del tope.}
\begin{tabular}{@{}p{3cm}p{2cm}p{6cm}p{2.4cm}@{}}\toprule
Factor & Valor & Origen y función & ¿Entra?\\\midrule
$\nu$ de RISA & I 1,5; II 1,33 & Lo traen las combinaciones; se quita para obtener la carga de rueda real & No (se divide)\\
$\mu$ de bloqueo & 0,25 & ISO §3.3.4: techo de la fuerza que hacen las ruedas & Sí\\
$\nu_{III}$ & 1,2 & ISO §5.3: $\sigma_a=R_{p0,2}/1{,}2$; tabla 10 ya lo trae & Sí\\
$\nu_T$ & 1,1 & ISO tabla 13, deslizamiento en caso III & Sí\\
$\mu$ de rozamiento & 0,30 & ISO tabla 12 (I-4) & Sí\\
$\phi$, $D_u$ & 1,0; 1,13 & CIRSOC J.3.8 (solo control) & Control\\\bottomrule
\end{tabular}\end{table}

% =====================================================================
\section{Diagrama de cuerpo libre y camino de la carga}
% =====================================================================
\begin{enumerate}
\item La testera empuja los tacos con $F$ a $y=""" + fm(Y_C, 0) + r"""$\,mm sobre la cara inferior de la placa base. El momento $M=F\,y=""" + fm(M_T / 1e6, 2) + r"""$\,kN·m tiende a levantar la parte delantera del tope (del lado de la testera) y a bajar la trasera.
\item Adelante, la placa base sube contra la cara inferior del patín: el riel la frena por contacto, con $R=M/b=""" + fm(R_PATIN / 1e3, 1) + r"""$\,kN, $b=""" + fm(BRAZO, 0) + r"""$\,mm entre filas de bulones (lado seguro: el contacto real está más adelante, en el borde de la placa).
\item Atrás, la placa base se separa del patín: lo impiden los 2 bulones traseros, que suman $\Delta N=""" + fm(dN_TRAS / 1e3, 2) + r"""$\,kN cada uno a su pretensado.
\item La fuerza horizontal $F$ pasa del tope al patín por rozamiento (2 caras por bulón) y del riel a la vía. \textbf{Interfaz con la vía:} el extremo del riel recibe $F=""" + fm(F / 1e3, 1) + r"""$\,kN longitudinal y el par vertical $R$; solo una parte vuelve por el rozamiento de las ruedas bloqueadas del mismo riel. El anclaje longitudinal del riel y su empalme BPJ se verifican en la memoria de la vía.
\end{enumerate}

% =====================================================================
\section{Deslizamiento del tope sobre el patín}
% =====================================================================
Cada barra de mordaza apoya en el patín por su arista interior ($z=""" + fm(Z_PIE, 0) + r"""$): el ala del A75 es inclinada y una barra plana la toca en su punto más alto, que es esa arista. El otro apoyo es el calce ($z=""" + fm(Z_CAL, 0) + r"""$) y el bulón está en $z=""" + fm(Z_BUL, 0) + r"""$. Fracción de la fuerza del bulón que aprieta el patín:
\[
k=\frac{c}{a+c}=\frac{""" + fm(c_, 0) + r"""}{""" + fm(a_, 0) + r"""+""" + fm(c_, 0) + r"""}=""" + fm(K_PIE, 3) + r"""\qquad(\text{con }\pm""" + fm(DZ_TOL, 0) + r"""\,\text{mm de posición de la arista: }""" + fm(K_LO, 3) + r"""\text{ a }""" + fm(K_HI, 3) + r""")
\]
ISO §6.3.2: $T_a=(F_p-N)\,\mu\,n/\nu_T$, con 2 caras por bulón y los 2 traseros descargados por $\Delta N$:
\[
\sum T_a=k\,\mu\,n\,\frac{4F_p-2\Delta N}{\nu_T}=""" + fm(K_LO, 3) + r"""\cdot0{,}30\cdot2\cdot\frac{4\cdot155-2\cdot""" + fm(dN_TRAS / 1e3, 2) + r"""}{1{,}1}\]\[=""" + fm(sum_ta(K_LO) / 1e3, 1) + r"""\,\text{kN}\ \ge\ F=""" + fm(F / 1e3, 1) + r"""\,\text{kN}\quad(\resultado{""" + pct(U_DESL_LO) + r"""})\quad""" + estado(U_DESL_LO) + r"""
\]
Con $k$ nominal: """ + pct(U_DESL) + r""". Tracción adicional admisible (ISO tabla 16, M20, caso III, $l_g=76$\,mm; el agarre real es """ + fm(LG, 1) + r"""\,mm y $N_a$ crece con $l_g$): $N_a=71{,}2$\,kN $\ge\Delta N$ (""" + pct(U_NA) + r""") """ + estado(U_NA) + r""".

% =====================================================================
\section{Barra de mordaza y placa base}
% =====================================================================
\textbf{Barra (apriete del bulón).} Viga apoyada en la arista y en el calce, con $F_p=155$\,kN en el bulón. Ancho que colabora por bulón $37+2\cdot""" + fm(T_BAR, 2) + r"""=""" + fm(B_EF, 1) + r"""$\,mm, menos el agujero de 22: $b_n=""" + fm(B_NET, 1) + r"""$\,mm. Estado permanente de montaje: se compara con $\sigma_a$ del caso I (lado seguro).
\[
\sigma=\frac{F_p\,a\,c/(a+c)}{b_n\,t^2/6}=""" + fm(SIG_BAR, 0) + r"""\MPa\ \le\ 156{,}7\MPa\quad(\resultado{""" + pct(U_BAR) + r"""})\quad""" + estado(U_BAR) + r"""
\]
Con la arista 2\,mm más adentro: """ + pct(U_BAR_LO) + r""". Sección bruta (Rev.~0): """ + fm(SIG_BAR_BR, 0) + r"""\,MPa. Corte: $V=\max(k,1-k)\,F_p=""" + fm(V_BAR / 1e3, 1) + r"""$\,kN, $\tau=1{,}5\,V/(b_n\,t)=""" + fm(TAU_BAR, 1) + r"""\MPa$ contra $156{,}7/\sqrt3=90{,}5\MPa$ (""" + pct(U_BAR_V) + r"""). $\sigma$ máxima está en la fibra extrema y $\tau$ máxima en el eje neutro: no se suman.

\textbf{Placa base, bajo el bulón.} La cabeza del bulón la tira hacia arriba; apoya en el borde inferior del patín ($z=100$) y en el calce ($z=135$): $M=F_p\cdot""" + fm(a_b, 0) + r"""\cdot""" + fm(c_, 0) + r"""/""" + fm(a_b + c_, 0) + r"""$, $\sigma=""" + fm(SIG_BASE, 0) + r"""\MPa$ con la misma sección neta (""" + pct(U_BASE) + r""") """ + estado(U_BASE) + r""".
\textbf{Placa base, momento del tope.} Cota con todo $M$ en el ancho de 420: $\sigma=""" + fm(SIG_BASE_G, 0) + r"""\MPa\le195{,}8$ (""" + pct(U_BASE_G) + r""") """ + estado(U_BASE_G) + r""".

\textbf{Arista sobre el patín (no verificado).} El apriete $k\,F_p$ apoya en una arista sobre el ala inclinada del riel: es un contacto en línea que asienta localmente. Ninguna de las normas del proyecto da el criterio. El asiento puede bajar el pretensado; se pide reapretar al par después de la primera llegada al tope y en cada mudanza.

% =====================================================================
\section{Poste, tacos y filetes}
% =====================================================================
Lado seguro: un solo taco toma toda $F$ (testera que llega cruzada).

\textbf{Poste} (1¼″, """ + fm(L_POST, 0) + r"""\,mm de base): $M=""" + fm(M_P / 1e6, 2) + r"""$\,kN·m. El contacto con la testera está en $z=""" + fm(Z_CONT, 0) + r"""$ y el eje del poste en 170: torsión $T=F\,e$, $e=""" + fm(E_T, 0) + r"""$\,mm. Shigley ec. (3-40): $\tau_t=\frac{T}{b\,c^2}\left(3+\frac{1{,}8}{b/c}\right)=""" + fm(TAU_T, 1) + r"""\MPa$.
\[
\sigma=\frac{M}{t\,L^2/6}=""" + fm(SIG_P, 1) + r"""\MPa;\ \ \tau=1{,}5\frac{V}{t\,L}+\tau_t=""" + fm(TAU_P + TAU_T, 1) + r"""\MPa\]\[\sigma_{cp}=\sqrt{\sigma^2+3\tau^2}=""" + fm(SIG_CP, 1) + r"""\le195{,}8\MPa\quad(\resultado{""" + pct(U_POST) + r"""})
\]
\textbf{Filetes poste--placa base} (2 de """ + fm(A_FIL, 0) + r"""\,mm, $a=""" + fm(a_g, 2) + r"""$). ISO §6.1 con tabla 10 (Fe 360, caso III, filete 141\,MPa):
\[
\sigma_\perp=""" + fm(SIG_W, 1) + r"""\MPa;\ \ \tau_\parallel=""" + fm(TAU_W, 1) + r"""\MPa;\ \ \sigma_{wcp}=""" + fm(SIG_WCP, 1) + r"""\le195{,}8\MPa\quad(\resultado{""" + pct(U_W) + r"""})\quad""" + estado(U_W) + r"""
\]
Shigley §9-4 (tabla 9-2, caso 2): $\tau=""" + fm(TAU_SH, 1) + r"""\MPa$ contra su admisible de tabla 9-4, $0{,}30\,S_{ut}=0{,}30\cdot482=144{,}6\MPa$ (E70): """ + pct(U_SH) + r""".

\textbf{Taco--poste.} El taco apoya por contacto en el canto del poste ($\sigma=F/(t\,h)=""" + fm(SIG_CANTO, 1) + r"""\MPa$, """ + pct(U_CANTO) + r"""). Los 2 filetes verticales de 100\,mm a cada lado del canto toman el momento $F\,e$ como un par separado $t$: $f=""" + fm(F_FIL_T / 1e3, 1) + r"""$\,kN por filete, $\sigma=""" + fm(SIG_WT, 1) + r"""\MPa$ contra 141\,MPa (""" + pct(U_WT) + r""") """ + estado(U_WT) + r""".

% =====================================================================
\section{Contacto con la testera}
% =====================================================================
Cada taco ($100\times100$) cae con """ + fm(B_CONT, 0) + r"""\,mm sobre la cara frontal, frente al alma. Presión media: $""" + fm(SIG_CONT, 1) + r"""\MPa$. Lado seguro, todo $F$ por el canto del alma de 5/8″: $\sigma=F/(15{,}875\cdot100)=""" + fm(SIG_ALMA, 1) + r"""\MPa\le195{,}8$ (""" + pct(U_ALMA) + r""") """ + estado(U_ALMA) + r""". Cierra S-T01.

% =====================================================================
\section{Bulones, tuerca y rosca}
% =====================================================================
\textbf{Especificación.} ISO 7412 M20 10.9, tuerca ISO 4775 ($m=18$), 2 arandelas ISO 7416 (familia de bulones del proyecto). Agarre $31{,}75+12{,}7+31{,}75+2\cdot4=""" + fm(LG, 1) + r"""$\,mm; largo mínimo con la tuerca y 2 hilos libres: """ + fm(L_BUL_MIN, 1) + r"""\,mm $\Rightarrow$ \textbf{M20×""" + fm(L_BUL, 0) + r"""}. Pretensado 155\,kN, par 610\,N·m (ISO tabla 14). Bulones y tuercas nuevos en cada mudanza (D-09).

\textbf{Barrido de rosca (I-6).} Que rompa antes el bulón: $F_{rot}=A_s\,R_m=245\cdot1040=""" + fm(F_ROT / 1e3, 1) + r"""$\,kN. Áreas de corte por mm de engrane (VDI 2230, fuente secundaria, igual que la memoria BPJ):
\[
A_{SN}=\frac{\pi d\,[P/2+(d-d_2)\tan30^\circ]}{P}=""" + fm(A_SN, 1) + r"""\,\tfrac{\text{mm}^2}{\text{mm}}\ (\text{tuerca})\]\[A_{SG}=\frac{\pi d_3\,[P/2+(d_2-d_3)\tan30^\circ]}{P}=""" + fm(A_SG, 1) + r"""\,\tfrac{\text{mm}^2}{\text{mm}}\ (\text{bulón})
\]
Rosca del bulón: $L_{req}=F_{rot}/(0{,}6\,R_m\,A_{SG})+P=""" + fm(L_REQ_B, 1) + r"""\,\text{mm}\le m=18$ (\resultado{""" + pct(U_ROSCA_B) + r"""}) """ + estado(U_ROSCA_B) + r""". Rosca de la tuerca: con $m=18$ hace falta un material de $F_u\ge F_{rot}/(0{,}6\,A_{SN}\,(m-P))=""" + fm(FU_TUERCA_MIN, 0) + r"""\MPa$. Una tuerca clase 10 de ISO 4775 es de acero templado y revenido, muy por encima; se pide el certificado del lote (S-T05). Fuerza máxima en el bulón: $F_p+\Delta N=""" + fm(F_MAX_B / 1e3, 1) + r"""$\,kN, """ + pct(U_ROT) + r""" de $F_{rot}$.

% =====================================================================
\section{Posición del tope en el riel}
% =====================================================================
La vía pide la rueda a $\ge1{,}0$\,m del extremo del riel (S-006). Con la testera contra el tope la rueda queda """ + fm(X_RUEDA_FRENTE, 0) + r"""\,mm detrás de la cara del taco: \textbf{la cara del taco va a $\ge""" + fm(X_MIN_EXTREMO, 0) + r"""$\,mm del extremo del riel}, y la placa base ocupa los 400\,mm siguientes hacia el puente, en un tramo sin durmiente con 60\,mm libres bajo el patín (S-T02, aceptado por el responsable el 13/12). El puente estacionado de S-012 (testera a 0,50\,m del extremo) queda por dentro del tope: S-012 pasa a $\ge""" + fm(X_MIN_EXTREMO, 0) + r"""$\,mm más el recorrido del final de carrera.

% =====================================================================
\section{Control CIRSOC 301 (lado a lado)}
% =====================================================================
Cargas con $\nu=1{,}2$: $F_u=""" + fm(FU / 1e3, 1) + r"""$\,kN. Deslizamiento J.3.8: $R_{str}=D_u\,\mu\,h_f\,T_b\,N_s$ con $D_u=1{,}13$, $\mu=0{,}30$, $h_f=1$, $T_b=178$\,kN (tabla J.3.1), $N_s=2$, $\phi=1{,}0$, por $k$ y por $k_{sc}=1-T_u/(D_u\,T_b)=""" + fm(KSC_TRAS, 3) + r"""$ en cada bulón trasero (J.3.9): $\sum\phi R_{str}=""" + fm(sum(RSTR) / 1e3, 1) + r"""$\,kN, uso """ + pct(U_CIR_DESL) + r"""; con el apriete real del proyecto (155\,kN) """ + pct(U_CIR_DESL_155) + r""". Filete J.2 ($\phi=0{,}75$, $0{,}6\,F_{EXX}$, E70 de R-16): """ + pct(U_CIR_W) + r""".
"""
B['TABLA_RESUMEN'] = [fila('Fuerza de diseño', f"{fm(F/1e3,1)} kN ($\\mu\\sum P$, sin $\\nu$)", '—'),
                      fila('Deslizamiento, $k$ nominal / peor', f"{pct(U_DESL)} / {pct(U_DESL_LO)}", estado(U_DESL_LO)), fila('Tracción adicional (tabla 16)', pct(U_NA), estado(U_NA)),
                      fila('Barra: flexión neta / corte', f"{pct(U_BAR)} / {pct(U_BAR_V)}", estado(max(U_BAR, U_BAR_V))),
                      fila('Placa base: local / global', f"{pct(U_BASE)} / {pct(U_BASE_G)}", estado(max(U_BASE, U_BASE_G))),
                      fila('Poste con torsión (§5.3)', pct(U_POST), estado(U_POST)), fila('Filetes poste–base (§6.1)', pct(U_W), estado(U_W)),
                      fila('Taco–poste: filetes / canto', f"{pct(U_WT)} / {pct(U_CANTO)}", estado(max(U_WT, U_CANTO))), fila('Canto del alma de la testera', pct(U_ALMA), estado(U_ALMA)),
                      fila('Rosca / carga del bulón', f"{pct(U_ROSCA_B)} / {pct(U_ROT)}", estado(max(U_ROSCA_B, U_ROT))),
                      fila('Arista de la barra sobre el patín', 'no verificado', '—'),
                      fila('CIRSOC: deslizamiento / filete', f"{pct(U_CIR_DESL)} / {pct(U_CIR_W)}", estado(max(U_CIR_DESL, U_CIR_W))),
                      fila('Shigley: filete poste–base', pct(U_SH), estado(U_SH)), fila('FS deslizamiento (sin $\\nu_T$)', fm(1 / (U_DESL_LO * NUT_III), 2), '—')]
B['PENDIENTES'] = ['\\item Aprobación del responsable de las interpretaciones I-1 a I-6.',
                   '\\item Asiento de la arista de la barra sobre el ala inclinada del patín: sin criterio en las normas del proyecto; reapretar después de la primera llegada al tope.',
                   '\\item Memoria de la vía: anclaje longitudinal del extremo del riel para $F$ y el par vertical $R$; tramo sin durmiente de 450\\,mm (S-T02); posición de S-012.',
                   '\\item Certificado de las tuercas ISO 4775 clase 10 (S-T05).', '\\item Final de carrera y límite de 60\\,Hz del variador (I-1): control, de terceros.',
                   '\\item Revisión independiente de esta revisión y revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{calc.py}: cargas desde \\texttt{reacciones\\_xyz\\_v19.json} (memoria de motores Rev.~2), cálculo y memoria, con autocontrol (\\texttt{assert}).']
B['CHECKLIST'] = [fila('Datos cotejados', 'RISA V19\\_V2, STEP «10.03 - Scrapper 2», DIN 536-1'), fila('Cláusulas', 'ISO y CIRSOC (11/12); Shigley (14/12)'),
                  fila('Unidades', 'N, mm, MPa'), fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho: $F\\approx\\tfrac14$ del peso del puente'),
                  fila('Revisión independiente', 'A hacer (Rev.~1)'), fila('Supuestos', 'Hecho')]
SUP = [dict(id='S-T01', dato='Almas de la testera', valor='5/8″ (15,875 mm), cara en ±156', fuente='STEP «10.03 - Scrapper 2» (13/12)', impacto='Contacto del taco', estado='cerrado'),
       dict(id='S-T02', dato='Tramo libre bajo el riel', valor='≥ 450 mm sin durmiente, ≥ 60 mm bajo el patín', fuente='Responsable 13/12', impacto='Montaje del tope', estado='cerrado'),
       dict(id='S-T03', dato='Electrodo', valor='E70 ($F_{EXX}=480$ MPa)', fuente='R-16 (13/12)', impacto='Control CIRSOC', estado='cerrado'),
       dict(id='S-T04', dato='Posición de la arista de la barra', valor='z = 90 ± 2 mm', fuente='Propuesta; juego del agujero y corte', impacto='Apriete k', estado='a verificar'),
       dict(id='S-T05', dato='Material de la tuerca ISO 4775', valor='clase 10, Fu ≥ ' + fm(FU_TUERCA_MIN, 0) + ' MPa', fuente='Certificado del lote', impacto='Barrido de la tuerca', estado='a verificar'),
       dict(id='S-5', dato='Área de corte de la rosca', valor='VDI 2230', fuente='Fuente secundaria (memoria BPJ)', impacto='Barrido', estado='a verificar'),
       dict(id='S-033', dato='Estructura del reporte RISA', valor='leída por formato', fuente='supuestos.csv', impacto='Cargas de rueda', estado='a verificar')]
build(str(HERE), 'memoria-topes-fin-via-puente-rev1', P_, B, body, dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
print(f"PT={PT} F={F/1e3:.1f} F_R0={F_R0/1e3:.1f} Fmot={F_MOT_N/1e3:.1f} k={K_PIE:.3f} [{K_LO:.3f},{K_HI:.3f}] dN={dN_TRAS/1e3:.2f} R={R_PATIN/1e3:.1f} "
      f"U: desl {U_DESL:.3f}/{U_DESL_LO:.3f} Na {U_NA:.3f} bar {U_BAR:.3f}/{U_BAR_LO:.3f} v {U_BAR_V:.3f} base {U_BASE:.3f}/{U_BASE_G:.3f} post {U_POST:.3f} w {U_W:.3f} sh {U_SH:.3f} "
      f"wt {U_WT:.3f} canto {U_CANTO:.3f} alma {U_ALMA:.3f} roscaB {U_ROSCA_B:.3f} rot {U_ROT:.3f} FuT {FU_TUERCA_MIN:.0f} Lmin {L_BUL_MIN:.1f} cir {U_CIR_DESL:.3f}/{U_CIR_DESL_155:.3f} cirw {U_CIR_W:.3f} e {E_T:.0f} UMAX {UMAX:.3f}")
