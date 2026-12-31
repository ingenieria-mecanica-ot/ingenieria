"""Sección «Verificación a fatiga» de las memorias del puente: se inserta en el .tex de resistencia (la llama Doc.compilar).
Datos: fatiga_nudos.json, fatiga_uniones.json y barras/fatiga.json. Solo redacta: no calcula tensiones."""
import importlib.util, json, math, re, sys
from pathlib import Path
import base as B, fatiga as F
from doc import fm
import doc as _doc                                            # agrega esquemas.py al camino
from esquemas import sn
AQUI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AQUI / 'nudos'))

CASO = {'E': '4.1 o 7.1', 'F': '8.2', 'C': '5.7', 'C2': '5.7', 'B': '2.1', 'G': '8.5'}
NUDO = {'NS-1': 'B', 'NS-2': 'A', 'NS-3': 'C', 'NS-4': 'D', 'NS-5': 'E', 'NS-6-C50': 'F', 'NS-6-C80': 'F2', 'NS-7': 'G', 'NS-8': 'H', 'NS-9': 'I', 'NS-10-sup': 'J1', 'NS-10-inf': 'J2'}
RAMA = {'A': ('Filete de la transversal contra el larguero', 'Filete de la columna contra el larguero'), 'B': ('Filete de la transversal contra R-ALA',),
        'G': ('Filete de la transversal contra R-ALA',), 'J1': ('Filete de la transversal contra R-ALA',), 'J2': ('Filete de la transversal contra el larguero', 'Filete de la columna contra el larguero'),
        'D': ('Filete del montante contra las diagonales', 'Filete de las diagonales Pratt', 'Filete de las diagonales Pratt')}
PERI = {'C': ('Filete del montante contra el ala del riel',), 'H': ('Filete del larguero contra la placa BLT-G', 'Filete de la columna contra la placa BS-G')}
UNI = {'RALA_flexion': 'Chapa R-ALA a flexión entre las alas del riel', 'filete_columna': 'Filete de la columna contra el ala del riel', 'g6_interfaz': 'Filete de la chapa G6 contra la columna', 'RALA': 'Filete de R-ALA contra las alas del riel',
       'saliente': 'Filete del saliente contra el ala del riel', 'transversal': 'Filete de la transversal contra R-ALA'}
MET = {'whitmore': 'whitmore', 'filetes_tubo': 'filete_tubo', 'interfazb': 'filete_viga', 'interfazc': 'filete_col'}


def _mod(p):
    sp = importlib.util.spec_from_file_location('mf_' + p.parent.name + p.stem, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def _nudo(t):
    ch = json.loads((AQUI / 'fatiga_nudos.json').read_text())[t]['chequeos']
    p = AQUI / 'nudos' / t / 'meta.py'; meta = _mod(p) if p.exists() else None; out = {}
    for k, r in ch.items():
        a, *suf = k.split('#'); num = int(re.match(r'\d+', suf[0]).group()) if suf else 1; borde = '.borde' in k
        if a.endswith('.metal_base'): n = B.NOMBRE[a[:-11]] + ': metal base en el nudo'
        elif a == 'rama': L = RAMA.get(t, ('Filete de las barras cruzadas',)); n = L[min(num, len(L)) - 1]
        elif a == 'perimetral': L = PERI[t]; n = L[min(num, len(L)) - 1]
        elif a in UNI: n = UNI[a]
        else:
            c, m = a.split('.'); n = meta.nombre(re.sub('[+-]$', '', c) + '.' + MET[m]).replace('con la cara de apoyo', 'contra')
        n += {'C': ', borde de la chapa (pie)', 'C2': ', borde de la chapa (raíz)'}.get(r['cat'], '') if borde else ', garganta' if 'garganta' in k else ''
        if r['U'] > out.get(n, dict(U=-1))['U']: out[n] = r
    return out


def datos(nombre):
    """{lugar: resultado} de la memoria (por nombre de archivo) o None."""
    n = nombre.replace('memoria-', '')
    if n.startswith('nudo-'): return _nudo(NUDO[n[5:]])
    if n.startswith('UA'):
        nom = {'EI ': 'Chapa central EI, sección ', 'HI ': 'Chapas laterales HI, sección ', 'BPJ-R ': 'Chapa interior roscada BPJ-R, sección ', 'BPJ-P ': 'Chapa exterior BPJ-P, sección '}
        cambia = lambda k: next((v + k[len(a):] for a, v in nom.items() if k.startswith(a)), k)
        return {cambia(k): r for k, r in json.loads((AQUI / 'fatiga_uniones.json').read_text()).get(n[:3], {}).items()}
    if n == 'puente-barras':
        out = {}
        for r in json.loads((AQUI / 'barras/fatiga.json').read_text()).values():
            k = B.NOMBRE[r['set']] + ', metal base'
            z = out.get(k); g = dict(pico=max(r.get('pico', 0), z['pico'] if z else 0), iso_max=max(r['iso']['U'], z['iso_max'] if z else 0))
            out[k] = {**(r if not z or r['U'] > z['U'] else z), **g}      # pico e ISO: los mayores del grupo, no los de la barra que gobierna por AISC
        return out


def _n(r, fm): return r"1{,}05\cdot10^5" if r['n'] < 6e5 else r"1{,}2\cdot10^6"
def _caso(k, r):
    if r['cat'] == 'E' and ('Whitmore' in k or 'ranura' in k or 'boca' in k): return '4.1'
    if 'neta' in k and r['cat'] in 'BC': return '2.2' if r['cat'] == 'B' else '1.5'
    return CASO[r['cat']]
def _est(q): return f"{q['pos'].title()}{' (posición simétrica)' if q['refl'] else ''}, LC~{q['lc']}"
def _donde(r): return f"barra {r['barra']}" if r.get('barra') else f"nudo {r['nudo']}" if r.get('nudo') else re.sub(r"[()']", '', 'instancia ' + r['inst'])


CATN = {'C2': "C$''$"}
def _cat(c): return CATN.get(c, c)


def _cap(r, fm):
    """(título, ecuación, referencia) de F_SR."""
    n = _n(r, fm)
    if r['cat'] == 'F': return rf"F_{{SR}} &= 690\left(\frac{{1{{,}}5}}{{n_{{SR}}}}\right)^{{0{{,}}167}} = 690\left(\frac{{1{{,}}5}}{{{n}}}\right)^{{0{{,}}167}} = \boxed{{{fm(r['FSR'], 1)}\MPa}} \ge 55\MPa", 'AISC 360-22, ap. 3, ec. A-3-2M'
    if r['cat'] == 'C2':
        h, t = r.get('h', 6), r.get('t', 12.7); R = F.rfil(h, t)
        return (rf"R_{{FIL}} &= \frac{{0{{,}}103 + 1{{,}}24\,(w/t_p)}}{{t_p^{{0{{,}}167}}}} = \frac{{0{{,}}103 + 1{{,}}24\cdot{fm(h, 1)}/{fm(t, 2)}}}{{{fm(t, 2)}^{{0{{,}}167}}}} = {fm(R, 3)} \le 1\\[2pt]"
                rf"F_{{SR}} &= 6900\,R_{{FIL}}\left(\frac{{4{{,}}4}}{{n_{{SR}}}}\right)^{{0{{,}}333}} = \boxed{{{fm(r['FSR'], 1)}\MPa}}"), 'AISC 360-22, ap. 3, ec. A-3-5M y A-3-6M'
    c, th = F.CAT[r['cat']]
    return rf"F_{{SR}} &= 6900\left(\frac{{C_f}}{{n_{{SR}}}}\right)^{{0{{,}}333}} = 6900\left(\frac{{{fm(c, 2)}}}{{{n}}}\right)^{{0{{,}}333}} = \boxed{{{fm(r['FSR'], 1)}\MPa}} \ge F_{{TH}} = {th}\MPa", 'AISC 360-22, ap. 3, ec. A-3-1M y tabla A-3.1'


def _sn(r):
    """Curva de la categoría con el punto verificado, con la misma expresión que _cap."""
    n = 1.05e5 if r['n'] < 6e5 else 1.2e6
    if r['cat'] == 'F': a = (1.5, n, r['dS'], r['FSR'], 55., 'F', 5., .167, 690.)
    elif r['cat'] == 'C2': a = (4.4, n, r['dS'], r['FSR'], 1., "C''", 5., .333, 6900. * F.rfil(r.get('h', 6), r.get('t', 12.7)))
    else: c, th = F.CAT[r['cat']]; a = (c, n, r['dS'], r['FSR'], th, r['cat'], 5., .333, 6900.)
    return sn(*a)


def _tension(r, fm):
    """(explicación, ecuaciones, referencia) de la tensión en los dos estados."""
    hi, lo, c = r['hi'], r['lo'], r['cat']; d = 'dat' in hi
    v = lambda q: q['v'][0]
    if d and r.get('sec'):
        s = B.SEC[r['sec']]; f = lambda q: [abs(q['dat'][1]), abs(q['dat'][2])]
        def ln(nm, q):
            N, My, Mz = q['dat']; base = -N * 1e3 / s['A'] / 1.5; sg = [1, 1]; mejor = min(((abs(base + a * My * 1e6 / s['Sy'] / 1.5 + b * Mz * 1e6 / s['Sz'] / 1.5 - v(q)), a, b) for a in (1, -1) for b in (1, -1)))
            a, b = ('+' if mejor[1] * My >= 0 else '-'), ('+' if mejor[2] * Mz >= 0 else '-')
            return rf"f_{{{nm}}} &= \frac{{1}}{{1{{,}}5}}\left({'-' if N >= 0 else ''}\frac{{{fm(abs(N) * 1e3, 0)}}}{{{fm(s['A'], 0)}}} {a} \frac{{{fm(abs(My), 3)}\cdot10^6}}{{{fm(s['Sy'], 0)}}} {b} \frac{{{fm(abs(Mz), 3)}\cdot10^6}}{{{fm(s['Sz'], 0)}}}\right) = {fm(v(q), 1)}\MPa"
        return ('Tensión normal en la misma esquina de la sección, en los dos estados que dan el rango. La tensión es positiva a tracción; $N$ es positivo a compresión.', [r"f &= \frac{1}{\nu}\left(-\frac{N}{A} \pm \frac{M_y}{S_y} \pm \frac{M_z}{S_z}\right)", ln('máx', hi), ln('mín', lo)], 'AISC 360-22, ap. 3, 3.2; esfuerzos: Modelo estructural')
    if d and len(hi['dat']) == 5:
        def ln(nm, q):
            N, Mi, Mo, b, t = q['dat']; x = (-N * 1e3 / (b * t), Mi * 1e6 / (t * b ** 2 / 6), Mo * 1e6 / (b * t ** 2 / 6)); m = min(((abs((x[0] + i * x[1] + j * x[2]) / 1.5 - v(q)), i, j) for i in (1, -1) for j in (1, -1)))
            a, c_ = ('+' if m[1] * Mi >= 0 else '-'), ('+' if m[2] * Mo >= 0 else '-')
            return rf"f_{{{nm}}} &= \frac{{1}}{{1{{,}}5}}\left({'-' if N >= 0 else ''}\frac{{{fm(abs(N) * 1e3, 0)}}}{{{fm(b, 1)}\cdot{fm(t, 2)}}} {a} \frac{{6\cdot{fm(abs(Mi), 3)}\cdot10^6}}{{{fm(t, 2)}\cdot{fm(b, 1)}^2}} {c_} \frac{{6\cdot{fm(abs(Mo), 4)}\cdot10^6}}{{{fm(b, 1)}\cdot{fm(t, 2)}^2}}\right) = {fm(v(q), 1)}\MPa"
        return ('Tensión normal en la sección de Whitmore de la chapa, de ancho $b_W$ y espesor $t$; $M_{ip}$ y $M_{op}$ son los momentos en el plano y fuera del plano de la chapa.', [r"f &= \frac{1}{\nu}\left(\frac{N}{b_W\,t} \pm \frac{6M_{ip}}{t\,b_W^2} \pm \frac{6M_{op}}{b_W\,t^2}\right)", ln('máx', hi), ln('mín', lo)], 'AISC 360-22, ap. 3, 3.2; esfuerzos: Modelo estructural')
    if len(hi['v']) == 3:
        w = lambda q: '(' + ';\\ '.join(fm(x, 1) for x in q['v']) + ')'
        return ('Tensión en la garganta en el mismo punto del filete: vector con sus tres componentes, del mismo método elástico que en la verificación a resistencia. El rango es el módulo de la diferencia.',
                [r"\vec f &= \frac{\vec q}{\nu\,0{,}707\,w}", rf"\vec f_1 &= {w(hi)}\MPa,\quad \vec f_2 = {w(lo)}\MPa", rf"f_{{SR}} &= |\vec f_1 - \vec f_2| = {fm(r['dS'], 1)}\MPa"], 'AISC 360-22, ap. 3, 3.2 y 3.3(b)')
    if d and len(hi['dat']) == 2:
        ln = lambda nm, q: rf"f_{{{nm}}} &= \frac{{{fm(q['dat'][0] + q['dat'][1], 1)}}}{{{fm(r['t'], 2)}}} \pm \frac{{3\cdot({fm(q['dat'][0] - q['dat'][1], 1)})}}{{{fm(r['t'], 2)}}} = {fm(v(q), 1)}\MPa"
        return ('Tensión normal en el borde de la chapa: $q_1$ y $q_2$ son las fuerzas por largo, normales a la cara de apoyo y ya divididas por $\\nu$, de los dos filetes enfrentados.', [r"f &= \frac{q_1 + q_2}{t} \pm \frac{3(q_1 - q_2)}{t}", ln('máx', hi), ln('mín', lo)], 'AISC 360-22, ap. 3, 3.2 y 3.3(c)')
    if c == 'G':
        return ('Tracción de cada bulón por la fuerza cíclica, tomada al 20\\,\\% por ser una junta pretensada; se usa la tracción total, con la carga permanente incluida, como rango; $A_t$ es el área neta de la rosca.', [r.get('At', r"A_t &= \frac{\pi}{4}(20 - 0{,}9382\cdot2{,}5)^2 = 245\,\mathrm{mm^2}"), r"f &= 0{,}20\,\frac{T}{\nu A_t}", rf"f_{{máx}} &= {fm(r['dS'], 1)}\MPa"], 'AISC 360-22, ap. 3, 3.4(b) y ec. A-3-7M')
    if c == 'F': return ('Tensión en la garganta del filete, en la esquina más exigida de la sección eficaz.', [r"f &= \frac{1}{\nu}\left(\frac{P}{t_w l_e} \pm \frac{M_{ip}}{S_{ip}} \pm \frac{M_{op}}{S_{op}}\right)", rf"f_{{máx}} &= {fm(v(hi), 1)}\MPa,\quad f_{{mín}} = {fm(v(lo), 1)}\MPa"], 'AISC 360-22 K5 y ap. 3, 3.3(b)')
    return ('Tensión normal elástica en el mismo punto, con las fuerzas de la sección de demanda divididas por $\\nu$.', [rf"f_{{máx}} &= {fm(v(hi), 1)}\MPa,\quad f_{{mín}} = {fm(v(lo), 1)}\MPa"], 'AISC 360-22, ap. 3, 3.2')


def _curvas(R, fm):
    """Diagrama rango–ciclos (ap. 3) con los puntos verificados, en pgfplots: una línea y una marca de leyenda por categoría."""
    est = {'B': 'solid', 'C': 'densely dashed', 'E': 'dashdotted', 'F': 'densely dotted', 'G': 'loosely dashed'}
    cs = [c for c in est if any(r['cat'] == c or (c == 'C' and r['cat'] == 'C2') for r in R.values())]; q = [10 ** (4.7 + i * .05) for i in range(47)]
    o = [r"\begin{figure}[H]\centering\begin{tikzpicture}\begin{axis}[width=0.74\linewidth,height=7.2cm,xmode=log,ymode=log,xmin=5e4,xmax=1e7,ymin=5,ymax=600,"
         r"ytick={5,10,20,50,100,200,500},yticklabels={5,10,20,50,100,200,500},grid=major,grid style={black!12},tick label style={font=\small},label style={font=\small},"
         r"xlabel={Ciclos $n_{SR}$},ylabel={Rango de tensión (MPa)},legend style={at={(1.03,1)},anchor=north west,draw=none,font=\small,cells={anchor=west}}]"]
    for c in cs: o.append(rf"\addplot[thick,{est[c]}] coordinates {{" + ' '.join(f"({n:.0f},{F.fsr(c, n)[0]:.2f})" for n in q) + rf"}}; \addlegendentry{{Categoría {c}}}")
    o.append(r"\addplot[only marks,mark=*,mark size=1.6pt,bad] coordinates {" + ' '.join(f"({r['n']:.0f},{max(r['dS'], 5):.2f})" for r in R.values()) + r"}; \addlegendentry{Puntos verificados}")
    return '\n'.join(o) + "\n\\end{axis}\\end{tikzpicture}\n\\caption{Rango admisible $F_{SR}$ de cada categoría (AISC 360-22, apéndice 3) y puntos verificados. Los de categoría C$''$ se comparan con su propia ecuación. Un punto por debajo de 5 MPa se dibuja en el borde inferior.}\\end{figure}\n"


def sensibilidad(nombre, fm):
    if not nombre.startswith('memoria-nudo-'): return ''
    t = NUDO[nombre[13:]]; C = json.loads((AQUI / 'fatiga_nudos_con_M.json').read_text())[t]['chequeos']
    m = [r for k, r in C.items() if not k.endswith('.metal_base')]; u = max((r['U'] for r in m), default=0); n = sum(r['U'] > 1 for r in m)
    fin = f'{n} verificaciones superan 1 y la mayor llega a {fm(u, 2)}' if n > 1 else f'una verificación supera 1 y llega a {fm(u, 2)}' if n else f'la mayor llega a {fm(u, 2)} y todas verifican'
    return (r"\item Sensibilidad: el modelo supone nudos rígidos y reporta momentos en el extremo de las diagonales. Si las chapas los tomaran completos, " + fin + ('. La mayor parte es flexión fuera del plano de la chapa; por ser delgada, no llega a tomar completo ese momento, y la norma no da la fracción que toma' if n else '') +
            r". \hfill\textit{Decisión interna D-134}" + '\n')


def seccion(R, fm, tabla, chequeo, paso, al, extra=''):
    ctl = {k: r for k, r in R.items() if r.get('control')}; R = {k: r for k, r in R.items() if k not in ctl}
    L = sorted(R.items(), key=lambda z: -z[1]['U']) + sorted(((k + ' (control)', r) for k, r in ctl.items()), key=lambda z: -z[1]['U'])
    s = r"""\needspace{24\baselineskip}\section{Verificación a fatiga}\label{sec:fat}
\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Rige AISC 360-22, apéndice 3; ISO 5049-1 §7 va como control. \hfill\textit{Decisión interna D-122}
\item Cada punto (barra, chapa, filete o bulón) lleva su propia categoría y su propia tensión. \hfill\textit{Decisión interna D-123}
\item Cargas de servicio: combinaciones LC~8 a 17 del modelo (caso I) divididas por $\nu = 1{,}5$. \hfill\textit{Decisión interna D-125}
\item El rango es el máximo menos el mínimo de la tensión en un mismo punto, entre las 7 posiciones del carro, sus simétricas y las diez combinaciones. \hfill\textit{Decisiones internas D-125 y D-127}
\item Ciclos en la vida útil: $1{,}05\cdot10^5$. Si el rango con el carro quieto supera el 25\,\% del total, se usan $1{,}2\cdot10^6$ ciclos con el rango total. \hfill\textit{Decisión interna D-125}
\item En las diagonales se toman los esfuerzos normales y de corte del extremo, sin momentos, para las uniones; la tensión de la barra sí incluye los momentos. \hfill\textit{Decisión interna D-107}
""" + extra + r"""\end{enumerate}
"""
    s += tabla('Símbolo & Unidad & Significado & Origen', [r'$f_{SR}$ & MPa & Rango de tensión en el punto & Cálculo', r'$F_{SR}$ & MPa & Rango admisible & AISC 360-22, ap. 3', r'$F_{TH}$ & MPa & Umbral de la categoría & Tabla A-3.1',
        r'$C_f$ & --- & Constante de la categoría & Tabla A-3.1', r'$n_{SR}$ & --- & Ciclos en la vida útil & Decisión interna D-125', r"$R_{FIL}$ & --- & Reducción por la raíz del filete (categoría C$''$) & Ec. A-3-6M",
        r'$w$, $t_p$ & mm & Cateto del filete y espesor de la chapa & Norma, CAD', r'$\kappa$ & --- & Tensión mínima sobre máxima, con signo & ISO 5049-1 §7'], '@{}llp{6.6cm}p{4.6cm}@{}', 'Símbolos de la verificación a fatiga.', size='footnotesize')
    s += _curvas(R, fm)
    s += tabla(r"Lugar & Caso & Cat. & $f_{SR}$ & Quieto & $n_{SR}$ & $F_{SR}$ & DCR & ISO", [
        f"{'\\textbf{' + k + '}' if i == 0 else k} & {_caso(k, r)} & {_cat(r['cat'])} & {fm(r['dS'], 0)} & {fm(r['dQ'], 0)} & ${_n(r, fm)}$ & {fm(r['FSR'], 0)} & {fm(r['U'], 2)} & {fm(r.get('iso_max', r['iso']['U']), 2) if r.get('iso') else '---'}" for i, (k, r) in enumerate(L)],
        '@{}p{5.6cm}ccrrrrcc@{}', 'Resumen de fatiga (MPa). \\emph{Quieto}: rango con el carro en una misma posición. \\emph{ISO}: uso del control' + (', el mayor del grupo' if any('iso_max' in r for r in R.values()) else '') + '.', size='footnotesize')
    p = max((r.get('pico', 0) for r in R.values()), default=0)
    if p: s += al(rf"\frac{{|f|_{{máx}}}}{{0{{,}}66\,F_y}} &= {fm(p, 3)} {'\\le' if p <= 1 else '>'} 1") + r"\hfill{\footnotesize\itshape\color{black!60}Tensión pico del metal base: AISC 360-22, ap. 3, 3.1}\par" + '\n'
    if ctl: s += r"Las filas rotuladas \emph{control} descuentan los agujeros (caso 1.5, categoría C). En una junta de deslizamiento crítico la fuerza pasa por fricción y rige la sección bruta (caso 2.1, categoría B). \hfill\textit{Decisión interna D-133}\par" + '\n'
    pc = max((r.get('pico', 0) for r in ctl.values()), default=0)
    if pc > 1: s += rf"En la sección neta, con toda la fuerza en la primera fila de bulones, la tensión máxima de servicio llegaría a {fm(pc, 2)} veces $0{{,}}66\,F_y$.\par" + '\n'
    vistos = set()
    for k, r in L:
        if r['cat'] in vistos or r['U'] < .02 or r.get('control'): continue
        vistos.add(r['cat']); ex, eq, ref = _tension(r, fm); cap, rc = _cap(r, fm)
        s += chequeo(k, f"{_donde(r)}", f"${fm(r['dS'], 1)}\\MPa$", f"${fm(r['FSR'], 1)}\\MPa$", r['U'])
        s += paso('Tensión en los dos estados', al(*eq), ref, ex)
        s += paso('Rango y ciclos', al(rf"f_{{SR}} &= f_{{máx}} = {fm(r['dS'], 1)}\MPa,\quad n_{{SR}} = {_n(r, fm)}"), 'AISC 360-22, ap. 3, 3.4', 'Se toma la mayor cantidad de ciclos.') if r['cat'] == 'G' else paso('Rango y ciclos', al(rf"f_{{SR}} &= {fm(r['dS'], 1)}\MPa,\quad f_{{SR,quieto}} = {fm(r['dQ'], 1)}\MPa = {fm(r['dQ'] / max(r['dS'], 1e-9), 4 if abs(r['dQ'] / max(r['dS'], 1e-9) - .25) < .001 else 3)}\,f_{{SR}}\ \Rightarrow\ n_{{SR}} = {_n(r, fm)}"), 'Decisión interna D-125', f"Estados: {_est(r['hi'])}; {_est(r['lo'])}.")
        s += paso(f"Rango admisible, categoría {_cat(r['cat'])} (caso {_caso(k, r)})", al(cap), rc, 'Rango que la categoría admite para esa cantidad de ciclos.', fig=_sn(r))
        s += paso('Uso', al(rf"U &= \frac{{f_{{SR}}}}{{F_{{SR}}}} = \frac{{{fm(r['dS'], 1)}}}{{{fm(r['FSR'], 1)}}} = \boxed{{{fm(r['U'], 2)}}}"), 'AISC 360-22, ap. 3, 3.3', 'Cociente entre el rango calculado y el admisible.')
        if r.get('iso'):
            q = r['iso']; s += paso('Control ISO 5049-1', al(rf"\kappa &= {fm(q['kappa'], 2)},\quad \sigma_D = {fm(q['cap'], 1)}\MPa,\quad U_{{ISO}} = \frac{{{fm(q['U'] * q['cap'], 1)}}}{{{fm(q['cap'], 1)}}} = {fm(q['U'], 2)}"), 'ISO 5049-1 §7.3, ' + ('tabla~24' if r['cat'] == 'F' else 'tablas~20 y 21') + f", clase {q['clase']}", 'Informativo: no rige. Se informa el punto más exigido para este control, que puede no ser el del rango.')
    return s


RAIZ = r"""\item En los filetes perimetrales de tubo, de un solo lado, se verifica la garganta (caso 8.2). El caso 5.7 pide un par de filetes en caras opuestas y no cubre esa raíz. La sección de Whitmore se asimila al caso 4.1. \hfill\textit{Interpretación}
"""
SIN = r"""\needspace{24\baselineskip}\section{Verificación a fatiga}\label{sec:fat}
Por el modelo estructural no pasa ninguna fuerza por esta unión: no hay rango de tensión cíclico que verificar (AISC 360-22, apéndice 3, 3.1). La carga mínima usada en la verificación a resistencia es estática.
"""


def insertar(tex, nombre):
    import doc as D
    if r'\label{sec:fat}' in tex: return tex
    R = datos(nombre)
    if R is None: return tex
    sec = seccion(R, D.fm, D.tabla, D.chequeo, D.paso, D.al, sensibilidad(nombre, D.fm) + RAIZ) if R else SIN
    i = max(tex.rfind(r'\section{Supuestos vigentes'), tex.rfind(r'\section{Conclusiones, supuestos')); assert i > 0, nombre
    tex = tex[:i] + sec + tex[i:]
    for a, b in ((r'\} *la verificación a fatiga; ', '} '), (r', la verificación a fatiga(?=[.;])', ''), (r'(\} *)(la )?fatiga de (la unión|las barras); ', r'\1'), (r'(\} *)la fatiga de la unión, ', r'\1'), (r',? y la (fatiga de la unión|verificación a fatiga)', ''),
                 (r'\\item Pendiente: verificación a fatiga de las barras\.\n', lambda m: rf"\item A fatiga, el uso mayor es {D.fm(max(r['U'] for r in R.values()), 2)} ({max(R.items(), key=lambda z: z[1]['U'])[0]})." + '\n'), (r'a resistencia estática', 'a resistencia y a fatiga'),
                 (r'(\\newcommand\{\\Titulo\}\{Nudo .*?: resistencia)\}', r'\1 y fatiga}'), (r'(\\newcommand\{\\Titulo\}\{Brida lateral BLT a la testera: resistencia)\}', r'\1 y fatiga}'),
                 (r'(\\newcommand\{\\Titulo\}\{Nudo NS-8.*?): soldaduras de las barras\}', r'\1: resistencia y fatiga}'), (r'(Barras del puente recuperador: resistencia|Barras del puente, resistencia)(?=\})', r'\1 y fatiga'), (r'Se verifican a resistencia todas', 'Se verifican a resistencia y a fatiga todas'),
                 (r'La fatiga de la unión\. ', ''), (r'(Fuera del alcance: )la fatiga de la unión, ', r'\1'), (r'cartela G1, .*?; resistencia\. ', lambda m: m[0].replace('; resistencia.', '; resistencia y fatiga.'))):
        tex = re.sub(a, b, tex)
    n = int(re.search(r'\\newcommand\{\\Rev\}\{(\d+)\}', tex).group(1)) + 1
    tex = re.sub(r'(\\newcommand\{\\Rev\}\{)\d+', rf'\g<1>{n}', tex, 1).replace('22 de diciembre de 2026', '23 de diciembre de 2026')
    fila = f"{n} & 23 dic 2026 & Emisión con la verificación a fatiga." + r'\\'
    if re.search('UA[13-7]-', nombre):                     # D-CR17: bulones ISO 7412/7414/7416 y STEP del 24 dic
        if 'UA5' in nombre: fila = f"{n} & 24 dic 2026 & Emisión con la verificación a fatiga, los nervios BLT-G3 y bulones ISO 7412." + r'\\'
        else:
            fila += '\n' + f"{n + 1} & 24 dic 2026 & Emisión con bulones ISO 7412, tuercas ISO 7414 y arandelas ISO 7416." + r'\\'
            tex = re.sub(r'(\\newcommand\{\\Rev\}\{)\d+', rf'\g<1>{n + 1}', tex, 1)
        tex = tex.replace('23 de diciembre de 2026', '24 de diciembre de 2026')
    m = list(re.finditer(rf'^{n - 1} & 2\d dic 2026.*?\\\\', tex, re.M)); assert m, nombre
    tex = tex[:m[-1].end()] + '\n' + fila + '\n' + tex[m[-1].end():]
    v = int(re.search(r'\\newcommand\{\\Rev\}\{(\d+)\}', tex).group(1)) + 1          # reemisión única con RISA V28
    tex = re.sub(r'(\\newcommand\{\\Rev\}\{)\d+', rf'\g<1>{v}', tex, 1); tex = re.sub(r'2[34] de diciembre de 2026', '30 de diciembre de 2026', tex)
    j = max(x.end() for x in re.finditer(rf'^{v - 1} & 2\d dic 2026.*?\\\\', tex, re.M)); tex = tex[:j] + '\n' + f'{v} & 30 dic 2026 & Emisión con las corridas V28, cuerpos libres, diagramas de esfuerzos y tensiones.' + r'\\' + tex[j:]
    if R:
        k, r = max(((k, r) for k, r in R.items() if not r.get('control')), key=lambda z: z[1]['U']); j = tex.index(r'\bottomrule', tex.index(r'\begin{titlepage}'))
        i0 = tex.index(r'\midrule', tex.index(r'\begin{titlepage}')); cab = tex[i0:j]; p = max((x.get('pico', 0) for x in R.values() if not x.get('control')), default=0)
        u0 = max(float(x.replace('{,}', '.')) for x in re.findall(r'& (?:\\textbf\{)?(\d+(?:\{,\}|\.)\d+)', cab)); f = f"Fatiga (AISC 360-22, ap.~3): {k}"
        if r['U'] > u0: cab = re.sub(r'\\textbf\{((?:[^{}]|\{[^{}]*\})*)\}', r'\1', cab); f = rf'\textbf{{{f}}}'      # la negrita marca la que gobierna
        tex = tex[:i0] + cab + f"{f} & {D.fm(r['U'], 2)} & {D.estado(r['U'])}\\\\\n" + (f"Fatiga: tensión máxima de servicio (AISC 360-22, ap.~3, 3.1) & {D.fm(p, 3)} & {D.estado(p)}\\\\\n" if p > 1 else '') + tex[j:]
    return tex


if __name__ == '__main__':                                              # python3 lib/memfatiga.py : agrega la sección a los .tex emitidos y compila
    import doc as D
    from concurrent.futures import ThreadPoolExecutor
    def uno(p):
        t = insertar(p.read_text(encoding='utf-8'), p.stem); return p.stem, D.compilar_tex(D._genero(t), p.parent, p.stem)
    ps = [p for p in sorted(AQUI.glob('**/salida/memoria-*.tex')) if not sys.argv[1:] or any(a in p.stem for a in sys.argv[1:])]
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(uno, ps): print(*r)


def propuesta_neta(uni, piezas, extra=''):
    """Sección «Propuestas» cuando el control a fatiga de la sección neta pasa de 1: espesor que lo llevaría a 1 (tensión proporcional a 1/t).
    piezas: [(clave sin ' neta', nombre, espesor de cada chapa en mm)]."""
    J = json.load(open(Path(__file__).resolve().parents[1] / 'fatiga_uniones.json'))[uni]
    com = (6.35, 9.5, 12.7, 15.9, 19.1, 22.2, 25.4, 28.6, 31.8, 38.1); fil = []
    for k, nom, t in piezas:
        b, n = J[k + ' bruta'], J[k + ' neta']; u = max(n['U'], n['iso']['U']); tn = next((x for x in com if x >= t * u), None)
        alt = rf"{fm(tn, 2)} & {fm(n['U'] * t / tn, 2)} / {fm(n['iso']['U'] * t / tn, 2)}" if tn else rf"\multicolumn{{2}}{{c}}{{{fm(t * u, 0)} mm, no practicable}}"
        fil.append(rf"{nom} & {fm(t, 2)} & {fm(b['U'], 2)} / {fm(b['iso']['U'], 2)} & {fm(n['U'], 2)} / {fm(n['iso']['U'], 2)} & {alt}\\")
    return r"""\section{Propuestas}\label{sec:prop}
La unión trabaja por rozamiento: a fatiga rige la sección bruta, que verifica (AISC 360-22, tabla A-3.1, caso 2.1; Decisión interna D-133). El control de la sección neta, que descuenta los agujeros como si no hubiera rozamiento, pasa de 1. La tabla da el espesor que lo llevaría por debajo de 1, con las mismas fuerzas y la tensión inversamente proporcional al espesor.

\begin{table}[H]\centering\small\caption{Alternativa para el control de la sección neta. Usos a fatiga: AISC 360-22 / ISO 5049-1.}
\setlength{\tabcolsep}{4.5pt}\begin{tabular}{@{}lccccc@{}}\toprule Pieza & Vigente [mm] & Bruta (rige) & Neta (control) & Alternativa [mm] & Neta con la alternativa\\\midrule
""" + '\n'.join(fil) + r"""
\bottomrule\end{tabular}\end{table}
""" + extra + r"""
\textbf{Recomendación.} Mantener los espesores vigentes. La condición es el apriete controlado de los bulones, que sostiene el rozamiento.
"""


def propuesta_chapas(tipo, nombre):
    """Sección «Propuestas» del nudo cuando el control ISO a fatiga pasa de 1. Alternativas de espesor recalculadas con fatiga_nudos.py (PUENTE_T_CH)."""
    A = Path(__file__).resolve().parents[1]; J = {t: json.load(open(A / f'fatiga_nudos{s}.json')).get(tipo, {}).get('chequeos', {}) for t, s in ((6.35, ''), (7.94, '_t7.94'), (9.53, '_t9.53'))}
    malos = {k: r for k, r in J[6.35].items() if r['iso']['U'] > 1 and not r.get('control')}
    if not malos: return ''
    fil, vis, otros = [], set(), []
    for k, r in sorted(malos.items(), key=lambda z: -z[1]['iso']['U']):
        if not k.endswith('.whitmore#1'): otros.append((k, r)); continue
        c = k.split('.')[0].rstrip('+-')
        if c in vis: continue
        vis.add(c); par = lambda t: rf"{fm(J[t][k]['U'], 2)} / {fm(J[t][k]['iso']['U'], 2)}"
        fil.append(rf"{nombre(c)} & {par(6.35)} & {par(7.94)} & {par(9.53)}\\")
    s = r"""\needspace{16\baselineskip}\section{Propuestas}\label{sec:prop}
La fatiga verifica por AISC 360-22, que rige. El control con ISO 5049-1 pasa de 1 en los lugares de esta sección. \hfill\textit{Decisiones internas D-122 y D-151}
"""
    if fil: s += r"""
\begin{table}[H]\centering\small\caption{Espesor de chapa: uso a fatiga en la sección de Whitmore, AISC 360-22 / ISO 5049-1, con las mismas fuerzas.}
\begin{tabular}{@{}lccc@{}}\toprule Chapa & 6.35 mm (vigente) & 7.94 mm & 9.53 mm\\\midrule
""" + '\n'.join(fil) + r"""
\bottomrule\end{tabular}\end{table}

\textbf{Recomendación.} """ + (r"Chapa G5 de 7.94~mm: es la más exigida a fatiga, y con ese espesor cumple también el control." if 'G5' in vis else '') + (
        r" Las demás se mantienen en 6.35~mm: por AISC quedan por debajo de 0.50 y el control apenas pasa de 1." if vis - {'G5'} else '') + '\n'
    for k, r in otros:
        s += rf"""
\textbf{{Pared del cordón junto al nudo.}} Uso {fm(r['U'], 2)} por AISC 360-22 y {fm(r['iso']['U'], 2)} en el control. Bajarlo de 1 pide un tubo de pared mayor en todo el cordón. Se recomienda mantener el tubo vigente.
"""
    return s
