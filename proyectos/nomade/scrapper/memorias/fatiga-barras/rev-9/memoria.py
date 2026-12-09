"""Arma la memoria Rev. 9 de fatiga de barras del puente a partir de fat_datos.json y curvas.json.

Uso: python calc.py && python memoria.py   (deja memoria-fatiga-barras-rev9.tex y compila con pdflatex x2)
El preámbulo y la portada salen de plantilla_memoria.tex (copia de plantillas/, Rev. 1). Toda cifra del texto
sale de los scripts: nada se escribe a mano.
"""
import json, os, subprocess
from collections import defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(AQUI, 'fat_datos.json')))
CURV = json.load(open(os.path.join(AQUI, 'curvas.json')))
CIC, OP, PTS = D['ciclos'], D['oper'], D['puntos']
SALIDA = 'memoria-fatiga-barras-rev9'


# ------------------------------------------------------------------ formato (mismo criterio que plantillas/calc.py)
def fm(x, d=2):
    s = f"{x:,.{d}f}".replace(",", " ").replace(".", "{,}")
    return s.replace(" ", "\\,")


def pct(u, d=0):
    v = fm(u * 100, d)
    return f"\\usobad{{{v}}}" if u > 1 else f"\\usowarn{{{v}}}" if u > 0.9 else f"{v}\\,\\%"


def estado(u):
    return "\\cumple" if u <= 1 else "\\nocumple"


def sci(x, d=2):
    e = len(str(int(abs(x)))) - 1
    return f"{fm(x / 10 ** e, d)}\\times10^{{{e}}}"


def esq(q):
    return ['$+y,+z$', '$+y,-z$', '$-y,+z$', '$-y,-z$'][q]


GRUPO = {'1_Larguero HEB120': 'Riel del carro HEB 120', '1_Larguero C120': 'Cordón inferior 120×120',
         '1_Saliente C50': 'Salientes 50×50', '1_Montante C50': 'Montantes 50×50', '1_Pratt C80': 'Diagonales Pratt 80×80',
         '1_Cruces C50': 'Cruces 50×50', '1_Refuerzo Puente C80': 'Refuerzos 80×80',
         '1_Union Cinta Puente': 'Unión cinta–puente 80×80', '1_Transversal Puente C80': 'Transversales 80×80',
         '1_Columas C80': 'Columnas 80×80', '1_Columna C50': 'Columnas 50×50', '1_Cruces Verticales C80': 'Cruces verticales 80×80'}
TIPO = {'E': 'extremo (348, K3)', 'C': 'continuo (347, K3)'}


def peor(filtro, clave='U'):
    q = [p for p in PTS if filtro(p)]
    return max(q, key=lambda p: p[clave]) if q else None


# ------------------------------------------------------------------ resultados agregados
por_grupo = {}
for p in PTS:
    if p['tipo'] in 'EC':
        k = p['set']
        if k not in por_grupo or p['U'] > por_grupo[k]['U']:
            por_grupo[k] = p
g_rows = []
for k, p in sorted(por_grupo.items(), key=lambda kv: -kv[1]['U']):
    g_rows.append(f"{GRUPO[k]} & {p['barra']} & {p['est']} & {TIPO[p['tipo']]} & {p['cp']:g} & "
                  f"${fm(p['smax'], 1)}$ & ${fm(p['kappa'], 2)}$ & ${fm(p['sD'], 1)}$ & {pct(p['U'])} & {estado(p['U'])}\\\\")

# extremos a escuadra: peor por barra (hoy y propuesta)
hoy, prop = {}, {}
for p in PTS:
    for t, dd in (('R', hoy), ('P', prop)):
        if p['tipo'] == t:
            k = p['barra']
            if k not in dd or p['U'] > dd[k]['U']:
                dd[k] = p
fams = defaultdict(set)
for p in PTS:
    if p['tipo'] == 'R':
        fams[(p['barra'], p['est'])].add((p['fam'], p['xe']))
r_rows = []
for b, p in sorted(hoy.items(), key=lambda kv: -kv[1]['U']):
    if p['U'] <= 0.8:
        continue
    q = prop[b]
    ext = ', '.join(f"{'R-ALA' if f == 'R-ALA' else 'cartela'} {x}" for f, x in sorted(fams[(b, p['est'])], key=lambda t: t[1]))
    r_rows.append(f"{b} & {p['est']} & {ext} & {p['cp']:g} & ${fm(p['smax'], 1)}$ & ${fm(p['kappa'], 2)}$ & "
                  f"${fm(p['sD'], 1)}$ & {pct(p['U'])} & ${fm(q['sD'], 1)}$ & {pct(q['U'])}\\\\")
n_hoy = sum(1 for p in hoy.values() if p['U'] > 1)
n_prop = sum(1 for p in prop.values() if p['U'] > 1)
R1, P1 = peor(lambda p: p['tipo'] == 'R'), peor(lambda p: p['tipo'] == 'P')
RC, PC = peor(lambda p: p['tipo'] == 'R', 'Uc'), peor(lambda p: p['tipo'] == 'P', 'Uc')
PCE = peor(lambda p: p['tipo'] == 'P', 'Uc_E')
U66 = peor(lambda p: True, 'U066')
C1 = peor(lambda p: p['tipo'] == 'C' and p['set'] == '1_Larguero HEB120')
E1 = peor(lambda p: p['tipo'] == 'E')
n_ptos = len(PTS)
n_gt_rc = sum(1 for p in hoy.values() if p['Uc'] > 1)

# ejemplo resuelto: M431, estación 4, esquina +y +z, contrapeso 40 kN (ver calc.py; fuerzas leídas del reporte)
EJ = next(p for p in PTS if p['barra'] == 'M431' and p['est'] == 4 and p['esq'] == 0 and p['cp'] == 40.0 and p['tipo'] == 'C')
EJR = next(p for p in PTS if p['barra'] == 'M431' and p['est'] == 4 and p['esq'] == 0 and p['cp'] == 40.0 and p['tipo'] == 'R')
EJP = next(p for p in PTS if p['barra'] == 'M431' and p['est'] == 4 and p['esq'] == 0 and p['cp'] == 40.0 and p['tipo'] == 'P')
FZ_MAX = dict(N=247.41, My=-0.533, Mz=-10.122)   # RUEDA IZQ - CENTRO DERECHO, LC 10, estación 4 (calc.leer)
FZ_OTRO = dict(N=109.022, My=0.017, Mz=-0.376)   # IZQUIERDA, LC 11, estación 4
A, SY, SZ = 3400.0, 52.9e3, 144.0e3


def sig(f):
    return (-f['N'] * 1e3 / A + f['My'] * 1e6 / SY + f['Mz'] * 1e6 / SZ) / 1.5


assert abs(sig(FZ_MAX) - EJ['smax']) < 0.05 and abs(sig(FZ_OTRO) - EJ['sotro']) < 0.05, 'ejemplo desfasado de calc.py'


# ------------------------------------------------------------------ curvas para el gráfico
def serie(nombre):
    c = CURV[nombre]
    return ' '.join(f"({float(k):.3f},{abs(v):.2f})" for k, v in sorted(((float(k), v) for k, v in c.items()), key=lambda t: t[0])
                    if v is not None)


def puntos(filtro):
    return ' '.join(f"({p['kappa']:.3f},{abs(p['smax']):.2f})" for p in PTS if filtro(p))


best = {}
for p in PTS:
    if p['tipo'] in 'CRP' and p['set'] == '1_Larguero HEB120' and p['smax'] < 0:
        k = (p['tipo'], p['barra'])
        if k not in best or p['U'] > best[k]['U']:
            best[k] = p
pc = ' '.join(f"({p['kappa']:.3f},{abs(p['smax']):.2f})" for (t, b), p in best.items() if t == 'C')
pr = ' '.join(f"({p['kappa']:.3f},{abs(p['smax']):.2f})" for (t, b), p in best.items() if t == 'R')
best_t = {}
for p in PTS:
    if p['tipo'] in 'R' and p['smax'] > 0:
        if p['barra'] not in best_t or p['U'] > best_t[p['barra']]['U']:
            best_t[p['barra']] = p
prt = ' '.join(f"({p['kappa']:.3f},{abs(p['smax']):.2f})" for p in best_t.values())

# ------------------------------------------------------------------ texto
V = dict(
    N=sci(CIC['N']), Nb=sci(CIC['N_barr']), Np=sci(CIC['N_puente']), arena=fm(CIC['arena'], 0), tb=fm(CIC['t_barr'], 2),
    bl=fm(CIC['barridas_loc'], 0), nloc=str(CIC['n_loc']), nptos=fm(n_ptos, 0).replace('\\,', '\\,'),
    C1U=pct(C1['U']), C1b=C1['barra'], E1U=pct(E1['U']), E1b=E1['barra'], E1g=GRUPO[E1['set']],
    R1U=pct(R1['U']), R1b=R1['barra'], P1U=pct(P1['U']), P1b=P1['barra'], nhoy=str(n_hoy), nprop=str(n_prop),
    RCU=pct(RC['Uc']), RCds=fm(RC['dsig'], 1), RCf=fm(RC['FSR'], 1), PCU=pct(PC['Uc']), PCf=fm(PC['FSR'], 1),
    PCds=fm(PC['dsig'], 1), PCEU=pct(PCE['Uc_E']), PCEf=fm(PCE['dsig'] / PCE['Uc_E'], 1), U66=pct(U66['U066']),
    U66s=fm(abs(U66['smax']), 1), U66b=U66['barra'], ngtrc=str(n_gt_rc),
    EJs=fm(EJ['smax'], 1), EJo=fm(EJ['sotro'], 1), EJk=fm(EJ['kappa'], 3), EJsD=fm(EJ['sD'], 1), EJU=pct(EJ['U']),
    EJRsD=fm(EJR['sD'], 1), EJRU=pct(EJR['U']), EJPsD=fm(EJP['sD'], 1), EJPU=pct(EJP['U']),
    ejN=fm(FZ_MAX['N'], 2), ejMy=fm(FZ_MAX['My'], 3), ejMz=fm(FZ_MAX['Mz'], 3),
    eoN=fm(FZ_OTRO['N'], 2), eoMy=fm(FZ_OTRO['My'], 3), eoMz=fm(FZ_OTRO['Mz'], 3),
    t1=fm(-FZ_MAX['N'] * 1e3 / A, 2), t2=('+' if FZ_MAX['My'] >= 0 else '') + fm(FZ_MAX['My'] * 1e6 / SY, 2),
    t3=('+' if FZ_MAX['Mz'] >= 0 else '') + fm(FZ_MAX['Mz'] * 1e6 / SZ, 2),
    sumt=fm(sig(FZ_MAX) * 1.5, 2),
    FSRE1=fm(RC['FSR'], 1), FSRD=fm(PC['FSR'], 1),
    GRUPOS='\n'.join(g_rows), RALA='\n'.join(r_rows),
    K3C=serie('C compresion K3'), K4C=serie('C compresion K4'), K3T=serie('C traccion K3'), K4T=serie('C traccion K4'),
    PC=pc, PR=pr, PRT=prt,
    fmax=fm(CIC['N'] / 6e5 * OP['frente'], 2),
    tev_s=fm(OP['t_evento'][0], 1), tev_a=fm(OP['t_evento'][1], 1),
)

plantilla = open(os.path.join(AQUI, 'plantilla_memoria.tex'), encoding='utf-8').read().split('\n')
pre = '\n'.join(plantilla[22:196])   # \documentclass ... estilos TikZ (líneas 23 a 196)
pre = pre.replace('\\pgfplotsset{compat=1.17}', '\\pgfplotsset{compat=1.17}')

CUERPO = r"""
\usepackage{shigley-tikz}
\renewcommand{\Titulo}{Fatiga de barras del puente}
\renewcommand{\Subtitulo}{Puente recuperador de arena · Nómade · subproyecto Scrapper}
\renewcommand{\TituloCorto}{Fatiga de barras}
\renewcommand{\Rev}{9}
\renewcommand{\FechaRev}{9 de diciembre de 2026}
\supuestostrue
\begin{document}
\begin{titlepage}
\centering
\IfFileExists{marca/laurus-logo-sin-bajada.pdf}{\includegraphics[width=4.5cm]{marca/laurus-logo-sin-bajada.pdf}\\[0.6cm]}{\vspace*{2.0cm}}
{\color{grua}\rule{\linewidth}{3pt}}\\[10pt]
{\Huge\bfseries \TipoDoc}\\[6pt]
{\LARGE \Titulo}\\[4pt]
{\large \Subtitulo}\\[8pt]
{\color{grua}\rule{\linewidth}{3pt}}\\[0.8cm]
\begin{tabular}{rl}
Caso & Caso I de ISO 5049-1 (LC 8 a 17 de RISA V19 / 1,5), 7 posiciones del carro\\
Contrapeso & 27,5 kN y 40 kN por separado; gobierna el peor\\
Clase & C (ISO 5049-1 §7.2.1): $N = <<N>>$ ciclos en 5 años\\
\end{tabular}\\[0.6cm]
\small
\begin{tabular}{@{}p{8.4cm}cc@{}}\toprule
Verificación (ISO 5049-1, rige) & Uso & Estado\\\midrule
Riel HEB 120 en nudos y montantes (347, K3) & <<C1U>> & \cumple\\
Barras tubulares, extremos soldados (348, K3) & <<E1U>> & \cumple\\
Extremos a escuadra de R-ALA y cartelas, hoy (442, K4) & <<R1U>> & \nocumple\\
Ídem con el arreglo propuesto (342, K3) & <<P1U>> & \cumple\\
\bottomrule\end{tabular}\\[0.6cm]
\normalsize
\begin{tabular}{rl}
Norma base & ISO 5049-1:1994 (§7, tablas 18, 20 y 21)\\
Control & CIRSOC 301-2018, Apéndice 3 (lado a lado)\\
Cargas & RISA-3D V19, 14 corridas (\texttt{datos-risa/V19/})\\
Geometría & STEP del 7 dic 2026 (\texttt{cad/}, D-37)\\
Cálculo & \texttt{calc.py}, \texttt{curvas.py}, \texttt{step\_heb.py}, \texttt{memoria.py}\\
Elaboró & \Autor\\
Revisión & \Rev{} — \FechaRev\\
\end{tabular}
\vfill
\fcolorbox{warn}{warn!8}{\begin{minipage}{0.88\linewidth}\small\raggedright
\textcolor{warn}{\textbf{CONTIENE SUPUESTOS A VERIFICAR}} (registro en la sección~\ref{sec:sup}):
S-025 curvas digitalizadas; S-034 frente de pila de 1 m; S-035 radios de los tubos; S-036 propiedades del HEB 120;
S-037 corrimiento STEP–RISA; S-038 topes laterales sin definir; S-039 categoría CIRSOC por analogía.
\textbf{A verificar hasta pasar la revisión independiente.}
\end{minipage}}
\end{titlepage}

\tableofcontents
\newpage

% =====================================================================
\section{Objeto, alcance y revisiones}
% =====================================================================
Esta memoria verifica a fatiga todas las barras del puente recuperador (grupos \texttt{1\_} del modelo
RISA V19) con ISO 5049-1:1994, que rige, y con el Apéndice 3 de CIRSOC 301-2018 como control lado a lado.
Se calcula desde cero (pedido del responsable, 9 dic): número de ciclos, clase, curvas de la norma,
puntos de verificación y tensiones.

\textbf{Resultado.} Las barras verifican con los detalles K3, con un máximo de <<C1U>> en el riel HEB 120 (<<C1b>>).
Lo nuevo de esta revisión: los extremos a escuadra de las chapas de cierre R-ALA y de las cartelas G8/G9
soldadas al riel son detalles K4 (tabla 18, n.\textdegree~442) y \textbf{no verifican} en <<nhoy>> barras (máximo <<R1U>>).
Se propone un arreglo simple sobre las piezas ya fabricadas: esquinas redondeadas con radio mayor que 50~mm en cada extremo
libre y finales de cordón amolados. Con eso pasan a K3 y el máximo baja a <<P1U>>.

\textbf{Fuera del alcance:} nudos y uniones (hilo de nudos), carro del redler, topes laterales del riel del carro
(sin definir, S-038) y la rueda del carro sobre el riel (D-48).

\begin{table}[H]\centering\small
\caption{Control de revisiones.}
\begin{tabularx}{\linewidth}{@{}l l X@{}}\toprule
Rev. & Fecha & Cambios\\\midrule
8 & 8 dic 2026 & Primera con RISA V19. Clase C supuesta; ciclos 5,2e5 barridas y 1,3e7 entradas (S-026).\\
9 & 9 dic 2026 & Desde cero. Clase C determinada con §7.2.1 y el funcionamiento real (D-49). Curvas leídas de nuevo
del PDF. Piezas soldadas sobre el HEB medidas en el STEP: extremos a escuadra (K4) y arreglo propuesto.
Control CIRSOC 301 Ap.~3. Liberaciones de la cinta revisadas. No se unifica con la Rev.~3 de la otra sesión (decisión del responsable).\\
\bottomrule\end{tabularx}\end{table}

% =====================================================================
\section{Normas y criterio}
% =====================================================================
\begin{table}[H]\centering\small
\caption{Normas usadas (leídas en la sesión del 9 dic 2026).}
\begin{tabularx}{\linewidth}{@{}l l X@{}}\toprule
Norma & Edición & Uso\\\midrule
ISO 5049-1 & 1994 & Rige. §7.1 (caso I), §7.2.1 (clases), §7.2.2 ($\kappa$), §7.2.3 ($\sigma_{max}$), tabla 18 (casos de construcción), tablas 20 y 21 ($\sigma_D$, clases B y C).\\
CIRSOC 301 & 2018 & Control. Apéndice 3: §3.1 (rango de tensión, $\le 0{,}66F_y$), ec.~(3.1), tabla 3.1 (categorías D, E, E$'$).\\
\bottomrule\end{tabularx}\end{table}

Regla del proyecto (fijada por el responsable el 9 dic 2026): rigen ISO 5049-1 y CIRSOC; AISC 360 solo sirve para
pasar los resultados de IDEA StatiCa a ISO + CIRSOC, y Shigley queda como comparación final. Una norma rige y la otra
va rotulada como control; no se mezclan en una misma verificación. Todo problema que no verifica se entrega con
propuestas simples que no rediseñen lo que ya está en producción.

% =====================================================================
\section{Datos de entrada}
% =====================================================================
\subsection{Esfuerzos}
Se usan las 14 corridas RISA V19 del repo (\texttt{datos-risa/V19/}, D-31): 7 posiciones del carro
(CENTRADO, DERECHA, DERECHA-CENTRO, IZQUIERDA, IZQUIERDA-CENTRO y las dos posiciones extra RUEDA … – CENTRO …)
por 2 contrapesos (27,5 y 40 kN). De cada corrida se leen las fuerzas de sección de las combinaciones 8 a 17
(caso I con $\nu_I = 1{,}5$ ya aplicado) en las 5 estaciones de cada barra, tal como las reporta RISA (D-46).
Convención del reporte: $N>0$ es compresión; kN y kN·m; $M_z$ es el eje fuerte del HEB.

\textbf{Liberaciones.} El reporte no exporta las liberaciones de extremo (S-033). Se revisó la coherencia de los
apoyos de la cinta (M306 y M308 fijos, 20 deslizantes) en los esfuerzos reportados: los deslizantes no
transmiten fuerza longitudinal y los fijos sí. El archivo \texttt{CENTRADO.r3d} de Drive es anterior a la V19
y no se usó.

\subsection{Secciones y material}
\begin{table}[H]\centering\small
\caption{Secciones (módulos resistentes $S$ a los dos ejes).}
\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Sección & Origen & Uso\\\midrule
HEB 120: $A=3400\mmc$, $S_z=144\cmc$, $S_y=52{,}9\cmc$ & Catálogo\supu{S-036} & Riel del carro\\
Tubos 50×50×4,75; 80×80×6,35; 120×120 & Integración numérica con radio exterior $2t$ e interior $t$\supu{S-035} & Resto\\
\bottomrule\end{tabularx}\end{table}
Acero F-24, asimilado a Fe~360 de ISO 5049-1 (registro del subproyecto). Calidad de soldadura K3 en todo el puente.

\subsection{Geometría de las piezas soldadas al riel}
\texttt{step\_heb.py} lee el STEP del 7 dic (D-37) con OpenCascade y lista todos los sólidos a $\le 2\mm$ de cada
HEB 120 (regla de taller: lo que está a $\le 2\mm$ se suelda). Sobre el HEB hay, en cada nudo: la chapa de cierre
R-ALA de $6\times94\mm$ entre las puntas de las alas (largos 100, 300 y 500 mm), el rigidizador transversal R-AL de 6,4 mm,
las cartelas G8/G9 de 6 mm bajo el ala inferior (en el plano del alma) y los tubos de diagonales, montantes y columnas.
El STEP está corrido 56 mm respecto de RISA (S-037): $|x_{RISA}| = |z_{STEP}| - 56\mm$, alineando la columna extrema.

\begin{figure}[!htb]\centering
\begin{tikzpicture}[x=0.2mm,y=0.2mm]
\fill[perfil corte] (-60,0) rectangle (60,11);
\fill[perfil corte] (-60,109) rectangle (60,120);
\fill[perfil corte] (-3.25,11) rectangle (3.25,109);
\draw[chapa corte inv] (60,13) rectangle (66,107);
\draw[chapa corte inv] (-3,-145) rectangle (3,0);
\draw[perfil corte] (-28.6,120) rectangle (28.6,177);
\draw[ext] (66,100) -- (110,130) node[rotulo pieza,anchor=west] {R-ALA $6\times94$ (chapa de cierre)};
\draw[ext] (3,-90) -- (40,-90) node[rotulo pieza,anchor=west] {cartela G8/G9, $e=6$};
\draw[ext] (28.6,160) -- (60,180) node[rotulo pieza,anchor=west] {macizo 2¼″ (riel del carro)};
\draw[ext] (60,5) -- (100,-20) node[rotulo pieza,anchor=west] {HEB 120};
\sgcota{-60,0}{-60,120}{0.7}{120}
\sgcota{-3,-145}{-3,0}{1.2}{145}
\sgcota{66,107}{66,13}{0.5}{94}
\end{tikzpicture}

\medskip
\begin{tikzpicture}[x=0.12mm,y=0.12mm]
\draw[sg/visible] (-600,0) -- (600,0) (-600,120) -- (600,120);
\draw[sg/fina] (-600,11) -- (600,11) (-600,109) -- (600,109);
\draw[chapa vista] (-250,13) rectangle (250,107);
\draw[chapa vista] (-211.3,0) -- (-211.3,-72) -- (-142.4,-144.5) -- (-25,-144.5) -- (-25,-10) -- (-35,0) -- cycle;
\draw[chapa vista] (211.3,0) -- (211.3,-72) -- (142.4,-144.5) -- (25,-144.5) -- (25,-10) -- (35,0) -- cycle;
\draw[perfil] (-25,0) rectangle (25,-230);
\draw[eje] (0,170) -- (0,-250);
\draw[eje gris] (-512.5,170) -- (-512.5,-150);
\node[rotulo,above] at (-512.5,170) {estación 4};
\node[rotulo,above] at (0,170) {nudo (estación 5)};
\fill[bad] (-250,13) circle (6) (250,13) circle (6) (-250,107) circle (6) (250,107) circle (6) (-211.3,0) circle (6) (211.3,0) circle (6);
\node[rotulo pieza] at (130,60) {R-ALA};
\node[rotulo pieza] at (-120,-70) {G8};
\node[rotulo pieza,anchor=west] at (40,-215) {diagonal 50×50};
\sgcota{-250,120}{250,120}{0.45}{500}
\sgcota{-211.3,-145}{211.3,-145}{-1.5}{422,6}
\sgcota{-211.3,0}{-211.3,-72}{-0.6}{72}
\sgcota{-512.5,-145}{0,-145}{-2.2}{512,5}
\node[rotulo,text=bad,anchor=west] at (270,-40) {extremos libres a escuadra};
\end{tikzpicture}
\caption{Riel HEB 120 con las piezas soldadas que salen del STEP. Arriba, corte transversal en un nudo; abajo, vista
lateral desde la R-ALA en el nudo $|x_{RISA}|=2113$ (barra M431, extremo J; estaciones de RISA cada 512,5~mm).
Cotas en mm, desde el eje del nudo y desde los bordes de las piezas. En rojo, los extremos libres a escuadra.}
\label{fig:heb}
\end{figure}

\subsection{Curvas de la norma}
Las curvas $\sigma_D(\kappa)$ de las tablas 20 (clase B) y 21 (clase C) se leen otra vez del PDF de la norma
a 600~dpi con \texttt{curvas.py}: calibración de ejes con la grilla, seguimiento de cada curva por continuidad y
lectura de la menor cuando hay dos trazos. Coinciden con la Rev.~8 dentro de unos 2~MPa (S-025). Fuera del
tramo leído de una curva K4 se toma el último valor leído, que queda del lado seguro porque $\sigma_D$ crece con $\kappa$.

% =====================================================================
\section{Número de ciclos y clase (ISO 5049-1 §7.2.1)}
% =====================================================================
§7.2.1 clasifica por la cantidad de ciclos de tensión de cada elemento en la vida: clase A de $2\times10^4$ a
$2\times10^5$, B de $2\times10^5$ a $6\times10^5$ y C más de $6\times10^5$. Cada barra ve dos familias de ciclos
(D-49): la pasada del carro en cada barrida y los movimientos del puente. Se suman, como dice la cláusula
(lectura aceptada por el responsable el 9 dic).

\textbf{Arena por locación.} Del HTML de secuencias (Drive, \emph{Nomade-Secuencias-Programacion}, 4 nov 2026):
210 eventos de fractura por locación, 185 con perfil estándar y 25 con perfil alternativo (5 pozos $\times$ 42 etapas).
\[ m_{loc} = 185\times<<tev_s>> + 25\times<<tev_a>> = \resultado{<<arena>>\ \mathrm{t}} \]

\textbf{Arena por barrida.} Avance hacia la pila $D=0{,}45\m$, ancho de carril $0{,}725\m$ y 25 carriles
(recorrido de 18,04 m del HTML), frente de pila de 1 m\supu{S-034} y densidad aparente $1{,}6\ \mathrm{t/m^3}$ (responsable, 9 dic):
\[ m_b = 0{,}45\times0{,}725\times25\times1{,}0\times1{,}6 = \resultado{<<tb>>\ \mathrm{t}} \]

\textbf{Barridas en la vida.} Vida de 5 años (responsable) y 13 locaciones por año: $<<nloc>>$ locaciones.
\[ N_b = \frac{m_{loc}}{m_b}\,n_{loc} = \frac{<<arena>>}{<<tb>>}\times<<nloc>> = <<bl>>\times<<nloc>> = \resultado{<<Nb>>} \]
El carro hace un movimiento en U: al llegar al final arranca en el otro sentido, así que pasa una vez por cada
barra en cada barrida.

\textbf{Movimientos del puente.} Dos por barrida (D-38): $N_p = 2N_b = <<Np>>$.
\[ N = N_b + N_p = \resultado{<<N>>} > 6\times10^5 \ \Rightarrow\ \textbf{clase C} \]
Con solo las barridas sería clase B; se usa C por la suma literal de §7.2.1.

% =====================================================================
\section{Método de verificación}
% =====================================================================
\textbf{Tensión normal} en las cuatro esquinas de cada sección, para cada estación, posición y combinación:
\[ \sigma = \frac{1}{\nu_I}\left(-\frac{N}{A} \pm \frac{M_y}{S_y} \pm \frac{M_z}{S_z}\right),\qquad \nu_I=1{,}5 \]
\textbf{Ciclo} (§7.2.2 y §7.2.3): $\sigma_{max}$ es la de mayor valor absoluto entre las 7 posiciones y las 10
combinaciones, con su signo; $\sigma_{min}$ es el extremo algebraico opuesto; $\kappa = \sigma_{min}/\sigma_{max}$.
\[ U = \frac{|\sigma_{max}|}{\sigma_D(\kappa)} \le 1 \]

\textbf{Puntos verificados} (tabla 18):
\begin{itemize}[nosep]
\item Barras tubulares soldadas en sus extremos (estaciones 1 y 5): n.\textdegree~348, K3.
\item Cordón inferior 120×120 y riel HEB 120, continuos con piezas soldadas: n.\textdegree~347, K3. El HEB en las 5 estaciones
(montante soldado a mitad de barra).
\item Extremos libres a escuadra de R-ALA y cartelas (figura~\ref{fig:heb}): n.\textdegree~442, K4 (aprobado por el responsable
el 9 dic). Se toman las dos estaciones de RISA que encierran el extremo, sin interpolar.
\item Los mismos extremos con el arreglo propuesto: n.\textdegree~342, K3.
\end{itemize}
En total <<nptos>> puntos (barra $\times$ estación $\times$ esquina $\times$ contrapeso).

% =====================================================================
\section{Ejemplo resuelto: riel HEB 120, barra M431, estación 4}
% =====================================================================
Esquina $+y,+z$, contrapeso 40 kN. El máximo absoluto aparece con el carro en RUEDA IZQ – CENTRO DERECHO, LC 10:
$N=<<ejN>>\kN$, $M_y=<<ejMy>>\kNm$, $M_z=<<ejMz>>\kNm$.
\begin{align*}
\sigma_{max} &= \frac{1}{1{,}5}\left(-\frac{<<ejN>>\times10^3}{3400} + \frac{<<ejMy>>\times10^6}{52{,}9\times10^3} + \frac{<<ejMz>>\times10^6}{144\times10^3}\right)\\
&= \frac{<<t1>> <<t2>> <<t3>>}{1{,}5} = \resultado{<<EJs>>\MPa}
\end{align*}
El otro extremo es con el carro en IZQUIERDA, LC 11 ($N=<<eoN>>\kN$, $M_y=<<eoMy>>\kNm$, $M_z=<<eoMz>>\kNm$):
$\sigma_{min} = <<EJo>>\MPa$, así que $\kappa = <<EJo>>/(<<EJs>>) = <<EJk>>$ (compresión–compresión).
\begin{itemize}[nosep]
\item Riel en el nudo (347, K3, tabla 21 compresión): $\sigma_D = <<EJsD>>\MPa$, $U = <<EJU>>$: \cumple.
\item Extremo a escuadra de la R-ALA y de la cartela G8 en esta estación (442, K4): $\sigma_D = <<EJRsD>>\MPa$, $U = <<EJRU>>$: \nocumple.
\item Con el arreglo propuesto (342, K3): $\sigma_D = <<EJPsD>>\MPa$, $U = <<EJPU>>$: \cumple.
\end{itemize}
Orden de magnitud: $|\sigma_{max}| \approx 100\MPa$ con $\kappa \approx 0{,}2$ está bajo el tope de 160~MPa de Fe~360 y es
coherente con un riel continuo cargado por la rueda del carro y la compresión del cordón superior.

% =====================================================================
\section{Resultados por grupo de barras}
% =====================================================================
\begin{table}[H]\centering\scriptsize
\caption{Peor punto de cada grupo (detalles K3). $\sigma$ en MPa.}
\begin{tabularx}{\linewidth}{@{}X l c l c r r r r l@{}}\toprule
Grupo & Barra & Est. & Detalle (tabla 18) & CP [kN] & $\sigma_{max}$ & $\kappa$ & $\sigma_D$ & $U$ & Estado\\\midrule
<<GRUPOS>>
\bottomrule\end{tabularx}\end{table}

\begin{figure}[H]\centering
\begin{tikzpicture}
\begin{axis}[width=0.95\linewidth,height=7.5cm,xmin=-0.2,xmax=0.7,ymin=0,ymax=170,
  xlabel={$\kappa=\sigma_{min}/\sigma_{max}$},ylabel={$|\sigma|$ [MPa]},grid=major,grid style={gray!25},
  legend style={font=\scriptsize,at={(0.02,0.98)},anchor=north west},title={\small Riel HEB 120, compresión, clase C (tabla 21)}]
\addplot[thick,ok] coordinates {<<K3C>>}; \addlegendentry{$\sigma_D$ K3}
\addplot[thick,bad] coordinates {<<K4C>>}; \addlegendentry{$\sigma_D$ K4}
\addplot[only marks,mark=*,mark size=1.2pt,acero] coordinates {<<PC>>}; \addlegendentry{nudos y montantes (347)}
\addplot[only marks,mark=triangle*,mark size=2pt,bad] coordinates {<<PR>>}; \addlegendentry{extremos a escuadra (442 hoy; 342 propuesta)}
\end{axis}
\end{tikzpicture}
\caption{Puntos verificados del riel (peor por barra) sobre las curvas leídas de la tabla 21. Un triángulo sobre la
curva K4 no verifica hoy; bajo la curva K3 verifica con el arreglo. Los puntos en tracción del riel están en la tabla~\ref{tab:rala}.}
\end{figure}

% =====================================================================
\section{Extremos a escuadra sobre el riel: hallazgo y arreglo}
% =====================================================================
\textbf{Hoy.} La R-ALA termina recta y su cordón longitudinal llega a la punta del ala del HEB; la cartela G8/G9
baja a escuadra los últimos 72 mm antes del chaflán. Es el caso 442 de la tabla 18 (\emph{parts of stiffeners finishing
in right angles fixed by fillet weld parallel to the stress direction}), K4. La norma no tiene variante K3 para un
extremo a escuadra.

\begin{table}[H]\centering\scriptsize
\caption{Extremos libres con $U>0{,}8$ hoy, peor estación de cada barra; $|x|$ del extremo en mm de RISA.}
\label{tab:rala}
\begin{tabularx}{\linewidth}{@{}l c X c r r r r r r@{}}\toprule
Barra & Est. & Extremos en la estación & CP & $\sigma_{max}$ & $\kappa$ & $\sigma_D$ K4 & $U$ hoy & $\sigma_D$ K3 & $U$ arreglo\\\midrule
<<RALA>>
\bottomrule\end{tabularx}\end{table}

\textbf{Propuesta (sin rediseño).} Se redondean las esquinas de cada extremo libre con un radio mayor que 50~mm,
tangente a la línea del cordón, y se amolan los finales de cordón; los últimos $10e = 60\mm$ del cordón quedan con
calidad especial (K3, como todo el puente). En la cartela alcanza una esquina con $R=60\mm$. En la R-ALA, de 94~mm de alto,
un radio mayor que 47~mm no entra en las dos esquinas: se cortan dos arcos de $R=100\mm$, cada uno tangente a su cordón, que se
cortan en el eje de la chapa (punta ojival de 85~mm). Es el caso 342 (\emph{corners cut off}, $r>50\mm$), K3, con los finales
amolados que pide también el caso 341. Se hace con plantilla, amoladora y corte manual: no cambia las piezas ni el
armado. El recorte de la cartela queda lejos del tubo de la diagonal; su efecto sobre el nudo lo confirma el hilo de nudos.

\begin{figure}[H]\centering
\begin{tikzpicture}[x=0.16mm,y=0.16mm]
\begin{scope}
\node[rotulo,font=\bfseries] at (100,150) {HOY};
\draw[sg/visible] (-60,0) -- (260,0) (-60,120) -- (260,120);
\draw[chapa vista] (-60,13) -- (150,13) -- (150,107) -- (-60,107);
\draw[chapa vista] (-60,0) -- (111.3,0) -- (111.3,-72) -- (60,-125) -- (-60,-125);
\fill[soldadura] (-60,10) rectangle (150,13) (-60,107) rectangle (150,110) (-60,-3) rectangle (111.3,0);
\fill[bad] (150,13) circle (5) (150,107) circle (5) (111.3,0) circle (5);
\node[rotulo,text=bad,anchor=west] at (155,60) {442, K4};
\end{scope}
\begin{scope}[shift={(460,0)}]
\node[rotulo,font=\bfseries,text=nueva] at (60,150) {PROPUESTA};
\draw[sg/visible] (-60,0) -- (260,0) (-60,120) -- (260,120);
\draw[chapa vista] (-60,13) -- (65.2,13) arc[start angle=-90,end angle=-32,radius=100] arc[start angle=32,end angle=90,radius=100] -- (-60,107);
\draw[nueva,thick,dashed] (65.2,13) -- (150,13) -- (150,107) -- (65.2,107);
\draw[chapa vista] (-60,0) -- (51.3,0) arc[start angle=90,end angle=0,radius=60] -- (111.3,-72) -- (60,-125) -- (-60,-125);
\draw[nueva,thick,dashed] (51.3,0) -- (111.3,0) -- (111.3,-60);
\fill[soldadura] (-60,10) rectangle (65.2,13) (-60,107) rectangle (65.2,110) (-60,-3) rectangle (51.3,0);
\draw[ext] (120,90) -- (175,110) node[rotulo,anchor=west] {$R=100$ (punta ojival)};
\draw[ext] (95,-20) -- (175,-20) node[rotulo,anchor=west] {$R=60$};
\node[rotulo,text=nueva,anchor=west] at (175,60) {342, K3};
\node[rotulo,anchor=west] at (175,-45) {finales de cordón amolados};
\end{scope}
\end{tikzpicture}
\caption{Extremo de R-ALA (arriba, entre las alas) y de cartela (abajo, bajo el ala inferior). HOY a la izquierda y
PROPUESTA a la derecha, con lo que se recorta en trazo naranja. Escala 1:2 aproximada; resto según STEP. Esquema 3D interactivo: \url{https://claude.ai/artifact/5xEiaAGdZ4BJjyZKQVpJbm}.}
\end{figure}

Con el arreglo ninguna barra supera 1: máximo <<P1U>> (<<P1b>>). La alternativa de chaflán recto a $60^\circ$ (caso 341)
también verifica por ISO, pero en el control CIRSOC queda en categoría E (sección~\ref{sec:cirsoc}); por eso se recomienda el radio.
Mientras no se decida, \textbf{el veredicto de esas <<nhoy>> barras es ``No verifica''} y aplica el criterio de la norma: una unión
que no verifica no se produce sin el arreglo.

% =====================================================================
\section{Control CIRSOC 301-2018, Apéndice 3}\label{sec:cirsoc}
% =====================================================================
Control lado a lado, rotulado; no cambia el veredicto de ISO 5049-1. Rango de tensión
$\Delta\sigma = |\sigma_{max}-\sigma_{min}|$ con las mismas cargas (de servicio, sin $\nu_I$) y $N = <<N>>$ variaciones en la vida (definición de $N$ de la ec.~3.1).
\[ F_{SR} = \left(\frac{327\,C_f}{N}\right)^{0{,}333} \ge F_{TH} \qquad \text{(ec. 3.1)} \]
\begin{itemize}[nosep]
\item Hoy: el texto de 7.1 (piezas accesorias largas, $a>100\mm$, $b>20\mm$, categoría E$'$, $C_f=3{,}9\times10^8$, $F_{TH}=18\MPa$)
habla de soldadura a tope de penetración completa; se aplica por analogía a los filetes\supu{S-039}.
$F_{SR} = <<FSRE1>>\MPa$; el peor $\Delta\sigma = <<RCds>>\MPa$ da <<RCU>>: \nocumple{} (<<ngtrc>> barras sobre 1).
\item Arreglo propuesto: 7.2, soldadura de filete con radio de transición $R>50\mm$ y soldadura pulida: categoría D,
$C_f=22\times10^8$, $F_{TH}=48\MPa$. $F_{SR} = <<FSRD>>\MPa$; peor <<PCU>>: \cumple.
\item Con chaflán recto a $60^\circ$ en vez del radio ($R\le50\mm$): categoría E, $F_{SR} = <<PCEf>>\MPa$, peor <<PCEU>>: no alcanza.
\item Tensión máxima de servicio $\le 0{,}66F_y = 155{,}1\MPa$ ($F_y=235\MPa$, F-24): peor $|\sigma| = <<U66s>>\MPa$ en <<U66b>>, <<U66>>: \cumple.
\end{itemize}
Para las barras tubulares CIRSOC 301 Ap.~3 no trae una categoría de nudo de tubos; ese control no se hace aquí.

% =====================================================================
\section{Resumen}
% =====================================================================
\begin{enumerate}[nosep]
\item Clase C por §7.2.1: $<<N>>$ ciclos en 5 años (barridas más movimientos del puente).
\item Todas las barras verifican con los detalles K3: riel HEB <<C1U>>, <<E1g>> <<E1U>>.
\item Los extremos a escuadra de R-ALA y cartelas G8/G9 (K4) no verifican en <<nhoy>> barras del riel, hasta <<R1U>>.
\item Arreglo recomendado: esquinas redondeadas ($R=60\mm$ en cartelas, $R=100\mm$ ojival en R-ALA) y cordones amolados en cada extremo libre: ISO <<P1U>>, CIRSOC <<PCU>>.
\end{enumerate}

% =====================================================================
\section{Pendientes}
% =====================================================================
\begin{enumerate}[nosep]
\item Responsable: aprobar el arreglo y la clasificación 342 de los extremos con radio (interpretación).
\item Responsable: confirmar la analogía CIRSOC 7.1 para filetes (S-039).
\item Topes laterales del riel del carro: sin definir (S-038). Si se sueldan con extremos a escuadra sobre el HEB, son K4 y no verifican.

\item Revisión independiente antes de emitir.
\end{enumerate}

% =====================================================================
\section{Registro de supuestos}\label{sec:sup}
% =====================================================================
\begin{table}[H]\centering\small
\begin{tabularx}{\linewidth}{@{}l X X@{}}\toprule
ID & Supuesto & Impacto\\\midrule
S-025 & Curvas de las tablas 20 y 21 digitalizadas ($\pm2\MPa$) & Todas las $U$\\
S-034 & Frente de pila por barrida: 1 m & Ciclos; con más de <<fmax>> m sería clase B\\
S-035 & Radios de los tubos: exterior $2t$, interior $t$ & Módulos de los tubos\\
S-036 & HEB 120 con propiedades de catálogo & Tensiones del riel\\
S-037 & Corrimiento STEP–RISA de 56 mm & Ubicación de los extremos en las estaciones\\
S-038 & Topes laterales del riel sin definir & Posibles extremos K4 adicionales\\
S-039 & CIRSOC 7.1 (a tope) aplicado por analogía a filetes & Solo el control\\
\bottomrule\end{tabularx}\end{table}

% =====================================================================
\section{Verificación antes de emitir (normas §15)}
% =====================================================================
\begin{itemize}[nosep]
\item Datos cotejados con su fuente: RISA V19, STEP del 7 dic, HTML de secuencias, PDF de ISO 5049-1 y de CIRSOC 301.
\item Cláusulas leídas en la sesión: ISO 5049-1 §7, tabla 18 (341, 342, 347, 348, 442), tablas 20 y 21; CIRSOC 301 Ap.~3 §3.1, §3.2, tabla 3.1 (7.1, 7.2).
\item Aritmética: toda por script (\texttt{calc.py}); el ejemplo resuelto se comprueba contra el script.
\item Revisión independiente: pendiente.
\end{itemize}

% =====================================================================
\section{Scripts y archivos}
% =====================================================================
\begin{itemize}[nosep]
\item \texttt{step\_heb.py}: piezas soldadas sobre el HEB desde el STEP $\to$ \texttt{step\_heb.json}.
\item \texttt{curvas.py}: lectura de las tablas 20 y 21 del PDF $\to$ \texttt{curvas.json} y \texttt{curvas\_control.png}.
\item \texttt{calc.py}: ciclos, tensiones, $\kappa$, $\sigma_D$, $U$ y control CIRSOC $\to$ \texttt{fat\_datos.json}.
\item \texttt{memoria.py}: esta memoria.
\end{itemize}

\begin{thebibliography}{9}
\bibitem{iso} ISO 5049-1:1994. \emph{Mobile equipment for continuous handling of bulk materials — Part 1: Rules for the design of steel structures}.
\bibitem{cirsoc} CIRSOC 301-2018. \emph{Reglamento Argentino de Estructuras de Acero para Edificios}, Apéndice 3.
\end{thebibliography}
\end{document}
"""

tex = pre + CUERPO
for k, v in V.items():
    tex = tex.replace(f'<<{k}>>', v)
assert '<<' not in tex, tex[tex.index('<<') - 80: tex.index('<<') + 80]
open(os.path.join(AQUI, SALIDA + '.tex'), 'w', encoding='utf-8').write(tex)
for _ in range(2):
    r = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', SALIDA + '.tex'], cwd=AQUI,
                       capture_output=True, text=True, errors='replace')
print('pdflatex', r.returncode)
