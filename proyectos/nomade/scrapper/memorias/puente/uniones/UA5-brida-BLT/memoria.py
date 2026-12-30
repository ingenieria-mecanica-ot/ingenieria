"""UA-5 · Brida lateral BLT: arma la memoria (formato C) desde resultados.json (python3 calc.py primero).
Uso: python3 memoria.py  -> salida/memoria-UA5-brida-BLT.tex y .pdf"""
import json, math, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import calc as K
import demanda as D
import base as B
import dibujos as G_
from esquemas import principales
from doc import Doc, fm, pc, al, paso, chequeo, estado, tabla

R = json.loads((AQUI / 'resultados.json').read_text())
E, GEO = R['est'], R['geo']
Gm = K.G
NU = B.NU
POSN = {'IZQUIERDA': 'Izquierda', 'IZQUIERDA-CENTRO': 'Izquierda--centro',
        'RUEDA DER - CENTRO IZQUIERDO': 'Rueda der.--centro izq.', 'CENTRADO': 'Centrado',
        'RUEDA IZQ - CENTRO DERECHO': 'Rueda izq.--centro der.', 'DERECHA-CENTRO': 'Derecha--centro', 'DERECHA': 'Derecha'}




def comb(r):
    return f"LC {r['lc']} (caso {r['caso']}, $\\nu$ = {fm(NU[r['caso']], 2)}) · {POSN[r['pos']]} · {r['nudo']}"


def comb_f(r):
    return f"LC {r['lc']} ÷ 1,5 · {POSN[r['pos']]} · {r['nudo']}"


def _m(s):
    a, sep, b = s.partition(' (')
    return f'${a}$' + (sep + b if sep else '')


def ch(tit, cmb, dem, cap, dcr):
    return chequeo(tit, cmb, _m(dem), _m(cap), dcr)


def kN(x, d=1):
    return fm(x / 1e3, d) + r'\kN'


def kn1(x):
    return fm(x / 1e3, 1)


def sg(x):
    return ('+ ' if x >= 0 else '- ') + fm(abs(x) / 1e6, 3)


def kNm(x, d=2):
    return fm(x / 1e6, d) + r'\kNm'



# ------------------------------------------------------------------ esquemas TikZ
def esquema_frente():
    """Vista desde el puente (placa G al frente, base UT detrás) en coordenadas locales: origen en el vértice inferior
    izquierdo de G; x hacia el interior del puente en sentido lateral, y vertical. Escala 0,38 mm/mm."""
    hol = [(55, 65), (245, 65), (55, 210), (245, 210), (103.73, 30), (196.27, 30), (103.73, 245), (196.27, 245)]
    h = "\n".join(rf"\draw[sg/visible,fill=white] ({x},{y}) circle (11);" for x, y in hol)
    return r"""
\begin{tikzpicture}[x=0.36mm,y=0.36mm,font=\footnotesize]
% base UT (detrás, oculta) y placa G con esquinas R 31,75
\draw[chapa vista,rounded corners=12.07mm] (0,0) rectangle (300,325);
\draw[sg/oculta,rounded corners=12.07mm] (25,0) rectangle (275,275);
% cartela G2 (vertical, sobre el cordón) y G1 (horizontal, lado interior) en corte
\draw[chapa corte] (143.65,185) rectangle (156.35,430.02);
\draw[chapa corte] (210,118.65) rectangle (373.1,131.35);
% nervios G3: inferior y costado
\draw[chapa corte] (143.65,5) rectangle (156.35,65);
\draw[chapa corte] (30,118.65) rectangle (90,131.35);
% cordón 120x120 en corte
\draw[perfil corte,even odd rule] (90,65) rectangle (210,185) (96.35,71.35) rectangle (203.65,178.65);
""" + h + r"""
\sgcentro{150,125}{70}
% cotas desde bordes de la placa G
\draw[ext] (0,0) -- (0,-74); \draw[ext] (300,0) -- (300,-49);
\draw[cota] (0,-45) -- node[txtiso]{300} (300,-45);
\draw[ext] (0,325) -- (-68,325); \draw[ext] (0,0) -- (-68,0);
\draw[cota] (-64,0) -- node[txtiso,rotate=90]{325} (-64,325);
\draw[ext] (55,65) -- (55,-24); \draw[ext] (103.73,30) -- (103.73,-24); \draw[ext] (196.27,30) -- (196.27,-24);
\draw[cota] (0,-20) -- node[txtiso,pos=0.73]{55} (55,-20);
\draw[cota] (55,-20) -- node[txtiso]{48,7} (103.73,-20);
\draw[cota] (103.73,-20) -- node[txtiso]{92,5} (196.27,-20);
\draw[ext] (0,30) -- (-42,30); \draw[ext] (0,65) -- (-20,65); \draw[ext] (0,210) -- (-20,210); \draw[ext] (0,245) -- (-42,245);
\draw[cota] (-38,0) -- node[txtiso,rotate=90]{30} (-38,30);
\draw[cota] (-16,0) -- node[txtiso,pos=0.75,rotate=90]{65} (-16,65);
\draw[cota] (-16,65) -- node[txtiso,rotate=90]{145} (-16,210);
\draw[cota] (-38,210) -- node[txtiso,rotate=90]{35} (-38,245);
\draw[cota] (-38,245) -- node[txtiso,rotate=90]{80} (-38,325);
\draw[ext] (25,-2) -- (25,-74); \draw[ext] (275,-2) -- (275,-74);
\draw[cota] (25,-70) -- node[txtiso]{250 (base UT)} (275,-70);
\draw[cota] (0,-70) -- node[txtiso]{25} (25,-70);
\node[rotulo,anchor=south] at (345,133) {G1};
\node[rotulo,anchor=west] at (160,400) {G2};
\node[rotulo] at (265,297) {G};
\node[rotulo] at (172,14) {G3};
\node[rotulo] at (60,146) {G3};
\node[rotulo] at (180,150) {cordón};
\end{tikzpicture}"""


def esquema_nervio():
    """Nervio G3 visto de costado: placa G a la izquierda, pared del cordón arriba. Medidas en mm."""
    return r"""
\begin{tikzpicture}[x=0.7mm,y=0.7mm,font=\footnotesize]
\draw[chapa corte] (-12.7,-90) rectangle (0,25);
\draw[perfil corte] (0,0) rectangle (150,6.35);
\draw[chapa vista] (10,0) -- (120,0) -- (120,-20) -- (20,-60) -- (0,-60) -- (0,-10) -- cycle;
\draw[ext] (120,-22) -- (120,-85); \draw[ext] (20,-62) -- (20,-73);
\draw[cota] (0,-81) -- node[txtiso]{120} (120,-81);
\draw[cota] (0,-70) -- node[txtiso]{20} (20,-70);
\draw[ext] (-14,0) -- (-28,0); \draw[ext] (-14,-60) -- (-28,-60);
\draw[cota] (-24,-60) -- node[txtiso,rotate=90]{60} (-24,0);
\node[rotulo] at (45,-25) {G3};
\node[rotulo,anchor=south] at (75,8) {pared del cordón};
\node[rotulo,anchor=south] at (-6,27) {G};
\node[rotulo,anchor=west,align=left] at (124,-35) {chaflán $10\times10$; salida\\ de 20 en cada extremo;\\ filetes $z$ 6\\ a ambos lados};
\end{tikzpicture}"""


def esquema_corte():
    """Corte vertical por el eje de la brida, visto de costado. x: desde la cara de la testera hacia el puente;
    y: desde el borde inferior de G. Escala 0,3 mm/mm."""
    return r"""
\begin{tikzpicture}[x=0.3mm,y=0.3mm,font=\footnotesize]
% alma de la testera (comercial) en corte, sin agujeros
\fill[pattern={Lines[angle=45,distance=3.2pt,line width=0.35pt]},pattern color=black!50] (-15.9,-40) rectangle (0,450);
\draw[sg/visible] (0,-40) -- (0,450); \draw[sg/fina] (-15.9,-40) -- (-15.9,450);
\node[rotulo,rotate=90,anchor=south] at (-19,120) {alma de la testera};
% base UT y placa G
\draw[chapa corte inv] (0,0) rectangle (31.75,275);
\draw[chapa corte] (31.75,0) rectangle (44.45,325);
% filetes UT--testera
\fill[soldadura] (0,275) -- (8,275) -- (0,283) -- cycle;
\fill[soldadura] (0,0) -- (8,0) -- (0,-8) -- cycle;
% cordón 120x120 (corte por el eje) y cartela G2 en vista
\draw[perfil corte] (44.45,65) rectangle (230,71.35); \draw[perfil corte] (44.45,178.65) rectangle (230,185);
\draw[chapa vista] (44.45,195) -- (54.45,185) -- (176.04,185) -- (176.04,357.57) -- (107.12,430.02) -- (44.45,430.02) -- cycle;
\draw[sg/fina,decorate,decoration={zigzag,amplitude=1.5pt,segment length=5pt}] (230,60) -- (230,190);
% bulón de la fila superior: arandela, cabeza y caña roscada
\draw[arandela] (44.45,235) rectangle (48.55,255);
\draw[hex] (48.55,228) rectangle (61.05,262);
\draw[bulon] (3.55,235) rectangle (44.45,255);
\draw[eje gris] (-25,245) -- (75,245);
\draw[eje gris] (-15.9,125) -- (245,125);
% cotas desde las caras de las piezas
\draw[ext] (0,-12) -- (0,-54); \draw[ext] (31.75,-2) -- (31.75,-54); \draw[ext] (44.45,-2) -- (44.45,-34);
\draw[cota] (0,-50) -- (31.75,-50); \node[rotulo,anchor=west] at (34,-50) {31,75};
\draw[cota1] (70,-20) -- (44.45,-20); \draw[cota1] (6,-20) -- (31.75,-20); \node[rotulo] at (90,-20) {12,7};
\draw[ext] (-11.45,233) -- (-11.45,208);
\draw[cota] (-11.45,212) -- (0,212); \node[rotulo,anchor=east] at (-18,212) {11,45};
\draw[ext] (44.45,435) -- (44.45,455); \draw[ext] (176.04,362) -- (176.04,455);
\draw[cota] (44.45,450) -- node[txtiso]{131,6} (176.04,450);
% símbolo ISO 2553: filete z 8, lado de la flecha, todo alrededor
\draw[sg/fina,-{Stealth[length=4pt]}] (-45,380) -- (1,284);
\draw[sg/fina] (-45,380) -- (-125,380);
\draw[sg/fina] (-45,380) circle (4);
\draw[sg/fina] (-85,380) -- (-85,370) -- (-75,380);
\node[anchor=east,inner sep=1pt] at (-88,371) {z8};
\draw[sg/fina] (22,30) -- (80,30); \fill (22,30) circle (1.6); \node[rotulo,anchor=west] at (80,30) {UT, base roscada}; \draw[sg/fina] (38,8) -- (80,8); \fill (38,8) circle (1.6); \node[rotulo,anchor=west] at (80,8) {G, placa}; \node[rotulo] at (110,300) {G2};
\node[rotulo] at (150,150) {cordón};
\end{tikzpicture}"""


def pictograma_pernos(T, V, i, que='T'):
    """Pictograma del patrón con el bulón i en rojo (magnitud del paso)."""
    s = []
    for k, (u, v) in enumerate(Gm['pernos']):
        col = 'red' if k == i else 'black'
        s.append(rf"\draw[{col},fill={col}!{'60' if k == i else '0'}] ({u},{v}) circle (11);")
    return (r"\begin{tikzpicture}[x=0.17mm,y=0.17mm]\draw[sg/visible,rounded corners=5mm] (-150,-162.5+12.5) rectangle (150,162.5+12.5);"
            r"\draw[sg/fina] (-60,-72.5) rectangle (60,47.5);" + ''.join(s) + r"\end{tikzpicture}")


# ------------------------------------------------------------------ texto
def main():
    d = Doc('Brida lateral BLT a la testera: resistencia', 'Puente recuperador Scrapper (Nómade) · unión UA-5',
            'Unión UA-5: brida lateral BLT', rev='3')
    d.contenido = 'union, pieza, fatiga'
    d.pre = d.pre.replace(r'\begin{document}', '') + '\n\\usepackage{shigley-tikz}\n\\usepackage{needspace}\n'

    # --- filas del resumen
    filas = [
        ('Placa G: flexión en la línea de la cara del cordón', 'flex_G', 'AISC F11'),
        ('Pared del cordón bajo el nervio G3: plastificación', 'nerv_pared', 'Manual AISC 9-32'),
        ('Filetes del nervio G3 contra la placa G (z 6)', 'nerv_placa', 'AISC J2.4'),
        ('Nervio G3: sección junto al cordón', 'nerv_sec', 'AISC J4.5, F11'),
        ('Nervio G3 junto a sus filetes (metal base)', 'nerv_metal', 'AISC J4.2'),
        ('Pared del cordón junto al filete del nervio G3', 'nerv_corte_pared', 'AISC J4.2'),
        ('Filetes del nervio G3 contra el cordón (z 6)', 'nerv_cordon', 'AISC J2.4'),
        ('Bulón: tracción', 'traccion', 'AISC J3.7'),
        ('Bulón: tracción con corte', 'interaccion', 'AISC J3.8'),
        ('Bulón: corte', 'corte', 'AISC J3.7'),
        ('Deslizamiento G--UT', 'desliz', 'AISC J3.9, J3.10'),
        ('Placa G: aplastamiento y desgarro', 'aplast_G', 'AISC J3.11'),
        ('Placa G: corte de la sección bruta', 'corte_G', 'AISC J4.2'),
        ('Base UT: flexión junto al filete', 'flex_UT', 'AISC F11'),
        ('Base UT: barrido de la rosca', 'barrido', 'AISC J4.2'),
        ('Filete base UT--testera (z 8)', 'fil_UT', 'AISC J2.4'),
        ('Alma de la testera junto al filete (metal base)', 'base_UT', 'AISC J4.2'),
    ]
    if K.CARTELAS:
        filas += [('Filete cartela G2--placa G (z 6)', 'fil_G2', 'AISC J2.4'),
                  ('Filete cartela G1--placa G (z 6)', 'fil_G1', 'AISC J2.4')]
    filas_iso = [('ISO: deslizamiento (control)', 'iso_desliz', 'ISO §6.3.1'),
                 ('ISO: tracción adicional del bulón (control)', 'iso_trac', 'ISO §6.3.2')]
    todos = [(t, E[k]['todas']['dcr']) for t, k, _ in filas + filas_iso]
    gmax = max(todos, key=lambda x: x[1])[0]
    port = [(f'{t} ({c})', E[k]['todas']['dcr'], t == gmax) for t, k, c in sorted(filas, key=lambda f: -E[f[1]]['todas']['dcr'])[:7]]
    SUP = ('S-U08 (análisis directo), S-048 (corrimiento STEP--RISA), S-UA5-01 (reparto por barra), '
           'S-UA5-02 (superficies de contacto), S-UA5-04 (sin palanca), '
           'S-UA5-05 (material de la testera), S-UT-1 (filete de la base), S-UA5-06 (medidas del nervio G3).')
    d.portada(port, 'AISC 360-22 (rige); ISO 5049-1:1994 (cargas y control)',
              r'RISA-3D V28, siete posiciones del carro, contrapeso 35~kN',
              'STEP del 24 dic 2026 (10.03 Scrapper)', 'memorias/puente/uniones/UA5-brida-BLT/calc.py', SUP)

    t = []
    A = t.append
    # ================================================================ 1. objeto
    A(r"""\section{Objeto, alcance y revisiones}
Se verifica a resistencia la brida lateral BLT: unión abulonada que fija cada extremo inferior del puente recuperador a la cara de su testera comercial. Hay cuatro bridas iguales, una en cada esquina inferior del puente (nudos N373, N19, N383 y N17 del modelo estructural, $x=\pm10\,313$, $y=250$).
\begin{itemize}[nosep]
\item \textbf{Piezas:} placa del puente BLT-G (½″, F-24), con las cartelas BLT-G-G1 (cruz de piso) y BLT-G-G2 (diagonal Pratt) y dos nervios iguales BLT-G3 (½″, F-24), uno bajo el cordón y otro en su cara opuesta a G1; base BLT-UT (1¼″, F-36) roscada M20 y soldada a la cara de la testera; ocho bulones M20 10.9 pretensados.
\item \textbf{Modos de falla:} bulones (tracción, corte, interacción y deslizamiento), placa G (aplastamiento, desgarro, corte y flexión), base UT (flexión y barrido de la rosca), filete base--testera y, si corresponde, filetes cartela--placa. Separaciones y distancias a borde.
\item \textbf{Fatiga:} placa, filetes de los nervios, nervio y bulones.
\item \textbf{Fuera del alcance:} filetes barra--chapa, cartela--cordón y cordón--placa G, y los modos de las barras en la unión (memoria del nudo NS-8); el alma de la testera (pieza comercial, Fabricante).
\end{itemize}
""")
    A(r"\begin{figure}[H]\centering" + G_.registrar('figura-frente', esquema_frente()) +
      r"\caption{Brida BLT vista desde el puente: placa G, base UT detrás (oculta), cordón, cartelas y nervios G3 en corte. Cotas en mm, desde los bordes de G. Los nervios G3 los fija la Decisión interna D-136; el resto es del STEP.}\label{fig:esq}\end{figure}")
    A(r"\begin{figure}[H]\centering" + G_.registrar('figura-nervio', esquema_nervio()) +
      r"\caption{Nervio BLT-G3 de costado: chapa de 12,7~mm, la misma pieza en las dos posiciones. Medidas en mm.}\label{fig:g3}\end{figure}")
    A(r"\begin{figure}[H]\centering" + G_.registrar('figura-corte', esquema_corte()) +
      r"\caption{Corte por el plano vertical de la fila superior de bulones ($u=46{,}27$~mm del eje): alma de la testera, base UT, placa G, bulón M20$\times$45 y paredes del cordón en corte; la cartela G2 queda detrás, en vista. Cotas en mm, del STEP.}\label{fig:corte}\end{figure}")
    A(tabla('Rev. & Fecha & Alcance', ['0 & 15 dic 2026 & Emisión.', '1 & 22 dic 2026 & Emisión con las corridas V23 del modelo estructural.', '2 & 22 dic 2026 & Emisión con el brazo y el ancho eficaz de la placa G según AISC DG 24.', '3 & 22 dic 2026 & Emisión con filete de 8 mm entre la cartela BLT-G2 y la placa G.'], '@{}llp{10cm}@{}', 'Control de revisiones.'))

    # ================================================================ 2. normas
    A(r"\section{Normas y criterios}")
    A(tabla('Norma & Cláusulas & Uso', [
        r'ANSI/AISC 360-22 & J2.2b, J2.4 (t.~J2.4, J2-4), J3.1, J3.3--J3.11 (t.~J3.1M--J3.4M), J4.2, J4.5, F11, B4.2; apéndice 3 (t.~A-3.1) & Rige: resistencias (LRFD) y fatiga',
        r'Manual AISC, 15.ª ed. & parte 9, ec. 9-2 y 9-32 & Metal base junto al filete; pared del tubo con momento (Decisión interna D-153)',
        r'AISC Design Guide 24 & t.~7-2 ($Q_f$) & Factor de tensión del cordón',
        r'ISO 5049-1:1994 & §6.3.1, §6.3.2, t.~12--16 & Cargas ($\nu$) y control lado a lado',
        r'IRAM-IAS U 500-42 / U 500-503:2012 & t.~1 / t.~1 & Placa F-24 (Decisión interna D-94); base F-36, $16<e\le40$'],
        '@{}p{3.6cm}p{6cm}p{5.6cm}@{}', 'Normas aplicadas.'))
    A(r"""\textbf{Factores del proyecto} (Decisiones internas D-65, D-66 y D-97): los esfuerzos del modelo ya traen el factor $\nu$ de la ISO (caso I 1,5; II 1,33; III 1,2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$; se informa también el uso sin $\phi$. ISO: esfuerzo $\times\nu$ contra la resistencia sin dividir (o esfuerzo sin $\nu$ contra el valor admisible de la tabla). Factor de seguridad global limpio $n = R_n/(\text{esfuerzo sin }\nu)$. Cada chequeo usa una sola combinación.

\textbf{Interpretaciones} (a confirmar por Decisión interna):
\begin{enumerate}[nosep,label=I-UA5-0\arabic*:,leftmargin=5.2em]
\item Bulón ISO 10.9 en la AISC: fila «threaded parts» de la t.~J3.2 con $F_u=1000$~MPa (ISO 5049-1 t.~16, nota). La rosca cae en el plano de corte G--UT.
\item Deslizamiento AISC (J3-4) con $D_u=1{,}13$ y $T_b=179$~kN (t.~J3.1M; Decisión interna D-126). El control ISO §6.3.2 conserva su fuerza de cálculo $F=155$~kN (t.~14): $T_a=(F-N_a)\mu n/\nu_T$.
\item Barrido de la rosca de la base: rotura por corte (AISC J4.2, J4-4) en el cilindro de diámetro $d$, con el ancho de filete del perfil básico M20$\times$2.5. Se exige además que el barrido nominal supere la rotura del bulón ($A_s R_{m,\text{máx}}$).
\item Largo apretado de la ISO §6.3.2: arandela más placa G (la rosca está en la base).
\item Flexión de placas: franja en voladizo entre la línea de apoyo (cara del cordón, o filete de borde en la base) y los bulones exteriores, con ancho eficaz $B+2b$ en G y $4e$ por bulón en UT; donde una cartela cruza la línea se toma la sección T placa--cartela con $M=\phi F_y S$.
\item Nervios G3: cada nervio toma toda la tracción de los bulones de su lado (camino único, sin descontar lo que lleva la placa). El momento llega a la pared del cordón como un par de fuerzas normales, una por cada mitad del borde soldado.
\item Bloque de corte: no aplica. La carga entra por el cordón en el centro y sale por los bulones; no hay un bloque entre la carga y un borde libre. El desgarro de cada bulón se verifica con J3.11.
\end{enumerate}
""")

    # ================================================================ 3. datos
    A(r"\section{Datos de entrada}")
    A(tabla('Pieza & Dato & Valor & Origen', [
        r'Placa G (BLT-G) & $b^G\times h^G\times t^G$ & 300 $\times$ 325 $\times$ 12,7 mm, esquinas R 31,75 & CAD (STEP)',
        r' & $F_y^G$ / $F_u^G$ & 235 / 360 MPa (F-24, $e\le16$) & Decisión interna D-94',
        r' & agujeros & 8 $\times$ Ø22 (estándar para M20) & CAD; AISC t.~J3.3M',
        r'Base UT (BLT-UT) & $b^{UT}\times h^{UT}\times t^{UT}$ & 250 $\times$ 275 $\times$ 31,75 mm, roscada M20 & CAD (STEP)',
        r' & $F_y^{UT}$ / $F_u^{UT}$ & 345 / 490 MPa (F-36, $16<e\le40$) & Norma: IRAM-IAS U 500-503 t.~1',
        r'Bulones & M20$\times$45 10.9 ISO 7412, arandela ISO 7416 (4 mm) & $A_b$ 314,2; $A_s$ 245 mm² & CAD; Decisión interna D-114, D-CR17; ISO 5049-1 t.~14',
        r' & $R_m$ / $R_{p0,2}$ & 1000--1200 / 900 MPa & ISO 5049-1 t.~16 (nota)',
        r' & pretensado $T_b$ & 179 kN & AISC 360-22 t.~J3.1M; Decisión interna D-126',
        r' & fuerza $F$ del control ISO & 155 kN & ISO 5049-1 t.~14',
        r'Patrón & $(u,v)$ desde el centro & $(\pm95;\pm72{,}5)$, $(\pm46{,}27;\pm107{,}5)$ mm & CAD (STEP)',
        r' & centro del grupo & 12,5 mm sobre el eje del cordón & CAD (STEP)',
        r'Cartelas & G1, G2 & 12,7 mm; borde sobre G: 80 mm (G1), 130 mm (G2) & CAD (STEP)',
        r'Nervios G3 & altura $H$ / largo $L$ / espesor $t^{G3}$ & 60 / 120 / 12,7 mm, F-24; chaflán 10 $\times$ 10 mm; salida a 90° de 20 mm en cada extremo; 2 por brida & Decisión interna D-136',
        r' & filetes contra G y contra el cordón & $z$ 6 a ambos lados & Decisión interna D-136',
        r'Cordón & $B$ / $t$ de cálculo & 120 mm / 0,93 $\cdot$ 6,35 = 5,91 mm; TE-20: $F_y$ 220, $F_u$ 310 MPa & CAD; AISC B4.2; Decisión interna D-119',
        r'Filetes & base--testera / cartelas & $z$ 8 todo alrededor (tramos rectos) / $z$ 8 (BLT-G2) y $z$ 6 (BLT-G1), a ambos lados & Supuesto S-UT-1 / D-94, D-132',
        r'Electrodo & $F_{EXX}$ & 480 MPa (E70) & Decisión interna D-94',
        r'Testera & espesor del alma & 15,9 mm & CAD (STEP)'],
        '@{}p{2.2cm}p{4cm}p{5.2cm}p{3.4cm}@{}', 'Datos por pieza.', size='footnotesize'))
    A(r"""\textbf{Ubicación del modelo estructural.} Los nudos de RISA están en el eje de la testera. El punto del STEP $(x,y,z)$ se lleva a RISA con $X=\pm(|z|-56)$, $Y=y+1225$, $Z=\pm|x|$ (Supuesto S-048 y eje del cordón). El centro del grupo de bulones queda a 172,75~mm del nudo hacia el puente y 12,5~mm sobre él.
""")
    A(r"\section{Nomenclatura}")
    A(tabla('Símbolo & Qué es & Unidad & Origen', [
        r'$n$, $u$, $v$ & ejes de la unión: normal (de UT a G), lateral y vertical & -- & geometría',
        r'$N$, $V_u$, $V_v$ & fuerza normal y cortes en el centro del grupo, $\times\nu$ & kN & modelo estructural',
        r'$M_n$, $M_u$, $M_v$ & torsión y momentos en el centro del grupo, $\times\nu$ & kN\,m & modelo estructural + traslado',
        r'$T_i$, $V_i$ & tracción y corte del bulón $i$ & kN & paso de cálculo',
        r'$y_i$ & distancia del bulón a la fila extrema comprimida & mm & geometría',
        r'$A_b$, $A_s$ & área nominal y resistente del bulón & mm² & ISO t.~14',
        r'$F_{nt}$, $F_{nv}$, $F_{nt}^\prime$ & tensiones nominales del bulón & MPa & AISC t.~J3.2, J3-3a',
        r'$\mu$, $D_u$, $T_b$, $k_{sc}$ & coeficiente de rozamiento, relación pretensado medio/mínimo, pretensado mínimo, reducción por tracción & --, --, kN, -- & AISC J3.9, J3.10',
        r'$F$, $N_a$, $T_a$, $\nu_T$, $\phi_{el}$ & precarga, tracción y corte admisibles ISO, seguridad al deslizamiento, coef. de alargamiento & kN, -- & ISO §6.3',
        r'$l_c$ & distancia libre en la dirección de la fuerza & mm & AISC J3.11',
        r'$b$, $b_{ef}$, $Z$, $S$ & brazo, ancho eficaz, módulos plástico y elástico & mm, mm³ & I-UA5-05',
        r'$L_e$, $A_{sn}$, $D_2$, $P$ & engrane, área de barrido, diámetro de flancos, paso & mm, mm² & I-UA5-03',
        r'$q$, $a$, $h$ & fuerza por unidad de largo, garganta y cateto del filete & N/mm, mm & método elástico',
        r'DCR, $U$, $n$ & demanda/capacidad, uso, factor de seguridad global limpio & -- & D-66'],
        '@{}p{2.8cm}p{7.2cm}p{1.6cm}p{3.6cm}@{}', 'Nomenclatura.', size='footnotesize'))

    # ================================================================ 4. resumen
    A(r"\section{Resumen de verificaciones}")
    rows = []
    GEOD = max(8 / 3 * Gm['d'] / GEO['s_min'], 26 / min(GEO['e_min_G'], GEO['e_min_UT']), GEO['e_max_G'] / 150)
    for tt, k, c in filas + filas_iso:
        r = E[k]['todas']
        b = tt == gmax
        f = (lambda s: r'\textbf{' + s + '}') if b else (lambda s: s)
        rows.append(f"{f(tt)} & {c} & LC {r['lc']} ({r['caso']}) & {fm(r['dcr'], 2)} & {estado(r['dcr'])}")
    rows.append(rf"Separación mínima / borde mínimo (G y UT) / borde máximo & J3.4, J3.5, J3.6 & -- & {fm(GEOD,2)} & {estado(GEOD)}")
    A(tabla(r'Verificación & Cláusula & Gobierna & DCR & Estado', rows, '@{}p{7cm}p{2.6cm}p{2.6cm}cc@{}',
            r'Resumen (las cuatro bridas juntas, la peor). La fila que gobierna, en negrita.', size='footnotesize'))
    A(r"\noindent La combinación completa de cada fila (posición del carro y nudo) está en la cabecera de su banda.")
    import json as _j
    _f = _j.loads((AQUI.parents[1] / 'fatiga_uniones.json').read_text())['UA5']; _k = max(_f, key=lambda k: _f[k]['U']); _i = max(v.get('iso', {}).get('U', 0) for v in _f.values())
    A(tabla('Fatiga & Lugar & DCR & Estado', [f"AISC 360-22, apéndice 3 (rige) & {_k} & {fm(_f[_k]['U'], 2)} & {estado(_f[_k]['U']) if 'estado' in globals() else 'Verifica'}",
            f"ISO 5049-1 §7 (control, no rige) & máximo de la unión & {fm(_i, 2)} & {'ver Propuestas' if _i > 1 else 'Verifica'}"], '@{}lp{6cm}cl@{}', 'Fatiga: máximo de la unión. El detalle está en la sección de fatiga.', size='footnotesize'))

    # ================================================================ 5. demanda
    t_rec = E['traccion']['todas']
    fp = t_rec['fp']
    F, M = np.array(t_rec['F']), np.array(t_rec['M'])
    A(r"""\section{Demanda}
\textbf{Origen.} Corridas V28 del modelo estructural, con siete posiciones del carro. Cada verificación usa una sola corrida y una sola combinación, con los esfuerzos de extremo de barra tal como los reporta el modelo (Decisión interna D-46).

\textbf{Barras que pasan por la brida} (Supuesto S-UA5-01): el cordón inferior 120$\times$120, soldado a tope sobre la placa G; la diagonal Pratt 80$\times$80, por la cartela G2; y la cruz de piso 50$\times$50, por la cartela G1. En la diagonal y en la cruz se toman el esfuerzo normal y los cortes del extremo, sin momentos (Decisión interna D-107).

""")
    Fb = t_rec['Fb']
    A(tabla(r'Barra & $F_X$ & $F_Y$ & $F_Z$', [f"{n_} & {'$'+kn1(Fb[k][0])+'$'} & {'$'+kn1(Fb[k][1])+'$'} & {'$'+kn1(Fb[k][2])+'$'}" for n_, k in (('Cordón inferior', 'cordon'), ('Diagonal Pratt', 'pratt'), ('Cruz de piso', 'cruz'))]
            + [r'\midrule \textbf{Suma} $\mathbf{F}$ & ' + ' & '.join('$'+kn1(x)+'$' for x in F)], '@{}lrrr@{}', 'Fuerza de cada barra sobre la brida (kN, ejes del modelo) en ' + comb(t_rec) + r'. $X$: eje del puente; $Y$: vertical; $Z$: lateral. Origen: Modelo estructural.'))
    rx, ry, rz = 172.75, None, None
    A(paso('Fuerza normal y cortes en la placa G', al(rf"N &= |F_X| = \boxed{{{kN(fp['N'])}}}\quad\text{{(separa la placa de la base)}}", rf"V_u &= F_Z = \boxed{{{kN(fp['Vt'][0])}}},\qquad V_v = F_Y = \boxed{{{kN(fp['Vt'][1])}}}"),
           'Equilibrio; Modelo estructural', 'La fuerza de las tres barras se separa en la dirección perpendicular a la placa y en las dos del plano de la placa.'))
    C_, n_, u_, v_ = K.pernos_risa(*D.NUDOS[t_rec['nudo']]); M0 = np.array(t_rec['M']); d_ = np.array(t_rec['rN']) - C_; MF = np.cross(d_, F); Mc = M0 + MF
    assert np.allclose(Mc, fp['Mc'], atol=1), (Mc, fp['Mc'])
    A(paso('Momentos en el centro del grupo de bulones', al(r"\mathbf{M}_C &= \mathbf{M} + \mathbf{d}\times\mathbf{F},\qquad \mathbf{d} = (" + ';\\ '.join(fm(x, 1) for x in d_) + r")\mm",
              r"M_{C,X} &= M_X + d_Y F_Z - d_Z F_Y = " + f"{fm(M0[0]/1e6,3)} {sg(MF[0])} = {kNm(Mc[0], 3)}", r"M_{C,Y} &= M_Y + d_Z F_X - d_X F_Z = " + f"{fm(M0[1]/1e6,3)} {sg(MF[1])} = {kNm(Mc[1], 3)}",
              r"M_{C,Z} &= M_Z + d_X F_Y - d_Y F_X = " + f"{fm(M0[2]/1e6,3)} {sg(MF[2])} = {kNm(Mc[2], 3)}",
              rf"|M_n| &= |M_{{C,X}}| = \boxed{{{kNm(abs(fp['Mloc'][0]))}}},\quad |M_u| = |M_{{C,Z}}| = \boxed{{{kNm(abs(fp['Mloc'][1]))}}},\quad |M_v| = |M_{{C,Y}}| = \boxed{{{kNm(abs(fp['Mloc'][2]))}}}"),
           'Equilibrio; Modelo estructural', r'$\mathbf{d}$ es la distancia del centro de los bulones al nudo del modelo. $M_n$ hace girar la placa en su plano; $M_u$ y $M_v$ la despegan por un borde.'))
    sx, sz_ = D.NUDOS[t_rec['nudo']]; pu = -sz_ * np.array([p[0] for p in Gm['pernos']]); pv = np.array([p[1] for p in Gm['pernos']]); T = np.array(fp['T'])
    gu = np.sign(fp['Mloc'][1] * sx); gv = np.sign(-fp['Mloc'][2] * sx); yv = gu * pv + np.abs(pv).max(); yu = gv * pu + np.abs(pu).max()
    Cu = abs(fp['Mloc'][1]) * yv.sum() / (yv**2).sum(); Cv = abs(fp['Mloc'][2]) * yu.sum() / (yu**2).sum(); assert abs(T.sum() - fp['N'] - Cu - Cv) < 1
    A(r"\begin{figure}[H]\centering " + '% esq:dcl\n' + G_.giro(Gm['pernos'], fp['N'], fp['Mloc'][1], gu, 7.2, T=T) + r"\hspace{8mm}" + G_.tracciones(Gm['pernos'], T, t_rec['i'], 6.0)
      + r"\caption{Cuerpo libre de la placa G. Izquierda, corte vertical: el tubo la separa y la gira, los bulones tiran y la base empuja en la fila comprimida. Derecha, vista de frente: tracción de cada bulón en kN.}\end{figure}")
    A(paso('Control de equilibrio de la placa', al(r"C_u &= |M_u|\,\frac{\sum y_v}{\sum y_v^2} = " + rf"{fm(abs(fp['Mloc'][1])/1e3, 0)}\cdot\frac{{{fm(yv.sum(), 0)}}}{{{fm((yv**2).sum(), 0)}}} = {kN(Cu, 1)},\qquad C_v = |M_v|\,\frac{{\sum y_u}}{{\sum y_u^2}} = {kN(Cv, 1)}",
              rf"\sum T_i - C_u - C_v - N &= {fm(T.sum()/1e3, 1)} - {fm(Cu/1e3, 1)} - {fm(Cv/1e3, 1)} - {fm(fp['N']/1e3, 1)} = \boxed{{{fm((T.sum()-Cu-Cv-fp['N'])/1e3 + 0., 1)}}}"),
           'Supuesto S-UA5-04', r'La suma de tracciones de los bulones, menos el empuje de la base en las dos filas comprimidas, tiene que dar la fuerza de las barras. $y_v$ e $y_u$ son las distancias a la fila comprimida.'))

    # ================================================================ 6. verificaciones
    A(r"\needspace{22\baselineskip}\section{Verificaciones de resistencia}")
    pu = np.array([p[0] for p in Gm['pernos']]); pv = np.array([p[1] for p in Gm['pernos']])
    i = t_rec['i']; T = np.array(fp['T']); Vb = np.array(fp['V'])
    nu = NU[t_rec['caso']]
    phiRnt = K.PHI * K.FNT * K.AB
    # tracción
    A(ch('Bulón: tracción', comb(t_rec), kN(T[i]), kN(phiRnt), t_rec['dcr']))
    sx = D.NUDOS[t_rec['nudo']][0]
    gu = np.sign(fp['Mloc'][1] * sx); yv = gu * pv + np.abs(pv).max()
    gv = np.sign(-fp['Mloc'][2] * sx); yu = gv * pu + np.abs(pu).max()
    A(paso('Tracción del bulón más cargado',
           al(r"T_i &= \frac{N}{8} + \frac{|M_u|\,y_{v,i}}{\sum y_v^2} + \frac{|M_v|\,y_{u,i}}{\sum y_u^2}",
              rf"T_{{{i+1}}} &= \frac{{{fm(fp['N']/1e3,2)}}}{{8}} \\ &\quad + \frac{{{fm(abs(fp['Mloc'][1])/1e6,3)}\cdot10^3\cdot{fm(yv[i],1)}}}{{{fm((yv**2).sum(),0)}}} \\ &\quad + \frac{{{fm(abs(fp['Mloc'][2])/1e6,3)}\cdot10^3\cdot{fm(yu[i],1)}}}{{{fm((yu**2).sum(),0)}}} = \boxed{{{kN(T[i],2)}}}"),
           'Supuesto S-UA5-04', 'Distancias medidas desde la fila extrema comprimida en cada dirección.',
           fig=G_.tracciones(Gm['pernos'], T, i, 5.4)))
    A(paso('Resistencia a tracción',
           al(r"\phi R_n &= \phi\,F_{nt}\,A_b = 0{,}75\cdot750\cdot314{,}2 = \boxed{" + kN(phiRnt) + "}",
              rf"U &= \frac{{T_i}}{{\phi R_n}} = \boxed{{{fm(t_rec['dcr'],3)}}}\quad(\text{{sin }}\phi:\ {fm(t_rec['dcr']*K.PHI,3)}),\qquad n = \frac{{R_n}}{{T_i/\nu}} = {fm(phiRnt/K.PHI/(T[i]/nu),1)}"),
           'AISC 360-22 J3.7 (J3-1), t.~J3.2; I-UA5-01',
           exp='Tensión nominal de la norma por el área del bulón.',
           fig=G_.bulon(T[i], area='$A_b=314.2$')))
    # ISO tracción
    ri = E['iso_trac']['todas']
    A(ch('ISO: tracción adicional del bulón', comb(ri), kN(ri['dem'] / ri['nu']) + r' (sin $\nu$)', kN(ri['cap']), ri['dcr']))
    A(paso('Tracción adicional admisible',
           al(rf"l_g &= t_{{arand}} + t^G = 4{{,}}1 + 12{{,}}7 = {fm(R['LG'],1)}\mm,\quad l_g/d = {fm(R['LG']/20,2)}\ \Rightarrow\ \phi_{{el}} = {fm(R['PHI_EL'],3)}",
              r"N_a &= \frac{0{,}12\,R_{p0,2}\,A_s}{\nu_a\,\phi_{el}} = \frac{0{,}12\cdot900\cdot245}{" + fm(ri['nu'], 2) + r"\cdot" + fm(R['PHI_EL'], 3) + r"} = \boxed{" + kN(ri['cap']) + "}",
              rf"U_{{ISO}} &= \frac{{T_i/\nu}}{{N_a}} = \frac{{{fm(ri['dem']/1e3,2)}/{fm(ri['nu'],2)}}}{{{fm(ri['cap']/1e3,1)}}} = \boxed{{{fm(ri['dcr'],3)}}}"),
           'ISO 5049-1 §6.3.2, t.~15; I-UA5-04',
           exp='Fuerza externa que el bulón pretensado admite sin pasar su límite, según la parte de la fuerza que le toca al bulón.',
           fig=G_.bulon(ri['dem'] / ri['nu'], lg=True)))
    # corte
    rc = E['corte']['todas']; phiRnv = K.PHI * K.FNV * K.AB
    A(ch('Bulón: corte', comb(rc), kN(rc['dem']), kN(phiRnv), rc['dcr']))
    Vc = rc['fp']
    A(paso('Corte del bulón más cargado',
           al(r"V_i &= \sqrt{\left(\frac{V_u}{8}-\frac{M_n v_i}{J}\right)^2+\left(\frac{V_v}{8}+\frac{M_n u_i}{J}\right)^2},\qquad J=\textstyle\sum(u^2+v^2) = " + fm(float((pu**2+pv**2).sum()), 0) + r"\,\mathrm{mm^2}",
              rf"V_u &= {kN(Vc['Vt'][0])},\ V_v = {kN(Vc['Vt'][1])},\ M_n = {kNm(Vc['Mloc'][0],3)}\ \Rightarrow\ V_i = \boxed{{{kN(rc['dem'],2)}}}",
              r"\phi R_n &= \phi\,F_{nv}A_b = 0{,}75\cdot450\cdot314{,}2 = " + kN(phiRnv) + rf",\quad U = \boxed{{{fm(rc['dcr'],3)}}}\ (\text{{sin }}\phi:\ {fm(rc['dcr']*K.PHI,3)})"),
           'AISC 360-22 J3.7, t.~J3.2; I-UA5-01',
           exp='Corte directo en partes iguales más el giro de la placa en su plano, sumados como vectores.',
           fig=G_.corte(Gm['pernos'], Vc['Vu'], Vc['Vv'], rc['i'], Vc['Vt'])))
    # interacción
    rq = E['interaccion']['todas']
    A(ch('Bulón: tracción con corte', comb(rq), kN(rq['dem']), kN(rq['cap']), rq['dcr']))
    A(paso('Tensión de tracción reducida por el corte',
           al(r"F_{nt}^\prime &= 1{,}3F_{nt} - \frac{F_{nt}}{\phi F_{nv}}f_{rv} \le F_{nt},\qquad f_{rv} = V_i/A_b = " + fm(rq['frv'], 1) + r"\MPa",
              rf"F_{{nt}}^\prime &= 1{{,}}3\cdot750 - \frac{{750}}{{0{{,}}75\cdot450}}\cdot{fm(rq['frv'],1)} = {fm(1.3*750-750/(0.75*450)*rq['frv'],0)}\ \Rightarrow\ {fm(rq['Fnt2'],0)}\MPa",
              rf"\phi R_n &= 0{{,}}75\cdot{fm(rq['Fnt2'],0)}\cdot314{{,}}2 = {kN(rq['cap'])},\qquad U = \frac{{{fm(rq['dem']/1e3,2)}}}{{{fm(rq['cap']/1e3,1)}}} = \boxed{{{fm(rq['dcr'],3)}}}"),
           'AISC 360-22 J3.8 (J3-2, J3-3a)',
           exp='Un bulón cortado resiste menos tracción: la norma baja la tensión disponible.',
           fig=G_.bulon(rq['dem'], rq['frv'] * K.AB)))
    # deslizamiento
    rs = E['desliz']['todas']
    A(ch('Deslizamiento G--UT', comb(rs), kN(rs['dem']), kN(rs['cap']), rs['dcr']))
    A(paso('Resistencia al deslizamiento del bulón',
           al(r"k_{sc} &= 1 - \frac{T_i}{D_u T_b n_b} = 1 - \frac{" + fm(rs['T'] / 1e3, 2) + r"}{1{,}13\cdot179\cdot1} = " + fm(rs['ksc'], 3),
              r"\phi R_n &= \phi\,\mu\,D_uT_b\,h_f\,n_s\,k_{sc} = 1{,}0\cdot0{,}30\cdot1{,}13\cdot179\cdot1\cdot1\cdot" + fm(rs['ksc'], 3) + r" = \boxed{" + kN(rs['cap']) + "}",
              rf"U &= \frac{{V_i}}{{\phi R_n}} = \frac{{{fm(rs['dem']/1e3,2)}}}{{{fm(rs['cap']/1e3,1)}}} = \boxed{{{fm(rs['dcr'],3)}}}"),
           'AISC 360-22 J3.9 (J3-4), J3.10 (J3-5a); I-UA5-02; Supuesto S-UA5-02',
           'La unión se diseña de deslizamiento crítico: carga dinámica con inversión (AISC J3.1; ISO §6.3).',
           fig=G_.apriete(179, rs['dem'])))
    rsi = E['iso_desliz']['todas']; c = rsi['caso']
    Na_c = R['Na'][c]
    A(ch('ISO: deslizamiento', comb(rsi), kN(rsi['dem'] / rsi['nu']) + r' (sin $\nu$)', kN(rsi['cap']), rsi['dcr']))
    A(paso('Fuerza transmisible por rozamiento',
           al(r"T_a &= \frac{(F-N_a)\,\mu\,n}{\nu_T} = \frac{(155-" + fm(Na_c / 1e3, 1) + r")\cdot0{,}30\cdot1}{" + fm(K.NU_T[c], 2) + r"} = \boxed{" + kN(rsi['cap']) + "}",
              rf"U_{{ISO}} &= \frac{{V_i/\nu}}{{T_a}} = \frac{{{fm(rsi['dem']/1e3,2)}/{fm(rsi['nu'],2)}}}{{{fm(rsi['cap']/1e3,1)}}} = \boxed{{{fm(rsi['dcr'],3)}}}"),
           'ISO 5049-1 §6.3.1, §6.3.2, t.~12, t.~13; I-UA5-02',
           exp='Rozamiento que queda después de descontar la tracción, con la fuerza de apriete de la ISO.',
           fig=G_.apriete(155, rsi['dem'] / rsi['nu'])))
    # aplastamiento
    ra = E['aplast_G']['todas']
    A(ch('Placa G: aplastamiento y desgarro', comb(ra), kN(ra['dem']), kN(ra['cap']), ra['dcr']))
    A(paso('Resistencia del agujero más exigido',
           al(rf"l_c &= {fm(ra['lcb'],1)}\mm\quad(\text{{en la dirección de }}V_i)",
              r"R_n &= \min(2{,}4\,d\,t^G F_u^G;\ 1{,}2\,l_c\,t^G F_u^G) = \min(" + kN(ra['Rap']) + r";\ " + kN(ra['Rde']) + ")",
              rf"\phi R_n &= 0{{,}}75\,R_n = \boxed{{{kN(ra['cap'])}}},\qquad U = \frac{{{fm(ra['dem']/1e3,2)}}}{{{fm(ra['cap']/1e3,1)}}} = \boxed{{{fm(ra['dcr'],3)}}}"),
           'AISC 360-22 J3.11 (J3-6a, J3-6c)',
           'En la base UT la fuerza pasa por la rosca (31,75 mm de F-36); la placa G, más delgada y de menor $F_u$, gobierna.',
           fig=G_.borde(Gm['pernos'], ra['i'], ra['lcb'], ra['dir'])))
    # corte G
    rg = E['corte_G']['todas']
    A(ch('Placa G: corte de la sección bruta', comb(rg), kN(rg['dem']), kN(rg['cap']), rg['dcr']))
    A(paso('Fluencia por corte',
           al(r"\phi R_n &= 1{,}00\cdot0{,}60\,F_y^G\,A_{gv} = 0{,}60\cdot235\cdot(300\cdot12{,}7) = \boxed{" + kN(rg['cap']) + "}",
              rf"U &= \frac{{\sqrt{{V_u^2+V_v^2}}}}{{\phi R_n}} = \frac{{{fm(rg['dem']/1e3,1)}}}{{{fm(rg['cap']/1e3,1)}}} = \boxed{{{fm(rg['dcr'],3)}}}"),
           'AISC 360-22 J4.2 (J4-3)', 'Fuerza en el plano completa contra el ancho menor de la placa.',
           fig=G_.seccion_g(Gm['pernos'], rg['fp']['Vt'])))
    # flexión G
    rf_ = E['flex_G']['todas']; lin = rf_['linea']
    tipo = rf_['tipo']
    capeq = (r"\phi M_n &= 0{,}90\,F_y^G\,\frac{b_{ef}\,(t^G)^2}{4} = 0{,}90\cdot235\cdot\frac{" + fm(rf_['beff'], 0) + r"\cdot12{,}7^2}{4} = \boxed{" + kNm(rf_['cap'], 3) + "}") if tipo == 'placa' else \
        (r"\phi M_n &= 0{,}90\,F_y^G\,S_T = 0{,}90\cdot235\cdot" + fm(rf_['ST'] / 1e3, 1) + r"\cdot10^3 = \boxed{" + kNm(rf_['cap'], 3) + "}")
    A(ch('Placa G: flexión', comb(rf_), kNm(rf_['dem'], 3), kNm(rf_['cap'], 3), rf_['dcr']))
    A(paso('Momento en la línea de la cara del cordón (' + {'abajo': 'inferior', 'arriba': 'superior', 'adentro': 'interior', 'afuera': 'exterior'}[lin] + ')',
           al(r"b'_i &= b_i - \tfrac{d}{2} = b_i - 10\mm,\qquad M_f = \textstyle\sum T_i\,b'_i",
              r"b_{ef} &= \min(2\,b\,n;\ s + 2\,b;\ L) = \min(" + fm(2 * rf_['bmax'] * rf_['n'], 0) + ";\\ " + fm(rf_['sep'] + 2 * rf_['bmax'], 0) + ";\\ " + fm(rf_['Ll'], 0) + ") = " + fm(rf_['beff'], 0) + r"\mm",
              r"M_f &= \boxed{" + kNm(rf_['dem'], 3) + "}", capeq,
              rf"U &= \frac{{M_f}}{{\phi M_n}} = \boxed{{{fm(rf_['dcr'],3)}}}\quad(\text{{sin }}\phi:\ {fm(rf_['dcr']*0.9,3)}),\qquad n = {fm(NU[rf_['caso']]/(rf_['dcr']*0.9),2)}"),
           'AISC 360-22 F11 (F11-1: $Z=1{,}5\\,S$); I-UA5-05; Supuesto S-UA5-04',
           fig=G_.linea_flex(Gm['pernos'], lin, rf_['beff'], rf_['bmax'], rf_['ini']), exp='Franja de G fuera de la cara del cordón, en voladizo, cargada por los bulones de esa franja; $b$ = distancia de la fila más alejada a la línea, $n$ = bulones de esa fila, $s$ = separación entre ellos, $L$ = lado de la placa. Brazo $b^{\\prime}$: AISC DG 24, notación de la palanca.'))
    sgp = rf_['sig'][lin]; bp = rf_['bmax'] - 10; Vf = rf_['dem'] / bp
    A(paso('Diagramas de la franja', al(rf"|V| &= \textstyle\sum T_i = \frac{{M_f}}{{b'}} = \frac{{{fm(rf_['dem']/1e3, 0)}}}{{{fm(bp, 0)}}} = {kN(Vf)},\qquad M_{{máx}} = M_f = {kNm(rf_['dem'], 3)}"), 'Cuerpo libre de la franja',
           'La franja es una ménsula empotrada en la cara del cordón. Los bulones de la franja están a la misma distancia de la cara del tubo. El corte es constante entre ellos y el empotramiento; el momento crece hasta la cara del tubo. Signos: $dM/dx = V$.', fig=G_.voladizo(Vf, bp, rf_['dem'], 4.8)))
    A(paso('Tensión en el espesor de la placa', al(rf"\sigma &= \frac{{6\,M_f}}{{b_{{ef}}\,(t^G)^2}} = \frac{{6\cdot{fm(rf_['dem']/1e3, 0)}\cdot10^3}}{{{fm(rf_['beff'], 0)}\cdot12.7^2}} = \boxed{{{fm(sgp, 1)}\MPa}}"), 'Resistencia de materiales',
           'Tensión en la cara de la placa con reparto elástico (izquierda). La norma admite llegar al reparto plástico (derecha), que es el que usa la resistencia de arriba.', fig=G_.espesor(sgp, 235)))
    rn = {k: E[k]['todas'] for k in ('nerv_placa', 'nerv_metal', 'nerv_cordon', 'nerv_corte_pared', 'nerv_pared')}
    n = K.NV; qv = lambda x: fm(x, 0) + r'\,N/mm'; LN = {'abajo': 'inferior', 'afuera': 'de costado'}
    r = rn['nerv_placa']
    A(ch(f"Nervio G3 {LN[r['linea']]}: filetes contra la placa G", comb(r), qv(r['dem']), qv(r['cap']), r['dcr']))
    A(paso('Fuerza y momento que toma el nervio',
           al(rf"F_z &= \textstyle\sum T_i = {kN(r['Fz'])},\qquad M = \sum T_i\,b_i = {kNm(r['Mn'], 3)}"),
           'I-UA5-06', 'Bulones de la franja del nervio; $b_i$ es la distancia del bulón a la cara del cordón. Todo el momento se asigna al nervio, del lado seguro para sus filetes y para la pared del cordón.',
           fig=G_.nervio(n, r['Fz'], r['Mn'])))
    A(paso('Fuerza por largo en los dos filetes contra G',
           al(rf"L_p &= H - c = {fm(n['Lp'], 0)}\mm,\qquad e_c = \tfrac{{H+c}}{{2}} = {fm(n['ec'], 1)}\mm",
              r"q_p &= \frac{F_z}{2L_p} + \frac{|M - F_z\,e_c|}{2\,L_p^2/6} = \boxed{" + qv(r['dem']).replace('N/mm', r'\mathrm{N/mm}') + "}",
              r"\phi R_n &= 0{,}75\cdot0{,}60\cdot480\cdot0{,}707\cdot6 = " + qv(r['cap']).replace('N/mm', r'\mathrm{N/mm}') + rf",\qquad U = \boxed{{{fm(r['dcr'], 3)}}}"),
           'AISC 360-22 J2.4 (J2-4)', '$c$ es el chaflán de 10 mm; $e_c$, el centro del filete medido desde el cordón.',
           fig=G_.nervio(n, None, None, qp=r['dem'])))
    r = rn['nerv_metal']
    A(paso('Metal base del nervio entre los dos filetes',
           al(r"\phi R_n &= \min(0{,}6F_y;\ 0{,}75\cdot0{,}6F_u)\,t^{G3} = \min(141;\ 162)\cdot12{,}7 = " + qv(r['cap']).replace('N/mm', r'\mathrm{N/mm}'),
              rf"U &= \frac{{2q_p}}{{\phi R_n}} = \frac{{{fm(r['dem'], 0)}}}{{{fm(r['cap'], 0)}}} = \boxed{{{fm(r['dcr'], 3)}}}"),
           'AISC 360-22 J4.2 (J4-3, J4-4); Manual AISC parte 9, ec. 9-3',
           exp='La chapa del nervio, entre sus dos filetes, tiene que pasar la misma fuerza por corte.',
           fig=G_.nervio(n, None, None, metal=-1)))
    r = rn['nerv_cordon']
    A(ch(f"Nervio G3 {LN[r['linea']]}: filetes contra el cordón", comb(r), qv(r['dem']), qv(r['cap']), r['dcr']))
    A(paso('Fuerza por largo en los dos filetes contra el cordón',
           al(rf"L_z &= L - c = {fm(n['Lz'], 0)}\mm,\qquad q_v = \frac{{F_z}}{{2L_z}} = {fm(r['qv'], 0)},\qquad q_m = \frac{{M}}{{2\,L_z^2/6}} = {fm(r['qm'], 0)}\,\mathrm{{N/mm}}",
              rf"q_c &= \sqrt{{q_v^2+q_m^2}} = \boxed{{{fm(r['dem'], 0)}\,\mathrm{{N/mm}}}},\qquad U = \frac{{{fm(r['dem'], 0)}}}{{{fm(r['cap'], 0)}}} = \boxed{{{fm(r['dcr'], 3)}}}"),
           'AISC 360-22 J2.4 (J2-4)',
           exp='La fuerza corre a lo largo del filete y el momento tira en un extremo y empuja en el otro.',
           fig=G_.nervio(n, None, None, qv=r['qv'], qm=r['qm'])))
    r = rn['nerv_corte_pared']
    A(paso('Pared del cordón junto al filete',
           al(r"\phi R_n &= \min(0{,}6F_y;\ 0{,}75\cdot0{,}6F_u)\,t = \min(132;\ 139{,}5)\cdot5{,}91 = " + qv(r['cap']).replace('N/mm', r'\mathrm{N/mm}') + r"\\ U &= \boxed{" + fm(r['dcr'], 3) + "}"),
           'AISC 360-22 J4.2 (J4-3, J4-4); Manual AISC parte 9, ec. 9-2',
           exp='La pared del tubo recibe por corte la fuerza de cada filete.',
           fig=G_.pared(r['dem'] * n['Lz'] / 2)))
    r = rn['nerv_pared']
    A(ch(f"Pared del cordón bajo el nervio G3 {LN[r['linea']]}: plastificación", comb(r), kNm(r['dem'], 3), kNm(r['cap'], 3), r['dcr']))
    A(paso('Momento del nervio sobre la pared y resistencia por líneas de fluencia',
           al(rf"M &= {kNm(r['dem'], 3)},\qquad N = 0",
              r"M_n &= \frac{t^2 F_y}{4}\,Q_f\,L_z\left(\frac{2B}{L_z}+\frac{4L_z}{B-t^{G3}}+8\sqrt{\frac{B}{B-t^{G3}}}\right) = \boxed{" + kNm(r['cap'], 2) + rf"}},\qquad Q_f = {fm(r['Qf'], 2)}",
              rf"U &= \frac{{M}}{{\phi M_n}} = \boxed{{{fm(r['dcr'], 3)}}}\qquad(\phi = 1.00)"),
           'Manual AISC 15.ª, parte 9, ec. 9-32; Decisión interna D-153; I-UA5-06',
           'El nervio le pasa a la cara del tubo un momento en su plano. La fuerza del nervio corre a lo largo del tubo, así que no hay fuerza normal a la cara. $t = 5.91$ mm, $B = 120$ mm, $L_z = 110$ mm.',
           fig=G_.pared(r['dem'] / (n['Lz'] / 2))))
    r = E['nerv_sec']['todas']; s_, ta = r['sig'], r['tau']; W_ = n['t'] * n['Lz']**2 / 6; Aw = n['t'] * n['Lz']; c_, rad, ang = principales(s_, ta)
    A(ch(f"Nervio G3 {LN[r['linea']]}: sección junto al cordón", comb(r), kNm(r['dem'], 3), kNm(r['cap'], 3), r['dcr']))
    A(paso('Diagramas del nervio', al(rf"|V| &= F_z = {kN(r['Fz'])},\qquad M = {kNm(r['Mn'], 3)}"), 'Cuerpo libre del nervio', 'El nervio trabaja como una ménsula empotrada en el cordón: los bulones tiran a la distancia media $M/F_z$ de la cara del tubo. Signos: $dM/dx = V$.',
           fig=G_.voladizo(r['Fz'], r['Mn'] / r['Fz'], r['Mn'], 5.0, 'cordón', 'placa G', 'nervio')))
    A(paso('Tensiones en los puntos de la sección', al(rf"\sigma_A &= \frac{{M}}{{t\,L_z^2/6}} = \frac{{{fm(r['Mn']/1e6, 3)}\cdot10^6}}{{{fm(W_, 0)}}} = \boxed{{{fm(s_, 1)}\MPa}}", rf"\tau &= \frac{{F_z}}{{t\,L_z}} = \frac{{{fm(r['Fz']/1e3, 1)}\cdot10^3}}{{{fm(Aw, 0)}}} = \boxed{{{fm(ta, 1)}\MPa}}"),
           'Resistencia de materiales; $L_z=110$ mm, $t=12.7$ mm', 'Sección pegada al cordón, con reparto elástico. En los extremos A y B la flexión es máxima, con signo contrario; el corte se toma parejo en todo el largo, y se suma en A del lado seguro.', fig=G_.seccion_nervio(s_, ta)))
    A(paso('Tensiones principales en A', al(rf"\sigma_1,\ \sigma_2 &= \frac{{\sigma_A}}{{2}} \pm \sqrt{{\left(\frac{{\sigma_A}}{{2}}\right)^2+\tau^2}} = {fm(c_, 1)} \pm {fm(rad, 1)}", rf"\sigma_1 &= \boxed{{{fm(c_+rad, 1)}\MPa}},\quad \sigma_2 = {fm(c_-rad, 1)}\MPa", rf"\tau_{{máx}} &= {fm(rad, 1)}\MPa,\qquad \theta = {fm(ang, 1)}^\circ"),
           'Shigley, 11.ª ed. SI, ec. 3-13 y 3-14', r'El círculo de Mohr reúne las tensiones del punto en todas las direcciones. $\theta$ es el giro hasta la dirección de $\sigma_1$. Es una lectura del estado de tensiones; la resistencia se decide en el paso siguiente.', fig=G_.mohr(s_, ta, ancho=5.0)))
    A(paso('Resistencia a flexión y a corte', al(rf"\phi M_n &= 0.90\,F_y\,\frac{{t\,L_z^2}}{{4}} = 0.90\cdot235\cdot\frac{{12.7\cdot110^2}}{{4}} = \boxed{{{kNm(r['cap'], 2)}}},\qquad U_M = \frac{{{fm(r['Mn']/1e6, 3)}}}{{{fm(r['cap']/1e6, 2)}}} = {fm(r['Mn']/r['cap'], 3)}",
              rf"\phi V_n &= 1.00\cdot0.60\,F_y\,t\,L_z = {kN(r['Vn'])},\qquad U_V = \frac{{{fm(r['Fz']/1e3, 1)}}}{{{fm(r['Vn']/1e3, 1)}}} = {fm(r['Fz']/r['Vn'], 3)}",
              rf"\frac{{H\,L_z}}{{t^2}} &= \frac{{60\cdot110}}{{12.7^2}} = {fm(60*110/12.7**2, 1)} \le \frac{{0.08\,E}}{{F_y}} = {fm(.08*200e3/235, 1)},\qquad U = \boxed{{{fm(r['dcr'], 3)}}}"),
           'AISC 360-22 J4.5, F11 (F11-1, F11.2a) y J4.2 (J4-3)', 'La chapa llega a su momento plástico; por su proporción no pandea de costado. El corte se compara aparte.', fig=G_.elemento(s_, ta)))
    ru = E['flex_UT']['todas']
    A(ch('Base UT: flexión junto al filete', comb(ru), kNm(ru['dem'], 3), kNm(ru['cap'], 3), ru['dcr']))
    A(paso('Franja entre el filete del borde y la fila vecina',
           al(rf"M_f &= \textstyle\sum T_i\,e = {kNm(ru['dem'],3)},\qquad e = {fm(ru['e'],1)}\mm,\quad b_{{ef}} = 4\,e\,n = {fm(ru['beff'],0)}\mm",
              r"\phi M_n &= 0{,}90\,F_y^{UT}\frac{b_{ef}(t^{UT})^2}{4} = 0{,}90\cdot345\cdot\frac{" + fm(ru['beff'], 0) + r"\cdot31{,}75^2}{4} = " + kNm(ru['cap'], 2) + rf",\qquad U = \boxed{{{fm(ru['dcr'],3)}}}"),
           'AISC 360-22 F11; I-UA5-05',
           exp='La base trabaja en voladizo entre su filete contra la testera y la primera fila de bulones.',
           fig=G_.voladizo(ru['dem'] / ru['e'], ru['e'], ru['dem'], 4.6, 'filete')))
    # barrido
    rb = E['barrido']['todas']
    A(ch('Base UT: barrido de la rosca', comb(rb), kN(rb['dem']), kN(rb['cap']), rb['dcr']))
    A(paso('Área de barrido de la rosca interior',
           al(r"D_2 &= d - 0{,}6495\,P = 20 - 0{,}6495\cdot2{,}5 = " + fm(R['D2'], 3) + r"\mm",
              r"L_e &= L - t_{ar} - t^{G} - 2P = 45 - 4 - 12{,}7 - 2\cdot2{,}5 = " + fm(R['LE_UT'], 2) + r"\mm",
              r"A_{sn} &= \pi\,d\,L_e\,\frac{P/2 + (d-D_2)\tan30^\circ}{P} = \pi\cdot20\cdot" + fm(R['LE_UT'], 2) + r"\cdot\frac{" + fm(R['ANCHO'], 3) + r"}{2{,}5} = \boxed{" + fm(R['Asn'], 0) + r"\,\mathrm{mm^2}}"),
           'Perfil básico de la rosca métrica (designación M20$\\times$2,5); I-UA5-03; Decisión interna D-114',
           'Superficie cilíndrica de diámetro $d$ por donde se cortarían los filetes de la base.',
           fig=G_.bulon(rosca='$L_e$')))
    A(paso('Resistencia al barrido',
           al(r"\phi R_n &= 0{,}75\cdot0{,}60\,F_u^{UT}A_{sn} = 0{,}75\cdot0{,}60\cdot490\cdot" + fm(R['Asn'], 0) + r" = \boxed{" + kN(rb['cap']) + "}",
              rf"U &= \frac{{T_b+T_i}}{{\phi R_n}} = \frac{{179 + {fm(rb['T']/1e3,2)}}}{{{fm(rb['cap']/1e3,1)}}} = \boxed{{{fm(rb['dcr'],3)}}},\qquad n = {fm(rb['cap']/0.75/(rb['dem']/NU[rb['caso']]),1)}"),
           'AISC 360-22 J4.2 (J4-4)', 'Lado seguro: toda la tracción externa se suma al pretensado.',
           fig=G_.bulon(rb['dem'])))
    A(paso('Jerarquía: el bulón rompe antes que la rosca de la base',
           al(r"A_s R_{m,\text{máx}} &= 245\cdot1200 = " + kN(R['rotura_bulon']) + r",\qquad 0{,}60\,F_u^{UT}A_{sn} = " + kN(R['barrido_nominal']),
              r"\frac{A_sR_{m,\text{máx}}}{0{,}60F_u^{UT}A_{sn}} &= \boxed{" + fm(R['rotura_bulon'] / R['barrido_nominal'], 2) + r"} < 1,\qquad L_{e,\text{mín}} = \frac{A_sR_{m,\text{máx}}}{0{,}60F_u^{UT}\pi d\,(\ldots)/P} = " + fm(R['Le_min'], 1) + r"\mm"),
           'ISO 5049-1 t.~16 (nota); criterio del subproyecto: la rosca no se barre',
           'Ni con el apriete máximo ni con la rotura del bulón se barre la rosca de la base; la testera no trabaja como tuerca.'))
    # filetes
    fil = [('fil_UT', 'Filete base UT--testera', 8, 'grupo perimetral de la base (tramos rectos, 796 mm)')]
    if K.CARTELAS:
        fil += [('fil_G2', 'Filete cartela G2--placa G', 8, 'dos filetes de 130 mm'), ('fil_G1', 'Filete cartela G1--placa G', 6, 'dos filetes de 80 mm')]
    SEG = dict(fil_UT=K.filete_UT(), fil_G1=K.filete_G1(), fil_G2=K.filete_G2())
    for k, tt, h, desc in fil:
        r = E[k]['todas']
        A(ch(tt, comb(r), fm(r['dem'], 0) + r'\,N/mm', fm(r['cap'], 0) + r'\,N/mm', r['dcr']))
        A(paso('Fuerza por unidad de largo (método elástico)',
               al(r"\mathbf{q}(\mathbf{r}) &= \frac{\mathbf{F}}{L} + \mathbf{J}^{-1}\mathbf{M}_c\times\mathbf{r},\qquad L = " + fm(r['L'], 0) + r"\mm",
                  r"q_{\text{máx}} &= \boxed{" + fm(r['dem'], 0) + r"\,\mathrm{N/mm}}"),
               'Método elástico del grupo de filetes; ' + desc,
               exp=rf"La fuerza ($F={fm(r['fuerza']/1e3, 1)}$ kN) se reparte pareja en el largo y el momento en el centro del grupo ($M_c={fm(r['momento']/1e6, 2)}$ kN·m) crece con la distancia. En rojo, el punto más exigido.",
               fig=G_.grupo([(a[:2], b[:2]) for a, b in SEG[k]], h, r['dem'], 0, marca=r['punto'][:2], nom=k)))
        A(paso('Resistencia del filete',
               al(rf"a &= 0{{,}}707\,h = 0{{,}}707\cdot{h} = {fm(r['a'],2)}\mm",
                  r"\phi R_n &= 0{,}75\cdot0{,}60\,F_{EXX}\,a = 0{,}75\cdot0{,}60\cdot480\cdot" + fm(r['a'], 2) + r" = \boxed{" + fm(r['cap'], 0) + r"\,\mathrm{N/mm}}",
                  rf"U &= \frac{{q}}{{\phi R_n}} = \boxed{{{fm(r['dcr'],3)}}}\quad(\text{{sin }}\phi:\ {fm(r['dcr']*0.75,3)})",
                  rf"\text{{ISO: }}\tau_w &= q/a = {fm(r['tw'],1)}\MPa,\ \tau_{{w,adm}}\nu = {fm(r['iso'],1)}\MPa,\ U_{{ISO}} = {fm(r['Uiso'],3)},\ n = {fm(NU[r['caso']]/r['Uiso'],2)}"),
               'AISC 360-22 J2.4 (J2-4, $k_{ds}=1$); ISO 5049-1 t.~10 (control)',
               exp='El filete se corta por su garganta, el plano más angosto de la soldadura.', fig=G_.filete(h)))
        if k == 'fil_UT':
            b = E['base_UT']['todas']
            A(paso('Metal base: alma de la testera junto al filete',
                   al(r"\phi R_n &= \min(0{,}6F_y;\ 0{,}75\cdot0{,}6F_u)\,t = \min(141;\ 162)\cdot15{,}9 = \boxed{" + fm(b['cap'], 0) + r"\,\mathrm{N/mm}}\\ U &= \boxed{" + fm(b['dcr'], 3) + "}"),
                   'AISC 360-22 J4.2 (J4-3, J4-4); Manual AISC parte 9, ec. 9-2; Supuesto S-UA5-05', 'El alma (15,9 mm) es la más delgada de las dos piezas unidas.'))
    if not K.CARTELAS:
        A(r"\noindent\textbf{Filetes de las cartelas contra la placa G.} Se verifican en la memoria del nudo NS-8, con las fuerzas de interfaz de su método.")
    A(r"""\tema{Geometría de los bulones}
""" + tabla('Requisito & Valor & Límite & Origen', [
        rf"Separación mínima entre centros & {fm(GEO['s_min'],1)} mm & $\ge 3d$ = 60 mm (preferida; mín. 2.67$d$) & AISC J3.4",
        rf"Distancia a borde mínima (G / UT) & {fm(GEO['e_min_G'],1)} / {fm(GEO['e_min_UT'],1)} mm & $\ge$ 26 mm & AISC J3.5, t.~J3.4M",
        rf"Distancia a borde máxima (G) & {fm(GEO['e_max_G'],1)} mm & $\le\min(12t;\,150)$ = 150 mm & AISC J3.6",
        r"Cateto del filete base--testera & 8 mm & $\ge$ 6 mm (alma 15,9 mm); $\le t-2$ & AISC t.~J2.4, J2.2b",
        r"Punta del bulón al fondo de la base & " + fm(-R['L_ROSCA_LIBRE'], 2) + r" mm & $>0$: el bulón no sobresale; la testera no se agujerea & Decisión interna D-114"],
        '@{}p{4.4cm}p{2.2cm}p{5cm}p{3.4cm}@{}', size='footnotesize'))

    # ================================================================ 8. supuestos
    A(r"\section{Supuestos vigentes y pendientes}\label{sec:sup}")
    A(tabla('ID & Dato & Valor adoptado & Fuente & Estado', [
        r'S-U08 & Análisis del modelo estructural & método de análisis directo de la AISC (0,8\,EA, 0,8\,$\tau_b$EI), sin cargas nocionales & Modelo estructural & a verificar',
        r'S-048 & Corrimiento STEP--RISA & $|x_{RISA}|=|z_{STEP}|-56$~mm & CAD y modelo estructural & a verificar',
        r'S-UT-1 & Filete base UT--testera & 8 mm todo alrededor, común a las bridas BLT, BS y BSR & Propuesta de diseño & a definir',
        r'S-UA5-01 & Reparto entre bridas & cordón, Pratt y cruz de piso por la BLT; columna, cruz vertical y saliente por la BS & Equilibrio de cada barra con su placa & a verificar',
        r'S-UA5-02 & Superficies de contacto G--UT & limpias, sin pintura: clase A, $\mu$ = 0,30 (ISO: simplemente preparadas) & AISC J3.9; ISO t.~12 & a verificar',
        r'S-UA5-04 & Reparto de la tracción & giro alrededor de la fila extrema comprimida; sin acción de palanca (la tracción externa es mucho menor que el pretensado: la unión no se descomprime) & Método & a verificar',
        r'S-UA5-05 & Material del alma de la testera & no menor que F-24 (Fe 360) para el filete & Fabricante & a verificar',
        r'S-UA5-06 & Medidas del nervio G3 & 60 $\times$ 120 $\times$ 12,7 mm, chaflán 10 mm & Decisiones internas D-136 y D-158 & a verificar con el CAD definitivo'],
        '@{}p{1.4cm}p{3cm}p{6.2cm}p{2.6cm}p{1.6cm}@{}', 'Supuestos vigentes.', size='footnotesize'))
    A(r"""\textbf{Pendientes}
\begin{enumerate}[nosep]
\item Actualizar el CAD con el bulón M20$\times$45 (el STEP tiene M20$\times$60).
\item Compra: la caña lisa del bulón no puede pasar de 16,7~mm bajo la cabeza (arandela más placa G). La ISO 7412:1984 (t.~1) da 36~mm de rosca para M20, o sea 9~mm de caña o menos en el M20$\times$45. La tabla empieza en el largo 55: el largo 45 se pide como especial, con esa rosca.
\item Alma de la testera bajo la base (pieza comercial): verificación del Fabricante con las fuerzas de la tabla de demanda.
\item Los filetes de las cartelas sobre la placa G dependen del reparto adoptado en la memoria del nudo NS-8 (interpretaciones I-H1 e I-H4).
\item Revisión independiente (normas de trabajo §15).
\end{enumerate}

\textbf{Referencias.} ANSI/AISC 360-22, \emph{Specification for Structural Steel Buildings}. ISO 5049-1:1994, \emph{Mobile equipment for continuous handling of bulk materials --- Part 1: Rules for the design of steel structures}. IRAM-IAS U 500-503:2012 y U 500-42:2000. Memoria del nudo NS-8 del puente.
""")
    import json
    f = json.loads((AQUI.parents[1] / 'fatiga_uniones.json').read_text())['UA5']['Placa BLT-G a flexión, línea afuera']
    if f['iso']['U'] > 1:
        A(r"""\section{Propuestas}
La placa G verifica por la norma que rige (AISC 360-22). El control de fatiga con la ISO 5049-1 pasa de 1 en la línea de afuera, así que se calcula cuánto espesor haría falta para que también cumpla el control.

""")
        A(paso('Uso con otro espesor de placa', al(r"U(t) &= U(12.7)\left(\frac{12.7}{t}\right)^2"), 'Resistencia de materiales',
               'La tensión de flexión de la placa baja con el cuadrado del espesor. Se mantienen la franja y las fuerzas de los bulones.', fig=G_.espesor(rf_['sig'][lin], 235)))
        F_ = lambda tt: (12.7 / tt)**2; Le = lambda tt: 45 - 4 - tt - 5; ub = lambda tt: rb['dcr'] * Le(12.7) / Le(tt)
        A(tabla('Alternativa & Fatiga AISC & Control ISO & Barrido de la rosca', [f"Placa de {n_} & {fm(f['U'] * F_(tt), 2)} & {fm(f['iso']['U'] * F_(tt), 2)} & {fm(ub(tt), 2)}" for n_, tt in (
            ('12.7 mm (actual)', 12.7), ('15.9 mm (5/8 pulgada)', 15.875), ('19.05 mm (3/4 pulgada)', 19.05))],
            '@{}lccc@{}', 'Alternativas para la placa G, con el mismo bulón M20$\\times$45. Con placa más gruesa quedan menos filetes de rosca dentro de la base y sube el uso al barrido.'))
        A(r"""\textbf{Recomendación.} Mantener la placa de 12.7~mm. AISC 360-22 rige la fatiga (Decisión interna D-122) y la ISO va solo como control. Si se rehacen las bridas por otro motivo, la placa de 15.9~mm cumple también el control; un espesor mayor pide otro largo de bulón y volver a verificar la rosca.
""")
    for s in t:
        d.add(s)
    sal = AQUI / 'salida'
    rc, err = d.compilar(sal, 'memoria-UA5-brida-BLT')
    print('rc', rc, err[:5])


if __name__ == '__main__':
    main()
