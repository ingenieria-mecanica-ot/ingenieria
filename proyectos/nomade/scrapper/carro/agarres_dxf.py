"""Contornos de los agarres del redler (D-CR61) a DXF 1:1 en mm, con agujeros. Origen en el eje del perno Ø40 e Y a lo largo de la rama interior. Uso: python3 agarres_dxf.py <carpeta>"""
import sys, pathlib, json, numpy as np
from shapely.geometry import Point, Polygon, box
OUT = pathlib.Path(sys.argv[1]); import horquilla_inferior as H, en7_contorno as c
T = np.array([.5, .8660254]); U = np.array([.8660254, -.5]); S = np.array(c.S, float)
rb = lambda t0, u0, t1, u1, r: box(t0, u0, t1, u1).buffer(-r).buffer(r, 32)
sup = lambda q: (float((np.array(q) - S) @ U), float((np.array(q) - S) @ T))     # superior: la rama corre a lo largo de T
E7 = Polygon([sup(q) for q in json.load(open(c.A / 'en7_r47.json'))]); red = [sup(q) for q in ((1911.25, 459.3), (1961.25, 545.9), (1997.85, 409.3), (2047.85, 495.9))]; B7 = [(0, 84), (0, 144)]
R7 = Point(0, 0).buffer(40, 64).union(box(-40, 0, 40, 174)); R7 = R7.buffer(-15).buffer(15, 32)
BI = [tuple(q) for q in H.B]
PZ = {'inferior-placa-del-redler-EN2': (Polygon(H.EN2C), [(0, 0, 20.5)] + [(*q, 11) for q in H.Q.H]),
      'inferior-rama-interior': (H.RAMA, [(0, 0, 20.5)] + [(*q, 11) for q in BI]),
      'inferior-suplemento': (rb(*H.SUP, 15), [(*q, 11) for q in BI]),
      'superior-placa-del-redler-EN7': (E7, [(0, 0, 20.5)] + [(*q, 11) for q in red + B7]),
      'superior-rama-interior': (R7, [(0, 0, 20.5)] + [(*q, 11) for q in B7]),
      'superior-suplemento': (rb(-40, 54, 40, 174, 15), [(*q, 11) for q in B7])}
for n, (g, h) in PZ.items():
    q = [(float(a), float(b)) for a, b in g.simplify(.01).exterior.coords]; o = ['0', 'SECTION', '2', 'ENTITIES']
    for a, b in zip(q, q[1:]): o += ['0', 'LINE', '8', '0', '10', f'{a[0]:.3f}', '20', f'{a[1]:.3f}', '11', f'{b[0]:.3f}', '21', f'{b[1]:.3f}']
    for x, y, r in h: o += ['0', 'CIRCLE', '8', '0', '10', f'{x:.3f}', '20', f'{y:.3f}', '40', str(r)]
    (OUT / f'{n}.dxf').write_text('\n'.join(o + ['0', 'ENDSEC', '0', 'EOF']) + '\n'); x0, y0, x1, y1 = g.bounds
    bo = [round(g.exterior.distance(Point(x, y)), 1) for x, y, r in h]; assert all(b > r + 7 for b, (_, _, r) in zip(bo, h)), (n, bo)
    print(f'{n}: {x1 - x0:.1f} × {y1 - y0:.1f}, {len(q) - 1} tramos, distancia de cada centro al borde {bo}')
