"""Modelo 3D conceptual del cabezal propuesto (extremo x+ de la testera motriz, lado z = +750) y control de interferencias.
Ejes del STEP V8 del carro: x a lo largo del riel, y vertical (0 = eje de la rueda = 2300 de RISA), z transversal.
Uso: python3 cabezal_3d.py <carpeta con los .brep de la testera V8> <carpeta de salida>"""
import sys, glob, itertools
from pathlib import Path
import cadquery as cq
BREP, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
X0, Z0 = 1250., 750.
def caja(x, y, z): return cq.Workplane('XY').box(x[1]-x[0], y[1]-y[0], z[1]-z[0], centered=False).translate((x[0], y[0], z[0]))
def cil(d, z, x=X0, y=0.): return cq.Workplane('XY').circle(d/2).extrude(z[1]-z[0]).translate((x, y, z[0]))
def agu(ws, r, z, n=6, d=13.5, a0=30):
    from math import cos, sin, radians
    for i in range(n): ws = ws.cut(cil(d, z, X0 + r*cos(radians(a0+i*360/n)), r*sin(radians(a0+i*360/n))))
    return ws
def col(k): return [cq.Shape.importBrep(f) for f in sorted(glob.glob(str(BREP / f'*{k}*.brep')))]
def der(k):
    return [s for s in col(k) if s.BoundingBox().xmax > 1000 and s.BoundingBox().xmin > 0]
R = {}
# rueda y eje
r = cil(200, (717.5, 782.5)).union(cil(228, (697.5, 717.5))).union(cil(228, (782.5, 802.5)))
for z in ((697.5, 722.5), (777.5, 802.5)): r = r.cut(cil(170, z).cut(cil(125, z)))       # rebajes de torno
R['Rueda'] = r.cut(cil(75, (690, 810)))
R['Eje'] = cil(65, (655.5, 686.5)).union(cil(75, (686.5, 813.5))).union(cil(65, (813.5, 858))).union(cil(50, (858, 1100)))
# paredes del cabezal: una sola chapa por lado, mas altas que hoy (hasta y -105)
def lateral(z): return agu(caja((1072.4, 1427.6), (-105, 138), z).cut(cil(150, z)), 88, z, d=10.2)
R['Lateral interior'] = lateral((670.6, 683.3)); R['Lateral exterior'] = lateral((816.7, 832.6))
# cajas de rodamiento: piezas de torno iguales
def portar(s, pared):                                        # s=+1 lado motor; pared = cara exterior del lateral
    zz = lambda a, b: tuple(sorted((pared + s*a, pared + s*b)))
    c = cil(200, zz(0, 14)).union(cil(149.8, zz(-12.5, 0))).cut(cil(120, zz(-30, 30)))
    return agu(c, 88, zz(0, 14))
R['Caja de rodamiento interior'] = portar(-1, 670.6); R['Caja de rodamiento exterior'] = portar(1, 832.6)
R['Rodamiento interior'] = cil(120, (655.5, 686.5)).cut(cil(65, (650, 690))); R['Rodamiento exterior'] = cil(120, (813.5, 844.5)).cut(cil(65, (810, 850)))
R['Tapa interior'] = cil(150, (648.6, 655.4)); R['Tapa exterior'] = cil(150, (846.6, 854.6)).cut(cil(66, (840, 860)))
# cajon
def alma(z):
    a = caja((950, 1427.6), (-82, 138), z).cut(cil(204, z)); return a.cut(caja((X0-102, X0+102), (-90, 0), z))
R['Alma interior'] = alma((666, 670.6)); R['Alma exterior'] = alma((832.6, 837.4))
R['Tapa superior'] = caja((950, 1427.6), (138, 144.35), (662, 842))
R['Fondo'] = caja((950, 1070), (-87, -82), (662, 842)); R['Diafragma'] = caja((1067, 1071.8), (-82, 138), (670.6, 832.6))
f = caja((1427.6, 1440.3), (-105, 144.35), (662, 842)).cut(caja((1427, 1441), (-106, 130), (683.3, 816.7)))
R['Marco de punta'] = f
R['Puerta de punta'] = caja((1440.3, 1449.8), (-70, 144.35), (662, 842))
R['Barrevias'] = caja((1449.8, 1456.2), (-125, -20), (705, 795)).cut(caja((1449, 1457), (-125, -97), (719, 781)))
# antivuelco: placa roscada interior, suplemento, garra
R['Placa roscada antivuelco'] = caja((790, 1030), (-75, 115), (807.2, 832.6)); 
R['Suplemento antivuelco'] = caja((790, 1030), (-75, 115), (837.4, 842.2))
R['Garra'] = caja((780, 1040), (-179, 130), (842.2, 858)).union(caja((780, 1040), (-195, -179), (785, 858)))
bol = None
for x, y in itertools.product((830, 990), (-45, 85)):
    b = cil(20, (809, 858), x, y).union(cil(33, (858, 871), x, y)); bol = b if bol is None else bol.union(b)
R['Bulones antivuelco'] = bol
for k in ('Placa roscada antivuelco', 'Suplemento antivuelco', 'Garra'):
    for x, y in itertools.product((830, 990), (-45, 85)): R[k] = R[k].cut(cil(20, (780, 880), x, y))
R['Alma exterior'] = R['Alma exterior'].union(caja((780, 950), (-82, 138), (832.6, 837.4)))
for x, y in itertools.product((830, 990), (-45, 85)): R['Alma exterior'] = R['Alma exterior'].cut(cil(20, (830, 840), x, y))
R['Alma interior'] = R['Alma interior'].union(caja((700, 950), (-82, 138), (666, 670.6)))
R['Alma exterior'] = R['Alma exterior'].union(caja((700, 780), (-82, 138), (832.6, 837.4)))
R['Tapa superior'] = R['Tapa superior'].union(caja((700, 950), (138, 144.35), (662, 842))); R['Fondo'] = R['Fondo'].union(caja((700, 950), (-87, -82), (662, 842)))
R['Brida de la diagonal'] = caja((993, 1213), (144.35, 172.95), (668, 832))
# reductor colgado del eje y brazo de reacción
R['Motorreductor'] = [s for s in col('LENTAX') if s.BoundingBox().xmin > 0]
R['Brazo de reaccion'] = caja((1070, 1380), (-153, -137.2), (880, 1075)); R['Oreja del brazo'] = caja((1060, 1072.7), (-82, 60), (842, 925)).union(caja((1060, 1110), (-94.7, -82), (842, 925)))
# vía: barra 2 1/4 y HEB 120
via = {'Barra': caja((700, 1500), (-157.15, -100), (Z0-28.575, Z0+28.575)),
       'HEB 120': caja((700, 1500), (-168.15, -157.15), (690, 810)).union(caja((700, 1500), (-266.15, -168.15), (746.75, 753.25))).union(caja((700, 1500), (-277.15, -266.15), (690, 810)))}
sh = {k: (v if isinstance(v, list) else [v.val()]) for k, v in {**R, **via}.items()}
# El motorreductor (malla detallada de Lentax) se controla aparte: contra el eje solo solapa la chaveta y el ajuste; 28 dic
def vol(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if ba.xmin >= bb.xmax or bb.xmin >= ba.xmax or ba.ymin >= bb.ymax or bb.ymin >= ba.ymax or ba.zmin >= bb.zmax or bb.zmin >= ba.zmax: return 0.
    return a.intersect(b).Volume()
mal = [] if __name__ != '__main__' else [(a, b, round(v)) for a, b in itertools.combinations([k for k in sh if k != 'Motorreductor'], 2) if (v := sum(vol(p, q) for p in sh[a] for q in sh[b])) > 50]
if __name__ == '__main__': print('interferencias', mal)
print('pesos kg', {k: round(sum(s.Volume() for s in v)*7.85e-6, 1) for k, v in sh.items() if k not in via and k != 'Motorreductor'})
if __name__ == '__main__':
    asm = cq.Assembly(name='Cabezal propuesto (concepto)')
    for k, v in sh.items():
        if k == 'Motorreductor': continue      # está en el CAD; pesa 50 MB
        for i, s in enumerate(v): asm.add(s, name=k if not i else f'{k} {i}')
    asm.export(str(OUT / 'cabezal-propuesto-concepto.step'))
