"""La misma union soldada (ala de 11 mm, chapa de 6,35 mm, dos filetes de 6 mm con la raiz abierta, 100 mm de largo) con dos mallas:
hex: mapeada, hexaedros de 20 nodos; tet: tetraedros de 10 nodos con las reglas de los nudos del puente. Uso: python mesh.py <hex|tet> <h> <salida.med>"""
import json, sys
import gmsh, numpy as np

tipo, h, sal = sys.argv[1], float(sys.argv[2]), sys.argv[3]; m, W, L = 3.175, 6., 100.; k = max(1, round(6 / h))
gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); o = gmsh.model.occ; Q = {}; C = {}
g0 = .5; X = [-60, -m - W, -m - g0, m + g0, m + W, 60]; Y = [g0, W, 20, 100]; nX = [5 * k, k, k, k, 5 * k]; nY = [k, 2 * k, 6 * k]; E = 2 * k                       # divisiones
pt = {}; p = lambda x, y: pt.setdefault((round(x, 4), round(y, 4)), None) or pt.__setitem__((round(x, 4), round(y, 4)), o.addPoint(x, y, 0)) or pt[round(x, 4), round(y, 4)]


def lado(a, b, n):
    if (b, a) in C: return -C[b, a][0]
    if (a, b) not in C: C[a, b] = (o.addLine(a, b), n)
    return C[a, b][0]


def cuad(nom, v, n):
    q = [p(*a) for a in v]; l = [lado(q[i], q[(i + 1) % 4], n[i % 2]) for i in range(4)]; Q.setdefault(nom, []).append((o.addPlaneSurface([o.addCurveLoop(l)]), q))


for i in range(5): cuad('ALA', [(X[i], -11), (X[i + 1], -11), (X[i + 1], 0), (X[i], 0)], (nX[i], E))
for i in range(3): cuad('CHAPA', [(-m, Y[i]), (m, Y[i]), (m, Y[i + 1]), (-m, Y[i + 1])], (k, nY[i]))
for s in (1, -1): cuad('w_' + 'ab'[s < 0], [(s * (m + g0), 0), (s * (m + W), 0), (s * m, W), (s * m, g0)], (k, k))   # raiz recortada 0,5 mm a 45 grados: trapecio mapeable
if tipo == 'hex':
    o.synchronize()
    for l, n in C.values(): gmsh.model.mesh.setTransfiniteCurve(l, n + 1)
    for v in Q.values():
        for s, q in v: gmsh.model.mesh.setTransfiniteSurface(s, cornerTags=q); gmsh.model.mesh.setRecombine(2, s)
todo = [(n, s) for n, v in Q.items() for s, _ in v]
if tipo == 'hex':                                    # una sola extrusion: las caras vecinas quedan compartidas
    vol = [e for e in o.extrude([(2, s) for _, s in todo], 0, 0, L, numElements=[round(L / h)], recombine=True) if e[0] == 3]
    P = {}; [P.setdefault(n, []).append(e) for (n, _), e in zip(todo, vol)]
else: P = {n: [e for s, _ in v for e in o.extrude([(2, s)], 0, 0, L) if e[0] == 3] for n, v in Q.items()}
if tipo == 'tet':
    P = {n: (o.fuse(v[:1], v[1:])[0] if len(v) > 1 else v) for n, v in P.items()}; no = list(P); _, mp = o.fragment(P[no[0]], [e for n in no[1:] for e in P[n]]); P = dict(zip(no, mp))
o.synchronize(); assert abs(sum(o.getMass(*e) for e in gmsh.model.getEntities(3)) - 100 * (120 * 11 + 2 * m * 99.5 + 36 - g0 ** 2)) < 1e-3
g = dict(FIJO=lambda b: abs(abs(b[0]) - 60) < 1e-3 and abs(b[0] - b[3]) < 1e-3, PUNTA=lambda b: b[1] > 0 and abs(b[2] - L) < 1e-3 and abs(b[5] - L) < 1e-3 and b[3] < m + .01, ARRIBA=lambda b: abs(b[1] - 100) < 1e-3)
for n, f in g.items(): q = [s[1] for s in gmsh.model.getEntities(2) if f(np.array(gmsh.model.getBoundingBox(*s)))]; assert q, n; gmsh.model.addPhysicalGroup(2, q, name=n)
gmsh.model.addPhysicalGroup(3, [e[1] for e in gmsh.model.getEntities(3)], name='TODO')
if tipo == 'tet':
    F = gmsh.model.mesh.field; w = sorted({abs(s[1]) for n in ('w_a', 'w_b') for s in gmsh.model.getBoundary(P[n])}); d = F.add('Distance'); F.setNumbers(d, 'SurfacesList', w); F.setNumber(d, 'Sampling', 25); t = F.add('Threshold')
    for a, b in dict(InField=d, SizeMin=h, SizeMax=8 * h, DistMin=2, DistMax=25).items(): F.setNumber(t, a, b)
    F.setAsBackgroundMesh(t)
for a, b in {'Mesh.MeshSizeExtendFromBoundary': 0, 'Mesh.MeshSizeFromPoints': 0, 'Mesh.ElementOrder': 2, 'Mesh.SecondOrderIncomplete': 1, 'Mesh.Algorithm3D': 10 if tipo == 'tet' else 1, 'Mesh.SaveAll': 0}.items(): gmsh.option.setNumber(a, b)
gmsh.model.mesh.generate(3); et, el, _ = gmsh.model.mesh.getElements(3); assert all(gmsh.model.mesh.getElementProperties(e)[0].startswith('Hexahedron 20' if tipo == 'hex' else 'Tetrahedron 10') for e in et) and len(et) == 1, [gmsh.model.mesh.getElementProperties(e)[0] for e in et]
gmsh.write(sal); print(json.dumps(dict(tipo=tipo, h=h, nodos=len(gmsh.model.mesh.getNodes()[0]), elementos=len(el[0]), jac_min=float(gmsh.model.mesh.getElementQualities(el[0], 'minSJ').min()))))
