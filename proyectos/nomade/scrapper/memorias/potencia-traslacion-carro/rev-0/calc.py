"""Memoria de potencia de traslación del carro del redler, formato C (D-89, D-95, D-96, D-TR16).
Cargas: RISA V19_Roz (V19_V2 con rozamiento cinta–puente), 4 vínculos de rueda M508–M511 (cargas_carro_v19v2.py), divididas por ν.
Criterio D-TR17: el carro está quieto mientras el redler excava. La traslación son las combinaciones de RISA con la
inercia del carro (BLC 15): I-2 (LC 14–15) y II-2 (LC 42–45). La excavación (I-1, LC 8–13; II-1, LC 18–41) la toman
los frenos con el carro quieto.
Normas leídas el 14 dic 2026: ISO 5049-1:1994 §3.1.7, §3.2.5 b), §3.3.4, §5.3; FEM 2.131/2.132 (1997) §2-2.3.4, T.2-5.1.3.
Uso: python3 cargas_carro_v19v2.py (una vez) ; python3 calc.py"""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
from fc import fm, pc, paso, chequeo, al, portada, documento

C = json.load(open(HERE / 'cargas_carro_v19v2.json'))
NU = lambda lc: 1.5 if lc < 18 else 1.33 if lc < 54 else 1.2 if lc < 69 else 1.33   # 97–132: casos II con rozamiento (corrida _Roz)
B = ('M508', 'M509', 'M510', 'M511')
LADO_MAS, LADO_MENOS = ('M508', 'M511'), ('M509', 'M510')       # z = +750 y z = −750 en RISA
CONF = {'4 ruedas': B,
        '2 del lado z = +750': LADO_MAS, '2 del lado z = −750': LADO_MENOS,              # 2 en una testera
        '2 en el eje x−': ('M508', 'M509'), '2 en el eje x+': ('M510', 'M511'),           # 1 por testera, misma X
        '2 en diagonal': ('M508', 'M510'), '2 en la otra diagonal': ('M509', 'M511')}     # 1 por testera, X opuestas
REC = '4 ruedas'                  # D-TR20: 4 motores con freno, 2 por testera

TRAS = {'I': (14, 15), 'II': (42, 43, 44, 45, 121, 122, 123, 124)}   # I-2 y II-2; 121–124 solo en las corridas _Roz (II-2 con −BLC 41)
EXC = {'I': tuple(range(8, 14)), 'II': tuple(range(18, 42)) + tuple(range(97, 121))}   # I-1 y II-1 (y II-1 con rozamiento cinta–puente, corrida _Roz)
QUIETO = {'I-3': (16, 17), 'II-3': tuple(range(46, 54)) + tuple(range(125, 133)), 'III-3': tuple(range(56, 62))}   # carro frenado sin excavar o con limitador fallado (control)

# ---------------- datos
V = 20.0 / 60                 # m/s, R-07 (D-43, D-TR9)
D_R = 200.0                   # mm, rueda Demag DRS 200
r = D_R / 2000                # m
MU_T = 0.03                   # ISO 5049-1 §3.2.5 b)
MU_A, MU_A_FEM = 0.25, 0.20   # ISO §3.3.4 (rige, D-TR11); FEM 2-2.3.4 (control)
ETA = 0.7                     # rendimiento mínimo admitido del motorreductor (D-TR22)
N_M = 1420.0                  # rpm, Fabricante: Lentax cat. 622, motor 1 HP 4 polos a 50 Hz
I_SEL = 49.64                 # Fabricante: Lentax cat. 622, F1T3 (caja adoptada)
IEC = (0.37, 0.55, 0.75, 1.1, 1.5, 2.2, 3.0, 4.0, 5.5, 7.5)
T, BB = 1.5, 2.5              # m, trocha y entre ejes (nudos de RISA, S-C04)

def ee(p, lc): return {m: C[p]['E'][m][str(lc)]['I'] for m in B}
def tiene(p, lc): return str(lc) in C[p]['E']['M508']
def esf(p, lc):
    e, k = ee(p, lc), NU(lc)
    return dict(p=p, lc=lc, k=k, Vx={m: e[m][1] / k for m in B}, P={m: e[m][0] / k for m in B})

def todos(lcs): return [esf(p, lc) for p in C for lc in lcs if tiene(p, lc)]

# ---------------- demanda: traslación (con rodadura) y excavación (carro quieto, sin rodadura)
def fuerza(s, roz): return abs(sum(s['Vx'].values())) + roz * sum(s['P'].values())
def maxF(lcs, roz):
    s = max(todos(lcs), key=lambda s: fuerza(s, roz)); return dict(s, F=fuerza(s, roz), SX=abs(sum(s['Vx'].values())), SP=sum(s['P'].values()))
FT = {k: maxF(v, MU_T) for k, v in TRAS.items()}
FE = {k: maxF(v, 0.0) for k, v in EXC.items()}
F_T = max(FT['I']['F'], FT['II']['F']); GT = max(FT.values(), key=lambda d: d['F'])
F_E = max(FE['I']['F'], FE['II']['F']); GE = max(FE.values(), key=lambda d: d['F'])

# ---------------- adherencia: cada rueda motriz (o frenada) transmite F/n; manda la menos cargada de la misma combinación (D-TR11)
def adher(dr, lcs, roz):
    w = None
    for s in todos(lcs):
        F = fuerza(s, roz)
        for m in dr:
            mu = F / len(dr) / s['P'][m] if s['P'][m] > 0 else float('inf')
            if w is None or mu > w['mu']:
                w = dict(s, mu=mu, f=F / len(dr), Pm=s['P'][m], m=m, F=F)
    return w
AT = {c: adher(dr, TRAS['I'] + TRAS['II'], MU_T) for c, dr in CONF.items()}
AE = {c: adher(dr, EXC['I'] + EXC['II'], 0.0) for c, dr in CONF.items()}
# ---------------- frenos al excavar (I-T6): frenos iguales; cada rueda frenada sostiene min(μ·P_i, F_f); un riel sostiene la suma;
#                  lo que un riel no sostiene (E) pasa al otro riel, sumado en valor absoluto (lado seguro)
def sost(Ps, f): return sum(min(MU_A * max(P, 0.0), f) for P in Ps)
def fmin(Ps, D):
    """menor F_f por freno con la que las ruedas Ps sostienen D (bisección); None si patinan aun con F_f infinita"""
    if not Ps or sost(Ps, 1e9) < D - 1e-9: return None
    lo, hi = 0.0, 1e3
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if sost(Ps, mid) >= D else (mid, hi)
    return hi
def frenado(D, lcs):
    """mu: adherencia necesaria del conjunto, (|F+|+|F-|)/ΣP de las ruedas frenadas (igual a la del riel que recibe cuando el otro patina);
    f: mayor F_f por freno; E: mayor fuerza que pasa de un riel al otro"""
    rails = {'+': (LADO_MAS, [m for m in D if m in LADO_MAS]), '-': (LADO_MENOS, [m for m in D if m in LADO_MENOS])}
    w = dict(mu=0.0, f=0.0, E=0.0, gm=None, gf=None, gE=None)
    for s in todos(lcs):
        F = {k: abs(sum(s['Vx'][m] for m in L)) for k, (L, d) in rails.items()}
        SP = {k: sum(max(s['P'][m], 0.0) for m in d) for k, (L, d) in rails.items()}
        E = {k: max(0.0, F[k] - MU_A * SP[k]) for k in rails}
        k = max(rails, key=lambda q: (E[q] == 0, F[q] + E['-' if q == '+' else '+']))   # riel que recibe: el que no patina
        o = '-' if k == '+' else '+'
        dem = F[k] + E[o]
        mu = (F['+'] + F['-']) / (SP['+'] + SP['-'])
        f = max(fmin([s['P'][m] for m in rails[k][1]], dem) or 0.0,           # el riel que recibe sostiene D
                fmin([s['P'][m] for m in rails[o][1]], min(F[o], MU_A * SP[o])) or 0.0)   # el otro sostiene lo suyo hasta su adherencia
        g = dict(s, rail=k, F=F[k], Fo=F[o], Eo=E[o], SPk=SP[k], SPo=SP[o], dem=dem, mu=mu, f=f, Pk=[s['P'][m] for m in rails[k][1]])
        if mu > w['mu']: w.update(mu=mu, gm=g)
        if f > w['f']: w.update(f=f, gf=g)
        if max(E.values()) > w['E']: w.update(E=max(E.values()), gE=g)
    return w
FR = {c: frenado(dr, EXC['I'] + EXC['II']) for c, dr in CONF.items()}
FB, FF = FR[REC]['gm'], FR[REC]['gf']          # gobiernan la adherencia y el par de freno del arreglo adoptado
AQ = {k: frenado(B, v)['gm'] for k, v in QUIETO.items()}
U_T, U_E = AT[REC]['mu'] / MU_A, FB['mu'] / MU_A

# ---------------- giro con las motrices (y frenos) en un solo riel: lo que RISA pone en el otro riel lo toman las pestañas como par
def giro(lcs, roz):
    w = None
    for s in todos(lcs):
        vx = sum(s['Vx'][m] for m in LADO_MENOS); pr = roz * sum(s['P'][m] for m in LADO_MENOS)
        sg = 1.0 if sum(s['Vx'].values()) >= 0 else -1.0       # sentido de la fuerza total
        if roz:    # traslación: el riel −750 pide vx + sg·pr y sus 2 motores dan sg·F/2 (D-TR20)
            dr = sg * fuerza(s, roz) / 2; H = abs(vx + sg * pr - dr) * T / BB
        else:      # excavación: lo que el riel −750 no sostiene por adherencia pasa al riel +750 (I-T6)
            dr = 0.0; H = max(0.0, abs(vx) - MU_A * sum(max(s['P'][m], 0.0) for m in LADO_MENOS)) * T / BB
        if w is None or H > w['H']:
            w = dict(s, H=H, vx=vx, pr=pr, sg=sg)
    return w
GIT, GIE = giro(TRAS['I'] + TRAS['II'], MU_T), giro(EXC['I'] + EXC['II'], 0.0)

# ---------------- potencia, par y freno
N_D = 4                                        # motrices (D-TR20)
P_LL = F_T * V                                 # kW
P_MOT = P_LL / N_D / ETA
M_R = F_T / N_D * r * 1e3                      # N·m por rueda motriz
N_R = V * 60 / (math.pi * D_R / 1000)          # rpm
I_REF = N_M / N_R
M_FR = FF['f'] * r * 1e3                      # N·m por freno (I-T6)
M_FR_MOT = M_FR / I_SEL                        # N·m del freno en el eje del motor con la caja adoptada (sin rendimiento: lado seguro)
W_M = N_M * 2 * math.pi / 60                   # rad/s
M_N = lambda p: p * 1e3 / W_M                  # N·m nominal de un motor de p kW a n_m
P_POT = min(p for p in IEC if p >= P_MOT)      # tamaño por potencia de traslación
P_SEL = P_POT                                  # D-TR21: motorreductor con freno; el freno retiene al excavar
ETA_MIN = P_LL / N_D / P_SEL

F_INC1 = 1.2 * GT['SP'] * 1e-3                 # kN por cada 1 ‰ de pendiente (ISO §3.1.7)

# ---------------- comparación de arreglos (todas las ruedas motrices llevan freno)
def giro_t(D):
    """I-T5 con signo: lo que el riel −750 pide en X menos lo que le dan sus motores (F·n⁻/n)"""
    nm = sum(1 for m in D if m in LADO_MENOS); w = None
    for s in todos(TRAS['I'] + TRAS['II']):
        sg = 1.0 if sum(s['Vx'].values()) >= 0 else -1.0
        dem = sum(s['Vx'][m] for m in LADO_MENOS) + sg * MU_T * sum(s['P'][m] for m in LADO_MENOS)
        H = abs(dem - sg * fuerza(s, MU_T) * nm / len(D)) * T / BB
        if w is None or H > w['H']: w = dict(s, H=H)
    return w
def fila(D):
    n = len(D); pm = P_LL / n / ETA; fr = frenado(D, EXC['I'] + EXC['II']); at = adher(D, TRAS['I'] + TRAS['II'], MU_T)
    return dict(n=n, muT=at['mu'], Pm=pm, Pfre=min(p for p in IEC if p >= pm), Mmot=fr['f'] * r * 1e3 / I_SEL, Psel=min(p for p in IEC if p >= pm and M_N(p) >= fr['f'] * r * 1e3 / I_SEL), HT=giro_t(D)['H'], muE=fr['mu'], Mf=fr['f'] * r * 1e3, HE=fr['E'] * T / BB,
                ok=at['mu'] <= MU_A and fr['mu'] <= MU_A)
ARR = {c: fila(D) for c, D in CONF.items()}
def degradado(D, sel):
    out = []
    for falla in D:
        Dd = tuple(m for m in D if m != falla)
        at = adher(Dd, TRAS['I'] + TRAS['II'], MU_T); fr = frenado(Dd, EXC['I'] + EXC['II'])
        out.append(dict(falla=falla, muT=at['mu'], Pm=P_LL / len(Dd) / ETA, sel=sel, muE=fr['mu'], Mf=fr['f'] * r * 1e3))
    return out
DEG = {'4 ruedas': degradado(B, ARR['4 ruedas']['Pfre']), '2 del lado z = +750': degradado(LADO_MAS, ARR['2 del lado z = +750']['Pfre'])}
assert abs(ARR[REC]['Mf'] - M_FR) < 1 and abs(ARR[REC]['HT'] - GIT['H']) < 0.01

# ---------------- selección Lentax (Fabricante: catálogo 622, págs. 10, 13, 25-26; motor 1 HP, n1 1420 rpm)
FS_LX = 1.8                                    # pág. 13, grúas, mecanismo de traslación, 16-24 h (D-TR22)
LX = []
for mod, i_lx, n2, M2, fz in (('F0T3', 45.81, 31.0, 221, 2.95), ('F1T3', 49.64, 28.6, 239, 3.95)):
    v = n2 * math.pi * D_R / 1000
    LX.append(dict(mod=mod, i=i_lx, n2=n2, M2=M2, fz=fz, v=v, hz=50 * V * 60 / v, ur=M_FR / (M2 * fz), mb=M_FR / i_lx))
LX_SEL = 'F1T3'
A2K = '2 del lado z = +750'
A2 = ARR[A2K]                  # alternativa de 2 motores (única de 2 que verifica)
LX2 = []                                          # Fabricante: catálogo 622, pág. 30; motor 2 HP (1,5 kW), n1 1400 rpm
for mod, i_lx, n2, M2, fz in (('F1T3', 49.64, 28.2, 485, 1.95), ('F1T3', 47.50, 29.5, 464, 2.15), ('F2T3', 51.33, 27.0, 502, 3.30), ('F2T3', 44.23, 32.0, 432, 3.80)):
    v = n2 * math.pi * D_R / 1000
    LX2.append(dict(mod=mod, i=i_lx, n2=n2, M2=M2, fz=fz, v=v, hz=50 * V * 60 / v, ur=A2['Mf'] / (M2 * fz), mb=A2['Mf'] / i_lx))
LX2_SEL = ('F2T3', 44.23)
L2 = next(d for d in LX2 if (d['mod'], d['i']) == LX2_SEL)
L4 = next(d for d in LX if d['mod'] == LX_SEL)
assert A2['Pfre'] == 1.5 and L2['fz'] >= FS_LX and L2['ur'] < 1 and L2['hz'] <= 60
assert next(d['i'] for d in LX if d['mod'] == LX_SEL) == I_SEL
ETA_LX = 239 * 28.6 * 2 * math.pi / 60 / 750          # rendimiento que se deduce del catálogo (M2·n2 / P)
# frenado en marcha: la inercia BLC 15 de RISA (±) ya está en I-2/II-2; se deduce su aceleración
A_RISA = min(abs(sum(esf(p, 14)['Vx'].values()) - sum(esf(p, 15)['Vx'].values())) / 2 / (sum(esf(p, 14)['P'].values()) / 9.81) for p in C if tiene(p, 14))
assert all(d['fz'] >= FS_LX and d['ur'] < 1 for d in LX)
assert 3 < F_T < 8 and 3 < F_E < 8 and U_T < 1 and U_E < 1 and AE['4 ruedas']['mu'] > MU_A and P_MOT <= P_SEL
print(f"F_T {F_T:.2f} ({GT['p']} LC{GT['lc']}) F_E {F_E:.2f} ({GE['p']} LC{GE['lc']})")
print({c: (round(AT[c]['mu'], 3), round(AE[c]['mu'], 3)) for c in CONF})
print(f"P_LL {P_LL:.2f} P_MOT {P_MOT:.2f} -> {P_SEL} eta_min {ETA_MIN:.2f} M_R {M_R:.0f} n_R {N_R:.1f} i {I_REF:.1f} M_FR {M_FR:.0f} motor {M_FR_MOT:.2f} H {GIT['H']:.2f}/{GIE['H']:.2f}")

# =============================================================== texto
def lcn(s): return f"{s['p'].replace('_35', '').replace('_', ' ')}, LC~{s['lc']}"
def lado(rojo, esc=0.55, rotulo=''):
    """Una rueda vista de costado sobre su riel (traslación hacia la derecha). Solo la magnitud del paso en rojo."""
    g = [r"\draw[thick,fill=gray!25] (-1.1,-0.18) rectangle (1.1,0);", r"\draw[thick] (0,0.55) circle (0.55);", r"\fill (0,0.55) circle (0.05);",
         r"\node[font=\tiny,anchor=north] at (0,-0.2) {riel};"]
    if rotulo: g.append(r"\node[font=\tiny,anchor=east] at (-0.6,1.0) {%s};" % rotulo)
    if rojo == 'mu': g.append(r"\draw[-latex,very thick,bad] (0,1.75) -- (0,1.12) node[pos=0,above,font=\scriptsize] {$P_{min}$};"
                              r"\draw[-latex,very thick,bad] (0,0) -- (0.9,0) node[above right,font=\scriptsize] {$F/n$};")
    return r"\begin{tikzpicture}[scale=%s]" % esc + "\n".join(g) + r"\end{tikzpicture}"

def picto(rojo, esc=0.62):
    """Carro en planta (2500 × 1500), ruedas en las esquinas; las 4 motrices con freno rellenas (D-TR20). Solo la magnitud del paso en rojo."""
    g = [r"\draw[thick] (0,0) rectangle (2.5,1.5);", r"\draw[dash dot,gray] (-0.3,1.5) -- (2.8,1.5) (-0.3,0) -- (2.8,0);"]
    for x, y, mot in ((0, 1.5, 1), (2.5, 1.5, 1), (0, 0, 1), (2.5, 0, 1)):
        g.append(rf"\draw[{'fill=black' if mot else 'fill=white'}] ({x-0.18},{y-0.07}) rectangle ({x+0.18},{y+0.07});")
    g.append(r"\node[font=\tiny,anchor=south] at (1.25,1.55) {$z=+750$}; \node[font=\tiny,anchor=north] at (1.25,-0.05) {$z=-750$};")
    if rojo == 'F': g.append(r"\draw[-latex,very thick,bad] (2.6,0.75) -- (3.4,0.75) node[right,font=\scriptsize] {$F$};")
    if rojo and rojo.startswith('P'):
        x, y = {'M508': (0, 1.5), 'M509': (0, 0), 'M510': (2.5, 0), 'M511': (2.5, 1.5)}[rojo[1:]]
        g.append(rf"\draw[-latex,very thick,bad] ({x},{y + 0.6}) -- ({x},{y + 0.1}) node[pos=0,above,font=\scriptsize] {{$P_{{min}}$}};")
    if rojo == 'H': g.append(r"\draw[-latex,very thick,bad] (0,2.0) -- (0,1.6); \draw[-latex,very thick,bad] (2.5,1.0) -- (2.5,1.4); \node[bad,font=\scriptsize] at (1.25,0.75) {$H$};")
    if rojo == 'mu': g.append(r"\draw[-latex,very thick,bad] (2.5,1.5) -- (3.2,1.5) node[right,font=\scriptsize] {$F/n$};")
    if rojo == 'datos':
        g.append(r"\draw[|<->|,thin] (0,-0.45) -- (2.5,-0.45) node[midway,below,font=\scriptsize] {$b=2500$};")
        g.append(r"\draw[|<->|,thin] (-0.55,0) -- (-0.55,1.5) node[midway,left,font=\scriptsize] {$t=1500$};")
        for n_, x, y, an in (('M508 (A)', 0, 1.5, 'south east'), ('M511 (D)', 2.5, 1.5, 'south west'), ('M509 (B)', 0, 0, 'north east'), ('M510 (C)', 2.5, 0, 'north west')):
            g.append(rf"\node[font=\tiny,anchor={an}] at ({x},{y}) {{{n_}}};")
        g.append(r"\draw[-latex] (2.9,0.75) -- (3.4,0.75) node[right,font=\scriptsize] {$x$ (traslación)};")
    return r"\begin{tikzpicture}[scale=%s]" % esc + "\n".join(g) + r"\end{tikzpicture}"

chk = [('Adherencia de las ruedas motrices en la traslación', U_T, lcn(AT[REC])),
       ('Adherencia de las ruedas motrices al excavar', U_E, lcn(FB)),
       ('Potencia de cada motor', P_MOT / P_SEL, lcn(GT))]
gob = max(range(len(chk)), key=lambda i: chk[i][1])
SUPS = 'S-C07 (par del freno, par estático de la caja e inercia del rotor, a confirmar por el Fabricante).'

tx = []
tx.append(r"""
\section{Objeto, alcance y revisiones}
Se calcula la fuerza y la potencia que pide la traslación del carro del redler, se elige qué ruedas son motrices y se verifica la adherencia de esas ruedas al trasladar y al frenar.

El carro está quieto mientras el redler excava (decisión interna D-TR17). Por eso la excavación no entra en la potencia: la toman los frenos.

\textbf{Fuera del alcance:} diseño interno de la caja reductora (solo se controla su selección en el catálogo), rodamientos y eje (comerciales); variador; rueda--riel y pestañas (memoria propia); topes del carro.

\begin{center}\small\begin{tabular}{@{}l l p{10cm}@{}}\toprule Rev. & Fecha & Alcance de la emisión\\\midrule
0 & 14 dic 2026 & Emisión.\\\bottomrule
\end{tabular}\end{center}

\section{Normas y documentos de referencia}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Norma o documento & Uso & Estado\\\midrule
ISO 5049-1:1994 & §3.2.5 b): resistencia a la traslación $\mu_t=0{,}03$; §3.3.4: adherencia rueda--riel $\mu=0{,}25$; §3.1.7: inclinación; §5.3: factores $\nu$ & Rige\\
FEM 2.131/2.132 (1997) & T.2-5.1.3: casos de carga del mecanismo de traslación; 2-2.3.4: adherencia $\mu=0{,}20$ & Control\\
RISA-3D V19\_Roz & Fuerzas en los 4 vínculos de rueda M508--M511, 7 corridas con rozamiento cinta--puente (BLC 41), ya $\times\nu$ & Modelo estructural\\\bottomrule
\end{tabularx}\end{center}

\textbf{Criterios de cálculo} (decisiones internas D-TR18, D-TR22): C-1 a C-4, decisión interna D-TR18; C-5 e C-6, decisión interna D-TR22):
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{C-1}: la fuerza de traslación es la suma de los cortes en X de los 4 vínculos de rueda de RISA, dividida por $\nu$ (mismo criterio que el puente, decisión interna D-TR12).
\item \textbf{C-2}: el modelo no tiene la resistencia a la traslación del carro. Se suma $\mu_t\sum P$ (ISO §3.2.5 b) en cada combinación de traslación.
\item \textbf{C-3}: traslación = combinaciones de RISA con la inercia de arranque del carro (BLC~15): I-2 (LC~14--15) y II-2 (LC~42--45). Excavación con el carro quieto = I-1 (LC~8--13) y II-1 (LC~18--41), sin resistencia a la traslación.
\item \textbf{C-4}: motores iguales con un variador: cada rueda motriz toma $F/n$; manda la menos cargada de la misma combinación. El $\mu$ de ISO §3.3.4 se usa como límite de adherencia en servicio (decisión interna D-TR11).
\item \textbf{C-5}: lo que cada riel pide en X, con su signo, y no le dan sus motores gira el carro; lo toman las pestañas de los dos ejes como un par.
\item \textbf{C-6}: al excavar, cada riel sostiene la fuerza en X que le asigna el modelo. Los 4 motorreductores son iguales y llevan freno, que se cierra con el carro detenido para excavar (decisión interna D-TR21): cada rueda motriz sostiene lo menor entre la fuerza que da su freno ($F_f$) y su adherencia ($\mu P_i$), y el riel sostiene la suma. Lo que un riel no puede sostener por adherencia ($\mu\,\Sigma P$) pasa al otro riel, sumado en valor absoluto aunque los rieles empujen en sentidos opuestos (lado seguro: sobrestima $F_f$), y el par que se forma lo toman las pestañas (C-5).
\end{itemize}
""")

tx.append(r"""
\section{Datos de entrada}
\begin{center}""" + picto('datos', 1.6) + r"""\end{center}
{\footnotesize Carro en planta. Rectángulos: ruedas en los nudos de los vínculos de RISA (trocha 1500, entre ejes 2500; decisión interna D-TR22). Rellenas: ruedas motrices, las 4, dos por testera (decisión interna D-TR20).}

\medskip\noindent
\begin{minipage}[t]{0.48\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Carro y rueda}
$v$ & """ + fm(V * 60, 0) + r""" & m/min\\
$D$ & """ + fm(D_R, 0) + r""" & mm\\
$t$ (trocha) & """ + fm(T * 1000, 0) + r""" & mm\\
$b$ (entre ejes) & """ + fm(BB * 1000, 0) + r""" & mm\\
$n$ (motrices) & """ + str(N_D) + r""" & --\\
\end{tabular}\end{minipage}\hfill
\begin{minipage}[t]{0.48\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Coeficientes}
$\mu_t$ & 0,03 & --\\
$\mu$ (ISO) & 0,25 & --\\
$\mu$ (FEM, control) & 0,20 & --\\
$\eta$ & """ + fm(ETA, 1) + r""" & --\\
$n_m$ & """ + fm(N_M, 0) + r""" & rpm\\
\end{tabular}\end{minipage}

\subsection*{Nomenclatura}
{\small\setlength{\tabcolsep}{4pt}\begin{longtable}{@{}p{2.7cm} p{6.6cm} p{1.5cm} >{\raggedright\arraybackslash}p{4.6cm}@{}}\toprule
Símbolo & Qué es & Unidad & Origen\\\midrule\endhead
$v$ & Velocidad de traslación del carro & m/min & Decisión interna D-43, D-TR9\\
$D$, $r$ & Diámetro y radio de la rueda & mm, m & Fabricante: Demag DRS 200\\
$t$, $b$ & Trocha (entre rieles) y distancia entre ejes de rueda & mm & Modelo estructural; decisión interna D-TR22\\
$\nu$ & Coeficiente del caso de carga (I: 1,5; II: 1,33; III: 1,2); la ISO lo usa para dividir $R_{p0,2}$ y el modelo lo aplica a las cargas & -- & ISO 5049-1 §5.3; decisiones internas D-65, D-66\\
$V_X$ & Corte en X (dirección de traslación) de un vínculo de rueda; el modelo lo da $\times\nu$ y aquí se divide por $\nu$ & kN & Modelo estructural\\
$P$, $P_m$ & Carga vertical de una rueda; de la rueda que manda & kN & Modelo estructural, dividida por $\nu$\\
$\mu_t$ & Coeficiente de resistencia a la traslación & -- & ISO 5049-1 §3.2.5 b)\\
$\mu$ & Coeficiente de adherencia rueda--riel & -- & ISO 5049-1 §3.3.4 (D-TR11)\\
$F$ & Fuerza de traslación del carro, sin $\nu$ & kN & Paso 5.2\\
$F_E$ & Fuerza en X durante la excavación, carro quieto, sin $\nu$ & kN & Paso 5.3\\
$n$ & Cantidad de ruedas motrices & -- & Decisión interna D-TR20\\
$F^{+}$, $F^{-}$ & Fuerza en X de cada riel ($z=+750$, $z=-750$), con signo, sin $\nu$ & kN & Modelo estructural\\
$\Sigma P^{-}$ & Carga vertical del riel $z=-750$ & kN & Modelo estructural\\
$E$ & Fuerza del riel $z=-750$ que pasa a los motores del riel $z=+750$ & kN & Criterio C-6\\
$F_m$, $F_f$ & Fuerza por rueda motriz; por rueda motriz del riel $z=+750$ & kN & Criterios C-4, C-6\\
$P_{min}$ & Carga vertical de la rueda menos cargada que se verifica & kN & Modelo estructural\\
$\mu_{nec}$ & Adherencia necesaria & -- & Cálculo\\
$F^{o}$, $\Sigma P^{o}$ & Fuerza en X y carga vertical de las ruedas motrices del riel que no sostiene su fuerza & kN & Modelo estructural; criterio C-6\\
$F_D$ & Fuerza en X que sostiene el riel que recibe & kN & Criterio C-6\\
$P_i$ & Carga vertical de cada rueda motriz del riel que recibe & kN & Modelo estructural\\
$\Sigma P^{+}$ & Carga vertical de las ruedas motrices del riel $z=+750$ & kN & Modelo estructural\\
$s$ & Sentido de la fuerza total en X ($\pm1$) & -- & Modelo estructural\\
$R_t$ & Resistencia a la traslación & kN & ISO 5049-1 §3.2.5 b)\\
$M_f$, $M_r$ & Par de retención y par motor por rueda & N\,m & Cálculo\\
$n_r$, $n_m$, $i$ & Velocidad de la rueda y del motor; relación de reducción & rpm, -- & Cálculo ($n_r$); Fabricante, catálogo 622 ($n_m$, $i$ de la caja F1T3)\\
$P_{ll}$, $P_{mot}$ & Potencia en las llantas; potencia de cada motor & kW & Cálculo\\
$\eta$ & Rendimiento mínimo admitido del motorreductor & -- & decisión interna D-TR22\\
$H$ & Fuerza lateral sobre las pestañas por el par de giro & kN & Criterio C-5\\
$M_{fm}$ & Par del freno en el eje del motor & N\,m & Cálculo\\
$\Sigma V_X^{(14)}$, $\Sigma V_X^{(15)}$ & Suma de los cortes en X de las 4 ruedas en las combinaciones LC 14 y LC 15 & kN & Modelo estructural\\
$m$, $g$ & Masa del conjunto; aceleración de la gravedad (9,81) & kg, m/s$^2$ & Modelo estructural; constante\\
$a$, $a_{var}$ & Aceleración que trae el modelo; rampa del variador & m/s$^2$ & Modelo estructural (BLC 15); decisión interna D-TR22\\
$t_r$, $d$ & Tiempo de la rampa y distancia de frenado & s, m & Cálculo\\
DCR & Relación demanda/capacidad; verifica si es $\le 1$ & -- & --\\\bottomrule
\end{longtable}}
""")

tx.append(r"""
\section{Resumen de verificaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l r r r c@{}}\toprule
\multicolumn{6}{@{}l}{\textit{Arreglo A (adoptado): 4 motores, 2 por testera}}\\
Verificación & Estado que gobierna & Demanda & Capacidad & DCR & \\\midrule
""" + f"""{'\\textbf{Adherencia, traslación}' if gob == 0 else 'Adherencia, traslación'} & \\textit{{\\footnotesize {lcn(AT[REC])}}} & $\\mu$ {fm(AT[REC]['mu'], 3)} & {fm(MU_A, 2)} & {fm(U_T, 2)} & \\okbox\\\\
{'\\textbf{Adherencia, retención al excavar}' if gob == 1 else 'Adherencia, retención al excavar'} & \\textit{{\\footnotesize {lcn(FB)}}} & $\\mu$ {fm(FB['mu'], 3)} & {fm(MU_A, 2)} & {fm(U_E, 2)} & \\okbox\\\\
{'\\textbf{Potencia de cada motor}' if gob == 2 else 'Potencia de cada motor'} & \\textit{{\\footnotesize {lcn(GT)}}} & {fm(P_MOT, 3)}\\,kW & {fm(P_SEL, 2)}\\,kW & {fm(P_MOT / P_SEL, 2)} & \\okbox\\\\
\\midrule\\multicolumn{{6}}{{@{{}}l}}{{\\textit{{Arreglo B (alternativa): 2 motores en la testera del riel $z=+750$}}}}\\\\
Adherencia, traslación & \\textit{{\\footnotesize {lcn(AT[A2K])}}} & $\\mu$ {fm(AT[A2K]['mu'], 3)} & {fm(MU_A, 2)} & {fm(AT[A2K]['mu'] / MU_A, 2)} & \\okbox\\\\
Adherencia, retención al excavar & \\textit{{\\footnotesize {lcn(FR[A2K]['gm'])}}} & $\\mu$ {fm(FR[A2K]['gm']['mu'], 3)} & {fm(MU_A, 2)} & {fm(FR[A2K]['gm']['mu'] / MU_A, 2)} & \\okbox\\\\
Potencia de cada motor & \\textit{{\\footnotesize {lcn(GT)}}} & {fm(A2['Pm'], 3)}\\,kW & {fm(A2['Pfre'], 2)}\\,kW & {fm(A2['Pm'] / A2['Pfre'], 2)} & \\okbox\\\\""" + r"""
\bottomrule\end{tabularx}\end{center}
{\footnotesize DCR: relación demanda/capacidad. En negrita, la que gobierna. Fuerzas de RISA divididas por $\nu$: la adherencia y la potencia son condiciones de servicio, no de resistencia.}

\subsection*{Resultado}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item Cuatro ruedas motrices, dos por testera (decisión interna D-TR20), con cuatro motorreductores iguales de """ + fm(P_SEL, 2) + r"""\,kW en un variador.
\item Par en cada rueda motriz: """ + fm(M_R, 0) + r"""\,N·m a """ + fm(N_R, 1) + r"""\,rpm; relación necesaria $i\approx""" + fm(I_REF, 0) + r"""$; caja adoptada Lentax F1T3, $i=49{,}64$.
\item Par de retención mínimo en cada una de las 4 ruedas (criterio C-6): """ + fm(M_FR, 0) + r"""\,N·m.
\item Alternativa que también verifica: 2 motores en la testera del riel $z=+750$ (las otras 2 ruedas, locas), Lentax """ + L2['mod'] + r""" $i=""" + fm(L2['i'], 2) + r"""$ con motor de 1,5\,kW con freno; retención """ + fm(A2['Mf'], 0) + r"""\,N·m por rueda frenada. Desarrollo completo en §6.2 y §7.2.
\item Fuerza lateral sobre las pestañas por el giro: """ + fm(max(GIT['H'], GIE['H']), 2) + r"""\,kN por eje, estimada con las fuerzas del modelo (criterio C-5); va a la memoria rueda--riel del carro.
\end{itemize}
""")

tx.append(r"""
\section{Demanda}
\subsection{Combinaciones de RISA que se usan}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}p{2.4cm} p{3.3cm} X p{2.1cm}@{}}\toprule
Situación & Combinaciones & Cargas básicas & Uso\\\midrule
Traslación, caso I & I-2 (LC 14--15) & Pesos L1 + L4 e inercia de arranque del carro (BLC 15, $\pm$) & Potencia y adherencia\\
Traslación, caso II & II-2 (LC 42--45; en las corridas con rozamiento también LC 121--124) & Pesos L1 + L5, inercia del carro (BLC 15) y esviaje (BLC 21) & Potencia y adherencia\\
Excavación, caso I & I-1 (LC 8--13) & Pesos, excavación (BLC 6--8) e inercia Z & Frenos\\
Excavación, caso II & II-1 (LC 18--41; con rozamiento cinta--puente, LC 97--120) & Pesos, excavación anormal (BLC 9--14), traslación del puente & Frenos\\
\bottomrule
\end{tabularx}\end{center}
{\footnotesize Fuente: tablas de combinaciones de los reportes RISA. Se leen las 7 posiciones de V19\_V2\_Roz (V19\_V2 con el rozamiento cinta--puente, BLC 41; Drive 10.03-Scrapper\textbackslash RISA\textbackslash Reportes\textbackslash V19\_V2\_Roz, 10 y 11 dic 2026). LC 18--53 ya incluyen $+1{,}33\cdot$BLC 41 y LC 97--132 son las mismas combinaciones con $-1{,}33\cdot$BLC 41. Las combinaciones del caso III (choques, LC 54--68) no son demanda del motor (decisión interna D-TR11); la punta del redler apoyada (BLC 25, LC 54, 55, 89 y 90) tampoco entra (decisión interna D-TR30).}

\subsection{Fuerza de traslación}
""" + paso('Suma de cortes en X', al(r"\Sigma V_X=\frac{\left|\sum V_{X,i}\right|}{\nu}", r"\Sigma V_X=" + r"\boxed{" + fm(GT['SX'], 2) + r"\kN}"),
           'Modelo estructural; criterio C-1', 'Lo que la estructura le pide a la vía en la dirección de traslación: inercia de arranque y esviaje.', picto('F'))
   + paso('Resistencia a la traslación', al(r"R_t=\mu_t\,\sum P", r"R_t=0{,}03\cdot" + fm(GT['SP'], 1) + r"\kN", r"R_t=\boxed{" + fm(MU_T * GT['SP'], 2) + r"\kN}"),
          'ISO 5049-1 §3.2.5 b); criterio C-2', 'Roce de rodadura y de los rodamientos que el modelo no tiene; $\\sum P$ es la carga vertical de las 4 ruedas.')
   + paso('Fuerza de traslación', al(r"F=\Sigma V_X+R_t", r"F=" + fm(GT['SX'], 2) + "+" + fm(MU_T * GT['SP'], 2), r"F=\boxed{" + fm(F_T, 2) + r"\kN}"),
          lcn(GT), 'La mayor de los casos I y II, en las 7 corridas.')
   + r"""
\subsection{Fuerza en X al excavar, carro quieto}
""" + paso('Control de orden de magnitud', al(r"\Sigma P=" + fm(GT['SP'], 1) + r"\kN", r"m\,g\approx" + fm(44.1, 1) + "+35+" + fm(6.9, 1) + r"\text{ a }" + fm(9.8, 1) + r"=" + fm(86.0, 1) + r"\text{ a }" + fm(88.9, 1) + r"\kN"),
                 'Tercero (redler 4500\\,kg); decisión interna D-67 (contrapeso 35\\,kN); carro 700 a 1000\\,kg (rango del registro del subproyecto; el carro no tiene CAD; solo para este control)', 'La carga vertical de las 4 ruedas, sin $\\nu$, es la del redler, el contrapeso y el carro más el material sobre el redler (L4). Es coherente con los pesos conocidos.') + r"""
""" + paso('Fuerza a retener con los frenos', al(r"F_E=\frac{\left|\sum V_{X,i}\right|}{\nu}", r"F_E=\boxed{" + fm(F_E, 2) + r"\kN}"),
           lcn(GE) + '; decisión interna D-TR17', 'Sin resistencia a la traslación: el carro no se mueve. La mayor de I-1 y II-1.', picto('F'))
   + r"""
\subsection{Control: la misma fuerza vista desde la estructura y rueda por rueda}
Las 4 ruedas son motrices e iguales: cada motor da $F/4$, cualquiera sea el corte $V_{X,i}$ que RISA reporta en cada rueda. Ese reparto depende de cómo están restringidas las ruedas en el modelo, no del motor.
\begin{center}\small\begin{tabular}{@{}lrrrrr@{}}\toprule
Rueda & $P_i$ [kN] & $V_{X,i}$ [kN] & $\mu_t P_i$ [kN] & $F_i=F/4$ [kN] & $M_{r,i}$ [N\,m]\\\midrule
""" + "".join(m + " & " + fm(GT['P'][m], 1) + " & " + fm(GT['Vx'][m], 2) + " & " + fm(MU_T * GT['P'][m], 2) + " & " + fm(F_T / 4, 2) + " & " + fm(F_T / 4 * D_R / 2, 1) + r"\\" + "\n" for m in B) + r"""\midrule
Suma & """ + fm(GT['SP'], 1) + " & " + fm(sum(GT['Vx'].values()), 2) + " & " + fm(MU_T * GT['SP'], 2) + " & " + fm(F_T, 2) + " & " + fm(F_T * D_R / 2, 1) + r"""\\\bottomrule
\end{tabular}\end{center}
\noindent\footnotesize Misma combinación (""" + lcn(GT) + r"""). Lecturas que no corresponden: sumar los $V_{X,i}$ en valor absoluto o tomar cada rueda en su peor combinación. La adherencia sí se verifica rueda por rueda, con la menos cargada de la misma combinación.\normalsize

\subsection{Lo que el modelo no tiene}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Efecto & Cómo entra & Origen\\\midrule
Masas rotantes del motor & No se suman a $F$: la rampa del variador se ajusta para que la inercia total (carro y rotores) no supere la del modelo (BLC 15); la inercia del rotor la confirma el Fabricante & Decisión interna D-TR22; supuesto S-C07\\
Inclinación de la vía & """ + fm(F_INC1, 3) + r"""\,kN por cada 1\,‰ de pendiente ($1{,}2\sum P\cdot10^{-3}$); vía nivelada, 0\,‰: no suma & ISO 5049-1 §3.1.7; decisión interna D-TR22\\
Viento & No hay: todo va bajo la carpa & Decisión interna (criterio de planta: todo va bajo la carpa)\\\bottomrule
\end{tabularx}\end{center}

\subsection{Par de giro}
""" + paso('Fuerza lateral sobre las pestañas', al(r"H=\frac{\left|\,\Sigma V_X^{-}+s\,\mu_t\,\Sigma P^{-}-s\,F/2\,\right|\,t}{b}",
                                                  r"H=\frac{|" + fm(GIT['vx'], 2) + ("+" if GIT['sg'] > 0 else "-") + fm(GIT['pr'], 2) + ("-" if GIT['sg'] > 0 else "+") + fm(fuerza(GIT, MU_T) / 2, 2) + r"|\cdot" + fm(T, 1) + "}{" + fm(BB, 1) + "}",
                                                  r"H=\boxed{" + fm(GIT['H'], 2) + r"\kN}\ \text{por eje}"),
           lcn(GIT) + '; criterio C-5', 'Lo que RISA pide en X al riel $z=-750$ (superíndice $-$, con su signo) menos lo que dan sus 2 motores ($F/2$) gira el carro; lo toman las pestañas de los dos ejes. $s=\\pm1$: sentido de la fuerza total.', picto('H'))
   + r"""{\small Al excavar, lo que un riel no sostiene y pasa al otro (C-6) gira el carro (""" + lcn(FR[REC]['gE']) + r"""):}
\[H_E=\frac{E\,t}{b}=\frac{""" + fm(FR[REC]['E'], 2) + r"""\cdot""" + fm(T, 0) + r"""}{""" + fm(BB, 0) + r"""}=\boxed{""" + fm(FR[REC]['E'] * T / BB, 2) + r"""\kN}\ \text{por eje}\]
""")

tx.append(r"""
\section{Verificaciones}
\subsection*{Comparación de arreglos de ruedas motrices}
Se calculan todos los arreglos de 2 ruedas motrices (las 6 combinaciones de 2 entre 4) y el de 4, con las mismas combinaciones y las mismas criterios (C-4 en traslación, C-5 para el giro, C-6 en excavación). Potencia con $\eta=0{,}7$ (decisión interna D-TR22); con freno en el motorreductor (decisión interna D-TR21), el motor se elige por potencia y el freno da la retención al excavar.
\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}X c r r r r r r c@{}}\toprule
Ruedas motrices & Motores & $\mu$ trasl. & $P_{mot}$ [kW] & $H$ trasl. [kN] & $\mu$ excav. & $M_f$ [N\,m] & $H$ excav. [kN] & $\le0{,}25$\\\midrule
""" + "".join(f"{c} ({', '.join(CONF[c])}) & {a['n']} & {fm(a['muT'], 3)} & {fm(a['Pm'], 2)} $\\to$ {fm(a['Pfre'], 2)} & {fm(a['HT'], 2)} & {fm(min(a['muE'], 9.99), 3)} & {fm(a['Mf'], 0) if a['muE'] <= MU_A else '--'} & {fm(a['HE'], 2)} & {'\\okbox' if a['ok'] else '\\nobox'}\\\\\n" for c, a in ARR.items()) + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize $\mu$: adherencia necesaria (rige $0{,}25$, ISO 5049-1 §3.3.4). $H$: fuerza lateral sobre las pestañas por eje. Todo arreglo de 2 que pone una o dos ruedas motrices en el riel $z=-750$ (lado de 2, ejes $x-$ y $x+$, diagonales) no verifica: esas ruedas quedan casi descargadas y patinan, en traslación o al excavar. De los arreglos de 2, solo verifica el de las 2 ruedas del riel $z=+750$, en una sola testera. El riel $z=+750$ es el cargado por los pesos propios: el redler (45\,kN) cuelga en $z=+1676$, por fuera de ese riel, y el contrapeso (35\,kN) en $z=-1300$; $45\cdot1{,}676=75\,$kN\,m contra $35\cdot1{,}3=46\,$kN\,m (Modelo estructural, cargas nodales de BLC 2 y 3). Con los pesos de servicio (LC 95) las ruedas del riel $z=+750$ llevan unos 28\,kN y las del $z=-750$, unos 8\,kN.}

\textbf{Motor según cómo se retiene el carro al excavar.} Con freno en el motorreductor, el variador detiene el carro y el freno lo retiene: el motor se elige solo por potencia y el freno da el par $M_{fm}$ en el eje del motor (paso «Par del freno en el eje del motor»). Sin freno, el motor tiene que retener a velocidad cero, con encoder, y se elige también por par.
\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}X c r r r r@{}}\toprule
Ruedas motrices & Motores & $M_f$ rueda [N\,m] & $M_f/i$ motor [N\,m] & Con freno [kW] & Sin freno [kW]\\\midrule
""" + "".join(f"{c} & {a['n']} & {fm(a['Mf'], 0)} & {fm(a['Mmot'], 1)} & {fm(a['Pfre'], 2)} & {fm(a['Psel'], 2)}\\\\\n" for c, a in ARR.items() if a['ok']) + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize Solo los arreglos que verifican la adherencia. Par nominal de un motor de 4 polos a 1420\,rpm (Fabricante, catálogo 622): 0,75\,kW, """ + fm(M_N(0.75), 2) + r"""\,N\,m; 2,2\,kW, """ + fm(M_N(2.2), 2) + r"""\,N\,m; 3\,kW, """ + fm(M_N(3.0), 2) + r"""\,N\,m. Se adopta motorreductor con freno (decisión interna D-TR21).}

\textbf{Con un motor o un freno fuera de servicio} (mismo cálculo, sin la rueda indicada):
\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}X l r r r r@{}}\toprule
Arreglo & Fuera & $\mu$ trasl. & $P_{mot}$ nec./inst. [kW] & $\mu$ excav. & $M_f$ nec./diseño [N\,m]\\\midrule
""" + "".join(f"{c} & {d['falla']} & {fm(d['muT'], 3)} & {fm(d['Pm'], 2)} / {fm(d['sel'], 2)} & {fm(min(d['muE'], 9.99), 3)} & {(fm(d['Mf'], 0) + ' / ' + fm(ARR[c]['Mf'], 0)) if d['muE'] <= MU_A else '--'}\\\\\n" for c, L in DEG.items() for d in L) + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize En ningún arreglo los motores que quedan alcanzan con el par de diseño: para retener el carro con un motor fuera de servicio, el par de cada motor tiene que ser el mayor de la última columna.}

\textbf{Criterios de operación} (cualitativos, no normativos):
\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}p{3.2cm} X X@{}}\toprule
Criterio & 4 motores, 2 por testera & 2 motores en la testera del riel $z=+750$\\\midrule
Testeras & Iguales e intercambiables; un solo repuesto & Distintas: una motriz y una libre\\
Motor fuera de servicio & El carro sigue trasladándose con los 3 restantes: cada uno necesita """ + fm(max(d['Pm'] for d in DEG['4 ruedas']), 2) + " de " + fm(ARR['4 ruedas']['Pfre'], 2) + r"""\,kW instalados ($\eta=0{,}7$) & El carro sigue trasladándose con el que queda: necesita """ + fm(max(d['Pm'] for d in DEG['2 del lado z = +750']), 2) + "\\,kW contra " + fm(ARR['2 del lado z = +750']['Pfre'], 2) + r"""\,kW instalados\\
Retención con un motor fuera & Con 3 motores la adherencia verifica en """ + str(sum(d['muE'] <= MU_A for d in DEG['4 ruedas'])) + r""" de los 4 casos, con un par en la rueda de hasta """ + fm(max(d['Mf'] for d in DEG['4 ruedas'] if d['muE'] <= MU_A), 0) + r"""\,N\,m & Con 1 motor la adherencia no verifica\\
Giro sobre las pestañas al excavar & """ + fm(ARR['4 ruedas']['HE'], 2) + r"""\,kN por eje & """ + fm(ARR['2 del lado z = +750']['HE'], 2) + r"""\,kN por eje\\
Depende del reparto de cargas & No & Sí: funciona solo si el riel $z=+750$ es siempre el cargado, como en las 14 corridas\\
Cantidad de equipos & 4 motorreductores & 2 motorreductores, cableado en una sola testera\\\bottomrule
\end{tabularx}\end{center}
{\footnotesize Se adoptan 4 ruedas motrices, dos por testera (decisión interna D-TR20). Las dos testeras quedan iguales, el carro sigue andando con un motor fuera de servicio y el par de retención y el giro sobre las pestañas son menores. Al excavar, las ruedas del riel $z=-750$ quedan casi descargadas y lo que no sostienen pasa al otro riel (C-6).}

\subsection*{Carro frenado en las demás situaciones (control)}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l r c@{}}\toprule
Situación (frenos riel por riel, C-6) & Estado que gobierna & $\mu_{nec}$ & $\le0{,}25$\\\midrule
""" + "".join(f"{t} & \\textit{{\\footnotesize {lcn(AQ[k])}}} & {fm(AQ[k]['mu'], 3)} & {'\\okbox' if AQ[k]['mu'] <= MU_A else '\\nobox'}\\\\\n" for k, t in (('I-3', 'Traslación del puente, caso I (I-3, LC 16--17)'), ('II-3', 'Traslación del puente, caso II (II-3, LC 46--53 y 125--132)'), ('III-3', 'Limitador fallado, caso III (III-3, LC 56--61)'))) + r"""\bottomrule\end{tabularx}\end{center}
""")
def verif(c, titulo, caja, isel, n1):
    fb, ff = FR[c]['gm'], FR[c]['gf']
    nd = len(CONF[c]); pm = P_LL / nd / ETA; ps = min(p for p in IEC if p >= pm); etamin = P_LL / nd / ps
    mr = F_T / nd * r * 1e3; mf = ff['f'] * r * 1e3; mfm = mf / isel
    tx.append(r"\subsection{" + titulo + "}" + "\n")
    tx.append(chequeo('Adherencia de las ruedas motrices en la traslación', lcn(AT[c]), f"$\\mu={fm(AT[c]['mu'], 3)}$", f"$\\mu={fm(MU_A, 2)}$", AT[c]['mu'] / MU_A))
    tx.append(paso('Fuerza por rueda motriz', al(r"F_m=\frac{F}{n}", r"F_m=\frac{" + fm(AT[c]['F'], 2) + "}{" + str(nd) + "}", r"F_m=\boxed{" + fm(AT[c]['f'], 2) + r"\kN}"),
                   'Criterio C-4; decisión interna D-TR20', f'Los {nd} motores, iguales y en un variador, se reparten la fuerza.', picto('mu'))
              + paso('Adherencia necesaria', al(r"\mu_{nec}=\frac{F_m}{P_{min}}", r"\mu_{nec}=\frac{" + fm(AT[c]['f'], 2) + "}{" + fm(AT[c]['Pm'], 1) + "}",
                                                r"\mu_{nec}=\boxed{" + fm(AT[c]['mu'], 3) + r"}\le0{,}25"),
                     'ISO 5049-1 §3.3.4', f"$P_{{min}}$: rueda {AT[c]['m']}, la menos cargada de las motrices. Control FEM ($\\mu=0{{,}}20$): DCR {fm(AT[c]['mu'] / MU_A_FEM, 2)}.", lado('mu', rotulo=AT[c]['m'])))
    RG = lambda g: '$z=+750$' if g['rail'] == '+' else '$z=-750$'
    RO = lambda g: '$z=-750$' if g['rail'] == '+' else '$z=+750$'
    tx.append(chequeo('Adherencia de las ruedas motrices al excavar', lcn(fb), f"$\\mu={fm(fb['mu'], 3)}$", f"$\\mu={fm(MU_A, 2)}$", fb['mu'] / MU_A))
    tx.append(paso('Adherencia necesaria de las ruedas motrices', al(r"\mu_{nec}=\frac{|F^{+}|+|F^{-}|}{\Sigma P^{+}+\Sigma P^{-}}", r"\mu_{nec}=\frac{" + fm(fb['F'] if fb['rail'] == '+' else fb['Fo'], 2) + "+" + fm(fb['Fo'] if fb['rail'] == '+' else fb['F'], 2) + "}{" + fm(fb['SPk'] if fb['rail'] == '+' else fb['SPo'], 1) + "+" + fm(fb['SPo'] if fb['rail'] == '+' else fb['SPk'], 1) + "}",
                                                r"\mu_{nec}=\boxed{" + fm(fb['mu'], 3) + r"}\le0{,}25"),
                   'ISO 5049-1 §3.3.4; criterio C-6', f"$\\Sigma P$: suma de las cargas verticales de las ruedas motrices de cada riel. Si un riel patina, lo que no sostiene pasa al otro: el conjunto sostiene mientras $\\mu_{{nec}}\\le\\mu$. Control FEM ($\\mu=0{{,}}20$): DCR {fm(fb['mu'] / MU_A_FEM, 2)}.", picto('mu'))
              + paso('Lo que pasa de un riel al otro', al(r"E=\max\left(0;\ |F^{o}|-\mu\,\Sigma P^{o}\right)", r"E=\max\left(0;\ " + fm(ff['Fo'], 2) + r"-0{,}25\cdot" + fm(ff['SPo'], 1) + r"\right)", r"E=\boxed{" + fm(ff['Eo'], 2) + r"\kN}"),
                     lcn(ff) + '; criterio C-6', 'Riel ' + RO(ff) + ' (superíndice $o$): lo que sus motores no toman por adherencia pasa al riel ' + RG(ff) + '.')
              + paso('Fuerza que sostiene el riel que recibe', al(r"F_D=|F|+E", r"F_D=" + fm(ff['F'], 2) + "+" + fm(ff['Eo'], 2), r"F_D=\boxed{" + fm(ff['dem'], 2) + r"\kN}"),
                     'Criterio C-6', 'Fuerza en X del propio riel ' + RG(ff) + ' más la que recibe del otro.')
              + paso('Fuerza mínima de retención por rueda', al(r"\sum_i \min\left(\mu\,P_i;\ F_f\right)\ge F_D", r"\sum_i \min\left(0{,}25\cdot P_i;\ F_f\right)\ge" + fm(ff['dem'], 2) + r"\kN,\quad P_i=" + ";\\ ".join(fm(x, 1) for x in ff['Pk']) + r"\kN", r"F_f=\boxed{" + fm(ff['f'], 2) + r"\kN}"),
                     lcn(ff) + '; criterio C-6', 'Frenos iguales: cada rueda frenada sostiene lo que permite su freno o su adherencia, lo que sea menor. Se busca la menor $F_f$ con la que el riel ' + RG(ff) + ' sostiene $F_D$; es la mayor de todas las combinaciones de excavación.')
              + paso('Par de retención mínimo por rueda', al(r"M_f=F_f\,r", r"M_f=" + fm(ff['f'] * 1e3, 0) + r"\,\mathrm{N}\cdot" + fm(r, 2) + r"\,\mathrm{m}",
                                                        r"M_f=\boxed{" + fm(mf, 0) + r"\,\mathrm{N\,m}}\quad(" + fm(mfm, 2) + r"\,\mathrm{N\,m}\ \text{en el eje del motor con}\ i=" + fm(isel, 2) + ")"),
                     'Cálculo', f'Par que retiene el freno de cada una de las {nd} ruedas motrices con el carro quieto.'))
    tx.append(paso('Par del freno en el eje del motor', al(r"M_{fm}=\frac{M_f}{i}", r"M_{fm}=\frac{" + fm(mf, 0) + "}{" + fm(isel, 2) + "}", r"M_{fm}=\boxed{" + fm(mfm, 2) + r"\,\mathrm{N\,m}}"),
                   'Cálculo; Fabricante ($i$ de la caja '+caja+'); decisión interna D-TR21', 'Par mínimo del freno de cada motorreductor, que se cierra con el carro detenido para excavar. Sin rendimiento de la reducción (lado seguro). Lo verifica el Proveedor con su catálogo.'))
    tx.append(chequeo('Potencia de cada motor', lcn(GT), f"{fm(pm, 3)}\\,kW", f"{fm(ps, 2)}\\,kW", pm / ps))
    tx.append(paso('Potencia en las llantas', al(r"P_{ll}=F\,v", r"P_{ll}=" + fm(F_T, 2) + r"\kN\cdot" + fm(V, 3) + r"\,\mathrm{m/s}", r"P_{ll}=\boxed{" + fm(P_LL, 2) + r"\kW}"),
                   'Paso 5.2; decisión interna D-43', 'Potencia mecánica que llega a la vía.')
              + paso('Potencia de cada motor', al(r"P_{mot}=\frac{P_{ll}}{n\,\eta}", r"P_{mot}=\frac{" + fm(P_LL, 2) + "}{" + str(nd) + r"\cdot" + fm(ETA, 1) + "}", r"P_{mot}=\boxed{" + fm(pm, 3) + r"\kW}\le" + fm(ps, 2) + r"\kW"),
                     'decisión interna D-TR22', f'Se adopta el menor tamaño comercial que cubre la potencia, {fm(ps, 2)}\\,kW; la retención la da el freno; verifica con cualquier motorreductor de rendimiento mayor que {fm(etamin, 2)}.')
              + paso('Par y velocidad de la rueda', al(r"M_r=\frac{F}{n}\,r=" + fm(mr, 0) + r"\,\mathrm{N\,m}", r"n_r=\frac{v}{\pi D}=" + fm(N_R, 1) + r"\,\mathrm{rpm}", r"i=\frac{n_m}{n_r}\approx\boxed{" + fm(I_REF, 0) + "}"),
                     f'Fabricante: motor de 4 polos a 50\\,Hz, {n1}\\,rpm (catálogo 622)', 'Relación necesaria; la caja '+caja+' tiene $i='+fm(isel, 2)+'$ y el variador ajusta la velocidad.'))
    return dict(pm=pm, ps=ps, mf=mf, mfm=mfm)
V4 = verif(REC, 'Arreglo A (adoptado): 4 motores, 2 por testera', LX_SEL, I_SEL, 1420)
V2 = verif('2 del lado z = +750', r'Arreglo B: 2 motores en la testera del riel $z=+750$', L2['mod'], L2['i'], 1400)
assert abs(V4['mf'] - M_FR) < 1 and abs(V2['mf'] - A2['Mf']) < 1 and abs(V2['mfm'] - L2['mb']) < 0.01

tx.append(r"\subsection*{Frenado en marcha: rampa del variador}")
tx.append(paso('Aceleración que trae el modelo', al(r"a=\frac{|\Sigma V_X^{(14)}-\Sigma V_X^{(15)}|/2}{\Sigma P/g}", r"a=\boxed{" + fm(A_RISA, 3) + r"\,\mathrm{m/s^2}}"),
               'Modelo estructural (BLC 15, inercia del carro $\\pm$)', 'Las combinaciones I-2 tienen la inercia del carro con los dos signos: la mitad de la diferencia entre LC 14 y 15 es la fuerza de inercia. Se toma la menor de las 14 corridas (lado seguro).')
          + paso('Rampa de arranque y de frenado', al(r"a_{var}\le a", r"a_{var}\le" + fm(A_RISA, 2) + r"\,\mathrm{m/s^2},\quad t_r\ge\frac{v}{a}=" + fm(V / A_RISA, 1) + r"\,\mathrm{s},\quad d=\frac{v^2}{2a}=" + fm(V**2 / 2 / A_RISA, 2) + r"\,\mathrm{m}"),
                 'Decisión interna D-TR22', 'Con esa rampa, el arranque y el frenado en marcha quedan dentro de la traslación ya verificada (adherencia y potencia). El freno se cierra con el carro detenido; en una parada de emergencia con el carro en marcha las ruedas pueden patinar.'))

tx.append(r"""
\section{Especificación de los motorreductores}
De los 7 arreglos de la sección~6 verifican dos: 4 motores (2 por testera) y 2 motores en la testera del riel $z=+750$. Los dos se seleccionan en el catálogo con el mismo criterio; se adopta el de 4 motores (Decisión interna D-TR20).
\begin{center}\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabularx}{\linewidth}{@{}p{3.3cm} X X@{}}\toprule
 & \textbf{4 motores, 2 por testera (adoptado)} & 2 motores, testera del riel $z=+750$\\\midrule
Potencia necesaria / instalada por motor & """ + fm(ARR['4 ruedas']['Pm'], 2) + " / " + fm(ARR['4 ruedas']['Pfre'], 2) + r"""\,kW & """ + fm(A2['Pm'], 2) + " / " + fm(A2['Pfre'], 2) + r"""\,kW\\
Adherencia, traslación / al excavar & $\mu$ """ + fm(ARR['4 ruedas']['muT'], 3) + " / " + fm(ARR['4 ruedas']['muE'], 3) + r""" & $\mu$ """ + fm(A2['muT'], 3) + " / " + fm(A2['muE'], 3) + r"""\\
Par de retención por rueda frenada & """ + fm(ARR['4 ruedas']['Mf'], 0) + r"""\,N\,m & """ + fm(A2['Mf'], 0) + r"""\,N\,m\\
Motorreductor (Lentax, cat. 622) & """ + LX_SEL + r""" $i=""" + fm(I_SEL, 2) + r"""$, 0,75\,kW con freno & """ + L2['mod'] + r""" $i=""" + fm(L2['i'], 2) + r"""$, 1,5\,kW con freno\\
$f_z$ del catálogo ($\ge""" + fm(FS_LX, 1) + r"""$) & """ + fm(L4['fz'], 2) + r""" & """ + fm(L2['fz'], 2) + r"""\\
Freno en el eje del motor & $\ge""" + fm(M_FR_MOT, 1) + r"""$\,N\,m & $\ge""" + fm(L2['mb'], 1) + r"""$\,N\,m\\
Frecuencia para 20\,m/min & """ + fm(L4['hz'], 1) + r"""\,Hz & """ + fm(L2['hz'], 1) + r"""\,Hz\\
Giro sobre las pestañas al excavar & """ + fm(ARR['4 ruedas']['HE'], 2) + r"""\,kN por eje & """ + fm(A2['HE'], 2) + r"""\,kN por eje\\
Un motor fuera de servicio & Sigue con 3 (""" + fm(max(d['Pm'] for d in DEG['4 ruedas']), 2) + r""" de 0,75\,kW) & No sigue: el que queda necesita """ + fm(max(d['Pm'] for d in DEG['2 del lado z = +750']), 2) + r"""\,kW de 1,5\\\bottomrule
\end{tabularx}\end{center}

\subsection{Arreglo adoptado: 4 motores, 2 por testera}
Datos para pedir cotización: 4 unidades iguales, una por rueda motriz, con freno. La marca y el modelo los define el Proveedor con su catálogo.
\begin{center}\small\begin{tabularx}{\linewidth}{@{}p{3.4cm} X p{3.8cm}@{}}\toprule
Dato & Valor & Origen\\\midrule
Velocidad de salida & """ + fm(N_R, 1) + r"""\,rpm (20\,m/min, rueda $\varnothing$200) & Decisión interna D-43\\
Relación & $i=""" + fm(I_SEL, 2) + r"""$ (necesaria $\approx""" + fm(I_REF, 1) + r"""$) & Fabricante (catálogo 622, F1T3)\\
Motor & """ + fm(P_SEL, 2) + r"""\,kW, 4 polos, 1420\,rpm, con freno & Fabricante (catálogo 622)\\
Modelo & Lentax """ + LX_SEL + r""" con motor de 0,75\,kW con freno, eje hueco & Fabricante (catálogo 622)\\
Par de salida en traslación & """ + fm(M_R, 0) + r"""\,N\,m por rueda & Cálculo\\
Freno & $\ge""" + fm(M_FR_MOT, 1) + r"""$\,N\,m en el eje del motor ($\ge""" + fm(M_FR, 0) + r"""$\,N\,m en la rueda), cerrado con el carro detenido para excavar & Decisión interna D-TR21; criterio C-6\\
Par de salida de la caja & $\ge""" + fm(M_FR, 0) + r"""$\,N\,m sostenido por el freno, carro quieto & Cálculo\\
Control & Un variador de frecuencia para los 4 motores, con rampa de frenado en marcha & Decisión interna D-TR20\\\bottomrule
\end{tabularx}\end{center}

\subsection*{Selección en el catálogo del Fabricante (Lentax, catálogo 622, rev. 28-10-2022)}
Motorreductores de engranajes con eje hueco, para montar sobre el eje de la rueda con brazo de torsión. El catálogo exige factor de seguridad del equipo $f_z\ge f_s$ (pág. 10); para mecanismos de traslación de grúas, $f_s=""" + fm(FS_LX, 2) + r"""$ con 16 a 24\,h de servicio (pág. 13; decisión interna D-TR22). Candidatos con motor de 0,75\,kW (1\,HP), 4 polos (págs. 25--26):
\begin{center}\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabularx}{\linewidth}{@{}l r r r r r r r X@{}}\toprule
Modelo & $i$ & $n_2$ [rpm] & $v_{50}$ [m/min] & Hz a 20\,m/min & $M_2$ [N\,m] & $f_z$ & $M_f/(M_2 f_z)$ & Freno [N\,m]\\\midrule
""" + "".join(f"{d['mod']} & {fm(d['i'], 2)} & {fm(d['n2'], 1)} & {fm(d['v'], 1)} & {fm(d['hz'], 1)} & {d['M2']} & {fm(d['fz'], 2)} {'\\okbox' if d['fz'] >= FS_LX else '\\nobox'} & {fm(d['ur'], 2)} & {fm(d['mb'], 1)}\\\\\n" for d in LX) + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize $M_2$: momento útil de salida con 0,75\,kW; $M_2 f_z$: capacidad de la caja según el catálogo. $M_f/(M_2 f_z)$: retención al excavar (""" + fm(M_FR, 0) + r"""\,N\,m, carro quieto) contra esa capacidad. Freno: par mínimo en el eje del motor, $M_{fm}$. Se adopta """ + LX_SEL + r""": verifica $f_z\ge f_s$ con margen y la retención queda en """ + fm([d for d in LX if d['mod'] == LX_SEL][0]['ur'], 2) + r""" de la capacidad; el variador lleva la velocidad a 20\,m/min. El par del freno no figura en el catálogo 622: lo confirma el Fabricante (catálogo 320), junto con el par estático admisible de la caja.}

\subsection{Alternativa: 2 motores en la testera del riel $z=+750$}
Candidatos con motor de 1,5\,kW (2\,HP), 4 polos, 1400\,rpm (catálogo 622, pág. 30), con el par de retención de este arreglo ($M_f=""" + fm(A2['Mf'], 0) + r"""$\,N\,m por rueda frenada):
\begin{center}\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabularx}{\linewidth}{@{}l r r r r r r r X@{}}\toprule
Modelo & $i$ & $n_2$ [rpm] & $v_{50}$ [m/min] & Hz a 20\,m/min & $M_2$ [N\,m] & $f_z$ & $M_f/(M_2 f_z)$ & Freno [N\,m]\\\midrule
""" + "".join(f"{d['mod']} & {fm(d['i'], 2)} & {fm(d['n2'], 1)} & {fm(d['v'], 1)} & {fm(d['hz'], 1)} & {d['M2']} & {fm(d['fz'], 2)} {'\\okbox' if d['fz'] >= FS_LX else '\\nobox'} & {fm(d['ur'], 2)} & {fm(d['mb'], 1)}\\\\\n" for d in LX2) + r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize Si se eligiera esta alternativa: """ + L2['mod'] + r""" $i=""" + fm(L2['i'], 2) + r"""$, el de mayor $f_z$ y menor uso de la caja al retener, y el único que da 20\,m/min a 50\,Hz. Par del freno: lo confirma el Fabricante (catálogo 320).}

\section{Referencias}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item ISO 5049-1:1994. Mobile equipment for continuous handling of bulk materials. Part 1: Rules for the design of steel structures. §3.1.7, §3.2.5 b), §3.3.4, §5.3.
\item FEM 2.131/2.132 (1997). Rules for the design of mobile equipment for continuous handling of bulk materials. §2-2.3.4, tabla T.2-5.1.3 (control).
\item Modelo estructural RISA-3D V19\_V2\_Roz: reportes de las 7 posiciones, vínculos M508--M511.
\item Lentax, catálogo 622 (motorreductores compactos a engranajes, eje hueco), edición 28-10-2022: págs. 10, 13, 25--26 y 30.
\item Fabricante: Demag, bloque de rueda DRS 200 (diámetro de rueda 200\,mm).
\item Lentax, catálogo 320 (frenos de motor): a consultar para el par del freno (S-C07).
\item Registro del subproyecto: decisiones internas D-43, D-67, D-TR9, D-TR11, D-TR12, D-TR17, D-TR18, D-TR20, D-TR21, D-TR22.
\end{itemize}
\section{Supuestos vigentes y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X X l@{}}\toprule
ID & Dato & Valor adoptado & Estado\\\midrule
S-C07 & Par del freno ($\ge$""" + fm([d for d in LX if d['mod'] == LX_SEL][0]['mb'], 1) + r"""\,N\,m en el motor) y par estático de la caja ($\ge$""" + fm(M_FR, 0) + r"""\,N\,m) del Lentax F1T3; inercia del rotor & no figuran en el catálogo 622 & a confirmar por el Fabricante\\\bottomrule
\end{tabularx}\end{center}
\textbf{Datos cerrados por decisión interna D-TR22:} vía del carro nivelada (0\,‰); servicio de 24\,h por día ($f_s=1{,}8$); trocha 1500 y entre ejes 2500\,mm; rendimiento $\eta=0{,}7$ (el catálogo de Lentax da """ + fm(ETA_LX, 2) + r""" para el F1T3); sin corrida del carro solo: el giro se toma con C-5.

\textbf{Interfaz con otras memorias:}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item La fuerza lateral de giro (""" + fm(max(GIT['H'], GIE['H']), 2) + r"""\,kN por eje) entra en la verificación de pestañas de la memoria rueda--riel del carro.
\end{itemize}
""")

porta = portada([(c[0], c[1]) for c in chk], gob,
                [('Cargas', 'RISA-3D V19\\_Roz (rozamiento cinta--puente), dividido por $\\nu$'), ('Norma', 'ISO 5049-1:1994 (rige); FEM 2.131/2.132 (control)')],
                'memorias/potencia-traslacion-carro/rev-0/calc.py', SUPS)
vals = dict(titulo='Potencia de traslación del carro del redler', subtitulo='Scrapper · ruedas motrices, retención y motor',
            titulo_corto='Potencia de traslación del carro', rev='0', fecha='14 de diciembre de 2026', clave='')
rc, err, ovf = documento(HERE, 'memoria-potencia-traslacion-carro', vals, porta, "".join(tx))
print('pdflatex', rc, err[:3], 'overfull', ovf)
