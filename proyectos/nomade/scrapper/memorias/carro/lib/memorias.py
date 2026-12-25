"""Memorias (formato C) de los nudos soldados del carro del redler, una por nudo. Uso: python3 memorias.py NC-12 [NC-13 ...]"""
import sys, json, pickle, glob, os, shutil
from pathlib import Path
import numpy as np
import calc_nudos as C, figuras, nodos
from doc import Doc, al, paso, chequeo, estado, tabla, fm, esc, compilar_tex, _genero
B, V = C.B, C.V
CARRO = C.AQ.parent; STEP = Path(os.environ.get('CARRO_STEP', '/tmp/n24/nc')); FECHA = '24 de diciembre de 2026'
D = pickle.load(open(CARRO / 'datos/P.pkl', 'rb')); G = json.loads((CARRO / 'datos/uniones.json').read_text()); M = C.Modelo(D, G); RES = pickle.load(open(CARRO / 'datos/resultados.pkl', 'rb'))
CAR = {g['id']: g for g in G['cartelas']}; RAM = {u['id']: u for u in G['ramas']}
k_ = lambda x, d=1: fm(x / 1e3, d)
PH = r'0{,}75\cdot0{,}60'
CATF = {'garganta': ('Garganta del filete', 'F', 'caso 8.2'), 'borde_C': ('Metal base en el pie del filete transversal', 'C', 'caso 5.7'), 'borde_C2': ('Raíz del filete transversal, por la chapa', "C''", 'caso 5.7')}


class Memo(Doc):
    def compilar(self, carpeta, nombre):
        return compilar_tex(_genero(self.pre + self.port + ''.join(self.tx) + '\n\\end{document}\n'), carpeta, nombre)


def sin(s): return str(s).replace('.', ',')


def nombre(i, k):
    """Nombre legible del chequeo, por tipo de pieza (sin el número de barra)."""
    if i in CAR:
        g = CAR[i]; sec = lambda m: f"{B.PERFIL[B.SHAPE[M.D['M'][m][2]]][0]}×{B.PERFIL[B.SHAPE[M.D['M'][m][2]]][0]}"
        if ', apoyo en ' in k:
            a, m = k.split(', apoyo en '); s = next(x for x in g['apoyos'] if x['barra'] == m); j = next(n for n, x in enumerate(g['apoyos']) if x['barra'] == m) + 1
            a = {'filetes': 'filetes al tubo', 'cara del tubo': 'cara del tubo', 'pared junto al filete': 'metal base junto al filete', 'borde de la chapa': 'borde de la chapa'}[a]
            return f"Cartela {g['pieza']}, {a} (apoyo {j}, {s['B']}×{s['B']})"
        return f"Cartela {g['pieza']}, {k}"
    u = RAM[i]; return f"Tubo {u['B']}×{u['B']} contra tubo {u['Bo']}×{u['Bo']}{' (cruz)' if u['X'] else ''}, {k}"


def dem_cap(k, r):
    q = k.split(',')[0]; u = r['dcr']
    if q in ('filetes tubo-chapa', 'filetes'): return fm(r['q'], 0) + ' N/mm', fm(r['phiRn'], 0) + ' N/mm'
    if q in ('chapa junto al filete del tubo', 'pared junto al filete'): return fm(r['q'], 0) + ' N/mm', fm(r['cap'], 0) + ' N/mm'
    if 'dem' in r: return fm(r['dem'], 1) + ' kN', fm(r['cap'], 1) + ' kN'
    if q == 'cara del tubo': return k_(r['R']) + ' kN', k_(r['R'] / u if u else 0) + ' kN'
    if q == 'sección de Whitmore': return fm(abs(r['N']), 1) + ' kN', fm(r['Pc'], 1) + ' kN'
    if 'P' in r: return k_(abs(r['P'])) + ' kN', k_(r['Pc']) + ' kN'
    if 'Pd' in r: return '---', k_(r['Pc']) + ' kN'
    return '---', '---'


def U_(r, *t): return rf"U &= {' + '.join(t)} = \boxed{{{fm(r['dcr'], 2)}}}"


def pasos(i, k, lc, r):
    """Pasos del chequeo: fórmula, valores, resultado y cláusula."""
    q = k.split(', apoyo')[0]; cs = C.caso(lc); g = CAR.get(i); f0 = lambda x: fm(float(x), 0)
    if q == 'rotura del tubo en la ranura':
        return [paso('Área neta y retraso de cortante', al(rf"A_n &= A_g - 2\,t_d\,(t+2) = {f0(r['Ag'])} - \ldots = {f0(r['An'])}\mm^2", rf"U_s &= 1 - \frac{{\bar x}}{{L_{{ov}}}} = 1-\frac{{{fm(r['xb'], 1)}}}{{{fm(g['Lov'], 0)}}} = {fm(r['U'], 2)}"), 'AISC 360-22 B4.3b y t.~D3.1 caso 5'),
                paso('Rotura de la barra en la ranura', al(rf"\phi R_n &= 0{{,}}75\,F_u\,U_s A_n = {fm(r['cap'], 1)}\kN,\quad T = {fm(r['dem'], 1)}\kN", rf"U &= T/\phi R_n = \boxed{{{fm(r['dcr'], 2)}}}"), 'AISC 360-22 D2-2')]
    if q in ('filetes tubo-chapa', 'filetes'):
        h = C.cat_filete(B.PERFIL[B.SHAPE[M.D['M'][g['barra']][2]]][0]) if q == 'filetes tubo-chapa' else C.cat_filete(next(a['B'] for a in g['apoyos'] if a['barra'] == k.split('apoyo en ')[1])); p = []
        if q == 'filetes tubo-chapa': p.append(paso('Fuerza por unidad de largo', al(rf"L_w &= 4\,L_{{ov}} = {f0(r['L'])}\mm", rf"q &= \left|\frac{{\mathbf F}}{{L_w}} + \boldsymbol\omega\times\mathbf r\right|_{{\max}} = {f0(r['q'])}\ \mathrm{{N/mm}}"), 'Manual AISC 15.ª, parte 8 (método elástico)', 'Cuatro filetes, dos por cara de la cartela, con los esfuerzos del extremo de la barra.'))
        else:
            F, Mo = r['F'], r['M']; u = r.get('ufm')
            if u: p.append(paso('Fuerzas en la interfaz', al(rf"\alpha &= {fm(u['alpha'], 0)}\mm,\ \beta = {fm(u['beta'], 0)}\mm,\ e_b = e_c = \text{{semialto de cada tubo}}", rf"F_x &= {fm(F[0], 1)},\ F_y = {fm(F[1], 1)},\ F_z = {fm(F[2], 1)}\kN;\quad M_z = {fm(Mo[2], 2)}\kNm"), 'AISC Design Guide 29 §4.2 y §5.1', 'Método de fuerza uniforme: la diagonal se reparte entre los dos bordes soldados de la cartela.'))
            else: p.append(paso('Fuerzas en la interfaz', al(rf"F_x &= {fm(F[0], 1)},\ F_y = {fm(F[1], 1)},\ F_z = {fm(F[2], 1)}\kN;\quad M_z = {fm(Mo[2], 2)}\kNm"), 'Modelo estructural y CAD', 'Los dos apoyos están sobre el mismo borde recto: el borde toma toda la fuerza de la barra, trasladada a su baricentro.'))
            p.append(paso('Fuerza por unidad de largo', al(rf"L_w &= {f0(r['L'])}\mm,\quad q = \max(q_{{pico}};\,1{{,}}25\,q_{{medio}}) = {f0(r['q'])}\ \mathrm{{N/mm}}"), 'AISC Design Guide 29 §5.1', 'Filete doble, uno por cara; reparto elástico con factor de ductilidad 1,25.'))
        return p + [paso('Resistencia del filete', al(rf"\phi r_n &= 0{{,}}75\cdot0{{,}}60\,F_{{EXX}}\cdot0{{,}}707\,h = 0{{,}}75\cdot0{{,}}60\cdot480\cdot0{{,}}707\cdot{fm(h, 0)} = {f0(r['phiRn'])}\ \mathrm{{N/mm}}", rf"U &= q/\phi r_n = \boxed{{{fm(r['dcr'], 2)}}}"), 'AISC 360-22 J2.4, ec.~J2-4 y t.~J2.5', f"Cateto $h = {fm(h, 0)}$ mm. Control ISO 5049-1 t.~10: uso {fm(r['Uiso'], 2)}.")]
    if q == 'pared del tubo junto al filete':
        return [paso('Corte de la pared del tubo', al(rf"A_v &= 4\,L_{{ov}}\,t_d = 4\cdot{fm(r['Lov'], 0)}\cdot{fm(r['t'], 2)} = {f0(r['A'])}\mm^2", rf"\phi R_n &= \min(1{{,}}00\cdot0{{,}}6F_yA_v;\ 0{{,}}75\cdot0{{,}}6F_uA_v) = {fm(r['cap'], 1)}\kN,\quad U = \boxed{{{fm(r['dcr'], 2)}}}"), 'AISC 360-22 J4.2')]
    if q == 'sección de Whitmore':
        cap = rf"\phi P_n &= {fm(r['Pc'], 1)}\kN \quad\text{{({r['modo']})}}"
        return [paso('Ancho y resistencia de la sección', al(rf"b_W &= B + 2\,L_{{ov}}\tan30^\circ \Rightarrow {fm(r['bW'], 1)}\mm,\quad t = {fm(g['t'], 2)}\mm", cap), 'AISC Design Guide 29 §5.1; AISC 360-22 J4.1 y J4.4', 'Ancho recortado al borde libre más cercano.' + (' $K = 0{,}7$: un solo borde soldado.' if r['pandeo'] and len(g['apoyos']) and i.split('|')[0] in ('G6', 'G10', 'G15') else ' $K = 0{,}5$: dos bordes soldados.')),
                paso('Interacción', al(rf"U &= \frac{{N}}{{\phi P_n}} + \frac{{M_{{ip}}}}{{\phi M_{{ip}}}} + \frac{{M_{{op}}}}{{\phi M_{{op}}}} = \frac{{{fm(abs(r['N']), 1)}}}{{{fm(r['Pc'], 1)}}} + \frac{{{fm(abs(r['Mip']), 3)}}}{{{fm(r['Mci'], 2)}}} + \frac{{{fm(abs(r['Mop']), 3)}}}{{{fm(r['Mco'], 2)}}} \Rightarrow \boxed{{{fm(r['dcr'], 2)}}}"), 'AISC 360-22 cap.~H; Manual AISC 15.ª, parte 9')]
    if q == 'bloque de corte':
        return [paso('Bloque de corte', al(rf"R_n &= \min(0{{,}}6F_uA_{{nv}} + F_uA_{{nt}};\ 0{{,}}6F_yA_{{gv}} + F_uA_{{nt}}) = {fm(r['Rn'], 1)}\kN", rf"U &= {fm(r['dem'], 1)}/(0{{,}}75\cdot{fm(r['Rn'], 1)}) = \boxed{{{fm(r['dcr'], 2)}}}"), 'AISC 360-22 J4.3, ec.~J4-5', rf"$A_{{gv}} = {f0(r['Agv'])}$ y $A_{{nt}} = {f0(r['Ant'])}$ mm².")]
    if q in ('chapa junto al filete del tubo', 'pared junto al filete'):
        L = [rf"\phi r_{{chapa}} &= {PH}\,F_u\,t/2 = {f0(r['caps']['cartela'])}\ \mathrm{{N/mm}}"]
        if 'pieza que recibe' in r['caps']: L.append(rf"\phi r_{{tubo}} &= {PH}\,F_u\,t_d = {f0(r['caps']['pieza que recibe'])}\ \mathrm{{N/mm}}")
        return [paso('Metal base junto al filete', al(*L, rf"U &= {f0(r['q'])}/{f0(r['cap'])} = \boxed{{{fm(r['dcr'], 2)}}}"), 'AISC 360-22 J2.4(a), ec.~J2-2; Manual AISC 15.ª, ec.~9-2 y 9-3')]
    if q == 'borde de la chapa':
        return [paso('Borde de la cartela', al(rf"U &= \frac{{|N|}}{{\phi N_n}} + \frac{{|M|}}{{\phi M_n}} + \left(\frac{{V}}{{\phi V_n}}\right)^2 = \boxed{{{fm(r['dcr'], 2)}}}"), 'AISC 360-22 J4.1 y J4.2; Design Guide 29 §5.1', 'Con la fuerza de interfaz del chequeo de los filetes.')]
    if q == 'cara del tubo':
        m = k.split('apoyo en ')[1]; b = next(a['B'] for a in g['apoyos'] if a['barra'] == m); td = B.PERFIL['80X80X6.35' if b == 80 else '50X50X3.2'][1] * B.K_T
        if 'kp' in r: return [paso('Líneas de fluencia de la cara (chapa longitudinal)', al(rf"Q_f &= {fm(r['Qf'], 2)},\quad R_n = \frac{{F_y t_d^2}}{{1-t/B}}\left(\frac{{2N}}{{B}} + 4\sqrt{{1-t/B}}\,Q_f\right) = {k_(r['Rn'])}\kN", rf"U &= {k_(r['R'])}/{k_(r['Rn'])} = \boxed{{{fm(r['dcr'], 2)}}}"), 'AISC Design Guide 24 t.~7-2; AISC 360-22 J10.10', rf"$B = {b}$ mm, $t_d = {fm(td, 2)}$ mm. El punzonado de la pared queda cubierto por el chequeo del metal base junto al filete.")]
        if 'Be' in r and 'lim' not in r: return [paso('Ancho efectivo de la chapa transversal', al(rf"B_e &= \frac{{10}}{{B/t_d}}\,\frac{{F_y t_d}}{{F_{{yp}}t}}\,b \le b \Rightarrow {fm(r['Be'], 1)}\mm", rf"U &= {k_(r['R'])}/{k_(r['Rn'])} = \boxed{{{fm(r['dcr'], 2)}}}"), 'AISC 360-22 K1.2, ec.~K1-1')]
        return [paso('Cara del tubo con la huella de la cartela y sus dos nervios', al(rf"U &= R/\phi R_n = \boxed{{{fm(r['dcr'], 2)}}},\quad R = {k_(r['R'])}\kN"), 'AISC Design Guide 24 t.~8-2; AISC 360-22 J10.10', rf"Huella rectangular de {fm(C.NERV_G10, 0)} mm a lo ancho del tubo.")]
    if q == 'filete perimetral':
        return [paso('Largo efectivo y módulos del cordón', al(rf"l_e &= \frac{{2H_b}}{{\sin\theta}} + 2B_e = {f0(r['le'])}\mm,\quad S_{{ip}} = {f0(r['Sip'])}\mm^3,\quad S_{{op}} = {f0(r['Sop'])}\mm^3", rf"\phi P_n &= {k_(r['Pc'])}\kN,\ \phi M_{{ip}} = {fm(r['Mci'] / 1e6, 2)}\kNm,\ \phi M_{{op}} = {fm(r['Mco'] / 1e6, 2)}\kNm"), 'AISC 360-22 K5, ec.~K5-5 a K5-7', rf"$\theta = {fm(r['th'], 0)}^\circ$; garganta $t_w = {fm(r['tw'], 2)}$ mm (cateto {fm(r['tw'] / .707, 0)} mm)."),
                paso('Interacción', al(rf"U &= \frac{{{k_(abs(r['P']))}}}{{{k_(r['Pc'])}}} + \frac{{{fm(abs(r['Mip']) / 1e6, 2)}}}{{{fm(r['Mci'] / 1e6, 2)}}} + \frac{{{fm(abs(r['Mop']) / 1e6, 2)}}}{{{fm(r['Mco'] / 1e6, 2)}}} = \boxed{{{fm(r['dcr'], 2)}}}"), 'AISC 360-22 K5-1 a K5-3')]
    return [paso('Cara y paredes laterales del tubo pasante', al(rf"\beta &= {fm(r['beta'], 2)},\quad Q_f = {fm(r['Qf'], 2)},\quad \phi P_n = {k_(r['Pc'])}\kN,\ \phi M_{{ip}} = {fm(r['Mci'] / 1e6, 2)}\kNm,\ \phi M_{{op}} = {fm(r['Mco'] / 1e6, 2)}\kNm", rf"U &= \boxed{{{fm(r['dcr'], 2)}}}"), 'AISC 360-22 K4.2, J10.2, J10.3 y J10.10; Design Guide 24 t.~8-2 y 9-2', 'Interacción de axil y momentos del extremo de la barra.')]


def fila_fat(i, k):
    if k.startswith('whitmore'): return f"Cartela {CAR[i]['pieza']}, sección de Whitmore en la punta del tubo", 'E', 'caso 4.1'
    n, c, s = CATF[k.split('.')[1]]
    if i in RAM: u = RAM[i]; return f"Tubo {u['B']}×{u['B']} contra {u['Bo']}×{u['Bo']}, garganta del filete", c, s
    p = 'filetes tubo-cartela' if k.startswith('filetes') else 'filetes de la cartela al tubo'
    return f"Cartela {CAR[i]['pieza']}, {p}: {n.lower()}", c, s


def generar(nc, extra=None):
    rev, fecha = ('1', '25 de diciembre de 2026') if nc in ('NC-12', 'NC-14', 'NC-17') else ('0', FECHA)
    nd, tit, secs = nodos.NC[nc]; ids = [i for i in RES['dem'] if i.split('|')[1] in nd]
    grp = {}
    for (i, k), (u, comb, lc, r) in RES['R'].items():
        if i in ids:
            n = nombre(i, k)
            if u > grp.get(n, (-1,))[0]: grp[n] = (u, i, k, comb, lc, r)
    od = sorted(((n, g) for n, g in grp.items() if g[0] > .005), key=lambda z: -z[1][0]); fat = {}
    for (i, k), r in RES['F'].items():
        if i in ids:
            n, c, s = fila_fat(i, k)
            if r['U'] > fat.get(n, (dict(U=-1),))[0]['U']: fat[n] = (r, i, k, c, s)
    fo = sorted(fat.items(), key=lambda z: -z[1][0]['U']); ex = extra() if extra else dict(res=[], ver='', fat=[], sup=[], datos='', port='')
    sal = CARRO / 'salida' / nc; sal.mkdir(parents=True, exist_ok=True); d = Memo(f'Nudo {nc}: {tit[0].lower() + tit[1:]}', 'Carro del redler, Scrapper (Nómade)', f'Carro del redler, nudo {nc}', rev=rev, fecha=fecha)
    todo = [(n, g[0]) for n, g in od] + ex['res']; mx = max(todo, key=lambda z: z[1]); mf = [(n, float(v[0]['U'])) for n, v in fo] + ex['fat']; mxf = max(mf, key=lambda z: z[1])
    sup = [r'S-CR20 & Cateto de los filetes: 3~mm en tubo de 50×50×3,2 y 5~mm en tubo de 80×80×6,35 & 3 y 5 mm & Decisión interna; el CAD no trae la soldadura & a verificar'] + ex['sup']
    if nc == 'NC-14': sup[0] = sup[0].replace('6,35 & 3 y 5 mm', '6,35 y en la placa EN1 & 3 y 5 mm')
    d.portada([(f'Resistencia (AISC 360-22): {mx[0]}', mx[1], True), (f'Fatiga (AISC 360-22, apéndice 3): {mxf[0]}', mxf[1], False)], 'AISC 360-22 y Design Guides 24 y 29 (rigen); ISO 5049-1:1994 (cargas y control)', 'RISA-3D V15, variante pistones', 'STEP del carro V8, 24 dic 2026', 'memorias/carro/lib/calc\\_nudos.py'.replace('\\', ''), 'catetos de los filetes' + (ex['port'] and '; ' + ex['port']))
    if nc == 'NC-14': shutil.copy(CARRO / 'lib/pivote-hoy-propuesta.png', sal)
    figuras.vista(glob.glob(str(STEP / f'{nc}*'))[0], sal / 'vista.png')
    d.add(r"\section{Objeto y alcance}" + f"\nSe verifican a resistencia y a fatiga las piezas y los cordones del nudo {nc} del carro del redler ({tit[0].lower() + tit[1:]}), con todas las combinaciones del modelo estructural.\n" + r"""
\begin{figure}[H]\centering\includegraphics[width=0.98\linewidth]{vista.png}\caption{Nudo """ + nc + r""" según el CAD, visto desde dos lados. Tubos en gris, chapas en verde.}\end{figure}
Nudos equivalentes del modelo estructural: """ + ', '.join(nd) + r""". Cada resultado es el del nudo más exigido.
\begin{table}[H]\centering\small\caption{Control de revisiones.}\begin{tabular}{@{}llp{9cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 24 dic 2026 & Emisión.\\""" + (r"1 & 25 dic 2026 & Verificación del CAD vigente, con las propuestas al final.\\" if rev == '1' else '') + r"""\bottomrule\end{tabular}\end{table}
""")
    d.add(r"\section{Normas y criterios de cálculo}" + "\n" + tabla('Norma & Cláusulas & Uso', ['ANSI/AISC 360-22 & D2, ' + ('D5, F11.1, J3, J7, ' if nc in ('NC-14', 'NC-17') else '') + 'J2.4, J4, J10, K1, K4.2, K5 y apéndice 3 & Rige: resistencias (LRFD) y fatiga', 'AISC Design Guide 29 & §4.2, §5.1 & Fuerzas de interfaz y Whitmore en las cartelas', 'AISC Design Guide 24 & t.~7-2, 8-2, 9-2 & Líneas de fluencia de las paredes de tubos', 'ISO 5049-1:1994 & casos I, II y III; t.~10, §7 & Combinaciones con su coeficiente $\\nu$ y control', 'IRAM-IAS U 500-2592 / U 500-42 & t.~1 & Tubos TE-20; chapas F-24'], '@{}p{4cm}p{5cm}p{6cm}@{}', 'Normas aplicadas.') + r"""
\begin{enumerate}[nosep]
\item Esfuerzos de extremo de barra tal como salen del modelo, combinación por combinación, sin envolventes. Ya incluyen $\nu$ (caso I 1,5; II 1,33; III 1,2).
\item Diagonales y cruces ranurados en cartelas: axil y corte, sin momentos de extremo. \hfill\textit{Decisión interna D-107}
\item Tubos con espesor de cálculo $t_d = 0{,}93\,t$. \hfill\textit{Norma, AISC 360-22 B4.2}
\item Fatiga: cada chapa y cada cordón con su categoría y su tensión; rango entre todos los estados del caso I divididos por 1,5. Todos los estados son con el carro quieto: $n = 1{,}2\cdot10^6$ ciclos. \hfill\textit{Decisiones internas D-122 a D-125}
\end{enumerate}
""")
    cs = sorted({CAR[i]['pieza'] for i in ids if i in CAR}, key=lambda s: int(s[1:])); d.add(r"\section{Datos de entrada}" + "\n" + tabla('Pieza & Material & $F_y$ [MPa] & $F_u$ [MPa] & Origen', ['Tubos 80×80×6,35 y 50×50×3,2 & TE-20 & 220 & 310 & Decisión interna D-119', 'Cartelas y chapas & F-24 & 235 & 360 & Decisión interna D-94', 'Metal de aporte & E70 & --- & 480 & Decisión interna D-94'], '@{}lcccl@{}', 'Materiales.'))
    if cs:
        rep = {c: next(CAR[i] for i in ids if i in CAR and CAR[i]['pieza'] == c) for c in cs}; F = ''
        for c, g in rep.items():
            b = M.barras[(g['barra'], g['nodo'])]; figuras.cartela(dict(g, Bt=B.PERFIL[B.SHAPE[b['set']]][0], dir=b['dir'].tolist()), sal / f'{c}.pdf')
            F += rf"\begin{{minipage}}[b]{{0.31\linewidth}}\centering\includegraphics[width=\linewidth,height=4.6cm,keepaspectratio]{{{c}.pdf}}\\{{\small {c}, PL {fm(g['t'], 2)}}}\end{{minipage}}\hfill" + '\n'
        d.add(tabla('Cartela & $t$ [mm] & Barra que recibe & Solape $L_{ov}$ [mm] & Bordes soldados [mm]', [f"{c} & {fm(g['t'], 2)} & {g['barra']}, {B.PERFIL[B.SHAPE[M.D['M'][g['barra']][2]]][0]}×{B.PERFIL[B.SHAPE[M.D['M'][g['barra']][2]]][0]} & {fm(g['Lov'], 0)} & " + ' + '.join(f"{fm(a['L'], 0)} (tubo {a['B']}×{a['B']})" for a in g['apoyos']) for c, g in rep.items()], '@{}lcccl@{}', 'Cartelas del nudo, medidas en el CAD.') + r"\begin{figure}[H]\centering " + F + r"\caption{Cartelas en su plano (CAD). En rojo, los bordes soldados con su largo en mm y la barra de apoyo; en gris, el tubo ranurado.}\end{figure}" + '\n')
    d.add(ex['datos']); d.add(r"\section{Nomenclatura}" + "\n" + tabla('Símbolo & Unidad & Significado & Origen', [r'$N$, $M_{ip}$, $M_{op}$ & kN, kN·m & Axil y momentos en el plano y fuera del plano & Modelo estructural', r'$t_d$, $B$ & mm & Espesor de cálculo y lado del tubo & AISC 360-22 B4.2; CAD', r'$L_{ov}$, $b_W$ & mm & Solape del tubo; ancho de Whitmore & CAD; DG 29 §5.1', r'$h$, $q$ & mm, N/mm & Cateto del filete; fuerza por unidad de largo & Supuesto S-CR20; cálculo', r'$Q_f$, $\beta$ & --- & Factor por tensión del cordón; relación de anchos & AISC 360-22 K1.3', r'$\Delta\sigma$, $F_{SR}$ & MPa & Rango de tensión de servicio y rango admisible & Cálculo; AISC 360-22 ap.~3', r'$U$, DCR & --- & Relación demanda/capacidad & Cálculo'], '@{}p{3cm}p{2cm}p{6.4cm}p{3.8cm}@{}', 'Nomenclatura.'))
    b1 = [f"{esc(n) if n != mx[0] else chr(92) + 'textbf{' + esc(n) + '}'} & {' & '.join(dem_cap(g[2], g[5]))} & {fm(g[0], 2)} & {estado(g[0])}" for n, g in od] + [f"{esc(n) if n != mx[0] else chr(92) + 'textbf{' + esc(n) + '}'} & --- & --- & {fm(u, 2)} & {estado(u)}" for n, u in ex['res']]
    d.add(r"\section{Resumen de verificaciones}" + "\n" + tabla('Verificación & Demanda & Capacidad & DCR & Estado', b1, '@{}p{8.4cm}rrcc@{}', 'Resistencia. Una fila por tipo de pieza y modo de falla.', size='footnotesize') +
          tabla(r'Detalle & Cat. & $\Delta\sigma$ [MPa] & $F_{SR}$ [MPa] & DCR & Estado', [f"{esc(n)} & {v[3].replace(chr(39), chr(39))} & {fm(v[0]['dS'], 1)} & {fm(v[0]['FSR'], 0)} & {fm(v[0]['U'], 2)} & {estado(v[0]['U'])}" for n, v in fo] + [f"{esc(n)} & --- & --- & --- & {fm(u, 2)} & {estado(u)}" for n, u in ex['fat']], '@{}p{8.2cm}crrcc@{}', 'Fatiga.', size='footnotesize'))
    d.add(ex.get('nota', ''))
    fd = []
    for i in ids:
        for j, t in (('Nmax', '$N$ máx.'), ('Nmin', '$N$ mín.')):
            cb, v = RES['dem'][i][j]; fd.append(f"{i.split('|')[-1] if i in CAR else i.split('|')[0]} & {i.split('|')[1]} & {CAR[i]['pieza'] if i in CAR else 'a tubo'} & {t} & {cb} & " + ' & '.join(fm(x, 2) for x in v))
    d.add(r"\section{Demanda}" + "\nEsfuerzos del extremo de cada barra que se une en el nudo, en las combinaciones de axil extremo ($N>0$ compresión). Cada verificación recorre todas las combinaciones y usa los seis esfuerzos de la que gobierna.\n" + tabla(r'Barra & Nudo & Unión & Caso & Comb. & $N$ & $V_y$ & $V_z$ & $T$ & $M_y$ & $M_z$', fd, '@{}lllllrrrrrr@{}', 'Esfuerzos de extremo, con $\\nu$ [kN, kN·m]. Origen: Modelo estructural.', size='scriptsize'))
    d.add(r"\section{Verificaciones de resistencia}" + "\n")
    for n, (u, i, k, cb, lc, r) in od:
        d.add(chequeo(esc(n), f"{cb}, {i.split('|')[-1] if i in CAR else i.split('|')[0]}, {i.split('|')[1]}", *dem_cap(k, r), u))
        for p in pasos(i, k, lc, r): d.add(p)
    d.add(ex['ver']); d.add(r"\section{Verificación a fatiga}" + "\n" + r"""El rango admisible sale del apéndice 3 de AISC 360-22 con $n = 1{,}2\cdot10^6$ ciclos.""" + al(r"F_{SR} &= 6900\left(\frac{C_f}{n}\right)^{1/3} \ge F_{TH}\quad\text{(categorías C y E)}", r"F_{SR} &= 690\left(\frac{1{,}5}{n}\right)^{0{,}167} \ge 55\MPa\quad\text{(categoría F)}", r"F_{SR}(C'') &= 6900\,R_{FIL}\left(\frac{4{,}4}{n}\right)^{1/3},\qquad R_{FIL} = \frac{0{,}103+1{,}24\,h/t}{t^{0{,}167}} \le 1"))
    for n, (r, i, k, c, s) in fo:
        if r['U'] < .05 and (n, r['U']) != (fo[0][0], fo[0][1][0]['U']): continue
        iso = f" Control ISO 5049-1 §7: uso {fm(r['iso']['U'], 2)}." if 'iso' in r else ''; pk = f" Tensión máxima de servicio: {fm(r['pico'], 2)} de $0{{,}}66F_y$." if r.get('pico') else ''
        d.add(chequeo(esc(n), f"{i.split('|')[-1] if i in CAR else i.split('|')[0]}, {i.split('|')[1]}", fm(r['dS'], 1) + ' MPa', fm(r['FSR'], 0) + ' MPa', r['U']) + paso('Rango y admisible', al(rf"\Delta\sigma &= {fm(r['smax'], 1)} - ({fm(r['smin'], 1)}) \Rightarrow {fm(r['dS'], 1)}\MPa,\quad U = \Delta\sigma/F_{{SR}} = \boxed{{{fm(r['U'], 2)}}}"), f'AISC 360-22 t.~A-3.1, {s}', f"Categoría {c}. Estados extremos: combinaciones {C.LC[r['hi']['lc']].strip(chr(32) + chr(34))} y {C.LC[r['lo']['lc']].strip(chr(32) + chr(34))}." + pk + iso))
    d.add(ex.get('verfat', ''))
    if any(v[0]['U'] < .05 for v in dict(fo).values()): d.add(r"\par Los detalles con uso menor que 0,05 están en el resumen y no se desarrollan." + '\n')
    d.add(r"\section{Supuestos vigentes}\label{sec:sup}" + "\n" + tabla('ID & Dato & Valor & Origen & Estado', sup, '@{}lp{5cm}p{3cm}p{4cm}l@{}', 'Supuestos vigentes.', size='footnotesize'))
    d.add(ex.get('prop', ''))
    return d.compilar(sal, f'memoria-carro-{nc}'), mx, mxf


if __name__ == '__main__':
    import extras
    for nc in sys.argv[1:] or [n for n in nodos.NC if n not in ('NC-05', 'NC-08')]: print(nc, generar(nc, extras.EX.get(nc)), flush=True)
