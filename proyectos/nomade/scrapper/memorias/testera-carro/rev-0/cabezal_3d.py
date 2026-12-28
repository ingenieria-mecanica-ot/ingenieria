"""Modelo 3D del cabezal propuesto (extremo x+ de la testera motriz, lado z = +750) y control de interferencias.
Piezas comunes más las de cada montaje del motorreductor: "A·" eje hueco con brazo y tacos; "B·" eje macizo con soporte y acople.
Ejes del STEP V8 del carro: x a lo largo del riel, y vertical (0 = eje de la rueda = 2300 de RISA), z transversal.
Uso: python3 cabezal_3d.py <carpeta con los .brep de la testera V8> <carpeta de salida>"""
import sys, glob, itertools
from pathlib import Path
import cadquery as cq
BREP, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
X0, Z0 = 1250., 750.
def caja(x, y, z): return cq.Workplane('XY').box(x[1]-x[0], y[1]-y[0], z[1]-z[0], centered=False).translate((x[0], y[0], z[0]))
def cil(d, z, x=X0, y=0.): return cq.Workplane('XY').circle(d/2).extrude(z[1]-z[0]).translate((x, y, z[0]))
def agu(ws, r, z, n=6, d=13.5, a0=0):
    from math import cos, sin, radians
    for i in range(n): ws = ws.cut(cil(d, z, X0 + r*cos(radians(a0+i*360/n)), r*sin(radians(a0+i*360/n))))
    return ws
def col(k): return [cq.Shape.importBrep(f) for f in sorted(glob.glob(str(BREP / f'*{k}*.brep')))]
def der(k):
    return [s for s in col(k) if s.BoundingBox().xmax > 1000 and s.BoundingBox().xmin > 0]
R = {}
# rueda: maciza de torno, cubo Ø130 x 85, chavetero 20 mm
r = cil(200, (717.5, 782.5)).union(cil(228, (697.5, 717.5))).union(cil(228, (782.5, 802.5)))
for z in ((697.5, 722.5), (777.5, 802.5)): r = r.cut(cil(170, z).cut(cil(130, z)))
for z in ((697.5, 707.5), (792.5, 802.5)): r = r.cut(cil(131, z))
R['Rueda'] = r.cut(cil(80, (690, 810))).cut(caja((1240, 1260), (0, 46), (690, 810)))
def chav(x, y, z): return caja((X0 - x/2, X0 + x/2), y, z)
CH_R = chav(20, (34, 46), (712.5, 787.5))
def redonda(b, y, z):                                            # chaveta de puntas redondas, eje z
    return caja((X0 - b/2, X0 + b/2), y, (z[0] + b/2, z[1] - b/2)).union(cq.Workplane('XZ').circle(b/2).extrude(y[0] - y[1]).translate((X0, y[0], z[0] + b/2))).union(cq.Workplane('XZ').circle(b/2).extrude(y[0] - y[1]).translate((X0, y[0], z[1] - b/2)))
CH_A, CH_B, CH_L = redonda(14, (19.5, 28.5), (889.6, 1089.6)), redonda(18, (23, 34), (878.5, 958.5)), redonda(14, (19.5, 28.5), (1009, 1097))
base = cil(65, (648, 708.5)).union(cil(80, (708.5, 792.5))).union(cil(88, (792.5, 797.5))).union(cil(75, (797.5, 816.7)))
base = base.cut(cil(70, (652.85, 655.5)).cut(cil(62, (652, 656)))).cut(CH_R)
R['A·Eje'] = base.union(cil(65, (816.7, 846.7))).union(cil(50, (846.7, 1097.6))).cut(cil(14, (1062, 1101))).cut(CH_A)
R['B·Eje'] = base.union(cil(65, (816.7, 876))).union(cil(60, (876, 961))).cut(CH_B)
R['Chaveta de la rueda'] = CH_R; R['A·Chaveta del reductor'] = CH_A; R['B·Chaveta del acople'] = CH_B
R['Seeger'] = cil(76, (652.9, 655.4)).cut(cil(62, (652, 656)))
R['Separador interior'] = cil(75, (686.5, 707.5)).cut(cil(65, (680, 710)))
R['A·Separador del reductor'] = cil(65, (846.7, 877.6)).cut(cil(50, (840, 880)))
# paredes del cabezal: una sola chapa por lado, hasta y -105
def lateral(z): return agu(caja((1072.4, 1427.6), (-105, 138), z).cut(cil(150, z)), 88, z, d=10.2)
R['Lateral interior'] = lateral((670.6, 683.3)); R['Lateral exterior'] = lateral((816.7, 832.6))
# caja, tapa, rodamiento y retén: mismas medidas desde la cara exterior de la pared; s = sentido hacia afuera
def conjunto(n, s, p, paso):
    zz = lambda a, b: tuple(sorted((p + s*a, p + s*b)))
    c = cil(200, zz(0, 14)).union(cil(149.8, zz(-29.9, 0))).cut(cil(120, zz(-16.9, 20))).cut(cil(108, zz(-18.9, 0))).cut(cil(95, zz(-40, 0)))
    R['Caja ' + n] = agu(c, 88, zz(0, 14))
    R['Rodamiento 22213 ' + n] = cil(120, zz(-15.9, 15.1)).cut(cil(65, zz(-40, 40)))
    R['Reten rueda ' + n] = cil(95, zz(-29.9, -19.9)).cut(cil(75, zz(-40, 40)))
    t = cil(200, zz(14, 30)).cut(cil(120.4, zz(13, 15.6))).cut(cil(108, zz(13, 26 if not paso else 17)))
    if paso: t = t.cut(cil(68, zz(0, 40))).cut(cil(90, zz(20, 30)))
    R['Tapa ' + n] = agu(t, 88, zz(14, 30))
    if paso: R['Reten del reductor'] = cil(90, zz(20, 30)).cut(cil(65, zz(0, 40)))
    b = None
    from math import cos, sin, radians
    for i in range(6):
        x, y = X0 + 88*cos(radians(60*i)), 88*sin(radians(60*i)); q = cil(12, zz(-15, 30), x, y).union(cil(19, zz(30, 37.5), x, y)); b = q if b is None else b.union(q)
    R['Bulones M12 ' + n] = b
conjunto('interior', -1, 670.6, False); conjunto('exterior', 1, 832.6, True)
# cajon
def alma(z):
    a = caja((950, 1427.6), (-82, 138), z).cut(cil(220, z)); return a.cut(caja((X0-110, X0+110), (-90, 0), z))
R['Alma interior'] = alma((666, 670.6)); R['Alma exterior'] = alma((832.6, 837.4))
R['Tapa superior'] = caja((950, 1427.6), (138, 144.35), (662, 842))
R['Fondo'] = caja((950, 1070), (-87, -82), (662, 842)); R['Diafragma'] = caja((1067, 1071.8), (-82, 138), (670.6, 832.6))
f = caja((1427.6, 1440.3), (-105, 144.35), (662, 842)).cut(caja((1427, 1441), (-106, 130), (683.3, 816.7)))
R['Marco de punta'] = f
R['Puerta de punta'] = caja((1440.3, 1459.35), (-95, 144.35), (662, 842))
pu = [(z, y) for z in (672.65, 829.35) for y in (-60, 40, 125)]; bp = None
for z, y in pu:
    q = cq.Workplane('YZ').circle(5).extrude(31.75).translate((1427.6, y, z)).union(cq.Workplane('YZ').circle(8).extrude(6.4).translate((1459.35, y, z))); bp = q if bp is None else bp.union(q)
    for k in ('Marco de punta', 'Puerta de punta'): R[k] = R[k].cut(cq.Workplane('YZ').circle(5).extrude(31.75).translate((1427.6, y, z)))
R['Bulones de la puerta'] = bp
R['Barrevias'] = caja((1433.9, 1440.3), (-125, -45), (690, 810)).cut(caja((1433, 1441), (-126, -97), (719, 781)))
# antivuelco: placa roscada interior, suplemento, garra
R['Placa roscada antivuelco'] = caja((790, 1030), (-75, 115), (807.2, 832.6)); 
R['Suplemento antivuelco'] = caja((790, 1030), (-75, 115), (837.4, 842.2))
R['Garra'] = caja((780, 1040), (-179, 130), (842.2, 858)).union(caja((780, 1040), (-195, -179), (785, 866)))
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
# opción A: mástil sobre el alma exterior y brazo en C hasta la oreja superior del reductor (eje de la oreja: y 278, z 932,6)
YO, ZO = 278., 932.6
def cx(d, x, y=YO, z=ZO): return cq.Workplane('YZ').circle(d/2).extrude(x[1]-x[0]).translate((X0 + x[0], y, z))
R['A·Mastil'] = caja((1230, 1410), (144.35, 323), (822, 834.7))
br = caja((X0+31.5, X0+44.2), (233, 323), (834.7, 975)).cut(cx(20, (30, 46)))
for y in ((233, 242.5), (313.5, 323)): br = br.union(caja((X0+44.2, X0+104.2), y, (834.7, 975)).cut(cq.Workplane('XZ').polyline([(X0+104.3, 890), (X0+104.3, 976), (X0+60, 976)]).close().extrude(-90).translate((0, 233, 0))))
R['A·Brazo'] = br
R['A·Tacos de goma'] = cx(73, (10, 31.5)).cut(cx(22, (9, 32))).union(cx(73, (-31.5, -10)).cut(cx(22, (-32, -9))))
R['A·Bulon M18 y arandela'] = cx(18, (-60, 44.2)).union(cx(73, (-41.5, -31.5))).union(cx(31, (44.2, 55.7))).union(cx(31, (-56.5, -41.5)))
R['A·Tornillo M16 de la punta'] = cil(60, (1107.6, 1115.6)).union(cil(16, (1066, 1115.6))).union(cil(27, (1115.6, 1125.6)))
# opción B: base abulonada al lateral, dos placas laterales, frente con centraje y acople ROTEX 75
b = caja((1072.4, 1427.6), (-75, 135), (837.4, 853.3)).cut(cil(214, (830, 860))).cut(caja((X0-107, X0+107), (-80, 0), (830, 860)))
fr = caja((X0-190, X0+190), (-180, 180), (1087.1, 1103)).cut(cil(250, (1080, 1110)))
PB, PF = [(x, y) for x in (-135, 135) for y in (-55, 110)], [(x*106.07, y*106.07) for x in (-1, 1) for y in (-1, 1)]
bb = bf = None
for x, y in PB:
    b = b.cut(cil(17.5, (830, 860), X0+x, y)); q = cil(16, (818, 853.3), X0+x, y).union(cil(30, (853.3, 856.3), X0+x, y)).union(cil(26, (856.3, 866.3), X0+x, y)); bb = q if bb is None else bb.union(q)
    R['Lateral exterior'] = R['Lateral exterior'].cut(cil(14.7, (810, 840), X0+x, y)); R['Alma exterior'] = R['Alma exterior'].cut(cil(17.5, (830, 840), X0+x, y))
for x, y in PF:
    fr = fr.cut(cil(18, (1080, 1110), X0+x, y)); q = cil(16, (1084.1, 1134.1), X0+x, y).union(cil(30, (1084.1, 1087.1), X0+x, y)).union(cil(26, (1074.1, 1084.1), X0+x, y)).union(cil(26, (1119, 1133.8), X0+x, y)); bf = q if bf is None else bf.union(q)
R['B·Base del soporte'], R['B·Frente del soporte'], R['B·Bulones M16 de la base'], R['B·Bulones M16 de la brida'] = b, fr, bb, bf
pl = cq.Workplane('YZ').polyline([(-75, 853.3), (130, 853.3), (130, 1087.1), (-130, 1087.1)]).close().extrude(12.7)
R['B·Placas laterales'] = pl.translate((X0+157, 0, 0)).union(pl.translate((X0-169.7, 0, 0)))
gar = lambda z, a, k: cil(160, z).cut(cil(a, (z[0]-1, z[1]+1))).cut(k)
R['B·Cubo lado eje'], R['B·Cubo lado reductor'] = gar((876, 961), 60, CH_B).cut(caja((X0-9, X0+9), (0, 34.4), (875, 962))), gar((1001, 1086), 50, CH_L).cut(caja((X0-7, X0+7), (0, 28.8), (1000, 1087)))
R['B·Estrella'] = cil(160, (961, 1001)).cut(cil(80, (950, 1010)))
R['B·Eje del reductor'] = cil(50, (1003, 1103)).cut(CH_L); R['B·Chaveta del reductor'] = CH_L
R['B·Brida del reductor'] = cil(350, (1103, 1119)).union(cil(249.8, (1098, 1103))).cut(cil(170, (1090, 1103)))
for x, y in PF: R['B·Brida del reductor'] = R['B·Brida del reductor'].cut(cil(18, (1100, 1120), X0+x, y))
DZ_B = 1103 + 16 - 877.6                                         # corrimiento de la carcasa: Lentax 622 pág. 49, Q2 236 = 16 de brida + 220
# vía: barra 2 1/4 y HEB 120
via = {'Barra': caja((700, 1500), (-157.15, -100), (Z0-28.575, Z0+28.575)),
       'HEB 120': caja((700, 1500), (-168.15, -157.15), (690, 810)).union(caja((700, 1500), (-266.15, -168.15), (746.75, 753.25))).union(caja((700, 1500), (-277.15, -266.15), (690, 810)))}
sh = {k: (v if isinstance(v, list) else [v.val()]) for k, v in {**R, **via}.items()}
MOTOR = [s for s in col('LENTAX') if s.BoundingBox().xmin > 0]    # malla de Lentax: se controla con vértices, abajo
de = lambda o: [k for k in sh if k[1] != '·' or k[0] == o]
def vol(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if ba.xmin >= bb.xmax or bb.xmin >= ba.xmax or ba.ymin >= bb.ymax or bb.ymin >= ba.ymax or ba.zmin >= bb.zmax or bb.zmin >= ba.zmax: return 0.
    return a.intersect(b).Volume()
if __name__ == '__main__':
    mal = {(a, b): round(v) for o in 'AB' for a, b in itertools.combinations(de(o), 2) if (v := sum(vol(p, q) for p in sh[a] for q in sh[b])) > 50}
    print('interferencias', mal)
    # carcasa del reductor contra las piezas del montaje y del cajón
    V = [v for m in MOTOR for v in m.tessellate(1., .5)[0]]
    for o, dz in (('A', 0), ('B', DZ_B)):
        n = {}
        for k in de(o):
            if o == 'A' and k in ('A·Eje', 'A·Chaveta del reductor') or k == 'B·Brida del reductor': continue
            for s_ in sh[k]:
                b_ = s_.BoundingBox(); P = [v for v in V if b_.xmin+.3 < v.x < b_.xmax-.3 and b_.ymin+.3 < v.y < b_.ymax-.3 and b_.zmin+.3 < v.z+dz < b_.zmax-.3]
                c_ = sum(s_.isInside(cq.Vector(v.x, v.y, v.z+dz), .2) for v in P[::max(1, len(P)//200)] if k != 'A·Tacos de goma' or abs(v.x-X0) > 10.3)
                if c_: n[k] = c_
        print('vértices de la carcasa dentro de piezas', o, n)
    for o in ('', 'A', 'B'): print('pesos', o or 'común', {k: round(sum(s.Volume() for s in v)*7.85e-6, 1) for k, v in sh.items() if k not in via and (k[0] == o and k[1] == '·' if o else k[1] != '·')})
if __name__ == '__main__':
    for o, nom in (('A', 'eje-hueco-con-brazo'), ('B', 'eje-macizo-con-soporte')):
        asm = cq.Assembly(name=f'Cabezal, opción {o}')           # sin el motorreductor: está en el CAD y pesa 50 MB
        for k in de(o):
            for i, s in enumerate(sh[k]): asm.add(s, name=k.replace('·', ' ') + (f' {i}' if i else ''))
        asm.export(str(OUT / f'cabezal-opcion-{o}-{nom}.step'))
    import json
    M = {}
    for k, v in sh.items():
        vs, ts = [], []
        for q in v:
            p, t = q.tessellate(.25, .25); o = len(vs) // 3
            vs += [round(c, 1) for x in p for c in (x.x - X0, x.y, x.z - Z0)]; ts += [i + o for f in t for i in f]
        M[k] = dict(v=vs, t=ts, kg=round(sum(q.Volume() for q in v) * 7.85e-6, 1))
    json.dump(M, open(OUT / 'mallas.json', 'w'), separators=(',', ':'))
