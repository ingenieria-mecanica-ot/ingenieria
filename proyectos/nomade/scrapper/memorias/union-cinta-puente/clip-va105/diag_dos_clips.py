"""Luz entre las diagonales del bastidor de la cinta (STEP de módulos, orden 2-2-6 girado-2-3-2-3) y la tuerca M16 de cada clip en ±119 (M647 y M646)."""
import json
from pathlib import Path
R = json.load(open(Path(__file__).parent/'../rev-6/modulos/diagR01.json'))
BASE = {'6': (10, 6000), '3': (6010, 3000), '2': (12010, 2000)}
def rangos(x0, L): return [(c[0]-x0, c[1]-x0) for r in R for c in r[7:] if c and x0-5 <= c[0] and c[1] <= x0+L+5]
x, segs = -9086, []
for m, f in zip('2262323', (0, 0, 1, 0, 0, 0, 0)):
    L = BASE[m][1]; segs += [(x+L-b, x+L-a) if f else (x+a, x+b) for a, b in rangos(*BASE[m])]; x += L
for za in (-119, 119):
    for d in (0, -52, 52):
        z = za+d; print(z, 'luz al eje', min(0 if a <= z <= b else min(abs(z-a), abs(z-b)) for a, b in segs), 'mm')
z = 4219; print('control', z, min(0 if a <= z <= b else min(abs(z-a), abs(z-b)) for a, b in segs))
