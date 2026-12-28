"""Modelo 3D del cabezal propuesto (extremo x+ de la testera motriz, lado z = +750) y control de interferencias.
Motorreductor de eje hueco con brida: cuatro pernos entran en bujes de goma de una placa abulonada al cajón.
Ejes del STEP V8 del carro: x a lo largo del riel, y vertical (0 = eje de la rueda = 2300 de RISA), z transversal.
Uso: python3 cabezal_3d.py <carpeta con los .brep de la testera V8> <carpeta de salida>"""
import sys, glob, itertools
from math import cos, sin, radians
from pathlib import Path
import numpy as np, cadquery as cq
BREP, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
X0, Z0 = 1250., 750.
def caja(x, y, z): return cq.Workplane('XY').box(x[1]-x[0], y[1]-y[0], z[1]-z[0], centered=False).translate((x[0], y[0], z[0]))
def cil(d, z, x=X0, y=0.): return cq.Workplane('XY').circle(d/2).extrude(z[1]-z[0]).translate((x, y, z[0]))
def agu(ws, r, z, n=6, d=13.5, a0=0):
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
CH_A = redonda(14, (19.5, 28.5), (938, 1138))
base = cil(65, (648, 708.5)).union(cil(80, (708.5, 792.5))).union(cil(88, (792.5, 797.5))).union(cil(75, (797.5, 816.7)))
base = base.cut(cil(70, (652.85, 655.5)).cut(cil(62, (652, 656)))).cut(CH_R)
R['Eje'] = base.union(cil(65, (816.7, 926))).union(cil(50, (926, 1146))).cut(cil(14, (1110, 1150))).cut(CH_A)
R['Chaveta de la rueda'] = CH_R; R['Chaveta del reductor'] = CH_A
R['Seeger'] = cil(76, (652.9, 655.4)).cut(cil(62, (652, 656)))
R['Separador interior'] = cil(75, (686.5, 707.5)).cut(cil(65, (680, 710)))
# paredes del cabezal: una sola chapa por lado, hasta y -105, con ranura en U de 150 abierta hacia abajo y 4 roscas M12
ANG = (0, 60, 120, 180)
def ag4(ws, z, d=13.5):
    for a in ANG: ws = agu(ws, 88, z, 1, d, a)
    return ws
def lateral(z): return ag4(caja((1072.4, 1427.6), (-105, 138), z).cut(cil(150, z)).cut(caja((X0-75, X0+75), (-106, 0), z)), z, 10.2)
R['Lateral interior'] = lateral((670.6, 683.3)); R['Lateral exterior'] = lateral((816.7, 832.6))
# caja, tapa, rodamiento y retén: mismas medidas desde la cara exterior de la pared; s = sentido hacia afuera
def conjunto(n, s, p, paso):
    zz = lambda a, b: tuple(sorted((p + s*a, p + s*b)))
    c = cil(200, zz(0, 14)).union(cil(149.8, zz(-29.9, 0))).cut(cil(120, zz(-16.9, 20))).cut(cil(108, zz(-18.9, 0))).cut(cil(95, zz(-40, 0)))
    R['Caja ' + n] = ag4(c, zz(0, 14))
    R['Rodamiento 22213 ' + n] = cil(120, zz(-15.9, 15.1)).cut(cil(65, zz(-40, 40)))
    R['Reten rueda ' + n] = cil(95, zz(-29.9, -19.9)).cut(cil(75, zz(-40, 40)))
    t = cil(200, zz(14, 30)).cut(cil(120.4, zz(13, 15.6))).cut(cil(108, zz(13, 26 if not paso else 17)))
    if paso: t = t.cut(cil(68, zz(0, 40))).cut(cil(90, zz(20, 30)))
    R['Tapa ' + n] = ag4(t, zz(14, 30))
    for k, w in (('Caja ' + n, (3, 14)), ('Tapa ' + n, (14, 30))):       # 3 M8 avellanados: atan la tapa a la caja en el banco y en el traslado
        for a in (30, 150, 270): R[k] = agu(R[k], 88, zz(*w), 1, 6.8 if k[0] == 'C' else 9, a)
    q = None
    for a_ in (30, 150, 270):
        x, y = X0 + 88*cos(radians(a_)), 88*sin(radians(a_)); b = cil(8, zz(5, 30), x, y); q = b if q is None else q.union(b)
    R['Tornillos M8 ' + n] = q
    if paso: R['Reten del reductor'] = cil(90, zz(20, 30)).cut(cil(65, zz(0, 40)))
    b = None
    for a_ in ANG:
        x, y = X0 + 88*cos(radians(a_)), 88*sin(radians(a_)); q = cil(12, zz(-15, 30), x, y).union(cil(19, zz(30, 37.5), x, y)); b = q if b is None else b.union(q)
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
pu = [(z, y) for z in (672.65, 829.35) for y in (-18, 50, 125)]; bp = None      # fila baja a más de 130 mm sobre el ala: deja libre la banda del taco del tope (64 a 120)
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
# placa porta-bujes: abulonada al lateral exterior con 4 M16; un casquillo soldado y un buje de goma frente a cada agujero de la brida del reductor
PB, PF = [(x, y) for x in (-155, 155) for y in (-45, 25)], [(x*106.07, y*106.07) for x in (-1, 1) for y in (-1, 1)]
pl = caja((X0-177.6, X0+177.6), (-150, 150), (843.75, 859.65)).cut(cil(206, (830, 870))); bb = ca = bg = pe = tb = None
u_ = lambda a, b: b if a is None else a.union(b)
for x, y in PF:
    pl = pl.cut(cil(70, (830, 870), X0+x, y)); ca = u_(ca, cil(70, (843.75, 897), X0+x, y).cut(cil(56, (830, 900), X0+x, y)))
    bg = u_(bg, cil(56, (846.9, 896.9), X0+x, y).union(cil(40, (844.4, 899.4), X0+x, y)).cut(cil(32, (830, 910), X0+x, y)))
    pe = u_(pe, cil(32, (846, 912), X0+x, y).cut(caja((X0+x-20, X0+x+20), (y+13.5, y+20), (900, 911))).cut(caja((X0+x-20, X0+x+20), (y-20, y-13.5), (900, 911))).union(cil(16, (912, 950), X0+x, y))); tb = u_(tb, cil(30, (930, 933), X0+x, y).union(cil(26, (933, 947.8), X0+x, y)).cut(cil(16, (929, 949), X0+x, y)))
for x, y in PB:
    pl = pl.cut(cil(17.5, (830, 870), X0+x, y)); bb = u_(bb, cil(16, (819, 859.65), X0+x, y).union(cil(30, (859.65, 862.65), X0+x, y)).union(cil(24, (862.65, 872.65), X0+x, y)))
    R['Lateral exterior'] = R['Lateral exterior'].cut(cil(14, (810, 840), X0+x, y)); R['Alma exterior'] = R['Alma exterior'].cut(cil(17.5, (830, 840), X0+x, y))
su = caja((X0+130, X0+177.6), (-68, 48), (837.4, 843.75)).union(caja((X0-177.6, X0-130), (-68, 48), (837.4, 843.75)))
for x, y in PB: su = su.cut(cil(17.5, (830, 860), X0+x, y))
R['Suplementos de la placa'] = su; R['Placa porta-bujes'] = pl; R['Casquillos'] = ca; R['Bujes de goma'] = bg; R['Pernos'] = pe; R['Tuercas M16 de los pernos'] = tb; R['Bulones M16 de la placa'] = bb
# brida: sólido simple con las medidas del DXF 3D_F2T3_90_BH_HB5 de Lentax (para el STEP y las interferencias; la malla real está en MOTOR)
br = cil(350, (912, 930)).union(cil(250, (907, 932))).cut(cil(235, (900, 917))).cut(cil(90, (890, 940)))
for a in range(30, 390, 60): br = br.union(cil(19, (912.3, 924), X0 + 70*cos(radians(a)), 70*sin(radians(a))))
for x, y in PF: br = br.cut(cil(18, (890, 930), X0+x, y))
R['Brida del reductor'] = br
R['Tornillo M16 de la punta'] = cil(70, (1156, 1164)).union(cil(16, (1114, 1164))).union(cil(24, (1164, 1174)))
# vía: barra 2 1/4 y HEB 120
via = {'Barra': caja((700, 1500), (-157.15, -100), (Z0-28.575, Z0+28.575)),
       'HEB 120': caja((700, 1500), (-168.15, -157.15), (690, 810)).union(caja((700, 1500), (-266.15, -168.15), (746.75, 753.25))).union(caja((700, 1500), (-277.15, -266.15), (690, 810)))}
sh = {k: (v if isinstance(v, list) else [v.val()]) for k, v in {**R, **via}.items()}
MOTOR = np.load(BREP / 'lentax.npz')                             # malla del DXF del F2T3 con brida, ya en posición: dxf_a_malla.py
def vol(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if ba.xmin >= bb.xmax or bb.xmin >= ba.xmax or ba.ymin >= bb.ymax or bb.ymin >= ba.ymax or ba.zmin >= bb.zmax or bb.zmin >= ba.zmax: return 0.
    return a.intersect(b).Volume()
if __name__ == '__main__':
    mal = {(a, b): round(v) for a, b in itertools.combinations(sh, 2) if (v := sum(vol(p, q) for p in sh[a] for q in sh[b])) > 50}
    print('interferencias', mal)
    # el conjunto de rueda entra y sale por abajo: se baja de a 5 mm y no debe tocar el cajón
    RUE = ['Rueda', 'Eje', 'Chaveta de la rueda', 'Seeger', 'Separador interior', 'Tapa interior', 'Tapa exterior', 'Reten del reductor'] + [k for k in sh if k.startswith(('Caja ', 'Rodamiento', 'Reten rueda', 'Tornillos M8'))]
    CAJ = ['Lateral interior', 'Lateral exterior', 'Alma interior', 'Alma exterior', 'Tapa superior', 'Fondo', 'Diafragma', 'Marco de punta', 'Barrevias', 'Garra', 'Placa roscada antivuelco', 'Bulones antivuelco']
    ch = {(k, c, dy): round(v) for dy in range(5, 251, 5) for k in RUE for c in CAJ if (v := sum(vol(p.translate((0, -dy, 0)), q) for p in sh[k] for q in sh[c])) > 1}
    print('choques al bajar el conjunto de rueda', ch)
    # y sale rodando hacia la punta, con el carro levantado
    for alza in (180, 205, 210, 220):
        ch = {(k, c) for dx in range(0, 420, 10) for k in RUE for c in CAJ if c != 'Barrevias' and sum(vol(p.translate((dx, -alza, 0)), q) for p in sh[k] for q in sh[c]) > 1}
        print('sale por la punta con', alza, ch or 'libre')
    # carcasa del reductor contra las piezas del montaje y del cajón
    V = np.vstack([MOTOR['v'], MOTOR['v'][MOTOR['f']].mean(1)]); n = {}     # vértices y centros de triángulo
    for k in sh:
        if k == 'Brida del reductor': continue
        for s_ in sh[k]:
            b_ = s_.BoundingBox(); P = V[((V > [b_.xmin+.3, b_.ymin+.3, b_.zmin+.3]) & (V < [b_.xmax-.3, b_.ymax-.3, b_.zmax-.3])).all(1)]
            c_ = sum(s_.isInside(cq.Vector(*map(float, v)), .3) for v in P[::max(1, len(P)//400)])
            if c_: n[k] = c_
    print('puntos de la malla de Lentax dentro de piezas', n, '| detrás de la brida, primera cara de la carcasa a menos de 15 mm de cada perno', [round(float(V[(np.hypot(V[:, 0]-X0-x, V[:, 1]-y) < 15) & (V[:, 2] > 932)][:, 2].min()), 1) for x, y in PF], '| z máx', V[:, 2].max())
    print('pesos', {k: round(sum(s.Volume() for s in v)*7.85e-6, 1) for k, v in sh.items() if k not in via})
if __name__ == '__main__':
    asm = cq.Assembly(name='Cabezal de la testera del carro')     # sin el motorreductor: está en el CAD y pesa 50 MB
    for k in sh:
        for i, s in enumerate(sh[k]): asm.add(s, name=k + (f' {i}' if i else ''))
    asm.export(str(OUT / 'cabezal-testera-brida-y-bujes.step'))
    import json
    M = {}
    for k, v in sh.items():
        if k == 'Brida del reductor': continue                   # en el visor va la malla real
        vs, ts = [], []
        for q in v:
            p, t = q.tessellate(.25, .25); o = len(vs) // 3
            vs += [round(c, 1) for x in p for c in (x.x - X0, x.y, x.z - Z0)]; ts += [i + o for f in t for i in f]
        M[k] = dict(v=vs, t=ts, kg=round(sum(q.Volume() for q in v) * 7.85e-6, 1))
    json.dump(M, open(OUT / 'mallas.json', 'w'), separators=(',', ':'))
