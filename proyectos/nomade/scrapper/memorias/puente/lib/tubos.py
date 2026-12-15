"""Nudos de tubo a tubo sin chapas (montantes y cruces): barra soldada con filete perimetral sobre la cara de un tubo
pasante (AISC 360-22 K5 para el filete; CIRSOC 302 t.9.4.7 / t.9.4.11 para la pared, por AISC 360-22 K2.3 y J10.10)
o sobre el ala del HEB (J10.2, J10.3 y filete perimetral por el método elástico).

Cuando en el modelo no se distingue la barra pasante (cruces: cuatro barras en el nudo), se evalúan las dos
asignaciones posibles y se informa la peor (del lado seguro).
"""
import numpy as np
import base as B
import verif as V

X = np.array([1., 0, 0]); Y = np.array([0, 1., 0]); Z = np.array([0, 0, 1.])
H = 6.0
D_HEB, TF, TW, K_HEB = 120.0, 11.0, 6.5, 23.0


def prop(b):
    bt, t = B.PERFIL[B.SHAPE[b['set']]]
    return bt, B.K_T * t, B.SEC[B.SHAPE[b['set']]]


def f_comp(v, sec):
    return v[0] * 1e3 / sec['A'] + abs(v[4]) * 1e6 / sec['Sy'] + abs(v[5]) * 1e6 / sec['Sz']


def rama(eb, pas, fop, cs, X_=False):
    """Barra eb = (b, v, F, M) sobre la cara del tubo pasante pas = barra (dict). Devuelve (K5, pared, fw)."""
    b, v, F, M = eb
    Bb, tb, _ = prop(b)
    Bo, to, _ = prop(pas)
    db, dt = b['dir'], pas['dir']
    c = abs(db @ dt)
    th = float(np.degrees(np.arccos(min(c, 1.0))))
    nrm = np.cross(db, dt); nrm = nrm / np.linalg.norm(nrm) if np.linalg.norm(nrm) > 1e-9 else Z
    eop = dt - (dt @ db) * db; eop = eop / np.linalg.norm(eop)
    off = Bo / 2 / np.sin(np.radians(th)) / 1000
    Mf = M - np.cross(off * db, F)
    P = v[0] * 1e3
    Mip, Mop = (Mf @ nrm) * 1e6, (Mf @ eop) * 1e6
    Be = V.k1_Be(Bo, to, B.FY_TUBO, Bb, tb, B.FY_TUBO)
    w = V.k5(P, Mip, Mop, Bb, Bb, th, H, Be, beta=Bb / Bo)
    w.update(P=P, Mip=Mip, Mop=Mop, th=th)
    p = V.pared_T(P, Mip, Mop, Bo, to, B.FY_TUBO, Bb, Bb, tb, B.FY_TUBO, th, fop, X=X_)
    p.update(P=P, Mip=Mip, Mop=Mop, fop=fop, th=th)
    fw = abs(P) / (w['tw'] * w['le']) + abs(Mip) / w['Sip'] + abs(Mop) / w['Sop']
    return w, p, (-np.sign(v[0]) or 1.0) * fw


def perimetral(eb, cs, off):
    """Filete perimetral de un tubo cuadrado contra una chapa plana (ala del HEB): método elástico."""
    b, v, F, M = eb
    Bb, tb, _ = prop(b)
    a = Bb / 2
    segs = [((0, -a, -a), (0, a, -a)), ((0, a, -a), (0, a, a)), ((0, a, a), (0, -a, a)), ((0, -a, a), (0, -a, -a))]
    P, W = V.lineas(segs)
    u = b['dir']; e2 = Z if abs(u @ Z) < 0.9 else X; e3 = np.cross(u, e2)
    Mf = M - np.cross(off / 1000 * u, F)
    Fl = np.array([F @ u, F @ e2, F @ e3]) * 1e3
    Ml = np.array([Mf @ u, Mf @ e2, Mf @ e3]) * 1e6
    q, i, L, c = V.grupo(P, W, Fl, Ml)
    qs, ql = V.grupo_comp(P, W, Fl, Ml, np.array([1.0, 0.0, 0.0]))       # cara unida normal al eje del tubo
    r = V.filete(q, H, cs, Fy_base=B.FY_TUBO) if cs else dict(q=q)
    r.update(L=L, q=q, qs=qs, ql=ql)
    return r


def alma(Rk, lb):
    """AISC 360-22 J10.2 (φ = 1,00) y J10.3 (φ = 0,75, Qf = 1) para una fuerza concentrada sobre el ala, en línea con el alma."""
    R = abs(Rk) * 1e3
    Ry = B.FY_F24 * TW * (5 * K_HEB + lb)
    Rc = 0.80 * TW ** 2 * (1 + 3 * (lb / D_HEB) * (TW / TF) ** 1.5) * np.sqrt(200000 * B.FY_F24 * TF / TW)
    return dict(dcr=max(R / Ry, R / (0.75 * Rc)), R=R, Rk=Rk, Mk=0.0, lb=lb, Ry=Ry, Rc=Rc, uy=R / Ry, uc=R / (0.75 * Rc))


def pares_colineales(R, claves):
    """Agrupa las barras en pares colineales (direcciones opuestas)."""
    ks = list(claves); out = []
    while ks:
        a = ks.pop(0)
        j = min(ks, key=lambda k: R[a]['dir'] @ R[k]['dir'])
        ks.remove(j); out.append((a, j))
    return out
