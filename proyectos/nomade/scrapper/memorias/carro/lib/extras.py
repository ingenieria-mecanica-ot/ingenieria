"""Verificaciones propias de NC-14 (pivote del redler) y NC-17 (soporte del pistón): pasador, orejas, bulones, nervios y su fatiga."""
import json, pickle
import numpy as np
import calc_nudos as C, pivotes as P, fatiga as F
from doc import al, paso, chequeo, tabla, fm, esc
B, V = C.B, C.V; D = pickle.load(open(C.AQ.parent / 'datos/P.pkl', 'rb')); T = 15.88; BR = r'\quad '


def barrer(q, fn=None):
    """{chequeo: (uso, comb, fuerzas)} con la combinación y el lado que gobiernan."""
    o = {}
    for i, l in enumerate(D['LC']):
        cs = C.caso(l)
        if not cs: continue
        for lado, r, v in (('izquierdo', 'RPI', 'M131'), ('derecho', 'RPD', 'M132')):
            s = D['S'][r][i, 4]; f = (s[2], -s[1], s[0]) if q == 'PV' else (D['S'][v][i, 0, 0],)
            for n, u in ((fn or P.pv)(*f, cs, esp=r == 'RPI') if q == 'PV' else P.pt(f[0], cs)).items():
                if u > o.get(n, (-1,))[0]: o[n] = (float(u), f"{C.LC[l].strip(chr(32) + chr(34))}, lado {lado}", [float(x) for x in f])
    return o


def serie(q):
    I = [D['LC'].index(l) for l in range(4, 14)]
    if q == 'PV': return [np.stack([D['S'][r][I, 4, 2], -D['S'][r][I, 4, 1], D['S'][r][I, 4, 0]], -1) / 1.5 for r in ('RPI', 'RPD')]
    return [D['S'][v][I, 0, 0][:, None] / 1.5 for v in ('M131', 'M132')]



FORM = {
 'rotura a tracción en el agujero (D5-1)': (r"\phi P_n &= 0{,}75\,F_u\,\textstyle\sum 2\,t\,b_e,\qquad b_e = \min(2t+16;\ b)", 'AISC 360-22 D5.1(a), ec.~D5-1'),
 'rotura a corte del borde (D5-2)': (r"\phi P_n &= 0{,}75\cdot0{,}6\,F_u\,\textstyle\sum 2\,t\,(a + d/2)", 'AISC 360-22 D5.1(b), ec.~D5-2'),
 'aplastamiento (J7-1)': (r"\phi R_n &= 0{,}75\cdot1{,}8\,F_y\,d\,\textstyle\sum t", 'AISC 360-22 D5.1(c) y J7, ec.~J7-1'),
 'corte del pasador': (r"\phi R_n &= 0{,}75\cdot0{,}563\,F_u\,\pi d^2/4,\quad d=50\mm", 'AISC 360-22 J3.7 y t. J3.2; un plano de corte'),
 'pasador, flexión con tracción': (r"M &= P\cdot23{,}7,\quad \phi M_n = 0{,}90\,F_y\min\left(\frac{d^3}{6},\ 1{,}6\frac{\pi d^3}{32}\right),\quad U = \frac{M}{\phi M_n}+\left(\frac{Y}{0{,}90F_y\,\pi d^2/4}\right)^2", 'AISC 360-22 F11.1; Manual AISC 15.ª, ec.~9-1; brazo del plano medio de EN1 a la mitad de la soldadura interior'),
 'rosca M42 del pasador a tracción': (r"\phi R_n &= 0{,}75\cdot0{,}75\,F_u\,\pi\,42^2/4", 'AISC 360-22 J3.7 y t. J3.2; toma el empuje $Y$'),
 'cordones del pasador a EN2': (r"q &= \left|\mathbf F/L_w+\boldsymbol\omega\times\mathbf r\right|_{\max},\quad L_w = 2\,\pi\cdot50\mm,\quad U = q/\phi r_n\ (h = 10\mm)", 'AISC 360-22 J2.4, ec.~J2-4, y t. J2.1: el chaflán de 12 mm a 45° da garganta de 9 mm y se toma la del filete, 7,07'),
 'EN2, flexión junto al pasador': (r"d &= 35\ \mathrm{a}\ 55\mm\\ U &= \frac{M}{0{,}90F_y Z}+\frac{M_p}{0{,}90F_y Z_p}+\left(\frac{F_n}{0{,}90F_y A}\right)^2 + \left(\frac{\sqrt{F_t^2+Y^2}}{0{,}60F_y A} + \frac{T}{0{,}90\cdot0{,}60F_y\,b t^2/2}\right)^2", 'AISC 360-22 F11.1, J4.2 y H3.3; Manual AISC 15.ª, ec.~9-1. Rectas entre la soldadura del pasador y el primer bulón'),
 'corte del pasador del cilindro': (r"\phi R_n &= 2\cdot0{,}75\cdot0{,}563\,F_u\,\pi d^2/4", 'AISC 360-22 J3.7 y t.~J3.2'),
 'flexión del pasador': (r"M &= P\,b,\quad \phi M_n = 0{,}90\,F_y\,d^3/6", 'AISC 360-22 F11.1; Manual AISC 15.ª, parte 7'),
 'EN1, flexión lateral sobre el larguero': (r"b &= 40+20+60\tan30^\circ = 94{,}6\mm\\ U &= \frac{60\,|Y|}{0{,}90F_y\,b\,t^2/4} + \frac{60\,|X|}{0{,}90F_y\,t\,b^2/4} + \left(\frac{Z}{0{,}90F_y\,b\,t}\right)^2 + \left(\frac{\sqrt{X^2+Y^2}}{0{,}60F_y\,b\,t}\right)^4", 'AISC 360-22 F11.1; Manual AISC 15.ª, ec.~9-1'),
 'filetes z6 de EN1 a la cara del larguero, con el empuje lateral': (r"q_Y &= \frac{|Y|\,(1+60/80)}{2\,b},\quad q_P = \frac{P}{4\,b},\quad U = \frac{\sqrt{q_Y^2+q_P^2}}{\phi r_n}", 'AISC 360-22 J2.4, ec.~J2-4; el larguero toma el momento con una cupla entre sus caras de arriba y de abajo (80 mm)'),
 'filetes z6 de EN1 a los tubos': (r"q &= \left|\mathbf F/L_w+\boldsymbol\omega\times\mathbf r\right|_{\max},\quad U = q/\phi r_n", 'AISC 360-22 J2.4, ec.~J2-4'),
 'filetes z5 de EN1 a la cara del larguero, con el empuje lateral': (r"q_Y &= \frac{|Y|\,(1+60/80)}{2\,b},\quad q_P = \frac{P}{4\,b},\quad U = \frac{\sqrt{q_Y^2+q_P^2}}{\phi r_n}", 'AISC 360-22 J2.4, ec.~J2-4; el larguero toma el momento con una cupla entre sus caras de arriba y de abajo (80 mm)'),
 'filetes z5 de EN1 a los tubos': (r"q &= \left|\mathbf F/L_w+\boldsymbol\omega\times\mathbf r\right|_{\max},\quad U = q/\phi r_n", 'AISC 360-22 J2.4, ec.~J2-4'),
 'pared de los tubos junto al filete': (r"\phi r_n &= 0{,}75\cdot0{,}6\,F_u\cdot0{,}93\cdot6{,}35", 'AISC 360-22 J4.2, ec.~J4-4'),
 'filetes z3 de EN11 a los tubos': (r"q &= \left|\mathbf F/L_w + \boldsymbol\omega\times\mathbf r\right|_{\max},\quad U = q/\phi r_n", 'AISC 360-22 J2.4; Manual AISC 15.ª, parte 8'),
 'EN2, flexión y torsión en la línea del primer bulón': (r"M &= |Y\,d - F_n\,e|,\quad T = |F_t\,e - Y\,s|\\ U &= \frac{M}{0{,}90F_y Z} + \frac{M_p}{0{,}90F_y Z_p} + \left(\frac{F_n}{0{,}90F_y A}\right)^2 + \left(\frac{\sqrt{F_t^2+Y^2}}{0{,}60F_y A} + \frac{T}{0{,}90\cdot0{,}60F_y\,b t^2/2}\right)^2", 'AISC 360-22 F11.1, J4.2 y H3.3; Manual AISC 15.ª, ec.~9-1. $s$: distancia del pasador al centro de la línea. Se recorren las rectas que pasan por el primer bulón, de 15° a 165°, y queda la peor'),
 'bulones M20 a corte': (r"\phi r_{nv} &= 0{,}75\,F_{nv}A_b,\quad F_{nv} = 469\MPa", 'AISC 360-22 J3.7, ec.~J3-1; Manual AISC 15.ª, parte 7 (grupo excéntrico, elástico)'),
 'bulones M20 a tracción con corte': (r"F'_{nt} &= 1{,}3F_{nt} - \frac{F_{nt}}{\phi F_{nv}}f_{rv} \le F_{nt},\quad F_{nt} = 780\MPa", 'AISC 360-22 J3.8, ec.~J3-3a'),
 'aplastamiento en los bulones': (r"\phi r_n &= 0{,}75\cdot2{,}4\,d\,t\,F_u", 'AISC 360-22 J3.11'),
 'EN11, tracción y flexión fuera del plano': (r"U &= \frac{P}{0{,}90F_y\,b\,t} + \frac{P\,e}{0{,}90F_y\,b\,t^2/4},\quad b=118,\ e=8{,}5\mm", 'AISC 360-22 J4.1 y F11.1'),
 'EN7, tracción y flexión fuera del plano': (r"U &= \frac{P}{0{,}90F_y\,b\,t} + \frac{P\,e}{0{,}90F_y\,b\,t^2/4},\quad b=72,\ e=4{,}8\mm", 'AISC 360-22 J4.1 y F11.1; ancho junto al ojo'),
}


def bandas(o, pie):
    s = ''
    for n, (u, cb, f) in sorted(o.items(), key=lambda z: -z[1][0]):
        k = n.split(', ', 1)[1] if n not in FORM else n; eq, ref = FORM[k]
        v = rf"X &= {fm(f[0], 1)},\quad Y = {fm(f[1], 1)},\quad Z = {fm(f[2], 1)}\kN" if len(f) == 3 else rf"P &= {fm(abs(f[0]), 1)}\kN"
        L = [w for w in ('agujero (D5-1)', 'borde (D5-2)', 'aplastamiento (J7-1)', 'corte del pasador') if w in n]; dm = np.hypot(f[0], f[2]) if len(f) == 3 else abs(f[0])
        dc = (fm(dm, 1) + ' kN', fm(dm / u, 1) + ' kN') if L else ('---', '---')
        s += chequeo(esc(n[0].upper() + n[1:]), cb, *dc, u) + paso('Fórmula, fuerzas y resultado', al(eq, v + rf"\quad\Rightarrow\quad U = \boxed{{{fm(u, 2)}}}"), ref)
    return s


def fatiga(q, casos):
    """casos: [(nombre, cat, caso, función f->tensión[puntos], kw)]"""
    o = []; s = ''; Ss = serie(q)
    for n, cat, cs, g, kw in casos:
        r = max((F.evaluar((lambda a: a.reshape(1, 10, -1) if a.ndim < 3 else a[None])(np.array([g(f) for f in S])), cat, **kw) for S in Ss), key=lambda r: r['U']); o.append((n, r['U']))
        s += chequeo(esc(n), 'caso I', fm(r['dS'], 1) + ' MPa', fm(r['FSR'], 0) + ' MPa', r['U']) + paso('Rango y admisible', al(rf"\Delta\sigma &= {fm(r['dS'], 1)}\MPa,\quad n = {fm(r['n'] / 1e5, 2)}\cdot10^5,\quad U = \boxed{{{fm(r['U'], 2)}}}"), f'AISC 360-22 t.~A-3.1, {cs}', f'Categoría {cat.replace("C2", "C" + chr(39) * 2)}.')
    return o, s


F.LCS = list(range(4, 14)); F.QUIETO = list(range(10))


def _g(f): return np.array([f[0], -abs(f[1]), f[2]])                     # del carro sobre el redler, +Y hacia afuera: el empuje es siempre hacia adentro


def _tb(f):
    """Tensión por bulón con el 20 % de la carga (junta de acero apretada según t. J3.1M, ap. 3.4(b))."""
    return .2 * P.Q.bulones(_g(f), P.YA - P.YC1)[0] * 1e3 / 245


def piv_prop():
    o = barrer('PV'); t1, t2 = P.T1, P.T2; w1 = 40 + 20 + 60 * np.tan(np.pi / 6); ex_ = P.YA - P.YC1 + t2 / 2
    def lin(SS):
        def g(f):
            F2 = _g(f); r = []
            for s in SS:
                n = np.cos(np.radians(s['th'])) * P.Q.TT + np.sin(np.radians(s['th'])) * P.Q.AA; r.append((F2[1] * s['d'] - (F2 @ n) * ex_) * 1e3 / (s['b'] * t2 ** 2 / 6) + abs(F2 @ n) * 1e3 / (s['b'] * t2))
            return np.array(r)
        return g
    def cord(f):
        F = _g(f) * 1e3; th = np.arange(0, 360, 6) * np.pi / 180; Pw = np.array([(25 * np.cos(a), y, 25 * np.sin(a)) for y in (P.YA + 6, P.YA + t2) for a in th]); w = np.full(len(Pw), np.pi * 50 / len(th))
        return _q(Pw, w, F, np.array([0, P.YC1, 0])) / 7.07
    casos = [('EN1, pie del filete sobre el larguero', 'C', 'caso 5.7', lambda f: (abs(f[1]) * 60e3 / (w1 * t1 ** 2 / 6) + abs(f[0]) * 60e3 / (t1 * w1 ** 2 / 6) + f[2] * 1e3 / (w1 * t1)), {}),
             ('EN1, garganta de los filetes a los tubos', 'F', 'caso 8.2', _ft14, {}),
             ('EN1, sección neta en el agujero del pasador', 'E', 'caso 2.4', lambda f: np.hypot(f[0], f[2]) * 1e3 / (2 * P.BO * t1), dict(fmax=.66 * P.FY1)),
             ('EN2, línea del primer bulón', 'B', 'caso 2.2', lin(P.SEC), dict(fmax=.66 * P.FY1)),
             ('EN2, pie de la soldadura del pasador', 'C', 'caso 5.7', lin(P.SECP), {}),
             ('Pasador, pie de la soldadura', 'C', 'caso 5.7', lambda f: np.array([f[0], f[2]]) * 1e3 * (P.YA + 6 - P.YC1) / (np.pi * 50 ** 3 / 32) + abs(f[1]) * 1e3 / 1963, {}),
             ('Pasador, garganta de la soldadura', 'F', 'caso 8.2', cord, {}),
             ('Pasador, rosca M42', 'G', 'caso 8.5', lambda f: abs(f[1]) * 1e3 / P.AR42, {}),
             ('Bulones M20 de EN2, tracción (20 % de la carga, con el apriete)', 'G', 'caso 8.5', _tb, {})]
    fo, fs = fatiga('PV', casos)
    dat = r"""\subsubsection*{Piezas de la alternativa A}
El redler gira sobre un pasador de $\varnothing 50$ mm. La placa EN1 va ranurada en el larguero y en la columna de la testera. El pasador va soldado a la placa EN2, que se abulona a la placa lateral del redler con 4 bulones M20 10.9; entra en el agujero de EN1 desde afuera y lleva una tuerca M42 con chaveta en la punta interior. Ejes: $X$ a lo largo del puente, $Y$ según el eje del pasador, $Z$ vertical.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{pivote-hoy-propuesta.png}\caption{Pivote en el CAD (HOY) y con EN1 y EN2 de 25,4 mm y el pasador soldado (PROPUESTA, en rojo).}\end{figure}
""" + tabla('Pieza & Medidas [mm] & Material & Origen', ['EN1 & PL 25,4, contorno del CAD; agujero $\\varnothing 51$; borde 24,5 & F-36, $F_y=345$, $F_u=490$ & Propuesta D-CR19', 'EN2 & PL 25,4, contorno del CAD, sin nervios & F-36, $F_y=345$, $F_u=490$ & Propuesta D-CR19', 'Pasador & $\\varnothing 50$, punta interior con rosca M42×4,5, tuerca y chaveta; en voladizo desde EN2 & redondo soldable, exigido $F_y\\ge225$, $F_u\\ge360$ & Supuesto S-CR24', 'Soldadura del pasador & chaflán de 12 mm a 45° al ras, del lado de EN1; filete de 10 mm del lado de afuera & E70 & Propuesta D-CR19', 'Arandelas & anillos de 4,76, $\\varnothing 51/75$, uno a cada lado de EN1 & F-24 & Propuesta D-CR19', 'Bulones & 4 M20 10.9 por placa, apretados a 179 kN & Grupo 150 & Supuesto S-CR21; Decisión interna D-126'], '@{}lp{5.2cm}p{2.6cm}p{4cm}@{}', 'Piezas del pivote.')
    nm = max(abs(D['S'][m][i, :, 0]).max() for m in ('M129', 'M130') for i, l in enumerate(D['LC']) if C.caso(l)); um = V.filete(nm * 1e3 / (4 * 100), 3, 'III', Fy_base=B.FY_TUBO)['dcr']
    o50 = chequeo('Diagonal 50×50 a EN1, filetes de la ranura', 'III-5a', fm(nm, 1) + ' kN', fm(nm / um, 1) + ' kN', um) + paso('Cuatro filetes de cateto 3 y 100 mm de solape', al(rf"q &= {fm(nm, 1)}\cdot10^3/(4\cdot100) = {fm(nm * 2.5, 0)}\ \mathrm{{N/mm}},\quad U = \boxed{{{fm(um, 2)}}}"), 'AISC 360-22 J2.4, ec.~J2-4')
    ver = r"\subsubsection*{Verificación de la alternativa A}" + '\n' + r"Fuerza del carro sobre el redler en el pasador, con $P=\sqrt{X^2+Z^2}$; la del redler sobre EN1 es la opuesta. El redler empuja a EN1 siempre hacia afuera: la tuerca de la punta interior toma ese empuje $Y$ y lo lleva por el pasador a EN2. $P$ pasa por corte y flexión del pasador a su soldadura con EN2, y de ahí a los 4 bulones. La chapa del redler, que recibe esos bulones, es de un Tercero y no se verifica en esta memoria: por bulón recibe hasta @T@ kN de tracción y @V@ kN de corte." + '\n' + bandas(o, '')
    bt = [P.Q.bulones(_g((s[2], -s[1], s[0])), P.YA - P.YC1) for i, l in enumerate(D['LC']) if C.caso(l) for s in (D['S']['RPI'][i, 4], D['S']['RPD'][i, 4])]
    ver = ver.replace('@T@', f'{max(b[0].max() for b in bt):.0f}').replace('@V@', f'{max(b[1].max() for b in bt):.0f}')
    return dict(res=[(f'Pivote: {n}', u[0]) for n, u in sorted(o.items(), key=lambda z: -z[1][0])] + [('Diagonal 50×50 a EN1, filetes de la ranura', um)], ver=ver, verfat=fs, fat=[(f'Pivote: {n}', u) for n, u in fo], datos=dat, o50=o50, port='material del pasador',
                sup=['S-CR24 & Material del pasador $\\varnothing 50$, soldable & $F_y \\ge 225$ MPa, $F_u \\ge 360$ MPa & El CAD no lo indica & a definir', 'S-CR21 & Clase de los bulones M20 del pivote y del soporte del pistón & 10.9 & El CAD no la indica & a verificar'])


NOE = 'Como A, con EN1 y EN2 de 38,1 (1½″) en F-24'
A14 = [('A (recomendada)', 'EN1 y EN2 de 25,4 (1″), F-36; pasador Ø50 soldado a EN2', 0), ('B', 'Como A, con EN2 de 28,58 (1⅛″)', 1), ('C', 'Como A, con EN2 de 31,75 (1¼″)', 2), ('---', NOE, 7),
       ('---', 'Como A, con EN1 de 22,23 (⅞″)', 3), ('---', 'Como A, con EN1 de 19,05 (¾″)', 4), ('---', 'Como A, con EN2 de 22,23 (⅞″)', 5), ('---', 'Como A, con EN1 y EN2 de 31,75 (1¼″) en F-24', 6)]


def tex(s):
    for a, b in (('Ø', r'$\varnothing$'), ('1⅛″', r"$1\tfrac18''$"), ('1¼″', r"$1\tfrac14''$"), ('1½″', r"$1\tfrac12''$"), ('⅞″', r"$\tfrac78''$"), ('¾″', r"$\tfrac34''$"), ('⅜″', r"$\tfrac38''$"), ('½″', r"$\tfrac12''$"), ('¼″', r"$\tfrac14''$"), ('1″', r"$1''$")): s = s.replace(a, b)
    return s


def alternativas(filas, pie, noentra=()):
    """filas: (letra, cambio, uso de resistencia, qué gobierna, uso de fatiga)."""
    ok = lambda a, b: 'Verifica' if max(a, b) <= 1 else 'No verifica'
    return tabla('Alt. & Cambio & Resistencia & Gobierna & Fatiga & Estado', [f"{l} & {tex(c)} & {fm(a, 2)} & {esc(g)} & {fm(b, 2)} & {'No entra' if c in noentra else ok(a, b)}" for l, c, a, g, b in filas], '@{}p{2.8cm}p{4.3cm}cp{3.3cm}cl@{}', pie, size='footnotesize')


def alt(): return json.loads((C.AQ.parent / 'datos/alternativas.json').read_text())


CAB = r"""\section{Propuestas}
Las secciones anteriores verifican las piezas del CAD vigente. Esta sección reúne los cambios que se proponen; ninguno está aplicado. Los usos salen del mismo procedimiento y de las mismas combinaciones.
"""


def prop_g6(nota=''):
    A = alt()['g6']; N = {0: ('HOY', 'PL 6,35 (¼″)'), 1: ('---', 'PL 6,35 con 25 mm más de solape del tubo'), 3: ('B', 'PL 7,94'), 4: ('A (recomendada)', 'PL 9,53 (⅜″)'), 5: ('C', 'PL 12,7 (½″)')}
    return r"\subsection*{Cartela G6: más espesor}" + "\n" + r"La cartela G6 de 6,35 mm no cierra a fatiga en el nudo N64, en la sección de Whitmore. Gobierna la flexión fuera de su plano, que da el corte de la barra M172: por eso el uso baja casi con el cuadrado del espesor. Alargar el solape no ayuda, porque el ancho ya está limitado por el borde de la chapa." + nota + r" Los cordones y el contorno no cambian; la ranura del tubo se ensancha con la chapa. Son 4 cartelas en el carro (nudos N10, N14, N60 y N64), y los usos son los de la más exigida." + "\n" + \
        alternativas([(*N[k], A[k][2][1], A[k][2][0][1].replace('#1', ''), A[k][3][1]) for k in (0, 4, 3, 5, 1)], 'Cartela G6: alternativas.') + r"\par Se recomienda la alternativa A: deja margen a fatiga y desde ese espesor gobiernan los filetes, así que una chapa más gruesa no baja el uso a resistencia. Plano SCR-NR-04." + "\n"


def pv_hoy(X, Y, Z, cs, esp=False):
    """Pivote del CAD V8: EN1 y EN2 de 15,88 F-24, pasador de 40, filetes z5. El taco EN3-EN2 está en contacto, sin soldadura indicada: toda la fuerza va por EN2."""
    p = np.hypot(X, Z); t = T; r = {'EN1, ' + k: v for k, v in P.oreja(p, 40, 40.5, [(t, 29.7)], 29.7).items()}; Fy = P.FY; e, w = 60., 94.6
    r['EN1, flexión lateral sobre el larguero'] = P.interp(abs(Y) * e * 1e3 / (.9 * Fy * w * t ** 2 / 4) + abs(X) * e * 1e3 / (.9 * Fy * t * w ** 2 / 4), abs(Z) * 1e3 / (.9 * Fy * w * t), np.hypot(X, Y) * 1e3 / (.6 * Fy * w * t), 0, 0)
    q = np.hypot(abs(Y) * (1 + e / 80) * 1e3 / (2 * w), p * 1e3 / (4 * w)); r['filetes z5 de EN1 a la cara del larguero, con el empuje lateral'] = V.filete(q, 5, cs, Fy_base=B.FY_TUBO)['dcr']
    q = np.linalg.norm(_q(*_cord(t), np.array([X, Y, Z]) * 1e3, np.zeros(3)), axis=1).max(); r['filetes z5 de EN1 a los tubos'] = V.filete(q, 5, cs, Fy_base=B.FY_TUBO)['dcr']
    r['pared de los tubos junto al filete'] = q / (.75 * .6 * B.FU_TUBO * 6.35 * B.K_T)
    G = np.array([X, Y * (-1 if esp else 1), Z]); Tb, vb = P.Q.bulones(G, EXC)
    for a, b in zip(np.maximum(Tb, 0), vb):
        for k, u in P.m20(b, a, t).items(): r['EN2, ' + k] = max(r.get('EN2, ' + k, 0), u)
    r['EN2, flexión y torsión en la línea del primer bulón'] = P.Q.en2(G, t, P.Q.CAD, EXC, SHOY)['u']; return r


EXC = 5 + T / 2; SHOY = P.Q.secciones(T, P.Q.CAD)


def nc14():
    pr = piv_prop(); o = barrer('PV', pv_hoy); w1 = 94.6; cr = _cord(T)
    casos = [('EN1, pie del filete sobre el larguero', 'C', 'caso 5.7', lambda f: (abs(f[1]) * 60e3 / (w1 * T ** 2 / 6) + abs(f[0]) * 60e3 / (T * w1 ** 2 / 6) + f[2] * 1e3 / (w1 * T)), {}),
             ('EN1, garganta de los filetes a los tubos', 'F', 'caso 8.2', lambda f: _q(*cr, np.array(f) * 1e3, np.zeros(3)) / (.707 * 5), {}),
             ('EN1, sección neta en el agujero del pasador', 'E', 'caso 2.4', lambda f: np.hypot(f[0], f[2]) * 1e3 / (2 * 29.7 * T), dict(fmax=.66 * P.FY)),
             ('Bulones M20 de EN2, tracción (20 % de la carga, con el apriete)', 'G', 'caso 8.5', lambda f: .2 * P.Q.bulones(_g(f), EXC)[0] * 1e3 / 245, {})]
    fo, fs = fatiga('PV', casos); A = alt()['pivote']
    dat = r"""\subsection*{Pivote del redler}
El redler gira sobre un pasador de $\varnothing 40$ mm. La placa EN1 va ranurada en el larguero y en la columna de la testera. La placa EN2 (afuera) se abulona a la placa lateral del redler con 4 bulones M20 10.9; la placa EN3 (adentro) se une a EN2 con un taco de 80×25,4×15,6 mm, que toca a las dos placas. El CAD no indica la soldadura del taco: por eso toda la fuerza se lleva por EN2, y el pasador, EN3 y el taco quedan sin verificar. Ejes: $X$ a lo largo del puente, $Y$ según el eje del pasador, $Z$ vertical.
""" + tabla('Pieza & Medidas [mm] & Material & Origen', ['EN1 & PL 15,88; agujero $\\varnothing 40{,}5$; borde 29,7 & F-24, $F_y=235$, $F_u=360$ & CAD', 'EN2 & PL 15,88 con dos nervios de 60×15,88 & F-24, $F_y=235$, $F_u=360$ & CAD', 'Pasador & $\\varnothing 40$ & sin definir & CAD', 'Bulones & 4 M20 10.9 por placa, apretados a 179 kN & Grupo 150 & Supuesto S-CR21; Decisión interna D-126'], '@{}lp{5.6cm}p{3.6cm}p{4cm}@{}', 'Pivote del CAD vigente.')
    ver = r"\subsection*{Pivote del redler}" + '\n' + r"Fuerza del carro sobre el redler en el pasador, con $P=\sqrt{X^2+Z^2}$; la del redler sobre EN1 es la opuesta. El redler empuja a EN1 siempre hacia afuera. Donde el uso pasa de 1, la solución está en la sección de propuestas, al final." + '\n' + bandas(o, '') + pr['o50']
    R = max(((n, u[0]) for n, u in o.items()), key=lambda z: z[1]); fm_ = max(u for _, u in fo)
    prop = CAB + r"\subsection*{Pivote del redler: placas más gruesas y pasador soldado}" + '\n' + r"Con las placas del CAD, el empuje $Y$ (hasta 51,3 kN) dobla a EN1 sobre el larguero, y dobla y tuerce a EN2 en la línea del primer bulón. Todas las alternativas usan el pasador $\varnothing 50$ soldado a EN2, con tuerca M42 y chaveta en la punta interior; salen EN3, el taco y los dos nervios de EN2." + '\n' + \
        alternativas([('HOY', 'EN1 y EN2 de 15,88 en F-24, pasador Ø40', R[1], R[0], fm_)] + [(l, c, A[k][3][1], A[k][3][0].replace('Pivote: ', ''), A[k][4][1]) for l, c, k in A14], 'Pivote del redler: alternativas.', (NOE,)) + \
        r"\par Se recomienda la alternativa A: EN1 y EN2 salen de la misma chapa y su plano está hecho (SCR-NR-03). La B deja más margen en EN2 a cambio de un segundo espesor; desde ahí gobierna EN1, y por eso la C no baja el uso. Con A, EN2 queda con 4~\% de margen: si se busca holgura, conviene la B. En acero F-24 no hay solución con estas piezas: 31,75~mm no alcanza y con 38,1~mm EN1 invade la diagonal de 50×50 y los radios de los tubos. El pasador y el chaflán los mecaniza un Tercero. No se recomiendan nervios en EN1: caen sobre el radio del tubo y no resuelven EN2." + '\n' + prop_g6(' En este nudo la cartela verifica, con 0,61; el cambio se propone para que las cuatro sean iguales.') + \
        r"\subsection{Desarrollo de la alternativa A del pivote}" + '\n' + pr['datos'] + pr['ver'] + r"\subsection*{Fatiga de la alternativa A}" + '\n' + pr['verfat']
    return dict(res=[(f'Pivote: {n}', u[0]) for n, u in sorted(o.items(), key=lambda z: -z[1][0])] + [pr['res'][-1]], ver=ver, verfat=fs, fat=[(f'Pivote: {n}', u) for n, u in fo], datos=dat, port='clase de los bulones', sup=pr['sup'][1:], prop=prop, nota=r'\par El pasador de $\varnothing 40$, la placa EN3 y el taco EN3--EN2 del CAD no están verificados: el CAD no indica la soldadura del taco ni el material del pasador.' + '\n')


def prop17():
    N, o = alt()['piston']; f = lambda d: max(o[d].items(), key=lambda z: z[1]); g = lambda d, s: max(u for n, u in o[d].items() if n.startswith(s)); c = lambda d: o[d]['corte del pasador']
    return CAB + r"\subsection*{Pasador del pistón}" + "\n" + r"La unión verifica con el pasador de 25 mm del CAD. El pistón de catálogo pide 28 mm; si se compra ese, los agujeros de EN11, EN13 y EN7 pasan de 26 a 29 mm, con el mismo contorno." + "\n" + \
        tabla('Alt. & Cambio & Pasador & EN11 & EN7 & Estado', [f"{n} & {tex(x)} & {fm(c(d), 2)} & {fm(g(d, 'EN11'), 2)} & {fm(g(d, 'EN7'), 2)} & Verifica" for n, x, d in (('HOY', 'Pasador Ø25, agujeros de 26 mm', '25'), ('A (recomendada)', 'Pasador Ø28, agujeros de 29 mm', '28'))], '@{}p{2.8cm}p{5cm}cccl@{}', rf'Pasador del pistón con ${fm(N, 1)}$ kN: corte del pasador y verificaciones D5 y J7 de las orejas.', size='footnotesize') + \
        r"\par Se recomienda la alternativa A, que evita bujes o un pistón especial. Antes de agujerear se confirma el diámetro con el Proveedor." + "\n"


def nc12(): return dict(res=[], ver='', fat=[], sup=[], datos='', port='', prop=CAB + prop_g6())


def _cord(t):
    return V.lineas([((x0, y, z), (x1, y, z)) for y in (-t / 2, t / 2) for z in (-60, -140) for x0, x1 in ((-189, 40),)] + [((x, y, -339), (x, y, -141)) for y in (-t / 2, t / 2) for x in (-40, 40)])


def _ft14(f):
    sg = [((x0, y, z), (x1, y, z)) for y in (-P.T1 / 2, P.T1 / 2) for z in (-60, -140) for x0, x1 in ((-189, 40),)] + [((x, y, -339), (x, y, -141)) for y in (-P.T1 / 2, P.T1 / 2) for x in (-40, 40)]
    Pw, w = V.lineas(sg); return _q(Pw, w, np.array(f) * 1e3, np.zeros(3)) / (.707 * 6)


def _q(Pw, w, Fv, ref):
    """Vector q [N/mm] por punto, [n, 3]: el rango se toma como diferencia vectorial entre estados."""
    c = (Pw * w[:, None]).sum(0) / w.sum(); r = Pw - c; M = np.cross(ref - c, Fv); I = sum(k * (np.dot(a, a) * np.eye(3) - np.outer(a, a)) for a, k in zip(r, w))
    return (Fv / w.sum() + np.cross(np.linalg.solve(I, M), r))


def _ft17(f):
    sg = []
    for a, b in (((-350, 3565), (-350, 3674)), ((-292, 3663), (-207, 3609)), ((-487, 3580), (-423, 3636))):
        d = np.subtract(b, a) / np.linalg.norm(np.subtract(b, a)); n = np.array([-d[1], d[0]]) * 25
        for s in (1, -1):
            for y in (-7.94, 7.94): sg.append(((a[0] + s * n[0], y, a[1] + s * n[1]), (b[0] + s * n[0], y, b[1] + s * n[1])))
    Pw, w = V.lineas(sg); return _q(Pw, w, f[0] * 1e3 * np.array([.7334, 0, .6798]), np.array([-255, 8.5, 3740])) / (.707 * 3)


def nc17():
    o = barrer('PT')
    casos = [('EN11 con EN13, sección neta en el agujero', 'E', 'caso 2.4', lambda f: f[0] * 1e3 / (2 * (16 * T + 19 * 9.53)), dict(fmax=.66 * B.FY_F24)),
             ('EN7, sección neta en el agujero', 'E', 'caso 2.4', lambda f: f[0] * 1e3 / (2 * 23 * T), dict(fmax=.66 * B.FY_F24)),
             ('EN11, garganta de los filetes a los tubos', 'F', 'caso 8.2', _ft17, {})]
    fo, fs = fatiga('PT', casos)
    dat = r"""\subsection*{Soporte del pistón}
El pistón de regulación toma el redler por la placa EN7, abulonada con 4 M20, y el carro por la placa EN11 (15,88 mm) reforzada en el ojo con el disco EN13 (9,53 mm, $\varnothing 64$). El vástago trabaja solo con fuerza axial. Las horquillas del pistón son del Proveedor; la chapa de $\tfrac{5}{8}''$ del redler es de un Tercero: ninguna de las dos se verifica en esta memoria.
""" + tabla('Pieza & Medidas [mm] & Material & Origen', ['EN11 & PL 15,88; agujero $\\varnothing 26$; borde $a = 16$ & F-24 & CAD', 'EN13 & disco 9,53, $\\varnothing 64$; borde 19 & F-24 & CAD', 'EN7 & PL 15,88; borde $a = 23$; 4 M20; disco de 9,53 en el ojo, no contado en D5 & F-24 & CAD', 'Eje del pistón & a 4,6 del plano medio de EN11, a 4,8 del de EN7 y a 3,2 de la cara de apoyo de EN7. En EN11 se adopta $e = 8{,}5$, que cubre la inclinación de 1° entre las dos horquillas (1 kN lateral) & --- & CAD; Decisión interna D-CR21, a confirmar', 'Pasador & $\\varnothing 25$ & piso F-24, $F_y = 225$, $F_u = 360$ & Supuesto S-CR25'], '@{}lp{4.8cm}p{2.6cm}p{3.6cm}@{}', 'Piezas del soporte.').replace(r'$\tfrac{5}{8}\'\'$', '15,88 mm').replace(r"$\tfrac{5}{8}''$", '15,88 mm')
    ver = r"\subsection*{Soporte del pistón}" + '\n' + bandas(o, '')
    return dict(res=[(f'Soporte del pistón: {n}', u[0]) for n, u in sorted(o.items(), key=lambda z: -z[1][0])], ver=ver, verfat=fs, fat=[(f'Soporte del pistón: {n}', u) for n, u in fo], datos=dat, port='pasador del pistón',
                sup=['S-CR25 & Pasador del pistón & $\\varnothing 25$ (CAD); el pistón de catálogo pide $\\varnothing 28$ & CAD y Proveedor & a definir', 'S-CR21 & Clase de los bulones M20 & 10.9 & El CAD no la indica & a verificar'], prop=prop17())


EX = {'NC-12': nc12, 'NC-14': nc14, 'NC-17': nc17}
if __name__ == '__main__':
    for k, f in EX.items():
        r = f(); print(k); [print('  ', n, round(u, 2)) for n, u in r['res'] + r['fat']]
