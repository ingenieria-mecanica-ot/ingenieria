"""Planos de pieza (esquema tipo plano, estilo Shigley) de las placas de la unión cinta–puente, Rev. 5 (10/12).
Uso: python piezas.py  -> piezas-union-cinta-puente.tex / .pdf (shigley-tikz.sty, logo Laurus).
Geometría: STEP UCP Fijo y Móvil del 10/12 20:59 con D-75 (½″ en los 22: asiento 94×200, chapa vertical 80×200; calce 20×180×6,35;
bulones a 50) y D-76. Cada pieza: frente y canto, cotas desde bordes, material, origen y cantidad por puente."""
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
    if P.get('tri'):                                     # cartela G10 (STEP UCP 10.03.01.02): 65×65 con despunte 10 y chaflán 32,5
        d, c = P['despunte'], P['chaflan']
        o = [f'\\draw[chapa vista] {pt(d,0)}--{pt(L,0)}--{pt(L,A-c)}--{pt(L-c,A)}--{pt(0,A)}--{pt(0,d)}--cycle;']
        o.append(cota((L - c, A), (L, A), 0.45, num(c)))                   # chaflán
        o.append(cota((L, A - c), (L, A), -0.45, num(c)))
        o.append(f'\\draw[sg/fina] {pt(d/3,d/3)}--{pt(-12,-10)}; \\node[rotulo,anchor=east] at {pt(-12,-10)} {{despunte {num(d)}×{num(d)} (rincón poste–TS)}};')
    if P.get('redonda'):                                 # arandela redonda (D-83): círculo Ø L con agujero central
        o = [f'\\draw[chapa vista] {pt(L/2,A/2)} circle ({f(L/2*S)});']
    for (x, y, d) in P.get('agujeros', []):
        o.append(f'\\draw[sg/visible,fill=white] {pt(x,y)} circle ({f(d/2*S)});')
        o.append(f'\\sgcentro{{{f(x*S)},{f(y*S)}}}{{{f((d/2+5)*S)}}}')
    for (x, y, l, d) in P.get('colisas', []):
        r = d/2
        o.append(f'\\draw[sg/visible,fill=white] {pt(x-l/2+r,y-r)}--{pt(x+l/2-r,y-r)} arc[start angle=-90,end angle=90,radius={f(r*S)}]'
                 f'--{pt(x-l/2+r,y+r)} arc[start angle=90,end angle=270,radius={f(r*S)}]--cycle;')
        o.append(f'\\sgcentro{{{f(x*S)},{f(y*S)}}}{{{f((l/2+5)*S)}}}')
    # cotas generales
    if P.get('redonda'):
        o.append(cota((0, A/2), (L, A/2), -(A/2*S + 0.55), 'Ø' + num(L)))
        o.append(f'\\node[rotulo,anchor=south west] at {pt(L/2+P["agujeros"][0][2]/2+1,A/2+2)} {{Ø{num(P["agujeros"][0][2])}}};')
        xc = L + 45
        o.append(f'\\draw[chapa corte] {pt(xc,0)} rectangle {pt(xc+t,A)};')
        o.append(cota((xc, A), (xc + t, A), 0.45, num(t)))
        o.append(f'\\node[rotulo,anchor=north] at {pt(xc+t/2,-4)} {{canto}};')
        return '\n'.join(o)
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
    dict(cod='P1', nombre='Asiento (los 22)', L=200, A=94, t=12.7, mat='F-24 (IRAM-IAS U 500-503), chapa ½″', origen='chapa láser',
         cant='22', nota='Sin agujeros. Centrado sobre el poste (7 por lado). Mismo asiento en fijos y deslizantes (D-75).'),
    dict(cod='P2', nombre='Chapa vertical del deslizante', L=200, A=80, t=12.7, mat='F-24, chapa ½″', origen='chapa láser', cant='20',
         colisas=[(100, 50, 50, 22)], nota='Colisa horizontal 22×50 (ovalado largo M20, CIRSOC 301 t.J.3.3) centrada; eje a 50 del borde inferior (D-75).'),
    dict(cod='P4', nombre='Chapa vertical del fijo', L=200, A=80, t=12.7, mat='F-24, chapa ½″', origen='chapa láser', cant='2',
         agujeros=[(40, 50, 22), (160, 50, 22)], nota='2 Ø22 a ±60 del centro; eje a 50 del borde inferior (30 al superior ≥ 26, CIRSOC 301 t.J.3.4). Cara de contacto con la UPN sin pintura (par pretensado).'),
    dict(cod='P5', nombre='Calce', L=180, A=20, t=6.35, mat='F-24, 6,35', origen='cara del tubo 120×120×6,35', cant='22',
         nota='Mismo calce en los 22 apoyos, a 15 de la cara interior de la chapa vertical; filete 5 en los dos lados largos y los extremos (W9). Soldar W8 antes.'),
    dict(cod='P6', nombre='Cartela G10', L=65, A=65, t=6.35, tri=True, despunte=10, chaflan=32.5, mat='F-24, 6,35', origen='cara del tubo 120×120×6,35', cant='44 (2 por apoyo)',
         nota='Placa 65 × 65 con despunte 10 × 10 en el rincón poste–TS y chaflán 32,5 × 32,5 en la punta (STEP UCP, pieza 10.03.01.02 - G10). Lados de 55 contra el TS y contra el poste (W2/W3, filete 5 doble).'),
    dict(cod='P7', nombre='Cubrejunta', L=50, A=150, t=6.35, mat='F-24, 6,35', origen='cara del tubo 120×120×6,35', cant='44 (2 por apoyo)',
         nota='60 sobre el TS y 90 sobre el poste; filete 5 en el contorno (W4/W5).'),
    dict(cod='P8', nombre='Arandela redonda del deslizante', L=84, A=84, t=6.35, redonda=True, dim='Ø84 × 6,35', mat='F-24, 6,35', origen='cara del tubo 120×120×6,35, corte láser', cant='20',
         agujeros=[(42, 42, 22)], nota='Redonda: no tiene orientación, no puede girar y dejar la colisa descubierta (D-83). Radio 42 ≥ 39 = 50 − 11: cubre la colisa 22×50 con el bulón en cualquier punto (CIRSOC 301 J.3.2; con bulón común 4.6 no rige el mínimo de 8, D-82). Borde inferior a 8 del asiento (3 sobre el filete W7).'),
]

def bloque(P):
    return (f"\\begin{{minipage}}[t]{{0.49\\linewidth}}\n\\textbf{{{P['cod']} · {P['nombre']}}}\\\\[1mm]\n"
            "\\begin{tikzpicture}\n" + placa(P) + f"\n\\node[rotulo,anchor=north west] at (0,{-1.25}) {{escala 1:{num(round(1/(S*10),1))}}};" + "\n\\end{tikzpicture}\\\\[1mm]\n"
            f"{{\\small {P.get('dim') or f"{P['L']:g} × {P['A']:g} × {num(P['t'])}"}; {P['mat']}; origen: {P['origen']}; cantidad por puente: {P['cant']}.\\\\ {P['nota']}}}\n"
            "\\end{minipage}")

def paginas(PZ=None):
    PZ = PIEZAS if PZ is None else PZ
    out = []
    for i in range(0, len(PZ), 2):
        par = PZ[i:i+2]
        out.append('\\noindent' + '\\hfill'.join(bloque(P) for P in par) + '\n\\vspace{6mm}\n')
    return '\n'.join(out)

def doc(PZ, tit, aviso):
    return r"""\documentclass[10pt]{article}
\usepackage[a4paper,landscape,margin=1.2cm,top=1.6cm]{geometry}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage[spanish]{babel}
\usepackage{graphicx,booktabs,xcolor,fancyhdr,amsmath,newunicodechar}\newunicodechar{″}{\ensuremath{^{\prime\prime}}}\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{−}{\ensuremath{-}}\newunicodechar{Ø}{\O}\newunicodechar{±}{\ensuremath{\pm}}\newunicodechar{≥}{\ensuremath{\ge}}
\usepackage{shigley-tikz}
\pagestyle{fancy}\fancyhf{}
\lhead{\includegraphics[height=0.55cm]{laurus-logo-sin-bajada.pdf}\quad\small Nómade · Scrapper · Unión cinta–puente: """ + tit + r""" (esquema, no es plano)}
\rhead{\small 10 dic 2026 · Rev. 5 · a verificar}\cfoot{\small\thepage}
\renewcommand{\headrulewidth}{0.6pt}
\begin{document}
""" + aviso + r"""

\medskip
""" + paginas(PZ) + r"""
\vfill
{\small\begin{tabular}{@{}llllll@{}}\toprule Cód. & Pieza & Medidas [mm] & Material & Origen & Cant. por puente\\\midrule
""" + '\n'.join(f"{P['cod']} & {P['nombre']} & {P.get('dim') or f"{P['L']:g} × {P['A']:g} × {num(P['t'])}"} & {P['mat'].split(',')[0]} & {P['origen']} & {P['cant']}\\\\" for P in PZ) + r"""
\bottomrule\end{tabular}}
\end{document}
"""

PIEZAS_B = [
    dict(cod='P1B', nombre='Asiento del deslizante, opción B', L=200, A=142, t=12.7, mat='F-24 (IRAM-IAS U 500-503), chapa ½″', origen='chapa láser (única del apoyo)',
         cant='20', agujeros=[(100, 115, 22)], nota='47 hacia la chapa vertical y 95 hacia la punta del ala de la UPN (xd −47…95). Agujero Ø22 a 27 del borde de la punta del ala (xd 68), centrado a lo largo. Los 2 fijos siguen con P1 (94).'),
    dict(cod='P8B', nombre='Grapa', L=150, A=75, t=6.35, mat='F-24, 6,35', origen='cara del tubo 120×120×6,35 (plano 81,9)', cant='20',
         agujeros=[(75, 48, 22)], nota='xd 20…95: pasa 15,5 sobre el ala inferior de la UPN con 2,7 de luz. Agujero a 27 del borde exterior. No se suelda: se aprieta con el bulón HV.'),
    dict(cod='P9B', nombre='Suplemento (3 capas)', L=150, A=57.5, t=6.35, mat='F-24, 6,35', origen='cara del tubo 120×120×6,35', cant='60 (3 por apoyo)',
         agujeros=[(75, 30.5, 22)], nota='xd 37,5…95, a 2 de la punta del ala (tope del retroceso). Capas soldadas entre sí y al asiento: filete 5 en los dos lados de 150 (W10).'),
]

DOC = doc(PIEZAS, "piezas", r"""\noindent{\small\textbf{CONTIENE SUPUESTOS A VERIFICAR:} medidas de los STEP UCP Fijo y Móvil del 10/12 (20:59) con ½″ en los 22 apoyos y poste de 190,95 (D-75); bulón del deslizante sin pretensar (D-76). S-U15 (holgura arandela–radio de la UPN). Distancias a borde según CIRSOC 301-2018 t.J.3.4 para bordes cortados térmicamente (26 para M20); con bordes cizallados serían 34. Cotas en mm desde bordes de pieza. Tolerancias y marcado: planos de taller en las hojas Laurus de SolidWorks (D-64)}""")
DOC_B = doc(PIEZAS_B, "piezas de la opción B, grapa", r"""\noindent{\small\textbf{OPCIÓN B, EN ESTUDIO. CONTIENE SUPUESTOS A VERIFICAR:} geometría esquemática sin CAD (S-U24); ancho efectivo de la grapa (S-U23). Las piezas comunes (P2 sin colisa, P5, P6, P7) son las de la opción A; sale P8 (arandela Ø84).}""")

if __name__ == '__main__':
    (H / 'piezas-union-cinta-puente.tex').write_text(DOC, encoding='utf-8')
    for _ in range(2):
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'piezas-union-cinta-puente.tex'], cwd=H, capture_output=True, text=True)
    print('OK' if (H / 'piezas-union-cinta-puente.pdf').exists() and r.returncode == 0 else r.stdout[-2000:])
    (H / 'piezas-grapa.tex').write_text(DOC_B, encoding='utf-8')
    for _ in range(2):
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', 'piezas-grapa.tex'], cwd=H, capture_output=True, text=True)
    print('OK B' if (H / 'piezas-grapa.pdf').exists() and r.returncode == 0 else r.stdout[-2000:])
