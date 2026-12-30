"""Modos de falla de nudos y uniones soldadas del puente. Unidades: N, mm, MPa (salidas en kN y kN·m donde se indica).

Rige AISC 360-22 (D-97), sin otras normas de resistencia: las paredes de tubo por K1, K4.2 y cap. J (K2.3, J10.10:
líneas de fluencia), con las soluciones cerradas de la AISC Design Guide 24 (Fede, 15 dic).
ISO 5049-1 va de control (tabla 10, ×ν) y rige la fatiga (§7, t.18, t.20, t.21, t.24, clase C).
Cada función devuelve dict(dcr, dem, cap, pasos=[(título, [líneas], referencia, explicación)], ...).
Cláusulas leídas en la sesión del 14 dic 2026: AISC 360-22 J2.4 (J2-4, J2-5, t.J2.5), K1-1, K2.3, K4.2, K5 (K5-4 a K5-7),
J10.10, K1.2, K1.3, Comm. K1.2, K2.2, t.C-K1.1; AISC DG 24 t.7-2, t.8-2, t.9-2 (15 dic);
ISO 5049-1 §6.1 t.10, §7.2.1, t.18 (341–348, 442, 443), t.24.
"""
import math
import numpy as np
from doc import fm

E = 200000.0
FEXX = 480.0
PHI_W = 0.75
# ISO 5049-1 t.10 (Fe 360): filetes, corte / tracción transversal (caso I, II, III), MPa, cargas sin ν
ISO_W = {'I': 113.0, 'II': 127.0, 'III': 141.0}
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}
# ISO 5049-1 t.24, clase C, Fe 360, corte en soldaduras (κ, τD), relevado del PDF de la norma
T24 = [(-1.0, 57.8), (-0.5, 74.8), (-0.3, 81.0), (0.0, 98.6), (0.2, 111.6), (0.22, 113.0), (1.0, 113.0)]


def tau_D(kappa):
    k, v = zip(*T24)
    return float(np.interp(kappa, k, v))


# ------------------------------------------------------------------ grupo de filetes (método elástico)
def grupo(puntos, ds, F, M):
    """Fuerza por unidad de largo en cada punto de un grupo de filetes (garganta unitaria), método elástico:
    q(r) = u + ω × r, con Σq ds = F y Σ r × q ds = M (respecto del baricentro). F [N], M [N·mm].
    Devuelve (q máx [N/mm], índice, L, baricentro)."""
    P = np.asarray(puntos, float); w = np.asarray(ds, float)
    L = w.sum(); c = (P * w[:, None]).sum(0) / L
    r = P - c
    K = sum(wi * (ri @ ri * np.eye(3) - np.outer(ri, ri)) for ri, wi in zip(r, w))
    u = np.asarray(F, float) / L
    om = np.linalg.pinv(K) @ np.asarray(M, float)
    q = u + np.cross(om, r)
    qm = np.linalg.norm(q, axis=1)
    i = int(qm.argmax())
    return qm[i], i, L, c


def grupo_comp(puntos, ds, F, M, nrm):
    """Mismo campo q(r) que grupo(), separado en cada punto en la componente normal a la cara unida (σ⊥) y la
    resultante en el plano de la cara (corte τ⊥ y τ∥), ISO 5049-1 §6.1 y §7.3. nrm: normal unitaria de la cara.
    Devuelve (q⊥ máx, q_corte máx) [N/mm]."""
    P = np.asarray(puntos, float); w = np.asarray(ds, float); n = np.asarray(nrm, float)
    L = w.sum(); c = (P * w[:, None]).sum(0) / L
    r = P - c
    K = sum(wi * (ri @ ri * np.eye(3) - np.outer(ri, ri)) for ri, wi in zip(r, w))
    q = np.asarray(F, float) / L + np.cross(np.linalg.pinv(K) @ np.asarray(M, float), r)
    qn = q @ n if n.ndim == 1 else np.einsum('ij,ij->i', q, n)
    qv = np.sqrt(np.maximum(np.einsum('ij,ij->i', q, q) - qn ** 2, 0.0))
    return float(np.abs(qn).max()), float(qv.max())


def tangentes(segs, n=40):
    return np.vstack([np.tile((np.subtract(b, a) / np.linalg.norm(np.subtract(b, a))), (n, 1)) for a, b in segs])


def segmento(p1, p2, n=40):
    p1, p2 = np.asarray(p1, float), np.asarray(p2, float)
    t = (np.arange(n) + 0.5) / n
    return p1 + np.outer(t, p2 - p1), np.full(n, np.linalg.norm(p2 - p1) / n)


def lineas(segs, n=40):
    P, W = [], []
    for a, b in segs:
        p, w = segmento(a, b, n); P.append(p); W.append(w)
    return np.vstack(P), np.concatenate(W)


def filete(q, h, caso, Fy_base=235.0, nombre='', kds=1.0):
    """Filete de cateto h con q [N/mm] (×ν): AISC J2-4 (φ 0,75, Fnw = 0,60 FEXX, kds) y control ISO t.10."""
    a = 0.707 * h
    phiRn = PHI_W * 0.60 * FEXX * a * kds
    tw = q / a
    fac = min(1.0, Fy_base / 235.0)
    iso = ISO_W[caso] * NU[caso] * fac
    return dict(dcr=q / phiRn, q=q, a=a, phiRn=phiRn, Rn=phiRn / PHI_W, tw=tw, iso=iso, Uiso=tw / iso, n=NU[caso] * iso / tw if tw else np.inf)


def pasos_filete(r, tit_q, eq_q, ref_q, caso):
    nu = NU[caso]
    return [(tit_q, eq_q, ref_q, ''),
            ('Resistencia del filete', [rf"a &= 0{{,}}707\,h = {fm(r['a'],2)}\mm",
                                        rf"\phi R_n &= 0{{,}}75\cdot0{{,}}60\,F_{{EXX}}\,a = 0{{,}}75\cdot0{{,}}60\cdot{fm(FEXX,0)}\cdot{fm(r['a'],2)} = \boxed{{{fm(r['phiRn'],0)}\,\mathrm{{N/mm}}}}",
                                        rf"U &= \frac{{q}}{{\phi R_n}} = \frac{{{fm(r['q'],0)}}}{{{fm(r['phiRn'],0)}}} = \boxed{{{fm(r['dcr'],3)}}}\quad(\text{{sin }}\phi:\ {fm(r['dcr']*PHI_W,3)})"],
             'AISC 360-22 J2-4, t.J2.5 ($k_{ds}=1$)', 'Electrodo E70 (Decisión interna D-94).'),
            ('Control ISO', [rf"\tau_w &= \frac{{q}}{{a}} = {fm(r['tw'],1)}\MPa,\quad \tau_{{w,adm}}\,\nu = {fm(r['iso'],1)}\MPa,\quad U_{{ISO}} = \boxed{{{fm(r['Uiso'],3)}}}",
                             rf"n &= \frac{{\nu}}{{U_{{ISO}}}} = {fm(nu / r['Uiso'] if r['Uiso'] else 0,2)}"],
             f'ISO 5049-1 t.10, caso {caso}', 'Tensión ×ν contra la admisible ×ν; con metal base de $F_y<235$ MPa se reduce en $F_y/235$.')]


# ------------------------------------------------------------------ K5: filetes de barra tubular a la cara de un tubo
def k1_Be(B, t, Fy, Bb, tb, Fyb):
    return min(10.0 / (B / t) * (Fy * t) / (Fyb * tb) * Bb, Bb)


def k5(Pr, Mip, Mop, Bb, Hb, th_deg, h, Be, beta=0.0):
    """AISC 360-22 K5-1/2/3 con K5-5/6/7: Pr [N], M [N·mm]. Interacción lineal."""
    s = math.sin(math.radians(th_deg))
    tw = 0.707 * h
    if th_deg > 50 or beta > 0.85:        # K5: Be/2 ≤ Bb/4 cuando β > 0,85 o θ > 50°
        Be = min(Be, Bb / 2)
    le = 2 * Hb / s + 2 * Be
    Sip = tw / 3 * (Hb / s) ** 2 + tw * Be * (Hb / s)
    Sop = tw * (Hb / s) * Bb + tw / 3 * Bb ** 2 - (tw / 3) * (Bb - Be) ** 3 / Bb
    Fnw = 0.60 * FEXX
    Pc, Mci, Mco = PHI_W * Fnw * tw * le, PHI_W * Fnw * Sip, PHI_W * Fnw * Sop
    u = abs(Pr) / Pc + abs(Mip) / Mci + abs(Mop) / Mco
    return dict(dcr=u, le=le, Sip=Sip, Sop=Sop, Pc=Pc, Mci=Mci, Mco=Mco, Be=Be, tw=tw)


# ------------------------------------------------------------------ paredes de tubos rectangulares (solo AISC)
# AISC 360-22 K2.3: fuerzas concentradas sobre tubos rectangulares -> estados límite del cap. J; J10.10: flexión por
# líneas de fluencia (Comm. K2.2: φ = 1,00) y corte por punzonado (J4.2). Las soluciones cerradas de líneas de fluencia
# son las de la AISC Design Guide 24 (2010), tablas 7-2, 8-2 y 9-2. Qf, Be, Bep: AISC 360-22 K1.2 y K1.3.
# K4.2 (K4-6, K4-7, K4-8, K4-9) se toma de AISC 360-22.

def Qf_T(U, beta):
    """AISC 360-22 K1-4 (T, Y, cruz y chapa transversal, cara comprimida): 0,4 ≤ 1,3 − 0,4 U/β ≤ 1. U ≤ 0: cara traccionada."""
    if U <= 0:
        return 1.0
    return max(0.4, min(1.0, 1.3 - 0.4 * min(U, 1.0) / beta))


def Qf_long(U):
    """AISC 360-22 K1-3 (chapa longitudinal, cara comprimida): Qf = 1 − 0,3 U (1 + U) ≤ 1. U ≤ 0: cara traccionada."""
    if U <= 0:
        return 1.0
    U = min(U, 1.0)
    return min(1.0, 1 - 0.3 * U * (1 + U))


def placa_long(Rn_dem, B, t, Fyo, t1, N, fop, Fu=None, Fyp=235.0, Mk=0.0):
    """Chapa longitudinal soldada sobre la cara de un tubo rectangular, carga normal a la cara.
    Plastificación de la pared (líneas de fluencia): DG 24 t.7-2, ec. K1-9 (AISC 360-10), φ = 1,00 (AISC 360-22 J10.10,
    Comm. K2.2); Qf de AISC 360-22 K1-3 con U = f_op/Fy (K1-6, Fc = Fy). Rn_dem [N]: fuerza normal a la cara.
    Mk [kN·m]: momento en el plano de la chapa; se suma lineal (D-153) con Mn de DG 24 t.9-2, ec. K3-11, igual a la 9-32 del Manual AISC, parte 9."""
    U = max(fop, 0.0) / Fyo
    q = Qf_long(U)
    Rn = Fyo * t ** 2 / (1 - t1 / B) * (2 * N / B + 4 * math.sqrt(1 - t1 / B) * q)
    out = dict(dcr=abs(Rn_dem) / Rn, Rn=Rn, Qf=q, U=U, kp=q)
    if Mk:
        b, e = t1 / B, N / B
        Mn = Fyo * t ** 2 * N * (1 / (2 * e) + 2 / (1 - b) ** .5 + e / (1 - b)) * q / 1e6
        out.update(Mn=Mn, dcr_R=out['dcr'], dcr=out['dcr'] + abs(Mk) / Mn)
    if Fu:                                # DG 24 t.7-2, K1-10: espesor de chapa que no punzona la pared
        out.update(tp_max=Fu * t / Fyp)
    return out


def _alma_hss(P, t, Fy, lb, H, k, compresion, cruz):
    """Paredes laterales (β > 0,85): AISC 360-22 J10.2, J10.3 y J10.5 por dos almas (Comm. J10 y Comm. K2.2)."""
    Ry = 2 * Fy * t * (5 * k + lb)                                   # J10-2, φ 1,00
    d = H - 3 * t
    Rc = 2 * 0.80 * t ** 2 * (1 + 3 * (lb / d) * 1.0 ** 1.5) * math.sqrt(E * Fy * t / t)   # J10-4 con tw = tf = t
    Rb = 2 * 24 * t ** 3 * math.sqrt(E * Fy) / d                     # J10-8, φ 0,90 (cruz)
    u = abs(P) / Ry
    if compresion:
        u = max(u, abs(P) / (0.75 * Rc))
        if cruz:
            u = max(u, abs(P) / (0.90 * Rb))
    return u, dict(Ry=Ry, Rc=Rc, Rb=Rb, d=d, k=k)


def pared_T(P, Mip, Mop, B, t, Fyo, Bb, Hb, tb, Fyb, th_deg, fop, X=False):
    """Barra rectangular soldada a la cara de un cordón rectangular (T, Y o cruz). P [N] (> 0 compresión de la barra),
    M [N·mm]. Solo AISC: 360-22 K1 (Qf, Be), K4.2 (K4-6, K4-7, K4-8, K4-9), cap. J (J4, J10) y DG 24 t.8-2 y t.9-2
    (líneas de fluencia de la cara, φ = 1,00)."""
    s = math.sin(math.radians(th_deg))
    H = B
    beta = Bb / B; lb = Hb / s; eta = lb / B; gam = B / (2 * t)
    U = max(fop, 0.0) / Fyo
    q = Qf_T(U, beta)
    Be = min(10.0 / (B / t) * (Fyo * t) / (Fyb * tb) * Bb, Bb)         # K1-1
    Bep = min(10.0 / (B / t) * Bb, Bb)                                 # K1-2
    Fys = (0.8 if X else 1.0) * Fyo                                    # Fy* de K4.2
    out = dict(beta=beta, eta=eta, Qf=q, U=U, Be=Be, Bep=Bep, gam=gam)
    lim = {}
    # ---- axil
    if beta <= 0.85:
        lim['Pcara'] = (Fyo * t ** 2 * (2 * eta / (1 - beta) + 4 / math.sqrt(1 - beta)) * q / s, 1.00, 'DG 24 t.8-2, K2-13')
        Ab = 4 * (Bb - tb) * tb
        lim['Pbarra'] = (Fyb * (Be + Hb) / (Bb + Hb) * Ab, 0.90, 'AISC 360-22 Comm. t.C-K1.1; J4-1')
    if 0.85 < beta <= 1 - 1 / gam or B / t < 10:
        lim['Ppunz'] = (0.6 * Fyo * t * (2 * lb + 2 * Bep) / s, 1.00, 'AISC 360-22 Comm. t.C-K1.1; J4-3')
    if beta > 0.85:
        uw, dw = _alma_hss(P * s, t, Fyo, lb, H, 1.5 * t, P > 0, X)
        out.update(alma=dw)
        lim['Palma'] = (abs(P) / uw if uw else float('inf'), 1.0, 'AISC 360-22 J10.2, J10.3, J10.5 (dos almas)')
    Pc = min(v[0] * v[1] for v in lim.values())
    # ---- momentos
    mi, mo = {}, {}
    if beta <= 0.85:
        mi['cara'] = (Fyo * t ** 2 * Hb * (1 / (2 * eta) + 2 / math.sqrt(1 - beta) + eta / (1 - beta)) * q, 1.00, 'DG 24 t.9-2, K3-11')
        mo['cara'] = (Fyo * t ** 2 * (0.5 * Hb * (1 + beta) / (1 - beta) + math.sqrt(2 * B * Bb * (1 + beta) / (1 - beta))) * q, 1.00, 'DG 24 t.9-2, K3-15')
        Zb = Bb * Hb ** 2 / 4 - (Bb - 2 * tb) * (Hb - 2 * tb) ** 2 / 4
        mi['barra'] = (Fyb * (Zb - (1 - Be / Bb) * Bb * Hb * tb), 0.90, 'AISC 360-22 Comm. t.C-K1.1; F7')
        mo['barra'] = (Fyb * (Zb - 0.5 * (1 - Be / Bb) ** 2 * Bb ** 2 * tb), 0.90, 'AISC 360-22 Comm. t.C-K1.1; F7')
    else:
        mi['lateral'] = (0.5 * Fys * t * (Hb + 5 * t) ** 2, 1.00, 'AISC 360-22 K4-8')
        mo['lateral'] = (Fys * t * (B - t) * (Hb + 5 * t), 1.00, 'AISC 360-22 K4-6')
    if not X:
        mo['dist'] = (2 * Fyo * t * (Hb * t + math.sqrt(B * H * t * (B + H))), 0.95, 'AISC 360-22 K4-7')
    Mci = min(v[0] * v[1] for v in mi.values())
    Mco = min(v[0] * v[1] for v in mo.values())
    u = abs(P) / Pc + abs(Mip) / Mci + abs(Mop) / Mco                  # K4-9
    rama = 'cara del cordón (β ≤ 0,85)' if beta <= 0.85 else 'paredes laterales (β > 0,85)'
    out.update(dcr=u, Pd=Pc, Mdi=Mci, Mdo=Mco, Pc=Pc, Mci=Mci, Mco=Mco, lim=lim, mi=mi, mo=mo, rama=rama,
               u_cirsoc=u, u_dist=abs(Mop) / (mo['dist'][0] * 0.95) if 'dist' in mo else 0.0,
               Mdist=mo['dist'][0] * 0.95 if 'dist' in mo else float('inf'))
    return out


def placa_trans(Rn_dem, B, t, Fyo, b1, t1, Fy1):
    """Chapa transversal: AISC 360-22 K1-1 (ancho efectivo) con J4-1: Rn = Fy1 t1 Be, Be = 10/(B/t)·(Fy t)/(Fy1 t1)·b1 ≤ b1."""
    Be = min(10.0 / (B / t) * (Fyo * t) / (Fy1 * t1) * b1, b1)
    Rn = 0.90 * Fy1 * t1 * Be
    return dict(dcr=abs(Rn_dem) / Rn, Rn=Rn, Be=Be)
