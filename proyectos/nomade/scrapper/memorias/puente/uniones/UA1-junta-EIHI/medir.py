"""Medición en el STEP de la junta del larguero inferior (UA-1): agujeros de EI y HI (caras cilíndricas),
contorno de cada chapa, extremos de los largueros LI-E / LI-H y bulones.
Uso: python3 medir.py <scrapper.step>  ->  geom.json (en esta carpeta). Ejes del STEP: x lateral, y vertical, z luz."""
import json, sys
from pathlib import Path
import numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

AQUI = Path(__file__).resolve().parent


def nombre(lab):
    a = TDataStd_Name()
    return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else ''


def main(f):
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
        nom = nombre(lab)
        if not any(k in nom for k in ('EI_EI', 'HI_HI', 'LI-E', 'LI-H', 'bolt', 'Nut', 'Washer')):
            return
        sh = st.GetShape_s(lab).Moved(loc)
        b = Bnd_Box(); BRepBndLib.Add_s(sh, b); x0, y0, z0, x1, y1, z1 = b.Get()
        if abs((x0 + x1) / 2 + 750) > 60 or abs((y0 + y1) / 2 + 975) > 200 or min(abs(z0), abs(z1)) > 500 and not ('LI' in nom):
            return
        cil = []
        fe = TopExp_Explorer(sh, TopAbs_FACE)
        while fe.More():
            fa = TopoDS.Face_s(fe.Current()); fe.Next()
            s = BRepAdaptor_Surface(fa)
            if s.GetType() == GeomAbs_Cylinder:
                c = s.Cylinder(); p = c.Location(); d = c.Axis().Direction()
                cil.append(dict(r=c.Radius(), p=[p.X(), p.Y(), p.Z()], d=[d.X(), d.Y(), d.Z()]))
        out.append(dict(pieza=nom, caja=[x0, y0, z0, x1, y1, z1], cil=cil if ('EI' in nom or 'HI' in nom) else len(cil)))

    roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
    for i in range(1, roots.Length() + 1):
        walk(roots.Value(i), TopLoc_Location())
    json.dump(out, open(AQUI / 'geom.json', 'w'), indent=0)
    print(len(out), 'piezas')


if __name__ == '__main__':
    main(sys.argv[1])
