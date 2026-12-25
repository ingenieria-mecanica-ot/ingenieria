"""Foto del puente completo: errores, archivos cargados y cada pieza con su lugar. No guarda. python bul_puente.py <raíz> <salida.json>"""
import collections, json, os, sys, time
import crear_perfil as cp
from crear_perfil import como
sys.stdout.reconfigure(encoding="utf-8")
raiz, t0 = os.path.abspath(sys.argv[1]), time.time()
sw, propio = cp.conectar()
try:
    d, e, av = sw.OpenDoc6(os.path.join(raiz, "10.03 - Scrapper.SLDASM"), 2, 3, "", 0, 0)
    m, asm = como("IModelDoc2", d), como("IAssemblyDoc", d)
    asm.ResolveAllLightWeightComponents(False)
    print("abierto", round(time.time() - t0), "s | err", e, "av", av, flush=True)
    w = m.Extension.GetWhatsWrongCount()
    r = []
    for c in asm.GetComponents(False):
        c = como("IComponent2", c); s = c.GetSuppression2()
        t = como("IMathTransform", c.Transform2).ArrayData if s and c.Transform2 else ()
        r.append((c.Name2, c.GetPathName(), c.ReferencedConfiguration, s, c.IsFixed(), [round(x, 6) + 0.0 for x in t[:12]]))
    json.dump({"malos": w, "err": e, "kg": m.Extension.CreateMassProperty().Mass, "comp": r}, open(sys.argv[2], "w", encoding="utf-8"))
    fuera = collections.Counter(p for _, p, *_ in r if not p.lower().startswith(raiz.lower()))
    print("componentes", len(r), "| malos", w, "| fuera de la copia:", fuera, "| s", round(time.time() - t0))
    sw.CloseAllDocuments(True)
finally:
    if propio: sw.ExitApp()
