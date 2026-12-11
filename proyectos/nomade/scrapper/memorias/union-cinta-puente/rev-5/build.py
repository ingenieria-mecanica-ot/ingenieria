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
    return dict(r, fuente='V19\\_Roz', titulo=r['titulo'].replace('V19_Roz', 'V19\\_Roz'), nota=r['nota'].replace('RISA V19_Roz', 'RISA V19\\_Roz').replace('RISA V2', 'RISA V19\\_Roz').replace(' Sin rozamiento cinta–puente (D-61).', ''))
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
        s = re.sub(r'§(\d+)\.(\d+)(?:\.(\d+))?', lambda m_: '§' + m_.group(0)[1:].replace('.', '\u2024'), s)
        s = re.sub(r'(\d)\.(\d)', r'\1{,}\2', s)
    return s.replace('\u2024', '.')
UNI = r"""\usepackage{newunicodechar}
\newunicodechar{π}{\ensuremath{\pi}}\newunicodechar{σ}{\ensuremath{\sigma}}\newunicodechar{τ}{\ensuremath{\tau}}\newunicodechar{κ}{\ensuremath{\kappa}}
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
    s = f"Uso {'CIRSOC 302 (sin φ)' if k_['ref'].startswith('CIRSOC') else 'ISO'} {fm(k_['U'], 2)} — {estado(k_['U'])}"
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
\includegraphics[page=1,width=0.78\linewidth]{dcl-union-cinta-puente.pdf}
\caption{DCL del apoyo deslizante en corte transversal (STEP UCP Móvil del 10/12 con las chapas de ½″ de D-75; formato plano, shigley-tikz). El ala de la UPN apoya sobre el calce; el alma, contra la cara interior de la chapa vertical. El empuje $F_t$ entra por contacto; el retroceso, por el bulón. Debajo, los esfuerzos de la punta del poste que da RISA. Cotas en mm desde bordes de pieza.}\label{fig:dclapoyo}
\end{figure}"""
DCL_CHAPA = r"""
\begin{figure}[H]\centering
\includegraphics[page=2,width=0.95\linewidth]{dcl-union-cinta-puente.pdf}
\caption{DCL de la chapa vertical de ½″ (D-75) como voladizo empotrado en el asiento, en los dos sentidos de $F_t$. Contacto repartido entre la cara del calce y el borde superior (S-U11); retroceso tomado por el bulón en tracción, a $h_b=50$ (STEP 10/12).}\label{fig:dclchapa}
\end{figure}"""
DCL_ASIENTO = r"""
\begin{figure}[H]\centering
\includegraphics[page=3,width=0.72\linewidth]{dcl-union-cinta-puente.pdf}
\caption{DCL del asiento de ½″ (D-75) en corte transversal (x del dibujo = $-z$ del STEP; el calce va de $z=-10{,}5$ a $+9{,}5$ y la chapa de 24,5 a 37,2): el peso de la cinta llega por el calce a $e_v$ del plano medio de la chapa vertical (S-U14) y baja a las paredes del poste. Con esta resultante se arman la faja entre paredes (S9e), la flexión local de la pata horizontal (S9f) y la torsión de los voladizos (S9c).}\label{fig:dclasiento}
\end{figure}"""
FIGS = lambda f, cap, lab, w='0.92': f"\\begin{{figure}}[H]\\centering\\includegraphics[width={w}\\linewidth]{{fig/{f}}}\\caption{{{cap}}}\\label{{fig:{lab}}}\\end{{figure}}"

def _u(c_, b_, borde):
    return fm(next(r['U'] for r in D['SENS'] if r['caso'] == c_ and r['b'] == b_ and (r['e'] > 79) == borde), 2)
TABLA_SENS = (r"\begin{center}\small\begin{tabular}{@{}lcccc@{}}\toprule Chapa vertical del deslizante & $b=200$, repartido & $b=180$, repartido & $b=137$, repartido & $b=137$, en el borde\\\midrule" + "\n"
              + "\n".join(f"{c_} & {_u(c_, 200, False)} & {_u(c_, 180, False)} & {_u(c_, 137, False)} & {_u(c_, 137, True)}\\\\" for c_ in ('6,35 filete (452, K4)', '6,35 bisel en K (352, K3)', '½″ filete (452, K4)'))
              + "\n\\bottomrule\\end{tabular}\\end{center}")
# ---------------------------------------------------------------- cuerpo
sh6 = SHp('SHF6bC'); f6 = FAT['F6bC']
body = r"""
% =====================================================================
\section{Cargas}
% =====================================================================
Corridas finales (D-67): RISA V19\_V2, 7 posiciones del carro con contrapeso 35~kN, y V19\_Roz, con el rozamiento cinta–puente de la ISO 5049-1 §3.2.5 ($\mu=0{,}25$, caso II; BLC 41 con $F=0{,}25\,(N+|F_t|)$ en cada poste deslizante, sumado con $+1{,}33$ en las 36 combinaciones de caso II, LC 18–53, y con $-1{,}33$ en sus copias, LC 97–132). En cada poste, $N$ y $|F_t|$ son los máximos de servicio de esa posición en LC 94–96 (pueden venir de combinaciones distintas) y $F$ se aplica igual en todas las combinaciones del caso II: es una cota de la fuerza de rozamiento, no la de cada combinación (SUPUESTO S-U21, a confirmar por el responsable). El caso se cargó en RISA en las 7 posiciones (6 corridas del 10/12, 19:12–19:27, y RUEDA DER – CENTRO IZQUIERDO del 11/12, 09:33; modelos generados con \texttt{generar\_r3d\_roz.py} y abiertos, controlados y resueltos en RISA por el responsable). Con las 7, la combinación que gobierna el fijo es M308, LC 115, RUEDA DER – CENTRO IZQUIERDO. Los esfuerzos se toman tal como los reporta RISA (normas §6.8), sin modelos propios: \textbf{poste, filetes, cubrejuntas y pared del TS} con los esfuerzos de barra de cada poste (bloque 8, estaciones 1–2 en la base y 4–5 en el asiento) y de la TS (bloque 9); \textbf{asiento, chapa vertical y bulones} con la fuerza que la punta del poste ejerce sobre la cinta.

\textbf{Factores.} RISA ya trae el $\nu$ de la ISO 5049-1 (1,5 / 1,33 / 1,2 en los casos I / II / III). La ISO 5049-1 §5.3 define la tensión admisible como $\sigma_a=R_{p0,2}/\nu$; esta memoria compara el esfuerzo $\times\nu$ con $R_{p0,2}$ sin dividir, que es la misma desigualdad (D-65). Cada verificación usa \textbf{una sola combinación} (corrida, poste, LC) y se informa cuál; nunca se combinan máximos de combinaciones distintas. Fatiga: cargas del caso I sin $\nu$ (§7.1), es decir $\div1{,}5$.

\textbf{Sentido de $F_t$.} En los LC del caso I la fuerza transversal cambia de signo en los deslizantes: la UPN empuja la chapa vertical (contacto) o tira de ella (bulón en tracción). Como el sentido de empuje depende de qué lado de la cinta está la chapa, se calculan los dos y se informa el peor.

% =====================================================================
\section{Geometría final}
% =====================================================================
Medida de los STEP \textit{UCP – Fijo} y \textit{UCP – Movil} del 10/12 (20:59), con el eje del poste como origen:
\begin{itemize}[nosep]
\item Poste 80×80×6,35: 190,95 sobre la cara del TS en los 22 apoyos (D-75). El modelo de RISA tiene los deslizantes de 197,3: 6,35 mm de diferencia en la altura de la punta (S-U18).
\item Asiento 94 × 200 × ½″ en los 22 apoyos (D-75), centrado en el poste, chapa láser.
\item Chapa vertical 80 × 200 × ½″ en los 22 apoyos (D-75), cara interior a 24,5 del eje (alma de la UPN), chapa láser.
\item Calce 20 × 180 × 6,35 de $-10{,}5$ a $+9{,}5$ del eje: a 15 de la cara interior de la chapa, con filete 5 a los dos lados.
\item Bulones a 50 sobre el asiento ($1{,}5\,d$ bajo el borde superior): 1 M20 en colisa 22×50 en los deslizantes; 2 M20 a $\pm60$ en los fijos.
\item Cartelas G10 de 65×65×6,35 con despunte 10×10 y chaflán 32,5 (STEP, pieza 10.03.01.02): filetes de 55 contra el TS y el poste; cubrejuntas 50×150×6,35.
\end{itemize}
""" + DCL_APOYO + r"""

% =====================================================================
\section{Normas, método y lectura de las cláusulas}
% =====================================================================
Rige la ISO 5049-1:1994, releída el 10/12 para esta revisión: §3.2.5, §4 (t.4), §5.1–§5.3 (t.5, t.6), §5.4.3 (t.7), §6.1 (t.10), §6.2 (t.11), §6.3.1 (t.12, t.13), §6.3.2, §7.1, §7.2.1–§7.2.4 (t.18) y §7.3 (t.21). Control lado a lado: CIRSOC 301-2018 (D-66) y Shigley, \textit{Diseño en ingeniería mecánica}, 9.ª ed. en español (D-63), capítulos 6 y 9 leídos el 10/12: ec.~(6-8), (6-18), (6-19) y t.6-2, (6-20), (6-25), (6-26), (6-46), (6-54); t.9-2 a t.9-5 y §9-7. Material: IRAM-IAS U 500-503:2012 t.1, F-24: $R_{p0,2}=235\MPa$ ($e\le16$), $R_m=340$–$470\MPa$ ($3\le e\le100$). Electrodo E70: Shigley t.9-3, $S_{ut}=482$, $S_y=393\MPa$.

\textbf{Cómo se usa Shigley.} Como control, con cargas de servicio (esfuerzo de RISA $\div\nu$) y factor de seguridad $n$: metal base $n=S_y/\sigma$; filetes $\tau=\sqrt{\tau'^2+\tau''^2}$ con las propiedades de la t.9-2 y $n=0{,}577\,S_y/\tau$; fatiga a vida infinita con $S_e=k_ak_bk_ck_dk_eS'_e$, superficie ``como sale de la forja'' (§9-7), $K_{fs}=2{,}0$ (t.9-5, «a tope en T, con esquinas agudas»: la unión chapa–asiento es una T; el 1,5 de «filete transversal, en la punta» daría menos, del lado inseguro) sobre $\sigma_a$ y $\sigma_m$, y Goodman modificado (6-46). La ISO es más severa en fatiga porque su caso K4 ya incluye la muesca, los defectos y las tensiones residuales de una soldadura de calidad normal; Shigley no.

% =====================================================================
\section{Chapa vertical}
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
\item Momento longitudinal (S9d), por equilibrio: el $M_z$ entra por el par de bulones a $\pm60$ ($F_b=|M_z|/120$) y cada fuerza carga un voladizo a 20 de la cara del poste: $\sigma=\dfrac{F_b\cdot20}{S_L}=\dfrac{|M_z|}{6\,S_L}$ (en el deslizante $M_z=0$).
\item Faja entre las paredes del poste (S9e): $\sigma=\dfrac{6\,q\,e_v\,(L_s-e_v)}{L_s\,t^2}$.
\item Flexión local de la pata horizontal (S9f): $\sigma=\dfrac{6\,q\,e_v}{t^2}$.
\item Interacción con la misma combinación (S9g): $\sigma_{cp}=\sqrt{\sigma^2+3\tau^2}\le R_{p0,2}$ (ISO §5.3).
\end{itemize}
""" + ''.join(f"\\textbf{{{i}}} — {tx(K[i]['titulo'])}: {eqv(i)}{res(i)}\n" for i in ('S9fbC', 'S9ebC', 'S9cbC', 'S9gbC', 'S9fA', 'S9gA')) + r"""

% =====================================================================
\section{Soldaduras de la cabeza}
% =====================================================================
\subsection{Filetes chapa vertical–asiento (S12, F5)}
ISO 5049-1 §6.1: la tensión en la garganta por el par $F_t\,\max(e_c,h_b)$ con brazo $z=t+w_{ext}/3+w_{int}/3$, más el corte $F_t/(L\,(a_{ext}+a_{int}))$, combinadas con el valor de comparación del §6.1 contra la t.10 (filete, Fe 360: 113 / 127 / 141 MPa en I / II / III).
""" + ''.join(f"\\textbf{{{i}}} — {eqv(i)}{res(i, s)}\n" for i, s in (('S12bC', 'SH12bC'), ('S12A', 'SH12A'))) + r"""
Shigley (t.9-2, patrón 3: dos líneas de 200 separadas $t$): """ + tx(SHp('SH12bC')['eq'], True) + r""".

""" + ''.join(f"\\textbf{{{i}}} — {eqv(i)}{res(i, s)}\n" for i, s in (('F5bC', 'SHF5bC'), ('F5A', 'SHF5A'))) + r"""

\subsection{Filete asiento–poste (S10, S10P, F12)}

\begin{figure}[H]\centering
\includegraphics[page=4,width=0.78\linewidth]{dcl-union-cinta-puente.pdf}
\caption{Filete asiento–poste del fijo (W6) en planta: contorno del poste 80×80 con el filete de 6 en todo el perímetro (D-69) y la distribución lineal de $\sigma_w$ por $M_y$ y $M_z$, más $N$.}\label{fig:w6}
\end{figure}
Grupo de líneas sobre el contorno del 80×80 (partes planas; en el fijo, 6 en todo el perímetro con las esquinas, D-69): $\sigma_w=\left(-\dfrac{N}{L_w}\pm\dfrac{M_y\,c}{I_w}\pm\dfrac{M_z\,c}{I_w}\right)\Big/a$, $\tau_w=\left(\dfrac{|V|}{L_w}+\dfrac{|T|\,r}{J_w}\right)\Big/a$; comparación $\sqrt{\sigma_w^2+2\tau_w^2}$ contra la t.10 (ISO §6.1).
""" + ''.join(f"\\textbf{{{i}}} — {tx(K[i]['titulo'])}: {eqv(i)}{res(i, s)}\n" for i, s in (('S10', 'SH10'), ('S10P', None), ('S10b', None), ('F12', None), ('F12b', None)) if i in K) + r"""
Shigley (t.9-2, patrón 6, rectángulo 80×80): """ + tx(SHp('SH10')['eq'], True) + r""".

% =====================================================================
\section{Deslizante adoptado: grapa abulonada (D-85)}
% =====================================================================
Pedido del responsable (11/12): simplificar el deslizante. El bulón sin pretensar que atraviesa chapa y alma choca con ISO 5049-1 §6.2.2 y CIRSOC 301 J.3.1(b) (fatiga y vibración). Propuesta: sacar ese bulón y retener la UPN con una grapa de ½″ (78×64, de 20 a 98 del eje del poste) soldada a un suplemento de ¾″ (60,5×80, de 37,5 a 98) con 2 filetes 5 (W10, una sola pieza para que no giren entre sí) sobre el asiento ampliado a 148 (de −50 a +98), medidas del STEP «UCP - Movil» del 11/12 con el borde exterior a 1,5\\,d del agujero (Shigley §8-12; criterio del responsable), todo apretado por el bulón pretensado; el retroceso pasa del suplemento al asiento por rozamiento (Fede, 11/12), con 1 M20 HV 10.9 pretensado, el mismo juego que los fijos (§6.3). La grapa pasa 17,5 sobre el ala inferior (levantamiento) con 3,9 de luz bajo la arista interior de la nariz, porque la cara interior del ala tiene pendiente 8\\,\\% (IRAM-IAS U 500-509-2: UPN 140 con 7,6 en la punta y 12,4 junto al alma) y el suplemento queda a 2 de la punta del ala (retroceso). Bulón M20×75 HV a 68 del eje del poste (4,5 de la arandela de la tuerca al pie de W6). La cinta se monta desde arriba; después la grapa (soldada al suplemento) se coloca deslizándola en horizontal desde adentro de la cinta, porque por arriba la tapa el ala superior de la UPN. \textbf{Adoptada por el responsable (D-85, 11/12).} La opción A (bulón sin pretensar por el alma, D-76 y D-82) se descartó: ISO 5049-1 §6.2.2, CIRSOC 301 J.1.10(d) y J.3.1(a), y Rec. CIRSOC 305 Com. C 4.1/C 4.2 no admiten bulones sin pretensar en uniones con fatiga y vibración; la FEM 2.131/2.132 no se aplica (D-86). Las verificaciones S13, S13b, S13t y S14 de las secciones anteriores corresponden a la opción A y quedan como antecedente. Supuestos de la opción B: S-U22 (caras sin pintura, G3), S-U23 (bulonería y largo, cerrado con la Rec. CIRSOC 305, Comentarios), S-U25 (pintura del alma de la UPN en los fijos, cerrado con D-88), S-U24 (luz tuerca–W6, cerrado con el STEP) y S-U06 (UPN de F-24, Fede 11/12). G2 y G3 se verifican al pie de la letra de la ISO §6.3.1–6.3.2 con $F_{up}$ y $F_t$ de la misma combinación y sin $\\nu$ ($N_a$ con $\\varphi$ de la t.15 para $l_g/d=2{,}62$); el barrido de rosca queda cubierto por la ISO §6.3.1 en el caso normal $\\sigma_F=0{,}7\\,R_{p0,2}$ con tuerca de la misma familia. G11 (aplastamiento, CIRSOC 301 J.3.10) es el control CIRSOC; en las flexiones de chapa el control CIRSOC F.11.1 ($M_n=F_yZ\\le1{,}5M_y$, $\\phi=0{,}9$) da usos 0,74 veces los de la ISO.
\begin{figure}[H]\centering
\includegraphics[width=\linewidth]{grapa-union-cinta-puente.pdf}
\caption{HOY (bulón por el alma, sin pretensar) y PROPUESTA (grapa abulonada pretensada), corte transversal, formato plano.}\label{fig:grapa}
\end{figure}
""" + ''.join(f"\\textbf{{{c_['id']}}} — {tx(c_['titulo'])}: {tx(c_['eq'], True)} ({tx(c_['ref'])}). Uso {fm(c_['U'], 2)}. {tx(c_.get('nota',''))}\\par\n" for c_ in json.load(open(_H / 'grapa.json', encoding='utf-8'))['checks']) + r"""

% =====================================================================
\section{Bulones}
% =====================================================================

\begin{figure}[H]\centering
\includegraphics[page=5,width=0.8\linewidth]{dcl-union-cinta-puente.pdf}
\caption{Bulones del fijo: chapa vertical de frente. Cada bulón toma $V_y/2$ a lo largo de la cinta y $M_z/120$ del par de la punta del poste (bulones a $\pm60$, a 50 del asiento).}\label{fig:bulones}
\end{figure}
\textbf{Fijo: 2 M20 10.9 pretensados a $\pm60$} (ISO 5049-1 §6.3.1, §6.3.2, t.12 y t.13). Al pie de la letra: fuerza transmisible por rozamiento $T_a=(F-N_a)\,\mu\,n/\nu_T$ con $F=0{,}7\,R_{p0,2}\,A_s$, $\mu=0{,}30$ (t.12, superficies limpias), $n=1$ plano, $\nu_T$ de la t.13 (1,4 / 1,25 / 1,1), y la tracción adicional admisible $N_a=0{,}12\,R_{p0,2}\,A_s/(\nu_a\,\varphi)$ con $\varphi=0{,}40$ (t.15, $l_g/d\approx1{,}4$: 12,7 + 7 del alma + 2 arandelas de 4, SUPUESTO S-U20). Se compara la fuerza de servicio por bulón $R/\nu$ con $T_a$ y $N/\nu$ con $N_a$. Fuerza por bulón: $R=\sqrt{(V_y/2)^2+(M_z/120)^2}$; tracción $N=|V_z|/2+|M_y|/(2\,h_b)$.
""" + f"{eqv('S15')}{res('S15')}" + r"""

\textbf{Deslizante: 1 M20 en colisa} (ISO 5049-1 §6.2, t.11). RISA libera la punta del poste deslizante: $M_z=0$ en todos los LC, así que el bulón solo toma el levantamiento y el retroceso de $F_t$.
""" + f"{eqv('S13b')}{res('S13b')}" + f"{eqv('S13t')}{res('S13t')}" + r"\textbf{Estado por norma: interpretación aceptada (D-76, §6.2.2, ver abajo).}" + r"""

\textbf{Interpretación aceptada por el responsable (§6.2.2, D-76, 10/12).} La norma no tolera bulones no calibrados en uniones sometidas a fatiga. Con el retroceso de $F_t$ en los LC del caso I el bulón recibe tracción alternada en servicio, de hasta """ + fm(max(abs(f6['hi']), abs(f6['lo']))*200*12.7**2/6/50/1e3, 2) + r"""~kN ($\approx$~""" + fm(max(abs(f6['hi']), abs(f6['lo']))*200*12.7**2/6/50/245, 1) + r"""~MPa en el M20; S13t verifica la tracción de diseño). Pretensarlo lo convertiría en fijo, y la corrida V19\_V2\_Fijo muestra que fijar los 22 apoyos lleva el larguero de la cinta a 3,29: el responsable acepta el bulón sin pretensar (D-76).

\textbf{Agujeros: tamaño, separación y distancias a borde} (CIRSOC 301-2018 J.3.2–J.3.5, leídas el 10/12; la ISO 5049-1 no las regula).
\begin{center}\small\begin{tabular}{@{}lllll@{}}\toprule
Agujero & Exigencia & Valor exigido & STEP 10/12 & Estado\\\midrule
Fijo, Ø22 (M20) & t.J.3.3, normal & 22 & 22 & \cumple\\
Fijo, separación & J.3.3, $3d$ & 60 & 120 & \cumple\\
Fijo, al borde superior & t.J.3.4, borde cortado térmicamente & 26 & 30 & \cumple\\
Fijo, a los extremos & t.J.3.4 & 26 & 40 & \cumple\\
Deslizante, colisa 22×50 & t.J.3.3, ovalado largo M20 & 22×50 & 22×50 & \cumple\\
Deslizante, al borde superior & t.J.3.4 + t.J.3.5 ($C_2=0$, eje paralelo al borde) & 26 & 30 & \cumple\\
Deslizante, a los extremos & t.J.3.4 + t.J.3.5 ($C_2=0{,}75d=15$, eje perpendicular) & 41 & 100 & \cumple\\
Arandela-placa sobre la colisa & J.3.2, $\ge8$ de grado estructural, cubre el óvalo & 8 & 8 (80×40) & \cumple\\
\bottomrule\end{tabular}\end{center}
Bordes cortados térmicamente (láser, D-84): la t.J.3.4 pide 26 y el borde superior (30) cumple; con bordes cizallados pediría 34. El uso de ovalados largos lo aprueba el responsable (J.3.2); solo en una de las partes unidas (la chapa vertical) y, si la unión es de tipo aplastamiento (bulón sin pretensar), con la dimensión mayor normal a la fuerza: el levantamiento es vertical y la colisa horizontal (cumple); $F_t$ tracciona el bulón (no lo corta).

% =====================================================================
\section{Poste, cartelas, cubrejuntas y TS}
% =====================================================================
""" + ''.join(f"\\textbf{{{i}}} — {tx(K[i]['titulo'])}. {eqv(i)} ({tx(K[i]['ref'])}){res(i)}\n" for i in ('S1', 'S2', 'K1', 'K2', 'S3', 'S4', 'S4b', 'S5', 'S6', 'S7', 'S8', 'S8b', 'S14', 'F1', 'F2', 'F3', 'F9', 'F11') if i in K) + r"""

% =====================================================================
\section{Sensibilidad y alternativas para F6}
% =====================================================================
La tensión de la chapa vertical es $\sigma\propto e/(b\,t^2)$ y el admisible de fatiga K4 clase C con $\kappa<0$ ronda los 30~MPa. La revisión independiente señaló dos datos que el cálculo no puede fijar y que mueven F6: \textbf{el ancho efectivo $b$} con que la chapa toma el retroceso, que entra por un solo bulón y su arandela-placa de 80 (S-U17: el cálculo usa $b=200$; abriendo a 45° desde la arandela-placa resulta $\approx180$, y desde la arandela del bulón $\approx137$), y \textbf{la posición del contacto} en el empuje (S-U11: repartido o en el borde superior, brazo 80). Con esta tabla el responsable eligió ½″ en los deslizantes (D-75): es la única opción que verifica en todo el rango, sin depender de S-U11 ni de S-U17.
""" + FIGS('fig_sens.pdf', 'Uso a fatiga F6 del deslizante según el largo (ancho efectivo) $L$ de la chapa vertical: 6,35 con el bulón a 50 (STEP 10/12) y a 45, descartadas, y ½″ (adoptada, D-75). Escalado de la tensión de calc.py con $\\sigma\\propto 1/(L\\,t^2)$ y $\\kappa$ de la misma combinación. La tabla siguiente agrega la posición del contacto y el bisel en K.', 'sens') + TABLA_SENS + r"""
\begin{enumerate}[nosep]
\item \textbf{Deslizante de ½″ (adoptada, D-75)}: verifica en todo el rango (peor """ + fm(max(r['U'] for r in D['SENS'] if r['caso'].startswith('½')), 2) + r"""). Es la única que cierra sin depender de S-U11 ni de S-U17.
\item \textbf{Bisel en K} (caso 352, K3; lámina de detalles): verifica con contacto repartido o con $b\ge180$; con $b=137$ y contacto en el borde da """ + fm(max(r['U'] for r in D['SENS'] if 'bisel' in r['caso']), 2) + r""". Depende de los dos supuestos.
\item Bajar el bulón a 45 o alargar la chapa a 220: descartadas. Con un solo bulón el ancho efectivo no crece con el largo, y el brazo no es el único término que gobierna.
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
         origen_cargas='RISA V19\\_V2 (7 corridas, 35 kN) y V19\\_Roz (rozamiento, 7 posiciones)',
         origen_geometria='STEP UCP – Fijo y UCP – Movil, 10/12 20:59',
         scripts='\\texttt{calc.py}, \\texttt{figuras.py} y \\texttt{build.py} (carpeta \\texttt{rev-5})',
         objeto=('Verificar la unión entre la cinta (UPN 140) y el puente (TS 80×80×6,35) en los 22 apoyos con la geometría final de los STEP del 10/12, '
                 'con las corridas finales de RISA (V19\\_V2) y con el rozamiento cinta–puente corrido en RISA (V19\\_Roz). '
                 'Cada pieza con su diagrama de cuerpo libre, la fórmula, la cláusula, los valores y el resultado por la ISO 5049-1, con CIRSOC 301-2018 y Shigley al lado.'),
         fuera_alcance='la cinta y su larguero (tercero); el control con IDEA StatiCa (licencia pendiente).',
         recomendacion=(f"Configuración adoptada (D-75, D-76): 20 deslizantes y 2 fijos (M306/M308, extremo H, sobre la testera), \\textbf{{asiento 94×200 y chapa vertical 80×200 de ½″ en los 22}}, calce 20×180×6,35 con doble filete, poste de 190,95, "
                        "1 M20×60 4.6 sin pretensar en colisa con arandela-placa 80×40×6,35 en los deslizantes (D-82) y 2 M20 10.9 pretensados en los fijos, bulones a 50 del asiento. "
                        f"Máximo estático {fm(Us, 2)} ({cs['id']}: filete asiento–poste del fijo contado solo en las caras planas, cota; con el perímetro completo de D-69, S10P = {fm(K['S10P']['U'], 2)}), máximo a fatiga {fm(Uf, 2)} ({cf['id']}). "
                        "Fijar los 22 apoyos no conviene (corrida V19\\_V2\\_Fijo: el larguero de la cinta llega a 3,29). "
                        "\\textbf{{Estado: a verificar hasta la segunda revisión independiente}} (normas §15.1); supuestos de cálculo definidos por el responsable (D-77)."))
B = {}
B['CASOS'] = [fila('Deslizantes (20)', 'asiento 94×200 y chapa 80×200 de ½″ (D-75); calce 20×180×6,35; 1 M20 sin pretensar en colisa a 50 (D-76)'),
              fila('Fijos (2, extremo H)', 'asiento 94×200 y chapa 80×200 de ½″; calce 20×180; 2 M20 pretensados a ±60, a 50'),
              fila('Común', 'poste 80×80×6,35; cartelas G10 65×65 (despunte 10, chaflán 32,5) y cubrejuntas 50×150 del tubo 120')]
B['RESUMEN_PORTADA'] = [fila('Verificación estática (máximo)', pct(Us), estado(Us)), fila('Fatiga (máximo, clase C)', pct(Uf), estado(Uf))]
B['REVISIONES'] = [fila('0–3', '5 al 9 de diciembre de 2026', 'Ver Rev. 4.'),
                   fila('4', '10 de diciembre de 2026', 'RISA V19\\_V2 y V19\\_Roz; opción C; 1 bulón en deslizantes (D-71); fijos de ½″ (D-72).'),
                   fila('5', P['fecha'], 'Geometría final de los STEP del 10/12 (asiento 94, chapa 80, calce 20×180 a 15 de la chapa, bulones a 50) con ½″ en los 22 apoyos y poste de 190,95 (D-75); bulón del deslizante sin pretensar (D-76). '
                        'Retroceso de $F_t$ por el bulón en la fatiga de la chapa vertical. W7 del fijo = 6. Control Shigley lado a lado. Curvas de fatiga cotejadas con el escaneo. Desarrollo completo con DCL y DCE.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§3.2.5; §4 t.4; §5.1–5.3 t.5–6; §5.4.3 t.7; §6.1 t.10; §6.2 t.11; §6.3 t.12–13; §7.1–7.3, t.18 y t.21 (clase C)', 'Rige'),
                     fila('CIRSOC 301-2018', 'F.1 ($\\phi_b=0{,}90$), F.11.1, t.J.2.5 ($\\phi=0{,}60$)', 'Control (D-66)'),
                     fila('AISC 360-22 (code check de RISA)', 'cap. H', 'Control de barras (D-68)'),
                     fila('Shigley 9.ª ed.', 'cap. 6: (6-8), (6-18)–(6-20), (6-25), (6-26), (6-46), (6-54), t.6-2; cap. 9: t.9-2 a t.9-5, §9-7', 'Control (D-63)'),
                     fila('CIRSOC 302-2005', 'cap. 8', 'Pared del TS'),
                     fila('IRAM-IAS U 500-503:2012', 't.1: F-24, $R_{p0,2}=235$, $R_m=340$–$470\\MPa$', 'Material'),
                     fila('CIRSOC 301-2018', 'J.3.2–J.3.5, t.J.3.3–J.3.5', 'Agujeros y bordes')]
B['INTERPRETACIONES'] = ['\\item Factores: esfuerzo $\\times\\nu$ contra $R_{p0,2}$ (equivale a $\\sigma\\le R_{p0,2}/\\nu$ del §5.3). — D-65, D-66.',
                         '\\item Bulones pretensados: §6.3.2 al pie de la letra ($T_a$ con $N_a$ y $\\nu_T$). — Norma.',
                         '\\item Bulón no calibrado del deslizante en una unión con fatiga (§6.2.2): I18-1 (04/12) se apoyaba en que no hay carga cíclica; con el retroceso de $F_t$ sí la hay, chica. — \\textbf{Aceptado por el responsable (D-76, 10/12)}.',
                         '\\item Fatiga en clase C (§7.2.1). — D-60.',
                         '\\item Contacto UPN–chapa repartido (S-U11), peso en el centro del calce (S-U14), retroceso por el bulón (S-U16) y ancho efectivo 200 (S-U17). — Definidos por el responsable (D-77, 10/12).',
                         '\\item Valor de comparación del §6.1: se usa $\\sqrt{\\sigma^2+2\\tau^2}\\le\\sigma_w$ en lugar de $\\sqrt{\\bar\\sigma^2+2\\tau^2}\\le\\sigma_a$ con $\\bar\\sigma=\\sigma\\,\\sigma_a/\\sigma_w$ (del lado seguro). — Criterio de esta memoria.',
                         '\\item Material con los datos de IRAM-IAS U 500-503 t.1 (F-24); las tablas de la ISO por grado se entran con la columna Fe 360 (mismo $R_{p0,2}=235$); el $R_m$ mínimo de F-24 (340) es menor que el de Fe 360 (360). — D-78 (Fede, 10/12).',
                         '\\item Rozamiento corrido en RISA en las 7 posiciones (V19\\_Roz), con la fuerza por poste de S-U21. — D-70.',
                         '\\item S6: $k_p$ con la tensión de la barra M42 en la misma corrida y LC que $F_c$ (bloque 9). — Resuelto (2.ª revisión).']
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
B['TABLA_RESUMEN'] = [r.replace('\\cumple', '\\cumple{} (D-76)') if r.startswith('{\\footnotesize S13b}') else r for r in B['TABLA_RESUMEN']]
B['PENDIENTES'] = ['\\item Arandela-placa del deslizante: impedir el giro (prismática sobre la colisa) y normas de producto de bulones, tuercas y arandelas (EN 14399 / ISO 4014, 4032, 7089: no están en la biblioteca).', '\\item Confirmar S-U21 (fuerza de rozamiento por poste: cota con los máximos de servicio de cada posición).',                                      
                   '\\item Holgura arandela–radio de la UPN (S-U15): medir en el CAD.',
                   '\\item Límite de flecha del puente y de la punta del redler: no definido en el registro (dato a pedir).',
                   '\\item Control con IDEA StatiCa del fijo cuando vuelva la licencia.',
                   '\\item Segunda revisión independiente y revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{\\_genera\\_calc.py} y \\texttt{\\_shigley\\_block.py}: arman \\texttt{calc.py} de la Rev.~5 desde la Rev.~4 (cambios trazables).',
                '\\item \\texttt{calc.py}: todas las verificaciones (\\texttt{checks\\_v5.json}; con \\texttt{DATOS=V19\\_Roz}, \\texttt{checks\\_v5\\_roz.json}).',
                '\\item \\texttt{\\_relevar\\_t21.py}: control del relevamiento de la t.21. \\texttt{figuras.py}: figuras. \\texttt{build.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados', 'Hecho (RISA V19\\_V2 y V19\\_Roz; STEP 10/12)'),
                  fila('Cláusulas leídas en la sesión', 'Hecho, 10/12 (ISO 5049-1, Shigley 9.ª ed., IRAM-IAS U 500-503)'),
                  fila('Unidades', 'Hecho'), fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho'),
                  fila('Revisión independiente', '10/12: incorporada salvo lo que define el responsable (F6, §6.2.2, S-U11, S-U17, decisiones)'), fila('Registro de supuestos', 'Hecho')]
SUP = [dict(id='S-025', dato='Curvas de fatiga t.21 (clase C)', valor='relevadas; K4 dif. ≤ 0,9 MPa, K3 ≤ 5,2', fuente='ISO 5049-1 t.21, cotejo 10/12', impacto='fatiga', estado='a verificar'),
       dict(id='S-027', dato='Espesor de arandela-placa', valor='6,35 (del tubo 120×120); CIRSOC J.3.2 pide 8: apartamiento', fuente='D-82 (Fede, 11/12)', impacto='S14', estado='cerrado'),
       dict(id='S-U19', dato='Equivalencia F-24 (IRAM) y Fe 360 (ISO 630) para las tablas de la ISO', valor='$R_{p0,2}=235$ en los dos ($e\\le16$)', fuente='IRAM-IAS U 500-503 t.1; D-78 (Fede)', impacto='todas', estado='cerrado'),
       dict(id='S-U20', dato='Largo de apriete de los bulones del fijo', valor='$l_g=27{,}7$ (12,7 + 7 + 2×4): $\\varphi=0{,}40$', fuente='arandelas de 4 mm (Fede, D-78)', impacto='S15', estado='cerrado'),
       dict(id='S-U01', dato='Casos constructivos de la t.18', valor='452 (K4) chapa y asiento–poste; 331, 342, 345 (K3)', fuente='t.18 leída el 10/12', impacto='fatiga', estado='a verificar'),
       dict(id='S-U04', dato='Carga del asiento', valor='uniforme en los 180 del calce', fuente='criterio', impacto='S9', estado='a verificar'),
       dict(id='S-U11', dato='Contacto UPN–chapa vertical', valor='repartido de 6,35 a 80', fuente='criterio; definido por el responsable (D-77)', impacto='S11, S12, F5, F6, F10', estado='cerrado'),
       dict(id='S-U12', dato='Reparto de $M_z$ entre voladizos', valor='por equilibrio: par de bulones a ±60, $M=|M_z|/6$', fuente='resuelto por equilibrio (Fede 10/12)', impacto='S9d, S9g', estado='cerrado'),
       dict(id='S-U14', dato='Posición del peso sobre el calce', valor='centro del calce: $e_v=31{,}35$ (½″, D-75)', fuente='STEP 10/12; definido por el responsable (D-77)', impacto='S9*', estado='cerrado'),
       dict(id='S-U15', dato='Holgura arandela–radio de la UPN', valor='43,65 contra ≈38,5', fuente='catálogo UPN 140', impacto='montaje', estado='a verificar'),
       dict(id='S-U21', dato='Fuerza de rozamiento del BLC 41 por poste', valor='$F=0{,}25\\,(N+|F_t|)$ con $N$ y $|F_t|$ máximos de servicio (LC 94–96) de cada posición, igual en todas las combinaciones del caso II', fuente='cargas\\_rozamiento.py; revisión independiente 10/12', impacto='S10, S15, S1, S4, S5 (fijo)', estado='a confirmar'),
       dict(id='S-U17', dato='Ancho efectivo de la chapa vertical para el retroceso (un bulón)', valor='200; con ½″ verifica aun con 137 (F6 0,53)', fuente='a definir por el responsable; definido por el responsable (D-77)', impacto='F5, F6, F10, S11, S12', estado='cerrado'),
       dict(id='S-U18', dato='Largo de los postes deslizantes en RISA', valor='197,3 en el modelo; 190,95 en el diseño (D-75)', fuente='insignificante (Fede, D-78)', impacto='esfuerzos de los postes', estado='cerrado'),
       dict(id='S-U02', dato='Corte en soldaduras, clase C, t.24', valor='56 / 65 MPa ($\\kappa=-1$)', fuente='lectura de la pág. 39', impacto='F3, F9', estado='a verificar'),
       dict(id='S-U03', dato='Sección del poste 80×80×6,35', valor='$r_{ext}=2t$', fuente='STEP', impacto='S1, S2, S7, F1, F2', estado='a verificar'),
       dict(id='S-U05', dato='Acero de los tubos (y de las chapas cortadas del tubo 120)', valor='$f_y\\ge235\\MPa$, equivalente a Fe 360 de la ISO', fuente='IRAM-IAS U 500-2592', impacto='todas', estado='a verificar'),
       dict(id='S-U08', dato='Esfuerzos de RISA con el método de análisis directo', valor='0,8\,EA y 0,8\,$\tau_b$\,EI', fuente='D-65', impacto='estáticas', estado='a verificar'),
       dict(id='S-U10', dato='Cara plana del tubo 120×120×6,35', valor='94,6 con $r_{ext}=½″$ (asiento 94)', fuente='dato de F. Allegri', impacto='asiento del deslizante', estado='a verificar'),
       dict(id='S-U16', dato='Retroceso de $F_t$', valor='por el bulón, a 50 del asiento', fuente='STEP 10/12; definido por el responsable (D-77)', impacto='F5, F6, F10', estado='cerrado'),
       dict(id='S-U22', dato='Caras de rozamiento de la grapa (opción B)', valor='asiento, suplemento y grapa sin pintura en el contacto: $\\mu=0{,}30$ (ISO 5049-1 §6.3.1, t.12)', fuente='D-85; condición de taller y pintura', impacto='G3', estado='a confirmar'),
       dict(id='S-U23', dato='Bulonería del deslizante B y del fijo', valor='ISO 7412 10.9 + ISO 4775 + ISO 7416; largos por Shigley t.8-7 ($L>l+H$) y §8-3 (1–2 roscas afuera): M20×75 deslizante (4,55), M20×50 fijo (4,3)', fuente='ISO 5049-1 y CIRSOC 301 no fijan el largo; Rec. CIRSOC 305 (Comentarios, glosario): extremo del bulón fuera de la tuerca o a ras; C 8.2.1–8.2.2: girar cabeza o tuerca, llave calibrada; pretensado por la ISO (0,7\\,$R_{p0,2}$)', impacto='montaje', estado='cerrado'),
       dict(id='S-U24', dato='Luz tuerca–pie de W6 (opción B)', valor='3,4 (tuerca) y 4,5 (arandela); se gira la cabeza desde arriba', fuente='STEP con bulones 11/12', impacto='montaje', estado='cerrado'),
       dict(id='S-U06', dato='Material de la UPN de la cinta', valor='F-24', fuente='Fede 11/12', impacto='G9, G13', estado='cerrado'),
       dict(id='S-U25', dato='Pintura del alma de la UPN en los 2 fijos', valor='se amola y cepilla 200×80 del alma y se sellan los bordes después del apriete', fuente='ISO 5049-1 §6.3.1; Fede 11/12 (D-88)', impacto='rozamiento del fijo', estado='cerrado')]

build(str(_H), 'memoria-union-cinta-puente-rev5', P, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP, extra_preamble=UNI)
print('estática', Us, cs['id'], '| fatiga', Uf, cf['id'], '| fijo', uF, '| desl', uD, '| no verifican', [c_['id'] for c_ in NOV])
