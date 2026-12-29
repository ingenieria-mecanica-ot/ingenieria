"""Control del bulon con contacto y pretensado: un M20 que aprieta dos discos de 12.7 mm. Medio modelo, simetria en y = 0. Tres cuerpos sin nodos compartidos (bulon con cabeza y tuerca, placa de arriba, placa de abajo).
Hexaedros de 27 nodos, por capas. Uso: python mesh.py <tamano mm> <salida.med>"""
import sys
import numpy as np
import gmsh
H, SAL = float(sys.argv[1]), sys.argv[2]
R = (10., 11., 15., 30.)                    # cana, agujero, apoyo de cabeza y tuerca, borde de placa
T, HC, HT = 12.7, 12.5, 16.                 # placa, cabeza, tuerca
# malla plana de cuadrilateros de 9 nodos: nucleo rectangular, corona hasta la cana y tres anillos; todo por formula, sin algoritmo libre
gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0)
m4 = max(2, round(np.pi / 4 * 12.5 / H)); C = 5.; Q, xy, inv = [[], [], [], []], {}, {}
def pto(p):
    k = (round(p[0], 6), round(p[1], 6))
    if k not in inv: inv[k] = len(inv) + 1; xy[inv[k]] = (k[0], k[1])
    return inv[k]
def bloque(zona, f, a, b):
    """f(i, j) da el punto, con i y j en medios pasos; a x b elementos."""
    for i in range(a):
        for j in range(b):
            k = [pto(f(2 * i + p, 2 * j + q)) for p, q in ((0, 0), (2, 0), (2, 2), (0, 2), (1, 0), (2, 1), (1, 2), (0, 1), (1, 1))]; e = np.array([xy[n] for n in k[:4]]); u, v = e[2] - e[0], e[3] - e[1]
            Q[zona].append(np.array(k if u[0] * v[1] - u[1] * v[0] > 0 else [k[n] for n in (0, 3, 2, 1, 7, 6, 5, 4, 8)]))
circ = lambda r, i: np.array([r * np.cos(np.pi * i / (8 * m4)), r * np.sin(np.pi * i / (8 * m4))])         # i en medios pasos, 4 m4 elementos en 180 grados
def cuadro(i):                                                                                             # borde del nucleo rectangular a la altura del angulo i
    if i <= 2 * m4: return np.array([C, C * i / (2 * m4)])
    if i <= 6 * m4: return np.array([C - 2 * C * (i - 2 * m4) / (4 * m4), C])
    return np.array([-C, C - C * (i - 6 * m4) / (2 * m4)])
bloque(0, lambda i, j: (-C + 2 * C * i / (4 * m4), C * j / (2 * m4)), 2 * m4, m4)
nc = max(2, round(4 / H)); bloque(0, lambda i, j: (1 - j / (2 * nc)) * cuadro(i) + j / (2 * nc) * circ(R[0], i), 4 * m4, nc)
for z, n in ((1, 1), (2, max(2, round(4 / H))), (3, round(15 / H))): bloque(z, lambda i, j: circ(R[z - 1] + (R[z] - R[z - 1]) * j / (2 * n), i), 4 * m4, n)
gmsh.model.add('m')
nz = lambda a, b: list(np.linspace(a, b, 2 * max(1, round((b - a) / H / 2)) + 1))
Z = [nz(-T - HT, -T), nz(-T, 0), nz(0, T), nz(T, T + HC)]
xyz, idx, vol, cara = [], {}, {}, {}
def nodo(b, n, z):
    k = (b, n, round(z, 6))
    if k not in idx: idx[k] = len(xyz) + 1; xyz.append((*xy[n], z))
    return idx[k]
def capa(b, zona, zs, gr, abajo=None, arriba=None, lado=None, desde=-1e9, hasta=1e9):
    """zona de la malla plana, extruida entre las cotas zs. Caras con nombre: abajo, arriba y lado (borde exterior de la zona, entre las cotas desde y hasta)."""
    bd = np.hypot(*np.array([xy[i] for i in np.unique(Q[zona])]).T).max()
    for a, c_ in zip(zs[:-1], zs[1:]):
        for q in Q[zona]:
            n = [[nodo(b, i, z) for i in q] for z in (a, (a + c_) / 2, c_)]; B, M, U = n
            vol.setdefault(gr, []).append([*B[:4], *U[:4], B[4], B[7], M[0], B[5], M[1], B[6], M[2], M[3], U[4], U[7], U[5], U[6], B[8], M[4], M[7], M[5], M[6], U[8], M[8]])
            if abajo and a == zs[0]: cara.setdefault(abajo, []).append([B[0], B[3], B[2], B[1], B[7], B[6], B[5], B[4], B[8]])
            if arriba and c_ == zs[-1]: cara.setdefault(arriba, []).append(U)
            for e in range(4):
                i, j, k = q[e], q[(e + 1) % 4], q[4 + e]; f = [B[e], B[(e + 1) % 4], U[(e + 1) % 4], U[e], B[4 + e], M[(e + 1) % 4], U[4 + e], M[e], M[4 + e]]
                if max(abs(xy[t][1]) for t in (i, j, k)) < 1e-7: cara.setdefault('SIM', []).append(f)
                elif lado and a > desde - 1e-6 and c_ < hasta + 1e-6 and min(np.hypot(*xy[t]) for t in (i, j, k)) > bd - 1e-6: cara.setdefault(lado, []).append(f)
for z, gr in zip(Z, ('TUERCA', 'CANA', 'CANA', 'CABEZA')): capa('b', 0, z, gr)
for zona in (1, 2):
    capa('b', zona, Z[0], 'TUERCA', arriba='T_APOYO' if zona == 2 else None); capa('b', zona, Z[3], 'CABEZA', abajo='C_APOYO' if zona == 2 else None)
for zona in (2, 3):
    capa('i', zona, Z[1], 'PL_INF', abajo='I_APOYO' if zona == 2 else None, arriba='I_JUNTA', lado='I_BORDE' if zona == 3 else None, hasta=-T / 2)            # medio borde: sin nodos comunes con la junta
    capa('s', zona, Z[2], 'PL_SUP', abajo='S_JUNTA', arriba='S_APOYO' if zona == 2 else None, lado='S_BORDE' if zona == 3 else None, desde=T / 2)
v0 = gmsh.model.addDiscreteEntity(3); mm = gmsh.model.mesh; mm.addNodes(3, v0, range(1, len(xyz) + 1), np.ravel(xyz)); t = 1
for dim, et, grupos in ((3, 12, vol), (2, 10, cara)):
    for nom, e in grupos.items():
        k = v0 if (dim, nom) == (3, next(iter(vol))) else gmsh.model.addDiscreteEntity(dim); mm.addElementsByType(k, et, range(t, t + len(e)), np.ravel(e)); t += len(e); gmsh.model.addPhysicalGroup(dim, [k], name=nom)
_, _, _ = mm.getNodes(); V = {n: 0. for n in vol}
et = 12; pt, w = mm.getIntegrationPoints(et, 'Gauss4')
for (dim, tag) in gmsh.model.getPhysicalGroups(3):
    n = gmsh.model.getPhysicalName(dim, tag)
    for k in gmsh.model.getEntitiesForPhysicalGroup(3, tag): _, de, _ = mm.getJacobians(et, pt, k); de = np.reshape(de, (-1, len(w))); assert de.min() > 0, n; V[n] += float((de @ w).sum())
an = lambda r1, r0, h: np.pi / 2 * (r1**2 - r0**2) * h
ex = dict(TUERCA=an(15, 0, HT), CANA=an(10, 0, 2 * T), CABEZA=an(15, 0, HC), PL_INF=an(30, 11, T), PL_SUP=an(30, 11, T))
print(len(xyz), 'nodos', {n: len(v) for n, v in vol.items()}, {n: len(v) for n, v in cara.items()}, 'volumen malla/exacto', {n: round(V[n] / ex[n], 5) for n in V})
assert all(abs(V[n] / ex[n] - 1) < 1e-3 for n in V)
gmsh.option.setNumber('Mesh.SaveAll', 0); gmsh.write(SAL)
