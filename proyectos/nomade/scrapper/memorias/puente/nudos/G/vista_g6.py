"""Chapa G6 (refuerzo 80×80 – columna extrema): vista HOY / con nervios y STEP del nudo, desde el STEP real.
Uso: lib/step_recorte.py <step> 800 700 -10369 330 deja /tmp/nodo.brep y /tmp/nodo_n.pkl (sólidos del nudo NS-7 del STEP del 7 dic 2026); python3 vista_g6.py <carpeta>"""
import math, pickle, sys
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.TopoDS import TopoDS_Shape, TopoDS_Iterator, TopoDS
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakePrism
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopLoc import TopLoc_Location
from OCP.gp import gp_Pnt, gp_Vec
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.TDataStd import TDataStd_Name
from OCP.Quantity import Quantity_Color, Quantity_TypeOfColor

OUT = sys.argv[1]
WP = np.array([750.0, 975.0, -10369.0]); TH = math.atan2(0.263, 0.965); T = 6.35
S_END, S_COL, HN = 321.5, 40 / math.sin(TH), 25.0        # extremo del tubo y cara de la columna sobre el eje; alto del nervio
P2 = lambda s, d=0: WP[:2] + s * np.array([math.sin(TH), -math.cos(TH)]) + d * np.array([math.cos(TH), math.sin(TH)])

c = TopoDS_Shape(); BRepTools.Read_s(c, '/tmp/nodo.brep', BRep_Builder())
nom = [n.split('_')[-1] for n in pickle.load(open('/tmp/nodo_n.pkl', 'rb'))]
caja = BRepPrimAPI_MakeBox(gp_Pnt(600, 330, -10520), gp_Pnt(1000, 1050, -10215)).Shape()
it = TopoDS_Iterator(c); S = []
for n in nom:
    S.append((n, BRepAlgoAPI_Common(it.Value(), caja).Shape())); it.Next()


def nervio(lado):
    """Planchuela 25×6,35 horizontal, perpendicular a la columna y apoyada en ella, a la mitad del tramo libre."""
    y = P2((S_COL + S_END) / 2)[1]; x1 = 790 + 100
    return BRepPrimAPI_MakeBox(gp_Pnt(790, y - T / 2, min(WP[2] + lado * T / 2, WP[2] + lado * (T / 2 + HN))), gp_Pnt(x1, y + T / 2, max(WP[2] + lado * T / 2, WP[2] + lado * (T / 2 + HN)))).Shape()


N = [('NERVIO 25x6.35x100', nervio(1)), ('NERVIO 25x6.35x100', nervio(-1))]
COL = {'G6': (.93, .55, .15), 'R': (.36, .54, .78), 'CT': (.62, .66, .70), 'LS': (.80, .83, .86)}


def tri(sh):
    BRepMesh_IncrementalMesh(sh, 0.8); o = []; e = TopExp_Explorer(sh, TopAbs_FACE)
    while e.More():
        f = TopoDS.Face_s(e.Current()); e.Next(); l = TopLoc_Location(); t = BRep_Tool.Triangulation_s(f, l)
        if t is None: continue
        p = np.array([[q.X(), q.Y(), q.Z()] for q in (t.Node(i).Transformed(l.Transformation()) for i in range(1, t.NbNodes() + 1))])
        o += [p[[k - 1 for k in t.Triangle(i).Get()]] for i in range(1, t.NbTriangles() + 1)]
    q = [x for x in o]; o = []                                 # subdivide: matplotlib ordena por triángulo
    while q:
        a = q.pop(); l = [np.linalg.norm(a[i] - a[(i + 1) % 3]) for i in range(3)]; i = int(np.argmax(l))
        if l[i] < 14: o.append(a); continue
        m = (a[i] + a[(i + 1) % 3]) / 2; q += [np.array([a[i], m, a[(i + 2) % 3]]), np.array([m, a[(i + 1) % 3], a[(i + 2) % 3]])]
    return np.array(o)


def escribir(f, piezas):
    d = TDocStd_Document(TCollection_ExtendedString('x')); st = XCAFDoc_DocumentTool.ShapeTool_s(d.Main()); ct = XCAFDoc_DocumentTool.ColorTool_s(d.Main())
    for n, s in piezas:
        l = st.AddShape(s, False); TDataStd_Name.Set_s(l, TCollection_ExtendedString(n))
        ct.SetColor(l, Quantity_Color(*((.85, .1, .1) if 'NERVIO' in n else COL.get(n, (.85, .87, .89))), Quantity_TypeOfColor.Quantity_TOC_RGB), XCAFDoc_ColorType.XCAFDoc_ColorSurf)
    w = STEPCAFControl_Writer(); w.Transfer(d, STEPControl_AsIs); w.Write(f)


escribir(f'{OUT}/NS7-chapa-G6-hoy.step', S); escribir(f'{OUT}/NS7-chapa-G6-con-nervios.step', S + N)

# ---- lámina: 3D hoy, 3D con nervios, alzado acotado
VER = ('G6', 'R', 'CT', 'LS'); M = {n: tri(s) for n, s in S if n in VER}; MN = [tri(s) for _, s in N]
fig = plt.figure(figsize=(16, 7.4), dpi=130)


def tres(pos, con):
    ax = fig.add_axes(pos, projection='3d', proj_type='ortho', computed_zorder=True); L = np.array([.5, -.75, .45]); L = L / np.linalg.norm(L)
    V, C = [], []
    for col, m in [(COL[n], M[n]) for n in VER] + ([((.85, .1, .1), m) for m in MN] if con else []):
        q = m[:, :, [0, 2, 1]]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); a = np.linalg.norm(n, axis=1); k = a > 1e-9
        s = .62 + .38 * np.abs(n[k] @ L) / a[k]; V += list(q[k]); C += [tuple(np.array(col) * x) for x in s]
    ax.add_collection3d(Poly3DCollection(V, facecolors=C, edgecolors='none'))
    ax.set_xlim(690, 970); ax.set_ylim(-10509, -10229); ax.set_zlim(500, 1040); ax.set_box_aspect((280, 280, 540), zoom=1.45); ax.view_init(16, -52); ax.set_axis_off()


tres([-.02, .02, .33, .84], False); tres([.27, .02, .33, .84], True)
fig.text(.14, .93, 'HOY', ha='center', size=17, weight='bold'); fig.text(.43, .93, 'CON NERVIOS PERPENDICULARES', ha='center', size=17, weight='bold', color='#b01515')
ax = fig.add_axes([.60, .05, .39, .86]); ax.set_aspect('equal'); ax.axis('off')
fig.text(.795, .93, 'Alzado: el tramo libre se parte en dos', ha='center', size=17, weight='bold')
ax.fill([710, 790, 790, 710], [500, 500, 915, 915], fc='#d5dade', ec='k'); ax.text(735, 850, 'Columna 80×80', rotation=90, ha='center', va='center', size=12)
ax.fill([690, 810, 810, 690], [915, 915, 925, 925], fc='#e4e8eb', ec='k'); ax.text(750, 934, 'Riel HEB 120', ha='center', size=12)
g = np.array([(40, 70), (50, 60), (70, 60), (168.4, 279.4), (168.4, 389.4), (52.7, 421), (40, 421)]); ax.fill(750 + g[:, 0], 975 - g[:, 1], fc='#f4b469', ec='k', lw=1.4)
b = [P2(S_END, -40), P2(S_END, 40), P2(500, 40), P2(500, -40)]; ax.fill(*zip(*b), fc='#5b8ac7', ec='k', alpha=.55); ax.annotate('Refuerzo 80×80', P2(470, 30), (965, 520), size=12, va='center', arrowprops=dict(arrowstyle='-'))
a0, a1 = P2(S_COL), P2(S_END); ax.plot(*zip(P2(S_COL), P2(500)), 'k-.', lw=.9)
am = P2((S_COL + S_END) / 2); D = (S_END - S_COL) / 2
ax.fill([790, 890, 890, 790], [am[1] - T / 2] * 2 + [am[1] + T / 2] * 2, fc='#b01515', ec='k', zorder=4)
for u, v in ((a0, am), (am, a1)): ax.annotate('', u, v, arrowprops=dict(arrowstyle='<->', color='#1f4e9c', lw=2))
ax.annotate(f'Nervio 25×6,35×100\nuno por cara, horizontal,\nsoldado a columna y chapa', (890, am[1]), (930, 800), color='#b01515', size=12, va='center', arrowprops=dict(arrowstyle='-', color='#b01515'))
ax.text(700, am[1] + 42, f'{D:.0f} mm', color='#1f4e9c', size=13, ha='right', va='center'); ax.annotate('', P2(S_COL + D / 2), (703, am[1] + 42), arrowprops=dict(arrowstyle='->', color='#1f4e9c'))
ax.text(700, am[1] - 42, f'{D:.0f} mm', color='#1f4e9c', size=13, ha='right', va='center'); ax.annotate('', P2(S_END - D / 2), (703, am[1] - 42), arrowprops=dict(arrowstyle='->', color='#1f4e9c'))
ax.plot([790, 790], [554, 905], color='#1b7f3b', lw=5); ax.text(700, 600, 'Único borde\nsoldado', color='#1b7f3b', size=12, ha='right', va='center')
ax.annotate('', (788, 600), (703, 600), arrowprops=dict(arrowstyle='->', color='#1b7f3b', lw=1.5))
ax.annotate('Chapa G6\nesp. 6,35 mm', (895, 660), (965, 690), size=12, va='center', arrowprops=dict(arrowstyle='-'))
ax.annotate('', P2(395, 85), P2(475, 85), arrowprops=dict(arrowstyle='-|>', color='k', lw=2.5)); ax.text(*(P2(435, 97)), '98 kN', size=14, weight='bold', va='center')
ax.set_xlim(610, 1085); ax.set_ylim(485, 950)
fig.savefig(f'{OUT}/NS7-chapa-G6.png', facecolor='w')
