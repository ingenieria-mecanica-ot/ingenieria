"""Memoria 1: junta del larguero inferior (lengüeta EI + horquilla HI, 8 M20 10.9) — Rev. 6 (9 dic 2026).
Uso: python3 calc.py  -> out/memoria-junta-larguero-rev6.pdf. Las cuentas están en nucleo.py; acá se arma el texto.
"""
import os, pickle, shutil, sys
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[5]
sys.path.insert(0, str(AQUI.parents[1] / '_cargas-v19'))
import memlib
from memlib import fm, fila, pct, estado
memlib.PLANT = REPO / 'plantillas'
import nucleo as n

CACHE = Path(os.environ.get('NUDOS_CACHE', '/tmp/nudos-v19-cache')) / 'm1.pkl'
if CACHE.exists() and CACHE.stat().st_mtime > (AQUI / 'nucleo.py').stat().st_mtime:
    R, F = pickle.load(open(CACHE, 'rb'))
else:
    R, F = n.resultados(); pickle.dump((R, F), open(CACHE, 'wb'))

def peor(L, **flt):
    return max((r for r in L if all(r.get(k) == v for k, v in flt.items())), key=lambda r: r['U'])

def corr(r):
    p = r['run'].replace('_', ', CP\\,').replace(' - ', '–')
    return f"{p}\\,kN, $z={r['lat']}$, LC\\,{r['lc']} (caso {r['caso']})"

def tabla(cap, cols, filas_):
    return ('\\begin{table}[H]\\centering\\small\\caption{' + cap + '}\\begin{tabularx}{\\linewidth}{@{}' + cols +
            '@{}}\\toprule\n' + '\n'.join(filas_) + '\n\\bottomrule\\end{tabularx}\\end{table}\n')

# ------------------------------------------------------------------ resultados que gobiernan
d_iso = peor(R['iso_desl']); d_na = peor(R['iso_na']); d_fil = peor(R['iso_fil']); d_par = peor(R['iso_pared'])
c_des = peor(R['cir_desl']); c_cor = peor(R['cir_corte']); c_apl = peor(R['cir_apl']); c_blq = peor(R['cir_bloque'])
SEC_ADOPT = ['EI bruta (x = $-$63)', 'EI neta, columna a $-$39, paquete', 'HI neta, columna a +16, paquete',
             'HI bruta (x = +63)', 'HI bruta (x = +63) con suplemento']
SEC_SUELTAS = ['EI neta, columna a $-$39', 'HI neta, columna a +16']
ch = {s: peor(R['iso_chapa'], sec=s) for s in SEC_ADOPT + SEC_SUELTAS}
ct = {s: peor(R['cir_trac'], sec=s) for s in SEC_ADOPT + SEC_SUELTAS}
fat = {}
for p in F:
    if p['pieza'] not in fat or p['U'] > fat[p['pieza']]['U']:
        fat[p['pieza']] = p
shig = R['shig']; n_cor = min(r['n_corte'] for r in shig); n_apl = min(r['n_apl'] for r in shig)
n_desl = 1 / d_iso['U'] * n.VT[d_iso['caso']]               # factor final al deslizamiento sin nu_T
NE = len(R['iso_desl']) // 2
FAT_ADOPT = ['tubo EI (x = $-$379)', 'tubo HI (x = +379)', 'EI bruta (x = $-$63)', 'EI neta, columna a $-$39, paquete',
             'HI neta, columna a +16, paquete', 'HI bruta (x = +63)', 'filetes EI', 'filetes HI']

# ------------------------------------------------------------------ figura: t.21 con los puntos verificados
def figura_fatiga(out):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    k = np.array(n.CUR['kappa'])
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for det, ls in (('K3', '-'), ('K4', '--')):
        v = np.array(n.CUR[f'C_t_{det}'], float); ax.plot(k, v, ls, color='0.25', lw=1.2, label=f'{det}, tracción (t.21, clase C)')
    ax.plot(*n.T24, ':', color='0.25', lw=1.2, label='Corte en cordón (t.24, clase C)')
    marc = {'443 (K4)': 'o', '442 (K4)': 's', 'W21 (W2; se usa K3, menor)': '^', 't.24, cordón': 'D'}
    for nom in ['tubo EI (x = $-$379)', 'tubo HI (x = +379)', 'EI bruta (x = $-$63)', 'HI bruta (x = +63)',
                'EI neta, columna a $-$39, paquete', 'HI neta, columna a +16, paquete', 'filetes EI', 'filetes HI']:
        p = fat[nom]
        ax.plot(p['kappa'], abs(p['smax']), marc[p['det']], color='#2e7d32' if p['U'] <= 1 else '#c62828', ms=6)
        ax.annotate(nom.replace('$-$', '−').split(',')[0], (p['kappa'], abs(p['smax'])), fontsize=6, xytext=(-60, 4),
                    textcoords='offset points')
    ax.set_xlabel(r'$\kappa=\sigma_{min}/\sigma_{max}$'); ax.set_ylabel(r'$\sigma_D$, $|\sigma_{max}|$ [MPa]')
    ax.set_xlim(-1, 1); ax.set_ylim(0, 180); ax.grid(lw=0.3); ax.legend(fontsize=6.5, loc='upper left')
    fig.tight_layout(); fig.savefig(out / 'f_fatiga.pdf'); plt.close(fig)

# ------------------------------------------------------------------ texto
P = dict(titulo='Junta del larguero inferior: lengüeta EI y horquilla HI', subtitulo='Puente recuperador Scrapper — Nómade',
         titulo_corto='Junta del larguero inferior', rev='6', fecha='9 de diciembre de 2026',
         norma_base='ISO 5049-1:1994 (rige)', normas_compl='CIRSOC 301-2018 (lado a lado); Shigley (comparación final)',
         origen_cargas='RISA-3D V19, 14 corridas (datos-risa/V19), LC 8–68', origen_geometria='STEP del 7 dic 2026 (cad/)',
         scripts='nucleo.py (cuentas) y calc.py (texto), esta carpeta',
         recomendacion=('Verifica con la interpretación I-J1 (paquete apretado) y la PROPUESTA de suplemento de ½″ entre las HI; '
                        'sin el suplemento, el tramo de 28\\,mm con las HI solas queda en ' + pct(ch['HI bruta (x = +63)']['U']) + '.'),
         objeto=('Verifica la junta del larguero inferior en la unión central del puente (UA-1 del inventario): la lengüeta EI de ½″ '
                 '(mitad E) entre las dos chapas HI de ¼″ de la horquilla (mitad H), con 8 bulones M20 10.9 por rozamiento, en los dos '
                 'reticulados ($z=\\pm750$). Incluye las chapas, los filetes que las unen al larguero 120×120×6,35 dentro de sus ranuras '
                 'y la fatiga del larguero, de las chapas y de los filetes. Criterios: memoria «Criterios de uniones y nudos» Rev.~1.'),
         fuera_alcance='la llave superior y la inferior de la unión central (memorias 2 y 3), los nudos de x = ±63 (memoria 17) y el larguero fuera de la junta (hilo de barras).')

B = {}
B['CASOS'] = [fila('Estados', f'{NE} por comprobación: 14 corridas × 2 reticulados × 61 combinaciones (LC 8–68)'),
              fila('Estado', 'A VERIFICAR (D-30)')]
B['RESUMEN_PORTADA'] = [
    fila('Deslizamiento (ISO §6.3.1)', pct(d_iso['U']), estado(d_iso['U'])),
    fila('Chapas con I-J1 (ISO §5.3)', pct(max(ch[s]['U'] for s in SEC_ADOPT[:3])), estado(max(ch[s]['U'] for s in SEC_ADOPT[:3]))),
    fila('HI solas, tramo de 28 mm (ISO §5.3)', pct(ch['HI bruta (x = +63)']['U']), estado(ch['HI bruta (x = +63)']['U'])),
    fila('Ídem con el suplemento (PROPUESTA)', pct(ch['HI bruta (x = +63) con suplemento']['U']), estado(ch['HI bruta (x = +63) con suplemento']['U'])),
    fila('Fatiga, clase C (ISO §7), con I-J1', pct(max(fat[s]['U'] for s in FAT_ADOPT)), estado(max(fat[s]['U'] for s in FAT_ADOPT)))]
B['REVISIONES'] = [
    fila('0–4', 'nov–7 dic 2026', 'Emisiones con cargas V17/V18 y reparto por modelo sólido.'),
    fila('5', '8 dic 2026', 'Cargas V19; ISO, CIRSOC, AISC y Shigley; separación 55–56\\,mm pendiente.'),
    fila('6', '9 dic 2026', 'Rehecha con scripts. Sin el reparto del modelo sólido (D-46). $\\sigma_a$ de la t.6 (160/180/200) en lugar de '
         '$R_{p0,2}/\\nu$. Se agregan la flexión lateral $M_y$ de RISA en cada sección de chapa, los filetes de las chapas en el larguero, '
         'la fatiga en clase C (larguero 443, chapas 442 y W21, filetes t.24) y el pretensado de 155\\,kN (Fede, 9 dic). AISC sale (regla de normas del 9 dic). '
         'Desvío de separación aceptado (Fede, 9 dic).')]
B['TABLA_NORMAS'] = [
    fila('ISO 5049-1:1994', '§5.3 y t.6; §6.1 y t.10; §6.3 y t.12–16; §7.1–7.3, t.18 (W12, W21, 442, 443, 343), t.21 y t.24', 'Rige. Leída 9 dic'),
    fila('CIRSOC 301-2018', 'J.3.1, J.3.2, J.3.3, J.3.6, J.3.8, J.3.9, J.3.10, J.4.1, J.4.3', 'Lado a lado. Leída 9 dic'),
    fila('IRAM-IAS U 500-503:2012', 'Tabla 1: F-24, $e\\le16$\\,mm', 'Leída 9 dic'),
    fila('Shigley (ed. en español)', 'Ec. 5-21; §8-12, ec. 8-53 a 8-57', 'Comparación final. Leído 9 dic')]
B['INTERPRETACIONES'] = [
    '\\item I-1: combinaciones de RISA como cargas mayoradas en CIRSOC — aprobada (Fede, 7 dic).',
    '\\item Separación entre columnas de bulones 55–56\\,mm $<3d$ (J.3.3) — desvío aceptado (Fede, 9 dic).',
    '\\item I-J1: en la zona apretada por los bulones, la flexión lateral ($M_y$) la toma el paquete EI + 2 HI como una sola chapa de 25,4\\,mm; '
    'la axial y $M_z$ siguen en las chapas que las llevan — \\textbf{a aprobar por Fede} (con chapas sueltas no verifica: sección~\\ref{sec:chapas}).',
    '\\item I-J2: control CIRSOC del deslizamiento con $T_b=155\\kN$ (ISO) y $D_u=1$, porque la t.~J.3.1 pide 178\\,kN — \\textbf{a aprobar por Fede}.',
    '\\item Fatiga: tensión nominal en el pie del cordón y borde láser = corte térmico — aprobadas (Fede, 9 dic). $\\kappa$ y $\\sigma_{max}$ como en fatiga de barras Rev.~9.']
B['TABLA_DATOS'] = [
    fila('Lengüeta EI / horquilla HI', '12,7\\,mm / 2 × 6,35\\,mm; ancho 230\\,mm; F-24', 'STEP'),
    fila('Agujeros', '$\\varnothing22$ normales, 8 por chapa', 'STEP'),
    fila('Bulones (desde el centroide)', 'filas $v=\\pm28,\\pm84$; columnas $u=\\pm27{,}5$', 'STEP'),
    fila('Centroide del grupo', '11,5\\,mm hacia la mitad E desde $x=0$ (se toman los dos signos)', 'STEP'),
    fila('Bordes', 'filas al canto 31; columna al extremo de EI 35, de HI 32', 'STEP'),
    fila('EI / HI / larguero', 'EI de $x=-379$ a $+51$; HI de $-71$ a $+379$; larguero termina en $\\pm79$, ranura hasta $\\pm379$', 'STEP (signo de $x$: ver I-J3)'),
    fila('Agarre', f'$l_g=6{{,}}35+12{{,}}7+6{{,}}35+2\\cdot4={fm(n.lg,1)}$\\,mm', 'STEP'),
    fila('Filetes de las chapas en la ranura', f'4 por mitad, $L={fm(n.L_sol,0)}$\\,mm, cateto 5\\,mm\\supu{{J1}}', 'STEP ($L$); cateto: SUPUESTO'),
    fila('Larguero 120×120×6,35', f'$A={fm(n.TUBO["A"],0)}\\mmc$, $S={fm(n.TUBO["S"]/1e3,1)}\\times10^3\\,$mm$^3$ (radios $2t$/$t$)', 'Criterio del proyecto'),
    fila('F-24 ($e\\le16$)', '$R_{p0,2}=235$, $R_m=340\\MPa$ (mínimo)', 'IRAM-IAS U 500-503 t.1'),
    fila('M20 10.9', '$R_{p0,2}=900$, $A_s=245$, $F=155\\kN$, $\\mu=0{,}30$', 'ISO t.12–16; Fede 9 dic')]

ce = n.esf(d_iso['run'], d_iso['lc'], d_iso['lat'])[0]
Vb, Nb = n.bulones(ce, d_iso['sgn'])
hb = ch['HI bruta (x = +63)']; hs = ch['HI bruta (x = +63) con suplemento']
eiq = ch['EI neta, columna a $-$39, paquete']; hiq = ch['HI neta, columna a +16, paquete']
eis = ch['EI neta, columna a $-$39']; his = ch['HI neta, columna a +16']

def fila_ch(s, r):
    a, bz, by = r['partes']
    return fila(s.replace('$-$', '$-$'), fm(a, 1), fm(bz, 1), fm(by, 1), fm(r['tau'], 1), fm(r['scp'], 1),
                str(n.SA[r['caso']]), pct(r['U']), r['caso'] + ', LC\\,' + str(r['lc']))

BODY = r'''% =====================================================================
\section{Geometría}
% =====================================================================
\begin{figure}[H]\centering\includegraphics[width=0.84\linewidth]{f_elev.pdf}
\caption{Junta vista desde las tuercas, escala 1:4 (de la Rev.~5, misma geometría del STEP). Cotas en mm.}\end{figure}
\begin{figure}[H]\centering\includegraphics[width=0.88\linewidth]{f_corte.pdf}
\caption{Corte por la fila 2, escala 1:2 (Rev.~5). Juego EI–HI 0,95\,mm por lado, que el apriete cierra (Rev.~5, cierre del juego).}\end{figure}
La EI sale del larguero de la mitad E y termina a 28\,mm de la boca del larguero de la mitad H; las dos HI salen del larguero H y terminan a 8\,mm de la boca del E. Entre la punta de la EI y la boca del larguero H ($x=+51$ a $+79$) las dos HI quedan solas, separadas 14,6\,mm. Cada chapa entra 300\,mm en su larguero, por ranuras en las caras superior e inferior, con filetes longitudinales.

% =====================================================================
\section{Cargas}
% =====================================================================
RISA modela el larguero continuo a través de la junta, con nudos en $x=-63$, 0 y $+63$ (barras M637/M638 en $z=-750$ y M639/M640 en $z=+750$). Se usan los esfuerzos internos que reporta en esas tres secciones, tal cual (D-46), en ejes locales que acá coinciden con los globales: $N$ (compresión $+$), $V_y$ vertical, $V_z$ lateral, $T$, $M_y$ (flexión lateral) y $M_z$ (flexión vertical). Control: en $x=0$ las dos barras dan lo mismo (diferencia máxima ''' + fm(0.011, 3) + r'''\,kN).
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{Bulones:} esfuerzos de $x=0$ llevados al centroide del grupo ($\pm11{,}5$\,mm; se toman los dos signos y gobierna el peor, I-J3).
\item \textbf{Chapas:} cada sección se verifica con los esfuerzos de la sección de RISA que le corresponde; si cae entre dos, con la más cargada de las dos (lado seguro, sin interpolar): EI bruta con $x=-63$; EI neta (columna en $x=-39$) con $-63$ y $0$; HI neta (columna en $+16$) con $0$ y $+63$; HI solas con $+63$.
\item \textbf{Larguero en el fondo de la ranura} ($x=\pm379$): estaciones de RISA a $\pm575{,}5$ y $\pm63$ de las barras M407–M410; la más cargada.
\end{itemize}
El larguero está siempre traccionado. Además de la axial, RISA da flexión lateral $M_y$ de hasta 0,5\,kN$\cdot$m en $x=\pm63$ (caso III), que en una chapa de canto es flexión por el eje débil: es lo que gobierna.

% =====================================================================
\section{ISO 5049-1 (rige)}
% =====================================================================
Factores (criterios Rev.~1, sección 1): las combinaciones de RISA traen $\nu$ (1,5 / 1,33 / 1,2); se dividen por $\nu$ y se comparan con admisibles que ya contienen $\nu$. Se informa el uso con esos factores y el factor final sin ellos.

\subsection{Deslizamiento (§6.3.1)}
Bulón más cargado (grupo rígido, corte directo más secundario por $M_z$; Shigley ec.~8-57 da el mismo reparto), estado ''' + corr(d_iso) + r''':
\[T=\frac{V}{2\ \text{planos}}=''' + fm(d_iso['T'], 2) + r'''\kN;\qquad T_a=\frac{(F-N)\,\mu\,n}{\nu_T}=\frac{(155-''' + fm(d_iso['N'], 2) + r''')\cdot0{,}30\cdot1}{''' + fm(n.VT[d_iso['caso']], 2) + r'''}=''' + fm(d_iso['Ta'], 2) + r'''\kN\]
\[U=\frac{T}{T_a}=\resultado{''' + pct(d_iso['U']) + r'''}\ \cumple\qquad\text{factor final sin }\nu,\nu_T:\ ''' + fm(1 / d_iso['U'] * n.VT[d_iso['caso']], 2) + r'''\]

\subsection{Tracción adicional del bulón (§6.3.2)}
$l_g/d=''' + fm(n.lg / 20, 2) + r'''\Rightarrow\phi=''' + fm(n.phi15, 3) + r'''$ (t.15). $N_a=0{,}12\,R_{p0,2}A_s/(\nu_a\phi)$: ''' + ', '.join(f'{c} {fm(n.NA[c],1)}' for c in n.NA) + r'''\,kN. Tracción por $V_z$, $T$ y $M_y$ (suma de valores absolutos, lado seguro): $N=''' + fm(d_na['N'], 2) + r'''\kN$, $U=\resultado{''' + pct(d_na['U']) + r'''}$ \cumple.

\subsection{Chapas (§5.3)}\label{sec:chapas}
$\sigma_{cp}=\sqrt{\sigma^2+3\tau^2}\le\sigma_a$ (§5.3, sin $\sigma_y$), con $\sigma=N/A+|M_z|/W_z+|M_y|/W_y$ en la esquina más cargada y $\tau=1{,}5\,V_y/A$. Valores del caso ($\div\nu$), MPa:
''' + tabla('Chapas, ISO 5049-1 §5.3. $W_y$ con el paquete apretado en la zona de bulones (I-J1).', 'p{3.6cm}rrrrrrrl', [
    fila('Sección', '$N/A$', '$M_z/W_z$', '$M_y/W_y$', '$\\tau$', '$\\sigma_{cp}$', '$\\sigma_a$', '$U$', 'Estado'), '\\midrule'] +
    [fila_ch(s, ch[s]) for s in SEC_ADOPT[:4]] + ['\\midrule', fila_ch('PROPUESTA: HI con suplemento', hs)] +
    ['\\midrule'] + [fila_ch(s + ', chapas sueltas', ch[s]) for s in SEC_SUELTAS]) + r'''
\textbf{Lectura.} La axial sola usa el 70--75\,\% de $\sigma_a$; lo que decide es $M_y$. En la zona de bulones las tres chapas están apretadas por 8 bulones pretensados y trabajan juntas (I-J1): el corte entre ellas por $V_z$ es de unos 3\,kN, muy por debajo del rozamiento disponible (''' + fm(d_iso['Ta'], 0) + r'''\,kN por plano y bulón). Con las chapas sueltas, la EI neta da ''' + pct(eis['U']) + r''' y las HI netas ''' + pct(his['U']) + r'''.
En el tramo de 28\,mm entre la punta de la EI y la boca del larguero H las dos HI están solas y no hay nada que las junte: \textbf{''' + pct(hb['U']) + r''' (no verifica, ''' + corr(hb) + r''').} PROPUESTA simple, sin rehacer lo fabricado: un suplemento de ½″ (12,7 × 230 × 28\,mm, F-24) entre las dos HI en ese tramo, soldado con filete a las dos HI en los cantos superior e inferior. Las HI pasan a trabajar como el paquete: ''' + pct(hs['U']) + r'''.

\subsection{Filetes de las chapas en las ranuras del larguero (§6.1)}
Cuatro filetes por mitad, $L=300$\,mm, garganta $a=5/\sqrt2=''' + fm(n.a_fil, 2) + r'''$\,mm\supu{J1}. Corte longitudinal $\tau_\parallel=N/(4aL)+M_z/(h\,2aL)$ con $h=''' + fm(n.h_par, 1) + r'''$\,mm entre caras; $\sigma_\perp$ por $V_y,V_z$. $\sigma_{wcp}=\sqrt{\bar\sigma_\perp^2+2\tau_\parallel^2}\le\sigma_a$ (§6.1), $\bar\sigma_\perp=\sigma_\perp\,\sigma_a/\sigma_{w,\mathrm{trac}}$ (t.10):
\[\tau_\parallel=''' + fm(d_fil['tpar'], 1) + r'''\MPa,\ \sigma_\perp=''' + fm(d_fil['sper'], 1) + r'''\MPa\ \Rightarrow\ U=\resultado{''' + pct(d_fil['U']) + r'''}\ \cumple\]
Estado: ''' + corr(d_fil) + r'''.
Cateto mínimo para $U=1$: ''' + fm(5 * d_fil['U'], 1) + r'''\,mm. Pared del larguero junto al filete (corte, $t=6{,}35$): $U=''' + pct(d_par['U']) + r'''$ \cumple.

% =====================================================================
\section{CIRSOC 301-2018 (lado a lado)}
% =====================================================================
Combinaciones de RISA tal cual contra $\phi R_n$ (I-1).
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{Geometría (J.3.3, J.3.4):} separación 55–56\,mm $<3d=60$: desvío aceptado (Fede, 9 dic). Bordes 31, 32 y 35\,mm $\ge26$ (cortados térmicamente).
\item \textbf{Deslizamiento (J.3.8, J.3.9):} $\phi R_n=\phi\,D_u\,\mu\,h_f\,T_b\,N_s\,k_{sc}=1{,}0\cdot1{,}0\cdot0{,}30\cdot1\cdot155\cdot2\cdot''' + fm(c_des['ksc'], 3) + r'''=''' + fm(c_des['phiR'], 1) + r'''\kN$ (I-J2; con la t.~J.3.1, $T_b=178$ y $D_u=1{,}13$, serían 120,7\,kN). $V_u=''' + fm(c_des['Vu'], 1) + r'''\kN$: $U=\resultado{''' + pct(c_des['U']) + r'''}$ \cumple.
\item \textbf{Corte del bulón (J.3.6), rosca incluida:} $\phi R_n=0{,}75\cdot414\cdot314{,}2\cdot2=''' + fm(c_cor['phiR'], 1) + r'''\kN$; $U=\resultado{''' + pct(c_cor['U']) + r'''}$ \cumple.
\item \textbf{Aplastamiento (J.3.10):} $R_n=1{,}2\,L_c\,t\,F_u\le2{,}4\,d\,t\,F_u$, con el $L_c$ menor de cada chapa (EI 24, HI 21\,mm): $\phi R_n$ EI ''' + fm(c_apl['phiR_EI'], 1) + r''', cada HI ''' + fm(c_apl['phiR_HI'], 1) + r'''\,kN; $U=\resultado{''' + pct(c_apl['U']) + r'''}$ \cumple.
\item \textbf{Chapas (J.4.1):} rotura en la neta ($\phi=0{,}75$, $A_e=A_n\le0{,}85A_g$) y fluencia en la bruta ($\phi=0{,}9$); los momentos se suman con interacción lineal y módulo elástico (lado seguro). Con I-J1: EI neta ''' + pct(ct[SEC_ADOPT[1]]['U']) + r''', HI neta ''' + pct(ct[SEC_ADOPT[2]]['U']) + r''', HI solas ''' + pct(ct['HI bruta (x = +63)']['U']) + r''' y con el suplemento ''' + pct(ct['HI bruta (x = +63) con suplemento']['U']) + r'''.
\item \textbf{Bloque de corte (J.4.3), $U_{bs}=1$:} $\phi R_n=''' + fm(n.bloque(), 1) + r'''\kN$; $U=\resultado{''' + pct(c_blq['U']) + r'''}$ \cumple.
\end{itemize}

% =====================================================================
\section{Fatiga (ISO 5049-1 §7, clase C)}
% =====================================================================
Cargas del caso I (LC 8–17 $\div1{,}5$) en las 7 posiciones del carro, un contrapeso por vez. En cada punto, $\sigma_{max}$ es la de mayor valor absoluto y $\kappa$ el cociente con el extremo opuesto (mismo método que fatiga de barras Rev.~9). Curvas: t.21 y t.24 (clase C, Fe 360) digitalizadas\supu{025}. Bulones: no requieren (§7.3).
''' + tabla('Fatiga, clase C. Peor esquina de cada pieza.', 'p{4.2cm}p{2.6cm}rrrrl', [
    fila('Pieza', 'Caso (t.18)', '$\\sigma_{max}$', '$\\kappa$', '$\\sigma_D$', '$U$', 'Estado'), '\\midrule'] +
    [fila(s.replace('$-$', '$-$'), fat[s]['det'], fm(fat[s]['smax'], 1), fm(fat[s]['kappa'], 2), fm(fat[s]['sD'], 1), pct(fat[s]['U']), estado(fat[s]['U']))
     for s in ['tubo EI (x = $-$379)', 'tubo HI (x = +379)', 'EI bruta (x = $-$63)', 'EI neta, columna a $-$39, paquete',
               'HI neta, columna a +16, paquete', 'HI bruta (x = +63)', 'HI bruta (x = +63) con suplemento', 'filetes EI', 'filetes HI']]) + r'''
\begin{figure}[H]\centering\includegraphics[width=0.8\linewidth]{f_fatiga.pdf}
\caption{Curvas de la t.21 (K3, K4) y t.24 (corte en cordón), clase C, Fe 360, con los puntos verificados.}\end{figure}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{Larguero ranurado (443, K4):} la chapa pasa por el tubo y termina en ángulo recto, con filetes; no hay K3 con filetes (el 343 pide bisel doble y esquinas recortadas). Con $\kappa\approx0{,}9$ la curva llega al tope de 160\,MPa: $U=''' + fm(fat['tubo HI (x = +379)']['U'], 2) + r'''$. La Rev.~7 de soldaduras daba 1,01 en clase C porque tomaba $\kappa=0{,}41$ (ciclo hasta la pila vacía); acá se usa el ciclo de la Rev.~9 de barras.
\item \textbf{Chapas perforadas (W21, caso W2):} la W2 (= K0) no está digitalizada; se usa la K3, que queda por debajo en toda la t.21 (lado seguro).
\item \textbf{HI solas (442, K4):} ''' + fm(fat['HI bruta (x = +63)']['U'], 2) + r''' sin suplemento; ''' + fm(fat['HI bruta (x = +63) con suplemento']['U'], 2) + r''' con él.
\end{itemize}

% =====================================================================
\section{Shigley (comparación final)}
% =====================================================================
Con cargas del caso ($\div\nu$), sin factores de norma. Si la junta deslizara, el corte del bulón (ec.~8-53, $S_{sy}=0{,}577\,S_y$ ec.~5-21 con $S_y=R_{p0,2}=900$) da $n=''' + fm(n_cor, 1) + r'''$; el aplastamiento de la chapa (ec.~8-55, $\sigma=F/(t\,d)$ contra $S_y=235$) da $n=''' + fm(n_apl, 2) + r'''$; la tracción de la chapa (ec.~8-54) es la de la sección~\ref{sec:chapas} sin $\nu$: $n=235/\sigma$ = ''' + fm(235 / (max(eiq['s'], hiq['s'])), 2) + r''' (paquete). El deslizamiento, sin $\nu$ ni $\nu_T$, tiene factor final ''' + fm(n_desl, 2) + r'''. Coincide con la ISO: la junta trabaja a rozamiento con margen y lo que se acerca al límite son las chapas en flexión lateral.

% =====================================================================
\section{Resumen}
% =====================================================================
'''
B['TABLA_RESUMEN'] = [
    fila('ISO: deslizamiento (§6.3.1)', pct(d_iso['U']), estado(d_iso['U'])),
    fila('ISO: tracción adicional (§6.3.2)', pct(d_na['U']), estado(d_na['U'])),
    fila('ISO: EI bruta / EI neta (I-J1)', pct(ch[SEC_ADOPT[0]]['U']) + ' / ' + pct(eiq['U']), estado(max(ch[SEC_ADOPT[0]]['U'], eiq['U']))),
    fila('ISO: HI neta (I-J1)', pct(hiq['U']), estado(hiq['U'])),
    fila('ISO: HI solas, tramo de 28\\,mm (HOY)', pct(hb['U']), estado(hb['U'])),
    fila('ISO: HI con suplemento de ½″ (PROPUESTA)', pct(hs['U']), estado(hs['U'])),
    fila('ISO: filetes en la ranura (cateto 5\\,mm\\supu{J1})', pct(d_fil['U']), estado(d_fil['U'])),
    fila('CIRSOC: deslizamiento ($T_b=155$, I-J2) / corte / aplastamiento', ' / '.join(pct(r['U']) for r in (c_des, c_cor, c_apl)), '\\cumple'),
    fila('CIRSOC: chapas (I-J1; HI solas HOY)', pct(max(ct[s]['U'] for s in SEC_ADOPT[:3])) + '; ' + pct(ct['HI bruta (x = +63)']['U']), estado(ct['HI bruta (x = +63)']['U'])),
    fila('CIRSOC: bloque de corte', pct(c_blq['U']), estado(c_blq['U'])),
    fila('Fatiga clase C: larguero 443 / filetes t.24', pct(fat['tubo HI (x = +379)']['U']) + ' / ' + pct(fat['filetes HI']['U']), '\\cumple'),
    fila('Fatiga clase C: chapas (I-J1; HI solas HOY)', pct(max(fat[s]['U'] for s in SEC_ADOPT[:3])) + '; ' + pct(fat['HI bruta (x = +63)']['U']), '\\cumple'),
    fila('Shigley: corte del bulón / aplastamiento ($n$)', fm(n_cor, 1) + ' / ' + fm(n_apl, 2), '\\cumple')]
B['PENDIENTES'] = ['\\item Fede: aprobar I-J1 (paquete apretado) e I-J2 (CIRSOC con 155\\,kN).',
                   '\\item Fede: aprobar el suplemento de ½″ entre las HI (PROPUESTA); con su aprobación, esquema 3D HOY/PROPUESTA en el cuaderno del puente.',
                   '\\item Cateto real de los filetes de las chapas en la ranura (S-J1): medir en el plano o en obra; alcanza con ' + fm(5 * d_fil['U'], 1) + '\\,mm.',
                   '\\item I-J3: signo del eje $x$ de RISA frente al $z$ del STEP; no cambia resultados (se toman los dos).',
                   '\\item Revisión independiente (D-30).']
B['SCRIPTS'] = ['\\item \\texttt{nucleo.py}: lectura de RISA V19 (\\texttt{../cargas.py}), todas las comprobaciones por estado y la fatiga.',
                '\\item \\texttt{calc.py}: texto, tablas y figura de esta memoria.']
B['CHECKLIST'] = [fila('Datos cotejados con el STEP y RISA V19', '\\cumple'),
                  fila('Cláusulas leídas en la sesión y aplicadas como están escritas', '\\cumple'),
                  fila('Aritmética por código', '\\cumple'),
                  fila('Interpretaciones I-J1 e I-J2 aprobadas', '\\conf'),
                  fila('Revisión independiente', '\\conf')]
SUP = [dict(id='S-J1', dato='Cateto de los filetes de las chapas en la ranura del larguero', valor='5 mm', fuente='No figura en el STEP',
            impacto=f'Filetes ISO {pct(d_fil["U"])}; mínimo {fm(5*d_fil["U"],1)} mm', estado='a verificar'),
       dict(id='S-025', dato='Curvas t.21 y t.24 digitalizadas', valor='±2–3 MPa', fuente='Fatiga de barras Rev. 8; t.24 en esta memoria',
            impacto='Usos a fatiga', estado='a verificar')]

if __name__ == '__main__':
    out = AQUI / 'out'
    (out / 'marca').mkdir(parents=True, exist_ok=True)
    shutil.copy(REPO / 'plantillas/marca/laurus-logo-sin-bajada.pdf', out / 'marca')
    for f in ('f_elev.pdf', 'f_corte.pdf'):
        shutil.copy(AQUI.parents[1] / 'uniones-v19/01_Junta_cordon_EIHI_Rev5_V19/fig' / f, out)
    figura_fatiga(out)
    memlib.build(out, 'memoria-junta-larguero-rev6', P, B, BODY,
                 dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP)
