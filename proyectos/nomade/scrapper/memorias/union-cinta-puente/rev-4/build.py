"""Memoria 03 — Unión cinta–puente, Rev. 4 (10 dic 2026): RISA V19_V2 (35 kN, D-67) + corrida con rozamiento V19_Roz; opción C (todo del tubo 120×120×6,35).
Uso: python3 build.py  (corre calc.py dos veces -> checks_v2.json y checks_v2_roz.json, y arma la memoria con plantillas/plantilla_memoria.tex).
Fórmulas: calc.py (heredadas de rev-3/calc.py, más las de la L). Esto solo arma el documento."""
import json, re, sys, shutil, subprocess
from pathlib import Path
_H = Path(__file__).resolve().parent
sys.path.insert(0, str(_H.parent.parent / '_cargas-v19'))
import memlib
memlib.PLANT = _H.parents[5] / 'plantillas'
from memlib import fm, pct, estado, fila, build

import os
subprocess.run([sys.executable, 'calc.py'], check=True, capture_output=True, cwd=_H)
subprocess.run([sys.executable, 'calc.py'], check=True, capture_output=True, cwd=_H, env=dict(os.environ, DATOS='V19_Roz'))
D = json.load(open(_H / 'checks_v2.json', encoding='utf-8'))        # 7 posiciones, sin rozamiento
DR = json.load(open(_H / 'checks_v2_roz.json', encoding='utf-8'))   # RUEDA DER – CENTRO IZQUIERDO con el caso 41 Rozamiento
KV = {c['id']: c for c in D['checks']}
KR = {c['id']: c for c in DR['checks']}
# cada verificación con su combinación (una sola corrida y LC): se informa la que da el mayor uso entre V2 (7 posiciones)
# y V19_Roz (la posición peor con rozamiento). Fatiga: solo V2 (el rozamiento es caso II, ISO §7 no lo lleva a fatiga).
def _pick(i):
    v, r = KV.get(i), KR.get(i)
    if r is None or (v is not None and (v['tipo'] == 'fatiga' or v['U'] >= r['U'])):
        return dict(v, fuente='V19\\_V2')
    r = dict(r, fuente='V19\\_Roz')
    r['nota'] = r['nota'].replace('RISA V2', 'RISA V19\\_Roz').replace(' Sin rozamiento cinta–puente (D-61).', '')
    return r
K = {i: _pick(i) for i in set(KV) | set(KR) if not i.startswith('R')}   # R*: superposición a mano, reemplazada por la corrida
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

# ---------------------------------------------------------------- configuración propuesta (opción C) y sus verificaciones
FIJO = ['S1', 'K1', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S8b', 'S10P', 'S15',
        'S9A', 'S9cA', 'S9dA', 'S9eA', 'S9fA', 'S9gA', 'S11A', 'S12A',     # D-72: asiento y chapa vertical de ½″ (CAD de hoy)
        'F1', 'F3', 'F9', 'F11', 'F12', 'F5A', 'F6A', 'F10A']
DESL = ['S2', 'K2', 'S4b', 'S10b', 'S13', 'S14',          # D-71: 1 bulón centrado (S13b, par de 2 bulones, ya no aplica)
        'S9bC', 'S9cbC', 'S9ebC', 'S9fbC', 'S9gbC', 'S11bC', 'S12bC',
        'F2', 'F12b', 'F5bC', 'F6bC', 'F10bC']
REC = [K[i] for i in FIJO + DESL if i in K and K[i]['U'] > 0]
est_ = [c for c in REC if c['tipo'] != 'fatiga']; fat_ = [c for c in REC if c['tipo'] == 'fatiga']
Us, Uf = max(c['U'] for c in est_), max(c['U'] for c in fat_)
cs, cf = max(est_, key=lambda c: c['U']), max(fat_, key=lambda c: c['U'])
assert all(c['U'] <= 1.0 for c in REC), [c['id'] for c in REC if c['U'] > 1]
uF = max(U(i) for i in FIJO if i in K); uD = max(U(i) for i in DESL if i in K)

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
\node[font=\scriptsize,align=center] at (0,-30) {poste\\80×80×6,35};
\node[font=\scriptsize] at (20,80) {UPN 140};
\node[font=\bfseries\small] at (10,175) {HOY (½″)};
\end{scope}
% ---- PROPUESTA (opción C): asiento 94 y chapa vertical de 6,35 del tubo 120, calce 20 × 6,35 bajo el ala de la UPN
\begin{scope}[xshift=6.6cm]
\fill[acero!8] (-40,-45) rectangle (40,0); \draw[pz] (-40,-45)--(-40,0)--(40,0)--(40,-45); \draw[pz] (-33.65,-45)--(-33.65,0) (33.65,-45)--(33.65,0);
\draw[pn] (-47,0) rectangle (47,6.35);
\draw[pn] (-30.85,6.35) rectangle (-24.5,86.35);
\fill[nueva!80!black] (-24.5,6.35)--(-19.5,6.35)--(-24.5,11.35)--cycle; \fill[nueva!80!black] (-30.85,6.35)--(-35.85,6.35)--(-30.85,11.35)--cycle;
\fill[nueva!80!black] (-47,0)--(-40,0)--(-40,-6)--cycle; \fill[nueva!80!black] (47,0)--(40,0)--(40,-6)--cycle;
\draw[pn] (-9.5,6.35) rectangle (10.5,12.7);
\fill[nueva!80!black] (-9.5,6.35)--(-14.5,6.35)--(-9.5,11.35)--cycle; \fill[nueva!80!black] (10.5,6.35)--(15.5,6.35)--(10.5,11.35)--cycle;
\draw[upn] (-24.5,12.7) rectangle (-17.5,152.7); \draw[upn] (-17.5,12.7) rectangle (35.5,22.7); \draw[upn] (-17.5,142.7) rectangle (35.5,152.7);
\draw[ct] (-47,-55)--(47,-55) node[midway,below,font=\scriptsize]{94};
\draw[ct] (62,0)--(62,6.35); \node[right,font=\scriptsize] at (63,3) {6,35};
\draw[ct] (-62,6.35)--(-62,86.35) node[midway,left,font=\scriptsize]{80};
\draw[->,>=stealth,line width=0.3pt] (60,40)--(2,10); \node[right,font=\scriptsize,align=left] at (60,40) {calce 20×180×6,35\\a 10 del pie de W8};
\draw[->,>=stealth,line width=0.3pt] (60,-30)--(44,-3); \node[right,font=\scriptsize,align=left] at (60,-30) {filete asiento–poste\\fijos: 6 perimetral (D-69)};
\node[font=\scriptsize] at (0,80) {UPN 140};
\node[font=\bfseries\small,text=nueva!80!black] at (10,175) {PROPUESTA (opción C)};
\end{scope}
\end{tikzpicture}
\caption{Corte transversal del apoyo (mirando a lo largo de la cinta). Gris: piezas de hoy; naranja: piezas nuevas, todas cortadas del tubo 120×120×6,35. Corresponde a los 20 deslizantes. Los 2 fijos llevan asiento y chapa vertical de ½″ (D-72) con el mismo calce (D-73). El calce levanta la UPN 6,35 por encima del filete 5 de la chapa vertical. Esquema \textbf{esquemático}: espesores y anchos del STEP UCP del 9 dic y de la Rev.~4; cara plana del tubo 94,6 con $r_{ext}=2t$ (dato de F.~Allegri, S-U10 cerrado). Cotas desde los bordes de las piezas.}
\end{figure}
"""

P = dict(titulo='Unión cinta–puente (apoyos de la cinta)',
         subtitulo='Cargas RISA V19\\_V2 (35 kN) y V19\\_Roz (rozamiento) · todo del tubo 120×120×6,35 · BORRADOR: a verificar',
         titulo_corto='Unión cinta–puente (V19\\_V2 + rozamiento)', rev='4', fecha='10 de diciembre de 2026',
         norma_base='ISO 5049-1:1994 (rige)',
         normas_compl='CIRSOC 301-2018 y code check de RISA (control)',
         origen_cargas='RISA V19\\_V2 (7 corridas, 35 kN) y V19\\_Roz (rozamiento)',
         origen_geometria='STEP 10.03 Scrapper, 9 dic 22:18 (archivos del proyecto)',
         scripts='\\texttt{calc.py} y \\texttt{build.py} (carpeta \\texttt{rev-4})',
         objeto=('Verificar la unión entre la cinta (UPN 140) y el puente (TS 80×80×6,35) en los 22 apoyos con las corridas finales de RISA (V19\\_V2) '
                 'y con el rozamiento cinta–puente de la ISO 5049-1 §3.2.5 corrido en RISA (V19\\_Roz), con todas las chapas cortadas del tubo 120×120×6,35 del taller. '
                 'Cubre poste, cartelas, cubrejuntas, asiento, chapa vertical, calce, bulones y soldaduras, a resistencia (ISO 5049-1 §5 y §6, con CIRSOC 301-2018 '
                 'y el code check de RISA como control) y a fatiga (ISO 5049-1 §7, clase C).'),
         fuera_alcance='la cinta y su larguero (los diseña un tercero; ver el aviso sobre el larguero M57 en Pendientes); el control con IDEA StatiCa (licencia vencida, extensión pedida); el despeje de la banda de retorno respecto de la cartela interior (26~mm en el STEP), que se resuelve en el CAD.',
         recomendacion=(f"La unión verifica con la opción C (todo del tubo 120×120×6,35): estática {pct(Us)} ({cs['id']}), fatiga {pct(Uf)} ({cf['id']}). "
                        f"\\textbf{{20 deslizantes}}: asiento 94 y chapa vertical de 6,35, calce 20×180×6,35 bajo el ala de la UPN, 1 M20 sin pretensar en colisa centrada (D-71; máximo {fm(uD, 2)}). "
                        f"\\textbf{{2 fijos en el extremo H}} (M306/M308 de RISA): asiento 100×200 y chapa vertical 80×200 de ½″ como en el CAD de hoy (D-72), con el mismo calce que los deslizantes (D-73), 2 M20 10.9 pretensados y "
                        f"\\textbf{{filete asiento–poste de 6 en todo el perímetro}} (D-69; máximo {fm(uF, 2)}). "
                        "Rozamiento cinta–puente (ISO 5049-1 §3.2.5, μ = 0,25 en el asiento y en la chapa vertical, caso II) corrido en RISA: incluido. Sin material deslizante. A verificar hasta la revisión independiente."))
B = {}
B['CASOS'] = [fila('Deslizantes (20)', 'chapas 6,35 del tubo 120 + calce; 1 M20 en colisa'),
              fila('Fijos (2, extremo H)', 'chapas ½″ + calce; 2 M20 pretensados; filete 6'),
              fila('Común', 'poste 80×80×6,35; cartelas y cubrejuntas del tubo 120')]
B['RESUMEN_PORTADA'] = [fila('Verificación estática (máximo)', pct(Us), estado(Us)), fila('Fatiga (máximo, clase C)', pct(Uf), estado(Uf))]
B['REVISIONES'] = [fila('0', '5 de diciembre de 2026', 'Primera emisión (cargas RISA 30/11).'),
                   fila('1', '7 de diciembre de 2026', 'Cubrejunta 50×150; contacto repartido; correcciones de la revisión independiente.'),
                   fila('2', '8 de diciembre de 2026', 'Cargas RISA V19 (14 corridas), fijos y deslizantes por separado.'),
                   fila('3', '9 de diciembre de 2026', 'Clase C; sin rozamiento; CIRSOC 302 cap. 8 en la pared del TS; esfuerzos de barra de RISA en postes y filetes; chapa vertical ½″; desglose de factores (D-65, D-66).'),
                   fila('4', P['fecha'], 'Cargas RISA V19\\_V2, contrapeso 35 kN (D-67). Deslizantes: opción C (chapas del tubo 120×120×6,35, calce) y 1 bulón (D-71); fijos: chapas de ½″ (D-72) y 2 bulones. '
                        'Rozamiento ISO §3.2.5 corrido en RISA (V19\\_Roz, $\\mu(N+|F_t|)$, dos sentidos): filete asiento–poste de los fijos 6 perimetral (D-69). '
                        'Code check de RISA como control en barras (D-68). Electrodo E70 (S-U09 cerrado). Una sola combinación por verificación.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§3.2.5 (rozamiento, μ = 0,25); §4 t.4; §5.3 y t.6; §5.4 y t.7–8; §6.1 y t.10; §6.2 y t.11; §6.3 y t.12–14; §7.2.1, t.18, t.21 y t.24 (clase C)', 'Rige'),
                     fila('CIRSOC 301-2018', 'F.1 ($\\phi_b=0{,}90$), F.11.1 (chapas a flexión), t.J.2.5 ($\\phi=0{,}60$, filetes)', 'Control, lado a lado (D-66)'),
                     fila('AISC 360-22 (code check de RISA)', 'cap. H, ecuaciones que reporta RISA', 'Control de barras (D-68)'),
                     fila('CIRSOC 302-2005', 'cap. 8, ec. 8.1.3, 8.1.4 y 8.2.2: fuerzas concentradas sobre tubos', 'Pared del TS'),
                     fila('IRAM-IAS U 500-503:2012', 't.1: F-24, $R_e=235\\MPa$ ($e\\le16$)', 'Material'),
                     fila('AISC 360-22', 'J3.2: arandela-placa sobre ovalado largo ($\\ge5/16″$)', 'Fuente secundaria')]
B['INTERPRETACIONES'] = ['\\item Retención de los deslizantes: M20 sin pretensar en agujero ovalado, t.11 (fila 5.6 como cota inferior de la 10.9). — Estado: aprobada (I18-1).',
                         '\\item Contacto alma de la UPN–chapa vertical repartido. — Estado: aprobada por F.~Allegri (07/12); en la geometría nueva, SUPUESTO S-U11.',
                         '\\item Fatiga en clase C (§7.2.1). — Estado: aprobada por F.~Allegri (09/12).',
                         '\\item Rozamiento cinta–puente: ISO 5049-1 §3.2.5, "partes estructurales con rozamiento por deslizamiento", μ = 0,25, como carga adicional de caso II; actúa en el asiento ($\\mu N$) y en la chapa vertical ($\\mu|F_t|$). Se cargó en RISA como el caso 41 (par $\\pm\\mu(N+|F_t|)$ a cada lado de la liberación de los 20 deslizantes), ×1,33 en las 36 combinaciones de caso II y en los dos sentidos. No entra en fatiga (§7, cargas principales). — Estado: corrido por F.~Allegri (10/12); reemplaza a D-61.',
                         '\\item Bulones del fijo: ISO 5049-1 §6.3.2 admite tracción adicional en bulones con $\\sigma_F=0{,}7R_{p0,2}$ reduciendo $T$ a $(F-N)\\mu n$; la prohibición de tracción adicional es para la precarga de $0{,}8R_{p0,2}$ (párrafo bajo la t.14). Se aprietan a $0{,}7R_{p0,2}$. — Estado: a confirmar.',
                         '\\item Factores: RISA ya trae $\\nu$; ISO contra la resistencia sin dividir; CIRSOC y code check de RISA con $\\phi$ como control; FS limpio al final. — Estado: D-65, D-66 (09/12) y D-68 (10/12).',
                         '\\item Rozamiento corrido en una sola posición (RUEDA DER – CENTRO IZQUIERDO, la peor para el fijo y para el larguero de la cinta en V2); las otras 6 posiciones, sin rozamiento. — Estado: criterio de esta revisión, a confirmar.']
B['TABLA_DATOS'] = [fila('Acero de chapas y tubos (F-24)', '$R_p=235\\MPa$', 'IRAM-IAS U 500-503 t.1; S-U05'),
                    fila('Electrodo', 'E70, $F_{EXX}=480\\MPa$ (70 ksi = 482,6)', 'F.~Allegri 10/12 (S-U09 cerrado)'),
                    fila('Peso de la cinta, fijo / deslizante', f"$F_v={fm(Fv['fijo']/1e3,1)}$ / ${fm(Fv['desl']/1e3,1)}\\kN$ (×$\\nu$)", 'RISA V19\\_V2, extremo superior del poste'),
                    fila('Empuje transversal, fijo / deslizante', f"$F_t={fm(Ft['fijo']/1e3,2)}$ / ${fm(Ft['desl']/1e3,2)}\\kN$ (×$\\nu$)", 'RISA V19\\_V2'),
                    fila('Levantamiento (deslizantes)', f"${fm(D['Fup']/1e3,2)}\\kN$", 'RISA V19\\_V2, LC 8–68'),
                    fila('Fuerza longitudinal en el fijo', f"$H={fm(D['Hf']/1e3,2)}$ sin rozamiento; ${fm(DR['Hf']/1e3,2)}\\kN$ con rozamiento (×$\\nu$)", 'RISA V19\\_V2 y V19\\_Roz'),
                    fila('Poste', '80×80×6,35, 197,3 sobre la cara del TS', 'STEP UCP 9 dic'),
                    fila('Deslizantes: asiento, chapa vertical y calce', '94×200, 80×200 y 20×180, de 6,35', 'Tubo 120×120×6,35; cara plana 94,6'),
                    fila('Fijos: asiento y chapa vertical', '100×200 y 80×200, de ½″', 'STEP UCP 9 dic (D-72)'),
                    fila('Cartelas (G10) y cubrejuntas', '65×65×6,35 y 50×150×6,35', 'STEP UCP 9 dic'),
                    fila('Fatiga', 'caso I $\\div$ 1,5, rango real por poste', 'RISA V19\\_V2, LC 8–17')]

def bloque(grupo, cs_):
    out = [f"\\subsection{{{grupo}}}", "\\begin{longtable}{@{}p{1.0cm}p{9.2cm}rrrc@{}}\\toprule",
           "ID & Verificación, ecuación con valores y origen & ISO & CIRSOC & FS & \\\\\\midrule\\endhead"]
    for c in cs_:
        uc = fm(c['Uc'], 2) if c['Uc'] is not None else '—'
        fs = ('$\\ge$' if c['nu_cota'] and c['tipo'] != 'fatiga' else '') + (fm(c['FS'], 2) if c['FS'] else '—')
        out.append(fila(c['id'], f"\\textbf{{{tx(c['titulo'])}}}\\newline {{\\footnotesize {tx(c['eq'], True)}\\newline {tx(c['ref'])}. {tx(c['nota'])} Corrida: {c['fuente']}.}}",
                        fm(c['U'], 2), uc, fs, estado(c['U'])) + '[2pt]')
    out.append("\\bottomrule\\end{longtable}")
    return "\n".join(out)
GR = [('Apoyos fijos (2): resistencia', [K[i] for i in FIJO if i in K and K[i]['tipo'] != 'fatiga']),
      ('Apoyos fijos (2): fatiga', [K[i] for i in FIJO if i in K and K[i]['tipo'] == 'fatiga']),
      ('Apoyos deslizantes (20): resistencia', [K[i] for i in DESL if i in K and K[i]['tipo'] != 'fatiga']),
      ('Apoyos deslizantes (20): fatiga', [K[i] for i in DESL if i in K and K[i]['tipo'] == 'fatiga'])]
VER = "\n".join(bloque(g, [c for c in cs_ if c['U'] > 0]) for g, cs_ in GR)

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
Corridas finales (D-67, F.~Allegri 09/12): RISA V19\_V2, 7 posiciones del carro con contrapeso 35~kN, sin las diagonales 50×50 de los postes y con los perfiles del poste y del carro corregidos. Los esfuerzos se toman tal como los reporta RISA (normas §6.8): \textbf{poste, filetes, cubrejuntas y pared del TS} con los esfuerzos de barra de cada poste (bloque 8, estaciones 1–2 en la base y 4–5 en el asiento) y de la TS (bloque 9); \textbf{asiento, chapa vertical y bulones} con la fuerza que el extremo superior del poste ejerce sobre la cinta (extremo J del poste).

\textbf{Rozamiento (corrida V19\_Roz, 10/12).} La ISO 5049-1 §3.2.5 fija μ = 0,25 para partes estructurales con rozamiento por deslizamiento, como carga adicional de caso II. RISA V2 muestra que la cinta se corre sobre los deslizantes (hasta 6,9~mm) y los postes son demasiado rígidos para absorberlo, así que cada deslizante transmite $\mu\,(N+|F_t|)$: por el peso en el asiento y por el empuje transversal que aprieta el alma de la UPN contra la chapa vertical. Se cargó en RISA el caso 41 con un par de fuerzas en X a cada lado de la liberación de cada deslizante (carga nodal $-F$ en la cinta y carga puntual $+F$ en la punta del poste), ×1,33 en las 36 combinaciones de caso II (LC 18–53) y con el sentido inverso (LC 97–132). Posición: RUEDA DER – CENTRO IZQUIERDO, la peor del fijo y del larguero de la cinta en V2. Control: el corte de cada deslizante es exactamente $1{,}33F$ y a cada fijo le llegan """ + fm(DR['Hf']/1e3, 1) + r"""~kN ×$\nu$. Cada verificación se informa con la corrida y la combinación que dan el mayor uso. Contrapeso de 40~kN: no corrido.
\begin{table}[H]\centering\small\caption{Fuerzas de diseño por apoyo (×$\nu$). $H$: fuerza longitudinal del fijo.}
\begin{tabular}{@{}lrrrrr@{}}\toprule
Apoyo & $F_v$ [kN] & $F_t$ [kN] & Levantamiento [kN] & $H$ V2 [kN] & $H$ con rozamiento [kN]\\\midrule
""" + fila('Fijo (M306, M308)', fm(Fv['fijo']/1e3, 2), fm(Ft['fijo']/1e3, 2), '—', fm(D['Hf']/1e3, 2), fm(DR['Hf']/1e3, 2)) + "\n" + \
    fila('Deslizante (20)', fm(Fv['desl']/1e3, 2), fm(Ft['desl']/1e3, 2), fm(D['Fup']/1e3, 2), '—', '—') + r"""
\bottomrule\end{tabular}\end{table}

% =====================================================================
\section{Disposición de apoyos fijos y deslizantes}
% =====================================================================
RISA tiene 22 postes con 2 fijos, M306 y M308, en $X=-10\,313$ (punta del puente). En el CAD del 9 dic esa punta es la mitad H ($Z=+10\,369$). El CAD tenía 4 fijos junto a la unión central; \textbf{se recomienda dejar 2 fijos en el extremo H y los otros 20 deslizantes, incluidos los 4 del centro}:
\begin{enumerate}[nosep]
\item Es lo que calcula RISA: con otra disposición las fuerzas de esta memoria no valen y habría que pedir otra corrida.
\item Con fijos a los dos lados de la unión central, la cinta ata las dos mitades y toma el movimiento relativo de la unión central.
\item No todos deslizantes: la cinta necesita un punto fijo longitudinal; sin él solo la sostendría el rozamiento.
\end{enumerate}
Cambio de CAD pendiente: pasar los 4 apoyos del centro a deslizantes (colisas) y poner los 2 fijos en el extremo H.

% =====================================================================
\section{Configuración propuesta: deslizantes del tubo 120×120×6,35 (opción C) y fijos de ½″}
% =====================================================================
Pedido del responsable (09/12): cortar las chapas del tubo 120×120×6,35 del taller; en los 2 fijos, chapa de ½″ cortada (F.~Allegri 10/12: más simple que soldar dos de 6,35). La cara plana del tubo es de 94,6~mm ($r_{ext}=2t=$ ½″, $r_{int}=$ ¼″, dato de F.~Allegri 10/12). Configuración:
\begin{enumerate}[nosep]
\item \textbf{Asiento} 94×200 y \textbf{chapa vertical} 80×200, de 6,35, soldados entre sí (filete 5), en los 20 deslizantes. En los 2 fijos: asiento 100×200 y chapa vertical 80×200 de \textbf{½″}, filete chapa–asiento 8 afuera y 5 adentro, como el CAD de hoy (D-72), y el mismo calce (D-73: sin él la UPN choca con el filete 5 interior; con él el peso queda a 22,35 del eje de la chapa).
\item \textbf{Calce} (todos los apoyos, D-73) 20×180×6,35 soldado al asiento a 10~mm del pie del filete interior W8 y soldado a los dos cantos (W9 doble; D-75): levanta la UPN 6,35 por encima del filete y lleva el peso a 28,2~mm del eje de la chapa en el deslizante y a 31,35 en el fijo (SUPUESTO S-U14).
\item \textbf{Filete asiento–poste}: 5 en los deslizantes (caras planas, 4 × 54,6); \textbf{6 en todo el perímetro} en los fijos, esquinas R~12,7 incluidas ($L_w\approx298$~mm; D-69).
\item Bulones M20 10.9 con arandela-placa de 8 (D-71): \textbf{1 centrado} sin pretensar en colisa en los deslizantes (RISA da el extremo articulado, $M_z=0$: el bulón solo toma el levantamiento); \textbf{2 a ±60} pretensados a $0{,}7R_{p0,2}$ en los fijos (toman $M_z$ como par).
\end{enumerate}
""" + FIG + r"""
\textbf{Descartadas} (ver \texttt{DESCARTES.md}): la L cortada de la esquina del tubo (la UPN no apoya en el radio interior y el filete asiento–poste queda en 3 lados); la UPN apoyada sin calce (choca con el filete 5); chapas simples de 6,35 en los fijos (2,15 sin calce; 1,22 con calce y fatiga de la chapa vertical 1,05); chapas dobles de 6,35 en los fijos (verifican, pero soldar dos chapas es más trabajo que cortar una de ½″; D-72); 1 bulón en los fijos (sin par para $M_z$); placas más cortas (la fatiga F6bC sube a 1,00 con 180~mm); fijos en el centro; todos deslizantes; material deslizante UHMW/PTFE (la ISO §3.2.5 no da un μ menor y suma piezas; F.~Allegri 10/12).

% =====================================================================
\section{Verificaciones de la configuración propuesta}
% =====================================================================
Cada fila da la ecuación con los valores (calculada en \texttt{calc.py}), la norma, el origen de la fuerza en RISA (barra, combinación LC y corrida) y la corrida que gobierna (V19\_V2 sin rozamiento o V19\_Roz con rozamiento). Todas las fuerzas de una verificación salen de la misma combinación. Columnas: uso ISO 5049-1 (×$\nu$ contra $R_p$ o tabla ISO ×$\nu$, rige); uso CIRSOC 301-2018 o code check de RISA (×$\nu$ contra $\phi R_n$, control); FS limpio (resistencia / esfuerzo sin $\nu$).
""" + VER + r"""

% =====================================================================
\section{Desglose de factores}
% =====================================================================
Regla del proyecto (D-65, D-66, D-68), cada norma con sus propios factores:
\begin{enumerate}[nosep]
\item \textbf{Cargas.} RISA ya trae $\nu$ de la ISO 5049-1 (1,5 / 1,33 / 1,2 en los casos I / II / III); el rozamiento entra con 1,33 (caso II). Sin factores LRFD de carga ni cargas nocionales.
\item \textbf{Análisis.} Método de análisis directo de la AISC (0,8\,$EA$ y 0,8\,$\tau_b EI$): no multiplica esfuerzos, cambia el reparto; SUPUESTO S-U08, no entra en el FS.
\item \textbf{ISO 5049-1 (rige).} Esfuerzo ×$\nu$ contra la resistencia sin dividir. Sin $\phi$.
\item \textbf{CIRSOC 301-2018 (control).} Esfuerzo ×$\nu$ contra $\phi R_n$ ($\phi_b=0{,}90$ en chapas, 0,60 en filetes con $F_{EXX}=480\MPa$, E70).
\item \textbf{Code check de RISA (control de barras, D-68).} UC de la AISC 360-22 con $\phi$ y espesor de diseño 0,93$\,t$ de tubos con costura.
\item \textbf{FS limpio} = $\nu/U_{ISO}$. Si la fuerza es envolvente de los casos I–III (sin LC), se acota con $\nu=1{,}2$ ($\ge$).
\item \textbf{Fatiga.} Caso I sin $\nu$ ($\div$1,5) contra el admisible de la t.21 o t.24: FS $=1/U$ es el margen sobre ese admisible de fatiga.
\end{enumerate}
{\small\begin{longtable}{@{}lp{3.2cm}lcrrrr@{}}
\caption{Factores por verificación (configuración propuesta).}\\\toprule
ID & Norma & LC & Caso & $\nu$ & Uso ISO & Uso CIRSOC & FS limpio\\\midrule\endhead
""" + "\n".join(_ff(c) for c in REC) + r"""
\bottomrule\end{longtable}}
"""

B['TABLA_RESUMEN'] = [fila(f"{{\\footnotesize {c['id']}}}", f"{{\\footnotesize {tx(c['titulo'])}: uso {pct(c['U'])}}}", f"{{\\footnotesize {estado(c['U'])}}}") for c in REC]
B['PENDIENTES'] = ['\\item \\textbf{Larguero de la cinta (fuera de alcance, aviso al proveedor de la cinta).} Con el rozamiento corrido, el code check de RISA de la barra M57 (UPN del larguero, junto al fijo) pasa de 0,91 a 1,14 en la LC 22 (≈ 1,02 sin $\\phi$); M54 de 0,56 a 0,80. El rozamiento se acumula a lo largo del larguero hasta el fijo. Es estructura de la cinta: lo verifica quien la diseña.',
                   '\\item \\textbf{Decisión del responsable}: opción C y disposición de fijos (2 en el extremo H); D-62 y D-18 quedan reemplazadas.',
                   '\\item CAD: 4 apoyos del centro a deslizantes, fijos en el extremo H; dibujar el calce y confirmar que el ala de la UPN apoya sobre él (S-U14); asiento de 94.',
                   '\\item Banda de retorno a 26~mm de la cartela interior: confirmar el despeje en el CAD.',
                   '\\item Rozamiento en las otras 6 posiciones: hoy solo en la peor (criterio a confirmar).',
                   '\\item Comparación final con Shigley (D-63) y relectura de los casos constructivos de la t.18 (S-U01).',
                   '\\item Columna CIRSOC de bulones (S13–S15); desgarro del borde de la chapa en la colisa (CIRSOC 301-2018 J3.10).',
                   '\\item Espesor de diseño 0,93$\\,t$ del code check: leer AISC 360-22 B4.2.',
                   '\\item Control con IDEA StatiCa del apoyo fijo cuando vuelva la licencia.',
                   '\\item Contrapeso de 40~kN: cuando se corra, repetir esta revisión.',
                   '\\item Segunda revisión independiente antes de emitir y revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{datos\\_v2.py}: lee los reportes de RISA y arma \\texttt{postes\\_v2.json.gz} e \\texttt{iface\\_v2.json.gz} (con \\texttt{DATOS=V19\\_Roz}, los de la corrida con rozamiento).',
                '\\item \\texttt{ts\\_global\\_v2.py}: tensión y torsión de la TS bajo los postes (bloque 9).',
                '\\item \\texttt{calc.py}: todas las verificaciones (\\texttt{checks\\_v2.json}; con \\texttt{DATOS=V19\\_Roz}, \\texttt{checks\\_v2\\_roz.json}).',
                '\\item \\texttt{artefacto\\_estado.py}: sección "Estado actual" del artefacto.',
                '\\item \\texttt{build.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados con su fuente', 'Hecho (RISA V19\\_V2 y V19\\_Roz, STEP UCP 9 dic)'),
                  fila('Cláusulas leídas y aplicadas (ISO 5049-1 §3.2.5, §4, §5.3, §5.4.3, §6.1, §6.3.1, §6.3.2, t.12; CIRSOC 301-2018 F.1, F.11.1, t.J.2.5; fatiga: tablas de la Rev.~3, S-025)', 'Hecho, 9 y 10 dic'),
                  fila('Unidades', 'Hecho'), fila('Aritmética por código', 'Hecho (\\texttt{calc.py})'), fila('Orden de magnitud', 'Hecho'),
                  fila('Revisión independiente', 'Cálculo: 10/12, incorporada. Memoria con opción C y rozamiento: pendiente'), fila('Registro de supuestos', 'Hecho')]

SUP = [dict(id='S-025', dato='Curvas de fatiga t.21 (clase C)', valor='lectura digital', fuente='ISO 5049-1 t.21', impacto='fatiga', estado='a verificar'),
       dict(id='S-027', dato='Espesor de arandela-placa', valor='8 mm ($\\ge5/16″$)', fuente='AISC 360-22 J3.2 (secundaria)', impacto='S14', estado='a verificar'),
       dict(id='S-U01', dato='Casos constructivos de la t.18', valor='342, 345, 331 (K3); 452 y asiento–poste (K4)', fuente='t.18 leída el 04/12', impacto='fatiga', estado='a verificar'),
       dict(id='S-U02', dato='Corte clase C, t.24', valor='56 / 65 MPa ($\\kappa=-1$)', fuente='lectura de la pág. 39', impacto='F3, F9', estado='a verificar'),
       dict(id='S-U03', dato='Sección del poste 80×80×6,35', valor='$r_{ext}=2t$', fuente='STEP', impacto='S1, S2, F1, F2', estado='a verificar'),
       dict(id='S-U04', dato='Carga del asiento', valor='uniforme en los 180 de calce', fuente='criterio de la Rev. 3', impacto='S9', estado='a verificar'),
       dict(id='S-U05', dato='Acero de los tubos', valor='$f_y\\ge235\\MPa$', fuente='IRAM-IAS U 500-2592', impacto='todas', estado='a verificar'),
       dict(id='S-U07', dato='Mínimo del ciclo de $F_t$', valor='el de las combinaciones de caso I de RISA', fuente='rango real por poste', impacto='F5, F6, F10', estado='a verificar'),
       dict(id='S-033', dato='Estructura del reporte de RISA', valor='bloques 8, 9 y 12 según el README de datos-risa', fuente='README de datos-risa', impacto='todas', estado='a verificar'),
       dict(id='S-U08', dato='Esfuerzos de RISA con el método de análisis directo de la AISC', valor='0,8$\\,EA$ y 0,8$\\,\\tau_b EI$; sin nocionales', fuente='D-65: no se re-corre', impacto='estáticas', estado='a verificar'),
       dict(id='S-U11', dato='Contacto UPN–chapa vertical', valor='resultante repartida', fuente='criterio de la Rev. 3', impacto='S11, S12, F5, F6, F10', estado='a verificar'),
       dict(id='S-U12', dato='Reparto de $M_z$ entre los voladizos del asiento', valor='mitad por lado', fuente='geometría UPN 140 y STEP UCP', impacto='S9c, S9d, S9g', estado='a verificar'),
       dict(id='S-U14', dato='Posición del peso con el calce', valor='a 28,2 mm (deslizante) y 31,35 mm (fijo) del eje de la chapa vertical', fuente='calce de 20 a 10 mm del pie de W8 (D-75)', impacto='S9*C, S11*C, F*C', estado='a verificar')]

out = _H
build(str(out), 'memoria-union-cinta-puente-rev4', P, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP, extra_preamble=UNI)
print('estática', Us, cs['id'], '| fatiga', Uf, cf['id'], '| fijo', uF, '| desl', uD)
