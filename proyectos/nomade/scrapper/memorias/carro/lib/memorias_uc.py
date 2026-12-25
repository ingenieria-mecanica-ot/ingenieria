"""Memorias del carro: bridas UC-01 a UC-03 y barras. Uso: python3 memorias_uc.py [UC-01 UC-02 UC-03 BARRAS]"""
import sys, pickle, collections
import numpy as np
import memorias as ME, bridas as U, fatiga as F, fatiga_carro as FC, figuras, glob
from doc import al, paso, chequeo, estado, tabla, fm, esc
C, B, V, M, D = ME.C, ME.B, ME.V, ME.M, ME.D
F.LCS = list(range(4, 14)); F.QUIETO = list(range(10))
TIT = {'UC-01': ('Brida de las columnas sobre la testera', 'La columna de 80×80 termina en la placa BR1-G, abulonada desde arriba a la base BR1-UT soldada a la testera.'),
       'UC-02': ('Brida del larguero al costado de la testera', 'El larguero de 80×80 termina en la placa BR1-G, abulonada al costado de la testera sobre la base BR1-UT.'),
       'UC-03': ('Brida del pie de la diagonal T80-05 a la testera', 'La diagonal llega a la placa BR1-G por medio de una cartela de 9,52 mm soldada sobre la placa, con un nervio a cada lado; la placa va abulonada a la base BR1-UT de la testera.')}
FO = {'bulón a tracción con corte': (r"F'_{nt} &= 1{,}3F_{nt}-\frac{F_{nt}}{\phi F_{nv}}f_{rv}\le F_{nt},\quad \phi R_n = 0{,}75F'_{nt}A_b", 'AISC 360-22 J3.8, ec.~J3-3a; $F_{nt}=620$, $F_{nv}=372$ MPa'),
      'bulón a corte': (r"\phi R_n &= 0{,}75\,F_{nv}A_b = 0{,}75\cdot372\cdot201 = 56{,}1\kN", 'AISC 360-22 J3.7, ec.~J3-1'),
      'flexión de la placa en la esquina del tubo': (r"d &= \sqrt{(58-40)^2+(82-40)^2} = 45{,}7\mm,\quad \phi M_n = 0{,}90F_y\,(2d)\,t^2/4,\quad M = T\,d", 'AISC 360-22 F11.1; Manual AISC 15.ª, parte 9'),
      'aplastamiento y desgarro en la placa': (r"\phi R_n &= 0{,}75\min(1{,}2\,l_c\,t\,F_u;\ 2{,}4\,d\,t\,F_u)", 'AISC 360-22 J3.11'),
      'barrido de la rosca en la base': (r"\phi R_n &= 0{,}75\cdot0{,}6\,F_u\cdot0{,}875\,\pi\,d\,L_e,\quad L_e \le d = 16\mm,\quad F_u = 490\MPa", 'AISC 360-22 J4.2; Shigley 10.ª, cap.~8'),
      'filete tubo-placa': (r"q &= \left|\mathbf F/L_w+\boldsymbol\omega\times\mathbf r\right|_{\max},\quad L_w = 4\cdot80\mm,\quad h=5\mm", 'AISC 360-22 J2.4, ec.~J2-4'),
      'filete base-testera': (r"q &= \left|\mathbf F/L_w+\boldsymbol\omega\times\mathbf r\right|_{\max},\quad L_w = 2(164+220)\mm,\quad h=5\mm", 'AISC 360-22 J2.4, ec.~J2-4'),
      'pie: tubo ranurado, rotura con arrastre de corte': (r"\phi R_n &= 0{,}75\,F_u\,A_n\,U,\quad l = 55\mm", 'AISC 360-22 D2-2, D3-1 y t.~D3.1, caso 5'),
      'pie: filetes tubo-cartela': (r"q &= P/(4\cdot55),\quad h = 5\mm", 'AISC 360-22 J2.4, ec.~J2-4'),
      'pie: pared del tubo junto al filete': (r"\phi r_n &= 0{,}75\cdot0{,}6\,F_u\cdot0{,}93\cdot6{,}35", 'AISC 360-22 J4.2, ec.~J4-4'),
      'pie: cartela, ancho de Whitmore': (r"\phi R_n &= 0{,}90\,F_y\,l_w\,t,\quad l_w = 80 + 2\cdot55\tan30^\circ = 143{,}5\mm", 'AISC 360-22 J4.1; Manual AISC 15.ª, parte 9'),
      'pie: filetes cartela-placa BR1-G': (r"M_w &= |M_x + 0{,}01588\,V_y|,\quad q = \sqrt{\frac{V_x^2+V_y^2}{(2\cdot190)^2} + \left(\frac{|N|}{2\cdot190}+\frac{M_w}{2\cdot190^2/6}\right)^2},\quad h = 5\mm", 'AISC 360-22 J2.4, ec.~J2-4; no se cuentan los nervios, que toman $M_y$'),
      'pie: cartela a pandeo': (r"\frac{KL}{r} &= \frac{1{,}2\cdot64}{9{,}52/\sqrt{12}} = 28,\quad F_{cr} = 0{,}658^{F_y/F_e}F_y = 226\ \mathrm{MPa},\quad \phi P_n = 0{,}90\,F_{cr}\,l_w\,t", 'AISC 360-22 J4.4(b) y E3; largo libre de 64 mm entre la punta del tubo y la placa (CAD)'),
      'pie: cartela junto al filete': (r"\phi r_n &= 0{,}75\cdot0{,}6\,F_u\,t", 'AISC 360-22 J4.2, ec.~J4-4'),
      'chapa de la testera junto al filete': (r"\phi r_n &= 0{,}75\cdot0{,}6\,F_u\,t = 0{,}75\cdot0{,}6\cdot360\,t", 'AISC 360-22 J4.2, ec.~J4-4')}
REV = r"\begin{table}[H]\centering\small\caption{Control de revisiones.}\begin{tabular}{@{}llp{9cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 24 dic 2026 & Emisión.\\\bottomrule\end{tabular}\end{table}" + '\n'
MAT = tabla('Pieza & Material & $F_y$ [MPa] & $F_u$ [MPa] & Origen', ['Tubos & TE-20 & 220 & 310 & Decisión interna D-119', 'Placas & F-24 & 235 & 360 & Decisión interna D-94', 'Base roscada BR1-UT & F-36 & 355 & 490 & Decisión interna D-94', 'Metal de aporte & E70 & --- & 480 & Decisión interna D-94'], '@{}lcccl@{}', 'Materiales.')


def uc(n):
    best = {}; fat = {}
    for m, nd, c in U.U[n]:
        PF = {}; S = []; Q = {'filete tubo-placa': [], 'filete base-testera': []}
        for lc in D['LC']:
            cs = C.caso(lc)
            if not cs: continue
            f = U.fuerzas(M, n, m, nd, c, lc); f['cs'] = cs; r = U.verificar(n, f)
            if n == 'UC-03' and lc in F.LCS:
                for k, z in U.pie_fat(f).items(): PF.setdefault(k, (z[0], z[1], []))[2].append([z[2]])
            for k, v in r.items():
                if v > best.get(k, (-1,))[0]: best[k] = (float(v), m, C.LC[lc].strip(' "'), {a: float(z) for a, z in f.items() if a != 'cs'}, r['_T'], r['_V'])
            if lc in F.LCS:
                S.append(U.bulones(f)[:, 0] * 1e3 / 1.5 / U.AS); F3 = np.array([f['Vx'], f['Vy'], f['N']]) * 1e3; M3 = np.array([f['Mx'], f['My'], f['T']]) * 1e6
                for k, (a, b) in {'filete tubo-placa': (40, 40), 'filete base-testera': (82, 110)}.items():
                    P, w = V.lineas([((-a, -b, 0), (a, -b, 0)), ((a, -b, 0), (a, b, 0)), ((a, b, 0), (-a, b, 0)), ((-a, b, 0), (-a, -b, 0))]); cc = (P * w[:, None]).sum(0) / w.sum(); rr = P - cc
                    I = sum(q * (np.dot(z, z) * np.eye(3) - np.outer(z, z)) for z, q in zip(rr, w)); Q[k].append((F3 / w.sum() + np.cross(np.linalg.solve(I, M3), rr)) / 1.5 / (.707 * 5))
        L = [('Bulón M16, tracción (sin descontar el apriete)', 'G', 'caso 8.5', np.array(S))] + [(k[0].upper() + k[1:] + ', garganta', 'F', 'caso 8.2', np.array(q)) for k, q in Q.items() if not (n == 'UC-03' and 'tubo' in k)] + [(k, a, b, np.array(v)) for k, (a, b, v) in PF.items()]
        for k, ca, cl, v in L:
            r = F.evaluar(v[None], ca)
            if r['U'] > fat.get(k, (dict(U=-1),))[0]['U']: fat[k] = (r, ca, cl, m)
    R = sorted(((k, v) for k, v in best.items() if k[0] != '_'), key=lambda z: -z[1][0]); fo = sorted(fat.items(), key=lambda z: -z[1][0]['U']); up = lambda s: s[0].upper() + s[1:]
    d = ME.Memo(f'Unión {n}: {TIT[n][0][0].lower() + TIT[n][0][1:]}', 'Carro del redler, Scrapper (Nómade)', f'Carro del redler, unión {n}', rev='0', fecha=ME.FECHA); sal = ME.CARRO / 'salida' / n; sal.mkdir(parents=True, exist_ok=True)
    d.portada([(f'Resistencia (AISC 360-22): {R[0][0]}', R[0][1][0], True), (f'Fatiga (AISC 360-22, apéndice 3): {fo[0][0]}', fo[0][1][0]['U'], False)], 'AISC 360-22 (rige); ISO 5049-1:1994 (cargas)', 'RISA-3D V15, variante pistones', 'STEP del carro V8, 24 dic 2026', 'memorias/carro/lib/bridas.py', 'cateto de los filetes; clase de los bulones')
    figuras.vista(glob.glob(str(ME.STEP / f'{n}*'))[0], sal / 'vista.png')
    d.add(r"\section{Objeto y alcance}" + f"\n{TIT[n][1]} Se verifican los bulones, la rosca, la placa y los cordones a resistencia y a fatiga.\n" + r"\begin{figure}[H]\centering\includegraphics[width=0.98\linewidth]{vista.png}\caption{Unión " + n + " según el CAD, visto desde dos lados.}\\end{figure}\n" + REV)
    d.add(r"\section{Normas y criterios de cálculo}" + "\n" + tabla('Norma & Cláusulas & Uso', ['ANSI/AISC 360-22 & J2.4, J3, J4, F11 y apéndice 3 & Rige: resistencias (LRFD) y fatiga', 'ISO 5049-1:1994 & casos I, II y III & Combinaciones con su coeficiente $\\nu$'], '@{}lll@{}', 'Normas aplicadas.') + r"""\begin{enumerate}[nosep]
\item Esfuerzos del extremo de la barra tal como salen del modelo, trasladados al centro de la junta, combinación por combinación. Ya incluyen $\nu$ (caso I 1,5; II 1,33; III 1,2).
\item Reparto elástico entre los cuatro bulones; la compresión no descuenta tracción.
\item Fatiga con el caso I dividido por 1,5 y $n = 1{,}2\cdot10^6$ ciclos. \hfill\textit{Decisiones internas D-122 a D-125}
\end{enumerate}
""")
    d.add(r"\section{Datos de entrada}" + "\n" + MAT + tabla('Dato & Valor & Origen', ['Placa BR1-G & 220×164×15,88 mm & CAD', f"Base roscada BR1-UT, espesor & {fm(U.TUT[n], 2)} mm & CAD", 'Bulones & 4 M16 clase 8.8, a ±58 y ±82 mm del centro & CAD; clase, Supuesto S-CR22', 'Filetes & 5 mm perimetrales & Supuesto S-CR20', 'Chapa de la testera & 4,76 mm & CAD'], '@{}p{4.6cm}p{5.6cm}p{4.6cm}@{}', 'Geometría de la unión.'))
    d.add(r"\section{Nomenclatura}" + "\n" + tabla('Símbolo & Unidad & Significado & Origen', ['$V_x$, $V_y$, $N$ & kN & Corte según los lados corto y largo de la placa; axil ($+$ despega) & Modelo estructural', '$M_x$, $M_y$, $T$ & kN·m & Momentos en el centro de la junta & Modelo estructural', '$T_b$, $V_b$ & kN & Tracción y corte en el bulón más cargado & Cálculo', '$A_b$, $t$, $L_e$ & mm², mm & Área del bulón; espesor; rosca útil & CAD', '$q$, $h$ & N/mm, mm & Fuerza por largo de filete; cateto & Cálculo; S-CR20', '$U$, DCR & --- & Relación demanda/capacidad & Cálculo'], '@{}p{2.6cm}p{2cm}p{6.4cm}p{4cm}@{}', 'Nomenclatura.'))
    d.add(r"\section{Resumen de verificaciones}" + "\n" + tabla('Verificación & Barra & Combinación & DCR & Estado', [f"{esc(up(k)) if i else chr(92) + 'textbf{' + esc(up(k)) + '}'} & {v[1]} & {v[2]} & {fm(v[0], 2)} & {estado(v[0])}" for i, (k, v) in enumerate(R)], '@{}lllcc@{}', 'Resistencia.') + tabla(r'Detalle & Cat. & $\Delta\sigma$ [MPa] & $F_{SR}$ [MPa] & DCR & Estado', [f"{esc(k)} & {v[1]} & {fm(v[0]['dS'], 1)} & {fm(v[0]['FSR'], 0)} & {fm(v[0]['U'], 2)} & {estado(v[0]['U'])}" for k, v in fo], '@{}lcrrcc@{}', 'Fatiga.'))
    fz = {(v[1], v[2]): v[3] for _, v in R}
    d.add(r"\section{Demanda}" + "\n" + tabla('Barra & Combinación & $V_x$ & $V_y$ & $N$ & $M_x$ & $M_y$ & $T$', [f"{a} & {b} & " + ' & '.join(fm(f[z], 2) for z in ('Vx', 'Vy', 'N', 'Mx', 'My', 'T')) for (a, b), f in fz.items()], '@{}llrrrrrr@{}', 'Acción de la barra en el centro de la junta, en las combinaciones que gobiernan, con $\\nu$ [kN, kN·m].') + paso('Fuerza por bulón', al(r"T_b &= \frac{N}{4} + \frac{|M_x|}{4\cdot82} + \frac{|M_y|}{4\cdot58},\qquad V_b = \max\left|\frac{\mathbf V}{4} + \frac{T\,\mathbf r}{\sum r^2}\right|"), 'Manual AISC 15.ª, parte 7 (método elástico)'))
    d.add(r"\section{Verificaciones de resistencia}" + "\n")
    for k, v in R:
        fq, ref = FO[k]; pp = np.sqrt(sum(v[3][z] ** 2 for z in ('Vx', 'Vy', 'N'))); x = rf"T_b = {fm(v[4], 1)}\kN,\quad V_b = {fm(v[5], 1)}\kN" if 'filete' not in k and 'pie' not in k else rf"P = \sqrt{{V_x^2+V_y^2+N^2}} = {fm(pp, 1)}\kN" if 'pie' in k else rf"N = {fm(v[3]['N'], 1)}\kN,\ V_y = {fm(v[3]['Vy'], 1)}\kN,\ M_x = {fm(v[3]['Mx'], 2)}\kNm,\ M_y = {fm(v[3]['My'], 2)}\kNm"
        if n == 'UC-03' and k.startswith('flexión'): fq, ref = r"M &= T\,d,\quad \phi M_n = 0{,}90F_y\,(2d)\,t^2/4\quad\text{(dispersión a }45^\circ;\ U\text{ no depende de }d)", 'AISC 360-22 F11.1; $d$: del bulón a la cartela'
        d.add(chequeo(esc(up(k).replace('en la esquina del tubo', 'junto a la cartela') if n == 'UC-03' else up(k)), f'{v[2]}, {v[1]}', '---', '---', v[0]) + paso('Fórmula, fuerzas y resultado', al(fq, rf"&{x}", rf"U &= \boxed{{{fm(v[0], 2)}}}"), ref))
    d.add(r"\section{Verificación a fatiga}" + "\n")
    for k, v in fo: d.add(chequeo(esc(k), f'caso I, {v[3]}', fm(v[0]['dS'], 1) + ' MPa', fm(v[0]['FSR'], 0) + ' MPa', v[0]['U']) + paso('Rango y admisible', al(rf"\Delta\sigma &= {fm(v[0]['dS'], 1)}\MPa,\quad F_{{SR}} = {fm(v[0]['FSR'], 0)}\MPa,\quad U = \boxed{{{fm(v[0]['U'], 2)}}}"), f'AISC 360-22 t.~A-3.1, {v[2]}', f'Categoría {v[1]}, $n = 1{{,}}2\\cdot10^6$ ciclos.'))
    d.add(r"\section{Supuestos vigentes}\label{sec:sup}" + "\n" + tabla('ID & Dato & Valor & Origen & Estado', ['S-CR20 & Cateto de los filetes & 5 mm & Decisión interna; el CAD no trae la soldadura & a verificar', 'S-CR22 & Clase de los bulones M16 & 8.8 & El CAD no la indica & a verificar'], '@{}lp{5cm}p{3cm}p{4cm}l@{}', 'Supuestos vigentes.'))
    return d.compilar(sal, f'memoria-carro-{n}'), R[0][0], R[0][1][0], fo[0][0], fo[0][1][0]['U']


NB = {'2_Viga Ruedas Redler': 'Vigas de rueda de la testera, 160×160×4,8'}


def barras():
    import barras as BA
    R = pickle.load(open('/tmp/n24/barras.pkl', 'rb')); CAP = {s: BA.PB.capacidades(s) for s in set(BA.SETS.values())}; B.SHAPE.setdefault('2_Viga Ruedas Redler', '160X160X4.8'); fb = FC.barras(M); fm_ = {}
    for (m, n), r in fb.items():
        if r['U'] > fm_.get(m, (dict(U=-1),))[0]['U']: fm_[m] = (r, n)
    nom = lambda s: B.PERFIL[BA.SETS[s]]; pf = lambda s: f"{nom(s)[0]}×{nom(s)[0]}×{fm(nom(s)[1], 2)}"; lim = lambda s: esc(s.split('_', 1)[1])
    X = sorted(R.items(), key=lambda z: -z[1]['U']); fo = sorted(fm_.items(), key=lambda z: -z[1][0]['U']); d = ME.Memo('Barras de la estructura', 'Carro del redler, Scrapper (Nómade)', 'Carro del redler, barras', rev='0', fecha=ME.FECHA); sal = ME.CARRO / 'salida/BARRAS'; sal.mkdir(parents=True, exist_ok=True)
    m0, x0 = X[0]; d.portada([(f'Resistencia (AISC 360-22, cap. H): barra {m0}, {pf(x0["set"])}', x0['U'], True), (f'Fatiga (AISC 360-22, apéndice 3): barra {fo[0][0]}', fo[0][1][0]['U'], False)], 'AISC 360-22 (rige); ISO 5049-1:1994 (cargas)', 'RISA-3D V15, variante pistones', 'STEP del carro V8, 24 dic 2026', 'memorias/carro/lib/barras.py', 'sección de la testera')
    d.add(r"\section{Objeto y alcance}" + f"\nSe verifican a resistencia y a fatiga las {len(R)} barras de la estructura del carro del redler. Los nudos y las uniones abulonadas tienen memoria propia.\n" + REV)
    d.add(r"\section{Normas y criterios de cálculo}" + "\n" + tabla('Norma & Cláusulas & Uso', ['ANSI/AISC 360-22 & B4.1, B4.2, D2, E3, F7, G4, H1, H3 y ap.~3 & Rige: resistencias (LRFD) y fatiga', 'ISO 5049-1:1994 & casos I, II y III & Combinaciones con su coeficiente $\\nu$', 'IRAM-IAS U 500-2592 & t.~1 & Acero TE-20 de los tubos'], '@{}lll@{}', 'Normas aplicadas.') + r"""\begin{enumerate}[nosep]
\item Esfuerzos en cinco estaciones por barra tal como salen del modelo, combinación por combinación, con $\nu$ incluido.
\item Espesor de cálculo $t_d = 0{,}93\,t$. El control propio del modelo usa el espesor nominal y por eso da un uso menor. \hfill\textit{Norma, AISC 360-22 B4.2}
\item Largo de pandeo: el que usa el modelo para cada barra ($K \ge 1$).
\item Las vigas de rueda se modelan con tubo de 160×160×4,8; el cajón del CAD es de 180×231×4,8, más grande. La verificación con la sección del modelo queda del lado seguro.
\item Fatiga en los extremos: caso I dividido por 1,5, $n = 1{,}2\cdot10^6$, categoría E (caso 4.1). \hfill\textit{Decisiones internas D-122 a D-125}
\end{enumerate}
""")
    d.add(r"\section{Datos de entrada}" + "\n" + tabla(r'Perfil & $t_d$ [mm] & $A$ [mm²] & $r$ [mm] & $h/t_d$ & $\phi P_{nt}$ [kN] & $\phi M_n$ [kN·m] & $\phi V_n$ [kN] & $\phi T_n$ [kN·m]', [f"{B.PERFIL[s][0]}×{B.PERFIL[s][0]}×{fm(B.PERFIL[s][1], 2)} & {fm(c['t'], 2)} & {fm(c['A'], 0)} & {fm(c['r'], 1)} & {fm(c['ht'], 1)} & {fm(c['Pnt'], 1)} & {fm(c['Mn'], 2)} & {fm(c['Vn'], 1)} & {fm(c['Tn'], 2)}" for s, c in CAP.items()], '@{}lrrrrrrrr@{}', 'Capacidades de los perfiles, acero TE-20 ($F_y = 220$ MPa). Todos son compactos (AISC 360-22 t.~B4.1b).', size='footnotesize'))
    d.add(r"\section{Nomenclatura}" + "\n" + tabla('Símbolo & Unidad & Significado & Origen', ['$N$, $M_y$, $M_z$, $V$, $T$ & kN, kN·m & Esfuerzos en la estación que gobierna & Modelo estructural', '$\\phi P_n$ & kN & Capacidad axial: tracción o pandeo & AISC 360-22 D2 y E3', '$\\phi M_n$, $\\phi V_n$, $\\phi T_n$ & kN·m, kN & Capacidades a flexión, corte y torsión & AISC 360-22 F7, G4 y H3.1', '$L/r$ & --- & Esbeltez & CAD y modelo', '$U$, DCR & --- & Relación demanda/capacidad & Cálculo'], '@{}p{3.6cm}p{2cm}p{5.6cm}p{4cm}@{}', 'Nomenclatura.'))
    g = collections.OrderedDict()
    for m, x in X: g.setdefault(x['set'], (m, x))
    cn = collections.Counter(x['set'] for x in R.values()); fs = {}
    for m, v in fo:
        s = D['M'][m][2]; fs.setdefault(s, (m, v[0]['U']))
    d.add(r"\section{Resumen de verificaciones}" + "\n" + tabla('Grupo del modelo & Perfil & Barras & Gobierna & DCR & Fatiga & Estado', [f"{(chr(92) + 'textbf{' + lim(s) + '}') if m == m0 else lim(s)} & {pf(s)} & {cn[s]} & {m} & {fm(x['U'], 2)} & {fm(fs[s][1], 2) if s in fs else '---'} & {estado(x['U'])}" for s, (m, x) in g.items()], '@{}lllrccc@{}', 'Barra más exigida de cada grupo.', size='footnotesize'))
    d.add(r"\section{Verificaciones de resistencia}" + "\n")
    for s, (m, x) in g.items():
        f = x['f']; c = CAP[BA.SETS[s]]; alto = x['p'] >= .2; bi = r"\frac{|N|}{\phi P_n}+\frac{8}{9}\left(\frac{|M_y|}{\phi M_n}+\frac{|M_z|}{\phi M_n}\right)" if alto else r"\frac{|N|}{2\,\phi P_n}+\frac{|M_y|}{\phi M_n}+\frac{|M_z|}{\phi M_n}"
        d.add(chequeo(f"{lim(s)}: barra {m}", f"{x['comb']}, estación {x['est']} de 5", fm(abs(f[0]), 1) + ' kN', fm(x['Pc'], 1) + ' kN', x['U']) + paso('Capacidad axial', al(rf"L/r &= {fm(x['lr'], 0)},\quad \phi P_n = {fm(x['Pc'], 1)}\kN\quad\text{{({'compresión, E3' if f[0] > 0 else 'tracción, D2'})}}"), 'AISC 360-22 E3 y D2') + paso('Interacción', al(rf"U &= {bi}", rf"&= {fm(x['p'], 2)}\ \text{{(axil)}},\ {fm(x['m'], 2)}\ \text{{(flexión)}} \Rightarrow \boxed{{{fm(x['U'], 2)}}}"), 'AISC 360-22 H1-1a' if alto else 'AISC 360-22 H1-1b', rf"$N = {fm(f[0], 1)}$ kN, $M_y = {fm(f[4], 2)}$ y $M_z = {fm(f[5], 2)}$ kN·m. Corte {fm(x['kv'], 2)} y torsión {fm(x['kt'], 2)} de su capacidad: la torsión no pasa de 0,20 y no entra en la interacción (H3.2)." if x['kt'] <= .2 else 'Con torsión mayor que 0,20 rige H3-6.'))
    r, n = fo[0][1]; d.add(r"\section{Verificación a fatiga}" + "\n" + chequeo(f'Barra {fo[0][0]}, extremo en el nudo {n}', 'caso I', fm(r['dS'], 1) + ' MPa', fm(r['FSR'], 0) + ' MPa', r['U']) + paso('Rango y admisible', al(rf"F_{{SR}} &= 6900\left(\frac{{1{{,}}1}}{{1{{,}}2\cdot10^6}}\right)^{{1/3}} = {fm(r['FSR'], 0)}\MPa,\quad \Delta\sigma = {fm(r['dS'], 1)}\MPa,\quad U = \boxed{{{fm(r['U'], 2)}}}"), 'AISC 360-22 ec.~A-3-1M y t.~A-3.1, caso 4.1', 'Categoría E, en la esquina del tubo más exigida.'))
    d.add(r"\section{Todas las barras}" + "\n")
    fil = [f"{m} & {pf(x['set'])} & {x['nodos'][0]}--{x['nodos'][1]} & {fm(x['L'], 0)} & {fm(x['lr'], 0)} & {x['comb']} & {fm(x['f'][0], 1)} & {fm(x['U'], 2)} & {fm(fm_[m][0]['U'], 2) if m in fm_ else '---'}" for m, x in X]
    for i in range(0, len(fil), 46): d.add(tabla('Barra & Perfil & Nudos & $L$ [mm] & $L/r$ & Comb. & $N$ [kN] & DCR & Fatiga', fil[i:i + 46], '@{}lllrrlrcc@{}', f'Uso de cada barra ({i // 46 + 1} de {-(-len(fil) // 46)}). $N>0$ compresión.', size='scriptsize'))
    d.add(r"\section{Supuestos vigentes}\label{sec:sup}" + "\n" + tabla('ID & Dato & Valor & Origen & Estado', ['S-CR23 & Sección de las vigas de rueda & 160×160×4,8 en el modelo; cajón de 180×231×4,8 en el CAD & Modelo estructural y CAD & a verificar'], '@{}lp{4cm}p{4.6cm}p{3.4cm}l@{}', 'Supuestos vigentes.'))
    return d.compilar(sal, 'memoria-carro-barras'), m0, x0['U'], fo[0][0], fo[0][1][0]['U']


if __name__ == '__main__':
    for n in sys.argv[1:] or [*TIT, 'BARRAS']: print(n, barras() if n == 'BARRAS' else uc(n), flush=True)
