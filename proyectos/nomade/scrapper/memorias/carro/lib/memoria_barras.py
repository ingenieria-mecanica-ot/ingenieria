"""Memoria (formato C) de las barras del carro del redler: resistencia y fatiga, RISA V20. Uso: python3 memoria_barras.py"""
import sys, pickle, collections, importlib.util
import numpy as np
import memoria_nc as N, barras as BA, fatiga as F, fatiga_carro as FC
import memfatiga as MF
from memoria_nc import C, B, M, D, al, paso, chequeo, estado, tabla, fm, esc, E, ROJO, AZUL, NEGRO, mohr, principales, Memo
sp = importlib.util.spec_from_file_location('dibujos_barras', C.PU / 'barras/dibujos.py'); DB = importlib.util.module_from_spec(sp); sp.loader.exec_module(DB)
PB, PHI = BA.PB, .9
NOM = {'2_Columna 50X50 Redler': 'Columnas 50×50', '2_Refuerzo 50x50 Redler': 'Refuerzos 50×50', '2_Columna 80x80 Redler': 'Columnas 80×80', '2_Refuerzo 80x80 Redler': 'Refuerzos 80×80'}
pf = lambda sh: '×'.join(sh.split('X')); FY = 220


def cuerpo_libre(r):
    """Acciones que recibe la barra en sus extremos y nudos intermedios: ([(x, nombre, N, Vy, Vz, T, My, Mz)], peso propio por mm). Suma cero."""
    f, L = np.array(r['f5']), r['Lb']; J = BA.nudos_en(D, r['barra']); s, w = BA.tramos(f, L, J); i, j = D['M'][r['barra']][:2]
    o = [(0.0, i, *f[0])] + [(x, n, *(q - p)) for (x, n), (p, q) in zip(J, s)] + [(L, j, *-f[4])]; A = np.array([q[2:] for q in o]); X = np.array([q[0] for q in o])
    assert abs(A[:, :4].sum(0) + w[:4] * L).max() < .03, A.sum(0)
    for m, (v, g) in BA.DV.items(): assert abs(A[:, m].sum() + g * ((L - X) @ A[:, v] + w[v] * L * L / 2) / 1e3) < .03, (m, A[:, m].sum())
    return o, w


def esfuerzos(r):
    """N, My y Mz a lo largo de la barra: cinco secciones del modelo y las dos caras de cada nudo intermedio."""
    X, _, f = BA.secciones(D, r['barra'], D['LC'].index(r['lc'])); q = sorted(range(len(X)), key=lambda i: (X[i], i)); cc = [(s, u, [(X[0], 0)] + [(X[i], float(f[i, k])) for i in q] + [(X[4], 0)]) for s, u, k in (('N', 'kN', 0), ('M_y', 'kN·m', 4), ('M_z', 'kN·m', 5)) if abs(f[:, k]).max() > .005]
    return DB.diagramas(cc, 5.4, 'esfuerzos ' + r['barra'], [(r['x'], 'verif.')], todos=False)


def dcl(r, o, w, m):
    """Barra aislada, en el plano de My (m = 4) o de Mz (m = 5): fuerza transversal y momento en cada nudo, y peso propio."""
    v, L = {5: 1, 4: 2}[m], r['Lb']; e = E(14, -.12 * L, 1.12 * L, 'cuerpo libre barra'); u = 1 / e.k; h = .13 * u; e.rec(0, -h, L, h, f='fill=black!8'); g5 = 1 if m == 5 else -1
    for i, (x, n, *q) in enumerate(o):
        F, Mo = q[v], g5 * q[m]; d = -1 if i in (0, len(o) - 2) and i < len(o) - 1 else 1
        if i == 1 and len(o) > 3: d = 1
        a, b = (x, -1.0 * u), (x, -h - .04 * u)
        if abs(F) >= .05: e.fle(*((a, b) if F > 0 else (b, a))).tex(x + d * .08 * u, -.75 * u, f'${abs(F):.1f}$', 'east' if d < 0 else 'west', ROJO)
        if abs(Mo) >= .05: e.mom(x, 0, .3 * u, *((40, 140) if Mo > 0 else (140, 40))).tex(x + d * .06 * u, .42 * u, f'${abs(Mo):.2f}$', 'south ' + ('east' if d < 0 else 'west'), ROJO)
    X = [q[0] for q in o]
    for a, b in zip(X, X[1:]): e.cota((a, -h), (b, -h), f'{b - a:.0f}', -1.35)
    return '% esq:dcl\n' + e.out()


def generar():
    CAP = {sh: PB.capacidades(sh) for sh in ('80X80X6.35', '50X50X4.75')}; BA.CAP = CAP; cap = pickle.load(open(BA.RUTA, 'rb')); X = dict(D, M={m: x for m, x in D['M'].items() if x[0] in D['N'] and x[1] in D['N']}); R = BA.calcular(X, cap)
    for m, x in R.items(): x.update(barra=m, Lb=x['L'], f5=D['S'][m][D['LC'].index(x['lc'])].tolist(), sh=BA.SETS[x['set']], caso=C.caso(x['lc']))
    od = sorted(R.values(), key=lambda x: -x['U']); g = collections.OrderedDict()
    for x in od: g.setdefault(x['set'], x)
    G = od[0]; fb = FC.barras(M); peor = {}
    for (m, n), r in fb.items():
        if m in R: FC.sumar(peor, m, dict(r, nudo=n))
    fs = {}; fg = {}
    for m, r in sorted(peor.items(), key=lambda z: -z[1]['U']): fs.setdefault(R[m]['set'], (m, r)); FC.sumar(fg, R[m]['set'], r)
    fs = {s: (m, fg[s]) for s, (m, _) in fs.items()}
    f0 = next(iter(sorted(fs.values(), key=lambda z: -z[1]['U']))); cnt = collections.Counter(x['set'] for x in od)
    # control ISO §5.3, misma combinación y sección que cada barra, y barrido completo
    iso = {}
    for m, x in R.items():
        s = B.SEC[x['sh']]; J = BA.nudos_en(D, m)
        for k, lc in enumerate(D['LC']):
            if not C.caso(lc): continue
            for f in BA.secciones(D, m, k, J)[2]:
                sg = abs(f[0]) * 1e3 / s['A'] + abs(f[4]) * 1e6 / s['Sy'] + abs(f[5]) * 1e6 / s['Sz']; ta = max(abs(f[1]), abs(f[2])) * 1e3 / s['Avy'] + abs(f[3]) * 1e6 / s['Wt']; u = float((sg ** 2 + 3 * ta ** 2) ** .5 / FY)
                if u > iso.get(x['set'], dict(U=-1))['U']: iso[x['set']] = dict(U=u, sig=float(sg), tau=float(ta), f=f.tolist(), barra=m, lc=lc)
    lcn = lambda l: f"{esc(C.LC[l].strip(' \"'))} (LC~{l})"
    d = Memo('Barras de la estructura', 'Carro del redler, Scrapper (Nómade)', 'Carro del redler, barras', rev='1', fecha=N.FECHA); d.contenido = 'pieza, fatiga'
    d.portada([(f"Resistencia (AISC 360-22): barra {G['barra']}", G['U'], G['U'] >= f0[1]['U']), (f"Fatiga (AISC 360-22, apéndice 3): barra {f0[0]}", f0[1]['U'], G['U'] < f0[1]['U']), ('Control ISO 5049-1 §5.3', max(i['U'] for i in iso.values()), False)],
              'AISC 360-22 (rige); ISO 5049-1:1994 (cargas y control)', 'RISA-3D V20, carro con cilindros', 'Modelo estructural V20', 'memorias/carro/lib/memoria_barras.py', 'radios de los tubos; análisis directo del modelo')
    d.add(r"\section{Objeto, alcance y revisiones}" + f"\nSe verifican a resistencia y a fatiga las {len(R)} barras de tubo del carro del redler, con los esfuerzos del modelo estructural.\n" + r"""\begin{itemize}[nosep]
\item \textbf{Combinaciones:} las de los casos I, II y III. Las de vuelco no son de resistencia.
\item \textbf{Fuera del alcance:} las cartelas, cordones y bridas, que tienen una memoria por nudo; la viga de la testera, el carril y el redler. La placa EN1 del pivote cruza el larguero (M14 y M16) por una ranura; la sección neta en esa ranura se verifica en la memoria AR3, y acá va la barra completa con su sección bruta.
\end{itemize}
\begin{table}[H]\centering\small\caption{Control de revisiones.}\begin{tabular}{@{}llp{9cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 24 dic 2026 & Emisión.\\1 & 30 dic 2026 & Verificación con el modelo estructural V20 y tubos 50×50 de 4.75~mm.\\\bottomrule\end{tabular}\end{table}
""")
    d.add(r"\section{Normas y criterios de cálculo}" + "\n" + tabla('Norma & Cláusulas & Uso', ['ANSI/AISC 360-22 & B4.1, B4.2, D2, E3, F7.1, G4, H1.1, H3 y apéndice 3 & Rige: resistencia (LRFD) y fatiga', 'ISO 5049-1:1994 & §5.3, t.~5 y §7 & Cargas, coeficientes $\\nu$ y control', 'IRAM-IAS U 500-2592 & t.~1 & Tubos TE-20'], '@{}p{4.2cm}p{5cm}p{5.8cm}@{}', 'Normas aplicadas.') + r"""
\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo llevan el coeficiente $\nu$ de la ISO (caso I 1.5; II 1.33; III 1.2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$. \hfill\textit{Decisión interna D-97}
\item Cada chequeo usa los esfuerzos de una sola combinación y una sola sección de la barra. \hfill\textit{Decisión interna D-68}
\item El espesor de cálculo del tubo es $0.93\,t$; el modelo ya lo trae cargado y no se corrige otra vez. \hfill\textit{Norma AISC 360-22 B4.2}
\item Largo de pandeo: el que usa el modelo para cada barra, nunca menor que el largo entre nudos. \hfill\textit{Norma AISC 360-22 C3}
\item El modelo usa el Método de Análisis Directo (rigidez reducida). \hfill\textit{Supuesto S-U08}
\end{enumerate}
""")
    L = [f"\\draw[{'verde,line width=1.3pt' if x['sh'].startswith('80') else 'black!70,line width=0.6pt'}] " + '--'.join(f"({(D['N'][n][1] * .94 - D['N'][n][0] * .5) / 1e3:.3f},{(D['N'][n][2] + D['N'][n][0] * .28 + D['N'][n][1] * .1) / 1e3:.3f})" for n in x['nodos']) + ';' for x in od]
    a, b = (np.array([(D['N'][n][1] * .94 - D['N'][n][0] * .5) / 1e3, (D['N'][n][2] + D['N'][n][0] * .28 + D['N'][n][1] * .1) / 1e3]) for n in G['nodos'])
    d.add(r"\section{Datos de entrada}" + "\n" + r"\begin{figure}[H]\centering\begin{tikzpicture}[x=2.1cm,y=2.1cm]" + '\n' + r'\definecolor{verde}{HTML}{2F6B4F}' + '\n'.join(L) + rf"\draw[{ROJO},line width=2pt] ({a[0]:.3f},{a[1]:.3f})--({b[0]:.3f},{b[1]:.3f});" + '\n' + r"\end{tikzpicture}\caption{Barras del modelo estructural. Verde: tubos 80×80×6.35; gris: tubos 50×50×4.75; rojo: barra " + G['barra'] + r", la más exigida.}\end{figure}" + "\n"
          + tabla('Tubo & $t$ & $t_d$ & $A$ & $r$ & $Z$ & $C$ & $h/t_d$ & Barras', [f"{pf(k)} & {fm(c['tn'], 2)} & {fm(c['t'], 2)} & {fm(c['A'], 0)} & {fm(c['r'], 1)} & {fm(c['Z'] / 1e3, 1)} & {fm(c['C'] / 1e3, 1)} & {fm(c['ht'], 1)} & {sum(x['sh'] == k for x in od)}" for k, c in CAP.items()], '@{}lrrrrrrrr@{}', 'Secciones de cálculo (mm, mm², cm³), con radio exterior $2\\,t_d$ e interior $t_d$ (Supuesto S-046).')
          + "\nTubos con costura TE-20: $F_y = 220$ y $F_u = 310$~MPa. \\hfill\\textit{Decisión interna D-119}\n")
    d.add(r"\section{Nomenclatura}" + "\n" + tabla('Símbolo & Unidad & Significado & Origen', ['$N$, $P_r$ & kN & Axil, compresión positiva & Modelo estructural', '$V_y$, $V_z$, $T$ & kN, kN·m & Cortes y torsor & Modelo estructural', '$M_y$, $M_z$ & kN·m & Momentos flectores & Modelo estructural', '$t$, $t_d$ & mm & Espesor nominal y de cálculo & AISC B4.2', '$A$, $r$, $Z$, $C$ & mm², mm, mm³ & Área, radio de giro, módulo plástico y constante de torsión & Cálculo', '$S$, $W_t$ & mm³ & Módulos elástico y de torsión & Cálculo', '$L_c$ & mm & Largo de pandeo & Modelo estructural', '$F_e$, $F_n$ & MPa & Tensión de pandeo elástico y nominal & AISC E3', '$P_c$, $M_c$, $V_c$, $T_c$ & kN, kN·m & Resistencias de diseño $\\phi R_n$ & AISC D2, E3, F7, G4, H3', '$\\sigma_{cp}$ & MPa & Tensión de comparación & ISO 5049-1 §5.3', '$\\nu$ & --- & Coeficiente de la combinación & ISO 5049-1 t.~5', '$U$, DCR & --- & Relación demanda/capacidad & Cálculo', '$n$ & --- & Factor de seguridad global, $\\nu/(\\phi\\,U)$ & Decisión interna D-66'], '@{}p{2.8cm}p{2.4cm}p{6cm}p{3.8cm}@{}', 'Nomenclatura.', size='footnotesize'))
    d.add(r"\section{Resumen de verificaciones}" + "\n" + tabla('Grupo del modelo & Perfil & Barras & Gobierna & DCR & Fatiga & ISO & $n$ & Estado', [f"{'\\textbf{' + NOM[s] + '}' if x is G else NOM[s]} & {pf(x['sh'])} & {cnt[s]} & {x['barra']} & {fm(x['U'], 2)} & {fm(fs[s][1]['U'], 2)} & {fm(iso[s]['U'], 2)} & {fm(B.NU[x['caso']] / (PHI * x['U']), 2)} & {estado(max(x['U'], fs[s][1]['U']))}" for s, x in g.items()], '@{}lllrccccc@{}', 'Barra más exigida de cada grupo. DCR: resistencia; Fatiga: AISC, apéndice 3; ISO: control §5.3.', size='footnotesize'))
    o, w = cuerpo_libre(G)
    d.add(r"\section{Demanda}" + "\nEsfuerzos $\\times\\nu$ de la combinación que gobierna cada grupo, en la sección más exigida: las cinco que informa el modelo por barra y las dos caras de cada nudo intermedio, que salen de aquellas por equilibrio.\n" + tabla('Barra & Combinación & Sección & $N$ & $V_y$ & $V_z$ & $T$ & $M_y$ & $M_z$', [f"{x['barra']} & {lcn(x['lc'])} & {x['est']} & " + ' & '.join(fm(v + 0., 2) for v in x['f']) for x in g.values()], '@{}lllrrrrrr@{}', 'Esfuerzos de cálculo (kN y kN·m; compresión positiva).', size='footnotesize')
          + rf"\needspace{{20\baselineskip}}\subsection{{Cuerpo libre de la barra más exigida}}" + f"\nBarra {G['barra']}, {lcn(G['lc'])}. La acción de cada nudo es el salto de los esfuerzos entre las secciones que informa el modelo.\n"
          + tabla('Nudo & $x$ [mm] & Axil & $F_y$ & $F_z$ & $T$ & $M_y$ & $M_z$', [f"{q[1]} & {fm(q[0], 0)} & " + ' & '.join(fm(v + 0., 2) for v in q[2:]) for q in o] + [r"\midrule Peso propio & --- & " + ' & '.join(fm(v * G['Lb'] + 0., 2) for v in w[:3]) + r" & --- & --- & ---", 'Suma & & ' + ' & '.join(fm(abs(sum(q[2 + j] for q in o) + w[j] * G['Lb']) + 0., 2) for j in range(4)) + ' & &'], '@{}lrrrrrrr@{}', 'Acciones sobre la barra (kN y kN·m, $\\times\\nu$). La suma de fuerzas y de torsores es cero; los momentos cierran con el brazo de cada fuerza.', size='footnotesize')
          + r"\begin{figure}[H]\centering " + dcl(G, o, w, 4) + r"\\[2mm]" + dcl(G, o, w, 5) + r"\caption{Cuerpo libre de la barra, en kN y kN·m. Arriba, plano de $M_y$; abajo, plano de $M_z$. Cotas en mm.}\end{figure}" + "\n")
    c = CAP['80X80X6.35']; NUM = {s: i + 1 for i, s in enumerate(g)}
    d.add(r"\section{Resistencia de las secciones tubulares}" + "\n" + paso('Clasificación', al(rf"\frac{{h}}{{t_d}} &\le {fm(max(x['ht'] for x in CAP.values()), 1)} < 1.12\sqrt{{E/F_y}} = {fm(c['lim_f'], 1)}"), 'AISC 360-22 t.~B4.1a y B4.1b', 'Las dos secciones son compactas: no hay pandeo local.')
          + paso('Tracción y flexión', al(r"P_c &= 0.90\,F_y\,A,\qquad M_c = 0.90\,F_y\,Z"), 'AISC 360-22 D2-1 y F7-1', 'Fluencia de toda la sección y momento plástico.') + paso('Corte y torsión', al(r"V_c &= 0.90\cdot0.6\,F_y\,(2\,h\,t_d),\qquad T_c = 0.90\cdot0.6\,F_y\,C", r"C &= 2(B-t_d)^2t_d-4.5(4-\pi)\,t_d^3"), 'AISC 360-22 G4-1 y H3-1, H3-3', 'Dos paredes paralelas al corte; sección cerrada en torsión.')
          + tabla('Tubo & $P_c$ tracción & $M_c$ & $V_c$ & $T_c$', [f"{pf(k)} & {fm(c['Pnt'], 1)} & {fm(c['Mn'], 2)} & {fm(c['Vn'], 1)} & {fm(c['Tn'], 2)}" for k, c in CAP.items()], '@{}lrrrr@{}', 'Resistencias de diseño (kN y kN·m).'))
    com = [x for x in g.values() if x['f'][0] > 0]
    d.add(r"\begin{figure}[H]\centering\begin{minipage}{.48\linewidth}\centering " + DB.pandeo(lambda v: float(PB.Fn(v)), [(NUM[x['set']], max(x['K'], 1) * x['lr'], x['f'][0] * 1e3 / PHI / CAP[x['sh']]['A']) for x in com]) + r"\end{minipage}\hfill\begin{minipage}{.48\linewidth}\centering " + DB.interaccion([(NUM[s], x['m'], x['p']) for s, x in g.items()]) + r"\end{minipage}\caption{Izquierda: pandeo de las barras comprimidas (E3). Derecha: interacción de axil y flexión (H1.1). Puntos: " + '; '.join(f"{NUM[s]}, {NOM[s].lower()}" for s in g) + r".}\end{figure}" + "\n")
    d.add(r"\needspace{30\baselineskip}\section{Verificaciones de resistencia}" + "\n")
    for s, x in g.items():
        f = x['f']; c = CAP[x['sh']]; Nx, _, _, T, My, Mz = f; assert x['kt'] <= .2, x['barra']; H = x['p'] >= .2; lr = max(x['K'], 1) * x['lr']
        d.add(r'\needspace{17\baselineskip}' + chequeo(f"{NOM[s]}: barra {x['barra']}", f"{lcn(x['lc'])}, $\\nu = {fm(B.NU[x['caso']], 2)}$, {x['est']}", f"$N$ = {fm(abs(Nx), 1)} kN", f"$P_c$ = {fm(x['Pc'], 1)} kN", x['U']) + paso('Esfuerzos en la barra', al(rf"N &= {fm(Nx, 1)}\kN,\quad T = {fm(T, 2)}\kNm", rf"M_y &= {fm(My, 2)}\kNm,\quad M_z = {fm(Mz, 2)}\kNm"), 'Modelo estructural', f"Largo entre nudos {fm(x['Lb'], 0)}~mm.", '% esq:diagramas\n' + esfuerzos(x)))
        if Nx > 0:
            Fe = np.pi ** 2 * 200e3 / lr ** 2; Fn = x['Pc'] * 1e3 / PHI / c['A']
            d.add(paso('Compresión con pandeo', al(rf"\frac{{L_c}}{{r}} &= \frac{{{fm(lr * c['r'], 0)}}}{{{fm(c['r'], 1)}}} = {fm(lr, 1)},\quad F_e = \frac{{\pi^2E}}{{(L_c/r)^2}} = {fm(Fe, 0)}\MPa", rf"F_n &= {'0.658^{F_y/F_e}F_y' if 220 / Fe <= 2.25 else '0.877' + chr(92) + ',F_e'} = {fm(Fn, 1)}\MPa,\quad P_c = 0.90\,F_nA = \boxed{{{fm(x['Pc'], 1)}\kN}}"), 'AISC 360-22 E3 (E3-1 a E3-4)', 'Largo de pandeo del modelo estructural.'))
        else: d.add(paso('Tracción', al(rf"P_c &= 0.90\cdot220\cdot{fm(c['A'], 0)}/1000 = \boxed{{{fm(x['Pc'], 1)}\kN}}"), 'AISC 360-22 D2-1', 'Decide la fluencia de la sección. La sección neta en la ranura se verifica en la memoria de cada nudo.'))
        q = r"\frac{P_r}{P_c}+\frac{8}{9}\left(\frac{M_{ry}}{M_c}+\frac{M_{rz}}{M_c}\right)" if H else r"\frac{P_r}{2P_c}+\frac{M_{ry}}{M_c}+\frac{M_{rz}}{M_c}"
        d.add(paso('Interacción', al(rf"\frac{{P_r}}{{P_c}} &= \frac{{{fm(abs(Nx), 1)}}}{{{fm(x['Pc'], 1)}}} = {fm(x['p'], 3)},\quad \frac{{M_{{ry}}+M_{{rz}}}}{{M_c}} = \frac{{{fm(abs(My), 2)}+{fm(abs(Mz), 2)}}}{{{fm(c['Mn'], 2)}}} = {fm(x['m'], 3)}", rf"U &= {q} = \boxed{{{fm(x['U'], 3)}}}", rf"n &= \frac{{\nu}}{{\phi\,U}} = \frac{{{fm(B.NU[x['caso']], 2)}}}{{0.90\cdot{fm(x['U'], 3)}}} = {fm(B.NU[x['caso']] / (PHI * x['U']), 2)}"), f"AISC 360-22 H1.1 ({'H1-1a' if H else 'H1-1b'})", f"Corte y torsión: {fm(x['kv'], 2)} y {fm(x['kt'], 2)} de su capacidad. La torsión no pasa de 0.20 y no entra en la interacción (H3.2)."))
        assert abs(x['U'] - (x['p'] + 8 / 9 * x['m'] if H else x['p'] / 2 + x['m'])) < .002, x
    d.add(r"\section{Control lado a lado: ISO 5049-1}" + "\n" + tabla('Grupo & Barra & Combinación & $\\sigma$ & $\\tau$ & $\\sigma_{cp}$ & $U_{ISO}$', [f"{NOM[s]} & {i['barra']} & {lcn(i['lc'])} & {fm(i['sig'], 0)} & {fm(i['tau'], 0)} & {fm(i['U'] * FY, 0)} & {fm(i['U'], 2)}" for s, i in iso.items()], '@{}lllrrrc@{}', 'Tensión de comparación contra $F_y$ (MPa), con los esfuerzos $\\times\\nu$. No incluye el pandeo, que cubre la AISC.', size='footnotesize'))
    s0, i = max(iso.items(), key=lambda z: z[1]['U']); se = B.SEC[R[i['barra']]['sh']]; f = i['f']; c0, r0 = principales(i['sig'], i['tau'])[:2]
    d.add(r"\needspace{26\baselineskip}" + chequeo(f"Tensiones en la esquina: barra {i['barra']}", lcn(i['lc']), f"{fm(i['U'] * FY, 0)} MPa", '220 MPa', i['U']) + paso('Tensión normal en la esquina', al(rf"\sigma &= \frac{{|N|}}{{A}}+\frac{{|M_y|}}{{S}}+\frac{{|M_z|}}{{S}}", rf"&= \frac{{{fm(abs(f[0]), 1)}\cdot10^3}}{{{fm(se['A'], 0)}}}+\frac{{({fm(abs(f[4]), 2)}+{fm(abs(f[5]), 2)})\cdot10^6}}{{{fm(se['Sy'], 0)}}} = \boxed{{{fm(i['sig'], 1)}\MPa}}"), 'ISO 5049-1 §5.3', 'Los dos momentos se suman en una de las cuatro esquinas. El esquema da la tensión en cada una, en MPa, con la compresión positiva.', DB.esquinas(se, f))
          + paso('Tensiones principales', al(rf"\tau &= \frac{{V}}{{A_v}}+\frac{{T}}{{W_t}} = {fm(i['tau'], 1)}\MPa", rf"\sigma_1,\,\sigma_2 &= \frac{{\sigma}}{{2}}\pm\sqrt{{\left(\frac{{\sigma}}{{2}}\right)^2+\tau^2}} = {fm(c0 + r0, 1)};\ {fm(c0 - r0, 1)}\MPa", rf"\sigma_{{cp}} &= \sqrt{{\sigma^2+3\tau^2}} = \boxed{{{fm(i['U'] * FY, 1)}\MPa}} < F_y = 220\MPa"), 'ISO 5049-1 §5.3; Shigley, 11.ª ed. SI, ec. 3-13', 'Junto a la tensión normal máxima se toma la tangencial máxima, del lado seguro.', mohr(i['sig'], i['tau'], ancho=4.8)))
    d.add(N.fatiga({f"{NOM[s]}: barra {m}, tubo junto a la cartela": r for s, (m, r) in fs.items()}))
    d.add(r"\section{Todas las barras}" + "\n" + tabla('Barra & Perfil & Nudos & $L_c/r$ & Combinación & $N$ [kN] & DCR & Modelo & Fatiga', [f"{x['barra']} & {pf(x['sh'])} & {x['nodos'][0]}--{x['nodos'][1]} & {fm(max(x['K'], 1) * x['lr'], 0)} & {esc(x['comb'])} & {fm(x['f'][0], 1)} & {fm(x['U'], 2)} & {fm(x['uc'], 2)} & {fm(peor[x['barra']]['U'], 2)}" for x in od], '@{}lllrlrccc@{}', 'Uso de cada barra, de mayor a menor. Modelo: máximo que informa el verificador del modelo estructural.', size='footnotesize'))
    d.add(r"\section{Supuestos vigentes}\label{sec:sup}" + "\n" + tabla('ID & Supuesto & Valor & Estado', ['S-046 & Radios de las esquinas de los tubos & exterior $2\\,t_d$, interior $t_d$ & a verificar', 'S-U08 & Análisis del modelo & Análisis Directo, rigidez 0.8 & a verificar'], '@{}lp{6cm}p{5.2cm}l@{}', 'Supuestos vigentes.'))
    sal = N.CARRO / 'salida' / 'BARRAS'; sal.mkdir(parents=True, exist_ok=True); rc, err = d.compilar(sal, 'memoria-carro-barras'); print(*err, sep='\n')
    print([(NOM[s], x['barra'], round(x['U'], 3), round(iso[s]['U'], 2), fs[s][0], round(fs[s][1]['U'], 2), round(fs[s][1]['isoM']['U'], 2)) for s, x in g.items()], 'máx DCR−modelo', max(round(x['U'] - x['uc'], 3) for x in od), min(round(x['U'] - x['uc'], 3) for x in od), 'diag', len(M.diag))


if __name__ == '__main__': generar()
