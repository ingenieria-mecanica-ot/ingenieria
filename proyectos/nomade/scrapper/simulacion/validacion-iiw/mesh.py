"""Segundo caso de control: problema 3D de IIW XIII-2650-16 rev. 1a (fig. 1b): chapa base de 12 mm con chapa de 5 mm soldada a lo largo, un cuarto del modelo.
Mismas reglas de malla que los nudos: tetraedros de 10 nodos en el encuentro y prismas de 15 en el tramo barrido. x: ancho, y: altura (0 = cara de la chapa base), z: largo.
El alto de la chapa soldada no esta acotado: 38 mm se midieron sobre el dibujo a escala. Uso: python mesh.py <h> <H> <salida.med> [alto]"""
import sys
import gmsh, numpy as np

h, H = map(float, sys.argv[1:3]); ALTO = float(sys.argv[4]) if len(sys.argv) > 4 else 38.0
T, B, L, A, E, W, ZC = 12.0, 72.5, 200.0, 50.0, 2.5, 7.07, 110.0      # ZC: corte donde empieza el barrido, a 53 mm del pie
gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); o = gmsh.model.occ


def prisma(pts, v):
    p = [o.addPoint(*q) for q in pts]; l = [o.addLine(p[i], p[(i + 1) % 3]) for i in range(3)]
    return [q for q in o.extrude([(2, o.addPlaneSurface([o.addCurveLoop(l)]))], *v) if q[0] == 3][0]


base = (3, o.addBox(0, -T, 0, B, T, ZC)); alma = (3, o.addBox(0, 0, 0, E, ALTO, A))
lado = prisma([(E, 0, 0), (E + W, 0, 0), (E, W, 0)], (0, 0, A)); punta = prisma([(0, 0, A), (0, 0, A + W), (0, W, A)], (E, 0, 0))
p = [o.addPoint(*q) for q in ((E, 0, A), (E, 0, A + W), (E, W, A))]; l = [o.addLine(p[i], p[(i + 1) % 3]) for i in range(3)]
cono = [q for q in o.revolve([(2, o.addPlaneSurface([o.addCurveLoop(l)]))], E, 0, A, 0, 1, 0, np.pi / 2) if q[0] == 3][0]      # cuarto de cono en la esquina, hacia +x
v = o.fuse([base], [alma, lado, punta, cono])[0]; assert len(v) == 1, v
o.synchronize()
teo = B * T * ZC + E * ALTO * A + W * W / 2 * (A + E) + np.pi * W ** 3 / 12; vol = o.getMass(*v[0]); assert abs(vol / teo - 1) < 1e-6, (vol, teo)
cara = [s for s in gmsh.model.getEntities(2) if abs(o.getCenterOfMass(*s)[2] - ZC) < 1e-6]; assert len(cara) == 1
o.extrude(cara, 0, 0, L - ZC, numElements=[round((L - ZC) / H)], recombine=True); o.synchronize()


def caras(f): return [s[1] for s in gmsh.model.getEntities(2) if f(*o.getCenterOfMass(*s), np.array(gmsh.model.getBoundingBox(*s)))]


g = {'FA': caras(lambda x, y, z, b: abs(z - L) < 1e-6), 'FB': caras(lambda x, y, z, b: abs(b[3]) < 1e-3), 'FC': caras(lambda x, y, z, b: abs(z) < 1e-6)}
for k, s in g.items(): assert s, k; gmsh.model.addPhysicalGroup(2, s, name=k)
gmsh.model.addPhysicalGroup(3, [q[1] for q in gmsh.model.getEntities(3)], name='SOLIDO')
P = [p[1] for p in gmsh.model.getEntities(0) if np.allclose(gmsh.model.getValue(0, p[1], []), (B, -T, 0), atol=1e-6)]; assert len(P) == 1; gmsh.model.addPhysicalGroup(0, P, name='PY')
w = [s[1] for s in gmsh.model.getEntities(2) if (lambda b: b[1] > -1e-3 and b[4] < W + 1e-3 and b[5] < A + W + 1e-3)(gmsh.model.getBoundingBox(*s))]      # caras del cordon
f = gmsh.model.mesh.field; d = f.add('Distance'); f.setNumbers(d, 'SurfacesList', w); f.setNumber(d, 'Sampling', 60)
t = f.add('Threshold')
for k, q in dict(InField=d, SizeMin=h, SizeMax=H, DistMin=6, DistMax=30).items(): f.setNumber(t, k, q)
f.setAsBackgroundMesh(t)
for k, q in {'MeshSizeFromPoints': 0, 'MeshSizeExtendFromBoundary': 0, 'MeshSizeFromCurvature': 0, 'ElementOrder': 2, 'SecondOrderIncomplete': 1, 'HighOrderOptimize': 1, 'Algorithm3D': 10, 'MedFileMinorVersion': 1}.items(): gmsh.option.setNumber('Mesh.' + k, q)
gmsh.model.mesh.generate(3)
et, tg, _ = gmsh.model.mesh.getElements(3); assert set(et) == {11, 18}, et
q = np.concatenate([gmsh.model.mesh.getElementQualities(x, 'minSJ') for x in tg]); n, xy, _ = gmsh.model.mesh.getNodes(); xy = np.round(xy.reshape(-1, 3), 5)
assert len(np.unique(xy, axis=0)) == len(xy), 'nodos coincidentes'; assert q.min() > 0, q.min()
print(sys.argv[3].split('/')[-1], 'nodos', len(n), {int(a): len(b) for a, b in zip(et, tg)}, 'caras cordon', len(w), 'minSJ', round(float(q.min()), 3)); gmsh.write(sys.argv[3])
