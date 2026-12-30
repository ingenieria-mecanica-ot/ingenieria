"""Memoria (formato C) del nudo NS-9, punta del riel en voladizo, a partir de datos.json de calc.py.
Uso: python3 calc.py (corre el cálculo y llama a generar())."""
import os
import json, math, shutil, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
import base as B                                                   # noqa: E402
import verif as V                                                  # noqa: E402
from doc import Doc, fm, esc, al, paso, chequeo, estado, tabla     # noqa: E402
from memnudo import demanda, DN                                      # noqa: E402
from esquemas import diagramas, mohr, E, R                         # noqa: E402
from dibujos_u import tension_alto                                # noqa: E402

ARCHIVO = 'memoria-nudo-NS-9'
POS40 = 'RUEDA IZQ - CENTRO DERECHO'

NOMBRE = {
    'RAL.ala': 'Filetes R-AL--ala inferior (cota superior)',
    'RAL.alma': 'Filetes R-AL--alma (cota superior)',
    'RALA.flexion': 'Chapa R-ALA a flexión bajo la transversal',
    'SA.filete': 'Filete saliente--ala inferior',
    'RALA.filete': 'Filetes R-ALA--puntas de las alas',
    'TR.filete': 'Filete transversal--R-ALA',
    'HEB.wly': 'Alma del riel: fluencia local (J10.2)',
    'HEB.wlc': 'Alma del riel: aplastamiento (J10.3)',
    'HEB.flb': 'Ala del riel: flexión local (J10.1)',
}
NFAT = {
    'RAL.s': 'Filetes R-AL -- tensión normal (451, K4)',
    'RALAb.s': 'Chapa R-ALA en el pie del filete de la transversal (447, K4)',
    'RALA.s': 'Filetes R-ALA--alas -- tensión normal (451, K4)',
    'SA.s': 'Filete saliente--ala -- tensión normal (448, K4)',
    'RAL.t': 'Filetes R-AL -- corte',
    'HEB.s': 'Riel HEB en el nudo: extremo de R-ALA L100 (442, K4)',
    'TR.s': 'Filete transversal--R-ALA -- tensión normal (448, K4)',
    'SA.t': 'Filete saliente--ala -- corte',
    'RALA.t': 'Filetes R-ALA--alas -- corte',
    'TR.t': 'Filete transversal--R-ALA -- corte',
}
SUP_PORTADA = ('S-NS9-1 (cateto efectivo de R-ALA y R-AL), S-048 (corrimiento STEP--modelo), S-U08 (análisis directo), '
               'S-PN1 (estación del riel); interpretaciones I-NS9a a I-NS9e a aprobar.')


def comb(r):
    return f"{esc(r['pos'].title())}, LC~{r['lc']} (caso {r['caso']}, $\\nu = {fm(B.NU[r['caso']], 2)}$), nudo {r['nudo']}"


def vec(v, d=2):
    return '(' + ';\\ '.join(fm(x, d) for x in v) + ')'


# ---------------------------------------------------------------- símbolo ISO 2553 (sistema A)
def simb(p, q, izq, der, lado=1, alrededor=False, doble=False, L=70):
    """Flecha de q a p; línea de referencia llena desde q (hacia la derecha si lado=1), línea de identificación de
    trazos encima (se omite en el filete doble, simétrico); triángulo del filete del lado de la flecha (debajo de la
    línea llena); círculo en el quiebre si es todo alrededor; cateto a la izquierda del triángulo y largo a la derecha."""
    (px, py), (qx, qy) = p, q
    x2 = qx + lado * L
    o = [f"\\draw[sg/fina,-{{Stealth[length=3pt]}}] ({qx},{qy})--({px},{py});",
         f"\\draw[sg/fina] ({qx},{qy})--({x2},{qy});"]
    if not doble:
        o.append(f"\\draw[sg/fina,dash pattern=on 2pt off 1pt] ({qx},{qy + 6})--({x2},{qy + 6});")
    xt = qx + 32 if lado > 0 else x2 + 18
    o.append(f"\\filldraw[sg/fina,fill=white] ({xt},{qy})--({xt},{qy - 11})--({xt + 11},{qy})--cycle;" if not doble else
             f"\\filldraw[sg/fina,fill=white] ({xt},{qy})--({xt},{qy - 11})--({xt + 11},{qy})--cycle;"
             f"\\filldraw[sg/fina,fill=white] ({xt},{qy})--({xt},{qy + 11})--({xt + 11},{qy})--cycle;")
    if alrededor:
        o.append(f"\\draw[sg/fina] ({qx},{qy}) circle (4);")
    o.append(f"\\node[rotulo,anchor=north east,inner sep=0.5pt] at ({xt - 1},{qy - 1}) {{{izq}}};")
    o.append(f"\\node[rotulo,anchor=north west,inner sep=0.5pt] at ({xt + 12},{qy - 1}) {{{der}}};")
    return '\n'.join(o)


def figura(G):
    s = G['ths']; tg = math.tan(math.radians(s))
    u0, u1 = G['xs'] - G['lb'] / 2, G['xs'] + G['lb'] / 2
    yb = -200; du = tg * (yb + 60)
    elev = rf"""
\begin{{tikzpicture}}[x=0.034cm,y=0.034cm]
% riel del carro (macizo 2 1/4") y HEB 120 visto desde el interior del puente
\draw[sg/visible,fill=gray!15] (-200,60) rectangle (40,117.2);
\node[rotulo pieza] at (-90,88) {{riel del carro $\square$\,2\textonequarter$''$}};
\draw[perfil] (-200,-60) rectangle (131,60);
\fill[sgAcero!25] (-200,-49) rectangle (131,49);
\draw[sg/visible] (-200,49)--(131,49) (-200,-49)--(131,-49) (131,-60)--(131,60);
\draw[sg/visible,fill=white] (-200,-64) -- (-204,-30) -- (-196,0) -- (-204,30) -- (-200,64) -- (-208,64) -- (-208,-64) -- cycle;
\node[rotulo pieza] at (-130,-30) {{HEB 120}};
% R-ALA L100 (vista) y R-AL oculto detrás
\draw[chapa vista] (-50,-47) rectangle (50,47);
\draw[sg/oculta] (-3.2,-47)--(-3.2,47) (3.2,-47)--(3.2,47);
% transversal 80x80x6,35 (cortada, llega hacia el observador)
\draw[chapa corte] (-40,-40) rectangle (40,40);
\draw[sg/visible,fill=white] (-33.65,-33.65) rectangle (33.65,33.65);
\node[rotulo pieza,align=center] at (0,20) {{transversal}};
\node[rotulo pieza,align=center] at (0,-20) {{80$\times$80}};
% saliente 50x50x4.75 bajo el ala inferior
\draw[perfil] ({u0},-60)--({u1},-60)--({u1 + du},{yb})--({u0 + du},{yb})--cycle;
\draw[sg/visible,fill=white] ({u0 + du - 2},{yb}) -- ({u0 + du + 10},{yb - 4}) -- ({u0 + du + 25},{yb + 3}) -- ({u1 + du + 2},{yb}) -- ({u1 + du + 2},{yb - 8}) -- ({u0 + du - 2},{yb - 8}) -- cycle;
\node[rotulo pieza,rotate={90 - s}] at ({G['xs'] + tg * -70 - 6},-130) {{saliente 50$\times$50}};
% ejes y punto de trabajo
\draw[eje] (-215,0)--(150,0);
\draw[eje] ({tg * -44},-44)--({tg * (yb - 10)},{yb - 10});
\fill (0,0) circle (1.6);
\node[rotulo,anchor=north west] at (2,-1) {{PT}};
% cotas (desde bordes de pieza y el punto de trabajo)
\draw[ext] (131,62)--(131,140) (0,120)--(0,140);
\draw[cota] (0,135)--(131,135) node[midway,txtcota] {{131}};
\draw[ext] (-50,-62)--(-50,-75) (50,-62)--(50,-75);
\draw[cota] (-50,-70)--(50,-70) node[pos=0.86,txtcota] {{100}};
\draw[ext] (-52,47)--(-75,47) (-52,-47)--(-75,-47);
\draw[cota] (-70,-47)--(-70,47) node[pos=0.3,txtcota] {{94}};
\draw[ext] ({u1},-62)--({u1},-100) (131,-62)--(131,-100);
\draw[cota] ({u1},-95)--(131,-95) node[midway,txtcota] {{{fm(G['borde_s'], 1)}}};
\draw[cota] ({u0},-85)--({u1},-85);
\node[txtcota,anchor=east] at ({u0 - 2},-85) {{$l_b$ = {fm(G['lb'], 1)}}};
\draw[sg/fina] (0,-60)--(0,-175);
\draw[sg/fina] (0,-165) arc[start angle=-90, end angle={-90 - s}, radius=165];
\node[rotulo,anchor=west] at (2,-172) {{$\theta^s$ = {fm(s, 1)}°}};
% soldaduras (ISO 2553, sistema A)
{simb((u1 + 1, -62), (75, -150), 'z4,75', '', alrededor=True)}
{simb((40, 25), (165, 25), 'z6', '', alrededor=True, L=60)}
{simb((-30, -48), (-185, -115), 'z6', '100 (2 bordes)', L=110)}
\end{{tikzpicture}}"""
    cor = rf"""
\begin{{tikzpicture}}[x=0.034cm,y=0.034cm]
% HEB 120 cortado en el punto de trabajo (ala inferior, alma, ala superior)
\draw[perfil corte] (-60,49)--(60,49)--(60,60)--(-60,60)--cycle;
\draw[perfil corte] (-60,-60)--(60,-60)--(60,-49)--(-60,-49)--cycle;
\draw[perfil corte] (-3.25,-49) rectangle (3.25,49);
\node[rotulo pieza] at (32,0) {{HEB 120}};
% R-ALA (corte) y R-AL (corte, recortes de 11 a 45° junto al alma)
\draw[chapa corte] (-66.35,-47) rectangle (-60,47);
\draw[chapa corte inv] (-60,-47)--(-16.25,-47)--(-5.25,-36)--(-5.25,36)--(-16.25,47)--(-60,47)--cycle;
\node[rotulo pieza,fill=white] at (-33,22) {{R-AL}};
% transversal (corte longitudinal, paredes superior e inferior)
\draw[chapa corte] (-250,34.65) rectangle (-67.35,40);
\draw[chapa corte] (-250,-40) rectangle (-67.35,-34.65);
\draw[sg/visible,fill=white] (-250,-44) -- (-254,-10) -- (-246,10) -- (-254,44) -- (-260,44) -- (-260,-44) -- cycle;
\node[rotulo pieza] at (-160,15) {{transversal 80$\times$80$\times$6,35}};
% saliente (visto) bajo el ala, centrado en el alma
\draw[perfil] (-25,-60) rectangle (25,-190);
\draw[sg/oculta] (-20.25,-60)--(-20.25,-190) (20.25,-60)--(20.25,-190);
\draw[sg/visible,fill=white] (-29,-190) -- (-10,-194) -- (10,-186) -- (29,-190) -- (29,-198) -- (-29,-198) -- cycle;
\node[rotulo pieza,rotate=90] at (-11,-130) {{saliente}};
% filetes
\sgfilete{{-60,47}}{{90}}{{180}}{{6}} \sgfilete{{-60,-47}}{{270}}{{180}}{{6}}
\sgfilete{{-66.35,40}}{{90}}{{180}}{{6}} \sgfilete{{-66.35,-40}}{{270}}{{180}}{{6}}
\sgfilete{{-25,-60}}{{180}}{{270}}{{4.75}} \sgfilete{{25,-60}}{{0}}{{270}}{{4.75}}
% ejes
\draw[eje] (0,75)--(0,-205);
\draw[eje] (-245,0)--(-70,0);
% cotas
\draw[ext] (-60,62)--(-60,95) (60,62)--(60,95);
\draw[cota] (-60,90)--(60,90) node[midway,txtcota] {{120}};
\draw[ext] (-66.35,49)--(-66.35,125) (0,62)--(0,125);
\draw[cota] (-66.35,118)--(0,118) node[midway,txtcota] {{66,4}};
\draw[ext] (62,60)--(95,60) (62,-60)--(95,-60);
\draw[cota] (90,-60)--(90,60) node[midway,txtcota] {{120}};
\draw[ext] (-252,40)--(-275,40) (-252,-40)--(-275,-40);
\draw[cota] (-270,-40)--(-270,40) node[midway,txtcota] {{80}};
\draw[ext] (-25,-192)--(-25,-215) (25,-192)--(25,-215);
\draw[cota] (-25,-210)--(25,-210) node[midway,txtcota] {{50}};
% símbolos ISO 2553
{simb((-62, -50), (-185, -110), 'z6', '100', L=75)}
{simb((-70, 42), (-235, 90), 'z6', '', alrededor=True, L=55)}
{simb((-5.25, -30), (110, -100), 'z6', '72', doble=True, L=60)}
{simb((25, -62), (85, -160), 'z4,75', '', alrededor=True, L=65)}
\end{{tikzpicture}}"""
    return rf"""
\begin{{figure}}[H]\centering
{elev}
\caption{{Vista desde el interior del puente (plano del riel y la vertical): punta del HEB 120, chapa de cierre R-ALA L100, transversal cortada y saliente bajo el ala inferior. R-AL oculto detrás de la R-ALA (trazos). PT: punto de trabajo del modelo estructural. Cotas en mm (CAD).}}\label{{fig:elev}}
\end{{figure}}
\begin{{figure}}[H]\centering
{cor}
\caption{{Corte transversal por el punto de trabajo (lado interior del puente a la izquierda): R-ALA en el plano de las puntas de las alas, R-AL entre alma y alas, transversal sobre la R-ALA y saliente bajo el ala, centrado en el alma. Filetes en negro. Cotas en mm (CAD).}}\label{{fig:corte}}
\end{{figure}}
"""


def franja(x, G):
    """Franja de la R-ALA apoyada en los filetes: reacciones, corte y momento (mm, N). Cargas de p_RALAb."""
    L, Bt = G['hr'], G['Bt']; a = (L - Bt) / 2; N, M = x['Nn'], x['Mh']
    P1, P2, w = N / 4 - M / Bt, N / 4 + M / Bt, N / 2 / Bt
    R1 = (P1 * (L - a) + P2 * a + w * Bt * L / 2) / L
    Vd = [(0, R1), (a, R1), (a, R1 - P1), (L - a, R1 - P1 - w * Bt), (L - a, R1 - P1 - w * Bt - P2), (L, R1 - P1 - w * Bt - P2)]
    my = lambda y: R1 * y - (P1 * (y - a) + w * (y - a) ** 2 / 2 if y > a else 0) - (P2 * (y - L + a) if y > L - a else 0)
    Md = [(y, my(y) / 1e3) for y in sorted({0, L, *[a + Bt * k / 10 for k in range(11)]})]
    assert abs(max(abs(m) for _, m in Md) * 1e3 / x['Mu'] - 1) < .03, (max(abs(m) for _, m in Md), x['Mu'])
    return P1, P2, w, R1, Vd, Md


def franja_fig(x, G):
    P1, P2, w, R1, Vd, Md = franja(x, G); L = G['hr']; a = (L - G['Bt']) / 2; s = 1 if R1 >= 0 else -1; kn = lambda v: f'${abs(v) / 1e3:.1f}$'
    cg = [(0, kn(R1), s), (a, kn(P1), -1 if P1 > 0 else 1), (L - a, kn(P2), -1 if P2 > 0 else 1, 'izq'), (L, kn(P1 + P2 + w * G['Bt'] - R1), s)]
    return diagramas([('V', 'kN', [(y, v / 1e3) for y, v in Vd]), ('M', 'N\\,m', Md)], 8.5, 'franja R-ALA', viga=dict(apoyo=None, cargas=cg, nombre=rf'$w={w:.0f}$\,N/mm'), todos=False)


def fil_fig(q, rect=None, sep=None, L=None):
    """Grupo de filetes en planta (rojo): contorno rectangular (b, h) o dos líneas de largo L separadas sep."""
    b, h = rect or (L, sep); e = E(3.6, -b * .9, b * .9, 'grupo de filetes')
    if rect: e.rec(-b / 2, -h / 2, b / 2, h / 2, e='line width=2pt', c=R)
    else:
        e.rec(-b / 2, -h / 2, b / 2, h / 2, f='fill=black!6', e='thin')
        for s in (1, -1): e.linea((-b / 2, s * h / 2), (b / 2, s * h / 2), e='line width=2pt', c=R)
    return e.cota((-b / 2, -h / 2), (b / 2, -h / 2), f'${b:.0f}$', -.35).tex(0, h / 2 + .12 / e.k, f'${q:.0f}$ N/mm', 'south', R).out()


# ---------------------------------------------------------------- pasos por chequeo
def limpio(r, phi):
    nu = B.NU[r['caso']]; u0 = r['dcr'] * phi
    return paso('Factor de seguridad global limpio', al(
        rf"U_0 &= U\,\phi = {fm(r['dcr'],3)}\cdot{fm(phi,2)} = {fm(u0,3)},\quad n = \frac{{\nu}}{{U_0}} = \frac{{{fm(nu,2)}}}{{{fm(u0,3)}}} = \boxed{{{fm(nu/u0,1) if u0 else '\\infty'}}}"),
        'Decisión interna D-66', 'Resistencia sin $\\phi$ sobre esfuerzo sin $\\nu$.')


def pasos_fil(r, tit, eq, ref, exp='', fig=None):
    x = r['res']
    out = [paso(tit, al(*eq), ref, exp, fig)]
    for t, e, rf_, ex in V.pasos_filete(x, '', '', '', r['caso'])[1:]:
        e = [l.replace(r'a &= 0{,}707\,h', r'a &= 0{,}707\,h = 0{,}707\cdot' + fm(x['h'], 2)) for l in e]
        out.append(paso(t, al(*e), rf_, ex))
    return out


def p_SA(r, G):
    x = r['res']; F = np.array(x['F']) / 1e3; M = np.array(x['M']) / 1e6
    L = 2 * (G['lb'] + G['Bs'])
    return pasos_fil(r, 'Grupo de filetes del saliente', [
        rf"F &= {vec(F)}\kN \quad(\text{{ejes globales}})", rf"M &= {vec(M, 3)}\kNm \quad(\text{{en el baricentro del grupo}})",
        rf"L_w &= 2\,(l_b + B^{{s}}) = 2\,({fm(G['lb'],2)} + {fm(G['Bs'],0)}) = {fm(L,1)}\mm",
        rf"\vec q(\vec r) &= \frac{{\vec F}}{{L_w}} + \left(\mathbf K^{{-1}}\vec M\right)\times\vec r",
        rf"\mathbf K &= \textstyle\sum (r^2\mathbf I - \vec r\,\vec r^{{\,T}})\,\Delta s \quad(\vec r\text{{: desde el baricentro}})",
        rf"q_{{\max}} &= \boxed{{{fm(x['q'],0)}\,\mathrm{{N/mm}}}}\quad(\times\nu)"],
        'Manual AISC, método elástico (Decisión interna D-105)',
        'Acciones del extremo del saliente trasladadas del punto de trabajo al pie del saliente sobre el ala.', fil_fig(x['q'], (G['lb'], G['Bs'])))


def p_TR(r, G):
    x = r['res']; F = np.array(x['F']) / 1e3; M = np.array(x['M']) / 1e6
    return pasos_fil(r, 'Grupo de filetes de la transversal', [
        rf"F &= {vec(F)}\kN \quad(\text{{ejes globales}})", rf"M &= {vec(M, 3)}\kNm \quad(\text{{en el baricentro del grupo}})",
        rf"L_w &= 4\,B^{{t}} = 4\cdot{fm(G['Bt'],0)} = {fm(4*G['Bt'],0)}\mm",
        rf"q_{{\max}} &= \boxed{{{fm(x['q'],0)}\,\mathrm{{N/mm}}}}\quad(\times\nu)"],
        'Manual AISC, método elástico (Decisión interna D-105)',
        f"Acciones del extremo de la transversal trasladadas {fm(G['eT'],1)}~mm del punto de trabajo a la cara de la R-ALA; mismo campo $\\vec q$ que el saliente.", DN.perimetral(x['q'], int(G['Bt'])))


def p_RALAf(r, G):
    x = r['res']; F = np.array(x['F']) / 1e3; M = np.array(x['M']) / 1e6
    return pasos_fil(r, 'Grupo de filetes de la R-ALA', [
        rf"F &= {vec(F)}\kN \quad(\text{{ejes globales}})", rf"M &= {vec(M, 3)}\kNm \quad(\text{{en el baricentro del grupo}})",
        rf"L_w &= 2\,L^{{R}} = 2\cdot{fm(G['Lr'],0)} = {fm(2*G['Lr'],0)}\mm,\quad \text{{líneas a }} y = \pm{fm(G['hr']/2,0)}\mm",
        rf"q_{{\max}} &= \boxed{{{fm(x['q'],0)}\,\mathrm{{N/mm}}}}\quad(\times\nu)"],
        'Manual AISC, método elástico; Interpretación I-NS9c',
        'Toda la acción de la transversal pasa por los dos filetes de la R-ALA a las puntas de las alas (sin el R-AL).', fil_fig(x['q'], sep=G['hr'], L=G['Lr']))


def p_RAL(r, G, ala):
    x = r['res']
    if ala:
        eq = [rf"F_n &= {fm(x['Fn']/1e3,2)}\kN \quad(\text{{componente vertical del saliente}})",
              rf"q &= \frac{{|F_n|}}{{2\,l_f^{{A}}}} = \frac{{{fm(abs(x['Fn']),0)}}}{{2\cdot{fm(G['lf'],2)}}} = \boxed{{{fm(x['q'],0)}\,\mathrm{{N/mm}}}}"]
        exp = 'Toda la componente del saliente normal al ala sube por el R-AL (doble filete contra el ala inferior).'
    else:
        eq = [rf"N^{{t}} &= {fm(x['N']/1e3,2)}\kN,\quad F_n = {fm(x['Fn']/1e3,2)}\kN",
              rf"q &= \frac{{\sqrt{{(N^{{t}})^2 + F_n^2}}}}{{2\,l_a^{{A}}}} = \frac{{{fm(math.hypot(x['N'], x['Fn']),0)}}}{{2\cdot{fm(G['la'],0)}}} = \boxed{{{fm(x['q'],0)}\,\mathrm{{N/mm}}}}"]
        exp = 'El axil de la transversal (normal al alma) y la componente vertical del saliente (a lo largo del filete) pasan juntos por el doble filete contra el alma.'
    return pasos_fil(r, 'Fuerza por unidad de largo', eq, 'Interpretación I-NS9c', exp, fil_fig(x['q'], sep=G['tr'], L=G['lf'] if ala else G['la']))


def p_RALAb(r, G):
    x = r['res']
    return [
        paso('Acciones sobre la chapa', al(rf"N^{{t}} &= {fm(x['Nn']/1e3,2)}\kN,\quad M_h = {fm(x['Mh']/1e6,3)}\kNm"),
             'Modelo estructural', 'Axil de la transversal (normal a la chapa) y su momento en el plano vertical, en la cara de la R-ALA.'),
        paso('Momento en la franja', al(
            rf"P_1,\,P_2 &= \frac{{N^{{t}}}}{{4}} \mp \frac{{M_h}}{{B^{{t}}}} \ \text{{a }} {fm((G['hr']-G['Bt'])/2,0)}\mm \text{{ de cada apoyo}},\quad w = \frac{{N^{{t}}/2}}{{B^{{t}}}}",
            rf"M_u &= \max|M(y)| = \boxed{{{fm(x['Mu']/1e3,1)}\,\mathrm{{N\,m}}}}"),
             'Interpretación I-NS9b',
             f"Franja de ancho $B^{{t}}$ simplemente apoyada en los filetes de las alas (luz {fm(G['hr'],0)}~mm), cargada por las paredes del tubo; sin el R-AL.",
             fig=franja_fig(x, G)),
        paso('Resistencia a flexión', al(
            rf"Z &= \frac{{B^{{t}}\,t_R^2}}{{4}} = {fm(x['Z'],0)}\mm^3,\quad 1{{,}}5\,S = 1{{,}}5\,\frac{{B^{{t}}\,t_R^2}}{{6}} = {fm(1.5*x['S'],0)}\mm^3",
            rf"\phi M_n &= 0{{,}}90\,F_y\,\min(Z;\,1{{,}}5S) = 0{{,}}90\cdot{fm(B.FY_F24,0)}\cdot{fm(min(x['Z'],1.5*x['S']),0)} = \boxed{{{fm(0.9*x['Mn']/1e3,1)}\,\mathrm{{N\,m}}}}",
            rf"U &= \frac{{M_u}}{{\phi M_n}} = \boxed{{{fm(x['dcr'],3)}}}\quad(\text{{sin }}\phi:\ {fm(x['dcr']*0.9,3)})"),
             'AISC 360-22 F11-1', 'Barra rectangular flexada alrededor del eje débil: no hay pandeo lateral (F11.2a).'),
        paso('Control ISO', al(rf"\sigma &= \frac{{M_u}}{{S}} = {fm(x['sig'],1)}\MPa,\quad U_{{ISO}} = \frac{{\sigma}}{{F_y}} = \boxed{{{fm(x['Uiso'],3)}}},\quad n = \frac{{\nu}}{{U_{{ISO}}}} = {fm(r['res']['nu']/x['Uiso'],1)}"),
             'ISO 5049-1 §5.3', 'Tensión elástica $\\times\\nu$ contra $F_y$ sin dividir (Decisión interna D-65).',
             tension_alto(100, 0, x['sig'], x['Mu'], 3.4)),
        paso('Estado de tensión en la cara traccionada', al(rf"\sigma_1 &= \sigma = {fm(x['sig'],1)}\MPa,\quad \sigma_2 = 0,\quad \tau_{{\max}} = \frac{{\sigma_1}}{{2}} = {fm(x['sig']/2,1)}\MPa"),
             'Shigley, 11.ª ed. SI, ec. 3-13 y 3-14', 'Flexión pura en la superficie: el corte ahí es nulo y la tensión es de un solo eje.', mohr(x['sig'], 0, ancho=4))]


def p_HEB(r, G, cual):
    x = r['res']; nu = B.NU[r['caso']]
    F = abs(x['signo'])
    ini = paso('Fuerza normal al ala', al(rf"F_n &= {fm(x['signo']/1e3,2)}\kN \quad(>0:\ \text{{el saliente empuja el ala; }}\times\nu)"),
               'Modelo estructural', 'Componente vertical de la fuerza del saliente sobre el nudo. El dibujo muestra el perfil con el ala cargada hacia arriba.', DN.alma(dict(x, R=F, Rk=-x['signo'], lb=G['lb'])))
    if cual == 'wly':
        eq = [rf"k &= t_f + r = {fm(G['tf'],0)} + {fm(G['r'],0)} = {fm(G['k'],0)}\mm",
              rf"R_n &= F_y\,t_w\,(2{{,}}5\,k + l_b) = {fm(B.FY_F24,0)}\cdot{fm(G['tw'],1)}\cdot(2{{,}}5\cdot{fm(G['k'],0)} + {fm(G['lb'],2)})/1000 = \boxed{{{fm(x['Rn']/1e3,1)}\kN}}",
              rf"U &= \frac{{|F_n|}}{{\phi R_n}} = \frac{{{fm(F/1e3,2)}}}{{1{{,}}00\cdot{fm(x['Rn']/1e3,1)}}} = \boxed{{{fm(x['dcr'],3)}}}"]
        ref = 'AISC 360-22 J10-3 ($\\phi = 1{,}00$); Interpretación I-NS9a'
        exp = f"Borde de la huella a {fm(G['borde_s'],1)}~mm del extremo del HEB, menos que $d$: se usa la ecuación de extremo."
    elif cual == 'wlc':
        eq = [rf"R_n &= 0{{,}}80\,t_w^2\left[1 + 3\frac{{l_b}}{{d}}\left(\frac{{t_w}}{{t_f}}\right)^{{1{{,}}5}}\right]\sqrt{{\frac{{E\,F_y\,t_f}}{{t_w}}}}\,Q_f = \boxed{{{fm(x['Rn']/1e3,1)}\kN}}",
              rf"U &= \frac{{\max(F_n,0)}}{{\phi R_n}} = \frac{{{fm(x['R']/1e3,2)}}}{{0{{,}}75\cdot{fm(x['Rn']/1e3,1)}}} = \boxed{{{fm(x['dcr'],3)}}}"]
        ref = 'AISC 360-22 J10-4 ($\\phi = 0{,}75$, $Q_f = 1$)'
        exp = f"Borde de la huella a {fm(G['borde_s'],1)}~mm del extremo, más que $d/2$; $l_b = {fm(G['lb'],2)}$, $d = {fm(G['d'],0)}$, $t_w = {fm(G['tw'],1)}$, $t_f = {fm(G['tf'],0)}$~mm."
    else:
        eq = [rf"R_n &= 6{{,}}25\,F_y\,t_f^2 = 6{{,}}25\cdot{fm(B.FY_F24,0)}\cdot{fm(G['tf'],0)}^2/1000 = \boxed{{{fm(x['Rn']/1e3,1)}\kN}}",
              rf"U &= \frac{{\max(-F_n,0)}}{{\phi R_n}} = \frac{{{fm(x['R']/1e3,2)}}}{{0{{,}}90\cdot{fm(x['Rn']/1e3,1)}}} = \boxed{{{fm(x['dcr'],3)}}}"]
        ref = 'AISC 360-22 J10-1 ($\\phi = 0{,}90$)'
        exp = (f"Ancho cargado {fm(G['Bs'],0)}~mm $> 0{{,}}15\\,b_f = {fm(0.15*G['bf'],0)}$~mm: aplica. "
               f"Distancia al extremo {fm(G['borde_s'],1)}~mm $> 10\\,t_f$: sin reducción.")
    return [ini, paso('Resistencia', al(*eq), ref, exp), limpio(r, x['phi'])]


def dem_cap(k, r):
    x = r['res']
    if k.startswith('HEB'):
        return f"{fm(x['R']/1e3,2)} kN", f"{fm(x['phi']*x['Rn']/1e3,1)} kN"
    if k == 'RALA.flexion':
        return f"{fm(x['Mu']/1e3,1)} N·m", f"{fm(0.9*x['Mn']/1e3,1)} N·m"
    return f"{fm(x['q'],0)} N/mm", f"{fm(x['phiRn'],0)} N/mm"


# ---------------------------------------------------------------- documento
FATIGA = os.environ.get('PUENTE_FATIGA') == '1'


def generar(carpeta):
    carpeta = Path(carpeta)
    D = json.load(open(carpeta / 'datos.json'))
    G, est, est35, fat, fat35 = D['G'], D['est'], D['est35'], D['fat'], D['fat35']
    orden = sorted(est.items(), key=lambda kv: -kv[1]['dcr'])
    forden = sorted(fat.items(), key=lambda kv: -kv[1]['dcr'])
    Ue, Uf = orden[0][1]['dcr'], (forden[0][1]['dcr'] if forden else 0)
    cic = B.ciclos()

    d = Doc('Nudo NS-9: punta del riel en voladizo', 'Puente recuperador Scrapper (Nómade)', 'Nudo NS-9, punta del riel',
            rev='2', fecha='22 de diciembre de 2026')
    d.contenido = 'union, pieza, fatiga'
    d.pre += '\\usepackage{shigley-tikz}\n'                     # estilos tipo plano de los esquemas (copiado por compilar)
    port = [(f"Resistencia estática (AISC 360-22 rige): {NOMBRE[orden[0][0]]}", Ue, Ue >= Uf)]
    for k, r in forden[:3]:
        port.append((f"Fatiga (ISO 5049-1 §7): {NFAT[k]}", r['dcr'], k == forden[0][0] and Uf > Ue))
    d.portada(port, 'AISC 360-22 (rige); ISO 5049-1:1994 (control)',
              'RISA-3D V28, con cilindros, contrapeso 35~kN', 'STEP del 7 dic 2026 y modelo estructural',
              'memorias/puente/nudos/I/calc.py', SUP_PORTADA)

    # 1 objeto
    d.add(r"""\section{Objeto, alcance y revisiones}
Se verifica a resistencia estática el nudo NS-9 del puente recuperador: la punta del riel HEB~120 en voladizo, donde llegan la transversal 80$\times$80$\times$6,35 y el saliente 50$\times$50$\times$4.75.

\begin{itemize}[nosep]
\item \textbf{Piezas:} chapa de cierre R-ALA L100 (6,35$\times$94$\times$100) entre las puntas de las alas, del lado interior; rigidizador R-AL (6,35) entre alma y alas, en el eje de la transversal; filetes de la transversal sobre la R-ALA y del saliente bajo el ala inferior.
\item \textbf{Modos de falla:} filetes (transversal--R-ALA, R-ALA--alas, R-AL--alma y ala, saliente--ala), flexión de la R-ALA, ala y alma del riel bajo el saliente (AISC 360-22 J10.1 a J10.4).
\item \textbf{No aplican:} el nudo no tiene bulones ni piezas roscadas; no hay corte, tracción, aplastamiento ni deslizamiento de bulones, barrido de rosca, separación ni distancias a borde de agujeros.
\item \textbf{Fuera del alcance:} las barras en su tramo libre (riel, transversal y saliente: memoria de barras del puente) y la verificación a fatiga.
\end{itemize}


Nudos del modelo estructural de este tipo (4): N396, N397 ($x = -10\,713$) y N398, N399 ($x = +10\,713$), $y = 2200$, $z = \pm750$.

\begin{table}[H]\centering\small\caption{Control de revisiones.}
\begin{tabular}{@{}llp{10cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 22 dic 2026 & Emisión.\\
1 & 22 dic 2026 & Emisión con las corridas V23 del modelo estructural.\\
2 & 22 dic 2026 & Emisión con la referencia de los tubos a la tabla~1 de IRAM-IAS U 500-2592.\\\bottomrule\end{tabular}\end{table}
""")
    # 2 normas
    d.add(r"\section{Normas y criterios de cálculo}" + "\n" + tabla('Norma & Cláusulas & Uso', [
        'ANSI/AISC 360-22 & B4.2, F11.1, F11.2, J2.2b, t.~J2.4, J2.4 (J2-4, t.~J2.5), J10.1--J10.4, J10.7 & Rige: resistencias (LRFD)',
        'Manual AISC (método elástico de grupos de filetes) & --- & Fuerza por unidad de largo en grupos de filetes (Decisión interna D-105)',
        'ISO 5049-1:1994 & §5.3, §6.1, t.~10 & Coeficientes $\\nu$ de las combinaciones y control estático',
        'IRAM-IAS U 500-2592 / U 500-42 & t.~1 / t.~1 & Tubos TE-20; chapas y perfil F-24'],
        '@{}p{3.4cm}p{5.2cm}p{6.4cm}@{}', 'Normas aplicadas.') + r"""
\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo llevan el coeficiente $\nu$ de la ISO (caso I 1,5; II 1,33; III 1,2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$; se informa también el uso sin $\phi$. ISO: tensión $\times\nu$ contra la resistencia sin dividir. Factor de seguridad global limpio $n = \nu/U_{ISO}$, o $n = \nu/(U\phi)$ donde la ISO no tiene control propio. \hfill\textit{Decisión interna D-65, D-66, D-97}
\item Esfuerzos de extremo de barra del modelo estructural, tal cual; cada chequeo usa una sola combinación y posición del carro (la de mayor relación), sin envolventes. \hfill\textit{Decisión interna D-46, D-68}
\item Corridas V28 del modelo (Decisión interna D-CR46), con 7 posiciones del carro. Cada chequeo usa una sola corrida; se informa la que gobierna.
\item Las tres barras conservan $N$, $V$, $T$ y $M$ de extremo (no son barras de alma). \hfill\textit{Decisión interna D-107}
\item Grupos de filetes por el método elástico. Electrodo E70 ($F_{EXX} = 480$~MPa). \hfill\textit{Decisión interna D-94, D-105}
\item Tensión del riel junto al extremo de la R-ALA: la mayor de las dos estaciones del modelo que encierran ese extremo, sin interpolar. \hfill\textit{Supuesto S-PN1}
\end{enumerate}

\textbf{Interpretaciones de este nudo}
""" + tabla('ID & Tema & Criterio adoptado & Estado', [
        r'I-NS9a & Distancia de la carga al extremo del riel (J10.1--J10.3) & Se mide desde el borde de la huella del saliente más cercano al extremo (117,9~mm $< d$): J10.2 con la ecuación de extremo J10-3; J10.1 sin reducción ($> 10t_f$); J10.3 con J10-4 ($> d/2$) & a aprobar',
        r'I-NS9b & Flexión de la R-ALA bajo la transversal & Franja de ancho $B^t = 80$ simplemente apoyada en los filetes de las alas (luz 94); $N^t/4$ en cada pared horizontal, $N^t/2$ uniforme en las verticales y $M_h$ como par de las paredes horizontales; sin el R-AL & a aprobar',
        r'I-NS9c & Reparto entre R-ALA y R-AL & Cada camino se verifica con todo lo que puede recibir: filetes de la R-ALA con toda la acción de la transversal; R-AL con todo el axil de la transversal y toda la componente vertical del saliente & a aprobar',
        r'I-NS9d & Cateto del filete del saliente & Limitado al espesor de la pared, 4,75~mm, por ser un filete a lo largo del borde del tubo (J2.2b(b)(1)) & a aprobar',
        r'I-NS9e & Pandeo lateral del alma (J10.4) y extremo libre (J10.7) & No aplican: el R-AL, soldado a las dos alas y al alma en la sección cargada, impide el desplazamiento relativo de las alas; la transversal y la R-ALA impiden el giro del extremo & a aprobar'],
        '@{}lp{3.2cm}p{8.6cm}l@{}', 'Interpretaciones (I-NN).', size='footnotesize'))

    # 3 datos
    mat = tabla('Pieza & Material & $F_y$ [MPa] & $F_u$ [MPa] & Origen', [
        'Transversal y saliente (tubos) & IRAM-IAS U 500-2592 TE-20 & 220 & 310 & Decisión interna D-119',
        'Riel HEB 120, R-ALA, R-AL & F-24 (IRAM-IAS U 500-42), $e \\le 16$~mm & 235 & 360 & Decisión interna D-94',
        'Metal de aporte & E70 & --- & 480 ($F_{EXX}$) & Decisión interna D-94'], '@{}p{3.8cm}p{4.3cm}ccp{2.8cm}@{}', 'Materiales.')
    geo = tabla('Pieza & Dato & Valor & Origen', [
        r'Riel HEB 120 ($^{H}$) & $d$, $b_f$, $t_w$, $t_f$, $r$ & 120; 120; 6,5; 11; 12~mm & CAD (corte del sólido)',
        r' & $k = t_f + r$ & 23~mm & Cálculo',
        r' & Voladizo más allá del punto de trabajo & 131~mm & CAD',
        r'Transversal ($^{t}$) & $B^{t}\times t^{t}$ & 80$\times$6,35~mm & CAD',
        r' & Cara de apoyo (R-ALA) desde el alma, $e^{t}$ & 66,4~mm & CAD',
        r'Saliente ($^{s}$) & $B^{s}\times t^{s}$; ángulo con la vertical $\theta^{s}$ & 50$\times$4,75~mm; 11,6° & CAD; modelo estructural',
        r' & Huella sobre el ala: $l_b \times B^{s}$ & 51,04$\times$50~mm & CAD',
        r' & Centro de la huella desde el PT; borde al extremo del HEB & $-12{,}3$~mm; 117,9~mm & CAD',
        r'R-ALA L100 ($^{R}$) & $L^{R}\times h^{R}\times t_R$ & 100$\times$94$\times$6,35~mm & CAD',
        r' & Plano de la cara interior (puntas de las alas) desde el alma & 60~mm & CAD',
        r'R-AL ($^{A}$) & Cantos: contra el alma $l_a^{A}$; contra cada ala $l_f^{A}$; recorte & 72; 43,75; 11$\times$45°~mm & CAD',
        r'Huelgos & R-ALA y R-AL contra alas y alma; transversal contra R-ALA & 2,0; 1,0~mm & CAD'],
        '@{}p{3cm}p{6.2cm}p{3.2cm}p{2.6cm}@{}', 'Geometría (STEP del 7 dic 2026, mm). Superíndice: pieza.', size='footnotesize')
    sold = tabla('Unión & Tipo & $h_{nom}$ & $h_{cál}$ & Largo & Tamaño AISC (J2.2b, t.~J2.4) & Origen', [
        r'Transversal--R-ALA & filete todo alrededor & 6 & 6 & 320 & mín. 5; máx. al espesor total (6,35) & Decisión interna D-94, D-102',
        r'Saliente--ala inferior & filete todo alrededor & 4,75 & 4,75 & 202,1 & mín. 3; máx. $t^s = 4{,}75$ & Interpretación I-NS9d',
        r'R-ALA--puntas de las alas & filete de esquina, 2 bordes & 6 & 4 & 2$\times$100 & mín. 5; máx. al espesor total & D-102; Supuesto S-NS9-1',
        r'R-AL--alma & doble filete & 6 & 4 & 2$\times$72 & mín. 5 & D-94; Supuesto S-NS9-1',
        r'R-AL--cada ala & doble filete & 6 & 4 & 2$\times$43,75 & mín. 5 & D-94; Supuesto S-NS9-1',
        r'R-AL--R-ALA & doble filete & 6 & --- & 2$\times$94 & mín. 5 & Regla de taller ($\le 2$~mm se suelda)'],
        '@{}p{2.7cm}p{2.4cm}ccc p{3cm}p{2.6cm}@{}', 'Soldaduras (mm). Los tamaños nominales cumplen los mínimos y máximos de AISC 360-22 J2.2b y t.~J2.4.', size='footnotesize')
    d.add(r"\section{Datos de entrada}" + "\n" +
          r"La geometría sale del STEP del CAD (7 dic 2026), medida sobre los sólidos y los contornos de las chapas. El STEP está corrido 56~mm respecto del modelo estructural: $|x_{RISA}| = |z_{STEP}| - 56$ \hfill\textit{Supuesto S-048}" + "\n\n"
          + mat + geo + figura(G) + sold)
    # nomenclatura
    d.add(r"\section{Nomenclatura}" + "\n" + tabla('Símbolo & Unidad & Significado & Origen', [
        r'$N$, $V$, $T$, $M$ & kN, kN·m & Axil ($>0$ compresión), corte, torsión y momento del extremo de barra & Modelo estructural',
        r'$\vec F$, $\vec M$ & kN, kN·m & Acción de la barra sobre el nudo, en ejes globales ($x$ luz, $y$ vertical, $z$ lateral) & Modelo estructural',
        r'$\nu$ & --- & Coeficiente de la combinación (1,5 / 1,33 / 1,2) & ISO 5049-1 t.~5',
        r'$d$, $b_f$, $t_w$, $t_f$, $r$, $k$ & mm & Altura, ancho de ala, espesores de alma y ala, radio de acuerdo y $t_f + r$ del HEB & CAD',
        r'$l_b$ & mm & Largo de apoyo del saliente sobre el ala, en la dirección del riel & CAD',
        r'$F_n$ & kN & Componente del saliente normal al ala ($>0$ empuja el ala) & Modelo estructural',
        r'$N^{t}$, $M_h$ & kN, kN·m & Axil de la transversal y su momento en el plano vertical, en la cara de la R-ALA & Modelo estructural',
        r'$B^{t}$, $B^{s}$, $t_R$ & mm & Lado de la transversal y del saliente; espesor de la R-ALA & CAD',
        r'$L_w$, $l_a^{A}$, $l_f^{A}$ & mm & Largo del grupo de filetes; cantos del R-AL & CAD',
        r'$h$, $a$ & mm & Cateto y garganta del filete ($a = 0{,}707h$) & Decisión interna D-94; Supuesto S-NS9-1',
        r'$q$ & N/mm & Fuerza por unidad de largo de filete & Cálculo',
        r'$Z$, $S$, $M_u$ & mm$^3$, N·m & Módulos plástico y elástico de la franja; momento requerido & Cálculo',
        r'$R_n$, $\phi$ & kN, --- & Resistencia nominal y factor de resistencia & AISC 360-22',
        r'$U$, DCR & --- & Relación demanda/capacidad & Cálculo',
        r'$n$ & --- & Factor de seguridad global limpio & Decisión interna D-66',
        ],
        '@{}p{3.2cm}p{1.6cm}p{7.2cm}p{3cm}@{}', 'Nomenclatura.'))
    # resumen
    filas = []
    for k, r in orden:
        de, ca = dem_cap(k, r)
        nm = NOMBRE[k]
        if k == orden[0][0]:
            nm = r'\textbf{' + nm + '}'
        filas.append(f"{nm} & {de} & {ca} & {fm(r['dcr'],2)} & {estado(r['dcr'])}")
    d.add(r"\section{Resumen de verificaciones}" + "\n" + r"\subsection{Resistencia estática}" + "\n" +
          tabla(r'Verificación & Demanda & Capacidad & DCR & Estado', filas, '@{}p{7.4cm}rrcc@{}',
                'Resumen estático (los 4 nudos juntos, el peor). Demanda $\\times\\nu$ contra $\\phi R_n$.', size='footnotesize')
          + r"Desglose de factores: carga con $\nu$ de la ISO ya incluido en las combinaciones; sin factores LRFD de carga ni cargas nocionales; análisis directo de la AISC en el modelo (Supuesto S-U08); $\phi$ de AISC 360-22 en cada resistencia. \hfill\textit{Decisión interna D-65, D-66}" + "\n")
    ff = []
    for k, r in forden:
        nm = NFAT[k]
        if k == forden[0][0]:
            nm = r'\textbf{' + nm + '}'
        ff.append(f"{nm} & {fm(r['smax'],1)} & {fm(r['sotro'],1)} & {fm(r['kappa'],2)} & {fm(r['cap'],1)} & {fm(r['dcr'],2)} & {fm(fat35[k]['dcr'],2)} & {estado(r['dcr'])}")
    if FATIGA: d.add(r"\subsection{Fatiga}" + "\n" + tabla(r'Punto (detalle) & $\sigma_{\max}$ & $\sigma_{otro}$ & $\kappa$ & adm. & DCR & DCR$_{35}$ & Estado', ff,
                                               '@{}p{6.2cm}rrrrccc@{}', 'Resumen de fatiga (servicio, MPa). Filetes: $\\sigma_\\perp$ contra $\\sigma_D$ (t.~21) y $\\tau_\\parallel$ contra $\\tau_D$ (t.~24); metal base: $\\sigma$ contra $\\sigma_D$.', size='footnotesize'))
    # demanda
    r0 = orden[0][1]
    ext = r0['ext']
    fil = [f"{nm} & {r0['nudo']} & " + ' & '.join(fm(v, 2 if i < 3 else 3) for i, v in enumerate(ext[k]))
           for k, nm in (('HEB', 'Riel HEB 120 (extremo J)'), ('TR', 'Transversal (extremo I o J)'), ('SA', 'Saliente (extremo I)'))]
    d.add(r"""\section{Demanda}
Los esfuerzos de cada barra en el extremo que llega al nudo salen del reporte del modelo estructural (fuerzas de extremo, ejes locales), tal cual. Para cada chequeo se recorren los 4 nudos, las 7 posiciones del carro y todas las combinaciones de la estática; se informa la combinación de mayor relación.

\begin{itemize}[nosep]
\item \textbf{Riel HEB:} extremo de la barra de 400~mm del voladizo. Su corte vertical llega al nudo y lo toma el saliente; el riel no carga ninguna soldadura del nudo.
\item \textbf{Transversal:} acción trasladada del punto de trabajo a la cara de la R-ALA (66,4~mm) para su filete, y al plano de las puntas de las alas (60~mm) para la R-ALA y sus filetes.
\item \textbf{Saliente:} acción trasladada por su eje hasta el pie sobre el ala inferior (60~mm bajo el eje del HEB). Su componente vertical $F_n$ carga el ala, el alma y el R-AL.
\item \textbf{Control de equilibrio:} la suma de las acciones de las tres barras sobre el nudo es nula en todas las combinaciones (residuo máximo """ + fm(D['resid'], 3) + r""" kN o kN·m: el modelo no aplica cargas en estos nudos).
\end{itemize}
""" + tabla(r'Barra & Nudo & $N$ & $V_y$ & $V_z$ & $T$ & $M_y$ & $M_z$', fil, '@{}p{4.4cm}lrrrrrr@{}',
            f"Esfuerzos de extremo de la combinación que gobierna la estática ({comb(r0)}); kN y kN·m, ejes locales del modelo.", size='footnotesize') + demanda(r0))
    # verificaciones
    d.add(r"\needspace{26\baselineskip}\section{Verificaciones de resistencia}" + "\n")
    for k, r in orden:
        de, ca = dem_cap(k, r)
        d.add(chequeo(esc(NOMBRE[k]), comb(r), de, ca, r['dcr']))
        if k == 'SA.filete':
            ps = p_SA(r, G)
        elif k == 'TR.filete':
            ps = p_TR(r, G)
        elif k == 'RALA.filete':
            ps = p_RALAf(r, G)
        elif k.startswith('RAL.'):
            ps = p_RAL(r, G, k == 'RAL.ala')
        elif k == 'RALA.flexion':
            ps = p_RALAb(r, G) + [limpio(r, 0.9)]
        else:
            ps = p_HEB(r, G, k.split('.')[1])
        for p in ps:
            d.add(p)
    # fatiga
    if FATIGA: d.add(r"\section{Verificación a fatiga}" + "\n" + r"Ciclos de diseño: $N = " + fm(cic['N'] / 1e6, 2) + r"\cdot10^6$ ($" + fm(cic['pasadas'] / 1e5, 2)
          + r"\cdot10^5$ pasadas del carro más $" + fm(cic['arranques'] / 1e6, 2) + r"\cdot10^6$ arranques del puente), clase de solicitación C (más de $6\cdot10^5$ ciclos). \hfill\textit{ISO 5049-1 §7.2.1; Decisión interna D-TR9}" + r"""

Para cada punto (cada punto de cada grupo de filetes, cada sección de la franja de la R-ALA y cada punta de ala del riel) se arma, para cada combinación del caso~I, la serie de tensiones de servicio en las 7 posiciones del carro (batch; rige la combinación de mayor DCR); el ciclo va del valor de mayor módulo al extremo opuesto de la misma serie: $\kappa = \sigma_{otro}/\sigma_{\max}$.
\begin{itemize}[nosep]
\item Filetes: $\sigma_\perp = q_\perp/a$ y $\tau_\parallel = q_\parallel/a$ del mismo campo $\vec q$ de la estática. R-AL con los mismos caminos de la Interpretación I-NS9c.
\item R-ALA: $\sigma = M(y)/S$ de la franja de la Interpretación I-NS9b, en el pie del filete de la transversal.
\item Riel: $\sigma = -N/A \pm M_z/S_z \pm M_y/S_y$ en las cuatro puntas de ala, estaciones 4 y 5 de la barra del voladizo (Supuesto S-PN1); $A = 3400\mm^2$, $S_z = 144\cdot10^3\mm^3$, $S_y = 52{,}9\cdot10^3\mm^3$ (catálogo del perfil).
\end{itemize}
""")
    for k, r in forden:
        d.add(chequeo(esc(NFAT[k]), f"{esc(r['pos'].title())}, LC~{r['lc']}, nudo {r['nudo']}", f"{fm(abs(r['smax']),1)} MPa", f"{fm(r['cap'],1)} MPa", r['dcr']))
        ref = 'ISO 5049-1 §7.3, t.~24 (clase C)' if k.endswith('.t') else f"ISO 5049-1 t.~18 n.º {r['det'].split(',')[0]}, t.~21 (clase C, {r['det'].split(', ')[1]}); techo $F_y/1{{,}}5$ (D-101)"
        d.add(paso('Ciclo y admisible', al(
            rf"\sigma_{{\max}} &= {fm(r['smax'],1)}\MPa,\quad \sigma_{{otro}} = {fm(r['sotro'],1)}\MPa,\quad \kappa = {fm(r['kappa'],3)}",
            rf"\text{{admisible}} &= {fm(r['cap'],1)}\MPa,\quad U = \frac{{|\sigma_{{\max}}|}}{{\text{{adm}}}} = \boxed{{{fm(r['dcr'],3)}}}"),
            ref, 'Tensiones de servicio (caso I $\\div\\,1{,}5$).'))
    # supuestos
    d.add(r"\section{Supuestos vigentes y pendientes}\label{sec:sup}" + "\n" + tabla('ID & Dato & Valor & Origen & Estado', [
        r'S-NS9-1 & Cateto efectivo de los filetes de R-ALA y R-AL & 6~mm nominal menos el huelgo de raíz de 2~mm del CAD: 4~mm & Decisión interna D-94, D-102 (cateto); CAD (huelgo) & a verificar',
        r'S-048 & Corrimiento STEP--modelo & 56~mm & Alineación de la columna extrema & a verificar',
        r'S-U08 & Análisis del modelo & Análisis directo de la AISC (0,8 EA, 0,8 $\tau_b$ EI), sin cargas nocionales & Modelo estructural & a verificar',
        r'S-PN1 & Tensión del riel en el extremo de una chapa & mayor de las dos estaciones vecinas & Sin interpolar & a definir',
        ],
        '@{}lp{4.2cm}p{4cm}p{3.6cm}l@{}', 'Supuestos vigentes.', size='footnotesize') + r"""
\textbf{Pendientes:} aprobación de las interpretaciones I-NS9a a I-NS9e; confirmación en los planos de taller de los catetos y del huelgo de la R-ALA y el R-AL (Supuesto S-NS9-1); revisión independiente.

\textbf{Referencias.} ANSI/AISC 360-22, \emph{Specification for Structural Steel Buildings}. AISC, \emph{Steel Construction Manual}, parte 8 (grupos de filetes, método elástico). ISO 5049-1:1994, \emph{Mobile equipment for continuous handling of bulk materials --- Part 1: Rules for the design of steel structures}. IRAM-IAS U 500-42:2000 y U 500-2592:2005.
""")
    (carpeta / 'salida').mkdir(exist_ok=True)
    return d.compilar(carpeta / 'salida', ARCHIVO)


if __name__ == '__main__':
    print(generar(AQUI))
