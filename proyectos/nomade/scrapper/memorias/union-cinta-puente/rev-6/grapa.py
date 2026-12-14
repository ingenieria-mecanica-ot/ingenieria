"""Deslizante opción B (D-87, adoptada 11/12): grapa abulonada en lugar del bulón por el alma de la UPN.
Uso: python grapa.py -> grapa.json (verificaciones), grapa-union-cinta-puente.pdf (HOY / PROPUESTA, formato plano), fig/grapa*.svg.

Geometría (mm; x a lo largo del TS desde el eje del poste, positivo hacia la punta del ala de la UPN; y desde la cara superior
del poste; z a lo largo de la cinta):
  asiento ampliado 150×200 (x = −50 … +100), espesor en espesores.py; medidas de los DXF cotizados (Proveedor, 14/12).
  UPN 140: alma de −24,5 a −17,5; ala inferior de −24,5 a +35,5, apoyada en el calce (6,35) sobre el asiento.
  suplemento ¾″ (19,05) de una pieza, x = 36,5 … 100, 80 a lo largo; grapa ½″ x = 20 … 100, 64 a lo largo; pasa 15,5 sobre el ala
  con luz real 3,9 sobre la cara inclinada (8 %) del ala (2,7 si el ala fuera recta de 10). Las tres piezas son láser. La grapa (64 de ancho)
  va SOLDADA al suplemento (80) con 2 filetes de 8 laterales (Fede 11/12 13:03): una sola pieza guiada por la punta del ala.
  bulón: 1 M20 HV 10.9 pretensado en x = 68 (27 al borde exterior), vertical: grapa + suplemento + asiento.
Cargas: RISA V19_V2 y V19_Roz, interfaz cinta–poste de los 20 deslizantes, CADA verificación con la combinación que la gobierna
(levantamiento y retroceso de la MISMA corrida, poste y LC).
Método (D-83): tensión con Shigley/CIRSOC donde la ISO no da fórmula; verificación con la ISO 5049-1 (§5.3, §6.3.1, §6.3.2, t.12–t.16,
§7 t.18/t.21). Factores como en S15 (D-66, D-71): esfuerzo ×ν ÷ ν contra N_a y T_a, que ya traen ν_a y ν_T. Rp0,2 = 235 (F-24, D-78)."""
import json, gzip, math as m, subprocess
from pathlib import Path
import numpy as _np
H = Path(__file__).resolve().parent
DAT = H.parent / 'rev-4'
FIX = {'M306', 'M308'}
nu = {'I': 1.5, 'II': 1.33, 'III': 1.2}
NU_T = {'I': 1.4, 'II': 1.25, 'III': 1.1}                     # ISO t.13
def grupos(roz):
    g = {'I': range(8, 18), 'II': list(range(18, 54)) + (list(range(97, 133)) if roz else []), 'III': range(54, 69)}
    return g
COMB = []                                                      # (corrida, poste, lc, caso, F_up, F_t) ×ν, N
for roz, run in ((False, 'V2'), (True, 'V19_Roz')):
    IF = json.load(gzip.open(DAT / f"iface_v2{'_roz' if roz else ''}.json.gz", 'rt'))
    GRc = grupos(roz)
    for r in IF:
        for p in IF[r]:
            if p in FIX: continue
            for cs, lcs in GRc.items():
                for lc in lcs:
                    F = IF[r][p][str(lc)]
                    COMB.append((f'{run} {r}', p, lc, cs, max(0.0, -F[1])*1e3, abs(F[2])*1e3, abs(F[0])*1e3))
s_lim = 235.0
T6 = 6.35
TG, TS = 12.7, 19.05
XG0, XB, B, BG = 20.0, 68.0, 80.0, 64.0
from espesores import XE, XS0, TAS, TCV, PULG     # BG: grapa más angosta (8 por lado) para el rincón de los filetes grapa–suplemento (Fede 11/12 13:03). revisión indep. 11/12: asiento 142 (aprobado), bulón a 68: 27 al borde, 4,5 de luz arandela–filete W6
W_AS = XE + 50.0                                       # STEP UCP Móvil final (11/12 14:31)
F_p = 0.7*900*245                                      # ISO §6.3.1: σ = 0,7·Rp0,2 sobre A_s (t.14: 155 kN)
MU, MU_C = 0.30, 0.25                                  # ISO t.12 (preparación simple, Fe 360) · rozamiento cinta–poste D-70 (ISO §3.2.5)
grip = TG + TS + TAS + 2*4                               # + 2 arandelas HV de 4 (fasten.it, secundaria: S-U26)
PHI = float(_np.interp(grip/20, [0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4], [0.43, 0.42, 0.40, 0.38, 0.36, 0.33, 0.32, 0.30]))   # ISO t.15
Na = lambda cs: 0.12*900*245/(nu[cs]*PHI)              # ISO §6.3.2
Ta = lambda cs: (F_p - Na(cs))*MU*1/NU_T[cs]           # ISO §6.3.1–6.3.2, como S15 (F − N_a)
RO, RI = 37/2, 22/2                                    # arandela HV Ø37 (S-U26) y agujero Ø22
RM = 2/3*(RO**3 - RI**3)/(RO**2 - RI**2)               # radio medio de rozamiento, anillo con presión uniforme
EZ = B/2
# UPN 140, IRAM-IAS U 500-509-2 (tabla leída 11/12): b 60, t_f 10 a b/2, cara interior del ala con pendiente 8 %, t1 = 7,6 en la punta, r2 = 5
PEND, TF, T1, R2, X_ESP = 0.08, 10.0, 7.60, 5.0, -24.5   # X_ESP: espalda del alma (x de la cara exterior)
def t_ala(x): return TF + PEND*((X_ESP + 30.0) - x)       # espesor del ala a la abscisa x
Y_ALA = TAS + T6                                            # cara inferior (plana) del ala, sobre el calce
LUZ = (TAS + TS) - (Y_ALA + t_ala(XG0))                     # luz real nariz de la grapa – cara inclinada del ala
H9 = T1 - R2                                              # altura plana de contacto de la punta contra el canto (sin el redondeo r2)
C = []
from pasos_tex import L, paso, B as BX, MPa, N_, Nmm, mm, mm2, mm3, kN
def add(i, tit, ref, eq, U, nota='', w=None, pasos=None, que=''):
    rz = dict(barra=w[1], lc=w[2], corrida=w[0].replace('_', ' '), caso=w[3], Fup=w[4]/1e3, Ft=w[5]/1e3, Fx=w[6]/1e3, iface=True, grapa=True) if w else None
    C.append(dict(id=i, titulo=tit, ref=ref, eq=eq, U=round(U, 4), nota=nota, comb=(f'{w[1]}, LC {w[2]}, {w[0]} (caso {w[3]})' if w else ''),
                  pasos=pasos or [], que=que, rz=rz))
PUP = lambda c: paso('Levantamiento de la cinta', 'Fuerza hacia arriba de la cinta sobre el apoyo, de RISA, en la combinación que gobierna.', r'F_{up} &= %s' % BX(c[4], 0, N_), ref='RISA-3D, fuerza de interfaz')
fx = lambda v, d=1: f'{v:.{d}f}'.replace('.', ',')
wU = max(COMB, key=lambda c: c[4]); Fup = wU[4]
wT = max(COMB, key=lambda c: c[5]); Ft = wT[5]

# G1 nariz de la grapa (voladizo desde el borde del suplemento; carga en la punta: cota)
a1 = XS0 - XG0; s1 = Fup*a1/(BG*TG**2/6)
add('G1', 'Grapa ½″: flexión de la nariz por el levantamiento', 'ISO 5049-1 §5.3',
    f'σ = F_up·{fx(a1)}/({BG:g}·12,7²/6) = {fx(s1)} MPa ≤ 235', s1/s_lim, 'Carga en la punta de la nariz (cota).', wU,
    que='La nariz de la grapa retiene el ala de la UPN cuando la cinta se levanta; trabaja como un voladizo desde el borde del suplemento.',
    pasos=[PUP(wU), paso('Tensión de flexión de la nariz', 'Voladizo de $a$ = %s (de la nariz al suplemento), con la carga en la punta (lado seguro); sección 64 × 12,7.' % fx(a1),
           r'f_b &= \frac{F_{up}\,a}{b_g\,t_g^2/6} = \frac{%s\cdot%s}{64\cdot12{,}7^2/6} = %s' % (L(Fup, 0), L(a1), BX(s1)), ref='Estática')])
# G1b grapa en la sección del agujero (palanca: nariz en XG0, bulón en XB, apoyo en XE)
M1b = Fup*(XB - XG0); s1b = M1b/((BG - 22)*TG**2/6)
add('G1b', 'Grapa ½″: flexión en la sección del agujero (palanca)', 'ISO 5049-1 §5.3',
    f'M = F_up·({XB:g} − {XG0:g}) = {fx(M1b/1e6, 3)} kN·m; σ = M/(({BG:g} − 22)·12,7²/6) = {fx(s1b)} MPa ≤ 235', s1b/s_lim, 'Sección neta descontando el agujero Ø22; ancho entero de la grapa (64). Los filetes laterales no se cuentan (lado seguro).', wU,
    que='La grapa hace palanca entre la nariz, el bulón y el borde del suplemento; se verifica la sección debilitada por el agujero.',
    pasos=[PUP(wU), paso('Momento en la sección del agujero', 'Levantamiento en la nariz ($x$ = 20) y bulón en $x$ = 68.',
           r'M &= F_{up}\,(68-20) = %s\cdot48 = %s' % (L(Fup, 0), BX(M1b, 0, Nmm)), ref='Estática'),
           paso('Tensión de flexión en la sección neta', 'Ancho 64 menos el agujero Ø22.',
           r'f_b &= \frac{M}{(64-22)\,t_g^2/6} = \frac{%s}{42\cdot12{,}7^2/6} = %s' % (L(M1b, 0), BX(s1b)), ref='Estática')])
# G2 bulón: tracción adicional por palanca, ×ν ÷ ν contra N_a (como S15)
def u2(c): N = c[4]*(XE - XG0)/(XE - XB); return (N/nu[c[3]])/Na(c[3]), N
w2 = max(COMB, key=lambda c: u2(c)[0]); U2, N2 = u2(w2)
add('G2', 'Bulón M20 HV 10.9 pretensado: tracción adicional (palanca)', 'ISO 5049-1 §6.3.2, t.15, t.16',
    f'N = F_up·({XE:g} − {XG0:g})/({XE:g} − {XB:g}) = {fx(N2/1e3, 2)} kN ×ν; N/ν = {fx(N2/nu[w2[3]]/1e3, 2)} ≤ N_a = 0,12·Rp0,2·A_s/(ν_a·φ) = {fx(Na(w2[3])/1e3)} kN (l_g/d = {fx(grip/20, 2)}, φ = {fx(PHI, 3)})', U2,
    'Palanca con apoyo en el borde exterior del suplemento (cota). N_a del caso de la combinación que gobierna.', w2,
    que='El bulón de la grapa recibe una tracción adicional por la palanca de la nariz cuando la cinta se levanta.',
    pasos=[PUP(w2), paso('Tracción adicional en el bulón', 'Palanca con apoyo en el borde exterior del suplemento ($x$ = %s): nariz en 20, bulón en 68 (lado seguro).' % L(XE, 0),
           r'T_u &= F_{up}\,\frac{%s-20}{%s-68} = %s\cdot\frac{%s}{%s} = %s' % (L(XE, 0), L(XE, 0), L(w2[4], 0), L(XE - XG0, 0), L(XE - XB, 0), BX(N2/1e3, 2, kN)), ref='Equilibrio')])
# G3 retroceso + roce longitudinal + giro sobre el único plano de rozamiento suplemento–asiento
def u3(c):
    ft, up, cs = c[5], c[4], c[3]
    Fzl = c[6]                                                # fuerza a lo largo de la cinta de RISA (F_x de la interfaz, misma combinación; §6.8), toda a la grapa (cota, I-R6a)
    V = m.hypot(ft + PEND*up, Fzl)/nu[cs]                     # la nariz apoya en la cara inclinada 8 %: empuja la grapa hacia la punta
    Tq = (ft*EZ + Fzl*(XB - XG0))/nu[cs]                      # F_x aplicada en la nariz, el brazo mayor (cota)
    return V/Ta(cs) + Tq/(Ta(cs)*RM), V, Tq
w3 = max(COMB, key=lambda c: u3(c)[0]); U3, V3, Tq3 = u3(w3)
add('G3', 'Grapa + suplemento soldados: retroceso, roce a lo largo y giro (rozamiento suplemento–asiento)', 'ISO 5049-1 §6.3.1, §6.3.2, t.12, t.13 · mecánica: anillo de presión uniforme',
    f'F_x = {fx(w3[6]/1e3, 2)} kN (RISA); V = √((F_t + 0,08·F_up)² + F_x²)/ν = {fx(V3/1e3, 2)} kN; T = (F_t·{EZ:g} + F_x·{XB-XG0:g})/ν = {fx(Tq3/1e3, 1)} N·m; '
    f'T_a = (F − N_a)·μ/ν_T = {fx(Ta(w3[3])/1e3)} kN; r_m = {fx(RM)}; V/T_a + T/(T_a·r_m) = {fx(U3, 3)}', U3,
    'Un plano de rozamiento (suplemento–asiento), caras sin pintura (μ 0,30, t.12; S-U28). F_x: fuerza a lo largo de la cinta que reporta RISA en la interfaz, toda a la grapa y aplicada en la nariz (cota; interpretación I-R6a, a confirmar por el responsable: parte la toma el calce). Interacción lineal V/T_a + T/(T_a·r_m) con r_m del anillo de presión uniforme bajo la arandela (interpretación I-R6b, a confirmar). F_t en un extremo del largo y componente 0,08·F_up de la cara inclinada del ala (cotas).', w3,
    que='La grapa y el suplemento, soldados, están apretados contra el asiento por el bulón pretensado; deben tomar por rozamiento el retroceso de la cinta, la fuerza a lo largo de la cinta y el giro que generan.',
    pasos=[paso('Fuerzas de la cinta en la grapa', 'De RISA, en la combinación que gobierna: fuerza transversal $F_t$, levantamiento $F_{up}$ y fuerza a lo largo de la cinta $F_x$. La nariz apoya en la cara inclinada 8 %% del ala, que agrega 0,08$\\,F_{up}$ hacia afuera.',
           r'V &= \sqrt{(F_t+0{,}08\,F_{up})^2+F_x^2} = \sqrt{(%s+0{,}08\cdot%s)^2+%s^2} = %s' % (L(w3[5], 0), L(w3[4], 0), L(w3[6], 0), BX(V3*nu[w3[3]]/1e3, 2, kN)),
           ref='Interpretación I-R6a'),
           paso('Momento de giro sobre el plano de rozamiento', '$F_t$ con brazo 40 (medio largo de la grapa) y $F_x$ aplicada en la nariz, a 48 del bulón (lado seguro).',
           r'T &= F_t\cdot40+F_x\cdot48 = %s\cdot40+%s\cdot48 = %s' % (L(w3[5], 0), L(w3[6], 0), BX(Tq3*nu[w3[3]]/1e3, 0, r'\,\mathrm{N\,m}')), ref='Equilibrio'),
           paso('Radio medio de rozamiento', 'Anillo de presión uniforme bajo la arandela (exterior Ø37, agujero Ø22).',
           r'r_m &= \frac23\,\frac{r_e^3-r_i^3}{r_e^2-r_i^2} = \frac23\,\frac{18{,}5^3-11^3}{18{,}5^2-11^2} = %s' % BX(RM, 2, mm), ref='Interpretación I-R6b')])
# G9 contacto de la punta del ala contra el canto del suplemento
s9 = Ft/(H9*B)
add('G9', 'Contacto punta del ala de la UPN – canto del suplemento', 'ISO 5049-1 §5.3',
    f'σ = F_t/({fx(H9)}·{B:g}) = {fx(s9)} MPa ≤ 235', s9/s_lim, 'Punta del ala: t1 = 7,6 (IRAM-IAS U 500-509-2) menos el redondeo r2 = 5: quedan 2,6 de cara plana contra el canto de 19,05 (cota).', wT,
    que='Con empuje hacia afuera, la punta del ala de la UPN apoya contra el canto del suplemento; se verifica la presión de contacto.',
    pasos=[paso('Fuerza transversal', 'De RISA, en la combinación que gobierna.', r'F_t &= %s' % BX(Ft, 0, N_), ref='RISA-3D, fuerza de interfaz'),
           paso('Presión de contacto', 'Cara plana de la punta del ala: espesor 7,6 menos el redondeo de 5 (Norma IRAM-IAS U 500-509-2), en los 80 del suplemento.',
           r'f_p &= \frac{F_t}{h_c\,80} = \frac{%s}{%s\cdot80} = %s' % (L(Ft, 0), L(H9), BX(s9)), ref='Estática')])
# G11 ala inferior de la UPN: voladizo desde el alma hasta la nariz de la grapa (material de la cinta: S-U27)
a11 = XG0 - (-17.5); t11 = t_ala(-17.5); s11 = Fup*a11/(BG*t11**2/6)
add('G11', 'Ala inferior de la UPN 140 (cinta): flexión local por la nariz', 'ISO 5049-1 §5.3',
    f'σ = F_up·{fx(a11)}/({BG:g}·{fx(t11)}²/6) = {fx(s11)} MPa ≤ 235', s11/s_lim, 'Voladizo desde la cara interior del alma hasta el inicio de la nariz (cota), ancho 64 de la nariz (el ala es continua: reparte más); espesor en el arranque con la pendiente 8 %. Material de la UPN de la cinta: F-24 (S-U27, cerrado).', wU,
    que='El ala inferior de la UPN de la cinta se flexiona entre el alma y la nariz de la grapa cuando la cinta se levanta.',
    pasos=[PUP(wU), paso('Tensión de flexión del ala', 'Voladizo desde la cara interior del alma ($x$ = −17,5) hasta la nariz ($x$ = 20): $a$ = %s; espesor del ala en el arranque, con la pendiente de 8 %%: %s; ancho 64 (lado seguro: el ala es continua).' % (fx(a11), fx(t11)),
           r'f_b &= \frac{F_{up}\,a}{64\,t_f^2/6} = \frac{%s\cdot%s}{64\cdot%s^2/6} = %s' % (L(Fup, 0), L(a11), L(t11), BX(s11)), ref='Estática')])
# G12 filetes grapa–suplemento (Fede 11/12 13:03: se sueldan; una sola pieza guiada por la punta del ala)
# Dos filetes longitudinales en z = ±BG/2, de XS0 a XE, en el rincón que deja la grapa de 64 sobre el suplemento de 80.
# CIRSOC 301-2018 t.J.2.4 (leída 11/12): parte más gruesa ¾″ = 19,05 > 19 → lado mínimo 8, una pasada; J.2.2(b): máx. 12,7 − 2.
# Toman, como cota, todo lo que la grapa recibe en el plano (el rozamiento grapa–suplemento no se cuenta):
#   F_x = 0,08·F_up (cara inclinada del ala) y F_z = 0,25·F_up (roce de la cinta en la nariz, D-70), ambas en la nariz (x = XG0, z = 0).
WL, LW = 8.0, XE - XS0; AW = 0.707*WL; LE = LW - 2*WL          # largo efectivo descontando un lado en cada extremo (cota)
XC = (XS0 + XE)/2; ZW = BG/2
IPW = 2*AW*(LE*ZW**2 + LE**3/12)                              # momento polar de los dos cordones (garganta)
def tw12(c):
    up = c[4]; fx_, fz_ = PEND*up, MU_C*up; Tw = fz_*(XC - XG0)
    tx = fx_/(2*AW*LE) + Tw*ZW/IPW; tz = fz_/(2*AW*LE) + Tw*(LE/2)/IPW
    return m.hypot(tx, tz)
TAU_A = {'I': 113.0, 'II': 127.0, 'III': 141.0}                # ISO 5049-1 t.10, corte, todos los tipos de soldadura, Fe 360 (leída 11/12)
w12 = max(COMB, key=lambda c: tw12(c)/nu[c[3]]/TAU_A[c[3]]); t12 = tw12(w12); U12 = t12/nu[w12[3]]/TAU_A[w12[3]]
add('G12', 'Filetes grapa–suplemento (2 × 8, longitudinales): corte', 'ISO 5049-1 §6.1, t.10 · CIRSOC 301-2018 t.J.2.4, J.2.2(b)',
    f'F_x = 0,08·F_up, F_z = 0,25·F_up en la nariz; T = F_z·{fx(XC - XG0, 2)}; a = 0,707·8 = {fx(AW, 2)}; l_ef = {fx(LW)} − 2·8 = {fx(LE)}; '
    f'I_p = {fx(IPW/1e3)}·10³ mm⁴; τ_w = {fx(t12, 2)} MPa ×ν; τ_w/ν = {fx(t12/nu[w12[3]], 2)} ≤ τ_a = {TAU_A[w12[3]]:g} (caso {w12[3]})', U12,
    'Método elástico del grupo de cordones (centro en el medio del largo). El rozamiento grapa–suplemento bajo la arandela no se cuenta (lado seguro).', w12,
    que='Los 2 filetes de 8 que unen la grapa al suplemento toman las fuerzas que la cinta aplica en la nariz, en el plano de la grapa.',
    pasos=[PUP(w12), paso('Fuerzas en la nariz', 'Componente de la cara inclinada del ala (8 %) y rozamiento de la cinta (Norma ISO 5049-1 §3.2.5, $\\mu$ = 0,25).',
           r'F_x &= 0{,}08\,F_{up} = %s,\qquad F_z = 0{,}25\,F_{up} = %s,\qquad T = F_z\cdot%s = %s' % (L(PEND*w12[4], 0) + N_, L(MU_C*w12[4], 0) + N_, L(XC - XG0, 2), BX(MU_C*w12[4]*(XC - XG0), 0, Nmm)), ref='Estática'),
           paso('Propiedades del grupo de filetes', 'Dos filetes de 8 a $\\pm$32, largo efectivo %s (se descuenta un cateto en cada extremo).' % fx(LE),
           r'a &= 0{,}707\cdot8 = %s%s,\qquad I_p = 2\,a\Big(l\,z^2+\frac{l^3}{12}\Big) = %s%s' % (L(AW, 2), mm, L(IPW, 0), r'\,\mathrm{mm^4}'), ref='Grupo elástico'),
           paso('Tensión en la garganta', 'Suma vectorial de corte directo y torsión en el extremo más cargado.', r'f_w &= %s' % BX(t12, 2), ref='AISC 360-22 J2.4')])
c12 = t12/(0.60*0.6*480)                                       # control CIRSOC J.2.5: φ 0,60, F_nw = 0,6·F_EXX, F_EXX 480 (S-U09)
add('G12c', 'Filetes grapa–suplemento: control CIRSOC 301 (φ·F_nw)', 'CIRSOC 301-2018 t.J.2.5',
    f'τ_w = {fx(t12, 2)} MPa ×ν ≤ φ·0,6·F_EXX = 0,60·0,6·480 = {fx(0.6*0.6*480)} MPa', c12, 'Control, no rige. F_EXX = 480 (E70, S-U09 cerrado).', w12)
w12f = max((c for c in COMB if c[0].startswith('V2') and c[3] == 'I'), key=lambda c: tw12(c))
t12f = tw12(w12f)/1.5
add('G12f', 'Fatiga: filetes grapa–suplemento, corte (clase C)', 'ISO 5049-1 §7, t.24 (soldaduras, clase C)',
    f'τ_w,máx = {fx(t12f, 2)} MPa (caso I ÷ 1,5); κ tomado −1 (cota) ≤ τ_D = 56', t12f/56.0,
    'Todos los deslizantes, caso I de V2. Mismo τ_D que F3 (t.24, clase C, κ = −1).', w12f,
    que='Los filetes grapa–suplemento cambian de tensión con cada levantamiento de la cinta.',
    pasos=[paso('Tensión de servicio', 'Tensión del chequeo estático con cargas de servicio del caso I (÷ 1,5); se toma la inversión completa ($\\kappa = -1$): lado seguro.',
           r'\tau_w &= %s,\qquad \tau_D = %s' % (BX(t12f, 2), BX(56.0, 0)), ref='ISO 5049-1 §7.1, t.24')])
# G4 asiento ampliado: voladizo desde la cara del poste hasta el bulón
M4 = N2*(XB - 40.0); s4 = M4/(200*TAS**2/6)
add('G4', f'Asiento {PULG[TAS]} ampliado ({W_AS:g}): voladizo cara del poste – bulón', 'ISO 5049-1 §5.3',
    f'M = N·({XB:g} − 40) = {fx(M4/1e6, 3)} kN·m (cota); σ = M/(200·{fx(TAS, 2)}²/6) = {fx(s4)} MPa ≤ 235', s4/s_lim, '', w2,
    que='La parte ampliada del asiento, entre la cara del poste y el bulón de la grapa, recibe la tracción del bulón.',
    pasos=[paso('Momento en la cara del poste', 'Tracción adicional del bulón (chequeo del bulón) a 68 − 40 = 28 de la cara del poste.',
           r'M &= T_u\,(68-40) = %s\cdot28 = %s' % (L(N2, 0), BX(M4, 0, Nmm)), ref='Estática'),
           paso('Tensión de flexión', 'Sección del asiento 200 × %s.' % L(TAS, 2), r'f_b &= \frac{M}{200\,t^2/6} = \frac{%s}{200\cdot%s^2/6} = %s' % (L(M4, 0), L(TAS, 2), BX(s4)), ref='Estática')])
# G7/G8 chapa vertical: solo el empuje por contacto (e_c = 43,175); el retroceso va al suplemento. Los dos sentidos de F_t como empuje.
CV = json.loads((DAT / 'curvas_iso5049_t20_t21.json').read_text(encoding='utf-8'))
W7 = 200*TCV**2/6
s7 = Ft*43.175/W7
add('G7', f'Chapa vertical {PULG[TCV]} (sin colisa): flexión por el empuje', 'ISO 5049-1 §5.3',
    f'σ = F_t·43,2/(200·{fx(TCV, 2)}²/6) = {fx(s7)} MPa ≤ 235', s7/s_lim, 'La chapa solo recibe el empuje por contacto (S-U11).', wT,
    que='En el deslizante la chapa vertical solo recibe el empuje de la cinta por contacto; el retroceso lo toma la grapa.',
    pasos=[paso('Tensión de flexión en el pie de la chapa', 'Resultante del contacto a $e_c$ = 43,2 del asiento (Supuesto S-U11); sección 200 × %s.' % L(TCV, 2),
           r'f_b &= \frac{F_t\,e_c}{200\,t^2/6} = \frac{%s\cdot43{,}2}{200\cdot%s^2/6} = %s' % (L(Ft, 0), L(TCV, 2), BX(s7)), ref='Estática')])
w8 = max((c for c in COMB if c[0].startswith('V2') and c[3] == 'I'), key=lambda c: c[5])
sm8 = w8[5]/1.5*43.175/W7; sD8 = float(_np.interp(0.0, CV['kappa'], CV['C_t_K4']))
add('G8', 'Fatiga: pie de los filetes de la chapa vertical (452, K4), solo empuje', 'ISO 5049-1 §7, t.18 (452, K4), t.21',
    f'σ_max = F_t,I/1,5·43,2/W = {fx(sm8)} MPa; σ_min = 0 (sin retroceso); κ = 0; σ_D = {fx(sD8)}', sm8/sD8,
    'Todos los deslizantes, caso I de V2, el mayor |F_t| tomado como empuje (cualquier sentido).', w8,
    que='El pie de los filetes de la chapa vertical del deslizante cambia de tensión con el empuje de la cinta.',
    pasos=[paso('Tensión de servicio', 'Mayor fuerza transversal del caso I (÷ 1,5) como empuje; sin retroceso la tensión mínima es 0 ($\\kappa$ = 0).',
           r'\sigma_{max} &= \frac{F_t}{1{,}5}\cdot\frac{43{,}2}{200\cdot12{,}7^2/6} = %s,\qquad \sigma_D(\kappa=0) = %s' % (BX(sm8), BX(sD8)), ref='ISO 5049-1 §7, t.18 (452, K4), t.21')])
# G12b fatiga del metal base de la grapa en el extremo de los filetes (x = XS0): flexión de la nariz, K4 (el más severo: cota)
w12b = max((c for c in COMB if c[0].startswith('V2') and c[3] == 'I'), key=lambda c: c[4])
s12b = w12b[4]/1.5*(XS0 - XG0)/(BG*TG**2/6); sD12b = float(_np.interp(0.0, CV['kappa'], CV['C_t_K4']))
add('G12b', 'Fatiga: grapa en el extremo de los filetes (flexión de la nariz)', 'ISO 5049-1 §7, t.18 (K4, cota), t.21',
    f'σ_max = F_up,I/1,5·{fx(XS0 - XG0)}/({BG:g}·12,7²/6) = {fx(s12b)} MPa; σ_min = 0; κ = 0; σ_D = {fx(sD12b)}', s12b/sD12b,
    'Todos los deslizantes, caso I de V2. Se toma K4 (grupo de entalla más severo de t.18) para el extremo del filete longitudinal: cota.', w12b,
    que='La grapa, en el extremo de sus filetes, cambia de tensión con cada levantamiento de la cinta.',
    pasos=[paso('Tensión de servicio', 'Flexión de la nariz en el extremo del filete ($x$ = %s) con' % L(XS0, 1) + ' el mayor levantamiento del caso I (÷ 1,5); grupo K4, el más severo de la t.18 (lado seguro).',
           r'\sigma_{max} &= \frac{F_{up}}{1{,}5}\cdot\frac{%s}{64\cdot12{,}7^2/6} = %s,\qquad \sigma_D(\kappa=0) = %s' % (L(XS0 - XG0, 1), BX(s12b), BX(sD12b)), ref='ISO 5049-1 §7, t.18, t.21')])
# G6 bordes del agujero. ISO 5049-1 no fija mínimo; CIRSOC 301 t.J.3.4 (láser, D-84): 26; criterio adoptado (Fede 11/12, D-87):
# 1,5·d = 30 (Shigley §8-12: «al menos 1½ diámetros desde el borde»)
e6 = min(XE - XB, XB - XS0, BG/2)
add('G6', 'Distancias a borde del agujero Ø22 (grapa, suplemento, asiento)', 'D-87: 1,5·d (Shigley §8-12); control CIRSOC 301-2018 t.J.3.4 (láser): 26',
    f'mín({XE:g} − {XB:g}, {XB:g} − {XS0:g}, {BG:g}/2) = {fx(e6)} ≥ 1,5·20 = 30 (CIRSOC: 26, uso {fx(26/e6, 2)})', 30/e6,
    que='El agujero del bulón de la grapa debe quedar lejos de los bordes para que la chapa no se desgarre.',
    pasos=[paso('Distancia mínima al borde', 'Al canto exterior (%s − 68), al canto del suplemento (68 − %s) y a los lados de la grapa (64/2).' % (L(XE, 0), L(XS0, 1)),
           r'e &= \min(%s;\ %s;\ 32) = %s' % (L(XE - XB, 0), L(XB - XS0, 1), BX(e6, 1, mm)), ref='Geometría')])
# Largo del bulón: ISO 5049-1 y CIRSOC 301 no lo fijan; CIRSOC 305 Comentarios (glosario): el extremo al menos al ras de la tuerca.
# Shigley t.8-7: L > l + H; §8-3: lo ideal es que sobresalgan 1 o 2 roscas (p = 2,5). Tuerca ISO 4775 H = 18, arandelas 4 (STEP UCP 11/12).
H_N, P_R = 18.0, 2.5
lmin = grip + H_N
L_B = next(l for l in range(40, 160, 5) if l - lmin >= P_R)   # menor largo comercial con al menos 1 rosca afuera
SOB = L_B - lmin
GRIP_F = 12.7 + 7.0 + 2*4                              # fijo: chapa vertical ½″ + alma UPN 140 + 2 arandelas
L_F = 50
SOB_F = L_F - GRIP_F - H_N
assert P_R <= SOB_F <= 2*P_R, SOB_F
masa = 7.85e-6*((W_AS - 94)*200*TAS + (XE - XG0)*BG*TG + (XE - XS0)*B*TS)
geo = dict(luz_real=LUZ, t_ala_nariz=t_ala(XG0), t_ala_punta=T1, asiento=(-50, XE), ancho_asiento=W_AS, largo=B, ancho_grapa=BG, suplemento=(XS0, XE, TS), grapa=(XG0, XE, TG), bulon_x=XB, grip=grip, l_min=lmin, l=L_B,
           phi=PHI, rosca_en_apriete=round(grip - (L_B - 46), 2), sobresale=round(SOB, 2), grip_fijo=GRIP_F, l_fijo=L_F, sobresale_fijo=round(SOB_F, 2), kg_extra_apoyo=round(masa - 7.85e-6*m.pi*(42**2 - 11**2)*6.35, 2))   # sale la arandela Ø84×6,35 (D-85)
json.dump(dict(checks=C, geo=geo, Fup=Fup, Ft=Ft, n_comb=len(COMB), g3x=dict(nu=nu[w3[3]], V=V3*nu[w3[3]], T=Tq3*nu[w3[3]], up=w3[4], N=w3[4]*(XE - XG0)/(XE - XB))), open(H / 'grapa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for c in C:
    print(f"{c['id']} {c['U']:.3f}  {c['titulo']} | {c['comb']}")
print('comb', len(COMB), 'apriete', grip, 'l_min', round(lmin, 1), f'-> M20×{L_B} HV; φ', round(PHI, 3), '| kg extra por apoyo', geo['kg_extra_apoyo'])

# ------------------------------------------------------------------ figura del deslizante (formato plano)
import importlib.util
spec = importlib.util.spec_from_file_location('dcl', H / 'dcl.py'); dcl = importlib.util.module_from_spec(spec); spec.loader.exec_module(dcl)
P, cota, ref, flecha = dcl.P, dcl.cota, dcl.ref, dcl.flecha
XI = -24.5
def base(o, dx, ancho):
    X = lambda x: x + dx
    o.append(f'\\draw[perfil] {P(X(-40),-30)} rectangle {P(X(40),0)};')
    o.append(f'\\draw[sg/fina,decorate,decoration={{zigzag,amplitude=1.2pt,segment length=6pt}}] {P(X(-46),-30)}--{P(X(46),-30)};')
    o.append(f'\\draw[chapa corte] {P(X(-50),0)} rectangle {P(X(ancho),T)};')
    o.append(f'\\draw[chapa corte inv] {P(X(XI-TCV),T)} rectangle {P(X(XI),T+80)};')
    o.append(f'\\draw[chapa corte fina] {P(X(-9.5),T)} rectangle {P(X(10.5),T+T6)};')
    yb = T + T6
    ti = t_ala(XI + 7)                                                    # UPN 140 con la pendiente 8 % de la cara interior de las alas
    o.append(f'\\draw[sg/oculta] {P(X(XI),yb)}--{P(X(XI+60),yb)}--{P(X(XI+60),yb+T1)}--{P(X(XI+7),yb+ti)}--{P(X(XI+7),yb+140-ti)}'
             f'--{P(X(XI+60),yb+140-T1)}--{P(X(XI+60),yb+140)}--{P(X(XI),yb+140)}--cycle;')
    return X
o = []
T = TAS
X = base(o, 230, 95)                                                     # PROPUESTA
o.append(f'\\draw[chapa corte] {P(X(XS0),T)} rectangle {P(X(XE),T+TS)};')
o.append(f'\\draw[chapa corte inv] {P(X(XG0),T+TS)} rectangle {P(X(XE),T+TS+TG)};')
yt = T + TS + TG
o.append(f'\\draw[bulon v] {P(X(XB-10),-30)} rectangle {P(X(XB+10),yt+13)};')
o.append(f'\\draw[hex] {P(X(XB-16),yt)} rectangle {P(X(XB+16),yt+13)}; \\draw[hex] {P(X(XB-16),-16)} rectangle {P(X(XB+16),0)};')
for xx in ():
    o.append(f'\\draw[soldadura] {P(X(xx),T)}--{P(X(xx+(5 if xx == XS0 else -5)),T)}--{P(X(xx),T+5)}--cycle;' if xx == XS0 else
             f'\\draw[soldadura] {P(X(xx),T)}--{P(X(xx+5),T)}--{P(X(xx),T+5)}--cycle;')
o.append(f'\\node[font=\\small\\bfseries,anchor=south] at {P(X(25),175)} {{Deslizante: grapa abulonada}};')
o.append(ref((X(60) - 230 + 230, yt - 4), (X(150), yt + 40), f'grapa ½″ láser ({BG:g} a lo largo), soldada al suplemento', 'west'))
o.append(ref((X(85), T + 10), (X(150), T + 15), f'suplemento ¾″ láser ({B:g}): 2 filetes 8 laterales con la grapa', 'west'))
o.append(ref((X(XB + 10), -8), (X(150), -20), 'M20 HV 10.9 pretensado, mismo juego que los fijos', 'west'))
o.append(flecha((X(5), T + T6 + 11), (X(5), T + T6 + 30), '', 'north')); o.append(f'\\node[rotulo,anchor=south,text=sgFuerza] at {P(X(5),T+T6+31)} {{$F_{{up}}$}};')
o.append(flecha((X(-10), T + T6 + 5), (X(35), T + T6 + 5), '$F_t$ (retroceso)', 'east'))
o.append(cota((X(-50), 0), (X(XE), 0), -2.6, f'{W_AS:g}'))
o.append(cota((X(XB), yt), (X(XE), yt), 1.1, f'{XE - XB:g}'))
o.append(cota((X(XG0), yt), (X(XS0), yt), 1.1, '17,5'))
o.append(ref((X(XG0 + 4), T + T6 + t_ala(XG0 + 4) + 1), (X(-60), yt + 30), f'luz {fx(LUZ)} sobre el ala inclinada (8 \\%)', 'east'))
DOC = (r"""\documentclass[tikz,border=3mm]{standalone}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{amsmath,newunicodechar}
\newunicodechar{″}{\ensuremath{^{\prime\prime}}}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{½}{\ensuremath{\tfrac12}}\newunicodechar{¼}{\ensuremath{\tfrac14}}\newunicodechar{⅜}{\ensuremath{\tfrac38}}
\usepackage{shigley-tikz}
\begin{document}
""" + dcl.fig('\n'.join(o), 0.05) + r"\end{document}" + '\n')
(H / 'grapa-union-cinta-puente.tex').write_text(DOC, encoding='utf-8')
r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'grapa-union-cinta-puente.tex'], cwd=H, capture_output=True, text=True)
if r.returncode:
    print(r.stdout[-2000:]); raise SystemExit(1)
subprocess.run(['pdftocairo', '-svg', 'grapa-union-cinta-puente.pdf', 'fig/grapa.svg'], cwd=H, check=True)
print('OK figura')

# ------------------------------------------------------------------ DCL de la grapa (palanca) y planos de pieza de la opción B
g = []
g.append(f'\\draw[chapa corte inv] {P(XG0,0)} rectangle {P(XE,TG)};')
g.append(f'\\draw[sg/fina] {P(XB-11,0)}--{P(XB-11,TG)} {P(XB+11,0)}--{P(XB+11,TG)};')
g.append(f'\\draw[eje gris] {P(XB,-30)}--{P(XB,TG+30)};')
g.append(flecha((XG0 + 2, -32), (XG0 + 2, -1), '$F_{up}$', 'north'))
g.append(flecha((XB, TG + 30), (XB, TG + 1), '$N$ (bulón)', 'south', 'reaccion'))
g.append(flecha((XE - 2, -32), (XE - 2, -1), '$R$ (borde del suplemento)', 'north', 'reaccion'))
g.append(cota((XG0, TG), (XB, TG), 2.4, f'{XB - XG0:g}'))
g.append(cota((XB, TG), (XE, TG), 2.4, f'{XE - XB:g}'))
g.append(cota((XG0, TG), (XE, TG), 4.2, f'{XE - XG0:g}'))
g.append(f'\\node[rotulo,anchor=west] at {P(XE+12,TG/2)} {{$N = F_{{up}}\\,\\dfrac{{{XE - XG0:g}}}{{{XE - XB:g}}}$,\\quad $R = N - F_{{up}}$}};')
DCLG = dcl.fig('\n'.join(g), 0.09)
spec2 = importlib.util.spec_from_file_location('piezas', H.parent / 'rev-4' / 'detalles' / 'piezas.py')
pz = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(pz)
PB = [dict(cod='P1B', nombre='Asiento ampliado del deslizante', L=200, A=W_AS, t=TAS, mat=f'F-24, chapa {PULG[TAS]}', origen='chapa láser', cant='20',
           agujeros=[(100, 50 + XB, 22)], nota='Va en los 20 deslizantes (los 2 fijos llevan el asiento de 100). El agujero queda a ' + f'{XB:g} del eje del poste y a {XE - XB:g} del borde exterior.'),
      dict(cod='P9', nombre='Grapa', L=BG, A=XE - XG0, t=12.7, mat='F-24, chapa ½″', origen='chapa láser', cant='20',
           agujeros=[(BG/2, XB - XG0, 22)], nota='Ancho 64 (8 por lado menos que el suplemento, para el rincón de los filetes). Pasa 15,5 sobre el ala inferior de la UPN con 3,9 de luz (ala inclinada 8 \\%). Va SOLDADA al suplemento P10: 2 filetes de 8 laterales, de ' + f'{XE - XS0:g}.'),
      dict(cod='P2B', nombre='Chapa vertical del deslizante', L=200, A=80, t=TCV, mat=f'F-24, chapa {PULG[TCV]}', origen='chapa láser', cant='20',
           nota='Lisa, sin agujeros ni colisa: solo toma el empuje del alma por contacto. Cara interior contra el alma de la UPN.'),
      dict(cod='P10', nombre='Suplemento (opción B)', L=B, A=XE - XS0, t=19.05, mat='F-24, chapa ¾″', origen='chapa láser', cant='20',
           agujeros=[(B/2, XB - XS0, 22)], nota='Una pieza, SOLDADA a la grapa P9 (2 filetes de 8 laterales) antes del montaje; el conjunto entra de costado y lo aprieta el bulón HV contra el asiento. Cara inferior sin pintura ($\\mu$ = 0,30). El canto interior queda a 2 de la punta del ala de la UPN.')]
_com = {P['cod']: dict(P) for P in pz.PIEZAS}
for c in ('P5', 'P6', 'P7'): PB.append(_com[c])                 # piezas comunes que lleva cada deslizante B (sin cambios)
PB.insert(0, PB.pop(0))
PARES = [PB[i:i+2] for i in range(0, len(PB), 2)]
DOCB = (r"""\documentclass[10pt]{article}
\usepackage[a4paper,landscape,margin=1.2cm]{geometry}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage[spanish]{babel}
\usepackage{amsmath,newunicodechar}\newunicodechar{″}{\ensuremath{^{\prime\prime}}}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{Ø}{\O}\newunicodechar{½}{\ensuremath{\tfrac12}}\newunicodechar{¼}{\ensuremath{\tfrac14}}\newunicodechar{⅜}{\ensuremath{\tfrac38}}
\usepackage{shigley-tikz}\pagestyle{empty}
\usepackage[active,tightpage]{preview}\setlength\PreviewBorder{8pt}
\begin{document}
\begin{preview}\begin{minipage}{26cm}\noindent\textbf{Opción B · grapa abulonada: DCL de la grapa}\par\medskip
""" + DCLG + r"""
\end{minipage}\end{preview}
""" + '\n'.join('\\begin{preview}\\begin{minipage}{26cm}\\noindent' + '\\hfill'.join(pz.bloque(Q) for Q in par) + '\\end{minipage}\\end{preview}' for par in PARES) + r"""
\end{document}
""")
(H / 'grapa-piezas.tex').write_text(DOCB, encoding='utf-8')
r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'grapa-piezas.tex'], cwd=H, capture_output=True, text=True)
if r.returncode:
    print(r.stdout[-2000:]); raise SystemExit(1)
npag = int([l for l in subprocess.run(['pdfinfo', 'grapa-piezas.pdf'], cwd=H, capture_output=True, text=True).stdout.splitlines() if l.startswith('Pages')][0].split()[-1])
import glob, os
for old in glob.glob(str(H / 'fig' / 'grapa-piezas*.svg')): os.remove(old)
for i, n in [(1, 'grapa-dcl')] + [(k, f'grapa-piezas-{k-1}') for k in range(2, npag + 1)]:
    subprocess.run(['pdftocairo', '-svg', '-f', str(i), '-l', str(i), 'grapa-piezas.pdf', f'fig/{n}.svg'], cwd=H, check=True)
print('OK piezas B')

# ------------------------------------------------------------------ gráficos de la opción B, con el estilo de figuras.py (memoria)
spec3 = importlib.util.spec_from_file_location('figuras', H / 'figuras.py'); fg = importlib.util.module_from_spec(spec3); spec3.loader.exec_module(fg)
plt = fg.plt
fig, ax = plt.subplots(figsize=(6.6, 4.3))
k = _np.array(fg.CV['kappa'])
ax.plot(k, fg.CV['C_t_K3'], color=fg.AZ, lw=1.8, label='K3 · tracción (t.21, clase C, Fe 360)')
ax.plot(k, fg.CV['C_t_K4'], color=fg.RO, lw=1.8, label='K4 · tracción')
ax.plot(k, fg.CV['C_c_K4'], color=fg.RO, lw=1.4, ls='--', label='K4 · compresión')
ax.axhline(160, color=fg.GR, ls=':', lw=0.9); ax.text(-0.98, 163, 'tope Fe 360 = 160', color=fg.GR, fontsize=7.5)
ax.axvline(0, color=fg.GR, ls=':', lw=0.9)
ax.plot(0.0, sm8, 'o', mfc='none', mec=fg.NA, mew=1.5, ms=7, label=f'G8 chapa vertical (solo empuje): σ = {fg.dec(sm8)}, σD = {fg.dec(sD8)}')
ax.plot([0, 0], [sm8, sD8], color=fg.NA, lw=0.8, ls=':')
for i, mk, col, lab in (('F5bC', 's', fg.VE, 'F5 filete chapa–asiento (cota de la A)'), ('F10bC', '^', fg.AZ, 'F10 asiento (cota de la A)')):
    f = fg.FAT[i]; det = 'K3' if i.startswith('F10') else 'K4'
    sd = float(_np.interp(f['k'], k, fg.CV[f'C_t_{det}']))
    ax.plot(f['k'], abs(f['hi']), mk, mfc='none', mec=col, mew=1.5, ms=7, label=f'{lab}: σ = {fg.dec(abs(f["hi"]))}, σD = {fg.dec(sd)}')
    ax.plot([f['k'], f['k']], [abs(f['hi']), sd], color=col, lw=0.8, ls=':')
ax.set_xlim(-1, 1); ax.set_ylim(0, 175)
ax.set_xlabel('κ = σmín / σmáx'); ax.set_ylabel('σD admisible y σmáx de servicio (MPa)')
ax.set_title('Opción B · ISO 5049-1 t.21 (clase C): σD y los puntos verificados'); fg.grilla(ax)
ax.legend(loc='upper left', frameon=True, ncol=1)
fig.savefig(H / 'fig' / 'grapa_t21.pdf'); plt.close(fig)
cs = sorted(C, key=lambda c: -c['U'])
fig, ax = plt.subplots(figsize=(6.6, 3.6))
ax.barh(range(len(cs)), [c['U'] for c in cs], color=[fg.RO if c['U'] > 0.9 else fg.AZ for c in cs], alpha=0.85)
ax.set_yticks(range(len(cs)), [f"{c['id']} · {c['titulo'].split(':')[0].split(' (')[0]}" for c in cs]); ax.invert_yaxis()
ax.axvline(1, color=fg.GR, ls=':', lw=1); ax.set_xlim(0, 1.1); ax.set_xlabel('Uso ISO 5049-1 (esfuerzo / resistencia, o σ/σD en fatiga)')
ax.set_title('Opción B · usos de las verificaciones de la grapa'); fg.grilla(ax)
fig.savefig(H / 'fig' / 'grapa_usos.pdf'); plt.close(fig)
for n in ('grapa_t21', 'grapa_usos'):
    subprocess.run(['pdftocairo', '-svg', f'fig/{n}.pdf', f'fig/{n}.svg'], cwd=H, check=True)
print('OK gráficos B')
