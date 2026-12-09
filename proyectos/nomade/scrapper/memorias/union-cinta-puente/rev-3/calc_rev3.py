"""Unión cinta–puente (22 apoyos, opción R2) — cálculo de la Rev. 3. Toda la aritmética está acá.

Entradas:  cargas_rev3.json (cargas_rev3.py, RISA V19), ts_compresion.json (tension_ts.py),
           ../../fatiga-barras/rev-8/curvas_iso5049_t20_t21.json (tablas 20 y 21 digitalizadas, Rev. 8).
Salida:    checks.json (lo usa memoria_rev3.py).

Normas leídas en la sesión del 9 dic 2026:
  ISO 5049-1:1994  §3.2.5 a) (μ = 0,25), tabla 4 (rozamiento solo en caso II), §7.1, §7.2.1–7.2.4, tabla 18
                   (casos 331, 342, 345, 449, 452, leídos sobre las imágenes de página), tabla 24 (corte, clase C),
                   §5.4.3 y tabla 7 (ν_B), §6.3.1–6.3.2 y tablas 14–16 (bulón pretensado con tracción).
                   §5.3, §5.4.1, §6.1, §6.2 y tablas 6, 8, 10 y 11: releídas en esta sesión (9 dic, .md Docling).
  CIRSOC 302-2005  cap. 8: 8.1 b) (8.1.3 y 8.1.4) y 8.2 b) (8.2.2) — pared del tubo (decisión de F. Allegri, 9 dic).
Factores (tabla de factores de la memoria):
  - Las combinaciones de RISA ya traen ν (caso I 1,5; II 1,33; III 1,2). ISO: se comparan con R_p = σa·ν (§5.3),
    sin doble factor. CIRSOC 302: cargas ×ν contra φ·R_n (criterio del subproyecto; doble seguridad declarada).
  - Fatiga: fuerzas del caso I sin ν (LC 8–17 / 1,5), §7.1.
"""
import json, math as m
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
C_ = json.load(open(HERE / 'cargas_rev3.json'))
CV = json.load(open(HERE.parents[1] / 'fatiga-barras' / 'rev-8' / 'curvas_iso5049_t20_t21.json'))
TS = json.load(open(HERE / 'ts_compresion.json'))
ds, fj = C_['desl'], C_['fijo']

# ------------------------------------------------------------------ materiales y límites (cargas ×ν)
fy = 235.0; E = 210000.0
nu_I, nu_II, nu_III = 1.5, 1.33, 1.2
s_lim, t_lim = fy, fy / m.sqrt(3)
w_lim = min(113 * nu_I, 127 * nu_II, 141 * nu_III)      # ISO t.10, Fe 360, filete (tracción/corte) ×ν
wc_lim = min(130 * nu_I, 145 * nu_II, 163 * nu_III)     # ISO t.10, filete en compresión ×ν
b_tau = min(80 * nu_I, 90 * nu_II, 100 * nu_III)        # ISO t.11, fila 5.6 (cota inferior de 10.9)
b_bear = min(160 * nu_I, 180 * nu_II, 200 * nu_III)
Ta = 33.2e3                                             # ISO t.14: M20 10.9, μ 0,3 (superficie limpia), caso I

# ------------------------------------------------------------------ cargas [N]
Fv_d, Ft_d, H_d = ds['Fv'] * 1e3, ds['Ft'] * 1e3, ds['H'] * 1e3
Fv_f, Ft_f, H_f = fj['Fv'] * 1e3, fj['Ft'] * 1e3, fj['H'] * 1e3
Fv, Ft = max(Fv_d, Fv_f), max(Ft_d, Ft_f)               # piezas comunes a los 22 apoyos
Fup = max(ds['up'], fj['up']) * 1e3
TIPOS = (('fijo', Fv_f, Ft_f, H_f), ('deslizante', Fv_d, Ft_d, H_d))

# ------------------------------------------------------------------ geometría (STEP 10.03 + CAD de la unión, Rev. 2)
tp, bp = 6.35, 80.0
A_p, I_p = 1769.4, 1.550e6; S_p = I_p / 40               # numérico con r_ext = 2t (S18-1)
L_p, t12 = 165.3, 12.7
h_as = L_p + t12
eF = h_as + (5 + 90) / 2                                 # resultante del contacto transversal: 225,5
eH = h_as + 47                                           # rozamiento / fuerza longitudinal a la altura del bulón: 225,0
fl = 54.6                                                # parte plana de cada frente del poste
a6, a5, a4, a8 = 0.707 * 6, 0.707 * 5, 0.707 * 4, 0.707 * 8
h_cj = 90.0                                              # cubrejunta 50×150: 90 sobre el poste

C = []
def fm(x, d=1):
    return f"{x:,.{d}f}".replace(",", "@").replace(".", "{,}").replace("@", "\\,")
def add(id_, grupo, titulo, ref, eqs, U, nota="", tipo="estática", **kw):
    C.append(dict(id=id_, grupo=grupo, titulo=titulo, ref=ref, eqs=eqs, U=round(U + 1e-9, 2),   # un solo redondeo (cuerpo y tablas)
                  U3=round(U, 3), nota=nota, tipo=tipo, **kw))

# ================================================================== ESTÁTICA (ISO 5049-1, cargas ×ν contra R_p)
for id_, nm, N, Ftx, H in (("S1", *TIPOS[0]), ("S2", *TIPOS[1])):
    Mt, MH = Ftx * eF, H * eH
    s = N / A_p + Mt / S_p + MH / S_p
    add(id_, "Poste 80×80×6,35", f"Poste {nm}: flexión biaxial en la base", "ISO 5049-1 §5.3, t.6",
        [rf"M_t=F_t\,e_F={fm(Ftx/1e3,2)}\cdot{fm(eF,1)}={fm(Mt/1e6,2)}\ \text{{kN·m}}\qquad M_H=H\,e_H={fm(H/1e3,2)}\cdot{fm(eH,1)}={fm(MH/1e6,2)}\ \text{{kN·m}}",
         rf"\sigma=\frac{{N}}{{A}}+\frac{{M_t+M_H}}{{S}}=\frac{{{fm(N,0)}}}{{{fm(A_p,0)}}}+\frac{{{fm(Mt+MH,0)}}}{{{fm(S_p,0)}}}={fm(s,1)}\ \text{{MPa}}\le{fm(s_lim,0)}"],
        s / s_lim, "Esquina del poste: las dos flexiones suman. Cota: N, F_t y H máximos de combinaciones distintas.")

Iw = 2 * (a6 * fl) * 40**2 + 2 * (2 * a5) * (140**3 - 40**3) / 3
Aw = 2 * a6 * fl + 2 * (2 * a5) * 100
best = None
for nm, N, Ftx, H in TIPOS:
    Mt = Ftx * eF
    sw = N / Aw + Mt * 140 / Iw; tw = Ftx / (4 * a5 * 100)
    swf = N / Aw + Mt * 40 / Iw; twH = H / (2 * a6 * fl)
    swcp = max(m.sqrt(sw**2 + 2 * tw**2), m.sqrt(swf**2 + 2 * twH**2))
    if best is None or swcp > best[0]: best = (swcp, nm, N, Mt, sw, tw, swf, twH, H)
swcp, nm, N, Mt, sw, tw, swf, twH, H = best
add("S3", "Soldaduras", f"Grupo de filetes poste–TS (frentes + cartelas), {nm}", "ISO 5049-1 §6.1, t.10",
    [rf"I_w=2\,a_6\,\ell_f\,40^2+2\,(2a_5)\frac{{140^3-40^3}}{{3}}={fm(Iw/1e6,2)}\cdot10^6\ \text{{mm}}^4\qquad A_w={fm(Aw,0)}\ \text{{mm}}^2",
     rf"\sigma_w=\frac{{N}}{{A_w}}+\frac{{M_t\cdot140}}{{I_w}}={fm(sw,1)}\qquad \tau_w=\frac{{F_t}}{{4\,a_5\cdot100}}={fm(tw,1)}",
     rf"\sigma_{{w,f}}=\frac{{N}}{{A_w}}+\frac{{M_t\cdot40}}{{I_w}}={fm(swf,1)}\qquad \tau_H=\frac{{H}}{{2a_6\ell_f}}={fm(twH,1)}",
     rf"\sigma_{{wcp}}=\max\left(\sqrt{{\sigma_w^2+2\tau_w^2}};\sqrt{{\sigma_{{w,f}}^2+2\tau_H^2}}\right)={fm(swcp,1)}\ \text{{MPa}}\le{fm(w_lim,1)}"],
    swcp / w_lim, "Se verifican los dos tipos de apoyo; se muestra el que gobierna.")
Fc = max((N / Aw + Ftx * eF * 90 / Iw) * (2 * a5 * 100) for _, N, Ftx, _ in TIPOS)   # fuerza de una cartela sobre la cara del TS

for id_, (nm, _, _, H) in (("S4", TIPOS[0]), ("S4b", TIPOS[1])):
    F = H * eH / bp; tau = F / (a5 * 144); sc = F / (50 * tp)
    add(id_, "Soldaduras", f"Cubrejuntas, {nm}: filete al TS y chapa", "ISO 5049-1 §6.1, t.10 · §5.3",
        [rf"F=\frac{{H\,e_H}}{{80}}=\frac{{{fm(H,0)}\cdot{fm(eH,1)}}}{{80}}={fm(F/1e3,2)}\ \text{{kN}}",
         rf"\tau_w=\frac{{F}}{{a_5\cdot144}}={fm(tau,1)}\le{fm(w_lim,1)}\qquad \sigma_{{chapa}}=\frac{{F}}{{50\cdot6{{,}}35}}={fm(sc,1)}\le{fm(s_lim,0)}"],
        max(tau / w_lim, sc / s_lim), "Borde de 50 + 2 laterales de 47 = 144 mm de filete 5.")

Hmax = max(H_f, H_d); T = Hmax * (eH + 40); Am = (bp - tp)**2; tauT = T / (2 * Am * tp)
add("S5", "TS 80×80×6,35", "Torsión del TS bajo el poste (Bredt)", "ISO 5049-1 §5.3",
    [rf"T=H\,(e_H+40)={fm(Hmax/1e3,2)}\cdot{fm((eH+40)/1e3,3)}={fm(T/1e6,2)}\ \text{{kN·m}}\qquad \tau=\frac{{T}}{{2A_m t}}=\frac{{{fm(T,0)}}}{{2\cdot73{{,}}65^2\cdot6{{,}}35}}={fm(tauT,1)}\le{fm(t_lim,1)}"],
    tauT / t_lim, "H: el mayor de fijo y deslizante (caso II).")

# ---- pared del TS: CIRSOC 302-2005 cap. 8 (cargas ×ν contra φ·Rn); φ de tubo con costura (0,95 / 0,70): el menor de 8.1 b), lado seguro
f_ts = max(v[0] for v in TS.values())                   # cota: máxima compresión de todos los TS bajo postes
kp = 1 - 0.3 * (f_ts / fy) - 0.3 * (f_ts / fy)**2
t_cm, B_cm, t1_cm = tp / 10, bp / 10, tp / 10
Ncart = 10.0                                            # longitud de la cartela sobre el TS [cm]
Rn822 = fy * t_cm**2 / (1 - t1_cm / B_cm) * (2 * Ncart / B_cm + 4 * m.sqrt(1 - t1_cm / B_cm)) * kp * 0.1
add("S6", "TS 80×80×6,35", "Cara del TS bajo la cartela (placa longitudinal)", "CIRSOC 302-2005, 8.2 b), ec. 8.2.2",
    [rf"k_p=1-0{{,}}3\frac{{f}}{{F_y}}-0{{,}}3\left(\frac{{f}}{{F_y}}\right)^2=1-0{{,}}3\cdot\frac{{{fm(f_ts,1)}}}{{235}}-0{{,}}3\left(\frac{{{fm(f_ts,1)}}}{{235}}\right)^2={fm(kp,3)}",
     rf"R_n=\frac{{F_y t^2}}{{1-t_1/B}}\left[\frac{{2N}}{{B}}+4\sqrt{{1-t_1/B}}\right]k_p\,(10)^{{-1}}\\=\frac{{235\cdot0{{,}}635^2}}{{{fm(1-t1_cm/B_cm,4)}}}\left[\frac{{2\cdot10}}{{8}}+4\cdot{fm(m.sqrt(1-t1_cm/B_cm),3)}\right]{fm(kp,3)}\cdot0{{,}}1={fm(Rn822,1)}\ \text{{kN}}",
     rf"F_c={fm(Fc/1e3,1)}\ \text{{kN}}\le\phi R_n=0{{,}}95\cdot{fm(Rn822,1)}={fm(0.95*Rn822,1)}\ \text{{kN}}"],
    Fc / 1e3 / (0.95 * Rn822), "f: máxima compresión (axil + flexión, ×ν) en los transversales que reciben postes, RISA V19 (cota de estaciones de la barra física). Unidades de CIRSOC 302: t, B, N en cm; F_y en MPa; R_n en kN.")
R_ext = 2 * t_cm; Nb = t1_cm; h_pl = B_cm - 2 * R_ext
Rn813 = 2 * (5 * R_ext + Nb) * fy * t_cm * 0.1
Rn814 = 0.16 * t_cm**2 * (1 + 3 * Nb / h_pl) * m.sqrt(200000 * fy)
Cf = max(Ftx * eF / (bp - tp) + N / 2 for _, N, Ftx, _ in TIPOS)
add("S7", "TS 80×80×6,35", "Paredes laterales del TS bajo el frente comprimido del poste (β = 1)", "CIRSOC 302-2005, 8.1 b) 2), ec. 8.1.3 y 8.1.4",
    [rf"\text{{fluencia local: }}R_n=2\,(5R+N)\,F_y\,t\,(10)^{{-1}}\\=2\,(5\cdot{fm(R_ext,2)}+{fm(Nb,3)})\cdot235\cdot0{{,}}635\cdot0{{,}}1={fm(Rn813,1)}\ \text{{kN}}\quad(\phi=0{{,}}95)",
     rf"\text{{pandeo localizado: }}R_n=0{{,}}16\,t^2\left[1+3\frac{{N}}{{h}}\right]\sqrt{{E F_y}}\\=0{{,}}16\cdot0{{,}}635^2\left[1+3\frac{{{fm(Nb,3)}}}{{{fm(h_pl,2)}}}\right]\sqrt{{200\,000\cdot235}}={fm(Rn814,1)}\ \text{{kN}}",
     rf"\phi=0{{,}}70",
     rf"C=\frac{{M_t}}{{73{{,}}65}}+\frac{{N}}{{2}}={fm(Cf/1e3,1)}\ \text{{kN}}\le\min(0{{,}}95\cdot{fm(Rn813,1)};\ 0{{,}}70\cdot{fm(Rn814,1)})={fm(min(0.95*Rn813,0.70*Rn814),1)}\ \text{{kN}}"],
    Cf / 1e3 / min(0.95 * Rn813, 0.70 * Rn814), "N = espesor de la pared del poste (6,35), sin contar los filetes: cota. R = 2t (S18-1). E = 200 000 MPa (CIRSOC 302 §1.3.4).")

b_c = 100 * 90 / m.hypot(100, 80)
s_vki = 0.425 * m.pi**2 * E / (12 * (1 - 0.3**2)) * (tp / b_c)**2
T8 = [(192,192),(200,198),(210,204),(220,208),(230,211),(240,214),(250,216),(260,218),(270,219),(280,221),(290,222),(300,223),
      (320,225),(340,227),(360,228),(380,229),(400,230),(420,231),(440,232),(460,232),(480,233),(500,233),(550,234),(600,235),
      (650,235),(700,236),(800,237),(1000,237),(2000,239)]   # ISO t.8, Fe 360
def t8(v):
    if v < 192: return v
    for (x1, y1), (x2, y2) in zip(T8, T8[1:]):
        if x1 <= v <= x2: return y1 + (y2 - y1) * (v - x1) / (x2 - x1)
    return 240.0
s_vk = t8(s_vki); s_c = Fc / (tp * b_c)
kB = max(1.5 / nu_I, 1.35 / nu_II, 1.3 / nu_III)       # ISO t.7 (flange plates): ν_B/ν; gobierna el caso III (1,083)
add("S8", "Cartelas 6,35", "Pandeo de la cartela (borde libre)", "ISO 5049-1 §5.4.1, §5.4.3, t.7, t.8",
    [rf"b=\frac{{100\cdot90}}{{\sqrt{{100^2+80^2}}}}={fm(b_c,1)}\qquad \sigma_{{vki}}=0{{,}}425\frac{{\pi^2E}}{{12(1-\nu^2)}}\left(\frac{{t}}{{b}}\right)^2={fm(s_vki,0)}\ \text{{MPa}}\qquad \sigma_{{vk}}={fm(s_vk,0)}\ \text{{(t.8)}}",
     rf"\sigma=\frac{{F_c}}{{t\,b}}=\frac{{{fm(Fc,0)}}}{{6{{,}}35\cdot{fm(b_c,1)}}}={fm(s_c,1)}\qquad \sigma\,\frac{{\nu_B}}{{\nu}}={fm(s_c,1)}\cdot{fm(kB,3)}={fm(s_c*kB,1)}\le\sigma_{{vk}}={fm(s_vk,0)}"],
    s_c * kB / s_vk, "k = 0,425: placa con un borde libre (Timoshenko y Gere), origen declarado según §5.4.1. ν_B de la t.7 (chapa tipo ala: 1,5 / 1,35 / 1,3); como F_c ya trae ν, se multiplica por ν_B/ν, que gobierna en el caso III (1,3/1,2).")
tcw = Fc / (2 * a5 * 90)
add("S8b", "Soldaduras", "Filete cartela–poste (5 doble, 90)", "ISO 5049-1 §6.1, t.10",
    [rf"\tau_w=\frac{{F_c}}{{2a_5\cdot90}}={fm(tcw,1)}\le{fm(w_lim,1)}"], tcw / w_lim)

q = Fv / 180; sa = q * 50**2 / 2 / (90 * t12**2 / 6)
add("S9", "Asiento ½″", "Asiento: voladizo fuera del poste", "ISO 5049-1 §5.3",
    [rf"\sigma=\frac{{q\,\ell^2/2}}{{b\,t^2/6}}=\frac{{{fm(q,1)}\cdot50^2/2}}{{90\cdot12{{,}}7^2/6}}={fm(sa,1)}\le{fm(s_lim,0)}"], sa / s_lim,
    "Carga del ala uniforme en los 180 de calce (S18-2).")
mz = Ft * (eF - h_as + t12) / 214; Tw = mz * 67; J = (90 + 90) * t12**3 / 3; tL = Tw * t12 / J
add("S9b", "Asiento ½″", "L asiento + chapa vertical: torsión de cada ala fuera del poste", "ISO 5049-1 §5.3",
    [rf"m=\frac{{F_t\,(47{{,}}5+12{{,}}7)}}{{214}}={fm(mz,0)}\ \tfrac{{\text{{N·mm}}}}{{\text{{mm}}}}\qquad \tau=\frac{{m\cdot67\cdot t}}{{(90+90)\,t^3/3}}={fm(tL,1)}\le{fm(t_lim,1)}"], tL / t_lim)
Iw2 = 2 * fl * 40**2 + 2 * fl**3 / 12; Lw2 = 4 * fl; Ma = Ft * (eF - h_as + t12)
fc_ = (Ma * 40 / Iw2 + Fv / Lw2) / a5; tv = Ft / (2 * fl) / a5   # corte: solo los 2 lados paralelos a F_t
add("S10", "Soldaduras", "Filete asiento–poste (5, contorno)", "ISO 5049-1 §6.1, t.10",
    [rf"\sigma_w=\frac{{1}}{{a_5}}\left(\frac{{M\cdot40}}{{I_\ell}}+\frac{{N}}{{L_\ell}}\right)={fm(fc_,1)}\qquad \tau_w=\frac{{F_t}}{{a_5\cdot2\cdot54{{,}}6}}={fm(tv,1)}\qquad \sigma_{{wcp}}={fm(m.sqrt(fc_**2+2*tv**2),1)}\le{fm(wc_lim,1)}"],
    m.sqrt(fc_**2 + 2 * tv**2) / wc_lim, "Solo las partes planas (4 × 54,6); el corte de F_t, en los 2 lados paralelos a F_t.")
sv_r = Ft * 47.5 / (214 * t12**2 / 6)
add("S11", "Chapa vertical ½″", "Chapa vertical: flexión", "ISO 5049-1 §5.3",
    [rf"\sigma=\frac{{F_t\cdot47{{,}}5}}{{214\cdot12{{,}}7^2/6}}={fm(sv_r,1)}\le{fm(s_lim,0)}"], sv_r / s_lim, "Contacto alma–chapa repartido (criterio de F. Allegri, 7 dic).")
lev = t12 + 4 / 3 + 8 / 3
mm_ = Ft * 47.5 / 214; T4 = mm_ / lev / a4; tv12 = Ft / 214 / (a4 + a8)
add("S12", "Soldaduras", "Filetes chapa vertical–asiento", "ISO 5049-1 §6.1, t.10",
    [rf"\sigma_{{w,4}}=\frac{{F_t\cdot47{{,}}5/214}}{{z\,a_4}}={fm(T4,1)}\qquad \tau_w={fm(tv12,1)}\qquad \sigma_{{wcp}}={fm(m.sqrt(T4**2+2*tv12**2),1)}\le{fm(w_lim,1)}"],
    m.sqrt(T4**2 + 2 * tv12**2) / w_lim, "z = 12,7 + 4/3 + 8/3.")
As = 245.0; tb = Fup / As; bb_w = Fup / (20 * 7.0)
add("S13", "Bulones", "Bulón deslizante M20 10.9: corte y aplastamiento en el alma", "ISO 5049-1 §6.2.2, t.11",
    [rf"\tau=\frac{{F_{{up}}}}{{A_s}}=\frac{{{fm(Fup,0)}}}{{245}}={fm(tb,1)}\le{fm(b_tau,1)}\qquad \sigma_L=\frac{{F_{{up}}}}{{d\,t_w}}={fm(bb_w,1)}\le{fm(b_bear,1)}"],
    max(tb / b_tau, bb_w / b_bear), "F_up: levantamiento máximo en V19 (LC 8–93). Fila 5.6 de la t.11 como cota inferior de la 10.9.")
sap = Fup * 22 / 4 / (80 * 8**2 / 6)
add("S14", "Bulones", "Arandela-placa 8 mm sobre el ovalado", "ISO 5049-1 §5.3",
    [rf"\sigma=\frac{{F_{{up}}\cdot22/4}}{{80\cdot8^2/6}}={fm(sap,1)}\le{fm(s_lim,0)}"], sap / s_lim, "Espesor ≥ 5/16″: AISC 360-22 J3.2, fuente secundaria (S-027).")
Fp, muS = 155e3, 0.3                                    # ISO t.14: M20 10.9, F = 155 kN; t.12: μ = 0,3
nuT = Fp * muS / Ta                                     # ν_T del caso I que resulta de la t.14 (1,40)
Vf = m.hypot(H_f, fj['up'] * 1e3); Nt = Ft_f              # bulón horizontal: H y F_up en el plano de la junta; F_t lo tracciona
Ta_r = (Fp - Nt) * muS * 1 / nuT
Na = 44.2e3                                             # ISO t.16: d = 20, l_g ≈ 28 mm (7 + 12,7 + 8), caso I
add("S15", "Bulones", "Bulón fijo M20 10.9 pretensado: deslizamiento y tracción", "ISO 5049-1 §6.3.1–6.3.2, t.12, t.14, t.16",
    [rf"V=\sqrt{{H^2+F_{{up}}^2}}=\sqrt{{{fm(H_f/1e3,2)}^2+{fm(fj['up'],2)}^2}}={fm(Vf/1e3,2)}\ \text{{kN}}",
     rf"T_a=\frac{{(F-N)\,\mu\,n}}{{\nu_T}}=\frac{{(155-{fm(Nt/1e3,2)})\cdot0{{,}}3\cdot1}}{{{fm(nuT,2)}}}={fm(Ta_r/1e3,1)}\ \text{{kN}}\qquad N={fm(Nt/1e3,2)}\le N_a={fm(Na/1e3,1)}\ \text{{kN}}"],
    max(Vf / Ta_r, Nt / Na),
    "Bulón horizontal (atraviesa el alma de la UPN): H y F_up en el plano de la junta; F_t lo tracciona cuando el alma se separa. "
    "Cargas ×ν contra los valores del caso I (t.14 y t.16, que ya tienen ν_T y ν_a): doble seguridad, cota. Caras sin pintura (μ 0,3 de la t.12).")
L_ = 129.0; a1 = 44.5; lb = 84.5
p = Ft / (214 * 85); Rr = p * lb * (lb / 2) / L_; xz = Rr / p; Mx = Rr * a1 + Rr * xz - p * xz**2 / 2; sw_ = 6 * Mx / 7.0**2
add("S16", "Cinta (existente)", "Alma UPN 140: flexión local por el contacto", "ISO 5049-1 §5.3",
    [rf"p=\frac{{F_t}}{{214\cdot85}}={fm(p,3)}\ \text{{MPa}}\qquad \sigma=\frac{{6M}}{{t_w^2}}={fm(sw_,1)}\le{fm(s_lim,0)}"], sw_ / s_lim)

# ================================================================== FATIGA (ISO 5049-1 §7, caso I sin ν)
# Ciclo de cada apoyo: el carro recorre las 7 posiciones (barrida) con el contrapeso fijo (27,5 o 40 kN, por separado);
# en cada posición, las 10 combinaciones del caso I (LC 8–17, ÷1,5). σ_max = el extremo de mayor valor absoluto, con su signo;
# κ = el otro extremo / σ_max (§7.2.2). Se verifica cada apoyo y cada contrapeso; gobierna el peor.
def sD(kappa, clase, K):
    return float(np.interp(kappa, CV['kappa'], CV[f"{clase}_t_{K}"]))
TAU_C = {'soldadura': 57.0, 'metal base': 67.0}         # t.24 (clase C), Fe 360, κ = −1: lectura 59 / 69,5, menos ≈ 3 %
CIC = C_['ciclos_I']
def ciclo(serie):
    s = np.asarray(serie); i = int(np.argmax(abs(s))); mx = float(s[i])
    if abs(mx) < 1e-9: return 0.0, 0.0
    otro = float(s.min() if mx > 0 else s.max())
    return mx, max(-1.0, otro / mx)
def peor(fn, K, solo=None, control=False):
    """fn(fx, fv, ft) -> lista de tensiones [MPa] de los puntos del detalle; devuelve el caso que gobierna en clase C."""
    best = None
    for key, L in CIC.items():
        p, cpk = key.split('|')
        if solo and p not in solo: continue
        pts = None
        for fx, fv, ft, hr in L:
            vals = [fn(fx * 1e3, fv * 1e3, ft * 1e3, sg * hr * 1e3) for sg in ((1, -1) if control else (0,))]
            for v in vals:
                pts = [[x] for x in v] if pts is None else [a + [x] for a, x in zip(pts, v)]
        for serie in pts:
            mx, k = ciclo(serie)
            if mx == 0: continue
            UC, UB = abs(mx) / sD(k, 'C', K), abs(mx) / sD(k, 'B', K)
            if best is None or UC > best['UC']:
                best = dict(UC=UC, UB=UB, smax=mx, k=k, p=p, cp=cpk, sDC=sD(k, 'C', K), sDB=sD(k, 'B', K))
    return best
def cuatro(sx, sz):                                      # las 4 esquinas del poste al nivel del fin de la cubrejunta
    return [a * sx + b * sz for a in (1, -1) for b in (1, -1)]
FIJ = set(C_['fijos'])
def fat(id_, grupo, titulo, ref, r, expr, nota, K):
    add(id_, grupo, titulo, ref,
        [expr,
         rf"\text{{apoyo {r['p']}, contrapeso {r['cp'].replace('.', ',')}\,kN: }}\sigma_{{max}}={fm(r['smax'],1)}\ \text{{MPa}}\quad\kappa={fm(r['k'],2)}\\\sigma_{{D,C}}={fm(r['sDC'],1)}\quad(\sigma_{{D,B}}={fm(r['sDB'],1)};\ U_B={fm(r['UB'],2)})"],
        r['UC'], nota, "fatiga", UB=round(r['UB'], 3), kappa=round(r['k'], 3), smax=round(r['smax'], 1), curva=K, apoyo=r['p'])
cH, cT = (eH - h_cj) / S_p, (eF - h_cj) * 25 / I_p
for id_, solo, ctl, nm in (("F1", FIJ, False, "fijo"), ("F2", None, False, "todos los apoyos"),
                           ("F1c", FIJ, True, "fijo, control con rozamiento"), ("F2c", None, True, "todos, control con rozamiento")):
    r = peor(lambda fx, fv, ft, hr: [v - fv / A_p for v in cuatro((fx + hr) * cH, ft * cT)], 'K3', solo, ctl)
    fat(id_, "Fatiga" + (" (control)" if ctl else ""), f"Poste ({nm}): pie del filete del fin de la cubrejunta", "ISO 5049-1 §7, t.18 (345, K3), t.21", r,
        rf"\sigma=\pm\frac{{(F_x{'+H_r' if ctl else ''})(e_H-90)}}{{S}}\pm\frac{{F_t(e_F-90)\cdot25}}{{I}}-\frac{{F_v}}{{A}}\quad\text{{(extremos de la cubrejunta, }}\pm25\text{{)}}",
        ("Control: rozamiento del caso I, con los dos sentidos (no exigido por §7.1; criterio aprobado el 9 dic)." if ctl else
         "F_x: fuerza longitudinal de la cinta (solo en los fijos). F_t: empuje transversal. F_v: peso (compresión, +). "
         "Caso 345 y no 449: cubrejuntas a ambos lados del poste (sin excentricidad) y extremos de los filetes en calidad especial (nota de plano)."), 'K3')
r = peor(lambda fx, fv, ft, hr: [ft * (eF - 90) / S_p - fv / A_p], 'K3')
fat("F4", "Fatiga", "Poste: pie de la punta de la cartela (cara frontal)", "ISO 5049-1 §7, t.18 (342, K3), t.21", r,
    r"\sigma=\frac{F_t(e_F-90)}{S}-\frac{F_v}{A}", "", 'K3')
r = peor(lambda fx, fv, ft, hr: [ft * 47.5 / 214 / lev / a4], 'K4')
fat("F5", "Fatiga", "Filete 4 chapa vertical–asiento", "ISO 5049-1 §7, t.18 (452, K4), t.21", r,
    r"\sigma_w=\frac{F_t\cdot47{,}5/214}{z\,a_4}", "", 'K4')
r = peor(lambda fx, fv, ft, hr: [ft * 47.5 / (214 * t12**2 / 6)], 'K4')
fat("F6", "Fatiga", "Chapa vertical: pie de los filetes (metal base)", "ISO 5049-1 §7, t.18 (452, K4), t.21", r,
    r"\sigma=\frac{F_t\cdot47{,}5}{214\cdot12{,}7^2/6}", "Caso 452: doble filete que transmite flexión y corte.", 'K4')
r = peor(lambda fx, fv, ft, hr: [ft * 47.5 / (214 * t12**2 / 6)], 'K4')
fat("F10", "Fatiga", "Asiento: pie de los filetes de la chapa vertical (metal base)", "ISO 5049-1 §7, t.18 (452, K4), t.21", r,
    r"\sigma=\frac{6m}{t^2},\ m=\frac{F_t\cdot47{,}5}{214}", "El momento de la base de la chapa vertical pasa entero al asiento. Caso 452: T con doble filete que transmite flexión y corte (no 331, que es para agregados sin carga).", 'K4')
FxI = max(abs(fx) for k, L in CIC.items() if k.split('|')[0] in FIJ for fx, fv, ft, hr in L) * 1e3
HrI = max(abs(fx) + hr for k, L in CIC.items() if k.split('|')[0] in FIJ for fx, fv, ft, hr in L) * 1e3
for id_, Hs, nm, ctl in (("F3", FxI, "", False), ("F3c", HrI, ", control con rozamiento", True)):
    tws = Hs * eH / bp / (a5 * 144)
    add(id_, "Fatiga" + (" (control)" if ctl else ""), f"Garganta de las cubrejuntas del fijo, corte alternado{nm}", "ISO 5049-1 §7, t.24 (soldaduras)",
        [rf"\tau_w=\frac{{H_s\,e_H}}{{80\cdot a_5\cdot144}}=\frac{{{fm(Hs,0)}\cdot{fm(eH,0)}}}{{80\cdot3{{,}}54\cdot144}}={fm(tws,1)}\ \text{{MPa}}\quad(\kappa=-1,\ \text{{cota}})\qquad \tau_{{D,C}}={fm(TAU_C['soldadura'],0)}\ \text{{MPa}}"],
        tws / TAU_C['soldadura'], "t.24 leída sobre la imagen de página (κ = −1: 59 MPa; se adopta 57). κ = −1 es cota: la curva sube con κ.", "fatiga")
for id_, Hs, nm, ctl in (("F9", FxI, "", False), ("F9c", HrI, ", control con rozamiento", True)):
    taus = Hs * (eH + 40) / (2 * Am * tp)
    add(id_, "Fatiga" + (" (control)" if ctl else ""), f"TS bajo el poste fijo: corte por torsión alternada{nm}", "ISO 5049-1 §7, t.24 (metal base)",
        [rf"\tau=\frac{{H_s\,(e_H+40)}}{{2A_m t}}={fm(taus,1)}\ \text{{MPa}}\quad(\kappa=-1,\ \text{{cota}})\qquad \tau_{{D,C}}={fm(TAU_C['soldadura'],0)}"],
        taus / TAU_C['soldadura'], "Pared del TS junto a los filetes del poste: curva de soldadura (57), del lado seguro.", "fatiga")
add("F7", "Fatiga", "Bulón fijo pretensado", "ISO 5049-1 §7.3", [r"\text{HSFG según §6.3: no requiere verificación a fatiga}"], 0.0, "", "fatiga")
add("F8", "Fatiga", "Bulón deslizante", "ISO 5049-1 §6.2.2 · I18-1", [r"\text{Sin levantamiento en servicio: no recibe carga cíclica (I18-1)}"], 0.0, "", "fatiga")

out = dict(checks=C, Fc=Fc, w_lim=w_lim, b_tau=b_tau, f_ts=f_ts, kp=kp, cargas=C_)
json.dump(out, open(HERE / "checks.json", "w"), ensure_ascii=False, indent=1)
for c in C:
    print(f"{c['id']:5s} {c['U']:5.2f}  {c.get('UB','')!s:6s} {c['titulo']}")
# autocontroles
assert abs(Rn813 - 2 * (5 * 1.27 + 0.635) * 235 * 0.635 * 0.1) < 1e-9
assert all(0 < c['U'] < 3 for c in C if c['id'] not in ('F7', 'F8'))
assert ciclo([5.0, 6.5]) == (6.5, 5.0 / 6.5) and ciclo([-2.2, 2.8])[1] == -2.2 / 2.8
