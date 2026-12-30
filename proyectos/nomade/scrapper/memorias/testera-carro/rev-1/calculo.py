"""Cuentas de la testera propia (testera.py). Uso: python3 calculo.py. Sin memoria emitida: a verificar.
Cargas: RISA V28 con pistones (ruedas); V20 Articulada con pistones (cajón y diagonales), tal como salen del reporte. Resistencia AISC 360-22 LRFD; rueda, eje y rodamientos CMAA 70-2015 sin nu; fatiga AISC 360-22 ap. 3 sin nu, con n = 1.2e6 ciclos (D-125)."""
import sys, csv, re, types
from math import exp, pi, acos, hypot, sqrt, cos, sin, radians, tan, log
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / 'rev-0')]
import numeros_tapas as nt, testera as t, eje_cmaa as ec
n = nt.corre(); SC = H.parents[2]; g = lambda s: float(s.replace('.', '').replace(',', '.')) if s else 0.
TP, TN, M_E = n.T_PAT, n.T_PLACA, nt.W * nt.XG                    # N·m con la rueda patinando (sin nu), de servicio, y del peso del KL2
F24, FU, F36, FU36, FEXX = 235., 360., 345., 490., 480.           # MPa; F-36 en bridas, paredes y barras roscadas
FAL = 325.                                                       # F-36 de más de 63 a 80 mm, la barra o chapa de partida del alojamiento (IRAM-IAS U 500-503:2012, tabla 1; 345 de 16 a 40)
R = []                                                            # (grupo, verificación, demanda, capacidad, unidad)
def v(gr, nom, d, c, u): R.append((gr, nom, d, c, u, d / c))
CF = {'B': 12., 'C': 4.4, 'D': 2.2, 'E': 1.1, "E'": .39}; TH = {'B': 110., 'C': 69., 'D': 48., 'E': 31., "E'": 18.}; NC = 1.2e6
def fsr(k): return max(690 * (1.5 / NC)**.167, 55.) if k == 'F' else max(6900 * (CF[k] / NC)**(1 / 3), TH[k])      # ec. A-3-2M y A-3-1M
CH = {c[0]: c for c in n.CH}
def de(gr, clave, nom): c = CH[clave]; k = 1e3 if c[4] == 'kN·mm' else 1.; v(gr, nom, c[2] / k, c[3] / k, 'kN·m' if k > 1 else c[4])
# --- rueda, eje y rodamientos
de('Rueda y eje', 'Rueda: presión y vida (CMAA 4.13.3, clase F)', 'Rueda Ø200, 262 BHN: presión y vida, clase F')
de('Rueda y eje', 'Pestaña de la rueda: flexión', 'Pestaña de la rueda: flexión por el empuje lateral')
de('Rueda y eje', 'Eje: caso extremo, rueda patinando', 'Eje: resistencia, rueda patinando')
WB5 = pi * 50**3 / 32
de('Rueda y eje', 'Eje: fatiga bajo el cubo de la rueda', 'Eje: fatiga bajo la rueda')
de('Rueda y eje', 'Eje: fatiga en el hombro del rodamiento', 'Eje: fatiga en el hombro del rodamiento')
de('Rueda y eje', 'Eje: fatiga en el escalón de la punta', 'Eje: control en el escalón de la punta, mayor oblicuidad en todas las vueltas')
de('Rueda y eje', 'Eje: fatiga en el chavetero del reductor', 'Eje: control en el chavetero del reductor, mayor oblicuidad en todas las vueltas')
EJ = ec.secciones()                                               # CMAA 4.11.4 en las seis secciones
assert max(max(r[1]) for r in EJ) <= 1.
for i, nom, cap in ((1, 'Eje: torsión más corte, rueda patinando', n.SU / 5 / sqrt(3)), (3, 'Eje: fatiga de torsión más corte', n.SE / n.KC / sqrt(3))):
    z = max(EJ, key=lambda r: r[1][i]); v('Rueda y eje', nom + ' (' + z[0][0].lower() + z[0][1:] + ')', z[1][i] * cap, cap, 'MPa')
kv = (60 * n.RPM * 40000 / 1e6)**.3; q_ = n.C12
v('Rueda y eje', 'Anillo de retención de Ø80: apoyo en la ranura del eje', n.gH['H'] * 1e3 / (pi / 4 * (80**2 - 76.5**2)), .5 * n.FY41, 'MPa')
P0 = max((z['R'] + 3. * z['H']) / z['nu'] for z in n.F); assert 275 / P0 >= 3; v('Rueda y eje', f'Rodamiento 22216: carga estática (reserva {275 / P0:.2f}, mínimo 3)', P0, 275., 'kN')
HCR, HCD = 14 - 9 - .8, 9 - 5.5 - .6                                # apoyo en el cubo: alto de la chaveta menos el chavetero del eje y el chaflán comercial máximo (DIN 6885)
FYCH = 430.                                                       # chavetas SAE 1045, fluencia 430 a 550 MPa: más blandas que el eje, reserva de 1.5 o más
v('Rueda y eje', 'Chaveta de la rueda 22 × 14 × 60, rueda patinando', TP / 42.5 * 1e3 / (HCR * (t.LCR - 22)), FYCH / 1.5, 'MPa')
FYRU = 430.                                                       # fluencia mínima del acero de la rueda en el cubo, exigida en la compra (D-CR61): con los 262 BHN pedidos por la CMAA
v('Rueda y eje', 'Cubo de la rueda en el chavetero, rueda patinando', TP / 42.5 * 1e3 / (HCR * (t.LCR - 22)), FYRU / 1.5, 'MPa')
v('Rueda y eje', 'Chaveta del reductor 14 × 9 × 107, rueda patinando', TP / 25 * 1e3 / (HCD * t.LCD), FYCH / 1.5, 'MPa')
FE = .15 * 200e3 * .059 * (1 - (85 / 130)**2) / 170 * pi * 85 * 70 / 1e3; v('Rueda y eje', 'Extractor de la rueda, 4 M10 8.8', FE, 4 * .75 * .75 * 800 * pi * 25 / 1e3, 'kN')
# --- alojamientos y paredes
de('Alojamiento y pared', 'Lateral: flexión del puente sobre el agujero', 'Pared, contada con 12.7: puente sobre el agujero Ø160')
de('Alojamiento y pared', 'Lateral: aplastamiento de la espiga', 'Pared, contada con 12.7: aplastamiento del alojamiento')
de('Alojamiento y pared', 'Lateral: desgarro sobre el agujero', 'Pared, contada con 12.7: desgarro sobre el agujero')
Hm = n.gH['H']; HS = max(z['H'] / z['nu'] for z in n.C12)              # empuje lateral xnu y de servicio
# empuje lateral: el alojamiento abulonado (Ø222) es rígido y la pared trabaja a sus costados, apoyada en el diafragma y en la cabecera; no se cuenta la tapa superior
s1, s2 = t.X0 - t.XL, t.X1 - t.X0; ra, rb = s2 / (s1 + s2), s1 / (s1 + s2); mb = max(ra * (s1 - t.D_BR / 2), rb * (s2 - t.D_BR / 2)) / 1e3; hp = t.YS - t.YLB
v('Alojamiento y pared', 'Pared de 19.05: flexión hacia afuera por el empuje lateral', Hm * mb, .9 * F36 * hp * t.T_LAT**2 / 4 / 1e6, 'kN·m')
SL = lambda M: 2 * HS * M * 1e6 / (hp * t.T_LAT**2 / 6); mw = max(ra * (s1 - 113.5), rb * (s2 - 113.5)) / 1e3      # 113.5: pie del cordón pared-alma del Ø236
v('Alojamiento y pared', 'Pared de 19.05: fatiga en el cordón con el alma, empuje lateral invertido (cat. E)', SL(mw), fsr('E'), 'MPa')
# los 8 M12: R entra a E_ROD = 1.575 del medio de la pared (centro del rodamiento a 11.1 de la cara y medio de la pared a 9.525) y la pared le devuelve al alojamiento la flexión del empuje. El 22216 es oscilante: no le pasa al alojamiento el vuelco H·100 de la rueda, que ya está en las cargas radiales. Una combinación por vez
E_ROD = 11.1 - 9.525; assert abs(t.HI - 11.1 - n.L / 2) < .01
_v12 = lambda R, H: (R * E_ROD + H * ra * s1) / 1e3 / (4 * .093)
G12 = max((z for z in n.F if z['nu'] > 1), key=lambda z: _v12(z['R'], z['H']) + z['H'] / 8); TV12 = _v12(G12['R'], G12['H'])
v('Alojamiento y pared', '8 M12 del alojamiento: vuelco más empuje lateral', TV12, .75 * .75 * 800 * pi * 36 / 1e3, 'kN')
v('Alojamiento y pared', 'M8 de la cabecera más cargado: deslizamiento', Hm * rb / 2 + Hm * rb * t.YS / (4 * hypot(t.HI - t.E_M8, 108.)), .30 * 1.13 * .7 * 830 * 36.6 / 1e3, 'kN')
T12 = 15.                                                            # par de apriete de los M12, N·m. La tapa aprieta el aro y no apoya su brida: todo pasa por el aro de la tapa y el resalte
FA12, FI12 = T12 / (.12 * 12), T12 / (.2 * 12)                        # precarga mayor y menor, K = 0.12 y 0.20 (Shigley, ec. 8-27 y tabla 8-15), kN
F12 = FA12 + TV12 + G12['H'] / 8                                           # se suman enteros, sin descontar lo que la precarga alivia (lado seguro)
v('Alojamiento y pared', '8 M12: precarga, vuelco y empuje', F12, .75 * .75 * 800 * pi * 36 / 1e3, 'kN')
BR12 = .75 * .6 * FU36 * .875 * pi * 12 * 12 / 1e3; v('Alojamiento y pared', '8 M12: barrido de rosca en la pared', F12, BR12, 'kN')
v('Alojamiento y pared', '8 M12: el aro sigue apretado con el empuje lateral', Hm, 8 * FI12, 'kN')
_q12 = lambda z: _v12(z['R'], z['H']) / z['nu'] + z['H'] / z['nu'] / 8; GI12 = max((z for z in n.C12 if z['nu'] == 1.5), key=_q12); P12 = _q12(GI12)      # servicio, todo el empuje en un rodamiento
AT12 = pi / 4 * (12 - .9382 * 1.75)**2; FSG = lambda N: max(6900 * (.39 / N)**(1 / 3), 48.)      # tabla A-3.1, caso 8.5, categoría G
v('Alojamiento y pared', '8 M12: fatiga sin contar la precarga (cat. G)', P12 * 1e3 / AT12, FSG(NC), 'MPa')
v('Alojamiento y pared', 'Alojamiento: resalte del rodamiento, apriete y empuje', 6 * 8 * F12 * 1e3 * 8 / (pi * 134 * 10**2), .9 * FAL, 'MPa')      # el aro empuja en Ø134; brazo 8 hasta el medio de la pared de 10; los 8 bulones como el más cargado
v('Alojamiento y pared', 'Alojamiento: brida con la ranura del O-ring', 4 * 8 * F12 * 1e3 * 18 / (pi * 150 * 9.3**2), .9 * FAL, 'MPa')      # la pared de Ø140/Ø160 tira en Ø150 y la brida apoya, a lo sumo, en el círculo de los bulones: brazo 18. Quedan 12 - 2.7 = 9.3 bajo la ranura. Módulo plástico, F11
v('Alojamiento y pared', 'Tapas de F-36: aro de 12, apriete y empuje', 4 * 8 * F12 * 1e3 * 26 / (pi * 130 * 12**2), .9 * F36, 'MPa')      # el aro empuja en Ø134 y los bulones toman en Ø186: brazo 26. Módulo plástico, F11
TB8 = .7 * 830 * 36.6 / 1e3; v('Alojamiento y pared', 'M8 de la cabecera: barrido de rosca en el canto con el pretensado', TB8, .75 * .6 * FU36 * .875 * pi * 8 * 16 / 1e3, 'kN')      # largo roscado tomado 16 de los 25
F_EX = [x for x in R if x[1].startswith('Extractor')][0][2]
v('Rueda y eje', 'Extractor: barrido de rosca de los 4 M10 en el cubo', F_EX, 4 * .75 * .6 * FU36 * .875 * pi * 10 * 20 / 1e3, 'kN')      # Fu de la rueda contada con 490, bajo para 262 BHN
P_CAL = 200e3 * .059 * (1 - (85 / 130)**2) / (2 * 85); S_T = P_CAL * (130**2 + 85**2) / (130**2 - 85**2); S_CUB = sqrt(S_T**2 + P_CAL**2 + S_T * P_CAL)
v('Rueda y eje', 'Cubo de la rueda: calado con la interferencia máxima', S_CUB, F36 / 1.5, 'MPa')
# --- cordones del cabezal
W45 = .75 * .6 * FEXX * .707 * 4.5; W4 = .75 * .6 * FEXX * .707 * 4.; W5 = .75 * .6 * FEXX * .707 * 5.; q = n.q; qs = n.q / n.gR['nu']
v('Cordones', 'Pared–alma, media vuelta del Ø236 (contada con Ø220), filete de 4.5', q, min(W45, .75 * .6 * FU * 4.8), 'N/mm')
v('Cordones', 'Pared–alma: fatiga de la garganta (cat. F)', qs / (.707 * 4.5), fsr('F'), 'MPa'); v('Cordones', 'Pared–alma: fatiga del alma (cat. C)', qs / 4.8, fsr('C'), 'MPa')
RA = {'M169': ('N4',), 'M170': ('N72',), 'M171': ('N3',), 'M172': ('N71',)}; D = []; CJ = {}
for var in ('Piston',):
    for r in csv.DictReader(open(SC / f'carro/datos-v20/extremos-{var}.csv', encoding='utf-8-sig'), delimiter=';'):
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
# a la fila de rev-0 (V20) se le pone la carga de rueda de V28 y el empuje lateral de su misma combinación, a 147 del eje de la brida
EB_ = (t.X0 - 1103.3) / 1e3; AS_, WV_, WH_, _ = n.sec(); KV = 2 * (223.175 + 18.) / 166 * .1      # vuelco del empuje en el tramo sin fondo: momento del cajón que da en un alma la misma tensión que su cupla, kN·m por kN
ZC = max(n.F, key=lambda f: f['N'] * EB_ / WV_ + f['H'] * (EB_ / WH_ + KV / WV_))
_i = [k for k, x in enumerate(R) if x[1] == 'Junto a la rueda: axial, flexión y par del motor'][0]
SG = R[_i][2] + n.T_CAJ * 1e3 / WV_ + (ZC['N'] * EB_ - n.gC['N'] * n.E_BR / 1e3) * 1e6 / WV_ + ZC['H'] * (EB_ / WH_ + KV / WV_) * 1e6; R[_i] = R[_i][:2] + (SG,) + R[_i][3:5] + (SG / R[_i][3],)
QT = ZC['H'] * 1e3 * (110. - 82. + 100.) / (2 * 166 * 226.35)      # flujo de corte (Bredt) por la torsión: el empuje entra en el riel, 100 por debajo del eje
v('Cajón', 'Almas: corte con la torsión del empuje lateral', ZC['N'] * 1e3 / (2 * 220 * 4.8) + QT / 4.8, .9 * .6 * F24, 'MPa')
RJ = .75 * .8 * 4.8**2 * (1 + 3 * 220 / 232.7 * (4.8 / 6.35)**1.5) * sqrt(200e3 * F24 * 6.35 / 4.8) / 220      # J10-4 repartida en los 220 de la brida
v('Cajón', 'Alma bajo la brida de la diagonal: fluencia local', QB, 1. * F24 * 4.8, 'N/mm'); v('Cajón', 'Alma bajo la brida de la diagonal: abolladura local', QB, RJ, 'N/mm')
v('Cordones', 'Pared–alma, extremo de adentro: apoyo del empuje lateral, un filete de 4', Hm * ra * 1e3 / 220, W4, 'N/mm')
dN = max(max(x['N'] for x in L) - min(x['N'] for x in L) for L in CJ.values()); Nw = [f['N'] / f['nu'] for f in n.C12 if f['mot']]      # kN de servicio: carga de las ruedas motrices, que son las que llevan soporte, en todas las posiciones y combinaciones de los casos I y II
# rango que ve el cajón: el de una misma rueda en las siete posiciones (un punto del acero solo ve su rueda), caso I como en el resto de la fatiga (D-CR18). Nw junta las dos testeras y los casos I y II: queda solo para el soporte y el rodamiento, del lado seguro
RN, RH = {}, {}
for f in n.C12:
    if f['nu'] == 1.5: RN.setdefault(f['m'], []).append(f['N'] / f['nu']); RH[f['m']] = max(RH.get(f['m'], 0.), f['H'] / f['nu'])
WI = {k: (max(RN[k]) - min(RN[k]), RH[k], TN if k in n.MOT else 0.) for k in RN}      # rueda: rango vertical, empuje lateral y par
MV = max(n.MOT, key=lambda k: WI[k][0]); DV = WI[MV][0]; HL = max(WI[k][1] for k in n.MOT)      # rige la motriz, que suma el par; la conducida se comprueba abajo
EV = 223.175 + 18.                                                # el empuje entra en el riel (18 bajo el borde del cajón) y sin fondo solo lo toma la tapa: vuelco H·EV, cupla vertical entre las dos almas, a 166
yA = [(2 * 220 * 4.8, 110.), (180 * 6.35, 220 + 3.175), (180 * t.T_FON, -t.T_FON / 2)]; AS = sum(a for a, _ in yA); yg = sum(a * y for a, y in yA) / sum(a for a, _ in yA); Ic = 2 * 4.8 * 220**3 / 12 + sum(a * (y - yg)**2 for a, y in yA); WV = Ic / (226.35 - yg)
def iy(w=1.): return 2 * 220 * 4.8 * 83.**2 + (1 + w) * 6.35 * 180**3 / 12      # inercia horizontal: dos almas a 83 del eje, tapa y la fracción w del fondo
def sh(x, w=1., vt=0., h=None):                                   # empuje lateral, que cambia de sentido: flexión horizontal, que crece hasta el eje de la brida de la diagonal, más el vuelco con brazo vt (el tramo sin fondo, hasta 100; el diafragma de 1068 lo corta)
    h = HL if h is None else h; a_ = [(2 * 220 * 4.8, 110.), (180 * 6.35, 223.175), (180 * 6.35 * w, -3.175)]; y0 = sum(a * b for a, b in a_) / sum(a for a, _ in a_); I_ = 2 * 4.8 * 220**3 / 12 + sum(a * (b - y0)**2 for a, b in a_)
    return 2 * h * (t.X0 - max(x, 1103.3)) * 1e3 * 90 / iy(w) + 4 * h * EV / 166 * vt * 1e3 * max(y0 + 6.35 * (w > 0), 226.35 - y0) / I_
DS = dN / 1.5 * 1e3 / AS + (DV * .037 * 1e6 + 2 * TN * 1e3) / WV + sh(1213., 1., 37.)      # axial, rueda a 37 mm del extremo de la brida, arranque y frenado
v('Cajón', "Tapa en el extremo de la brida de 28.6: fatiga (cat. E')", DS, fsr("E'"), 'MPa'); 
DP = dN / 1.5 * 1e3 / AS + (DV * (t.X0 - 1103.3) * 1e3 + 4 * TN * 1e3) * (yg + t.T_FON) / Ic + sh(1103.3, 1., 100.)       # momento máximo del voladizo, en el eje de la brida de la diagonal
v('Cajón', 'Extremo de la pared lateral: fatiga (cat. E)', DP, fsr('E'), 'MPa')
def dsv(x, y, w, vt=0.):                                                 # rango de tensión del cajón en la sección x, a la altura y, con la fracción w del fondo (sin contar la pared)
    a_ = [(2 * 220 * 4.8, 110.), (180 * 6.35, 220 + 3.175), (180 * t.T_FON * w, -t.T_FON / 2)]; A_ = sum(a for a, _ in a_); y0 = sum(a * b for a, b in a_) / A_; I_ = 2 * 4.8 * 220**3 / 12 + sum(a * (b - y0)**2 for a, b in a_)
    return dN / 1.5 * 1e3 / A_ + (DV * (t.X0 - x) * 1e3 + 4 * TN * 1e3) * abs(y - y0) / I_ + sh(x, w, vt)
# de acá a x = 1132 hay dos caminos en paralelo (alma y pared). La estática da la fuerza de la sección; se verifica con toda en el alma (la pared en cero) y con toda la parte de la pared en la pared. Cualquier reparto real queda entre los dos. El par del motor entra por los bulones del soporte, a los dos lados de la rueda: se suma entero en el alma de afuera (el doble del reparto parejo).
LF = t.XF - t.XL; U = lambda l: 3 * l**2 / (3 * l**2 + 180.**2) * (1 - 2.4 / l)      # AISC 360-22, tabla D3.1, caso 4: parte del fondo que sigue trabajando a una distancia l de su punta (interpretación: la tabla es para rotura; acá mide el retraso de corte también en fatiga)
FF = dsv(t.XL, -t.T_FON / 2, U(LF), 100.) * 180 * t.T_FON * U(LF)
v('Cajón', 'Fondo–alma, tramo bajo la pared, filete de 4: fatiga (cat. F)', FF / (2 * LF * .707 * 4), fsr('F'), 'MPa')
v('Cajón', 'Alma donde empieza la pared, toda la fuerza en el alma: fatiga (cat. E)', dsv(t.XL, 0., U(LF), 100.), fsr('E'), 'MPa')
# donde termina el fondo se compara estado con estado, porque el par del motor (traslación) y el empuje de la excavación (carro frenado) no se dan juntos. En el borde de abajo de un alma la flexión horizontal y el vuelco tienen signos opuestos
def xfs(x=t.XF):                                                    # MPa en el borde de abajo del alma: por kN de rueda, por N·m de par (entero en el alma de afuera) y por kN de empuje; axial aparte
    a_ = [(2 * 220 * 4.8, 110.), (180 * 6.35, 223.175)]; A_ = sum(a for a, _ in a_); y0 = sum(a * b for a, b in a_) / A_; I_ = 2 * 4.8 * 220**3 / 12 + sum(a * (b - y0)**2 for a, b in a_)
    return (t.X0 - x) * 1e3 * y0 / I_, 2e3 * y0 / I_, 2 * EV / 166 * 100. * 1e3 * y0 / I_, (t.X0 - max(x, 1103.3)) * 1e3 * 83. / iy(0.), dN / 1.5 * 1e3 / A_
KVX, KTX, KWX, KHX, AXX = xfs()
def estados(m):                                                     # caso I: (carga de rueda, empuje con signo, par) de cada combinación y posición, kN y N·m
    o = []
    for f in n.C12:
        if f['m'] == m and f['nu'] == 1.5:
            E_ = n.d[f['p']]['E']; g_ = lambda r_, i_: E_[r_][str(f['lc'])]['I'][i_] / 1.5; q_ = g_(m, 2); p_ = q_ + g_(n.OTRA[m], 2); w_ = f['H'] / 1.5 - max(abs(q_), abs(p_)); tr = f['lc'] in n.TRAS
            T_ = 0. if m not in n.MOT else TN if tr else 100 * abs(sum(g_(r_, 1) for r_ in n.OTRA))
            o += [(f['N'] / 1.5, h_, T_ * z_, f['lc']) for h_ in (q_ - w_, q_ + w_, p_ - w_, p_ + w_) for z_ in (1, -1)]
    return o
def rgx(m):                                                         # rango entre los dos estados más alejados, con el empuje hacia los dos lados (un alma y la otra), más todo el rango axial
    o = []
    for z_ in (1, -1):
        q = [(a_ * KVX + c_ * KTX + z_ * b_ * (KWX - KHX), (a_, b_, c_, l_)) for a_, b_, c_, l_ in estados(m)]; o.append((max(q)[0] - min(q)[0] + AXX, max(q)[1], min(q)[1], z_))
    return max(o)
RGX = {m: rgx(m) for m in WI}; MX = max(RGX, key=lambda m: RGX[m][0])
v('Cajón', 'Alma donde termina el fondo, toda la fuerza en el alma: fatiga (cat. E\')', RGX[MX][0], fsr("E'"), 'MPa')
PW = 2 * t.T_LAT * 220
v('Cordones', 'Pared–tapa superior, filete de 6 corrido: empuje lateral en 150 mm', Hm * rb * 1e3 / 150, W5, 'N/mm')
c = CH['Puerta de punta: golpe del paragolpe']; v('Cajón', 'Tapa de cabecera de 19.05, F-36: golpe contra el tope', n.F_T * (149.3 / 4 - 56. / 8) / 1e3, c[3] / 1e3 * 345. / 225., 'kN·m')
# --- cajón entre las diagonales: los dos extremos de base soldada más cargados (x = 722.5), con el par de la rueda corrido hasta ahí y el momento de RISA en esa sección
XB = 612.5 + 110; LB = (1250. - XB) / 1e3
def rg(L): return max(L) - min(L)
MR = max(rg([x['Mz'] + e * x['Vy'] * LB for x in L]) for (_, _, nu_), L in CJ.items() for e in (1, -1)) / 1.5
def sb(y): return dN / 1.5 * 1e3 / AS + (DV * (t.X0 - 1103.3) * 1e3 + 4 * TN * 1e3 + MR * 1e6) * abs(y - yg) / Ic + sh(1103.3)      # el par del motor entra por el alma de afuera: se cuenta entero en ella (el doble del reparto parejo)
def mris(xb): return max(rg([x['Mz'] + e * x['Vy'] * (1250. - xb) / 1e3 for x in L]) for L in CJ.values() for e in (1, -1)) / 1.5      # kN·m sin nu: rango del momento de RISA en la sección xb
assert abs(mris(XB) - MR) < 1e-9; MR = max(MR, mris(612.5 - 110)); MR6 = mris(612.5)      # los dos extremos de la base y de la brida de la columna, y el agujero alargado
v('Cajón', "Tapa en el extremo de la brida de la columna: fatiga (cat. E')", sb(226.35), fsr("E'"), 'MPa')
XC = 1103.3 - 110; Mc_ = max(rg([x['Mz'] + e * x['Vy'] * (1250. - XC) / 1e3 for x in L]) for L in CJ.values() for e in (1, -1)) / 1.5
v('Cajón', "Tapa en el extremo de adentro de la brida de la diagonal: fatiga (cat. E')", dN / 1.5 * 1e3 / AS + (DV * (t.X0 - 1103.3) * 1e3 + 4 * TN * 1e3 + Mc_ * 1e6) * abs(226.35 - yg) / Ic / (1 - sum(18 * t.T_AL * (y - t.YI - yg)**2 for y in t.G_Y) / Ic) + sh(1103.3), fsr("E'"), 'MPa')      # con los Ø18 de la garra descontados: están casi en la misma sección
v('Base del larguero', "Fondo en el extremo de la base de 22.23: fatiga (cat. E')", sb(-t.T_FON), fsr("E'"), 'MPa')
# --- base del larguero (conducida): M120 y M121 en N11 y N67. La base toma apoyo en el canto de la tapa y del fondo; el alma no se cuenta. Una combinación por vez.
LG = {}; YC = sum(t.BL_Y) / 2; HB = t.YS - t.YI; EB = (t.LE[1] + t.T_AL - t.Z0) / 1e3      # del eje de la testera a la cara del alma, m
for var in ('Piston',):
    for r in csv.DictReader(open(SC / f'carro/datos-v20/extremos-{var}.csv', encoding='utf-8-sig'), delimiter=';'):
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
v('Base del larguero', 'Fondo en el agujero alargado, sección neta: fatiga (cat. E)', (sb(-t.T_FON) - (MR - MR6) * 1e6 * (yg + t.T_FON) / Ic) * 180 / (180 - 42), fsr('E'), 'MPa')
# --- entrega de fuerza del cajón a la pared, con la pared tomando toda su parte: cordón vertical de 4.5 en 220, pared–tapa de 6 en XE - XL y pared–fondo de 5 en XF - XL; grupo elástico con axial, flexión y corte
_c = sqrt(118**2 - (t.X0 - t.XE)**2); hq = 82 + _c - max(82 - _c, 0.); cq = 82 + _c - hq / 2      # el Ø236 pasa del borde de abajo del alma: se cuenta solo lo que cae en ella
a_ = [(2 * 220 * 4.8 + PW, 110.), (-9.6 * hq, cq), (180 * 6.35, 223.175)]; A_ = sum(a for a, _ in a_); y0 = sum(a * b for a, b in a_) / A_
I_ = (9.6 + 2 * t.T_LAT) * 220**3 / 12 - 9.6 * hq**3 / 12 + sum(a * (b - y0)**2 for a, b in a_)      # agujeros a la altura del eje, 82 sobre el borde de abajo. Pared entera: es lo que más fuerza le da a la pared
Mx = (DV + 4 * HL * EV / 166) * (t.X0 - t.XE) * 1e3 + 4 * TN * 1e3; NH = 2 * HL * (t.X0 - t.XE) / 166 * 1e3; SHX = NH / (220 * 4.8 - 4.8 * hq + PW / 2)      # el par del motor entra por la pared de afuera: entero en ella
def rincon(x):                                                      # MPa: rango en el borde del arco R25, con los agujeros descontados (Ø236 en el alma, Ø160 en la pared). La flexión hacia afuera se reparte por rigidez entre la pared neta y la brida Ø222 x 12 del alojamiento, sin contar su cuerpo
    dx = x - (t.XF + 2); b_ = min(25 - sqrt(max(625 - min(dx, 25.)**2, 0.)), t.YI - t.YLB); u_ = t.X0 - x; ha, hp_, cb = (2 * sqrt(max(r_**2 - u_**2, 0.)) for r_ in (118., 80., 111.)); hn_ = 220 + b_ - hp_; lo = max(82 - ha / 2, 0.); ca = (lo + 82 + ha / 2) / 2; ha = 82 + ha / 2 - lo; tw = t.T_LAT
    q = [(9.6 * 220, 110., 220), (-9.6 * ha, ca, ha), (2 * tw * (220 + b_), 110 - b_ / 2, 220 + b_), (-2 * tw * hp_, 82., hp_), (180 * 6.35, 223.175, 0.)]
    A = sum(a for a, *_ in q); y = sum(a * c_ for a, c_, _ in q) / A; I = sum(a * h_**2 / 12 + a * (c_ - y)**2 for a, c_, h_ in q); M = (DV + 4 * HL * EV / 166) * u_ * 1e3 + 4 * TN * 1e3
    Ip, Ib = hn_ * tw**3 / 12, cb * 12.**3 / 12; m_ = 2 * HS * 1e3 * ra * (x - t.XL); Al = 4.8 * (220 - ha) + tw * hn_
    s_ = (dN / 1.5 * 1e3 / A, M * (y + b_) / I, 2 * HL * u_ / 166 * 1e3 / Al, m_ * Ip / (Ip + Ib) * 6 / (hn_ * tw**2))
    return types.SimpleNamespace(x=x, S=sum(s_), s=s_, A=A, y=y, I=I, M=M, b=b_, ha=ha, hp=hp_, cb=cb, hn=hn_, Ip=Ip, Ib=Ib, m=m_, Al=Al)
RC = max((rincon(t.XF + 2 + .05 * i_) for i_ in range(501)), key=lambda q: q.S); XRC = RC.x; SR = RC.S      # el peor punto del arco, recorrido cada 0.05 mm
v('Cajón', 'Rincón R25 amolado de la pared: cajón más empuje lateral, fatiga (cat. C)', SR, fsr('C'), 'MPa')
def rosca12(x, dy, H):                                              # rango en la pared en las roscas M12 del alojamiento. A 80 o menos de la rueda la flexión hacia afuera la comparte el cuerpo del alojamiento (caño 160/140 x 42.9)
    q = rincon(x); u_ = t.X0 - x; tw = t.T_LAT; hn_ = q.hn - 24.; ci = 2 * sqrt(max(70.**2 - u_**2, 0.)); ca = max(2 * sqrt(max(80.**2 - u_**2, 0.)) - ci, 0.); Ip, Ib, Ia = hn_ * tw**3 / 12, (q.cb - ci - 27.) * 12.**3 / 12, ca * 42.9**3 / 12
    A = q.A - 48 * tw; I = q.I - sum(2 * tw * 12 * (82 + s_ * dy - q.y)**2 for s_ in (1, -1)); yb = max(q.y - 82 + dy, 82 + dy - q.y) + 6; m_ = 2 * H * 1e3 * ra * (x - t.XL)
    s = (dN / 1.5 * 1e3 / A, q.M * yb / I, 2 * HL * u_ / 166 * 1e3 / (q.Al - 24 * tw), m_ * Ip / (Ip + Ib + Ia) * 6 / (hn_ * tw**2))
    return types.SimpleNamespace(x=x, S=sum(s), s=s, A=A, y=q.y, I=I, yb=yb, M=q.M, hn=hn_, Ip=Ip, Ib=Ib, Ia=Ia, ca=ca, cb=q.cb - ci - 27., m=m_, Al=q.Al - 24 * tw)
RM = max((rosca12(t.X0 - 93 * cos(a), 93 * sin(a), HL) for a in (pi / 8, 3 * pi / 8)), key=lambda q: q.S); RMC = max(rosca12(t.X0 - 93 * cos(a), 93 * sin(a), HS).S for a in (pi / 8, 3 * pi / 8))
v('Cajón', 'Pared en las roscas M12 del alojamiento, sección neta: fatiga (cat. D)', RM.S, fsr('D'), 'MPa'); v('Cajón', 'Pared en las roscas M12: control con la mayor oblicuidad (cat. D)', RMC, fsr('D'), 'MPa')
Np = PW / 2 * (dN / 1.5 * 1e3 / A_ + Mx * (y0 - 110) / I_ + SHX); Mp_ = Mx * t.T_LAT * 220**3 / 12 / I_; Lp = t.XE - t.XL
Vp = (DV + 4 * HL * EV / 166) * 1e3 * t.T_LAT * 220 / (2 * t.T_LAT * 220 + 9.6 * (220 - hq))
G = [q for i in range(200) for q in ((0, -110 + 220 * (i + .5) / 200, 1.1 * .707 * 4.5), (Lp * (i + .5) / 200, 110, Lp / 200 * .707 * 6), (LF * (i + .5) / 200, -110, LF / 200 * .707 * 5))]
Ag = sum(a for *_, a in G); xg = sum(x * a for x, _, a in G) / Ag; yw = sum(y * a for _, y, a in G) / Ag; Jg = sum(((x - xg)**2 + (y - yw)**2) * a for x, y, a in G); MT = Mp_ + Np * yw + Vp * (Lp - xg)
v('Cordones', 'Pared: entrega de la fuerza del cajón (vertical, tapa y fondo), toda su parte en la pared: fatiga (cat. F)', max(hypot(Np / Ag - MT * (y - yw) / Jg, s * Vp / Ag + MT * (x - xg) / Jg) for x, y, _ in G for s in (1, -1)), fsr('F'), 'MPa')
ip = [k for k, x in enumerate(R) if x[1].startswith('Pared de 19.05: fatiga en el cordón')][0]; Sp = R[ip][2] + dN / 1.5 * 1e3 / A_ + ((DV + 4 * HL * EV / 166) * 113.5e3 + 4 * TN * 1e3) * abs(y0 - 82) / I_ + SHX * 113.5 / (t.X0 - t.XE)      # sección del pie del cordón, a 113.5 de la rueda; al empuje lateral se le suma el cajón a la altura del eje, en el pie del Ø236
R[ip] = (R[ip][0], 'Pared: pie del cordón Ø236, empuje lateral invertido más cajón: fatiga (cat. E)', Sp, R[ip][3], 'MPa', Sp / R[ip][3])
# el otro extremo: hasta x = 1132 la pared no tomó nada; todo pasa por media vuelta del Ø236 (4.5) y por el cordón pared–tapa (6), de 1132 a la punta. Equilibrio de la sección: axial, flexión y corte, la mitad por lado
XH = t.X0 - 118.; yn = (2 * 220 * 4.8 * 110. + 180 * 6.35 * 223.175) / (2 * 220 * 4.8 + 180 * 6.35); N2 = dN / 1.5 / 2 * 1e3 + 2 * HL * 118. / 166 * 1e3; V2 = (DV / 2 + 2 * HL * EV / 166) * 1e3; M2 = V2 * 118. + 2 * TN * 1e3
G0 = [q for i in range(300) for q in ((t.X0 + 116 * cos(pi / 2 + pi * (i + .5) / 300), 82 + 116 * sin(-pi / 2 + pi * (i + .5) / 300), pi * 116 / 300 * .707 * 4.5), (XH + (t.X1 - XH) * (i + .5) / 300, 220., (t.X1 - XH) / 300 * .707 * 6)) if q[1] > 0]
def grupo_cord(G, N, V, M, x0, y0):                                    # tensión máxima en la garganta, método elástico
    a = sum(q[2] for q in G); xg = sum(q[0] * q[2] for q in G) / a; yg = sum(q[1] * q[2] for q in G) / a; J = sum(((q[0] - xg)**2 + (q[1] - yg)**2) * q[2] for q in G); m = M + N * (yg - y0) - V * (xg - x0)      # M = V(X0 - x0) en x0: el corte lo alivia hacia la rueda
    return max(hypot(N / a - m * (y - yg) / J, s * V / a + m * (x - xg) / J) for x, y, _ in G for s in (1, -1)), a
v('Cordones', 'Pared: Ø236 y tapa, toda la fuerza en el alma hasta 1132: fatiga (cat. F)', max(grupo_cord(G0, s * N2, V2, M2, XH, yn)[0] for s in (1, -1)), fsr('F'), 'MPa')
# lo mismo a resistencia: cada estado de la rueda (xnu), con la rueda patinando y el mayor axial del cajón
def g8(f): V_ = (f['N'] / 2 + f['H'] * EV / 166) * 1e3; N_ = (n.gC['Nx'] / 2 + f['H'] * 118 / 166) * 1e3; return max(grupo_cord(G0, s * N_, V_, V_ * 118. + n.T_CAJ * 1e3, XH, yn)[0] for s in (1, -1)), N_, V_, f
W8 = max((g8(f) for f in n.F), key=lambda q: q[0]); FW = .75 * .6 * FEXX; v('Cordones', 'Resistencia: Ø236 y tapa, toda la fuerza en el alma hasta 1132', W8[0], FW, 'MPa')
def f8(f): u_ = U(LF); a_ = [(2112., 110.), (1143., 223.175), (1143. * u_, -3.175)]; A = sum(a for a, _ in a_); y = sum(a * b for a, b in a_) / A; I = 9.6 * 220**3 / 12 + sum(a * (b - y)**2 for a, b in a_); return (n.gC['Nx'] * 1e3 / A + (f['N'] * (t.X0 - t.XL) * 1e3 + 2 * n.T_CAJ * 1e3) * (y + 3.175) / I + sh(t.XL, u_, 100., f['H']) / 2), f
F8 = max((f8(f) for f in n.F), key=lambda q: q[0]); v('Cordones', 'Resistencia: fondo–alma en los últimos 82, filete de 4', F8[0] * 1143. * U(LF) / (2 * LF * .707 * 4), FW, 'MPa')
# arco del Ø236 entre x = 1132 y la punta del fondo (1150): el agujero corta las fibras del alma y el cordón se las pasa a la pared. Rango de la tensión normal y del corte a cada altura y sobre el borde de abajo del alma
_a = [(2112., 110.), (1143., 223.175)]; YF_ = sum(a * b for a, b in _a) / 3255; IF_ = 9.6 * 220**3 / 12 + sum(a * (b - YF_)**2 for a, b in _a)
def s_alma(y): return max(max(q) - min(q) + AXX for m in WI for z_ in (1, -1) for q in [[(a_ * KVX + c_ * KTX + z_ * b_ * KWX) * (1 - y / YF_) - z_ * b_ * KHX for a_, b_, c_, _ in estados(m)]])
def t_alma(y): return 2 * V2 * 9.6 * y * (YF_ - y / 2) / (IF_ * 9.6)
def arco(a): y = 82 + 118 * sin(a); s_, t_, k_ = s_alma(y), t_alma(y), 4.8 / (.707 * 4.5); return hypot(k_ * (s_ * cos(a) + t_ * abs(sin(a))), k_ * t_ * cos(a)), y, s_, t_, a
AR = max(arco(acos((t.X0 - t.XF) / 118.) * i_ / 60) for i_ in range(-60, 61)); v('Cordones', 'Arco del Ø236 delante de la punta del fondo: fatiga (cat. F)', AR[0], fsr('F'), 'MPa')
# --- brida de la diagonal comprimida: la cartela apoya en el centro y las almas están a 83; franja de 220, sin contar la placa de arriba
QC = max(abs(x['N']) / 220 * 1e3 + 6 * (abs(x['Mz'])) * 1e6 / 220**2 for _, _, _, x in D)
v('Cajón', 'Brida de la diagonal de 28.6: flexión entre almas, por mm de largo', QC * 166 / 4 / 1e3, .9 * F36 * 28.6**2 / 4 / 1e3, 'kN·mm/mm')
# --- soporte del reductor: dos chapas de 12.7 soldadas en L y dos nervios de 9.5 por abajo, a 10 de los bordes. La cara vertical rodea la tapa del rodamiento y va a la pared lateral con 4 M16; la horizontal recibe las 4 patas
import numpy as np, itertools, functools
SO = 'Soporte del reductor'; AB = pi * 64; FNT, FNV = .75 * 800, .45 * 800; E_, G_ = 200e3, 77e3
ZP = t.ZG + t.S_T / 2; ZR = t.Z_RE + 16.5; xm = sum(t.S_X) / 2; bh = t.S_X[1] - t.S_X[0]; tn, hn = t.S_N[:2]; bv = bh - 2 * t.S_N[3] - tn; WS = 6.; ys = t.YP - t.S_T / 2; bx = t.PX[1] - t.PX[0]; bz = t.PZ[1] - t.PZ[0]; LB4 = hypot(*t.S_B)
RK = np.array([t.X0, 0., t.ZK])                                     # punto donde se cortan el eje de rueda y el plano medio del KL2: ahí se unen eje y reductor
# El reductor está tomado en dos lugares: el eje y el soporte. Cuando la rueda se carga, el eje baja respecto de la pared; el soporte no lo acompaña y los dos se empujan. Se resuelve por compatibilidad con cuatro
# incógnitas (dos fuerzas y dos momentos entre eje y reductor; la fuerza a lo largo del eje sale del reparto con los rodamientos). Reductor rígido; rodamientos rígidos frente a esas fuerzas; eje con su rigidez, y tres y diez veces más flexible.
def rod(F, cl):                                                     # mm: corrimiento del aro del 22216 con F en N y juego radial cl. NSK, informe técnico E728, §5.7 ec. (1): d = 0.000077·Q^0.9/Lwe^0.8 por rodillo; reparto por equilibrio. 2 × 21 rodillos de 12 y 8.2° medidos en el CAD de SKF
    def f(d): return sum(2 * (max((d * cos(2 * pi * i / 21) - cl / 2) * cos(radians(8.2)), 0.) * 12.**.8 / 7.7e-5)**(1 / .9) * cos(radians(8.2)) * cos(2 * pi * i / 21) for i in range(21)) - F
    a, b = 0., 1.
    for _ in range(50): m = (a + b) / 2; a, b = (m, b) if f(m) < 0 else (a, m)
    return a
DB = max(rod(max(Nw) * p * 1e3, c_) - rod(min(Nw) * p * 1e3, c_) for p in (.5, .6) for c_ in (0., .12)) + .005; print('rodamiento: corrimiento', round(DB, 4))      # hasta el juego C3 máximo de 0.12 y el 60 % de la carga en uno; más 0.005 por el alojamiento en la pared (cota controlada con DA_)
QA_ = .6 * (max(Nw) - min(Nw)) * 1e3; AA = [(12., 70., 93.), (19.05, 93., 190.)]      # N que cambia en un rodamiento; ala del alojamiento hasta sus bulones y pared hasta el diafragma: espesor, radio interior y exterior
DA_ = sum(2 * QA_ * np.log(b_ / a_) / (pi * E_ * t_) for t_, a_, b_ in AA); assert DA_ <= .005, DA_      # mm: abanico de tensiones radiales de compresión (admisible: por energía complementaria da de más)
DW = .006                                                           # mm: pared entre los bulones del soporte (cota; la cuenta da 0.0023 de flexión más 0.0037 de corte)
TH_ = rg(Nw) * 1e3 * (3 * n.L**2 - 70.**2) / (48 * E_ * pi * 85**4 / 64); DT = DB + DW + TH_ * (ZP - ZR)      # giro del eje en el rodamiento de afuera (viga apoyada, carga repartida en los 70 del cubo); movimiento total en el plano del soporte
def _X(r): return np.array([[0., -r[2], r[1]], [r[2], 0., -r[0]], [-r[1], r[0], 0.]])
def tramo(p0, p1, S):                                               # flexibilidad 6x6 en RK de una barra recta de sección constante, de p0 a p1 (Shigley, 4-8, Castigliano). S: flexibilidad de la sección por unidad de largo
    C = np.zeros((6, 6)); p0, p1 = map(np.array, (p0, p1)); L = np.linalg.norm(p1 - p0)
    for g_ in (.5 - .5 / sqrt(3), .5 + .5 / sqrt(3)): p = p0 + (p1 - p0) * g_; T = np.block([[np.eye(3), np.zeros((3, 3))], [_X(RK - p), np.eye(3)]]); C += T.T @ S(p) @ T * L / 2      # los esfuerzos varían linealmente: dos puntos de Gauss dan la integral exacta
    return C
LIB = [0, 1, 3, 4]; WL = 2 * t.S_W
_a, _n = bh * t.S_T, 2 * tn * hn; yb_ = _n * (t.S_T + hn) / 2 / (_a + _n); IT = bh * t.S_T**3 / 12 + _a * yb_**2 + 2 * tn * hn**3 / 12 + _n * ((t.S_T + hn) / 2 - yb_)**2; WT = IT / max(yb_ + t.S_T / 2, t.S_T / 2 + hn - yb_)      # chapa horizontal con sus dos nervios: sección T doble
_nr = 2 * tn * (hn - t.S_CH); _yr = _nr * (t.S_T + hn + t.S_CH) / 2 / (_a + _nr); ITR = bh * t.S_T**3 / 12 + _a * _yr**2 + 2 * tn * (hn - t.S_CH)**3 / 12 + _nr * ((t.S_T + hn + t.S_CH) / 2 - _yr)**2; WTR = ITR / max(_yr + t.S_T / 2, t.S_T / 2 + hn - _yr)      # la misma sección en la raíz, con el chaflán de los nervios descontado
# El soporte se calcula como dos marcos en L en paralelo, uno por nervio. Cada marco son tres barras: la franja de la cara vertical al costado del agujero, desde el borde inferior de los suplementos; la misma franja debajo del agujero,
# con la mitad del ancho de la chapa; y media chapa horizontal con su nervio, hasta la primera fila de patas. Flexibilidad por carga unitaria (Shigley, 4-8, Castigliano): normal, corte, flexión y torsión de cada barra
YF = -t.S_SY; YA = -t.S_D / 2; XHS = sqrt((t.S_D / 2)**2 - YF**2); BF = t.S_W - XHS; EF = (t.S_W + XHS) / 2      # franja en el borde de los suplementos: ancho y distancia al eje
XA = sqrt((t.S_D / 2)**2 - ((YF + YA) / 2)**2); BA, EA = t.S_W - XA, (t.S_W + XA) / 2; BB = bh / 2             # franja al costado del agujero, a mitad de altura; debajo del agujero, media chapa horizontal
def secT(h, y0, b=0.):                                              # media chapa horizontal, menos el agujero b, con su nervio de alto h desde y0: áreas, baricentro bajo el plano medio e inercia
    a1, a2 = (bh / 2 - b) * t.S_T, tn * h; c = a2 * (y0 + h / 2) / (a1 + a2); return a1, a2, c, (bh / 2 - b) * t.S_T**3 / 12 + a1 * c**2 + tn * h**3 / 12 + a2 * (y0 + h / 2 - c)**2
S1 = secT(hn, t.S_T / 2); SRz = secT(hn - t.S_CH, t.S_T / 2 + t.S_CH); SA = secT(hn, t.S_T / 2, 18.)      # entera; en la raíz, con el chaflán del nervio descontado; en la primera fila, con el agujero de 18
def _franja(b): return np.diag([1.2 / G_ / (b * t.S_T), 1 / E_ / (b * t.S_T), 1.2 / G_ / (b * t.S_T), 12 / E_ / (b * t.S_T**3), 3 / G_ / (b * t.S_T**3), 12 / E_ / (t.S_T * b**3)])
_hz = np.diag([1.2 / G_ / S1[0], 1.2 / G_ / S1[1], 1 / E_ / (S1[0] + S1[1]), 1 / E_ / S1[3], 12 / E_ / (t.S_T * BB**3), 3 / G_ / (BB * t.S_T**3 + hn * tn**3)])
@functools.lru_cache(None)
def marcos(zf):                                                     # rigidez de cada marco, referida a RK
    o = {}
    for s_ in (-1, 1): xr = xm + s_ * bv / 2; xa = t.X0 + s_ * EA; o[s_] = np.linalg.inv(tramo((xa, YF, ZP), (xa, YA, ZP), lambda p: _franja(BA)) + tramo((xr, YA, ZP), (xr, ys, ZP), lambda p: _franja(BB)) + tramo((xr, ys, ZP), (xr, ys, zf), lambda p: _hz))
    return o
def soporte(zf): return np.linalg.inv(sum(marcos(zf).values())), zf - t.ZGE      # zf: hasta dónde la chapa horizontal está libre (agujero de la primera fila de patas o borde del pie): se calculan los dos
def eje_():
    I = lambda d: pi * d**4 / 64; S = lambda d: (lambda p: np.diag([1.11 / G_ / (pi * d * d / 4)] * 2 + [0.] + [1 / E_ / I(d)] * 2 + [0.])); z1 = t.Z_RE + 32.4
    T = np.block([[np.eye(3), np.zeros((3, 3))], [_X(np.array([0., 0., t.ZK - ZR])), np.eye(3)]]); q = n.L / (3 * E_ * I(85.))
    return tramo((t.X0, 0., ZR), (t.X0, 0., z1), S(80.)) + tramo((t.X0, 0., z1), (t.X0, 0., t.Z1), S(60.)) + T.T @ np.diag([0., 0., 0., q, q, 0.]) @ T
CE = eje_()[np.ix_(LIB, LIB)]; rk = t.ZK - ZP
D0 = np.array([0., -(DB + DW + TH_ * (t.ZK - ZR)), TH_, 0.])        # lo que se mueve el eje en RK cuando la carga de la rueda varía rg(Nw)
FH = 2 * TN / 200. / rg(Nw); DH = FH * np.array([-D0[1], 0., 0., TH_])      # la tracción de la rueda corre el eje a lo largo del riel, en proporción a su fuerza; cambia de signo con la marcha
GAP = [np.zeros(4)] + [a * v_ for a in (1, -1) for v_ in (np.array([0., -rk, 1., 0.]) * .03 / (2 * t.S_B[1]), np.array([rk, 0., 0., 1.]) * .03 / (2 * t.S_B[0]))]      # luz de 0.03 entre soporte y suplementos en una fila de bulones, cerrada al apretar
def ext(w, T, a=0.): F = np.array([0., -w, 0.]); M = np.cross(np.array([-nt.XG, 0., 1.6]), F); M[2] += T; F[2] = a; return np.r_[F, M]      # peso del KL2 en su centro de gravedad, reacción al par y empuje, que entra por la arandela en el eje, N y N·mm
def resuelve(C, k, e, d): q = np.linalg.solve(C[np.ix_(LIB, LIB)] + k * CE, (C @ e)[LIB] - d); p = e.copy(); p[LIB] -= q; return q, p      # q: sobre el eje; p: sobre el soporte
def en(p, P): return np.r_[p[:3], p[3:] + np.cross(RK - np.array(P), p[:3])]
# --- empuje lateral: lo toman los dos rodamientos, con los aros sujetos, y el soporte. x: corrimiento del eje hacia el motor; e: error de armado entre las posiciones medias de los dos rodamientos
AL = radians(8.2); _CK = [cos(2 * pi * i / 21) for i in range(21)]
@functools.lru_cache(None)
def fax(da, Fr, cl):                                                 # N: empuje que da un 22216 con Fr radial, juego cl y corrimiento da (dos hileras, NSK E728 como en rod)
    d = lambda dr, c_, s: max((dr * c_ - cl / 2) * cos(AL) + s * da * sin(AL), 0.) * 12.**.8 / 7.7e-5
    a, b = -1., 2.
    for _ in range(34): m = (a + b) / 2; a, b = (m, b) if sum(d(m, c_, s)**(1 / .9) * c_ for s in (1, -1) for c_ in _CK) * cos(AL) < Fr else (a, m)
    return sum(s * d(a, c_, s)**(1 / .9) for s in (1, -1) for c_ in _CK) * sin(AL)
def reparto(F1, F2, cl, e, H, ks, u0=0.):                                 # F1 punta, F2 motor (N); devuelve soporte, rodamiento del motor y de la punta, kN
    a, b = -1.5, 1.5
    for _ in range(26): m = (a + b) / 2; r = fax(m - e / 2, F2, cl) + fax(m + e / 2, F1, cl) + ks * (m - u0) - H; a, b = (m, b) if r < 0 else (a, m)
    return ks * (m - u0) / 1e3, fax(m - e / 2, F2, cl) / 1e3, fax(m + e / 2, F1, cl) / 1e3
E_ARM = .10                                                          # mm: error de armado admitido hacia cada lado, con la dilatación incluida
F_AP, F_LAT = 8e3, 1e3                                               # N: carga mínima en cada rodamiento y empuje lateral que puede quedar al apretar el soporte a la pared con el carro apoyado en las ruedas
U_AR = max(abs(reparto(F_AP, F_AP, cl, er, F_LAT, 1.)[0] * 1e3) for cl in (.06, .12) for er in (-E_ARM, 0., E_ARM)); print('eje corrido al apretar el soporte, mm', round(U_AR, 3))
def KSz(k, zf): C = soporte(zf)[0]; A_ = C[np.ix_(LIB, LIB)] + k * CE; return 1 / (C[2, 2] - C[2, LIB] @ np.linalg.solve(A_, C[LIB, 2]))      # N/mm: rigidez del soporte a lo largo del eje
KK = (1., 3., 10.); KS = {k: max(KSz(k, z) for z in (t.PZ[0], t.PZ[0] - 17.5)) for k in KK}; print('soporte: rigidez a lo largo del eje, kN/mm', {k: round(x / 1e3, 1) for k, x in KS.items()})
FSV = 6.8                                                           # kN: fuerza del reductor sobre el eje en servicio (control abajo)
_P = lambda R, h: R + 3.1 * h if h <= .22 * R else .67 * R + 4.6 * h
def _bq(q): b = t.ZK - (ZR - n.L); f2 = (b * q[1] - q[2]) / n.L; return np.array([f2, q[1] - f2, abs(b * q[0] + q[3]) / n.L, abs(q[0] - (b * q[0] + q[3]) / n.L)])      # N: carga que las fuerzas del reductor suman a cada rodamiento: vertical motor, vertical punta (hacia arriba +), horizontal motor y punta
def _reductor(k):                                                       # servicio, sin empuje: los dos extremos de la carga sobre el rodamiento del motor (el reductor lo carga o lo descarga), y lo que cambia por cada N de empuje sobre el soporte
    o = []
    for zf in (t.PZ[0], t.PZ[0] - 17.5):
        C = soporte(zf)[0]; Z = np.zeros(4); c1 = resuelve(C, k, ext(0., 0., 1e3), Z)[0]
        o += [(_bq(resuelve(C, k, ext(nt.W * 1e3, s_ * TN * 1e3), sd * D0 + sh_ * DH + g_)[0]), ((t.ZK - (ZR - n.L)) * c1[1] - c1[2]) / n.L / 1e3, c1[1] / 1e3) for s_, sd, sh_, g_ in itertools.product((1, -1), (1, -1), (1, -1), GAP)]
    return min(o, key=lambda x: x[0][0]), max(o, key=lambda x: x[0][0])
RDC = {k: _reductor(k) for k in KK}; print('reductor sobre el rodamiento del motor, kN', {k: [round(float(x[0][0]) / 1e3, 2) for x in v_] for k, v_ in RDC.items()}, 'por cada N de empuje', round(float(RDC[1.][0][1]), 2))
_rd = lambda x: 100. * round(x / 100.)
def rueda(z, k, sg, i_, cl, er, u0, h=None):                               # una rueda en un caso: cargas radiales (punta, motor) y reparto del empuje, N y kN; i_: 0 o 1, extremo del reductor; None, sin reductor
    m = z['nu']; N, H = z['N'] / m * 1e3, (z['H'] / m if h is None else h) * 1e3; Lx = max(z['Lo'] / m, 2 * TN / 200 if z['mot'] else 0) / 2 * 1e3; s = 0.
    b, c2, cy = RDC[k][i_] if i_ is not None else (np.zeros(4), 0., 0.)
    for _ in range(3 if i_ is not None else 1):
        v2 = N / 2 + sg * H * 100 / n.L + b[0] + c2 * s * 1e3; v1 = N / 2 - sg * H * 100 / n.L + b[1] + (cy - c2) * s * 1e3
        F1, F2 = _rd(hypot(v1, Lx + b[3])), _rd(hypot(v2, Lx + b[2])); s, a_, b_ = reparto(F1, F2, cl, er, sg * H, KS[k] if z['mot'] else 0., u0)
    return s, a_, b_, F1 / 1e3, F2 / 1e3, v1 / 1e3, v2 / 1e3, Lx / 1e3, b / 1e3
def reparte(z, k):                                                      # peor soporte, y carga equivalente de cada rodamiento, para una rueda y un caso; servicio, kN
    o = [0.] * 5
    for sg, i_, cl, er, u0 in itertools.product((1, -1), (None, 0, 1) if z['mot'] else (None,), (.06, .12), (-E_ARM, 0., E_ARM), (-U_AR, U_AR) if z['mot'] else (0.,)):
        s, a, b, F1, F2, *_ = rueda(z, k, sg, i_, cl, er, u0); o = [max(p, q) for p, q in zip(o, (abs(s), _P(F2, abs(a)), _P(F1, abs(b)), abs(a), abs(b)))]
    return o
_top = lambda Q, f, k=1: sorted(Q, key=f)[-k:]
_H = lambda z: z['H'] / z['nu']; _m = [z for z in n.C12 if z['mot']]; _l = [z for z in n.C12 if not z['mot']]; _mI = [z for z in _m if z['nu'] == 1.5]
AX2 = [(z, reparte(z, k), k) for k in KK for z in _top(_m, _H, 2) + _top(_m, lambda z: z['r'][0]) + _top(_m, lambda z: z['H'] / z['N']) + _top(_l, _H) + _top(_l, lambda z: z['r'][0])]
AX1 = [(z, reparte(z, k), k) for k in KK for z in _top(_mI, _H) + _top(_mI, lambda z: z['N'])]
_mv = [z for z in n.F if z['mot']]; _q = lambda z: z['N'] / z['nu']; ZV = list({id(z): z for z in _top(_mv, _q, 6) + _top(_mv, _H, 10) + _top(_mv, lambda z: _q(z) + 3 * _H(z), 10)}.values())      # candidatas para el eje con su propio par de patinar, vuelco incluido
def smax(z, k): return max(abs(rueda(z, k, sg, i_, cl, er, u0)[0]) for sg, i_, cl, er, u0 in itertools.product((1, -1), (None, 0, 1), (.06, .12), (-E_ARM, 0., E_ARM), (-U_AR, U_AR)))
SVZ = {(id(z), k): smax(z, k) for z in ZV for k in KK}; FZP = {k: max(SVZ[id(z), k] for z in ZV if _q(z) == max(map(_q, _mv))) for k in KK}      # empuje al soporte de cada una, y el de la rueda más cargada
FZ, FZ1 = ({k: max(r[0] for z, r, q in A_ if q == k) for k in KK} for A_ in (AX2, AX1)); HRD = max(max(r[3:]) for z, r, k in AX2); assert HRD <= HS and 1.33 * HRD <= Hm      # kN de servicio: empuje que llega al soporte (casos I y II, y caso I) y el mayor de un rodamiento
_oq = [(_v12(z['R'] / z['nu'], a) + a / 8, z, a) for z in _top(_m, _q12, 4) + _top(_l, _q12, 4) for k in (KK if z['mot'] else (1.,)) for a in [max(reparte(z, k)[3:])]]; P12II, GO12, AO12 = max(_oq, key=lambda q: q[0])      # con la parte del empuje que toma de verdad cada rodamiento
v('Alojamiento y pared', '8 M12: la junta del más cargado no se separa', P12II, FI12, 'kN'); v('Alojamiento y pared', '8 M12: control con oblicuidad en cada movimiento, sin precarga (cat. G)', P12II * 1e3 / AT12, FSG(.575e6), 'MPa')
def _hs(m, tr):                                                      # kN de servicio: extremos con signo del empuje de una rueda motriz en caso I, entre todas las posiciones del carro; tr: solo las combinaciones de traslación
    o = []
    for z in _mI:
        if z['m'] == m and (not tr or z['lc'] in n.TRAS):
            E_ = n.d[z['p']]['E']; q_ = E_[m][str(z['lc'])]['I'][2] / z['nu']; p_ = q_ + E_[n.OTRA[m]][str(z['lc'])]['I'][2] / z['nu']; w_ = z['H'] / z['nu'] - max(abs(q_), abs(p_)); o += [q_ - w_, q_ + w_, p_ - w_, p_ + w_]
    return min(o), max(o)
_ms = sorted({z['m'] for z in _mI}); HSR, HST = ({m: _hs(m, tr) for m in _ms} for tr in (False, True)); _zm = min(_mI, key=lambda z: z['N'])
# par del freno con el carro quieto: toda la fuerza a lo largo de la excavación en un solo motor (lado seguro). El variador detiene el carro y el freno solo lo retiene (D-TR21)
TFR = max(100 * abs(sum(n.d[z['p']]['E'][r_][str(z['lc'])]['I'][1] for r_ in n.OTRA)) / z['nu'] for z in _mI if z['lc'] not in n.TRAS); assert TFR < TN
# rango del empuje sobre el soporte en caso I, con la rueda menos cargada: el armado no cambia durante el ciclo. FRT: entre estados de traslación; FR: entre dos estados cualesquiera
FRT, FR = ({k: max(abs(np.subtract(*(rueda(_zm, k, 1, i_, cl, er, u0, h)[0] for h in X_[m]))) for m in _ms for i_ in (None, 0, 1) for cl in (.06, .12) for er in (-E_ARM, 0., E_ARM) for u0 in (-U_AR, U_AR)) for k in KK} for X_ in (HST, HSR))
print('caso I, empuje con signo por rueda', {m: (round(a, 2), round(b, 2)) for m, (a, b) in HSR.items()}, 'rango en el soporte', {k: round(x, 2) for k, x in FR.items()})
for i_, nom in ((1, 'del lado del motor'), (2, 'de la punta')): v('Rueda y eje', f'Rodamiento 22216 {nom}: vida de 40 000 h, clase F', max(r[i_] for z, r, k in AX2) * kv, 264., 'kN')
HMOT = max(z['H'] / z['nu'] for z in _m)
print('empuje al soporte: casos I y II', {k: round(x, 2) for k, x in FZ.items()}, 'caso I', {k: round(x, 2) for k, x in FZ1.items()}, 'kN; mayor en un rodamiento', round(HRD, 2))
O = {}; OD, SN = {}, {}                                                    # OD: esfuerzos del caso que da el máximo de cada O; los usa la memoria 3
def up(k, x):
    if float(x) > O.get(k, 0.): O[k] = float(x); OD[k] = dict(SN)
xn = [sqrt(max((t.S_D / 2)**2 - y * y, 0.)) for y in (0., t.S_B[1])]      # media cuerda del agujero de la tapa a la altura del eje y de los bulones
CD = [((bh / 2, y * t.S_T / 2), (-bh / 2, y * t.S_T / 2)) for y in (1, -1)] + [((x * (bv + e_) / 2, -t.S_T / 2 - t.S_CH), (x * (bv + e_) / 2, -t.S_T / 2 - hn)) for x in (1, -1) for e_ in (tn, -tn)]      # cordones contra la cara vertical: dos a lo ancho de la horizontal y dos por nervio
LC = sum(hypot(p[0] - q[0], p[1] - q[1]) for p, q in CD); yc_ = sum(hypot(p[0] - q[0], p[1] - q[1]) * (p[1] + q[1]) / 2 for p, q in CD) / LC
ICx = sum(hypot(p[0] - q[0], p[1] - q[1]) * (((p[1] + q[1]) / 2 - yc_)**2 + (p[1] - q[1])**2 / 12) for p, q in CD); ICy = sum(hypot(p[0] - q[0], p[1] - q[1]) * (((p[0] + q[0]) / 2)**2 + (p[0] - q[0])**2 / 12) for p, q in CD)
def cordon(a):                                                      # N/mm en el punto más cargado del grupo de cordones, como líneas; a: fuerzas en el plano medio de la horizontal
    mx, tz = a[3] - a[2] * yc_, a[5] + a[0] * yc_
    return max(hypot(abs(a[2]) / LC + abs(mx * (y - yc_)) / ICx + abs(a[4] * x) / ICy, abs(a[0]) / LC + abs(tz * (y - yc_)) / (ICx + ICy), abs(a[1]) / LC + abs(tz * x) / (ICx + ICy)) for L_ in CD for x, y in L_)
def franja(p):                                                      # MPa, tensión normal y de corte en la cara vertical. Solo estática
    q = abs(en(p, (t.X0, YF, ZP)))                                  # junto a los suplementos: dos franjas, una a cada lado del agujero. Cada una lleva la mitad de las fuerzas y la cupla de los momentos que las cruzan
    o = [((q[3] / 2 + q[4] / (2 * EF) * (YF - t.YP)) / (BF * t.S_T**2 / 6) + (q[1] / 2 + q[5] / (2 * EF)) / (BF * t.S_T) + q[0] / 2 * (YF - YA) / (t.S_T * BF**2 / 6), q[0] / 2 / (BF * t.S_T))]
    q = abs(en(p, (xm, t.YP + WS, ZP)))                             # pie de los cordones: sección entera, 270 x 12.7
    return o + [(q[3] / (bh * t.S_T**2 / 6) + q[1] / (bh * t.S_T) + q[5] / (t.S_T * bh**2 / 6), q[0] / (bh * t.S_T) + 3 * q[4] / (bh * t.S_T**2))]
_eq = lambda s_, t_, E: sqrt(s_**2 + 3 * t_**2) if E else s_ / 2 + hypot(s_ / 2, t_)      # Von Mises en resistencia; tensión principal en fatiga
def toma(p, k, Lf):
    a, b, f_, w, e = (en(p, P) for P in ((xm, ys, t.ZGE), (xm, ys, t.ZGE + Lf), (xm, t.YP, t.ZK), (t.X0, 0., ZP), (xm, t.YP, ZP))); C_ = soporte(t.ZGE + Lf)[0]; SN.update(a=a, b=b, f=f_, w=w, e=e, Lf=Lf, pr=p); qs = {}
    for s_, K_ in marcos(t.ZGE + Lf).items():                      # chapa horizontal: cada mitad con su nervio, con lo que le toca a su marco por rigidez
        pm = K_ @ (C_ @ p); xr = xm + s_ * bv / 2; mr = {}
        for nm, z_, S_ in (('raiz', t.ZGE, SRz), ('cordon', t.ZGE + t.S_CH, S1), ('fila', t.ZGE + Lf, SA)):
            q = en(pm, (xr, ys, z_)); mr[nm] = q; A_ = S_[0] + S_[1]; sn_ = abs(q[2]) / A_ + abs(q[4]) / (t.S_T * BB**2 / 6 if nm != 'fila' else t.S_T * (BB**3 - 18.**3) / 6 / BB); m_ = abs(q[3]) / S_[3]
            ch, ne = m_ * (t.S_T / 2 + S_[2]) + sn_, m_ * (t.S_T / 2 + hn - S_[2]) + sn_; qs[s_, nm] = q, ch, ne, sn_
            SN.update(marco=s_, qm=q, sm=(ch, ne, sn_, m_), sec=nm, pm=pm); up(k + nm, ch); up(k + 'nervio', ne); up(k + 'tors', abs(q[5]) * t.S_T / ((BB * t.S_T**3 + hn * tn**3) / 3))
        SN.update(qc=mr['cordon']); up(k + 'ras', abs(mr['cordon'][1]) * S1[0] * S1[2] / S1[3] / 2 * Lf / (Lf - t.S_CH))      # el chaflán acorta el cordón del nervio en el tramo libre
    SN.update(qs=qs); up(k + 'cord', cordon(a))
    for nm, (s_, t_) in zip(('cara', 'pie'), franja(p)): SN.update(st=(s_, t_)); up(k + nm, _eq(s_, t_, k == 'E'))
    for s_, K_ in marcos(t.ZGE + Lf).items():                      # patas: cada lado lleva la mitad de la fuerza y la cupla del par; dentro del lado, la fila de adelante y la de atrás equilibran el momento de su marco
        m_ = en(K_ @ (C_ @ p), (xm + s_ * bv / 2, t.YP, t.ZK))[3]; r_ = f_[1] / 2 + s_ * f_[5] / bx; SN.update(pt=(s_, r_, m_)); up(k + 'pata', max(r_ / 2 + abs(m_) / bz, 0.) / 1e3)      # fuerza hacia arriba, positiva: tracciona el bulón
    up(k + 'M', hypot(w[3], w[4]))
    r2 = bx**2 + bz**2; up(k + 'desl', hypot(abs(f_[0]) / 4 + abs(f_[4]) * bz / 2 / r2, abs(f_[2]) / 4 + abs(f_[4]) * bx / 2 / r2) / 1e3)      # suma vectorial en el bulón más cargado; r2: suma de los cuadrados de las cuatro distancias al centro
    up(k + 'T', (abs(w[2]) / 4 + abs(w[3]) / (4 * t.S_B[1]) + abs(w[4]) / (4 * t.S_B[0])) / 1e3); up(k + 'V', (hypot(w[0], w[1]) / 4 + abs(w[5]) / (4 * LB4)) / 1e3)
for zf in (t.PZ[0], t.PZ[0] - 17.5):                                # borde del pie del KL2: a 17.5 del agujero, medido en el STEP de Lentax
    C, Lf = soporte(zf)
    for k in (1., 3., 10.):
        for s_, sd, sh_, g_ in itertools.product((1, -1), (1, -1), (1, -1), GAP):
            for nm, T in (('pat', TP), ('serv', TN), ('ser1', TN)):
                q, p_ = max((resuelve(C, k, ext(nt.W * 1e3, s_ * T * 1e3, a_ * (FZ if nm == 'serv' else FZ1)[k] * 1e3), sd * D0 + sh_ * DH + g_) for a_ in (1, -1)), key=lambda r: hypot(r[0][2] - (t.ZK - t.Z1) * r[0][1], r[0][3] + (t.ZK - t.Z1) * r[0][0])); SN.update(q=q, p=p_, k=k, d=sd * D0 + sh_ * DH + g_, C=C, T=s_ * T, zf=zf); up('F' + nm, hypot(q[0], q[1]) / 1e3); up('K' + nm, hypot(q[2], q[3]) / 1e6); q0_ = resuelve(C, k, ext(nt.W * 1e3, s_ * T * 1e3), sd * D0 + sh_ * DH + g_)[0]; up('F' + nm, hypot(q0_[0], q0_[1]) / 1e3) if hypot(q0_[0], q0_[1]) / 1e3 <= O['F' + nm] else SN.update(q=q0_, p=resuelve(C, k, ext(nt.W * 1e3, s_ * T * 1e3), sd * D0 + sh_ * DH + g_)[1]) or up('F' + nm, hypot(q0_[0], q0_[1]) / 1e3)
                for a_, (lab, z) in itertools.product((1, 0, -1), (('rod', ZR), ('boca', t.Z1))): q = resuelve(C, k, ext(nt.W * 1e3, s_ * T * 1e3, a_ * (FZ if nm == 'serv' else FZP if nm == 'pat' else FZ1)[k] * 1e3), sd * D0 + sh_ * DH + g_)[0]; up('M' + lab + nm, hypot(q[2] - (t.ZK - z) * q[1], q[3] + (t.ZK - z) * q[0]) / 1e6)
            SN['caso'] = 'I'; [toma(resuelve(C, k, ext(nt.W * 1e3, s_ * TN * 1e3, a_ * FZ1[k] * 1e3), sd * D0 + sh_ * DH + g_)[1], 'H', Lf) for a_ in (1, 0, -1)]      # fatiga de los bulones: la tracción va de cero a este valor, con el peso y la luz puestos
            SN['caso'] = 'III'; [toma(resuelve(C, k, ext(1.5 * nt.W * 1e3, s_ * 1.2 * TP * 1e3, a_ * 1.2 * FZ1[k] * 1e3), 1.5 * (sd * D0 + sh_ * DH) + g_)[1], 'E', Lf) for a_ in (1, 0, -1)]      # caso III con el empuje del caso I, mayor que el propio
            SN['caso'] = 'II'
            for a_ in (1, -1): toma(resuelve(C, k, ext(1.33 * nt.W * 1e3, s_ * 1.33 * TN * 1e3, a_ * 1.33 * FZ[k] * 1e3), 1.33 * (sd * D0 + sh_ * DH) + g_)[1], 'E', Lf)
        p1 = resuelve(C, k, ext(0., 0.), D0)[1]
        for a, b in itertools.product((1, -1), (1, -1)):              # R: rango completo
            for k_, m in (('R', 2.), ('R', 1 + TFR / TN)): [toma(resuelve(C, k, ext(0., m * TN * 1e3, a_ * (FRT if m == 2 else FR)[k] * 1e3), m * b * DH)[1] + a * p1, k_, Lf) for a_ in (1, -1)]
        for b, a_ in itertools.product((1, -1), (1, -1)): toma(resuelve(C, k, ext(0., 2 * TN * 1e3, a_ * 2 * FZ[k] * 1e3), 2 * b * DH)[1], 'S', Lf)      # control: oblicuidad invertida en cada movimiento
_C = soporte(t.PZ[0] - 17.5)[0]; _r = lambda e, d: round(float(np.hypot(*resuelve(_C, 1., e, d)[0][:2])) / 1e3, 1)      # cada causa por separado, para el esquema de cargas
PDT, PPT, PPP, PLZ, FE, FS_ = _r(ext(0., 0.), D0), _r(ext(0., TN * 1e3), 0 * D0), _r(ext(0., TP * 1e3), 0 * D0), max(_r(ext(0., 0.), q) for q in GAP), O['Fpat'], O['Fserv']
print('soporte: movimiento en su plano', round(DT, 3), 'mm; eje', {k: round(x, 2) for k, x in O.items() if k[0] in 'FM'})
assert O['Fpat'] <= nt.RS + nt.RA + .05 and max(O['Mbocapat'], O['Mbocaserv']) <= nt.MB + .005 and max(O['Mrodpat'], O['Mrodserv']) <= nt.MR + .005 and O['Fserv'] <= FSV + .05 and max(O['Mbocapat'], O['Mrodpat']) <= nt.MP + .005, 'subir RS, MR, MB o FSV en numeros_tapas.py'
v(SO, 'Fuerza sobre el eje hueco del KL2 (catálogo, 21 a 40 rpm), con la rueda patinando', O['Fpat'], 18.8, 'kN')
def mboca(T, a, k):                                                   # kN·m en la cara del eje hueco
    b = 0.
    for zf in (t.PZ[0], t.PZ[0] - 17.5):
        C = soporte(zf)[0]
        for s_, sd, sh_, g_, a_ in itertools.product((1, -1), (1, -1), (1, -1), GAP, (1, 0, -1)): q = resuelve(C, k, ext(nt.W * 1e3, s_ * T * 1e3, a_ * a * 1e3), sd * D0 + sh_ * DH + g_)[0]; b = max(b, hypot(q[2] - (t.ZK - t.Z1) * q[1], q[3] + (t.ZK - t.Z1) * q[0]) / 1e6)
    return b
def _se(z, k): T = 25. * _q(z); M = mboca(T, SVZ[id(z), k], k); return hypot(M * 1e6 / WB5, sqrt(3) * T * 1e3 / 2 / WB5), M, T, SVZ[id(z), k], k, z
SEV = max((_se(z, k) for z in ZV for k in KK), key=lambda q: q[0]); print('eje con el par y el empuje de cada rueda', [round(float(x), 3) for x in SEV[:5]], SEV[5]['p'], SEV[5]['lc'])
v('Rueda y eje', 'Eje: resistencia, mayor empuje con su rueda patinando', SEV[0], n.SU / 5, 'MPa')
F_AR = 30. / (.12 * 16); Q_AR = F_AR + 1.33 * max(FZ.values()); FN_AR = .9 * 2 * pi * 235 * 10**2 / 4 / 1e3      # arandela Ø70 x 10 de F-24, tornillo M16 a 30 N·m: placa anular apoyada en el borde y cargada en el borde del agujero (cota inferior); el empuje se suma entero al apriete
v('Rueda y eje', 'Arandela de la punta del eje: flexión', Q_AR, FN_AR, 'kN'); v('Rueda y eje', 'Tornillo M16 de la punta del eje: tracción', Q_AR, .75 * 600 * AB / 1e3, 'kN'); v('Rueda y eje', 'Tornillo M16 de la punta del eje: barrido de rosca en el eje', Q_AR, .45 * 850 * .875 * pi * 16 * 30 / 1e3, 'kN')
v(SO, 'Fuerza a lo largo del eje hueco del KL2 (catálogo, 21 a 40 rpm)', max(FZ.values()), 7.52, 'kN')
def fpunta(k, M):                                                    # MPa: fatiga de la punta del eje con el momento M (kN·m) en la boca del eje hueco, CMAA 4.11.4.2 (c)
    s_, t_ = max(n.tens(f, False)[k][:2] for f in n.C12); return sqrt((n.KFAT[k][0] * s_ * M / nt.MB)**2 + 3 * (n.KFAT[k][1] * t_)**2)
assert abs(fpunta('punta', nt.MB) - CH['Eje: fatiga en el chavetero del reductor'][2]) < .5
v('Rueda y eje', 'Eje: fatiga en el chavetero del reductor', fpunta('punta', O['Mbocaser1']), n.SE / n.KC, 'MPa')
v('Rueda y eje', 'Eje: fatiga en el escalón de la punta', fpunta('cambio', O['Mbocaser1']), n.SE / n.KC, 'MPa')
BPN = bv / 2 - bx / 2 - tn / 2; BP_ = BPN - 8; WPN = min(2 * BPN, BPN + t.S_Z - t.PZ[1]); ZPN = WPN * t.S_T**2
QPT = BP_ / (1.25 * BPN + 8); TTP = O['Epata'] * (1 + QPT)          # palanca del pie sobre el bulón, Q/T = b'/a'
v(SO, 'M16 8.8 de las patas: tracción', TTP, .75 * FNT * AB / 1e3, 'kN'); v(SO, 'Patas: tracción contra el pretensado de 91 kN (no se separan)', TTP, 91., 'kN')
def cono(h, D, E, d=16.): return .5774 * pi * E * d / log((1.155 * h + D - d) * (D + d) / ((1.155 * h + D + d) * (D - d)))      # Shigley 11.ª, ec. 8-20
LG_ = 28. + t.S_T; KM_ = (cono(LG_ / 2, 24., 100e3), cono(t.S_T, 24., 207e3), cono(LG_ / 2 - t.S_T, 24. + 2 * t.S_T * tan(pi / 6), 100e3)); KMP = 1 / sum(1 / x for x in KM_); KBA = AB * 207e3 / LG_; CBP = KBA / (KBA + KMP)      # pie de fundición de 28 (S-CR60) y chapa de 12.7; caño entero sin rosca: el bulón más rígido, del lado seguro
SGP, SIP = CBP * O['Hpata'] * (1 + QPT) * 1e3 / 2 / 157., 91e3 / 157.; SGA = 129. * (830. - SIP) / (830. + 129.)      # amplitud, precarga y amplitud admisible (Goodman, repetida); Se: tabla 8-17
v(SO, 'M16 de las patas: fatiga, con la rigidez de la junta', SGP, SGA / 2, 'MPa'); SGL = O['Hpata'] * (1 + QPT) * 1e3 / 157.; print('patas, regla literal de AISC ap. 3.4', round(SGL, 2), round(SGL / 48, 3), 'C', round(CBP, 3), 'nf', round(SGA / SGP, 2))
# chapa horizontal entre patas y nervios: el pie del KL2, macizo de 28, sujeta la chapa en los bulones y el nervio la sostiene del otro lado. Flexión en una sola curvatura, en el borde del bulón; ancho por bulón, un brazo a cada lado, cortado en el borde de la chapa
SVE, SVR = O['Epata'] * 1e3 * BP_ * 4 / ZPN, O['Rpata'] * 1e3 * BP_ * 6 / ZPN; SPN = sqrt(SVE**2 + O['Efila']**2 + SVE * O['Efila'])
v(SO, 'Chapa entre patas y nervios: flexión', SPN, .9 * F24, 'MPa'); v(SO, 'Chapa entre patas y nervios: fatiga (cat. B)', SVR, fsr('B'), 'MPa')
QNE, QNR = (O[k_ + 'pata'] * 1e3 / WPN / 2 for k_ in 'ER')              # N/mm en cada cordón del nervio: el tiro de la pata, que cuelga la chapa del nervio
v(SO, 'Patas: deslizamiento sobre la chapa, por bulón', O['Edesl'], .85 * .30 * 1.13 * 91. * (1 - O['Epata'] / (1.13 * 91.)), 'kN')
v(SO, 'Chapa horizontal con sus nervios: flexión', max(O[x] for x in ('Enervio', 'Efila', 'Eraiz')), .9 * F24, 'MPa'); v(SO, 'Chapa horizontal con sus nervios: corte de torsión', O['Etors'], .9 * .6 * F24, 'MPa')
_rf = min((.103 + 1.24 * WS / t.S_T) / t.S_T**.167, 1.)            # AISC 360-22, ec. A-3-6M: raíz de dos filetes transversales
v(SO, "Chapa horizontal, raíz de sus dos filetes de 6: fatiga (cat. C'')", O['Rraiz'], _rf * 6900 * (4.4 / NC)**(1 / 3), 'MPa'); v(SO, "Chapa horizontal donde termina el cordón del nervio: fatiga (cat. E')", max(O['Rcordon'], O['Rfila']), fsr("E'"), 'MPa')      # con la mayor tensión de todo el tramo libre
v(SO, 'Chapa horizontal en la primera fila de patas: fatiga (cat. D)', O['Rfila'], fsr('D'), 'MPa'); v(SO, 'Nervio, borde de abajo: fatiga (cat. B)', O['Rnervio'], fsr('B'), 'MPa')
WE = min(WS, (hn - t.S_CH) / 4)            # AISC 360-22, J2.2b(c): los cordones de 20 de los nervios valen como de un cuarto de su largo; se usa en todo el grupo
v(SO, 'Cordones de 6 contra la cara vertical', O['Ecord'], min(.75 * .6 * FEXX * .707 * WE, .75 * .6 * FU * tn / 2), 'N/mm'); v(SO, 'Cordones de 6 contra la cara vertical: fatiga de la garganta (cat. F)', O['Rcord'] / (.707 * WE), fsr('F'), 'MPa')
v(SO, 'Cordones de 6 entre nervio y chapa horizontal: rasante y tiro de la pata', hypot(O['Eras'], QNE), min(.75 * .6 * FEXX * .707 * WS, .75 * .6 * FU * tn / 2), 'N/mm')
v(SO, 'Cordones de 6 entre nervio y chapa horizontal: fatiga de la garganta (cat. F)', hypot(O['Rras'], QNR) / (.707 * WS), fsr('F'), 'MPa')
v(SO, 'Cara vertical en el pie de los cordones: flexión', O['Epie'], .9 * F24, 'MPa'); v(SO, 'Cara vertical en el pie de los cordones: fatiga (cat. C)', O['Rpie'], fsr('C'), 'MPa')
v(SO, 'Cara vertical junto a los bulones a la pared: flexión', O['Ecara'], .9 * F24, 'MPa'); v(SO, 'Cara vertical junto a los bulones a la pared: fatiga (cat. B)', O['Rcara'], fsr('B'), 'MPa')      # AISC 360-22, tabla A-3.1, caso 2.1: sección bruta de una junta de deslizamiento crítico (bulones pretensados; abajo se verifica el deslizamiento)
v(SO, 'Cara vertical, control con oblicuidad invertida en cada movimiento: pie (cat. C)', O['Spie'], 6900 * (4.4 / .575e6)**(1 / 3), 'MPa'); v(SO, 'Cara vertical, control con oblicuidad invertida en cada movimiento: junto a los bulones (cat. B)', O['Scara'], 6900 * (12. / .575e6)**(1 / 3), 'MPa')
v(SO, 'M16 a la pared: corte', O['EV'], .945 * .75 * FNV * AB / 1e3, 'kN'); v(SO, 'M16 a la pared: tracción con corte', O['ET'], .75 * min(FNT, 1.3 * FNT - FNT / (.75 * FNV) * O['EV'] * 1e3 / AB) * AB / 1e3, 'kN')
v(SO, 'M16: barrido de rosca en la pared de 19.05, con el pretensado', 91. + O['ET'], .75 * .6 * FU36 * .875 * pi * 16 * 16 / 1e3, 'kN')
v(SO, 'M16 a la pared: aplastamiento de la chapa de 12.7', O['EV'], .75 * min(2.4 * 16 * 12.7 * FU, 1.2 * (30 - 9) * 12.7 * FU) / 1e3, 'kN')
v(SO, 'M16 a la pared, caras granalladas sin pintar (clase B): deslizamiento', O['EV'], .85 * .50 * 1.13 * .85 * 91. * (1 - O['ET'] / (1.13 * 91.)), 'kN')
def _ra(z, k, i_, cl, er, u0): return abs(np.subtract(*(rueda(z, k, sg, i_, cl, er, u0)[1] for sg in (1, -1))))      # kN: rango del empuje que el rodamiento del lado del motor da a la pared, con el empuje de la rueda invertido
_rx = list(itertools.product(KK, (None, 0, 1), (.06, .12), (-E_ARM, 0., E_ARM), (-U_AR, U_AR))); RA2 = {1: max(_ra(z, *x) for z in _top(_mI, _H) + _top(_mI, lambda z: z['N']) for x in _rx), 2: max(_ra(z, *x) for z in _top(_m, _H, 2) + _top(_m, lambda z: z['r'][0]) for x in _rx)}
S_CJ = Sp - SL(mw); FMP, BMP = max(ra, rb), 243.      # el momento del soporte se va por la pared hacia sus dos apoyos, el diafragma y la cabecera: como viga apoyada, la parte mayor es FMP; BMP: alto de la pared, igual que en SL
S_LA = {q: SL(mw) * x / (2 * HS) for q, x in RA2.items()}; S_SO = {q: O[k_] * FMP * 6 / (BMP * t.T_LAT**2) for q, k_ in ((1, 'RM'), (2, 'SM'))}; S_PM = {q: S_LA[q] + S_SO[q] + S_CJ for q in (1, 2)}      # MPa, rueda motriz: rodamiento, soporte y cajón
Sp = max(SL(mw) + S_CJ, S_PM[1]); R[ip] = (*R[ip][:2], Sp, R[ip][3], 'MPa', Sp / R[ip][3])      # rueda conducida: todo el empuje por el rodamiento, sin soporte; rueda motriz: rodamiento más soporte, caso I
v('Alojamiento y pared', 'Pared: control con oblicuidad invertida en cada movimiento, rueda motriz (cat. E)', S_PM[2], 6900 * (1.1 / .575e6)**(1 / 3), 'MPa')
print('pared, pie del cordón: conducida', round(SL(mw) + S_CJ, 1), 'motriz', S_LA, S_SO, round(S_CJ, 1), 'RA2', RA2)
MF_ = 2 * TN; _b1 = t.X0 - t.S_B[0]                                 # el par del motor entra al cajón por estos bulones, junto a la rueda: rango completo, N·m
_u = U(max(t.XF - _b1, 1.)); v(SO, 'Alma en los agujeros Ø18, toda la fuerza en el alma: fatiga (cat. D)', max(dsv(_b1, y - t.YI, _u, 100.) for y in (-t.S_B[1], t.S_B[1])) * 220 / (220 - 36), fsr('D'), 'MPa')
# --- grupos de M16 de la garra
ey = (t.G_Y[1] - t.G_Y[0]) / 2
def grupo(g, V, ML, q):                                              # 2 M16 uno sobre otro; V kN en el plano del alma, ML N·m fuera del plano, q N/mm en los cordones de la barra
    V1 = V / 2; T1 = ML / (2 * ey); fnt = min(FNT, 1.3 * FNT - FNT / (.75 * FNV) * V1 * 1e3 / AB)
    v(g, 'M16 8.8: corte del bulón', V1, .945 * .75 * FNV * AB / 1e3, 'kN'); v(g, 'M16 8.8: tracción con corte', T1, .75 * fnt * AB / 1e3, 'kN')
    v(g, 'M16: barrido de rosca en la barra de 19.05, con el pretensado', 91. + T1, .75 * .6 * FU36 * .875 * pi * 16 * 16 / 1e3, 'kN')
    v(g, 'M16: aplastamiento de la pierna de 12.7', V1, .75 * min(2.4 * 16 * 12.7 * FU, 1.2 * (30 - 9) * 12.7 * FU) / 1e3, 'kN')
    v(g, 'M16 pretensados, caras granalladas sin pintar (clase B): deslizamiento', V1, .85 * .50 * 1.13 * .85 * 91. * (1 - T1 / (1.13 * 91.)), 'kN')
    v(g, 'Barras roscadas–alma, filete de 4', q, min(W4, .75 * .6 * FU * 4.8), 'N/mm')
# --- garra antivuelco: 2 M16, uno sobre otro; solo el tiro de vuelco. Cota: el tiro de las dos ruedas en una sola punta y la testera pivoteando en la otra rueda
GA = 'Garra antivuelco'; FG = n.FG * 2 * t.X0 / (t.X0 + t.XG); eg = (t.ZG + t.T_GAR / 2) - (t.Z0 + 35.); MG = FG * eg      # contacto en la punta del labio, a 35 del eje del riel: el peor caso para la garra; para el riel, el borde del ala
_lb = t.BG_Y[1] - t.BG_Y[0]; grupo(GA, FG, MG, FG / (2 * _lb) * 1e3 + MG * 1e3 / (_lb**2 / 3))
v(GA, 'Pierna y labio de 12.7: flexión', MG / 1e3, .9 * F24 * 150 * 12.7**2 / 4 / 1e6, 'kN·m')
v(GA, 'Labio–pierna, dos filetes de 5 en 150 mm', (FG / 300 + MG / (12.7 * 150)) * 1e3, W5, 'N/mm')
MG2 = max(rg([x['Mz'] + e * x['Vy'] * (1250. - t.XG) / 1e3 for x in L]) for L in CJ.values() for e in (1, -1)) / 1.5; bl_ = 60 - 3.25      # peor caso: el labio tira en el borde del ala; brazo hasta la cara del alma del HEB 120 (6.5). Trabaja solo el largo del labio
v(GA, 'Ala del riel HEB 120 (11 mm) bajo el labio: flexión', FG * 1e3 * bl_ / (t.G_LG * 11.**2 / 4), .9 * F24, 'MPa'); v(GA, 'Alma del riel HEB 120 (6.5 mm): flexión por el tiro de un solo lado', FG * 1e3 * 60 / (t.G_LG * 6.5**2 / 4) / (1 - (FG * 1e3 / (t.G_LG * 6.5 * .9 * F24))**2), .9 * F24, 'MPa')      # la tracción de 4.5 MPa resta momento plástico: m = 1 - p², equilibrio de la sección rectangular
v(GA, 'Alma junto a la barra roscada de 48: fatiga (cat. C)', max(dsv(1103.3, y - t.YI, 1.) + MG2 * 1e6 * abs(y - t.YI - yg) / Ic for y in t.BG_Y), fsr('C'), 'MPa')      # S-CR61: entre la rueda y la garra no entra otra barra; el momento se lleva por estática
KN = 1 / (1 - sum(18 * t.T_AL * (y - t.YI - yg)**2 for y in t.G_Y) / Ic)      # descuento de los dos Ø18 en la inercia
v(GA, 'Alma en los Ø18 de la garra: fatiga (cat. D)', max(dsv(1103.3, y - t.YI, 1.) + MG2 * 1e6 * abs(y - t.YI - yg) / Ic for y in (t.G_Y[0] - 9, t.G_Y[1] + 9)) * KN * 220 / (220 - 36), fsr('D'), 'MPa')
_a, _b = t.G_Y[0] - t.YI, t.YS - t.G_Y[1]; P1 = MG * 1e3 / (2 * ey); MB = P1 * 2 * ey / 220 * max(_a, _b); v(GA, 'Barra roscada vertical de 48 × 19.05: flexión, apoyada en fondo y tapa', MB, .9 * 345. * (48 - 14) * 19.05**2 / 4, 'N·mm')
v(GA, 'Alma entre la punta de la barra y la tapa o el fondo: flexión', P1 * 2 * ey / 220 * max(t.YS - t.BG_Y[1], t.BG_Y[0] - t.YI) / (48 * t.T_AL**2 / 4), .9 * F24, 'MPa')
v(GA, 'Cajón: flexión por el tiro de la garra, con la rueda en el aire', n.FG * (t.X0 - t.XG) * 1e3 * (226.35 - yg) / Ic, .9 * F24, 'MPa')
_a = [(2112., 110.), (1143., 223.175)]; _y = sum(a * b for a, b in _a) / 3255; _I = 9.6 * 220**3 / 12 + sum(a * (b - _y)**2 for a, b in _a)
SXF = RGX[MX][0]; SCO = max(RGX[m][0] for m in RGX if m not in n.MOT)      # la rueda más exigida y la peor de las que no llevan motor
# ciclos raros en la punta del fondo: cuántas veces los aguanta la categoría E'. Vacío a lleno (RISA V20, S2 «pesos») y traslación con oblicuidad (caso II-2 de V28)
def nadm(S_): return .39 / (S_ / 6900)**3
def xf(dn, dv, h): return dn * 1e3 / 3255 + (dv * 100. * 1e3 + 4 * TN * 1e3) * _y / _I + sh(t.XF, 0., 100., h)
NV = {}; ZV = {}
for r in csv.DictReader(open(SC / 'carro/datos-v20/extremos-Piston.csv', encoding='utf-8-sig'), delimiter=';'):
    if r['barra'] in ('M2', 'M4') and (r['comb'] == 'S2' or re.match('I-', r['comb'])): NV.setdefault((r['barra'], r['nudo']), []).append(g(r['N']) / (1. if r['comb'] == 'S2' else 1.5))
for r in csv.DictReader(open(SC / 'carro/datos-v20/reacciones-Piston.csv', encoding='utf-8-sig'), delimiter=';'):
    if r['comb'] == 'S2': ZV[r['rueda']] = g(r['Z'])
DNV = max(max(x) - min(x) for x in NV.values()); VAC = max(ZV.values()); DVV = max(RN[MV]) - VAC; SV = xf(DNV, DVV, HL)
# traslación con oblicuidad (caso II-2, V28): cuenta de ciclos con el sentido de la oblicuidad invertido en cada movimiento
N_MOV = 1.15e6                                                    # arranques del carro en la vida: operacion/horas_traslacion.py
assert N_MOV / 2 == .575e6                                           # ciclos del control con oblicuidad del soporte
def oblicuidad():
    r = []
    for m in n.MOT:
        for p in n.d:
            G = {}
            for f in n.C12:
                if f['m'] == m and f['p'] == p and f['lc'] in n.TRAS and f['lc'] > 15: G.setdefault(n.d[p]['E'][m][str(f['lc'])]['I'][2] > 0, []).append((f['H'] / f['nu'], f['N'] / f['nu'], f['lc'], f['H'] / f['nu'] - abs(n.d[p]['E'][m][str(f['lc'])]['I'][2]) / f['nu']))
            a, b = max(G[True]), max(G[False]); s1 = xf(dN / 1.5, abs(a[1] - b[1]), (a[0] + b[0]) / 2); dh = max(max(x)[0] - min(x)[0] for x in G.values()); s2 = xf(0., 0., dh / 2)
            r.append((N_MOV / 2 / nadm(s1) + N_MOV / nadm(s2), s1, s2, dh, a, b, m, p))
    return max(r)
OB = oblicuidad(); S3 = dN * 1e3 / 1.5 / 3255 + (max(RN[MV]) - min(OB[4][1], OB[5][1])) * 100. * 1e3 * _y / _I   # S3: excavación entre dos movimientos
DOB = (N_MOV / 2 / nadm(OB[1]), N_MOV / nadm(OB[2]), N_MOV / nadm(S3)); assert sum(DOB) < 1.
if __name__ == '__main__':
    gr = ''
    for a, b, d, c, u, x in R:
        if a != gr: print('--', a); gr = a
        print(f'{b:66} {d:8.2f} / {c:8.2f} {u:5} {x:.2f}', '' if x <= .8 else '<-- pasa de 0.80')
