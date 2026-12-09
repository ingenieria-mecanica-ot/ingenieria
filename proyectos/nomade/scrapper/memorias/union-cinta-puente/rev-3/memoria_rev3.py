"""Unión cinta–puente — memoria Rev. 3 con la plantilla del departamento (plantillas/plantilla_memoria.tex).
Orden: cargas_rev3.py -> calc_rev3.py -> este script (arma el .tex y compila el PDF)."""
import json, re, sys, subprocess
from pathlib import Path
HERE = Path(__file__).parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE.parents[1] / '_cargas-v19'))
import memlib
memlib.PLANT = REPO / 'plantillas'
from memlib import fm, pct, estado, fila, build

subprocess.run([sys.executable, 'calc_rev3.py'], cwd=HERE, check=True, capture_output=True)
D = json.load(open(HERE / 'checks.json')); C = D['checks']; CG = D['cargas']
ds, fj = CG['desl'], CG['fijo']
CK = {c['id']: c for c in C}
est_ = [c for c in C if c['tipo'] == 'estática']
fat_ = [c for c in C if c['tipo'] == 'fatiga' and c['U'] > 0 and 'control' not in c['grupo']]
ctl_ = [c for c in C if c['tipo'] == 'fatiga' and 'control' in c['grupo']]
Us, Uf, Uc = max(c['U'] for c in est_), max(c['U'] for c in fat_), max(c['U'] for c in ctl_)
cs, cf = max(est_, key=lambda c: c['U']), max(fat_, key=lambda c: c['U'])

def tx(s):   # texto plano de las notas a LaTeX
    for a, b in (('%', '\\%'), ('≤', '$\\le$'), ('≥', '$\\ge$'), ('μ', '$\\mu$'), ('κ', '$\\kappa$'), ('ν_T', '$\\nu_T$'), ('ν_B', '$\\nu_B$'), ('ν_a', '$\\nu_a$'), ('ν', '$\\nu$'),
                 ('σ_D', '$\\sigma_D$'), ('×', '$\\times$'), ('−', '$-$'), ('″', "''"), ('β', '$\\beta$')):
        s = s.replace(a, b)
    return re.sub(r"\b([A-Za-z])_([A-Za-z0-9]+)\b", lambda m: f"${m.group(1)}_{{{m.group(2)}}}$", s)

def bloque(c):
    s = f"\\paragraph{{{c['id']} · {tx(c['titulo'])}}} \\textit{{{tx(c['ref'])}}}.\n"
    if c['nota']: s += tx(c['nota']) + "\n"
    s += "\\begin{gather*}\n" + "\\\\\n".join(c['eqs']) + "\n\\end{gather*}\n"
    if c['U'] > 0: s += f"\\(U=\\resultado{{{fm(c['U'],2)}}}\\) \\quad {estado(c['U'])}\n"
    return s

# ------------------------------------------------------------------ esquemas tipo plano (shigley-tikz)
k = 0.032                                       # cm por mm
def P(x, y): return f"({x*k:.3f},{y*k:.3f})"
ESQ1 = r"""\begin{tikzpicture}[font=\footnotesize]
% transversal TS 80x80x6,35 (en vista; su eje en el plano)
\draw[perfil] PTS0 rectangle PTS1; \draw[sg/oculta] PTI0 -- PTI1; \draw[sg/oculta] PTI2 -- PTI3;
\node[rotulo pieza] at PTSL {transversal 80$\times$80$\times$6,35};
% poste 80x80x6,35
\draw[perfil] PP0 rectangle PP1; \draw[sg/oculta] PPI0 -- PPI1; \draw[sg/oculta] PPI2 -- PPI3;
\node[rotulo pieza,rotate=90] at PPL {poste 80$\times$80$\times$6,35};
% cartelas 6,35
\draw[chapa vista] PC1; \draw[chapa vista] PC2;
% asiento y chapa vertical 1/2''
\draw[chapa vista] PA0 rectangle PA1; \draw[chapa vista] PV0 rectangle PV1;
\draw[sg/fina,fill=gray!35] PK0 rectangle PK1; \node[rotulo pieza,anchor=north west] at PKL {calce 5 (acero)};
% UPN 140 de la cinta (en corte)
\draw[perfil corte] PU;
\node[rotulo pieza,anchor=east] at PUL {UPN 140 (cinta)};
% bulón M20 y arandela-placa
\draw[bulon] PB0 rectangle PB1; \draw[arandela] PW0 rectangle PW1; \draw[hex] PH0 rectangle PH1;
\node[rotulo pieza,anchor=west] at PBL {M20 10.9 + arandela-placa 8};
% cargas
\draw[fuerza] PFT0 -- PFT1 node[rotulo,sgFuerza,pos=0,left] {$F_t$};
\draw[fuerza] PFV0 -- PFV1 node[rotulo,sgFuerza,pos=0,above] {$F_v$};
% ejes y cotas (desde la cara superior del transversal y la cara del poste)
\draw[eje gris] PE0 -- PE1;
\coordinate (o) at PO; \coordinate (a) at PCa; \coordinate (b) at PCb; \coordinate (c) at PCc;
\sgcota{o}{a}{-2.2}{165,3} \sgcota{o}{b}{-3.0}{178} \sgcota{o}{c}{-3.8}{$e_F=225{,}5$}
\coordinate (p0) at PQ0; \coordinate (p1) at PQ1; \coordinate (p2) at PQ2;
\sgcota{p0}{p1}{-0.9}{80} \sgcota{p1}{p2}{-0.9}{100}
\end{tikzpicture}"""
rep = dict(PTS0=P(-230, -80), PTS1=P(160, 0), PTI0=P(-230, -6.35), PTI1=P(160, -6.35), PTI2=P(-230, -73.65), PTI3=P(160, -73.65),
           PTSL=P(-150, -40), PP0=P(-80, 0), PP1=P(0, 165.3), PPI0=P(-73.65, 0), PPI1=P(-73.65, 165.3), PPI2=P(-6.35, 0), PPI3=P(-6.35, 165.3),
           PPL=P(-40, 80),
           PC1=f"{P(0,15)}--{P(15,0)}--{P(100,0)}--{P(100,10)}--{P(0,90)}--cycle", PC2=f"{P(-80,15)}--{P(-95,0)}--{P(-180,0)}--{P(-180,10)}--{P(-80,90)}--cycle",
           PA0=P(-80, 165.3), PA1=P(10, 178), PV0=P(-12.7, 178), PV1=P(0, 268), PK0=P(-73, 178), PK1=P(-13.2, 183), PKL=P(12, 176),
           PU=f"{P(-13.2,183)}--{P(-13.2,323)}--{P(-73.2,323)}--{P(-73.2,313)}--{P(-20.2,313)}--{P(-20.2,193)}--{P(-73.2,193)}--{P(-73.2,183)}--cycle",
           PUL=P(-80, 300), PB0=P(-43.2, 217), PB1=P(16, 237), PW0=P(0, 207), PW1=P(8, 247), PH0=P(16, 212), PH1=P(29, 242), PBL=P(32, 227),
           PFT0=P(-150, 225.5), PFT1=P(-75, 225.5), PFV0=P(-45, 380), PFV1=P(-45, 330), PE0=P(-40, -100), PE1=P(-40, 350),
           PO=P(150, 0), PCa=P(150, 165.3), PCb=P(150, 178), PCc=P(150, 225.5), PQ0=P(-80, -80), PQ1=P(0, -80), PQ2=P(100, -80))
for a in sorted(rep, key=len, reverse=True): ESQ1 = ESQ1.replace(a, rep[a])

def lateral(dx, titulo, fijo):
    L = [rf"\begin{{scope}}[xshift={dx}cm]"]
    L.append(rf"\draw[perfil corte] {P(-40,-80)} rectangle {P(40,0)}; \fill[white,draw=black,line width=0.7pt] {P(-33.65,-73.65)} rectangle {P(33.65,-6.35)};")
    L.append(rf"\draw[perfil] {P(-40,0)} rectangle {P(40,165.3)}; \draw[chapa vista] {P(-60,165.3)} rectangle {P(60,178)};")
    L.append(rf"\draw[chapa vista] {P(-46.35,-60)} rectangle {P(-40,90)}; \draw[chapa vista] {P(40,-60)} rectangle {P(46.35,90)};")
    L.append(rf"\draw[sg/fina] {P(-90,178)} -- {P(90,178)};")
    if fijo:
        L.append(rf"\draw[sg/visible,fill=white] {P(0,225)} circle ({11*k:.3f}); \fill[sgFuerza!60,draw=black] {P(0,225)} circle ({10*k:.3f}); \node[rotulo pieza,anchor=west] at {P(52,250)} {{M20 pretensado, agujero $\varnothing$22}};")
    else:
        L.append(rf"\draw[sg/visible,fill=white] {P(-25,214)} rectangle {P(25,236)}; \node[rotulo pieza,anchor=west] at {P(52,250)} {{ovalado 22$\times$50}};")
    L.append(rf"\draw[fuerza] {P(-150,225)} -- {P(-62,225)} node[rotulo,sgFuerza,pos=0,above right] {{$H$}};")
    L.append(rf"\node[rotulo pieza,anchor=north] at {P(0,-95)} {{transversal (corte)}};")
    L.append(rf"\coordinate (q0) at {P(60,0)}; \coordinate (q1) at {P(60,90)}; \coordinate (q2) at {P(60,-60)}; \coordinate (q3) at {P(60,225)};")
    L.append(r"\sgcota{q0}{q1}{-1.3}{90} \sgcota{q2}{q0}{-1.3}{60} \sgcota{q0}{q3}{-2.5}{$e_H=225$}")
    L.append(rf"\node[font=\small\bfseries] at {P(0,330)} {{{titulo}}};")
    L.append(r"\end{scope}")
    return "\n".join(L)
ESQ2 = "\\begin{tikzpicture}[font=\\footnotesize]\n" + lateral(0, "Apoyo deslizante", False) + "\n" + lateral(9.0, "Apoyo fijo", True) + "\n\\end{tikzpicture}"

X = CG['x']; kx = 0.00058
def planta(dy, titulo, fijos, Htxt):
    L = [rf"\begin{{scope}}[yshift={dy}cm]", rf"\draw[sg/visible,fill=sgChapa!40] ({-10313*kx:.2f},-0.75) rectangle ({10313*kx:.2f},0.75);",
         rf"\draw[eje gris] (0,-1.0) -- (0,1.0); \node[rotulo,anchor=south] at (0,1.0) {{junta central}};"]
    for p, x in X.items():
        for z in (-0.4, 0.4):
            pass
    zs = {}
    for p, x in X.items():
        zs.setdefault(round(x), []).append(p)
    for x in sorted(zs):
        for z in (-0.4, 0.4):
            if any(f in zs[x] for f in fijos):
                L.append(rf"\fill[sgReac] ({x*kx-0.09:.2f},{z-0.09}) rectangle ({x*kx+0.09:.2f},{z+0.09});")
            else:
                L.append(rf"\draw[sg/visible,fill=white] ({x*kx:.2f},{z}) circle (0.07);")
    L.append(rf"\node[font=\small\bfseries,anchor=east] at ({-10313*kx-0.3:.2f},0) {{{titulo}}};")
    L.append(rf"\node[rotulo,anchor=west] at ({10313*kx+0.3:.2f},0) {{{Htxt}}};")
    L.append(r"\end{scope}")
    return "\n".join(L)
ESQ3 = ("\\begin{tikzpicture}[font=\\footnotesize]\n" +
        planta(1.4, "HOY", ("M306", "M308"), f"$H={fm(CG['punta_control']['H'],1)}\\kN$") + "\n" +
        planta(-1.4, "PROPUESTA", tuple(CG['fijos']), f"$H={fm(fj['H'],1)}\\kN$") +
        "\n\\draw[cota] (" + f"{-10313*kx:.2f}" + ",-2.6) -- node[txtcota] {20\\,626 (RISA)} (" + f"{10313*kx:.2f}" + ",-2.6);\n\\end{tikzpicture}")

CV = json.load(open(HERE.parents[1] / 'fatiga-barras' / 'rev-8' / 'curvas_iso5049_t20_t21.json'))
def curva(key): return " ".join(f"({a},{b})" for a, b in zip(CV['kappa'], CV[key]))
pts = "\n".join(rf"\addplot[sg punto lleno] coordinates {{({c['kappa']:.3f},{abs(c['smax']):.1f})}}; \node[font=\scriptsize,anchor=south west,fill=white,inner sep=1pt] at (axis cs:{c['kappa']:.3f},{abs(c['smax']):.1f}) {{{c['id']} ({c['curva']})}};"
                for c in C if 'kappa' in c and 'control' not in c['grupo'] and c['id'] != 'F2')
PLOT = (r"\begin{tikzpicture}\begin{axis}[sg plot,width=12.5cm,height=7cm,xmin=-1,xmax=1,ymin=0,ymax=170,ymode=normal,xlabel={$\kappa=\sigma_{min}/\sigma_{max}$},ylabel={$\sigma_D$ [MPa]},legend pos=north west]" "\n"
        rf"\addplot[sg curva] coordinates {{{curva('C_t_K3')}}}; \addlegendentry{{K3, clase C (t.21)}}" "\n"
        rf"\addplot[sg curva2] coordinates {{{curva('C_t_K4')}}}; \addlegendentry{{K4, clase C (t.21)}}" "\n"
        + pts + "\n\\end{axis}\\end{tikzpicture}")

# ------------------------------------------------------------------ textos
P_ = dict(titulo='Unión cinta–puente (apoyos de la cinta)', subtitulo='Puente recuperador de Scrapper · opción R2 · cargas RISA V19 · fijos en el centro',
          titulo_corto='Unión cinta–puente (V19)', rev='3', fecha='9 de diciembre de 2026',
          norma_base='ISO 5049-1:1994 (tensiones admisibles)', normas_compl='CIRSOC 302-2005 (cap.\\ 8), IRAM-IAS U 500-503:2012',
          origen_cargas='RISA-3D V19 integrado, 14 corridas (datos-risa/V19)', origen_geometria='STEP 10.03 (7 dic), CAD de la unión, STEP FLB Rev.~L',
          scripts='\\texttt{cargas\\_rev3.py}, \\texttt{calc\\_rev3.py}, \\texttt{memoria\\_rev3.py}',
          objeto=('Verificar la unión entre la cinta (UPN 140) y el puente (transversal TS 80×80×6,35) en los 22 apoyos, a resistencia (ISO 5049-1 §5 y §6; '
                  'pared del tubo por CIRSOC 302-2005 cap.~8) y a fatiga (ISO 5049-1 §7), con las 14 corridas de RISA V19. Son 20 apoyos deslizantes '
                  '(M20 10.9 sin pretensar en agujero ovalado) y 2 fijos (M20 10.9 pretensado). \\textbf{Desde esta revisión los 2 fijos están en el centro del puente} '
                  '($x=-63$, postes M646 y M648), decisión de F.~Allegri del 9 dic.'),
          fuera_alcance='la cinta (proveedor), salvo el alma de su UPN bajo el contacto; los nudos del puente (memorias de nudos); el control con IDEA StatiCa, que se corre aparte en la PC del responsable.',
          recomendacion=(f"La unión verifica con las cargas V19 y los fijos en el centro: estática {pct(Us)} ({cs['id']}), fatiga {pct(Uf)} en clase C ({cf['id']}, {tx(cf['titulo'])}); "
                         f"el control de fatiga con rozamiento llega a {pct(Uc)}. Llevar a planos: los 2 apoyos fijos en M646 y M648 con caras sin pintura; extremos de los filetes de las cubrejuntas en calidad especial (ISO 5049-1 t.18, caso 345)."))
B = {}
B['CASOS'] = [fila('Deslizantes (20)', 'M20 10.9 sin pretensar, ovalado 22×50, arandela-placa 8'), fila('Fijos (2)', 'M20 10.9 pretensado, en el centro (M646, M648)'),
              fila('Común', 'poste 80×80×6,35, 2 cartelas, 2 cubrejuntas 50×150'), fila('', 'asiento y chapa vertical ½″')]
B['RESUMEN_PORTADA'] = [fila('Verificación estática (máximo)', pct(Us), estado(Us)), fila('Fatiga, clase C (máximo)', pct(Uf), estado(Uf)),
                        fila('Fatiga con rozamiento (control)', pct(Uc), estado(Uc))]
B['REVISIONES'] = [fila('0', '5 dic 2026', 'Primera emisión (cargas RISA del 30/11, envolvente única).'),
                   fila('1', '7 dic 2026', 'Cubrejunta 50×150 en los 22 apoyos; contacto repartido; correcciones de la revisión independiente.'),
                   fila('2', '8 dic 2026', 'Cargas RISA V19 separadas en fijos y deslizantes; fatiga en clase B.'),
                   fila('3', P_['fecha'], 'Fijos al centro ($x=-63$). Rozamiento según ISO §3.2.5 a): $\\mu=0{,}25$, solo en el caso II; en fatiga, control. '
                        'Pared del tubo por CIRSOC 302 cap.~8 (antes CIDECT, fuera por D-29). Fatiga en clase C con el ciclo real de cada apoyo ($\\kappa$ de V19; '
                        'la Rev.~2 suponía $\\kappa=0$). Tabla de factores. Cargas leídas directamente de las 14 corridas del repo.')]
B['TABLA_NORMAS'] = [fila('ISO 5049-1:1994', '§3.2.5 a) y tabla 4 (rozamiento); §5.3, §5.4, t.6–t.8; §6.1–6.3, t.9–t.14; §7.1, §7.2.1–7.2.4, t.18 (342, 345, 449, 452), t.21 y t.24; t.7, t.14–t.16', 'Rige. Leída en la sesión del 9 dic (.md e imágenes de página)'),
                     fila('CIRSOC 302-2005', 'cap.~8: 8.1 b) ec.~8.1.3 y 8.1.4; 8.2 b) ec.~8.2.2 (fuerzas concentradas sobre tubos)', 'Leída en la sesión (decisión del 9 dic)'),
                     fila('IRAM-IAS U 500-503:2012', 't.1: F-24, $R_e=235\\MPa$ ($e\\le16$)', 'En el proyecto'),
                     fila('AISC 360-22', 'J3.2: espesor de arandela-placa sobre ovalado largo', 'Fuente secundaria (S-027)')]
B['INTERPRETACIONES'] = ['\\item Retención R2: M20 sin pretensar en agujero ovalado, t.11 con la fila 5.6 como cota de la 10.9. — Estado: aprobada (I18-1, 4 dic).',
                         '\\item Contacto alma–chapa vertical repartido en 214 × 85. — Estado: aprobada (7 dic).',
                         '\\item Rozamiento: ISO §3.2.5 a) al pie de la letra ($\\mu=0{,}25$, carga adicional, solo caso II, tabla 4); en fatiga (§7.1, caso I) solo como control rotulado. — Estado: aprobada (9 dic).',
                         '\\item Fuerza longitudinal de la cinta: V19 tiene la cinta fija en la punta; la $\\Sigma F_x$ de cada línea se pasa entera al fijo nuevo de esa línea (no hay corridas nuevas). — Estado: \\conf.']
B['TABLA_DATOS'] = [fila('Acero de chapas y tubos (F-24)', '$R_p=235\\MPa$', 'IRAM-IAS U 500-503 t.1'),
                    fila('Poste y transversal 80×80×6,35', '$A=1769\\mmc$, $I=1{,}550\\cdot10^6\\,\\mathrm{mm^4}$', 'Numérico, $r_{ext}=2t$ (S18-1)'),
                    fila('UPN 140 (cinta)', '$h=140$, $b=60$, $t_w=7$', 'STEP FLB Rev.~L'),
                    fila('Alturas sobre la cara del transversal', 'poste 165,3; asiento 178; $e_F=225{,}5$; $e_H=225$', 'STEP 10.03 y CAD de la unión'),
                    fila('Rozamiento acero–acero', '$\\mu=0{,}25$', 'ISO 5049-1 §3.2.5 a)'),
                    fila('Compresión del transversal bajo los postes', f"$f\\le{fm(D['f_ts'],1)}\\MPa$ ($\\times\\nu$)", 'RISA V19 (\\texttt{tension\\_ts.py})'),
                    fila('Curvas de fatiga', 't.21 (C): K3, K4; t.24 (C): $\\tau_D(-1)=57$ / $67\\MPa$', 'Digitalizadas (S-R3-1, S-R3-2)')]
fac = r"""\begin{table}[H]\centering\small\caption{Factores usados en cada verificación (no hay doble $\nu$).}
\begin{tabularx}{\linewidth}{@{}p{3.6cm}p{4.2cm}X@{}}\toprule
Verificación & Cargas & Resistencia\\\midrule
ISO 5049-1 §5 y §6 & combinaciones de RISA, que ya traen $\nu$ (I: 1,5; II: 1,33; III: 1,2) & $R_p=\sigma_a\,\nu$ (§5.3), o $\sigma_w\nu$, $\tau\nu$ de t.10 y t.11 con el $\nu$ del caso: equivale a $\sigma\le\sigma_a$ con cargas sin $\nu$\\
CIRSOC 302-2005 cap.~8 & las mismas ($\times\nu$) & $\phi R_n$ ($\phi=0{,}95$ fluencia, $0{,}70$ pandeo; tubo con costura: el menor de 8.1 b), lado seguro). Criterio del subproyecto: doble seguridad, declarada\\
ISO 5049-1 §6.3 (bulón fijo) & $H\times\nu$ & $T_a$ de t.14, que ya incluye $\nu_T$: doble seguridad, cota\\
ISO 5049-1 §7 (fatiga) & caso I $\div1{,}5$ (sin $\nu$) & $\sigma_D(\kappa)$ de t.21 / t.24, clase C\\
Chequeo LRFD de RISA & — & no se usa\\\bottomrule
\end{tabularx}\end{table}"""
car = r"""\begin{table}[H]\centering\small\caption{Fuerzas por apoyo [kN]. Estática: envolvente de las 14 corridas, LC 8–68 ($\times\nu$); levantamiento con LC 8–93. Fatiga: caso I $\div1{,}5$.}
\begin{tabular}{@{}lrrrrr@{}}\toprule
Apoyo & $F_v$ & $F_t$ & $H$ (caso II) & Levantamiento & $F_x$ fatiga\\\midrule
""" + fila('Deslizante (20)', fm(ds['Fv'], 2), fm(ds['Ft'], 2), fm(ds['H'], 2), fm(ds['up'], 2), '—') + "\n" + \
    fila('Fijo (M646, M648)', fm(fj['Fv'], 2), fm(fj['Ft'], 2), fm(fj['H'], 2), fm(fj['up'], 2), '$\\pm$' + fm(fj['Fx_I'], 2)) + r"""
\bottomrule\end{tabular}\end{table}"""
body = r"""
% =====================================================================
\section{Cargas}
% =====================================================================
\subsection{Origen y factores}
Fuerza que cada apoyo hace sobre la cinta: suma, en el nudo superior, de las fuerzas de extremo del poste y del saliente de RISA, llevada a ejes globales ($X$ largo del puente, $Y$ vertical, $Z$ transversal). Se leen directamente las 14 corridas V19 (7 posiciones del carro $\times$ contrapeso de 27,5 y 40\,kN).
""" + fac + r"""
\subsection{Rozamiento y posición de los fijos}
\textbf{Norma.} ISO 5049-1 §3.2.5 a): «for structural parts with sliding friction: $\mu=0{,}25$». Es carga adicional (§3.2) y, según la tabla~4, entra solo en el caso II. La fatiga se verifica con las fuerzas del caso I (§7.1), así que el rozamiento no entra en la fatiga exigida; se agrega como control.

\textbf{Cinemática (V19).} Los desplazamientos de nudos de V19 (\texttt{slip\_v19.py}, LC~8 y 94 desde el estado descargado) muestran que la cinta desliza respecto del puente en los deslizantes (hasta 1,85\,mm en servicio, LC~94). Con el fijo en la punta, el fijo junta el rozamiento de toda su línea. Con el fijo en el centro, las dos mitades deslizan en general en sentidos opuestos, pero no está demostrado para todos los cambios de posición del carro (la revisión independiente encontró casos en que una mitad casi no desliza). Por eso se toma la cota: el fijo recibe entero el rozamiento de la mitad que más carga, sin descontar la otra.
\[H_{fijo}=\max\Bigl(\sum_{x_i<x_{fijo}}\mu\,N_i;\ \sum_{x_i>x_{fijo}}\mu\,N_i\Bigr)+\Bigl|\sum_{\text{línea}}F_x\Bigr|,\qquad N_i=\max(F_{v,i},0)+|F_{t,i}|.\]
$\Sigma F_x$: fuerza longitudinal total que RISA da a la línea de la cinta (inercias); en V19 la toma el poste de la punta, y acá se pasa entera al fijo nuevo de la línea (interpretación~4). Con la misma regla, en la punta el fijo tomaría $H=""" + fm(CG['punta_control']['H'], 1) + r"""\kN$; en el centro, $""" + fm(fj['H'], 2) + r"""\kN$.
\begin{figure}[H]\centering
\resizebox{\linewidth}{!}{""" + ESQ3 + r"""}
\caption{Planta esquemática del puente con los 22 apoyos de la cinta (2 líneas). HOY: fijos en la punta (M306, M308). PROPUESTA: fijos en el centro, $x=-63$ (M646, M648). Cuadrado lleno: fijo; círculo: deslizante. Posiciones de RISA (el STEP está 56\,mm más afuera en la junta).}
\end{figure}
\subsection{Cargas por apoyo}
""" + car + r"""
\begin{figure}[H]\centering
\resizebox{\linewidth}{!}{""" + ESQ1 + r"""}
\caption{Corte transversal del apoyo, vista según el eje del puente (cotas en mm desde la cara superior del transversal). Piezas de la unión en vista; la UPN de la cinta en corte.}
\end{figure}
\begin{figure}[H]\centering
\resizebox{\linewidth}{!}{""" + ESQ2 + r"""}
\caption{Vista lateral: transversal en corte, poste, cubrejuntas 50×150 (90 sobre el poste, 60 sobre el transversal) y rozamiento $H$ a la altura del bulón.}
\end{figure}

% =====================================================================
\section{Verificación estática}
% =====================================================================
""" + "\n".join(f"\\subsection{{{tx(g)}}}\n" + "\n".join(bloque(c) for c in est_ if c['grupo'] == g) for g in dict.fromkeys(c['grupo'] for c in est_)) + r"""

% =====================================================================
\section{Verificación a fatiga}
% =====================================================================
\textbf{Clase.} ISO 5049-1 §7.2.1 clasifica cada pieza por sus ciclos: A de $2\cdot10^4$ a $2\cdot10^5$, B de $2\cdot10^5$ a $6\cdot10^5$, C más de $6\cdot10^5$. Con un frente de 1\,m hay $5{,}2\cdot10^5$ barridas del carro (clase B, cerca del límite) y $1{,}3\cdot10^7$ entradas del puente a la pila (clase C). Esta memoria verifica todo en \textbf{clase C}, que cubre las dos familias y no depende de la altura del frente; la clase B se informa como referencia.

\textbf{Ciclo.} §7.2.2: $\kappa=\sigma_{min}/\sigma_{max}$. Para cada apoyo y cada contrapeso se toman las 7 posiciones del carro con las 10 combinaciones del caso I ($\div1{,}5$): $\sigma_{max}$ es el extremo de mayor valor absoluto y $\kappa$ el otro extremo dividido por él. Gobierna el peor apoyo. §7.2.3: se supone $\sigma_{max}$ en todos los ciclos.

\textbf{Detalles (t.18, leída sobre las imágenes de página).} 345 (K3): cubrejuntas a los dos lados del poste, con los extremos de los filetes en calidad especial; si no se garantiza la calidad especial, rige el 449 (K4). 342 (K3): punta de la cartela. 452 (K4): chapa vertical y asiento (doble filete con flexión y corte). Corte: t.24, curva de soldadura.

\textbf{Curva de tracción.} Las tablas 21 y 24 se usan también cuando $\sigma_{max}$ es de compresión (F2c, F4, F10): del lado seguro, declarado. \textbf{P-Delta.} Las corridas V19 tienen P-Delta; dividir por 1,5 es aproximado y del lado seguro (el efecto de segundo orden baja con la carga).

\begin{figure}[H]\centering
""" + PLOT + r"""
\caption{Tabla 21 (clase C, Fe 360, tracción) con el punto que gobierna cada verificación.}
\end{figure}
""" + "\n".join(bloque(c) for c in C if c['tipo'] == 'fatiga' and 'control' not in c['grupo']) + r"""
\subsection{Control con rozamiento (no exigido por §7.1)}
""" + "\n".join(bloque(c) for c in ctl_) + "\n"
B['TABLA_RESUMEN'] = [fila(c['id'], f"{tx(c['titulo'])}: uso {pct(c['U'])}", estado(c['U'])) for c in C if c['U'] > 0]
B['PENDIENTES'] = ['\\item \\textbf{Decisión del responsable:} levantamiento y empuje lateral alternados en los deslizantes M647, M649, M290 y M298 (caso I). El M20 sin pretensar no se admite en fatiga (ISO §6.2.2): F8 queda abierto hasta definir el detalle.',
                   '\\item \\textbf{Decisión del responsable:} criterio del rozamiento en el fijo del centro (esta revisión usa la cota de una mitad).',
                   '\\item Control con IDEA StatiCa del apoyo fijo y de un deslizante (PC del responsable; cargas de esta memoria).',
                   '\\item Medir en el STEP el espacio para tubo y torquímetro en la tuerca del M20 dentro de la U.',
                   '\\item Notas de plano: fijos en M646 y M648 con caras sin pintura y apriete controlado; filetes de cubrejuntas y cartelas en calidad especial (K3).',
                   '\\item Revisión del responsable.']
B['SCRIPTS'] = ['\\item \\texttt{cargas\\_rev3.py}: fuerzas por apoyo de las 14 corridas (\\texttt{cargas\\_rev3.json}).',
                '\\item \\texttt{slip\\_v19.py}: deslizamiento cinta–puente por apoyo.', '\\item \\texttt{tension\\_ts.py}: compresión del transversal bajo cada poste.',
                '\\item \\texttt{calc\\_rev3.py}: verificaciones (\\texttt{checks.json}).', '\\item \\texttt{memoria\\_rev3.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados con su fuente (RISA V19 del repo; geometría de la Rev.~2, del STEP)', 'Hecho'),
                  fila('Cláusulas leídas y aplicadas en la sesión: ISO §3.2.5, t.4, §5.3, §5.4, t.6–t.8, §6.1–6.3, t.10–t.16, §7, t.18, t.24; CIRSOC 302 cap.~8', 'Hecho'),
                  fila('Unidades', 'Hecho'), fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho'),
                  fila('Revisión independiente (agente revisor, 9 dic): observaciones aplicadas, salvo 2 que decide el responsable (Pendientes)', 'Hecho'),
                  fila('Registro de supuestos', 'Hecho')]
B['TABLA_DESCARTES'] = [fila('Fijos en la punta (M306, M308)', f"Rozamiento acumulado {fm(CG['punta_control']['H'],1)} kN en el fijo (caso II). Decisión del 9 dic."),
                        fila('4 fijos, un par por mitad', 'Traba la cinta continua entre los pares; fuerzas dependientes de rigideces a suponer.')]
SUP = [dict(id='S-027', dato='Espesor de arandela-placa', valor='8 mm (≥ 5/16″)', fuente='AISC 360-22 J3.2 (fuente secundaria)', impacto='S14', estado='a verificar'),
       dict(id='S-033', dato='Estructura de los reportes de RISA (bloques y columnas)', valor='Inferida y controlada por equilibrio', fuente='Hilo de fatiga de barras', impacto='Todas las cargas', estado='a verificar'),
       dict(id='S-R3-1', dato='Curvas σD de la t.21 digitalizadas (ver S-025)', valor='±2 MPa (Rev. 8 de fatiga de barras)', fuente='ISO 5049-1 t.21', impacto='F6: 0,91 (hasta 0,99)', estado='a verificar'),
       dict(id='S-R3-2', dato='τD de la t.24 en κ = −1', valor='57 (soldadura) / 67 (metal base) MPa', fuente='Lectura de la imagen de página (59 / 69,5)', impacto='F3, F9', estado='a verificar'),
       dict(id='S-R3-3', dato='Fuerza longitudinal de la cinta en el fijo nuevo', valor='ΣFx de la línea (V19, fijo en la punta)', fuente='Interpretación 4', impacto='S1, S15, F1, F3, F9', estado='a verificar'),
       dict(id='S-R3-4', dato='Material de la UPN 140 de la cinta (proveedor)', valor='F-24, 235 MPa', fuente='Sin dato del proveedor', impacto='S16', estado='a verificar')]
for s in SUP:
    for kk in ('dato', 'valor', 'fuente', 'impacto'): s[kk] = tx(s[kk])
build(str(HERE), 'memoria-union-cinta-puente-rev3', P_, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=True, REFERENCIAS=False), SUP,
      extra_preamble=r'\usepackage{shigley-tikz}')
