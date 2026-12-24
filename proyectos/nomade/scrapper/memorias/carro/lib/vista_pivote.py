"""HOY / PROPUESTA del pivote del redler (NC-14, lado Y+): nervios EN1-N y larguero alargado. Uso: vista_pivote.py REGION.brep SALIDA"""
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import figuras
from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape, TopoDS_Iterator, TopoDS_Compound
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut
from OCP.gp import gp_Pnt
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs


def caja(x, y, z):                                                       # ejes RISA (X, Y, Z) -> STEP (Y, Z-2300, X)
    return BRepPrimAPI_MakeBox(gp_Pnt(y[0], z[0] - 2300, x[0]), gp_Pnt(y[1], z[1] - 2300, x[1])).Shape()


Y1, Y2 = 604.5625, 620.4375                                              # caras de EN1
NERV = [caja((x - 4.765, x + 4.765), y, (3040, 3090)) for x in (680.0, 820.0) for y in ((Y1 - 32, Y1), (Y2, Y2 + 32))]
EXT = [BRepAlgoAPI_Cut(caja((790, 830), (572.5, 652.5), (2960, 3040)), caja((789, 831), (578.85, 646.15), (2966.35, 3033.65))).Shape(),
       caja((790, 825), (Y1, Y2), (3040, 3090))]                       # larguero M14/M16 +40 mm y esquina derecha de EN1


def main(brep, out):
    c = TopoDS_Shape(); BRepTools.Read_s(c, brep, BRep_Builder()); it = TopoDS_Iterator(c); S = []; R = caja((560, 900), (540, 720), (2880, 3300))
    while it.More():
        s = BRepAlgoAPI_Common(it.Value(), R).Shape(); it.Next()
        if TopoDS_Iterator(s).More(): S.append(s)
    P = []
    for s in S:
        t = figuras.tri(s); 
        if len(t): a = t.reshape(-1, 3); P.append((s, t, a.min(0), a.max(0)))
    for s, _, lo, hi in P:                                               # luz de los nervios a cada pieza vecina
        d = BRepExtrema_DistShapeShape(s, NERV[1]).Value(), BRepExtrema_DistShapeShape(s, NERV[3]).Value(), BRepExtrema_DistShapeShape(s, NERV[0]).Value(), BRepExtrema_DistShapeShape(s, NERV[2]).Value()
        e = BRepExtrema_DistShapeShape(s, EXT[0]).Value()
        if e < 40: print('EXT', lo.round(0), hi.round(0), round(e, 1))
        if min(d) < 40: print(lo.round(0), hi.round(0), np.round(d, 1))
    en1 = next(s for s, _, lo, hi in P if lo[1] > 604 and hi[1] < 621); EXT[1] = BRepAlgoAPI_Cut(EXT[1], en1).Shape()
    fig = plt.figure(figsize=(11, 5.6))
    for j, prop in enumerate((False, True)):
        ax = fig.add_subplot(1, 2, j + 1, projection='3d', proj_type='ortho'); T = [(t, '#9aa2a9' if hi[1] - lo[1] > 30 else ('#2f6b4f' if lo[1] > 604 and hi[1] < 621 else '#c9d3c4'), .28 if not (lo[1] > 604 and hi[1] < 621) and hi[1] - lo[1] < 30 else 1.) for _, t, lo, hi in P]
        if prop: T += [(figuras.tri(s), '#c8102e', 1.) for s in NERV] + [(figuras.tri(s), '#e8a33d', 1.) for s in EXT]
        OO, CC = [], []
        for t, col, al in T:
            q, o = list(t), []
            while q:                                                     # subdivide: matplotlib ordena por triángulo
                a = q.pop(); l = [np.linalg.norm(a[i] - a[(i + 1) % 3]) for i in range(3)]; i = int(np.argmax(l))
                if l[i] < 10: o.append(a); continue
                m = (a[i] + a[(i + 1) % 3]) / 2; q += [np.array([a[i], m, a[(i + 2) % 3]]), np.array([m, a[(i + 1) % 3], a[(i + 2) % 3]])]
            o = np.array(o); n = np.cross(o[:, 1] - o[:, 0], o[:, 2] - o[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; sh = .55 + .45 * abs(n @ np.array([.4, .75, .53]))
            OO.append(o); CC.append(np.c_[np.clip(np.array(matplotlib.colors.to_rgb(col)) * sh[:, None], 0, 1), np.full(len(o), al)])
        ax.add_collection3d(Poly3DCollection(np.concatenate(OO), facecolors=np.concatenate(CC), edgecolors='none'))
        ax.set_xlim(620, 860); ax.set_ylim(490, 730); ax.set_zlim(2940, 3180); ax.set_box_aspect((1, 1, 1)); ax.view_init(24, -48); ax.set_axis_off(); ax.set_title(('HOY', 'PROPUESTA')[prop], fontsize=13, fontweight='bold', color='#1d5c3f')
    plt.subplots_adjust(0, 0, 1, .94, 0, 0); plt.savefig(out + '.png', dpi=200)
    w = STEPControl_Writer(); [w.Transfer(s, STEPControl_AsIs) for s in [p[0] for p in P] + NERV + EXT]; w.Write(out + '.step')


main(*sys.argv[1:3])
