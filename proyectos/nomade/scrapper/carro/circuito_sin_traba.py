"""Circuito hidráulico en servicio, sin traba mecánica (29 dic 2026): sale del circuito de la memoria regulacion-punta-cilindros, con un solo antirretorno pilotado por cilindro, en la cámara anular.
La cámara del pistón queda abierta al depósito: si se bloquearan las dos, la dilatación del aceite subiría la presión. Uso: python3 circuito_sin_traba.py <carpeta>"""
import sys, os, subprocess
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / 'memorias/regulacion-punta-cilindros/rev-0'))
import circuito_iso as ci
def cambia(s, *pares):
    for a, b in pares: assert a in s, a; s = s.replace(a, b)
    return s
_rama = ci.rama
def rama(c, y0, a, b, reg, primera):
    g = _rama(c, y0, 'fp trabajo', b, reg, primera); t = y0 + .9; base = t + 1
    g = [x for x in g if 'circle (2.6pt)' not in x and 'line width=2.6pt' not in x and 'textbf{7}' not in x and 'floja' not in x]
    s = '\n'.join(g)
    s = cambia(s, (rf" \fpllave{{({c+.6},{y0-.9})}}{{1}}", ''), (ci.tag(c + .75, y0 - .9, '4'), ci.tag(c - .75, y0 - .9, '4', 'left')),
        (rf" \fpantirretornopil{{({c+.6},{y0+.35})}}{{1}}", rf" \draw[{b}] ({c+.6},{y0}) -- ({c+.6},{y0+.75});"),
        (rf"\draw[fp piloto] ({c-.6},{y0-.4}) -- ({c+1.0},{y0-.4}) -- ({c+1.0},{y0+.25}) -- ({c+.95},{y0+.25});", ''), (rf" \fpunion{{{c-.6},{y0-.4}}}", ''),
        (rf"\draw[fp trabajo] ({c-.6},{y0+.7})", rf"\draw[{ci.PRES}] ({c-.6},{y0+.7})"))
    return [s]
ci.rama = rama
s = ci.circuito('reg')
s = cambia(s, (r"\fpdistcuatrotres{(3.0,4.8)}{1}", r"\fpdistcuatrotres{(3.0,4.8)}{0}"), (r"\fpacople{(2.75,7.0)}{1} \fpacople{(3.25,7.0)}{1}", rf"\draw[fp trabajo] (2.75,6.6) -- (2.75,7.4); \draw[{ci.RET}] (3.25,6.6) -- (3.25,7.4);"), (ci.tag(3.4, 7.0, '2'), ''),
    ('presión (línea A: cámara anular, sostiene la carga)', 'presión encerrada: sostiene la carga'), ('retorno al depósito (línea B)', 'sin presión, abierto al depósito'))
s = s.replace(rf"\draw[{ci.PRES}] (0.9", r"\draw[fp trabajo] (0.9").replace(rf"\draw[{ci.PRES}] (2.75", r"\draw[fp trabajo] (2.75")
doc = r"\documentclass[border=4pt]{standalone}\usepackage[utf8]{inputenc}\usepackage{iso1219-tikz}\begin{document}" + s + r"\end{document}"
out = Path(sys.argv[1]); (out / 'circuito.tex').write_text(doc)
r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'circuito.tex'], cwd=out, env=dict(os.environ, TEXINPUTS='.:' + str(H.parents[3] / 'plantillas') + ':'), capture_output=True, text=True)
print([l for l in r.stdout.split('\n') if l.startswith('!')][:3]); subprocess.run(['pdftocairo', '-png', '-r', '130', '-singlefile', 'circuito.pdf', 'circuito'], cwd=out, check=True)
