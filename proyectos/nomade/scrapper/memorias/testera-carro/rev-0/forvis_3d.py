"""Los dos casos con partes de FORVIS, esquemáticos, a escala. Uso: python3 -B forvis_3d.py <salida>
Medidas del cabezal Ø200 interpoladas entre Ø160 y Ø250 (S-CR44); viga nuestra y patas del carro, del CAD V8. y = 0 en el eje de la rueda; x a lo largo del riel; z = 750 el centro del riel."""
import sys, pickle
import numpy as np, cadquery as cq
from numeros_forvis import TAB
t = TAB[200]; XJ = 1250 + t['vuelo'] - t['G']; B = t['B']; Y0 = -85.; YT = Y0 + t['D']           # apoyo inferior a 15 mm del riel
caja = lambda x, y, z: cq.Workplane('XY').box(x[1] - x[0], y[1] - y[0], z[1] - z[0]).translate(((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2))
cil = lambda d, z, x, y=0: cq.Workplane('XY').circle(d / 2).extrude(z[1] - z[0]).translate((x, y, z[0]))
def cabezal(s, motor):
    P = {}; x = lambda a, b: tuple(sorted((s * a, s * b))); xe = 1250 + t['vuelo'] - 40
    c = caja(x(XJ, xe), (Y0, YT), (750 - 90, 750 + 90)).cut(caja(x(XJ + 16, xe - 16), (Y0 - 1, YT - 12), (750 - 78, 750 + 78)))
    c = c.union(caja(x(XJ, XJ + 19), (Y0, YT), (750 - B, 750 + B))).union(caja(x(xe - 16, xe), (Y0, YT), (750 - B, 750 + B)))
    for a in (-1, 1): c = c.union(cil(170, tuple(sorted((750 + a * 90, 750 + a * 125))), s * 1250))
    P['Cabezal FORVIS'] = c; P['Rueda'] = cil(200, (720, 780), s * 1250).union(cil(230, (706, 720), s * 1250)).union(cil(230, (780, 794), s * 1250)); P['Paragolpes'] = caja(x(xe, xe + 40), (-10, 70), (710, 790))
    if motor:
        z = 750 + t['C']; P['Motorreductor FORVIS'] = caja((s * 1250 - 90, s * 1250 + 90), (-90, 260), (885, 1050)).union(cil(180, (1050, z), s * 1250, 160))
    return P
def carro(top, xd):
    P = {}
    for s in (-1, 1):
        for n, xc, l in (('columna', 612.5, 220.), ('diagonal', xd, 220.)):
            P[f'Brida {n} {s}'] = caja((s * xc - l / 2, s * xc + l / 2), (top, top + 25), (668, 832))
        P[f'Columna {s}'] = caja((s * 612.5 - 40, s * 612.5 + 40), (top + 25, top + 330), (710, 790))
        d = cq.Workplane('XY').box(80, 420, 80).rotate((0, 0, 0), (0, 0, 1), s * 32).translate((s * (xd - 105), top + 25 + 175, 750)); P[f'Diagonal {s}'] = d
    return P
RIEL = {'Barra 57': caja((-1550, 1550), (-157, -100), (721.4, 778.6)), 'HEB 120': caja((-1550, 1550), (-277, -266), (690, 810)).union(caja((-1550, 1550), (-168, -157), (690, 810))).union(caja((-1550, 1550), (-277, -157), (746.7, 753.3)))}
def caso(n):
    P = dict(RIEL)
    for s in (-1, 1): P.update({f'{k} {s}': v for k, v in cabezal(s, True).items()})
    if n == 1:
        P['Viga FORVIS'] = caja((-XJ, XJ), (Y0, YT), (660, 840)); P.update(carro(YT + 28.6, 970))
        for s in (-1, 1):
            for x in (612.5, 970): P[f'Placa {x} {s}'] = caja((s * x - 110, s * x + 110), (YT, YT + 28.6), (668, 832))
    else:
        P['Viga nuestra'] = caja((-XJ + 19, XJ - 19), (-87, 144.35), (662, 842)); P.update(carro(172.9, 970))
        for s in (-1, 1):
            P[f'Placa frontal {s}'] = caja(tuple(sorted((s * (XJ - 19), s * XJ))), (Y0, YT), (750 - B, 750 + B))
            for x in (612.5, 970): P[f'Placa {x} {s}'] = caja((s * x - 110, s * x + 110), (144.35, 172.9), (668, 832))
            for y in (Y0 + 35, Y0 + 75, YT - 75, YT - 35):
                for z in (750 - B + 25, 750 + B - 25): P[f'Bulon {s} {y} {z}'] = cq.Workplane('YZ').circle(12).extrude(16).translate((s * (XJ - 19) - (16 if s > 0 else 0), y, z))
    return P
def malla(w): V, F = w.val().tessellate(.5, .3) if w.solids().size() == 1 else cq.Compound.makeCompound(w.solids().vals()).tessellate(.5, .3); return np.array([p.toTuple() for p in V]), np.array(F)
if __name__ == '__main__':
    C = {n: caso(n) for n in (1, 2)}; pickle.dump({n: {k: malla(v) for k, v in p.items()} for n, p in C.items()}, open(sys.argv[1] + '/forvis.pkl', 'wb'))
    for n, p in C.items():
        a = cq.Assembly()
        for k, v in p.items(): a.add(v, name=k.replace('.', '_'))
        a.save(f'{sys.argv[1]}/testera-forvis-caso-{n}-esquematica.step')
    print('junta', XJ, 'tope cabezal', YT + 100)
