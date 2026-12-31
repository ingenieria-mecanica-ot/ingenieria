"""UA-7 · Brida del refuerzo diagonal a la testera (BSR): placa G ½″ sobre base UT 1¼″ roscada F-36, 6 M20 10.9.

Cálculo completo de la memoria (formato C). Guarda resultados.json; memoria.py arma el .tex.
Unidades internas: N, mm, MPa (N·mm para momentos). RISA entrega kN y kN·m.

Fuentes:
  - Geometría: STEP 10.03 (7 dic 2026): contornos de puente/lib/step_chapas.json (BSR-G, BSR-UT, BSR-G-G1, N1),
    caja orientada del tubo «Refuerzo 80x80x6.35» (step_solidos.json) y caras cilíndricas de agujeros y bulones
    (medidas con OCP en la sesión: G Ø22, UT Ø17,5 roscado, bulón M20×60 en el STEP, arandela de 4 mm; bulón adoptado M20×45 ISO 7412, D-114).
  - Esfuerzos: RISA V19_Roz (estática, LC 8–68 y 97–132) y V19_V2 (fatiga, LC 8–17 ÷ 1,5); extremo J de las barras
    M265 (nudo N4) y M272 (nudo N3), grupo «1_Refuerzo Puente C80», con puente/lib/nudo.py.
  - Normas leídas en la sesión (15 dic 2026): AISC 360-22 D2, t.D3.1 (caso 5), F11, J2.2b (t.J2.4), J2.4 (J2-4, t.J2.5),
    J3.3, J3.4 (t.J3.4M), J3.5, J3.6, J3.7 (t.J3.2), J3.8 (J3-3a), J3.9 (J3-4), J3.10 (J3-5a), J3.11a (J3-6a, J3-6c),
    J4.1–J4.4; ISO 5049-1 §6.1 t.10, §6.3.1 (t.12–t.14), §6.3.2 (t.15), §7.3 (t.18 444, 448, 451; t.21; t.24).
"""
import json, math, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
import risa, nudo as ND, base as B, verif as V  # noqa: E402

# ------------------------------------------------------------------ geometría (STEP → ejes locales)
# Ejes locales de la brida (los de RISA): x = luz, y = vertical (arriba +), z = lateral (hacia afuera +).
# Origen: centro del grupo de bulones en el plano de contacto G–UT (STEP: x 1212, y −743,2, z ∓10 369).
# Correspondencia: x_loc = z_S − z_c, y_loc = y_S + 743,2, z_loc = x_S − 1212. La brida es simétrica respecto de su
# plano x_loc = 0 (bulones, G1 y N1), por lo que la correspondencia de signo de la luz entre RISA y el STEP no cambia nada.
Y0, ZC, XC = -743.2, -10369.0, 1212.0
D, P_ROSCA = 20.0, 2.5                    # M20×2,5
DH = 22.0                                 # agujero de G Ø22 (medido) = estándar M20 (AISC t.J3.3M)
DH_UT = 17.5                              # agujero roscado de UT (medido, diámetro de mecha)
BUL = [(x, z) for x in (-80.0, 80.0) for z in (-80.0, 0.0, 80.0)]   # (x_loc, z_loc) medidos
N_B = len(BUL)
T_G, T_UT, T_G1, T_N1, T_ARAND = 12.70, 31.75, 12.69, 12.69, 4.0  # espesores medidos (STEP)
T_TAPA = 15.9                             # tapa de la testera bajo UT (STEP: y −790,9 a −775,0)
G_HALF, G_R = 110.0, 31.75                # G y UT: 220 × 220 con esquinas R 31,75 (centros de arco a ±78,25)
LB = 45.0                                 # largo del bulón bajo cabeza: M20×45 ISO 7412 (D-114)
PROTR = LB - T_ARAND - T_G - T_UT         # negativo: la punta queda dentro de UT y la tapa de la testera no se agujerea
L_E = LB - T_ARAND - T_G - 2 * P_ROSCA    # engrane: largo dentro de UT menos un paso de entrada y uno de punta
LG = T_ARAND + T_G                        # largo de apriete: arandela + G (la rosca resiste en UT)
# G1 (plano x_loc = ±6,35) en coordenadas (z_loc, y_loc), del contorno del STEP
G1_POLI = [(-74.8, 127.9), (-74.8, 12.7), (70.0, 12.7), (70.0, 151.6), (12.0, 151.6)]
X_G1 = 6.35                                # semiespesor de G1 (caras en x_loc = ±6,35)
# N1: dos chapas 65 × 65 (despunte 10) en z_loc 46,3–59,0 (STEP x 1258,3–1271,0), una a cada lado de G1
N1_Z = (46.3, 59.0)
N1_X = (16.4, 71.4)                        # tramo soldado a G de cada N1 (|x_loc|), descontado el despunte
# Tubo 80×80×6,35 (caja orientada del STEP): eje hacia arriba a = (0; 0,96474; −0,2632); extremo inferior a escuadra
A_TUBO = np.array([0.0, 0.96474, -0.2632]); A_TUBO /= np.linalg.norm(A_TUBO)
N_TUBO = np.array([0.0, 0.2632, 0.96474]); N_TUBO /= np.linalg.norm(N_TUBO)
C_TUBO_S = np.array([1018.28, -8.36]); L_TUBO = 1395.63         # centro (x_S, y_S) y largo
E_S = C_TUBO_S - L_TUBO / 2 * np.array([-0.2632, 0.96474])    # extremo inferior (x_S, y_S)
E_TUBO = np.array([0.0, E_S[1] - Y0, E_S[0] - XC])            # en ejes locales
B_TUBO, T_TUBO = 80.0, 6.35
H_FIL = 6.0                                # filetes de chapas de nudo (D-94)
H_UT = 8.0                                 # filete base UT – tapa de la testera (adoptado, común a BLT, BS y BSR)


def largo_ranura():
    """Largo soldado del tubo sobre G1: del extremo del tubo al borde superior de G1 (normal al eje), medido sobre el eje."""
    P = np.array([0.0, 151.6, 12.0])        # vértice (z 12; y 151,6) del borde inclinado de G1
    return float((P - E_TUBO) @ A_TUBO)


LW = largo_ranura()


def cuerda_G1(p0, u):
    """Largo de la intersección de la recta p0 + s·u (plano z–y) con el polígono G1."""
    pts = np.array(G1_POLI); ss = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        M = np.array([u, a - b]).T
        if abs(np.linalg.det(M)) < 1e-12:
            continue
        s, t = np.linalg.solve(M, a - p0)
        if -1e-9 <= t <= 1 + 1e-9:
            ss.append(s)
    return max(ss) - min(ss)


# ------------------------------------------------------------------ grupos de filetes (ejes locales)
def g_tubo():
    segs = []
    for sn in (1, -1):
        p0 = E_TUBO + sn * B_TUBO / 2 * N_TUBO
        for x in (-X_G1, X_G1):
            a = p0 + np.array([x, 0, 0]); segs.append((a, a + LW * A_TUBO))
    return segs


def g_base():
    """Dos filetes de G1 sobre G; los de las N1 existen pero no se cuentan (lado seguro)."""
    return [((x, 12.7, -74.8), (x, 12.7, 70.0)) for x in (-X_G1, X_G1)]


def g_ut():
    a = G_HALF - G_R; y = -T_UT
    return [((-a, y, G_HALF), (a, y, G_HALF)), ((-a, y, -G_HALF), (a, y, -G_HALF)),
            ((G_HALF, y, -a), (G_HALF, y, a)), ((-G_HALF, y, -a), (-G_HALF, y, a))]


GRUPOS = {'W1': dict(segs=g_tubo(), h=H_FIL, nrm=(1.0, 0, 0), caso18='448', Fy=B.FY_TUBO,
                     nombre='Filetes tubo–G1'),
          'W2': dict(segs=g_base(), h=H_FIL, nrm=(0, 1.0, 0), caso18='451', Fy=B.FY_F24,
                     nombre='Filetes G1 – G'),
          'W3': dict(segs=g_ut(), h=H_UT, nrm=(0, 1.0, 0), caso18='444', Fy=B.FY_F24,
                     nombre='Filete UT – tapa de la testera')}
for g in GRUPOS.values():
    g['P'], g['ds'] = V.lineas(g['segs'], 60)
    g['L'] = float(g['ds'].sum()); g['c'] = (g['P'] * g['ds'][:, None]).sum(0) / g['L']
P_APP = GRUPOS['W1']['c']                 # punto de aplicación de las acciones del extremo de la barra (I-UA7-1)


def campo(g, F, M_app):
    """q(r) [N/mm] en cada punto del grupo, momentos llevados al baricentro del grupo."""
    P, w, c = g['P'], g['ds'], g['c']
    Mc = np.asarray(M_app) + np.cross(P_APP - c, F)
    r = P - c
    K = sum(wi * (ri @ ri * np.eye(3) - np.outer(ri, ri)) for ri, wi in zip(r, w))
    return np.asarray(F) / g['L'] + np.cross(np.linalg.pinv(K) @ Mc, r)


# ------------------------------------------------------------------ materiales y bulón
FU_B, RM_MAX = 1000.0, 1200.0              # 10.9: Rm 1000–1200 MPa (ISO 5049-1 §6.3.1.3)
RP_B = 900.0                               # Rp0,2 (ISO 5049-1 §6.3.1.3)
AB = math.pi * D ** 2 / 4; AS = 245.0      # área nominal y resistente (ISO 5049-1 t.14)
FNT, FNV = 0.75 * FU_B, 0.450 * FU_B       # AISC t.J3.2, «threaded parts», rosca en el plano de corte
TB = 179.0e3                               # pretensado mínimo AISC 360-22 t.J3.1M, M20 grupo 150 (D-126)
DU = 1.13                                  # AISC 360-22 J3.9
F_ISO = 155.0e3                            # fuerza de cálculo de la ISO 5049-1 t.14 (solo control)
MU = 0.30; HF = 1.0; NS = 1
FY_UT = 345.0; FU_UT = B.FU_F36            # F-36, 16 < e ≤ 40 mm (IRAM-IAS U 500-503 t.1) — dato común de UA-5/UA-6
NU_T = {'I': 1.4, 'II': 1.25, 'III': 1.1}  # ISO t.13
PHI_ISO = float(np.interp(LG / D, [0.5, 1.0], [0.43, 0.42]))   # ISO t.15, interpolado
# rosca: perfil básico M20×2,5
D2 = D - 0.649519 * P_ROSCA; D1 = D - 1.082532 * P_ROSCA
ASN_MM = math.pi * D * (P_ROSCA / 2 + (D - D2) * math.tan(math.radians(30))) / P_ROSCA     # mm²/mm, interna (en d)
ASB_MM = math.pi * D1 * (P_ROSCA / 2 + (D2 - D1) * math.tan(math.radians(30))) / P_ROSCA   # mm²/mm, externa (en D1)


# ------------------------------------------------------------------ demanda
def ejes_fisicos():
    """Ejes locales del tubo real (STEP) con la convención de RISA (x de I arriba a J abajo)."""
    x = -A_TUBO
    z = np.cross(x, [0, 1.0, 0]); z /= np.linalg.norm(z)
    return x, np.cross(z, x), z


EJ_B = ejes_fisicos()


def accion(d, lc, b, var):
    """(F, M) del extremo J del refuerzo sobre la brida, en ejes locales [N, N·mm].
    var 'A': direcciones de RISA; var 'B': esfuerzos locales de RISA sobre los ejes del tubo real (STEP)."""
    v, F, M = ND.extremo(d, lc, b)
    if var == 'B':
        x, y, z = EJ_B
        F = v[0] * x + v[1] * y + v[2] * z          # extremo J: sg = +1
        M = v[3] * x + v[4] * y + v[5] * z
    return np.asarray(F) * 1e3, np.asarray(M) * 1e6, v


def bulones(F, M_app):
    """Tracción t_i y corte v_i (vector x–z) de cada bulón: placa rígida, momentos respecto del origen."""
    M0 = np.asarray(M_app) + np.cross(P_APP, F)
    X = np.array([b[0] for b in BUL]); Z = np.array([b[1] for b in BUL])
    t = F[1] / N_B + M0[2] * X / (X ** 2).sum() - M0[0] * Z / (Z ** 2).sum()
    k = M0[1] / (X ** 2 + Z ** 2).sum()
    vx = F[0] / N_B + k * Z; vz = F[2] / N_B - k * X
    return t, np.stack([vx, vz], 1), M0


# ------------------------------------------------------------------ geometría de agujeros: lc en la dirección de la fuerza
def borde_G(n=720):
    a = G_HALF - G_R; pts = []
    for cx, cz, a0 in ((a, a, 0), (-a, a, 90), (-a, -a, 180), (a, -a, 270)):
        for th in np.radians(np.linspace(a0, a0 + 90, n // 4)):
            pts.append((cx + G_R * math.cos(th), cz + G_R * math.sin(th)))
    return np.array(pts)


BORDE = borde_G()


def lc_dir(i, u, dh):
    """Distancia libre desde el borde del agujero i, en la dirección u (x, z), al borde de la chapa o de otro agujero."""
    c = np.array(BUL[i]); u = np.asarray(u) / np.linalg.norm(u)
    best = np.inf
    P = BORDE; Q = np.roll(P, -1, 0)
    for a, b in zip(P, Q):
        Mx = np.array([u, a - b]).T
        if abs(np.linalg.det(Mx)) < 1e-12:
            continue
        s, t = np.linalg.solve(Mx, a - c)
        if s > 0 and -1e-9 <= t <= 1 + 1e-9:
            best = min(best, s)
    for j, cj in enumerate(BUL):
        if j == i:
            continue
        w = np.array(cj) - c; s0 = w @ u; perp2 = w @ w - s0 ** 2
        if s0 > 0 and perp2 < (dh / 2) ** 2:
            best = min(best, s0 - math.sqrt((dh / 2) ** 2 - perp2))
    return best - dh / 2


# ------------------------------------------------------------------ chequeos (cada uno con UNA combinación)
PHI = dict(v=0.75, t=0.75, br=0.75, sl=1.00, str=0.75, bs=0.75, fl=0.90, y=0.90, r=0.75, w=0.75, vy=1.00)


def chequeos(F, M, cs):
    nu = B.NU[cs]
    t, v, M0 = bulones(F, M)
    vm = np.linalg.norm(v, axis=1)
    i_v = int(vm.argmax()); i_t = int(t.argmax())
    R = {}
    # B1 corte del bulón (J3.6)
    cap = PHI['v'] * FNV * AB
    R['B1'] = dict(dcr=vm.max() / cap, dem=vm.max(), cap=cap, i=i_v)
    # B2 tracción del bulón (J3.6)
    cap = PHI['t'] * FNT * AB
    tt = max(t.max(), 0.0)
    R['B2'] = dict(dcr=tt / cap, dem=tt, cap=cap, i=i_t)
    # B3 tracción y corte combinados (J3.7): bulón por bulón
    best = None
    for i in range(N_B):
        frv = vm[i] / AB
        fnt_p = min(1.3 * FNT - FNT / (PHI['v'] * FNV) * frv, FNT)
        cap = PHI['t'] * fnt_p * AB; dem = max(t[i], 0.0)
        r = dict(dcr=dem / cap, dem=dem, cap=cap, i=i, frv=frv, fntp=fnt_p)
        if best is None or r['dcr'] > best['dcr']:
            best = r
    R['B3'] = best
    # B4 deslizamiento (J3.9, J3.10): bulón por bulón
    best = None
    for i in range(N_B):
        ksc = max(1 - max(t[i], 0.0) / (DU * TB), 0.0)
        cap = PHI['sl'] * MU * DU * HF * TB * NS * ksc
        r = dict(dcr=vm[i] / cap if cap else np.inf, dem=vm[i], cap=cap, i=i, ksc=ksc, tu=max(t[i], 0.0))
        if best is None or r['dcr'] > best['dcr']:
            best = r
    R['B4'] = best
    # B5/B6 aplastamiento y desgarro en G y en UT (J3.11a, deformación considerada)
    for cid, tp, fu in (('B5', T_G, B.FU_F24), ('B6', T_UT, FU_UT)):
        best = None
        for i in range(N_B):
            if vm[i] < 1e-6:
                continue
            lc = lc_dir(i, -v[i] / vm[i], DH)           # la chapa empuja al bulón: el material se arranca en −v
            rn = min(1.2 * lc * tp * fu, 2.4 * D * tp * fu)
            r = dict(dcr=vm[i] / (PHI['br'] * rn), dem=vm[i], cap=PHI['br'] * rn, i=i, lcl=lc, t=tp, Fu=fu)
            if best is None or r['dcr'] > best['dcr']:
                best = r
        R[cid] = best or dict(dcr=0.0, dem=0.0, cap=1.0, i=0, lcl=30.0, t=tp, Fu=fu)
    # B7 barrido de la rosca de UT (J4.2 rotura por corte sobre el área de la rosca)
    rn_str = 0.60 * FU_UT * ASN_MM * L_E
    dem = TB + tt
    R['B7'] = dict(dcr=dem / (PHI['str'] * rn_str), dem=dem, cap=PHI['str'] * rn_str, i=i_t, tt=tt)
    # B8 bloque de corte en G (J4.3): |V| total contra el menor de los dos bloques
    Vh = math.hypot(F[0], F[2])
    R['B8'] = dict(dcr=Vh / BLOQUE['cap'], dem=Vh, cap=BLOQUE['cap'])
    # P1 flexión de G entre G1 y la fila de bulones traccionada (F11)
    mu = tt * BP
    cap = PHI['fl'] * min(B.FY_F24 * P_EF * T_G ** 2 / 4, 1.5 * B.FY_F24 * P_EF * T_G ** 2 / 6)
    R['P1'] = dict(dcr=mu / cap, dem=mu, cap=cap, tt=tt)
    # P2 G1 en la sección de Whitmore (J4.1 / J4.4)
    Nax = F @ (-A_TUBO)                 # > 0 compresión
    cap = PHI['y'] * B.FY_F24 * BW * T_G1
    R['P2'] = dict(dcr=abs(Nax) / cap, dem=Nax, cap=cap)
    # P3 G1 en su sección de base (y = 12,7): tensión normal elástica y corte
    Mb = np.asarray(M) + np.cross(P_APP - np.array([0, 12.7, (-74.8 + 70.0) / 2]), F)
    Ab = T_G1 * L_G1; Sb = T_G1 * L_G1 ** 2 / 6
    Sd = L_G1 * T_G1 ** 2 / 6               # flexión fuera del plano de G1 (alrededor de z)
    sig = abs(F[1]) / Ab + abs(Mb[0]) / Sb + abs(Mb[2]) / Sd
    tau = math.hypot(F[0], F[2]) / Ab + abs(Mb[1]) / (L_G1 * T_G1 ** 2 / 3)   # corte + torsión de la sección
    u = max(sig / (PHI['y'] * B.FY_F24), tau / (PHI['vy'] * 0.6 * B.FY_F24))
    R['P3'] = dict(dcr=u, dem=sig, cap=PHI['y'] * B.FY_F24, tau=tau, capt=PHI['vy'] * 0.6 * B.FY_F24, Mb=Mb.tolist(), Ab=Ab, Sb=Sb, Sd=Sd)
    # P4 tubo: pared a corte en la ranura (J4.2(b)) y sección neta a tracción (D2, t.D3.1 caso 5)
    q1 = campo(GRUPOS['W1'], F, M); q1m = np.linalg.norm(q1, axis=1).max()
    tdis = B.K_T * T_TUBO
    cap = B.corte(B.FY_TUBO, B.FU_TUBO) * tdis
    R['P4'] = dict(dcr=q1m / cap, dem=q1m, cap=cap)
    Nt = max(-Nax, 0.0)
    cap = PHI['r'] * B.FU_TUBO * AE_TUBO
    R['P5'] = dict(dcr=Nt / cap, dem=Nt, cap=cap)
    # W1–W3 filetes (J2.4) + control ISO t.10
    for wid, g in GRUPOS.items():
        q = campo(g, F, M); qm = float(np.linalg.norm(q, axis=1).max())
        r = V.filete(qm, g['h'], cs, Fy_base=g['Fy'])
        R[wid] = dict(dcr=r['dcr'], dem=qm, cap=r['phiRn'], Uiso=r['Uiso'], tw=r['tw'], iso=r['iso'])
    # metal base de G1 junto a los filetes: dos filetes enfrentados, cada uno con media chapa (J4.2(b); Manual parte 9, ec. 9-3)
    cap = B.corte(B.FY_F24, B.FU_F24) * T_G1 / 2
    for wid in ('W1', 'W2'):
        R[wid + 'b'] = dict(dcr=R[wid]['dem'] / cap, dem=R[wid]['dem'], cap=cap)
    # ISO §6.3: deslizamiento y tracción adicional (control)
    best = None
    na = 0.12 * RP_B * AS / (nu * PHI_ISO)        # Na del caso (ISO §6.3.2)
    for i in range(N_B):
        Ni = max(t[i], 0.0) / nu; Vi = vm[i] / nu
        ta = (F_ISO - Ni) * MU * NS / NU_T[cs]
        r = dict(dcr=max(Vi / ta, Ni / na), V=Vi, N=Ni, Ta=ta, Na=na, i=i, us=Vi / ta, un=Ni / na)
        if best is None or r['dcr'] > best['dcr']:
            best = r
    R['I1'] = best
    for k, r in R.items():
        r['nu'] = nu
    return R, dict(t=t.tolist(), v=v.tolist(), M0=M0.tolist())


# ------------------------------------------------------------------ constantes derivadas de la geometría
BP = 80.0 - X_G1 - H_FIL - D / 2           # brazo de G: cara de G1 + filete → borde del bulón (b′)
P_EF = 30.0 + 80.0 / 2                     # ancho de G por bulón extremo: borde 30 + medio paso 40
L_G1 = 70.0 + 74.8                         # largo de la base de G1
BW = min(B_TUBO + 2 * LW * math.tan(math.radians(30)), cuerda_G1(E_TUBO[[2, 1]], N_TUBO[[2, 1]]))
L_G1_LIBRE = (E_TUBO[1] - 12.7) / A_TUBO[1]   # largo libre de G1 entre G y el extremo del tubo, sobre el eje
# tubo ranurado: área neta y U (AISC D2 y t.D3.1 caso 5, rectangular)
_t = B.K_T * T_TUBO; _H = B_TUBO; _b = B_TUBO / 2
AG_TUBO = B.SEC['80X80X6.35']['A']
AN_TUBO = AG_TUBO - 2 * _t * (T_G1 + 2.0)  # ranura = espesor de G1 + 2 mm de juego (SUPUESTO S-UA7-3)
XBAR = _b - (2 * _b ** 2 + _t * _H - 2 * _t ** 2) / (2 * _H + 4 * _b - 4 * _t)
U_TUBO = 1 - XBAR / LW
AE_TUBO = AN_TUBO * U_TUBO


def bloque():
    """Bloque de corte en G (J4.3, Ubs = 1): dos bloques posibles, hacia un borde lateral (z) y hacia un borde de luz (x)."""
    t = T_G; fu, fy = B.FU_F24, B.FY_F24
    DN = DH + 2.0                         # ancho del agujero en el área neta (AISC 360-22 B4.3b)
    # hacia ±z: planos de corte en las dos filas x = ±80 (borde 30 + 160), 2,5 agujeros; tracción entre filas
    agv = 2 * (30 + 160) * t; anv = 2 * (190 - 2.5 * DN) * t; ant = (160 - DN) * t
    rz = min(0.6 * fu * anv + fu * ant, 0.6 * fy * agv + fu * ant)
    # hacia ±x: planos en las columnas extremas z = ±80 (borde 30 + 160), 1,5 agujeros; tracción en la fila, 2 agujeros
    agv2 = 2 * (30 + 160) * t; anv2 = 2 * (190 - 1.5 * DN) * t; ant2 = (160 - 2 * DN) * t
    rx = min(0.6 * fu * anv2 + fu * ant2, 0.6 * fy * agv2 + fu * ant2)
    return dict(rz=rz, rx=rx, cap=PHI['bs'] * min(rz, rx), agv=agv, anv=anv, ant=ant, agv2=agv2, anv2=anv2, ant2=ant2)


BLOQUE = bloque()


# ------------------------------------------------------------------ barrido estático + fatiga
P40 = 'RUEDA IZQ - CENTRO DERECHO'
INST = (('M265', 'N901'), ('M272', 'N902'))


def barra(d, m, n):
    return [b for b in ND.barras_en(d, n) if b['m'] == m][0]


def estatica(C):
    best, sin = {}, {}
    for p, d, lc in C.estatica():
        cs = B.caso(lc)
        for m, n in INST:
            b = barra(d, m, n)
            for var in ('A',):       # eje del modelo = eje del CAD (V23, D-129)
                F, M, v = accion(d, lc, b, var)
                R, aux = chequeos(F, M, cs)
                for cid, r in R.items():
                    rec = dict(r, pos=p, lc=lc, caso=cs, barra=m, var=var, F=F.tolist(), M=M.tolist(), v=v.tolist(), aux=aux)
                    if r['dcr'] > best.get(cid, dict(dcr=-1))['dcr']:
                        best[cid] = rec
                    if p != P40 and r['dcr'] > sin.get(cid, dict(dcr=-1))['dcr']:
                        sin[cid] = rec
    return best, sin


def fatiga(C):
    cic = B.ciclos()
    ser = {}
    for p, d, lc in C.fatiga():
        for m, n in INST:
            b = barra(d, m, n)
            for var in ('A',):       # eje del modelo = eje del CAD (V23, D-129)
                F, M, _ = accion(d, lc, b, var)
                for wid, g in GRUPOS.items():
                    q = campo(g, F, M) / B.NU['I']
                    nrm = np.asarray(g['nrm'])
                    qn = q @ nrm
                    qv = np.sqrt(np.maximum((q * q).sum(1) - qn ** 2, 0.0))
                    ser.setdefault((wid, m, var), []).append((qn, qv, p, lc))
    out, out_sin = {}, {}
    for (wid, m, var), L0 in ser.items():
        g = GRUPOS[wid]; a = 0.707 * g['h']
        for L, O in ((L0, out), ([x for x in L0 if x[2] != P40], out_sin)):
            SN = np.array([x[0] for x in L]) / a; SV = np.array([x[1] for x in L]) / a    # (combos, puntos)
            for tipo, S in (('sigma', SN), ('tau', SV)):
                for k in range(S.shape[1]):
                    smax, sotro, kap, i = B.ciclo_lc(S[:, k], [x[3] for x in L], (lambda kp, sm: V.tau_D(kp)) if tipo == 'tau' else (lambda kp, sm: B.sigma_D(cic['clase'], 'K4', kp, sm, g['Fy'])))   # batch por combinación
                    if abs(smax) < 1e-9:
                        continue
                    cap = V.tau_D(kap) if tipo == 'tau' else B.sigma_D(cic['clase'], 'K4', kap, smax, g['Fy'])
                    r = dict(dcr=abs(smax) / cap, smax=smax, sotro=sotro, kappa=kap, cap=cap, pos=L[i][2], lc=L[i][3],
                             barra=m, var=var, punto=g['P'][k].tolist())
                    key = f'{wid}-{tipo}'
                    if r['dcr'] > O.get(key, dict(dcr=-1))['dcr']:
                        O[key] = r
    return cic, out, out_sin


def geometria():
    sep = min(math.dist(a, b) for i, a in enumerate(BUL) for b in BUL[i + 1:])
    bordes = [min(G_HALF - abs(x), G_HALF - abs(z)) for x, z in BUL]
    a = G_HALF - G_R
    esq = [G_R - math.dist((x, z), (math.copysign(a, x), math.copysign(a, z))) for x, z in BUL if abs(z) > 1]
    return dict(sep=sep, borde=min(bordes), borde_esq=min(esq), lc_min_eje=min(bordes) - DH / 2,
                LW=LW, BW=BW, cuerda=cuerda_G1(E_TUBO[[2, 1]], N_TUBO[[2, 1]]), L_G1_libre=L_G1_LIBRE,
                r_G1=T_G1 / math.sqrt(12), K_max=25 * (T_G1 / math.sqrt(12)) / L_G1_LIBRE, BP=BP, P_EF=P_EF,
                PROTR=PROTR, LG=LG, PHI_ISO=PHI_ISO, D2=D2, D1=D1, ASN_MM=ASN_MM, ASB_MM=ASB_MM,
                AG_TUBO=AG_TUBO, AN_TUBO=AN_TUBO, XBAR=XBAR, U_TUBO=U_TUBO, AE_TUBO=AE_TUBO,
                E_TUBO=E_TUBO.tolist(), P_APP=P_APP.tolist(), BLOQUE=BLOQUE,
                grupos={k: dict(L=g['L'], c=g['c'].tolist(), h=g['h'], nombre=g['nombre'], caso18=g['caso18'],
                                segs=[[list(map(float, a)), list(map(float, b))] for a, b in g['segs']]) for k, g in GRUPOS.items()},
                ang_risa=None)


def jerarquia():
    """Barrido nominal de la rosca de UT contra la rotura del bulón (criterio del proyecto: el bulón rompe antes)."""
    rn_int = 0.60 * FU_UT * ASN_MM * L_E
    rn_ext = 0.60 * FU_B * ASB_MM * L_E
    bul_max = AS * RM_MAX
    le_min = bul_max / (0.60 * FU_UT * ASN_MM)
    return dict(rn_int=rn_int, rn_ext=rn_ext, bul_max=bul_max, fs=rn_int / bul_max, le_min=le_min)


def main():
    C = ND.Corridas()
    best, sin = estatica(C)
    cic, fat, fat_sin = fatiga(C)
    d = C.roz['CENTRADO']
    b = barra(d, 'M265', 'N901')
    geo = geometria()
    x, y, z = b['ejes']
    geo['ang_risa'] = math.degrees(math.acos(abs(x[1])))
    geo['ang_step'] = math.degrees(math.acos(abs(A_TUBO[1])))
    geo['N_risa'] = {n: d['N'][n] for n in ('N901', 'N47', 'N902', 'N43')}
    geo['L_risa'] = b['L']
    out = dict(estatica=best, estatica35=sin, fatiga=fat, fatiga35=fat_sin, ciclos=cic, geo=geo, jer=jerarquia(),
               cte=dict(FNT=FNT, FNV=FNV, AB=AB, AS=AS, TB=TB, DU=DU, F_ISO=F_ISO, MU=MU, FU_UT=FU_UT, FY_UT=FY_UT, H_FIL=H_FIL, H_UT=H_UT,
                        NU_T=NU_T, RP_B=RP_B, RM_MAX=RM_MAX))
    json.dump(out, open(AQUI / 'resultados.json', 'w'), indent=1, default=float)
    for k in sorted(best, key=lambda k: -best[k]['dcr']):
        r = best[k]; s = sin[k]
        print(f"{k:3s} DCR {r['dcr']:.3f} (sin 40 kN {s['dcr']:.3f})  {r['pos'][:14]:14s} LC{r['lc']:3d} {r['caso']:3s} {r['barra']} {r['var']}")
    for k in sorted(fat, key=lambda k: -fat[k]['dcr']):
        r = fat[k]
        print(f"fat {k:9s} DCR {r['dcr']:.3f} smax {r['smax']:.2f} k {r['kappa']:.2f} cap {r['cap']:.1f} ({fat_sin[k]['dcr']:.3f}) {r['var']}")
    print({k: (round(v, 2) if isinstance(v, float) else '') for k, v in geo.items() if isinstance(v, float)})
    print(out['jer'])


if __name__ == '__main__':
    main()
