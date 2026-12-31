"""UA-2 · Llave superior de las columnas de la unión central (chapas ES y HS, 2 × 10 M20 10.9).

Cálculo completo de la memoria (formato C). Imprime los resultados y guarda resultados.json; memoria.py arma el .tex.
Unidades internas: N, mm, MPa (N·mm para momentos). RISA entrega kN y kN·m.

Fuentes:
  - Geometría: STEP 10.03 (7 dic 2026), medida con step_agujeros.py (caras cilíndricas de ES y HS, contornos de
    puente/lib/step_chapas.json, cajas de las columnas CUP-E / CUP-H y de los bulones).
  - Demanda: carga mínima de diseño de 44 kN (LRFD), AISC 360-22, comentario J1.1. En el modelo estructural las
    columnas de las dos mitades no están unidas y ninguna fuerza de análisis pasa por la llave (I-ESHS1).
  - Normas leídas: AISC 360-22 J1.1 (comentario), J2.4, J3.3 a J3.11a, t.J3.1M, t.J3.2, t.J3.3M, t.J3.4M, J4.1 a J4.3,
    F11; ISO 5049-1 §6.3.1, §6.3.2, t.12 a t.15.
"""
import json, math, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
import base as B, verif as V  # noqa: E402

# ------------------------------------------------------------------ geometría (STEP, mm)
# Ejes del STEP: x lateral, y vertical, z a lo largo de la luz; origen en la unión central.
# Ejes de RISA: x luz, y vertical, z lateral. x_R = s·z_S (s = ±1: no hay en el modelo un elemento que fije
# qué mitad de RISA es la E del STEP; se calculan las dos correspondencias), y_R = y_S + DY.
DY = 1225.0             # riel HEB 120: STEP y 915–1035 (eje 975) ↔ RISA y 2200; larguero: STEP −975 ↔ RISA 250
FILAS = [200.0, 256.0, 312.0, 368.0, 424.0, 646.0, 702.0, 758.0, 814.0, 870.0]   # y_S de los agujeros
COLS = [-39.0, 16.0]                                                             # z_S de los agujeros
DH = 22.0               # agujero Ø22 (radio 11,0 medido) = estándar M20 (AISC t.J3.3M)
DN = DH + 2.0                                  # ancho del agujero en el área neta (AISC 360-22 B4.3b)
D = 20.0                # M20
ES = dict(t=12.70, cont=[(165, -159), (165, 38.3), (177.7, 51), (892.3, 51), (905, 38.3), (905, -159)],
          cara=-79.0, nombre='ES')                          # (y_S, z_S); cara del tubo CUP-E en z_S = −79
HS = dict(t=6.35, cont=[(905, 159), (165, 159), (165, -58.3), (177.7, -71), (892.3, -71), (905, -58.3)],
          cara=79.0, nombre='HS')                           # cada una de las dos chapas; tubo CUP-H en z_S = +79
H_CH = 905.0 - 165.0    # alto de las chapas
TUBO = dict(b=80.0, t=6.35, zE=(-159.0, -79.0), zH=(79.0, 159.0))   # columnas 80×80×6.35 (CUP-E, CUP-H)
X_ES = (743.6, 756.4); X_HS = ((736.3, 742.7), (757.3, 763.7)); X_ARAND = (732.3, 767.7)   # x_S medidos
LG = X_ARAND[1] - X_ARAND[0]     # largo de apriete (chapas + arandelas), 35,4 mm

YC_S = float(np.mean(FILAS)); ZC_S = float(np.mean(COLS))   # baricentro del grupo (535; −11,5)
YC = YC_S + DY                                               # 1760 en RISA
YNODO = 2200.0

# ------------------------------------------------------------------ materiales y bulón
FY, FU = B.FY_F24, B.FU_F24          # chapas F-24 (D-94): 235 / 360 MPa (e ≤ 16 mm)
AB = math.pi * D ** 2 / 4            # 314,2 mm²
AS = 245.0                           # ISO 5049-1 t.14 (M20)
FNT, FNV = 780.0, 470.0              # AISC 360-22 t.J3.2, Group 150 (D-93), rosca en el plano de corte (N)
TB = 179.0e3                         # pretensado, AISC 360-22 t.J3.1M (D-126)
FP = 155.0e3                         # fuerza de cálculo del control ISO 5049-1 t.14
P_MIN = 44.0e3                       # carga mínima LRFD, AISC 360-22 comentario J1.1 (I-ESHS1)
DU, HF, MU_A, NS = 1.13, 1.0, 0.30, 2  # J3.9: Du = 1,13, sin rellenos, Clase A (sin granallar, D-06), 2 planos
RP02 = 900.0                         # ISO 5049-1 §6.3.1.3 (10.9)
MU_ISO, NU_T = 0.30, {'I': 1.4, 'II': 1.25, 'III': 1.1}     # t.12 (superficie simplemente preparada) y t.13
NU_A = B.NU                                                  # §6.3.2: 1,5 / 1,33 / 1,2
LGD = LG / D
PHI_ISO = float(np.interp(LGD, [1.5, 2.0], [0.40, 0.38]))   # t.15, interpolación lineal
H_W = 6.0                                                    # filete (Supuesto S-UA2-1)

# bulones: coordenadas relativas al baricentro (en STEP; en RISA dx = s·dz)
BUL = np.array([(z - ZC_S, y - YC_S) for y in FILAS for z in COLS])   # (dz_S, dy)
NB = len(BUL)
SDX2 = float((BUL[:, 0] ** 2).sum()); SDY2 = float((BUL[:, 1] ** 2).sum()); JP = SDX2 + SDY2


# ------------------------------------------------------------------ geometría de las chapas
def _ray_poly(p, u, poly):
    """Distancia desde p en dirección u hasta el contorno (polígono cerrado)."""
    best = np.inf
    P = np.asarray(poly, float)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a; M = np.array([u, -e]).T
        if abs(np.linalg.det(M)) < 1e-12:
            continue
        t, s = np.linalg.solve(M, a - p)
        if t > 1e-9 and -1e-9 <= s <= 1 + 1e-9:
            best = min(best, t)
    return best


def _ray_hole(p, u, c, r):
    w = p - c; b = w @ u; cc = w @ w - r * r; disc = b * b - cc
    if disc < 0:
        return np.inf
    t = -b - math.sqrt(disc)
    return t if t > 1e-9 else np.inf


def lc(i, u, ch):
    """Distancia libre en la dirección u (en (y_S, z_S)) desde el borde del agujero i al borde de la chapa o del
    agujero siguiente (AISC 360-22 J3.11, l_c)."""
    pts = [np.array([y, z]) for y in FILAS for z in COLS]
    p = pts[i]
    d = _ray_poly(p, u, ch['cont'])
    for j, c in enumerate(pts):
        if j != i:
            d = min(d, _ray_hole(p, u, c, DH / 2))             # al borde del otro agujero
    return d - DH / 2


def dist_borde(ch):
    """Menor distancia del centro de cada agujero al contorno (a cualquier lado, incluidos los chaflanes)."""
    P = np.asarray(ch['cont'], float); out = []
    for y in FILAS:
        for z in COLS:
            p = np.array([y, z]); dm = np.inf
            for a, b in zip(P, np.roll(P, -1, 0)):
                e = b - a; t = np.clip((p - a) @ e / (e @ e), 0, 1); dm = min(dm, np.linalg.norm(p - (a + t * e)))
            out.append(dm)
    return min(out)


def seccion_neta(t):
    """Sección vertical de la chapa por una columna de agujeros: A, S (flexión en el plano) e I."""
    y = np.linspace(165, 905, 74001); dy = y[1] - y[0]
    m = np.ones_like(y, bool)
    for f in FILAS:
        m &= np.abs(y - f) > DN / 2
    yc = (y[m]).mean()
    A = m.sum() * dy * t
    I = (((y[m] - yc) ** 2).sum() * dy) * t
    return A, I / max(905 - yc, yc - 165), yc


GEO = {}
GEO['Ag'] = H_CH * ES['t']; GEO['Sg'] = ES['t'] * H_CH ** 2 / 6; GEO['Zg'] = ES['t'] * H_CH ** 2 / 4
GEO['An'], GEO['Sn'], _ = seccion_neta(ES['t'])
GEO['edge_ES'] = dist_borde(ES); GEO['edge_HS'] = dist_borde(HS)
GEO['s_col'] = COLS[1] - COLS[0]; GEO['s_fila'] = FILAS[1] - FILAS[0]; GEO['s_grupos'] = FILAS[5] - FILAS[4]


# ------------------------------------------------------------------ demanda de la llave (I-ESHS1)
def demanda(ang):
    """Carga mínima P_MIN en el plano de las chapas, aplicada en el plano de la junta (z_S = 0) a la altura del
    baricentro de los bulones, con ángulo ang respecto de la luz (grados)."""
    a = math.radians(ang)
    Fl = P_MIN * np.array([math.cos(a), math.sin(a), 0.0])
    node = np.array([0.0, YC, 0.0]); C = np.array([ZC_S, YC, 0.0])
    r = node - C
    M = np.zeros(3)
    return dict(M=M, Fl=Fl, Mc=np.cross(r, Fl), r=r, node=node, C=C)


def bulones(dm, s):
    Fx, Fy, Fz = dm['Fl']; Mx, My, Mz = dm['Mc']
    dx = s * BUL[:, 0]; dy = BUL[:, 1]
    vx = Fx / NB - Mz * dy / JP
    vy = Fy / NB + Mz * dx / JP
    tz = Fz / NB + Mx * dy / SDY2 - My * dx / SDX2
    return np.c_[vx, vy], np.abs(tz)


def secciones(dm, s):
    """Esfuerzos de cada chapa en la sección frente a la cara del tubo (x_R = s·cara): en el plano V, N, M_z;
    fuera del plano V_z y M_y (flexión débil)."""
    out = {}
    for ch in (ES, HS):
        P = np.array([s * ch['cara'], YC, dm['node'][2]])
        Ms = dm['M'] + np.cross(dm['node'] - P, dm['Fl'])
        out[ch['nombre']] = dict(N=dm['Fl'][0], V=dm['Fl'][1], Vz=dm['Fl'][2], Mz=Ms[2], My=Ms[1], Mx=Ms[0])
    return out


def filetes(s, z0):
    """Líneas de filete en coordenadas de RISA (Supuesto S-UA2-1): ES, sus dos caras contra la cara del tubo
    CUP-E; HS, la cara exterior de cada chapa contra la cara del tubo CUP-H."""
    y0, y1 = 165 + DY, 905 + DY
    L = {}
    L['ES'] = [((s * ES['cara'], y0, z0 + (X_ES[0] - 750)), (s * ES['cara'], y1, z0 + (X_ES[0] - 750))),
               ((s * ES['cara'], y0, z0 + (X_ES[1] - 750)), (s * ES['cara'], y1, z0 + (X_ES[1] - 750)))]
    L['HS'] = [((s * HS['cara'], y0, z0 + (X_HS[0][0] - 750)), (s * HS['cara'], y1, z0 + (X_HS[0][0] - 750))),
               ((s * HS['cara'], y0, z0 + (X_HS[1][1] - 750)), (s * HS['cara'], y1, z0 + (X_HS[1][1] - 750)))]
    return L


def campo_filete(segs, F, M_nodo, node):
    """q(r) del método elástico (verif.grupo) en cada punto; M referido al baricentro del grupo."""
    P, W = V.lineas(segs, 80)
    L = W.sum(); c = (P * W[:, None]).sum(0) / L
    Mc = M_nodo + np.cross(node - c, F)
    r = P - c
    K = sum(wi * (ri @ ri * np.eye(3) - np.outer(ri, ri)) for ri, wi in zip(r, W))
    q = F / L + np.cross(np.linalg.pinv(K) @ Mc, r)
    return q, L, c, Mc


# ------------------------------------------------------------------ chequeos estáticos (un estado)
def chequeos(dm, s, caso):
    nu = B.NU[caso]
    v, t = bulones(dm, s)
    vm = np.linalg.norm(v, axis=1)
    R = {}
    # bulón a corte (por plano) — J3.7
    i = int(vm.argmax()); Vp = vm[i] / NS; cap = 0.75 * FNV * AB
    R['corte'] = dict(dcr=Vp / cap, dem=Vp, cap=cap, i=i, phi=0.75)
    # bulón a tracción — J3.7
    j = int(t.argmax()); cap = 0.75 * FNT * AB
    R['traccion'] = dict(dcr=t[j] / cap, dem=t[j], cap=cap, i=j, phi=0.75)
    # tracción y corte — J3.8
    frv = vm / NS / AB
    fnt_ = np.minimum(1.3 * FNT - FNT / (0.75 * FNV) * frv, FNT)
    u = t / (0.75 * fnt_ * AB); k = int(u.argmax())
    R['interaccion'] = dict(dcr=u[k], dem=t[k], cap=0.75 * fnt_[k] * AB, frv=frv[k], fnt_=fnt_[k], i=k, phi=0.75)
    # deslizamiento — J3.9 y J3.10
    ksc = np.maximum(1 - t / (DU * TB * 1), 0)
    cap = 1.0 * MU_A * DU * HF * TB * NS * ksc
    u = vm / cap; k = int(u.argmax())
    R['desliz'] = dict(dcr=u[k], dem=vm[k], cap=cap[k], ksc=ksc[k], Tu=t[k], i=k, phi=1.0)
    # aplastamiento y desgarro en cada chapa — J3.11a(1), deformación en servicio considerada
    best = dict(dcr=-1)
    for ch, frac, tt in ((ES, 1.0, ES['t']), (HS, 0.5, HS['t'])):
        for b in range(NB):
            if vm[b] < 1e-9:
                continue
            uR = v[b] / vm[b]                                   # (x_R, y_R)
            uS = np.array([uR[1], s * uR[0]])                   # (y_S, z_S)
            for sg in (1, -1):                                  # la chapa recibe la fuerza en uno u otro sentido
                l = lc(b, sg * uS, ch)
                Rb = 2.4 * D * tt * FU; Rt = 1.2 * l * tt * FU
                Rn = min(Rb, Rt); dem = frac * vm[b]
                dcr = dem / (0.75 * Rn)
                if dcr > best['dcr']:
                    best = dict(dcr=dcr, dem=dem, cap=0.75 * Rn, Rb=Rb, Rt=Rt, lcl=l, t=tt, chapa=ch['nombre'], i=b, phi=0.75)
    R['aplast'] = best
    # ISO 5049-1 §6.3: deslizamiento y tracción adicional (fuerzas sin ν)
    Na = 0.12 * RP02 * AS / (NU_A[caso] * PHI_ISO)
    Ta = (FP - Na) * MU_ISO * NS / NU_T[caso]
    k = int(vm.argmax())
    R['iso_desliz'] = dict(dcr=vm[k] / nu / Ta, dem=vm[k] / nu, cap=Ta, Na=Na, i=k)
    k = int(t.argmax())
    R['iso_trac'] = dict(dcr=t[k] / nu / Na, dem=t[k] / nu, cap=Na, i=k)
    # chapas: sección bruta frente al tubo (flexión en el plano + fuera del plano), corte, sección neta
    sec = secciones(dm, s)
    for ch in (ES, HS):
        n = ch['nombre']; S = sec[n]
        tt = ch['t'] * (1 if n == 'ES' else 2)                  # HS: dos chapas
        Lb = abs(ch['cara'] - (COLS[0] if n == 'ES' else COLS[1])) - DH / 2   # de la cara del tubo al agujero
        tch = ch['t']
        My_ = FY * tt * H_CH ** 2 / 6; Mp = FY * tt * H_CH ** 2 / 4
        lam = Lb * H_CH / tch ** 2
        if lam <= 0.08 * B_E / FY:
            Mn = Mp; rama = 'F11-1'
        elif lam <= 1.9 * B_E / FY:
            Mn = min(1.0 * (1.52 - 0.274 * lam * FY / B_E) * My_, Mp); rama = 'F11-3'
        else:
            Mn = min(1.9 * B_E / lam * tt * H_CH ** 2 / 6, Mp); rama = 'F11-4'
        nch = 1 if n == 'ES' else 2
        Mnw = nch * min(FY * H_CH * tch ** 2 / 4, 1.5 * FY * H_CH * tch ** 2 / 6)   # eje débil, F11-1 (sin PLT)
        Pc = 0.9 * FY * H_CH * tt
        u_flex = abs(S['N']) / (2 * Pc) + abs(S['Mz']) / (0.9 * Mn) + abs(S['My']) / (0.9 * Mnw)
        R[f'flex_{n}'] = dict(dcr=u_flex, Mz=S['Mz'], My=S['My'], N=S['N'], Mn=Mn, Mnw=Mnw, lam=lam, Lb=Lb, rama=rama,
                              phiMn=0.9 * Mn, phiMnw=0.9 * Mnw)
        Vr = math.hypot(S['V'], S['Vz']); cap = 1.0 * 0.6 * FY * H_CH * tt
        R[f'cortey_{n}'] = dict(dcr=Vr / cap, dem=Vr, cap=cap)
        Anv = (H_CH - len(FILAS) * DN) * tt; cap = 0.75 * 0.6 * FU * Anv
        R[f'corter_{n}'] = dict(dcr=Vr / cap, dem=Vr, cap=cap, Anv=Anv)
        An = Anv; Sn = GEO['Sn'] * tt / ES['t']
        sig = abs(S['N']) / An + abs(S['Mz']) / Sn + abs(S['My']) / (nch * (H_CH - len(FILAS) * DN) * tch ** 2 / 6)
        R[f'neta_{n}'] = dict(dcr=sig / (0.75 * FU), dem=sig, cap=0.75 * FU, Sn=Sn, An=An)
        # control ISO (tensión ×ν contra F_y sin dividir), sección bruta
        sg = abs(S['N']) / (H_CH * tt) + abs(S['Mz']) / (tt * H_CH ** 2 / 6) + abs(S['My']) / (nch * H_CH * tch ** 2 / 6)
        R[f'iso_chapa_{n}'] = dict(dcr=sg / FY, dem=sg, cap=FY)
    # bloque de corte (J4.3): fuerza en el plano de las chapas sobre el grupo, dos sentidos de arranque
    R['bloque'] = bloque(v, s)
    # filetes (método elástico, J2.4, control ISO t.10)
    L = filetes(s, dm['node'][2])
    for n in ('ES', 'HS'):
        q, Lw, c, Mc = campo_filete(L[n], dm['Fl'], dm['M'], dm['node'])
        qm = float(np.linalg.norm(q, axis=1).max())
        f = V.filete(qm, H_W, caso, Fy_base=B.FY_TUBO)
        R[f'filete_{n}'] = dict(f, Lw=Lw)
        # metal base de la chapa junto al filete (J4.2 b): q por línea contra 0,75·0,6·Fu·t (HS: una línea por chapa;
        # ES: dos líneas sobre la misma chapa)
        cap = B.corte(B.FY_F24, FU) * (ES['t'] / 2 if n == 'ES' else HS['t'])
        R[f'base_{n}'] = dict(dcr=qm / cap, dem=qm, cap=cap)
    return R


B_E = 200000.0


def bloque(v, s):
    """Bloque de corte de cada chapa (J4.3). Arranque en la dirección de la luz (dos sentidos) con planos de corte
    por las filas extremas y tracción a través de las filas, y en la vertical con planos de corte por las columnas.
    Demanda: suma de las componentes de los bulones en el sentido de arranque (lado seguro)."""
    best = dict(dcr=-1)
    vx = v[:, 0] * s; vy = v[:, 1]                      # en STEP: z (luz) y y
    yb, yt = FILAS[0], FILAS[-1]
    for ch, frac in ((ES, 1.0), (HS, 0.5)):
        tt = ch['t']; P = np.asarray(ch['cont'], float)
        zmin, zmax = P[:, 1].min(), P[:, 1].max(); ymin, ymax = P[:, 0].min(), P[:, 0].max()
        casos = []
        # luz, hacia el borde libre +z (ES) o −z (HS): corte por las filas extremas desde el borde hasta la columna
        # más lejana; tracción entre filas extremas por la columna más lejana
        for sg, borde in ((1, zmax), (-1, zmin)):
            col_lejos = COLS[0] if sg > 0 else COLS[1]
            Lv = abs(borde - col_lejos)
            if abs(borde) > 100:                            # del lado del tubo: no hay borde libre
                continue
            Agv = 2 * Lv * tt; Anv = 2 * (Lv - 1.5 * DN) * tt
            Ant = ((yt - yb) - (len(FILAS) - 1) * DN) * tt
            dem = frac * np.abs(vx).sum()                  # sentido de la fuerza sobre cada chapa: lado seguro
            casos.append(('luz', sg, Agv, Anv, Ant, dem, Lv))
        # vertical, hacia abajo y hacia arriba: corte por las dos columnas desde el borde hasta la fila más lejana del
        # grupo cercano al borde... se toma el grupo completo de 10 filas (lado seguro: el bloque más corto posible es
        # el de un grupo de 5 filas)
        for sg, borde in ((1, ymax), (-1, ymin)):
            grupo = FILAS[5:] if sg > 0 else FILAS[:5]
            lejos = grupo[0] if sg > 0 else grupo[-1]
            Lv = abs(borde - lejos)
            Agv = 2 * Lv * tt; Anv = 2 * (Lv - 4.5 * DN) * tt
            Ant = (GEO['s_col'] - DN) * tt
            idx = [k for k in range(NB) if FILAS[k // 2] in grupo]
            dem = frac * np.abs(vy[idx]).sum()
            casos.append(('vertical', sg, Agv, Anv, Ant, dem, Lv))
        for dirn, sg, Agv, Anv, Ant, dem, Lv in casos:
            Rn = min(0.6 * FU * Anv + FU * Ant, 0.6 * FY * Agv + FU * Ant)
            dcr = dem / (0.75 * Rn)
            if dcr > best['dcr']:
                best = dict(dcr=dcr, dem=dem, cap=0.75 * Rn, Rn=Rn, Agv=Agv, Anv=Anv, Ant=Ant, dir=dirn, sg=sg,
                            chapa=ch['nombre'], Lv=Lv, t=tt)
    return best


# ------------------------------------------------------------------ recorrido de direcciones
PASO = 15


def estatica():
    G = {}
    for ang in range(0, 360, PASO):
        dm = demanda(ang)
        for k, r in chequeos(dm, 1, 'I').items():
            if r['dcr'] > G.get(k, {}).get('dcr', -1) + 1e-9:
                G[k] = dict(r, ang=ang, F=dm['Fl'].tolist(), Mc=dm['Mc'].tolist())
    return G


def _js(o):
    if isinstance(o, dict):
        return {k: _js(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_js(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return o


def _selfcheck():
    # grupo: 20 bulones, Σdy² y baricentro
    assert NB == 20 and abs(YC_S - 535) < 1e-9 and abs(ZC_S + 11.5) < 1e-9
    # ISO t.14: 155·0,3/1,4 = 33,2 kN (un plano)
    assert abs(FP * 0.3 / 1.4 / 1e3 - 33.2) < 0.05
    # l_c del agujero inferior de la columna z = 16 de ES hacia abajo: 35 − 11 = 24 mm
    assert abs(lc(1, np.array([-1.0, 0.0]), ES) - 24.0) < 1e-6
    # l_c entre filas: 56 − 22 = 34 mm
    assert abs(lc(0, np.array([1.0, 0.0]), ES) - 34.0) < 1e-6


if __name__ == '__main__':
    _selfcheck()
    G = estatica()
    res = dict(geo=GEO, G=G,
               datos=dict(LG=LG, LGD=LGD, PHI_ISO=PHI_ISO, YC=YC, ZC_S=ZC_S, SDX2=SDX2, SDY2=SDY2, JP=JP, AB=AB))
    json.dump(_js(res), open(AQUI / 'resultados.json', 'w'), indent=1, ensure_ascii=False)
    for k in G:
        print(f"{k:16s} DCR {G[k]['dcr']:.4f}  {G[k]['ang']}°")
