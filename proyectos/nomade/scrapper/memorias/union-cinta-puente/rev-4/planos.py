"""Unión cinta–puente, Rev. 4: esquemas tipo plano (Shigley, shigley-tikz.sty) del apoyo FIJO y del DESLIZANTE.

Geometría (mm): STEP "UCP - Fijo" / "UCP - Movil" del 9 dic (poste, TS, cartelas, cubrejuntas, asiento 200, chapa vertical
200 × 80) + solución de la Rev. 4 (10 dic, Fede): fijo con asiento 100 y chapa vertical de ½″ cortadas a láser (calc.py,
opción D); deslizante con chapas de 6,35 del tubo 120×120 (opción C) y 1 bulón M20 centrado en colisa; calce 20 × 180 × 6,35
en los dos. Lo que no está en el CAD (calce, posición del bulón con el calce, arandela-placa) es ESQUEMÁTICO.
Uso: python planos.py -> planos-union-cinta-puente-rev4.tex y .pdf (pdflatex, 2 pasadas no hacen falta).
"""
import subprocess
from pathlib import Path
HERE = Path(__file__).parent

# ------------------------------------------------------------------ geometría común
TS, TP, RP = 80.0, 6.35, 12.7          # TS 80×80×6,35; radio exterior 2t (STEP)
HP = 197.3                             # poste sobre la cara superior del TS (STEP)
ZPO = 37.2                             # cara exterior de la chapa vertical desde el eje del poste (STEP)
LCH, HCH, LCA, TCA, BCA = 200.0, 80.0, 180.0, 6.35, 20.0
H_UPN, B_UPN, TW_UPN, TF_UPN = 140.0, 60.0, 7.0, 10.0
YB_UPN = 40.0                          # eje del bulón sobre la cara inferior del ala de la UPN (CAD: 40 sobre el asiento, sin calce)
TIPOS = {
    'fijo': dict(t=12.7, b=100.0, wp=6, wo=8, wi=5, cant=2, nom='Apoyo FIJO',
                 sub='2 por cinta, extremo H (M306 y M308 en RISA)', mat='Chapa ½″ F-24, láser'),
    'desl': dict(t=6.35, b=94.0, wp=5, wo=5, wi=5, cant=20, nom='Apoyo DESLIZANTE',
                 sub='20 por cinta', mat='Tubo 120×120×6,35 F-24 (cara plana)'),
}
f = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.').replace('.', '{,}')


def seccion(T):
    """Corte A–A (plano YZ por el eje del poste), horizontal = z."""
    t, b, wp, wo, wi = T['t'], T['b'], T['wp'], T['wo'], T['wi']
    ys, yt = HP, HP + t
    zp0 = ZPO - t; zc1 = zp0 - wi - 1; zc0 = zc1 - BCA
    yU = yt + TCA; zw1 = zp0; zw0 = zw1 - TW_UPN; zf = zw1 - B_UPN; yb = yU + YB_UPN
    L = []
    a = L.append
    # TS: paredes superior e inferior cortadas, fondo visto
    a(rf'\fill[sgChapa!60] (-140,{-TS+TP}) rectangle (140,{-TP});')
    a(rf'\draw[chapa corte] (-140,{-TP}) rectangle (140,0); \draw[chapa corte] (-140,{-TS}) rectangle (140,{-TS+TP});')
    a(r'\draw[sg/fina] (-140,-85) -- (-140,5) (140,-85) -- (140,5);')
    a(r'\node[rotulo pieza] at (0,-40) {TS 80×80×6,35};')
    # poste cortado
    a(rf'\fill[sgChapa!60] ({-TS/2+TP},0) rectangle ({TS/2-TP},{ys});')
    a(rf'\draw[chapa corte] (-40,0) rectangle ({-40+TP},{ys}); \draw[chapa corte] ({40-TP},0) rectangle (40,{ys});')
    a(r'\node[rotulo pieza,rotate=90] at (0,110) {poste 80×80×6,35};')
    # cartelas cortadas (triángulo 65×65)
    a(r'\draw[chapa corte inv] (40,0) -- (105,0) -- (40,65) -- cycle; \draw[chapa corte inv] (-40,0) -- (-105,0) -- (-40,65) -- cycle;')
    a(r'\sgfilete{40,0}{90}{0}{1.8mm} \sgfilete{-40,0}{90}{180}{1.8mm}')
    # asiento + filete asiento–poste
    a(rf'\draw[chapa corte inv] ({-b/2},{ys}) rectangle ({b/2},{yt});')
    a(rf'\fill[soldadura] (40,{ys}) -- ({40+wp},{ys}) -- (40,{ys-wp}) -- cycle; \fill[soldadura] (-40,{ys}) -- ({-40-wp},{ys}) -- (-40,{ys-wp}) -- cycle;')
    # chapa vertical + filetes
    a(rf'\draw[chapa corte] ({zp0},{yt}) rectangle ({ZPO},{yt+HCH});')
    a(rf'\fill[soldadura] ({ZPO},{yt}) -- ({ZPO+wo},{yt}) -- ({ZPO},{yt+wo}) -- cycle; \fill[soldadura] ({zp0},{yt}) -- ({zp0-wi},{yt}) -- ({zp0},{yt+wi}) -- cycle;')
    # calce + su filete exterior
    a(rf'\draw[sg/visible, fill=nueva!25, postaction={{pattern={{Lines[angle=45,distance=2pt,line width=0.3pt]}}, pattern color=nueva!80!black}}] ({zc0},{yt}) rectangle ({zc1},{yt+TCA});')
    a(rf'\fill[soldadura] ({zc0},{yt}) -- ({zc0-4},{yt}) -- ({zc0},{yt+4}) -- cycle;')
    # UPN 140 cortada (esquemática: alas de espesor constante)
    a(rf'\draw[perfil corte] ({zw1},{yU}) -- ({zf},{yU}) -- ({zf},{yU+TF_UPN}) -- ({zw0},{yU+TF_UPN}) -- ({zw0},{yU+H_UPN-TF_UPN})'
      rf' -- ({zf},{yU+H_UPN-TF_UPN}) -- ({zf},{yU+H_UPN}) -- ({zw1},{yU+H_UPN}) -- cycle;')
    a(rf'\node[rotulo pieza,anchor=east] at ({zf-4},{yU+H_UPN/2+20}) {{UPN 140 (cinta)}};')
    # bulón, arandelas, tuerca
    a(rf'\draw[bulon] ({zw0-26},{yb-10}) rectangle ({ZPO+(8 if T is TIPOS["desl"] else 3)},{yb+10});')
    if T is TIPOS['fijo']:
        a(rf'\draw[arandela] ({ZPO},{yb-18.5}) rectangle ({ZPO+3},{yb+18.5}); \draw[hex] ({ZPO+3},{yb-15}) rectangle ({ZPO+15.5},{yb+15});')
        zh = ZPO + 15.5
    else:
        a(rf'\draw[arandela] ({ZPO},{yb-25}) rectangle ({ZPO+8},{yb+25}); \draw[hex] ({ZPO+8},{yb-15}) rectangle ({ZPO+20.5},{yb+15});')
        zh = ZPO + 20.5
    a(rf'\draw[arandela] ({zw0-3},{yb-18.5}) rectangle ({zw0},{yb+18.5}); \draw[hex] ({zw0-21},{yb-15}) rectangle ({zw0-3},{yb+15});')
    a(rf'\draw[eje] ({zw0-32},{yb}) -- ({zh+8},{yb});')
    a(r'\draw[eje] (0,-95) -- (0,' + f'{yU+H_UPN+10}' + ');')
    # ---- cotas
    a(rf'\sgcota{{-40,0}}{{-40,{ys}}}{{2.9}}{{{f(HP)}}}')
    a(rf'\sgcota{{105,0}}{{40,0}}{{0.75}}{{65}}')
    a(rf'\sgcota{{-40,0}}{{-40,65}}{{0.55}}{{65}}')
    a(rf'\sgcota{{{-b/2},{ys}}}{{-40,{ys}}}{{-0.9}}{{{f(b/2-40)}}}')
    a(rf'\sgcota{{{b/2},{yt}}}{{{b/2},{ys}}}{{0.45}}{{{f(t)}}}')
    a(rf'\sgcota{{{ZPO},{yt+HCH}}}{{{ZPO},{yt}}}{{1.15}}{{80}}')
    a(rf'\sgcota{{{zp0},{yt+HCH}}}{{{ZPO},{yt+HCH}}}{{1.0}}{{{f(t)}}}')
    a(rf'\sgcota{{{ZPO},{yt+HCH}}}{{40,{yt+HCH}}}{{0.45}}{{2,8}}')
    a(rf'\sgcota{{{zc0},{yt}}}{{{zc1},{yt}}}{{-0.55}}{{20}}')
    a(rf'\sgcota{{{zf},{yU}}}{{{zf},{yb}}}{{0.75}}{{{f(YB_UPN)}}}')
    # ---- símbolos de soldadura
    a(rf'\sold{{40,{ys-2}}}{{14mm,-9mm}}{{{wp}}}{{1}}{{1}}{{W6}}')
    a(rf'\sold{{{ZPO+2},{yt+2}}}{{13mm,11mm}}{{{wo}}}{{1}}{{0}}{{W7}}')
    a(rf'\sold{{{zp0-2},{yt+2}}}{{-10mm,-24mm}}{{{wi}}}{{-1}}{{0}}{{W8}}')
    a(rf'\sold{{{zc0-2},{yt+1}}}{{-8mm,-7mm}}{{4}}{{-1}}{{0}}{{W9}}')
    a(rf'\sold{{40,1}}{{18mm,9mm}}{{6}}{{1}}{{1}}{{W1}}')
    a(rf'\sold{{-60,20}}{{-12mm,11mm}}{{5}}{{-1}}{{0}}{{W2/W3}}')
    return '\n'.join(L), yU + H_UPN


def elevacion(T):
    """Vista B (desde el lado de afuera, plano XY), horizontal = x a lo largo de la cinta."""
    t = T['t']; ys, yt = HP, HP + t
    yU = yt + TCA; yb = yU + YB_UPN
    L = []; a = L.append
    # UPN detrás (visible arriba de la chapa y fuera de sus extremos)
    a(rf'\draw[perfil] (-150,{yU}) rectangle (150,{yU+H_UPN});')
    a(rf'\draw[sg/fina] (-150,{yU+TF_UPN}) -- (150,{yU+TF_UPN}) (-150,{yU+H_UPN-TF_UPN}) -- (150,{yU+H_UPN-TF_UPN});')
    a(rf'\node[rotulo pieza] at (-110,{yU+H_UPN-14}) {{UPN 140 (cinta)}};')
    # TS cortado (sección del tubo)
    a(rf'\draw[chapa corte, even odd rule, rounded corners={RP*0.03333:.3f}cm] (-40,-80) rectangle (40,0) ({-40+TP},{-80+TP}) rectangle ({40-TP},{-TP});')
    # cubrejuntas
    a(r'\draw[chapa vista] (40,-60) rectangle (46.35,90); \draw[chapa vista] (-46.35,-60) rectangle (-40,90);')
    # poste
    a(rf'\draw[chapa vista] (-40,0) rectangle (40,{ys}); \draw[sg/fina] (-27.3,0) -- (-27.3,{ys}) (27.3,0) -- (27.3,{ys});')
    # cartela de canto (adelante)
    a(r'\draw[chapa] (-3.175,0) rectangle (3.175,65);')
    # asiento, chapa vertical, calce oculto
    a(rf'\draw[chapa vista] (-100,{ys}) rectangle (100,{yt});')
    a(rf'\draw[chapa vista,fill=nueva!12] (-100,{yt}) rectangle (100,{yt+HCH});')
    a(rf'\draw[sg/oculta] (-90,{yt}) rectangle (90,{yt+TCA});')
    if T is TIPOS['fijo']:
        for x in (-60, 60):
            a(rf'\draw[arandela] ({x},{yb}) circle ({18.5*0.03333:.3f}cm); \draw[hex] ({x},{yb}) +(0:17.3) -- +(60:17.3) -- +(120:17.3) -- +(180:17.3) -- +(240:17.3) -- +(300:17.3) -- cycle; \sgcentro{{{x},{yb}}}{{0.75}}')
    else:
        a(rf'\draw[arandela] (-40,{yb-25}) rectangle (40,{yb+25});')
        a(rf'\draw[sg/oculta, rounded corners={11*0.03333:.3f}cm] (-25,{yb-11}) rectangle (25,{yb+11});')
        a(rf'\draw[hex] (0,{yb}) +(0:17.3) -- +(60:17.3) -- +(120:17.3) -- +(180:17.3) -- +(240:17.3) -- +(300:17.3) -- cycle; \sgcentro{{0,{yb}}}{{0.75}}')
    a(r'\draw[eje] (0,-95) -- (0,' + f'{yU+H_UPN+10}' + ');')
    # cotas
    a(rf'\sgcota{{-100,{yt+HCH}}}{{100,{yt+HCH}}}{{1.0}}{{200}}' if False else rf'\sgcota{{-100,{ys}}}{{100,{ys}}}{{-0.9}}{{200}}')
    a(rf'\sgcota{{-90,{yt}}}{{90,{yt}}}{{-0.45}}{{180 (calce, oculto)}}' if False else '')
    a(rf'\sgcota{{46.35,-60}}{{46.35,0}}{{-0.6}}{{60}}')
    a(rf'\sgcota{{46.35,0}}{{46.35,90}}{{-0.6}}{{90}}')
    a(rf'\sgcota{{-40,-80}}{{40,-80}}{{-0.5}}{{80}}')
    if T is TIPOS['fijo']:
        a(rf'\sgcota{{-100,{yt+HCH}}}{{-60,{yt+HCH}}}{{0.6}}{{40}}')
        a(rf'\sgcota{{-60,{yt+HCH}}}{{60,{yt+HCH}}}{{0.6}}{{120}}')
        a(rf'\sgcota{{60,{yt+HCH}}}{{100,{yt+HCH}}}{{0.6}}{{40}}')
        a(rf'\node[font=\scriptsize,anchor=west] at (104,{yb+18}) {{2 × Ø22}};')
    else:
        a(rf'\sgcota{{-25,{yt+HCH}}}{{25,{yt+HCH}}}{{0.6}}{{50}}')
        a(rf'\sgcota{{-100,{yt+HCH}}}{{-25,{yt+HCH}}}{{0.6}}{{75}}')
        a(rf'\node[font=\scriptsize,anchor=west] at (104,{yb+18}) {{colisa 22 × 50 (oculta)}};')
    a(rf'\sgcota{{100,{yt}}}{{100,{yb}}}{{-0.5}}{{{f(TCA+YB_UPN)}}}')
    return '\n'.join(L)


def hoja(k):
    T = TIPOS[k]; sec, ytop = seccion(T); ele = elevacion(T)
    fijo = k == 'fijo'
    piezas = [
        ('Poste', '1', 'Tubo 80×80×6,35 × 197,3 sobre el TS', 'F-24', 'sin cambios'),
        ('Cartela (G10)', '2', 'Triángulo 65 × 65 × 6,35', 'F-24', 'tubo 120×120'),
        ('Cubrejunta', '2', '50 × 150 × 6,35 (60 sobre el TS, 90 sobre el poste)', 'F-24', 'tubo 120×120'),
        ('Asiento', '1', f'{f(T["b"])} × 200 × {f(T["t"])}', 'F-24', 'chapa ½″ láser' if fijo else 'tubo 120×120'),
        ('Chapa vertical', '1', f'80 × 200 × {f(T["t"])}; ' + ('2 Ø22 a ±60' if fijo else 'colisa 22 × 50 centrada'), 'F-24',
         'chapa ½″ láser' if fijo else 'tubo 120×120'),
        ('Calce (nuevo)', '1', '20 × 180 × 6,35', 'F-24', 'tubo 120×120'),
        ('Bulón', '2' if fijo else '1', 'M20 10.9 + tuerca + arandelas' + (', pretensado' if fijo else ', sin pretensar'), '10.9', 'comercial'),
    ] + ([] if fijo else [('Arandela-placa', '1', '80 × 50 × 8 (alto 50: a definir en CAD)', 'F-24', 'chapa 8')])
    sold = [
        ('W1', 'Poste–TS', '6 todo alrededor', 'sin cambios'),
        ('W2/W3', 'Cartela–TS y cartela–poste', '5 doble, 65', 'calidad especial en la punta'),
        ('W4/W5', 'Cubrejunta–TS y –poste', '5', 'sin cambios; calidad especial en el fin'),
        ('W6', 'Asiento–poste', f'{T["wp"]} todo alrededor' + (', esquinas incluidas' if fijo else ''),
         'D-69' + ('; perimetral: S10P' if fijo else '')),
        ('W7', 'Chapa vertical–asiento, exterior', f'{T["wo"]} × 200', ''),
        ('W8', 'Chapa vertical–asiento, interior', f'{T["wi"]} × 200', 'mín. CIRSOC t.J.2.4'),
        ('W9', 'Calce–asiento', '4 × 180, lado exterior', 'constructivo (no calculado)'),
    ]
    tp = lambda rows, n: '\n'.join(' & '.join(r[:n]) + r' \\' for r in rows)
    notas = [r'Acero F-24 (IRAM-IAS U 500-503:2012). Medidas en mm.',
             r'Soldaduras calidad K3, inspección visual 100\,\%; electrodo E70. Todo lo que está en contacto o a $\le$ 2 mm se suelda, salvo las placas abulonadas.',
             (r'Bulones M20 10.9 pretensados; caras de contacto chapa vertical–alma de la UPN sin pintura ni óxido ($\mu$ = 0,30, ISO 5049-1 t.12).' if fijo else
              r'Bulón M20 10.9 sin pretensar, centrado en la colisa (la cinta desliza $\pm$14). Un solo bulón: RISA da el extremo del poste articulado ($M_z$ = 0).'),
             r'El ala de la UPN apoya sobre el calce, no sobre el asiento: libra el filete W8; el calce queda a 1 del pie de W8 (SUPUESTO S-U14). Bulón a 40 sobre el ala de la UPN (con el calce: 46,35 sobre el asiento).',
             r'Calce, posición del bulón y arandela-placa: ESQUEMÁTICOS (no están en el CAD del 9/12). UPN 140 dibujada con alas de espesor constante.']
    usos = ({'fijo': 'Gobierna: fatiga del poste (F12) 0,68 · bulones con rozamiento 0,61 · W6 perimetral 0,60 · asiento y chapa $\\le$ 0,38.',
             'desl': 'Gobierna: fatiga del pie del filete de la chapa vertical (F6b) 0,90 · asiento 0,47 · bulón 0,09.'})[k]
    return rf"""
\begin{{tikzpicture}}[x=0.03333cm,y=0.03333cm]
\node[anchor=north west,font=\bfseries\large] at (-5.2cm,{ytop+70}) {{Unión cinta–puente · {T['nom']}}};
\node[anchor=north west,font=\small] at (-5.2cm,{ytop+52}) {{{T['sub']} · esquema tipo plano, escala 1:3 en A3 · Rev.~4 · A VERIFICAR}};
\begin{{scope}}[xshift=0cm]
{ele}
\node[font=\bfseries] at (0,-125) {{VISTA B (desde afuera)}};
\end{{scope}}
\begin{{scope}}[xshift=12.3cm]
{sec}
\node[font=\bfseries] at (0,-125) {{CORTE A–A (por el eje del poste)}};
\end{{scope}}
\node[anchor=north west,text width=13.6cm,font=\scriptsize] at (19.2cm,{ytop+40}) {{%
\textbf{{Piezas por apoyo}}\par\smallskip
\begin{{tabular}}{{@{{}}p{{2.3cm}}c p{{5.6cm}}p{{0.8cm}}p{{2.2cm}}@{{}}}}\toprule
Pieza & Cant. & Medidas & Mat. & Origen\\\midrule
{tp(piezas, 5)}
\bottomrule\end{{tabular}}\par\bigskip
\textbf{{Soldaduras}} (filete, cateto en mm)\par\smallskip
\begin{{tabular}}{{@{{}}l p{{4.0cm}}p{{3.2cm}}p{{3.6cm}}@{{}}}}\toprule
N.º & Unión & Filete & Nota\\\midrule
{tp(sold, 4)}
\bottomrule\end{{tabular}}\par\bigskip
\textbf{{Notas}}\par\smallskip
\begin{{enumerate}}\setlength\itemsep{{1pt}}
{chr(10).join(r'\item ' + n for n in notas)}
\end{{enumerate}}\par\medskip
\textbf{{Uso (ISO 5049-1, RISA V19\_V2 + rozamiento V19\_Roz):}} {usos}
}};
\end{{tikzpicture}}
"""


TEX = r"""\documentclass{article}
\usepackage[a3paper,landscape,margin=12mm]{geometry}
\usepackage[spanish,es-noshorthands]{babel}
\usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\usepackage{lmodern}
\DeclareUnicodeCharacter{2033}{\ensuremath{''}}\DeclareUnicodeCharacter{00B1}{\ensuremath{\pm}}
\DeclareUnicodeCharacter{2264}{\ensuremath{\le}}\DeclareUnicodeCharacter{00D7}{\ensuremath{\times}}
\usepackage{booktabs,array,enumitem,graphicx,xcolor}
\usepackage{shigley-tikz}
\definecolor{nueva}{HTML}{D85A30}\definecolor{grua}{HTML}{0A6836}
\setlist{leftmargin=*,nosep}
\pagestyle{empty}
% \sold{punto}{codo (con unidades)}{cateto}{1 derecha / -1 izquierda}{1 = todo alrededor}{texto}
\newcommand{\sold}[6]{%
  \coordinate (sk) at ($(#1)+(#2)$);
  \draw[sg/fina,-{Stealth[length=3.5pt,width=2.2pt]}] (sk) -- (#1);
  \draw[sg/fina] (sk) -- ++(#4*30mm,0);
  \draw[sg/fina,fill=white] ($(sk)+(#4*6mm,0)$) -- ++(0,-2.2mm) -- ++(#4*2.2mm,2.2mm) -- cycle;
  \node[font=\scriptsize,inner sep=0.5pt] at ($(sk)+(#4*4mm,-1.4mm)$) {#3};
  \node[font=\scriptsize,inner sep=0.5pt,anchor=south] at ($(sk)+(#4*17mm,0.3mm)$) {#6};
  \ifnum#5=1 \draw[sg/fina] (sk) circle (1.1mm);\fi}
\begin{document}
\noindent\includegraphics[height=11mm]{marca/laurus-logo-sin-bajada.pdf}\hfill{\small Nómade · Scrapper · 10 dic 2026}\par\vspace{2mm}
%%FIJO%%
\newpage
\noindent\includegraphics[height=11mm]{marca/laurus-logo-sin-bajada.pdf}\hfill{\small Nómade · Scrapper · 10 dic 2026}\par\vspace{2mm}
%%DESL%%
\end{document}
"""

out = HERE / 'planos-union-cinta-puente-rev4.tex'
out.write_text(TEX.replace('%%FIJO%%', hoja('fijo')).replace('%%DESL%%', hoja('desl')), encoding='utf-8')
r = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', out.name], cwd=HERE, capture_output=True, text=True,
                   encoding='utf-8', errors='replace')
print('pdflatex', r.returncode, [l for l in r.stdout.splitlines() if l.startswith('!') or 'Overfull' in l][:8])
