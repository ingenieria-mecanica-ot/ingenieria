"""Memoria de cálculo (formato C): barras del puente a resistencia. Lee datos.json (calc.py).
Uso: python3 calc.py && python3 memoria.py  ->  salida/memoria-puente-barras.pdf"""
import json, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent / 'lib')]
import base as B
import risa
from doc import Doc, fm, al, paso, chequeo, estado, tabla, esc
import dibujos as DB_
from calc import Fn
from esquemas import mohr, principales

D = json.load(open(AQUI / 'datos.json'))
RES, ISO, CAP, CT = D['res'], D['iso'], D['cap'], D['ctrl']
ALIAS = {'IZQUIERDA': 'IZQ', 'IZQUIERDA-CENTRO': 'IZQ-C', 'RUEDA DER - CENTRO IZQUIERDO': 'RD-CI', 'CENTRADO': 'CEN',
         'RUEDA IZQ - CENTRO DERECHO': 'RI-CD', 'DERECHA-CENTRO': 'DER-C', 'DERECHA': 'DER'}
ORDEN = sorted(RES, key=lambda s: -RES[s]['U']['U'])
PHI = 0.90
RD = D['rueda']                                                     # reacción de rueda sobre el riel
R2 = 235 * 6.5 * 2.5 * 23 / 1e3; R3 = .40 * 6.5 ** 2 * (200e3 * 235 * 11 / 6.5) ** .5 / 1e3
DB, AL = D['doble'], D['alabeo']
FJ = json.load(open(AQUI / 'fatiga.json'))
LB = (74 / 6.5) / (AL['Lmax'] / 120); assert LB <= 1.7 and AL['Mz'] < 235 * 144e3 / 1e6
R4 = 6.6e6 * 6.5 ** 3 * 11 / 74 ** 2 * .4 * LB ** 3 / 1e3           # J10-7 con αs·Mr < My


def pos(r):
    return ALIAS[r['pos']]


def comb(r, barra=True):
    return (f"{r['barra']} · " if barra else '') + f"LC {r['lc']} ({r['caso']}) · {pos(r)}"


G = RES[ORDEN[0]]['U']


def equilibrio(r):
    """Cuerpo libre del tramo del riel, leído de los esfuerzos de las cinco secciones: nudo intermedio en L/2, rueda entre las secciones 4 y 5."""
    f, L = r['f5'], r['Lb']; h = L / 4e3; V = [q[1] for q in f]; M = [q[5] for q in f]
    w = (V[0] - V[1]) / h; assert abs((V[2] - V[3]) / h - w) < .01 and V[2] - V[1] > 5 and V[3] - V[4] > 5
    Rn = V[2] - V[1] + w * h; P = V[3] - V[4] - w * h; Mn = M[2] - (M[1] - (V[1] - w * h / 2) * h)
    F1, F5 = V[0], -V[4]; xw = (F5 * L + Rn * L / 2 - w * L ** 2 / 2e3 + (M[0] - M[4] + Mn) * 1e3) / P
    d_ = xw / 1e3 - 3 * h; assert 0 < d_ < h and abs(M[4] - (M[3] - (V[3] * d_ - w * d_ ** 2 / 2) - (V[4] * (h - d_) + w * (h - d_) ** 2 / 2))) < .02      # el tramo 4-5 cierra solo
    return dict(L=L, N1=f[0][0], N5=f[4][0], F1=F1, F5=F5, R=Rn, xn=L / 2, P=P, xw=xw, Mn=Mn, M1=M[0], M5=M[4], w=w, dF=F1 + F5 + Rn - P - w * L / 1e3)


Uiso = max(ISO[s]['U'] for s in ISO)
Uv = max(RES[s]['Uv']['Uv'] for s in RES)
Utub = max((RES[s]['U'] for s in RES if B.SHAPE[s] in B.PERFIL), key=lambda r: r['U'])

d = Doc('Barras del puente recuperador: resistencia', 'Puente recuperador Scrapper (Nómade)',
        'Barras del puente, resistencia', rev='2', fecha='22 de diciembre de 2026')
d.contenido = 'pieza, fatiga'
d.portada([('Riel HEB 120, compresión y flexión (AISC H1)', G['U'], G['U'] >= RD['R'] / R2),
           ('Tubos, axil, flexión, corte y torsión (AISC H1, H3)', Utub['U'], False),
           ('Corte y torsión, todas las barras (AISC G, H3)', Uv, False),
           ('Alma del riel bajo la rueda (AISC J10.2)', RD['R'] / R2, G['U'] < RD['R'] / R2),
           ('Control ISO 5049-1 §5.3, todas las barras', Uiso, False),
           ('Control ISO 5049-1 §7, fatiga (no rige; ver Propuestas)', max(r['iso']['U'] for r in FJ.values()), False)],
          'AISC 360-22 (rige); ISO 5049-1:1994 (cargas y control)',
          'RISA-3D V28, siete posiciones del carro, contrapeso 35~kN',
          'Modelo estructural V28', 'memorias/puente/barras/calc.py',
          'S-046 (radios de los tubos), S-047 (propiedades del HEB 120), S-U08 (análisis directo del modelo).')

# ------------------------------------------------------------------ 1 objeto
d.add(r"""
\section{Objeto, alcance y revisiones}
Se verifican a resistencia todas las barras del reticulado del puente recuperador, con los esfuerzos del modelo estructural.
\begin{itemize}[nosep]
\item \textbf{Incluye:} riel HEB 120 (cordón superior), cordón inferior 120$\times$120, diagonales Pratt, montantes, columnas, transversales, cruces, refuerzos de extremo y salientes (grupos \texttt{1\_} del modelo).
\item \textbf{Combinaciones:} LC 8 a 17 (caso I), 18 a 53 y 97 a 132 (caso II, las últimas con rozamiento de la cinta) y 54 a 68 (caso III). Las LC 69 a 93 (vuelco) y 94 a 96 (servicio) no son de resistencia.
\item \textbf{Nudos y uniones:} la rotura de la sección neta de los tubos ranurados (D2-2, en las memorias de cada nudo; el cordón inferior, en UA-1) y las chapas, cordones, paredes de tubo en el nudo y bulones tienen su propia memoria (NS-1 a NS-10 y UA-1 a UA-7).
\item \textbf{Fuera del alcance:} fatiga de las barras; postes de la unión cinta--puente (memoria propia); testeras comerciales; carro del redler; contacto rueda--barra de rodadura y flexión local del ala del riel.
\end{itemize}
\begin{table}[H]\centering\small\caption{Control de revisiones.}
\begin{tabular}{@{}llp{10cm}@{}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 14 dic 2026 & Emisión.\\
1 & 22 dic 2026 & Emisión a resistencia según AISC 360-22, con las corridas V23 del modelo estructural.\\
2 & 22 dic 2026 & Emisión con el alma del riel en los extremos de cada tramo, el alabeo del riel y las diagonales con su largo completo.\\\bottomrule\end{tabular}\end{table}
""")

# ------------------------------------------------------------------ 2 normas
d.add(r"""
\section{Normas y criterios de cálculo}
""" + tabla('Norma & Cláusulas & Uso', [
    'ANSI/AISC 360-22 & B4.1, B4.2; D2; E3; F7.1; G4; H1.1; H3.1 a H3.3; J10.2 a J10.4; apéndice 3 & Rige: resistencia (LRFD) y fatiga de las barras',
    'ISO 5049-1:1994 & §5.3; §7 & Combinaciones y coeficiente $\\nu$; control por tensión de comparación',
    'IRAM-IAS U 500-2592 / U 500-42 & t.~1 / t.~1 & Tubos TE-20; perfiles F-24'],
    '@{}p{4.2cm}p{5.0cm}p{5.8cm}@{}', 'Normas aplicadas.') + r"""
\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo ya llevan el coeficiente $\nu$ de la ISO (caso~I 1,5; II 1,33; III 1,2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$. ISO: tensión $\times\nu$ contra $F_y$ sin dividir. \hfill\textit{Decisión interna D-65, D-66}
\item Cada verificación usa los esfuerzos de una sola combinación y una posición del carro, tal como salen del reporte. \hfill\textit{Decisión interna D-46, D-68}
\item Espesor de los tubos con costura: $t_d = 0{,}93\,t$. El modelo estructural ya lo trae cargado; no se corrige otra vez. \hfill\textit{Norma AISC 360-22 B4.2}
\item Longitud de pandeo: la del modelo, distancia entre nudos con $K = 1$ (Análisis Directo). Las diagonales Pratt y las cruces están partidas en su cruce soldado, que las arriostra fuera del plano; la sección \ref{sec:doble} repite la verificación con el largo completo. \hfill\textit{Norma AISC 360-22 C3}
\item Riel HEB: capacidades del modelo, calculadas con $F_y$ = 235~MPa (acero F-24).
\item El modelo usa el Método de Análisis Directo (rigidez $0{,}8\,EA$ y $0{,}8\,\tau_b EI$), sin cargas nocionales. \hfill\textit{Supuesto S-U08}
\item Factor de seguridad global limpio: $n = \nu/(U\,\phi)$. \hfill\textit{Decisión interna D-66}
\end{enumerate}
""")

# ------------------------------------------------------------------ 3 datos
dd = risa.corrida(risa.AMBAS[0])
lin = []
for m, (i, j, st) in dd['M'].items():
    if st not in B.SHAPE: continue
    a, b = dd['N'][i], dd['N'][j]
    if abs(a[2] - 750) > 1 or abs(b[2] - 750) > 1: continue
    col = {'1_Larguero HEB120': 'grua,line width=1.6pt', '1_Larguero C120': 'acero,line width=1.4pt'}.get(st, 'black!70,line width=0.6pt')
    lin.append(f"\\draw[{col}] ({a[0]/1000:.3f},{a[1]/1000:.3f})--({b[0]/1000:.3f},{b[1]/1000:.3f});")
elev = r"\begin{figure}[H]\centering\begin{tikzpicture}[x=0.72cm,y=0.72cm]" + '\n'.join(lin) + r"""
\draw[<->] (-10.313,-0.45)--(10.313,-0.45) node[midway,fill=white,font=\scriptsize]{20\,626 (ejes de columnas extremas)};
\draw[<->] (11.0,0.25)--(11.0,2.2) node[midway,right,font=\scriptsize]{1\,950};
\node[font=\scriptsize,grua,above] at (-6,2.25) {riel HEB 120};
\node[font=\scriptsize,acero,below] at (-6,0.2) {cordón inferior 120$\times$120};
\end{tikzpicture}
\caption{Elevación de un plano del reticulado (plano $z=+750$ del modelo estructural). Cotas en mm.}\label{fig:elev}\end{figure}
"""
per = lambda k: k.replace('X', '$\\times$').replace('.', ',')
secs = [f"{per(k)} & {fm(c['tn'],2)} & {fm(c['t'],2)} & {fm(c['A'],0)} & {fm(c['r'],1)} & {fm(c['Z']/1e3,1)} & {fm(c['C']/1e3,1)} & {fm(c['ht'],1)}" for k, c in CAP.items()]
caps = [f"{per(k)} & {fm(c['Pnt'],0)} & {fm(c['Mn'],2)} & {fm(c['Vn'],0)} & {fm(c['Tn'],2)} & {fm(c['Pnt_mod'],0)} & {fm(c['Mn_mod'],2)}" for k, c in CAP.items()]
d.add(r"""
\section{Datos de entrada}
\subsection{Geometría}
""" + elev + r"""
El puente tiene 20,5~m de luz y 1,95~m entre ejes de cordones, en dos mitades unidas en $x=0$. Las barras y sus secciones son las del modelo estructural.
\subsection{Materiales y secciones}
""" + tabla('Tubo & $t$ & $t_d$ & $A$ & $r$ & $Z$ & $C$ & $h/t_d$', secs, '@{}lrrrrrrr@{}',
            'Secciones de cálculo de los tubos (mm, mm², cm³), con radio exterior $2\\,t_d$ e interior $t_d$ (Supuesto S-046).') + r"""
\begin{itemize}[nosep]
\item Tubos con costura TE-20 (IRAM-IAS U 500-2592): $F_y = 220$~MPa, $F_u = 310$~MPa. \hfill\textit{Decisión interna D-119}
\item Riel HEB 120, F-24 (IRAM-IAS U 500-42): $F_y = 235$~MPa, $F_u = 360$~MPa. \hfill\textit{Decisión interna D-94}
\item Propiedades del HEB 120 para corte, alabeo, fatiga y control ISO: $A$ = """ + fm(B.HEB120['A'], 0) + r"""~mm². \hfill\textit{Supuesto S-047}
\end{itemize}
""")

# ------------------------------------------------------------------ 4 nomenclatura
d.add(r"\section{Nomenclatura}" + tabla('Símbolo & Qué es & Unidad & Origen', [
    '$N$ ($P_r$) & Fuerza axial; compresión positiva & kN & Modelo estructural',
    '$V_y, V_z, T$ & Cortes y momento torsor & kN; kN\\,m & Modelo estructural',
    '$M_y, M_z$ & Momentos flectores & kN\\,m & Modelo estructural',
    '$t_d$ & Espesor de diseño del tubo, $0{,}93\\,t$ & mm & AISC B4.2',
    '$A, r, Z$ & Área, radio de giro y módulo plástico & mm², mm, mm³ & Cálculo',
    '$C$ & Constante de torsión del tubo & mm³ & AISC H3.1',
    '$L_c$ & Longitud de pandeo & mm & Modelo estructural',
    '$F_e, F_n$ & Tensión de pandeo elástico y nominal & MPa & AISC E3',
    '$P_c, M_c, V_c, T_c$ & Resistencias de diseño ($\\phi R_n$) & kN; kN\\,m & AISC D2, E3, F7, G4, H3',
    '$\\sigma, \\tau, \\sigma_{cp}$ & Tensión normal, tangencial y de comparación & MPa & ISO 5049-1 §5.3',
    '$\\nu$ & Coeficiente del caso de carga & --- & ISO 5049-1',
    '$R, R_n$ & Reacción de una rueda; resistencia nominal del alma & kN & Modelo estructural; AISC J10',
    '$t_w, t_f, k, l_b$ & Alma, ala y raíz del HEB; largo de apoyo & mm & Perfil; AISC J10',
    '$h, L_b, C_r$ & Alma entre acuerdos; tramo del riel entre nudos; coeficiente del pandeo lateral del alma & mm; mm; MPa & Perfil; modelo; AISC J10.4',
    '$I_w, J, a$ & Constante de alabeo; de torsión uniforme; longitud característica & mm$^6$; mm$^4$; mm & Perfil (S-047)',
    '$h_o, \\sigma_w$ & Distancia entre centros de alas; tensión normal de alabeo & mm; MPa & Perfil; cálculo',
    '$U$ & Relación demanda/capacidad (DCR) & --- & Cálculo',
    '$n$ & Factor de seguridad global limpio & --- & D-66'],
    '@{}p{2.7cm}p{7.0cm}p{2.2cm}p{3.2cm}@{}', None, size='footnotesize'))

# ------------------------------------------------------------------ 5 resumen
fil = []
for s in ORDEN:
    r = RES[s]['U']; b = (lambda x: f"\\textbf{{{x}}}") if s == ORDEN[0] else (lambda x: x)
    n = B.NU[r['caso']] / (r['U'] * PHI)
    fil.append(f"{b(B.NOMBRE[s])} & {comb(r)} & {r['ec'].strip('*')} & {b(fm(r['U'], 2))} & {fm(RES[s]['Uv']['Uv'], 2)} & {fm(ISO[s]['U'], 2)} & {fm(n, 2)} & {estado(max(r['U'], RES[s]['Uv']['Uv'], ISO[s]['U']))}")
d.add(r"""
\section{Resumen de verificaciones}
Una fila por grupo de barras: la barra, la combinación y la posición del carro con mayor uso, buscadas entre las siete corridas.
""" + tabla('Grupo & Barra y combinación & Ec. & $U$ & $U_{V,T}$ & $U_{ISO}$ & $n$ & Estado', fil,
            r'@{}>{\raggedright\arraybackslash}p{3.3cm}>{\raggedright\arraybackslash}p{4.9cm}lccccl@{}',
            'Resumen: $U$ interacción AISC (H1 o H3); $U_{V,T}$ corte y torsión; $U_{ISO}$ control. La fila en negrita gobierna.', size='footnotesize'))

# ------------------------------------------------------------------ 6 demanda
fil = [f"{B.NOMBRE[s]} & {comb(RES[s]['U'])} & {RES[s]['U']['est']} & " + ' & '.join(fm(x, 2) for x in RES[s]['U']['f']) for s in ORDEN]
d.add(r"""
\section{Demanda}
Esfuerzos $\times\nu$ de la combinación que gobierna cada grupo, en la sección de reporte indicada (1 a 5 a lo largo de la barra).
""" + tabla('Grupo & Barra y combinación & Sec. & $N$ & $V_y$ & $V_z$ & $T$ & $M_y$ & $M_z$', fil,
            r'@{}>{\raggedright\arraybackslash}p{3.0cm}>{\raggedright\arraybackslash}p{4.4cm}crrrrrr@{}',
            'Esfuerzos de cálculo (kN, kN\\,m; compresión positiva).', size='scriptsize'))

# ------------------------------------------------------------------ 7 resistencia de los tubos
c = CAP['80X80X6.35']
d.add(r"\section{Resistencia de las secciones tubulares}" +
      paso('Clasificación', al(rf"\frac{{h}}{{t_d}} &\le {fm(max(x['ht'] for x in CAP.values()), 1)} \;<\; 1{{,}}12\sqrt{{E/F_y}} = {fm(c['lim_f'], 1)}"),
           'AISC 360-22 t.~B4.1a, t.~B4.1b', 'La pared más esbelta de los tres tubos cumple el límite más exigente (ala en flexión): sección compacta, sin pandeo local.') +
      paso('Tracción', al(r"P_c &= \phi\,F_y\,A,\qquad \phi = 0{,}90"), 'AISC 360-22 D2 (D2-1)', 'Resistencia a tracción por fluencia de toda la sección.') +
      paso('Flexión', al(r"M_c &= \phi\,F_y\,Z,\qquad \phi = 0{,}90"), 'AISC 360-22 F7.1 (F7-1)', 'Resistencia a flexión: la sección compacta llega al momento plástico.') +
      paso('Corte', al(r"V_c &= \phi\cdot0{,}6\,F_y\,(2\,h\,t_d)\,C_{v2},\qquad C_{v2} = 1"), 'AISC 360-22 G4 (G4-1)', 'Resistencia a corte de las dos paredes paralelas a la fuerza.') +
      paso('Torsión', al(r"C &= 2(B-t_d)^2t_d - 4{,}5(4-\pi)\,t_d^3,\qquad T_c = \phi\cdot0{,}6\,F_y\,C"), 'AISC 360-22 H3.1 (H3-1, H3-3)', 'Resistencia a torsión de la sección cerrada.') +
      tabla('Tubo & $P_c$ tracción & $M_c$ & $V_c$ & $T_c$ & $P_c$ modelo & $M_c$ modelo', caps, '@{}lrrrrrr@{}',
            'Resistencias de diseño con $t_d$ (kN, kN\\,m). Las dos últimas columnas son las que informa el modelo, con el mismo espesor.'))

NUM = {s: i + 1 for i, s in enumerate(ORDEN)}; comp = [s for s in ORDEN if B.SHAPE[s] in CAP and RES[s]['U']['f'][0] > 0]
d.add(r"\needspace{16\baselineskip}\subsection{Barras verificadas sobre las curvas de la norma}" + '\nCada punto es el caso más exigido de un grupo: ' + '; '.join(f"{NUM[s]}, {B.NOMBRE[s]}" for s in ORDEN) + '.\n\n' +
      r"\begin{figure}[H]\centering\begin{minipage}{.48\linewidth}\centering " + DB_.pandeo(lambda v: float(Fn(v)), [(NUM[s], RES[s]['U']['lr'], RES[s]['U']['f'][0] * 1e3 / PHI / CAP[B.SHAPE[s]]['A']) for s in comp]) +
      r"\end{minipage}\hfill\begin{minipage}{.48\linewidth}\centering " + DB_.interaccion([(NUM[s] if NUM[s] <= 3 else '', RES[s]['U']['m'], RES[s]['U']['p']) for s in ORDEN]) +
      r"\end{minipage}\caption{Izquierda: pandeo de los tubos comprimidos (AISC 360-22 E3). Derecha: interacción de axil y flexión (H1.1); bajo la línea, verifica; se numeran los tres grupos más exigidos.}\end{figure}" + '\n')

# ------------------------------------------------------------------ 8 verificaciones
d.add(r"\needspace{30\baselineskip}\section{Verificaciones por grupo de barras}" + '\n')
for s in ORDEN:
    r = RES[s]['U']; sh = B.SHAPE[s]; N, Vy, Vz, T, My, Mz = r['f']
    d.add(('' if s == ORDEN[0] else r'\needspace{17\baselineskip}') + r'\subsection{' + B.NOMBRE[s] + '}\n' + chequeo('Interacción de esfuerzos', comb(r), f"$N$ = {fm(N, 1)}~kN", f"$P_c$ = {fm(r['Pc'], 0)}~kN", r['U']))
    ajuste = f" El modelo reporta un máximo algo mayor entre secciones de reporte: se aplica la relación {fm(r['escala'], 3)}." if r['escala'] > 1.0005 else ''
    esc_ = rf"\cdot{fm(r['escala'], 3)}" if r['escala'] > 1.0005 else ''
    d.add(paso('Esfuerzos en la barra', al(rf"N &= {fm(N, 1)}\kN,\qquad T = {fm(T, 2)}\kNm", rf"M_y &= {fm(My, 2)}\kNm,\qquad M_z = {fm(Mz, 2)}\kNm"), 'Modelo estructural',
               f"Largo entre nudos {fm(r['Lb'], 0)}~mm. El modelo informa cinco secciones por barra; se verifica la {r['est']}, la más exigida.", DB_.esfuerzos(r)))
    if s == '1_Larguero HEB120':
        q = equilibrio(r)
        d.add(r"\begin{figure}[H]\centering " + DB_.cuerpo_libre(q) + r"\caption{Cuerpo libre del tramo del riel, visto de costado: axil en las puntas, montante en el nudo intermedio y rueda del carro. Cotas en mm.}\end{figure}" + '\n' +
              paso('Equilibrio vertical', al(r"\sum F &= F_1+F_5+R_n-P-w\,L", rf"&= {fm(q['F1'], 1)}+{fm(q['F5'], 1)}+{fm(q['R'], 1)}-{fm(q['P'], 1)}-{fm(q['w'], 2)}\cdot{fm(q['L'] / 1e3, 2)} = {fm(abs(q['dF']), 1)}\kN"),
                   'Estática', 'Las fuerzas salen de los saltos de corte entre las secciones que informa el modelo; $w$ es la carga repartida del tramo en el modelo, $\\times\\nu$, en kN/m. El equilibrio de momentos ubica la rueda.'))
    H1 = r"\frac{P_r}{P_c}+\frac{8}{9}\left(\frac{M_{ry}}{M_{cy}}+\frac{M_{rz}}{M_{cz}}\right)" if r['p'] >= .2 else r"\frac{P_r}{2P_c}+\frac{M_{ry}}{M_{cy}}+\frac{M_{rz}}{M_{cz}}"
    nH1 = (f"{fm(r['p'], 3)}+\\tfrac89\\cdot{fm(r['m'], 3)}" if r['p'] >= .2 else f"\\tfrac12\\cdot{fm(r['p'], 3)}+{fm(r['m'], 3)}")
    fin = rf"n &= \frac{{\nu}}{{U\,\phi}} = \frac{{{fm(B.NU[r['caso']], 2)}}}{{{fm(r['U'], 3)}\cdot0{{,}}90}} = {fm(B.NU[r['caso']]/(r['U']*PHI), 2)}"
    if sh in CAP:
        c = CAP[sh]
        if N > 0:
            Fe = 9.8696044 * 200e3 / r['lr'] ** 2 if r['lr'] > 0 else 0
            FnV = r['Pc'] * 1e3 / PHI / c['A']
            f_ = r"0{,}658^{F_y/F_e}F_y" if 220 / Fe <= 2.25 else r"0{,}877\,F_e"
            d.add(paso('Compresión con pandeo', al(
                rf"\frac{{L_c}}{{r}} &= \frac{{{fm(r['Lc'], 0)}}}{{{fm(c['r'], 1)}}} = {fm(r['lr'], 1)},\qquad F_e = \frac{{\pi^2E}}{{(L_c/r)^2}} = {fm(Fe, 0)}\MPa",
                rf"F_n &= {f_} = {fm(FnV, 1)}\MPa,\qquad P_c = 0{{,}}90\,F_nA = \boxed{{{fm(r['Pc'], 1)}\kN}}"),
                'AISC 360-22 E3 (E3-1 a E3-4)', '$K = 1$ y largo entre nudos del modelo estructural.'))
        else:
            d.add(paso('Tracción', al(rf"P_c &= 0{{,}}90\cdot220\cdot{fm(c['A'], 0)} = \boxed{{{fm(r['Pc'], 1)}\kN}}"), 'AISC 360-22 D2-1', 'La barra trabaja a tracción: decide la fluencia de la sección.'))
        eq0 = rf"\frac{{P_r}}{{P_c}} &= \frac{{{fm(abs(N), 1)}}}{{{fm(r['Pc'], 1)}}} = {fm(r['p'], 3)},\qquad \frac{{M_{{ry}}}}{{M_{{cy}}}}+\frac{{M_{{rz}}}}{{M_{{cz}}}} = \frac{{{fm(abs(My), 2)}+{fm(abs(Mz), 2)}}}{{{fm(c['Mn'], 2)}}} = {fm(r['m'], 3)},\qquad \frac{{T_r}}{{T_c}} = \frac{{{fm(abs(T), 2)}}}{{{fm(c['Tn'], 2)}}} = {fm(r['kt'], 3)}"
        if r['ec'] == 'H3-6':
            eq = rf"U &= \frac{{P_r}}{{P_c}}+\frac{{M_r}}{{M_c}}+\left(\frac{{V_r}}{{V_c}}+\frac{{T_r}}{{T_c}}\right)^2 = {fm(r['p'], 3)}+{fm(r['m'], 3)}+({fm(r['kv'], 3)}+{fm(r['kt'], 3)})^2 = \boxed{{{fm(r['U'], 3)}}}"
            if esc_: eq = eq.replace(' = \\boxed', f'\\;({esc_[5:]}) = \\boxed')
            ref, ex = 'AISC 360-22 H3.2 (H3-6)', 'El torsor supera el 20 \\% de su resistencia: rige la interacción con corte y torsión.'
        else:
            solo = r['u_est'] <= r['p'] + 1e-9
            eq = (rf"U &= \frac{{P_r}}{{P_c}} = \boxed{{{fm(r['U'], 3)}}}" if solo else rf"U &= {('(' if esc_ else '')}{H1}{(')' if esc_ else '')}{esc_} = {('(' if esc_ else '')}{nH1}{(')' if esc_ else '')}{esc_} = \boxed{{{fm(r['U'], 3)}}}")
            ref, ex = f"AISC 360-22 H1.1 ({r['ec']})", 'El torsor no llega al 20 \\% de su resistencia: no entra en la interacción (H3.2).'
        d.add(paso('Interacción', al(eq0, eq, fin), ref, ex + ajuste))
    else:
        d.add(r'\pagebreak' + paso('Capacidades del modelo', al(
            rf"P_c &= {fm(r['Pc'], 1)}\kN,\qquad M_{{cy}} = {fm(r['Mny'], 2)}\kNm,\qquad M_{{cz}} = {fm(r['Mnz'], 2)}\kNm"),
            'Modelo estructural (verificador AISC 360-22, con $\\phi$)', 'Incluyen pandeo por flexión y pandeo lateral, con $F_y$ = 235~MPa.'))
        d.add(paso('Interacción', al(
            rf"\frac{{P_r}}{{P_c}} &= \frac{{{fm(abs(N), 1)}}}{{{fm(r['Pc'], 1)}}} = {fm(r['p'], 3)},\qquad \frac{{M_{{ry}}}}{{M_{{cy}}}}+\frac{{M_{{rz}}}}{{M_{{cz}}}} = \frac{{{fm(abs(My), 2)}}}{{{fm(r['Mny'], 2)}}}+\frac{{{fm(abs(Mz), 2)}}}{{{fm(r['Mnz'], 2)}}} = {fm(r['m'], 3)}",
            rf"U &= {('(' if esc_ else '')}{H1}{(')' if esc_ else '')}{esc_} = {('(' if esc_ else '')}{nH1}{(')' if esc_ else '')}{esc_} = \boxed{{{fm(r['U'], 3)}}}", fin), f"AISC 360-22 H1.1 ({'H1-1a' if r['p'] >= .2 else 'H1-1b'})", 'Riel en compresión y flexión en los dos planos.' + ajuste))

# ------------------------------------------------------------------ alma del riel bajo la rueda
d.add(r"\section{Alma del riel bajo la rueda del carro}" + chequeo('Fuerza concentrada en el ala del riel', f"{RD['nudo']} · LC {RD['lc']} ({RD['caso']}) · {pos(RD)}",
      f"{fm(RD['R'], 1)}~kN", f"{fm(R2, 1)}~kN", RD['R'] / R2) +
      paso('Fluencia local del alma', al(
          rf"R_n &= F_y\,t_w\,(2{{,}}5k+l_b) = 235\cdot6{{,}}5\cdot(2{{,}}5\cdot23+0) = {fm(R2, 1)}\kN,\qquad \phi = 1{{,}}00",
          rf"U &= \frac{{R}}{{\phi R_n}} = \frac{{{fm(RD['R'], 1)}}}{{{fm(R2, 1)}}} = \boxed{{{fm(RD['R']/R2, 3)}}}"), 'AISC 360-22 J10.2 (J10-3)',
          'HEB 120: $t_w = 6{,}5$, $k = t_f + r = 23$~mm. Se toma largo de apoyo $l_b = 0$ (del lado seguro). El HEB termina en la unión central y en las testeras, y la rueda pasa por esos extremos: la mayor reacción de todas las corridas se compara con la resistencia de extremo, que es la menor. Lejos del extremo (J10-2) la resistencia es el doble.', DB_.rueda(RD['R'])) +
      paso('Aplastamiento (pandeo local) del alma', al(
          rf"R_n &= 0{{,}}40\,t_w^2\left[1+3\frac{{l_b}}{{d}}\left(\frac{{t_w}}{{t_f}}\right)^{{1{{,}}5}}\right]\sqrt{{\frac{{E\,F_y\,t_f}}{{t_w}}}} = {fm(R3, 1)}\kN,\qquad \phi = 0{{,}}75",
          rf"U &= \frac{{{fm(RD['R'], 1)}}}{{0{{,}}75\cdot{fm(R3, 1)}}} = \boxed{{{fm(RD['R']/(.75*R3), 3)}}}"), 'AISC 360-22 J10.3 (J10-5a)', '$l_b = 0$, $d = 120$, $t_f = 11$~mm. Resistencia a menos de $d/2$ del extremo del riel; lejos del extremo (J10-4) es el doble.') +
      paso('Pandeo lateral del alma', al(
          rf"\frac{{h/t_w}}{{L_b/b_f}} &= \frac{{74/6{{,}}5}}{{{fm(AL['Lmax'], 0)}/120}} = {fm(LB, 3)} \le 1{{,}}7,\qquad C_r = 6{{,}}6\cdot10^6\MPa",
          rf"R_n &= \frac{{C_r\,t_w^3\,t_f}}{{h^2}}\left[0{{,}}4\left(\frac{{h/t_w}}{{L_b/b_f}}\right)^3\right] = {fm(R4, 0)}\kN,\qquad \phi = 0{{,}}85",
          rf"U &= \frac{{{fm(RD['R'], 1)}}}{{0{{,}}85\cdot{fm(R4, 0)}}} = \boxed{{{fm(RD['R']/(.85*R4), 3)}}}"), 'AISC 360-22 J10.4 (J10-7)',
          f"$h = 120-2\\cdot23 = 74$~mm; $L_b$: tramo del riel entre nudos. $C_r$ corresponde a $M_r < M_y$: {fm(AL['Mz'], 1)} contra {fm(235*.144, 1)}~kN\\,m."))

# ------------------------------------------------------------------ 9 corte y torsión / ISO
fil = []
for s in ORDEN:
    r = RES[s]['Uv']; f = r['f']
    fil.append(f"{B.NOMBRE[s]} & {comb(r)} & {fm(max(abs(f[1]), abs(f[2])), 1)} & {fm(abs(f[3]), 2)} & {fm(r['Uv'], 2)} & {estado(r['Uv'])}")
d.add(r"\section{Corte y torsión}" + paso('Uso por corte y torsión', al(
    r"\text{tubos:}\quad U_{V,T} &= \frac{V_r}{V_c}+\frac{T_r}{T_c}",
    r"\text{riel HEB:}\quad U_{V,T} &= \frac{\tau}{\phi\cdot0{,}6\,F_y},\qquad \tau = \max\!\left(\frac{V_y}{A_{vy}},\frac{V_z}{A_{vz}}\right)+\frac{T}{W_t}"),
    'AISC 360-22 G4, H3.2; H3.3 (H3-8)', 'En el riel, la tensión tangencial se calcula con toda la torsión como uniforme.') +
    tabla('Grupo & Barra y combinación & $V$ [kN] & $T$ [kN\\,m] & $U_{V,T}$ & Estado', fil,
          r'@{}>{\raggedright\arraybackslash}p{3.8cm}p{5.4cm}rrcl@{}', 'Corte y torsión: el caso más exigido de cada grupo.', size='footnotesize'))
fil = []
for s in ORDEN:
    r = ISO[s]
    fil.append(f"{B.NOMBRE[s]} & {comb(r)} & {fm(r['sig'], 0)} & {fm(r['tau'], 0)} & {fm(r['scp'], 0)} & {fm(B.SEC[B.SHAPE[s]]['Fy'], 0)} & {fm(r['U'], 2)} & {fm(r['n'], 2)} & {estado(r['U'])}")
d.add(r"\section{Control lado a lado: ISO 5049-1}" + paso('Tensión de comparación', al(
    r"\sigma &= \frac{|N|}{A}+\frac{|M_y|}{S_y}+\frac{|M_z|}{S_z},\qquad \sigma_{cp} = \sqrt{\sigma^2+3\tau^2}",
    r"U_{ISO} &= \frac{\sigma_{cp}}{F_y},\qquad n = \frac{\nu}{U_{ISO}}"), 'ISO 5049-1 §5.3',
    'Tensión elástica en la esquina más exigida, con los esfuerzos $\\times\\nu$. No incluye el pandeo, que cubre la AISC.') +
    tabla('Grupo & Barra y combinación & $\\sigma$ & $\\tau$ & $\\sigma_{cp}$ & $F_y$ & $U$ & $n$ & Estado', fil,
          r'@{}>{\raggedright\arraybackslash}p{3.3cm}p{5.0cm}rrrrccl@{}', 'Control ISO por grupo (MPa).', size='footnotesize'))

for s in ('1_Larguero HEB120', '1_Larguero C120'):
    r = ISO[s]; sec = B.SEC[B.SHAPE[s]]; f = r['f']; c_, rad, _ = principales(r['sig'], r['tau'])
    d.add(r"\needspace{26\baselineskip}\subsection{Tensiones en la esquina: " + B.NOMBRE[s] + '}\n' + comb(r) + '.\n' + paso('Tensión normal en la esquina', al(
        rf"\sigma &= \frac{{{fm(abs(f[0]), 1)}\cdot10^3}}{{{fm(sec['A'], 0)}}}+\frac{{{fm(abs(f[4]), 2)}\cdot10^6}}{{{fm(sec['Sy'], 0)}}}+\frac{{{fm(abs(f[5]), 2)}\cdot10^6}}{{{fm(sec['Sz'], 0)}}}",
        rf"&= \boxed{{{fm(r['sig'], 1)}\MPa}}"), 'ISO 5049-1 §5.3', 'Los dos momentos se suman en una sola de las cuatro esquinas. El esquema da la tensión en cada una, en MPa, con la compresión positiva; la cuenta usa el valor absoluto.', DB_.esquinas(sec, f)) +
        paso('Tensiones principales', al(rf"\sigma_{{1,2}} &= \frac{{\sigma}}{{2}}\pm\sqrt{{\left(\frac{{\sigma}}{{2}}\right)^2+\tau^2}}".replace('_{1,2}', '_1,\\,\\sigma_2'),
        rf"\tau &= {fm(r['tau'], 1)}\MPa,\qquad \sigma_1 = {fm(c_ + rad, 1)}\MPa,\qquad \sigma_2 = {fm(c_ - rad, 1)}\MPa", rf"\sigma_{{cp}} &= \sqrt{{\sigma^2+3\tau^2}} = \boxed{{{fm(r['scp'], 1)}\MPa}} \;<\; F_y = {fm(sec['Fy'], 0)}\MPa"),
        'ISO 5049-1 §5.3; círculo de Mohr', 'Se toma junto a la tensión normal máxima la tangencial máxima de la barra, del lado seguro.', mohr(r['sig'], r['tau'], ancho=4.8)))

# ------------------------------------------------------------------ alabeo y diagonales completas
d.add(r"\needspace{30\baselineskip}\section{Tensión normal del riel con torsión}" + chequeo('Fluencia por tensión normal, con alabeo', comb(AL),
      f"{fm(AL['sig'] + AL['sw'], 0)}~MPa", f"{fm(PHI*235, 0)}~MPa", AL['U']) +
      paso('Tensión de alabeo', al(
          rf"a &= \sqrt{{\frac{{E\,I_w}}{{G\,J}}}} = {fm(AL['a'], 0)}\;\text{{mm}},\qquad I_w = \frac{{t_f b_f^3}}{{12}}\frac{{h_o^2}}{{2}} = 9{{,}}41\cdot10^9\;\text{{mm}}^6,\qquad h_o = 109\;\text{{mm}}",
          rf"\sigma_w &= \frac{{T\,a\,\tanh(L/a)}}{{I_w}}\cdot\frac{{b_f h_o}}{{4}} = {fm(AL['sw'], 1)}\MPa"), 'Torsión no uniforme: $GJ\\,\\varphi^{\\prime}-EI_w\\,\\varphi^{\\prime\\prime\\prime} = T$',
          'Tensión en la punta del ala con el alabeo impedido en un extremo del tramo y libre en el otro, más desfavorable que impedido en los dos.', DB_.alabeo(AL['sig'], AL['sw'])) +
      paso('Verificación', al(
          rf"U &= \frac{{\sigma+\sigma_w}}{{\phi F_y}} = \frac{{{fm(AL['sig'], 1)}+{fm(AL['sw'], 1)}}}{{0{{,}}90\cdot235}} = \boxed{{{fm(AL['U'], 3)}}}"), 'AISC 360-22 H3.3(a) (H3-7)',
          f"$\\sigma$: axil más flexión en los dos planos. Mayor torsor del riel: {fm(AL['Tmax'], 2)}~kN\\,m ({AL['bT']}, LC {AL['lcT']}), con $U$ = {fm(AL['uT'], 2)}."))
fil = [f"{B.NOMBRE[s]} & {comb(r)} & {fm(r['L'], 0)} & {fm(r['N'], 1)} & {fm(r['Pc'], 1)} & {fm(RES[s]['U']['U'], 2)} & {fm(r['U'], 2)} & {estado(r['U'])}" for s, r in sorted(DB.items(), key=lambda q: -q[1]['U'])]
d.add(r"\section{Diagonales con el largo completo}\label{sec:doble}" + '\nControl de sensibilidad: se ignora el arriostramiento del cruce y se toma como longitud de pandeo el largo completo de la diagonal. Todas verifican también así.\n' +
      tabla('Grupo & Barra y combinación & $L_c$ [mm] & $N$ [kN] & $P_c$ [kN] & $U$ con & $U$ sin & Estado', fil,
            r'@{}>{\raggedright\arraybackslash}p{2.6cm}>{\raggedright\arraybackslash}p{3.9cm}rrrccl@{}', 'Uso con el cruce como apoyo fuera del plano y sin él.', size='footnotesize'))

# ------------------------------------------------------------------ 10 comparación con el modelo
fil = [f"{B.NOMBRE[s]} & {comb(RES[s]['uc'])} & {fm(RES[s]['uc']['uc'], 3)} & {fm(RES[s]['U']['U'], 3)}" for s in ORDEN]
d.add(r"\section{Comparación con el verificador del modelo}" + tabla(
    'Grupo & Barra y combinación del máximo del modelo & Uso del modelo & Uso de esta memoria', fil,
    r'@{}p{4.4cm}p{5.4cm}cc@{}', 'Máximo del verificador del modelo y máximo de esta memoria.', size='footnotesize') + rf"""
\begin{{itemize}}[nosep]
\item El modelo y esta memoria usan el mismo espesor de diseño, $0{{,}}93\,t$: las resistencias de los tubos difieren menos de 2,5\,\%, por los radios de las esquinas.
\item Control del procedimiento: con las capacidades del modelo, la interacción recalculada reproduce su uso en {CT['n']} casos; con uso del modelo de 0,10 o más, el 99\,\% difiere menos de {fm(CT['p99'], 3)} y la mayor diferencia es {fm(max(-CT['dmin'], CT['dmax']), 3)}. Donde el modelo da más, se adopta la relación entre ambos valores.
\end{{itemize}}
""")

# ------------------------------------------------------------------ 11 cierre
d.add(r"\section{Conclusiones, supuestos y pendientes}\label{sec:sup}" + rf"""
\begin{{itemize}}[nosep]
\item Todas las barras del puente verifican a resistencia. El riel HEB 120 es el más exigido: $U$ = {fm(RD['R']/R2, 2)} en el alma bajo la rueda, comparada con la resistencia de extremo (J10.2), y {fm(G['U'], 2)} como barra comprimida y flexionada (H1).
\item El tubo más exigido es el del grupo «{B.NOMBRE[next(s for s in RES if RES[s]['U'] is Utub)]}»: $U$ = {fm(Utub['U'], 2)}.
\item El control ISO 5049-1 queda en {fm(Uiso, 2)} a resistencia (§5.3) y en {fm(max(r['iso']['U'] for r in FJ.values()), 2)} a fatiga (§7); el segundo pasa de 1 y se trata en la sección \ref{{sec:prop}}.
\item Pendiente: verificación a fatiga de las barras.
\end{{itemize}}
""" + tabla('ID & Supuesto & Valor & Estado', [
    'S-046 & Radios de las esquinas de los tubos & exterior $2\\,t_d$, interior $t_d$ & a verificar',
    'S-047 & Propiedades del HEB 120 (corte, alabeo, fatiga y control ISO) & tabla del perfil & a verificar',
    'S-U08 & Análisis del modelo & Análisis Directo, rigidez 0,8 & a verificar'],
    '@{}lp{6.0cm}p{5.2cm}l@{}', 'Supuestos abiertos.') + r"""
\textbf{Referencias.} ANSI/AISC 360-22, \emph{Specification for Structural Steel Buildings}. ISO 5049-1:1994, \emph{Mobile equipment for continuous handling of bulk materials}. IRAM-IAS U 500-2592:2005 y U 500-42:2000.
""")
tipo = lambda m: dd['M'][m][2]
fil = []
for s in ORDEN:
    q = {m: r for m, r in FJ.items() if tipo(m) == s}; x = {m: r['iso']['U'] for m, r in q.items() if r['iso']['U'] > 1}
    if x: fil.append(f"{B.NOMBRE[s]} & {', '.join(x)} & {fm(max(r['U'] for r in q.values()), 2)} & {fm(max(x.values()), 2)}")
if fil:
    d.add(r"\section{Propuestas}\label{sec:prop}" + r"""
La fatiga verifica por AISC 360-22, que rige. El control con ISO 5049-1 pasa de 1 en estas barras. \hfill\textit{Decisiones internas D-122 y D-151}
""" + tabla('Grupo & Barras & Uso AISC del grupo & Mayor uso ISO', fil, r'@{}p{4.6cm}p{5.0cm}cc@{}', 'Barras con el control ISO a fatiga por encima de 1.') + r"""
Alternativas para bajar el control de 1:
\begin{enumerate}[nosep]
\item Perfil mayor en los tramos indicados: el área y los módulos resistentes tienen que crecer """ + fm(100 * (max(r['iso']['U'] for r in FJ.values()) - 1), 0) + r"""\,\% en el riel. Obliga a cambiar todo el cordón superior y sus uniones.
\item Mantener los perfiles. El control se hizo con la clase B de la ISO, del lado seguro para $1{,}05\cdot10^5$ ciclos.
\end{enumerate}
\textbf{Recomendación.} La segunda: el exceso está en un control que no rige, y soldar refuerzos al riel agregaría detalles de fatiga peores que el actual.
""")
d.compilar(AQUI / 'salida', 'memoria-puente-barras')
