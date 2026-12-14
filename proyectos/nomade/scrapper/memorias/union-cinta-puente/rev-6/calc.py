"""Unión cinta–puente, memoria Rev. 6: verificaciones ISO 5049-1 (control y fatiga) con RISA V19_V2 y V19_Roz.
Geometría: STEP UCP Fijo y Móvil y DXF de corte del deslizante (espesores.py). Ver build.py.
"""
import gzip, json, math as m
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
DAT = HERE.parent / 'rev-4'          # datos de RISA y curvas: los de la Rev. 4, sin copiar

# ------------------------------------------------------------------ materiales, límites
fy, E = 235.0, 200000.0
nu = {'I': 1.5, 'II': 1.33, 'III': 1.2}
s_lim, t_lim = fy, fy/m.sqrt(3)
fy_t = 205.0                                     # tubos sin costura IRAM-IAS U 500-218 grado I, t.2 (D-94): poste, TS, cartelas, cubrejuntas, calce
s_lim_t, t_lim_t = fy_t, fy_t/m.sqrt(3)
w_lim = min(113*1.5, 127*1.33, 141*1.2)          # ISO t.10, Fe 360, filete, ×ν
wc_lim = min(130*1.5, 145*1.33, 163*1.2)
b_tau, b_bear = min(80*1.5, 90*1.33, 100*1.2), min(160*1.5, 180*1.33, 200*1.2)   # ISO t.11, no calibrados 4.6 (= 5.6 en τ_s y σ_L)
Ta = 33.2e3                                      # ISO t.14, M20 10.9, μ 0,3, caso I
FEXX = 480.0                                     # E70 (Fede 10/12: 70 ksi = 482,6 MPa; 480 del lado seguro). S-U09 cerrado
phi_b, phi_w = 0.90, 0.60                        # CIRSOC 301-2018 F.1 y Tabla J.2.5
CV = json.load(open(DAT / 'curvas_iso5049_t20_t21.json'))
SD_TUBO = fy_t/1.5                               # techo de la t.21 para el tubo grado I: σa del caso I = R_p0,2/1,5 (ISO §5.3; la t.21 rotula Fe 360 = 160 = t.6) (D-101)
def sD(det, k, tr=True, tubo=False):
    v = float(np.interp(k, CV['kappa'], CV[f"C_{'t' if tr else 'c'}_{det}"]))
    return min(v, SD_TUBO) if tubo else v
tDw_m1, tDp_m1 = 56.0, 65.0                      # t.24 clase C, κ = −1 (Rev. 3)

# ------------------------------------------------------------------ datos RISA V2
import os as _os
ROZ = _os.environ.get('DATOS') == 'V19_Roz'          # corrida de prueba con el caso Rozamiento en RISA (10/12)
_S = '_roz' if ROZ else ''
_RUN = 'V19_Roz' if ROZ else 'V2'
PF = json.load(gzip.open(DAT / f'postes_v2{_S}.json.gz', 'rt'))
IF = json.load(gzip.open(DAT / f'iface_v2{_S}.json.gz', 'rt'))
TS = json.load(open(DAT / f'ts_global_v2{_S}.json'))
FIX = {'M306', 'M308'}
GR = {'I': range(8, 18), 'II': range(18, 54), 'III': range(54, 69)}
LC_U = range(8, 69)
if ROZ:   # caso II con rozamiento en RISA: LC 18–53 (+1,33) y 97–132 (−1,33)
    GR['II'] = list(range(18, 54)) + list(range(97, 133)); LC_U = list(range(8, 69)) + list(range(97, 133))
caso = lambda lc: next(g for g, r in GR.items() if lc in r)
def risa(g, est, lcs=LC_U):
    for r, d in PF.items():
        for p, e in d.items():
            if (p in FIX) != (g == 'fijo'): continue
            for s in est:
                for lc in lcs:
                    v = e[s][str(lc)]
                    yield [v[0]*1e3, v[1]*1e3, v[2]*1e3, v[3]*1e6, v[4]*1e6, v[5]*1e6], (r, p, s, lc)
def gov(g, est, f, lcs=LC_U):
    return max(((f(v), v, w) for v, w in risa(g, est, lcs)), key=lambda t: t[0])
def iface(g, f, lcs=LC_U):
    """max f sobre la fuerza de interfaz [Fx, Fy, Fz] (N), con su ubicación."""
    return max(((f([c*1e3 for c in IF[r][p][str(lc)]]), (r, p, lc)) for r in IF for p in IF[r]
                if (p in FIX) == (g == 'fijo') for lc in lcs), key=lambda t: t[0])
donde = lambda w: f"{w[1]}, LC {w[-1]}, corrida {w[0].replace('_', ' ')}" + (f", est. {w[2]}" if len(w) == 4 else "")

# ------------------------------------------------------------------ geometría (STEP 9 dic)
tp, bp = 6.35, 80.0
A_p, I_p = 1769.4, 1.550e6; S_p = I_p/40            # 80×80×6,35, r = 2t (Rev. 3, S18-1)
fl = 54.6                                           # parte plana de cada frente (80 − 2·12,7)
h_as = 197.3                                        # cara inferior del asiento sobre el TS
Lch, Hch = 200.0, 80.0                              # chapa vertical
TC = 6.35                                           # calce (STEP 10/12): la UPN apoya 6,35 sobre el asiento
e_c = (TC + Hch)/2                                  # resultante del contacto repartido UPN–chapa, de la cara del calce al borde superior (S-U11)
h_b = 50.0                                          # eje de los bulones sobre el asiento (STEP 10/12: 1,5 d bajo el borde superior)
EB = lambda g: max((TC + Hch)/2, h_b) if g == 'fijo' else (TC + Hch)/2   # brazo de F_t: fijo, el peor de empuje/retroceso; deslizante, solo empuje (retroceso a la grapa)
l_vol = (Lch - bp)/2                                # voladizo del asiento fuera del poste: 60
a6 = 0.707*6   # D-102: filete mínimo 6 donde el espesor lo permite
from espesores import TAS, TCV, PULG
OPC = {'A': dict(t=12.7, b_as=94.0, w_in=6, w_out=6, e_v=31.35,   # fijo: ½″; asiento 94 (STEP); W7 = 6 (ceja 9,8: el 8 se come la arista)
            txt='½″, asiento 94'),                                      # e_v = 30,85 (plano medio de la chapa) + 0,5 (centro del calce)
       'C': dict(t=TCV, t_as=TAS, b_as=94.0, w_in=6, w_out=6, e_v=24.5 + TCV/2 + 0.5,   # deslizante (espesores.py); e_v: cara interior de la chapa a 24,5 + t/2 + 0,5 (S-U14)
            txt=f'chapa {PULG[TCV]}, asiento {PULG[TAS]}')}

from pasos_tex import L, paso, B, MPa, N_, Nmm, mm, mm2, mm3, mm4, kN, risa as _risa
C = []
def add(id_, grupo, titulo, ref, eq, U, nota='', tipo='estática', Uc=None, lc=None, opc=None, nu_=None, pasos=None, rz=None, que=''):
    cs = caso(lc) if lc else None
    n_ = nu_ or (nu[cs] if cs else 1.2)
    FS = (round(1/U, 2) if tipo == 'fatiga' else round(n_/U, 2)) if U > 0 else None
    C.append(dict(id=id_, grupo=grupo, titulo=titulo, ref=ref, eq=eq, U=round(U, 3), Uc=None if Uc is None else round(Uc, 3),
                  nota=nota, tipo=tipo, caso=cs, lc=lc, nu=n_, nu_cota=cs is None and nu_ is None, FS=FS, opc=opc,
                  pasos=pasos or [], rz=rz, que=que))

# ================================================================== ESTÁTICA, piezas comunes
for id_, nm, g in (('S1', 'fijo', 'fijo'), ('S2', 'deslizante', 'desl')):
    s, v, w = gov(g, '12', lambda v: abs(v[0])/A_p + (abs(v[4]) + abs(v[5]))/S_p)
    Mu = abs(v[4]) + abs(v[5])
    add(id_, 'Poste 80×80×6,35', f'Poste {nm}: flexión biaxial en la base', 'ISO 5049-1 §5.3, t.6',
        f'N = {v[0]/1e3:.2f} kN; My = {v[4]/1e6:.3f}; Mz = {v[5]/1e6:.3f} kN·m (×ν). σ = |N|/A + (|My|+|Mz|)/S = {s:.1f} MPa ≤ 205',
        s/s_lim_t, f'RISA {_RUN} ({donde(w)}). Esquina: las dos flexiones suman (cota).', lc=w[3])

fle = min(fl, 80/2)    # AISC 360-22 t.K5.1: con β > 0,85, B_e/2 ≤ B_b/4 → B_e ≤ 40 por frente (K1-1 da 59,1)
Iw = 2*(a6*fle)*40**2 + 2*(2*a6)*(105**3 - 50**3)/3      # frentes + 2 cartelas G10: filete de 55 sobre el TS (de 50 a 105 del eje; despunte 10)
Aw = 2*a6*fle + 2*(2*a6)*55
def _s3(v):
    N, Mt = abs(v[0]), abs(v[4])
    sw = N/Aw + Mt*105/Iw; tw = abs(v[2])/(2*2*a6*55)
    swf = N/Aw + Mt*40/Iw; twH = abs(v[1])/(2*a6*fle)
    return max(m.sqrt(sw**2 + 2*tw**2), m.sqrt(swf**2 + 2*twH**2)), sw, tw, swf, twH
swcp, v3, w3 = gov('fijo', '12', lambda v: _s3(v)[0])
fr3 = max(m.hypot(*_s3(v3)[1:3]), m.hypot(*_s3(v3)[3:5]))
_CART3 = m.hypot(*_s3(v3)[1:3]) >= m.hypot(*_s3(v3)[3:5])     # el paso de S3 muestra el punto que gobierna (cartela o frente)
add('S3', 'Soldaduras', 'Grupo de filetes poste–TS (frentes + cartelas G10, filetes de 55), fijo', 'ISO 5049-1 §6.1, t.10 · CIRSOC 301 t.J.2.5',
    f'I_w = {Iw/1e6:.2f}e6 mm⁴; A_w = {Aw:.0f} mm²; σ_wcp = {swcp:.1f} MPa ≤ {w_lim:.1f}', swcp/w_lim,
    f'RISA {_RUN} ({donde(w3)}). Cartelas G10 (STEP: 65×65, despunte 10, chaflán 32,5) con filete 6 doble de 55 sobre el TS; frentes filete 6. S3, S6, S8 y S8b se verifican en el fijo, que gobierna (deslizante: S3 ≈ 0,12, F_c ≈ 6 kN).', lc=w3[3],
    Uc=fr3/(phi_w*0.6*FEXX),
    que='Los filetes que unen el poste del fijo a la TS (dos frentes y las dos cartelas G10) toman la carga axial, el momento y el corte de la base del poste.',
    rz=_risa(v3, w3, _RUN),
    pasos=[paso('Propiedades del grupo de filetes', 'Área e inercia de las gargantas: frentes de filete 6 con su largo efectivo $B_e$ = 40 (AISC 360-22 t.K5.1: con $\\beta$ = 1, $B_e \\le B_b/2$; menor que la parte plana de 54,6) y cartelas con filete 6 doble de 55, entre 50 y 105 del eje.',
                r'a_6 &= 0{,}707\,w_6 = 0{,}707\cdot 6 = %s%s' % (L(a6, 2), mm),
                r'A_w &= 2\,a_6\,B_e + 2\,(2\,a_6)\,55 = 2\cdot%s\cdot%s + 4\cdot%s\cdot 55 = %s%s' % (L(a6, 2), L(fle), L(a6, 2), L(Aw, 0), mm2),
                r'I_w &= 2\,a_6\,B_e\,40^2 + 2\,(2\,a_6)\,\frac{105^3-50^3}{3} = %s%s' % (L(Iw/1e6, 3), r'\times10^{6}' + mm4),
                ref='AISC 360-22 J2.4; grupo elástico de líneas'),
           paso('Tensión en la garganta del extremo de la cartela', 'Normal por la carga axial y el momento del poste, y corte de la cartela; se suman como vector.',
                *((r'f_n &= \frac{|N|}{A_w}+\frac{|M_y|\,105}{I_w} = \frac{%s}{%s}+\frac{%s\cdot105}{%s} = %s%s' % (L(abs(v3[0]), 0), L(Aw, 0), L(abs(v3[4]), 0), L(Iw, 0), L(_s3(v3)[1]), MPa),
                   r'f_v &= \frac{|V_z|}{4\,a_6\,55} = \frac{%s}{4\cdot%s\cdot55} = %s%s' % (L(abs(v3[2]), 0), L(a6, 2), L(_s3(v3)[2]), MPa))
                  if _CART3 else
                  (r'f_n &= \frac{|N|}{A_w}+\frac{|M_y|\,40}{I_w} = \frac{%s}{%s}+\frac{%s\cdot40}{%s} = %s%s' % (L(abs(v3[0]), 0), L(Aw, 0), L(abs(v3[4]), 0), L(Iw, 0), L(_s3(v3)[3]), MPa),
                   r'f_v &= \frac{|V_y|}{2\,a_6\,B_e} = \frac{%s}{2\cdot%s\cdot%s} = %s%s' % (L(abs(v3[1]), 0), L(a6, 2), L(fle, 0), L(_s3(v3)[4]), MPa))),
                r'f_w &= \sqrt{f_n^2+f_v^2} = %s' % B(fr3),
                ref='AISC 360-22 J2.4 (J2-4)')])
Fc, vFc, wFc = gov('fijo', '12', lambda v: (abs(v[0])/Aw + abs(v[4])*77.5/Iw)*(2*a6*55))   # tensión en el centro del filete (77,5) × su área

for id_, nm, g in (('S4', 'fijo', 'fijo'), ('S4b', 'deslizante', 'desl')):
    F, v, w = gov(g, '12', lambda v: abs(v[5])/bp)
    tau = F/(a6*144); sc = F/(50*tp)
    add(id_, 'Soldaduras', f'Cubrejuntas 50×150, {nm}: filete al TS y chapa', 'ISO 5049-1 §6.1, t.10 · §5.3',
        f'F = |Mz|/80 = {F/1e3:.1f} kN; τ_w = F/(a6·144) = {tau:.1f} ≤ {w_lim:.1f}; σ = F/(50·6,35) = {sc:.1f} ≤ 205',
        max(tau/w_lim, sc/s_lim_t), f'RISA {_RUN} ({donde(w)}). Sobre el TS sigue 60 de cubrejunta: borde 50 + 2 × 47.', lc=w[3],
        Uc=tau/(phi_w*0.6*FEXX), rz=_risa(v, w, _RUN),
        que=f'Las dos cubrejuntas 50×150 del poste {nm} toman el momento longitudinal de la base como un par de fuerzas; se verifica su filete a la TS y la chapa.',
        pasos=[paso('Fuerza en cada cubrejunta', 'El momento de la base se reparte en un par de fuerzas, una en cada cara del poste, separadas el ancho del poste.',
                    r'F &= \frac{|M_z|}{b_p} = \frac{%s}{80} = %s' % (L(abs(v[5]), 0), B(F, 0, N_)), ref='Equilibrio'),
               paso('Tensión en el filete de la cubrejunta', 'Filete 6 en contorno de 50 + 2 × 47 = 144 mm sobre la TS.',
                    r'f_w &= \frac{F}{a_6\,l_w} = \frac{%s}{%s\cdot144} = %s' % (L(F, 0), L(a6, 2), B(tau)), ref='AISC 360-22 J2.4'),
               paso('Tensión en la chapa de la cubrejunta', 'Sección de la chapa 50 × 6,35 a tracción o compresión.',
                    r'f &= \frac{F}{50\,t_c} = \frac{%s}{50\cdot6{,}35} = %s' % (L(F, 0), B(sc)), ref='AISC 360-22 J4.1')])

tau5 = TS['M306|I-III']['tau']
T5_ = tau5*2*(bp - tp)**2*tp
add('S5', 'TS 80×80×6,35', f'Torsión del TS bajo el poste fijo (Bredt, RISA {_RUN})', 'ISO 5049-1 §5.3',
    f'τ = T/(2 A_m t) = {tau5:.1f} MPa ≤ {t_lim_t:.1f}', tau5/t_lim_t, f'Barra M42, bloque 9, casos I–III (ts_global_v2{_S}.json).',
    que='La TS que recibe el poste fijo se tuerce por el momento del poste; se verifica la pared a corte por torsión.',
    pasos=[paso('Momento torsor de la TS', 'Momento torsor máximo de la barra M42 (TS bajo el poste fijo) que reporta RISA en los casos I a III.',
                r'T &= %s' % B(T5_/1e6, 2, r'\,\mathrm{kN\,m}'), ref='RISA-3D, barra M42'),
           paso('Tensión de corte en la pared', 'Tubo de pared delgada: el corte por torsión es uniforme en la pared (Bredt); $A_m$ es el área encerrada por la línea media.',
                r'\tau &= \frac{T}{2\,A_m\,t},\qquad A_m=(b-t)^2=(80-6{,}35)^2=%s%s' % (L((bp-tp)**2, 0), mm2),
                r'\tau &= \frac{%s}{2\cdot%s\cdot6{,}35} = %s' % (L(T5_, 0), L((bp-tp)**2, 0), B(tau5)), ref='Bredt; AISC 360-22 H3.1')])

def _f_ts(w):
    import lzma as _lz, csv as _cs
    run, p_, s_, lc_ = w; barra = TS[f'{p_}|I-III']['barra']
    f_ = HERE.parents[2] / 'datos-risa' / ('V19_Roz' if ROZ else 'V19_V2') / f'Scrapper_V19_Integrado_{run}.txt.xz'
    ext = {}; lc = m_ = None
    for l in _lz.open(f_, 'rt', errors='replace'):
        if l.count(',') != 15: continue
        r = next(_cs.reader([l], quotechar="'"))
        if r[3] not in ('max', 'min'): continue
        if r[1]: lc, m_ = int(r[1]), r[2]
        if lc == lc_ and m_ == barra: ext[r[3]] = [float(x) for x in r[4:16:2]]
        if len(ext) == 2: break
    mx, mn = ext['max'], ext['min']
    My = max(abs(mx[4]), abs(mn[4]))*1e6; Mz = max(abs(mx[5]), abs(mn[5]))*1e6
    return -(-mx[0]*1e3/1870.71 - (My + Mz)/(1.704e6/40)), barra
f_ts, _barra6 = _f_ts(wFc)
kp = min(1.0, 1 - 0.3*(f_ts/fy_t) - 0.3*(f_ts/fy_t)**2)
Bc, tc, Nc = bp/10, tp/10, 55/10
Rn6 = fy_t*tc**2/(1 - tc/Bc)*(2*Nc/Bc + 4*m.sqrt(1 - tc/Bc))*kp/10
add('S6', 'TS 80×80×6,35', 'Cara del TS bajo la cartela', 'CIRSOC 302-2005 §8.2 (b), ec. 8.2.2',
    f'k_p = {kp:.3f}; R_n = {Rn6:.1f} kN; F_c = {Fc/1e3:.1f} kN ≤ φR_n = {0.95*Rn6:.1f}', Fc/1e3/Rn6,
    f'RISA ({donde(wFc)}). N = 55 (apoyo de la cartela G10 sobre el TS, sin el despunte). f = {f_ts:.1f} MPa: compresión máxima de la barra {_barra6} en la misma corrida y LC (bloque 9, ×ν). Uso sin φ; CIRSOC 302 con φ = 0,95 en la otra columna.', lc=wFc[3],
    Uc=Fc/1e3/(0.95*Rn6), rz=_risa(vFc, wFc, _RUN),
    que='La cartela G10 comprimida apoya sobre la cara superior de la TS; se verifica que esa cara no fluya por flexión ni se perfore.',
    pasos=[paso('Fuerza de la cartela sobre la TS', 'Tensión del grupo de filetes en el centro del filete de la cartela (a 77,5 del eje del poste) por su área.',
                r'F_c &= \Big(\frac{|N|}{A_w}+\frac{|M_y|\,77{,}5}{I_w}\Big)\,2\,a_6\,55 = \Big(\frac{%s}{%s}+\frac{%s\cdot77{,}5}{%s}\Big)\,2\cdot%s\cdot55 = %s' % (L(abs(vFc[0]), 0), L(Aw, 0), L(abs(vFc[4]), 0), L(Iw, 0), L(a6, 2), B(Fc/1e3, 1, kN)),
                ref='Grupo elástico de S3'),
           paso('Reducción por la compresión propia de la TS', 'La pared ya comprimida por la flexión global de la TS resiste menos; $f$ es esa compresión en la misma combinación (barra %s).' % _barra6,
                r'k_p &= 1-0{,}3\,\frac{f}{F_y}-0{,}3\Big(\frac{f}{F_y}\Big)^2 = 1-0{,}3\cdot\frac{%s}{205}-0{,}3\Big(\frac{%s}{205}\Big)^2 = %s' % (L(f_ts), L(f_ts), B(kp, 3, '')),
                ref='CIRSOC 302-2005 §8.2 (b)'),
           paso('Resistencia de la cara por líneas de fluencia', 'Unidades de la norma: $t$, $b$ y $N$ en cm; $F_y$ en MPa; $R_n$ en kN. $N$ = 5,5 cm es el apoyo de la cartela sin el despunte.',
                r'R_n &= \frac{F_y\,t^2}{1-t/b}\Big(\frac{2N}{b}+4\sqrt{1-t/b}\Big)\,k_p\,(10)^{-1}',
                r'&= \frac{205\cdot0{,}635^2}{1-0{,}635/8}\Big(\frac{2\cdot5{,}5}{8}+4\sqrt{1-0{,}635/8}\Big)\,%s\cdot0{,}1 = %s' % (L(kp, 3), B(Rn6, 1, kN)),
                ref='CIRSOC 302-2005 §8.2 (b), ec. 8.2.2')])
Rc, Nb, hc = 2*tp/10, tp/10, (bp - 4*tp)/10
Rn73 = 2*(5*Rc + Nb)*fy_t*tc/10; Rn74 = 0.16*tc**2*(1 + 3*Nb/hc)*m.sqrt(E*fy_t)
Cf, v7, w7 = gov('fijo', '12', lambda v: abs(v[4])/(bp - tp) + abs(v[0])/2)
add('S7', 'TS 80×80×6,35', 'Paredes laterales del TS bajo el frente comprimido del poste', 'CIRSOC 302-2005 §8.1 (b)(2)',
    f'C = {Cf/1e3:.1f} kN; R_n fluencia {Rn73:.1f} / pandeo {Rn74:.1f} kN', max(Cf/1e3/Rn73, Cf/1e3/Rn74),
    f'RISA {_RUN} ({donde(w7)}). Uso sin φ; con φ (0,95 fluencia, 0,70 pandeo) en la otra columna.', lc=w7[3],
    Uc=max(Cf/1e3/(0.95*Rn73), Cf/1e3/(0.70*Rn74)), rz=_risa(v7, w7, _RUN),
    que='El frente comprimido del poste fijo apoya sobre las paredes laterales de la TS; se verifican su fluencia local y su pandeo localizado.',
    pasos=[paso('Fuerza del frente comprimido', 'El momento de la base se toma como un par entre los dos frentes (brazo entre planos medios) más la mitad de la carga axial.',
                r'C &= \frac{|M_y|}{b_p-t_p}+\frac{|N|}{2} = \frac{%s}{80-6{,}35}+\frac{%s}{2} = %s' % (L(abs(v7[4]), 0), L(abs(v7[0]), 0), B(Cf/1e3, 1, kN)), ref='Equilibrio'),
           paso('Fluencia local de las paredes', 'Unidades de la norma: $R = 2t$ (radio exterior), $N = t_p$ (largo de apoyo) y $t$ en cm; $F_y$ en MPa; $R_n$ en kN.',
                r'R_n &= 2\,(5R+N)\,F_y\,t\,(10)^{-1} = 2\,(5\cdot1{,}27+0{,}635)\cdot205\cdot0{,}635\cdot0{,}1 = %s' % B(Rn73, 1, kN),
                ref='CIRSOC 302-2005 §8.1 (b)(2.1), ec. 8.1.3'),
           paso('Pandeo localizado de las paredes', 'Alto plano de la pared $h = b - 4t$; mismas unidades.',
                r'R_n &= 0{,}16\,t^2\Big[1+3\,\frac{N}{h}\Big]\sqrt{E\,F_y} = 0{,}16\cdot0{,}635^2\Big[1+3\,\frac{0{,}635}{%s}\Big]\sqrt{210\,000\cdot205} = %s' % (L(hc, 2), B(Rn74, 1, kN)),
                ref='CIRSOC 302-2005 §8.1 (b)(2.2), ec. 8.1.4')])

b_c = (72.5 + 105 - 2*40)/m.sqrt(2)      # del rincón (40, 40) al chaflán x + y = 177,5 (STEP): 68,9
s_vki = 0.425*m.pi**2*E/(12*(1 - 0.3**2))*(tp/b_c)**2
s_vk = min(s_vki, 192.0)          # t.8 Fe 360 arranca en 192: por encima se toma 192 (cota)
b_ch = 32.5*m.sqrt(2)                 # largo del chaflán (borde libre): 46,0
s_c = Fc/(tp*b_ch)
add('S8', 'Cartelas G10 6,35 (tubo 120×120)', 'Pandeo de la cartela G10 (borde libre: el chaflán)', 'ISO 5049-1 §5.4.1, §5.4.3, t.7, t.8',
    f'b = {b_c:.1f} (esbeltez, rincón–chaflán); σ_vki = {s_vki:.0f} MPa; σ_vk ≥ {s_vk:.0f} (t.8); σ = F_c/(t·46) = {s_c:.1f} (sobre el chaflán)', s_c/s_vk,
    'k = 0,425 (un borde libre). σ_vk tomado como 192 (inicio de la t.8) aunque σ_vki es mayor: cota.', lc=wFc[3], rz=_risa(vFc, wFc, _RUN),
    que='La cartela G10 del fijo trabaja a compresión con un borde libre (el chaflán); se verifica que no pandee.',
    pasos=[paso('Tensión de compresión sobre el borde libre', 'La fuerza de la cartela (paso de la cara de la TS) se reparte en el largo del chaflán, $b_{ch} = 32{,}5\\sqrt2$.',
                r'f_c &= \frac{F_c}{t\,b_{ch}} = \frac{%s}{6{,}35\cdot%s} = %s' % (L(Fc, 0), L(b_ch), B(s_c)), ref='Equilibrio'),
           paso('Ancho que pandea', 'Distancia del rincón soldado (40, 40) al chaflán, medida en el STEP.',
                r'b &= \frac{72{,}5+105-2\cdot40}{\sqrt2} = %s' % B(b_c, 1, mm), ref='STEP 10.03.01.02')])
tcw = Fc/(2*a6*55); scw = 6*Fc*(77.5 - 40)/(2*a6*55**2); ccw = m.sqrt(scw**2 + 2*tcw**2)
add('S8b', 'Soldaduras', 'Filete cartela–poste (6 doble, 55) con la excentricidad de F_c', 'ISO 5049-1 §6.1, t.10',
    f'τ_w = F_c/(2 a6 55) = {tcw:.1f}; σ_w = 6 F_c·37,5/(2 a6 55²) = {scw:.1f}; √(σ² + 2τ²) = {ccw:.1f} ≤ {w_lim:.1f}',
    ccw/w_lim, rz=_risa(vFc, wFc, _RUN),
    que='El filete doble de 6 que une la cartela G10 al poste toma la fuerza de la cartela con su excentricidad respecto del filete.',
    pasos=[paso('Corte en la garganta', 'Fuerza de la cartela repartida en los dos filetes de 55.',
                r'f_v &= \frac{F_c}{2\,a_6\,55} = \frac{%s}{2\cdot%s\cdot55} = %s' % (L(Fc, 0), L(a6, 2), B(tcw)), ref='AISC 360-22 J2.4'),
           paso('Tensión normal por la excentricidad', 'La fuerza actúa a 77,5 del eje del poste y el filete está a 40: brazo 37,5.',
                r'f_n &= \frac{6\,F_c\,37{,}5}{2\,a_6\,55^2} = \frac{6\cdot%s\cdot37{,}5}{2\cdot%s\cdot55^2} = %s' % (L(Fc, 0), L(a6, 2), B(scw)), ref='Flexión de la línea de filete'),
           paso('Tensión combinada en la garganta', 'Se toma $\\sqrt{f_n^2+2f_v^2}$, mayor que la resultante $\\sqrt{f_n^2+f_v^2}$: lado seguro.',
                r'f_w &= \sqrt{f_n^2+2\,f_v^2} = \sqrt{%s^2+2\cdot%s^2} = %s' % (L(scw), L(tcw), B(ccw)), ref='ISO 5049-1 §6.1')],
    nota='F_c con su excentricidad: resultante a 77,5 del eje del poste, filete a 40 (M = F_c·37,5). Modelo elástico de línea sin fuerza horizontal en W2 (cota; con el par horizontal entre W2 y el filete el uso baja a ≈ 0,30). Gobierna el fijo: en los deslizantes F_c ≈ 6 kN.', lc=wFc[3], Uc=ccw/(phi_w*0.6*FEXX))

# Cartela G10 en la línea de soldadura (revisión independiente, D-102): con filete doble de 6 la garganta (2·4,24) supera t_d de la chapa
td_c = tp; Mc8 = Fc*37.5; sc8 = 6*Mc8/(td_c*55**2); tc8 = Fc/(td_c*55); vm8 = m.sqrt(sc8**2 + 3*tc8**2)
add('S8c', 'Cartela G10', 'Cartela G10 en la línea de soldadura: flexión y corte', 'ISO 5049-1 §5.3',
    f'F_c = {Fc/1e3:.2f} kN; M = F_c·37,5 = {Mc8/1e6:.3f} kN·m; σ = 6M/(t·55²) = {sc8:.1f}; τ = F_c/(t·55) = {tc8:.1f}; √(σ² + 3τ²) = {vm8:.1f} ≤ {s_lim_t:.0f}',
    vm8/s_lim_t, rz=_risa(vFc, wFc, _RUN),
    que='La cartela G10 (6,35, cortada del tubo) recibe la fuerza $F_c$ con su excentricidad; la sección de la chapa a lo largo de la soldadura al poste resiste la flexión y el corte.',
    pasos=[paso('Esfuerzos en la sección', 'Sección de la cartela en la línea del filete al poste: 55 de alto y 6,35 de espesor nominal (control ISO, como en los demás chequeos ISO de chapa); brazo 77,5 − 40 = 37,5.',
                r'M &= F_c\cdot37{,}5 = %s\cdot37{,}5 = %s' % (L(Fc, 0), B(Mc8/1e6, 3, r'\,\mathrm{kN\,m}')), ref='Equilibrio'),
           paso('Tensiones', 'Flexión elástica y corte medio en la sección de la chapa.',
                r'\sigma &= \frac{6\,M}{t_d\,55^2} = %s,\qquad \tau = \frac{F_c}{t_d\,55} = %s' % (B(sc8), B(tc8)), ref='Resistencia de materiales'),
           paso('Tensión de comparación', 'Von Mises contra el límite de fluencia del tubo grado I (esfuerzos ×ν, Decisión interna D-65).',
                r'\sigma_v &= \sqrt{\sigma^2+3\,\tau^2} = %s \le %s' % (B(vm8), L(s_lim_t, 0)), ref='ISO 5049-1 §5.3')],
    nota='Gobierna el fijo (F_c de S8b). La AISC 360-22 la verifica en aisc_union.py con F11 (plástico, Z/S = 1,5 ≤ 1,6) y J4.2.')
Iw2, Lw2 = 2*fl*40**2 + 2*fl**3/12, 4*fl
rp2 = m.hypot(40, fl/2); Jw2 = 2*Iw2
W10 = {'fijo': 6, 'desl': 6}   # D-102: filete asiento–poste 6 en los 22 apoyos (reemplaza el 5 de los deslizantes de D-69)
def _s10(v, w=6):
    aw = 0.707*w
    M = abs(v[4]) + abs(v[5])
    st_ = (-v[0]/Lw2 + M*40/Iw2)/aw; sc_ = (v[0]/Lw2 + M*40/Iw2)/aw
    tv = (m.hypot(v[1], v[2])/Lw2 + abs(v[3])*rp2/Jw2)/aw
    return max(m.sqrt(st_**2 + 2*tv**2)/w_lim, m.sqrt(sc_**2 + 2*tv**2)/wc_lim), st_, sc_, tv
for id_, nm, g in (('S10', 'fijo', 'fijo'), ('S10b', 'deslizante', 'desl')):
    U10, v, w = gov(g, '45', lambda v: _s10(v, W10[g])[0])
    _, st_, sc_, tv = _s10(v, W10[g])
    add(id_, 'Soldaduras', f'Filete asiento–poste ({W10[g]}, contorno), {nm}', 'ISO 5049-1 §6.1, t.10',
        f'σ_w,t = {st_:.1f}; σ_w,c = {sc_:.1f}; τ_w = {tv:.1f} MPa', U10, f'RISA {_RUN} ({donde(w)}); máx. est. 4–5 (cota).', lc=w[3],
        Uc=m.hypot(max(abs(st_), abs(sc_)), tv)/(phi_w*0.6*FEXX), rz=_risa(v, w, _RUN),
        que=f'El filete de {W10[g]} que une el asiento con la cabeza del poste {nm} transmite todos los esfuerzos de la punta del poste.',
        pasos=[paso('Propiedades del contorno de filete', 'Cuatro lados planos de largo $l_f$ = 54,6 (80 menos las esquinas), tratados como líneas a 40 del eje.',
                    r'L_w &= 4\,l_f = %s%s,\qquad I_w = 2\,l_f\,40^2+2\,\frac{l_f^3}{12} = %s%s' % (L(Lw2), mm, L(Iw2, 0), mm3),
                    r'J_w &= 2\,I_w = %s%s,\qquad r = \sqrt{40^2+(l_f/2)^2} = %s%s,\qquad a = 0{,}707\cdot%d = %s%s' % (L(Jw2, 0), mm3, L(rp2), mm, W10[g], L(0.707*W10[g], 2), mm),
                    ref='Grupo elástico de líneas'),
               paso('Tensión normal en la garganta', 'Carga axial más los dos momentos, sumados en la esquina más cargada (lado seguro).',
                    r'f_n &= \Big(\frac{|N|}{L_w}+\frac{(|M_y|+|M_z|)\,40}{I_w}\Big)\frac1a = \Big(\frac{%s}{%s}+\frac{%s\cdot40}{%s}\Big)\frac1{%s} = %s' % (L(abs(v[0]), 0), L(Lw2), L(abs(v[4])+abs(v[5]), 0), L(Iw2, 0), L(0.707*W10[g], 2), B(max(abs(st_), abs(sc_)))),
                    ref='AISC 360-22 J2.4'),
               paso('Corte en la garganta', 'Corte de la punta del poste más la torsión, en el punto más alejado.',
                    r'f_v &= \Big(\frac{\sqrt{V_y^2+V_z^2}}{L_w}+\frac{|T|\,r}{J_w}\Big)\frac1a = \Big(\frac{%s}{%s}+\frac{%s\cdot%s}{%s}\Big)\frac1{%s} = %s' % (L(m.hypot(v[1], v[2]), 0), L(Lw2), L(abs(v[3]), 0), L(rp2), L(Jw2, 0), L(0.707*W10[g], 2), B(tv)),
                    ref='AISC 360-22 J2.4'),
               paso('Resultante en la garganta', 'Suma vectorial de las dos tensiones.',
                    r'f_w &= \sqrt{f_n^2+f_v^2} = %s' % B(m.hypot(max(abs(st_), abs(sc_)), tv)), ref='AISC 360-22 J2.4 (J2-4)')])

# Fijo: filete asiento–poste de 6 en TODO el perímetro del 80×80 (partes planas + 4 esquinas R 12,7, cara exterior),
# propuesta 10/12 por el rozamiento. Grupo de líneas elástico por puntos, misma fórmula que S10 (σ por N, M_y, M_z; τ por V y T).
def _perim(rc=12.7, n=60):
    pts = []; c = 40 - rc
    for k in np.linspace(-c, c, n):
        pts += [(k, 40.0), (k, -40.0), (40.0, k), (-40.0, k)]
    for cy, cz, a0 in ((c, c, 0), (-c, c, 90), (-c, -c, 180), (c, -c, 270)):
        for a in np.linspace(a0, a0 + 90, 16)[1:-1]:
            pts.append((cy + rc*m.cos(m.radians(a)), cz + rc*m.sin(m.radians(a))))
    P = np.array(pts); Lw = 4*2*c + 2*m.pi*rc
    return P, Lw/len(P), Lw
_PP, _dP, _LP = _perim()
_Iyp = (_PP[:, 1]**2).sum()*_dP; _Izp = (_PP[:, 0]**2).sum()*_dP; _Ipp = _Iyp + _Izp; _rmx = np.hypot(_PP[:, 0], _PP[:, 1]).max()
def _s10p(v, a=0.707*6):
    best = 0
    for sy in (1, -1):
        for sz in (1, -1):
            sw = (-v[0]/_LP + sy*v[4]*_PP[:, 1]/_Iyp + sz*v[5]*_PP[:, 0]/_Izp)/a
            tv = (m.hypot(v[1], v[2])/_LP + abs(v[3])*_rmx/_Ipp)/a
            best = max(best, m.sqrt(sw.max()**2 + 2*tv**2)/w_lim, m.sqrt(sw.min()**2 + 2*tv**2)/wc_lim)
    return best
U10p, v, w = gov('fijo', '45', _s10p)
def _s10p_det(v, a=0.707*6):
    best = (0,)
    for sy in (1, -1):
        for sz in (1, -1):
            sw = (-v[0]/_LP + sy*v[4]*_PP[:, 1]/_Iyp + sz*v[5]*_PP[:, 0]/_Izp)/a
            tv = (m.hypot(v[1], v[2])/_LP + abs(v[3])*_rmx/_Ipp)/a
            for s_, lim in ((sw.max(), w_lim), (sw.min(), wc_lim)):
                if m.sqrt(s_**2 + 2*tv**2)/lim > best[0]: best = (m.sqrt(s_**2 + 2*tv**2)/lim, s_, tv)
    return best
_, sP, tP = _s10p_det(v); assert abs(_ - U10p) < 1e-9
add('S10P', 'Soldaduras', 'Filete asiento–poste del fijo: 6 en todo el perímetro (con esquinas)', 'ISO 5049-1 §6.1, t.10',
    f'L_w = {_LP:.0f} mm; a = 4,24; N = {v[0]/1e3:.2f} kN; M_y = {v[4]/1e6:.3f}; M_z = {v[5]/1e6:.3f} kN·m (×ν)', U10p,
    f'RISA ({donde(w)}). Filete 6 en todo el perímetro, solo en los 2 fijos.', lc=w[3],
    Uc=m.sqrt(sP**2 + 2*tP**2)/(phi_w*0.6*FEXX), rz=_risa(v, w, _RUN),   # la tensión real del punto que gobierna (puede ser el comprimido)
    que='En los fijos el filete asiento–poste es de 6 en todo el perímetro del poste, esquinas incluidas; se verifica con su geometría real.',
    pasos=[paso('Propiedades del contorno', 'Perímetro del poste 80×80 con esquinas de radio 12,7, discretizado en %d puntos.' % len(_PP),
                r'L_w &= %s%s,\quad I_y = %s%s,\quad I_z = %s%s,\quad r_{max} = %s%s' % (L(_LP, 0), mm, L(_Iyp, 0), mm3, L(_Izp, 0), mm3, L(_rmx), mm),
                ref='Grupo elástico de líneas'),
           paso('Tensiones en el punto más cargado', 'Normal por carga axial y momentos; corte por cortes y torsión; $a = 0{,}707\\cdot6 = 4{,}24$.',
                r'f_n &= \Big(-\frac{N}{L_w}\pm\frac{M_y\,z}{I_y}\pm\frac{M_z\,y}{I_z}\Big)\frac1a = %s' % B(abs(sP)),
                r'f_v &= \Big(\frac{\sqrt{V_y^2+V_z^2}}{L_w}+\frac{|T|\,r_{max}}{I_y+I_z}\Big)\frac1a = %s' % B(tP), ref='AISC 360-22 J2.4'),
           paso('Tensión combinada en la garganta', 'Se toma $\\sqrt{f_n^2+2f_v^2}$, mayor que la resultante: lado seguro.',
                r'f_w &= \sqrt{f_n^2+2\,f_v^2} = \sqrt{%s^2+2\cdot%s^2} = %s' % (L(abs(sP)), L(tP), B(m.sqrt(sP**2 + 2*tP**2))), ref='ISO 5049-1 §6.1')])
Fup, wup = iface('desl', lambda F: -F[1])          # LC 8–68 (casos I–III); 69–93 son de vuelco (revisión indep.)
add('S13', 'Bulones', 'Bulón deslizante M20 4.6 (D-82): corte y aplastamiento', 'ISO 5049-1 §6.2.2, t.11',
    f'F_up = {Fup/1e3:.2f} kN; τ = {Fup/245:.1f} ≤ {b_tau:.0f}; σ_L = F_up/(20·7) = {Fup/(20*7.0):.1f} ≤ {b_bear:.0f}',
    max(Fup/245/b_tau, Fup/(20*7.0)/b_bear), f'Levantamiento máximo de los deslizantes, LC 8–68 ({donde(wup)}). Aplastamiento en la parte más delgada: alma de la UPN 140 (7; la chapa es de ½″); acero de la UPN según S-U06.', lc=wup[2])
Fr13, wr13 = iface('desl', lambda F: abs(F[2]))
sz_lim = min(100*1.5, 113*1.33, 125*1.2)          # ISO t.11, σ_z de la clase 4.6 (D-82)
add('S13t', 'Bulones', 'Bulón deslizante: tracción por el retroceso de F_t (S-U16)', 'ISO 5049-1 §6.2.2, t.11',
    f'F_t = {Fr13/1e3:.2f} kN (×ν); σ_z = F_t/A_s = {Fr13/245:.1f} ≤ {sz_lim:.0f}', Fr13/245/sz_lim,
    f'{donde(wr13)}. Sentido de empuje desconocido: se toma |F_t| completo como tracción. Corte (levantamiento) y tracción no coinciden en la misma dirección; la t.11 no da interacción.', lc=wr13[2])
sap = Fup*22/4/(80*6.35**2/6)
add('S14', 'Bulones', 'Arandela redonda Ø84×6,35 sobre el ovalado (D-82, D-85)', 'ISO 5049-1 §5.3', f'σ = {sap:.1f} ≤ 235', sap/s_lim,
    'Chapa de 6,35 del tubo 120×120 (D-82). CIRSOC 301-2018 J.3.2 (leída 11/12): con bulón común (4.6) la arandela solo tiene que cubrir el óvalo; el mínimo de 8 mm rige para bulones de alta resistencia (D-82). Redonda Ø84 cortada a láser (D-85): sin orientación, no puede girar y destapar la colisa; radio 42 ≥ 39 = 50 − 11. Ancho de la sección: 80, menor que la cuerda del Ø84 al borde del óvalo (81), del lado seguro.')
Hf, wH = iface('fijo', lambda F: abs(F[0]))
# Bulones del fijo (revisión indep. 10/12, hallazgo 2): 2 M20 10.9 pretensados a ±60 (STEP UCP Fijo), a 40 sobre el asiento.
# Esfuerzos del extremo superior del poste (bloque 8, est. 5) tal como los da RISA: el par en el plano del alma (M_z) y la
# fuerza longitudinal (V_y) se toman todos por los 2 bulones (sin contar el apoyo del ala de la UPN en el asiento: cota);
# M_y y F_t (V_z) traccionan los bulones (F_t con su valor absoluto: cota). ISO 5049-1 §6.3.1 y §6.3.2 (leídos 10/12):
# T = (F − N)·μ·n/ν_T. Por D-66 el esfuerzo ×ν va contra la resistencia sin dividir μ·(F − N): ν (≥ 1,2) reemplaza a ν_T (≤ 1,4).
F_p, mu = 0.7*900*245, 0.3                                   # §6.3.1: σ_F = 0,7 R_p0,2; A_s = 245; t.12 Fe 360 superficies preparadas
PHI_T15, NU_T = 0.40, {'I': 1.4, 'II': 1.25, 'III': 1.1}
def _b15(v, lc):
    cs_ = caso(lc); nu_a = nu[cs_]
    R = m.hypot(abs(v[1])/2, abs(v[5])/120.0); Nb = abs(v[2])/2 + abs(v[4])/h_b/2
    Na = 0.12*900*245/(nu_a*PHI_T15); Ta = (F_p - Na)*mu/NU_T[cs_]
    return max((R/nu_a)/Ta, (Nb/nu_a)/Na), R, Nb, Na, Ta
_c15 = [(_b15(v, w[3])[0], v, w) for v, w in risa('fijo', '5')]
U15, v15, w15 = max(_c15, key=lambda x: x[0])
_, R15, N15, Na15, Ta15 = _b15(v15, w15[3])
add('S15', 'Bulones', 'Bulones del fijo (2 M20 10.9 pretensados): deslizamiento con H, M_z y tracción', 'ISO 5049-1 §6.3.1, §6.3.2, t.12',
    f'V_y = {v15[1]/1e3:.2f} kN; M_z = {v15[5]/1e6:.2f} kN·m; R = √((V_y/2)² + (M_z/120)²) = {R15/1e3:.1f} kN; '
    f'N = |V_z|/2 + |M_y|/(2·{h_b:.0f}) = {N15/1e3:.1f} kN; ν = {nu[caso(w15[3])]}; N_a = 0,12·900·245/(ν·0,40) = {Na15/1e3:.1f} kN; T_a = (F − N_a)·0,3/ν_T = {Ta15/1e3:.1f} kN (§6.3.1, §6.3.2, t.12, t.13, t.15); R/ν = {R15/nu[caso(w15[3])]/1e3:.1f} kN ≤ T_a', U15,
    f'RISA ({donde(w15)}). Todo el par a los bulones (sin el apoyo del ala en el asiento): cota. §6.3.2 al pie de la letra.',
    lc=w15[3], rz=_risa(v15, w15, _RUN),
    que='Los 2 bulones M20 pretensados del fijo (a $\\pm$60 y a 50 sobre el asiento) toman la fuerza longitudinal y el par de la punta del poste por rozamiento.',
    pasos=[paso('Fuerza de corte por bulón', 'La fuerza longitudinal se reparte entre los 2 bulones y el par $M_z$ se toma como un par de fuerzas separadas 120. Todo el par va a los bulones, sin contar el apoyo del ala de la UPN: lado seguro.',
                r'R &= \sqrt{\Big(\frac{|V_y|}{2}\Big)^2+\Big(\frac{|M_z|}{120}\Big)^2} = \sqrt{\Big(\frac{%s}{2}\Big)^2+\Big(\frac{%s}{120}\Big)^2} = %s' % (L(abs(v15[1]), 0), L(abs(v15[5]), 0), B(R15/1e3, 2, kN)), ref='Equilibrio'),
           paso('Tracción por bulón', 'La fuerza transversal y el momento transversal (brazo $h_b$ = 50) traccionan los bulones.',
                r'T_u &= \frac{|V_z|}{2}+\frac{|M_y|}{2\,h_b} = \frac{%s}{2}+\frac{%s}{2\cdot50} = %s' % (L(abs(v15[2]), 0), L(abs(v15[4]), 0), B(N15/1e3, 2, kN)), ref='Equilibrio')])
# deslizantes (Fede 10/12): 1 M20 centrado en una colisa horizontal. RISA libera el extremo del poste deslizante (código 2176):
# M_z en la est. 5 es 0, así que el bulón solo toma el levantamiento. Si apareciera M_z, un solo bulón no tiene par: se exige ~0.
def _b13c():
    best = (0,)
    for r in IF:
        for p in IF[r]:
            if p in FIX: continue
            for lc in LC_U:
                v = PF[r][p]['5'][str(lc)]; up = max(0.0, -IF[r][p][str(lc)][1]*1e3)
                assert abs(v[5]) < 1e-3, f'M_z ≠ 0 en la punta del deslizante {p} LC {lc}: 1 bulón no alcanza'
                R = up
                if R > best[0]: best = (R, v, (r, p, '5', lc), up)
    return best
R13, v13, w13, up13 = _b13c()
v13 = [v13[0]*1e3, v13[1]*1e3, v13[2]*1e3, v13[3]*1e6, v13[4]*1e6, v13[5]*1e6]
add('S13b', 'Bulones', 'Bulón deslizante único (1 M20 centrado): M_z del extremo del poste = 0 en RISA', 'ISO 5049-1 §6.2.2, t.11',
    f'M_z = {v13[5]/1e6:.2f} kN·m (extremo liberado en RISA, todos los deslizantes y LC); R = F_up = {R13/1e3:.2f} kN; τ = {R13/245:.1f} ≤ {b_tau:.0f}; σ_L = R/(20·7) = {R13/(20*7.0):.1f} ≤ {b_bear:.0f}',
    max(R13/245/b_tau, R13/(20*7.0)/b_bear), f'RISA {_RUN} ({donde(w13)}). Bulón a cortante en la colisa: M20 4.6 no calibrado (D-82), ISO t.11.', lc=w13[3])


# Revisión independiente (hallazgo 1): en B y en la L el lado exterior del poste queda bajo la esquina de la L (radio) o al ras:
# no entra el filete 5. Grupo de 3 lados (frente, dorso e interior; partes planas de 54,6), elástico por puntos.
_pts = []
for k in np.linspace(-fl/2, fl/2, 41):
    _pts += [(k, -40.0), (40.0, k), (-40.0, k)]           # (y longitudinal, z transversal): interior z = −40; frente y dorso y = ±40
_pts = np.array(_pts); _ds = fl/41
_c = _pts.mean(0); _d = _pts - _c
_Iy = (_d[:, 1]**2).sum()*_ds; _Iz = (_d[:, 0]**2).sum()*_ds; _Ip = _Iy + _Iz; _L3 = len(_pts)*_ds
def _s10_3(v):
    best = 0
    for sy in (1, -1):                                     # el lado que falta puede ser cualquiera de los dos transversales
        z = sy*_d[:, 1]
        sw = (-v[0]/_L3 + v[4]*z/_Iy + v[5]*_d[:, 0]/_Iz)/a6
        tv = (m.hypot(v[1], v[2])/_L3 + abs(v[3])*np.hypot(_d[:, 0], _d[:, 1]).max()/_Ip)/a6
        for s_ in (sw.max(), -sw.min()):
            lim = w_lim if s_ == sw.max() else wc_lim
            best = max(best, m.sqrt(s_**2 + 2*tv**2)/lim)
    return best
for id_, nm, g in (('S10L', 'fijo', 'fijo'), ('S10bL', 'deslizante', 'desl')):
    U10, v, w = gov(g, '45', _s10_3)
    add(id_, 'Soldaduras', f'Filete asiento–poste en 3 lados (L o 2 chapas 6,35), {nm}', 'ISO 5049-1 §6.1, t.10',
        f'N = {v[0]/1e3:.2f} kN; M_y = {v[4]/1e6:.3f}; M_z = {v[5]/1e6:.3f} kN·m; grupo de 3 lados × 54,6, filete 6', U10,
        f'RISA {_RUN} ({donde(w)}). Sin el lado exterior (esquina de la L): revisión independiente.', lc=w[3], opc='B')

# ================================================================== ESTÁTICA, asiento y chapa vertical por opción
# Fede, 10/12: cada verificación con UNA combinación (corrida, poste, LC): todos los esfuerzos que intervienen salen de esa misma
# combinación, sin sumar máximos de combinaciones distintas. Esfuerzos del poste en el nivel del asiento: se evalúa la est. 4 y la
# est. 5 por separado (cada una completa) y se toma la peor. F_v y F_t son la fuerza apoyo→cinta de esa combinación.
def combos(g):
    for r in IF:
        for p in IF[r]:
            if (p in FIX) != (g == 'fijo'): continue
            for lc in LC_U:
                F = [c*1e3 for c in IF[r][p][str(lc)]]
                for s in '45':
                    v = PF[r][p][s][str(lc)]
                    yield F, [v[0]*1e3, v[1]*1e3, v[2]*1e3, v[3]*1e6, v[4]*1e6, v[5]*1e6], (r, p, s, lc)
Fv = {g: iface(g, lambda F: F[1]) for g in ('fijo', 'desl')}       # solo para el resumen
Ft = {g: iface(g, lambda F: abs(F[2])) for g in ('fijo', 'desl')}
for o, P in OPC.items():
    t = P['t']; ta = P.get('t_as', t); S_ch = Lch*t**2/6; e_v = P.get('e_v', 36.0)
    # Asiento + chapa vertical = sección en L de 200 sobre el poste (soldada en A y B; de una pieza en la L del tubo).
    # M_z (longitudinal) lo lleva la L como viga (S9d) y baja por el filete (S10); los voladizos los tuercen M_y y el peso
    # excéntrico de la cinta (e_v = 36: S-U12). Peso uniforme en los 180 de calce (S-U04).
    b_h, h_v = P['b_as'], Hch
    A1, A2 = b_h*ta, (h_v - ta)*t
    yc = (A1*ta/2 + A2*(ta + (h_v - ta)/2))/(A1 + A2)
    I_L = b_h*ta**3/12 + A1*(yc - ta/2)**2 + t*(h_v - ta)**3/12 + A2*(ta + (h_v - ta)/2 - yc)**2
    S_L = I_L/(h_v - yc); J = (b_h*ta**3 + h_v*t**3)/3; tJ = max(t, ta); Ls = bp - tp
    lev = t + P['w_in']/3 + P['w_out']/3; aI, aO = 0.707*P['w_in'], 0.707*P['w_out']
    def st(F, v):
        q = max(F[1], 0.0)/180.0
        Ma = q*l_vol**2/2; Tw = abs(v[4])/Lch*l_vol + q*l_vol*e_v
        d = dict(q=q, s9=Ma/S_L, tau=Tw*tJ/J, s9d=abs(v[5])/120.0*(60.0 - 40.0)/S_L, s9e=6*q*36.325*37.325/Ls/ta**2, s9f=6*q*e_v/ta**2, Tw=Tw,
                 My=v[4], Mz=v[5], Fv=F[1], Ft=F[2])
        na = P.get('nas', {}).get(g_cur, 1)
        for k_ in ('s9', 'tau', 's9d', 's9e', 's9f'): d[k_] /= na
        d['s9g'] = max(m.sqrt((d['s9'] + d['s9d'])**2 + 3*d['tau']**2), m.sqrt(d['s9f']**2 + 3*d['tau']**2))
        Mv = abs(F[2])*EB(g_cur); d['s11'] = Mv/(S_ch*P.get('nch', {}).get(g_cur, 1))
        sw = Mv/Lch/lev/aI; tv = abs(F[2])/Lch/(aI + aO); d['s12'] = m.sqrt(sw**2 + 2*tv**2); d['s12c'] = m.hypot(sw, tv)
        return d
    for g, nm in (('fijo', 'fijo'), ('desl', 'deslizante')):
        sfx = ('' if g == 'fijo' else 'b') + o
        g_cur = g
        ALL = [(st(F, v), w) for F, v, w in combos(g)]
        def G(k):
            return max(ALL, key=lambda x: x[0][k])
        def RZ(w, d):
            return dict(Fv=d['Fv']/1e3, Ft=d['Ft']/1e3, My=d['My']/1e6, Mz=d['Mz']/1e6, barra=w[1], est=w[2], lc=w[3], corrida=w[0].replace('_', ' '), run=_RUN, iface=True)
        PQ = lambda d: paso('Carga repartida del peso de la cinta', 'La fuerza vertical de la cinta sobre el apoyo se reparte en los 180 mm del calce.',
                            r'q &= \frac{F_v}{180} = \frac{%s}{180} = %s' % (L(d['Fv'], 0), B(d['q'], 2, r'\,\mathrm{N/mm}')), ref='Supuesto S-U04')
        PL = paso('Sección en L del asiento con la chapa vertical', 'El asiento (%s × %s) y la chapa vertical (%s × %s) soldados forman una L; $y_c$ se mide desde la cara inferior del asiento.' % (L(b_h, 0), L(ta, 2), L(h_v, 0), L(t, 2)),
                  r'y_c &= \frac{A_1\,t/2+A_2\,(t+(h-t)/2)}{A_1+A_2} = %s%s,\qquad I_L = %s%s' % (L(yc, 2), mm, L(I_L, 0), mm4),
                  r'S_L &= \frac{I_L}{h-y_c} = \frac{%s}{%s-%s} = %s' % (L(I_L, 0), L(h_v, 0), L(yc, 2), B(S_L, 0, mm3)), ref='Propiedades de sección')
        assert P.get('nas', {}).get(g, 1) == 1 and P.get('nch', {}).get(g, 1) == 1
        def W(w, d):
            return f"{w[1]}, LC {w[3]}, corrida {w[0].replace('_', ' ')}, est. {w[2]}: F_v = {d['Fv']/1e3:.2f} kN, F_t = {d['Ft']/1e3:.2f} kN, M_y = {d['My']/1e6:.3f}, M_z = {d['Mz']/1e6:.3f} kN·m (×ν)"
        d, w = G('s9')
        add('S9' + sfx, f'Asiento {P["txt"]}', f'L asiento + chapa ({nm}): voladizo de 60 a flexión vertical', 'ISO 5049-1 §5.3',
            f'q = F_v/180 = {d["q"]:.1f} N/mm; σ = q·60²/2/S_L = {d["s9"]:.1f} MPa (I_L = {I_L:.0f} mm⁴)', d['s9']/s_lim, W(w, d), lc=w[3], opc=o, rz=RZ(w, d),
            que=f'Cada voladizo de 60 de la L (fuera del poste) se flexiona con el peso de la cinta ({nm}).',
            pasos=[PQ(d), PL, paso('Tensión de flexión en el arranque del voladizo', 'Voladizo de $l$ = 60 con carga repartida.',
                   r'f_b &= \frac{q\,l^2/2}{S_L} = \frac{%s\cdot60^2/2}{%s} = %s' % (L(d['q'], 2), L(S_L, 0), B(d['s9'])), ref='Estática')])
        d, w = G('tau')
        add('S9c' + sfx, f'Asiento {P["txt"]}', f'L asiento + chapa ({nm}): torsión de cada voladizo', 'ISO 5049-1 §5.3',
            f'T = |M_y|/200·60 + q·60·{e_v:.1f} = {d["Tw"]/1e3:.1f} kN·mm; τ = T t/J = {d["tau"]:.1f} ≤ {t_lim:.1f}', d['tau']/t_lim,
            W(w, d) + '. Los dos términos de la misma combinación, sumados en valor absoluto (sentido más desfavorable).', lc=w[3], opc=o, rz=RZ(w, d),
            que=f'Cada voladizo de la L se tuerce por el momento transversal del poste y por el peso excéntrico de la cinta ({nm}).',
            pasos=[PQ(d), paso('Momento torsor del voladizo', 'Parte del momento transversal $M_y$ que toma un voladizo (60 de 200) más el peso del voladizo con su excentricidad $e_v$ = %s (Supuesto S-U14). Se suman en valor absoluto.' % L(e_v, 2),
                   r'T &= \frac{|M_y|}{200}\,60+q\,60\,e_v = \frac{%s}{200}\cdot60+%s\cdot60\cdot%s = %s' % (L(abs(d['My']), 0), L(d['q'], 2), L(e_v, 2), B(d['Tw'], 0, Nmm)), ref='Equilibrio'),
                   paso('Tensión de corte por torsión', 'Sección abierta de paredes delgadas (la L): $J = (b\\,t_a^3+h\\,t^3)/3$, con $t_a$ el espesor del asiento y $t$ el de la chapa; la tensión se toma con el mayor espesor.',
                   r'J &= \frac{%s\cdot%s^3+%s\cdot%s^3}{3} = %s%s' % (L(b_h, 0), L(ta, 2), L(h_v, 0), L(t, 2), L(J, 0), mm4),
                   r'f_v &= \frac{T\,t_{max}}{J} = \frac{%s\cdot%s}{%s} = %s' % (L(d['Tw'], 0), L(tJ, 2), L(J, 0), B(d['tau'])), ref='Torsión de secciones abiertas')])
        d, w = G('s9e')
        add('S9e' + sfx, f'Asiento {P["txt"]}', f'Asiento ({nm}): faja transversal entre las paredes del poste', 'ISO 5049-1 §5.3 · CIRSOC 301 F.11.1',
            f'σ = 6·q·a·b/(L_s t²), a = 36,3, b = 37,3 (centro del calce a las paredes) = {d["s9e"]:.1f} MPa', d['s9e']/s_lim, W(w, d) + '. Simplemente apoyada: cota.',
            lc=w[3], opc=o, Uc=d['s9e']/(phi_b*1.5*fy), rz=RZ(w, d),
            que=f'Entre las dos paredes del poste, el asiento trabaja como una faja apoyada que recibe el peso de la cinta ({nm}).',
            pasos=[PQ(d), paso('Tensión de flexión de la faja', 'Faja de ancho unitario simplemente apoyada en las paredes del poste (luz $L_s$ = 80 − 6,35 = 73,65), con la carga a 36,3 y 37,3 de cada pared.',
                   r'f_b &= \frac{6\,q\,a\,b}{L_s\,t^2} = \frac{6\cdot%s\cdot36{,}3\cdot37{,}3}{73{,}65\cdot%s^2} = %s' % (L(d['q'], 2), L(ta, 2), B(d['s9e'])), ref='Estática')])
        d, w = G('s9d')
        add('S9d' + sfx, f'Asiento {P["txt"]}', f'L asiento + chapa ({nm}): momento longitudinal del poste', 'ISO 5049-1 §5.3',
            f'σ = (|M_z|/120)·(60 − 40)/S_L = {d["s9d"]:.1f} MPa', d['s9d']/s_lim, W(w, d) + '. Equilibrio: par de los bulones a ±60, voladizo de 20 desde la cara del poste (S-U12 resuelto).', lc=w[3], opc=o, rz=RZ(w, d),
            que=f'El momento longitudinal de la punta del poste entra a la L como un par de fuerzas a $\\pm$60 ({nm}).',
            pasos=[PL, paso('Tensión de flexión', 'Cada fuerza del par, $|M_z|/120$, actúa a 20 de la cara del poste (60 − 40).',
                   r'f_b &= \frac{(|M_z|/120)\cdot20}{S_L} = \frac{(%s/120)\cdot20}{%s} = %s' % (L(abs(d['Mz']), 0), L(S_L, 0), B(d['s9d'])), ref='Equilibrio')])
        d, w = G('s9f')
        add('S9f' + sfx, f'Asiento {P["txt"]}', f'Pata horizontal ({nm}): flexión local en el voladizo', 'ISO 5049-1 §5.3 · CIRSOC 301 F.11.1',
            f'σ = 6·q·{e_v:.1f}/t² = {d["s9f"]:.1f} MPa', d['s9f']/s_lim, W(w, d) + f'. m ≤ q·{e_v:.1f}: cota.', lc=w[3], opc=o, Uc=d['s9f']/(phi_b*1.5*fy), rz=RZ(w, d),
            que=f'La pata horizontal del asiento se flexiona localmente por el peso de la cinta, que apoya a $e_v$ de la chapa vertical ({nm}).',
            pasos=[PQ(d), paso('Tensión de flexión local', 'Momento por unidad de largo $q\\,e_v$ (cota: toda la carga en el voladizo), con $e_v$ = %s (Supuesto S-U14).' % L(e_v, 2),
                   r'f_b &= \frac{6\,q\,e_v}{t^2} = \frac{6\cdot%s\cdot%s}{%s^2} = %s' % (L(d['q'], 2), L(e_v, 2), L(ta, 2), B(d['s9f'])), ref='Estática')])
        d, w = G('s9g')
        add('S9g' + sfx, f'Asiento {P["txt"]}', f'Voladizo ({nm}): interacción σ–τ (von Mises), misma combinación', 'ISO 5049-1 §5.3',
            f'max(√((σ_S9+σ_S9d)² + 3τ²); √(σ_S9f² + 3τ²)) = {d["s9g"]:.1f} MPa ≤ 235 (σ_S9 = {d["s9"]:.1f}, σ_S9d = {d["s9d"]:.1f}, σ_S9f = {d["s9f"]:.1f}, τ = {d["tau"]:.1f})',
            d['s9g']/s_lim, W(w, d) + '.', lc=w[3], opc=o, rz=RZ(w, d),
            que=f'En el arranque del voladizo actúan a la vez flexión y torsión con la misma combinación ({nm}); se combinan con von Mises.',
            pasos=[paso('Tensiones de la misma combinación', 'Flexión del voladizo, momento longitudinal, flexión local y torsión, todas con los esfuerzos de esta combinación (pasos de los chequeos anteriores).',
                   r'f_{b1} &= %s\;(\text{voladizo}),\quad f_{b2} = %s\;(\text{longitudinal}),\quad f_{b3} = %s\;(\text{local}),\quad f_v = %s%s' % (L(d['s9']), L(d['s9d']), L(d['s9f']), L(d['tau']), MPa), ref='Pasos anteriores'),
                   paso('Tensión equivalente', 'Se toma el mayor de los dos puntos: arranque del voladizo y pata horizontal.',
                   r'f_e &= \max\Big(\sqrt{(f_{b1}+f_{b2})^2+3f_v^2};\ \sqrt{f_{b3}^2+3f_v^2}\Big) = %s' % B(d['s9g']), ref='ISO 5049-1 §5.3 (von Mises)')])
        d, w = G('s11')
        add('S11' + sfx, f'Chapa vertical {P["txt"]}', f'Chapa vertical ({nm}): flexión', 'ISO 5049-1 §5.3 · CIRSOC 301 F.11.1',
            f'σ = |F_t|·e/(200 t²/6) = |F_t|·{EB(g):.1f}/(200 t²/6) = {d["s11"]:.1f} MPa', d['s11']/s_lim, W(w, d) + ('. Brazo del sentido peor: retroceso por los bulones (S-U16); ancho 200 (S-U17).' if g == 'fijo' else '. Solo empuje: el retroceso lo toma la grapa con el suplemento, por rozamiento (G3); ancho 200 (S-U17).'),
            lc=w[3], opc=o, Uc=d['s11']/(phi_b*1.5*fy), rz=RZ(w, d),
            que=f'La chapa vertical recibe el empuje transversal de la cinta y trabaja como un voladizo empotrado en el asiento ({nm}).',
            pasos=[(paso('Brazo de la fuerza transversal', 'Con empuje, la resultante del contacto está a $e_c$ = %s del asiento; con retroceso, los bulones a $h_b$ = 50 la toman; se usa el mayor.' % L(e_c, 2),
                   r'e &= \max(e_c;\,h_b) = \max(%s;\,50) = %s' % (L(e_c, 2), B(EB(g), 1, mm)), ref='Geometría (STEP)') if g == 'fijo' else
                    paso('Brazo de la fuerza transversal', 'Solo empuje: la resultante del contacto está a $e_c$ del asiento. El retroceso no carga la chapa: lo toma la grapa con el suplemento, por rozamiento (G3).',
                   r'e &= e_c = \frac{t_c+H}{2} = %s' % B(EB(g), 1, mm), ref='Geometría (STEP)')),
                   paso('Tensión de flexión en el pie de la chapa', 'Sección de 200 × %s.' % L(t),
                   r'f_b &= \frac{|F_t|\,e}{200\,t^2/6} = \frac{%s\cdot%s}{200\cdot%s^2/6} = %s' % (L(abs(d['Ft']), 0), L(EB(g)), L(t), B(d['s11'])), ref='Estática')])
        d, w = G('s12')
        add('S12' + sfx, 'Soldaduras', f'Filetes chapa vertical–asiento ({P["w_out"]} + {P["w_in"]}), {nm}', 'ISO 5049-1 §6.1, t.10',
            f'σ_wcp = {d["s12"]:.1f} ≤ {w_lim:.1f}', d['s12']/w_lim, W(w, d) + f'. z = {lev:.1f}.', lc=w[3], opc=o,
            Uc=d['s12c']/(phi_w*0.6*FEXX), rz=RZ(w, d),
            que=f'Los dos filetes que unen la chapa vertical al asiento ({P["w_out"]} exterior y {P["w_in"]} interior) toman el momento y el corte del pie de la chapa ({nm}).',
            pasos=[paso('Brazo entre los filetes', 'Distancia entre las resultantes de los dos filetes: espesor de la chapa más un tercio de cada cateto.',
                   r'z &= t+\frac{w_{ext}}{3}+\frac{w_{int}}{3} = %s+\frac{%d}{3}+\frac{%d}{3} = %s' % (L(t), P['w_out'], P['w_in'], B(lev, 2, mm)), ref='Geometría'),
                   paso('Tensión normal en la garganta del filete interior', 'Par $|F_t|\\,e$ (brazo del chequeo de la chapa) tomado por los filetes, repartido en los 200 mm.',
                   r'f_n &= \frac{|F_t|\,e}{200\,z\,a_{int}} = \frac{%s\cdot%s}{200\cdot%s\cdot%s} = %s' % (L(abs(d['Ft']), 0), L(EB(g)), L(lev, 2), L(aI, 2), B(m.sqrt(max(d['s12c']**2 - (abs(d['Ft'])/Lch/(aI + aO))**2, 0)))), ref='Equilibrio'),
                   paso('Corte en las gargantas', 'La fuerza transversal se reparte en los dos filetes.',
                   r'f_v &= \frac{|F_t|}{200\,(a_{ext}+a_{int})} = \frac{%s}{200\cdot(%s+%s)} = %s' % (L(abs(d['Ft']), 0), L(aO, 2), L(aI, 2), B(abs(d['Ft'])/Lch/(aI + aO))), ref='AISC 360-22 J2.4'),
                   paso('Resultante en la garganta', 'Suma vectorial.', r'f_w &= \sqrt{f_n^2+f_v^2} = %s' % B(d['s12c']), ref='AISC 360-22 J2.4 (J2-4)')])

# ================================================================== ROZAMIENTO cinta–puente (ISO 5049-1 §3.2.5 a), leída 10/12)
# "structural parts with sliding friction: μ = 0,25"; es carga adicional (§3.2) -> caso II (t.4). RISA no la modela (D-61).
# RISA V2 sí da el corrimiento cinta–poste en cada deslizante (hasta 6,9 mm, rango 3,8 caso I / 2,5 servicio): los postes
# (≈ 60 kN/mm) no lo absorben, así que la chapa desliza. Cada deslizante toma μ·N en el asiento y la cinta lo lleva al fijo de
# su línea. Estática pura (sin modelo propio): H_r = 0,25·ΣN de los 10 deslizantes de la línea, en la MISMA combinación de
# caso II (LC 18–53, ×ν = 1,33), sumado en valor absoluto a lo que RISA da en el fijo (sentido más desfavorable).
# Brazos: el fijo lo recibe por sus bulones, a 40 sobre el asiento -> 290 del eje del TS (est. 1) y 40 sobre el filete
# asiento–poste; cada deslizante en la cara del asiento (250 del eje del TS).
MU_R = 0.25
LINE = {}
NUD = json.load(open(DAT / f'postes_v2{_S}_nudos.json'))
for p_, v_ in NUD.items(): LINE.setdefault(round(v_['I'][2]), []).append(p_)
def roz():
    for z_, ps in LINE.items():
        fx = next(p_ for p_ in ps if p_ in FIX); sl = [p_ for p_ in ps if p_ not in FIX]
        for r in IF:
            for lc in GR['II']:
                Hr = MU_R*sum(max(0.0, IF[r][p_][str(lc)][1]) for p_ in sl)*1e3
                yield Hr, fx, sl, r, lc
best = {}
for Hr, fx, sl, r, lc in ([] if ROZ else roz()):   # con V19_Roz el rozamiento ya está en RISA
    v1 = PF[r][fx]['1'][str(lc)]; v5 = PF[r][fx]['5'][str(lc)]; v4 = PF[r][fx]['4'][str(lc)]
    # R1 poste fijo en la base
    s1 = abs(v1[0])*1e3/A_p + (abs(v1[4]) + abs(v1[5]))*1e6/S_p + Hr*290/S_p
    # R4 cubrejuntas del fijo: (|M_z| + H_r·290)/80
    F4 = (abs(v1[5])*1e6 + Hr*290)/bp; u4 = max(F4/(a6*144)/w_lim, F4/(50*tp)/s_lim)
    # R15 bulones del fijo: V_y + H_r
    R = m.hypot((abs(v5[1])*1e3 + Hr)/2, abs(v5[5])*1e6/120.0); Nb = abs(v5[2])*1e3/2 + abs(v5[4])*1e6/h_b/2
    u15 = R/(mu*(F_p - Nb))
    # R10 filete asiento–poste del fijo (4 lados): M_z + H_r·40 en el nivel del asiento
    vv = [v4[0]*1e3, v4[1]*1e3, v4[2]*1e3, v4[3]*1e6, v4[4]*1e6, abs(v4[5])*1e6 + Hr*40]
    u10 = _s10(vv, W10["fijo"])[0]
    for k_, u_ in (('R1', s1/s_lim), ('R4', u4), ('R15', u15), ('R10', u10)):
        if u_ > best.get(k_, (0,))[0]: best[k_] = (u_, Hr, fx, r, lc)
    # deslizantes: su propio μ·N en la cara del asiento, sumado a RISA en la base
    for p_ in sl:
        N_ = max(0.0, IF[r][p_][str(lc)][1])*1e3; w1 = PF[r][p_]['1'][str(lc)]
        s2 = abs(w1[0])*1e3/A_p + (abs(w1[4]) + abs(w1[5]))*1e6/S_p + MU_R*N_*250/S_p
        if s2/s_lim > best.get('R2', (0,))[0]: best['R2'] = (s2/s_lim, MU_R*N_, p_, r, lc)
TXT = {'R1': ('Poste fijo 80×80', 'Poste fijo: base con el rozamiento de su línea', 'ISO 5049-1 §3.2.5, §5.3'),
       'R4': ('Soldaduras', 'Cubrejuntas del fijo con el rozamiento', 'ISO 5049-1 §3.2.5, §6.1'),
       'R15': ('Bulones', 'Bulones del fijo con el rozamiento: deslizamiento', 'ISO 5049-1 §3.2.5, §6.3'),
       'R10': ('Soldaduras', 'Filete asiento–poste del fijo (4 lados) con el rozamiento', 'ISO 5049-1 §3.2.5, §6.1'),
       'R2': ('Poste deslizante 80×80', 'Poste deslizante: base con su μ·N', 'ISO 5049-1 §3.2.5, §5.3')}
for k_, (u_, Hr, p_, r, lc) in ({} if ROZ else best).items():
    g_, tit, ref = TXT[k_]
    add(k_, g_, tit, ref, f'H_r = {Hr/1e3:.2f} kN (×ν, μ = 0,25)', u_,
        f'{p_}, LC {lc}, corrida {r.replace("_", " ")}: H_r y los esfuerzos de RISA de la misma combinación de caso II.', lc=lc)

# ================================================================== CONTROL AISC: code check de RISA de los postes (Fede, 10/12)
# Tabla del code check del reporte V2 (UC con φ = 0,9, capacidades φPn del cap. E/D/F, ecuación del cap. H, LC que gobierna).
# Declarado: φ = 0,9; espesor de diseño 0,93·t que RISA usa en tubos con costura (φPnt/φ = 411,6 kN -> F_y = 236 MPa con
# 0,93·A; AISC 360-22 B4.2 a leer); rigidez del DAM (S-U08). Uso sin φ = UC·0,9; FS limpio = ν/(UC·0,9).
import csv as _csv, glob as _glob, lzma as _lzma
_UC = {}
for f in sorted(_glob.glob(str(HERE.parents[2] / 'datos-risa' / ('V19_Roz' if ROZ else 'V19_V2') / 'Scrapper_V19_Integrado_*_35.txt.xz'))):
    run = Path(f).name[len('Scrapper_V19_Integrado_'):-len('.txt.xz')]
    if run not in PF: continue                            # V19_V2 también guarda la corrida con rozamiento: va en V19_Roz
    for l in _lzma.open(f, 'rt', errors='replace'):
        if l.count(',') == 14 and ",'M" in l:
            r = next(_csv.reader([l], quotechar="'"))
            if r[2] == 'M42' and r[1].isdigit() and int(r[1]) in LC_U:      # TS bajo el poste fijo: RISA aplica H3-6 (torsión)
                try: uc, ucv = float(r[4]), float(r[6])
                except ValueError: continue
                if uc > _UC.get('ts', (0,))[0]: _UC['ts'] = (uc, ucv, r[2], run, int(r[1]), r[14])
                continue
            if r[2] in PF[run] and r[1].isdigit() and int(r[1]) in LC_U:
                try: uc, ucv = float(r[4]), float(r[6])
                except ValueError: continue
                k = 'fijo' if r[2] in FIX else 'desl'
                if uc > _UC.get(k, (0,))[0]: _UC[k] = (uc, ucv, r[2], run, int(r[1]), r[14])
for id_, g, nm in (('K1', 'fijo', 'Poste fijo'), ('K2', 'desl', 'Poste deslizante'), ('K3', 'ts', 'TS bajo el poste fijo (M42), con torsión')):
    uc, ucv, p_, run, lc, eq = _UC[g]
    add(id_, 'Control AISC (RISA)', f'{nm}: code check de RISA (UC con φ)', 'AISC 360-22 cap. H (RISA, LRFD)',
        f'UC = {uc:.3f} (ec. {eq}); corte {ucv:.3f}; sin φ: {uc*0.9:.3f}', uc,
        f'{p_}, LC {lc}, corrida {run.replace("_", " ")}. Factores: φ = 0,9; 0,93·t; DAM. Este code check es el valor AISC que rige (D-92).', lc=lc, Uc=uc,
        rz=dict(barra=p_, lc=lc, corrida=run.replace('_', ' '), run=_RUN, est='—'),
        que=f'{nm} (tubo 80×80×6,35) es una barra del modelo estructural; su resistencia a carga axial, flexión, corte y torsión combinados la verifica RISA-3D con AISC 360-22 (reporte detallado de RISA).',
        pasos=[paso('Relación de interacción de la barra', 'RISA-3D compara los esfuerzos de cada sección con las resistencias de diseño de la barra (con $\\phi$ = 0,9, espesor de diseño 0,93$\\,t$ y la rigidez reducida del método de análisis directo) e informa la mayor relación.',
                     {'H1-1a': r'UC &= \frac{P_r}{P_c}+\frac{8}{9}\Big(\frac{M_{ry}}{M_{cy}}+\frac{M_{rz}}{M_{cz}}\Big)',
                      'H1-1b': r'UC &= \frac{P_r}{2\,P_c}+\frac{M_{ry}}{M_{cy}}+\frac{M_{rz}}{M_{cz}}',
                      'H3-6': r'UC &= \Big(\frac{P_r}{P_c}+\frac{M_{ry}}{M_{cy}}+\frac{M_{rz}}{M_{cz}}\Big)+\Big(\frac{V_r}{V_c}+\frac{T_r}{T_c}\Big)^2'}[eq] + r' = %s' % B(uc, 3, ''),
                     ref='AISC 360 cap. H, ec. %s (code check de RISA-3D)' % eq),
               paso('Corte', 'Relación de corte que informa RISA en la misma barra y combinación.', r'UC_v &= %s' % B(ucv, 3, ''), ref='AISC 360 cap. G (RISA-3D)')])
    C[-1]['FS'] = round(C[-1]['nu']/(uc*0.9), 2)

# ================================================================== FATIGA (clase C; caso I ÷ 1,5)
srv = 1/1.5
def PFAT(det, hi, lo, k, caso_fat, tr=None, tubo=False):
    """Pasos comunes de fatiga ISO 5049-1 §7: relación κ y tensión límite σ_D de la t.21 (clase C, Fe 360)."""
    tr = (hi > 0) if tr is None else tr          # flexión de chapa: siempre hay una cara traccionada (tr=True)
    s_ = 'tracción' if tr else 'compresión'
    return [paso('Relación de tensiones', 'Cociente entre la tensión mínima y la máxima del mismo punto en los ciclos del caso I.',
                 r'\kappa &= \frac{\sigma_{min}}{\sigma_{max}} = \frac{%s}{%s} = %s' % (L(lo), L(hi), B(k, 2, '')), ref='ISO 5049-1 §7.2.2'),
            paso('Tensión límite de fatiga', 'Clase de carga C (más de $6\\times10^5$ ciclos, Decisión interna D-60); caso constructivo %s, grupo %s; curva de %s de la t.21 para Fe 360.' % (caso_fat, det, s_),
                 r'\sigma_D &= %s' % B(sD(det, k, tr, tubo)), ref='ISO 5049-1 §7.2.1, t.18, t.21')] + ([paso('Techo del tubo', 'El techo horizontal de la t.21 es el admisible estático del caso I del acero (Fe 360 = 160 = t.6). Para el tubo grado I se toma el de la §5.3 con su $R_{p0,2}$ (Decisión interna D-101); las curvas no cambian.',
                 r'\sigma_{D} &\le \frac{R_{p0,2}}{1{,}5} = \frac{205}{1{,}5} = %s' % B(SD_TUBO), ref='ISO 5049-1 §5.3, t.21; IRAM-IAS U 500-218 t.2')] if tubo else [])
def corners(v):            # tensión de esquina desde los esfuerzos (tracción +): −N/A ± My/S ± Mz/S
    return [(-v[0] + sy*v[4]/40*1 + sz*v[5]/40*1) for sy in (1, -1) for sz in (1, -1)]
for id_, nm, g in (('F1', 'fijo', True), ('F2', 'deslizante', False)):
    best = (0,)
    for p in PF[next(iter(PF))]:
        if (p in FIX) != g: continue
        for s in '123':
            V = np.array([[(-v[0]*1e3/A_p + sy*v[4]*1e6/S_p + sz*v[5]*1e6/S_p) for sy in (1, -1) for sz in (1, -1)]
                          for r in PF for v in (PF[r][p][s][str(lc)] for lc in GR['I'])])*srv
            for c in range(4):
                col = V[:, c]; hi = col[np.argmax(abs(col))]; lo = col.min() if hi > 0 else col.max(); k = lo/hi if hi else 0
                sd = sD('K3', k, hi > 0, True); u = abs(hi)/sd
                if u > best[0]: best = (u, hi, lo, k, sd, p, s)
    u, hi, lo, k, sd, p, s = best
    add(id_, 'Fatiga', f'Poste {nm}: pies de filete de cartelas y cubrejuntas', 'ISO 5049-1 §7, t.18 (342, 345, K3), t.21',
        f'σ_max = {hi:.1f}; σ_min = {lo:.1f} MPa; κ = {k:.2f}; σ_D = {sd:.1f}', u,
        f'{p}, est. {s}; 7 posiciones × LC 8–17, ÷1,5, contrapeso 35 kN. Esquinas con N, My, Mz de RISA.', 'fatiga',
        que=f'En el poste {nm}, el pie de los filetes de las cartelas y de las cubrejuntas es un punto de concentración de tensiones que se repite en cada pasada del carro.',
        pasos=[paso('Tensión de servicio en la esquina del poste', 'En las 4 esquinas, con los esfuerzos de cada combinación del caso I de las 7 posiciones del carro, divididos por $\\nu$ = 1,5 (cargas de servicio). Se toma la esquina y la estación con mayor uso (barra %s, estación %s).' % (p, s),
                     r'\sigma &= \Big(-\frac{N}{A}\pm\frac{M_y}{S}\pm\frac{M_z}{S}\Big)\frac{1}{1{,}5},\qquad A = %s%s,\ S = %s%s' % (L(A_p, 1), mm2, L(S_p, 0), mm3),
                     r'\sigma_{max} &= %s,\qquad \sigma_{min} = %s' % (B(hi), B(lo)), ref='ISO 5049-1 §7.1')] + PFAT('K3', hi, lo, k, '342 y 345', tubo=True))
F3v, v, w = gov('fijo', '12', lambda v: abs(v[5])/bp/(a6*144)*srv, GR['I'])
add('F3', 'Fatiga', 'Garganta de las cubrejuntas (fijo), corte alternado', 'ISO 5049-1 §7, t.24 (soldaduras, clase C)',
    f'τ_w = {F3v:.1f} MPa (κ = −1) ≤ τ_D = 56', F3v/tDw_m1, f'RISA {_RUN} ({donde(w)}).', 'fatiga', rz=_risa(v, w, _RUN),
    que='La garganta del filete de las cubrejuntas del fijo recibe un corte que cambia de signo con la pasada del carro.',
    pasos=[paso('Tensión de corte de servicio', 'Fuerza de la cubrejunta (chequeo estático) con cargas de servicio (÷ 1,5), en la garganta de 144 mm.',
                r'\tau_w &= \frac{|M_z|/80}{a_6\cdot144}\cdot\frac{1}{1{,}5} = \frac{%s/80}{%s\cdot144\cdot1{,}5} = %s' % (L(abs(v[5]), 0), L(a6, 2), B(F3v)), ref='ISO 5049-1 §7.1'),
           paso('Tensión límite de fatiga en corte', 'Se toma la inversión completa ($\\kappa = -1$), la más desfavorable; soldaduras, clase de carga C.',
                r'\tau_D &= %s' % B(tDw_m1), ref='ISO 5049-1 t.24')])
taus = TS['M306|I']['tau']*srv
add('F9', 'Fatiga', 'TS bajo el poste fijo: torsión alternada', 'ISO 5049-1 §7, t.24 (metal base, clase C)',
    f'τ = {taus:.1f} MPa (κ = −1) ≤ 65', taus/tDp_m1, 'M42, bloque 9, caso I ÷ 1,5.', 'fatiga',
    que='La TS bajo el poste fijo se tuerce en un sentido y en el otro con la pasada del carro.',
    pasos=[paso('Tensión de corte de servicio', 'Torsión máxima de la barra M42 en el caso I (Bredt, como en el chequeo estático), dividida por 1,5.',
                r'\tau &= \frac{\tau_{I}}{1{,}5} = \frac{%s}{1{,}5} = %s' % (L(TS['M306|I']['tau']), B(taus)), ref='ISO 5049-1 §7.1'),
           paso('Tensión límite de fatiga en corte', 'Inversión completa ($\\kappa = -1$), metal base, clase de carga C.', r'\tau_D &= %s' % B(tDp_m1), ref='ISO 5049-1 t.24')])
_g = TS['M306|I']; gmax, gmin = _g['smax']*srv, _g['smin']*srv
g_hi, g_lo = (gmin, gmax) if abs(gmin) >= abs(gmax) else (gmax, gmin); kg = g_lo/g_hi; sdg = sD('K3', kg, g_hi > 0, True)
add('F11', 'Fatiga', 'TS bajo el poste fijo: tensión normal global en los pies de filete', 'ISO 5049-1 §7, t.18 (345, K3), t.21',
    f'σ_max = {g_hi:.1f}; σ_min = {g_lo:.1f}; κ = {kg:.2f}; σ_D = {sdg:.1f}', abs(g_hi)/sdg, 'Extremos de toda la barra M42 (cota).', 'fatiga',
    que='La flexión global de la TS bajo el poste fijo pasa por los pies de los filetes del poste en cada pasada del carro.',
    pasos=[paso('Tensiones de servicio', 'Máxima y mínima tensión normal de toda la barra M42 en el caso I, divididas por 1,5 (se toman los extremos de la barra: lado seguro).',
                r'\sigma_{max} &= %s,\qquad \sigma_{min} = %s' % (B(g_hi), B(g_lo)), ref='ISO 5049-1 §7.1')] + PFAT('K3', g_hi, g_lo, kg, '345', tubo=True))
def _f12(g):
    best = (0,)
    for p in PF[next(iter(PF))]:
        if (p in FIX) != (g == 'fijo'): continue
        for s in '45':
            V = [PF[r][p][s][str(lc)] for r in PF for lc in GR['I']]
            for sy in (1, -1):
                for sz in (1, -1):
                    sg = [(-v[0]*1e3/Lw2 + (sy*v[4] + sz*v[5])*1e6*40/Iw2)/(0.707*W10[g])*srv for v in V]
                    hi = max(sg, key=abs); lo = min(sg) if hi > 0 else max(sg); k = lo/hi
                    sd = sD('K4', k, hi > 0, True)
                    if abs(hi)/sd > best[0]: best = (abs(hi)/sd, hi, lo, k, sd, p, s)
    return best
for id_, nm, g in (('F12', 'fijo', 'fijo'), ('F12b', 'deslizante', 'desl')):
    u, hi, lo, k, sd, p, s = _f12(g)
    add(id_, 'Fatiga', f'Filete asiento–poste ({W10[g]}, {nm})', 'ISO 5049-1 §7, t.18 (K4: S-U01), t.21',
        f'σ_max = {hi:.1f}; σ_min = {lo:.1f}; κ = {k:.2f}; σ_D = {sd:.1f}', u, f'{p}, est. {s}, caso I ÷ 1,5.', 'fatiga',
        que=f'El filete asiento–poste del {nm} cambia de tensión en cada pasada del carro.',
        pasos=[paso('Tensión de servicio en la garganta', 'Grupo de líneas del chequeo estático, con cargas de servicio (÷ 1,5), en cada combinación del caso I; se toma el punto con mayor uso (barra %s, estación %s).' % (p, s),
                     r'\sigma_w &= \Big(-\frac{N}{L_w}\pm\frac{(M_y\pm M_z)\,40}{I_w}\Big)\frac{1}{a\cdot1{,}5},\quad a = 0{,}707\cdot%d' % W10[g],
                     r'\sigma_{max} &= %s,\qquad \sigma_{min} = %s' % (B(hi), B(lo)), ref='ISO 5049-1 §7.1')] + PFAT('K4', hi, lo, k, '452 (Supuesto S-U01)', tubo=True))
def _f12_3(g):
    best = (0,)
    for p in PF[next(iter(PF))]:
        if (p in FIX) != (g == 'fijo'): continue
        for s in '45':
            V = np.array([PF[r][p][s][str(lc)] for r in PF for lc in GR['I']])*np.array([1e3, 1e3, 1e3, 1e6, 1e6, 1e6])
            for sy in (1, -1):
                z = sy*_d[:, 1]
                S = (-V[:, [0]]/_L3 + V[:, [4]]*z/_Iy + V[:, [5]]*_d[:, 0]/_Iz)/(0.707*W10[g])*srv      # [LC × puntos]
                for j in range(S.shape[1]):
                    col = S[:, j]; hi = col[np.argmax(abs(col))]; lo = col.min() if hi > 0 else col.max(); k = lo/hi if hi else 0
                    sd = sD('K4', k, hi > 0, True)
                    if abs(hi)/sd > best[0]: best = (abs(hi)/sd, hi, lo, k, sd, p, s)
    return best
for id_, nm, g in (('F12L', 'fijo', 'fijo'), ('F12bL', 'deslizante', 'desl')):
    u, hi, lo, k, sd, p, s = _f12_3(g)
    add(id_, 'Fatiga', f'Filete asiento–poste en 3 lados (L), {nm}', 'ISO 5049-1 §7, t.18 (K4: S-U01), t.21',
        f'σ_max = {hi:.1f}; σ_min = {lo:.1f}; κ = {k:.2f}; σ_D = {sd:.1f}', u, f'{p}, est. {s}, caso I ÷ 1,5. Grupo de 3 lados de S10L.', 'fatiga', opc='B')
# chapa vertical, su filete y el asiento: F_t de la interfaz, poste por poste (rango real de RISA, caso I ÷ 1,5)
def ft_series(g):
    """F_t de cada poste en los LC del caso I (N, ×ν), en el orden de las corridas y LC."""
    for p in IF[next(iter(IF))]:
        if (p in FIX) != (g == 'fijo'): continue
        yield p, np.array([IF[r][p][str(lc)][2] for r in IF for lc in GR['I']])*1e3
def rango(sig):
    hi = sig[np.argmax(abs(sig))]; lo = sig.min() if hi > 0 else sig.max()
    return hi, lo, (lo/hi if hi else 0.0)   # sin carga en ese sentido: κ = 0
FAT = {}
for o, P in OPC.items():
    t = P['t']; S_ch = Lch*t**2/6; S_as = Lch*P.get('t_as', t)**2/6; lev = t + P['w_in']/3 + P['w_out']/3; aI = 0.707*P['w_in']
    for g, nm in (('fijo', 'fijo'), ('desl', 'deslizante')):
        sfx = ('' if g == 'fijo' else 'b') + o
        for fid, tit, det, k_s in (('F5', f'Filete {P["w_in"]} chapa vertical–asiento', 'K4', 1/(Lch*lev*aI)),
                                   ('F6', 'Chapa vertical: pie de los filetes (metal base)', 'K4', 1/S_ch),
                                   ('F10', 'Asiento: pie de los filetes de la chapa vertical', 'K3', 1/S_as)):
            best = (0,)
            for p, F in ft_series(g):
                for s_emp in (1, -1):          # sentido de empuje desconocido: se toman los dos y se informa el peor
                    sig = (F*h_b if g == 'fijo' else np.where(F*s_emp >= 0, F*e_c, 0.0))*k_s*srv
                    hi, lo, k = rango(sig)
                    u = abs(hi)/sD(det, k, True)
                    if u > best[0]: best = (u, hi, lo, k, p, s_emp, abs(F).max())
            u, hi, lo, k, p, s_emp, Fm = best
            FAT[fid + sfx] = dict(hi=hi, lo=lo, k=k, p=p, Fm=Fm)
            add(fid + sfx, 'Fatiga', f'{tit} ({nm}, {P["txt"]})', f'ISO 5049-1 §7, t.18 ({"452" if det == "K4" else "331"}, {det}), t.21',
                f'σ_max = {hi:.1f}; σ_min = {lo:.1f} MPa; κ = {k:.2f}; σ_D = {sD(det, k):.1f}', u,
                f'{p}: F_t de RISA V2 caso I ÷ 1,5 (máx. {Fm/1e3:.2f} kN ×ν). Empuje con brazo e_c = {e_c:.1f} (contacto); ' +
                (f'retroceso con brazo h_b = {h_b:.0f} (bulones).' if g == 'fijo' else 'retroceso: lo toma la grapa con el suplemento, por rozamiento (G3), la chapa queda descargada.'), 'fatiga', opc=o,
                que=('La chapa vertical, en el pie de sus filetes, ' if fid == 'F6' else 'El filete interior chapa vertical–asiento ' if fid == 'F5' else 'El asiento, en el pie de los filetes de la chapa, ') + f'cambia de tensión con el empuje transversal de la cinta en cada pasada del carro ({nm}).',
                pasos=[paso('Tensión de servicio', ('Momento del empuje $F_t$ con brazo $e_c$ = %s (contacto) o 50 (retroceso por los bulones), sobre ' % L(e_c, 2) if g == 'fijo' else 'Momento del empuje $F_t$ con brazo $e_c$ = %s (contacto); el retroceso lo toma la grapa con el suplemento, por rozamiento (G3) y no carga la chapa; sobre ' % L(e_c, 2))
                             + ({'F6': 'el módulo de la chapa vertical, $W = 200\\,t^2/6$.', 'F10': 'el módulo del asiento, $W = 200\\,t_a^2/6$.'}.get(fid, 'la garganta, $200\\,z\\,a_{int}$.'))
                             + ' Cargas de servicio (÷ 1,5) en los dos sentidos de empuje; poste %s, máximo $|F_t|$ = %s kN.' % (p, L(Fm/1e3, 2)),
                             r'\sigma &= \frac{F_t\,e}{%s}\cdot\frac{1}{1{,}5},\qquad \sigma_{max} = %s,\quad \sigma_{min} = %s' % ('W' if fid != 'F5' else r'200\,z\,a_{int}', B(hi), B(lo)),
                             ref='ISO 5049-1 §7.1')] + PFAT(det, hi, lo, k, '452' if det == 'K4' else '331', True))

# ================================================================== CONTROL SHIGLEY (9.ª ed. en español, leída 10/12)
# Control lado a lado de la ISO (no rige). Cargas de servicio = esfuerzo de RISA ÷ ν de su caso (Shigley trabaja con cargas
# sin mayorar y factor de seguridad n). Material: F-24, S_y = 235, S_ut = 340 MPa (IRAM-IAS U 500-503:2012 t.1, 3 ≤ e ≤ 100;
# leída 10/12). Electrodo E70: S_ut = 482, S_y = 393 MPa (Shigley t.9-3).
#   Estática de filetes: §9-4, t.9-2 (propiedades flexionantes): τ' = V/A, τ'' = M c/I, I = 0,707 h I_u; τ = √(τ'² + τ''²);
#   n = 0,577 S_y/τ (energía de distorsión, como en el ejemplo 9-6 a) y código: τ_perm = 0,30 S_ut (t.9-4).
#   Fatiga: §9-7: superficie "como sale de la forja"; S'_e = 0,5 S_ut (6-8); S_e = k_a k_b k_c k_d k_e S'_e (6-18);
#   k_a = 272·S_ut^-0,995 (6-19, t.6-2); k_b = 1,24 d_e^-0,107 (6-20), d_e = 0,808 √(h b) (6-25); k_c = 1 flexión, 0,59 corte (6-26);
#   K_fs = 1,5 filete transversal en la punta (t.9-5), aplicado a σ_a y σ_m (§9-7); Goodman: 1/n = σ_a/S_e + σ_m/S_ut (6-46).
SH = []
Sy_b, Sut_b, Sy_e, Sut_e = 235.0, 360.0, 393.0, 482.0    # chapas F-24 IRAM-IAS U 500-42 t.1 (D-94)
def sh(id_, ref_iso, titulo, ec, n, nota):
    SH.append(dict(id=id_, iso=ref_iso, titulo=titulo, eq=ec, n=round(n, 2), nota=nota))
for g, nm, o in (('desl', 'deslizante', 'C'), ('fijo', 'fijo', 'A')):
    P = OPC[o]; t = P['t']; sfx = ('' if g == 'fijo' else 'b') + o
    F_s, w_ = iface(g, lambda F: abs(F[2]))                   # se recorre F/ν de cada LC (máximo de servicio, revisión indep. m9)
    F_s, w_ = max(((abs(IF[r][p][str(lc)][2])*1e3/nu[caso(lc)], (r, p, lc)) for r in IF for p in IF[r] if (p in FIX) == (g == 'fijo') for lc in LC_U), key=lambda x: x[0])
    nu_ = nu[caso(w_[2])]; Fmax = F_s*nu_
    # chapa vertical, estática (metal base): n = S_y/σ
    sig = F_s*EB(g)/(Lch*t**2/6)
    sh('SH11' + sfx, 'S11' + sfx, f'Chapa vertical ({nm}): flexión, metal base', f'σ = F_t·e/(L t²/6) = {F_s/1e3:.2f}·{EB(g):.1f}/(200·{t}²/6) = {sig:.1f} MPa; n = S_y/σ = {Sy_b/sig:.2f}',
       Sy_b/sig, f'F_t de servicio {F_s/1e3:.2f} kN ({w_[1]}, LC {w_[2]}). Por construcción coincide con el FS limpio de la ISO: no es un control independiente.')
    # filetes chapa–asiento: t.9-2 patrón 3 (dos líneas de largo b = L separadas d = t), h = el menor de los dos catetos
    h_ = min(P['w_in'], P['w_out']); A_ = 1.414*h_*Lch; Iu = Lch*t**2/2; I_ = 0.707*h_*Iu
    t1 = F_s/A_; t2 = F_s*EB(g)*(t/2)/I_; tau = m.hypot(t1, t2)
    sh('SH12' + sfx, 'S12' + sfx, f'Filetes chapa vertical–asiento ({nm})',
       f"τ' = V/A = {t1:.1f}; τ'' = M c/I = {t2:.1f}; τ = {tau:.1f} MPa; n = 0,577·393/τ = {0.577*Sy_e/tau:.2f}; código: τ ≤ 0,30·482 = 144,6",
       0.577*Sy_e/tau, f't.9-2 patrón 3, b = 200, d = t = {t}, h = {h_} (el menor). Pésimo: no cuenta el brazo extra de los filetes.')
# filete asiento–poste del fijo (W6, 6): t.9-2 patrón 6 (rectángulo b = d = 80), cargas de la combinación que gobierna S10
def _sh10(v, h_=6.0):
    b_ = d_ = 80.0; A_ = 1.414*h_*(b_ + d_); Iu = d_**2*(3*b_ + d_)/6; I_ = 0.707*h_*Iu
    tn = abs(v[0])/A_ + (abs(v[4]) + abs(v[5]))*(d_/2)/I_      # N y M colineales: suma algebraica (revisión indep. M10)
    tv = m.hypot(v[1], v[2])/A_
    return m.hypot(tn, tv), tv, tn
tau10, v10, w10 = gov('fijo', '45', lambda v: _sh10(v)[0])
_, t1, t2 = _sh10(v10); nu_ = nu[caso(w10[3])]
sh('SH10', 'S10', 'Filete asiento–poste del fijo (6, contorno 80×80)',
   f"τ_V = |V|/A = {t1/nu_:.1f}; τ_N+M = |N|/A + (|M_y| + |M_z|)·40/I = {t2/nu_:.1f}; τ = {tau10/nu_:.1f} MPa; aporte: n = 0,577·393/τ = {0.577*Sy_e*nu_/tau10:.2f}; metal base sobre el cateto (τ·0,707): n = 0,577·235/(0,707 τ) = {0.577*Sy_b*nu_/(0.707*tau10):.2f}",
   min(0.577*Sy_e*nu_/tau10, 0.577*Sy_b*nu_/(0.707*tau10)), f'Esfuerzos de RISA ÷ ν = {nu_} ({donde(w10)}). Suma de los dos momentos en la esquina: cota.')
# fatiga: chapa vertical (metal base, flexión) y filete (corte en la garganta)
ka = 272.0*Sut_b**-0.995
for fid, nm, o in (('F6bC', 'deslizante', 'C'), ('F6A', 'fijo', 'A')):
    t = OPC[o]['t']; de = 0.808*m.sqrt(t*Lch); kb = 1.24*de**-0.107
    Se = ka*kb*1.0*0.5*Sut_b
    f_ = FAT[fid]; sa = abs(f_['hi'] - f_['lo'])/2; sm = (f_['hi'] + f_['lo'])/2
    nf = 1/(2.0*sa/Se + 2.0*sm/Sut_b) if sm >= 0 else Se/(2.0*sa)      # K_fs = 2,0 (t.9-5, a tope en T con esquinas agudas); σ_m < 0: σ_a = S_e/n (p. 291)
    sh('SH' + fid, fid, f'Fatiga de la chapa vertical ({nm}), pie del filete, vida infinita',
       f'k_a = {ka:.3f}; d_e = {de:.1f}; k_b = {kb:.3f}; S_e = {Se:.1f}; σ_a = {sa:.1f}; σ_m = {sm:.1f}; K_fs = 2,0; n_f = {nf:.2f}',
       nf, f'Goodman (6-46) con K_fs = 2,0 (unión en T, t.9-5) en σ_a y σ_m. Mismas tensiones de servicio que la ISO ({f_["p"]}).')
for fid, nm, o in (('F5bC', 'deslizante', 'C'), ('F5A', 'fijo', 'A')):
    f_ = FAT[fid]; Sse = ka*1.0*0.59*0.5*Sut_b                          # metal base (como los ejemplos 9-5 y 9-6)
    sa = abs(f_['hi'] - f_['lo'])/2; sm = (f_['hi'] + f_['lo'])/2
    nf = 1/(2.0*sa/Sse + 2.0*abs(sm)/(0.67*Sut_b))   # K_fs = 2,0 (T); S_su = 0,67 S_ut del metal base (6-54)
    sh('SH' + fid, fid, f'Fatiga del filete chapa–asiento ({nm}), corte en la garganta',
       f'S_se = k_a·0,59·0,5·360 = {Sse:.1f}; τ_a = {sa:.1f}; τ_m = {sm:.1f}; K_fs = 2,0; n_f = {nf:.2f}',
       nf, 'Como el ejemplo 9-5 (corte: k_c = 0,59); S_su = 0,67 S_ut para la componente media.')

SENS = []
for t_, det_, lab_ in ((6.35, 'K4', '6,35 filete (452, K4)'), (6.35, 'K3', '6,35 bisel en K (352, K3)'), (12.7, 'K4', '½″ filete (452, K4)')):
    for b_ in (200.0, 180.0, 137.0):
        for ep_ in (e_c, Hch):
            best = 0.0
            for p, F in ft_series('desl'):
                for s_emp in (1, -1):
                    sig = np.where(F*s_emp >= 0, F*ep_, F*h_b)/(b_*t_**2/6)*srv
                    hi, lo, k = rango(sig)
                    best = max(best, abs(hi)/sD(det_, k, True))
            SENS.append(dict(caso=lab_, b=b_, e=round(ep_, 1), U=round(best, 3)))
json.dump(dict(checks=C, SH=SH, FAT=FAT, SENS=SENS, geo=dict(e_c=e_c, h_b=h_b, Lch=Lch, Hch=Hch, TC=TC), Fv={g: Fv[g][0] for g in Fv}, Ft={g: Ft[g][0] for g in Ft}, Fup=Fup, Hf=Hf),
          open(HERE / f'checks_v5{_S}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for c in C:
    print(f"{c['id']:6s} {c['U']:5.2f} {('' if c['Uc'] is None else f'{c[chr(85)+chr(99)]:.2f}'):>5s} FS {c['FS']}  {c['titulo']}")
