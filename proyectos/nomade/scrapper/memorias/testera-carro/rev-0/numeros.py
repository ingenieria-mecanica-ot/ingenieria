"""Números de la memoria del cabezal de la testera del carro del redler (integrado al cajón, rueda Ø200).
Cargas: RISA V28 con pistones (rueda por rueda) y RISA V20 Articulada con pistones (cajón, misma combinación que su reacción). kN y mm salvo aclaración.
Resistencias AISC 360-22 (LRFD) contra esfuerzos xnu; rueda, eje y rodamientos CMAA 70-2015 sin nu. Uso: python3 numeros.py
Motorreductor de eje hueco con brida; cuatro pernos de la brida entran en bujes de goma de una placa abulonada al cajón."""
import csv, json
from math import pi, sqrt, hypot
from pathlib import Path
H0 = Path(__file__).resolve().parent; SC = H0.parents[2]
d = json.load(open(H0.parent / 'rev-1/carro-v28.json'))
nu = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 or lc >= 97 else 1.2 if lc < 69 else 1.0
WH = ('M508', 'M509', 'M510', 'M511'); MOT = ('M508', 'M511')
FY, FY20, FU, FY36, FU36, FEXX = 235., 225., 360., 355., 490., 480.    # F-24 hasta 16 y de 16 a 40 (D-94), F-36 (IRAM-IAS U 500-42), E70
# geometría (mm)
D, L, D_CUB, D_ROD, D_PUN = 200., 161.2, 80., 65., 50.
Z_INT, Z_RUE, Z_EXT = 671., 750., 832.2                          # centros de rodamientos y de rueda
D_ESP, L_ESP, PCD, N_M12 = 150., 12.5, 176., 4                    # espiga y bulones de la caja: 0°, 60°, 120° y 180°; abajo está la ranura en U
T_LAT, Y_TAPA, D_CORTE, T_ALMA = 12.7, 138., 220., 4.8            # lateral más fino, borde superior, recorte del alma
M_RED, M_BRI = 101., 10.4                                        # kg: masa del motorreductor en el CAD V3 (carro/testera_final.py); el catálogo 622 da 55 + 23,5 = 78,5. Brida: volumen del DXF en fundición. El brazo 320,2 es el del CAD V8 corrido 8 mm, no del DXF
P_MOT = (M_RED + M_BRI) * 9.81e-3                                             # peso del motorreductor, kN
# motorreductor: peso en voladizo sobre el eje y fuerza de los bujes por la desalineación que queda (la cupla no carga al eje)
G_MOT, X_MOT, R_BUJ, K_BUJ, P_BUJ, X_BUJ, E_RES = P_MOT, (M_RED * 320.2 + M_BRI * 88.8) / (M_RED + M_BRI), 150., 8.9, 15., 871.9 - 832.2, .15   # buje 32 x 56 x 55/50 (Mädler 685325650P): 15 kN y 8,9 kN/mm, +-20 %
MU = .25                                                          # ISO 5049-1 3.3.4
T_PLACA = 9550 * 1.5 / 1420 * 44.23 * 1e-3 * 1e3                  # kN·mm
TRAS = (14, 15, 42, 43, 44, 45, 121, 122, 123, 124)
INV = {42: 44, 44: 42, 43: 45, 45: 43, 121: 123, 123: 121, 122: 124, 124: 122}      # la misma combinación con la oblicuidad invertida
OTRA = {'M508': 'M509', 'M509': 'M508', 'M510': 'M511', 'M511': 'M510'}      # la otra rueda del mismo eje de rueda
# --- una fila por posición, rueda y combinación
F = []
for p in d:
    for lc in sorted(int(k) for k in d[p]['E']['M508']):
        e = {m: d[p]['E'][m][str(lc)]['I'] for m in WH}; hg = 0.
        # giro: lo que las ruedas sin motor no retienen a lo largo del riel lo toman las pestañas, a 2.5 m una de otra. En la oblicuidad (BLC 21) el par a lo largo ya equilibra al par lateral de la misma carga: se descuenta para no contarlo dos veces
        ob = (e['M509'][1] - d[p]['E']['M509'][str(INV[lc])]['I'][1]) / 2 if lc in INV else 0.
        hg = (abs(e['M509'][1] + e['M510'][1] - ob) + (.03 * (e['M509'][0] + e['M510'][0]) if lc in TRAS else 0.)) * 1.5 / 2.5
        for m in WH:
            N, H, mot, Lo = e[m][0], max(abs(e[m][2]), abs(e[m][2] + e[OTRA[m]][2])) + hg, m in MOT, abs(e[m][1])      # empuje lateral: el de la rueda o el de las dos en una sola pestaña, sin contar el rozamiento de la otra
            T = MU * max(N, 0) * D / 2 if mot else 0.                 # par que patina la rueda: tope físico, kN·mm
            def reac(N, H, T, Lo):
                N = hypot(N, max(Lo, 2 * T / D))                      # con la fuerza a lo largo del riel (RISA o rueda patinando)
                fb = 4 * K_BUJ * (E_RES + N * 1e3 * L**2 / (16 * 200e3 * pi * D_ROD**4 / 64) * X_BUJ) if mot else 0.; mov = (G_MOT * X_MOT + fb * X_BUJ) if mot else 0.
                R = N / 2 + H * D / 2 / L + ((G_MOT * (1 + X_MOT / L) + fb * (1 + X_BUJ / L)) if mot else 0.)
                return R, N * L / 4 + H * D / 4 + mov / 2, mov, fb, N
            f = dict(p=p, lc=lc, m=m, N=N, H=H, nu=nu(lc), T=T, mot=mot, Lo=Lo)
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
E_CAJ = 7.55; AB = pi * 144 / 4; tb = lambda f: (f['R'] * E_CAJ + f['H'] * 100.) * 100. / (2 * 100.**2 + 2 * 23.8**2)   # vuelco sobre el borde superior de la caja, brazos 100 y 23,8
gB = mx(tb); TB = tb(gB)
FT = .75 * 800 * AB / 1e3; chk('Bulones M12 de la caja: tracción', gB, TB, .75 * FT, 'kN', FT)
LE = min(T_LAT, 12.); BAR = .6 * FU36 * .875 * pi * 12 * LE / 1e3; chk('Bulones M12 de la caja: barrido de rosca', gB, TB, .75 * BAR, 'kN', BAR)
# --- cajón: RISA V20 Articulada, reacción de rueda y esfuerzos de la misma combinación; sección almas + tapa, sin fondo ni laterales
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
for v in ('Piston',):
    ex = {(r['barra'], r['nudo'], r['comb']): r for r in csv.DictReader(open(SC / f'carro/datos-v20/extremos-{v}.csv', encoding='utf-8-sig'), delimiter=';')}
    for r in csv.DictReader(open(SC / f'carro/datos-v20/reacciones-{v}.csv', encoding='utf-8-sig'), delimiter=';'):
        b, nd = PAR[r['rueda']]; x = ex[b, nd, r['comb']]; N = g(r['Y' if v == 'Tensores' else 'Z']);   # la vertical cambia de columna según la variante
        Nx, my, mz = (abs(g(x[k])) for k in ('N', 'My', 'Mz'))
        mloc = abs(N) * E_BR / 1e3
        sig = Nx * 1e3 / A_S + (mloc * 1e6 + max(my, mz) * 1e6 + T_CAJ * 1e3) / W_V + min(my, mz) * 1e6 / W_H
        CJ.append(dict(v=v, comb=r['comb'], rueda=r['rueda'], N=N, Nx=Nx, my=my, mz=mz, mloc=mloc, sig=sig, nu=nu15(r['comb'])))
gC = max(CJ, key=lambda c: c['sig']); chk('Cajón junto a la rueda: axial, flexión y par del motor', None, gC['sig'], .9 * FY, 'MPa', FY, gC['nu'])
# --- montaje del motorreductor
gTn = mx(lambda f: f['T']); TN = gTn['T']                               # par con la rueda patinando, xnu, kN·mm
AB16 = pi * 256 / 4; FT16 = .75 * 800 * AB16 / 1e3; FV16 = .45 * 800 * AB16 / 1e3
F_BUJ = TN / (4 * R_BUJ); gBu = mx(lambda f: f['T'] / f['nu']); F_BU = gBu['T'] / gBu['nu'] / (4 * R_BUJ) + mx(lambda f: f['r'][3])['r'][3] / 4
chk('Buje de goma: carga radial, rueda patinando', gBu, F_BU, .8 * P_BUJ, 'kN', n=1.)
F_BUJ += max(f['fb'] for f in F) / 4                                    # más lo que empuja la desalineación
chk('Buje de goma: si trabajan solo dos', gBu, 2 * F_BU, .8 * P_BUJ, 'kN', n=1.)
M_PE = F_BUJ * (912. - 871.9); W32 = pi * 32**3 / 32; FP16 = .7 * 800 * 157 / 1e3
chk('Perno Ø32: flexión en la brida', gTn, M_PE * 1e3 / W32, .9 * 600, 'MPa', 600.); chk('Perno Ø32: despegue de la brida, M16 pretensado', gTn, M_PE, FP16 * (32**2 + 18**2) / (8 * 32), 'kN·mm')
Q_CA = hypot(F_BUJ / (pi * 70.), F_BUJ * (871.9 - 859.65) * 4 / (pi * 70.**2)) * 1e3; chk('Casquillo–placa: cordón, metal de aporte', gTn, Q_CA, .75 * QW, 'N/mm', QW)
V_PL = TN / (2 * hypot(155., 25.) + 2 * hypot(155., 45.)) + max(f['fb'] for f in F) / 4; chk('Bulones M16 de la placa: corte', gTn, V_PL, .75 * FV16, 'kN', FV16)
chk('Bulones M16 de la placa: aplastamiento del lateral roscado', gTn, V_PL, .75 * 2.4 * 16 * 14.9 * FU36 / 1e3, 'kN', 2.4 * 16 * 14.9 * FU36 / 1e3)      # M16 x 45 con arandela: 14,9 de rosca
M_PP, MN_PP = F_BUJ * (106.07 - 25.), FY * 15.9 * 60.2**2 / 4 / 1e3; chk('Placa porta-bujes: flexión en su plano', gTn, M_PP, .9 * MN_PP, 'kN·mm', MN_PP)       # en y = 25: 77,7 entre el Ø206 y el borde, menos el agujero de 17,5
M_PL, MN_PL = F_BUJ * (871.9 - 851.7), FY * 35. * 15.9**2 / 4 / 1e3; chk('Placa porta-bujes: flexión junto al casquillo', gTn, M_PL, .9 * MN_PL, 'kN·mm', MN_PL)        # solo un radio de casquillo de ancho
# --- pata de la U: la fuerza a lo largo del riel empuja la espiga contra una sola pata, empotrada donde empieza el arco soldado
gU = mx(lambda f: max(f['Lo'], 2 * f['T'] / D)); F_U = max(gU['Lo'], 2 * gU['T'] / D) / 2; M_U = F_U * D_ESP / 2; MN_U = FY36 * T_LAT * 102.6**2 / 4 / 1e3
chk('Lateral: pata de la ranura en U', gU, M_U, .9 * MN_U, 'kN·mm', MN_U)
V_CO = 1.5 * (P_MOT * (1 + X_MOT / L) + .35) / 4; chk('Bulones M12 de la caja: corte con la rueda en el aire', None, V_CO, .75 * .45 * 800 * AB / 1e3, 'kN', .45 * 800 * AB / 1e3, 1.5)
RN_B = 1.2 * (12. - 13.5 / 2) * 14. * FU / 1e3; chk('Caja: desgarro del M12 hacia el borde', None, V_CO, .75 * RN_B, 'kN', RN_B, 1.5)          # borde 12 < 18 de la tabla J3.4M: nota [a], se verifica J3.11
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
# --- puerta de punta: paragolpe del tope (tope-fin-carro Rev. 0, D-TR69), 26,6 kN sin nu; taco de 120 x 56, se carga solo en 56 de ancho (lado seguro), caso III
F_T, T_PU, B_PU, L_PU = 26.6 * 1.2, 19.05, 56., 133.4; M_T = F_T * (L_PU / 4 - 56. / 8); MN_T = FY20 * B_PU * T_PU**2 / 4 / 1e3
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
S_CH = F_CH0 * 1e3 / (3.5 * 96.); chk('Chaveta del reductor 14 × 9 × 200: aplastamiento', gT, S_CH, .5 * FY41, 'MPa', FY41, 1.)   # solo donde la parte recta cae en los dos asientos de 68 del eje hueco (DXF): 51 + 45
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
