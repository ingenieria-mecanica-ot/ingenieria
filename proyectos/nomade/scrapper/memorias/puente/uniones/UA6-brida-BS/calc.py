"""UA-6 · Brida superior a la testera (BS): cálculo completo -> datos.json (lo lee memoria.py).

Pieza: placa BS-G ½″ (F-24) con las cartelas BS-G-G1 (saliente 50) y BS-G-G2 (cruz vertical 80), rigidizadores N1 y la
columna 80 a tope; abulonada con 6 M20 10.9 a la base BS-UT 1¼″ (F-36), roscada y soldada a la tapa de la testera.
4 instancias, en los nudos de RISA N17, N19, N373, N383 (x = ±10 313, y = 250, z = ±750).

Geometría: STEP del CAD (cad/10.03 - Scrapper.STEP; lib/step_chapas.json, lib/step_solidos.json y step_agujeros.json de
esta carpeta). Ejes del STEP: x lateral, y vertical, z luz. Instancia plantilla: x < 0, z < 0; punto de trabajo (WP,
cruce de los ejes de columna, cruz vertical, saliente y cordón) en (−750, −975, −10 369).
Paso a RISA (x luz, y vertical, z lateral): r_R = (−sx·Δz_S, Δy_S, −sz·Δx_S), con sx, sz los signos de x, z del nudo.

Demanda (D-46): esfuerzos de extremo de RISA tal cual (lib/nudo.extremo; D-107: la cruz vertical sin momentos) de las
tres barras que llegan a la BS, sumados y trasladados al baricentro de cada grupo (bulones, filetes) por equilibrio.
Estática: V19_Roz, LC 8–68 y 97–132 (×ν). Fatiga: V19_V2, LC 8–17 ÷ 1,5. Cada chequeo con UNA combinación.
S-PN2: la posición «RUEDA IZQ - CENTRO DERECHO» va con contrapeso 40 kN: cada DCR se da con y sin esa posición.

Unidades: N, mm, MPa.
"""
import sys, json, math
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
LIB = AQUI.parents[1] / 'lib'
sys.path.insert(0, str(LIB))
import risa, nudo as ND, base as B, verif as V

POS40 = 'RUEDA IZQ - CENTRO DERECHO'
SETS = {'1_Columas C80': 'col', '1_Cruces Verticales C80': 'cv', '1_Saliente C50': 'sal'}

# ------------------------------------------------------------------ geometría medida en el STEP (plantilla x<0, z<0)
WP = np.array([-750.0, -975.0, -10369.0])
G = dict(t=12.7, Lx=420.0, Lz=220.0, Rc=31.75, x0=-870.0, x1=-450.0, z0=-10479.0, z1=-10259.0, y_inf=-743.2, y_sup=-730.5,
         dh=22.0)                                   # BS-G: placa ½″, esquinas R 31,75, agujeros Ø22 (step_agujeros.json)
UT = dict(t=31.75, y_inf=-775.0, y_sup=-743.2, dh=17.5)   # BS-UT: 1¼″, agujeros roscados (Ø17,5 = broca de M20×2,5)
TAPA = dict(t=15.9, y_sup=-775.0, y_inf=-790.9)            # TS80 - Tapa (testera): sin agujeros en el STEP
BUL_X = [-840.0, -660.0, -480.0]                           # bulones (solidos ISO 7412 del STEP)
BUL_Z = [-10289.0, -10449.0]
ARANDELA = 4.0                                             # ISO 7416 del STEP
L_BUL = 45.0                                               # M20×45 ISO 7412 (D-114); el STEP todavía tiene M20×60
y_cabeza = G['y_sup'] + ARANDELA                           # −726,5
y_punta = y_cabeza - L_BUL                                 # −786,5
C_BUL = np.array([np.mean(BUL_X), G['y_inf'], np.mean(BUL_Z)])

# esquina redondeada: distancia mínima del agujero al borde
def borde_min():
    dmin = 1e9
    for x in BUL_X:
        for z in BUL_Z:
            d = min(x - G['x0'], G['x1'] - x, z - G['z0'], G['z1'] - z)
            cx = G['x0'] + G['Rc'] if x < -660 else G['x1'] - G['Rc']
            cz = G['z0'] + G['Rc'] if z < -10369 else G['z1'] - G['Rc']
            if (x - cx) * (1 if x < -660 else -1) < 0 and (z - cz) * (1 if z < -10369 else -1) < 0:
                d = min(d, G['Rc'] - math.hypot(x - cx, z - cz))
            dmin = min(dmin, d)
    return dmin

E_MIN = borde_min()                                        # 29,2 mm (esquina R 31,75)

# filetes
H_UT = 8.0          # base–testera, todo alrededor (criterio común BLT/BS/BSR); en el cálculo solo los tramos rectos
H_GG = 6.0          # G1–G y G2–G (D-94: filete de cartelas 6 mm; D-102: mínimo 6)
# G1: plano x −756,3…−743,6; apoya en G de z −10 419 (despunte 10×10 junto a la columna) a −10 479 (borde de G)
G1 = dict(x=(-756.3, -743.6), z=(-10419.0, -10479.0), y=G['y_sup'], t=12.7, h=222.9)
# G2: plano z −10 375,4…−10 362,6; apoya en G de x −700 (despunte) a −452,2
G2 = dict(z=(-10375.4, -10362.6), x=(-700.0, -452.2), y=G['y_sup'], t=12.7, h=123.9)
B_FLEX = 73.6       # distancia de cada bulón a la cara del rigidizador más cercano (G2, N1 o columna), medida
P_FLEX = 120.0      # ancho tributario de la franja: 30 al borde + 180/2

# ------------------------------------------------------------------ materiales y bulón
d_b = 20.0; P_ROS = 2.5; A_b = math.pi / 4 * d_b ** 2; A_s = 245.0
FU_B = 1000.0       # 10.9 (ISO 5049-1 §6.3.1.3: Rm 1000–1200); fila «threaded parts» de AISC t.J3.2
FNT, FNV = 0.75 * FU_B, 0.450 * FU_B                       # rosca en el plano de corte
RP02 = 900.0
TB, DU = 179.0e3, 1.13   # pretensado mínimo AISC 360-22 t.J3.1M, M20 grupo 150 (D-126); Du de J3.9
F_P = 155.0e3            # fuerza de cálculo ISO 5049-1 t.14 (solo control)
MU = 0.30
FY_G, FU_G = B.FY_F24, B.FU_F24                            # 235 / 360 (e ≤ 16)
FY_UT, FU_UT = 345.0, B.FU_F36                             # F-36, 16 < e ≤ 40 (IRAM-IAS U 500-503 t.1): 345 / 490
FY_TAPA = B.FY_F24                                         # S-T07
NU = B.NU
NU_T = {'I': 1.4, 'II': 1.25, 'III': 1.1}                  # ISO 5049-1 t.13
LG = ARANDELA + G['t']                                     # largo de apriete ISO (bulón roscado en UT)
PHI_ISO = 0.43                                             # t.15, lg/d = 0,84 -> entre 0,5 (0,43) y 1 (0,42): 0,43
NA = {c: 0.12 * RP02 * A_s / (NU[c] * PHI_ISO) for c in NU}
TA = {c: (F_P - NA[c]) * MU * 1 / NU_T[c] for c in NU}

# barrido de rosca (perfil básico ISO M20×2,5)
D2 = d_b - 0.649519 * P_ROS
A_SN = math.pi * d_b * (P_ROS / 2 + (d_b - D2) * math.tan(math.radians(30))) / P_ROS     # mm²/mm
LE = {'M20x45': (G['y_inf'] - y_punta) - 2 * P_ROS}                              # punta dentro de UT


# ------------------------------------------------------------------ paso STEP -> RISA
def aR(d, n, pS):
    x, _, z = d['N'][n]; sx, sz = np.sign(x), np.sign(z)
    D = np.asarray(pS, float) - WP
    return np.array([-sx * D[2], D[1], -sz * D[0]])


def dR(d, n, vS):
    x, _, z = d['N'][n]; sx, sz = np.sign(x), np.sign(z)
    v = np.asarray(vS, float)
    return np.array([-sx * v[2], v[1], -sz * v[0]])


def nodos(d):
    return [n for n, (x, y, z) in d['N'].items() if abs(abs(x) - 10313) < 2 and abs(y - 250) < 2 and abs(abs(z) - 750) < 2]


def roles(d, n):
    return {SETS[b['set']]: b for b in ND.barras_en(d, n) if b['set'] in SETS}


def acciones(d, lc, n):
    """Fuerza [N] y momento respecto del WP [N·mm] de cada barra sobre la BS, en ejes de RISA."""
    out = {}
    for k, b in roles(d, n).items():
        v, f, m = ND.extremo(d, lc, b)
        out[k] = (f * 1e3, m * 1e6, v)
    return out


def traslada(F, M, r):
    return M - np.cross(r, F)


# ------------------------------------------------------------------ grupos
def bulones(d, n):
    P = [aR(d, n, (x, G['y_inf'], z)) for z in BUL_Z for x in BUL_X]
    return np.array(P), aR(d, n, C_BUL)


def fuerzas_bulones(d, n, F, M):
    """F, M en el baricentro de los bulones (plano de corte G–UT). Devuelve v_i, t_i [N] (×ν)."""
    P, c = bulones(d, n)
    r = P - c; r[:, 1] = 0
    Fh = np.array([F[0], 0, F[2]])
    J = (r ** 2).sum()
    Y = np.array([0, 1.0, 0])
    S = -Fh / 6 - (M[1] / J) * np.cross(Y, r)
    v = np.linalg.norm(S, axis=1)
    # tracción: giro alrededor del borde comprimido de la placa (lado seguro); Σt·z = −Mx, Σt·x = Mz
    hx, hz = G['Lz'] / 2, G['Lx'] / 2                     # semilargos de la placa en x y z de RISA
    t = np.full(6, max(F[1], 0.0) / 6)
    if abs(M[0]) > 0:
        ze = np.sign(M[0]) * hz; dd = np.abs(r[:, 2] - ze); t += abs(M[0]) * dd / (dd ** 2).sum()
    if abs(M[2]) > 0:
        xe = -np.sign(M[2]) * hx; dd = np.abs(r[:, 0] - xe); t += abs(M[2]) * dd / (dd ** 2).sum()
    return v, t, r, S


def lineas_ut(d, n):
    y = UT['y_inf']; R = G['Rc']
    segs = [((G['x0'] + R, y, G['z1']), (G['x1'] - R, y, G['z1'])), ((G['x0'] + R, y, G['z0']), (G['x1'] - R, y, G['z0'])),
            ((G['x0'], y, G['z0'] + R), (G['x0'], y, G['z1'] - R)), ((G['x1'], y, G['z0'] + R), (G['x1'], y, G['z1'] - R))]
    return [(aR(d, n, a), aR(d, n, b)) for a, b in segs]


def lineas_g1(d, n):
    y = G1['y']
    return [(aR(d, n, (x, y, G1['z'][0])), aR(d, n, (x, y, G1['z'][1]))) for x in G1['x']]


def lineas_g2(d, n):
    y = G2['y']
    return [(aR(d, n, (G2['x'][0], y, z)), aR(d, n, (G2['x'][1], y, z))) for z in G2['z']]


def campo(segs, F, M, nseg=40):
    """Grupo de filetes, método elástico (verif.grupo): q(r) = F/L + ω × r. M respecto del WP.
    Devuelve puntos, q [N/mm] por punto, tangentes, L, baricentro."""
    P, W = V.lineas(segs, nseg)
    T = V.tangentes(segs, nseg)
    L = W.sum(); c = (P * W[:, None]).sum(0) / L
    r = P - c
    Mc = traslada(F, M, c)
    K = sum(wi * (ri @ ri * np.eye(3) - np.outer(ri, ri)) for ri, wi in zip(r, W))
    q = F / L + np.cross(np.linalg.pinv(K) @ Mc, r)
    return P, q, T, L, c, Mc


def comp_filete(q, T, nrm):
    """σ⊥ (normal a la cara de apoyo), τ∥ (a lo largo del filete), τ⊥ (en el plano, normal al filete), por garganta unitaria."""
    s = q @ nrm
    tp = np.einsum('ij,ij->i', q, T)
    m = np.cross(nrm, T)
    to = np.einsum('ij,ij->i', q, m)
    return s, tp, to


# ------------------------------------------------------------------ chequeos de una combinación
def chequeos(d, n, lc):
    cs = B.caso(lc); nu = NU[cs]
    A = acciones(d, lc, n)
    F = sum(a[0] for a in A.values()); M = sum(a[1] for a in A.values())
    Pb, cb = bulones(d, n)
    Fb, Mb = F, traslada(F, M, cb)
    v, t, r, S = fuerzas_bulones(d, n, Fb, Mb)
    out = {}
    # B1 corte, B2 tracción, B3 interacción J3.8
    i = int(v.argmax()); out['B1'] = dict(dcr=v[i] / (0.75 * FNV * A_b), v=v[i], cap=0.75 * FNV * A_b)
    i = int(t.argmax()); out['B2'] = dict(dcr=t[i] / (0.75 * FNT * A_b), t=t[i], cap=0.75 * FNT * A_b)
    frv = v / A_b
    Fp = np.minimum(1.3 * FNT - FNT / (0.75 * FNV) * frv, FNT)
    u = t / (0.75 * Fp * A_b); i = int(u.argmax())
    out['B3'] = dict(dcr=u[i], v=v[i], t=t[i], frv=frv[i], Fp=Fp[i], cap=0.75 * Fp[i] * A_b)
    # B4 deslizamiento AISC J3.9 / J3.10 (Du = 1,13, Tb = 179 kN, nb = 1 por bulón)
    ks = np.maximum(1 - t / (DU * TB), 0); cap = 1.0 * MU * DU * TB * 1 * ks
    u = v / np.maximum(cap, 1e-9); i = int(u.argmax())
    out['B4'] = dict(dcr=u[i], v=v[i], t=t[i], ks=ks[i], cap=cap[i])
    # B5 ISO 5049-1 §6.3.1–6.3.2 (control): fuerza de servicio por bulón contra Ta y Na
    u1 = (v / nu) / TA[cs]; u2 = (t / nu) / NA[cs]; u = np.maximum(u1, u2); i = int(u.argmax())
    out['B5'] = dict(dcr=u[i], v=v[i], t=t[i], Ta=TA[cs], Na=NA[cs], u1=u1[i], u2=u2[i])
    # B6 aplastamiento y desgarro en BS-G (J3.11a), lc con el borde mínimo
    lc_ = E_MIN - G['dh'] / 2
    Rn = min(2.4 * d_b * G['t'] * FU_G, 1.2 * lc_ * G['t'] * FU_G)
    i = int(v.argmax()); out['B6'] = dict(dcr=v[i] / (0.75 * Rn), v=v[i], Rn=Rn, lcl=lc_, cap=0.75 * Rn)
    # B7 bloque de corte de BS-G (J4.3), interacción lineal de las dos direcciones del plano
    out['B7'] = dict(Fx=abs(Fb[0]), Fz=abs(Fb[2]))
    # B9 barrido de rosca: fuerza máxima en el bulón durante el servicio = precarga + tracción aplicada
    i = int(t.argmax()); out['R2'] = dict(t=t[i])
    # P1 flexión de BS-G por la tracción de un bulón
    i = int(t.argmax()); out['P1'] = dict(t=t[i])
    # W1 filete UT–testera
    segs = lineas_ut(d, n); P, q, T, L, c, Mc = campo(segs, F, M)
    qm = np.linalg.norm(q, axis=1); i = int(qm.argmax())
    out['W1'] = dict(q=qm[i], L=L, F=F, Mc=Mc, c=c)
    # W2 filete G1–G (todo el saliente) y W3 filete G2–G (toda la cruz vertical)
    for k, rol, f in (('W2', 'sal', lineas_g1), ('W3', 'cv', lineas_g2)):
        Fr, Mr, vr = A[rol]
        P, q, T, L, c, Mc = campo(f(d, n), Fr, Mr)
        qm = np.linalg.norm(q, axis=1); i = int(qm.argmax())
        out[k] = dict(q=qm[i], L=L, F=Fr, Mc=Mc, c=c, v=vr)
    # P2/P3 chapa G1 y G2 en la sección de la soldadura (mismo esfuerzo del filete)
    for k, w, gg in (('P2', 'W2', G1), ('P3', 'W3', G2)):
        Fr, Mc = out[w]['F'], out[w]['Mc']
        Lb = abs(gg['z'][1] - gg['z'][0]) if gg is G1 else abs(gg['x'][1] - gg['x'][0])
        tt = gg['t']
        # ejes: normal a G (y), eje del filete (s) y normal al plano de la cartela (m)
        nS = np.array([1.0, 0, 0]) if gg is G1 else np.array([0, 0, 1.0])
        sS = np.array([0, 0, 1.0]) if gg is G1 else np.array([1.0, 0, 0])
        nm, ss = dR(d, n, nS), dR(d, n, sS); Y = np.array([0, 1.0, 0])
        N = abs(Fr @ Y); Vs = abs(Fr @ ss); Vm = abs(Fr @ nm)
        Min = abs(Mc @ nm); Mout = abs(Mc @ ss)
        A_ = Lb * tt; S_in = tt * Lb ** 2 / 6; S_out = Lb * tt ** 2 / 6
        sig = N / A_ + Min / S_in + Mout / S_out
        tau = math.hypot(Vs, Vm) / A_
        out[k] = dict(N=N, Vs=Vs, Vm=Vm, Min=Min, Mout=Mout, A=A_, S_in=S_in, S_out=S_out, L=Lb, sig=sig, tau=tau,
                      dcr=max(sig / (0.9 * FY_G), tau / (1.0 * 0.6 * FY_G)))
    # control de equilibrio del grupo de bulones: ΣS + F_h = 0 y Σ r×S + M_y = 0
    res_F = np.linalg.norm(S.sum(0) + np.array([Fb[0], 0, Fb[2]]))
    res_M = abs(np.cross(r, S).sum(0)[1] + Mb[1])
    return out, dict(F=F, Mb=Mb, v=v, t=t, S=S, r=r, res_F=res_F, res_M=res_M, Fb=Fb, cb=cb,
                     A={k: (a[0], a[1], a[2]) for k, a in A.items()})


# ------------------------------------------------------------------ capacidades fijas
def bloque():
    t = G['t']
    DN = G['dh'] + 2.0                    # ancho del agujero en el área neta (AISC 360-22 B4.3b)
    # dirección lateral (x del STEP, z de RISA): dos planos de corte por las filas, hasta el borde; tracción entre filas
    Agv = 2 * (30 + 360) * t; Anv = 2 * (390 - 2.5 * DN) * t; Ant = (160 - DN) * t
    Rl = min(0.6 * FU_G * Anv + FU_G * Ant, 0.6 * FY_G * Agv + FU_G * Ant)
    # dirección de la luz (z del STEP, x de RISA): dos planos por las columnas extremas; tracción entre ellas
    Agv2 = 2 * (30 + 160) * t; Anv2 = 2 * (190 - 1.5 * DN) * t; Ant2 = (360 - 2 * DN) * t
    Rs = min(0.6 * FU_G * Anv2 + FU_G * Ant2, 0.6 * FY_G * Agv2 + FU_G * Ant2)
    return dict(lat=dict(Agv=Agv, Anv=Anv, Ant=Ant, Rn=Rl, phiRn=0.75 * Rl),
                luz=dict(Agv=Agv2, Anv=Anv2, Ant=Ant2, Rn=Rs, phiRn=0.75 * Rs))


BLQ = bloque()


def fin(o):
    """Completa los DCR que dependen de capacidades fijas."""
    b = o['B7']
    b['dcr'] = b['Fz'] / BLQ['lat']['phiRn'] + b['Fx'] / BLQ['luz']['phiRn']
    # barrido: (Fp + t) contra φ·0,6·Fu·A_SN·Le (M20×45, D-114)
    Rs = 0.6 * FU_UT * A_SN * LE['M20x45']
    o['R2'].update(dcr=(TB + o['R2']['t']) / (0.75 * Rs), Rn=Rs, cap=0.75 * Rs)
    # flexión de G (F11-1) y control ISO
    M = o['P1']['t'] * B_FLEX; Z = P_FLEX * G['t'] ** 2 / 4; S = P_FLEX * G['t'] ** 2 / 6
    o['P1'].update(M=M, Z=Z, S=S, cap=0.9 * FY_G * min(Z, 1.5 * S), dcr=M / (0.9 * FY_G * min(Z, 1.5 * S)), sig=M / S)
    # metal base (J4.2(b); Manual parte 9, ec. 9-2 y 9-3): tapa de la testera (un filete) y chapas G1 y G2 (dos filetes enfrentados)
    for k, w, cb in (('M1', 'W1', B.corte(FY_G, 360) * TAPA['t']), ('M2', 'W2', B.corte(FY_G, 360) * 12.7 / 2), ('M3', 'W3', B.corte(FY_G, 360) * 12.7 / 2)):
        o[k] = dict(o[w], dcr=o[w]['q'] / cb, cap=cb)
    for k, h in (('W1', H_UT), ('W2', H_GG), ('W3', H_GG)):
        o[k].update(V.filete(o[k]['q'], h, o['_caso'], FY_G))
    return o


def estatica():
    best, best35, todo = {}, {}, []
    for p in risa.AMBAS:
        d = risa.corrida(p, risa.VIG)
        for lc in d['LC']:
            cs = B.caso(lc)
            if not cs:
                continue
            for n in nodos(d):
                o, dem = chequeos(d, n, lc)
                o['_caso'] = cs
                o = fin(o)
                for k, r in o.items():
                    if k.startswith('_'):
                        continue
                    for bb, ok in ((best, True), (best35, p != POS40)):
                        if ok and r['dcr'] > bb.get(k, dict(dcr=-1))['dcr']:
                            bb[k] = dict(r, pos=p, lc=lc, caso=cs, nudo=n, dem=dem)
    return best, best35


# ------------------------------------------------------------------ fatiga (ISO 5049-1 §7, clase C)
def fatiga():
    ser = {}
    for p in risa.AMBAS:
        d = risa.corrida(p, risa.VIG)
        for lc in range(8, 18):
            for n in nodos(d):
                A = acciones(d, lc, n)
                F = sum(a[0] for a in A.values()) / B.NU['I']; M = sum(a[1] for a in A.values()) / B.NU['I']
                Y = np.array([0, 1.0, 0])
                grupos = [('UT', lineas_ut(d, n), F, M, H_UT)]
                grupos += [('G1', lineas_g1(d, n), A['sal'][0] / 1.5, A['sal'][1] / 1.5, H_GG),
                           ('G2', lineas_g2(d, n), A['cv'][0] / 1.5, A['cv'][1] / 1.5, H_GG)]
                for gid, segs, Fg, Mg, h in grupos:
                    P, q, T, L, c, Mc = campo(segs, Fg, Mg)
                    s, tp, to = comp_filete(q, T, Y)
                    a = 0.707 * h
                    for nm_, arr in (('s', s / a), ('tp', tp / a), ('to', to / a)):
                        ser.setdefault((gid, nm_, n), []).append((arr, p, lc))
                # placa G en el agujero: flexión por la tracción del bulón (W1, cota K3)
                Pb, cb = bulones(d, n)
                v, t, r, S = fuerzas_bulones(d, n, F, traslada(F, M, cb))
                sig = t * B_FLEX / (P_FLEX * G['t'] ** 2 / 6)
                ser.setdefault(('G', 'g', n), []).append((sig, p, lc))
    res = {}
    for (gid, nm_, n), L in ser.items():
        for excl in (False, True):
            LL = [x for x in L if not (excl and x[1] == POS40)]
            Ar = np.array([x[0] for x in LL])                          # (combinaciones, puntos)
            for j in range(Ar.shape[1]):
                capf = {'s': lambda kp, sm: B.sigma_D('C', 'K4', kp, sm, FY_G), 'g': lambda kp, sm: B.sigma_D('C', 'K3', kp, sm, FY_G)}.get(nm_, lambda kp, sm: V.tau_D(kp))
                smax, sotro, kap, i = B.ciclo_lc(Ar[:, j], [x[2] for x in LL], capf)   # batch por combinación
                if abs(smax) < 1e-9:
                    continue
                if nm_ == 's':
                    cap = B.sigma_D('C', 'K4', kap, smax, FY_G); det = '451 (K4), t.21'
                elif nm_ == 'g':
                    cap = B.sigma_D('C', 'K3', kap, smax, FY_G); det = 'W12 (W1), cota K3 de t.21'
                else:
                    cap = V.tau_D(kap); det = 't.24'
                u = abs(smax) / cap
                key = (gid, nm_, '35' if excl else 'todo')
                if u > res.get(key, dict(dcr=-1))['dcr']:
                    res[key] = dict(dcr=u, smax=smax, sotro=sotro, kappa=kap, cap=cap, det=det, nudo=n, pos=LL[i][1], lc=LL[i][2])
    return res


def js(o):
    if isinstance(o, dict):
        return {str(k): js(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [js(v) for v in o]
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    return o


def autocontrol(best):
    assert abs(A_SN - 55.0) < 0.1                                   # coincide con el valor tabulado VDI 2230 (S-T06)
    assert abs(F_P * MU / NU_T['I'] / 1e3 - 33.2) < 0.1             # ISO 5049-1 t.14, M20, μ 0,3, caso I
    assert abs(NA['I'] / 1e3 - 41.0) < 0.7                          # ISO 5049-1 t.16, M20, lg 16, caso I: 41,6 (φ 0,42)
    assert 29.0 < E_MIN < 29.5
    for k, r in best.items():
        assert r['dem']['res_F'] < 1e-6 * max(1.0, abs(r['dem']['Fb']).max()), k
        assert r['dem']['res_M'] < 1e-6 * max(1.0, abs(r['dem']['Mb']).max()), k


def main():
    best, best35 = estatica()
    autocontrol(best)
    fat = fatiga()
    geo = dict(E_MIN=E_MIN, A_SN=A_SN, D2=D2, LE=LE, NA=NA, TA=TA, LG=LG, BLQ=BLQ, y_punta=y_punta, y_cabeza=y_cabeza,
               penetra_tapa=TAPA['y_sup'] - y_punta, A_b=A_b, A_s=A_s, FNT=FNT, FNV=FNV, F_P=F_P,
               R_bulon=A_s * 1200.0, R_barrido_nom={k: 0.6 * FU_UT * A_SN * v for k, v in LE.items()},
               L_UT=2 * ((G['Lx'] - 2 * G['Rc']) + (G['Lz'] - 2 * G['Rc'])),
               B8=dict(e_min=E_MIN, e_req=26.0, s_min=min(160.0, 180.0), s_req=8 / 3 * d_b, claro=160.0 - G['dh'],
                       e_max=30.0, e_max_adm=min(12 * G['t'], 150.0), dcr=max(26.0 / E_MIN, 8 / 3 * d_b / 160.0, 30.0 / min(12 * G['t'], 150.0))),
               R1=dict(dcr=A_s * 1200.0 / (0.6 * FU_UT * A_SN * LE['M20x45'])),
               G1=G1, G2=G2, H_UT=H_UT, H_GG=H_GG, B_FLEX=B_FLEX, P_FLEX=P_FLEX, FY_UT=FY_UT, FU_UT=FU_UT)
    D = dict(estatica=best, estatica35=best35, fatiga={f'{a}|{b}|{c}': v for (a, b, c), v in fat.items()}, geo=geo)
    json.dump(js(D), open(AQUI / 'datos.json', 'w'), indent=1, ensure_ascii=False)
    print('estática (todas / sin 40 kN):')
    for k in sorted(best):
        r, r35 = best[k], best35[k]
        print(f"  {k}: {r['dcr']:.3f} / {r35['dcr']:.3f}  {r['pos']} LC{r['lc']} {r['nudo']}")
    print('fatiga:')
    for k in sorted(fat):
        r = fat[k]; print(f"  {k}: {r['dcr']:.3f} smax {r['smax']:.1f} k {r['kappa']:.2f} adm {r['cap']:.1f}")
    print('geo:', {k: (round(v, 2) if isinstance(v, float) else v) for k, v in geo.items() if k not in ('BLQ',)})


if __name__ == '__main__':
    main()
