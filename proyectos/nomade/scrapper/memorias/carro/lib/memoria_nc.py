"""Memorias (formato C) de los nudos soldados del carro del redler, una por nudo, con RISA V20. Los pasos comunes son los del puente (memnudo.py).
Uso: python3 calc_nudos.py; python3 resultados.py; python3 memoria_nc.py NC-12 [NC-13 ...]"""
import sys, re, json, pickle, glob, os, math
from pathlib import Path
import numpy as np
import calc_nudos as C, figuras, nodos, fatiga_carro as FC
import memnudo as MN, memfatiga as MF, dibujos_n as DN
from doc import Doc, al, paso, chequeo, estado, tabla, fm, esc
from esquemas import E, R as ROJO, Z as AZUL, N as NEGRO, diagramas, mohr, principales
B, V = C.B, C.V
CARRO = C.AQ.parent; STEP = Path(os.environ.get('CARRO_STEP', '/tmp/n24/nc')); FECHA = '30 de diciembre de 2026'
D = pickle.load(open(CARRO / 'datos/P.pkl', 'rb')); G = json.loads((CARRO / 'datos/uniones.json').read_text()); M = C.Modelo(D, G)
CAR = {g['id']: g for g in G['cartelas']}; RAM = {u['id']: u for u in G['ramas']}; K = {g['id']: C.armar_cartela(M, g)[0] for g in G['cartelas']}
perf = lambda m: B.SHAPE[M.D['M'][m][2]]; nomperf = lambda m: perf(m).replace('X', '$\\times$')
MODO = {'rotura del tubo en la ranura': 'rotura', 'filetes tubo-chapa': 'filete_tubo', 'pared del tubo junto al filete': 'corte_pared', 'sección de Whitmore': 'whitmore', 'bloque de corte': 'bloque',
        'chapa junto al filete del tubo': 'base_tubo', 'filetes': 'filete', 'borde de la chapa': 'borde', 'pared junto al filete': 'base', 'cara del tubo': 'cara', 'filete perimetral': 'k5', 'cara del tubo pasante': 'pared'}
TXT = {'rotura': 'rotura del tubo en la ranura', 'filete_tubo': 'filetes entre el tubo ranurado y la chapa', 'corte_pared': 'corte de la pared del tubo junto al filete', 'whitmore': 'sección de Whitmore de la chapa',
       'bloque': 'bloque de corte de la chapa', 'base_tubo': 'chapa junto al filete del tubo'}


def nombre(i, k):
    """Nombre del chequeo por tipo de pieza (sin el número de barra)."""
    if i in CAR:
        g = CAR[i]
        if ', apoyo en ' in k and K[i].uni and not k.startswith('cara'):
            return f"Cartela {g['pieza']}, " + {'filetes': 'filetes contra los tubos', 'pared junto al filete': 'metal base junto al filete', 'borde de la chapa': 'borde soldado de la chapa'}[k.split(', apoyo en ')[0]]
        if ', apoyo en ' in k:
            a, m = k.split(', apoyo en '); j = next(n for n, x in enumerate(K[i].ap) if x['barra'] == m) + 1; b = K[i].ap[j - 1]['B']
            a = {'filetes': 'filetes contra el tubo', 'cara del tubo': 'cara del tubo', 'pared junto al filete': 'metal base junto al filete', 'borde de la chapa': 'borde de la chapa'}[a]
            return f"Cartela {g['pieza']}, {a} (apoyo {j}, {b}×{b})"
        return f"Cartela {g['pieza']}, {TXT[MODO[k]]}"
    u = RAM[i]; return f"Tubo {u['B']}×{u['B']} contra tubo {u['Bo']}×{u['Bo']}{' (cruz)' if u['X'] else ''}, {'filete perimetral' if 'filete' in k else 'cara del tubo que recibe'}"


def comb(lc, i):
    cs = C.caso(lc); m, n = (CAR[i]['barra'], CAR[i]['nodo']) if i in CAR else (RAM[i]['barra'], RAM[i]['nodo'])
    return f"{esc(C.LC[lc].strip(' \"'))} (LC~{lc}, $\\nu = {fm(B.NU[cs], 2)}$), barra {m}, nudo {n}"


def geo(i):
    """Geometría de la cartela con los nombres que usan los dibujos del puente."""
    c, g = K[i], CAR[i]; a = c.ap; nm = lambda j: f"apoyo {j + 1}"
    return dict(th=abs(c.th_deg) if c.th_deg >= 0 else c.th_deg, sW=c.sW, Lov=c.Lov, eb=c.eb, ec=c.ec if not c.uni else min(p[0] for p in c.P) - 1, Lfree=c.Lfree, bW=c.W['b'], b0=c.W['b0'], lb=c.lb, lc=c.lc, poli=[tuple(p) for p in c.P], t=c.t,
                viga=tuple(c.viga), columna=tuple(c.columna) if not c.uni else (0., 1.), barra=perf(g['barra']), viga_n=nm(0) if not c.uni or len(a) == 1 else 'apoyos 1 y 2', col_n=nm(1) if not c.uni else '', h=c.h_t, ranura=c.t + 2)


# ---------------------------------------------------------------- esquemas propios del carro
def dcl_uni(i, x):
    """Cuerpo libre de la cartela con un solo borde soldado: axil y corte de la barra (rojo), reacciones del borde (azul), en el plano de la chapa."""
    c, g, d = K[i], geo(i), x['det']; Fb = np.array([d['V'], d['N']]) / 1e3; u, nn, _ = DN._ej(g); F = np.array(x['F'][:2])
    e = DN.chapa(g, 'dcl borde', ancho=6.2, apoyos=False, largo=25, dx=(-20, 45)); DN._axil(e, x['ac']['N']); L = .85 / e.k; o = .06 / e.k; cen = np.array([x['cen'], g['eb']])
    assert np.allclose(F, Fb)
    s = -np.sign(Fb[1]) or 1; a, b = cen - [0, o], cen - [0, o + L]                              # reacción normal: −N
    e.fle(tuple(b if s > 0 else a), tuple(a if s > 0 else b), '', AZUL).tex(*(cen - [0, 2.3 * o + L]), f'$N={abs(Fb[1]):.1f}$', 'north', AZUL)
    q = cen + [.35 / e.k, -.25 / e.k]; s = -np.sign(Fb[0]) or 1
    if abs(Fb[0]) >= .05: e.fle(tuple(q + [0 if s > 0 else L, 0]), tuple(q + [L if s > 0 else 0, 0]), '', AZUL).tex(q[0] + L + o, q[1], f'$V={abs(Fb[0]):.1f}$', 'west', AZUL)
    q = cen - [.55 / e.k, .55 / e.k]; m = -d['Mz'] / 1e6
    if abs(m) >= .005: e.mom(q[0], q[1], .28 / e.k, *((200, -20) if m < 0 else (-20, 200)), '', AZUL).tex(q[0] - .38 / e.k, q[1], f'$M={abs(m):.2f}$', 'east', AZUL)
    for a, b in c.segs: e.linea((a, g['eb']), (b, g['eb']), e='line width=1.6pt', c=AZUL)
    return '% esq:dcl\n' + e.out()


def borde_uni(i, x):
    """Tensión normal a lo largo del borde soldado (elástica): N/A ± M/S, con los tramos soldados en rojo."""
    c = K[i]; x0, x1 = c.segs[0][0] if len(c.segs) == 1 else min(s[0] for s in c.segs), max(s[1] for s in c.segs); l = x1 - x0; fa, fb = x['N'] / x['A'], x['Mz'] / x['S']; e = E(5., -.25 * l, 1.25 * l, 'borde único')
    a, b = -(fa - fb), -(fa + fb); mx = max(abs(a), abs(b), 1e-6); k = .22 * l / mx
    for s, t in c.segs: e.linea((s - x0, 0), (t - x0, 0), e='line width=1.8pt', c=ROJO)
    e.linea((0, 0), (l, 0), e='thin').macizo([(0, 0), (0, k * a), (l, k * b), (l, 0)], AZUL, .16).linea((0, 0), (0, k * a), (l, k * b), (l, 0), e='semithick', c=AZUL); o = .06 / e.k
    for p, v, an in ((-o, a, 'east'), (l + o, b, 'west')): e.tex(p, k * v * .5, f'${v:.0f}$', an, AZUL)
    return '% esq:tensiones\n' + e.tex(l / 2, min(0, k * a, k * b) - .12 / e.k, 'MPa, compresión positiva', 'north').out()


# ---------------------------------------------------------------- pasos propios del carro
def p_uni(r, g, cid):
    x = r['res']; i = cid.split('.')[0]; c = K[i]; F, Mo = x['F'], x['M']; d = x['det']
    p = [paso('Cuerpo libre de la chapa', al(r"\textstyle\sum F_x = 0,\quad \sum F_y = 0,\quad \sum M = 0"), 'Equilibrio',
              'Rojo: axil que trae la barra. Azul: reacciones del borde soldado, en kN y kN·m. ' + ('Los dos apoyos están sobre el mismo borde recto. ' if len(c.segs) > 1 else '') + 'El borde toma toda la acción de la barra.', dcl_uni(i, x)),
         paso('Fuerza y momento en el borde', al(rf"F_x &= {fm(F[0], 2)},\quad F_y = {fm(F[1], 2)},\quad F_z = {fm(F[2], 2)}\kN", rf"M_x &= {fm(Mo[0], 3)},\quad M_y = {fm(Mo[1], 3)},\quad M_z = {fm(Mo[2], 3)}\kNm"),
              'Modelo estructural y CAD', 'Fuerza y momentos del extremo de la barra trasladados al baricentro del borde. $x$ sigue el borde, $y$ es normal a él y $z$ es normal a la chapa.'),
         paso('Fuerza por unidad de largo', al(rf"L_w &= 2\,l = {fm(x['L'], 0)}\mm,\quad q_{{pico}} = {fm(x['qel'], 0)},\quad q_{{medio}} = {fm(x['qm'], 0)}\ \mathrm{{N/mm}}", rf"q &= " + (r"\max(q_{par};\ q_{pico};\ 1{,}25\,q_{medio})" if c.par else r"\max(q_{pico};\ 1{,}25\,q_{medio})") + rf" = \boxed{{{fm(x['q'], 0)}\,\mathrm{{N/mm}}}}"),
              'AISC Design Guide 29 §5.1 (factor de ductilidad)', 'Filete doble, uno por cara de la chapa; reparto elástico.' + (' $q_{par}$: el momento tomado como par entre los dos apoyos; vale el mayor de los dos repartos.' if c.par else ''), borde_uni(i, d))]
    return p + [paso(t, al(*e), ref, exp) for t, e, ref, exp in V.pasos_filete(x, '', [], '', r['caso'])[1:]]


def p_borde(r, g, cid):
    x = r['res']; i = cid.split('.')[0]; c = K[i]; t = c.t; l = x['l']; MOH = r.get('mohr')
    fin = lambda b0: [paso('Flexión de costado y torsión', al(rf"u_{{op}} &= \frac{{|M_{{op}}|}}{{0{{,}}90\,F_y\,l t^2/4}} = {fm(x['uop'], 3)},\quad u_T = \left(\frac{{T}}{{0{{,}}90\cdot0{{,}}60F_y\,l t^2/2}}\right)^2 = {fm(x['ut'], 3)}", rf"U &= {fm(b0, 3)} + {fm(x['uop'], 3)} + {fm(x['ut'], 3)} = \boxed{{{fm(x['dcr'], 3)}}}"),
                           'AISC 360-22 F11 y H3.3', f"Momento fuera del plano de la chapa, {fm(abs(x['Mop']) / (1e6 if x['uni'] else 1), 3)}~kN·m, y torsión, {fm(abs(x['T']) / (1e6 if x['uni'] else 1), 3)}~kN·m, que trae el extremo de la barra.")]
    if x['uni']:
        u = abs(x['N']) / x['Nr'] + abs(x['Mz']) / x['Mr'] + (x['V'] / x['Vr']) ** 2
        p = [paso('Resistencias del borde', al(rf"\phi N_n &= 0{{,}}90\,F_y\,l\,t = {fm(x['Nr'] / 1e3, 1)}\kN,\quad \phi V_n = 0{{,}}60\,F_y\,l\,t = {fm(x['Vr'] / 1e3, 1)}\kN", rf"\phi M_n &= 0{{,}}90\,F_y\,S = {fm(x['Mr'] / 1e6, 3)}\kNm"),
                  'AISC 360-22 J4.1, J4.2 y F11', f"Sección de la chapa junto al filete: $l = {fm(l, 1)}$~mm soldados, módulo elástico $S = {fm(x['S'], 0)}$~mm³.", borde_uni(i, x)),
             paso('Interacción en el plano', al(rf"U_0 &= \frac{{|N|}}{{\phi N_n}} + \frac{{|M_z|}}{{\phi M_n}} + \left(\frac{{V}}{{\phi V_n}}\right)^2 = \frac{{{fm(abs(x['N']) / 1e3, 1)}}}{{{fm(x['Nr'] / 1e3, 1)}}} + \frac{{{fm(abs(x['Mz']) / 1e6, 3)}}}{{{fm(x['Mr'] / 1e6, 3)}}} + \left(\frac{{{fm(abs(x['V']) / 1e3, 1)}}}{{{fm(x['Vr'] / 1e3, 1)}}}\right)^2 = {fm(u, 3)}"),
                  'AISC 360-22 H1 y H3.2 (suma lineal, del lado seguro)', 'Axil, momento en el plano y corte en la misma sección y combinación.')]
        s, ta, fa, fb = abs(x['N']) / x['A'] + abs(x['Mz']) / x['S'], abs(x['V']) / x['A'], abs(x['N']) / x['A'], abs(x['Mz']) / x['S']
    else:
        MN.EST['__borde'] = None; p = MN.p_borde(dict(r, res=dict(x, dcr=x['dcr0'])), {i: geo(i)}, cid); u = x['dcr0']
        s0 = l * t; fa, fb, ta = x['Pr'] * 1e3 / s0, 6e6 * x['Mr'] / (t * l * l), x['Vr'] * 1e3 / s0; s = fa + fb
    p += fin(u)
    if MOH:
        cc, rr = principales(s, ta)[:2]
        p.append(paso('Tensiones principales en la punta del borde', al(rf"\sigma_x &= {fm(fa, 1)} + {fm(fb, 1)} = {fm(s, 1)}\MPa,\quad \tau_{{xy}} = {fm(ta, 1)}\MPa", rf"\sigma_1,\,\sigma_2 &= \frac{{\sigma_x}}{{2}} \pm \sqrt{{\left(\frac{{\sigma_x}}{{2}}\right)^2 + \tau_{{xy}}^2}} = {fm(cc + rr, 1)};\ {fm(cc - rr, 1)}\MPa"),
                      'Shigley, 11.ª ed. SI, ec. 3-13 y 3-24', 'Axil más flexión en el plano, y corte medio, en el borde más exigido del nudo. Es una lectura del estado de tensión; no reemplaza a la interacción.', mohr(s, ta)))
    return p


def p_whit(r, g, cid):
    x = r['res']; p = MN.p_whitmore(dict(r, res=dict(x, dcr=x['dcr0'])), g, cid); iso = p.pop(); p = [re.sub(r'\$L\$: mitad del tramo[^.]*\.', '$L$: del centro de la sección de Whitmore al borde soldado, sobre el eje.', z) for z in p]; assert not any('nervio' in z for z in p)
    if x['ut'] >= .0005:
        p.append(paso('Torsión de la chapa', al(rf"u_T &= \left(\frac{{T}}{{0{{,}}90\cdot0{{,}}60F_y\,b_W t^2/2}}\right)^2 = {fm(x['ut'], 3)},\quad U = {fm(x['dcr0'], 3)} + {fm(x['ut'], 3)} = \boxed{{{fm(x['dcr'], 3)}}}"), 'AISC 360-22 H3.3', f"Torsión del extremo de la barra, $T = {fm(abs(x['T']), 3)}$~kN·m."))
    return p + [iso]


def p_corte(r, g, cid):
    x = r['res']; p = MN.p_corte_pared(dict(r, res=dict(x, dcr=x['dcr0'])), g, cid)
    return p + [paso('Punto más cargado del filete', al(rf"\phi r_n &= 0{{,}}75\cdot0{{,}}60\,F_u\,t_d = {fm(x['q4'], 0)}\ \mathrm{{N/mm}},\quad \frac{{q}}{{\phi r_n}} = \frac{{{fm(x['q'], 0)}}}{{{fm(x['q4'], 0)}}} = {fm(x['q'] / x['q4'], 3)}", rf"U &= \max({fm(x['dcr0'], 3)};\ {fm(x['q'] / x['q4'], 3)}) = \boxed{{{fm(x['dcr'], 3)}}}"),
                     'AISC 360-22 J4.2(b)', '$q$: fuerza por largo en el punto más cargado del grupo de filetes, con los momentos del extremo de la barra.')]


def p_libre(x):
    if x.get('tapa'):
        return [paso('Extremo del tubo con tapa', al(rf"l_{{end}} &= B\sqrt{{1-\beta}} = {fm(x['Bcar'], 0)}\sqrt{{1-{fm(x['beta_e'], 3)}}} = {fm(x['Bcar'] * (1 - x['beta_e']) ** .5, 1)}\mm > {fm(x['ext'], 1)}\mm", rf"U_{{sin\ tapa}} &= 2\cdot{fm(x['dcr1'], 3)} = {fm(2 * x['dcr1'], 3)},\quad U_{{con\ tapa}} = \boxed{{{fm(x['dcr'], 3)}}}"), 'AISC 360-22 K1.4 y comentario',
                     r'El extremo del tubo que recibe está más cerca que $l_{end}$: sin tapa, la resistencia baja a la mitad. Con una tapa soldada en todo el borde no hay distancia mínima. La tapa está en el CAD; su soldadura se supone (S-CR74).')]
    return [paso('Extremo libre del tubo', al(rf"U &= 2\cdot{fm(x['dcr1'], 3)} = \boxed{{{fm(x['dcr'], 3)}}}"), 'AISC 360-22 K1.4', r'El extremo abierto del tubo que recibe está más cerca que la distancia mínima de la cláusula: la norma reduce la resistencia a la mitad.')] if x['libre'] else []


def p_cara(r, g, cid):
    """Pared del tubo bajo la chapa: fuerza normal y momentos de la huella."""
    x = dict(r['res']); x.setdefault('Rk', -1); Fy = B.FY_TUBO; b0 = x['dcr1']; k = 'dcr_N' in x; uR = x.get('dcr_N', x['dcr1'])
    p = [paso('Fuerza normal a la cara', al(rf"R &= |F_n| = \boxed{{{fm(x['R'] / 1e3, 2)}\kN}}"), 'Equilibrio de la chapa', 'Componente normal a la pared del tubo de la fuerza que baja por este apoyo.', DN.cara(x))]
    if 'lim' in x:                                                      # G10 con sus nervios: rectángulo
        Rc = x['lim']['Pcara']; p.append(paso('Plastificación de la pared', al(rf"\phi R_n &= {fm(Rc[0] / 1e3, 2)}\kN,\quad \frac{{R}}{{\phi R_n}} = {fm(uR, 3)}"), 'AISC DG 24 t.~8-2; AISC 360-22 K2.3', f"Con los dos nervios la huella es un rectángulo de {fm(x['hue'][0], 0)}~×~{fm(x['hue'][1], 0)}~mm; $B = {x['B']}$ y $t = {fm(x['t'], 2)}$~mm."))
    elif x['trans']:
        p.append(paso('Resistencia de la chapa transversal', al(rf"B_e &= \frac{{10}}{{B/t}}\,\frac{{F_y t}}{{F_{{yp}} t_p}}\,b_p = {fm(x['Be'], 1)}\mm \le b_p = {fm(x['N_'], 1)}\mm", rf"\phi R_n &= 0{{,}}90\,F_{{yp}} t_p B_e = {fm(x['Rn'] / 1e3, 2)}\kN,\quad \frac{{R}}{{\phi R_n}} = {fm(uR, 3)}"),
                      'AISC 360-22 K1-1 y J4-1', f"Chapa atravesada al eje del tubo: trabaja solo el ancho eficaz. $B = {x['B']}$, $t = {fm(x['t'], 2)}$, $t_p = {fm(x['tp'], 2)}$~mm."))
    else:
        p += [paso('Interacción con el esfuerzo del tubo', al(rf"U_o &= \frac{{f_{{op}}}}{{F_y}} = \frac{{{fm(max(x['fop'], 0), 1)}}}{{{fm(Fy, 0)}}} = {fm(x['U'], 3)},\quad Q_f = 1 - 0{{,}}3\,U_o(1+U_o) = {fm(x['Qf'], 3)}"), 'AISC 360-22 K1-3 y K1-6 ($F_c = F_y$)', 'Tensión de compresión del tubo que recibe, en la misma combinación; $Q_f = 1$ con la cara traccionada.'),
              paso('Plastificación de la pared', al(rf"R_n &= \frac{{F_y t^2}}{{1 - t_p/B}}\left(\frac{{2l}}{{B}} + 4\sqrt{{1 - t_p/B}}\,Q_f\right) = {fm(x['Rn'] / 1e3, 2)}\kN,\quad \frac{{R}}{{\phi R_n}} = {fm(uR, 3)}"), 'AISC DG 24 t.7-2, ec.~K1-9; AISC 360-22 J10.10', f"Líneas de fluencia, $\\phi = 1{{,}}00$: $B = {x['B']}$, $t = {fm(x['t'], 2)}$ (de cálculo), $t_p = {fm(x['tp'], 2)}$, $l = {fm(x['N_'], 1)}$~mm.")]
    if k:
        a, b = x['Mip'] / 1e6, x['Mop'] / 1e6
        p.append(paso('Momentos de la chapa sobre la pared', al(rf"\phi M_{{n,ip}} &= \frac{{F_y t^2}}{{4}}\,L\left[\frac{{2B}}{{L}} + \frac{{4L}}{{B-c}} + 8\sqrt{{\frac{{B}}{{B-c}}}}\right]Q_f = {fm(x['Mnip'] / 1e6, 3)}\kNm",
                                                                rf"\phi M_{{n,op}} &= \frac{{F_y t^2}}{{4}}\,\frac{{4\sqrt{{a^2cB\rho}} + L\rho}}{{a^2}}\,Q_f = {fm(x['Mnop'] / 1e6, 3)}\kNm,\quad a = \tfrac{{B-c}}{{2}},\ \rho = 2a^2+2ac", rf"U &= {fm(uR, 3)} + \frac{{{fm(abs(a), 3)}}}{{{fm(x['Mnip'] / 1e6, 3)}}} + \frac{{{fm(abs(b), 3)}}}{{{fm(x['Mnop'] / 1e6, 3)}}} = \boxed{{{fm(b0, 3)}}}"),
                      'Manual AISC 15.ª, parte 9, ec. 9-32 y 9-34; Decisión interna D-153', f"Huella $c \\times L$ de {fm(x['hue'][0], 1)}~×~{fm(x['hue'][1], 1)}~mm ($c$ a lo ancho del tubo, $L$ a lo largo). La fuerza y los dos momentos se suman en forma lineal."))
    else: p.append(paso('Uso', al(rf"U &= \frac{{R}}{{\phi R_n}} = \boxed{{{fm(b0, 3)}}}"), 'Cociente demanda sobre capacidad', 'La chapa ocupa más del 85\\,\\% del ancho de la cara: la línea de fluencia de la pared no rige.'))
    return p + p_libre(x)


def p_k5(r, g, cid):
    x = r['res']; u = RAM[cid.split('.')[0]]
    return [paso('Propiedades del filete', al(rf"t_w &= 0{{,}}707\,h = {fm(x['tw'], 2)}\mm,\quad B_e = {fm(x['Be'], 1)}\mm,\quad l_e = {fm(x['le'], 1)}\mm", rf"S_{{ip}} &= {fm(x['Sip'], 0)}\mm^3,\quad S_{{op}} = {fm(x['Sop'], 0)}\mm^3"), 'AISC 360-22 K1-1, K5-5, K5-6 y K5-7', f"Cateto $h = {fm(x['tw'] / .707, 2)}$~mm en todo el contorno. En rojo, los largos que trabajan.", DN.k5(x, u['Bo'], u['B'])),
            MN.p_k5(r, g, cid + '.x')[1]]


def p_pared(r, g, cid):
    x = dict(r['res']); u = RAM[cid.split('.')[0]]; x['dcr'] = x['dcr1']; f = DN.pared_T; DN.pared_T = lambda y, a, b, X=False, ancho=5.: f(y, u['Bo'], u['B'], X=u['X'])
    try: p = MN.p_pared(dict(r, res=x), g, cid)
    finally: DN.pared_T = f
    return p + p_libre(r['res'])


def p_base(r, g, cid):
    x = r['res']; c = cid + '_tubo' if cid.endswith('.base') and False else cid; return [t.replace(', DN', '') for t in MN.p_base(r, g, c)]


PASOS = {'rotura': MN.p_rotura, 'filete_tubo': MN.p_filete_tubo, 'corte_pared': p_corte, 'whitmore': p_whit, 'bloque': MN.p_bloque, 'base_tubo': p_base, 'base': p_base, 'borde': p_borde, 'cara': p_cara, 'k5': p_k5, 'pared': p_pared}


def pasos(i, k, lc, x, moh):
    modo = MODO[k.split(', apoyo')[0]]; r = dict(res=x, dcr=x['dcr'], lc=lc, caso=C.caso(lc), nudo='', pos='', mohr=moh); g = {i: geo(i)} if i in CAR else {}
    if modo == 'filete':
        if K[i].uni: return p_uni(r, g, f'{i}.{modo}')
        viga = K[i].ap[0]['barra'] == k.split('apoyo en ')[1]; return MN.p_interfaz(r, g, f"{i}.filete_{'viga' if viga else 'col'}")
    return PASOS[modo](r, g, f'{i}.{modo}')


def dem_cap(k, x):
    q = MODO[k.split(', apoyo')[0]]; n0 = lambda v: fm(v, 0) + ' N/mm'
    if q in ('filete_tubo', 'filete'): return n0(x['q']), n0(x['phiRn'])
    if q in ('base', 'base_tubo'): return n0(x['q']), n0(x['cap'])
    if q in ('rotura', 'bloque') or (q == 'corte_pared' and x['dcr'] == x['dcr0']): return fm(x['dem'], 1) + ' kN', fm(x['cap'], 1) + ' kN'
    if q == 'corte_pared': return n0(x['q']), n0(x['q4'])
    return 'interacción', '1.00'


# ---------------------------------------------------------------- demanda
def continuas(n):
    """Barras del modelo que pasan por el nudo sin terminar en él."""
    P = np.array(M.D['N'][n], float); L = []
    for m, v in M.D['M'].items():
        if n in v[:2] or v[0] not in M.D['N'] or v[1] not in M.D['N']: continue
        a, b = (np.array(M.D['N'][z], float) for z in v[:2]); u = b - a; s = (P - a) @ u / max(u @ u, 1e-9)
        if 0 < s < 1 and np.linalg.norm(a + s * u - P) < 2: L.append(m)
    return L


def demanda(i, lc):
    """Cuerpo libre del nudo, esfuerzos de las barras y diagramas de la barra ranurada o apoyada, en la combinación que gobierna."""
    m, n = (CAR[i]['barra'], CAR[i]['nodo']) if i in CAR else (RAM[i]['barra'], RAM[i]['nodo']); bs = [q for q in M.barras if q[1] == n]; fil, bar, S = [], [], np.zeros(3)
    W = np.abs([M.barras[q]['dir'] for q in bs]); ax = int(np.argmin((W ** 2).sum(0))); e1, e2 = [(1, 2), (0, 2), (0, 1)][ax]; nm = 'XYZ'
    for j, q in enumerate(bs, 1):
        b, v, F, _ = M.ext(lc, *q); S += F; d = b['dir']; s = M.D['M'][q[0]][2]; bar.append((j, (d[e1], d[e2], d[ax]), v[0]))
        fil.append(f"{j} & {q[0]} & {B.SHAPE[s].replace('X', '$\\times$') if s in B.SHAPE else 'testera' if 'Viga Ruedas' in s else 'enlace'} & " + ' & '.join(fm(z + 0., 2) for z in v) + ' & ' + ' & '.join(fm(z + 0., 2) for z in F))
    fil.append(r"\midrule & & Suma" + ' &' * 6 + ' & ' + ' & '.join(fm(z + 0., 2) for z in S)); fig, fuera = DN.nudo_dcl(bar)
    ct = continuas(n); s = M.D['S'][m][M.D['LC'].index(lc)]; L = float(np.linalg.norm(np.subtract(*(M.D['N'][z] for z in M.D['M'][m][:2])))); X = np.linspace(0, L, len(s)); f = lambda k: [(a, float(c)) for a, c in zip(X, s[:, k])]; xi = X[0] if M.D['M'][m][0] == n else X[-1]
    return rf"""
\textbf{{Nudo de la combinación que gobierna.}} Nudo {n}, {comb(lc, i).split(', barra')[0]}. Cada fila da los esfuerzos del extremo de la barra que llega al nudo y la fuerza que la barra le hace al nudo en ejes globales ($X$ a lo largo del recorrido del carro, $Y$ lateral, $Z$ vertical). {('La suma es lo que el nudo le entrega ' + ('a la barra ' if len(ct) == 1 else 'a las barras ') + ', '.join(ct) + ', que en el modelo ' + ('pasa' if len(ct) == 1 else 'pasan') + ' de largo sin cortarse, más la carga aplicada en el nudo.') if ct else 'La suma es la carga aplicada en el nudo más el efecto de segundo orden del análisis.'}
\begin{{table}}[H]\centering\footnotesize\setlength{{\tabcolsep}}{{3.5pt}}\caption{{Esfuerzos de las barras en el nudo ($\times\nu$; kN y kN·m).}}
\begin{{tabular}}{{@{{}}llrrrrrrrrrr@{{}}}}\toprule N.º & Barra & Perfil & $N$ & $V_y$ & $V_z$ & $T$ & $M_y$ & $M_z$ & $F_X$ & $F_Y$ & $F_Z$\\\midrule
""" + '\\\\\n'.join(fil) + r"""\\\bottomrule\end{tabular}\end{table}
\begin{figure}[H]\centering
""" + fig + rf"""
\caption{{Cuerpo libre del nudo en el plano ${nm[e1]}$--${nm[e2]}$: axil que cada barra le hace al nudo, en kN.""" + ((" Barras " if len(fuera) > 1 else " Barra ") + ", ".join(map(str, fuera)) + ": fuera de este plano o tapada por otra; se lee en la tabla." if fuera else '') + r"""}\end{figure}
\begin{figure}[H]\centering
""" + diagramas([('N', 'kN', f(0)), ('V_y', 'kN', f(1)), ('M_z', 'kN·m', f(5)), ('M_y', 'kN·m', f(4))], ancho=9.5, todos=False, marcas=[(xi, 'nudo')]) + rf"""
\caption{{Esfuerzos a lo largo de la barra {m}, de {fm(L, 0)}~mm, en las cinco secciones que reporta el modelo estructural ($N>0$: compresión). Los momentos del extremo se llevan a la unión.}}\end{{figure}}
"""


# ---------------------------------------------------------------- fatiga
CATF = {'garganta': 'garganta del filete', 'borde_C': 'borde de la chapa junto al filete', 'borde_C2': 'raíz del filete, por la chapa'}


def fila_fat(i, k):
    a, _, z = k.partition('.'); tipo, n = a.split('#')[0], int(a.split('#')[1])
    if i in RAM: return nombre(i, 'filete perimetral') + ', garganta'
    g = CAR[i]; h = f"Cartela {g['pieza']}, "
    if tipo == 'whitmore': return h + 'sección de Whitmore'
    if tipo.startswith('interfaz'):
        j = n - 1; c = K[i]; ap = f"apoyo {min(j, len(c.ap) - 1) + 1}" if not c.uni else 'borde soldado'; return h + f"{CATF[z]} ({ap})"
    return h + ('filetes al tubo, ' if tipo.startswith('filete') or 'tubo' in tipo else '') + CATF.get(z, z)


def fatiga(R):
    L = sorted(R.items(), key=lambda z: -z[1]['U'])
    s = r"""\needspace{24\baselineskip}\section{Verificación a fatiga}\label{sec:fat}
\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Rige AISC 360-22, apéndice 3; ISO 5049-1 §7 va como control. \hfill\textit{Decisión interna D-122}
\item Cada punto (chapa, filete o barra) lleva su propia categoría y su propia tensión. \hfill\textit{Decisión interna D-123}
\item Cargas de servicio: combinaciones LC~4 a 13 del modelo (caso I) divididas por $\nu = 1{,}5$. \hfill\textit{Decisión interna D-125}
\item El rango es el máximo menos el mínimo de la tensión en un mismo punto, entre las diez combinaciones. Todas son con el carro quieto y excavando, así que el rango se repite en cada pasada: $n_{SR} = 1{,}2\cdot10^6$ ciclos. \hfill\textit{Decisión interna D-125}
\item Los momentos del extremo de las diagonales entran en la tensión de la unión. \hfill\textit{Decisión interna D-153}
""" + MF.RAIZ + "\\end{enumerate}\n"
    s += tabla('Símbolo & Unidad & Significado & Origen', [r'$f_{SR}$ & MPa & Rango de tensión en el punto & Cálculo', r'$F_{SR}$ & MPa & Rango admisible & AISC 360-22, ap. 3', r'$F_{TH}$ & MPa & Umbral de la categoría & Tabla A-3.1', r'$C_f$ & --- & Constante de la categoría & Tabla A-3.1',
        r'$n_{SR}$ & --- & Ciclos en la vida útil & Decisión interna D-125', r"$R_{FIL}$ & --- & Reducción por la raíz del filete (categoría C$''$) & Ec. A-3-6M", r'$w$, $t_p$ & mm & Cateto del filete y espesor de la chapa & Norma, CAD', r'$\kappa$ & --- & Tensión mínima sobre máxima, con signo & ISO 5049-1 §7'], '@{}llp{6.6cm}p{4.6cm}@{}', 'Símbolos de la verificación a fatiga.', size='footnotesize')
    s += MF._curvas(R, fm) + tabla(r"Lugar & Caso & Cat. & $f_{SR}$ & $F_{SR}$ & DCR & ISO", [f"{'\\textbf{' + k + '}' if j == 0 else k} & {MF._caso(k, r)} & {MF._cat(r['cat'])} & {fm(r['dS'], 0)} & {fm(r['FSR'], 0)} & {fm(r['U'], 2)} & {fm(r['isoM']['U'], 2) if r.get('isoM') else '---'}" for j, (k, r) in enumerate(L)], '@{}p{8.2cm}ccrrcc@{}', r'Resumen de fatiga (MPa). \emph{ISO}: uso máximo del control, que puede darse en otra barra que la del DCR.', size='footnotesize')
    p = max((r.get('picoM', 0) for r in R.values()), default=0)
    s += al(rf"\frac{{|f|_{{máx}}}}{{0{{,}}66\,F_y}} &= {fm(p, 3)} {'\\le' if p <= 1 else '>'} 1") + r"\hfill{\footnotesize\itshape\color{black!60}Tensión pico del metal base: AISC 360-22, ap. 3, 3.1}\par" + '\n'; vistos = set()
    for k, r in L:
        if r['cat'] in vistos or r['U'] < .02: continue
        vistos.add(r['cat']); ex, eq, ref = MF._tension(r, fm); cap, rc = MF._cap(r, fm); q = r.get('iso')
        s += chequeo(k, r['donde'], f"${fm(r['dS'], 1)}\\MPa$", f"${fm(r['FSR'], 1)}\\MPa$", r['U']) + paso('Tensión en los dos estados', al(*eq), ref, ex)
        s += paso('Rango y ciclos', al(rf"f_{{SR}} &= {fm(r['dS'], 1)}\MPa,\quad n_{{SR}} = 1{{,}}2\cdot10^6"), 'Decisión interna D-125', f"Tracción total de servicio en la LC~{r['hi']['lc']}." if r['cat'] == 'G' else f"Estados que dan el rango: LC~{r['hi']['lc']} y LC~{r['lo']['lc']}.")
        s += paso(f"Rango admisible, categoría {MF._cat(r['cat'])} (caso {MF._caso(k, r)})", al(cap), rc, 'Rango que la categoría admite para esa cantidad de ciclos.', fig=MF._sn(r))
        s += paso('Uso', al(rf"U &= \frac{{f_{{SR}}}}{{F_{{SR}}}} = \frac{{{fm(r['dS'], 1)}}}{{{fm(r['FSR'], 1)}}} = \boxed{{{fm(r['U'], 2)}}}"), 'AISC 360-22, ap. 3, 3.3', 'Cociente entre el rango calculado y el admisible.')
        if q: s += paso('Control ISO 5049-1', al(rf"\kappa &= {fm(q['kappa'], 2)},\quad \sigma_D = {fm(q['cap'], 1)}\MPa,\quad U_{{ISO}} = \frac{{{fm(q['U'] * q['cap'], 1)}}}{{{fm(q['cap'], 1)}}} = {fm(q['U'], 2)}"), 'ISO 5049-1 §7.3, ' + ('tabla~24' if r['cat'] == 'F' else 'tablas~20 y 21') + f", clase {q['clase']}", 'Informativo: no rige. Se informa el punto más exigido para este control, que puede no ser el del rango.' + (f" El máximo del control en este lugar es {fm(r['isoM']['U'], 2)}, en la {r['isoM']['donde']}." if r['isoM']['U'] > q['U'] + .005 else ''))
    return s


# ---------------------------------------------------------------- memoria
class Memo(Doc):
    pass


AR = {'NC-14': 'La placa del pivote del redler (EN1) y su perno se verifican en la memoria AR1; el travesaño entre pivotes y el larguero entre ambos, en la memoria AR3.',
      'NC-17': 'Las placas EN11 y EN13 del cilindro, soldadas a este nudo, se verifican en la memoria AR2, agarre superior del redler.'}


def generar(nc, RES):
    nd, tit, secs = nodos.NC[nc]; ids = [i for i in RES['dem'] if i.split('|')[1] in nd]; grp, fat = {}, {}
    for (i, k), (u, cb, lc, r) in RES['R'].items():
        if i in ids and u > grp.get(nombre(i, k), (-1,))[0]: grp[nombre(i, k)] = (u, i, k, lc, r)
    od = sorted(((n, g) for n, g in grp.items() if g[0] > .005), key=lambda z: -z[1][0]); chicos = [n for n, g in grp.items() if g[0] <= .005]
    for (i, k), r in RES['F'].items():
        n = fila_fat(i, k) if i in ids else None
        if n: FC.sumar(fat, n, dict(r, donde=f"barra {i.split('|')[-1] if i in CAR else i.split('|')[0]}, nudo {i.split('|')[1]}"))
    fo = sorted(fat.items(), key=lambda z: -z[1]['U']); mx, mxf = od[0], fo[0]; car = {}
    for i in ids:
        if i in CAR: car.setdefault(CAR[i]['pieza'], i)
    moh = next((n for n, g in od if 'borde de la chapa' in n or 'borde soldado de la chapa' in n), None); titm = tit[0].lower() + tit[1:]
    d = Memo(f'Nudo {nc}: {titm}', 'Carro del redler, Scrapper (Nómade)', f'Carro del redler, nudo {nc}', rev='1', fecha=FECHA); d.contenido = 'union, pieza, fatiga' if car else 'union, fatiga'
    tapas = sorted({r['tapa'] for _, (_, _, _, _, r) in grp.items() if r.get('tapa')})
    if tapas: st = max((2 * r['dcr1'], n) for n, (_, _, _, _, r) in grp.items() if r.get('tapa'))
    sup = [r'S-CR20 & Cateto de los filetes & 4.75~mm sobre tubo de 50×50×4.75; 6.35~mm sobre tubo de 80×80×6.35 & Decisión interna D-146; el CAD no trae la soldadura & a verificar']
    if any(p in car for p in ('G5', 'G6')): sup.append(r'S-CR43 & Rigidez de costado de las cartelas G5 y G6 & Sin flexión fuera de su plano & Interpretación: chapa delgada; así está en el modelo estructural & aceptado')
    if tapas: sup.append(f"S-CR74 & Tapa en el extremo libre de {' y '.join(tapas)} & Soldada en todo el borde del tubo{'; en M14 y M16, una media tapa a cada lado de la placa EN1' if 'M14' in tapas or 'M16' in tapas else ''} & Medida en el CAD, de 6.35 mm (D-CR14); el CAD no muestra la soldadura. Sin tapa soldada, {esc(st[1][0].lower() + st[1][1:])} llega a {fm(st[0], 2)} & a verificar")
    gob = mx[1][0] >= mxf[1]['U']
    d.portada([(f'Resistencia (AISC 360-22): {mx[0]}', mx[1][0], gob), (f'Fatiga (AISC 360-22, apéndice 3): {mxf[0]}', mxf[1]['U'], not gob)], 'AISC 360-22 y Design Guides 24 y 29 (rigen); ISO 5049-1:1994 (cargas y control)', 'RISA-3D V20, carro con cilindros', 'STEP del carro, 30 dic 2026', 'memorias/carro/lib/memoria_nc.py', 'catetos de los filetes' + ('; tapa en el extremo de ' + ' y '.join(tapas) if tapas else ''))
    sal = CARRO / 'salida' / nc; sal.mkdir(parents=True, exist_ok=True)                      # vista.pdf: vistas.py
    d.add(r"\section{Objeto, alcance y revisiones}" + f"\nSe verifican a resistencia y a fatiga las chapas, los cordones y las paredes de tubo del nudo {nc} del carro del redler ({titm}), con todas las combinaciones del modelo estructural. {AR.get(nc, '')}\n" + r"""
\begin{figure}[H]\centering\includegraphics[width=0.98\linewidth]{vista.pdf}\caption{Nudo """ + nc + r""" según el CAD, visto desde dos lados. Tubos en gris, chapas en verde.}\end{figure}
Nudos equivalentes del modelo estructural: """ + ', '.join(nd) + r""". Cada resultado es el del nudo más exigido.
\begin{table}[H]\centering\small\caption{Control de revisiones.}\begin{tabular}{@{}llp{9cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 24 dic 2026 & Emisión.\\1 & 30 dic 2026 & Verificación con el modelo estructural V20 y los momentos de extremo.\\\bottomrule\end{tabular}\end{table}
""")
    d.add(r"\section{Normas y criterios de cálculo}" + "\n" + tabla('Norma & Cláusulas & Uso', ['ANSI/AISC 360-22 & B4.2, D2, ' + ('F11, H3, J2.4, J4, J10, K1, ' if car else 'J2.4, ') + 'K4.2, K5 y apéndice 3 & Rige: resistencias (LRFD) y fatiga'] +
        (['AISC Design Guide 29 & §4.2, §5.1 & Fuerzas de interfaz y sección de Whitmore', 'Manual AISC 15.ª & parte 9, ec. 9-2, 9-3, 9-32 y 9-34 & Metal base y momentos sobre la pared del tubo'] if car else []) + ['AISC Design Guide 24 & t.~7-2, 8-2, 9-2 & Líneas de fluencia de la pared de los tubos', 'ISO 5049-1:1994 & t.~5, t.~10 y §7 & Cargas, coeficientes $\\nu$ y control',
        'IRAM-IAS U 500-2592 y U 500-42 & t.~1 & Tubos TE-20; chapas F-24'], '@{}p{3.7cm}p{5.1cm}p{6.2cm}@{}', 'Normas aplicadas.') + r"""
\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo llevan el coeficiente $\nu$ de la ISO (caso I 1.5; II 1.33; III 1.2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$. \hfill\textit{Decisión interna D-97}
\item Cada chequeo usa los esfuerzos de una sola combinación, la de mayor uso, sin envolventes. \hfill\textit{Decisión interna D-68}
\item Las uniones de las diagonales se verifican con todos los esfuerzos del extremo, incluidos los momentos. \hfill\textit{Decisión interna D-153}
\item Tubos con espesor de cálculo $t_d = 0.93\,t$. \hfill\textit{Norma, AISC 360-22 B4.2}
\item Las combinaciones de vuelco y auxiliares no gobiernan ningún chequeo. \hfill\textit{Modelo estructural}
\end{enumerate}
""")
    tub = sorted({perf(i.split('|')[-1] if i in CAR else i.split('|')[0]) for i in ids} | {perf(a['barra']) for i in ids if i in CAR for a in K[i].ap} | {perf(RAM[i]['pasante'][0]) for i in ids if i in RAM})
    dat = tabla('Pieza & Material & $F_y$ [MPa] & $F_u$ [MPa] & Origen', [f"Tubos {', '.join(t.replace('X', '×') for t in tub)} & IRAM-IAS U 500-2592 TE-20 & 220 & 310 & Decisión interna D-119"] + ([f"Chapas {', '.join(f'{p} de {fm(CAR[i]['t'], 2)}' for p, i in car.items())}~mm & F-24 (IRAM-IAS U 500-42) & 235 & 360 & Decisión interna D-94"] if car else []) + ['Metal de aporte & E70 & --- & 480 ($F_{EXX}$) & Decisión interna D-94'], '@{}p{4.3cm}p{4.2cm}ccp{2.6cm}@{}', 'Materiales.', size='footnotesize')
    if car:
        gg = {p: geo(i) for p, i in car.items()}
        dat += tabla(r'Chapa & Barra & $t$ & $\theta$ [°] & $e_b$ & $e_c$ & $L_{ov}$ & $l_1$ & $l_2$ & $b_W$', [f"{p} & {v['barra'].replace('X', '$\\times$')} & {fm(v['t'], 2)} & {fm(abs(v['th']), 1)} & {fm(v['eb'], 0)} & {'---' if K[car[p]].uni else fm(v['ec'], 0)} & {fm(v['Lov'], 1)} & " + (' & '.join([fm(s[1] - s[0], 1) for s in K[car[p]].segs] + ['---'] * (2 - len(K[car[p]].segs))) if K[car[p]].uni else f"{fm(v['lb'], 1)} & {fm(v['lc'], 1)}") + f" & {fm(v['bW'], 1)}" for p, v in gg.items()], '@{}lccccccccc@{}',
                     'Chapas de nudo (CAD, mm). $\\theta$: ángulo de la barra con la normal al apoyo 1; $e_b$, $e_c$: del punto de trabajo a las caras de los apoyos 1 y 2; $l_1$, $l_2$: largo de cada filete de apoyo.')
        dat += r"\begin{figure}[H]\centering " + ''.join(rf"\begin{{minipage}}[b]{{0.48\linewidth}}\centering {DN.plano(v)}\\[2pt]{{\small {p}}}\end{{minipage}}\hfill" for p, v in gg.items()) + r"\caption{Chapas de nudo en su plano (CAD). En rojo, los filetes contra los tubos que las reciben. Cotas en mm.}\end{figure}" + '\n'
    if [i for i in ids if i in RAM]:
        q = {}
        for i in ids:
            if i in RAM: q.setdefault(nombre(i, 'filete').split(', filete')[0], []).append(i)
        dat += tabla('Unión & Barras que llegan & Tubo que recibe', [f"{n} & {', '.join(sorted({i.split('|')[0] for i in L}, key=lambda z: int(z[1:])))} & {', '.join(sorted({RAM[i]['pasante'][0] for i in L}))}" for n, L in q.items()], '@{}p{6cm}p{5cm}p{4cm}@{}', 'Uniones de tubo contra tubo, soldadas en todo el contorno.')
    d.add(r"\section{Datos de entrada}" + "\n" + dat)
    d.add(r"\section{Nomenclatura}" + "\n" + tabla('Símbolo & Unidad & Significado & Origen', [r'$N$, $V$, $T$, $M$ & kN, kN·m & Axil ($>0$ compresión), corte, torsión y momento del extremo de barra & Modelo estructural', r'$\nu$ & --- & Coeficiente de la combinación (1.5 / 1.33 / 1.2) & ISO 5049-1 t.~5',
        r'$q$ & N/mm & Fuerza por unidad de largo de filete & Cálculo', r'$h$, $a$ & mm & Cateto y garganta del filete ($a = 0.707\,h$) & Decisión interna D-146', r'$B$, $t$, $t_d$ & mm & Lado del tubo, espesor nominal y de cálculo & CAD; AISC B4.2'] + ([r'$L_{ov}$, $b_W$ & mm & Solape del tubo; ancho de Whitmore & CAD; DG 29 §5.1', r'$t_p$ & mm & Espesor de la chapa & CAD', r'$\alpha$, $\beta$, $r$ & mm & Centroides de la fuerza uniforme & DG 29 §4.2', r'$M_{ip}$, $M_{op}$ & kN·m & Momento en el plano de la chapa y fuera de él & Modelo estructural'] if car else []) +
        [r'$Q_f$ & --- & Efecto del esfuerzo del tubo que recibe & AISC K1-3', r'$U$, DCR & --- & Relación demanda/capacidad & Cálculo', r'$n$ & --- & Factor de seguridad global $= \nu/U_{ISO}$ & Decisión interna D-66'], '@{}p{2.8cm}p{1.6cm}p{6.8cm}p{3.6cm}@{}', 'Nomenclatura.', size='small'))
    fil = []
    for j, (n, (u, i, k, lc, r)) in enumerate(od): de, ca = dem_cap(k, r); fil.append(f"{'\\textbf{' + n + '}' if j == 0 else n} & {de} & {ca} & {fm(u, 2)} & {estado(u)}")
    d.add(r"\section{Resumen de verificaciones}" + "\n" + tabla(r'Verificación & Demanda & Capacidad & DCR & Estado', fil, '@{}p{8cm}rrcc@{}', 'Resumen de resistencia. La demanda lleva $\\nu$ y la capacidad lleva $\\phi$. ' + (f"No llegan a 0.01 y no se desarrollan: {', '.join(chicos)}." if chicos else ''), size='footnotesize') + r'El resumen de fatiga está en la sección~\ref{sec:fat}.' + '\n')
    d.add(r"\section{Demanda}" + "\nLos esfuerzos salen del modelo estructural, en el extremo de cada barra. Se muestra el nudo y la combinación del chequeo de mayor uso; cada verificación indica la suya.\n" + demanda(mx[1][1], mx[1][3]))
    d.add(r"\needspace{26\baselineskip}\section{Verificaciones de resistencia}" + "\n")
    for n, (u, i, k, lc, r) in od:
        de, ca = dem_cap(k, r); d.add(chequeo(esc(n), comb(lc, i), de, ca, u))
        for p in pasos(i, k, lc, r, n == moh): d.add(p)
    d.add(fatiga(dict(fo)))
    pr = propuestas(nc)
    d.add(r"\section{Supuestos vigentes}\label{sec:sup}" + "\n" + tabla('ID & Dato & Valor & Origen & Estado', sup, '@{}lp{3.9cm}p{4cm}p{4cm}l@{}', 'Supuestos vigentes.', size='footnotesize'))
    if pr: d.add(pr)
    rc, err = d.compilar(sal, f'memoria-carro-{nc}'); print(*err, sep='\n'); return mx, mxf


PRO = json.loads((CARRO / 'datos/propuestas.json').read_text())     # prop.py


def propuestas(nc):
    """Sección «Propuestas»: chapas del nudo con uso mayor que 0.80 o control ISO a fatiga mayor que 1, con dos espesores alternativos."""
    fil, ps = [], []
    for p, a in PRO.items():
        b = a.get(nc)
        if not b or (b['6.35']['ISO'] <= 1 and max(b['6.35']['R'], b['6.35']['pico']) <= .8): continue
        ps.append(p); fil += [f"{p if k == 'R' else ''} & {n} & " + ' & '.join(fm(b[t][k], 2) for t in ('6.35', '7.94', '9.53')) for k, n in (('R', 'Resistencia, AISC 360-22'), ('F', 'Fatiga, AISC 360-22, apéndice 3'), ('pico', 'Tensión pico en servicio, AISC 360-22, ap. 3, 3.1'), ('ISO', 'Fatiga, control ISO 5049-1'))]
    if not ps: return ''
    pl = len(ps) > 1; L = ' y '.join(ps)
    return r"\needspace{18\baselineskip}\section{Propuestas}\label{sec:prop}" + '\n' + f"El diseño vigente verifica por AISC 360-22, que rige. {'Las chapas' if pl else 'La chapa'} {L} {'quedan' if pl else 'queda'} con poco margen o con el control de ISO 5049-1 por encima de 1. Se comparan dos espesores comerciales con las mismas acciones, el mismo contorno y los mismos cordones." + r" \hfill\textit{Decisión interna D-151}" + '\n' + tabla(
        'Chapa & Verificación & 6.35~mm (vigente) & 7.94~mm & 9.53~mm', fil, '@{}llccc@{}', 'Uso máximo de la chapa y sus cordones en este nudo, según el espesor.', size='small') + rf"""
\textbf{{Recomendación.}} {L} de 9.53~mm en todos los nudos donde {'van' if pl else 'va'}. Baja el control por debajo de 1 y no suma un espesor nuevo: es el mismo de la chapa G6. El contorno de corte no cambia. Con 7.94~mm también verifica, pero agrega un espesor a la compra.
"""


if __name__ == '__main__':
    RES = pickle.load(open(CARRO / 'datos/resultados.pkl', 'rb'))
    for nc in sys.argv[1:] or nodos.NC:
        a, b = generar(nc, RES); print(nc, a[0], round(a[1][0], 3), '|', b[0], round(float(b[1]['U']), 3), '| ISO', round(max(r['iso']['U'] for r in [b[1]] if r.get('iso')), 2), flush=True)
