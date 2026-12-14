"""Lista las fórmulas nuevas (las que no estaban en el original) para revisarlas.
Uso: python3 revisar.py <original> <nuevo> [--todo]   (sin --todo: solo las sospechosas)"""
import re, sys
o = open(sys.argv[1], encoding='utf8').read(); n = open(sys.argv[2], encoding='utf8').read()
PAT = re.compile(r'\\\\?\((.*?)\\\\?\)')
viejas = set(m.group(1) for m in PAT.finditer(o))
k = 0
for m in PAT.finditer(n):
    if m.group(1) in viejas: continue
    a, b = n[max(0, m.start()-30):m.start()], n[m.end():m.end()+30]
    sosp = re.search(r'[\w·′\'/]$', a) or re.match(r'[\w·′\'(]', b) or len(re.sub(r'\\\w+|[{}\s_]', '', m.group(1))) <= 1
    if sosp or '--todo' in sys.argv:
        k += 1; print(k, repr(a[-30:]), '«' + m.group(1)[:80] + '»', repr(b[:30]))
