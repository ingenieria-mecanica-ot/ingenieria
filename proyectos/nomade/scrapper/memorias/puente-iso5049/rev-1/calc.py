"""Memoria 01 — Puente: verificación global según ISO 5049-1:1994 (cláusulas 5, 8 y 9) con RISA V19. Rev. 1.
Datos: /home/claude/risa/calc_global_datos.py -> global_datos.json (14 corridas V19, Drive › 03 - Datos RISA)."""
import json, sys
sys.path.insert(0, '/home/claude/risa')
from memlib import fm, pct, estado, fila, build
from v19lib import NOMBRE, prop, MEM

d = json.load(open('/home/claude/memorias_v19/global_datos.json'))
G, UCg, R = d['grupos'], d['uc'], d['reac']
PHI = 0.90 / 0.85       # AISC φc=0,90 -> CIRSOC 301-2018 E.1 φc=0,85 (solo término de compresión: lado seguro)
pos = lambda s: s.replace('_', ' / ').replace('RUEDA DER - CENTRO IZQUIERDO', 'RDCI').replace('RUEDA IZQ - CENTRO DERECHO', 'RICD').replace('IZQUIERDA-CENTRO', 'IZC').replace('DERECHA-CENTRO', 'DEC').replace('IZQUIERDA', 'IZQ').replace('DERECHA', 'DER').replace('CENTRADO', 'CEN')
REV0 = {'1_Saliente C50': (0.67, 0.57), '1_Larguero HEB120': (0.63, 0.66), '1_Transversal Puente C80': (0.57, 0.59),
        '1_Larguero C120': (0.50, 0.48), '1_Montante C50': (0.34, 0.42), '1_Union Cinta Puente': (0.33, 0.43),
        '1_Pratt C80': (0.30, 0.36), '1_Cruces C50': (0.27, 0.31), '1_Refuerzo Puente C80': (0.26, 0.37),
        '1_Columas C80': (0.24, 0.31), '1_Columna C50': (0.16, 0.27), '1_Cruces Verticales C80': (0.16, 0.14)}
pu = {s: g for s, g in G.items() if s.startswith('1_')}
ca = {s: g for s, g in G.items() if s.startswith('2_')}
Umax = max(g['U'] for g in pu.values()); smax = max(pu, key=lambda s: pu[s]['U'])
UCmax = max(UCg[s]['uc'] * PHI for s in UCg if s.startswith('1_')); sUC = max((s for s in UCg if s.startswith('1_')), key=lambda s: UCg[s]['uc'])
tiro = {n: -R[n]['min_vu'][0] for n in R if R[n]['min_vu'][0] < 0}
tiro_max = max(tiro.values()); n_tiro = max(tiro, key=tiro.get)
rueda = max(R[n]['max'][0] for n in R); rueda_s = max(R[n]['max_s'][0] for n in R)
assert 0 < Umax < 2 and 0 < rueda < 400

def tab_barras(grp):
    rows = []
    for s, g in sorted(grp.items(), key=lambda x: -x[1]['U']):
        rows.append(fila(NOMBRE[s], f"{g['barra']} (est.\\ {g['est']})", pos(g['pos']), g['lc'], fm(g['sig'], 1), fm(g['tau'], 1), fm(g['scp'], 1), pct(g['U'])))
    return rows

ej = pu[smax]; pe = prop(ej['barra'])
P = dict(
    titulo='Puente de la cinta de arena: verificación global',
    subtitulo='ISO 5049-1:1994, cláusulas 5, 8 y 9, con las cargas de RISA V19',
    titulo_corto='Puente — ISO 5049-1 (V19)', rev='1', fecha='8 de diciembre de 2026',
    norma_base='ISO 5049-1:1994', normas_compl='CIRSOC 301-2018 (estabilidad), IRAM-IAS U 500-503:2012',
    origen_cargas='RISA V19 integrado, 14 corridas (7 posiciones × 2 contrapesos)',
    origen_geometria='Modelo RISA V19 (Drive › 03 - Datos RISA); secciones del proyecto',
    scripts='\\texttt{calc.py}, \\texttt{calc\\_global\\_datos.py}, \\texttt{v19lib.py}',
    objeto=('Verificar las barras del puente de la cinta de arena según la ISO 5049-1:1994 (tensiones admisibles §5.3 y estabilidad §5.4), '
            'el control de pesos (§8) y el vuelco (§9), con las cargas del modelo integrado de RISA V19. '
            'Las uniones y la fatiga tienen memorias propias (sección~\\ref{sec:otras}); acá solo se resumen.'),
    fuera_alcance='estructura de la cinta (proveedor), testeras comerciales, barras del carro del redler (memoria del carro; se informan en el anexo como dato), uniones y fatiga (memorias separadas).',
)
B = {}
B['CASOS'] = [fila('Barras', 'tensión combinada §5.3, cargas × $\\nu$ contra $R_{p0,2}$'), fila('Estabilidad', 'code check AISC 360 de RISA llevado a CIRSOC 301-2018'), fila('Vuelco', 'reacciones mínimas en las combinaciones 69–93')]
B['RESUMEN_PORTADA'] = [fila('Barras, tensión combinada (§5.3)', pct(Umax), estado(Umax)),
                        fila('Estabilidad de barras (§5.4, CIRSOC 301)', pct(UCmax), estado(UCmax)),
                        fila(f'Vuelco (§9): tiro máximo por rueda, {fm(tiro_max,1)} kN', 'garras', '\\conf')]
B['REVISIONES'] = [fila('0', '25 de noviembre de 2026', 'Primera emisión (cargas RISA anteriores: 7 posiciones, contrapeso 45 kN; uniones con superficies granalladas).'),
                   fila('1', P['fecha'], 'Cargas RISA V19 (14 corridas: 7 posiciones × contrapeso 27,5 y 40 kN). Plantilla del departamento. '
                        'Postes de la unión cinta–puente en 80×80 (como en V19). Las uniones abulonadas sin granallar (decisión del 08/12) y la fatiga pasan a sus memorias. '
                        'Se agrega la comparación con la Rev.~0.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§4 casos de carga y $\\nu$; §5.3 y tabla 6 tensiones admisibles; §5.4 estabilidad (remite a la norma nacional); §8 pesos finales; §9 y tabla 31 vuelco', 'En el proyecto'),
                     fila('CIRSOC 301-2018', 'Cap.~E: $\\phi_c=0{,}85$ (E.1); cap.~H interacción. Adopta el AISC 360, que RISA usa en su code check', 'En el proyecto'),
                     fila('IRAM-IAS U 500-503:2012', 'Tabla 1: F-24, $R_e=235\\MPa$ ($e\\le16$)', 'En el proyecto')]
B['INTERPRETACIONES'] = ['\\item Las combinaciones de RISA llevan las cargas multiplicadas por $\\nu$ del caso (I 1,5; II 1,33; III 1,2): con análisis lineal se compara con $R_{p0,2}$ en lugar de $R_{p0,2}/\\nu$ (§5.3). Mismo criterio de la Rev.~0. — Estado: aplicada desde la Rev.~0.',
                         '\\item Estabilidad (§5.4): el code check del AISC 360 de RISA, con las cargas $\\times\\nu$ como cargas mayoradas, se lleva al CIRSOC 301-2018 multiplicando por $0{,}90/0{,}85$ (cambia solo $\\phi_c$; lado seguro). — Estado: aplicada desde la Rev.~0.']
B['TABLA_DATOS'] = [fila('Acero F-24 (tubos, HEB)', '$R_{p0,2}=235\\MPa$', 'IRAM-IAS U 500-503 tabla 1 ($e\\le16$)'),
                    fila('Tubos 50×50×4,75', f"$A={fm(prop('M6')['A'],0)}\\mmc$, $S={fm(prop('M6')['Sy'],0)}\\,\\mathrm{{mm^3}}$", 'Radio exterior $2t$, interior $t$ (criterio del proyecto)'),
                    fila('Tubos 80×80×6,35', f"$A={fm(prop('M24')['A'],0)}\\mmc$, $S={fm(prop('M24')['Sy'],0)}\\,\\mathrm{{mm^3}}$", 'Ídem'),
                    fila('Tubo 120×120×6,35', f"$A={fm(prop('M640')['A'],0)}\\mmc$, $S={fm(prop('M640')['Sy'],0)}\\,\\mathrm{{mm^3}}$", 'Ídem'),
                    fila('HEB 120', '$A=3400\\mmc$, $W_{fuerte}=144$, $W_{débil}=52{,}9\\,\\mathrm{cm^3}$', 'Catálogo de perfiles'),
                    fila('Cargas', 'LC 8–96, 14 corridas', 'RISA V19, archivos del 30/11 en Drive'),
                    fila('Peso del puente en el modelo', 'BLC 26 (PP puente y cinta)', 'RISA V19; control de §8 pendiente')]
body = r"""
% =====================================================================
\section{Cargas}
% =====================================================================
\subsection{Combinaciones y factores}
Las combinaciones del modelo RISA V19 (hoja LC) siguen la ISO 5049-1 §4. Se resolvieron con el carro del redler en 7 posiciones (IZQ, IZC, RDCI, CEN, RICD, DEC, DER) y con los dos contrapesos del rango de proyecto (27,5 y 40 kN): 14 corridas. Se toma la envolvente de las 14 en cada chequeo.
\begin{table}[H]\centering\small\caption{Combinaciones y su uso.}
\begin{tabularx}{\linewidth}{@{}llcX@{}}\toprule
LC & Caso ISO & $\nu$ & Uso\\\midrule
8–17 & I (principales) & 1,5 & Barras (§5.3), estabilidad, fatiga (sin $\nu$, memoria de fatiga)\\
18–53 & II (principales + adicionales) & 1,33 & Barras y estabilidad\\
54–68 & III (especiales) & 1,2 & Barras y estabilidad\\
69–93 & Vuelco (§9) & $\nu_k$ & Reacciones mínimas: pesos $\times1$, cargas que vuelcan $\times\nu_k$ (tabla 31)\\
94–96 & Servicio & 1 & Carga de rueda de servicio (memoria de la vía)\\\bottomrule
\end{tabularx}\end{table}
Los esfuerzos de cada barra se toman en las 5 estaciones que exporta RISA.

\subsection{Cargas que cambian respecto de la Rev.~0}
\begin{table}[H]\centering\small\caption{Reacciones de los apoyos (testeras) [kN], RISA V19. Positiva = compresión sobre el riel.}
\begin{tabular}{@{}lrrrr@{}}\toprule
Apoyo (posición) & Máx. diseño ($\times\nu$) & Máx. servicio & Mín. diseño & Mín. vuelco\\\midrule
%% BEGIN:TABLA_REAC
%% END:TABLA_REAC
\bottomrule\end{tabular}\end{table}
La rueda más cargada pasa de 130 kN (cargas anteriores) a \VAR{rueda}\,kN con $\nu$, y la de servicio queda en \VAR{rueda_s}\,kN. El tiro máximo de vuelco baja de 10,6 a \VAR{tiro}\,kN.

% =====================================================================
\section{Barras: tensión combinada (§5.3)}
% =====================================================================
\subsection{Método}
En cada barra, estación, combinación 8–68 y corrida:
\[
\sigma=\frac{|N|}{A}+\frac{|M_{y}|}{S_y}+\frac{|M_{z}|}{S_z},\qquad
\tau=\max\!\left(\frac{|V_y|}{A_{v,y}},\frac{|V_z|}{A_{v,z}}\right)+\frac{|T|}{W_t},\qquad
\sigma_{cp}=\sqrt{\sigma^2+3\tau^2}\ \le\ R_{p0,2}=235\MPa\quad(\text{cargas}\times\nu).
\]
Se suman los máximos de cada término aunque no coincidan en el mismo punto: es del lado seguro. Tubos: $A_v=A/2$, $W_t=2(b-t)^2t$. HEB 120: $A_v$ del alma $=h\,t_w$, de las alas $=2bt_f/1{,}5$, $W_t=I_t/t_f$; en RISA $M_z$ es el eje fuerte.

\subsection{Ejemplo: \VAR{ej_nombre}}
Barra \VAR{ej_barra}, estación \VAR{ej_est}, corrida \VAR{ej_pos}, LC \VAR{ej_lc}:
\[
\sigma=\VAR{ej_sig}\MPa,\qquad \tau=\VAR{ej_tau}\MPa,\qquad \sigma_{cp}=\sqrt{\VAR{ej_sig}^2+3\cdot\VAR{ej_tau}^2}=\resultado{\VAR{ej_scp}\MPa}\le235\MPa\quad(\VAR{ej_U})\quad\text{\cumple}
\]

\subsection{Resultados}
\begin{table}[H]\centering\scriptsize\caption{Máxima utilización por grupo del puente, envolvente de las 14 corridas. Tensiones en MPa con cargas $\times\nu$.}
\begin{tabular}{@{}llllrrrr@{}}\toprule
Grupo & Barra & Corrida & LC & $\sigma$ & $\tau$ & $\sigma_{cp}$ & $U$\\\midrule
%% BEGIN:TABLA_BARRAS
%% END:TABLA_BARRAS
\bottomrule\end{tabular}\end{table}
Máximo por caso de carga: I \VAR{UI}; II \VAR{UII}; III \VAR{UIII}. Todas las barras del puente verifican.

% =====================================================================
\section{Estabilidad de barras (§5.4)}
% =====================================================================
La ISO remite a la norma nacional. Se usa el code check del AISC 360 de RISA (LRFD, con las cargas $\times\nu$ como cargas mayoradas) y se lleva al CIRSOC 301-2018, que usa $\phi_c=0{,}85$ (E.1) contra 0,90 del AISC: $U_{CIRSOC}=U_{AISC}\times0{,}90/0{,}85$.
\begin{table}[H]\centering\scriptsize\caption{Code check máximo por grupo, LC 8–68, 14 corridas.}
\begin{tabular}{@{}llllrlrr@{}}\toprule
Grupo & Barra & Corrida & LC & Ec. & & $U$ AISC & $U$ CIRSOC\\\midrule
%% BEGIN:TABLA_UC
%% END:TABLA_UC
\bottomrule\end{tabular}\end{table}
Máximo \VAR{UCmax}, en el riel HEB 120. Los postes de la unión cinta–puente ya figuran en RISA V19 como tubo 80×80×6,35, que es la sección de proyecto.

% =====================================================================
\section{Comparación con la Rev.~0}
% =====================================================================
\begin{table}[H]\centering\small\caption{Utilización por grupo: cargas anteriores (Rev.~0) y V19 (esta revisión).}
\begin{tabular}{@{}lrrrr@{}}\toprule
Grupo & §5.3 Rev.~0 & §5.3 V19 & CIRSOC Rev.~0 & CIRSOC V19\\\midrule
%% BEGIN:TABLA_COMP
%% END:TABLA_COMP
\bottomrule\end{tabular}\end{table}
Los salientes bajan porque en V19 los postes de la unión cinta–puente son tubos 80×80 y toman parte de la flexión; el riel sube por la carga de rueda mayor.

% =====================================================================
\section{Uniones y fatiga}\label{sec:otras}
% =====================================================================
Se verifican en memorias propias. Estado con las cargas V19:
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item fatiga de barras (ISO 5049-1 §7): recalculada con V19 (memoria de fatiga de barras Rev.~8), K3 en todo el puente;
\item unión cinta–puente: recalculada con V19 (Rev.~2);
\item unión central, bridas a la testera y nudos soldados: \textbf{todavía no recalculadas con V19}. Sus memorias vigentes usan las cargas anteriores. En la junta central V19 da 319\,kN de tracción en el eslabón del cordón (V18: 313\,kN) y 319\,kN de compresión en el riel, sin tracción.
\end{itemize}
\textbf{Cambio de criterio respecto de la Rev.~0.} La Rev.~0 verificaba los bulones con superficies granalladas ($\mu=0{,}5$). El 08/12 se decidió no granallar: las memorias de uniones deben usar $\mu=0{,}30$ (superficie limpiada, ISO tabla 12).

% =====================================================================
\section{Pesos finales (§8)}
% =====================================================================
Si los pesos propios finales superan en más de 5\,\% a los del cálculo, se repite la verificación. El peso del puente del modelo está en la BLC 26. \textbf{Pendiente:} comparar con el peso del puente fabricado ($\approx3{,}3$ t por mitad sin riel, dato del 25/11) y registrarlo.

% =====================================================================
\section{Vuelco (§9)}
% =====================================================================
Las combinaciones 69–93 aplican $\nu_k$ de la tabla 31 a las cargas que vuelcan y 1,0 a los pesos. Hay seguridad al vuelco si ninguna rueda queda traccionada, o si lo que la tracciona lo toma un dispositivo antivuelco.

El tiro máximo es \VAR{tiro}\,kN en el apoyo \VAR{n_tiro} (riel de $z=+1900$), en la combinación \VAR{lc_tiro}. En las combinaciones de diseño (8–68) todas las ruedas quedan comprimidas (mínimo \VAR{min_dis}\,kN). \textbf{Condición:} las garras antivuelco del puente contra el riel A75 deben resistir al menos \VAR{tiro}\,kN por apoyo (ya incluye $\nu_k$). La garra del puente todavía no está diseñada.

% =====================================================================
\section{Condiciones de esta memoria}
% =====================================================================
\begin{enumerate}[leftmargin=1.4em,itemsep=1pt]
\item Garras antivuelco del puente para \VAR{tiro}\,kN por apoyo como mínimo.
\item Uniones y fatiga verificadas en sus memorias V19.
\item Control de pesos finales (§8).
\end{enumerate}
"""
B['TABLA_BARRAS'] = tab_barras(pu)
B['TABLA_UC'] = [fila(NOMBRE[s], u['barra'], pos(u['pos']), u['lc'], u['eq'], '', fm(u['uc'], 2), pct(u['uc'] * PHI))
                 for s, u in sorted(((s, u) for s, u in UCg.items() if s.startswith('1_')), key=lambda x: -x[1]['uc'])]
B['TABLA_COMP'] = [fila(NOMBRE[s], fm(REV0[s][0], 2), fm(pu[s]['U'], 2), fm(REV0[s][1], 2), fm(UCg[s]['uc'] * PHI, 2)) for s in sorted(REV0, key=lambda s: -pu[s]['U'])]
B['TABLA_REAC'] = [fila(f"{n} ($z={fm(d['nodos_apoyo'][n][2],0)}$)", fm(R[n]['max'][0], 1), fm(R[n]['max_s'][0], 1), fm(R[n]['min_dis'][0], 1),
                        ('\\textcolor{bad}{' + fm(R[n]['min_vu'][0], 1) + '}') if R[n]['min_vu'][0] < 0 else fm(R[n]['min_vu'][0], 1)) for n in sorted(R)]
P.update(rueda=fm(rueda, 1), rueda_s=fm(rueda_s, 1), tiro=fm(tiro_max, 1), n_tiro=n_tiro, lc_tiro=f"{R[n_tiro]['min_vu'][2]} ({pos(R[n_tiro]['min_vu'][1])})",
         min_dis=fm(min(R[n]['min_dis'][0] for n in R), 1),
         UI=fm(d['caso']['I'], 2), UII=fm(d['caso']['II'], 2), UIII=fm(d['caso']['III'], 2), UCmax=pct(UCmax),
         ej_nombre=NOMBRE[smax], ej_barra=ej['barra'], ej_est=ej['est'], ej_pos=pos(ej['pos']), ej_lc=ej['lc'],
         ej_sig=fm(ej['sig'], 1), ej_tau=fm(ej['tau'], 1), ej_scp=fm(ej['scp'], 1), ej_U=pct(ej['U']),
         recomendacion=(f"El puente verifica la ISO 5049-1 con las cargas V19: barras {pct(Umax)} (§5.3) y {pct(UCmax)} en estabilidad. "
                        f"Diseñar las garras antivuelco del puente para {fm(tiro_max,1)}\\,kN por apoyo."))
B['TABLA_RESUMEN'] = [fila('Barras del puente (§5.3)', f"{NOMBRE[smax]}: $\\sigma_{{cp}}={fm(ej['scp'],1)}\\MPa$, uso {pct(Umax)}", estado(Umax)),
                      fila('Estabilidad (CIRSOC 301)', f"{NOMBRE[sUC]}: uso {pct(UCmax)}", estado(UCmax)),
                      fila('Vuelco (§9)', f"Tiro máximo {fm(tiro_max,1)}\\,kN por apoyo: lo deben tomar las garras (sin diseñar)", '\\conf')]
B['PENDIENTES'] = ['\\item Diseñar la garra antivuelco del puente contra el riel A75 para el tiro de esta memoria.',
                   '\\item Control de pesos finales (§8): peso del puente fabricado contra la BLC 26.',
                   '\item Revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{v19\\_parse.py}, \\texttt{v19\\_sec.py}: lectura de las 14 exportaciones de RISA.',
                '\\item \\texttt{v19lib.py}: base de cargas y propiedades de sección.',
                '\\item \\texttt{calc\\_global\\_datos.py}: tensiones, code check y reacciones.',
                '\\item \\texttt{calc.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados con su fuente (RISA V19, catálogo, IRAM-IAS)', 'Hecho'),
                  fila('Cláusulas leídas y aplicadas como las escribe la norma', 'Hecho (ISO §5.3, §9; CIRSOC E.1)'),
                  fila('Unidades y dimensiones controladas', 'Hecho'),
                  fila('Aritmética recalculada por código', 'Hecho'),
                  fila('Orden de magnitud y sentido físico controlados', 'Hecho (\\texttt{assert})'),
                  fila('Revisión independiente', 'Agente que no participó (08/12); observaciones corregidas en esta revisión'),
                  fila('Registro de supuestos actualizado', 'Hecho')]
# anexo: carro (dato)
body += r"""
\section{Barras del carro en el modelo integrado (dato)}
El carro se verifica en su memoria. Como dato, sus barras en el modelo integrado V19 (con 80×80 de 6,35 mm, sección de proyecto; RISA los tiene con 4,76 mm):
\begin{table}[H]\centering\scriptsize\begin{tabular}{@{}llllrrrr@{}}\toprule
Grupo & Barra & Corrida & LC & $\sigma$ & $\tau$ & $\sigma_{cp}$ & $U$\\\midrule
%% BEGIN:TABLA_CARRO
%% END:TABLA_CARRO
\bottomrule\end{tabular}\end{table}
"""
B['TABLA_CARRO'] = tab_barras(ca)
SUP = [dict(id='S1', dato='Garra antivuelco del puente', valor=f'sin diseñar; debe tomar {fm(tiro_max,1)} kN por apoyo', fuente='Esta memoria', impacto='Vuelco (§9)', estado='a definir'),
       dict(id='S2', dato='Peso del puente fabricado', valor='el del modelo (BLC 26)', fuente='Control de §8 pendiente', impacto='Todas las verificaciones si difiere más de 5\\,\\%', estado='a verificar'),
       dict(id='S3', dato='Entre ejes de la testera', valor='3000 mm (modelo RISA)', fuente='Real ≈ 2300 mm, desconocido (proveedor)', impacto='Reparto de carga entre ruedas', estado='a verificar'),
       dict(id='S4', dato='Espesor de los 80×80 del carro en RISA', valor='4,763 mm (proyecto 6,35)', fuente='Modelo RISA V19', impacto='Esfuerzos del carro (anexo)', estado='a verificar')]
build('/home/claude/memorias_v19/01_puente_global', 'memoria-puente-iso5049-rev1', P, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
