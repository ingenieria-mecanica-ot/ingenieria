"""HOY / PROPUESTA del pivote del redler (NC-14, lado Y+): EN1 y EN2 de 25,4 mm, sin nervios ni EN3; pasador Ø50 soldado a EN2, con tuerca M42 adentro.
Uso: vista_pivote.py REGION.brep SALIDA"""
import sys, math, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import figuras
from pivotes import T1, T2, YA, YC1, DP, DH
from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape, TopoDS_Iterator, TopoDS_Compound
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakePrism, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeCone
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Pnt, gp_Trsf, gp_Ax1, gp_Ax2, gp_Dir, gp_Vec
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


eje = lambda y: gp_Ax2(gp_Pnt(y, 800, 750), gp_Dir(1, 0, 0))              # eje del pasador, X = 750 y Z = 3100
cil = lambda y0, y1, d: BRepPrimAPI_MakeCylinder(eje(y0), d / 2, y1 - y0).Shape()
anillo = lambda y0, y1, d, di: BRepAlgoAPI_Cut(cil(y0, y1, d), cil(y0 - 1, y1 + 1, di)).Shape()
PUNTA = 540.                                                             # punta interior del pasador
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
    yi = YC1 - T1 / 2; ya, yb = YA, YA + T2                              # caras: interior de EN1; de apoyo y exterior de EN2
    e1 = BRepAlgoAPI_Cut(espesor(S[i1][0], yi, yi + T1), cil(yi - 9, yi + T1 + 9, DH)).Shape(); e2 = BRepAlgoAPI_Cut(espesor(S[i2][0], ya, yb), cil(ya - 9, yb + 9, DH)).Shape()
    pas = cil(PUNTA, yb + 12, DP); tuerca = anillo(yi - 5 - 34, yi - 5, 72, 42); ar = [anillo(yi - 4.76, yi, 75, DH), anillo(YA - 4.76, YA, 75, DH)]
    filete = BRepAlgoAPI_Cut(BRepPrimAPI_MakeCone(eje(yb), DP / 2 + 10, DP / 2, 10).Shape(), cil(yb - 1, yb + 11, DP - .01)).Shape()
    nuevos = [e1, e2, pas, filete, tuerca, *ar]; fijo = [i1, i2, i3, it_] + ribs + [i for i, (s, lo, hi) in enumerate(S) if np.abs(lo - [730, 560.5, 3080]).max() < 2]
    print('salen', len(ribs), 'nervios, EN3 y taco | pasador Y', PUNTA, round(yb, 1), 'largo', round(yb - PUNTA, 1), '| tuerca Y', round(yi - 39, 1), round(yi - 5, 1))
    mov = dict(EN2=e2, pasador=pas, tuerca=tuerca, arandela=ar[0])
    for i, (s, lo, hi) in enumerate(S):
        if i in fijo: continue
        for n, k in mov.items():
            d = dist(s, k)
            if d > 12: continue
            v = BRepAlgoAPI_Common(s, k).Shape(); g = GProp_GProps(); BRepGProp.VolumeProperties_s(v, g)
            print(n, 'a', lo.round(0), hi.round(0), 'luz', round(d, 1), 'interferencia mm3', round(g.Mass()))
    print('EN1 a EN2', round(dist(e1, e2), 1), '| EN1 a pasador', round(dist(e1, pas), 1))
    larg = [s for s, lo, hi in S if hi[2] < 3035]
    print('giro ±15: EN2 a tubos del carro', [round(min(dist(l, giro(e2, a)) for l in larg), 1) for a in (-15, 0, 15)])
    R = caja((560, 960), (540, 730), (2880, 3480)); fig = plt.figure(figsize=(11, 6))
    rec = lambda s: BRepAlgoAPI_Common(s, R).Shape()
    vec = [rec(s) for i, (s, lo, hi) in enumerate(S) if i not in fijo and not (lo[1] < 509 or hi[1] < 609 and lo[0] > 600)]
    hoy = [S[i][0] for i in fijo]
    for j, piezas in enumerate((hoy, nuevos)):
        ax = fig.add_subplot(1, 2, j + 1, projection='3d', proj_type='ortho'); T = [(figuras.tri(s), '#9aa2a9', .22) for s in vec if TopoDS_Iterator(s).More()]
        T += [(figuras.tri(rec(s)), ('#2f6b4f' if k == 0 else '#c9a227' if k < 4 else '#6f8f7f') if j == 0 else ('#c8102e' if k < 2 else '#8a9299' if k == 2 else '#e8a33d'), 1.) for k, s in enumerate(piezas)]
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


if __name__ == "__main__": main(*sys.argv[1:3])
