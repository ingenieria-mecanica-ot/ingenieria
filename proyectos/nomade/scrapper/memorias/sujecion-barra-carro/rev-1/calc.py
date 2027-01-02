"""Memoria de la sujeción de la barra de rodadura del carro al HEB 120: tope-grapa con 3 bulones M12 10.9 pretensados
(D-TR26, D-TR27), formato C (D-89, D-95, D-96). ISO 5049-1 rige cargas y uniones pretensadas (§6.2-§6.3); fatiga por AISC 360-22 ap. 3 (rige, D-122, D-CR18) e ISO §7 de control;
AISC 360-22 para resistencias (D-98). Esfuerzos: vínculos de rueda M508-M511 de RISA V28 Pistón (_cargas-v28/carro.json); giro del carro según D-CR58.
Leído el 14 dic 2026: ISO 5049-1 §6.2.1, §6.2.2, §6.3.1, §6.3.1.2, §6.3.1.3, §6.3.2, tablas 12 a 16, 18 (344, 452), 21;
AISC 360-22 J2.2b, Tabla J2.4, J2.4, Tabla J2.5, J3.2, Tabla J3.2, Tabla J3.3M, Tabla J3.4M, J3.7, J3.11, J4.2, F11;
Shigley 9.a ed. Tabla A-20 (SAE 1045 HR), Tabla 8-1 (M12) y Tabla A-31 (tuerca M12).
Uso: python3 calc.py"""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
SK = HERE.parents[5] / 'plugin/skills/memoria-calculo'; sys.path.insert(0, str(SK))
import fc, subprocess, esquemas as es
from fc import fm, paso, chequeo, al, portada, documento

C = json.load(open(HERE.parents[1] / '_cargas-v28/carro.json'))
CV = json.load(open(HERE.parents[1] / 'fatiga-barras/rev-9/curvas_iso5049_t20_t21.json'))   # curvas de las tablas 20 y 21
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 or lc >= 97 else 1.2
CASO = lambda lc: 'I' if lc < 18 else 'II' if lc < 54 else 'III' if lc < 69 else 'II'
LCS = tuple(range(8, 69)) + tuple(range(97, 133))            # casos I, II, III y II con rozamiento (_Roz); 69-93 son de vuelco
RIEL = {'z = +750': ('M508', 'M511'), 'z = −750': ('M509', 'M510')}

# ---------------- geometría (mm) y materiales (MPa)
A_B = 57.15            # barra □2¼″ (designación comercial; STEP 10.03 medido con estudio/medir_step.py)
T_F = 11.0             # ala del HEB 120 (STEP 10.03)
T_P, H_P, L_P = 12.7, 36.0, 300.0   # chapa ½″ × 36 × 300
N_BU, S_BU = 3, 40.0   # 3 bulones por tope-grapa, separados 40 (D-TR24, D-TR27)
D, D_H = 12.0, 14.0    # M12; agujero estándar AISC Tabla J3.3M
Y_B = 18.0             # eje de los bulones sobre el ala
E_MIN = 18.0           # AISC Tabla J3.4M, M12
W = 6.0                # cateto del filete
L_SEG, N_SEG = 95.0, 2  # filete exterior: 2 tramos de 95 por chapa (libre ±55 frente a los bulones)
L_MB = 10800.0         # media barra (CAD: STEP 10.03 del 16 dic 2026)
POS = (250.0, L_MB / 2, L_MB - 250.0)   # 3 por media barra (D-TR26), ejes a 250 de cada punta y en la mitad (D-TR48, CAD)
S = POS[1] - POS[0]    # paso nominal entre sujeciones
S_FL = S               # paso real entre tope-grapas (D-TR48)
N_MB = 3               # tope-grapas por media barra (D-TR26)
N_CA = 4 * N_MB        # por carro: 2 rieles × 2 medias barras
S_LAT = 1212.5         # mayor paso entre apoyos laterales: pares de topes ⅝″ (D-TR48, CAD)
L_V = POS[0] - 150.0   # voladizo de la barra desde el borde de la tope-grapa extrema hasta la punta
H_PEST = 14.0          # altura de la pestaña de la rueda propia: (Ø228 − Ø200)/2, CAD de la testera del carro
FY_P, FU_P = 235.0, 360.0           # F-24, IRAM-IAS U 500-42 t.1 (D-94)
FY_B, FU_B = 310.0, 570.0           # SAE 1045 HR, Shigley t.A-20 (D-TR55)
FU_BU, FY_BU, RM_MAX = 1000.0, 900.0, 1200.0   # 10.9: Rm 1000 a 1200, Rp0,2 900 (ISO 5049-1 §6.3.1.3)
F_TH_G, F_TH_D = 48.0, 48.0                    # AISC t.A-3.1M, casos 8.5 y 1.5 (agujeros sin bulón pretensado)
N_SR = 2 * 1.2e6                               # D-125: 1.2e6 pasadas en la vida, 2 ruedas por pasada
F_SR_D = max(F_TH_D, 6900 * (2.2 / N_SR)**0.333)   # AISC (A-3-1M), categoría D
F_PRE, M_A_PRE, AS12 = 53.3e3, 126.0, 84.3     # M12: fuerza y par de apriete, sección resistente (ISO t.14)
MU, N_PL = 0.3, 2                   # ISO t.12, superficies simplemente preparadas (C-7); 2 planos de rozamiento
NU_T = {'I': 1.4, 'II': 1.25, 'III': 1.1}        # ISO t.13
NU_A = {'I': 1.5, 'II': 1.33, 'III': 1.2}        # ISO §6.3.2
FEXX = 480.0                        # E70 (D-94)
E_ST = 200e3                        # MPa, módulo del acero
Q_B = A_B**2 * 7.85e-6 * 9.81       # N/mm, peso propio de la barra (7850 kg/m³)
F_D42, NU_D42 = 2 * Q_B * S_FL, 1.5    # N, D-42: 2 × peso de la barra en el paso máximo
# flecha elástica de la barra entre sujeciones bajo D-42 (neto q hacia arriba, tramo simplemente apoyado): informativa, sin límite normativo
FL_D42 = 5 * Q_B * S_FL**4 / (384 * E_ST * A_B**4 / 12); SIG_D42 = Q_B * S_FL**2 / 8 / (A_B**3 / 6)
H_TOPE = 15.875                      # alto de los topes laterales □⅝″
P_R, M_T = 1.75, 12.0               # paso M12 (Shigley t.8-1); altura de la tuerca hexagonal gruesa M12 (Shigley t.A-31)
SIG_D = CV['C_t_K4'][CV['kappa'].index(0)]   # ISO t.21, clase C, K4, κ = 0 (tracción)
SIG_D3 = CV['C_t_K3'][CV['kappa'].index(0)]  # ISO t.21, clase C, K3, κ = 0: ala del HEB, detalle 331 (D-TR29)

AB = math.pi * D**2 / 4
FNT, FNV = 0.75 * FU_BU, 0.450 * FU_BU          # AISC Tabla J3.2, partes roscadas (C-1)
PHI = 0.75
y_pest = A_B - H_PEST
T_W, T_AR = 6.5, 2.5   # alma del HEB 120 (STEP 10.03); arandela templada M12 de 2,5 mm (Decisión interna D-TR55; l_g/d queda dentro de ISO t.15)
LG = 2 * T_P + A_B + 2 * T_AR                   # largo apretado: barra + 2 chapas + 2 arandelas templadas (ISO §6.3.2)
E_ALA = A_B / 2 + T_P / 2 - T_W / 2              # brazo del levantamiento de la chapa hasta la cara del alma
_T15 = [(0.5, .43), (1, .42), (1.5, .40), (2, .38), (2.5, .36), (3, .33), (3.5, .32), (4, .30), (4.5, .29), (5, .27), (5.5, .26), (6, .25), (6.5, .24), (7, .22), (7.5, .21)]
def phi_e(x):
    for (a, fa), (b, fb) in zip(_T15, _T15[1:]):
        if a <= x <= b: return fa + (fb - fa) * (x - a) / (b - a)
PHI_E = phi_e(LG / D)
NA = {k: 0.12 * FY_BU * AS12 / (v * PHI_E) for k, v in NU_A.items()}       # ISO §6.3.2
TA = {k: N_BU * (F_PRE - NA[k]) * MU * N_PL / NU_T[k] for k in NU_T}       # ISO §6.3.2 al pie de la letra (D-TR24)
assert abs(0.12 * 900 * 157 / (1.5 * phi_e(100 / 16)) / 1e3 - 46.5) < 0.6  # control contra ISO t.16 (M16, l_g 100)
assert abs(0.7 * FY_BU * AS12 - F_PRE) < 200                                 # t.14: σ_F = 0.7 Rp0.2
assert H_P - Y_B >= E_MIN and Y_B >= E_MIN and y_pest - H_P > 5 and S_BU >= 3 * D
assert abs(SIG_D - 45.3) < 0.05
L_ADOP = 110.0                         # largo adoptado del bulón M12
F_TH_C, F_TH_F = 69.0, 55.0           # AISC 360-22 ap. 3: umbral de la categoría C (t.A-3.1) y menor rango de la categoría F (ec. A-3-2M)

# ---------------- demanda por combinación y por riel (RISA ×ν, tal como sale)
# giro del carro (Decisión interna D-CR58): lo que el riel z = −750, sin motores ni frenos, pide a lo largo, sin la parte de oblicuidad
# que RISA ya aplica como empuje lateral, más su resistencia a rodar en traslación; lo paran las pestañas, por eje.
TRAS = (14, 15, 42, 43, 44, 45, 121, 122, 123, 124)   # carro en traslación
INV = {42: 44, 44: 42, 43: 45, 45: 43, 121: 123, 123: 121, 122: 124, 124: 122}   # misma combinación con la oblicuidad invertida
MU_T, T_V, B_E = 0.03, 1.5, 2.5                        # ISO 5049-1 §3.2.5 b); trocha y entre ejes del carro [m]
OTRA = {'M508': 'M509', 'M509': 'M508', 'M510': 'M511', 'M511': 'M510'}
def giro(p, lc):
    """N, ya con ν (los esfuerzos de RISA lo traen)."""
    E = C[p]['E']; e = {m: E[m][str(lc)]['I'] for m in OTRA}
    ob = (e['M509'][1] - E['M509'][str(INV[lc])]['I'][1]) / 2 if lc in INV else 0.
    return (abs(e['M509'][1] + e['M510'][1] - ob) + (MU_T * (e['M509'][0] + e['M510'][0]) if lc in TRAS else 0.)) * T_V / B_E * 1e3

def filas():
    for p in C:
        for lc in LCS:
            if str(lc) not in C[p]['E']['M508']:
                continue
            for r, ms in RIEL.items():
                e = [C[p]['E'][m][str(lc)]['I'] for m in ms]; E = C[p]['E']
                hg = giro(p, lc); hr = max(max(abs(E[m][str(lc)]['I'][2]), abs(E[m][str(lc)]['I'][2] + E[OTRA[m]][str(lc)]['I'][2])) for m in ms) * 1e3
                yield dict(p=p, lc=lc, nu=NU(lc), caso=CASO(lc), riel=r, Hr=hr, hg=hg, H=hr + hg, N=[x[0] * 1e3 for x in e],
                           Fx=abs(sum(x[1] for x in e)) * 1e3)

FV = NU_D42 * F_D42
YC = [0.5 * i for i in range(int(2 * H_P) + 1)]     # altura de contacto barra–chapa A, 0 a 36 mm (C-3)
Z_n = (L_P - N_BU * D_H) * T_P**2 / 4; Z_g = L_P * T_P**2 / 4
S_g = A_B**3 / 6; S_n = (A_B - D_H) * A_B**2 / 6
lc_ = E_MIN - D_H / 2
rn = lambda t, fu: min(1.2 * lc_ * t * fu, 2.4 * D * t * fu)
Lw = N_SEG * L_SEG
rw = PHI * 0.60 * FEXX * 0.707 * W
rbm = PHI * 0.60 * FU_P * W
m_ala = 0.90 * FY_P * T_F**2 / 4                 # φMn por mm de ala (F11, Z = t²/4)

def dem(H, Fx, yc):
    Vb = H * (A_B - yc) / (A_B / 2)             # tirón vertical: la barra vuelca sobre su arista apoyada
    T = H * yc / Y_B                             # tracción total de los bulones: chapa A articulada en la base
    Vv = Vb + FV
    V = math.hypot(Vv, Fx)                       # corte total, en un plano
    M_A = H * max(yc - Y_B, yc * (Y_B - yc) / Y_B)
    M_B = T * Y_B                                # chapa B: par en la base, lo toma el filete y pasa al ala
    fwA = math.sqrt(H**2 + Vv**2 + Fx**2) / Lw
    fwB = math.sqrt((T * Y_B / T_P + Vv)**2 + T**2 + Fx**2) / Lw
    return dict(yc=yc, Vb=Vb, T=T, Vv=Vv, V=V, M_A=M_A, M_B=M_B, fwA=fwA, fwB=fwB, fw=max(fwA, fwB),
                ch='B' if fwB > fwA else 'A')

R = []
for f in filas():
    H = f['H']
    for yc in YC:
        d = dem(H, f['Fx'], yc)
        frv = d['V'] / (N_BU * AB)
        fnt_ = min(1.3 * FNT - FNT / (PHI * FNV) * frv, FNT)
        M_c = H * S_LAT / 4; M_a = 4 * H * S_LAT / 27; M_v = H * L_V
        sig = max(M_c / S_g, M_a / S_n, M_v / S_g)
        r = {**f, **d, 'fnt': fnt_, 'M_c': M_c, 'M_a': M_a, 'M_v': M_v, 'sig': sig, 'M_p': max(d['M_A'], d['M_B']),
             'Vs': d['V'] / f['nu'], 'N0': d['T'] / (N_BU * f['nu'])}
        r.update(u_v=d['V'] / (N_BU * PHI * FNV * AB), u_t=d['T'] / N_BU / (PHI * fnt_ * AB),
                 u_roz=r['Vs'] / TA[f['caso']], u_na=r['N0'] / NA[f['caso']],
                 u_cp=d['V'] / N_BU / (PHI * rn(T_P, FU_P)), u_cb=d['V'] / N_BU / (PHI * rn(A_B, FU_B)),
                 u_fp=r['M_p'] / Z_n / (0.90 * FY_P), u_vp=max(H, d['T']) / (0.60 * FY_P * L_P * T_P),
                 u_w=d['fw'] / rw, u_bm=d['fw'] / rbm, u_ala=(d['M_B'] + d['Vv'] * E_ALA) / L_P / m_ala, u_bb=sig / (0.90 * FY_B),
                 sw=d['fw'] / f['nu'] / (0.707 * W))
        r['u_fat'] = r['sw'] / SIG_D if f['caso'] == 'I' else 0.0          # fatiga: casos I sin ν (§7)
        r['sa'] = 6 * (d['M_B'] + d['Vb'] * E_ALA) / f['nu'] / (L_P * T_F**2)   # flexión local del ala, sin ν y sin D-42 (D-TR29)
        r['u_fa'] = r['sa'] / SIG_D3 if f['caso'] == 'I' else 0.0
        r['u_fA'] = r['sw'] / F_TH_F if f['caso'] == 'I' else 0.0          # AISC ap. 3, categoría F (rige)
        r['u_faA'] = r['sa'] / F_TH_C if f['caso'] == 'I' else 0.0         # AISC ap. 3, categoría C (rige)
        r['sb'] = r['N0'] / AS12; r['u_fbA'] = r['sb'] / F_TH_G if f['caso'] == 'I' else 0.0   # AISC ap. 3 §3.4(b), caso 8.5: toda la tracción al bulón
        r['sp'] = r['M_p'] / f['nu'] / ((L_P - N_BU * D_H) * T_P**2 / 6); r['u_fpA'] = r['sp'] / F_TH_D if f['caso'] == 'I' else 0.0   # §3.4(a), caso 1.5
        R.append(r)

KS = ('u_roz', 'u_na', 'u_v', 'u_t', 'u_cp', 'u_cb', 'u_fp', 'u_vp', 'u_w', 'u_bm', 'u_ala', 'u_fA', 'u_faA', 'u_fbA', 'u_fpA', 'u_fat', 'u_fa', 'u_bb')
G = {k: max(R, key=lambda r: r[k]) for k in KS}
HG_MAX = max(r['hg'] / r['nu'] for r in R); GG = max(R, key=lambda r: r['hg'] / r['nu']); GH = max(R, key=lambda r: r['H']); GZ = max(R, key=lambda r: r['Fx'])
# rango lateral de la barra en el caso I, por riel: mayor fuerza hacia un lado y hacia el otro, con el giro sumado a cada una
H_RG = []
for rl_, ms_ in RIEL.items():
    pos_, neg_ = [], []
    for pp_ in C:
        for lc_ in LCS:
            if not 8 <= lc_ <= 17 or str(lc_) not in C[pp_]['E'][ms_[0]]: continue
            for m_ in ms_:
                a_ = C[pp_]['E'][m_][str(lc_)]['I'][2] * 1e3; o_ = a_ + C[pp_]['E'][OTRA[m_]][str(lc_)]['I'][2] * 1e3
                for h_ in (a_, o_): pos_.append(h_ + giro(pp_, lc_)); neg_.append(giro(pp_, lc_) - h_)
    H_RG.append((max(pos_) + max(neg_), max(pos_), max(neg_)))
H_RG = max(H_RG); M_RG = 4 * H_RG[0] * S_LAT / 27 / 1.5; S_RG = M_RG / S_n; U_FB = S_RG / F_SR_D
print('barra fatiga', H_RG, round(S_RG, 1), round(F_SR_D, 1), round(U_FB, 3))
U_BAR = (LG + M_T + 2 * P_R) / L_ADOP   # la tuerca queda completa, con 2 filetes afuera (D-TR50)
# mayor empuje hacia arriba de la pestaña sin ν: µ·H − N (FEM 2.131, 2-2.2.5, µ = 0.25), casos I a III, rueda apoyada; igual que la memoria rueda–riel del carro
E_PES, LC_PES, P_PES = max((0.25 * q['H'] / q['nu'] - n / q['nu'], q['lc'], q['p']) for q in R if q['yc'] == 0 for n in q['N'] if n >= 0)
FL_PES = E_PES * S_FL**3 / (48 * E_ST * A_B**4 / 12) - FL_D42; SIG_PES = (E_PES * S_FL / 4 - Q_B * S_FL**2 / 8) / (A_B**3 / 6)
G['u_fBar'] = {**G['u_bb'], 'u_fBar': U_FB}
assert max(G[k][k] for k in G) < 1 and U_BAR < 1
for k in G: print(k, round(G[k][k], 3), G[k]['p'], G[k]['lc'], G[k]['riel'], 'yc', G[k]['yc'], G[k]['ch'])
print('NA', {k: round(v) for k, v in NA.items()}, 'TA', {k: round(v) for k, v in TA.items()}, 'phi', round(PHI_E, 4))
print('largo bulon', round(LG + M_T + 2 * P_R, 1), 'sigD', SIG_D)

# ---------------- texto (formato C)
def f_barra():
    e = es.E(3.2, -40, 110, 'barra')
    e.rec(0, 0, A_B, A_B).rec(0, A_B / 2 - D_H / 2, A_B, A_B / 2 + D_H / 2, e='thin', f='fill=white')
    for x in (0, A_B - 5):
        for y0, y1 in ((0, A_B / 2 - D_H / 2), (A_B / 2 + D_H / 2, A_B)): e.rec(x, y0, x + 5, y1, e='thin', f='fill=red!30')
    e.fle((95, A_B - 8), (A_B + 2, A_B - 8), r'$\Delta H$')
    e.cota((0, 0), (A_B, 0), '57.15', -1.2)
    return e.out()
pos = lambda r: r['p'].split(' · ')[0].capitalize().replace('Rueda der - centro izquierdo', 'Rueda der.–centro izq.')
def lcn(r): return f"combinación {r['lc']} ($\\nu={fm(r['nu'], 2)}$), posición «{pos(r)}», riel ${r['riel'].replace('−', '-')}$"
kN = lambda x, d=2: fm(x / 1e3, d) + r"\,\mathrm{kN}"
g = lambda k: G[k]
L_bul = LG + M_T + 2 * P_R

# (verificación, clave, demanda, capacidad)
VER = [('Rozamiento con apriete (ISO §6.3.2)', 'u_roz', kN(g('u_roz')['Vs']), kN(TA[g('u_roz')['caso']])),
       ('Tracción adicional de un bulón (ISO §6.3.2)', 'u_na', kN(g('u_na')['N0']), kN(NA[g('u_na')['caso']])),
       ('Corte de los bulones (AISC)', 'u_v', kN(g('u_v')['V']), kN(N_BU * PHI * FNV * AB)),
       ('Tracción con corte de un bulón (AISC)', 'u_t', kN(g('u_t')['T'] / N_BU), kN(PHI * g('u_t')['fnt'] * AB)),
       ('Aplastamiento en la chapa', 'u_cp', kN(g('u_cp')['V'] / N_BU), kN(PHI * rn(T_P, FU_P))),
       ('Aplastamiento en la barra', 'u_cb', kN(g('u_cb')['V'] / N_BU), kN(PHI * rn(A_B, FU_B))),
       ('Flexión de la chapa', 'u_fp', fm(g('u_fp')['M_p'] / 1e6, 3) + r"\,\mathrm{kN\,m}", fm(0.9 * FY_P * Z_n / 1e6, 3) + r"\,\mathrm{kN\,m}"),
       ('Corte de la chapa en la base', 'u_vp', kN(max(g('u_vp')['H'], g('u_vp')['T'])), kN(0.6 * FY_P * L_P * T_P)),
       ('Filete chapa--ala: aporte', 'u_w', fm(g('u_w')['fw'], 0) + r"\,\mathrm{N/mm}", fm(rw, 0) + r"\,\mathrm{N/mm}"),
       ('Filete chapa--ala: metal base', 'u_bm', fm(g('u_bm')['fw'], 0) + r"\,\mathrm{N/mm}", fm(rbm, 0) + r"\,\mathrm{N/mm}"),
       ('Flexión local del ala del HEB', 'u_ala', fm((g('u_ala')['M_B'] + g('u_ala')['Vv'] * E_ALA) / L_P, 0) + r"\,\mathrm{N\,mm/mm}", fm(m_ala, 0) + r"\,\mathrm{N\,mm/mm}"),
       ('Fatiga del filete chapa--ala (AISC ap. 3, cat. F)', 'u_fA', fm(g('u_fA')['sw'], 1) + r"\,\mathrm{MPa}", fm(F_TH_F, 0) + r"\,\mathrm{MPa}"),
       ('Fatiga del ala del HEB (AISC ap. 3, cat. C)', 'u_faA', fm(g('u_faA')['sa'], 1) + r"\,\mathrm{MPa}", fm(F_TH_C, 0) + r"\,\mathrm{MPa}"),
       ('Fatiga del bulón (AISC ap. 3, cat. G)', 'u_fbA', fm(g('u_fbA')['sb'], 1) + r"\,\mathrm{MPa}", fm(F_TH_G, 0) + r"\,\mathrm{MPa}"),
       ('Fatiga de la chapa (AISC ap. 3, cat. D)', 'u_fpA', fm(g('u_fpA')['sp'], 1) + r"\,\mathrm{MPa}", fm(F_TH_D, 0) + r"\,\mathrm{MPa}"),
       ('Fatiga de la barra en los agujeros (AISC ap. 3, cat. D)', 'u_fBar', fm(S_RG, 1) + r"\,\mathrm{MPa}", fm(F_SR_D, 1) + r"\,\mathrm{MPa}"),
       ('Fatiga del filete chapa--ala (ISO §7, control)', 'u_fat', fm(g('u_fat')['sw'], 1) + r"\,\mathrm{MPa}", fm(SIG_D, 1) + r"\,\mathrm{MPa}"),
       ('Fatiga del ala del HEB (ISO §7, control)', 'u_fa', fm(g('u_fa')['sa'], 1) + r"\,\mathrm{MPa}", fm(SIG_D3, 1) + r"\,\mathrm{MPa}"),
       ('Flexión lateral de la barra', 'u_bb', fm(g('u_bb')['sig'], 0) + r"\,\mathrm{MPa}", fm(0.9 * FY_B, 0) + r"\,\mathrm{MPa}")]
PHIS = dict(u_v=PHI, u_t=PHI, u_cp=PHI, u_cb=PHI, u_w=PHI, u_bm=PHI, u_fp=0.90, u_ala=0.90, u_bb=0.90)   # φ de AISC por fila
FILAS_PHI = ''.join(f"{v} & ${dm}$ & ${'--'}$ & $\\phi={fm(PHIS[k], 2)}$ & {fm(G[k][k] * PHIS[k], 2)} & {fm(G[k]['nu'] / (G[k][k] * PHIS[k]), 2)}\\\\\n"
                    for v, k, dm, _ in VER if k in PHIS)   # uso sin φ y FS global limpio (criterios 4 y 5 del subproyecto)
FILAS = [(v, G[k][k]) for v, k, _, _ in VER] + [('Largo del bulón, tuerca completa', U_BAR)]
gob = max((i for i in range(len(FILAS)) if 'control' not in FILAS[i][0] and 'Largo del bulón' not in FILAS[i][0]), key=lambda i: FILAS[i][1])   # gobierna la norma que rige

ESQ = r"""\begin{tikzpicture}[x=0.75mm,y=0.75mm]
\fill[fijo] (-60,-11) rectangle (60,-14);
\draw[perfil corte] (-60,-11) rectangle (60,0);
\draw[chapa corte inv] (-28.575,0) rectangle (28.575,57.15);
\draw[chapa corte] (-41.275,0) rectangle (-28.575,36);
\draw[chapa corte] (28.575,0) rectangle (41.275,36);
\draw[bulon] (-43.775,12) rectangle (66.225,24);
\draw[hex] (-51.275,9) rectangle (-43.775,27); \draw[hex] (43.775,9) rectangle (55.775,27);
\draw[arandela] (-43.775,6) rectangle (-41.275,30); \draw[arandela] (41.275,6) rectangle (43.775,30);
\sgfilete{-41.275,0}{180}{90}{2.2}\sgfilete{41.275,0}{0}{90}{2.2}
\draw[eje] (-60,18) -- (75,18); \draw[eje] (0,-16) -- (0,62);
\draw[fuerza] (-58,50) -- (-30,50) node[rotulo, above, pos=0.3] {$H$};
\draw[fuerza] (14,57.15) -- (14,72) node[rotulo, right] {$F_v$};
\sgcota{-28.575,57.15}{28.575,57.15}{1.75}{57.15}
\sgcota{-41.275,36}{-28.575,36}{0.6}{12.7}
\sgcota{41.275,36}{41.275,0}{3.4}{36}
\sgcota{55,18}{55,0}{1.0}{18}
\draw[ext] (-22,52) -- (-48,70) node[rotulo pieza, left] {barra SAE 1045};
\draw[ext] (-35,30) -- (-72,40) node[rotulo pieza, left] {chapa A};
\draw[ext] (35,30) -- (35,46) -- (48,46) node[rotulo pieza, right] {chapa B};
\draw[ext] (-50,-5) -- (-72,-5) node[rotulo pieza, left] {ala del HEB 120};
\draw[ext] (51,25) -- (62,40) node[rotulo pieza, right] {3 × M12 10.9};
\end{tikzpicture}"""

VISTA = r"""\begin{tikzpicture}[x=0.4mm,y=0.4mm]
\fill[fijo] (-190,-11) rectangle (190,-14);
\draw[perfil corte] (-190,-11) rectangle (190,0);
\draw[chapa vista] (-190,0) rectangle (190,57.15);
\draw[chapa corte] (-150,0) rectangle (150,36);
\draw[hex] (-47,11) rectangle (-33,25); \draw[hex] (-7,11) rectangle (7,25); \draw[hex] (33,11) rectangle (47,25);
\draw[eje] (-40,-16) -- (-40,66); \draw[eje] (0,-16) -- (0,66); \draw[eje] (40,-16) -- (40,66); \draw[eje] (-165,18) -- (165,18);
\draw[soldadura] (-150,0) -- (-55,0); \draw[soldadura] (55,0) -- (150,0);
\sgcota{-150,0}{150,0}{-2.6}{300}
\sgcota{-150,0}{-55,0}{-1.4}{95}\sgcota{-55,0}{55,0}{-1.4}{110}\sgcota{55,0}{150,0}{-1.4}{95}
\sgcota{-40,57.15}{0,57.15}{0.6}{40}\sgcota{0,57.15}{40,57.15}{0.6}{40}
\sgcota{150,36}{150,0}{1.0}{36}\sgcota{-180,57.15}{-180,0}{0.8}{57.15}\sgcota{47,18}{47,0}{0.5}{18}
\draw[ext] (-95,0) -- (-125,-86) -- (-60,-86); \fill (-112,-86) -- (-106,-80) -- (-100,-86) -- cycle;
\node[rotulo, above right] at (-98,-86) {z6 \ 2$\times$95 (110)};
\draw[ext] (-120,30) -- (-150,80) node[rotulo pieza, right] {1 chapa ½″ × 36 × 300};
\draw[ext] (110,50) -- (90,80) node[rotulo pieza, right] {5 barra □2¼″ SAE 1045};
\draw[ext] (-40,22) -- (-65,66) node[rotulo pieza, left] {2-3-4 3 × M12 × 110 10.9};
\draw[ext] (180,-6) -- (180,-24) node[rotulo pieza, left] {ala HEB 120};
\end{tikzpicture}"""

def picto(txt):
    return (r"\begin{tikzpicture}[x=0.32mm,y=0.32mm]\draw[perfil corte](-45,-6) rectangle (45,0);"
            r"\draw[chapa corte inv](-28.6,0) rectangle (28.6,57);\draw[chapa corte](-41.3,0) rectangle (-28.6,36);"
            r"\draw[chapa corte](28.6,0) rectangle (41.3,36);\draw[bulon](-44,16) rectangle (44,20);"
            + txt + r"\end{tikzpicture}")

def f_dcl():
    e = es.E(7.5, -95, 115, 'dcl'); a = A_B; h = a / 2
    e.rec(-h, 0, h, a)
    e.fle((-h - 30, a - 4), (-h, a - 4)).tex(-h - 32, a - 4, '$H$ (pestaña)', 'east', es.R).fle((h + 30, 30), (h, 30), c=es.Z).tex(h + 32, 30, '$H$ (chapa, a $y_c$)', 'west', es.Z)
    e.fle((0, a + 24), (0, a), c=es.Z).tex(0, a + 26, '$V_b$ (bulones)', 'south', es.Z).fle((h, -24), (h, 0), c=es.Z).tex(h + 3, -14, '$V_b$ (arista apoyada)', 'west', es.Z)
    return '% esq:dcl\n' + e.out()
def f_diag(q):
    L = S_LAT / 1e3; H = q['H'] / 1e3
    return es.diagramas([('$V$', 'kN', [(0, H / 2), (L / 2, H / 2), (L / 2, -H / 2), (L, -H / 2)]), ('$M$', 'kN\\,m', [(0, 0), (L / 2, H * L / 4), (L, 0)])], ancho=8.5, marcas=[(L / 2, 'rueda')])

SUPS = ''
porta = portada(FILAS, gob,
                [('Cargas y pretensado', r'ISO 5049-1:1994 (§6.3), RISA V28 Pistón'),
                 ('Resistencia y fatiga', 'AISC 360-22 (LRFD y apéndice 3); ISO de control')],
                'memorias/sujecion-barra-carro/rev-1/calc.py', SUPS)

SEC_FAT = r"""\section{Fatiga}\label{sec:fat}
\textbf{Ala del HEB en los extremos de las chapas.} Cada chapa es un elemento soldado con filete sobre el ala: detalle 344 de la ISO 5049-1, tabla 18, grupo K3, con $e_1\le 1.5\,e_2$.

\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Condición del detalle 344 & Valor & Estado\\\midrule
Espesor de la chapa $e_1$ & 12.7\,mm & --\\
Espesor del ala $e_2$ (HEB 120) & 11\,mm & --\\
$e_1\le 1.5\,e_2$ & $12.7\le 16.5$\,mm & \cumple\\\bottomrule\end{tabular}\end{center}

Es el mismo detalle y el mismo grupo K3 que los topes laterales ⅝″ soldados al ala. La tensión del ala en esa sección es la de la barra del puente: se verifica en la memoria de fatiga de las barras del puente, con los esfuerzos de RISA en el ala (interfaz con esa memoria).

\textbf{Filete chapa--ala.} Transmite la carga de la rueda en cada pasada; se verifica en la sección de verificaciones con el caso K4 (C-6).

"""

PLANO = r"""\section{Detalle constructivo y lista de piezas}\label{sec:plano}
Barra, HEB y ubicación medidos del STEP 10.03 (16 dic 2026).
\begin{center}""" + VISTA + r"""\\[2pt]{\footnotesize Vista lateral de una sujeción, desde el lado exterior (cotas en mm). Filete ISO 2553: cateto $z$ 6, 2 tramos de 95 con 110 libres frente a los bulones; igual del otro lado de la barra.}\end{center}

\begin{center}\small\begin{tabularx}{\linewidth}{@{}c X c l@{}}\toprule Ítem & Pieza & Cant. & Material\\\midrule
1 & Chapa ½″ × 36 × 300, 3 agujeros Ø14 a 18 del ala, separados 40, centrados & 2 & F-24 (IRAM-IAS U 500-42)\\
2 & Bulón hexagonal M12 × 110, rosca parcial & 3 & Clase 10.9\\
3 & Tuerca hexagonal gruesa M12 ($m$ = 12) & 3 & Clase 10\\
4 & Arandela plana templada M12 & 6 & Templada (ISO 5049-1 §6.3.1.2)\\
5 & 3 agujeros Ø14 pasantes en la barra □2¼″, a 18 de su cara inferior, separados 40 & 3 & SAE 1045\\
6 & Filete z6, 2 × 95 por chapa, lado exterior & 2 & E70\\\bottomrule
\end{tabularx}\end{center}
Cantidades por sujeción. Por carro: """ + str(N_CA) + r""" sujeciones, """ + str(2*N_CA) + r""" chapas (""" + fm(2 * N_CA * T_P * H_P * L_P * 7.85e-6, 1) + r"""\,kg), """ + str(N_BU*N_CA) + r""" bulones, """ + str(N_BU*N_CA) + r""" tuercas, """ + str(2*N_BU*N_CA) + r""" arandelas y """ + str(N_BU*N_CA) + r""" agujeros en la barra. Posiciones en cada media barra de 10\,800\,mm, medidas desde la junta central: 250, 5\,400 y 10\,550\,mm.
\begin{itemize}\small
\item Apriete: """ + fm(M_A_PRE, 0) + r"""\,N\,m con llave dinamométrica (ISO 5049-1 tabla 14); bulón y tuerca nuevos en cada montaje; sin arandela elástica.
\item Superficies de contacto chapa--barra: sin pintura, aceite ni cascarilla suelta, cepilladas (ISO 5049-1 §6.3.1 y tabla 12, condición de $\mu=0.3$).
\item Las chapas se presentan apoyadas contra la barra, con los bulones apretados, antes de soldarlas al ala: el apriete no debe cerrar ninguna luz. Después de soldar y con la unión fría, los bulones se aflojan y se vuelven a apretar al par indicado.
\item Largo del bulón: $l_g$ (""" + fm(LG, 2) + r""", con 2 arandelas de 2,5) + tuerca (12) + 2 hilos libres (2 × 1,75) = """ + fm(L_bul, 1) + r"""\,mm; se adopta 110\,mm.
\item Las tope-grapas van con su eje a 250\,mm de cada punta de la media barra de 10\,800\,mm y en la mitad (5400\,mm); entre ellas, 4 pares de topes ⅝″ a 1212.5\,mm, el primero con su eje a 300\,mm del eje de la tope-grapa (D-TR48). La chapa ocupa de $-150$ a $+150$\,mm de su eje; entre la chapa y el tope vecino quedan 50\,mm libres.
\item Agujeros de la barra: a no menos de 18\,mm de su extremo (AISC Tabla J3.4M).
\end{itemize}

"""

tx = [r"""%% contenido: union, barra
\section{Objeto, alcance y revisiones}
Se verifica la sujeción de la barra de rodadura del carro del redler (□2¼″ SAE 1045) sobre el ala superior del HEB 120 de la viga del carro.
La sujeción es un \textbf{tope-grapa}: dos chapas ½″ × 36 × 300 soldadas al ala, una a cada lado de la barra, y \textbf{tres bulones M12 clase 10.9 pretensados}, pasantes por las dos chapas y la barra, a 18\,mm del ala y separados 40\,mm.
Va una sujeción cada """ + fm(S / 1e3, 1) + r"""\,m (Decisiones internas D-TR26 y D-TR48): """ + str(N_MB) + r""" por media barra y """ + str(N_CA) + r""" por carro. Cada una reemplaza un par de topes ⅝″.

Toma tres acciones: el empuje lateral de la rueda ($H$), la fuerza longitudinal de la barra ($F_x$) y el levantamiento ($F_v$).
El detalle constructivo y la lista de piezas están en la sección~\ref{sec:plano}; las alternativas evaluadas, en la sección~\ref{sec:alt}.

\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 22 dic 2026 & Emisión\\
1 & 28 dic 2026 & Emisión con cargas RISA V26\\ 2 & 30 dic 2026 & Cargas RISA V28, giro del carro (D-CR58) y fatiga por AISC\\\bottomrule\end{tabular}\end{center}

\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Rige: cargas y combinaciones, que entran como las reporta RISA V28 Pistón (7 posiciones del carro), ya multiplicadas por $\nu$ (Decisión interna D-65); tipo de unión abulonada (§6.2); bulones pretensados (§6.3), aplicada al pie de la letra (Decisión interna D-TR24); control de fatiga (§7, tablas 18 y 21).\\
AISC 360-22 & Rige la fatiga: apéndice 3, §3.3 y tabla A-3.1, casos 2.2, 5.8, 8.2 y 8.5 (Decisiones internas D-122 y D-CR18). Resistencias (LRFD), lado a lado: J2 soldaduras, J3 bulones, J4 elementos, F11 flexión de chapas y barras (Decisión interna D-98).\\
IRAM-IAS U 500-42 & Chapa F-24: $F_y=235$, $F_u=360$\,MPa (Decisión interna D-94).\\
Shigley (9.ª ed.) & Fuente secundaria: SAE 1045 laminado en caliente (Tabla A-20), rosca M12 (Tabla 8-1) y tuerca (Tabla A-31).\\\bottomrule
\end{tabularx}\end{center}

\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule ID & Criterio de cálculo (Decisiones internas D-TR23, D-TR24, D-TR25)\\\midrule
C-1 & El bulón ISO clase 10.9 se toma como parte roscada de AISC Tabla J3.2: $F_{nt}=0.75F_u$ y $F_{nv}=0.450F_u$ (rosca en el plano de corte).\\
C-2 & Una sujeción toma sola el empuje lateral de una rueda y toda la fuerza longitudinal de su riel en la misma combinación; en las verificaciones AISC todo el corte en un plano (el rozamiento ISO usa los 2 planos de la unión); todo el filete en una chapa.\\
C-3 & La altura de contacto barra--chapa $y_c$ recorre de 0 a 36\,mm y se toma la peor. La chapa empujada (A) gira en su base y la retienen los bulones; la otra (B) recibe la tracción de los bulones y su filete toma el par $T\,y_b$.\\
C-4 & La flexión lateral de la barra entre apoyos laterales (paso $s_l$) se acota con dos casos de viga de un tramo: apoyos simples (centro, sección llena) y empotrada (apoyo, sección neta). En las puntas de la media barra se suma el voladizo desde el borde de la tope-grapa extrema.\\
C-5 & Levantamiento de diseño: 2 veces el peso de la barra en un paso (Decisión interna D-42), con el $\nu$ del caso I, en todas las combinaciones. La pestaña empuja la barra hacia arriba """ + fm(E_PES / 1e3, 2) + r"""\,kN como máximo (memoria rueda--riel del carro), menos que ese valor.\\
C-6 & Fatiga por AISC, apéndice 3, con las fuerzas del caso I sin $\nu$: filete chapa--ala en categoría F (caso 8.2) y ala del HEB al pie del filete en categoría C (caso 5.8), los dos contra su umbral de vida indefinida; chapa y barra en los agujeros, en categoría D (caso 1.5) (Interpretación I-SB1). Control por ISO: filete de un solo lado que transmite carga, caso K4 de la tabla 18 (452, el más cercano), clase C, $\kappa=0$, con la resultante por unidad de largo sobre la garganta.\\
C-7 & $\mu=0.3$ de la tabla 12 (superficies simplemente preparadas, Fe 360 a Fe 510) se aplica a la cara laminada de la barra SAE 1045 y a la chapa F-24.\\\bottomrule
\end{tabularx}\end{center}

\section{Datos de entrada}
\begin{center}""" + ESQ + r"""\\[2pt]{\footnotesize Corte por un bulón (cotas en mm). $H$: empuje lateral de la rueda; $F_v$: levantamiento.}\end{center}

\subsection{Nomenclatura y datos}
\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}l X l >{\raggedright\arraybackslash}p{0.27\linewidth}@{}}\toprule Símbolo & Significado & Valor & Origen\\\midrule
$a$ & Lado de la barra □2¼″ & """ + fm(A_B, 2) + r"""\,mm & CAD (STEP 10.03)\\
$t_f$ & Espesor del ala del HEB 120 & 11\,mm & CAD (STEP 10.03)\\
$t^p$, $h^p$, $L^p$ & Espesor, alto y largo de la chapa & """ + f"{fm(T_P, 1)} / {fm(H_P, 0)} / {fm(L_P, 0)}" + r"""\,mm & Decisión interna D-TR24\\
$n_b$, $s_b$ & Bulones por sujeción y separación & """ + str(N_BU) + r""" / 40\,mm & Decisión interna D-TR27\\
$d$, $d_h$ & Diámetro del bulón y del agujero & 12 / 14\,mm & AISC Tabla J3.3M\\
$y_b$ & Altura del eje de los bulones sobre el ala & """ + fm(Y_B, 0) + r"""\,mm & Decisión interna D-TR24\\
$e_{min}$ & Distancia mínima del centro del agujero al borde & 18\,mm & AISC Tabla J3.4M\\
$w$, $L_w$ & Cateto y largo del filete por chapa (2 tramos de 95) & 6 / """ + fm(Lw, 0) + r"""\,mm & Decisión interna D-TR24\\
$s$, $s_l$ & Paso entre sujeciones y entre apoyos laterales & """ + fm(S, 0) + " / " + fm(S_LAT, 0) + r"""\,mm & D-TR26, D-TR48\\
$l_v$ & Voladizo de la barra en cada punta, desde el borde de la tope-grapa extrema & """ + fm(L_V, 0) + r"""\,mm & Decisión interna D-TR48\\
$F_y^p$, $F_u^p$ & Chapa F-24 & 235 / 360\,MPa & Norma (IRAM-IAS U 500-42)\\
$F_y^b$, $F_u^b$ & Barra SAE 1045 & 310 / 570\,MPa & Shigley Tabla A-20; Decisión interna D-TR55\\
$F_u^{bu}$, $R_{p0.2}$ & Rotura (mínimo) y límite elástico del bulón 10.9 & 1000 / 900\,MPa & Norma (ISO 5049-1 §6.3.1.3)\\
$A_s$ & Sección resistente de la rosca M12 & 84.3\,mm$^2$ & Norma (ISO 5049-1 tabla 14)\\
$\sigma_b$, $\sigma_p$ & Rango de tensión a fatiga del bulón y de la chapa & MPa & Cálculo\\
$F$, $M_a$ & Fuerza de apriete y par ($\sigma_F=0.7R_{p0.2}$) & 53.3\,kN / 126\,N\,m & Norma (ISO 5049-1 tabla 14)\\
$\mu$, $n$ & Rozamiento y planos de rozamiento & 0.3 / 2 & Norma (ISO 5049-1 tabla 12); C-7\\
$\nu_T$ & Seguridad al deslizamiento (I / II / III) & 1.4 / 1.25 / 1.1 & Norma (ISO 5049-1 tabla 13)\\
$l_g$ & Largo apretado: barra + 2 chapas + 2 arandelas & """ + fm(LG, 2) + r"""\,mm & CAD; Decisiones internas D-TR24 y D-TR55\\
$\varphi$ & Coeficiente de alargamiento para $l_g/d=""" + fm(LG / D, 2) + r"""$ & """ + fm(PHI_E, 3) + r""" & Norma (ISO 5049-1 tabla 15, interpolado)\\
$\nu_a$ & Coeficiente de la tracción adicional (I / II / III) & 1.5 / 1.33 / 1.2 & Norma (ISO 5049-1 §6.3.2)\\
$p$, $m$ & Paso de la rosca y altura de la tuerca gruesa M12 & 1.75 / 12\,mm & Shigley Tablas 8-1 y A-31\\
$F_{EXX}$ & Resistencia del electrodo E70 & 480\,MPa & Decisión interna D-94\\
$A_b$ & Área nominal de un bulón, $\pi d^2/4$ & """ + fm(AB, 1) + r"""\,mm$^2$ & AISC J3.7\\
$\phi$ & Factor de resistencia (bulones, soldadura, rotura) & 0.75 & AISC J3.7, J3.11, J2.4\\
$\nu$ & Factor de amplificación del caso (I 1.5; II 1.33; III 1,2) & -- & Norma (ISO 5049-1 §5.3); Modelo estructural\\
$\sigma_D$ & Tensión admisible a fatiga, K4, clase C, $\kappa=0$ & """ + fm(SIG_D, 1) + r"""\,MPa & Norma (ISO 5049-1 tabla 21); C-6\\
$H$ & Empuje lateral de una rueda sobre la barra, $\times\nu$ & kN & Modelo estructural (RISA)\\
$F_x$ & Fuerza longitudinal del riel, $|\sum V_X|$ de sus 2 ruedas, $\times\nu$ & kN & Modelo estructural (RISA)\\
$F_v$ & Levantamiento de diseño & kN & Decisión interna D-42; C-5\\
$V_b$, $V$, $T$ & Tirón vertical, corte total y tracción total de los bulones & kN & Demanda\\\bottomrule
\end{tabularx}\end{center}

\section{Resumen}
\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}X l l l c c@{}}\toprule Verificación & Combinación & Demanda & Capacidad & DCR & Estado\\\midrule
""" + "".join((r"\textbf{" + v + "}" if i == gob else v) + " & " + pos(G[k])[:16] + f", {G[k]['lc']} & ${dm}$ & ${cp}$ & " + fm(G[k][k], 2) + r" & \cumple\\" + "\n"
              for i, (v, k, dm, cp) in enumerate(VER)) + (r"\textbf{Largo del bulón, tuerca completa}" if gob == len(VER) else "Largo del bulón, tuerca completa") + r""" & -- & $l_{min}=""" + fm(L_bul, 1) + r"""\,\mathrm{mm}$ & $l=110\,\mathrm{mm}$ & """ + fm(U_BAR, 2) + r""" & \cumple\\\bottomrule\end{tabularx}\end{center}
Todas las verificaciones cumplen. El largo del bulón es un control de geometría y las filas ISO de fatiga son de control: no entran en la que gobierna. Gobierna la fila «""" + FILAS[gob][0] + r"""», con DCR """ + fm(FILAS[gob][1], 2) + r""". Las verificaciones ISO comparan fuerzas sin $\nu$ contra capacidades que ya contienen $\nu_T$ y $\nu_a$; las AISC comparan fuerzas $\times\nu$ contra $\phi R_n$.

\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}X ccccc@{}}\toprule Fila & Demanda $\times\nu$ & Sin $\nu$ & Factor & Uso sin factor & FS limpio\\\midrule
Rozamiento ISO & $""" + kN(g('u_roz')['V']) + "$ & $" + kN(g('u_roz')['Vs']) + r"""$ & $\nu_T=""" + fm(NU_T[g('u_roz')['caso']], 2) + "$ & " + fm(g('u_roz')['u_roz'] / NU_T[g('u_roz')['caso']], 2) + " & " + fm(NU_T[g('u_roz')['caso']] / g('u_roz')['u_roz'], 2) + r"""\\
""" + FILAS_PHI + r"""\bottomrule\end{tabularx}\end{center}
Geometría: el borde superior de la chapa queda """ + fm(y_pest - H_P, 1) + r"""\,mm por debajo de la pestaña de la rueda.

\section{Demanda}
Las fuerzas salen de los vínculos de rueda de RISA (M508 a M511), tal como las reporta el modelo, ya multiplicadas por $\nu$, para cada combinación de los casos I, II y III y para cada riel. Las combinaciones 69 a 93 son de vuelco (estabilidad) y no entran.
""",
paso('Giro del carro sobre las pestañas', al(r"H_g=\left(\left|F_x^- -F_{ob}\right|+\mu_t\,N^-\right)\frac{t}{b_e}", r"H_{g,max}=\boxed{" + kN(HG_MAX) + r"}\ \text{por eje, sin }\nu"),
     'Decisión interna D-CR58; Modelo estructural: ' + lcn(GG),
     'Los 2 motores y los frenos van en el riel $z=+750$. Lo que el riel $z=-750$ pide a lo largo ($F_x^-$) hace girar el carro, y lo paran las pestañas. Se descuenta la parte de oblicuidad $F_{ob}$, que RISA ya aplica como empuje lateral. En traslación se suma la resistencia a rodar ($\\mu_t=0.03$, ISO 5049-1 §3.2.5) de la carga $N^-$ de ese riel. $t=1.5$\\,m: trocha; $b_e=2.5$\\,m: entre ejes.'),
paso('Empuje lateral máximo', al(r"H=\max\left(|V_Z|;\,|V_Z+V_Z'|\right)+H_g", r"H=" + kN(GH['Hr']) + "+" + kN(GH['hg']), r"H=\boxed{" + kN(GH['H']) + "}"), 'Modelo estructural: ' + lcn(GH) + '; Decisión interna D-CR58',
     'Fuerza transversal de una rueda o de las dos ruedas de su eje ($V_Z+V_Z\'$), la mayor, más el giro sumado con el mismo signo (lado seguro). Valores con $\\nu$.'),
r"\begin{center}" + '\n' + f_dcl() + r"\end{center}{\footnotesize Cuerpo libre de la barra, en corte. Rojo: empuje de la pestaña de la rueda. Azul: lo que devuelven la chapa, los bulones y la arista apoyada.}" + '\n\n',
paso('Fuerza longitudinal máxima', al(r"F_x=\Big|\sum_{\text{riel}} V_{X,i}\Big|", r"F_x=\boxed{" + kN(GZ['Fx']) + "}"), 'Modelo estructural: ' + lcn(GZ),
     'Suma de las fuerzas en X de las 2 ruedas del mismo riel; la toma la barra.'),
paso('Levantamiento de diseño', al(r"F_v=\nu_I\,F_{D42}", r"F_v=1.5\cdot " + fm(F_D42 / 1e3, 2) + r"\,\mathrm{kN}", r"F_v=\boxed{" + kN(FV) + "}"),
     'Decisión interna D-42; C-5', 'Dos veces el peso de la barra en un paso, con el $\\nu$ del caso I.'),
paso('Arqueo de la barra bajo D-42 (informativo)', al(r"f=\frac{5\,q_b\,s^4}{384\,E\,I_b},\quad \sigma=\frac{q_b\,s^2}{8\,W_b}", r"f=\frac{5\cdot " + fm(Q_B, 4) + r"\cdot " + fm(S_FL, 0) + r"^4}{384\cdot 200\,000\cdot " + fm(A_B**4/12, 0) + r"}", r"f=\boxed{" + fm(FL_D42, 1) + r"\,\mathrm{mm}},\quad \sigma=\boxed{" + fm(SIG_D42, 1) + r"\,\mathrm{MPa}}"),
     'Decisión interna D-TR26, D-TR48', 'Paso $s=' + fm(S_FL, 0) + '\\,$mm entre sujeciones. Con D-42 la barra queda levantada con una carga neta igual a su peso entre dos sujeciones (tramo simplemente apoyado). Es elástico ($\\sigma \\ll F_y$); no hay límite normativo de flecha para esta carga. Con el mayor empuje de la pestaña (' + fm(E_PES / 1e3, 2) + f'\\,kN, combinación {LC_PES}, C-5) en el centro del paso, la barra sube ' + fm(FL_PES, 1) + '\\,mm como cota superior (tramo simplemente apoyado, sin contar la continuidad sobre la tope-grapa central) y su tensión es ' + fm(SIG_PES, 0) + '\\,MPa (elástico). ' + (f'La cota supera en {fm(FL_PES - H_TOPE, 1)}' if FL_PES > H_TOPE else f'La cota queda {fm(H_TOPE - FL_PES, 1)}') + '\\,mm ' + ('' if FL_PES > H_TOPE else 'por debajo d') + 'el alto de los topes laterales, ' + fm(H_TOPE, 1) + '\\,mm' + ('.' if FL_PES > H_TOPE else ': la barra no pasa por encima de los topes.')),
paso('Tirón vertical al volcar la barra', al(r"V_b=H\,\frac{a-y_c}{a/2}"), 'Equilibrio de la barra; C-3',
     '$H$ actúa a la altura $y_c$; la barra gira sobre su arista apoyada y los bulones la sostienen.',
     picto(r"\draw[fuerza fina](-50,57)--(-30,57);\draw[fuerza fina,draw=red](0,40)--(0,22);")),
paso('Corte total y tracción total de los bulones', al(r"V=\sqrt{(V_b+F_v)^2+F_x^2}", r"T=H\,\frac{y_c}{y_b}"), 'Equilibrio de la barra y de la chapa A; C-2, C-3',
     'La chapa A gira en su base; los bulones la retienen a $y_b$. Cada bulón toma un tercio ($1/n_b$).',
     picto(r"\draw[fuerza fina](-60,36)--(-41.3,36);\draw[fuerza fina,draw=red](44,18)--(64,18);")),
r"""
\section{Verificaciones}
Cada verificación se hace combinación por combinación con las fuerzas de esa combinación; se muestra la que gobierna.
""",
chequeo('Rozamiento con apriete (ISO §6.3.2)', lcn(g('u_roz')) + ', caso ' + g('u_roz')['caso'], r"$V/\nu=" + kN(g('u_roz')['Vs']) + "$", r"$T_a=" + kN(TA[g('u_roz')['caso']]) + "$", g('u_roz')['u_roz']),
paso('Pretensado de cada bulón', al(r"F=0.7\,R_{p0.2}\,A_s=0.7\cdot 900\cdot 84.3", r"F=\boxed{" + kN(F_PRE) + r"}\quad M_a=126\,\mathrm{N\,m}"),
     'ISO 5049-1 §6.3.1.3 y tabla 14',
     'Tuerca clase 10 y arandelas templadas, sin arandela elástica (ISO 5049-1 §6.3.1.2). El pretensado es el de ISO 5049-1 t.14 (53,3\\,kN), menor que el mínimo de AISC 360-22 t.J3.1M (72\\,kN): la unión se califica por ISO y AISC se usa solo para resistencias.'),
paso('Corte a transmitir sin $\\nu$', al(r"\frac{V}{\nu}=\frac{" + kN(g('u_roz')['V']) + "}{" + fm(g('u_roz')['nu'], 2) + r"}=\boxed{" + kN(g('u_roz')['Vs']) + "}"),
     'Decisión interna D-65', 'La ISO compara cargas sin $\\nu$ contra $T_a$, que ya contiene $\\nu_T$.'),
paso('Fuerza transmisible por rozamiento', al(r"T_a=n_b\,\frac{(F-N_a)\,\mu\,n}{\nu_T}",
     r"T_a=" + str(N_BU) + r"\cdot\frac{(" + fm(F_PRE / 1e3, 1) + "-" + fm(NA[g('u_roz')['caso']] / 1e3, 2) + r")\cdot 0.3\cdot 2}{" + fm(NU_T[g('u_roz')['caso']], 2) + "}",
     r"T_a=\boxed{" + kN(TA[g('u_roz')['caso']]) + "}", r"DCR=" + fm(g('u_roz')['u_roz'], 2)),
     'ISO 5049-1 §6.3.2, tablas 12 a 15; Decisión interna D-TR24',
     'Se descuenta la tracción adicional admisible $N_a$ (siguiente verificación), como lo escribe la norma.'),
chequeo('Tracción adicional de un bulón (ISO §6.3.2)', lcn(g('u_na')) + ', caso ' + g('u_na')['caso'], r"$N_0=" + kN(g('u_na')['N0']) + "$", r"$N_a=" + kN(NA[g('u_na')['caso']]) + "$", g('u_na')['u_na']),
paso('Tracción de un bulón sin $\\nu$', al(r"N_0=\frac{T}{n_b\,\nu}=\boxed{" + kN(g('u_na')['N0']) + "}"), 'C-3'),
paso('Tracción adicional admisible', al(r"N_a=\frac{0.12\,R_{p0.2}\,A_s}{\nu_a\,\varphi}",
     r"N_a=\frac{0.12\cdot 900\cdot 84.3}{" + fm(NU_A[g('u_na')['caso']], 2) + r"\cdot" + fm(PHI_E, 3) + "}",
     r"N_a=\boxed{" + kN(NA[g('u_na')['caso']]) + "}", r"DCR=\frac{N_0}{N_a}=" + fm(g('u_na')['u_na'], 2)),
     'ISO 5049-1 §6.3.2 y tabla 15', 'La fórmula reproduce la tabla 16 (M16, $l_g$ 100: 46.5\\,kN).'),
chequeo('Corte de los bulones (AISC)', lcn(g('u_v')), r"$V=" + kN(g('u_v')['V']) + "$", r"$\phi R_n=" + kN(N_BU * PHI * FNV * AB) + "$", g('u_v')['u_v']),
paso('Resistencia al corte', al(r"F_{nv}=0.450\,F_u^{bu}=" + fm(FNV, 0) + r"\,\mathrm{MPa}", r"\phi R_n=n_b\,\phi\,F_{nv}A_b=" + str(N_BU) + r"\cdot 0.75\cdot" + fm(FNV, 0) + r"\cdot" + fm(AB, 1),
     r"\phi R_n=\boxed{" + kN(N_BU * PHI * FNV * AB) + "}", r"DCR=" + fm(g('u_v')['u_v'], 2)), 'AISC 360-22 J3.7, ec. J3-1, Tabla J3.2; C-1'),
chequeo('Tracción con corte de un bulón (AISC)', lcn(g('u_t')), r"$T/n_b=" + kN(g('u_t')['T'] / N_BU) + "$", r"$\phi R_n=" + kN(PHI * g('u_t')['fnt'] * AB) + "$", g('u_t')['u_t']),
paso('Tensión de tracción modificada por el corte', al(r"F'_{nt}=1.3F_{nt}-\frac{F_{nt}}{\phi F_{nv}}\,\frac{V}{n_b A_b}\le F_{nt}",
     r"F'_{nt}=1.3\cdot" + fm(FNT, 0) + r"-\frac{" + fm(FNT, 0) + r"}{0.75\cdot" + fm(FNV, 0) + r"}\cdot\frac{" + fm(g('u_t')['V'], 0) + "}{" + str(N_BU) + "\\cdot" + fm(AB, 1) + "}",
     r"F'_{nt}=\boxed{" + fm(g('u_t')['fnt'], 0) + r"\,\mathrm{MPa}}"), 'AISC 360-22 J3.7, ec. J3-3a'),
paso('Resistencia a tracción', al(r"\phi R_n=\phi\,F'_{nt}A_b=0.75\cdot" + fm(g('u_t')['fnt'], 0) + r"\cdot" + fm(AB, 1) + r"=\boxed{" + kN(PHI * g('u_t')['fnt'] * AB) + "}",
     r"DCR=" + fm(g('u_t')['u_t'], 2)), 'AISC 360-22 J3.7, ec. J3-2'),
chequeo('Largo del bulón, tuerca completa', 'geometría', r"$l_{min}=" + fm(L_bul, 1) + r"\,\mathrm{mm}$", r"$l=110\,\mathrm{mm}$", U_BAR),
paso('Largo mínimo del bulón', al(r"l_{min}=l_g+m+2\,p", r"l_{min}=" + fm(LG, 2) + "+" + fm(M_T, 0) + r"+2\cdot" + fm(P_R, 2) + r"=\boxed{" + fm(L_bul, 1) + r"\,\mathrm{mm}}\le l=110\,\mathrm{mm}"),
     'Decisión interna D-TR50', 'La rosca no se calcula: la tuerca clase 10 de norma de producto desarrolla al bulón 10.9 si queda roscada en toda su altura. Se controla que el bulón alcance, con 2 filetes afuera.'),
chequeo('Aplastamiento y desgarro en la chapa', lcn(g('u_cp')), r"$V/n_b=" + kN(g('u_cp')['V'] / N_BU) + "$", r"$\phi R_n=" + kN(PHI * rn(T_P, FU_P)) + "$", g('u_cp')['u_cp']),
paso('Distancia libre al borde', al(r"l_c=e_{min}-\frac{d_h}{2}=18-\frac{14}{2}=\boxed{" + fm(lc_, 1) + r"\,\mathrm{mm}}"),
     'AISC 360-22 J3.11', 'Borde superior de la chapa y borde inferior de la barra, los dos a 18\\,mm.'),
paso('Resistencia de la chapa en un agujero', al(r"R_n=\min(1.2\,l_c\,t^p F_u^p;\;2.4\,d\,t^p F_u^p)",
     r"\phi R_n=0.75\,R_n=\boxed{" + kN(PHI * rn(T_P, FU_P)) + "}", r"DCR=" + fm(g('u_cp')['u_cp'], 2)),
     'AISC 360-22 J3.11, ec. J3-6a y J3-6c', 'Se toma la distancia de 11\\,mm aunque la resultante no apunte al borde (lado seguro).'),
chequeo('Aplastamiento y desgarro en la barra', lcn(g('u_cb')), r"$V/n_b=" + kN(g('u_cb')['V'] / N_BU) + "$", r"$\phi R_n=" + kN(PHI * rn(A_B, FU_B)) + "$", g('u_cb')['u_cb']),
paso('Resistencia de la barra en un agujero', al(r"\phi R_n=0.75\min(1.2\,l_c\,a\,F_u^b;\;2.4\,d\,a\,F_u^b)=\boxed{" + kN(PHI * rn(A_B, FU_B)) + "}", r"DCR=" + fm(g('u_cb')['u_cb'], 2)),
     'AISC 360-22 J3.11; Decisión interna D-TR55'),
chequeo('Flexión de la chapa', lcn(g('u_fp')), r"$M=" + fm(g('u_fp')['M_p'] / 1e6, 3) + r"\,\mathrm{kN\,m}$", r"$\phi M_n=" + fm(0.9 * FY_P * Z_n / 1e6, 3) + r"\,\mathrm{kN\,m}$", g('u_fp')['u_fp']),
paso('Momento máximo', al(r"M_A=H\max\Big(y_c-y_b;\ \frac{y_c\,(y_b-y_c)}{y_b}\Big),\quad M_B=T\,y_b", r"M=\max(M_A;M_B)=\boxed{" + fm(g('u_fp')['M_p'] / 1e6, 3) + r"\,\mathrm{kN\,m}}"), 'C-3'),
paso('Resistencia a flexión, sección neta', al(r"\phi M_n=0.90\,F_y^p\,\frac{(L^p-n_b d_h)\,(t^p)^2}{4}", r"\phi M_n=\boxed{" + fm(0.9 * FY_P * Z_n / 1e6, 3) + r"\,\mathrm{kN\,m}}", r"DCR=" + fm(g('u_fp')['u_fp'], 2)),
     'AISC 360-22 F11, ec. F11-1'),
chequeo('Corte de la chapa en la base', lcn(g('u_vp')), r"$" + kN(max(g('u_vp')['H'], g('u_vp')['T'])) + "$", r"$\phi R_n=" + kN(0.6 * FY_P * L_P * T_P) + "$", g('u_vp')['u_vp']),
paso('Fluencia por corte', al(r"\phi R_n=1.00\cdot 0.60\,F_y^p\,L^p t^p=\boxed{" + kN(0.6 * FY_P * L_P * T_P) + "}", r"DCR=" + fm(g('u_vp')['u_vp'], 2)), 'AISC 360-22 J4.2, ec. J4-3'),
chequeo('Filete chapa--ala', lcn(g('u_w')) + ', chapa ' + g('u_w')['ch'], r"$f_w=" + fm(g('u_w')['fw'], 0) + r"\,\mathrm{N/mm}$", r"$\phi r_n=" + fm(rw, 0) + r"\,\mathrm{N/mm}$", g('u_w')['u_w']),
paso('Cateto y tramos', al(r"w=6\ge 5\,\mathrm{mm}\ \ (\text{espesor menor }11\,\mathrm{mm})", r"L_{tramo}=95\ge\max(4w;\,38)=38\,\mathrm{mm}"),
     'AISC 360-22 Tabla J2.4 y J2.2b(e)', 'Filete exterior en 2 tramos de 95, a cada lado del grupo de bulones.'),
paso('Fuerza por unidad de largo', al(r"f_{w,A}=\frac{\sqrt{H^2+(V_b+F_v)^2+F_x^2}}{L_w},\quad f_{w,B}=\frac{\sqrt{(T\,y_b/t^p+V_b+F_v)^2+T^2+F_x^2}}{L_w}",
     r"f_w=\max(f_{w,A};f_{w,B})=\boxed{" + fm(g('u_w')['fw'], 0) + r"\,\mathrm{N/mm}}"), 'C-2, C-3', 'Toda la fuerza en el filete de una chapa; en la chapa B el par $T\\,y_b$ se toma como una fuerza $T\\,y_b/t^p$ en el filete.'),
paso('Resistencia del metal de aporte y del metal base', al(r"\phi r_n=0.75\cdot 0.60\cdot 480\cdot 0.707\cdot 6=\boxed{" + fm(rw, 0) + r"\,\mathrm{N/mm}}",
     r"\phi r_{n,base}=0.75\cdot 0.60\cdot 360\cdot 6=" + fm(rbm, 0) + r"\,\mathrm{N/mm}", r"DCR=" + fm(g('u_w')['u_w'], 2) + r"\quad DCR_{base}=" + fm(g('u_bm')['u_bm'], 2)),
     'AISC 360-22 J2.4, ec. J2-4; J4.2, ec. J4-4; Tabla J2.5'),
chequeo('Flexión local del ala del HEB', lcn(g('u_ala')), r"$m=" + fm((g('u_ala')['M_B'] + g('u_ala')['Vv'] * E_ALA) / L_P, 0) + r"\,\mathrm{N\,mm/mm}$", r"$\phi m_n=" + fm(m_ala, 0) + r"\,\mathrm{N\,mm/mm}$", g('u_ala')['u_ala']),
paso('Momento por unidad de largo en el ala', al(r"m=\frac{M_B+(V_b+F_v)\,e_a}{L^p}=\frac{T\,y_b+(V_b+F_v)\,e_a}{L^p}", r"e_a=\frac{a}{2}+\frac{t^p}{2}-\frac{t_w}{2}=" + fm(E_ALA, 1) + r"\,\mathrm{mm}", r"m=\boxed{" + fm((g('u_ala')['M_B'] + g('u_ala')['Vv'] * E_ALA) / L_P, 0) + r"\,\mathrm{N\,mm/mm}}"),
     'C-3; CAD ($t_w$ 6,5)', 'El par de la base de la chapa B y el levantamiento de la chapa, con brazo hasta la cara del alma, pasan al ala en el largo de la chapa, sin reparto más allá de sus extremos (lado seguro).'),
paso('Resistencia del ala por unidad de largo', al(r"\phi m_n=0.90\,F_y^p\,\frac{t_f^2}{4}=0.90\cdot 235\cdot\frac{11^2}{4}=\boxed{" + fm(m_ala, 0) + r"\,\mathrm{N\,mm/mm}}",
     r"DCR=" + fm(g('u_ala')['u_ala'], 2)), 'AISC 360-22 F11, ec. F11-1 (franja de ala de ancho unitario)'),
chequeo('Fatiga del filete chapa--ala (AISC ap. 3, cat. F)', lcn(g('u_fA')), r"$\tau_f=" + fm(g('u_fA')['sw'], 1) + r"\,\mathrm{MPa}$", r"$F_{SR}\ge" + fm(F_TH_F, 0) + r"\,\mathrm{MPa}$", g('u_fA')['u_fA']),
paso('Rango de tensión en la garganta, caso I sin $\\nu$', al(r"\tau_f=\frac{f_w/\nu}{0.707\,w}=\frac{" + fm(g('u_fA')['fw'], 0) + "/1.5}{0.707\\cdot 6}=\\boxed{" + fm(g('u_fA')['sw'], 1) + r"\,\mathrm{MPa}}\le" + fm(F_TH_F, 0) + r"\,\mathrm{MPa}"),
     'AISC 360-22 ap. 3 §3.3(b), ec. A-3-2M, y t.A-3.1 caso 8.2; C-6', 'Rango de 0 al máximo en cada pasada. Se toma la resultante sobre la garganta como corte (lado seguro). El menor rango admisible de la categoría F es 55\\,MPa, sin contar ciclos.'),
chequeo('Fatiga del ala del HEB (AISC ap. 3, cat. C)', lcn(g('u_faA')), r"$\sigma_f=" + fm(g('u_faA')['sa'], 1) + r"\,\mathrm{MPa}$", r"$F_{TH}=" + fm(F_TH_C, 0) + r"\,\mathrm{MPa}$", g('u_faA')['u_faA']),
paso('Rango de tensión del ala al pie del filete, caso I sin $\\nu$', al(r"\sigma_f=\frac{6\,(M_B+V_b\,e_a)}{\nu\,L^p\,t_f^2}=\boxed{" + fm(g('u_faA')['sa'], 1) + r"\,\mathrm{MPa}}\le F_{TH}=" + fm(F_TH_C, 0) + r"\,\mathrm{MPa}"),
     'AISC 360-22 ap. 3 §3.3(a) y t.A-3.1 caso 5.8, categoría C; C-6', 'Metal base del ala al pie de un filete transversal. Por debajo del umbral la vida es indefinida. Los valores se desarrollan en el control por ISO, que sigue.'),
chequeo('Fatiga del bulón (AISC ap. 3, cat. G)', lcn(g('u_fbA')), r"$\sigma_b=" + fm(g('u_fbA')['sb'], 1) + r"\,\mathrm{MPa}$", r"$F_{TH}=" + fm(F_TH_G, 0) + r"\,\mathrm{MPa}$", g('u_fbA')['u_fbA']),
paso('Rango de tracción de un bulón, caso I sin $\\nu$', al(r"\sigma_b=\frac{T}{\nu\,n_b\,A_s}=\frac{" + fm(g('u_fbA')['N0'] / 1e3, 2) + r"\cdot10^3}{" + fm(AS12, 1) + r"}=\boxed{" + fm(g('u_fbA')['sb'], 1) + r"\,\mathrm{MPa}}", r"\sigma_b\le F_{TH}=" + fm(F_TH_G, 0) + r"\,\mathrm{MPa}"),
     'AISC 360-22 ap. 3 §3.4(b), ec. A-3-1M, y t.A-3.1 caso 8.5', 'El apriete (53.3\\,kN) es menor que el de la tabla J3.1M: la norma manda asignar al bulón toda la tracción variable, sin contar el alivio del apriete.'),
chequeo('Fatiga de la chapa (AISC ap. 3, cat. D)', lcn(g('u_fpA')), r"$\sigma_p=" + fm(g('u_fpA')['sp'], 1) + r"\,\mathrm{MPa}$", r"$F_{TH}=" + fm(F_TH_D, 0) + r"\,\mathrm{MPa}$", g('u_fpA')['u_fpA']),
paso('Rango de flexión en la sección neta, caso I sin $\\nu$', al(r"\sigma_p=\frac{6\,M}{\nu\,(L^p-n_b d_h)\,(t^p)^2}=\boxed{" + fm(g('u_fpA')['sp'], 1) + r"\,\mathrm{MPa}}", r"\sigma_p\le F_{TH}=" + fm(F_TH_D, 0) + r"\,\mathrm{MPa}"),
     'AISC 360-22 ap. 3 §3.4(a) y t.A-3.1 caso 1.5', 'Material conectado, en la línea de agujeros, con el momento máximo de la chapa (lado seguro). El apriete no llega al de la tabla J3.1M, así que el agujero se toma como abierto: categoría D.'),
chequeo('Fatiga de la barra en los agujeros (AISC ap. 3, cat. D)', 'casos I, las dos direcciones', r"$\sigma_r=" + fm(S_RG, 1) + r"\,\mathrm{MPa}$", r"$F_{SR}=" + fm(F_SR_D, 1) + r"\,\mathrm{MPa}$", U_FB),
r"\begin{center}" + '\n' + f_barra() + "\\\\[2pt]{\\footnotesize Sección de la barra en un agujero (mm). En rojo, los bordes con el mayor rango de tensión.}\\end{center}\n",
paso('Rango de la fuerza lateral', al(r"\Delta H=H^{+}+H^{-}=" + fm(H_RG[1] / 1e3, 2) + "+" + fm(H_RG[2] / 1e3, 2) + r"=\boxed{" + kN(H_RG[0], 2) + "}"),
     'Modelo estructural', 'Mayor fuerza lateral de una rueda hacia cada lado, con $\\nu=1.5$ y el giro del carro sumado en los dos sentidos. Se suponen alternadas en cada pasada (lado seguro).'),
paso('Rango de tensión en la sección neta de la barra', al(r"\sigma_r=\frac{1}{\nu}\,\frac{4\,\Delta H\,s_l/27}{(a-d_h)\,a^2/6}=\boxed{" + fm(S_RG, 1) + r"\,\mathrm{MPa}}"),
     'C-4', 'Extremos empotrados, con la rueda a $s_l/3$.'),
paso('Rango admisible', al(r"F_{SR}=6900\left(\frac{2.2}{n_{SR}}\right)^{0.333}=6900\left(\frac{2.2}{2.4\cdot10^{6}}\right)^{0.333}=\boxed{" + fm(F_SR_D, 1) + r"\,\mathrm{MPa}}\ge F_{TH}=48\,\mathrm{MPa}"),
     'AISC 360-22 ap. 3, ec. A-3-1M y t.A-3.1 caso 1.5; Decisión interna D-125', 'Vida de $1.2\\cdot10^6$ pasadas con dos ruedas cada una. Agujeros con bulón sin pretensado estructural: categoría D.'),
chequeo('Fatiga del filete chapa--ala (ISO §7, control)', lcn(g('u_fat')), r"$\sigma=" + fm(g('u_fat')['sw'], 1) + r"\,\mathrm{MPa}$", r"$\sigma_D=" + fm(SIG_D, 1) + r"\,\mathrm{MPa}$", g('u_fat')['u_fat']),
paso('Tensión en la garganta con las cargas del caso I sin $\\nu$', al(r"\sigma=\frac{f_w/\nu}{0.707\,w}=\frac{" + fm(g('u_fat')['fw'], 0) + "/1.5}{0.707\\cdot 6}=\\boxed{" + fm(g('u_fat')['sw'], 1) + r"\,\mathrm{MPa}}"),
     'ISO 5049-1 §7; C-6', 'Se toma toda la fuerza como variable en cada pasada ($\\kappa=0$) y la resultante sobre la garganta (lado seguro).'),
paso('Tensión admisible', al(r"\sigma_D(K4,\ \text{clase C},\ \kappa=0)=\boxed{" + fm(SIG_D, 1) + r"\,\mathrm{MPa}}", r"DCR=" + fm(g('u_fat')['u_fat'], 2)),
     'ISO 5049-1 tabla 21 (curva leída en la memoria de fatiga de barras); C-6'),
chequeo('Fatiga del ala del HEB por flexión local (ISO §7, control)', lcn(g('u_fa')), r"$\sigma=" + fm(g('u_fa')['sa'], 1) + r"\,\mathrm{MPa}$", r"$\sigma_D=" + fm(SIG_D3, 1) + r"\,\mathrm{MPa}$", g('u_fa')['u_fa']),
paso('Tensión de flexión del ala al pie del filete, caso I sin $\\nu$', al(r"\sigma=\frac{6\,(M_B+V_b\,e_a)}{\nu\,L^p\,t_f^2}=\frac{6\cdot(" + fm(g('u_fa')['M_B'], 0) + "+" + fm(g('u_fa')['Vb'], 0) + r"\cdot" + fm(E_ALA, 1) + r")}{" + fm(g('u_fa')['nu'], 2) + r"\cdot" + fm(L_P, 0) + r"\cdot 11^2}=\boxed{" + fm(g('u_fa')['sa'], 1) + r"\,\mathrm{MPa}}"),
     'ISO 5049-1 §7; Decisión interna D-TR29', 'Momento de la chapa sobre el ala por unidad de largo, sin reparto más allá de sus extremos. La carga D-42 es una reserva de diseño, no se repite con cada pasada: queda fuera del rango ($\\kappa=0$).'),
paso('Tensión admisible', al(r"\sigma_D(K3,\ \text{clase C},\ \kappa=0)=\boxed{" + fm(SIG_D3, 1) + r"\,\mathrm{MPa}}", r"DCR=" + fm(g('u_fa')['u_fa'], 2)),
     'ISO 5049-1 tabla 18, detalle 331 (pieza continua con filete perpendicular a la tensión), grupo K3; tabla 21; Decisión interna D-TR29'),
chequeo('Flexión lateral de la barra', lcn(g('u_bb')), r"$\sigma=" + fm(g('u_bb')['sig'], 0) + r"\,\mathrm{MPa}$", r"$\phi F_y=" + fm(0.9 * FY_B, 0) + r"\,\mathrm{MPa}$", g('u_bb')['u_bb']),
paso('Momentos acotados', al(r"M_c=\frac{H\,s_l}{4}=" + fm(g('u_bb')['M_c'] / 1e6, 2) + r"\,\mathrm{kN\,m}", r"M_a=\frac{4\,H\,s_l}{27}=" + fm(g('u_bb')['M_a'] / 1e6, 2) + r"\,\mathrm{kN\,m}", r"M_v=H\,l_v=" + fm(g('u_bb')['M_v'] / 1e6, 2) + r"\,\mathrm{kN\,m}"),
     'C-4', '$M_c$: rueda en el centro del tramo, apoyos simples. $M_a$: rueda a $s_l/3$, extremos empotrados (mayor momento de apoyo, en el agujero). $M_v$: rueda en la punta de la media barra, voladizo $l_v$ desde el borde de la tope-grapa extrema (sección llena).'),
paso('Tensión máxima', al(r"\sigma=\max\Big(\frac{M_c}{a^3/6};\ \frac{M_a}{(a-d_h)\,a^2/6};\ \frac{M_v}{a^3/6}\Big)=\boxed{" + fm(g('u_bb')['sig'], 0) + r"\,\mathrm{MPa}}",
     r"DCR=\frac{\sigma}{0.90\,F_y^b}=" + fm(g('u_bb')['u_bb'], 2)), 'AISC 360-22 F11 (límite elástico, lado seguro); Shigley Tabla A-20', 'Mayor tensión de flexión de los tres casos, contra el límite elástico de la barra.'),
r"\begin{center}" + '\n' + f_diag(g('u_bb')) + r"\end{center}" + '\n' + r"\begin{center}" + '\n' + es.elemento(g('u_bb')['sig'], 0.) + r"\end{center}{\footnotesize Corte y momento de la barra entre dos apoyos laterales, caso de apoyos simples, con el empuje $H$ en el centro.}" + '\n',
"\n" + SEC_FAT + PLANO + r"""
\section{Alternativas evaluadas}\label{sec:alt}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule Alternativa & Motivo & Estado\\\midrule
1 M12 10.9 pretensado & ISO 5049-1 §6.3.2 con $N_a$ admisible: $T_a=""" + kN(TA[G['u_roz']['caso']] / N_BU) + r"""$ contra $V/\nu=""" + kN(G['u_roz']['Vs']) + r"""$, DCR """ + fm(G['u_roz']['u_roz'] * N_BU, 2) + r""". & \nocumple\\
2 M12 10.9 pretensados & ISO 5049-1 §6.3.2 con el giro de traslación sumado: DCR """ + fm(G['u_roz']['u_roz'] * N_BU / 2, 2) + r""". & \nocumple\\
1 M12 8.8 sin pretensar & El bulón tracciona en cada pasada: ISO 5049-1 §6.2.2 no admite bulones sin ajuste en uniones con fatiga, y AISC 360-22 J3.2 pide pretensado. & \nocumple\\
Topes ⅝″ + grapa M12 8.8 entre topes & Mismo motivo (ISO §6.2.2); además la grapa flanquea la barra y recibe el empuje igual que la tope-grapa. & \nocumple\\
Bulón ajustado (ISO §6.2.1) & Agujero taladrado y escariado H11/k6 en la barra y las chapas: el taller no hace mecanizado fino (restricción del subproyecto). & No adoptada\\\bottomrule
\end{tabularx}\end{center}

\section{Supuestos y pendientes}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item Sin supuestos abiertos de datos.
\item Interpretación I-SB1, a confirmar: la tabla A-3.1 del AISC no trae una chapa de apriete soldada al ala con filete de un solo lado. Se asigna el caso 8.2 (corte en la garganta de un filete, categoría F) al filete y el caso 5.8 (metal base al pie de un filete transversal, categoría C) al ala del HEB. El caso 5.7 (raíz) no se usa porque es para un par de filetes con la chapa traccionada; aquí el filete es uno solo y la raíz queda cubierta por el caso 8.2, con toda la fuerza en la garganta. La chapa y la barra, en los agujeros, van al caso 1.5 como agujeros abiertos (categoría D), porque los M12 no llegan al pretensado de la tabla J3.1M.
\end{itemize}
"""]

fc.CAB = fc.CAB + "\\usepackage{shigley-tikz}\n" + es.MACRO
vals = dict(titulo='Sujeción de la barra del carro al HEB', subtitulo='Scrapper · tope-grapa: chapas ½″ y 3 bulones M12 10.9 pretensados',
            titulo_corto='Sujeción barra del carro', rev='2', fecha='30 de diciembre de 2026', clave='')
RJ = r"\draw[draw=red,very thick]"
PIC = {'Rozamiento': RJ + "(-28.6,2)--(-28.6,34);" + RJ + "(28.6,2)--(28.6,34);", 'Tracción adicional': RJ + "(-44,18)--(44,18);", 'Corte de los bulones': RJ + "(28.6,10)--(28.6,26);" + r"\draw[fuerza fina,draw=red](34,34)--(34,22);",
       'Tracción con corte': RJ + "(-44,18)--(44,18);" + r"\draw[fuerza fina,draw=red](44,18)--(62,18);", 'Largo del bulón': RJ + "(44,11) rectangle (54,25);", 'Aplastamiento y desgarro en la chapa': RJ + "(-41.3,11) rectangle (-28.6,25);",
       'Aplastamiento y desgarro en la barra': RJ + "(-28.6,11) rectangle (28.6,25);", 'Flexión de la chapa': RJ + "(28.6,0) rectangle (41.3,36);", 'Corte de la chapa': RJ + "(28.6,0)--(41.3,0);",
       'Filete': r"\fill[red](41.3,0)--(47.3,0)--(41.3,6)--cycle;\fill[red](-41.3,0)--(-47.3,0)--(-41.3,6)--cycle;", 'Flexión local': RJ + "(-45,-6) rectangle (45,0);",
       'Fatiga del filete': r"\fill[red](41.3,0)--(47.3,0)--(41.3,6)--cycle;", 'Fatiga del bulón': RJ + "(-44,18)--(44,18);" + r"\draw[fuerza fina,draw=red](44,18)--(62,18);", 'Fatiga de la chapa': RJ + "(28.6,11) rectangle (41.3,25);", 'Fatiga del ala': RJ + "(30,-6) rectangle (45,0);"}
EXP = {'Tracción de un bulón sin': r'La tracción total se reparte entre los 3 bulones y se divide por $\nu$: la ISO compara fuerzas sin mayorar.', 'Resistencia al corte': 'Corte que resisten los 3 bulones en un plano, con la rosca dentro del plano de corte.',
       'Tensión de tracción modificada': 'El corte que actúa a la vez reduce la tracción que el bulón puede tomar.', 'Resistencia a tracción': 'Tracción que resiste un bulón con esa tensión reducida.',
       'Resistencia de la barra en un agujero': 'Misma cuenta que en la chapa, con el espesor y el acero de la barra.', 'Momento máximo': 'Mayor momento de las dos chapas: la A flexiona entre su base y los bulones; la B, en su base.',
       'Resistencia a flexión, sección neta': 'Momento plástico de la chapa, descontando los 3 agujeros.', 'Fluencia por corte': 'La base de la chapa toma el empuje o la tracción de los bulones, el mayor.',
       'Resistencia del metal de aporte': 'Lo que resiste un milímetro de filete: en la garganta y en la chapa junto al cordón.', 'Resistencia del ala por unidad': 'Momento plástico de un milímetro de ala.',
       'Tensión admisible': 'Valor de la tabla para el detalle, la clase y la relación de tensiones del caso.'}
def completar(t):
    """Cada verificación lleva su dibujo (en rojo, la parte que se verifica) y cada paso dice qué calcula."""
    import re; from control_memoria import args
    out, i, fig, salta = [], 0, None, False
    for m in re.finditer(r'\\(chequeo|paso)(?![a-zA-Z])', t):
        if m.start() < i: continue
        if m.group(1) == 'chequeo': tit = args(t, m.end(), 1)[0][0]; fig = next((picto(v) for k, v in PIC.items() if tit.startswith(k)), None); salta = tit.startswith('Fatiga del ala del HEB por'); continue
        a, j = args(t, m.end(), 4)
        if not a[1].strip(): a[1] = next(v for k, v in EXP.items() if a[0].startswith(k))
        out.append(t[i:m.start()]); i = j
        f = None if salta else fig; salta = False; fig = fig if f is None else None
        out.append((r'\pasofig' if f else r'\paso') + ''.join('{' + x + '}' for x in a) + ('{' + f + '}' if f else ''))
    return ''.join(out) + t[i:]
rc, err, ovf = documento(HERE, 'memoria-sujecion-barra-carro', vals, porta, completar("".join(tx)))
print('pdflatex', rc, err[:3], 'overfull', ovf)
print('AVISOS', es.AVISOS)
sys.exit(subprocess.run([sys.executable, str(SK / 'control_memoria.py'), str(HERE / 'memoria-sujecion-barra-carro.tex')]).returncode)
