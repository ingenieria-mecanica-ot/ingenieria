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
from doc import Doc, fm, pc, al, paso, chequeo, estado, tabla

R = json.loads((AQUI / 'resultados.json').read_text())
E, FT, GEO = R['est'], R['fat'], R['geo']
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


def kNm(x, d=2):
    return fm(x / 1e6, d) + r'\kNm'


def d2(r, k):
    return fm(E[k]['sin40']['dcr'], 2)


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
% cordón 120x120 en corte
\draw[perfil corte,even odd rule] (90,65) rectangle (210,185) (96.35,71.35) rectangle (203.65,178.65);
""" + h + r"""
\sgcentro{150,125}{70}
% cotas desde bordes de la placa G
\draw[ext] (0,0) -- (0,-34); \draw[ext] (300,0) -- (300,-34);
\draw[cota] (0,-30) -- node[txtcota]{300} (300,-30);
\draw[ext] (0,325) -- (-54,325); \draw[ext] (0,0) -- (-54,0);
\draw[cota] (-50,0) -- node[txtcota,rotate=90]{325} (-50,325);
\draw[ext] (55,65) -- (55,-14); \draw[ext] (103.73,30) -- (103.73,-14);
\draw[cota] (0,-10) -- node[txtcota,below=1pt]{55} (55,-10);
\draw[cota] (55,-10) -- node[txtcota,below=1pt]{48,7} (103.73,-10);
\draw[cota] (103.73,-10) -- node[txtcota,below=1pt]{92,5} (196.27,-10);
\draw[ext] (0,30) -- (-34,30); \draw[ext] (0,65) -- (-20,65); \draw[ext] (0,210) -- (-20,210); \draw[ext] (0,245) -- (-34,245);
\draw[cota] (-30,0) -- node[txtcota]{30} (-30,30);
\draw[cota] (-16,0) -- node[txtcota]{65} (-16,65);
\draw[cota] (-16,65) -- node[txtcota]{145} (-16,210);
\draw[cota] (-30,210) -- node[txtcota]{35} (-30,245);
\draw[cota] (-30,245) -- node[txtcota]{80} (-30,325);
\draw[ext] (25,-2) -- (25,-54); \draw[ext] (275,-2) -- (275,-54);
\draw[cota] (25,-50) -- node[txtcota]{250 (base UT)} (275,-50);
\draw[cota] (0,-50) -- node[txtcota,below=1pt]{25} (25,-50);
\node[rotulo,anchor=south] at (345,133) {G1};
\node[rotulo,anchor=west] at (160,400) {G2};
\node[rotulo] at (150,40) {G};
\node[rotulo,fill=white,inner sep=1pt] at (150,100) {cordón};
\end{tikzpicture}"""


def esquema_corte():
    """Corte vertical por el eje de la brida, visto de costado. x: desde la cara de la testera hacia el puente;
    y: desde el borde inferior de G. Escala 0,3 mm/mm."""
    return r"""
\begin{tikzpicture}[x=0.3mm,y=0.3mm,font=\footnotesize]
% alma de la testera (comercial) en corte, con el agujero sin rosca frente al bulón
\fill[pattern={Lines[angle=45,distance=3.2pt,line width=0.35pt]},pattern color=black!50] (-15.9,-40) rectangle (0,450);
\fill[white] (-15.9,234) rectangle (0,256);
\draw[sg/visible] (0,-40) -- (0,450); \draw[sg/fina] (-15.9,-40) -- (-15.9,450);
\node[rotulo,rotate=90] at (-30,120) {alma de la testera};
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
\draw[bulon] (-11.45,235) rectangle (44.45,255);
\draw[eje gris] (-25,245) -- (75,245);
\draw[eje gris] (-25,125) -- (245,125);
% cotas desde las caras de las piezas
\draw[ext] (0,-12) -- (0,-34); \draw[ext] (31.75,-2) -- (31.75,-34); \draw[ext] (44.45,-2) -- (44.45,-34);
\draw[cota] (0,-30) -- node[txtcota,below=2pt]{31,75} (31.75,-30);
\draw[cota1] (70,-20) -- (44.45,-20); \draw[cota1] (6,-20) -- (31.75,-20); \node[txtcota] at (88,-20) {12,7};
\draw[ext] (-11.45,233) -- (-11.45,208);
\draw[cota] (-11.45,212) -- (0,212); \node[txtcota,anchor=east] at (-18,205) {11,45};
\draw[ext] (44.45,435) -- (44.45,455); \draw[ext] (176.04,362) -- (176.04,455);
\draw[cota] (44.45,450) -- node[txtcota]{131,6} (176.04,450);
% símbolo ISO 2553: filete z 8, lado de la flecha, todo alrededor
\draw[sg/fina,-{Stealth[length=4pt]}] (-45,380) -- (1,284);
\draw[sg/fina] (-45,380) -- (-125,380);
\draw[sg/fina] (-45,380) circle (4);
\draw[sg/fina] (-85,380) -- (-85,370) -- (-75,380);
\node[anchor=east,inner sep=1pt] at (-88,371) {z8};
\node[rotulo] at (16,140) {UT}; \node[rotulo] at (38,30) {G}; \node[rotulo] at (110,300) {G2};
\node[rotulo] at (150,125) {cordón};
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
    d = Doc('Brida lateral BLT a la testera: resistencia y fatiga', 'Puente recuperador Scrapper (Nómade) · unión UA-5',
            'Unión UA-5: brida lateral BLT', rev='0', fecha='15 de diciembre de 2026')
    d.pre = d.pre.replace(r'\begin{document}', '') + '\n\\usepackage{shigley-tikz}\n\\usepackage{needspace}\n'

    # --- filas del resumen
    filas = [
        ('Placa G: flexión en la línea de la cara del cordón', 'flex_G', 'AISC F11'),
        ('Bulón: tracción', 'traccion', 'AISC J3.7'),
        ('Bulón: tracción con corte', 'interaccion', 'AISC J3.8'),
        ('Bulón: corte', 'corte', 'AISC J3.7'),
        ('Deslizamiento G--UT', 'desliz', 'AISC J3.9, J3.10'),
        ('Placa G: aplastamiento y desgarro', 'aplast_G', 'AISC J3.11'),
        ('Placa G: corte de la sección bruta', 'corte_G', 'AISC J4.2'),
        ('Base UT: flexión junto al filete', 'flex_UT', 'AISC F11'),
        ('Base UT: barrido de la rosca', 'barrido', 'AISC J4.2'),
        ('Filete base UT--testera (z 8)', 'fil_UT', 'AISC J2.4'),
    ]
    if K.CARTELAS:
        filas += [('Filete cartela G2--placa G (z 6)', 'fil_G2', 'AISC J2.4'),
                  ('Filete cartela G1--placa G (z 6)', 'fil_G1', 'AISC J2.4')]
    filas_iso = [('ISO: deslizamiento (control)', 'iso_desliz', 'ISO §6.3.1'),
                 ('ISO: tracción adicional del bulón (control)', 'iso_trac', 'ISO §6.3.2')]
    fats = [('fat_UT', 'Filete base UT--testera'), ] + ([('fat_G2', 'Filete G2--G'), ('fat_G1', 'Filete G1--G')] if K.CARTELAS else [])
    fat_rows = []
    for k, nom in fats:
        for c, cn in (('sig', r'$\sigma_\perp$ (451, K4; t.21)'), ('tau', r'$\tau$ (t.24)')):
            fat_rows.append((f'Fatiga: {nom}, {cn}', FT[k][f'todas|{c}']['dcr'], FT[k][f'sin40|{c}']['dcr']))
    todos = [(t, E[k]['todas']['dcr']) for t, k, _ in filas + filas_iso] + [(t, u) for t, u, _ in fat_rows]
    gmax = max(todos, key=lambda x: x[1])[0]
    port = [(f'{t} ({c})', E[k]['todas']['dcr'], t == gmax) for t, k, c in filas[:6]]
    port += [(t, u, t == gmax) for t, u, _ in fat_rows[:2]]
    SUP = ('S-U08 (análisis directo), S-048 (corrimiento STEP--RISA), S-PN2 (una posición con 40~kN), S-UA5-01 (reparto por barra), '
           'S-UA5-02 (superficies de contacto), S-UA5-03 (bulón roscado y agujeros de la testera), S-UA5-04 (sin palanca), '
           'S-UA5-05 (material de la testera).')
    d.portada(port, 'AISC 360-22 (rige); ISO 5049-1:1994 (control y fatiga)',
              r'RISA-3D V19\_Roz (estática) y V19\_V2 (fatiga), contrapeso 35~kN',
              'STEP del 7 dic 2026 (10.03 Scrapper)', 'memorias/puente/uniones/UA5-brida-BLT/calc.py', SUP)

    t = []
    A = t.append
    # ================================================================ 1. objeto
    A(r"""\section{Objeto, alcance y revisiones}
Se verifica a resistencia estática y a fatiga la brida lateral BLT: unión abulonada que fija cada extremo inferior del puente recuperador a la cara de su testera comercial. Hay cuatro bridas iguales, una en cada esquina inferior del puente (nudos N373, N19, N383 y N17 del modelo estructural, $x=\pm10\,313$, $y=250$).
\begin{itemize}[nosep]
\item \textbf{Piezas:} placa del puente BLT-G (½″, F-24), con las cartelas BLT-G-G1 (cruz de piso) y BLT-G-G2 (diagonal Pratt); base BLT-UT (1¼″, F-36) roscada M20 y soldada a la cara de la testera; ocho bulones M20 10.9 pretensados.
\item \textbf{Modos de falla:} bulones (tracción, corte, interacción y deslizamiento), placa G (aplastamiento, desgarro, corte y flexión), base UT (flexión y barrido de la rosca), filete base--testera y, si corresponde, filetes cartela--placa; fatiga de los filetes. Separaciones y distancias a borde.
\item \textbf{Fuera del alcance:} filetes barra--chapa, cartela--cordón y cordón--placa G, y los modos de las barras en la unión (memoria del nudo NS-8, NS-8); el alma de la testera (pieza comercial, Fabricante).
\end{itemize}
""")
    A(r"\begin{figure}[H]\centering" + esquema_frente() +
      r"\caption{Brida BLT vista desde el puente: placa G, base UT detrás (oculta), cordón y cartelas en corte. Cotas en mm, del STEP, desde los bordes de G.}\label{fig:esq}\end{figure}")
    A(r"\begin{figure}[H]\centering" + esquema_corte() +
      r"\caption{Corte por el plano vertical de la fila superior de bulones ($u=46{,}27$~mm del eje): alma de la testera, base UT, placa G, bulón M20$\times$60 y paredes del cordón en corte; la cartela G2 queda detrás, en vista. Cotas en mm, del STEP.}\label{fig:corte}\end{figure}")
    A(tabla('Rev. & Fecha & Alcance', ['0 & 15 dic 2026 & Emisión.'], '@{}llp{10cm}@{}', 'Control de revisiones.'))

    # ================================================================ 2. normas
    A(r"\section{Normas y criterios}")
    A(tabla('Norma & Cláusulas & Uso', [
        r'ANSI/AISC 360-22 & J2.2b, J2.4 (t.~J2.4, J2-4), J3.1, J3.3--J3.11 (t.~J3.1M--J3.4M), J4.2, F11 & Rige: resistencias (LRFD)',
        r'ISO 5049-1:1994 & §6.3.1, §6.3.2, t.~12--16; §7.2.1, §7.3, t.~18 (451), t.~21, t.~24 & Control estático lado a lado; fatiga (rige)',
        r'IRAM-IAS U 500-42 / U 500-503:2012 & t.~1 / t.~1 & Placa F-24 (Decisión interna D-94); base F-36, $16<e\le40$'],
        '@{}p{3.6cm}p{6cm}p{5.6cm}@{}', 'Normas aplicadas.'))
    A(r"""\textbf{Factores del proyecto} (Decisiones internas D-65, D-66 y D-97): los esfuerzos del modelo ya traen el factor $\nu$ de la ISO (caso I 1,5; II 1,33; III 1,2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$; se informa también el uso sin $\phi$. ISO: esfuerzo $\times\nu$ contra la resistencia sin dividir (o esfuerzo sin $\nu$ contra el valor admisible de la tabla). Factor de seguridad global limpio $n = R_n/(\text{esfuerzo sin }\nu)$. Cada chequeo usa una sola combinación.

\textbf{Interpretaciones} (a confirmar por Decisión interna):
\begin{enumerate}[nosep,label=I-UA5-0\arabic*:,leftmargin=5.2em]
\item Bulón ISO 10.9 en la AISC: fila «threaded parts» de la t.~J3.2 con $F_u=1000$~MPa (ISO 5049-1 t.~16, nota). La rosca cae en el plano de corte G--UT.
\item Deslizamiento AISC (J3-4) con $D_u T_b$ igual a la precarga del proyecto, 155~kN (ISO t.~14), en lugar de $1{,}13\times179$~kN de la t.~J3.1M: lado seguro. ISO §6.3.2 tal cual: $T_a=(F-N_a)\mu n/\nu_T$.
\item Barrido de la rosca de la base: rotura por corte (AISC J4.2, J4-4) en el cilindro de diámetro $d$, con el ancho de filete del perfil básico M20$\times$2,5. Se exige además que el barrido nominal supere la rotura del bulón ($A_s R_{m,\text{máx}}$).
\item Largo apretado de la ISO §6.3.2: arandela más placa G (la rosca está en la base).
\item Flexión de placas: franja en voladizo entre la línea de apoyo (cara del cordón, o filete de borde en la base) y los bulones exteriores, con ancho eficaz $B+2b$ en G y $4e$ por bulón en UT; donde una cartela cruza la línea se toma la sección T placa--cartela con $M=\phi F_y S$.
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
        r'Bulones & M20 10.9 ISO 7412 $\times$ 60, arandela ISO 7416 (4,1 mm) & $A_b$ 314,2; $A_s$ 245 mm² & CAD; ISO 5049-1 t.~14',
        r' & $R_m$ / $R_{p0,2}$ & 1000--1200 / 900 MPa & ISO 5049-1 t.~16 (nota)',
        r' & precarga $F$ & 155 kN ($\sigma_F=0{,}7R_{p0,2}$) & ISO 5049-1 t.~14; Decisión interna (9 dic)',
        r'Patrón & $(u,v)$ desde el centro & $(\pm95;\pm72{,}5)$, $(\pm46{,}27;\pm107{,}5)$ mm & CAD (STEP)',
        r' & centro del grupo & 12,5 mm sobre el eje del cordón & CAD (STEP)',
        r'Cartelas & G1, G2 & 12,7 mm; borde sobre G: 80 mm (G1), 130 mm (G2) & CAD (STEP)',
        r'Filetes & base--testera / cartelas & $z$ 8 todo alrededor (tramos rectos) / $z$ 6 a ambos lados & Adoptado / D-94',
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
        r'$\mu$, $D_u T_b$, $k_{sc}$ & coeficiente de rozamiento, precarga, reducción por tracción & --, kN, -- & AISC J3.9, J3.10',
        r'$F$, $N_a$, $T_a$, $\nu_T$, $\phi_{el}$ & precarga, tracción y corte admisibles ISO, seguridad al deslizamiento, coef. de alargamiento & kN, -- & ISO §6.3',
        r'$l_c$ & distancia libre en la dirección de la fuerza & mm & AISC J3.11',
        r'$b$, $b_{ef}$, $Z$, $S$ & brazo, ancho eficaz, módulos plástico y elástico & mm, mm³ & I-UA5-05',
        r'$L_e$, $A_{sn}$, $D_2$, $P$ & engrane, área de barrido, diámetro de flancos, paso & mm, mm² & I-UA5-03',
        r'$q$, $a$, $h$ & fuerza por unidad de largo, garganta y cateto del filete & N/mm, mm & método elástico',
        r'$\sigma_\perp$, $\tau$, $\kappa$, $\sigma_D$, $\tau_D$ & tensiones de fatiga, relación mín/máx, resistencias de fatiga & MPa, -- & ISO §7',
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
        rows.append(f"{f(tt)} & {c} & LC {r['lc']} ({r['caso']}) & {fm(r['dcr'], 2)} & {fm(E[k]['sin40']['dcr'], 2)} & {estado(r['dcr'])}")
    for tt, u, u2 in fat_rows:
        f = (lambda s: r'\textbf{' + s + '}') if tt == gmax else (lambda s: s)
        rows.append(f"{f(tt)} & ISO §7.3 & clase C & {fm(u, 2)} & {fm(u2, 2)} & {estado(u)}")
    rows.append(r'Fatiga de los bulones & ISO §7.3 & -- & -- & -- & no requiere')
    rows.append(rf"Separación mínima / borde mínimo (G y UT) / borde máximo & J3.3, J3.4, J3.5 & -- & {fm(GEOD,2)} & -- & {estado(GEOD)}")
    A(tabla(r'Verificación & Cláusula & Gobierna & DCR & DCR$_{35}$ & Estado', rows, '@{}p{6.2cm}p{2.3cm}p{2.3cm}ccc@{}',
            r'Resumen (las cuatro bridas juntas, la peor). DCR$_{35}$: sin la posición corrida con 40~kN (Supuesto S-PN2). La fila que gobierna, en negrita.', size='footnotesize'))
    A(r"\noindent La combinación completa de cada fila (posición del carro y nudo) está en la cabecera de su banda.")

    # ================================================================ 5. demanda
    t_rec = E['traccion']['todas']
    fp = t_rec['fp']
    F, M = np.array(t_rec['F']), np.array(t_rec['M'])
    A(r"""\section{Demanda}
\textbf{Origen.} Corridas RISA-3D V19\_Roz (combinaciones 8--68 y 97--132) para la estática y V19\_V2 (8--17, divididas por 1,5) para la fatiga, siete posiciones del carro, contrapeso 35~kN (Decisión interna D-67, D-70). Esfuerzos de extremo de barra tal cual (Decisión interna D-46).

\textbf{Barras que pasan por la BLT} (Supuesto S-UA5-01): cordón inferior 120$\times$120 (a tope sobre G), diagonal Pratt 80$\times$80 (por G2) y cruz de piso 50$\times$50 (por G1). La columna, la cruz vertical y la saliente pasan por la brida superior BS. En la Pratt y la cruz se toman $N$ y $V$ de extremo, con momentos nulos (Decisión interna D-107).
""")
    A(paso('Fuerza y momento en el centro del grupo',
           al(r"\mathbf{F} &= \textstyle\sum_{b}\mathbf{F}_b,\qquad \mathbf{M}_C = \textstyle\sum_{b}\mathbf{M}_b + (\mathbf{r}_{nudo}-\mathbf{r}_C)\times\mathbf{F}",
              rf"\mathbf{{F}} &= ({fm(F[0]/1e3,1)};\ {fm(F[1]/1e3,1)};\ {fm(F[2]/1e3,1)})\kN \quad (X, Y, Z\text{{ de RISA}})",
              rf"N &= \mathbf{{F}}\cdot\mathbf{{n}} = \boxed{{{kN(fp['N'])}}},\quad V_u = {kN(fp['Vt'][0])},\quad V_v = {kN(fp['Vt'][1])}",
              rf"M_n &= {kNm(fp['Mloc'][0])},\quad M_u = \boxed{{{kNm(fp['Mloc'][1])}}},\quad M_v = {kNm(fp['Mloc'][2])}"),
           'Equilibrio de la unión; modelo estructural, ' + comb(t_rec),
           'Suma de las acciones de las tres barras sobre el nudo y traslado al centro del grupo (172,75 mm hacia el puente).'))
    A(r"""Las fuerzas de cada bulón salen así (Supuesto S-UA5-04):
\begin{itemize}[nosep]
\item \textbf{Tracción:} $N$ repartida en los ocho bulones más el giro de la placa alrededor de la fila extrema comprimida, para $M_u$ y $M_v$ por separado.
\item \textbf{Corte:} $V_u$, $V_v$ repartidos en partes iguales más la torsión $M_n$ con el método elástico alrededor del centro del grupo.
\end{itemize}
""")

    # ================================================================ 6. verificaciones
    A(r"\section{Verificaciones de resistencia}")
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
           fig=pictograma_pernos(T, Vb, i)))
    A(paso('Resistencia a tracción',
           al(r"\phi R_n &= \phi\,F_{nt}\,A_b = 0{,}75\cdot750\cdot314{,}2 = \boxed{" + kN(phiRnt) + "}",
              rf"U &= \frac{{T_i}}{{\phi R_n}} = \boxed{{{fm(t_rec['dcr'],3)}}}\quad(\text{{sin }}\phi:\ {fm(t_rec['dcr']*K.PHI,3)}),\qquad n = \frac{{R_n}}{{T_i/\nu}} = {fm(phiRnt/K.PHI/(T[i]/nu),1)}"),
           'AISC 360-22 J3.7 (J3-1), t.~J3.2; I-UA5-01'))
    # ISO tracción
    ri = E['iso_trac']['todas']
    A(ch('ISO: tracción adicional del bulón', comb(ri), kN(ri['dem'] / ri['nu']) + r' (sin $\nu$)', kN(ri['cap']), ri['dcr']))
    A(paso('Tracción adicional admisible',
           al(rf"l_g &= t_{{arand}} + t^G = 4{{,}}1 + 12{{,}}7 = {fm(R['LG'],1)}\mm,\quad l_g/d = {fm(R['LG']/20,2)}\ \Rightarrow\ \phi_{{el}} = {fm(R['PHI_EL'],3)}",
              r"N_a &= \frac{0{,}12\,R_{p0,2}\,A_s}{\nu_a\,\phi_{el}} = \frac{0{,}12\cdot900\cdot245}{" + fm(ri['nu'], 2) + r"\cdot" + fm(R['PHI_EL'], 3) + r"} = \boxed{" + kN(ri['cap']) + "}",
              rf"U_{{ISO}} &= \frac{{T_i/\nu}}{{N_a}} = \frac{{{fm(ri['dem']/1e3,2)}/{fm(ri['nu'],2)}}}{{{fm(ri['cap']/1e3,1)}}} = \boxed{{{fm(ri['dcr'],3)}}}"),
           'ISO 5049-1 §6.3.2, t.~15; I-UA5-04'))
    # corte
    rc = E['corte']['todas']; phiRnv = K.PHI * K.FNV * K.AB
    A(ch('Bulón: corte', comb(rc), kN(rc['dem']), kN(phiRnv), rc['dcr']))
    Vc = rc['fp']
    A(paso('Corte del bulón más cargado',
           al(r"V_i &= \sqrt{\left(\frac{V_u}{8}-\frac{M_n v_i}{J}\right)^2+\left(\frac{V_v}{8}+\frac{M_n u_i}{J}\right)^2},\qquad J=\textstyle\sum(u^2+v^2) = " + fm(float((pu**2+pv**2).sum()), 0) + r"\,\mathrm{mm^2}",
              rf"V_u &= {kN(Vc['Vt'][0])},\ V_v = {kN(Vc['Vt'][1])},\ M_n = {kNm(Vc['Mloc'][0],3)}\ \Rightarrow\ V_i = \boxed{{{kN(rc['dem'],2)}}}",
              r"\phi R_n &= \phi\,F_{nv}A_b = 0{,}75\cdot450\cdot314{,}2 = " + kN(phiRnv) + rf",\quad U = \boxed{{{fm(rc['dcr'],3)}}}\ (\text{{sin }}\phi:\ {fm(rc['dcr']*K.PHI,3)})"),
           'AISC 360-22 J3.7, t.~J3.2; I-UA5-01'))
    # interacción
    rq = E['interaccion']['todas']
    A(ch('Bulón: tracción con corte', comb(rq), kN(rq['dem']), kN(rq['cap']), rq['dcr']))
    A(paso('Tensión de tracción reducida por el corte',
           al(r"F_{nt}^\prime &= 1{,}3F_{nt} - \frac{F_{nt}}{\phi F_{nv}}f_{rv} \le F_{nt},\qquad f_{rv} = V_i/A_b = " + fm(rq['frv'], 1) + r"\MPa",
              rf"F_{{nt}}^\prime &= 1{{,}}3\cdot750 - \frac{{750}}{{0{{,}}75\cdot450}}\cdot{fm(rq['frv'],1)} = {fm(1.3*750-750/(0.75*450)*rq['frv'],0)}\ \Rightarrow\ {fm(rq['Fnt2'],0)}\MPa",
              rf"\phi R_n &= 0{{,}}75\cdot{fm(rq['Fnt2'],0)}\cdot314{{,}}2 = {kN(rq['cap'])},\qquad U = \frac{{{fm(rq['dem']/1e3,2)}}}{{{fm(rq['cap']/1e3,1)}}} = \boxed{{{fm(rq['dcr'],3)}}}"),
           'AISC 360-22 J3.8 (J3-2, J3-3a)'))
    # deslizamiento
    rs = E['desliz']['todas']
    A(ch('Deslizamiento G--UT', comb(rs), kN(rs['dem']), kN(rs['cap']), rs['dcr']))
    A(paso('Resistencia al deslizamiento del bulón',
           al(r"k_{sc} &= 1 - \frac{T_i}{D_u T_b n_b} = 1 - \frac{" + fm(rs['T'] / 1e3, 2) + r"}{155\cdot1} = " + fm(rs['ksc'], 3),
              r"\phi R_n &= \phi\,\mu\,D_uT_b\,h_f\,n_s\,k_{sc} = 1{,}0\cdot0{,}30\cdot155\cdot1\cdot1\cdot" + fm(rs['ksc'], 3) + r" = \boxed{" + kN(rs['cap']) + "}",
              rf"U &= \frac{{V_i}}{{\phi R_n}} = \frac{{{fm(rs['dem']/1e3,2)}}}{{{fm(rs['cap']/1e3,1)}}} = \boxed{{{fm(rs['dcr'],3)}}}"),
           'AISC 360-22 J3.9 (J3-4), J3.10 (J3-5a); I-UA5-02; Supuesto S-UA5-02',
           'La unión se diseña de deslizamiento crítico: carga dinámica con inversión (AISC J3.1; ISO §6.3).'))
    rsi = E['iso_desliz']['todas']; c = rsi['caso']
    Na_c = R['Na'][c]
    A(ch('ISO: deslizamiento', comb(rsi), kN(rsi['dem'] / rsi['nu']) + r' (sin $\nu$)', kN(rsi['cap']), rsi['dcr']))
    A(paso('Fuerza transmisible por rozamiento',
           al(r"T_a &= \frac{(F-N_a)\,\mu\,n}{\nu_T} = \frac{(155-" + fm(Na_c / 1e3, 1) + r")\cdot0{,}30\cdot1}{" + fm(K.NU_T[c], 2) + r"} = \boxed{" + kN(rsi['cap']) + "}",
              rf"U_{{ISO}} &= \frac{{V_i/\nu}}{{T_a}} = \frac{{{fm(rsi['dem']/1e3,2)}/{fm(rsi['nu'],2)}}}{{{fm(rsi['cap']/1e3,1)}}} = \boxed{{{fm(rsi['dcr'],3)}}}"),
           'ISO 5049-1 §6.3.1, §6.3.2, t.~12, t.~13; I-UA5-02'))
    # aplastamiento
    ra = E['aplast_G']['todas']
    A(ch('Placa G: aplastamiento y desgarro', comb(ra), kN(ra['dem']), kN(ra['cap']), ra['dcr']))
    A(paso('Resistencia del agujero más exigido',
           al(rf"l_c &= {fm(ra['lc'],1)}\mm\quad(\text{{en la dirección de }}V_i)",
              r"R_n &= \min(2{,}4\,d\,t^G F_u^G;\ 1{,}2\,l_c\,t^G F_u^G) = \min(" + kN(ra['Rap']) + r";\ " + kN(ra['Rde']) + ")",
              rf"\phi R_n &= 0{{,}}75\,R_n = \boxed{{{kN(ra['cap'])}}},\qquad U = \frac{{{fm(ra['dem']/1e3,2)}}}{{{fm(ra['cap']/1e3,1)}}} = \boxed{{{fm(ra['dcr'],3)}}}"),
           'AISC 360-22 J3.11 (J3-6a, J3-6c); I-UA5-06',
           'En la base UT la fuerza pasa por la rosca (31,75 mm de F-36); la placa G, más delgada y de menor $F_u$, gobierna.'))
    # corte G
    rg = E['corte_G']['todas']
    A(ch('Placa G: corte de la sección bruta', comb(rg), kN(rg['dem']), kN(rg['cap']), rg['dcr']))
    A(paso('Fluencia por corte',
           al(r"\phi R_n &= 1{,}00\cdot0{,}60\,F_y^G\,A_{gv} = 0{,}60\cdot235\cdot(300\cdot12{,}7) = \boxed{" + kN(rg['cap']) + "}",
              rf"U &= \frac{{\sqrt{{V_u^2+V_v^2}}}}{{\phi R_n}} = \frac{{{fm(rg['dem']/1e3,1)}}}{{{fm(rg['cap']/1e3,1)}}} = \boxed{{{fm(rg['dcr'],3)}}}"),
           'AISC 360-22 J4.2 (J4-3)', 'Fuerza en el plano completa contra el ancho menor de la placa.'))
    # flexión G
    rf_ = E['flex_G']['todas']; lin = rf_['linea']
    tipo = rf_['tipo']
    capeq = (r"\phi M_n &= 0{,}90\,F_y^G\,\frac{b_{ef}\,(t^G)^2}{4} = 0{,}90\cdot235\cdot\frac{" + fm(rf_['beff'], 0) + r"\cdot12{,}7^2}{4} = \boxed{" + kNm(rf_['cap'], 3) + "}") if tipo == 'placa' else \
        (r"\phi M_n &= 0{,}90\,F_y^G\,S_T = \boxed{" + kNm(rf_['cap'], 3) + "}")
    A(ch('Placa G: flexión', comb(rf_), kNm(rf_['dem'], 3), kNm(rf_['cap'], 3), rf_['dcr']))
    A(paso('Momento en la línea de la cara del cordón (' + {'abajo': 'inferior', 'arriba': 'superior', 'adentro': 'interior', 'afuera': 'exterior'}[lin] + ')',
           al(r"M_f &= \textstyle\sum T_i\,b_i,\qquad b_{ef} = \min(B + 2\,b_{\text{máx}};\ L) = \min(120 + 2\cdot" + fm(rf_['bmax'], 0) + r";\ L) = " + fm(rf_['beff'], 0) + r"\mm",
              r"M_f &= \boxed{" + kNm(rf_['dem'], 3) + "}", capeq,
              rf"U &= \frac{{M_f}}{{\phi M_n}} = \boxed{{{fm(rf_['dcr'],3)}}}\quad(\text{{sin }}\phi:\ {fm(rf_['dcr']*0.9,3)}),\qquad n = {fm(NU[rf_['caso']]/(rf_['dcr']*0.9),2)}"),
           'AISC 360-22 F11 (F11-1: $Z=1{,}5\\,S$); I-UA5-05; Supuesto S-UA5-04',
           'Franja de G fuera de la cara del cordón, en voladizo, cargada por los bulones de esa franja; $L$ = lado de la placa.'))
    ru = E['flex_UT']['todas']
    A(ch('Base UT: flexión junto al filete', comb(ru), kNm(ru['dem'], 3), kNm(ru['cap'], 3), ru['dcr']))
    A(paso('Franja entre el filete del borde y la fila vecina',
           al(rf"M_f &= \textstyle\sum T_i\,e = {kNm(ru['dem'],3)},\qquad e = {fm(ru['e'],1)}\mm,\quad b_{{ef}} = 4\,e\,n = {fm(ru['beff'],0)}\mm",
              r"\phi M_n &= 0{,}90\,F_y^{UT}\frac{b_{ef}(t^{UT})^2}{4} = 0{,}90\cdot345\cdot\frac{" + fm(ru['beff'], 0) + r"\cdot31{,}75^2}{4} = " + kNm(ru['cap'], 2) + rf",\qquad U = \boxed{{{fm(ru['dcr'],3)}}}"),
           'AISC 360-22 F11; I-UA5-05'))
    # barrido
    rb = E['barrido']['todas']
    A(ch('Base UT: barrido de la rosca', comb(rb), kN(rb['dem']), kN(rb['cap']), rb['dcr']))
    A(paso('Área de barrido de la rosca interior',
           al(r"D_2 &= d - 0{,}6495\,P = 20 - 0{,}6495\cdot2{,}5 = " + fm(R['D2'], 3) + r"\mm",
              r"L_e &= t^{UT} - P = 31{,}75 - 2{,}5 = " + fm(R['LE_UT'], 2) + r"\mm",
              r"A_{sn} &= \pi\,d\,L_e\,\frac{P/2 + (d-D_2)\tan30^\circ}{P} = \pi\cdot20\cdot" + fm(R['LE_UT'], 2) + r"\cdot\frac{" + fm(R['ANCHO'], 3) + r"}{2{,}5} = \boxed{" + fm(R['Asn'], 0) + r"\,\mathrm{mm^2}}"),
           'Perfil básico de la rosca métrica (designación M20$\\times$2,5); I-UA5-03; Supuesto S-UA5-03',
           'Superficie cilíndrica de diámetro $d$ por donde se cortarían los filetes de la base.'))
    A(paso('Resistencia al barrido',
           al(r"\phi R_n &= 0{,}75\cdot0{,}60\,F_u^{UT}A_{sn} = 0{,}75\cdot0{,}60\cdot490\cdot" + fm(R['Asn'], 0) + r" = \boxed{" + kN(rb['cap']) + "}",
              rf"U &= \frac{{T_i}}{{\phi R_n}} = \frac{{{fm(rb['dem']/1e3,2)}}}{{{fm(rb['cap']/1e3,1)}}} = \boxed{{{fm(rb['dcr'],3)}}},\qquad n = {fm(rb['cap']/0.75/(rb['dem']/NU[rb['caso']]),1)}"),
           'AISC 360-22 J4.2 (J4-4)'))
    A(paso('Jerarquía: el bulón rompe antes que la rosca de la base',
           al(r"A_s R_{m,\text{máx}} &= 245\cdot1200 = " + kN(R['rotura_bulon']) + r",\qquad 0{,}60\,F_u^{UT}A_{sn} = " + kN(R['barrido_nominal']),
              r"\frac{A_sR_{m,\text{máx}}}{0{,}60F_u^{UT}A_{sn}} &= \boxed{" + fm(R['rotura_bulon'] / R['barrido_nominal'], 2) + r"} < 1,\qquad L_{e,\text{mín}} = \frac{A_sR_{m,\text{máx}}}{0{,}60F_u^{UT}\pi d\,(\ldots)/P} = " + fm(R['Le_min'], 1) + r"\mm"),
           'ISO 5049-1 t.~16 (nota); criterio del subproyecto: la rosca no se barre',
           'Ni con el apriete máximo ni con la rotura del bulón se barre la rosca de la base; la testera no trabaja como tuerca.'))
    # filetes
    fil = [('fil_UT', 'Filete base UT--testera', 8, 'grupo perimetral de la base (tramos rectos, 796 mm)')]
    if K.CARTELAS:
        fil += [('fil_G2', 'Filete cartela G2--placa G', 6, 'dos filetes de 130 mm'), ('fil_G1', 'Filete cartela G1--placa G', 6, 'dos filetes de 80 mm')]
    for k, tt, h, desc in fil:
        r = E[k]['todas']
        A(ch(tt, comb(r), fm(r['dem'], 0) + r'\,N/mm', fm(r['cap'], 0) + r'\,N/mm', r['dcr']))
        A(paso('Fuerza por unidad de largo (método elástico)',
               al(r"\mathbf{q}(\mathbf{r}) &= \frac{\mathbf{F}}{L} + \mathbf{J}^{-1}\mathbf{M}_c\times\mathbf{r},\qquad L = " + fm(r['L'], 0) + r"\mm",
                  r"q_{\text{máx}} &= \boxed{" + fm(r['dem'], 0) + r"\,\mathrm{N/mm}}"),
               'Método elástico del grupo de filetes; ' + desc))
        A(paso('Resistencia del filete',
               al(rf"a &= 0{{,}}707\,h = 0{{,}}707\cdot{h} = {fm(r['a'],2)}\mm",
                  r"\phi R_n &= 0{,}75\cdot0{,}60\,F_{EXX}\,a = 0{,}75\cdot0{,}60\cdot480\cdot" + fm(r['a'], 2) + r" = \boxed{" + fm(r['cap'], 0) + r"\,\mathrm{N/mm}}",
                  rf"U &= \frac{{q}}{{\phi R_n}} = \boxed{{{fm(r['dcr'],3)}}}\quad(\text{{sin }}\phi:\ {fm(r['dcr']*0.75,3)})",
                  rf"\text{{ISO: }}\tau_w &= q/a = {fm(r['tw'],1)}\MPa,\ \tau_{{w,adm}}\nu = {fm(r['iso'],1)}\MPa,\ U_{{ISO}} = {fm(r['Uiso'],3)},\ n = {fm(NU[r['caso']]/r['Uiso'],2)}"),
               'AISC 360-22 J2.4 (J2-4, $k_{ds}=1$); ISO 5049-1 t.~10 (control)'))
    if not K.CARTELAS:
        A(r"\noindent\textbf{Filetes de las cartelas contra la placa G.} Se verifican en la memoria del nudo NS-8, Rev.~0, con las fuerzas de interfaz de su método (cordón como interfaz rígida): G2--G DCR 0,53 estático y 0,73 a fatiga; G1--G 0,23 y 0,39; borde de G2 sobre G 0,07. Esos valores dependen de la interfaz rígida adoptada allí (interpretación I-H1 de esa memoria): con la placa G como interfaz rígida, el filete G2--G pasa a 1,32 estático y 2,40 a fatiga.")
    A(r"""\tema{Geometría de los bulones}
""" + tabla('Requisito & Valor & Límite & Origen', [
        rf"Separación mínima entre centros & {fm(GEO['s_min'],1)} mm & $\ge 3d$ = 60 mm (preferida; mín. $2\tfrac23 d$) & AISC J3.3",
        rf"Distancia a borde mínima (G / UT) & {fm(GEO['e_min_G'],1)} / {fm(GEO['e_min_UT'],1)} mm & $\ge$ 26 mm & AISC J3.4, t.~J3.4M",
        rf"Distancia a borde máxima (G) & {fm(GEO['e_max_G'],1)} mm & $\le\min(12t;\,150)$ = 150 mm & AISC J3.5",
        r"Cateto del filete base--testera & 8 mm & $\ge$ 6 mm (alma 15,9 mm); $\le t-2$ & AISC t.~J2.4, J2.2b",
        r"Largo del bulón detrás de la base & " + fm(R['L_ROSCA_LIBRE'], 2) + r" mm & entra en el agujero sin rosca de la testera & Decisión interna D-21; Supuesto S-UA5-03"],
        '@{}p{4.4cm}p{2.2cm}p{5cm}p{3.4cm}@{}', size='footnotesize'))

    # ================================================================ 7. fatiga
    A(r"""\section{Verificación a fatiga}
\textbf{Clase.} Con $N=2{,}19\cdot10^6$ ciclos en la vida (4,88$\cdot10^5$ pasadas y 1,70$\cdot10^6$ arranques del puente) la clase es C (ISO 5049-1 §7.2.1; base común del puente). Cargas: V19\_V2, combinaciones 8--17 (caso I) divididas por 1,5; en cada punto del filete se toma, dentro de cada combinación, el máximo y el valor extremo opuesto de las 7 posiciones del carro (batch; rige la combinación de mayor DCR), $\kappa=\sigma_{mín}/\sigma_{máx}$.

\textbf{Bulones.} Los bulones pretensados según §6.3 no requieren verificación a fatiga (ISO 5049-1 §7.3). Se cumple §6.3 con la precarga controlada de 155~kN y las verificaciones de deslizamiento y tracción adicional de la sección anterior.

\textbf{Filetes.} Las componentes salen del mismo método elástico que la estática: $\sigma_\perp=q_\perp/a$ (normal a la cara unida) va a la t.~21 con el caso 451 K4 (filete doble entre chapas que se cruzan), y $\tau=q_\parallel/a$ a la t.~24 (Decisión interna D-105). Techo $\sigma_D\le F_y/\nu_I$ (D-101).
""")
    for k, nom in fats:
        for cc, cn, ref in (('sig', r'\sigma_\perp', 'ISO 5049-1 t.~18 (451, K4), t.~21, clase C'), ('tau', r'\tau', 'ISO 5049-1 t.~24, clase C')):
            r = FT[k][f'todas|{cc}']
            A(ch(f'{nom}: ${cn}$', comb_f(r), fm(abs(r['smax']), 1) + r'\MPa', fm(r['sD'], 1) + r'\MPa', r['dcr']))
            A(paso('Ciclo y resistencia de fatiga',
                   al(rf"{{{cn}}}_{{\text{{máx}}}} &= {fm(r['smax'],1)}\MPa,\quad {{{cn}}}_{{\text{{otro}}}} = {fm(r['sotro'],1)}\MPa,\quad \kappa = {fm(r['kappa'],2)}",
                      rf"{{{cn}}}_D &= \boxed{{{fm(r['sD'],1)}\MPa}},\qquad U = \frac{{|{{{cn}}}_{{\text{{máx}}}}|}}{{{{{cn}}}_D}} = \boxed{{{fm(r['dcr'],3)}}}\quad(\text{{sin la posición con 40 kN: }}{fm(FT[k]['sin40|'+cc]['dcr'],3)})"),
                   ref, f'Filete de {r["h"]:.0f} mm, garganta {fm(0.707*r["h"],2)} mm.'))

    # ================================================================ 8. supuestos
    A(r"\section{Supuestos vigentes y pendientes}\label{sec:sup}")
    A(tabla('ID & Dato & Valor adoptado & Fuente & Estado', [
        r'S-U08 & Análisis del modelo estructural & método de análisis directo de la AISC (0,8\,EA, 0,8\,$\tau_b$EI), sin cargas nocionales & Modelo estructural & a verificar',
        r'S-048 & Corrimiento STEP--RISA & $|x_{RISA}|=|z_{STEP}|-56$~mm & CAD y modelo estructural & a verificar',
        r'S-PN2 & Posición «Rueda izq.--centro der.» & corrida con 40~kN; se informa DCR sin ella & Tercero & a definir',
        r'S-UA5-01 & Reparto entre bridas & cordón, Pratt y cruz de piso por la BLT; columna, cruz vertical y saliente por la BS & Equilibrio de cada barra con su placa & a verificar',
        r'S-UA5-02 & Superficies de contacto G--UT & limpias, sin pintura: clase A, $\mu$ = 0,30 (ISO: simplemente preparadas) & AISC J3.9; ISO t.~12 & a verificar',
        r'S-UA5-03 & Bulón y agujeros de la testera & bulón roscado en todo el largo bajo G; engrane $t^{UT}-P$; la punta (11,45 mm) entra en agujeros Ø22 sin rosca del alma, que el STEP no muestra & Decisión interna D-21; CAD & a verificar',
        r'S-UA5-04 & Reparto de la tracción & giro alrededor de la fila extrema comprimida; sin acción de palanca ($k_{sc}\ge0{,}89$: la unión no se descomprime) & Método & a verificar',
        r'S-UA5-05 & Material del alma de la testera & no menor que F-24 (Fe 360) para el filete y la fatiga & Fabricante & a verificar'],
        '@{}p{1.4cm}p{3cm}p{6.2cm}p{2.6cm}p{1.6cm}@{}', 'Supuestos vigentes.', size='footnotesize'))
    A(r"""\textbf{Pendientes}
\begin{enumerate}[nosep]
\item Confirmar en el CAD los ocho agujeros Ø22 sin rosca en el alma de la testera (S-UA5-03) o un bulón más corto que no la alcance; con el M20$\times$60 actual el STEP muestra interferencia.
\item Comprar el bulón con rosca hasta 16,8~mm bajo la cabeza como máximo (S-UA5-03): con caña lisa más larga no entra en la base.
\item Alma de la testera bajo la base (pieza comercial): verificación del Fabricante con las fuerzas de la tabla de demanda.
\item Dependencia con la memoria del nudo NS-8: si su interfaz rígida (I-H1) pasa a la placa G, el filete G2--G no verifica (1,32 estático; 2,40 a fatiga).
\item Revisión independiente (normas de trabajo §15).
\end{enumerate}

\textbf{Referencias.} ANSI/AISC 360-22, \emph{Specification for Structural Steel Buildings}. ISO 5049-1:1994, \emph{Mobile equipment for continuous handling of bulk materials --- Part 1: Rules for the design of steel structures}. IRAM-IAS U 500-503:2012 y U 500-42:2000. Memoria del nudo NS-8 del puente.
""")
    for s in t:
        d.add(s)
    sal = AQUI / 'salida'
    rc, err = d.compilar(sal, 'memoria-UA5-brida-BLT')
    print('rc', rc, err[:5])


if __name__ == '__main__':
    main()
