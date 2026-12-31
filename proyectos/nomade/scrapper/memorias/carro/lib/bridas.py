"""Bridas del carro a la testera (UC-01, UC-02, UC-03): placa BR1-G 220×164×12.7 con 4 M16 roscados en la base BR1-UT.
Geometría: STEP del 30 dic 2026. Fuerzas: RISA V20, en el extremo de la barra, trasladadas al plano de la junta.
AISC 360-22 J3 (bulones), J2 (filetes), J4 y F11 (placa); reparto elástico del grupo. Uso: python3 bridas.py"""
import json, pickle, math
import numpy as np
import calc_nudos as C
B, V = C.B, C.V
BX, BY = 58.0, 82.0                                                      # semidistancias de bulones [mm]
TP, W, L_ = 12.7, 164.0, 220.0                                           # placa BR1-G, 1/2″ F-24
AB, AS = math.pi * 16 ** 2 / 4, 157.0                                    # M16×2
FNT, FNV = 620.0, 372.0                                                  # tabla J3.2, Grupo 120 (8.8), rosca en el plano de corte
TB = 91.0                                                                # tabla J3.1M, M16 Grupo 120 [kN]
# barra, nudo, centro de la junta (RISA mm), ejes de la placa (x corto 164, y largo 220) y normal hacia la barra
U = {'UC-01': [('M21', 'N13', (750, 612.5, 2473)), ('M22', 'N68', (750, -612.5, 2473)), ('M6', 'N11', (-750, 612.5, 2473)), ('M5', 'N67', (-750, -612.5, 2473))],
     'UC-02': [('M120', 'N11', (-858, 612.5, 2336)), ('M121', 'N67', (-858, -612.5, 2336))],
     'UC-03': [('M169', 'N4', (750, 1103.3, 2473)), ('M170', 'N72', (750, -1103.3, 2473)), ('M171', 'N3', (-750, 1103.3, 2473)), ('M172', 'N71', (-750, -1103.3, 2473))]}
EJ = {'UC-01': ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 'UC-02': ((0, 0, 1), (0, 1, 0), (-1, 0, 0)), 'UC-03': ((1, 0, 0), (0, 1, 0), (0, 0, 1))}
TUT = {'UC-01': 28.58, 'UC-02': 22.23, 'UC-03': 28.58}                   # base roscada BR1-UT
TT = {'UC-01': 6.35, 'UC-02': 4.76, 'UC-03': 6.35}                       # chapa de la testera bajo la base
HT = 6.35                                                                # cateto tubo-placa (D-146: la pieza más delgada)
DB = {'UC-01': math.hypot(BX - 40, BY - 40), 'UC-02': math.hypot(BX - 40, BY - 40), 'UC-03': BX - 9.52 / 2}      # brazo del bulón a la esquina del tubo o a la cara de la cartela
AN = {'UC-01': 2 * DB['UC-01'], 'UC-02': 2 * DB['UC-01'], 'UC-03': L_ / 2 - BY + DB['UC-03']}                     # ancho de placa que trabaja (45°, hasta el borde)
G16 = [(1008.3, 2485.6), (1198.3, 2485.6), (1198.3, 2500.6), (1062.7, 2617.7), (976.1, 2534.6), (1008.3, 2500.6)]  # contorno de la cartela G16 (Y, Z), medido en el STEP


def fuerzas(M, uc, m, n, c, lc):
    """Acción de la barra sobre la placa: V en x, y; N (+ despega) y momentos en el centro de la junta."""
    b, v, Fg, Mg = M.ext(lc, m, n); r = (np.array(M.D['N'][n]) - np.array(c)) / 1000; Mc = Mg + np.cross(r, Fg); x, y, z = map(np.array, EJ[uc])
    return {k: float(a) for k, a in dict(Vx=Fg @ x, Vy=Fg @ y, N=Fg @ z, Mx=Mc @ x, My=Mc @ y, T=Mc @ z).items()}


def bulones(f):
    """[(x, y, tracción, Vx, Vy)] por bulón [mm, kN]; la compresión queda con signo negativo."""
    J = 4 * (BX ** 2 + BY ** 2) / 1e3; o = []
    for sx in (1, -1):
        for sy in (1, -1):
            o.append((sx * BX, sy * BY, f['N'] / 4 + f['Mx'] * sy / (4 * BY / 1e3) - f['My'] * sx / (4 * BX / 1e3), f['Vx'] / 4 - f['T'] * sy * BY / J, f['Vy'] / 4 + f['T'] * sx * BX / J))
    F = np.array(o); assert np.allclose([F[:, 2].sum(), F[:, 3].sum(), F[:, 4].sum(), (F[:, 1] * F[:, 2]).sum() / 1e3, -(F[:, 0] * F[:, 2]).sum() / 1e3, (F[:, 0] * F[:, 4] - F[:, 1] * F[:, 3]).sum() / 1e3], [f[k] for k in ('N', 'Vx', 'Vy', 'Mx', 'My', 'T')])
    return F


def rect(f, a, b):
    """Filete perimetral de un rectángulo a × b [mm]: fuerza por largo en la esquina más cargada [N/mm]."""
    L = 2 * (a + b); Ix, Iy = b ** 3 / 6 + a * b * b / 2, a ** 3 / 6 + b * a * a / 2; J = Ix + Iy; o = []
    for x in (a / 2, -a / 2):
        for y in (b / 2, -b / 2):
            o.append((x, y, f['Vx'] * 1e3 / L - f['T'] * 1e6 * y / J, f['Vy'] * 1e3 / L + f['T'] * 1e6 * x / J, f['N'] * 1e3 / L + f['Mx'] * 1e6 * y / Ix - f['My'] * 1e6 * x / Iy))
    q = np.array(o); i = int(np.linalg.norm(q[:, 2:], axis=1).argmax())
    return dict(q=float(np.linalg.norm(q[i, 2:])), i=i, x=q[i, 0], y=q[i, 1], qx=q[i, 2], qy=q[i, 3], qz=q[i, 4], L=L, Ix=Ix, Iy=Iy, J=J, v=q[:, 2:], a=a, b=b)


def verificar(uc, f):
    """{chequeo: dict con dcr, demanda, capacidad y lo que usa la memoria}"""
    q = bulones(f); it, iv = int(q[:, 2].argmax()), int(np.hypot(q[:, 3], q[:, 4]).argmax()); T, Vb = max(float(q[it, 2]), 0.0), float(np.hypot(*q[iv, 3:])); r = {}; b = dict(T=T, V=Vb, it=it, iv=iv, B=q)
    frv = Vb * 1e3 / AB; Fnt = min(1.3 * FNT - FNT / (.75 * FNV) * frv, FNT); ch = lambda k_, de, ca, un, **x: r.__setitem__(k_, dict(b, dem=de, cap=ca, u=un, dcr=de / ca, **x))
    ch('bulón a tracción con corte', T, .75 * Fnt * AB / 1e3, 'kN', frv=frv, Fnt=Fnt); ch('bulón a corte', Vb, .75 * FNV * AB / 1e3, 'kN')
    ch('deslizamiento de la junta', Vb, .30 * 1.13 * TB * (1 - T / (1.13 * TB)), 'kN')
    d, w = DB[uc], AN[uc]; ch('flexión de la placa', T * d / 1e3, .9 * B.FY_F24 * w * TP ** 2 / 4 / 1e6, 'kN·m', d=d, w=w, sig=6 * T * 1e3 * d / (w * TP ** 2), tau=Vb * 1e3 / (w * TP))
    lc = min(W / 2 - BX, L_ / 2 - BY) - 9; Rn = min(1.2 * lc * TP * B.FU_F24, 2.4 * 16 * TP * B.FU_F24) / 1e3; ch('aplastamiento y desgarro en la placa', Vb, .75 * Rn, 'kN', lc=lc)
    Le = min(TUT[uc] - 4.0, 16.0); ch('barrido de la rosca en la base', T, .75 * .6 * B.FU_F36 * .875 * math.pi * 16 * Le / 1e3, 'kN', Le=Le)
    if uc != 'UC-03':
        g = rect(f, 80, 80); x = V.filete(g['q'], HT, f['cs'], Fy_base=B.FY_TUBO); r['filete tubo-placa'] = dict(x, g=g, dem=g['q'], cap=x['phiRn'], u='N/mm', h=HT)
        ch('pared del tubo junto al filete', g['q'], .75 * .6 * B.FU_TUBO * B.K_T * 6.35, 'N/mm', g=g)
    g = rect(f, W, L_); h = TT[uc]; x = V.filete(g['q'], h, f['cs'], Fy_base=B.FY_F24); r['filete base-testera'] = dict(x, g=g, dem=g['q'], cap=x['phiRn'], u='N/mm', h=h)
    ch('chapa de la testera junto al filete', g['q'], .75 * .6 * B.FU_F24 * TT[uc], 'N/mm', g=g)
    return r


def cartela(M, m, n, t=9.53):
    """Cartela G16 del pie de la diagonal como cartela de un solo borde soldado (calc_nudos): (ficha, cartela)."""
    X, _, _ = M.D['N'][n]; s = 1 if M.D['N'][n][1] > 0 else -1; P = [(X, s * y, z) for y, z in G16]; a = M.barras[(m, n)]['dir']; pm = np.array([X, s * (976.1 + 1062.7) / 2, (2534.6 + 2617.7) / 2])
    g = dict(id=f'G16|{n}|{m}', pieza='G16', barra=m, nodo=n, t=t, Lov=55.0, P=P, n=(1, 0, 0), punta=list(pm - 55 * a), apoyos=[dict(p=(X, s * 1008.3, 2485.6), q=(X, s * 1198.3, 2485.6), B=80, L=190, barra='BR1-G', trans=False)])
    return g, C.armar_cartela(M, g)[0]


def eval_g16(M, g, c, lc, cs):
    ap, c.ap = c.ap, []
    try: r = C.eval_cartela(M, c, None, g, lc, cs)
    finally: c.ap = ap
    _, v, F, Mo = M.ext(lc, g['barra'], g['nodo']); ac = c.accion(v, F, Mo); ac['M0'] = Mo; f = C.borde_unico(c, ac, HT, cs); f['ac'] = ac
    r['filetes, apoyo en BR1-G'] = f; r['borde de la chapa, apoyo en BR1-G'] = dict(f['det'], dcr=f['borde']); r['pared junto al filete, apoyo en BR1-G'] = c.metal_base(f['qpk'], dict(t=TP, Fu=B.FU_F24))
    return r


def correr(M, uc):
    """{chequeo: (dcr, barra, nudo, LC, acción, detalle)} en la peor combinación, y la acción por barra de todas."""
    best = {}
    for m, n, c in U[uc]:
        gc = cartela(M, m, n) if uc == 'UC-03' else None
        for lc in M.D['LC']:
            cs = C.caso(lc)
            if not cs: continue
            f = dict(fuerzas(M, uc, m, n, c, lc), cs=cs); r = verificar(uc, f)
            if gc: r.update({'G16|' + k: x for k, x in eval_g16(M, *gc, lc, cs).items()})
            for k, x in r.items():
                if x['dcr'] > best.get(k, (-1,))[0]: best[k] = (float(x['dcr']), m, n, lc, f, x)
    return best


if __name__ == '__main__':
    D = pickle.load(open(C.AQ.parent / 'datos/P.pkl', 'rb')); M = C.Modelo(D, json.loads((C.AQ.parent / 'datos/uniones.json').read_text()))
    for uc in U:
        print(uc)
        for k, x in sorted(correr(M, uc).items(), key=lambda z: -z[1][0]): print('  ', k, round(x[0], 3), x[1], C.LC[x[3]].strip(' "'), {a: round(b, 2) for a, b in x[4].items() if a != 'cs'})
