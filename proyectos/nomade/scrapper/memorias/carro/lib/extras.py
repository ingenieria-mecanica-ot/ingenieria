"""Verificaciones propias de NC-14 (pivote del redler) y NC-17 (soporte del pistón): pasador, orejas, bulones, nervios y su fatiga."""
import pickle
import numpy as np
import calc_nudos as C, pivotes as P, fatiga as F
from doc import al, paso, chequeo, tabla, fm, esc
B, V = C.B, C.V; D = pickle.load(open(C.AQ.parent / 'datos/P.pkl', 'rb')); T = 15.88; BR = r'\quad '


def barrer(q):
    """{chequeo: (uso, comb, fuerzas)} con la combinación y el lado que gobiernan."""
    o = {}
    for i, l in enumerate(D['LC']):
        cs = C.caso(l)
        if not cs: continue
        for lado, r, v in (('izquierdo', 'RPI', 'M131'), ('derecho', 'RPD', 'M132')):
            s = D['S'][r][i, 4]; f = (s[2], -s[1], s[0]) if q == 'PV' else (D['S'][v][i, 0, 0],)
            for n, u in (P.pv(*f, cs, nerv=True) if q == 'PV' else P.pt(f[0], cs)).items():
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
 'corte del pasador': (r"\phi R_n &= 2\cdot0{,}75\cdot0{,}563\,F_u\,\pi d^2/4", 'AISC 360-22 J3.7 y t.~J3.2'),
 'corte del pasador del cilindro': (r"\phi R_n &= 2\cdot0{,}75\cdot0{,}563\,F_u\,\pi d^2/4", 'AISC 360-22 J3.7 y t.~J3.2'),
 'flexión del pasador': (r"M &= P\,b,\quad \phi M_n = 0{,}90\,F_y\,d^3/6", 'AISC 360-22 F11.1; Manual AISC 15.ª, parte 7'),
 'nervios EN1-N, flexión en la base': (r"M_1 &= |Y|\,e/2,\quad \phi M_n = 0{,}90\,F_y\,t_n (t+2h_n)^2/4,\quad t_n = 9{,}53,\ t+2h_n = 79{,}9\mm", 'AISC 360-22 F11.1'),
 'EN1 entre nervios, flexión': (r"M &= |Y|\,L/8,\quad L = 140\mm,\quad U = M/\phi M_n + (N/\phi N_n)^2", 'Manual AISC 15.ª, ec.~9-1; AISC 360-22 F11.1'),
 'filete z5 de los nervios al larguero': (r"F_b &= M_1/(t+42),\quad q = F_b/(2\cdot22),\quad U = q/\phi r_n", 'AISC 360-22 J2.4, ec.~J2-4'),
 'filete z5 de los nervios a EN1': (r"q &= \sqrt{(Y/4)^2+F_b^2}/(2\cdot40),\quad U = q/\phi r_n", 'AISC 360-22 J2.4, ec.~J2-4'),
 'pared lateral del larguero bajo los nervios (J10-2)': (r"\phi R_n &= 1{,}00\,F_y t_d (5k + t_n),\quad k = 1{,}5\,t_d,\quad U = F_b/\phi R_n", 'AISC 360-22 J10.2, ec.~J10-2'),
 'filetes z5 de EN1 a los tubos': (r"q &= \left|\mathbf F/L_w + \boldsymbol\omega\times\mathbf r\right|_{\max},\quad U = q/\phi r_n", 'AISC 360-22 J2.4; Manual AISC 15.ª, parte 8'),
 'filetes z3 de EN11 a los tubos': (r"q &= \left|\mathbf F/L_w + \boldsymbol\omega\times\mathbf r\right|_{\max},\quad U = q/\phi r_n", 'AISC 360-22 J2.4; Manual AISC 15.ª, parte 8'),
 'pared de los tubos junto al filete': (r"\phi r_n &= 0{,}75\cdot0{,}6\,F_u\,t_d", 'AISC 360-22 J4.2, ec.~J4-4'),
 'bulones M20 a corte': (r"\phi r_{nv} &= 0{,}75\,F_{nv}A_b,\quad F_{nv} = 469\MPa", 'AISC 360-22 J3.7, ec.~J3-1; Manual AISC 15.ª, parte 7 (grupo excéntrico, elástico)'),
 'bulones M20 a tracción con corte': (r"F'_{nt} &= 1{,}3F_{nt} - \frac{F_{nt}}{\phi F_{nv}}f_{rv} \le F_{nt},\quad F_{nt} = 780\MPa", 'AISC 360-22 J3.8, ec.~J3-3a'),
 'aplastamiento en los bulones': (r"\phi r_n &= 0{,}75\cdot2{,}4\,d\,t\,F_u", 'AISC 360-22 J3.11'),
 'EN2 con sus dos nervios, flexión en la primera fila': (r"U &= \frac{|Y|\cdot152}{0{,}90F_yS} + \frac{P}{0{,}90F_yA}", 'AISC 360-22 F11 y J4.1'),
 'EN11, tracción y flexión fuera del plano': (r"U &= \frac{P}{0{,}90F_y\,b\,t} + \frac{P\,e}{0{,}90F_y\,b\,t^2/4},\quad b=118,\ e=8{,}7\mm", 'AISC 360-22 J4.1 y F11.1'),
}


def bandas(o, pie):
    s = ''
    for n, (u, cb, f) in sorted(o.items(), key=lambda z: -z[1][0]):
        k = n.split(', ', 1)[1] if n not in FORM else n; eq, ref = FORM[k]
        v = rf"X &= {fm(f[0], 1)},\quad Y = {fm(f[1], 1)},\quad Z = {fm(f[2], 1)}\kN" if len(f) == 3 else rf"P &= {fm(abs(f[0]), 1)}\kN"
        L = [w for w in ('agujero (D5-1)', 'borde (D5-2)', 'aplastamiento (J7-1)', 'corte del pasador') if w in n]; dm = np.hypot(f[0], f[2]) if len(f) == 3 else abs(f[0]); dm = dm / 2 if n.startswith('EN2') else dm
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


def nc14():
    o = barrer('PV'); S = 9.53 * 79.88 ** 2 / 6; fb = lambda f: abs(f[1]) * 30e3 / (T + 42)
    # signo de Y conservado: M = Y·e/2
    casos = [('Nervio EN1-N, metal base en el pie del filete al larguero', 'C', 'caso 5.7', lambda f: f[1] * 30e3 / S, {}),
             ('Nervio EN1-N, raíz del filete al larguero', 'C2', 'caso 5.7', lambda f: f[1] * 30e3 / S, dict(w=5, tp=9.53)),
             ('Nervio EN1-N, garganta del filete al larguero', 'F', 'caso 8.2', lambda f: f[1] * 30e3 / (T + 42) / 44 / (.707 * 5), {}),
             ('EN1, sección neta en el agujero del pasador', 'E', 'caso 2.4', lambda f: np.hypot(f[0], f[2]) * 1e3 / (2 * 29.7 * T), dict(fmax=.66 * B.FY_F24)),
             ('EN2, sección neta en el agujero del pasador', 'E', 'caso 2.4', lambda f: np.hypot(f[0], f[2]) * .5e3 / (2 * 29.7 * T), dict(fmax=.66 * B.FY_F24)),
             ('EN1, garganta de los filetes a los tubos', 'F', 'caso 8.2', _ft14, {}),
             ('Bulones M20 de EN2, tracción', 'G', 'caso 8.5', lambda f: f[1] * 202.5e3 / 100 / 2 / 245 + f[1] * 1e3 / 4 / 245, {})]
    fo, fs = fatiga('PV', casos)
    dat = r"""\subsection*{Pivote del redler}
El redler gira sobre un pasador de $\varnothing 40$ mm. La placa EN1 (15,88 mm) está ranurada en el larguero de la testera y en la columna; las placas EN2 (15,88 mm) y EN3 (19,05 mm) la abrazan y van abulonadas al redler con 4 bulones M20 10.9 por lado. Ejes: $X$ a lo largo del puente, $Y$ según el eje del pasador, $Z$ vertical.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{pivote-hoy-propuesta.png}\caption{Placa EN1 en el CAD (HOY) y con los nervios EN1-N (PROPUESTA, en rojo).}\end{figure}
""" + tabla('Pieza & Medidas [mm] & Material & Origen', ['EN1 & PL 15,88; agujero $\\varnothing 40{,}5$; borde 29,7 & F-24 & CAD', 'EN2 & PL 15,88 con dos nervios de 60×15,88 & F-24 & CAD', 'EN3 & PL 19,05; no gobierna frente a EN2 & F-24 & CAD', 'EN1-N (4 por pivote) & PL 9,53×32×50; filete 5 a los dos lados & F-24 & Decisión interna D-CR19', 'Pasador & $\\varnothing 40$, con retención en las dos puntas & piso F-24, $F_y = 225$ & Supuesto S-CR24', 'Bulones & 4 M20 10.9 por placa & Grupo 150 & Supuesto S-CR21'], '@{}lp{5.2cm}p{2.6cm}p{4cm}@{}', 'Piezas del pivote.')
    ver = r"\subsection*{Pivote del redler}" + '\n' + r"Fuerza sobre la placa EN1 en el pasador, con $P=\sqrt{X^2+Z^2}$. La fuerza lateral $Y$ se transmite por contacto entre EN1 y las placas EN2 y EN3, con arandelas que cierran el juego de 5 mm por lado." + '\n' + bandas(o, '')
    return dict(res=[(f'Pivote: {n}', u[0]) for n, u in sorted(o.items(), key=lambda z: -z[1][0])], ver=ver, verfat=fs, fat=[(f'Pivote: {n}', u) for n, u in fo], datos=dat, port='material del pasador',
                sup=['S-CR24 & Material del pasador $\\varnothing 40$ & $F_y \\ge 225$ MPa, $F_u \\ge 360$ MPa & El CAD no lo indica & a definir', 'S-CR21 & Clase de los bulones M20 del pivote y del soporte del pistón & 10.9 & El CAD no la indica & a verificar'])


def _ft14(f):
    sg = [((x0, y, z), (x1, y, z)) for y in (-T / 2, T / 2) for z in (-60, -140) for x0, x1 in ((-189, 40),)] + [((x, y, -339), (x, y, -141)) for y in (-T / 2, T / 2) for x in (-40, 40)]
    Pw, w = V.lineas(sg); return _q(Pw, w, np.array(f) * 1e3, np.zeros(3)) / (.707 * 5)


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
    Pw, w = V.lineas(sg); return _q(Pw, w, f[0] * 1e3 * np.array([.7725, 0, .635]), np.array([-255, 38.3, 3740])) / (.707 * 3)


def nc17():
    o = barrer('PT')
    casos = [('EN11 con EN13, sección neta en el agujero', 'E', 'caso 2.4', lambda f: f[0] * 1e3 / (2 * (16 * T + 19 * 9.53)), dict(fmax=.66 * B.FY_F24)),
             ('EN7, sección neta en el agujero', 'E', 'caso 2.4', lambda f: f[0] * 1e3 / (2 * 23 * T), dict(fmax=.66 * B.FY_F24)),
             ('EN11, garganta de los filetes a los tubos', 'F', 'caso 8.2', _ft17, {})]
    fo, fs = fatiga('PT', casos)
    dat = r"""\subsection*{Soporte del pistón}
El pistón de regulación toma el redler por la placa EN7, abulonada con 4 M20, y el carro por la placa EN11 (15,88 mm) reforzada en el ojo con el disco EN13 (9,53 mm, $\varnothing 64$). El vástago trabaja solo con fuerza axial. Las horquillas del pistón son del Proveedor; la chapa de $\nicefrac{5}{8}''$ del redler es de un Tercero: ninguna de las dos se verifica en esta memoria.
""" + tabla('Pieza & Medidas [mm] & Material & Origen', ['EN11 & PL 15,88; agujero $\\varnothing 26$; borde $a = 16$ & F-24 & CAD', 'EN13 & disco 9,53, $\\varnothing 64$; borde 19 & F-24 & CAD', 'EN7 & PL 15,88; borde $a = 23$; 4 M20 & F-24 & CAD', 'Pasador & $\\varnothing 25$ & piso F-24, $F_y = 225$, $F_u = 360$ & Supuesto S-CR25'], '@{}lp{6.2cm}p{3.6cm}l@{}', 'Piezas del soporte.').replace(r'$\nicefrac{5}{8}\'\'$', '15,88 mm').replace(r"$\nicefrac{5}{8}''$", '15,88 mm')
    ver = r"\subsection*{Soporte del pistón}" + '\n' + bandas(o, '')
    return dict(res=[(f'Soporte del pistón: {n}', u[0]) for n, u in sorted(o.items(), key=lambda z: -z[1][0])], ver=ver, verfat=fs, fat=[(f'Soporte del pistón: {n}', u) for n, u in fo], datos=dat, port='pasador del pistón',
                sup=['S-CR25 & Pasador del pistón & $\\varnothing 25$ (CAD); el pistón de catálogo pide $\\varnothing 28$ & CAD y Proveedor & a definir', 'S-CR21 & Clase de los bulones M20 & 10.9 & El CAD no la indica & a verificar'])


EX = {'NC-14': nc14, 'NC-17': nc17}
if __name__ == '__main__':
    for k, f in EX.items():
        r = f(); print(k); [print('  ', n, round(u, 2)) for n, u in r['res'] + r['fat']]
