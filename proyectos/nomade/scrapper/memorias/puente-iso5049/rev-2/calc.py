"""Memoria — Puente: resistencia de las barras según ISO 5049-1:1994 (§5, §8, §9) con RISA V19. Rev. 2.
Orden: V19_DIR=... python3 resist_datos.py (sale resist_datos.json; usa la caché de la fatiga Rev. 9 y su movil.json);
después python3 calc.py. Reacciones y vuelco: _cargas-v19/global_datos.json (sin cambios desde la Rev. 1)."""
import json, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / '_cargas-v19'))
from memlib import fm, pct, estado, fila, build
NOMBRE = {'1_Columas C80': 'Columnas 80×80', '1_Columna C50': 'Columnas 50×50', '1_Cruces C50': 'Cruces 50×50', '1_Cruces Verticales C80': 'Cruces verticales 80×80',
          '1_Larguero HEB120': 'Riel HEB 120 (fuera del empalme central)', '1_Larguero C120': 'Cordón inferior 120×120', '1_Montante C50': 'Montantes 50×50', '1_Pratt C80': 'Diagonales Pratt 80×80',
          '1_Refuerzo Puente C80': 'Refuerzo de extremo 80×80', '1_Saliente C50': 'Salientes 50×50', '1_Transversal Puente C80': 'Transversales 80×80',
          '1_Union Cinta Puente': 'Postes unión cinta–puente 80×80'}
d = json.load(open(AQUI / 'resist_datos.json')); RES, UC = d['res'], d['uc']
EMP = json.load(open(AQUI / 'empalme_riel.json'))
# El tramo de 126 mm entre las columnas de x = ±63 es el empalme abulonado del riel (U4): lo verifica el hilo de nudos.
JUNTA = RES.pop('1_Larguero HEB120'); RES['1_Larguero HEB120'] = RES.pop('HEB fuera de la junta central')
UJ = max(v['U'] for v in JUNTA.values()); VJ = max(abs(EMP['envolvente'][c][k]['V']) for c in EMP['envolvente'] for k in ('Vmax', 'Vmin'))
g = json.load(open(AQUI.parents[1] / '_cargas-v19' / 'global_datos.json')); R = g['reac']
PHI = 0.90 / 0.85                                       # AISC φc = 0,90 -> CIRSOC 301-2018 E.1 φc = 0,85 (lado seguro)
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}
alias = lambda k: k.replace('RUEDA DER - CENTRO IZQUIERDO', 'RDCI').replace('RUEDA IZQ - CENTRO DERECHO', 'RICD').replace('IZQUIERDA-CENTRO', 'IZC').replace('DERECHA-CENTRO', 'DEC').replace('IZQUIERDA', 'IZQ').replace('DERECHA', 'DER').replace('CENTRADO', 'CEN').replace('_', ' / ')
peor = {s: max(v.items(), key=lambda kv: kv[1]['U']) for s, v in RES.items()}
Umax = max(v[1]['U'] for v in peor.values()); smax = max(peor, key=lambda s: peor[s][1]['U'])
nmin = {s: min(v['n'] / NU[c] for c, v in RES[s].items()) for s in RES}        # n / ν requerido: ≥ 1 verifica
UCp = {s: max(v.values(), key=lambda u: u['uc']) for s, v in UC.items()}
UCmax = max(u['uc'] * PHI for u in UCp.values()); sUC = max(UCp, key=lambda s: UCp[s]['uc'])
tiro = {n: -R[n]['min_vu'][0] for n in R if R[n]['min_vu'][0] < 0}; tiro_max = max(tiro.values()); n_tiro = max(tiro, key=tiro.get)
rueda = max(R[n]['max'][0] for n in R); rueda_s = max(R[n]['max_s'][0] for n in R)
heb_m = {c: v for c, v in RES['1_Larguero HEB120'].items()}
assert 0 < Umax < 2 and abs(peor[smax][1]['n'] - NU[peor[smax][0]] / Umax) < 1e-6

P = dict(
    titulo='Puente de la cinta de arena: resistencia de las barras',
    subtitulo='ISO 5049-1:1994, cláusulas 5, 8 y 9, con las cargas de RISA V19; factores de seguridad explicitados',
    titulo_corto='Puente — ISO 5049-1 (V19)', rev='2', fecha='9 de diciembre de 2026',
    norma_base='ISO 5049-1:1994', normas_compl='CIRSOC 301-2018 (estabilidad), IRAM-IAS U 500-503:2012; Shigley como control',
    origen_cargas='RISA V19 integrado, 14 corridas (7 posiciones × 2 contrapesos), LC 8–68 con P-Delta',
    origen_geometria='Modelo RISA V19 (datos-risa/V19); secciones del proyecto',
    scripts='\\texttt{resist\\_datos.py}, \\texttt{calc.py}; \\texttt{recon.py} y \\texttt{movil.py} de la fatiga de barras Rev.~9',
    objeto=('Verificar la resistencia de las barras del puente según la ISO 5049-1:1994 (§5.3 tensiones admisibles y §5.4 estabilidad), con las cargas de las 14 corridas RISA V19, '
            'dejando explícito qué factor se aplica en cada paso (ISO, CIRSOC 301 LRFD y Shigley). Revisa la Rev.~1: esfuerzos en todo punto de cada barra (no solo en las 5 estaciones de RISA) '
            'y la rueda del carro como carga móvil en el riel HEB. Control de pesos (§8) y vuelco (§9) sin cambios.'),
    fuera_alcance='uniones (memorias propias, con los mismos factores: criterios de uniones Rev.~0), fatiga (memoria de fatiga de barras Rev.~9), barras del carro (memoria del carro).',
)
B = {}
B['CASOS'] = [fila('Barras (§5.3)', 'cargas $\\times\\nu$ de RISA contra $R_{p0,2}$: un solo factor, $\\nu$'),
              fila('Estabilidad (§5.4)', 'code check AISC 360 de RISA llevado a CIRSOC 301-2018: cargas $\\times\\nu$ contra $\\phi R_n$'),
              fila('Control Shigley', 'factor de seguridad $n=R_{p0,2}/\\sigma$ con cargas sin $\\nu$; se pide $n\\ge\\nu$')]
B['RESUMEN_PORTADA'] = [fila('Barras, tensión combinada (§5.3)', pct(Umax), estado(Umax)),
                        fila('Estabilidad de barras (§5.4, CIRSOC 301)', pct(UCmax), estado(UCmax)),
                        fila(f'Vuelco (§9): tiro máximo por rueda, {fm(tiro_max, 1)} kN', 'garras', '\\conf')]
B['REVISIONES'] = [fila('0', '25 de noviembre de 2026', 'Primera emisión (cargas RISA anteriores).'),
                   fila('1', '8 de diciembre de 2026', 'Cargas RISA V19 (14 corridas). Plantilla del departamento. Esfuerzos en las 5 estaciones de RISA.'),
                   fila('2', P['fecha'], 'Tabla de factores (ν, ISO, CIRSOC LRFD, Shigley). Esfuerzos en todo punto de cada barra física (nudos intermedios) y rueda del carro como carga móvil en el riel HEB (D-44). '
                        'Factor de seguridad de Shigley como control. Datos en el repo (antes, rutas locales).')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§4 y tabla 4 casos de carga; §5.3 y tabla 6 tensiones admisibles ($\\nu$ = 1,5 / 1,33 / 1,2); §5.4 estabilidad (remite a la norma nacional); §8; §9 y tabla 31', 'En el proyecto'),
                     fila('CIRSOC 301-2018', 'Cap.~E: $\\phi_c=0{,}85$ (E.1); cap.~H interacción. Adopta el AISC 360, que RISA usa en su code check', 'En el proyecto'),
                     fila('IRAM-IAS U 500-503:2012', 'Tabla 1: F-24, $R_e=235\\MPa$ ($e\\le16$)', 'En el proyecto'),
                     fila('Shigley (10.ª ed.)', 'Factor de seguridad $n=S_y/\\sigma$ (control, cap.~1 y 5)', 'Manual, control')]
B['INTERPRETACIONES'] = ['\\item Las combinaciones de RISA llevan las cargas $\\times\\nu$ del caso. ISO §5.3 pide $\\sigma(\\text{cargas})\\le R_{p0,2}/\\nu$; con análisis lineal es lo mismo que $\\sigma(\\text{cargas}\\times\\nu)\\le R_{p0,2}$. Con P-Delta, dividir por $\\nu$ después de resolver sobrestima levemente el efecto de segundo orden: lado seguro. — Estado: aplicada desde la Rev.~0.',
                         '\\item CIRSOC 301 / AISC 360 (LRFD) con las combinaciones de RISA tomadas como cargas mayoradas contra $\\phi R_n$: $\\nu$ hace de factor de carga. Aprobada por el responsable el 07/12 (criterios de uniones Rev.~0). — Estado: aprobada.',
                         '\\item Rueda del carro como carga móvil en el riel HEB: superposición de la flexión local sobre las corridas (D-44, 09/12). — Estado: aprobada.']
B['TABLA_DATOS'] = [fila('Acero F-24 (tubos, HEB)', '$R_{p0,2}=235\\MPa$', 'IRAM-IAS U 500-503 tabla 1 ($e\\le16$)'),
                    fila('HEB 120', '$A=3400\\mmc$, $W_{fuerte}=144$, $W_{débil}=52{,}9\\,\\mathrm{cm^3}$', 'Catálogo de perfiles'),
                    fila('Tubos', 'radio exterior $2t$, interior $t$; $A_v=A/2$, $W_t=2(b-t)^2t$', 'Criterio del proyecto (Rev.~1)'),
                    fila('Cargas', 'LC 8–68, 14 corridas, con P-Delta', 'RISA V19 (datos-risa/V19, archivos del 30/11)')]
body = r"""
% =====================================================================
\section{Factores de seguridad: qué se aplica en cada verificación}\label{sec:factores}
% =====================================================================
RISA resuelve las combinaciones del modelo con las cargas ya multiplicadas por el coeficiente $\nu$ del caso de la ISO 5049-1 (§5.3, leído el 9/12: $\sigma_a=R_{p0,2}/1{,}5$ en el caso I, $/1{,}33$ en el II y $/1{,}2$ en el III). Ese mismo número no se puede aplicar dos veces. La tabla dice, para cada verificación del proyecto, qué carga se toma, contra qué resistencia y cuál es el factor que resulta.
\begin{table}[H]\centering\small\caption{Factores por verificación. $S$: esfuerzo con las cargas del caso (sin factor). RISA entrega $\nu S$.}\label{tab:factores}
\begin{tabularx}{\linewidth}{@{}p{2.9cm}p{2.9cm}p{2.7cm}p{2.1cm}X@{}}\toprule
Verificación & Carga que se usa & Resistencia & Factor que resulta & Comentario\\\midrule
ISO 5049-1 §5.3 (rige) & $\nu S$ de RISA & $R_{p0,2}$ & $\nu$ (1,5 / 1,33 / 1,2) & Equivale a $S\le R_{p0,2}/\nu=\sigma_a$. \textbf{Doble factor si} se compara $\nu S$ con $\sigma_a$ (tabla 6): daría $\nu^2$\\
ISO 5049-1 §6 (uniones) & $\nu S/\nu=S$ & admisibles con $\nu$ o $\nu_T$ & $\nu$ o $\nu_T$ & Criterios de uniones Rev.~0: combinación $\div\nu$\\
ISO 5049-1 §7 (fatiga) & $S$ del caso I ($\nu S/1{,}5$) & $\sigma_D(\kappa)$ & el de la curva & §7.1 pide el caso I sin mayorar\\
CIRSOC 301 / AISC 360 LRFD (estabilidad, uniones) & $\nu S$ como carga mayorada & $\phi R_n$ & $\nu/\phi$ (1,67–1,76 en el caso I) & Interpretación aprobada (07/12). Más exigente que la ISO: no se divide por $\nu$\\
Code check de RISA & $\nu S$ & $\phi R_n$ (AISC) & $\nu/\phi$ & Se pasa a CIRSOC con $\times0{,}90/0{,}85$ en compresión\\
Shigley (control) & $S=\nu S/\nu$ & $S_y=R_{p0,2}$ & $n=S_y/\sigma$ & Se informa $n$ y se pide $n\ge\nu$; $n=\nu/U_{ISO}$\\\bottomrule
\end{tabularx}\end{table}
\textbf{Control de doble factor.} Se revisaron las memorias del subproyecto que usan RISA V19: las de uniones dividen la combinación por $\nu$ antes de compararla con los admisibles ISO (por ejemplo, junta del cordón Rev.~5: $F=319/1{,}5=211{,}7\kN$ contra $\sigma_a=156{,}7\MPa$), la fatiga usa el caso I dividido por 1,5 y esta memoria compara $\nu S$ con $R_{p0,2}$. No se encontró ninguna que compare $\nu S$ con $\sigma_a$. La única doble aplicación intencional es la de CIRSOC/AISC ($\nu$ y $\phi$), aprobada como criterio del lado seguro.

% =====================================================================
\section{Cargas}
% =====================================================================
\begin{table}[H]\centering\small\caption{Combinaciones y su uso.}
\begin{tabularx}{\linewidth}{@{}llcX@{}}\toprule
LC & Caso ISO & $\nu$ & Uso\\\midrule
8–17 & I (principales) & 1,5 & Barras (§5.3), estabilidad; fatiga sin $\nu$ (memoria de fatiga)\\
18–53 & II (principales + adicionales) & 1,33 & Barras y estabilidad\\
54–68 & III (especiales) & 1,2 & Barras y estabilidad\\
69–93 & Vuelco (§9) & $\nu_k$ & Reacciones mínimas (tabla 31)\\
94–96 & Servicio & 1 & Carga de rueda de servicio (memoria de la vía)\\\bottomrule
\end{tabularx}\end{table}
\textbf{Dónde se toman los esfuerzos.} RISA exporta solo 5 estaciones por barra física; los nudos intermedios (rueda del carro, montantes, cruces) quedan entre estaciones. Se reconstruyen por equilibrio en todos ellos y en los extremos (\texttt{recon.py}, fatiga de barras Rev.~9). En el riel HEB se agrega la rueda del carro como carga móvil (D-44): la flexión local, el corte local y la lateral se superponen para cada posición de las ruedas en el recorrido (\texttt{movil.py}); el corte del riel sale de la pendiente del momento total.

% =====================================================================
\section{Barras: tensión combinada (§5.3)}
% =====================================================================
En cada punto, combinación 8–68 y corrida:
\[
\sigma=\frac{|N|}{A}+\frac{|M_{y}|}{S_y}+\frac{|M_{z}|}{S_z},\qquad
\tau=\max\!\left(\frac{|V_y|}{A_{v,y}},\frac{|V_z|}{A_{v,z}}\right)+\frac{|T|}{W_t},\qquad
\sigma_{cp}=\sqrt{\sigma^2+3\tau^2}\ \le\ R_{p0,2}=235\MPa\quad(\text{cargas}\times\nu)
\]
En las barras sin carga móvil se suman los valores absolutos de cada término (lado seguro). En el riel HEB con la rueda móvil se toma $\sigma$ en las cuatro esquinas con su signo, con $N$, $M_y$ y $M_z$ de la misma posición de la rueda; la rueda se corre solo hasta mitad de camino a la posición RISA vecina (estado global y rueda coherentes) y el corte vertical del riel sale de la pendiente del momento total, $V_y=\mathrm dM_z/\mathrm dX$, del lado de la sección. El factor de Shigley sale de las mismas tensiones sin $\nu$: $n=R_{p0,2}/(\sigma_{cp}/\nu)=\nu/U$.

\subsection{Ejemplo: \VAR{ej_nombre}}
Barra \VAR{ej_barra}, $x=\VAR{ej_x}$~mm, corrida \VAR{ej_pos}, LC \VAR{ej_lc} (caso \VAR{ej_caso}, $\nu=\VAR{ej_nu}$)\VAR{ej_movil}:
\[
\sigma=\VAR{ej_sig}\MPa,\quad \tau=\VAR{ej_tau}\MPa,\quad \sigma_{cp}=\sqrt{\VAR{ej_sig}^2+3\cdot\VAR{ej_tau}^2}=\resultado{\VAR{ej_scp}\MPa}\le235\MPa\quad(\VAR{ej_U}),\qquad n=\frac{\VAR{ej_nu}}{\VAR{ej_Uf}}=\VAR{ej_n}
\]

\subsection{Resultados}
\begin{table}[H]\centering\scriptsize\caption{Máxima utilización por grupo y caso que gobierna, envolvente de las 14 corridas. Tensiones en MPa con cargas $\times\nu$. $n$: factor de seguridad de Shigley (cargas sin $\nu$); se pide $n\ge\nu$.}
\begin{tabular}{@{}lllllrrrrr@{}}\toprule
Grupo & Barra, $x$ [mm] & Corrida & LC & Caso & $\sigma$ & $\tau$ & $\sigma_{cp}$ & $U$ & $n$ ($\ge\nu$)\\\midrule
%% BEGIN:TABLA_BARRAS
%% END:TABLA_BARRAS
\bottomrule\end{tabular}\end{table}
\VAR{lectura_barras}

\subsection{Riel HEB por caso, con la rueda móvil}
\begin{table}[H]\centering\small\caption{Riel HEB 120: máximo por caso de carga (rueda móvil incluida).}
\begin{tabular}{@{}lrrrrr@{}}\toprule
Caso ($\nu$) & $X$ [mm] & $\sigma$ & $\tau$ & $U$ & $n$\\\midrule
%% BEGIN:TABLA_HEB
%% END:TABLA_HEB
\bottomrule\end{tabular}\end{table}
\textbf{Empalme central del riel.} Entre las columnas de $x=\pm63$ el riel tiene el empalme abulonado de la unión central (los dos HEB terminan a tope en $x=0$; compresión por contacto, decisión del responsable). RISA lo modela continuo. Con la rueda a unos 520~mm del empalme ese tramo de 126~mm toma un corte de hasta \VAR{VJ}~kN con $\nu$ ($U=\VAR{UJ}$ si el riel fuera continuo, por corte en el alma). Ese esfuerzo es del empalme (unión U4) y se verifica en la memoria de nudos con la envolvente \texttt{empalme\_riel.json}; la tabla de arriba es el riel fuera del empalme.

% =====================================================================
\section{Estabilidad de barras (§5.4)}
% =====================================================================
La ISO remite a la norma nacional. Se usa el code check del AISC 360 de RISA (LRFD, cargas $\times\nu$ como cargas mayoradas) y se lleva al CIRSOC 301-2018 ($\phi_c=0{,}85$, E.1, contra 0,90 del AISC): $U_{CIRSOC}=U_{AISC}\times0{,}90/0{,}85$, del lado seguro porque el factor se aplica a todo el uso. El code check lo hace RISA en sus propias secciones; no incluye la rueda móvil.
\begin{table}[H]\centering\scriptsize\caption{Code check máximo por grupo, LC 8–68, 14 corridas.}
\begin{tabular}{@{}llllrlrr@{}}\toprule
Grupo & Barra & Corrida & LC & Ec. & & $U$ AISC & $U$ CIRSOC\\\midrule
%% BEGIN:TABLA_UC
%% END:TABLA_UC
\bottomrule\end{tabular}\end{table}

% =====================================================================
\section{Pesos finales (§8) y vuelco (§9)}
% =====================================================================
Sin cambios desde la Rev.~1. El control de pesos sigue pendiente (BLC 26 contra el puente fabricado). El tiro máximo de vuelco es \VAR{tiro}\,kN en el apoyo \VAR{n_tiro}: lo deben tomar las garras antivuelco. La rueda más cargada del puente es \VAR{rueda}\,kN con $\nu$ (\VAR{rueda_s}\,kN de servicio).
"""
def fila_g(s):
    c, v = peor[s]
    return fila(NOMBRE.get(s, s), f"{v['barra']}, {fm(v['x'], 0)}" + (' (móvil)' if v.get('movil') else ''), alias(v['pos']), v['lc'], f"{c} ({fm(NU[c], 2)})",
                fm(v['sig'], 1), fm(v['tau'], 1), fm(v['U'] * 235, 1), pct(v['U']), fm(v['n'], 2))
B['TABLA_BARRAS'] = [fila_g(s) for s in sorted(peor, key=lambda s: -peor[s][1]['U'])]
B['TABLA_HEB'] = [fila(f"{c} ({fm(NU[c], 2)})", fm(v['x'], 0), fm(v['sig'], 1), fm(v['tau'], 1), pct(v['U']), fm(v['n'], 2)) for c, v in sorted(heb_m.items())]
nomUC = lambda s: NOMBRE.get(s, s).replace(' (fuera del empalme central)', '')
B['TABLA_UC'] = [fila(nomUC(s), u['barra'], alias(u['pos']), u['lc'], u['eq'], '', fm(u['uc'], 2), pct(u['uc'] * PHI)) for s, u in sorted(UCp.items(), key=lambda x: -x[1]['uc'])]
cE, ej = peor[smax]
P.update(ej_nombre=NOMBRE.get(smax, smax), ej_barra=ej['barra'], ej_x=fm(ej['x'], 0), ej_pos=alias(ej['pos']), ej_lc=ej['lc'], ej_caso=cE, ej_nu=fm(NU[cE], 2),
         ej_movil=', rueda corrida a la posición más desfavorable' if ej.get('movil') else '', VJ=fm(VJ, 0), UJ=fm(UJ, 2),
         ej_sig=fm(ej['sig'], 1), ej_tau=fm(ej['tau'], 1), ej_scp=fm(ej['U'] * 235, 1), ej_U=pct(ej['U']), ej_Uf=fm(ej['U'], 3), ej_n=fm(ej['n'], 2),
         tiro=fm(tiro_max, 1), n_tiro=n_tiro, rueda=fm(rueda, 1), rueda_s=fm(rueda_s, 1),
         lectura_barras=(f"Todas las barras del puente verifican la resistencia: máximo {pct(Umax)} en {NOMBRE.get(smax, smax)}, con $n={fm(ej['n'], 2)}\\ge{fm(NU[cE], 2)}$. "
                         if Umax <= 1 else f"\\textbf{{No verifica}}: {NOMBRE.get(smax, smax)} llega a {pct(Umax)}. ") +
                        f"Respecto de la Rev.~1 (69~\\%, riel HEB en una estación de RISA) cambia por los puntos entre estaciones y la rueda móvil.",
         recomendacion=(f"Resistencia (§5.3): las barras del puente {'verifican' if Umax <= 1 else 'no verifican'}, máximo {pct(Umax)} en {NOMBRE.get(smax, smax)} "
                        f"(Shigley $n={fm(ej['n'], 2)}$ contra $\\nu={fm(NU[cE], 2)}$). Estabilidad CIRSOC 301: {pct(UCmax)}. "
                        f"Los factores quedan explícitos en la tabla~\\ref{{tab:factores}}: $\\nu$ se aplica una vez en la ISO; en CIRSOC/AISC se suma $\\phi$ por criterio aprobado. "
                        f"La resistencia no es la limitante del riel HEB: lo es la fatiga con la rueda móvil (memoria de fatiga de barras Rev.~9)."))
B['TABLA_RESUMEN'] = [fila('Barras del puente (§5.3)', f"{NOMBRE.get(smax, smax)}: $\\sigma_{{cp}}={fm(ej['U'] * 235, 1)}\\MPa$, uso {pct(Umax)}, $n={fm(ej['n'], 2)}$", estado(Umax)),
                      fila('Estabilidad (CIRSOC 301)', f"{nomUC(sUC)}: uso {pct(UCmax)}", estado(UCmax)),
                      fila('Vuelco (§9)', f"Tiro máximo {fm(tiro_max, 1)}\\,kN por apoyo: garras (sin diseñar)", '\\conf')]
B['PENDIENTES'] = ['\\item Garra antivuelco del puente para el tiro de esta memoria.', '\\item Control de pesos finales (§8).',
                   '\\item Code check de estabilidad con la rueda móvil en el riel HEB (RISA no la incluye).', '\\item Empalme central del riel (U4) con la envolvente de \\texttt{empalme\\_riel.json}: hilo de nudos.', '\\item Revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{resist\\_datos.py}: tensiones en todo punto, rueda móvil y code check de RISA.',
                '\\item \\texttt{recon.py}, \\texttt{movil.py} (fatiga de barras Rev.~9): reconstrucción de esfuerzos y carga móvil.',
                '\\item \\texttt{global\\_datos.json} (\\_cargas-v19): reacciones y vuelco de la Rev.~1.', '\\item \\texttt{calc.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados con su fuente', 'Hecho (RISA V19, catálogo, IRAM-IAS)'),
                  fila('Cláusulas leídas y aplicadas', 'Hecho (ISO §4, §5.1, §5.3, §5.4 y tabla 6 leídos el 9/12)'),
                  fila('Unidades controladas', 'Hecho'), fila('Aritmética por código', 'Hecho'),
                  fila('Orden de magnitud', 'Hecho (\\texttt{assert}; $n=\\nu/U$)'),
                  fila('Revisión independiente', 'Pendiente'), fila('Registro de supuestos', 'Hecho')]
SUP = [dict(id='S1', dato='Garra antivuelco del puente', valor=f'sin diseñar; {fm(tiro_max, 1)} kN por apoyo', fuente='Esta memoria', impacto='Vuelco (§9)', estado='a definir'),
       dict(id='S2', dato='Peso del puente fabricado', valor='el del modelo (BLC 26)', fuente='Control de §8 pendiente', impacto='Todas si difiere más de 5\\,\\%', estado='a verificar'),
       dict(id='S3', dato='Entre ejes de la testera', valor='3000 mm (modelo RISA)', fuente='Real ≈ 2300 mm', impacto='Reparto entre ruedas', estado='a verificar')]
build(str(AQUI), 'memoria-puente-iso5049-rev2', P, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
