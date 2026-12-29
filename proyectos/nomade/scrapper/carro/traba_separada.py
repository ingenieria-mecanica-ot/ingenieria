"""Traba mecánica del vínculo superior separada de los pernos del cilindro (propuesta, 29 dic 2026): esquema HOY / PROPUESTA y cuentas previas.
Fuerza: 60.659 kN ×ν, M131 en III-5a, RISA V27, con la traba en la línea de los pernos. La posición nueva cambia el brazo respecto del pivote: hay que correr RISA antes de darla por buena.
Uso: python3 traba_separada.py <carpeta de salida>"""
import math, sys
from tikz_plano import P
F = 60.659; C = 95.                                          # kN; separación entre la traba y el eje del cilindro [mm]
# HOY: planchuelas por fuera del cuerpo de 115 del cilindro, en los pernos de 28 (F-36, Fy 355). AISC 360-22 F11: Mp del redondo macizo
brazo = 57.5 + 6.35 - 6.35; u_perno = F / 2 * brazo / (.9 * 355 * 28 ** 3 / 6 / 1e3)
# PROPUESTA: un M20 10.9 por punta, dos planos, agujero ovalado largo. AISC 360-22 J3-4: φ 0.70, μ 0.30, Du 1.13, Tb 179 kN
u_desl = F / (.70 * .30 * 1.13 * 179 * 2)
rec = 660.7 - 606.4; oval = 2 * (50 - 22)                     # recorrido pedido y el que dan dos ovalados 22×50 (tabla J3.3M)
print(f'perno 28 con las planchuelas al costado: {u_perno:.2f}; deslizamiento M20: {u_desl:.2f}; recorrido {rec:.1f} de {oval}')
assert u_perno > 1 and u_desl < .8 and oval > rec
N = 'sg/visible, fill=orange!55'
p = P('traba_separada', 13)
tit = lambda x, y, t: p.o.append(f'\\node[font=\\bfseries,align=center] at ({x},{y}) {{{t}}};')
def cilindro(L):
    p.rect(34, -57.5, 406, 115, 'ajena'); p.rect(440, -18, L - 490, 36, 'ajena'); p.rect(-34, -34, 68, 68, 'ajena'); p.circ((L, 0), 50, 'sg/visible', 'black!6')
    p.eje((-90, 0), (L + 110, 0)); p.circ((0, 0), 14); p.circ((L, 0), 20)
L = 633.7
tit(L / 2, 260, 'PROPUESTA, de costado (naranja: nuevo)')
p.pieza([(-95, -45), (35, -45), (35, 45), (45, C + 45), (-45, C + 45), (-95, 40)], 'nueva'); p.pieza([(L - 35, -45), (L + 110, -45), (L + 110, 45), (L + 45, C + 45), (L - 45, C + 45), (L - 35, 45)], 'nueva')
cilindro(L); p.rect(-46, C - 31.75, L + 92, 63.5, N)
for x in (0, L): p.pieza([(x - 25, C - 11), (x + 25, C - 11), (x + 25, C + 11), (x - 25, C + 11)], 'sg/visible, fill=white, rounded corners=3pt'); p.circ((x, C), 10, 'sg/visible', 'black!30')
p.cotav((0, 0), (0, C), -150, '95', 'left'); p.cotah((0, -60), (L, -60), -125, '606 a 661', 'below')
p.rotulo('M20 en agujero ovalado 22×50', (0, C + 8), 0.9, 1.0); p.rotulo('traba: dos planchuelas 2½″×½″', (L / 2 + 80, C + 20), 0.8, 0.9)
p.rotulo('EN11, en la torre', (-70, -35), -0.6, -1.1); p.rotulo('EN7, en el redler', (L + 80, -35), 0.4, -1.1); p.rotulo('cilindro, se retira', (240, -45), 0.5, -0.45)
def corte(ox, prop):
    tit(ox, 260, 'PROPUESTA, corte' if prop else 'HOY, corte')
    p.rect(ox - 57.5, -57.5, 115, 115, 'ajena'); p.texto((ox, -40), '115'); 
    for s in (-1, 1):
        if prop: p.rect(ox + (6.35 if s > 0 else -19.05), C - 31.75, 12.7, 63.5, 'chapa corte, fill=orange!30, preaction={fill=orange!30}')
        else: p.rect(ox + (57.5 if s > 0 else -70.2), -31.75, 12.7, 63.5, 'corte')
    if prop: p.rect(ox - 6.35, 60, 12.7, C - 15, 'corte inv'); p.rect(ox - 32, C - 10, 64, 20, 'sg/visible, fill=black!25'); p.rotulo('M20 a fricción, uso ' + f'{u_desl:.2f}', (ox + 32, C), 0.6, 0.9)
    else: p.rect(ox - 78, -14, 156, 28, 'sg/visible, fill=black!25'); p.rotulo(f'perno Ø28 a flexión, uso {u_perno:.2f}', (ox + 74, 8), 0.4, 1.0); p.rotulo('traba al costado', (ox + 64, -25), 0.4, -1.0)
corte(1170, False); corte(1740, True)
p.compilar(sys.argv[1])
