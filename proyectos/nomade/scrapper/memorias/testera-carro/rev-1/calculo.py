"""Cuentas de la testera propia (testera.py). Uso: python3 calculo.py. Sin memoria emitida: a verificar.
Cargas: RISA V27 con pistones (ruedas); V18 Articulada con pistones y V16 con tensores (cajón y diagonales), tal como salen del reporte. Resistencia AISC 360-22 LRFD; rueda, eje y rodamientos CMAA 70-2015 sin nu; fatiga AISC 360-22 ap. 3 sin nu, con n = 1.2e6 ciclos (D-125)."""
import sys, csv, re, types
from math import exp, pi, hypot, sqrt, cos, sin
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / 'rev-0')]
import numeros_tapas as nt, testera as t
n = nt.corre(); SC = H.parents[2]; g = lambda s: float(s.replace('.', '').replace(',', '.')) if s else 0.
TP, TN, M_E = n.T_PAT, n.T_PLACA, nt.W * nt.XG                    # N·m con la rueda patinando (sin nu), de servicio, y del peso del KL2
F24, FU, F36, FU36, FEXX = 235., 360., 345., 490., 480.           # MPa; F-36 en bridas, paredes y barras roscadas
R = []                                                            # (grupo, verificación, demanda, capacidad, unidad)
def v(gr, nom, d, c, u): R.append((gr, nom, d, c, u, d / c))
CF = {'B': 12., 'C': 4.4, 'D': 2.2, 'E': 1.1, "E'": .39}; TH = {'B': 110., 'C': 69., 'D': 48., 'E': 31., "E'": 18.}; NC = 1.2e6
def fsr(k): return max(690 * (1.5 / NC)**.167, 55.) if k == 'F' else max(6900 * (CF[k] / NC)**(1 / 3), TH[k])      # ec. A-3-2M y A-3-1M
CH = {c[0]: c for c in n.CH}
def de(gr, clave, nom): c = CH[clave]; k = 1e3 if c[4] == 'kN·mm' else 1.; v(gr, nom, c[2] / k, c[3] / k, 'kN·m' if k > 1 else c[4])
# --- rueda, eje y rodamientos
de('Rueda y eje', 'Rueda: presión y vida (CMAA 4.13.3, clase F)', 'Rueda Ø200, 262 BHN: presión y vida, clase F')
de('Rueda y eje', 'Eje: caso extremo, rueda patinando', 'Eje: resistencia, rueda patinando')
de('Rueda y eje', 'Eje: fatiga bajo el cubo de la rueda', 'Eje: fatiga bajo la rueda')
de('Rueda y eje', 'Eje: fatiga en el escalón de la punta', 'Eje: fatiga en el escalón de la punta')
de('Rueda y eje', 'Eje: fatiga en el chavetero del reductor', 'Eje: fatiga en el chavetero del reductor')
kv = (60 * n.RPM * 40000 / 1e6)**.3; q_ = n.C12
def fijo(z):
    m = z['nu']; Rf = sqrt((z['N'] / m * .518 + ((nt.RS + nt.RA) * 25.05 / n.L + nt.W * 100 / n.L if z['mot'] else 0.) + z['H'] / m * 100 / n.L)**2 + (max(z['Lo'] / m, 2 * TN / 200 if z['mot'] else 0) / 2)**2); h = z['H'] / m
    return Rf + 3.1 * h if h <= .22 * Rf else .67 * Rf + 4.6 * h
PF = max(map(fijo, q_)); v('Rueda y eje', 'Rodamiento 22216 fijo: vida de 40 000 h, clase F', PF * kv, 264., 'kN')
v('Rueda y eje', 'Rodamiento 22216 flotante: vida de 40 000 h', max(z['r'][0] for z in q_) * kv, 264., 'kN')
v('Rueda y eje', 'Rodamiento 22216: carga estática', max(z['R'] + 3. * z['H'] for z in n.F), 275., 'kN')
v('Rueda y eje', 'Chaveta de la rueda 22 × 14 × 56, rueda patinando', TP / 42.5 * 1e3 / (5 * 34), .5 * n.FY41, 'MPa')
v('Rueda y eje', 'Chaveta del reductor 14 × 9 × 75, rueda patinando', TP / 25 * 1e3 / (3.5 * 75), .5 * n.FY41, 'MPa')
FE = .15 * 200e3 * .059 * (1 - (85 / 130)**2) / 170 * pi * 85 * 70 / 1e3; v('Rueda y eje', 'Extractor de la rueda, 4 M10 8.8', FE, 4 * .75 * .75 * 800 * pi * 25 / 1e3, 'kN')
# --- alojamientos y paredes
de('Alojamiento y pared', 'Lateral: flexión del puente sobre el agujero', 'Pared, contada con 12.7: puente sobre el agujero Ø160')
de('Alojamiento y pared', 'Lateral: aplastamiento de la espiga', 'Pared, contada con 12.7: aplastamiento del alojamiento')
de('Alojamiento y pared', 'Lateral: desgarro sobre el agujero', 'Pared, contada con 12.7: desgarro sobre el agujero')
Hm = n.gH['H']; HS = max(z['H'] / z['nu'] for z in n.C12)              # empuje lateral xnu y de servicio
M12 = CH['Bulones M12 de la caja: tracción'][2] * 2 * (.1**2 + .0238**2) / .1       # vuelco del alojamiento, kN·m (sale del patrón de 4 de rev-0)
# empuje lateral: el alojamiento abulonado (Ø222) es rígido y la pared trabaja a sus costados, apoyada en el diafragma y en la cabecera; no se cuenta la tapa superior
s1, s2 = t.X0 - t.XL, t.X1 - t.X0; ra, rb = s2 / (s1 + s2), s1 / (s1 + s2); mb = max(ra * (s1 - t.D_BR / 2), rb * (s2 - t.D_BR / 2)) / 1e3; hp = t.YS - t.YLB
v('Alojamiento y pared', 'Pared de 19.05: flexión hacia afuera por el empuje lateral', Hm * mb, .9 * F36 * hp * t.T_LAT**2 / 4 / 1e6, 'kN·m')
SL = lambda M: 2 * HS * M * 1e6 / (hp * t.T_LAT**2 / 6); mw = max(ra * (s1 - 113.5), rb * (s2 - 113.5)) / 1e3      # 113.5: pie del cordón pared-alma del Ø236
v('Alojamiento y pared', 'Pared de 19.05: fatiga en el cordón con el alma, empuje lateral invertido (cat. E)', SL(mw), fsr('E'), 'MPa')
v('Alojamiento y pared', '6 M12 del alojamiento: vuelco más empuje lateral', (M12 + Hm * ra * s1 / 1e3) / (3 * .093), .75 * .75 * 800 * pi * 36 / 1e3, 'kN')
v('Alojamiento y pared', 'M8 de la cabecera más cargado: deslizamiento', Hm * rb / 2 + Hm * rb * t.YS / (4 * hypot(t.HI - t.E_M8, 108.)), .30 * 1.13 * .7 * 830 * 36.6 / 1e3, 'kN')
BR12 = .75 * .6 * FU36 * .875 * pi * 12 * 12 / 1e3
v('Alojamiento y pared', '6 M12 de la tapa fija: empuje lateral, barrido de rosca', Hm / 6, BR12, 'kN')
v('Alojamiento y pared', 'Alojamiento: resalte del rodamiento, empuje hacia el motor', 6 * Hm * 1e3 * 8 / (pi * 134 * 10**2), .9 * F24, 'MPa')      # el aro empuja en Ø134; brazo 8 hasta el medio de la pared de 10
v('Alojamiento y pared', 'Tapa ciega: aro de 12 bajo el empuje lateral', 6 * Hm * 1e3 * 34 / (pi * 130 * 12**2), .9 * F24, 'MPa')      # el aro empuja cerca de Ø134 y los bulones toman en Ø186: brazo 26; se cuenta 34 (lado seguro)
# --- cordones del cabezal
W45 = .75 * .6 * FEXX * .707 * 4.5; W4 = .75 * .6 * FEXX * .707 * 4.; W5 = .75 * .6 * FEXX * .707 * 5.; q = n.q; qs = n.q / n.gR['nu']
v('Cordones', 'Pared–alma, media vuelta del Ø236 (contada con Ø220), filete de 4.5', q, min(W45, .75 * .6 * FU * 4.8), 'N/mm')
v('Cordones', 'Pared–alma: fatiga de la garganta (cat. F)', qs / (.707 * 4.5), fsr('F'), 'MPa'); v('Cordones', 'Pared–alma: fatiga del alma (cat. C)', qs / 4.8, fsr('C'), 'MPa')
RA = {'M169': ('N4',), 'M170': ('N72',), 'M171': ('N3',), 'M172': ('N71',)}; D = []; CJ = {}
for var in ('Piston', 'Tensores'):
    for r in csv.DictReader(open(SC / f'carro/datos-v18/extremos-{var}.csv', encoding='utf-8-sig'), delimiter=';'):
        x = {k: g(r[k]) for k in ('N', 'Vy', 'Vz', 'T', 'My', 'Mz')}
        if r['barra'] in RA and r['nudo'] in RA[r['barra']]: D.append((var, r['barra'], r['comb'], x))
        if r['barra'] in ('M2', 'M4') and re.match('I-', r['comb']): CJ.setdefault((var, r['barra'], r['nudo']), []).append(x)
def qb(x):                                                        # brida de la diagonal sobre los dos cordones alma-tapa, largo 220, separación 166; toda la fuerza como normal al cordón (lado seguro)
    return (abs(x['N']) / 440 + abs(x['Mz']) * 1e3 * 3 / 220**2 + (abs(x['My']) + abs(x['T'])) * 1e3 / (166 * 220) + hypot(x['Vy'], x['Vz']) / 440) * 1e3
QB = max(qb(d[3]) for d in D); v('Cordones', 'Alma–tapa superior bajo la brida de la diagonal, filete de 4', QB, min(W4, .75 * .6 * FU * 4.8), 'N/mm')
RG = {}
for var, b_, comb, x in D:
    if re.match('I-', comb): RG.setdefault((var, b_), []).append(x)
QI = max(qb({k: max(x[k] for x in L) - min(x[k] for x in L) for k in L[0]}) for L in RG.values()) / 1.5      # rango entre las combinaciones del caso I
v('Cordones', 'Alma–tapa superior: fatiga de la garganta (cat. F)', QI / (.707 * 4), fsr('F'), 'MPa')
MB = max(d[3]['N'] for d in D); v('Cordones', 'Brida de la diagonal–tapa, contorno, filete de 5', QB, W5, 'N/mm')
# --- cajón
de('Cajón', 'Cajón junto a la rueda: axial, flexión y par del motor', 'Junto a la rueda: axial, flexión y par del motor')
dN = max(max(x['N'] for x in L) - min(x['N'] for x in L) for L in CJ.values()); Nw = [f['N'] / f['nu'] for f in n.C12]
yA = [(2 * 220 * 4.8, 110.), (180 * 6.35, 220 + 3.175), (180 * t.T_FON, -t.T_FON / 2)]; AS = sum(a for a, _ in yA); yg = sum(a * y for a, y in yA) / sum(a for a, _ in yA); Ic = 2 * 4.8 * 220**3 / 12 + sum(a * (y - yg)**2 for a, y in yA); WV = Ic / (226.35 - yg)
DS = dN / 1.5 * 1e3 / AS + ((max(Nw) - min(Nw)) * .037 * 1e6 + 2 * TN * 1e3) / WV      # axial, rueda a 37 mm del extremo de la brida, arranque y frenado
v('Cajón', "Tapa en el extremo de la brida de 28.6: fatiga (cat. E')", DS, fsr("E'"), 'MPa'); 
DP = dN / 1.5 * 1e3 / AS + ((max(Nw) - min(Nw)) * (t.X0 - 1103.3) * 1e3) * (yg + t.T_FON) / Ic       # momento máximo del voladizo, en el eje de la brida de la diagonal
v('Cajón', 'Extremo de la pared lateral: fatiga (cat. E)', DP, fsr('E'), 'MPa')
def dsv(x, y, w):                                                 # rango de tensión del cajón en la sección x, a la altura y, con la fracción w del fondo (sin contar la pared)
    a_ = [(2 * 220 * 4.8, 110.), (180 * 6.35, 220 + 3.175), (180 * t.T_FON * w, -t.T_FON / 2)]; A_ = sum(a for a, _ in a_); y0 = sum(a * b for a, b in a_) / A_; I_ = 2 * 4.8 * 220**3 / 12 + sum(a * (b - y0)**2 for a, b in a_)
    return dN / 1.5 * 1e3 / A_ + ((max(Nw) - min(Nw)) * (t.X0 - x) * 1e3) * abs(y - y0) / I_
# de acá a x = 1132 hay dos caminos en paralelo (alma y pared). La estática da la fuerza de la sección; se verifica con toda en el alma (la pared en cero) y con toda la parte de la pared en la pared. Cualquier reparto real queda entre los dos. El par del motor no pasa por este tramo: entra al cajón por la garra, en x de 780 a 1040.
LF = t.XF - t.XL; U = lambda l: 3 * l**2 / (3 * l**2 + 180.**2) * (1 - 2.4 / l)      # AISC 360-22, tabla D3.1, caso 4: parte del fondo que sigue trabajando a una distancia l de su punta (interpretación: la tabla es para rotura; acá mide el retraso de corte también en fatiga)
FF = dsv(t.XL, -t.T_FON / 2, U(LF)) * 180 * t.T_FON * U(LF)
v('Cajón', 'Fondo–alma, tramo bajo la pared, filete de 4: fatiga (cat. F)', FF / (2 * LF * .707 * 4), fsr('F'), 'MPa')
v('Cajón', 'Alma donde empieza la pared, toda la fuerza en el alma: fatiga (cat. E)', dsv(t.XL, 0., U(LF)), fsr('E'), 'MPa')
v('Cajón', 'Alma donde termina el fondo, toda la fuerza en el alma: fatiga (cat. E)', dsv(t.XF, 0., 0.), fsr('E'), 'MPa')
PW = 2 * t.T_LAT * 220
v('Cordones', 'Pared–tapa superior, filete de 6 corrido: empuje lateral en 150 mm', Hm * rb * 1e3 / 150, W5, 'N/mm')
c = CH['Puerta de punta: golpe del paragolpe']; v('Cajón', 'Tapa de cabecera de 19.05, F-36: golpe contra el tope', c[2] / 1e3 * 149.3 / 133.4, c[3] / 1e3 * 345. / 225., 'kN·m')
# --- cajón entre las diagonales: los dos extremos de base soldada más cargados (x = 722.5), con el par de la rueda corrido hasta ahí y el momento de RISA en esa sección
XB = 612.5 + 110; LB = (1250. - XB) / 1e3
def rg(L): return max(L) - min(L)
MR = max(rg([x['Mz'] + e * x['Vy'] * LB for x in L]) for (_, _, nu_), L in CJ.items() for e in (1, -1)) / 1.5
def sb(y): return dN / 1.5 * 1e3 / AS + (rg(Nw) * (t.X0 - 1103.3) * 1e3 + 4 * TN * 1e3 + MR * 1e6) * abs(y - yg) / Ic      # el par del motor entra por el alma de afuera: se cuenta entero en ella (el doble del reparto parejo)
v('Cajón', "Tapa en el extremo de la brida de la columna: fatiga (cat. E')", sb(226.35), fsr("E'"), 'MPa')
XC = 1103.3 - 110; Mc_ = max(rg([x['Mz'] + e * x['Vy'] * (1250. - XC) / 1e3 for x in L]) for L in CJ.values() for e in (1, -1)) / 1.5
v('Cajón', "Tapa en el extremo de adentro de la brida de la diagonal: fatiga (cat. E')", dN / 1.5 * 1e3 / AS + (rg(Nw) * (t.X0 - 1103.3) * 1e3 + 4 * TN * 1e3 + Mc_ * 1e6) * abs(226.35 - yg) / Ic, fsr("E'"), 'MPa')
v('Base del larguero', "Fondo en el extremo de la base de 22.23: fatiga (cat. E')", sb(-t.T_FON), fsr("E'"), 'MPa')
# --- base del larguero (conducida): M120 y M121 en N11 y N67. La base toma apoyo en el canto de la tapa y del fondo; el alma no se cuenta. Una combinación por vez.
LG = {}; YC = sum(t.BL_Y) / 2; HB = t.YS - t.YI; EB = (t.LE[1] + t.T_AL - t.Z0) / 1e3      # del eje de la testera a la cara del alma, m
for var in ('Piston', 'Tensores'):
    for r in csv.DictReader(open(SC / f'carro/datos-v18/extremos-{var}.csv', encoding='utf-8-sig'), delimiter=';'):
        if (r['barra'], r['nudo']) in (('M120', 'N11'), ('M121', 'N67')): LG.setdefault((var, r['barra']), []).append((r['comb'], {k: g(r[k]) for k in ('N', 'Vy', 'Vz', 'T', 'My', 'Mz')}))
def bl(x):                                                        # kN y kN·m a: tira arriba, tira abajo, N/mm máximo arriba y abajo, tracción por bulón
    mz, my = abs(x['Mz']) + abs(x['Vy']) * EB, abs(x['My']) + abs(x['Vz']) * EB; b_ = (t.YS - YC) / HB; N_ = abs(x['N']); c_ = mz / (HB / 1e3)
    A_, B_ = N_ * (1 - b_) + c_, N_ * b_ + c_; f = my * 1e6 * 3 / 220**2; h_ = hypot(x['Vy'], x['Vz']) * 1e3 / 440 + abs(x['T']) * 1e6 / (220 * HB)
    return A_, B_, hypot(A_ * 1e3 / 220 + f, h_), hypot(B_ * 1e3 / 220 + f, h_), N_ / 4 + mz / (2 * .116) + my / (2 * .164)
BL = [bl(x) for L in LG.values() for _, x in L]; W4F = min(W4, .75 * .6 * FU * 4.8); TB4 = max(b[4] for b in BL); TB_ = t.T_BL
v('Base del larguero', 'Base de 22.23: flexión entre tapa y fondo', 2 * TB4 * (t.YS - t.BL_Y[1]) * (t.BL_Y[1] - t.YI) / HB / 1e3, .9 * F36 * (220 - 2 * 16) * TB_**2 / 4e6, 'kN·m')
v('Base del larguero', 'M16: barrido de la rosca en la base, con el pretensado', 91. + TB4, .75 * .6 * FU36 * .875 * pi * 16 * 16 / 1e3, 'kN')
v('Base del larguero', 'Base–tapa superior, filete de 4', max(b[2] for b in BL), W4F, 'N/mm'); v('Base del larguero', 'Base–fondo, filete de 4', max(b[3] for b in BL), W4F, 'N/mm')
QL = [bl({k: rg([x[k] for c_, x in L if re.match('I-', c_)]) for k in ('N', 'Vy', 'Vz', 'T', 'My', 'Mz')}) for L in LG.values()]
v('Base del larguero', 'Base–fondo: fatiga de la garganta (cat. F)', max(b[3] for b in QL) / 1.5 / (.707 * 4), fsr('F'), 'MPa')
VB4 = max(hypot(x['Vy'], x['Vz']) / 4 + abs(x['T']) / (4 * hypot(.082, .058)) for L in LG.values() for _, x in L); AB_ = pi * 64
v('Base del larguero', 'M16 8.8: tracción con corte', TB4, .75 * min(600., 1.3 * 600 - 600 / (.75 * 360) * VB4 * 1e3 / AB_) * AB_ / 1e3, 'kN')
# diafragma de 612.5: el par tapa–fondo entra al cajón como flujo de corte (Bredt); el diafragma le entrega al fondo la mitad de la tira, por el agujero alargado de 42 × 20 soldado a la platina
def lg(x): return (abs(x['Mz']) + abs(x['Vy']) * EB) / (HB / 1e3) / 2 * 1e3 / (2 * 22 + pi * 20)
v('Base del larguero', 'Fondo–platina del diafragma, filete de 4 en el agujero alargado', max(lg(x) for L in LG.values() for _, x in L), W4F, 'N/mm')
v('Base del larguero', 'Fondo–platina: fatiga de la garganta (cat. F)', max(lg({k: rg([x[k] for c_, x in L if re.match('I-', c_)]) for k in ('Mz', 'Vy')}) for L in LG.values()) / 1.5 / (.707 * 4), fsr('F'), 'MPa')
v('Base del larguero', 'Fondo en el agujero alargado, sección neta: fatiga (cat. E)', sb(-t.T_FON) * 180 / (180 - 42), fsr('E'), 'MPa')
# --- entrega de fuerza del cajón a la pared, con la pared tomando toda su parte: cordón vertical de 4.5 en 220, pared–tapa de 6 en XE - XL y pared–fondo de 5 en XF - XL; grupo elástico con axial, flexión y corte
hq = 2 * sqrt(max(118**2 - (t.X0 - t.XE)**2, 0.)); a_ = [(2 * 220 * 4.8 - 9.6 * hq + PW, 110.), (180 * 6.35, 223.175)]; A_ = sum(a for a, _ in a_); y0 = sum(a * b for a, b in a_) / A_
I_ = (9.6 + 2 * t.T_LAT) * 220**3 / 12 - 9.6 * hq**3 / 12 + sum(a * (b - y0)**2 for a, b in a_); Mx = (max(Nw) - min(Nw)) * (t.X0 - t.XE) * 1e3
SR = dN / 1.5 * 1e3 / A_ + Mx * y0 / I_ + SL(ra * (t.XE - t.XL) / 1e3) * 243 / 220; v('Cajón', 'Rincón R25 amolado de la pared: cajón más empuje lateral, fatiga (cat. C)', SR, fsr('C'), 'MPa')
Np = PW / 2 * (dN / 1.5 * 1e3 / A_ + Mx * (y0 - 110) / I_); Mp_ = Mx * t.T_LAT * 220**3 / 12 / I_; Lp = t.XE - t.XL
Vp = (max(Nw) - min(Nw)) * 1e3 * t.T_LAT * 220 / (2 * t.T_LAT * 220 + 9.6 * (220 - hq))
G = [q for i in range(200) for q in ((0, -110 + 220 * (i + .5) / 200, 1.1 * .707 * 4.5), (Lp * (i + .5) / 200, 110, Lp / 200 * .707 * 6), (LF * (i + .5) / 200, -110, LF / 200 * .707 * 5))]
Ag = sum(a for *_, a in G); xg = sum(x * a for x, _, a in G) / Ag; yw = sum(y * a for _, y, a in G) / Ag; Jg = sum(((x - xg)**2 + (y - yw)**2) * a for x, y, a in G); MT = Mp_ + Np * yw + Vp * (Lp - xg)
v('Cordones', 'Pared: entrega de la fuerza del cajón (vertical, tapa y fondo), toda su parte en la pared: fatiga (cat. F)', max(hypot(Np / Ag - MT * (y - yw) / Jg, s * Vp / Ag + MT * (x - xg) / Jg) for x, y, _ in G for s in (1, -1)), fsr('F'), 'MPa')
ip = [k for k, x in enumerate(R) if x[1].startswith('Pared de 19.05: fatiga en el cordón')][0]; Sp = R[ip][2] + dN / 1.5 * 1e3 / A_ + Mx * abs(y0 - 82) / I_      # al empuje lateral se le suma el cajón a la altura del eje, en el pie del Ø236
R[ip] = (R[ip][0], 'Pared: pie del cordón Ø236, empuje lateral invertido más cajón: fatiga (cat. E)', Sp, R[ip][3], 'MPa', Sp / R[ip][3])
# el otro extremo: hasta x = 1132 la pared no tomó nada; todo pasa por media vuelta del Ø236 (4.5) y por el cordón pared–tapa (6), de 1132 a la punta. Equilibrio de la sección: axial, flexión y corte, la mitad por lado
XH = t.X0 - 118.; yn = (2 * 220 * 4.8 * 110. + 180 * 6.35 * 223.175) / (2 * 220 * 4.8 + 180 * 6.35); N2 = dN / 1.5 / 2 * 1e3; V2 = (max(Nw) - min(Nw)) / 2 * 1e3; M2 = V2 * 118.
G0 = [q for i in range(300) for q in ((t.X0 + 116 * cos(pi / 2 + pi * (i + .5) / 300), 82 + 116 * sin(-pi / 2 + pi * (i + .5) / 300), pi * 116 / 300 * .707 * 4.5), (XH + (t.X1 - XH) * (i + .5) / 300, 220., (t.X1 - XH) / 300 * .707 * 6)) if q[1] > 0]
def grupo(G, N, V, M, x0, y0):                                    # tensión máxima en la garganta, método elástico
    a = sum(q[2] for q in G); xg = sum(q[0] * q[2] for q in G) / a; yg = sum(q[1] * q[2] for q in G) / a; J = sum(((q[0] - xg)**2 + (q[1] - yg)**2) * q[2] for q in G); m = M + N * (yg - y0) + V * (xg - x0)
    return max(hypot(N / a - m * (y - yg) / J, s * V / a + m * (x - xg) / J) for x, y, _ in G for s in (1, -1)), a
v('Cordones', 'Pared: Ø236 y tapa, toda la fuerza en el alma hasta 1132: fatiga (cat. F)', max(grupo(G0, s * N2, V2, M2, XH, yn)[0] for s in (1, -1)), fsr('F'), 'MPa')
# --- brida de la diagonal comprimida: la cartela apoya en el centro y las almas están a 83; franja de 220, sin contar la placa de arriba
QC = max(abs(x['N']) / 220 * 1e3 + 6 * (abs(x['Mz'])) * 1e6 / 220**2 for _, _, _, x in D)
v('Cajón', 'Brida de la diagonal de 28.6: flexión entre almas, por mm de largo', QC * 166 / 4 / 1e3, .9 * F36 * 28.6**2 / 4 / 1e3, 'kN·mm/mm')
# --- soporte del reductor: placa con 4 M16 en las patas, cajón de nervios por debajo y brazo en la misma chapa de 12.7 de la garra, tomada con los 4 M16 de la garra
SO = 'Soporte del reductor'; AB = pi * 64; ZV = (t.ZV0 + t.ZV1) / 2; bx = t.PX[1] - t.PX[0]; bz = t.PZ[1] - t.PZ[0]; ab = (bx - t.N_B) / 2      # ab: del bulón a la cara del nervio
hv = t.V_Y1 - t.V_Y0; Sv = t.T_GAR * hv**2 / 6; Iv = Sv * hv / 2; xb = t.XG + t.G_DX; xc = sum(t.PX) / 2; ec = (t.X0 - xc) / 1e3      # brazo; última fila de bulones; centro de las patas; excentricidad del eje de rueda a las patas
KV = 200e3 * Iv / (((t.X0 - xb)**3 - (t.X0 - t.S_X[0])**3) / 3) / 1e3      # rigidez vertical del brazo en la rueda, kN/mm: cota de arriba (solo cede el tramo libre; garra, patas y reductor rígidos)
# lo que la rueda se mueve respecto de la garra cuando su carga varía rg(Nw): flexión del cajón entre los bulones de la garra (810 y 1010) y la rueda, corte, eje y rodamiento
_x = [810 + (i + .5) / 2 for i in range(880)]; _m = lambda x: t.X0 - max(x, 1103.3); _f = lambda p: sum(_m(x) * max(p - x, 0.) / 2 for x in _x) / (200e3 * Ic)
DF = (_f(t.X0) - _f(1010.) * 440 / 200) * rg(Nw) * 1e3; DC = rg(Nw) * 1e3 * ((t.XE - 1103.3) / (9.6 * 220) + (t.X0 - t.XE) / ((9.6 + 2 * t.T_LAT) * 220)) / 77e3
DE = rg(Nw) * 1e3 * n.L**2 / (16 * 200e3 * pi * 80**4 / 64) * (ZV - t.Z_RE - 16.5); DR = .02; DT = DF + DC + DE + DR      # DR: rodamiento, supuesto S-CR58; mm
RS, RA = nt.RS, nt.RA                                             # RS: el brazo sigue a la garra y la rueda se mueve DT; RA: luz de 0.03 mm sin llenar bajo las patas
print('soporte: rigidez', round(KV), 'kN/mm; mm de cajón, corte, eje y rodamiento:', [round(q, 4) for q in (DF, DC, DE, DR)], 'total', round(DT, 3), '->', round(KV * DT, 1), 'kN; luz de 0.03 ->', round(KV * .03, 1), 'kN'); assert KV * DT <= RS + .05 and KV * .03 <= RA + .05, 'subir RS o RA en numeros_tapas.py'
RM = RS * 1.5 + RA; TM, TF = 1.2 * TP + 1.5 * M_E + RM * ec * 1e3, 2 * TN + RS * ec * 1e3; WS = 1.5 * (nt.W + .25); k1 = (t.PZ[1] - ZV) / bz      # par en el centro de las patas, N·m; peso; la fila de adelante toma k1 veces la fuerza
v(SO, 'Fuerza sobre el eje hueco del KL2 (catálogo, 21 a 40 rpm)', RS + RA + nt.W, 18.8, 'kN')
Tb = lambda T, R, W: T / bx / 2 + (R * k1 + W) / 2
TT, TR = Tb(TM, RM, WS), Tb(TF, RS, 0.); At = 157.; lg = 28. + t.T_LM + t.S_T + 3.; kb = 207e3 * AB / lg; km = 100e3 * 16 * .77871 * exp(.61616 * 16 / lg); CB = kb / (kb + km)      # Shigley ec. 8-23 y tabla 8-8, todo el agarre como fundición (lado seguro)
v(SO, 'M16 8.8 de las patas: tracción', TT, .75 * .75 * 800 * AB / 1e3, 'kN'); v(SO, 'Patas: tracción contra el pretensado de 91 kN (no se separan)', TT, 91., 'kN')
v(SO, f'M16 de las patas: fatiga (cat. G), con el {CB:.0%} del rango que toma el bulón pretensado', CB * TR * 1e3 / At, max(6900 * (.39 / NC)**(1 / 3), 48.), 'MPa')
wb = 2 * (t.PZ[0] - t.ZV1); v(SO, 'Placa de 19.05 bajo las patas: flexión entre el bulón y el nervio', TT * ab / 1e3, .9 * F24 * wb * t.S_T**2 / 4 / 1e6, 'kN·m')
v(SO, 'Placa de 19.05 al pie del nervio: fatiga (cat. C)', 6 * TR * ab * 1e3 / (wb * t.S_T**2), fsr('C'), 'MPa')
Am = (t.N_B - t.N_T) * (t.N_H + (t.S_T + t.C_T) / 2); qT, qF = TM * 1e3 / (2 * Am), TF * 1e3 / (2 * Am); v(SO, 'Cierre inferior de 6.35: corte por el par', qT / t.C_T, .9 * .6 * F24, 'MPa')
qn = lambda T, R, W: (T / t.N_B / 2 + (R * k1 + W) / 2) * 1e3 / wb      # un nervio, frente al bulón: el par da ±T/N_B en dos filas; la fuerza, la mitad por nervio
v(SO, 'Placa–nervio, dos filetes de 5', hypot(qT, qn(TM, RM, WS)) / 2, min(W5, .75 * .6 * FU * t.N_T / 2), 'N/mm'); v(SO, 'Placa–nervio: fatiga (cat. F)', hypot(qF, qn(TF, RS, 0.)) / 2 / (.707 * 5), fsr('F'), 'MPa')
v(SO, 'Nervio–cierre inferior, filete de 5 por afuera', qT, W5, 'N/mm'); v(SO, 'Nervio–cierre inferior: fatiga (cat. F)', qF / (.707 * 5), fsr('F'), 'MPa')
A0 = t.N_B * (t.N_H + t.C_T); bp = t.S_X[1] - t.S_X[0]
v(SO, 'Cajón de nervios–chapa, filete de 5 en el contorno', TM * 1e3 / (2 * A0) + (RM + WS) * 1e3 / (2 * bp), min(W5, .75 * .6 * FU * t.C_T), 'N/mm'); v(SO, 'Cajón de nervios–chapa: fatiga (cat. F)', (TF * 1e3 / (2 * A0) + RS * 1e3 / (2 * bp)) / (.707 * 5), fsr('F'), 'MPa')
# brazo: en cada sección, el par del reductor más la fuerza por su distancia a la rueda; el peso, si lo toma el soporte, lo tuerce
T0, F0 = 1.2 * TP, 2 * TN; ms = lambda x: T0 + 1.5 * M_E + (RM * (t.X0 - x) + WS * abs(t.X0 - 169. - x)); mf = lambda x: F0 + RS * (t.X0 - x)
xs = t.V_X; tw = WS * 1e3 * (t.ZK - ZV); hx = hypot(ms(xs) * 1e3 / Sv, 1.732 * 3 * tw / (hv * t.T_GAR**2))
v(SO, 'Brazo de 12.7 × 127, F-36, junto a la garra: flexión y torsión por el peso', hx, .9 * F36, 'MPa')
v(SO, 'Brazo donde termina el rincón R25 amolado: fatiga (cat. C)', mf(xs + 25) * 1e3 / Sv, fsr('C'), 'MPa')
yc_ = (t.V_Y0 + t.V_Y1) / 2; yf = max(abs(t.YQ - t.S_T - t.N_H - t.C_T - yc_), abs(t.YQ - yc_)); v(SO, 'Brazo en el comienzo de los cordones del soporte: fatiga (cat. E)', mf(t.S_X[0]) * 1e3 / Iv * yf, fsr('E'), 'MPa')
# --- garra: 4 M16, tiro de vuelco
FG = n.FG; ex, ey = t.G_DX, (t.G_Y[1] - t.G_Y[0]) / 2; yc = sum(t.G_Y) / 2; S2 = 4 * (ex**2 + ey**2)
MG_ = 1.2 * TP + 1.5 * M_E + RM * (t.X0 - t.XG) + WS * abs(t.X0 - 169. - t.XG); Mz = MG_ / 1e3; V1 = hypot(MG_ * ey / S2, MG_ * ex / S2 + (FG + RM + WS) / 4)      # par del reductor, fuerza y peso, llevados al centro de los 4 bulones
eg = (t.ZG + t.T_GAR / 2) - (t.Z0 + 47.5); ML = FG * eg + WS * (t.ZK - ZV); T1 = ML / (2 * 2 * ey)
AB = pi * 64; FNT, FNV = .75 * 800, .45 * 800; v('Garra antivuelco', 'M16 8.8: corte del bulón', V1, .945 * .75 * FNV * AB / 1e3, 'kN')
fnt = min(FNT, 1.3 * FNT - FNT / (.75 * FNV) * V1 * 1e3 / AB); v('Garra antivuelco', 'M16 8.8: tracción con corte', T1, .75 * fnt * AB / 1e3, 'kN')
v('Garra antivuelco', 'M16: barrido de rosca en la barra de 19.05, con el pretensado', 91. + T1, .75 * .6 * FU36 * .875 * pi * 16 * 16 / 1e3, 'kN')
v('Garra antivuelco', 'M16: aplastamiento de la pierna de 12.7', V1, .75 * min(2.4 * 16 * 12.7 * FU, 1.2 * (30 - 9) * 12.7 * FU) / 1e3, 'kN')
MG = FG * eg; v('Garra antivuelco', 'Pierna y labio de 12.7: flexión', MG / 1e3, .9 * F24 * 150 * 12.7**2 / 4 / 1e6, 'kN·m')
v('Garra antivuelco', 'Labio–pierna, dos filetes de 5 en 150 mm', (FG / 300 + MG / (12.7 * 150)) * 1e3, W5, 'N/mm')
Ls = 4 * t.G_L; lb = t.XL - 4.8 - t.XG + t.G_L / 2; Sb = (2 * lb * (2 * ey) ** 2 / 4 * 2 + 4 * lb**3 / 12) / hypot(lb / 2, ey + t.B_BAR / 2); qb = lambda V, M: hypot(V / (4 * lb), 0.) * 1e3 + M * 1e3 / Sb      # cuatro cordones de largo lb; momento polar respecto del centro
v('Garra antivuelco', 'Barras roscadas–alma, filete de 4, con el par del reductor', qb(FG + RM + WS, MG_), min(W4, .75 * .6 * FU * 4.8), 'N/mm')
v('Garra antivuelco', 'M16 de la garra pretensados, caras granalladas sin pintar (clase B): deslizamiento', V1, .85 * .50 * 1.13 * 91. * (1 - T1 / (1.13 * 91.)), 'kN')
MF_ = 2 * TN + RS * (t.X0 - t.XG); v('Garra antivuelco', 'Barras roscadas–alma: fatiga (cat. F)', qb(RS, MF_) / (.707 * 4), fsr('F'), 'MPa')
# conducida: el alma sola lleva FG como franja vertical apoyada en fondo y tapa, de ancho igual al largo de la barra (hipótesis: la barra reparte FG en todo su largo)
Pf = ML / (2 * ey) * 1e3; sw = max(Pf * (y - t.YI) * (t.YS - y) / (t.YS - t.YI) for y in t.G_Y) / ((t.XL - 4.8 - t.XG + t.G_L / 2) * t.T_AL**2 / 4)
v('Garra antivuelco', 'Alma con el tiro de vuelco y el peso del reductor, flexión fuera de su plano', sw, .9 * F24, 'MPa')
if __name__ == '__main__':
    gr = ''
    for a, b, d, c, u, x in R:
        if a != gr: print('--', a); gr = a
        print(f'{b:66} {d:8.2f} / {c:8.2f} {u:5} {x:.2f}', '' if x <= .8 else '<-- pasa de 0.80')
    hs = 2856.; print('rodamiento fijo con', hs, 'h:', round(PF * (60 * n.RPM * hs / 1e6)**.3 / 264., 2))
