"""Interferencias de la opción B (grapa, suplemento, asiento ampliado, bulón y llave) con el STEP 10.03 (cinta FLB + UCP), 11/12.
Marco: xd desde el eje del poste hacia la punta del ala, y desde la cara inferior de la UPN (= cara superior del asiento del STEP, sin calce),
z desde el eje del poste. Uso: python interferencias_step.py "10.03 - Scrapper.STEP" interferencias_step.json"""
# Para cada apoyo deslizante: intersección real (booleana) de los sólidos del STEP con la caja de la grapa + bulón.
import sys, json
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TCollection import TCollection_ExtendedString
from OCP.OCP.collections import Sequence_TDF_Label as Seq
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.gp import gp_Pnt
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
doc = TDocStd_Document(TCollection_ExtendedString("doc"))
r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(sys.argv[1]); r.Transfer(doc)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
SOL = []
def name(lab):
    n = TDataStd_Name(); return n.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), n) else ''
def walk(lab, loc, nm0):
    if st.IsReference_s(lab):
        rl = TDF_Label(); st.GetReferredShape_s(lab, rl); walk(rl, loc.Multiplied(st.GetLocation_s(lab)), name(rl)); return
    if st.IsAssembly_s(lab):
        q = Seq(); st.GetComponents_s(lab, q)
        for i in range(1, q.Length() + 1): walk(q.Value(i), loc, nm0)
        return
    ex = TopExp_Explorer(st.GetShape_s(lab).Moved(loc), TopAbs_SOLID)
    while ex.More(): SOL.append((name(lab) or nm0, ex.Current())); ex.Next()
q = Seq(); st.GetFreeShapes(q)
for i in range(1, q.Length() + 1): walk(q.Value(i), TopLoc_Location(), '')
def bb(s):
    b = Bnd_Box(); BRepBndLib.Add_s(s, b); a, c = b.CornerMin(), b.CornerMax(); return a.X(), a.Y(), a.Z(), c.X(), c.Y(), c.Z()
B = [(n, s, bb(s)) for n, s in SOL]
AV = [b for b in B if 'Apoyo Vertical_Movil' in b[0]]
AH = [b for b in B if 'Apoyo Horizontal' in b[0]]
# volúmenes a chequear, en el marco del plano (xd, y desde la cara superior del asiento, z desde el eje del poste)
CAJAS = {'asiento ampliado (xd 50…95, y −19,05…−6,35, z ±100)': (50, 95, -19.05, -6.36, -100, 100),
         'grapa+suplemento+cabeza (xd 20…95, y −6,35…42,4, z ±45)': (20, 95, -6.35, 42.4, -45, 45),
         'paso del bulón y llave por arriba (xd 46…90, y 42,4…120, z ±25)': (46, 90, 42.4, 120, -25, 25),
         'tuerca, punta del bulón y llave por abajo (xd 46…90, y −50…−19,05, z ±25)': (46, 90, -50, -19.06, -25, 25)}
res = []
for av in AV:
    x0, y0, z0, x1, y1, z1 = av[2]
    sx = 1 if (x0 + x1)/2 > 0 else -1                     # lado: la chapa vertical está hacia +x (sx=1) o −x
    ah = min(AH, key=lambda b: abs((b[2][2]+b[2][5])/2 - (z0+z1)/2) + abs((b[2][0]+b[2][3])/2 - (x0+x1)/2))
    xc = (ah[2][0] + ah[2][3])/2; ya = ah[2][4]; zc = (z0 + z1)/2
    sx = 1 if (x0 + x1)/2 > xc else -1
    for k, (a, b_, c, d, e, f) in CAJAS.items():
        wx = sorted([xc - sx*a, xc - sx*b_]); box = BRepPrimAPI_MakeBox(gp_Pnt(wx[0], ya + c, zc + e), gp_Pnt(wx[1], ya + d, zc + f)).Shape()
        bw = bb(box)
        for n, s, bs in B:
            if bs[0] > bw[3] or bs[3] < bw[0] or bs[1] > bw[4] or bs[4] < bw[1] or bs[2] > bw[5] or bs[5] < bw[2]: continue
            cm = BRepAlgoAPI_Common(s, box).Shape(); g = GProp_GProps(); BRepGProp.VolumeProperties_s(cm, g)
            if g.Mass() > 1.0:
                q0 = bb(cm); xs = sorted([sx*(xc - q0[0]), sx*(xc - q0[3])])
                res.append(dict(apoyo=round(zc), caja=k, pieza=n, vol=round(g.Mass()), xd=[round(v, 1) for v in xs],
                                y=[round(q0[1]-ya, 1), round(q0[4]-ya, 1)], z=[round(q0[2]-zc, 1), round(q0[5]-zc, 1)]))
json.dump(res, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
print(len(AV), 'deslizantes;', len(res), 'interferencias')
