"""UA-5 · Brida lateral BLT a la testera: cálculo completo (aritmética de la memoria).

Unidades: N, mm, MPa internamente; kN y kN·m en los reportes. Esfuerzos de RISA tal cual (D-46), ×ν (D-65/D-66).
Rige AISC 360-22 (D-97/D-98) para resistencias; ISO 5049-1:1994 de control (×ν contra resistencia sin dividir) y
para la fatiga (§7, clase C). Geometría medida del STEP del 24 dic 2026 (ver GEOM).
Uso: python3 calc.py  -> escribe resultados.json (lo lee memoria.py).
"""
import json, math, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import demanda as D
import base as B
import verif as V
import risa

P40 = 'RUEDA IZQ - CENTRO DERECHO'          # S-PN2: corrida con contrapeso 40 kN

# ------------------------------------------------------------------ geometría (STEP 24 dic, instancia x<0, z<0)
G = dict(
    # placa del puente BLT-G: F-24 ½″, 300 × 325, esquinas R 31,75, agujeros Ø22
    tG=12.7, bG=300.0, hG=325.0, dh=22.0, xG=(-900.0, -600.0), yG=(-1100.0, -775.0), zG=(-10196.25, -10183.55),
    # base BLT-UT: F-36 1¼″, 250 × 275, esquinas R 31,75, roscada M20
    tUT=31.75, bUT=250.0, hUT=275.0, xUT=(-875.0, -625.0), yUT=(-1100.0, -825.0), zUT=(-10228.0, -10196.25),
    R=31.75,
    # centro del grupo de bulones (centro de la base) y patrón (u lateral, v vertical) [mm]
    C=(-750.0, -962.5, -10196.25),
    pernos=[(-95.0, -72.5), (95.0, -72.5), (-95.0, 72.5), (95.0, 72.5),
            (-46.27, -107.5), (46.27, -107.5), (-46.27, 107.5), (46.27, 107.5)],
    # cordón 120×120: eje y_STEP −975 (12,5 mm debajo del centro del grupo)
    eje_cordon=(-750.0, -975.0),
    # bulón M20×45 10.9 ISO 7412 + arandela ISO 7416 (4,1 mm); cabeza en z −10167,05 (D-114)
    d=20.0, P=2.5, As=245.0, L_bulon=45.0, t_arand=4.0, t_web=15.9,
    # cartelas (½″): G1 horizontal (cruz de piso), G2 vertical (Pratt). Borde soldado a G en z −10183,55
    # tramo del borde de cada cartela que apoya sobre G (G1 sobresale de G hasta x −526,89; G2 hasta y −669,98)
    G1=dict(t=12.7, y=-975.0, x=(-680.0, -600.0), x_fin=-526.89),
    G2=dict(t=12.7, x=-750.0, y=(-905.0, -775.0), y_fin=-669.98),
)
AB = math.pi * G['d'] ** 2 / 4

# ------------------------------------------------------------------ materiales y factores
FY_G, FU_G = B.FY_F24, B.FU_F24             # D-94 (U 500-42 t.1, e ≤ 16)
FY_UT, FU_UT = 345.0, 490.0                 # IRAM-IAS U 500-503:2012 t.1, F-36, 16 < e ≤ 40 / 3 ≤ e ≤ 100
RM_B, RM_B_MAX, RP_B = 1000.0, 1200.0, 900.0  # ISO 5049-1 t.16 (nota): clase 10.9
FNT, FNV = 0.75 * RM_B, 0.450 * RM_B        # AISC t.J3.2, "threaded parts" (I-UA5-01), rosca en el plano de corte
PHI = 0.75
TB, DU = 179.0e3, 1.13                      # pretensado mínimo AISC 360-22 t.J3.1M, M20 grupo 150 (D-126); Du de J3.9
F_PRE = 155.0e3                             # fuerza de cálculo ISO 5049-1 t.14 (solo control)
T_ALMA = 15.9                               # alma de la testera, CAD
MU = 0.30                                   # AISC J3.9 clase A; ISO t.12 superficie simplemente preparada (S-UA5-02)
NU_T = {'I': 1.4, 'II': 1.25, 'III': 1.1}   # ISO t.13
H_W = 8.0                                   # filete base–testera (cateto) adoptado
H_C = 6.0                                   # filetes de cartelas G1, G2 a G (D-94)
H_G2 = 8.0                                  # cartela G2 contra la placa G (D-132)
CARTELAS = False                            # filetes G1–G y G2–G: memoria del nudo H (NS-8), con la UFM

# ISO 5049-1 §6.3.2 y t.15: lg = arandela + placa G (la rosca está en la base)
LG = G['t_arand'] + G['tG']
T15 = [(0.5, 0.43), (1, 0.42), (1.5, 0.40), (2, 0.38), (2.5, 0.36), (3, 0.33)]
PHI_EL = float(np.interp(LG / G['d'], *zip(*T15)))


def Na(caso):
    return 0.12 * RP_B * G['As'] / (B.NU[caso] * PHI_EL)


# ------------------------------------------------------------------ barrido de rosca (perfil básico M20×2.5)
D2 = G['d'] - 0.649519 * G['P']                         # diámetro de flancos del perfil básico
ANCHO = G['P'] / 2 + (G['d'] - D2) * math.tan(math.radians(30))   # ancho del filete interior al diámetro d
LE_UT = G['L_bulon'] - G['t_arand'] - G['tG'] - 2 * G['P']   # engrane: largo dentro de la base menos un paso de entrada y uno de punta
L_ROSCA_LIBRE = G['L_bulon'] - G['t_arand'] - G['tG'] - G['tUT']  # largo que sobresale detrás de la base


def a_sn(Le):
    return math.pi * G['d'] * Le * ANCHO / G['P']


# ------------------------------------------------------------------ grupos de filetes (puntos del STEP)
def filete_UT():
    x0, x1 = G['xUT']; y0, y1 = G['yUT']; z = G['zUT'][0]; r = G['R']
    segs = [((x0 + r, y0, z), (x1 - r, y0, z)), ((x0 + r, y1, z), (x1 - r, y1, z)),
            ((x0, y0 + r, z), (x0, y1 - r, z)), ((x1, y0 + r, z), (x1, y1 - r, z))]
    return segs


def filete_G1():
    c = G['G1']; z = G['zG'][1]; e = c['t'] / 2
    return [((c['x'][0], c['y'] - e, z), (c['x'][1], c['y'] - e, z)), ((c['x'][0], c['y'] + e, z), (c['x'][1], c['y'] + e, z))]


def filete_G2():
    c = G['G2']; z = G['zG'][1]; e = c['t'] / 2
    return [((c['x'] - e, c['y'][0], z), (c['x'] - e, c['y'][1], z)), ((c['x'] + e, c['y'][0], z), (c['x'] + e, c['y'][1], z))]


def grupo_risa(segs, sx, sz, n=60):
    P, W = V.lineas([(D.a_risa(a, sx, sz), D.a_risa(b, sx, sz)) for a, b in segs], n)
    return P, W


def campo(P, W, F, M0, r0):
    """q(r) del método elástico (N/mm) para fuerza F [N] y momento M0 [N·mm] aplicados en r0 [mm]."""
    L = W.sum(); c = (P * W[:, None]).sum(0) / L
    Mc = M0 + np.cross(r0 - c, F)
    r = P - c
    K = sum(wi * (ri @ ri * np.eye(3) - np.outer(ri, ri)) for ri, wi in zip(r, W))
    return F / L + np.cross(np.linalg.pinv(K) @ Mc, r), c, Mc


# ------------------------------------------------------------------ bulones
def pernos_risa(sx, sz):
    """Ejes locales: n de la base a la placa (hacia adentro del puente), u lateral (Z), v vertical (Y)."""
    n = np.array([-sx, 0.0, 0.0]); u = np.array([0, 0, 1.0]); v = np.array([0, 1.0, 0])
    C = D.a_risa(G['C'], sx, sz)
    return C, n, u, v


def fuerzas_pernos(F, M, rN, sx, sz):
    """F [N] y M [N·mm] (suma de las barras sobre el nudo, en rN) -> tracción y corte de cada bulón [N]."""
    C, n, u, v = pernos_risa(sx, sz)
    Mc = M + np.cross(rN - C, F)
    pu = -sz * np.array([p[0] for p in G['pernos']]); pv = np.array([p[1] for p in G['pernos']])   # Z de RISA = −sz·x del STEP (a_risa)
    nb = len(pu)
    N = F @ n
    Vu, Vv = F @ u, F @ v
    Mn, Mu, Mv = Mc @ n, Mc @ u, Mc @ v
    # tracción: N repartida + giro alrededor de la fila extrema comprimida (S-UA5-04)
    T = np.full(nb, N / nb)
    for Mi, coord, s in ((Mu, pv, -sx), (Mv, pu, sx)):
        # normal f_i·n en r_i: Σ r_i × n f_i ; v̂×n = sx·û ; û×n = −sx·v̂  =>  signo de la tracción en cada fila
        g = np.sign(Mi * (-s)) if Mi else 0.0
        y = g * coord + np.abs(coord).max()
        if g:
            T = T + abs(Mi) * y / (y ** 2).sum()
    # corte: directo + torsión (centro elástico = centro del patrón)
    r = np.stack([pu, pv], 1)
    J = (r ** 2).sum()
    # F_i = Mn·(n × r_i)/J con n = −sx·X:  n×Z = sx·Y,  n×Y = −sx·Z
    Vx = Vu / nb - sx * Mn * pv / J
    Vy = Vv / nb + sx * Mn * pu / J
    Vb = np.hypot(Vx, Vy)
    return dict(T=T, V=Vb, Vu=Vx, Vv=Vy, N=N, Vt=(Vu, Vv), Mc=Mc, Mloc=(Mn, Mu, Mv))


def lc_borde(px, py, dirx, diry, otros):
    """Distancia libre en la dirección de la fuerza del bulón (AISC J3.11, l_c) en la placa G."""
    x0, x1 = G['xG'][0] - (-750.0), G['xG'][1] - (-750.0)
    y0, y1 = G['yG'][0] - G['C'][1], G['yG'][1] - G['C'][1]
    t = []
    for lim, p, dd in ((x0, px, dirx), (x1, px, dirx), (y0, py, diry), (y1, py, diry)):
        if abs(dd) > 1e-12:
            s = (lim - p) / dd
            if s > 0:
                t.append(s)
    lc = min(t) - G['dh'] / 2
    for ox, oy in otros:
        wx, wy = ox - px, oy - py
        s = wx * dirx + wy * diry
        if s > 0 and (wx * wx + wy * wy - s * s) < (G['dh']) ** 2:
            lc = min(lc, s - G['dh'])
    return lc


# ------------------------------------------------------------------ flexión de la placa G
BT = 120.0                                   # cordón 120×120
EJE_V = G['eje_cordon'][1] - G['C'][1]       # eje del cordón respecto del centro del grupo (−12,5)
# Nervio BLT-G3 (D-136): chapa ½″ F-24 de 60 × 120, una bajo el cordón y otra en su cara exterior, en los ejes del cordón. Esquina
# interior recortada 10 mm para librar el filete cordón–placa; filetes de 6 a ambos lados contra la placa G y contra el cordón.
NV = dict(t=12.7, H=60.0, L=120.0, c=10.0, fin=20.0, h=6.0)          # fin: salida a 90° en los dos extremos (CAR-14)
NV.update(Lp=NV['H'] - NV['c'], Lz=NV['L'] - NV['c'], ec=(NV['H'] + NV['c']) / 2, hr=NV['L'])   # c < fin: en el inicio del filete la altura es L
T_CORD = 0.93 * 6.35                        # pared del cordón (AISC B4.2)
RIB = dict(arriba=('G2', 131.59), adentro=('G1', 101.54), abajo=('G3', NV['hr']))   # cartela que cruza la línea y su altura en z [mm]; en la línea exterior los bulones quedan fuera de la franja del nervio y se cuenta la placa sola


def modulo(beff, t, hr, tr):
    """Módulo elástico mínimo de placa beff×t con nervio tr×hr (T)."""
    A1, A2 = beff * t, tr * hr
    y1, y2 = t / 2, t + hr / 2
    yc = (A1 * y1 + A2 * y2) / (A1 + A2)
    I = beff * t ** 3 / 12 + A1 * (yc - y1) ** 2 + tr * hr ** 3 / 12 + A2 * (y2 - yc) ** 2
    return I / max(yc, t + hr - yc)


def flex_G(T):
    """Cuatro líneas: caras superior, inferior y laterales del cordón. Franja exterior en voladizo cargada por
    la tracción de los bulones que quedan fuera de la línea (sin palanca, S-UA5-04), con el brazo b' = b − d/2 (AISC DG 24).
    Ancho eficaz: dispersión a 45° desde cada bulón, tope el lado de la placa y la separación de la fila más 2 b."""
    pu = np.array([p[0] for p in G['pernos']]); pv = np.array([p[1] for p in G['pernos']])
    Tp = np.maximum(T, 0.0)
    lineas = dict(arriba=(pv, EJE_V + BT / 2, 1), abajo=(pv, EJE_V - BT / 2, -1),
                  adentro=(pu, BT / 2, 1), afuera=(pu, -BT / 2, -1))
    best, todas = None, {}
    for nom, (coord, c0, s) in lineas.items():
        b = s * (coord - c0)
        m = b > 0
        if not m.any():
            continue
        bp = b - G['d'] / 2
        Mf = float((Tp[m] * np.maximum(bp[m], 0)).sum())
        L = G['hG'] if nom in ('adentro', 'afuera') else G['bG']
        otra = pv if nom in ('adentro', 'afuera') else pu
        lej = m & np.isclose(b, b[m].max())
        bm = float(b[m].max())
        beff = min(L, 2 * bm * lej.sum(), float(np.ptp(otra[lej])) + 2 * bm)
        c1 = (EJE_V if nom in ('adentro', 'afuera') else 0.0); f0, f1 = c1 - BT / 2, c1 + BT / 2       # la línea no pasa del largo de la cara del cordón
        med = float(otra[lej].mean()); ini = max(med - beff / 2, f0); beff = min(beff, max(0.0, min(med + beff / 2, f1) - ini))
        if nom in RIB:
            S = modulo(beff, G['tG'], RIB[nom][1], 12.7)
            cap = 0.9 * FY_G * S; tipo = 'nervio'
        else:
            Z = beff * G['tG'] ** 2 / 4
            cap = 0.9 * FY_G * Z; tipo = 'placa'
        dcr = Mf / cap
        todas[nom] = Mf / cap * 0.9 * FY_G * (1 if tipo == 'nervio' else 1.5)      # tensión elástica M/S, para fatiga
        if best is None or dcr > best['dcr']:
            best = dict(dcr=dcr, dem=Mf, cap=cap, ST=cap / (0.9 * 235.0), linea=nom, beff=beff, ini=float(ini), bmax=bm, n=int(lej.sum()), sep=float(np.ptp(otra[lej])), Ll=L, tipo=tipo)
    best['sig'] = todas
    return best


def nervio(T, lin, fo=0.0):
    """Nervio G3 bajo la línea `lin`: toma toda la fuerza de los bulones de su franja (camino único, I-UA5-06). Fuerzas por largo [N/mm].
    qc: filetes contra el cordón (Fz paralela, M normal); qp: filetes contra la placa G; pared: par M en dos medios largos."""
    pu = np.array([p[0] for p in G['pernos']]); pv = np.array([p[1] for p in G['pernos']]); Tp = np.maximum(T, 0.0)
    b = EJE_V - BT / 2 - pv if lin == 'abajo' else -BT / 2 - pu; m = b > 1e-6
    Fz, M = float(Tp[m].sum()), float((Tp[m] * b[m]).sum()); n = NV
    qv, qm = Fz / (2 * n['Lz']), M / (2 * n['Lz'] ** 2 / 6)
    qp = Fz / (2 * n['Lp']) + abs(M - Fz * n['ec']) / (2 * n['Lp'] ** 2 / 6)
    Rk = M / (n['Lz'] / 2)
    return dict(Fz=Fz, M=M, qv=qv, qm=qm, qc=math.hypot(qv, qm), qp=qp, Rk=Rk, linea=lin,
                pared=V.placa_long(Rk, BT, T_CORD, B.FY_TUBO, n['t'], n['Lz'] / 2, fo))


def flex_UT(T):
    """Base UT: franja entre el filete del borde y la fila de bulones vecina (voladizo de largo e, sin palanca).
    Ancho eficaz = 4 e por bulón (dispersión a 45° a cada lado), tope el tramo recto del borde."""
    pu = np.array([p[0] for p in G['pernos']]); pv = np.array([p[1] for p in G['pernos']])
    Tp = np.maximum(T, 0.0)
    bordes = dict(abajo=(pv, G['yUT'][0] - G['C'][1]), arriba=(pv, G['yUT'][1] - G['C'][1]),
                  izq=(pu, G['xUT'][0] + 750.0), der=(pu, G['xUT'][1] + 750.0))
    best, todas = None, {}
    for nom, (coord, c0) in bordes.items():
        e = np.abs(coord - c0)
        m = np.isclose(e, e.min())
        L = (G['bUT'] if nom in ('abajo', 'arriba') else G['hUT']) - 2 * G['R']
        beff = min(L, 4 * e.min() * m.sum())
        Mf = float((Tp[m] * e[m]).sum())
        cap = 0.9 * FY_UT * beff * G['tUT'] ** 2 / 4
        dcr = Mf / cap
        todas[nom] = dcr * 0.9 * FY_UT * 1.5
        if best is None or dcr > best['dcr']:
            best = dict(dcr=dcr, dem=Mf, cap=cap, borde=nom, e=float(e.min()), beff=beff, n=int(m.sum()))
    best['sig'] = todas
    return best


# ------------------------------------------------------------------ verificación por combinación
def chequeos(F, M, rN, Fb, rNb, sx, sz, caso, fo=0.0):
    nu = B.NU[caso]
    out = {}
    fp = fuerzas_pernos(F, M, rN, sx, sz)
    T, Vb = fp['T'], fp['V']
    Tmax = max(T.max(), 0.0); Vmax = Vb.max(); i = int(np.argmax(T)); j = int(np.argmax(Vb))
    phiRnt = PHI * FNT * AB; phiRnv = PHI * FNV * AB
    out['traccion'] = dict(dcr=Tmax / phiRnt, dem=Tmax, cap=phiRnt, i=i)
    out['corte'] = dict(dcr=Vmax / phiRnv, dem=Vmax, cap=phiRnv, i=j)
    # J3.8 en cada bulón
    best = None
    for k in range(len(T)):
        frv = Vb[k] / AB
        Fnt2 = min(1.3 * FNT - FNT / (PHI * FNV) * frv, FNT)
        cap = PHI * Fnt2 * AB
        dcr = max(T[k], 0) / cap
        if best is None or dcr > best['dcr']:
            best = dict(dcr=dcr, dem=max(T[k], 0), cap=cap, frv=frv, Fnt2=Fnt2, V=Vb[k], i=k)
    out['interaccion'] = best
    # J3.9/J3.10 deslizamiento (Du = 1,13, Tb = 179 kN, hf = 1, ns = 1) en cada bulón
    best = None
    for k in range(len(T)):
        ksc = max(1 - max(T[k], 0) / (DU * TB), 0.0)
        cap = 1.0 * MU * DU * TB * 1.0 * 1 * ksc
        dcr = Vb[k] / cap if cap > 0 else np.inf
        if best is None or dcr > best['dcr']:
            best = dict(dcr=dcr, dem=Vb[k], cap=cap, ksc=ksc, T=max(T[k], 0), i=k)
    out['desliz'] = best
    # ISO §6.3.1/§6.3.2 (control): fuerza sin ν contra Ta y Na
    Ta = (F_PRE - Na(caso)) * MU * 1 / NU_T[caso]
    out['iso_desliz'] = dict(dcr=Vmax / nu / Ta, dem=Vmax, cap=Ta, nu=nu)
    out['iso_trac'] = dict(dcr=Tmax / nu / Na(caso), dem=Tmax, cap=Na(caso), nu=nu)
    # J3.11 aplastamiento y desgarro en la placa G (y en la base UT de control)
    best = None
    pts = G['pernos']
    for k, (px, py) in enumerate(pts):
        if Vb[k] <= 0:
            continue
        dx, dy = fp['Vu'][k] / Vb[k], fp['Vv'][k] / Vb[k]
        otros = [p for m, p in enumerate(pts) if m != k]
        lc = lc_borde(px, py, dx, dy, otros)
        Rn = min(2.4 * G['d'] * G['tG'] * FU_G, 1.2 * lc * G['tG'] * FU_G)
        dcr = Vb[k] / (PHI * Rn)
        if best is None or dcr > best['dcr']:
            best = dict(dcr=dcr, dem=Vb[k], cap=PHI * Rn, lcb=lc, i=k, dir=(float(dx), float(dy)), Rap=2.4 * G['d'] * G['tG'] * FU_G,
                        Rde=1.2 * lc * G['tG'] * FU_G)
    out['aplast_G'] = best
    # flexión de la placa G en las líneas de las caras del cordón (AISC F11; I-UA5-05)
    out['flex_G'] = flex_G(T)
    out['flex_UT'] = flex_UT(T)
    for lin in ('abajo', 'afuera'):                                # nervios G3: se guarda el más exigido de los dos
        r = nervio(T, lin, fo); sn_, ta = r['M'] / (NV['t'] * NV['Lz'] ** 2 / 6), r['Fz'] / (NV['t'] * NV['Lz'])   # sección del nervio junto al cordón (H3.3)
        Mnr, Vnr = 0.9 * FY_G * NV['t'] * NV['Lz'] ** 2 / 4, 1.0 * 0.6 * FY_G * NV['t'] * NV['Lz']   # J4.5 con F11-1 (Z = 1.5 S) y J4.2 (J4-3)
        assert NV['H'] * NV['Lz'] / NV['t'] ** 2 <= 0.08 * 200e3 / FY_G                                  # F11.2(a): sin pandeo lateral
        usec = max(r['M'] / Mnr, r['Fz'] / Vnr)
        kp = T_CORD ** 2 * B.FY_TUBO / 4 * r['pared']['Qf']; Lz = NV['Lz']                               # D-153: Manual AISC 15.ª, parte 9, ec. 9-32
        Mnp = kp * Lz * (2 * BT / Lz + 4 * Lz / (BT - NV['t']) + 8 * (BT / (BT - NV['t'])) ** .5); cw = 0.75 * 0.60 * 480.0 * 0.707 * NV['h']; ct = B.corte(B.FY_TUBO, B.FU_TUBO) * T_CORD
        for k, x in (('nerv_cordon', dict(dcr=r['qc'] / cw, dem=r['qc'], cap=cw)), ('nerv_placa', dict(dcr=r['qp'] / cw, dem=r['qp'], cap=cw)),
                     ('nerv_sec', dict(dcr=usec, dem=r['M'], cap=Mnr, Vn=Vnr, sig=sn_, tau=ta)),
                     ('nerv_metal', dict(dcr=2 * r['qp'] / (B.corte(FY_G, 360.0) * NV['t']), dem=2 * r['qp'], cap=B.corte(FY_G, 360.0) * NV['t'])),
                     ('nerv_corte_pared', dict(dcr=r['qc'] / ct, dem=r['qc'], cap=ct)),
                     ('nerv_pared', dict(dcr=r['M'] / Mnp, dem=r['M'], cap=Mnp, Qf=r['pared']['Qf'], fo=fo))):
            if x['dcr'] >= out.get(k, dict(dcr=-1))['dcr']: out[k] = dict(x, linea=lin, Fz=r['Fz'], Mn=r['M'], qv=r['qv'], qm=r['qm'])
    # corte de la placa G en su sección bruta (J4.2a), fuerza en el plano completa
    Vtot = math.hypot(*fp['Vt'])
    capg = 1.0 * 0.60 * FY_G * min(G['bG'], G['hG']) * G['tG']
    out['corte_G'] = dict(dcr=Vtot / capg, dem=Vtot, cap=capg)
    # barrido de rosca de la base (J4.2: rotura por corte en el cilindro de diámetro d)
    Asn = a_sn(LE_UT)
    capb = PHI * 0.60 * FU_UT * Asn
    out['barrido'] = dict(dcr=(TB + Tmax) / capb, dem=TB + Tmax, cap=capb, Asn=Asn, T=Tmax)   # toda la tracción se suma al pretensado
    # filetes
    for nom, segs, h, FF, MM, rr in (('fil_UT', filete_UT(), H_W, F, M, rN),
                                    ('fil_G1', filete_G1(), H_C, Fb['cruz'], np.zeros(3), rNb),
                                    ('fil_G2', filete_G2(), H_G2, Fb['pratt'], np.zeros(3), rNb)):
        Pp, W = grupo_risa(segs, sx, sz)
        q, c, Mc = campo(Pp, W, FF, MM, rr)
        qm = np.linalg.norm(q, axis=1)
        k = int(qm.argmax())
        r = V.filete(qm[k], h, caso, Fy_base=235.0)
        j, u = divmod(k * len(segs) / len(W), 1); a_, b_ = (np.array(x, float) for x in segs[int(j)])
        r.update(dem=qm[k], cap=r['phiRn'], L=W.sum(), F=FF, Mc=Mc, punto=tuple(float(x) for x in a_ + u * (b_ - a_)), fuerza=float(np.linalg.norm(FF)), momento=float(np.linalg.norm(Mc)))
        out[nom] = r
        if nom == 'fil_UT':   # metal base: alma de la testera, el espesor menor (J4.2(b); Manual parte 9, ec. 9-2)
            cb = B.corte(FY_G, FU_G) * T_ALMA
            out['base_UT'] = dict(dcr=qm[k] / cb, dem=qm[k], cap=cb)
    out['_fp'] = fp
    return out


def fop(d, n, lc, bs):
    """Compresión máxima del cordón en el nudo [MPa] (K1-6), en sus 4 esquinas y con el espesor nominal del modelo."""
    b = bs['cordon']; e = 0 if b['e'] == 'I' else 4
    N, _, _, _, My, Mz = d['S'][b['m']][d['LC'].index(lc), e]; x = B.SEC['120X120X6.35']
    return max(0.0, N * 1e3 / x['A'] + abs(My) * 1e6 / x['Sy'] + abs(Mz) * 1e6 / x['Sz'])


def evaluar():
    roz, v2 = D.corridas()
    G_ = {}           # chequeo -> mejor (todas) y mejor sin P40
    for p, d in roz.items():
        for n, (sx, sz) in D.NUDOS.items():
            bs = D.barras(d, n)
            rN = np.array(d['N'][n], float)
            for lc in d['LC']:
                caso = B.caso(lc)
                if not caso:
                    continue
                a = D.accion(d, lc, bs)
                F = sum(f for f, m in a.values()) * 1e3
                M = sum(m for f, m in a.values()) * 1e6
                Fb = {k: f * 1e3 for k, (f, m) in a.items()}
                res = chequeos(F, M, rN, Fb, rN, sx, sz, caso, fo=fop(d, n, lc, bs))
                for k, r in res.items():
                    if k.startswith('_'):
                        continue
                    rec = dict(r, pos=p, nudo=n, lc=lc, caso=caso, F=F, M=M, Fb=Fb, fp=res['_fp'], rN=rN)
                    for key in ('todas',) + (('sin40',) if p != P40 else ()):
                        cur = G_.setdefault(k, {}).get(key)
                        if cur is None or r['dcr'] > cur['dcr']:
                            G_[k][key] = rec
    return G_, v2


# ------------------------------------------------------------------ fatiga (ISO 5049-1 §7.3, clase C, t.21/t.24)
def fatiga(v2):
    out = {}
    for nom, segs, h, barra in (('fat_UT', filete_UT(), H_W, None), ('fat_G1', filete_G1(), H_C, 'cruz'),
                                ('fat_G2', filete_G2(), H_G2, 'pratt')):
        best = {}
        for n, (sx, sz) in D.NUDOS.items():
            Pp, W = grupo_risa(segs, sx, sz)
            nrm = np.array([-sx, 0.0, 0.0])           # normal a la cara de la testera / de la placa G
            a = 0.707 * h
            S, Tq, tag = [], [], []
            for p, d in v2.items():
                bs = D.barras(d, n); rN = np.array(d['N'][n], float)
                for lc in range(8, 18):
                    ac = D.accion(d, lc, bs)
                    if barra is None:
                        F = sum(f for f, m in ac.values()) * 1e3 / 1.5
                        M = sum(m for f, m in ac.values()) * 1e6 / 1.5
                    else:
                        F = ac[barra][0] * 1e3 / 1.5; M = np.zeros(3)
                    q, c, Mc = campo(Pp, W, F, M, rN)
                    qn = q @ nrm
                    tan = np.cross(np.vstack([np.subtract(b, a_) for a_, b in
                                              [(D.a_risa(x, sx, sz), D.a_risa(y, sx, sz)) for x, y in segs]]), nrm)
                    qt = np.sqrt(np.maximum((q * q).sum(1) - qn ** 2, 0))
                    S.append(qn / a); Tq.append(qt / a); tag.append((p, lc))
            S = np.array(S); Tq = np.array(Tq)
            for key, filt in (('todas', np.ones(len(tag), bool)), ('sin40', np.array([t[0] != P40 for t in tag]))):
                for comp, arr in (('sig', S), ('tau', Tq)):
                    A = arr[filt]; tg = [t for t, f in zip(tag, filt) if f]
                    for k in range(A.shape[1]):
                        smax, sotro, kap, i = B.ciclo_lc(A[:, k], [t[1] for t in tg], (lambda kp, sm: B.sigma_D('C', 'K4', kp, sm, 235.0)) if comp == 'sig' else (lambda kp, sm: V.tau_D(kp)))   # batch por combinación
                        if comp == 'sig':
                            sD = B.sigma_D('C', 'K4', kap, smax, 235.0)
                        else:
                            sD = V.tau_D(kap)
                        dcr = abs(smax) / sD
                        cur = best.get((key, comp))
                        if cur is None or dcr > cur['dcr']:
                            best[(key, comp)] = dict(dcr=dcr, smax=smax, sotro=sotro, kappa=kap, sD=sD, nudo=n,
                                                     pos=tg[i][0], lc=tg[i][1], h=h)
        out[nom] = {f'{k}|{c}': v for (k, c), v in best.items()}
    return out


def geometria():
    pu = np.array([p[0] for p in G['pernos']]); pv = np.array([p[1] for p in G['pernos']])
    pts = np.stack([pu, pv], 1)
    dist = [np.hypot(*(pts[i] - pts[j])) for i in range(8) for j in range(i + 1, 8)]
    eG = min(np.minimum(pu - (G['xG'][0] + 750), G['xG'][1] + 750 - pu).min(),
             np.minimum(pv - (G['yG'][0] - G['C'][1]), G['yG'][1] - G['C'][1] - pv).min())
    eUT = min(np.minimum(pu - (G['xUT'][0] + 750), G['xUT'][1] + 750 - pu).min(),
              np.minimum(pv - (G['yUT'][0] - G['C'][1]), G['yUT'][1] - G['C'][1] - pv).min())
    emaxG = max(min(pu[k] - (G['xG'][0] + 750), G['xG'][1] + 750 - pu[k], pv[k] - (G['yG'][0] - G['C'][1]),
                    G['yG'][1] - G['C'][1] - pv[k]) for k in range(8))
    return dict(s_min=min(dist), e_min_G=eG, e_min_UT=eUT, e_max_G=emaxG)


def limpiar(o):
    if isinstance(o, dict):
        return {str(k): limpiar(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [limpiar(v) for v in o]
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    return o


if __name__ == '__main__':
    est, v2 = evaluar()
    fat = fatiga(v2)
    geo = geometria()
    res = dict(est=est, fat=fat, geo=geo, LG=LG, PHI_EL=PHI_EL, Na={c: Na(c) for c in B.NU}, D2=D2, ANCHO=ANCHO,
               LE_UT=LE_UT, Asn=a_sn(LE_UT), L_ROSCA_LIBRE=L_ROSCA_LIBRE, AB=AB,
               rotura_bulon=G['As'] * RM_B_MAX, barrido_nominal=0.60 * FU_UT * a_sn(LE_UT),
               Le_min=G['As'] * RM_B_MAX / (0.60 * FU_UT * math.pi * G['d'] * ANCHO / G['P']))
    json.dump(limpiar(res), open(AQUI / 'resultados.json', 'w'), indent=1)
    for k, v in est.items():
        a, b = v['todas'], v['sin40']
        print(f"{k:12s} {a['dcr']:.3f} {a['pos'][:14]:14s} {a['nudo']:5s} LC{a['lc']:<4d} {a['caso']:3s} | sin40 {b['dcr']:.3f}")
    for k, v in fat.items():
        for kk, r in v.items():
            print(f"{k:8s} {kk:10s} {r['dcr']:.3f} smax {r['smax']:.1f} kap {r['kappa']:.2f} sD {r['sD']:.1f} {r['nudo']} {r['pos'][:12]} LC{r['lc']}")
    print(geo, 'Le_min', res['Le_min'], 'rotura/barrido', res['rotura_bulon'] / res['barrido_nominal'], 'Na', res['Na'], 'phi_el', PHI_EL)
