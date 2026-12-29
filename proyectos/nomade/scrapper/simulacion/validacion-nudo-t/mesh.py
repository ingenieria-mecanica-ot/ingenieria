"""Validacion: un cuarto del nudo en T de CIDECT 8, p. 71 a 74 (barra 140x140x5 sobre cordon 200x200x12,5, filete con garganta 5 mm, luz 1500 mm).
Mismo elemento, cordon propio con raiz abierta y reglas de malla que los nudos del puente. x: ancho del cordon, y: hacia la barra, z: a lo largo del cordon.
Los radios no figuran en el manual: salen de su area (8973 y 2661 mm2) con pared constante. Uso: python mesh.py <h> <H> [cateto] [radio del cordon] [luz de raiz]: los tres ultimos, solo para ver cuanto influyen. Luz 0 = penetracion completa"""
import json, sys
import gmsh, numpy as np

h, H = map(float, sys.argv[1:3]); W = float(sys.argv[3]) if len(sys.argv) > 3 else 5 * 2 ** .5; LUZ = float(sys.argv[5]) if len(sys.argv) > 5 else .5; R0 = float(sys.argv[4]) if len(sys.argv) > 4 else 100 - 70 - W; LB = W + 3 * 140      # R0: el pie del filete cae justo donde empieza la esquina
gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); o = gmsh.model.occ


def rect(d, r, y, eje='Y'):
    s = o.addRectangle(-d, -d, 0, 2 * d, 2 * d, roundedRadius=r)
    if eje == 'Y': o.rotate([(2, s)], 0, 0, 0, 1, 0, 0, np.pi / 2); o.translate([(2, s)], 0, y, 0)
    else: o.translate([(2, s)], 0, -100, y)
    return s


def tubo(d, t, r, a, b, eje):
    v = (0, b - a, 0) if eje == 'Y' else (0, 0, b - a)
    e, i = ([q for q in o.extrude([(2, rect(d - k, r - k, a, eje))], *v) if q[0] == 3] for k in (0, t)); return o.cut(e, i)[0][0]


P = {'CORDON': tubo(100, 12.5, R0, -10, 750, 'Z'), 'BARRA': tubo(70, 5, 7.5, LUZ, LB, 'Y')}
o.synchronize(); w = []
for d, r, y in ((70 + W, 7.5 + W, 0), (70, 7.5, W)):
    s = rect(d, r, y); o.synchronize(); w.append(o.addCurveLoop([abs(c[1]) for c in gmsh.model.getBoundary([(2, s)], oriented=False)]))
f = [q for q in o.addThruSections(w, makeSolid=True, makeRuled=True) if q[0] == 3]; n = [q for q in o.extrude([(2, rect(70, 7.5, 0))], 0, W, 0) if q[0] == 3]
P['w'] = o.cut(f, n)[0][0]
for k in P: P[k] = o.intersect([P[k]], [(3, o.addBox(0, -300, 0, 300, 900, 750))])[0]; assert len(P[k]) == 1, k; P[k] = P[k][0]
o.synchronize(); o.remove([q for q in o.getEntities(2) if not gmsh.model.getAdjacencies(*q)[0].size], recursive=True)
noms = list(P); _, mapa = o.fragment([P[noms[0]]], [P[k] for k in noms[1:]]); o.synchronize(); due = {}
for k, m in zip(noms, mapa):
    assert len(m) == 1, k; gmsh.model.addPhysicalGroup(3, [m[0][1]], name=k)
    for q in gmsh.model.getBoundary(m, oriented=False): due.setdefault(q[1], []).append(k)
assert not LUZ or all('w' in k for k in due.values() if len(k) == 2), due                      # la barra toca el cordon solo a traves del filete
wf = [q for q, k in due.items() if 'w' in k]; cm = {q: np.array(o.getCenterOfMass(2, q)) for q in due}
bb = {q: np.array(gmsh.model.getBoundingBox(2, q)) for q in due}; plano = lambda i, v: [q for q, b in bb.items() if abs(b[i] - v) < 1e-3 and abs(b[i + 3] - v) < 1e-3]
G = dict(SIM_X=plano(0, 0), SIM_Z=plano(2, 0), APOYO=plano(2, 750), CARGA=plano(1, LB)); area = {}
for k, q in G.items(): assert q, k; gmsh.model.addPhysicalGroup(2, q, name=k); area[k] = sum(o.getMass(2, s) for s in q)
F = gmsh.model.mesh.field; d = F.add('Distance'); F.setNumbers(d, 'SurfacesList', wf); F.setNumber(d, 'Sampling', 40); t = F.add('Threshold')
for k, v in dict(InField=d, SizeMin=h, SizeMax=H, DistMin=20, DistMax=60).items(): F.setNumber(t, k, v)
F.setAsBackgroundMesh(t)
for k, v in {'Mesh.MeshSizeExtendFromBoundary': 0, 'Mesh.MeshSizeFromPoints': 0, 'Mesh.MeshSizeFromCurvature': 12, 'Mesh.ElementOrder': 2, 'Mesh.Algorithm3D': 10,
             'Mesh.SecondOrderLinear': 0, 'Mesh.HighOrderOptimize': 1, 'General.NumThreads': 4, 'Mesh.SaveAll': 0}.items(): gmsh.option.setNumber(k, v)
gmsh.model.mesh.generate(3); et, el, con = gmsh.model.mesh.getElements(3); assert list(et) == [11]
tag, xyz, _ = gmsh.model.mesh.getNodes(); pos = np.zeros(int(max(tag)) + 1, int); pos[tag.astype(int)] = np.arange(len(tag)); q = gmsh.model.mesh.getElementQualities(el[0], 'minDetJac'); assert q.min() > 0
eti = {e: i for i, m in enumerate(mapa) for e in gmsh.model.mesh.getElements(3, m[0][1])[1][0].tolist()}
np.savez('malla.npz', x=xyz.reshape(-1, 3), con=pos[np.reshape(con[0], (-1, 10)).astype(int)], pieza=[eti[e] for e in el[0].tolist()], nombres=noms)
json.dump(dict(area=area, W=W, R0=R0), open('datos.json', 'w')); gmsh.write('malla.med')
print(json.dumps(dict(h=h, H=H, nodos=len(tag), tetraedros=len(el[0]), area_x4_barra=4 * area['CARGA'], area_x2_cordon=2 * area['APOYO'], R0=R0)))
