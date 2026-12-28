"""Malla liviana del motorreductor Lentax, en su posición real del STEP V8 (extremo x+). Uso: python3 motor.py <brep> <salida.js>"""
import sys, glob, json, base64, numpy as np, cadquery as cq
V, F, n = [], [], 0
for g in glob.glob(sys.argv[1] + '/*LENTAX*.brep'):
    s = cq.Shape.importBrep(g)
    if s.BoundingBox().xmin < 0: continue
    p, t = s.tessellate(1.5, .5)
    V.append(np.array([(a.x - 1250, a.y, a.z - 750) for a in p])); F.append(np.array(t) + n); n += len(p)
v = np.round(np.vstack(V) * 10).astype('<i2'); f = np.vstack(F)
v, inv = np.unique(v, axis=0, return_inverse=True); f = inv.reshape(-1)[f]
f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])].astype('<u4')
b = lambda a: base64.b64encode(a.tobytes()).decode()
open(sys.argv[2], 'w').write('window.LENTAX=' + json.dumps(dict(v=b(v), f=b(f), k=10))); print(len(v), len(f), v.min(0) / 10, v.max(0) / 10)
