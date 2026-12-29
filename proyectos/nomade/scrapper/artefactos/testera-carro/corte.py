"""Corte exacto por el eje de la rueda (x = 1250), tomado del 3D. Uso: python3 corte.py <carpeta brep V8> <kl2.brep>. Escribe corte.json."""
import sys, json
from pathlib import Path
import cadquery as cq
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / 'memorias/testera-carro/rev-1'))
import testera as t
G = {**t.testera(True, sys.argv[1]), **t.riel()}; G['KL2'] = t.kl2(sys.argv[2])[0]; O = {}
P = cq.Face.makePlane(1200, 1200, cq.Vector(t.X0, 0, t.Z0 + 100), cq.Vector(1, 0, 0))
for k, z in (('Rodamiento interior', t.Z_SEE), ('Rodamiento exterior', t.Z_RE)): G[k] = t.rodam_skf(z).val()
for k, s in G.items():
    if k.endswith('·2'): continue
    b = s.BoundingBox()
    if b.xmin > t.X0 or b.xmax < t.X0: continue
    try: I = P.intersect(s)
    except Exception as e: print(k, e); continue
    L = []
    for f in I.Faces():
        for w in [f.outerWire()] + f.innerWires():
            Q = []
            for e in w.Edges():
                n = 1 if e.geomType() == 'LINE' else 14; Q.append([e.positionAt(i / n) for i in range(n + 1)])
            p = Q.pop(0)
            while Q:                                     # encadena por la punta más cercana
                i, r = min(((i, r) for i in range(len(Q)) for r in (0, -1)), key=lambda c: (Q[c[0]][c[1]] - p[-1]).Length); q = Q.pop(i); p += q if r == 0 else q[::-1]
            L.append([[round(a.z - t.Z0, 1), round(a.y, 1)] for a in p])
    if L: O[k] = L
(H / 'corte.json').write_text(json.dumps(O)); print(len(O), {k: len(v) for k, v in O.items()})
