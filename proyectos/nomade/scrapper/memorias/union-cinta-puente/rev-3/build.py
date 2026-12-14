"""Memoria 03 — Unión cinta–puente (22 apoyos, opción R2) con RISA V19. Rev. 3 (9 dic 2026).
Uso: python3 build.py (corre calc.py y build_old.py; necesita ts_global.json, que arma ts_global.py con los .txt de RISA).
calc_u6.py (cálculo, cargas de risa/cargas_apoyos.json) -> checks.json; build_old.py -> cuerpo de verificaciones; esto -> plantilla."""
import json, sys, subprocess
from pathlib import Path
_H = Path(__file__).resolve().parent
sys.path.insert(0, str(_H.parent.parent / '_cargas-v19'))
import memlib
memlib.PLANT = _H.parents[5] / 'plantillas'
from memlib import fm, pct, estado, fila, build

subprocess.run([sys.executable, 'calc.py'], check=True, capture_output=True)
subprocess.run([sys.executable, 'build_old.py'], check=True, capture_output=True)
exec(open('/dev/null').read())
t = open('_old.tex').read()
cuerpo = t[t.index('\\begin{figure}[H]\\centering', t.index('\\section{Datos de entrada}')):t.index('\\section{Resumen de resultados}')]
D = json.load(open('checks.json')); C = D['checks']
Cg = json.load(open(_H.parent.parent / '_cargas-v19' / 'cargas_apoyos.json'))
ds, fj = Cg['desl'], Cg['fijo']
Umax = max(c['U'] for c in C); cmax = max(C, key=lambda c: c['U'])
assert Umax < 1.5
est_ = [c for c in C if c.get('tipo', c.get('grupo', '')) != 'fatiga' and not c['id'].startswith('F')]
fat_ = [c for c in C if c['id'].startswith('F') and c['id'] not in ('F1h', 'F6h')]
Us, Uf = max(c['U'] for c in est_), max(c['U'] for c in fat_)
REV1 = dict(S1=None)
P = dict(titulo='Unión cinta–puente (apoyos de la cinta)', subtitulo='Puente de la cinta de arena con carro de redler · opción R2 · cargas RISA V19',
         titulo_corto='Unión cinta–puente (V19)', rev='3', fecha='9 de diciembre de 2026',
         norma_base='ISO 5049-1:1994 (tensiones admisibles)', normas_compl='CIRSOC 302-2005 cap. 8; IRAM-IAS U 500-503:2012; AISC 360-22 J3.2 (secundaria)',
         origen_cargas='RISA V19 integrado, 14 corridas, fuerzas de poste + saliente por apoyo', origen_geometria='STEP 10.03 Scrapper + CAD de la unión; STEP FLB Rev. L (cinta)',
         scripts='\\texttt{ts\\_global.py}, \\texttt{postes\\_risa.py}, \\texttt{calc.py}, \\texttt{build\\_old.py}, \\texttt{build.py}',
         objeto=('Verificar la unión entre la cinta (UPN 140) y el puente (TS 80×80×6,35) en los 22 apoyos: 20 deslizantes (M20 10.9 sin pretensar en agujero ovalado) '
                 'y 2 fijos (M20 10.9 pretensado) en la punta del puente. Cubre poste 80×80×6,35, cartelas y cubrejuntas, asiento y chapa vertical ½″, bulones y soldaduras, '
                 'a resistencia (ISO 5049-1 §5 y §6) y a fatiga (§7), con las cargas de RISA V19.'),
         fuera_alcance='la cinta (proveedor); el rozamiento cinta–puente acumulado en el apoyo fijo (RISA no lo modela; pendiente por decisión del responsable, 09/12); la excentricidad de la cubrejunta en el TS (caso 345), que se cierra con el modelo de IDEA.',
         recomendacion=(f"La unión verifica con las cargas V19: estática {pct(Us)}, fatiga {pct(Uf)} ({cmax['id']}, {cmax['titulo']}). "
                        "Esfuerzos de los postes tomados de RISA tal cual (bloque 8, estaciones 1 a 5). Sin rozamiento (pendiente) y en clase C. La chapa vertical queda de ½″ en los 22 apoyos (con el rango real de RISA verifica). Cubrejuntas: queda la actual (50×120). Calidad especial (K3) obligatoria en los filetes de las cubrejuntas. No se emite hasta cerrar el rozamiento del fijo."))
B = {}
B['CASOS'] = [fila('Deslizantes (20)', 'M20 10.9 sin pretensar, agujero ovalado 22×50, arandela-placa 8 mm, chapa vertical ½″'), fila('Fijos (2)', 'M20 10.9 pretensado, superficies sin pintar, chapa vertical ½″'), fila('Común', 'poste 80×80×6,35, 2 cartelas, 2 cubrejuntas 50×120 (como en producción), asiento ½″'), fila('Pendiente', '\\textcolor{bad}{rozamiento en el fijo: no se emite}')]
B['RESUMEN_PORTADA'] = [fila('Verificación estática (máximo)', pct(Us), estado(Us)), fila('Fatiga (máximo, K3)', pct(Uf), estado(Uf))]
B['REVISIONES'] = [fila('0', '5 de diciembre de 2026', 'Primera emisión (cargas RISA 30/11, envolvente única).'),
                   fila('1', '7 de diciembre de 2026', 'Cubrejunta 50×150 en los 22 apoyos; contacto repartido; F10; correcciones de la revisión independiente.'),
                   fila('2', '8 de diciembre de 2026', 'Cargas RISA V19: envolvente de las 14 corridas, separada en apoyos fijos y deslizantes. '
                        'Cierra S19-1 (en V19 el caso I gobierna: carga de fatiga = caso I / 1,5). $\\sigma_0$ del TS con V19 ($-33{,}0\\MPa$). Plantilla del departamento.'),
                   fila('3', P['fecha'], 'Clase C (§7.2.1 leída; F. Allegri 09/12). Sin rozamiento: H = fuerza longitudinal de RISA (pendiente en el fijo). Pared del TS por CIRSOC 302-2005 cap. 8 (sale CIDECT 3, D-29). Tensión global del TS desde el bloque 9 de RISA. Chapa vertical ½″ en los 22 (con κ real de RISA; la 5/8″ preliminar no hace falta). Poste, filetes, cubrejuntas y asiento con los esfuerzos de barra de RISA de cada poste (bloque 8) en lugar de brazos propios (revisión independiente, normas §6.8); filete asiento–poste a fatiga (F12); la cubrejunta 50×120 actual alcanza (la 50×150 de la Rev.~1 deja de hacer falta).')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§5.3 y t.6, §5.4 y t.7–8, §6.1 y t.9–10, §6.2 y t.11, §6.3 y t.12–14, §7.2.1, t.18, t.21 y t.24 (clase C)', 'En el proyecto'),
                     fila('IRAM-IAS U 500-503:2012', 't.1: F-24, $R_e=235\\MPa$ ($e\\le16$)', 'En el proyecto'),
                     fila('CIRSOC 302-2005', 'cap. 8, ec. 8.1.3, 8.1.4 y 8.2.2: fuerzas concentradas sobre tubos (CIRSOC 301-2018 cap. K remite ahí)', 'Regla de F. Allegri, 09/12'),
                     fila('AISC 360-22', 'J3.2: arandela-placa sobre ovalado largo ($\\ge5/16″$)', 'Fuente secundaria')]
B['INTERPRETACIONES'] = ['\\item Retención R2: M20 sin pretensar en agujero ovalado, verificado con la t.11 (fila 5.6 como cota inferior de la 10.9). — Estado: aprobada (I18-1).',
                         '\\item Contacto alma–chapa vertical repartido en toda la superficie. — Estado: aprobada por F.~Allegri (07/12).',
                         '\\item Fatiga en clase C: la unión cuenta los mismos ciclos que las barras (§7.2.1). — Estado: aprobada por F.~Allegri (09/12).',
                         '\\item Rozamiento cinta–puente no considerado (RISA tal cual, normas §6.8). — Estado: decisión de F.~Allegri (09/12); el apoyo fijo queda pendiente.']
B['TABLA_DATOS'] = [fila('Acero de chapas y tubos (F-24)', '$R_p=235\\MPa$', 'IRAM-IAS U 500-503 t.1'),
                    fila('Poste 80×80×6,35', '$A=1769\\mmc$, $I=1{,}550\\cdot10^6\\,\\mathrm{mm^4}$', 'Numérico, $r=2t$'),
                    fila('UPN 140 (cinta)', '$h=140$, $b=60$, $t_w=7$', 'STEP FLB Rev.~L'),
                    fila('Peso de la cinta, deslizante / fijo', f"$F_v={fm(ds['Fv_D'],1)}$ / ${fm(fj['Fv_D'],1)}\\kN$", 'RISA V19'),
                    fila('Empuje transversal (el mayor)', f"$F_t={fm(max(ds['Ft_D'],fj['Ft_D']),1)}\\kN$", 'RISA V19'),
                    fila('Levantamiento (deslizantes)', f"${fm(ds['up_VU'],1)}\\kN$", 'RISA V19, LC 8–93'),
                    fila('Fuerza longitudinal, deslizante / fijo', f"$H={fm(ds['Fx_D'],1)}$ / ${fm(fj['Fx_D'],1)}\\kN$", 'RISA V19 (sin rozamiento)'),
                    fila('Compresión máxima del TS bajo los postes', '$f=30{,}6\\MPa$ (×$\\nu$)', 'RISA V19, bloque 9, barra M42'),
                    fila('Fatiga', 'caso I / 1,5', 'RISA V19 (el caso I gobierna)')]
body = r"""
% =====================================================================
\section{Cargas}
% =====================================================================
Fuerzas que cada apoyo ejerce sobre la cinta: suma, en el nudo superior, de las fuerzas de extremo del poste y del saliente, llevadas a ejes globales con la convención de ejes de RISA verificada por equilibrio de nudos. Se toma la envolvente de las 14 corridas V19 (7 posiciones × contrapeso 27,5 y 40 kN), separando los 2 apoyos fijos (M306 y M308) de los 20 deslizantes. Estas fuerzas se usan solo para las piezas locales que RISA no modela (chapa vertical, asiento, bulones, alma de la UPN). \textbf{Poste, filetes poste–TS y asiento–poste, cubrejuntas y pared del TS}: esfuerzos de barra de cada poste tal como los reporta RISA (bloque 8: $N$, $V_y$, $V_z$, $T$, $M_y$, $M_z$; \texttt{postes\_fuerzas.py}), sin interpolar: en la base, el mayor de las estaciones 1 y 2 (0 y 73,2~mm del eje del TS); en el asiento, el mayor de las estaciones 4 y 5 (219,5 y 292,7~mm). Ejes locales del poste: $z$ transversal, $y$ longitudinal. En el modelo, el nudo superior también recibe el saliente 50×50; el poste fijo no tiene liberaciones y toma momento longitudinal ($M_z$ hasta 2,72~kN·m ×$\nu$). \textbf{Sin rozamiento}: RISA no lo modela y, por decisión del responsable (09/12), no se suma a mano; queda pendiente en el apoyo fijo.
\begin{table}[H]\centering\small\caption{Cargas por apoyo [kN], cargas $\times\nu$ (LC 8–68; levantamiento con LC 8–93).}
\begin{tabular}{@{}lrrrrr@{}}\toprule
Tipo & $F_v$ & $F_t$ & $F_x$ & Levantamiento & $H$ (Rev.~2, con rozamiento: no se usa)\\\midrule
""" + fila('Deslizante', fm(ds['Fv_D'], 1), fm(ds['Ft_D'], 1), fm(ds['Fx_D'], 1), fm(ds['up_VU'], 1), fm(ds['H_D'], 1)) + "\n" + \
    fila('Fijo', fm(fj['Fv_D'], 1), fm(fj['Ft_D'], 1), fm(fj['Fx_D'], 1), '—', fm(fj['H_D'], 1)) + r"""
\bottomrule\end{tabular}\end{table}
Respecto de la Rev.~1 (envolvente única): el peso sobre los deslizantes baja de 16,8 a """ + fm(ds['Fv_D'], 1) + r"""\,kN y sobre los fijos de 27,2 a """ + fm(fj['Fv_D'], 1) + r"""\,kN.

""" + cuerpo
B['TABLA_RESUMEN'] = [fila(f"\\parbox[t]{{6.2cm}}{{\\footnotesize\\raggedright {c['id']} {c['titulo']}}}", f"{{\\footnotesize {c['ref']}: uso {pct(c['U'])}}}", estado(c['U'])) for c in C if c['U'] > 0 and c['id'] not in ('F1h', 'F6h')]
B['PENDIENTES'] = ['\\item \\textbf{Rozamiento cinta–puente en el apoyo fijo}: RISA no lo modela; con $\\mu\\cdot N$ acumulado (Rev.~2) el fijo no verifica. Sin cerrar, la memoria no se emite.', '\\item Medir en el CAD el largo del bulón del fijo.', '\\item Modelo de IDEA del apoyo fijo (poste + TS + cartelas + cubrejuntas): excentricidad de la cubrejunta en el TS (ISO t.18, caso 345).',
                   '\\item Nota de planos: filetes de las cubrejuntas en calidad especial (K3); superficies del fijo sin pintar.', '\\item Tamaño mínimo de filete (CIRSOC 304) para el filete 4 entre chapa vertical y asiento: leer la tabla; si pide 5~mm, se sube (el cálculo con 4 queda del lado seguro).', '\\item Criterio W12 de la tabla 18 para el bulón deslizante (levantamiento ' + fm(ds['up_VU'],2) + r'~kN): releer.', '\\item Casos constructivos de la tabla 18 (342, 345, 331, 452 y K4 del filete asiento–poste): releer (S-U01).',
                   '\item Revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{\\_cargas-v19/run\\_all.py}: fuerzas por apoyo de las 14 corridas.', '\\item \\texttt{postes\\_fuerzas.py}: esfuerzos de barra de los 22 postes (bloque 8).', '\\item \\texttt{postes\\_risa.py}: tensiones de esquina de los postes (bloque 12) y su fatiga.', '\\item \\texttt{ts\\_global.py}: tensión y torsión del TS bajo los postes (bloque 9).', '\\item \\texttt{calc.py}: verificaciones (\\texttt{checks.json}).',
                '\\item \\texttt{build\\_old.py}: bloques de cada verificación y esquemas.', '\\item \\texttt{build.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados con su fuente', 'Hecho (RISA V19, STEP)'), fila('Cláusulas leídas y aplicadas', 'ISO 5049-1 §7.2.1, t.21 y t.24 y CIRSOC 302-2005 cap. 8 en esta revisión; t.18 a releer (S-U01); AISC 360-22 J3.2 como fuente secundaria'), fila('Unidades', 'Hecho'),
                  fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho'), fila('Revisión independiente', 'Agente que no participó (09/12): 13 observaciones, corregidas salvo las pendientes; segunda revisión antes de emitir'), fila('Registro de supuestos', 'Hecho')]
SUP = [dict(id='S-025', dato='Curvas de fatiga t.21 (clase C)', valor='lectura digital (fatiga de barras Rev. 9)', fuente='ISO 5049-1 t.21', impacto='F1–F12', estado='a verificar'),
       dict(id='S-027', dato='Espesor de arandela-placa', valor='8 mm ($\\ge5/16″$)', fuente='AISC 360-22 J3.2 (fuente secundaria)', impacto='S14', estado='a verificar'),
       dict(id='S-U01', dato='Casos constructivos de la t.18', valor='342, 345, 331 (K3); 452 (K4); filete asiento–poste: K4', fuente='Rev. 2 (t.18 leída el 04/12); K4 del asiento–poste: el más severo', impacto='F1–F12', estado='a verificar'),
       dict(id='S-U02', dato='Corte clase C, t.24', valor='56 / 65 MPa ($\\kappa=-1$)', fuente='Lectura de la pág. 39 (−3 \\%)', impacto='F3, F9', estado='a verificar'),
       dict(id='S-U03', dato='Sección del poste 80×80×6,35', valor='$r_{ext}=2t$, $r_{int}=t$ (numérico)', fuente='STEP (S18-1)', impacto='S1, S7, F1', estado='a verificar'),
       dict(id='S-U04', dato='Carga del asiento', valor='uniforme en los 180 de calce', fuente='S18-2', impacto='S9', estado='a verificar'),
       dict(id='S-U05', dato='Acero de los tubos', valor='$f_y\\ge235\\MPa$', fuente='IRAM-IAS U 500-2592 (S19-2)', impacto='todas', estado='a verificar'),
       dict(id='S-U06', dato='Acero de la UPN 140 de la cinta', valor='$f_y\\ge235\\MPa$', fuente='proveedor (S19-5)', impacto='S16', estado='a verificar'),
       dict(id='S-U07', dato='Mínimo del ciclo de $F_t$ en el fijo', valor='el de las combinaciones de caso I de RISA ($\\kappa\\approx0{,}77$)', fuente='iface\\_fijo.py; si la cinta opera vacía, pedir esa corrida', impacto='F5, F6, F10', estado='a verificar'),
       dict(id='S-U08', dato='Esfuerzos de RISA V19 con el método de análisis directo de la AISC 360-22', valor='rigidez 0{,}8$\\,EA$ y 0{,}8$\\,\\tau_b EI$ (Yes, Iterative); sin cargas nocionales', fuente='Fede, 9 dic (D-65): no se re-corre; la ISO 5049-1 no pide esa reducción', impacto='todas las estáticas; efecto no cuantificado', estado='a verificar')]
# ---- desglose de factores (D-65, D-66): una fila por verificación, cada norma con sus factores
def _ff(c):
    fat = c['tipo'] == 'fatiga'
    lc = '—' if c['lc'] is None else str(c['lc'])
    cs = 'I ($\\div$1,5)' if fat else ('I–III' if c['nu_cota'] else c['caso'])
    nu = '—' if fat else (('$\\ge$' if c['nu_cota'] else '') + fm(c['nu'], 2))
    ph = fm(c['phi'], 2) if c['phi'] < 1 else '—'
    fs = ('$\\ge$' if c['nu_cota'] and not fat else '') + fm(c['FS'], 2)
    return fila(c['id'], c['ref'].split(' ·')[0].split(',')[0], lc, cs, nu, ph, pct(c['U']), pct(c['U']*c['phi']), fs)
body += r"""
% =====================================================================
\section{Desglose de factores}
% =====================================================================
Regla del proyecto (D-65, D-66): cada norma con sus propios factores, sin mezclarlos.
\begin{enumerate}[nosep]
\item \textbf{Cargas.} Los esfuerzos de RISA V19 ya vienen multiplicados por $\nu$ de la ISO 5049-1 (1,5 / 1,33 / 1,2 en los casos I / II / III). No hay factores LRFD de carga (1,2D / 1,6L) ni cargas nocionales.
\item \textbf{Análisis.} RISA corre con el método de análisis directo de la AISC 360-22 (rigidez 0,8\,$EA$ y 0,8\,$\tau_b EI$, \emph{Yes (Iterative)}). No multiplica los esfuerzos por un número: cambia el reparto. Se declara (SUPUESTO S-U08) y no entra en el FS.
\item \textbf{ISO 5049-1 (rige).} Esfuerzo $\times\nu$ contra la resistencia sin dividir: $R_{p0,2}$ en chapas y barras, tabla ISO $\times\nu$ en filetes y bulones. Sin $\phi$.
\item \textbf{CIRSOC 302 (pared del TS).} Esfuerzo $\times\nu$ contra $\phi R_n$; al lado, el uso sin $\phi$.
\item \textbf{FS limpio} = resistencia de referencia / esfuerzo sin $\nu$ = $\nu/(U\,\phi)$. En filetes la referencia es la tabla ISO $\times\nu$, no $f_y$. Si la verificación usa fuerzas de interfaz envolventes de los casos I–III (sin LC), el FS se acota con $\nu = 1{,}2$ ($\ge$).
\item \textbf{Fatiga.} Cargas de caso I sin $\nu$ ($\div$\,1,5) contra el admisible de fatiga de la tabla ISO: FS = $1/U$ frente a ese admisible.
\end{enumerate}
\begin{longtable}{@{}lllcrcrrr@{}}
\caption{Factores por verificación.}\\\toprule
ID & Norma & LC & Caso & $\nu$ & $\phi$ & Uso & Uso sin $\phi$ & FS limpio\\\midrule\endhead
""" + "\n".join(_ff(c) for c in C if c['U'] > 0 and c['id'] not in ('F1h', 'F6h')) + r"""
\bottomrule\end{longtable}
"""

build('.', 'memoria-union-cinta-puente-rev3', P, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP,
      extra_preamble=r'\tikzset{pz/.style={draw=acero,fill=acero!18,line width=0.5pt},pn/.style={draw=nueva!80!black,fill=nueva!35,line width=0.5pt}}')
