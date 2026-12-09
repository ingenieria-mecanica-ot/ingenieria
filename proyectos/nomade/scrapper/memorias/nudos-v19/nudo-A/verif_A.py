"""Nudo inferior tipo A (sobre el cordón 120×120×6,35 continuo): resistencia, V19.

16 nudos de RISA (Y = 250, |Z| = 750, |X| = 2113, 4163, 6213, 8263), 14 corridas, LC 8-68.
CIRSOC con la combinación tal cual contra phi*Rn; ISO 5049-1 con la combinación / nu
(criterios de uniones Rev. 0, I-1). Salida: resultados.json.
"""
import json, math, pickle, numpy as np
from cargas_nudo import nodes, mem, runs, members_at, action

E, Fy, Fu, FEXX = 200000.0, 235.0, 370.0, 480.0
CH = dict(B=120.0, t=6.35)                      # cordón (larguero) 120×120×6,35, STEP
A_ch = CH['B']**2 - (CH['B'] - 2 * CH['t'])**2
S_ch = (CH['B']**4 - (CH['B'] - 2 * CH['t'])**4) / 12 / (CH['B'] / 2)
TI = dict(B=80.0, t=6.35)
A_TI = TI['B']**2 - (TI['B'] - 2 * TI['t'])**2
S_TI = (TI['B']**4 - (TI['B'] - 2 * TI['t'])**4) / 12 / (TI['B'] / 2)
t_pl = 6.35
G8 = dict(L=186.33, H=144.47); COL = dict(b=50.0, t=4.8)
PR = dict(b=80.0, t=6.35, Lov=80.0)
G5 = dict(N=150.0, Lov=54.0, bw=111.0)          # G5 sobre la cara lateral del cordón; cruz de piso (Rev. 7)
G3 = dict(N=55.0, Lov=58.0, bw=99.0)            # G3 sobre la cara superior de la TI; cruz vertical (Rev. 7)
h_w = 4.5; a_w = 0.707 * h_w
x_G8 = COL['b'] / 2 + G8['L'] / 2; y_cara = 60.0
Lfree_G8, K_G8 = 77.0, 1.2
CASE = {lc: ('I' if lc <= 17 else ('II' if lc <= 53 else 'III')) for lc in range(8, 69)}
NU = dict(I=1.5, II=1.33, III=1.2); SA = dict(I=160.0, II=180.0, III=200.0)
SW_T = dict(I=113.0, II=127.0, III=141.0); SW_C = dict(I=130.0, II=145.0, III=163.0)
X, Yv, Z = np.eye(3); cm = 0.1
phi_w = 0.6 * 0.6 * FEXX; phi_shear_pl = 0.9 * 0.6 * Fy
Cmp = 0.9                                        # CIRSOC 302 tabla 9.4.12, T-T, psi = 90°

def p822(B, t, N, kp):                           # CIRSOC 302 8.2.2, phi = 0,95
    B_, t_, t1 = B * cm, t * cm, t_pl * cm
    return 0.95 * Fy * t_**2 / (1 - t1 / B_) * (2 * N * cm / B_ + 4 * math.sqrt(1 - t1 / B_)) * kp * 0.1
def kp_of(f):
    return 1.0 if f <= 0 else min(1.0, 1 - 0.3 * f / Fy - 0.3 * (f / Fy)**2)
def p9423(Bb, Hb, B, t, np_):                    # CIRSOC 302 exp. 9.4.23, theta = 90°
    beta = Bb / B
    Qf = 1.0 if np_ <= 0 else min(1.0, 1.3 - 0.4 * np_ / beta)
    return Fy * (t * cm)**2 * 0.1 / (1 - beta) * (2 * Hb / B + 4 * math.sqrt(1 - beta)) * Qf, Qf
# cartela G8 (igual que en el nudo B)
bW = (PR['b'] - t_pl) + 2 * PR['Lov'] * math.tan(math.radians(30))
r_g = t_pl / math.sqrt(12)
def comp_cap(K, L, b):
    lam = K * L / (r_g * math.pi) * math.sqrt(Fy / E)
    Fc = 0.658**(lam**2) * Fy if lam <= 1.5 else 0.877 / lam**2 * Fy
    return 0.85 * Fc * b * t_pl / 1000
phiT_W = 0.9 * Fy * bW * t_pl / 1000; phiC_W = comp_cap(K_G8, Lfree_G8, bW)
Agv = 2 * PR['Lov'] * t_pl; Ant = (PR['b'] - t_pl) * t_pl
phi_BS = 0.75 * min(0.6 * Fu * Agv + Fu * Ant, 0.6 * Fy * Agv + Fu * Ant) / 1000

An = sorted([n for n, p in nodes.items() if abs(p[1] - 250) < 1 and abs(abs(p[2]) - 750) < 1
             and round(abs(p[0])) in (2113, 4163, 6213, 8263)], key=lambda n: (nodes[n][2], nodes[n][0]))
RUEDA = {'M508', 'M509', 'M510', 'M511'}
def classify(n):
    d = {'C': None, 'P': [], 'TI': None, 'CB': [], 'CV': [], 'L': []}
    for m, s, e in members_at(n):
        o = mem[m]['J'] if e == 'I' else mem[m]['I']
        v = np.array(nodes[o]) - np.array(nodes[n])
        if 'Columna C50' in s: d['C'] = (m, e)
        elif 'Pratt' in s: d['P'].append((m, e, np.sign(v[0])))
        elif 'Transversal' in s: d['TI'] = (m, e)
        elif 'Larguero' in s: d['L'].append((m, e))
        elif 'Cruces C50' in s and m not in RUEDA:
            (d['CB'] if abs(v[1]) < 1 else d['CV']).append((m, e))
    return d

def chord_f(E_, lc, d):
    """Compresión máxima del cordón a los dos lados (MPa, + compresión) y np."""
    fs = []
    for m, e in d['L']:
        N, Vy, Vz, T, My, Mz = E_[(lc, m, e)]
        fs.append(N * 1e3 / A_ch + (abs(My) + abs(Mz)) * 1e6 / S_ch if N > 0 else -1.0)
    # 9.4.3.1: fop con la menor compresión de los dos lados (Pop); del lado seguro se usa la mayor
    f = max(fs); return f, f / Fy

R = {}
def upd(k, u, info):
    if k not in R or u > R[k]['u']: R[k] = dict(u=u, **info)

for pos, f in runs().items():
    E_ = pickle.load(open(f, 'rb'))
    for n in An:
        d = classify(n)
        for lc in range(8, 69):
            cs = CASE[lc]; nu = NU[cs]
            tag = dict(pos=pos, lc=lc, nudo=n, caso=cs)
            fch, np_ = chord_f(E_, lc, d); kp = kp_of(fch)
            # columna 50×50 sobre la cara superior (T)
            Fc, Mc = action(E_, lc, *d['C']); Pc = Fc @ Yv
            P, Qf = p9423(COL['b'], COL['b'], CH['B'], CH['t'], np_)
            upd('T_col', abs(Pc) / (Cmp * P), dict(tag, P=abs(Pc), Pdn=Cmp * P, Qf=Qf, np=np_))
            # TI 80×80 sobre la cara lateral (T)
            Ft, Mt = action(E_, lc, *d['TI']); Pt = abs(Ft @ Z)
            P, Qf = p9423(TI['B'], TI['B'], CH['B'], CH['t'], np_)
            upd('T_TI', Pt / (Cmp * P), dict(tag, P=Pt, Pdn=Cmp * P, Qf=Qf, np=np_))
            Fv_sum = Pc
            for (m, e, s) in d['P']:
                F, M = action(E_, lc, m, e); Fv = F @ Yv; Fv_sum += Fv
                cap = p822(CH['B'], CH['t'], G8['L'], kp)
                upd('G8_cara', abs(Fv) / cap, dict(tag, barra=m, P=abs(Fv), cap=cap, kp=kp, f=fch))
                # cordón G8-cara (método de línea), C a +60 mm del eje
                OC = np.array([s * x_G8, y_cara, 0.0]); MC = M + np.cross(-OC, F) / 1000
                # I-A2: pared con la carga lineal pico (axil + momento en el plano de G8) en todo el largo
                Peq = abs(Fv) + 6 * abs(MC @ Z) * 1e3 / G8['L']
                upd('G8_cara_M', Peq / cap, dict(tag, barra=m, P=abs(Fv), Peq=Peq, MCz=MC @ Z, cap=cap, kp=kp))
                # I-A3: par de fuerzas sobre dos mitades de G8 (brazo L/2), cada mitad con 8.2.2 y N = L/2
                Ph = abs(Fv) / 2 + abs(MC @ Z) * 1e3 / (G8['L'] / 2)
                caph = p822(CH['B'], CH['t'], G8['L'] / 2, kp)
                upd('G8_cara_par', Ph / caph, dict(tag, barra=m, P=abs(Fv), Ph=Ph, MCz=MC @ Z, cap=caph, kp=kp))
                L = G8['L']; A = 2 * a_w * L; S = 2 * a_w * L**2 / 6; J = 2 * a_w * L**3 / 12
                sig0 = Fv * 1000 / A                     # + tracción (la diagonal tira la chapa hacia arriba)
                dsig = abs(MC @ Z) * 1e6 / S + abs(MC @ X) * 1e6 / (t_pl * a_w * L)
                tau = math.hypot(abs(F @ X) * 1000 / A + abs(MC @ Yv) * 1e6 * (L / 2) / J, abs(F @ Z) * 1000 / A)
                for sg in (sig0 + dsig, sig0 - dsig):
                    sw = SW_T[cs] if sg >= 0 else SW_C[cs]
                    upd('W_G8_iso', math.sqrt((SA[cs] / sw * sg / nu)**2 + 2 * (tau / nu)**2) / SA[cs], dict(tag, barra=m, sig=sg, tau=tau))
                    upd('W_G8_cir', math.hypot(sg, tau) / phi_w, dict(tag, barra=m, sig=sg, tau=tau))
                    sp, tp = sg * 2 * a_w / t_pl, tau * 2 * a_w / t_pl
                    upd('G8_metal', math.hypot(sp / (0.9 * Fy), tp / phi_shear_pl), dict(tag, barra=m, sig=sp, tau=tp))
                Na = np.linalg.norm(F); comp_ax = Fv < 0      # la diagonal comprimida empuja el nudo hacia abajo
                upd('G8_whit_C' if comp_ax else 'G8_whit_T', Na / (phiC_W if comp_ax else phiT_W), dict(tag, barra=m, N=Na))
                if not comp_ax: upd('G8_bloque', Na / phi_BS, dict(tag, barra=m, N=Na))
            cap = p822(CH['B'], CH['t'], 2 * G8['L'] + COL['b'], kp)
            upd('G8_conj', abs(Fv_sum) / cap, dict(tag, P=abs(Fv_sum), cap=cap, kp=kp))
            # cruces de piso por G5 a la cara lateral del cordón
            for (m, e) in d['CB']:
                F, M = action(E_, lc, m, e); Pn_ = abs(F @ Z)
                cap = p822(CH['B'], CH['t'], G5['N'], kp)
                upd('G5_cara', Pn_ / cap, dict(tag, barra=m, P=Pn_, cap=cap, kp=kp))
                o = mem[m]['J'] if e == 'I' else mem[m]['I']
                cmp_ = F @ (np.array(nodes[n]) - np.array(nodes[o])) > 0
                Na = np.linalg.norm(F)
                upd('G5_whit', Na / (comp_cap(K_G8, G5['Lov'], G5['bw']) if cmp_ else 0.9 * Fy * G5['bw'] * t_pl / 1000), dict(tag, barra=m, N=Na))
            # cruz vertical por G3 a la cara superior de la TI
            vt = E_[(lc, d['TI'][0], d['TI'][1])]
            fti = vt[0] * 1e3 / A_TI + (abs(vt[4]) + abs(vt[5])) * 1e6 / S_TI if vt[0] > 0 else 0.0
            for (m, e) in d['CV']:
                F, M = action(E_, lc, m, e); Pv = abs(F @ Yv)
                cap = p822(TI['B'], TI['t'], G3['N'], kp_of(fti))
                upd('G3_cara', Pv / cap, dict(tag, barra=m, P=Pv, cap=cap))
                o = mem[m]['J'] if e == 'I' else mem[m]['I']
                cmp_ = F @ (np.array(nodes[n]) - np.array(nodes[o])) > 0
                Na = np.linalg.norm(F)
                upd('G3_whit', Na / (comp_cap(K_G8, G3['Lov'], G3['bw']) if cmp_ else 0.9 * Fy * G3['bw'] * t_pl / 1000), dict(tag, barra=m, N=Na))

json.dump(dict(results=R, const=dict(phiT_W=phiT_W, phiC_W=phiC_W, phi_BS=phi_BS, bW=bW,
          p822_G8=p822(CH['B'], CH['t'], G8['L'], 1.0), p822_G8h=p822(CH['B'], CH['t'], G8['L'] / 2, 1.0), p822_conj=p822(CH['B'], CH['t'], 422.66, 1.0),
          p822_G5=p822(CH['B'], CH['t'], G5['N'], 1.0), p822_G3=p822(TI['B'], TI['t'], G3['N'], 1.0),
          p9423_col=p9423(50, 50, 120, 6.35, 0)[0], p9423_TI=p9423(80, 80, 120, 6.35, 0)[0], a_w=a_w, nodos=An)),
          open('resultados.json', 'w'), indent=1, default=float)
for k, v in sorted(R.items(), key=lambda kv: -kv[1]['u']):
    print(f"{k:11s} U={v['u']:.3f} {v['pos'][:20]:20s} LC{v['lc']:3d} {v['nudo']:5s} " +
          ' '.join(f"{a}={b:.2f}" for a, b in v.items() if isinstance(b, float) and a != 'u'))
