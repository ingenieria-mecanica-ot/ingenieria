"""Memoria de la vía del puente (riel A75 sobre durmientes cortos de hormigón) con RISA V28 Pistón. Formato C.
El riel se calcula como viga sobre apoyo elástico con las fórmulas cerradas de Roark (via_cc.py). Uso: python3 calc.py"""
import json, sys, subprocess
from math import pi, exp, cos, sin
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[5]
SK = REPO / 'plugin/skills/memoria-calculo'; sys.path.insert(0, str(SK))
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
import fc, esquemas as es
from fc import fm, paso, chequeo, al, portada, documento
from via_cc import beta, infinita, extremo, E_AC, I_R

# ---------------- cargas: pares de ruedas de un mismo riel, misma corrida y combinación (C-1)
PJ = json.load(open(HERE.parents[1] / '_cargas-v28/puente.json'))
def pares(f):
    return [(v['R'][a][l][1], v['R'][b][l][1], p, int(l)) for p, v in PJ.items() for a, b in (('N2', 'N392'), ('N1', 'N393')) for l in v['R'][a] if f(int(l))]
NU = lambda l: 1.5 if l < 18 else 1.33 if l < 54 or l >= 97 else 1.2 if l < 69 else 1.0      # ISO 5049-1 §5; 69 a 93 (vuelco) sin dividir
dos = lambda c: [max(c, key=lambda t: t[0] + t[1]), max(c, key=lambda t: max(t[:2]))]
cS = dos(pares(lambda l: 94 <= l <= 96))
cI = dos([(a / NU(l), b / NU(l), p, l) for a, b, p, l in pares(lambda l: 8 <= l <= 93 or l >= 97)])
cD = dos(pares(lambda l: 8 <= l <= 68 or l >= 97))
MIN = min((R[1], p, n, int(l)) for p, v in PJ.items() for n, r in v['R'].items() for l, R in r.items())

# ---------------- datos
Q_R = 56.2 * 9.81                    # N/m, riel A75 (DIN 536-1)
K0, KF = 44.8e6, (0.5, 1.0, 2.0)     # N/m3 (S-009) y rango de C-5
D_R, A_EXT = 2.594, 1.0              # m: entre ruedas (D-TR67); distancia mínima de la rueda a la punta del riel (C-2)
DUR = {'D1': (1.08, 0.26, 0.26, 0.35), 'D2': (1.08, 0.26, 0.22, 0.30)}
FT, PADM, LIM_T, LIM_R = 1.008, 196.2, 0.80, 0.70
RM = 880 - 20; RE = 0.6 * RM; WX = 88.41       # DIN 536-1 t.3, 4.2 y 4.5; cm3
CT, CR = LIM_T * PADM, LIM_R * RE
EI = E_AC * I_R

def caso(P1, P2, b, zona):
    """Flecha [m] y momento [N m] bajo la rueda 1, con la rueda 2 a D_R. zona 'i': lejos de las puntas; 'e': rueda 1 a A_EXT de la punta."""
    if zona == 'i': r = [infinita(P1, b, 0), infinita(P2, b, D_R)]
    else: r = [extremo(P1, b, A_EXT, A_EXT), extremo(P2, b, A_EXT + D_R, A_EXT)]
    return r[0][0] + r[1][0], r[0][1] + r[1][1], r

def calcula(d):
    Ld, Bd, Hd, s = DUR[d]; Wd = Bd * Ld * Hd * 2400 * 9.81; A = Bd * Ld; o = dict(dim=DUR[d], A=A, Wd=Wd, s=s)
    def barre(cs, sel):
        best = None
        for kf in KF:
            kl = K0 * kf * A / s; b = beta(kl)
            for ic, c in enumerate(cs):
                for P1, P2 in ((c[0] * 1e3, c[1] * 1e3), (c[1] * 1e3, c[0] * 1e3)):
                    for z in 'ie':
                        y, M, r = caso(P1, P2, b, z); v = sel(y, M, kl)
                        if best is None or v > best['v']: best = dict(v=v, kf=kf, kl=kl, b=b, c=c, P1=P1, P2=P2, z=z, y=y, M=M, r=r)
        return best
    R_d = lambda y, M, kl: kl * s * y + Q_R * s + Wd
    o['T'] = barre(cI, R_d); o['S'] = barre(cS, R_d); o['R'] = barre(cD, lambda y, M, kl: M)
    o['q'] = o['T']['v'] / A / 1e3 * FT; o['qs'] = o['S']['v'] / A / 1e3 * FT; o['sig'] = o['R']['v'] / (WX * 1e-6) / 1e6
    o['n'] = min(pi / (beta(K0 * kf * A / s) * s) for kf in KF)
    # despegue: flecha hacia arriba máxima de una rueda (caso 10, beta x = pi) contra el asiento por peso propio
    t = o['R']; o['up'] = t['P1'] / (8 * EI * t['b']**3) * exp(-pi); o['pp'] = (Q_R + Wd / s) / t['kl']
    return o
D1, D2 = calcula('D1'), calcula('D2')
CH = [('Tosca bajo el durmiente, cada 350 mm (D1)', D1['q'], CT, 'kPa'), ('Riel A75, flexión, cada 350 mm (D1)', D1['sig'], CR, 'MPa'),
      ('Tosca bajo el durmiente, cada 300 mm (D2)', D2['q'], CT, 'kPa'), ('Riel A75, flexión, cada 300 mm (D2)', D2['sig'], CR, 'MPa')]
U = [a / b for _, a, b, _ in CH]; GOB = max(range(4), key=lambda i: U[i])
assert max(U) < 1 and MIN[0] > 0 and D1['q'] >= D1['qs'] and D2['q'] >= D2['qs'] and min(D1['n'], D2['n']) >= 3

P = lambda c: f"combinación {c[3]}, posición «{c[2].split(' · ')[0].capitalize()}»"
un = lambda x, u, d=1: "$" + fm(x, d) + r"\,\mathrm{" + u + "}$"
ZN = {'i': 'lejos de las puntas del riel (tabla 8.6, caso 10)', 'e': 'con la rueda a 1\\,m de la punta del riel (tabla 8.6, caso 1)'}
fil = "".join((r"\textbf{" + n + "}" if i == GOB else n) + f" & {un(a, u)} & {un(b, u)} & {fm(U[i], 2)} & \\okbox\\\\\n" for i, (n, a, b, u) in enumerate(CH))
par = "".join(f"{t} & {k} & {fm(c[0], 1)} & {fm(c[1], 1)} & {P(c)}\\\\\n" for t, cc in ((r'Casos I a III sin $\nu$ y vuelco (tosca)', cI), ('Servicio (tosca)', cS), (r'Con $\nu$ (riel)', cD))
              for k, c in zip(('mayor suma', 'rueda máxima'), cc))

# ---------------- esquemas
def f_dcl():
    e = es.E(13.5, -900, 5200, 'dcl')
    e.rec(-600, 0, 3800, 85)
    for x in range(-350, 3501, 350): e.rec(x - 130, -260, x + 130, 0, f='fill=black!12'); e.fle((x, -520), (x, -275), '', es.Z)
    for x, t in ((700, '$P_1$'), (3294, '$P_2$')): e.cir(x, 235, 150); e.fle((x, 760), (x, 395), t)
    e.cota((700, 85), (3294, 85), '2594 entre ruedas', 1.35).cota((1400, -260), (1750, -260), '$s$', -.55).tex(3850, 42, 'riel A75', 'west').tex(3850, -130, 'durmiente', 'west')
    e.tex(3850, -420, r'reacción de la tosca, $R_d$', 'west', es.Z)
    return '% esq:dcl\n' + e.out()
def f_tosca(d):
    L, B, H, s = [v * 1e3 for v in DUR[d]]; e = es.E(6.0, -900, 900, 'tosca' + d)
    e.rec(-L / 2, 0, L / 2, H, f='fill=black!12').rec(-100, H, 100, H + 85)
    for x in range(-450, 451, 150): e.fle((x, -230), (x, -15), '', es.Z)
    e.fle((0, H + 330), (0, H + 100), '$R_d$').tex(L / 2 + 40, -120, '$q$', 'west', es.Z).cota((-L / 2, 0), (L / 2, 0), f'$L={L:.0f}$', -1.0)
    return e.out()
def f_tension(d):
    e = es.E(7.0, -260, 440, 'tension'); s = d['sig']
    e.pol([(-100, 0), (100, 0), (100, 11), (22.5, 22), (22.5, 50), (37.5, 55), (37.5, 85), (-37.5, 85), (-37.5, 55), (-22.5, 50), (-22.5, 22), (-100, 11)], f='fill=black!12')
    e.linea((230, 0), (230, 85), e='thin').pol([(230, 85), (230 - 60, 85), (230, 45)], e='thin', c=es.Z).pol([(230, 0), (230 + 60, 0), (230, 45)], e='thin', c=es.Z)
    e.tex(165, 95, f'$-{s:.0f}$ MPa', 'south', es.R).tex(295, -8, f'$+{s:.0f}$ MPa', 'north', es.R).tex(0, -8, 'sección del riel (esquemática)', 'north')
    return '% esq:tensiones\n' + e.out()
def f_diag(d):
    t = d['R']; b, P1, P2 = t['b'], t['P1'], t['P2']; xs = [i * 0.05 for i in range(-60, 113)]
    if t['z'] == 'i': f = lambda x: [infinita(P1, b, x), infinita(P2, b, x - D_R)]; x0 = 0
    else: f = lambda x: [extremo(P1, b, A_EXT, x + A_EXT), extremo(P2, b, A_EXT + D_R, x + A_EXT)]; xs = [x for x in xs if x >= -A_EXT]
    M = [(x * 1e3, sum(r[1] for r in f(x)) / 1e3) for x in xs]; Y = [(x * 1e3, -sum(r[0] for r in f(x)) * 1e3) for x in xs]
    return es.diagramas([('$M$', 'kN·m', M), ('$y$', 'mm', Y)], marcas=((0, 'rueda 1'), (D_R * 1e3, 'rueda 2')))

def ver(d, n, i):
    T, Rr, (Ld, Bd, Hd, s) = d['T'], d['R'], d['dim']; kb = lambda t: fm(t['kl'] / 1e6, 2); bb = lambda t: fm(t['b'], 3)
    def yM(t, que):
        j = 0 if que == 'y' else 1; a, c = t['r'][0][j], t['r'][1][j]; k = 1e3 if que == 'y' else 1e-3; u = 'mm' if que == 'y' else 'kN\\,m'
        return fm(a * k, 2) + ('+' if c >= 0 else '-') + fm(abs(c) * k, 2) + r"=\boxed{" + fm((a + c) * k, 2) + r"\,\mathrm{" + u + "}}"
    return (chequeo(CH[i][0], P(T['c']), un(d['q'], 'kPa'), un(CT, 'kPa'), U[i]) + "\\begin{center}" + f_tosca(n) + "\\end{center}\n"
      + paso('Rigidez del apoyo por metro de riel', al(r"k_l=\frac{k\,B\,L}{s}", "k_l=" + r"\frac{" + fm(K0 * T['kf'] / 1e6, 1) + r"\cdot" + fm(Bd, 2) + r"\cdot" + fm(Ld, 2) + "}{" + fm(s, 2) + r"}=\boxed{" + kb(T) + r"\,\mathrm{MN/m^2}}"),
             'Roark 7.ª ed., §8.5', 'Cada durmiente es un resorte de rigidez $k\\,B\\,L$; repartido en su separación da la rigidez continua. Gobierna la tosca rígida ($' + fm(T['kf'], 1) + '\\,k$, C-5).')
      + paso('Constante de la viga sobre apoyo elástico', al(r"\beta=\left(\frac{k_l}{4\,E\,I_x}\right)^{1/4}", r"\beta=\left(\frac{" + kb(T) + r"\cdot10^{6}}{4\cdot" + fm(EI / 1e6, 3) + r"\cdot10^{6}}\right)^{1/4}=\boxed{" + bb(T) + r"\,\mathrm{m^{-1}}}"),
             'Roark 7.ª ed., tabla 8.5 (notación)', 'Relaciona la rigidez del apoyo con la del riel, $E\\,I_x=' + fm(EI / 1e6, 3) + '$\\,MN\\,m².')
      + paso('Flecha del riel bajo la rueda', al(r"y=y(P_1)+y(P_2)", "y=" + yM(T, 'y')),
             'Roark 7.ª ed., tabla 8.6', 'Suma de las flechas que producen las dos ruedas en la sección de la rueda 1, ' + ZN[T['z']] + '. $P_1=' + fm(T['P1'] / 1e3, 1) + '$\\,kN y $P_2=' + fm(T['P2'] / 1e3, 1) + '$\\,kN.')
      + paso('Fuerza del durmiente más cargado', al(r"R_d=k_l\,s\,y+q_r\,s+W_d", "R_d=" + kb(T) + r"\cdot" + fm(s, 2) + r"\cdot" + fm(T['y'] * 1e3, 2) + "+" + fm(Q_R * s / 1e3, 2) + "+" + fm(d['Wd'] / 1e3, 2) + r"=\boxed{" + fm(T['v'] / 1e3, 2) + r"\,\mathrm{kN}}"),
             'Estática', 'El durmiente bajo la rueda toma la reacción del apoyo continuo en su separación, más el peso del riel y el propio.')
      + paso('Presión bajo el durmiente', al(r"q=c_t\,\frac{R_d}{B\,L}", "q=" + fm(FT, 3) + r"\cdot\frac{" + fm(T['v'] / 1e3, 2) + r"}{" + fm(Bd, 2) + r"\cdot" + fm(Ld, 2) + r"}=\boxed{" + fm(d['q'], 1) + r"\,\mathrm{kPa}}\le" + fm(LIM_T, 2) + r"\cdot" + fm(PADM, 1) + "=" + fm(CT, 1) + r"\,\mathrm{kPa}"),
             'Decisión interna D-41', 'Con las combinaciones de servicio da ' + fm(d['qs'], 1) + '\\,kPa.')
      + chequeo(CH[i + 1][0], P(Rr['c']), un(d['sig'], 'MPa'), un(CR, 'MPa'), U[i + 1]) + "\\begin{center}\n" + f_diag(d) + "\\\\[2pt]{\\footnotesize Momento y flecha del riel (mm desde la rueda 1). Momento positivo: comprime la cabeza.}\\end{center}\n"
      + paso('Constante de la viga con la tosca blanda', al(r"\beta=\left(\frac{k_l}{4\,E\,I_x}\right)^{1/4}", r"\beta=\left(\frac{" + kb(Rr) + r"\cdot10^{6}}{4\cdot" + fm(EI / 1e6, 3) + r"\cdot10^{6}}\right)^{1/4}=\boxed{" + bb(Rr) + r"\,\mathrm{m^{-1}}}"),
             'Roark 7.ª ed., tabla 8.5 (notación)', 'Para el riel gobierna la tosca blanda ($' + fm(Rr['kf'], 1) + '\\,k$, C-5): $k_l=' + kb(Rr) + '$\\,MN/m².')
      + paso('Momento del riel bajo la rueda', al(r"M=M(P_1)+M(P_2)", "M=" + yM(Rr, 'M')),
             'Roark 7.ª ed., tabla 8.6', 'Suma de los momentos de las dos ruedas en la sección de la rueda 1, ' + ZN[Rr['z']] + '. $P_1=' + fm(Rr['P1'] / 1e3, 1) + '$\\,kN y $P_2=' + fm(Rr['P2'] / 1e3, 1) + '$\\,kN, con $\\nu$.')
      + "\\begin{center}\n" + f_tension(d) + "\\end{center}\n"
      + paso('Tensión de flexión del riel', al(r"\sigma=\frac{M}{W_x}", r"\sigma=\frac{" + fm(Rr['M'] / 1e3, 2) + r"\cdot10^{6}}{" + fm(WX, 2) + r"\cdot10^{3}}=\boxed{" + fm(d['sig'], 1) + r"\,\mathrm{MPa}}\le" + fm(LIM_R, 2) + r"\,R_e=" + fm(CR, 1) + r"\,\mathrm{MPa}"),
             'DIN 536-1 (sección y material)', 'Con $\\nu$ contra la fluencia sin dividir (C-3).')
      + paso('El riel no se despega de los durmientes', al(r"y_{\uparrow}=\frac{P_1}{8\,E\,I_x\,\beta^{3}}\,e^{-\pi}\le y_{pp}=\frac{q_r+W_d/s}{k_l}", r"y_{\uparrow}=" + fm(d['up'] * 1e3, 3) + r"\,\mathrm{mm}\le y_{pp}=\boxed{" + fm(d['pp'] * 1e3, 3) + r"\,\mathrm{mm}}"),
             'Roark 7.ª ed., tabla 8.6, caso 10', 'La mayor flecha hacia arriba que produce una rueda ($\\beta x=\\pi$) es menor que el asiento por peso del riel y de los durmientes: el apoyo sigue comprimido y las fórmulas valen.'))
assert D1['up'] <= D1['pp'] and D2['up'] <= D2['pp'], (D1['up'], D1['pp'], D2['up'], D2['pp'])

tx = [r"""\section{Objeto, alcance y revisiones}
Se verifica la vía del puente recuperador: el riel A75 de 24\,m y la presión sobre la tosca bajo durmientes cortos de hormigón, con dos separaciones posibles (350 y 300\,mm).

Fuera del alcance: el empuje lateral de las ruedas sobre el riel, armado y flexión del durmiente (Proveedor), fijación del riel al durmiente, fatiga del riel, costos.
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Rev. & Fecha & Alcance\\\midrule 0 & 22 dic 2026 & Emisión\\
1 & 28 dic 2026 & Emisión con cargas del modelo anterior\\ 2 & 30 dic 2026 & Cargas RISA V28\\ 3 & 30 dic 2026 & Riel como viga sobre apoyo elástico\\\bottomrule\end{tabular}\end{center}
\section{Normas y criterios de cálculo}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule Norma o fuente & Uso\\\midrule
ISO 5049-1:1994 & Casos de carga y coeficiente $\nu$ de las reacciones del Modelo estructural\\
DIN 536-1 & Riel A75: $W_x$, $I_x$ y masa (tabla de propiedades); resistencia, tabla 3 y §4.2; fluencia, §4.5\\
Roark's Formulas for Stress and Strain, 7.ª ed. & Viga sobre apoyo elástico: §8.5 y tabla 8.6, casos 1 y 10\\\bottomrule\end{tabularx}\end{center}
\begin{itemize}\itemsep0pt
\item C-1. Las cargas son los pares de ruedas de un mismo riel, de la misma corrida y combinación. No se mezclan combinaciones.
\item C-2. El riel se calcula como viga sobre apoyo elástico continuo. La fuente admite esta solución para apoyos discretos, como los durmientes de un riel, si hay tres o más por semionda de la flecha. Se evalúan dos posiciones del par: lejos de las puntas del riel y con una rueda a 1\,m de la punta, que es su posición extrema.
\item C-3. La tosca se verifica con las combinaciones de los casos I a III divididas por su $\nu$ y con las de vuelco, que no llevan $\nu$ y entran sin dividir (lado seguro), contra el 80\,\% de su presión admisible (Decisión interna D-41). El riel, con $\nu$, contra el 70\,\% de la fluencia (Decisión interna).
\item C-4. La norma da la fluencia como el 60\,\% de la resistencia a tracción. Se parte de 880\,MPa y se descuentan los 20\,MPa que la norma admite de menos.
\item C-5. La rigidez de la tosca se recorre entre la mitad y el doble del valor de cálculo, porque no hay ensayo de placa. Cada verificación usa el valor que más la exige.
\end{itemize}
\section{Datos de entrada}
\begin{center}
""" + f_dcl() + r"""\\[2pt]{\footnotesize Cuerpo libre del riel con las dos ruedas de una testera (mm). Separación dibujada: 350.}\end{center}
\begin{center}\footnotesize\begin{tabular}{@{}llrrl@{}}\toprule Uso & Criterio & $P_1$ (kN) & $P_2$ (kN) & Corrida y combinación\\\midrule
""" + par + r"""\bottomrule\end{tabular}\\[2pt]{\footnotesize Modelo estructural RISA V28 Pistón, 7 corridas (7 posiciones del carro).}\end{center}
\subsection{Nomenclatura}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X r l@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$P_1$, $P_2$ & Cargas de las dos ruedas de una testera & kN & Modelo estructural\\
$L\times B$ & Apoyo del durmiente & 1080 × 260\,mm & Decisión interna\\
$H$ & Alto del durmiente: D1 / D2 & 260 / 220\,mm & Decisión interna\\
$s$ & Separación entre durmientes: D1 / D2 & 350 / 300\,mm & Decisión interna D-41\\
$W_d$ & Peso del durmiente: D1 / D2 & """ + fm(D1['Wd'] / 1e3, 2) + " / " + fm(D2['Wd'] / 1e3, 2) + r"""\,kN & Supuesto S-008\\
$k$ & Módulo de balasto de la tosca & 44.8\,MN/m³ & Supuesto S-009\\
$k_l$ & Rigidez del apoyo por metro de riel & MN/m² & Cálculo\\
$E$ & Módulo elástico del acero & 210\,000\,MPa & Norma\\
$I_x$ & Momento de inercia del A75 & 531\,cm$^4$ & Norma (DIN 536-1)\\
$W_x$ & Módulo resistente del A75 & 88.41\,cm³ & Norma (DIN 536-1)\\
$q_r$ & Peso del riel & """ + fm(Q_R / 1e3, 3) + r"""\,kN/m & Norma (DIN 536-1)\\
$\beta$ & Constante de la viga sobre apoyo elástico & m$^{-1}$ & Cálculo\\
$y$ & Flecha del riel, positiva hacia abajo & mm & Cálculo\\
$c_t$ & Reparto transversal bajo el durmiente & 1.008 & Supuesto S-V01\\
$R_d$ & Fuerza del durmiente más cargado & kN & Cálculo\\
$q_{adm}$ & Presión admisible de la tosca (2\,kg/cm²) & 196.2\,kPa & Decisión interna\\
$M$ & Momento del riel bajo la rueda & kN·m & Cálculo\\
$R_e$ & Fluencia del riel, $0.6\,(880-20)$ & """ + fm(RE, 0) + r"""\,MPa & Norma (DIN 536-1 §4.2, §4.5)\\
\bottomrule\end{tabularx}\end{center}
\section{Resumen de verificaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X r r r c@{}}\toprule Verificación & Demanda & Capacidad & DCR & \\\midrule
""" + fil + r"""\bottomrule\end{tabularx}\end{center}
Las dos separaciones verifican. La mayor (350\,mm) usa menos durmientes. Ninguna rueda del puente se levanta: la menor reacción es """ + fm(MIN[0], 1) + r"""\,kN hacia abajo (""" + P((0, 0, MIN[1], MIN[3])) + r"""), así que no hay tiro sobre la vía.
\section{Demanda}
Cada rueda produce en el riel la flecha y el momento de una carga concentrada sobre una viga con apoyo elástico. Lejos de las puntas vale el caso 10 de la tabla; con la rueda a la distancia $a$ de la punta libre, el caso 1. Los efectos de las dos ruedas se suman.
"""
+ paso('Carga lejos de las puntas del riel', al(r"y=\frac{W}{8\,E\,I_x\,\beta^{3}}\,e^{-\beta x}(\cos\beta x+\sin\beta x)", r"M=\frac{W}{4\,\beta}\,e^{-\beta x}(\cos\beta x-\sin\beta x)\quad\Rightarrow\quad x=0:\; M=\frac{W}{4\,\beta}"),
        'Roark 7.ª ed., tabla 8.6, caso 10', 'Flecha y momento a la distancia $x$ de una carga $W$ en una viga infinita. Bajo la carga son máximos.')
+ paso('Carga cerca de la punta libre del riel', al(r"y=y_A\,F_1+\frac{\theta_A}{2\,\beta}\,F_2\qquad M=2\,E\,I_x\,\beta^{2}\,y_A\,F_3+E\,I_x\,\beta\,\theta_A\,F_4", r"y_A=\frac{W}{E\,I_x\,\beta^{3}}\,A_1\qquad \theta_A=\frac{W}{E\,I_x\,\beta^{2}}\,A_2"),
        'Roark 7.ª ed., tabla 8.6, caso 1', 'Carga a la distancia $a$ de la punta; $x$ se mide desde la punta. $A_1$, $A_2$ y $F_1$ a $F_4$ son las funciones de $\\beta a$ y $\\beta x$ de la tabla; pasada la carga se suman sus términos de carga.')
+ paso('Durmientes por semionda de la flecha', al(r"n=\frac{\pi}{\beta\,s}\ge 3", "n_{D1}=" + fm(D1['n'], 1) + r"\qquad n_{D2}=\boxed{" + fm(D2['n'], 1) + r"}\ge 3"),
       'Roark 7.ª ed., §8.5', 'Condición de la fuente para usar la solución continua con apoyos discretos. Valores con la tosca más rígida ($2\\,k$), que da la semionda más corta.')
+ r"""\section{Verificaciones con durmientes cada 350 mm (D1)}
""", ver(D1, 'D1', 0), "\\section{Verificaciones con durmientes cada 300 mm (D2)}\n", ver(D2, 'D2', 2), r"""
\section{Supuestos y pendientes}\label{sec:sup}
\begin{itemize}\itemsep0pt
\item S-008 (Supuesto): peso del hormigón, 2400\,kg/m³.
\item S-009 (Supuesto): módulo de balasto de la tosca, sin ensayo de placa; cubierto con el rango de C-5.
\item S-V01 (Supuesto): reparto transversal de la presión bajo el durmiente, 1.008; a confirmar con el durmiente del Proveedor.
\item Certificado del riel A75 con resistencia de 880\,MPa (Proveedor).
\end{itemize}
"""]
porta = portada([(n, u) for (n, *_), u in zip(CH, U)], GOB, [('Cargas', 'ISO 5049-1:1994, RISA V28 Pistón'), ('Riel', 'DIN 536-1'), ('Viga sobre apoyo elástico', 'Roark 7.ª ed., §8.5')],
                'memorias/via-puente/rev-9/calc.py', 'S-008 (hormigón), S-009 (rigidez de la tosca), S-V01 (reparto transversal).')
vals = dict(titulo='Vía del puente', subtitulo='Scrapper · riel A75 sobre durmientes cortos de hormigón', titulo_corto='Vía del puente', rev='3', fecha='30 de diciembre de 2026')
fc.CAB = '%% contenido: barra\n' + fc.CAB + es.MACRO
rc, err, ovf = documento(HERE, 'memoria-via-puente', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf, [round(u, 3) for u in U], 'zonas', D1['T']['z'], D1['R']['z'], D2['T']['z'], D2['R']['z'], 'avisos', es.AVISOS[:6])
sys.exit(subprocess.run([sys.executable, str(SK / 'control_memoria.py'), str(HERE / 'memoria-via-puente.tex')]).returncode)
