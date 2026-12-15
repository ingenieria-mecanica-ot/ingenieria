"""Arma la memoria de la UA-7 (brida BSR) en formato C a partir de resultados.json (calc.py). Uso: python3 memoria.py"""
import json, math, shutil, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
sys.path.insert(0, str(AQUI))
import calc as K  # noqa: E402
import base as B  # noqa: E402
from doc import Doc, fm, pc, paso, chequeo, tabla, estado, esc  # noqa: E402


def al(*lineas):
    """Bloque de ecuaciones alineadas; se achica solo si no entra en el ancho (0 cajas desbordadas)."""
    return (r"\par\vspace{3pt}\hspace*{1.4em}\adjustbox{max width=\dimexpr\linewidth-1.4em\relax}{$\displaystyle\begin{aligned}"
            + "\\\\[2pt]\n".join(lineas) + r"\end{aligned}$}\par\vspace{2pt}")

R = json.load(open(AQUI / 'resultados.json'))
E, E35, FT, FT35, G, J, CT = R['estatica'], R['estatica35'], R['fatiga'], R['fatiga35'], R['geo'], R['jer'], R['cte']
POS = {'IZQUIERDA': 'Izquierda', 'IZQUIERDA-CENTRO': 'Izquierda--centro', 'RUEDA DER - CENTRO IZQUIERDO': 'Rueda der.--centro izq.',
       'CENTRADO': 'Centrado', 'RUEDA IZQ - CENTRO DERECHO': 'Rueda izq.--centro der.', 'DERECHA-CENTRO': 'Derecha--centro',
       'DERECHA': 'Derecha'}
PHI = K.PHI


def comb(r):
    return f"{POS[r['pos']]}, LC~{r['lc']} (caso {r['caso']}), barra {r['barra']}, variante {r['var']}"


def kn(x, d=1):
    return fm(x / 1e3, d)


def nlimpio(r, phi):
    """Factor de seguridad global limpio (D-66): resistencia nominal / esfuerzo sin ν."""
    u = r['dcr'] * phi
    return r['nu'] / u if u > 0 else float('inf')


def cierre(r, phi):
    n = nlimpio(r, phi)
    ns = '\\infty' if n > 999 else fm(n, 1)
    return rf"U &= \boxed{{{fm(r['dcr'], 3)}}}\quad(\text{{sin }}\phi:\ {fm(r['dcr'] * phi, 3)});\quad n = \frac{{\nu}}{{U/\phi}} = {ns}"


# ------------------------------------------------------------------ esquemas TikZ
SC = 'x=0.34mm,y=0.34mm'


def simb(px, py, qx, qy, z, ambos=False, todo=False, txt='', izq=False):
    """Símbolo ISO 2553 (sistema A): flecha desde (px,py) al quiebre (qx,qy), línea de referencia llena + identificación
    de trazos, triángulo del filete del lado de la flecha (abajo) y, si ambos, también del lado opuesto; cateto z."""
    s = -1 if izq else 1
    L = 34
    o = [rf"\draw[sg/fina,-{{Stealth[length=3pt]}}] ({qx},{qy}) -- ({px},{py});",
         rf"\draw[line width=0.5pt] ({qx},{qy}) -- ({qx + s * L},{qy});",
         rf"\draw[line width=0.4pt,dash pattern=on 2pt off 1pt] ({qx},{qy + 2.2}) -- ({qx + s * L},{qy + 2.2});"]
    x0 = qx + s * 12
    o.append(rf"\draw[line width=0.5pt] ({x0},{qy}) -- ({x0},{qy - 6}) -- ({x0 + 6},{qy}) ;")
    if ambos:
        o.append(rf"\draw[line width=0.5pt] ({x0},{qy + 2.2}) -- ({x0},{qy + 8.2}) -- ({x0 + 6},{qy + 2.2});")
    o.append(rf"\node[font=\scriptsize,anchor=east,inner sep=0.5pt] at ({x0 - 0.5},{qy - 3}) {{z{z}}};")
    if todo:
        o.append(rf"\draw[line width=0.5pt] ({qx},{qy}) circle (2.2);")
    if txt:
        o.append(rf"\node[font=\scriptsize,anchor={'east' if izq else 'west'},inner sep=1pt,align=left] at ({qx + s * (L + 1)},{qy + 1}) {{{txt}}};")
    return '\n'.join(o)


def esquema_corte():
    """Corte por el plano medio de G1 (x = 0): z horizontal (lateral, afuera a la derecha), y vertical."""
    h = K.G_HALF; tg, tu, tt = K.T_G, K.T_UT, K.T_TAPA
    e = np.array(K.E_TUBO); a = K.A_TUBO; n = K.N_TUBO
    def zy(p):
        return f"({p[2]:.1f},{p[1]:.1f})"
    o = [rf"\begin{{tikzpicture}}[{SC}]"]
    # tapa de la testera (corte) y base UT (corte), G (corte)
    o.append(rf"\draw[chapa corte inv] (-150,{-tu - tt}) rectangle (150,{-tu});")
    o.append(rf"\node[rotulo pieza,fill=white] at (-125,{-tu - tt / 2}) {{tapa}};")
    o.append(rf"\draw[chapa corte] ({-h},{-tu}) rectangle ({h},0);")
    o.append(rf"\draw[chapa corte inv] ({-h},0) rectangle ({h},{tg});")
    # bulones en corte (z = −80, 0, 80)
    for z in (-80, 0, 80):
        o.append(rf"\draw[sg/visible,fill=white] ({z - 10},{tg + 4}) rectangle ({z + 10},{-tu - K.PROTR});")
        o.append(rf"\draw[hex] ({z - 17},{tg + 4}) rectangle ({z + 17},{tg + 4 + 12.5});")
        o.append(rf"\draw[arandela] ({z - 20},{tg}) rectangle ({z + 20},{tg + 4});")
        o.append(rf"\draw[eje gris] ({z},{tg + 22}) -- ({z},{-tu - tt - 6});")
    # G1 (vista) y tubo
    poli = ' -- '.join(f"({z:.1f},{y:.1f})" for z, y in K.G1_POLI) + ' -- cycle'
    o.append(rf"\draw[chapa vista] {poli};")
    for z0, z1 in [K.N1_Z]:
        o.append(rf"\draw[sg/oculta] ({z0},12.7) -- ({z0},77.6) ({z1},12.7) -- ({z1},77.6);")
    p1 = e + 40 * n; p2 = e - 40 * n; Lt = 230
    o.append(rf"\draw[perfil,fill opacity=0.55] {zy(p1)} -- {zy(p1 + Lt * a)} -- {zy(p2 + Lt * a)} -- {zy(p2)} -- cycle;")
    o.append(rf"\draw[sg/visible,decorate,decoration={{zigzag,segment length=6,amplitude=2}}] {zy(p1 + Lt * a)} -- {zy(p2 + Lt * a)};")
    o.append(rf"\draw[eje] {zy(e - 25 * a)} -- {zy(e + (Lt + 25) * a)};")
    # filetes (rincones reales): tubo–G1 (línea gruesa sobre las paredes), G1–G, UT–tapa
    for sgn in (1, -1):
        q0 = e + sgn * 40 * n
        o.append(rf"\draw[soldadura,line width=1.6pt,draw=sgSold!80!black] {zy(q0)} -- {zy(q0 + K.LW * a)};")
    o.append(rf"\sgfilete{{{-h},{-tu}}}{{180}}{{270}}{{8}}")
    o.append(rf"\sgfilete{{{h},{-tu}}}{{0}}{{270}}{{8}}")
    o.append(rf"\sgfilete{{-74.8,{tg}}}{{180}}{{90}}{{6}}")
    o.append(rf"\sgfilete{{70,{tg}}}{{0}}{{90}}{{6}}")
    # símbolos ISO 2553
    o.append(simb(h + 4, -tu - 4, 150, -80, 8, todo=True, txt='UT--tapa'))
    o.append(simb(72, tg + 3, 150, 60, 6, ambos=True, txt='G1--G'))
    q = e + 40 * n + 40 * a
    o.append(simb(q[2] + 1, q[1], 150, 140, 6, ambos=True, txt=f'tubo--G1, {fm(K.LW, 0)}'))
    o.append(simb(K.N1_Z[0], 45, 150, 100, 6, ambos=True, txt='N1--G, N1--G1'))
    # cotas (fuera de rayados)
    o.append(rf"\sgcota{{{-h},{-tu - tt}}}{{{h},{-tu - tt}}}{{-1.9}}{{220}}")
    o.append(rf"\sgcota{{{-h},{-tu - tt}}}{{-80,{-tu - tt}}}{{-1.1}}{{30}}")
    o.append(rf"\sgcota{{-80,{-tu - tt}}}{{0,{-tu - tt}}}{{-1.1}}{{80}}")
    o.append(rf"\sgcota{{0,{-tu - tt}}}{{80,{-tu - tt}}}{{-1.1}}{{80}}")
    o.append(rf"\sgcota{{80,{-tu - tt}}}{{{h},{-tu - tt}}}{{-1.1}}{{30}}")
    o.append(rf"\draw[cota] (-162,{-tu}) -- (-162,0) node[midway,left,font=\footnotesize] {{31,75}};")
    o.append(rf"\draw[cota] (-162,0) -- (-162,{tg}) node[midway,left,font=\footnotesize] {{12,7}};")
    o.append(rf"\draw[cota] (95,{tg}) -- (95,151.6) node[midway,right,font=\footnotesize] {{138,9}};")
    o.append(rf"\node[rotulo pieza] at (-40,40) {{G1}};")
    o.append(rf"\node[rotulo pieza,fill=white] at (-95,{tg / 2}) {{G}};")
    o.append(rf"\node[rotulo pieza,fill=white] at (-95,{-tu / 2}) {{UT}};")
    tp = e + 200 * a
    o.append(rf"\node[rotulo pieza,anchor=west,align=left] at ({tp[2] + 50},{tp[1] + 20}) {{tubo 80$\times$80$\times$6,35\\eje a {fm(G['ang_step'], 1)}° de la vertical}};")
    o.append(r"\end{tikzpicture}")
    return '\n'.join(o)


def esquema_planta():
    h = K.G_HALF; r = K.G_R; a = h - r
    o = [rf"\begin{{tikzpicture}}[{SC}]"]
    o.append(rf"\draw[chapa vista] ({-a},{-h}) -- ({a},{-h}) arc[start angle=-90,end angle=0,radius={r}] -- ({h},{a}) "
             rf"arc[start angle=0,end angle=90,radius={r}] -- ({-a},{h}) arc[start angle=90,end angle=180,radius={r}] -- ({-h},{-a}) "
             rf"arc[start angle=180,end angle=270,radius={r}] -- cycle;")
    # planta: horizontal = z (lateral), vertical = x (luz)
    o.append(rf"\draw[chapa corte] (-74.8,{-K.X_G1}) rectangle (70,{K.X_G1});")
    for z0, z1 in [K.N1_Z]:
        for s in (1, -1):
            o.append(rf"\draw[chapa corte inv] ({z0},{s * K.X_G1}) rectangle ({z1},{s * K.N1_X[1]});")
    for x, z in K.BUL:
        o.append(rf"\draw[sg/visible,fill=white] ({z},{x}) circle ({K.DH / 2});")
        o.append(rf"\sgcentro{{{z},{x}}}{{15}}")
    o.append(rf"\sgcota{{{-h},{-h}}}{{-80,{-h}}}{{-0.9}}{{30}}")
    o.append(rf"\sgcota{{-80,{-h}}}{{0,{-h}}}{{-0.9}}{{80}}")
    o.append(rf"\sgcota{{0,{-h}}}{{80,{-h}}}{{-0.9}}{{80}}")
    o.append(rf"\sgcota{{80,{-h}}}{{{h},{-h}}}{{-0.9}}{{30}}")
    o.append(rf"\sgcota{{{h},{-h}}}{{{h},-80}}{{-0.9}}{{30}}")
    o.append(rf"\sgcota{{{h},-80}}{{{h},80}}{{-0.9}}{{160}}")
    o.append(rf"\sgcota{{{h},80}}{{{h},{h}}}{{-0.9}}{{30}}")
    o.append(rf"\node[rotulo pieza,fill=white] at (-40,40) {{G}};")
    o.append(rf"\draw[cota] (-74.8,-40) -- (70,-40) node[midway,txtcota] {{144,8}};")
    o.append(rf"\draw[ext] (-74.8,-{K.X_G1}) -- (-74.8,-44) (70,-{K.X_G1}) -- (70,-44);")
    o.append(rf"\node[rotulo pieza,fill=white] at (-30,14) {{G1}};")
    o.append(rf"\node[rotulo pieza,fill=white] at (25,45) {{N1}};")
    o.append(rf"\draw[sg/fina,-{{Stealth[length=3pt]}}] (-150,0) -- (-125,0) node[pos=0,left,font=\scriptsize] {{$z$}};")
    o.append(rf"\draw[sg/fina,-{{Stealth[length=3pt]}}] (-150,0) -- (-150,25) node[above,font=\scriptsize] {{$x$}};")
    o.append(rf"\node[font=\scriptsize,align=center] at (0,{h + 18}) {{R 31,75 en las 4 esquinas; agujeros $\varnothing$22}};")
    o.append(r"\end{tikzpicture}")
    return '\n'.join(o)


def picto_bulon(vec=True):
    """Pictograma chico: bulón con la magnitud del paso en rojo (corte si vec, tracción si no)."""
    if vec:
        return (r"\begin{tikzpicture}[x=1mm,y=1mm]\draw[chapa corte] (-9,0) rectangle (9,3);\draw[chapa corte inv] (-9,-6) rectangle (9,0);"
                r"\draw[bulon v] (-1.6,-6) rectangle (1.6,5);\draw[fuerza] (-7,0) -- (-2,0);\end{tikzpicture}")
    return (r"\begin{tikzpicture}[x=1mm,y=1mm]\draw[chapa corte] (-9,0) rectangle (9,3);\draw[chapa corte inv] (-9,-6) rectangle (9,0);"
            r"\draw[bulon v] (-1.6,-6) rectangle (1.6,5);\draw[fuerza] (0,5) -- (0,10);\end{tikzpicture}")


def picto_filete():
    return (r"\begin{tikzpicture}[x=1mm,y=1mm]\draw[chapa corte] (-9,-3) rectangle (9,0);\draw[chapa vista] (-1,0) rectangle (1,9);"
            r"\sgfilete{1,0}{0}{90}{2.5}\sgfilete{-1,0}{180}{90}{2.5}\draw[fuerza] (4,4) -- (4,9);\end{tikzpicture}")


# ------------------------------------------------------------------ bloques de verificación
def b_bulon():
    c = CT; s = []
    r = E['B1']; nu = r['nu']
    s.append(chequeo('Bulón a corte', comb(r), f"$v_u = {kn(r['dem'], 2)}$ kN", f"$\\phi R_n = {kn(r['cap'])}$ kN", r['dcr']))
    t = np.array(r['aux']['t']); v = np.array(r['aux']['v']); M0 = np.array(r['aux']['M0']); F = np.array(r['F'])
    s.append(paso('Fuerzas en el plano de contacto', al(
        rf"F &= ({kn(F[0], 2)};\ {kn(F[1], 2)};\ {kn(F[2], 2)})\ \mathrm{{kN}}",
        rf"M_0 &= M_{{ext}} + r_A \times F = ({fm(M0[0] / 1e6, 3)};\ {fm(M0[1] / 1e6, 3)};\ {fm(M0[2] / 1e6, 3)})\ \mathrm{{kN\cdot m}}"),
        'Equilibrio de la placa G (sección~\\ref{sec:dem})', 'Acción del refuerzo trasladada al centro del grupo de bulones.'))
    i = r['i']
    s.append(paso('Corte del bulón más cargado', al(
        rf"v_i &= \frac{{(F_x;F_z)}}{{n_b}} + \frac{{M_{{0,y}}}}{{\sum r^2}}\,(z_i;\,-x_i)",
        rf"v_{{{i + 1}}} &= \left|\left({kn(v[i][0], 2)};\ {kn(v[i][1], 2)}\right)\right| = \boxed{{{kn(r['dem'], 2)}\ \mathrm{{kN}}}}"),
        'Método elástico, placa rígida', 'Reparto del corte entre los seis bulones (bulón ' + str(i + 1) + ', numeración de la figura~\\ref{fig:planta}).'))
    s.append(paso('Resistencia a corte', al(
        rf"\phi R_n &= \phi\,F_{{nv}}\,A_b = 0{{,}}75\cdot{fm(c['FNV'], 0)}\cdot{fm(c['AB'], 1)} = \boxed{{{kn(r['cap'])}\ \mathrm{{kN}}}}",
        cierre(r, PHI['v'])), 'AISC 360-22 J3.6 (J3-1), t.J3.2', 'Rosca en el plano de corte (Interpretación I-UA7-4).'))
    r = E['B2']
    s.append(chequeo('Bulón a tracción', comb(r), f"$t_u = {kn(r['dem'], 2)}$ kN", f"$\\phi R_n = {kn(r['cap'])}$ kN", r['dcr']))
    t = np.array(r['aux']['t']); M0 = np.array(r['aux']['M0']); F = np.array(r['F'])
    s.append(paso('Tracción del bulón más cargado', al(
        r"t_i &= \frac{F_y}{n_b} + \frac{M_{0,z}\,x_i}{\sum x^2} - \frac{M_{0,x}\,z_i}{\sum z^2}",
        rf"t_{{{r['i'] + 1}}} &= \frac{{{kn(F[1], 2)}}}{{6}} + \frac{{{fm(M0[2] / 1e3, 0)}\cdot({fm(K.BUL[r['i']][0], 0)})}}{{{fm(6 * 80 ** 2, 0)}}} - \frac{{{fm(M0[0] / 1e3, 0)}\cdot({fm(K.BUL[r['i']][1], 0)})}}{{{fm(4 * 80 ** 2, 0)}}} = \boxed{{{kn(r['dem'], 2)}\ \mathrm{{kN}}}}"),
        'Placa rígida, giro alrededor del baricentro (I-UA7-7)', 'Fuerza externa que suma tracción al bulón (sin la precarga), $M$ en kN$\\cdot$mm.', picto_bulon(False)))
    s.append(paso('Resistencia a tracción', al(
        rf"\phi R_n &= \phi\,F_{{nt}}\,A_b = 0{{,}}75\cdot{fm(c['FNT'], 0)}\cdot{fm(c['AB'], 1)} = \boxed{{{kn(r['cap'])}\ \mathrm{{kN}}}}",
        cierre(r, PHI['t'])), 'AISC 360-22 J3.6 (J3-1), t.J3.2'))
    r = E['B3']
    s.append(chequeo('Bulón a tracción y corte', comb(r), f"$t_u = {kn(r['dem'], 2)}$ kN", f"$\\phi R_n = {kn(r['cap'])}$ kN", r['dcr']))
    s.append(paso('Tensión de tracción modificada', al(
        rf"f_{{rv}} &= \frac{{v_u}}{{A_b}} = {fm(r['frv'], 1)}\MPa",
        rf"F'_{{nt}} &= 1{{,}}3F_{{nt}} - \frac{{F_{{nt}}}}{{\phi F_{{nv}}}}f_{{rv}} \le F_{{nt}} = \boxed{{{fm(r['fntp'], 0)}\MPa}}",
        rf"\phi R_n &= 0{{,}}75\cdot{fm(r['fntp'], 0)}\cdot{fm(c['AB'], 1)} = {kn(r['cap'])}\ \mathrm{{kN}}",
        cierre(r, PHI['t'])), 'AISC 360-22 J3.8 (J3-2, J3-3a)', 'Bulón ' + str(r['i'] + 1) + ': la combinación de corte y tracción del mismo bulón.'))
    r = E['B4']
    s.append(chequeo('Deslizamiento', comb(r), f"$v_u = {kn(r['dem'], 2)}$ kN", f"$\\phi R_n = {kn(r['cap'])}$ kN", r['dcr']))
    s.append(paso('Resistencia al deslizamiento por bulón', al(
        rf"k_{{sc}} &= 1 - \frac{{t_u}}{{D_uT_b}} = 1 - \frac{{{kn(r['tu'], 2)}}}{{{kn(c['TB'], 0)}}} = {fm(r['ksc'], 3)}",
        r"\phi R_n &= \phi\,\mu\,D_uT_b\,h_f\,n_s\,k_{sc}",
        rf"&= 1{{,}}00\cdot0{{,}}30\cdot{kn(c['TB'], 0)}\cdot1\cdot1\cdot{fm(r['ksc'], 3)} = \boxed{{{kn(r['cap'], 1)}\ \mathrm{{kN}}}}",
        cierre(r, PHI['sl'])), 'AISC 360-22 J3.9 (J3-4), J3.10 (J3-5a)',
        'Superficie clase A, agujero estándar, un plano de deslizamiento; $D_uT_b$ por la Interpretación I-UA7-3.'))
    for cid, nom in (('B5', 'placa G'), ('B6', 'base UT')):
        r = E[cid]
        s.append(chequeo(f'Aplastamiento y desgarro en la {nom}', comb(r), f"$v_u = {kn(r['dem'], 2)}$ kN", f"$\\phi R_n = {kn(r['cap'])}$ kN", r['dcr']))
        s.append(paso('Distancia libre en la dirección de la fuerza', al(
            rf"l_c &= \boxed{{{fm(r['lcl'], 1)}\mm}}"),
            'CAD (agujero $\\varnothing$22, borde con esquinas R~31,75)',
            f"Del borde del agujero del bulón {r['i'] + 1} al borde de la chapa o del agujero vecino, en el sentido en que la chapa arrastra al bulón."
            + (' En UT se toma el agujero $\\varnothing$22 (lado seguro: el roscado es menor).' if cid == 'B6' else '')))
        rn = r['cap'] / PHI['br']
        s.append(paso('Resistencia en el agujero', al(
            rf"R_n &= \min(1{{,}}2\,l_c\,t\,F_u;\ 2{{,}}4\,d\,t\,F_u) = \min({kn(1.2 * r['lcl'] * r['t'] * r['Fu'])};\ {kn(2.4 * 20 * r['t'] * r['Fu'])}) = {kn(rn)}\ \mathrm{{kN}}",
            rf"\phi R_n &= 0{{,}}75\cdot{kn(rn)} = \boxed{{{kn(r['cap'])}\ \mathrm{{kN}}}}", cierre(r, PHI['br'])),
            'AISC 360-22 J3.11a (J3-6a, J3-6c)', f"$t = {fm(r['t'], 2)}$~mm, $F_u = {fm(r['Fu'], 0)}$~MPa; deformación en servicio considerada."))
    # barrido de rosca
    r = E['B7']
    s.append(chequeo('Barrido de la rosca de la base UT', comb(r), f"$T_b+t_u = {kn(r['dem'], 1)}$ kN", f"$\\phi R_n = {kn(r['cap'])}$ kN", r['dcr']))
    s.append(paso('Área de corte de la rosca interna por milímetro', al(
        rf"D_2 &= d - 0{{,}}6495\,P = 20 - 0{{,}}6495\cdot2{{,}}5 = {fm(G['D2'], 3)}\mm",
        rf"A_{{SN}}' &= \frac{{\pi\,d\,\left[P/2 + (d-D_2)\tan30^\circ\right]}}{{P}} = \frac{{\pi\cdot20\cdot[1{{,}}25 + {fm(20 - G['D2'], 3)}\cdot0{{,}}5774]}}{{2{{,}}5}} = \boxed{{{fm(G['ASN_MM'], 2)}\ \mathrm{{mm^2/mm}}}}"),
        'Perfil básico de la rosca métrica M20$\\times$2,5 (geometría)', 'Superficie cilíndrica de diámetro $d$ donde se cortan los filetes de la base (rosca interna, el material más débil).'))
    s.append(paso('Resistencia al barrido', al(
        rf"R_n &= 0{{,}}60\,F_u\,A_{{SN}}'\,L_e = 0{{,}}60\cdot{fm(c['FU_UT'], 0)}\cdot{fm(G['ASN_MM'], 2)}\cdot{fm(K.T_UT, 2)} = {kn(J['rn_int'])}\ \mathrm{{kN}}",
        rf"\phi R_n &= 0{{,}}75\cdot{kn(J['rn_int'])} = \boxed{{{kn(r['cap'])}\ \mathrm{{kN}}}}"),
        'AISC 360-22 J4.2 (J4-4), Interpretación I-UA7-5', '$L_e$: espesor completo de UT (Supuesto S-UA7-1: rosca del bulón en todo el espesor).'))
    s.append(paso('Demanda: precarga más tracción externa', al(
        rf"T_b + t_u &= {kn(c['TB'], 0)} + {kn(r['tt'], 2)} = {kn(r['dem'], 2)}\ \mathrm{{kN}}", cierre(r, PHI['str'])),
        'ISO 5049-1 t.14; sección~\\ref{sec:dem}', 'Lado seguro: toda la tracción externa se suma a la precarga.'))
    s.append(paso('Jerarquía: el bulón rompe antes que la rosca de la base', al(
        rf"A_s\,R_{{m,\max}} &= {fm(c['AS'], 0)}\cdot{fm(c['RM_MAX'], 0)} = {kn(J['bul_max'])}\ \mathrm{{kN}} < R_n = {kn(J['rn_int'])}\ \mathrm{{kN}}",
        rf"\frac{{R_n}}{{A_s\,R_{{m,\max}}}} &= \boxed{{{fm(J['fs'], 2)}}};\quad L_{{e,\min}} = \frac{{A_s R_{{m,\max}}}}{{0{{,}}60\,F_u\,A_{{SN}}'}} = {fm(J['le_min'], 1)}\mm < {fm(K.T_UT, 2)}\mm",
        rf"R_{{n,ext}} &= 0{{,}}60\,F_{{u,b}}\,A_{{SB}}'\,L_e = 0{{,}}60\cdot1000\cdot{fm(G['ASB_MM'], 2)}\cdot{fm(K.T_UT, 2)} = {kn(J['rn_ext'])}\ \mathrm{{kN}}"),
        'ISO 5049-1 §6.3.1.3 ($R_m$ 1000--1200 MPa); criterio del subproyecto (roscas)',
        'Sin $\\phi$, con el bulón más resistente admitido: el barrido de la base nunca es la primera falla. La rosca del bulón ($A_{SB}\'$ en $D_1$) tampoco gobierna.'))
    # bloque de corte
    r = E['B8']; bl = G['BLOQUE']
    s.append(chequeo('Bloque de corte en la placa G', comb(r), f"$V = {kn(r['dem'])}$ kN", f"$\\phi R_n = {kn(r['cap'])}$ kN", r['dcr']))
    s.append(paso('Dos bloques posibles', al(
        r"R_n &= \min(0{,}6F_uA_{nv} + U_{bs}F_uA_{nt};\ 0{,}6F_yA_{gv} + U_{bs}F_uA_{nt})",
        rf"R_{{n,z}} &: A_{{gv}} = {fm(bl['agv'], 0)},\ A_{{nv}} = {fm(bl['anv'], 0)},\ A_{{nt}} = {fm(bl['ant'], 0)}\ \mathrm{{mm^2}}\ \Rightarrow\ {kn(bl['rz'])}\ \mathrm{{kN}}",
        rf"R_{{n,x}} &: A_{{gv}} = {fm(bl['agv2'], 0)},\ A_{{nv}} = {fm(bl['anv2'], 0)},\ A_{{nt}} = {fm(bl['ant2'], 0)}\ \mathrm{{mm^2}}\ \Rightarrow\ {kn(bl['rx'])}\ \mathrm{{kN}}",
        rf"\phi R_n &= 0{{,}}75\cdot\min(R_{{n,z}};R_{{n,x}}) = \boxed{{{kn(r['cap'])}\ \mathrm{{kN}}}}", cierre(r, PHI['bs'])),
        'AISC 360-22 J4.3 (J4-5), $U_{bs} = 1$; Interpretación I-UA7-6',
        'Grupo de bulones arrancado hacia un borde lateral ($z$) o de luz ($x$); se compara el corte total $V$ con el menor.'))
    return ''.join(s)


def b_chapas():
    s = []
    r = E['P1']
    s.append(chequeo('Flexión de la placa G', comb(r), f"$M_u = {fm(r['dem'] / 1e6, 3)}$ kN$\\cdot$m", f"$\\phi M_n = {fm(r['cap'] / 1e6, 3)}$ kN$\\cdot$m", r['dcr']))
    s.append(paso('Momento en la cara del filete de G1', al(
        rf"b' &= 80 - 6{{,}}35 - z - d/2 = {fm(G['BP'], 2)}\mm;\quad M_u = t_u\,b' = {kn(r['tt'], 2)}\cdot{fm(G['BP'], 2)} = \boxed{{{fm(r['dem'] / 1e6, 3)}\ \mathrm{{kN\cdot m}}}}"),
        'CAD; tracción del bulón del chequeo «Bulón a tracción»', 'Ménsula de G entre el filete de G1 y la fila de bulones, sin palanca (I-UA7-7).'))
    s.append(paso('Resistencia a flexión', al(
        rf"p &= 30 + 40 = {fm(G['P_EF'], 0)}\mm;\quad \phi M_n = 0{{,}}9\,F_y\,\frac{{p\,t^2}}{{4}} \le 0{{,}}9\cdot1{{,}}5F_y\frac{{p\,t^2}}{{6}} = \boxed{{{fm(r['cap'] / 1e6, 3)}\ \mathrm{{kN\cdot m}}}}",
        cierre(r, PHI['fl'])), 'AISC 360-22 F11 (F11-1)', 'Ancho de G por bulón extremo: borde más medio paso.'))
    r = E['P2']
    s.append(chequeo('Cartela G1 en la sección de Whitmore', comb(r), f"$N = {kn(r['dem'])}$ kN", f"$\\phi R_n = {kn(r['cap'])}$ kN", r['dcr']))
    s.append(paso('Ancho efectivo', al(
        rf"b_W &= \min(80 + 2\,L_w\tan30^\circ;\ b_{{G1}}) = \min({fm(80 + 2 * G['LW'] * math.tan(math.radians(30)), 1)};\ {fm(G['cuerda'], 1)}) = \boxed{{{fm(G['BW'], 1)}\mm}}"),
        'CAD', '$b_{G1}$: ancho real de G1 normal al eje del tubo, en el extremo del tubo.'))
    s.append(paso('Esbeltez y resistencia', al(
        rf"\frac{{K\,L}}{{r}} &= \frac{{K\cdot{fm(G['L_G1_libre'], 1)}}}{{{fm(G['r_G1'], 2)}}} \le 25\quad\text{{para todo }}K \le {fm(G['K_max'], 2)}",
        rf"\phi R_n &= 0{{,}}90\,F_y\,b_W\,t = 0{{,}}90\cdot235\cdot{fm(G['BW'], 1)}\cdot{fm(K.T_G1, 2)} = \boxed{{{kn(r['cap'])}\ \mathrm{{kN}}}}",
        cierre(r, PHI['y'])), 'AISC 360-22 J4.1 (J4-1), J4.4 (J4-6)',
        'Largo libre de G1 entre la placa G y el extremo del tubo, medido sobre el eje; tracción y compresión dan la misma resistencia.'))
    r = E['P3']; Mb = r['Mb']
    s.append(chequeo('Cartela G1 en su base', comb(r), f"$\\sigma = {fm(r['dem'], 1)}$ MPa", f"$\\phi F_y = {fm(r['cap'], 1)}$ MPa", r['dcr']))
    s.append(paso('Tensiones en la sección de base de G1', al(
        rf"\sigma &= \frac{{|F_y|}}{{A}} + \frac{{|M_x|}}{{S_{{fuerte}}}} + \frac{{|M_z|}}{{S_{{d\acute{{e}}bil}}}} = \frac{{{kn(abs(E['P3']['F'][1]), 2)}\cdot10^3}}{{{fm(r['Ab'], 0)}}} + \frac{{{fm(abs(Mb[0]) / 1e6, 3)}\cdot10^6}}{{{fm(r['Sb'], 0)}}} + \frac{{{fm(abs(Mb[2]) / 1e6, 3)}\cdot10^6}}{{{fm(r['Sd'], 0)}}} = \boxed{{{fm(r['dem'], 1)}\MPa}}",
        rf"\tau &= \frac{{\sqrt{{F_x^2+F_z^2}}}}{{A}} + \frac{{|M_y|}}{{L\,t^2/3}} = {fm(r['tau'], 1)}\MPa \le \phi\,0{{,}}6F_y = {fm(r['capt'], 1)}\MPa",
        rf"U &= \max\left(\frac{{\sigma}}{{0{{,}}9F_y}};\ \frac{{\tau}}{{1{{,}}0\cdot0{{,}}6F_y}}\right) = \boxed{{{fm(r['dcr'], 3)}}};\quad n = {fm(nlimpio(r, PHI['y']), 1)}"),
        'AISC 360-22 J4.1 (J4-1), J4.2 (J4-3); Interpretación I-UA7-8',
        f"Sección $144{{,}}8\\times{fm(K.T_G1, 2)}$~mm sin las N1 (lado seguro); se suman los máximos de cada término."))
    r = E['P4']
    s.append(chequeo('Pared del tubo a corte en la ranura', comb(r), f"$q = {fm(r['dem'], 0)}$ N/mm", f"$\\phi R_n = {fm(r['cap'], 0)}$ N/mm", r['dcr']))
    s.append(paso('Rotura por corte de la pared a lo largo del filete', al(
        rf"\phi R_n &= 0{{,}}75\cdot0{{,}}60\,F_u\,(0{{,}}93\,t) = 0{{,}}75\cdot0{{,}}60\cdot310\cdot{fm(B.K_T * K.T_TUBO, 3)} = \boxed{{{fm(r['cap'], 0)}\ \mathrm{{N/mm}}}}",
        cierre(r, PHI['r'])), 'AISC 360-22 J4.2 (J4-4), B4.2',
        '$q$: mayor fuerza por unidad de largo de los filetes tubo--G1 (método elástico, chequeo de esos filetes); un filete por pared y por lado.'))
    r = E['P5']
    s.append(chequeo('Tubo ranurado a tracción', comb(r), f"$N_t = {kn(r['dem'], 2)}$ kN", f"$\\phi R_n = {kn(r['cap'])}$ kN", r['dcr']))
    s.append(paso('Área efectiva', al(
        rf"A_n &= A_g - 2\,(0{{,}}93t)\,(t_{{G1}}+2) = {fm(G['AG_TUBO'], 0)} - {fm(G['AG_TUBO'] - G['AN_TUBO'], 0)} = {fm(G['AN_TUBO'], 0)}\ \mathrm{{mm^2}}",
        rf"\bar{{x}} &= b - \frac{{2b^2 + tH - 2t^2}}{{2H + 4b - 4t}} = {fm(G['XBAR'], 2)}\mm;\quad U = 1 - \frac{{\bar{{x}}}}{{l}} = 1 - \frac{{{fm(G['XBAR'], 2)}}}{{{fm(G['LW'], 1)}}} = {fm(G['U_TUBO'], 3)}",
        rf"\phi R_n &= 0{{,}}75\,F_u\,A_n\,U = 0{{,}}75\cdot310\cdot{fm(G['AE_TUBO'], 0)} = \boxed{{{kn(r['cap'])}\ \mathrm{{kN}}}}", cierre(r, PHI['r'])),
        'AISC 360-22 D2 (D-2), t.D3.1 caso 5 (HSS rectangular); Supuesto S-UA7-3',
        '$b = B/2 = 40$~mm, $H = 80$~mm, $t = 0{,}93\\cdot6{,}35$; ranura del espesor de G1 más 2~mm.'))
    return ''.join(s)


def b_filetes():
    s = []
    for wid in ('W1', 'W2', 'W3'):
        r = E[wid]; g = G['grupos'][wid]; h = g['h']
        s.append(chequeo(g['nombre'], comb(r), f"$q = {fm(r['dem'], 0)}$ N/mm", f"$\\phi R_n = {fm(r['cap'], 0)}$ N/mm", r['dcr']))
        c = g['c']
        s.append(paso('Grupo de filetes', al(
            rf"L &= {fm(g['L'], 1)}\mm;\quad c = ({fm(c[0], 1)};\ {fm(c[1], 1)};\ {fm(c[2], 1)})\mm"),
            'CAD; filetes del esquema de la figura~\\ref{fig:corte}', {'W1': 'Cuatro filetes de largo $L_w$, a ambos lados de G1 en las dos paredes ranuradas.',
                                                                     'W2': 'G1 a G (dos filetes de 144,8) y las dos N1 a G (dos filetes de 55 cada una).',
                                                                     'W3': 'Cuatro tramos rectos de 156,5~mm (los arcos de las esquinas no se cuentan, lado seguro).'}[wid]))
        s.append(paso('Fuerza máxima por unidad de largo', al(
            r"q(r) &= \frac{F}{L} + \omega \times r,\quad \textstyle\sum q\,ds = F,\ \sum r\times q\,ds = M_c",
            rf"q_{{\max}} &= \boxed{{{fm(r['dem'], 0)}\ \mathrm{{N/mm}}}}"),
            'Método elástico (D-105)', 'Acción del refuerzo llevada al baricentro del grupo.', picto_filete()))
        s.append(paso('Resistencia del filete', al(
            rf"a &= 0{{,}}707\,z = 0{{,}}707\cdot{fm(h, 0)} = {fm(0.707 * h, 2)}\mm",
            rf"\phi R_n &= 0{{,}}75\cdot0{{,}}60\,F_{{EXX}}\,a\,k_{{ds}} = 0{{,}}75\cdot0{{,}}60\cdot480\cdot{fm(0.707 * h, 2)}\cdot1 = \boxed{{{fm(r['cap'], 0)}\ \mathrm{{N/mm}}}}",
            cierre(r, PHI['w'])), 'AISC 360-22 J2.4 (J2-4), t.J2.5',
            'Electrodo E70 (Decisión interna D-94); $k_{ds} = 1$ (lado seguro). El metal base no se verifica en filetes (J2.4, nota).'))
        s.append(paso('Control ISO', al(
            rf"\tau_w &= \frac{{q}}{{a}} = {fm(r['tw'], 1)}\MPa;\quad \tau_{{w,adm}}\,\nu = {fm(r['iso'], 1)}\MPa;\quad U_{{ISO}} = \boxed{{{fm(r['Uiso'], 3)}}};\quad n = {fm(r['nu'] / r['Uiso'], 2)}"),
            f"ISO 5049-1 t.10, caso {r['caso']}", 'Tensión $\\times\\nu$ contra la admisible $\\times\\nu$; metal base F-24 o tubo ($F_y/235$).'))
    return ''.join(s)


def b_iso():
    r = E['I1']; c = CT
    s = [chequeo('Control ISO: deslizamiento y tracción adicional', comb(r), f"$V/\\nu = {kn(r['V'], 2)}$ kN", f"$T_a = {kn(r['Ta'], 1)}$ kN", r['dcr'])]
    s.append(paso('Fuerza transmisible por rozamiento', al(
        rf"T_a &= \frac{{(F - N)\,\mu\,n}}{{\nu_T}} = \frac{{({kn(c['TB'], 0)} - {kn(r['N'], 2)})\cdot0{{,}}3\cdot1}}{{{fm(c['NU_T'][r['caso']], 2)}}} = \boxed{{{kn(r['Ta'], 2)}\ \mathrm{{kN}}}};\quad U_T = \frac{{V/\nu}}{{T_a}} = {fm(r['us'], 3)}"),
        'ISO 5049-1 §6.3.2, t.12, t.13, t.14', '$F$ = 155~kN (M20 10.9, t.14); superficies limpias (t.12); cargas sin $\\nu$, la seguridad la da $\\nu_T$.'))
    s.append(paso('Tracción adicional admisible', al(
        rf"N_a &= \frac{{0{{,}}12\,R_{{p0,2}}\,A_s}}{{\nu_a\,\varphi}} = \frac{{0{{,}}12\cdot900\cdot245}}{{{fm(r['nu'], 2)}\cdot{fm(G['PHI_ISO'], 3)}}} = {kn(r['Na'], 1)}\ \mathrm{{kN}};\quad U_N = \frac{{N/\nu}}{{N_a}} = {fm(r['un'], 3)}",
        rf"U &= \max(U_T;U_N) = \boxed{{{fm(r['dcr'], 3)}}}"),
        'ISO 5049-1 §6.3.2, t.15', f"$\\varphi$ de t.15 con $l_g/d = {fm(G['LG'], 1)}/20$ (Interpretación I-UA7-9)."))
    return ''.join(s)


# ------------------------------------------------------------------ armado
NOMBRES = {'B1': 'Bulón a corte', 'B2': 'Bulón a tracción', 'B3': 'Bulón a tracción y corte', 'B4': 'Deslizamiento',
           'B5': 'Aplastamiento y desgarro en G', 'B6': 'Aplastamiento y desgarro en UT', 'B7': 'Barrido de la rosca de UT',
           'B8': 'Bloque de corte en G', 'P1': 'Flexión de la placa G', 'P2': 'Cartela G1 (Whitmore)', 'P3': 'Cartela G1 en su base',
           'P4': 'Pared del tubo a corte', 'P5': 'Tubo ranurado a tracción', 'W1': 'Filetes tubo--G1', 'W2': 'Filetes G1 y N1 -- G',
           'W3': 'Filete UT -- testera', 'I1': 'ISO: deslizamiento y tracción (control)'}
REF = {'B1': 'J3.6', 'B2': 'J3.6', 'B3': 'J3.8', 'B4': 'J3.9, J3.10', 'B5': 'J3.11a', 'B6': 'J3.11a', 'B7': 'J4.2', 'B8': 'J4.3',
       'P1': 'F11', 'P2': 'J4.1, J4.4', 'P3': 'J4.1, J4.2', 'P4': 'J4.2', 'P5': 'D2, D3', 'W1': 'J2.4', 'W2': 'J2.4', 'W3': 'J2.4',
       'I1': 'ISO §6.3'}
FATN = {'W1-sigma': 'Tubo--G1, $\\sigma_\\perp$ (448, K4)', 'W1-tau': 'Tubo--G1, $\\tau$ (t.24)', 'W2-sigma': 'G1 y N1--G, $\\sigma_\\perp$ (451, K4)',
        'W2-tau': 'G1 y N1--G, $\\tau$ (t.24)', 'W3-sigma': 'UT--testera, $\\sigma_\\perp$ (444, K4)', 'W3-tau': 'UT--testera, $\\tau$ (t.24)'}

SUPUESTOS = [
    r'S-UA7-1 & Rosca del bulón en todo el espesor de UT & vástago liso $\le l_g = 16{,}7$~mm (bulón totalmente roscado) & Proveedor & a verificar',
    rf'S-UA7-2 & Agujero pasante en la tapa de la testera & el bulón sobresale {fm(K.PROTR, 1)}~mm bajo UT; el CAD no tiene el agujero & Fabricante (testera), CAD & a verificar',
    r'S-UA7-3 & Ranura del tubo & espesor de G1 + 2~mm & CAD (la ranura no está modelada) & a verificar',
    r'S-UA7-4 & Filete UT--tapa de la testera & 8~mm todo alrededor (común a BLT, BS y BSR) & Propuesta de diseño & a definir',
    r'S-U08 & Análisis del modelo & Análisis Directo, rigidez 0,8 & Modelo estructural & a verificar',
    r'S-PN2 & Posición «Rueda izq. -- centro der.» & corrida con 40~kN & Modelo estructural & a definir',
]
INTERP = [
    r'I-UA7-1 & Acción del refuerzo: N, V y M del extremo J de la barra aplicados en el baricentro de los filetes tubo--G1. Como el eje de la barra del modelo (30,5° de la vertical) no coincide con el del tubo real (15,3°), se calculan dos variantes y rige la mayor: A, fuerzas globales del modelo; B, esfuerzos locales del modelo sobre los ejes del tubo real.',
    r'I-UA7-2 & El grupo «Refuerzo» no figura en la lista de barras de alma de la Decisión interna D-107: se conservan los momentos y la torsión de su extremo.',
    r'I-UA7-3 & AISC J3-4 con $D_uT_b$ = 155~kN, la precarga ISO de t.14 (sin el 1,13), por el apriete del proyecto. Común a BLT, BS y BSR.',
    r'I-UA7-4 & Bulón ISO 10.9 como «threaded parts» de AISC t.J3.2 con $F_u$ = 1000~MPa: $F_{nt}$ = 750, $F_{nv}$ = 450~MPa (rosca en el plano). Común a BLT, BS y BSR.',
    r'I-UA7-5 & Barrido de la rosca de UT por AISC J4.2 (rotura por corte) sobre el área de corte del perfil básico M20$\times$2,5, y jerarquía nominal contra $A_sR_{m,\max}$. Común a BLT, BS y BSR.',
    r'I-UA7-6 & Bloque de corte de G: corte total contra el menor de los dos bloques ortogonales (hacia un borde lateral o de luz).',
    r'I-UA7-7 & Tracción de bulones con placa rígida y giro alrededor del baricentro: la tracción externa es mucho menor que la precarga y la unión no despega; sin efecto palanca.',
    r'I-UA7-8 & Base de G1: tensión normal elástica como suma de los máximos de cada término, sin las N1.',
    r'I-UA7-9 & ISO §6.3.2: largo de apriete $l_g$ = arandela + G (la base UT hace de tuerca). Común a BLT, BS y BSR.',
]


def main():
    sal = AQUI / 'salida'
    orden = sorted(E, key=lambda k: -E[k]['dcr'])
    Ue = E[orden[0]]['dcr']
    fo = sorted(FT, key=lambda k: -FT[k]['dcr'])
    Uf = FT[fo[0]]['dcr']
    d = Doc('Brida del refuerzo diagonal a la testera (BSR)', 'Puente recuperador Scrapper (Nómade) --- unión UA-7', 'Brida BSR (UA-7)',
            fecha='15 de diciembre de 2026')
    d.pre += '\\usepackage{shigley-tikz}\\usepackage{adjustbox}\n'
    port = [(f"Resistencia (AISC 360-22): {NOMBRES[k]}", E[k]['dcr'], k == orden[0] and Ue >= Uf) for k in orden[:5] if k != 'I1']
    port.append(("Control ISO 5049-1 §6.3: deslizamiento", E['I1']['dcr'], False))
    port.append((f"Fatiga (ISO 5049-1 §7): {FATN[fo[0]]}", Uf, Uf > Ue))
    d.portada(port, 'AISC 360-22 (rige); ISO 5049-1:1994 (cargas, control y fatiga)',
              'RISA-3D V19\\_Roz (estática) y V19\\_V2 (fatiga), contrapeso 35~kN', 'STEP 10.03 del 7 dic 2026',
              'memorias/puente/uniones/UA7-brida-BSR/calc.py',
              'S-UA7-1 (rosca del bulón en toda la base), S-UA7-2 (agujero en la tapa de la testera), S-UA7-3 (ranura del tubo), '
              'S-UA7-4 (filete base--testera), S-U08 (análisis directo), S-PN2 (una posición corrida con 40~kN).')
    # 1 objeto
    d.add(r"\section{Objeto, alcance y revisiones}" + r"""
Se verifica la unión abulonada entre el refuerzo diagonal de extremo del puente (tubo 80$\times$80$\times$6,35, grupo «1\_Refuerzo Puente C80» del modelo) y la testera.
Hay dos uniones iguales, una en cada extremo del puente (modelo: barras M265 y M272, nudos N4 y N3; STEP: $x$ = 1212, $z = \pm10\,369$).

\textbf{Piezas.} Base UT 1¼″ (31,75~mm) roscada, F-36, soldada a la tapa de la testera. Placa G ½″ con cartela G1 y dos rigidizadores N1, F-24, soldada al tubo. Seis bulones ISO~7412 M20$\times$60 10.9 con arandela ISO~7416, roscados en UT.

\textbf{Alcance.} Bulones, rosca de la base, placa G, cartela G1, tubo en la ranura, filetes tubo--G1, G1--G, N1--G y base--testera; estática y fatiga. Fuera del alcance: la testera (Fabricante) y la barra fuera de la unión.

\begin{table}[H]\centering\small\caption{Control de revisiones.}
\begin{tabular}{@{}llp{10cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 15 dic 2026 & Emisión.\\\bottomrule\end{tabular}\end{table}
""")
    # 2 normas
    d.add(r"\section{Normas y criterios de cálculo}" + "\n" + tabla('Norma & Cláusulas & Uso', [
        'ANSI/AISC 360-22 & B4.2, D2, t.D3.1, F11, J2.2b (t.J2.4), J2.4 (t.J2.5), J3.3--J3.11, t.J3.2, t.J3.3M, t.J3.4M, J4.1--J4.4 & Rige: resistencias (LRFD)',
        'ISO 5049-1:1994 & §6.1 t.10, §6.3.1, §6.3.2, t.12--t.15, §7.2.1, §7.3, t.18 (444, 448, 451), t.21, t.24 & Cargas ($\\nu$), control estático y fatiga',
        'IRAM-IAS U 500-42 / U 500-218 & t.~1 / t.~2 & Chapas F-24 y F-36; tubos grado I (Decisión interna D-94)'],
        '@{}p{3.2cm}p{6.6cm}p{5.2cm}@{}', 'Normas aplicadas.') + r"""
\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo llevan el coeficiente $\nu$ de la ISO (caso I 1,5; II 1,33; III 1,2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$, con el uso sin $\phi$ al lado. ISO: según cada cláusula. Factor de seguridad global limpio $n = \nu/(U/\phi)$. \hfill\textit{Decisión interna D-65, D-66, D-97, D-98}
\item Esfuerzos del modelo tal como salen del reporte, sin modelos propios; cada chequeo con una sola combinación y posición del carro. \hfill\textit{Decisión interna D-46, D-68}
\item Estática con V19\_Roz (LC 8--68 y 97--132); fatiga con V19\_V2, caso I $\div\,1{,}5$. \hfill\textit{Decisión interna D-67, D-70}
\item Precarga del M20 10.9: $F$ = 155~kN (ISO 5049-1 t.14), apriete controlado. \hfill\textit{Decisión interna (9 dic)}
\item Roscas: el barrido nunca se acepta; se calcula con el área nominal y el bulón debe romper antes. Toda pieza roscada es F-36. \hfill\textit{Criterio del subproyecto, D-26}
\item Filetes de 6~mm en las chapas de nudo, electrodo E70. Todo lo que está en contacto se suelda. \hfill\textit{Decisión interna D-94; regla de taller}
\item Fatiga: clase C; en los filetes, $\sigma_\perp$ con t.21 y su caso de t.18 (K4) y el corte con t.24, del mismo método elástico; techo $\sigma_D \le F_y/1{,}5$. Los bulones pretensados según §6.3 no requieren verificación a fatiga (§7.3). \hfill\textit{Decisión interna D-101, D-105}
\item La posición «Rueda izq.~--~centro derecho» está corrida con contrapeso de 40~kN: se informa el resultado sin ella. \hfill\textit{Supuesto S-PN2}
\end{enumerate}
""" + tabla('ID & Interpretación (pendiente de aprobación)', INTERP, '@{}lp{14.2cm}@{}', 'Interpretaciones.'))
    # 3 datos
    geo_t = tabla('Dato & Valor & Origen', [
        'Placa G (BSR-G) & 220$\\times$220$\\times$12,7, esquinas R~31,75, 6 agujeros $\\varnothing$22 & CAD',
        'Base UT (BSR-UT) & 220$\\times$220$\\times$31,75, 6 agujeros roscados M20 ($\\varnothing$17,5) & CAD',
        'Cartela G1 & 144,8 (base) $\\times$ 138,9, $t$ = 12,69, en el plano medio del grupo & CAD',
        'Rigidizadores N1 & 2 de 65$\\times$65$\\times$12,69 (despunte 10), a 46,3--59,0 del centro & CAD',
        f"Tubo & 80$\\times$80$\\times$6,35, eje a {fm(G['ang_step'], 1)}° de la vertical; ranurado sobre G1 en $L_w$ = {fm(G['LW'], 1)} & CAD",
        'Bulones & 2 filas ($x = \\pm80$) $\\times$ 3 columnas ($z$ = $-80$; 0; 80), bordes 30 & CAD',
        'Bulón & ISO 7412 M20$\\times$60 10.9, arandela ISO 7416 de 4~mm & CAD',
        f"Largo de apriete $l_g$ & {fm(G['LG'], 1)}~mm (arandela + G) & CAD; Interpretación I-UA7-9",
        f"Bulón bajo UT & {fm(G['PROTR'], 1)}~mm dentro de la tapa de la testera ({fm(K.T_TAPA, 1)}~mm) & CAD; Supuesto S-UA7-2",
        'Modelo: nudo de la testera & N4 (M265) y N3 (M272): solo refuerzo, testera y enlace rígido & Modelo estructural'],
        '@{}p{3.6cm}p{8.4cm}p{3.4cm}@{}', 'Geometría (mm).')
    mat = tabla('Pieza & Material & $F_y$ [MPa] & $F_u$ [MPa] & Origen', [
        'G, G1, N1 ($t \\le 16$) & F-24 (IRAM-IAS U 500-42) & 235 & 360 & Decisión interna D-94',
        'Base UT (roscada) & F-36 (IRAM-IAS U 500-42) & --- & 490 & Decisión interna D-26, D-94',
        'Tubo & IRAM-IAS U 500-218 grado I, $t_d = 0{,}93t$ & 205 & 310 & Decisión interna D-94',
        'Bulón & ISO 10.9: $R_{p0,2}$ 900, $R_m$ 1000--1200 & 900 & 1000 & ISO 5049-1 §6.3.1.3',
        'Metal de aporte & E70 & --- & 480 ($F_{EXX}$) & Decisión interna D-94'], '@{}p{3.2cm}p{4.6cm}ccp{3.2cm}@{}', 'Materiales.')
    d.add(r"\section{Datos de entrada}" + "\n" + r"""Ejes locales (los del modelo): $x$ a lo largo de la luz, $y$ vertical hacia arriba, $z$ lateral hacia afuera. Origen: centro del grupo de bulones en el plano de contacto G--UT. Superíndices de pieza: $^{G}$, $^{UT}$, $^{G1}$, $^{t}$ (tubo), $^{b}$ (bulón).
""" + rf"""
\begin{{figure}}[H]\centering
{esquema_corte()}
\caption{{Vista en la dirección de la luz: G, UT y tapa de la testera en corte por la fila de bulones $x=-80$; G1, N1 (trazos) y tubo detrás del plano de corte. Cotas en mm, desde bordes de pieza. Filetes con símbolo ISO~2553 (sistema A, cateto $z$).}}\label{{fig:corte}}\end{{figure}}
\begin{{figure}}[H]\centering
{esquema_planta()}
\caption{{Planta de la placa G con G1 y N1 (en corte) y los seis agujeros. Bulones numerados 1 a 6: fila $x=-80$ de $z=-80$ a $z=80$, luego fila $x=+80$.}}\label{{fig:planta}}\end{{figure}}
""" + geo_t + mat)
    # nomenclatura
    d.add(r"\section{Nomenclatura}" + "\n" + tabla('Símbolo & Unidad & Significado & Origen', [
        '$F$, $M$ & kN, kN$\\cdot$m & Fuerza y momento del extremo del refuerzo sobre la brida ($\\times\\nu$) & Modelo estructural',
        '$N$, $V_y$, $V_z$, $T$, $M_y$, $M_z$ & kN, kN$\\cdot$m & Esfuerzos locales del extremo de la barra (N $>$ 0 compresión) & Modelo estructural',
        '$\\nu$ & --- & Coeficiente de carga del caso ISO (1,5; 1,33; 1,2) & ISO 5049-1',
        '$M_0$ & kN$\\cdot$m & Momento respecto del centro del grupo de bulones & Cálculo',
        '$n_b$ & --- & Número de bulones (6) & CAD',
        '$x_i$, $z_i$ & mm & Posición del bulón $i$ & CAD',
        '$v_u$, $t_u$ & kN & Corte y tracción externa del bulón más cargado & Cálculo',
        '$A_b$, $A_s$ & mm$^2$ & Área nominal (314,2) y resistente (245) del M20 & Geometría; ISO t.14',
        '$F_{nt}$, $F_{nv}$ & MPa & Tensión nominal de tracción y de corte del bulón & AISC t.J3.2',
        '$F\'_{nt}$, $f_{rv}$ & MPa & Tracción nominal modificada y tensión de corte requerida & AISC J3.8',
        '$D_uT_b$ & kN & Precarga del bulón (155) & ISO t.14; I-UA7-3',
        '$\\mu$, $h_f$, $n_s$, $k_{sc}$ & --- & Rozamiento, rellenos, planos, reducción por tracción & AISC J3.9, J3.10',
        '$l_c$ & mm & Distancia libre en la dirección de la fuerza & CAD',
        '$d$, $P$, $D_1$, $D_2$ & mm & Diámetro nominal, paso, diámetro menor y medio de la rosca & Perfil básico M20$\\times$2,5',
        '$A_{SN}\'$, $A_{SB}\'$ & mm$^2$/mm & Área de corte de la rosca interna (en $d$) y externa (en $D_1$) & Cálculo',
        '$L_e$ & mm & Largo de rosca enganchado (31,75) & CAD; S-UA7-1',
        '$R_{m,\\max}$ & MPa & Resistencia máxima del bulón 10.9 (1200) & ISO 5049-1 §6.3.1.3',
        '$A_{gv}$, $A_{nv}$, $A_{nt}$ & mm$^2$ & Áreas bruta y neta a corte, neta a tracción & AISC J4.3',
        "$b'$, $p$ & mm & Brazo y ancho de G por bulón & CAD",
        '$b_W$, $L_w$ & mm & Ancho de Whitmore y largo soldado del tubo sobre G1 & CAD',
        '$q$ & N/mm & Fuerza por unidad de largo del filete & Método elástico',
        '$z$, $a$ & mm & Cateto y garganta del filete ($a = 0{,}707z$) & D-94; AISC J2.2a',
        '$F_{EXX}$, $k_{ds}$ & MPa, --- & Resistencia del electrodo (480) y factor direccional (1) & D-94; AISC J2.4',
        '$\\phi$ & --- & Factor de resistencia de cada cláusula & AISC 360-22',
        '$U$, $n$ & --- & Relación demanda/capacidad (DCR) y factor de seguridad global limpio & D-66',
        '$F$ (ISO), $T_a$, $N_a$, $\\nu_T$, $\\nu_a$, $\\varphi$, $l_g$ & kN, ---, mm & Precarga, fuerza transmisible, tracción adicional, seguridades, coef. de alargamiento, apriete & ISO 5049-1 §6.3',
        '$\\sigma_\\perp$, $\\tau$, $\\kappa$, $\\sigma_D$, $\\tau_D$ & MPa, --- & Tensiones de servicio, relación de ciclo y resistencias a fatiga & ISO 5049-1 §7'],
        '@{}p{3.3cm}p{1.7cm}p{7.4cm}p{2.8cm}@{}', 'Nomenclatura.'))
    # resumen
    filas = []
    for k in orden:
        r, r35 = E[k], E35[k]
        nm = NOMBRES[k]; ph = PHI.get({'B1': 'v', 'B2': 't', 'B3': 't', 'B4': 'sl', 'B5': 'br', 'B6': 'br', 'B7': 'str', 'B8': 'bs',
                                       'P1': 'fl', 'P2': 'y', 'P3': 'y', 'P4': 'r', 'P5': 'r', 'W1': 'w', 'W2': 'w', 'W3': 'w'}.get(k, 'v'), 1.0)
        b = k == orden[0]
        f = (f"{nm} & {REF[k]} & {POS[r['pos']]}, LC {r['lc']} ({r['caso']}), {r['var']} & {fm(r['dcr'], 3)} & {fm(r['dcr'] * ph if k != 'I1' else r['dcr'], 3)} & "
             f"{fm(r35['dcr'], 3)} & {estado(r['dcr'])}")
        filas.append(f"\\textbf{{{f.split(' & ')[0]}}} & " + ' & '.join(f.split(' & ')[1:]) if b else f)
    d.add(r"\section{Resumen de verificaciones}" + "\n" + r"\subsection{Resistencia estática}" + "\n" + tabla(
        'Verificación & AISC & Combinación (variante) & DCR & sin $\\phi$ & DCR$_{35}$ & Estado', filas, '@{}p{4.3cm}p{1.6cm}p{4.4cm}cccc@{}',
        'Relación demanda/capacidad de cada modo de falla. DCR$_{35}$: sin la posición corrida con 40~kN. En negrita, la que gobierna.', size='footnotesize'))
    ff = []
    for k in fo:
        r, r35 = FT[k], FT35[k]
        ff.append(f"{FATN[k]} & {fm(r['smax'], 1)} & {fm(r['sotro'], 1)} & {fm(r['kappa'], 2)} & {fm(r['cap'], 1)} & {fm(r['dcr'], 3)} & {fm(r35['dcr'], 3)} & {estado(r['dcr'])}")
    ff[0] = '\\textbf{' + ff[0].split(' & ')[0] + '} & ' + ' & '.join(ff[0].split(' & ')[1:])
    d.add(r"\subsection{Fatiga}" + "\n" + tabla(r'Filete (detalle) & $\sigma_{\max}$ & $\sigma_{otro}$ & $\kappa$ & adm. & DCR & DCR$_{35}$ & Estado', ff,
                                                '@{}p{4.6cm}ccccccc@{}', 'Fatiga ISO 5049-1 §7, clase C, tensiones de servicio en MPa.', size='footnotesize')
          + r"""Factores: las combinaciones traen $\nu$; AISC usa $\phi$ de cada cláusula; el factor limpio $n$ de cada paso es la resistencia nominal sobre el esfuerzo sin $\nu$. El análisis del modelo es el Método de Análisis Directo (rigidez 0,8, Supuesto S-U08).
""")
    # demanda
    rB = E['B1']; rW = E['W2']
    tabd = []
    for k in ('B1', 'B7', 'W2', 'P3'):
        r = E[k]; v = r['v']
        tabd.append(f"{NOMBRES[k]} & {POS[r['pos']]}, LC {r['lc']} & {r['barra']} {r['var']} & " + ' & '.join(fm(x, 2 if i < 3 else 3) for i, x in enumerate(v)))
    t = np.array(rB['aux']['t']); vv = np.array(rB['aux']['v']); F = np.array(rB['F'])
    eq = [rf"\textstyle\sum t_i &= {kn(t.sum(), 3)} = F_y = {kn(F[1], 3)}\ \mathrm{{kN}}",
          rf"\textstyle\sum v_{{x,i}} &= {kn(vv[:, 0].sum(), 3)} = F_x = {kn(F[0], 3)};\quad \sum v_{{z,i}} = {kn(vv[:, 1].sum(), 3)} = F_z = {kn(F[2], 3)}\ \mathrm{{kN}}"]
    d.add(r"\section{Demanda}\label{sec:dem}" + rf"""
\textbf{{Origen.}} En el modelo, el extremo J del refuerzo llega a un nudo propio sobre la testera (N4 para M265 y N3 para M272), donde solo concurren la testera y un enlace rígido: toda la acción de la barra pasa por esta brida. Se barren las 7 posiciones del carro, las combinaciones de los casos I, II y III y las dos barras.

\textbf{{Geometría del modelo y del CAD.}} El eje del refuerzo del modelo forma {fm(G['ang_risa'], 1)}° con la vertical ($L$ = {fm(G['L_risa'], 0)}~mm); el tubo real, {fm(G['ang_step'], 1)}°. Por eso se calculan las variantes A y B de la Interpretación I-UA7-1.

\textbf{{Traslado.}} Las acciones se aplican en el baricentro de los filetes tubo--G1, $r_A$ = ({fm(G['P_APP'][0], 1)}; {fm(G['P_APP'][1], 1)}; {fm(G['P_APP'][2], 1)})~mm, y se llevan a cada grupo resistente con $M_c = M + (r_A - c)\times F$.
""" + tabla('Chequeo & Posición & Barra, var. & $N$ & $V_y$ & $V_z$ & $T$ & $M_y$ & $M_z$', tabd, '@{}p{3.6cm}p{2.9cm}p{1.6cm}cccccc@{}',
            'Esfuerzos locales del extremo J ($\\times\\nu$; kN y kN$\\cdot$m) de las combinaciones que gobiernan.', size='footnotesize')
          + paso('Control de equilibrio del grupo de bulones', al(*eq), 'Combinación del chequeo «Bulón a corte»',
                 'La suma de las fuerzas de los bulones devuelve la acción aplicada.'))
    # verificaciones
    d.add(r"\section{Verificaciones de resistencia}" + "\n" + r"\subsection{Bulones y rosca}" + "\n" + b_bulon()
          + r"\subsection{Separaciones y distancias a borde}" + "\n" + tabla('Dato & Valor & Mínimo / máximo & Norma & Estado', [
              f"Separación entre bulones & {fm(G['sep'], 0)} & $\\ge 2\\tfrac23 d$ = 53,3 & AISC J3.3 & {estado(53.3 / G['sep'])}",
              f"Borde (recto) & {fm(G['borde'], 0)} & $\\ge$ 26 & AISC t.J3.4M & {estado(26 / G['borde'])}",
              f"Borde (esquina R~31,75) & {fm(G['borde_esq'], 1)} & $\\ge$ 26 & AISC t.J3.4M & {estado(26 / G['borde_esq'])}",
              f"Borde máximo & {fm(G['borde'], 0)} & $\\le \\min(12t;150)$ = 150 & AISC J3.5 & \\cumple",
              f"Filete UT--tapa & 8 & $\\ge$ 6 (tapa 15,9) & AISC t.J2.4 & \\cumple",
              f"Filetes de 6 & 6 & $\\ge$ 5 (tubo 6,35) / 6 (12,7 con 12,7) & AISC t.J2.4 & \\cumple",
              f"Filete sobre el borde del tubo & 6 & $\\le t = 6{{,}}35$ & AISC J2.2b & \\cumple"],
              '@{}p{4cm}cp{3.6cm}p{2.4cm}c@{}', 'Geometría de la unión (mm).')
          + r"\subsection{Chapas y tubo}" + "\n" + b_chapas() + r"\subsection{Filetes}" + "\n" + b_filetes()
          + r"\subsection{Control ISO 5049-1 de los bulones}" + "\n" + b_iso())
    # fatiga
    cic = R['ciclos']
    fs = []
    for k in fo:
        r = FT[k]
        fs.append(chequeo(f"Fatiga: {FATN[k]}", f"{POS[r['pos']]}, LC {r['lc']}, barra {r['barra']}, variante {r['var']}",
                          f"$|\\sigma_{{\\max}}| = {fm(abs(r['smax']), 1)}$ MPa", f"adm. = {fm(r['cap'], 1)} MPa", r['dcr']))
        tipo = 'tau' if k.endswith('tau') else 'sigma'
        fs.append(paso('Ciclo y resistencia', al(
            rf"\kappa &= \frac{{\sigma_{{otro}}}}{{\sigma_{{\max}}}} = \frac{{{fm(r['sotro'], 1)}}}{{{fm(r['smax'], 1)}}} = {fm(r['kappa'], 2)}",
            rf"{'\\tau_D' if tipo == 'tau' else '\\sigma_D'} &= \boxed{{{fm(r['cap'], 1)}\MPa}};\quad U = \frac{{|\sigma_{{\max}}|}}{{\mathrm{{adm.}}}} = \boxed{{{fm(r['dcr'], 3)}}}"),
            'ISO 5049-1 §7.3, ' + ('t.24' if tipo == 'tau' else 't.21, K4 (t.18 ' + G['grupos'][k[:2]]['caso18'] + ')'),
            'Mayor y menor valor del mismo punto del filete en las 7 posiciones $\\times$ LC 8--17, $\\div1{,}5$.'))
    d.add(r"\section{Verificación a fatiga}" + rf"""
Clase de solicitación C ($N = {fm(cic['N'] / 1e6, 2)}\cdot10^6$ ciclos: {fm(cic['pasadas'] / 1e5, 2)}$\cdot10^5$ pasadas y {fm(cic['arranques'] / 1e6, 2)}$\cdot10^6$ arranques; ISO 5049-1 §7.2.1; Decisión interna D-TR9). Los bulones de alta resistencia pretensados que cumplen §6.3 no requieren verificación a fatiga (ISO 5049-1 §7.3). El ciclo de cada punto se arma dentro de cada combinación del caso~I, recorriendo las 7 posiciones del carro (batch); rige la combinación de mayor DCR.
""" + ''.join(fs))
    # supuestos
    d.add(r"\section{Supuestos vigentes y pendientes}\label{sec:sup}" + "\n" + tabla('ID & Dato & Valor & Origen & Estado', SUPUESTOS,
                                                                                    '@{}p{1.4cm}p{4.0cm}p{4.6cm}p{3.2cm}p{1.6cm}@{}', 'Supuestos vigentes.', size='footnotesize')
          + r"""\textbf{Pendientes}
\begin{enumerate}[nosep]
\item Confirmar el largo de rosca del bulón (S-UA7-1): con el vástago liso por debajo de la cara superior de UT el bulón no entra en la rosca.
\item Confirmar en la testera el agujero pasante para el extremo del bulón (S-UA7-2) o acortar el bulón a M20$\times$50 (sobresale 1,6~mm).
\item Aprobar las interpretaciones I-UA7-1 a I-UA7-9 y el filete base--testera (S-UA7-4).
\end{enumerate}

\textbf{Referencias.} ANSI/AISC 360-22, \emph{Specification for Structural Steel Buildings}. ISO 5049-1:1994, \emph{Mobile equipment for continuous handling of bulk materials --- Part 1: Rules for the design of steel structures}. IRAM-IAS U 500-42:2000 y U 500-218:2004.
""")
    rc, err = d.compilar(sal, 'memoria-UA7-brida-BSR')
    print('pdflatex', rc, err[:5])


if __name__ == '__main__':
    main()
