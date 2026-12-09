"""Pasa a LaTeX (MathJax, \\( \\)) las expresiones matemáticas escritas como texto.
Solo reescribe la forma: mismos símbolos, mismos valores, mismas unidades.
Reglas: símbolo griego o variable con subíndice, o una letra suelta junto a un operador,
encadenados con números (coma decimal), unidades y operadores (= ≈ ≤ ≥ < > ± × · / + − ∝ →).
No toca: <script>, <style>, <svg>, <option>, <title>, <textarea>, <code>, atributos, ni lo que ya
está entre \\( \\), \\[ \\] o $$ $$.  convertir_texto() también sirve para cadenas de JS (js=True)."""
import re

GR = {'π':'\\pi','σ':'\\sigma','τ':'\\tau','ν':'\\nu','φ':'\\varphi','κ':'\\kappa','δ':'\\delta','γ':'\\gamma','β':'\\beta',
      'λ':'\\lambda','η':'\\eta','μ':'\\mu','ρ':'\\rho','ε':'\\varepsilon','α':'\\alpha','ω':'\\omega','θ':'\\theta',
      'ψ':'\\psi','ξ':'\\xi','χ':'\\chi','Σ':'\\Sigma','Δ':'\\Delta','Φ':'\\Phi','Ψ':'\\Psi'}
SUP = {'²':'^2','³':'^3','⁴':'^4','⁺':'^+','⁻':'^-'}
OPS = {'=':'=','≈':'\\approx','≤':'\\le','≥':'\\ge','&lt;':'\\lt','&gt;':'\\gt','<':'\\lt','>':'\\gt','±':'\\pm',
       '×':'\\times','·':'\\cdot','/':'/','+':'+','−':'-','∝':'\\propto','→':'\\rightarrow','√':'\\sqrt'}
UNITS = ['kN·m/m','mm/m','m/s','t/h','c/u','kW','rpm','Hz','kN·m','kNm','N·m','N/mm²','kN/m','MPa','GPa','kPa','kN','mm²','mm','cm⁴','cm²','cm','kg','°','%']
G = ''.join(GR)
SYM = rf'(?:[{G}][A-Za-z]{{1,2}}(?![\w])|[{G}](?:_\{{?[\w,]+\}}?)?|x̄|(?<![\w.])[A-Za-z]{{1,3}}_\{{?[A-Za-z0-9,]+\}}?(?![\w.]))[²³⁴⁺⁻]?'
VAR = r'(?<![\wÁÉÍÓÚáéíóúñÑ.§#-])[A-Za-z](?![\wáéíóúñ.\'’-])[²³⁴]?'
NUM = r'(?<![\w.])−?\d+(?:[ \u202f]\d{3})*(?:,\d+)?(?![\w.])'
UNIT = r'(?:\s?(?:' + '|'.join(re.escape(u) for u in UNITS) + r')(?![\wáéíóú]))'
OP = r'(?:&lt;|&gt;|[=≈≤≥<>±×·/+−∝→])'
TERM = rf'(?:\|?\(?(?:{SYM}|{NUM}{UNIT}?|(?<![\w])[a-zA-Z]\([a-zA-Z0-9]\)|{VAR})\)?\|?)'
OPX = rf'(?:\s?(?:&lt;|&gt;|[=≈≤≥<>±×/+−∝→])\s?|·|\s·(?!\s)|(?<!\s)·\s)'   # « · » con espacios a ambos lados es separador
CHAIN = re.compile(rf'{TERM}(?:{OPX}{TERM})+|{SYM}')

def _num(t):
    t = t.replace('−', '-').replace(',', '{,}')
    return re.sub(r'(?<=\d)[ \u202f](?=\d{3})', r'\\,', t)

def _tex(e):
    out = ''
    i = 0
    toks = re.findall(rf'{UNIT}|{NUM}|&lt;|&gt;|x̄|[{G}][A-Za-z]{{1,2}}(?![\w])|[{G}]|[A-Za-z]+_\{{?[A-Za-z0-9,]+\}}?|_\{{?[\w,]+\}}?|[A-Za-z]+|[²³⁴⁺⁻]|{OP}|\s+|.', e)
    for k in toks:
        if re.fullmatch(NUM, k): out += _num(k)
        elif re.fullmatch(UNIT, k):
            u = k.strip().replace('·', '\\cdot ').replace('²', '^2').replace('⁴', '^4')
            out += {'°': '^\\circ', '%': '\\,\\%'}.get(u, '\\ \\mathrm{' + u + '}')
        elif k in GR: out += GR[k] + ' '
        elif k[0] in GR:
            r = k[1:]
            out += GR[k[0]] + (' ' + r[0] + '_{' + r[1] + '}' if len(r) == 2 and r[0].isupper() and r[1].islower() else '_{' + r + '}')
        elif k == 'x̄': out += '\\bar{x}'
        elif k in SUP: out += SUP[k]
        elif k in OPS: out += ' ' + OPS[k] + ' '
        elif k.startswith('_'):
            sub = k[1:].strip('{}'); out += '_{' + (sub if len(sub) == 1 else '\\mathrm{' + sub + '}') + '}'
        elif '_' in k:
            a, sub = k.split('_', 1); sub = sub.strip('{}')
            out += a + '_{' + (sub if len(sub) == 1 or sub.isdigit() else '\\mathrm{' + sub + '}') + '}'
        elif k.isspace(): out += ' '
        else: out += k
    return re.sub(r'\s+', ' ', out).strip()

def _ok(m):
    e = m.group(0)
    if not re.search(rf'[{G}]|x̄|_', e):      # sin griegos ni subíndices: hace falta una letra suelta y un operador de relación
        sin_u = re.sub(r'(?:' + '|'.join(re.escape(u) for u in UNITS) + r')(?![\wáéíóú])', ' ', e)
        if not re.search(VAR, sin_u): return False
        if not re.search(VAR, e) or not re.search(r'=|≈|≤|≥|&lt;|&gt;|<|>|∝|/|·', e): return False
        if re.search(r'\b[yo]/[yo]\b', e): return False
        if re.match(r'\(?c\s?/\s?\d', e): return False
        if re.fullmatch(r'(m|s|h|mm|kN|N)\s?/\s?(m|s|h|mm)', e.strip()): return False   # unidad, no fórmula          # «c/500»: separación, no división
        if re.fullmatch(rf'\(?{VAR}\)?', e.strip()): return False
    return True

SUBS = str.maketrans('₀₁₂₃₄₅₆₇₈₉', '0123456789')
def _subindices(t):
    """σ<sub>D</sub> -> σ_{D};  σ₀ -> σ_{0}  (solo sobre una letra suelta o griega)."""
    t = re.sub(rf'(?<![\w])([{G}A-Za-z])<sub>([\w,.\-−()]{{0,9}}[\w)])</sub>', lambda m: m.group(1) + '_{' + m.group(2) + '}', t)
    return re.sub(rf'(?<![\w])([{G}A-Za-z])([₀-₉]+)', lambda m: m.group(1) + '_{' + m.group(2).translate(SUBS) + '}', t)

def _fin_expr(t, i):
    """t[i:] empieza con '${': devuelve el índice después de la '}' que la cierra (respeta anidado y cadenas)."""
    d, j, n = 0, i + 1, len(t)
    while j < n:
        c = t[j]
        if c in '"\'`':
            q = c; j += 1
            while j < n and t[j] != q:
                if t[j] == '\\': j += 2; continue
                if q == '`' and t[j:j+2] == '${': j = _fin_expr(t, j); continue
                j += 1
        elif c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: return j + 1
        j += 1
    return n

def convertir_texto(t, js=False):
    if js:
        # las expresiones ${...} de las plantillas de JS son código: se apartan enteras
        trozos, i, k = [], 0, t.find('${')
        while k >= 0:
            e = _fin_expr(t, k)
            trozos += [convertir_texto(t[i:k], True), t[k:e]]
            i = e; k = t.find('${', i)
        if trozos: return ''.join(trozos) + convertir_texto(t[i:], True)
        t = _subindices(t)
    partes = re.split(r'(\\\\?\(.*?\\\\?\)|\\\\?\[.*?\\\\?\]|\$\$.*?\$\$|\$\{.*?\}|</?[a-zA-Z][^<>]*>)', t, flags=re.S)
    res = []
    for p in partes:
        if not p or p.startswith(('\\(', '\\[', '\\\\(', '\\\\[', '$$', '${')) or re.fullmatch(r'</?[a-zA-Z][^<>]*>', p): res.append(p); continue
        def sub(m):
            e = m.group(0)
            if not _ok(m): return e
            lead = re.match(r'[\s(|]*', e).group(0) if e.startswith('(') and e.count('(') > e.count(')') else ''
            core = e[len(lead):]
            trail = ''
            if core.endswith(')') and core.count(')') > core.count('('): core, trail = core[:-1], ')'
            tex = _tex(core)
            if js: tex = tex.replace('\\', '\\\\')
            o, c = ('\\\\(', '\\\\)') if js else ('\\(', '\\)')
            return lead + o + tex + c + trail
        res.append(CHAIN.sub(sub, p))
    return ''.join(res)

SKIP = ('script', 'style', 'svg', 'option', 'title', 'textarea', 'code', 'select')
def convertir_html(s, desde=0, hasta=None):
    hasta = len(s) if hasta is None else hasta
    seg = s[desde:hasta]
    out, pila, n = [], [], 0
    for tok in re.split(r'(<!--.*?-->|</?[a-zA-Z!][^>]*>)', seg, flags=re.S):
        if tok.startswith('<'):
            m = re.match(r'<(/?)([a-zA-Z0-9]+)', tok)
            if m:
                tag = m.group(2).lower()
                if tag in SKIP and not tok.endswith('/>'):
                    if m.group(1): 
                        if tag in pila: pila.remove(tag)
                    else: pila.append(tag)
            out.append(tok)
        elif pila or not tok.strip(): out.append(tok)
        else:
            nuevo = convertir_texto(tok); n += nuevo != tok; out.append(nuevo)
    return s[:desde] + ''.join(out) + s[hasta:], n

if __name__ == '__main__':
    pruebas = ['U = |σ_max| / σ_D: la tensión', 'g ≥ t1 + t2 cumple', 'L/h = 20,5 / 1,85 ≈ 11', 'X = −10 250', 'K4 25,5 · K3 42,5',
               'filete 5 mm', 'M20 a doble corte', 'τ_cr ≈ 11,5 MPa en', 'ISO 5049-1, método A (cargas × ν)', 'S1/S4', '0,9 &lt; U ≤ 1',
               'κ = −1', 'e = 0,25·H', 'P/2 a cada reticulado', 'It ≈ 770 cm⁴', 'a la viga', 'Ø300 y R = 108 kN', 'L ≥ 4w, U = 1 − x̄/L']
    for p in pruebas: print(repr(p), '->', convertir_texto(p))

PROSA = re.compile(r'[a-záéíóúñ]{2,}[ ,.;:]+[a-záéíóúñ]{2,}', re.I)
NO_JS = re.compile(r'(fillText|strokeText|title|setAttribute|aria-|console\.|<text|font\s*=|\.font\b)\W*$|\b(label|lbl|addLabel|mkLabel|sprite|tag|part)\s*\([^()]*$')

def _literales(js):
    """Recorre un script y devuelve (inicio, fin) del contenido de cada literal de cadena."""
    i, n, res = 0, len(js), []
    while i < n:
        c = js[i]
        if c == '/' and js[i+1:i+2] == '/': i = js.find('\n', i); i = n if i < 0 else i; continue
        if c == '/' and js[i+1:i+2] == '*': i = js.find('*/', i + 2) + 2; continue
        if c in '"\'`':
            q, j, ini = c, i + 1, i + 1
            while j < n and js[j] != q:
                if js[j] == '\\': j += 2; continue
                if q == '`' and js[j:j+2] == '${':
                    d = 1; j += 2
                    while j < n and d:
                        d += {'{': 1, '}': -1}.get(js[j], 0); j += 1
                    continue
                if q != '`' and js[j] == '\n': break
                j += 1
            res.append((ini, j)); i = j + 1; continue
        i += 1
    return res

def convertir_js(js):
    out, last, n = [], 0, 0
    for a, b in _literales(js):
        t = js[a:b]
        limpio = re.sub(r'<[^>]+>|\$\{.*?\}', ' ', t, flags=re.S)
        # solo prosa larga: los rótulos cortos (3D, SVG, lienzo) se redibujan sin pasar por MathJax
        if (len(limpio.split()) < 6 or not PROSA.search(limpio) or NO_JS.search(js[max(0, a-120):a-1])
                or re.search(r'<(text|tspan|option|svg)\b', t)                       # SVG / listas: MathJax no entra
                or re.match(r'\s*,\s*[-\w.*/+()]+\s*,\s*[-\w.*/+()]+', js[b+1:b+80])):   # rótulo con coordenadas
            continue
        nuevo = convertir_texto(t, js=True)
        if nuevo != t: out += [js[last:a], nuevo]; last = b; n += 1
    out.append(js[last:])
    return ''.join(out), n

def convertir_doc(s):
    """HTML + scripts en línea (no los <script src>)."""
    partes = re.split(r'(<(script|style|svg|select|textarea)\b.*?</\2>)', s, flags=re.S)
    s = ''.join(p if (k % 3) else _subindices(p) for k, p in enumerate(partes) if k % 3 != 2)
    s, nh = convertir_html(s)
    nj = 0
    def sc(m):
        nonlocal nj
        js, k = convertir_js(m.group(2)); nj += k
        return m.group(1) + js + m.group(3)
    s = re.sub(r'(<script(?![^>]*\bsrc=)[^>]*>)(.*?)(</script>)', sc, s, flags=re.S)
    return s, nh, nj
