"""Lee (sin guardar) configuración activa, piezas, relaciones y su estado por configuración. python diagnostico.py <raíz> <salida.json>"""
import json
import os
import sys

import numpy as np

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
raiz, salida = os.path.abspath(sys.argv[1]), sys.argv[2]
sw, propio = cp.conectar()
r = {}
try:
    d, err, av = sw.OpenDoc6(os.path.join(raiz, "10.04 - Carro Redler.SLDASM"), 2, 3, "", 0, 0)
    asm = como("IModelDoc2", d)
    ens = como("IAssemblyDoc", asm)
    ens.ResolveAllLightWeightComponents(False)
    cfgs = list(asm.GetConfigurationNames())
    r["abre"] = [err, av, asm.ConfigurationManager.ActiveConfiguration.Name, cfgs, asm.Extension.GetWhatsWrongCount()]
    r["piezas"] = []
    for c in ens.GetComponents(True):
        c = como("IComponent2", c)
        t = como("IMathTransform", c.Transform2).ArrayData if c.GetSuppression2() else None
        r["piezas"].append([c.Name2, c.GetPathName(), c.GetSuppression2(), c.IsFixed(), c.GetConstrainedStatus(), c.ReferencedConfiguration, list(t) if t else None, list(c.GetBox(False, False) or ()) if t else None])
    r["afuera"] = sorted({como("IComponent2", c).GetPathName() for c in ens.GetComponents(False) if not como("IComponent2", c).GetPathName().lower().startswith(raiz.lower())})
    r["rel"] = []
    f = como("IFeature", next(o for o in cp.operaciones(asm) if o.GetTypeName2() == "MateGroup").GetFirstSubFeature())
    while f is not None:
        x = {"n": f.Name, "t": f.GetTypeName2(), "sup": {g: f.IsSuppressed2(3, cp.VARIANT(cp.pythoncom.VT_ARRAY | cp.pythoncom.VT_BSTR, [g]))[0] for g in cfgs}, "err": f.GetErrorCode2()[0]}
        try:
            m = como("IMate2", f.GetSpecificFeature2())
            x["tipo"], x["alin"] = m.Type, m.Alignment
            x["min"], x["max"] = m.MinimumVariation, m.MaximumVariation
            x["de"] = [como("IComponent2", como("IMateEntity2", m.MateEntity(i)).ReferenceComponent).Name2 for i in range(m.GetMateEntityCount())]
        except Exception as e:
            x["ex"] = str(e)[:80]
        r["rel"].append(x)
        f = como("IFeature", f.GetNextSubFeature())
finally:
    json.dump(r, open(salida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
print("listo", r.get("abre"))
