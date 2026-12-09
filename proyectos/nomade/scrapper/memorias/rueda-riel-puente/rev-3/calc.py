"""Memoria 05 — Rueda Ø300 de la testera sobre riel A75: FEM 2.131/2.132 §4-2.4 con las cargas RISA V19. Rev. 3.
Datos de la rueda y del riel, y método: memoria rueda–riel Rev. 2 (chat «Diseño de testera y traslación», 03/12)."""
import sys, json
sys.path.insert(0, '/home/claude/risa')
from memlib import fm, pct, estado, fila, build
from v19lib import POS, RAW, cp

b, D = 75 - 4 / 3 * 8, 300.0          # A75: cabeza l = 75, r = 8 (DIN 536-1, Rev. 2); convexo: b = l - 4r/3 (FEM 4-2.4.1.2)
PL, c1, c2 = 5.0, 0.999, 0.8          # 1045 laminado R_m 570 > 500 (T.4-2.4.1.3); c1 (Rev. 2); c2 clase T8 (Rev. 2)
res = []
for n in ('N1', 'N2', 'N392', 'N393'):
    for c in (27.5, 40.0):
        I = [RAW[q]['R'][(lc, n)][1] / 1.5 for q in POS if cp(q) == c for lc in range(8, 18)]
        mx = [RAW[q]['R'][(lc, n)][1] / {1: 1.5, 2: 1.33, 3: 1.2}[1 if lc < 18 else 2 if lc < 54 else 3] for q in POS if cp(q) == c for lc in range(8, 69)]
        Pmax, Pmin, Pm = max(I), min(I), (min(I) + 2 * max(I)) / 3
        res.append(dict(n=n, cp=c, Pmax=Pmax, Pmin=Pmin, Pmean=Pm, Pmx=max(mx), u1=Pm * 1e3 / (b * D) / (PL * c1 * c2), u2=max(mx) * 1e3 / (b * D) / (1.38 * PL)))
g1 = max(res, key=lambda r: r['u1']); g2 = max(res, key=lambda r: r['u2'])
c2_req = g1['Pmean'] * 1e3 / (b * D) / (PL * c1)
assert 50 < g1['Pmean'] < 200
P = dict(titulo='Rueda de la testera sobre el riel A75', subtitulo='Puente de la cinta de arena — FEM 2.131/2.132 §4-2.4 con las cargas RISA V19',
         titulo_corto='Rueda–riel del puente (V19)', rev='3', fecha='8 de diciembre de 2026', norma_base='FEM 2.131/2.132 §4-2.4',
         normas_compl='ISO 5049-1:1994 (cargas); DIN 536-1 (riel A75)', origen_cargas='RISA V19: reacción de cada rueda, 14 corridas, sin $\\nu$',
         origen_geometria='Rueda Ø300 SAE 1045 (testera comercial 80 t); riel A75', scripts='\\texttt{calc.py}',
         objeto='Verificar el contacto entre la rueda Ø300 de la testera comercial y el riel A75 por FEM 2.131/2.132 §4-2.4 (desgaste y carga máxima), con las reacciones de RISA V19. Mismo método y datos de la Rev.~2; cambian solo las cargas.',
         fuera_alcance='rueda del carro (DRS 200 sobre □2¼″): sus cargas salen del modelo del carro, no cambian con V19 (Rev.~2: 75\\,\\% y 65\\,\\%); eje, rodamientos y motores de la testera.',
         recomendacion=(f"Con V19 la condición de desgaste no verifica con la clase T8 de la Rev.~2: {pct(g1['u1'])} (rueda {g1['n']}, contrapeso {fm(g1['cp'],1)} kN). "
                        f"Para verificar hace falta $c_2\\ge{fm(c2_req,2)}$. El valor de $c_2$ para cada grupo de mecanismo sale de la tabla T.4-2.4.1.5 de FEM, que no se leyó en esta sesión (biblioteca no accesible): no se afirma qué clase alcanza. "
                        "Calcular la clase T del puente con las horas reales de traslación y leer la tabla antes de decidir; cambiar T8 es una decisión del responsable. La carga máxima verifica."))
B = {}
B['CASOS'] = [fila('(1) Desgaste', '$P_{mean}/(b\\,D)\\le P_L\\,c_1\\,c_2$, caso I'), fila('(2) Carga máxima', '$P_{max}/(b\\,D)\\le1{,}38\\,P_L$, casos I a III')]
B['RESUMEN_PORTADA'] = [fila('(1) Desgaste, clase T8', pct(g1['u1']), estado(g1['u1'])), fila('(2) Carga máxima', pct(g2['u2']), estado(g2['u2']))]
B['REVISIONES'] = [fila('1', '3 de diciembre de 2026', 'Normas de grúas (EN 13001-3-3, ISO 16881-1): descartadas en la Rev.~2.'),
                   fila('2', '3 de diciembre de 2026', 'FEM 2.131 §4-2.4: puente 96\\,\\% (desgaste) y 65\\,\\% (carga máxima) con $P_{mean,I}=73{,}75\\kN$ y $P_{max}=85{,}7\\kN$.'),
                   fila('3', P['fecha'], 'Cargas RISA V19 por rueda y por contrapeso; $P_{min}$ y $P_{max}$ de la misma rueda con el mismo contrapeso. Plantilla del departamento.')]
B['TABLA_NORMAS'] = [fila('FEM 2.131/2.132', '§4-2.4.1.2 ancho útil; T.4-2.4.1.3 $P_L$; T.4-2.4.1.4 $c_1$; T.4-2.4.1.5 $c_2$; ecuaciones (1) y (2)', 'Valores tomados de la Rev.~2; \\textbf{no leída en esta sesión}'),
                     fila('ISO 5049-1:1994', 'Casos de carga y $\\nu$ de las reacciones de RISA', 'En el proyecto'),
                     fila('DIN 536-1', 'A75: $l=75$, $r=8$', 'Valores de la Rev.~2; no leída en esta sesión')]
B['INTERPRETACIONES'] = ['\\item ISO 5049-1 cubre la estructura; para la rueda rige FEM 2.131/2.132 §4-2.4 (Rev.~2). — Estado: aprobada (01/12).']
B['TABLA_DATOS'] = [fila('Rueda', 'Ø300, SAE 1045, $R_m=570\\MPa$\\supu{S2}', 'Rev.~2; sin certificado ni norma citada'), fila('Ancho útil', f"$b=75-\\tfrac43\\cdot8={fm(b,2)}\\mm$", 'FEM 4-2.4.1.2 (cabeza convexa)'),
                    fila('$P_L$', '5,0 MPa ($R_m>500$)', 'T.4-2.4.1.3'), fila('$c_1$', '0,999', 'T.4-2.4.1.4 (Rev.~2)'), fila('$c_2$', '0,8 (T8)\\supu{S1}', 'T.4-2.4.1.5 (Rev.~2)'),
                    fila('Cargas', 'reacción por rueda / $\\nu$\\supu{S3}', 'RISA V19, LC 8–17 (I), 18–53 (II), 54–68 (III)')]
filas = [fila(r['n'], fm(r['cp'], 1), fm(r['Pmax'], 1), fm(r['Pmin'], 1), fm(r['Pmean'], 1), pct(r['u1']), fm(r['Pmx'], 1), pct(r['u2'])) for r in res]
body = r"""
\section{Cargas y verificación}
FEM §4-2.4 usa cargas sin mayorar. Se dividen las reacciones de RISA por el $\nu$ de cada combinación. $P_{mean}=(P_{min}+2P_{max})/3$ con $P_{min}$ y $P_{max}$ de la misma rueda en el caso I, con el mismo contrapeso (configuración fija del equipo); la carga máxima usa los casos I a III.
\begin{gather*}
(1)\quad \frac{P_{mean}}{b\,D}=\frac{""" + fm(g1['Pmean'] * 1e3, 0) + r"""}{""" + fm(b, 2) + r"""\cdot300}=""" + fm(g1['Pmean'] * 1e3 / (b * D), 3) + r"""\MPa\ \le\ P_L\,c_1\,c_2=5{,}0\cdot0{,}999\cdot0{,}8=""" + fm(PL * c1 * c2, 3) + r"""\MPa\quad(\resultado{""" + pct(g1['u1']) + r"""})\quad""" + estado(g1['u1']) + r"""\\
(2)\quad \frac{P_{max}}{b\,D}=\frac{""" + fm(g2['Pmx'] * 1e3, 0) + r"""}{""" + fm(b, 2) + r"""\cdot300}=""" + fm(g2['Pmx'] * 1e3 / (b * D), 3) + r"""\MPa\ \le\ 1{,}38\,P_L=6{,}90\MPa\quad(\resultado{""" + pct(g2['u2']) + r"""})\quad""" + estado(g2['u2']) + r"""
\end{gather*}
\begin{table}[H]\centering\small\caption{Por rueda y contrapeso [kN, sin $\nu$].}
\begin{tabular}{@{}lrrrrrrr@{}}\toprule
Rueda & CP & $P_{max,I}$ & $P_{min,I}$ & $P_{mean}$ & (1) & $P_{max}$ I–III & (2)\\\midrule
""" + "\n".join(filas) + r"""
\bottomrule\end{tabular}\end{table}
\textbf{Qué cambió.} La Rev.~2 usaba $P_{mean,I}=73{,}75\kN$; con V19 la rueda N392 (riel de $x=-10\,313$, $z=-1100$) llega a """ + fm(g1['Pmean'], 1) + r"""\,kN con el contrapeso de 40 kN. Con el de 27,5 kN da """ + pct(max(r['u1'] for r in res if r['cp'] == 27.5)) + r""".

\textbf{Qué hace falta para verificar.} Con la misma rueda y el mismo riel, $c_2\ge""" + fm(c2_req, 2) + r"""$, El $c_2$ de cada grupo de mecanismo está en la tabla T.4-2.4.1.5 de FEM; no se leyó en esta sesión, así que no se dice qué grupo alcanza. La Rev.~2 tomó T8 sin datos de operación. El carro, con la operación real, dio T3 (1\,550 h). Hay que calcular las horas de traslación del puente en la vida de proyecto (10 años, 130 locaciones) con la secuencia de operación vigente.
"""
B['TABLA_RESUMEN'] = [fila('(1) Desgaste, T8', f"{pct(g1['u1'])} (rueda {g1['n']}, CP {fm(g1['cp'],1)} kN)", estado(g1['u1'])), fila('(2) Carga máxima', pct(g2['u2']), estado(g2['u2']))]
B['PENDIENTES'] = ['\\item Clase T del mecanismo de traslación del puente con las horas reales y lectura de FEM T.4-2.4.1.5 (define $c_2$). Decisión del responsable.', '\\item Entre ejes real de la testera (S3) y $R_m$ certificado de la rueda (S2).', '\item Revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{calc.py}: cargas por rueda de RISA V19 y verificación.']
B['CHECKLIST'] = [fila('Datos cotejados', 'RISA V19 sí; rueda y riel solo contra la Rev.~2'), fila('Cláusulas', '\\textbf{No leídas en esta sesión} (FEM, DIN 536-1)'), fila('Unidades', 'Hecho'), fila('Aritmética por código', 'Hecho'),
                  fila('Orden de magnitud', 'Hecho'), fila('Revisión independiente', 'Agente que no participó (08/12); observaciones corregidas en esta revisión'), fila('Supuestos', 'Hecho')]
SUP = [dict(id='S1', dato='Clase de utilización del puente', valor='T8 ($c_2=0{,}8$)', fuente='Rev. 2, sin datos de operación', impacto='Desgaste: define si verifica', estado='a definir'),
       dict(id='S2', dato='$R_m$ de la rueda', valor='570 MPa', fuente='Rev. 2, sin certificado', impacto='$P_L$ (umbral 500 MPa)', estado='a verificar'),
       dict(id='S3', dato='Entre ejes de la testera', valor='3000 mm (modelo RISA)', fuente='Real ≈ 2300 mm (proveedor)', impacto='Reparto de carga entre ruedas', estado='a verificar')]
build('.', 'memoria-rueda-riel-puente-rev3', P, B, body, dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
print({k: round(v, 3) for k, v in g1.items() if isinstance(v, float)}, round(c2_req, 3))
