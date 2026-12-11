"""Deslizante simplificado (propuesta, Fede 11/12): grapa abulonada en lugar del bulón por el alma de la UPN.
Uso: python grapa.py -> grapa.json (verificaciones), grapa-union-cinta-puente.pdf (HOY / PROPUESTA, formato plano) y fig/grapa.svg.

Geometría (mm; x a lo largo del TS desde el eje del poste, positivo hacia la punta del ala de la UPN; y desde la cara superior
del poste; z a lo largo de la cinta):
  asiento ½″ ampliado (v3: 139, de x = −47 a +92; Fede autorizó hasta 142).
  UPN 140: alma de −24,5 a −17,5; ala inferior de −24,5 a +35,5, apoyada en el calce (6,35) sobre el asiento.
  v2 (Fede 11/12: piezas del tubo 120×120×6,35, cara plana ≤ 81,9): suplemento de 3 chapas de 6,35 (19,05) de x = 37,5 a 95 y
  150 a lo largo, soldadas entre sí y al asiento; grapa 6,35 de x = 20 a 95 (75 ≤ 81,9) y 150 a lo largo; pasa 17,5 sobre el ala
  con 2,7 de luz. Las 4 piezas salen de las caras del tubo (sin corte láser); el asiento sigue siendo chapa ½″ (142).
  bulón: M20 HV 10.9 pretensado (EN 14399-4, mismo juego que los fijos) en x = 68, vertical: grapa + suplemento + asiento.
Cargas (RISA, ×ν, calc.py): levantamiento F_up = 2,56 kN; retroceso F_t = 2,99 kN (V19_Roz; 2,97 en V2).
Método (D-83): tensión con Shigley/CIRSOC donde la ISO no da fórmula; verificación con la ISO 5049-1 (§5.3, §6.1 t.10,
§6.3.2, §7 t.24). Rp0,2 = 235 (F-24, D-78)."""
import json, math as m, subprocess
from pathlib import Path
H = Path(__file__).resolve().parent
D = json.loads((H / 'checks_v5_roz.json').read_text(encoding='utf-8'))
Fup = D['Fup']                                   # N, ×ν
Ft = max(D['Ft']['desl'], json.loads((H / 'checks_v5.json').read_text(encoding='utf-8'))['Ft']['desl'])
s_lim = 235.0
w_lim = min(113*1.5, 127*1.33, 141*1.2)          # ISO t.10 filete, ×ν
tDw_m1 = 56.0                                    # ISO t.24, clase C, κ = −1 (como F3)
Na = 0.12*900*245/(1.5*0.40)/1e3*1e3             # ISO §6.3.2 (igual que S15): 44,1 kN

T, T6 = 12.7, 6.35
# v4 (Fede 11/12: sin soldar placas de 6,35; puede no salir del tubo): grapa ½″ y suplemento de UNA pieza de ¾″ (19,05), las dos
# láser, SIN SOLDAR: el bulón HV pretensado aprieta grapa + suplemento + asiento y el retroceso pasa por rozamiento (ISO §6.3.1).
# v5 (Fede 11/12: soldar suplemento y grapa para que no giren uno respecto del otro): suplemento más angosto (BS = 70) para
# que entren 2 filetes laterales de 5 contra la cara inferior de la grapa (80), de x = 40 a 93 (lejos de la punta del ala).
# Ala de la UPN con pendiente 8 % (IRAM-IAS U 500-509-2, UPN 140: t1 = 7,6 en la punta, t2 = 12,4, r2 = 5; tf = 10 a mitad del ala).
TG, TS = 12.7, 19.05
# v6 (STEP «UCP - Movil» de Fede, 11/12 17:26): grapa 75 × 64 (a lo largo de la cinta) de x = 17 a 92, suplemento 80 a lo largo,
# asiento de −50 a +92 (142), bulón en x = 65. El suplemento del STEP arrancaba en 34,5 y pisaba 1 mm la punta del ala (35,5 con el
# alma contra la chapa): se corre a 37,5 (54,5 de ancho). La grapa es más angosta que el suplemento: W10 son 2 filetes 5 sobre la
# cara superior del suplemento contra los cantos de la grapa, en todo el largo del suplemento.
BS, WF = 80.0, 5.0                                        # ancho del suplemento (a lo largo de la cinta) y filete W10
T1, PEND, XTIP = 7.6, 0.08, 35.5                         # espesor del ala en la punta, pendiente, x de la punta del ala
# v7 (STEP «UCP - Movil» final de Fede, 11/12 17:31): todo corrido 3 hacia afuera: grapa de 20 a 95, suplemento de 37,5 a 95,
# asiento de −50 a +95 (145), bulón en 68 (4,5 de luz de la arandela de la tuerca al pie de W6).
# v8 (Fede 11/12 18:04: todo a 1,5 D, Shigley §8-12 «al menos 1½ diámetros desde el borde»): borde exterior de 95 a 98 en
# asiento, grapa y suplemento (30 del agujero). ISO 5049-1 no fija distancia; CIRSOC t.J.3.4 pide 26.
XG0, XS0, XE, XB, B = 20.0, 37.5, 98.0, 68.0, 64.0     # B: ancho de la grapa a lo largo de la cinta
LW = XE - XS0
X_AS0 = -50.0
W_AS = XE - X_AS0
F_p = 0.7*900*245                                      # pretensado ISO §6.3 (0,7·R_p0,2·A_s), 10.9
MU, NU_T = 0.30, 1.4                                   # ISO t.12 (superficies limpias, como los fijos) y t.13 caso I
C = []
def add(i, tit, ref, eq, U, nota=''):
    C.append(dict(id=i, titulo=tit, ref=ref, eq=eq, U=round(U, 4), nota=nota))

# G1 nariz de la grapa (voladizo desde el borde del suplemento; carga en la punta: cota)
a1 = XS0 - XG0
s1 = Fup*a1/(B*TG**2/6)
add('G1', 'Grapa ½″: flexión de la nariz por el levantamiento', 'ISO 5049-1 §5.3 · Shigley t.A-9',
    f'σ = F_up·{a1:.1f}/({B:g}·12,7²/6) = {s1:.1f} MPa ≤ 235', s1/s_lim, 'Carga en la punta de la nariz (cota).')
# G1b grapa en la sección del agujero (palanca: nariz en 20, bulón en 66, apoyo en 92)
M1b = Fup*(XB - XG0); s1b = M1b/((B - 22)*TG**2/6)
add('G1b', 'Grapa ½″: flexión en la sección del agujero (palanca)', 'ISO 5049-1 §5.3 · Shigley t.A-9',
    f'M = F_up·({XB:g} − {XG0:g}) = {M1b/1e6:.3f} kN·m; σ = M/(({B:g} − 22)·12,7²/6) = {s1b:.1f} MPa ≤ 235', s1b/s_lim, 'Sección neta descontando el agujero Ø22.')
# G2/G3 al pie de la letra (ISO 5049-1 §6.3.1, §6.3.2, t.12, t.13, t.15; leídas 11/12): N_a y T_a ya llevan ν_a y ν_T, así que se
# comparan con los esfuerzos SIN ν de cada combinación (D-66): F/ν del caso de la combinación. Una sola combinación por verificación:
# F_up y F_t del mismo LC y del mismo poste (interfaz de RISA, V19_V2 y V19_Roz, deslizantes).
import gzip
NU = lambda lc: 1.5 if lc <= 17 else (1.33 if lc <= 53 else 1.2)          # LC 8–17 caso I, 18–53 caso II, 54–68 caso III
NUT = lambda lc: 1.4 if lc <= 17 else (1.25 if lc <= 53 else 1.1)         # t.13
lg = TG + TS + T + 2*4; PHI = 0.36 + (0.33 - 0.36)*(lg/20 - 2.5)/0.5         # t.15 interpolada: l_g/d = 2,62 → 0,353
Na_c = lambda lc: 0.12*900*245/(NU(lc)*PHI)                                   # N
lev = (XE - XG0)/(XE - XB)                                                    # palanca con apoyo en el borde exterior del suplemento
best2 = best3 = (0, None)
for suf in ('', '_roz'):
    IF = json.load(gzip.open(H.parent / 'rev-4' / f'iface_v2{suf}.json.gz', 'rt'))
    for run, posts in IF.items():
        for pst, lcs in posts.items():
            if pst in ('M306', 'M308'): continue
            for lc in range(8, 69):
                v = lcs.get(str(lc))
                if not v: continue
                fu, ft = max(-v[1], 0.0)*1e3/NU(lc), abs(v[2])*1e3/NU(lc)    # sin ν
                N = fu*lev; Ta = (F_p - Na_c(lc))*MU*1/NUT(lc)
                u2, u3 = N/Na_c(lc), ft/Ta
                if u2 > best2[0]: best2 = (u2, (run, pst, lc, fu, N))
                if u3 > best3[0]: best3 = (u3, (run, pst, lc, ft, Ta))
u2, (r2, p2, l2, fu2, N2s) = best2; u3, (r3, p3, l3, ft3, Ta3) = best3
N2 = Fup*lev                                                                  # ×ν, para G4 (cota)
add('G2', 'Bulón M20 10.9 pretensado: tracción exterior (palanca)', 'ISO 5049-1 §6.3.2, t.15',
    f'N = F_up·({XE:g} − {XG0:g})/({XE:g} − {XB:g}) = {fu2/1e3:.2f}·{lev:.2f} = {N2s/1e3:.2f} kN (sin ν) ≤ N_a = 0,12·900·245/(ν_a·φ) = {Na_c(l2)/1e3:.1f} kN (ν_a = {NU(l2)}, φ = {PHI:.3f}, l_g/d = {lg/20:.2f})',
    u2, f'Combinación que gobierna: {r2}, {p2}, LC {l2}. Palanca con apoyo en el borde exterior del suplemento (cota). '
        f'Control Shigley §8-9 (t.8-11: S_p = 830 MPa en 10.9; C = 1 y C = 0 como cotas): n_p = S_p·A_t/(C·P + F_i) = {830*245/(N2s + F_p):.2f}, '
        f'n_L = (S_p·A_t − F_i)/(C·P) = {(830*245 - F_p)/N2s:.1f}, n_0 = F_i/(P(1 − C)) = {F_p/N2s:.0f} (ec. 8-28, 8-29 y separación).')
add('G3', 'Suplemento ¾″ apretado por el bulón: retroceso por rozamiento', 'ISO 5049-1 §6.3.1, §6.3.2, t.12, t.13',
    f'T = F_t = {ft3/1e3:.2f} kN (sin ν) ≤ T_a = (F − N_a)·μ·n/ν_T = ({F_p/1e3:.1f} − {Na_c(l3)/1e3:.1f})·0,30·1/{NUT(l3)} = {Ta3/1e3:.1f} kN',
    u3, f'Al pie de la letra: se descuenta N_a (no la N real). Combinación que gobierna: {r3}, {p3}, LC {l3}. Un plano de rozamiento (suplemento–asiento); caras sin pintura (S-U22).')
# G9 contacto de la punta del ala contra el canto del suplemento: la punta del ala tiene t1 = 7,6 con el redondeo r2 = 5 arriba;
# cara plana de contacto t1 − r2 = 2,6 (cota) sobre el ancho del suplemento BS.
hc = T1 - 5.0
s9 = Ft/(hc*BS)
add('G9', 'Contacto punta del ala de la UPN – canto del suplemento', 'ISO 5049-1 §5.3 · IRAM-IAS U 500-509-2 (UPN 140)',
    f'σ = F_t/((7,6 − 5)·{BS:g}) = {s9:.1f} MPa ≤ 235', s9/s_lim, 'Punta del ala: t1 = 7,6 con redondeo r2 = 5; se toma solo la cara plana de 2,6 (cota). UPN de F-24 (S-U06, Fede 11/12).')
# G10 filetes grapa–suplemento (2 × 5, largo 53): no están en el camino de carga (todo pasa apretado por el bulón); cota: que
# tomen solos el retroceso F_t como corte longitudinal.
aw = 0.707*WF; t10 = Ft/(2*aw*LW)
add('G10', f'Filetes grapa–suplemento W10 (2 × 5 × {LW:g}): retroceso completo (cota)'.replace('.', ','), 'ISO 5049-1 §6.1, t.10 (filete, calidad normal)',
    f'τ = F_t/(2·0,707·5·{LW:g}) = {t10:.1f} MPa ≤ 169,5', t10/169.5, 'Solo para que grapa y suplemento no giren entre sí; la carga va por el apriete del bulón.')
# Luz real de la nariz sobre el ala: con la pendiente, el ala bajo la arista interior de la nariz (x = 20) es más fina que tf = 10.
e_nariz = T1 + PEND*(XTIP - XG0)
luz_nom, luz_real = TS - T6 - 10.0, TS - T6 - e_nariz
# G4 asiento ampliado: voladizo desde la cara del poste hasta el bulón
M4 = N2*(XB - 40.0); s4 = M4/(200*T**2/6)
add('G4', f'Asiento ½″ ampliado ({W_AS:g}): voladizo cara del poste – bulón', 'ISO 5049-1 §5.3',
    f'M = N·({XB:g} − 40) = {M4/1e6:.3f} kN·m (cota); σ = M/(200·12,7²/6) = {s4:.1f} MPa ≤ 235', s4/s_lim)
# G7/G8 chapa vertical del deslizante con la opción B: solo el empuje por contacto (e_c = 43,2); el retroceso va al suplemento.
import numpy as _np
CV = json.loads((H.parent / 'rev-4' / 'curvas_iso5049_t20_t21.json').read_text(encoding='utf-8'))
FAT = json.loads((H / 'checks_v5.json').read_text(encoding='utf-8'))['FAT']['F6bC']
s7 = Ft*43.175/(200*T**2/6)
add('G7', 'Chapa vertical ½″ (sin colisa): flexión por el empuje', 'ISO 5049-1 §5.3',
    f'σ = F_t·43,2/(200·12,7²/6) = {s7:.1f} MPa ≤ 235', s7/s_lim, 'Con la opción B la chapa solo recibe el empuje por contacto (S-U11); el retroceso no pasa por ella.')
sm8 = max(abs(FAT['lo']), abs(FAT['hi'])*43.175/50.0); sD8 = float(_np.interp(0.0, CV['kappa'], CV['C_t_K4']))
add('G8', 'Fatiga: pie de los filetes de la chapa vertical (452, K4), solo empuje', 'ISO 5049-1 §7, t.18 (452, K4), t.21',
    f'σ_max = {sm8:.1f}; σ_min = 0 (sin retroceso); κ = 0; σ_D = {sD8:.1f}', sm8/sD8, 'Mayor de: el empuje de calc.py (F6bC, brazo e_c) y la fuerza del retroceso de la A llevada al brazo del empuje (43,2/50), porque el sentido del empuje es desconocido; caso I ÷ 1,5.')
# G11 aplastamiento/desgarro en el agujero (CIRSOC 301-2018 J.3.10, ec. J.3.6a, φ = 0,75; leída 11/12): se verifica también en
# deslizamiento crítico. F_t ×ν (mayorada) contra la parte más débil: chapa ½″ con L_c = 27 − 11 = 16 al borde exterior.
Fu = 370.0                                              # F-24 (IRAM-IAS U 500-503 t.1, D-78)
Lc = (XE - XB) - 11.0
Rn11 = min(1.2*Lc/10*TG/10*Fu*0.1, 2.4*2.0*TG/10*Fu*0.1)*1e3   # N
add('G11', 'Aplastamiento y desgarro en el agujero (chapa ½″, borde exterior)', 'CIRSOC 301-2018 J.3.10, ec. J.3.6a (control)',
    f'φR_n = 0,75·mín(1,2·{Lc/10:.2f}·1,27·370·0,1; 2,4·2·1,27·370·0,1) = {0.75*Rn11/1e3:.1f} kN ≥ F_t = {Ft/1e3:.2f} kN', Ft/(0.75*Rn11),
    'Como si la unión deslizara (estado límite último). L_c al borde exterior (27) menos medio agujero.')
# G12 punzonado de la grapa bajo la arandela (Shigley: corte en el cilindro de diámetro de la arandela)
s12 = N2/(m.pi*37*TG)
add('G12', 'Punzonado de la grapa ½″ bajo la arandela (Ø37)', 'ISO 5049-1 §5.3 · Shigley',
    f'τ = N/(π·37·12,7) = {s12:.1f} MPa ≤ 235/√3 = 135,7', s12/(235/m.sqrt(3)), 'N de la palanca ×ν (cota).')
# G13 flexión local del ala inferior de la UPN cargada por la nariz (levantamiento): voladizo desde el pie del radio r1 (−7,5)
e13 = T1 + PEND*(XTIP + 7.5); a13 = XG0 + 7.5; s13 = Fup*a13/(B*e13**2/6)
add('G13', 'Ala inferior de la UPN: flexión local por la nariz de la grapa', 'ISO 5049-1 §5.3 · IRAM-IAS U 500-509-2',
    f'σ = F_up·{a13:.1f}/(64·{e13:.1f}²/6) = {s13:.1f} MPa ≤ 235', s13/s_lim, 'Voladizo desde el pie del radio alma–ala (x = −7,5) hasta la arista de la nariz (x = 20), ancho de la grapa; UPN de F-24 (S-U06, Fede 11/12).')
# Barrido de rosca: ISO 5049-1 §6.3.1 (leída 11/12) solo pide considerarlo en el caso excepcional σ_F = 0,8·R_p0,2; acá caso normal
# 0,7·R_p0,2, con tuerca de la misma familia (ISO 7412 + ISO 4775 + ISO 7416, lista de CIRSOC 301 J.3).
# G6 bordes del agujero (D-84: corte láser, t.J.3.4: 26)
e6 = min(XE - XB, XB - XS0, B/2)
add('G6', 'Distancias a borde del agujero Ø22 (grapa, suplemento, asiento)', 'ISO 5049-1: sin requisito · CIRSOC 301-2018 t.J.3.4 (26, láser) · Shigley §8-12 (1,5 d = 30, criterio adoptado)',
    f'mín({XE:g} − {XB:g}, {XB:g} − 37,5, {B:g}/2) = {e6:.1f} ≥ 1,5·20 = 30 (CIRSOC: 26)', 30/e6, 'Criterio del responsable (11/12): 1,5 d en todos los bordes.')
# Largo del bulón: ISO 7412 M20×75 + tuerca ISO 4775 (m = 18) + 2 arandelas ISO 7416 (4), como en el STEP 11/12: sobresale 4,55
grip = TG + TS + T + 2*4
lmin = grip + 18                                       # Shigley t.8-7: L > l + H
L_B = 75                                               # Shigley t.8-7: L > l + H = 52,45 + 18 = 70,45; §8-3: ideal 1–2 roscas afuera (2,5–5) → 75 (4,55)
masa = 7.85e-6*((W_AS - 94)*200*T + (XE - XG0)*B*TG + (XE - XS0)*BS*TS)      # kg agregados por apoyo frente a A (sin la arandela-placa)
geo = dict(asiento=(X_AS0, XE), ancho_asiento=W_AS, largo=B, suplemento=(XS0, XE, TS), grapa=(XG0, XE, TG), bulon_x=XB, grip=grip, l_min=lmin, l=L_B,
           sobresale=round(L_B - grip - 18, 2), luz_nariz_nominal=round(luz_nom, 2), luz_nariz_real=round(luz_real, 2), ancho_suplemento=BS, kg_extra_apoyo=round(masa - 7.85e-6*80*40*6.35, 2))
NUV = {'Fup': 1.2, 'Ft': 1.33}                         # ν del caso que da la envolvente ×ν: F_up caso III (LC 55), F_t caso II (LC 34)
for _c in C:
    k = _c['id']
    if k in ('G2', 'G3'): _c['FS'] = round(1/_c['U'], 2)                     # ya sin ν: FS = ν·(1/U) se informa como 1/U·ν_a en la nota
    elif k in ('G6',): _c['FS'] = None
    elif k in ('G8',): _c['FS'] = round(1/_c['U'], 2)
    else:
        nu = NUV['Ft'] if k in ('G7', 'G9', 'G10', 'G11') else NUV['Fup']
        _c['FS'] = round(nu/_c['U'], 2)                                       # resistencia / esfuerzo sin ν
    if k in ('G1', 'G1b', 'G4', 'G7', 'G13'):                                 # CIRSOC 301 F.11.1: M_n = F_y·Z ≤ 1,5·M_y; φ = 0,9
        _c['U_cirsoc'] = round(_c['U']/(0.9*1.5), 4)
import re as _re
for _c in C: _c['eq'] = _re.sub(r'(?<=\d)\.(?=\d)', ',', _c['eq'])   # coma decimal (normas §2.5)
json.dump(dict(checks=C, geo=geo, Fup=Fup, Ft=Ft), open(H / 'grapa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for c in C:
    print(f"{c['id']} {c['U']:.2f}  {c['titulo']}")
print('apriete', grip, 'l_min', round(lmin, 1), f'-> M20×{L_B} ISO 7412; sobresale', geo['sobresale'], '| kg extra por apoyo', geo['kg_extra_apoyo'])

# ------------------------------------------------------------------ figura HOY / PROPUESTA (formato plano)
import importlib.util
spec = importlib.util.spec_from_file_location('dcl', H / 'dcl.py'); dcl = importlib.util.module_from_spec(spec); spec.loader.exec_module(dcl)
P, cota, ref, flecha = dcl.P, dcl.cota, dcl.ref, dcl.flecha
XI = -24.5
def base(o, dx, ancho, x0=-47):
    X = lambda x: x + dx
    o.append(f'\\draw[perfil] {P(X(-40),-30)} rectangle {P(X(40),0)};')
    o.append(f'\\draw[sg/fina,decorate,decoration={{zigzag,amplitude=1.2pt,segment length=6pt}}] {P(X(-46),-30)}--{P(X(46),-30)};')
    o.append(f'\\draw[chapa corte] {P(X(x0),0)} rectangle {P(X(ancho),T)};')
    o.append(f'\\draw[chapa corte inv] {P(X(XI-T),T)} rectangle {P(X(XI),T+80)};')
    o.append(f'\\draw[chapa corte fina] {P(X(-9.5),T)} rectangle {P(X(10.5),T+T6)};')
    yb = T + T6
    o.append(f'\\draw[sg/oculta] {P(X(XI),yb)}--{P(X(XI+60),yb)}--{P(X(XI+60),yb+7.6)}--{P(X(XI+7),yb+11.84)}--{P(X(XI+7),yb+128.16)}'
             f'--{P(X(XI+60),yb+132.4)}--{P(X(XI+60),yb+140)}--{P(X(XI),yb+140)}--cycle;')
    return X
o = []
X = base(o, 0, 47)                                                       # HOY
yb = T + 50
o.append(f'\\draw[bulon] {P(X(XI-T-6.35),yb-10)} rectangle {P(X(XI+7+3),yb+10)}; \\draw[hex] {P(X(XI-T-19.35),yb-15)} rectangle {P(X(XI-T-6.35),yb+15)};')
o.append(f'\\draw[hex] {P(X(XI+7+3),yb-15)} rectangle {P(X(XI+7+19),yb+15)}; \\draw[hex] {P(X(XI+7+19),yb-15)} rectangle {P(X(XI+7+35),yb+15)};')
o.append(f'\\node[font=\\small\\bfseries,anchor=south] at {P(X(0),175)} {{HOY: bulón por el alma}};')
o.append(ref((XI - T - 12, yb + 15), (-95, yb + 60), 'M20 sin pretensar en colisa, doble tuerca', 'east'))
o.append(cota((-47, 0), (47, 0), -2.6, '94'))
X = base(o, 230, XE, X_AS0)                                                    # PROPUESTA
o.append(f'\\draw[chapa corte] {P(X(XS0),T)} rectangle {P(X(XE),T+TS)};')
o.append(f'\\draw[chapa corte inv] {P(X(XG0),T+TS)} rectangle {P(X(XE),T+TS+TG)};')
yt = T + TS + TG
o.append(f'\\draw[bulon v] {P(X(XB-10),-30)} rectangle {P(X(XB+10),yt+13)};')
o.append(f'\\draw[hex] {P(X(XB-16),yt)} rectangle {P(X(XB+16),yt+13)}; \\draw[hex] {P(X(XB-16),-16)} rectangle {P(X(XB+16),0)};')
for xx in ():
    o.append(f'\\draw[soldadura] {P(X(xx),T)}--{P(X(xx+(5 if xx == XS0 else -5)),T)}--{P(X(xx),T+5)}--cycle;' if xx == XS0 else
             f'\\draw[soldadura] {P(X(xx),T)}--{P(X(xx+5),T)}--{P(X(xx),T+5)}--cycle;')
o.append(f'\\node[font=\\small\\bfseries,anchor=south] at {P(X(25),175)} {{PROPUESTA: grapa abulonada}};')
o.append(ref((X(60) - 230 + 230, yt - 4), (X(150), yt + 40), f'grapa ½″ láser ({B:g} a lo largo)', 'west'))
o.append(ref((X(85), T + 10), (X(150), T + 15), 'suplemento ¾″ láser (80 a lo largo), soldado a la grapa (W10)', 'west'))
o.append(ref((X(XB + 10), -8), (X(150), -20), 'M20×75 ISO 7412 10.9 pretensado, misma familia que los fijos', 'west'))
o.append(flecha((X(5), T + T6 + 11), (X(5), T + T6 + 30), '', 'north')); o.append(f'\\node[rotulo,anchor=south,text=sgFuerza] at {P(X(5),T+T6+31)} {{$F_{{up}}$}};')
o.append(flecha((X(-10), T + T6 + 5), (X(35), T + T6 + 5), '$F_t$ (retroceso)', 'east'))
o.append(cota((X(X_AS0), 0), (X(XE), 0), -2.6, f'{W_AS:g}'))
o.append(cota((X(XB), yt), (X(XE), yt), 1.1, f'{XE - XB:g}'))
o.append(cota((X(XG0), yt), (X(XS0), yt), 1.1, f'{XS0 - XG0:g}'.replace('.', ',')))
DOC = (r"""\documentclass[tikz,border=3mm]{standalone}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{amsmath,newunicodechar}
\newunicodechar{″}{\ensuremath{^{\prime\prime}}}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{½}{\ensuremath{\tfrac12}}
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
PB = [dict(cod='P1B', nombre='Asiento ampliado del deslizante (opción B)', L=200, A=W_AS, t=12.7, mat='F-24, chapa ½″', origen='chapa láser', cant='20',
           agujeros=[(100, XB - X_AS0, 22)], nota='En los 20 deslizantes (los fijos: P1 de 100). Chapa vertical a 12,8 del borde. Agujero a ' + f'{XB:g} del eje y {XE - XB:g} del borde.'),
      dict(cod='P9', nombre='Grapa (opción B)', L=B, A=XE - XG0, t=12.7, mat='F-24, chapa ½″', origen='chapa láser', cant='20',
           agujeros=[(B/2, XB - XG0, 22)], nota='Nariz de 17,5 sobre el ala inferior de la UPN (de 20 a 37,5); luz 3,9 bajo la arista interior por la pendiente 8 \\% del ala. Se suelda al suplemento P10; el conjunto se coloca después de bajar la cinta, deslizándolo en horizontal desde adentro de la cinta (por arriba lo tapa el ala superior de la UPN).'),
      dict(cod='P10', nombre='Suplemento (opción B)', L=BS, A=XE - XS0, t=19.05, mat='F-24, chapa ¾″', origen='chapa láser', cant='20',
           agujeros=[(BS/2, XB - XS0, 22)], nota='Soldado a la grapa P9 con 2 filetes 5 (W10) sobre su cara superior contra los cantos de la grapa (64, centrada), en todo el largo; el bulón aprieta el conjunto contra el asiento; cara inferior sin pintura ($\\mu$ = 0,30). El canto interior queda a 2 de la punta del ala de la UPN.')]
DOCB = (r"""\documentclass[10pt]{article}
\usepackage[a4paper,landscape,margin=1.2cm]{geometry}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage[spanish]{babel}
\usepackage{amsmath,newunicodechar}\newunicodechar{″}{\ensuremath{^{\prime\prime}}}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{Ø}{\O}\newunicodechar{½}{\ensuremath{\tfrac12}}
\usepackage{shigley-tikz}\pagestyle{empty}
\begin{document}
\noindent\textbf{Opción B · grapa abulonada: DCL de la grapa}\par\medskip
""" + DCLG + r"""
\newpage
\noindent""" + '\\hfill'.join(pz.bloque(Q) for Q in PB[:2]) + r"""
\par\vspace{6mm}\noindent""" + pz.bloque(PB[2]) + r"""
\end{document}
""")
(H / 'grapa-piezas.tex').write_text(DOCB, encoding='utf-8')
r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'grapa-piezas.tex'], cwd=H, capture_output=True, text=True)
if r.returncode:
    print(r.stdout[-2000:]); raise SystemExit(1)
npag = int([l for l in subprocess.run(['pdfinfo', 'grapa-piezas.pdf'], cwd=H, capture_output=True, text=True).stdout.splitlines() if l.startswith('Pages')][0].split()[-1])
for i, n in [(1, 'grapa-dcl'), (2, 'grapa-piezas'), (3, 'grapa-piezas-2')][:npag]:
    subprocess.run(['pdftocairo', '-svg', '-f', str(i), '-l', str(i), 'grapa-piezas.pdf', f'fig/{n}.svg'], cwd=H, check=True)
print('OK piezas B')
