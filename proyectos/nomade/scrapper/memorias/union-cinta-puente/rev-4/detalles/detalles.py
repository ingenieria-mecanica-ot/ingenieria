"""Detalles tipo plano (esquema Shigley) de los dos apoyos de la cinta: deslizante (opción C) y fijo (½″, D-72).
Uso: python detalles.py  -> detalles-union-cinta-puente.tex / .pdf (shigley-tikz.sty, logo Laurus).
Geometría: STEP UCP del 9 dic (asiento z = ±49,9; chapa vertical z = 24,5…37,2; alma de la UPN en z = 24,5) + decisiones
D-69, D-71, D-72 y opción C. Medidas en mm; escala de dibujo S cm/mm.
Ejes del dibujo: corte transversal = mirando a lo largo de la cinta (x = −z del STEP: la chapa vertical queda a la izquierda);
vista lateral = mirando a lo largo del TS desde el lado de la UPN (x = a lo largo de la cinta).
Rev. 10/12 (tarde): chapa vertical en su lugar real (no al borde del asiento), filetes dibujados con su cateto en cada
rincón y rotulados W1…W9, rótulos sin texto sobre las flechas, bulón a 46,35 del asiento (sobre el calce), calce también
en el fijo (propuesta)."""
import subprocess, shutil
from pathlib import Path
H = Path(__file__).resolve().parent
S = 0.027                        # cm por mm
f = lambda v: f'{v:.2f}'
def pt(x, y): return f'({f(x*S)},{f(y*S)})'
def rect(x0, y0, x1, y1, st): return f'\\draw[{st}] {pt(x0,y0)} rectangle {pt(x1,y1)};'
def tri(a, b, c, st='soldadura'): return f'\\filldraw[{st}] {pt(*a)}--{pt(*b)}--{pt(*c)}--cycle;'
def fil(c, dx, dy, w):
    """Filete en el rincón c: catetos w en las direcciones dx (±1, horizontal) y dy (±1, vertical)."""
    return tri(c, (c[0] + dx*w, c[1]), (c[0], c[1] + dy*w))
def cota(a, b, d, txt, opt=''): return f'\\sgcota[{opt}]{{{f(a[0]*S)},{f(a[1]*S)}}}{{{f(b[0]*S)},{f(b[1]*S)}}}{{{d}}}{{{txt}}}'
def lbl(p, q, txt):
    """Rótulo en q con flecha a p. El texto se ancla del lado opuesto a la flecha: nunca queda encima de ella."""
    anchor = 'east' if p[0] > q[0] else 'west'
    sep = -1.5 if anchor == 'east' else 1.5
    return (f'\\draw[sg/fina,-{{Stealth[length=3pt]}}] {pt(*q)}--{pt(*p)};'
            f'\\node[rotulo,anchor={anchor},align={"right" if anchor == "east" else "left"},xshift={sep}pt] at {pt(*q)} {{{txt}}};')

def wsym(p, q, z, z2=None, ref='', todo=False):
    """Símbolo de soldadura de filete, ISO 2553 sistema A (D-74; norma no leída en la sesión: a verificar contra el texto).
    p: junta; q: codo (mm de modelo). z: cateto del lado de la flecha (triángulo sobre la línea llena); z2: cateto del lado
    opuesto (bajo la línea; con z2 el filete es simétrico y va sin línea de trazos); todo: círculo = todo alrededor; ref: cola.
    Se devuelve en una sola línea con 'Stealth' para que el detalle A no la recorte."""
    d = 1 if q[0] >= p[0] else -1
    X, Y = q[0]*S, q[1]*S; L = 1.45; h = 0.17; g = 0.0 if z2 else 0.07
    xe = X + d*L; xt = X + d*0.62
    o = [f'\\draw[sg/fina,-{{Stealth[length=3pt]}}] ({X:.3f},{Y:.3f})--{pt(*p)};',
         f'\\draw[line width=0.45pt] ({X:.3f},{Y:.3f})--({xe:.3f},{Y:.3f});',
         f'\\draw[line width=0.45pt] ({xt:.3f},{Y:.3f})--({xt:.3f},{Y+h:.3f})--({xt+h:.3f},{Y:.3f});',
         f'\\node[font=\\scriptsize,anchor=south east,inner sep=0.5pt] at ({xt-0.03:.3f},{Y:.3f}) {{z{z}}};']
    if z2:
        o += [f'\\draw[line width=0.45pt] ({xt:.3f},{Y:.3f})--({xt:.3f},{Y-h:.3f})--({xt+h:.3f},{Y:.3f});',
              f'\\node[font=\\scriptsize,anchor=north east,inner sep=0.5pt] at ({xt-0.03:.3f},{Y:.3f}) {{z{z2}}};']
    else:
        o.append(f'\\draw[line width=0.35pt,dash pattern=on 1.2pt off 0.8pt] ({X:.3f},{Y-g:.3f})--({xe:.3f},{Y-g:.3f});')
    if todo:
        o.append(f'\\draw[line width=0.45pt] ({X:.3f},{Y:.3f}) circle (0.07);')
    if ref:
        o += [f'\\draw[line width=0.45pt] ({xe:.3f},{Y:.3f})--({xe+d*0.12:.3f},{Y+0.1:.3f}) ({xe:.3f},{Y:.3f})--({xe+d*0.12:.3f},{Y-0.1:.3f});',
              f'\\node[font=\\scriptsize,anchor={"west" if d > 0 else "east"},align={"left" if d > 0 else "right"},inner sep=1pt] at ({xe+d*0.14:.3f},{Y:.3f}) {{{ref}}};']
    return ' '.join(o)

TS, HP = 80.0, 197.3            # TS 80×80×6,35; poste desde la cara superior del TS hasta la cara inferior del asiento
TP = 6.35
UPN = dict(h=140, b=60, tw=7, tf=10)
X_ALMA = -24.5                  # cara interior de la chapa vertical = alma de la UPN (STEP: z = 24,5)
SUBE = 40.0                     # bulón: 40 sobre el ala de la UPN (S-U15)

def corte(T, detalle=False):
    """Corte transversal (mirando a lo largo de la cinta)."""
    t, (xa0, xa1) = T['t'], T['asiento_x']
    xi = X_ALMA; xo = xi - t                       # caras interior y exterior de la chapa vertical
    HP = T['HP']; ya = HP + t                      # cara superior del asiento
    wi, wo, wp = T['w_in'], T['w_out'], T['w_poste']
    o = []
    o.append(rect(-170, -TS, 170, 0, 'perfil'))                      # TS a lo largo (vista)
    o.append(f'\\draw[sg/oculta] {pt(-170,-TS+TP)}--{pt(170,-TS+TP)} {pt(-170,-TP)}--{pt(170,-TP)};')
    o.append(f'\\node[rotulo pieza] at {pt(125,-TS/2)} {{TS 80×80×6,35}};' if not detalle else '')
    o.append(rect(-25, -60, 25, 90, 'chapa vista'))                  # cubrejunta (sobre la cara del poste que mira al lector)
    o.append(rect(-40, 0, 40, HP, 'perfil'))                         # poste
    o.append(rect(-25, -60, 25, 90, 'sg/fina'))
    for s in (1, -1):                                                # cartelas 65×65 (G10), de frente
        o.append(f'\\filldraw[chapa vista] {pt(40*s,0)}--{pt(105*s,0)}--{pt(40*s,65)}--cycle;')
        # W2/W3: los filetes corren a lo largo de los dos catetos; de frente se ven como una franja de 5
        o.append(f'\\fill[sgSold] {pt(40*s,0)}--{pt(105*s,0)}--{pt(105*s-5*s,5)}--{pt(40*s+5*s,5)}--cycle;')
        o.append(f'\\fill[sgSold] {pt(40*s,0)}--{pt(40*s+5*s,5)}--{pt(40*s+5*s,60)}--{pt(40*s,65)}--cycle;')
        o.append(fil((40*s, 0), s, 1, 6) if s < 0 else '')       # W1 (el del otro lado queda detrás de la cartela)
    o.append(rect(xa0, HP, xa1, ya, 'chapa corte'))                  # asiento
    o.append(rect(xo, ya, xi, ya + 80, 'chapa corte inv'))           # chapa vertical
    o.append(fil((xo, ya), -1, 1, wo))                               # W7 exterior
    o.append(fil((xi, ya), 1, 1, wi))                                # W8 interior (queda bajo el calce)
    for x, sx in ((-40, -1), (40, 1)):                               # W6 asiento–poste
        o.append(fil((x, HP), sx, -1, wp))
    c0, c1 = T['calce']
    o.append(rect(c0, ya, c1, ya + TP, 'chapa corte fina'))
    o.append(fil((c1, ya), 1, 1, 5))                                 # W9 a los dos cantos del calce
    o.append(fil((c0, ya), -1, 1, 5))
    yb = ya + TP                                                     # base de la UPN
    xw = xi; u = UPN
    o.append(f'\\draw[sg/oculta] {pt(xw,yb)}--{pt(xw+u["b"],yb)}--{pt(xw+u["b"],yb+u["tf"])}--{pt(xw+u["tw"],yb+u["tf"])}--'
             f'{pt(xw+u["tw"],yb+u["h"]-u["tf"])}--{pt(xw+u["b"],yb+u["h"]-u["tf"])}--{pt(xw+u["b"],yb+u["h"])}--{pt(xw,yb+u["h"])}--cycle;')
    if not detalle:
        o.append(f'\\node[rotulo pieza] at {pt(xw+34,yb+u["h"]-28)} {{UPN 140}};')
        o.append(f'\\node[rotulo,text=black!60] at {pt(xw+34,yb+u["h"]-42)} {{(cinta)}};')
    # bulón horizontal a SUBE sobre el ala de la UPN
    yB = yb + SUBE; ar = 8 if T['arandela'] else 4
    L0 = xo - ar
    o.append(rect(L0, yB - (25 if T['arandela'] else 18), xo, yB + (25 if T['arandela'] else 18), 'arandela'))
    o.append(rect(L0 - 13, yB - 15, L0, yB + 15, 'hex'))
    xn = xw + u['tw']
    o.append(rect(xn, yB - 18, xn + 4, yB + 18, 'arandela'))
    o.append(rect(L0, yB - 10, xn + 4 + 16 + 6, yB + 10, 'bulon'))
    o.append(rect(xn + 4, yB - 15, xn + 4 + 16, yB + 15, 'hex'))
    o.append(f'\\draw[eje] {pt(L0-22,yB)}--{pt(xn+30,yB)};')
    o.append(f'\\draw[eje] {pt(0,-TS-12)}--{pt(0,ya+100)};')
    if detalle:
        # Detalle A: cotas finas y rótulos de la cabeza del apoyo
        o.append(cota((xa0, HP), (xa1, HP), -0.0001 - 1.0, f'{xa1-xa0:g}'))
        o.append(cota((xa0, ya), (xo, ya), 0.0001 + 2.3, f'{xo-xa0:.2f}'.rstrip('0').rstrip('.').replace('.', ',')))
        o.append(cota((xo, ya), (xi, ya), 0.0001 + 2.3, T['t_txt']))
        o.append(cota((xi, yb), (c0, yb), 0.0001 + 1.0, f'{c0-xi:g}'))
        o.append(cota((c0, yb), (c1, yb), 0.0001 + 1.0, f'{c1-c0:g}'))
        o.append(cota((xa1, HP), (xa1, ya), -0.6, T['t_txt'], 'right'))
        o.append(cota((c1, ya), (c1, yb), -0.0001 - 1.6, '6,35', 'right'))
        o.append(cota((xo, ya), (xo, yB), 0.0001 + 2.6, '46,35'))
        L, R = -75, 55
        o.append(lbl((xo - 2, ya + 60), (L, ya + 75), T['chapa_txt']))
        o.append(lbl((L0 - 13, yB + 8), (L, yB + 6), T['bulon_txt']))
        o.append(wsym((xo - wo/3, ya + wo/3), (L, ya + 12), wo, ref='W7'))
        o.append(wsym((-44, HP - wp/3), (L, HP - 10), wp, ref='W6 ' + T['w6_txt'], todo=T['w6_todo']))
        o.append(lbl((xi + 3.5, yb + 56), (R, yb + 62), 'UPN 140 (cinta), en trazos'))
        o.append(wsym((xi + 1.7, ya + 1.7), (R, ya + 52), wi, ref='W8 (la UPN apoya sobre el calce\\\\y no lo toca)'))
        o.append(lbl((c0 + 10, ya + TP/2), (R, ya + 32), 'calce 20×180×6,35' + ('' if T['calce_ok'] else ' (PROPUESTA)')))
        o.append(wsym((c1 + 1.7, ya + 1.7), (R, ya + 14), 5, ref='W9 (×2: los dos cantos del calce)'))
        o.append(lbl((xa1 - 4, HP + t/2), (R, HP - 6), T['asiento_txt']))
        return '\n'.join(x for x in o if x)
    # cotas (desde bordes de pieza)
    o.append(cota((-40, 0), (40, 0), -0.0001 - 3.0, '80'))
    o.append(cota((xo, ya), (xo, ya + 80), 0.0001 + 1.0, '80'))
    o.append(cota((-40, 0), (-40, HP), 0.0001 + 2.4, f'{HP:g}'.replace('.', ',')))
    o.append(cota((-105, 0), (-40, 0), 0.0001 + 0.45, '65'))
    o.append(cota((-40, 0), (-40, 65), 0.0001 + 0.5, '65'))
    o.append(f'\\draw[sg/fina,dashed] {pt((xa0+xa1)/2 - 8, ya + 25)} circle ({f(72*S)});')
    o.append(f'\\node[rotulo,font=\\bfseries\\small] at {pt(-95, ya + 95)} {{A}};')
    # rótulos: piezas a la izquierda, soldaduras a la derecha; flechas sin cruzar texto
    L, R = -150, 120
    o.append(lbl((-88, 10), (L, 130), 'cartela 65×65×6,35 (×2)'))
    o.append(lbl((-10, -40), (L, -115), 'cubrejunta 50×150×6,35 (×2)\\\\60 sobre el TS, 90 sobre el poste'))
    o.append(wsym((-43, 2), (L, -14), 6, ref='W1', todo=True))
    o.append(wsym((20, 88), (R, 125), 5, ref='W4/W5 (contorno de\\\\la cubrejunta)'))
    o.append(wsym((60, 32), (R, 70), 5, 5, ref='W3 (cartela–poste)'))
    o.append(wsym((85, 2.5), (R, 30), 5, 5, ref='W2 (cartela–TS)'))
    o.append(lbl((45, HP + 40), (R, HP + 40), 'cabeza del apoyo:\\\\ver detalle A'))
    return '\n'.join(x for x in o if x)

def detalle(T):
    """Detalle A: la cabeza del apoyo ampliada (asiento, chapa vertical, calce, UPN, bulón y filetes W6–W9)."""
    global S
    s0 = S; S = 0.085
    t = T['t']; HP = T['HP']; ya = HP + t
    x0, x1, y0, y1 = -62, 45, HP - 14, ya + TP + 65
    body = corte(T, detalle=True)
    out = (f'\\begin{{scope}}\\clip {pt(x0,y0)} rectangle {pt(x1,y1)};\n' + '\n'.join(
        l for l in body.split('\n') if 'rotulo' not in l and 'sgcota' not in l and 'Stealth' not in l) + '\n\\end{scope}\n'
        + '\n'.join(l for l in body.split('\n') if 'rotulo' in l or 'sgcota' in l or 'Stealth' in l)
        + f'\n\\draw[sg/fina,dashed] {pt(x0,y0)} rectangle {pt(x1,y1)};')
    S = s0
    return out

def lateral(T):
    """Vista lateral (mirando a lo largo del TS, desde el lado de la UPN)."""
    t = T['t']; HP = T['HP']; ya = HP + t
    o = []
    o.append(rect(-40, -TS, 40, 0, 'perfil corte'))                  # TS en corte
    o.append(f'\\fill[white] {pt(-40+TP,-TS+TP)} rectangle {pt(40-TP,-TP)}; \\draw[sg/visible] {pt(-40+TP,-TS+TP)} rectangle {pt(40-TP,-TP)};')
    o.append(rect(-40, 0, 40, HP, 'perfil'))                         # poste
    for s in (1, -1):                                                # cubrejuntas de canto
        o.append(rect(40*s, -60, (40 + TP)*s, 90, 'chapa corte'))
    o.append(rect(-TP/2, 0, TP/2, 65, 'sg/oculta'))                  # cartela del lado de la vista (de canto)
    o.append(rect(-100, HP, 100, ya, 'chapa vista'))                 # asiento
    o.append(rect(-100, ya, 100, ya + 80, 'chapa vista'))            # chapa vertical (de frente)
    o.append(rect(-90, ya, 90, ya + TP, 'chapa vista'))              # calce (delante de la chapa)
    yB = ya + TP + SUBE
    for xb in T['bulones_x']:
        if T['colisa']:
            Lc = T['colisa']; r = 11
            o.append(f'\\draw[sg/visible,fill=white] {pt(xb-Lc/2+r,yB-r)}--{pt(xb+Lc/2-r,yB-r)} arc[start angle=-90,end angle=90,radius={f(r*S)}]'
                     f'--{pt(xb-Lc/2+r,yB+r)} arc[start angle=90,end angle=270,radius={f(r*S)}]--cycle;')
        else:
            o.append(f'\\draw[sg/visible,fill=white] {pt(xb,yB)} circle ({f(11*S)});')
        o.append(f'\\sgcentro{{{f(xb*S)},{f(yB*S)}}}{{{f(18*S)}}}')
    o.append(f'\\draw[eje] {pt(0,-TS-12)}--{pt(0,ya+95)};')
    o.append(cota((-100, ya + 80), (100, ya + 80), 0.0001 + 0.55, '200'))
    o.append(cota((-90, HP), (90, HP), -0.0001 - 0.3, '180'))
    o.append(cota((-40, -TS), (40, -TS), -0.0001 - 0.5, '80'))
    o.append(cota((40 + TP, -60), (40 + TP, 0), -0.0001 - 0.6, '60'))
    o.append(cota((40 + TP, 0), (40 + TP, 90), -0.0001 - 0.6, '90'))
    o.append(cota((100, ya), (100, yB), -0.0001 - 0.6, '46,35'))
    if len(T['bulones_x']) == 2:
        o.append(cota((-60, yB), (60, yB), 0.75, '120'))
        o.append(cota((-100, yB), (-60, yB), 0.75, '40'))
    else:
        o.append(cota((-T['colisa']/2, yB), (T['colisa']/2, yB), 0.75, f'{T["colisa"]:g}'))
        o.append(cota((-100, yB), (-T['colisa']/2, yB), 0.75, f'{100 - T["colisa"]/2:g}'))
    o.append(lbl((-90, ya + 30), (-170, ya + 125), 'chapa vertical (de frente)' + (f'\\\\colisa 22×{T["colisa"]:g} centrada' if T['colisa'] else '\\\\2 agujeros Ø22')))
    o.append(lbl((-70, ya + 3), (-170, ya - 25), 'calce 180 (delante)'))
    o.append(lbl((-30, 120), (-170, 140), 'poste 80×80×6,35'))
    o.append(lbl((-43, 40), (-170, 60), 'cubrejunta (de canto)'))
    o.append(lbl((-30, -40), (-170, -45), 'TS 80×80×6,35 (corte)'))
    return '\n'.join(o)

CALCE = (X_ALMA + 5 + 10, X_ALMA + 5 + 10 + 20)     # a 10 del pie de W8 (espacio para el W9 de ese lado y el electrodo); 20 de ancho
DESL = dict(nombre='Apoyo deslizante (20)', t=6.35, t_txt='6,35', asiento_x=(-47, 47), w_in=5, w_out=5, w_poste=5,
            calce=CALCE, calce_ok=True, arandela=True, bulones_x=[0], colisa=50, w6_txt='caras planas, 4 × 54,6', HP=197.3, w6_todo=False,
            asiento_txt='asiento 94×200×6,35\\\\(cara del tubo 120×120)', chapa_txt='chapa vertical 80×200×6,35\\\\(cara del tubo 120×120)',
            bulon_txt='1 M20 10.9 sin pretensar (D-71)\\\\arandela-placa 8 sobre la colisa')
FIJO = dict(nombre='Apoyo fijo (2, extremo H: M306/M308)', t=12.7, t_txt='12,7', asiento_x=(-50, 50), w_in=5, w_out=8, w_poste=6,
            calce=CALCE, calce_ok=True, arandela=False, bulones_x=[-60, 60], colisa=None, w6_txt='sin cortar en las esquinas (D-69)', HP=190.95, w6_todo=True,
            asiento_txt='asiento 100×200×½″ (D-72)', chapa_txt='chapa vertical 80×200×½″ (D-72)',
            bulon_txt='2 M20 10.9 pretensados a 0,7\\,$R_{p0,2}$ (D-71)\\\\agujeros Ø22; caras sin pintura')

TAB = {
 'DESL': r"""\begin{tabular}{@{}llll@{}}\toprule Pieza & Medidas [mm] & Material & Origen\\\midrule
Poste & 80×80×6,35, 197,3 sobre la cara del TS & F-24 & tubo 80×80\\
Cartelas G10 (2) & 65×65×6,35, despunte 10 y chaflán 32,5 (P6) & F-24 & tubo 120×120\\
Cubrejuntas (2) & 50×150×6,35 (60 sobre el TS, 90 sobre el poste) & F-24 & tubo 120×120\\
Asiento & 94×200×6,35, centrado en el poste & F-24 & cara del tubo 120×120\\
Chapa vertical & 80×200×6,35; cara exterior a 16,15 del borde del asiento; 1 colisa 22×50 centrada a 46,35 del asiento & F-24 & cara del tubo 120×120\\
Calce & 20×180×6,35, a 15 de la cara interior de la chapa (10 del pie de W8) & F-24 & tubo 120×120\\
Arandela-placa & 8 sobre la colisa (S-027) & F-24 & chapa 8\\
Bulón & 1 M20 10.9 + tuerca + arandela, sin pretensar & 10.9 & comercial\\\bottomrule\end{tabular}""",
 'FIJO': r"""\begin{tabular}{@{}llll@{}}\toprule Pieza & Medidas [mm] & Material & Origen\\\midrule
Poste & 80×80×6,35, \textbf{190,95} sobre la cara del TS (6,35 menos que el deslizante: la UPN queda a la misma altura, D-73) & F-24 & tubo 80×80\\
Cartelas G10 (2) & 65×65×6,35, despunte 10 y chaflán 32,5 (P6) & F-24 & tubo 120×120\\
Cubrejuntas (2) & 50×150×6,35 (60 sobre el TS, 90 sobre el poste) & F-24 & tubo 120×120\\
Asiento & 100×200×12,7 (½″), centrado en el poste & F-24 & chapa láser\\
Chapa vertical & 80×200×12,7 (½″); cara exterior a 12,8 del borde del asiento; 2 agujeros Ø22 a ±60 y 46,35 del asiento & F-24 & chapa láser\\
Calce (D-73) & 20×180×6,35, a 15 de la cara interior de la chapa (10 del pie de W8) & F-24 & tubo 120×120\\
Bulones & 2 M20 10.9 + tuerca + arandela, pretensados a 0,7\,$R_{p0,2}$ & 10.9 & comercial\\\bottomrule\end{tabular}""",
 'SOLD': r"""\begin{tabular}{@{}lllll@{}}\toprule N.º & Unión & Filete (cateto) [mm] & Largo & Nota\\\midrule
W1 & Poste – cara superior del TS & 6 & perímetro & \\
W2/W3 & Cartela – TS / cartela – poste & 5 doble & 65 / 65 & calidad especial en la punta (fatiga K3)\\
W4/W5 & Cubrejunta – TS / – poste & 5 & 50 + 2×47 / 2×90 & calidad especial en el fin de la cubrejunta\\
W6 & Asiento – poste & \textbf{deslizantes 5} (caras planas); \textbf{fijos 6 perimetral} & & fijo: sin cortar en las esquinas (D-69)\\
W7 & Chapa vertical – asiento, lado exterior & deslizantes 5; fijos 8 & 200 & \\
W8 & Chapa vertical – asiento, lado de la UPN & 5 & 200 & queda bajo el calce: la UPN no lo toca\\
W9 & Calce – asiento & 5 & los dos cantos 2×180 + 2 extremos 20 & mínimo CIRSOC 301 t.J.2.4 para 6,35; soldar W8 antes de presentar el calce\\\bottomrule\end{tabular}""",
}

def pagina(T, tab):
    return (f"\\section*{{{T['nombre']}}}\n\\begin{{center}}\n"
            "\\begin{tikzpicture}\n\\begin{scope}\n" + corte(T) + "\n\\node[font=\\bfseries\\small] at (0,"
            + f(385*S) + ") {Corte transversal (mirando a lo largo de la cinta)};\n\\end{scope}\n"
            "\\begin{scope}[xshift=15.0cm]\n" + lateral(T) + "\n\\node[font=\\bfseries\\small] at (0," + f(385*S)
            + ") {Vista lateral (desde la UPN)};\n\\end{scope}\n\\end{tikzpicture}\n\\end{center}\n"
            "\\clearpage\n\\section*{" + T['nombre'] + ": detalle A (cabeza del apoyo, ampliada)}\n\\begin{center}\n\\begin{tikzpicture}\n"
            + detalle(T) + "\n\\end{tikzpicture}\n\\end{center}\n\\vspace{2mm}\n{\\small " + TAB[tab] + "}\n\\clearpage\n")

DOC = r"""\documentclass[10pt]{article}
\usepackage[a4paper,landscape,margin=1.2cm,top=1.6cm]{geometry}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage[spanish]{babel}
\usepackage{graphicx,booktabs,xcolor,fancyhdr,amsmath,newunicodechar}\newunicodechar{″}{\ensuremath{^{\prime\prime}}}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{Ø}{\O}
\usepackage{shigley-tikz}
\definecolor{laurus}{HTML}{0A6836}
\pagestyle{fancy}\fancyhf{}
\lhead{\includegraphics[height=0.55cm]{laurus-logo-sin-bajada.pdf}\quad\small Nómade · Scrapper · Unión cinta–puente: detalles (esquema, no es plano)}
\rhead{\small 10 dic 2026 · borrador · A VERIFICAR}\cfoot{\small\thepage}
\renewcommand{\headrulewidth}{0.6pt}
\begin{document}
\noindent{\small Soldaduras dibujadas en su rincón y acotadas con símbolo ISO 2553, sistema A (D-74; la norma no está en la biblioteca: símbolos a verificar contra el texto): z = cateto en mm; triángulo sobre la línea llena = lado de la flecha, bajo la línea de trazos = lado opuesto; dos triángulos sin trazos = filete a los dos lados; círculo en el codo = todo alrededor.}\par\smallskip
\noindent{\small\textbf{CONTIENE SUPUESTOS A VERIFICAR:} S-U14 (UPN apoyada sobre el calce), S-U15 (bulón a 46,35 del asiento: radio de raíz de la UPN de catálogo), S-U11 (contacto UPN–chapa), S-027 (arandela-placa 8), largo de la colisa 22×50 (recorrido ±14; RISA da hasta 6,9 de corrimiento cinta–poste). Calce también en los fijos y poste del fijo de 190,95 (D-73). Geometría del STEP UCP del 9 dic (asiento ±49,9 y chapa vertical de 24,5 a 37,2 del eje del poste) y de las decisiones D-69, D-71 y D-72; \textbf{esquemática} donde el CAD todavía no la tiene (calce, chapas de 6,35 del deslizante). Cotas en mm desde bordes de pieza. Filetes dibujados con su cateto y numerados W1…W9 (tabla al final); los planos de taller van en las hojas Laurus de SolidWorks (D-64). Calidad K3, inspección visual; acero F-24; electrodo E70.}
""" + pagina(DESL, 'DESL') + pagina(FIJO, 'FIJO') + r"""\section*{Tabla de soldaduras (los dos tipos)}
{\small """ + TAB['SOLD'] + r"""}

\medskip\noindent{\small Notas: 1) todo lo que esté en contacto o a $\le$ 2~mm se suelda, salvo las placas abulonadas (regla de taller). 2) Fijos: caras de contacto del par abulonado sin pintura ni óxido ($\mu = 0{,}30$, ISO 5049-1 t.12). 3) Deslizantes: bulón sin pretensar con arandela-placa; el apriete lo define el responsable. 4) La UPN es de la cinta (tercero): se dibuja en trazos. 5) Filete N = cateto N~mm (garganta $a = 0{,}707\,N$).}
\end{document}
"""
if __name__ == '__main__':
    logo = H.parents[1] / 'rev-4' / 'marca' / 'laurus-logo-sin-bajada.pdf'
    if logo.exists():
        shutil.copy(logo, H)
    (H / 'detalles-union-cinta-puente.tex').write_text(DOC, encoding='utf-8')
    for _ in range(2):
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'detalles-union-cinta-puente.tex'], cwd=H, capture_output=True, text=True)
    print('OK' if (H / 'detalles-union-cinta-puente.pdf').exists() and r.returncode == 0 else r.stdout[-1500:])
