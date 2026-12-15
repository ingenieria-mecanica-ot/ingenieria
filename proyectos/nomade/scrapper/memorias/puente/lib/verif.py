"""Modos de falla de nudos y uniones soldadas del puente. Unidades: N, mm, MPa (salidas en kN y kN·m donde se indica).

Rige AISC 360-22 (D-97); las paredes de tubo se verifican por líneas de fluencia (AISC 360-22 K2.3 y J10.10 remiten
al cap. J y al análisis racional) con las expresiones cerradas de CIRSOC 302-2005 §8 y §9.4.3 (Fede, 9 dic).
ISO 5049-1 va de control (tabla 10, ×ν) y rige la fatiga (§7, t.18, t.20, t.21, t.24, clase C).
Cada función devuelve dict(dcr, dem, cap, pasos=[(título, [líneas], referencia, explicación)], ...).
Cláusulas leídas en la sesión del 14 dic 2026: AISC 360-22 J2.4 (J2-4, J2-5, t.J2.5), K1-1, K2.3, K4.2, K5 (K5-4 a K5-7),
J10.10; CIRSOC 302 8.1.2, 8.2.2, t.9.4.6, t.9.4.7 (9.4.23, 9.4.24, 9.4.26, Qf), t.9.4.11 (9.4.42, 9.4.45), 9.4.22;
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


# ------------------------------------------------------------------ pared del cordón tubular (CIRSOC 302 §9.4.3)
def Qf(fop, Fyo, beta):
    """t.9.4.7: Qf = 1 si fop es tracción; 1,3 − 0,4·np/β ≤ 1 si es compresión (np = fop/Fyo > 0)."""
    if fop <= 0:
        return 1.0
    return min(1.0, 1.3 - 0.4 * (fop / Fyo) / beta)


def pared_T(P, Mip, Mop, B, t, Fyo, Bb, Hb, tb, Fyb, th_deg, fop, X=False):
    """Nudo T/Y/X de barra rectangular sobre cordón rectangular: 9.4.23 (β ≤ 0,85) o 9.4.24/9.4.26 (0,85 < β ≤ 1),
    momentos 9.4.42 y 9.4.45, interacción 9.4.22. P [N] (> 0 compresión de la barra), M [N·mm]."""
    s = math.sin(math.radians(th_deg))
    beta, eta = Bb / B, Hb / B
    q = Qf(fop, Fyo, beta)
    out = dict(beta=beta, eta=eta, Qf=q)
    if beta <= 0.85:
        Pd = Fyo * t ** 2 / ((1 - beta) * s) * (2 * eta / s + 4 * math.sqrt(1 - beta)) * q
        Mdi = Fyo * t ** 2 * Hb * (1 / (2 * eta) + 2 / math.sqrt(1 - beta) + eta / (1 - beta)) * q
        Mdo = Fyo * t ** 2 * (Hb * (1 + beta) / (2 * (1 - beta)) + math.sqrt(2 * B * Bb * (1 + beta) / (1 - beta))) * q
        out.update(rama='plastificación de la cara')
    else:
        # 0,85 < β ≤ 1: pared lateral (9.4.24) y desigual distribución (9.4.26); momentos 9.4.43/9.4.44 y 9.4.46/9.4.47
        H = B
        if P > 0:      # barra comprimida: Fd = Fcr (art. 4.2 con kL/r = 3,46 (H/t − 4)(1/senθ)^0,5, Q = 1)
            kl = 3.46 * (H / t - 4) * (1 / s) ** 0.5
            Fe = math.pi ** 2 * E / kl ** 2
            Fd = (0.658 ** (Fyo / Fe)) * Fyo if Fyo / Fe <= 2.25 else 0.877 * Fe
            out.update(kl=kl, Fe=Fe)
        else:
            Fd = Fyo
        Pd1 = Fd * t / s * (2 * Hb / s + 10 * t)
        be = min(10.0 / (B / t) * (Fyo * t) / (Fyb * tb) * Bb, Bb)
        Pd2 = 0.95 * Fyb * tb * (2 * Hb - 4 * tb + 2 * be)
        Pd = min(Pd1, Pd2)
        Fcr_ip = (0.8 if X else 1.0) * Fyo
        Zb = Bb * Hb ** 2 / 4 - (Bb - 2 * tb) * (Hb - 2 * tb) ** 2 / 4
        Mdi = min(0.95 * Fyb * (Zb - (1 - be / Bb) * Bb * tb * (Hb - tb)), 0.5 * Fcr_ip * t * (Hb + 5 * t) ** 2)
        klo = 3.46 * (H / t - 2)              # 9.4.47: Fcr del art. 4.2 con kL/r = 3,46 (H/t − 2), Q = 1
        Feo = math.pi ** 2 * E / klo ** 2
        Fcr_op = (0.658 ** (Fyo / Feo)) * Fyo if Fyo / Feo <= 2.25 else 0.877 * Feo
        Mdo = min(0.95 * Fyb * (Zb - 0.5 * tb * (Bb - be) ** 2), Fcr_op * t * (Hb + 5 * t) * (B - t))
        out.update(Fcr_op=Fcr_op)
        out.update(rama='pared lateral / desigual distribución', Fd=Fd, Pd1=Pd1, Pd2=Pd2, be=be)
    u = abs(P) / Pd + abs(Mip) / Mdi + abs(Mop) / Mdo
    # AISC 360-22 tabla K4.2, ec. K4-7: falla por distorsión del cordón bajo momento fuera del plano (T y cruz desbalanceada)
    Mdist = 0.95 * 2 * Fyo * t * (Hb * t + math.sqrt(B * B * t * (B + B)))
    ud = abs(Mop) / Mdist
    out.update(dcr=max(u, ud), u_cirsoc=u, u_dist=ud, Mdist=Mdist, Pd=Pd, Mdi=Mdi, Mdo=Mdo)
    return out


def placa_long(Rn_dem, B, t, Fyo, t1, N, fop):
    """CIRSOC 302 8.2.2: chapa longitudinal en el centro de la cara (φ = 1, sin costura).
    Rn = Fy t² / (1 − t1/B) · (2N/B + 4 √(1 − t1/B)) · kp. Rn_dem [N] perpendicular a la cara."""
    kp = 1.0 if fop <= 0 else min(1.0, 1 - 0.3 * fop / Fyo - 0.3 * (fop / Fyo) ** 2)
    Rn = Fyo * t ** 2 / (1 - t1 / B) * (2 * N / B + 4 * math.sqrt(1 - t1 / B)) * kp
    return dict(dcr=abs(Rn_dem) / Rn, Rn=Rn, kp=kp)


def placa_trans(Rn_dem, B, t, Fyo, b1, t1, Fy1):
    """CIRSOC 302 8.1.2: chapa transversal (φ = 1): Rn = 10/(B/t)·Fy t b1 ≤ Fy1 t1 b1."""
    Rn = min(10.0 / (B / t) * Fyo * t * b1, Fy1 * t1 * b1)
    return dict(dcr=abs(Rn_dem) / Rn, Rn=Rn)
