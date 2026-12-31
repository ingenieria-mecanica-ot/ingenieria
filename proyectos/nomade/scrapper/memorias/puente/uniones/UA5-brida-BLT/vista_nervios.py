"""HOY / PROPUESTA de la brida BLT-G con los dos nervios G3 (D-136): lámina PNG y STEP. Uso: vista_nervios.py SALIDA
Entrada: /tmp/nodo.brep y /tmp/nodo_n.pkl, hechos con lib/step_recorte.py (centro -750 -962 -10180, radio 260)."""
import sys, pickle
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.BRepTools import BRepTools
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakePrism
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.TopoDS import TopoDS, TopoDS_Shape, TopoDS_Iterator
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

OUT = sys.argv[1]; XE, YE, ZG = -750.0, -975.0, -10183.55          # eje del larguero y cara de la placa G
H, L, T, CO, FIN = 60.0, 120.0, 12.7, 10.0, 20.0                   # nervio G3
PF = [(CO, 0), (H, 0), (H, FIN), (FIN, L), (0, L), (0, CO)]                  # (separación del larguero, distancia a la placa)

c = TopoDS_Shape(); BRepTools.Read_s(c, '/tmp/nodo.brep', BRep_Builder())
nom = [n.split('_')[-1] for n in pickle.load(open('/tmp/nodo_n.pkl', 'rb'))]
caja = BRepPrimAPI_MakeBox(gp_Pnt(-960, -1125, -10260), gp_Pnt(-560, -700, -9990)).Shape(); it = TopoDS_Iterator(c); S = []
for n in nom:
    if n in ('LI-E', 'BLT - G', 'BLT - G - G1', 'BLT - G - G2', 'BLT - UT') or n == 'PreviewCfg':
        S.append((n, BRepAlgoAPI_Common(it.Value(), caja).Shape()))
    it.Next()


def nervio(d):
    q = [(XE - T / 2, YE - 60 - a, ZG + z) if d == 'abajo' else (XE - 60 - a, YE - T / 2, ZG + z) for a, z in PF]
    w = BRepBuilderAPI_MakePolygon(); [w.Add(gp_Pnt(*p)) for p in q]; w.Close()
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(w.Wire()).Face(), gp_Vec(*((T, 0, 0) if d == 'abajo' else (0, T, 0)))).Shape()


N = [('NERVIO BLT-G3', nervio('abajo')), ('NERVIO BLT-G3', nervio('costado'))]
COL = {'LI-E': (.62, .70, .80), 'BLT - G': (.93, .74, .42), 'BLT - G - G1': (.55, .72, .58), 'BLT - G - G2': (.55, .72, .58), 'BLT - UT': (.72, .74, .77), 'PreviewCfg': (.35, .37, .40)}


def tri(sh):
    BRepMesh_IncrementalMesh(sh, 0.8); o = []; e = TopExp_Explorer(sh, TopAbs_FACE)
    while e.More():
        f = TopoDS.Face_s(e.Current()); e.Next(); l = TopLoc_Location(); t = BRep_Tool.Triangulation_s(f, l)
        if t is None: continue
        p = np.array([[q.X(), q.Y(), q.Z()] for q in (t.Node(i).Transformed(l.Transformation()) for i in range(1, t.NbNodes() + 1))])
        o += [p[[k - 1 for k in t.Triangle(i).Get()]] for i in range(1, t.NbTriangles() + 1)]
    q, o = o, []                                                   # subdivide: matplotlib ordena por triángulo
    while q:
        a = q.pop(); l = [np.linalg.norm(a[i] - a[(i + 1) % 3]) for i in range(3)]; i = int(np.argmax(l))
        if l[i] < 12: o.append(a); continue
        m = (a[i] + a[(i + 1) % 3]) / 2; q += [np.array([a[i], m, a[(i + 2) % 3]]), np.array([m, a[(i + 1) % 3], a[(i + 2) % 3]])]
    return np.array(o).reshape(-1, 3, 3)


def escribir(f, piezas):
    d = TDocStd_Document(TCollection_ExtendedString('x')); st = XCAFDoc_DocumentTool.ShapeTool_s(d.Main()); ct = XCAFDoc_DocumentTool.ColorTool_s(d.Main())
    for n, s in piezas:
        l = st.AddShape(s, False); TDataStd_Name.Set_s(l, TCollection_ExtendedString(n))
        ct.SetColor(l, Quantity_Color(*((.85, .1, .1) if 'NERVIO' in n else COL[n]), Quantity_TypeOfColor.Quantity_TOC_RGB), XCAFDoc_ColorType.XCAFDoc_ColorSurf)
    w = STEPCAFControl_Writer(); w.Transfer(d, STEPControl_AsIs); w.Write(f)


escribir(f'{OUT}/UA5-brida-BLT-hoy.step', S); escribir(f'{OUT}/UA5-brida-BLT-con-nervios.step', S + N)

M = [(COL[n], tri(s)) for n, s in S]; MN = [((.85, .1, .1), tri(s)) for _, s in N]
fig = plt.figure(figsize=(17, 13), dpi=110)


def tres(pos, con):
    ax = fig.add_axes(pos, projection='3d', proj_type='ortho'); lz = np.array([-.5, -.75, -.45]); lz /= np.linalg.norm(lz); V, C = [], []
    for col, m in M + (MN if con else []):
        if not len(m): continue
        q = m[:, :, [0, 2, 1]] * [1, -1, 1]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); a = np.linalg.norm(n, axis=1); k = a > 1e-9
        s = .6 + .4 * np.abs(n[k] @ lz) / a[k]; V += list(q[k]); C += [tuple(np.array(col) * x) for x in s]
    ax.add_collection3d(Poly3DCollection(V, facecolors=C, edgecolors='none'))
    ax.set_xlim(-940, -560); ax.set_ylim(9990, 10260); ax.set_zlim(-1125, -745); ax.set_box_aspect((380, 270, 380), zoom=1.35); ax.view_init(-20, -128); ax.set_axis_off()


tres([.0, .47, .5, .48], False); tres([.5, .47, .5, .48], True)
fig.text(.25, .955, 'HOY', ha='center', size=20, weight='bold'); fig.text(.75, .955, 'NUEVO: dos nervios BLT-G3 (rojo)', ha='center', size=20, weight='bold', color='#b01515')


def cota(ax, a, b, t, dx=0, dy=0, rot=0):
    ax.annotate('', a, b, arrowprops=dict(arrowstyle='<->', color='#1f4e9c', lw=1.3)); ax.text((a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy, t, color='#1f4e9c', size=12, ha='center', va='center', rotation=rot)


# frente: vista desde el puente; el lado de G1 queda a la derecha
ax = fig.add_axes([.02, .02, .44, .42]); ax.set_aspect('equal'); ax.axis('off')
fig.text(.24, .445, 'Frente, visto desde el puente (G3 costado: lado opuesto a G1)', ha='center', size=15, weight='bold')
R = lambda x, y, w, h, **k: ax.add_patch(plt.Rectangle((x, y), w, h, ec='k', **k))
R(0, 0, 300, 325, fc='#f4dcae'); R(90, 65, 120, 120, fc='#9fb3cc'); R(96.35, 71.35, 107.3, 107.3, fc='w')
R(143.65, 185, 12.7, 130, fc='#8cb894'); R(210, 118.65, 80, 12.7, fc='#8cb894'); R(143.65, 5, 12.7, 60, fc='#b01515'); R(30, 118.65, 60, 12.7, fc='#b01515')
for u in (-95, 95, -46.27, 46.27):
    for v in ((-72.5, 72.5) if abs(u) == 95 else (-107.5, 107.5)): ax.add_patch(plt.Circle((150 + u, 137.5 + v), 18.5, fc='#cfd3d8', ec='k'))
ax.text(150, 325 + 8, 'G2', ha='center'); ax.text(305, 125, 'G1', va='center'); ax.text(150, 125, 'Larguero\n120×120', ha='center', va='center', size=11)
cota(ax, (0, -14), (143.65, -14), '143.65', dy=-9); cota(ax, (156.35, -14), (300, -14), '143.65', dy=-9); cota(ax, (-14, 0), (-14, 118.65), '118.65', dx=-9, rot=90); cota(ax, (0, 103), (30, 103), '30', dy=-9)
ax.annotate('G3 inferior', (152, 12), (330, 12), color='#b01515', size=13, va='center', arrowprops=dict(arrowstyle='->', color='#b01515')); ax.annotate('G3 costado', (60, 128), (-95, 215), color='#b01515', size=13, va='center', ha='center', arrowprops=dict(arrowstyle='->', color='#b01515'))
ax.set_xlim(-130, 400); ax.set_ylim(-35, 345)

# pieza
ax = fig.add_axes([.53, .02, .45, .42]); ax.set_aspect('equal'); ax.axis('off')
fig.text(.755, .445, 'Nervio BLT-G3: chapa ½″ (12.7 mm) F-24, 8 iguales', ha='center', size=15, weight='bold')
ax.add_patch(plt.Rectangle((-T, -25), T, 100, fc='#f4dcae', ec='k')); ax.add_patch(plt.Rectangle((0, 60), 155, 6.35, fc='#9fb3cc', ec='k'))
ax.fill([z for a, z in PF], [60 - a for a, z in PF], fc='#e8a3a3', ec='#b01515', lw=2)
ax.text(-T / 2, 79, 'Placa BLT-G', ha='right', size=12); ax.text(110, 73, 'Pared del larguero', ha='center', size=12)
cota(ax, (0, -12), (20, -12), '20', dy=-6); cota(ax, (0, 48), (10, 48), '10', dx=14, dy=-4); cota(ax, (5, 50), (5, 60), ''); cota(ax, (127, 40), (127, 60), '20', dx=6, rot=90)
cota(ax, (-22, 0), (-22, 60), '60', dx=-5, rot=90); cota(ax, (0, 86), (120, 86), '120', dy=5)
ax.text(76, 8, 'Filete 6 mm a ambos lados,\ncontra la placa y contra el larguero.\nChaflán 10×10 en el rincón.', size=12, va='center')
ax.set_xlim(-40, 160); ax.set_ylim(-30, 95)
fig.savefig(f'{OUT}/UA5-nervios-HOY-PROPUESTA.png')
