"""NS-9 · Punta del riel HEB 120 en voladizo (nudos del modelo N396, N397, N398, N399; x = ±10 713, y = 2200).

Llegan: el riel HEB 120 (extremo de la barra de 400 mm), la transversal 80×80×6,35 y el saliente 50×50×4,75.
Piezas soldadas (STEP del 7 dic 2026): chapa de cierre R-ALA L100 (6,35 × 94 × 100) en el plano de las puntas de
las alas, del lado interior; rigidizador R-AL (6,35) entre alas y alma, detrás del eje de la transversal; la
transversal a tope con filete todo alrededor sobre la R-ALA; el saliente a tope con filete todo alrededor bajo el
ala inferior, centrado en el alma. No hay bulones ni piezas roscadas.

Uso: python3 calc.py   ->  salida/memoria-nudo-I.pdf (y salida.txt con el resumen)
Rige AISC 360-22 (D-97, D-103); ISO 5049-1 control estático y fatiga (D-105, D-108, D-109). Esfuerzos de RISA tal
cual (D-46): estática V19_Roz LC 8–68 y 97–132; fatiga V19_V2 LC 8–17 ÷ 1,5.
"""
import os
import sys, json, math, shutil
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
LIB = AQUI.parents[1] / 'lib'
sys.path.insert(0, str(LIB))
import risa, nudo, base as B, verif as V                      # noqa: E402
from doc import Doc, fm, esc, al, paso, chequeo, estado, tabla  # noqa: E402

NUDOS = ['N396', 'N397', 'N398', 'N399']
POS40 = 'RUEDA IZQ - CENTRO DERECHO'
E = 200000.0
FY_P = B.FY_F24          # chapas y HEB (F-24, e ≤ 16 mm): 235 MPa (D-94)
FY_T = B.FY_TUBO         # tubos TE-20: 220 MPa (D-119)

# ---------------------------------------------------------------- geometría (STEP del 7 dic 2026, mm)
G = dict(
    d=120.0, bf=120.0, tw=6.5, tf=11.0, r=12.0,               # HEB 120 medido en el STEP (corte a z = 10 600)
    voladizo=131.0,                                           # extremo del HEB (z 10 900) − punto de trabajo (z 10 769)
    Bt=80.0, tt=6.35, eT=66.4,                                # transversal; cara exterior de R-ALA a 66,4 del alma
    Bs=50.0, ts=4.75, ths=11.6, lb=51.04, xs=-12.3,           # saliente: ángulo con la vertical, huella sobre el ala, centro de la huella
    borde_s=117.9,                                            # borde exterior de la huella del saliente al extremo del HEB
    Lr=100.0, hr=94.0, tr=6.35, er=60.0,                      # R-ALA L100; cara interior en el plano de las puntas (60 del alma)
    la=72.0, lf=43.75, cut=11.0,                              # R-AL: canto contra el alma, cantos contra las alas, recorte 11 a 45°
    gap=2.0,                                                  # huelgo de R-ALA y R-AL contra alas y alma
    hT=6.0, hS=4.75, hP=6.0,                                  # catetos nominales (D-94, D-102; saliente limitado a t por J2.2b)
)
G['k'] = G['tf'] + G['r']
G['hPe'] = G['hP'] - G['gap']                                 # cateto efectivo con huelgo de raíz (Supuesto S-NS9-1)


def control_step():
    """Recalcula del STEP (json del repo) las medidas de chapas y tubos que usa la memoria."""
    ch = json.load(open(LIB / 'step_chapas.json'))
    so = json.load(open(LIB / 'step_solidos.json'))
    ral = [p for p in ch if 'R - AL_R - AL' in p['pieza'] and min(q[2] for q in p['contorno']) > 10700][0]
    P = np.array(ral['contorno'])
    assert abs(P[2, 1] - P[1, 1] - G['la']) < 0.1 and abs(P[0, 0] - P[5, 0] - G['lf']) < 0.1
    ala = [p for p in ch if 'ALA_L100' in p['pieza'] and min(q[2] for q in p['contorno']) > 10700][0]
    P = np.array(ala['contorno'])
    assert abs(np.ptp(P[:, 2]) - G['Lr']) < 0.1 and abs(np.ptp(P[:, 1]) - G['hr']) < 0.1 and abs(ala['t'] - G['tr']) < 0.05
    assert abs(750 - abs(P[0, 0]) - G['er'] - ala['t']) < 0.2 or abs(750 - abs(P[0, 0]) - G['er']) < 0.2
    ts = [s for s in so if 'Transversales' in s['pieza'] and s['c'][2] > 10700][0]
    assert abs(750 - max(abs(np.array(ts['c'][0]) + ts['dim'][2] / 2), abs(ts['c'][0] - ts['dim'][2] / 2)) - G['eT']) < 1.5
    return True


# ---------------------------------------------------------------- grupo de filetes (método elástico, Manual AISC)
def campo(P, w, F, M):
    """q en cada punto (N/mm por unidad de garganta) con M respecto del baricentro del grupo (mismo método que verif.grupo)."""
    L = w.sum(); c = (P * w[:, None]).sum(0) / L
    r = P - c
    K = sum(wi * (ri @ ri * np.eye(3) - np.outer(ri, ri)) for ri, wi in zip(r, w))
    return np.asarray(F, float) / L + np.cross(np.linalg.pinv(K) @ np.asarray(M, float), r), c


def rect(c, u, v, a, b, n=40):
    """Perímetro de un rectángulo de lados a (dirección u) y b (dirección v) centrado en c."""
    k = [c + s1 * a / 2 * u + s2 * b / 2 * v for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    segs = [(k[i], k[(i + 1) % 4]) for i in range(4)]
    P, W = V.lineas(segs, n)
    return P, W, V.tangentes(segs, n)


EY = np.array([0, 1.0, 0])


def geometria(d, n):
    P0 = np.array(d['N'][n], float)
    R = {}
    for b in nudo.barras_en(d, n):
        R[{'1_Larguero HEB120': 'HEB', '1_Transversal Puente C80': 'TR', '1_Saliente C50': 'SA'}[b['set']]] = b
    dT, dS = R['TR']['dir'], R['SA']['dir']
    ex = -R['HEB']['dir']                                     # hacia la punta del voladizo
    # transversal: cuadrado 80×80 sobre la cara exterior de R-ALA
    cT = P0 + G['eT'] * dT
    PT, WT, TT = rect(cT, ex, EY, G['Bt'], G['Bt'])
    # R-ALA: dos filetes de 100 a lo largo de las puntas de las alas (y = ±47)
    cR = P0 + G['er'] * dT
    segs = [(cR + s * G['hr'] / 2 * EY - G['Lr'] / 2 * ex, cR + s * G['hr'] / 2 * EY + G['Lr'] / 2 * ex) for s in (1, -1)]
    PR, WR = V.lineas(segs); TR_ = V.tangentes(segs)
    # saliente: rectángulo bajo el ala (y = −60), lb en la dirección del riel, 50 en la transversal
    cS = P0 + (G['d'] / 2 / abs(dS @ EY)) * dS
    eh = dS - (dS @ EY) * EY; eh /= np.linalg.norm(eh)
    PS, WS, TS = rect(cS, eh, dT, G['lb'], G['Bs'])
    return dict(P0=P0, R=R, dT=dT, dS=dS, ex=ex, T=(PT, WT, TT, dT), RA=(PR, WR, TR_, dT), S=(PS, WS, TS, -EY), cS=cS)


def acciones(d, lc, g):
    out = {}
    for k, b in g['R'].items():
        v, F, M = nudo.extremo(d, lc, b)
        out[k] = (v, F, M)
    return out


YS = np.linspace(0, G['hr'], 189)                              # puntos de la franja de R-ALA (desde el filete inferior)


def franja(Nn, Mh):
    """Momento [N·mm] a lo largo de la franja de R-ALA (ancho Bt, luz hr, simplemente apoyada en los filetes de las alas)
    cargada por las paredes de la transversal (Interpretación I-NS9b): N/4 en cada pared horizontal (a 7 mm de cada
    apoyo), N/2 uniforme en las paredes verticales y Mh como par de las paredes horizontales (brazo Bt)."""
    L = G['hr']; a = (L - G['Bt']) / 2
    cargas = [(a, Nn / 4 - Mh / G['Bt']), (L - a, Nn / 4 + Mh / G['Bt'])]
    ys = np.linspace(a, L - a, 81)[:-1] + G['Bt'] / 160
    cargas += [(y, Nn / 2 / 80) for y in ys]
    R0 = sum(P * (L - y) / L for y, P in cargas)
    return np.array([R0 * x - sum(P * (x - y) for y, P in cargas if y < x) for x in YS])


def en(F, M, P0, c):
    """Fuerza y momento de la barra trasladados del punto de trabajo P0 al punto c."""
    return F, M + np.cross(P0 - c, F)


# ---------------------------------------------------------------- estática: un valor por chequeo y combinación
def estaticos(d, lc, g, cs):
    nu = B.NU[cs]
    A = acciones(d, lc, g)
    vT, FT, MT = A['TR']; vS, FS, MS = A['SA']
    FTn, FSn = FT * 1e3, FS * 1e3                             # N
    MTn, MSn = MT * 1e6, MS * 1e6                             # N·mm
    o = {}
    # 1 filete saliente–ala inferior
    P, W, _, _ = g['S']
    F, M = en(FSn, MSn, g['P0'], (P * W[:, None]).sum(0) / W.sum())
    q, _ = campo(P, W, F, M); qm = float(np.linalg.norm(q, axis=1).max())
    r = V.filete(qm, G['hS'], cs, Fy_base=FY_T); r.update(F=F.tolist(), M=M.tolist(), h=G['hS'])
    o['SA.filete'] = r
    # 2 ala y alma del riel bajo el saliente (AISC J10)
    Fn = float(FSn @ EY)                                     # > 0: el saliente empuja el ala hacia arriba (compresión)
    wly = FY_P * G['tw'] * (2.5 * G['k'] + G['lb'])                                         # J10-3
    wlc = 0.80 * G['tw'] ** 2 * (1 + 3 * (G['lb'] / G['d']) * (G['tw'] / G['tf']) ** 1.5) * math.sqrt(E * FY_P * G['tf'] / G['tw'])  # J10-4
    flb = 6.25 * FY_P * G['tf'] ** 2                                                        # J10-1
    o['HEB.wly'] = dict(dcr=abs(Fn) / (1.0 * wly), R=abs(Fn), Rn=wly, phi=1.0, signo=Fn)
    o['HEB.wlc'] = dict(dcr=max(Fn, 0) / (0.75 * wlc), R=max(Fn, 0), Rn=wlc, phi=0.75, signo=Fn)
    o['HEB.flb'] = dict(dcr=max(-Fn, 0) / (0.90 * flb), R=max(-Fn, 0), Rn=flb, phi=0.90, signo=Fn)
    # 3 filete transversal–R-ALA
    P, W, _, _ = g['T']
    F, M = en(FTn, MTn, g['P0'], (P * W[:, None]).sum(0) / W.sum())
    q, _ = campo(P, W, F, M); qm = float(np.linalg.norm(q, axis=1).max())
    r = V.filete(qm, G['hT'], cs, Fy_base=FY_T); r.update(F=F.tolist(), M=M.tolist(), h=G['hT'])
    o['TR.filete'] = r
    # 4 R-ALA a flexión: franja de ancho Bt entre los filetes de las alas (Interpretación I-NS9b)
    cR = g['P0'] + G['er'] * g['dT']
    F, M = en(FTn, MTn, g['P0'], cR)
    Nn = float(F @ g['dT']); Mh = float(M @ g['ex'])
    Mu = float(np.abs(franja(Nn, Mh)).max())
    Z = G['Bt'] * G['tr'] ** 2 / 4; S = G['Bt'] * G['tr'] ** 2 / 6
    Mn = FY_P * min(Z, 1.5 * S)
    sig = Mu / S
    o['RALA.flexion'] = dict(dcr=Mu / (0.9 * Mn), Mu=Mu, Nn=Nn, Mh=Mh, Z=Z, S=S, Mn=Mn, sig=sig, Uiso=sig / FY_P)
    # 5 filetes R-ALA–alas (toda la acción de la transversal, sin R-AL: Interpretación I-NS9c)
    P, W, _, _ = g['RA']
    F, M = en(FTn, MTn, g['P0'], (P * W[:, None]).sum(0) / W.sum())
    q, _ = campo(P, W, F, M); qm = float(np.linalg.norm(q, axis=1).max())
    r = V.filete(qm, G['hPe'], cs, Fy_base=FY_P); r.update(F=F.tolist(), M=M.tolist(), h=G['hPe'])
    o['RALA.filete'] = r
    # 6 filetes R-AL (todo el axil de la transversal y toda la componente vertical del saliente: I-NS9c)
    qa = math.hypot(Nn, Fn) / (2 * G['la'])
    qf = abs(Fn) / (2 * G['lf'])
    r = V.filete(qa, G['hPe'], cs, Fy_base=FY_P); r.update(N=Nn, Fn=Fn, h=G['hPe'])
    o['RAL.alma'] = r
    r = V.filete(qf, G['hPe'], cs, Fy_base=FY_P); r.update(Fn=Fn, h=G['hPe'])
    o['RAL.ala'] = r
    for v in o.values():
        v['nu'] = nu
    return o


# ---------------------------------------------------------------- fatiga: series de servicio por punto
def fatiga_series(C, g_por_nudo):
    """{(id, nudo): (array [n_lc, n_puntos] MPa, etiquetas [(pos, lc)])}; caso I de V19_V2 ÷ 1,5."""
    out = {}
    for p, d, lc in C.fatiga():
        ix = d['LC'].index(lc)
        for n in NUDOS:
            g = g_por_nudo[(p, n)]
            A = acciones(d, lc, g)
            _, FT, MT = A['TR']; _, FS, MS = A['SA']
            FTn, MTn = FT * 1e3 / 1.5, MT * 1e6 / 1.5
            FSn, MSn = FS * 1e3 / 1.5, MS * 1e6 / 1.5
            val = {}
            for key, (P, W, Tg, nrm), F0, M0, h in (('SA', g['S'], FSn, MSn, G['hS']), ('TR', g['T'], FTn, MTn, G['hT']),
                                                   ('RALA', g['RA'], FTn, MTn, G['hPe'])):
                F, M = en(F0, M0, g['P0'], (P * W[:, None]).sum(0) / W.sum())
                q, _ = campo(P, W, F, M)
                a = 0.707 * h
                val[key + '.s'] = (q @ nrm) / a                    # σ⊥ (> 0 tracción del filete)
                val[key + '.t'] = np.einsum('ij,ij->i', q, Tg) / a  # τ∥ a lo largo del filete
            cR = g['P0'] + G['er'] * g['dT']
            F, M = en(FTn, MTn, g['P0'], cR)
            Nn = float(F @ g['dT']); Fn = float(FSn @ EY)
            a = 0.707 * G['hPe']
            val['RALAb.s'] = franja(Nn, float(M @ g['ex'])) / (G['Bt'] * G['tr'] ** 2 / 6)   # R-ALA en el pie del filete
            val['RAL.s'] = np.array([Nn / (2 * G['la'] * a), -Fn / (2 * G['lf'] * a)])   # alma (σ⊥ por el axil), ala (σ⊥ por el saliente)
            val['RAL.t'] = np.array([Fn / (2 * G['la'] * a)])
            # riel: tensión normal en las 4 puntas de ala, estación del nudo (D-110)
            m = g['R']['HEB']['m']
            sv = []
            for st in ((0,) if g['R']['HEB']['e'] == 'I' else (4,)):
                N_, _, _, _, My, Mz = d['S'][m][ix, st]
                for s1 in (1, -1):
                    for s2 in (1, -1):
                        sv.append((-N_ * 1e3 / B.HEB120['A'] + s1 * Mz * 1e6 / B.HEB120['Sz'] + s2 * My * 1e6 / B.HEB120['Sy']) / 1.5)
            val['HEB.s'] = np.array(sv)
            for k, v in val.items():
                out.setdefault((k, n), ([], []))
                out[(k, n)][0].append(np.atleast_1d(v)); out[(k, n)][1].append((p, lc))
    return {k: (np.array(a), lab) for k, (a, lab) in out.items()}


DET = {'SA.s': ('448', 'K4', FY_T), 'TR.s': ('448', 'K4', FY_T), 'RALA.s': ('451', 'K4', FY_P), 'RAL.s': ('451', 'K4', FY_P), 'RALAb.s': ('447', 'K4', FY_P),
       'HEB.s': ('442', 'K4', FY_P)}


def fatiga_eval(S, sin40=False):
    best = {}
    for (k, n), (A, lab) in S.items():
        keep = np.array([p != POS40 for p, _ in lab]) if sin40 else np.ones(len(lab), bool)
        A2 = A[keep]; lab2 = [l for l, kk in zip(lab, keep) if kk]
        for j in range(A2.shape[1]):
            capf = (lambda kp, sm: V.tau_D(kp)) if k.endswith('.t') else (lambda kp, sm, _d=DET[k]: B.sigma_D('C', _d[1], kp, sm, _d[2]))
            smax, sotro, kap, i = B.ciclo_lc(A2[:, j], [l[1] for l in lab2], capf)   # batch por combinación
            if abs(smax) < 1e-9:
                continue
            if k.endswith('.t'):
                cap = V.tau_D(kap); det = 't.24'
            else:
                nd, K, fy = DET[k]
                cap = B.sigma_D('C', K, kap, smax, fy); det = f'{nd}, {K}'
            u = abs(smax) / cap
            if u > best.get(k, dict(dcr=-1))['dcr']:
                best[k] = dict(dcr=u, smax=smax, sotro=sotro, kappa=kap, cap=cap, det=det, nudo=n, pos=lab2[i][0], lc=lab2[i][1], punto=j)
    return best


# ---------------------------------------------------------------- corrida
def correr():
    C = nudo.Corridas()
    g_por_nudo = {}
    for p in risa.POS:
        for n in NUDOS:
            g_por_nudo[(p, n)] = geometria(C.v2[p], n)
    gst = {(p, n): geometria(C.roz[p], n) for p in risa.POS for n in NUDOS}
    est, est35 = {}, {}
    resid = 0.0
    for p, d, lc in C.estatica():
        cs = B.caso(lc)
        for n in NUDOS:
            g = gst[(p.split(' (tens')[0].split(' (pist')[0], n)]
            o = estaticos(d, lc, g, cs)
            A = acciones(d, lc, g)
            sF = sum(A[k][1] for k in A); sM = sum(A[k][2] for k in A)
            resid = max(resid, float(np.abs(sF).max()), float(np.abs(sM).max()))
            for k, r in o.items():
                rec = dict(dcr=r['dcr'], nudo=n, pos=p, lc=lc, caso=cs, res=r,
                           ext={kk: [round(x, 3) for x in A[kk][0]] for kk in A})
                if r['dcr'] > est.get(k, dict(dcr=-1))['dcr']:
                    est[k] = rec
                if p != POS40 and r['dcr'] > est35.get(k, dict(dcr=-1))['dcr']:
                    est35[k] = rec
    if os.environ.get('PUENTE_FATIGA') != '1':                      # fatiga en definición (D-123): memoria de resistencia
        return est, est35, {}, {}, resid
    S = fatiga_series(C, g_por_nudo)
    fat, fat35 = fatiga_eval(S), fatiga_eval(S, sin40=True)
    return est, est35, fat, fat35, resid


def limpio(x):
    if isinstance(x, dict):
        return {k: limpio(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [limpio(v) for v in x]
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    if isinstance(x, np.ndarray):
        return x.tolist()
    return x


if __name__ == '__main__':
    control_step()
    assert abs(franja(1000.0, 0.0).max() - 8500.0) < 1e-6          # N/4 a 7 mm de cada apoyo + N/2 uniforme: M = 8,5·N
    assert abs(np.abs(franja(0.0, 80000.0)).max() - 80000.0 * 7 / 94) < 1e-6   # par puro: M = Mh·7/94
    est, est35, fat, fat35, resid = correr()
    json.dump(limpio(dict(G=G, est=est, est35=est35, fat=fat, fat35=fat35, resid=resid)),
              open(AQUI / 'datos.json', 'w'), indent=1)
    import memoria
    rc, err = memoria.generar(AQUI)
    print('pdflatex', rc, err[-5:])
