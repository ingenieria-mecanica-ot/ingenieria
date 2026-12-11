"""Deslizante simplificado (propuesta, Fede 11/12): grapa abulonada en lugar del bulón por el alma de la UPN.
Uso: python grapa.py -> grapa.json (verificaciones), grapa-union-cinta-puente.pdf (HOY / PROPUESTA, formato plano) y fig/grapa.svg.

Geometría (mm; x a lo largo del TS desde el eje del poste, positivo hacia la punta del ala de la UPN; y desde la cara superior
del poste; z a lo largo de la cinta):
  asiento ½″ ampliado a 142 (Fede): de x = −47 a +95.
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
TG, NS = 6.35, 3                                 # grapa y capas del suplemento, del tubo 120×120×6,35
XG0, XS0, XE, XB, B = 20.0, 37.5, 95.0, 68.0, 150.0
a5 = 5/m.sqrt(2)
C = []
def add(i, tit, ref, eq, U, nota=''):
    C.append(dict(id=i, titulo=tit, ref=ref, eq=eq, U=round(U, 4), nota=nota))

# G1 nariz de la grapa (voladizo desde el borde del suplemento; carga en la punta: cota)
a1 = XS0 - XG0
s1 = Fup*a1/(B*TG**2/6)
add('G1', 'Grapa 6,35: flexión de la nariz por el levantamiento', 'ISO 5049-1 §5.3 · Shigley t.A-9',
    f'σ = F_up·{a1:.1f}/(150·6,35²/6) = {s1:.1f} MPa ≤ 235', s1/s_lim, 'Carga en la punta de la nariz (cota).')
# G1b grapa en la sección del agujero (palanca: nariz en 20, bulón en 68, apoyo en 95)
M1b = Fup*(XB - XG0); B_EF = min(B, 37 + 2*(XB - XG0)); s1b = M1b/((B_EF - 22)*TG**2/6)
assert abs(B_EF - 133) < 1e-9
add('G1b', 'Grapa 6,35: flexión en la sección del agujero (palanca)', 'ISO 5049-1 §5.3 · Shigley t.A-9',
    f'M = F_up·(68 − 20) = {M1b/1e6:.3f} kN·m; b_ef = 37 + 2·48 = {B_EF:.0f} ≤ 150; σ = M/((133 − 22)·6,35²/6) = {s1b:.1f} MPa ≤ 235', s1b/s_lim,
    'Sección neta descontando el agujero Ø22. Ancho efectivo: reparto a 45° desde la arandela HV (Ø37) hasta la nariz (SUPUESTO S-U23, a aceptar por el responsable); con los 150 enteros daría 0,61.')
# G2 bulón: tracción por palanca (apoyo en el borde exterior del suplemento)
N2 = Fup*(XE - XG0)/(XE - XB)
add('G2', 'Bulón M20 HV 10.9 pretensado: tracción exterior (palanca)', 'ISO 5049-1 §6.3.2 · Shigley §8-7',
    f'N = F_up·(95 − 20)/(95 − 68) = {N2/1e3:.2f} kN ≤ N_a = {Na/1e3:.1f} kN', N2/Na,
    'Palanca con apoyo en el borde exterior del suplemento (cota). N_a como en S15. El retroceso no pasa por el bulón: lo toma el suplemento soldado.')
# G3 soldadura suplemento–asiento (2 filetes de 5 a lo largo, separados 57,5): retroceso F_t a la altura del ala
h3, d3, L3 = T6 + 5.0, XE - XS0, B
tau3 = Ft/(2*a5*L3); sig3 = Ft*h3/(d3*a5*L3)                 # L3 = 150
c3 = m.sqrt(sig3**2 + 2*tau3**2)
add('G3', 'Filetes suplemento–asiento (5, dos líneas de 150): retroceso de F_t', 'ISO 5049-1 §6.1, t.10 · Shigley t.9-2',
    f'τ = F_t/(2a·150) = {tau3:.1f}; σ = F_t·{h3:.2f}/(57,5·a·150) = {sig3:.1f}; √(σ² + 2τ²) = {c3:.1f} ≤ {w_lim:.1f}', c3/w_lim)
# G4 asiento ampliado: voladizo desde la cara del poste hasta el bulón
M4 = N2*(XB - 40.0); s4 = M4/(200*T**2/6)
add('G4', 'Asiento ½″ ampliado (142): voladizo cara del poste – bulón', 'ISO 5049-1 §5.3',
    f'M = N·(68 − 40) = {M4/1e6:.3f} kN·m; σ = M/(200·12,7²/6) = {s4:.1f} MPa ≤ 235', s4/s_lim)
# G5 fatiga del filete del suplemento: retroceso alternado (κ = −1), caso I ÷ 1,5
c5 = c3/1.5
add('G5', 'Fatiga: filetes suplemento–asiento, retroceso alternado', 'ISO 5049-1 §7, t.24 (clase C, κ = −1)',
    f'τ_eq = {c5:.1f} MPa ≤ {tDw_m1:.0f}', c5/tDw_m1, 'Caso I ÷ 1,5; F_t completo como amplitud (cota).')
# G6 bordes del agujero (D-84: corte láser, t.J.3.4: 26)
e6 = min(XE - XB, XB - XS0)
add('G6', 'Distancias a borde del agujero Ø22 (grapa, suplemento, asiento)', 'CIRSOC 301-2018 t.J.3.4 (borde cortado térmicamente)',
    f'mín(95 − 68, 68 − 37,5) = {e6:.1f} ≥ 26', 26/e6)
# Largo del bulón (EN 14399-4/-6 vía fasten.it: k 13, m 16, arandela 4, rosca b 33)
grip = TG + NS*T6 + T + 2*4
lmin = grip + 16 + 2*2.5
geo = dict(asiento=(-47, 95), suplemento=(XS0, XE, NS*TG), grapa=(XG0, XE, TG), largo=B, b_ef=B_EF, bulon_x=XB, grip=grip, l_min=lmin, l=70,
           rosca_en_apriete=round(grip - (70 - 33), 2))
json.dump(dict(checks=C, geo=geo, Fup=Fup, Ft=Ft), open(H / 'grapa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for c in C:
    print(f"{c['id']} {c['U']:.2f}  {c['titulo']}")
print('apriete', grip, 'l_min', round(lmin, 1), '-> M20×70 HV; rosca dentro del apriete', geo['rosca_en_apriete'])

# ------------------------------------------------------------------ figura HOY / PROPUESTA (formato plano)
import importlib.util
spec = importlib.util.spec_from_file_location('dcl', H / 'dcl.py'); dcl = importlib.util.module_from_spec(spec); spec.loader.exec_module(dcl)
P, cota, ref, flecha = dcl.P, dcl.cota, dcl.ref, dcl.flecha
XI = -24.5
def base(o, dx, ancho):
    X = lambda x: x + dx
    o.append(f'\\draw[perfil] {P(X(-40),-30)} rectangle {P(X(40),0)};')
    o.append(f'\\draw[sg/fina,decorate,decoration={{zigzag,amplitude=1.2pt,segment length=6pt}}] {P(X(-46),-30)}--{P(X(46),-30)};')
    o.append(f'\\draw[chapa corte] {P(X(-47),0)} rectangle {P(X(ancho),T)};')
    o.append(f'\\draw[chapa corte inv] {P(X(XI-T),T)} rectangle {P(X(XI),T+80)};')
    o.append(f'\\draw[chapa corte fina] {P(X(-9.5),T)} rectangle {P(X(10.5),T+T6)};')
    yb = T + T6
    o.append(f'\\draw[sg/oculta] {P(X(XI),yb)}--{P(X(XI+60),yb)}--{P(X(XI+60),yb+10)}--{P(X(XI+7),yb+10)}--{P(X(XI+7),yb+130)}'
             f'--{P(X(XI+60),yb+130)}--{P(X(XI+60),yb+140)}--{P(X(XI),yb+140)}--cycle;')
    return X
o = []
X = base(o, 0, 47)                                                       # HOY
yb = T + 50
o.append(f'\\draw[bulon] {P(X(XI-T-6.35),yb-10)} rectangle {P(X(XI+7+3),yb+10)}; \\draw[hex] {P(X(XI-T-19.35),yb-15)} rectangle {P(X(XI-T-6.35),yb+15)};')
o.append(f'\\draw[hex] {P(X(XI+7+3),yb-15)} rectangle {P(X(XI+7+19),yb+15)}; \\draw[hex] {P(X(XI+7+19),yb-15)} rectangle {P(X(XI+7+35),yb+15)};')
o.append(f'\\node[font=\\small\\bfseries,anchor=south] at {P(X(0),175)} {{HOY: bulón por el alma}};')
o.append(ref((XI - T - 12, yb + 15), (-95, yb + 60), 'M20 sin pretensar en colisa, doble tuerca', 'east'))
o.append(cota((-47, 0), (47, 0), -2.6, '94'))
X = base(o, 230, 95)                                                     # PROPUESTA
o.extend(f'\\draw[chapa corte fina] {P(X(XS0),T+k*T6)} rectangle {P(X(XE),T+(k+1)*T6)};' for k in range(NS))
o.append(f'\\draw[chapa corte inv] {P(X(XG0),T+NS*T6)} rectangle {P(X(XE),T+NS*T6+TG)};')
yt = T + NS*T6 + TG
o.append(f'\\draw[bulon v] {P(X(XB-10),-30)} rectangle {P(X(XB+10),yt+13)};')
o.append(f'\\draw[hex] {P(X(XB-16),yt)} rectangle {P(X(XB+16),yt+13)}; \\draw[hex] {P(X(XB-16),-16)} rectangle {P(X(XB+16),0)};')
for xx in (XS0, XE):
    o.append(f'\\draw[soldadura] {P(X(xx),T)}--{P(X(xx+(5 if xx == XS0 else -5)),T)}--{P(X(xx),T+5)}--cycle;' if xx == XS0 else
             f'\\draw[soldadura] {P(X(xx),T)}--{P(X(xx+5),T)}--{P(X(xx),T+5)}--cycle;')
o.append(f'\\node[font=\\small\\bfseries,anchor=south] at {P(X(25),175)} {{PROPUESTA: grapa abulonada}};')
o.append(ref((X(60) - 230 + 230, yt - 4), (X(150), yt + 40), 'grapa 6,35 del tubo 120 (150 a lo largo)', 'west'))
o.append(ref((X(85), T + 10), (X(150), T + 15), 'suplemento 3 × 6,35 del tubo, soldado', 'west'))
o.append(ref((X(XB + 10), -8), (X(150), -20), 'M20 HV 10.9 pretensado, mismo juego que los fijos', 'west'))
o.append(flecha((X(5), T + T6 + 11), (X(5), T + T6 + 30), '', 'north')); o.append(f'\\node[rotulo,anchor=south,text=sgFuerza] at {P(X(5),T+T6+31)} {{$F_{{up}}$}};')
o.append(flecha((X(-10), T + T6 + 5), (X(35), T + T6 + 5), '$F_t$ (retroceso)', 'east'))
o.append(cota((X(-47), 0), (X(95), 0), -2.6, '142'))
o.append(cota((X(XB), yt), (X(XE), yt), 1.1, '27'))
o.append(cota((X(XG0), yt), (X(XS0), yt), 1.1, '17,5'))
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
g.append(cota((XG0, TG), (XB, TG), 2.4, '48'))
g.append(cota((XB, TG), (XE, TG), 2.4, '27'))
g.append(cota((XG0, TG), (XE, TG), 4.2, '75'))
g.append(f'\\node[rotulo,anchor=west] at {P(XE+12,TG/2)} {{$N = F_{{up}}\\,\\dfrac{{75}}{{27}}$,\\quad $R = N - F_{{up}}$}};')
DCLG = dcl.fig('\n'.join(g), 0.09)
spec2 = importlib.util.spec_from_file_location('piezas', H.parent / 'rev-4' / 'detalles' / 'piezas.py')
pz = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(pz)
PB = [dict(cod='P1B', nombre='Asiento ampliado del deslizante (opción B)', L=200, A=142, t=12.7, mat='F-24, chapa ½″', origen='chapa láser', cant='20',
           agujeros=[(100, 47 + XB, 22)], nota='Reemplaza a P1 en los 20 deslizantes (los 2 fijos siguen con P1 de 94). El agujero queda a 68 del eje del poste y a 27 del borde exterior.'),
      dict(cod='P9', nombre='Grapa (opción B)', L=150, A=XE - XG0, t=6.35, mat='F-24, 6,35', origen='cara del tubo 120×120×6,35', cant='20',
           agujeros=[(75, XB - XG0, 22)], nota='Nariz de 17,5 sobre el ala inferior de la UPN con 2,7 de luz. Se coloca después de bajar la cinta.'),
      dict(cod='P10', nombre='Suplemento (opción B), 3 por apoyo', L=150, A=XE - XS0, t=6.35, mat='F-24, 6,35', origen='cara del tubo 120×120×6,35', cant='60 (3 por apoyo)',
           agujeros=[(75, XB - XS0, 22)], nota='Tres capas soldadas entre sí y al asiento (filete 5 en los dos lados de 150); el canto interior queda a 2 de la punta del ala de la UPN.')]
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
for i, n in ((1, 'grapa-dcl'), (2, 'grapa-piezas'), (3, 'grapa-piezas-2')):
    subprocess.run(['pdftocairo', '-svg', '-f', str(i), '-l', str(i), 'grapa-piezas.pdf', f'fig/{n}.svg'], cwd=H, check=True)
print('OK piezas B')
