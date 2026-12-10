"""Planos de pieza (esquema tipo plano, estilo Shigley) de las placas de la unión cinta–puente.
Uso: python piezas.py  -> piezas-union-cinta-puente.tex / .pdf (shigley-tikz.sty, logo Laurus).
Geometría: STEP UCP Fijo y Móvil del 10/12 (20:59), tal cual (Rev. 5). Antes: propuesta del 10/12 20:39 (descartada por Fede).
  deslizante: asiento y chapa vertical de ½″, 120 de largo (chapa 90 de alto), colisa 22×50 centrada a 45 del borde inferior;
  fijo: asiento ½″ 100×200, chapa vertical ½″ 90×200 con 2 Ø22 a ±60 y 45 del borde inferior;
  calce 40×120×6,35 (los 22); cartela G10 65×65×6,35; cubrejunta 50×150×6,35; arandela-placa 8 del deslizante (S-027).
Cada pieza: vista de frente y canto, cotas desde bordes de pieza, material, origen y cantidad por puente."""
import subprocess, shutil
from pathlib import Path
H = Path(__file__).resolve().parent
S = 0.055                        # cm por mm (escala 1:1,8 aprox. en A4 apaisada)
f = lambda v: f'{v:.2f}'
def pt(x, y): return f'({f(x*S)},{f(y*S)})'
def cota(a, b, d, txt, opt=''): return f'\\sgcota[{opt}]{{{f(a[0]*S)},{f(a[1]*S)}}}{{{f(b[0]*S)},{f(b[1]*S)}}}{{{d}}}{{{txt}}}'
num = lambda v: (f'{v:.2f}'.rstrip('0').rstrip('.')).replace('.', ',')

def placa(P):
    """Vista de frente (L × A) con agujeros, y vista de canto (espesor) a la derecha."""
    global S
    L, A, t = P['L'], P['A'], P['t']
    S = min(0.055, 11.5/(L + 60))                  # la pieza y su canto entran en media hoja
    o = [f'\\draw[chapa vista] {pt(0,0)} rectangle {pt(L,A)};']
    if P.get('tri'):                                     # cartela: triángulo rectángulo de catetos L y A
        o = [f'\\draw[chapa vista] {pt(0,0)}--{pt(L,0)}--{pt(0,A)}--cycle;']
    for (x, y, d) in P.get('agujeros', []):
        o.append(f'\\draw[sg/visible,fill=white] {pt(x,y)} circle ({f(d/2*S)});')
        o.append(f'\\sgcentro{{{f(x*S)},{f(y*S)}}}{{{f((d/2+5)*S)}}}')
    for (x, y, l, d) in P.get('colisas', []):
        r = d/2
        o.append(f'\\draw[sg/visible,fill=white] {pt(x-l/2+r,y-r)}--{pt(x+l/2-r,y-r)} arc[start angle=-90,end angle=90,radius={f(r*S)}]'
                 f'--{pt(x-l/2+r,y+r)} arc[start angle=90,end angle=270,radius={f(r*S)}]--cycle;')
        o.append(f'\\sgcentro{{{f(x*S)},{f(y*S)}}}{{{f((l/2+5)*S)}}}')
    # cotas generales
    o.append(cota((0, 0), (L, 0), -0.55, num(L)))
    o.append(cota((0, 0), (0, A), 0.55, num(A)))
    # cotas de agujeros desde el borde izquierdo y el inferior
    hx = sorted({x for x, _, _ in P.get('agujeros', [])} | {x for x, _, _, _ in P.get('colisas', [])})
    hy = sorted({y for _, y, _ in P.get('agujeros', [])} | {y for _, y, _, _ in P.get('colisas', [])})
    lv = A + 0.0
    prev = 0.0
    for i, x in enumerate(hx):
        o.append(cota((prev, A), (x, A), 0.45 + 0.0*i, num(x - prev)))
        prev = x
    if hx:
        o.append(cota((prev, A), (L, A), 0.45, num(L - prev)))
    for y in hy:
        o.append(cota((L, 0), (L, y), -0.45, num(y)))
    for (x, y, l, d) in P.get('colisas', []):
        o.append(cota((x - l/2, y - d/2), (x + l/2, y - d/2), -0.35, num(l)))
    for (x, y, d) in P.get('agujeros', [])[:1]:
        o.append(f'\\node[rotulo,anchor=south west] at {pt(x+d/2+1,y+d/2-2)} {{Ø{num(d)}}};')
    for (x, y, l, d) in P.get('colisas', []):
        o.append(f'\\node[rotulo,anchor=south west] at {pt(x+l/2+1,y+d/2-2)} {{colisa {num(d)}×{num(l)}}};')
    # canto
    xc = L + 45
    o.append(f'\\draw[chapa corte] {pt(xc,0)} rectangle {pt(xc+t,A if not P.get("tri") else A)};')
    o.append(cota((xc, A), (xc + t, A), 0.45, num(t)))
    o.append(f'\\node[rotulo,anchor=north] at {pt(xc+t/2,-4)} {{canto}};')
    return '\n'.join(o)

PIEZAS = [
    dict(cod='P1', nombre='Asiento del deslizante', L=200, A=94, t=6.35, mat='F-24 (IRAM-IAS U 500-503), 6,35', origen='cara del tubo 120×120×6,35 (corte térmico)',
         cant='20', nota='Sin agujeros. Centrado sobre el poste (7 por lado).'),
    dict(cod='P2', nombre='Chapa vertical del deslizante', L=200, A=80, t=6.35, mat='F-24, 6,35', origen='cara del tubo 120×120×6,35 (corte térmico)', cant='20',
         colisas=[(100, 50, 50, 22)], nota='Colisa horizontal 22×50 (ovalado largo M20, CIRSOC 301 t.J.3.3) centrada; eje a 50 del borde inferior. \\textbf{F6 a fatiga: 1,02, corrección pendiente}.'),
    dict(cod='P3', nombre='Asiento del fijo', L=200, A=94, t=12.7, mat='F-24, chapa ½″', origen='chapa láser', cant='2',
         nota='Sin agujeros. Centrado sobre el poste; deja 9,8 de ceja para W7 (filete 6).'),
    dict(cod='P4', nombre='Chapa vertical del fijo', L=200, A=80, t=12.7, mat='F-24, chapa ½″', origen='chapa láser', cant='2',
         agujeros=[(40, 50, 22), (160, 50, 22)], nota='2 Ø22 a ±60 del centro; eje a 50 del borde inferior (30 al superior ≥ 26, CIRSOC 301 t.J.3.4). Cara de contacto con la UPN sin pintura (par pretensado).'),
    dict(cod='P5', nombre='Calce', L=180, A=20, t=6.35, mat='F-24, 6,35', origen='cara del tubo 120×120×6,35', cant='22',
         nota='Mismo calce en los 22 apoyos, a 15 de la cara interior de la chapa vertical; filete 5 en los dos lados largos y los extremos (W9). Soldar W8 antes.'),
    dict(cod='P6', nombre='Cartela G10', L=65, A=65, t=6.35, tri=True, mat='F-24, 6,35', origen='cara del tubo 120×120×6,35', cant='44 (2 por apoyo)',
         nota='Triángulo rectángulo; los catetos van al TS y al poste (W2/W3, filete 5 doble).'),
    dict(cod='P7', nombre='Cubrejunta', L=50, A=150, t=6.35, mat='F-24, 6,35', origen='cara del tubo 120×120×6,35', cant='44 (2 por apoyo)',
         nota='60 sobre el TS y 90 sobre el poste; filete 5 en el contorno (W4/W5).'),
    dict(cod='P8', nombre='Arandela-placa del deslizante', L=80, A=40, t=8, mat='F-24, chapa 8', origen='chapa láser', cant='20',
         agujeros=[(40, 20, 22)], nota='Cubre toda la colisa con el bulón en cualquier posición (CIRSOC 301 J.3.2: chapa ≥ 8 sobre ovalados largos).'),
]

def bloque(P):
    return (f"\\begin{{minipage}}[t]{{0.49\\linewidth}}\n\\textbf{{{P['cod']} · {P['nombre']}}}\\\\[1mm]\n"
            "\\begin{tikzpicture}\n" + placa(P) + f"\n\\node[rotulo,anchor=north west] at (0,{-1.25}) {{escala 1:{num(round(1/(S*10),1))}}};" + "\n\\end{tikzpicture}\\\\[1mm]\n"
            f"{{\\small {P['L']:g} × {P['A']:g} × {num(P['t'])}; {P['mat']}; origen: {P['origen']}; cantidad por puente: {P['cant']}.\\\\ {P['nota']}}}\n"
            "\\end{minipage}")

def paginas():
    out = []
    for i in range(0, len(PIEZAS), 2):
        par = PIEZAS[i:i+2]
        out.append('\\noindent' + '\\hfill'.join(bloque(P) for P in par) + '\n\\vspace{6mm}\n')
    return '\n'.join(out)

DOC = r"""\documentclass[10pt]{article}
\usepackage[a4paper,landscape,margin=1.2cm,top=1.6cm]{geometry}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage[spanish]{babel}
\usepackage{graphicx,booktabs,xcolor,fancyhdr,amsmath,newunicodechar}\newunicodechar{″}{\ensuremath{^{\prime\prime}}}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{Ø}{\O}\newunicodechar{±}{\ensuremath{\pm}}\newunicodechar{≥}{\ensuremath{\ge}}
\usepackage{shigley-tikz}
\pagestyle{fancy}\fancyhf{}
\lhead{\includegraphics[height=0.55cm]{laurus-logo-sin-bajada.pdf}\quad\small Nómade · Scrapper · Unión cinta–puente: piezas (esquema, no es plano)}
\rhead{\small 10 dic 2026 · Rev. 5 · ABIERTO}\cfoot{\small\thepage}
\renewcommand{\headrulewidth}{0.6pt}
\begin{document}
\noindent{\small\textbf{CONTIENE SUPUESTOS A VERIFICAR / ABIERTO:} medidas de los STEP UCP Fijo y Móvil del 10/12 (20:59). \textbf{F6 (fatiga de la chapa vertical del deslizante) da 1,02: la corrección (bulón a 45, chapa de 220 o ½″) la define el responsable y puede cambiar P2.} Bulón del deslizante pretensado o no: pendiente (ISO 5049-1 §6.2.2 / §6.3). S-U15 (holgura arandela–radio de la UPN). Distancias a borde según CIRSOC 301-2018 t.J.3.4 para bordes cortados térmicamente (26 para M20); con bordes cizallados serían 34. Cotas en mm desde bordes de pieza. Tolerancias y marcado: planos de taller en las hojas Laurus de SolidWorks (D-64)}

\medskip
""" + paginas() + r"""
\vfill
{\small\begin{tabular}{@{}llllll@{}}\toprule Cód. & Pieza & Medidas [mm] & Material & Origen & Cant. por puente\\\midrule
""" + '\n'.join(f"{P['cod']} & {P['nombre']} & {P['L']:g} × {P['A']:g} × {num(P['t'])} & {P['mat'].split(',')[0]} & {P['origen']} & {P['cant']}\\\\" for P in PIEZAS) + r"""
\bottomrule\end{tabular}}
\end{document}
"""
if __name__ == '__main__':
    (H / 'piezas-union-cinta-puente.tex').write_text(DOC, encoding='utf-8')
    for _ in range(2):
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'piezas-union-cinta-puente.tex'], cwd=H, capture_output=True, text=True)
    print('OK' if (H / 'piezas-union-cinta-puente.pdf').exists() and r.returncode == 0 else r.stdout[-2000:])
