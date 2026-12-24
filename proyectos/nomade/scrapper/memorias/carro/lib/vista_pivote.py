"""HOY / PROPUESTA del pivote del redler (NC-14, lado Y+): EN1 y EN2 de 25,4 mm, sin nervios; EN3 corrida hacia adentro y taco nuevo.
Uso: vista_pivote.py REGION.brep SALIDA"""
import sys, math, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import figuras
from pivotes import T1, T2, YC1, YC3
from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape, TopoDS_Iterator, TopoDS_Compound
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakePrism
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Pnt, gp_Trsf, gp_Ax1, gp_Dir, gp_Vec
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs


def caja(x, y, z):                                                       # ejes RISA (X, Y, Z) -> STEP (Y, Z-2300, X)
    return BRepPrimAPI_MakeBox(gp_Pnt(y[0], z[0] - 2300, x[0]), gp_Pnt(y[1], z[1] - 2300, x[1])).Shape()


def espesor(s, n0, n1):                                                 # extruye la cara grande de la chapa entre Y = n0 y n1 (X del STEP)
    e = TopExp_Explorer(s, TopAbs_FACE); m = (0, None)
    while e.More():
        f = TopoDS.Face_s(e.Current()); e.Next(); g = GProp_GProps(); BRepGProp.SurfaceProperties_s(f, g)
        if g.Mass() > m[0]: m = (g.Mass(), f, g.CentreOfMass().X())
    T = gp_Trsf(); T.SetTranslation(gp_Vec(n0 - m[2], 0, 0)); return BRepPrimAPI_MakePrism(BRepBuilderAPI_Transform(m[1], T, True).Shape(), gp_Vec(n1 - n0, 0, 0)).Shape()


def junta(*s):
    c = TopoDS_Compound(); b = BRep_Builder(); b.MakeCompound(c); [b.Add(c, x) for x in s]; return c


def giro(s, a):
    T = gp_Trsf(); T.SetRotation(gp_Ax1(gp_Pnt(0, 800, 750), gp_Dir(1, 0, 0)), math.radians(a)); return BRepBuilderAPI_Transform(s, T, True).Shape()


dist = lambda a, b: BRepExtrema_DistShapeShape(a, b).Value()


def main(brep, out):
    c = TopoDS_Shape(); BRepTools.Read_s(c, brep, BRep_Builder()); it = TopoDS_Iterator(c); S = []
    while it.More():
        s = it.Value(); it.Next(); t = figuras.tri(s)
        if len(t): a = t.reshape(-1, 3); S.append((s, a.min(0), a.max(0)))
    es = lambda lo, hi, y, z: abs(lo[1] - y) < 1 and abs(lo[2] - z) < 30 and hi[1] - lo[1] < 30
    pick = lambda y, z: next(i for i, (s, lo, hi) in enumerate(S) if es(lo, hi, y, z))
    i1, i2, i3, it_ = pick(604.6, 2760), pick(625.4, 3075), pick(581, 3075), pick(600, 3169.7)
    ribs = [i for i, (s, lo, hi) in enumerate(S) if lo[1] > 640.5 and hi[2] < 3300 and lo[2] > 3040 and hi[1] < 702]
    e1 = espesor(S[i1][0], YC1 - T1 / 2, YC1 + T1 / 2); y0, y1 = S[i2][1][1], S[i2][2][1]; e2 = espesor(S[i2][0], y0, y0 + T2)
    y3 = YC3 - 9.525; T = gp_Trsf(); T.SetTranslation(gp_Vec(y3 - S[i3][1][1], 0, 0)); e3 = BRepBuilderAPI_Transform(S[i3][0], T, True).Shape(); e3 = junta(e3, caja((717, 817), (y3, y3 + 19.05), (3150, 3188.6)))
    taco = caja((717, 817), (y3 + 19.05, y0), (3172.7, 3188.6)); nuevos = [e1, e2, e3, taco]; fijo = [i1, i2, i3, it_] + ribs
    print('nervios EN2 que salen', len(ribs), '| EN3 Y', round(y3, 1), round(y3 + 19.05, 1), '| taco largo', round(y0 - y3 - 19.05, 1))
    # luces: el redler gira sobre el pasador; lo fijo es EN1, el larguero y sus vecinos
    larg = [s for s, lo, hi in S if lo[0] < -300 or (hi[2] < 3035)]
    for a in (-15, -10, 0, 10, 15): print('giro', a, 'EN1 a EN2/EN3/taco', [round(dist(e1, giro(s, a)), 1) for s in (e2, e3, taco)], 'HOY EN1 a taco', round(dist(S[i1][0], giro(S[it_][0], a)), 1), '| larguero a EN2/EN3', [round(min(dist(l, giro(s, a)) for l in larg), 1) for s in (e2, e3)])
    for i, (s, lo, hi) in enumerate(S):
        if i in fijo: continue
        for n, k in (('EN2', e2), ('EN3', e3), ('taco', taco)):
            v = BRepAlgoAPI_Common(s, k).Shape()
            if TopoDS_Iterator(v).More() and dist(s, k) == 0:
                g = GProp_GProps(); BRepGProp.VolumeProperties_s(v, g)
                if g.Mass() > 5: print('INTERFIERE', n, lo.round(0), hi.round(0), round(g.Mass()), 'mm3')
    R = caja((560, 960), (540, 730), (2880, 3480)); fig = plt.figure(figsize=(11, 6))
    rec = lambda s: BRepAlgoAPI_Common(s, R).Shape()
    vec = [rec(s) for i, (s, lo, hi) in enumerate(S) if i not in fijo and not (lo[1] < 509 or hi[1] < 609 and lo[0] > 600)]
    hoy = [S[i][0] for i in fijo]
    for j, piezas in enumerate((hoy, nuevos)):
        ax = fig.add_subplot(1, 2, j + 1, projection='3d', proj_type='ortho'); T = [(figuras.tri(s), '#9aa2a9', .22) for s in vec if TopoDS_Iterator(s).More()]
        T += [(figuras.tri(rec(s)), ('#2f6b4f' if k == 0 else '#c9a227' if k < 4 else '#6f8f7f') if j == 0 else ('#c8102e' if k < 2 else '#e8a33d'), 1.) for k, s in enumerate(piezas)]
        OO, CC = [], []
        for t, col, al in T:
            q, o = list(t), []
            while q:                                                     # subdivide: matplotlib ordena por triángulo
                a = q.pop(); l = [np.linalg.norm(a[i] - a[(i + 1) % 3]) for i in range(3)]; i = int(np.argmax(l))
                if l[i] < 14: o.append(a); continue
                m = (a[i] + a[(i + 1) % 3]) / 2; q += [np.array([a[i], m, a[(i + 2) % 3]]), np.array([m, a[(i + 1) % 3], a[(i + 2) % 3]])]
            if not o: continue
            o = np.array(o); n = np.cross(o[:, 1] - o[:, 0], o[:, 2] - o[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; sh = .55 + .45 * abs(n @ np.array([.4, .75, .53]))
            OO.append(o); CC.append(np.c_[np.clip(np.array(matplotlib.colors.to_rgb(col)) * sh[:, None], 0, 1), np.full(len(o), al)])
        ax.add_collection3d(Poly3DCollection(np.concatenate(OO), facecolors=np.concatenate(CC), edgecolors='none'))
        ax.set_xlim(560, 960); ax.set_ylim(440, 840); ax.set_zlim(2960, 3360); ax.set_box_aspect((1, 1, 1)); ax.view_init(20, 62); ax.set_axis_off(); ax.set_title(('HOY', 'PROPUESTA')[j], fontsize=13, fontweight='bold')
    plt.subplots_adjust(0, 0, 1, .94, 0, 0); plt.savefig(out + '.png', dpi=170)
    w = STEPControl_Writer(); [w.Transfer(s, STEPControl_AsIs) for s in nuevos + [s for i, (s, lo, hi) in enumerate(S) if i not in fijo]]; w.Write(out + '.step')


main(*sys.argv[1:3])
