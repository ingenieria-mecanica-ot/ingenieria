"""UA-4 · Empalme del riel HEB 120 en la unión central (chapa interior roscada BPJ-R 1¼" F-36 + chapa exterior
BPJ-P ⅜" F-24, 3 M20 10.9 por lado). Cálculo completo y memoria en formato C.

Uso: python3 calc.py            -> salida/memoria-UA4-empalme-BPJ.tex y .pdf, datos.json
Unidades internas: N, mm, MPa (se informan kN y kN·m donde corresponde).

Fuentes:
  - Geometría: geometria.json (step_bpj.py sobre el STEP del 7 dic 2026).
  - Esfuerzos: RISA V19_Roz (estática, LC 8–68 y 97–132) y V19_V2 (fatiga, LC 8–17 ÷ 1,5), extremo J de las
    barras del riel que llegan a la junta (M641 en z = −750, M643 en z = +750), tal cual (D-46).
  - Normas: AISC 360-22 (rige resistencias, D-97/D-98), ISO 5049-1:1994 (control y fatiga), IRAM-IAS U 500-503:2012 t.1.
"""
import json, math, shutil, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
LIB = AQUI.parents[1] / 'lib'
sys.path.insert(0, str(LIB))
import risa, base as B, verif                          # noqa: E402
from doc import Doc, fm, al, paso, chequeo, tabla, estado, esc   # noqa: E402

RCD = 'RUEDA IZQ - CENTRO DERECHO'                      # corrida con contrapeso 40 kN (Supuesto S-PN2)
INST = {'M641': 'z = -750', 'M643': 'z = +750'}         # barra del riel que termina en la junta (extremo J, x = 0)

# ------------------------------------------------------------------ geometría (STEP)
G = json.load(open(AQUI / 'geometria.json'))


def _pieza(clave, zneg=None):
    for s in G:
        if clave in s['pieza'] and (zneg is None or (s['caja'][2] < -1) == zneg):
            return s
    raise KeyError(clave)


_R, _P, _H = _pieza('BPJ - R'), _pieza('BPJ - P'), _pieza('HEB120', zneg=False)
_bul = [s for s in G if 'bolt' in s['pieza']]
tR = round(_R['caja'][3] - _R['caja'][0], 2)                       # 31,75
tP = round(_P['caja'][3] - _P['caja'][0], 2)                       # 9,53
hp = round(_R['caja'][4] - _R['caja'][1], 2)                       # 70
Lp = round(_R['caja'][5] - _R['caja'][2], 2)                       # 400
dhP = 2 * max(c['r'] for c in _P['cilindros'] if abs(c['d'][0]) > 0.9 and abs(c['p'][1] - 975) < 1)   # 22
dhR = 2 * max(c['r'] for c in _R['cilindros'] if abs(c['d'][0]) > 0.9 and abs(c['p'][1] - 975) < 1)   # 17,5 (mecha de roscar)
rcP = min(c['r'] for c in _P['cilindros'] if abs(c['p'][1] - 975) > 1)                                  # radio de esquina
web = [c for c in _H['cilindros'] if c['r'] == 11.0]
dhw = 2 * web[0]['r']                                              # 22
tw = round(web[0]['caja'][3] - web[0]['caja'][0], 2)               # 6,5
bf = round(_H['caja'][3] - _H['caja'][0], 1)                       # 120
hH = round(_H['caja'][4] - _H['caja'][1], 1)                       # 120
rH = [c for c in _H['cilindros'] if c['r'] != 11.0][0]
r_f = rH['r']                                                      # 12
tf = round(min(abs(rH['p'][1] - rH['r'] - _H['caja'][1]), abs(_H['caja'][4] - rH['p'][1] - rH['r'])), 2)  # 11
s_b = sorted({round(abs((b['caja'][2] + b['caja'][5]) / 2)) for b in _bul})         # 35, 95, 155
shank = [c for b in _bul for c in b['cilindros'] if c['r'] == 10.0][0]
x_punta = shank['caja'][0]                                         # 708,15
x_R_int = _R['caja'][0]                                            # 715
L_BUL = 50.0                                                       # M20×50 EN 14399-4 (D-114); el STEP tiene M20×60
L_fuera = round(x_R_int - x_punta - (60.0 - L_BUL), 2)             # negativo: la punta queda dentro de R
lim_web = (hH / 2 - tf)                                            # del eje del alma a la cara interior del ala (49)
assert s_b == [35, 95, 155] and abs(Lp - 400) < 0.5 and abs(hp - 70) < 0.5

n_b = len(s_b)                    # bulones por lado
sc = sum(s_b) / n_b               # 95: baricentro del grupo desde la junta
ri = [s - sc for s in s_b]        # -60, 0, 60
Sr2 = sum(r * r for r in ri)      # 7200
rmax = max(abs(r) for r in ri)
kV = 1 / n_b + sc * rmax / Sr2    # 1,125: fuerza del bulón extremo por unidad de corte en la junta
e_ext = Lp / 2 - s_b[-1]          # 45: borde de la chapa al último bulón
e_v = hp / 2                      # 35: borde horizontal de la chapa al eje de bulones
c_T = hp / 2                      # 35: brazo del par bulón–borde para la torsión
t_ar = 4.0                        # arandela ISO 7416 bajo la cabeza (STEP, 4,0 mm)

# ------------------------------------------------------------------ materiales y bulón
FyP, FuP = B.FY_F24, B.FU_F24                  # 235 / 360 (D-94)
FyW, FuW = B.FY_F24, B.FU_F24                  # alma del HEB 120 (D-94)
FyR, FuR = 345.0, B.FU_F36                     # F-36, 16 < e <= 40: IRAM-IAS U 500-503:2012 t.1 (Fy 345); Fu 490 (D-94)
E = 200000.0
A_H, Sz_H, Sy_H = B.HEB120['A'], B.HEB120['Sz'], B.HEB120['Sy']     # catálogo (base.py)
Iz_H, Iy_H = Sz_H * hH / 2, Sy_H * bf / 2
d_b = 20.0; Ab = math.pi * d_b ** 2 / 4; As = 245.0                 # ISO 5049-1 t.14
Fnt, Fnv = 780.0, 470.0                                             # AISC t.J3.2, Group 150, roscas incluidas (N)
F_pre = 155.0e3                                                     # ISO 5049-1 t.14 (M20 10.9, 610 N·m)
Tb_aisc = 179.0e3                                                   # AISC t.J3.1M, Group 150, M20 (referencia)
Rp02, Rm_min, Rm_max = 900.0, 1000.0, 1200.0                        # ISO 5049-1 §6.3.1.3
mu, ns, hf, Du = 0.30, 2, 1.0, 1.00
P_rosca = 2.5
phi_v = phi_t = 0.75
NU_T = {'I': 1.4, 'II': 1.25, 'III': 1.1}                           # ISO 5049-1 t.13
lg = tP + tw + t_ar                                                 # largo de apriete (I-UA4-10)
PHI_EL = [(0.5, 0.43), (1.0, 0.42), (1.5, 0.40), (2.0, 0.38)]       # ISO 5049-1 t.15
phi_el = float(np.interp(lg / d_b, *zip(*PHI_EL)))
SD_W1 = 98.0     # ISO 5049-1 t.21, clase C, W1, Fe 360, κ = −1 (mínimo de la curva, leído del PDF; I-UA4-8)

T_SH = (tP, tR)
SUMT = tP + tR
SUMT3 = tP ** 3 + tR ** 3
J_pl = hp * (tP ** 3 + tR ** 3) / 3
CH = {'P': dict(t=tP, Fy=FyP, Fu=FuP, dh=dhP, nom='BPJ-P (exterior, ⅜″, F-24)'),
      'R': dict(t=tR, Fy=FyR, Fu=FuR, dh=dhP, nom='BPJ-R (interior roscada, 1¼″, F-36)')}   # R: agujero de 22 del lado seguro


def lcs_est(d):
    return [lc for lc in d['LC'] if B.caso(lc) in ('I', 'II', 'III')]


def cname(p):
    return p.title().replace('Izq', 'Izq.').replace('Der ', 'Der. ')


# ------------------------------------------------------------------ demanda (estática)
def registros():
    out = []
    for pos in risa.POS:
        d = risa.corrida(pos, 'V19_Roz')
        for lc in lcs_est(d):
            for m in INST:
                v = d['E'][(lc, m, 'J')]
                c = B.caso(lc)
                out.append(dict(pos=pos, lc=lc, caso=c, nu=B.NU[c], m=m, N=v[0], Vy=v[1], Vz=v[2], T=v[3], My=v[4], Mz=v[5]))
    return out


def fuerzas_bulon(r):
    """Corte y tracción del bulón más cargado [N] (Interpretación I-UA4-6)."""
    Vb = kV * abs(r['Vy']) * 1e3
    Tz = kV * abs(r['Vz']) * 1e3
    TT = abs(r['T']) * 1e6 / (n_b * c_T)
    return Vb, Tz + TT, Tz, TT


def comb(r):
    return f"{cname(r['pos'])}, LC~{r['lc']} (caso {r['caso']}, $\\nu = {fm(r['nu'], 2)}$), barra {r['m']}"


# ------------------------------------------------------------------ chequeos estáticos (AISC rige)
def res(dcr, dem, cap, pasos, phi=None, r=None, U0=None):
    o = dict(dcr=dcr, dem=dem, cap=cap, pasos=pasos, phi=phi)
    if r is not None:
        u0 = U0 if U0 is not None else (dcr * phi if phi else None)
        o['n'] = r['nu'] / u0 if u0 else None
        o['U0'] = u0
    return o


def limpio(o, r):
    if o.get('n') is None:
        return []
    return [('Factor de seguridad global limpio', 'Resistencia sin $\\phi$ sobre esfuerzo sin $\\nu$.',
             [f"U_0 = U\\,\\phi = {fm(o['dcr'], 3)}\\cdot{fm(o['phi'], 2)} = {fm(o['U0'], 3)},\\quad "
              f"n = \\frac{{\\nu}}{{U_0}} = \\frac{{{fm(r['nu'], 2)}}}{{{fm(o['U0'], 3)}}} = \\boxed{{{fm(o['n'], 2)}}}"],
             'Decisión interna D-66')]


def ch_descomp(r):
    N = r['N'] * 1e3
    s0 = N / A_H; sz = abs(r['Mz']) * 1e6 / Sz_H; sy = abs(r['My']) * 1e6 / Sy_H
    u = (sz + sy) / s0 if s0 > 0 else 99
    p = [('Tensión media de contacto', 'Compresión uniforme del axil del modelo sobre la sección del HEB 120.',
          [f"\\sigma_N = \\frac{{N}}{{A}} = \\frac{{{fm(N / 1e3, 1)}\\cdot10^3}}{{{fm(A_H, 0)}}} = \\boxed{{{fm(s0, 1)}\\MPa}}"],
          'Modelo estructural; catálogo HEB 120'),
         ('Tensión de flexión en el borde', 'Flexión de los dos ejes en la esquina más descomprimida.',
          [f"\\sigma_M = \\frac{{|M_z|}}{{S_z}} + \\frac{{|M_y|}}{{S_y}} = \\frac{{{fm(abs(r['Mz']), 3)}\\cdot10^6}}{{{fm(Sz_H, 0)}}}"
           f" + \\frac{{{fm(abs(r['My']), 3)}\\cdot10^6}}{{{fm(Sy_H, 0)}}} = \\boxed{{{fm(sz + sy, 1)}\\MPa}}"],
          'Modelo estructural'),
         ('Relación', 'La sección de contacto queda toda comprimida si $\\sigma_M \\le \\sigma_N$.',
          [f"U = \\frac{{\\sigma_M}}{{\\sigma_N}} = \\frac{{{fm(sz + sy, 1)}}}{{{fm(s0, 1)}}} = \\boxed{{{fm(u, 3)}}}"],
          'Interpretación I-UA4-1')]
    return res(u, f"{fm(sz + sy, 1)} MPa", f"{fm(s0, 1)} MPa", p)


def ch_J7(r):
    N = r['N'] * 1e3
    s = N / A_H + abs(r['Mz']) * 1e6 / Sz_H + abs(r['My']) * 1e6 / Sy_H
    cap = 0.75 * 1.8 * FyW
    u = s / cap
    p = [('Tensión máxima de contacto', 'Axil y flexión del modelo sobre la sección del riel en la junta.',
          [f"\\sigma_{{\\max}} = \\frac{{N}}{{A}} + \\frac{{|M_z|}}{{S_z}} + \\frac{{|M_y|}}{{S_y}} = \\boxed{{{fm(s, 1)}\\MPa}}"],
          'Modelo estructural'),
         ('Resistencia al aplastamiento de superficies terminadas', 'Contacto a tope de los extremos aserrados o fresados del riel.',
          [f"\\phi\\,1{{,}}8F_y^{{w}} = 0{{,}}75\\cdot1{{,}}8\\cdot{fm(FyW, 0)} = \\boxed{{{fm(cap, 1)}\\MPa}}",
           f"U = \\frac{{{fm(s, 1)}}}{{{fm(cap, 1)}}} = \\boxed{{{fm(u, 3)}}}"],
          'AISC 360-22 J7(a), J7-1; M2.6')]
    o = res(u, f"{fm(s, 1)} MPa", f"{fm(cap, 1)} MPa", p, 0.75, r)
    o['pasos'] += limpio(o, r)
    return o


def p_bulon(r):
    Vb, Tb, Tz, TT = fuerzas_bulon(r)
    return [('Fuerzas del bulón más cargado', 'Grupo de 3 bulones por lado, método elástico respecto del baricentro (Sección~\\ref{sec:dem}).',
             [f"V_b = k_V|V_y| = {fm(kV, 3)}\\cdot{fm(abs(r['Vy']), 2)} = \\boxed{{{fm(Vb / 1e3, 2)}\\kN}}",
              f"T_b = k_V|V_z| + \\frac{{|T|}}{{n_b\\,c_T}} = {fm(kV, 3)}\\cdot{fm(abs(r['Vz']), 2)} + "
              f"\\frac{{{fm(abs(r['T']), 3)}\\cdot10^3}}{{3\\cdot{fm(c_T, 0)}}} = \\boxed{{{fm(Tb / 1e3, 2)}\\kN}}"],
             'Interpretación I-UA4-6')]


def ch_corte(r):
    Vb = fuerzas_bulon(r)[0]
    cap = phi_v * Fnv * Ab * ns
    u = Vb / cap
    p = p_bulon(r) + [('Resistencia al corte', 'Dos planos de corte, roscas no excluidas (N).',
                       [f"\\phi R_n = \\phi F_{{nv}} A_b n_s = 0{{,}}75\\cdot{fm(Fnv, 0)}\\cdot{fm(Ab, 1)}\\cdot2 = \\boxed{{{fm(cap / 1e3, 1)}\\kN}}",
                        f"U = \\frac{{V_b}}{{\\phi R_n}} = \\frac{{{fm(Vb / 1e3, 2)}}}{{{fm(cap / 1e3, 1)}}} = \\boxed{{{fm(u, 3)}}}"],
                       'AISC 360-22 J3.7, J3-1, t.J3.2')]
    o = res(u, f"{fm(Vb / 1e3, 1)} kN", f"{fm(cap / 1e3, 1)} kN", p, phi_v, r)
    o['pasos'] += limpio(o, r)
    return o


def ch_trac(r):
    Tb = fuerzas_bulon(r)[1]
    cap = phi_t * Fnt * Ab
    u = Tb / cap
    p = p_bulon(r) + [('Resistencia a tracción', 'Área nominal del vástago.',
                       [f"\\phi R_n = \\phi F_{{nt}} A_b = 0{{,}}75\\cdot{fm(Fnt, 0)}\\cdot{fm(Ab, 1)} = \\boxed{{{fm(cap / 1e3, 1)}\\kN}}",
                        f"U = \\frac{{T_b}}{{\\phi R_n}} = \\frac{{{fm(Tb / 1e3, 2)}}}{{{fm(cap / 1e3, 1)}}} = \\boxed{{{fm(u, 3)}}}"],
                       'AISC 360-22 J3.7, J3-1, t.J3.2')]
    o = res(u, f"{fm(Tb / 1e3, 1)} kN", f"{fm(cap / 1e3, 1)} kN", p, phi_t, r)
    o['pasos'] += limpio(o, r)
    return o


def ch_inter(r):
    Vb, Tb = fuerzas_bulon(r)[:2]
    frv = Vb / (ns * Ab)
    Fp = min(1.3 * Fnt - Fnt / (phi_v * Fnv) * frv, Fnt)
    cap = phi_t * Fp * Ab
    u = Tb / cap
    p = p_bulon(r) + [('Tensión de tracción modificada por el corte', 'Corte medio por plano en el área nominal.',
                       [f"f_{{rv}} = \\frac{{V_b}}{{n_s A_b}} = {fm(frv, 1)}\\MPa",
                        f"F'_{{nt}} = 1{{,}}3F_{{nt}} - \\frac{{F_{{nt}}}}{{\\phi F_{{nv}}}}f_{{rv}} \\le F_{{nt}} \\Rightarrow F'_{{nt}} = \\boxed{{{fm(Fp, 0)}\\MPa}}"],
                       'AISC 360-22 J3.8, J3-3a'),
                      ('Interacción', 'Tracción del bulón contra la resistencia reducida.',
                       [f"\\phi R_n = 0{{,}}75\\cdot{fm(Fp, 0)}\\cdot{fm(Ab, 1)} = {fm(cap / 1e3, 1)}\\kN,\\quad U = \\frac{{{fm(Tb / 1e3, 2)}}}{{{fm(cap / 1e3, 1)}}} = \\boxed{{{fm(u, 3)}}}"],
                       'AISC 360-22 J3-2')]
    o = res(u, f"{fm(Tb / 1e3, 1)} kN", f"{fm(cap / 1e3, 1)} kN", p, phi_t, r)
    o['pasos'] += limpio(o, r)
    return o


def ch_desliz(r):
    Vb, Tb = fuerzas_bulon(r)[:2]
    ksc = max(1 - Tb / (Du * F_pre * 1), 0)
    cap = 1.0 * mu * Du * hf * F_pre * ns * ksc
    u = Vb / cap
    p = p_bulon(r) + [('Reducción por tracción', 'La tracción externa descomprime las chapas.',
                       [f"k_{{sc}} = 1 - \\frac{{T_b}}{{D_u F_p n_b}} = 1 - \\frac{{{fm(Tb / 1e3, 2)}}}{{{fm(Du, 2)}\\cdot{fm(F_pre / 1e3, 0)}\\cdot1}} = \\boxed{{{fm(ksc, 3)}}}"],
                       'AISC 360-22 J3.10, J3-5a; Interpretación I-UA4-4'),
                      ('Resistencia al deslizamiento', 'Agujero normal, superficies clase A, dos planos de rozamiento.',
                       [f"\\phi R_n = \\phi\\,\\mu D_u h_f F_p n_s k_{{sc}} = 1{{,}}00\\cdot{fm(mu, 2)}\\cdot{fm(Du, 2)}\\cdot1{{,}}0\\cdot{fm(F_pre / 1e3, 0)}\\cdot2\\cdot{fm(ksc, 3)} = \\boxed{{{fm(cap / 1e3, 1)}\\kN}}",
                        f"U = \\frac{{V_b}}{{\\phi R_n}} = \\frac{{{fm(Vb / 1e3, 2)}}}{{{fm(cap / 1e3, 1)}}} = \\boxed{{{fm(u, 3)}}}"],
                       'AISC 360-22 J3.9, J3-4; Supuesto S-UA4-2')]
    o = res(u, f"{fm(Vb / 1e3, 1)} kN", f"{fm(cap / 1e3, 1)} kN", p, 1.0, r)
    o['pasos'] += limpio(o, r)
    return o


def aplast(t, Fu, lc):
    return min(2.4 * d_b * t * Fu, 1.2 * lc * t * Fu)


def ch_aplast(r, pieza):
    Vb = fuerzas_bulon(r)[0]
    if pieza == 'w':
        t, Fu, lc, nom = tw, FuW, lim_web - dhw / 2, 'alma del riel'
        lc_txt = f"l_c = (h/2 - t_f) - d_h/2 = {fm(lim_web, 0)} - {fm(dhw / 2, 0)}"
    else:
        c = CH[pieza]; t, Fu, lc, nom = c['t'], c['Fu'], e_v - dhP / 2, c['nom']
        lc_txt = f"l_c = e_v - d_h/2 = {fm(e_v, 0)} - {fm(dhP / 2, 0)}"
    Rb, Rt = 2.4 * d_b * t * Fu, 1.2 * lc * t * Fu
    cap = 0.75 * min(Rb, Rt)
    u = Vb / cap
    p = p_bulon(r) + [(f'Aplastamiento y desgarro en {nom}', 'Fuerza vertical del bulón hacia el borde más cercano; deformación en servicio considerada. El bulón entrega todo $V_b$ a esta chapa (lado seguro).',
                       [f"{lc_txt} = {fm(lc, 1)}\\mm",
                        f"R_n = \\min(2{{,}}4\\,d\\,t\\,F_u;\\ 1{{,}}2\\,l_c\\,t\\,F_u) = \\min({fm(Rb / 1e3, 1)};\\ {fm(Rt / 1e3, 1)}) = {fm(min(Rb, Rt) / 1e3, 1)}\\kN",
                        f"\\phi R_n = 0{{,}}75\\cdot{fm(min(Rb, Rt) / 1e3, 1)} = \\boxed{{{fm(cap / 1e3, 1)}\\kN}},\\quad U = \\frac{{{fm(Vb / 1e3, 2)}}}{{{fm(cap / 1e3, 1)}}} = \\boxed{{{fm(u, 3)}}}"],
                       'AISC 360-22 J3.11a, J3-6a, J3-6c')]
    o = res(u, f"{fm(Vb / 1e3, 1)} kN", f"{fm(cap / 1e3, 1)} kN", p, 0.75, r)
    o['pasos'] += limpio(o, r)
    return o


def chapa_esf(r, pz):
    c = CH[pz]; t = c['t']
    V = abs(r['Vy']) * 1e3 * t / SUMT
    Mip = abs(r['Vy']) * 1e3 * sc * t / SUMT
    Mop = abs(r['Vz']) * 1e3 * sc * t ** 3 / SUMT3
    tauT = abs(r['T']) * 1e6 * t / J_pl
    return V, Mip, Mop, tauT


def ch_chapa_corte(r):
    best = None
    for pz in ('P', 'R'):
        c = CH[pz]; t = c['t']
        V, _, _, tauT = chapa_esf(r, pz)
        tau_g = V / (hp * t) + tauT
        tau_n = V / ((hp - (c['dh'] + 2)) * t) + tauT
        u1 = tau_g / (1.0 * 0.6 * c['Fy']); u2 = tau_n / (0.75 * 0.6 * c['Fu'])
        u = max(u1, u2)
        if best is None or u > best[0]:
            best = (u, pz, V, tauT, tau_g, tau_n, u1, u2)
    u, pz, V, tauT, tau_g, tau_n, u1, u2 = best
    c = CH[pz]; t = c['t']
    p = [(f'Corte en la chapa {pz}', 'Corte vertical de la junta repartido entre P y R según su espesor (I-UA4-5), más el corte de la torsión.',
          [f"V^{{{pz}}} = |V_y|\\frac{{t^{{{pz}}}}}{{t^P + t^R}} = {fm(abs(r['Vy']), 2)}\\cdot\\frac{{{fm(t, 2)}}}{{{fm(SUMT, 2)}}} = {fm(V / 1e3, 2)}\\kN,\\quad"
           f" \\tau_T = \\frac{{|T|\\,t^{{{pz}}}}}{{J}} = {fm(tauT, 1)}\\MPa",
           f"\\tau_g = \\frac{{V^{{{pz}}}}}{{h\\,t^{{{pz}}}}} + \\tau_T = {fm(tau_g, 1)}\\MPa,\\quad \\tau_n = \\frac{{V^{{{pz}}}}}{{(h - d_h - 2)\\,t^{{{pz}}}}} + \\tau_T = {fm(tau_n, 1)}\\MPa"],
          'Interpretación I-UA4-5; AISC 360-22 B4.3b'),
         ('Fluencia y rotura por corte', 'Sección bruta en la junta y sección neta en el primer agujero.',
          [f"U_y = \\frac{{\\tau_g}}{{1{{,}}00\\cdot0{{,}}6F_y}} = \\frac{{{fm(tau_g, 1)}}}{{{fm(0.6 * c['Fy'], 1)}}} = {fm(u1, 3)},\\quad"
           f" U_u = \\frac{{\\tau_n}}{{0{{,}}75\\cdot0{{,}}6F_u}} = \\frac{{{fm(tau_n, 1)}}}{{{fm(0.45 * c['Fu'], 1)}}} = {fm(u2, 3)}",
           f"U = \\boxed{{{fm(u, 3)}}}"],
          'AISC 360-22 J4.2, J4-3, J4-4')]
    phi = 1.0 if u1 >= u2 else 0.75
    o = res(u, f"{fm(max(tau_g, tau_n), 1)} MPa", '---', p, phi, r)
    o['cap'] = f"{fm((0.6 * c['Fy']) if u1 >= u2 else 0.45 * c['Fu'], 1)} MPa"
    o['pasos'] += limpio(o, r)
    return o


def ch_chapa_flex(r, neta=False):
    best = None
    for pz in ('P', 'R'):
        c = CH[pz]; t = c['t']
        _, Mip, Mop, _ = chapa_esf(r, pz)
        dh = c['dh'] + 2 if neta else 0.0
        F = c['Fu'] if neta else c['Fy']; ph = 0.75 if neta else 0.90
        Zip = t * (hp ** 2 - dh ** 2) / 4
        Zop = (hp - dh) * t ** 2 / 4
        Mn_ip, Mn_op = F * Zip, F * Zop
        u = Mip / (ph * Mn_ip) + Mop / (ph * Mn_op)
        if best is None or u > best[0]:
            best = (u, pz, Mip, Mop, Zip, Zop, Mn_ip, Mn_op, F, ph)
    u, pz, Mip, Mop, Zip, Zop, Mn_ip, Mn_op, F, ph = best
    c = CH[pz]; t = c['t']
    lt = 70.0 * hp / tP ** 2; lim = 0.08 * E / FyP
    p = [(f'Momentos en la chapa {pz}', 'Corte de la junta por la excentricidad $e$ hasta el baricentro del grupo; en el plano se reparte por espesor y fuera del plano por $t^3$ (I-UA4-5).',
          [f"M_{{ip}}^{{{pz}}} = |V_y|\\,e\\,\\frac{{t^{{{pz}}}}}{{\\Sigma t}} = {fm(Mip / 1e6, 3)}\\kNm,\\quad M_{{op}}^{{{pz}}} = |V_z|\\,e\\,\\frac{{(t^{{{pz}}})^3}}{{\\Sigma t^3}} = {fm(Mop / 1e6, 3)}\\kNm"],
          'Interpretación I-UA4-5, I-UA4-6')]
    if not neta:
        p.append(('Pandeo lateral de la chapa P', 'Tramo libre entre los primeros bulones de cada lado: $L_b = 70$~mm.',
                  [f"\\frac{{L_b h}}{{t^2}} = \\frac{{70\\cdot{fm(hp, 0)}}}{{{fm(tP, 2)}^2}} = {fm(lt, 1)} \\le \\frac{{0{{,}}08E}}{{F_y}} = {fm(lim, 1)} \\Rightarrow \\text{{no aplica}}"],
                  'AISC 360-22 F11.2(a)'))
        ref = 'AISC 360-22 F11-1 ($Z = th^2/4 \\le 1{,}5F_yS$), H1-1b ($P_r = 0$)'
        tit = 'Fluencia por flexión'
    else:
        ref = 'AISC 360-22 J4.5; Interpretación I-UA4-9; H1-1b ($P_r = 0$)'
        tit = 'Rotura por flexión en la sección neta del primer agujero'
    p.append((tit, 'Interacción lineal de los dos momentos.',
              [f"Z_{{ip}} = {fm(Zip, 0)}\\,\\mathrm{{mm^3}},\\ Z_{{op}} = {fm(Zop, 0)}\\,\\mathrm{{mm^3}},\\quad \\phi M_{{n,ip}} = {fm(ph * Mn_ip / 1e6, 3)}\\kNm,\\ \\phi M_{{n,op}} = {fm(ph * Mn_op / 1e6, 3)}\\kNm",
               f"U = \\frac{{M_{{ip}}}}{{\\phi M_{{n,ip}}}} + \\frac{{M_{{op}}}}{{\\phi M_{{n,op}}}} = \\boxed{{{fm(u, 3)}}}"], ref))
    o = res(u, 'interacción', '1,00', p, ph, r)
    o['pasos'] += limpio(o, r)
    return o


# ------------------------------------------------------------------ control ISO 5049-1
def iso_friccion(r):
    Vb, Tb = fuerzas_bulon(r)[:2]
    nu = r['nu']; nT = NU_T[r['caso']]
    Ts, Ns = Vb / nu, Tb / nu
    Ta = (F_pre - Ns) * mu * ns / nT
    u = Ts / Ta
    n = (F_pre - Ns) * mu * ns / Ts if Ts else 99
    p = p_bulon(r) + [('Fuerzas de servicio', 'Las combinaciones traen $\\nu$; la ISO compara cargas sin $\\nu$ con $\\nu_T$ propio.',
                       [f"T_s = V_b/\\nu = {fm(Ts / 1e3, 2)}\\kN,\\quad N_s = T_b/\\nu = {fm(Ns / 1e3, 2)}\\kN"], 'ISO 5049-1 t.5; Decisión interna D-66'),
                      ('Fuerza transmisible por rozamiento', f'Dos superficies, $\\mu = {fm(mu, 2)}$ (t.12), $\\nu_T = {fm(nT, 2)}$ (t.13).',
                       [f"T_a = \\frac{{(F - N_s)\\,\\mu\\,n}}{{\\nu_T}} = \\frac{{({fm(F_pre / 1e3, 0)} - {fm(Ns / 1e3, 2)})\\cdot{fm(mu, 2)}\\cdot2}}{{{fm(nT, 2)}}} = \\boxed{{{fm(Ta / 1e3, 1)}\\kN}}",
                        f"U = \\frac{{T_s}}{{T_a}} = \\boxed{{{fm(u, 3)}}},\\quad n = \\frac{{(F-N_s)\\mu n}}{{T_s}} = \\boxed{{{fm(n, 2)}}}"],
                       'ISO 5049-1 §6.3.1, §6.3.2, t.12–t.14')]
    return dict(dcr=u, dem=f"{fm(Ts / 1e3, 1)} kN", cap=f"{fm(Ta / 1e3, 1)} kN", pasos=p, n=n)


def iso_Na(r):
    Tb = fuerzas_bulon(r)[1]
    Ns = Tb / r['nu']
    Na = 0.12 * Rp02 * As / (r['nu'] * phi_el)
    u = Ns / Na
    p = p_bulon(r) + [('Tracción adicional admisible', f'Largo de apriete $l_g = t^P + t^w + t_{{ar}} = {fm(lg, 1)}$~mm, $l_g/d = {fm(lg / d_b, 2)}$, $\\phi_{{el}} = {fm(phi_el, 3)}$ (t.15).',
                       [f"N_a = \\frac{{0{{,}}12R_{{p0,2}}A_s}}{{\\nu_a\\phi_{{el}}}} = \\frac{{0{{,}}12\\cdot{fm(Rp02, 0)}\\cdot{fm(As, 0)}}}{{{fm(r['nu'], 2)}\\cdot{fm(phi_el, 3)}}} = \\boxed{{{fm(Na / 1e3, 1)}\\kN}}",
                        f"U = \\frac{{N_s}}{{N_a}} = \\frac{{{fm(Ns / 1e3, 2)}}}{{{fm(Na / 1e3, 1)}}} = \\boxed{{{fm(u, 3)}}}"],
                       'ISO 5049-1 §6.3.2, t.15; Interpretación I-UA4-10')]
    return dict(dcr=u, dem=f"{fm(Ns / 1e3, 1)} kN", cap=f"{fm(Na / 1e3, 1)} kN", pasos=p, n=r['nu'] / u if u else 99)


def iso_chapa(r):
    best = None
    for pz in ('P', 'R'):
        c = CH[pz]; t = c['t']
        V, Mip, Mop, tauT = chapa_esf(r, pz)
        s = Mip / (t * hp ** 2 / 6) + Mop / (hp * t ** 2 / 6)
        tau = 1.5 * V / (hp * t) + tauT
        scp = math.sqrt(s ** 2 + 3 * tau ** 2)
        u = scp / c['Fy']
        if best is None or u > best[0]:
            best = (u, pz, s, tau, scp)
    u, pz, s, tau, scp = best
    p = [(f'Tensión de comparación en la chapa {pz}', 'Flexión de los dos ejes en la esquina y corte máximo (1,5 veces el medio) más torsión, en la junta; valores $\\times\\nu$.',
          [f"\\sigma = {fm(s, 1)}\\MPa,\\quad \\tau = {fm(tau, 1)}\\MPa,\\quad \\sigma_{{cp}} = \\sqrt{{\\sigma^2 + 3\\tau^2}} = \\boxed{{{fm(scp, 1)}\\MPa}}",
           f"U = \\frac{{\\sigma_{{cp}}}}{{R_{{p0,2}}}} = \\frac{{{fm(scp, 1)}}}{{{fm(CH[pz]['Fy'], 0)}}} = \\boxed{{{fm(u, 3)}}}"],
          'ISO 5049-1 §5.3; Decisión interna D-66')]
    return dict(dcr=u, dem=f"{fm(scp, 1)} MPa", cap=f"{fm(CH[pz]['Fy'], 0)} MPa", pasos=p, n=r['nu'] / u if u else 99)


ESTATICOS = [
    ('desc', 'Contacto a tope: sección sin descompresión', ch_descomp, 'AISC'),
    ('J7', 'Contacto a tope: aplastamiento de los extremos', ch_J7, 'AISC'),
    ('corte', 'Bulón: corte', ch_corte, 'AISC'),
    ('trac', 'Bulón: tracción', ch_trac, 'AISC'),
    ('inter', 'Bulón: tracción y corte combinados', ch_inter, 'AISC'),
    ('desliz', 'Bulón: deslizamiento', ch_desliz, 'AISC'),
    ('apl_w', 'Aplastamiento y desgarro: alma del riel', lambda r: ch_aplast(r, 'w'), 'AISC'),
    ('apl_P', 'Aplastamiento y desgarro: chapa P', lambda r: ch_aplast(r, 'P'), 'AISC'),
    ('apl_R', 'Aplastamiento y desgarro: chapa R', lambda r: ch_aplast(r, 'R'), 'AISC'),
    ('ch_v', 'Chapas: corte', ch_chapa_corte, 'AISC'),
    ('ch_m', 'Chapas: flexión en la sección bruta', ch_chapa_flex, 'AISC'),
    ('ch_mn', 'Chapas: flexión en la sección neta', lambda r: ch_chapa_flex(r, True), 'AISC'),
    ('iso_T', 'Control ISO: rozamiento del bulón', iso_friccion, 'ISO'),
    ('iso_N', 'Control ISO: tracción adicional del bulón', iso_Na, 'ISO'),
    ('iso_ch', 'Control ISO: tensión de comparación en las chapas', iso_chapa, 'ISO'),
]


def gobierna(recs, f, excl=None):
    best = None
    for r in recs:
        if excl and r['pos'] == excl:
            continue
        o = f(r)
        if best is None or o['dcr'] > best[0]['dcr']:
            best = (o, r)
    return best


# ------------------------------------------------------------------ AISC J1.4(b)
def j14(recs, Pu):
    T = 0.5 * Pu
    out = {}
    # (1) bulones a corte: el axil se reparte por igual entre los 3 bulones (J3.7, nota)
    cap_b = phi_v * Fnv * Ab * ns
    out['b'] = dict(dcr=T / n_b / cap_b, dem=f"{fm(T / n_b / 1e3, 1)} kN", cap=f"{fm(cap_b / 1e3, 1)} kN",
                    pasos=[('Corte del bulón', 'Tracción requerida repartida entre los 3 bulones de un lado.',
                            [f"V_b = \\frac{{0{{,}}5P_u}}{{n_b}} = \\frac{{{fm(T / 1e3, 1)}}}{{3}} = {fm(T / 3e3, 1)}\\kN,\\quad \\phi R_n = {fm(cap_b / 1e3, 1)}\\kN,\\quad U = \\boxed{{{fm(T / 3 / cap_b, 3)}}}"],
                            'AISC 360-22 J1.4(b)(1), J3.7')])
    # aplastamiento del alma (hacia el extremo del riel)
    lcw = [s_b[0] - dhw / 2] + [s_b[i] - s_b[i - 1] - dhw for i in range(1, n_b)]
    Rw = [min(0.75 * aplast(tw, FuW, l), cap_b) for l in lcw]
    out['w'] = dict(dcr=T / sum(Rw), dem=f"{fm(T / 1e3, 1)} kN", cap=f"{fm(sum(Rw) / 1e3, 1)} kN",
                    pasos=[('Aplastamiento y desgarro del alma (grupo)', 'Fuerza hacia el extremo del riel; resistencia del grupo = suma de las resistencias efectivas de cada bulón.',
                            [f"l_c = {'; '.join(fm(l, 0) for l in lcw)}\\mm",
                             f"\\Sigma\\phi R_n = {' + '.join(fm(x / 1e3, 1) for x in Rw)} = \\boxed{{{fm(sum(Rw) / 1e3, 1)}\\kN}},\\quad U = \\frac{{{fm(T / 1e3, 1)}}}{{{fm(sum(Rw) / 1e3, 1)}}} = \\boxed{{{fm(T / sum(Rw), 3)}}}"],
                            'AISC 360-22 J3.11a, J3.7 (nota)')])
    # chapas P y R: aplastamiento, tracción, bloque de corte (reparto por espesor, I-UA4-5)
    best = {}
    for pz in ('P', 'R'):
        c = CH[pz]; t = c['t']; Ti = T * t / SUMT
        lcp = [e_ext - dhP / 2] + [s_b[i] - s_b[i - 1] - dhP for i in range(1, n_b)]
        Rp = [min(0.75 * aplast(t, c['Fu'], l), cap_b) for l in lcp]
        ty, tu = 0.9 * c['Fy'] * hp * t, 0.75 * c['Fu'] * (hp - (c['dh'] + 2)) * t
        dn = c['dh'] + 2
        Agv = (Lp / 2 - s_b[0]) * t; Anv = (Lp / 2 - s_b[0] - (n_b - 0.5) * dn) * t; Ant = (e_v - dn / 2) * t
        Rbs = 0.75 * (min(0.6 * c['Fu'] * Anv, 0.6 * c['Fy'] * Agv) + c['Fu'] * Ant)
        for k, cap, tit, eq, ref in (
                ('apl', sum(Rp), f'Aplastamiento y desgarro de la chapa {pz} (grupo)',
                 [f"T^{{{pz}}} = 0{{,}}5P_u\\frac{{t^{{{pz}}}}}{{\\Sigma t}} = {fm(Ti / 1e3, 1)}\\kN,\\quad l_c = {'; '.join(fm(l, 0) for l in lcp)}\\mm,\\quad \\Sigma\\phi R_n = {fm(sum(Rp) / 1e3, 1)}\\kN"],
                 'AISC 360-22 J3.11a; Interpretación I-UA4-5'),
                ('tr', min(ty, tu), f'Tracción de la chapa {pz}',
                 [f"\\phi R_n = \\min(0{{,}}9F_yht;\\ 0{{,}}75F_u(h-d_h-2)t) = \\min({fm(ty / 1e3, 1)};\\ {fm(tu / 1e3, 1)}) = {fm(min(ty, tu) / 1e3, 1)}\\kN"],
                 'AISC 360-22 J4.1, J4-1, J4-2; D3 (t.D3.1 caso 1, $U = 1$)'),
                ('bs', Rbs, f'Bloque de corte de la chapa {pz}',
                 [f"A_{{gv}} = {fm(Agv, 0)},\\ A_{{nv}} = {fm(Anv, 0)},\\ A_{{nt}} = {fm(Ant, 0)}\\mmc,\\quad U_{{bs}} = 1",
                  f"\\phi R_n = 0{{,}}75[\\min(0{{,}}6F_uA_{{nv}};\\ 0{{,}}6F_yA_{{gv}}) + U_{{bs}}F_uA_{{nt}}] = {fm(Rbs / 1e3, 1)}\\kN"],
                 'AISC 360-22 J4.3, J4-5')):
            u = Ti / cap
            if k not in best or u > best[k]['dcr']:
                best[k] = dict(dcr=u, dem=f"{fm(Ti / 1e3, 1)} kN", cap=f"{fm(cap / 1e3, 1)} kN",
                               pasos=[(tit, 'Tracción requerida de la chapa según su espesor.', eq + [f"U = \\frac{{{fm(Ti / 1e3, 1)}}}{{{fm(cap / 1e3, 1)}}} = \\boxed{{{fm(u, 3)}}}"], ref)])
    out.update({'ch_' + k: v for k, v in best.items()})
    # bloque de corte del alma (franja de los agujeros hacia el extremo del riel)
    Lv = s_b[-1] + dhw / 2
    Agv = 2 * Lv * tw
    Rbs = 0.75 * min(0.6 * FuW * Agv, 0.6 * FyW * Agv)
    out['w_bs'] = dict(dcr=T / Rbs, dem=f"{fm(T / 1e3, 1)} kN", cap=f"{fm(Rbs / 1e3, 1)} kN",
                       pasos=[('Bloque de corte del alma', 'Arrancamiento de la franja de los agujeros: dos planos de corte tangentes a los agujeros hasta el extremo del riel; plano de tracción nulo (ancho del agujero).',
                               [f"A_{{gv}} = A_{{nv}} = 2\\,(s_3 + d_h/2)\\,t^w = 2\\cdot{fm(Lv, 0)}\\cdot{fm(tw, 1)} = {fm(Agv, 0)}\\mmc,\\quad A_{{nt}} = 0",
                                f"\\phi R_n = 0{{,}}75\\min(0{{,}}6F_uA_{{nv}};\\ 0{{,}}6F_yA_{{gv}}) = \\boxed{{{fm(Rbs / 1e3, 1)}\\kN}},\\quad U = \\boxed{{{fm(T / Rbs, 3)}}}"],
                               'AISC 360-22 J4.3, J4-5')])
    # sección neta del riel (D3, t.D3.1 caso 2): medio HEB sin radios de acuerdo (lado seguro)
    b1 = bf / 2 - tw / 2
    A1, x1 = 2 * b1 * tf, tw / 2 + b1 / 2
    A2, x2 = (hH - 2 * tf) * tw / 2, tw / 4
    xb = (A1 * x1 + A2 * x2) / (A1 + A2)
    l = s_b[-1] - s_b[0]
    U = 1 - xb / l
    An = A_H - (dhw + 2) * tw
    Rr = min(0.9 * FyW * A_H, 0.75 * FuW * An * U)
    out['riel'] = dict(dcr=T / Rr, dem=f"{fm(T / 1e3, 1)} kN", cap=f"{fm(Rr / 1e3, 1)} kN",
                       pasos=[('Sección neta del riel', 'El axil entra solo por el alma: retraso de cortante con la excentricidad del medio perfil.',
                               [f"\\bar x = {fm(xb, 1)}\\mm,\\quad l = {fm(l, 0)}\\mm,\\quad U = 1 - \\bar x/l = {fm(U, 3)},\\quad A_n = A - (d_h+2)t^w = {fm(An, 0)}\\mmc",
                                f"\\phi R_n = \\min(0{{,}}9F_yA;\\ 0{{,}}75F_uA_nU) = \\boxed{{{fm(Rr / 1e3, 1)}\\kN}},\\quad U = \\boxed{{{fm(T / Rr, 3)}}}"],
                               'AISC 360-22 D3, t.D3.1 caso 2; J4.1')])
    return out


def j14b2(Pu):
    H = 0.02 * Pu
    xs = sorted({round(x) for x in (-63.0, 63.0)})
    L = xs[1] - xs[0]
    V, M = H / 2, H * L / 4
    F = V / n_b + (M + V * sc) * rmax / Sr2
    cv, ct = phi_v * Fnv * Ab * ns, phi_t * Fnt * Ab
    return dict(H=H, L=L, V=V, M=M, F=F, dcr_v=F / cv, dcr_t=F / ct, cv=cv, ct=ct)


# ------------------------------------------------------------------ barrido de rosca
def barrido():
    ASN = math.pi * d_b * 7 / 8                       # mm²/mm de engrane (perfil básico, d nominal)
    Le = tR + min(L_fuera, 0.0) - 2 * P_rosca          # largo dentro de R menos un paso de entrada y uno de punta
    Rstr = 0.6 * FuR * ASN * Le
    Fb = As * Rm_max
    u = Fb / Rstr
    u_ap = (F_pre) / (0.75 * Rstr)
    return dict(ASN=ASN, Le=Le, Rstr=Rstr, Fb=Fb, dcr=u, u_ap=u_ap)


# ------------------------------------------------------------------ separaciones y bordes
def distancias():
    filas = []
    def f(nom, val, lim, tipo, ref):
        u = lim / val if tipo == 'min' else val / lim if tipo == 'max' else 0.0
        filas.append((nom, val, lim, tipo, u, ref))
    f('Separación entre bulones', s_b[1] - s_b[0], 8 / 3 * d_b, 'min', 'J3.4')
    f('Luz libre entre agujeros', s_b[1] - s_b[0] - dhP, d_b, 'min', 'J3.4')
    f('Borde vertical de P y R', e_v, 26.0, 'min', 'J3.5, t.J3.4M')
    f('Borde extremo de P y R', e_ext, 26.0, 'min', 'J3.5, t.J3.4M')
    f('Extremo del riel al primer bulón', s_b[0], 26.0, 'min', 'J3.5, t.J3.4M')
    f('Borde máximo en P ($12t \\le 150$)', e_ext, min(12 * tP, 150), 'max', 'J3.6')
    f('Borde máximo en el alma ($12t \\le 150$)', s_b[0], min(12 * tw, 150), 'max', 'J3.6')
    f('Separación máxima ($24t \\le 300$)', 2 * s_b[0], min(24 * tw, 300), 'max', 'J3.6(a)')
    f('Agujero de P y del alma (normal para M20)', dhP, 22.0, 'igual', 't.J3.3M')
    return filas


# ------------------------------------------------------------------ control informativo sin contacto
def sin_contacto(recs, excl=None):
    best = None
    for r in recs:
        if excl and r['pos'] == excl:
            continue
        if best is None or r['N'] > best['N']:
            best = r
    r = best
    N = r['N'] * 1e3
    Vh = N / n_b
    Vb = math.hypot(Vh, fuerzas_bulon(r)[0])
    cap_b = phi_v * Fnv * Ab * ns
    lcw = [s_b[1] - s_b[0] - dhw, s_b[2] - s_b[1] - dhw, 1e9]
    Rw = sum(min(0.75 * aplast(tw, FuW, l), cap_b) for l in lcw)
    ksc = 1.0
    Rs = mu * Du * hf * F_pre * ns
    Ta = F_pre * mu * ns / NU_T[r['caso']]
    return dict(r=r, N=N, corte=Vb / cap_b, apl=N / Rw, desl=Vb / Rs, iso=(Vb / r['nu']) / Ta, Rw=Rw)


# ------------------------------------------------------------------ fatiga (V19_V2, caso I ÷ 1,5)
def estaciones_riel(d, z):
    out = []
    for m, (i, j, s) in d['M'].items():
        if s != '1_Larguero HEB120':
            continue
        pi, pj = np.array(d['N'][i]), np.array(d['N'][j])
        if abs(pi[2] - z) > 1 or abs(pi[1] - 2200) > 1 or max(abs(pi[0]), abs(pj[0])) > 3000:
            continue
        for k in range(5):
            x = pi[0] + (pj[0] - pi[0]) * k / 4
            out.append((x, m, k))
    return sorted(out)


def fatiga():
    puntos = {}
    for pos in risa.POS:
        d = risa.corrida(pos, 'V19_V2')
        ix = {c: j for j, c in enumerate(d['LC'])}
        for m, zl in (('M641', -750.0), ('M643', 750.0)):
            est = estaciones_riel(d, zl)
            for lc in range(8, 18):
                v = d['E'][(lc, m, 'J')] / 1.5
                r = dict(N=v[0], Vy=v[1], Vz=v[2], T=v[3], My=v[4], Mz=v[5], nu=1.0)
                for pz in ('P', 'R'):
                    c = CH[pz]; t = c['t']
                    V, Mip, Mop, tauT = chapa_esf(r, pz)
                    sip = r['Vy'] * 1e3 * sc * t / SUMT / (t * hp ** 2 / 6)
                    sop = r['Vz'] * 1e3 * sc * t ** 3 / SUMT3 / (hp * t ** 2 / 6)
                    for a in (1, -1):
                        for b in (1, -1):
                            puntos.setdefault((f'ch{pz}', m, a, b), []).append((pos, a * sip + b * sop, lc))
                    tV = r['Vy'] * 1e3 * t / SUMT / (hp * t); tT = r['T'] * 1e6 * t / J_pl
                    for a in (1, -1):
                        puntos.setdefault((f'tau{pz}', m, a, 0), []).append((pos, tV + a * tT, lc))
                # alma del riel en los agujeros: estaciones que encierran cada agujero (Supuesto S-PN1)
                An = A_H - dhw * tw
                for xh in (-155, -95, -35, 35, 95, 155):
                    xs = [e for e in est]
                    izq = max([e for e in xs if e[0] <= xh], key=lambda e: e[0])
                    der = min([e for e in xs if e[0] >= xh], key=lambda e: e[0])
                    for (xe, mm, k) in (izq, der):
                        s = d['S'][mm][ix[lc], k] / 1.5
                        sig = -s[0] * 1e3 / An - abs(s[5]) * 1e6 * (dhw / 2) / Iz_H - abs(s[4]) * 1e6 * (tw / 2) / Iy_H
                        puntos.setdefault(('alma', m, xh, (mm, k)), []).append((pos, sig, lc))
    out = {}
    for k, ser in puntos.items():
        fam = k[0][:-1] if k[0][:2] in ('ch', 'ta') else k[0]
        for excl in (None, RCD):
            s = np.array([v for p, v, _ in ser if p != excl])
            lcs = [c for p, _, c in ser if p != excl]
            capf = (lambda kp, sm: verif.tau_D(kp)) if fam == 'tau' else (lambda kp, sm: SD_W1)
            smax, sotro, kap, i = B.ciclo_lc(s, lcs, capf)   # batch por combinación
            if fam == 'tau':
                adm = verif.tau_D(kap)
            else:
                adm = SD_W1
            u = abs(smax) / adm
            key = (fam, excl)
            if key not in out or u > out[key]['dcr']:
                out[key] = dict(dcr=u, smax=smax, sotro=sotro, kap=kap, adm=adm, punto=k)
    return out


# ------------------------------------------------------------------ main
def main():
    recs = registros()
    R = {}
    for k, tit, f, norma in ESTATICOS:
        o, r = gobierna(recs, f)
        o35, r35 = gobierna(recs, f, RCD)
        R[k] = dict(tit=tit, o=o, r=r, dcr35=o35['dcr'], norma=norma)
    Pu = max(r['N'] for r in recs) * 1e3
    Pu35 = max(r['N'] for r in recs if r['pos'] != RCD) * 1e3
    rPu = max(recs, key=lambda r: r['N'])
    J = j14(recs, Pu); J35 = j14(recs, Pu35)
    J2 = j14b2(Pu); J2_35 = j14b2(Pu35)
    BR = barrido()
    DI = distancias()
    SC = sin_contacto(recs); SC35 = sin_contacto(recs, RCD)
    FA = fatiga()
    # equilibrio del grupo (control)
    fv = [1 / n_b + sc * r_ / Sr2 for r_ in ri]
    eq_F = sum(fv); eq_M = sum(f_ * r_ for f_, r_ in zip(fv, ri))
    assert abs(eq_F - 1) < 1e-9 and abs(eq_M - sc) < 1e-9
    datos = dict(geom=dict(tR=tR, tP=tP, hp=hp, Lp=Lp, dhP=dhP, dhR=dhR, dhw=dhw, tw=tw, bf=bf, hH=hH, tf=tf, r=r_f,
                           s_b=s_b, L_fuera=L_fuera, rcP=rcP),
                 estatica={k: dict(dcr=v['o']['dcr'], dcr35=v['dcr35'], pos=v['r']['pos'], lc=v['r']['lc'], m=v['r']['m'])
                           for k, v in R.items()},
                 J14={k: dict(dcr=v['dcr'], dcr35=J35[k]['dcr']) for k, v in J.items()},
                 J14b2=dict(dcr_v=J2['dcr_v'], dcr_t=J2['dcr_t']), barrido=BR,
                 sin_contacto={k: SC[k] for k in ('corte', 'apl', 'desl', 'iso')},
                 fatiga={f"{k[0]}|{k[1]}": dict(dcr=v['dcr'], smax=v['smax'], sotro=v['sotro'], kap=v['kap'], adm=v['adm'])
                         for k, v in FA.items()}, Pu=Pu, Pu35=Pu35)
    json.dump(datos, open(AQUI / 'datos.json', 'w'), indent=1, ensure_ascii=False, default=float)
    if '--sin-memoria' not in sys.argv:
        import memoria
        memoria.escribir(locals())
    return locals()


if __name__ == '__main__':
    main()
