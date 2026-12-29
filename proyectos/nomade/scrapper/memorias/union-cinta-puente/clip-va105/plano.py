"""Plano de cambios del apoyo deslizante: corte HOY, corte y planta con el clip. Cotas en mm; clip leído a escala de la ficha."""
import glob, os, subprocess
def rect(x0, y0, x1, y1, st='chapa corte'): return f"\\draw[{st}] ({x0},{y0}) rectangle ({x1},{y1});"
def ch(x0, x1, y, dy, t, ext=0): return (f"\\draw[thin] ({x0},{y+(ext)})--({x0},{y+dy+(1.5 if dy>0 else -1.5)}) ({x1},{y+ext})--({x1},{y+dy+(1.5 if dy>0 else -1.5)});"
    f"\\draw[<->,>=latex] ({x0},{y+dy})--({x1},{y+dy}) node[midway,fill=white,inner sep=1pt,font=\\scriptsize] {{{t}}};")
def cv(y0, y1, x, dx, t): return (f"\\draw[thin] ({x},{y0})--({x+dx+(1.5 if dx>0 else -1.5)},{y0}) ({x},{y1})--({x+dx+(1.5 if dx>0 else -1.5)},{y1});"
    f"\\draw[<->,>=latex] ({x+dx},{y0})--({x+dx},{y1}) node[midway,fill=white,inner sep=1pt,font=\\scriptsize,rotate=90] {{{t}}};")
def rot(x, y, xt, yt, t, an='west'): return f"\\draw[thin,->,>=latex] ({xt},{yt})--({x},{y}); \\node[font=\\scriptsize,anchor={an},align=left] at ({xt},{yt}) {{{t}}};"
def comun(t):
    s = [rect(-50, -t, 100, 0), rect(-40, -t-75, -33.65, -t), rect(33.65, -t-75, 40, -t),
         "\\draw[decorate,decoration={zigzag,amplitude=1.2,segment length=5}] (-44,%s)--(44,%s);" % (-t-75, -t-75),
         rect(-9.5, 0, 10.5, 6.35), rect(-34, 0, -24.5, 80)]
    s.append("\\draw[chapa vista] (-24.5,6.35)--(35.5,6.35)--(35.5,13.95)--(-17.5,18.2)--(-17.5,85)--(-24.5,85)--cycle;")
    s.append(f"\\fill (40,{-t}) -- ++(6.35,0) -- ++(-6.35,-6.35) -- cycle; \\fill (-40,{-t}) -- ++(-6.35,0) -- ++(6.35,-6.35) -- cycle;")
    return s
hoy = comun(6.35) + [rect(36.5, 0, 100, 19.05), rect(20, 19.05, 100, 31.75), rect(60, -24, 80, 48, 'chapa vista'), rect(55, 34.75, 85, 48, 'chapa vista'), rect(55, -22, 85, -9.35, 'chapa vista'),
    cv(-6.35, 0, -50, -9, '6.35'), rot(90, 26, 108, 44, 'grapa\\\\AHG'), rot(92, 9, 108, 14, 'suplemento\\\\AHS'), rot(80, -16, 108, -26, 'M20×70'),
    cv(-6.35-197.3+128, -6.35, -40, -16, 'poste 197.3')]
clip = ["\\draw[chapa corte inv] (42.5,0)--(87.5,0)--(87.5,16)--(83,20)--(47,20)--(42.5,14)--cycle;",
        "\\draw[chapa corte inv] (11.3,27.7)--(41,27.7)--(45,20)--(87,20)--(87,26)--(75,30)--(52,30)--(46,36)--(14,36)--(11.3,33)--cycle;",
        "\\fill[gray!70] (14.3,15.6)--(27.2,14.6)--(27.2,27.7)--(14.3,27.7)--cycle;",
        rect(55, 30, 79, 33, 'chapa vista'), rect(56, 33, 78, 44, 'chapa vista'), rect(60, 44, 74, 48, 'chapa vista'),
        "\\fill (87.5,0)--(93.2,0)--(87.5,5.7)--cycle;"]
clip.append(rect(36, 1, 42, 27.7, 'chapa vista'))
nue = comun(12.7) + clip + [cv(-12.7, 0, -50, -9, '12.7'), cv(-12.7-75, -12.7, -40, -16, 'poste 190.95'),
    ch(35.5, 42.5, 0, 66, "7"), ch(87.5, 100, 0, -24, '12.5'), rot(80, 23, 108, 40, 'clip soldable\\\\VA 105/36/13'), rot(20, 21, 26, 56, 'goma 13', 'south'),
    rot(91, 1.5, 108, 12, 'filete 6: fondo, dos\\\\lados y chaflán'), rot(5, 3, 3, 38, "calce AHC\\\\(sin cambio)", "south").replace('(5,3)', '(5,4)')]
pl = [rect(-50, -100, 100, 100, 'chapa vista'), "\\draw[dashed] (-40,-40) rectangle (40,40);", rect(-34, -100, -24.5, 100, 'chapa corte'), rect(-9.5, -90, 10.5, 90, 'chapa vista'),
    "\\draw[dash dot] (35.5,-108)--(35.5,108);", "\\draw[line width=2pt] (46.5,35.5)--(87.5,35.5)--(87.5,-35.5)--(61.5,-35.5)--(48,-13.5);",
    "\\draw[chapa vista,fill=gray!25] (42.5,-4.5)--(42.5,30)--(46.5,35.5)--(87.5,35.5)--(87.5,-35.5)--(61.5,-35.5)--(42.5,-4.5)--cycle;",
    "\\draw (67,0) circle (8);", "\\draw[dashed] (11.3,-30) rectangle (46,30);",
    ch(35.5, 42.5, -40, -66, '7'), ch(87.5, 100, -35.5, -76.5, '12.5'), ch(42.5, 87.5, -36, -88, '45'), ch(-50, 100, -100, -24, '150'), cv(-100, 100, -50, -14, '200'),
    cv(35.5, 100, 87.5, 24, '64.5'), cv(-35.5, 35.5, 87.5, 24, '71'), cv(-100, -35.5, 87.5, 24, '64.5'),
    "\\node[font=\\scriptsize,anchor=south] at (35.5,108) {punta del ala de la UPN 140};", rot(75, 35.5, 122, 112, 'filete de cateto 6 (línea gruesa):\\\\fondo, dos lados y chaflán;\\\\sin cordón hacia el ala'), rot(5, 80, -10, 118, 'calce 20×180', 'south'), rot(-30, 95, -58, 112, 'chapa vertical', 'south')]
def clip_planta(d): return [l for l in ("\\draw[line width=2pt] (46.5,%s)--(87.5,%s)--(87.5,%s)--(61.5,%s)--(48,%s);" % (d+35.5, d+35.5, d-35.5, d-35.5, d-13.5),
    "\\draw[chapa vista,fill=gray!25] (42.5,%s)--(42.5,%s)--(46.5,%s)--(87.5,%s)--(87.5,%s)--(61.5,%s)--cycle;" % (d-4.5, d+30, d+35.5, d+35.5, d-35.5, d-35.5),
    "\\draw (67,%s) circle (8);" % d, "\\draw[dashed] (11.3,%s) rectangle (46,%s);" % (d-30, d+30))]
pl2 = pl[:5] + clip_planta(52) + clip_planta(-52) + [ch(35.5, 42.5, -87.5, -24, '7'), ch(87.5, 100, -87.5, -24, '12.5')] + [
    cv(a, b, 87.5, 24, t) for a, b, t in ((87.5, 100, '12.5'), (16.5, 87.5, '71'), (-16.5, 16.5, '33'), (-87.5, -16.5, '71'), (-100, -87.5, '12.5'))] + ["\\node[font=\\scriptsize,anchor=south] at (35.5,108) {punta del ala};"]
T = lambda c, e=.05: f"\\begin{{tikzpicture}}[x={e}cm,y={e}cm]" + '\n'.join(c) + "\\end{tikzpicture}"
tex = r"""\documentclass[10pt]{article}\usepackage[a4paper,landscape,margin=1cm]{geometry}\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage[spanish,es-noshorthands]{babel}
\usepackage{newunicodechar}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{Ø}{\O}\usepackage{shigley-tikz,booktabs}\usetikzlibrary{decorations.pathmorphing}\pagestyle{empty}\parindent0pt
\begin{document}\textbf{\large Unión cinta--puente: apoyo deslizante con clip VA 105/36/13} \hfill 29 dic 2026 · 20 apoyos por puente, 22 clips · medidas en mm\par\smallskip
\begin{minipage}[t]{.49\linewidth}\textbf{HOY} (grapa), corte\par """ + T(hoy) + r"\par\medskip\textbf{NUEVO} (clip), corte\par " + T(nue) + r"""\end{minipage}\hfill
\begin{minipage}[t]{.5\linewidth}\begin{minipage}[t]{.55\linewidth}\textbf{NUEVO}, planta: 18 apoyos\par """ + T([l for l in pl if 'línea gruesa' not in l], .036) + r"""\end{minipage}\hfill\begin{minipage}[t]{.43\linewidth}\textbf{NUEVO}, planta: M646 y M647\par """ + T(pl2, .036) + r"""\end{minipage}\par\medskip\footnotesize
\begin{tabular}{@{}lll@{}}\toprule Pieza & Hoy & Nuevo\\\midrule
Asiento AHM & 150×200×6.35 con Ø22 & 150×200×12.7 sin agujero\\ Poste CUCM & largo 197.3 & largo 190.95 (igual al CUCF)\\ Grapa AHG & 80×64×12.7 & se elimina\\ Suplemento AHS & 63.5×80×19.05 & se elimina\\
M20×70, tuerca, 2 arandelas & 1 juego & se elimina\\ Clip VA 105/36/13 & --- & 1 (2 en M646 y M647), con M16 8.8 a 175 N·m\\\bottomrule\end{tabular}\par\smallskip
Línea gruesa: filete de cateto 6 en el fondo, los dos lados y el chaflán, sin cordón hacia el ala.\par M646 y M647: los dos apoyos centrales del lado del redler, a 119 a cada lado del medio del puente. Los dos clips van con la misma orientación.\par Sin cambio: calce AHC, chapa vertical, cartelas, refuerzos y los 2 apoyos fijos. Chapas F-24. Clip según la ficha del fabricante: luz de 7, goma 13 y garganta 4 como mínimo; la forma sin cota, a escala de la ficha.\end{minipage}\end{document}"""
open('plano-clip.tex', 'w', encoding='utf-8').write(tex)
r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'plano-clip.tex'], capture_output=True, text=True, errors='replace')
print([l for l in r.stdout.split('\n') if l.startswith('!') or 'Output' in l])

for n, c, e in (('clip-corte', nue, .055), ('clip-planta', pl, .042)):      # las mismas vistas, sueltas, para la memoria
    pre = tex.split(r'\begin{document}')[0].replace(r'\documentclass[10pt]{article}\usepackage[a4paper,landscape,margin=1cm]{geometry}', r'\documentclass[border=3pt]{standalone}')
    open(n + '.tex', 'w', encoding='utf-8').write(pre + r'\begin{document}' + T(c, e) + r'\end{document}')
    subprocess.run(['pdflatex', '-interaction=nonstopmode', '-output-directory=../rev-8', n + '.tex'], capture_output=True); os.remove(n + '.tex')
for f in [*glob.glob('../rev-8/clip-*.aux'), *glob.glob('../rev-8/clip-*.log'), 'plano-clip.aux', 'plano-clip.log']: os.remove(f)
