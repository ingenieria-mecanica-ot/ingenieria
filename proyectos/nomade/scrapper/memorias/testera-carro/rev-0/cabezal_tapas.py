"""Cabezal embutido: cajón cerrado con un agujero redondo por pared, alojamiento torneado y tapa plana, como FORVIS y GH. Eje escalonado según Shigley 11.ª, 7-3 y 11-12:
el rodamiento de la punta es fijo y el del lado del motor flota. La rueda entra por la punta (tapa de cabecera con 4 bulones) y el eje, por el agujero del lado del motor.
Parte de cabezal_opciones.py (mismo cajón y KL2). CONCEPTO; KL2 esquemático. Uso: python3 cabezal_tapas.py <brep> <salida> kl2"""
import itertools
from math import cos, sin, radians
import cabezal_opciones as o
from cabezal_opciones import caja, cil, cq, vol, R, X0, X1, OUT, sh, vy, cx, OP
BASE = {k: v for k, v in sh.items()}
FUERA = ('Caja ', 'Rodamiento', 'Reten', 'Tapa int', 'Tapa ext', 'Tornillos M8', 'Bulones M12', 'Seeger', 'Separador', 'Eje', 'Chaveta', 'Tornillo M16', 'Reductor', 'Motor', 'Placa de apoyo', 'Bulones de las patas', 'Repisa', 'Tacos de goma', 'Perno M20 del apoyo', 'Lateral', 'Alma')
for k in [k for k in sh if k.startswith(FUERA)] + ['Rueda']: del sh[k]
N = {}
N['Tacos roscados de la puerta'] = caja((1410, X1), (-105, -78), (683.3, 693.3)).union(caja((1410, X1), (-105, -78), (809.9, 819.9))).union(caja((1410, X1), (118, 138), (683.3, 819.9)))
d = caja((X1, X1 + 19.05), (-105, 144.35), (662, 842)).cut(caja((X1 - 1, X1 + 20), (-106, -95), (700, 800))); w = None      # tapa de cabecera: 4 bulones M10
for z, y in ((684, -91), (819, -91), (700, 128), (800, 128)):
    q = cq.Workplane('YZ').circle(5).extrude(44).translate((X1 - 25, y, z)).union(cq.Workplane('YZ').circle(8.5).extrude(6.4).translate((X1 + 19.05, y, z)))
    d = d.cut(cq.Workplane('YZ').circle(5.5).extrude(30).translate((X1 - 5, y, z))); w = q if w is None else w.union(q)
N['Puerta de punta'], N['Bulones de la puerta'] = d, w
R_B, LI, LE = 93., (670.6, 683.3), (819.9, 832.6)               # radio de los M12; paredes de 12.7
ANG = range(0, 360, 60); polo = lambda a: (X0 + R_B * cos(radians(a)), R_B * sin(radians(a)))
def agujeros(w, z, d, angs=ANG):
    for a in angs: w = w.cut(cil(d, z, *polo(a)))
    return w
# --- eje: 75 (rodamiento fijo + casquillo) | 80 (rueda) | collar 100 | 85 (resalte del rodamiento y pista del retén) | 75 (rodamiento flotante) | 60 (casquillo del reductor) | 50 (reductor)
Z1, LH = 878., o.LH; ZC = Z1 + LH / 2
CH_R = o.c.redonda(22, (31, 45), (722, 778)); CH_A = caja((X0 - 7, X0 + 7), (19.5, 28.5), (Z1 + LH - 85, Z1 + LH - 10))      # largos menores que 1.5 d (Shigley 7-7)
e = cil(75, (657.2, 717)).union(cil(80, (717, 785))).union(cil(100, (785, 792))).union(cil(85, (792, 809))).union(cil(75, (809, 839))).union(cil(60, (839, Z1 - 2))).union(cil(50, (Z1 - 2, Z1 + LH - 10)))
SEE = cil(82, (662.6, 665.1)).cut(cil(72, (662, 666)))
N['Eje'] = e.cut(cil(80, (662.5, 665.2)).cut(cil(72, (662, 666)))).cut(cil(14, (Z1 + LH - 50, Z1 + LH))).cut(cil(14, (657, 692))).cut(CH_R).cut(CH_A)      # M16 en las dos puntas: la interior, para el extractor
N['Chaveta de la rueda'], N['Chaveta del reductor'], N['Seeger 75'] = CH_R, CH_A, SEE
N['Rueda'] = R['Rueda'].cut(caja((X0 - 11, X0 + 11), (0, 45.4), (690, 810))).cut(cil(131, (690, 715))).cut(cil(131, (785, 810)))      # cubo de 70
for a in (45, 135, 225, 315): N['Rueda'] = N['Rueda'].cut(cil(8.5, (714, 735), X0 + 52.5 * cos(radians(a)), 52.5 * sin(radians(a))))      # 4 M10: el extractor tira de la rueda y empuja el eje, sin cargar el cajón
N['Casquillo'] = cil(85, (696.2, 715)).cut(cil(75, (690, 720)))
N['Casquillo del reductor'] = cil(85, (840, Z1)).cut(cil(60, (830, 880)))
N['Tornillo M16 del reductor'] = cil(70, (Z1 + LH, Z1 + LH + 8)).union(cil(16, (Z1 + LH - 42, Z1 + LH + 8))).union(cil(24, (Z1 + LH + 8, Z1 + LH + 18)))
# --- alojamiento igual en los dos lados: brida de 12 y espiga embutida; b = cara interior del rodamiento, f = cara exterior, s6 = fin del centrado de la tapa
def conjunto(n, s, p, b, f, t6):
    zz = lambda a, c: tuple(sorted((p + s * a, p + s * c)))
    N['Caja ' + n] = agujeros(cil(206, zz(0, 12)).union(cil(160, zz(-37.6, 0))).cut(cil(130, zz(-25.6, 20))).cut(cil(118, zz(-28.6, 0))).cut(cil(110, zz(-40, 0))), zz(0, 12), 13.5)
    N['Rodamiento 22215 ' + n] = cil(130, zz(b, f)).cut(cil(75, zz(-40, 40)))
    N['Reten rueda ' + n] = cil(110, zz(-37.6, -28.6)).cut(cil(85, zz(-50, 40)))
    t = cil(206, zz(12, 24)).union(cil(129.8, zz(t6, 12))).cut(cil(118, zz(0, 16 if s < 0 else 14)))
    if s > 0: t = t.cut(cil(87, zz(0, 40))).cut(cil(110, zz(15, 25))); N['Reten del reductor'] = cil(110, zz(15, 24)).cut(cil(85, zz(0, 40)))
    N['Tapa ' + n] = agujeros(t, zz(12, 24), 13.5)
    q = None
    for a in ANG: w = cil(12, zz(-12, 24), *polo(a)).union(cil(19, zz(24, 31.5), *polo(a))); q = w if q is None else q.union(w)
    N['Bulones M12 ' + n] = q
conjunto('interior', -1, LI[0], -25.6, 5.4, 5.4); conjunto('exterior', 1, LE[1], -23.6, 7.4, 9.4)
def lateral(z): return agujeros(caja((1072.4, X1), (-105, 138), z).cut(cil(160, z)), z, 10.2)
N['Lateral interior'] = lateral(LI); N['Lateral exterior'] = lateral(LE)
def alma(z): return caja((700, X1), (-82, 138), z).cut(cil(220, z))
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
N['Bulones M16 de la planchuela'] = bul(XP, 28).union(bul(XA, 19))
sh.update({k_: [v.val()] for k_, v in N.items()})
MOT = ['Reductor', 'Motor']                                          # antes se saca el tornillo M16 de la punta
CAR = [k_ for k_ in N if k_.startswith(('Eje', 'Chaveta', 'Caja ext', 'Rodamiento 22215 ext', 'Reten rueda ext', 'Reten del r', 'Tapa ext', 'Casquillo del r'))]      # cartucho del eje: sale hacia el motor
INT = [k_ for k_ in N if k_ != 'Casquillo del reductor' and k_.startswith(('Caja int', 'Rodamiento 22215 int', 'Reten rueda int', 'Tapa int', 'Seeger', 'Casquillo'))]      # lado interior: sale antes, hacia adentro
if __name__ == '__main__':
    print('interferencias', {(a, b): round(v) for a, b in itertools.combinations(sh, 2) if (v := sum(vol(p, q) for p in sh[a] for q in sh[b])) > 50})
    FIJ = [q for q in sh if q.startswith(('Alma', 'Lateral', 'Tapa sup', 'Tacos ros', 'Barra', 'HEB'))]
    def pasa(t, mov, fijas, d): print(t, {(q, w) for v in d for q in mov for w in fijas if sum(vol(p.translate(v), r) for p in sh[q] for r in sh[w]) > 1} or 'sale libre')
    pasa('1 reductor, hacia afuera:', MOT, FIJ + CAR + INT + ['Rueda'], [(0, 0, z) for z in range(5, 230, 25)])
    pasa('2 alojamiento interior, hacia adentro:', INT, FIJ + ['Rueda'], [(0, 0, -z) for z in range(3, 60, 6)])
    pasa('3 eje con alojamiento exterior, hacia afuera:', CAR, FIJ + ['Rueda'], [(0, 0, z) for z in range(3, 240, 12)])
    pasa('4 rueda, por la punta:', ['Rueda'], FIJ, [(x, 0, 0) for x in range(5, 330, 20)])
    print('sobresale de la pared', round(sh['Tornillo M16 del reductor'][0].BoundingBox().zmax - LE[1]), 'mm; eje', round(sh['Eje'][0].Volume() * 7.85e-6, 1), 'kg; rueda', round(sh['Rueda'][0].Volume() * 7.85e-6, 1), 'kg')
    a = cq.Assembly()
    for k_, v in sh.items():
        for i, q in enumerate(v): a.add(q, name=f'{k_} {i}')
    a.save(str(OUT / 'cabezal-testera-alojamientos-embutidos-concepto.step'))
