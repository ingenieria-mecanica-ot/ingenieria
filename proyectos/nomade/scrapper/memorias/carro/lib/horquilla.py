"""Placa EN2 de la horquilla del redler (NC-14): flexión fuera del plano por el empuje Y a lo largo del pasador y por la excentricidad
de la fuerza del plano entre EN1 y la junta con la placa del fabricante. Ejes locales de EN2: t (perpendicular a los nervios) y a (a lo largo
de los nervios), origen en el pasador. Contorno, bulones y nervios medidos en el STEP V8.
Se recorre toda línea recta entre el pasador y el primer bulón que toca (15 a 165 grados). Capacidad: AISC 360-22 F11/F9, menor entre Mp y 1,6 My;
interacción del Manual AISC ec. 9-1 (momento fuera del plano, momento en el plano y axil)."""
import math, pickle, numpy as np
FY = 235.0
TT = np.array([.8660254, 0, .5]); AA = np.array([-.5, 0, .8660254]); YY = np.array([0, 1., 0])
H = np.array([(68.8, 151.8), (168.8, 151.8), (68.8, 251.8), (168.8, 251.8)]); HC = H.mean(0); HR = H - HC
P = np.array([[206, 104], [202, 100], [32, -39], [-21, -45], [-50, 0], [-50, 194], [-47, 209], [-17, 286], [6, 302], [193, 302], [210, 293], [232, 264], [253, 262], [264, 257], [269, 246], [269, 158], [253, 142]], float)
CAD = [(-38., ((2, 0), (2.1, 7), (8, 20), (58, 57), (67, 60), (137, 60), (146, 57), (195, 20), (202, 0))), (38., ((2, 0), (2.1, 7), (8, 20), (58, 57), (67, 60), (137, 60), (146, 57), (195, 20), (202, 0)))]
TN = 15.88


def fuerza(D, i, R):
    """Fuerza sobre EN2 en ejes RISA, con +Y hacia afuera del carro en los dos lados."""
    s = D['S'][R][i, 4]; F = -np.array([s[2], -s[1], s[0]]); return F if R == 'RPD' else F * np.array([1, -1, 1])


def bulones(F, exc):
    """Tracción y corte por bulón, método elástico (Manual AISC 15.ª, parte 7). F: fuerza sobre EN2 en el eje del pasador, a la distancia
    exc (plano de EN1 a la cara de contacto con la placa del fabricante). T > 0: EN2 se despega hacia afuera."""
    N, Ft, Fa = F @ YY, F @ TT, F @ AA; d = -HC; J = (HR ** 2).sum(); M = d[0] * Fa - d[1] * Ft
    v = np.c_[Ft / 4 - M * HR[:, 1] / J, Fa / 4 + M * HR[:, 0] / J]
    T = N / 4 + (N * d[1] + exc * Fa) * HR[:, 1] / (HR[:, 1] ** 2).sum() + (N * d[0] + exc * Ft) * HR[:, 0] / (HR[:, 0] ** 2).sum()
    return T, np.linalg.norm(v, axis=1)


def seccion(th, t, nerv, d=None):
    """Línea con normal a th grados por el bulón más cercano: distancia al pasador, ancho neto, Z y S con los nervios que cruza."""
    n = np.array([math.cos(th), math.sin(th)]); d0 = (H @ n).min()
    if d is None and d0 <= 60: return None
    d = d or d0
    s = np.arange(-400, 400, .1); Q = d * n + s[:, None] * np.array([-n[1], n[0]]); x, y = Q.T; ins = np.zeros(len(s), bool)
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % len(P)]
        if y1 != y2: ins ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    pl = ins.copy()
    for h in H: pl &= np.hypot(x - h[0], y - h[1]) >= 11
    hh = np.zeros(len(s))
    for t0, pf in nerv: a = np.array(pf, float); hh = np.maximum(hh, np.where(ins & (abs(x - t0) < TN / 2), np.interp(y, a[:, 0], a[:, 1], 0, 0), 0))
    b = pl.sum() * .1; zs = np.arange(.25, t + 80, .5); w = np.where(zs < t, b, (hh[:, None] > zs - t).sum(0) * .1); A = w.sum() * .5
    if not A: return None
    yg = (w * zs).sum() * .5 / A; I = (w * (zs - yg) ** 2).sum() * .5; top = max(t, zs[w > 0].max() + .25); zp = zs[(np.cumsum(w) * .5 >= A / 2).argmax()]
    Mn = max(b * t * t / 4, min((w * abs(zs - zp)).sum() * .5, 1.6 * I / max(top - yg, yg)))
    xs = s[pl]; sc = xs.mean(); Zp = abs(xs - np.median(xs)).sum() * .1 * t      # módulo plástico en el plano, chapa sola
    return dict(th=math.degrees(th), d=d, b=b, A=A, Z=Mn, hn=hh.max(), sc=sc, Zp=Zp)


def en2(F, t, nerv, exc0=12.9375, secs=None, fy=FY):
    """Peor línea: M = Y d + (fuerza normal a la línea en el plano) x (excentricidad de EN1 al centro de EN2)."""
    best = None; e = exc0 + t / 2
    for s in secs or secciones(t, nerv):
        n = math.cos(math.radians(s['th'])) * TT + math.sin(math.radians(s['th'])) * AA; Fn = F @ n; M = abs((F @ YY) * s['d'] - Fn * e)
        tg = -math.sin(math.radians(s['th'])) * TT + math.cos(math.radians(s['th'])) * AA; Mp = abs((F @ tg) * s['d'] - Fn * s['sc'])   # momento en el plano
        T = abs((F @ tg) * e - (F @ YY) * s['sc']); Vq = math.hypot(F @ tg, F @ YY)                                   # torsión en la línea y corte
        u = M * 1e3 / (.9 * fy * s['Z']) + Mp * 1e3 / (.9 * fy * s['Zp']) + (abs(Fn) * 1e3 / (.9 * fy * s['A'])) ** 2 + (Vq * 1e3 / (.6 * fy * s['A']) + T * 1e3 / (.9 * .6 * fy * s['b'] * t * t / 2)) ** 2
        if best is None or u > best['u']: best = dict(s, u=u, M=M, Mp=Mp, Fn=Fn, cap=.9 * fy * s['Z'] / 1e6, e=e)
    return best


def secciones(t, nerv): return [s for s in (seccion(math.radians(k), t, nerv) for k in range(15, 166, 3)) if s]


if __name__ == '__main__':
    import calc_nudos as C
    D = pickle.load(open(C.AQ.parent / 'datos/P.pkl', 'rb')); N3 = lambda a, b, h=60.: (118.8, ((a, 0), (a + .1, 20), (a + 40, h), (b - 40, h), (b, 20), (b + .1, 0)))
    ext = lambda t0, b: (t0, ((2, 0), (2.1, 7), (8, 20), (58, 57), (67, 60), (b - 50, 60), (b, 20), (b + .1, 0)))
    for nom, t, nv in (('CAD', 15.88, CAD), ('CAD 25,4', 25.4, CAD), ('sin nerv 25,4', 25.4, []), ('+N3', 15.88, CAD + [N3(45, 290)]), ('+N3 19', 19.05, CAD + [N3(45, 290)]), ('mover 38 a 118,8', 15.88, [CAD[0], N3(45, 290)]), ('+N3 y ext', 15.88, [ext(-38, 270), ext(38, 270), N3(45, 290)]), ('ext', 15.88, [ext(-38, 270), ext(38, 270)])):
        S = secciones(t, nv); r = max((en2(fuerza(D, i, R), t, nv, secs=S) | dict(lc=C.LC[l].strip(' "'), R=R) for i, l in enumerate(D['LC']) if C.caso(l) for R in ('RPI', 'RPD')), key=lambda z: z['u'])
        print(f"{nom:18s}", {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else v) for k, v in r.items()})
