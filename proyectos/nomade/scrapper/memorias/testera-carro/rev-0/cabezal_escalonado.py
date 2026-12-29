"""Cabezal con eje propio escalonado, según Shigley 11.ª, 7-3 y 11-12. Cada resalte cumple una función:
rueda entre rodamientos; un solo apriete (placa de la punta) fija rodamiento, casquillo y rueda contra el collar; el rodamiento de la punta
toma el empuje en los dos sentidos y el del lado del motor flota; diámetros que bajan desde el collar hacia las dos puntas.
Parte de cabezal_macizo.py (mismos cajón, KL2 y planchuela). CONCEPTO; KL2 esquemático. Uso: python3 cabezal_escalonado.py <brep> <salida> kl2"""
import itertools
from math import cos, sin, radians
import cabezal_opciones as o
from cabezal_opciones import caja, cil, cq, vol, R, X0, X1, OUT, sh, vy, cx, OP
BASE = {k: v for k, v in sh.items()}
FUERA = ('Caja ', 'Rodamiento', 'Reten', 'Tapa int', 'Tapa ext', 'Tornillos M8', 'Bulones M12', 'Seeger', 'Separador', 'Eje', 'Chaveta', 'Tornillo M16', 'Reductor', 'Motor', 'Placa de apoyo', 'Bulones de las patas', 'Repisa', 'Tacos de goma', 'Perno M20 del apoyo', 'Lateral', 'Alma')
for k in [k for k in sh if k.startswith(FUERA)] + ['Rueda']: del sh[k]
sh['Tacos roscados de la puerta'] = [R['Tacos roscados de la puerta'].cut(caja((1400, X1 + 1), (-84, -70), (680, 820))).val()]
N = {}
R_B, PL = 93., 78.                                                  # radio de los M12 y planos de la caja (ranura de 156)
ANG = (75, 127, 180, 233, 285); A8 = (101, 153, 207, 259); polo = lambda a: (X0 + R_B * cos(radians(a)), R_B * sin(radians(a)))
def agujeros(w, z, d, angs=ANG):
    for a in angs: w = w.cut(cil(d, z, *polo(a)))
    return w
def bisel(d, z, s, c=2.):                                           # quita un chaflán c x 45° en la punta de un cilindro
    k = cq.Workplane('XY').circle(d / 2 + 1).circle(d / 2 - c).extrude(c).translate((X0, 0, z if s > 0 else z - c))
    cono = cq.Workplane('XY').circle(d / 2 - c).workplane(offset=c).circle(d / 2).loft().translate((X0, 0, z)) if s > 0 else cq.Workplane('XY').circle(d / 2).workplane(offset=c).circle(d / 2 - c).loft().translate((X0, 0, z - c))
    return k.cut(cono)
# --- eje: 75 (rodamiento fijo + casquillo) | 80 (rueda) | collar 100 | 85 (resalte del rodamiento y pista del retén) | 75 (rodamiento flotante) | 60 (casquillo del reductor) | 50 (reductor)
Z1, LH = o.Z1, o.LH; ZC = Z1 + LH / 2
CH_R = o.c.redonda(22, (31, 45), (715, 785)); CH_A = caja((X0 - 7, X0 + 7), (19.5, 28.5), (Z1 + LH - 85, Z1 + LH - 10))      # largos menores que 1.5 d (Shigley 7-7)
e = cil(75, (656.5, 710)).union(cil(80, (710, 792.5))).union(cil(100, (792.5, 799.5))).union(cil(85, (799.5, 816.7))).union(cil(75, (816.7, 846.7))).union(cil(60, (846.7, Z1 - 2))).union(cil(50, (Z1 - 2, Z1 + LH - 10)))
e = e.cut(bisel(75, 656.5, 1)).cut(bisel(50, Z1 + LH - 10, -1)).cut(cil(14, (Z1 + LH - 50, Z1 + LH)))
for a in (30, 150, 270): e = e.cut(cil(10, (636, 682), X0 + 24 * cos(radians(a)), 24 * sin(radians(a))))
N['Eje'] = e.cut(CH_R).cut(CH_A)
N['Chaveta de la rueda'], N['Chaveta del reductor'] = CH_R, CH_A
N['Rueda'] = R['Rueda'].cut(caja((X0 - 11, X0 + 11), (0, 45.4), (690, 810)))
N['Casquillo'] = cil(85, (686.5, 707.5)).cut(cil(75, (680, 710)))
N['Casquillo del reductor'] = cil(85, (847.7, Z1)).cut(cil(60, (840, 880)))      # el M16 aprieta reductor, casquillo y aro interior contra el resalte de 85
pl = cil(86, (639.5, 655.5)); t = None
for a in (30, 150, 270):
    x, y = X0 + 24 * cos(radians(a)), 24 * sin(radians(a)); pl = pl.cut(cil(11, (630, 660), x, y))
    q = cil(10, (639.5, 677), x, y).union(cil(16, (629.5, 639.5), x, y)); t = q if t is None else t.union(q)
N['Placa de la punta'], N['Tornillos M10 de la placa'] = pl, t
N['Tornillo M16 del reductor'] = cil(70, (Z1 + LH, Z1 + LH + 8)).union(cil(16, (Z1 + LH - 42, Z1 + LH + 8))).union(cil(24, (Z1 + LH + 8, Z1 + LH + 18)))
# --- cajas: fija (interior), aro exterior apretado entre resalte y tapa; flotante (exterior), 2 mm libres de cada lado
def conjunto(n, s, p, j):
    zz = lambda a, b: tuple(sorted((p + s * a, p + s * b)))
    c = cil(206, zz(0, 14)).union(cil(159.6, zz(-29.9, 0))).cut(cil(130, zz(-15.9 - j, 20))).cut(cil(118, zz(-20.9, 0))).cut(cil(110, zz(-40, 0)))
    for y in ((PL, 85), (-85, -PL)): c = c.cut(caja((X0 - 90, X0 + 90), y, zz(-31, 0)))
    N['Caja ' + n] = agujeros(agujeros(c, zz(0, 14), 13.5), zz(2, 14), 8, A8)
    N['Rodamiento 22215 ' + n] = cil(130, zz(-15.9, 15.1)).cut(cil(75, zz(-40, 40)))
    N['Reten rueda ' + n] = cil(110, zz(-29.9, -20.9)).cut(cil(85, zz(-40, 40)))
    t = cil(206, zz(14, 30)).cut(cil(130.4, zz(13, 15.1 + j)))
    if s > 0: t = t.cut(cil(118, zz(13, 18))).cut(cil(87, zz(0, 40))).cut(cil(110, zz(20, 30))); N['Reten del reductor'] = cil(110, zz(20, 29)).cut(cil(85, zz(0, 40)))
    else: t = t.union(cil(140, zz(30, 48))).cut(cil(118, zz(13, 44)))
    N['Tapa ' + n] = agujeros(agujeros(t, zz(14, 30), 13.5), zz(14, 30), 9, A8)
    b = None
    for a in A8: q = cil(8, zz(3, 30), *polo(a)).union(cil(13, zz(30, 38), *polo(a))); b = q if b is None else b.union(q)
    N['Tornillos M8 tapa ' + n] = b                                     # unen tapa y caja: el cartucho sale cerrado al sacar los M12
    b = None
    for a in ANG: q = cil(12, zz(-12, 30), *polo(a)).union(cil(19, zz(30, 37.5), *polo(a))); b = q if b is None else b.union(q)
    N['Bulones M12 ' + n] = b
conjunto('interior', -1, 670.6, 0.); conjunto('exterior', 1, 832.6, 2.)
def ran(z): return cil(160, z).union(cil(160, z, X0, -5)).union(caja((X0, X1 + 1), (-83, PL), z)).intersect(caja((X0 - 90, X1 + 1), (-83, PL), z))
def lateral(z): return agujeros(caja((1072.4, X1), (-105, 138), z).cut(ran(z)), z, 10.2)
N['Lateral interior'] = lateral((670.6, 683.3)); N['Lateral exterior'] = lateral((816.7, 832.6))
def alma(z): return caja((700, X1), (-82, 138), z).cut(cil(220, z)).cut(caja((X0, X1 + 1), (-110, 110), z))
N['Alma interior'] = alma((666, 670.6)); N['Alma exterior'] = alma((832.6, 837.4))
for x, y in itertools.product((830, 990), (-45, 85)): N['Alma exterior'] = N['Alma exterior'].cut(cil(20, (830, 840), x, y))
# --- KL2 de eje hueco y planchuela abulonada
XP, ZP, XA = X0 - 110, ZC - 82.5, X0 - 350.
k = caja((X0 - 278, X0 + 112), (-150, 108), (ZC - 78, ZC + 78)).union(caja((X0 - 136, X0 + 82), (-180, -155), (ZC - 100, ZC + 100))).union(caja((X0 + 87, X0 + 112), (-180, 108), (ZC - 100, ZC + 100)))
N['Reductor'] = o.hueco(k.union(cil(150, (ZC - 100, ZC + 100))).union(cil(70, (Z1, Z1 + LH)))).cut(vy(18, (-181, -154), XP, ZP))
N['Motor'] = cx(200, (X0 - 310, X0 - 278), -21.5, ZC).union(cx(178, (X0 - 600, X0 - 310), -21.5, ZC)).union(cx(190, (X0 - 649, X0 - 600), -21.5, ZC)).union(caja((X0 - 460, X0 - 340), (60, 133), (ZC - 55, ZC + 55)))
Y0, T, SP = -180., 12.7, 25.
N['Planchuela'] = caja((XA - 35, XP + 35), (Y0 - T, Y0), (ZP - SP, ZP + SP)).cut(vy(18, (Y0 - 20, Y0 + 1), XP, ZP)).cut(vy(18, (Y0 - 20, Y0 + 1), XA, ZP))
N['Oreja de la planchuela'] = caja((XA - 60, XA + 60), (Y0, Y0 + 19), (858, ZP + SP)).cut(vy(18, (Y0 - 1, Y0 + 20), XA, ZP)).cut(caja((XA - 61, XA + 61), (Y0 - 1, Y0 + 1), (857, 866)))
bul = lambda x, e: vy(16, (Y0 - T - 13, Y0 + e + 16), x, ZP).union(vy(26, (Y0 - T - 13, Y0 - T), x, ZP)).union(vy(26, (Y0 + e, Y0 + e + 14), x, ZP))
N['Bulones M16 de la planchuela'] = bul(XP, 25).union(bul(XA, 19))
sh.update({k_: [v.val()] for k_, v in N.items()})
MOT = ['Reductor', 'Motor']                                          # antes se saca el tornillo M16 de la punta
CAR = [k_ for k_ in N if k_.startswith(('Eje', 'Rueda', 'Chaveta', 'Casquillo', 'Placa de la p', 'Tornillos M10', 'Tornillos M8', 'Caja', 'Rodam', 'Reten', 'Tapa '))]      # cartucho que sale entero por la punta
if __name__ == '__main__':
    print('interferencias', {(a, b): round(v) for a, b in itertools.combinations(sh, 2) if (v := sum(vol(p, q) for p in sh[a] for q in sh[b])) > 50})
    FIJ = [q for q in sh if q not in CAR + MOT + ['Puerta de punta', 'Bulones de la puerta', 'Barrevias', 'Planchuela', 'Bulones M16 de la planchuela', 'Bulones M12 interior', 'Bulones M12 exterior', 'Tornillo M16 del reductor'] and q not in o.via]
    print('cartucho completo, por la punta:', {(q, f) for dx in range(10, 480, 15) for q in CAR for f in FIJ if sum(vol(p.translate((dx, -3, 0)), t) for p in sh[q] for t in sh[f]) > 1} or 'sale libre')
    print('reductor, hacia afuera:', {(q, f) for dz in range(5, 230, 15) for q in MOT for f in FIJ + CAR if sum(vol(p.translate((0, 0, dz)), t) for p in sh[q] for t in sh[f]) > 1} or 'sale libre')
    print('sobresale de la pared', round(sh['Tornillo M16 del reductor'][0].BoundingBox().zmax - 842), 'mm; eje', round(sh['Eje'][0].Volume() * 7.85e-6, 1), 'kg; rueda', round(sh['Rueda'][0].Volume() * 7.85e-6, 1), 'kg')
    a = cq.Assembly()
    for k_, v in sh.items():
        for i, q in enumerate(v): a.add(q, name=f'{k_} {i}')
    a.save(str(OUT / 'cabezal-testera-eje-escalonado-concepto.step'))
