"""Esquema HOY / PROPUESTA del travesaño entre los pivotes inferiores y del pivote con placas finas.
Posiciones medidas en el STEP «10.04 - Carro Redler - Pistones V8 2» (x a lo ancho del carro, y vertical).
Uso: python3 esquema_travesano.py <carpeta de salida>"""
import math, sys
from tikz_plano import P
CN = 'chapa corte, fill=orange!30, preaction={fill=orange!30}'
NUEVA = 'sg/visible, fill=orange!55'
ROJO = 'draw=red!75!black, text=red!75!black'

def flecha(p, a, b, t='', anchor='south'):
    p.o.append(f'\\draw[line width=1.6pt,{ROJO},-{{Stealth[length=7pt,width=6pt]}}] ({a[0]:.1f},{a[1]:.1f}) -- ({b[0]:.1f},{b[1]:.1f});')
    if t: p.o.append(f'\\node[font=\\footnotesize\\bfseries,text=red!75!black,anchor={anchor},align=center,fill=white,inner sep=1.5pt] at ({(a[0]+b[0])/2:.1f},{(a[1]+b[1])/2:.1f}) {{{t}}};')

def titulo(p, x, y, t): p.o.append(f'\\node[font=\\large\\bfseries,align=center] at ({x},{y}) {{{t}}};')

def portico(p, ox, prop):
    Tx = lambda pts: [(ox + x, y) for x, y in pts]
    p.pieza(Tx([(-1330, -60), (1330, -60), (1330, 100), (-1330, 100)]), 'ajena')
    p.texto((ox, 20), 'testera (ruedas en las dos puntas)')
    for s in (-1, 1):
        ux, uy = 637.5 / 920.5, -664 / 920.5; nx, ny = -uy * 40, ux * 40
        q = [(612.5 + ux * d, 700 + uy * d) for d in (112, 833)]
        p.pieza(Tx([(s * (q[0][0] + nx), q[0][1] + ny), (s * (q[1][0] + nx), q[1][1] + ny), (s * (q[1][0] - nx), q[1][1] - ny), (s * (q[0][0] - nx), q[0][1] - ny)]), 'nueva')
        p.rect(ox + s * 612.5 - 40, 100, 80, 559, 'nueva'); p.rect(ox + s * 612.5 - 40, 660, 80, 80, 'nueva')
        p.rect(ox + s * 612.5 - 8, 740, 16, 141, 'nueva')
    # redler: cuerpo entre los dos anclajes, que baja hasta la altura del pivote por las placas EN2
    p.rect(ox - 509.5, 864, 1019, 322, 'ajena'); p.texto((ox, 1080), 'redler')
    for s in (-1, 1): p.rect(ox + (509.5 if s > 0 else -625.4), 890.6, 115.9, 295, 'ajena'); p.rect(ox + (625.4 if s > 0 else -641.3), 750, 15.9, 410, 'nueva')
    for s in (-1, 1): p.eje((ox + s * 540, 800), (ox + s * 700, 800))
    if prop:
        p.rect(ox - 563, 675, 1126, 50, NUEVA)
        for s in (-1, 1): p.rect(ox + s * 567.7 - 4.76, 670, 9.53, 60, NUEVA)
        for s in (-1, 1): flecha(p, (ox + s * 560, 700), (ox + s * 330, 700))
        p.o.append(f'\\node[font=\\footnotesize\\bfseries,text=red!75!black,fill=white,inner sep=1.5pt] at ({ox},700) {{hasta 52 kN}};')
        p.rotulo('travesaño nuevo\\\\tubo 50×50×4.75', (ox - 280, 675), 0.35, -1.25)
        p.cotah((ox - 563, 675), (ox + 563, 675), 600, '1126', 'below')
    else:
        for s in (-1, 1): flecha(p, (ox + s * 600, 930), (ox + s * 330, 930))
        p.o.append(f'\\node[font=\\footnotesize\\bfseries,text=red!75!black,fill=white,inner sep=1.5pt] at ({ox},930) {{hasta 51 kN}};')
        p.rotulo('no hay ningún tubo\\\\entre los dos pivotes', (ox - 150, 700), 0.2, -1.0)
    for s in (-1, 1): flecha(p, (ox + s * 1190, 190), (ox + s * 960, 430))
    p.rotulo('diagonal 80×80', (ox + 900, 455), 0.7, 0.9); p.rotulo('larguero 80×80', (ox - 640, 720), -1.2, 0.5); p.rotulo('pivote', (ox + 660, 800), 1.2, 0.5)

def pivote(p, ox, prop):
    R = lambda x, y, w, h, e: p.rect(ox + x, y, w, h, e)
    # larguero 80x80x6.35 en corte y columna de abajo
    R(572.5, 660, 80, 80, 'chapa corte'); R(578.85, 666.35, 67.3, 67.3, 'nueva'); p.o.append(f'\\fill[white] ({ox+578.85},666.35) rectangle ({ox+646.15},733.65);')
    for x in (572.5, 646.15): R(x, 605, 6.35, 54, 'chapa corte')
    if not prop:
        R(604.6, 605, 15.88, 275.9, 'chapa corte inv'); R(625.4, 750.2, 15.88, 230, 'chapa corte'); R(581, 750.1, 19, 135.2, 'chapa corte'); R(600, 869.7, 25.4, 15.6, 'chapa corte inv')
        R(560.9, 780, 110, 40, 'nueva'); R(641.3, 800, 60, 160, 'nueva'); R(609.5, 895, 15.9, 85, 'ajena')
        p.rotulo('EN3 (19)', (ox + 588, 860), -1.7, 0.7); p.rotulo('taco EN4', (ox + 612, 880), -1.9, 1.5); p.rotulo('nervios EN14', (ox + 690, 930), 0.7, 0.8)
        p.rotulo('EN2 15.88\\\\uso 5.4', (ox + 640, 765), 1.6, -0.5); p.rotulo('perno Ø40', (ox + 665, 800), 1.3, 0.2)
        p.rotulo('EN1 15.88', (ox + 612, 757), -2.3, -0.4)
    else:
        R(607.7, 605, 12.7, 275.9, CN); R(625.4, 750.2, 15.88, 230, CN); R(587.3, 750.2, 15.88, 230, CN)
        R(580.3, 780, 68, 40, NUEVA)
        for x in (584.55, 641.8): R(x, 777, 1.75, 46, NUEVA)
        for y in (770, 820): R(622.2, y, 3.2, 10, NUEVA)
        R(500, 675, 63, 50, CN); p.o.append(f'\\fill[white] ({ox+499},679.75) rectangle ({ox+563},720.25);'); R(563, 670, 9.5, 60, CN)
        for y in (675, 725): p.linea((ox + 500, y), (ox + 563, y))
        p.linea((ox + 500, 679.75), (ox + 563, 679.75)); p.linea((ox + 500, 720.25), (ox + 563, 720.25))
        p.rotulo('EN2 15.88 F-36,\\\\uso 0.64', (ox + 641, 940), 1.0, 0.5); p.rotulo('EN1 12.7 F-24\\\\uso 0.81', (ox + 616, 757), 2.0, -0.5)
        p.rotulo('perno Ø40 suelto,\\\\con un anillo Seeger en cada punta', (ox + 646, 800), 1.4, 0.2)
        p.rotulo('rama interior\\\\15.88 F-36', (ox + 595, 940), -1.3, 0.5); p.rotulo('arandela Ø60×3.2', (ox + 623.8, 829), 2.0, 0.5); p.rotulo('travesaño 50×50×4.75', (ox + 520, 675), -0.3, -1.3); p.rotulo('placa 75×60×9.53', (ox + 566, 728), -1.4, 0.9)
    p.rotulo('larguero 80×80×6.35', (ox + 650, 675), 1.6, -0.7); None if prop else p.rotulo('placa del redler', (ox + 617, 970), -1.3, 0.6)

a = P('travesano_portico', 4.6)
for ox, pr in ((0, False), (3050, True)):
    titulo(a, ox, 1330, 'PROPUESTA: un travesaño hace de puntal' if pr else 'HOY: el redler hace de puntal'); portico(a, ox, pr)
b = P('travesano_pivote', 32)
for ox, pr in ((0, False), (400, True)):
    titulo(b, ox + 612, 1010, 'PROPUESTA (naranja: piezas nuevas)' if pr else 'HOY'); pivote(b, ox, pr)
for f in (a, b): f.compilar(sys.argv[1])
# Lámina única: pórtico arriba, pivote abajo.
from PIL import Image
im = [Image.open(f'{sys.argv[1]}/{n}.png').convert('RGB') for n in ('travesano_portico', 'travesano_pivote')]
o = Image.new('RGB', (max(i.width for i in im), im[0].height + 40 + im[1].height), 'white')
o.paste(im[0], ((o.width - im[0].width) // 2, 0)); o.paste(im[1], ((o.width - im[1].width) // 2, im[0].height + 40))
o.save(f'{sys.argv[1]}/todo.png')
