"""UA-3 · Llave inferior de las columnas de la unión central (chapas E y H, 4 M20 10.9 por llave, 2 llaves).
Cálculo y memoria (formato C). Uso: python3 calc.py  ->  salida/memoria-UA3-llave-EH.pdf y salida.txt

Rige AISC 360-22 (resistencias, LRFD); ISO 5049-1:1994 de control estático y para la fatiga (D-97, D-98).
Unidades internas: N, mm, MPa. RISA da kN y kN·m.

DEMANDA. El modelo estructural (RISA V19) no une las columnas de las dos mitades (barras M2/M14 en x = −63 y
M629/M631 en x = +63 sin vínculo entre sí): la fuerza de la llave E/H no está en el reporte y no se reconstruye (D-46).
Pendiente P-EH1. Como cota, solo por la interpretación I-EH1 (pendiente de aprobación), se aplica entera a la llave la
fuerza en el plano del reticulado que cruza el corte x = 0 (cordón + riel del mismo reticulado, misma combinación),
calculada en corte.py.

Geometría medida en el STEP del 7 dic 2026 con geom_step.py (geom_step.json) y lib/step_chapas.json.
"""
import json, math, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
LIB = AQUI.parents[1] / 'lib'
sys.path.insert(0, str(LIB)); sys.path.insert(0, str(AQUI))
import risa, base as B, verif as V, corte as CT
from doc import Doc, fm, al, chequeo, tabla, estado
from doc import paso as _paso


def paso(tit, exp, eq, ref):
    """Paso en bloque: título, qué se calcula, ecuación, referencia (orden de lectura)."""
    return _paso(tit, eq, ref, exp)

OUT = []
def log(*a):
    OUT.append(' '.join(str(x) for x in a))

# ============================================================ datos (STEP, normas, decisiones)
G = json.load(open(AQUI / 'geom_step.json'))
def caja(nom):
    return [g for g in G if g['pieza'] == nom]
_E = caja('10.03.01.03 - E_E')[0]; _H = sorted(caja('10.03.01.03 - H_H'), key=lambda g: g['caja'][0])
hol = sorted({(c['p'][1], c['p'][2]) for c in _E['cil'] if abs(c['r'] - 11.0) < 1e-6})
YB = [p[0] for p in hol]; ZB = hol[0][1]                       # filas de bulones (y) y columna (z) en el STEP
assert len(YB) == 4 and all(abs(p[1] - ZB) < 1e-6 for p in hol)
d, dh, nb = 20.0, 2 * 11.0, 4                                   # M20, agujero Ø22 (STEP)
s = YB[1] - YB[0]                                              # paso entre filas
xE0, yE0, zE0, xE1, yE1, zE1 = _E['caja']
tE = round(xE1 - xE0, 2)                                       # 12,7
hP = yE1 - yE0                                                 # 250 (alto de E y de H)
xH = [h['caja'] for h in _H if h['caja'][0] > 0]               # las dos H del lado x > 0
tH = round(xH[0][3] - xH[0][0], 2)                             # 6,35
gap = round(xE0 - xH[0][3], 2) if xE0 > 0 else None
# lado x > 0 del STEP: E 743,65–756,35; H 736,3–742,65 y 757,35–763,7
EpX = [g for g in caja('10.03.01.03 - E_E') if g['caja'][0] > 0][0]['caja']
gap = round(EpX[0] - xH[0][3], 2)
ybot, ytop = yE0, yE1
eb_bot, eb_top = YB[0] - ybot, ytop - YB[-1]                   # 47 y 35
zE_ext, zH_ext = zE1, min(h['caja'][2] for h in _H)            # 51 y −71
eE_z, eH_z = zE_ext - ZB, ZB - zH_ext                          # 35 y 87
tubE = [g for g in G if g['pieza'].endswith('CUP-E') and g['caja'][0] > 0][0]['caja']
tubH = [g for g in G if g['pieza'].endswith('CUP-H') and g['caja'][0] > 0][0]['caja']
zcaraE, zcaraH = tubE[5], tubH[2]                              # caras del tubo hacia la junta: −79 y 79
eE, eH = ZB - zcaraE, zcaraH - ZB                              # 95 y 63: línea de bulones a la cara del tubo
Btub = tubE[3] - tubE[0]                                       # 80
chE = 12.7                                                     # chaflán de las esquinas libres (contorno del STEP)
ycen_b, ycen_p = np.mean(YB), (ybot + ytop) / 2
dyc = abs(ycen_b - ycen_p)                                     # 6: bulones respecto del centro de la chapa

# materiales y bulonería (D-94, D-93, t.J3.2, t.J3.1M, ISO t.14)
FyP, FuP = B.FY_F24, B.FU_F24                                  # chapas E y H F-24 (t ≤ 16)
FyT, FuT = B.FY_TUBO, B.FU_TUBO                                # columna 80×80×6,35 grado I
tT = B.K_T * 6.35                                              # espesor de diseño 0,93·t
Ab = math.pi * d ** 2 / 4
Fnv, Fnt = 470.0, 780.0                                        # Group 150, rosca no excluida (N)
Tb_tab, Tb = 179e3, 155e3                                      # t.J3.1M; precarga especificada (ISO t.14, decisión 9 dic)
Du, hf, ns, mu = 1.13, 1.0, 2, 0.30                            # J3.9; clase A (sin granallar, D-06)
F_iso, mu_iso = 155e3, 0.30                                    # ISO 5049-1 t.14 (M20, 0,7·Rp0,2) y t.12
NU_T = {'I': 1.4, 'II': 1.25, 'III': 1.1}                      # ISO t.13
hw = 6.0                                                       # filete (S-EH2)
Lw = hP                                                        # largo de cada filete (alto de la chapa)
K_E = 1.2                                                      # longitud efectiva de la chapa comprimida (I-EH5)
E_ac = 200000.0
NU = B.NU
POS_40 = 'RUEDA IZQ - CENTRO DERECHO'                          # S-PN2

log('Geometría STEP: filas y =', YB, 'columna z =', ZB, 'paso', s, 'tE', tE, 'tH', tH, 'luz E-H', gap,
    'bordes', eb_bot, eb_top, eE_z, eH_z, 'brazos', eE, eH, 'dy', dyc)

# ============================================================ capacidades fijas
phi_v = 0.75
Rnv_b = Fnv * Ab * 2                                           # J3-1, dos planos
Rnt_b = Fnt * Ab
Rns_b = mu * Du * hf * Tb * ns                                 # J3-4 (φ = 1,00, agujero estándar)
Rns_tab = mu * Du * hf * Tb_tab * ns

# contornos de las chapas en su plano (z, y) del STEP (lib/step_chapas.json, chaflanes incluidos)
POLY = {'E': [(zE0, ybot), (zE1 - chE, ybot), (zE1, ybot + chE), (zE1, ytop - chE), (zE1 - chE, ytop), (zE0, ytop)],
        'H': [(zH_ext + chE, ybot), (159.0, ybot), (159.0, ytop), (zH_ext + chE, ytop), (zH_ext, ytop - chE), (zH_ext, ybot + chE)]}
TPL = {'E': tE, 'H': 2 * tH}                                   # espesor que carga cada bulón (H: dos chapas)
ECC = {'E': eE, 'H': eH}
EZ = {'E': eE_z, 'H': eH_z}


def ray_poly(p, u, poly):
    best = np.inf
    n = len(poly)
    for i in range(n):
        a, b = np.array(poly[i]), np.array(poly[(i + 1) % n])
        M = np.array([u, a - b]).T
        if abs(np.linalg.det(M)) < 1e-12:
            continue
        t, w = np.linalg.solve(M, a - p)
        if t > 1e-9 and -1e-9 <= w <= 1 + 1e-9:
            best = min(best, t)
    return best


def ray_hole(p, u, c, r):
    q = p - c; bq = q @ u; cq = q @ q - r * r
    disc = bq * bq - cq
    if disc < 0:
        return np.inf
    t = -bq - math.sqrt(disc)
    return t if t > 0 else np.inf


def lc_bulon(pl, i, u):
    """Distancia libre lc en la dirección u (y en −u, la menor: el signo z STEP–RISA no está fijado, S-048)."""
    p = np.array([ZB, YB[i]])
    out = np.inf
    for uu in (u, -u):
        t = ray_poly(p, uu, POLY[pl]) - dh / 2
        for j, yj in enumerate(YB):
            if j != i:
                t = min(t, ray_hole(p, uu, np.array([ZB, yj]), dh / 2) - dh / 2)
        out = min(out, t)
    return out


def apl(pl, Fz, Fy):
    """Aplastamiento y desgarro (J3-6a, J3-6c) del bulón más exigido de la chapa pl con la fuerza por bulón (Fz, Fy)/4."""
    f = math.hypot(Fz, Fy) / nb
    if f == 0:
        return 0.0, None
    u = np.array([Fz, Fy]) / math.hypot(Fz, Fy)
    t = TPL[pl]
    worst = None
    for i in range(nb):
        lc = lc_bulon(pl, i, u)
        Rn = min(2.4 * d * t * FuP, 1.2 * lc * t * FuP)
        r = f / (0.75 * Rn)
        if worst is None or r > worst[0]:
            worst = (r, dict(i=i, lc=lc, Rn=Rn, f=f, br=2.4 * d * t * FuP, to=1.2 * lc * t * FuP, u=u))
    return worst


# bloque de corte (J4-5), Ubs = 1
def bloque(pl):
    t = TPL[pl]; ez = EZ[pl]
    Lg = (nb - 1) * s
    out = {}
    for nom, ey in (('arriba', eb_top), ('abajo', eb_bot)):               # carga vertical hacia el borde ey
        Agv = (ey + Lg) * t; Anv = (ey + Lg - (nb - 0.5) * dh) * t; Ant = (ez - dh / 2) * t
        Rn = min(0.6 * FuP * Anv + FuP * Ant, 0.6 * FyP * Agv + FuP * Ant)
        out['v_' + nom] = dict(Agv=Agv, Anv=Anv, Ant=Ant, Rn=Rn)
    Agv = 2 * ez * t; Anv = 2 * (ez - dh / 2) * t; Ant = (Lg - (nb - 1) * dh) * t    # carga a lo largo de la luz
    out['h'] = dict(Agv=Agv, Anv=Anv, Ant=Ant, Rn=min(0.6 * FuP * Anv + FuP * Ant, 0.6 * FyP * Agv + FuP * Ant))
    out['Rv'] = min(out['v_arriba']['Rn'], out['v_abajo']['Rn'])
    return out


BLQ = {pl: bloque(pl) for pl in ('E', 'H')}


def chapa_cara(pl):
    """Sección bruta de la chapa en la cara del tubo: área, módulos y pandeo (J4.4 / E3)."""
    t = TPL[pl]; A = hP * t; Z = t * hP ** 2 / 4; S = t * hP ** 2 / 6
    tt = tE if pl == 'E' else tH                                  # cada chapa pandea sola
    r = tt / math.sqrt(12); Lcr = K_E * ECC[pl] / r
    if Lcr <= 25:
        Fn = FyP; ec = 'J4-6'
    else:
        Fe = math.pi ** 2 * E_ac / Lcr ** 2
        Fn = 0.658 ** (FyP / Fe) * FyP if FyP / Fe <= 2.25 else 0.877 * Fe
        ec = 'E3-2' if FyP / Fe <= 2.25 else 'E3-3'
    An = (hP - nb * dh) * t
    return dict(A=A, Z=Z, S=S, r=r, Lcr=Lcr, Fn=Fn, ec=ec, An=An, Fe=(math.pi ** 2 * E_ac / Lcr ** 2))


CH = {pl: chapa_cara(pl) for pl in ('E', 'H')}
Iw = 2 * Lw ** 3 / 12                                             # dos filetes colineares en el plano (por unidad de garganta)
Lwt = 2 * Lw


def filetes(pl, Fz, Fy):
    """Método elástico del grupo de 2 filetes paralelos de largo Lw en la cara del tubo (en el plano de la chapa)."""
    M = abs(Fy) * ECC[pl] + abs(Fz) * dyc
    qn = abs(Fz) / Lwt + M * (Lw / 2) / Iw
    qy = abs(Fy) / Lwt
    return math.hypot(qn, qy), qn, qy, M


# columna: tensión en la cara (Qf, K1-3) en las dos estaciones que encierran la llave (y RISA 800–1050)
COLS = {'+750': ('M2', 'M629'), '-750': ('M14', 'M631')}
YRISA = (ybot + 1225.0, ytop + 1225.0)                            # STEP y + 1225 (riel 2200 ↔ 975; cordón 250 ↔ −975)
SC = B.SEC['80X80X6.35']


def f_op(dd, lc, lado):
    """Mayor tensión de compresión en la cara de las dos columnas del reticulado, en las estaciones del modelo que
    encierran la llave (sin interpolar, como S-PN1)."""
    ix = dd['LC'].index(lc)
    best = 0.0
    for m in COLS[lado]:
        i, j, _ = dd['M'][m]
        y0, y1 = dd['N'][i][1], dd['N'][j][1]
        paso_ = abs(y1 - y0) / 4
        for st in range(5):
            y = y0 + (y1 - y0) * st / 4
            if YRISA[0] - paso_ < y < YRISA[1] + paso_:
                v = dd['S'][m][ix, st]
                best = max(best, v[0] * 1e3 / SC['A'] + (abs(v[4]) + abs(v[5])) * 1e6 / SC['Sy'])
    return best


# ============================================================ barrido de combinaciones (estática, V19_Roz)
def chequeos(Fz, Fy, cs, fop):
    """Fz: fuerza a lo largo de la luz; Fy: vertical [N], ×ν. Devuelve {id: (dcr, detalle)}."""
    nu = NU[cs]; R = math.hypot(Fz, Fy); fb = R / nb
    r = {}
    r['B1'] = (fb / (phi_v * Rnv_b), dict(fb=fb))
    r['B2'] = (fb / (1.0 * Rns_b), dict(fb=fb))
    Ta = F_iso * mu_iso / NU_T[cs]
    r['B2iso'] = ((fb / nu) / (2 * Ta), dict(fb=fb, Ta=Ta))
    for pl in ('E', 'H'):
        a = apl(pl, Fz, Fy)
        r['A' + pl] = (a[0], a[1])
        bq = BLQ[pl]
        r['K' + pl] = (abs(Fy) / (0.75 * bq['Rv']) + abs(Fz) / (0.75 * bq['h']['Rn']), dict(Fy=Fy, Fz=Fz))
        c = CH[pl]
        M = abs(Fy) * ECC[pl] + abs(Fz) * dyc
        r['V' + pl] = (abs(Fy) / (1.0 * 0.6 * FyP * c['A']), dict(M=M))
        Pc = 0.9 * min(FyP, c['Fn']) * c['A']                     # tracción o compresión (signo no fijado: la menor)
        r['F' + pl] = (abs(Fz) / Pc + M / (0.9 * FyP * c['Z']), dict(M=M, Pc=Pc))
        sig = abs(Fz) / c['A'] + M / c['S']; tau = 1.5 * abs(Fy) / c['A']
        scp = math.sqrt(sig ** 2 + 3 * tau ** 2)
        r['F' + pl + 'iso'] = (scp / FyP, dict(sig=sig, tau=tau, scp=scp))
        r['N' + pl] = (abs(Fy) / (0.75 * 0.6 * FuP * c['An']) + abs(Fz) / (0.75 * FuP * c['An']), {})
        q, qn, qy, Mw = filetes(pl, Fz, Fy)
        fw = V.filete(q, hw, cs, Fy_base=FyT)
        r['W' + pl] = (fw['dcr'], dict(q=q, qn=qn, qy=qy, M=Mw, fw=fw))
        r['W' + pl + 'iso'] = (fw['Uiso'], {})
        r['T' + pl] = (q / (0.75 * 0.6 * FuT * tT), dict(q=q))        # pared del tubo junto al filete, J4-4
        tp = tE if pl == 'E' else tH
        Fd = abs(Fz) if pl == 'E' else abs(Fz) / 2
        pw = V.placa_long(Fd, Btub, tT, FyT, tp, hP, fop, Fu=FuT, Fyp=FyP)
        r['P' + pl] = (pw['dcr'], dict(pw=pw, Fd=Fd))
    r['PU'] = (R / (0.75 * 0.6 * FuT * tT * 2 * hP), dict(R=R))
    return r


rows = []          # (pos, lc, caso, lado, Fz, Fy, res)
for p in risa.POS:
    dd = risa.corrida(p, 'V19_Roz')
    for lc in dd['LC']:
        cs = B.caso(lc)
        if cs is None:
            continue
        for lado in CT.LADOS:
            c = CT.corte(dd, lc, lado)
            F = c['tot'] * 1e3
            Fz, Fy = F[0], F[1]                                   # RISA x (luz) ↔ STEP z; RISA y vertical
            fop = f_op(dd, lc, lado)
            rows.append((p, lc, cs, lado, Fz, Fy, F[2], fop, chequeos(Fz, Fy, cs, fop), c))

IDS = list(rows[0][8].keys())
GOV, GOV35 = {}, {}
for k in IDS:
    GOV[k] = max(rows, key=lambda t: t[8][k][0])
    GOV35[k] = max((t for t in rows if t[0] != POS_40), key=lambda t: t[8][k][0])
for k in IDS:
    g, g2 = GOV[k], GOV35[k]
    log(f'{k:7s} {g[8][k][0]:.3f}  {g[0]} LC{g[1]} {g[2]} {g[3]} | sin 40 kN {g2[8][k][0]:.3f} {g2[0]} LC{g2[1]}')
Rmax = max(rows, key=lambda t: math.hypot(t[4], t[5]))
log('R máx', Rmax[:4], round(math.hypot(Rmax[4], Rmax[5]) / 1e3, 2), 'kN; Fz lateral', round(Rmax[6] / 1e3, 2))
Fzl = max(rows, key=lambda t: abs(t[6]))
log('lateral máx', Fzl[:4], round(Fzl[6] / 1e3, 2))

# ============================================================ fatiga (V19_V2, LC 8–17 ÷ 1,5)
SER = CT.fatiga()
FAT = {}


def fat_item(nom, fun, det, Fy_):
    """Un ciclo por punto dentro de cada LC del caso I, recorriendo las posiciones (batch); con y sin la posición de 40 kN (S-PN2)."""
    for clave, filtro in ((nom, lambda p: True), (nom + '35', lambda p: p != POS_40)):
        best = None
        for lado, L0 in SER.items():
            L = [t for t in L0 if filtro(t[0])]
            for s1 in (1, -1):
                for s2 in (1, -1):
                    v = np.array([fun(F * 1e3, s1, s2) for _, _, F in L])
                    smax, sotro, kap, i = B.ciclo_lc(v, [t[1] for t in L], (lambda kp, sm: V.tau_D(kp)) if det == 't24' else (lambda kp, sm: B.sigma_D('C', det, kp, sm, Fy_)))   # batch por combinación
                    sD = V.tau_D(kap) if det == 't24' else B.sigma_D('C', det, kap, smax, Fy_)
                    u = abs(smax) / sD if sD else 0
                    if best is None or u > best['u']:
                        best = dict(u=float(u), smax=smax, sotro=sotro, kap=kap, sD=float(sD), lado=lado, pos=L[i][0], lc=L[i][1])
        FAT[clave] = best


for pl in ('E', 'H'):
    c = CH[pl]; e = ECC[pl]
    fat_item('F1' + pl, lambda F, s1, s2, c=c, e=e: s1 * F[0] / c['A'] + s2 * (F[1] * e + s1 * F[0] * dyc) / c['S'], 'K4', FyP)
    fat_item('F2' + pl, lambda F, s1, s2, e=e: (s1 * F[0] / Lwt + s2 * (F[1] * e + s1 * F[0] * dyc) * (Lw / 2) / Iw) / (0.707 * hw), 'K4', FyT)
    fat_item('F3' + pl, lambda F, s1, s2: F[1] / Lwt / (0.707 * hw), 't24', FyT)
    fat_item('F4' + pl, lambda F, s1, s2, c=c: s1 * F[0] / c['An'], 'W1', FyP)
for k, v in FAT.items():
    log('fatiga', k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})

# separaciones y bordes (J3.3–J3.6)
GEO = [('Agujero estándar M20 (t.J3.3M)', 22.0, dh, 'igual'),
       ('Separación mínima $2\\tfrac23 d$ (J3.4)', 2 * 2 / 3 * d + 2 * d / 3 * 0 + (8 / 3 * d - 2 * 2 / 3 * d), s, 'min'),
       ('Distancia libre entre agujeros $\\ge d$ (J3.4)', d, s - dh, 'min'),
       ('Borde mínimo (t.J3.4M)', 26.0, min(eb_top, eb_bot, eE_z, eH_z), 'min'),
       ('Borde máximo E: $12t \\le 150$ (J3.6)', min(12 * tE, 150), min(eb_top, eb_bot, eE_z), 'max'),
       ('Borde máximo H: $12t \\le 150$ (J3.6)', min(12 * tH, 150), min(eb_top, eb_bot, eH_z), 'max'),
       ('Separación máxima $24t \\le 300$ (J3.6a)', min(24 * tH, 300), s, 'max')]
GEO[1] = ('Separación mínima $2\\tfrac{2}{3}\\,d$ (J3.4)', 8 / 3 * d, s, 'min')
GEO_DCR = max((req / prov if k == 'min' else prov / req) for _, req, prov, k in GEO if k != 'igual')
log('geometría DCR', round(GEO_DCR, 3))

Path(AQUI / 'salida.txt').write_text('\n'.join(OUT) + '\n', encoding='utf-8')

# ============================================================ memoria
POSN = {'IZQUIERDA': 'Izquierda', 'IZQUIERDA-CENTRO': 'Izquierda-centro', 'RUEDA DER - CENTRO IZQUIERDO': 'Rueda der.--centro izq.',
        'CENTRADO': 'Centrado', 'RUEDA IZQ - CENTRO DERECHO': 'Rueda izq.--centro der.$^{\\ast}$', 'DERECHA-CENTRO': 'Derecha-centro',
        'DERECHA': 'Derecha'}


def comb(g):
    return f"{POSN[g[0]]}, LC\\,{g[1]} (caso {g[2]}, $z = {g[3]}$)"


def dem_txt(g, k):
    return f"$R = {fm(math.hypot(g[4], g[5]) / 1e3, 1)}$\\,kN"


def kN(x, n=1):
    return fm(x / 1e3, n)


def u35(k):
    return fm(GOV35[k][8][k][0], 2)


TIT = {'B1': 'Corte de los bulones', 'B2': 'Deslizamiento', 'AE': 'Aplastamiento y desgarro en E', 'AH': 'Aplastamiento y desgarro en H',
       'KE': 'Bloque de corte en E', 'KH': 'Bloque de corte en H', 'VE': 'Corte de E en la cara del tubo', 'VH': 'Corte de H en la cara del tubo',
       'FE': 'Axial y flexión de E en la cara del tubo', 'FH': 'Axial y flexión de H en la cara del tubo',
       'NE': 'Sección neta de E en los agujeros', 'NH': 'Sección neta de H en los agujeros',
       'WE': 'Filetes de E a la columna', 'WH': 'Filetes de H a la columna', 'TE': 'Pared de la columna junto a los filetes de E',
       'TH': 'Pared de la columna junto a los filetes de H', 'PE': 'Pared de la columna bajo E (líneas de fluencia)',
       'PH': 'Pared de la columna bajo H (líneas de fluencia)', 'PU': 'Punzonamiento de la pared de la columna'}
CLA = {'B1': 'J3.7', 'B2': 'J3.9', 'AE': 'J3.11a', 'AH': 'J3.11a', 'KE': 'J4.3', 'KH': 'J4.3', 'VE': 'J4.2(a)', 'VH': 'J4.2(a)',
       'FE': 'J4.1(a), J4.4, J4.5', 'FH': 'J4.1(a), J4.4, J4.5', 'NE': 'J4.1(b), J4.2(b)', 'NH': 'J4.1(b), J4.2(b)',
       'WE': 'J2.4', 'WH': 'J2.4', 'TE': 'J4.2(b)', 'TH': 'J4.2(b)', 'PE': 'K1.3, DG 24 t.7-2', 'PH': 'K1.3, DG 24 t.7-2', 'PU': 'J4.2(b)'}
EST = ['B1', 'B2', 'AE', 'AH', 'KE', 'KH', 'VE', 'VH', 'FE', 'FH', 'NE', 'NH', 'WE', 'WH', 'TE', 'TH', 'PE', 'PH', 'PU']
FATT = {'F1': 'Chapa en el pie del filete (451, K4)', 'F2': 'Filete, $\\sigma_\\perp$ (451, K4)', 'F3': 'Filete, $\\tau_\\parallel$ (t.24)',
        'F4': 'Chapa en los agujeros (W12, curva W1)'}
allr = [(k, GOV[k][8][k][0]) for k in EST] + [('GEO', GEO_DCR)] + [(k, v['u']) for k, v in FAT.items() if not k.endswith('35')]
kgov = max(allr, key=lambda t: t[1])[0]
log('gobierna', kgov, max(allr, key=lambda t: t[1])[1])
Path(AQUI / 'salida.txt').write_text('\n'.join(OUT) + '\n', encoding='utf-8')

D = Doc('Llave inferior de columnas E/H (UA-3)', 'Unión central del puente recuperador Scrapper (Nómade)',
        'Llave inferior E/H (UA-3)', rev='0', fecha='15 de diciembre de 2026')
D.pre = D.pre.replace(r'\usepackage{needspace}', r'\usepackage{needspace}' + '\n\\usepackage{shigley-tikz}')

port = []
for k in EST:
    port.append((f"{TIT[k]} (AISC {CLA[k]})", GOV[k][8][k][0], k == kgov))
port.append(('Separaciones y bordes (AISC J3.3--J3.6)', GEO_DCR, kgov == 'GEO'))
for k in ('F1', 'F2', 'F3', 'F4'):
    kk = max((k + 'E', k + 'H'), key=lambda x: FAT[x]['u'])
    port.append((f"Fatiga ISO 5049-1: {FATT[k]}, chapa {kk[-1]}", FAT[kk]['u'], kk == kgov))
D.portada([(('\\emph{Cota I-EH1}: ' if i == 0 else '') + t, u, g) for i, (t, u, g) in enumerate(port)],
          'AISC 360-22 (rige); ISO 5049-1:1994 (control y fatiga)',
          'RISA-3D V19\\_Roz y V19\\_V2, contrapeso 35~kN\\\\\nDemanda & \\textbf{PENDIENTE (P-EH1)}; cota I-EH1',
          'STEP del 7 dic 2026', 'memorias/puente/uniones/UA3-llave-EH/calc.py',
          'I-EH1 a I-EH7 (interpretaciones pendientes de aprobación), S-EH1 a S-EH3, S-048, S-U08, S-PN2; '
          'pendiente P-EH1: la fuerza de la llave no está en el modelo estructural.')

A = D.add
# ------------------------------------------------------------ 1 objeto
A(r"""\section{Objeto, alcance y revisiones}
Se verifica la llave inferior de las columnas de la unión central del puente (UA-3): una chapa E de 12,7~mm soldada en la columna 80$\times$80 de una mitad entra entre dos chapas H de 6,35~mm soldadas en la columna de la otra mitad; cuatro bulones M20 10.9 pretensados las aprietan en doble corte. Hay dos llaves iguales, una por reticulado.
\begin{itemize}[nosep]
\item \textbf{Modos de falla:} bulones (corte, deslizamiento, tracción), chapas (aplastamiento y desgarro, bloque de corte, corte, axial y flexión, sección neta), filetes de las chapas a la columna, pared de la columna y fatiga.
\item \textbf{Fuera del alcance:} la junta del cordón (UA-1), la llave superior (UA-2), el empalme del riel (UA-4) y las columnas en su tramo libre.
\item \textbf{Limitación:} el modelo estructural no transmite fuerza entre las columnas de las dos mitades. La demanda propia de la llave queda \textbf{pendiente (P-EH1)}; todas las relaciones demanda/capacidad de esta memoria son una cota según la interpretación I-EH1, pendiente de aprobación.
\end{itemize}
\begin{figure}[H]\centering\includegraphics[width=0.55\linewidth]{vista.png}
\caption{Llave E/H en el STEP (lado $x>0$): columna de la mitad E (azul), columna de la mitad H (naranja), chapas H delante de la chapa E.}\end{figure}
\begin{table}[H]\centering\small\caption{Control de revisiones.}
\begin{tabular}{@{}llp{10cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 15 dic 2026 & Emisión.\\\bottomrule\end{tabular}\end{table}
""")
# ------------------------------------------------------------ 2 normas e interpretaciones
A(r"""\section{Normas, criterios e interpretaciones}
\begin{table}[H]\centering\small\caption{Normas aplicadas.}
\begin{tabular}{@{}p{3.3cm}p{5.4cm}p{6.3cm}@{}}\toprule Norma & Cláusulas & Uso\\\midrule
ANSI/AISC 360-22 & J2.2, J2.4, J3.1--J3.11, t.J3.1M, t.J3.2, t.J3.3M, t.J3.4M, J4.1--J4.5, D3 (t.D3.1), E3, K1.3 & Rige: resistencias (LRFD)\\
AISC Design Guide 24 & t.~7-2 & Pared del tubo bajo chapa longitudinal (K1.3)\\
ISO 5049-1:1994 & §5.3, §6.1 (t.10), §6.3.1 (t.12--t.14), §6.3.2, §7.2.1, §7.3 (t.18, t.21, t.24) & Control estático y fatiga (rige la fatiga)\\
IRAM-IAS U 500-42 / U 500-218 & t.~1 / t.~2 & Chapas F-24; tubos grado I\\
\bottomrule\end{tabular}\end{table}
\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo llevan el $\nu$ de la ISO (caso I 1,5; II 1,33; III 1,2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$, con el uso sin $\phi$ al lado. ISO: tensión $\times\nu$ contra la resistencia sin dividir. Factor de seguridad global limpio $n = R_n\,\nu / D$. \hfill\textit{Decisión interna D-65, D-66, D-97}
\item Cada chequeo usa una sola combinación y posición del carro, la de mayor relación. \hfill\textit{Decisión interna D-68}
\item Estática con V19\_Roz (LC 8--68 y 97--132); fatiga con V19\_V2, caso I $\div\,1{,}5$, clase C. \hfill\textit{Decisión interna D-67, D-70, D-TR9}
\item Análisis directo de la AISC en el modelo, sin re-correr. \hfill\textit{Supuesto S-U08}
\item La posición «Rueda izq.--centro der.» ($^{\ast}$) está corrida con contrapeso de 40~kN; cada resultado se da con y sin ella. \hfill\textit{Supuesto S-PN2}
\item Bulones ISO 7412 10.9 con tuerca de clase 10 y arandelas ISO 7416 (STEP), pretensados a $F = 155$~kN con apriete controlado; superficies de contacto sin granallar. \hfill\textit{Decisión interna D-06, D-21; ISO 5049-1 t.14}
\end{enumerate}
\begin{table}[H]\centering\small\caption{Interpretaciones (todas pendientes de aprobación).}
\begin{tabular}{@{}lp{13.2cm}@{}}\toprule ID & Interpretación\\\midrule
I-EH1 & Cota de demanda: la fuerza en el plano del reticulado que cruza el corte $x=0$ (cordón inferior + riel del mismo reticulado, misma combinación, tal como da el modelo estructural) se aplica entera a la llave, en el baricentro de sus bulones. No cubre la parte del par de flexión del corte que la llave pueda tomar por su rigidez, ni la fuerza lateral (normal a las chapas), que se transmite por contacto entre chapas.\\
I-EH2 & Deslizamiento AISC con $T_b = 155$~kN (precarga especificada) en lugar de 179~kN de la t.J3.1M: lado seguro, pero la t.J3.1M pide 179~kN para una unión pretensada Group 150.\\
I-EH3 & Bulón ISO 7412 10.9 tomado como Group 150 de la AISC (t.J3.2: $F_{nt}=780$, $F_{nv}=470$~MPa, rosca no excluida), como en la Decisión interna D-93.\\
I-EH4 & Interacción lineal entre las dos direcciones de carga (bloque de corte, sección neta) y entre axial y flexión de la chapa en la cara del tubo.\\
I-EH5 & Chapa comprimida en la cara del tubo con $K = 1{,}2$ (empotrada en la columna, giro impedido por la otra chapa en la línea de bulones, con desplazamiento lateral).\\
I-EH7 & Barrido de rosca: no hay pieza roscada de F-36; bulón 10.9 con tuerca de clase 10 de altura normalizada, criterio de la Decisión interna D-102.\\
\bottomrule\end{tabular}\end{table}
""")
# ------------------------------------------------------------ 3 datos de entrada: esquema
def X(z): return f"{z * 0.028:.3f}"
def Y(y): return f"{(y + 300) * 0.028:.3f}"
yb, yt = ybot, ytop
fig = [r"\begin{figure}[H]\centering\begin{tikzpicture}[font=\footnotesize]"]
# chapas (E detrás de H; su borde libre tapado por H va oculto) y columnas encima (las chapas pasan por dentro)
P = POLY['E']; fig.append(r"\draw[chapa vista] " + ' -- '.join(f"({X(a)},{Y(b)})" for a, b in P) + ' -- cycle;')
P = POLY['H']; fig.append(r"\draw[chapa] " + ' -- '.join(f"({X(a)},{Y(b)})" for a, b in P) + ' -- cycle;')
P = POLY['E'][1:5]; fig.append(r"\draw[sg/oculta] " + ' -- '.join(f"({X(a)},{Y(b)})" for a, b in P) + ';')
for z0, z1, nom in ((tubE[2], tubE[5], 'columna E'), (tubH[2], tubH[5], 'columna H')):
    fig.append(rf"\draw[perfil] ({X(z0)},{Y(yb - 110)}) rectangle ({X(z1)},{Y(yt + 110)});")
    fig.append(rf"\node[rotulo pieza, rotate=90] at ({X((z0 + z1) / 2)},{Y(yt + 60)}) {{{nom}}};")
fig.append(rf"\node[rotulo pieza] at ({X(-40)},{Y(yt - 40)}) {{E}};")
fig.append(rf"\node[rotulo pieza] at ({X(55)},{Y(yt - 40)}) {{H}};")
for y in YB:
    fig.append(rf"\draw[sg/visible, fill=white] ({X(ZB)},{Y(y)}) circle ({11 * 0.028:.3f}); \sgcentro{{{X(ZB)},{Y(y)}}}{{0.45}}")
# cotas desde bordes
fig.append(rf"\sgcota{{{X(ZB)},{Y(yt)}}}{{{X(zE1)},{Y(yt)}}}{{0.55}}{{{fm(eE_z, 0)}}}")
fig.append(rf"\sgcota{{{X(zH_ext)},{Y(yt)}}}{{{X(ZB)},{Y(yt)}}}{{0.95}}{{{fm(eH_z, 0)}}}")
fig.append(rf"\sgcota{{{X(zcaraE)},{Y(yb)}}}{{{X(ZB)},{Y(yb)}}}{{-0.55}}{{{fm(eE, 0)}}}")
fig.append(rf"\sgcota{{{X(ZB)},{Y(yb)}}}{{{X(zcaraH)},{Y(yb)}}}{{-0.55}}{{{fm(eH, 0)}}}")
fig.append(rf"\sgcota{{{X(tubH[5] + 20)},{Y(yb)}}}{{{X(tubH[5] + 20)},{Y(YB[0])}}}{{-0.9}}{{{fm(eb_bot, 0)}}}")
fig.append(rf"\sgcota{{{X(tubH[5] + 20)},{Y(YB[-1])}}}{{{X(tubH[5] + 20)},{Y(yt)}}}{{-0.9}}{{{fm(eb_top, 0)}}}")
fig.append(rf"\sgcota{{{X(tubH[5] + 20)},{Y(YB[0])}}}{{{X(tubH[5] + 20)},{Y(YB[-1])}}}{{-0.9}}{{3$\times${fm(s, 0)}}}")
fig.append(rf"\sgcota{{{X(tubE[2])},{Y(yb)}}}{{{X(tubE[2])},{Y(yt)}}}{{0.6}}{{{fm(hP, 0)}}}")
fig.append(rf"\node[rotulo, anchor=west, align=left] at ({X(175)},{Y(-110)}) {{4 M20 10.9\\ Ø{fm(dh, 0)}}};")
# símbolo ISO 2553 del filete (ambos lados, z6) en la cara del tubo E
xa, ya = float(X(zcaraE)), float(Y(yb + 15))                   # rincón chapa E -- cara de la columna E
xr, yr = float(X(-20)), float(Y(yb - 75))
fig.append(rf"\draw[sg/fina,-{{Stealth[length=3pt]}}] ({xr:.3f},{yr:.3f}) -- ({xa:.3f},{ya:.3f});")
fig.append(rf"\draw[sg/fina] ({xr:.3f},{yr:.3f}) -- ({xr + 1.6:.3f},{yr:.3f});")
fig.append(rf"\draw[sg/fina] ({xr + 0.5:.3f},{yr:.3f}) -- ++(0,0.18) -- ++(0.18,-0.18) -- ++(-0.18,-0.18) -- cycle;")
fig.append(rf"\node[rotulo, anchor=south west] at ({xr + 0.75:.3f},{yr:.3f}) {{z6}};")
fig.append(rf"\node[rotulo, anchor=north west] at ({xr + 0.75:.3f},{yr:.3f}) {{z6}};")
fig.append(r"\end{tikzpicture}")
fig.append(r"\caption{Vista en el plano del reticulado (cotas en mm, CAD). Filetes $z6$ a ambos lados de E (supuesto S-EH2); en H, filete $z6$ en la cara exterior de cada chapa.}\label{fig:esq}\end{figure}")
A(r"""\section{Datos de entrada}
La geometría sale del STEP del CAD (7 dic 2026): contornos, agujeros y cajas de las piezas medidos sobre el sólido. Cotas desde los bordes de cada pieza.
""" + '\n'.join(fig) + '\n')
# corte A-A (horizontal por un bulón): espesores y luces
xs = 0.11
def XX(x): return f"{(x - 750) * xs:.3f}"
cut = [r"\begin{figure}[H]\centering\begin{tikzpicture}[font=\footnotesize]"]
for (x0, x1, nom, st) in ((xH[0][0], xH[0][3], 'H', 'chapa corte'), (EpX[0], EpX[3], 'E', 'chapa corte inv'), (xH[1][0], xH[1][3], 'H', 'chapa corte')):
    cut.append(rf"\draw[{st}] ({XX(x0)},0) rectangle ({XX(x1)},2.4); \node[rotulo pieza] at ({(float(XX(x0)) + float(XX(x1))) / 2:.3f},2.7) {{{nom}}};")
cut.append(rf"\draw[bulon] ({XX(xH[0][0] - 4)},1.05) rectangle ({XX(xH[1][3] + 4)},1.35);")
cut.append(rf"\draw[arandela] ({XX(xH[0][0] - 4)},0.5) rectangle ({XX(xH[0][0])},1.9); \draw[arandela] ({XX(xH[1][3])},0.5) rectangle ({XX(xH[1][3] + 4)},1.9);")
cut.append(rf"\sgcota{{{XX(xH[0][0])},0}}{{{XX(xH[0][3])},0}}{{-0.5}}{{{fm(tH, 2)}}}")
cut.append(rf"\sgcota{{{XX(EpX[0])},0}}{{{XX(EpX[3])},0}}{{-0.5}}{{{fm(tE, 1)}}}")
cut.append(rf"\sgcota{{{XX(xH[1][0])},0}}{{{XX(xH[1][3])},0}}{{-0.5}}{{{fm(tH, 2)}}}")
cut.append(rf"\sgcota{{{XX(xH[0][3])},2.4}}{{{XX(EpX[0])},2.4}}{{1.0}}{{{fm(gap, 1)}}}")
cut.append(rf"\sgcota{{{XX(EpX[3])},2.4}}{{{XX(xH[1][0])},2.4}}{{1.0}}{{{fm(gap, 1)}}}")
cut.append(r"\end{tikzpicture}")
cut.append(r"\caption{Corte horizontal por un bulón, normal a las chapas (mm, CAD): luz de " + fm(gap, 1) + r"~mm a cada lado de E antes del apriete (supuesto S-EH1).}\end{figure}")
A('\n'.join(cut) + '\n')

A(tabla('Pieza & Material & $F_y$ [MPa] & $F_u$ [MPa] & Origen',
        [f'Chapas E y H & F-24 (IRAM-IAS U 500-42) & {fm(FyP, 0)} & {fm(FuP, 0)} & Decisión interna D-94',
         f'Columnas 80$\\times$80$\\times$6,35 & U 500-218 grado I, $t_d = 0{{,}}93\\,t = {fm(tT, 2)}$~mm & {fm(FyT, 0)} & {fm(FuT, 0)} & Decisión interna D-94',
         'Bulones M20 10.9 & ISO 7412 (Group 150, I-EH3) & --- & 1040 & Norma, J3.1 (nota)',
         'Metal de aporte & E70 & --- & 480 ($F_{EXX}$) & Decisión interna D-94'],
        '@{}p{3.2cm}p{5cm}ccp{2.9cm}@{}', 'Materiales.'))
A(tabla('Dato & E & H & Origen',
        [f'Espesor $t$ [mm] & {fm(tE, 2)} & 2 $\\times$ {fm(tH, 2)} & CAD',
         f'Alto $h$ [mm] & {fm(hP, 0)} & {fm(hP, 0)} & CAD',
         f'Borde libre a lo largo de la luz $e_z$ [mm] & {fm(eE_z, 0)} & {fm(eH_z, 0)} & CAD',
         f'Bordes arriba / abajo [mm] & {fm(eb_top, 0)} / {fm(eb_bot, 0)} & {fm(eb_top, 0)} / {fm(eb_bot, 0)} & CAD',
         f'Brazo de la línea de bulones a la cara del tubo $e$ [mm] & {fm(eE, 0)} & {fm(eH, 0)} & CAD',
         f'Paso $s$, agujero $d_h$ [mm] & {fm(s, 0)}, {fm(dh, 0)} & {fm(s, 0)}, {fm(dh, 0)} & CAD',
         f'Desvío vertical bulones--centro de chapa $\\Delta y$ [mm] & {fm(dyc, 0)} & {fm(dyc, 0)} & CAD',
         f'Filete a la columna $z$ [mm], cantidad $\\times$ largo & {fm(hw, 0)}; 2 $\\times$ {fm(Lw, 0)} & {fm(hw, 0)}; 2 $\\times$ {fm(Lw, 0)} & Supuesto S-EH2'],
        '@{}p{7.6cm}ccp{3.2cm}@{}', 'Datos por pieza (superíndice E o H en el texto).'))
NOM = [('$F_z$, $F_y$', 'kN', 'Fuerza a lo largo de la luz y vertical que cruza el corte $x=0$ ($\\times\\nu$)', 'Modelo estructural, I-EH1'),
       ('$R$', 'kN', 'Resultante en el plano, $\\sqrt{F_z^2+F_y^2}$', 'Cálculo'),
       ('$f_b$', 'kN', 'Fuerza por bulón, $R/4$', 'Cálculo, I-EH1'),
       ('$\\nu$', '---', 'Coeficiente del caso de carga ISO (1,5; 1,33; 1,2)', 'Norma, ISO 5049-1'),
       ('$d$, $d_h$, $A_b$', 'mm, mm$^2$', 'Diámetro del bulón, del agujero y área nominal', 'CAD, Norma'),
       ('$F_{nv}$, $F_{nt}$', 'MPa', 'Tensión nominal de corte y de tracción del bulón', 'Norma, t.J3.2'),
       ('$T_b$, $D_u$, $\\mu$, $h_f$, $n_s$', 'kN, ---', 'Pretensión, multiplicador, rozamiento, rellenos y planos de deslizamiento', 'Norma J3.9, I-EH2'),
       ('$F$, $T_a$, $\\nu_T$', 'kN, ---', 'Precarga ISO, fuerza transmisible por plano y seguridad al deslizamiento', 'Norma, ISO t.13, t.14'),
       ('$l_c$', 'mm', 'Distancia libre en la dirección de la fuerza al borde o al agujero vecino', 'CAD, AISC J3.11'),
       ('$t$, $h$, $e$, $e_z$', 'mm', 'Espesor, alto, brazo a la cara del tubo y borde libre de la chapa', 'CAD'),
       ('$A_g$, $A_n$, $Z$, $S$', 'mm$^2$, mm$^3$', 'Área bruta y neta, módulo plástico y elástico de la chapa', 'Cálculo'),
       ('$A_{gv}$, $A_{nv}$, $A_{nt}$', 'mm$^2$', 'Áreas de corte (bruta, neta) y de tracción del bloque', 'Cálculo, J4.3'),
       ('$K$, $L_c/r$, $F_e$, $F_n$', '---, MPa', 'Pandeo de la chapa comprimida', 'I-EH5, AISC E3'),
       ('$q$, $q_\\perp$, $q_\\parallel$', 'N/mm', 'Fuerza por unidad de largo del filete (resultante, normal a la cara, a lo largo)', 'Cálculo (método elástico)'),
       ('$z$, $a$', 'mm', 'Cateto y garganta $a = 0{,}707\\,z$ del filete', 'S-EH2'),
       ('$t_d$, $B$, $N$', 'mm', 'Espesor de diseño, ancho de la columna y largo de la chapa sobre la cara', 'CAD, D-94'),
       ('$f_{op}$, $Q_f$', 'MPa, ---', 'Tensión de la columna en la cara y factor de interacción', 'Modelo estructural, K1-3'),
       ('$\\sigma_{\\max}$, $\\kappa$, $\\sigma_D$, $\\tau_D$', 'MPa, ---', 'Tensión máxima de servicio, relación del ciclo y admisibles de fatiga', 'ISO 5049-1 §7'),
       ('$n$', '---', 'Factor de seguridad global limpio, $R_n\\nu/D$', 'Decisión interna D-66'),
       ('DCR', '---', 'Relación demanda/capacidad', '---')]
A(tabla('Símbolo & Unidad & Qué es & Origen', [f'{a} & {b} & {c} & {d_}' for a, b, c, d_ in NOM],
        '@{}p{3.1cm}p{1.7cm}p{7.2cm}p{3cm}@{}', 'Nomenclatura.'))

# ------------------------------------------------------------ 4 resumen
filas = []
for k in EST:
    g = GOV[k]; u = g[8][k][0]
    b = (lambda x: f'\\textbf{{{x}}}') if k == kgov else (lambda x: x)
    filas.append(f"{b(TIT[k])} & {comb(g)} & {b(fm(u, 2))} & {u35(k)} & {estado(u)}")
filas.append(f"Separaciones y bordes & geometría & {fm(GEO_DCR, 2)} & {fm(GEO_DCR, 2)} & {estado(GEO_DCR)}")
for k in ('F1', 'F2', 'F3', 'F4'):
    for pl in ('E', 'H'):
        f = FAT[k + pl]
        b = (lambda x: f'\\textbf{{{x}}}') if k + pl == kgov else (lambda x: x)
        filas.append(f"{b('Fatiga: ' + FATT[k] + ', ' + pl)} & {POSN[f['pos']]}, LC\\,{f['lc']} & {b(fm(f['u'], 2))} & {fm(FAT[k + pl + '35']['u'], 2)} & {estado(f['u'])}")
A(r"""\section{Resumen de verificaciones}
\fcolorbox{warn}{warn!8}{\begin{minipage}{0.95\linewidth}\small\textbf{Toda la tabla es una cota (I-EH1, pendiente de aprobación).} La fuerza propia de la llave no está en el modelo estructural: demanda \textbf{PENDIENTE (P-EH1)}. Las capacidades sí son definitivas.\end{minipage}}
""" + tabla('Verificación & Estado de carga que gobierna & DCR & DCR sin $^{\\ast}$ & Estado', filas,
             '@{}p{5.2cm}p{5.6cm}ccc@{}', 'Resumen (AISC con $\\phi$; fatiga ISO con $\\sigma_D$ de clase C). $^{\\ast}$: posición con contrapeso 40~kN (S-PN2).', 'tab:res', 'footnotesize'))

nov = [k for k, u in allr if u > 1.0]
A(r"""\textbf{Lectura del resumen}
\begin{enumerate}[nosep]
\item Con la cota I-EH1, la resistencia estática verifica en todos los modos; la mayor relación estática es """ + fm(max(GOV[k][8][k][0] for k in EST), 2) + r""" (""" + TIT[max(EST, key=lambda k: GOV[k][8][k][0])] + r""").
\item Con la misma cota no verifican a fatiga: """ + ', '.join(f"{FATT[k[:2]]} en {k[2]} ({fm(FAT[k]['u'], 2)})" for k in nov if k in FAT) + r""". La cota carga la llave con toda la fuerza del corte y su momento en la cara del tubo; la verificación definitiva depende de P-EH1.
\item La unión no se da por cerrada: falta la demanda propia de la llave (P-EH1) y la aprobación de I-EH1 a I-EH7 y de S-EH1 a S-EH3.
\end{enumerate}
""")

# ------------------------------------------------------------ 5 demanda
g = Rmax
cR = g[9]
A(r"""\section{Demanda}
\tema{Qué da el modelo estructural}
En el modelo, las columnas de las dos mitades (barras M2 y M14 en $x=-63$, M629 y M631 en $x=+63$) no están unidas entre sí. Por el corte $x=0$ de cada reticulado solo pasan el cordón inferior (M637/M639) y el riel (M641/M643). La fuerza propia de la llave E/H no se puede leer del reporte (pendiente P-EH1).
\tema{Cota I-EH1}
""" + paso('Fuerza que cruza el corte', 'Suma de las fuerzas de extremo del cordón y del riel sobre el nudo del corte (misma combinación). Control: el nudo del corte está en equilibrio con la barra del otro lado.',
           al(rf"F_{{cord}} &= ({kN(cR['cordon'][0]*1e3)};\ {kN(cR['cordon'][1]*1e3)};\ {kN(cR['cordon'][2]*1e3)})\kN",
              rf"F_{{riel}} &= ({kN(cR['riel'][0]*1e3)};\ {kN(cR['riel'][1]*1e3)};\ {kN(cR['riel'][2]*1e3)})\kN",
              rf"(F_z,\,F_y,\,F_{{lat}}) &= F_{{cord}}+F_{{riel}} = ({kN(g[4])};\ {kN(g[5])};\ {kN(g[6])})\kN",
              rf"R &= \sqrt{{F_z^2+F_y^2}} = \boxed{{{kN(math.hypot(g[4], g[5]))}\kN}}\qquad f_b = \frac{{R}}{{4}} = {kN(math.hypot(g[4], g[5]) / 4, 2)}\kN"),
           f'Modelo estructural, {comb(g)}') +
  paso('Sin coeficiente del caso', 'La misma fuerza sin $\\nu$, para el factor de seguridad limpio.',
       al(rf"\frac{{R}}{{\nu}} = \frac{{{kN(math.hypot(g[4], g[5]))}}}{{{fm(NU[g[2]], 2)}}} = {kN(math.hypot(g[4], g[5]) / NU[g[2]], 2)}\kN"), 'Decisión interna D-66') +
  f"""La fuerza lateral máxima del corte es {kN(abs(Fzl[6]))}~kN ({comb(Fzl)}); por I-EH1 pasa por contacto entre chapas y no tracciona los bulones: $T_u = 0$.
Cada modo de falla se evalúa en todas las combinaciones con su propia $(F_z, F_y)$ y se informa la de mayor relación. Como el signo de $F_z$ entre el STEP y el modelo no está fijado (S-048), cada chequeo toma el sentido más desfavorable.
""")

# ------------------------------------------------------------ 6 verificaciones
def cab(k, dem, cap):
    g = GOV[k]
    return chequeo(f"{TIT[k]}", comb(g) + f"; sin $^\\ast$: {u35(k)}", dem, cap, g[8][k][0])


def Rg(k):
    g = GOV[k]; return g[4], g[5], g[2], math.hypot(g[4], g[5])


A(r"\section{Verificaciones}" + "\n")
# B1 corte
Fz, Fy, cs, R = Rg('B1'); fb = R / nb; nu = NU[cs]
A(cab('B1', f'${kN(fb, 1)}$\\,kN', f'${kN(phi_v * Rnv_b, 1)}$\\,kN') +
  paso('Resistencia de corte por bulón', 'Dos planos de corte, rosca no excluida (lado seguro: el largo de rosca no se midió).',
       al(rf"A_b &= \frac{{\pi d^2}}{{4}} = {fm(Ab, 1)}\mmc",
          rf"\phi R_n &= \phi\,F_{{nv}}\,A_b\,n_s = 0{{,}}75\cdot{fm(Fnv, 0)}\cdot{fm(Ab, 1)}\cdot 2 = \boxed{{{kN(phi_v * Rnv_b)}\kN}}"),
       'AISC 360-22 J3-1, t.J3.2 (I-EH3)') +
  paso('Relación', '', al(rf"\mathrm{{DCR}} &= \frac{{f_b}}{{\phi R_n}} = \frac{{{kN(fb, 2)}}}{{{kN(phi_v * Rnv_b)}}} = \boxed{{{fm(fb / (phi_v * Rnv_b), 3)}}}\quad(\text{{sin }}\phi:\ {fm(fb / Rnv_b, 3)};\ n = {fm(Rnv_b * nu / fb, 1)})"), ''))
# tracción e interacción
A(paso('Tracción y corte combinados', 'Con $T_u = 0$ (I-EH1) la interacción no reduce la resistencia de corte; se deja la resistencia a tracción para cuando se conozca la demanda.',
       al(rf"\phi R_{{nt}} &= 0{{,}}75\,F_{{nt}}\,A_b = 0{{,}}75\cdot{fm(Fnt, 0)}\cdot{fm(Ab, 1)} = \boxed{{{kN(0.75 * Rnt_b)}\kN}}\quad(T_u = 0)"),
       'AISC 360-22 J3-1, J3.8'))
# B2 deslizamiento
Fz, Fy, cs, R = Rg('B2'); fb = R / nb; nu = NU[cs]; Ta = F_iso * mu_iso / NU_T[cs]
A(cab('B2', f'${kN(fb, 1)}$\\,kN', f'${kN(Rns_b, 1)}$\\,kN') +
  paso('Resistencia al deslizamiento por bulón', 'Agujero estándar ($\\phi = 1{,}00$), sin rellenos, superficies clase A, dos planos; $k_{sc} = 1$ porque $T_u = 0$.',
       al(rf"\phi R_n &= \phi\,\mu\,D_u\,h_f\,T_b\,n_s = 1{{,}}00\cdot{fm(mu, 2)}\cdot{fm(Du, 2)}\cdot{fm(hf, 1)}\cdot{kN(Tb, 0)}\cdot 2 = \boxed{{{kN(Rns_b)}\kN}}",
          rf"&\text{{(con }}T_b = {kN(Tb_tab, 0)}\kN\text{{ de la t.J3.1M: }}{kN(Rns_tab)}\kN)"),
       'AISC 360-22 J3-4, J3-5a, t.J3.1M (I-EH2)') +
  paso('Relación', '', al(rf"\mathrm{{DCR}} &= \frac{{{kN(fb, 2)}}}{{{kN(Rns_b)}}} = \boxed{{{fm(fb / Rns_b, 3)}}}\quad(n = {fm(Rns_b * nu / fb, 1)})"), '') +
  paso('Control ISO', 'Fuerza sin $\\nu$ contra la fuerza transmisible de la ISO, que ya lleva su seguridad $\\nu_T$.',
       al(rf"T_a &= \frac{{F\,\mu}}{{\nu_T}} = \frac{{{kN(F_iso, 0)}\cdot{fm(mu_iso, 1)}}}{{{fm(NU_T[cs], 2)}}} = {kN(Ta, 1)}\kN\ \text{{por plano}}",
          rf"U_{{ISO}} &= \frac{{f_b/\nu}}{{2\,T_a}} = \frac{{{kN(fb / nu, 2)}}}{{{kN(2 * Ta, 1)}}} = \boxed{{{fm(fb / nu / (2 * Ta), 3)}}}"),
       f'ISO 5049-1 §6.3.1, §6.3.2, t.12--t.14, caso {cs}'))
# aplastamiento
for pl in ('E', 'H'):
    k = 'A' + pl; g = GOV[k]; dcr, det = g[8][k]
    t = TPL[pl]
    A(cab(k, f"${kN(det['f'], 1)}$\\,kN", f"${kN(0.75 * det['Rn'], 1)}$\\,kN") +
      paso('Distancia libre del bulón más exigido', f"Bulón {det['i'] + 1} (de abajo hacia arriba), en la dirección de la fuerza y en la opuesta, hasta el borde (con chaflán) o el agujero vecino.",
           al(rf"l_c &= \boxed{{{fm(det['lc'], 1)}\mm}}"), 'CAD; AISC 360-22 J3.11') +
      paso('Resistencia en el agujero', 'Deformación del agujero en servicio considerada (lado seguro).' + (' Dos chapas H.' if pl == 'H' else ''),
           al(rf"R_n &= \min(2{{,}}4\,d\,t\,F_u;\ 1{{,}}2\,l_c\,t\,F_u) = \min({kN(det['br'])};\ {kN(det['to'])}) = {kN(det['Rn'])}\kN",
              rf"\mathrm{{DCR}} &= \frac{{f_b}}{{0{{,}}75\,R_n}} = \frac{{{kN(det['f'], 2)}}}{{{kN(0.75 * det['Rn'])}}} = \boxed{{{fm(dcr, 3)}}}\quad(n = {fm(det['Rn'] * NU[g[2]] / det['f'], 1)})"),
           f'AISC 360-22 J3-6a, J3-6c ($t = {fm(t, 2)}$~mm)'))
# bloque
for pl in ('E', 'H'):
    k = 'K' + pl; g = GOV[k]; bq = BLQ[pl]; t = TPL[pl]
    vb = bq['v_arriba'] if bq['v_arriba']['Rn'] <= bq['v_abajo']['Rn'] else bq['v_abajo']
    A(cab(k, f"${kN(abs(g[5]))}$ / ${kN(abs(g[4]))}$\\,kN", f"${kN(0.75 * bq['Rv'])}$ / ${kN(0.75 * bq['h']['Rn'])}$\\,kN") +
      paso('Bloque con carga vertical', 'Corte a lo largo de la columna de bulones hasta el borde más cercano y tracción hasta el borde libre; $U_{bs} = 1$.',
           al(rf"A_{{gv}} &= {fm(vb['Agv'], 0)},\ A_{{nv}} = {fm(vb['Anv'], 0)},\ A_{{nt}} = {fm(vb['Ant'], 0)}\mmc",
              rf"R_n &= \min(0{{,}}6F_uA_{{nv}}+U_{{bs}}F_uA_{{nt}};\ 0{{,}}6F_yA_{{gv}}+U_{{bs}}F_uA_{{nt}}) = \boxed{{{kN(bq['Rv'])}\kN}}"),
           'AISC 360-22 J4-5') +
      paso('Bloque con carga a lo largo de la luz', 'Dos planos de corte desde los bulones extremos hasta el borde libre y tracción a lo largo de la columna de bulones.',
           al(rf"A_{{gv}} &= {fm(bq['h']['Agv'], 0)},\ A_{{nv}} = {fm(bq['h']['Anv'], 0)},\ A_{{nt}} = {fm(bq['h']['Ant'], 0)}\mmc",
              rf"R_n &= \boxed{{{kN(bq['h']['Rn'])}\kN}}"), 'AISC 360-22 J4-5') +
      paso('Relación', 'Interacción lineal de las dos direcciones (I-EH4).',
           al(rf"\mathrm{{DCR}} &= \frac{{|F_y|}}{{0{{,}}75\,R_{{n,v}}}}+\frac{{|F_z|}}{{0{{,}}75\,R_{{n,z}}}} = \frac{{{kN(abs(g[5]))}}}{{{kN(0.75 * bq['Rv'])}}}+\frac{{{kN(abs(g[4]))}}}{{{kN(0.75 * bq['h']['Rn'])}}} = \boxed{{{fm(g[8][k][0], 3)}}}"), ''))
# chapa en la cara del tubo
for pl in ('E', 'H'):
    c = CH[pl]; t = TPL[pl]
    k = 'V' + pl; g = GOV[k]
    A(cab(k, f"${kN(abs(g[5]))}$\\,kN", f"${kN(0.6 * FyP * c['A'])}$\\,kN") +
      paso('Fluencia por corte de la sección bruta', 'Sección vertical de la chapa en la cara del tubo.',
           al(rf"A_g &= h\,t = {fm(hP, 0)}\cdot{fm(t, 2)} = {fm(c['A'], 0)}\mmc",
              rf"\phi R_n &= 1{{,}}00\cdot0{{,}}60\,F_y\,A_g = \boxed{{{kN(0.6 * FyP * c['A'])}\kN}}\qquad \mathrm{{DCR}} = \boxed{{{fm(g[8][k][0], 3)}}}"),
           'AISC 360-22 J4-3'))
    k = 'F' + pl; g = GOV[k]; det = g[8][k][1]; gi = GOV[k + 'iso']; di = gi[8][k + 'iso'][1]
    A(cab(k, f"$M = {fm(det['M'] / 1e6, 2)}$\\,kN\\,m", f"$\\phi M_n = {fm(0.9 * FyP * c['Z'] / 1e6, 2)}$\\,kN\\,m") +
      paso('Momento en la cara del tubo', 'La fuerza vertical actúa en la línea de bulones, a $e$ de la cara; la de la luz, a $\\Delta y$ del centro de la chapa.',
           al(rf"M &= |F_y|\,e + |F_z|\,\Delta y = {kN(abs(g[5]))}\cdot{fm(ECC[pl], 0)} + {kN(abs(g[4]))}\cdot{fm(dyc, 0)} = \boxed{{{fm(det['M'] / 1e6, 3)}\kNm}}"), 'Equilibrio') +
      paso('Pandeo de la chapa comprimida', 'Cada chapa sola, entre la cara del tubo y la línea de bulones (I-EH5).',
           al(rf"\frac{{L_c}}{{r}} &= \frac{{K\,e}}{{t/\sqrt{{12}}}} = {fm(c['Lcr'], 1)},\quad F_e = \frac{{\pi^2E}}{{(L_c/r)^2}} = {fm(c['Fe'], 0)}\MPa,\quad F_n = \boxed{{{fm(c['Fn'], 0)}\MPa}}"),
           f"AISC 360-22 J4.4(b), E3-4, {c['ec']}") +
      paso('Axial y flexión', 'Interacción lineal (I-EH4) entre la fluencia o el pandeo axial y la fluencia por flexión ($Z = t h^2/4$).',
           al(rf"\phi P_n &= 0{{,}}90\,\min(F_y; F_n)\,A_g = {kN(det['Pc'])}\kN,\quad \phi M_n = 0{{,}}90\,F_y\,Z = {fm(0.9 * FyP * c['Z'] / 1e6, 2)}\kNm",
              rf"\mathrm{{DCR}} &= \frac{{|F_z|}}{{\phi P_n}}+\frac{{M}}{{\phi M_n}} = \boxed{{{fm(g[8][k][0], 3)}}}"),
           'AISC 360-22 J4-1, J4-6/E3, J4.5') +
      paso('Control ISO', 'Tensión combinada en la fibra extrema con el corte máximo en el mismo punto (lado seguro), contra $F_y$.',
           al(rf"\sigma_{{cp}} &= \sqrt{{\sigma^2+3\tau^2}} = \sqrt{{{fm(di['sig'], 1)}^2+3\cdot{fm(di['tau'], 1)}^2}} = {fm(di['scp'], 1)}\MPa,\quad U_{{ISO}} = \boxed{{{fm(gi[8][k + 'iso'][0], 3)}}}\quad(n = {fm(NU[gi[2]] / gi[8][k + 'iso'][0], 1)})"),
           f"ISO 5049-1 §5.3, {comb(gi)}"))
    k = 'N' + pl; g = GOV[k]
    A(cab(k, f"${kN(abs(g[5]))}$ / ${kN(abs(g[4]))}$\\,kN", f"${kN(0.75 * 0.6 * FuP * c['An'])}$ / ${kN(0.75 * FuP * c['An'])}$\\,kN") +
      paso('Rotura de la sección neta por la columna de bulones', 'Corte (carga vertical) y tracción (carga a lo largo de la luz); $U = 1$ porque la chapa entera está abulonada (t.D3.1, caso 1).',
           al(rf"A_n &= (h - 4\,d_h)\,t = ({fm(hP, 0)} - 4\cdot{fm(dh, 0)})\cdot{fm(t, 2)} = {fm(c['An'], 0)}\mmc",
              rf"\mathrm{{DCR}} &= \frac{{|F_y|}}{{0{{,}}75\cdot0{{,}}6F_uA_n}}+\frac{{|F_z|}}{{0{{,}}75F_uA_n}} = \boxed{{{fm(g[8][k][0], 3)}}}"),
           'AISC 360-22 J4-2, J4-4, D3 (I-EH4)'))
# filetes
for pl in ('E', 'H'):
    k = 'W' + pl; g = GOV[k]; det = g[8][k][1]; fw = det['fw']; gi = GOV[k + 'iso']
    A(cab(k, f"${fm(det['q'], 0)}$\\,N/mm", f"${fm(fw['phiRn'], 0)}$\\,N/mm") +
      paso('Fuerza en el extremo más cargado del filete', 'Método elástico: dos filetes de largo $L_w$ en la cara del tubo; el momento $M$ los carga normal a la cara, linealmente.',
           al(rf"I_w &= 2\,\frac{{L_w^3}}{{12}} = {fm(Iw, 0)}\,\mathrm{{mm^3}}",
              rf"q_\perp &= \frac{{|F_z|}}{{2L_w}} + \frac{{M\,L_w/2}}{{I_w}} = {fm(det['qn'], 0)},\quad q_\parallel = \frac{{|F_y|}}{{2L_w}} = {fm(det['qy'], 0)}\ \mathrm{{N/mm}}",
              rf"q &= \sqrt{{q_\perp^2+q_\parallel^2}} = \boxed{{{fm(det['q'], 0)}\ \mathrm{{N/mm}}}}"),
           'Método elástico (Manual AISC); S-EH2') +
      paso('Resistencia del filete', '', al(rf"\phi R_n &= 0{{,}}75\cdot0{{,}}60\,F_{{EXX}}\cdot0{{,}}707\,z = {fm(fw['phiRn'], 0)}\ \mathrm{{N/mm}}\qquad\mathrm{{DCR}} = \boxed{{{fm(fw['dcr'], 3)}}}"),
           'AISC 360-22 J2-4, t.J2.5 ($k_{ds}=1$); $z \\ge 5$~mm (t.J2.4)') +
      paso('Control ISO', 'Tensión en la garganta $\\times\\nu$ contra la admisible de la t.10 $\\times\\nu$, reducida por $F_y/235$ del tubo.',
           al(rf"U_{{ISO}} &= \boxed{{{fm(gi[8][k + 'iso'][0], 3)}}}\quad(n = {fm(NU[gi[2]] / gi[8][k + 'iso'][0], 1)})"), f"ISO 5049-1 §6.1, t.10, {comb(gi)}"))
    k = 'T' + pl; g = GOV[k]
    A(cab(k, f"${fm(g[8][k][1]['q'], 0)}$\\,N/mm", f"${fm(0.75 * 0.6 * FuT * tT, 0)}$\\,N/mm") +
      paso('Rotura por corte de la pared junto al filete', 'La pared de la columna recibe la fuerza de cada filete a lo largo de la ranura.',
           al(rf"\phi R_n &= 0{{,}}75\cdot0{{,}}60\,F_u\,t_d = 0{{,}}75\cdot0{{,}}6\cdot{fm(FuT, 0)}\cdot{fm(tT, 2)} = {fm(0.75 * 0.6 * FuT * tT, 0)}\ \mathrm{{N/mm}}\qquad\mathrm{{DCR}} = \boxed{{{fm(g[8][k][0], 3)}}}"),
           'AISC 360-22 J4-4'))
for pl in ('E', 'H'):
    k = 'P' + pl; g = GOV[k]; pw = g[8][k][1]['pw']; Fd = g[8][k][1]['Fd']; tp = tE if pl == 'E' else tH
    A(cab(k, f"${kN(Fd)}$\\,kN", f"${kN(pw['Rn'])}$\\,kN") +
      paso('Plastificación de la cara de la columna', 'Fuerza a lo largo de la luz, normal a la cara' + (', repartida en las dos chapas H.' if pl == 'H' else '.') + ' Se cuenta una sola pared aunque la chapa atraviesa la columna (lado seguro).',
           al(rf"Q_f &= {fm(pw['Qf'], 3)}\ (U = f_{{op}}/F_y = {fm(pw['U'], 3)})",
              rf"R_n &= \frac{{F_y t_d^2}}{{1-t_p/B}}\Big(\frac{{2N}}{{B}}+4\sqrt{{1-t_p/B}}\,Q_f\Big) = \boxed{{{kN(pw['Rn'])}\kN}}\quad(\phi = 1{{,}}00)",
              rf"\mathrm{{DCR}} &= \boxed{{{fm(pw['dcr'], 3)}}}"),
           'AISC 360-22 K1.3, K1-3; DG 24 t.7-2; Comm. K2.2'))
k = 'PU'; g = GOV[k]
A(cab(k, f"${kN(g[8][k][1]['R'])}$\\,kN", f"${kN(0.75 * 0.6 * FuT * tT * 2 * hP)}$\\,kN") +
  paso('Corte de la pared en los dos bordes de la ranura', f"El espesor de la chapa E supera el límite $F_u t_d/F_{{y,p}} = {fm(FuT * tT / FyP, 1)}$~mm de la t.7-2: se verifica el corte de la pared en los dos bordes de la ranura.",
       al(rf"\phi R_n &= 0{{,}}75\cdot0{{,}}60\,F_u\,t_d\cdot 2N = {kN(0.75 * 0.6 * FuT * tT * 2 * hP)}\kN\qquad\mathrm{{DCR}} = \frac{{R}}{{\phi R_n}} = \boxed{{{fm(g[8][k][0], 3)}}}"),
       'AISC 360-22 J4-4; DG 24 t.7-2'))
# geometría
A(chequeo('Separaciones y bordes', 'Geometría del CAD', '---', '---', GEO_DCR) +
  tabla('Requisito & Exigido [mm] & Real [mm] & Estado',
        [f"{a} & {fm(b, 1)} & {fm(c_, 1)} & {estado(1.0 if k_ == 'igual' else (b / c_ if k_ == 'min' else c_ / b))}" for a, b, c_, k_ in GEO],
        '@{}p{7cm}ccc@{}', 'AISC 360-22 J3.3--J3.6, t.J3.3M y t.J3.4M (bordes cortados; menor borde de cada chapa).'))

# ------------------------------------------------------------ 7 fatiga
nc = B.ciclos()
ff = []
for k in ('F1', 'F2', 'F3', 'F4'):
    for pl in ('E', 'H'):
        f = FAT[k + pl]
        ff.append(f"{FATT[k]}, {pl} & {POSN[f['pos']]}, LC\\,{f['lc']} & {fm(f['smax'], 1)} & ${fm(f['kap'], 2)}$ & {fm(f['sD'], 1)} & {fm(f['u'], 2)} & {fm(FAT[k + pl + '35']['u'], 2)} & {estado(f['u'])}")
A(r"""\section{Fatiga (ISO 5049-1 §7)}
""" + paso('Clase de solicitación', 'Ciclos de la vida del equipo: pasadas más arranques del puente.',
           al(rf"N &= {fm(nc['pasadas'], 0)} + {fm(nc['arranques'], 0)} = {fm(nc['N'], 0)} > 6\cdot10^5\ \Rightarrow\ \text{{clase }}\boxed{{C}}"),
           'ISO 5049-1 §7.2.1; Decisión interna D-TR9') +
  r"""\begin{itemize}[nosep]
\item \textbf{Bulones:} los bulones de alta resistencia pretensados según §6.3 no requieren verificación a fatiga (ISO 5049-1 §7.3).
\item \textbf{Demanda:} cota I-EH1 en servicio (V19\_V2, LC 8--17 $\div\,1{,}5$), un ciclo por punto dentro de cada combinación del caso I, recorriendo las 7 posiciones del carro (batch); cada signo de $F_z$ y cada fibra por separado.
\item \textbf{Detalles (t.18):} chapa y filete en la cara del tubo, filete doble entre piezas que se cruzan, 451 (K4); corte en el filete con la t.24; chapa agujereada W12 con la curva W1, leída del gráfico de la t.21 píxel a píxel (\texttt{lib/curvas\_w.py}). Techo $\sigma_D \le F_y/1{,}5$ (Decisión interna D-101).
\end{itemize}
""" + tabla('Punto & Ciclo que gobierna & $\\sigma_{\\max}$ [MPa] & $\\kappa$ & $\\sigma_D$/$\\tau_D$ & DCR & sin $^{\\ast}$ & Estado', ff,
             '@{}p{3.9cm}p{3.1cm}rrrrrc@{}', 'Fatiga, clase C (t.21 y t.24), tensiones de servicio.', None, 'footnotesize'))

# ------------------------------------------------------------ 8 supuestos y pendientes
A(r"""\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{table}[H]\centering\small\begin{tabular}{@{}lp{9.4cm}p{3.8cm}@{}}\toprule ID & Dato & Estado\\\midrule
P-EH1 & Fuerza propia de la llave E/H: el modelo estructural no une las columnas de las dos mitades. Hace falta una corrida con las llaves modeladas o una demanda definida como supuesto aceptable. & pendiente (bloquea el cierre)\\
S-EH1 & Luz de """ + fm(gap, 1) + r"""~mm a cada lado de E en el CAD: se supone que el apriete deja las chapas en contacto firme (AISC J3.11a). & a verificar en el armado\\
S-EH2 & Filetes $z6$ de las chapas a la columna: ambas caras de E y cara exterior de cada H, en la cara de la columna hacia la junta, largo 250~mm. El CAD no tiene soldaduras. & a definir en el plano\\
S-EH3 & Caras de contacto sin pintura ni aceite y cepilladas (AISC clase A, ISO t.12 superficies preparadas). & a definir en el plano\\
S-048 & Corrimiento STEP--modelo de 56~mm a lo largo de la luz; signo de $F_z$ no fijado (se toma el peor). & a verificar\\
S-U08 & Análisis directo de la AISC en el modelo, sin re-correr. & a verificar\\
S-PN2 & Posición «Rueda izq.--centro der.» con contrapeso 40~kN. & a definir\\
I-EH1--I-EH7 & Interpretaciones de la sección 2. & pendientes de aprobación\\
\bottomrule\end{tabular}\end{table}
\textbf{Referencias.} ANSI/AISC 360-22, \emph{Specification for Structural Steel Buildings}. AISC Design Guide 24 (2010), \emph{Hollow Structural Section Connections}. ISO 5049-1:1994, \emph{Mobile equipment for continuous handling of bulk materials — Part 1: Rules for the design of steel structures}. IRAM-IAS U 500-42:2000 y U 500-218:2004.
""")

import shutil
(AQUI / 'salida').mkdir(exist_ok=True)
shutil.copy(AQUI / 'vista.png', AQUI / 'salida' / 'vista.png')
rc, err = D.compilar(AQUI / 'salida', 'memoria-UA3-llave-EH')
print('pdflatex rc', rc, err[:5])
print('\n'.join(OUT[-60:]))
