"""Rehace en local los STEP que muestran el apoyo fijo y mide choques cinta-puente. No guarda ningún documento.

python ucp_rehacer.py <copia del puente> <salida> <cajas_puente.json> [choques]
Con "choques" solo mide: sirve para la copia sin corregir.
"""
import json
import os
import sys
import time

from ucp_medir import como, cp
from nudos_step import cortar, hojas

RAIZ, SAL, CAJAS = (os.path.abspath(a) for a in sys.argv[1:4])
assert not SAL.lower().startswith("g:"), "la salida es local"
ESTADOS = ("Puente", "Completo", "Estructural Puente", "Puente + CT Movil + CT Colectora + Sin Vias", "Puente + CT Movil + Sin Vias", "Union Cinta Puente")
T0 = time.time()


def di(*a) -> None:
    print(f"[{time.time() - T0:5.0f} s]", *a, flush=True)


os.makedirs(SAL, exist_ok=True)
sw, propio = cp.conectar()
try:
    sw.SetUserPreferenceIntegerValue(75, 214)                 # swStepAP
    d, err, av = sw.OpenDoc6(os.path.join(RAIZ, "10.03 - Scrapper.SLDASM"), 2, 3, "", 0, 0)
    m = como("IModelDoc2", d)
    ens = como("IAssemblyDoc", m)
    ens.ResolveAllLightWeightComponents(False)
    di("abierto, error", err, "aviso", av, "malos", m.Extension.GetWhatsWrongCount())
    if "choques" not in sys.argv:
        os.makedirs(os.path.join(SAL, "Nudos"), exist_ok=True)
        os.makedirs(os.path.join(SAL, "Conjuntos"), exist_ok=True)
        nudo = next(n for n in json.load(open(CAJAS, encoding="utf-8")) if n["id"] == "UCP-F")
        cortar(sw, hojas(ens), nudo, os.path.join(SAL, "Nudos"))
        di("nudo UCP-F")
        sw.ActivateDoc3(m.GetTitle(), False, 0, 0)
        cfg = como("IConfiguration", m.GetActiveConfiguration())
        nombres = {e.strip(): e for e in cfg.GetDisplayStates()}
        for e in ESTADOS:
            ok = cfg.ApplyDisplayState(nombres[e])
            if "Sin Vias" in e:                               # el estado del modelo deja las vías a la vista, contra su nombre
                for c in (como("IComponent2", c) for c in ens.GetComponents(True)):
                    if c.Name2.startswith("10.03.03 - Vía") and c.Visible == 1:
                        c.Visible = 0
            m.ClearSelection2(True)
            r = m.Extension.SaveAs3(os.path.join(SAL, "Conjuntos", f"10.03 - Scrapper - {e}.STEP"), 0, 1, None, None, 0, 0)
            di(e, "estado", ok, "exportado", r)
    tops = {como("IComponent2", c).Name2: como("IComponent2", c) for c in ens.GetComponents(True)}
    cinta = next(c for n, c in tops.items() if n.startswith("CT MOVIL - REAL"))
    for n, c in tops.items():
        if n.startswith("10.03.01 - Medio Scrapper"):
            for a in (como("IComponent2", x) for x in c.GetChildren()):
                if "Apoyos cinta" in a.Name2:
                    r = ens.ToolsCheckInterference2(2, cp.VARIANT(cp.pythoncom.VT_ARRAY | cp.pythoncom.VT_DISPATCH, [a._oleobj_, cinta._oleobj_]), False)
                    k = r[0] if isinstance(r, tuple) else r
                    di("choque", a.Name2, a.ReferencedConfiguration, len(k or ()), sorted({como("IComponent2", x).Name2.split("/")[-1][:45] for x in k or ()}))
finally:
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
    di("fin")
