"""Caso de respuesta conocida: tira del espesor de G1 (6,35 x 25 x 400 mm) con el mismo caso.comm y la misma malla fina; la matriz 6x6 se compara con la viga de Timoshenko.
python control_voladizo.py malla <malla.med> <h>   |   python control_voladizo.py comparar <reacciones.json>"""
import json, sys
import numpy as np
P = json.load(open('caso.json')); L, b, t = P['corte'], 25.0, 6.35; U = np.array([*P['eje'], 0]); Z = np.array([0, 0, 1.]); V = np.cross(Z, U); B = np.array([U, Z, np.cross(U, Z)])
if sys.argv[1] == 'malla':
    import gmsh
    h = float(sys.argv[3]); gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); o = gmsh.model.occ
    c = [(3, o.addBox(0, y, -t / 2, L, b / 2, t)) for y in (-b / 2, 0)]; o.fragment(c[:1], c[1:]); a = np.arctan2(U[1], U[0]); o.rotate(o.getEntities(3), 0, 0, 0, 0, 0, 1, a); o.synchronize(); g = {'FIJO_COL': [], 'FIJO_TRA': [], 'CORTE': []}
    for _, s in gmsh.model.getEntities(2):
        q = np.array(o.getCenterOfMass(2, s)); x, y = q @ U, q @ V
        if x < 1e-6: g['FIJO_COL' if y < 0 else 'FIJO_TRA'].append(s)
        elif x > L - 1e-6: g['CORTE'].append(s)
    for k, v in g.items(): gmsh.model.addPhysicalGroup(2, v, name=k)
    gmsh.model.addPhysicalGroup(3, [q for _, q in gmsh.model.getEntities(3)], name='SOLIDO')
    for k, v in {'Mesh.MeshSizeMin': h, 'Mesh.MeshSizeMax': h, 'Mesh.ElementOrder': 2, 'Mesh.Algorithm3D': 10, 'Mesh.SaveAll': 0}.items(): gmsh.option.setNumber(k, v)
    gmsh.model.mesh.generate(3); gmsh.write(sys.argv[2]); print(json.dumps(dict(h=h, nodos=len(gmsh.model.mesh.getNodes()[0]), caras={k: len(v) for k, v in g.items()})))
else:
    R = json.load(open(sys.argv[2])); C = U * L; K = np.zeros((6, 6))
    for i, r in enumerate(R):
        q = np.array(r['CORTE']); q[3:] -= np.cross(C, q[:3]); K[:, i] = q / (1 if i < 3 else 1e-3)
    T = np.kron(np.eye(2), B); K = T @ K @ T.T; E, G, A = P['E'], P['E'] / 2 / (1 + P['nu']), b * t
    J = b * t ** 3 / 3 * (1 - .63 * t / b)                                 # torsion de rectangulo, serie de Saint-Venant
    def flex(I): f = 12 * E * I / (G * 5 / 6 * A * L * L); return 12 * E * I / L ** 3 / (1 + f), (4 + f) * E * I / L / (1 + f)
    o, p = flex(b * t ** 3 / 12), flex(t * b ** 3 / 12); ref = [E * A / L, o[0], p[0], G * J / L, p[1], o[1]]
    print('                       FEA        viga     dif')
    for n, k, r in zip(('axil', 'corte fuera del plano', 'corte en el plano', 'torsion', 'giro en el plano', 'giro fuera del plano'), np.diag(K), ref): print(f'{n:22s}{k:12.5g}{r:12.5g}{(k / r - 1) * 100:7.2f} %')
