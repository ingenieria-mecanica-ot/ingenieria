"""Verificación completa de la unión cinta–puente (U6, opción R2) — memoria Rev. 3 (cargas RISA V19, EN CURSO).

Rev. 3 (9 dic 2026), sobre calc_u6.py de la Rev. 2:
  - Sin rozamiento cinta–puente (decisión de Fede, 9 dic): H = fuerza longitudinal de RISA (Fx), tal cual. El rozamiento
    acumulado en el fijo queda PENDIENTE.
  - Fatiga en clase C (Fede, 9 dic; ISO 5049-1 §7.2.1 leída): t.21 (clase C; la t.20 es clase B) de la lectura digital de fatiga de barras Rev. 9
    (curvas_iso5049_t20_t21.json, S-025) y t.24 (corte, clase C) leída en la sesión sobre la página 39 del PDF.
  - S6/S7 (pared del TS): CIRSOC 302-2005 cap. 8 en lugar de CIDECT 3 (D-29). Regla de Fede del 9 dic: ISO + CIRSOC;
    AISC solo para pasar resultados de IDEA; Shigley como comparación final.


Todo el cálculo está acá; la aritmética no se hace a mano.
Genera:  checks.json (para el artefacto) y bloques LaTeX que usa build_memoria.py.

Normas leídas en la sesión (04/12/2026):
  ISO 5049-1:1994  §5.3 + t.6 (σa), §5.4 + t.7/t.8 (pandeo), §6.1 + t.9/t.10 (soldaduras),
                   §6.2 + t.11 (bulones), §6.3 + t.12–14 (HSFG), §7 + t.18 (casos), t.21 y t.24 (fatiga clase C; la t.20 es clase B)
  IRAM-IAS U 500-503:2012 t.1 (F-24: Re 235 MPa, e ≤ 16)
  CIDECT 3 (ed. española) t.3 (unión T, β = 1) y t.12 (uniones de placa a RHS)
Método: cargas ×ν (envolvente RISA 30/11) contra el límite R_p = 235 MPa, que equivale a σa = R_p/ν de §5.3.
"""
import json, math as m
from pathlib import Path
HERE = Path(__file__).parent

# ------------------------------------------------------------------ materiales y límites (×ν)
fy = 235.0                       # IRAM-IAS U 500-503 t.1, F-24, e ≤ 16 (tubos: SUPUESTO S19-2, fy ≥ 235)
E = 210000.0
nu_I, nu_II, nu_III = 1.5, 1.33, 1.2
s_lim = fy                       # σa·ν (ISO §5.3)
t_lim = fy/m.sqrt(3)             # τa·ν (ISO §5.3)
# ISO t.10, Fe 360, filete (tracción transversal y corte): 113 / 127 / 141 -> ×ν: mínimo de los tres
w_lim = min(113*nu_I, 127*nu_II, 141*nu_III)
wc_lim = min(130*nu_I, 145*nu_II, 163*nu_III)            # filete, compresión transversal
# ISO t.11, bulones sin ajuste: se usa la fila 5.6 (cota inferior para 10.9; 10.9 no está tabulado)
b_tau = min(80*nu_I, 90*nu_II, 100*nu_III)               # corte
b_bear = min(160*nu_I, 180*nu_II, 200*nu_III)            # aplastamiento (σL = σa)
# ISO t.14: M20 10.9, μ 0,3, caso I
Ta = 33.2e3

# ------------------------------------------------------------------ cargas ×ν (RISA 30/11, Rev. 6–15)
# Rev. 2: envolvente RISA V19 de las 14 corridas (risa/run_all.py -> cargas_apoyos.json), separada fijo / deslizante.
import json as _j
_C = _j.load(open(HERE.parent.parent / '_cargas-v19' / 'cargas_apoyos.json'))
Fv, Fv_f = _C['desl']['Fv_D']*1e3, _C['fijo']['Fv_D']*1e3
Ft = max(_C['desl']['Ft_D'], _C['fijo']['Ft_D'])*1e3          # el mayor de los dos tipos (las verificaciones de piezas comunes)
Fup = _C['desl']['up_VU']*1e3                                # levantamiento por apoyo deslizante (V19); sin componente longitudinal
# Rev. 3: sin rozamiento. H = fuerza longitudinal que RISA da en el apoyo (Fx), ×ν (caso D) y caso I para fatiga.
Hd, Hf = _C['desl']['Fx_D']*1e3, _C['fijo']['Fx_D']*1e3
Hd_I, Hf_I = _C['desl']['Fx_I']*1e3, _C['fijo']['Fx_I']*1e3
# Fatiga: el caso I gobierna (H_I = H_D, Fv_I = Fv_D en V19): carga de fatiga = caso I / 1,5 exacto (cierra S19-1)
srv = 1/1.5
# ------------------------------------------------------------------ geometría (STEP + build_u6.py)
tp, bp = 6.35, 80.0              # poste y TS 80×80×6,35
A_p, I_p = 1769.4, 1.550e6       # numérico, r_ext = 2t, r_int = t (S18-1)
S_p = I_p/40
L_p = 165.3; t12 = 12.7
h_as = L_p + t12                 # cara superior del asiento sobre el TS: 178,0
eF = h_as + (5+90)/2             # resultante del contacto transversal: 225,5
eH = h_as + 47                   # rozamiento del fijo, a la altura del bulón: 225,0
fl = 54.6                        # parte plana de cada frente del poste (80 − 2·12,7)

# ------------------------------------------------------------------ esfuerzos de los postes: RISA V19 tal cual (D-46, normas §6.8)
# postes_fuerzas.py -> postes_fuerzas.json.gz: bloque 8 (N, Vy, Vz, T, My, Mz) de los 22 postes, 5 estaciones, LC 8–96, 14 corridas.
# Estaciones desde el pie (eje del TS): 1 = 0; 2 = 73,2 (33,2 sobre la cara del TS); 4 = 219,5 (nivel del asiento, 178,0
# sobre la cara); 5 = 292,7 (nudo superior de RISA). Sin interpolar: base = max(est. 1; 2); asiento = max(est. 4; 5).
# Ejes locales del poste (run_all.py, verificados por equilibrio de nudos): x hacia arriba, z = Z global (transversal),
# y = −X (longitudinal). My = flexión por la fuerza transversal (cartelas); Mz = flexión por la longitudinal (cubrejuntas).
import gzip
_PF = _j.load(gzip.open(HERE / 'postes_fuerzas.json.gz', 'rt'))
FIX = {'M306', 'M308'}
LC_U, LC_I = range(8, 69), range(8, 18)          # casos I–III (×ν) y caso I (fatiga, /1,5)
def risa(grupo, est, lcs=LC_U, runs=None):
    """[N, Vy, Vz, T, My, Mz] en N y N·mm (×ν, compresión +) y (corrida, poste, estación, LC)."""
    for r, d in _PF.items():
        if runs and r not in runs: continue
        for p_, e in d.items():
            if (p_ in FIX) != (grupo == 'fijo'): continue
            for s_ in est:
                for lc in lcs:
                    v = e[s_][str(lc)]
                    yield [v[0]*1e3, v[1]*1e3, v[2]*1e3, v[3]*1e6, v[4]*1e6, v[5]*1e6], (r, p_, s_, lc)
def gov(grupo, est, f, lcs=LC_U):
    """combinación que gobierna f (valor, esfuerzos, ubicación)."""
    return max(((f(v), v, w) for v, w in risa(grupo, est, lcs)), key=lambda t: t[0])
def donde(w):
    return f"{w[1]}, est. {w[2]}, LC {w[3]}, corrida {w[0].replace('_', ' ')}"

C = []                           # lista de verificaciones
def fm(x, d=1):
    s = f"{x:,.{d}f}".replace(",", "@").replace(".", "{,}").replace("@", "\\,")
    return s
def add(id_, grupo, titulo, ref, eqs, U, nota="", tipo="estática"):
    C.append(dict(id=id_, grupo=grupo, titulo=titulo, ref=ref, eqs=eqs, U=round(U, 3), nota=nota, tipo=tipo))

# ================================================================== ESTÁTICA
# S1 / S2 poste en la base: esfuerzos de RISA (max est. 1; 2), N/A + |My|/S + |Mz|/S (esquina, cota)
for id_, nm, g in (("S1", "fijo", "fijo"), ("S2", "deslizante", "desl")):
    s, v, w = gov(g, '12', lambda v: abs(v[0])/A_p + (abs(v[4]) + abs(v[5]))/S_p)
    add(id_, "Poste 80×80×6,35", f"Poste {nm}: flexión biaxial en la base", "ISO 5049-1 §5.3, t.6",
        [rf"N={fm(v[0]/1e3,2)}\ \text{{kN}}\quad M_y={fm(v[4]/1e6,3)}\quad M_z={fm(v[5]/1e6,3)}\ \text{{kN·m}}\ (\times\nu,\ \text{{RISA}})",
         rf"\sigma=\frac{{|N|}}{{A}}+\frac{{|M_y|+|M_z|}}{{S}}=\frac{{{fm(abs(v[0]),0)}}}{{{fm(A_p,0)}}}+\frac{{{fm(abs(v[4])+abs(v[5]),0)}}}{{{fm(S_p,0)}}}={fm(s,1)}\ \text{{MPa}}\le{fm(s_lim,0)}"],
        s/s_lim, f"Esfuerzos de barra de RISA V19 ({donde(w)}). Esquina del poste: las dos flexiones suman (cota). S con radios r = 2t (numérico).")

# S3 grupo de filetes en la cara del TS: 2 frentes (filete 6, a 4,24) + 2 cartelas (filete 5 doble, a 7). Esfuerzos de RISA (max est. 1; 2).
a6, a5 = 0.707*6, 0.707*5
Lf_tot = 2*fl
Iw = 2*(a6*fl)*40**2 + 2*(2*a5)*(140**3-40**3)/3
Aw = 2*a6*fl + 2*(2*a5)*100
def _s3(v):
    N, Mt = abs(v[0]), abs(v[4])
    sw = N/Aw + Mt*140/Iw; tw = abs(v[2])/(2*2*a5*100)
    swf = N/Aw + Mt*40/Iw; twH = abs(v[1])/(2*a6*fl)
    return max(m.sqrt(sw**2 + 2*tw**2), m.sqrt(swf**2 + 2*twH**2)), sw, tw, swf, twH
swcp, v3, w3 = gov('fijo', '12', lambda v: _s3(v)[0])
_, sw, tw, swf, twH = _s3(v3)
Mt = abs(v3[4])
add("S3", "Soldaduras", "Grupo de filetes poste–TS (frentes + cartelas), fijo", "ISO 5049-1 §6.1, t.10",
    [rf"I_w=2\,a_6\,\ell_f\,40^2+2\,(2a_5)\frac{{140^3-40^3}}{{3}}={fm(Iw/1e6,2)}\cdot10^6\ \text{{mm}}^4\qquad A_w={fm(Aw,0)}\ \text{{mm}}^2",
     rf"N={fm(abs(v3[0])/1e3,2)}\ \text{{kN}}\quad M_y={fm(Mt/1e6,3)}\ \text{{kN·m}}\quad V_z={fm(abs(v3[2])/1e3,2)}\quad V_y={fm(abs(v3[1])/1e3,2)}\ \text{{kN}}\ (\times\nu,\ \text{{RISA}})",
     rf"\sigma_w=\frac{{N}}{{A_w}}+\frac{{M_y\cdot140}}{{I_w}}={fm(sw,1)}\qquad \tau_w=\frac{{V_z}}{{4\,a_5\cdot100}}={fm(tw,1)}\ \text{{MPa}}",
     rf"\text{{frentes: }}\sigma_w=\frac{{N}}{{A_w}}+\frac{{M_y\cdot40}}{{I_w}}={fm(swf,1)}\qquad \tau_H=\frac{{V_y}}{{2a_6\ell_f}}={fm(twH,1)}",
     rf"\sigma_{{wcp}}=\max\left(\sqrt{{\sigma_w^2+2\tau_w^2}};\sqrt{{\sigma_{{w,f}}^2+2\tau_H^2}}\right)={fm(swcp,1)}\ \text{{MPa}}\le{fm(w_lim,1)}"],
    swcp/w_lim, f"Esfuerzos de RISA ({donde(w3)}). Frentes: parte plana 54,6, filete 6 (a = 4,24). Cartelas: 100 sobre el TS, filete 5 doble. Todo en tracción del lado conservador. El momento longitudinal M_z va por las cubrejuntas (S4).")
Fc, vFc, wFc = gov('fijo', '12', lambda v: (abs(v[0])/Aw + abs(v[4])*90/Iw)*(2*a5*100))   # fuerza que una cartela baja a la cara del TS (resultante a x = 90)

# S4 cubrejuntas: momento longitudinal M_z de RISA (max est. 1; 2) – filete 5 sobre la cara del TS (borde 50 + 2 laterales) y chapa
for id_, nm, g in (("S4", "fijo", "fijo"), ("S4b", "deslizante", "desl")):
    F, v, w = gov(g, '12', lambda v: abs(v[5])/bp)   # brazo 80: la compresión baja por apoyo de la pared del poste
    tau = F/(a5*144)
    sc = F/(50*tp)
    add(id_, "Soldaduras", f"Cubrejuntas, {nm}: filete al TS y chapa", "ISO 5049-1 §6.1, t.10 · §5.3",
        [rf"F=\frac{{|M_z|}}{{80}}=\frac{{{fm(abs(v[5])/1e6,3)}\cdot10^6}}{{80}}={fm(F/1e3,1)}\ \text{{kN}}\ (\times\nu,\ \text{{RISA}})",
         rf"\tau_w=\frac{{F}}{{a_5\cdot144}}=\frac{{{fm(F,0)}}}{{3{{,}}54\cdot144}}={fm(tau,1)}\le{fm(w_lim,1)}\qquad \sigma_{{chapa}}=\frac{{F}}{{50\cdot6{{,}}35}}={fm(sc,1)}\le{fm(s_lim,0)}"],
        max(tau/w_lim, sc/s_lim), f"M_z de RISA ({donde(w)}). Borde de 50 + 2 laterales de 47 = 144 mm de filete 5. Gobierna el mayor de los dos usos.")

# S5 torsión del TS bajo el fijo: RISA, bloque 9 de la barra M42 (ts_global.py, Bredt)
_TS = _j.load(open(HERE / 'ts_global.json'))
tau = _TS['M306|I-III']['tau']
add("S5", "TS 80×80×6,35", "Torsión del TS bajo el poste fijo (Bredt, RISA)", "ISO 5049-1 §5.3",
    [rf"\tau=\frac{{T}}{{2A_m t}}={fm(tau,1)}\ \text{{MPa}}\ (\times\nu)\le{fm(t_lim,1)}"],
    tau/t_lim, "T: máximo de la barra M42 (bajo M306 y M308) en los casos I–III, bloque 9 de RISA V19 (ts_global.py). A_m = 73,65².")

# S6 / S7 pared del TS: CIRSOC 302-2005 cap. 8 (CIRSOC 301-2018 cap. K remite ahí; regla de Fede del 9 dic: ISO + CIRSOC).
# Unidades del reglamento: cm, MPa -> kN (factor 10^-1). Cargas ×ν de RISA contra φ·Rn (criterio de diseño del subproyecto).
# Tubo IRAM-IAS U 500-2592 (con costura): φ = 0,95 (fluencia) y 0,70 (pandeo localizado).
# f: máxima compresión del TS en la ubicación (ts_global.py, bloque 9 de RISA V19, barra M42 bajo los fijos, ×ν): 30,6 MPa.
f_ts = max(-v['smin'] for k, v in _TS.items() if k.endswith('|I-III'))
kp = min(1.0, 1 - 0.3*(f_ts/fy) - 0.3*(f_ts/fy)**2)
Bc, tc, t1c, Nc = bp/10, tp/10, tp/10, 100/10
Rn6 = fy*tc**2/(1-t1c/Bc)*(2*Nc/Bc + 4*m.sqrt(1-t1c/Bc))*kp/10
phi6 = 0.95
add("S6", "TS 80×80×6,35", "Cara del TS bajo la cartela (fuerza longitudinal en el centro de la cara)", "CIRSOC 302-2005 §8.2 (b), ec. 8.2.2",
    [rf"k_p=1-0{{,}}3\frac{{f}}{{F_y}}-0{{,}}3\left(\frac{{f}}{{F_y}}\right)^2=1-0{{,}}3\cdot\frac{{{fm(f_ts,1)}}}{{235}}-0{{,}}3\left(\frac{{{fm(f_ts,1)}}}{{235}}\right)^2={fm(kp,3)}",
     rf"R_n=\frac{{F_y t^2}}{{1-t_1/B}}\left[\frac{{2N}}{{B}}+4\sqrt{{1-t_1/B}}\right]k_p\,10^{{-1}}=\frac{{235\cdot0{{,}}635^2}}{{{fm(1-t1c/Bc,4)}}}\left[\frac{{2\cdot10}}{{8}}+4\cdot{fm(m.sqrt(1-t1c/Bc),3)}\right]{fm(kp,3)}\cdot0{{,}}1={fm(Rn6,1)}\ \text{{kN}}",
     rf"F_c=\left(\frac{{N}}{{A_w}}+\frac{{M_y\cdot90}}{{I_w}}\right)2a_5\cdot100={fm(Fc/1e3,1)}\ \text{{kN}}\ (\times\nu,\ \text{{RISA}})\le\phi R_n=0{{,}}95\cdot{fm(Rn6,1)}={fm(phi6*Rn6,1)}\ \text{{kN}}"],
    Fc/1e3/(phi6*Rn6), f"F_c con N y M_y de RISA ({donde(wFc)}). N = 100 mm de cartela sobre el TS; espesor de la cartela 6,35. f: máxima compresión de las transversales bajo los postes (RISA V19, bloque 9, ×ν). φ de tubo con costura.")
# S7: frente comprimido del poste = fuerza transversal en todo el ancho (b1 = B): §8.1 (b)(2), fluencia local (8.1.3) y pandeo localizado (8.1.4) de las paredes laterales
Rc = 2*tp/10                       # radio exterior de esquina r = 2t (S18-1, STEP)
Nb = tp/10                         # longitud de apoyo a lo largo del TS: pared del poste (sin contar el filete: cota)
hc = (bp - 2*2*tp)/10              # parte plana de la pared lateral (80 − 2·2t)
Rn73 = 2*(5*Rc + Nb)*fy*tc/10
Rn74 = 0.16*tc**2*(1 + 3*Nb/hc)*m.sqrt(E*fy)
Cf, v7, w7 = gov('fijo', '12', lambda v: abs(v[4])/(bp-tp) + abs(v[0])/2)
U7 = max(Cf/1e3/(0.95*Rn73), Cf/1e3/(0.70*Rn74))
add("S7", "TS 80×80×6,35", "Paredes laterales del TS bajo el frente comprimido del poste (ancho cargado = B)", "CIRSOC 302-2005 §8.1 (b)(2), ec. 8.1.3 y 8.1.4",
    [rf"R_{{n,\mathrm{{fluencia}}}}=2(5R+N)F_y t\,10^{{-1}}=2(5\cdot{fm(Rc,2)}+{fm(Nb,3)})\cdot235\cdot0{{,}}635\cdot0{{,}}1={fm(Rn73,1)}\ \text{{kN}}",
     rf"R_{{n,\mathrm{{pandeo}}}}=0{{,}}16\,t^2\left[1+3\frac{{N}}{{h}}\right]\sqrt{{E F_y}}=0{{,}}16\cdot0{{,}}635^2\left[1+3\frac{{{fm(Nb,3)}}}{{{fm(hc,2)}}}\right]\sqrt{{210000\cdot235}}={fm(Rn74,1)}\ \text{{kN}}",
     rf"C=\frac{{|M_y|}}{{73{{,}}65}}+\frac{{|N|}}{{2}}={fm(Cf/1e3,1)}\ \text{{kN}}\ (\times\nu)\qquad U=\max\left(\frac{{C}}{{0{{,}}95R_{{n,f}}}};\frac{{C}}{{0{{,}}70R_{{n,p}}}}\right)"],
    U7, f"M_y y N de RISA ({donde(w7)}). Todo el momento por los frentes (sin ayuda de las cartelas): cota. R = 2t y h = 80 − 4t (STEP, S18-1). N = espesor de la pared del poste, sin el filete: cota.")

# S8 cartela: pandeo de chapa (ISO §5.4.1: método del fabricante, con origen declarado) + filete a poste
b_c = 100*90/m.hypot(100, 80)                 # distancia del vértice al borde libre
s_vki = 0.425*m.pi**2*E/(12*(1-0.3**2))*(tp/b_c)**2
T8 = [(192,192),(200,198),(210,204),(220,208),(230,211),(240,214),(250,216),(260,218),(270,219),(280,221),(290,222),(300,223),
      (320,225),(340,227),(360,228),(380,229),(400,230),(420,231),(440,232),(460,232),(480,233),(500,233),(550,234),(600,235),
      (650,235),(700,236),(800,237),(1000,237),(2000,239)]          # ISO t.8, Fe 360 (leída en la sesión)
def t8(v):
    if v <= 157: return v
    if v < 192: return v
    for (x1,y1),(x2,y2) in zip(T8,T8[1:]):
        if x1 <= v <= x2: return y1+(y2-y1)*(v-x1)/(x2-x1)
    return 240.0
s_vk = t8(s_vki)
s_c = Fc/(tp*b_c)
add("S8", "Cartelas 6,35 (tubo 120×120)", "Pandeo de la cartela (borde libre)", "ISO 5049-1 §5.4.1, §5.4.3, t.7, t.8",
    [rf"b=\frac{{100\cdot90}}{{\sqrt{{100^2+80^2}}}}={fm(b_c,1)}\qquad \sigma_{{vki}}=k\frac{{\pi^2E}}{{12(1-\nu^2)}}\left(\frac{{t}}{{b}}\right)^2=0{{,}}425\cdot\frac{{\pi^2\cdot210\,000}}{{10{{,}}92}}\left(\frac{{6{{,}}35}}{{{fm(b_c,1)}}}\right)^2={fm(s_vki,0)}\ \text{{MPa}}",
     rf"\sigma_{{vk}}={fm(s_vk,0)}\ \text{{(t.8)}}\qquad \sigma=\frac{{F_c}}{{t\,b}}=\frac{{{fm(Fc,0)}}}{{6{{,}}35\cdot{fm(b_c,1)}}}={fm(s_c,1)}\le\sigma_{{vk}}\frac{{\nu}}{{\nu_B}}={fm(s_vk,0)}"],
    s_c/s_vk, "k = 0,425: placa con un borde libre (Timoshenko y Gere), origen declarado según §5.4.1. ν_B = 1,5 (t.7, ala, caso I) = ν.")
tcw = Fc/(2*a5*90)
add("S8b", "Soldaduras", "Filete cartela–poste (5 doble, 90)", "ISO 5049-1 §6.1, t.10",
    [rf"\tau_w=\frac{{F_c}}{{2a_5\cdot90}}=\frac{{{fm(Fc,0)}}}{{7{{,}}07\cdot90}}={fm(tcw,1)}\le{fm(w_lim,1)}"], tcw/w_lim)

# S9 asiento ½″
q = Fv_f/180                                 # el fijo es el mismo detalle con más peso
sa = q*50**2/2/(90*t12**2/6)
add("S9", "Asiento ½″", "Asiento: voladizo fuera del poste", "ISO 5049-1 §5.3",
    [rf"\sigma=\frac{{q\,\ell^2/2}}{{b\,t^2/6}}=\frac{{{fm(q,1)}\cdot50^2/2}}{{90\cdot12{{,}}7^2/6}}={fm(sa,1)}\le{fm(s_lim,0)}"], sa/s_lim,
    "S18-2: carga del ala uniforme en los 180 de calce; ℓ = 50 cargado fuera de la cara del poste. Peso del fijo (" + f"{Fv_f/1e3:.1f}".replace(".", ",") + " kN, V19).")
# S9b: momento en el nivel del asiento, RISA (max est. 4; 5), el mayor de M_y y M_z (cota)
for id_, nm, g in (("S9b", "fijo", "fijo"), ("S9c", "deslizante", "desl")):
    M9, v9, w9 = gov(g, '45', lambda v: max(abs(v[4]), abs(v[5])))
    mz = M9/214
    Tw = mz*67
    J = (90+90)*t12**3/3
    tL = Tw*t12/J
    add(id_, "Asiento ½″", f"L asiento + chapa vertical ({nm}): torsión de cada ala fuera del poste", "ISO 5049-1 §5.3",
        [rf"M={fm(M9/1e6,3)}\ \text{{kN·m}}\ (\times\nu,\ \text{{RISA}})\qquad m=\frac{{M}}{{214}}={fm(mz,0)}\ \tfrac{{\text{{N·mm}}}}{{\text{{mm}}}}\qquad T=m\cdot67={fm(Tw/1e3,1)}\ \text{{kN·mm}}",
         rf"\tau=\frac{{T\,t}}{{J}}=\frac{{{fm(Tw,0)}\cdot12{{,}}7}}{{(90+90)\cdot12{{,}}7^3/3}}={fm(tL,1)}\le{fm(t_lim,1)}"], tL/t_lim,
        f"Momento del poste en el nivel del asiento ({donde(w9)}), repartido en los 214 de chapa. Sección abierta en L (Saint-Venant).")
# S10 filete asiento–poste (5, contorno, partes planas): esfuerzos de RISA en el nivel del asiento (max est. 4; 5)
Iw2 = 2*fl*40**2 + 2*fl**3/12
Lw2 = 4*fl
rp2 = m.hypot(40, fl/2); Jw2 = 2*Iw2
def _s10(v):
    M = abs(v[4]) + abs(v[5])
    st_ = (-v[0]/Lw2 + M*40/Iw2)/a5; sc_ = (v[0]/Lw2 + M*40/Iw2)/a5
    tv = (m.hypot(v[1], v[2])/Lw2 + abs(v[3])*rp2/Jw2)/a5
    return max(m.sqrt(st_**2+2*tv**2)/w_lim, m.sqrt(sc_**2+2*tv**2)/wc_lim), st_, sc_, tv
for id_, nm, g in (("S10", "fijo", "fijo"), ("S10b", "deslizante", "desl")):
    U10, v, w = gov(g, '45', lambda v: _s10(v)[0])
    _, st_, sc_, tv = _s10(v)
    add(id_, "Soldaduras", f"Filete asiento–poste (5, contorno), {nm}", "ISO 5049-1 §6.1, t.10",
        [rf"N={fm(v[0]/1e3,2)}\ \text{{kN}}\quad V={fm(m.hypot(v[1],v[2])/1e3,2)}\ \text{{kN}}\quad T={fm(v[3]/1e6,3)}\quad M_y={fm(v[4]/1e6,3)}\quad M_z={fm(v[5]/1e6,3)}\ \text{{kN·m}}\ (\times\nu,\ \text{{RISA}})",
         rf"I_\ell=2\,\ell_f\,40^2+2\,\frac{{\ell_f^3}}{{12}}={fm(Iw2,0)}\ \text{{mm}}^3\qquad L_\ell=4\,\ell_f={fm(Lw2,1)}\ \text{{mm}}",
         rf"\sigma_w=\frac{{1}}{{a_5}}\left(\mp\frac{{N}}{{L_\ell}}+\frac{{(|M_y|+|M_z|)\,40}}{{I_\ell}}\right)={fm(st_,1)}\ \text{{(tracción)}};\ {fm(sc_,1)}\ \text{{(compresión)}}",
         rf"\tau_w=\frac{{1}}{{a_5}}\left(\frac{{V}}{{L_\ell}}+\frac{{T\,r}}{{2I_\ell}}\right)={fm(tv,1)}\ \text{{MPa}}",
         rf"U=\max\left(\frac{{\sqrt{{\sigma_{{w,t}}^2+2\tau_w^2}}}}{{{fm(w_lim,1)}}};\frac{{\sqrt{{\sigma_{{w,c}}^2+2\tau_w^2}}}}{{{fm(wc_lim,1)}}}\right)={fm(U10,2)}"],
        U10, f"Esfuerzos de RISA en el nivel del asiento ({donde(w)}); la est. 5 queda sobre el asiento real: cota. Solo las partes planas (4 × 54,6); r = {fm(rp2,1)}. Las dos flexiones suman en la esquina: cota.")

# S11 chapa vertical ½″
sv_r = Ft*47.5/(214*t12**2/6); sv_c = Ft*47/(122*t12**2/6)
add("S11", "Chapa vertical ½″", "Chapa vertical: flexión", "ISO 5049-1 §5.3",
    [rf"\sigma=\frac{{F_t\cdot47{{,}}5}}{{214\cdot12{{,}}7^2/6}}=\frac{{{fm(Ft,0)}\cdot47{{,}}5}}{{{fm(214*t12**2/6,0)}}}={fm(sv_r,1)}\le{fm(s_lim,0)}"],
    sv_r/s_lim, "Contacto alma–chapa repartido en los 214 × 85 (chapa y alma planas; criterio de Fede, 07/12).")
# S12 filetes chapa vertical–asiento (8 lado HEB + 4 lado cinta). Tracción del lado cinta (filete 4)
lev = t12 + 4/3 + 8/3
a4, a8 = 0.707*4, 0.707*8
for id_, nm, b in (("S12", "repartido", 214),):
    mm_ = Ft*47.5/b
    T4 = mm_/lev/a4; tv = Ft/b/(a4+a8)
    add(id_, "Soldaduras", f"Filetes chapa vertical–asiento, contacto {nm}", "ISO 5049-1 §6.1, t.10",
        [rf"m=\frac{{F_t\cdot47{{,}}5}}{{{b}}}={fm(mm_,0)}\qquad \sigma_{{w,4}}=\frac{{m}}{{z\,a_4}}=\frac{{{fm(mm_,0)}}}{{{fm(lev,1)}\cdot2{{,}}83}}={fm(T4,1)}\qquad \tau_w={fm(tv,1)}",
         rf"\sigma_{{wcp}}=\sqrt{{\sigma_w^2+2\tau_w^2}}={fm(m.sqrt(T4**2+2*tv**2),1)}\le{fm(w_lim,1)}"],
        m.sqrt(T4**2+2*tv**2)/w_lim, "z = brazo entre gargantas (12,7 + 4/3 + 8/3). El empuje va hacia el HEB: el filete 4 (lado cinta) queda traccionado.")

# S13 bulón deslizante (sin pretensar, I18-1) – t.11 fila 5.6 como cota inferior
As = 245.0
tb = Fup/As; bb_w = Fup/(20*7.0)
add("S13", "Bulones", "Bulón deslizante M20 10.9: corte y aplastamiento en el alma", "ISO 5049-1 §6.2.2, t.11",
    [rf"\tau=\frac{{F_{{up}}}}{{A_s}}=\frac{{{fm(Fup,0)}}}{{245}}={fm(tb,1)}\le{fm(b_tau,1)}\qquad \sigma_L=\frac{{F_{{up}}}}{{d\,t_w}}=\frac{{{fm(Fup,0)}}}{{20\cdot7}}={fm(bb_w,1)}\le{fm(b_bear,1)}"],
    max(tb/b_tau, bb_w/b_bear), "F_up: levantamiento máximo de los deslizantes en V19 (LC 8–93). Límites de la fila 5.6 (10.9 no está en la tabla): cota inferior.")
# S14 arandela-placa 8 mm
sap = Fup*22/4/(80*8**2/6)
add("S14", "Bulones", "Arandela-placa 8 mm sobre el ovalado", "ISO 5049-1 §5.3 · AISC 360-22 J3.2 (espesor ≥ 5/16″)",
    [rf"\sigma=\frac{{F_{{up}}\cdot22/4}}{{80\cdot8^2/6}}={fm(sap,1)}\le{fm(s_lim,0)}"], sap/s_lim,
    "AISC J3.2 leída en fuente secundaria (S19-4).")
# S15 HSFG fijo
add("S15", "Bulones", "Bulón fijo M20 10.9 pretensado: deslizamiento", "ISO 5049-1 §6.3, t.12–t.14",
    [rf"T_a=\frac{{F\,\mu\,n}}{{\nu_T}}=\frac{{155\cdot0{{,}}3\cdot1}}{{1{{,}}4}}=33{{,}}2\ \text{{kN}}\qquad U=\frac{{H_{{fijo}}}}{{T_a}}=\frac{{{fm(Hf/1e3,1)}}}{{33{{,}}2}}"],
    Hf/Ta, "H ×ν contra T_a de caso I (que ya tiene ν_T = 1,4): doble seguridad, cota. μ 0,3 exige quitar pintura y óxido de las caras en contacto (t.12).")
# S16 alma de la UPN 140 (cinta): flexión local por el contacto
L_ = 129.0; a1 = 44.5; lb = 84.5
for id_, nm, b in (("S16", "repartido", 214),):
    p = Ft/(b*85)
    R = p*lb*(lb/2)/L_
    xz = R/p
    Mx = R*a1 + R*xz - p*xz**2/2
    sw_ = 6*Mx/7.0**2
    add(id_, "Cinta (existente)", f"Alma UPN 140: flexión local por el contacto, {nm}", "ISO 5049-1 §5.3",
        [rf"p=\frac{{F_t}}{{{b}\cdot85}}={fm(p,3)}\ \text{{MPa}}\qquad M_{{max}}={fm(Mx,0)}\ \tfrac{{\text{{N·mm}}}}{{\text{{mm}}}}\qquad \sigma=\frac{{6M}}{{t_w^2}}=\frac{{6\cdot{fm(Mx,0)}}}{{7^2}}={fm(sw_,1)}\le{fm(s_lim,0)}"],
        sw_/s_lim, "Faja del alma simplemente apoyada entre planos medios de las alas (luz 129, STEP), carga entre 5 y 90 desde la cara inferior. Material de la cinta: S19-5.")

# ================================================================== FATIGA (clase C: t.21 tracción y compresión; t.24 corte)
# Lectura digital de las curvas (S-025, fatiga de barras Rev. 9): curvas_iso5049_t20_t21.json; claves C_t_* (tracción) y C_c_* (compresión).
_CV = _j.load(open(HERE / "curvas_iso5049_t20_t21.json"))
import numpy as _np
sD = {"K3": _CV["C_t_K3"][0], "K4": _CV["C_t_K4"][0]}      # κ = −1
def sDk(case, k):
    return float(_np.interp(k, _CV["kappa"], _CV[f"C_t_{case}"]))
tDw_m1 = 56.0                                  # t.24, soldaduras, Fe 360, clase C, κ = -1: lectura ≈ 58 en la sesión (pág. 39), −3 % (cota)
Fts = Ft*srv
_PR = _j.load(open(HERE / 'postes_risa.json'))     # postes_risa.py: tensiones de esquina de RISA (bloque 12), caso I / 1,5, por contrapeso
for id_, nm, g in (("F1", "fijo", True), ("F2", "deslizante", False)):
    k_, d_ = max(((k, x) for k, x in _PR.items() if (k.split('|')[0] in FIX) == g and k[-1] in '123'), key=lambda t: t[1]['U_K3'])
    q_ = d_['K3_dato']
    add(id_, "Fatiga", f"Poste {nm}: pies de filete de cartelas y cubrejuntas (metal base)", "ISO 5049-1 §7, t.18 (342 y 345, K3), t.21",
        [rf"\sigma_{{max}}={fm(q_['smax'],1)}\quad \sigma_{{min}}={fm(q_['smin'],1)}\ \text{{MPa}}\quad \kappa={fm(q_['kappa'],2)}\qquad \sigma_D(\kappa)\ \text{{(clase C, K3)}}={fm(q_['sD'],1)}\ \text{{MPa}}"],
        d_['U_K3'], f"Tensiones de esquina de RISA (bloque 12), barra {k_.split('|')[0]}, est. {k_[-1]}, contrapeso {q_['cp']} kN: 7 posiciones × LC 8–17, /1,5 (postes_risa.py). Los pies de filete (cubrejunta 50×120: 60 sobre la cara del TS; cartela: 90; es decir 100 a 130 del eje) quedan entre las est. 2 y 3: se toma la peor de las est. 1–3.", "fatiga")
# F3 garganta de las cubrejuntas (fijo): M_z de RISA, caso I / 1,5, alternado (κ = −1, cota)
F3v, v, w = gov('fijo', '12', lambda v: abs(v[5])/bp/(a5*144)*srv, LC_I)
add("F3", "Fatiga", "Garganta de las cubrejuntas (fijo), corte alternado", "ISO 5049-1 §7, t.24 (soldaduras, clase C)",
    [rf"\tau_w=\frac{{|M_z|}}{{80\cdot a_5\cdot144}}\cdot\frac{{1}}{{1{{,}}5}}={fm(F3v,1)}\ \text{{MPa}}\quad(\kappa=-1)\qquad \tau_D={fm(tDw_m1,0)}\ \text{{MPa}}"],
    F3v/tDw_m1, f"M_z de RISA ({donde(w)}). κ = −1 como cota.", "fatiga")
k0K4, k0K3 = sDk("K4", 0), sDk("K3", 0)
# Chapa vertical, su filete 4 y el asiento: F_t de la interfaz por apoyo (poste + saliente, RISA). Fatiga con el rango real:
# fijo: iface_fijo.py (bloque 10, caso I, por LC) -> F_t de 7,5 a 9,7 kN, nunca se invierte: κ = F_t,min/F_t,max por contrapeso.
# deslizante: κ = 0 (de 0 al máximo), cota.
_IF = _j.load(open(HERE / 'iface_fijo.json'))
def _kfijo():
    best = None
    for cp in ('27.5', '40'):
        for p_ in FIX:
            fz = [abs(v[2]) for r, dd in _IF.items() if r.endswith('_' + cp) for v in dd[p_].values()]
            c = (max(fz), min(fz)/max(fz), p_, cp, min(fz))
            if best is None or c[0]/sDk("K4", c[1]) > best[0]/sDk("K4", best[1]): best = c
    return best
Ftf_I, kf, pf, cpf, Ftf_min = _kfijo()
Ftf_I *= 1e3; Ftf_min *= 1e3
Ftd = _C['desl']['Ft_D']*1e3
FAT = (("fijo", Ftf_I, kf, f"F_t de {fm(Ftf_min/1e3,2)} a {fm(Ftf_I/1e3,2)} kN (×ν, {pf}, contrapeso {cpf} kN; iface_fijo.py): κ = {fm(kf,2)}"),
       ("deslizante", Ftd, 0.0, "κ = 0 (de 0 al máximo): cota"))
for (nm, Fx, k, why), (i5, i6, i10) in zip(FAT, (("F5", "F6", "F10"), ("F5b", "F6b", "F10b"))):
    T4 = Fx*47.5/214/lev/a4*srv
    add(i5, "Fatiga", f"Filete 4 chapa vertical–asiento ({nm})", "ISO 5049-1 §7, t.18 (452, K4), t.21",
        [rf"\sigma_w=\frac{{F_t\cdot47{{,}}5}}{{214\,z\,a_4}}\cdot\frac{{1}}{{1{{,}}5}}={fm(T4,1)}\ \text{{MPa}}\quad\kappa={fm(k,2)}\qquad \sigma_D(\kappa)\ \text{{(K4)}}={fm(sDk('K4',k),1)}"],
        T4/sDk("K4", k), why + ".", "fatiga")
    sv = Fx*47.5/(214*t12**2/6)*srv
    add(i6, "Fatiga", f"Chapa vertical ½″ ({nm}): pie de los filetes (metal base)", "ISO 5049-1 §7, t.18 (452, K4), t.21",
        [rf"\sigma=\frac{{F_t\cdot47{{,}}5}}{{214\cdot12{{,}}7^2/6}}\cdot\frac{{1}}{{1{{,}}5}}=\frac{{{fm(Fx,0)}\cdot47{{,}}5}}{{{fm(214*t12**2/6,0)}}}\cdot\frac{{1}}{{1{{,}}5}}={fm(sv,1)}\ \text{{MPa}}\quad\kappa={fm(k,2)}\qquad \sigma_D(\kappa)\ \text{{(K4)}}={fm(sDk('K4',k),1)}"],
        sv/sDk("K4", k), why + ". Caso 452: la chapa vertical transmite la carga por el doble filete a flexión.", "fatiga")
    add(i10, "Fatiga", f"Asiento ({nm}): pie de los filetes de la chapa vertical (metal base)", "ISO 5049-1 §7, t.18 (331, K3), t.21",
        [rf"\sigma=\frac{{6m}}{{t^2}}\cdot\frac{{1}}{{1{{,}}5}}={fm(sv,1)}\ \text{{MPa}}\quad\kappa={fm(k,2)}\qquad \sigma_D(\kappa)\ \text{{(K3)}}={fm(sDk('K3',k),1)}"],
        sv/sDk("K3", k), why + ". En la esquina de la L el momento de la base de la chapa vertical pasa entero al asiento.", "fatiga")
tDp_m1 = 65.0                                  # t.24, metal base, Fe 360, clase C, κ = -1: lectura ≈ 67 en la sesión (pág. 39), −3 % (cota)
taus = _TS['M306|I']['tau']*srv
add("F9", "Fatiga", "TS bajo el poste fijo: corte por torsión alternada (metal base)", "ISO 5049-1 §7, t.24 (metal base, clase C)",
    [rf"\tau_s=\frac{{\tau_I}}{{1{{,}}5}}={fm(taus,1)}\ \text{{MPa}}\quad(\kappa=-1)\qquad \tau_D={fm(tDp_m1,0)}\ \text{{MPa}}"],
    taus/tDp_m1, "τ_I: torsión de RISA en la barra M42, caso I (bloque 9, ts_global.py), sin rozamiento. La tensión normal global del TS va en F11.", "fatiga")
# F11 TS bajo el poste fijo: tensión normal global (RISA V19, bloque 9, caso I / 1,5) en los pies de filete de cartelas y cubrejuntas sobre el TS
_g = _TS['M306|I']                                   # barra M42 (bajo M306 y M308)
gmax, gmin = _g['smax']*srv, _g['smin']*srv
g_hi, g_lo = (gmin, gmax) if abs(gmin) >= abs(gmax) else (gmax, gmin)
kg = g_lo/g_hi
sdg = float(_np.interp(kg, _CV['kappa'], _CV['C_c_K3' if g_hi < 0 else 'C_t_K3']))
add("F11", "Fatiga", "TS bajo el poste fijo: tensión normal global en los pies de filete (metal base)", "ISO 5049-1 §7, t.18 (345, K3), t.21",
    [rf"\sigma_{{max}}={fm(g_hi,1)}\quad \sigma_{{min}}={fm(g_lo,1)}\ \text{{MPa}}\quad \kappa={fm(kg,2)}\qquad \sigma_D={fm(sdg,1)}\ \text{{MPa}}"],
    abs(g_hi)/sdg, "Extremos de toda la barra M42 en el caso I (bloque 9 de RISA, /1,5): cota sin reconstruir el punto del pie del poste. La flexión local de la pared bajo la cartela va al modelo de IDEA.", "fatiga")
# F12 filete asiento–poste: fatiga con RISA (max est. 4; 5), por esquina y contrapeso (7 posiciones × LC 8–17, /1,5).
# Caso de la t.18: SUPUESTO S-U01 = K4 (el más severo de los filetes), a confirmar con la t.18.
def _f12(g):
    best = (0,)
    for cp in ('27.5', '40'):
        runs = {r for r in _PF if r.endswith('_' + cp)}
        for p_ in {p for r in runs for p in _PF[r]}:
            if (p_ in FIX) != (g == 'fijo'): continue
            for s_ in '45':
                V = [_PF[r][p_][s_][str(lc)] for r in runs for lc in LC_I]
                for sy in (1, -1):
                    for sz in (1, -1):
                        sg = [(-v[0]*1e3/Lw2 + (sy*v[4] + sz*v[5])*1e6*40/Iw2)/a5*srv for v in V]
                        hi = max(sg, key=abs); lo = min(sg) if hi > 0 else max(sg); k = lo/hi
                        sd = float(_np.interp(k, _CV['kappa'], _CV['C_t_K4' if hi > 0 else 'C_c_K4']))
                        if abs(hi)/sd > best[0]: best = (abs(hi)/sd, hi, lo, k, sd, p_, s_, cp)
    return best
for id_, nm, g in (("F12", "fijo", "fijo"), ("F12b", "deslizante", "desl")):
    u_, hi, lo, k, sd, p_, s_, cp = _f12(g)
    add(id_, "Fatiga", f"Filete asiento–poste ({nm})", "ISO 5049-1 §7, t.18 (K4: SUPUESTO S-U01), t.21",
        [rf"\sigma_{{max}}={fm(hi,1)}\quad \sigma_{{min}}={fm(lo,1)}\ \text{{MPa}}\quad \kappa={fm(k,2)}\qquad \sigma_D(\kappa)\ \text{{(clase C, K4)}}={fm(sd,1)}\ \text{{MPa}}"],
        u_, f"σ_w de la esquina más cargada con N, M_y y M_z de RISA ({p_}, est. {s_}, contrapeso {cp} kN; 7 posiciones × LC 8–17, /1,5). Caso K4 asignado como SUPUESTO S-U01.", "fatiga")
add("F7", "Fatiga", "Bulón fijo pretensado", "ISO 5049-1 §7.3", [r"\text{HSFG según §6.3: no requiere verificación a fatiga}"], 0.0, "", "fatiga")
add("F8", "Fatiga", "Bulón deslizante", "ISO 5049-1 §6.2.2 · I18-1",
    [r"\text{Sin levantamiento en servicio: no recibe carga cíclica (interpretación I18-1 aprobada)}"], 0.0,
    f"Levantamiento máximo de los deslizantes en V19: {fm(Fup/1e3,2)} kN (LC 8–93, ×ν). El criterio W12 de la t.18 queda a releer (pendiente).", "fatiga")

# ------------------------------------------------------------------ desglose de factores (D-65, D-66)
# Estática: U = esfuerzo ×ν / resistencia (ISO) o ×ν / φ·Rn (CIRSOC 302). Sin φ: U·φ. FS limpio = resistencia / esfuerzo sin ν = ν/(U·φ).
# ν del caso de la combinación que gobierna (LC de la nota). Sin LC (fuerzas de interfaz, envolvente casos I–III): cota con ν mínimo 1,2 (FS ≥).
# Fatiga: cargas de caso I sin ν (÷1,5) contra el admisible de fatiga de la tabla: FS = 1/U frente a ese admisible.
import re as _re
GRUPOS = {'I': range(8, 18), 'II': range(18, 54), 'III': range(54, 69)}
NU = {'I': nu_I, 'II': nu_II, 'III': nu_III}
PHI = {'S6': phi6, 'S7': 0.95 if Cf/1e3/(0.95*Rn73) >= Cf/1e3/(0.70*Rn74) else 0.70}
for c in C:
    c['phi'] = PHI.get(c['id'], 1.0)
    lc = _re.findall(r'LC (\d+)', c['nota'])
    cs = next((g for g, r in GRUPOS.items() if lc and int(lc[0]) in r), None)
    c['caso'], c['lc'] = cs, (int(lc[0]) if lc else None)
    c['nu'] = NU[cs] if cs else nu_III
    c['nu_cota'] = cs is None
    if c['tipo'] == 'fatiga':
        c['FS'] = round(1/c['U'], 2) if c['U'] > 0 else None
    else:
        c['FS'] = round(c['nu']/(c['U']*c['phi']), 2) if c['U'] > 0 else None
assert all(c['FS'] is None or c['FS'] > 1 for c in C), 'FS limpio < 1'

json.dump(dict(checks=C, Fc=Fc, S_p=S_p, I_p=I_p, w_lim=w_lim, b_tau=b_tau), open(HERE/"checks.json", "w"), ensure_ascii=False, indent=1)
for c in C:
    print(f"{c['id']:5s} {c['U']:5.2f}  {c['titulo']}")
