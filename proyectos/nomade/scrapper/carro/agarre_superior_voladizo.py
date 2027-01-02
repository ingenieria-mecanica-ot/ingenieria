"""Agarre superior del cilindro sin rama interior ni separador: perno Ø40 soldado a EN7, en voladizo, igual que el pivote inferior. Seeger en la punta.
Fuerza: M131 y M132, RISA V28 Pistón, ×ν de una sola combinación (61.0 kN, III-5a). Resistencia AISC 360-22 con las fórmulas de memorias/carro/lib (pivotes.py, horquilla.py).
Contorno de EN7: STEP V9 (datos-cad19/contornos_agarres_v9.json). Uso: python3 agarre_superior_voladizo.py [N kN] [espesor EN7 mm] [F-24|F-36]"""
import sys, json, math, pathlib
import numpy as np
AQUI = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI.parent / 'memorias/carro/lib'))
import pivotes as P, horquilla as Q
N = float(sys.argv[1]) if len(sys.argv) > 1 else 61.0
TE = float(sys.argv[2]) if len(sys.argv) > 2 else 22.23
AC = sys.argv[3] if len(sys.argv) > 3 else 'F-24'
FY, FU = {'F-24': (235., 360.), 'F-36': (355., 490.)}[AC]              # F-24 hasta 16 mm 235; de 16 a 40 mm rige 225 (U 500-42)
if AC == 'F-24' and TE > 16: FY = 225.
if AC == 'F-36' and TE > 16: FY = 345.
DN = 4.8                                                                # rango del caso I sin ν (cilindro_sin_traba.py)
XE, XO, DS = 625.4, 609.5, 40.0                                         # cara de EN7 sobre el anclaje, eje del ojo, perno
SUP, INF = np.array([1870.55, 210.0]), np.array([1440.0, -255.0]); BUL = np.array([[1911.25, 459.3], [1961.25, 545.9], [1997.85, 409.3], [2047.85, 495.9]])
e = (SUP - INF) / np.linalg.norm(SUP - INF)
loc = lambda q: np.c_[(np.atleast_2d(q)[:, 1] - 210) * Q.TT[0] + (np.atleast_2d(q)[:, 0] - 1870.55) * Q.TT[2], (np.atleast_2d(q)[:, 1] - 210) * Q.AA[0] + (np.atleast_2d(q)[:, 0] - 1870.55) * Q.AA[2]]
C = json.load(open(AQUI / 'datos-cad19/contornos_agarres_v9.json'))
Q.P = loc(max(next(o for o in C if 'EN7' in o['n'])['w'], key=lambda w: np.ptp(np.array(w)[:, 0])))
Q.H = loc(BUL); Q.HC = Q.H.mean(0); Q.HR = Q.H - Q.HC
R = {}
F = -N * np.array([e[1], 0, e[0]])                                      # tira de EN7 hacia la torre; ejes RISA X = z del STEP, Z = y del STEP
# 1) perno en voladizo: del centro del ojo al centro de la soldadura, como pivotes.pv
ar = math.pi * DS ** 2 / 4; Mp = .9 * P.FYP * min(DS ** 3 / 6, 1.6 * math.pi * DS ** 3 / 32); m = N * (XE + 6 - XO)
R['perno, flexión'] = m * 1e3 / Mp; R['perno, corte'] = N * 1e3 / (.75 * .563 * P.FUP * ar)
# 2) cordones del perno a EN7: chaflán de 12 a 45° del lado del ojo (garganta 9) y filete de 10 afuera
th = np.arange(0, 360, 4) * math.pi / 180; r = DS / 2
p = np.array([(r * math.cos(a), y, r * math.sin(a)) for y in (XE + 6, XE + TE) for a in th]); w = np.full(len(p), 2 * math.pi * r / len(th))
def q_cord(G): return P.V.grupo(p, w, G * 1e3, np.cross(np.array([0, XO, 0]) - np.array([0, XE + (6 + TE) / 2, 0]), G * 1e3))[0]
R['cordones del perno a EN7'] = q_cord(F) / 7.07 / (.75 * .6 * 482)
# 3) EN7: toda línea entre el perno y el primer bulón
SP = [s for k in range(0, 181, 5) for d in (30, 35, 45, 55, 70, 90, 110, 130) if d < (Q.H @ np.array([math.cos(math.radians(k)), math.sin(math.radians(k))])).min() if (s := Q.seccion(math.radians(k), TE, [], d))]
SB = [s for k in range(0, 181, 3) if (s := Q.seccion(math.radians(k), TE, [])) and s['d'] > 60]
b1, b2 = (Q.en2(F, TE, [], XE - XO, s, FY) for s in (SP, SB))
R['EN7, entre el perno y los bulones'] = b1['u']; R['EN7, línea del primer bulón'] = b2['u']
# 4) bulones: aplastamiento y corte, y deslizamiento (J3.8, superficie clase A, μ 0.30, 179 kN)
T, v = Q.bulones(F, XE - XO)
for a, b in zip(np.maximum(T, 0), v):
    for k, u in P.m20(b, a, 15.87).items(): R[k] = max(R.get(k, 0), u)
R['deslizamiento (clase A)'] = max(b / (.3 * 1.13 * 179 * (1 - max(a, 0) / (1.13 * 179))) for a, b in zip(T, v))
if __name__ == '__main__':
    print(f'N {N} EN7 {TE} {AC} Fy {FY:.0f}')
    for k, u in sorted(R.items(), key=lambda z: -z[1]): print(f'  {u:.2f} {k}')
    print('  peor línea', {k: round(float(b1[k]), 1) for k in ('th', 'd', 'b', 'M', 'Mp', 'Fn')})
    f = F / N * DN; W = math.pi * DS ** 3 / 32
    lin = max(abs(f @ (math.cos(math.radians(s['th'])) * Q.TT + math.sin(math.radians(s['th'])) * Q.AA)) * 1e3 * ((XE - XO + TE / 2) * 6 / s['b'] / TE ** 2 + 1 / s['b'] / TE) for s in SP)
    print('  rangos de fatiga MPa: perno %.1f, EN7 %.1f, garganta %.1f' % (DN * (XE + 6 - XO) * 1e3 / W, lin, q_cord(f) / 7.07))
    assert abs(m - N * 21.9) < 1e-6
