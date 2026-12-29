"""Opciones de motorreductor Lentax con la ranura abierta hacia la punta. Parte de cabezal_3d.py.
kl2: KL2 en ángulo recto (catálogo 722, pág. 32). b2: sinfín BLOC2 B2-150 con motor 112 M (catálogo 423, pág. 5 y 7; motor, 722 pág. 36). ESQUEMÁTICOS.
f2: F2T3 sin brida, acostado, tomado de su oreja (malla del DXF de Lentax sin el disco de la brida). Uso: python3 cabezal_opciones.py <brep> <salida> <kl2|b2|f2>"""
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
# eje corto: el hueco del reductor empieza en Z1 y mide LH
OP = sys.argv[3]; Z1, LH = {'kl2': (873., 210.), 'b2': (893., 200.), 'f2': (873., 225.)}[OP]; ZC = Z1 + LH / 2
CH = c.redonda(14, (19.5, 28.5), (Z1 + 10, Z1 + LH - 20)); R['Chaveta del reductor'] = CH
R['Eje'] = c.base.union(cil(65, (816.7, Z1))).union(cil(50, (Z1, Z1 + LH - 10))).cut(cil(14, (Z1 + LH - 46, Z1 + LH))).cut(CH)
R['Tornillo M16 de la punta'] = cil(70, (Z1 + LH, Z1 + LH + 8)).union(cil(16, (Z1 + LH - 42, Z1 + LH + 8))).union(cil(24, (Z1 + LH + 8, Z1 + LH + 18)))
def cx(d, x, y, z): return cq.Workplane('YZ').circle(d / 2).extrude(x[1] - x[0]).translate((x[0], y, z))
def vy(d, y, x, z): return cq.Workplane('XZ').circle(d / 2).extrude(y[0] - y[1]).translate((x, y[0], z))
hueco = lambda k: k.cut(cil(50, (Z1 - 1, Z1 + LH + 1))).cut(caja((X0 - 7, X0 + 7), (0, 28.8), (Z1 - 1, Z1 + LH + 1)))
def apoyo(yb, pat, dx, dz, medio, ZA, semi):
    """placa de 25,4 bajo las patas y un perno M20 con dos tacos sobre una repisa soldada a la placa de la garra; yb: base del reductor; ZA y semi: eje y medio ancho de la placa; medio: ensanche bajo las patas"""
    XA = X0 - 350.; y1 = yb - 25.4; F = [(X0 + x, ZC + z) for x in dx for z in dz]
    a = caja((XA - 50, X0 + max(dx) + 42), (y1, yb), (ZA - semi, ZA + semi))
    if medio: a = a.union(caja((X0 + min(dx) - 30, X0 + max(dx) + 42), (y1, yb), (ZC - medio, ZC + medio)))
    a = a.cut(vy(26, (y1 - 1, yb + 1), XA, ZA))
    t = None
    for x, z in F:
        a = a.cut(vy(18, (y1 - 1, yb + 1), x, z)); R['Reductor'] = R['Reductor'].cut(vy(18, (yb - 2, yb + pat + 5), x, z))
        q = vy(16, (y1 - 13, yb + pat + 15), x, z).union(vy(26, (y1 - 13, y1), x, z)).union(vy(26, (yb + pat, yb + pat + 14), x, z)); t = q if t is None else t.union(q)
    R['Placa de apoyo'] = a; R['Bulones de las patas'] = t
    R['Repisa'] = caja((XA - 60, XA + 60), (yb + 25, yb + 44), (858, ZA + 45)).cut(vy(21, (yb + 24, yb + 45), XA, ZA))
    R['Tacos de goma'] = vy(70, (yb, yb + 25), XA, ZA).union(vy(70, (y1 - 25, y1), XA, ZA)).cut(vy(21, (y1 - 26, yb + 26), XA, ZA))
    R['Perno M20 del apoyo'] = vy(20, (y1 - 51, yb + 57), XA, ZA).union(vy(70, (y1 - 33, y1 - 25), XA, ZA)).union(vy(33, (y1 - 46, y1 - 33), XA, ZA)).union(vy(33, (yb + 44, yb + 57), XA, ZA))
MALLA = None
if OP == 'kl2':
    k = caja((X0 - 278, X0 + 112), (-150, 108), (ZC - 78, ZC + 78)).union(caja((X0 - 136, X0 + 82), (-180, -155), (ZC - 100, ZC + 100))).union(caja((X0 + 87, X0 + 112), (-180, 108), (ZC - 100, ZC + 100)))
    R['Reductor'] = hueco(k.union(cil(150, (ZC - 100, ZC + 100))).union(cil(70, (Z1, Z1 + LH))))
    R['Motor'] = cx(200, (X0 - 310, X0 - 278), -21.5, ZC).union(cx(178, (X0 - 600, X0 - 310), -21.5, ZC)).union(cx(190, (X0 - 649, X0 - 600), -21.5, ZC)).union(caja((X0 - 460, X0 - 340), (60, 133), (ZC - 55, ZC + 55)))
    apoyo(-180., 25, (40, -110), (-82.5,), 0, 923., 50.)     # solo las dos patas del lado del cajón: planchuela recta de 25,4 x 100
elif OP == 'b2':
    k = caja((X0 - 170, X0 + 170), (-170, 170), (ZC - 72, ZC + 72)).union(caja((X0 - 170, X0 + 120), (140, 230), (ZC - 72, ZC + 72))).union(cil(215, (ZC - 96, ZC + 96))).union(cil(70, (Z1, Z1 + LH))).union(caja((X0 - 170, X0 + 170), (-170, -152), (ZC - 92.5, ZC + 92.5)))
    R['Reductor'] = hueco(k.union(cx(150, (X0 - 210, X0 - 100), 150, ZC)))
    R['Motor'] = cx(250, (X0 - 226, X0 - 210), 150, ZC).union(cx(223, (X0 - 623, X0 - 226), 150, ZC)).union(caja((X0 - 420, X0 - 290), (250, 340), (ZC - 60, ZC + 60)))
    apoyo(-170., 18, (120, -120), (-72.5, 72.5), 92.5, ZC, 60.)
else:
    import numpy as np
    V, F = c.MOTOR['v'].astype(float), c.MOTOR['f']; r_ = np.hypot(V[:, 0] - X0, V[:, 1]); F = F[(V[F][:, :, 2] > 927).all(1) & ~((V[F][:, :, 2] < 947) & (r_[F] > 150)).any(1)]                  # sin el disco de la brida
    V = np.c_[X0 - V[:, 1], V[:, 0] - X0, V[:, 2] - 58]; MALLA = (V, F)                                   # acostado: la oreja mira al centro del carro
    XA, ZA = X0 - 278., 923.                                      # agujero Ø22 de la oreja, medido en el DXF; oreja de 25 de espesor
    R['Repisa'] = caja((XA - 70, XA + 38), (34, 53), (858, ZA + 45)).cut(vy(21, (33, 54), XA, ZA))
    R['Tacos de goma'] = vy(73, (12.5, 34), XA, ZA).union(vy(73, (-34, -12.5), XA, ZA)).cut(vy(21, (-35, 35), XA, ZA))
    R['Perno M20 del apoyo'] = vy(20, (-60, 66), XA, ZA).union(vy(70, (-42, -34), XA, ZA)).union(vy(33, (-55, -42), XA, ZA)).union(vy(33, (53, 66), XA, ZA))
sh = {k: [v.val()] for k, v in {**R, **via}.items()}
RUE = [k for k in sh if k in ('Rueda', 'Eje', 'Chaveta de la rueda', 'Seeger', 'Separador interior', 'Tapa interior', 'Tapa exterior', 'Reten del reductor') or k.startswith(('Caja ', 'Rodamiento', 'Reten rueda'))]
MOT = [k for k in ('Reductor', 'Motor', 'Placa de apoyo', 'Bulones de las patas', 'Chaveta del reductor', 'Tornillo M16 de la punta') if k in sh]
def toca(dx, dy, piezas):                                         # malla del F2T3 contra piezas
    n = {}; P0 = np.vstack([V[np.unique(F)], V[F].mean(1)]) + [dx, dy, 0]
    for k in piezas:
        for s_ in sh[k]:
            b = s_.BoundingBox(); P = P0[((P0 > [b.xmin + .5, b.ymin + .5, b.zmin + .5]) & (P0 < [b.xmax - .5, b.ymax - .5, b.zmax - .5])).all(1)]
            q = sum(s_.isInside(cq.Vector(*map(float, p)), .3) for p in P[::max(1, len(P) // 200)])
            if q: n[k] = n.get(k, 0) + q
    return n
if __name__ == '__main__':
    print(OP, 'interferencias', {(a, b): round(v) for a, b in itertools.combinations(sh, 2) if (v := sum(vol(p, q) for p in sh[a] for q in sh[b])) > 50})
    FIJ = [k for k in sh if k not in RUE + MOT + ['Puerta de punta', 'Bulones de la puerta', 'Barrevias', 'Tacos de goma', 'Perno M20 del apoyo'] and 'M12' not in k and 'M8' not in k and k not in via]
    for grupo, n in ((RUE, 'rueda sola'), (RUE + MOT, 'rueda con el reductor')):     # el cajón sube 3 mm; el conjunto rueda sobre el riel
        print(n, {(k, f) for dx in range(10, 480, 15) for k in grupo for f in FIJ if sum(vol(p.translate((dx, -3, 0)), q) for p in sh[k] for q in sh[f]) > 1} or 'sale libre')
    if MALLA: print('malla del F2T3 dentro de piezas', toca(0, 0, [k for k in sh if k not in MOT + ['Eje']]), '| al salir', {k for dx in range(20, 480, 40) for k in toca(dx, -3, FIJ)} or 'libre')
    print('sobresale de la pared', round(max([sh['Tornillo M16 de la punta'][0].BoundingBox().zmax] + [sh[k][0].BoundingBox().zmax for k in MOT] + ([float(V[np.unique(F)][:, 2].max())] if MALLA else [])) - 842), 'mm')
    asm = cq.Assembly()
    for k, v in sh.items(): asm.add(cq.Workplane(obj=v[0]), name=k.replace(' ', '_'))
    asm.save(str(OUT / f'cabezal-testera-{OP}-concepto.step'))
