"""Apoyo deslizante con clip soldable VA 105/36/13: resistencia AISC 360-22 (LRFD) y fatiga ISO 5049-1. Salida: clip.json.
x desde el eje del poste hacia la punta del ala de la UPN; alturas desde la cara superior del asiento; mm, N, MPa.
Medidas del clip: ficha del fabricante; las que la ficha no acota, leídas a escala de su dibujo (D-UC4: la ficha es la base)."""
import json, lzma, math as m
from pathlib import Path
import numpy as np
from espesores import TAS, TCV
from pasos_tex import L, paso, B as BX, MPa, N_, Nmm, mm, mm2, kN
H = Path(__file__).resolve().parent
nu = {'I': 1.5, 'II': 1.33, 'III': 1.2}
caso = lambda l: 'I' if l <= 17 else 'III' if 54 <= l <= 68 else 'II'
IF = json.load(lzma.open(H/'v28_iface.json.xz', 'rt'))
COMB = [(r, p, int(l), caso(int(l)), max(0., -F[1])*1e3, abs(F[2])*1e3, abs(F[0])*1e3) for r in IF for p in IF[r] if p not in ('M306', 'M308') for l, F in IF[r][p].items()]
C1 = [q for q in COMB if q[3] == 'I']
CV = json.loads((H.parent/'rev-4/curvas_iso5049_t20_t21.json').read_text(encoding='utf-8')); sD = float(np.interp(0, CV['kappa'], CV['C_t_K4']))
Fy, Fu, FEXX = 235., 360., 480.
X0, XP, XN, HT, WC = 42.5, 40., 11.3, 14., 6.        # frente de la base; cara del poste; punta de la tapa (cota 74 de la ficha); altura de F_t; cateto
a = .707*WC
SEG = [((45, 0), (45, 71)), ((4, 71), (45, 71)), ((19, 0), (45, 0)), ((19, 0), (5.5, 22))]     # (fondo desde el frente, largo)
P, W = [], []
for p, q in SEG:
    p, q = np.array(p, float), np.array(q, float); l_ = np.hypot(*(q - p)); n = 200
    P += [p + (q - p)*(i + .5)/n for i in range(n)]; W += [l_/n]*n
P, W = np.array(P), np.array(W); P[:, 0] += X0; Lw = W.sum(); c0 = (P*W[:, None]).sum(0)/Lw; D = P - c0
I = np.array([[(W*D[:, i]*D[:, j]).sum() for j in (0, 1)] for i in (0, 1)]); J = I[0, 0] + I[1, 1]
def cordon(q):
    """Fuerza por mm máxima en el grupo de cordones: normal, transversal y longitudinal (método elástico, los tres momentos)."""
    up, ft, fx = q[4:7]; r = np.array([XN, 35.5]) - c0
    k = np.linalg.solve(I, up*r + np.array([-ft*HT, -fx*HT])); fn = up/Lw + D@k; T = -ft*r[1] + fx*r[0]
    x_ = ft/Lw - T*D[:, 1]/J; y_ = fx/Lw + T*D[:, 0]/J; f = np.sqrt(fn**2 + x_**2 + y_**2); i = int(f.argmax())
    return float(f[i]), float(abs(fn[i])), float(np.hypot(x_[i], y_[i]))
_k = np.linalg.solve(I, 1000*(np.array([XN, 35.5]) - c0)); _f = 1000/Lw + D@_k      # control: el grupo devuelve la carga y su momento
assert abs((_f*W).sum() - 1000) < 1 and abs((_f*W*P[:, 0]).sum() - 1000*XN) < 20
XX = np.arange(XP, X0 + 45.1, .5)
def voladizo(q, cara=False):
    """Momento del asiento en cada sección x ≥ cara del poste: solo cargan los cordones que quedan afuera de la sección. Devuelve (M, x) máximos."""
    up, ft, fx = q[4:7]; r = np.array([XN, 35.5]) - c0
    k = np.linalg.solve(I, up*r + np.array([-ft*HT, -fx*HT])); fn = (up/Lw + D@k)*W
    mm_ = [(-(fn*np.clip(P[:, 0] - x, 0, None)).sum() + ft/Lw*W[P[:, 0] > x].sum()*TAS/2) for x in XX]; i = int(np.abs(mm_).argmax())
    if cara: return abs(float(mm_[0]))          # sección en la cara del poste
    voladizo.curva = [round(float(v), 1) for v in mm_]
    return abs(float(mm_[i])), float(XX[i])
Mo = lambda q: voladizo(q)[0]
OUT = []
def add(i, tit, ref, que, w, dem, cap, u, dcr, pasos, tipo='estática', d=1):
    OUT.append(dict(id=i, titulo=tit, ref=ref, que=que, U=dcr, dcr=round(dcr, 3), dem=f'{dem:.{d}f}~{u}', cap=f'{cap:.{d}f}~{u}', tipo=tipo, pasos=pasos,
        eq=f'{dem:.{d}f} {u} ≤ {cap:.{d}f} {u}', Uc=None, FS=None, nu_cota=False, nota='', grupo='Deslizante, clip', fuente='V28',
        rz=dict(barra=w[1], lc=w[2], corrida=w[0].replace('_', ' '), caso=w[3], Fup=w[4]/1e3, Ft=w[5]/1e3, Fx=w[6]/1e3, iface=True, grapa=True)))
DCR = lambda n, c, r, d=1: paso('Relación demanda/capacidad', 'Verifica si es menor o igual que 1.', r'DCR &= \frac{%s}{%s} = %s' % (L(n, d), L(c, d), BX(r, 2, '')), ref='AISC 360-22 B3.1 (LRFD)')
F11 = paso('Resistencia de diseño a flexión de la chapa', 'Barra rectangular en su eje débil: momento plástico con el tope de 1,5 veces el de fluencia; $\\phi_b$ = 0,90.',
           r'\frac{\phi_b M_n}{S} &= 0{,}90\cdot235\cdot1{,}5 = %s' % BX(.9*1.5*Fy), ref='AISC 360-22 F11.1 (F11-1), F1')
# ---- cordón de la base
w = max(COMB, key=lambda q: cordon(q)[0]); q_, qn, qv = cordon(w); fw = q_/a
GRP = paso('Grupo de cordones de la base', 'Filete de 6 en el fondo, los dos lados y el chaflán de la base; nunca del lado del ala. El centro del grupo se mide desde el eje del poste.',
    r'a &= 0{,}707\cdot6 = %s%s,\qquad L_w = %s%s,\qquad x_c = %s%s,\qquad I_z = %s\,\mathrm{mm^3}' % (L(a, 2), mm, L(Lw), mm, L(c0[0]), mm, L(I[0, 0], 0)), ref='Fabricante (ficha VA 105)')
def FUERZA(srv=''): return paso('Fuerza por milímetro de cordón', 'La cinta levanta la tapa a $x_n$ = 11,3 y empuja la base a 14 de altura. Se suman el corte directo y los momentos en los tres ejes, en el punto más cargado.' + srv,
    r'M &= F_{up}\,(x_c-x_n)+F_t\cdot14', r'q &= \sqrt{q_n^2+q_v^2}', ref='Método elástico del grupo de cordones')
p_ = FUERZA(); p_['q'] = [r'M &= F_{up}\,(x_c-11{,}3)+F_t\cdot14 = %s' % BX((w[4]*(c0[0] - XN) + w[5]*HT)/1e6, 3, r'\,\mathrm{kN\,m}'), r'q &= \sqrt{q_n^2+q_v^2} = \sqrt{%s^2+%s^2} = %s' % (L(qn), L(qv), BX(q_, 1, r'\,\mathrm{N/mm}'))]
add('CW', 'Clip: cordón de la base (filete 6)', 'AISC 360-22 J2.4 (J2-4)', 'El cordón une la base del clip con el asiento y toma el levantamiento, el empuje transversal y el roce de la cinta.', w, fw, 216., 'MPa', fw/216, [GRP, p_,
    paso('Tensión en la garganta', 'La fuerza por milímetro dividida por la garganta del filete.', r'f_w &= \frac{q}{a} = \frac{%s}{%s} = %s' % (L(q_), L(a, 2), BX(fw)), ref='AISC 360-22 J2.4'),
    paso('Resistencia de diseño del filete', 'Electrodo E70; $\\phi$ = 0,75; sin aumento por dirección ($k_{ds}$ = 1).', r'\phi F_{nw} &= 0{,}75\cdot0{,}60\cdot480 = %s' % BX(216.), ref='AISC 360-22 J2.4 (J2-4), t.J2.5'), DCR(fw, 216, fw/216)])
cb = min(.6*Fy, .75*.6*Fu)*TAS
add('CB', 'Asiento ½″: metal base junto al cordón del clip', 'AISC 360-22 J4.2', 'La chapa del asiento recibe la fuerza del cordón en su cara superior; se verifica a corte en el espesor.', w, q_, cb, 'N/mm', q_/cb,
    [paso('Demanda', 'La fuerza por milímetro del chequeo del cordón.', r'q &= %s' % BX(q_, 1, r'\,\mathrm{N/mm}'), ref='Verificación del cordón de la base'), paso('Resistencia de diseño por milímetro', 'El menor entre fluencia ($\\phi$ = 1,00) y rotura por corte ($\\phi$ = 0,75).',
     r'\phi r_n &= \min(0{,}60\cdot235;\ 0{,}75\cdot0{,}60\cdot360)\cdot12{,}7 = %s' % BX(cb, 0, r'\,\mathrm{N/mm}'), ref='AISC 360-22 J4.2 (J4-3, J4-4)'), DCR(q_, cb, q_/cb)])
# ---- asiento en voladizo
bA = 80.; SA = bA*TAS**2/6
w = max(COMB, key=Mo); M = Mo(w); s = M/SA
MA = voladizo(w) and voladizo.curva[::4]      # diagrama de momento del asiento, un punto cada 2 mm desde la cara del poste
def PM(q):
    M_, x_ = voladizo(q)
    return paso('Momento máximo en el voladizo', 'El asiento recibe la fuerza a través de los cordones del clip. El momento crece desde la cara del poste (x = 40) hacia afuera hasta que los cordones empiezan a descargar; con el reparto elástico del grupo, el máximo queda en x = %s. $f_{n,i}$ es la fuerza normal de cada tramo de cordón exterior a la sección y $l_i$ su largo.' % L(x_, 0),
        r'M(x) &= \left|\sum_{x_i>x} f_{n,i}\,l_i\,(x_i-x)-\frac{F_t}{L_w}\,\frac{t}{2}\sum_{x_i>x} l_i\right|', r'M_{max} &= %s' % BX(M_, 0, Nmm), ref='Equilibrio del tramo exterior del asiento')
add('CA', 'Asiento ½″: flexión del voladizo bajo el clip', 'AISC 360-22 F11.1', 'La parte del asiento que sobresale del poste lleva el clip y se flexiona cuando la cinta se levanta: la cara de arriba queda traccionada. Se cuenta solo el ancho del poste, 80 mm (lado seguro).', w, s, .9*1.5*Fy, 'MPa', s/(.9*1.5*Fy),
    [PM(w), paso('Tensión de flexión', 'Sección de 80 × 12,7.', r'f_b &= \frac{M}{80\cdot12{,}7^2/6} = \frac{%s}{%s} = %s' % (L(M, 0), L(SA, 0), BX(s)), ref='Estática'), F11, DCR(s, .9*1.5*Fy, s/(.9*1.5*Fy))])
# ---- tapa, bulón y capacidad lateral del clip
w = max(COMB, key=lambda q: q[4]); up = w[4]; tt, bt, x1, xb, xr = 8.3, 60., 38., 64., 87.
Wh = (60 - 18)*10**2/6; s1, s = up*(x1 - XN)/(bt*tt**2/6), up*(xb - XN)/Wh; assert s > s1
add('CT', 'Clip: flexión de la tapa por el levantamiento', 'AISC 360-22 F11.1', 'La tapa retiene el ala cuando la cinta se levanta y hace palanca sobre el bulón.', w, s, .9*1.5*Fy, 'MPa', s/(.9*1.5*Fy),
    [paso('Tensión de flexión en el agujero del bulón', 'La tapa hace palanca y su momento es máximo en el bulón, a 64 − 11,3 = 52,7 de la nariz. Sección neta de (60 − 18) × 10 (Fabricante, ficha VA 105). En el borde de la base la tensión es menor: %s MPa.' % L(s1),
          r'f_b &= \frac{F_{up}\cdot52{,}7}{42\cdot10^2/6} = \frac{%s\cdot52{,}7}{%s} = %s' % (L(up, 0), L(Wh, 0), BX(s)), ref='Estática'),
     dict(F11, e='El clip es de acero St 52-3; se usa $F_y$ = 235 MPa (lado seguro).'), DCR(s, .9*1.5*Fy, s/(.9*1.5*Fy))])
T = up*(xr - XN)/(xr - xb)/1e3; cT = .75*620*m.pi*16**2/4/1e3
add('CM', 'Clip: tracción del bulón M16 8.8', 'AISC 360-22 J3.7 (J3-1)', 'La tapa hace palanca entre la nariz y el borde posterior; el bulón toma la reacción.', w, T, cT, 'kN', T/cT,
    [paso('Tracción por palanca', 'Nariz en 11,3, bulón en 64 y apoyo posterior en 87 (Fabricante, ficha VA 105).', r'T_u &= F_{up}\,\frac{87-11{,}3}{87-64} = %s' % BX(T, 1, kN), ref='Equilibrio'),
     paso('Resistencia de diseño', 'Grado 8.8 tomado como grupo 120 de la AISC ($F_{nt}$ = 620 MPa).', r'\phi F_{nt}A_b &= 0{,}75\cdot620\cdot201 = %s' % BX(cT, 1, kN), ref='AISC 360-22 J3.7 (J3-1), t.J3.2'), DCR(T, cT, T/cT)])
w = max(COMB, key=lambda q: q[5]); ft = w[5]
add('CL', 'Clip: empuje transversal contra la capacidad del fabricante', 'Fabricante, ficha VA 105', 'La punta del ala empuja la base del clip hacia afuera; la ficha declara la carga lateral máxima.', w, ft/1e3, 120., 'kN', ft/120e3,
    [paso('Comparación', 'Carga lateral máxima de la ficha: 120 kN.', r'\frac{F_t}{120} &= \frac{%s}{120} = %s' % (L(ft/1e3, 2), BX(ft/120e3, 2, '')), ref='Fabricante')], d=2)
hc, bc = 2.6, 36.; s = ft/(hc*bc)
add('CC', 'Contacto de la punta del ala de la UPN con la base del clip', 'AISC 360-22 J4.4', 'Con empuje hacia afuera, la punta del ala apoya en la pestaña de la tapa, que lo pasa a la base.', w, s, .9*Fy, 'MPa', s/(.9*Fy),
    [paso('Presión de contacto', 'Cara plana de la punta del ala: 7,6 menos el redondeo de 5; frente recto de la base: 36 (Fabricante, ficha VA 105).', r'f_p &= \frac{F_t}{2{,}6\cdot36} = \frac{%s}{%s} = %s' % (L(ft, 0), L(hc*bc), BX(s)), ref='IRAM-IAS U 500-509-2'),
     paso('Resistencia de diseño', 'Fluencia por compresión local.', r'\phi F_y &= 0{,}90\cdot235 = %s' % BX(.9*Fy), ref='AISC 360-22 J4.4 (J4-6)'), DCR(s, .9*Fy, s/(.9*Fy))])
w = max(COMB, key=lambda q: q[4]); av = XN + 17.5; tf = 10 + .08*(5.5 + 17.5); s = up*av/(60*tf**2/6)
add('CU', 'Ala inferior de la UPN 140: flexión local por la tapa', 'AISC 360-22 F11.1', 'El ala de la UPN se dobla entre el alma y la nariz del clip cuando la cinta se levanta.', w, s, .9*1.5*Fy, 'MPa', s/(.9*1.5*Fy),
    [paso('Tensión de flexión', 'Voladizo desde la cara del alma hasta la nariz: 17,5 + 11,3 = 28,8; espesor en el arranque %s; ancho 60, el de la tapa (el ala es continua: lado seguro).' % L(tf, 2), r'f_b &= \frac{F_{up}\cdot28{,}8}{60\,t_f^2/6} = \frac{%s\cdot28{,}8}{%s} = %s' % (L(up, 0), L(60*tf**2/6, 0), BX(s)), ref='IRAM-IAS U 500-509-2'), F11, DCR(s, .9*1.5*Fy, s/(.9*1.5*Fy))])
# ---- chapa vertical: solo empuje por contacto
WV = 200*TCV**2/6; w = max(COMB, key=lambda q: q[5]); s = w[5]*43.175/WV
add('G7', 'Chapa vertical ⅜″ del deslizante: flexión por el empuje', 'AISC 360-22 F11.1', 'En el deslizante la chapa vertical solo recibe el empuje de la cinta por contacto; el retroceso lo toma la base del clip.', w, s, .9*1.5*Fy, 'MPa', s/(.9*1.5*Fy),
    [paso('Tensión en el pie de la chapa', 'Resultante del contacto a $e_c$ = 43,2 del asiento (Supuesto S-U11); sección 200 × 9,53.', r'f_b &= \frac{F_t\,e_c}{200\,t^2/6} = \frac{%s\cdot43{,}2}{%s} = %s' % (L(w[5], 0), L(WV, 0), BX(s)), ref='Estática'), F11, DCR(s, .9*1.5*Fy, s/(.9*1.5*Fy))])
# ---- fatiga, caso I / 1,5; κ = 0
LIM = paso('Tensión límite de fatiga', 'El apoyo pasa de descargado a cargado ($\\kappa$ = 0). Clase de carga C; grupo K4, el más severo de la t.18.', r'\sigma_D &= %s' % BX(sD), ref='ISO 5049-1 §7.2, t.18, t.21')
def fat(i, tit, que, w, s, pasos): add(i, tit, 'ISO 5049-1 §7, t.18 (K4), t.21', que, w, s, sD, 'MPa', s/sD, pasos + [LIM], tipo='fatiga')
w = max(C1, key=lambda q: cordon(q)[0]); q_ = cordon(w)[0]
fat('CWf', 'Fatiga: cordón de la base del clip', 'El cordón cambia de tensión cada vez que la cinta se levanta y vuelve a apoyar.', w, q_/1.5/a,
    [paso('Tensión de servicio en la garganta', 'Fuerza por milímetro del mismo grupo de cordones, con la carga del caso I dividida por 1,5.', r'\sigma_{max} &= \frac{q}{1{,}5\,a} = \frac{%s}{1{,}5\cdot%s} = %s' % (L(q_), L(a, 2), BX(q_/1.5/a)), ref='ISO 5049-1 §7.1')])
w = max(C1, key=Mo); M = Mo(w); s = M/SA/1.5
fat('CAf', 'Fatiga: asiento ½″ en el voladizo bajo el clip', 'El voladizo del asiento se dobla con cada levantamiento, junto a los cordones del clip y del poste.', w, s,
    [PM(w), paso('Tensión de servicio', 'Sección de 80 × 12,7; carga del caso I dividida por 1,5.', r'\sigma_{max} &= \frac{M}{1{,}5\cdot%s} = %s' % (L(SA, 0), BX(s)), ref='ISO 5049-1 §7.1')])
w = max(C1, key=lambda q: q[5]); s = w[5]*43.175/WV/1.5
fat('G8', 'Fatiga: pie de los filetes de la chapa vertical del deslizante', 'El pie de los filetes cambia de tensión con el empuje de la cinta.', w, s,
    [paso('Tensión de servicio', 'Empuje del caso I dividido por 1,5, con brazo 43,2.', r'\sigma_{max} &= \frac{%s\cdot43{,}2}{1{,}5\cdot%s} = %s' % (L(w[5], 0), L(WV, 0), BX(s)), ref='ISO 5049-1 §7.1')])
json.dump(dict(checks=OUT, geo=dict(Lw=Lw, xc=c0[0], a=a, MA=MA)), open(H/'clip.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for c in OUT: print(f"{c['id']:4s} {c['dcr']:.3f} {c['dem']} / {c['cap']}  {c['rz']['barra']} LC {c['rz']['lc']} {c['rz']['corrida']}  {c['titulo']}")
