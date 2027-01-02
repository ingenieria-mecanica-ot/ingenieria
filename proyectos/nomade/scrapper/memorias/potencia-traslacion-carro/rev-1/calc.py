"""Memoria de potencia de traslación del carro: 2 motorreductores Lentax KL2 con freno en el riel z = +750 (D-TR60, D-CR34). RISA V28 Pistón, sin ν.
Criterios: D-TR11, D-TR12, D-TR17, D-TR18, D-TR22 y D-CR58 (giro). Leídos: ISO 5049-1 §3.1.7, §3.2.5 b), §3.3.4, §5.3 (14 dic 2026);
FEM 2.131 2-2.3.4 (14 dic); Lentax, catálogo 723, tabla de selección pág. 20 y factor de servicio (30 dic).
Uso: python3 calc.py"""
import json, math, subprocess, sys
from math import pi
from pathlib import Path
HERE = Path(__file__).resolve().parent; MEM = HERE.parents[1]; REPO = HERE.parents[5]; SK = REPO / 'plugin/skills/memoria-calculo'
for q in (MEM / '_formatoC', SK): sys.path.insert(0, str(q))
import fc, esquemas as es
from fc import fm, paso, chequeo, al, portada, documento

C = json.load(open(MEM / '_cargas-v28/carro.json')); assert len(C) == 7
NU = lambda lc: 1.5 if lc < 18 else 1.33
B = ('M508', 'M509', 'M510', 'M511'); MAS, MENOS = ('M508', 'M511'), ('M509', 'M510')          # rieles z = +750 y z = −750
TRAS = (14, 15, 42, 43, 44, 45, 121, 122, 123, 124); EXC = (*range(8, 14), *range(18, 42), *range(97, 121))
INV = {42: 44, 44: 42, 43: 45, 45: 43, 121: 123, 123: 121, 122: 124, 124: 122}                 # misma combinación con la oblicuidad invertida
CONF = {'4 ruedas': B, '2 en el riel $z=+750$': MAS, '2 en el riel $z=-750$': MENOS, '1 por riel, eje $x-$': ('M508', 'M509'), '1 por riel, eje $x+$': ('M510', 'M511'),
        '1 por riel, en diagonal': ('M508', 'M510'), '1 por riel, otra diagonal': ('M509', 'M511')}
REC = '2 en el riel $z=+750$'
V, D_R = 20 / 60, 200.; r = D_R / 2e3; MU_T, MU_A, MU_F, ETA = .03, .25, .20, .7; T, BB = 1.5, 2.5
N_M, I_K, N2, M2, FZ, FS, P_N, M_B = 1410., 42.72, 33., 414., 4.00, 1.8, 1.5, 9.5                # Lentax 723, pág. 20 (KL2, 2 HP); freno: D-TR55
IEC = (.37, .55, .75, 1.1, 1.5, 2.2, 3.)
def esf(p, lc):
    e, k = {m: C[p]['E'][m][str(lc)]['I'] for m in B}, NU(lc)
    ob = (e['M509'][1] - C[p]['E']['M509'][str(INV[lc])]['I'][1]) / 2 if lc in INV else 0.
    return dict(p=p, lc=lc, k=k, X={m: e[m][1] / k for m in B}, P={m: e[m][0] / k for m in B}, ob=ob / k)
ST, SE = [esf(p, lc) for p in C for lc in TRAS], [esf(p, lc) for p in C for lc in EXC]
sx, sp = lambda s: abs(sum(s['X'].values())), lambda s: sum(s['P'].values())
F_ = lambda s: sx(s) + MU_T * sp(s)
GT = max(ST, key=F_); F = F_(GT)
def adh(dr):
    s, m = max(((s, m) for s in ST for m in dr), key=lambda q: F_(q[0]) / q[0]['P'][q[1]]); return dict(s, m=m, F=F_(s), f=F_(s) / len(dr), mu=F_(s) / len(dr) / s['P'][m])
def giro(dr):                                                                              # D-CR58, con la parte que ponen los motores de ese riel
    n = sum(m in MENOS for m in dr) / len(dr); H = lambda s: abs(abs(sum(s['X'][m] for m in MENOS) - s['ob']) + MU_T * sum(s['P'][m] for m in MENOS) - F_(s) * n) * T / BB
    s = max(ST, key=H); return dict(s, H=H(s))
def sost(Ps, f): return sum(min(MU_A * max(P, 0), f) for P in Ps)
def fmin(Ps, D):
    if D <= 0: return 0.
    if sost(Ps, 1e9) < D - 1e-9: return math.inf
    lo, hi = 0., 1e3
    for _ in range(60): mid = (lo + hi) / 2; lo, hi = (lo, mid) if sost(Ps, mid) >= D else (mid, hi)
    return hi
def freno(dr):
    """Al excavar cada riel sostiene su fuerza con sus ruedas frenadas; lo que no puede, pasa al otro riel sumado en valor absoluto."""
    out = []
    for s in SE:
        X = [abs(sum(s['X'][m] for m in L)) for L in (MAS, MENOS)]; Ps = [[max(s['P'][m], 0) for m in L if m in dr] for L in (MAS, MENOS)]
        E = [max(0., X[i] - MU_A * sum(Ps[i])) for i in (0, 1)]; k = max((0, 1), key=lambda i: (E[i] == 0, X[i] + E[1 - i])); o = 1 - k
        out.append(dict(s, X2=X, E=E[o], dem=X[k] + E[o], SP=sum(map(sum, Ps)), mu=sum(X) / sum(map(sum, Ps)), f=max(fmin(Ps[k], X[k] + E[o]), fmin(Ps[o], X[o] - E[o]))))
    return max(out, key=lambda q: q['mu']), max(out, key=lambda q: q['f'])
A, HG = adh(MAS), giro(MAS); FB, FF = freno(MAS)
P_LL = F * V; P_MOT = P_LL / 2 / ETA; M_R = F / 2 * r * 1e3; N_R = V * 60 / (pi * D_R / 1e3); I_REF = N_M / N_R; HZ = 50 * N_R / N2
M_F = FF['f'] * r * 1e3; M_FM = M_F / I_K; UA, UE, UP, UZ, UM = A['mu'] / MU_A, FB['mu'] / MU_A, P_MOT / P_N, FS / FZ, M_R / M2
ARR = []
for c, dr in CONF.items():
    a_, (b_, f_) = adh(dr), freno(dr); pm = P_LL / len(dr) / ETA; mf = f_['f'] * r * 1e3
    ARR.append((c, len(dr), a_['mu'], b_['mu'], pm, min(q for q in IEC if q >= pm), mf / I_K, giro(dr)['H'], max(a_['mu'], b_['mu']) <= MU_A))
AC = min(abs(sum(esf(p, 14)['X'].values()) - sum(esf(p, 15)['X'].values())) / 2 / (sp(esf(p, 14)) / 9.81) for p in C)
V1 = P_N / (2 * P_MOT) * 20; MU1 = max(F_(s) / s['P'][m] for s in ST for m in MAS)
assert max(UA, UE, UP, UZ, UM) < 1 and M_FM <= M_B and HZ < 50 and FB is not None
print(f"F {F:.2f} {GT['p']} LC{GT['lc']} | mu {A['mu']:.3f} {A['p']} LC{A['lc']} {A['m']} | exc {FB['mu']:.3f} {FB['p']} LC{FB['lc']} dem {FB['dem']:.2f} | P {P_LL:.2f} {P_MOT:.3f} M {M_R:.0f} freno {M_F:.0f} {M_FM:.2f} | Hg {HG['H']:.2f} LC{HG['lc']} | a {AC:.3f} | {HZ:.1f} Hz | un motor {V1:.1f} m/min mu {MU1:.3f}")
for a in ARR: print(a)

# ---------------- dibujos
X, Y = BB / 2, T / 2
def planta(ancho=5.4, dr=MAS, x0=-2.3, x1=2.3):
    e = es.E(ancho, x0, x1, 'planta')
    for y in (Y, -Y): e.eje((-1.9, y), (1.9, y))
    e.rec(-X, -Y + .13, X, Y - .13, e='thin')
    for m, x, y in (('M508', -X, Y), ('M509', -X, -Y), ('M510', X, -Y), ('M511', X, Y)): e.rec(x - .2, y - .08, x + .2, y + .08, f='fill=' + ('black!70' if m in dr else 'white'))
    return e
def f_datos():
    e = planta(10.5, x0=-2.9, x1=2.9); e.tex(0, Y - .22, 'riel $z=+750$: ruedas motrices', 'north').tex(0, -Y + .22, 'riel $z=-750$: ruedas libres', 'south')
    for m, x, y, a in (('A (M508)', -X, Y, 'south'), ('D (M511)', X, Y, 'south'), ('B (M509)', -X - .05, -Y, 'north east'), ('C (M510)', X + .05, -Y, 'north west')): e.tex(x, y + (.14 if y > 0 else -.14), m, a)
    e.cota((-X, -Y), (X, -Y), '2500', -1.1).cota((X, -Y), (X, Y), '1500', -2.6); return e.out()
def rueda(e, t='riel'):
    e.cir(0, 1, 1).raw(rf'\fill {es.pt((0, 1))} circle (.05);').rer(-1.7, -.35, 1.7, 0, e='thick'); return e
def f_dcl():
    e = rueda(es.E(7.2, -3.3, 3.3, 'dcl')); e.fle((0, 2.9), (0, 2.1), rf"$P={A['P'][A['m']]:.1f}$ kN").fle((-.0, -.95), (0, -.38), rf"$N={A['P'][A['m']]:.1f}$ kN", c=es.Z)
    e.fle((.15, .12), (1.5, .12), c=es.Z).tex(1.55, .12, rf"$F_m={A['f']:.2f}$ kN", 'west', es.Z).fle((-1.2, 1), (-.1, 1), rf"$F_m={A['f']:.2f}$ kN", c=es.R)
    e.mom(0, 1, .55, 60, -60, '', c=es.R).tex(.62, 1.15, rf"$M={A['f'] * r * 1e3:.0f}$ N\,m", 'west', es.R); return '% esq:dcl\n' + e.out()
def f_mu(P, f):
    e = rueda(es.E(4., -1.9, 1.9, 'mu')); e.fle((0, 2.8), (0, 2.1), P).fle((.1, .1), (1.3, .1), c=es.R).tex(1.3, .2, f, 'south', es.R); return e.out()
def f_F():
    e = planta(5.2); e.fle((-.6, .1), (.6, .1)).tex(0, .16, f'$F={F:.2f}$ kN', 'south', es.R); return e.out()
def f_exc():
    e = planta(5.4); a, b = FB['X2']; e.fle((-1.15, .3), (-.65, .3)).tex(-.6, .3, rf'$F^+={a:.2f}$ kN', 'west', es.R).fle((-.65, -.3), (-1.15, -.3)).tex(-.6, -.3, rf'$F^-={b:.2f}$ kN', 'west', es.R); return e.out()
def f_giro():
    e = planta(5.4); e.fle((-.1, -.3), (-.9, -.3)).tex(0, -.3, '$F_x$', 'west', es.R).fle((-.9, .3), (-.1, .3)).tex(0, .3, 'motores', 'west', es.R)
    e.fle((-X - .4, -.3), (-X - .4, .3), c=es.Z).tex(-X - .45, 0, '$H_g$', 'east', es.Z).fle((X + .4, .3), (X + .4, -.3), c=es.Z).tex(X + .45, 0, '$H_g$', 'west', es.Z); return e.out()
def f_cadena(t, k):
    """Motor, reductor y rueda en línea; en rojo, el eslabón del paso."""
    e = es.E(5.0, -.2, 6.2, 'cadena'); c = [es.R if k == i else es.N for i in range(3)]
    e.rec(0, .5, 1.5, 1.5, c=c[0]).tex(.75, 1, 'motor', c=c[0]).linea((1.5, 1), (2, 1)).rec(2, .3, 3.6, 1.7, c=c[1]).tex(2.8, 1, 'KL2', c=c[1]).linea((3.6, 1), (4.4, 1)).cir(5.2, 1, .8, c=c[2]).tex(5.2, 1, 'rueda', c=c[2])
    return e.tex((.0, 2.8, 6.)[k], 1.95, t, ('south west', 'south', 'south east')[k], es.R).out()

# ---------------- texto
box = lambda x: r'\boxed{' + x + '}'; kn = r'\kN'; nm = r'\,\mathrm{N\,m}'; kw = r'\,\mathrm{kW}'
pos = lambda s: s['p'].split(' · ')[0].capitalize().replace('Rueda der - centro izquierdo', 'Rueda der.–centro izq.')
lcn = lambda s: f"combinación {s['lc']}, posición «{pos(s)}»"
filas = [('Adherencia de las ruedas motrices, en marcha', UA), ('Adherencia de las ruedas frenadas, al excavar', UE), ('Potencia de cada motor', UP), ('Par del reductor', UM), ('Factor de servicio del reductor', UZ), ('Freno del motor, al excavar', M_FM / M_B)]
gob = max(range(5), key=lambda i: filas[i][1])   # el freno se pide a medida: no gobierna, es el dato de compra
dem = [(fm(A['mu'], 3), '0.250'), (fm(FB['mu'], 3), '0.250'), (fm(P_MOT, 2) + r'\,kW', '1.50\\,kW'), (fm(M_R, 0) + r'\,N\,m', '414\\,N\\,m'), ('1.80', '4.00'), (fm(M_FM, 2) + r'\,N\,m', fm(M_B, 1) + r'\,N\,m')]
rs = lambda s, L: sum(s['P'][m] for m in L)
tx = r"""%% contenido: union
\section{Objeto y alcance}
Se calcula qué fuerza y qué potencia hacen falta para trasladar el carro del redler, y se verifican los dos motorreductores Lentax KL2 que lo mueven. También se verifica que las ruedas no patinen, ni en marcha ni con el carro frenado mientras el redler excava.

\textbf{Fuera del alcance:} eje, chavetas, rodamientos y soporte del motorreductor (memorias de la testera del carro), rueda y barra (memoria propia) y variador.
\begin{center}\small\begin{tabular}{@{}l l l@{}}\toprule Rev. & Fecha & Alcance de la emisión\\\midrule
0 & 22 dic 2026 & Emisión\\ 1 & 28 dic 2026 & Emisión con cargas RISA V26\\ 2 & 30 dic 2026 & Motorreductor Lentax KL2, giro del carro según D-CR58 y cargas RISA V28\\\bottomrule\end{tabular}\end{center}
\section{Normas y documentos}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule Documento & Uso & Papel\\\midrule
ISO 5049-1:1994 & 3.2.5\,b): resistencia a rodar; 3.3.4: adherencia; 5.3: factores $\nu$ & Rige\\
FEM 2.131 (1997) & 2-2.3.4: adherencia de 0.20 & Control\\
Lentax, catálogo 723 & Línea KL: tabla de selección (pág. 20) y factor de servicio & Fabricante\\
RISA-3D V28 Pistón & Vínculos de rueda M508 a M511, 7 posiciones del carro & Modelo estructural\\\bottomrule\end{tabularx}\end{center}
\section{Datos de entrada}
\begin{center}
""" + f_datos() + r"""\end{center}
{\footnotesize Carro visto desde arriba. Medidas en mm. Negras: ruedas con motorreductor y freno (Decisión interna D-TR60).}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X r l X@{}}\toprule Dato & Valor & Unidad & Origen\\\midrule
Velocidad del carro $v$ & 20 & m/min & Decisión interna D-43\\ Diámetro de rueda $D$ & 200 & mm & CAD (testera propia)\\ Vía & nivelada & -- & Decisión interna D-TR22\\
Resistencia a rodar $\mu_t$ & 0.03 & -- & ISO 5049-1, 3.2.5\,b)\\ Adherencia rueda--barra $\mu$ & 0.25 & -- & ISO 5049-1, 3.3.4 (D-TR11)\\
Rendimiento del reductor $\eta$ & 0.70 & -- & Decisión interna D-TR22\\ Motor: potencia y velocidad & 1.5 / 1410 & kW, rpm & Lentax 723, pág. 20\\
Reductor KL2: relación $i$ & 42.72 & -- & Lentax 723, pág. 20\\ KL2: par de salida $M_2$ y velocidad $n_2$ & 414 / 33 & N\,m, rpm & Lentax 723, pág. 20\\
KL2: factor de servicio disponible $f_z$ & 4.00 & -- & Lentax 723, pág. 20\\ Factor de servicio requerido $f_s$ & 1.80 & -- & Lentax 723, grúas, traslación (D-TR22)\\\bottomrule\end{tabularx}\end{center}
\subsection{Nomenclatura}
{\small\begin{tabularx}{\linewidth}{@{}l X l >{\raggedright\arraybackslash}p{3.6cm}@{}}\toprule Símbolo & Qué es & Unidad & Origen\\\midrule
$V_X$, $P$ & Fuerza a lo largo de la vía y carga vertical de una rueda, sin mayorar & kN & Modelo estructural\\ $\nu$ & Factor del caso de carga: I 1.5; II 1.33 & -- & ISO 5049-1, 5.3\\
$F$, $F_m$ & Fuerza de traslación total y por rueda motriz & kN & Sección 5.1\\ $F^+$, $F^-$ & Fuerza a lo largo de cada riel, con el carro frenado & kN & Modelo estructural\\
$E$, $F_D$ & Fuerza que pasa de un riel al otro, y la que sostiene el riel con frenos & kN & Decisión interna D-TR22\\ $\mu_{nec}$ & Adherencia necesaria & -- & Cálculo\\
$H_g$ & Fuerza sobre las pestañas por el giro del carro & kN & Decisión interna D-CR58\\ $F_x$, $F_{ob}$, $N_2$ & En el riel sin motor: fuerza a lo largo, su parte por oblicuidad y carga vertical & kN & Modelo estructural\\
$P_{ll}$, $P_{mot}$ & Potencia en las ruedas y en cada motor & kW & Cálculo\\ $M$, $M_f$, $M_{fm}$ & Par en la rueda, de retención en la rueda y de freno en el motor & N\,m & Cálculo\\
$n_r$ & Velocidad de giro de la rueda & rpm & Cálculo\\ $a$, $t_r$ & Aceleración del modelo y tiempo de rampa & m/s$^2$, s & Modelo estructural\\ DCR & Relación entre demanda y capacidad & -- & --\\\bottomrule\end{tabularx}}
\section{Resumen de verificaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X r r r c@{}}\toprule Verificación & Demanda & Capacidad & DCR & \\\midrule
""" + ''.join(f"{('\\textbf{' + n + '}') if i == gob else n} & {a} & {b} & {fm(u, 2)} & \\okbox\\\\\n" for i, ((n, u), (a, b)) in enumerate(zip(filas, dem))) + r"""\bottomrule\end{tabularx}\end{center}
\textbf{Para la compra:} dos Lentax KL2, $i=42.72$, motor de 1.5\,kW y 4 polos, con freno de """ + fm(M_B, 1) + r"""\,N\,m o más en el eje del motor.
\section{Demanda}
\subsection{Fuerza de traslación}
El carro se mueve solo cuando el redler no excava (Decisión interna D-TR17). Se usan las combinaciones que tienen la inercia de arranque del carro. Cada una se divide por su $\nu$.

""" + paso('Fuerza total', al(r"F=\left|\sum V_X\right|+\mu_t\sum P", rf"F={sx(GT):.2f}+0.03\cdot{sp(GT):.1f}=" + box(fm(F, 2) + kn)), 'ISO 5049-1, 3.2.5 b); RISA-3D V28, ' + lcn(GT), 'Lo que empujan el viento, la inercia y la oblicuidad, más lo que cuesta hacer rodar las ruedas.', f_F()) \
 + paso('Giro del carro', al(r"H_g=\left(|F_x-F_{ob}|+\mu_t N_2\right)\frac{1.5}{2.5}", rf"H_g=\left({abs(sum(HG['X'][m] for m in MENOS) - HG['ob']):.2f}+0.03\cdot{rs(HG, MENOS):.2f}\right)\cdot0.6=" + box(fm(HG['H'], 2) + kn)), 'Decisión interna D-CR58; RISA-3D V28, ' + lcn(HG), 'Los motores empujan un solo riel. Lo que frena el otro hace girar el carro, y lo paran las pestañas. Es dato para la rueda y para la sujeción de la barra.', f_giro())
tx += r"\subsection{Fuerza al excavar}" + '\n' + paso('Fuerza que retienen los frenos', al(rf"E=F^-={FB['E']:.2f}" + kn, rf"F_D=F^++E={FB['X2'][0]:.2f}+{FB['E']:.2f}=" + box(fm(FB['dem'], 2) + kn)), 'Decisión interna D-TR22; RISA-3D V28, ' + lcn(FB), 'Con el redler excavando el carro está quieto y frenado. El riel sin frenos no retiene nada: su fuerza pasa entera al otro riel, y se suman en valor absoluto.', f_exc())
tx += r"\section{Verificaciones}" + '\n' + chequeo('Adherencia en marcha', 'ISO 5049-1, ' + lcn(A), fm(A['mu'], 3), '0.250', UA) + r"\begin{center}" + '\n' + f_dcl() + r"""\end{center}
{\footnotesize Cuerpo libre de la rueda motriz """ + A['m'] + r""". Rojo: lo que entrega el eje. Azul: lo que devuelve la barra.}

""" + paso('Equilibrio de la rueda', al(rf"F_m=\frac{{F}}{{2}}=\frac{{{A['F']:.2f}}}{{2}}={A['f']:.2f}" + kn, rf"M=F_m\,\frac{{D}}{{2}}={A['f'] * 1e3:.0f}\cdot0.100=" + box(fm(A['f'] * r * 1e3, 0) + nm)), 'Estática', 'Los dos motores son iguales y van con un solo variador: cada rueda empuja la mitad.') \
 + paso('Adherencia necesaria', al(rf"\mu_{{nec}}=\frac{{F_m}}{{P}}=\frac{{{A['f']:.2f}}}{{{A['P'][A['m']]:.2f}}}=" + box(fm(A['mu'], 3)) + r"\le0.25", rf"\mathrm{{DCR}}=\frac{{{A['mu']:.3f}}}{{0.25}}={UA:.2f}"), 'ISO 5049-1, 3.3.4', f"Manda la rueda motriz menos cargada. Con el 0.20 de la FEM 2.131 (control), el DCR es {A['mu'] / MU_F:.2f}.", f_mu('$P$', '$F_m$'))
tx += chequeo('Adherencia al excavar', 'ISO 5049-1, ' + lcn(FB), fm(FB['mu'], 3), '0.250', UE) + paso('Adherencia necesaria', al(rf"\mu_{{nec}}=\frac{{F_D}}{{\sum P^+}}=\frac{{{FB['dem']:.2f}}}{{{rs(FB, MAS):.2f}}}=" + box(fm(FB['mu'], 3)) + r"\le0.25", rf"\mathrm{{DCR}}=\frac{{{FB['mu']:.3f}}}{{0.25}}={UE:.2f}"), 'ISO 5049-1, 3.3.4', f"Las dos ruedas frenadas sostienen todo. Con 0.20 (FEM 2.131, control), el DCR es {FB['mu'] / MU_F:.2f}.", f_mu(r'$\sum P^+$', '$F_D$')) \
 + paso('Par de freno', al(rf"M_f=\frac{{F_D}}{{2}}\cdot\frac{{D}}{{2}}=\frac{{{FF['dem'] * 1e3:.0f}}}{{2}}\cdot0.100={M_F:.0f}" + nm, rf"M_{{fm}}=\frac{{M_f}}{{i}}=\frac{{{M_F:.0f}}}{{42.72}}=" + box(fm(M_FM, 2) + nm) + r"\le9.5" + nm), 'Estática; freno: Decisión interna D-TR55 (S-TR02)', 'Lo que tiene que retener el freno, medido en el eje del motor. No se descuenta el rozamiento del reductor, que ayuda.', f_cadena(f'$M_{{fm}}={M_FM:.1f}$ N\\,m', 0))
tx += chequeo('Potencia del motor', lcn(GT), fm(P_MOT, 2) + r'\,kW', '1.50\\,kW', UP) + paso('Potencia en las ruedas', al(rf"P_{{ll}}=F\,v={F:.2f}\cdot\frac{{20}}{{60}}=" + box(fm(P_LL, 2) + kw)), 'Mecánica', 'Fuerza por velocidad.') \
 + paso('Potencia de cada motor', al(rf"P_{{mot}}=\frac{{P_{{ll}}}}{{2\,\eta}}=\frac{{{P_LL:.2f}}}{{2\cdot0.70}}=" + box(fm(P_MOT, 2) + kw) + r"\le1.50" + kw), 'Lentax 723, pág. 20 (motor de 2 HP)', 'El reductor pierde una parte: el motor pone más de lo que llega a la rueda.', f_cadena(f'$P_{{mot}}={P_MOT:.2f}$ kW', 0))
tx += chequeo('Reductor KL2', 'Lentax 723, pág. 20', fm(M_R, 0) + r'\,N\,m', '414\\,N\\,m', max(UM, UZ)) + paso('Par en la rueda', al(rf"M=\frac{{F}}{{2}}\cdot\frac{{D}}{{2}}=\frac{{{F * 1e3:.0f}}}{{2}}\cdot0.100=" + box(fm(M_R, 0) + nm), r"M\le M_2=414" + nm), 'Lentax 723, pág. 20', 'Con la mayor fuerza de traslación.', f_cadena(f'$M={M_R:.0f}$ N\\,m', 2)) \
 + paso('Factor de servicio', al(r"f_s=1.80\le f_z=4.00", rf"\mathrm{{DCR}}=\frac{{1.80}}{{4.00}}=" + box(fm(UZ, 2))), 'Lentax 723, factor de servicio: grúas, mecanismo de traslación', 'Cuánta reserva pide el fabricante para una grúa que trabaja las 24 horas, y cuánta trae este reductor.') \
 + paso('Velocidad', al(rf"n_r=\frac{{v}}{{\pi D}}=\frac{{20}}{{\pi\cdot0.200}}={N_R:.1f}\,\mathrm{{rpm}}", rf"f=50\cdot\frac{{n_r}}{{n_2}}=50\cdot\frac{{{N_R:.1f}}}{{33}}=" + box(fm(HZ, 1) + r'\,\mathrm{Hz}')), 'Lentax 723, pág. 20', 'Frecuencia del variador para ir a 20\\,m/min. Queda por debajo de los 50\\,Hz del motor.')
tx += r"""\section{Rampa del variador}
""" + paso('Aceleración que trae el modelo', al(r"a=\frac{\left|\sum V_X^{(14)}-\sum V_X^{(15)}\right|/2}{\sum P/g}=" + box(fm(AC, 3) + r"\,\mathrm{m/s^2}"), rf"t_r\ge\frac{{v}}{{a}}=\frac{{{V:.3f}}}{{{AC:.3f}}}={V / AC:.1f}\,\mathrm{{s}}"), 'RISA-3D V28, combinaciones 14 y 15 (inercia en los dos sentidos)', 'Con una rampa de ese tiempo o más, el arranque y el frenado quedan dentro de lo verificado. La rampa fijada es de 10\\,s (requisito R-08).') + r"""
\section{Comparación de arreglos}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X r r r r r r r c@{}}\toprule Ruedas con motor & $n$ & $\mu_{nec}$ marcha & $\mu_{nec}$ excavar & $P_{mot}$ & Motor & $M_{fm}$ & $H_g$ & \\\midrule
""" + ''.join(f"{('\\textbf{' + c + '}') if c == REC else c} & {n} & {fm(m1, 3)} & {fm(m2, 3)} & {fm(pm, 2)} & {fm(pn, 2)} & {fm(mf, 1) if ok else '--'} & {fm(h, 2)} & {'\\okbox' if ok else 'no'}\\\\\n" for c, n, m1, m2, pm, pn, mf, h, ok in ARR) + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize Potencias en kW, par en N\,m con $i=42.72$, $H_g$ en kN. En negrita, el arreglo adoptado. Límite de adherencia: 0.25.}

El arreglo adoptado es el que menos adherencia pide con dos motores, porque el riel $z=+750$ lleva casi todo el peso. El plano eléctrico admite dos motores (Decisión interna D-TR60).

""" + paso('Con un motor fuera de servicio', al(rf"v_1=20\cdot\frac{{1.50}}{{2\cdot{P_MOT:.2f}}}=" + box(fm(V1, 1) + r'\,\mathrm{m/min}'), rf"\mu_{{nec}}={MU1:.3f}\le0.25"), 'Cálculo, con las fórmulas de la sección 6', 'El otro motor alcanza para mover el carro, más despacio y sin patinar. No es una condición de trabajo: sirve para llevarlo a un lugar de reparación.') + r"""
\section{Supuestos y pendientes}\label{sec:sup}
Supuesto S-TR02, a verificar: par del freno del motor. Al pedir los motorreductores, el fabricante confirma por escrito """ + fm(M_B, 1) + r"""\,N\,m o más, que el catálogo no da.
"""
if __name__ == '__main__':
    porta = portada(filas, gob, [('Cargas', 'RISA-3D V28 Pistón, sin $\\nu$'), ('Norma', 'ISO 5049-1:1994; control FEM 2.131')], 'memorias/potencia-traslacion-carro/rev-1/calc.py', 'S-TR02 (par del freno del motor).')
    vals = dict(titulo='Potencia de traslación del carro del redler', subtitulo='Scrapper · dos motorreductores Lentax KL2 con freno', titulo_corto='Potencia de traslación del carro', rev='2', fecha='30 de diciembre de 2026', clave='')
    fc.CAB += es.MACRO
    print('pdflatex', *documento(HERE, 'memoria-potencia-traslacion-carro', vals, porta, tx)); print('AVISOS', es.AVISOS)
    sys.exit(subprocess.run([sys.executable, str(SK / 'control_memoria.py'), str(HERE / 'memoria-potencia-traslacion-carro.tex')]).returncode)
