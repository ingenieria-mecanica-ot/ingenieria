"""Malla de la chapa G1 (nudo superior junto a la union central): tramo de columna 80x80, tramo de transversal 80x80, chapa 6,35,
cordones de filete con la raiz abierta y tubo ranurado de la cruz vertical. Medidas en mm, del STEP NS-10a del 24 dic 2026 (../../idea/cad/NS-10a.json).
Ejes: X hacia la transversal, Y hacia abajo por la columna, Z longitudinal del puente (fuera del plano de la chapa). Origen: cruce de ejes.
Uso: python mesh.py <salida.med> <tamano fino mm> <lado del tubo> <espesor del tubo>"""
import os
CERCA = 'G1_LIBRE' not in os.environ                                     # G1_LIBRE=1: suelta las caras de los tramos mas cercanas al nudo (sensibilidad del vinculo)
import json, sys
import gmsh, numpy as np

sal, h, B, tb = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
T, W, LUZ = 6.35, 6.0, .5                                              # chapa, cateto, luz de raiz que deja la chapa sin tocar el tubo
S0, S1, SC = 118.5, 168.2, 400.0                                        # punta del tubo, borde de la chapa sobre el eje de la barra, corte
U = np.array([.60971, .79262]); U /= np.linalg.norm(U); N = np.array([U[1], -U[0]])
LT = json.load(open('caso.json'))['largo_cordon_tubo'][str(int(B))]
gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); o = gmsh.model.occ


def prisma(P, v):
    """Solido por extrusion v del poligono P (puntos 3D)."""
    p = [o.addPoint(*q) for q in P]; s = o.addPlaneSurface([o.addCurveLoop([o.addLine(a, b) for a, b in zip(p, p[1:] + p[:1])])])
    return [e for e in o.extrude([(2, s)], *v) if e[0] == 3]


def tubo(a, b, eje, L0, L1):
    """Tubo cuadrado de lado a y espesor b a lo largo de X o Y."""
    s = o.addBox(*((L0, -a / 2, -a / 2, L1 - L0, a, a) if eje == 'X' else (-a / 2, L0, -a / 2, a, L1 - L0, a))); i = a - 2 * b
    q = o.addBox(*((L0, -i / 2, -i / 2, L1 - L0, i, i) if eje == 'X' else (-i / 2, L0, -i / 2, i, L1 - L0, i))); return o.cut([(3, s)], [(3, q)])[0]


def barra(s, n, z): return [*(s * U + n * N), z]


V = tubo(80, 6.35, 'Y', 61, 350) + tubo(80, 6.35, 'X', 67.4, 300)
G = [(74.3, 40), (74.3, 58), (64.3, 68), (40, 68), (40, 150), (80.7, 150), (124.3, 116.5), (124.3, 40)]
V += prisma([(max(x, 40 + LUZ), max(y, 40 + LUZ), -T / 2) for x, y in G], (0, 0, T))
m = B / 2 - tb
ext = prisma([barra(S0, a * B / 2, b * B / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [*((SC - S0) * U), 0])
hue = prisma([barra(S0, a * m, b * m) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [*((SC - S0) * U), 0])
ran = prisma([barra(S0 - 1, a * B, b * (T / 2 + LUZ)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [*((S1 + 2 - S0 + 1) * U), 0])
V += o.cut(ext, hue + ran)[0]
for z in (-1, 1):
    a, b = z * T / 2, z * (T / 2 + W)
    V += prisma([(74.3, 40, a), (74.3, 40, b), (74.3, 40 + W, a)], (50, 0, 0)) + prisma([(40, 68, a), (40, 68, b), (40 + W, 68, a)], (0, 82, 0))
    # sobre el tubo, solo donde la chapa asoma el cateto completo a los dos lados
    for n in (-1, 1): V += prisma([barra(S0, n * B / 2, a), barra(S0, n * B / 2, b), barra(S0, n * (B / 2 + W), a)], [*(LT * U), 0])
r = o.fuse(V[:1], V[1:])[0]; o.synchronize(); assert len(r) == 1, f'quedaron {len(r)} solidos sueltos'
vol = o.getMass(*r[0]); g = {'FIJO_COL': [], 'FIJO_TRA': [], 'CORTE': []}
for _, s in gmsh.model.getEntities(2):
    x, y, z = o.getCenterOfMass(2, s); bb = gmsh.model.getBoundingBox(2, s)
    if bb[4] - bb[1] < 1e-3 and (CERCA and abs(y - 61) < 1e-3 or abs(y - 350) < 1e-3): g['FIJO_COL'].append(s)
    elif bb[3] - bb[0] < 1e-3 and (CERCA and abs(x - 67.4) < 1e-3 or abs(x - 300) < 1e-3): g['FIJO_TRA'].append(s)
    elif abs(np.dot([x, y], U) - SC) < 1e-3: g['CORTE'].append(s)
for k, v in g.items(): assert v, k; gmsh.model.addPhysicalGroup(2, v, name=k)
gmsh.model.addPhysicalGroup(3, [r[0][1]], name='SOLIDO')
f = gmsh.model.mesh.field; c = f.add('Box')                             # zona fina: chapa, cordones y punta del tubo
for k, v in dict(XMin=36, XMax=135, YMin=36, YMax=160, ZMin=-10, ZMax=10, VIn=h, VOut=12, Thickness=60).items(): f.setNumber(c, k, v)
f.setAsBackgroundMesh(c)
for k, v in {'Mesh.MeshSizeExtendFromBoundary': 0, 'Mesh.MeshSizeFromPoints': 0, 'Mesh.ElementOrder': 2, 'Mesh.Algorithm3D': 10, 'Mesh.OptimizeNetgen': 1, 'Mesh.HighOrderOptimize': 1, 'General.NumThreads': 4}.items(): gmsh.option.setNumber(k, v)
gmsh.model.mesh.generate(3); n = len(gmsh.model.mesh.getNodes()[0]); q = gmsh.model.mesh.getElementQualities(gmsh.model.mesh.getElementsByType(11)[0], 'minSICN')
gmsh.write(sal); print(json.dumps(dict(h=h, tubo=[B, tb], nodos=n, tetraedros=len(q), calidad_min=round(float(min(q)), 3), volumen_mm3=round(vol, 1), caras={k: len(v) for k, v in g.items()})))
