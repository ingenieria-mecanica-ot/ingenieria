"""Criterios de uniones y nudos del puente — Rev. 1 (9 dic 2026).
Toda la aritmética de la memoria está acá. Uso: python3 calc.py  -> criterios-uniones-rev1.tex/.pdf
Base: criterios Rev. 0 (7 dic). Cláusulas leídas el 9 dic 2026 en esta sesión:
ISO 5049-1:1994 §5.3 t.6, §6.1 t.9 t.10, §6.3 t.12–16, §7.1, §7.2.1–7.2.4, §7.3, t.18 (pág. 21), t.21;
CIRSOC 301-2018 J.3.3, J.3.8 (ec. J.3.4); IRAM-IAS U 500-503:2012 tabla 1.
"""
import json, shutil, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[5]
sys.path.insert(0, str(AQUI.parents[1] / '_cargas-v19'))
import memlib
from memlib import fm, fila
memlib.PLANT = REPO / 'plantillas'

# ---------------------------------------------------------------- datos leídos
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}                 # ISO 5049-1 §6.3.2 (nu_a), mismos que §5.3
SA = {'I': 160, 'II': 180, 'III': 200}                  # t.6 Fe 360, tracción/compresión [MPa]
TA = {'I': 93, 'II': 104, 'III': 116}                   # t.6 Fe 360, corte
W = {'filete_trac': (113, 127, 141), 'filete_comp': (130, 145, 163), 'corte': (113, 127, 141),
     'tope_trac': (160, 180, 200)}                      # t.10 Fe 360, casos I/II/III
VT = {'I': 1.4, 'II': 1.25, 'III': 1.1}                 # t.13
MU = 0.30                                               # t.12, Fe 360, superficies solo preparadas (sin granallar)
RP = 900.0; AS = 245.0                                  # t.16 nota (10.9) y t.14 (A_s M20)
F_T14 = 155.0; TA_T14 = {'I': 33.2, 'II': 37.2, 'III': 42.2}; MA = 610  # t.14, M20
PHI_T15 = {0.5: .43, 1: .42, 1.5: .40, 2: .38, 2.5: .36, 3: .33, 3.5: .32, 4: .30}
NA_T16 = {16: 41.6, 22: 42.7, 28: 44.2, 34: 45.4, 40: 46.6, 46: 47.9}   # t.16 M20 caso I [kN]

# ---------------------------------------------------------------- cuentas
F = 0.7 * RP * AS / 1e3                                 # §6.3.1, sigma_F = 0,7 Rp0,2
Ta = {c: F_T14 * MU * 1 / VT[c] for c in VT}            # §6.3.1, n = 1 plano
assert abs(F - F_T14) < 1.0 and all(abs(Ta[c] - TA_T14[c]) < 0.15 for c in Ta)
def Na(lg, caso='I'):
    import numpy as np
    k = sorted(PHI_T15); phi = float(np.interp(lg / 20, k, [PHI_T15[x] for x in k]))
    return 0.12 * RP * AS / (NU[caso] * phi) / 1e3, phi
for lg, v in NA_T16.items():                            # control de la fórmula contra la t.16
    assert abs(Na(lg)[0] - v) / v < 0.04, (lg, Na(lg), v)

# Ciclos (hilo de fatiga de barras, calc.py Rev. 9 ciclos(), A VERIFICAR); se recalculan acá
OPER = dict(eventos=210, t_evento=48723 / 210, avance=0.45, carril=0.725, carriles=25, frente=1.0,
            rho=1.6, anios=5, loc_anio=13, mov_por_barrida=2)
t_barrida = OPER['avance'] * OPER['carril'] * OPER['carriles'] * OPER['frente'] * OPER['rho']
barr_loc = 48723 / t_barrida
loc = OPER['anios'] * OPER['loc_anio']
barridas = barr_loc * loc
movs = OPER['mov_por_barrida'] * barridas
N = barridas + movs
clase = 'A' if N <= 2e5 else 'B' if N <= 6e5 else 'C'
assert clase == 'C'

CUR = json.loads((AQUI.parents[1] / 'fatiga-barras/rev-8/curvas_iso5049_t20_t21.json').read_text())

# ---------------------------------------------------------------- texto
P = dict(titulo='Criterios de verificación de uniones y nudos', subtitulo='Puente recuperador Scrapper — Nómade',
         titulo_corto='Criterios de uniones y nudos', rev='1', fecha='9 de diciembre de 2026',
         norma_base='ISO 5049-1:1994 (rige)', normas_compl='CIRSOC 301-2018; Shigley (control final)',
         origen_cargas='RISA-3D V19, 14 corridas (datos-risa/V19)', origen_geometria='STEP del 7 dic 2026 (cad/)',
         scripts='calc.py (esta carpeta)', recomendacion='Usar esta memoria como base de las 18 memorias de nudos y uniones; cada una cita la sección que aplica.',
         objeto=('Fija, para las 18 memorias de nudos y uniones del puente (plan en \\texttt{nudos-v19/INVENTARIO.md}), '
                 'qué norma se aplica y en qué orden, qué factor lleva cada carga y cada resistencia, los materiales, '
                 'el pretensado de los bulones y la base de la fatiga (clase, ciclos y curvas). Cada memoria cita esta y '
                 'no repite la deducción.'),
         fuera_alcance='la verificación de cada unión (va en su memoria), la cinta, el carro y la testera por dentro.')

B = {}
B['CASOS'] = [fila('Alcance', 'todas las uniones y nudos del puente'), fila('Estado', 'A VERIFICAR (D-30)')]
B['RESUMEN_PORTADA'] = [fila('Pretensado del M20 10.9 (ISO t.14)', '155\\,kN', '\\cumple'),
                        fila(f'Ciclos en la vida: {fm(N/1e5,2)}$\\times10^5$ (ISO §7.2.1)', 'clase ' + clase, '\\conf')]
B['REVISIONES'] = [fila('0', '7 dic 2026', 'Primera emisión (uniones abulonadas).'),
                   fila('1', '9 dic 2026', 'Alcance a todos los nudos (también soldados); regla de normas del 9 dic '
                        '(ISO + CIRSOC, Shigley de control, AISC solo para IDEA); pretensado 155\\,kN por ISO; tabla de '
                        'factores; fatiga clase C con ciclos de V19; desvío de separación de bulones aceptado.')]
B['TABLA_NORMAS'] = [
    fila('ISO 5049-1:1994', '§5.3 y t.6 (chapas); §6.1, t.9 y t.10 (soldaduras); §6.3, t.12–16 (bulones por rozamiento); '
         '§7.1–7.3, t.18 y t.19–21 (fatiga)', 'Rige. Leída 9 dic'),
    fila('CIRSOC 301-2018', 'Cap. J (J.3.3, J.3.8 leídas acá; el resto, en cada memoria) y cap. K (paredes de tubos)', 'Lado a lado'),
    fila('IRAM-IAS U 500-503:2012', 'Tabla 1: F-24 y F-36 por espesor', 'Leída 9 dic'),
    fila('Shigley (libro)', 'Cap. 8 (bulones) y cap. 9 (cordones): comparación final', 'Control'),
    fila('AISC 360-22', 'Solo para pasar resultados de IDEA StatiCa a ISO + CIRSOC', 'Referencia')]
B['INTERPRETACIONES'] = [
    '\\item Las combinaciones de RISA (casos ISO $\\times\\nu$) se usan como cargas mayoradas en CIRSOC 301 — Estado: aprobada por Fede, 7 dic (Rev.~0, I-1).',
    '\\item F-24 se trata como Fe 360 de la ISO (tablas 6, 10, 21) — Estado: decidido (HILOS.md, fatiga de barras).',
    '\\item Fatiga: borde cortado con láser = corte térmico; tensión nominal de la pieza en el pie del cordón; ancho de Whitmore en cartelas — Estado: aprobadas por Fede, 9 dic.',
    '\\item Separación entre columnas de bulones del larguero inferior 55–56\\,mm $<3d=60$\\,mm (CIRSOC 301 J.3.3) — Estado: desvío aceptado por Fede, 9 dic.',
    '\\item Ciclos: se suman barridas del carro y movimientos del puente (§7.2.1 literal) — Estado: aceptada por Fede, 9 dic.']
B['TABLA_DATOS'] = [
    fila('F-24, $e\\le16$\\,mm', '$R_{p0,2}=235$, $R_m=340$–$470\\MPa$ ($3\\le e\\le100$)', 'IRAM-IAS U 500-503 t.1'),
    fila('F-24, $16<e\\le40$\\,mm', '$R_{p0,2}=225\\MPa$', 'IRAM-IAS U 500-503 t.1'),
    fila('F-36 (piezas roscadas), $16<e\\le40$\\,mm', '$R_{p0,2}=345$, $R_m=490$–$630\\MPa$', 'IRAM-IAS U 500-503 t.1'),
    fila('Bulón M20 10.9', f'$R_{{p0,2}}={RP:.0f}\\MPa$, $A_s={AS:.0f}\\mmc$', 'ISO 5049-1 t.16 (nota) y t.14'),
    fila('Rozamiento (sin granallar)', f'$\\mu={fm(MU,2)}$', 'ISO 5049-1 t.12; D-06, ESTADO §12.4'),
    fila('Calidad de soldadura', 'especial (K3) en todo; inspección visual', 'D-11')]

def tabla(cap, cols, filas_):
    return ('\\begin{table}[H]\\centering\\small\\caption{' + cap + '}\\begin{tabularx}{\\linewidth}{@{}' + cols +
            '@{}}\\toprule\n' + '\n'.join(filas_) + '\n\\bottomrule\\end{tabularx}\\end{table}\n')

k = CUR['kappa']
fat_rows = [fila(f'{x:+.2f}'.replace('.', '{,}'), *(fm(CUR[c][i], 1) for c in ('C_t_K3', 'C_c_K3', 'C_t_K4', 'C_c_K4')))
            for i, x in enumerate(k)]

BODY = r'''% =====================================================================
\section{Factores: qué lleva cada carga y cada resistencia}
% =====================================================================
Regla de esta memoria y de todas las de uniones (pedido de Fede, 9 dic): cada verificación dice qué factores tiene la carga y cuáles la resistencia, por qué, y da el uso con esos factores y el factor de seguridad final sin ellos.
''' + tabla('Factores en juego.', 'p{2.6cm}p{2.4cm}X', [
    fila('Factor', 'Valor', 'Dónde está y cómo se usa'),
    '\\midrule',
    fila('$\\nu$ (casos I, II, III)', '1,5 / 1,33 / 1,2', 'Ya está multiplicado en las combinaciones de RISA (LC 8–17 caso I, 18–53 II, 54–68 III). '
         'ISO 5049-1 compara la carga del caso (combinación $\\div\\nu$) contra admisibles que ya contienen $\\nu$ (t.6, t.10). '
         'Se informa $U=\\sigma_{\\mathrm{RISA}}/(\\nu\\,\\sigma_a)$, que es lo mismo.'),
    fila('$\\nu_T$ (deslizamiento)', '1,4 / 1,25 / 1,1', 'ISO t.13; está dentro de $T_a$ (t.14). La fuerza de RISA se divide por $\\nu$ antes de compararla con $T_a$.'),
    fila('$\\nu_a$, $\\phi$ (tracción en el bulón)', 't.15', 'ISO §6.3.2: $N_a=0{,}12\\,R_{p0,2}A_s/(\\nu_a\\phi)$; carga del caso contra $N_a$.'),
    fila('$\\phi$ CIRSOC', 'J (0,75–1,0)', 'Resistencia de diseño $\\phi R_n$ contra la combinación de RISA tal cual (interpretación aprobada).'),
    fila('Fatiga', 'sin factor', 'ISO §7.1: cargas del caso I sin mayorar (LC 8–17 $\\div1{,}5$) contra $\\sigma_D$ de la t.21 (clase C).'),
    fila('Factor final', '—', 'Cociente entre la resistencia sin factores ($R_{p0,2}$, rotura, $F\\mu$) y la carga de servicio ($\\div\\nu$). Se da siempre junto al uso.')]) + r'''

% =====================================================================
\section{Uniones abulonadas: bulón M20 10.9 por rozamiento (ISO 5049-1 §6.3)}
% =====================================================================
\textbf{Pretensado.} §6.3.1: $\sigma_F=0{,}7\,R_{p0,2}$ (caso normal), con apriete controlado (llave dinamométrica o método de la tuerca, texto de la norma).
\[F=0{,}7\,R_{p0,2}\,A_s=0{,}7\times900\times245=\resultado{''' + fm(F, 1) + r'''\kN}\quad\text{(t.14: }F=155\kN,\ M_a=''' + str(MA) + r'''\Nm).\]
Se adopta $F=155\kN$ (decisión de Fede, 9 dic). Arandelas templadas bajo tuerca (§6.3.1.2).

\textbf{Fuerza transmisible por plano de rozamiento.} §6.3.1 y §6.3.2: $T_a=(F-N_a)\,\mu\,n/\nu_T$; sin tracción ($N=0$) y $n=1$:
\[T_{a,I}=\frac{155\times0{,}30}{1{,}4}=''' + fm(Ta['I'], 1) + r'''\kN;\quad T_{a,II}=''' + fm(Ta['II'], 1) + r'''\kN;\quad T_{a,III}=''' + fm(Ta['III'], 1) + r'''\kN\ \ \text{(coinciden con la t.14).}\]
\textbf{Tracción adicional.} §6.3.2: $N_a=0{,}12\,R_{p0,2}\,A_s/(\nu_a\,\phi)$, con $\phi$ de la t.15 según $l_g/d$. Control con la t.16 (M20, caso I): la fórmula reproduce la tabla con menos de 4\,\% de diferencia para $l_g=16$ a 46\,mm (assert en \texttt{calc.py}). Con tracción, $T_a$ se reduce con $(F-N_a)$.

\textbf{Fatiga de los bulones.} §7.3: los bulones de alta resistencia según §6.3 no requieren verificación a fatiga. Las chapas perforadas sí (t.18, W12 a W23).

\textbf{CIRSOC 301 lado a lado.} J.3.8: $R_d=\phi\,R_{str}$, $R_{str}=D_u\,\mu\,h_f\,T_b\,N_s$ (ec.~J.3.4), contra la combinación de RISA. J.3.3: separación mínima $3d=60\mm$; en el larguero inferior hay 55–56\,mm: desvío aceptado y registrado (Fede, 9 dic). Los demás estados límite (corte, aplastamiento, bloque de corte) se leen y citan en cada memoria.

% =====================================================================
\section{Chapas y soldaduras (ISO 5049-1 §5.3 y §6.1)}
% =====================================================================
''' + tabla('Admisibles ISO 5049-1 para Fe 360 (F-24) [MPa]. Casos I / II / III.', 'p{6.5cm}X', [
    fila('Chapa, tracción o compresión, $\\sigma_a$ (t.6)', ' / '.join(str(SA[c]) for c in SA)),
    fila('Chapa, corte, $\\tau_a$ (t.6)', ' / '.join(str(TA[c]) for c in TA)),
    fila('Filete, tracción transversal (t.10)', ' / '.join(map(str, W['filete_trac']))),
    fila('Filete, compresión transversal (t.10)', ' / '.join(map(str, W['filete_comp']))),
    fila('Todo cordón, corte (t.10)', ' / '.join(map(str, W['corte']))),
    fila('A tope, tracción (t.10)', ' / '.join(map(str, W['tope_trac'])))]) + r'''
Tensión de comparación en el cordón (§6.1): $\sigma_{wcp}=\sqrt{\bar\sigma_x^2+\bar\sigma_y^2-\bar\sigma_x\bar\sigma_y+2\tau^2}\le\sigma_a$, con $\bar\sigma=\sigma\,\sigma_a/\sigma_{w,\mathrm{all}}$. Calidad especial (t.9) en todos los filetes (D-11).
Pared de los tubos: ISO 5049-1 no la trata; se verifica solo por CIRSOC 301 cap.~K (D-29): en ese modo de falla rige CIRSOC.

% =====================================================================
\section{Fatiga (ISO 5049-1 §7)}
% =====================================================================
\textbf{Cargas.} §7.1: fuerzas del caso I. Se usan las LC 8–17 de RISA divididas por 1,5, en las 7 posiciones del carro, por contrapeso (27,5 y 40\,kN por separado). $\kappa=\sigma_{min}/\sigma_{max}$ (§7.2.2) por punto, con signo.

\textbf{Clase (§7.2.1).} A: $2\times10^4$–$2\times10^5$; B: $2\times10^5$–$6\times10^5$; C: más de $6\times10^5$. Cuenta del hilo de fatiga de barras (A VERIFICAR), recalculada acá:
''' + tabla('Ciclos en la vida útil.', 'p{6.2cm}X', [
    fila('Arena por evento (HTML de secuencias)', '48\\,723\\,t por locación en 210 eventos'),
    fila('Arena por barrida', f'$0{{,}}45\\times0{{,}}725\\times25\\times1{{,}}0\\supu{{F}}\\times1{{,}}6={fm(t_barrida,2)}$\\,t'),
    fila('Barridas por locación', fm(barr_loc, 0)),
    fila('Locaciones en la vida (5 años $\\times$ 13)', str(loc)),
    fila('Barridas en la vida (carro en U: una pasada por barra)', f'{fm(barridas/1e5,2)}$\\times10^5$'),
    fila('Movimientos del puente (2 por barrida, D-38)', f'{fm(movs/1e5,2)}$\\times10^5$'),
    fila('\\textbf{Total} (suma literal de §7.2.1)', f'\\textbf{{{fm(N/1e5,2)}$\\times10^5>6\\times10^5$: clase {clase}}}')]) + r'''
\supu{F} Frente de pila de 1,0\,m: supuesto del hilo de barras (Fede: «mantengamos el 1\,m», 9 dic).

\textbf{Caso constructivo (§7.2.4, t.18).} Se asigna pieza por pieza sobre el STEP en cada memoria; K3 por calidad especial donde la t.18 lo permite. \textbf{Curvas:} t.21 (clase C), Fe 360; tope 160\,MPa. Lectura digitalizada de la Rev.~8 de barras (supuesto S-025, $\pm2\MPa$):
''' + tabla('$\\sigma_D$ clase C, Fe 360 [MPa], t.21 digitalizada.', 'XXXXX',
            [fila('$\\kappa$', 'K3 tracción', 'K3 compresión', 'K4 tracción', 'K4 compresión'), '\\midrule'] + fat_rows) + r'''
Uso a fatiga: $U=|\sigma_{max}|/\sigma_D(\kappa)$, con el signo de $\sigma_{max}$ eligiendo la rama de tracción o de compresión.

% =====================================================================
\section{Orden de cada memoria}
% =====================================================================
\begin{enumerate}[leftmargin=1.4em,itemsep=1pt]
\item Geometría medida en el STEP (cotas desde bordes de pieza) y esquema tipo plano.
\item Esfuerzos de RISA V19 en los extremos de barra que llegan, tal como los reporta (D-46): sin superponer ni envolver posiciones.
\item ISO 5049-1 (rige) con la tabla de factores de la sección 1.
\item CIRSOC 301-2018 lado a lado (cap. J; cap. K para paredes de tubos).
\item Fatiga ISO 5049-1 §7 con el caso de la t.18 de cada pieza.
\item Shigley como comparación final.
\item Si algo no verifica: propuesta simple que no rehaga lo ya fabricado.
\end{enumerate}
'''
SUP = [dict(id='S-025', dato='Curvas t.21 digitalizadas', valor='±2 MPa', fuente='Fatiga de barras Rev. 8', impacto='Todo uso a fatiga', estado='a verificar'),
       dict(id='S-F1', dato='Frente de pila por barrida', valor='1,0 m', fuente='Hilo de barras; Fede 9 dic', impacto='Ciclos (clase C con margen del 21\\,\\%)', estado='a verificar')]
B['TABLA_RESUMEN'] = [fila('Pretensado M20 10.9', '155\\,kN (ISO t.14; $0{,}7R_{p0,2}A_s=$' + fm(F, 1) + '\\,kN)', '\\cumple'),
                      fila('Clase de fatiga', fm(N/1e5, 2) + '$\\times10^5$ ciclos: clase C', '\\conf')]
B['PENDIENTES'] = ['\\item Revisión independiente (D-30).', '\\item Memoria de fatiga de barras Rev. 9: confirmar la cuenta de ciclos cuando entre al repo.']
B['SCRIPTS'] = ['\\item \\texttt{calc.py}: todas las cuentas y los controles contra las tablas 14 y 16.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados con su fuente', '\\cumple'),
                  fila('Cláusulas leídas en la sesión y aplicadas como están escritas', '\\cumple'),
                  fila('Aritmética por código, con controles contra las tablas 14 y 16', '\\cumple'),
                  fila('Cuenta de ciclos cotejada con la memoria de barras Rev. 9', '\\conf'),
                  fila('Revisión independiente', '\\conf')]

if __name__ == '__main__':
    out = AQUI / 'out'
    (out / 'marca').mkdir(parents=True, exist_ok=True)
    shutil.copy(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf', out / 'marca')
    print(f'F={F:.1f} kN  Ta={Ta}  ciclos={N:.3e} clase {clase}  barr/loc={barr_loc:.0f}')
    memlib.build(out, 'criterios-uniones-rev1', P, B, BODY,
                 dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
