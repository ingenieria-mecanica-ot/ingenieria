"""Detalles tipo plano (esquema Shigley) de los dos apoyos de la cinta, Rev. 5 (10/12): geometría de los STEP UCP Fijo/Móvil
del 10/12 20:59 con ½″ en los 22 apoyos, calce 20×180×6,35 con doble filete, poste 190,95 y bulones a 50 (D-75, D-76).
Uso: python detalles.py  -> detalles-union-cinta-puente.tex / .pdf (shigley-tikz.sty, logo Laurus). Medidas en mm.
Ejes del dibujo: corte transversal = mirando a lo largo de la cinta (x = −z del STEP: la chapa vertical a la izquierda);
vista lateral = mirando a lo largo del TS desde el lado de la UPN."""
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
def simb2553(flechas, q, izq, der, largo=34):
    """Símbolo ISO 2553, sistema A: flecha(s) desde q, línea de referencia llena + línea de identificación de trazos,
    filete (triángulo) del lado de la flecha (debajo de la línea llena), cateto 'z…' a la izquierda y largo a la derecha."""
    o = [f'\\draw[sg/fina,-{{Stealth[length=3pt]}}] {pt(*q)}--{pt(*p)};' for p in flechas]
    q2 = (q[0] + largo, q[1])
    o.append(f'\\draw[sg/fina] {pt(*q)}--{pt(*q2)};')
    o.append(f'\\draw[sg/fina,dashed] {pt(q[0], q[1] + 2.2)}--{pt(*(q2[0], q2[1] + 2.2))};')
    xt = q[0] + 10
    o.append(f'\\filldraw[sg/fina,fill=white] {pt(xt, q[1])}--{pt(xt, q[1] - 7)}--{pt(xt + 7, q[1])}--cycle;')
    o.append(f'\\node[rotulo,anchor=north east] at {pt(xt - 0.8, q[1])} {{{izq}}};')
    o.append(f'\\node[rotulo,anchor=north west] at {pt(xt + 8, q[1])} {{{der}}};')
    return '\n'.join(o)
def lbl(p, q, txt):
    """Rótulo en q con flecha a p. El texto se ancla del lado opuesto a la flecha: nunca queda encima de ella."""
    anchor = 'east' if p[0] > q[0] else 'west'
    sep = -1.5 if anchor == 'east' else 1.5
    return (f'\\draw[sg/fina,-{{Stealth[length=3pt]}}] {pt(*q)}--{pt(*p)};'
            f'\\node[rotulo,anchor={anchor},align={"right" if anchor == "east" else "left"},xshift={sep}pt] at {pt(*q)} {{{txt}}};')

TS, HP = 80.0, 190.95           # TS 80×80×6,35; poste desde la cara superior del TS hasta la cara inferior del asiento
TP = 6.35
UPN = dict(h=140, b=60, tw=7, tf=10, pend=0.08)   # IRAM-IAS U 500-509-2 (leída 11/12): t_f a b/2, cara interior de las alas al 8 %, t1 = 7,6 en la punta
X_ALMA = -24.5                  # cara interior de la chapa vertical = alma de la UPN (STEP: z = 24,5)
SUBE = 43.65                    # bulón: 50 sobre el asiento = 43,65 sobre el ala de la UPN (STEP 10/12; S-U15)

def corte(T, detalle=False):
    """Corte transversal (mirando a lo largo de la cinta)."""
    t, (xa0, xa1) = T['t'], T['asiento_x']
    xi = X_ALMA; xo = xi - t                       # caras interior y exterior de la chapa vertical
    ya = HP + t                                    # cara superior del asiento
    wi, wo, wp = T['w_in'], T['w_out'], T['w_poste']
    o = []
    o.append(rect(-170, -TS, 170, 0, 'perfil'))                      # TS a lo largo (vista)
    o.append(f'\\draw[sg/oculta] {pt(-170,-TS+TP)}--{pt(170,-TS+TP)} {pt(-170,-TP)}--{pt(170,-TP)};')
    o.append(f'\\node[rotulo pieza] at {pt(125,-TS/2)} {{TS 80×80×6,35}};' if not detalle else '')
    o.append(rect(-25, -60, 25, 90, 'chapa vista'))                  # cubrejunta (sobre la cara del poste que mira al lector)
    o.append(rect(-40, 0, 40, HP, 'perfil'))                         # poste
    o.append(rect(-25, -60, 25, 90, 'sg/fina'))
    for s in (1, -1):                                                # cartelas 65×65 (G10), de frente
        # cartela G10 del STEP: 65×65 con despunte 10 en el rincón y chaflán 32,5 en la punta
        o.append(f'\\filldraw[chapa vista] {pt(50*s,0)}--{pt(105*s,0)}--{pt(105*s,32.5)}--{pt(72.5*s,65)}--{pt(40*s,65)}--{pt(40*s,10)}--cycle;')
        # W2/W3: los filetes corren a lo largo de los dos lados de 55; de frente se ven como una franja de 5
        o.append(f'\\fill[sgSold] {pt(50*s,0)}--{pt(105*s,0)}--{pt(105*s,5)}--{pt(50*s,5)}--cycle;')
        o.append(f'\\fill[sgSold] {pt(40*s,10)}--{pt(45*s,10)}--{pt(45*s,65)}--{pt(40*s,65)}--cycle;')
        o.append(fil((40*s, 0), s, 1, 6) if s < 0 else '')       # W1 (el del otro lado queda detrás de la cartela)
    o.append(rect(xa0, HP, xa1, ya, 'chapa corte'))                  # asiento
    o.append(rect(xo, ya, xi, ya + 80, 'chapa corte inv'))           # chapa vertical
    o.append(fil((xo, ya), -1, 1, wo))                               # W7 exterior
    o.append(fil((xi, ya), 1, 1, wi))                                # W8 interior (queda bajo el calce)
    for x, sx in ((-40, -1), (40, 1)):                               # W6 asiento–poste
        o.append(fil((x, HP), sx, -1, wp))
    c0, c1 = T['calce']
    o.append(rect(c0, ya, c1, ya + TP, 'chapa corte fina'))
    o.append(fil((c1, ya), 1, 1, 5))                                 # W9: doble filete (STEP 10/12, Fede)
    o.append(fil((c0, ya), -1, 1, 5))
    yb = ya + TP                                                     # base de la UPN
    xw = xi; u = UPN
    t1 = u["tf"] - u["pend"]*u["b"]/2; tr = u["tf"] + u["pend"]*(u["b"]/2 - u["tw"])   # punta 7,6 y arranque 11,84 (ala al 8 %)
    o.append(f'\\draw[sg/oculta] {pt(xw,yb)}--{pt(xw+u["b"],yb)}--{pt(xw+u["b"],yb+t1)}--{pt(xw+u["tw"],yb+tr)}--'
             f'{pt(xw+u["tw"],yb+u["h"]-tr)}--{pt(xw+u["b"],yb+u["h"]-t1)}--{pt(xw+u["b"],yb+u["h"])}--{pt(xw,yb+u["h"])}--cycle;')
    if not detalle:
        o.append(f'\\node[rotulo pieza] at {pt(xw+34,yb+u["h"]-28)} {{UPN 140}};')
        o.append(f'\\node[rotulo,text=black!60] at {pt(xw+34,yb+u["h"]-42)} {{(cinta)}};')
    if T.get('grapa'):
        # D-87: grapa ½″ sobre suplemento ½″ + 6,35 (soldado al asiento) y 1 M20 10.9 pretensado vertical (corte por el bulón)
        # opción B v2 (rev-5/grapa.py): todo del tubo 120×120×6,35 salvo el asiento
        gx0, gx1, gb, hs, tg = 20.0, 98.0, 68.0, 3*TP, T['t']   # D-87 (rev-5/grapa.py): grapa ½″ 75×80 y suplemento ¾″ 57,5×80, láser, SIN SOLDAR
        o.append(rect(37.5, ya, gx1, ya + hs, 'chapa corte'))
        o.append(rect(gx0, ya + hs, gx1, ya + hs + tg, 'chapa corte inv'))
        yt = ya + hs + tg
        o.append(rect(gb - 16, yt, gb + 16, yt + 4, 'arandela')); o.append(rect(gb - 16, yt + 4, gb + 16, yt + 17, 'hex'))
        o.append(rect(gb - 16, HP - 4, gb + 16, HP, 'arandela')); o.append(rect(gb - 16, HP - 20, gb + 16, HP - 4, 'hex'))
        o.append(rect(gb - 10, HP - 26, gb + 10, yt + 4, 'bulon'))
        o.append(f'\\draw[eje] {pt(gb,HP-32)}--{pt(gb,yt+24)};')
        o.append(f'\\draw[eje] {pt(0,-TS-12)}--{pt(0,ya+100)};')
        if detalle:
            o.append(cota((xa0, HP), (xa1, HP), -0.0001 - 2.6, f'{xa1-xa0:g}'))
            o.append(cota((xa0, ya), (xo, ya), 0.0001 + 2.3, f'{xo-xa0:.2f}'.rstrip('0').rstrip('.').replace('.', ',')))
            o.append(cota((xo, ya), (xi, ya), 0.0001 + 2.3, T['t_txt']))
            o.append(cota((xi, yb), (c0, yb), 0.0001 + 1.0, f'{c0-xi:g}'))
            o.append(cota((c0, yb), (c1, yb), 0.0001 + 1.0, f'{c1-c0:g}'))
            o.append(cota((gx0, yt), (xi + u['b'], yt), 0.0001 + 3.2, f"{xi + u['b'] - gx0:g}".replace('.', ',')))
            o.append(cota((gx0, yt), (37.5, yt), 0.0001 + 2.0, f'{37.5 - gx0:g}'.replace('.', ',')))
            o.append(cota((gb, HP), (xa1, HP), -0.0001 - 1.0, f'{xa1-gb:g}'))
            # cotas desde la cara interior de la chapa vertical (= cara del alma), para el CAD (Fede 11/12: el CAD quedó corrido 3)
            o.append(cota((xi, yt), (37.5, yt), 0.0001 + 4.4, f'{37.5 - xi:g}'.replace('.', ',') + ' (canto del suplemento)'))
            o.append(cota((xi, yt), (gb, yt), 0.0001 + 5.6, f'{gb - xi:g}'.replace('.', ',') + ' (eje del bulón)'))
            o.append(cota((xa1, ya), (xa1, ya + hs), -0.6, '19,05 (¾″)', 'right'))
            o.append(cota((xa1, ya + hs), (xa1, yt), -0.6, '12,7 (½″)', 'right'))
            L, R_ = -75, 122
            o.append(lbl((xo - 2, ya + 60), (L, ya + 75), T['chapa_txt']))
            o.append(lbl((xo - wo/3, ya + wo/3), (L, ya + 12), f'W7 · filete {wo}'))
            o.append(lbl((-44, HP - wp/3), (L, HP - 10), f'W6 · filete {wp}' + T['w6_txt']))
            o.append(lbl((xi + 3.5, yb + 56), (L, yb + 92), 'UPN 140 (cinta), en trazos'))
            o.append(lbl((gb + 16, yt + 12), (R_, yt + 30), T['bulon_txt']))
            o.append(lbl((80, ya + hs + 8), (R_, ya + hs + 6), 'grapa ½″ 78×64, láser (P9), soldada a P10\\\\pasa 15,5 sobre el ala, luz 3,9 (ala al 8 \\%)'))
            o.append(lbl((85, ya + 8), (R_, ya - 12), 'suplemento ¾″ 60,5×80, láser (P10)\\\\2 filetes 8 con la grapa (vista lateral)'))
            o.append(lbl((c0 + 10, ya + TP/2), (L, ya - 10), 'calce 20×180×6,35 · W8, W9 filete 5'))
            o.append(lbl((xa1 - 4, HP + t/2), (R_, HP - 22), T['asiento_txt']))
        return '\n'.join(x for x in o if x)
    # bulón horizontal a SUBE sobre el ala de la UPN
    yB = yb + SUBE; ar = 6.35 if T['arandela'] else 4
    L0 = xo - ar
    o.append(rect(L0, yB - (42 if T['arandela'] else 18), xo, yB + (42 if T['arandela'] else 18), 'arandela'))
    o.append(rect(L0 - 13, yB - 15, L0, yB + 15, 'hex'))
    xn = xw + u['tw']
    if not T.get('grapa'): o.append(rect(xn, yB - 18, xn + 4, yB + 18, 'arandela'))
    if not T.get('grapa'): o.append(rect(L0, yB - 10, xn + 4 + 16 + 6, yB + 10, 'bulon'))
    if not T.get('grapa'): o.append(rect(xn + 4, yB - 15, xn + 4 + 16, yB + 15, 'hex'))
    if not T.get('grapa'): o.append(f'\\draw[eje] {pt(L0-22,yB)}--{pt(xn+30,yB)};')
    o.append(f'\\draw[eje] {pt(0,-TS-12)}--{pt(0,ya+100)};')
    if detalle and not T.get('grapa'):
        # Detalle A: cotas finas y rótulos de la cabeza del apoyo
        o.append(cota((xa0, HP), (xa1, HP), -0.0001 - 1.0, f'{xa1-xa0:g}'))
        o.append(cota((xa0, ya), (xo, ya), 0.0001 + 2.3, f'{xo-xa0:.2f}'.rstrip('0').rstrip('.').replace('.', ',')))
        o.append(cota((xo, ya), (xi, ya), 0.0001 + 2.3, T['t_txt']))
        o.append(cota((xi, yb), (c0, yb), 0.0001 + 1.0, f'{c0-xi:g}'))
        o.append(cota((c0, yb), (c1, yb), 0.0001 + 1.0, f'{c1-c0:g}'))
        o.append(cota((xa1, HP), (xa1, ya), -0.6, T['t_txt'], 'right'))
        o.append(cota((c1, ya), (c1, yb), -0.0001 - 1.6, '6,35', 'right'))
        o.append(cota((xo, ya), (xo, yB), 0.0001 + 2.6, '50'))
        L, R = -75, 55
        o.append(lbl((xo - 2, ya + 60), (L, ya + 75), T['chapa_txt']))
        o.append(lbl((L0 - 13, yB + 8), (L, yB + 6), T['bulon_txt']))
        o.append(lbl((xo - wo/3, ya + wo/3), (L, ya + 12), f'W7 · filete {wo}'))
        o.append(lbl((-44, HP - wp/3), (L, HP - 10), f'W6 · filete {wp}' + T['w6_txt']))
        o.append(lbl((xi + 3.5, yb + 56), (R, yb + 62), 'UPN 140 (cinta), en trazos'))
        o.append(lbl((xi + 1.7, ya + 1.7), (R, ya + 52), f'W8 · filete {wi}: la UPN apoya\\\\sobre el calce y no lo toca'))
        o.append(lbl((c0 + 10, ya + TP/2), (R, ya + 32), 'calce 20×180×6,35' + ('' if T['calce_ok'] else ' (PROPUESTA)')))
        o.append(lbl((c1 + 1.7, ya + 1.7), (R, ya + 14), 'W9 · filete 5'))
        o.append(lbl((xa1 - 4, HP + t/2), (R, HP - 6), T['asiento_txt']))
        return '\n'.join(x for x in o if x)
    # cotas (desde bordes de pieza)
    o.append(cota((-40, 0), (40, 0), -0.0001 - 3.0, '80'))
    o.append(cota((xo, ya), (xo, ya + 80), 0.0001 + 1.0, '80'))
    o.append(cota((-40, 0), (-40, HP), 0.0001 + 2.4, f'{HP:.1f}'.replace('.', ',')))
    o.append(f'\\draw[sg/fina,dashed] {pt((xa0+xa1)/2 - 8, ya + 25)} circle ({f(72*S)});')
    o.append(f'\\node[rotulo,font=\\bfseries\\small] at {pt(-95, ya + 95)} {{A}};')
    # rótulos: piezas a la izquierda, soldaduras a la derecha; flechas sin cruzar texto
    L, R = -150, 120
    o.append(lbl((-60, 40), (L, 130), 'cartela G10 (×2), ver pieza P6\\\\65×65×6,35, despunte 10, chaflán 32,5'))
    o.append(lbl((-10, -40), (L, -115), 'cubrejunta 50×150×6,35 (×2)\\\\60 sobre el TS, 90 sobre el poste'))
    o.append(lbl((-43, 2), (L, -14), 'W1 · filete 6 (perímetro)'))
    o.append(lbl((20, 88), (R, 125), 'W4/W5 · filete 5\\\\(contorno de la cubrejunta)'))
    o.append(lbl((60, 32), (R, 70), 'W3 · filete 5 doble\\\\(cartela–poste)'))
    o.append(lbl((85, 2.5), (R, 30), 'W2 · filete 5 doble\\\\(cartela–TS)'))
    o.append(lbl((45, HP + 40), (R, HP + 40), 'cabeza del apoyo:\\\\ver detalle A'))
    return '\n'.join(x for x in o if x)

def detalle(T):
    """Detalle A: la cabeza del apoyo ampliada (asiento, chapa vertical, calce, UPN, bulón y filetes W6–W9)."""
    global S
    s0 = S; S = 0.085
    t = T['t']; ya = HP + t
    x0, x1, y0, y1 = (-62, 45, HP - 14, ya + TP + 65) if not T.get('grapa') else (-62, 108, HP - 30, ya + 60)
    body = corte(T, detalle=True)
    out = (f'\\begin{{scope}}\\clip {pt(x0,y0)} rectangle {pt(x1,y1)};\n' + '\n'.join(
        l for l in body.split('\n') if 'rotulo' not in l and 'sgcota' not in l and 'Stealth' not in l) + '\n\\end{scope}\n'
        + '\n'.join(l for l in body.split('\n') if 'rotulo' in l or 'sgcota' in l or 'Stealth' in l)
        + f'\n\\draw[sg/fina,dashed] {pt(x0,y0)} rectangle {pt(x1,y1)};')
    S = s0
    return out

def lateral(T):
    """Vista lateral (mirando a lo largo del TS, desde el lado de la UPN)."""
    t = T['t']; ya = HP + t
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
    if T.get('grapa'):
        yg = ya + 3*TP + T['t']
        ys = ya + 3*TP
        o.append(rect(-40, ya, 40, ys, 'chapa vista')); o.append(rect(-32, ys, 32, yg, 'chapa vista'))   # suplemento 80, grapa 64
        for s_ in (1, -1):                                           # W10: filetes 8 grapa–suplemento, en el rincón de 8
            o.append(tri((32*s_, ys), (40*s_, ys), (32*s_, ys + 8)))
        o.append(simb2553([(37, ys + 2.5)], (112, ys + 30), 'z8', '60,5 · W10 (los 2 laterales)', largo=44))
        o.append(rect(-16, yg, 16, yg + 17, 'hex')); o.append(f'\\draw[eje] {pt(0,HP-30)}--{pt(0,ya+60)};')
        o.append(cota((-32, yg), (32, yg), 1.2, '64'))
        o.append(cota((-100, yg), (-32, yg), 1.2, '68'))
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
    if T['bulones_x']: o.append(cota((100, ya), (100, yB), -0.0001 - 0.6, '50'))
    if T.get('grapa'): pass
    elif len(T['bulones_x']) == 2:
        o.append(cota((-60, yB), (60, yB), 0.75, '120'))
        o.append(cota((-100, yB), (-60, yB), 0.75, '40'))
    else:
        o.append(cota((-T['colisa']/2, yB), (T['colisa']/2, yB), 0.75, f'{T["colisa"]:g}'))
        o.append(cota((-100, yB), (-T['colisa']/2, yB), 0.75, f'{100 - T["colisa"]/2:g}'))
    o.append(lbl((-90, ya + 30), (-170, ya + 125), 'chapa vertical (de frente)' + (f'\\\\colisa 22×{T["colisa"]:g} centrada' if T['colisa'] else ('\\\\sin agujeros (grapa, D-87)' if T.get('grapa') else '\\\\2 agujeros Ø22'))))
    o.append(lbl((-70, ya + 3), (-170, ya - 25), 'calce 180 (delante)'))
    o.append(lbl((-30, 120), (-170, 140), 'poste 80×80×6,35'))
    o.append(lbl((-43, 40), (-170, 60), 'cubrejunta (de canto)'))
    o.append(lbl((-30, -40), (-170, -45), 'TS 80×80×6,35 (corte)'))
    return '\n'.join(o)

CALCE = (-9.5, 10.5)                              # STEP 10/12: z de −10,5 a +9,5 (x = −z), a 15 de la cara interior de la chapa
DESL = dict(nombre='Apoyo deslizante (20)', t=12.7, t_txt='12,7', asiento_x=(-47, 47), w_in=5, w_out=5, w_poste=5,
            calce=CALCE, calce_ok=True, arandela=True, bulones_x=[0], colisa=50, w6_txt='\\\\(4 caras planas × 54,6)',
            asiento_txt='asiento 94×200×½″ (D-75)', chapa_txt='chapa vertical 80×200×½″ (D-75)',
            bulon_txt='1 M20×60 4.6 sin pretensar (D-82)\\\\arandela redonda Ø84×6,35 sobre la colisa (D-85)')
DESLB = dict(nombre='Opción B · apoyo deslizante (20) con grapa ½″ soldada al suplemento ¾″ (D-87, STEP UCP 11/12 con borde a 98)', t=12.7, t_txt='12,7', asiento_x=(-50, 98), w_in=5, w_out=5, w_poste=5,
            calce=CALCE, calce_ok=True, arandela=False, bulones_x=[], colisa=None, grapa=True, w6_txt='\\\\(4 caras planas × 54,6)',
            asiento_txt='asiento 148×200×½″ (láser)', chapa_txt='chapa vertical 80×200×½″, sin agujeros',
            bulon_txt='1 M20×75 ISO 7412 10.9 pretensado\\\\tuerca ISO 4775, 2 arandelas ISO 7416\\\\a 30 del borde (1,5 d)')
FIJO = dict(nombre='Apoyo fijo (2, extremo H: M306/M308)', t=12.7, t_txt='12,7', asiento_x=(-50, 50), w_in=5, w_out=6, w_poste=6,
            calce=CALCE, calce_ok=True, arandela=False, bulones_x=[-60, 60], colisa=None, w6_txt='\\\\en TODO el perímetro, sin cortar (D-69)',
            asiento_txt='asiento 100×200×½″', chapa_txt='chapa vertical 80×200×½″ (D-75)',
            bulon_txt='2 M20×50 ISO 7412 10.9 pretensados a 0,7\\,$R_{p0,2}$ (D-71)\\\\agujeros Ø22; caras sin pintura')

TAB = {
 'DESL': r"""\begin{tabular}{@{}llll@{}}\toprule Pieza & Medidas [mm] & Material & Origen\\\midrule
Poste & 80×80×6,35, 190,95 sobre la cara del TS (D-75) & F-24 & tubo 80×80\\
Cartelas G10 (2) & 65×65×6,35, despunte 10, chaflán 32,5 & F-24 & tubo 120×120\\
Cubrejuntas (2) & 50×150×6,35 (60 sobre el TS, 90 sobre el poste) & F-24 & tubo 120×120\\
Asiento & 94×200×12,7 (½″), centrado en el poste (D-75) & F-24 & chapa láser\\
Chapa vertical & 80×200×12,7 (½″); cara exterior a 9,8 del borde del asiento; 1 colisa 22×50 centrada a 50 del asiento & F-24 & chapa láser\\
Calce & 20×180×6,35, a 15 de la cara interior de la chapa (10 del pie de W8) & F-24 & tubo 120×120\\
Arandela redonda & Ø84×6,35, agujero Ø22, sobre la colisa (D-85) & F-24 & tubo 120×120, láser\\
Bulón & 1 M20×60 4.6 + tuerca + arandela, sin pretensar (D-82) & 4.6 & comercial\\\bottomrule\end{tabular}""",
 'DESLB': r"""\begin{tabular}{@{}llll@{}}\toprule Pieza & Medidas [mm] & Material & Origen\\\midrule
Poste & 80×80×6,35, 190,95 sobre la cara del TS (D-75) & F-24 & tubo 80×80\\
Cartelas G10 (2) & 65×65×6,35, despunte 10, chaflán 32,5 & F-24 & tubo 120×120\\
Cubrejuntas (2) & 50×150×6,35 (60 sobre el TS, 90 sobre el poste) & F-24 & tubo 120×120\\
Asiento & 148×200×12,7 (½″): 50 hacia la chapa y 98 hacia la punta del ala (STEP UCP Móvil final + 3 por D-87); 1 agujero Ø22 a 30 del borde (1,5 d) (xd 68), centrado a lo largo & F-24 & chapa láser (única)\\
Chapa vertical & 80×200×12,7 (½″); cara exterior a 12,8 del borde del asiento; sin agujeros & F-24 & chapa láser\\
Calce & 20×180×6,35, a 15 de la cara interior de la chapa (10 del pie de W8) & F-24 & tubo 120×120\\
Suplemento & 60,5×80×19,05 (¾″), una pieza, agujero Ø22 a 30 del canto exterior; soldado a la grapa (W10); cara inferior sin pintura ($\mu$ = 0,30) & F-24 & chapa láser ¾″\\
Grapa & 78×64×12,7 (½″), agujero Ø22 a 30 del canto exterior y 32 de los laterales; pasa 15,5 sobre el ala con 3,9 de luz (ala al 8 \%); soldada al suplemento (W10) & F-24 & chapa láser ½″\\
Bulón & 1 M20×75 ISO 7412 10.9 + tuerca ISO 4775 + 2 arandelas ISO 7416 (CIRSOC 301 §A.3.2; largo por Shigley t.8-7, sobresale 4,55), pretensado a 0,7\,$R_{p0,2}$; apriete 52,45 & 10.9 & comercial\\\bottomrule\end{tabular}""",
 'FIJO': r"""\begin{tabular}{@{}llll@{}}\toprule Pieza & Medidas [mm] & Material & Origen\\\midrule
Poste & 80×80×6,35, 190,95 sobre la cara del TS (D-75) & F-24 & tubo 80×80\\
Cartelas G10 (2) & 65×65×6,35, despunte 10, chaflán 32,5 & F-24 & tubo 120×120\\
Cubrejuntas (2) & 50×150×6,35 (60 sobre el TS, 90 sobre el poste) & F-24 & tubo 120×120\\
Asiento & 100×200×12,7 (½″), centrado en el poste (STEP UCP Fijo final) & F-24 & chapa láser\\
Chapa vertical & 80×200×12,7 (½″); cara exterior a 12,8 del borde del asiento; 2 agujeros Ø22 a ±60 y 50 del asiento & F-24 & chapa láser\\
Calce & 20×180×6,35, a 15 de la cara interior de la chapa (10 del pie de W8) & F-24 & tubo 120×120\\
Bulones & 2 M20×50 ISO 7412 10.9 + tuerca ISO 4775 + 2 arandelas ISO 7416 (largo por Shigley t.8-7: apriete 27,7 + tuerca 18, sobresale 4,3), pretensados a 0,7\,$R_{p0,2}$ & 10.9 & comercial\\\bottomrule\end{tabular}""",
 'SOLD': r"""\begin{tabular}{@{}lllll@{}}\toprule N.º & Unión & Filete (cateto) [mm] & Largo & Nota\\\midrule
W1 & Poste – cara superior del TS & 6 & perímetro & \\
W2/W3 & Cartela – TS / cartela – poste & 5 doble & 55 / 55 & calidad especial en la punta (fatiga K3)\\
W4/W5 & Cubrejunta – TS / – poste & 5 & 50 + 2×47 / 2×90 & calidad especial en el fin de la cubrejunta\\
W6 & Asiento – poste & \textbf{deslizantes 5} (caras planas); \textbf{fijos 6 perimetral} & & fijo: sin cortar en las esquinas (D-69)\\
W7 & Chapa vertical – asiento, lado exterior & deslizantes 5; fijos 6 & 200 & ceja de 9,8\\
W8 & Chapa vertical – asiento, lado de la UPN & 5 & 200 & queda bajo el calce: la UPN no lo toca\\
W9 & Calce – asiento & 5 & 2 lados de 180 + 2 extremos de 20 (todo alrededor) & mínimo CIRSOC 301 t.J.2.4 para 6,35; soldar W8 antes\\\bottomrule\end{tabular}""",
}

def pagina(T, tab):
    return (f"\\section*{{{T['nombre']}}}\n\\begin{{center}}\n"
            "\\begin{tikzpicture}\n\\begin{scope}\n" + corte(T) + "\n\\node[font=\\bfseries\\small] at (0,"
            + f(385*S) + ") {Corte transversal (mirando a lo largo de la cinta)};\n\\end{scope}\n"
            "\\begin{scope}[xshift=15.0cm]\n" + lateral(T) + "\n\\node[font=\\bfseries\\small] at (0," + f(385*S)
            + ") {Vista lateral (desde la UPN)};\n\\end{scope}\n\\end{tikzpicture}\n\\end{center}\n"
            "\\clearpage\n\\section*{" + T['nombre'] + ": detalle A (cabeza del apoyo, ampliada)}\n\\begin{center}\n\\begin{tikzpicture}\n"
            + detalle(T) + "\n\\end{tikzpicture}\n\\end{center}\n\\vspace{2mm}\n{\\small " + TAB[tab] + "}\n\\clearpage\n")


def kbisel():
    """Opción 4 para F6: chapa vertical del deslizante con bisel en K (doble bisel, penetración completa), caso 352 de la
    ISO 5049-1 t.18 (K3). Escala grande: S_k cm/mm. Tres vistas: HOY (doble filete, 452 K4), preparación y soldada."""
    Sk = 0.21
    P = lambda x, y: f'({x*Sk:.2f},{y*Sk:.2f})'
    t, tal, g = 6.35, 1.0, 1.0                     # espesor, talón, luz de raíz
    b = (t - tal)/2                                # profundidad del bisel por lado: 2,675 (45°)
    o = []
    def base(x0):
        o.append(f'\\draw[chapa corte] {P(x0-14,-6.35)} rectangle {P(x0+14+t,0)};')
    # --- HOY: doble filete 5
    x0 = 0; base(x0)
    o.append(f'\\draw[chapa corte inv] {P(x0,0)} rectangle {P(x0+t,22)};')
    o.append(f'\\filldraw[soldadura] {P(x0,0)}--{P(x0-5,0)}--{P(x0,5)}--cycle; \\filldraw[soldadura] {P(x0+t,0)}--{P(x0+t+5,0)}--{P(x0+t,5)}--cycle;')
    o.append(f'\\node[font=\\small\\bfseries] at {P(x0+t/2,27)} {{HOY: doble filete 5}};')
    o.append(f'\\node[rotulo,align=center] at {P(x0+t/2,-11)} {{caso 452 · K4\\\\$\\sigma_D\\approx30$ MPa · F6 = 1,02}};')
    o.append(f'\\draw[red!70!black,line width=1.2pt] {P(x0+0.3,0.15)}--{P(x0+t-0.3,0.15)}; \\draw[sg/fina,red!70!black,-{{Stealth[length=3pt]}}] {P(x0-9,9)}--{P(x0+1,0.4)}; \\node[rotulo,anchor=east,text=red!70!black,align=right] at {P(x0-9,9)} {{raíz sin fundir\\\\(la muesca de K4)}};')
    # --- PREPARACIÓN
    x0 = 48; base(x0)
    o.append(f'\\filldraw[chapa corte inv] {P(x0,g+b)}--{P(x0+b,g)}--{P(x0+b+tal,g)}--{P(x0+t,g+b)}--{P(x0+t,22)}--{P(x0,22)}--cycle;')
    o.append(f'\\node[font=\\small\\bfseries] at {P(x0+t/2,27)} {{PREPARACIÓN (moladora)}};')
    o.append(cota((0,0),(0,0),0,'').replace('\\sgcota[]{0.00,0.00}{0.00,0.00}{0}{}',''))
    o.append(f'\\sgcota[]{{{(x0+b)*Sk:.2f},{(g)*Sk:.2f}}}{{{(x0+b+tal)*Sk:.2f},{(g)*Sk:.2f}}}{{-0.55}}{{talón 1}}')
    o.append(f'\\sgcota[]{{{(x0)*Sk:.2f},{0:.2f}}}{{{(x0)*Sk:.2f},{(g+b)*Sk:.2f}}}{{0.9}}{{2,7}}')
    o.append(f'\\node[rotulo,anchor=west] at {P(x0+t+2,g+b/2+1)} {{45° a cada lado}};')
    o.append(f'\\node[rotulo,anchor=west] at {P(x0+t+2,-2.5)} {{luz de raíz 0–1}};')
    o.append(f'\\node[rotulo,align=center] at {P(x0+t/2,-11)} {{bisel 45° × 2,7 por lado\\\\talón 1 · luz 0–1}};')
    # --- SOLDADA
    x0 = 96; base(x0)
    o.append(f'\\filldraw[chapa corte inv] {P(x0,g+b)}--{P(x0+b,g)}--{P(x0+b+tal,g)}--{P(x0+t,g+b)}--{P(x0+t,22)}--{P(x0,22)}--cycle;')
    o.append(f'\\filldraw[soldadura] {P(x0-3,0)}--{P(x0+t+3,0)}--{P(x0+t,g+b+3)}--{P(x0+t,g+b)}--{P(x0+b+tal,g)}--{P(x0+b,g)}--{P(x0,g+b)}--{P(x0,g+b+3)}--cycle;')
    o.append(f'\\node[font=\\small\\bfseries] at {P(x0+t/2,27)} {{PROPUESTA: bisel en K}};')
    o.append(f'\\node[rotulo,align=center] at {P(x0+t/2,-11)} {{caso 352 · K3 · penetración completa\\\\$\\sigma_D\\approx54{{,}}5$ MPa · F6 $\\approx$ 0,56}};')
    o.append(f'\\draw[sg/fina,-{{Stealth[length=3pt]}}] {P(x0-10,10)}--{P(x0-1.5,g+b+1.5)}; \\node[rotulo,anchor=east,align=right] at {P(x0-10,10)} {{filete de remate 3\\\\a los dos lados}};')
    return '\n'.join(o)

PAG_K = (r"""\section*{Opción 4 para F6: chapa vertical del deslizante con bisel en K (ISO 5049-1 t.18, caso 352, K3)}
\begin{center}\begin{tikzpicture}
""" + kbisel() + r"""
\end{tikzpicture}\end{center}
\noindent{\small \textbf{Qué es.} El borde inferior de la chapa vertical se bisela a 45° de los dos lados con moladora, dejando un talón de 1 mm, y se suelda de los dos lados hasta llenar el bisel (soldadura a tope en K, penetración completa), con un filete de remate chico de cada lado para que el pie no quede en muesca. Así la t.18 de la ISO 5049-1 la clasifica en el caso 352 (doble bisel continuo que une piezas a flexión y corte), grupo K3, en lugar del 452 (doble filete), K4.

\textbf{Qué exige la norma (ISO 5049-1 t.9, leída el 10/12).} Calidad normal: la parte sin fundir en la raíz no puede pasar de 3~mm ni de $0{,}2\,e$ (rige la menor): con $e=6{,}35$, \textbf{1,27~mm}. Por eso el talón de 1 y la luz de raíz de 0 a 1. Calidad especial (necesaria solo para el caso 252, K2): raíz repelada y vuelta a soldar, penetración completa y control de laminaciones de la chapa. Para K3 alcanza la calidad normal.

\textbf{Taller.} Bisel con moladora y disco de desbaste, guiado con una regla a 45°: 2,7~mm por lado en los 200~mm de cada chapa. Soldar alternando lados para no torcer la chapa; el primer pase de cada lado tiene que fundir el talón. Con solo inspección visual no se puede comprobar la raíz: se recomienda una probeta de procedimiento cortada y atacada (macrografía) antes de producir las 20.

\textbf{Efecto en el cálculo.} F6: de 1,02 a $\approx0{,}56$ (t.21, clase C, K3 con $\kappa=-0{,}48$). S12 pasa a soldadura en K de calidad normal (t.10 fila 2: 140 / 160 / 180~MPa), con más resistencia que los filetes. F5 (filete) deja de existir. Lo demás no cambia. \textbf{A confirmar por el responsable.}}
\clearpage
""")

DOC = r"""\documentclass[10pt]{article}
\usepackage[a4paper,landscape,margin=1.2cm,top=1.6cm]{geometry}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage[spanish]{babel}
\usepackage{graphicx,booktabs,xcolor,fancyhdr,amsmath,newunicodechar}\newunicodechar{″}{\ensuremath{^{\prime\prime}}}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{Ø}{\O}
\usepackage{shigley-tikz}
\definecolor{laurus}{HTML}{0A6836}
\pagestyle{fancy}\fancyhf{}
\lhead{\includegraphics[height=0.55cm]{laurus-logo-sin-bajada.pdf}\quad\small Nómade · Scrapper · Unión cinta–puente: detalles (esquema, no es plano)}
\rhead{\small 10 dic 2026 · Rev. 5 · a verificar}\cfoot{\small\thepage}
\renewcommand{\headrulewidth}{0.6pt}
\begin{document}
\noindent{\small\textbf{CONTIENE SUPUESTOS A VERIFICAR:} geometría de los STEP UCP Fijo y Móvil del 10/12 (20:59) con las chapas de ½″ en los 22 apoyos y poste de 190,95 (D-75); bulón del deslizante sin pretensar (D-76). S-U11 (contacto UPN–chapa), S-U14 (peso en el centro del calce), S-U15 (holgura arandela–radio de la UPN), S-U16 (retroceso por el bulón), S-U17 (ancho efectivo). Cotas en mm desde bordes de pieza. Filetes con su cateto y numerados W1…W9. Calidad K3, inspección visual; acero F-24; electrodo E70. Memoria: rev-5.}
""" + pagina(DESL, 'DESL') + pagina(FIJO, 'FIJO') + r"""\section*{Tabla de soldaduras (los dos tipos)}
{\small """ + TAB['SOLD'] + r"""}

\medskip\noindent{\small Notas: 1) todo lo que esté en contacto o a $\le$ 2~mm se suelda, salvo las placas abulonadas (regla de taller). 2) Fijos: caras de contacto del par abulonado sin pintura ni óxido ($\mu = 0{,}30$, ISO 5049-1 t.12). 3) Deslizantes: bulón sin pretensar con arandela redonda Ø84×6,35 (D-85); el apriete lo define el responsable. 4) La UPN es de la cinta (tercero): se dibuja en trazos. 5) Filete N = cateto N~mm (garganta $a = 0{,}707\,N$).}
\end{document}
"""

SOLD_B = r"""\begin{tabular}{@{}lllll@{}}\toprule Soldadura & Une & Cateto [mm] & Largo & Nota\\\midrule
W6, W7, W8, W9 & como en la opción A & 5 & & sin cambios\\
W10 (2) & Grapa ½″ (64) – suplemento ¾″ (80), laterales & 8 (mín. t.J.2.4, una pasada) & 60,5 c/u & en taller, antes del montaje (Fede 11/12); G12 0,02, G12f 0,04\\\bottomrule\end{tabular}"""
DOC_B = (r"""\documentclass[10pt]{article}
\usepackage[a4paper,landscape,margin=1.2cm,top=1.6cm]{geometry}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage[spanish]{babel}
\usepackage{graphicx,booktabs,xcolor,fancyhdr,amsmath,newunicodechar}\newunicodechar{″}{\ensuremath{^{\prime\prime}}}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{Ø}{\O}
\usepackage{shigley-tikz}
\definecolor{laurus}{HTML}{0A6836}
\pagestyle{fancy}\fancyhf{}
\lhead{\includegraphics[height=0.55cm]{laurus-logo-sin-bajada.pdf}\quad\small Nómade · Scrapper · Unión cinta–puente: opción B, grapa (esquema, no es plano)}
\rhead{\small 11 dic 2026 · D-87 · a verificar}\cfoot{\small\thepage}
\renewcommand{\headrulewidth}{0.6pt}
\begin{document}
""" + r"""\noindent{\small\textbf{OPCIÓN B, ADOPTADA (D-87). CONTIENE SUPUESTOS A VERIFICAR:} caras de rozamiento sin pintura (S-U28); en los fijos, alma de la UPN sin pintura donde apoya la chapa (a confirmar). Geometría del STEP UCP 11/12 con el borde exterior a 98 (D-87, 1,5 d). Lo que no cambia (poste, chapa vertical, calce, cartelas, cubrejuntas) es igual a la opción A.}

""" + pagina(DESLB, 'DESLB') + r"""\section*{Soldaduras de la opción B}
{\small """ + SOLD_B + r"""}
\end{document}
""")

if __name__ == '__main__':
    logo = H.parents[1] / 'rev-4' / 'marca' / 'laurus-logo-sin-bajada.pdf'
    if logo.exists():
        shutil.copy(logo, H)
    (H / 'detalles-union-cinta-puente.tex').write_text(DOC, encoding='utf-8')
    for _ in range(2):
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'detalles-union-cinta-puente.tex'], cwd=H, capture_output=True, text=True)
    print('OK' if (H / 'detalles-union-cinta-puente.pdf').exists() and r.returncode == 0 else r.stdout[-1500:])
    (H / 'detalles-grapa.tex').write_text(DOC_B, encoding='utf-8')
    for _ in range(2):
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'detalles-grapa.tex'], cwd=H, capture_output=True, text=True)
    print('OK B' if (H / 'detalles-grapa.pdf').exists() and r.returncode == 0 else r.stdout[-1500:])
