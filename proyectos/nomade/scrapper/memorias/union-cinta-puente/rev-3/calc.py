"""Verificación completa de la unión cinta–puente (U6, opción R2) — memoria Rev. 3 (cargas RISA V19, EN CURSO).

Rev. 3 (9 dic 2026), sobre calc_u6.py de la Rev. 2:
  - Sin rozamiento cinta–puente (decisión de Fede, 9 dic): H = fuerza longitudinal de RISA (Fx), tal cual. El rozamiento
    acumulado en el fijo queda PENDIENTE.
  - Fatiga en clase C (Fede, 9 dic; ISO 5049-1 §7.2.1 leída): t.20/21 de la lectura digital de fatiga de barras Rev. 9
    (curvas_iso5049_t20_t21.json, S-025) y t.24 (corte, clase C) leída en la sesión sobre la página 39 del PDF.
  - S6/S7 (pared del TS): CIRSOC 302-2005 cap. 8 en lugar de CIDECT 3 (D-29). Regla de Fede del 9 dic: ISO + CIRSOC;
    AISC solo para pasar resultados de IDEA; Shigley como comparación final.


Todo el cálculo está acá; la aritmética no se hace a mano.
Genera:  checks.json (para el artefacto) y bloques LaTeX que usa build_memoria.py.

Normas leídas en la sesión (04/12/2026):
  ISO 5049-1:1994  §5.3 + t.6 (σa), §5.4 + t.7/t.8 (pandeo), §6.1 + t.9/t.10 (soldaduras),
                   §6.2 + t.11 (bulones), §6.3 + t.12–14 (HSFG), §7 + t.18 (casos), t.20 y t.24 (fatiga clase C; Rev. 2: t.23, clase B)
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

C = []                           # lista de verificaciones
def fm(x, d=1):
    s = f"{x:,.{d}f}".replace(",", "@").replace(".", "{,}").replace("@", "\\,")
    return s
def add(id_, grupo, titulo, ref, eqs, U, nota="", tipo="estática"):
    C.append(dict(id=id_, grupo=grupo, titulo=titulo, ref=ref, eqs=eqs, U=round(U, 3), nota=nota, tipo=tipo))

# ================================================================== ESTÁTICA
# S1 / S2 poste: flexión biaxial en la base (ménsula, sin contar cartelas ni cubrejuntas)
for id_, nm, N, H in (("S1", "fijo", Fv_f, Hf), ("S2", "deslizante", Fv, Hd)):
    Mt, MH = Ft*eF, H*eH
    s = N/A_p + Mt/S_p + MH/S_p
    add(id_, "Poste 80×80×6,35", f"Poste {nm}: flexión biaxial en la base", "ISO 5049-1 §5.3, t.6",
        [rf"M_t=F_t\,e_F={fm(Ft/1e3,1)}\cdot{fm(eF,1)}={fm(Mt/1e6,2)}\ \text{{kN·m}}\qquad M_H=H\,e_H={fm(H/1e3,1)}\cdot{fm(eH,1)}={fm(MH/1e6,2)}\ \text{{kN·m}}",
         rf"\sigma=\frac{{N}}{{A}}+\frac{{M_t}}{{S}}+\frac{{M_H}}{{S}}=\frac{{{fm(N,0)}}}{{{fm(A_p,0)}}}+\frac{{{fm(Mt,0)}}}{{{fm(S_p,0)}}}+\frac{{{fm(MH,0)}}}{{{fm(S_p,0)}}}={fm(s,1)}\ \text{{MPa}}\le{fm(s_lim,0)}"],
        s/s_lim, "Esquina del poste, las dos flexiones suman. S con radios r = 2t (numérico).")

# S3 grupo de filetes en la cara del TS: 2 frentes (filete 6, a 4,24) + 2 cartelas (filete 5 doble, a 7)
a6, a5 = 0.707*6, 0.707*5
Lf_tot = 2*fl
Iw = 2*(a6*fl)*40**2 + 2*(2*a5)*(140**3-40**3)/3
Aw = 2*a6*fl + 2*(2*a5)*100
Mt = Ft*eF
sw = Fv_f/Aw + Mt*140/Iw
tw = Ft/(2*2*a5*100)
swf = Fv_f/Aw + Mt*40/Iw; twH = Hf/(2*a6*fl)          # frentes: además el corte del rozamiento del fijo (revisión independiente)
swcp = max(m.sqrt(sw**2 + 2*tw**2), m.sqrt(swf**2 + 2*twH**2))
add("S3", "Soldaduras", "Grupo de filetes poste–TS (frentes + cartelas), fijo", "ISO 5049-1 §6.1, t.10",
    [rf"I_w=2\,a_6\,\ell_f\,40^2+2\,(2a_5)\frac{{140^3-40^3}}{{3}}={fm(Iw/1e6,2)}\cdot10^6\ \text{{mm}}^4\qquad A_w={fm(Aw,0)}\ \text{{mm}}^2",
     rf"\sigma_w=\frac{{N}}{{A_w}}+\frac{{M_t\cdot140}}{{I_w}}=\frac{{{fm(Fv_f,0)}}}{{{fm(Aw,0)}}}+\frac{{{fm(Mt,0)}\cdot140}}{{{fm(Iw,0)}}}={fm(sw,1)}\qquad \tau_w=\frac{{F_t}}{{4\,a_5\cdot100}}={fm(tw,1)}\ \text{{MPa}}",
     rf"\text{{frentes: }}\sigma_w=\frac{{N}}{{A_w}}+\frac{{M_t\cdot40}}{{I_w}}={fm(swf,1)}\qquad \tau_H=\frac{{H_{{fijo}}}}{{2a_6\ell_f}}=\frac{{{fm(Hf,0)}}}{{2\cdot4{{,}}24\cdot54{{,}}6}}={fm(twH,1)}",
     rf"\sigma_{{wcp}}=\max\left(\sqrt{{\sigma_w^2+2\tau_w^2}};\sqrt{{\sigma_{{w,f}}^2+2\tau_H^2}}\right)={fm(swcp,1)}\ \text{{MPa}}\le{fm(w_lim,1)}"],
    swcp/w_lim, "Frentes: parte plana 54,6, filete 6 (a = 4,24). Cartelas: 100 sobre el TS, filete 5 doble. Todo en tracción del lado conservador.")
Fc = (Fv_f/Aw + Mt*90/Iw)*(2*a5*100)       # fuerza que una cartela baja a la cara del TS (resultante a x = 90)

# S4 cubrejuntas (momento longitudinal) – filete 5 sobre la cara del TS (borde 50 + 2 laterales) y chapa
for id_, nm, H in (("S4", "fijo", Hf), ("S4b", "deslizante", Hd)):
    F = H*eH/bp          # brazo 80: la compresión baja por apoyo de la pared del poste (revisión independiente)
    tau = F/(a5*144)   # filete sobre el TS: borde 50 + 2 × 47 (la parte sobre el TS no cambia con la Rev. 0)
    sc = F/(50*tp)
    add(id_, "Soldaduras", f"Cubrejuntas, {nm}: filete al TS y chapa", "ISO 5049-1 §6.1, t.10 · §5.3",
        [rf"F=\frac{{H\,e_H}}{{80}}=\frac{{{fm(H,0)}\cdot{fm(eH,1)}}}{{80}}={fm(F/1e3,1)}\ \text{{kN}}",
         rf"\tau_w=\frac{{F}}{{a_5\cdot144}}=\frac{{{fm(F,0)}}}{{3{{,}}54\cdot144}}={fm(tau,1)}\le{fm(w_lim,1)}\qquad \sigma_{{chapa}}=\frac{{F}}{{50\cdot6{{,}}35}}={fm(sc,1)}\le{fm(s_lim,0)}"],
        max(tau/w_lim, sc/s_lim), "Borde de 50 + 2 laterales de 47 = 144 mm de filete 5. Gobierna el mayor de los dos usos.")

# S5 torsión del TS bajo el fijo
T = Hf*(eH+40); Am = (bp-tp)**2
tau = T/(2*Am*tp)
add("S5", "TS 80×80×6,35", "Torsión del TS bajo el poste fijo (Bredt)", "ISO 5049-1 §5.3",
    [rf"T=H\,(e_H+40)={fm(Hf/1e3,1)}\cdot{fm((eH+40)/1e3,3)}={fm(T/1e6,2)}\ \text{{kN·m}}\qquad \tau=\frac{{T}}{{2A_m t}}=\frac{{{fm(T,0)}}}{{2\cdot73{{,}}65^2\cdot6{{,}}35}}={fm(tau,1)}\le{fm(t_lim,1)}"],
    tau/t_lim)

# S6 / S7 pared del TS: CIRSOC 302-2005 cap. 8 (CIRSOC 301-2018 cap. K remite ahí; regla de Fede del 9 dic: ISO + CIRSOC).
# Unidades del reglamento: cm, MPa -> kN (factor 10^-1). Cargas ×ν de RISA contra φ·Rn (criterio de diseño del subproyecto).
# Tubo IRAM-IAS U 500-2592 (con costura): φ = 0,95 (fluencia) y 0,70 (pandeo localizado).
# f: máxima compresión del TS en la ubicación (ts_global.py, bloque 9 de RISA V19, barra M42 bajo los fijos, ×ν): 30,6 MPa.
_TS = _j.load(open(HERE / 'ts_global.json'))
f_ts = max(-v['smin'] for k, v in _TS.items() if k.endswith('|I-III'))
kp = min(1.0, 1 - 0.3*(f_ts/fy) - 0.3*(f_ts/fy)**2)
Bc, tc, t1c, Nc = bp/10, tp/10, tp/10, 100/10
Rn6 = fy*tc**2/(1-t1c/Bc)*(2*Nc/Bc + 4*m.sqrt(1-t1c/Bc))*kp/10
phi6 = 0.95
add("S6", "TS 80×80×6,35", "Cara del TS bajo la cartela (fuerza longitudinal en el centro de la cara)", "CIRSOC 302-2005 §8.2 (b), ec. 8.2.2",
    [rf"k_p=1-0{{,}}3\frac{{f}}{{F_y}}-0{{,}}3\left(\frac{{f}}{{F_y}}\right)^2=1-0{{,}}3\cdot\frac{{{fm(f_ts,1)}}}{{235}}-0{{,}}3\left(\frac{{{fm(f_ts,1)}}}{{235}}\right)^2={fm(kp,3)}",
     rf"R_n=\frac{{F_y t^2}}{{1-t_1/B}}\left[\frac{{2N}}{{B}}+4\sqrt{{1-t_1/B}}\right]k_p\,10^{{-1}}=\frac{{235\cdot0{{,}}635^2}}{{{fm(1-t1c/Bc,4)}}}\left[\frac{{2\cdot10}}{{8}}+4\cdot{fm(m.sqrt(1-t1c/Bc),3)}\right]{fm(kp,3)}\cdot0{{,}}1={fm(Rn6,1)}\ \text{{kN}}",
     rf"F_c={fm(Fc/1e3,1)}\ \text{{kN}}\ (\times\nu)\le\phi R_n=0{{,}}95\cdot{fm(Rn6,1)}={fm(phi6*Rn6,1)}\ \text{{kN}}"],
    Fc/1e3/(phi6*Rn6), "N = 100 mm de cartela sobre el TS; espesor de la cartela 6,35 (cartela). f: máxima compresión de las transversales bajo los postes (RISA V19, bloque 9, ×ν). φ de tubo con costura.")
# S7: frente comprimido del poste = fuerza transversal en todo el ancho (b1 = B): §8.1 (b)(2), fluencia local (8.1.3) y pandeo localizado (8.1.4) de las paredes laterales
Rc = 2*tp/10                       # radio exterior de esquina r = 2t (S18-1, STEP)
Nb = tp/10                         # longitud de apoyo a lo largo del TS: pared del poste (sin contar el filete: cota)
hc = (bp - 2*2*tp)/10              # parte plana de la pared lateral (80 − 2·2t)
Rn73 = 2*(5*Rc + Nb)*fy*tc/10
Rn74 = 0.16*tc**2*(1 + 3*Nb/hc)*m.sqrt(E*fy)
Cf = Mt/(bp-tp) + Fv_f/2
U7 = max(Cf/1e3/(0.95*Rn73), Cf/1e3/(0.70*Rn74))
add("S7", "TS 80×80×6,35", "Paredes laterales del TS bajo el frente comprimido del poste (ancho cargado = B)", "CIRSOC 302-2005 §8.1 (b)(2), ec. 8.1.3 y 8.1.4",
    [rf"R_{{n,\mathrm{{fluencia}}}}=2(5R+N)F_y t\,10^{{-1}}=2(5\cdot{fm(Rc,2)}+{fm(Nb,3)})\cdot235\cdot0{{,}}635\cdot0{{,}}1={fm(Rn73,1)}\ \text{{kN}}",
     rf"R_{{n,\mathrm{{pandeo}}}}=0{{,}}16\,t^2\left[1+3\frac{{N}}{{h}}\right]\sqrt{{E F_y}}=0{{,}}16\cdot0{{,}}635^2\left[1+3\frac{{{fm(Nb,3)}}}{{{fm(hc,2)}}}\right]\sqrt{{210000\cdot235}}={fm(Rn74,1)}\ \text{{kN}}",
     rf"C=\frac{{M_t}}{{73{{,}}65}}+\frac{{N}}{{2}}={fm(Cf/1e3,1)}\ \text{{kN}}\ (\times\nu)\qquad U=\max\left(\frac{{C}}{{0{{,}}95R_{{n,f}}}};\frac{{C}}{{0{{,}}70R_{{n,p}}}}\right)"],
    U7, "Todo el momento por los frentes (sin ayuda de las cartelas): cota. R = 2t y h = 80 − 4t (STEP, S18-1). N = espesor de la pared del poste, sin el filete: cota.")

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
mz = Ft*(eF-h_as+t12)/214                     # momento por mm en la base de la chapa vertical (al pie del asiento)
Tw = mz*67
J = (90+90)*t12**3/3
tL = Tw*t12/J
add("S9b", "Asiento ½″", "L asiento + chapa vertical: torsión de cada ala fuera del poste", "ISO 5049-1 §5.3",
    [rf"m=\frac{{F_t\,(47{{,}}5+12{{,}}7)}}{{214}}={fm(mz,0)}\ \tfrac{{\text{{N·mm}}}}{{\text{{mm}}}}\qquad T=m\cdot67={fm(Tw/1e3,1)}\ \text{{kN·mm}}",
     rf"\tau=\frac{{T\,t}}{{J}}=\frac{{{fm(Tw,0)}\cdot12{{,}}7}}{{(90+90)\cdot12{{,}}7^3/3}}={fm(tL,1)}\le{fm(t_lim,1)}"], tL/t_lim,
    "Sección abierta en L (Saint-Venant); la flexión en planta la toma el asiento de canto (90).")
# S10 filete asiento–poste (5, contorno, partes planas)
Iw2 = 2*fl*40**2 + 2*fl**3/12
Lw2 = 4*fl
Ma = Ft*(eF-h_as+t12)
fc_ = (Ma*40/Iw2 + Fv_f/Lw2)/a5
tv = Ft/Lw2/a5
add("S10", "Soldaduras", "Filete asiento–poste (5, contorno)", "ISO 5049-1 §6.1, t.10",
    [rf"M=F_t\,(47{{,}}5+12{{,}}7)={fm(Ma/1e6,3)}\ \text{{kN·m}}\qquad \sigma_w=\frac{{1}}{{a_5}}\left(\frac{{M\cdot40}}{{I_\ell}}+\frac{{N}}{{L_\ell}}\right)={fm(fc_,1)}\ \text{{MPa (compresión)}}",
     rf"\tau_w=\frac{{F_t}}{{a_5 L_\ell}}={fm(tv,1)}\qquad \sigma_{{wcp}}=\sqrt{{\sigma_w^2+2\tau_w^2}}={fm(m.sqrt(fc_**2+2*tv**2),1)}\le{fm(wc_lim,1)}"],
    m.sqrt(fc_**2+2*tv**2)/wc_lim, "Solo las partes planas (4 × 54,6). El lado comprimido apoya además por contacto: cota.")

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

# ================================================================== FATIGA (clase B, t.20 y t.23)
# Lectura de la t.20 (Fe 360, clase B) en la sesión: K3(κ=-1) ≈ 61–63, K4(κ=-1) ≈ 39–41; forma 5/3·σ(-1)/(1-2/3κ) para κ ≤ 0
# Rev. 3: clase C, tracción (t.20/21, lectura digital S-025), interpolación lineal en κ
_CV = _j.load(open(HERE / "curvas_iso5049_t20_t21.json"))
import numpy as _np
sD = {"K3": _CV["C_t_K3"][0], "K4": _CV["C_t_K4"][0]}      # κ = −1
def sDk(case, k):
    return float(_np.interp(k, _CV["kappa"], _CV[f"C_t_{case}"]))
tDw_m1 = 56.0                                  # t.24, soldaduras, Fe 360, clase C, κ = -1: lectura ≈ 58 en la sesión (pág. 39), −3 % (cota)
Hs_f, Hs_d, Fts = Hf_I*srv, Hd_I*srv, Ft*srv
h_cj = 90.0                                    # Rev. 0: cubrejunta 50 × 150 (90 sobre el poste). HOY: 60
for id_, nm, Hs, hc in (("F1", "fijo", Hs_f, h_cj), ("F2", "deslizante", Hs_d, h_cj), ("F1h", "fijo, cubrejunta HOY (60)", Hs_f, 60.0)):
    sH = Hs*(eH-hc)/S_p; st = Fts*(eF-hc)*25/I_p
    smax = sH+st; smin = -sH; k = smin/smax; sd = sDk("K3", k)
    add(id_, "Fatiga", f"Poste {nm}: pie del filete del fin de la cubrejunta", "ISO 5049-1 §7, t.18 (345, K3), t.20",
        [rf"\sigma_H=\frac{{H_s(e_H-{fm(hc,0)})}}{{S}}=\frac{{{fm(Hs,0)}\cdot{fm(eH-hc,0)}}}{{{fm(S_p,0)}}}={fm(sH,1)}\qquad \sigma_t=\frac{{F_{{t,s}}(e_F-{fm(hc,0)})\cdot25}}{{I}}={fm(st,1)}",
         rf"\sigma_{{max}}={fm(smax,1)}\quad \sigma_{{min}}=-\sigma_H={fm(smin,1)}\quad \kappa={fm(k,2)}\quad \sigma_D(\kappa)\ \text{{(t.20, clase C, K3)}}={fm(sd,1)}\ \text{{MPa}}"],
        smax/sd, "Sin rozamiento: H es la fuerza longitudinal de RISA (caso I / 1,5). Se toma H alternado (cota: el puente va y vuelve); el transversal de cada línea va en un solo sentido.", "fatiga")
F = Hs_f*eH/bp; tws = F/(a5*144)
add("F3", "Fatiga", "Garganta de las cubrejuntas (fijo), corte alternado", "ISO 5049-1 §7, t.24 (soldaduras, clase C)",
    [rf"\tau_w=\frac{{H_s\,e_H}}{{80\cdot a_5\cdot144}}={fm(tws,1)}\ \text{{MPa}}\quad(\kappa=-1)\qquad \tau_D={fm(tDw_m1,0)}\ \text{{MPa}}"],
    tws/tDw_m1, "", "fatiga")
st90 = Fts*(eF-90)/S_p
add("F4", "Fatiga", "Poste: pie de la punta de la cartela (cara frontal)", "ISO 5049-1 §7, t.18 (342, K3), t.20",
    [rf"\sigma=\frac{{F_{{t,s}}(e_F-90)}}{{S}}=\frac{{{fm(Fts,0)}\cdot{fm(eF-90,1)}}}{{{fm(S_p,0)}}}={fm(st90,1)}\ \text{{MPa}}\qquad \sigma_D(\kappa=-1)={fm(sD['K3'],1)}"],
    st90/sD["K3"], "Se toma κ = −1 como cota (en realidad el transversal no se invierte).", "fatiga")
k0K4, k0K3 = sDk("K4", 0), sDk("K3", 0)
for id_, nm, b in (("F5", "repartido", 214),):
    T4 = Fts*47.5/b/lev/a4
    add(id_, "Fatiga", f"Filete 4 chapa vertical–asiento, contacto {nm}", "ISO 5049-1 §7, t.18 (452, K4), t.20",
        [rf"\sigma_w={fm(T4,1)}\ \text{{MPa}}\quad(0\to\max,\ \kappa=0)\qquad \sigma_D=\sigma_D(0)\ \text{{(K4)}}={fm(k0K4,1)}"],
        T4/k0K4, "", "fatiga")
sv_s = sv_r*srv
add("F6h", "Fatiga", "Chapa vertical HOY (½″) en el fijo: pie de los filetes (metal base)", "ISO 5049-1 §7, t.18 (452, K4), t.20",
    [rf"\sigma={fm(sv_s,1)}\ \text{{MPa (repartido)}}\quad\kappa=0\qquad \sigma_D=\sigma_D(0)\ \text{{(K4)}}={fm(k0K4,1)}"],
    sv_s/k0K4, "Caso 452: la chapa vertical transmite la carga por el doble filete a flexión.", "fatiga")
# Rev. 3 (decisión de Fede, 9 dic): chapa vertical de 5/8″ SOLO en los 2 fijos; ½″ en los 20 deslizantes (excepción a D-18).
t58 = 15.875
for id_, nm, Ftx, tcv, tx in (("F6", "fijo, 5/8″", _C['fijo']['Ft_D']*1e3, t58, "15{,}875"), ("F6b", "deslizante, ½″", _C['desl']['Ft_D']*1e3, t12, "12{,}7")):
    sv = Ftx*47.5/(214*tcv**2/6)*srv
    add(id_, "Fatiga", f"Chapa vertical ({nm}): pie de los filetes (metal base)", "ISO 5049-1 §7, t.18 (452, K4), t.20",
        [rf"\sigma=\frac{{F_t\cdot47{{,}}5}}{{214\cdot{tx}^2/6}}\cdot\frac{{1}}{{1{{,}}5}}=\frac{{{fm(Ftx,0)}\cdot47{{,}}5}}{{{fm(214*tcv**2/6,0)}}}\cdot\frac{{1}}{{1{{,}}5}}={fm(sv,1)}\ \text{{MPa}}\quad\kappa=0\qquad \sigma_D={fm(k0K4,1)}"],
        sv/k0K4, "F_t de RISA V19 del tipo de apoyo (×ν, caso D = caso I en V19), /1,5 para fatiga.", "fatiga")
# F10 asiento: pie del filete de la chapa vertical (equilibrio de la esquina: el momento de la base de la chapa pasa al asiento)
add("F10", "Fatiga", "Asiento: pie de los filetes de la chapa vertical (metal base)", "ISO 5049-1 §7, t.18 (331, K3), t.20",
    [rf"m=\frac{{F_t\cdot47{{,}}5}}{{214}}\ \Rightarrow\ \sigma=\frac{{6m}}{{t^2}}\cdot\frac{{1}}{{1{{,}}5}}={fm(sv_s,1)}\ \text{{MPa (repartido)}}\quad\kappa=0\qquad \sigma_D=\sigma_D(0)\ \text{{(K3)}}={fm(k0K3,1)}"],
    sv_s/k0K3, "En la esquina de la L el momento de la base de la chapa vertical pasa entero al asiento.", "fatiga")
tDp_m1 = 65.0                                  # t.24, metal base, Fe 360, clase C, κ = -1: lectura ≈ 67 en la sesión (pág. 39), −3 % (cota)
taus = tau*srv
add("F9", "Fatiga", "TS bajo el poste fijo: corte por torsión alternada (metal base)", "ISO 5049-1 §7, t.24 (metal base, clase C)",
    [rf"\tau_s=\frac{{\tau}}{{1{{,}}5}}={fm(taus,1)}\ \text{{MPa}}\quad(\kappa=-1)\qquad \tau_D={fm(tDp_m1,0)}\ \text{{MPa}}"],
    taus/tDp_m1, "Torsión de H (RISA, sin rozamiento). La tensión normal global del TS va en F11.", "fatiga")
# F11 TS bajo el poste fijo: tensión normal global (RISA V19, bloque 9, caso I / 1,5) en los pies de filete de cartelas y cubrejuntas sobre el TS
_g = _TS['M306|I']                                   # barra M42 (bajo M306 y M308)
gmax, gmin = _g['smax']*srv, _g['smin']*srv
g_hi, g_lo = (gmin, gmax) if abs(gmin) >= abs(gmax) else (gmax, gmin)
kg = g_lo/g_hi
sdg = float(_np.interp(kg, _CV['kappa'], _CV['C_c_K3' if g_hi < 0 else 'C_t_K3']))
add("F11", "Fatiga", "TS bajo el poste fijo: tensión normal global en los pies de filete (metal base)", "ISO 5049-1 §7, t.18 (345, K3), t.20/21",
    [rf"\sigma_{{max}}={fm(g_hi,1)}\quad \sigma_{{min}}={fm(g_lo,1)}\ \text{{MPa}}\quad \kappa={fm(kg,2)}\qquad \sigma_D={fm(sdg,1)}\ \text{{MPa}}"],
    abs(g_hi)/sdg, "Extremos de toda la barra M42 en el caso I (bloque 9 de RISA, /1,5): cota sin reconstruir el punto del pie del poste. La flexión local de la pared bajo la cartela va al modelo de IDEA.", "fatiga")
add("F7", "Fatiga", "Bulón fijo pretensado", "ISO 5049-1 §7.3", [r"\text{HSFG según §6.3: no requiere verificación a fatiga}"], 0.0, "", "fatiga")
add("F8", "Fatiga", "Bulón deslizante", "ISO 5049-1 §6.2.2 · I18-1",
    [r"\text{Sin levantamiento en servicio: no recibe carga cíclica (interpretación I18-1 aprobada)}"], 0.0,
    "W12 (t.18) exige bulones ≤ 20 % del admisible: uso del bulón 0,19 con la cota de 5,7 kN.", "fatiga")

json.dump(dict(checks=C, Fc=Fc, S_p=S_p, I_p=I_p, w_lim=w_lim, b_tau=b_tau), open(HERE/"checks.json", "w"), ensure_ascii=False, indent=1)
for c in C:
    print(f"{c['id']:5s} {c['U']:5.2f}  {c['titulo']}")
