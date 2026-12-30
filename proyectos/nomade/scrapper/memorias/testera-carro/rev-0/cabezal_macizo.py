"""Cabezal con el eje macizo del reductor clavado en la rueda. Parte de cabezal_opciones.py (KL2). CONCEPTO; KL2 ESQUEMÁTICO (catálogo 723, pág. 38).
Rueda y cubo de una pieza; rodamientos 22216 sobre el cubo; el KL2 de eje macizo Ø50 x 100 entra en el cubo con su chaveta.
Reacción al giro: planchuela horizontal de acero con un bulón en cada punta, sin goma.
Uso: python3 cabezal_macizo.py <carpeta de .brep> <salida> kl2"""
import itertools
from math import cos, sin, radians
import cabezal_opciones as o
from cabezal_opciones import caja, cil, cq, vol, R, X0, X1, OUT, sh, vy, cx
for k in [k for k in sh if k.startswith(('Caja ', 'Rodamiento', 'Reten', 'Tapa int', 'Tapa ext', 'Tornillos M8', 'Bulones M12')) or 'M12' in k or k in (
        'Rueda', 'Eje', 'Chaveta de la rueda', 'Chaveta del reductor', 'Seeger', 'Separador interior', 'Tornillo M16 de la punta', 'Reductor', 'Motor', 'Placa de apoyo',
        'Bulones de las patas', 'Repisa', 'Tacos de goma', 'Perno M20 del apoyo', 'Lateral interior', 'Lateral exterior', 'Alma interior', 'Alma exterior', 'Puerta de punta', 'Bulones de la puerta', 'Tacos roscados de la puerta')]: del sh[k]
N = {}
R_B, PL, YB, SR = 98., 83., -112., 88.                              # radio de bulones, plano de la caja, borde inferior de la pared, ranura abajo
ANG = (75, 127, 180, 233, 285); polo = lambda a: (X0 + R_B * cos(radians(a)), R_B * sin(radians(a)))
def agujeros(w, z, d, angs=ANG):
    for a in angs: w = w.cut(cil(d, z, *polo(a)))
    return w
ZS, ZC = 866., 974.                                                # hombro del eje macizo y centro del KL2 (W2 = 108)
# rueda con cubo: la misma banda y pestañas de hoy
r = cil(200, (717.5, 782.5)).union(cil(228, (697.5, 717.5))).union(cil(228, (782.5, 802.5)))
for z in ((697.5, 722.5), (777.5, 802.5)): r = r.cut(cil(170, z).cut(cil(120, z)))
for z in ((697.5, 704.5), (795.5, 802.5)): r = r.cut(cil(176, z))
r = r.union(cil(90, (687.5, 815.7))).union(cil(80, (654, 687.5))).union(cil(80, (815.7, 850))).union(cil(75, (850, 863.6)))
CH = o.c.redonda(14, (19.5, 28.8), (771, 861))
N['Rueda con cubo'] = r.cut(cil(50, (765, 864))).cut(cil(17.5, (730, 770))).cut(cil(34, (653, 735))).cut(caja((X0 - 7, X0 + 7), (0, 28.8), (765, 864)))
N['Chaveta del reductor'] = o.c.redonda(14, (19.5, 28.5), (771, 861))
N['Tornillo M16 de la punta'] = cil(16, (725, 800)).union(cil(24, (715, 725))).union(cil(30, (725, 735)).cut(cil(16, (725, 735))))
def conjunto(n, s, p):
    zz = lambda a, b: tuple(sorted((p + s * a, p + s * b)))
    c = cil(216, zz(0, 14)).union(cil(169.6, zz(-30.9, 0))).cut(cil(140, zz(-17.9, 20))).cut(cil(126, zz(-19.9, 0))).cut(cil(120, zz(-40, 0)))
    for y in ((PL, 90), (-90, -PL)): c = c.cut(caja((X0 - 90, X0 + 90), y, zz(-31, 0)))
    N['Caja ' + n] = agujeros(c, zz(0, 14), 13.5)
    N['Rodamiento 22216 ' + n] = cil(140, zz(-16.9, 16.1)).cut(cil(80, zz(-40, 40)))
    N['Reten rueda ' + n] = cil(120, zz(-30.9, -19.9)).cut(cil(90, zz(-40, 40)))
    t = cil(216, zz(14, 30)).cut(cil(140.4, zz(13, 16.6))).cut(cil(126, zz(13, 20)))
    if s > 0: t = t.cut(cil(77, zz(0, 40))).cut(cil(95, zz(20, 30))); N['Reten del reductor'] = cil(95, zz(20, 30)).cut(cil(75, zz(0, 40)))
    else: t = t.cut(cil(40, zz(0, 40))); N['Tapon'] = cil(40, zz(20, 30)).union(cil(56, zz(30, 34)))
    N['Tapa ' + n] = agujeros(t, zz(14, 30), 13.5)
    b = None
    for a in ANG: q = cil(12, zz(-12, 30), *polo(a)).union(cil(19, zz(30, 37.5), *polo(a))); b = q if b is None else b.union(q)
    N['Bulones M12 ' + n] = b
conjunto('interior', -1, 670.6); conjunto('exterior', 1, 832.6)
def ran(z): return cil(170, z).union(cil(170, z, X0, -5)).union(caja((X0, X1 + 1), (-SR, PL), z)).intersect(caja((X0 - 90, X1 + 1), (-SR, PL), z))
def lateral(z): return agujeros(caja((1072.4, X1), (YB, 138), z).cut(ran(z)), z, 10.2)
N['Lateral interior'] = lateral((670.6, 689.65)); N['Lateral exterior'] = lateral((813.55, 832.6))   # 19,05 (3/4″): la ranura es más alta
def alma(z): return caja((700, X1), (-82, 138), z).cut(cil(226, z)).cut(caja((X0, X1 + 1), (-113, 113), z))
N['Alma interior'] = alma((666, 670.6)); N['Alma exterior'] = alma((832.6, 837.4))
for x, y in itertools.product((830, 990), (-45, 85)): N['Alma exterior'] = N['Alma exterior'].cut(cil(20, (830, 840), x, y))
N['Tacos roscados de la puerta'] = caja((1410, X1), (112, 138), (689.65, 813.55))   # arriba; abajo se rosca en el espesor de la pared
p = caja((X1, X1 + 19.05), (YB, 144.35), (662, 842)).cut(caja((X1 - 1, X1 + 20), (YB - 1, -95), (700, 800))); b = None
for z, y in ((680.1, -100), (823.1, -100), (700, 125), (800, 125)):
    p = p.cut(cq.Workplane('YZ').circle(5).extrude(30).translate((X1 - 5, y, z))); h = cq.Workplane('YZ').circle(5).extrude(44).translate((X1 - 25, y, z)); b = h if b is None else b.union(h)
N['Puerta de punta'], N['Bulones de la puerta'] = p, b
# KL2 de eje macizo
k = caja((X0 - 278, X0 + 112), (-150, 108), (ZC - 78, ZC + 78)).union(caja((X0 - 136, X0 + 82), (-180, -155), (ZC - 100, ZC + 100))).union(caja((X0 + 87, X0 + 112), (-180, 108), (ZC - 100, ZC + 100)))
k = k.union(cil(150, (ZC - 100, ZC + 112))).union(cil(70, (ZS, ZC - 90))).union(cil(50, (766, ZS))).cut(cil(14, (766, 802))).cut(N['Chaveta del reductor'])
XP, ZP, XA = X0 - 110, ZC - 82.5, X0 - 350.                        # pata usada y bulón del cajón
N['Reductor'] = k.cut(vy(18, (-181, -154), XP, ZP))
N['Motor'] = cx(200, (X0 - 310, X0 - 278), -21.5, ZC).union(cx(178, (X0 - 600, X0 - 310), -21.5, ZC)).union(cx(190, (X0 - 649, X0 - 600), -21.5, ZC)).union(caja((X0 - 460, X0 - 340), (60, 133), (ZC - 55, ZC + 55)))
# planchuela 50 x 12,7 bajo la pata y bajo la oreja soldada a la placa de la garra
Y0, T, SP = -180., 12.7, 25.
N['Planchuela'] = caja((XA - 35, XP + 35), (Y0 - T, Y0), (ZP - SP, ZP + SP)).cut(vy(18, (Y0 - 20, Y0 + 1), XP, ZP)).cut(vy(18, (Y0 - 20, Y0 + 1), XA, ZP))
N['Oreja de la planchuela'] = caja((XA - 60, XA + 60), (Y0, Y0 + 19), (858, ZP + SP)).cut(vy(18, (Y0 - 1, Y0 + 20), XA, ZP)).cut(caja((XA - 61, XA + 61), (Y0 - 1, Y0 + 1), (857, 866)))
bul = lambda x, e: vy(16, (Y0 - T - 13, Y0 + e + 16), x, ZP).union(vy(26, (Y0 - T - 13, Y0 - T), x, ZP)).union(vy(26, (Y0 + e, Y0 + e + 14), x, ZP))
N['Bulones M16 de la planchuela'] = bul(XP, 25).union(bul(XA, 19))
sh.update({k_: [v.val()] for k_, v in N.items()})
RUE = [k_ for k_ in N if k_.startswith(('Rueda', 'Caja', 'Rodam', 'Reten', 'Tapa ', 'Tapon', 'Tornillo M16'))]
MOT = ['Reductor', 'Motor', 'Chaveta del reductor']
if __name__ == '__main__':
    print('interferencias', {(a, b): round(v) for a, b in itertools.combinations(sh, 2) if (v := sum(vol(p, q) for p in sh[a] for q in sh[b])) > 50})
    FIJ = [q for q in sh if q not in RUE + MOT + ['Puerta de punta', 'Bulones de la puerta', 'Barrevias', 'Planchuela', 'Bulones M16 de la planchuela', 'Bulones M12 interior', 'Bulones M12 exterior'] and q not in o.via]
    sin_tor = [q for q in RUE if q != 'Tornillo M16 de la punta']
    print('rueda sola, por la punta:', {(q, f) for dx in range(10, 480, 15) for q in sin_tor for f in FIJ if sum(vol(p.translate((dx, -3, 0)), t) for p in sh[q] for t in sh[f]) > 1} or 'sale libre')
    print('reductor, hacia afuera:', {(q, f) for dz in range(5, 121, 5) for q in MOT for f in FIJ + sin_tor if sum(vol(p.translate((0, 0, dz)), t) for p in sh[q] for t in sh[f]) > 1} or 'sale libre')
    print('sobresale de la pared', round(max(sh[q][0].BoundingBox().zmax for q in MOT) - 842), 'mm; rueda con cubo', round(sh['Rueda con cubo'][0].Volume() * 7.85e-6, 1), 'kg')
    asm = cq.Assembly()
    for q, v in sh.items(): asm.add(cq.Workplane(obj=v[0]), name=q.replace(' ', '_'))
    asm.save(str(OUT / 'cabezal-testera-eje-macizo-concepto.step'))
