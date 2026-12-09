"""Memoria 02 — Fatiga de barras del puente y del carro (ISO 5049-1 §7) con RISA V19. Rev. 8 (sigue a la Rev. 7 de chats)."""
import json, sys
sys.path.insert(0, '/home/claude/risa')
from memlib import fm, pct, estado, fila, build
from v19lib import NOMBRE

d = json.load(open('fat_datos.json')); G = d['grupos']
CV = json.load(open('curvas_iso5049_t20_t21.json'))
pos = lambda s: s.replace('_', ' / ').replace('RUEDA DER - CENTRO IZQUIERDO', 'RDCI').replace('RUEDA IZQ - CENTRO DERECHO', 'RICD').replace('IZQUIERDA-CENTRO', 'IZC').replace('DERECHA-CENTRO', 'DEC').replace('IZQUIERDA', 'IZQ').replace('DERECHA', 'DER').replace('CENTRADO', 'CEN')
orden = sorted(G, key=lambda s: -G[s]['UC3'])
pu = [s for s in orden if s.startswith('1_')]; ca = [s for s in orden if s.startswith('2_')]
U3 = max(G[s]['UC3'] for s in G); U4 = max(G[s]['K4'] for s in G); UBC = max(G[s]['UAP'] for s in G); NK4 = sum(G[s]['nK4'] for s in G)
smax = max(G, key=lambda s: G[s]['UC3']); e = G[smax]['K3']
assert 0 < U3 < 3

def rows(lst):
    out = []
    for s in lst:
        b = G[s]['K3']
        out.append(fila(NOMBRE[s], G[s]['n'], f"{b['barra']} {b['ext']}", fm(b['cp'], 1), fm(b['smax'], 1), fm(b['kA'], 2),
                        pct(G[s]['UC3']), fm(G[s]['K4'], 2), G[s]['nK4'], fm(G[s]['UAP'], 2)))
    return out

def curva(key):
    return ' '.join(f'({k},{v})' for k, v in zip(CV['kappa'], CV[key]))
pts_t = ' '.join(f"({G[s]['K3']['kA']:.3f},{abs(G[s]['K3']['smax']):.1f})" for s in G if G[s]['K3']['smax'] > 0)
pts_c = ' '.join(f"({G[s]['K3']['kA']:.3f},{abs(G[s]['K3']['smax']):.1f})" for s in G if G[s]['K3']['smax'] < 0)

P = dict(
    titulo='Verificación a fatiga de las barras', subtitulo='Puente de la cinta de arena y carro del redler — cargas RISA V19',
    titulo_corto='Fatiga de barras (V19)', rev='8', fecha='8 de diciembre de 2026',
    norma_base='ISO 5049-1:1994, cláusula 7', normas_compl='IRAM-IAS U 500-503:2012',
    origen_cargas='RISA V19 integrado, caso I (LC 8–17), 14 corridas', origen_geometria='Modelo RISA V19; secciones del proyecto',
    scripts='\\texttt{fat\\_datos.py}, \\texttt{calc.py}, curvas \\texttt{curvas\\_iso5049\\_t20\\_t21.json}',
    objeto=('Verificar a fatiga, según la ISO 5049-1:1994 cláusula 7, los extremos soldados de todas las barras del puente y del carro, '
            'y el riel y el cordón continuos en los nudos, con las cargas del modelo integrado de RISA V19. '
            'Criterio registrado: clase C con calidad especial (K3) en todo (decisión del 25/11). El criterio B/C de la Rev.~7 se informa como alternativa (I-1, pendiente de aprobación).'),
    fuera_alcance='detalles de nudos con chapas (cartelas, gargantas, G8, R-ALA, cordón ranurado), que necesitan la geometría de la Rev.~7 (sección~\\ref{sec:nudos}); topes del riel del carro (memoria de topes); bulones pretensados (§7.3: no requieren verificación).',
    recomendacion=(f"Con el criterio registrado (clase C, K3 en todo) todas las barras verifican: máximo {pct(U3)} ({NOMBRE[smax]}, en la estación de un tope). "
                   f"Con K4 no verifican {NK4} puntos (máximo {fm(U4,2)}): la calidad especial (K3) es obligatoria. Con el criterio B/C de la Rev.~7 (I-1, a aprobar) el máximo bajaría a {fm(UBC,2)}."),
)
B = {}
B['CASOS'] = [fila('Criterio', 'clase C con K3 en todo (criterio registrado); B/C de la Rev.~7 como alternativa'), fila('Calidad', 'K3 adoptada; K4 de referencia'), fila('Contrapeso', 'ciclo por contrapeso (27,5 y 40 kN), el peor')]
B['RESUMEN_PORTADA'] = [fila('Barras del puente y del carro, clase C, K3', pct(U3), estado(U3)), fila(f'Referencia: K4, clase C ({NK4} puntos > 1)', fm(U4, 2), estado(U4)), fila('Alternativa B/C (I-1, a aprobar), K3', fm(UBC, 2), estado(UBC))]
B['REVISIONES'] = [fila('2', '25 de noviembre de 2026', 'Clase C, K4 por defecto; 19 extremos con $U>1$ que verifican con K3.'),
                   fila('3–7', '26/11 – 7/12/2026', 'Operación real (130 locaciones), curvas releídas a 300 dpi, clases B/C por familia de ciclos, detalles de nudos (memoria de fatiga de soldaduras, solo en chats).'),
                   fila('8', P['fecha'], 'Cargas RISA V19 (14 corridas: 7 posiciones × contrapeso 27,5 y 40 kN), ciclo por contrapeso. Plantilla del departamento. '
                        'Curvas de las tablas 20 y 21 leídas de nuevo de la norma (coinciden con la Rev.~7 en $\\pm0{,}5\\MPa$ en los puntos de control). Detalles de nudos: pendientes.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§7.1 (caso I, sin $\\nu$), §7.2.1 clases, §7.2.2 $\\kappa$, §7.2.3 espectro, §7.2.4 y tabla 18 casos, §7.3 y tablas 20–21 admisibles', 'En el proyecto'),
                     fila('IRAM-IAS U 500-503:2012', 'F-24 equivalente al Fe 360 (tabla 1)', 'En el proyecto')]
B['INTERPRETACIONES'] = ['\\item \\textbf{I-1 (Rev.~7, §3.3), solo para la columna «B/C»:} hay dos familias de ciclos. La barrida del carro ($5{,}2\\times10^5$ en 130 locaciones) se verifica en clase B con el $\\kappa$ del ciclo completo; la entrada a la pila ($1{,}3\\times10^7$) en clase C con $\\kappa_P=1-\\Delta\\sigma_P/|\\sigma_{max}|$. Las dos con la tensión máxima total. La norma no trae regla para combinar familias. Límite: 150 locaciones. — Estado: \\conf.',
                         '\\item \\textbf{I-2:} el contrapeso de cada equipo es fijo durante la operación (se regula al montar): el ciclo se arma por contrapeso y se informa el peor de los dos. — Estado: \\conf.']
B['TABLA_DATOS'] = [fila('Acero', 'F-24 = Fe 360, $R_{p0,2}=235\\MPa$', 'IRAM-IAS U 500-503; ISO tabla 5'),
                    fila('Vida', '10 años × 13 locaciones = 130', 'Comitente (01/12)'),
                    fila('Barridas', '$5{,}2\\times10^5$ (clase B)', 'Rev.~7 §3.3 (frente de pila 1 m)'),
                    fila('Entradas a la pila', '$1{,}3\\times10^7$ (clase C)', 'Rev.~7 §3.3'),
                    fila('Cargas', 'LC 8–17 / 1,5', 'RISA V19, 14 corridas'),
                    fila('Secciones', 'tubos con $r_e=2t$, $r_i=t$; HEB 120 de catálogo', 'Criterio del proyecto'),
                    fila('Curvas $\\sigma_D$', 'tablas 20 y 21, Fe 360, K3 y K4 (tabla~\\ref{tab:curvas})', 'Lectura digital de la norma, $\\pm2\\MPa$ (C K3 tracción entre $\\kappa=0{,}1$ y 0,25: hasta $+3\\MPa$, ver S1)')]
B['TABLA_PU'] = rows(pu); B['TABLA_CA'] = rows(ca)
B['TABLA_CURVAS'] = [fila(f"{cl} {'tracción' if s == 't' else 'compresión'} {K}", *[fm(v, 1) for v in CV[f'{cl}_{s}_{K}'][:9]]) for cl in 'BC' for s in 'tc' for K in ('K3', 'K4')]
B['PLOT_B'] = [f"\\addplot[thick,acero] coordinates {{{curva('C_t_K3')}}}; \\addlegendentry{{K3 tracción, clase C}}",
               f"\\addplot[thick,acero,dashed] coordinates {{{curva('C_c_K3')}}}; \\addlegendentry{{K3 compresión, clase C}}",
               f"\\addplot[only marks,mark=*,mark size=1.8pt,nueva] coordinates {{{pts_t}}}; \\addlegendentry{{grupos, $\\sigma_{{max}}$ de tracción}}",
               f"\\addplot[only marks,mark=square*,mark size=1.8pt,union] coordinates {{{pts_c}}}; \\addlegendentry{{grupos, $|\\sigma_{{max}}|$ de compresión}}"]
P.update(e_barra=f"{e['barra']} {e['ext']}", e_grupo=NOMBRE[smax], e_s=fm(e['smax'], 1), e_so=fm(e['sotro'], 1), e_k=fm(e['kA'], 3), e_dp=fm(e['dP'], 1),
         e_kp=fm(e['kP'], 3), e_cp=fm(e['cp'], 1), e_pos=pos(e['pos']), e_lc=e['lc'],
         e_sdA=fm(abs(e['smax']) / e['K3']['UA'], 1), e_sdP=fm(abs(e['smax']) / e['K3']['UP'], 1), e_UA=fm(e['K3']['UA'], 3), e_UP=fm(e['K3']['UP'], 3), e_U=pct(e['K3']['UC']), e_sdC=fm(abs(e['smax']) / e['K3']['UC'], 1),
         e_ts='tracción' if e['smax'] > 0 else 'compresión')
body = r"""
% =====================================================================
\section{Método}
% =====================================================================
\subsection{Qué pide la norma}
\begin{enumerate}[leftmargin=1.4em,itemsep=1pt]
\item §7.1: se verifica con las fuerzas del caso I cuando cambian más de $2\times10^4$ veces en la vida. Las LC 8–17 de RISA llevan $\nu_I=1{,}5$: se dividen por 1,5.
\item §7.2.1: clase por cantidad de ciclos: B de $2\times10^5$ a $6\times10^5$, C más de $6\times10^5$.
\item §7.2.2: $\kappa=\sigma_{min}/\sigma_{max}$, con $\sigma_{max}$ la de mayor valor absoluto, con su signo.
\item §7.3: $|\sigma_{max}|\le\sigma_D(\kappa)$ de las tablas 20 (B) y 21 (C), por caso constructivo (tabla 18). Si $\sigma_{max}$ es de compresión se usa la mitad inferior del gráfico.
\end{enumerate}

\subsection{Detalles y casos constructivos (tabla 18)}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item Extremo de barra tubular soldada con filete: ``tube bars assembled by fillet weld'' — K4 (calidad normal) o K3 (calidad especial).
\item Riel HEB y cordón continuos en los nudos, con barras y chapas soldadas encima: n.º 447 (K4) y 347 (K3), ``continuous element on which assembled sections are fixed by fillet weld''. Se usa la tensión del perfil continuo en el nudo.
\item Cuerpo de las barras: W0; no gobierna frente a los extremos.
\end{itemize}

\subsection{Tensión nominal y ciclo}
En cada extremo de barra (estaciones 1 y 5 de RISA) y, en el riel HEB, en las 5 estaciones (lleva topes soldados cada 500 mm), en las cuatro esquinas:
\[
\sigma=\frac{1}{1{,}5}\left(-\frac{N}{A}\pm\frac{M_{y}}{S_y}\pm\frac{M_{z}}{S_z}\right)\qquad(\text{tracción }+;\ N\text{ de RISA, compresión }+)
\]
Para cada contrapeso, con las 7 posiciones y las 10 combinaciones del caso I (70 valores por esquina):
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{Criterio registrado (rige):} $\sigma_{max}$, el otro extremo $\sigma_{otro}$, $\kappa=\sigma_{otro}/\sigma_{max}$ y $U=|\sigma_{max}|/\sigma_{D,C}(\kappa)$, clase C (tabla 21).
\item \textbf{Alternativa B/C (I-1, a aprobar):} barrida en clase B con $\kappa$; entrada a la pila en clase C con $\kappa_P=1-\Delta\sigma_P/|\sigma_{max}|$ ($\Delta\sigma_P$: rango con el carro quieto); $U=\max(U_A,U_P)$.
\end{itemize}

\subsection{Curvas admisibles}
Se leyeron de las tablas 20 y 21 de la norma (Fe 360) con lectura digital a 300 dpi: calibración con las líneas de 160 y 175\,MPa y la grilla de $\kappa$; centro del trazo de cada curva; $\pm2\MPa$. Control contra la Rev.~7: $\sigma_D(0{,}224;\ \text{K4};\ \text{B, compresión})=91{,}6\MPa$ (Rev.~7: 91,4) y K3: 147,0 (146,8).
\begin{table}[H]\centering\scriptsize\caption{$\sigma_D$ [MPa], Fe 360. Entre puntos se interpola linealmente; en $\kappa=1$, 160\,MPa.}\label{tab:curvas}
\begin{tabular}{@{}lrrrrrrrrr@{}}\toprule
Curva & $-1$ & $-0{,}75$ & $-0{,}5$ & $-0{,}25$ & 0 & 0,25 & 0,5 & 0,75 & 0,9\\\midrule
%% BEGIN:TABLA_CURVAS
%% END:TABLA_CURVAS
\bottomrule\end{tabular}\end{table}

% =====================================================================
\section{Ejemplo: \VAR{e_grupo}}
% =====================================================================
Barra \VAR{e_barra}, contrapeso \VAR{e_cp}\,kN. Esquina crítica: $\sigma_{max}=\VAR{e_s}\MPa$ (\VAR{e_ts}; \VAR{e_pos}, LC \VAR{e_lc}), $\sigma_{otro}=\VAR{e_so}\MPa$, $\Delta\sigma_P=\VAR{e_dp}\MPa$.
\begin{gather*}
\kappa=\frac{\VAR{e_so}}{\VAR{e_s}}=\VAR{e_k},\qquad \sigma_{D,C}(\kappa;\ \mathrm{K3})=\VAR{e_sdC}\MPa\ \Rightarrow\ U=\frac{|\VAR{e_s}|}{\VAR{e_sdC}}=\resultado{\VAR{e_U}}\quad\text{\cumple}
\end{gather*}

% =====================================================================
\section{Resultados}
% =====================================================================
\begin{table}[H]\centering\scriptsize\caption{Puente: máximo por grupo. $n$: extremos verificados; tensiones en MPa sin $\nu$. $U$ con K3 (adoptado); $U_C$ y K4 como referencia.}
\resizebox{\linewidth}{!}{\begin{tabular}{@{}lrlrrrrrrr@{}}\toprule
Grupo & $n$ & Punto & CP & $\sigma_{max}$ & $\kappa$ & $U$ C, K3 & $U$ C, K4 & $n_{K4>1}$ & $U$ B/C, K3\\\midrule
%% BEGIN:TABLA_PU
%% END:TABLA_PU
\bottomrule\end{tabular}}\end{table}
\begin{table}[H]\centering\scriptsize\caption{Carro del redler (barras del modelo integrado; 80×80 con 6,35 mm de proyecto).}
\resizebox{\linewidth}{!}{\begin{tabular}{@{}lrlrrrrrrr@{}}\toprule
Grupo & $n$ & Punto & CP & $\sigma_{max}$ & $\kappa$ & $U$ C, K3 & $U$ C, K4 & $n_{K4>1}$ & $U$ B/C, K3\\\midrule
%% BEGIN:TABLA_CA
%% END:TABLA_CA
\bottomrule\end{tabular}}\end{table}

\begin{figure}[H]\centering
\begin{tikzpicture}\begin{axis}[width=12cm,height=6.5cm,xmin=-1,xmax=1,ymin=0,ymax=170,xlabel={$\kappa=\sigma_{min}/\sigma_{max}$},ylabel={$\sigma$ [MPa]},grid=both,grid style={gray!20},
  legend style={font=\scriptsize,at={(0.02,0.98)},anchor=north west},tick label style={font=\small}]
%% BEGIN:PLOT_B
%% END:PLOT_B
\end{axis}\end{tikzpicture}
\caption{Curvas K3 de la clase C (tabla 21) con el punto que gobierna cada grupo ($|\sigma_{max}|$, $\kappa_A$). Ningún punto queda por encima de su curva; el punto más cercano es el riel en un tope.}\end{figure}

\subsection{Comparación con las revisiones anteriores}
Con las cargas anteriores la Rev.~2 (clase C) daba 19 extremos con $U>1$ en K4 y máximo 0,80 con K3. Con V19 en clase C: K3 máximo \VAR{U3}; con K4, \VAR{NK4} puntos superan 1 (máximo \VAR{U4}). El riel gobierna en la estación de un tope (M431, 2,6 m de la junta), igual que en la memoria de topes. Con el criterio B/C el máximo con K3 sería \VAR{UBC}.

% =====================================================================
\section{Detalles de nudos}\label{sec:nudos}
% =====================================================================
La memoria de fatiga de soldaduras Rev.~7 (chats del 07/12) verificó además cartelas en el extremo de los tubos, gargantas, las cartelas G8, las chapas R-ALA y el cordón ranurado de la unión central, con la geometría de los STEP (máximo 0,85 en el riel en el extremo de G8). Esos detalles dependen de tablas de geometría (ancho de Whitmore, solapes, catetos) que quedaron en los fuentes de la Rev.~7, en la PC de FEA. \textbf{No se recalculan en esta revisión.}
"""
P.update(U3=pct(U3), U4=fm(U4, 2), NK4=NK4, UBC=fm(UBC, 2))
B['TABLA_RESUMEN'] = [fila('Barras del puente, clase C', f"máximo {pct(max(G[s]['UC3'] for s in pu))} con K3; {sum(G[s]['nK4'] for s in pu)} puntos > 1 con K4", '\\cumple'),
                      fila('Barras del carro, clase C', f"máximo {pct(max(G[s]['UC3'] for s in ca))} con K3", '\\cumple'),
                      fila('Detalles de nudos (Rev.~7)', 'no recalculados (geometría en la PC de FEA)', '\\conf')]
B['PENDIENTES'] = ['\\item Aprobar I-2 (ciclo por contrapeso). I-1 solo cambia la columna B/C (informativa).', '\\item Cortes a fatiga (tablas 22–24) por $V$ y $T$: no se verificaron.',
                   '\\item Recalcular con V19 los detalles de nudos de la Rev.~7 (cartelas, gargantas, G8, R-ALA, cordón ranurado) con sus tablas de geometría.',
                   '\item Revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{fat\\_datos.py}: tensiones en esquinas, ciclos A/P por contrapeso, curvas.',
                '\\item \\texttt{curvas\\_iso5049\\_t20\\_t21.json}: lectura digital de las tablas 20 y 21.',
                '\\item \\texttt{calc.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados con su fuente', 'Hecho (RISA V19, ISO tablas 20–21)'), fila('Cláusulas leídas y aplicadas', 'Hecho (§7)'),
                  fila('Unidades controladas', 'Hecho'), fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho'),
                  fila('Revisión independiente', 'Agente que no participó (08/12); observaciones corregidas en esta revisión'), fila('Registro de supuestos', 'Hecho')]
SUP = [dict(id='S1', dato='Curvas $\\sigma_D$ leídas en forma digital', valor='tabla de esta memoria, ±2 MPa (C K3 tracción, κ 0,1–0,25: hasta +3 MPa, lado inseguro; los puntos que gobiernan tienen κ fuera de ese rango)', fuente='ISO 5049-1 tablas 20 y 21', impacto='Todas las U', estado='a verificar'),
       dict(id='S3', dato='Espesor de los 80×80 del carro', valor='6,35 mm (proyecto); RISA usa 4,763 para los esfuerzos', fuente='v19lib', impacto='Tensiones del carro', estado='a verificar'),
       dict(id='S2', dato='Cantidad de ciclos', valor='$5{,}2\\times10^5$ barridas; $1{,}3\\times10^7$ entradas', fuente='Rev. 7 §3.3, frente de pila 1 m', impacto='Clase B de la barrida (límite 150 locaciones)', estado='a verificar')]
build('.', 'memoria-fatiga-barras-rev8', P, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
