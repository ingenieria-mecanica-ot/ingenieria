"""Memoria 06 — Topes de la barra de rodadura del carro: confirmación con RISA V19. Rev. 1 (sigue a la Rev. 0 del 02/12)."""
import sys, json
sys.path.insert(0, '/home/claude/risa')
from memlib import fm, pct, estado, fila, build
d = json.load(open('topes_datos.json')); k3, k4 = d['best']['K3'], d['best']['K4']; D = d['D']
P = dict(titulo='Topes de la barra de rodadura del carro del redler', subtitulo='Fatiga del riel HEB 120 en el extremo de cada tope y soldadura del tope — confirmación con RISA V19',
         titulo_corto='Topes de la barra de rodadura (V19)', rev='1', fecha='8 de diciembre de 2026', norma_base='ISO 5049-1:1994 (§6.1, §7, t.18–24)',
         normas_compl='CIRSOC 301-2018 Ap.~3 (complemento de fatiga); FEM 1.001 (fuente secundaria)', origen_cargas='RISA V19 (riel); RISA del carro (lateral de la rueda)',
         origen_geometria='HEB 120 de catálogo; tope □⅝″ × 200, filete a7', scripts='\\texttt{topes\\_datos.py}, \\texttt{calc.py}',
         objeto=('Confirmar con las 14 corridas de RISA V19 la verificación de la Rev.~0: fatiga del riel HEB 120 en el extremo de cada tope (caso A) y soldadura del tope bajo la lateral de la rueda (caso B). '
                 'El tope adoptado en la Rev.~0 es el cuadrado ⅝″ × 200 acostado, con filete a7 en calidad especial.'),
         fuera_alcance='placa de fin de carrera; tensión local del alma bajo la rueda (memoria del carro).',
         recomendacion='Se confirma la Rev.~0: tope □⅝″ × 200 acostado, filete a7 de calidad especial. El tope actual de planchuela de canto no verifica.')
B = {}
B['CASOS'] = [fila('Caso A', 'riel en el extremo del tope: 344 (K3, propuesto) / 442 (K4, actual)'), fila('Caso B', 'soldadura del tope (sin cambios: cargas del modelo del carro)')]
B['RESUMEN_PORTADA'] = [fila('Riel, tope □⅝″ (344, K3)', pct(k3['U']), estado(k3['U'])), fila('Riel, tope actual (442, K4)', fm(k4['U'], 2), estado(k4['U'])),
                        fila('Riel, CIRSOC Ap.~3 cat.~E', f"$D={fm(D[0],2)}$", estado(D[0])), fila('Soldadura del tope a7 (Rev.~0)', '23\\,\\% / 0,72', '\\cumple')]
B['REVISIONES'] = [fila('0', '2 de diciembre de 2026', 'Primera emisión.'), fila('1', P['fecha'], 'Confirmación con las 14 corridas V19: el riel da los mismos valores que la Rev.~0, que ya usaba las corridas con los dos contrapesos. Plantilla del departamento.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§7, t.18 (344, 442, 433), t.20 y t.21', 'En el proyecto'), fila('CIRSOC 301-2018 Ap.~3', 'Categoría E, Miner', 'En el proyecto')]
B['INTERPRETACIONES'] = ['\\item Caso 344 sin cordón del lado de la barra (la costura de punta cruza todo el ancho del tope). — Estado: \\conf{} (Rev.~0).',
                         '\\item Resultante del empuje lateral a media altura del tope ($e=h/2$). — Estado: \\conf{} (Rev.~0).',
                         '\\item Clases B/C por familia de ciclos (memoria de fatiga de barras Rev.~8, I-1). — Estado: \\conf.']
B['TABLA_DATOS'] = [fila('Riel HEB 120', '$A=3400\\mmc$, $W=144$ / $52{,}9\\,\\mathrm{cm^3}$', 'Catálogo'), fila('Tensiones del riel', 'LC 8–17 / 1,5, 28 barras × 5 estaciones × 4 esquinas', 'RISA V19'),
                    fila('Ciclos por locación', 'barrida 3\\,983; entrada a la pila 99\\,600', 'Memoria de fatiga Rev.~7 §3.3'), fila('Lateral de la rueda', '$F=9{,}8\\kN$ ($\\times\\nu$), $F_k=8{,}2\\kN$', 'RISA del carro (Rev.~0)')]
body = r"""
\section{Caso A — Riel en el extremo de cada tope}
Hay topes cada 500 mm a los dos lados: se verifica el riel en todas las estaciones de RISA (no solo en los nudos), con el criterio A/P de la memoria de fatiga de barras Rev.~8 y las curvas leídas allí.
\begin{gather*}
\text{M""" + k3['m'][1:] + r""", estación """ + str(k3['est']) + r""", contrapeso """ + fm(k3['cp'], 1) + r""" kN:}\quad \sigma_{max}=""" + fm(k3['sm'], 1) + r"""\MPa,\ \kappa=""" + fm(k3['kA'], 3) + r""",\ \kappa_P=""" + fm(k3['kP'], 3) + r"""\\
\text{K3 (344):}\ U_A=""" + fm(k3['UA'], 3) + r""",\ U_P=""" + fm(k3['UP'], 3) + r"""\ \Rightarrow\ U=\resultado{""" + pct(k3['U']) + r"""}\quad\text{\cumple}\\
\text{K4 (442, tope actual):}\ U=\resultado{""" + fm(k4['U'], 3) + r"""}\quad\text{\nocumple}
\end{gather*}
Son los mismos valores de la Rev.~0 ($\sigma_{max}=-102{,}1\MPa$, $\kappa=0{,}224$, $U=0{,}695$ y 1,117): la Rev.~0 ya se había hecho con las 14 corridas.

\textbf{Complemento CIRSOC 301 Ap.~3 (cat.~E).}
\[
D=130\cdot\frac{n_A\,\Delta\sigma_A^3+n_P\,\Delta\sigma_P^3}{327\,C_f}=130\cdot\frac{3\,983\cdot""" + fm(D[4], 1) + r"""^3+99\,600\cdot""" + fm(D[5], 1) + r"""^3}{327\cdot11\times10^8}=\resultado{""" + fm(D[0], 2) + r"""}\le1\quad\text{\cumple}
\]

\section{Caso B — Soldadura del tope}
La lateral de la rueda sale del modelo del carro y no cambia con V19. Se mantiene la Rev.~0: grupo de filetes a7 (exterior y dos puntas), $\sigma=38{,}6\MPa$ y $\tau=5{,}7\MPa$ con $F=9{,}8\kN$: 39,0 de 166\,MPa (23\,\%); fatiga caso 433 (K4), $U_\sigma=0{,}72$. El desarrollo completo está en la Rev.~0.
"""
B['TABLA_RESUMEN'] = [fila('Riel, tope □⅝″', f"344 (K3): {pct(k3['U'])}", estado(k3['U'])), fila('Riel, tope actual', f"442 (K4): {fm(k4['U'],2)}", estado(k4['U'])),
                      fila('Riel, CIRSOC', f"$D={fm(D[0],2)}$", estado(D[0])), fila('Soldadura □⅝″ a7', '23\\,\\% estática; 0,72 fatiga (Rev.~0)', '\\cumple')]
B['PENDIENTES'] = ['\\item Aprobar las interpretaciones (344 sin cordón del lado de la barra; $e=h/2$).', '\\item Pasar el tope □⅝″ con filete a7 al plano del HEB.', '\\item Revisión independiente.']
B['SCRIPTS'] = ['\\item \\texttt{topes\\_datos.py}: riel en todas las estaciones, criterio A/P, Miner.', '\\item \\texttt{calc.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos cotejados', 'Hecho'), fila('Cláusulas', 'No leídas en esta sesión: las de la Rev.~0'), fila('Unidades', 'Hecho'), fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho'), fila('Revisión independiente', '\\conf'), fila('Supuestos', 'Hecho')]
SUP = [dict(id='S1', dato='Material del cuadrado ⅝″', valor='acero laminado soldable', fuente='Rev. 0', impacto='Soldadura', estado='a verificar'),
       dict(id='S2', dato='Altura de la pestaña de la DRS', valor='15 mm', fuente='Artefacto de vías', impacto='Gálibo', estado='a verificar')]
build('.', 'memoria-topes-barra-rodadura-rev1', P, B, body, dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
