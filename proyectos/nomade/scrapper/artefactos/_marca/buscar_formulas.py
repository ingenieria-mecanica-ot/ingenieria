"""Lista texto con aspecto de fórmula que todavía no está en LaTeX (fuera de \\( \\), \\[ \\], $$ $$).
Uso: python3 buscar_formulas.py <html>   Salida: líneas 'H|J <n>: fragmento' (H = HTML, J = script)."""
import re, sys
s = open(sys.argv[1], encoding='utf8').read()
DELIM = re.compile(r'\\\\?\(.*?\\\\?\)|\\\\?\[.*?\\\\?\]|\$\$.*?\$\$', re.S)
MATH = re.compile(r'[σνφτκδγβλημρεαωΣΔΦ√∝]|(?<![\w.])[A-Za-z]{1,3}_[A-Za-z0-9]|[≤≥]|²|³|⁴|x̄|\b[A-Za-z]\s?=\s?[\d−\-]')
def frag(t):
    t = DELIM.sub(' ', t)
    return [m for m in re.finditer(MATH, t)] and t
partes = re.split(r'(<script\b.*?</script>|<style\b.*?</style>)', s, flags=re.S)
n = 0
for p in partes:
    if p.startswith('<style'): continue
    if p.startswith('<script'):
        for m in re.finditer(r'''(["'`])((?:\\.|(?!\1).){3,400}?)\1''', p):
            t = m.group(2)
            if len(t) > 300 and not re.search(r'[a-záéíóú]{4,} [a-záéíóú]{3,}', t): continue
            f = frag(re.sub(r'<[^>]+>', ' ', t))
            if f and re.search(r'[a-zA-Záéíóú]{3,}', f): n += 1; print('J', n, ':', f.strip()[:260])
    else:
        p = re.sub(r'<svg\b.*?</svg>', ' ', p, flags=re.S)
        for t in re.findall(r'>([^<]+)<', p):
            f = frag(t)
            if f and f.strip(): n += 1; print('H', n, ':', f.strip()[:260])
