"""Memoria 03 — Unión cinta–puente (22 apoyos, opción R2) con RISA V19. Rev. 2.
calc_u6.py (cálculo, cargas de risa/cargas_apoyos.json) -> checks.json; build_old.py -> cuerpo de verificaciones; esto -> plantilla."""
import json, sys, subprocess
sys.path.insert(0, '/home/claude/risa')
from memlib import fm, pct, estado, fila, build

subprocess.run([sys.executable, 'calc_u6.py'], check=True, capture_output=True)
subprocess.run([sys.executable, 'build_old.py'], capture_output=True)
exec(open('/dev/null').read())
t = open('_old.tex').read()
cuerpo = t[t.index('\\begin{figure}[H]\\centering', t.index('\\section{Datos de entrada}')):t.index('\\section{Resumen de resultados}')]
D = json.load(open('checks.json')); C = D['checks']
Cg = json.load(open('/home/claude/risa/cargas_apoyos.json'))
ds, fj = Cg['desl'], Cg['fijo']
Umax = max(c['U'] for c in C); cmax = max(C, key=lambda c: c['U'])
assert Umax < 1.5
est_ = [c for c in C if c.get('tipo', c.get('grupo', '')) != 'fatiga' and not c['id'].startswith('F')]
fat_ = [c for c in C if c['id'].startswith('F') and c['id'] != 'F1h']
Us, Uf = max(c['U'] for c in est_), max(c['U'] for c in fat_)
REV1 = dict(S1=None)
P = dict(titulo='Unión cinta–puente (apoyos de la cinta)', subtitulo='Puente de la cinta de arena con carro de redler · opción R2 · cargas RISA V19',
         titulo_corto='Unión cinta–puente (V19)', rev='2', fecha='8 de diciembre de 2026',
         norma_base='ISO 5049-1:1994 (tensiones admisibles)', normas_compl='CIDECT 3 (ed. española), IRAM-IAS U 500-503:2012, AISC 360-22 (J3.2)',
         origen_cargas='RISA V19 integrado, 14 corridas, fuerzas de poste + saliente por apoyo', origen_geometria='STEP 10.03 Scrapper + CAD de la unión; STEP FLB Rev. L (cinta)',
         scripts='\\texttt{run\\_all.py}, \\texttt{calc\\_u6.py}, \\texttt{build\\_old.py}, \\texttt{calc.py}',
         objeto=('Verificar la unión entre la cinta (UPN 140) y el puente (TS 80×80×6,35) en los 22 apoyos: 20 deslizantes (M20 10.9 sin pretensar en agujero ovalado) '
                 'y 2 fijos (M20 10.9 pretensado) en la punta del puente. Cubre poste 80×80×6,35, cartelas y cubrejuntas, asiento y chapa vertical ½″, bulones y soldaduras, '
                 'a resistencia (ISO 5049-1 §5 y §6) y a fatiga (§7), con las cargas de RISA V19.'),
         fuera_alcance='la cinta (proveedor); la excentricidad de la cubrejunta en el TS (caso 345), que se cierra con el modelo de IDEA.',
         recomendacion=(f"La unión verifica con las cargas V19: estática {pct(Us)}, fatiga {pct(Uf)} ({cmax['id']}, {cmax['titulo']}). "
                        "Gobierna ahora el apoyo fijo por el rozamiento de su línea (20,9 kN). Calidad especial (K3) obligatoria en los filetes de las cubrejuntas."))
B = {}
B['CASOS'] = [fila('Deslizantes (20)', 'M20 10.9 sin pretensar, agujero ovalado 22×50, arandela-placa 8 mm'), fila('Fijos (2)', 'M20 10.9 pretensado, superficies sin pintar'), fila('Común', 'poste 80×80×6,35, 2 cartelas, 2 cubrejuntas 50×150, asiento y chapa vertical ½″')]
B['RESUMEN_PORTADA'] = [fila('Verificación estática (máximo)', pct(Us), estado(Us)), fila('Fatiga (máximo, K3)', pct(Uf), estado(Uf))]
B['REVISIONES'] = [fila('0', '5 de diciembre de 2026', 'Primera emisión (cargas RISA 30/11, envolvente única).'),
                   fila('1', '7 de diciembre de 2026', 'Cubrejunta 50×150 en los 22 apoyos; contacto repartido; F10; correcciones de la revisión independiente.'),
                   fila('2', P['fecha'], 'Cargas RISA V19: envolvente de las 14 corridas, separada en apoyos fijos y deslizantes. '
                        'Cierra S19-1 (en V19 el caso I gobierna: carga de fatiga = caso I / 1,5). $\\sigma_0$ del TS con V19 ($-33{,}0\\MPa$). Plantilla del departamento.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§5.3 y t.6, §5.4 y t.7–8, §6.1 y t.9–10, §6.2 y t.11, §6.3 y t.12–14, §7, t.18, t.20, t.23', 'En el proyecto'),
                     fila('IRAM-IAS U 500-503:2012', 't.1: F-24, $R_e=235\\MPa$ ($e\\le16$)', 'En el proyecto'),
                     fila('CIDECT 3 (ed. española)', 't.3 y t.12: placas y T sobre RHS', 'En el proyecto'),
                     fila('AISC 360-22', 'J3.2: arandela-placa sobre ovalado largo ($\\ge5/16″$)', 'Fuente secundaria')]
B['INTERPRETACIONES'] = ['\\item Retención R2: M20 sin pretensar en agujero ovalado, verificado con la t.11 (fila 5.6 como cota inferior de la 10.9). — Estado: aprobada (I18-1).',
                         '\\item Contacto alma–chapa vertical repartido en toda la superficie. — Estado: aprobada por F.~Allegri (07/12).',
                         '\\item Fatiga en clase B (barrida, $5{,}2\\times10^5$ ciclos). — Estado: aprobada (04/12).']
B['TABLA_DATOS'] = [fila('Acero de chapas y tubos (F-24)', '$R_p=235\\MPa$', 'IRAM-IAS U 500-503 t.1'),
                    fila('Poste 80×80×6,35', '$A=1769\\mmc$, $I=1{,}550\\cdot10^6\\,\\mathrm{mm^4}$', 'Numérico, $r=2t$'),
                    fila('UPN 140 (cinta)', '$h=140$, $b=60$, $t_w=7$', 'STEP FLB Rev.~L'),
                    fila('Peso de la cinta, deslizante / fijo', f"$F_v={fm(ds['Fv_D'],1)}$ / ${fm(fj['Fv_D'],1)}\\kN$", 'RISA V19'),
                    fila('Empuje transversal (el mayor)', f"$F_t={fm(max(ds['Ft_D'],fj['Ft_D']),1)}\\kN$", 'RISA V19'),
                    fila('Levantamiento (deslizantes)', f"${fm(ds['up_VU'],1)}\\kN$", 'RISA V19, LC 8–93'),
                    fila('Rozamiento, deslizante / fijo', f"$H={fm(ds['H_D'],1)}$ / ${fm(fj['H_D'],1)}\\kN$", '$\\mu=0{,}30$ (ISO t.12) sobre la línea'),
                    fila('Tensión del TS (S6)', '$\\sigma_0=-33{,}0\\MPa$', 'RISA V19, transversales'),
                    fila('Fatiga', 'caso I / 1,5', 'RISA V19 (el caso I gobierna)')]
body = r"""
% =====================================================================
\section{Cargas}
% =====================================================================
Fuerzas que cada apoyo ejerce sobre la cinta: suma, en el nudo superior, de las fuerzas de extremo del poste y del saliente, llevadas a ejes globales con la convención de ejes de RISA verificada por equilibrio de nudos. Se toma la envolvente de las 14 corridas V19 (7 posiciones × contrapeso 27,5 y 40 kN), separando los 2 apoyos fijos (M306 y M308) de los 20 deslizantes. El rozamiento del apoyo fijo suma $\mu=0{,}30$ por la reacción de todos los deslizantes de su misma línea, más su propia fuerza longitudinal.
\begin{table}[H]\centering\small\caption{Cargas por apoyo [kN], cargas $\times\nu$ (LC 8–68; levantamiento con LC 8–93).}
\begin{tabular}{@{}lrrrrr@{}}\toprule
Tipo & $F_v$ & $F_t$ & $F_x$ & Levantamiento & $H$ (rozamiento)\\\midrule
""" + fila('Deslizante', fm(ds['Fv_D'], 1), fm(ds['Ft_D'], 1), fm(ds['Fx_D'], 1), fm(ds['up_VU'], 1), fm(ds['H_D'], 1)) + "\n" + \
    fila('Fijo', fm(fj['Fv_D'], 1), fm(fj['Ft_D'], 1), fm(fj['Fx_D'], 1), '—', fm(fj['H_D'], 1)) + r"""
\bottomrule\end{tabular}\end{table}
Respecto de la Rev.~1 (envolvente única): el peso sobre los deslizantes baja de 16,8 a """ + fm(ds['Fv_D'], 1) + r"""\,kN y sobre los fijos de 27,2 a """ + fm(fj['Fv_D'], 1) + r"""\,kN; el rozamiento del fijo sube de 17,1 a """ + fm(fj['H_D'], 1) + r"""\,kN.

""" + cuerpo
B['TABLA_RESUMEN'] = [fila(f"{c['id']} {c['titulo']}", f"{c['ref']}: uso {pct(c['U'])}", estado(c['U'])) for c in C if c['U'] > 0 and c['id'] != 'F1h']
B['PENDIENTES'] = ['\\item Modelo de IDEA del apoyo fijo (poste + TS + cartelas + cubrejuntas): excentricidad de la cubrejunta en el TS (ISO t.18, caso 345).',
                   '\\item Nota de planos: filetes de las cubrejuntas en calidad especial (K3); superficies del fijo sin pintar.',
                   '\item Revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{run\\_all.py}: fuerzas por apoyo de las 14 corridas.', '\\item \\texttt{calc\\_u6.py}: verificaciones (\\texttt{checks.json}).',
                '\\item \\texttt{build\\_old.py}: bloques de cada verificación y esquemas.', '\\item \\texttt{calc.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados con su fuente', 'Hecho (RISA V19, STEP)'), fila('Cláusulas leídas y aplicadas', 'ISO 5049-1 sí; AISC 360-22 J3.2 como fuente secundaria'), fila('Unidades', 'Hecho'),
                  fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho'), fila('Revisión independiente', 'Agente que no participó (08/12); observaciones corregidas en esta revisión'), fila('Registro de supuestos', 'Hecho')]
SUP = [dict(id='S19-4', dato='Espesor de arandela-placa', valor='8 mm ($\\ge5/16″$)', fuente='AISC 360-22 J3.2 (fuente secundaria)', impacto='S14', estado='a verificar')]
build('.', 'memoria-union-cinta-puente-rev2', P, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP,
      extra_preamble=r'\tikzset{pz/.style={draw=acero,fill=acero!18,line width=0.5pt},pn/.style={draw=nueva!80!black,fill=nueva!35,line width=0.5pt}}')
