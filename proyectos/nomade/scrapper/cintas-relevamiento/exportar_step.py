"""Exporta a STEP AP214 un ensamble local, que es la entrada de rearmar.py. No guarda el ensamble y repone la preferencia de STEP.

python exportar_step.py <ensamble local> <salida.STEP>
La salida lleva el nombre del ensamble: SolidWorks se lo pone al producto raíz, y rearmar.py lo busca.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bulones-toolbox", "ucp"))
from ucp_medir import como, cp
from ucp_regenerar_util import resolver

VERSION_STEP = 75                                             # swStepAP
ASM, SAL = (os.path.abspath(a) for a in sys.argv[1:3])
assert not ASM.lower().startswith("g:") and not os.path.exists(SAL), "solo copia local y salida nueva"
sw, propio = cp.conectar()
antes = sw.GetUserPreferenceIntegerValue(VERSION_STEP)
try:
    sw.SetUserPreferenceIntegerValue(VERSION_STEP, 214)
    d, err, av = sw.OpenDoc6(ASM, 2, 3, "", 0, 0)
    m, a = como("IModelDoc2", d), como("IAssemblyDoc", d)
    livianos = resolver(a)
    rutas = {como("IComponent2", c).GetPathName() for c in a.GetComponents(False)}
    fuera = sorted(r for r in rutas if not r.lower().startswith(os.path.dirname(ASM).lower()))
    ocultos = [c for c in (como("IComponent2", x) for x in a.GetComponents(False)) if c.Visible == 0]
    for c in ocultos:                                         # el STEP no lleva lo oculto; se muestra solo en memoria
        c.Visible = 1
    siguen = sum(como("IComponent2", c).IsHidden(False) for c in a.GetComponents(False))
    m.ClearSelection2(True)
    r = m.Extension.SaveAs3(SAL, 0, 1, None, None, 0, 0)
    print("error", err, "| aviso", av, "| livianos", livianos, "| componentes", len(a.GetComponents(False)), "| de otra carpeta", len(fuera), fuera[:3], "| mostrados", len(ocultos), "| siguen ocultos", siguen, "| exportado", r[0], os.path.getsize(SAL))
finally:
    sw.CloseAllDocuments(True)
    sw.SetUserPreferenceIntegerValue(VERSION_STEP, antes)
    if propio:
        sw.ExitApp()
