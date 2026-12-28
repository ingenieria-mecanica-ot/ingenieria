"""Concepto con motorreductor en ángulo recto Lentax KL2 (catálogo 722, pág. 32) y ranura abierta hacia la punta. Parte de cabezal_3d.py.
KL2 ESQUEMÁTICO: sólidos simples con las medidas del catálogo. Uso: python3 cabezal_kl2.py <brep> <salida>"""
import itertools, sys
from math import cos, sin, radians
import cabezal_3d as c
from cabezal_3d import caja, cil, agu, X0, R, cq, vol, via, OUT
for k in ('Placa porta-bujes', 'Suplementos de la placa', 'Casquillos', 'Bujes de goma', 'Pernos', 'Tuercas M16 de los pernos', 'Bulones M16 de la placa', 'Brida del reductor', 'Bulones de la puerta', 'Tornillo M16 de la punta', 'Marco de punta'): del R[k]
c.ANG = (75, 127, 180, 233, 285); c.conjunto('interior', -1, 670.6, False); c.conjunto('exterior', 1, 832.6, True)
# espiga de la caja con dos planos (alto 146); ranura horizontal de 73 arriba y 78 abajo, abierta hacia la punta
X1 = 1440.3; ran = lambda z: cil(150, z).union(caja((X0, X1 + 1), (-75, 75), z)).intersect(caja((X0 - 80, X1 + 1), (-75, 73), z)).union(caja((X0, X1 + 1), (-78, 73), z)).union(cil(150, z, X0, -5).intersect(caja((X0 - 80, X1), (-78, 0), z)))
for n, z in (('interior', (670.6, 700.5)), ('exterior', (802.7, 832.6))):
    for y in ((73, 80), (-80, -73)): R['Caja ' + n] = R['Caja ' + n].cut(caja((X0 - 90, X0 + 90), y, z))
def lateral(z):
    w = c.ag4(caja((1072.4, X1), (-105, 138), z), z, 10.2)
    return w.cut(ran(z))
R['Lateral interior'] = lateral((670.6, 683.3)); R['Lateral exterior'] = lateral((816.7, 832.6))
def alma(z): return caja((700, X1), (-82, 138), z).cut(cil(220, z)).cut(caja((X0, X1 + 1), (-110, 110), z))
R['Alma interior'] = alma((666, 670.6)); R['Alma exterior'] = alma((832.6, 837.4))
for x, y in itertools.product((830, 990), (-45, 85)): R['Alma exterior'] = R['Alma exterior'].cut(cil(20, (830, 840), x, y))
R['Tapa superior'] = caja((700, X1), (138, 144.35), (662, 842))
R['Tacos roscados de la puerta'] = caja((1410, X1), (-105, -78), (683.3, 693.3)).union(caja((1410, X1), (-105, -78), (806.7, 816.7))).union(caja((1410, X1), (112, 138), (683.3, 816.7)))
p = caja((X1, X1 + 19.05), (-105, 144.35), (662, 842)).cut(caja((X1 - 1, X1 + 20), (-106, -95), (700, 800))); b = None
for z, y in ((684, -91), (816, -91), (700, 125), (800, 125)):
    p = p.cut(cq.Workplane('YZ').circle(5).extrude(30).translate((X1 - 5, y, z)))
    for h in (cq.Workplane('YZ').circle(5).extrude(44).translate((X1 - 25, y, z)),): b = h if b is None else b.union(h)
R['Puerta de punta'] = p; R['Bulones de la puerta'] = b
R['Barrevias'] = caja((X1 - 6.4, X1), (-125, -45), (694, 806)).cut(caja((X1 - 8, X1 + 1), (-126, -97), (719, 781)))
# eje corto: el hueco del KL2 empieza en 873 y mide 210
Z1 = 873.; ZC = Z1 + 105
CH = c.redonda(14, (19.5, 28.5), (Z1 + 10, Z1 + 190)); R['Chaveta del reductor'] = CH
R['Eje'] = c.base.union(cil(65, (816.7, Z1))).union(cil(50, (Z1, Z1 + 200))).cut(cil(14, (Z1 + 164, Z1 + 204))).cut(CH)
R['Tornillo M16 de la punta'] = cil(70, (Z1 + 210, Z1 + 218)).union(cil(16, (Z1 + 168, Z1 + 218))).union(cil(24, (Z1 + 218, Z1 + 228)))
# KL2 con motor 90 L con freno: motor hacia el centro del carro (-x)
def cx(d, x, y, z): return cq.Workplane('YZ').circle(d / 2).extrude(x[1] - x[0]).translate((x[0], y, z))
k = caja((X0 - 278, X0 + 112), (-150, 108), (ZC - 78, ZC + 78)).union(caja((X0 - 136, X0 + 82), (-180, -155), (ZC - 100, ZC + 100))).union(caja((X0 + 87, X0 + 112), (-180, 108), (ZC - 100, ZC + 100)))
k = k.union(cil(150, (ZC - 100, ZC + 100))).union(cil(70, (Z1, Z1 + 210))).cut(cil(50, (Z1 - 1, Z1 + 211))).cut(caja((X0 - 7, X0 + 7), (0, 28.8), (Z1 - 1, Z1 + 211)))
F1 = [(x, z) for x in (X0 + 40, X0 - 110) for z in (ZC - 82.5, ZC + 82.5)]
vy = lambda d, y, x, z: cq.Workplane('XZ').circle(d / 2).extrude(y[0] - y[1]).translate((x, y[0], z))
for x, z in F1: k = k.cut(vy(18, (-182, -150), x, z))
R['Reductor KL2'] = k
R['Motor 90 L'] = cx(200, (X0 - 310, X0 - 278), -21.5, ZC).union(cx(178, (X0 - 600, X0 - 310), -21.5, ZC)).union(cx(190, (X0 - 649, X0 - 600), -21.5, ZC)).union(caja((X0 - 460, X0 - 340), (60, 133), (ZC - 55, ZC + 55)))
# apoyo: placa bajo las patas y un solo punto con dos tacos de goma sobre una repisa soldada a la placa de la garra
XA = X0 - 350.
a = caja((XA - 50, X0 + 82), (-205.4, -180), (ZC - 60, ZC + 60)).union(caja((X0 - 140, X0 + 82), (-205.4, -180), (ZC - 100, ZC + 100))).cut(vy(26, (-206.4, -179), XA, ZC))
for x, z in F1: a = a.cut(vy(18, (-206.4, -179), x, z))
R['Placa de apoyo'] = a
R['Repisa'] = caja((XA - 60, XA + 60), (-155, -136), (858, ZC + 45)).cut(vy(21, (-156, -135), XA, ZC))
R['Tacos de goma'] = vy(70, (-180, -155), XA, ZC).union(vy(70, (-230.4, -205.4), XA, ZC)).cut(vy(21, (-231.4, -154), XA, ZC))
R['Perno M20 del apoyo'] = vy(20, (-256.4, -123), XA, ZC).union(vy(70, (-238.4, -230.4), XA, ZC)).union(vy(33, (-251.4, -238.4), XA, ZC)).union(vy(33, (-136, -123), XA, ZC))
t = None
for x, z in F1:
    q = vy(16, (-218.4, -140), x, z).union(vy(26, (-218.4, -205.4), x, z)).union(vy(26, (-155, -141), x, z)); t = q if t is None else t.union(q)
R['Bulones de las patas'] = t
sh = {k: [v.val()] for k, v in {**R, **via}.items()}
RUE = [k for k in sh if k in ('Rueda', 'Eje', 'Chaveta de la rueda', 'Seeger', 'Separador interior', 'Tapa interior', 'Tapa exterior', 'Reten del reductor') or k.startswith(('Caja ', 'Rodamiento', 'Reten rueda'))]
MOT = ['Reductor KL2', 'Motor 90 L', 'Placa de apoyo', 'Bulones de las patas', 'Chaveta del reductor', 'Tornillo M16 de la punta']
if __name__ == '__main__':
    print('interferencias', {(a, b): round(v) for a, b in itertools.combinations(sh, 2) if (v := sum(vol(p, q) for p in sh[a] for q in sh[b])) > 50})
    FIJ = [k for k in sh if k not in RUE + MOT and 'M12' not in k and 'M8' not in k and 'puerta' not in k.lower() + ('puerta' if k in ('Puerta de punta', 'Barrevias') else '') and k not in ('Tacos de goma', 'Perno M20 del apoyo')] + ['Tacos roscados de la puerta']
    for grupo, n in ((RUE, 'rueda sola'), (RUE + MOT, 'rueda con el reductor')):     # el cajón sube 3 mm; el conjunto rueda sobre el riel
        print(n, {(k, f) for dx in range(10, 480, 15) for k in grupo for f in FIJ if f not in via and sum(vol(p.translate((dx, -3, 0)), q) for p in sh[k] for q in sh[f]) > 1} or 'sale libre')
    asm = cq.Assembly()
    for k, v in sh.items(): asm.add(cq.Workplane(obj=v[0]), name=k.replace(' ', '_'))
    asm.save(str(OUT / 'cabezal-testera-kl2-concepto.step')); print({k: tuple(round(x, 1) for x in (v[0].BoundingBox().zmax, v[0].BoundingBox().ymin)) for k, v in sh.items() if k in MOT + ['Perno M20 del apoyo']})
