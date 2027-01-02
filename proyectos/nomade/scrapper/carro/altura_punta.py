"""Altura de la punta del redler sobre la tosca según el largo del cilindro. Uso: altura_punta.py [carpeta para el esquema]
CAD: carro V8 (pernos, tambor de cola y cangilones; el cangilón es «esquema» también en el STEP del fabricante) y
«10.03 - Scrapper - Completo.STEP» (cabeza del riel macizo y base de los durmientes). Eje de rueda del carro y = 0, riel en -100.
Descenso: RISA V27 Pistón, nudos de la punta, tal como lo reporta (risa-v27/punta.py), dividido por el nu de su combinación."""
import math, sys
PIV, TORRE, REDLER = (750., 800.), (-255., 1440.), (210., 1870.55)          # (z, y) de los pernos
COLA, R_CANG = (3327.0, -2185.8), 425.3                                    # eje del tambor de cola y radio que barre el cangilón
RIEL_A_TOSCA = 1092.2 + 1516.9; TOSCA = -100. - RIEL_A_TOSCA
VIA = 135.9 / 44800 * 1000                                                 # hundimiento de la vía: 135.9 kPa / 44.8 MN/m3 (S-009); con la mitad de k, el doble
CIL0 = 334.                                                                # MP1 80/36: cerrado = 334 + carrera + LY (STEP: 554 con 220)
DESC = {  # posición: S1 (peso y carga, sin nu), I-1f x1.5, II-1b11R- x1.33, III-5a x1.2, VU-III5a (vuelco, con sus factores)
 'Centro': (-36.056, -57.551, -53.702, -79.578, -73.152), 'Derecha': (-24.505, -40.238, -37.914, -64.953, -61.093),
 'Izquierda': (-18.568, -31.429, -29.710, -57.493, -55.024)}
TOL = 2 * 2.22 + 5 + 3 + VIA                                               # largo del cilindro ±2, piso 5 y rieles 3 (provisorias, nov.), y vía con k/2

def gira(p, a):
    c, s = math.cos(a), math.sin(a); z, y = p[0] - PIV[0], p[1] - PIV[1]
    return PIV[0] + c * z - s * y, PIV[1] + s * z + c * y
def luz(L):
    lo, hi = -.15, .15
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if math.dist(gira(REDLER, m), TORRE) > L else (lo, m)
    return gira(COLA, lo)[1] - R_CANG - TOSCA
def cuadro(L):
    r = {}
    for p, (s1, i, ii, iii, vu) in DESC.items():
        h = luz(L) - VIA; r[p] = dict(sin_carga=luz(L), S1=h + s1, servicio=h + min(i / 1.5, ii / 1.33), choque=h + iii / 1.2, vuelco=h + vu)
    return r

if __name__ == '__main__':
    assert abs(luz(math.dist(TORRE, REDLER)) - (COLA[1] - R_CANG - TOSCA)) < .01
    print(f'tosca y={TOSCA:.1f}  vía {VIA:.1f}  tolerancias {TOL:.1f}')
    for L in (539, 544, 584, 606.7, 633.7, 639, 642, 644, 660.7, 684, 774):
        q = cuadro(L); print(L, *(f"{p}: " + ' '.join(f'{k} {v:.0f}' for k, v in d.items()) for p, d in list(q.items())[::2]), sep=' | ')
