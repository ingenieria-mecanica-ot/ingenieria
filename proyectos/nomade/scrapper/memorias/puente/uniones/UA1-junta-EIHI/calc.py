"""UA-1 · Junta del larguero inferior: arma la memoria (formato C) con los resultados de nucleo.py y la compila.
Uso: python3 calc.py   ->  salida/memoria-UA1-junta-EIHI.pdf (y .tex); resultados.json con todos los números."""
import json, math, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import nucleo as K                      # noqa: E402
import base as B, risa, verif as V      # noqa: E402
import dibujos as G_                     # noqa: E402
from doc import Doc, fm, pc, al, paso, chequeo, tabla, estado   # noqa: E402

NOMPOS = {'IZQUIERDA': 'Izquierda', 'IZQUIERDA-CENTRO': 'Izquierda--centro', 'RUEDA DER - CENTRO IZQUIERDO': 'Rueda der.--centro izq.',
          'CENTRADO': 'Centrado', 'RUEDA IZQ - CENTRO DERECHO': 'Rueda izq.--centro der.', 'DERECHA-CENTRO': 'Derecha--centro', 'DERECHA': 'Derecha'}



def comb(r):
    return f"{NOMPOS[r['pos']]}, LC\\,{r['lc']} (caso {r['caso']}), $z={'+' if r['ins'] == 'z+750' else '-'}750$"


def kN(x, d=1):
    return fm(x / 1e3, d)


# ===================================================================== cálculo
C = K.corridas(risa.VIG)
R = K.estatica(C)
Pmin = min(-d['E'][(lc, b, 'J')][0] for d in C.values() for lc in d['LC'] if B.caso(lc) for b in K.BARRA.values())

# geometría (todas medidas en el STEP, geom.json)
tE, tH, b, dh = K.T_EI, K.T_HI, K.B_PL, K.D_H
col0, col1 = K.COLS
e_EI = K.U_EI[1] - col1           # columna al extremo de EI
e_HI = col0 - K.U_HI[0]           # columna al extremo de HI
e_canto = b / 2 - max(K.ROWS)
s_col = col1 - col0
s_fil = K.ROWS[1] - K.ROWS[0]
s_fil2 = K.ROWS[2] - K.ROWS[1]

# juego EI–HI: pérdida de precarga al cerrarlo (HI como voladizo desde la boca del larguero H hasta el centroide)
L_vol = K.U_BH - K.UC
I_HI = b * tH ** 3 / 12
F_gap = 3 * K.E * I_HI * K.JUEGO[0] / L_vol ** 3

# ===================================================================== documento
d = Doc('Junta del larguero inferior (UA-1)', 'Puente recuperador Scrapper (Nómade) --- unión central',
        'Junta del larguero inferior UA-1', rev='3', fecha='22 de diciembre de 2026')
d.contenido = 'union, pieza, fatiga'
d.pre = d.pre.replace(r'\usepackage{needspace}', r'\usepackage{needspace}' + '\n' + r'\usepackage{shigley-tikz}')

# --------------------------------------------------------------------- filas del resumen
EST = [  # (clave, título, unidad de demanda, ref)
    ('B_corte', 'Bulón a corte (por plano)', 'kN', 'J3.7'),
    ('B_trac', 'Bulón a tracción', 'kN', 'J3.7'),
    ('B_int', 'Bulón: tracción con corte', 'kN', 'J3.8'),
    ('B_desl', 'Deslizamiento (por plano)', 'kN', 'J3.9, J3.10'),
    ('AP_EI', 'Aplastamiento y desgarro en EI', 'kN', 'J3.11a'),
    ('AP_HI', 'Aplastamiento y desgarro en una HI', 'kN', 'J3.11a'),
    ('BS_EI', 'Bloque de corte de EI', 'kN', 'J4.3'),
    ('BS_HI', 'Bloque de corte del par de HI', 'kN', 'J4.3'),
    ('EI_bruta', 'EI sola, sección bruta: tracción y flexión', '—', 'J4.1, H2'),
    ('EI_neta', 'EI, sección neta: tracción y flexión', '—', 'J4.1, H2'),
    ('HI_neta', 'Par de HI, sección neta: tracción y flexión', '—', 'J4.1, H2'),
    ('HI_sola', 'Par de HI solas (tramo libre): tracción y flexión', '—', 'J4.1, H2'),
    ('corte', 'Chapas a corte', 'kN', 'J4.2'),
    ('cordon', 'Larguero 120×120 en las ranuras: rotura neta', 'kN', 'D2, t. D3.1'),
    ('W_EI', 'Filetes EI–larguero E', 'N/mm', 'J2.4'),
    ('W_HI', 'Filetes HI–larguero H', 'N/mm', 'J2.4'),
]


def demcap(k, r):
    if k in ('EI_bruta', 'EI_neta', 'HI_neta', 'HI_sola'):
        return '—', '1.00'
    if k in ('W_EI', 'W_HI'):
        return fm(r['q'], 0) + '\\,N/mm', fm(r['phiRn'], 0) + '\\,N/mm'
    return kN(r['dem']) + '\\,kN', kN(r['cap']) + '\\,kN'


gob = max((k for k, *_ in EST), key=lambda k: R[k]['dcr'])
filas = []
for k, tit, _, ref in EST:
    r = R[k]; dm, cp = demcap(k, r)
    t = f"\\textbf{{{tit}}}" if k == gob else tit
    u = f"\\textbf{{{fm(r['dcr'], 2)}}}" if k == gob else fm(r['dcr'], 2)
    filas.append(f"{t} & {ref} & {comb(r)} & {dm} & {cp} & {u} & {estado(r['dcr'])}")
rp_ = max((R['W_EI'], R['W_HI']), key=lambda x: x['dcr_pared'])
filas.append(f"Pared del larguero junto a los filetes & J4.2 & {comb(rp_)} & {fm(rp_['q'], 0)}\\,N/mm & {fm(rp_['cap_pared'], 0)}\\,N/mm & {fm(rp_['dcr_pared'], 2)} & {estado(rp_['dcr_pared'])}")

# portada
port = [(f"Estática (AISC 360-22): {tit}", R[k]['dcr'], k == gob) for k, tit, _, _ in EST if R[k]['dcr'] >= 0.3]
d.portada(port, 'AISC 360-22 (rige); ISO 5049-1:1994 (cargas y control)',
          'RISA-3D V28, siete posiciones del carro, contrapeso 35~kN',
          'STEP del 24 dic 2026 (\\texttt{cad/10.03 - Scrapper.STEP})', 'puente/uniones/UA1-junta-EIHI/calc.py',
          'S-UA1-01 (filetes en las ranuras), S-UA1-02 (superficies de contacto), S-B01 (factor de par del lote), '
          'S-U08 (análisis directo de RISA); interpretaciones I-UA1-03 a I-UA1-08 a aprobar.')

# --------------------------------------------------------------------- 1. objeto
d.add(r"""\section{Objeto, alcance y revisiones}
Se verifica la junta del larguero inferior en la unión central del puente recuperador (UA-1): la lengüeta EI de ½″ de una mitad entra entre las dos chapas HI de ¼″ (horquilla) de la otra mitad y se une con 8 bulones M20 10.9 pretensados. Hay dos juntas iguales, una por reticulado ($z=\pm750$ en el modelo estructural).
\begin{itemize}[nosep,leftmargin=1.3em]
\item \textbf{Piezas:} EI, dos HI, 8 bulones M20 10.9 con tuerca y dos arandelas templadas, y los filetes de cada chapa en las ranuras de su larguero 120$\times$120$\times$6.35.
\item \textbf{Modos de falla:} bulón (corte, tracción, interacción), deslizamiento, aplastamiento y desgarro en cada chapa, bloque de corte, chapas (tracción, flexión y corte en cada sección crítica), filetes, pared del larguero y rotura del larguero en las ranuras junto al filete, y reglas geométricas.
\item \textbf{Fuera del alcance:} los largueros como barras (memorias de barras), los nudos soldados junto a la unión central, las llaves de las columnas (memorias propias).
\end{itemize}
""")
d.add(tabla('Rev. & Fecha & Alcance de la emisión', ['1 & 22 dic 2026 & Emisión con las corridas V23 del modelo estructural.', '2 & 22 dic 2026 & Emisión con el área neta de AISC 360-22 B4.3b (agujero + 2~mm).', '3 & 22 dic 2026 & Emisión con la rotura de la sección neta del larguero en las ranuras.'],
            '@{}llp{11cm}@{}', 'Revisiones.'))

# --------------------------------------------------------------------- 2. normas
d.add(r"""\section{Normas y documentos}
""" + tabla('Norma (edición) & Uso & Rol', [
    r'AISC 360-22 & J3.3 (t.J3.3M), J3.4, J3.5 (t.J3.4M), J3.6, J3.7 (t.J3.2), J3.8, J3.9 (t.J3.1M), J3.10, J3.11a, J4.1, J4.2, J4.3, J4.5 con F11.1, H2, J2.4 (t.J2.5) & Rige',
    r'ISO 5049-1:1994 & Casos y $\nu$ (§4); §5.3; §6.1 (t.10); §6.3 (t.12 a t.16) & Cargas y control',
    r'IRAM-IAS U 500-42:2000 & t.1: F-24, $e\le16$\,mm (Decisión interna D-94) & Material de chapas',
    r'IRAM-IAS U 500-2592:2005 & t.1: tubo TE-20; espesor de diseño $0{,}93\,t$ (AISC 360-22 B4.2; D-119) & Material del larguero'],
    '@{}p{3.4cm}p{9.6cm}p{2.6cm}@{}', 'Normas aplicadas.') + r"""
\textbf{Decisiones internas que se aplican.} D-46 (esfuerzos de RISA tal cual), D-65/D-66 (factores), D-94 (materiales), D-97/D-98 (AISC rige, ISO de control), D-06 (superficies sin granallar), D-93 (bulón 10.9 como Grupo 150 de la t.J3.2), D-114 (bulón M20 10.9 ISO 7412 con arandela ISO 7416), D-126 (pretensado de 179\,kN, t.J3.1M; el control ISO conserva 155\,kN), D-CR46 (corridas V28) y separación de 55--56\,mm entre columnas de bulones (desvío aceptado).

\textbf{Interpretaciones (a aprobar).}
\begin{enumerate}[nosep,leftmargin=1.6em]
\item[I-UA1-03] La junta física ($|u|\le79$\,mm, entre las bocas de los largueros) está entre los puntos donde llegan las otras barras ($|u|\ge104$\,mm, cartelas G2 y G9 del STEP): le corresponde el tramo de RISA entre los nudos $x=\pm63$ (barras M637--M640), sin cargas intermedias. Los momentos en cada sección salen de ese tramo con su propio corte. El sentido de $u$ (STEP) respecto de $x$ (RISA) no está definido: se evalúan los dos y gobierna el peor.
\item[I-UA1-04] El momento $M_y$ pasa de EI al par de HI como una cupla de fuerzas en los dos planos de rozamiento (brazo $t^{EI}+t^{HI}$, juego cerrado), repartida por igual entre los 8 bulones. La tracción de cada bulón suma $V_z$, $T$ y $M_y$ en valor absoluto (lado seguro).
\item[I-UA1-05] Par de HI (sección neta y tramo libre de 28\,mm): $M_y$ como cupla axial entre las dos HI, con sus extremos fijos al larguero H y al paquete apretado; $V_z$ por flexión doble de cada HI en el tramo libre. Se informa además el caso de chapas sueltas. En EI, $M_y$ lo toma EI sola en la sección neta (lado seguro); el paquete EI\,+\,2\,HI se informa como control.
\item[I-UA1-07] Chapas a tracción y flexión: H2-1 con $F_{cb}=\phi_b M_n/S$ y $M_n=F_yZ\le1{,}6F_yS$ (J4.5 y F11.1). En la sección neta (rotura), $\phi=0{,}75$ y $F_u$ en los tres términos, con módulo resistente neto elástico (lado seguro).
\item[I-UA1-08] Aplastamiento y desgarro: $l_c$ en la dirección de la fuerza, el menor de los dos sentidos; deformación en servicio considerada (J3-6a, J3-6c).
\end{enumerate}
""")

# --------------------------------------------------------------------- 3. datos
s = 0.018   # escala 1:5.5 en cm/mm
def P(u, v):
    return f"({u * s:.3f},{v * s:.3f})"

poly_EI = ' -- '.join(P(u, v) for u, v in K.POLY['EI']) + ' -- cycle'
poly_HI = ' -- '.join(P(u, v) for u, v in K.POLY['HI']) + ' -- cycle'
holes = '\n'.join(f"\\draw[sg/visible,fill=white] {P(u, v)} circle ({dh / 2 * s:.3f});" for u, v in K.HOLES)
hh = K.H_TUBO / 2
fig_elev = rf"""\begin{{figure}}[H]\centering
\begin{{tikzpicture}}
\fill[perfil] {P(-430, -hh)} rectangle {P(K.U_BE, hh)}; \fill[perfil] {P(K.U_BH, -hh)} rectangle {P(430, hh)};
\draw[sg/visible] {P(-430, -hh)} -- {P(K.U_BE, -hh)} -- {P(K.U_BE, hh)} -- {P(-430, hh)};
\draw[sg/visible] {P(430, -hh)} -- {P(K.U_BH, -hh)} -- {P(K.U_BH, hh)} -- {P(430, hh)};
\draw[sg/fina,decorate,decoration={{zigzag,amplitude=1pt,segment length=4pt}}] {P(-430, -hh)} -- {P(-430, hh)};
\draw[sg/fina,decorate,decoration={{zigzag,amplitude=1pt,segment length=4pt}}] {P(430, -hh)} -- {P(430, hh)};
\draw[chapa vista,fill opacity=0.85] {poly_EI};
\draw[sg/oculta] {poly_HI};
{holes}
\draw[eje] {P(-430, 0)} -- {P(430, 0)};
\node[rotulo pieza] at {P(-268, -25)} {{EI (dentro del larguero E)}};
\node[rotulo pieza] at {P(268, -25)} {{HI (dentro del larguero H)}};
\node[rotulo pieza] at {P(-325, 30)} {{larguero E}}; \node[rotulo pieza] at {P(325, 30)} {{larguero H}};
\sgcota{{{P(col0, 115)[1:-1]}}}{{{P(col1, 115)[1:-1]}}}{{0.5}}{{{fm(s_col, 0)}}}
\sgcota{{{P(col1, 115)[1:-1]}}}{{{P(K.U_EI[1], 115)[1:-1]}}}{{0.5}}{{{fm(e_EI, 0)}}}
\sgcota{{{P(K.U_HI[0], 115)[1:-1]}}}{{{P(col0, 115)[1:-1]}}}{{0.5}}{{{fm(e_HI, 0)}}}
\sgcota{{{P(K.U_EI[1], -115)[1:-1]}}}{{{P(K.U_BH, -115)[1:-1]}}}{{-0.5}}{{{fm(K.L_HISOLA, 0)}}}
\sgcota{{{P(K.U_BE, -115)[1:-1]}}}{{{P(K.U_HI[0], -115)[1:-1]}}}{{-0.5}}{{}}
\node[rotulo,anchor=west,font=\footnotesize] at {P(-68, -143)} {{{fm(K.L_EISOLA, 0)}}};
\sgcota{{{P(K.U_EI[0], -60)[1:-1]}}}{{{P(K.U_BE, -60)[1:-1]}}}{{-1.6}}{{{fm(K.L_SOLD[0], 0)}}}
\sgcota{{{P(K.U_BH, -60)[1:-1]}}}{{{P(K.U_HI[1], -60)[1:-1]}}}{{-1.6}}{{{fm(K.L_SOLD[1], 0)}}}
\sgcota{{{P(180, max(K.ROWS))[1:-1]}}}{{{P(180, b / 2)[1:-1]}}}{{-0.3}}{{{fm(e_canto, 0)}}}
\sgcota{{{P(-445, -b / 2)[1:-1]}}}{{{P(-445, b / 2)[1:-1]}}}{{0.25}}{{{fm(b, 0)}}}
\draw[sg/fina] {P(-250, 60)} -- {P(-250, 145)} -- {P(-150, 145)};
\fill {P(-205, 145)} -- {P(-195, 145)} -- {P(-200, 153)} -- cycle;
\node[rotulo,anchor=south] at {P(-232, 146)} {{z6}}; \node[rotulo,anchor=south] at {P(-170, 146)} {{300}};
\end{{tikzpicture}}
\caption{{Junta vista de costado (escala aprox. 1:5.5; cotas en mm, desde bordes de pieza). EI en vista, HI en líneas ocultas (está del lado del observador y se omite para ver EI), agujeros $\varnothing{fm(dh, 0)}$. Filas a {fm(s_fil, 0)}\,mm, columnas a {fm(s_col, 0)}\,mm. Filete z6 (Supuesto S-UA1-01) en cada ranura, arriba y abajo, a lo largo de los {fm(K.L_SOLD[0], 0)}\,mm de chapa dentro de cada larguero (ISO 2553, sistema A).}}\label{{fig:elev}}
\end{{figure}}
"""
# corte por una fila de bulones (w horizontal, escala 1:1 en cm/mm*0.1)
k2 = 0.1
xE0 = -tE / 2; xH0 = -K.S_HI / 2 - tH / 2; xH1 = K.S_HI / 2 - tH / 2
def Q(w, y):
    return f"({w * k2:.3f},{y * k2:.3f})"
fig_corte = rf"""\begin{{figure}}[H]\centering
\begin{{tikzpicture}}
\draw[chapa corte] {Q(-tE / 2, -35)} rectangle {Q(tE / 2, 35)};
\draw[chapa corte inv] {Q(xH0, -35)} rectangle {Q(xH0 + tH, 35)};
\draw[chapa corte inv] {Q(xH1, -35)} rectangle {Q(xH1 + tH, 35)};
\fill[white] {Q(-40, -dh / 2)} rectangle {Q(40, dh / 2)};
\draw[bulon] {Q(xH0 - 4, -10)} rectangle {Q(xH1 + tH + 4, 10)};
\draw[arandela] {Q(xH0 - 4, -20)} rectangle {Q(xH0, 20)}; \draw[arandela] {Q(xH1 + tH, -20)} rectangle {Q(xH1 + tH + 4, 20)};
\draw[hex] {Q(xH0 - 16.5, -17)} rectangle {Q(xH0 - 4, 17)}; \draw[hex] {Q(xH1 + tH + 4, -17)} rectangle {Q(xH1 + tH + 22, 17)};
\draw[eje] {Q(-45, 0)} -- {Q(45, 0)};
\node[rotulo pieza] at {Q(0, 41)} {{EI}}; \node[rotulo pieza] at {Q(xH0 + tH / 2, 41)} {{HI}}; \node[rotulo pieza] at {Q(xH1 + tH / 2, 41)} {{HI}};
\sgcota{{{Q(xH0, -35)[1:-1]}}}{{{Q(xH0 + tH, -35)[1:-1]}}}{{-0.5}}{{{fm(tH, 2)}}}
\sgcota{{{Q(-tE / 2, -35)[1:-1]}}}{{{Q(tE / 2, -35)[1:-1]}}}{{-1.1}}{{{fm(tE, 1)}}}
\sgcota{{{Q(xH0 + tH, 35)[1:-1]}}}{{{Q(-tE / 2, 35)[1:-1]}}}{{1.0}}{{}}
\node[rotulo,anchor=west,font=\footnotesize] at {Q(-4.5, 45)} {{{fm(K.JUEGO[0], 1)}}};
\end{{tikzpicture}}
\caption{{Corte por una fila de bulones (escala 1:1; cotas en mm). Juego EI--HI de {fm(K.JUEGO[0], 1)}\,mm por lado (STEP), que el apriete cierra. Bulón M20 10.9 ISO 7412, dos arandelas de {fm(K.H_ARA, 0)}\,mm y tuerca (STEP).}}\label{{fig:corte}}
\end{{figure}}
"""
fig_elev, fig_corte = G_.registrar('figura-vista', fig_elev), G_.registrar('figura-corte', fig_corte)
d.add(r"""\section{Datos de entrada}
Geometría medida en el STEP (\texttt{medir.py} $\rightarrow$ \texttt{geom.json}); materiales de la Decisión interna D-94; esfuerzos del modelo estructural. Ejes de la junta: $u$ a lo largo del larguero (origen en la unión central, EI del lado $u<0$), $v$ vertical (origen en el eje del larguero), $w$ lateral.
""" + fig_elev + fig_corte)
d.add(tabla('Dato & Símbolo & Valor & Origen', [
    r'Espesor de EI / de cada HI & $t^{EI}$ / $t^{HI}$ & ' + f'{fm(tE, 2)} / {fm(tH, 2)} mm & CAD (STEP)',
    r'Ancho de las chapas & $b$ & ' + f'{fm(b, 0)} mm & CAD',
    r'Agujeros (estándar) & $d_h$ & ' + f'{fm(dh, 0)} mm & CAD; AISC t.J3.3M',
    r'Filas / columnas de bulones & $v_i$ / $u_i$ & ' + f'$\\pm{fm(K.ROWS[3], 0)}$, $\\pm{fm(K.ROWS[2], 0)}$ / {fm(col0, 0)} y {fm(col1, 0)} mm & CAD',
    r'Centroide del grupo & $u_c$ & ' + f'{fm(K.UC, 1)} mm & CAD',
    r'EI / HI (extensión en $u$) & — & ' + f'{fm(K.U_EI[0], 0)} a {fm(K.U_EI[1], 0)} / {fm(K.U_HI[0], 0)} a {fm(K.U_HI[1], 0)} mm & CAD',
    r'Bocas de los largueros E / H & $u_E$ / $u_H$ & ' + f'{fm(K.U_BE, 0)} / {fm(K.U_BH, 0)} mm & CAD',
    r'Juego EI--HI & $g$ & ' + f'{fm(K.JUEGO[0], 2)} mm por lado & CAD',
    r'Separación entre planos medios de las HI (libre / apretado) & $s_o$ / $s_c$ & ' + f'{fm(K.S_HI, 2)} / {fm(K.S_HIc, 2)} mm & CAD / $t^{{EI}}+t^{{HI}}$',
    r'Agarre (juego cerrado) & $l_g$ & ' + f'{fm(K.L_G, 1)} mm & CAD',
    r'Chapas F-24: fluencia / rotura & $F_y$ / $F_u$ & ' + f'{fm(K.FY, 0)} / {fm(K.FU, 0)} MPa & D-94 (IRAM-IAS U 500-42 t.1)',
    r'Larguero 120$\times$120$\times$6.35 TE-20 & $F_y^{L}$ / $F_u^{L}$ / $t^{L}_d$ & ' + f'{fm(K.FYT, 0)} / {fm(K.FUT, 0)} MPa / {fm(K.T_TUBO_D, 2)} mm & D-119; AISC B4.2',
    r'Bulón M20 10.9: área / sección resistente & $A_b$ / $A_s$ & ' + f'{fm(K.A_B, 1)} / {fm(K.A_S, 0)} mm$^2$ & $\\pi d^2/4$; ISO 5049-1 t.14',
    r'Pretensado & $T_b$ & ' + f'{kN(K.T_B, 0)} kN & AISC t.J3.1M; D-126',
    r'Fuerza de cálculo del control ISO & $F$ & ' + f'{kN(K.F_PRE, 0)} kN & ISO 5049-1 t.14',
    r'Límite 0,2\,\% del bulón & $R_{p0,2}$ & 900 MPa & ISO 5049-1 §6.3.1.3',
    r'Rozamiento (sin granallar) & $\mu$ & 0,30 & AISC J3.9 Clase A; ISO t.12; S-UA1-02',
    r'Filete en las ranuras & $h$ & ' + f'{fm(K.H_W, 0)} mm, E70 ($F_{{EXX}}=480$ MPa) & S-UA1-01; D-94'],
    '@{}p{5.0cm}p{2.3cm}p{4.3cm}p{3.6cm}@{}', 'Datos de entrada por pieza.', size='footnotesize'))

d.add(r"""\section{Nomenclatura}
""" + tabla('Símbolo & Qué es & Unidad & Origen', [
    r'$N, V_y, V_z, T, M_y, M_z$ & Esfuerzos del larguero en la junta ($N>0$ compresión; $P=-N$ tracción) & kN, kN\,m & Modelo estructural',
    r'$\nu$ & Coeficiente de los casos I/II/III (1.5/1.33/1.2), incluido en las combinaciones & — & ISO 5049-1 §4',
    r'$\phi$ & Factor de resistencia & — & AISC 360-22',
    r'DCR & Demanda ($\times\nu$) / capacidad ($\phi R_n$) & — & D-66',
    r'$n_b$ & Bulones del grupo & — & CAD',
    r'$J$ & $\sum (u_i-u_c)^2+v_i^2$ del grupo & mm$^2$ & CAD',
    r'$c$ & Fuerza de la cupla de $M_y$ por bulón y por plano & kN & I-UA1-04',
    r'$V_p$ & Corte del bulón en un plano & kN & Paso de la demanda',
    r'$N_t$ & Tracción externa del bulón & kN & I-UA1-04',
    r'$k_{sc}$ & Reducción del deslizamiento por tracción & — & AISC J3-5a',
    r'$l_c$ & Distancia libre en la dirección de la fuerza & mm & CAD; I-UA1-08',
    r'$A_g, A_n, A_e$ & Área bruta, neta, neta efectiva & mm$^2$ & CAD; AISC J4.1',
    r'$A_{gv}, A_{nv}, A_{nt}$ & Áreas del bloque de corte & mm$^2$ & AISC J4.3',
    r'$S, Z$ & Módulo resistente elástico y plástico & mm$^3$ & CAD',
    r'$f_{ra}, f_{rb}$ & Tensión axil y de flexión requerida & MPa & AISC H2',
    r'$q$ & Fuerza por unidad de largo en el filete & N/mm & Método elástico',
    r'$FS$ & Factor de seguridad global limpio = $R_n$ / demanda sin $\nu$ & — & D-66'],
    '@{}p{3.1cm}p{7.3cm}p{2.0cm}p{2.8cm}@{}', None, size='footnotesize'))

# --------------------------------------------------------------------- 4. resumen
d.add(r"""\section{Resumen de verificaciones}
\subsection{Resistencia estática (AISC 360-22)}
Una combinación por verificación (la de mayor DCR entre las 7 posiciones del carro, todas las combinaciones de los casos I, II y III y los dos reticulados).
""")
d.add(tabla('Verificación & AISC & Combinación & Dem. & Cap. & DCR & Estado', filas,
            r'@{}>{\raggedright\arraybackslash}p{3.6cm}p{1.0cm}>{\raggedright\arraybackslash}p{3.9cm}p{1.45cm}p{1.45cm}p{0.7cm}l@{}', 'Resumen de la estática; la fila que gobierna, en negrita.', size='scriptsize'))
g = R[gob]
nu = B.NU[g['caso']]
d.add(paso('Factores de la verificación que gobierna', al(
    rf"\nu &= {fm(nu, 2)}\ (\text{{caso {g['caso']}}}),\qquad \phi = 0{{,}}75,\qquad \mathrm{{DCR}} = {fm(g['dcr'], 3)}",
    rf"\text{{uso sin }}\phi &= \mathrm{{DCR}}\cdot\phi = {fm(g['dcr'] * 0.75, 3)}",
    rf"FS &= \frac{{\nu}}{{\mathrm{{DCR}}\cdot\phi}} = \frac{{{fm(nu, 2)}}}{{{fm(g['dcr'] * 0.75, 3)}}} = \boxed{{{fm(nu / (g['dcr'] * 0.75), 2)}}}"),
    'D-65, D-66', 'Desglose de factores: carga (ν de la ISO), resistencia (φ de la AISC) y factor limpio.'))

isof = [('B_desl', 'Deslizamiento (§6.3.1)', R['B_desl#iso'] if 'B_desl#iso' in R else R['B_desl']),
        ('B_Na', 'Tracción adicional del bulón (§6.3.2)', R['B_Na']),
        ('EI_bruta', 'EI sola, bruta (§5.3)', R['EI_bruta#iso']), 
        ('EI_neta_paq', 'EI neta, paquete (§5.3)', R['EI_neta_paq#iso']),
        ('HI_neta', 'Par de HI neta, cupla (§5.3)', R['HI_neta#iso']), ('HI_sola', 'HI solas, cupla (§5.3)', R['HI_sola#iso']),
        ('W_EI', 'Filetes EI (§6.1, t.10)', R['W_EI#iso']), ('W_HI', 'Filetes HI (§6.1, t.10)', R['W_HI#iso'])]
fil_iso = []
for k, t, r in isof:
    u = r['dcr'] if k == 'B_Na' else r['Uiso']
    fil_iso.append(f"{t} & {comb(r)} & {fm(u, 2)} & {fm(B.NU[r['caso']] / u, 2)} & {estado(u)}")
d.add(r"""\subsection{Control lado a lado (ISO 5049-1)}
Esfuerzo $\times\nu$ contra la resistencia sin dividir (chapas y filetes); deslizamiento y tracción del bulón con los coeficientes propios de la §6.3. $FS=\nu/U$.
""" + tabla('Control & Combinación & $U$ & $FS$ & Estado', fil_iso, '@{}p{4.6cm}p{5.6cm}ccl@{}', 'Control ISO 5049-1.', size='scriptsize') + r'''
\textbf{Lectura.} Con el apriete, EI y las dos HI trabajan juntas: valen las filas «paquete» y «cupla», que verifican. 

\textbf{Caso límite, no de diseño.} Si las chapas no colaboraran entre sí (bulones sin apriete), los usos serían:
''' + tabla('Caso límite & Norma & Combinación & Uso', [
    f"EI sola, sección neta & ISO 5049-1 §5.3 & {comb(R['EI_neta#iso'])} & {fm(R['EI_neta#iso']['Uiso'], 2)}",
    f"HI sueltas, sección neta & AISC 360-22 H2-1 & {comb(R['HI_neta_s'])} & {fm(R['HI_neta_s']['dcr'], 2)}",
    f"HI sueltas, tramo libre & AISC 360-22 H2-1 & {comb(R['HI_sueltas'])} & {fm(R['HI_sueltas']['dcr'], 2)}",
    f"HI sueltas, tramo libre & ISO 5049-1 §5.3 & {comb(R['HI_sueltas#iso'])} & {fm(R['HI_sueltas#iso']['Uiso'], 2)}"],
    '@{}p{4.2cm}p{3.6cm}p{5.6cm}c@{}', 'Caso límite sin apriete (informativo).', size='footnotesize') + r'''
El apriete controlado de los ocho bulones es condición de la verificación: sin él, el margen se pierde.
''')

# --------------------------------------------------------------------- 5. demanda
gd = R['B_desl']
f0, cc, bl = K.bulones(gd['v'], gd['m'], gd['sM'])
vv = gd['v']
filas_d = []
for k in ('B_desl', 'BS_HI', 'EI_neta', 'HI_sola', 'HI_sueltas', 'B_trac'):
    r = R[k]; v = r['v']; n_ = B.NU[r['caso']]
    filas_d.append(f"{comb(r)} & " + ' & '.join(fm(x, 2) for x in v) + f" & {fm(n_, 2)}")
d.add(r"""\section{Demanda}
\textbf{Origen.} Modelo estructural RISA-3D, corridas V28, con 7 posiciones del carro (combinaciones 8--68 y 97--132, con $\nu$ incluido). Cada chequeo usa una sola corrida; se informa la que gobierna (D-46, D-CR46). Análisis directo de la AISC con rigidez reducida (S-U08), tal cual (D-46).

\textbf{Barras.} El larguero es continuo a través de la junta: nudos en $x=-63$, 0 y $+63$\,mm (M637/M638 en $z=-750$, M639/M640 en $z=+750$). En $x=0$ no llega ninguna otra barra: se toma el extremo J de M639 y de M637 (ejes locales iguales a los globales). El larguero está siempre traccionado: """ + f"$P_{{min}}={fm(Pmin, 1)}$\\,kN" + r""" ($\times\nu$); no hay verificación a compresión (J4.4).

\textbf{Reparto con las llaves.} En el modelo las columnas de las dos mitades no están unidas: toda la fuerza del cordón inferior pasa por esta junta. La llave inferior (UA-3) se verifica aparte, con la carga mínima de norma.
""")
d.add(paso('Esfuerzos en una sección de la junta', 'Se trasladan los momentos de RISA a la abscisa de cada sección con el corte del mismo tramo (I-UA1-03; la convención se comprueba con los extremos de RISA en $\\pm63$).' and al(
    r"M_y(x) &= M_y(0) + V_z\,x,\qquad M_z(x) = M_z(0) - V_y\,x,\qquad x = \pm u"),
    'Modelo estructural; I-UA1-03', f"Momentos en la abscisa de cada sección, con el corte del mismo tramo de RISA. El diagrama es el de la combinación {comb(R['EI_bruta'])}.",
    G_.esfuerzos(R['EI_bruta']['v'], R['EI_bruta']['m'], R['EI_bruta']['us'], 'EI')))
filas_d = list(dict.fromkeys(filas_d))
d.add(tabla(r'Combinación & $N$ & $V_y$ & $V_z$ & $T$ & $M_y$ & $M_z$ & $\nu$', filas_d, '@{}p{5.2cm}rrrrrrr@{}',
            r'Esfuerzos en $x=0$ de las combinaciones que gobiernan (kN, kN\,m, $\times\nu$).', size='scriptsize'))
bmax = max(bl, key=lambda r: r['Vp'])
sumF = np.sum([[r['fu'], r['fv']] for r in bl], 0)
fc = K.fuerzas(vv, gd['m'] * K.U_BE)
d.add(r'\begin{figure}[H]\centering ' + G_.cuerpo_libre(bl, fc['P'], fc['Vy'], fc['My'], fc['Mz']) + r'\caption{Cuerpo libre de EI, cortada en la boca de su larguero: esfuerzos que trae el larguero y fuerza de cada uno de los 8 bulones.}\end{figure}' + '\n')
d.add(paso('Corte de cada bulón (grupo rígido, método elástico)', al(
    rf"J &= \sum\left[(u_i-u_c)^2+v_i^2\right] = {fm(K.J_B, 0)}\mm^2",
    rf"\vec f_i &= \frac{{(P, V_y)}}{{n_b}} + \frac{{M_z}}{{J}}\,(-v_i,\ u_i-u_c)",
    rf"c &= \frac{{|M_y|}}{{s_c\,n_b}} = \frac{{{kN(abs(f0['My']) / 1e3, 3)}\cdot10^6}}{{{fm(K.S_HIc, 2)}\cdot{K.NB}}} = {kN(cc, 2)}\kN",
    rf"V_p &= \max\left|\tfrac12\vec f_i \pm (c,0)\right| = \boxed{{{kN(bmax['Vp'], 2)}\kN}}"),
    'Método elástico del grupo; I-UA1-04', f"Combinación {comb(gd)}: $P={kN(f0['P'])}$\\,kN, $V_y={kN(f0['Vy'], 2)}$\\,kN, $M_z={kN(f0['Mz'] / 1e3, 3)}$\\,kN\\,m en el centroide.", G_.aprieta(bmax['F'], '179 kN')))
d.add(paso('Control de equilibrio', al(
    rf"\sum f_{{u,i}} &= {kN(sumF[0], 2)}\kN = |P| = {kN(abs(f0['N']), 2)}\kN,\qquad \sum f_{{v,i}} = {kN(sumF[1], 2)}\kN = V_y"),
    'Estática', 'La suma de las fuerzas de los bulones devuelve los esfuerzos de RISA.'))
bt = R['B_trac']['b']; ft, _, _ = K.bulones(R['B_trac']['v'], R['B_trac']['m'], R['B_trac']['sM'])
d.add(paso('Tracción externa de cada bulón', al(
    rf"N_t &= \frac{{|V_z|}}{{n_b}} + \frac{{|T|\,|v_i|}}{{\sum v_i^2}} + \frac{{|M_y|}}{{s_u\,n_f}} = \boxed{{{kN(bt['Nt'], 2)}\kN}}"),
    'I-UA1-04', f"$s_u={fm(s_col, 0)}$\\,mm entre columnas, $n_f=4$ bulones por columna. Combinación {comb(R['B_trac'])}.", G_.traccion(bt['Nt'])))

# --------------------------------------------------------------------- 6. verificaciones
d.add(r"""\section{Verificaciones de resistencia}
""")
# reglas geométricas
d.add(chequeo('Reglas geométricas', 'Geometría (CAD)', f'{fm(s_col, 0)}\\,mm', f'{fm(8 / 3 * K.D_B, 1)}\\,mm', 8 / 3 * K.D_B / s_col))
d.add(paso('Separación mínima', al(
    rf"s &= {fm(s_col, 0)}\mm \ \ge\ 2\tfrac23 d = {fm(8 / 3 * K.D_B, 1)}\mm;\qquad s - d_h = {fm(s_col - dh, 0)}\mm \ \ge\ d = {fm(K.D_B, 0)}\mm"),
    'AISC 360-22 J3.4', 'Distancia entre centros de agujeros (columnas; las filas están a 56 mm).'))
d.add(paso('Distancias al borde', al(
    rf"\min(e_{{canto}},\ e^{{EI}},\ e^{{HI}}) &= \min({fm(e_canto, 0)},\ {fm(e_EI, 0)},\ {fm(e_HI, 0)}) = {fm(min(e_canto, e_EI, e_HI), 0)}\mm\ \ge\ 26\mm",
    rf"\max e &= {fm(max(e_canto, e_EI, e_HI), 0)}\mm\ \le\ \min(12\,t^{{HI}};\,150) = {fm(12 * tH, 1)}\mm"),
    'AISC 360-22 J3.5 (t.J3.4M), J3.6', 'Mínima y máxima distancia del centro del agujero al borde.', G_.bordes()))
d.add(paso('Juego EI--HI y precarga', al(
    rf"F_g &= \frac{{3EI^{{HI}}g}}{{L^3}} = \frac{{3\cdot{fm(K.E, 0)}\cdot{fm(I_HI, 0)}\cdot{fm(K.JUEGO[0], 2)}}}{{{fm(L_vol, 1)}^3}} = {kN(F_gap, 2)}\kN\ \text{{por HI}}",
    rf"\frac{{F_g}}{{n_b}} &= {kN(F_gap / K.NB, 2)}\kN\ \text{{por bulón}} = {pc(F_gap / K.NB / K.T_B, 1)}\ \text{{de }}T_b"),
    'Estática (HI en voladizo desde la boca del larguero H)', f"Fuerza para cerrar el juego, con $L={fm(L_vol, 1)}$\\,mm hasta el centroide: despreciable; el agarre es $l_g$.", G_.juego(K.JUEGO[0], L_vol)))
d.add(r'\textbf{Barrido de rosca y apalancamiento.} ' + 'No hay piezas roscadas F-36 en esta junta (tuerca de la misma clase que el bulón, STEP). La tracción externa es menor que el 1\\,\\% de la precarga: no hay apalancamiento que sumar (AISC 360-22 J3.7).\n\n')

# bulón corte
r = R['B_corte']
d.add(chequeo('Bulón a corte', comb(r), kN(r['dem']) + '\\,kN', kN(r['cap']) + '\\,kN', r['dcr']))
d.add(paso('Resistencia por plano', al(
    rf"\phi R_n &= 0{{,}}75\,F_{{nv}}A_b = 0{{,}}75\cdot470\cdot{fm(K.A_B, 1)} = \boxed{{{kN(r['cap'])}\kN}}",
    rf"\mathrm{{DCR}} &= \frac{{V_p}}{{\phi R_n}} = \frac{{{kN(r['dem'], 2)}}}{{{kN(r['cap'])}}} = \boxed{{{fm(r['dcr'], 3)}}}\quad FS = {fm(B.NU[r['caso']] / (r['dcr'] * 0.75), 2)}"),
    'AISC 360-22 J3-1, t.J3.2; D-93', 'Rosca en el plano de corte (N).', G_.corte(2 * r['dem'])))
r = R['B_trac']
d.add(chequeo('Bulón a tracción', comb(r), kN(r['dem'], 2) + '\\,kN', kN(r['cap']) + '\\,kN', r['dcr']))
d.add(paso('Resistencia', al(rf"\phi R_n &= 0{{,}}75\,F_{{nt}}A_b = 0{{,}}75\cdot780\cdot{fm(K.A_B, 1)} = \boxed{{{kN(r['cap'])}\kN}};\quad \mathrm{{DCR}}=\boxed{{{fm(r['dcr'], 3)}}}"),
           'AISC 360-22 J3-1, t.J3.2', 'Rotura por tracción del bulón, con el área nominal.', G_.traccion(r['dem'])))
r = R['B_int']
d.add(chequeo('Bulón: tracción con corte', comb(r), kN(r['dem'], 2) + '\\,kN', kN(r['cap']) + '\\,kN', r['dcr']))
d.add(paso('Tracción admisible reducida por el corte', al(
    rf"F'_{{nt}} &= 1{{,}}3F_{{nt}} - \frac{{F_{{nt}}}}{{\phi F_{{nv}}}}f_{{rv}} = 1{{,}}3\cdot780 - \frac{{780}}{{0{{,}}75\cdot470}}\cdot{fm(r['frv'], 1)} = {fm(r['Fnt_'], 0)}\MPa\ \le F_{{nt}}",
    rf"\mathrm{{DCR}} &= \frac{{N_t}}{{\phi F'_{{nt}}A_b}} = \boxed{{{fm(r['dcr'], 3)}}}"), 'AISC 360-22 J3-2, J3-3a', 'El corte simultáneo baja la tensión de tracción disponible.', G_.traccion(r['dem'], 2 * r['frv'] * K.A_B)))
# deslizamiento
r = R['B_desl']; n_ = B.NU[r['caso']]
d.add(chequeo('Deslizamiento', comb(r), kN(r['dem'], 2) + '\\,kN', kN(r['cap'], 2) + '\\,kN', r['dcr']))
d.add(paso('Resistencia por plano y por bulón', al(
    rf"k_{{sc}} &= 1 - \frac{{N_t}}{{D_uT_b}} = 1 - \frac{{{kN(r['b']['Nt'], 2)}}}{{1{{,}}13\cdot179}} = {fm(r['ksc'], 4)}",
    rf"\phi R_n &= 1{{,}}00\cdot\mu D_u h_f T_b\,k_{{sc}} = 0{{,}}30\cdot1{{,}}13\cdot1{{,}}0\cdot179\cdot{fm(r['ksc'], 4)} = \boxed{{{kN(r['cap'], 2)}\kN}}",
    rf"\mathrm{{DCR}} &= \frac{{V_p}}{{\phi R_n}} = \frac{{{kN(r['dem'], 2)}}}{{{kN(r['cap'], 2)}}} = \boxed{{{fm(r['dcr'], 3)}}}\quad FS = \frac{{\nu}}{{\mathrm{{DCR}}}} = {fm(n_ / r['dcr'], 2)}"),
    'AISC 360-22 J3-4 ($\\phi=1{,}00$, agujero estándar), J3-5a; D-126', 'Un plano de rozamiento por cara; sin rellenos ($h_f=1$).', G_.aprieta(2 * r['dem'], '179 kN')))
d.add(paso('Control ISO 5049-1', al(
    rf"T_a &= \frac{{(F-N)\,\mu\,n}}{{\nu_T}} = \frac{{(155-{kN(r['Nc'] * 1e3 / 1e3, 2)})\cdot0{{,}}30\cdot1}}{{{fm(K.NU_T[r['caso']], 2)}}} = {kN(r['Ta'], 2)}\kN",
    rf"U &= \frac{{T}}{{T_a}} = \frac{{{kN(r['Tc'], 2)}}}{{{kN(r['Ta'], 2)}}} = \boxed{{{fm(r['Uiso'], 3)}}}\quad FS = {fm(r['FSiso'], 2)}"),
    'ISO 5049-1 §6.3.1, t.12, t.13; §6.3.2', 'Cargas del caso ($\\div\\nu$) contra la fuerza transmisible con $\\nu_T$ del caso.', G_.aprieta(2 * r['Tc'], '155 kN')))
r = R['B_Na']
d.add(paso('Tracción adicional admisible (ISO)', al(
    rf"\varphi &= {fm(K.PHI_ISO, 3)}\ (l_g/d = {fm(K.L_G / K.D_B, 2)}),\quad N_a = \frac{{0{{,}}12R_{{p0,2}}A_s}}{{\nu_a\varphi}} = {kN(r['cap'], 1)}\kN",
    rf"U &= \frac{{N}}{{N_a}} = \frac{{{kN(r['dem'], 2)}}}{{{kN(r['cap'], 1)}}} = \boxed{{{fm(r['dcr'], 3)}}}"),
    'ISO 5049-1 §6.3.2, t.15', f'Tracción externa sin $\\nu$ contra la tracción adicional admisible. {comb(r)}.', G_.traccion(r['dem'])))
# aplastamiento
for pl in ('EI', 'HI'):
    r = R['AP_' + pl]
    d.add(chequeo(f'Aplastamiento y desgarro en {"EI" if pl == "EI" else "una HI"}', comb(r), kN(r['dem'], 2) + '\\,kN', kN(r['cap'], 1) + '\\,kN', r['dcr']))
    d.add(paso('Bulón más exigido', al(
        rf"R_n &= \min(2{{,}}4\,d\,t\,F_u;\ 1{{,}}2\,l_c\,t\,F_u) = \min({kN(r['apl'], 1)};\ 1{{,}}2\cdot{fm(r['lcl'], 1)}\cdot{fm(r['t'], 2)}\cdot{fm(K.FU, 0)}) = {kN(min(r['apl'], r['des']), 1)}\kN",
        rf"\mathrm{{DCR}} &= \frac{{F_i}}{{0{{,}}75R_n}} = \frac{{{kN(r['dem'], 2)}}}{{{kN(r['cap'], 1)}}} = \boxed{{{fm(r['dcr'], 3)}}}"),
        'AISC 360-22 J3-6a, J3-6c; I-UA1-08',
        f"Bulón en $u={fm(r['b']['h'][0], 0)}$, $v={fm(r['b']['h'][1], 0)}$\\,mm. En {'EI la fuerza total del bulón' if pl == 'EI' else 'cada HI la mitad más la cupla $c$'}; $l_c$ con el contorno del STEP.", G_.desgarro(r['lcl'], r['dem'])))
# bloque de corte
for pl in ('EI', 'HI'):
    r = R['BS_' + pl]
    d.add(chequeo(f'Bloque de corte {"de EI" if pl == "EI" else "del par de HI"}', comb(r), kN(r['dem']) + '\\,kN', kN(r['cap']) + '\\,kN', r['dcr']))
    t_ = tE if pl == 'EI' else 2 * tH
    d.add(paso(f'Bloque hacia el extremo de {pl}', al(
        rf"A_{{gv}} &= 2\,L\,t = 2\cdot{fm(r['Lg'], 0)}\cdot{fm(t_, 2)} = {fm(r['Agv'], 0)}\mm^2,\quad A_{{nv}} = 2(L-1{{,}}5(d_h+2))\,t = {fm(r['Anv'], 0)}\mm^2",
        rf"A_{{nt}} &= {fm(r['Ant'], 0)}\mm^2\ (\text{{patrón {r['patron']}}}),\qquad R_n = \min(0{{,}}6F_uA_{{nv}};\,0{{,}}6F_yA_{{gv}}) + F_uA_{{nt}} = {kN(min(r['RnA'], r['RnB']))}\kN",
        rf"\mathrm{{DCR}} &= \frac{{P}}{{0{{,}}75\,R_n}} = \frac{{{kN(r['dem'])}}}{{{kN(r['cap'])}}} = \boxed{{{fm(r['dcr'], 3)}}}\quad FS = {fm(B.NU[r['caso']] / (r['dcr'] * 0.75), 2)}"),
        'AISC 360-22 J4-5 ($U_{bs}=1$)', f"Patrón A: tracción entre las filas extremas ({kN(r['RnA'])}\\,kN); B: tracción de las filas extremas a los cantos ({kN(r['RnB'])}\\,kN). Gobierna el menor.", G_.bloque(pl, r['dem'], r['patron'])))
# chapas
r = R['EI_bruta']; ff = r['f']
d.add(chequeo('EI sola, sección bruta', comb(r), '—', '1.00', r['dcr']))
d.add(paso('Tracción y flexión (H2)', al(
    rf"f_{{ra}} &= \frac{{P}}{{A_g}} = {fm(r['fra'], 1)},\quad f_{{rbz}} = \frac{{|M_z|}}{{S_z}} = {fm(r['fbz'], 1)},\quad f_{{rby}} = \frac{{|M_y|}}{{S_y}} = {fm(r['fby'], 1)}\MPa",
    rf"\mathrm{{DCR}} &= \frac{{f_{{ra}}}}{{0{{,}}9F_y}} + \frac{{f_{{rbz}}+f_{{rby}}}}{{0{{,}}9\cdot1{{,}}5F_y}} = \boxed{{{fm(r['dcr'], 3)}}}\qquad U_{{ISO}} = \frac{{\sigma_{{cp}}}}{{F_y}} = {fm(r['Uiso'], 3)}"),
    'AISC 360-22 J4-1, H2-1, F11-1; I-UA1-07; ISO 5049-1 §5.3',
    f"Tramo de {fm(K.L_EISOLA, 0)}\\,mm entre la boca del larguero E y la punta de las HI, sección en $u={fm(r['us'], 0)}$: $P={kN(ff['P'])}$\\,kN, $M_y={kN(ff['My'] / 1e3, 3)}$, $M_z={kN(ff['Mz'] / 1e3, 3)}$\\,kN\\,m.", G_.seccion('EI', r['us'])))
d.add(paso('Tensión en el alto de la chapa', al(
    rf"\sigma &= f_{{ra}} \pm f_{{rbz}} = {fm(r['fra'], 1)} \pm {fm(r['fbz'], 1)} = {fm(r['fra'] + r['fbz'], 1)};\ {fm(r['fra'] - r['fbz'], 1)}\MPa"),
    'Shigley, 11.ª ed. SI, ec. 3-24', 'Plano medio de EI: tracción pareja más la flexión $M_z$. En las caras se suma además $f_{rby}$.', G_.tension_alto(b, r['fra'], r['fbz'], abs(ff['Mz']))))
sx_, tx_ = r['fra'] + r['fbz'] + r['fby'], r['tau']; mx_ = math.hypot(sx_ / 2, tx_)
d.add(paso('Tensiones principales en la esquina más cargada', al(
    rf"\sigma_x &= {fm(r['fra'], 1)}+{fm(r['fbz'], 1)}+{fm(r['fby'], 1)} = {fm(sx_, 1)}\MPa,\qquad \tau_{{xy}} = {fm(tx_, 1)}\MPa",
    rf"\sigma_1,\,\sigma_2 &= \frac{{\sigma_x}}{{2}}\pm\sqrt{{\left(\frac{{\sigma_x}}{{2}}\right)^2+\tau_{{xy}}^2}} = {fm(sx_ / 2 + mx_, 1)};\ {fm(sx_ / 2 - mx_, 1)}\MPa"),
    'Shigley, 11.ª ed. SI, ec. 3-13', 'Lectura del estado de tensión en el círculo de Mohr, con el corte máximo en el mismo punto (lado seguro).', G_.mohr(sx_, tx_, ancho=4.8)))
r = R['EI_neta']; ff = r['f']; rp = R['EI_neta_paq']
d.add(chequeo('EI, sección neta', comb(r), '—', '1.00', r['dcr']))
d.add(paso('Rotura por tracción y flexión en la columna de bulones', al(
    rf"A_e &= A_n = (b - 4(d_h+2))\,t^{{EI}} = {fm(r['Ae'], 0)}\mm^2\ \le 0{{,}}85A_g",
    rf"f_{{ra}} &= {fm(r['fra'], 1)},\quad f_{{rbz}} = {fm(r['fbz'], 1)},\quad f_{{rby}} = {fm(r['fby'], 1)}\MPa",
    rf"\mathrm{{DCR}} &= \frac{{f_{{ra}}+f_{{rbz}}+f_{{rby}}}}{{0{{,}}75F_u}} = \boxed{{{fm(r['dcr'], 3)}}}\qquad U_{{ISO}} = {fm(r['Uiso'], 3)}"),
    'AISC 360-22 J4-2, H2-1; I-UA1-05, I-UA1-07; ISO 5049-1 §5.3',
    f"Columna en $u={fm(col0, 0)}$; $M_y$ en EI sola. Con el paquete EI\\,+\\,2\\,HI: DCR {fm(rp['dcr'], 3)}, $U_{{ISO}}$ {fm(R['EI_neta_paq#iso']['Uiso'], 3)}.", G_.seccion('EI', col0, True)))
r = R['HI_neta']
d.add(chequeo('Par de HI, sección neta', comb(r), '—', '1.00', r['dcr']))
d.add(paso('Rotura por tracción y flexión en la columna de bulones', al(
    rf"f_{{ra}} &= \frac{{P/2 + |M_y|/s_c}}{{A_n^{{HI}}}} = {fm(r['fra'], 1)}\MPa,\quad f_{{rbz}} = \frac{{|M_z|}}{{2S_{{z,n}}^{{HI}}}} = {fm(r['fbz'], 1)}\MPa",
    rf"\mathrm{{DCR}} &= \frac{{f_{{ra}}+f_{{rbz}}}}{{0{{,}}75F_u}} = \boxed{{{fm(r['dcr'], 3)}}}\qquad U_{{ISO}} = {fm(r['Uiso'], 3)}"),
    'AISC 360-22 J4-2, H2-1; I-UA1-05', f"Columna en $u={fm(col1, 0)}$. Con chapas sueltas: DCR {fm(r['dcr_s'], 3)}.", G_.seccion('HI', col1, True)))
r = R['HI_sola']; ff = r['f']; rs = R['HI_sueltas']
d.add(chequeo(f'Par de HI solas (tramo de {fm(K.L_HISOLA, 0)}\\,mm)', comb(r), '—', '1.00', r['dcr']))
d.add(paso('Cupla de $M_y$ y flexión local por $V_z$', al(
    rf"f_{{ra}} &= \frac{{P/2 + |M_y|/s_o}}{{b\,t^{{HI}}}} = {fm(r['fra'], 1)}\MPa,\quad M_{{loc}} = \frac{{|V_z|}}{{2}}\frac{{L}}{{2}} = {kN(r['Mloc'], 1)}\,\mathrm{{N\,m}}",
    rf"f_{{rbz}} &= {fm(r['fbz'], 1)},\quad f_{{rby}} = \frac{{M_{{loc}}}}{{S_y^{{HI}}}} = {fm(r['fby'], 1)}\MPa",
    rf"\mathrm{{DCR}} &= \frac{{f_{{ra}}}}{{0{{,}}9F_y}} + \frac{{f_{{rbz}}+f_{{rby}}}}{{0{{,}}9\cdot1{{,}}5F_y}} = \boxed{{{fm(r['dcr'], 3)}}}\qquad U_{{ISO}} = {fm(r['Uiso'], 3)}"),
    'AISC 360-22 J4-1, H2-1, F11-1; I-UA1-05, I-UA1-07',
    f"Sección en $u={fm(r['us'], 0)}$, $L={fm(K.L_HISOLA, 0)}$\\,mm, $s_o={fm(K.S_HI, 2)}$\\,mm: $P={kN(ff['P'])}$\\,kN, $M_y={kN(ff['My'] / 1e3, 3)}$\\,kN\\,m, $V_z={kN(ff['Vz'], 2)}$\\,kN.", G_.cupla(ff['P'], ff['My'], K.S_HI)))
d.add(paso('Diagrama de la flexión local', al(
    rf"M_{{loc}} &= \frac{{|V_z|}}{{2}}\,\frac{{L}}{{2}} = \frac{{{kN(abs(ff['Vz']), 2)}}}{{2}}\cdot\frac{{{fm(K.L_HISOLA, 0)}}}{{2}} = {kN(r['Mloc'], 1)}\,\mathrm{{N\,m}}"),
    'Equilibrio; I-UA1-05', 'Cada HI toma la mitad de $V_z$ en el tramo libre, sin giro en los extremos: el momento se anula en el medio.', G_.local(ff['Vz'], K.L_HISOLA, r['Mloc'])))
ffs = rs['f']
d.add(paso('Control: HI sueltas (cada HI flexa sola con $M_y/2$)', al(
    rf"f_{{ra}} &= \frac{{P/2}}{{b\,t^{{HI}}}} = {fm(rs['fra_s'], 1)},\quad f_{{rby}} = \frac{{|M_y|}}{{2S_y^{{HI}}}} = {fm(rs['fby_s'], 1)}\MPa",
    rf"\mathrm{{DCR}} &= \boxed{{{fm(rs['dcr'], 3)}}}\qquad U_{{ISO}} = {fm(R['HI_sueltas#iso']['Uiso'], 3)}"),
    'AISC 360-22 H2-1; ISO 5049-1 §5.3', f"AISC: {comb(rs)}; ISO: {comb(R['HI_sueltas#iso'])}. Caso límite sin apriete, informativo; no es una condición de diseño.", G_.seccion('HI', K.U_BH)))
r = R['corte']
d.add(chequeo('Chapas a corte', comb(r), kN(r['dem'], 2) + '\\,kN', kN(r['cap']) + '\\,kN', r['dcr']))
d.add(paso('Fluencia por corte de EI (la sección más chica)', al(rf"\phi R_n &= 1{{,}}00\cdot0{{,}}6F_yA_g = {kN(r['cap'])}\kN;\quad \mathrm{{DCR}} = \boxed{{{fm(r['dcr'], 3)}}}"), 'AISC 360-22 J4-3', 'La fuerza $V_y$ corta el alto completo de la chapa.', G_.seccion('EI', K.U_BE)))
# larguero en las ranuras
r = R['cordon']; c_ = K.CORDON
d.add(chequeo('Larguero en las ranuras: rotura de la sección neta', comb(r), kN(r['dem']) + '\\,kN', kN(r['cap']) + '\\,kN', r['dcr']))
d.add(paso('Área neta efectiva', al(
    rf"A_n &= A_g-2\,s\,t_d^L = {fm(c_['Ag'], 0)}-2\cdot{fm(c_['s'], 1)}\cdot{fm(K.T_TUBO_D, 2)} = {fm(c_['An'], 0)}\mm^2",
    rf"\bar x &= {fm(c_['xb'], 1)}\mm,\qquad U_s = 1-\frac{{\bar x}}{{\ell}} = 1-\frac{{{fm(c_['xb'], 1)}}}{{{fm(c_['l'], 0)}}} = {fm(c_['U'], 3)}"),
    'AISC 360-22 B4.3b, D3-1 y t. D3.1 (caso 5)', f"$s$: ancho total de ranura en cada pared, medido en el CAD, del lado de {'HI (dos ranuras)' if c_['lado'] == 'LI-H' else 'EI'}, que es el de menor resistencia. $\\ell$: largo de los filetes. $\\bar x$ se toma con una sola chapa centrada, del lado seguro.", G_.tubo(c_['lado'], c_['s'])))
d.add(paso('Resistencia a la rotura', al(
    rf"\phi R_n &= 0{{,}}75\,F_u^L\,U_s\,A_n = 0{{,}}75\cdot{fm(K.FUT, 0)}\cdot{fm(c_['Ae'], 0)} = {kN(r['cap'])}\kN;\quad \mathrm{{DCR}} = \boxed{{{fm(r['dcr'], 3)}}}"),
    'AISC 360-22 D2-2', 'Tracción del larguero en la junta.'))
# soldaduras
for pl in ('EI', 'HI'):
    r = R['W_' + pl]
    d.add(chequeo(f'Filetes {pl}--larguero {"E" if pl == "EI" else "H"}', comb(r), fm(r['q'], 0) + '\\,N/mm', fm(r['phiRn'], 0) + '\\,N/mm', r['dcr']))
    d.add(paso('Fuerza por unidad de largo (método elástico)', al(
        r"q(\vec r) &= \frac{\vec F}{L} + \vec\omega\times\vec r,\quad \sum q\,ds = \vec F,\quad \sum \vec r\times q\,ds = \vec M",
        rf"L &= 4\cdot{fm(K.L_SOLD[0], 0)} = {fm(r['L'], 0)}\mm,\qquad q_{{max}} = \boxed{{{fm(r['q'], 0)}\,\mathrm{{N/mm}}}}"),
        'Método elástico (Manual AISC, D-105)', f"{'Dos filetes por ranura (las dos caras de EI)' if pl == 'EI' else 'Un filete por ranura en la cara exterior de cada HI'}, arriba y abajo (S-UA1-01). Fuerzas de la junta llevadas al baricentro del grupo.", G_.cordones(pl, r['q'], r['L'])))
    d.add(paso('Resistencia del filete y metal base', al(
        rf"\phi R_n &= 0{{,}}75\cdot0{{,}}60F_{{EXX}}\cdot0{{,}}707h = {fm(r['phiRn'], 0)}\,\mathrm{{N/mm}};\quad \mathrm{{DCR}} = \boxed{{{fm(r['dcr'], 3)}}}",
        rf"\text{{pared}} &: \min(0{{,}}6F_y^L;\ 0{{,}}75\cdot0{{,}}6F_u^L)\,t_d^L = {fm(r['cap_pared'], 0)}\,\mathrm{{N/mm}}\ \Rightarrow\ \mathrm{{DCR}} = {fm(r['dcr_pared'], 3)}",
        rf"\text{{chapa}} &: \mathrm{{DCR}} = {fm(r['dcr_chapa'], 3)}",
        rf"U_{{ISO}} &= \frac{{q/a}}{{\tau_{{w,adm}}\,\nu}} = {fm(r['Uiso'], 3)}"),
        'AISC 360-22 J2-4, J4-3, J4-4; ISO 5049-1 t.10', 'Electrodo E70 (D-94); $k_{ds}=1$ (lado seguro).', G_.filete(6)))

# --------------------------------------------------------------------- 8. supuestos
import memfatiga                              # noqa: E402
_J = json.load(open(AQUI.parents[1] / 'fatiga_uniones.json'))['UA1']


def _boca(k, nom, t, tn):
    """Caso 4.1 en la boca del larguero con chapa más gruesa: tensión inversa al espesor; con más de 13 mm la categoría baja a E' (C_f = 0,39)."""
    r = _J[k]; fsr = 6900 * ((0.39 if tn > 13 else 1.1) / r['n']) ** 0.333
    return rf"{nom} & {fm(t, 2)} & {fm(r['U'], 2)} / {fm(r['iso']['U'], 2)} & {fm(tn, 2)} & {fm(r['dS'] * t / tn / fsr, 2)} / {fm(r['iso']['U'] * t / tn, 2)}\\"


d.add(memfatiga.propuesta_neta('UA1', [('EI', 'EI (central)', tE), ('HI', 'HI (cada una)', tH)], r"""
En la boca de cada larguero terminan los filetes longitudinales y la chapa trabaja sola (caso 4.1). Por AISC, que rige, verifica; el control con ISO 5049-1 pasa de 1.

\begin{table}[H]\centering\small\caption{Alternativa para la chapa en la boca del larguero. Usos a fatiga: AISC 360-22 / ISO 5049-1.}
\begin{tabular}{@{}lcccc@{}}\toprule Pieza & Vigente [mm] & Uso & Alternativa [mm] & Uso con la alternativa\\\midrule
""" + _boca('Chapa EI en la boca del larguero', 'EI (central)', tE, 22.2) + '\n' + _boca('Chapas HI en la boca del larguero', 'HI (cada una)', tH, 7.94) + r"""
\bottomrule\end{tabular}\end{table}

Una EI más gruesa obliga a separar las HI y a rehacer las ranuras del larguero.
"""))
d.add(r"""\section{Supuestos vigentes}\label{sec:sup}
""" + tabla('ID & Dato & Valor adoptado & Impacto', [
    r'S-UA1-01 & Filetes de EI y HI en las ranuras del larguero (el STEP no tiene soldaduras) & Cateto 6\,mm; dos por ranura en EI, uno en la cara exterior de cada HI; L = 300\,mm; extensiones fuera del larguero sin contar & Filetes',
    r'S-UA1-02 & Superficies de contacto EI--HI & Sin pintura, cascarilla limpia, sin granallar (D-06): Clase A, $\mu=0{,}30$ & Deslizamiento',
    r'S-B01 & Factor de par $K$ del lote & El necesario para $T_b=179$\,kN & Deslizamiento',
    r'S-U08 & Análisis directo de la AISC en RISA & Rigidez 0.8\,EA y 0.8\,$\tau_b$EI, sin cargas nocionales & Todas'],
    '@{}p{1.6cm}p{5.2cm}p{5.6cm}p{2.8cm}@{}', 'Supuestos vigentes.', size='footnotesize'))
d.add(r"""\section*{Referencias}
\begin{itemize}[nosep,leftmargin=1.3em]
\item AISC 360-22, \emph{Specification for Structural Steel Buildings}, 2022.
\item ISO 5049-1:1994, \emph{Mobile equipment for continuous handling of bulk materials --- Part 1: Rules for the design of steel structures}.
\item IRAM-IAS U 500-42:2000 y U 500-2592:2005.
\end{itemize}
""")

rc, err = d.compilar(AQUI / 'salida', 'memoria-UA1-junta-EIHI')
print('pdflatex', rc, err[:5])


def limpio(o):
    if isinstance(o, dict):
        return {str(k): limpio(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [limpio(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return o


json.dump(limpio(dict(estatica=R)), open(AQUI / 'resultados.json', 'w'), indent=1)
for k, *_ in EST:
    print(f"{k:12s} {R[k]['dcr']:.3f}  {R[k]['pos']} LC{R[k]['lc']}")
