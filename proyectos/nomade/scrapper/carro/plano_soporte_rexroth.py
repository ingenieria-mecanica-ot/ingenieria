"""Plano de las placas del cilindro Rexroth: vista de EN7 en el eje de la fuerza, corte del agarre superior y corte del inferior. Medidas de soporte_rexroth.py. Uso: python3 plano_soporte_rexroth.py <salida>"""
import sys, json, math, numpy as np
import en7_contorno as c
from tikz_plano import P as Plano
loc = lambda q: (float((np.array(q) - c.S) @ -c.n), float((np.array(q) - c.S) @ c.e))
p = Plano('soporte_cilindro_rexroth', 27)
P = [loc(q) for q in json.load(open(c.A / 'en7_r47.json'))]; H = [loc(q) for q in json.load(open(c.A / 'en7.json'))]
B = [loc(q) for q in ((1911.25, 459.3), (1961.25, 545.9), (1997.85, 409.3), (2047.85, 495.9))]
# A) vista por el lado de afuera
p.pieza(P, 'nueva'); p.polilinea(H + H[:1], 'sg/oculta')
eje_ = (np.array([.5, .8660254]) @ -c.n, np.array([.5, .8660254]) @ c.e); nor = (eje_[1], -eje_[0]); L = lambda t, u: (t * nor[0] + u * eje_[0], t * nor[1] + u * eje_[1])
RI = [L(40 * math.cos(a), 40 * math.sin(a)) for a in np.linspace(-math.pi, 0, 40)] + [L(40, 174), L(-40, 174)]; p.polilinea(RI + RI[:1], 'sg/oculta')
for u in (84, 144): p.circ(L(0, u), 11)
p.circ((0, 0), 20.5); p.eje((-70, 0), (70, 0)); p.eje((0, -70), (0, 400))
for b in B: p.circ(b, 11)
p.rotulo('lóbulo R47, agujero Ø41', (38, -33), 1.2, -.6); p.rotulo('rama interior,\\\\del lado de adentro', L(-40, 130), -3.6, .5); p.rotulo('2 M20 nuevos', L(0, 84), 2.6, .3)
p.rotulo('contorno de hoy (trazos)', (-28, -22), -1.7, -.9); p.rotulo('4 M20: no cambian', B[3], 1.6, .5)
p.texto((-60, 455), r'\textbf{A. EN7 vista de afuera}'); p.texto((-60, 430), 'eje vertical = línea de la fuerza', italic=True)
# B) corte superior por la línea de la fuerza: x desde el eje del ojo
o = 330; X = lambda x: o + x
p.pieza([(X(15.875), -47), (X(31.755), -47), (X(31.755), 330), (X(15.875), 330)], 'corte'); p.pieza([(X(-31.755), -40), (X(-15.875), -40), (X(-15.875), 174), (X(-31.755), 174)], 'corte')
p.pieza([(X(-15.875), 54), (X(15.875), 54), (X(15.875), 174), (X(-15.875), 174)], 'corte inv'); p.rect(X(0), 178, 15.875, 152, 'ajena')
for u in (84, 144): p.rect(X(-31.755), u - 10, 63.51, 20, 'nueva'); p.rect(X(-44.3), u - 16, 12.5, 32, 'nueva'); p.rect(X(31.755), u - 16, 22, 32, 'nueva'); p.eje((X(-52), u), (X(60), u))
p.rect(X(-14), -50, 28, 100, 'ajena'); p.rect(X(-39), -20, 78, 40, 'ajena'); p.rect(X(-34), -23.5, 1.75, 47, 'ajena'); p.rect(X(32.25), -23.5, 1.75, 47, 'ajena')  # anillos DIN 471 esquemáticos
p.eje((X(0), -75), (X(0), 200)); p.eje((X(-60), 0), (X(66), 0))
p.cotah((X(-15.875), 174), (X(15.875), 174), 205, '31.75'); p.cotav((X(-31.755), 174), (X(-31.755), 0), X(-85), '174'); p.cotav((X(-31.755), 54), (X(-31.755), 0), X(-62), '54'); p.cotah((X(-14), -50), (X(14), -50), -72, '28')
p.rotulo("EN7, 15.88 (5/8'') F-36", (X(31), 260), 1.0, .5); p.rotulo("rama interior, 15.88 (5/8'') F-36", (X(-24), 168), -.9, 1.6)
p.rotulo('suplemento de una pieza,\\\\80 × 120 × 31.75', (X(8), 114), 2.2, .0); p.rotulo('placa del anclaje del redler', (X(4), 300), -1.2, .6)
p.rotulo('perno Ø40 suelto,\\\\dos Seeger', (X(36), 8), 1.1, .5); p.rotulo('ojo con rótula del cilindro', (X(6), -42), 1.6, -.9)
p.texto((X(0), 455), r'\textbf{B. Agarre superior}'); p.texto((X(0), 430), 'corte por el eje de la rama', italic=True)
# C) corte inferior: x desde el medio de EN11
o = 690
for s in (-1, 1): p.rect(X(20) if s > 0 else X(-40), 180, 20, 73, 'ajena'); p.rect(X(7.94) if s > 0 else X(-17.47), 182, 9.53, 64, 'corte')
p.rect(X(-57.5), 253, 115, 90, 'ajena'); p.rect(X(-7.94), 60, 15.88, 190, 'ajena'); p.rect(X(-40), 200, 80, 28, 'ajena')
p.eje((X(0), 45), (X(0), 365)); p.eje((X(-60), 214), (X(60), 214)); p.cotah((X(-20), 180), (X(20), 180), 150, '40')
p.rotulo('EN11, 15.88: agujero de 26 a 29', (X(4), 90), 1.2, -.6); p.rotulo('disco EN13, uno por cara', (X(12.7), 186), 1.6, -.5)
p.rotulo('perno Ø28', (X(36), 214), 1.2, .5); p.rotulo('horquilla del cilindro', (X(-38), 186), -.6, -1.4)
p.texto((X(0), 455), r'\textbf{C. Agarre inferior}'); p.texto((X(0), 430), 'corte por la línea de la fuerza', italic=True)
print(p.compilar(sys.argv[1]))
