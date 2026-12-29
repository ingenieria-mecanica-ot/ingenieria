"""Esquema HOY / PROPUESTA: dos clips en M646 y M647. Uso: python propuesta.py -> propuesta-clips.pdf. Planta del asiento, mm desde bordes de pieza."""
import subprocess
from pathlib import Path
H = Path(__file__).resolve().parent
def planta(ox, tit, ys, cotas):
    P = lambda x, y: f'({ox + x*.03:.3f},{y*.03:.3f})'
    o = [f'\\node[font=\\small\\bfseries] at {P(75, 222)} {{{tit}}};', f'\\draw[fill=black!5,line width=.6pt] {P(0, 0)} rectangle {P(150, 200)};',
         f'\\draw[dashed] {P(85.5, -8)}--{P(85.5, 208)};', f'\\draw[dashed,black!50] {P(10, 60)} rectangle {P(90, 140)};']
    for y in ys:
        o.append(f'\\draw[fill=orange!35,line width=.6pt] {P(92.5, y + 22)}--{P(106, y)}--{P(137.5, y)}--{P(137.5, y + 71)}--{P(92.5, y + 71)}--cycle;\\draw {P(117, y + 35.5)} circle (.27);')
    for a, b in cotas:
        o.append(f'\\draw[<->,>=stealth,line width=.3pt] {P(162, a)}--{P(162, b)} node[midway,right,font=\\scriptsize] {{{b - a:g}}};')
    o.append(f'\\draw[<->,>=stealth,line width=.3pt] {P(0, -14)}--{P(150, -14)} node[midway,below,font=\\scriptsize] {{150}};')
    return ''.join(o)
tex = r'\documentclass[tikz,border=4pt]{standalone}\usepackage[utf8]{inputenc}\begin{document}\begin{tikzpicture}' + \
    planta(0, 'HOY: 1 clip', [64.5], [(0, 64.5), (64.5, 135.5), (135.5, 200)]) + \
    planta(7.6, 'PROPUESTA: 2 clips', [19, 110], [(0, 19), (19, 90), (90, 110), (110, 181), (181, 200)]) + \
    r'\end{tikzpicture}\end{document}'
(H/'propuesta-clips.tex').write_text(tex, encoding='utf-8')
subprocess.run(['pdflatex', '-interaction=nonstopmode', 'propuesta-clips.tex'], cwd=H, check=True, capture_output=True)
