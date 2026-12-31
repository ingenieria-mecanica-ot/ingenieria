"""Memorias (formato C) de las bridas del carro a la testera, UC-01 a UC-03, con RISA V20. Uso: python3 memoria_uc.py [UC-01 ...]"""
import sys, glob, math
import numpy as np
import memoria_nc as N, bridas as U, fatiga as F, fatiga_carro as FC
import memnudo as MN, memfatiga as MF, dibujos_n as DN, dibujos_u as DU
from memoria_nc import C, B, V, M, D, al, paso, chequeo, estado, tabla, fm, esc, E, ROJO, AZUL, NEGRO, mohr, principales, Memo
F.LCS = list(range(4, 14)); F.QUIETO = list(range(10))
TIT = {'UC-01': ('Brida de las columnas sobre la testera', 'La columna de 80×80 termina en la placa BR1-G, abulonada desde arriba a la base roscada BR1-UT, soldada a la tapa superior de la testera.', 'columna'),
       'UC-02': ('Brida del larguero al costado de la testera', 'El larguero de 80×80 termina en la placa BR1-G, abulonada a la base roscada BR1-UT, soldada al costado de la testera.', 'larguero'),
       'UC-03': ('Brida del pie de la diagonal a la testera', 'La diagonal de 80×80 llega a la placa BR1-G por medio de la cartela G16, de 9.53 mm, soldada sobre la placa con un nervio a cada lado. La placa va abulonada a la base roscada BR1-UT, soldada a la tapa superior de la testera.', 'diagonal')}
NOM = {'bulón a tracción con corte': 'Bulón M16 a tracción con corte', 'bulón a corte': 'Bulón M16 a corte', 'deslizamiento de la junta': 'Deslizamiento de la junta abulonada', 'flexión de la placa': 'Placa BR1-G a flexión',
       'aplastamiento y desgarro en la placa': 'Placa BR1-G, aplastamiento y desgarro', 'barrido de la rosca en la base': 'Base BR1-UT, barrido de la rosca', 'filete tubo-placa': 'Filete del tubo contra la placa BR1-G',
       'pared del tubo junto al filete': 'Pared del tubo junto al filete', 'filete base-testera': 'Filete de la base BR1-UT contra la testera', 'chapa de la testera junto al filete': 'Chapa de la testera junto al filete'}


def nom(k):
    if k in NOM: return NOM[k]
    return N.nombre('G16', k.split('|')[1]).replace('contra los tubos', 'contra la placa BR1-G')


kn = lambda v: f'{abs(v):.1f}'


# ---------------------------------------------------------------- esquemas
def planta(n, e_, tubo=True, bul=True):
    e = e_; e.rec(-82, -110, 82, 110)
    if n == 'UC-03' and not tubo: pass
    elif n == 'UC-03': e.rer(-4.8, -95, 4.8, 95, paso=2.4).rec(-70, -4.8, -4.8, 4.8, e='thin').rec(4.8, -4.8, 70, 4.8, e='thin')
    elif tubo: e.rer(-40, -40, 40, 40, paso=2.6).rec(-33.65, -33.65, 33.65, 33.65, f='fill=white', e='thin')
    for x in (-58, 58) if bul else ():
        for y in (-82, 82): e.cir(x, y, 8, f='fill=white')
    return e


def geometria(n):
    e = planta(n, E(6.4, -150, 150, 'planta')); e.cota((-82, -110), (82, -110), '164', -.9).cota((-58, -82), (58, -82), '116', -.35 - 28 * e.k).cota((82, -110), (82, 110), '220', -1.15).cota((58, -82), (58, 82), '164', -.35 - 24 * e.k)
    return e.out()


def dcl_planta(n, f):
    """Placa vista desde la barra: corte y torsión (rojo) y reacción de cada bulón (azul)."""
    q = U.bulones(f); e = planta(n, E(7.2, -135, 135, 'dcl planta'), tubo=False); s = 34 / max(np.hypot(q[:, 3], q[:, 4]).max(), .01)
    for x, y, _, a, b in q:
        if math.hypot(a, b) * s > 3: e.fle((x, y), (x - a * s, y - b * s), c=AZUL)
    gx, gy = np.sign(f['Vx']), np.sign(f['Vy'])
    if abs(f['Vx']) >= .05: e.fle((0, 0), (48 * gx, 0)).tex(48 * gx, .06 / e.k, f"$V_x={kn(f['Vx'])}$", 'south', ROJO)
    if abs(f['Vy']) >= .05: e.fle((0, 0), (0, 52 * gy)).tex(5, 50 * gy, f"$V_y={kn(f['Vy'])}$", 'west', ROJO)
    if abs(f['T']) >= .005: e.mom(0, 0, 18, *((200, -20) if f['T'] < 0 else (-20, 200)), '', ROJO).tex(-5, -34 * gy, f"$T={abs(f['T']):.2f}$", 'center', ROJO)
    return '% esq:dcl\n' + e.out()


def dcl_alzado(f, eje):
    """Placa de costado: axil y momento de la barra (rojo) y la fuerza de cada fila de bulones o de contacto (azul)."""
    q = U.bulones(f); j, d, M_, L, nm = (1, U.BY, f['Mx'], 110, 'M_x') if eje == 'x' else (0, U.BX, -f['My'], 82, 'M_y')
    fila = {s: float(q[np.sign(q[:, j]) == s][:, 2].sum()) for s in (-1, 1)}; assert np.isclose(sum(fila.values()), f['N']) and np.isclose((fila[1] - fila[-1]) * d / 1e3, M_)
    e = E(5.6, -150, 150, 'dcl alzado'); e.rer(-L, 0, L, U.TP, paso=2.6); k = e.k; l = .8 / k
    for s, v in fila.items():
        if abs(v) < .05: continue
        a, b = (0, -l) if v > 0 else (-l, 0); e.fle((s * d, a - .04 / k), (s * d, b - .04 / k), c=AZUL).tex(s * d, -l - .12 / k, f'${kn(v)}$', 'north', AZUL)
    t = U.TP + .05 / k; a, b = (t, t + l) if f['N'] > 0 else (t + l, t); e.fle((0, a), (0, b)).tex(0, t + l + .08 / k, f"$N={kn(f['N'])}$", 'south', ROJO)
    if abs(M_) >= .005: e.mom(-52, t + .42 / k, .3 / k, *((200, -20) if M_ < 0 else (-20, 200)), '', ROJO).tex(-52 - .4 / k, t + .42 / k, f'${nm}={abs(M_):.2f}$', 'east', ROJO)
    return '% esq:dcl\n' + e.out()


def bulon(n, T=None, Vb=None, rosca=False):
    h = U.TUT[n]; e = E(5.2, -92, 78, 'bulon'); y = -max(h, 24)
    e.rer(-42, 0, -9, 12.7, paso=2.4).rer(9, 0, 42, 12.7, paso=2.4).rer(-42, -h, -8, 0, ang=-45, paso=2.4).rer(8, -h, 42, 0, ang=-45, paso=2.4)
    b = -min(h - 2, 24); e.rec(-15, 12.7, 15, 15.7, e='thin').rec(-12, 15.7, 12, 25.7).rec(-8, b, 8, 15.7, f='fill=white')
    for z in np.arange(b, -2, 3): e.linea((-8, z), (-6.4, z + 1.5), (-8, z + 3), e='very thin').linea((8, z), (6.4, z + 1.5), (8, z + 3), e='very thin')
    e.tex(46, 6.3, 'BR1-G', 'west').tex(46, -10, 'BR1-UT', 'west')
    if T is not None: e.fle((0, 27), (0, 27 + .8 / e.k)).tex(4, 27 + .6 / e.k, f'$T_u={kn(T)}$ kN', 'west', ROJO)
    if Vb is not None: e.fle((-42 - .8 / e.k, 6.3), (-43, 6.3)).tex(-46, 6.3 + .1 / e.k, f'$V_u={kn(Vb)}$ kN', 'south east', ROJO)
    if rosca:
        for s in (-1, 1): e.linea((s * 8, -16), (s * 8, 0), e='line width=1.6pt', c=ROJO)
        e.cota((-8, 0), (-8, -16), '$L_e$', -40 * e.k, c=ROJO)
    return e.out()


def reparto(n, q, i, que):
    """Fuerza de cada bulón sobre el patrón; en rojo, el más cargado."""
    e = planta(n, E(4.6, -125, 125, 'reparto'), tubo=n != 'UC-03'); s = 30 / max(np.hypot(q[:, 3], q[:, 4]).max(), .01)
    for k, (x, y, t, a, b) in enumerate(q):
        c = ROJO if k == i else NEGRO; v = t if que == 'T' else math.hypot(a, b)
        if k == i: e.cir(x, y, 8, f=f'fill={ROJO}!35', c=ROJO)
        e.tex(x + np.sign(x) * 28, y, f'${max(v, 0):.1f}$', 'west' if x > 0 else 'east', c)
    return e.out()


def grupo(g, h, nm):
    a, b = g['a'] / 2, g['b'] / 2; return DU.grupo([((-a, -b), (a, -b)), ((a, -b), (a, b)), ((a, b), (-a, b)), ((-a, b), (-a, -b))], h, g['q'], 0, ancho=4.4 if a < 60 else 6.2, nom=nm, marca=(g['x'], g['y'])).replace(f'z{h:.0f}$', f'z{h}$')


# ---------------------------------------------------------------- pasos
def p_grupo(k, x, f):
    g, h = x['g'], x['h']; s = lambda v: fm(v, 2); a, b = g['a'], g['b']
    return [paso('Grupo de filetes', al(rf"L_w &= 2(a+b) = {fm(g['L'], 0)}\mm,\quad I_x = \frac{{b^3}}{{6}}+\frac{{a\,b^2}}{{2}} = {fm(g['Ix'] / 1e3, 0)}\cdot10^3\mm^3", rf"I_y &= \frac{{a^3}}{{6}}+\frac{{b\,a^2}}{{2}} = {fm(g['Iy'] / 1e3, 0)}\cdot10^3\mm^3,\quad J = I_x+I_y = {fm(g['J'] / 1e3, 0)}\cdot10^3\mm^3"),
                 'Shigley, 11.ª ed. SI, cap. 9 (cordones tratados como líneas)', f'Filete en todo el contorno de {fm(a, 0)}~×~{fm(b, 0)}~mm. En rojo, la esquina más cargada.', grupo(g, h, k)),
            paso('Fuerza por unidad de largo en la esquina', al(rf"q_x &= \frac{{V_x}}{{L_w}} - \frac{{T\,y}}{{J}} = {fm(g['qx'], 1)},\quad q_y = \frac{{V_y}}{{L_w}} + \frac{{T\,x}}{{J}} = {fm(g['qy'], 1)}\ \mathrm{{N/mm}}", rf"q_z &= \frac{{N}}{{L_w}} + \frac{{M_x\,y}}{{I_x}} - \frac{{M_y\,x}}{{I_y}} = {fm(g['qz'], 1)}\ \mathrm{{N/mm}}", rf"q &= \sqrt{{q_x^2+q_y^2+q_z^2}} = \boxed{{{fm(g['q'], 0)}\,\mathrm{{N/mm}}}}"),
                 'Método elástico (Shigley, cap. 9)', f"Esquina $x = {fm(g['x'], 0)}$, $y = {fm(g['y'], 0)}$~mm. Acción: $V_x = {s(f['Vx'])}$, $V_y = {s(f['Vy'])}$, $N = {s(f['N'])}$~kN; $M_x = {s(f['Mx'])}$, $M_y = {s(f['My'])}$, $T = {s(f['T'])}$~kN·m.")]


def pasos(n, k, x, f):
    cs = f['cs']
    if k.startswith('G16|'): return p_g16(k, x, cs)
    A = lambda t, e, ref, exp, fig=None: paso(t, al(*e), ref, exp, fig); u = x['u'].replace('kN·m', r'\kNm').replace('kN', r'\kN') if '·' in x['u'] else x['u']; dcr = rf"\boxed{{{fm(x['dcr'], 3)}}}"
    if k in ('filete tubo-placa', 'filete base-testera'): return p_grupo(k, x, f) + [paso(t, al(*e), ref, exp) for t, e, ref, exp in V.pasos_filete(x, '', [], '', cs)[1:]]
    if k in ('pared del tubo junto al filete', 'chapa de la testera junto al filete'):
        tu = k.startswith('pared'); Fu, t = (B.FU_TUBO, B.K_T * 6.35) if tu else (B.FU_F24, U.TT[n]); s = f"$t = {fm(t, 2)}$~mm" + (' (espesor de cálculo)' if tu else '')
        return [A('Metal base junto al filete', [rf"\phi r_n &= 0.75\cdot0.60\,F_u\,t = 0.75\cdot0.60\cdot{Fu:.0f}\cdot{fm(t, 2)} = {fm(x['cap'], 0)}\ \mathrm{{N/mm}}", rf"U &= \frac{{q}}{{\phi r_n}} = \frac{{{fm(x['dem'], 0)}}}{{{fm(x['cap'], 0)}}} = {dcr}"], 'AISC 360-22 J4.2, ec.~J4-4',
                  f"Rotura por corte de la {'pared del tubo' if tu else 'chapa de la testera'}, {s}, con la fuerza $q$ del filete del mismo contorno en esta combinación.", grupo(x['g'], U.HT if tu else U.TT[n], 'base ' + k))]
    T, Vb, q = x['T'], x['V'], x['B']; ft = lambda: A('Tracción del bulón más cargado', [r"T_u &= \frac{N}{4} + \frac{|M_x|}{4\,y_b} + \frac{|M_y|}{4\,x_b}", rf"&= \frac{{{fm(f['N'], 2)}}}{{4}} + \frac{{{fm(abs(f['Mx']), 2)}}}{{4\cdot0.082}} + \frac{{{fm(abs(f['My']), 2)}}}{{4\cdot0.058}} = \boxed{{{fm(T, 2)}\kN}}"], 'Equilibrio; reparto elástico', '$x_b = 58$ y $y_b = 82$~mm. La compresión no descuenta tracción.', reparto(n, q, x['it'], 'T'))
    fv = lambda: A('Corte del bulón más cargado', [r"V_{bx} &= \frac{V_x}{4} - \frac{T\,y}{4(x_b^2+y_b^2)} = " + rf"{fm(q[x['iv'], 3], 2)}\kN,\quad V_{{by}} = \frac{{V_y}}{{4}} + \frac{{T\,x}}{{4(x_b^2+y_b^2)}} = {fm(q[x['iv'], 4], 2)}\kN", rf"V_u &= \sqrt{{V_{{bx}}^2+V_{{by}}^2}} = \boxed{{{fm(Vb, 2)}\kN}}"], 'Equilibrio; reparto elástico', f"Corte directo más torsión: $V_x = {fm(f['Vx'], 2)}$, $V_y = {fm(f['Vy'], 2)}$~kN, $T = {fm(f['T'], 2)}$~kN·m; bulón en $x = {fm(q[x['iv'], 0], 0)}$, $y = {fm(q[x['iv'], 1], 0)}$~mm.", reparto(n, q, x['iv'], 'V'))
    if k == 'bulón a tracción con corte':
        return [ft(), A('Tensión de tracción reducida por el corte', [rf"f_{{rv}} &= \frac{{V_u}}{{A_b}} = \frac{{{fm(Vb * 1e3, 0)}}}{{201}} = {fm(x['frv'], 1)}\MPa", rf"F'_{{nt}} &= 1.3\,F_{{nt}} - \frac{{F_{{nt}}}}{{\phi F_{{nv}}}}\,f_{{rv}} \le F_{{nt}} \ \Rightarrow\ F'_{{nt}} = {fm(x['Fnt'], 0)}\MPa"], 'AISC 360-22 J3.8, ec.~J3-3a; t.~J3.2', 'Clase 8.8, rosca en el plano de corte: $F_{nt} = 620$, $F_{nv} = 372$~MPa.', bulon(n, T, Vb)),
                A('Resistencia y uso', [rf"\phi R_n &= 0.75\,F'_{{nt}}\,A_b = {fm(x['cap'], 1)}\kN,\quad U = \frac{{{fm(T, 2)}}}{{{fm(x['cap'], 1)}}} = {dcr}"], 'AISC 360-22 J3.8, ec.~J3-2', 'Área nominal del vástago, $A_b = 201$~mm².')]
    if k == 'bulón a corte': return [fv(), A('Resistencia y uso', [rf"\phi R_n &= 0.75\,F_{{nv}}\,A_b = 0.75\cdot372\cdot201/1000 = {fm(x['cap'], 1)}\kN,\quad U = \frac{{{fm(Vb, 2)}}}{{{fm(x['cap'], 1)}}} = {dcr}"], 'AISC 360-22 J3.7, ec.~J3-1; t.~J3.2', 'Un plano de corte, con la rosca en el plano.', bulon(n, None, Vb))]
    if k == 'deslizamiento de la junta': return [fv(), A('Resistencia al deslizamiento', [rf"k_{{sc}} &= 1 - \frac{{T}}{{D_u T_b}} = {fm(1 - T / (1.13 * U.TB), 3)}", rf"\phi R_n &= 1.00\,\mu\,D_u\,h_f\,T_b\,k_{{sc}} = 0.30\cdot1.13\cdot91\cdot{fm(1 - T / (1.13 * U.TB), 3)} = {fm(x['cap'], 1)}\kN", rf"U &= \frac{{{fm(Vb, 2)}}}{{{fm(x['cap'], 1)}}} = {dcr}"], 'AISC 360-22 J3.9 y J3.10, ec.~J3-4 y J3-5a; t.~J3.1M', 'Superficie clase A, $\\mu = 0.30$; precarga $T_b = 91$~kN por bulón.', DU.apriete(U.TB, Vb * 1e3))]
    if k == 'aplastamiento y desgarro en la placa': return [fv(), A('Resistencia en el agujero', [rf"l_c &= \min(82-58;\ 110-82) - 9 = {fm(x['lc'], 0)}\mm", rf"\phi R_n &= 0.75\min(1.2\,l_c\,t\,F_u;\ 2.4\,d\,t\,F_u) = 0.75\min({fm(1.2 * x['lc'] * U.TP * B.FU_F24 / 1e3, 1)};\ {fm(2.4 * 16 * U.TP * B.FU_F24 / 1e3, 1)}) = {fm(x['cap'], 1)}\kN", rf"U &= \frac{{{fm(Vb, 2)}}}{{{fm(x['cap'], 1)}}} = {dcr}"], 'AISC 360-22 J3.11, ec.~J3-6a y J3-6c', 'Agujero de 18~mm; $l_c$ se toma hacia el borde más cercano, sea cual sea la dirección de la fuerza.', bulon(n, None, Vb))]
    if k == 'barrido de la rosca en la base': return [ft(), A('Resistencia de la rosca', [rf"\phi R_n &= 0.75\cdot0.60\,F_u\cdot0.875\,\pi\,d\,L_e = 0.75\cdot0.60\cdot490\cdot0.875\,\pi\cdot16\cdot{fm(x['Le'], 0)}/1000 = {fm(x['cap'], 1)}\kN", rf"U &= \frac{{{fm(T, 2)}}}{{{fm(x['cap'], 1)}}} = {dcr}"], 'AISC 360-22 J4.2, ec.~J4-4; Shigley, cap. 8', f'Rosca M16×2 en la base de {fm(U.TUT[n], 2)}~mm, F-36. Se cuenta un largo útil de un diámetro.', bulon(n, T, None, True))]
    s, t = x['sig'], x['tau']; c, r = principales(s, t)[:2]; Mf = T * x['d'] * 1e3; caraq = 'cara de la cartela' if n == 'UC-03' else 'esquina del tubo'     # flexión de la placa
    return [ft(), A('Momento en la placa', [rf"M &= T_u\,d = {fm(T, 2)}\cdot{fm(x['d'], 1)}/1000 = {fm(x['dem'], 3)}\kNm"], 'Equilibrio', f"Voladizo desde la {caraq} hasta el bulón, $d = {fm(x['d'], 1)}$~mm. La placa resiste sola como voladizo: el equilibrio no necesita efecto palanca.", '% esq:diagramas\n' + DU.voladizo(T * 1e3, x['d'], Mf, apoyo=caraq, carga='bulón', pieza='placa')),
            A('Resistencia y uso', [rf"b_{{ef}} &= {fm(x['w'], 1)}\mm,\quad \phi M_n = 0.90\,F_y\,\frac{{b_{{ef}}\,t^2}}{{4}} = {fm(x['cap'], 3)}\kNm", rf"U &= \frac{{{fm(x['dem'], 3)}}}{{{fm(x['cap'], 3)}}} = {dcr}"], 'AISC 360-22 F11.1; Manual AISC 15.ª, parte 9', 'Ancho que trabaja: a 45° desde el bulón hacia cada lado' + (', cortado en el borde de la placa.' if n == 'UC-03' else ', $2d$.')),
            A('Tensión en el espesor', [rf"\sigma &= \frac{{6\,M}}{{b_{{ef}}\,t^2}} = {fm(s, 1)}\MPa,\quad \tau = \frac{{V_u}}{{b_{{ef}}\,t}} = {fm(t, 1)}\MPa"], 'Shigley, 11.ª ed. SI, ec. 3-24', 'Reparto elástico (izquierda) y plástico (derecha), que es el de la resistencia. $V_u$: corte del bulón más cargado.', DU.espesor(s, 235)),
            A('Tensiones principales en la cara de la placa', [rf"\sigma_1,\,\sigma_2 &= \frac{{\sigma}}{{2}} \pm \sqrt{{\left(\frac{{\sigma}}{{2}}\right)^2+\tau^2}} = {fm(c + r, 1)};\ {fm(c - r, 1)}\MPa,\quad \tau_{{max}} = {fm(r, 1)}\MPa"], 'Shigley, 11.ª ed. SI, ec. 3-13', 'Lectura del estado de tensión en el punto más cargado; no reemplaza a la verificación.', mohr(s, t))]


def p_g16(k, x, cs):
    q = k.split('|')[1]; i = x.get('_id') or 'G16'; modo = N.MODO[q.split(', apoyo')[0]]; r = dict(res=x, dcr=x['dcr'], lc=0, caso=cs, nudo='', pos='', mohr=False); g = {i: N.geo(i)}
    if modo == 'filete': p = N.p_uni(r, g, f'{i}.{modo}')
    elif modo == 'borde': p = N.p_borde(dict(r, mohr=True), g, f'{i}.{modo}')
    else: p = N.PASOS[modo](r, g, f'{i}.{modo}')
    return p


# ---------------------------------------------------------------- fatiga
def fatiga(n):
    fat = {}
    for m, nd, c in U.U[n]:
        S, Q, H, P = [], [], [], []
        for lc in F.LCS:
            f = dict(U.fuerzas(M, n, m, nd, c, lc), cs=1); q = U.bulones(f); S.append(.2 * np.maximum(q[:, 2], 0) * 1e3 / 1.5 / U.AS); P.append(np.maximum(q[:, 2], 0) * 1e3 / 1.5 * U.DB[n] * 6 / (U.AN[n] * U.TP ** 2))
            H.append(U.rect(f, 164, 220)['v'] / 1.5 / (.707 * U.TT[n]))
            if n != 'UC-03': Q.append(U.rect(f, 80, 80)['v'] / 1.5 / (.707 * U.HT))
        L = [('Bulón M16', 'G', S, None), ('Placa BR1-G a flexión', 'C', P, B.FY_F24), ('Filete de la base BR1-UT contra la testera, garganta del filete', 'F', H, None)] + ([('Filete del tubo contra la placa BR1-G, garganta del filete', 'F', Q, None)] if Q else [])
        R = [(k, F.evaluar(np.array(v)[None], ca, **(dict(fmax=.66 * fy) if fy else {}), dat=lambda e, l, j, v=v: np.atleast_1d(v[l][j]))) for k, ca, v, fy in L]
        b = np.array(S); R[0] = ('Bulón M16', dict(F.evaluar(np.stack([b, 0 * b]), 'G'), At=r"A_t &= \frac{\pi}{4}(16 - 0.9382\cdot2)^2 = 157\,\mathrm{mm^2}"))      # rango = tracción total: el segundo estado es cero
        if n == 'UC-03':
            g, _ = U.cartela(M, m, nd); i = g['id']
            for k, r in FC.fat(lambda g_, l, cs: U.eval_g16(M, g_, N.K[i], l, cs), g).items(): R.append((N.fila_fat(i, k).replace('borde soldado', 'contra BR1-G'), r))
        for k, r in R:
            FC.sumar(fat, k, dict(r, donde=f'barra {m}, nudo {nd}'))
    return dict(sorted(fat.items(), key=lambda z: -z[1]['U']))


def propuestas():
    """Cartela G16 con dos espesores alternativos: se vuelve a verificar entera con las mismas acciones."""
    o = {}
    for t in (9.53, 12.7, 15.88):
        q = o.setdefault(t, dict(R=0, F=0, ISO=0))
        for m, nd, _ in U.U['UC-03']:
            g, c = U.cartela(M, m, nd, t)
            for lc in D['LC']:
                cs = C.caso(lc)
                if cs: q['R'] = max([q['R']] + [float(x['dcr']) for x in U.eval_g16(M, g, c, lc, cs).values()])
            for r in FC.fat(lambda g_, l, cs: U.eval_g16(M, g_, c, l, cs), g).values():
                q['F'] = max(q['F'], float(r['U'])); q['ISO'] = max(q['ISO'], float(r['iso']['U']) if r.get('iso') else 0)
    print('propuestas', o)
    return r"\needspace{18\baselineskip}\section{Propuestas}\label{sec:prop}" + "\nEl diseño vigente verifica por AISC 360-22, que rige. La cartela G16 queda con poco margen a fatiga y con el control de ISO 5049-1 por encima de 1.\n" + tabla('Verificación & 9.53~mm (vigente) & 12.7~mm & 15.88~mm', [a + ' & ' + ' & '.join(fm(o[t][k], 2) for t in o) for k, a in (('R', 'Resistencia, AISC 360-22'), ('F', 'Fatiga, AISC 360-22, apéndice 3'), ('ISO', 'Control de fatiga, ISO 5049-1'))], '@{}lccc@{}', 'Uso máximo de la cartela G16 y sus cordones, según el espesor.', size='small') + PROP


PROP = r"""
\textbf{Recomendación.} G16 de 12.7~mm. Es el espesor de la placa BR1-G, así que no suma uno nuevo. El contorno no cambia; la ranura del tubo se ensancha a la medida de la chapa.
"""


def generar(n):
    if n == 'UC-03':
        for m, nd, _ in U.U[n]: g, c = U.cartela(M, m, nd); N.CAR[g['id']], N.K[g['id']] = g, c
        N.CAR['G16'], N.K['G16'] = N.CAR['G16|N4|M169'], N.K['G16|N4|M169']
    best = {k: v for k, v in U.correr(M, n).items()}; od = sorted(((k, v) for k, v in best.items() if v[0] > .005), key=lambda z: -z[1][0]); chicos = [nom(k) for k, v in best.items() if v[0] <= .005]
    for k, v in od:
        if k.startswith('G16|'): v[5]['_id'] = f'G16|{v[2]}|{v[1]}'
    fat = fatiga(n); fo = list(fat.items()); mx = od[0]; gob = mx[1][0] >= fo[0][1]['U']; pie = n == 'UC-03'
    d = Memo(f'Unión {n}: {TIT[n][0][0].lower() + TIT[n][0][1:]}', 'Carro del redler, Scrapper (Nómade)', f'Carro del redler, unión {n}', rev='1', fecha=N.FECHA); d.contenido = 'union, pieza, fatiga'
    d.portada([(f'Resistencia (AISC 360-22): {nom(mx[0])}', mx[1][0], gob), (f'Fatiga (AISC 360-22, apéndice 3): {fo[0][0]}', fo[0][1]['U'], not gob)], 'AISC 360-22 (rige); ISO 5049-1:1994 (cargas y control)', 'RISA-3D V20, carro con cilindros', 'STEP del carro, 30 dic 2026', 'memorias/carro/lib/memoria_uc.py', 'catetos de los filetes; clase y precarga de los bulones')
    sal = N.CARRO / 'salida' / n; sal.mkdir(parents=True, exist_ok=True)                         # vista.pdf: vistas.py
    d.add(r"\section{Objeto, alcance y revisiones}" + f"\n{TIT[n][1]} Se verifican a resistencia y a fatiga los bulones, la rosca, la placa{', la cartela' if pie else ''} y los cordones, con todas las combinaciones del modelo estructural.\n" + r"""
\begin{figure}[H]\centering\includegraphics[width=0.98\linewidth]{vista.pdf}\caption{Unión """ + n + r""" según el CAD, vista desde dos lados.}\end{figure}
\begin{table}[H]\centering\small\caption{Control de revisiones.}\begin{tabular}{@{}llp{9cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 24 dic 2026 & Emisión.\\1 & 30 dic 2026 & Verificación con el modelo estructural V20 y placa de 12.7~mm.\\\bottomrule\end{tabular}\end{table}
""")
    d.add(r"\section{Normas y criterios de cálculo}" + "\n" + tabla('Norma & Cláusulas & Uso', ['ANSI/AISC 360-22 & ' + ('B4.2, D2, H1, H3, ' if pie else '') + 'F11, J2.4, J3, J4 y apéndice 3 & Rige: resistencias (LRFD) y fatiga'] + (['AISC Design Guide 29 & §5.1 & Reparto en el borde y sección de Whitmore'] if pie else []) + ['ISO 5049-1:1994 & t.~5, t.~10 y §7 & Cargas, coeficientes $\\nu$ y control', 'IRAM-IAS U 500-2592 y U 500-42 & t.~1 & Tubos TE-20; chapas F-24 y F-36'], '@{}p{3.7cm}p{5.1cm}p{6.2cm}@{}', 'Normas aplicadas.') + r"""
\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo llevan el coeficiente $\nu$ de la ISO (caso I 1.5; II 1.33; III 1.2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$. \hfill\textit{Decisión interna D-97}
\item Cada chequeo usa los esfuerzos de una sola combinación, la de mayor uso, sin envolventes. \hfill\textit{Decisión interna D-68}
\item La fuerza y los momentos del extremo de la barra se trasladan al centro de la junta y se reparten en forma elástica entre los cuatro bulones. \hfill\textit{Equilibrio}
\item La compresión pasa por contacto y no descuenta tracción en los bulones. \hfill\textit{Interpretación, del lado seguro}
""" + (r"\item Los nervios de la cartela no se cuentan en la resistencia. \hfill\textit{Interpretación, del lado seguro}" + "\n" if pie else '') + r"\end{enumerate}" + "\n")
    d.add(r"\section{Datos de entrada}" + "\n" + tabla('Pieza & Material & $F_y$ [MPa] & $F_u$ [MPa] & Origen', ['Tubo 80×80×6.35 & IRAM-IAS U 500-2592 TE-20 & 220 & 310 & Decisión interna D-119', f"Placa BR1-G{', cartela G16' if pie else ''} y testera & F-24 (IRAM-IAS U 500-42) & 235 & 360 & Decisión interna D-94", 'Base roscada BR1-UT & F-36 (IRAM-IAS U 500-42) & 355 & 490 & Decisión interna D-94', 'Metal de aporte & E70 & --- & 480 ($F_{EXX}$) & Decisión interna D-94'], '@{}p{4.3cm}p{4.2cm}ccp{2.6cm}@{}', 'Materiales.', size='footnotesize')
          + tabla('Dato & Valor & Origen', ['Placa BR1-G & 220 × 164 × 12.7~mm & CAD', f'Base BR1-UT, espesor & {fm(U.TUT[n], 2)}~mm & CAD', 'Bulones & 4 M16×2, a ±58 y ±82~mm del centro; agujero de 18~mm & CAD', f'Chapa de la testera bajo la base & {fm(U.TT[n], 2)}~mm & CAD', ('Cartela G16 & 9.53~mm; borde soldado de 190~mm; solape del tubo de 55~mm' if pie else 'Filete del tubo contra la placa & 6.35~mm en todo el contorno') + (' & CAD' if pie else ' & Decisión interna D-146'), f'Filete de la base contra la testera & {fm(U.TT[n], 2)}~mm en todo el contorno & Decisión interna D-146'], '@{}p{4.8cm}p{6.4cm}p{3.6cm}@{}', 'Geometría de la unión.', size='footnotesize')
          + r"\begin{figure}[H]\centering " + geometria(n) + (r"\hspace{6mm}" + DN.plano(dict(N.geo('G16'), viga_n='placa BR1-G')) if pie else '') + rf"\caption{{Placa BR1-G vista desde la {TIT[n][2] if n != 'UC-02' else 'barra'}{' y cartela G16 en su plano; en rojo, el borde soldado' if pie else ''}. Cotas en mm.}}\end{{figure}}" + "\n")
    d.add(r"\section{Nomenclatura}" + "\n" + tabla('Símbolo & Unidad & Significado & Origen', ['$V_x$, $V_y$ & kN & Corte según el lado de 164 y el de 220 de la placa & Modelo estructural', '$N$ & kN & Axil en la junta ($+$ despega la placa) & Modelo estructural', '$M_x$, $M_y$, $T$ & kN·m & Momentos y torsión en el centro de la junta & Modelo estructural', '$T_u$, $V_u$ (bulón) & kN & Tracción y corte del bulón más cargado & Cálculo', '$A_b$, $T_b$ & mm², kN & Área nominal y precarga del bulón & AISC t.~J3.1M', '$d$, $b_{ef}$ & mm & Voladizo y ancho de placa que trabaja & Cálculo', '$q$ & N/mm & Fuerza por unidad de largo de filete & Cálculo', '$h$, $a$ & mm & Cateto y garganta del filete & Decisión interna D-146'] + (['$b_W$, $L_{ov}$ & mm & Ancho de Whitmore; solape del tubo & DG 29 §5.1; CAD', '$M_{ip}$, $M_{op}$ & kN·m & Momento en el plano de la cartela y fuera de él & Modelo estructural'] if pie else []) + ['$\\nu$ & --- & Coeficiente de la combinación & ISO 5049-1 t.~5', '$U$, DCR & --- & Relación demanda/capacidad & Cálculo'], '@{}p{2.8cm}p{1.6cm}p{6.8cm}p{3.6cm}@{}', 'Nomenclatura.', size='small'))
    dc = lambda k, x: N.dem_cap(k.split('|')[1], x) if k.startswith('G16|') else (fm(x['dem'], 0 if x['u'] == 'N/mm' else 3 if 'm' in x['u'] else 1) + ' ' + x['u'], fm(x['cap'], 0 if x['u'] == 'N/mm' else 3 if 'm' in x['u'] else 1) + ' ' + x['u'])
    cb = lambda v: f"{esc(C.LC[v[3]].strip(' \"'))} (LC~{v[3]}, $\\nu = {fm(B.NU[v[4]['cs']], 2)}$), barra {v[1]}, nudo {v[2]}"
    d.add(r"\section{Resumen de verificaciones}" + "\n" + tabla('Verificación & Demanda & Capacidad & DCR & Estado', [f"{'\\textbf{' + nom(k) + '}' if j == 0 else nom(k)} & {dc(k, v[5])[0]} & {dc(k, v[5])[1]} & {fm(v[0], 2)} & {estado(v[0])}" for j, (k, v) in enumerate(od)], '@{}p{8cm}rrcc@{}', 'Resumen de resistencia. La demanda lleva $\\nu$ y la capacidad lleva $\\phi$.' + (f" No llegan a 0.01 y no se desarrollan: {', '.join(chicos)}." if chicos else ''), size='footnotesize') + r'El resumen de fatiga está en la sección~\ref{sec:fat}.' + '\n')
    fz = {}
    for k, v in od: fz.setdefault((v[1], v[3]), v)
    v0 = next(v for k, v in od if not k.startswith('G16|')) if not pie else od[0][1]; f0 = v0[4]; b, e0, _, _ = M.ext(v0[3], v0[1], v0[2])
    ay = 'x' if abs(f0['Mx']) >= abs(f0['My']) else 'y'
    d.add(r"\section{Demanda}" + "\nLos esfuerzos salen del modelo estructural, en el extremo de la barra, y se trasladan al centro de la junta por equilibrio.\n" + paso('Traslado al centro de la junta', al(r"\mathbf{F}_J &= \mathbf{F},\quad \mathbf{M}_J = \mathbf{M} + \mathbf{r}\times\mathbf{F}"), 'Equilibrio', '$\\mathbf r$: vector del centro de la junta al nudo del modelo.')
          + tabla('Barra & Combinación & $V_x$ & $V_y$ & $N$ & $M_x$ & $M_y$ & $T$', [f"{a} & {esc(C.LC[l].strip(' \"'))} & " + ' & '.join(fm(v[4][z] + 0., 2) for z in ('Vx', 'Vy', 'N', 'Mx', 'My', 'T')) for (a, l), v in fz.items()], '@{}llrrrrrr@{}', 'Acción de la barra en el centro de la junta, en las combinaciones que gobiernan algún chequeo ($\\times\\nu$; kN y kN·m).', size='footnotesize')
          + r"\begin{figure}[H]\centering " + dcl_planta(n, f0) + r"\hspace{8mm}" + dcl_alzado(f0, ay) + rf"\caption{{Cuerpo libre de la placa BR1-G, {cb(v0)}. Izquierda: en su plano, corte y torsión (rojo) y reacción de cada bulón (azul). Derecha: de costado, axil y momento (rojo) y fuerza de cada fila (azul; hacia abajo, tracción de los bulones; hacia arriba, contacto). kN y kN·m.}}\end{{figure}}" + "\n")
    s = D['S'][v0[1]][D['LC'].index(v0[3])]; L = float(np.linalg.norm(np.subtract(*(D['N'][z] for z in D['M'][v0[1]][:2])))); X = np.linspace(0, L, len(s)); g = lambda j: [(a, float(c)) for a, c in zip(X, s[:, j])]
    d.add(r"\begin{figure}[H]\centering " + N.diagramas([('N', 'kN', g(0)), ('V_y', 'kN', g(1)), ('M_z', 'kN·m', g(5)), ('M_y', 'kN·m', g(4))], ancho=9.5, todos=False, marcas=[(X[0] if D['M'][v0[1]][0] == v0[2] else X[-1], 'junta')]) + rf"\caption{{Esfuerzos a lo largo de la barra {v0[1]}, de {fm(L, 0)}~mm, en las cinco secciones que reporta el modelo estructural ($N>0$: compresión).}}\end{{figure}}" + "\n")
    d.add(r"\needspace{26\baselineskip}\section{Verificaciones de resistencia}" + "\n")
    for k, v in od:
        x = v[5]; d.add(chequeo(esc(nom(k)), cb(v), *dc(k, x), v[0]))
        for p in pasos(n, k, x, v[4]): d.add(p)
    d.add(N.fatiga(fat))
    if pie: d.add(propuestas())
    sup = ['S-CR20 & Cateto de los filetes & ' + ('6.35~mm en el tubo, la cartela y la base' if n != 'UC-02' else '6.35~mm en el tubo; 4.76~mm en la base') + ' & Decisión interna D-146; el CAD no trae la soldadura & a verificar', 'S-CR22 & Clase y precarga de los bulones M16 & 8.8, apretados a 91~kN & El CAD no las indica; precarga de AISC t.~J3.1M & a verificar'] + (['S-CR43 & Rigidez de costado de la cartela G6, en el otro extremo de la diagonal & Sin flexión fuera de su plano & Interpretación: chapa delgada; así está en el modelo estructural & aceptado'] if pie else [])
    d.add(r"\section{Supuestos vigentes}\label{sec:sup}" + "\n" + tabla('ID & Dato & Valor & Origen & Estado', sup, '@{}lp{3.9cm}p{4cm}p{4cm}l@{}', 'Supuestos vigentes.', size='footnotesize'))
    rc, err = d.compilar(sal, f'memoria-carro-{n}'); print(*err, sep='\n'); print(n, nom(mx[0]), round(mx[1][0], 3), '|', fo[0][0], round(float(fo[0][1]['U']), 3), '| ISO máx', round(max(float(r['iso']['U']) for _, r in fo if r.get('iso')), 2))


if __name__ == '__main__':
    for n in sys.argv[1:] or U.U: generar(n)
