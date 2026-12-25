"""Memoria 03 — Unión cinta–puente, Rev. 6 (14 dic 2026, formato C de D-89; opción B de D-87). Base Rev. 5 (10 dic 2026): geometría final de los STEP UCP Fijo/Móvil del 10/12 20:59,
RISA V19_V2 + V19_Roz, ISO 5049-1 (rige), CIRSOC 301-2018 (control) y Shigley 9.ª ed. (control), desarrollo completo.
Uso: python build.py  (corre calc.py dos veces y figuras.py; arma la memoria con plantillas/plantilla_memoria.tex)."""
import json, re, sys, os, subprocess
from pathlib import Path
_H = Path(__file__).resolve().parent
sys.path.insert(0, str(_H.parent.parent / '_cargas-v19'))
import memlib
memlib.PLANT = _H / 'plantilla-r1'   # shortcut: plantilla Rev. 1 fijada; pasar a la Rev. 2 (formato C nativo) en la próxima revisión
from memlib import fm, pct, estado, fila, build
from espesores import TAS, TCV, PULG
PA, PC = PULG[TAS], PULG[TCV]
L_POSTE = f'{12.7 - TAS:.2f}'.replace('.', ',')

ENV = dict(os.environ, PYTHONIOENCODING='utf-8')
subprocess.run([sys.executable, 'calc.py'], check=True, capture_output=True, cwd=_H, env=ENV)
subprocess.run([sys.executable, 'calc.py'], check=True, capture_output=True, cwd=_H, env=dict(ENV, DATOS='V19_Roz'))
D = json.load(open(_H / 'checks_v5.json', encoding='utf-8'))
DR = json.load(open(_H / 'checks_v5_roz.json', encoding='utf-8'))
KV = {c['id']: c for c in D['checks']}; KR = {c['id']: c for c in DR['checks']}
SHV = {s['id']: s for s in D['SH']}; SHR = {s['id']: s for s in DR['SH']}
def _pick(i):                       # una sola corrida y combinación por verificación: la que da el mayor uso
    v, r = KV.get(i), KR.get(i)
    if r is None or (v is not None and (v['tipo'] == 'fatiga' or v['U'] >= r['U'])):
        return dict(v, fuente='V19\\_V2')
    return dict(r, fuente='V19\\_Roz', titulo=r['titulo'].replace('V19_Roz', 'V19\\_Roz'), nota=r['nota'].replace('RISA V19_Roz', 'RISA V19\\_Roz').replace('RISA V2', 'RISA V19\\_Roz').replace(' Sin rozamiento cinta–puente (D-61).', ''))
K = {i: _pick(i) for i in set(KV) | set(KR) if not i.startswith('R')}
def SHp(i):                         # Shigley: el menor n de las dos corridas
    a, b = SHV.get(i), SHR.get(i)
    return min([x for x in (a, b) if x], key=lambda s: s['n'])
geo = D['geo']; FAT = D['FAT']
subprocess.run([sys.executable, 'figuras.py', ','.join(['F6bC', 'S10', 'S9gbC', 'F12', 'S9fbC', 'F3', 'S15', 'F11', 'S10P', 'F10bC', 'S1', 'S9gA', 'F1', 'S4', 'S9fA', 'S11bC'])],
               check=True, capture_output=True, cwd=_H, env=ENV)

def tx(s, dec=False):
    s = s or ''
    for a, b in (('&', r'\&'), ('%', r'\%'), ('#', r'\#')):
        s = s.replace(a, b)
    s = re.sub(r'([\w\-]+)\.(json|py)\b', lambda m: r'\texttt{' + m.group(1).replace('_', r'\_') + '.' + m.group(2) + '}', s)
    s = re.sub(r"([A-Za-zσταβκνφ]+'*)_([A-Za-z0-9]+(?:,[a-z]+)?)", lambda m: r'\ensuremath{' + m.group(1) + '_{' + m.group(2) + '}}', s)
    if dec:
        s = re.sub(r'§(\d+)\.(\d+)(?:\.(\d+))?', lambda m_: '§' + m_.group(0)[1:].replace('.', '\u2024'), s)
        s = re.sub(r'(\d)\.(\d)', r'\1{,}\2', s)
    return s.replace('\u2024', '.')
UNI = r"""\usepackage{newunicodechar}
\newunicodechar{σ}{\ensuremath{\sigma}}\newunicodechar{τ}{\ensuremath{\tau}}\newunicodechar{κ}{\ensuremath{\kappa}}
\newunicodechar{ν}{\ensuremath{\nu}}\newunicodechar{φ}{\ensuremath{\phi}}\newunicodechar{√}{\ensuremath{\surd}}\newunicodechar{π}{\ensuremath{\pi}}\newunicodechar{μ}{\ensuremath{\mu}}
\newunicodechar{≤}{\ensuremath{\le}}\newunicodechar{≥}{\ensuremath{\ge}}\newunicodechar{²}{\ensuremath{^2}}
\newunicodechar{³}{\ensuremath{^3}}\newunicodechar{⁴}{\ensuremath{^4}}\newunicodechar{÷}{\ensuremath{\div}}
\newunicodechar{−}{\ensuremath{-}}\newunicodechar{·}{\ensuremath{\cdot}}\newunicodechar{×}{\ensuremath{\times}}
\newunicodechar{→}{\ensuremath{\to}}\newunicodechar{″}{\ensuremath{''}}\newunicodechar{±}{\ensuremath{\pm}}
\newunicodechar{½}{\ensuremath{\tfrac12}}\newunicodechar{¼}{\ensuremath{\tfrac14}}\newunicodechar{⅜}{\ensuremath{\tfrac38}}\newunicodechar{⅔}{\ensuremath{\tfrac23}}\newunicodechar{′}{\ensuremath{'}}
\tikzset{pz/.style={draw=acero,fill=acero!18,line width=0.5pt},pn/.style={draw=nueva!80!black,fill=nueva!35,line width=0.5pt},
 upn/.style={draw=black!60,fill=black!4,line width=0.4pt,dashed},ct/.style={<->,>=stealth,line width=0.3pt},
 fz/.style={->,>=stealth,line width=0.9pt,draw=blue!60!black},rx/.style={->,>=stealth,line width=0.9pt,draw=red!60!black}}"""

# ---------------------------------------------------------------- configuración final
GRP = json.load(open(_H / 'grapa.json', encoding='utf-8'))
for c_ in GRP['checks']:
    K[c_['id']] = dict(c_, tipo='fatiga' if c_['id'] in ('G8', 'G12b', 'G12f') else 'estática', Uc=None, FS=None, nu_cota=False,
                       fuente='V19\\_V2 / V19\\_Roz', grupo='Deslizante B')
AI = json.load(open(_H / 'aisc.json', encoding='utf-8'))
NUEVOS = ('G13', 'G14', 'G15', 'S15t', 'S15bs', 'S15g')
QUE_N = {'G13': 'Si el rozamiento no alcanzara, el bulón de la grapa tomaría la fuerza por corte; se verifica como respaldo.',
         'G14': 'El bulón apoya contra el agujero de la grapa y del asiento; se verifica el aplastamiento y el desgarro hacia el borde.',
         'G15': 'La tracción del bulón empuja la arandela contra la grapa; se verifica que no la perfore.',
         'S15t': 'Los bulones del fijo reciben tracción por la fuerza transversal y el momento transversal; se verifica con el efecto palanca.',
         'S15bs': 'La chapa vertical del fijo podría desgarrarse en bloque desde los agujeros hacia el borde.',
         'S15g': 'Los agujeros del fijo deben respetar la separación y las distancias mínimas al borde.'}
for i_, t_ in (('G13', 'Bulón de la grapa: corte si desliza (respaldo)'), ('G14', 'Agujero de la grapa y del asiento: aplastamiento y desgarro'),
               ('G15', 'Asiento del deslizante: punzonado bajo la arandela'), ('S15t', 'Bulones del fijo: tracción con palanca'),
               ('S15bs', 'Chapa vertical ½″ del fijo: bloque de corte'), ('S15g', 'Fijo: separación y bordes de los agujeros')):
    K[i_] = dict(id=i_, titulo=t_, ref=AI[i_]['ref'], eq=AI[i_]['eq'], U=AI[i_]['dcr'], tipo='estática', Uc=None, FS=None, nu_cota=False,
                 nota='', que=QUE_N[i_], pasos=[], rz=(K['S15'].get('rz') if i_.startswith('S15') else K['G3'].get('rz')),
                 fuente='V19\\_Roz', grupo='Deslizante B')
FIJO = ['K1', 'S3', 'S4', 'S5', 'K3', 'S6', 'S7', 'S8', 'S8b', 'S8c', 'S10', 'S10P', 'S15', 'S15t', 'S15bs', 'S15g',
        'S9A', 'S9cA', 'S9dA', 'S9eA', 'S9fA', 'S9gA', 'S11A', 'S12A', 'F1', 'F3', 'F9', 'F11', 'F12', 'F5A', 'F6A', 'F10A']
DESL = ['K2', 'S4b', 'S10b', 'S9bC', 'S9cbC', 'S9ebC', 'S9fbC', 'S9gbC', 'S11bC', 'S12bC',
        'F2', 'F12b', 'F5bC', 'F6bC', 'F10bC'] + [c_['id'] for c_ in GRP['checks'] if c_['id'] != 'G12c'] + ['G13', 'G14', 'G15']
REC = [K[i] for i in FIJO + DESL if i in K and K[i]['U'] > 0]
est_ = [c for c in REC if c['tipo'] != 'fatiga']; fat_ = [c for c in REC if c['tipo'] == 'fatiga']
cs, cf = max(est_, key=lambda c: c['U']), max(fat_, key=lambda c: c['U'])
Us, Uf = cs['U'], cf['U']
NOV = [c for c in REC if c['U'] > 1]
uF = max(K[i]['U'] for i in FIJO if i in K); uD = max(K[i]['U'] for i in DESL if i in K)
c = lambda i: K[i]
CAB = r"""
\usepackage{needspace}\usepackage{tabularx}\usepackage{longtable}
\definecolor{banda}{HTML}{EEF4EF}
\providecolor{ok}{HTML}{0A6836}\providecolor{bad}{HTML}{B3261E}
\newcommand{\okbox}{\fcolorbox{ok}{white}{\scriptsize\bfseries\textcolor{ok}{OK}}}
\newcommand{\nobox}{\fcolorbox{bad}{white}{\scriptsize\bfseries\textcolor{bad}{NO}}}
\newcommand{\chequeo}[6]{\par\needspace{14\baselineskip}\bigskip\noindent
  {\setlength{\fboxsep}{6pt}\colorbox{banda}{\begin{minipage}{\dimexpr\linewidth-12pt}
  \begin{tabularx}{\linewidth}{@{}X l l c c@{}}
  {\bfseries #1} & {\scriptsize\color{black!60}Demanda} & {\scriptsize\color{black!60}Capacidad} & {\scriptsize\color{black!60}DCR} & \\[-1pt]
  {\footnotesize\itshape\color{black!65}#2} & {\small #3} & {\small #4} & \textbf{#5} & #6
  \end{tabularx}\end{minipage}}}\par\nopagebreak\medskip}
\newcommand{\paso}[4]{\par\noindent\begin{minipage}{\linewidth}\textbf{\small #1}\par
  \ifx&#2&\else{\small\color{black!75}#2\par}\fi #3
  \ifx&#4&\else\hfill{\footnotesize\itshape\color{black!60}#4}\par\fi\end{minipage}\par\medskip}
\newcommand{\control}[1]{\par\noindent{\footnotesize\color{black!70}\textbf{Controles.} #1}\par\medskip}
"""
_NUM = r'(-?\d+(?:[.,]\d+)?)'
def _dc(eq):
    """Demanda y capacidad del final de la ecuación: '... = X [unidad] ≤ [símbolo = ... =] Y [unidad]' (la última desigualdad)."""
    eq = eq or ''
    m_ = list(re.finditer(r'=\s*' + _NUM + r'\s*(MPa|kN|mm|N)?\s*(?:≤|<=)', eq))
    if not m_:
        return None
    d_, ud = m_[-1].group(1), m_[-1].group(2)
    seg = re.sub(r'\s\([^()]*(?:\([^()]*\)[^()]*)*\)\s*$', '', eq[m_[-1].end():].split(';')[0])
    cs_ = list(re.finditer(r'(?:^|=)\s*' + _NUM + r'\s*(MPa|kN|mm|N)?\s*$', seg.strip())) or list(re.finditer(r'=\s*' + _NUM + r'\s*(MPa|kN|mm|N)?', seg))
    if not cs_:
        return None
    c_, uc = cs_[-1].group(1), cs_[-1].group(2)
    return float(d_.replace(',', '.')), float(c_.replace(',', '.')), (ud or uc or '')
def _esc(s):
    """Texto de pasos y 'que': escapa el % suelto (fuera de LaTeX)."""
    return re.sub(r'(?<!\\)%', r'\\%', s or '')
def _al(filas):
    return (r"\par\vspace{2pt}\hspace*{1.2em}$\displaystyle\begin{aligned}" + "\\\\[3pt]\n".join(filas)
            + r"\end{aligned}$\par\vspace{2pt}")
def _paso(p):
    return f"\\paso{{{_esc(p['t'])}}}{{{_esc(p['e'])}}}{{{_al(p['q'])}}}{{{_esc(p['r'])}}}\n"
CASO = {'I': ('I', '1,5'), 'II': ('II', '1,33'), 'III': ('III', '1,2')}
def _caso_lc(lc):
    lc = int(lc)
    return 'I' if 8 <= lc <= 17 else 'II' if (18 <= lc <= 53 or 97 <= lc <= 132) else 'III'
def _comb(k_):
    rz = k_.get('rz')
    if rz:
        cs_ = rz.get('caso') or _caso_lc(rz['lc'])
        return f"Barra {rz['barra']} · LC {rz['lc']} (caso {cs_}, $\\nu={CASO[cs_][1]}$) · {tx(rz['corrida'].replace('_', ' '))}"
    if k_['tipo'] == 'fatiga':
        return 'Caso I de las 7 posiciones del carro, cargas de servicio'
    return ''
def _rz(k_):
    rz = k_.get('rz')
    if not rz or rz.get('est') == '—':
        return ''
    if rz.get('grapa'):
        v = [('F_{up}', rz['Fup'], 'kN', 'levantamiento'), ('F_t', rz['Ft'], 'kN', 'fuerza transversal'), ('F_x', rz['Fx'], 'kN', 'fuerza a lo largo de la cinta')]
        lugar = f"fuerza de la cinta sobre el apoyo {rz['barra']}"
    elif rz.get('iface'):
        v = [('F_v', rz['Fv'], 'kN', 'vertical'), ('F_t', rz['Ft'], 'kN', 'transversal'), ('M_y', rz['My'], 'kN\\,m', 'transversal'), ('M_z', rz['Mz'], 'kN\\,m', 'longitudinal')]
        lugar = f"fuerza de la cinta sobre el poste {rz['barra']} y esfuerzos del poste en la estación {rz['est']} (cabeza)"
    else:
        v = [('N', rz['N'], 'kN', ''), ('V_y', rz['Vy'], 'kN', ''), ('V_z', rz['Vz'], 'kN', ''), ('T', rz['T'], 'kN\\,m', ''), ('M_y', rz['My'], 'kN\\,m', ''), ('M_z', rz['Mz'], 'kN\\,m', '')]
        lugar = f"barra {rz['barra']}, estación {rz['est']} ({'base' if str(rz['est']) in '12' else 'cabeza'})"
    cs = [f"${s}={fm(x, 2)}\\,\\mathrm{{{u}}}$" for s, x, u, _ in v]
    cells = ' \\\\ '.join(' & '.join(cs[j:j + 3]) for j in range(0, len(cs), 3))
    return (f"\\par\\noindent{{\\small\\textbf{{Esfuerzos de RISA}} ($\\times\\nu$; {lugar}):}}\\par\\vspace{{1pt}}"
            f"{{\\small\\begin{{tabular}}{{@{{\\hspace{{1.2em}}}}lll@{{}}}}{cells}\\end{{tabular}}}}\\par\\medskip\n")
def chk(i, sh=None):
    """Formato C: banda; qué se verifica; esfuerzos de RISA; pasos de demanda y de capacidad; controles."""
    k_ = K[i]; a_ = AI.get(i); fat = k_['tipo'] == 'fatiga' or a_ is None
    if fat:
        dc_ = _dc(k_['eq'])
        dem, cap = (f"{fm(dc_[0], 1)}~{dc_[2]}", f"{fm(dc_[1], 1)}~{dc_[2]}") if dc_ else ('—', '—')
        D_ = k_['U']
    else:
        dem, cap, D_ = a_['dem'], a_['cap'], a_['dcr']
    band = f"\\chequeo{{{tx(k_['titulo'])}}}{{{_comb(k_)}}}{{{dem}}}{{{cap}}}{{{fm(D_, 2)}}}{{{'\\okbox' if D_ <= 1 else '\\nobox'}}}\n"
    out = band + (f"\\par\\noindent{{\\small {_esc(k_['que'])}}}\\par\\medskip\n" if k_.get('que') else '') + _rz(k_)
    out += ''.join(_paso(p) for p in k_.get('pasos', []))
    if not fat:
        out += ''.join(_paso(p) for p in a_.get('pasos', []))
    else:
        out += _paso(dict(t='Uso', e='Tensión de servicio sobre la tensión límite de fatiga.', q=[r'U &= \frac{|\sigma_{max}|}{\sigma_D} = \boxed{%s}' % fm(D_, 2)], r=tx(k_['ref'], True)))
    ctl = []
    if not fat and i not in NUEVOS:
        ki = K[{'K1': 'S1', 'K2': 'S2', 'K3': 'S5'}.get(i, i)]
        ctl.append(f"ISO 5049-1 ({tx(ki['ref'], True)}): uso {fm(ki['U'], 2)}" + (f", factor de seguridad sin $\\nu$ {fm(ki['FS'], 2)}" if ki.get('FS') else ''))
    if sh:
        ctl.append(f"Shigley 9.ª ed. con cargas de servicio: $n={fm(SHp(sh)['n'], 2)}$")
    return out + (f"\\control{{{'; '.join(ctl)}.}}\n" if ctl else '')

# ---------------------------------------------------------------- esquemas
FIG = lambda pag, w, cap, lab: f"\\begin{{figure}}[H]\\centering\\includegraphics[page={pag},width={w}\\linewidth]{{dcl-union-cinta-puente.pdf}}\\caption{{{cap}}}\\label{{fig:{lab}}}\\end{{figure}}"
FIGS = lambda f, cap, lab, w='0.92': f"\\begin{{figure}}[H]\\centering\\includegraphics[width={w}\\linewidth]{{fig/{f}}}\\caption{{{cap}}}\\label{{fig:{lab}}}\\end{{figure}}"
def _dcr(i):
    return AI[i]['dcr'] if i in AI and K[i]['tipo'] != 'fatiga' else K[i]['U']
def _tabla_dcr():
    filas = []
    for nom, ids in (('Apoyos fijos (2)', FIJO), ('Apoyos deslizantes (20)', DESL)):
        L_ = [K[i] for i in ids if i in K and K[i]['U'] and K[i]['U'] > 0]
        for tipo_, tt_ in (('estática', 'resistencia, AISC 360-22'), ('fatiga', 'fatiga, ISO 5049-1')):
            M_ = [k_ for k_ in L_ if (k_['tipo'] == 'fatiga') == (tipo_ == 'fatiga')]
            if not M_: continue
            g_ = max(M_, key=lambda k_: _dcr(k_['id']))['id']
            filas.append(f"\\multicolumn{{3}}{{@{{}}l}}{{\\small\\bfseries {nom}: {tt_}}}\\\\\\cmidrule(r){{1-3}}")
            for k_ in sorted(M_, key=lambda k_: -_dcr(k_['id'])):
                B_ = (lambda t: f"\\textbf{{{t}}}") if k_['id'] == g_ else (lambda t: t)
                D_ = _dcr(k_['id'])
                filas.append(f"{B_(tx(k_['titulo']))} & {B_(fm(D_, 2))} & {'\\okbox' if D_ <= 1 else '\\nobox'}\\\\")
    return (r"\begin{center}\footnotesize\begin{longtable}{@{}p{0.78\linewidth} r c@{}}\toprule Verificación & DCR / uso & \\\midrule\endhead" + "\n"
            + "\n".join(filas) + "\n" + r"\bottomrule\end{longtable}\end{center}")
NOMEN = [(r'$\nu$', 'Factor de amplificación de las cargas de cada caso (1,5 / 1,33 / 1,2 en los casos I / II / III)', '—', 'Norma ISO 5049-1 §5.3, ya aplicado por RISA'),
         (r'$N$, $V_y$, $V_z$', 'Carga axial y cortes de una barra en una estación', 'kN', 'RISA-3D V19\\_V2 y V19\\_Roz ($\\times\\nu$)'),
         (r'$T$, $M_y$, $M_z$', 'Momento torsor y momentos flectores (y: transversal a la cinta; z: a lo largo)', 'kN\\,m', 'RISA-3D ($\\times\\nu$)'),
         (r'$F_v$, $F_t$, $F_x$', 'Fuerza de la cinta sobre el apoyo: vertical, transversal y a lo largo de la cinta', 'kN', 'RISA-3D, fuerza de interfaz ($\\times\\nu$)'),
         (r'$F_{up}$', 'Levantamiento de la cinta sobre el apoyo', 'kN', 'RISA-3D ($\\times\\nu$)'),
         (r'$F_y$, $F_u$', 'Tensión de fluencia y de rotura del acero', 'MPa', 'Norma IRAM-IAS U 500-42 (chapas F-24): 235 y 360; U 500-218 grado I (tubos): 205 y 310'),
         (r'$E$', 'Módulo de elasticidad', 'MPa', 'Norma AISC 360-22: 200\\,000'),
         (r'$F_{EXX}$', 'Resistencia del electrodo E70', 'MPa', 'Decisión interna D-94: 480'),
         (r'$t$, $t_p$, $t_d$', 'Espesor de chapa, de la pared del tubo y espesor de diseño del tubo (0,93$\\,t$)', 'mm', 'STEP; AISC 360-22 B4.2'),
         (r'$w$, $a$', 'Cateto del filete y garganta ($a = 0{,}707\\,w$)', 'mm', 'STEP y planos'),
         (r'$e_c$, $e_v$, $h_b$', 'Brazo del contacto de la cinta sobre la chapa, excentricidad del peso sobre el asiento y altura de los bulones del fijo', 'mm', 'STEP; Supuestos S-U11 y S-U14'),
         (r'$f_b$, $f_v$, $f_n$, $f_w$, $f_e$', 'Tensión de flexión, de corte, normal, en la garganta de un filete y equivalente', 'MPa', 'Calculadas en cada paso'),
         (r'$\phi$', 'Factor de resistencia de cada modo de falla', '—', 'Norma AISC 360-22, en cada cláusula'),
         (r'$R_n$, $\phi R_n$', 'Resistencia nominal y resistencia de diseño', 'kN o MPa', 'Norma AISC 360-22'),
         (r'DCR', 'Relación demanda/capacidad: demanda $\\times\\nu$ sobre $\\phi R_n$; verifica si es $\\le 1$', '—', 'Norma AISC 360-22 B3.1'),
         (r'$T_b$, $T_u$', 'Pretensado mínimo del bulón y tracción que recibe', 'kN', 'AISC 360-22 t.J3.1M (179 kN, Decisión interna D-93); RISA'),
         (r'$\sigma_{max}$, $\sigma_{min}$, $\kappa$, $\sigma_D$', 'Tensiones extremas de servicio, su relación y tensión límite de fatiga', 'MPa', 'Norma ISO 5049-1 §7'),
         (r'D-NN, S-NN, I-NN', 'Decisión interna, Supuesto e Interpretación de norma, con su registro', '—', 'Registro del subproyecto (DECISIONES.md, supuestos.csv)')]
TABLA_NOMEN = (r"\begin{center}\footnotesize\begin{longtable}{@{}p{0.17\linewidth} p{0.40\linewidth} l p{0.25\linewidth}@{}}\toprule Símbolo & Qué es & Unidad & Origen\\\midrule\endhead" + "\n"
               + "\n".join(f"{a} & {b} & {c} & {d}\\\\" for a, b, c, d in NOMEN) + "\n" + r"\bottomrule\end{longtable}\end{center}")
GEO = [('Poste', '80×80×6,35, alto 190,95 (fijos) y 197,3 (deslizantes) sobre la TS', 'Los 22 apoyos'),
       ('Asiento', f'Fijos: ½″, 100 × 200 (el cálculo usa 94). Deslizantes: {PA}, 150 × 200 (la L asiento–chapa se calcula con 94: lado seguro)', 'Corte láser'),
       ('Chapa vertical', f'80 × 200, ½″ en los fijos y {PC} en los deslizantes; cara interior a 24,5 del eje del poste (alma de la UPN)', 'Los 22 apoyos'),
       ('Calce', '6,35 × 20 × 180, con filete 6 a los dos lados', 'Bajo el ala de la UPN'),
       ('Bulones del fijo', '2 M20×50 ISO 7412 10.9 pretensados, a $\\pm$60 y a 50 sobre el asiento', '2 apoyos fijos'),
       ('Grapa del deslizante', 'Grapa ½″ 80×64 soldada (2 filetes de 8) al suplemento ¾″ 63,5×80; 1 M20×70 ISO 7412 10.9 pretensado a 68 del eje del poste', '20 apoyos deslizantes'),
       ('Cartelas G10', '65×65×6,35, despunte 10×10, chaflán 32,5; filetes de 55 a la TS y al poste', 'Cortadas del tubo 120×120×6,35'),
       ('Cubrejuntas', '50×150×6,35', 'Cortadas del tubo 120×120×6,35')]
TABLA_GEO = (r"\begin{center}\footnotesize\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule Pieza & Medidas (mm) & Dónde\\\midrule" + "\n"
             + "\n".join(f"{a} & {b} & {c}\\\\" for a, b, c in GEO) + "\n" + r"\bottomrule\end{tabularx}\end{center}")
SHM = {'S11bC': 'SH11bC', 'S11A': 'SH11A', 'S12bC': 'SH12bC', 'S12A': 'SH12A', 'S10': 'SH10', 'F6bC': 'SHF6bC', 'F6A': 'SHF6A', 'F5bC': 'SHF5bC', 'F5A': 'SHF5A'}
C_ = lambda *ids: ''.join(chk(i, SHM.get(i)) for i in ids if i in K)
body = r"""
\subsection*{Geometría}
Medidas de los STEP del apoyo fijo y de los DXF de corte del deslizante (Proveedor), con el eje del poste como origen.
""" + TABLA_GEO + FIG(1, '0.78', 'Apoyo fijo en corte transversal (chapa y asiento de ½″, bulones a 50 sobre el asiento). El ala de la UPN apoya sobre el calce y el alma contra la chapa vertical. Debajo, los esfuerzos de la punta del poste que da RISA. Cotas en mm desde bordes de pieza. El apoyo deslizante, con su grapa, se muestra en la sección de la grapa.', 'dclapoyo') + r"""
\subsection*{Nomenclatura}
""" + TABLA_NOMEN + r"""
% =====================================================================
\section{Resumen de verificaciones}
% =====================================================================
Resistencia: rige AISC 360-22 (LRFD). Fatiga: rige ISO 5049-1. En negrita, la verificación que gobierna cada grupo. Cada verificación usa una sola combinación de carga, indicada en su banda.
""" + _tabla_dcr() + r"""
% =====================================================================
\section{Demanda}
% =====================================================================
\subsection*{Origen de los esfuerzos}
Los esfuerzos salen del modelo estructural del puente en RISA-3D, tal como los reporta el programa. Hay dos juegos de corridas:
\begin{itemize}[nosep]
\item \textbf{V19\_V2}: 7 posiciones del carro, contrapeso 35~kN.
\item \textbf{V19\_Roz}: las mismas 7 posiciones con el rozamiento entre la cinta y el puente de la Norma ISO 5049-1 §3.2.5 ($\mu=0{,}25$, caso II; Supuesto S-U21).
\end{itemize}
Postes, filetes, cubrejuntas y TS usan los esfuerzos de barra (estaciones 1–2 en la base, 4–5 en la cabeza). Asiento, chapa vertical, grapa y bulones usan la fuerza que la cinta ejerce sobre cada apoyo.

\subsection*{Factores}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule
Concepto & Criterio\\\midrule
Carga & RISA ya multiplica las cargas por $\nu$ de la Norma ISO 5049-1 (1,5 / 1,33 / 1,2 en los casos I / II / III). No se agregan factores de carga LRFD.\\
Resistencia & $\phi R_n$ de la Norma AISC 360-22 para cada modo de falla.\\
Verificación & DCR $=$ esfuerzo $\times\nu$ $/$ $\phi R_n \le 1$.\\
Control & Norma ISO 5049-1: esfuerzo $\times\nu$ contra la resistencia sin dividir (Decisión interna D-65).\\
Fatiga & Cargas del caso I divididas por 1,5 (cargas de servicio), Norma ISO 5049-1 §7.\\
Combinación & Una sola por verificación (barra, combinación y corrida), la que da el mayor DCR.\\\bottomrule
\end{tabularx}\end{center}

\subsection*{Sentido de la fuerza transversal}
La fuerza transversal $F_t$ cambia de signo entre combinaciones. Con un signo la UPN empuja la chapa vertical; con el otro tira de ella. Se calculan los dos sentidos y se informa el peor.

% =====================================================================
\section{Chapa vertical}
% =====================================================================
""" + FIG(2, '0.95', f'Chapa vertical (½″ en los fijos, {PC} en los deslizantes) como voladizo empotrado en el asiento. Empuje: el contacto de la UPN se reparte entre el calce y el borde superior (Supuesto S-U11). Retroceso: en el fijo lo toman los bulones a 50; en el deslizante lo toma la grapa con el suplemento (G3) y la chapa queda descargada.', 'dclchapa') + FIGS('fig_dce.pdf', 'Corte y momento en la altura de la chapa vertical por unidad de $F_t$.', 'dce') + C_('S11bC', 'S11A', 'G7', 'F6bC', 'F6A', 'G8') + FIGS('fig_t21.pdf', 'Norma ISO 5049-1 t.21 (clase C, Fe 360), curvas K3 y K4, con los puntos verificados: cada símbolo es la tensión máxima de servicio del poste que gobierna, y la línea punteada llega a su tensión límite.', 't21') + r"""
% =====================================================================
\section{Asiento}
% =====================================================================
""" + FIG(3, '0.72', f'Asiento (½″ en los fijos, {PA} en los deslizantes) en corte transversal: el peso de la cinta llega por el calce a $e_v$ del plano medio de la chapa vertical (Supuesto S-U14) y baja a las paredes del poste.', 'dclasiento') + C_('S9A', 'S9bC', 'S9cA', 'S9cbC', 'S9dA', 'S9eA', 'S9ebC', 'S9fA', 'S9fbC', 'S9gA', 'S9gbC', 'G4', 'F10A', 'F10bC') + r"""
% =====================================================================
\section{Soldaduras de la cabeza}
% =====================================================================
\subsection{Filetes chapa vertical–asiento}
""" + C_('S12A', 'S12bC', 'F5A', 'F5bC') + r"""
\subsection{Filete asiento–poste}
""" + FIG(4, '0.78', 'Filete asiento–poste del fijo en planta: contorno del poste 80×80 con filete de 6 en todo el perímetro y la distribución lineal de la tensión normal.', 'w6') + C_('S10', 'S10P', 'S10b', 'F12', 'F12b') + r"""
% =====================================================================
\section{Apoyo deslizante: grapa}
% =====================================================================
La grapa retiene el ala de la UPN cuando la cinta se levanta y toma por rozamiento el retroceso transversal. Está soldada a un suplemento y apretada contra el asiento por un bulón pretensado (Decisión interna D-87).
\begin{figure}[H]\centering
\includegraphics[width=0.75\linewidth]{grapa-union-cinta-puente.pdf}
\caption{Apoyo deslizante: grapa abulonada pretensada, corte transversal.}\label{fig:grapa}
\end{figure}
""" + C_('G1', 'G1b', 'G11', 'G9', 'G2', 'G3', 'G13', 'G14', 'G15', 'G12', 'G6', 'G12b', 'G12f') + r"""
% =====================================================================
\section{Bulones del fijo}
% =====================================================================
""" + FIG(5, '0.8', 'Bulones del fijo: chapa vertical de frente. Cada bulón toma $V_y/2$ a lo largo de la cinta y $M_z/120$ del par de la punta del poste.', 'bulones') + C_('S15', 'S15t', 'S15bs', 'S15g') + r"""
\subsection*{Agujeros, separaciones y bordes}
\begin{center}\small\begin{tabular}{@{}llll@{}}\toprule
Agujero & Mínimo & Diseño & Origen del mínimo\\\midrule
Ø22 para M20 & 22 & 22 & AISC 360-22 t.J3.3M\\
Separación del fijo & 60 ($3d$) & 120 & AISC 360-22 J3.3\\
Bordes del fijo & 30 & 30 / 40 & Decisión interna D-87 ($1{,}5\,d$)\\
Bordes del deslizante & 30 & 30 / 30,5 / 32 & Decisión interna D-87 ($1{,}5\,d$)\\
Borde con corte láser & 26 & 30 & AISC 360-22 t.J3.4M (control)\\\bottomrule
\end{tabular}\end{center}

% =====================================================================
\section{Poste, cartelas, cubrejuntas y TS}
% =====================================================================
""" + C_('K1', 'K2', 'S3', 'S4', 'S4b', 'S5', 'K3', 'S6', 'S7', 'S8', 'S8b', 'S8c', 'F1', 'F2', 'F3', 'F9', 'F11') + r"""
% =====================================================================
\section{Orden de los módulos de la cinta}
% =====================================================================
La cinta tiene 1 módulo de 6 m, 2 de 3 m y 4 de 2 m, intercambiables (Decisión interna). Se verificaron todos los órdenes posibles contra los 22 apoyos con dos condiciones: los empalmes a 325 o más del eje de un apoyo y las diagonales del bastidor sin tapar el bulón de la unión.
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X@{}}\toprule
Orden adoptado, desde el tensor & 2 – 2 – 6 (girado 180°) – 2 – 3 – 2 – 3\\
Empalme más cercano a un apoyo & 355 (mínimo 325)\\
Diagonal sobre el bulón & solo en +4219: pasa sobre la cabeza; la tuerca se aprieta desde abajo\\
Soportes de retorno a correr (Tercero) & −4219: 21; +6269: 145; +8319: 129\\\bottomrule
\end{tabularx}\end{center}

% =====================================================================
\section{Control de las curvas de fatiga}
% =====================================================================
Las curvas K3 y K4 de la t.21 que usa el cálculo se cotejaron contra la página escaneada de la norma (Supuesto S-025).
""" + FIGS('fig_relev.pdf', 'Curvas usadas en el cálculo y puntos leídos del escaneo de la t.21.', 'relev') + r"""
"""

import propuestas as PR
_m = r"\multicolumn{3}{@{}l}{\small\bfseries Apoyos deslizantes (20): fatiga"
assert _m in body
_k = body.index("\\cmidrule(r){1-3}", body.index(_m)) + len("\\cmidrule(r){1-3}")
body = body[:_k] + "\n" + PR.FILA_DCR + body[_k:]
_s = "% =====================================================================\n\\section{Soldaduras de la cabeza}"
assert _s in body
body = body.replace(_s, PR.CUERPO + _s, 1)
# ---------------------------------------------------------------- portada, tablas, supuestos
_EA = [i for i in FIJO + DESL if i in K and K[i]['tipo'] != 'fatiga' and K[i]['U'] and i in AI]
csA = max(_EA, key=_dcr); UsA = _dcr(csA)
P = dict(titulo='Unión cinta–puente (apoyos de la cinta)',
         subtitulo='Apoyos fijos y deslizantes de la cinta sobre el puente recuperador · AISC 360-22 (resistencia) e ISO 5049-1 (cargas y fatiga)',
         titulo_corto='Unión cinta–puente', rev='7', fecha='25 de diciembre de 2026',
         norma_base='AISC 360-22 LRFD (resistencia); ISO 5049-1:1994 (cargas y fatiga)',
         normas_compl='CIRSOC 302-2005; Shigley 9.ª ed. (control)',
         origen_cargas='RISA-3D V19\\_V2 y V19\\_Roz',
         origen_geometria='STEP de los apoyos y de la cinta',
         scripts='\\texttt{calc.py}, \\texttt{grapa.py}, \\texttt{aisc\\_union.py}',
         objeto=('Verificar la unión entre la cinta (UPN 140) y el puente (TS 80×80×6,35) en los 22 apoyos: 2 fijos y 20 deslizantes. '
                 'Cada pieza y cada soldadura se verifica en todos sus modos de falla, con los esfuerzos del modelo estructural.'),
         fuera_alcance='la cinta y su bastidor (Tercero).',
         recomendacion=(f"20 apoyos deslizantes y 2 fijos (barras M306 y M308, sobre la testera). Fijos: chapa vertical 80×200 y asiento de ½″. Deslizantes: asiento {PA} y chapa vertical {PC}. "
                        f"Deslizantes: grapa ½″ soldada a un suplemento ¾″, con 1 M20×70 ISO 7412 10.9 pretensado. Fijos: 2 M20×50 ISO 7412 10.9 pretensados, con el alma de la UPN sin pintura. "
                        f"DCR máximo de resistencia {fm(UsA, 2)}; uso máximo a fatiga {fm(PR.OTROS, 2)}, sin contar los asientos de M646 y M647. "
                        "\\textbf{Estado: verifica, salvo el asiento de los postes M646 y M647 a fatiga (" + fm(PR.U0, 2) + "); la solución está en la sección de propuestas.} Filetes de 6 como mínimo donde el espesor lo permite. Los pendientes son de CAD y planos y no cambian el cálculo."))
assert PR.OTROS >= Uf
B = {}
B['CASOS'] = [fila('Deslizantes (20)', f'asiento {PA}, chapa {PC}, grapa ½″, suplemento ¾″, 1 M20×70'),
              fila('Fijos (2)', 'asiento y chapa ½″, 2 M20×50'),
              fila('Común', 'poste 80×80×6,35; bulones ISO 7412 10.9 pretensados')]
B['RESUMEN_PORTADA'] = [fila(f'Resistencia, AISC 360-22: DCR máximo ({tx(K[csA]["titulo"])})', fm(UsA, 2), estado(UsA)), fila('Fatiga, ISO 5049-1: uso máximo del resto (asiento ¼″ de los otros deslizantes)', fm(PR.OTROS, 2), estado(PR.OTROS)),
                        fila('Fatiga, ISO 5049-1: asiento ¼″ de los postes M646 y M647', fm(PR.U0, 2), estado(PR.U0))]
B['REVISIONES'] = [fila('6', '14 de diciembre de 2026', 'Emisión.'), fila('7', P['fecha'], 'Asiento de M646 y M647, y propuestas al final.')]
B['TABLA_NORMAS'] = [fila('ANSI/AISC 360-22 (LRFD)', 'B4.2, E3, F1, F11, H3.1, J2.4 (t.J2.4, t.J2.5), J3.3, J3.5 (t.J3.4M), J3.7–J3.11 (t.J3.1M, t.J3.2), J4.1–J4.4, J10.2, J10.10', 'Rige la resistencia'),
                     fila('ISO 5049-1:1994', '§3.2.5; §4 t.4; §5.3; §6.1 t.10; §6.3; §7.1–7.3, t.18, t.21, t.24 (clase C)', 'Rige cargas y fatiga; control de resistencia'),
                     fila('CIRSOC 302-2005', '§8.1 (b) ec. 8.1.3 y 8.1.4; §8.2 (b) ec. 8.2.2', 'Resistencia de las paredes de la TS'),
                     fila('IRAM-IAS U 500-42:2000', 't.1: chapas F-24, $F_y=235$, $F_u=360\\MPa$', 'Material'),
                    fila('IRAM-IAS U 500-218:2004', 't.2: tubos sin costura grado I, $F_y=205$, $F_u=310\\MPa$', 'Material'),
                     fila('IRAM-IAS U 500-509-2', 'UPN 140: ala con pendiente 8 \\%, $t_1=7{,}6$', 'Geometría de la cinta'),
                     fila('ISO 7412, ISO 4775, ISO 7416', 'Bulón, tuerca y arandela 10.9', 'Producto'),
                     fila('Shigley, 9.ª ed. en español', 'Caps. 6, 8 y 9', 'Control con factor de seguridad'),
                     fila('RISA-3D V19\\_V2 y V19\\_Roz', 'Esfuerzos por barra, estación y combinación, ya $\\times\\nu$', 'Dato')]
B['INTERPRETACIONES'] = ['\\item \\textbf{I-R6a}: en la grapa, toda la fuerza a lo largo de la cinta se aplica en la nariz (parte la toma el calce: lado seguro). — Decisión interna D-100.',
                         '\\item \\textbf{I-R6b}: fuerza y giro de la grapa comparten el rozamiento con interacción lineal, con el radio medio del anillo bajo la arandela. — Decisión interna D-100.',
                         '\\item \\textbf{I-R6c}: en la sección en L y en la tensión combinada de flexión y corte se compara la tensión equivalente con $\\phi_b F_y$ (AISC no da fórmula propia). — Decisión interna D-100.',
                         '\\item \\textbf{I-R6d}: bulonería ISO 7412 10.9 + ISO 4775 + ISO 7416 tomada como grupo 150 de AISC (misma resistencia a la rotura), pretensado 179 kN, bulones nuevos en cada mudanza. — Decisión interna D-93.',
                         '\\item \\textbf{I-R6e}: paredes de la TS con la resistencia nominal de CIRSOC 302 §8.1 y §8.2 y los $\\phi$ de AISC J10.2 y J4.5 (AISC no trae fórmula para chapa sobre tubo rectangular). — Decisión interna D-100.',
                         '\\item \\textbf{I-R6f}: clase A de AISC J3.9 ($\\mu=0{,}30$) para caras amoladas y cepilladas sin pintura. — Decisión interna D-100.',
                         '\\item \\textbf{I-R6g}: cartela G10 con $K=1{,}0$ (extremos soldados). — Decisión interna D-100.',
                         '\\item \\textbf{I-R6h}: tubo grado I ($F_y=205$), que la ISO 5049-1 no lista: en fatiga se usan las curvas de la t.21 tal cual, con el techo horizontal igual al admisible del caso I de la §5.3, $205/1{,}5 = 136{,}7\\MPa$ (la t.21 rotula su techo Fe 360 = 160, el de la t.6); en los filetes sobre tubo, la t.10 de Fe 360 como control, porque la resistencia que rige es la de AISC J2.4 con el electrodo E70 y AISC no pide verificar el metal base en filetes. — Decisión interna D-101.']
B['TABLA_DATOS'] = [fila('Acero de chapas (F-24)', '$F_y=235$, $F_u=360\\MPa$', 'Norma IRAM-IAS U 500-42:2000 t.1'),
                     fila('Acero de tubos sin costura (grado I)', '$F_y=205$, $F_u=310\\MPa$; espesor de diseño $0{,}93\\,t$', 'Norma IRAM-IAS U 500-218:2004 t.2; AISC 360-22 B4.2; Decisión interna D-94'),
                    fila('Electrodo E70', '$F_{EXX}=480\\MPa$', 'Decisión interna D-94'),
                    fila('Brazo del contacto de la cinta', f"$e_c={fm(geo['e_c'], 1)}$ sobre el asiento", 'STEP; Supuesto S-U11'),
                    fila('Altura de los bulones del fijo', f"$h_b={fm(geo['h_b'], 0)}$ sobre el asiento", 'STEP'),
                    fila('Fuerza vertical máxima, fijo / deslizante', f"$F_v={fm(D['Fv']['fijo']/1e3, 1)}$ / ${fm(D['Fv']['desl']/1e3, 1)}\\kN$ ($\\times\\nu$)", 'RISA-3D V19\\_V2'),
                    fila('Fuerza transversal máxima, fijo / deslizante', f"$F_t={fm(D['Ft']['fijo']/1e3, 2)}$ / ${fm(D['Ft']['desl']/1e3, 2)}\\kN$ ($\\times\\nu$)", 'RISA-3D V19\\_V2')]
def _fr(c_):
    shid = {'S11bC': 'SH11bC', 'S11A': 'SH11A', 'S12bC': 'SH12bC', 'S12A': 'SH12A', 'S10': 'SH10', 'F6bC': 'SHF6bC', 'F6A': 'SHF6A', 'F5bC': 'SHF5bC', 'F5A': 'SHF5A'}.get(c_['id'])
    return fila(f"{{\\footnotesize {c_['id']}}}", f"{{\\footnotesize {tx(c_['titulo'])}: ISO {pct(c_['U'])}" + (f"; Shigley $n={fm(SHp(shid)['n'], 1)}$" if shid else '') + "}",
                f"{{\\footnotesize {estado(c_['U'])}}}")
_GOB = []
for _ids in (FIJO, DESL):
    for _f in (False, True):
        _M = [K[i] for i in _ids if i in K and K[i]['U'] and (K[i]['tipo'] == 'fatiga') == _f]
        if _M: _GOB.append(max(_M, key=lambda c_: _dcr(c_['id'])))
B['TABLA_RESUMEN'] = [fila(f"{{\\footnotesize {'Fijo' if c_['id'] in FIJO else 'Deslizante'}, {'fatiga' if c_['tipo'] == 'fatiga' else 'resistencia'}}}", f"{{\\footnotesize {tx(c_['titulo'])}: {'uso' if c_['tipo'] == 'fatiga' else 'DCR'} {fm(_dcr(c_['id']), 2)}}}", f"{{\\footnotesize {estado(_dcr(c_['id']))}}}") for c_ in _GOB]
B['PENDIENTES'] = [f'\\item CAD de los deslizantes: asiento {PA}, chapa vertical {PC} y postes ' + L_POSTE + ' mm más largos que los de los fijos, para mantener el nivel de la cinta; fijos con M20×50.',
                   '\\item Correr en el CAD los 3 soportes de retorno de la cinta que caen sobre el asiento (Tercero); controlar en el CAD la luz de la llave contra el filete asiento–poste.',
                   '\\item Planos: filete mínimo 6 donde el espesor lo permite; en los bordes de 6,35 (calce, cartelas y cubrejuntas) se indica «filete al espesor total» (AISC 360-22 J2.2(b); Decisión interna D-102).',
                   '\\item Control con IDEA StatiCa del fijo cuando se disponga de la licencia; no condiciona la emisión (Decisión interna D-102).']
B['SCRIPTS'] = ['\\item \\texttt{calc.py}: poste, TS, asiento, chapa vertical, soldaduras y bulones del fijo, con V19\\_V2 y con V19\\_Roz.',
                '\\item \\texttt{grapa.py}: verificaciones de la grapa del deslizante (\\texttt{grapa.json}).',
                '\\item \\texttt{aisc\\_union.py}: resistencias de diseño AISC 360-22 y DCR (\\texttt{aisc.json}).',
                '\\item \\texttt{\\_relevar\\_t21.py}: control de las curvas de fatiga. \\texttt{figuras.py}: figuras. \\texttt{build.py}: esta memoria.']
B['CHECKLIST'] = [fila('Datos de entrada cotejados', 'Hecho (RISA V19\\_V2 y V19\\_Roz; STEP)'),
                  fila('Cláusulas leídas', 'Hecho, salvo RCSC, ISO 898-2 e ISO 4775 (no están en la biblioteca)'),
                  fila('Unidades', 'Hecho'), fila('Aritmética por código', 'Hecho'), fila('Orden de magnitud', 'Hecho'),
                  fila('Revisión independiente', 'Pendiente de esta emisión'), fila('Registro de supuestos', 'Actualizado')]
SUP = [
       dict(id='S-025', dato='Curvas de fatiga de la t.21 (clase C)', valor='relevadas del escaneo; diferencia K4 ≤ 0,9 MPa, K3 ≤ 5,2 MPa', fuente='Norma ISO 5049-1 t.21; Decisión interna D-100', impacto='fatiga', estado='cerrado'),
       dict(id='S-U01', dato='Casos constructivos de la t.18', valor='452 (K4) chapa y asiento–poste; 331, 342, 345 (K3)', fuente='Norma ISO 5049-1 t.18; Decisión interna D-100', impacto='fatiga', estado='cerrado'),
       dict(id='S-U02', dato='Corte en soldaduras y metal base, clase C', valor='56 / 65 MPa ($\\kappa=-1$)', fuente='Norma ISO 5049-1 t.24; Decisión interna D-100', impacto='fatiga en corte', estado='cerrado'),
       dict(id='S-U03', dato='Radio exterior del poste 80×80×6,35', valor='$r_{ext}=2t$', fuente='STEP; Decisión interna D-100', impacto='poste y TS', estado='cerrado'),
       dict(id='S-U04', dato='Carga del asiento', valor='uniforme en los 180 del calce', fuente='Supuesto; Decisión interna D-100', impacto='asiento', estado='cerrado'),
       dict(id='S-U05', dato='Acero de los tubos y de las chapas cortadas del tubo 120', valor='tubo sin costura grado I: $F_y=205$, $F_u=310\\MPa$, $t_d=0{,}93\\,t$', fuente='Norma IRAM-IAS U 500-218 t.2; Decisión interna D-94', impacto='todas', estado='cerrado'),
       dict(id='S-U08', dato='Esfuerzos de RISA con el método de análisis directo', valor='0,8\\,EA y 0,8\\,$\\tau_b$\\,EI', fuente='Decisión interna D-65 y D-100', impacto='resistencia', estado='cerrado'),
       dict(id='S-U11', dato='Contacto UPN–chapa vertical', valor='repartido de 6,35 a 80', fuente='Decisión interna D-77', impacto='chapa vertical y sus filetes', estado='cerrado'),
       dict(id='S-U14', dato='Posición del peso sobre el calce', valor='centro del calce: $e_v=31{,}35$ (fijo), $29{,}76$ (deslizante)', fuente='Decisión interna D-77', impacto='asiento', estado='cerrado'),
       dict(id='S-U17', dato='Ancho efectivo de la chapa vertical', valor='200', fuente='Decisión interna D-77', impacto='chapa vertical', estado='cerrado'),
       dict(id='S-U18', dato='Largo de los postes deslizantes en RISA', valor='197,3 en el modelo; diseño: 197,3 en los deslizantes y 190,95 en los fijos', fuente='Decisión interna D-78', impacto='esfuerzos de los postes', estado='cerrado'),
       dict(id='S-U19', dato='Equivalencia F-24 y Fe 360 para las tablas de la ISO', valor='$F_y=235$ en los dos ($e\\le16$), en las chapas; tubos según I-R6h', fuente='Decisión interna D-78', impacto='controles ISO', estado='cerrado'),
       dict(id='S-U21', dato='Fuerza de rozamiento por poste en V19\\_Roz', valor='$0{,}25\\,(N+|F_t|)$ con los máximos de servicio de cada posición', fuente='Supuesto; Decisión interna D-100', impacto='fijo', estado='cerrado'),
       dict(id='S-U26', dato='Juego de bulonería y largos', valor='ISO 7412 10.9 + ISO 4775 + 2 ISO 7416; M20×70 deslizante, M20×50 fijo', fuente='Decisión interna D-87', impacto='bulones', estado='cerrado'),
       dict(id='S-U27', dato='Material de la UPN 140 de la cinta', valor='F-24', fuente='Tercero (fabricante de la cinta)', impacto='ala de la UPN', estado='cerrado'),
              dict(id='S-U07', dato='Mínimo del ciclo de $F_t$ en el apoyo fijo', valor='$\\kappa$ de los casos I de las posiciones de RISA', fuente='Modelo estructural; Decisión interna D-102', impacto='fatiga del fijo', estado='cerrado'),
       dict(id='S-033', dato='Estructura de los reportes de RISA V19', valor='bloques y columnas según el README de las corridas (reportes del Drive)', fuente='Modelo estructural; Decisión interna D-102', impacto='todos los esfuerzos', estado='cerrado'),
       dict(id='S-U29', dato='Barrido de rosca del M20', valor='bulón 10.9 con tuerca de clase 10 de altura normalizada: falla el bulón antes que la rosca', fuente='Supuesto; Decisión interna D-102', impacto='bulones', estado='cerrado'),
       dict(id='S-U30', dato='Método de apriete', valor='llave calibrada con el factor K del lote a 179 kN y marca de apriete', fuente='Supuesto; Decisión interna D-93 y D-102', impacto='pretensado', estado='cerrado'),
       dict(id='S-U31', dato='Presión de la arandela sobre el asiento ¼″', valor='arandela endurecida ISO 7416 bajo la cabeza y bajo la tuerca; presión 258 MPa a 179 kN; la AISC no tiene chequeo y el punzonado (G15) da 0,06', fuente='Supuesto; Decisión interna D-102', impacto='asiento de los deslizantes', estado='cerrado'),
       dict(id='S-U28', dato='Caras de rozamiento', valor='suplemento–asiento y alma de la UPN en los fijos sin pintura', fuente='Decisión interna', impacto='G3, S15', estado='cerrado')]

B['PROPUESTAS'] = [PR.SECCION]
build(str(_H), 'memoria-union-cinta-puente-rev6', P, B, body,
      dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False, DESCARTES=False, REFERENCIAS=False), SUP, extra_preamble=UNI + CAB)
print('AISC', UsA, csA, '| estática', Us, cs['id'], '| fatiga', Uf, cf['id'], '| fijo', uF, '| desl', uD, '| no verifican', [c_['id'] for c_ in NOV])
