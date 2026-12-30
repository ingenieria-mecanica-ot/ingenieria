"""Memoria en formato C del empalme del riel (UA-4). La llama calc.py con sus resultados."""
import shutil
from pathlib import Path
import calc as C
import dibujos as G_
import math
from doc import Doc, fm, al, paso, chequeo, tabla, estado

AQUI = Path(__file__).resolve().parent
SAL = AQUI / 'salida'
NOMBRE = 'memoria-UA4-empalme-BPJ'
PDF_DEST = Path('/mnt/project-files/scrapper/memorias-puente')


def f2(x):
    return fm(x, 2)


def pasos(lst, figs=None):
    """figs: {comienzo del título: función que dibuja}. Cada paso toma la primera que coincide."""
    f = lambda t: next((g() for k, g in (figs or {}).items() if t.startswith(k)), None)
    return ''.join(paso(t, al(*eq), ref, exp, f(t)) for t, exp, eq, ref in lst)


def figuras(o, r):
    """Esquema de cada paso de la verificación o con la combinación r."""
    Vb, Tb = C.fuerzas_bulon(r)[:2]; Vy = abs(r['Vy']) * 1e3; s0 = r['N'] * 1e3 / C.A_H; sm = abs(r['Mz']) * 1e6 / C.Sz_H + abs(r['My']) * 1e6 / C.Sy_H
    d = {'Fuerzas del bulón más cargado': lambda: G_.cuerpo_libre(Vy, 5.0),
         'Tensión media de contacto': lambda: G_.contacto(s0, sm), 'Tensión máxima de contacto': lambda: G_.contacto(s0, sm),
         'Resistencia al corte': lambda: G_.corte_bulon(Vb), 'Resistencia a tracción': lambda: G_.traccion_bulon(Tb), 'Resistencia a la tracción': lambda: G_.traccion_bulon(Tb),
         'Tensión de tracción modificada': lambda: G_.traccion_bulon(Tb), 'Resistencia al deslizamiento': lambda: G_.roza(Vb, C.Tp),
         'Aplastamiento y desgarro en alma': lambda: G_.desgarro(Vb, C.lim_web, C.lim_web - 11, 'alma'), 'Aplastamiento y desgarro en BPJ': lambda: G_.desgarro(Vb, C.e_v, C.e_v - 11, 'chapa'),
         'Fuerza transmisible': lambda: G_.roza(Vb / r['nu'], C.F_pre), 'Tracción adicional': lambda: G_.traccion_bulon(Tb / r['nu'])}
    for pz in 'PR':
        c = C.CH[pz]; V, Mip = C.chapa_esf(r, pz)[:2]
        d[f'Corte en la chapa {pz}'] = lambda V=V: G_.corte_chapa(V)
        d[f'Momentos en la chapa {pz}'] = lambda V=V: G_.esfuerzos(V)
        if o['pasos'][0][0] == f'Momentos en la chapa {pz}':          # chapa que gobierna
            d['Fluencia por flexión'] = lambda M=Mip, c=c: G_.flexion(M / (c['t'] * C.hp ** 2 / 6), c['Fy'])
            d['Rotura por flexión'] = lambda M=Mip, c=c: G_.flexion(M / (c['t'] * (C.hp ** 3 - (c['dh'] + 2) ** 3) / (6 * C.hp)), c['Fu'], True)
    return d


def figuras_j(T):
    s = C.s_b; h = C.hp / 2; r = C.dhP / 2; a = C.Lp / 2; TP = T * C.tP / C.SUMT
    bs = [((s[0], 0), (a, 0)), ((s[0], r), (s[0], h))]
    return {'Corte del bulón': lambda: G_.tirante(T, nom='J14 bulones'), 'Aplastamiento y desgarro del alma': lambda: G_.alma(T, [((x - r, g * r * .5), (x - r - (13 if i == 0 else 27), g * r * .5)) for i, x in enumerate(s) for g in (1, -1)], 'alma desgarro'),
            'Aplastamiento y desgarro de la chapa R': lambda: G_.tirante(T - TP, [((x + r, g * r * .5), (x + r + (30 if i == 2 else 34), g * r * .5)) for i, x in enumerate(s) for g in (1, -1)], 'chapa R desgarro'),
            'Aplastamiento y desgarro de la chapa': lambda: G_.tirante(TP, [((x + r, g * r * .5), (x + r + (30 if i == 2 else 34), g * r * .5)) for i, x in enumerate(s) for g in (1, -1)], 'chapa desgarro'),
            'Tracción de la chapa': lambda: G_.tirante(TP, [((s[0], -h), (s[0], -r)), ((s[0], r), (s[0], h))], 'chapa neta'), 'Bloque de corte de la chapa': lambda: G_.tirante(TP, bs, 'chapa bloque'),
            'Bloque de corte del alma': lambda: G_.alma(T, [((0, g * r), (s[-1] + r, g * r)) for g in (1, -1)], 'alma bloque'),
            'Sección neta del riel': lambda: G_.alma(T, [((s[-1], g * r), (s[-1], g * C.hH / 2)) for g in (1, -1)], 'riel neta')}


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
    t.append(r"\draw[eje] (0,-80) -- (0,150) node[above, rotulo] {junta (contacto a tope)};")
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
    t.append(rf"\node[rotulo pieza, anchor=east] at ({xr - 32},{C.hp / 2 - 8}) {{BPJ-R}};")
    t.append(rf"\node[rotulo pieza, anchor=west] at ({xa + 22},{C.hp / 2 - 8}) {{BPJ-P}};")
    t.append(rf"\node[rotulo pieza, anchor=west] at ({xa + 22},{-C.hp / 2 + 6}) {{M20 10.9}};")
    t.append(rf"\node[rotulo pieza] at (0,{hb_ + 29}) {{macizo}};")
    t.append(r"\node[rotulo, anchor=east] at (-64,-72) {interior}; \node[rotulo, anchor=west] at (64,-72) {exterior};")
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
    """Cuerpo libre de media chapa: corte en la junta y fuerzas de los bulones."""
    return (r"\begin{figure}[H]\centering " + G_.cuerpo_libre() + r"\caption{Cuerpo libre de media chapa (método elástico): el corte entra por la junta y los tres bulones lo equilibran en fuerza y en momento, por unidad de $V_y$. "
            r"El bulón más cargado es el más cercano a la junta.}\end{figure}" + '\n')


def escribir(L):
    R, J, J2, BR, DI, SC = (L[k] for k in ('R', 'J', 'J2', 'BR', 'DI', 'SC'))
    Pu, rPu = L['Pu'], L['rPu']
    d = Doc('Empalme del riel HEB 120 (UA-4)', 'Unión central del puente recuperador: chapas BPJ-R y BPJ-P, 3 M20 10.9 por lado',
            'Empalme del riel BPJ (UA-4)', rev='2')
    d.contenido = 'union, pieza, fatiga'
    d.pre = d.pre + '\\usepackage{shigley-tikz}\n'

    # ---------- filas del resumen
    filas = []      # (verificación, comb, dem, cap, dcr, grupo)
    for k, v in R.items():
        if v['norma'] == 'AISC':
            filas.append((v['tit'], v['r'], v['o']['dem'], v['o']['cap'], v['o']['dcr'], 'A'))
    nomJ = {'b': 'J1.4(b)(1): bulón a corte', 'w': 'J1.4(b)(1): aplastamiento y desgarro del alma',
            'ch_apl': 'J1.4(b)(1): aplastamiento y desgarro de P y R', 'ch_tr': 'J1.4(b)(1): tracción de P y R',
            'ch_bs': 'J1.4(b)(1): bloque de corte de P y R', 'w_bs': 'J1.4(b)(1): bloque de corte del alma',
            'riel': 'J1.4(b)(1): sección neta del riel'}
    for k, v in J.items():
        filas.append((nomJ[k], rPu, v['dem'], v['cap'], v['dcr'], 'A'))
    filas.append(('J1.4(b)(2): bulón, carga transversal del 2\\,\\%', rPu, f"{fm(J2['F'] / 1e3, 2)} kN",
                  f"{fm(min(J2['cv'], J2['ct']) / 1e3, 1)} kN", max(J2['dcr_v'], J2['dcr_t']), 'A'))
    filas.append(('Barrido de la rosca de la chapa R', None, f"{fm(BR['Fb'] / 1e3, 1)} kN", f"{fm(BR['Rstr'] / 1e3, 1)} kN", BR['dcr'], 'A'))
    udist = max(x[4] for x in DI if x[3] != 'igual')
    gmax = max(f[4] for f in filas)
    iso = [(v['tit'], v['r'], v['o']['dem'], v['o']['cap'], v['o']['dcr'], 'I') for v in R.values() if v['norma'] == 'ISO']

    port = [(f[0], f[4], abs(f[4] - gmax) < 1e-12) for f in sorted(filas, key=lambda x: -x[4])[:8]]
    port += [('Control ISO 5049-1 (máximo)', max(f[4] for f in iso), False)]
    sup = ('S-UA4-1 (extremos del riel aserrados a escuadra), '
           'S-UA4-2 (superficies de contacto limpias, clase A), S-UA4-3 (perfil básico de la rosca M20), '
           'S-UA4-4 (rosca de R en todo su espesor); interpretaciones I-UA4-1 a I-UA4-9 a aprobar.')
    d.portada(port, 'AISC 360-22 (rige); ISO 5049-1:1994 (cargas y control)',
              'RISA-3D V28, siete posiciones del carro, contrapeso 35~kN; barras M641 y M643', 'STEP 10.03 del 24 dic 2026',
              'puente/uniones/UA4-empalme-BPJ/calc.py', sup)

    def A(x):
        if x.lstrip().startswith(('\\section', '\\subsection')):
            x = '\\needspace{14\\baselineskip}\n' + x
        d.add(x)
    # ---------- 1. objeto
    A(r"""\section{Objeto, alcance y revisiones}
Se verifica a resistencia el empalme del riel HEB 120 en la unión central desmontable del puente recuperador (UA-4). Hay dos empalmes iguales, uno por riel (modelo estructural: $x = 0$, $y = 2200$, $z = \pm750$~mm).

\begin{itemize}[nosep]
\item \textbf{Piezas:} chapa interior BPJ-R de 1~1/4$''$ (31,75~mm), F-36, roscada M20; chapa exterior BPJ-P de 3/8$''$ (9,53~mm), F-24; alma del HEB 120; 3 bulones M20$\times$50 10.9 ISO~7412 por lado.
\item \textbf{Funcionamiento:} los extremos de los dos rieles quedan a tope (contacto) y transmiten el axil y la flexión; las chapas y los bulones transmiten el corte y la torsión y mantienen los extremos alineados.
\item \textbf{Modos de falla:} contacto (descompresión y aplastamiento), bulón (corte, tracción, combinados, deslizamiento), aplastamiento y desgarro en cada chapa, chapas (corte, flexión, tracción, bloque de corte), sección neta del riel, barrido de rosca en R, separaciones y bordes, exigencias de AISC J1.4(b).
\item \textbf{Fuera del alcance:} el riel fuera de la zona del empalme (memoria de barras), las demás uniones de la unión central (UA-1 a UA-3) y el macizo de 2~1/4$''$.
\end{itemize}
\begin{table}[H]\centering\small\caption{Control de revisiones.}
\begin{tabular}{@{}llp{10cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 15 dic 2026 & Emisión.\\
1 & 22 dic 2026 & Emisión con las corridas V23 del modelo estructural.\\
2 & 22 dic 2026 & Emisión con las interpretaciones de la norma numeradas.\\\bottomrule\end{tabular}\end{table}
""")
    # ---------- 2. normas
    A(r"""\section{Normas y criterios de cálculo}
\begin{table}[H]\centering\small\caption{Normas aplicadas.}
\begin{tabular}{@{}p{3.3cm}p{6.4cm}p{5.6cm}@{}}\toprule
Norma & Cláusulas & Uso\\\midrule
ANSI/AISC 360-22 & B4.3b, D3 (t.~D3.1), F11, H1-1b, J1.4(b), J3.1–J3.11 (t.~J3.1M, J3.2, J3.3M, J3.4M), J4.1–J4.3, J4.5, J6, J7, M2.6 & Rige: resistencias (LRFD)\\
ISO 5049-1:1994 & t.~5, §5.3, §6.3 (t.~12–16) & Cargas ($\nu$) y control estático\\
IRAM-IAS U 500-503:2012 & t.~1 & F-36 de 16 a 40~mm\\
\bottomrule\end{tabular}\end{table}

\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo llevan el coeficiente $\nu$ de la ISO (caso I 1,5; II 1,33; III 1,2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$, con el uso sin $\phi$ y el factor de seguridad global limpio $n = \nu/U_0$. ISO: cargas sin $\nu$ contra su propio coeficiente ($\nu_T$, $\nu_a$) o tensión $\times\nu$ contra $R_{p0,2}$. \hfill\textit{Decisión interna D-65, D-66, D-97, D-98}
\item Esfuerzos del modelo estructural tal cual, en el extremo de la barra del riel que llega a la junta; cada chequeo con una sola combinación y posición del carro (la de mayor relación). \hfill\textit{Decisión interna D-46, D-68}
\item Corridas V28 del modelo, con 7 posiciones del carro. Cada chequeo usa una sola corrida; se informa la que gobierna. \hfill\textit{Decisión interna D-CR46}
\item Rieles a tope, sin luz entre extremos (STEP: los dos terminan en el mismo plano). El contacto se garantiza en fabricación. \hfill\textit{Decisión interna D-14, D-116}
\item Rosca: la ISO 7412:1984 (t.~1) da 36~mm de rosca para M20; en el M20$\times$50 quedan 14~mm de caña o menos contra 20.0~mm de largo apretado, así que la caña no hace tope en la chapa roscada. La tabla empieza en 55~mm de largo: el M20$\times$50 se pide como especial, con esa misma rosca. \hfill\textit{Norma; Decisión interna D-137}
\item Bulones M20$\times$50 10.9 ISO~7412 con arandela ISO~7416, pretensados a $T_p = 179$~kN (AISC 360-22 t.~J3.1M) con apriete controlado. \hfill\textit{Decisión interna D-114, D-126}
\item Roscas: el barrido nunca se acepta; se verifica que el bulón rompa antes que la rosca de la chapa, con el área nominal. \hfill\textit{Decisión interna (criterio del subproyecto)}
\end{enumerate}

\textbf{Interpretaciones (a aprobar)}
\begin{enumerate}[nosep, label=I-UA4-\arabic*:, leftmargin=5.2em]
\item El contacto a tope transmite $N$, $M_y$ y $M_z$ mientras la sección no se descomprima (se verifica en cada combinación). Los bulones toman $V_y$, $V_z$ y $T$; el rozamiento entre los extremos se desprecia (lado seguro).
\item Se aplica AISC J1.4(b) (barra comprimida que no es columna). Se verifican las dos exigencias: (1) tracción del 50\,\% de $P_u$ y (2) carga transversal del 2\,\% de $P_u$, con la barra articulada entre los nudos del modelo vecinos a la junta ($x = \pm63$~mm).
\item Bulón 10.9 tomado como Group 150 de AISC (igual que en la unión cinta--puente, D-93), con roscas no excluidas de los dos planos de corte.
\item El control ISO conserva su fuerza de cálculo $F = 155$~kN (t.~14), con el bulón pretensado a 179~kN.
\item El corte, el axil y la flexión en el plano se reparten entre P y R en proporción a su espesor (misma altura, mismas deformaciones); la flexión fuera del plano, en proporción a $t^3$ (chapas que flexan por separado).
\item Grupo de bulones por el método elástico, con el corte de la junta aplicado a la distancia $e$ del baricentro. La tracción por $V_z$ se toma con el giro alrededor del baricentro y la torsión con un par bulón--borde de chapa de brazo $h/2$.
\item Barrido: la resistencia del filete interior es $0{,}6F_u$ (AISC J4-4) sobre el área de corte nominal del perfil básico; largo de engrane: tramo del bulón dentro de R menos dos pasos.
\item Rotura por flexión de la sección neta (AISC J4.5): $M_n = F_u Z_{net}$, $\phi = 0{,}75$.
\item Largo de apriete para t.~15: $l_g = t^P + t^w + t_{ar}$.
\end{enumerate}
""")
    # ---------- 3. datos
    g = C
    A(r"""\section{Datos de entrada}
La geometría sale del STEP del CAD (24 dic 2026), medida sobre los sólidos (\texttt{step\_bpj.py} $\rightarrow$ \texttt{geometria.json}). Las cotas se dan desde la junta y desde los bordes de las piezas.
""")
    A(G_.registrar('figura-vistas', esquema()))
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
        f"Bulón & $T_p$ (pretensado) & 179 kN & AISC t.~J3.1M; Decisión interna D-126",
        f"Bulón & $F$ (control ISO), $R_{{p0,2}}$, $R_m$ & 155 kN; 900; 1000--1200 MPa & ISO 5049-1 §6.3.1.3, t.~14",
        f"Bulón & $F_{{nt}}$, $F_{{nv}}$ (Group 150, N) & 780; 470 MPa & AISC t.~J3.2; I-UA4-3",
        f"Arandela & $t_{{ar}}$ & {fm(g.t_ar, 1)} mm & CAD",
    ], '@{}p{2.6cm}p{5.2cm}p{4.2cm}p{3.3cm}@{}', caption='Geometría y bulones.'))
    A(tabla('Pieza & Material & $F_y$ [MPa] & $F_u$ [MPa] & Origen', [
        f"Chapa P, alma del riel & F-24 & {fm(g.FyP, 0)} & {fm(g.FuP, 0)} & Decisión interna D-94",
        f"Chapa R (31,75 mm) & F-36 & {fm(g.FyR, 0)} & {fm(g.FuR, 0)} & IRAM-IAS U 500-503 t.~1; D-94",
    ], '@{}p{4cm}p{2cm}ccp{5cm}@{}', caption='Materiales.'))
    # ---------- nomenclatura
    A(r"\section{Nomenclatura}" + "\n" + tabla('Símbolo & Unidad & Significado & Origen', [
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
        r"$T_p$, $F$ & kN & Pretensado mínimo del bulón; fuerza de cálculo del control ISO & AISC t.~J3.1M; ISO 5049-1 t.~14",
        r"$\mu$, $n_s$, $k_{sc}$, $D_u$ & --- & Rozamiento, planos de rozamiento, reducción por tracción, relación entre el pretensado medio y el mínimo (1,13) & AISC J3.9, J3.10",
        r"$\nu_T$, $\nu_a$, $\phi_{el}$, $l_g$ & ---, mm & Seguridad al deslizamiento, a tracción, coeficiente de alargamiento, largo de apriete & ISO 5049-1 t.~13, §6.3.2, t.~15",
        r"$P_u$ & kN & Compresión requerida del riel (máximo de la estática) & Modelo estructural",
        r"$A_{SN}$, $L_e$ & mm²/mm, mm & Área de corte de la rosca interior por mm; largo de engrane & I-UA4-7",
        r"$U$, DCR & --- & Relación demanda/capacidad (con $\phi$) & Cálculo",
        r"$U_0$, $n$ & --- & Uso sin $\phi$; factor de seguridad global limpio $\nu/U_0$ & Decisión interna D-66",
    ], '@{}p{3.6cm}p{1.6cm}p{7cm}p{3cm}@{}', caption='Nomenclatura.'))

    # ---------- 5. resumen
    def fila(f):
        v, r, dem, cap, u, _ = f
        cm = f"{C.cname(r['pos'])}, LC {r['lc']}" if r else '---'
        t = f"\\textbf{{{v}}}" if abs(u - gmax) < 1e-12 else v
        return f"{t} & {cm} & {dem} & {cap} & {f2(u)} & {estado(u)}"
    A(r"\section{Resumen de verificaciones}" + "\n" + r"\subsection{Resistencia estática (AISC 360-22, rige)}" + "\n")
    A(tabla('Verificación & Combinación & Demanda & Capacidad & DCR & Estado',
            [fila(f) for f in sorted(filas, key=lambda x: -x[4])] + [f"Separaciones, bordes y agujeros (Sección~\\ref{{sec:dist}}) & --- & \\multicolumn{{3}}{{l}}{{todos los límites; relación máxima {f2(udist)}}} & {estado(udist)}"], '@{}p{4.9cm}p{3.6cm}rrcc@{}',
            caption='Resumen estático. En J1.4(b) la combinación es la de $P_u$.', size='footnotesize'))
    A(r"\subsection{Control ISO 5049-1}" + "\n")
    A(tabla('Verificación & Combinación & Demanda & Capacidad & DCR & Estado', [fila(f) for f in iso],
            '@{}p{4.9cm}p{3.6cm}rrcc@{}', caption='Control lado a lado con la ISO 5049-1.', size='footnotesize'))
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
\item \textbf{J1.4(b):} $P_u$ = mayor compresión del riel en la estática: """ + fm(Pu / 1e3, 1) + r"~kN (" + C.cname(rPu['pos']) + f", LC {rPu['lc']}, {rPu['m']})." + r"""
\end{itemize}
""")
    A(picto_grupo())
    A(paso('Fuerza del bulón más cargado por unidad de corte', al(
        f"e = \\frac{{\\Sigma s_i}}{{n_b}} = \\frac{{35 + 95 + 155}}{{3}} = {fm(C.sc, 0)}\\mm,\\quad r_i = s_i - e = -60;\\ 0;\\ 60\\mm,\\quad \\Sigma r_i^2 = {fm(C.Sr2, 0)}\\mmc",
        f"k_V = \\frac{{1}}{{n_b}} + \\frac{{e\\,r_{{\\max}}}}{{\\Sigma r_i^2}} = \\frac{{1}}{{3}} + \\frac{{{fm(C.sc, 0)}\\cdot60}}{{{fm(C.Sr2, 0)}}} = \\boxed{{{fm(C.kV, 3)}}}"),
        'Interpretación I-UA4-6', 'Bulón más cercano a la junta: corte directo repartido por igual más el momento $V\\,e$ repartido según la distancia al baricentro.'))
    A(paso('Control de equilibrio', al(
        f"\\Sigma F_i = {' + '.join(fm(x, 3) for x in C_fv(L)).replace('+ -', '- ')} = {fm(sum(C_fv(L)), 3)}\\,V,\\quad \\Sigma F_i r_i = {fm(sum(f * r for f, r in zip(C_fv(L), C.ri)), 1)}\\,V = -e\\,V"),
        'Cálculo', 'La suma de las fuerzas de los bulones iguala el corte y su momento respecto del baricentro iguala $V\\,e$.'))
    gk = ['desc', 'corte', 'desliz', 'apl_P', 'ch_m', 'iso_ch']
    rows = []
    for k in gk:
        r = R[k]['r']
        rows.append(f"{R[k]['tit']} & {C.cname(r['pos'])}, LC {r['lc']}, {r['m']} & {fm(r['N'], 1)} & {fm(r['Vy'], 2)} & {fm(r['Vz'], 2)} & {fm(r['T'], 3)} & {fm(r['My'], 3)} & {fm(r['Mz'], 3)}")
    A(tabla(r'Chequeo & Combinación & $N$ & $V_y$ & $V_z$ & $T$ & $M_y$ & $M_z$', rows, '@{}p{3.6cm}p{3.6cm}rrrrrr@{}',
            caption='Esfuerzos del riel en la junta de las combinaciones que gobiernan (kN, kN\\,m; $\\times\\nu$).', size='scriptsize'))

    # ---------- 7. verificaciones
    A(r"\needspace{26\baselineskip}\section{Verificaciones de resistencia}" + "\n")
    for k, v in R.items():
        if v['norma'] != 'AISC':
            continue
        o = v['o']
        A(chequeo(v['tit'], C.comb(v['r']), o['dem'], o['cap'], o['dcr']))
        A(pasos(o['pasos'], figuras(o, v['r'])))
    A(r"\subsection{Exigencias de AISC 360-22 J1.4(b): barra comprimida con junta a tope}" + "\n")
    A(r"La exigencia (1) pide que las chapas y los bulones resistan una tracción igual al 50\,\% de $P_u$; la (2), el momento y el corte de una carga transversal del 2\,\% de $P_u$ en la junta, con la barra articulada. Se verifican las dos." + "\n")
    A(paso('Tracción requerida', al(f"0{{,}}5P_u = 0{{,}}5\\cdot{fm(Pu / 1e3, 1)} = \\boxed{{{fm(0.5 * Pu / 1e3, 1)}\\kN}}"), 'AISC 360-22 J1.4(b)(1)', 'Mitad de la mayor compresión del riel en la estática.'))
    for k, v in J.items():
        A(chequeo(nomJ[k], C.comb(rPu), v['dem'], v['cap'], v['dcr']))
        A(pasos(v['pasos'], figuras_j(0.5 * Pu)))
    A(chequeo('J1.4(b)(2): bulón, carga transversal del 2\\,\\%', C.comb(rPu), f"{fm(J2['F'] / 1e3, 2)} kN", f"{fm(min(J2['cv'], J2['ct']) / 1e3, 1)} kN", max(J2['dcr_v'], J2['dcr_t'])))
    A(paso('Carga transversal, corte y momento en la junta', al(
        f"H = 0{{,}}02P_u = {fm(J2['H'] / 1e3, 2)}\\kN,\\quad L = {fm(J2['L'], 0)}\\mm\\ (\\text{{nudos }} x = \\pm63)",
        f"V = H/2 = {fm(J2['V'] / 1e3, 2)}\\kN,\\quad M = HL/4 = {fm(J2['M'] / 1e6, 4)}\\kNm"), 'AISC 360-22 J1.4(b)(2); Interpretación I-UA4-2', 'Barra articulada entre los nudos vecinos, carga en la junta.', G_.transversal(J2['H'])))
    A(paso('Bulón más cargado', al(
        f"F_b = \\frac{{V}}{{n_b}} + \\frac{{(M + V e)\\,r_{{\\max}}}}{{\\Sigma r_i^2}} = \\boxed{{{fm(J2['F'] / 1e3, 2)}\\kN}}",
        f"U_V = \\frac{{F_b}}{{\\phi F_{{nv}}A_b n_s}} = {fm(J2['dcr_v'], 3)},\\quad U_T = \\frac{{F_b}}{{\\phi F_{{nt}}A_b}} = \\boxed{{{fm(J2['dcr_t'], 3)}}}"),
        'AISC 360-22 J3.7', 'La carga vertical da corte en el bulón; la lateral, tracción (se toma la mayor de las dos relaciones).'))
    # barrido
    A(r"\subsection{Rosca de la chapa R}" + "\n")
    A(chequeo('Barrido de la rosca de la chapa R', 'Jerarquía (sin combinación)', f"{fm(BR['Fb'] / 1e3, 1)} kN", f"{fm(BR['Rstr'] / 1e3, 1)} kN", BR['dcr']))
    A(paso('Área de corte de la rosca interior', al(
        f"A_{{SN}} = \\pi d\\,\\tfrac{{7}}{{8}} = \\pi\\cdot20\\cdot0{{,}}875 = \\boxed{{{fm(BR['ASN'], 2)}\\mmc/\\mathrm{{mm}}}}"),
        'Supuesto S-UA4-3; Interpretación I-UA4-7', 'En el diámetro nominal, el filete de la chapa ocupa 7/8 del paso (la cresta del bulón ocupa P/8).', G_.rosca()))
    A(paso('Largo de engrane', al(f"L_e = t^R - {fm(-C.L_fuera, 2)} - 2P = {fm(C.tR, 2)} - {fm(-C.L_fuera, 2)} - 2\\cdot{fm(C.P_rosca, 1)} = \\boxed{{{fm(BR['Le'], 2)}\\mm}}"),
           'CAD; Supuesto S-UA4-4', 'La punta del M20$\\times$50 queda dentro de R; se descuenta un paso de entrada y uno de punta.'))
    A(paso('Resistencia al barrido y jerarquía', al(
        f"R_{{str}} = 0{{,}}6F_u^R A_{{SN}} L_e = 0{{,}}6\\cdot{fm(C.FuR, 0)}\\cdot{fm(BR['ASN'], 2)}\\cdot{fm(BR['Le'], 2)} = \\boxed{{{fm(BR['Rstr'] / 1e3, 1)}\\kN}}",
        f"F_{{bul}} = A_s R_{{m,\\max}} = {fm(C.As, 0)}\\cdot{fm(C.Rm_max, 0)} = {fm(BR['Fb'] / 1e3, 1)}\\kN,\\quad U = \\frac{{F_{{bul}}}}{{R_{{str}}}} = \\boxed{{{fm(BR['dcr'], 3)}}}",
        f"\\text{{Apriete: }} \\frac{{T_p}}{{\\phi R_{{str}}}} = \\frac{{{fm(C.Tp / 1e3, 0)}}}{{0{{,}}75\\cdot{fm(BR['Rstr'] / 1e3, 1)}}} = {fm(BR['u_ap'], 3)}"),
        'AISC 360-22 J4-4; ISO 5049-1 §6.3.1.3', 'El bulón, con su resistencia máxima, rompe antes que la rosca de la chapa: el barrido no es el modo de falla.', G_.rosca(BR['Fb'])))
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
        A(pasos(o['pasos'], figuras(o, v['r'])))
        if k == 'iso_ch':
            s, tau = o['s'], o['tau']; m = math.hypot(s / 2, tau)
            A(paso('Tensiones principales en la esquina de la chapa', al(f"\\sigma_1,\\,\\sigma_2 = \\frac{{\\sigma}}{{2}} \\pm \\sqrt{{\\left(\\frac{{\\sigma}}{{2}}\\right)^2 + \\tau^2}} = {fm(s / 2 + m, 1)};\\ {fm(s / 2 - m, 1)}\\MPa"), 'Shigley, 11.ª ed. SI, ec. 3-13', 'Lectura del estado de tensión del punto más cargado.', G_.mohr(s, tau, ancho=4.8)))
    # control sin contacto
    A(r"""\section{Control informativo: riel sin contacto}
No es un caso de diseño: los rieles van a tope (Decisión interna D-14) y la exigencia de robustez de la norma para una junta a tope es J1.4(b), ya verificada. Se informa qué pasaría si toda la compresión del riel pasara por los bulones de un lado, con la combinación de mayor $N$.
""")
    A(tabla('Modo & DCR & Estado', [
        f"Bulón: corte (AISC J3.7) & {f2(SC['corte'])} & {estado(SC['corte'])}",
        f"Aplastamiento del alma, grupo (AISC J3.11a) & {f2(SC['apl'])} & {estado(SC['apl'])}",
        f"Deslizamiento (AISC J3.9) & {f2(SC['desl'])} & {estado(SC['desl'])}",
        f"Rozamiento (ISO 5049-1 §6.3.1) & {f2(SC['iso'])} & {estado(SC['iso'])}",
    ], '@{}p{7cm}cc@{}', caption=f"Control sin contacto: $N = {fm(SC['N'] / 1e3, 1)}$~kN ({C.cname(SC['r']['pos'])}, LC {SC['r']['lc']}). El contacto a tope es condición de diseño."))

    # supuestos
    import memfatiga
    A(memfatiga.propuesta_neta('UA4', [('BPJ-P', 'BPJ-P (exterior)', 9.5), ('BPJ-R', 'BPJ-R (interior)', 31.75)]))
    A(r"""\section{Supuestos vigentes}\label{sec:sup}
\begin{table}[H]\centering\small\caption{Supuestos vigentes.}
\begin{tabular}{@{}lp{9.2cm}p{4.4cm}@{}}\toprule ID & Supuesto & Estado\\\midrule
S-UA4-1 & Extremos de los rieles preparados por aserrado o fresado, a escuadra, en contacto pleno (AISC M2.6); debe figurar en el plano & A verificar\\
S-UA4-2 & Superficies de rozamiento limpias de pintura, aceite y óxido suelto: clase A ($\mu = 0{,}30$, AISC J3.9) y «simplemente preparadas» (ISO t.~12) & A verificar\\
S-UA4-3 & Perfil básico de la rosca métrica M20$\times$2,5 (filete interior de 7/8 del paso en el diámetro nominal); falta cotejarlo con la norma de la rosca & A verificar\\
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
