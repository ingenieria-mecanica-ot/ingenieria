"""UA-1 · Junta del larguero inferior (lengüeta EI 1/2" entre horquilla de dos chapas HI 1/4", 8 M20 10.9).
Núcleo de cálculo: geometría (STEP), demanda (RISA tal cual), estática AISC 360-22 (rige) con control ISO 5049-1 y
fatiga ISO 5049-1 §7 (clase C). Unidades internas: N, mm, MPa. Lo usa calc.py, que arma la memoria.

Coordenadas:
  - STEP: x lateral, y vertical, z a lo largo de la luz (geom.json, medido con medir.py).
  - Junta: u = z del STEP (EI del lado u < 0), v = y - y0 (y0 = eje del larguero), w lateral.
  - RISA: x = m·u con m = +1 o -1 (el signo entre STEP y RISA no está definido: se evalúan los dos y gobierna el peor).
Esfuerzos: extremo J de M639 (z = +750) y de M637 (z = -750), x = 0 (nudo sin otras barras), corridas V19_Roz
(estática, LC 8-68 y 97-132) y V19_V2 (fatiga, LC 8-17 / 1,5). En el tramo -63 < x < 63 de RISA no hay cargas:
M_y(x) = M_y(0) + V_z·x y M_z(x) = M_z(0) - V_y·x (convención de RISA, comprobada con sus extremos en ±63).
"""
import json, math, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
LIB = AQUI.parents[1] / 'lib'
sys.path.insert(0, str(LIB))
import risa, base as B, verif as V   # noqa: E402

E = 200000.0
G = json.load(open(AQUI / 'geom.json'))


def _pieza(clave, lado=None):
    out = [p for p in G if clave in p['pieza']]
    return out if lado is None else [p for p in out if (p['caja'][0] + p['caja'][3]) / 2 * lado > 0]


# ------------------------------------------------------------------ geometría medida (STEP)
EI = _pieza('EI_EI')[0]
HI = sorted(_pieza('HI_HI'), key=lambda p: p['caja'][0])
LIE, LIH = _pieza('LI-E')[0], _pieza('LI-H')[0]
Y0 = (EI['caja'][1] + EI['caja'][4]) / 2                 # eje del larguero (y)
X0 = (EI['caja'][0] + EI['caja'][3]) / 2                 # plano medio de EI (x)
T_EI = EI['caja'][3] - EI['caja'][0]
T_HI = HI[0]['caja'][3] - HI[0]['caja'][0]
B_PL = EI['caja'][4] - EI['caja'][1]                     # ancho de las chapas
U_EI = (EI['caja'][2], EI['caja'][5])                    # EI de u0 a u1
U_HI = (HI[0]['caja'][2], HI[0]['caja'][5])
U_BE, U_BH = LIE['caja'][5], LIH['caja'][2]               # bocas de los largueros
H_TUBO = LIE['caja'][4] - LIE['caja'][1]
JUEGO = (EI['caja'][0] - HI[0]['caja'][3], HI[1]['caja'][0] - EI['caja'][3])
S_HI = (HI[1]['caja'][0] + HI[1]['caja'][3]) / 2 - (HI[0]['caja'][0] + HI[0]['caja'][3]) / 2   # entre planos medios de las HI (STEP)
S_HIc = T_EI + T_HI                                       # ídem con el juego cerrado por el apriete
agu = [c for c in EI['cil'] if abs(c['r'] - 11.0) < 0.05]
D_H = 2 * agu[0]['r']
HOLES = sorted({(round(c['p'][2], 2), round(c['p'][1] - Y0, 2)) for c in agu})   # (u, v)
COLS = sorted({h[0] for h in HOLES}); ROWS = sorted({h[1] for h in HOLES})
UC = float(np.mean(COLS))                                 # centroide del grupo (u)
R_ESQ = [c['r'] for c in EI['cil'] if abs(c['r'] - 11.0) > 0.05][0]
NB = len(HOLES)
L_SOLD = (U_BE - U_EI[0], U_HI[1] - U_BH)                 # largo de chapa dentro de cada larguero
L_HISOLA = U_BH - U_EI[1]                                  # tramo con las HI solas (EI terminó, larguero H no empezó)
L_EISOLA = U_HI[0] - U_BE                                  # tramo con EI sola

# bulón M20 10.9 (ISO 7412) y arandelas (STEP); propiedades
D_B = 20.0
A_B = math.pi * D_B ** 2 / 4                               # área nominal del vástago (AISC J3.7)
A_S = 245.0                                                # sección resistente (ISO 5049-1 t.14)
RP02 = 900.0                                               # ISO 5049-1 §6.3.1.3 (clase 10.9)
F_PRE = 155.0e3                                            # precarga, ISO 5049-1 t.14 (decisión del 9 dic)
H_ARA = 4.0
L_G = 2 * T_HI + T_EI + 2 * H_ARA                          # agarre con el juego cerrado

# materiales (D-94)
FY, FU = B.FY_F24, B.FU_F24
FYT, FUT = B.FY_TUBO, B.FU_TUBO
T_TUBO = 6.35; T_TUBO_D = B.K_T * T_TUBO
# AISC 360-22 t.J3.2: M20 10.9 con Rm mín. 1000 MPa (ISO 5049-1 §6.3.1.3) -> Grupo 144 (I-UA1-02)
FNT, FNV = 750.0, 450.0
MU = 0.30; DU = 1.00; HF = 1.0; NS = 2                     # AISC J3.9 (I-UA1-01)
MU_ISO = 0.30
NU_T = {'I': 1.4, 'II': 1.25, 'III': 1.1}                  # ISO 5049-1 t.13
PHI_T15 = [(0.5, .43), (1, .42), (1.5, .40), (2, .38), (2.5, .36), (3, .33)]   # ISO 5049-1 t.15
PHI_ISO = float(np.interp(L_G / D_B, *zip(*PHI_T15)))
H_W = 5.0                                                  # cateto de los filetes en las ranuras (S-UA1-01)
LEV_COL = COLS[1] - COLS[0]


def contorno(pieza):
    """Contorno de la cara mayor (lib/step_chapas.json) en (u, v)."""
    d = json.load(open(LIB / 'step_chapas.json'))
    c = [x for x in d if x['pieza'].endswith(pieza) and abs(x['contorno'][0][0] - X0) < 20][0]['contorno']
    return np.array([(p[2], p[1] - Y0) for p in c])


POLY = {'EI': contorno('EI_EI'), 'HI': contorno('HI_HI')}


# ------------------------------------------------------------------ distancia libre l_c (AISC J3.11)
def _ray_poly(p, d, P):
    best = np.inf
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a; M = np.array([d, -e]).T
        if abs(np.linalg.det(M)) < 1e-12:
            continue
        t, s = np.linalg.solve(M, a - p)
        if t > 1e-9 and -1e-9 <= s <= 1 + 1e-9:
            best = min(best, t)
    return best


def _ray_circ(p, d, c, r):
    f = p - c; b = f @ d; cc = f @ f - r * r; disc = b * b - cc
    if disc < 0:
        return np.inf
    t = -b - math.sqrt(disc)
    return t if t > 0 else np.inf


ANG = np.radians(np.arange(0, 360, 1.0))


def _lc_tabla(pl):
    T = {}
    for h in HOLES:
        p = np.array(h, float); row = []
        for a in ANG:
            d = np.array([math.cos(a), math.sin(a)])
            t = _ray_poly(p, d, POLY[pl]) - D_H / 2
            for o in HOLES:
                if o != h:
                    t = min(t, _ray_circ(p, d, np.array(o, float), D_H / 2) - D_H / 2)
            row.append(t)
        T[h] = np.array(row)
    return T


LC_T = {pl: _lc_tabla(pl) for pl in ('EI', 'HI')}


def lc(pl, h, fu, fv):
    """Distancia libre en la dirección de la fuerza, en los dos sentidos (el sentido no está definido): la menor."""
    a = math.degrees(math.atan2(fv, fu)) % 360
    i = int(round(a)) % 360
    T = LC_T[pl][h]
    idx = [(i + k) % 360 for k in (-1, 0, 1)] + [(i + 180 + k) % 360 for k in (-1, 0, 1)]
    return float(T[idx].min())


# ------------------------------------------------------------------ secciones de chapa
def sec_rect(b, t):
    return dict(A=b * t, Sz=t * b ** 2 / 6, Sy=b * t ** 2 / 6, Zz=t * b ** 2 / 4, Zy=b * t ** 2 / 4)


def sec_neta(t):
    An = (B_PL - len(ROWS) * D_H) * t
    In = t * B_PL ** 3 / 12 - sum(t * D_H ** 3 / 12 + t * D_H * v ** 2 for v in ROWS)
    return dict(A=An, Sz=In / (B_PL / 2), Sy=(B_PL - len(ROWS) * D_H) * t ** 2 / 6, I=In)


SG_EI, SG_HI = sec_rect(B_PL, T_EI), sec_rect(B_PL, T_HI)
SN_EI, SN_HI = sec_neta(T_EI), sec_neta(T_HI)
SY_PAQ = (B_PL - len(ROWS) * D_H) * (T_EI + 2 * T_HI) ** 2 / 6
J_B = sum((u - UC) ** 2 + v ** 2 for u, v in HOLES)
SY2 = sum(v ** 2 for _, v in HOLES)


# ------------------------------------------------------------------ demanda
def fuerzas(v, x):
    """v = extremo de RISA en x = 0 (N, Vy, Vz, T, My, Mz) [kN, kN·m]; devuelve en N y N·mm en la abscisa x [mm] de RISA."""
    N, Vy, Vz, T, My, Mz = v
    return dict(P=-N * 1e3, N=N * 1e3, Vy=Vy * 1e3, Vz=Vz * 1e3, T=T * 1e6,
                My=(My + Vz * x / 1e3) * 1e6, Mz=(Mz - Vy * x / 1e3) * 1e6)


def bulones(v, m, sM):
    """Fuerzas por bulón (ν incluido): por plano de corte (vector en u, v), total sobre EI y tracción externa."""
    f = fuerzas(v, m * UC)
    Mz = sM * f['Mz']
    c = abs(f['My']) / (S_HIc * NB)                          # cupla de My entre EI y el par de HI, por bulón y plano
    out = []
    for (u, w) in HOLES:
        ru = m * (u - UC)                                    # abscisa de RISA relativa al centroide
        fx = f['N'] / NB - Mz * w / J_B
        fy = f['Vy'] / NB + Mz * ru / J_B
        fu = m * fx                                          # componente en u (STEP)
        pl = [math.hypot(fu / 2 + s * c, fy / 2) for s in (1, -1)]
        k = int(np.argmax(pl))
        tr = abs(f['Vz']) / NB + abs(f['T']) * abs(w) / SY2 + abs(f['My']) / (LEV_COL * len(ROWS))
        out.append(dict(h=(u, w), fu=fu, fv=fy, F=math.hypot(fu, fy), Vp=max(pl), hu=fu / 2 + (1, -1)[k] * c, hv=fy / 2, Nt=tr))
    return f, c, out


def corridas(datos):
    return {p: risa.corrida(p, datos) for p in risa.POS}


BARRA = {'z+750': 'M639', 'z-750': 'M637'}
TUBOS = {'z+750': ('M407', 'M408'), 'z-750': ('M410', 'M409')}   # larguero del lado x<0 y x>0


# ------------------------------------------------------------------ chequeos (una combinación cada uno)
def chequeos(v, cs, m, sM):
    nu = B.NU[cs]
    f0, c, bl = bulones(v, m, sM)
    R = {}
    # bulón: corte, tracción, interacción (AISC J3.7, J3.8)
    b = max(bl, key=lambda r: r['Vp'])
    phiRv = 0.75 * FNV * A_B
    R['B_corte'] = dict(dcr=b['Vp'] / phiRv, dem=b['Vp'], cap=phiRv, b=b, c=c)
    bt = max(bl, key=lambda r: r['Nt'])
    phiRt = 0.75 * FNT * A_B
    R['B_trac'] = dict(dcr=bt['Nt'] / phiRt, dem=bt['Nt'], cap=phiRt, b=bt)
    best = None
    for r in bl:
        frv = r['Vp'] / A_B
        Fnt_ = min(FNT, 1.3 * FNT - FNT / (0.75 * FNV) * frv)
        u = r['Nt'] / (0.75 * Fnt_ * A_B)
        if best is None or u > best['dcr']:
            best = dict(dcr=u, dem=r['Nt'], cap=0.75 * Fnt_ * A_B, frv=frv, Fnt_=Fnt_, b=r)
    R['B_int'] = best
    # deslizamiento AISC J3.9 + J3.10 (por plano) y control ISO 5049-1 §6.3.1 / §6.3.2
    best = None
    for r in bl:
        ksc = max(0.0, 1 - r['Nt'] / (DU * F_PRE * 1))
        phiRn = 1.0 * MU * DU * HF * F_PRE * 1 * ksc
        u = r['Vp'] / phiRn
        Tc, Nc = r['Vp'] / nu, r['Nt'] / nu
        Ta = (F_PRE - Nc) * MU_ISO * 1 / NU_T[cs]
        if best is None or u > best['dcr']:
            best = dict(dcr=u, dem=r['Vp'], cap=phiRn, ksc=ksc, b=r, Tc=Tc, Nc=Nc, Ta=Ta, Uiso=Tc / Ta,
                        FSiso=(F_PRE - Nc) * MU_ISO / Tc)
    R['B_desl'] = best
    Na = 0.12 * RP02 * A_S / (nu * PHI_ISO)
    R['B_Na'] = dict(dcr=bt['Nt'] / nu / Na, dem=bt['Nt'] / nu, cap=Na)
    # aplastamiento y desgarro (AISC J3.11a, deformación considerada)
    for pl, t in (('EI', T_EI), ('HI', T_HI)):
        best = None
        for r in bl:
            fu_, fv_ = (r['fu'], r['fv']) if pl == 'EI' else (r['hu'], r['hv'])
            F = math.hypot(fu_, fv_)
            l = lc(pl, r['h'], fu_, fv_)
            Rn = min(2.4 * D_B * t * FU, 1.2 * l * t * FU)
            u = F / (0.75 * Rn)
            if best is None or u > best['dcr']:
                best = dict(dcr=u, dem=F, cap=0.75 * Rn, lcl=l, t=t, b=r, apl=2.4 * D_B * t * FU, des=1.2 * l * t * FU)
        R['AP_' + pl] = best
    # bloque de corte (J4.3), tracción P
    P = f0['P']
    for pl, t, utip, ucol in (('EI', T_EI, U_EI[1], COLS[0]), ('HI', 2 * T_HI, U_HI[0], COLS[1])):
        Lg = abs(utip - ucol); nh = len(COLS) - 0.5
        Agv = 2 * Lg * t; Anv = 2 * (Lg - nh * D_H) * t
        AntA = ((ROWS[-1] - ROWS[0]) - (len(ROWS) - 1) * D_H) * t
        AntB = 2 * (B_PL / 2 - ROWS[-1] - D_H / 2) * t
        Rn = [min(0.6 * FU * Anv, 0.6 * FY * Agv) + FU * a for a in (AntA, AntB)]
        k = int(np.argmin(Rn))
        R['BS_' + pl] = dict(dcr=P / (0.75 * Rn[k]), dem=P, cap=0.75 * Rn[k], Lg=Lg, Agv=Agv, Anv=Anv, Ant=(AntA, AntB)[k],
                             patron='AB'[k], RnA=Rn[0], RnB=Rn[1])
    # chapas: secciones (H2), con My y Mz en la abscisa de cada sección
    def h2(fra, fbz, fby, Fa, Fb):
        return fra / Fa + fbz / Fb + fby / Fb

    best = None
    for us in (U_BE, U_HI[0]):                              # EI sola (bruta)
        f = fuerzas(v, m * us)
        s = SG_EI
        fra, fbz, fby = f['P'] / s['A'], abs(f['Mz']) / s['Sz'], abs(f['My']) / s['Sy']
        u = h2(fra, fbz, fby, 0.9 * FY, 0.9 * 1.5 * FY)
        tau = 1.5 * abs(f['Vy']) / s['A']
        siso = math.sqrt((fra + fbz + fby) ** 2 + 3 * tau ** 2)
        if best is None or u > best['dcr']:
            best = dict(dcr=u, us=us, f=f, fra=fra, fbz=fbz, fby=fby, Uiso=siso / FY, siso=siso, tau=tau)
    R['EI_bruta'] = best
    f = fuerzas(v, m * COLS[0]); s = SN_EI                   # EI neta, columna del lado de su raíz
    Ae = min(s['A'], 0.85 * SG_EI['A'])
    fra, fbz, fby = f['P'] / Ae, abs(f['Mz']) / s['Sz'], abs(f['My']) / s['Sy']
    siso = math.sqrt((fra + fbz + fby) ** 2 + 3 * (1.5 * abs(f['Vy']) / s['A']) ** 2)
    R['EI_neta'] = dict(dcr=h2(fra, fbz, fby, 0.75 * FU, 0.75 * FU), f=f, fra=fra, fbz=fbz, fby=fby, Ae=Ae, Uiso=siso / FY, siso=siso)
    fbp = abs(f['My']) / SY_PAQ                              # control: paquete EI + 2 HI apretado (I-UA1-05)
    sisop = math.sqrt((fra + fbz + fbp) ** 2 + 3 * (1.5 * abs(f['Vy']) / s['A']) ** 2)
    R['EI_neta_paq'] = dict(dcr=h2(fra, fbz, fbp, 0.75 * FU, 0.75 * FU), f=f, fra=fra, fbz=fbz, fby=fbp, Uiso=sisop / FY, siso=sisop)
    f = fuerzas(v, m * COLS[1]); s = SN_HI                   # HI neta (par), columna del lado de su raíz
    Ae = min(s['A'], 0.85 * SG_HI['A'])
    fra = (f['P'] / 2 + abs(f['My']) / S_HIc) / Ae
    fbz = abs(f['Mz']) / (2 * s['Sz'])
    siso = math.sqrt((fra + fbz) ** 2 + 3 * (1.5 * abs(f['Vy']) / (2 * s['A'])) ** 2)
    fra_s, fby_s = f['P'] / 2 / Ae, abs(f['My']) / (2 * s['Sy'])
    R['HI_neta'] = dict(dcr=h2(fra, fbz, 0, 0.75 * FU, 0.75 * FU), f=f, fra=fra, fbz=fbz, Ae=Ae, Uiso=siso / FY, siso=siso,
                        dcr_s=h2(fra_s, fbz, fby_s, 0.75 * FU, 0.75 * FU), fra_s=fra_s, fby_s=fby_s)
    best = None
    for us in (U_EI[1], U_BH):                               # HI solas (bruta), tramo de L_HISOLA
        f = fuerzas(v, m * us); s = SG_HI
        fra = (f['P'] / 2 + abs(f['My']) / S_HI) / s['A']
        fbz = abs(f['Mz']) / (2 * s['Sz'])
        Mloc = abs(f['Vz']) / 2 * L_HISOLA / 2
        fby = Mloc / s['Sy']
        u = h2(fra, fbz, fby, 0.9 * FY, 0.9 * 1.5 * FY)
        fra_s, fby_s = f['P'] / 2 / s['A'], abs(f['My']) / (2 * s['Sy'])
        u_s = h2(fra_s, fbz, fby_s, 0.9 * FY, 0.9 * 1.5 * FY)
        siso_s = math.sqrt((fra_s + fbz + fby_s) ** 2 + 3 * (1.5 * abs(f['Vy']) / (2 * s['A'])) ** 2)
        siso = math.sqrt((fra + fbz + fby) ** 2 + 3 * (1.5 * abs(f['Vy']) / (2 * s['A'])) ** 2)
        if best is None or u > best['dcr']:
            best = dict(dcr=u, us=us, f=f, fra=fra, fbz=fbz, fby=fby, Mloc=Mloc, dcr_s=u_s, fra_s=fra_s, fby_s=fby_s,
                        Uiso=siso / FY, siso=siso, Uiso_s=siso_s / FY, siso_s=siso_s)
    R['HI_sola'] = best
    R['HI_sueltas'] = dict(dcr=best['dcr_s'], Uiso=best['Uiso_s'], siso=best['siso_s'], **{k: best[k] for k in ('us', 'f', 'fra_s', 'fbz', 'fby_s')})
    # corte de las chapas (J4.2), Vy en la sección bruta de EI (la menor junto con el par de HI)
    Vy = abs(f0['Vy'])
    R['corte'] = dict(dcr=Vy / (1.0 * 0.6 * FY * SG_EI['A']), dem=Vy, cap=0.6 * FY * SG_EI['A'])
    # filetes de las chapas en las ranuras (método elástico, AISC J2.4) y pared del larguero junto al filete
    for pl in ('EI', 'HI'):
        R['W_' + pl] = soldadura(v, cs, m, sM, pl)
    return R


def lineas_sold(pl, m):
    """Filetes: dos por ranura (arriba y abajo) en EI (las dos caras) o uno por HI en su cara exterior. RISA x = m·u."""
    if pl == 'EI':
        u0, u1 = U_EI[0], U_BE; ws = (-T_EI / 2, T_EI / 2)
    else:
        u0, u1 = U_BH, U_HI[1]; ws = (-(S_HI / 2 + T_HI / 2), S_HI / 2 + T_HI / 2)
    segs = [((m * u0, vv, w), (m * u1, vv, w)) for vv in (-H_TUBO / 2, H_TUBO / 2) for w in ws]
    return segs, u0, u1


def soldadura(v, cs, m, sM, pl, comp=False):
    segs, u0, u1 = lineas_sold(pl, m)
    P_, W_ = V.lineas(segs, 60)
    cen = P_.mean(0)
    f = fuerzas(v, cen[0])
    F = np.array([f['N'], f['Vy'], f['Vz']])
    M = np.array([f['T'], sM * f['My'], f['Mz']])
    if comp:
        nrm = np.array([0, 1.0, 0])
        return V.grupo_comp(P_, W_, F, M, nrm)
    q, i, L, c = V.grupo(P_, W_, F, M)
    r = V.filete(q, H_W, cs, Fy_base=FYT, nombre=pl)
    t_pl = T_EI / 2 if pl == 'EI' else T_HI
    cap_pared = min(1.0 * 0.6 * FYT * T_TUBO_D, 0.75 * 0.6 * FUT * T_TUBO_D)
    cap_chapa = min(1.0 * 0.6 * FY * t_pl, 0.75 * 0.6 * FU * t_pl)
    r.update(L=L, u0=u0, u1=u1, cap_pared=cap_pared, cap_chapa=cap_chapa, dcr_pared=q / cap_pared, dcr_chapa=q / cap_chapa,
             F=F, M=M, xc=cen[0])
    return r


def estatica(C, excluir=()):
    """Mejor combinación por chequeo en 7 posiciones × LC × 2 reticulados × signos (m, sM)."""
    best = {}
    for p, d in C.items():
        if p in excluir:
            continue
        for lc in d['LC']:
            cs = B.caso(lc)
            if not cs:
                continue
            for ins, bar in BARRA.items():
                v = d['E'][(lc, bar, 'J')]
                for m in (1, -1):
                    for sM in (1, -1):
                        R = chequeos(v, cs, m, sM)
                        for k, r in R.items():
                            if r['dcr'] > best.get(k, dict(dcr=-1))['dcr']:
                                best[k] = dict(r, pos=p, lc=lc, caso=cs, ins=ins, m=m, sM=sM, v=v)
                            u = r.get('Uiso')
                            if u is not None and u > best.get(k + '#iso', dict(Uiso=-1))['Uiso']:
                                best[k + '#iso'] = dict(r, pos=p, lc=lc, caso=cs, ins=ins, m=m, sM=sM, v=v)
    return best


def iso_max(C, clave, campo='Uiso'):
    """Máximo del uso ISO de un chequeo sobre todas las combinaciones (para el control lado a lado)."""
    best = None
    for p, d in C.items():
        for lc in d['LC']:
            cs = B.caso(lc)
            if not cs:
                continue
            for ins, bar in BARRA.items():
                v = d['E'][(lc, bar, 'J')]
                for m in (1, -1):
                    for sM in (1, -1):
                        r = chequeos(v, cs, m, sM)[clave]
                        if best is None or r[campo] > best[campo]:
                            best = dict(r, pos=p, lc=lc, caso=cs, ins=ins, m=m, v=v)
    return best


# ------------------------------------------------------------------ fatiga (ISO 5049-1 §7, clase C)
def serie_fatiga(C2):
    """Tensiones de servicio (caso I ÷ 1,5) por punto y esquina, en las 7 posiciones × LC 8-17."""
    S = {}

    def add(k, val, p, lc):
        S.setdefault(k, []).append((val, p, lc))

    for p, d in C2.items():
        ix = {c: j for j, c in enumerate(d['LC'])}
        for lc in range(8, 18):
            for ins, bar in BARRA.items():
                v = np.array(d['E'][(lc, bar, 'J')]) / 1.5
                for m in (1, -1):
                    for s1 in (1, -1):
                        for s2 in (1, -1):
                            f = fuerzas(v, m * COLS[0]); s = SN_EI; Ae = min(s['A'], 0.85 * SG_EI['A'])
                            add(('EI_neta', ins, m, s1, s2), f['P'] / Ae + s1 * f['Mz'] / s['Sz'] + s2 * f['My'] / s['Sy'], p, lc)
                            add(('EI_neta_paq', ins, m, s1, s2), f['P'] / Ae + s1 * f['Mz'] / s['Sz'] + s2 * f['My'] / SY_PAQ, p, lc)
                            f = fuerzas(v, m * COLS[1]); s = SN_HI; Ae = min(s['A'], 0.85 * SG_HI['A'])
                            add(('HI_neta', ins, m, s1, s2), (f['P'] / 2 + s2 * f['My'] / S_HIc) / Ae + s1 * f['Mz'] / (2 * s['Sz']), p, lc)
                            f = fuerzas(v, m * U_BE); s = SG_EI
                            add(('EI_boca', ins, m, s1, s2), f['P'] / s['A'] + s1 * f['Mz'] / s['Sz'] + s2 * f['My'] / s['Sy'], p, lc)
                            f = fuerzas(v, m * U_BH); s = SG_HI
                            add(('HI_boca', ins, m, s1, s2), (f['P'] / 2 + s2 * f['My'] / S_HI) / s['A'] + s1 * f['Mz'] / (2 * s['Sz'])
                                + abs(f['Vz']) / 2 * L_HISOLA / 2 / s['Sy'] * s1, p, lc)
                    for pl in ('EI', 'HI'):
                        qn, qv = soldadura(v, 'I', m, 1, pl, comp=True)
                        add(('W_' + pl + '_t', ins, m, 1, 1), qv / (0.707 * H_W), p, lc)
                        add(('W_' + pl + '_s', ins, m, 1, 1), qn / (0.707 * H_W), p, lc)
                # larguero en el fondo de la ranura (443): estaciones de RISA en x = ±63 y ±575,5, la más cargada
                for k, tb in enumerate(TUBOS[ins]):
                    for st in (3, 4):
                        N, Vy, Vz, T, My, Mz = d['S'][tb][ix[lc], st] / 1.5
                        sec = B.SEC['120X120X6.35']
                        for s1 in (1, -1):
                            for s2 in (1, -1):
                                add(('tubo', ins, k, st, s1, s2), -N * 1e3 / sec['A'] + s1 * Mz * 1e6 / sec['Sz'] + s2 * My * 1e6 / sec['Sy'], p, lc)
    return S


FAT = {'EI_neta': ('W12 (curva W1)', 'W1', FY), 'EI_neta_paq': ('W12 (curva W1)', 'W1', FY), 'HI_neta': ('W21 (curva W2)', 'W2', FY),
       'EI_boca': ('442 (K4)', 'K4', FY), 'HI_boca': ('442 (K4)', 'K4', FY), 'tubo': ('443 (K4)', 'K4', FYT),
       'W_EI_s': ('443 (K4), $\\sigma_\\perp$', 'K4', FYT), 'W_HI_s': ('443 (K4), $\\sigma_\\perp$', 'K4', FYT),
       'W_EI_t': ('t.24, $\\tau_\\parallel$', 'tau', None), 'W_HI_t': ('t.24, $\\tau_\\parallel$', 'tau', None)}


def fatiga(C2):
    S = serie_fatiga(C2)
    out = {}
    for k, L in S.items():
        v = np.array([a for a, _, _ in L])
        tipo, grp, fy = FAT[k[0]]
        capf = (lambda kp, sm: V.tau_D(kp)) if grp == 'tau' else (lambda kp, sm: B.sigma_D('C', grp, kp, sm, fy))
        smax, sotro, kap, i = B.ciclo_lc(v, [c for _, _, c in L], capf)   # batch por combinación
        if grp == 'tau':
            sd = V.tau_D(kap)
        else:
            sd = B.sigma_D('C', grp, kap, smax, fy)
        u = abs(smax) / sd
        if u > out.get(k[0], dict(dcr=-1))['dcr']:
            out[k[0]] = dict(dcr=u, smax=smax, sotro=sotro, kappa=kap, sD=sd, pos=L[i][1], lc=L[i][2], ins=k[1], tipo=tipo, grp=grp)
    return out
