"""Rev. 6 (D-92, Fede 14/12): AISC 360-22 (LRFD) rige la unión cinta–puente; ISO 5049-1 queda de control.

Criterio de factores (el del nudo A): demanda = esfuerzo de RISA tal como sale (ya ×ν) contra φ·Rn de AISC.
DCR = demanda / φRn. FS global limpio = Rn / (demanda/ν).
Las demandas se toman de los mismos chequeos ISO (checks_v5_roz.json y grapa.json): misma combinación, mismo esfuerzo.
Fatiga: sigue ISO 5049-1 (no se convierte).

Cláusulas leídas en la sesión (14/12, ANSI-AISC 360-22 .md de la bibliografía):
 J2.4 (J2-4, J2-5, t.J2.4, t.J2.5), J3.4 (t.J3.4M), J3.7 (J3-1), J3.9 (J3-4), J3.10 (J3-5a), J3.11 (J3-6a, J3-6c),
 t.J3.1M, t.J3.2, J4.1–J4.4 (J4-1, J4-3, J4-4, J4-6), J7 (J7-1), E3 (E3-1..E3-4), F1 (φb), F11 (F11-1), H3.1 (H3-1), A3.3.
"""
import json, math as m, re
from pathlib import Path

H = Path(__file__).parent
C = {c['id']: c for c in json.load(open(H / 'checks_v5_roz.json', encoding='utf-8'))['checks']}
G = {c['id']: c for c in json.load(open(H / 'grapa.json', encoding='utf-8'))['checks']}

Fy, Fu, E, FEXX = 235.0, 340.0, 200000.0, 480.0     # F-24: R_m mín. 340 (D-78, IRAM-IAS U 500-503 t.1); E de AISC E3; E70 (S-U09)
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

# ---------------------------------------------------------------- postes: code check de RISA (AISC cap. H)
for s_, k_ in (('S1', 'K1'), ('S2', 'K2'), ('K1', 'K1'), ('K2', 'K2')):
    put(s_, C[k_]['U'], '—', '—', f'Code check de RISA-3D V19 (AISC 360, H1-1) del poste: {f(C[k_]["U"], 3)}',
        'AISC 360 cap. H (code check RISA-3D)', 'Edición de AISC 360 que aplica RISA-3D V19: a confirmar (D-92 fija 360-22).')

# ---------------------------------------------------------------- filetes: J2.4, φ = 0,75, 0,60·F_EXX, k_ds = 1
for id_ in ('S3', 'S8b', 'S10', 'S10b', 'S10P', 'S12A', 'S12bC'):
    tau = C[id_]['Uc'] * CAP_W_CIRSOC
    put(id_, tau / CAP_W, f'{f(tau)}~MPa', f'{f(CAP_W)}~MPa',
        f'f_w = {f(tau)} MPa ×ν (tensión de comparación de la ISO, √(σ² + 2τ²) en la garganta: cota de la resultante); φR_n/A_we = φ·0,60·F_EXX·k_ds = 0,75·0,60·480·1,0 = {f(CAP_W)} MPa',
        'AISC 360-22 J2.4 (J2-4), t.J2.5', 'k_ds = 1,0 (no se toma el aumento por dirección de J2-5: lado seguro). '
        'Metal base: no hace falta en filetes (nota de J2.4).')

# ---------------------------------------------------------------- cubrejuntas: filete + chapa
for id_ in ('S4', 'S4b'):
    tau = C[id_]['Uc'] * CAP_W_CIRSOC
    sc = num(r'σ = F/\(50·6,35\) = ([\d.]+)', C[id_]['eq'])
    dw, dp = tau / CAP_W, sc / (0.90 * Fy)
    put(id_, max(dw, dp), f'{f(max(tau, sc))}~MPa', f'{f(CAP_W if dw >= dp else 0.9*Fy)}~MPa',
        f'Filete: f_w = {f(tau)} ≤ {f(CAP_W)} MPa (DCR {f(dw, 3)}); chapa 50×6,35: σ = {f(sc)} ≤ φF_y = 0,90·235 = {f(0.9*Fy)} MPa (J4-1/J4-6, DCR {f(dp, 3)})',
        'AISC 360-22 J2.4 (J2-4); J4.1 (J4-1), J4.4 (J4-6)')

# ---------------------------------------------------------------- torsión del TS 80×80×6,35: H3.1
tau5 = num(r'= ([\d.]+) MPa', C['S5']['eq']); t_, B_ = 6.35, 80.0
T5 = tau5 * 2 * (B_ - t_)**2 * t_                              # N·mm, el mismo T de la ISO
td = 0.93 * t_                                                 # B4.2: espesor de diseño de tubos con costura
Cd = 2 * (B_ - td)**2 * td - 4.5 * (4 - m.pi) * td**3          # constante torsional (H3-1)
assert (B_ - 3*td) / td <= 2.45 * m.sqrt(E / Fy)               # H3.1(b)(1): F_cr = 0,6 F_y
phiT = PHI_T * 0.6 * Fy * Cd
put('S5', T5 / phiT, f'{f(T5/1e6, 2)}~kN·m', f'{f(phiT/1e6, 2)}~kN·m',
    f'T = {f(T5/1e6, 2)} kN·m ×ν (RISA); t_d = 0,93·6,35 = {f(td, 2)}; C = 2(B − t)²t − 4,5(4 − π)t³ = {f(Cd/1e3, 1)}·10³ mm³; '
    f'φT_n = 0,90·0,6·F_y·C = {f(phiT/1e6, 2)} kN·m', 'AISC 360-22 H3.1 (H3-1), B4.2')

# ---------------------------------------------------------------- pandeo de la cartela G10: E3
sig8 = num(r'σ = F_c/\(t·46\) = ([\d.]+)', C['S8']['eq']); b8 = num(r'b = ([\d.]+)', C['S8']['eq'])
r8 = 6.35 / m.sqrt(12); Lc = 1.0 * b8; Fe = m.pi**2 * E / (Lc / r8)**2
Fn = (0.658**(Fy / Fe)) * Fy if Lc / r8 <= 4.71 * m.sqrt(E / Fy) else 0.877 * Fe
put('S8', sig8 / (PHI_C * Fn), f'{f(sig8)}~MPa', f'{f(PHI_C*Fn)}~MPa',
    f'L_c = K·b = 1,0·{f(b8)} mm; r = t/√12 = {f(r8, 2)}; L_c/r = {f(Lc/r8)} > 25 → cap. E (J4.4b); F_e = π²E/(L_c/r)² = {f(Fe, 0)} MPa; '
    f'F_n = 0,658 elevado a (F_y/F_e), por F_y = {f(Fn)} MPa; σ = {f(sig8)} ≤ φF_n = {f(PHI_C*Fn)} MPa',
    'AISC 360-22 J4.4 (b), E3 (E3-2, E3-4)', 'K = 1,0 (I-R6g: los dos extremos soldados restringen más; con K = 1,2 el DCR da 0,25).')

# ---------------------------------------------------------------- caras del TS: J10.10 (rectangulares: AISC 360-22 cap. K no trae tabla)
Fc6 = num(r'F_c = ([\d.]+) kN', C['S6']['eq']); Rn6 = num(r'R_n = ([\d.]+) kN', C['S6']['eq'])
td6 = 0.93 * 6.35
phiRp6 = min(1.00 * 0.60 * Fy, 0.75 * 0.60 * Fu) * 2 * 55 * td6 / 1e3   # J4.2: menor de fluencia (J4-3) y rotura (J4-4), dos lados de la cartela
d6 = max(Fc6 / (PHI_B * Rn6), Fc6 / phiRp6)
put('S6', d6, f'{f(Fc6)}~kN', f'{f(min(PHI_B*Rn6, phiRp6))}~kN',
    f'Flexión de la cara (líneas de fluencia, J4.5): R_n = {f(Rn6)} kN (modelo de CIRSOC 302 §8.2 b); φR_n = 0,90·{f(Rn6)} = {f(PHI_B*Rn6)} kN. '
    f'Corte por punzonado (J4.2): mín(1,00·0,60·F_y; 0,75·0,60·F_u)·2·55·t_d = mín(141,0; 153,0)·2·55·{f(td6, 2)} = {f(phiRp6)} kN. F_c = {f(Fc6)} kN ×ν',
    'AISC 360-22 K2.3, J10.10, J4.5, J4.2 (J4-3, J4-4)', 'K2.3 (tubo rectangular) remite al cap. J; J10.10 pide J4.2 y J4.5, y su nota de usuario sugiere líneas de fluencia: '
    'se usa el R_n de líneas de fluencia de CIRSOC 302 §8.2 (b) con φ_b de AISC (I-R6e, a confirmar por Fede).')
Cs7 = num(r'C = ([\d.]+) kN', C['S7']['eq']); Ry7 = num(r'fluencia ([\d.]+)', C['S7']['eq'])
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
        'sobre la tensión equivalente (I-R6c, a confirmar por Fede).')

# ---------------------------------------------------------------- bulones del fijo (2 M20, deslizamiento crítico)
R15 = num(r'= ([\d.]+) kN; N =', C['S15']['eq']); N15 = num(r'N = .*?= ([\d.]+) kN; ν', C['S15']['eq'])
ksc = 1 - N15 / (DU * TB * 1)
phiRs = 1.00 * MU * DU * HF * TB * 1 * ksc
phiRv = 0.75 * FNV * Ab / 1e3
lc = 40 - 22 / 2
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
    'Bloque en el alma de la UPN: no se verifica, falta la distancia de los agujeros al ala en el CAD.')
put('S15g', 26 / 40, '26~mm (mín.)', '40~mm', 'Fijo: separación 120 ≥ 2⅔·d = 53 (J3.3, preferida 3d = 60); borde 40 ≥ 26 (J3.5, t.J3.4M). Uso 26/40.',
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
put('G6', 26 / 30, '26~mm (mín.)', '30~mm', 'Borde mínimo del agujero Ø22 (M20, agujero estándar): 26 mm (t.J3.4M); el detalle tiene 30 (= 1,5d, D-87). Uso 26/30.',
    'AISC 360-22 J3.5, t.J3.4M')
# modos nuevos del bulón de la grapa
phiRv3 = 0.75 * FNV * Ab / 1e3
put('G13', V3 / phiRv3, f'{f(V3, 2)}~kN', f'{f(phiRv3)}~kN', f'Si desliza, el bulón toma V = {f(V3, 2)} kN ×ν: φF_nv·A_b = 0,75·470·{f(Ab, 0)} = {f(phiRv3)} kN',
    'AISC 360-22 J3.7 (J3-1), t.J3.2', 'Respaldo del deslizamiento crítico (J3.9 pide los estados de unión de aplastamiento).')
lc3 = 30 - 22 / 2
phiRb3 = 0.75 * min(2.4 * d * 12.7 * Fu, 1.2 * lc3 * 12.7 * Fu) / 1e3
put('G14', V3 / phiRb3, f'{f(V3, 2)}~kN', f'{f(phiRb3)}~kN',
    f'Chapa más delgada ½″ (grapa y asiento), l_c = 30 − 11 = {f(lc3)} mm: φ·mín(2,4dtF_u; 1,2l_c·t·F_u) = {f(phiRb3)} kN', 'AISC 360-22 J3.11a (J3-6a, J3-6c)')
dw_ = 37.0                                          # arandela ISO 7416 M20, diámetro exterior
phiRp = min(1.00 * 0.60 * Fy, 0.75 * 0.60 * Fu) * m.pi * dw_ * 12.7 / 1e3
put('G15', N2 / phiRp, f'{f(N2, 2)}~kN', f'{f(phiRp)}~kN',
    f'Punzonado de la grapa ½″ bajo la arandela Ø{f(dw_, 0)}: mín(1,00·0,60·F_y; 0,75·0,60·F_u)·π·d_w·t = mín(141,0; 153,0)·π·37·12,7 = {f(phiRp)} kN', 'AISC 360-22 J4.2 (J4-3, J4-4)')

json.dump(A, open(H / 'aisc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in A.items():
    print(k, v['dcr'])
