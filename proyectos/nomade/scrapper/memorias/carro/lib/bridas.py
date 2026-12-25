"""Bridas del carro a la testera (UC-01, UC-02, UC-03): placa BR1-G 220×164×15,88 con 4 M16 roscados en la base BR1-UT.
Geometría: STEP V8 del 24 dic 2026. Fuerzas: RISA V15 Pistones en el extremo de la barra, trasladadas al plano de la junta.
AISC 360-22 J3 (bulones), J2 (filetes), J4 (placa); reparto elástico del grupo. Uso: python3 bridas.py"""
import sys, json, pickle, math
import numpy as np
import calc_nudos as C, aisc as mt
import fatiga as F
B, V = C.B, C.V
BX, BY = 58.0, 82.0                                                      # semidistancias de bulones [mm]
TP, W, L_ = 15.88, 164.0, 220.0                                          # placa BR1-G
AB, AS = math.pi * 16 ** 2 / 4, 157.0                                    # M16×2
FNT, FNV = 620.0, 372.0                                                  # tabla J3.2, Grupo 120 (8.8), rosca en el plano de corte
TB = 91.0                                                                # tabla J3.1M, M16 Grupo 120 [kN]
HF = 5.0                                                                 # filete [mm]
# barra, nudo, centro de la junta (RISA mm), ejes de la placa (x corto 164, y largo 220) y normal hacia la barra, t de la base
U = {'UC-01': [('M21', 'N13', (750, 612.5, 2473)), ('M22', 'N68', (750, -612.5, 2473)), ('M6', 'N11', (-750, 612.5, 2473)), ('M5', 'N67', (-750, -612.5, 2473))],
     'UC-02': [('M120', 'N11', (-860, 612.5, 2336)), ('M121', 'N67', (-860, -612.5, 2336))],
     'UC-03': [('M169', 'N4', (750, 1103, 2473)), ('M170', 'N72', (750, -1103, 2473)), ('M171', 'N3', (-750, 1103, 2473)), ('M172', 'N71', (-750, -1103, 2473))]}
EJ = {'UC-01': ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 'UC-02': ((0, 0, 1), (0, 1, 0), (-1, 0, 0)), 'UC-03': ((1, 0, 0), (0, 1, 0), (0, 0, 1))}
TUT = {'UC-01': 28.58, 'UC-02': 22.23, 'UC-03': 22.23}


def fuerzas(M, uc, m, n, c, lc):
    """Acción de la barra sobre la placa: V en x, y; N (+ despega) y momentos en el centro de la junta."""
    b, v, Fg, Mg = M.ext(lc, m, n); r = (np.array(M.D['N'][n]) - np.array(c)) / 1000; Mc = Mg + np.cross(r, Fg); x, y, z = map(np.array, EJ[uc])
    return dict(Vx=Fg @ x, Vy=Fg @ y, N=Fg @ z, Mx=Mc @ x, My=Mc @ y, T=Mc @ z)


def bulones(f):
    """Tracción (sin contar el apoyo) y corte por bulón [kN]"""
    o = []
    for sx in (1, -1):
        for sy in (1, -1):
            t = f['N'] / 4 + f['Mx'] * sy / (4 * BY / 1000) - f['My'] * sx / (4 * BX / 1000); J = 4 * (BX ** 2 + BY ** 2) / 1e6
            v = np.hypot(f['Vx'] / 4 - f['T'] * sy * BY / 1000 / J, f['Vy'] / 4 + f['T'] * sx * BX / 1000 / J); o.append((t, v))
    return np.array(o)


# pie de la diagonal (UC-03), medido en el STEP: cartela PL 9,52 en el plano YZ, borde soldado a BR1-G de 190, tubo ranurado con 55 de solape;
# nervios PL 9,53 × 65 × 80 a los dos lados, que no se cuentan en la resistencia (lado seguro)
PIE = dict(t=9.52, L=190.0, Lov=55.0, h=HF, cap=6.35)
TT = {'UC-01': 6.35, 'UC-02': 4.76, 'UC-03': 6.35}                       # chapa de la testera bajo la base; en UC-03 el STEP tiene 12,7: lado seguro


def pie(f):
    F3 = np.array([f['Vx'], f['Vy'], f['N']]) * 1e3; P = np.linalg.norm(F3); g = PIE; r = {}; tb = B.K_T * 6.35
    Ag = mt.area_tubo_cuadrado(80, tb, 12.7); U_ = mt.U_tubo_ranurado(80, tb, g['t'], g['Lov']); R = mt.traccion_rotura_ranurado(B.FU_TUBO, Ag, tb, g['t'] + 1, U_['U'])
    r['pie: tubo ranurado, rotura con arrastre de corte'] = P / 1e3 / R['phiRn']
    r['pie: filetes tubo-cartela'] = V.filete(P / (4 * g['Lov']), g['h'], f['cs'], Fy_base=B.FY_TUBO)['dcr']
    r['pie: pared del tubo junto al filete'] = P / (4 * g['Lov']) / (.75 * .6 * B.FU_TUBO * tb)
    w = 80 + 2 * g['Lov'] * math.tan(math.radians(30)); r['pie: cartela, ancho de Whitmore'] = P / (.9 * B.FY_F24 * w * g['t'])
    Mw = abs(f['Mx'] + f['Vy'] * TP / 1e3) * 1e6                         # momento en el plano de la cartela, llevado de la junta a la cara de arriba de la placa
    q = math.hypot(math.hypot(F3[0], F3[1]) / (2 * g['L']), abs(F3[2]) / (2 * g['L']) + Mw / (2 * g['L'] ** 2 / 6)); r['pie: filetes cartela-placa BR1-G'] = V.filete(q, g['h'], f['cs'], Fy_base=B.FY_F24)['dcr']
    fe = math.pi ** 2 * 2e5 / (1.2 * 64 / (g['t'] / 12 ** .5)) ** 2; r['pie: cartela a pandeo'] = P / (.9 * .658 ** (B.FY_F24 / fe) * B.FY_F24 * w * g['t'])
    r['pie: cartela junto al filete'] = 2 * q / (.75 * .6 * B.FU_F24 * g['t'])
    r['_U'], r['_An'] = U_['U'], R['An']; r['_w'] = w
    return r


def pie_fat(f):
    """Tensiones de servicio [MPa] del pie, con signo del axil (+ tracción: la barra despega la placa)."""
    F3 = np.array([f['Vx'], f['Vy'], f['N']]) * 1e3 / 1.5; P = np.linalg.norm(F3) * np.sign(f['N']); g = PIE; w = 80 + 2 * g['Lov'] * math.tan(math.radians(30))
    return {'pie: cartela en la punta del tubo': ('E', 'caso 4.1', P / (w * g['t'])), 'pie: tubo ranurado': ('E', 'caso 4.1', P / (mt.area_tubo_cuadrado(80, B.K_T * 6.35, 12.7) - 2 * (g['t'] + 1) * B.K_T * 6.35)),
            'pie: filetes tubo-cartela, garganta': ('F', 'caso 8.2', P / (4 * g['Lov'] * .707 * g['h'])), 'pie: filetes cartela-placa, garganta': ('F', 'caso 8.2', np.sign(f['N']) * math.hypot(math.hypot(F3[0], F3[1]) / (2 * g['L']), abs(F3[2]) / (2 * g['L']) + abs(f['Mx'] + f['Vy'] * TP / 1e3) * 1e6 / 1.5 / (2 * g['L'] ** 2 / 6)) / (.707 * g['h']))}


def verificar(uc, f):
    q = bulones(f); T, Vb = q[:, 0].max(), q[:, 1].max(); T = max(T, 0.0); r = {}
    frv = Vb * 1e3 / AB; Fnt = min(1.3 * FNT - FNT / (.75 * FNV) * frv, FNT)
    r['bulón a tracción con corte'] = T / (.75 * Fnt * AB / 1e3); r['bulón a corte'] = Vb / (.75 * FNV * AB / 1e3)
    d = math.hypot(BX - 40, BY - 40)                                     # de la esquina del tubo al bulón
    r['flexión de la placa en la esquina del tubo'] = T * 1e3 * d / (.9 * B.FY_F24 * 2 * d * TP ** 2 / 4)
    lc_ = min(W / 2 - BX, L_ / 2 - BY) - 9; Rn = min(1.2 * lc_ * TP * B.FU_F24, 2.4 * 16 * TP * B.FU_F24)
    r['aplastamiento y desgarro en la placa'] = Vb * 1e3 / (.75 * Rn)
    Le = TUT[uc] - 4.0                                                   # rosca útil
    r['barrido de la rosca en la base'] = T * 1e3 / (.75 * .6 * B.FU_F36 * .875 * math.pi * 16 * min(Le, 16))
    fs = [((-40, -40, 0), (40, -40, 0)), ((40, -40, 0), (40, 40, 0)), ((40, 40, 0), (-40, 40, 0)), ((-40, 40, 0), (-40, -40, 0))]
    F3 = np.array([f['Vx'], f['Vy'], f['N']]) * 1e3; M3 = np.array([f['Mx'], f['My'], f['T']]) * 1e6
    if uc != 'UC-03':
        P, w = V.lineas(fs); qf = V.grupo(P, w, F3, M3)[0]; r['filete tubo-placa'] = V.filete(qf, HF, f['cs'], Fy_base=B.FY_TUBO)['dcr']
    P, w = V.lineas([((-82, -110, 0), (82, -110, 0)), ((82, -110, 0), (82, 110, 0)), ((82, 110, 0), (-82, 110, 0)), ((-82, 110, 0), (-82, -110, 0))])
    qb = V.grupo(P, w, F3, M3)[0]; r['filete base-testera'] = V.filete(qb, HF, f['cs'], Fy_base=B.FY_F24)['dcr']
    r['chapa de la testera junto al filete'] = qb / (.75 * .6 * B.FU_F24 * TT[uc])
    if uc == 'UC-03': r.update(pie(f))
    r['_T'], r['_V'] = T, Vb
    return r


if __name__ == '__main__':
    D = pickle.load(open(C.AQ.parent / 'datos/P.pkl', 'rb')); G = json.loads((C.AQ.parent / 'datos/uniones.json').read_text()); M = C.Modelo(D, G); out = {}
    for uc, L in U.items():
        best = {}; fat = []
        for m, n, c in L:
            S = []
            for lc in D['LC']:
                cs = C.caso(lc)
                if not cs: continue
                f = fuerzas(M, uc, m, n, c, lc); f['cs'] = cs; r = verificar(uc, f)
                for k, v in r.items():
                    if v > best.get(k, (-1,))[0]: best[k] = (float(v), m, C.LC[lc].strip(' "'), {a: round(float(z), 2) for a, z in f.items() if a != 'cs'})
                if lc in range(4, 14): S.append(bulones(f)[:, 0] / 1.5)
            S = np.array(S); fat.append((float((S.max(0) - S.min(0)).max()), float(S.max()), m))
        out[uc] = dict(best=best, fat=max(fat)); print(uc, max(fat))
        for k, v in sorted(best.items(), key=lambda z: -z[1][0]): print(f'   {k:46s} {v[0]:.3f}', v[1:])
    pickle.dump(out, open('/tmp/n24/bridas.pkl', 'wb'))
