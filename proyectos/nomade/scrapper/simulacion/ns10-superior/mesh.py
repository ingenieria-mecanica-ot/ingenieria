"""Malla del nudo NS-10 superior completo (riel HEB 120 junto a la union central), con los siete tramos que RISA une en ese nudo.
Perfiles y placa de la llave: solidos del STEP NS-10a del 24 dic 2026. Chapas: contornos del mismo STEP (../../idea/cad/NS-10a.json).
Cordones de filete de 6,35 y 4,75 mm (D-146) con la raiz abierta: las chapas se recortan LUZ en los bordes que tocan otra pieza, asi la fuerza pasa solo por el cordon.
Cada pieza y cada cordon queda como volumen propio (fragment). Ejes del STEP con origen en el cruce de ejes: X hacia afuera del puente, Y arriba, Z hacia la union central.
Uso: python mesh.py <STEP> <NS-10a.json> <salida.med> <tamano en cordones> <tamano general>"""
import json, sys
import gmsh, numpy as np

STEP, CAD, SAL, h, H = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
LUZ, W, T = .5, 6.35, 6.35                                              # W: cateto igual al espesor de la pieza mas delgada (D-146)
WB = dict(PRATT=6.35, CRUZV=4.75, CRUZH=4.75)                             # cateto de cada barra con su chapa
D = json.load(open(CAD)); O = np.array(D['nudo'])
gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); gmsh.option.setNumber('Geometry.ToleranceBoolean', 5e-3); o = gmsh.model.occ
P = {}                                                                  # nombre -> volumen


def prisma(pts, v):
    p = [o.addPoint(*q) for q in pts]; s = o.addPlaneSurface([o.addCurveLoop([o.addLine(a, b) for a, b in zip(p, p[1:] + p[:1])])])
    r = [e for e in o.extrude([(2, s)], *v) if e[0] == 3]; assert len(r) == 1; return r[0]


def filete(nom, raiz, a, b, v):
    """Prisma triangular: raiz, catetos segun a y b (vectores ya con su largo) y largo v."""
    raiz, a, b = map(np.array, (raiz, a, b)); P[nom] = prisma([[*raiz], [*(raiz + a)], [*(raiz + b)]], v)


# --- perfiles y llave, del STEP
s = o.importShapes(STEP); o.translate(s, *(-O)); V = [e for e in s if e[0] == 3]; assert len(V) == 12
VOL = [o.getMass(*e) for e in V]
for k, i in dict(COL=0, RIEL=1, PRATT=2, CRUZV=5, CRUZH=6, TRANS=11).items(): P[k] = V[i]
o.remove([V[i] for i in (3, 4, 7, 8, 9, 10)], recursive=True)
# las diagonales vienen cortadas al sesgo en el STEP: se cortan a escuadra, para cargar una seccion recta
RECTO = dict(PRATT=(2, 440.), CRUZV=(3, 400.), CRUZH=(4, 400.))
for k, (i, L_) in RECTO.items():
    u = np.array(D['barras'][i]['eje']); u /= np.linalg.norm(u); a = np.cross(u, [0, 0, 1.] if abs(u[2]) < .5 else [1., 0, 0]); a /= np.linalg.norm(a); b = np.cross(u, a); RECTO[k] = (u, L_)
    P[k] = o.cut([P[k]], [prisma([[*(L_ * u + 200 * (p * a + q * b))] for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [*(400 * u)])])[0][0]
def alargar(k, n, L0, L1):
    """Prolonga la barra k (misma seccion) de L0 a L1 en la direccion n, para que el corte cargado quede a 3 anchos del ultimo cordon (CIDECT 8, anexo C)."""
    n = np.array(n, float); o.synchronize(); c = [s_ for s_ in gmsh.model.getBoundary([P[k]], oriented=False) if abs(np.dot(o.getCenterOfMass(*s_), n) - L0) < .05]
    assert len(c) == 1, (k, c); e = [v for v in o.extrude(c, *((L1 - L0) * n)) if v[0] == 3]; r = o.fuse([P[k]], e)[0]; assert len(r) == 1; P[k] = r[0]


alargar('RIEL', [0, 0, -1], 364, 610)
for k in [q for q in RECTO if q.startswith('PRATT')]: alargar(k, RECTO[k][0], 440, 490); RECTO[k] = (RECTO[k][0], 490.)
ch = D['chapas']
# --- llave entre columnas: del lado del nudo queda al ras de la columna; el cordon a tope de la ranura (1 mm) va incluido en la placa
P['LLAVE'] = prisma([[x, -70., z] for x, z in ((-7.35, -40), (7.35, -40), (7.35, -33.65), (6.35, -33.65), (6.35, 119), (-6.35, 119), (-6.35, -33.65), (-7.35, -33.65))], (0, -380, 0))
# --- chapas, con LUZ en los bordes que apoyan
G9 = [[-T / 2, min(y, -60 - LUZ), min(z, -40 - LUZ)] for _, y, z in ch[0]['v']]; P['G9'] = prisma(G9, (T, 0, 0))
RP = [[max(x, -60 + LUZ), y, -203.17] for x, y, z in ch[2]['v']]; P['RP'] = prisma(RP, (0, 0, 6.34))
P['RALA'] = prisma([[-66.35, y, z] for _, y, z in ch[3]['v']], (6.35, 0, 0))
G1 = [[min(x, -40 - LUZ), min(y, -40 - LUZ), -T / 2] for x, y, _ in ch[4]['v']]; P['G1'] = prisma(G1, (0, 0, T))
G5 = [[min(x, -66.35 - LUZ), -T / 2, min(z, -40 - LUZ)] for x, _, z in ch[5]['v']]; P['G5'] = prisma(G5, (0, T, 0))
# control de volumen de cada chapa contra el STEP (la luz quita poco; RP pierde el grabado)
VC = {k: (round(o.getMass(*P[k]) / VOL[i], 3)) for k, i in dict(G9=3, LLAVE=4, RP=7, RALA=8, G1=9, G5=10).items()}


# --- anillos: columna contra el ala inferior del riel y transversal contra R-ALA
def anillo(nom, tubo_, base, eje, sent):
    def lazo(d, r, c):
        r_ = o.addRectangle(-d, -d, 0, 2 * d, 2 * d, roundedRadius=r)
        if eje == 'Y': o.rotate([(2, r_)], 0, 0, 0, 1, 0, 0, np.pi / 2); o.translate([(2, r_)], 0, c, 0)
        else: o.rotate([(2, r_)], 0, 0, 0, 0, 1, 0, np.pi / 2); o.translate([(2, r_)], c, 0, 0)
        o.synchronize(); w = o.addCurveLoop([abs(c_[1]) for c_ in gmsh.model.getBoundary([(2, r_)], oriented=False)]); return w, r_
    a, sa = lazo(40 + W, 12.7 + W, base); b, sb = lazo(40, 12.7, base + sent * W)
    t = [e for e in o.addThruSections([a, b], makeSolid=True, makeRuled=True) if e[0] == 3]
    # nucleo que se quita: el contorno exterior del tubo
    c, sc = lazo(40, 12.7, base); n = [e for e in o.extrude([(2, sc)], *((0, sent * W, 0) if eje == 'Y' else (sent * W, 0, 0))) if e[0] == 3]
    P[nom] = o.cut(t, n)[0][0]; o.remove([(2, sa), (2, sb)], recursive=True)


anillo('w_COL_riel', 'COL', -60., 'Y', -1)
anillo('w_TRANS_RALA', 'TRANS', -66.35, 'X', -1)
# --- filetes rectos, a los dos lados de cada chapa
m = T / 2
for q, z in (('a', 1), ('b', -1)):
    filete(f'w_G9_riel_{q}', (z * m, -60, -50.5), (z * W, 0, 0), (0, -W, 0), (0, 0, -160.5))
    filete(f'w_G9_col_{q}', (z * m, -70.5, -40), (z * W, 0, 0), (0, 0, -W), (0, -133.5, 0))
    filete(f'w_G1_trans_{q}', (-74.85, -40, z * m), (0, 0, z * W), (0, -W, 0), (-49, 0, 0))
    filete(f'w_G1_col_{q}', (-40, -68.5, z * m), (0, 0, z * W), (-W, 0, 0), (0, -81, 0))
    # en dos tramos: la esquina del tubo de la cruz horizontal llega a 2 mm de R-ALA y corta el cordon (cotas z -131 a -152)
    filete(f'w_G5_rala1_{q}', (-66.35, z * m, -50.5), (0, z * W, 0), (-W, 0, 0), (0, 0, -80.5))
    filete(f'w_G5_rala2_{q}', (-66.35, z * m, -152), (0, z * W, 0), (-W, 0, 0), (0, 0, -37.5))
    filete(f'w_G5_trans_{q}', (-76.85, z * m, -40), (0, z * W, 0), (0, 0, -W), (-79, 0, 0))
    filete(f'w_RALA_riel_{q}', (-60, z * 47, -250), (-W, 0, 0), (0, z * (W + 2), 0), (0, 0, 300))
    filete(f'w_LLAVE_col_{q}', (z * 6.35, -70, 40), (z * (W + 1), 0, 0), (0, 0, W), (0, -380, 0))
    zc = -196.83 if z > 0 else -203.17
    filete(f'w_RP_alma_{q}', (-3.25, -40, zc), (-W - 2, 0, 0), (0, 0, z * W), (0, 80, 0))
    filete(f'w_RP_rala_{q}', (-60, -40.5, zc), (W, 0, 0), (0, 0, z * W), (0, 81, 0))
    for r, y in (('s', 1), ('i', -1)): filete(f'w_RP_ala_{r}_{q}', (-12, y * 49, zc), (0, -y * (W + 2), 0), (0, 0, z * W), (-47, 0, 0))


# --- filetes tubo-chapa de las tres diagonales: solo donde la chapa asoma el cateto completo
def dentro(p, pol):
    """Punto en poligono, por cruces (las chapas pueden ser concavas)."""
    return sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(pol, pol[1:] + pol[:1])) % 2 == 1


LARGOS = {}
for tubo, chapa, i, B, ej, nor in (('PRATT', G9, 2, 80, (2, 1), 0), ('CRUZV', G1, 3, 50, (0, 1), 2), ('CRUZH', G5, 4, 50, (0, 2), 1)):
    u = np.array(D['barras'][i]['eje'])[list(ej)]; u /= np.linalg.norm(u); n = np.array([-u[1], u[0]]); pol = [[p[ej[0]], p[ej[1]]] for p in chapa]
    s0 = D['barras'][i]['punta']; W = WB[tubo]
    for l in (1, -1):
        S = np.arange(0, 400, .25)
        # rango sobre el eje donde estan la pared del tubo y el borde del cateto
        ok = [s for s in S if s >= s0 and dentro(s * u + l * n * B / 2, pol) and dentro(s * u + l * n * (B / 2 + W), pol)]
        assert ok, tubo; a, L = ok[0], ok[-1] - ok[0]; LARGOS[f'{tubo}{l:+d}'] = [a, L]
        for q, z in (('a', 1), ('b', -1)):
            def tres(v2, w=0.):
                r = np.zeros(3); r[list(ej)] = v2; r[nor] = w; return r
            filete(f'w_{tubo}_{"p" if l > 0 else "m"}_{q}', tres(a * u + l * n * B / 2, z * m), tres(l * n * W), tres(0 * u, z * W), [*tres(L * u)])

# --- cada barra se corta a 0,6 anchos del ultimo cordon que la toca: el tramo recto que sigue se malla barrido (prismas parejos), nodo a nodo con el resto
FIN = {'RIEL_C': ('RIEL', [0, 0, 1], 119, 120), 'RIEL_L': ('RIEL', [0, 0, -1], 610, 120), 'COL': ('COL', [0, -1, 0], 450, 50), 'TRANS': ('TRANS', [-1, 0, 0], 420, 80), **{k: (k, *v, 80 if k.startswith('PRATT') else 50) for k, v in RECTO.items()}}
o.synchronize(); BARRIDO = {}
for k, (p_, n, L_, an) in FIN.items():
    if k == 'RIEL_C': continue                                               # termina en el empalme real, a 119 mm: no hay tramo recto para barrer
    n = np.array(n, float); a = np.cross(n, [0, 0, 1.] if abs(n[2]) < .5 else [1., 0, 0]); a /= np.linalg.norm(a); b = np.cross(n, a); ult = 0.
    for w in [w for w in P if w.startswith('w_')]:
        q = np.array([gmsh.model.getValue(0, v[1], []) for v in gmsh.model.getBoundary([P[w]], recursive=True)]) @ np.c_[n, a, b]
        if (abs(q[:, 1:]) < an).all() and q[:, 0].min() > 0: ult = max(ult, q[:, 0].max())
    Lc = float(np.ceil(ult + .6 * an)); assert 0 < ult, k
    if Lc > L_ - 20: print('sin barrer', k); continue                       # el corte real queda junto al nudo
    P[p_] = o.cut([P[p_]], [prisma([[*(Lc * n + 200 * (s_ * a + t_ * b))] for s_, t_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [*(700 * n)])])[0][0]; BARRIDO[k] = (Lc, L_ - Lc)

noms = list(P); suma = sum(o.getMass(*P[k]) for k in noms)
# huella de la rueda del carro sobre el ala superior: ancho del macizo de 2 1/4" (57,15 mm) y reparto a 45 grados en su altura
ru = o.addRectangle(-28.575, -57.15, 0, 57.15, 114.3); o.rotate([(2, ru)], 0, 0, 0, 1, 0, 0, np.pi / 2); o.translate([(2, ru)], 0, 60, 0)
_, mapa = o.fragment([P[noms[0]]], [P[k] for k in noms[1:]] + [(2, ru)]); o.synchronize()
g = {k: [t for d, t in mapa[i] if d == 3] for i, k in enumerate(noms)}
_q = {}
for k, v in g.items():
    for x in v: _q.setdefault(x, []).append(k)
PISA = {'+'.join(ks): round(o.getMass(3, x), 1) for x, ks in _q.items() if len(ks) > 1}
tot = sum(o.getMass(3, t) for _, t in gmsh.model.getEntities(3)); assert abs(tot / suma - 1) < 1e-5, f'se pisan piezas: {PISA}'
for k, v in g.items(): assert len(v) == 1, (k, [(x, _q[x], [round(c, 1) for c in o.getBoundingBox(3, x)], round(o.getMass(3, x), 1)) for x in v])
# caras compartidas: ninguna entre dos piezas; cada cordon toca sus piezas y se informa su area pegada
due = {}
for k, v in g.items():
    for _, f in gmsh.model.getBoundary([(3, v[0])], oriented=False): due.setdefault(f, []).append(k)
AREA = {}
for f, ks in due.items():
    if len(ks) == 2:
        a, b = sorted(ks, key=lambda k: not k.startswith('w_')); assert a.startswith('w_') or {a, b} == {'COL', 'LLAVE'}, f'pieza contra pieza: {ks}'
        AREA.setdefault(a, {}); AREA[a][b] = round(AREA[a].get(b, 0) + o.getMass(2, f), 1)
# extremos cortados de los siete tramos
C = {'RIEL_C': ('RIEL', [0, 0, 1], 119), 'RIEL_L': ('RIEL', [0, 0, -1], 610), 'COL': ('COL', [0, -1, 0], 450), 'TRANS': ('TRANS', [-1, 0, 0], 420), **{k: (k, *v) for k, v in RECTO.items()}}
info = {}; BAR = {}
for k, (p, n, L_) in C.items():
    c = [f for f, ks in due.items() if ks == [p] and abs(np.dot(o.getCenterOfMass(2, f), n) - BARRIDO.get(k, [L_])[0]) < .02]
    if k in BARRIDO:
        assert len(c) == 1, (k, c); e = o.extrude([(2, c[0])], *(BARRIDO[k][1] * np.array(n, float)), numElements=[max(2, round(BARRIDO[k][1] / (1.5 * H)))], recombine=True); BAR.setdefault(p, []).append([q[1] for q in e if q[0] == 3][0]); c = [e[0][1]]; o.synchronize()
    assert c, k; gmsh.model.addPhysicalGroup(2, c, name='S_' + k); info[k] = round(sum(o.getMass(2, f) for f in c), 1)
c = [f for d_, f in mapa[-1]]; assert all(due.get(f) == ['RIEL'] for f in c); gmsh.model.addPhysicalGroup(2, c, name='S_RUEDA'); C['RUEDA'] = ('RIEL', [0, 1, 0], 60); info['RUEDA'] = round(sum(o.getMass(2, f) for f in c), 1)
for k, v in g.items(): gmsh.model.addPhysicalGroup(3, v + BAR.get(k, []), name=k)
F = gmsh.model.mesh.field; wf = sorted({f for f, ks in due.items() if any(k.startswith('w_') for k in ks)})
d = F.add('Distance'); F.setNumbers(d, 'SurfacesList', wf); F.setNumber(d, 'Sampling', 25)
t = F.add('Threshold'); [F.setNumber(t, a, b) for a, b in dict(InField=d, SizeMin=h, SizeMax=H, DistMin=2, DistMax=30).items()]; F.setAsBackgroundMesh(t)
for k, v in {'Mesh.MeshSizeExtendFromBoundary': 0, 'Mesh.MeshSizeFromPoints': 0, 'Mesh.MeshSizeFromCurvature': 12, 'Mesh.ElementOrder': 2, 'Mesh.Algorithm3D': 10, 'Mesh.OptimizeNetgen': 0,
             'Mesh.SecondOrderLinear': 0, 'Mesh.SecondOrderIncomplete': 1, 'Mesh.HighOrderOptimize': 1, 'General.NumThreads': 8, 'Mesh.SaveAll': 0, 'Geometry.MatchMeshTolerance': 1e-2, 'Geometry.Tolerance': 1e-5}.items(): gmsh.option.setNumber(k, v)
gmsh.model.mesh.generate(3); q = gmsh.model.mesh.getElementQualities(np.concatenate(gmsh.model.mesh.getElements(3)[1]), 'minSICN')
# propiedades de cada seccion cortada, integradas en la malla (Gauss de 6 puntos): area, centro y momentos de segundo orden
SEC = {}
for d_, tg in gmsh.model.getPhysicalGroups(2):
    A, S1, S2 = 0., np.zeros(3), np.zeros((3, 3))
    for f in gmsh.model.getEntitiesForPhysicalGroup(2, tg):
        for et in gmsh.model.mesh.getElementTypes(2, f):
            uvw, w_ = gmsh.model.mesh.getIntegrationPoints(et, 'Gauss4'); _, det, x = gmsh.model.mesh.getJacobians(et, uvw, f)
            dA = det * np.tile(w_, len(det) // len(w_)); x = np.reshape(x, (-1, 3)); A += dA.sum(); S1 += dA @ x; S2 += (x * dA[:, None]).T @ x
    c_ = S1 / A; SEC[gmsh.model.getPhysicalName(2, tg)[2:]] = dict(area=A, centro=c_.tolist(), S=(S2 - A * np.outer(c_, c_)).tolist(), normal=[float(v) for v in C[gmsh.model.getPhysicalName(2, tg)[2:]][1]])
et, _, con = gmsh.model.mesh.getElements(3); assert sorted(et) == [11, 18], et; con = [con[list(et).index(11)]]; tag, xyz, _ = gmsh.model.mesh.getNodes(); pos = np.zeros(int(max(tag)) + 1, int); pos[tag.astype(int)] = np.arange(len(tag))
eti = {}
for i_, k in enumerate(noms): eti.update(dict.fromkeys(gmsh.model.mesh.getElements(3, g[k][0])[1][0].tolist(), i_))
np.savez('malla.npz', x=xyz.reshape(-1, 3), con=pos[np.reshape(con[0], (-1, 10)).astype(int)], pieza=[eti[e] for e in gmsh.model.mesh.getElementsByType(11)[0].tolist()], nombres=noms)
mal = {k: round(v['area'] / info[k], 4) for k, v in SEC.items() if abs(v['area'] / info[k] - 1) > .001}; assert not mal, f'la malla no sigue la geometria: {mal}'      # area de cada barra contra el STEP
json.dump(SEC, open('secciones.json', 'w'), indent=1)
gmsh.write(SAL); print(json.dumps(dict(h=h, H=H, nodos=len(gmsh.model.mesh.getNodes()[0]), tetraedros=len(q), calidad_min=round(float(q.min()), 3), malos=int((q < .1).sum()), volumen_chapas_vs_step=VC, largos_tubo_chapa=LARGOS,
                                    secciones=info, area_pegada=AREA)))
print('barrido', {k: [round(a) for a in v] for k, v in BARRIDO.items()}, 'prismas', len(gmsh.model.mesh.getElementsByType(18)[0]))
gmsh.finalize()
