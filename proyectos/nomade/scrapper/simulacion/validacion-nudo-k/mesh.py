"""Tercer caso de control: nudo en K de tubos cuadrados de Ladendorf y otros (2024), doi 10.1016/j.prostr.2024.03.065, geometria 3 (tablas 1 y 2), medio modelo (z >= 0).
Cordon 100x100x6, diagonales 80x80x4 a 45 grados, luz 25; como en el trabajo, sin modelar los cordones de soldadura. x: largo, y: altura (0 = cara superior del cordon).
SUPUESTO: radios exteriores 2t e interiores t (EN 10219). Contorno de la cartela (variante 2) medido sobre la fig. 3 a escala: canto de 73, chaflan a 45 y borde que asoma 6 sobre la diagonal.
Uso: python mesh.py <conv|v2> <h fino> <H grueso> <salida.med> [factor de radio]"""
import sys, json
import gmsh, numpy as np

tipo, h, H, sal = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; FR = float(sys.argv[5]) if len(sys.argv) > 5 else 2.0
B0, T0, B1, T1, G, LB, TB = 100., 6., 80., 4., 25., 450., 6.; X1 = G / 2 + B1 / 2 * 2 ** .5; r2 = 2 ** .5     # X1: eje de la diagonal en la cara del cordon
gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); o = gmsh.model.occ


def caja(b, t, l, x0, macizo=False):
    """tubo cuadrado de eje x, desde x0, centrado en el origen"""
    def cuerpo(b, r):
        v = o.addBox(x0, -b / 2, -b / 2, l, b, b); o.synchronize()
        c = [e[1] for e in gmsh.model.getBoundary([(3, v)], combined=False, recursive=False) for e in gmsh.model.getBoundary([e], oriented=False)]
        c = [e for e in set(c) if (lambda q: q[3] - q[0] > l - 1e-3)(gmsh.model.getBoundingBox(1, e))]; assert len(c) == 4; return o.fillet([v], c, [r])[0]
    a = cuerpo(b, FR * t)
    return a if macizo else o.cut([a], [cuerpo(b - 2 * t, (FR - 1) * t)])[0][0]


cordon = caja(B0, T0, 10 * B0, -5 * B0); o.translate([cordon], 0, -B0 / 2, 0); piezas = []
for sx in (-1, 1):
    d = caja(B1, T1, 5 * B1 + 90, -90.); lleno = caja(B0, T0, 10 * B0, -5 * B0, True); o.translate([lleno], 0, -B0 / 2, 0)
    abajo = (3, o.addBox(-300, -300, -100, 600, 300 - B0 / 2, 200))
    o.rotate([d], 0, 0, 0, 0, 0, 1, np.pi / 4 if sx > 0 else 3 * np.pi / 4); o.translate([d], sx * X1, 0, 0)
    c = o.cut([d], [lleno, abajo])[0]; c = [v for v in c if o.getCenterOfMass(*v)[1] > 0]; assert len(c) == 1; piezas += c
if tipo == 'v2':
    m = 6 * r2 - G / 2; yb = 10.; R = (yb - m) / (r2 - 1); xt = R / r2; yt = yb + R - R / r2      # borde superior: y = |x| + m, con arco de fondo en y = yb
    pt = 150.; xa = pt - m      # la esquina de arriba queda recortada a escuadra con la diagonal, por dentro del tubo
    der = [(LB / 2, 0), (LB / 2, 73), (LB / 2 - 13.2, 73 + 13.2), (xa + 25, pt - 25), (xa, pt), (xt, yt)]; izq = [(-a, b) for a, b in der[::-1]]
    P = [o.addPoint(a, b, -TB / 2) for a, b in der + izq]; n = len(der); L = [o.addLine(P[i], P[i + 1]) for i in range(n - 1)]
    L += [o.addCircleArc(P[n - 1], o.addPoint(0, yb + R, -TB / 2), P[n])] + [o.addLine(P[i], P[i + 1]) for i in range(n, 2 * n - 1)] + [o.addLine(P[-1], P[0])]
    piezas += [e for e in o.extrude([(2, o.addPlaneSurface([o.addCurveLoop(L)]))], 0, 0, TB) if e[0] == 3]
v = o.fuse([cordon], piezas)[0]; assert len(v) == 1, v
v = o.intersect(v, [(3, o.addBox(-900, -900, 0, 1800, 1800, 900))])[0]; assert len(v) == 1, v
o.synchronize(); VOL = o.getMass(*v[0]); u = np.array([1, 1, 0]) / r2


def caras(f):
    r = [s[1] for s in gmsh.model.getEntities(2) if f(np.array(o.getCenterOfMass(*s)), np.array(gmsh.model.getBoundingBox(*s)))]; assert r; return r


g = {'SIM_Z': caras(lambda c, b: abs(b[5]) < 1e-3), 'CI': caras(lambda c, b: b[3] < -5 * B0 + 1e-3), 'CD': caras(lambda c, b: b[0] > 5 * B0 - 1e-3),
     'DI': caras(lambda c, b: abs((c - [-X1, 0, 0]) @ (u * [-1, 1, 1]) - 5 * B1) < 1e-3), 'DD': caras(lambda c, b: abs((c - [X1, 0, 0]) @ u - 5 * B1) < 1e-3)}
for k, s in g.items(): gmsh.model.addPhysicalGroup(2, s, name=k)
gmsh.model.addPhysicalGroup(3, [v[0][1]], name='SOLIDO'); area = {k: sum(o.getMass(2, s) for s in g[k]) for k in g}
# nodos de referencia: fibras opuestas de cada extremo, en el plano de simetria
for k, (cx, cy, dx, dy, b) in {'CI': (-500, -50, 0, 1, B0), 'CD': (500, -50, 0, 1, B0), 'DI': (-X1 - 400 / r2, 400 / r2, 1 / r2, 1 / r2, B1), 'DD': (X1 + 400 / r2, 400 / r2, -1 / r2, 1 / r2, B1)}.items():
    for n, sg in (('A', 1), ('B', -1)):
        q = np.array([cx + sg * dx * b / 2, cy + sg * dy * b / 2, 0]); p = [e[1] for e in gmsh.model.getEntities(0) if np.linalg.norm(np.array(gmsh.model.getValue(0, e[1], [])) - q) < 1e-3]; assert len(p) == 1, (k, n, p); gmsh.model.addPhysicalGroup(0, p, name=k + n)
fin = []
for d, c in gmsh.model.getEntities(1):                              # aristas vivas de las uniones: contorno de diagonales y cartela
    b = gmsh.model.getBoundingBox(d, c); ad = gmsh.model.getAdjacencies(d, c)[0]
    if b[5] < 1e-3 or len(ad) != 2 or max(abs(b[0]), abs(b[3])) > 300 and b[1] > 100: continue
    a, z = gmsh.model.getParametrizationBounds(d, c); p = gmsh.model.getValue(d, c, [(a[0] + z[0]) / 2]); n = [gmsh.model.getNormal(s, gmsh.model.getParametrization(2, s, p)) for s in ad]
    dentro = abs(p[1] + B0 / 2) < B0 / 2 - T0 + .1 or min(b[3], 999) < -499 or b[0] > 499
    if abs(n[0] @ n[1]) < .97 and not dentro and p[1] < 160: fin.append(c)
f = gmsh.model.mesh.field; d = f.add('Distance'); f.setNumbers(d, 'CurvesList', fin); f.setNumber(d, 'Sampling', 200); t = f.add('Threshold')
for k, q in dict(InField=d, SizeMin=h, SizeMax=H, DistMin=9, DistMax=45).items(): f.setNumber(t, k, q)
f.setAsBackgroundMesh(t)
for k, q in {'MeshSizeFromPoints': 0, 'MeshSizeExtendFromBoundary': 0, 'MeshSizeFromCurvature': 12, 'ElementOrder': 2, 'HighOrderOptimize': 1, 'Algorithm3D': 10, 'MedFileMinorVersion': 1}.items(): gmsh.option.setNumber('Mesh.' + k, q)
gmsh.model.mesh.generate(3)
et, tg, nd = gmsh.model.mesh.getElements(3); assert list(et) == [11], et
q = gmsh.model.mesh.getElementQualities(tg[0], 'minSJ'); vv = sum(gmsh.model.mesh.getElementQualities(tg[0], 'volume')); ids, xy, _ = gmsh.model.mesh.getNodes(); xy = xy.reshape(-1, 3)
assert len(np.unique(np.round(xy, 5), axis=0)) == len(xy); assert q.min() > 0, q.min()
orden = np.zeros(int(ids.max()) + 1, int); orden[ids.astype(int)] = np.arange(len(ids)); np.savez(sal.replace('.med', '.npz'), x=xy, con=orden[nd[0].astype(int)].reshape(-1, 10))
json.dump(dict(tipo=tipo, h=h, FR=FR, area=area), open(sal.replace('.med', '.json'), 'w'))
print(tipo, 'nodos', len(ids), 'tetraedros', len(tg[0]), 'minSJ', round(float(q.min()), 3), 'volumen malla/geometria', round(vv / VOL, 5), 'aristas', len(fin), {k: round(a, 1) for k, a in area.items()}); gmsh.write(sal)
