"""Plano de las placas del cilindro Rexroth: vista de EN7 en el eje de la fuerza, corte del agarre superior y corte del inferior. Medidas de soporte_rexroth.py. Uso: python3 plano_soporte_rexroth.py <salida>"""
import sys, json, math, numpy as np
import en7_contorno as c
from tikz_plano import P as Plano
loc = lambda q: (float((np.array(q) - c.S) @ -c.n), float((np.array(q) - c.S) @ c.e))
p = Plano('soporte_cilindro_rexroth', 24)
P = [loc(q) for q in json.load(open(c.A / 'en7_r47.json'))]; H = [loc(q) for q in json.load(open(c.A / 'en7.json'))]
B = [loc(q) for q in ((1911.25, 459.3), (1961.25, 545.9), (1997.85, 409.3), (2047.85, 495.9))]
# A) vista por el lado de afuera
p.pieza(P, 'nueva'); p.polilinea(H + H[:1], 'sg/oculta')
p.polilinea([(-60, 70), (30, 70), (30, 110), (-60, 110), (-60, 70)], 'sg/oculta')
p.circ((0, 0), 20.5); p.eje((-70, 0), (70, 0)); p.eje((0, -70), (0, 400))
for b in B: p.circ(b, 11)
p.cota((-60, 110), (30, 110), .35, '90'); p.cotav((30, 70), (30, 0), 75, '70'); p.cotav((30, 110), (30, 70), 75, '40')
p.rotulo('lóbulo R47, agujero Ø41', (38, -33), 1.2, -.6); p.rotulo('separador, del lado de adentro', (-50, 92), -1.6, .9)
p.rotulo('contorno de hoy (trazos)', (-28, -22), -1.7, -.9); p.rotulo('4 M20: no cambian', B[3], 1.6, .5)
p.texto((-60, 455), r'\textbf{A. EN7 vista de afuera}'); p.texto((-60, 430), 'eje vertical = línea de la fuerza', italic=True)
# B) corte superior por la línea de la fuerza: x desde el eje del ojo
o = 330; X = lambda x: o + x
p.pieza([(X(15.875), -47), (X(38.105), -47), (X(38.105), 330), (X(15.875), 330)], 'corte'); p.pieza([(X(-31.755), -47), (X(-15.875), -47), (X(-15.875), 110), (X(-31.755), 110)], 'corte')
p.pieza([(X(-15.875), 70), (X(15.875), 70), (X(15.875), 110), (X(-15.875), 110)], 'corte inv'); p.rect(X(0), 172, 15.875, 158, 'ajena')
p.rect(X(-14), -50, 28, 100, 'ajena'); p.rect(X(-38.825), -20, 84, 40, 'ajena'); p.rect(X(-34.075), -23.5, 1.75, 47, 'ajena'); p.rect(X(38.675), -23.5, 1.75, 47, 'ajena')  # anillos DIN 471 esquemáticos
p.eje((X(0), -75), (X(0), 135)); p.eje((X(-60), 0), (X(66), 0))
p.cotah((X(-15.875), 110), (X(15.875), 110), 128, '31.75'); p.cotah((X(-14), -50), (X(14), -50), -72, '28')
p.rotulo(r'EN7, 22.23 (\sfrac{7}{8}'.replace(r'\sfrac{7}{8}', '7/8') + "'')", (X(38), 230), 1.0, .5); p.rotulo("rama interior, 15.88 (5/8'')", (X(-24), 60), -1.3, 1.5)
p.rotulo("separador 90 × 40 × 31.75", (X(-4), 100), -1.5, 2.2); p.rotulo('placa del anclaje del redler', (X(4), 300), -1.2, .6)
p.rotulo('perno Ø40', (X(34), 8), 1.3, .5); p.rotulo('ojo con rótula del cilindro', (X(6), -42), 1.6, -.9)
p.sold((X(15.875), 110), .9, 1.0, 'b', 'z6', cola='las dos caras')
p.texto((X(0), 455), r'\textbf{B. Agarre superior}'); p.texto((X(0), 430), 'corte por la línea de la fuerza', italic=True)
# C) corte inferior: x desde el medio de EN11
o = 590
for s in (-1, 1): p.rect(X(20) if s > 0 else X(-40), 180, 20, 73, 'ajena'); p.rect(X(7.94) if s > 0 else X(-17.47), 182, 9.53, 64, 'corte')
p.rect(X(-57.5), 253, 115, 90, 'ajena'); p.rect(X(-7.94), 60, 15.88, 190, 'ajena'); p.rect(X(-40), 200, 80, 28, 'ajena')
p.eje((X(0), 45), (X(0), 365)); p.eje((X(-60), 214), (X(60), 214)); p.cotah((X(-20), 180), (X(20), 180), 150, '40')
p.rotulo('EN11, 15.88: agujero de 26 a 29', (X(4), 90), 1.2, -.6); p.rotulo('disco EN13, uno por cara', (X(12.7), 186), 1.6, -.5)
p.rotulo('perno Ø28', (X(36), 214), 1.2, .5); p.rotulo('horquilla del cilindro', (X(-38), 186), -.6, -1.4)
p.texto((X(0), 455), r'\textbf{C. Agarre inferior}'); p.texto((X(0), 430), 'corte por la línea de la fuerza', italic=True)
print(p.compilar(sys.argv[1]))
