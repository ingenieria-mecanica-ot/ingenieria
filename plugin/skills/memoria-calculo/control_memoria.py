"""Control de forma de una memoria de cálculo en .tex (ESTANDAR-MEMORIA.md). Uso: python3 control_memoria.py memoria.tex [...]
Sale con error si falta algo obligatorio. Controla que esté; que esté bien lo controla la revisión independiente.
La memoria declara qué contiene en un comentario del .tex:  %% contenido: union, barra, eje, pieza, contacto, fatiga
Los dibujos de esquemas.py ya traen su marca; en uno hecho a mano se escribe antes la línea  % esq:<marca>"""
import re, sys
from pathlib import Path

PIDE = {'union': ('dcl',), 'barra': ('diagramas', 'tensiones'), 'eje': ('dcl', 'diagramas', 'tensiones', 'mohr'),
        'pieza': ('dcl', 'diagramas', 'tensiones', 'mohr'), 'contacto': ('contacto',), 'fatiga': ('fatiga',)}
MARCA = {'dcl': 'diagrama de cuerpo libre', 'diagramas': 'diagramas de esfuerzos internos', 'tensiones': 'tensiones en los puntos críticos de la sección',
         'mohr': 'círculo de Mohr', 'contacto': 'esquema y curvas de la tensión de contacto', 'fatiga': 'curva S-N con el punto o ciclo de tensión'}
SECCIONES = {'objeto': 'objeto', 'normas': 'normas', 'datos de entrada': 'datos de entrada', 'nomenclatura': 'nomenclatura', 'resumen': 'resumen de verificaciones',
             'demanda': 'demanda', 'verificaci': 'verificaciones', 'supuestos': 'supuestos y pendientes'}

def args(t, i, n):
    """n argumentos {…} de una macro desde la posición i."""
    out = []
    for _ in range(n):
        i = t.index('{', i); k = i; d = 0
        while True:
            c = t[i]
            if c == '\\': i += 2; continue
            d += (c == '{') - (c == '}'); i += 1
            if d == 0: break
        out.append(t[k + 1:i - 1])
    return out, i

def usos(t, m, n):
    return [args(t, x.end(), n)[0] for x in re.finditer(r'(?<!newcommand\{)\\' + m + r'(?![a-zA-Z])', t)]

def controlar(tex):
    err, avi = [], []; i = tex.find(r'\begin{document}'); pre, t = tex[:i], tex[i:]
    marcas = set(re.findall(r'(?<!\\)% esq:(\w+)', t, re.M)); m = re.search(r'^%% contenido:(.*)$', tex, re.M)
    cont = [c.strip() for c in m[1].split(',')] if m else []
    if not cont: err.append('falta la línea «%% contenido: …» con lo que trae la memoria (' + ', '.join(PIDE) + ')')
    for c in cont:
        if c not in PIDE: err.append(f'contenido desconocido: {c}'); continue
        err += [f'{c}: falta {MARCA[q]} (marca % esq:{q})' for q in PIDE[c] if q not in marcas]
    t = re.sub(r'(?<!\\)%.*', '', t)                                     # sin comentarios
    dib = re.compile(r'\\begin\{tikzpicture\}|\\includegraphics|\\imagen\b')
    sec = [args(t, x.end() - 1, 1)[0][0].lower() for x in re.finditer(r'\\(?:sub)?section\*?\{', t)]
    err += [f'falta la sección de {v}' for k, v in SECCIONES.items() if not any(k in s for s in sec)]
    if re.search(r'(?<!newcommand\{)\\nobox', t) and not any('propuesta' in s for s in sec): err.append('hay algo que no verifica y falta la sección «Propuestas»')
    ini = [x.start() for x in re.finditer(r'\\chequeo(?![a-zA-Z])', t)]
    if not ini: err.append(r'no hay ninguna verificación con \chequeo')
    for a, b in zip(ini, ini[1:] + [len(t)]):
        tit = args(t, a, 1)[0][0][:60]; q = t[a:b]; s = re.search(r'\\section', q); q = q[:s.start()] if s else q
        if not dib.search(q): err.append(f'«{tit}»: sin esquema')
        if not re.search(r'\\paso(fig|esq)?(?![a-zA-Z])', q): err.append(f'«{tit}»: sin desarrollo paso a paso')
    pasos = usos(t, 'paso', 4) + usos(t, 'pasofig', 5) + usos(t, 'pasoesq', 5)
    for p in pasos:
        n = p[0][:50]
        if not p[1].strip(): err.append(f'paso «{n}»: no dice qué se calcula')
        if not p[3].strip(): err.append(f'paso «{n}»: sin referencia')
        if p[2].count('=') < 2 and not re.search(r'\\(le|ge|leq|geq|tfrac|frac)\b', p[2]): avi.append(f'paso «{n}»: no se ven fórmula y valores')
    if pasos: avi.append(f'pasos con esquema propio: {sum(len(p) > 4 for p in pasos)} de {len(pasos)}')
    txt = re.sub(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}', ' ', t, flags=re.S); txt = re.sub(r'\\(label|ref|cite|includegraphics|imagen|hspace|vspace|begin|end|url|href)\*?(\[[^]]*\])?\{[^{}]*\}', ' ', txt)
    coma = re.findall(r'\d\{,\}\d|(?<![\d.,])\d+,\d+(?![\d.,])', txt)
    if coma: err.append(f'{len(coma)} números con coma decimal, p. ej. {coma[0]}')
    for r, que in ((r'\b(verificamos|calculamos|adoptamos|usamos|tomamos|consideramos|nosotros|nuestr[oa]s?)\b', 'primera persona'), (r'\b(Fede|Federico|[Rr]esponsable)\b', 'nombra personas o roles'),
                   (r'\b(versión anterior|revisión anterior|se corrigió|antes se|ya no se|fue reemplazad[oa])\b', 'cuenta historia'),
                   (r'\b(elementos finitos|diferencias finitas|modelo de placa|mallad[oa]|la malla|Code_Aster|FEA|FEM (?!\d))\b', 'usa un modelo numérico dentro del cálculo analítico')):
        for x in re.finditer(r, txt):
            if que.startswith('usa') and re.search(r'simulaci|fea\b|elementos finitos', next((s for s in reversed([args(txt, y.end() - 1, 1)[0][0].lower() for y in re.finditer(r'\\section\*?\{', txt[:x.start()])])), '')): continue
            err.append(f'{que}: «…{" ".join(txt[max(0, x.start() - 35):x.end() + 25].split())}…»')
    mal = [x for x in re.findall(r'(?<!\\)\$([^$]+)\$', txt) if 'displaystyle' not in x and re.search(r'\\[dt]?frac|\\sqrt', x)]
    if mal: avi.append(f'{len(mal)} fórmulas dentro del texto, p. ej. ${mal[0][:60]}$')
    return err, avi

def control_archivo(f):
    f = Path(f); err, avi = controlar(f.read_text(encoding='utf-8')); log = f.with_suffix('.log')
    if log.exists():
        o = [float(x) for x in re.findall(r'Overfull \\hbox \((\d+\.\d+)pt', log.read_text(errors='replace'))]
        if o and max(o) > 1: err.append(f'{len(o)} cajas desbordadas, la mayor de {max(o):.0f} pt')
    return err, avi

BIEN = r"""%% contenido: union, contacto
\begin{document}\section{Objeto y normas}\section{Datos de entrada y nomenclatura}\section{Resumen}\section{Demanda}
% esq:dcl
\begin{tikzpicture}\draw (0,0)--(1,2);\end{tikzpicture}
\section{Verificaciones}\chequeo{Corte}{LC 1}{1.5}{2.0}{0.75}{\okbox}
\pasofig{Corte}{Corte del bulón.}{$\displaystyle V=\frac{P}{2}=1.5$}{AISC 360-22, J3.7}{
% esq:contacto
\begin{tikzpicture}\end{tikzpicture}}
\section{Supuestos}\end{document}"""
if __name__ == '__main__':
    if len(sys.argv) == 1:                                               # prueba propia
        assert controlar(BIEN)[0] == [], controlar(BIEN)[0]
        for a, b, q in (('% esq:dcl\n', '', 'cuerpo libre'), ('0.75', '0{,}75', 'coma'), (r'\section{Demanda}', '', 'demanda'), ('AISC 360-22, J3.7', '', 'referencia'), ('Corte del bulón.', 'Se resuelve con diferencias finitas.', 'numérico'), (r'\okbox', r'\nobox', 'Propuestas')):
            assert any(q in e for e in controlar(BIEN.replace(a, b))[0]), q
        print('control_memoria.py: bien'); sys.exit()
    mal = 0
    for f in sys.argv[1:]:
        err, avi = control_archivo(f); mal += bool(err); print(f'\n{f}\n  ' + ('NO CUMPLE: ' + str(len(err)) if err else 'cumple la forma'))
        for e in err[:40]: print('  falta  ', e)
        for a in avi[:12]: print('  aviso  ', a)
    sys.exit(bool(mal))
