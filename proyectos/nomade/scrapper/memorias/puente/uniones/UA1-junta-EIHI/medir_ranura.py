"""UA-1: área de la sección del larguero 120×120 dentro y fuera de las ranuras de EI y HI, medida en el STEP -> ranura.json
Uso: python3 medir_ranura.py <10.03 - Scrapper.STEP descomprimido>"""
import json, sys
from pathlib import Path
import medir as M
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.gp import gp_Pnt

TUBOS = {}


def area(sh, z):
    """Área de la rebanada de 1 mm en z [mm²]."""
    caja = BRepPrimAPI_MakeBox(gp_Pnt(-900, -1100, z), gp_Pnt(-600, -850, z + 1)).Shape()
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(BRepAlgoAPI_Common(sh, caja).Shape(), g)
    return g.Mass()


if __name__ == '__main__':
    doc = M.TDocStd_Document(M.TCollection_ExtendedString('d'))
    r = M.STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(sys.argv[1]); r.Transfer(doc)
    st = M.XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())

    def walk(lab, loc):
        if st.IsReference_s(lab):
            ref = M.TDF_Label(); st.GetReferredShape_s(lab, ref)
            return walk(ref, loc.Multiplied(st.GetLocation_s(lab)))
        if st.IsAssembly_s(lab):
            seq = M.TDF_LabelSequence(); st.GetComponents_s(lab, seq)
            for i in range(1, seq.Length() + 1): walk(seq.Value(i), loc)
            return
        n = M.nombre(lab)
        if 'LI-E' in n or 'LI-H' in n:
            sh = st.GetShape_s(lab).Moved(loc)
            if area(sh, 1000 if 'LI-H' in n else -1000) > 1: TUBOS[n[-4:]] = sh

    roots = M.TDF_LabelSequence(); st.GetFreeShapes(roots)
    for i in range(1, roots.Length() + 1): walk(roots.Value(i), M.TopLoc_Location())
    out = {}
    for k, sh in TUBOS.items():
        s = 1 if k == 'LI-H' else -1
        perfil = {z: round(area(sh, s * z), 1) for z in (100, 150, 200, 300, 370, 378, 382, 390, 400, 450, 600, 1000)}
        out[k] = perfil
    json.dump(out, open(M.AQUI / 'ranura.json', 'w'), indent=0); print(out)
