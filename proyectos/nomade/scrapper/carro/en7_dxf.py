"""Contorno nuevo de EN7 (con agujeros) a DXF 1:1, en mm; origen en el eje del perno, eje Y sobre la línea del cilindro. Uso: python3 en7_dxf.py <salida.dxf>"""
import sys, json, numpy as np, en7_contorno as c
loc = lambda q: (float((np.array(q) - c.S) @ -c.n), float((np.array(q) - c.S) @ c.e))
P = [loc(q) for q in json.load(open(c.A / 'en7_r50.json'))]
o = ['0', 'SECTION', '2', 'ENTITIES']
for a, b in zip(P, P[1:] + P[:1]): o += ['0', 'LINE', '8', '0', '10', f'{a[0]:.3f}', '20', f'{a[1]:.3f}', '11', f'{b[0]:.3f}', '21', f'{b[1]:.3f}']
for q, r in [((0, 0), 20.5)] + [(loc(b), 11) for b in ((1911.25, 459.3), (1961.25, 545.9), (1997.85, 409.3), (2047.85, 495.9))]: o += ['0', 'CIRCLE', '8', '0', '10', f'{q[0]:.3f}', '20', f'{q[1]:.3f}', '40', str(r)]
open(sys.argv[1], 'w').write('\n'.join(o + ['0', 'ENDSEC', '0', 'EOF']) + '\n')
x, y = zip(*P); print(len(P), 'puntos', round(max(x) - min(x), 1), '×', round(max(y) - min(y), 1))
