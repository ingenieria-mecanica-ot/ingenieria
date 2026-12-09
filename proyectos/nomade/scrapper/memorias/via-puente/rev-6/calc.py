"""Memoria 04 — Vía del puente (opción D1) con cargas RISA V19. Rev. 6 (sigue a la Rev. 5)."""
import json, sys
sys.path.insert(0, '/home/claude/risa')
from memlib import fm, pct, estado, fila, build
from via_fe import k0, Bd, Ld, Hd, sep, Wd, I, W

r = json.load(open('via_v19.json'))
A = Bd * Ld
d1, d2 = r['D1'], r['D2']
Ut, UtI, Ur, lev = d1['Ut_S'], d1['Ut_I'], d1['Ur'], d1['lev']
r.update(q=d1['q_I'], Rdur=d1['Rdur_I'], M=d1['M'], sig=d1['sig'])
pos = lambda s: s.replace('_', ' / ').replace('IZQUIERDA', 'IZQ')
cS, cD, cI = r['casos_S'], r['casos_D'], r['casos_CI']
P = dict(titulo='Vía del puente: verificación con las cargas V19', subtitulo='Opción D1: durmiente corto de hormigón 1080×260×260 c/350, riel A75 de 24 m',
         titulo_corto='Vía del puente (V19)', rev='6', fecha='8 de diciembre de 2026',
         norma_base='FEM 2.131/2.132 · ISO 5049-1:1994 (cargas)', normas_compl='IRAM-IAS U 500-503:2012; DIN 536-1 (fuente secundaria)',
         origen_cargas='RISA V19 integrado: reacciones de los 4 apoyos, 14 corridas', origen_geometria='STEP del 01/12 (franja disponible, memoria Rev. 5)',
         scripts='\\texttt{via\\_fe.py}, \\texttt{via\\_v19.py}, \\texttt{calc.py}',
         objeto=('Verificar la vía del puente con la opción recomendada en la Rev.~5 (D1: durmiente corto de hormigón 1080×260×260 cada 350 mm, sin anclajes) '
                 'con las cargas de rueda de RISA V19: presión en la tosca, tensión del riel A75 y levantamiento bajo el tiro de vuelco. '
                 'El espacio disponible, las alternativas y los costos no dependen de las cargas y quedan como en la Rev.~5.'),
         fuera_alcance='costos y comparación de alternativas (Rev.~5); flexión del durmiente (la certifica el proveedor); fijación W14.',
         recomendacion=(f"Con V19, D1 no cumple el criterio del proyecto (todo $\\le70\\,\\%$): tosca {pct(UtI)} con el caso I sin $\\nu$ y riel A75 {pct(Ur)} (con $0{{,}}5k$). "
                        f"Las dos verifican la resistencia. D2 (1080×260×220 c/300) da tosca {pct(d2['Ut_I'])} y riel {pct(d2['Ur'])}: cumple en la tosca y queda a 0,7 puntos en el riel. "
                        "Decidir: aceptar D1 o D2 con el riel apenas sobre 70\\,\\% (cota con $0{,}5k$), o acortar la separación a 250–280 mm."))
B = {}
B['CASOS'] = [fila('Tosca', 'presión bajo el durmiente, caso I sin $\\nu$ y servicio'), fila('Riel', 'flexión del A75, ruedas $\\times\\nu$'), fila('Levantamiento', 'tiro de vuelco, rueda a $\\ge1{,}0$ m del extremo')]
NOC = '\\textcolor{bad}{\\textbf{> 70\\,\\%}}'
B['RESUMEN_PORTADA'] = [fila('Tosca, caso I sin $\\nu$ (criterio 70\\,\\%)', pct(UtI), NOC if UtI > 0.7 else '\\cumple'), fila('Riel A75 (criterio 70\\,\\%)', pct(Ur), NOC if Ur > 0.7 else '\\cumple'),
                        fila('Levantamiento (1,4 mm)', fm(lev, 2) + ' mm', estado(lev / 1.4))]
B['REVISIONES'] = [fila('1–4', '2 de diciembre de 2026', 'Modelo, espacio real de los STEP, alternativas, chapas y costos.'),
                   fila('5', '2 de diciembre de 2026', 'Cinco contendientes; D1 recomendado (tosca 67,0\\,\\%, riel 67\\,\\%, levantamiento 0,62 mm).'),
                   fila('6', P['fecha'], 'Cargas RISA V19 (14 corridas): par de ruedas de la testera (entre ejes 3,0 m) en lugar de una rueda sola; presión con el peso del durmiente incluido. Modelo reconstruido y validado contra la Rev.~5. Plantilla del departamento.')]
B['TABLA_NORMAS'] = [fila('FEM 2.131/2.132', 'Cargas de rueda y vía (criterio de la Rev.~5)', 'En el proyecto'),
                     fila('ISO 5049-1:1994', 'Casos de carga y $\\nu$ de las reacciones de RISA; §9 vuelco', 'En el proyecto'),
                     fila('DIN 536-1', 'A75: $I_x=531\\,\\mathrm{cm^4}$, $W_x=88{,}41\\,\\mathrm{cm^3}$, 56,2 kg/m, $R_e\\ge440\\MPa$', 'Fuente secundaria (S15)')]
B['INTERPRETACIONES'] = ['\\item Levantamiento admisible: 70\\,\\% de 2 mm (tolerancia de vía FEM 6-2.3), medido desde la vía asentada, rueda a $\\ge1{,}0$ m del extremo del riel. — Estado: \\conf{} (S14 de la Rev.~5).']
B['TABLA_DATOS'] = [fila('Tosca: presión admisible', '$196{,}2\\kPa$ (2 kg/cm²); criterio 70\\,\\%', 'Decisión del 25/11'),
                    fila('Módulo de balasto', f"$k={fm(k0/1e6,1)}$ MN/m³, envolvente $0{{,}}5k$–$2k$\\supu{{S17}}", 'Rev.~5 (FEA R4)'),
                    fila('Durmiente', f"{fm(Ld*1e3,0)}×{fm(Bd*1e3,0)}×{fm(Hd*1e3,0)} c/{fm(sep*1e3,0)}; peso {fm(Wd/1e3,2)} kN\\supu{{S16}}", 'Rev.~5, D1'),
                    fila('Riel A75', '$I=531\\,\\mathrm{cm^4}$, $W=88{,}41\\,\\mathrm{cm^3}$, $R_e=440\\MPa$\\supu{S15}', 'DIN 536-1'),
                    fila('Ruedas de servicio (par)', f"{fm(cS[0][0],1)} + {fm(cS[0][1],1)}; {fm(cS[1][0],1)} + {fm(cS[1][1],1)} kN", f"RISA V19, LC {cS[0][3]}/{cS[1][3]}"),
                    fila('Ruedas $\\times\\nu$ (par)', f"{fm(cD[0][0],1)} + {fm(cD[0][1],1)}; {fm(cD[1][0],1)} + {fm(cD[1][1],1)} kN", f"RISA V19, LC {cD[0][3]}/{cD[1][3]}"),
                    fila('Tiro de vuelco', f"$U={fm(r['U'],2)}\\kN$", 'RISA V19, LC 69–93'),
                    fila('Entre ejes de la testera', '3,0 m', 'Apoyos de RISA en $z=+1900$ y $-1100$')]
body = r"""
% =====================================================================
\section{Cargas}
% =====================================================================
Las reacciones de RISA V19 son por rueda: dos apoyos por riel, separados 3,0 m (las dos ruedas de la testera). Se toman, en cada riel, los pares simultáneos de la misma corrida y combinación: el de mayor suma y el que contiene la rueda más cargada.
\begin{table}[H]\centering\small\caption{Pares de ruedas usados [kN].}
\begin{tabular}{@{}llrrl@{}}\toprule
Uso & Criterio & Rueda 1 & Rueda 2 & Corrida / LC\\\midrule
""" + "\n".join(fila('Tosca (servicio)', t, fm(c[0], 1), fm(c[1], 1), f"{pos(c[2])} / {c[3]}") for t, c in zip(('mayor suma', 'rueda máxima'), cS)) + "\n" + \
"\n".join(fila('Riel ($\\times\\nu$)', t, fm(c[0], 1), fm(c[1], 1), f"{pos(c[2])} / {c[3]}") for t, c in zip(('mayor suma', 'rueda máxima'), cD)) + r"""
\bottomrule\end{tabular}\end{table}
Respecto de la Rev.~5: la rueda de servicio pasa de 100 a 99,0 kN; la mayorada, de 153,8 a 152,4 kN; el tiro, de 10,6 a """ + fm(r['U'], 1) + r""" kN. La Rev.~5 cargaba una rueda sola; acá se carga el par de la testera.

% =====================================================================
\section{Modelo}
% =====================================================================
El riel es una viga de Euler–Bernoulli de 24 m (elementos de 25 mm) sobre los durmientes, que son cuerpos rígidos apoyados en la tosca con un resorte que solo trabaja a compresión, $K=k\,B\,L$. El peso del riel y de los durmientes actúa siempre; si un durmiente se despega, cuelga del riel. Se resuelve por conjunto activo hasta que ningún resorte quede traccionado. La presión en la tosca es la fuerza del durmiente sobre su área de apoyo, por el factor de reparto transversal de la Rev.~5 (1,008 para D1):
\[
q=\frac{R_{dur}}{B\,L}\cdot1{,}008\ \le\ 0{,}70\cdot196{,}2\kPa,\qquad \sigma_{riel}=\frac{M_{max}}{W}\ \le\ 0{,}70\,R_e
\]
El par de ruedas se corre cada 50 mm entre 1,0 m del extremo y el otro extremo, para $0{,}5k$, $k$ y $2k$.

\textbf{Validación contra la Rev.~5.} Con una rueda sola de 100 kN el modelo da $q=""" + fm(r['val_q_neto'], 1) + r"""\kPa$ sin el peso del durmiente (Rev.~5: 130,5\,kPa) y levantamiento """ + fm(r['val_lev'], 2) + r""" mm con 10,6 kN (Rev.~5: 0,62). Con el peso del durmiente, que la tosca también soporta, la misma rueda da $""" + fm(r['val_q'], 1) + r"""\kPa$: en esta revisión se incluye (del lado seguro).

% =====================================================================
\section{Verificación}
% =====================================================================
\begin{gather*}
q_I=\frac{""" + fm(d1['Rdur_I'] / 1e3, 2) + r"""\cdot10^3}{""" + fm(A, 4) + r"""}\cdot1{,}008=""" + fm(d1['q_I'], 1) + r"""\kPa\ \Rightarrow\ \resultado{""" + pct(UtI) + r"""}\quad(\text{caso I sin }\nu;\ \text{criterio }70\,\%)\\
\sigma_{riel}=\frac{""" + fm(d1['M'] / 1e3, 2) + r"""\kNm}{88{,}41\cdot10^{3}\,\mathrm{mm^3}}=""" + fm(d1['sig'], 1) + r"""\MPa\ \Rightarrow\ \frac{""" + fm(d1['sig'], 1) + r"""}{440}=\resultado{""" + pct(Ur) + r"""}\quad(\text{criterio }70\,\%)\\
\delta_{lev}=\resultado{""" + fm(lev, 2) + r"""\mm}\ \le\ 1{,}4\mm\quad\text{\cumple}
\end{gather*}
El momento del riel se toma de las fuerzas de extremo de cada elemento ($k_e\,d$), que capturan el pico bajo la rueda (revisión independiente). La tosca se verifica con el caso I sin $\nu$ (pares de LC 8–17 divididos por 1,5), que envuelve a las combinaciones de servicio (""" + pct(Ut) + r""").
\begin{table}[H]\centering\small\caption{D1 (Rev.~5 y V19) y D2 con V19.}
\begin{tabular}{@{}lrrrl@{}}\toprule
Verificación & D1 Rev.~5 & D1 V19 & D2 V19 & Nota\\\midrule
Tosca, servicio & 67,0\,\% & """ + pct(Ut) + r""" & """ + pct(d2['Ut_S']) + r""" & con el peso del durmiente\\
Tosca, caso I sin $\nu$ & — & """ + pct(UtI) + r""" & """ + pct(d2['Ut_I']) + r""" & rige\\
Riel A75 & 67\,\% & """ + pct(Ur) + r""" & """ + pct(d2['Ur']) + r""" & par de ruedas, $0{,}5k$\\
Levantamiento & 0,62 mm & """ + fm(lev, 2) + r""" mm & """ + fm(d2['lev'], 2) + r""" mm & tiro menor\\\bottomrule
\end{tabular}\end{table}
Con el criterio del proyecto (todo $\le70\,\%$), D1 no cumple ni en la tosca ni en el riel; las dos verifican la resistencia. D2 cumple en la tosca y queda 0,7 puntos por encima en el riel, con la cota baja del módulo de balasto.
"""
B['TABLA_RESUMEN'] = [fila('Tosca (D1)', f"{fm(d1['q_I'],1)} kPa: {pct(UtI)} de 196,2 kPa (criterio 70\\,\\%)", NOC if UtI > 0.7 else '\\cumple'),
                      fila('Riel A75 (D1)', f"{fm(d1['sig'],1)} MPa: {pct(Ur)} de $R_e$ (criterio 70\\,\\%)", NOC if Ur > 0.7 else '\\cumple'),
                      fila('Levantamiento (D1)', f"{fm(lev,2)} mm de 1,4 mm", estado(lev / 1.4)),
                      fila('D2 (c/300)', f"tosca {pct(d2['Ut_I'])}, riel {pct(d2['Ur'])}", NOC if d2['Ur'] > 0.7 else '\\cumple')]
B['PENDIENTES'] = ['\\item Decidir: D1 o D2 con el riel apenas sobre 70\\,\\% (cota $0{,}5k$), o separación menor.', '\\item Cotización del durmiente a medida (Rev.~5).',
                   '\\item Confirmar que la rueda queda a $\\ge1{,}0$ m del extremo del riel (topes de fin de vía).', '\item Revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{via\\_fe.py}: modelo de la vía (reconstruido, validado contra la Rev.~5).', '\\item \\texttt{via\\_v19.py}: cargas V19 y barridos.', '\\item \\texttt{calc.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos cotejados con su fuente', 'Hecho (RISA V19; Rev.~5)'), fila('Cláusulas leídas', 'No en esta sesión: valores de la Rev.~5 (FEM, DIN 536-1)'), fila('Unidades', 'Hecho'),
                  fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho (validación contra la Rev.~5)'), fila('Revisión independiente', 'Agente que no participó (08/12); observaciones corregidas en esta revisión'), fila('Registro de supuestos', 'Hecho')]
SUP = [dict(id='S14', dato='Levantamiento admisible', valor='2 mm desde el asiento; rueda a $\\ge1{,}0$ m del extremo', fuente='FEM 6-2.3 (Rev. 5)', impacto='Crítico', estado='a verificar'),
       dict(id='S15', dato='$R_e$ del A75 grado 880', valor='440 MPa', fuente='DIN 536-1, fuentes secundarias', impacto='Riel', estado='a verificar'),
       dict(id='S16', dato='Hormigón', valor='2400 kg/m³', fuente='Valor usual', impacto='Peso y levantamiento', estado='a verificar'),
       dict(id='S17', dato='Módulo de balasto', valor='44,8 MN/m³ ($\\times0{,}5$–2)', fuente='FEA R4 (Rev. 5); no hay ensayo de placa (decisión 08/12)', impacto='Tosca, riel, levantamiento', estado='a verificar')]
build('.', 'memoria-via-puente-rev6', P, B, body, dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
