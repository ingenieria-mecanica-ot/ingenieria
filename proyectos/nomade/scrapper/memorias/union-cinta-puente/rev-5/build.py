"""Memoria 03 — Unión cinta–puente, Rev. 5 (10 dic 2026): geometría final de los STEP UCP Fijo/Móvil del 10/12 20:59,
RISA V19_V2 + V19_Roz, ISO 5049-1 (rige), CIRSOC 301-2018 (control) y Shigley 9.ª ed. (control), desarrollo completo.
Uso: python build.py  (corre calc.py dos veces y figuras.py; arma la memoria con plantillas/plantilla_memoria.tex)."""
import json, re, sys, os, subprocess
from pathlib import Path
_H = Path(__file__).resolve().parent
sys.path.insert(0, str(_H.parent.parent / '_cargas-v19'))
import memlib
memlib.PLANT = _H.parents[5] / 'plantillas'
from memlib import fm, pct, estado, fila, build

ENV = dict(os.environ, PYTHONIOENCODING='utf-8')
subprocess.run([sys.executable, 'calc.py'], check=True, capture_output=True, cwd=_H, env=ENV)
subprocess.run([sys.executable, 'calc.py'], check=True, capture_output=True, cwd=_H, env=dict(ENV, DATOS='V19_Roz'))
D = json.load(open(_H / 'checks_v5.json', encoding='utf-8'))
DR = json.load(open(_H / 'checks_v5_roz.json', encoding='utf-8'))
KV = {c['id']: c for c in D['checks']}; KR = {c['id']: c for c in DR['checks']}
SHV = {s['id']: s for s in D['SH']}; SHR = {s['id']: s for s in DR['SH']}
def _pick(i):                       # una sola corrida y combinación por verificación: la que da el mayor uso
    v, r = KV.get(i), KR.get(i)
    if r is None or (v is not None and (v['tipo'] == 'fatiga' or v['U'] >= r['U'])):
        return dict(v, fuente='V19\\_V2')
    return dict(r, fuente='V19\\_Roz', nota=r['nota'].replace('RISA V2', 'RISA V19\\_Roz').replace(' Sin rozamiento cinta–puente (D-61).', ''))
K = {i: _pick(i) for i in set(KV) | set(KR) if not i.startswith('R')}
def SHp(i):                         # Shigley: el menor n de las dos corridas
    a, b = SHV.get(i), SHR.get(i)
    return min([x for x in (a, b) if x], key=lambda s: s['n'])
geo = D['geo']; FAT = D['FAT']
subprocess.run([sys.executable, 'figuras.py', ','.join(['F6bC', 'S10', 'S9gbC', 'F12', 'S9fbC', 'F3', 'S15', 'F11', 'S10P', 'F10bC', 'S1', 'S9gA', 'F1', 'S4', 'S9fA', 'S11bC'])],
               check=True, capture_output=True, cwd=_H, env=ENV)

def tx(s, dec=False):
    s = s or ''
    for a, b in (('&', r'\&'), ('%', r'\%'), ('#', r'\#')):
        s = s.replace(a, b)
    s = re.sub(r'([\w\-]+)\.(json|py)\b', lambda m: r'\texttt{' + m.group(1).replace('_', r'\_') + '.' + m.group(2) + '}', s)
    s = re.sub(r"([A-Za-zσταβκνφ]+'*)_([A-Za-z0-9]+(?:,[a-z]+)?)", lambda m: r'\ensuremath{' + m.group(1) + '_{' + m.group(2) + '}}', s)
    if dec:
        s = re.sub(r'(\d)\.(\d)', r'\1{,}\2', s)
    return s
UNI = r"""\usepackage{newunicodechar}
\newunicodechar{σ}{\ensuremath{\sigma}}\newunicodechar{τ}{\ensuremath{\tau}}\newunicodechar{κ}{\ensuremath{\kappa}}
\newunicodechar{ν}{\ensuremath{\nu}}\newunicodechar{φ}{\ensuremath{\phi}}\newunicodechar{√}{\ensuremath{\surd}}
\newunicodechar{≤}{\ensuremath{\le}}\newunicodechar{≥}{\ensuremath{\ge}}\newunicodechar{²}{\ensuremath{^2}}
\newunicodechar{³}{\ensuremath{^3}}\newunicodechar{⁴}{\ensuremath{^4}}\newunicodechar{÷}{\ensuremath{\div}}
\newunicodechar{−}{\ensuremath{-}}\newunicodechar{·}{\ensuremath{\cdot}}\newunicodechar{×}{\ensuremath{\times}}
\newunicodechar{→}{\ensuremath{\to}}\newunicodechar{″}{\ensuremath{''}}\newunicodechar{±}{\ensuremath{\pm}}
\newunicodechar{½}{\ensuremath{\tfrac12}}\newunicodechar{′}{\ensuremath{'}}
\renewcommand{\Autor}{Borrador (Claude); revisa F.~Allegri}
\tikzset{pz/.style={draw=acero,fill=acero!18,line width=0.5pt},pn/.style={draw=nueva!80!black,fill=nueva!35,line width=0.5pt},
 upn/.style={draw=black!60,fill=black!4,line width=0.4pt,dashed},ct/.style={<->,>=stealth,line width=0.3pt},
 fz/.style={->,>=stealth,line width=0.9pt,draw=blue!60!black},rx/.style={->,>=stealth,line width=0.9pt,draw=red!60!black}}"""

# ---------------------------------------------------------------- configuración final
FIJO = ['S1', 'K1', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S8b', 'S10', 'S10P', 'S15',
        'S9A', 'S9cA', 'S9dA', 'S9eA', 'S9fA', 'S9gA', 'S11A', 'S12A', 'F1', 'F3', 'F9', 'F11', 'F12', 'F5A', 'F6A', 'F10A']
DESL = ['S2', 'K2', 'S4b', 'S10b', 'S13b', 'S14', 'S9bC', 'S9cbC', 'S9ebC', 'S9fbC', 'S9gbC', 'S11bC', 'S12bC',
        'F2', 'F12b', 'F5bC', 'F6bC', 'F10bC']
REC = [K[i] for i in FIJO + DESL if i in K and K[i]['U'] > 0]
est_ = [c for c in REC if c['tipo'] != 'fatiga']; fat_ = [c for c in REC if c['tipo'] == 'fatiga']
cs, cf = max(est_, key=lambda c: c['U']), max(fat_, key=lambda c: c['U'])
Us, Uf = cs['U'], cf['U']
NOV = [c for c in REC if c['U'] > 1]
uF = max(K[i]['U'] for i in FIJO if i in K); uD = max(K[i]['U'] for i in DESL if i in K)
c = lambda i: K[i]
def eqv(i):
    return tx(K[i]['eq'], True)
def res(i, sh=None):
    k_ = K[i]
    s = f"Uso ISO {fm(k_['U'], 2)} — {estado(k_['U'])}"
    if k_['Uc'] is not None:
        s += f"; uso CIRSOC {fm(k_['Uc'], 2)}"
    if k_['FS']:
        s += f"; FS limpio {('$\\ge$' if k_['nu_cota'] and k_['tipo'] != 'fatiga' else '')}{fm(k_['FS'], 2)}"
    if sh:
        s += f"; Shigley $n={fm(SHp(sh)['n'], 2)}$"
    return f"\\par\\noindent\\fbox{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep-2\\fboxrule\\relax}}{{\\small {s}. Corrida {k_['fuente']}. {tx(k_['nota'], True)}}}}}\\par\\medskip "

# ---------------------------------------------------------------- esquemas TikZ (DCL)
DCL_APOYO = r"""
\begin{figure}[H]\centering
\begin{tikzpicture}[x=0.032cm,y=0.032cm]
\fill[acero!8] (-40,-40) rectangle (40,0); \draw[pz] (-40,-40)--(-40,0)--(40,0)--(40,-40); \draw[pz] (-33.65,-40)--(-33.65,0) (33.65,-40)--(33.65,0);
\draw[pn] (-47,0) rectangle (47,6.35);                 % asiento 94
\draw[pn] (-30.85,6.35) rectangle (-24.5,86.35);       % chapa vertical 80 (6,35)
\draw[pn] (-9.5,6.35) rectangle (10.5,12.7);           % calce 20
\fill[nueva!80!black] (-24.5,6.35)--(-19.5,6.35)--(-24.5,11.35)--cycle; \fill[nueva!80!black] (-30.85,6.35)--(-35.85,6.35)--(-30.85,11.35)--cycle;
\fill[nueva!80!black] (-47,0)--(-40,0)--(-40,-5)--cycle; \fill[nueva!80!black] (47,0)--(40,0)--(40,-5)--cycle;
\draw[upn] (-24.5,12.7) rectangle (-17.5,152.7); \draw[upn] (-17.5,12.7) rectangle (42.5,22.7); \draw[upn] (-17.5,142.7) rectangle (42.5,152.7);
\draw[line width=1.6pt,black!70] (-44,56.35)--(-8,56.35); \node[font=\scriptsize,left] at (-44,56.35) {bulón a 50};
\draw[fz] (75,45)--(-16,45) node[pos=0,right,font=\scriptsize]{$F_t$ (empuje)};
\draw[fz] (0.5,70)--(0.5,13.5); \node[font=\scriptsize,right] at (2,66) {$F_v$};
\draw[rx] (0,-75)--(0,-42); \node[font=\scriptsize,right,text=red!60!black] at (3,-70) {$N,V,M$ de RISA};
\draw[ct] (-47,-52)--(47,-52) node[midway,below,font=\scriptsize]{94};
\draw[ct] (-60,6.35)--(-60,86.35) node[midway,left,font=\scriptsize]{80};
\node[font=\scriptsize] at (20,100) {UPN 140};
\end{tikzpicture}
\caption{DCL del apoyo deslizante en corte transversal (STEP UCP Móvil del 10/12). El ala de la UPN apoya sobre el calce; el alma, contra la cara interior de la chapa vertical. El empuje $F_t$ entra por contacto; el retroceso, por el bulón. Debajo, los esfuerzos de la punta del poste que da RISA. Cotas en mm desde bordes de pieza.}\label{fig:dclapoyo}
\end{figure}"""
DCL_CHAPA = r"""
\begin{figure}[H]\centering
\begin{tikzpicture}[x=0.045cm,y=0.045cm]
\begin{scope}
\draw[pz] (-30,-6) rectangle (30,0); \draw[pn] (0,0) rectangle (6.35,80);
\foreach \y in {10,18,...,78} {\draw[fz,line width=0.5pt] (40,\y)--(7,\y);}
\draw (40,6.35)--(40,80); \node[right,font=\scriptsize] at (41,62) {$p=\dfrac{F_t}{L\,(80-6{,}35)}$};
\draw[rx] (-22,-12)--(-2,-12); \node[left,font=\scriptsize,text=red!60!black] at (-22,-12) {$V=F_t$};
\draw[rx] (-14,14) arc[start angle=150,end angle=-60,radius=10]; \node[left,font=\scriptsize,text=red!60!black] at (-16,18) {$M=F_t\,e_c$};
\draw[ct] (75,0)--(75,43.2) node[midway,right,font=\scriptsize]{$e_c=43{,}2$};
\node[font=\small\bfseries] at (10,92) {Empuje (contacto)};
\end{scope}
\begin{scope}[xshift=6.4cm]
\draw[pz] (-30,-6) rectangle (30,0); \draw[pn] (0,0) rectangle (6.35,80);
\draw[fz] (45,50)--(7,50) node[pos=0,above right,font=\scriptsize]{$F_t$ (bulón)};
\fill[black!70] (-6,47) rectangle (0,53);
\draw[rx] (-22,-12)--(-2,-12); \node[left,font=\scriptsize,text=red!60!black] at (-22,-12) {$V=F_t$};
\draw[rx] (-14,14) arc[start angle=150,end angle=-60,radius=10]; \node[left,font=\scriptsize,text=red!60!black] at (-16,18) {$M=F_t\,h_b$};
\draw[ct] (60,0)--(60,50) node[midway,right,font=\scriptsize]{$h_b=50$};
\node[font=\small\bfseries] at (10,92) {Retroceso (bulón)};
\end{scope}
\end{tikzpicture}
\caption{DCL de la chapa vertical como voladizo empotrado en el asiento, en los dos sentidos de $F_t$. Contacto repartido entre la cara del calce y el borde superior (S-U11); retroceso tomado por el bulón en tracción, a $h_b=50$ (STEP 10/12).}\label{fig:dclchapa}
\end{figure}"""
DCL_ASIENTO = r"""
\begin{figure}[H]\centering
\begin{tikzpicture}[x=0.05cm,y=0.05cm]
\draw[pn] (-47,0) rectangle (47,6.35);
\draw[pz] (-40,-30)--(-40,0) (-33.65,-30)--(-33.65,0) (33.65,-30)--(33.65,0) (40,-30)--(40,0);
\draw[pn] (-30.85,6.35) rectangle (-24.5,30);
\draw[fz] (0.5,40)--(0.5,7); \node[right,font=\scriptsize] at (1.5,36) {$q=F_v/180$ (sobre el calce)};
\draw[rx] (-36.8,-22)--(-36.8,-1); \draw[rx] (36.8,-22)--(36.8,-1);
\node[font=\scriptsize,text=red!60!black] at (0,-26) {apoyo en las paredes del poste, $L_s=73{,}65$ entre ejes};
\draw[ct] (-27.675,48)--(0.5,48) node[midway,above,font=\scriptsize]{$e_v=28{,}2$};
\end{tikzpicture}
\caption{DCL del asiento en corte transversal: el peso de la cinta llega por el calce a $e_v$ del plano medio de la chapa vertical (S-U14) y baja a las paredes del poste. Con esta resultante se arman la faja entre paredes (S9e), la flexión local de la pata horizontal (S9f) y la torsión de los voladizos (S9c).}\label{fig:dclasiento}
\end{figure}"""
FIGS = lambda f, cap, lab, w='0.92': f"\\begin{{figure}}[H]\\centering\\includegraphics[width={w}\\linewidth]{{fig/{f}}}\\caption{{{cap}}}\\label{{fig:{lab}}}\\end{{figure}}"

# ---------------------------------------------------------------- cuerpo
sh6 = SHp('SHF6bC'); f6 = FAT['F6bC']
body = r"""
% =====================================================================
\section{Cargas}
% =====================================================================
Corridas finales (D-67): RISA V19\_V2, 7 posiciones del carro con contrapeso 35~kN, y V19\_Roz, la posición RUEDA DER – CENTRO IZQUIERDO con el rozamiento cinta–puente de la ISO 5049-1 §3.2.5 ($\mu=0{,}25$, caso II) cargado en RISA. Los esfuerzos se toman tal como los reporta RISA (normas §6.8), sin modelos propios: \textbf{poste, filetes, cubrejuntas y pared del TS} con los esfuerzos de barra de cada poste (bloque 8, estaciones 1–2 en la base y 4–5 en el asiento) y de la TS (bloque 9); \textbf{asiento, chapa vertical y bulones} con la fuerza que la punta del poste ejerce sobre la cinta.

\textbf{Factores.} RISA ya trae el $\nu$ de la ISO 5049-1 (1,5 / 1,33 / 1,2 en los casos I / II / III). La ISO 5049-1 §5.3 define la tensión admisible como $\sigma_a=R_{p0,2}/\nu$; esta memoria compara el esfuerzo $\times\nu$ con $R_{p0,2}$ sin dividir, que es la misma desigualdad (D-65). Cada verificación usa \textbf{una sola combinación} (corrida, poste, LC) y se informa cuál; nunca se combinan máximos de combinaciones distintas. Fatiga: cargas del caso I sin $\nu$ (§7.1), es decir $\div1{,}5$.

\textbf{Sentido de $F_t$.} En los LC del caso I la fuerza transversal cambia de signo en los deslizantes: la UPN empuja la chapa vertical (contacto) o tira de ella (bulón en tracción). Como el sentido de empuje depende de qué lado de la cinta está la chapa, se calculan los dos y se informa el peor.

% =====================================================================
\section{Geometría final}
% =====================================================================
Medida de los STEP \textit{UCP – Fijo} y \textit{UCP – Movil} del 10/12 (20:59), con el eje del poste como origen:
\begin{itemize}[nosep]
\item Poste 80×80×6,35: 197,3 sobre la cara del TS en los deslizantes; 190,95 en los fijos (el asiento de ½″ queda a la misma altura).
\item Asiento 94 × 200 (6,35 en los deslizantes, ½″ en los fijos), centrado en el poste.
\item Chapa vertical 80 × 200, cara interior a 24,5 del eje (alma de la UPN), 6,35 en los deslizantes y ½″ en los fijos.
\item Calce 20 × 180 × 6,35 de $-10{,}5$ a $+9{,}5$ del eje: a 15 de la cara interior de la chapa, con filete 5 a los dos lados.
\item Bulones a 50 sobre el asiento ($1{,}5\,d$ bajo el borde superior): 1 M20 en colisa 22×50 en los deslizantes; 2 M20 a $\pm60$ en los fijos.
\item Cartelas G10 65×65×6,35 y cubrejuntas 50×150×6,35, sin cambios.
\end{itemize}
""" + DCL_APOYO + r"""

% =====================================================================
\section{Normas, método y lectura de las cláusulas}
% =====================================================================
Rige la ISO 5049-1:1994, releída el 10/12 para esta revisión: §3.2.5, §4 (t.4), §5.1–§5.3 (t.5, t.6), §5.4.3 (t.7), §6.1 (t.10), §6.2 (t.11), §6.3.1 (t.12, t.13), §6.3.2, §7.1, §7.2.1–§7.2.4 (t.18) y §7.3 (t.21). Control lado a lado: CIRSOC 301-2018 (D-66) y Shigley, \textit{Diseño en ingeniería mecánica}, 9.ª ed. en español (D-63), capítulos 6 y 9 leídos el 10/12: ec.~(6-8), (6-18), (6-19) y t.6-2, (6-20), (6-25), (6-26), (6-46), (6-54); t.9-2 a t.9-5 y §9-7. Material: IRAM-IAS U 500-503:2012 t.1, F-24: $R_{p0,2}=235\MPa$ ($e\le16$), $R_m=340$–$470\MPa$ ($3\le e\le100$). Electrodo E70: Shigley t.9-3, $S_{ut}=482$, $S_y=393\MPa$.

\textbf{Cómo se usa Shigley.} Como control, con cargas de servicio (esfuerzo de RISA $\div\nu$) y factor de seguridad $n$: metal base $n=S_y/\sigma$; filetes $\tau=\sqrt{\tau'^2+\tau''^2}$ con las propiedades de la t.9-2 y $n=0{,}577\,S_y/\tau$; fatiga a vida infinita con $S_e=k_ak_bk_ck_dk_eS'_e$, superficie ``como sale de la forja'' (§9-7), $K_{fs}=1{,}5$ (filete transversal, en la punta; t.9-5) sobre $\sigma_a$ y $\sigma_m$, y Goodman modificado (6-46). La ISO es más severa en fatiga porque su caso K4 ya incluye la muesca, los defectos y las tensiones residuales de una soldadura de calidad normal; Shigley no.

% =====================================================================
\section{Chapa vertical (gobierna)}
% =====================================================================
""" + DCL_CHAPA + FIGS('fig_dce.pdf', 'DCE de la chapa vertical por unidad de $F_t$: corte y momento en la altura. El momento en el pie es $F_t\\,e_c$ con el empuje y $F_t\\,h_b$ con el retroceso.', 'dce') + r"""
\subsection{Estática (S11)}
Voladizo empotrado en el asiento, ancho $L=200$:
\[ \sigma=\frac{M}{W}=\frac{F_t\,e_c}{L\,t^2/6}\qquad\text{(ISO 5049-1 §5.3: } \sigma\,\nu\le R_{p0,2}\text{)} \]
Deslizante: """ + eqv('S11bC') + res('S11bC', 'SH11bC') + r"""
Fijo: """ + eqv('S11A') + res('S11A', 'SH11A') + r"""
Shigley (deslizante): """ + tx(SHp('SH11bC')['eq'], True) + r""".

\subsection{Fatiga (F6): ISO 5049-1 §7}
\begin{enumerate}[nosep]
\item \textbf{Cargas} (§7.1): caso I, $F_t\div1{,}5$, todos los LC del caso I de cada poste.
\item \textbf{Tensión} en el pie de los filetes, en los dos sentidos: $\sigma=F_t\,e_c/W$ (empuje) y $\sigma=F_t\,h_b/W$ (retroceso), $W=L\,t^2/6$.
\item \textbf{Relación} $\kappa=\sigma_{min}/\sigma_{max}$ (§7.2.2) del mismo poste.
\item \textbf{Clase} C (§7.2.1, más de $6\times10^5$ ciclos; D-60). \textbf{Caso constructivo} 452 de la t.18: doble filete que une piezas sometidas a flexión y corte, grupo K4.
\item \textbf{Admisible} $\sigma_D$ de la t.21 (tracción, Fe 360) para ese $\kappa$; verifica si $|\sigma_{max}|\le\sigma_D$.
\end{enumerate}
Deslizante: """ + eqv('F6bC') + res('F6bC') + r"""
Fijo: """ + eqv('F6A') + res('F6A') + r"""
Shigley (deslizante, vida infinita): """ + tx(sh6['eq'], True) + r""". Con Shigley la chapa tiene margen ($n_f>3$); con la ISO, no. Rige la ISO.

""" + FIGS('fig_t21.pdf', 'ISO 5049-1 t.21 (clase C, Fe 360), curvas K3 y K4 relevadas, con los puntos verificados: cada símbolo es la $|\\sigma_{max}|$ de servicio del poste que gobierna, y la línea punteada llega a su $\\sigma_D$.', 't21') + r"""

% =====================================================================
\section{Asiento}
% =====================================================================
""" + DCL_ASIENTO + r"""
El asiento y la chapa vertical forman una sección en L de 200 sobre el poste (soldada en los dos rincones). Con la combinación de cada verificación:
\begin{itemize}[nosep]
\item Voladizo de 60 a flexión vertical (S9): $\sigma=\dfrac{q\,l^2/2}{S_L}$, $q=F_v/180$, $l=60$.
\item Torsión de cada voladizo (S9c): $T=\dfrac{|M_y|}{200}\,60+q\,60\,e_v$, $\tau=\dfrac{T\,t}{J}$, $J=\dfrac{(b+h)\,t^3}{3}$.
\item Momento longitudinal (S9d): $\sigma=\dfrac{|M_z|/2}{S_L}$ (mitad por lado, S-U12).
\item Faja entre las paredes del poste (S9e): $\sigma=\dfrac{6\,q\,e_v\,(L_s-e_v)}{L_s\,t^2}$.
\item Flexión local de la pata horizontal (S9f): $\sigma=\dfrac{6\,q\,e_v}{t^2}$.
\item Interacción con la misma combinación (S9g): $\sigma_{cp}=\sqrt{\sigma^2+3\tau^2}\le R_{p0,2}$ (ISO §5.3).
\end{itemize}
""" + ''.join(f"\\textbf{{{i}}} — {tx(K[i]['titulo'])}: {eqv(i)}{res(i)}\n" for i in ('S9fbC', 'S9ebC', 'S9cbC', 'S9gbC', 'S9fA', 'S9gA')) + r"""

% =====================================================================
\section{Soldaduras de la cabeza}
% =====================================================================
\subsection{Filetes chapa vertical–asiento (S12, F5)}
ISO 5049-1 §6.1: la tensión en la garganta por el par $F_t\,e_c$ con brazo $z=t+w_{ext}/3+w_{int}/3$, más el corte $F_t/(L\,(a_{ext}+a_{int}))$, combinadas con el valor de comparación del §6.1 contra la t.10 (filete, Fe 360: 113 / 127 / 141 MPa en I / II / III).
""" + ''.join(f"\\textbf{{{i}}} — {eqv(i)}{res(i, s)}\n" for i, s in (('S12bC', 'SH12bC'), ('S12A', 'SH12A'))) + r"""
Shigley (t.9-2, patrón 3: dos líneas de 200 separadas $t$): """ + tx(SHp('SH12bC')['eq'], True) + r""".

""" + ''.join(f"\\textbf{{{i}}} — {eqv(i)}{res(i, s)}\n" for i, s in (('F5bC', 'SHF5bC'), ('F5A', 'SHF5A'))) + r"""

\subsection{Filete asiento–poste (S10, S10P, F12)}
Grupo de líneas sobre el contorno del 80×80 (partes planas; en el fijo, 6 en todo el perímetro con las esquinas, D-69): $\sigma_w=\left(-\dfrac{N}{L_w}\pm\dfrac{M_y\,c}{I_w}\pm\dfrac{M_z\,c}{I_w}\right)\Big/a$, $\tau_w=\left(\dfrac{|V|}{L_w}+\dfrac{|T|\,r}{J_w}\right)\Big/a$; comparación $\sqrt{\sigma_w^2+2\tau_w^2}$ contra la t.10 (ISO §6.1).
""" + ''.join(f"\\textbf{{{i}}} — {tx(K[i]['titulo'])}: {eqv(i)}{res(i, s)}\n" for i, s in (('S10', 'SH10'), ('S10P', None), ('S10b', None), ('F12', None), ('F12b', None)) if i in K) + r"""
Shigley (t.9-2, patrón 6, rectángulo 80×80): """ + tx(SHp('SH10')['eq'], True) + r""".

% =====================================================================
\section{Bulones}
% =====================================================================
\textbf{Fijo: 2 M20 10.9 pretensados a $\pm60$} (ISO 5049-1 §6.3.1, §6.3.2, t.12 y t.13). Fuerza transmisible por rozamiento $T=(F-N)\,\mu\,n/\nu_T$ con $F=0{,}7\,R_{p0,2}\,A_s$, $\mu=0{,}30$ (t.12, superficies limpias), $n=1$ plano. La memoria usa el esfuerzo $\times\nu$ contra $\mu(F-N)$; como $\nu\ge\nu_T$ en los tres casos (1,5/1,33/1,2 contra 1,4/1,25/1,1), es más exigente que la norma. Fuerza por bulón: $R=\sqrt{(V_y/2)^2+(M_z/120)^2}$; tracción $N=|V_z|/2+|M_y|/(2\,h_b)$.
""" + f"{eqv('S15')}{res('S15')}" + r"""

\textbf{Deslizante: 1 M20 en colisa} (ISO 5049-1 §6.2, t.11). RISA libera la punta del poste deslizante: $M_z=0$ en todos los LC, así que el bulón solo toma el levantamiento y el retroceso de $F_t$.
""" + f"{eqv('S13b')}{res('S13b')}" + r"""

\textbf{Interpretación a revisar (§6.2.2).} La norma no tolera bulones no calibrados en uniones sometidas a fatiga. La I18-1 (04/12) lo aceptó porque el bulón no recibía carga cíclica. Con el retroceso de $F_t$ en los LC del caso I, el bulón sí recibe tracción alternada en servicio, de unos """ + fm(abs(min(f6['lo'], f6['hi']))*200*6.35**2/6/50/1e3, 2) + r"""~kN ($\approx$~""" + fm(abs(min(f6['lo'], f6['hi']))*200*6.35**2/6/50/245, 0) + r"""~MPa en el M20). Es despreciable para el bulón, pero la base de la I18-1 ya no se cumple al pie de la letra: decide el responsable.

% =====================================================================
\section{Poste, cartelas, cubrejuntas y TS}
% =====================================================================
""" + ''.join(f"\\textbf{{{i}}} — {tx(K[i]['titulo'])}. {eqv(i)} ({tx(K[i]['ref'])}){res(i)}\n" for i in ('S1', 'S2', 'K1', 'K2', 'S3', 'S4', 'S4b', 'S5', 'S6', 'S7', 'S8', 'S8b', 'S14', 'F1', 'F2', 'F3', 'F9', 'F11') if i in K) + r"""

% =====================================================================
\section{Sensibilidad y alternativas para F6}
% =====================================================================
La tensión de la chapa vertical es $\sigma\propto e/(L\,t^2)$ y el admisible de fatiga K4 clase C con $\kappa<0$ ronda los 30~MPa: por eso pequeños cambios de largo, de altura del contacto o del bulón mueven el uso entero.
""" + FIGS('fig_sens.pdf', 'Uso a fatiga F6 del deslizante en función del largo de la chapa vertical, para 6,35 con el bulón a 50 (STEP 10/12) y a 45, y para ½″.', 'sens') + r"""
\begin{enumerate}[nosep]
\item Bajar el bulón del deslizante de 50 a 45 sobre el asiento: uso $\approx0{,}95$; la arandela sigue librando el radio de la UPN (38,65 sobre el ala contra $\approx38{,}5$, S-U15).
\item Chapa vertical del deslizante de 220: uso $\approx0{,}93$.
\item Deslizante de ½″ con las mismas medidas: uso $\approx0{,}25$.
\end{enumerate}

% =====================================================================
\section{Control del relevamiento de las curvas de fatiga}
% =====================================================================
Las curvas K3 y K4 de la t.21 que usa el cálculo (\texttt{curvas\_iso5049\_t20\_t21.json}, S-025) se cotejaron contra la página escaneada de la norma (biblioteca, página 36): grilla calibrada en $\sigma=0$ y 200~MPa y en $\kappa=-1,0,+1$, lectura por columnas de píxeles fuera de las líneas de grilla y de los rótulos (\texttt{\_relevar\_t21.py}).
""" + FIGS('fig_relev.pdf', 'Curvas usadas en el cálculo y puntos leídos del escaneo de la t.21.', 'relev') + r"""
"""

# ---------------------------------------------------------------- portada, tablas, supuestos
P = dict(titulo='Unión cinta–puente (apoyos de la cinta)',
         subtitulo='Geometría final (STEP 10/12) · RISA V19\\_V2 y V19\\_Roz · ISO 5049-1 con CIRSOC 301 y Shigley de control · BORRADOR: a verificar',
         titulo_corto='Unión cinta–puente', rev='5', fecha='10 de diciembre de 2026',
         norma_base='ISO 5049-1:1994 (rige)',
         normas_compl='CIRSOC 301-2018, code check de RISA y Shigley 9.ª ed. (control)',
         origen_cargas='RISA V19\\_V2 (7 corridas, 35 kN) y V19\\_Roz (rozamiento)',
         origen_geometria='STEP UCP – Fijo y UCP – Movil, 10/12 20:59',
         scripts='\\texttt{calc.py}, \\texttt{figuras.py} y \\texttt{build.py} (carpeta \\texttt{rev-5})',
         objeto=('Verificar la unión entre la cinta (UPN 140) y el puente (TS 80×80×6,35) en los 22 apoyos con la geometría final de los STEP del 10/12, '
                 'con las corridas finales de RISA (V19\\_V2) y con el rozamiento cinta–puente corrido en RISA (V19\\_Roz). '
                 'Cada pieza con su diagrama de cuerpo libre, la fórmula, la cláusula, los valores y el resultado por la ISO 5049-1, con CIRSOC 301-2018 y Shigley al lado.'),
         fuera_alcance='la cinta y su larguero (tercero); el control con IDEA StatiCa (licencia pendiente); las distancias a borde de los agujeros (CIRSOC 301 J3.4, a leer).',
         recomendacion=(f"Con la geometría de los STEP del 10/12 todo verifica salvo la \\textbf{{fatiga de la chapa vertical del deslizante (F6), uso {fm(K['F6bC']['U'], 2)}}}: "
                        "el retroceso de $F_t$ lo toma el bulón a 50 del asiento. Se proponen tres correcciones (sección~\\ref{fig:sens}): bulón a 45 (0,95), chapa de 220 (0,93) o ½″ (0,25); decide el responsable. "
                        f"Resto: máximo estático {fm(Us, 2)} ({cs['id']}), fijo {fm(max(K[i]['U'] for i in FIJO if i in K), 2)}. A verificar hasta la revisión independiente."))
B = {}
B['CASOS'] = [fila('Deslizantes (20)', 'asiento 94×200 y chapa 80×200 de 6,35 (tubo 120); calce 20×180; 1 M20 en colisa a 50'),
              fila('Fijos (2, extremo H)', 'asiento 94×200 y chapa 80×200 de ½″; calce 20×180; 2 M20 pretensados a ±60, a 50'),
              fila('Común', 'poste 80×80×6,35; cartelas 65×65 y cubrejuntas 50×150 del tubo 120')]
B['RESUMEN_PORTADA'] = [fila('Verificación estática (máximo)', pct(Us), estado(Us)), fila('Fatiga (máximo, clase C)', pct(Uf), estado(Uf))]
B['REVISIONES'] = [fila('0–3', '5 al 9 de diciembre de 2026', 'Ver Rev. 4.'),
                   fila('4', '10 de diciembre de 2026', 'RISA V19\\_V2 y V19\\_Roz; opción C; 1 bulón en deslizantes (D-71); fijos de ½″ (D-72).'),
                   fila('5', P['fecha'], 'Geometría final de los STEP del 10/12 (asiento 94, chapa 80, calce 20×180 a 15 de la chapa, bulones a 50, poste del fijo 190,95). '
                        'Retroceso de $F_t$ por el bulón en la fatiga de la chapa vertical. W7 del fijo = 6. Control Shigley lado a lado. Curvas de fatiga cotejadas con el escaneo. Desarrollo completo con DCL y DCE.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§3.2.5; §4 t.4; §5.1–5.3 t.5–6; §5.4.3 t.7; §6.1 t.10; §6.2 t.11; §6.3 t.12–13; §7.1–7.3, t.18 y t.21 (clase C)', 'Rige'),
                     fila('CIRSOC 301-2018', 'F.1 ($\\phi_b=0{,}90$), F.11.1, t.J.2.5 ($\\phi=0{,}60$)', 'Control (D-66)'),
                     fila('AISC 360-22 (code check de RISA)', 'cap. H', 'Control de barras (D-68)'),
                     fila('Shigley 9.ª ed.', 'cap. 6: (6-8), (6-18)–(6-20), (6-25), (6-26), (6-46), (6-54), t.6-2; cap. 9: t.9-2 a t.9-5, §9-7', 'Control (D-63)'),
                     fila('CIRSOC 302-2005', 'cap. 8', 'Pared del TS'),
                     fila('IRAM-IAS U 500-503:2012', 't.1: F-24, $R_{p0,2}=235$, $R_m=340$–$470\\MPa$', 'Material')]
B['INTERPRETACIONES'] = ['\\item Factores: esfuerzo $\\times\\nu$ contra $R_{p0,2}$ (equivale a $\\sigma\\le R_{p0,2}/\\nu$ del §5.3). — D-65, D-66.',
                         '\\item Bulones pretensados: $\\nu$ de las cargas en lugar de $\\nu_T$ de la t.13 (más exigente). — Criterio de esta memoria.',
                         '\\item Bulón no calibrado del deslizante en una unión con fatiga (§6.2.2): I18-1 (04/12) se apoyaba en que no hay carga cíclica; con el retroceso de $F_t$ sí la hay, chica. — \\textbf{A decidir por el responsable}.',
                         '\\item Fatiga en clase C (§7.2.1). — D-60.',
                         '\\item Contacto UPN–chapa repartido (S-U11) y peso en el centro del calce (S-U14). — Supuestos.']
B['TABLA_DATOS'] = [fila('Acero (F-24)', '$R_{p0,2}=235$, $R_m\\ge340\\MPa$', 'IRAM-IAS U 500-503:2012 t.1'),
                    fila('Electrodo E70', '$S_{ut}=482$, $S_y=393\\MPa$; $F_{EXX}=480$', 'Shigley t.9-3; S-U09 cerrado'),
                    fila('Contacto UPN–chapa', f"$e_c={fm(geo['e_c'], 1)}$ sobre el asiento", 'de la cara del calce (6,35) al borde (80)'),
                    fila('Bulones', f"$h_b={fm(geo['h_b'], 0)}$ sobre el asiento", 'STEP 10/12'),
                    fila('Peso de la cinta, fijo / deslizante', f"$F_v={fm(D['Fv']['fijo']/1e3, 1)}$ / ${fm(D['Fv']['desl']/1e3, 1)}\\kN$ (×$\\nu$)", 'RISA V19\\_V2'),
                    fila('Empuje transversal, fijo / deslizante', f"$F_t={fm(D['Ft']['fijo']/1e3, 2)}$ / ${fm(D['Ft']['desl']/1e3, 2)}\\kN$ (×$\\nu$)", 'RISA V19\\_V2')]
def _fr(c_):
    shid = {'S11bC': 'SH11bC', 'S11A': 'SH11A', 'S12bC': 'SH12bC', 'S12A': 'SH12A', 'S10': 'SH10', 'F6bC': 'SHF6bC', 'F6A': 'SHF6A', 'F5bC': 'SHF5bC', 'F5A': 'SHF5A'}.get(c_['id'])
    return fila(f"{{\\footnotesize {c_['id']}}}", f"{{\\footnotesize {tx(c_['titulo'])}: ISO {pct(c_['U'])}" + (f"; Shigley $n={fm(SHp(shid)['n'], 1)}$" if shid else '') + "}",
                f"{{\\footnotesize {estado(c_['U'])}}}")
B['TABLA_RESUMEN'] = [_fr(c_) for c_ in sorted(REC, key=lambda c_: -c_['U'])]
B['PENDIENTES'] = ['\\item \\textbf{F6 del deslizante (uso ' + fm(K['F6bC']['U'], 2) + ')}: elegir bulón a 45, chapa de 220 o ½″.',
                   '\\item §6.2.2: confirmar el bulón no calibrado del deslizante con la tracción alternada del retroceso.',
                   '\\item Distancias a borde de los agujeros (30 al borde superior, 40 a los extremos): leer CIRSOC 301-2018 J3.4.',
                   '\\item Holgura arandela–radio de la UPN (S-U15): medir en el CAD.',
                   '\\item Control con IDEA StatiCa del fijo cuando vuelva la licencia.',
                   '\\item Revisión independiente de esta revisión y del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{\\_genera\\_calc.py} y \\texttt{\\_shigley\\_block.py}: arman \\texttt{calc.py} de la Rev.~5 desde la Rev.~4 (cambios trazables).',
                '\\item \\texttt{calc.py}: todas las verificaciones (\\texttt{checks\\_v5.json}; con \\texttt{DATOS=V19\\_Roz}, \\texttt{checks\\_v5\\_roz.json}).',
                '\\item \\texttt{\\_relevar\\_t21.py}: control del relevamiento de la t.21. \\texttt{figuras.py}: figuras. \\texttt{build.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados', 'Hecho (RISA V19\\_V2 y V19\\_Roz; STEP 10/12)'),
                  fila('Cláusulas leídas en la sesión', 'Hecho, 10/12 (ISO 5049-1, Shigley 9.ª ed., IRAM-IAS U 500-503)'),
                  fila('Unidades', 'Hecho'), fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho'),
                  fila('Revisión independiente', 'Pendiente'), fila('Registro de supuestos', 'Hecho')]
SUP = [dict(id='S-025', dato='Curvas de fatiga t.21 (clase C)', valor='relevadas; K4 dif. ≤ 0,9 MPa, K3 ≤ 5,2', fuente='ISO 5049-1 t.21, cotejo 10/12', impacto='fatiga', estado='a verificar'),
       dict(id='S-027', dato='Espesor de arandela-placa', valor='8 mm', fuente='AISC 360-22 J3.2 (secundaria)', impacto='S14', estado='a verificar'),
       dict(id='S-U01', dato='Casos constructivos de la t.18', valor='452 (K4) chapa y asiento–poste; 331, 342, 345 (K3)', fuente='t.18 leída el 10/12', impacto='fatiga', estado='a verificar'),
       dict(id='S-U04', dato='Carga del asiento', valor='uniforme en los 180 del calce', fuente='criterio', impacto='S9', estado='a verificar'),
       dict(id='S-U11', dato='Contacto UPN–chapa vertical', valor='repartido de 6,35 a 80', fuente='criterio', impacto='S11, S12, F5, F6, F10', estado='a verificar'),
       dict(id='S-U12', dato='Reparto de $M_z$ entre voladizos', valor='mitad por lado', fuente='criterio', impacto='S9c, S9d, S9g', estado='a verificar'),
       dict(id='S-U14', dato='Posición del peso sobre el calce', valor='centro del calce: $e_v=28{,}2$ (desl.), 31,35 (fijo)', fuente='STEP 10/12', impacto='S9*', estado='a verificar'),
       dict(id='S-U15', dato='Holgura arandela–radio de la UPN', valor='38,65 contra ≈38,5', fuente='catálogo UPN 140', impacto='montaje', estado='a verificar'),
       dict(id='S-U16', dato='Retroceso de $F_t$', valor='por el bulón, a 50 del asiento', fuente='STEP 10/12', impacto='F5, F6, F10', estado='a verificar')]

build(str(_H), 'memoria-union-cinta-puente-rev5', P, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP, extra_preamble=UNI)
print('estática', Us, cs['id'], '| fatiga', Uf, cf['id'], '| fijo', uF, '| desl', uD, '| no verifican', [c_['id'] for c_ in NOV])
