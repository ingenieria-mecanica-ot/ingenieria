"""Nudo superior tipo B (bajo el riel HEB 120): verificación de resistencia, V19.

Recorre los 16 nudos B de RISA (Y = 2200, |Z| = 750, |X| = 2113, 4163, 6213, 8263),
las 14 corridas y las combinaciones LC 8-68 (casos I, II, III con nu incluido).
Criterio de cargas (criterios de uniones Rev. 0, I-1): CIRSOC con la combinación
tal cual contra phi*Rn; ISO 5049-1 con la combinación / nu contra el admisible.

Salida: resultados.json (máximo de cada verificación con su estado gobernante y
los valores intermedios) para calc.py, que arma la memoria.
"""
import json, math, pickle, numpy as np
from cargas_nudo import nodes, mem, runs, members_at, action

# ------------------------------------------------------------ datos (mm, MPa)
E, Fy, Fu = 200000.0, 235.0, 370.0          # F-24 (Fu: SUPUESTO S-B2)
FEXX = 480.0                                 # E70 (S-12 de la Rev. 6)
HEB = dict(h=120.0, b=120.0, tw=6.5, tf=11.0, r=12.0)   # medido en el STEP
HEB['k'] = HEB['tf'] + HEB['r']; HEB['dw'] = HEB['h'] - 2 * HEB['k']
t_pl = 6.35                                   # G8, G4, G5, R-AL, R-ALA (¼″), STEP
G8 = dict(L=186.33, H=144.47)                 # STEP
COL = dict(b=50.0, t=4.8)                     # columna 50×50×4,8 (STEP)
TS = dict(b=80.0, t=6.35)                     # transversal 80×80×6,35
PR = dict(b=80.0, t=6.35, Lov=80.0, theta=43.6)   # Pratt ranurada sobre G8: solape 80 (Rev. 7, STEP)
h_w = 4.5                                     # filete G8-ala y R-AL (SUPUESTO S-B1)
a_w = 0.707 * h_w
y_ala = 60.0                                  # eje del HEB a la cara inferior del ala inferior
x_G8 = COL['b'] / 2 + G8['L'] / 2             # nudo -> centro del cordón de G8, sobre el eje del HEB
Lfree_G8 = 77.0                               # extremo del tubo al ala, sobre el eje de la diagonal (STEP)
K_G8 = 1.2                                    # criterio conservador (I-B2)
RAL = dict(b=54.75, h=94.0)                   # rigidizador R-AL (STEP)
G5 = dict(N=90.0, Lov=64.0, bw=111.0)         # G5 sobre la cara lateral de la TS; solape y Whitmore de la cruz de techo (Rev. 7)
G4 = dict(N=56.0, Lov=33.0, bw=88.0)          # G4 bajo la TS (56 mm bajo el tubo); cruz vertical (Rev. 7)
CASE = {}
for lc in range(8, 69):
    CASE[lc] = 'I' if lc <= 17 else ('II' if lc <= 53 else 'III')
NU = dict(I=1.5, II=1.33, III=1.2)
SA = dict(I=160.0, II=180.0, III=200.0)       # ISO 5049-1 tabla 6, Fe 360
SW_T = dict(I=113.0, II=127.0, III=141.0)     # tabla 10, filete, tracción transversal
SW_C = dict(I=130.0, II=145.0, III=163.0)     # tabla 10, filete, compresión transversal
X, Yv, Z = np.eye(3)

# ------------------------------------------------------------ resistencias (kN)
cm = 0.1
def web_yield(N):           # CIRSOC 301 J.10.2 (a), phi = 1
    return (5 * HEB['k'] * cm + N * cm) * Fy * HEB['tw'] * cm * 0.1
def web_crip(N):            # J.10.3 (a), phi = 0,75
    tw, tf, d = HEB['tw'] * cm, HEB['tf'] * cm, HEB['h'] * cm
    return 0.75 * 0.08 * tw**2 * (1 + 3 * (N / HEB['h']) * (tw / tf)**1.5) * math.sqrt(E * Fy * tf / tw)
phi_flange = 0.9 * 0.625 * (HEB['tf'] * cm)**2 * Fy          # J.10.1
phi_webbuck = 0.9 * 2.4 * (HEB['tw'] * cm)**3 * math.sqrt(E * Fy) / (HEB['dw'] * cm)   # J.10.5 (J.10.8)
# CIRSOC 302 tabla 9.4.14, nudo T, columna 50×50 sobre el ala (theta = 90°)
bw_col = min(COL['b'] + 5 * HEB['k'], 2 * COL['t'] + 10 * HEB['k'])
Pdn_949 = Fy * HEB['tw'] * cm * bw_col * cm * 0.1 / 1.0
beff_col = min(HEB['tw'] + 2 * HEB['r'] + 7 * HEB['tf'], COL['b'])
Pdn_950 = 1.9 * Fy * COL['t'] * cm * beff_col * cm * 0.1
# G8: Whitmore, bloque de corte, compresión
w_G8 = PR['b'] - t_pl
bW = w_G8 + 2 * PR['Lov'] * math.tan(math.radians(30))
phiT_W = 0.9 * Fy * bW * t_pl / 1000
r_g = t_pl / math.sqrt(12); lam = K_G8 * Lfree_G8 / (r_g * math.pi) * math.sqrt(Fy / E)
Fcr = 0.658**(lam**2) * Fy if lam <= 1.5 else 0.877 / lam**2 * Fy
phiC_W = 0.85 * Fcr * bW * t_pl / 1000
Agv = 2 * PR['Lov'] * t_pl; Ant = w_G8 * t_pl
BS = min(0.6 * Fu * Agv + Fu * Ant, 0.6 * Fy * Agv + Fu * Ant)
phi_BS = 0.75 * BS / 1000
# CIRSOC 302 8.2.2: chapa longitudinal sobre tubo rectangular (G5 y G4 sobre la TS)
def p822(N, kp):
    B_, t_, t1 = TS['b'] * cm, TS['t'] * cm, t_pl * cm
    return 0.95 * Fy * t_**2 / (1 - t1 / B_) * (2 * N * cm / B_ + 4 * math.sqrt(1 - t1 / B_)) * kp * 0.1
def kp_of(f):                # f: compresión en el tubo (MPa); tracción -> 1
    if f <= 0: return 1.0
    return min(1.0, 1 - 0.3 * f / Fy - 0.3 * (f / Fy)**2)
A_TS = TS['b']**2 - (TS['b'] - 2 * TS['t'])**2
S_TS = (TS['b']**4 - (TS['b'] - 2 * TS['t'])**4) / 12 / (TS['b'] / 2)
# cruces 50×50 sobre G5/G4: Whitmore (J.4.1 y J.4.4 / E.3, K = 1,2 sobre el solape: criterio I-B2)
def whit(g):
    T = 0.9 * Fy * g['bw'] * t_pl / 1000
    lam_ = K_G8 * g['Lov'] / (r_g * math.pi) * math.sqrt(Fy / E)
    Fc = 0.658**(lam_**2) * Fy if lam_ <= 1.5 else 0.877 / lam_**2 * Fy
    return T, 0.85 * Fc * g['bw'] * t_pl / 1000
# TS sobre R-ALA L500: corte de la chapa en el contorno del tubo; R-AL a tracción/compresión
Sw_TS = TS['b']**2 + TS['b']**2 / 3          # módulo de línea del contorno cuadrado [mm²]
phi_shear_pl = 0.9 * 0.6 * Fy                 # J.4.2 (a)
A_RAL = RAL['h'] * t_pl
phiT_RAL = 0.9 * Fy * A_RAL / 1000
lamR = 0.65 * RAL['b'] / (r_g * math.pi) * math.sqrt(Fy / E)
phiC_RAL = 0.85 * (0.658**(lamR**2)) * Fy * A_RAL / 1000
phi_w = 0.6 * 0.6 * FEXX                      # J.2.4, tabla J.2.5, filete

# ------------------------------------------------------------ nudos B
Bn = sorted([n for n, p in nodes.items() if abs(p[1] - 2200) < 1 and abs(abs(p[2]) - 750) < 1
             and round(abs(p[0])) in (2113, 4163, 6213, 8263)], key=lambda n: (nodes[n][2], nodes[n][0]))
RUEDA = {'M508', 'M509', 'M510', 'M511'}            # barras redondas de 40: vínculos de rueda
def classify(n):
    d = {'C': None, 'P': [], 'TS': None, 'CT': [], 'CV': [], 'R': []}
    for m, s, e in members_at(n):
        o = mem[m]['J'] if e == 'I' else mem[m]['I']
        v = np.array(nodes[o]) - np.array(nodes[n])
        if 'Columna C50' in s: d['C'] = (m, e)
        elif 'Pratt' in s: d['P'].append((m, e, np.sign(v[0])))
        elif 'Transversal' in s: d['TS'] = (m, e)
        elif m in RUEDA: d['R'].append((m, e))           # vínculo de rueda del carro (README V19)
        elif 'Cruces C50' in s:
            (d['CT'] if abs(v[1]) < 1 else d['CV']).append((m, e))
    return d

def weld_G8(F, M, s):
    """Tensiones en el filete doble G8-ala (método de línea, garganta a_w)."""
    OC = np.array([s * x_G8, -y_ala, 0.0])            # del nudo al centro del cordón
    MC = M + np.cross(-OC, F) / 1000                   # kN·m; F en kN, OC en mm
    L = G8['L']; A = 2 * a_w * L
    Fu_, Fv, Fw = F @ X, F @ Yv, F @ Z
    Mw, Mu, Mv = MC @ Z, MC @ X, MC @ Yv
    S = 2 * a_w * L**2 / 6; J = 2 * a_w * L**3 / 12
    sig0 = -Fv * 1000 / A                              # + tracción (la chapa tira del ala)
    dsig = abs(Mw) * 1e6 / S + abs(Mu) * 1e6 / (t_pl * a_w * L)
    tau = math.hypot(abs(Fu_) * 1000 / A + abs(Mv) * 1e6 * (L / 2) / J, abs(Fw) * 1000 / A)
    return sig0, dsig, tau, dict(Fu=Fu_, Fv=Fv, Fw=Fw, Mw=Mw, Mu=Mu, Mv=Mv)

R = {}
def upd(key, u, info):
    if key not in R or u > R[key]['u']:
        R[key] = dict(u=u, **info)

for pos, f in runs().items():
    E_ = pickle.load(open(f, 'rb'))
    for n in Bn:
        d = classify(n)
        for lc in range(8, 69):
            cs = CASE[lc]; nu = NU[cs]
            tag = dict(pos=pos, lc=lc, nudo=n, X=float(nodes[n][0]), Z=float(nodes[n][2]), caso=cs)
            Fc, Mc = action(E_, lc, *d['C'])
            Pc = Fc @ Yv                                  # + empuja el ala hacia arriba (compresión)
            # columna sobre el ala: CIRSOC 302 tabla 9.4.14
            upd('T_col_949', abs(Pc) / Pdn_949, dict(tag, P=abs(Pc)))
            upd('T_col_950', abs(Pc) / Pdn_950, dict(tag, P=abs(Pc)))
            if Pc < 0: upd('J101_col', -Pc / phi_flange, dict(tag, P=-Pc))
            upd('J102_col', abs(Pc) / web_yield(COL['b']), dict(tag, P=abs(Pc)))
            if Pc > 0: upd('J103_col', Pc / web_crip(COL['b']), dict(tag, P=Pc))
            Psum = Pc
            for (m, e, s) in d['P']:
                F, M = action(E_, lc, m, e)
                Pv = F @ Yv; Psum += Pv
                upd('J102_G8', abs(Pv) / web_yield(G8['L']), dict(tag, P=abs(Pv), barra=m))
                if Pv > 0: upd('J103_G8', Pv / web_crip(G8['L']), dict(tag, P=Pv, barra=m))
                # cordón G8-ala
                sig0, dsig, tau, comp = weld_G8(F, M, s)
                for sg in (sig0 + dsig, sig0 - dsig):
                    sw = SW_T[cs] if sg >= 0 else SW_C[cs]
                    sb = SA[cs] / sw * sg / nu; tb = tau / nu
                    u_iso = math.sqrt(sb**2 + 2 * tb**2) / SA[cs]
                    upd('W_G8_iso', u_iso, dict(tag, barra=m, sig=sg, tau=tau, **comp))
                    u_cir = math.hypot(sg, tau) / phi_w
                    upd('W_G8_cir', u_cir, dict(tag, barra=m, sig=sg, tau=tau, **comp))
                    sp, tp = sg * 2 * a_w / t_pl, tau * 2 * a_w / t_pl
                    upd('G8_metal', math.hypot(sp / (0.9 * Fy), tp / phi_shear_pl), dict(tag, barra=m, sig=sp, tau=tp))
                Nax = -(F @ (F / (np.linalg.norm(F) + 1e-12)))   # módulo
                Na = np.linalg.norm(F); comp_ax = (F @ Yv) > 0      # la diagonal empuja el nudo hacia arriba: compresión
                upd('G8_whit_T' if not comp_ax else 'G8_whit_C', Na / (phiT_W if not comp_ax else phiC_W), dict(tag, barra=m, N=Na))
                if not comp_ax: upd('G8_bloque', Na / phi_BS, dict(tag, barra=m, N=Na))
            upd('J102_conj', abs(Psum) / web_yield(G8['L'] * 2 + COL['b']), dict(tag, P=abs(Psum)))
            # rueda del carro sobre el ala superior en este nudo
            Fall = sum(action(E_, lc, m, e)[0] for m, _, e in members_at(n) if m not in RUEDA)
            W = Fall @ Yv          # carga de rueda hacia abajo: exterior en el nudo o por el vínculo
            if W > 1.0:
                upd('J102_rueda', W / web_yield(0.0), dict(tag, P=W))
                upd('J103_rueda', W / web_crip(0.0), dict(tag, P=W))
                if Pc > 0: upd('J105_par', min(W, Pc) / phi_webbuck, dict(tag, P=min(W, Pc), W=W, Pc=Pc))
            # transversal TS sobre R-ALA L500 y R-AL
            Ft, Mt = action(E_, lc, *d['TS'])
            xt = Ft @ Z; Nt = abs(xt)                         # axil de la TS (eje Z de RISA)
            Mv_, Mh_ = abs(Mt @ X), abs(Mt @ Yv)
            q = Nt * 1000 / (4 * TS['b']) + (Mv_ + Mh_) * 1e6 / Sw_TS
            upd('L500_corte', q / t_pl / phi_shear_pl, dict(tag, N=Nt, Mv=Mv_, Mh=Mh_, q=q))
            # signo: la TS empuja la chapa hacia el alma (compresión de R-AL) o tira
            upd('RAL', Nt / phiC_RAL, dict(tag, N=Nt))   # del lado seguro: siempre la de compresión
            sigR = Nt * 1000 / (2 * a_w * RAL['h'])
            upd('W_RAL_iso', (SA[cs] / SW_T[cs]) * sigR / nu / SA[cs], dict(tag, N=Nt, sig=sigR))
            upd('W_RAL_cir', sigR / phi_w, dict(tag, N=Nt, sig=sigR))
            # tensión de compresión en la TS para kp (CIRSOC 302 8.2.2)
            vt = E_[(lc, d['TS'][0], d['TS'][1])]
            f_ts = vt[0] * 1000 / A_TS + (abs(vt[4]) + abs(vt[5])) * 1e6 / S_TS if vt[0] > 0 else 0.0
            kp = kp_of(f_ts)
            for (m, e) in d['CT']:
                F, M = action(E_, lc, m, e)
                Pn_ = abs(F @ X)
                upd('G5_822', Pn_ / p822(G5['N'], kp), dict(tag, barra=m, P=Pn_, kp=kp, f=f_ts))
                T_, C_ = whit(G5); Na = np.linalg.norm(F)
                cmp_ = (F @ (np.array(nodes[n]) - np.array(nodes[mem[m]['J'] if e == 'I' else mem[m]['I']]))) > 0
                upd('G5_whit', Na / (C_ if cmp_ else T_), dict(tag, barra=m, N=Na, comp=bool(cmp_)))
            for (m, e) in d['CV']:
                F, M = action(E_, lc, m, e)
                Pv = F @ Yv
                upd('G4_822', abs(Pv) / p822(G4['N'], kp), dict(tag, barra=m, P=abs(Pv), kp=kp, f=f_ts))
                if Pv < 0: upd('G4_J101', -Pv / phi_flange, dict(tag, barra=m, P=-Pv))
                T_, C_ = whit(G4); Na = np.linalg.norm(F)
                cmp_ = (F @ (np.array(nodes[n]) - np.array(nodes[mem[m]['J'] if e == 'I' else mem[m]['I']]))) > 0
                upd('G4_whit', Na / (C_ if cmp_ else T_), dict(tag, barra=m, N=Na, comp=bool(cmp_)))

RES = dict(results=R, const=dict(
    Pdn_949=Pdn_949, Pdn_950=Pdn_950, bw_col=bw_col, beff_col=beff_col,
    phi_flange=phi_flange, phi_webbuck=phi_webbuck,
    wy_col=web_yield(COL['b']), wy_G8=web_yield(G8['L']), wy_conj=web_yield(2 * G8['L'] + COL['b']), wy_0=web_yield(0),
    wc_col=web_crip(COL['b']), wc_G8=web_crip(G8['L']), wc_0=web_crip(0),
    bW=bW, phiT_W=phiT_W, phiC_W=phiC_W, lam=lam, Fcr=Fcr, BS=BS, phi_BS=phi_BS,
    p822_G5=p822(G5['N'], 1.0), p822_G4=p822(G4['N'], 1.0), whit_G5=whit(G5), whit_G4=whit(G4),
    A_TS=A_TS, S_TS=S_TS, Sw_TS=Sw_TS, phi_shear_pl=phi_shear_pl, phiT_RAL=phiT_RAL, phiC_RAL=phiC_RAL,
    lamR=lamR, phi_w=phi_w, a_w=a_w, x_G8=x_G8, nodos=Bn))
json.dump(RES, open('resultados.json', 'w'), indent=1, default=float)
for k, v in sorted(R.items(), key=lambda kv: -kv[1]['u']):
    print(f"{k:12s} U={v['u']:.3f}  {v['pos'][:22]:22s} LC{v['lc']:3d} {v['nudo']}  " +
          ' '.join(f"{a}={b:.1f}" for a, b in v.items() if isinstance(b, float) and a not in ('u', 'X', 'Z')))
