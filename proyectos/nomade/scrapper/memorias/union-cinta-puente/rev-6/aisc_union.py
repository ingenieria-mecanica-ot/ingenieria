"""Rev. 6 (D-92, Fede 14/12): AISC 360-22 (LRFD) rige la unión cinta–puente; ISO 5049-1 queda de control.

Criterio de factores (el del nudo A): demanda = esfuerzo de RISA tal como sale (ya ×ν) contra φ·Rn de AISC.
DCR = demanda / φRn. FS global limpio = Rn / (demanda/ν).
Las demandas se toman de los mismos chequeos ISO (checks_v5_roz.json y grapa.json): misma combinación, mismo esfuerzo.
Fatiga: sigue ISO 5049-1 (no se convierte).

Cláusulas leídas en la sesión (14/12, ANSI-AISC 360-22 .md de la bibliografía):
 J2.4 (J2-4, J2-5, t.J2.4, t.J2.5), J3.4 (t.J3.4M), J3.7 (J3-1), J3.9 (J3-4), J3.10 (J3-5a), J3.11 (J3-6a, J3-6c),
 t.J3.1M, t.J3.2, J4.1–J4.4 (J4-1, J4-3, J4-4, J4-6), J7 (J7-1), E3 (E3-1..E3-4), F1 (φb), F11 (F11-1), H3.1 (H3-1), A3.3.
"""
from espesores import TAS, PULG, XE, XS0
import json, math as m, re
from pathlib import Path

H = Path(__file__).parent
C = {c['id']: c for c in json.load(open(H / 'checks_v5_roz.json', encoding='utf-8'))['checks']}
G = {c['id']: c for c in json.load(open(H / 'grapa.json', encoding='utf-8'))['checks']}

Fy, Fu, E, FEXX = 235.0, 360.0, 200000.0, 480.0     # chapas F-24, IRAM-IAS U 500-42 t.1 (D-94); E de AISC E3; E70 (D-94)
Fy_t, Fu_t, TD = 205.0, 310.0, 0.93                              # tubos sin costura U 500-218 grado I, t.2; espesor de diseño 0,93·t (B4.2, D-94)
PHI_W, PHI_B, PHI_V, PHI_C, PHI_T = 0.75, 0.90, 1.00, 0.90, 0.90
CAP_W = PHI_W * 0.60 * FEXX          # J2.4 + t.J2.5, k_ds = 1 (J2-5 no se usa: lado seguro) = 216 MPa
CAP_W_CIRSOC = 0.60 * 0.60 * FEXX    # el Uc de calc.py: φ = 0,60 (CIRSOC 301 t.J.2.5) = 172,8 MPa
d, Ab = 20.0, m.pi * 20.0**2 / 4     # M20: área nominal del cuerpo (J3-1)
FNT, FNV = 780.0, 470.0              # t.J3.2, Group 150 (la nota de t.J3.1M equipara A490M, 1040 MPa; ISO 10.9 tiene el mismo R_m: I-R6d), rosca no excluida
TB = 179.0                           # t.J3.1M, M20 Group 150 (Fede 14/12, tarjeta: ISO 10.9 a 179 kN, bulón nuevo en cada mudanza; Kulak §4.5)
MU, DU, HF = 0.30, 1.13, 1.0         # J3.9: clase A (I-R6f: caras amoladas y cepilladas sin pintura, S-U28), D_u, sin rellenos
TW_UPN = 7.0                         # alma UPN 140, tabla IRAM-IAS U 500-509-2 que pasó Fede

A = {}
def put(id_, dcr, dem, cap, eq, ref, nota=''):
    A[id_] = dict(dcr=None if dcr is None else round(dcr, 3), dem=dem, cap=cap, eq=eq, ref=ref, nota=nota)

f = lambda x, n=1: f'{x:.{n}f}'.replace('.', ',')
def num(pat, s):
    s = re.sub(r'(\d),(\d)', r'\1.\2', s); pat = re.sub(r'(\d),(\d)', r'\1.\2', pat)
    r = re.search(pat, s); assert r, (pat, s[:120]); return float(r.group(1))

FY_RISA = 220.0   # F_y del material del modelo (IRAM-IAS U 500-2592), reporte detallado de RISA M306/M646
# ---------------------------------------------------------------- postes: code check de RISA (AISC cap. H)
for s_, k_ in (('S1', 'K1'), ('S2', 'K2'), ('K1', 'K1'), ('K2', 'K2')):
    put(s_, C[k_]['U'] * FY_RISA / Fy_t, '—', '—', f'Code check de RISA-3D (AISC 360-22 LRFD, cap. H): {f(C[k_]["U"], 3)} con F_y = 220, IRAM-IAS U 500-2592 (Modelo estructural, reporte detallado); '
        f'por el F_y = 205 del tubo (D-94) se escala por 220/205: {f(C[k_]["U"]*FY_RISA/Fy_t, 3)} (cota: lineal en F_y)',
        'AISC 360-22 cap. H (code check RISA-3D)', 'RISA-3D aplica AISC 360-22 LRFD (reporte detallado de RISA, Modelo estructural).')

put('K3', C['K3']['U'] * (FY_RISA / Fy_t)**2, '—', '—',
    f'Code check de RISA-3D (AISC 360-22 LRFD, H3-6) de la TS M42: {f(C["K3"]["U"], 3)} con F_y = 220 (Modelo estructural). H3-6 tiene un término al cuadrado: '
    f'por el F_y = 205 del tubo (D-94) se escala por (220/205)²: {f(C["K3"]["U"]*(FY_RISA/Fy_t)**2, 3)} (cota)',
    'AISC 360-22 H3.2 (H3-6), code check RISA-3D', 'RISA-3D aplica AISC 360-22 LRFD (reporte detallado de RISA, Modelo estructural).')
td_c8 = 0.93 * 6.35
Fc8 = num(r'F_c = ([\d.]+) kN', C['S8c']['eq'])
phiMn8 = 0.90 * Fy_t * td_c8 * 55**2 / 4 / 1e3          # kN·mm; Z/S = 1,5 ≤ 1,6
phiVn8 = 1.00 * 0.60 * Fy_t * td_c8 * 55 / 1e3
d8c = max(Fc8 * 37.5 / phiMn8, Fc8 / phiVn8)    # F11 y J4.2 por separado (AISC no da interacción M–V para chapas)
put('S8c', d8c, f'{f(Fc8, 2)}~kN', '—', f'máx(M_u/φM_n; V_u/φV_n) = máx({f(Fc8*37.5/1e3, 3)}/{f(phiMn8/1e3, 3)}; {f(Fc8, 2)}/{f(phiVn8, 1)}), con t_d = 0,93·6,35 (B4.2); AISC no da interacción flexión–corte para chapas',
    'AISC 360-22 F11.1 (F11-1), J4.2 (J4-3)')

# ---------------------------------------------------------------- filetes: J2.4, φ = 0,75, 0,60·F_EXX, k_ds = 1
for id_ in ('S3', 'S8b', 'S10', 'S10b', 'S10P', 'S12A', 'S12bC'):
    tau = C[id_]['Uc'] * CAP_W_CIRSOC
    put(id_, tau / CAP_W, f'{f(tau)}~MPa', f'{f(CAP_W)}~MPa',
        f'f_w = {f(tau)} MPa ×ν (resultante en la garganta, √(σ² + τ²), del chequeo ISO); φR_n/A_we = φ·0,60·F_EXX·k_ds = 0,75·0,60·480·1,0 = {f(CAP_W)} MPa',
        'AISC 360-22 J2.4 (J2-4), t.J2.5', 'k_ds = 1,0 (no se toma el aumento por dirección de J2-5: lado seguro). '
        'Metal base: no hace falta en filetes (nota de J2.4).')

# ---------------------------------------------------------------- cubrejuntas: filete + chapa
for id_ in ('S4', 'S4b'):
    tau = C[id_]['Uc'] * CAP_W_CIRSOC
    sc = num(r'σ = F/\(50·6,35\) = ([\d.]+)', C[id_]['eq'])
    dw, dp = tau / CAP_W, sc / TD / (0.90 * Fy_t)
    put(id_, max(dw, dp), f'{f(max(tau, sc))}~MPa', f'{f(CAP_W if dw >= dp else 0.9*Fy_t)}~MPa',
        f'Filete: f_w = {f(tau)} ≤ {f(CAP_W)} MPa (DCR {f(dw, 3)}); chapa 50×6,35 del tubo: σ/0,93 = {f(sc/TD)} ≤ φF_y = 0,90·205 = {f(0.9*Fy_t)} MPa (J4-1/J4-6, DCR {f(dp, 3)})',
        'AISC 360-22 J2.4 (J2-4); J4.1 (J4-1), J4.4 (J4-6)')

# ---------------------------------------------------------------- torsión del TS 80×80×6,35: H3.1
tau5 = num(r'= ([\d.]+) MPa', C['S5']['eq']); t_, B_ = 6.35, 80.0
T5 = tau5 * 2 * (B_ - t_)**2 * t_                              # N·mm, el mismo T de la ISO
td = 0.93 * t_                                                 # B4.2: espesor de diseño de tubos con costura
Cd = 2 * (B_ - td)**2 * td - 4.5 * (4 - m.pi) * td**3          # constante torsional (H3-1)
assert (B_ - 3*td) / td <= 2.45 * m.sqrt(E / Fy_t)             # H3.1(b)(1): F_cr = 0,6 F_y
phiT = PHI_T * 0.6 * Fy_t * Cd
put('S5', T5 / phiT, f'{f(T5/1e6, 2)}~kN·m', f'{f(phiT/1e6, 2)}~kN·m',
    f'T = {f(T5/1e6, 2)} kN·m ×ν (RISA); t_d = 0,93·6,35 = {f(td, 2)}; C = 2(B − t)²t − 4,5(4 − π)t³ = {f(Cd/1e3, 1)}·10³ mm³; '
    f'φT_n = 0,90·0,6·205·C = {f(phiT/1e6, 2)} kN·m', 'AISC 360-22 H3.1 (H3-1), B4.2')

# ---------------------------------------------------------------- pandeo de la cartela G10: E3
sig8 = num(r'σ = F_c/\(t·46\) = ([\d.]+)', C['S8']['eq']); b8 = num(r'b = ([\d.]+)', C['S8']['eq'])
sig8 /= TD; r8 = TD * 6.35 / m.sqrt(12); Lc = 1.0 * b8; Fe = m.pi**2 * E / (Lc / r8)**2
Fn = (0.658**(Fy_t / Fe)) * Fy_t if Lc / r8 <= 4.71 * m.sqrt(E / Fy_t) else 0.877 * Fe
put('S8', sig8 / (PHI_C * Fn), f'{f(sig8)}~MPa', f'{f(PHI_C*Fn)}~MPa',
    f'L_c = K·b = 1,0·{f(b8)} mm; r = t/√12 = {f(r8, 2)}; L_c/r = {f(Lc/r8)} > 25 → cap. E (J4.4b); F_e = π²E/(L_c/r)² = {f(Fe, 0)} MPa; '
    f'F_n = 0,658 elevado a (F_y/F_e), por F_y = {f(Fn)} MPa; σ = {f(sig8)} ≤ φF_n = {f(PHI_C*Fn)} MPa',
    'AISC 360-22 J4.4 (b), E3 (E3-2, E3-4)', 'K = 1,0 (I-R6g: los dos extremos soldados restringen más; con K = 1,2 el DCR da 0,25).')

# ---------------------------------------------------------------- caras del TS: J10.10 (rectangulares: AISC 360-22 cap. K no trae tabla)
Fc6 = num(r'F_c = ([\d.]+) kN', C['S6']['eq']); Rn6 = num(r'R_n = ([\d.]+) kN', C['S6']['eq']) * TD**2   # t² con el espesor de diseño
td6 = 0.93 * 6.35
phiRp6 = min(1.00 * 0.60 * Fy_t, 0.75 * 0.60 * Fu_t) * 2 * 55 * td6 / 1e3   # J4.2: menor de fluencia (J4-3) y rotura (J4-4), dos lados de la cartela
d6 = max(Fc6 / (PHI_B * Rn6), Fc6 / phiRp6)
put('S6', d6, f'{f(Fc6)}~kN', f'{f(min(PHI_B*Rn6, phiRp6))}~kN',
    f'Flexión de la cara (líneas de fluencia, J4.5): R_n = {f(Rn6)} kN (modelo de CIRSOC 302 §8.2 b, con t_d = 0,93·t); φR_n = 0,90·{f(Rn6)} = {f(PHI_B*Rn6)} kN. '
    f'Corte por punzonado (J4.2): mín(1,00·0,60·F_y; 0,75·0,60·F_u)·2·55·t_d = mín({f(0.6*Fy_t)}; {f(0.45*Fu_t)})·2·55·{f(td6, 2)} = {f(phiRp6)} kN. F_c = {f(Fc6)} kN ×ν',
    'AISC 360-22 K2.3, J10.10, J4.5, J4.2 (J4-3, J4-4)', 'K2.3 (tubo rectangular) remite al cap. J; J10.10 pide J4.2 y J4.5, y su nota de usuario sugiere líneas de fluencia: '
    'se usa el R_n de líneas de fluencia de CIRSOC 302 §8.2 (b) con φ_b de AISC (Interpretación I-R6e).')
Cs7 = num(r'C = ([\d.]+) kN', C['S7']['eq']); Ry7 = num(r'fluencia ([\d.]+)', C['S7']['eq']) * TD   # lineal en t con el espesor de diseño
put('S7', Cs7 / (1.00 * Ry7), f'{f(Cs7)}~kN', f'{f(Ry7)}~kN',
    f'Paredes laterales bajo el frente comprimido: C = {f(Cs7)} kN ×ν ≤ φR_n = 1,00·{f(Ry7)} kN (fluencia local de pared, J10.2 con φ = 1,00); el pandeo da {f(num(r"pandeo ([\d.]+)", C["S7"]["eq"]))} kN',
    'AISC 360-22 J10.2', 'R_n de CIRSOC 302 §8.1 (b)(2) (misma expresión de fluencia local de alma) con φ de AISC J10.2 (I-R6e).')

# ---------------------------------------------------------------- chapas: F11 (barra rectangular), J4.3, J4.4
for id_ in ('S9eA', 'S9fA', 'S11A', 'S9ebC', 'S9fbC', 'S11bC'):     # el Uc ya es φb·1,5F_y (CIRSOC F.11 = AISC F11-1)
    s = C[id_]['Uc'] * PHI_B * 1.5 * Fy
    put(id_, C[id_]['Uc'], f'{f(s)}~MPa', f'{f(PHI_B*1.5*Fy)}~MPa',
        f'σ = M/S = {f(s)} MPa ×ν; φM_n/S = φ_b·F_y·Z/S ≤ φ_b·1,5F_y = 0,90·1,5·235 = {f(PHI_B*1.5*Fy)} MPa', 'AISC 360-22 F11.1 (F11-1), F1')
for id_ in ('S9A', 'S9bC'):
    s = C[id_]['U'] * Fy
    put(id_, s / (PHI_B * 1.5 * Fy), f'{f(s)}~MPa', f'{f(PHI_B*1.5*Fy)}~MPa',
        f'Voladizo rectangular: σ = M/S = {f(s)} MPa ×ν ≤ φ_b·1,5F_y = {f(PHI_B*1.5*Fy)} MPa', 'AISC 360-22 F11.1 (F11-1), F1')
for id_ in ('S9cA', 'S9cbC'):
    tq = C[id_]['U'] * Fy / m.sqrt(3)
    put(id_, tq / (PHI_V * 0.6 * Fy), f'{f(tq)}~MPa', f'{f(PHI_V*0.6*Fy)}~MPa',
        f'τ = {f(tq)} MPa ×ν ≤ φ·0,60F_y = 1,00·0,60·235 = {f(0.6*Fy)} MPa', 'AISC 360-22 J4.2 (a) (J4-3)')
for id_ in ('S9dA', 'S9dbC', 'S9gA', 'S9gbC'):
    s = C[id_]['U'] * Fy
    put(id_, s / (PHI_B * Fy), f'{f(s)}~MPa', f'{f(PHI_B*Fy)}~MPa',
        f'σ = {f(s)} MPa ×ν ≤ φ_b·F_y = 0,90·235 = {f(PHI_B*Fy)} MPa (momento de fluencia, sin el 1,5 de F11)',
        'AISC 360-22 F1, J4.5', 'Sección en L o tensión combinada σ–τ (von Mises): F10 (ángulos) daría hasta 1,5·M_y y AISC no trata la tensión combinada; se toma φ_b·F_y '
        'sobre la tensión equivalente (Interpretación I-R6c).')

# ---------------------------------------------------------------- bulones del fijo (2 M20, deslizamiento crítico)
R15 = num(r'= ([\d.]+) kN; N =', C['S15']['eq']); N15 = num(r'N = .*?= ([\d.]+) kN; ν', C['S15']['eq'])
ksc = 1 - N15 / (DU * TB * 1)
phiRs = 1.00 * MU * DU * HF * TB * 1 * ksc
phiRv = 0.75 * FNV * Ab / 1e3
LE15 = min(40.0, 80.0 - 50.0)       # borde del agujero del fijo: 40 a lo largo de la chapa, 30 al borde superior (h_b = 50 en 80); se toma el menor (lado seguro)
lc = LE15 - 22 / 2
phiRb = 0.75 * min(2.4 * d * 12.7 * Fu, 1.2 * lc * 12.7 * Fu) / 1e3
phiRw = 0.75 * 2.4 * d * TW_UPN * Fu / 1e3
dcr = R15 / min(phiRs, phiRv, phiRb, phiRw)
put('S15', dcr, f'{f(R15)}~kN', f'{f(min(phiRs, phiRv, phiRb, phiRw))}~kN',
    f'R = {f(R15)} kN por bulón ×ν; T_u = {f(N15)} kN. Deslizamiento: k_sc = 1 − T_u/(D_u·T_b·n_b) = {f(ksc, 3)}; '
    f'φR_n = 1,00·μ·D_u·h_f·T_b·n_s·k_sc = 1,00·0,30·1,13·1,0·{f(TB, 0)}·1·{f(ksc, 3)} = {f(phiRs)} kN. '
    f'Corte: φF_nv·A_b = 0,75·470·{f(Ab, 0)} = {f(phiRv)} kN. Chapa ½″: φ·mín(2,4dtF_u; 1,2l_c·t·F_u) con l_c = {f(lc)} = {f(phiRb)} kN. '
    f'Alma UPN (t {f(TW_UPN)}): φ·2,4dtF_u = {f(phiRw)} kN',
    'AISC 360-22 J3.9 (J3-4), J3.10 (J3-5a), J3.7 (J3-1, t.J3.2), J3.11 (J3-6a, J3-6c), t.J3.1M',
    'Agujero estándar Ø22: φ = 1,00 en J3-4. Clase A con el alma sin pintura (S-U28). T_b = 179 kN (t.J3.1M; D-93: bulonería ISO 10.9 nueva en cada mudanza, apriete controlado).')

# modos que AISC agrega en los fijos
put('S15t', 2 * N15 / phiRt0 if (phiRt0 := 0.75 * FNT * Ab / 1e3) else 0, f'{f(2*N15)}~kN', f'{f(phiRt0)}~kN',
    f'T_u = {f(N15)} kN por bulón ×ν; con palanca tomada como el doble (cota): {f(2*N15)} kN ≤ φF_nt·A_b = 0,75·780·{f(Ab, 0)} = {f(phiRt0)} kN',
    'AISC 360-22 J3.7 (J3-1), t.J3.2', 'J3.7 pide sumar la palanca; con 2·T_u la tracción sigue siendo despreciable.')
Agv = 2 * 160 * 12.7; Anv = 2 * (160 - 1.5 * 22) * 12.7
phiBS = 0.75 * min(0.60 * Fu * Anv, 0.60 * Fy * Agv) / 1e3
put('S15bs', 2 * R15 / phiBS, f'{f(2*R15)}~kN', f'{f(phiBS)}~kN',
    f'Chapa ½″ 80×200, bulones a ±60: bloque hacia el borde a lo largo de 200, dos planos de corte de 160 y sin plano traccionado (U_bs·F_u·A_nt = 0). '
    f'A_gv = 2·160·12,7 = {f(Agv, 0)}; A_nv = 2·(160 − 1,5·22)·12,7 = {f(Anv, 0)} mm²; φR_n = 0,75·mín(0,60·F_u·A_nv; 0,60·F_y·A_gv) = {f(phiBS)} kN; '
    f'demanda: los dos bulones con R = {f(R15)} kN (cota)', 'AISC 360-22 J4.3 (J4-5)',
    'Alma de la UPN: el bloque no gobierna. Entre agujeros l_c = 120 − 22 = 98 y hasta el extremo de la cinta 545 (STEP «CT MOVIL - REAL», 14/12; Tercero); hacia el ala no hay borde libre. Con esas distancias 1,2·l_c·t·F_u > 2,4·d·t·F_u, así que gobierna el aplastamiento del alma de S15 (φ·2,4·d·t·F_u).')
put('S15g', 26 / LE15, '26~mm (mín.)', f'{f(LE15, 0)}~mm', f'Fijo: separación 120 ≥ 2⅔·d = 53 (J3.3, preferida 3d = 60); bordes 40 (a lo largo) y 30 (al borde superior de la chapa de 80, bulón a 50) ≥ 26 (J3.5, t.J3.4M). Uso 26/{f(LE15, 0)}.',
    'AISC 360-22 J3.3, J3.5, t.J3.4M')

# ---------------------------------------------------------------- deslizante B: grapa
for id_ in ('G1', 'G1b', 'G4', 'G7', 'G11'):
    s = G[id_]['U'] * Fy
    put(id_, s / (PHI_B * 1.5 * Fy), f'{f(s)}~MPa', f'{f(PHI_B*1.5*Fy)}~MPa',
        f'Faja rectangular: σ = M/S = {f(s)} MPa ×ν ≤ φ_b·1,5F_y = {f(PHI_B*1.5*Fy)} MPa', 'AISC 360-22 F11.1 (F11-1), F1',
        'G1b: sección neta (64 − 22): fluencia en la neta, más exigente que la rotura φ0,75·F_u·Z_neta.' if id_ == 'G1b' else '')
s9 = G['G9']['U'] * Fy
put('G9', s9 / (PHI_C * Fy), f'{f(s9)}~MPa', f'{f(PHI_C*Fy)}~MPa',
    f'σ = {f(s9)} MPa ≤ φF_y = 0,90·235 = {f(PHI_C*Fy)} MPa (fluencia por compresión local, J4.4 a)', 'AISC 360-22 J4.4 (J4-6)', 'Punta del ala de laminación contra canto láser: no son superficies terminadas, así que no se usa J7 (a) (1,8F_y).')
N2 = num(r'= ([\d.]+) kN ×ν', G['G2']['eq'])
phiRt = 0.75 * FNT * Ab / 1e3
put('G2', N2 / phiRt, f'{f(N2, 2)}~kN', f'{f(phiRt)}~kN',
    f'T_u = {f(N2, 2)} kN ×ν; φR_n = φF_nt·A_b = 0,75·780·{f(Ab, 0)} = {f(phiRt)} kN', 'AISC 360-22 J3.7 (J3-1), t.J3.2')
GX = json.load(open(H / 'grapa.json', encoding='utf-8'))['g3x']        # V, T y N ×ν de la combinación de G3 (grapa.py)
nu3 = GX['nu']; V3 = GX['V'] / 1e3; T3 = GX['T'] / 1e3; N3 = GX['N'] / 1e3
rm = num(r'r_m = ([\d.]+)', G['G3']['eq'])
ksc3 = 1 - N3 / (DU * TB * 1)
phiR3 = 1.00 * MU * DU * HF * TB * 1 * ksc3
d3 = V3 / phiR3 + T3 * 1e3 / (phiR3 * 1e3 * rm)
put('G3', d3, f'{f(V3, 2)}~kN; {f(T3, 0)}~N·m', f'{f(phiR3)}~kN',
    f'V = {f(V3, 2)} kN y T = {f(T3, 0)} N·m ×ν (caso II, ν = {f(nu3, 2)}; misma combinación que la ISO); T_u = {f(N3, 2)} kN en esa combinación; '
    f'k_sc = {f(ksc3, 3)}; φR_n = 1,00·0,30·1,13·1,0·{f(TB, 0)}·1·{f(ksc3, 3)} = {f(phiR3)} kN; '
    f'V/φR_n + T/(φR_n·r_m) = {f(V3/phiR3, 3)} + {f(T3/(phiR3*rm), 3)} = {f(d3, 3)} (r_m = {f(rm)} mm)',
    'AISC 360-22 J3.9 (J3-4), J3.10 (J3-5a); I-R6a/b', 'Un plano de roce (suplemento–asiento), n_s = 1. La interacción V–T del bulón único es la de la ISO (I-R6b).')
put('G12', G['G12c']['U'] * CAP_W_CIRSOC / CAP_W, f'{f(G["G12c"]["U"]*CAP_W_CIRSOC, 2)}~MPa', f'{f(CAP_W)}~MPa',
    f'f_w = {f(G["G12c"]["U"]*CAP_W_CIRSOC, 2)} MPa ×ν ≤ 0,75·0,60·480 = {f(CAP_W)} MPa; filete 8 ≥ mín. 5 (t.J2.4 con la chapa más delgada, ½″: más de 6 hasta 13)',
    'AISC 360-22 J2.4 (J2-4), t.J2.4, t.J2.5')
E6 = min(XE - 68.0, 68.0 - XS0, 32.0)
put('G6', 26 / E6, '26~mm (mín.)', f'{f(E6)}~mm', f'Borde mínimo del agujero Ø22 (M20, agujero estándar): 26 mm (t.J3.4M); el detalle tiene {f(E6)} (≥ 1,5d = 30, D-87). Uso 26/{f(E6)}.',
    'AISC 360-22 J3.5, t.J3.4M')
# modos nuevos del bulón de la grapa
phiRv3 = 0.75 * FNV * Ab / 1e3
put('G13', V3 / phiRv3, f'{f(V3, 2)}~kN', f'{f(phiRv3)}~kN', f'Si desliza, el bulón toma V = {f(V3, 2)} kN ×ν: φF_nv·A_b = 0,75·470·{f(Ab, 0)} = {f(phiRv3)} kN',
    'AISC 360-22 J3.7 (J3-1), t.J3.2', 'Respaldo del deslizamiento crítico (J3.9 pide los estados de unión de aplastamiento).')
lc3 = E6 - 22 / 2
phiRb3 = 0.75 * min(2.4 * d * TAS * Fu, 1.2 * lc3 * TAS * Fu) / 1e3
put('G14', V3 / phiRb3, f'{f(V3, 2)}~kN', f'{f(phiRb3)}~kN',
    f'Chapa más delgada: el asiento {PULG[TAS]} ({f(TAS, 2)}), l_c = {f(E6)} − 11 = {f(lc3)} mm: φ·mín(2,4dtF_u; 1,2l_c·t·F_u) = {f(phiRb3)} kN', 'AISC 360-22 J3.11a (J3-6a, J3-6c)')
dw_ = 37.0                                          # arandela ISO 7416 M20, diámetro exterior
phiRp = min(1.00 * 0.60 * Fy, 0.75 * 0.60 * Fu) * m.pi * dw_ * TAS / 1e3
put('G15', N2 / phiRp, f'{f(N2, 2)}~kN', f'{f(phiRp)}~kN',
    f'Punzonado del asiento {PULG[TAS]} (la chapa más delgada) bajo la arandela Ø{f(dw_, 0)}: mín(1,00·0,60·F_y; 0,75·0,60·F_u)·π·d_w·t = mín({f(0.6*Fy)}; {f(0.45*Fu)})·π·37·{f(TAS, 2)} = {f(phiRp)} kN', 'AISC 360-22 J4.2 (J4-3, J4-4)')

# ---------------------------------------------------------------- pasos de capacidad (formato C, ESTANDAR-MEMORIA.md §2)
from pasos_tex import L, paso, B as BX, MPa, kN, mm, mm2
def dcr(id_, dem, cap, u=MPa, d=1):
    return paso('Relación demanda/capacidad', 'Verifica si es menor o igual que 1.',
                r'DCR &= \frac{%s}{%s} = %s' % (L(dem, d), L(cap, d), BX(A[id_]['dcr'], 2, '')), ref='AISC 360-22 B3.1 (LRFD)')
PW = lambda: paso('Resistencia de diseño del filete', 'Electrodo E70 ($F_{EXX}$ = 480 MPa, Decisión interna D-94); $\phi$ = 0,75; sin el aumento por dirección de la carga ($k_{ds}$ = 1): lado seguro.',
                  r'\phi F_{nw} &= \phi\cdot0{,}60\,F_{EXX}\,k_{ds} = 0{,}75\cdot0{,}60\cdot480\cdot1{,}0 = %s' % BX(CAP_W), ref='AISC 360-22 J2.4 (J2-4), t.J2.5')
PF11 = lambda: paso('Resistencia de diseño a flexión de la chapa', 'Barra rectangular flexionada en su eje débil: el momento plástico, con el tope de 1,5 veces el de fluencia; $\phi_b$ = 0,90.',
                    r'\frac{\phi_b M_n}{S} &= \phi_b\,F_y\,\frac{Z}{S} = 0{,}90\cdot235\cdot1{,}5 = %s' % BX(PHI_B*1.5*Fy), ref='AISC 360-22 F11.1 (F11-1), F1')
for id_ in ('S3', 'S8b', 'S10', 'S10b', 'S10P', 'S12A', 'S12bC'):
    A[id_]['pasos'] = [PW(), dcr(id_, C[id_]['Uc']*CAP_W_CIRSOC, CAP_W)]
_Be = 10/(80/td)*(Fy_t*td)/(Fy_t*td)*80          # K1-1: poste y TS del mismo tubo
A['S3']['pasos'].insert(0, paso('Largo efectivo de los frentes (cap. K)', r'Unión en T tubo–tubo (poste 80×80 sobre la TS 80×80, $\beta$ = 1). La K1-1 da el ancho efectivo y la t.K5.1 lo limita a $B_b/2$ cuando $\beta$ > 0,85. Los frentes se toman con $B_e$ = 40 en $A_w$ e $I_w$, menos que su parte plana de 54,6.',
                                r'B_e &= \min\Big(\frac{10}{B/t}\,\frac{F_y\,t}{F_{yb}\,t_b}\,B_b;\ B_b;\ \frac{B_b}{2}\Big) = \min(%s;\ 80;\ 40) = %s' % (L(_Be, 1), BX(40.0, 0, mm)),
                                ref='AISC 360-22 K1.2a (K1-1), K5 (t.K5.1)'))
for id_ in ('S4', 'S4b'):
    A[id_]['nota'] = (A[id_].get('nota', '') + ' Cubrejunta paralela al eje de la TS: la t.K5.1 de AISC 360-22 solo reduce chapas transversales; el filete es efectivo en todo su largo.').strip()
for id_ in ('S4', 'S4b'):
    tau = C[id_]['Uc']*CAP_W_CIRSOC; sc = num(r'σ = F/\(50·6,35\) = ([\d.]+)', C[id_]['eq'])
    A[id_]['pasos'] = [PW(), paso('Resistencia de diseño de la chapa de la cubrejunta', 'Fluencia de la sección bruta; $\phi$ = 0,90.',
                                  r'\phi F_y &= 0{,}90\cdot205 = %s\quad(\text{tubo; se compara }\sigma/0{,}93)' % BX(0.9*Fy_t), ref='AISC 360-22 J4.1 (J4-1), J4.4 (J4-6), B4.2'),
                       paso('Relación demanda/capacidad', 'Se toma la mayor de las dos.',
                            r'DCR &= \max\Big(\frac{%s}{%s};\ \frac{%s}{%s}\Big) = %s' % (L(tau), L(CAP_W), L(sc/TD), L(0.9*Fy_t), BX(A[id_]['dcr'], 2, '')), ref='AISC 360-22 B3.1')]
A['S5']['pasos'] = [paso('Espesor de diseño y constante torsional', 'Espesor de diseño del tubo 0,93$\,t$ (Decisión interna D-94). Constante torsional del tubo rectangular.',
                         r't_d &= 0{,}93\cdot6{,}35 = %s%s' % (L(td, 2), mm),
                         r'C &= 2\,(B-t_d)^2\,t_d-4{,}5\,(4-\pi)\,t_d^3 = %s' % BX(Cd, 0, r'\,\mathrm{mm^3}'), ref='AISC 360-22 B4.2, H3.1'),
                    paso('Resistencia de diseño a torsión', 'Pared compacta: tensión crítica 0,6$\,F_y$; $\phi_T$ = 0,90.',
                         r'\phi T_n &= \phi_T\,0{,}6\,F_y\,C = 0{,}90\cdot0{,}6\cdot205\cdot%s = %s' % (L(Cd, 0), BX(phiT/1e6, 2, r'\,\mathrm{kN\,m}')), ref='AISC 360-22 H3.1 (H3-1)'),
                    dcr('S5', T5/1e6, phiT/1e6, d=2)]
A['S8']['pasos'] = [paso('Esbeltez de la cartela', 'Chapa cortada del tubo: espesor de diseño $t_d$ = 0,93·6,35 (D-94), $F_y$ = 205 MPa; radio de giro $r = t_d/\sqrt{12}$; largo de pandeo $L_c = K\,b$ con $K$ = 1,0 (Interpretación I-R6g).',
                         r'\frac{L_c}{r} &= \frac{1{,}0\cdot%s}{5{,}91/\sqrt{12}} = %s' % (L(b8), BX(Lc/r8, 1, '')), ref='AISC 360-22 J4.4 (b), E3'),
                    paso('Tensión crítica de pandeo', 'Pandeo elástico de Euler y curva de pandeo inelástico (esbeltez menor que 4,71$\sqrt{E/F_y}$).',
                         r'F_e &= \frac{\pi^2E}{(L_c/r)^2} = %s%s,\qquad F_n = 0{,}658^{F_y/F_e}\,F_y = %s' % (L(Fe, 0), MPa, BX(Fn)), ref='AISC 360-22 E3 (E3-2, E3-4)'),
                    paso('Resistencia de diseño', '$\phi_c$ = 0,90.', r'\phi F_n &= 0{,}90\cdot%s = %s' % (L(Fn), BX(PHI_C*Fn)), ref='AISC 360-22 E1'),
                    dcr('S8', sig8, PHI_C*Fn)]
A['S6']['pasos'] = [paso('Flexión de la cara (líneas de fluencia)', 'Resistencia nominal del paso anterior con $t_d$ = 0,93·t (factor 0,93² = 0,865, D-94) y el $\phi_b$ de AISC (Interpretación I-R6e).',
                         r'\phi R_n &= 0{,}90\cdot%s = %s' % (L(Rn6), BX(PHI_B*Rn6, 1, kN)), ref='AISC 360-22 J10.10, J4.5'),
                    paso('Punzonado de la cara', 'Corte en los dos lados de la cartela (55 cada uno), con el espesor de diseño; el menor entre fluencia y rotura por corte.',
                         r'\phi R_n &= \min(1{,}00\cdot0{,}60\,F_y;\ 0{,}75\cdot0{,}60\,F_u)\cdot2\cdot55\cdot t_d = \min(%s;\ %s)\cdot110\cdot%s = %s' % (L(0.6*Fy_t), L(0.45*Fu_t), L(td6, 2), BX(phiRp6, 1, kN)),
                         ref='AISC 360-22 J4.2 (J4-3, J4-4)'),
                    dcr('S6', Fc6, min(PHI_B*Rn6, phiRp6), d=1)]
A['S7']['pasos'] = [paso('Resistencia de diseño', 'Fluencia local de las paredes (paso anterior) con $t_d$ = 0,93·t (D-94) y $\phi$ = 1,00 (Interpretación I-R6e).',
                         r'\phi R_n &= 1{,}00\cdot%s = %s' % (L(Ry7), BX(Ry7, 1, kN)), ref='AISC 360-22 J10.2'), dcr('S7', Cs7, Ry7)]
for id_ in ('S9eA', 'S9fA', 'S11A', 'S9ebC', 'S9fbC', 'S11bC'):
    A[id_]['pasos'] = [PF11(), dcr(id_, C[id_]['Uc']*PHI_B*1.5*Fy, PHI_B*1.5*Fy)]
for id_ in ('S9A', 'S9bC'):
    A[id_]['pasos'] = [PF11(), dcr(id_, C[id_]['U']*Fy, PHI_B*1.5*Fy)]
for id_ in ('S9cA', 'S9cbC'):
    A[id_]['pasos'] = [paso('Resistencia de diseño al corte', 'Fluencia por corte; $\phi$ = 1,00.', r'\phi\,0{,}60\,F_y &= 1{,}00\cdot0{,}60\cdot235 = %s' % BX(0.6*Fy), ref='AISC 360-22 J4.2 (a) (J4-3)'),
                       dcr(id_, C[id_]['U']*Fy/m.sqrt(3), 0.6*Fy)]
for id_ in ('S9dA', 'S9dbC', 'S9gA', 'S9gbC'):
    A[id_]['pasos'] = [paso('Resistencia de diseño', 'Momento de fluencia, sin el factor 1,5 de las barras rectangulares, sobre la tensión equivalente (Interpretación I-R6c); $\phi_b$ = 0,90.',
                            r'\phi_b F_y &= 0{,}90\cdot235 = %s' % BX(PHI_B*Fy), ref='AISC 360-22 F1, J4.5'), dcr(id_, C[id_]['U']*Fy, PHI_B*Fy)]
A['S15']['pasos'] = [
    paso('Deslizamiento', 'Pretensado mínimo $T_b$ = 179 kN (Decisión interna D-93); superficie clase A, $\mu$ = 0,30, caras sin pintura (Supuesto S-U28); 1 plano de roce; agujero estándar ($\phi$ = 1,00). La tracción reduce la fuerza de apriete con $k_{sc}$.',
         r'k_{sc} &= 1-\frac{T_u}{D_u\,T_b\,n_b} = 1-\frac{%s}{1{,}13\cdot179\cdot1} = %s' % (L(N15), L(ksc, 3)),
         r'\phi R_n &= \phi\,\mu\,D_u\,h_f\,T_b\,n_s\,k_{sc} = 1{,}00\cdot0{,}30\cdot1{,}13\cdot1{,}0\cdot179\cdot1\cdot%s = %s' % (L(ksc, 3), BX(phiRs, 1, kN)), ref='AISC 360-22 J3.9 (J3-4), J3.10 (J3-5a), t.J3.1M'),
    paso('Corte del bulón', 'Por si desliza: M20 (área nominal $A_b$ = %s mm²), grupo 150, rosca no excluida.' % L(Ab, 0),
         r'\phi F_{nv}A_b &= 0{,}75\cdot470\cdot%s = %s' % (L(Ab, 0), BX(phiRv, 1, kN)), ref='AISC 360-22 J3.7 (J3-1), t.J3.2'),
    paso('Aplastamiento en la chapa ½″ y en el alma de la UPN', 'Distancia libre al borde $l_c$ = %s − 11 = %s (el menor de los bordes 40 y 30); alma de la UPN de 7 mm.' % (L(LE15, 0), L(lc, 0)),
         r'\phi R_n &= 0{,}75\cdot\min(2{,}4\,d\,t\,F_u;\ 1{,}2\,l_c\,t\,F_u) = %s' % BX(phiRb, 1, kN),
         r'\phi R_{n,alma} &= 0{,}75\cdot2{,}4\,d\,t_w\,F_u = %s' % BX(phiRw, 1, kN),
         ref='AISC 360-22 J3.11 (J3-6a, J3-6c)'),
    dcr('S15', R15, min(phiRs, phiRv, phiRb, phiRw))]
A['S15t']['pasos'] = [paso('Tracción con efecto palanca', 'La palanca no se calcula: se toma el doble de la tracción (lado seguro).', r'2\,T_u &= 2\cdot%s = %s' % (L(N15), BX(2*N15, 1, kN)), ref='AISC 360-22 J3.7'),
                      paso('Resistencia de diseño a tracción', 'Grupo 150.', r'\phi F_{nt}A_b &= 0{,}75\cdot780\cdot%s = %s' % (L(Ab, 0), BX(0.75*FNT*Ab/1e3, 1, kN)), ref='AISC 360-22 J3.7 (J3-1), t.J3.2'),
                      dcr('S15t', 2*N15, 0.75*FNT*Ab/1e3)]
A['S15bs']['pasos'] = [paso('Áreas de corte', 'Chapa ½″ 80×200 con los bulones a $\pm$60: el bloque sale hacia el borde con dos planos de corte de 160 y sin plano traccionado.',
                            r'A_{gv} &= 2\cdot160\cdot12{,}7 = %s%s,\qquad A_{nv} = 2\,(160-1{,}5\cdot22)\cdot12{,}7 = %s%s' % (L(Agv, 0), mm2, L(Anv, 0), mm2), ref='AISC 360-22 J4.3'),
                       paso('Resistencia de diseño', '$\phi$ = 0,75; el plano traccionado no existe ($U_{bs}F_uA_{nt}$ = 0).',
                            r'\phi R_n &= 0{,}75\cdot\min(0{,}60\,F_u\,A_{nv};\ 0{,}60\,F_y\,A_{gv}) = %s' % BX(phiBS, 1, kN), ref='AISC 360-22 J4.3 (J4-5)'),
                       paso('Demanda', 'Los dos bulones con la fuerza $R$ del chequeo de los bulones (lado seguro).', r'2\,R &= %s' % BX(2*R15, 1, kN), ref=''),
                       dcr('S15bs', 2*R15, phiBS)]
A['S15g']['pasos'] = [paso('Separación y distancias al borde', r'Separación mínima $2\tfrac23\,d$ (preferida $3\,d$); distancia mínima al borde para agujero estándar M20: 26. Bordes: 40 a lo largo de la chapa y 30 al borde superior (bulón a 50 en la chapa de 80).',
                           r's &= 120 \ge 2\tfrac23\cdot20 = 53,\qquad e = \min(40;\ 80-50) = %s \ge 26' % L(LE15, 0), ref='AISC 360-22 J3.3, J3.5, t.J3.4M'), dcr('S15g', 26, LE15, u='', d=0)]
for id_ in ('G1', 'G1b', 'G4', 'G7', 'G11'):
    A[id_]['pasos'] = [PF11(), dcr(id_, G[id_]['U']*Fy, PHI_B*1.5*Fy)]
A['G9']['pasos'] = [paso('Resistencia de diseño al contacto', 'Fluencia por compresión local: la punta del ala laminada contra el canto láser no son superficies terminadas, así que no se usa el aplastamiento de J7.',
                         r'\phi F_y &= 0{,}90\cdot235 = %s' % BX(PHI_C*Fy), ref='AISC 360-22 J4.4 (J4-6)'), dcr('G9', s9, PHI_C*Fy)]
A['G2']['pasos'] = [paso('Resistencia de diseño a tracción del bulón', 'M20 grupo 150.', r'\phi F_{nt}A_b &= 0{,}75\cdot780\cdot%s = %s' % (L(Ab, 0), BX(phiRt, 1, kN)), ref='AISC 360-22 J3.7 (J3-1), t.J3.2'),
                    dcr('G2', N2, phiRt, d=2)]
A['G3']['pasos'] = [paso('Resistencia al deslizamiento', 'Pretensado 179 kN (Decisión interna D-93); un plano de roce suplemento–asiento, clase A sin pintura (Supuesto S-U28, Interpretación I-R6f); $T_u$ = %s kN en esta combinación.' % L(N3, 2),
                         r'\phi R_n &= 1{,}00\cdot0{,}30\cdot1{,}13\cdot1{,}0\cdot179\cdot1\cdot%s = %s' % (L(ksc3, 3), BX(phiR3, 1, kN)), ref='AISC 360-22 J3.9 (J3-4), J3.10 (J3-5a)'),
                    paso('Interacción de fuerza y giro', 'La fuerza y el giro comparten el mismo rozamiento; el giro se pasa a fuerza con el radio medio (Interpretación I-R6b).',
                         r'DCR &= \frac{V}{\phi R_n}+\frac{T}{\phi R_n\,r_m} = \frac{%s}{%s}+\frac{%s}{%s\cdot%s} = %s' % (L(V3, 2), L(phiR3), L(T3*1e3, 0), L(phiR3*1e3, 0), L(rm), BX(d3, 2, '')),
                         ref='Interpretación I-R6b')]
A['G12']['pasos'] = [PW(), dcr('G12', G['G12c']['U']*CAP_W_CIRSOC, CAP_W, d=2)]
A['G6']['pasos'] = [paso('Distancia mínima al borde', 'Agujero estándar M20 cortado con láser (Decisión interna D-84).', r'e_{min} &= 26\ \mathrm{mm}\ \le\ e = %s' % L(E6, 0), ref='AISC 360-22 J3.5, t.J3.4M'),
                    dcr('G6', 26, E6, d=0)]
A['G13']['pasos'] = [paso('Corte del bulón si desliza', 'Respaldo del deslizamiento: el bulón toma toda la fuerza $V$.', r'\phi F_{nv}A_b &= 0{,}75\cdot470\cdot%s = %s' % (L(Ab, 0), BX(phiRv3, 1, kN)), ref='AISC 360-22 J3.7 (J3-1), t.J3.2'),
                     dcr('G13', V3, phiRv3, d=2)]
A['G14']['pasos'] = [paso('Aplastamiento y desgarro del agujero', 'Chapa más delgada: el asiento de %s; distancia libre al borde $l_c$ = %s − 11 = %s.' % (L(TAS, 2), L(E6, 1), L(lc3, 1)),
                          r'\phi R_n &= 0{,}75\cdot\min(2{,}4\cdot20\cdot%s\cdot360;\ 1{,}2\cdot%s\cdot%s\cdot360) = %s' % (L(TAS, 2), L(lc3, 0), L(TAS, 2), BX(phiRb3, 1, kN)), ref='AISC 360-22 J3.11 (J3-6a, J3-6c)'),
                     dcr('G14', V3, phiRb3, d=2)]
A['G15']['pasos'] = [paso('Punzonado bajo la arandela', 'Perímetro de la arandela Ø37 en la chapa más delgada, el asiento de %s; el menor entre fluencia y rotura por corte.' % L(TAS, 2),
                          r'\phi R_n &= \min(1{,}00\cdot0{,}60\,F_y;\ 0{,}75\cdot0{,}60\,F_u)\,\pi\,d_w\,t = \min(%s;\ %s)\cdot\pi\cdot37\cdot%s = %s' % (L(0.6*Fy), L(0.45*Fu), L(TAS, 2), BX(phiRp, 1, kN)), ref='AISC 360-22 J4.2 (J4-3, J4-4)'),
                     dcr('G15', N2, phiRp, d=2)]
for k in ('S1', 'S2', 'K1', 'K2', 'K3'):
    A[k]['pasos'] = []
A['K3']['pasos'] = [paso('Corrección por el acero del tubo', 'RISA-3D calcula con $F_y$ = 220 MPa (material IRAM-IAS U 500-2592 del modelo); el tubo grado I tiene $F_y$ = 205 MPa (Decisión interna D-94). H3-6 tiene un término al cuadrado: se escala por el cociente al cuadrado (cota).',
                     r'DCR &= UC\cdot\Big(\frac{220}{205}\Big)^2 = %s\cdot1{,}152 = %s' % (L(C['K3']['U'], 3), BX(A['K3']['dcr'], 2, '')), ref='AISC 360-22 H3.2 (H3-6)')]
A['S8c']['pasos'] = [paso('Resistencias de diseño de la chapa', 'Flexión plástica de la chapa rectangular ($Z/S$ = 1,5 ≤ 1,6) y corte por fluencia, con $t_d$ = 0,93·6,35.',
                          r'\phi M_n &= 0{,}90\,F_y\,\frac{t_d\,55^2}{4} = %s,\qquad \phi V_n = 1{,}00\cdot0{,}60\,F_y\,t_d\,55 = %s' % (BX(phiMn8/1e3, 3, r'\,\mathrm{kN\,m}'), BX(phiVn8, 1, kN)), ref='AISC 360-22 F11.1, J4.2'),
                     paso('Relación demanda/capacidad', 'Flexión (F11) y corte (J4.2) por separado; la AISC no da interacción para chapas. El control ISO combina las dos con Von Mises.', r'DCR &= \max\Big(\frac{%s\cdot37{,}5}{%s};\ \frac{%s}{%s}\Big) = %s' % (L(Fc8, 2), L(phiMn8, 0), L(Fc8, 2), L(phiVn8, 1), BX(d8c, 2, '')), ref='AISC 360-22 B3.1')]
for k in ('K1', 'K2'):
    A[k]['pasos'] = [paso('Corrección por el acero del tubo', 'RISA-3D calcula con $F_y$ = 220 MPa (material IRAM-IAS U 500-2592 del modelo, reporte detallado); el tubo sin costura grado I tiene $F_y$ = 205 MPa (Decisión interna D-94). Se escala el code check por el cociente (cota: la resistencia es a lo sumo lineal en $F_y$).',
                         r'DCR &= UC\cdot\frac{220}{205} = %s\cdot\frac{220}{205} = %s' % (L(C[k]["U"], 3), BX(A[k]["dcr"], 2, '')), ref='Norma IRAM-IAS U 500-218, t.2')]
json.dump(A, open(H / 'aisc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in A.items():
    print(k, v['dcr'])
