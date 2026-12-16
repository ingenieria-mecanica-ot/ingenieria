"""Vista isométrica de las piezas del STEP alrededor de un punto (para reconocer la geometría de cada nudo).
Uso: python3 step_vista.py <scrapper.step> <salida.png> x y z [radio]   (coordenadas del STEP, mm)"""
import sys
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.BRep import BRep_Tool
from OCP.TopoDS import TopoDS
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
import pickle, os

CACHE = '/tmp/step/solidos.pkl'


def nombre(lab):
    a = TDataStd_Name()
    return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else ''


def solidos(f):
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, 'rb'))
    doc = TDocStd_Document(TCollection_ExtendedString('d'))
    r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(f); r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    out = []

    def walk(lab, loc):
        if st.IsReference_s(lab):
            ref = TDF_Label(); st.GetReferredShape_s(lab, ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(lab))); return
        if st.IsAssembly_s(lab):
            seq = TDF_LabelSequence(); st.GetComponents_s(lab, seq)
            for i in range(1, seq.Length() + 1):
                walk(seq.Value(i), loc)
            return
        sh = st.GetShape_s(lab).Moved(loc)
        ex = TopExp_Explorer(sh, TopAbs_SOLID)
        while ex.More():
            so = ex.Current(); ex.Next()
            BRepMesh_IncrementalMesh(so, 2.0)
            tris = []
            fe = TopExp_Explorer(so, TopAbs_FACE)
            while fe.More():
                fa = TopoDS.Face_s(fe.Current()); fe.Next()
                l = TopLoc_Location(); T = BRep_Tool.Triangulation_s(fa, l)
                if T is None:
                    continue
                tr = l.Transformation()
                P = [T.Node(i).Transformed(tr) for i in range(1, T.NbNodes() + 1)]
                P = np.array([[p.X(), p.Y(), p.Z()] for p in P])
                for k in range(1, T.NbTriangles() + 1):
                    a, b, c = T.Triangle(k).Get()
                    tris.append(P[[a - 1, b - 1, c - 1]])
            out.append((nombre(lab), np.array(tris)))
    roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
    for i in range(1, roots.Length() + 1):
        walk(roots.Value(i), TopLoc_Location())
    pickle.dump(out, open(CACHE, 'wb'))
    return out


NOMBRES = {}


def _recorte(tri, lo, hi):
    """Recorte de un polígono contra la caja [lo, hi] (Sutherland–Hodgman, 6 planos)."""
    P = list(tri)
    for ax in range(3):
        for lim, sg in ((lo[ax], 1), (hi[ax], -1)):
            Q = []
            for k in range(len(P)):
                a, b = P[k], P[(k + 1) % len(P)]
                da, db = sg * (a[ax] - lim), sg * (b[ax] - lim)
                if da >= 0:
                    Q.append(a)
                if da * db < 0:
                    Q.append(a + (b - a) * da / (da - db))
            P = Q
            if not P:
                return np.zeros((0, 3))
    return np.array(P)


def vista(f, png, c, R=350, elev=25, azim=-60, titulo=''):
    S = solidos(f)
    c = np.array(c, float)
    fig = plt.figure(figsize=(8, 8)); ax = fig.add_subplot(projection='3d')
    col = {}
    pal = plt.cm.tab20(np.linspace(0, 1, 20))
    for nom, T in S:
        if len(T) == 0:
            continue
        cen = T.reshape(-1, 3)
        lo, hi = T.min(axis=1), T.max(axis=1)              # triángulos cuya caja toca el cubo (barras largas incluidas)
        T2 = T[np.all((lo <= c + R) & (hi >= c - R), axis=1)]
        T2 = [p for p in (_recorte(t, c - R, c + R) for t in T2) if len(p) >= 3]
        if not T2:
            continue
        k = NOMBRES.get(nom.split('_')[-1][:14], nom.split('_')[-1][:14])
        col.setdefault(k, pal[len(col) % 20])
        pc = Poly3DCollection([p[:, [2, 0, 1]] - c[[2, 0, 1]] for p in T2], facecolor=col[k], edgecolor='none', alpha=0.85)
        ax.add_collection3d(pc)
    for k, v in col.items():
        ax.plot([], [], [], color=v, lw=6, label=k)
    ax.legend(fontsize=7, loc='upper left')
    ax.set_xlim(-R, R); ax.set_ylim(-R, R); ax.set_zlim(-R, R)
    ax.set_xlabel('z STEP (largo)'); ax.set_ylabel('x (transv.)'); ax.set_zlabel('y (vert.)')
    ax.view_init(elev, azim); ax.set_title(titulo)
    fig.savefig(png, dpi=160, bbox_inches='tight'); plt.close(fig)


if __name__ == '__main__':
    a = sys.argv
    vista(a[1], a[2], [float(a[3]), float(a[4]), float(a[5])], float(a[6]) if len(a) > 6 else 350,
          titulo=a[7] if len(a) > 7 else '')
