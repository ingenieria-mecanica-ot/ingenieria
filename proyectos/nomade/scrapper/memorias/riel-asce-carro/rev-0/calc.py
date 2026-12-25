"""Memoria del cambio de riel del carro: ASCE 50, 55 o 60 con clip soldable, en lugar de la barra □2¼″ con topes y tope-grapas. Formato C.
Cargas: RISA V22 (Tensores y Pistón, 7 posiciones cada una), ../../_cargas-v22. Rueda: FEM 2.131 §4-2.4.1. Resistencia: AISC 360-22 F11, J10.2, J10.3,
J2.4. Fatiga del ala: ISO 5049-1 §7, t.18 casos 341 (K3), 441 y 444 (K4), t.21. Unidades: N, mm, MPa. Uso: python3 calc.py"""
import sys, json, lzma, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; M = HERE.parents[1]
sys.path[:0] = [str(M / '_formatoC'), str(M / 'rueda-riel-puente/rev-7'), str(HERE)]
from fc import fm, paso, chequeo, al, portada, documento
from fem_rueda import c1, c2, clase
from seccion_asce import TAB, prop
C = json.load(open(M / '_cargas-v22/carro.json')); H = json.load(lzma.open(M / '_cargas-v22/heb.json.xz'))
CV = json.load(open(M / 'fatiga-barras/rev-9/curvas_iso5049_t20_t21.json'))
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 or lc >= 97 else 1.2 if lc < 69 else 1.0
CASO = {'I': range(8, 18), 'II': [*range(18, 54), *range(97, 133)]}
RUEDA = {'M508': 'A (x−, z=+750)', 'M509': 'B (x−, z=−750)', 'M510': 'C (x+, z=−750)', 'M511': 'D (x+, z=+750)'}
FY, FEXX = 235.0, 480.0
# ---------------- rueda
D, B1, V, T_C, PL_D, PL_F = 200.0, 65.0, 20.0, 7207, 5.6, 7.2     # T.4-2.4.1.3: GGG 70 (Rm 700) 5,6; FORVIS 262 BHN 7,2
R_MAX, R_MIN = 7.94, 3.97                                         # canto superior: Harmer 5/16"; plano 5/32"
n_rpm, C1 = c1(V, 200); C2 = c2(T_C)
def media(cs):
    r = []
    for var in ('Tensores', 'Piston'):
        for w in RUEDA:
            v = [(C[p]['E'][w][str(l)]['I'][0] / NU(l), p, l) for p in C if p.endswith(var) for l in CASO[cs]]
            r.append(((max(min(v)[0], 0) + 2 * max(v)[0]) / 3, min(v)[0], max(v)[0], w, var, max(v)[1], max(v)[2]))
    return max(r)
PI, PII = media('I'), media('II')
def rueda(l, r, convexo=True):
    b = l - (4 / 3 if convexo else 2) * r
    q1, q2 = PII[0] * 1e3 / (b * D), PI[0] * 1e3 / (b * D)
    return dict(b=b, q1=q1, q2=q2, u1=q1 / (1.38 * PL_D), u2=q2 / (PL_D * C1 * C2), f1=q1 / (1.38 * PL_F), f2=q2 / (PL_F * C1 * C2), juego=B1 - l)
RU = {'□2¼″': rueda(57.15, 3.0, False)} | {k: rueda(p['HW'], R_MAX) for k, p in TAB.items()}
RUm = {k: rueda(p['HW'], R_MIN) for k, p in TAB.items()}
# ---------------- riel elegido y aleta
RI = 'ASCE 50'; P = TAB[RI]; SE = prop(P); HR, BR = P['H'], P['B']
BF, TF, TW, RF, HH = 120.0, 11.0, 6.5, 12.0, 120.0                # HEB 120 (STEP 10.03)
B_AS = {k: p['B'] + 75 for k, p in TAB.items()}                   # ancho mínimo de asiento del clip M12: pie + 75 (fabricante)
WA, TA, LA = 38.1, 12.7, 150.0                                    # aleta: planchuela 1½″ × ½″ × 150
B_TOT = BF + 2 * WA; Z_CL = 5 * math.sqrt(2); assert (B_TOT - B_AS[RI]) / 2 >= Z_CL   # entra el filete del clip (garganta 5)
PASO, X0, X_FIN, NK = 1025.0, 631.5, 10569.0, 10; X_J = 466.0       # X_J: par extra junto a la junta central
POS = [X_J] + [X0 + PASO * i for i in range(NK)] + [X_FIN]
RALA = [(69, 369), (1919, 2419), (3969, 4469), (6019, 6519), (8069, 8569), (10119, 10419), (10719, 10819)]   # chapas de cierre, STEP 16 dic
assert all(x + LA / 2 < a - 20 or x - LA / 2 > b + 20 for x in POS for a, b in RALA)
N_CL = 8 * len(POS); S_MAX = PASO
CAP_L = 65e3                                                      # clip M12, carga lateral máxima (fabricante)
XT, XC, XR = B_AS[RI] / 2, BR / 2, TW / 2 + RF                    # borde exterior del clip, canto del pie, pie del radio
# giro de traslación del carro: misma regla que la memoria de sujeción de la barra (criterio C-6)
RIEL = {'z = +750': ('M508', 'M511'), 'z = −750': ('M509', 'M510')}
TRAS = (14, 15, 42, 43, 44, 45, 121, 122, 123, 124)   # I-2 y II-2: carro en traslación
MU_T, T_V, B_E = 0.03, 1.5, 2.5                        # ISO 5049-1 §3.2.5 b); trocha y entre ejes del carro [m] (D-TR22)
EXC = tuple(range(8, 14)) + tuple(range(18, 42)) + tuple(range(97, 121))   # I-1, II-1 y II-1 _Roz: carro quieto excavando
def giro(p, lc):
    if lc not in TRAS + EXC: return 0.0
    e = {m: [x / NU(lc) for x in C[p]['E'][m][str(lc)]['I']] for m in ('M508', 'M509', 'M510', 'M511')}
    if lc in EXC:   # excavación: lo que el riel −750 pide en X pasa entero como par a las pestañas (criterio C-6)
        mn = RIEL['z = −750']
        return abs(sum(e[m][1] for m in mn)) * T_V / B_E * 1e3   # riel sin motores ni frenos (D-TR60): no sostiene nada
    sg = 1.0 if sum(v[1] for v in e.values()) >= 0 else -1.0
    mn = RIEL['z = −750']
    return abs(sum(e[m][1] for m in mn) + sg * MU_T * sum(e[m][0] for m in mn)) * T_V / B_E * 1e3   # N, sin ν

filas = []
for p in C:
    for w in RUEDA:
        for l, e in C[p]['E'][w].items():
            lc = int(l)
            if 93 < lc < 97: continue
            N, HL, HT = (x * 1e3 for x in e['I'][:3]); HT = abs(HT) + NU(lc) * giro(p, lc)
            T = max(0.0, (HT * HR - N * BR / 2) / BR)            # tirón en el canto del pie del lado de donde viene el empuje
            R = N + T if T > 0 else N                            # apoyo del pie
            ex = XC if T > 0 else (HT * HR / N if N > 0 else 0)  # brazo del apoyo al eje del alma
            filas.append(dict(p=p, w=w, lc=lc, N=N, H=HT, hg=NU(lc) * giro(p, lc), L=abs(HL), T=T, MC=R * max(0.0, ex - XR), nu=NU(lc), R=R, ex=ex))
G_H = max(filas, key=lambda f: f['H']); G_T = max(filas, key=lambda f: f['T']); G_C = max(filas, key=lambda f: f['MC']); G_N = max(filas, key=lambda f: f['N'])
T_I = max(f['T'] for f in filas if f['lc'] < 18)
G_L = max(((sum(abs(C[p]['E'][w][str(l)]['I'][1]) for w in par) * 1e3, p, l) for p in C for l in [*range(8, 94), *range(97, 133)] for par in (('M508', 'M511'), ('M509', 'M510'))))
# aleta: soldadura al canto del ala (tope de doble V, garganta = ala) y flexión del ala en el pie del radio
M_A = G_T['T'] * (XT - BF / 2); S_A = LA * TF**2 / 6; E_H = TF / 2 + P['BT']; s_a = (M_A + G_T['H'] * E_H) / S_A + G_T['H'] / (LA * TF)
M_F = G_T['T'] * (XT - XR); B_F = LA + 2 * (BF / 2 - XR); s_f = M_F / (B_F * TF**2 / 6)
B_C = 2 * HR + 2 * (XC - XR); s_c = G_C['MC'] / (B_C * TF**2 / 6)
PHI_B = 0.90 * FY
K_D = TF + RF                                                     # distancia k del ala al pie del radio
R_Y = 1.00 * FY * TW * 5 * K_D; R_C = 0.75 * 0.80 * TW**2 * math.sqrt(2e5 * FY * TF / TW)   # J10-2 y J10-4 con l_b = 0
R_YP = 1.00 * FY * TW * 2.5 * K_D; R_CP = R_C / 2                  # a menos de d (J10-3) y de d/2 (J10-5a) de la punta o de la junta central
# riel entre clips
M_R = max(G_H['H'] * S_MAX / 4, G_H['H'] * X_J); s_r = M_R / SE['Sy']   # tramo simple; voladizo hasta la junta (eclisa sin momento)
# retén de la punta del riel: planchuela ¾″ × 60 a lo ancho, filete 6 en las dos caras largas
WR, LR, HRt = 6.0, 60.0, 20.0; TR = 19.05
fv = G_L[0] / (2 * LR * .707 * WR); fm_ = G_L[0] * HRt / ((TR + .707 * WR) * LR * .707 * WR); s_w = math.hypot(fv, fm_); R_W = 0.75 * 0.60 * FEXX
# fatiga longitudinal del ala con la aleta en su canto
A_H, WS, WW = 3277.0, 8.378e6 / 60, 3.17e6 / 60
def curva(k, sg, K):
    x, y = CV['kappa'], CV[f'C_{sg}_{K}']; k = max(-1, min(1, k)); i = next(i for i in range(len(x) - 1) if k <= x[i + 1]); return y[i] + (y[i + 1] - y[i]) * (k - x[i]) / (x[i + 1] - x[i])
DX = 56.0                                                         # x del CAD (desde la junta) = x de RISA + 56 (chapas de cierre: STEP contra RISA)
def fuerzas(p, x, z, l):
    """N, My y Mz del HEB en x: estación de RISA más cercana del mismo lado de la rueda, con Mz corregido por el corte que reporta RISA (dM/ds = −V)"""
    for m, v in H[p].items():
        a, c = v['xyzI'][0], v['xyzJ'][0]
        if abs(v['xyzI'][2] - z) > 1 or not min(a, c) <= x <= max(a, c): continue
        F, t, d = v['F'][str(l)], abs(x - a), abs(c - a) / 4
        ws = [abs(q[0] - a) for q in C[p]['coord'].values() if abs(q[2] - z) < 1 and min(a, c) <= q[0] <= max(a, c)]
        i = min(int(t / d), 3); js = [j for j in (i, i + 1) if not any(min(t, j * d) < w < max(t, j * d) for w in ws)] or [i]
        j = min(js, key=lambda j: abs(t - j * d)); q = t / d - i
        return m, F[j][0], F[i][4] * (1 - q) + F[i + 1][4] * q, F[j][5] - F[j][1] * (t - j * d) / 1e3
def fatiga(K, dxs, pos=None):
    out = []
    for var in ('Tensores', 'Piston'):
        PS = [p for p in H if p.endswith(var)]
        for x0 in pos or POS:
            for sx in (1, -1):
                for z in (750.0, -750.0):
                    for dx in dxs:
                        x = sx * (x0 - DX + dx); e = [f for p in PS for l in range(8, 18) for f in [fuerzas(p, x, z, l)] if f]
                        for sw in (1, -1):
                            v = [(-N * 1e3 / A_H + Mz * 1e6 / WS + sw * My * 1e6 / WW) / 1.5 for _, N, My, Mz in e]
                            if not v: continue
                            m = max(v, key=abs); o = min(v) if m > 0 else max(v); k = o / m; sD = curva(k, 't' if m > 0 else 'c', K)
                            out.append((abs(m) / sD, e[0][0], x, z, m, k, sD, var))
    return out
FP3, FP4, FC4 = fatiga('K3', (-LA / 2, LA / 2)), fatiga('K4', (-LA / 2, LA / 2)), fatiga('K4', (-20.0, 20.0))   # puntas de la aleta (341 / 441); extremos del filete del clip (444)
F3, F4, F5 = max(FP3), max(FP4), max(FC4)
FC3 = fatiga('K3', (-20.0, 20.0)); F6 = max(FC3); FT = max(fatiga('K3', (-100.0, 100.0), [550 + 1212.5 * n for n in range(9)]))   # filete del clip si fuera K3; topes ⅝″ × 200 de la barra (D-TR48), caso 344
N5 = len({(min(range(len(POS)), key=lambda i: abs(abs(f[2]) + DX - POS[i])), f[2] > 0, f[3]) for f in FC4 if f[0] > 1})
# flexión transversal del ala combinada con la tensión longitudinal del HEB, misma combinación, en el pie del radio
VM = []
for f in filas:
    x, _, z = C[f['p']]['coord'][f['w']]; g = fuerzas(f['p'], x, z, f['lc'])
    if not g: continue
    for st in (f['T'] * (XT - XR) / (B_F * TF**2 / 6), f['MC'] / (B_C * TF**2 / 6)):
        for sw in (1, -1):
            sx_ = -g[1] * 1e3 / A_H + g[3] * 1e6 / WS + sw * g[2] * 1e6 / WW * XR / (BF / 2)
            for sg in (1, -1): VM.append((math.sqrt(sx_**2 - sx_ * sg * st + st**2), sx_, sg * st, f))
G_V = max(VM, key=lambda v: v[0])
W50 = RU[RI]
CH = [('Rueda Demag, carga máxima (FEM, ec. 1)', W50['u1']), ('Rueda Demag, desgaste (FEM, ec. 2)', W50['u2']), ('Clip M12, empuje lateral (fabricante)', G_H['H'] / CAP_L),
      ('Soldadura de la aleta al canto del ala (AISC J2.4, F11)', s_a / PHI_B), ('Ala del HEB, tirón del clip (AISC F11)', s_f / PHI_B), ('Ala del HEB, apoyo del canto del pie (AISC F11)', s_c / PHI_B),
      ('Ala del HEB, transversal más longitudinal (von Mises)', G_V[0] / PHI_B), ('Alma del HEB bajo la rueda, fluencia (AISC J10.2)', G_N['N'] / R_YP), ('Alma del HEB bajo la rueda, aplastamiento (AISC J10.3)', G_N['N'] / R_CP),
      ('Riel entre clips, flexión lateral', s_r / PHI_B), ('Retén de la punta, filete (AISC J2.4)', s_w / R_W), ('Fatiga del ala en la punta de la aleta (ISO t.21, K3)', F3[0]), ('Fatiga del ala bajo el filete del clip (ISO t.21, K4)', F5[0])]
KG = {'hoy': dict(riel=25.64, z=57.15), **{k: dict(riel=p['kgm'], z=p['H']) for k, p in TAB.items()}}
KG_AL = N_CL * (WA * (LA - WA) * TA * 7.85e-6 + 0.33); L_T = 4 * 10.8
KG_TO = 64 * 15.875**2 * 200 * 7.85e-6
BZ_R, BZ_H, BZ_N = 100.0, HH / 2 + 57.15, HH / 2 + HR             # altura del empuje sobre el eje del HEB: RISA, hoy, propuesta
if __name__ == '__main__':
    for n, u in CH: print(f'{u:.2f} {n}')
    print('H', G_H, '\nT', G_T, '\nC', G_C, '\nN', G_N, '\nL', G_L, 'T_I', T_I); print('F6', F6, 'FT', FT); print('F3', F3, '\nF4', F4, '\nF5', F5, N5, len(POS) * 4, '\nVM', G_V); print({k: {a: round(b, 2) for a, b in v.items()} for k, v in RU.items()}); print('min', {k: round(v['u2'], 2) for k, v in RUm.items()})
    print('B_AS', B_AS, 'B_TOT', B_TOT, 'N', N_CL, 'kg', KG_AL, KG_TO, (P['kgm'] - 25.64) * L_T, S_MAX, s_r, s_a, s_f, s_c)
