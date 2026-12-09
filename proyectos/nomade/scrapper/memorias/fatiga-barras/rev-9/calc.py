"""Memoria — Fatiga de barras del puente (ISO 5049-1 §7) con RISA V19. Rev. 9 (revisa y completa la Rev. 8).
Orden: V19_DIR=<caché> python3 prep_v19.py ; python3 fat9_datos.py ; python3 roz.py ; python3 calc.py"""
import rutas, json, math
import numpy as np
from memlib import fm, pct, estado, fila, build
from v19lib import NOMBRE

d = json.load(open(rutas.AQUI / 'fat9_datos.json')); G = d['grupos']; HEB = d['heb']
R = json.load(open(rutas.AQUI / 'roz.json'))
MV = json.load(open(rutas.AQUI / 'movil.json')); M2 = json.load(open(rutas.AQUI / 'movil_mont2.json')); VAL = json.load(open(rutas.AQUI / 'movil_val.json'))
UMR = MV['max_tipo']['RALA'][1][0]; UMT = MV['max_tipo']['riel'][1][0]; UMA = MV['max_tipo']['RAL'][1][0]
UMT2 = max(u for x, u in MV['perfil']['-750'] if not any(abs(abs(x) - r) < 0.6 for r in [13, 313, 1863, 2363, 3913, 4413, 5963, 6463, 8013, 8513, 10063, 10363, 10663]))
R8 = json.load(open(rutas.AQUI / 'rev8_reproducida.json'))   # fat_datos.py de la Rev. 8 corrido de nuevo (el fat_datos.json del repo es de una corrida anterior)
CV = json.load(open(rutas.AQUI / 'curvas_iso5049_t20_t21.json'))
# ---- alternativas del riel (decisión de Fede del 9/12: topes sin soldar + montantes; se suma el extremo 341 de la R-ALA)
_sD = lambda s_, K, k: float(np.interp(k, CV['kappa'], CV[f'C_{s_}_{K}']))
def alt(m, K_rala, w0):
    ra = max(abs(r[3]) / _sD('t' if r[3] > 0 else 'c', K_rala, r[4]) for r in m['rala'])
    if w0:   # W0 con κ ≥ −0,3, tracción y compresión: tope del Fe 360, 160 MPa (tabla 21, lectura gráfica: W0 llega a 160 cerca de κ = −0,4); fuera de eso, K3 (del lado seguro)
        tp = max(abs(sg) / (160.0 if k_ >= -0.3 else _sD('t' if sg > 0 else 'c', 'K3', k_)) for _, _, v in m['topes_det'] for sg, k_, _ in v)
    else:
        tp = m['max_tipo']['riel'][1][0]
    return ra, tp, m['max_tipo']['RAL'][1][0]
ALT = [('Hoy', alt(MV, 'K4', False)), ('Topes sin soldar (W0)', alt(MV, 'K4', True)), ('Montantes intermedios', alt(M2, 'K4', False)),
       ('R-ALA con extremo 341 (K3)', alt(MV, 'K3', False)), ('Las tres medidas', alt(M2, 'K3', True))]
orden = sorted(G, key=lambda s: -G[s]['U'])
U9 = G[orden[0]]['U']; Urueda = HEB['rueda']['U']; Urala = HEB['RALA']['U']; Utope = HEB['tope']['U']
U8heb = R8['1_Larguero HEB120']['UC3']
assert 0.5 < U9 < 1.2 and abs(U8heb - 0.934) < 0.01

# ---- ciclos (Rev. 7 §op: programa de vaciado del comitente; aritmética acá)
t_loc = 185 * 231.8 + 25 * 233.6; n_loc = 130; sw, av, rho, carr = 0.725, 0.45, 1.5, 25
N_ent = lambda h: n_loc * t_loc / (sw * av * rho * h)
N_tot = lambda h: N_ent(h) * (1 + 1 / carr)
h_lim = n_loc * t_loc * (1 + 1 / carr) / (sw * av * rho * 6e5)
assert 22 < h_lim < 23

# ---- rozamiento en el apoyo fijo
def rz(fx, key, t): return R[fx]['barras'][key][t]['U']
Hmax = max(R[f]['Hmax'] for f in R)
URZ = max(rz(f, k, 'conH') for f in R for k in R[f]['barras']); URZ0 = max(rz(f, k, 'sinH') for f in R for k in R[f]['barras'])
Xmax = max(R[f]['Xmax'] for f in R)

def nombre_det(t):
    return {'rueda': 'bajo la rueda del carro (nudo de la rueda)', 'tope': 'envolvente de los topes (cada 25 mm)', 'nudo': 'nudo con montante o cruce',
            'RALA': 'extremo de chapa de cierre R-ALA', 'RAL': 'rigidizador R-AL fuera de nudo', 'ext': 'extremo de barra física'}[t]
caso_det = {'rueda': '347 / 344 (K3)', 'tope': '344 (K3)', 'nudo': '347 (K3)', 'RALA': '441 (K4)', 'RAL': '333 (K3)', 'ext': '347 (K3)'}

P = dict(
    titulo='Verificación a fatiga de las barras del puente', subtitulo='Puente de la cinta de arena — cargas RISA V19',
    titulo_corto='Fatiga de barras del puente (V19)', rev='9', fecha='9 de diciembre de 2026',
    norma_base='ISO 5049-1:1994, cláusula 7', normas_compl='IRAM-IAS U 500-503:2012',
    origen_cargas='RISA V19 integrado, caso I (LC 8–17), 14 corridas', origen_geometria='Modelo RISA V19; STEP 10.03 del 7/12 (detalles sobre el riel)',
    scripts='\\texttt{prep\\_v19.py}, \\texttt{recon.py}, \\texttt{fat9\\_datos.py}, \\texttt{roz.py}, \\texttt{calc.py}',
    objeto=('Verificar a fatiga, según la ISO 5049-1:1994 cláusula 7, las barras del puente (grupos 1\\_ del modelo): extremos soldados, '
            'nudos intermedios de las barras físicas y los detalles soldados a mitad de barra sobre el riel HEB 120, con las cargas de las 14 corridas RISA V19. '
            'Revisa la Rev.~8: agrega los puntos entre estaciones de RISA, los detalles del riel medidos en el STEP y el rozamiento de los apoyos de la cinta.'),
    fuera_alcance='barras del carro del redler (hilo del carro); nudos, cartelas G1–G9 y uniones (hilo de nudos); topes de la barra de rodadura como pieza (memoria de topes); corte a fatiga (tablas 22–24).',
    recomendacion=(f"Clase C con calidad especial (K3) en todo. \\textbf{{El riel HEB 120 del carro no verifica con la rueda como carga móvil}} (D-44): "
                   f"extremos de las chapas de cierre R-ALA (441, K4) hasta {fm(UMR, 2)} y topes laterales soldados sobre el ala superior (344, K3) hasta {fm(UMT, 2)}, en el riel cargado. "
                   f"Causa: flexión local del riel entre montantes (tramos de 1\\,025~mm) bajo la rueda, sumada al axil del cordón. "
                   f"\\textbf{{Propuesta}} (sección~\\ref{{sec:alt}}): topes engrapados sin soldar (W0), extremos de R-ALA chaflanados y amolados (341, K3) y montantes intermedios; con las tres, R-ALA {fm(ALT[4][1][0], 2)} y topes {fm(ALT[4][1][1], 2)}. "
                   "El resto de las barras verifica: salientes 85~\\%, cordón 83~\\%, montantes 70~\\%. El apoyo fijo de la cinta (ahora en el centro) con rozamiento se verifica en la memoria de la unión cinta--puente."),
)
B = {}
B['CASOS'] = [fila('Clase', 'C en todo (I-1, a confirmar)'), fila('Calidad', 'K3 (especial) en todo; R-ALA fabricada sin chaflán: 441, K4'),
              fila('Rozamiento', 'carga adicional, caso II (§3.2.5): acá solo control (I-3)'), fila('Rueda del carro', 'carga móvil: superposición de la flexión local (D-44)')]
B['RESUMEN_PORTADA'] = [fila('Riel HEB, rueda móvil: extremo de R-ALA (K4)', fm(UMR, 2), estado(UMR)),
                        fila('Riel HEB, rueda móvil: topes en el ala superior (K3)', fm(UMT, 2), estado(UMT)),
                        fila('Barras del puente en las 7 posiciones de RISA, clase C', pct(U9), estado(U9)),
                        fila('Riel HEB bajo la rueda del carro, K3', pct(Urueda), estado(Urueda)),
                        fila('Apoyo fijo de la cinta con rozamiento (control)', fm(URZ, 2), 'Rige la memoria cinta--puente')]
B['REVISIONES'] = [fila('2–7', '25/11 – 7/12/2026', 'Clase C, K4/K3, operación real, curvas releídas, clases B/C por familia (solo en chats y Rev.~7 de soldaduras).'),
                   fila('8', '8 de diciembre de 2026', 'Cargas RISA V19, ciclo por contrapeso, plantilla del departamento. Riel HEB 0,93 en las 5 estaciones de RISA.'),
                   fila('9', P['fecha'], 'Esfuerzos reconstruidos en los nudos intermedios de las barras físicas (rueda del carro, montantes, cruces). '
                        'Detalles soldados sobre el riel medidos en el STEP. Rozamiento de los apoyos de la cinta. Clase C leída de §7.2.1 y §7.2.3. '
                        'Ciclos justificados sin el frente de 1~m. Logo y esquemas tipo plano. Solo barras del puente.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§7.1, §7.2.1 a §7.2.4, §7.3, tabla 18 (casos 333, 344, 347, 348, 441) y tablas 20–21', 'En el proyecto'),
                     fila('IRAM-IAS U 500-503:2012', 'F-24 equivalente al Fe 360', 'En el proyecto')]
B['INTERPRETACIONES'] = [
    '\\item \\textbf{I-1, clase C en todo:} la clase se asigna a cada elemento por su cantidad total de ciclos (§7.2.1) y la tensión máxima se supone en casi todos ellos (§7.2.3). La norma no trae regla para separar familias de ciclos: no se usa el criterio B/C de la Rev.~7. Contradice D-23 (unión cinta--puente en clase B, 4/12): aplicado a los postes de esa unión, C queda del lado seguro; la regla única la decide el responsable (interpretación n.º 3). — Estado: \\conf.',
    '\\item \\textbf{I-2:} el contrapeso es fijo durante la operación: el ciclo se arma por contrapeso (27,5 o 40~kN) y rige el peor (igual que la Rev.~8). — Estado: \\conf.',
    '\\item \\textbf{I-3, rozamiento:} decidido por el responsable el 9/12 con la letra de la ISO 5049-1: el rozamiento es carga adicional (§3.2.5~a, $\\mu=0{,}25$ para piezas con rozamiento de deslizamiento) y entra solo en el caso II; la fatiga se verifica con el caso I (§7.1). Acá va solo como control rotulado: los 20 deslizantes transmiten $\\mu\\,(|F_v|+|F_t|)$, acumulado en el apoyo fijo de su línea y alternado. — Estado: decidido (control).',
    '\\item \\textbf{I-4, topes del riel del carro:} cuadrado de $\\tfrac58$" (15,9~mm) sobre el ala de 11~mm: caso 344 ($e_1\\le1{,}5\\,e_2$), K3 (interpretación pendiente n.º 10 del registro). — Estado: \\conf.',
    '\\item \\textbf{I-5:} chapas de cierre R-ALA fabricadas con extremo recto: caso 441 (K4), igual que la Rev.~7 de soldaduras. Se aplica K4 en las cuatro esquinas, aunque la chapa está solo del lado interior (lado seguro). — Estado: \\conf.',
    '\\item \\textbf{I-6, rueda como carga móvil:} la envolvente sobre la posición de la rueda se arma superponiendo su flexión local sobre las corridas (excepción a D-32). — Estado: decidido por el responsable (D-44, 9/12).']
B['TABLA_DATOS'] = [fila('Acero', 'F-24 = Fe 360', 'IRAM-IAS U 500-503; ISO tabla 5'),
                    fila('Vida', '10 años × 13 locaciones = 130', 'Comitente (01/12)'),
                    fila('Arena por locación', f"{fm(t_loc, 0)} t", 'Programa de vaciado (Rev.~7 §op)'),
                    fila('Carril, avance, densidad', '0,725~m; 0,45~m; 1,5~t/m³; 25 carriles', 'Programa de vaciado (Rev.~7 §op)'),
                    fila('Cargas', 'LC 8–17 / 1,5', 'RISA V19, 14 corridas'),
                    fila('Secciones', 'tubos con $r_e=2t$, $r_i=t$; HEB 120 $A=3400$~mm² (catálogo = STEP)', 'Criterio del proyecto; STEP'),
                    fila('Curvas $\\sigma_D$', 'tablas 20 y 21, Fe 360 (tabla~\\ref{tab:curvas})', 'Lectura digital, $\\pm2\\MPa$ (S-025)')]
def fila_g(s):
    g = G[s]; b = g['best']
    return fila(NOMBRE[s], g['n'], f"{b[0]} {fm(b[2], 0)}", fm(b[5], 1), fm(b[7], 1), fm(b[8], 2), pct(g['U']), fm(g['K4'], 2), g['nK4'],
                fm(R8[s]['UC3'], 2) if s in R8 else '—')
B['TABLA_PU'] = [fila_g(s) for s in orden]
B['TABLA_HEB'] = [fila(nombre_det(t), caso_det[t], f"{v['best'][0]} {fm(v['best'][2], 0)}", fm(v['best'][7], 1), fm(v['best'][8], 2), pct(v['U']))
                  for t, v in sorted(HEB.items(), key=lambda kv: -kv[1]['U'])]
B['TABLA_ALT'] = [fila(n, f"{fm(r[0], 2)} {estado(r[0])}", f"{fm(r[1], 2)} {estado(r[1])}", fm(r[2], 2)) for n, r in ALT]
B['TABLA_ROZ'] = [fila(f, k.replace(' ', ', extremo '), fm(R[f]['Hmax'], 1), pct(r['sinH']['U']), fm(r['conH']['smax'], 1), fm(r['conH']['kappa'], 2), pct(r['conH']['U']))
                  for f in R for k, r in R[f]['barras'].items()]
B['TABLA_CURVAS'] = [fila(f"C {'tracción' if s == 't' else 'compresión'} {K}", *[fm(v, 1) for v in CV[f'C_{s}_{K}'][:9]]) for s in 'tc' for K in ('K3', 'K4')]
alias = lambda k: k.replace('RUEDA DER - CENTRO IZQUIERDO', 'RDCI').replace('RUEDA IZQ - CENTRO DERECHO', 'RICD').replace('IZQUIERDA-CENTRO', 'IZC').replace('DERECHA-CENTRO', 'DEC').replace('IZQUIERDA', 'IZQ').replace('DERECHA', 'DER').replace('CENTRADO', 'CEN').replace('_', ' / ')
B['TABLA_VAL'] = [fila(alias(v['de']), alias(v['a']), fm(v['D'], 0), fm(v['pico_pred'], 2), fm(v['pico_risa'], 2), fm(v['err_MPa'], 1)) for v in VAL]
nom_t = {'RALA': ('Extremo de chapa de cierre R-ALA', '441, K4'), 'riel': ('Topes sobre el ala superior', '344, K3'), 'RAL': ('Rigidizador R-AL', '333, K3')}
B['TABLA_MOVIL'] = [fila(nom_t[t][0], nom_t[t][1], f"{z:+d}, {fm(x, 0)}", fm(v[1], 1), fm(v[2], 2), fm(v[0], 2), estado(v[0])) for z, x, t, *v in MV['tabla']]
B['PLOT_MOVIL'] = [f"\\addplot[thick,acero] coordinates {{{' '.join(f'({x:.0f},{u:.3f})' for x, u in MV['perfil_topes']['750'])}}}; \\addlegendentry{{topes, riel $z=+750$}}",
                   f"\\addplot[thick,acero!50,dotted] coordinates {{{' '.join(f'({x:.0f},{u:.3f})' for x, u in MV['perfil_topes']['-750'])}}}; \\addlegendentry{{topes, riel $z=-750$}}",
                   f"\\addplot[only marks,mark=triangle*,mark size=2.4pt,bad] coordinates {{{' '.join(f'({r[1]:.0f},{r[2]:.3f})' for r in MV['rala'] if r[0] == 750)}}}; \\addlegendentry{{R-ALA, $z=+750$}}"]
def curva(key): return ' '.join(f'({k},{v})' for k, v in zip(CV['kappa'], CV[key]))
pts = lambda cond: ' '.join(f"({G[s]['best'][8]:.3f},{abs(G[s]['best'][7]):.1f})" for s in G if cond(G[s]['best']))
B['PLOT_B'] = [f"\\addplot[thick,acero] coordinates {{{curva('C_c_K3')}}}; \\addlegendentry{{K3 compresión}}",
               f"\\addplot[thick,acero,dashed] coordinates {{{curva('C_c_K4')}}}; \\addlegendentry{{K4 compresión}}",
               f"\\addplot[thick,union] coordinates {{{curva('C_t_K3')}}}; \\addlegendentry{{K3 tracción}}",
               f"\\addplot[only marks,mark=square*,mark size=1.8pt,nueva] coordinates {{{pts(lambda b: b[7] < 0)}}}; \\addlegendentry{{grupos, compresión}}",
               f"\\addplot[only marks,mark=*,mark size=1.8pt,union] coordinates {{{pts(lambda b: b[7] > 0)}}}; \\addlegendentry{{grupos, tracción}}",
               f"\\addplot[only marks,mark=triangle*,mark size=2.6pt,bad] coordinates {{({HEB['rueda']['best'][8]:.3f},{abs(HEB['rueda']['best'][7]):.1f})}}; \\addlegendentry{{riel bajo la rueda}}"]
e = HEB['rueda']['best']; ek = e[8]; es = e[7]; esd = abs(es) / e[9]
P.update(e_barra=e[0], e_x=fm(e[2], 0), e_s=fm(es, 1), e_k=fm(ek, 3), e_sd=fm(esd, 1), e_U=pct(e[9]), e_cp=fm(e[5], 1),
         N1=f"{N_ent(1):.2e}".replace('e+0', '\\times10^{').replace('.', '{,}') + '}', Nt1=f"{N_tot(1):.2e}".replace('e+0', '\\times10^{').replace('.', '{,}') + '}',
         hlim=fm(h_lim, 1), tloc=fm(t_loc, 0), errmax=fm(d['errmax'], 2), U8=fm(U8heb, 2), Urueda=pct(Urueda), Urala=pct(Urala), Utope=pct(Utope),
         Hmax=fm(Hmax, 1), URZ=fm(URZ, 2), npts=f"{d['n_puntos']:,}".replace(',', '\\,'), ndist=f"{d['n_distintos']:,}".replace(',', '\\,'),
         errheb=fm(d['err_MPa']['1_Larguero HEB120'], 1), errpratt=fm(max(d['err_MPa'].values()), 1),
         kmon=fm(MV['k_montante'], 0), rmsmon=fm(MV['rms_montante'], 1), valerr=fm(max(v['err_MPa'] for v in VAL), 0),
         valsob=fm(100 * max(v['pico_pred'] / v['pico_risa'] - 1 for v in VAL), 0), UMRf=fm(UMR, 2), UMTf=fm(UMT, 2), UMAf=pct(UMA),
         altM=fm(ALT[2][1][0], 2), altC=fm(ALT[3][1][0], 2), alt3r=fm(ALT[4][1][0], 2), alt3t=fm(ALT[4][1][1], 2), Xmax=fm(Xmax, 2), URZ0=pct(URZ0),
         recorrido=', '.join(f"{L}: de {fm(a, 0)} a {fm(b, 0)}~mm" for L, (a, b) in sorted(MV['recorrido'].items())))

body = r"""
% =====================================================================
\section{Método}
% =====================================================================
\subsection{Qué pide la norma (ISO 5049-1:1994, cláusula 7, leída el 9/12)}
\begin{enumerate}[leftmargin=1.4em,itemsep=1pt]
\item §7.1: la fatiga se verifica con las fuerzas del caso I (cargas principales) cuando cambian más de $2\times10^4$ veces en la vida. Las LC 8–17 de RISA llevan $\nu_I=1{,}5$: se dividen por 1,5.
\item §7.2.1: clase por cantidad de ciclos que ve cada elemento: A de $2\times10^4$ a $2\times10^5$; B de $2\times10^5$ a $6\times10^5$; C más de $6\times10^5$.
\item §7.2.2: $\kappa=\sigma_{min}/\sigma_{max}$, con $\sigma_{max}$ la de mayor valor absoluto, con su signo.
\item §7.2.3: ``se supone que la tensión máxima $\sigma_{max}$ se alcanza casi siempre en los ciclos en los que se basa la vida del aparato''.
\item Condición: $|\sigma_{max}|\le\sigma_D(\kappa)$ de la tabla 21 (clase C) para el caso constructivo de la tabla 18 (definición de $\sigma_D$, §7.2). §7.3 enumera las tablas y excluye los bulones de alta resistencia pretensados.
\end{enumerate}

\subsection{Clase de ciclos (I-1)}\label{sec:clase}
La norma clasifica \emph{elementos} por la cantidad de ciclos que ven en la vida (§7.2.1) y supone la tensión máxima en casi todos ellos (§7.2.3). No tiene una regla para repartir un mismo elemento en dos familias de ciclos con clases distintas. Cada barra del puente ve la barrida del carro y la entrada a la pila: su cantidad total de ciclos supera $6\times10^5$ (sección~\ref{sec:ciclos}), así que es de \textbf{clase C}, con el $\kappa$ del ciclo completo. El criterio B/C de la Rev.~7 (barrida en B y entrada a la pila en C) no tiene respaldo en el texto y no se usa.

\subsection{Cantidad de ciclos}\label{sec:ciclos}
Con los datos del programa de vaciado (tabla de datos) y una altura de frente $h$:
\begin{gather*}
N_{ent}=\frac{130\cdot\VAR{tloc}\ \mathrm{t}}{0{,}725\cdot0{,}45\cdot1{,}5\cdot h}\ ,\qquad N=N_{ent}\left(1+\tfrac{1}{25}\right)\\
h=1\,\mathrm{m}:\ N_{ent}=\VAR{N1},\ N=\VAR{Nt1}\qquad N>6\times10^5\iff h<\resultado{\VAR{hlim}\ \mathrm{m}}
\end{gather*}
Con clase C el resultado no depende del frente de 1~m de las revisiones anteriores: cualquier frente menor que \VAR{hlim}~m da más de $6\times10^5$ ciclos. Los datos del programa (130 locaciones, \VAR{tloc}~t por locación, carril, avance y 25 carriles) son el supuesto S-026, a verificar; el margen sobre el frente de 1~m es de unas 22 veces.

\subsection{Esfuerzos en todos los puntos de cada barra}\label{sec:recon}
RISA informa 5 estaciones por barra física. En el riel HEB, el cordón, las diagonales y las transversales hay nudos intermedios entre estaciones (rueda del carro, montantes, cruces): ahí cambia la pendiente del momento y el máximo no siempre cae en una estación. Los esfuerzos se reconstruyen por equilibrio en cualquier abscisa $x$:
\[
\mathbf S(x)=\mathbf E_I-\sum_{x_k<x}\mathbf q_k-\mathbf w\,x,\qquad \mathbf M(x)=\mathbf M_I-x\,\mathbf e_x\times\mathbf F_I-\sum_{x_k<x}\left[\mathbf m_k+(x_k-x)\,\mathbf e_x\times\mathbf q_k\right]+\tfrac{x}{2}\,\mathbf e_x\times\mathbf w\,x
\]
con $\mathbf E_I$ las fuerzas de extremo de RISA, $\mathbf q_k,\mathbf m_k$ las que le transmiten las barras conectadas en el nudo $k$ (de sus fuerzas de extremo, en ejes locales) y $\mathbf w$ la carga repartida (peso propio), ajustada con las estaciones. \textbf{Control:} contra las 5 estaciones de RISA en las 14 corridas y las 10 combinaciones, el error máximo es \VAR{errmax}~(kN o kN·m); en tensión, \VAR{errheb}~MPa en el riel HEB y \VAR{errpratt}~MPa como máximo (diagonales Pratt). En el nudo que cae en una estación RISA mezcla los lados por componente: se elige el lado componente por componente. En los nudos se evalúan los dos lados.

\subsection{Tensión y ciclo}
En cada punto, en las cuatro esquinas: $\sigma=\frac{1}{1{,}5}\left(-\frac{N}{A}\pm\frac{M_y}{S_y}\pm\frac{M_z}{S_z}\right)$ (tracción $+$; $N$ de RISA, compresión $+$). Para cada contrapeso, con las 7 posiciones y las 10 combinaciones del caso I (70 valores): $\sigma_{max}$, $\kappa$ y $U=|\sigma_{max}|/\sigma_{D,C}(\kappa)$. Puntos distintos verificados: \VAR{ndist} (\VAR{npts} combinaciones de punto, lado del nudo, contrapeso y esquina).

\subsection{Casos constructivos (tabla 18)}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item Extremos de tubos soldados con filete: 348 (K3, calidad especial).
\item Riel HEB y cordón continuos, en nudos con barras soldadas: 347 (K3).
\item Riel HEB bajo los topes del riel del carro (cuadrado $\tfrac58$", filete por afuera y en las puntas): 344 (K3), I-4. Los topes no están en el STEP: se toma la envolvente a lo largo de todo el riel, cada 25~mm.
\item Riel HEB en los extremos de las chapas de cierre R-ALA (¼", extremos rectos): 441 (K4), I-5.
\item Riel HEB en los rigidizadores R-AL fuera de nudo: 333 (K3).
\end{itemize}

\subsection{Curvas admisibles}
Lectura digital de las tablas 20 y 21 de la Rev.~8 (sin cambios; S-025). En la zona que gobierna (compresión, $\kappa\approx0{,}2$) difiere de la Rev.~7 de soldaduras en menos de 1~MPa ($\kappa=0{,}219$: 108,9 contra 108,5~MPa). En tracción K3 con $\kappa$ de 0,6 a 0,75 las dos lecturas difieren hasta 7~MPa (no gobierna). Los valores de la tabla 21 no se pudieron cotejar con el texto: el .md solo trae el gráfico.
\begin{table}[H]\centering\scriptsize\caption{$\sigma_D$ [MPa], clase C, Fe 360. Entre puntos se interpola linealmente; en $\kappa=1$, 160\,MPa.}\label{tab:curvas}
\begin{tabular}{@{}lrrrrrrrrr@{}}\toprule
Curva & $-1$ & $-0{,}75$ & $-0{,}5$ & $-0{,}25$ & 0 & 0,25 & 0,5 & 0,75 & 0,9\\\midrule
%% BEGIN:TABLA_CURVAS
%% END:TABLA_CURVAS
\bottomrule\end{tabular}\end{table}

% =====================================================================
\section{Detalles soldados sobre el riel HEB (STEP del 7/12)}\label{sec:step}
% =====================================================================
Medidos en el STEP \texttt{10.03 - Scrapper} (sólidos a $\le2$~mm del riel, regla de taller). Las posiciones se dan desde el nudo vecino: en el STEP la junta central es 112~mm más ancha que en RISA, y todo el resto queda corrido 56~mm hacia afuera.
\begin{table}[H]\centering\footnotesize\caption{Piezas soldadas al riel HEB 120, por medio puente (igual en los cuatro rieles).}
\begin{tabular}{@{}p{3.3cm}p{2.6cm}rp{7.2cm}@{}}\toprule
Pieza & Medidas [mm] & Cant. & Posición (desde el nudo vecino)\\\midrule
Chapa de cierre R-ALA L500 & 6,35 × 94 × 500 & 4 & centrada en los nudos de 2,05 / 4,10 / 6,15 / 8,20~m\\
Chapa de cierre R-ALA L300 & 6,35 × 94 × 300 & 2 & de $-50$ a $+250$ desde la columna de la junta; de $-250$ a $+50$ desde el pórtico extremo\\
Chapa de cierre R-ALA L100 & 6,35 × 94 × 100 & 1 & de $+350$ a $+450$ desde el pórtico extremo (voladizo)\\
Rigidizador R-AL & 6,35 × 55 × 94 & 7 & en los nudos; además a $+200$ de la junta y a $+400$ del pórtico extremo\\
Cartelas bajo el ala (G) & 6,35 × 145 × 186 & 8 + 2 & a los dos lados de cada columna (hilo de nudos)\\
Topes del riel del carro & cuadrado $\tfrac58$" × 200 & 84 & \textbf{no modelados}: pares cada 500~mm (planos del riel del carro Rev.~3)\\
\bottomrule\end{tabular}\end{table}

\begin{figure}[H]\centering
\begin{tikzpicture}[x=0.0011cm,y=0.06cm,font=\scriptsize]
% riel HEB (alzado), de la junta (x=0) a la punta (10 713, RISA)
\fill[acero!25,draw=black] (0,0) rectangle (10713,12);
\foreach \n in {2113,4163,6213,8263,10313}{\draw[eje] (\n,-8)--(\n,22);}
\draw[eje] (63,-8)--(63,22);
% chapas de cierre R-ALA
\foreach \a/\b in {1863/2363,3913/4413,5963/6463,8013/8513,13/313,10063/10363,10663/10713}{\fill[nueva!70,draw=black] (\a,3) rectangle (\b,9);}
% rigidizadores fuera de nudo
\foreach \n in {263,10710}{\draw[union,line width=1.2pt] (\n,0)--(\n,12);}
% montantes a mitad de vano
\foreach \n in {1088,3138,5188,7238,9288}{\draw[acero,line width=1pt] (\n,0)--(\n,-6);}
% rueda que gobierna
\draw[carga] (2563,26)--(2563,13); \node[above right] at (2563,26) {rueda (posición RICD)};
\sgcota[above]{63,22}{2113,22}{0.5}{2050}
\draw[dim] (2113,-14)--(2563,-14) node[midway,below]{450};
\draw[dim] (1863,-24)--(2113,-24) node[midway,below]{250};
\node[anchor=west] at (10850,6) {punta};
\node[anchor=east] at (-80,6) {junta};
\node[nueva,anchor=north] at (5000,-30) {naranja: chapas de cierre R-ALA (441, K4) \quad violeta: rigidizadores R-AL \quad gris abajo: montantes};
\end{tikzpicture}
\caption{Riel HEB 120, medio puente en alzado (esquema; escala horizontal distinta de la vertical). Cotas en mm desde el nudo vecino, en coordenadas de RISA. Ejes: nudos con columna.}
\end{figure}

% =====================================================================
\section{Ejemplo: riel HEB bajo la rueda del carro}
% =====================================================================
Barra \VAR{e_barra}, a \VAR{e_x}~mm del extremo I (nudo de la rueda de la posición RUEDA IZQ -- CENTRO DERECHO, a 450~mm del nudo de 2,11~m), contrapeso \VAR{e_cp}\,kN. Esa sección no es estación de RISA: la Rev.~8 tomaba la estación vecina, a 62,5~mm, con $-102{,}1\MPa$.
\begin{gather*}
\sigma_{max}=\VAR{e_s}\MPa\ (\text{compresión}),\qquad \kappa=\VAR{e_k},\qquad \sigma_{D,C}(\kappa;\ \mathrm{K3})=\VAR{e_sd}\MPa\\
U=\frac{|\sigma_{max}|}{\sigma_D}=\frac{|\VAR{e_s}|}{\VAR{e_sd}}=\resultado{\VAR{e_U}}\quad\text{\cumple}
\end{gather*}
La rueda apoya sobre la barra de rodadura de 2¼", que reparte la carga sobre el riel: tomarla puntual en el nudo es del lado seguro.

% =====================================================================
\section{Resultados (modelo RISA, sin rozamiento)}
% =====================================================================
\begin{table}[H]\centering\scriptsize\caption{Máximo por grupo, clase C. $n$: puntos distintos verificados; tensiones en MPa sin $\nu$; CP: contrapeso [kN]. $U$ con el caso de la tabla 18 que corresponde a cada punto (K3, salvo R-ALA en K4). Columna K4: referencia con filete común. Última columna: Rev.~8.}
\resizebox{\linewidth}{!}{\begin{tabular}{@{}lrlrrrrrrr@{}}\toprule
Grupo & $n$ & Barra y $x$ [mm] & CP & $\sigma_{max}$ & $\kappa$ & $U$ & $U$ K4 & $n_{K4>1}$ & Rev.~8\\\midrule
%% BEGIN:TABLA_PU
%% END:TABLA_PU
\bottomrule\end{tabular}}\end{table}
\begin{table}[H]\centering\small\caption{Riel HEB 120 por tipo de punto.}\label{tab:heb}
\begin{tabular}{@{}llllrr@{}}\toprule
Punto & Caso & Barra y $x$ [mm] & $\sigma_{max}$ & $\kappa$ & $U$\\\midrule
%% BEGIN:TABLA_HEB
%% END:TABLA_HEB
\bottomrule\end{tabular}\end{table}

\begin{figure}[H]\centering
\begin{tikzpicture}\begin{axis}[width=12cm,height=6.5cm,xmin=-1,xmax=1,ymin=0,ymax=170,xlabel={$\kappa=\sigma_{min}/\sigma_{max}$},ylabel={$|\sigma|$ [MPa]},grid=both,grid style={gray!20},
  legend style={font=\scriptsize,at={(0.02,0.98)},anchor=north west},tick label style={font=\small}]
%% BEGIN:PLOT_B
%% END:PLOT_B
\end{axis}\end{tikzpicture}
\caption{Curvas de la clase C (tabla 21) con el punto que gobierna cada grupo. El riel en el extremo de la R-ALA se compara con la curva K4.}\end{figure}

\textbf{Lectura.} El riel HEB queda al límite en dos puntos: el extremo de la chapa de cierre R-ALA L300 junto a la junta (\VAR{Urala}, K4, la chapa ya está fabricada con extremo recto) y bajo la rueda del carro (\VAR{Urueda}, K3). La diferencia con la Rev.~8 (\VAR{U8}) es la sección bajo la rueda, que las 5 estaciones de RISA no muestran. El bloque de máximos de RISA (máximo y mínimo por barra con su abscisa) sí la trae: $M_z=-11{,}476$~kN·m en $x=1601{,}6$ (M431, LC~10), contra $-11{,}24$ reconstruido; con ese valor $U=0{,}995$. Con un error de lectura de la curva de $-2\MPa$ (S-025) el extremo de la R-ALA pasaría 1: el resultado depende de esa lectura.

% =====================================================================
\section{Riel HEB: la rueda como carga móvil (I-6, D-44)}\label{sec:movil}
La rueda del carro recorre el riel en cada barrida (\VAR{recorrido}). Las 14 corridas la tienen solo en 7 posiciones, y ninguna la pone sobre un extremo de chapa de cierre R-ALA ni sobre los tramos junto a la junta central, donde el axil del riel es máximo. Por decisión del responsable (D-44) la envolvente se arma superponiendo la flexión local de la rueda:
\[
\mathbf S(X;\Delta)=\mathbf S_{RISA}(X)-\mathbf S_{loc}\big(X;\ X_r\big)+\mathbf S_{loc}\big(X;\ X_r+\Delta\big)
\]
con $X_r$ la posición de las ruedas en la corrida y $\Delta$ el corrimiento (cada 10~mm; las dos ruedas de un riel se corren juntas). $\mathbf S_{loc}$ sale de una viga continua a lo largo del riel (Euler--Bernoulli, HEB~120 de catálogo):
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item Vertical ($M_z$): apoyos rígidos en los nudos de columna y en los extremos; apoyo elástico $k$ en los montantes 50×50 (apoyan a mitad de la diagonal Pratt). $k=\VAR{kmon}$~N/mm se ajustó para que la reacción del montante del modelo iguale su axil en RISA (error RMS \VAR{rmsmon}~kN en las 14 corridas).
\item Lateral ($M_y$): apoyos en los nudos de columna y extremos (transversales y cruces).
\item El signo de la superposición se controla con el quiebre del momento bajo la rueda: con el signo correcto desaparece.
\item El estado global de cada corrida se combina con las ruedas corridas solo hasta mitad de camino a la posición RISA vecina: así el estado global y la rueda son coherentes y $\sigma_{min}$, $\sigma_{max}$ y $\kappa$ salen de estados reales. Con cualquier posición del recorrido (primera versión de esta revisión) $\kappa$ salía de estados mezclados que no existen y daba $U=1{,}93$; corregido el 9/12.
\end{itemize}
\textbf{Validación contra RISA.} Se llevan las ruedas de una corrida a la posición que tienen en otra y se compara el $M_z$ predicho con el de RISA (tabla~\ref{tab:val}). El pico predicho es igual o mayor que el de RISA (hasta \VAR{valsob}~\% mayor) y el error máximo es \VAR{valerr}~MPa: el método es conservador.
\begin{table}[H]\centering\small\caption{Validación de la superposición (riel $z=+750$, LC 8--17). Momentos en kN·m con $\nu$; error en MPa sin $\nu$.}\label{tab:val}
\begin{tabular}{@{}llrrrr@{}}\toprule
De la corrida & A la corrida & $\Delta$ [mm] & Pico predicho & Pico RISA & Error máx.\\\midrule
%% BEGIN:TABLA_VAL
%% END:TABLA_VAL
\bottomrule\end{tabular}\end{table}
\textbf{Esquinas.} Los topes están sobre el ala superior: se toman solo las esquinas del ala superior. Las chapas R-ALA cierran las puntas de las dos alas (lado interior) y los rigidizadores R-AL van a las dos alas: se toman las cuatro esquinas.
\begin{table}[H]\centering\small\caption{Riel HEB con la rueda móvil, clase C. $\sigma_{max}$ en MPa sin $\nu$.}\label{tab:movil}
\begin{tabular}{@{}llrrrrl@{}}\toprule
Detalle & Caso & Riel $z$, $X$ [mm] & $\sigma_{max}$ & $\kappa$ & $U$ & Estado\\\midrule
%% BEGIN:TABLA_MOVIL
%% END:TABLA_MOVIL
\bottomrule\end{tabular}\end{table}
\begin{figure}[H]\centering
\begin{tikzpicture}\begin{axis}[width=15cm,height=6cm,xmin=-10800,xmax=10800,ymin=0,ymax=2.1,xlabel={$X$ a lo largo del puente [mm]},ylabel={$U$},grid=both,grid style={gray!20},
  legend style={font=\scriptsize,at={(0.5,0.98)},anchor=north,legend columns=3},tick label style={font=\small},scaled x ticks=false,xticklabel style={/pgf/number format/1000 sep=\,}]
%% BEGIN:PLOT_MOVIL
%% END:PLOT_MOVIL
\addplot[thick,bad,dashed,domain=-10800:10800] {1}; \addlegendentry{$U=1$}
\end{axis}\end{tikzpicture}
\caption{Uso a fatiga a lo largo del riel con la rueda móvil: topes (ala superior, K3) y extremos de R-ALA (K4). La junta central está en $X=0$.}\end{figure}
\textbf{Lectura.} El riel cargado ($z=+750$) no verifica: los extremos de R-ALA llegan a \VAR{UMRf} y los topes soldados sobre el ala superior a \VAR{UMTf}, los dos junto a la junta central, donde se suman el axil del riel y la flexión local de la rueda (tramos de 1\,025~mm entre columna y montante). Los rigidizadores R-AL verifican (\VAR{UMAf}). Esto reemplaza los valores ``bajo la rueda'' y ``envolvente de topes'' de la tabla~\ref{tab:heb}, que solo veían las 7 posiciones. \textbf{Hay que cambiar los detalles del riel} (sección~\ref{sec:alt}).

\subsection{Alternativas para el riel (decisión del responsable del 9/12: topes sin soldar y montantes)}\label{sec:alt}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{Topes sin cordón sobre el ala} (engrapados por debajo del ala, sin agujeros): el ala es metal base sin perforar, tabla~18 W01, caso W0. Con $\kappa\ge-0{,}3$, en tracción y en compresión, la curva W0 de la tabla~21 (clase C) está en el tope del Fe~360, $\sigma_D=160\MPa$ (lectura gráfica: llega a 160 cerca de $\kappa=-0{,}4$; S-025). Los puntos con $\kappa<-0{,}3$ se comparan con K3, del lado seguro. Abulonados (W12, caso W1) dan lo mismo en esa zona, pero el taller no agujerea macizos.
\item \textbf{Montantes intermedios} a mitad de cada tramo columna--montante (20 por riel): el modelo local suma apoyos elásticos con el mismo $k$ (SUPUESTO S-042). La flexión que ya trae RISA se saca con el modelo de hoy y se vuelve a poner con el nuevo.
\item \textbf{Extremo de la R-ALA chaflanado y con el fin de cordón amolado}: pasa del caso 441 (K4, partes que terminan en ángulo recto) al 341 (K3, ``these parts finish by chamfers; the ends of the seams are ground''), tabla~18. Calidad especial con solo inspección visual: S-043.
\end{itemize}
\begin{table}[H]\centering\small\caption{Riel HEB con la rueda móvil, riel cargado, clase C: uso máximo por alternativa.}\label{tab:alt}
\begin{tabular}{@{}lrrr@{}}\toprule
Alternativa & Extremo R-ALA & Topes (ala superior) & R-AL\\\midrule
%% BEGIN:TABLA_ALT
%% END:TABLA_ALT
\bottomrule\end{tabular}\end{table}
\textbf{Lectura.} Ninguna medida sola alcanza. Los topes sin soldar resuelven los topes, pero no las R-ALA. Los montantes bajan las R-ALA a \VAR{altM} y el extremo 341, a \VAR{altC}. \textbf{Recomendación: las tres medidas juntas} (R-ALA \VAR{alt3r}, topes \VAR{alt3t}). Esquema 3D HOY / PROPUESTA en el artefacto ``Riel HEB del carro: fatiga y propuesta''. Falta verificar la diagonal Pratt con el montante nuevo y la grampa de los topes.

\section{Apoyo fijo de la cinta en el centro y rozamiento de los deslizantes (I-3, solo control)}\label{sec:roz}
% =====================================================================
En el modelo los 20 apoyos deslizantes tienen liberada la traslación longitudinal y el giro (confirmado en los resultados: $V_y=M_z=0$ en los postes): RISA no transmite rozamiento. Por decisión del responsable (9/12) los apoyos fijos pasan al centro: postes M646 y M648 ($x=-63$), con sus salientes M652 y M651; M306 y M308 (punta) pasan a deslizantes. RISA V19 los tiene en la punta, así que se corrige a mano: la fuerza longitudinal que RISA da en el fijo de la punta (caso I, ÷1,5; hasta \VAR{Xmax}~kN) se aplica en el nudo superior del fijo del centro de su línea y se reparte entre poste y saliente con un pórtico local empotrado en la base. En la punta queda la de RISA (del lado seguro). Como control se suma $\pm H$, el rozamiento de los otros 20 apoyos de la línea acumulado en el fijo: hasta $\pm\VAR{Hmax}$~kN sin $\nu$, con $H=\mu\sum(|F_v|+|F_t|)$ de los deslizantes, sin compensación entre mitades (cota alta; el criterio final lo decide el responsable en la memoria cinta--puente).

\begin{figure}[H]\centering
\begin{tikzpicture}[x=0.012cm,y=0.012cm,font=\scriptsize]
\fill[acero!30,draw=black] (-150,-80) rectangle (150,0);   % transversal (corte)
\fill[acero!55,draw=black] (-40,0) rectangle (40,292.7);   % poste
\draw[carga] (-260,300)--(-45,300) node[pos=0,left]{$\pm H$};
\draw[dim] (230,0)--(230,292.7) node[midway,right]{292,7};
\draw[dim] (-40,-120)--(40,-120) node[midway,below]{80};
\node at (0,-40) {transversal 80×80};
\node[rotate=90] at (0,150) {poste fijo 80×80×6,35};
\draw[momento] (60,20) arc[start angle=0,end angle=120,radius=60] node[above left]{$M=0{,}26\,H$ [kN·m]};
\end{tikzpicture}
\caption{Apoyo fijo de la cinta, vista lateral (esquema; cotas en mm desde la cara superior del transversal). La fuerza longitudinal del rozamiento flexiona el poste, que no tiene diagonal en ese plano.}
\end{figure}

\begin{table}[H]\centering\small\caption{Apoyo fijo del centro sin y con rozamiento, clase C, K3. ``Sin $H$'' ya incluye la fuerza longitudinal pasada desde la punta. $H$: máximo sin $\nu$ [kN]; tensiones en MPa.}
\begin{tabular}{@{}llrrrrr@{}}\toprule
Línea & Barra, extremo & $H$ & $U$ sin $H$ & $\sigma_{max}$ con $H$ & $\kappa$ & $U$ con $H$\\\midrule
%% BEGIN:TABLA_ROZ
%% END:TABLA_ROZ
\bottomrule\end{tabular}\end{table}
\textbf{Lectura.} Sin rozamiento el fijo del centro verifica (\VAR{URZ0}). Con la cota alta del rozamiento la base del poste da \VAR{URZ}. Por decisión del responsable (9/12) el rozamiento es carga adicional (ISO 5049-1 §3.2.5~a, $\mu=0{,}25$ para piezas con rozamiento de deslizamiento), entra en la estática con el caso II y no en la fatiga (§7.1 pide el caso I): esta tabla es solo un control rotulado.

\textbf{Límites de este control.} El pórtico local toma la base del poste empotrada, pero está a mitad del transversal 80×80 y puede girar por torsión: si gira libre, el saliente toma casi toda la fuerza. No incluye la cubrejunta. El rozamiento propio de cada deslizante da $U\le0{,}45$ (revisión independiente).

\textbf{Dónde rige.} La fatiga del apoyo fijo con rozamiento (base del poste, cubrejuntas y saliente) rige en la memoria de la unión cinta--puente, con la cubrejunta de 90~mm y el detalle 345. Esa memoria confirmó con los desplazamientos de V19 que los 20 deslizantes se mueven en el mismo sentido en cada barrida, así que la acumulación en el fijo es real. Los valores de esta tabla son solo un control: curva genérica K3, clase C, sin cubrejunta.

% =====================================================================
\section{Unificación con la fatiga Rev.~3 de la otra sesión}
% =====================================================================
La Rev.~3 (proyecto clásico, 8/12) daba 0,89 en el riel HEB y la Rev.~8, 0,93. El archivo de la Rev.~3 no está en el repo y no se pudo leer en esta sesión. Se reprodujo la Rev.~8 exacta con los datos del repo y se probaron las variantes que podrían explicar la diferencia: solo extremos de barra (0,79), envolvente de los dos contrapesos juntos (0,94) y secciones de RISA sin radios (0,96). Ninguna da 0,89. Las curvas de la Rev.~7 y la Rev.~8 coinciden en la zona que gobierna. \textbf{Causa: no determinada (\conf).} Las dos quedan reemplazadas por esta revisión: el máximo del riel cae en secciones que ninguna de las dos miraba.
"""
B['TABLA_RESUMEN'] = [fila('Riel HEB, rueda móvil: extremos de R-ALA (441, K4)', fm(UMR, 2), estado(UMR)),
                      fila('Riel HEB, rueda móvil: topes sobre el ala superior (344, K3)', f"{fm(UMT, 2)} (riel cargado); {fm(UMT2, 2)} (el otro)", estado(UMT)),
                      fila('Riel HEB, rueda móvil: rigidizadores R-AL (333, K3)', pct(UMA), estado(UMA)),
                      fila('Barras del puente, clase C, 7 posiciones de RISA', f"máximo {pct(U9)}: riel HEB en el extremo de R-ALA (K4)", estado(U9)),
                      fila('Riel HEB bajo la rueda del carro', pct(Urueda), estado(Urueda)),
                      fila('Riel HEB, envolvente de topes (344, K3)', pct(Utope), estado(Utope)),
                      fila('Apoyo fijo con rozamiento (control; rige la memoria cinta--puente)', fm(URZ, 2), estado(URZ))]
B['PENDIENTES'] = ['\\item \\textbf{Bloquea la emisión:} que el responsable adopte la propuesta del riel (sección~\\ref{sec:alt}); después, verificar la diagonal Pratt con el montante nuevo y la grampa de los topes.',
                   '\\item Decidir I-1 (clase C) e I-4 (topes 344).',
                   '\\item Extremo de R-ALA L300 junto a la junta: cae dentro del empalme abulonado de la unión central (bulones M20 en el alma a 15–175~mm del extremo del riel); RISA modela el riel continuo. Se verifica con la unión central (hilo de nudos).',
                   '\\item Punta del riel: en el STEP el HEB mide 10\\,900~mm (voladizo 531~mm) y en RISA 10\\,713~mm (400~mm); el extremo de la R-ALA L100 cae fuera del riel de RISA.',
                   '\\item Rozamiento en el fijo del centro: criterio de suma ($H$ sin compensar mitades, cota alta) a decidir por el responsable en la memoria cinta--puente; acá queda como control.',
                   '\\item Cortes a fatiga (tablas 22–24) por $V$ y $T$: no se verificaron.',
                   '\\item Causa de la diferencia con la Rev.~3: hace falta su archivo. Las variantes probadas (0,79, 0,94 y 0,96) no tienen script en el repo.',
                   '\\item Revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{prep\\_v19.py}: caché de las 14 corridas (estaciones, nudos, barras y fuerzas de extremo).',
                '\\item \\texttt{recon.py}: esfuerzos en cualquier punto de una barra física, por equilibrio, validados contra las estaciones.',
                '\\item \\texttt{fat9\\_datos.py}: tensiones, ciclos y $U$ en todos los puntos; detalles del riel del STEP.',
                '\\item \\texttt{roz.py}: rozamiento en el apoyo fijo de la cinta (control).',
                '\\item \\texttt{movil.py}: envolvente de la rueda móvil en el riel HEB (superposición de la flexión local); \\texttt{movil\\_val.py}: su validación contra RISA.',
                '\\item \\texttt{calc.py}: esta memoria. Curvas: \\texttt{curvas\\_iso5049\\_t20\\_t21.json} (de la Rev.~8).']
B['CHECKLIST'] = [fila('Datos de entrada cotejados con su fuente', 'Hecho (RISA V19 con SHA-256, STEP del 7/12)'), fila('Cláusulas leídas y aplicadas', 'Hecho (§7, tabla 18, leídos el 9/12)'),
                  fila('Unidades controladas', 'Hecho'), fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Parcial: tensión bajo la rueda contra el bloque de máximos de RISA (108,1 contra 107,0~MPa)'),
                  fila('Revisión independiente', 'Hecha (9/12) sobre la versión sin carga móvil; la envolvente móvil (D-44) queda sin revisión independiente'), fila('Registro de supuestos', 'Hecho')]
SUP = [dict(id='S-026', dato='Programa de vaciado', valor='130 locaciones, carril 0,725~m, avance 0,45~m, 1,5~t/m³, 25 carriles', fuente='Rev.~7 §3.3; registro', impacto='Clase C para frente < 22~m', estado='a verificar'),
       dict(id='S-025', dato='Curvas $\\sigma_D$ leídas en forma digital', valor='±2 MPa', fuente='ISO 5049-1 tablas 20 y 21', impacto='Todas las U; R-ALA al límite', estado='a verificar'),
       dict(id='S-034', dato='Topes del riel del carro no modelados en el STEP', valor='envolvente a lo largo de todo el riel, cada 25 mm', fuente='STEP 7/12; registro (pares cada 500 mm)', impacto='Riel HEB', estado='a verificar'),
       dict(id='S-035', dato='Rozamiento de los apoyos deslizantes', valor='$\\mu=0{,}25$ (ISO 5049-1 §3.2.5~a), caso II; en fatiga solo control', fuente='Decisión del responsable, 9/12', impacto='Control del apoyo fijo', estado='cerrado')]
build(str(rutas.AQUI), 'memoria-fatiga-barras-rev9', P, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP,
      extra_preamble='\\usepackage{shigley-tikz}')
