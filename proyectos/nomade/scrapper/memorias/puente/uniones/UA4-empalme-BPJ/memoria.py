"""Memoria en formato C del empalme del riel (UA-4). La llama calc.py con sus resultados."""
import shutil
from pathlib import Path
import calc as C
from doc import Doc, fm, al, paso, chequeo, tabla, estado

AQUI = Path(__file__).resolve().parent
SAL = AQUI / 'salida'
NOMBRE = 'memoria-UA4-empalme-BPJ'
PDF_DEST = Path('/mnt/project-files/scrapper/memorias-puente')


def f2(x):
    return fm(x, 2)


def pasos(lst):
    return ''.join(paso(t, al(*eq), ref, exp) for t, exp, eq, ref in lst)


# ------------------------------------------------------------------ esquemas (shigley-tikz)
def esquema():
    s = 0.028          # cm por mm
    Lr = 240            # largo dibujado del riel a cada lado
    hb = C.hH / 2
    t = []
    t.append(r"\begin{figure}[H]\centering\begin{tikzpicture}[x=%.3fcm,y=%.3fcm]" % (s, s))
    # riel: alas y alma (vista desde el lado de la chapa P)
    for sg in (-1, 1):
        x0, x1 = (0, sg * Lr)
        t.append(rf"\fill[sgAcero!12] ({x0},{-hb}) rectangle ({x1},{hb});")
        t.append(rf"\draw[sg/visible] ({x1},{-hb}) -- ({x0},{-hb}) -- ({x0},{hb}) -- ({x1},{hb});")
        t.append(rf"\draw[sg/fina] ({x0},{hb - C.tf}) -- ({x1},{hb - C.tf}); \draw[sg/fina] ({x0},{-hb + C.tf}) -- ({x1},{-hb + C.tf});")
        t.append(rf"\draw[sg/visible, decorate, decoration={{zigzag, segment length=6pt, amplitude=2pt}}] ({x1},{-hb - 4}) -- ({x1},{hb + 61});")
        t.append(rf"\draw[sg/visible] ({x0},{hb}) rectangle ({x1},{hb + 57.15});")
    t.append(rf"\node[rotulo pieza] at (-170,{hb + 28.6}) {{macizo 2~1/4$''$}};")
    # chapa P
    a, b = C.Lp / 2, C.hp / 2
    t.append(rf"\draw[chapa vista, rounded corners={C.rcP * s:.3f}cm] ({-a},{-b}) rectangle ({a},{b});")
    for x in C.s_b:
        for sg in (-1, 1):
            t.append(rf"\draw[sg/visible, fill=white] ({sg * x},0) circle ({C.dhP / 2}); \sgcentro{{{sg * x},0}}{{0.45cm}}")
    t.append(r"\draw[eje] (0,-95) -- (0,150) node[above, rotulo] {junta (contacto a tope)};")
    t.append(rf"\node[rotulo pieza] at (-125,{-b + 12}) {{BPJ-P}};")
    # cotas
    y1 = -hb - 14
    xs = [0] + list(C.s_b) + [a]
    for i in range(len(xs) - 1):
        t.append(rf"\sgcotasimple{{{xs[i]},{y1}}}{{{xs[i + 1]},{y1}}}{{{fm(xs[i + 1] - xs[i], 0)}}}")
        t.append(rf"\draw[ext] ({xs[i + 1]},{-b - 2}) -- ({xs[i + 1]},{y1 - 3});")
    t.append(rf"\draw[ext] (0,{-b - 2}) -- (0,{y1 - 3}); \draw[ext] ({-a},{-b - 2}) -- ({-a},{y1 - 20});")
    t.append(rf"\sgcotasimple{{{-a},{y1 - 17}}}{{{a},{y1 - 17}}}{{{fm(C.Lp, 0)}}}")
    t.append(rf"\draw[ext] ({a + 2},{-b}) -- ({a + 60},{-b}); \draw[ext] ({a + 2},{b}) -- ({a + 60},{b}); \draw[ext] ({a + 2},0) -- ({a + 30},0);")
    t.append(rf"\sgcotasimple{{{a + 55},{-b}}}{{{a + 55},{b}}}{{{fm(C.hp, 0)}}} \sgcotasimple{{{a + 25},0}}{{{a + 25},{b}}}{{{fm(C.e_v, 0)}}}")
    t.append(rf"\draw[ext] ({Lr + 4},{-hb}) -- ({Lr + 40},{-hb}); \draw[ext] ({Lr + 4},{hb}) -- ({Lr + 40},{hb});")
    t.append(rf"\sgcotasimple{{{Lr + 34},{-hb}}}{{{Lr + 34},{hb}}}{{{fm(C.hH, 0)}}}")
    t.append(r"\end{tikzpicture}")
    t.append(r"\caption{Vista lateral del empalme desde la cara exterior (CAD, mm): a la izquierda la mitad E del riel, a la derecha la mitad H. Agujeros $\varnothing" + fm(C.dhP, 0)
             + r"$ en P y en el alma; R roscada M20 en los mismos ejes. Esquinas de las chapas con radio " + fm(C.rcP, 0) + r".}\label{fig:vista}\end{figure}")
    # corte transversal por un bulón
    s2 = 0.05
    xw0, xw1 = -C.tw / 2, C.tw / 2
    t.append(r"\begin{figure}[H]\centering\begin{tikzpicture}[x=%.3fcm,y=%.3fcm]" % (s2, s2))
    hb_ = C.hH / 2; bf2 = C.bf / 2
    t.append(rf"\draw[perfil corte] ({-bf2},{hb_}) -- ({bf2},{hb_}) -- ({bf2},{hb_ - C.tf}) -- ({xw1},{hb_ - C.tf}) -- ({xw1},{-hb_ + C.tf}) -- ({bf2},{-hb_ + C.tf}) -- ({bf2},{-hb_}) -- ({-bf2},{-hb_}) -- ({-bf2},{-hb_ + C.tf}) -- ({xw0},{-hb_ + C.tf}) -- ({xw0},{hb_ - C.tf}) -- ({-bf2},{hb_ - C.tf}) -- cycle;")
    t.append(rf"\draw[chapa corte] ({xw0 - C.tR},{-C.hp / 2}) rectangle ({xw0},{C.hp / 2});")
    t.append(rf"\draw[chapa corte inv] ({xw1},{-C.hp / 2}) rectangle ({xw1 + C.tP},{C.hp / 2});")
    t.append(rf"\draw[sg/visible, fill=sgChapa!40] ({-28.6},{hb_}) rectangle (28.6,{hb_ + 57.15});")
    xr = xw0 - C.tR
    xa = xw1 + C.tP
    t.append(rf"\draw[bulon] ({xr - C.L_fuera},-10) rectangle ({xa},10);")
    t.append(rf"\sgrosca{{{xr - C.L_fuera}}}{{{xw0 - 2}}}{{0}}{{10}}{{2.5}}")
    t.append(rf"\draw[arandela] ({xa},-18.5) rectangle ({xa + C.t_ar},18.5);")
    t.append(rf"\draw[hex] ({xa + C.t_ar},-17) rectangle ({xa + C.t_ar + 12.5},17);")
    t.append(rf"\node[rotulo pieza, anchor=east] at ({xr - 12},{C.hp / 2 - 8}) {{BPJ-R}};")
    t.append(rf"\node[rotulo pieza, anchor=west] at ({xa + 22},{C.hp / 2 - 8}) {{BPJ-P}};")
    t.append(rf"\node[rotulo pieza, anchor=west] at ({xa + 22},{-C.hp / 2 + 6}) {{M20 10.9}};")
    t.append(rf"\node[rotulo pieza] at (0,{hb_ + 29}) {{macizo}};")
    t.append(r"\node[rotulo, anchor=east] at (-64,-50) {interior}; \node[rotulo, anchor=west] at (64,-50) {exterior};")
    yc = -C.hH / 2 - 14
    for (x0, x1, txt) in ((xr, xw0, fm(C.tR, 2)), (xw0, xw1, fm(C.tw, 1)), (xw1, xa, fm(C.tP, 2))):
        t.append(rf"\draw[ext] ({x0},{-C.hp / 2 - 2}) -- ({x0},{yc - 4}); \draw[ext] ({x1},{-C.hp / 2 - 2}) -- ({x1},{yc - 4});")
    t.append(rf"\sgcotasimple{{{xr},{yc}}}{{{xw0},{yc}}}{{{fm(C.tR, 2)}}}")
    t.append(rf"\draw[cota1] ({xw0 - 14},{yc - 12}) -- ({xw0},{yc - 12}); \draw[cota1] ({xw1 + 14},{yc - 12}) -- ({xw1},{yc - 12}); \node[txtcota] at ({xw0 - 22},{yc - 12}) {{{fm(C.tw, 1)}}};")
    t.append(rf"\draw[cota1] ({xa + 14},{yc}) -- ({xa},{yc}); \draw[cota1] ({xw1 - 14},{yc}) -- ({xw1},{yc}); \node[txtcota] at ({xa + 24},{yc}) {{{fm(C.tP, 2)}}};")
    t.append(rf"\draw[ext] ({xr - 2},{C.hp / 2}) -- ({xr - 30},{C.hp / 2}); \draw[ext] ({xr - 2},{-C.hp / 2}) -- ({xr - 30},{-C.hp / 2});")
    t.append(rf"\sgcotasimple{{{xr - 26},{-C.hp / 2}}}{{{xr - 26},{C.hp / 2}}}{{{fm(C.hp, 0)}}}")
    t.append(rf"\draw[ext] ({bf2 + 2},{hb_}) -- ({bf2 + 26},{hb_}); \draw[ext] ({bf2 + 2},{-hb_}) -- ({bf2 + 26},{-hb_});")
    t.append(rf"\sgcotasimple{{{bf2 + 22},{-hb_}}}{{{bf2 + 22},{hb_}}}{{{fm(C.hH, 0)}}}")
    t.append(rf"\draw[ext] ({bf2},{hb_ + 2}) -- ({bf2},{hb_ + 70}); \draw[ext] ({-bf2},{hb_ + 2}) -- ({-bf2},{hb_ + 70});")
    t.append(rf"\sgcotasimple{{{-bf2},{hb_ + 66}}}{{{bf2},{hb_ + 66}}}{{{fm(C.bf, 0)}}}")
    t.append(r"\end{tikzpicture}")
    t.append(r"\caption{Corte transversal por un bulón (CAD, mm). La chapa R va del lado interior, entre las alas; el bulón entra desde afuera, con arandela bajo la cabeza, atraviesa P y el alma y rosca en R; la punta queda " + fm(-C.L_fuera, 1) + r"~mm dentro de R. La unión no tiene soldaduras.}\label{fig:corte}\end{figure}")
    return '\n'.join(t) + '\n'


def picto_grupo():
    """Diagrama de cuerpo libre del grupo de un lado: corte en la junta y fuerzas de los bulones."""
    s = 0.045
    t = [r"\begin{figure}[H]\centering\begin{tikzpicture}[x=%.3fcm,y=%.3fcm]" % (s, s)]
    t.append(r"\draw[chapa vista] (0,-35) rectangle (200,35);")
    t.append(r"\draw[eje] (0,-70) -- (0,90) node[above, rotulo]{junta};")
    for x in C.s_b:
        t.append(rf"\draw[sg/visible, fill=white] ({x},0) circle (11);")
    t.append(r"\draw[fuerza] (-12,-62) -- (-12,-5) node[pos=0, below, rotulo, sgFuerza]{$V_y$};")
    t.append(rf"\draw[eje gris] ({C.sc},-45) -- ({C.sc},45); \node[rotulo] at ({C.sc},-58) {{baricentro}};")
    t.append(rf"\draw[ext] ({C.sc},45) -- ({C.sc},80); \sgcotasimple{{0,75}}{{{C.sc},75}}{{$e = {fm(C.sc, 0)}$}}")
    for x, f in zip(C.s_b, [1 / C.n_b + C.sc * r / C.Sr2 for r in C.ri]):
        L = 45 * f
        t.append(rf"\draw[reaccion fina] ({x + 16},0) -- ({x + 16},{L:.1f}) node[{'above' if L > 0 else 'below'}, rotulo, fill=white]{{{fm(f, 3)}\,$V_y$}};")
    t.append(r"\end{tikzpicture}\caption{Grupo de bulones de un lado (método elástico): corte de la junta aplicado con la excentricidad $e$ y fuerza de cada bulón (en verde, por unidad de $V_y$). La suma iguala $V_y$ y el momento respecto del baricentro iguala $V_y\,e$.}\label{fig:grupo}\end{figure}")
    return '\n'.join(t) + '\n'


# ------------------------------------------------------------------ memoria
def escribir(L):
    R, J, J35, J2, J2_35, BR, DI, SC, SC35, FA = (L[k] for k in ('R', 'J', 'J35', 'J2', 'J2_35', 'BR', 'DI', 'SC', 'SC35', 'FA'))
    Pu, Pu35, rPu = L['Pu'], L['Pu35'], L['rPu']
    cic = C.B.ciclos()
    d = Doc('Empalme del riel HEB 120 (UA-4)', 'Unión central del puente recuperador: chapas BPJ-R y BPJ-P, 3 M20 10.9 por lado',
            'Empalme del riel BPJ (UA-4)', rev='0', fecha='15 de diciembre de 2026')
    d.pre = d.pre + '\\usepackage{shigley-tikz}\n'

    # ---------- filas del resumen
    filas = []      # (verificación, comb, dem, cap, dcr, dcr35, grupo)
    for k, v in R.items():
        if v['norma'] == 'AISC':
            filas.append((v['tit'], v['r'], v['o']['dem'], v['o']['cap'], v['o']['dcr'], v['dcr35'], 'A'))
    nomJ = {'b': 'J1.4(b)(1): bulón a corte', 'w': 'J1.4(b)(1): aplastamiento y desgarro del alma',
            'ch_apl': 'J1.4(b)(1): aplastamiento y desgarro de P y R', 'ch_tr': 'J1.4(b)(1): tracción de P y R',
            'ch_bs': 'J1.4(b)(1): bloque de corte de P y R', 'w_bs': 'J1.4(b)(1): bloque de corte del alma',
            'riel': 'J1.4(b)(1): sección neta del riel'}
    for k, v in J.items():
        filas.append((nomJ[k], rPu, v['dem'], v['cap'], v['dcr'], J35[k]['dcr'], 'A'))
    filas.append(('J1.4(b)(2): bulón, carga transversal del 2\\,\\%', rPu, f"{fm(J2['F'] / 1e3, 2)} kN",
                  f"{fm(min(J2['cv'], J2['ct']) / 1e3, 1)} kN", max(J2['dcr_v'], J2['dcr_t']), max(J2_35['dcr_v'], J2_35['dcr_t']), 'A'))
    filas.append(('Barrido de la rosca de la chapa R', None, f"{fm(BR['Fb'] / 1e3, 1)} kN", f"{fm(BR['Rstr'] / 1e3, 1)} kN", BR['dcr'], BR['dcr'], 'A'))
    udist = max(x[4] for x in DI if x[3] != 'igual')
    gmax = max(f[4] for f in filas)
    iso = [(v['tit'], v['r'], v['o']['dem'], v['o']['cap'], v['o']['dcr'], v['dcr35'], 'I') for v in R.values() if v['norma'] == 'ISO']
    fat = {('ch', None): 'Chapas P y R en la junta: tensión normal (W1)', ('tau', None): 'Chapas P y R en la junta: corte',
           ('alma', None): 'Alma del riel en los agujeros (W1)'}

    port = [(f[0], f[4], abs(f[4] - gmax) < 1e-12) for f in sorted(filas, key=lambda x: -x[4])[:8]]
    port += [('Control ISO 5049-1 (máximo)', max(f[4] for f in iso), False)]
    port += [('Fatiga ISO 5049-1 (máximo)', max(FA[(k, None)]['dcr'] for k in ('ch', 'tau', 'alma')), False)]
    sup = ('S-PN2 (posición con contrapeso de 40~kN), S-UA4-1 (extremos del riel aserrados a escuadra), '
           'S-UA4-2 (superficies de contacto limpias, clase A), S-UA4-3 (perfil básico de la rosca M20), '
           'S-UA4-4 (rosca de R en todo su espesor); interpretaciones I-UA4-1 a I-UA4-10 a aprobar.')
    d.portada(port, 'AISC 360-22 (rige); ISO 5049-1:1994 (control y fatiga)',
              'RISA V19\\_Roz (estática) y V19\\_V2 (fatiga), barras M641 y M643', 'STEP 10.03 del 7 dic 2026',
              'puente/uniones/UA4-empalme-BPJ/calc.py', sup)

    def A(x):
        if x.lstrip().startswith(('\\section', '\\subsection')):
            x = '\\needspace{14\\baselineskip}\n' + x
        d.add(x)
    # ---------- 1. objeto
    A(r"""\section{Objeto, alcance y revisiones}
Se verifica a resistencia estática y a fatiga el empalme del riel HEB 120 en la unión central desmontable del puente recuperador (UA-4). Hay dos empalmes iguales, uno por riel (modelo estructural: $x = 0$, $y = 2200$, $z = \pm750$~mm).

\begin{itemize}[nosep]
\item \textbf{Piezas:} chapa interior BPJ-R de 1~1/4$''$ (31,75~mm), F-36, roscada M20; chapa exterior BPJ-P de 3/8$''$ (9,53~mm), F-24; alma del HEB 120; 3 bulones M20$\times$50 10.9 EN~14399-4 (sistema HV) por lado.
\item \textbf{Funcionamiento:} los extremos de los dos rieles quedan a tope (contacto) y transmiten el axil y la flexión; las chapas y los bulones transmiten el corte y la torsión y mantienen los extremos alineados.
\item \textbf{Modos de falla:} contacto (descompresión y aplastamiento), bulón (corte, tracción, combinados, deslizamiento), aplastamiento y desgarro en cada chapa, chapas (corte, flexión, tracción, bloque de corte), sección neta del riel, barrido de rosca en R, separaciones y bordes, exigencias de AISC J1.4(b) y fatiga.
\item \textbf{Fuera del alcance:} el riel fuera de la zona del empalme (memoria de barras), las demás uniones de la unión central (UA-1 a UA-3) y el macizo de 2~1/4$''$.
\end{itemize}
\begin{figure}[H]\centering\includegraphics[width=0.62\linewidth]{vista.png}
\caption{Unión central alrededor del empalme del riel (STEP, cubo de 520~mm). BPJ-R y BPJ-P en el alma del HEB 120.}\end{figure}
\begin{table}[H]\centering\small\caption{Control de revisiones.}
\begin{tabular}{@{}llp{10cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 15 dic 2026 & Emisión.\\\bottomrule\end{tabular}\end{table}
""")
    # ---------- 2. normas
    A(r"""\section{Normas y criterios de cálculo}
\begin{table}[H]\centering\small\caption{Normas aplicadas.}
\begin{tabular}{@{}p{3.3cm}p{6.4cm}p{5.6cm}@{}}\toprule
Norma & Cláusulas & Uso\\\midrule
ANSI/AISC 360-22 & B4.3b, D3 (t.~D3.1), F11, H1-1b, J1.4(b), J3.1–J3.11 (t.~J3.1M, J3.2, J3.3M, J3.4M), J4.1–J4.3, J4.5, J6, J7, M2.6 & Rige: resistencias (LRFD)\\
ISO 5049-1:1994 & t.~5, §5.3, §6.3 (t.~12–16), §7.2.1, §7.3 (t.~18, t.~21, t.~24) & Control estático y fatiga (rige la fatiga)\\
IRAM-IAS U 500-503:2012 & t.~1 & F-36 de 16 a 40~mm\\
\bottomrule\end{tabular}\end{table}

\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo llevan el coeficiente $\nu$ de la ISO (caso I 1,5; II 1,33; III 1,2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$, con el uso sin $\phi$ y el factor de seguridad global limpio $n = \nu/U_0$. ISO: cargas sin $\nu$ contra su propio coeficiente ($\nu_T$, $\nu_a$) o tensión $\times\nu$ contra $R_{p0,2}$. \hfill\textit{Decisión interna D-65, D-66, D-97, D-98}
\item Esfuerzos del modelo estructural tal cual, en el extremo de la barra del riel que llega a la junta; cada chequeo con una sola combinación y posición del carro (la de mayor relación). \hfill\textit{Decisión interna D-46, D-68}
\item Estática con las corridas con rozamiento cinta--puente (V19\_Roz, LC 8--68 y 97--132); fatiga con V19\_V2, caso~I $\div\,1{,}5$. \hfill\textit{Decisión interna D-67, D-70}
\item Rieles a tope, sin luz entre extremos (STEP: los dos terminan en el mismo plano). \hfill\textit{Decisión interna D-14}
\item Bulones M20$\times$50 10.9 EN~14399-4 con arandela EN~14399-6, pretensados a $F = 155$~kN con apriete controlado (ISO 5049-1 t.~14, 610~N\,m). \hfill\textit{Decisión interna D-114, D-09}
\item Roscas: el barrido nunca se acepta; se verifica que el bulón rompa antes que la rosca de la chapa, con el área nominal. \hfill\textit{Decisión interna (criterio del subproyecto)}
\item La posición «Rueda izq. -- centro derecho» del modelo está corrida con contrapeso de 40~kN; se informa el resultado sin esa posición (DCR$_{35}$). \hfill\textit{Supuesto S-PN2}
\end{enumerate}

\textbf{Interpretaciones (a aprobar)}
\begin{enumerate}[nosep, label=I-UA4-\arabic*:, leftmargin=5.2em]
\item El contacto a tope transmite $N$, $M_y$ y $M_z$ mientras la sección no se descomprima (se verifica en cada combinación). Los bulones toman $V_y$, $V_z$ y $T$; el rozamiento entre los extremos se desprecia (lado seguro).
\item Se aplica AISC J1.4(b) (barra comprimida que no es columna). Se verifican las dos exigencias: (1) tracción del 50\,\% de $P_u$ y (2) carga transversal del 2\,\% de $P_u$, con la barra articulada entre los nudos del modelo vecinos a la junta ($x = \pm63$~mm).
\item Bulón 10.9 tomado como Group 150 de AISC (igual que en la unión cinta--puente, D-93), con roscas no excluidas de los dos planos de corte.
\item En el deslizamiento AISC (J3.9) se usa la precarga instalada $F = 155$~kN con $D_u = 1{,}00$ en lugar de $T_b = 179$~kN (t.~J3.1M) con $D_u = 1{,}13$.
\item El corte, el axil y la flexión en el plano se reparten entre P y R en proporción a su espesor (misma altura, mismas deformaciones); la flexión fuera del plano, en proporción a $t^3$ (chapas que flexan por separado).
\item Grupo de bulones por el método elástico, con el corte de la junta aplicado a la distancia $e$ del baricentro. La tracción por $V_z$ se toma con el giro alrededor del baricentro y la torsión con un par bulón--borde de chapa de brazo $h/2$.
\item Barrido: la resistencia del filete interior es $0{,}6F_u$ (AISC J4-4) sobre el área de corte nominal del perfil básico; largo de engrane: tramo del bulón dentro de R menos dos pasos.
\item Fatiga: metal base con agujeros de bulones de alta resistencia pretensados, caso W12 (curva W1); bordes de chapa cortados, W11 (curva W1). Se toma $\sigma_D$ de $\kappa = -1$ (mínimo de la curva, lado seguro) y la curva de Fe~360 también para R. El corte del metal base se compara con la curva de filetes de t.~24 (más baja que la del metal base).
\item Rotura por flexión de la sección neta (AISC J4.5): $M_n = F_u Z_{net}$, $\phi = 0{,}75$.
\item Largo de apriete para t.~15: $l_g = t^P + t^w + t_{ar}$.
\end{enumerate}
""")
    # ---------- 3. datos
    g = C
    A(r"""\section{Datos de entrada}
La geometría sale del STEP del CAD (7 dic 2026), medida sobre los sólidos (\texttt{step\_bpj.py} $\rightarrow$ \texttt{geometria.json}). Las cotas se dan desde la junta y desde los bordes de las piezas.
""")
    A(esquema())
    A(tabla('Pieza & Dato & Valor & Origen', [
        f"Chapa R & $t^R$, $h$, $L$ & {fm(g.tR, 2)}; {fm(g.hp, 0)}; {fm(g.Lp, 0)} mm & CAD",
        f"Chapa R & agujero roscado M20 (mecha) & $\\varnothing${fm(g.dhR, 1)} mm & CAD",
        f"Chapa P & $t^P$, $h$, $L$ & {fm(g.tP, 2)}; {fm(g.hp, 0)}; {fm(g.Lp, 0)} mm & CAD",
        f"Chapa P, alma & agujero $d_h$ & $\\varnothing${fm(g.dhP, 0)} mm & CAD; AISC t.~J3.3M",
        f"Riel HEB 120 & $h$, $b$, $t^w$, $t_f$, $r$ & {fm(g.hH, 0)}; {fm(g.bf, 0)}; {fm(g.tw, 1)}; {fm(g.tf, 0)}; {fm(g.r_f, 0)} mm & CAD",
        f"Riel HEB 120 & $A$, $S_z$, $S_y$ & {fm(g.A_H, 0)} mm²; {fm(g.Sz_H / 1e3, 1)}; {fm(g.Sy_H / 1e3, 1)} cm³ & Catálogo",
        f"Bulones & posición desde la junta $s_i$ & {', '.join(str(x) for x in g.s_b)} mm (cada lado) & CAD",
        f"Bulones & borde extremo $e_{{ext}}$, borde vertical $e_v$ & {fm(g.e_ext, 0)}; {fm(g.e_v, 0)} mm & CAD",
        f"Bulón & $d$, $A_b$, $A_s$ & 20; {fm(g.Ab, 1)}; {fm(g.As, 0)} mm² & ISO 5049-1 t.~14",
        f"Bulón & $F$ (precarga), $R_{{p0,2}}$, $R_m$ & 155 kN; 900; 1000--1200 MPa & ISO 5049-1 §6.3.1.3, t.~14",
        f"Bulón & $F_{{nt}}$, $F_{{nv}}$ (Group 150, N) & 780; 470 MPa & AISC t.~J3.2; I-UA4-3",
        f"Arandela & $t_{{ar}}$ & {fm(g.t_ar, 1)} mm & CAD",
    ], '@{}p{2.6cm}p{5.2cm}p{4.2cm}p{3.3cm}@{}', caption='Geometría y bulones.'))
    A(tabla('Pieza & Material & $F_y$ [MPa] & $F_u$ [MPa] & Origen', [
        f"Chapa P, alma del riel & F-24 & {fm(g.FyP, 0)} & {fm(g.FuP, 0)} & Decisión interna D-94",
        f"Chapa R (31,75 mm) & F-36 & {fm(g.FyR, 0)} & {fm(g.FuR, 0)} & IRAM-IAS U 500-503 t.~1; D-94",
    ], '@{}p{4cm}p{2cm}ccp{5cm}@{}', caption='Materiales.'))
    # ---------- nomenclatura
    A(tabla('Símbolo & Unidad & Significado & Origen', [
        r"$N$, $V_y$, $V_z$, $T$, $M_y$, $M_z$ & kN, kN\,m & Esfuerzos del riel en la junta ($N>0$ compresión; $y$ vertical, $z$ lateral) & Modelo estructural",
        r"$\nu$ & --- & Coeficiente de la combinación (1,5 / 1,33 / 1,2) & ISO 5049-1 t.~5",
        r"$s_i$, $e$, $r_i$ & mm & Posición del bulón, excentricidad junta--baricentro, distancia al baricentro & CAD",
        r"$k_V$ & --- & Fuerza del bulón extremo por unidad de corte & Cálculo",
        r"$V_b$, $T_b$ & kN & Corte y tracción del bulón más cargado & Cálculo",
        r"$c_T$ & mm & Brazo del par bulón--borde para la torsión ($h/2$) & CAD; I-UA4-6",
        r"$t^P$, $t^R$, $t^w$ & mm & Espesor de la chapa P, de la chapa R y del alma & CAD",
        r"$h$, $L$, $d_h$ & mm & Altura y largo de las chapas; diámetro de agujero & CAD",
        r"$l_c$ & mm & Distancia libre al borde o al agujero vecino, en la dirección de la fuerza & AISC J3.11",
        r"$A_b$, $A_s$ & mm² & Área nominal del vástago; área resistente de la rosca & ISO 5049-1 t.~14",
        r"$F$ & kN & Precarga del bulón & ISO 5049-1 t.~14",
        r"$\mu$, $n_s$, $k_{sc}$, $D_u$ & --- & Rozamiento, planos de rozamiento, reducción por tracción, multiplicador de precarga & AISC J3.9, J3.10",
        r"$\nu_T$, $\nu_a$, $\phi_{el}$, $l_g$ & ---, mm & Seguridad al deslizamiento, a tracción, coeficiente de alargamiento, largo de apriete & ISO 5049-1 t.~13, §6.3.2, t.~15",
        r"$P_u$ & kN & Compresión requerida del riel (máximo de la estática) & Modelo estructural",
        r"$A_{SN}$, $L_e$ & mm²/mm, mm & Área de corte de la rosca interior por mm; largo de engrane & I-UA4-7",
        r"$U$, DCR & --- & Relación demanda/capacidad (con $\phi$) & Cálculo",
        r"$U_0$, $n$ & --- & Uso sin $\phi$; factor de seguridad global limpio $\nu/U_0$ & Decisión interna D-66",
        r"$\sigma_{\max}$, $\sigma_{otro}$, $\kappa$, $\sigma_D$, $\tau_D$ & MPa, --- & Tensión máxima de servicio, extremo opuesto, relación del ciclo y admisible de fatiga & ISO 5049-1 §7",
    ], '@{}p{3.6cm}p{1.6cm}p{7cm}p{3cm}@{}', caption='Nomenclatura.'))

    # ---------- 5. resumen
    def fila(f):
        v, r, dem, cap, u, u35, _ = f
        cm = f"{C.cname(r['pos'])}, LC {r['lc']}" if r else '---'
        t = f"\\textbf{{{v}}}" if abs(u - gmax) < 1e-12 else v
        return f"{t} & {cm} & {dem} & {cap} & {f2(u)} & {f2(u35)} & {estado(u)}"
    A(r"\section{Resumen de verificaciones}" + "\n" + r"\subsection{Resistencia estática (AISC 360-22, rige)}" + "\n")
    A(tabla('Verificación & Combinación & Demanda & Capacidad & DCR & DCR$_{35}$ & Estado',
            [fila(f) for f in sorted(filas, key=lambda x: -x[4])] + [f"Separaciones, bordes y agujeros (Sección~\\ref{{sec:dist}}) & --- & \\multicolumn{{4}}{{l}}{{todos los límites; relación máxima {f2(udist)}}} & {estado(udist)}"], '@{}p{4.9cm}p{2.7cm}rrccc@{}',
            caption='Resumen estático. DCR$_{35}$: sin la posición corrida con 40~kN (Supuesto S-PN2). En J1.4(b) la combinación es la de $P_u$.', size='footnotesize'))
    A(r"\subsection{Control ISO 5049-1}" + "\n")
    A(tabla('Verificación & Combinación & Demanda & Capacidad & DCR & DCR$_{35}$ & Estado', [fila(f) for f in iso],
            '@{}p{4.9cm}p{2.7cm}rrccc@{}', caption='Control lado a lado con la ISO 5049-1.', size='footnotesize'))
    A(r"\subsection{Fatiga (ISO 5049-1, rige)}" + "\n")
    ff = []
    for k, tit in fat.items():
        o = FA[k]; o35 = FA[(k[0], C.RCD)]
        ff.append(f"{tit} & {fm(o['smax'], 1)} & {fm(o['sotro'], 1)} & {f2(o['kap'])} & {fm(o['adm'], 1)} & {f2(o['dcr'])} & {f2(o35['dcr'])} & {estado(o['dcr'])}")
    ff.append(r"Bulones pretensados (§6.3) & \multicolumn{6}{l}{No requieren verificación a fatiga (ISO 5049-1 §7.3)} & \cumple")
    A(tabla(r'Punto (detalle) & $\sigma_{\max}$ & $\sigma_{otro}$ & $\kappa$ & adm. & DCR & DCR$_{35}$ & Estado', ff,
            '@{}p{5.6cm}rrrrccc@{}', caption='Resumen de fatiga (servicio, MPa).', size='footnotesize'))
    # factores
    fr = []
    for k, v in R.items():
        o = v['o']
        if v['norma'] != 'AISC' or o.get('n') is None:
            continue
        fr.append(f"{v['tit']} & {f2(v['r']['nu'])} & {f2(o['phi'])} & {fm(o['dcr'], 3)} & {fm(o['U0'], 3)} & {f2(o['n'])}")
    for k, v in R.items():
        if v['norma'] == 'ISO':
            fr.append(f"{v['tit']} & {f2(v['r']['nu'])} & --- & {fm(v['o']['dcr'], 3)} & --- & {f2(v['o']['n'])}")
    A(tabla(r'Verificación & $\nu$ & $\phi$ & $U$ & $U_0$ & $n$', fr, '@{}p{8cm}ccccc@{}',
            caption='Desglose de factores (Decisión interna D-66): $U$ con $\\phi$, $U_0 = U\\phi$ sin $\\phi$, $n = \\nu/U_0$ (ISO: resistencia sin dividir sobre carga sin $\\nu$).', size='footnotesize'))
    A(r"La verificación que gobierna es \textbf{" + max(filas, key=lambda x: x[4])[0] + r"}, con DCR " + f2(gmax) + r". La unión verifica todos los modos de falla.\par" + "\n")

    # ---------- 6. demanda
    A(r"""\section{Demanda}\label{sec:dem}
Los esfuerzos salen del reporte del modelo estructural: fuerzas del extremo J de las barras del riel que terminan en la junta (M641 en $z = -750$ y M643 en $z = +750$; ejes locales $x$ a lo largo del puente, $y$ vertical, $z$ lateral). Se recorren las 7 posiciones del carro, las dos barras y todas las combinaciones de la estática; cada chequeo informa la de mayor relación.

\begin{itemize}[nosep]
\item \textbf{Contacto:} $N$ es de compresión en todas las combinaciones (mínimo """ + fm(min(r['N'] for r in L['recs']), 1) + r"""~kN). $N$, $M_y$ y $M_z$ pasan por el contacto (I-UA4-1).
\item \textbf{Bulones:} $V_y$, $V_z$ y $T$ pasan por las chapas y los bulones de cada lado; el grupo se resuelve por el método elástico (I-UA4-6).
\item \textbf{J1.4(b):} $P_u$ = mayor compresión del riel en la estática: """ + fm(Pu / 1e3, 1) + r"~kN (" + C.cname(rPu['pos']) + f", LC {rPu['lc']}, {rPu['m']}); sin la posición de 40~kN: " + fm(Pu35 / 1e3, 1) + r"""~kN.
\item \textbf{Fatiga:} las mismas magnitudes con el caso~I de V19\_V2 $\div\,1{,}5$; el alma del riel con las estaciones del modelo que encierran cada agujero (Supuesto S-PN1).
\end{itemize}
""")
    A(picto_grupo())
    A(paso('Fuerza del bulón más cargado por unidad de corte', al(
        f"e = \\frac{{\\Sigma s_i}}{{n_b}} = \\frac{{35 + 95 + 155}}{{3}} = {fm(C.sc, 0)}\\mm,\\quad r_i = s_i - e = -60;\\ 0;\\ 60\\mm,\\quad \\Sigma r_i^2 = {fm(C.Sr2, 0)}\\mmc",
        f"k_V = \\frac{{1}}{{n_b}} + \\frac{{e\\,r_{{\\max}}}}{{\\Sigma r_i^2}} = \\frac{{1}}{{3}} + \\frac{{{fm(C.sc, 0)}\\cdot60}}{{{fm(C.Sr2, 0)}}} = \\boxed{{{fm(C.kV, 3)}}}"),
        'Interpretación I-UA4-6', 'Corte directo repartido por igual más el momento $V\\,e$ repartido según la distancia al baricentro.'))
    A(paso('Control de equilibrio', al(
        f"\\Sigma F_i = {' + '.join(fm(x, 3) for x in C_fv(L))} = {fm(sum(C_fv(L)), 3)}\\,V,\\quad \\Sigma F_i r_i = {fm(sum(f * r for f, r in zip(C_fv(L), C.ri)), 1)}\\,V = e\\,V"),
        'Cálculo', 'La suma de las fuerzas de los bulones iguala el corte y su momento respecto del baricentro iguala $V\\,e$.'))
    gk = ['desc', 'corte', 'desliz', 'apl_P', 'ch_m', 'iso_ch']
    rows = []
    for k in gk:
        r = R[k]['r']
        rows.append(f"{R[k]['tit']} & {C.cname(r['pos'])}, LC {r['lc']}, {r['m']} & {fm(r['N'], 1)} & {fm(r['Vy'], 2)} & {fm(r['Vz'], 2)} & {fm(r['T'], 3)} & {fm(r['My'], 3)} & {fm(r['Mz'], 3)}")
    A(tabla(r'Chequeo & Combinación & $N$ & $V_y$ & $V_z$ & $T$ & $M_y$ & $M_z$', rows, '@{}p{3.6cm}p{3.6cm}rrrrrr@{}',
            caption='Esfuerzos del riel en la junta de las combinaciones que gobiernan (kN, kN\\,m; $\\times\\nu$).', size='scriptsize'))

    # ---------- 7. verificaciones
    A(r"\section{Verificaciones de resistencia}" + "\n")
    for k, v in R.items():
        if v['norma'] != 'AISC':
            continue
        o = v['o']
        A(chequeo(v['tit'], C.comb(v['r']), o['dem'], o['cap'], o['dcr']))
        A(pasos(o['pasos']))
    A(r"\subsection{Exigencias de AISC 360-22 J1.4(b): barra comprimida con junta a tope}" + "\n")
    A(r"La exigencia (1) pide que las chapas y los bulones resistan una tracción igual al 50\,\% de $P_u$; la (2), el momento y el corte de una carga transversal del 2\,\% de $P_u$ en la junta, con la barra articulada. Se verifican las dos." + "\n")
    A(paso('Tracción requerida', al(f"0{{,}}5P_u = 0{{,}}5\\cdot{fm(Pu / 1e3, 1)} = \\boxed{{{fm(0.5 * Pu / 1e3, 1)}\\kN}}"), 'AISC 360-22 J1.4(b)(1)', 'Mitad de la mayor compresión del riel en la estática.'))
    for k, v in J.items():
        A(chequeo(nomJ[k], C.comb(rPu), v['dem'], v['cap'], v['dcr']))
        A(pasos(v['pasos']))
    A(chequeo('J1.4(b)(2): bulón, carga transversal del 2\\,\\%', C.comb(rPu), f"{fm(J2['F'] / 1e3, 2)} kN", f"{fm(min(J2['cv'], J2['ct']) / 1e3, 1)} kN", max(J2['dcr_v'], J2['dcr_t'])))
    A(paso('Carga transversal, corte y momento en la junta', al(
        f"H = 0{{,}}02P_u = {fm(J2['H'] / 1e3, 2)}\\kN,\\quad L = {fm(J2['L'], 0)}\\mm\\ (\\text{{nudos }} x = \\pm63)",
        f"V = H/2 = {fm(J2['V'] / 1e3, 2)}\\kN,\\quad M = HL/4 = {fm(J2['M'] / 1e6, 4)}\\kNm"), 'AISC 360-22 J1.4(b)(2); Interpretación I-UA4-2', 'Barra articulada entre los nudos vecinos, carga en la junta.'))
    A(paso('Bulón más cargado', al(
        f"F_b = \\frac{{V}}{{n_b}} + \\frac{{(M + V e)\\,r_{{\\max}}}}{{\\Sigma r_i^2}} = \\boxed{{{fm(J2['F'] / 1e3, 2)}\\kN}}",
        f"U_V = \\frac{{F_b}}{{\\phi F_{{nv}}A_b n_s}} = {fm(J2['dcr_v'], 3)},\\quad U_T = \\frac{{F_b}}{{\\phi F_{{nt}}A_b}} = \\boxed{{{fm(J2['dcr_t'], 3)}}}"),
        'AISC 360-22 J3.7', 'La carga vertical da corte en el bulón; la lateral, tracción (se toma la mayor de las dos relaciones).'))
    # barrido
    A(r"\subsection{Rosca de la chapa R}" + "\n")
    A(chequeo('Barrido de la rosca de la chapa R', 'Jerarquía (sin combinación)', f"{fm(BR['Fb'] / 1e3, 1)} kN", f"{fm(BR['Rstr'] / 1e3, 1)} kN", BR['dcr']))
    A(paso('Área de corte de la rosca interior', al(
        f"A_{{SN}} = \\pi d\\,\\tfrac{{7}}{{8}} = \\pi\\cdot20\\cdot0{{,}}875 = \\boxed{{{fm(BR['ASN'], 2)}\\mmc/\\mathrm{{mm}}}}"),
        'Supuesto S-UA4-3; Interpretación I-UA4-7', 'En el diámetro nominal, el filete de la chapa ocupa 7/8 del paso (la cresta del bulón ocupa P/8).'))
    A(paso('Largo de engrane', al(f"L_e = t^R - {fm(-C.L_fuera, 2)} - 2P = {fm(C.tR, 2)} - {fm(-C.L_fuera, 2)} - 2\\cdot{fm(C.P_rosca, 1)} = \\boxed{{{fm(BR['Le'], 2)}\\mm}}"),
           'CAD; Supuesto S-UA4-4', 'La punta del M20$\\times$50 queda dentro de R; se descuenta un paso de entrada y uno de punta.'))
    A(paso('Resistencia al barrido y jerarquía', al(
        f"R_{{str}} = 0{{,}}6F_u^R A_{{SN}} L_e = 0{{,}}6\\cdot{fm(C.FuR, 0)}\\cdot{fm(BR['ASN'], 2)}\\cdot{fm(BR['Le'], 2)} = \\boxed{{{fm(BR['Rstr'] / 1e3, 1)}\\kN}}",
        f"F_{{bul}} = A_s R_{{m,\\max}} = {fm(C.As, 0)}\\cdot{fm(C.Rm_max, 0)} = {fm(BR['Fb'] / 1e3, 1)}\\kN,\\quad U = \\frac{{F_{{bul}}}}{{R_{{str}}}} = \\boxed{{{fm(BR['dcr'], 3)}}}",
        f"\\text{{Apriete: }} \\frac{{F}}{{\\phi R_{{str}}}} = \\frac{{{fm(C.F_pre / 1e3, 0)}}}{{0{{,}}75\\cdot{fm(BR['Rstr'] / 1e3, 1)}}} = {fm(BR['u_ap'], 3)}"),
        'AISC 360-22 J4-4; ISO 5049-1 §6.3.1.3', 'El bulón, con su resistencia máxima, rompe antes que la rosca de la chapa: el barrido no es el modo de falla.'))
    # distancias
    A(r"\subsection{Separaciones, bordes y agujeros}\label{sec:dist}" + "\n")
    A(tabla('Dato & Valor & Límite & Tipo & Relación & Cláusula', [
        f"{n} & {fm(v, 1)} & {fm(l, 1)} & {dict(min='mín.', max='máx.', igual='normal')[tp]} & {f2(u) if tp != 'igual' else '---'} & AISC 360-22 {ref}" for n, v, l, tp, u, ref in DI],
        '@{}p{5.2cm}rrccl@{}', caption='Separaciones y bordes (mm). Relación: límite/valor para mínimos, valor/límite para máximos.'))
    # ISO control
    A(r"\section{Control ISO 5049-1}" + "\n")
    for k, v in R.items():
        if v['norma'] != 'ISO':
            continue
        o = v['o']
        A(chequeo(v['tit'], C.comb(v['r']), o['dem'], o['cap'], o['dcr']))
        A(pasos(o['pasos']))
    # fatiga
    A(r"\section{Verificación a fatiga}" + "\n")
    A(r"Clase de solicitación C: " + fm(cic['N'] / 1e6, 2) + r"$\cdot10^6$ ciclos ($> 6\cdot10^5$; ISO 5049-1 §7.2.1; Decisión interna D-TR9). Para cada punto se arma, para cada combinación del caso~I, la serie de tensiones de servicio en las 7 posiciones del carro (batch; rige la combinación de mayor DCR); el ciclo va del valor de mayor módulo al extremo opuesto de la misma serie: $\kappa = \sigma_{otro}/\sigma_{\max}$." + "\n")
    A(paso('Bulones', al(r"\text{Bulones de alta resistencia pretensados según §6.3: no requieren verificación a fatiga.}"), 'ISO 5049-1 §7.3', ''))
    A(paso('Tensión admisible del metal base con agujeros', al(
        f"\\text{{W12 / W11}} \\rightarrow \\text{{curva W1, clase C, Fe 360}}:\\ \\sigma_D(\\kappa = -1) = \\boxed{{{fm(C.SD_W1, 0)}\\MPa}}"),
        'ISO 5049-1 t.18 (W11, W12), t.21; Interpretación I-UA4-8', 'Valor mínimo de la curva, usado para cualquier $\\kappa$ (las curvas crecen con $\\kappa$).'))
    for k, tit in fat.items():
        o = FA[k]
        if k[0] == 'ch':
            exp = 'Esquina de la sección en la junta: flexión en el plano (reparto por espesor) más flexión fuera del plano (reparto por $t^3$).'
            eq = [f"\\sigma = \\pm\\frac{{V_y e}}{{S^P + S^R}} \\pm \\frac{{M_{{op}}^{{i}}}}{{h (t^i)^2/6}}:\\ \\sigma_{{\\max}} = {fm(o['smax'], 1)},\\ \\sigma_{{otro}} = {fm(o['sotro'], 1)}\\MPa,\\ \\kappa = {f2(o['kap'])}",
                  f"U = \\frac{{|\\sigma_{{\\max}}|}}{{\\sigma_D}} = \\frac{{{fm(abs(o['smax']), 1)}}}{{{fm(o['adm'], 1)}}} = \\boxed{{{fm(o['dcr'], 3)}}}"]
            ref = 'ISO 5049-1 §7.3, t.21'
        elif k[0] == 'tau':
            exp = 'Corte medio de la chapa en la junta más el corte de la torsión; admisible de t.~24 (curva de filetes, Fe 360).'
            eq = [f"\\tau_{{\\max}} = {fm(o['smax'], 1)},\\ \\tau_{{otro}} = {fm(o['sotro'], 1)}\\MPa,\\ \\kappa = {f2(o['kap'])},\\ \\tau_D = {fm(o['adm'], 1)}\\MPa",
                  f"U = \\frac{{|\\tau_{{\\max}}|}}{{\\tau_D}} = \\boxed{{{fm(o['dcr'], 3)}}}"]
            ref = 'ISO 5049-1 §7.3, t.24; Interpretación I-UA4-8'
        else:
            exp = 'Borde del agujero en el eje del alma: axil sobre la sección neta más la flexión de los dos ejes en el borde del agujero.'
            eq = [f"\\sigma = -\\frac{{N}}{{A - d_h t^w}} - \\frac{{|M_z|\\,d_h/2}}{{I_z}} - \\frac{{|M_y|\\,t^w/2}}{{I_y}}:\\ \\sigma_{{\\max}} = {fm(o['smax'], 1)},\\ \\sigma_{{otro}} = {fm(o['sotro'], 1)}\\MPa,\\ \\kappa = {f2(o['kap'])}",
                  f"U = \\frac{{|\\sigma_{{\\max}}|}}{{\\sigma_D}} = \\frac{{{fm(abs(o['smax']), 1)}}}{{{fm(o['adm'], 1)}}} = \\boxed{{{fm(o['dcr'], 3)}}}"]
            ref = 'ISO 5049-1 §7.3, t.21; Supuesto S-PN1'
        A(chequeo(tit, 'Caso I de V19\\_V2 $\\div\\,1{,}5$, 7 posiciones', f"{fm(abs(o['smax']), 1)} MPa", f"{fm(o['adm'], 1)} MPa", o['dcr']))
        A(paso('Ciclo y relación', al(*eq), ref, exp))

    # control sin contacto
    A(r"""\section{Control informativo: riel sin contacto}
No es un caso de diseño: los rieles van a tope (Decisión interna D-14) y la exigencia de robustez de la norma para una junta a tope es J1.4(b), ya verificada. Se informa qué pasaría si toda la compresión del riel pasara por los bulones de un lado, con la combinación de mayor $N$.
""")
    A(tabla('Modo & DCR & DCR$_{35}$ & Estado', [
        f"Bulón: corte (AISC J3.7) & {f2(SC['corte'])} & {f2(SC35['corte'])} & {estado(SC['corte'])}",
        f"Aplastamiento del alma, grupo (AISC J3.11a) & {f2(SC['apl'])} & {f2(SC35['apl'])} & {estado(SC['apl'])}",
        f"Deslizamiento (AISC J3.9) & {f2(SC['desl'])} & {f2(SC35['desl'])} & {estado(SC['desl'])}",
        f"Rozamiento (ISO 5049-1 §6.3.1) & {f2(SC['iso'])} & {f2(SC35['iso'])} & {estado(SC['iso'])}",
    ], '@{}p{7cm}ccc@{}', caption=f"Control sin contacto: $N = {fm(SC['N'] / 1e3, 1)}$~kN ({C.cname(SC['r']['pos'])}, LC {SC['r']['lc']}). El contacto a tope es condición de diseño."))

    # supuestos
    A(r"""\section{Supuestos vigentes}\label{sec:sup}
\begin{table}[H]\centering\small\caption{Supuestos vigentes.}
\begin{tabular}{@{}lp{9.2cm}p{4.4cm}@{}}\toprule ID & Supuesto & Estado\\\midrule
S-PN1 & Tensión del riel junto a un agujero: las dos estaciones del modelo que lo encierran, sin interpolar & Vigente (subproyecto)\\
S-PN2 & La posición «Rueda izq. -- centro derecho» tiene contrapeso de 40~kN; se informa DCR$_{35}$ sin ella & Vigente (subproyecto)\\
S-UA4-1 & Extremos de los rieles preparados por aserrado o fresado, a escuadra, en contacto pleno (AISC M2.6); debe figurar en el plano & A verificar\\
S-UA4-2 & Superficies de rozamiento limpias de pintura, aceite y óxido suelto: clase A ($\mu = 0{,}30$, AISC J3.9) y «simplemente preparadas» (ISO t.~12) & A verificar\\
S-UA4-3 & Perfil básico de la rosca métrica M20$\times$2,5 (filete interior de 7/8 del paso en el diámetro nominal); la norma de la rosca no se leyó & A verificar\\
S-UA4-4 & Rosca de R en todo su espesor, sin avellanado mayor que un paso (el STEP modela el agujero de mecha $\varnothing$17,5 pasante) & A verificar con el plano\\
\bottomrule\end{tabular}\end{table}
""")
    rc, err = d.compilar(SAL, NOMBRE)
    print('pdflatex', rc, err[:5])
    pdf = SAL / f'{NOMBRE}.pdf'
    if pdf.exists() and PDF_DEST.parent.exists():
        PDF_DEST.mkdir(parents=True, exist_ok=True)
        shutil.copy(pdf, PDF_DEST / pdf.name)
        print('copiado a', PDF_DEST / pdf.name)


def C_fv(L):
    return L['fv']
