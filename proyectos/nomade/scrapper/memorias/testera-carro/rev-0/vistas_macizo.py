"""Vistas del cabezal con eje macizo o con eje hueco KL2. Uso: python3 -B vistas_macizo.py <brep> <salida> kl2 <mac|kl2>"""
import sys; from pathlib import Path
R0 = Path(__file__).parent; src = (R0 / 'vistas.py').read_text(); g = {'__file__': str(R0 / 'vistas.py'), '__name__': 'v'}
exec(compile(src[:src.index("prop = {k")], 'v', 'exec'), g)
if sys.argv[4] == 'mac': import cabezal_macizo as k
else: import cabezal_opciones as k
import cadquery as cq, pickle
o = sys.argv[4]; s = dict(k.sh); f = g['foto']
f(s, o + '.png', (900, 600, 1500), (1000, 0, 930), 480); f(s, o + '_abajo.png', (-900, -500, 1300), (980, -40, 930), 340)
# sección verdadera por el eje de la rueda (plano x = 1250)
pl = cq.Face.makePlane(900, 900, (1250, 0, 860), (1, 0, 0)); C = {}
for n, v in s.items():
    for q in v:
        try:
            for w in pl.intersect(q).Faces():
                C.setdefault(n, []).append([[(t.z, t.y) for t in c.positions([j / 1500 for j in range(1501)])] for c in [w.outerWire()] + w.innerWires()])
        except Exception as ex: print(n, ex)
pickle.dump(C, open(Path(sys.argv[2]) / (o + '_corte.pkl'), 'wb')); print(sorted(C))
