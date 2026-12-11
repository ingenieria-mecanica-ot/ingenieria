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
XG0, XS0, XE, XB, B = 17.0, 37.5, 92.0, 65.0, 64.0     # B: ancho de la grapa a lo largo de la cinta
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
# G2 bulón: tracción por palanca (apoyo en el borde exterior del suplemento)
N2 = Fup*(XE - XG0)/(XE - XB)
add('G2', 'Bulón M20 HV 10.9 pretensado: tracción exterior (palanca)', 'ISO 5049-1 §6.3.2 · Shigley §8-7',
    f'N = F_up·({XE:g} − {XG0:g})/({XE:g} − {XB:g}) = {N2/1e3:.2f} kN ≤ N_a = {Na/1e3:.1f} kN', N2/Na,
    'Palanca con apoyo en el borde exterior del suplemento (cota). N_a como en S15.')
# G3 retroceso por rozamiento del suplemento apretado (sin soldadura)
Ta3 = (F_p - N2)*MU*1/NU_T
add('G3', 'Suplemento ¾″ apretado por el bulón: retroceso por rozamiento', 'ISO 5049-1 §6.3.1, t.12, t.13',
    f'T_a = (F − N)·μ·n/ν_T = ({F_p/1e3:.1f} − {N2/1e3:.1f})·0,30·1/1,4 = {Ta3/1e3:.1f} kN ≥ F_t = {Ft/1e3:.2f} kN', Ft/Ta3,
    'Un plano de rozamiento (suplemento–asiento), con la tracción del levantamiento descontada aunque no coincidan. Caras de contacto sin pintura (μ 0,30, como los fijos). F_t ×ν contra T_a con ν_T del caso I (cota).')
# G9 contacto de la punta del ala contra el canto del suplemento: la punta del ala tiene t1 = 7,6 con el redondeo r2 = 5 arriba;
# cara plana de contacto t1 − r2 = 2,6 (cota) sobre el ancho del suplemento BS.
hc = T1 - 5.0
s9 = Ft/(hc*BS)
add('G9', 'Contacto punta del ala de la UPN – canto del suplemento', 'ISO 5049-1 §5.3 · IRAM-IAS U 500-509-2 (UPN 140)',
    f'σ = F_t/((7,6 − 5)·{BS:g}) = {s9:.1f} MPa ≤ 235', s9/s_lim, 'Punta del ala: t1 = 7,6 con redondeo r2 = 5; se toma solo la cara plana de 2,6 (cota).')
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
sm8 = abs(FAT['lo']); sD8 = float(_np.interp(0.0, CV['kappa'], CV['C_t_K4']))
add('G8', 'Fatiga: pie de los filetes de la chapa vertical (452, K4), solo empuje', 'ISO 5049-1 §7, t.18 (452, K4), t.21',
    f'σ_max = {sm8:.1f}; σ_min = 0 (sin retroceso); κ = 0; σ_D = {sD8:.1f}', sm8/sD8, 'Tensión del empuje de calc.py (F6bC, brazo e_c), caso I ÷ 1,5. En la opción A, con el retroceso por el bulón, F6 da 0,25.')
# G6 bordes del agujero (D-84: corte láser, t.J.3.4: 26)
e6 = min(XE - XB, XB - XS0, B/2)
add('G6', 'Distancias a borde del agujero Ø22 (grapa, suplemento, asiento)', 'CIRSOC 301-2018 t.J.3.4 (borde cortado térmicamente)',
    f'mín({XE:g} − {XB:g}, {XB:g} − 37,5, {B:g}/2) = {e6:.1f} ≥ 26', 26/e6)
# Largo del bulón (EN 14399-4/-6 vía fasten.it: k 13, m 16, arandela 4, rosca b 33)
grip = TG + TS + T + 2*4
lmin = grip + 16 + 2*2.5
L_B = 75
masa = 7.85e-6*((W_AS - 94)*200*T + (XE - XG0)*B*TG + (XE - XS0)*BS*TS)      # kg agregados por apoyo frente a A (sin la arandela-placa)
geo = dict(asiento=(X_AS0, XE), ancho_asiento=W_AS, largo=B, suplemento=(XS0, XE, TS), grapa=(XG0, XE, TG), bulon_x=XB, grip=grip, l_min=lmin, l=L_B,
           rosca_en_apriete=round(grip - (L_B - 33), 2), luz_nariz_nominal=round(luz_nom, 2), luz_nariz_real=round(luz_real, 2), ancho_suplemento=BS, kg_extra_apoyo=round(masa - 7.85e-6*80*40*6.35, 2))
import re as _re
for _c in C: _c['eq'] = _re.sub(r'(?<=\d)\.(?=\d)', ',', _c['eq'])   # coma decimal (normas §2.5)
json.dump(dict(checks=C, geo=geo, Fup=Fup, Ft=Ft), open(H / 'grapa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for c in C:
    print(f"{c['id']} {c['U']:.2f}  {c['titulo']}")
print('apriete', grip, 'l_min', round(lmin, 1), f'-> M20×{L_B} HV; rosca dentro del apriete', geo['rosca_en_apriete'], '| kg extra por apoyo', geo['kg_extra_apoyo'])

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
o.append(ref((X(XB + 10), -8), (X(150), -20), 'M20 HV 10.9 pretensado, mismo juego que los fijos', 'west'))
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
           agujeros=[(100, XB - X_AS0, 22)], nota='Reemplaza a P1 en los 20 deslizantes (los 2 fijos siguen con P1 de 94). El agujero queda a ' + f'{XB:g} del eje del poste y a {XE - XB:g} del borde exterior.'),
      dict(cod='P9', nombre='Grapa (opción B)', L=B, A=XE - XG0, t=12.7, mat='F-24, chapa ½″', origen='chapa láser', cant='20',
           agujeros=[(B/2, XB - XG0, 22)], nota='Nariz de 20,5 sobre el ala inferior de la UPN (de 17 a 37,5); luz 3,6 bajo la arista interior por la pendiente 8 \\% del ala. Se suelda al suplemento P10; el conjunto se coloca después de bajar la cinta, deslizándolo en horizontal desde adentro de la cinta (por arriba lo tapa el ala superior de la UPN).'),
      dict(cod='P10', nombre='Suplemento (opción B)', L=BS, A=XE - XS0, t=19.05, mat='F-24, chapa ¾″', origen='chapa láser', cant='20',
           agujeros=[(BS/2, XB - XS0, 22)], nota='Soldado a la grapa P9 con 2 filetes 5 (W10) sobre su cara superior contra los cantos de la grapa (64, centrada), en todo el largo; el bulón HV aprieta el conjunto contra el asiento; cara inferior sin pintura ($\\mu$ = 0,30). El canto interior queda a 2 de la punta del ala de la UPN.')]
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
