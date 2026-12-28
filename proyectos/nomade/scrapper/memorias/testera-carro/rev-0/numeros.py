"""Números de la memoria del cabezal de la testera del carro del redler (integrado al cajón, rueda Ø200).
Cargas: RISA V22 (rueda por rueda) y RISA V15 (cajón, misma combinación que su reacción). kN y mm salvo aclaración.
Resistencias AISC 360-22 (LRFD) contra esfuerzos xnu; rueda, eje y rodamientos CMAA 70-2015 sin nu. Uso: OPC=A|B python3 numeros.py
Opción A: reductor de eje hueco con brazo y tacos. Opción B: reductor de eje macizo con soporte y acople elástico."""
import csv, json, os
from math import pi, sqrt, hypot
from pathlib import Path
H0 = Path(__file__).resolve().parent; SC = H0.parents[2]
d = json.load(open(SC / 'memorias/_cargas-v22/carro.json'))
nu = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 or lc >= 97 else 1.2 if lc < 69 else 1.0
WH = ('M508', 'M509', 'M510', 'M511'); MOT = ('M508', 'M511')
FY, FY20, FU, FY36, FU36, FEXX = 235., 225., 360., 355., 490., 480.    # F-24 hasta 16 y de 16 a 40 (D-94), F-36 (IRAM-IAS U 500-42), E70
# geometría (mm)
OPC = os.environ.get('OPC', 'A'); assert OPC in 'AB'
D, L, D_CUB, D_ROD, D_PUN = 200., 161.2, 80., 65., 50. if OPC == 'A' else 60.
Z_INT, Z_RUE, Z_EXT = 671., 750., 832.2                          # centros de rodamientos y de rueda
D_ESP, L_ESP, PCD, N_M12 = 150., 12.5, 176., 6                    # espiga y bulones de la caja
T_LAT, Y_TAPA, D_CORTE, T_ALMA = 12.7, 138., 220., 4.8            # lateral más fino, borde superior, recorte del alma
P_MOT = 101 * 9.81e-3                                             # peso del motorreductor, kN
# lo que el motorreductor le carga al eje: A, reacción del brazo a 278 del eje y peso en voladizo; B, nada (solo par, por el acople)
A_BRA, X_BRA, G_MOT, X_MOT = (278., 100.4, P_MOT, 266.8) if OPC == 'A' else (float('inf'), 0., 0., 0.)
MU = .25                                                          # ISO 5049-1 3.3.4
T_PLACA = 9550 * 1.5 / 1420 * 44.23 * 1e-3 * 1e3                  # kN·mm
TRAS = (14, 15, 42, 43, 44, 45, 121, 122, 123, 124)
# --- una fila por posición, rueda y combinación
F = []
for p in d:
    for lc in sorted(int(k) for k in d[p]['E']['M508']):
        e = {m: d[p]['E'][m][str(lc)]['I'] for m in WH}; hg = 0.
        if lc in TRAS:
            s = 1. if sum(v[1] for v in e.values()) >= 0 else -1.
            hg = abs(sum(e[m][1] for m in ('M509', 'M510')) + s * .03 * sum(e[m][0] for m in ('M509', 'M510'))) * 1.5 / 2.5
        for m in WH:
            N, H, mot, Lo = e[m][0], abs(e[m][2]) + hg, m in MOT, abs(e[m][1])
            T = MU * max(N, 0) * D / 2 if mot else 0.                 # par que patina la rueda: tope físico, kN·mm
            def reac(N, H, T, Lo):
                N = hypot(N, max(Lo, 2 * T / D))                      # con la fuerza a lo largo del riel (RISA o rueda patinando)
                fb = T / A_BRA; mov = (G_MOT * X_MOT + fb * X_BRA) if mot else 0.
                R = N / 2 + H * D / 2 / L + ((G_MOT * (1 + X_MOT / L) + fb * (1 + X_BRA / L)) if mot else 0.)
                return R, N * L / 4 + H * D / 4 + mov / 2, mov, fb, N
            f = dict(p=p, lc=lc, m=m, N=N, H=H, nu=nu(lc), T=T, mot=mot)
            f['R'], f['Mc'], f['Mov'], f['fb'], f['Nr'] = reac(N, H, T, Lo)
            n = nu(lc); f['r'] = reac(N / n, H / n, T_PLACA if mot else 0., Lo / n)      # sin nu, par de placa
            F.append(f)
mx = lambda k, G=F: max(G, key=k)
gR, gH, gFb = mx(lambda f: f['R']), mx(lambda f: f['H']), mx(lambda f: f['fb'])
C12 = [f for f in F if f['lc'] < 54 or f['lc'] >= 97]                # casos I y II
CH = []                                                              # (nombre, combinación, demanda, capacidad, unidad, DCR, FS limpio)
def chk(nom, f, dem, cap, un, rn=None, n=None):
    n = n or (f['nu'] if f else 1.); rn = rn or cap
    CH.append((nom, f, dem, cap, un, dem / cap, rn / (dem / n)))
# --- lateral
R = gR['R']
BRG = 1.8 * FY36 * D_ESP * L_ESP / 1e3; chk('Lateral: aplastamiento de la espiga', gR, R, .75 * BRG, 'kN', BRG)
LC_ = Y_TAPA - D_ESP / 2; TOR = min(1.2 * LC_ * T_LAT * FU36, 2.4 * D_ESP * T_LAT * FU36) / 1e3
chk('Lateral: desgarro sobre el agujero', gR, R, .75 * TOR, 'kN', TOR)
M_PU = R * D_ESP / 4; MN_PU = FY36 * T_LAT * LC_**2 / 4 / 1e3; chk('Lateral: flexión del puente sobre el agujero', gR, M_PU, .9 * MN_PU, 'kN·mm', MN_PU)
# --- cordón de arco lateral-alma (solo la media circunferencia superior), a 4,5: el borde es de 4,8 (AISC J2.2b); A5 en los demás
A45 = 4.5; QW45 = .6 * FEXX * .707 * A45; A5 = 5.; L_ARC = pi * D_CORTE / 2; q = R * 1e3 / L_ARC
QW = .6 * FEXX * .707 * A5; QA = .6 * FU * T_ALMA; QL = .6 * FU36 * T_LAT
chk('Cordón lateral–alma: metal de aporte', gR, q, .75 * QW45, 'N/mm', QW45); chk('Cordón lateral–alma: alma F-24', gR, q, .75 * QA, 'N/mm', QA); chk('Cordón lateral–alma: lateral F-36', gR, q, .75 * QL, 'N/mm', QL)
VA = .6 * FY * T_ALMA * 220 / 1e3; chk('Alma: fluencia por corte', gR, R, 1.0 * VA, 'kN', VA)
# --- caja de rodamiento: bulones M12 8.8 roscados en el lateral
E_CAJ = 7.55; AB = pi * 144 / 4; tb = lambda f: f['H'] / N_M12 + 2 * f['R'] * E_CAJ / (N_M12 * PCD / 2)
gB = mx(tb); TB = tb(gB)
FT = .75 * 800 * AB / 1e3; chk('Bulones M12 de la caja: tracción', gB, TB, .75 * FT, 'kN', FT)
LE = min(T_LAT, 12.); BAR = .6 * FU36 * .875 * pi * 12 * LE / 1e3; chk('Bulones M12 de la caja: barrido de rosca', gB, TB, .75 * BAR, 'kN', BAR)
# --- cajón: RISA V15, reacción de rueda y esfuerzos de la misma combinación; sección almas + tapa, sin fondo ni laterales
def sec(hw=220., tw=T_ALMA, b=180., tt=6.35):
    P = [(b, tt, hw + tt / 2)] + [(tw, hw, hw / 2)] * 2; A = sum(x * y for x, y, _ in P); yc = sum(x * y * z for x, y, z in P) / A
    I = sum(x * y**3 / 12 + x * y * (z - yc)**2 for x, y, z in P); Iz = tt * b**3 / 12 + 2 * hw * tw * 83.4**2
    return A, I / max(yc, hw + tt - yc), Iz / (b / 2), yc
A_S, W_V, W_H, YC = sec(); E_BR = 1250 - 1103.
g = lambda s: float(s.replace('.', '').replace(',', '.')) if s else 0.
PAR = {'N1': ('M2', 'N4'), 'N73': ('M2', 'N72'), 'N2': ('M4', 'N3'), 'N74': ('M4', 'N71')}
import re
def nu15(c): return 1.5 if re.match(r'I-', c) else 1.33 if c.startswith('II-') else 1.2 if c.startswith('III-') else 1.0
CJ = []; T_CAJ = max(f['T'] for f in F)                          # par del motorreductor con la rueda patinando, entero sobre el cajón, xnu
for v in ('Piston', 'Tensores'):
    ex = {(r['barra'], r['nudo'], r['comb']): r for r in csv.DictReader(open(SC / f'carro/datos-v15/extremos-{v}.csv', encoding='utf-8-sig'), delimiter=';')}
    for r in csv.DictReader(open(SC / f'carro/datos-v15/reacciones-{v}.csv', encoding='utf-8-sig'), delimiter=';'):
        b, nd = PAR[r['rueda']]; x = ex[b, nd, r['comb']]; N = g(r['Y_V15' if v == 'Tensores' else 'Z_V15']);   # la vertical cambia de columna según la variante
        Nx, my, mz = (abs(g(x[k + '_V15'])) for k in ('N', 'My', 'Mz'))
        mloc = abs(N) * E_BR / 1e3
        sig = Nx * 1e3 / A_S + (mloc * 1e6 + max(my, mz) * 1e6 + T_CAJ * 1e3) / W_V + min(my, mz) * 1e6 / W_H
        CJ.append(dict(v=v, comb=r['comb'], rueda=r['rueda'], N=N, Nx=Nx, my=my, mz=mz, mloc=mloc, sig=sig, nu=nu15(r['comb'])))
gC = max(CJ, key=lambda c: c['sig']); chk('Cajón junto a la rueda: axial, flexión y par del motor', None, gC['sig'], .9 * FY, 'MPa', FY, gC['nu'])
# --- montaje del motorreductor
gTn = mx(lambda f: f['T']); TN = gTn['T']                               # par con la rueda patinando, xnu, kN·mm
AB16 = pi * 256 / 4; FT16 = .75 * 800 * AB16 / 1e3; FV16 = .45 * 800 * AB16 / 1e3
if OPC == 'A':
    FB = TN / A_BRA; H_MA, B_MA, T_MA = 278. - 144.35, 180., 12.7; E_MA = 932.6 - 828.35     # mástil sobre la tapa; fuerza a lo largo del riel en el eje de la oreja
    LV = 932.6 - 834.7                                                    # voladizo del brazo en C: alma 12,7 x 90 y dos alas 9,5 x 60
    PC = [(12.7, 90., 6.35), (60., 9.5, 42.7), (60., 9.5, 42.7)]; A_C = sum(a * b for a, b, _ in PC); XC = sum(a * b * x for a, b, x in PC) / A_C
    I_C = sum(b * a**3 / 12 + a * b * (x - XC)**2 for a, b, x in PC); W_C = I_C / max(XC, 72.7 - XC)
    S_C = FB * LV * 1e3 / W_C; chk('Brazo en C: flexión', gTn, S_C, .9 * FY, 'MPa', FY)
    Q_BC = (FB * LV / (72.7 * 90.) + FB / (2 * 90.)) * 1e3; chk('Cordón brazo–mástil: metal de aporte', gTn, Q_BC, .75 * QW, 'N/mm', QW)
    S_MA = FB * H_MA * 1e3 / (T_MA * B_MA**2 / 6); TAU_MA = FB * E_MA * 1e3 * T_MA / (B_MA * T_MA**3 / 3) + 1.5 * FB * 1e3 / (T_MA * B_MA)
    U_MA = sqrt((S_MA / FY)**2 + (TAU_MA / (.6 * FY))**2); chk('Mástil: flexión y torsión', gTn, U_MA, .9, '–', 1.)
    Q_MA = hypot(FB / (2 * B_MA) + 0., FB * H_MA * 6 / (2 * B_MA**2), FB * E_MA * 6 / (2 * B_MA**2)) * 1e3
    chk('Cordón mástil–tapa superior: metal de aporte', gTn, Q_MA, .75 * QW, 'N/mm', QW); chk('Cordón mástil–tapa superior: tapa de 6,35', gTn, 2 * Q_MA, .75 * .6 * FU * 6.35, 'N/mm', .6 * FU * 6.35)
    AB18 = pi * 324 / 4; FT18 = .75 * 800 * AB18 / 1e3; chk('Bulón M18 de la oreja: tracción', gTn, FB, .75 * FT18, 'kN', FT18)
    P_TAC = FB * 1e3 / (pi / 4 * (73.**2 - 22.**2))                 # MPa, informativa
else:
    ZG = 832.2 + 266.8 + 241.4                                               # centro de gravedad del motorreductor, corrido con la brida
    X_CH, LS, H_CH, T_CH = 163.35, 1087.1 - 853.3, 205., 12.7               # placas laterales: distancia al eje, largo, alto y espesor
    VS = TN / (2 * X_CH) + 1.5 * P_MOT / 2; M_S = TN / (2 * X_CH) * LS + 1.5 * P_MOT / 2 * (ZG - 853.3)
    S_S = M_S * 1e3 / (T_CH * H_CH**2 / 6); chk('Soporte: flexión de cada placa lateral', gTn, S_S, .9 * FY, 'MPa', FY)
    Q_S = hypot(VS / (2 * H_CH), M_S * 6 / (2 * H_CH**2)) * 1e3; chk('Cordón placa lateral–base: metal de aporte', gTn, Q_S, .75 * QW, 'N/mm', QW)
    M_F = 1.5 * P_MOT / 2 * (ZG - 1087.1); Q_F = hypot(VS / (2 * 260.), M_F * 6 / (2 * 260.**2)) * 1e3; chk('Cordón placa lateral–frente: metal de aporte', gTn, Q_F, .75 * QW, 'N/mm', QW)
    T16 = M_S / 165.; V16 = hypot(VS / 2, 0.); INT16 = V16 / (.75 * FV16) + T16 / (.75 * FT16); chk('Bulones M16 de la base: corte más tracción (suma lineal)', gTn, INT16, 1., '–')
    M_PB = T16 * (157. - 135. - 5.); MN_PB = FY * 60. * 15.9**2 / 4 / 1e3; chk('Placa base: flexión junto al bulón', gTn, M_PB, .9 * MN_PB, 'kN·mm', MN_PB)
    BAR16 = .6 * FU36 * .875 * pi * 16 * 15.9 / 1e3; chk('Bulones M16 de la base: barrido de rosca en el lateral', gTn, T16, .75 * BAR16, 'kN', BAR16)
    M_LA = T16 * 43.; MN_LA = FY36 * 60. * 15.9**2 / 4 / 1e3; chk('Lateral: flexión junto al bulón de la base', gTn, M_LA, .9 * MN_LA, 'kN·mm', MN_LA)
    V_BR = TN / 150. / 4 + 1.5 * P_MOT / 4; T_BR = 1.5 * P_MOT * (ZG - 1103.) / (2 * 212.); INTB = V_BR / (.75 * FV16) + T_BR / (.75 * FT16)
    chk('Bulones M16 de la brida del reductor: corte más tracción', gTn, INTB, 1., '–')
# --- garra: tiro de las dos ruedas de una testera sobre una garra (lado seguro)
G = []
for p in d:
    for lc in sorted(int(k) for k in d[p]['E']['M508']):
        for z, ms in (('z +750', ('M508', 'M511')), ('z -750', ('M509', 'M510'))): G.append(dict(p=p, lc=lc, m=z, nu=nu(lc), F=sum(max(0., -d[p]['E'][m][str(lc)]['I'][0]) for m in ms)))
gG = max(G, key=lambda f: f['F']); FG = gG['F']; E_G = 850.05 - 797.5; LG, TG = 260., 15.9
S_G = FG * 1e3 / (LG * TG) + 0; M_G = FG * E_G; MN_G = FY * LG * TG**2 / 4 / 1e3
chk('Garra: flexión de la pierna y del labio', gG, M_G, .9 * MN_G, 'kN·mm', MN_G)
Q_LB = (FG / (2 * LG) + M_G / (TG * LG)) * 1e3; chk('Garra: cordón labio–pierna, metal de aporte', gG, Q_LB, .75 * QW, 'N/mm', QW)
V20 = FG / 4; T20 = M_G / (2 * 130.); AB20 = 314.16; FV, FTt = .45 * 800 * AB20 / 1e3, .75 * 800 * AB20 / 1e3
INT20 = V20 / (.75 * FV) + T20 / (.75 * FTt); chk('Garra, M20 8.8: corte más tracción (suma lineal)', gG, INT20, 1., '–')
BAR20 = .6 * FU36 * .875 * pi * 20 * 20 / 1e3; chk('Garra, M20: barrido de rosca en la placa interior', gG, T20, .75 * BAR20, 'kN', BAR20)
L_PL = 2 * 190.; q_g = hypot(FG / L_PL, M_G * 6 / (2 * 190.**2)) * 1e3; chk('Garra: cordón placa interior–alma, alma F-24', gG, q_g, .75 * QA, 'N/mm', QA)
# --- puerta de punta: paragolpe del tope (S-057), 26 kN sin nu, caso III
F_T, T_PU, B_PU, L_PU = 26. * 1.2, 19.05, 56., 133.4; M_T = F_T * (L_PU / 4 - 56. / 8); MN_T = FY20 * B_PU * T_PU**2 / 4 / 1e3
chk('Puerta de punta: golpe del paragolpe', None, M_T, .9 * MN_T, 'kN·mm', MN_T, 1.2)
# --- rueda, eje y rodamientos: CMAA, sin nu
gN = mx(lambda f: f['N'] / f['nu'], C12); PN = gN['N'] / gN['nu']; IN, KN = 25.4, 4.4482216e-3
We = (57.15 - 6) / IN; K = 1300 * (262 / 260)**.33; RPM = 20e3 / pi / D; CS = 1 + (RPM - 31.5) / 328.5; KW = max(CS * 1.45, .95); P_AD = D / IN * We * K * KN
chk('Rueda: presión y vida (CMAA 4.13.3, clase F)', gN, PN * KW, P_AD, 'kN', n=1.)
W = lambda x: pi * x**3 / 32; SU, SE, KC = 850., .36 * 850, 1.25                 # Ksc = 1
def tens(f, extremo):
    n = f['nu'] if not extremo else f['nu']; Rr, Mc, Mov, fb = f['r'][:4] if not extremo else (f['R'] / n, f['Mc'] / n, f['Mov'] / n, f['fb'] / n)
    T = (f['T'] / n if extremo else T_PLACA) if f['mot'] else 0.; o = {}
    Ri = (f['Nr'] * (Z_EXT - Z_RUE) + f['H'] * D / 2 + (f['Mov'] if extremo else f['r'][2] * n)) / L / n   # rodamiento interior
    for s, M, dd in (('cubo', Mc, D_CUB), ('escalon', Ri * 37.5, D_ROD), ('hombro', Rr * 34.7 + Mov, 75.), ('rodamiento', Rr * 15.5 + Mov, D_ROD), ('punta', Mov, D_PUN), ('cambio', Mov, D_PUN)):
        sb, tt = M * 1e3 / W(dd), (0. if s == 'escalon' else T) * 1e3 / 2 / W(dd); o[s] = (sb, tt, sqrt(sb**2 + 3 * tt**2))
    return o
KFAT = {'cubo': (3.9, 3.9), 'escalon': (2.7, 2.2), 'hombro': (2.7, 2.2), 'rodamiento': (2.7, 2.2), 'punta': (2.14, 3.0), 'cambio': (2.7, 2.2)}   # flexión y torsión: Peterson 5.5; Shigley 11.ª t. 7-1
def peor(G_, ext, s=None): return max(((tens(f, ext)[k][2], k, f) for f in G_ for k in KFAT if s in (None, k)), key=lambda t: t[0])
e1, e2 = peor(C12, False), peor(F, True)
chk('Eje: estático, par de placa (CMAA 4.11.4.1)', e1[2], e1[0], SU / 5, 'MPa', SU, 1.); chk('Eje: caso extremo, rueda patinando', e2[2], e2[0], SU / 5, 'MPa', SU, 1.)
def fat(k): return max(((sqrt((KFAT[k][0] * o[0])**2 + 3 * (KFAT[k][1] * o[1])**2), o, f) for f in C12 for o in [tens(f, False)[k]]), key=lambda t: t[0])
FT_ = {k: fat(k) for k in KFAT}
for k, t in (('cubo', 'Eje: fatiga bajo el cubo de la rueda'), ('rodamiento', 'Eje: fatiga en el hombro del rodamiento'), ('escalon', 'Eje: fatiga en el escalón Ø80 a Ø65'), ('hombro', 'Eje: fatiga en el hombro Ø75'), ('cambio', 'Eje: fatiga en el escalón de la punta'), ('punta', 'Eje: fatiga en el chavetero del reductor')):
    chk(t, FT_[k][2], FT_[k][0], SE / KC, 'MPa', SE, 1.)
gV = mx(lambda f: f['R'] / f['nu']); TAU_V = 4 / 3 * gV['R'] / gV['nu'] * 1e3 / (pi * D_ROD**2 / 4)
chk('Eje: corte junto al rodamiento', gV, TAU_V, SU / (5 * sqrt(3)), 'MPa', SU / sqrt(3), 1.)
FLE = mx(lambda f: f['Nr'])['Nr'] * 1e3 * L**3 / (48 * 200e3 * pi * D_ROD**4 / 64)      # mm, con todo el eje de Ø65
gFl = gH; S_PES = gH['H'] / gH['nu'] * 1e3 * 14 * 6 / (28 * 20.**2); chk('Pestaña de la rueda: flexión', gH, S_PES, SU / 5, 'MPa', SU, 1.)
# --- calado de la rueda en el eje, H7/p6: interferencia máxima 0,051; fuerza para sacarla (Shigley 11.ª, 3-16)
P_CAL = .051 * 200e3 / (2 * D_CUB) * (1 - (D_CUB / 130.)**2); F_SAC = .15 * P_CAL * pi * D_CUB * 84. / 1e3
# --- chavetas: par con la rueda patinando, sin nu
gT = mx(lambda f: f['T'] / f['nu']); T_PAT = gT['T'] / gT['nu']
FY41 = 600.                                                     # SAE 4140 bonificado (S-CR27); largo útil sin las puntas redondas
S_CHR = T_PAT / (D_CUB / 2) * 1e3 / (6. * 55.); chk('Chaveta de la rueda 20 × 12 × 75: aplastamiento', gT, S_CHR, .5 * FY41, 'MPa', FY41, 1.)
F_CH0 = T_PAT / (D_PUN / 2)
if OPC == 'A': S_CH = F_CH0 * 1e3 / (3.5 * 91.); chk('Chaveta del reductor 14 × 9 × 200: aplastamiento', gT, S_CH, .5 * FY41, 'MPa', FY41, 1.)   # solo donde la parte recta cae en los dos asientos de 65 del eje hueco: 46 + 45
else:
    S_CH = F_CH0 * 1e3 / (4. * 62.); chk('Chaveta y cubo del acople, lado eje, 18 × 11 × 80: aplastamiento', gT, S_CH, .5 * FY41, 'MPa', FY41, 1.)
    F_CH2 = T_PAT / 25.; S_CH2 = F_CH2 * 1e3 / (3.5 * 70.); chk('Chaveta y cubo del acople, lado reductor, 14 × 9: aplastamiento', gT, S_CH2, .5 * FY41, 'MPa', FY41, 1.)
    chk('Acople ROTEX 75 T-PUR 98 Shore A: rueda patinando, a 50 °C', gT, T_PAT * 1.2, 1920., 'N·m', n=1.)      # contra el par nominal: sin límite de repeticiones
# --- tapa: empuje lateral sobre el aro exterior, anillo en voladizo de Ø120 a Ø176
M_TA = gH['H'] / (pi * 120.) * 28. * 1e3; MN_TA = FY * 16.**2 / 4; chk('Tapa de la caja: empuje lateral', gH, M_TA, .9 * MN_TA, 'N·mm/mm', MN_TA)
C_, C0, HV = 221., 230., 40000.
def Pq(R, H): return R + 2.8 * H if H <= .24 * R else .67 * R + 4.2 * H
gP = mx(lambda f: Pq(f['r'][0], f['H'] / f['nu']), C12); PQ = Pq(gP['r'][0], gP['H'] / gP['nu']); CR = PQ * (60 * RPM * HV / 1e6)**.3
chk('Rodamiento 22213: vida (CMAA 4.8.2, clase F)', gP, CR, C_, 'kN', n=1.); L10 = (C_ / PQ)**(10 / 3) * 1e6 / 60 / RPM
gP0 = mx(lambda f: f['R'] + 4.2 * f['H']); chk('Rodamiento 22213: carga estática', gP0, gP0['R'] + 4.2 * gP0['H'], C0, 'kN')
for c in CH: assert c[2] >= 0 and c[3] > 0
if __name__ == '__main__':
    for c in CH: print(f"{c[0][:52]:52s} {c[2]:9.2f} / {c[3]:9.2f} {c[4]:7s} DCR {c[5]:.2f} FS {c[6]:.1f} | {(c[1]['m'], c[1]['lc'], c[1]['p']) if c[1] else ''}")
    print('L10', L10, 'cubo', FT_['cubo'][1], 'e2', e2[1], 'T_PAT', T_PAT, 'Hmax', gH['H'], gH['lc'])
