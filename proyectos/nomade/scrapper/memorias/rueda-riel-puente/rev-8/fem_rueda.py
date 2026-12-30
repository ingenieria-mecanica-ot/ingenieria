"""Rueda de la testera del puente sobre riel A75: FEM 2.131/2.132 (1997) §4-2.4.1, ecuaciones leídas el 9 dic 2026 (pág. 4-20 a 4-25).
(1) Pmean,II/(b·D) <= pL·C1max·C2max = 1,38·pL   (C1max = 1,2; C2max = 1,15)
(2) Pmean,I /(b·D) <= pL·C1·C2
Pmean = (Pmin + 2·Pmax)/3 (4-2.4.1.1), con Pmin y Pmax de la misma rueda en el caso de carga que corresponde.
Cargas: reacciones de RISA V28 Pistón divididas por el ν de cada combinación (ISO 5049-1 método A, como en la Rev. 3)."""
import json, math, os
R = {p + '_35': dict(coord=q['coord'], R={n: {lc: f[1] for lc, f in v.items()} for n, v in q['R'].items()})
     for p, q in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../_cargas-v28/puente.json'))).items()}
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 or lc >= 97 else 1.2   # 97–132: caso II con −BLC 41 (V19_Roz)
CASO = {'I': range(8, 18), 'II': [*range(18, 54), *range(97, 133)], 'III': range(54, 69)}
b = 75 - 4 / 3 * 8          # A75 convexo: b = l - 4r/3 (FEM 4-2.4.1.2); l = 75, r = 8 (DIN 536-1, de la Rev. 2: SUPUESTO S4)
pL = 5.0                     # T.4-2.4.1.3: σR > 500 MPa (rueda SAE 1045, Rm 570 MPa SUPUESTO S5)
C2 = {'T0-T2': 1.25, 'T3-T5': 1.12, 'T6': 1.0, 'T7': 0.9, 'T8-T9': 0.8}   # T.4-2.4.1.5
T_LIM = [('T0', 0, 200), ('T1', 200, 400), ('T2', 400, 800), ('T3', 800, 1600), ('T4', 1600, 3200), ('T5', 3200, 6300),
         ('T6', 6300, 12500), ('T7', 12500, 25000), ('T8', 25000, 50000), ('T9', 50000, math.inf)]   # T.2-1.3.2 [h]
C1A = [(200, .66), (160, .72), (125, .77), (112, .79), (100, .82), (90, .84), (80, .87), (71, .89), (63, .91), (56, .92), (50, .94), (45, .96),
       (40, .97), (35.5, .99), (31.5, 1.0), (28, 1.02), (25, 1.03), (22.4, 1.04), (20, 1.06), (18, 1.07), (16, 1.09), (14, 1.1), (12.5, 1.11),
       (11.2, 1.12), (10, 1.13), (8, 1.14), (6.3, 1.15), (5.6, 1.16), (5, 1.17)]   # T.4-2.4.1.4.a [rpm, C1]
C1B = {200: {10: 1.09, 12.5: 1.06, 16: 1.03, 20: 1.0}, 250: {10: 1.11, 12.5: 1.09, 16: 1.06, 20: 1.03},
       315: {10: 1.13, 12.5: 1.11, 16: 1.09, 20: 1.06}}   # T.4-2.4.1.4.b [D mm][v m/min] -> C1 (leída 14/12)
def c1_tab_a(v, D):   # sin interpolar: fila tabulada de velocidad de giro igual o mayor (C1 menor, del lado seguro)
    n = v / (math.pi * D / 1000)   # v [m/min], D [mm] -> n [rpm]
    return n, [c for rpm, c in C1A if rpm >= n][-1]
def c1(v, D):   # T.4-2.4.1.4.b da C1 directo cuando D y v están tabulados; si no, tabla .a del lado seguro
    n, ca = c1_tab_a(v, D)
    return n, C1B.get(D, {}).get(v, ca)
def clase(T): return next(k for k, lo, hi in T_LIM if lo < T <= hi or (k == 'T0' and T <= hi))
def c2(T):
    k = clase(T); i = int(k[1])
    return C2['T0-T2'] if i <= 2 else C2['T3-T5'] if i <= 5 else C2['T6'] if i == 6 else C2['T7'] if i == 7 else C2['T8-T9']
def cargas():
    res = []
    for n in ('N1', 'N2', 'N392', 'N393'):
        for cp in ('35',):
            ps = [p for p in R if p.endswith('_' + cp)]
            d = {}
            for k, lcs in CASO.items():
                v = [R[p]['R'][n][str(lc)] / NU(lc) for p in ps for lc in lcs]
                d[k] = (min(v), max(v), (min(v) + 2 * max(v)) / 3)
            res.append(dict(n=n, cp=float(cp), **d))
    return res
def verificar(D, v, T):
    n, C1 = c1(v, D); C2v = c2(T)
    out = []
    for r in cargas():
        u1 = r['II'][2] * 1e3 / (b * D) / (1.38 * pL)
        u2 = r['I'][2] * 1e3 / (b * D) / (pL * C1 * C2v)
        out.append(dict(r, u1=u1, u2=u2))
    return dict(D=D, v=v, rpm=n, C1=C1, T=T, clase=clase(T), C2=C2v, filas=out,
                u1=max(o['u1'] for o in out), u2=max(o['u2'] for o in out))
if __name__ == '__main__':
    assert abs(c1(25, 300)[1] - 1.02) < 1e-9 and c2(30000) == 0.8 and c2(2000) == 1.12 and clase(1550) == 'T3'
    for r in cargas(): print(r['n'], r['cp'], {k: tuple(round(x, 1) for x in r[k]) for k in CASO})
    for D in (300, 250):
        for T in (30000, 15000, 10000, 5000, 2000):
            x = verificar(D, 25, T)
            print(f"D={D} v=25 n={x['rpm']:.1f} C1={x['C1']} T={T} {x['clase']} C2={x['C2']}  (1) {x['u1']:.3f}  (2) {x['u2']:.3f}")
