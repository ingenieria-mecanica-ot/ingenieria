"""Memoria de cálculo (formato C): barras del puente a estática y a fatiga. Lee datos.json (calc.py).
Uso: python3 calc.py && python3 memoria.py  ->  salida/memoria-puente-barras.pdf"""
import json, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'lib'))
import base as B
import risa
from doc import Doc, fm, pc, al, paso, chequeo, estado, tabla, esc

D = json.load(open(AQUI / 'datos.json'))
RES, UC, CIC = D['res'], D['uc'], D['ciclos']
FG = {tuple(k.split('|')): v for k, v in D['fat_grupo'].items()}
SECN = {k: B.SEC_NOM[k] for k in B.PERFIL}
ALIAS = {'IZQUIERDA': 'IZQ', 'IZQUIERDA-CENTRO': 'IZQ-C', 'RUEDA DER - CENTRO IZQUIERDO': 'RD-CI', 'CENTRADO': 'CEN',
         'RUEDA IZQ - CENTRO DERECHO': 'RI-CD', 'DERECHA-CENTRO': 'DER-C', 'DERECHA': 'DER'}
ESQ = ['(+y, +z)', '(+y, −z)', '(−y, +z)', '(−y, −z)']
ORDEN = sorted(B.SHAPE, key=lambda s: -max(v['U'] for v in RES[s].values()))


def peor_est(st):
    return max(RES[st].values(), key=lambda v: v['U'])


def peor_fat(st):
    c = [v for (s, t), v in FG.items() if s == st and t in 'CE']
    return max(c, key=lambda v: v['U'])


# ------------------------------------------------------------------ resumen
filas = []
for st in ORDEN:
    e = peor_est(st); u = UC[st]; f = peor_fat(st)
    uu = max(u.values(), key=lambda v: v['ucc'])
    filas.append((st, e, uu, f))
R_hoy, R_prop = FG[('1_Larguero HEB120', 'R')], FG[('1_Larguero HEB120', 'P')]
Ue = max(r[1]['U'] for r in filas); Uf = max(r[3]['U'] for r in filas)

d = Doc('Barras del puente recuperador: estática y fatiga', 'Puente recuperador Scrapper (Nómade)',
        'Barras del puente, estática y fatiga')
port = [(f"Estática, todas las barras (ISO 5049-1 §5.3)", Ue, False),
        (f"Control AISC 360-22: code check del modelo", max(r[2]['ucc'] for r in filas), False),
        (f"Fatiga, barras y nudos soldados (ISO 5049-1 §7)", Uf, False),
        (f"Fatiga, extremos de R-ALA y cartelas sobre el riel, hoy (442)", R_hoy['U'], True),
        (f"Fatiga, extremos con la propuesta (342)", R_prop['U'], False)]
d.portada(port, 'ISO 5049-1:1994 (rige); AISC 360-22 (control); CIRSOC 301-2018 Ap.~3 (control)',
          'RISA-3D V19\\_V2 y V19\\_Roz, contrapeso 35~kN', 'Modelo estructural y STEP del 7 dic 2026',
          'memorias/puente/barras/calc.py',
          'S-046 (radios de los tubos), S-047 (propiedades del HEB 120), S-048 (corrimiento STEP--RISA). '
          'Los extremos de R-ALA y de las cartelas sobre el riel no verifican hoy: la propuesta de la sección~\\ref{sec:prop} '
          'requiere la aprobación de la Decisión interna D-53.')

# ------------------------------------------------------------------ 1 objeto
d.add(r"""
\section{Objeto, alcance y revisiones}
Se verifican todas las barras del reticulado del puente recuperador a resistencia estática y a fatiga, con los esfuerzos del modelo estructural.

\begin{itemize}[nosep]
\item \textbf{Incluye:} riel HEB 120 (cordón superior), cordón inferior 120$\times$120, diagonales Pratt, montantes, columnas, transversales, cruces horizontales y verticales, refuerzos de extremo y salientes (grupos \texttt{1\_} del modelo).
\item \textbf{Nudos:} en esta memoria se verifica la tensión de la barra en el extremo soldado (fatiga de los casos 347 y 348). Las chapas, cartelas y cordones de cada nudo tienen su propia memoria.
\item \textbf{Fuera del alcance:} postes de la unión cinta--puente (memoria propia), testeras comerciales, carro del redler, uniones abulonadas.
\end{itemize}

\begin{table}[H]\centering\small\caption{Control de revisiones.}
\begin{tabular}{@{}llp{10cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 14 dic 2026 & Emisión.\\\bottomrule\end{tabular}\end{table}
""")

# ------------------------------------------------------------------ 2 normas y criterios
d.add(r"""
\section{Normas y criterios de cálculo}
""" + tabla('Norma & Cláusulas & Uso', [
    'ISO 5049-1:1994 & §5.3; §7.2.1; §7.2.2; t.18; t.20; t.21 & Rige: tensión de comparación y fatiga',
    'ANSI/AISC 360-22 & cap.~C, D, E, F, H; B4.2 & Control: code check del modelo; espesor de diseño de tubos',
    'CIRSOC 301-2018 & Ap.~3, ec.~(3.1), t.~3.1 & Control de fatiga de los extremos libres',
    'IRAM-IAS U 500-218 / U 500-42 & t.~2 / t.~1 & Tubos grado I; chapas y perfiles F-24'],
    '@{}p{3.4cm}p{4.6cm}p{7cm}@{}', 'Normas aplicadas.') + r"""
\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo ya llevan el coeficiente $\nu$ de la ISO (caso~I 1,5; II 1,33; III 1,2). La tensión $\times\nu$ se compara con el límite de fluencia sin dividir: $U = \sigma_{cp}/F_y$. \hfill\textit{Decisión interna D-65, D-66}
\item El control AISC usa el code check del modelo (capacidad con $\phi$). Se informa también el uso sin $\phi$: $U\cdot\phi$, con $\phi = 0{,}90$. \hfill\textit{Decisión interna D-68}
\item Cada verificación usa los esfuerzos de una sola combinación y una sola posición del carro, sin envolventes. \hfill\textit{Decisión interna D-68}
\item Factor de seguridad global limpio: $n = F_y/\sigma_{cp}(\text{sin }\nu) = \nu/U$.
\item El modelo usa el Método de Análisis Directo (rigidez $0{,}8\,EA$ y $0{,}8\,\tau_b EI$), sin cargas nocionales. No es un factor sobre los resultados. \hfill\textit{Supuesto S-U08}
\item Fatiga: cargas de servicio $=$ caso~I $\div\,1{,}5$; un ciclo por punto dentro de cada combinación, recorriendo las 7 posiciones del carro, con $\sigma_{\max}$ y el extremo opuesto; rige la combinación de mayor DCR. \hfill\textit{Norma ISO 5049-1 §7.2.2}
\item Techo de la tensión admisible de fatiga: $\sigma_D \le F_y/1{,}5$. \hfill\textit{Decisión interna D-101}
\end{enumerate}
""")

# ------------------------------------------------------------------ 3 datos
dd = risa.corrida('CENTRADO', 'V19_V2')
lin = []
for m, (i, j, st) in dd['M'].items():
    if st not in B.SHAPE:
        continue
    a, b = dd['N'][i], dd['N'][j]
    if abs(a[2] - 750) > 1 or abs(b[2] - 750) > 1:
        continue
    col = {'1_Larguero HEB120': 'grua,line width=1.6pt', '1_Larguero C120': 'acero,line width=1.4pt'}.get(st, 'black!70,line width=0.6pt')
    lin.append(f"\\draw[{col}] ({a[0]/1000:.3f},{a[1]/1000:.3f})--({b[0]/1000:.3f},{b[1]/1000:.3f});")
elev = (r"\begin{figure}[H]\centering\begin{tikzpicture}[x=0.72cm,y=0.72cm]" + '\n'.join(lin) +
        r"""
\draw[<->] (-10.313,-0.45)--(10.313,-0.45) node[midway,fill=white,font=\scriptsize]{20\,626 (ejes de columnas extremas)};
\draw[<->] (11.0,0.25)--(11.0,2.2) node[midway,right,font=\scriptsize]{1\,950};
\node[font=\scriptsize,grua,above] at (-6,2.25) {riel HEB 120};
\node[font=\scriptsize,acero,below] at (-6,0.2) {cordón inferior 120$\times$120};
\end{tikzpicture}
\caption{Elevación de un plano del reticulado (plano $z=+750$ del modelo estructural). Cotas en mm.}\label{fig:elev}\end{figure}
""")
sec_f = [f"{esc(k).replace('X', '$\\times$')} & {fm(b,0)} & {fm(t,2)} & {fm(B.K_T*t,2)} & {fm(B.SEC[k]['A'],0)} & {fm(B.SEC[k]['Sy']/1e3,1)} & {fm(B.SEC[k]['Wt']/1e3,1)} & {fm(B.SEC[k]['Fy'],0)}"
         for k, (b, t) in B.PERFIL.items()]
sec_f.append(f"HEB 120 & 120 & 11 (ala) & 11 & {fm(B.HEB120['A'],0)} & {fm(B.HEB120['Sz']/1e3,1)} / {fm(B.HEB120['Sy']/1e3,1)} & {fm(B.HEB120['Wt']/1e3,1)} & {fm(B.FY_F24,0)}")
d.add(r"""
\section{Datos de entrada}
\subsection{Geometría}
""" + elev + r"""
El puente tiene 20,5~m de luz y 1,85~m de alto entre ejes de cordones, en dos mitades unidas en $x=0$. Las barras y sus secciones son las del modelo estructural; la geometría de detalle (chapas sobre el riel) sale del STEP del 7 dic 2026.

\subsection{Materiales y secciones}
""" + tabla('Perfil & $b$ & $t$ & $t_d=0{,}93\\,t$ & $A$ & $S$ & $W_t$ & $F_y$', sec_f, '@{}lrrrrrrr@{}',
            'Secciones de cálculo (mm, mm², cm³, MPa). Tubos: radio exterior $2t$, interior $t$ (Supuesto S-046); propiedades con $t_d$. HEB: $S$ fuerte / débil (Supuesto S-047).') + r"""
\begin{itemize}[nosep]
\item Tubos sin costura IRAM-IAS U 500-218 grado~I: $F_y = 205$~MPa, $F_u = 310$~MPa; espesor de diseño $t_d = 0{,}93\,t$. \hfill\textit{Decisión interna D-94; AISC 360-22 B4.2}
\item Riel HEB 120 y chapas F-24 (IRAM-IAS U 500-42): $F_y = 235$~MPa hasta 16~mm, $F_u = 360$~MPa. \hfill\textit{Decisión interna D-94}
\item Soldaduras de calidad especial (K3 de la ISO), electrodo E70. \hfill\textit{Decisión interna D-94}
\end{itemize}

\subsection{Ciclos de carga}
""" + paso('Número de ciclos en la vida',
           al(r"N &= N_{\text{pasadas}} + N_{\text{arranques}} = " + f"{fm(CIC['pasadas']/1e5,2)}\\times10^5 + {fm(CIC['arranques']/1e6,2)}\\times10^6 = " +
              rf"\boxed{{{fm(CIC['N']/1e6,2)}\times10^6}} > 6\times10^5 \;\Rightarrow\; \text{{clase C}}"),
           'Decisión interna D-TR9 (requisitos R-01 a R-16); Norma ISO 5049-1 §7.2.1',
           'Cada pasada (excavación y avance del puente) y cada arranque del puente cuentan como un ciclo. La norma no tiene clase por encima de C.'))

# ------------------------------------------------------------------ 4 nomenclatura
nom = [('$N, V_y, V_z$', 'kN', 'Axil (compresión $+$) y cortes de la sección', 'Modelo estructural'),
       ('$T, M_y, M_z$', 'kN\\,m', 'Torsor y momentos flectores de la sección', 'Modelo estructural'),
       ('$A, S_y, S_z$', 'mm², mm³', 'Área y módulos resistentes', 'Cálculo (tabla de secciones)'),
       ('$A_{vy}, A_{vz}, W_t$', 'mm², mm³', 'Áreas de corte y módulo de torsión', 'Cálculo (tabla de secciones)'),
       ('$\\sigma, \\tau$', 'MPa', 'Tensión normal y tangencial', 'Cálculo'),
       ('$\\sigma_{cp}$', 'MPa', 'Tensión de comparación', 'ISO 5049-1 §5.3'),
       ('$F_y$', 'MPa', 'Límite de fluencia', 'Decisión interna D-94'),
       ('$\\nu$', '--', 'Coeficiente del caso de carga (1,5 / 1,33 / 1,2)', 'ISO 5049-1 §5.3'),
       ('$U$', '--', 'Relación demanda/capacidad (DCR)', 'Cálculo'),
       ('$n$', '--', 'Factor de seguridad global sin factores ($\\nu/U$)', 'Cálculo'),
       ('$UC$', '--', 'Code check AISC 360-22 del modelo (con $\\phi$)', 'Modelo estructural'),
       ('$\\kappa$', '--', 'Relación de tensiones del ciclo', 'ISO 5049-1 §7.2.2'),
       ('$\\sigma_D$', 'MPa', 'Tensión admisible de fatiga', 'ISO 5049-1 t.20, t.21'),
       ('$N$', 'ciclos', 'Ciclos en la vida', 'Decisión interna D-TR9')]
d.add(r"\subsection{Nomenclatura}" + tabla('Símbolo & Unidad & Significado & Origen', [' & '.join(r) for r in nom],
                                            '@{}llp{7cm}l@{}'))

# ------------------------------------------------------------------ 5 resumen
rs = []
for st, e, uu, f in filas:
    rs.append(f"{B.NOMBRE[st]} & {e['caso']} & {fm(e['U'],2)} & {fm(uu['ucc'],2)} & {f['det']} & {fm(f['U'],2)} & {estado(max(e['U'], uu['ucc'], f['U']))}")
rs.append(f"\\textbf{{Riel HEB: extremos R-ALA y cartelas, hoy}} & -- & -- & -- & 442 & \\textbf{{{fm(R_hoy['U'],2)}}} & {estado(R_hoy['U'])}")
rs.append(f"Riel HEB: extremos con la propuesta & -- & -- & -- & 342 & {fm(R_prop['U'],2)} & {estado(R_prop['U'])}")
d.add(r"""
\section{Resumen de verificaciones}
""" + tabla('Grupo & Caso & $U$ ISO & $UC$ AISC & Detalle & $U$ fatiga & Estado', rs, '@{}p{5.2cm}cccccc@{}',
            'Peor punto de cada grupo. Estática: ISO 5049-1 §5.3; control AISC: code check del modelo. Fatiga: ISO 5049-1 §7, clase C.') + r"""
\textbf{Conclusión.} Todas las barras verifican a estática y a fatiga en su sección corriente y en sus extremos soldados. Los extremos a escuadra de las chapas R-ALA y de las cartelas G8/G9 soldadas al riel HEB no verifican a fatiga (caso 442). Con la terminación de la sección~\ref{sec:prop} (radio y cordones amolados, caso 342) verifican.
""")

# ------------------------------------------------------------------ 6 demanda
corr = ', '.join(ALIAS[p] for p in risa.POS)
d.add(r"""
\section{Demanda}
\subsection{Combinaciones y factores}
""" + tabla('Combinaciones del modelo & Caso ISO & $\\nu$ & Uso', [
    'LC 8--17 & I & 1,5 & Estática y fatiga ($\\div 1{,}5$)',
    'LC 18--53 y 97--132 & II & 1,33 & Estática (con rozamiento cinta--puente $\\pm$)',
    'LC 54--68 & III & 1,2 & Estática'], '@{}lccl@{}') + r"""
\begin{itemize}[nosep]
\item Siete posiciones del carro (""" + corr + r"""), contrapeso 35~kN. \hfill\textit{Modelo estructural V19\_V2, Decisión interna D-67}
\item Estática: corridas V19\_Roz $=$ V19\_V2 $+$ rozamiento cinta--puente (BLC~41). El caso~I es idéntico en ambas. \hfill\textit{Decisión interna D-70}
\item Esfuerzos de la sección en las cinco estaciones de cada barra, tal como salen del reporte. \hfill\textit{Normas §6.8}
\end{itemize}
""")

# ------------------------------------------------------------------ 7 verificaciones
d.add(r"\section{Verificaciones}" + "\n" + r"\subsection{Resistencia estática}" + "\n")
for st in ORDEN:
    e = peor_est(st)
    p = B.SEC[B.SHAPE[st]]
    N, Vy, Vz, T, My, Mz = e['f']
    comb = f"Caso {e['caso']}, LC {e['lc']}, carro {ALIAS[e['pos']]}, barra {e['barra']}, estación {e['est']}"
    nu = B.NU[e['caso']]
    d.add(chequeo(f"{B.NOMBRE[st]}: tensión de comparación", comb,
                  f"$\\sigma_{{cp}}={fm(e['scp'],1)}\\MPa$", f"$F_y={fm(p['Fy'],0)}\\MPa$", e['U']))
    d.add(paso('Esfuerzos de la sección', al(
        rf"N &= {fm(N,2)}\kN,\quad V_y = {fm(Vy,2)}\kN,\quad V_z = {fm(Vz,2)}\kN",
        rf"T &= {fm(T,3)}\kNm,\quad M_y = {fm(My,3)}\kNm,\quad M_z = {fm(Mz,3)}\kNm"),
        'Modelo estructural (ya $\\times\\nu$)', 'Esfuerzos de la combinación y la estación que gobiernan.'))
    d.add(paso('Tensión normal', al(
        r"\sigma &= \frac{|N|}{A}+\frac{|M_y|}{S_y}+\frac{|M_z|}{S_z} = " +
        rf"\frac{{{fm(abs(N)*1e3,0)}}}{{{fm(p['A'],0)}}}+\frac{{{fm(abs(My)*1e6,0)}}}{{{fm(p['Sy'],0)}}}+\frac{{{fm(abs(Mz)*1e6,0)}}}{{{fm(p['Sz'],0)}}} = \boxed{{{fm(e['sig'],1)}\MPa}}"),
        'Suma de valores absolutos: esquina más cargada', 'Las tres tensiones se suman en la esquina más cargada.'))
    d.add(paso('Tensión tangencial', al(
        r"\tau &= \max\!\left(\frac{|V_y|}{A_{vy}},\frac{|V_z|}{A_{vz}}\right)+\frac{|T|}{W_t} = " + rf"\boxed{{{fm(e['tau'],1)}\MPa}}"),
        'Cálculo con la tabla de secciones'))
    d.add(paso('Tensión de comparación y factores', al(
        r"\sigma_{cp} &= \sqrt{\sigma^2+3\tau^2} = " + rf"\boxed{{{fm(e['scp'],1)}\MPa}}",
        r"U &= \frac{\sigma_{cp}}{F_y} = " + rf"\frac{{{fm(e['scp'],1)}}}{{{fm(p['Fy'],0)}}} = \boxed{{{fm(e['U'],3)}}}",
        r"n &= \frac{\nu}{U} = " + rf"\frac{{{fm(nu,2)}}}{{{fm(e['U'],3)}}} = \boxed{{{fm(e['n'],2)}}}"),
        'Norma ISO 5049-1 §5.3; Decisión interna D-66',
        'Tensión $\\times\\nu$ contra el límite de fluencia sin dividir; $n$: factor de seguridad sin factores.'))

uc_f = []
for st in ORDEN:
    u = max(UC[st].values(), key=lambda v: v['ucc'])
    uc_f.append(f"{B.NOMBRE[st]} & {u['barra']} & {ALIAS[u['pos']]} & {u['lc']} & {esc(u['eq'])} & {fm(u['uc'],3)} & {fm(u['ucc'],3)} & {fm(u['usin'],3)} & {fm(u['n'],2)}")
d.add(r"\subsection{Control AISC 360-22: code check del modelo}" + "\n" + paso(
    'Paso del code check al material del proyecto',
    al(r"UC' &= UC\cdot\max\!\left(1;\ \frac{F_{y,\text{modelo}}}{F_y}\right),\quad U_{\text{sin}\,\phi} = UC'\cdot\phi,\quad n = \frac{\nu}{U_{\text{sin}\,\phi}}"),
    'Modelo estructural (material «IRAM-IAS U 500-2592», $F_y$ 220 MPa); Decisión interna D-68',
    'El modelo calcula con $F_y = 220$~MPa. Para los tubos ($F_y$ 205) el UC se aumenta en $220/205$; nunca se reduce.') +
    tabla('Grupo & Barra & Carro & LC & Ec. & $UC$ & $UC\'$ & sin $\\phi$ & $n$', uc_f, '@{}p{4.2cm}cccccccc@{}',
          'Mayor code check de cada grupo (casos I a III).', size='footnotesize'))

# ---- fatiga
d.add(r"\subsection{Fatiga}" + "\n" + paso('Ciclo en cada punto',
      al(r"\sigma &= \frac{-N}{A}\pm\frac{M_y}{S_y}\pm\frac{M_z}{S_z}\quad(\text{cuatro esquinas, tracción }+)",
         r"\kappa &= \frac{\sigma_{\text{otro}}}{\sigma_{\max}},\qquad U = \frac{|\sigma_{\max}|}{\sigma_D(\kappa)}"),
      'Norma ISO 5049-1 §7.2.2', 'Con las cargas del caso~I $\\div 1{,}5$: $\\sigma_{\\max}$ es el mayor valor absoluto entre las 7 posiciones de una misma combinación (batch; rige la combinación de mayor DCR); $\\sigma_{\\text{otro}}$, el extremo algebraico opuesto.'))
DET = {347: 'Elemento continuo con piezas soldadas con filete', 348: 'Barra tubular soldada con filete',
       442: 'Extremo a escuadra de una pieza soldada en sentido de la tensión', 342: 'Extremo con esquinas cortadas, radio $>$ 50 mm, cordón en 10\\,$e$'}
for st in ORDEN:
    f = peor_fat(st)
    nomp = 'tracción' if f['smax'] > 0 else 'compresión'
    comb = f"Caso I $\\div$1,5, LC {f['lc']}, carro {ALIAS[f['pos']]}, barra {f['barra']}, estación {f['est']}, esquina {ESQ[f['esq']]}"
    d.add(chequeo(f"{B.NOMBRE[st]}: fatiga, caso {f['det']}", comb, f"$|\\sigma_{{\\max}}|={fm(abs(f['smax']),1)}\\MPa$",
                  f"$\\sigma_D={fm(f['sD'],1)}\\MPa$", f['U']))
    d.add(paso('Ciclo y tensión admisible', al(
        rf"\sigma_{{\max}} &= {fm(f['smax'],1)}\MPa,\quad \sigma_{{\text{{otro}}}} = {fm(f['sotro'],1)}\MPa,\quad \kappa = {fm(f['kappa'],3)}",
        rf"\sigma_D &= \min\!\left(\sigma_{{D,\text{{t.{'20' if f['smax']>0 else '21'}}}}}({fm(f['kappa'],2)});\ \frac{{F_y}}{{1{{,}}5}}\right) = \boxed{{{fm(f['sD'],1)}\MPa}}",
        rf"U &= \frac{{{fm(abs(f['smax']),1)}}}{{{fm(f['sD'],1)}}} = \boxed{{{fm(f['U'],3)}}}"),
        f"Norma ISO 5049-1 t.18 n.º {f['det']} ({f['grupo']}), curva de {nomp}, clase C; Decisión interna D-101",
        DET[f['det']] + '.'))

# gráfico
def serie(n):
    c = B.R9M.CURV[n]
    return ' '.join(f"({float(k):.3f},{abs(v):.2f})" for k, v in sorted(((float(k), v) for k, v in c.items()), key=lambda t: t[0]) if v is not None)
pts = ' '.join(f"({f['kappa']:.3f},{abs(f['smax']):.2f})" for st in ORDEN for f in [peor_fat(st)])
d.add(r"""
\begin{figure}[H]\centering
\begin{tikzpicture}\begin{axis}[width=0.9\linewidth,height=7cm,xmin=-1,xmax=1,ymin=0,ymax=170,xlabel={$\kappa$},ylabel={$|\sigma|$ [MPa]},
legend pos=north west,legend style={font=\scriptsize},grid=both,grid style={black!10}]
\addplot[thick,ok] coordinates {""" + serie('C traccion K3') + r"""}; \addlegendentry{K3 tracción (t.20)}
\addplot[thick,ok,dashed] coordinates {""" + serie('C compresion K3') + r"""}; \addlegendentry{K3 compresión (t.21)}
\addplot[thick,bad] coordinates {""" + serie('C traccion K4') + r"""}; \addlegendentry{K4 tracción}
\addplot[thick,bad,dashed] coordinates {""" + serie('C compresion K4') + r"""}; \addlegendentry{K4 compresión}
\addplot[only marks,mark=*,mark size=1.6pt,acero] coordinates {""" + pts + r"""}; \addlegendentry{peor punto de cada grupo}
\addplot[only marks,mark=triangle*,mark size=2.4pt,bad] coordinates {(""" + f"{R_hoy['kappa']:.3f},{abs(R_hoy['smax']):.2f}" + r""")}; \addlegendentry{extremos R-ALA y cartelas}
\addplot[black!50,dotted,thick] coordinates {(-1,136.7) (1,136.7)}; \addlegendentry{techo tubos $205/1{,}5$}
\end{axis}\end{tikzpicture}
\caption{Curvas de la ISO 5049-1 (clase C, Fe 360) con los puntos verificados.}\end{figure}
""")

# ---- extremos y propuesta
cat = R_hoy['cat']
d.add(r"""
\subsection{Extremos de las chapas R-ALA y de las cartelas sobre el riel}\label{sec:prop}
Las chapas de cierre R-ALA (entre las puntas de las alas del HEB) y las cartelas G8/G9 (bajo el ala inferior) terminan a escuadra. Sus extremos están entre dos estaciones del modelo: se toma la estación de mayor tensión, sin interpolar.
""" + chequeo('Extremo a escuadra (hoy), caso 442', f"Caso I $\\div$1,5, LC {R_hoy['lc']}, carro {ALIAS[R_hoy['pos']]}, barra {R_hoy['barra']}, $|x|={fm(R_hoy['xe'],0)}$ mm ({esc(R_hoy['fam'])})",
              f"$|\\sigma_{{\\max}}|={fm(abs(R_hoy['smax']),1)}\\MPa$", f"$\\sigma_D={fm(R_hoy['sD'],1)}\\MPa$", R_hoy['U'])
    + paso('Tensión admisible K4', al(rf"\kappa &= {fm(R_hoy['kappa'],3)},\quad \sigma_D = \boxed{{{fm(R_hoy['sD'],1)}\MPa}},\quad U = \boxed{{{fm(R_hoy['U'],2)}}}"),
           'Norma ISO 5049-1 t.18 n.º 442 (K4), t.21', 'Pieza soldada en el sentido de la tensión que termina a escuadra.')
    + paso('Control CIRSOC 301-2018', al(rf"F_{{SR}} &= \left(\frac{{327\,C_f}}{{N}}\right)^{{0{{,}}333}} = {fm(R_hoy['FSR'],1)}\MPa,\quad \frac{{\Delta\sigma}}{{F_{{SR}}}} = \frac{{{fm(R_hoy['dsig'],1)}}}{{{fm(R_hoy['FSR'],1)}}} = {fm(R_hoy['Uc'],2)}"),
           f"CIRSOC 301-2018 Ap.~3 ec.~(3.1), categoría E$'$ (Supuesto S-050)")
    + r"""
\textbf{Propuesta (sin rediseño).} Cortar los extremos con radio de transición: R~60 en las cartelas G8/G9 y R~100 en las chapas R-ALA, con el cordón llevado hasta $10\,e$ del extremo y los finales amolados. El detalle pasa al caso 342 (K3).

\begin{figure}[H]\centering
\begin{tikzpicture}[x=0.05cm,y=0.05cm]
\begin{scope}
\fill[black!8] (0,0) rectangle (120,12); \draw[thick] (0,0) rectangle (120,12); \node[font=\scriptsize] at (60,6) {ala del HEB};
\draw[thick,grua] (20,12) rectangle (100,30); \node[font=\scriptsize] at (60,21) {chapa};
\draw[bad,very thick] (100,12)--(100,30); \node[font=\scriptsize,bad,right] at (100,24) {escuadra};
\node[font=\small\bfseries] at (60,42) {HOY (442, K4)};
\end{scope}
\begin{scope}[xshift=7.5cm]
\fill[black!8] (0,0) rectangle (120,12); \draw[thick] (0,0) rectangle (120,12); \node[font=\scriptsize] at (60,6) {ala del HEB};
\draw[thick,grua] (20,12)--(20,30)--(70,30) arc (90:0:18)--(88,12);
\draw[ok,very thick] (70,30) arc (90:0:18); \node[font=\scriptsize,ok,right] at (88,22) {R 60 / R 100, amolado};
\node[font=\small\bfseries] at (60,42) {PROPUESTA (342, K3)};
\end{scope}
\end{tikzpicture}
\caption{Extremo de la chapa soldada sobre el riel: hoy y propuesta (esquema, sin escala).}\end{figure}
""" + chequeo('Extremo con la propuesta, caso 342', f"Caso I $\\div$1,5, LC {R_prop['lc']}, carro {ALIAS[R_prop['pos']]}, barra {R_prop['barra']}",
              f"$|\\sigma_{{\\max}}|={fm(abs(R_prop['smax']),1)}\\MPa$", f"$\\sigma_D={fm(R_prop['sD'],1)}\\MPa$", R_prop['U'])
    + paso('Tensión admisible K3', al(rf"\sigma_D &= \boxed{{{fm(R_prop['sD'],1)}\MPa}},\quad U = \boxed{{{fm(R_prop['U'],2)}}}"),
           'Norma ISO 5049-1 t.18 n.º 342 (K3), t.21; CIRSOC categoría D: ' + fm(R_prop['Uc'],2)))

# ------------------------------------------------------------------ 8 supuestos
sup = [('S-046', 'Radios de los tubos', 'ext. $2t$, int. $t$', 'Criterio de proyecto', 'a verificar'),
       ('S-047', 'Propiedades del HEB 120', 'catálogo', 'Fabricante', 'a verificar'),
       ('S-048', 'Corrimiento STEP--RISA', '56 mm', 'CAD', 'a verificar'),
       ('S-050', 'Categoría CIRSOC de los extremos hoy', "E$'$", 'Interpretación', 'a verificar'),
       ('S-U08', 'Análisis directo AISC en el modelo', 'rigidez 0,8', 'Modelo estructural', 'a verificar')]
d.add(r"\section{Supuestos vigentes}\label{sec:sup}" + "\n" + tabla('ID & Dato & Valor & Origen & Estado',
      [' & '.join(s) for s in sup], '@{}llllc@{}'))

rc, err = d.compilar(AQUI / 'salida', 'memoria-puente-barras')
print('pdflatex', rc, err[:3])
