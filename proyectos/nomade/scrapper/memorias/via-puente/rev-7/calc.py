"""Memoria de la vía del puente (riel A75 sobre durmientes cortos de hormigón) con RISA V22. Formato C (D-89).
Resultados del modelo: via_v22.json (via_v22.py + via_fe.py, D-TR8). Uso: python3 via_v22.py; python3 calc.py"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
from fc import fm, paso, chequeo, al, portada, documento
R = json.load(open(HERE / 'via_v22.json')); D1, D2 = R['D1'], R['D2']
FT, PADM, LIM_T, LIM_R = 1.008, 196.2, 0.80, 0.70          # reparto transversal; tosca [kPa]; criterios D-41 y riel
RM = 880 - 20; RE = 0.6 * RM; W = 88.41                    # DIN 536-1 t.3, 4.2 y 4.5; W_x [cm3]
q = lambda d: d['qI'] * FT; qs = lambda d: d['qS'] * FT
CT, CR = LIM_T * PADM, LIM_R * RE
CH = [('Tosca bajo el durmiente, cada 350 mm (D1)', q(D1), CT, 'kPa'), ('Riel A75, flexión, cada 350 mm (D1)', D1['sig'], CR, 'MPa'),
      ('Tosca bajo el durmiente, cada 300 mm (D2)', q(D2), CT, 'kPa'), ('Riel A75, flexión, cada 300 mm (D2)', D2['sig'], CR, 'MPa')]
U = [a / b for _, a, b, _ in CH]; GOB = max(range(4), key=lambda i: U[i])
assert max(U) < 1 and R['MIN'][0] > 0 and max(q(D1), q(D2)) >= max(qs(D1), qs(D2))
P = lambda c: c[2].replace(' · ', ', ').replace('Piston', 'Pistón') + f", LC {c[3]}"
un = lambda x, u, d=1: "$" + fm(x, d) + r"\,\mathrm{" + u + "}$"
cI, cS, cD = R['casos_CI'], R['casos_S'], R['casos_D']
fil = "".join((r"\textbf{" + n + "}" if i == GOB else n) + f" & {un(a, u)} & {un(b, u)} & {fm(U[i], 2)} & \\okbox\\\\\n" for i, (n, a, b, u) in enumerate(CH))
par = "".join(f"{t} & {k} & {fm(c[0], 1)} & {fm(c[1], 1)} & {P(c)}\\\\\n" for t, cc in ((r'Casos I a III sin $\nu$ (tosca)', cI), ('Servicio (tosca)', cS), (r'Con $\nu$ (riel)', cD))
              for k, c in zip(('mayor suma', 'rueda máxima'), cc))
g = D1['par_M']; cg = cD[g]
ESQ = r"""\begin{tikzpicture}[x=0.034mm,y=0.034mm,font=\scriptsize]
\fill[gray!15] (-300,-420) rectangle (3700,-260); \draw (-300,-260) -- (3700,-260);
""" + "".join(rf"\fill[gray!45] ({x-130},-260) rectangle ({x+130},0); \draw ({x-130},-260) rectangle ({x+130},0);" for x in range(0, 3501, 350)) + r"""
\fill[gray!10] (-300,0) rectangle (3700,85); \draw (-300,0) rectangle (3700,85);
\draw[fill=white] (250,235) circle (150); \draw[fill=white] (3250,235) circle (150);
\draw[red,thick,-stealth] (250,760) -- (250,395) node[midway,right] {$P_1$}; \draw[red,thick,-stealth] (3250,760) -- (3250,395) node[midway,right] {$P_2$};
\draw[|<->|] (250,480) -- node[above] {3000 entre ruedas} (3250,480);
\draw[|<->|] (1400,-520) -- node[below] {$s$} (1750,-520); \draw[|<->|] (2320,-520) -- node[below] {$B$} (2580,-520);
\node[right] at (3750,40) {riel A75}; \node[right] at (3750,-130) {durmiente}; \node[right] at (3750,-340) {tosca};
\end{tikzpicture}"""
def ver(d, n, i):
    return (chequeo(CH[i][0], 'Casos I a III, sin $\\nu$', un(q(d), 'kPa'), un(CT, 'kPa'), U[i])
      + paso('Presión bajo el durmiente más cargado', al(r"q=c_t\,\frac{R_d}{B\,L}", "q=" + fm(FT, 3) + r"\cdot\frac{" + fm(d['RI'] / 1e3, 2) + r"}{" + fm(d['dim'][1], 2) + r"\cdot" + fm(d['dim'][0], 2) + r"}=\boxed{" + fm(q(d), 1) + r"\,\mathrm{kPa}}\le" + fm(LIM_T, 2) + r"\cdot" + fm(PADM, 1) + "=" + fm(CT, 1) + r"\,\mathrm{kPa}"),
             'Modelo de vía (C-2); Decisión interna D-41', '$R_d$ incluye el peso del durmiente y del riel. Con las combinaciones de servicio da ' + fm(qs(d), 1) + '\\,kPa.')
      + chequeo(CH[i + 1][0], P(cD[d['par_M']]), un(d['sig'], 'MPa'), un(CR, 'MPa'), U[i + 1])
      + paso('Flexión del riel bajo la rueda', al(r"\sigma=\frac{M}{W_x}", r"\sigma=\frac{" + fm(d['M'] / 1e3, 2) + r"\cdot10^{6}}{" + fm(W, 2) + r"\cdot10^{3}}=\boxed{" + fm(d['sig'], 1) + r"\,\mathrm{MPa}}\le" + fm(LIM_R, 2) + r"\,R_e=" + fm(CR, 1) + r"\,\mathrm{MPa}"),
             'DIN 536-1 (sección y material)', 'Con $\\nu$ contra la fluencia sin dividir. Gobierna la tosca blanda ($0{,}5\\,k$).'))
tx = [r"""\section{Objeto, alcance y revisiones}
Se verifica la vía del puente recuperador: el riel A75 de 24\,m y la presión sobre la tosca bajo durmientes cortos de hormigón, con dos separaciones posibles (350 y 300\,mm).

Fuera del alcance: el empuje lateral de las ruedas sobre el riel, armado y flexión del durmiente (Proveedor), fijación del riel al durmiente, fatiga del riel, costos.
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 22 dic 2026 & Emisión\\\bottomrule\end{tabular}\end{center}
\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma & Uso\\\midrule
ISO 5049-1:1994 & Casos de carga y coeficiente $\nu$ de las reacciones del Modelo estructural\\
DIN 536-1 & Riel A75: $W_x$, $I_x$ y masa (tabla de propiedades); resistencia, tabla 3 y §4.2; fluencia, §4.5\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item C-1. Las cargas son los pares de ruedas de un mismo riel, de la misma corrida y combinación. No se mezclan combinaciones.
\item C-2. El riel se modela como viga continua sobre durmientes rígidos que solo trabajan a compresión sobre la tosca (Decisión interna D-TR8). El par recorre la vía cada 50\,mm, a 1\,m o más de cada punta.
\item C-3. La tosca se verifica con las combinaciones de los casos I a III divididas por su $\nu$, contra el 80\,\% de su presión admisible (Decisión interna D-41). El riel, con $\nu$, contra el 70\,\% de la fluencia (Decisión interna).
\item C-4. La norma da la fluencia como el 60\,\% de la resistencia a tracción. Se parte de 880\,MPa y se descuentan los 20\,MPa que la norma admite de menos.
\item C-5. La rigidez de la tosca se recorre entre la mitad y el doble del valor de cálculo, porque no hay ensayo de placa.
\end{itemize}
\section{Datos de entrada}
\begin{center}""" + ESQ + r"""\\[2pt]{\footnotesize Vista lateral de la vía con las dos ruedas de una testera (mm). Separación dibujada: 350.}\end{center}
\begin{center}\small\begin{tabular}{@{}llrrl@{}}\toprule Uso & Criterio & $P_1$ (kN) & $P_2$ (kN) & Corrida y combinación\\\midrule
""" + par + r"""\bottomrule\end{tabular}\\[2pt]{\footnotesize Modelo estructural RISA V22, 14 corridas (7 posiciones del carro, variantes Tensores y Pistón).}\end{center}
\section{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$P_1$, $P_2$ & Cargas de las dos ruedas de una testera & kN & Modelo estructural\\
$L\times B$ & Apoyo del durmiente & 1080 × 260\,mm & Decisión interna\\
$H$ & Alto del durmiente: D1 / D2 & 260 / 220\,mm & Decisión interna\\
$s$ & Separación entre durmientes: D1 / D2 & 350 / 300\,mm & Decisión interna D-41\\
$k$ & Módulo de balasto de la tosca & 44,8\,MN/m³ & Supuesto S-009\\
$c_t$ & Reparto transversal bajo el durmiente & 1,008 & Modelo de vía\\
$R_d$ & Fuerza del durmiente más cargado & kN & Modelo de vía\\
$q_{adm}$ & Presión admisible de la tosca (2\,kg/cm²) & 196,2\,kPa & Decisión interna\\
$M$ & Momento máximo del riel & kN·m & Modelo de vía\\
$W_x$ & Módulo resistente del A75 & 88,41\,cm³ & Norma (DIN 536-1)\\
$R_e$ & Fluencia del riel, $0{,}6\,(880-20)$ & """ + fm(RE, 0) + r"""\,MPa & Norma (DIN 536-1 §4.2, §4.5)\\
\bottomrule\end{tabularx}\end{center}
\section{Resumen de verificaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X r r r c@{}}\toprule Verificación & Demanda & Capacidad & DCR & \\\midrule
""" + fil + r"""\bottomrule\end{tabularx}\end{center}
Las dos separaciones verifican. La mayor (350\,mm) usa menos durmientes. Ninguna rueda del puente se levanta: la menor reacción es """ + fm(R['MIN'][0], 1) + r"""\,kN hacia abajo (""" + P((0, 0, R['MIN'][1], R['MIN'][3])) + r"""), así que no hay tiro sobre la vía.
\section{Verificaciones con durmientes cada 350 mm (D1)}
""", ver(D1, 'D1', 0), "\\section{Verificaciones con durmientes cada 300 mm (D2)}\n", ver(D2, 'D2', 2), r"""\section{Control del modelo}
Con una sola rueda de 100\,kN el modelo da """ + fm(R['val'] / D1['A'] / 1e3, 1) + r"""\,kPa bajo el durmiente, sin contar su peso, contra 130,5\,kPa del análisis por elementos finitos de la vía.
\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item S-008 (Supuesto): peso del hormigón, 2400\,kg/m³.
\item S-009 (Supuesto): módulo de balasto de la tosca, sin ensayo de placa; cubierto con el rango de C-5.
\item Certificado del riel A75 con resistencia de 880\,MPa (Proveedor).
\item Distancia entre ruedas de la testera: 2594\,mm en el CAD, que es la que vale (Decisión interna D-TR67); las cargas de rueda salen del Modelo estructural con 3000\,mm. Con 2594\,mm la vía trabaja apenas menos (riel 321\,MPa, tosca 138\,kPa): el resultado no cambia.
\end{itemize}
"""]
porta = portada([(n, u) for (n, *_), u in zip(CH, U)], GOB, [('Cargas', 'ISO 5049-1:1994, RISA V22'), ('Riel', 'DIN 536-1')], 'memorias/via-puente/rev-7/calc.py',
                'S-008 (hormigón), S-009 (rigidez de la tosca). Falta confirmar la distancia entre ruedas.')
vals = dict(titulo='Vía del puente', subtitulo='Scrapper · riel A75 sobre durmientes cortos de hormigón', titulo_corto='Vía del puente', rev='0', fecha='22 de diciembre de 2026')
rc, err, ovf = documento(HERE, 'memoria-via-puente', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf, [round(u, 2) for u in U])
