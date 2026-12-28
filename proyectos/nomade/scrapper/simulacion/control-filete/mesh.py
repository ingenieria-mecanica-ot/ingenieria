"""Control del cordon de filete: chapa de 6,35 soldada con dos filetes sobre la pared de un tubo 120x120x6,35 empotrado en un extremo.
Por simetria y equilibrio cada cordon toma exactamente la mitad de Fy, Fz y Mx aplicados en la chapa. Variante maciza: la pared no se flexiona. Uso: python mesh.py <h cordon> <H resto> <abierta|pegada|maciza> <salida.med>"""
import json, sys
import numpy as np
import gmsh
h, H, RAIZ, SAL = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4]
B, T, L, Z, A, TC, W, LUZ = 120., 6.35, 300., 100., 60., 6.35, 4.75, 0. if sys.argv[3] == 'pegada' else .5; HUECO = None if RAIZ == 'maciza' else B - 2 * T      # tubo, pared, largo, largo y alto de chapa, espesor, cateto, luz de raiz
gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); o = gmsh.model.occ
tubo = o.addBox(-B / 2, -B, 0, B, B, L)
if HUECO: tubo = o.cut([(3, tubo)], [(3, o.addBox(-B / 2 + T, -B + T, -1, HUECO, HUECO, L + 2))])[0][0][1]
z0 = L / 2 - Z / 2; chapa = o.addBox(-TC / 2, LUZ, z0, TC, A - LUZ, Z); P = [tubo, chapa]
for s in (1, -1):
    p = [o.addPoint(s * a, b, z0) for a, b in ((TC / 2, 0), (TC / 2 + W, 0), (TC / 2, W))]; l = [o.addLine(p[i], p[(i + 1) % 3]) for i in range(3)]
    P.append(o.extrude([(2, o.addPlaneSurface([o.addCurveLoop(l)]))], 0, 0, Z)[1][1])
_, m = o.fragment([(3, P[0])], [(3, k) for k in P[1:]]); o.synchronize(); noms = ['RIEL', 'CHAPA', 'w_p', 'w_n']; g = {n: [q[1] for q in v if q[0] == 3] for n, v in zip(noms, m)}
assert all(len(v) == 1 for v in g.values()), g
for n, v in g.items(): gmsh.model.addPhysicalGroup(3, v, name=n)
due = {}; [due.setdefault(f[1], []).append(n) for n, v in g.items() for f in gmsh.model.getBoundary([(3, v[0])], oriented=False)]
AREA = {'>'.join(sorted(k)): 0. for k in due.values() if len(k) == 2}
for f, k in due.items():
    if len(k) == 2: AREA['>'.join(sorted(k))] += o.getMass(2, f)
C = {'S_RIEL_L': ('RIEL', [0, 0, -1.], lambda c: abs(c[2]) < 1e-6), 'S_CHAPA': ('CHAPA', [0, 1., 0], lambda c: abs(c[1] - A) < 1e-6)}
for n, (p, _, ok) in C.items():
    c = [f for f, k in due.items() if k == [p] and ok(o.getCenterOfMass(2, f))]; assert len(c) == 1; gmsh.model.addPhysicalGroup(2, c, name=n)
F = gmsh.model.mesh.field; d = F.add('Distance'); F.setNumbers(d, 'SurfacesList', [f for f, k in due.items() if any(n[0] == 'w' for n in k)]); F.setNumber(d, 'Sampling', 60)
t = F.add('Threshold'); [F.setNumber(t, a, b) for a, b in dict(InField=d, SizeMin=h, SizeMax=H, DistMin=2, DistMax=30).items()]; F.setAsBackgroundMesh(t)
for k, v in {'Mesh.MeshSizeExtendFromBoundary': 0, 'Mesh.MeshSizeFromPoints': 0, 'Mesh.ElementOrder': 2, 'Mesh.Algorithm3D': 10, 'General.NumThreads': 4}.items(): gmsh.option.setNumber(k, v)
gmsh.model.mesh.generate(3); tag, xyz, _ = gmsh.model.mesh.getNodes(); x = xyz.reshape(-1, 3); pos = np.zeros(int(tag.max()) + 1, int); pos[tag.astype(int)] = np.arange(len(tag))
con, pz = [], []
for i, n in enumerate(noms): e = gmsh.model.mesh.getElements(3, g[n][0]); assert list(e[0]) == [11]; con.append(pos[e[2][0].astype(int)].reshape(-1, 10)); pz += [i] * len(con[-1])
np.savez(SAL[:-4] + '.npz', x=x, con=np.vstack(con), pieza=pz, nombres=noms)
def sec(a, b, cx, n, ia, ib, hueco=None):                                # rectangulo a x b, menos hueco
    ar = a * b; S = np.zeros((3, 3)); S[ia, ia], S[ib, ib] = b * a ** 3 / 12, a * b ** 3 / 12
    if hueco: q = sec(*hueco, cx, n, ia, ib); ar -= q['area']; S -= np.array(q['S'])
    return dict(area=ar, centro=cx, S=S.tolist(), normal=n)
json.dump({'RIEL_L': sec(B, B, [0, -B / 2, 0], C['S_RIEL_L'][1], 0, 1, HUECO and (HUECO, HUECO)), 'CHAPA': sec(TC, Z, [0, A, L / 2], C['S_CHAPA'][1], 0, 2)}, open(SAL[:-4] + '.json', 'w'))
gmsh.write(SAL); print(json.dumps(dict(raiz=RAIZ, h=h, H=H, nodos=len(x), tetraedros=len(pz), area_pegada={k: round(v, 2) for k, v in AREA.items()}, esperada=dict(chapa=(W - LUZ) * Z, tubo=W * Z)))); gmsh.finalize()
