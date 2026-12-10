"""Memoria 03 — Unión cinta–puente, Rev. 4 (10 dic 2026): RISA V19_V2 (35 kN, D-67) y chapas del tubo 120×120×6,35.
Uso: python3 build.py  (corre calc.py -> checks_v2.json y arma la memoria con plantillas/plantilla_memoria.tex).
Fórmulas: calc.py (heredadas de rev-3/calc.py, más las de la L). Esto solo arma el documento."""
import json, re, sys, shutil, subprocess
from pathlib import Path
_H = Path(__file__).resolve().parent
sys.path.insert(0, str(_H.parent.parent / '_cargas-v19'))
import memlib
memlib.PLANT = _H.parents[5] / 'plantillas'
from memlib import fm, pct, estado, fila, build

subprocess.run([sys.executable, 'calc.py'], check=True, capture_output=True, cwd=_H)
D = json.load(open(_H / 'checks_v2.json', encoding='utf-8'))
C = [c for c in D['checks'] if c['U'] > 0]
K = {c['id']: c for c in D['checks']}
U = lambda k: K[k]['U']
Fv, Ft = D['Fv'], D['Ft']

# ---------------------------------------------------------------- texto de calc.py -> LaTeX (pdflatex)
def tx(s, dec=False):
    s = s or ''
    for a, b in (('&', r'\&'), ('%', r'\%'), ('#', r'\#')):
        s = s.replace(a, b)
    s = re.sub(r'([\w\-]+)\.(json|py)\b', lambda m: r'\texttt{' + m.group(1).replace('_', r'\_') + '.' + m.group(2) + '}', s)
    s = re.sub(r'([A-Za-zσταβκνφ]+)_([A-Za-z0-9]+(?:,[a-z]+)?)', lambda m: r'\ensuremath{' + m.group(1) + '_{' + m.group(2) + '}}', s)
    if dec:
        s = re.sub(r'(\d)\.(\d)', r'\1{,}\2', s)
    return s
UNI = r"""\usepackage{newunicodechar}
\newunicodechar{σ}{\ensuremath{\sigma}}\newunicodechar{τ}{\ensuremath{\tau}}\newunicodechar{κ}{\ensuremath{\kappa}}
\newunicodechar{ν}{\ensuremath{\nu}}\newunicodechar{φ}{\ensuremath{\phi}}\newunicodechar{√}{\ensuremath{\surd}}
\newunicodechar{≤}{\ensuremath{\le}}\newunicodechar{≥}{\ensuremath{\ge}}\newunicodechar{²}{\ensuremath{^2}}
\newunicodechar{³}{\ensuremath{^3}}\newunicodechar{⁴}{\ensuremath{^4}}\newunicodechar{÷}{\ensuremath{\div}}
\newunicodechar{−}{\ensuremath{-}}\newunicodechar{·}{\ensuremath{\cdot}}\newunicodechar{×}{\ensuremath{\times}}
\newunicodechar{→}{\ensuremath{\to}}
\renewcommand{\Autor}{Borrador (Claude); revisa F.~Allegri}
\tikzset{pz/.style={draw=acero,fill=acero!18,line width=0.5pt},pn/.style={draw=nueva!80!black,fill=nueva!35,line width=0.5pt},
 upn/.style={draw=black!60,fill=black!6,line width=0.4pt,dashed},ct/.style={<->,>=stealth,line width=0.3pt}}"""

# ---------------------------------------------------------------- qué va en cada apoyo (propuesta)
desl = lambda i: i[:-1].endswith('b') or i[:-2].endswith('b') or i in ('S2', 'S4b', 'S10b', 'S13', 'S13b', 'S14', 'F2', 'F12b')
fijo_A = [i for i in K if i.endswith('A') and not desl(i)]
desl_L1 = [i for i in K if (i.endswith('bB') and i.startswith('S9')) or i in ('S10bL', 'S11bL1', 'F6bL1', 'F12bL')]
comunes = [i for i in K if K[i]['opc'] is None and i not in ('S10b', 'F12b')]   # filete de 4 lados (HOY); con la L rigen S10bL y F12bL
REC = [K[i] for i in comunes + fijo_A + desl_L1 if K[i]['U'] > 0]
est_ = [c for c in REC if c['tipo'] != 'fatiga']; fat_ = [c for c in REC if c['tipo'] == 'fatiga']
Us, Uf = max(c['U'] for c in est_), max(c['U'] for c in fat_)
cs, cf = max(est_, key=lambda c: c['U']), max(fat_, key=lambda c: c['U'])
assert all(c['U'] <= 1.0 for c in REC), [c['id'] for c in REC if c['U'] > 1]

# comparación de opciones (mismas filas que el artefacto, artefacto_rev24.py)
def filas(sx):
    h = lambda k: U(k)/2
    return [('Asiento + pata: flexión vertical del voladizo', U('S9'+sx+'A'), U('S9'+sx+'B'), U('S9'+sx+'B'), h('S9'+sx+'B')),
            ('Torsión de cada voladizo', U('S9c'+sx+'A'), U('S9c'+sx+'B'), U('S9c'+sx+'B'), h('S9c'+sx+'B')),
            ('Momento longitudinal del poste ($M_z$)', U('S9d'+sx+'A'), U('S9d'+sx+'B'), U('S9d'+sx+'B'), h('S9d'+sx+'B')),
            ('Asiento: faja transversal sobre el poste', U('S9e'+sx+'A'), U('S9e'+sx+'B'), U('S9e'+sx+'B'), h('S9e'+sx+'B')),
            ('Pata horizontal: flexión local', U('S9f'+sx+'A'), U('S9f'+sx+'B'), U('S9f'+sx+'B'), h('S9f'+sx+'B')),
            ('Voladizo: interacción $\\sigma$–$\\tau$ (cota)', U('S9g'+sx+'A'), U('S9g'+sx+'B'), U('S9g'+sx+'B'), h('S9g'+sx+'B')),
            ('Filete asiento–poste (HOY 4 lados; L 3 lados)', U('S10'+sx), U('S10'+sx+'L'), U('S10'+sx+'L'), U('S10'+sx+'L')),
            ('Chapa o pata vertical: flexión', U('S11'+sx+'A'), U('S11'+sx+'B'), U('S11'+sx+'L1'), U('S11'+sx+'L2')),
            ('Fatiga: chapa o pata vertical en la raíz', U('F6'+sx+'A'), U('F6'+sx+'B'), U('F6'+sx+'L1'), U('F6'+sx+'L2')),
            ('Filetes chapa–asiento', U('S12'+sx+'A'), U('S12'+sx+'B'), None, None),
            ('Fatiga: filete y asiento al pie de la chapa', max(U('F5'+sx+'A'), U('F10'+sx+'A')), max(U('F5'+sx+'B'), U('F10'+sx+'B')), None, None)]
def cel(u):
    if u is None: return '—'
    s = fm(u, 2)
    return f'\\textcolor{{bad}}{{\\textbf{{{s}}}}}' if u > 1 else s
def tabla_opc(sx, tit):
    rows = filas(sx); mx = [max(r[i] for r in rows if r[i] is not None) for i in range(1, 5)]
    return (f"\\begin{{table}}[H]\\centering\\small\\caption{{{tit}: uso ISO por opción (×$\\nu$ contra $R_p$ o tabla ISO ×$\\nu$).}}\n"
            "\\begin{tabular}{@{}p{6.4cm}rrrr@{}}\\toprule\nVerificación & HOY ½″ & 2 chapas 6,35 & 1 L del tubo & 2 L anidadas\\\\\\midrule\n"
            + "\n".join(fila(r[0], *[cel(u) for u in r[1:]]) for r in rows)
            + "\n\\midrule\n" + fila('\\textbf{Máximo}', *[f'\\textbf{{{cel(u)}}}' for u in mx]) + "\n\\bottomrule\\end{tabular}\\end{table}\n"), mx
T_fijo, mx_f = tabla_opc('', 'Apoyos fijos (2)')
T_desl, mx_d = tabla_opc('b', 'Apoyos deslizantes (20)')

FIG = r"""
\begin{figure}[H]\centering
\begin{tikzpicture}[x=0.03cm,y=0.03cm]
% ---- HOY: asiento 100 × ½″ + chapa vertical 80 × ½″ soldadas
\begin{scope}
\fill[acero!8] (-40,-45) rectangle (40,0); \draw[pz] (-40,-45)--(-40,0)--(40,0)--(40,-45); \draw[pz] (-33.65,-45)--(-33.65,0) (33.65,-45)--(33.65,0);
\draw[pz] (-40,0) rectangle (60,12.7);
\draw[pz] (-40,12.7) rectangle (-27.3,92.7);
\draw[upn] (-27.3,12.7) rectangle (-20.3,152.7); \draw[upn] (-20.3,12.7) rectangle (39.7,22.7); \draw[upn] (-20.3,142.7) rectangle (39.7,152.7);
\draw[ct] (-40,-55)--(60,-55) node[midway,below,font=\scriptsize]{100};
\draw[ct] (75,0)--(75,12.7); \node[right,font=\scriptsize] at (76,6) {12,7};
\draw[ct] (-55,12.7)--(-55,92.7) node[midway,left,font=\scriptsize]{80};
\node[font=\scriptsize,align=center] at (10,-30) {poste\\80×80×6,35};
\node[font=\scriptsize] at (20,80) {UPN 140};
\node[font=\bfseries\small] at (10,175) {HOY (½″, 2 chapas soldadas)};
\end{scope}
% ---- PROPUESTA: una L de 6,35 cortada de la esquina del tubo 120×120×6,35
\begin{scope}[xshift=6.6cm]
\fill[acero!8] (-40,-45) rectangle (40,0); \draw[pz] (-40,-45)--(-40,0)--(40,0)--(40,-45); \draw[pz] (-33.65,-45)--(-33.65,0) (33.65,-45)--(33.65,0);
\draw[pn] (41,0)--(-21,0) arc[start angle=270,end angle=180,radius=19]--(-40,80)--(-33.65,80)--(-33.65,19.05)
          arc[start angle=180,end angle=270,radius=12.7]--(41,6.35)--cycle;
\draw[upn] (-33.65,6.35) rectangle (-26.65,146.35); \draw[upn] (-26.65,6.35) rectangle (33.35,16.35); \draw[upn] (-26.65,136.35) rectangle (33.35,146.35);
\draw[ct] (-40,-55)--(41,-55) node[midway,below,font=\scriptsize]{81};
\draw[ct] (56,0)--(56,6.35); \node[right,font=\scriptsize] at (57,3) {6,35};
\draw[ct] (-55,0)--(-55,80) node[midway,left,font=\scriptsize]{80};
\draw[->,>=stealth,line width=0.3pt] (-62,-14)--(-38,8); \node[left,font=\scriptsize,align=right] at (-62,-14) {esquina del tubo\\$r_{ext}\le3t$};
\node[font=\scriptsize] at (14,80) {UPN 140};
\node[font=\bfseries\small,text=nueva!80!black] at (10,175) {PROPUESTA (deslizantes): 1 L del tubo};
\end{scope}
\end{tikzpicture}
\caption{Corte transversal del apoyo (mirando a lo largo de la cinta). Gris: piezas de hoy; naranja: pieza nueva. Esquema \textbf{esquemático}: espesores y anchos del STEP UCP del 9 dic y de la Rev.~4; el ancho de la L (81) sale de la cara plana garantizada del tubo (SUPUESTO S-U10) y la posición de la UPN es indicativa. Cotas desde los bordes de las piezas.}
\end{figure}
"""

P = dict(titulo='Unión cinta–puente (apoyos de la cinta)',
         subtitulo='Cargas RISA V19\\_V2 (35 kN) · chapas del tubo 120×120×6,35 · BORRADOR: no se emite (D-61)',
         titulo_corto='Unión cinta–puente (V19\\_V2)', rev='4', fecha='10 de diciembre de 2026',
         norma_base='ISO 5049-1:1994 (rige)',
         normas_compl='CIRSOC 301-2018 (control); CIRSOC 302-2005; IRAM-IAS U 500',
         origen_cargas='RISA V19\\_V2, 7 corridas, contrapeso 35 kN (D-67)',
         origen_geometria='STEP 10.03 Scrapper, 9 dic 22:18 (archivos del proyecto)',
         scripts='\\texttt{datos\\_v2.py}, \\texttt{ts\\_global\\_v2.py}, \\texttt{calc.py}, \\texttt{build.py} (carpeta \\texttt{rev-4})',
         objeto=('Verificar la unión entre la cinta (UPN 140) y el puente (TS 80×80×6,35) en los 22 apoyos con las corridas finales de RISA (V19\\_V2), '
                 'y definir qué chapas pueden cortarse del tubo 120×120×6,35 que hay en el taller. Cubre poste, cartelas, cubrejuntas, asiento, chapa o pata vertical, '
                 'bulones y soldaduras, a resistencia (ISO 5049-1 §5 y §6, con CIRSOC 301-2018 como control) y a fatiga (ISO 5049-1 §7, clase C).'),
         fuera_alcance='la cinta (proveedor); el control con IDEA StatiCa (licencia vencida, extensión pedida); el despeje de la banda de retorno respecto de la cartela interior (26~mm en el STEP), que se resuelve en el CAD.',
         recomendacion=("\\textcolor{bad}{\\textbf{NO SE EMITE (D-61):}} falta cerrar el rozamiento cinta–puente en el apoyo fijo. "
                        f"Con las corridas finales la unión verifica en la configuración propuesta: estática {pct(Us)} ({cs['id']}), fatiga {pct(Uf)} ({cf['id']}). "
                        f"\\textbf{{20 deslizantes con una sola L de 6,35 cortada de la esquina del tubo 120×120×6,35}} (máximo {fm(mx_d[2], 2)}), más cartelas y cubrejuntas del mismo tubo. "
                        f"\\textbf{{Los 2 fijos siguen con asiento y chapa vertical de ½″}} (máximo {fm(mx_f[0], 2)}): del tubo no verifican (una L {fm(mx_f[2], 2)}, dos L {fm(mx_f[3], 2)}). "
                        "Fijos en el extremo H (M306/M308 de RISA); los 4 apoyos del centro, deslizantes. Arandela-placa de 8~mm. \\textbf{Propuesta pendiente de decisión del responsable}: cambia D-62 (½″ en los 22) y D-18 (misma unión en todos los apoyos); si se aprueba, pasa a D-68. A verificar."))
B = {}
B['CASOS'] = [fila('Deslizantes (20)', 'una L 6,35 del tubo 120×120×6,35; M20 sin pretensar'),
              fila('Fijos (2)', 'asiento y chapa vertical de ½″ (CAD de hoy); M20 pretensado'),
              fila('Común', 'poste 80×80×6,35; cartelas y cubrejuntas del tubo')]
B['RESUMEN_PORTADA'] = [fila('Verificación estática (máximo)', pct(Us), estado(Us)), fila('Fatiga (máximo, clase C)', pct(Uf), estado(Uf))]
B['REVISIONES'] = [fila('0', '5 de diciembre de 2026', 'Primera emisión (cargas RISA 30/11).'),
                   fila('1', '7 de diciembre de 2026', 'Cubrejunta 50×150; contacto repartido; correcciones de la revisión independiente.'),
                   fila('2', '8 de diciembre de 2026', 'Cargas RISA V19 (14 corridas), fijos y deslizantes por separado.'),
                   fila('3', '9 de diciembre de 2026', 'Clase C; sin rozamiento; CIRSOC 302 cap. 8 en la pared del TS; esfuerzos de barra de RISA en postes y filetes; chapa vertical ½″; desglose de factores (D-65, D-66).'),
                   fila('4', P['fecha'], 'Cargas RISA V19\\_V2, contrapeso 35 kN (D-67): sin salientes 50×50 en los postes, perfiles del carro corregidos. Geometría del STEP UCP del 9 dic. '
                        'Opciones con el tubo 120×120×6,35: 2 chapas, 1 L y 2 L anidadas; L en los deslizantes y ½″ en los fijos. Nuevas verificaciones de la L: torsión del voladizo, momento longitudinal, faja del asiento, flexión local, interacción $\\sigma$–$\\tau$ y filete en 3 lados (revisión independiente del 10/12). Columna CIRSOC 301-2018 lado a lado.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§4 t.4; §5.3 y t.6; §5.4 y t.7–8; §6.1 y t.10; §6.2 y t.11; §6.3 y t.12–14; §7.2.1, t.18, t.21 y t.24 (clase C)', 'Rige'),
                     fila('CIRSOC 301-2018', 'F.1 ($\\phi_b=0{,}90$), F.11.1 (chapas a flexión), t.J.2.5 ($\\phi=0{,}60$, filetes)', 'Control, lado a lado (D-66)'),
                     fila('CIRSOC 302-2005', 'cap. 8, ec. 8.1.3, 8.1.4 y 8.2.2: fuerzas concentradas sobre tubos', 'Pared del TS'),
                     fila('IRAM-IAS U 500-503:2012', 't.1: F-24, $R_e=235\\MPa$ ($e\\le16$)', 'Material'),
                     fila('IRAM-IAS U 500-2592:2005', '§4.10.7: radio exterior de esquina de tubos $\\le3t$', 'Ancho útil del tubo 120'),
                     fila('AISC 360-22', 'J3.2: arandela-placa sobre ovalado largo ($\\ge5/16″$)', 'Fuente secundaria')]
B['INTERPRETACIONES'] = ['\\item Retención de los deslizantes: M20 sin pretensar en agujero ovalado, t.11 (fila 5.6 como cota inferior de la 10.9). — Estado: aprobada (I18-1).',
                         '\\item Contacto alma de la UPN–chapa vertical repartido. — Estado: aprobada por F.~Allegri (07/12); en la geometría nueva, SUPUESTO S-U11.',
                         '\\item Fatiga en clase C (§7.2.1). — Estado: aprobada por F.~Allegri (09/12).',
                         '\\item Rozamiento cinta–puente no considerado (RISA tal cual, normas §6.8). — Estado: D-61 (09/12); en el apoyo fijo queda pendiente y \\textbf{la memoria no se emite hasta cerrarlo}.',
                         '\\item Bulones del fijo: ISO 5049-1 §6.3.2 admite tracción adicional en bulones con $\\sigma_F=0{,}7R_{p0,2}$ reduciendo $T$ a $(F-N)\\mu n$; la prohibición de tracción adicional es para la precarga de $0{,}8R_{p0,2}$ (párrafo bajo la t.14). Se aprietan a $0{,}7R_{p0,2}$. — Estado: a confirmar.',
                         '\\item Factores: RISA ya trae $\\nu$; ISO contra la resistencia sin dividir; CIRSOC con $\\phi$ como control; FS limpio al final. — Estado: D-65 y D-66 (09/12).',
                         '\\item Metal base en la esquina de la L (sin soldadura) a fatiga con la curva K3 de la t.21 como cota (la curva W no está digitalizada). — Estado: SUPUESTO S-U13, a aprobar.']
B['TABLA_DATOS'] = [fila('Acero de chapas y tubos (F-24)', '$R_p=235\\MPa$', 'IRAM-IAS U 500-503 t.1; S-U05'),
                    fila('Peso de la cinta, fijo / deslizante', f"$F_v={fm(Fv['fijo']/1e3,1)}$ / ${fm(Fv['desl']/1e3,1)}\\kN$ (×$\\nu$)", 'RISA V19\\_V2, extremo superior del poste'),
                    fila('Empuje transversal, fijo / deslizante', f"$F_t={fm(Ft['fijo']/1e3,2)}$ / ${fm(Ft['desl']/1e3,2)}\\kN$ (×$\\nu$)", 'RISA V19\\_V2'),
                    fila('Levantamiento (deslizantes)', f"${fm(D['Fup']/1e3,2)}\\kN$", 'RISA V19\\_V2, LC 8–93'),
                    fila('Fuerza longitudinal en el fijo', f"$H={fm(D['Hf']/1e3,2)}\\kN$ (×$\\nu$)", 'RISA V19\\_V2, sin rozamiento'),
                    fila('Poste', '80×80×6,35, 197,3 sobre la cara del TS', 'STEP UCP 9 dic'),
                    fila('Asiento y chapa vertical (HOY)', '100×200×12,7 y 80×200×12,7', 'STEP UCP 9 dic'),
                    fila('Cartelas (G10) y cubrejuntas', '65×65×6,35 y 50×150×6,35', 'STEP UCP 9 dic'),
                    fila('L del tubo 120×120×6,35', 'pata horizontal 81, pata vertical 80, largo 200', 'Cara plana 81,9 (S-U10)'),
                    fila('Fatiga', 'caso I $\\div$ 1,5, rango real por poste', 'RISA V19\\_V2, LC 8–17')]

def bloque(grupo, cs_):
    out = [f"\\subsection{{{grupo}}}", "\\begin{longtable}{@{}p{1.0cm}p{9.2cm}rrrc@{}}\\toprule",
           "ID & Verificación, ecuación con valores y origen & ISO & CIRSOC & FS & \\\\\\midrule\\endhead"]
    for c in cs_:
        uc = fm(c['Uc'], 2) if c['Uc'] is not None else '—'
        fs = ('$\\ge$' if c['nu_cota'] and c['tipo'] != 'fatiga' else '') + (fm(c['FS'], 2) if c['FS'] else '—')
        out.append(fila(c['id'], f"\\textbf{{{tx(c['titulo'])}}}\\newline {{\\footnotesize {tx(c['eq'], True)}\\newline {tx(c['ref'])}. {tx(c['nota'])}}}",
                        fm(c['U'], 2), uc, fs, estado(c['U'])) + '[2pt]')
    out.append("\\bottomrule\\end{longtable}")
    return "\n".join(out)
GF, GD = 'Fijos: asiento y chapa vertical de ½″', 'Deslizantes: L del tubo 120×120×6,35'
grp = lambda c: GF if c['id'] in fijo_A else (GD if c['id'] in desl_L1 else c['grupo'])
orden = []
for c in REC:
    if grp(c) not in orden: orden.append(grp(c))
VER = "\n".join(bloque(g, [c for c in REC if grp(c) == g]) for g in orden)

def _ff(c):
    fat = c['tipo'] == 'fatiga'
    lc = '—' if c['lc'] is None else str(c['lc'])
    cs = 'I ($\\div$1,5)' if fat else ('I–III' if c['nu_cota'] else (c['caso'] or '—'))
    nu = '—' if fat else (('$\\ge$' if c['nu_cota'] else '') + fm(c['nu'], 2))
    uc = fm(c['Uc'], 2) if c['Uc'] is not None else '—'
    fs = ('$\\ge$' if c['nu_cota'] and not fat else '') + (fm(c['FS'], 2) if c['FS'] else '—')
    return fila(c['id'], tx(c['ref'].split(' ·')[0].split(',')[0]), lc, cs, nu, fm(c['U'], 2), uc, fs)

body = r"""
% =====================================================================
\section{Cargas}
% =====================================================================
Corridas finales (D-67, F.~Allegri 09/12): RISA V19\_V2, 7 posiciones del carro con contrapeso 35~kN, sin las diagonales 50×50 de los postes y con los perfiles del poste y del carro corregidos. Reemplazan a las 14 corridas V19 de la Rev.~3. Los esfuerzos se toman tal como los reporta RISA (normas §6.8): \textbf{poste, filetes, cubrejuntas y pared del TS} con los esfuerzos de barra de cada poste (bloque 8, estaciones 1–2 en la base y 4–5 en el asiento) y de la TS (bloque 9); \textbf{asiento, chapa vertical y bulones} con la fuerza que el extremo superior del poste ejerce sobre la cinta (en V2 no hay saliente: es el extremo J del poste). Sin rozamiento cinta–puente. Contrapeso de 40~kN: no corrido (lo corre el responsable después; si cambia, esta revisión se repite).
\begin{table}[H]\centering\small\caption{Fuerzas de diseño por apoyo (×$\nu$), envolvente de las 7 corridas V19\_V2.}
\begin{tabular}{@{}lrrrr@{}}\toprule
Apoyo & $F_v$ [kN] & $F_t$ [kN] & Levantamiento [kN] & $H$ [kN]\\\midrule
""" + fila('Fijo (M306, M308)', fm(Fv['fijo']/1e3, 2), fm(Ft['fijo']/1e3, 2), '—', fm(D['Hf']/1e3, 2)) + "\n" + \
    fila('Deslizante (20)', fm(Fv['desl']/1e3, 2), fm(Ft['desl']/1e3, 2), fm(D['Fup']/1e3, 2), '—') + r"""
\bottomrule\end{tabular}\end{table}

% =====================================================================
\section{Disposición de apoyos fijos y deslizantes}
% =====================================================================
RISA tiene 22 postes con 2 fijos, M306 y M308, en $X=-10\,313$ (punta del puente). En el CAD del 9 dic esa punta es la mitad H ($Z=+10\,369$). El CAD tenía 4 fijos junto a la unión central; \textbf{se recomienda dejar 2 fijos en el extremo H y los otros 20 deslizantes, incluidos los 4 del centro}, por dos razones:
\begin{enumerate}[nosep]
\item Es lo que calcula RISA: con otra disposición las fuerzas de esta memoria no valen y habría que pedir otra corrida.
\item Con fijos a los dos lados de la unión central, la cinta ata las dos mitades y toma el movimiento relativo de la unión central, que es la más solicitada del puente. Con todos los fijos en un extremo la cinta acompaña sin restringir.
\end{enumerate}
Cambio de CAD pendiente: pasar los 4 apoyos del centro a deslizantes (colisas) y poner los 2 fijos en el extremo H.

% =====================================================================
\section{Opciones de chapas con el tubo 120×120×6,35}
% =====================================================================
Pedido del responsable (09/12): cortar todas las chapas del tubo 120×120×6,35 del taller, porque una chapa más gruesa encarece la unión. La columna sigue siendo el 80×80×6,35. Del tubo sale una cara plana de 81,9~mm como mínimo (radio exterior $\le3t$, IRAM-IAS U 500-2592 §4.10.7; SUPUESTO S-U10: medir un tubo del taller). Se compararon cuatro opciones para el asiento y la chapa vertical:
\begin{enumerate}[nosep]
\item \textbf{HOY}: asiento 100×200 y chapa vertical 80×200 de ½″, soldadas entre sí.
\item \textbf{2 chapas de 6,35} cortadas de las caras del tubo y soldadas entre sí.
\item \textbf{1 L de 6,35}: asiento y pata vertical de una pieza, cortados de una esquina del tubo (sin soldadura entre ellos).
\item \textbf{2 L anidadas}: dos L iguales, una dentro de la otra (cota lineal: cada una la mitad).
\end{enumerate}
""" + FIG + T_fijo + T_desl + r"""
\textbf{Resultado.} En los deslizantes la L verifica (máximo """ + fm(U("S9gbB"), 2) + r""", interacción $\sigma$–$\tau$ en el voladizo, con todos los esfuerzos de la combinación que gobierna) y es mejor que las 2 chapas: la raíz queda sin filete y la fatiga baja. En los fijos el peso es mayor (""" + fm(Fv['fijo']/1e3, 1) + r"""~kN contra """ + fm(Fv['desl']/1e3, 1) + r"""~kN) y con 6,35 no verifican la flexión local de la pata horizontal, la interacción $\sigma$–$\tau$ en el voladizo ni el filete asiento–poste, que en la L entra solo en 3 lados (bajo la esquina redondeada no hay filete). \textbf{Propuesta: L del tubo en los 20 deslizantes; ½″ en los 2 fijos.} Cartelas y cubrejuntas salen del tubo en todos los apoyos. Es una propuesta: cambia D-62 y D-18 y la decide el responsable. Calce: con el radio interior de la esquina ($\approx2t$) y el talón casi vivo de la UPN, la UPN no apoya a la vez en las dos patas (holgura de 3 a 4~mm en una de ellas); hay que resolverlo en el CAD (posición real o suplemento) y confirmar $e_v$ (S-U12) y la resultante a 40 (S-U11).

% =====================================================================
\section{Verificaciones de la configuración propuesta}
% =====================================================================
Cada fila da la ecuación con los valores (calculada en \texttt{calc.py}), la norma y el origen de la fuerza en RISA (barra, combinación LC y corrida). Las fórmulas del poste, filetes, cubrejuntas, TS y bulones son las de la Rev.~3; las de la L se agregan en esta revisión. Columnas: uso ISO 5049-1 (×$\nu$ contra $R_p$ o tabla ISO ×$\nu$, rige); uso CIRSOC 301-2018 (×$\nu$ contra $\phi R_n$, control); FS limpio (resistencia / esfuerzo sin $\nu$).

Fórmulas nuevas de la L ($t=6{,}35$, voladizo $l=60$ a cada lado del poste, largo $L=200$, peso a $e_v=36$ de la esquina, SUPUESTO S-U12):
\begin{align*}
q&=\frac{F_v}{180}, & \sigma_{S9}&=\frac{q\,l^2/2}{S_L}, & \tau_{S9c}&=\frac{(M_y/L)\,l+q\,l\,e_v}{J}\,t,\quad J=\frac{(b+h)\,t^3}{3},\\
\sigma_{S9d}&=\frac{M_z/2}{S_L}, & \sigma_{S9f}&=\frac{6\,q\,e_v}{t^2}, & \sigma_{S9g}&=\sqrt{(\sigma_{S9}+\sigma_{S9d})^2+3\tau^2}\ \text{y}\ \sqrt{\sigma_{S9f}^2+3\tau^2},\\
\sigma_{S11L}&=\frac{F_t\cdot40}{L\,t^2/6}, & & & &
\end{align*}
""" + VER + r"""

% =====================================================================
\section{Desglose de factores}
% =====================================================================
Regla del proyecto (D-65, D-66), cada norma con sus propios factores:
\begin{enumerate}[nosep]
\item \textbf{Cargas.} RISA V19\_V2 ya trae $\nu$ de la ISO 5049-1 (1,5 / 1,33 / 1,2 en los casos I / II / III). Sin factores LRFD de carga ni cargas nocionales.
\item \textbf{Análisis.} Método de análisis directo de la AISC (0,8\,$EA$ y 0,8\,$\tau_b EI$): no multiplica esfuerzos, cambia el reparto; SUPUESTO S-U08, no entra en el FS.
\item \textbf{ISO 5049-1 (rige).} Esfuerzo ×$\nu$ contra la resistencia sin dividir. Sin $\phi$.
\item \textbf{CIRSOC 301-2018 (control).} Esfuerzo ×$\nu$ contra $\phi R_n$ ($\phi_b=0{,}90$ en chapas, 0,60 en filetes con $F_{EXX}=480\MPa$, SUPUESTO S-U09).
\item \textbf{FS limpio} = $\nu/U_{ISO}$. Si la fuerza es envolvente de los casos I–III (sin LC), se acota con $\nu=1{,}2$ ($\ge$).
\item \textbf{Fatiga.} Caso I sin $\nu$ ($\div$1,5) contra el admisible de la t.21 o t.24: FS $=1/U$ es el margen sobre ese admisible de fatiga, no sobre la resistencia.
\end{enumerate}
{\small\begin{longtable}{@{}lp{3.2cm}lcrrrr@{}}
\caption{Factores por verificación (configuración propuesta).}\\\toprule
ID & Norma & LC & Caso & $\nu$ & Uso ISO & Uso CIRSOC & FS limpio\\\midrule\endhead
""" + "\n".join(_ff(c) for c in REC) + r"""
\bottomrule\end{longtable}}
"""

B['TABLA_RESUMEN'] = [fila(f"{{\\footnotesize {c['id']}}}", f"{{\\footnotesize {tx(c['titulo'])}: uso {pct(c['U'])}}}", f"{{\\footnotesize {estado(c['U'])}}}") for c in REC]
B['PENDIENTES'] = ['\\item \\textbf{Bloqueante (D-61): rozamiento cinta–puente en el apoyo fijo.} RISA no lo modela; sin cerrarlo la memoria no se emite.',
                   '\\item \\textbf{Decisión del responsable}: ½″ en los 2 fijos y L del tubo en los 20 deslizantes; disposición de fijos (2 en el extremo H).',
                   '\\item CAD: pasar los 4 apoyos del centro a deslizantes, fijos en el extremo H; dibujar la L y medir sus cotas reales.',
                   '\\item Medir el radio de esquina de un tubo 120×120×6,35 del taller (S-U10): fija el ancho de la L.',
                   '\\item Banda de retorno a 26~mm de la cartela interior: confirmar el despeje en el CAD con la banda cargada (recortar o bajar la cartela si hace falta).',
                   '\\item S15 (bulón fijo, deslizamiento): revisar si $\\nu$ entra dos veces (hoy queda del lado seguro).',
                   '\\item Tamaño mínimo de filete: CIRSOC 301-2018 t.J.2.4 pide 5~mm para espesores de más de 6 a 13~mm; el filete interior chapa–asiento de ½″ pasa de 4 a 5 (ya calculado). Confirmar con CIRSOC 304 t.2.1.',
                   '\\item Comparación final con Shigley (D-63) y relectura de los casos constructivos de la t.18 (S-U01).',
                   '\\item Columna CIRSOC de bulones (S13–S15) y de S9b, S9c, S9g, S10L: completar.',
                   '\\item Bulones deslizantes: desgarro del borde de la pata de la L en la colisa (CIRSOC 301-2018 J3.10).',
                   '\\item Fatiga del metal base en la esquina de la L: hoy con K3 como cota (S-U13); la curva W de la t.21 no está digitalizada.',
                   '\\item Calce de la UPN en la L (radio interior de la esquina): resolver en el CAD.',
                   '\\item Control con IDEA StatiCa del apoyo fijo cuando vuelva la licencia.',
                   '\\item Contrapeso de 40~kN: cuando se corra, repetir esta revisión.',
                   '\\item Segunda revisión independiente antes de emitir y revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{datos\\_v2.py}: lee los reportes de RISA V19\\_V2 y arma \\texttt{postes\\_v2.json.gz} e \\texttt{iface\\_v2.json.gz}.',
                '\\item \\texttt{ts\\_global\\_v2.py}: tensión y torsión de la TS bajo los postes (bloque 9).',
                '\\item \\texttt{calc.py}: todas las verificaciones (\\texttt{checks\\_v2.json}).',
                '\\item \\texttt{artefacto\\_rev24.py}: sección del artefacto con la comparación de opciones.',
                '\\item \\texttt{build.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados con su fuente', 'Hecho (RISA V19\\_V2, STEP UCP 9 dic)'),
                  fila('Cláusulas leídas y aplicadas (ISO 5049-1 §4, §5.3, §5.4.3, §6.1; CIRSOC 301-2018 F.1, F.11.1, t.J.2.5; IRAM-IAS U 500-2592 §4.10.7; fatiga: tablas de la Rev.~3, S-025)', 'Hecho, 9 y 10 dic (§6.3.1, §6.3.2, t.12 el 10/12)'),
                  fila('Unidades', 'Hecho'), fila('Aritmética por código', 'Hecho (\\texttt{calc.py})'), fila('Orden de magnitud', 'Hecho'),
                  fila('Revisión independiente (cálculo y memoria, agentes revisores 10/12)', 'Incorporada salvo D-61 y decisiones'), fila('Registro de supuestos', 'Hecho')]

SUP = [dict(id='S-025', dato='Curvas de fatiga t.21 (clase C)', valor='lectura digital', fuente='ISO 5049-1 t.21', impacto='fatiga', estado='a verificar'),
       dict(id='S-027', dato='Espesor de arandela-placa', valor='8 mm ($\\ge5/16″$)', fuente='AISC 360-22 J3.2 (secundaria)', impacto='S14', estado='a verificar'),
       dict(id='S-U01', dato='Casos constructivos de la t.18', valor='342, 345, 331 (K3); 452 y asiento–poste (K4)', fuente='t.18 leída el 04/12', impacto='fatiga', estado='a verificar'),
       dict(id='S-U02', dato='Corte clase C, t.24', valor='56 / 65 MPa ($\\kappa=-1$)', fuente='lectura de la pág. 39', impacto='F3, F9', estado='a verificar'),
       dict(id='S-U03', dato='Sección del poste 80×80×6,35', valor='$r_{ext}=2t$', fuente='STEP', impacto='S1, S2, F1, F2', estado='a verificar'),
       dict(id='S-U04', dato='Carga del asiento', valor='uniforme en los 180 de calce', fuente='criterio de la Rev. 3', impacto='S9', estado='a verificar'),
       dict(id='S-U05', dato='Acero de los tubos', valor='$f_y\\ge235\\MPa$', fuente='IRAM-IAS U 500-2592', impacto='todas', estado='a verificar'),
       dict(id='S-U07', dato='Mínimo del ciclo de $F_t$', valor='el de las combinaciones de caso I de RISA', fuente='rango real por poste', impacto='F5, F6, F10, F6bL1', estado='a verificar'),
       dict(id='S-033', dato='Estructura del reporte de RISA', valor='bloques 8, 9 y 12 según el README de datos-risa', fuente='README de datos-risa', impacto='todas', estado='a verificar'),
       dict(id='S-U08', dato='Esfuerzos de RISA con el método de análisis directo de la AISC', valor='0,8$\\,EA$ y 0,8$\\,\\tau_b EI$; sin nocionales', fuente='D-65: no se re-corre', impacto='estáticas', estado='a verificar'),
       dict(id='S-U09', dato='$F_{EXX}$ del electrodo', valor='480 MPa', fuente='usual del taller; no leído en CIRSOC 304', impacto='columna CIRSOC de filetes', estado='a verificar'),
       dict(id='S-U10', dato='Cara plana del tubo 120×120×6,35', valor='81,9 mm ($r_{ext}=3t$)', fuente='IRAM-IAS U 500-2592 §4.10.7; medir un tubo', impacto='ancho de la L', estado='a verificar'),
       dict(id='S-U11', dato='Contacto UPN–chapa vertical', valor='resultante a 42,5 (2 chapas) y a 40 (L)', fuente='criterio de la Rev. 3', impacto='S11, S12, F5, F6, F10', estado='a verificar'),
       dict(id='S-U12', dato='Peso de la cinta en la L y reparto de $M_z$', valor='peso a 36 de la esquina; $M_z$ mitad por lado', fuente='geometría UPN 140 y STEP UCP', impacto='S9c, S9d, S9e, S9f, S9g', estado='a verificar'),
       dict(id='S-U13', dato='Fatiga del metal base en la esquina de la L', valor='curva K3 de la t.21 (cota)', fuente='la curva W no está digitalizada', impacto='F6bL1', estado='a verificar')]

out = _H
build(str(out), 'memoria-union-cinta-puente-rev4', P, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP, extra_preamble=UNI)
print('estática', Us, cs['id'], '| fatiga', Uf, cf['id'], '| fijos', mx_f, '| desl', mx_d)
