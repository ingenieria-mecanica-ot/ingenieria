"""Avisos de reconstrucción de un ensamble: operación, código y si es solo advertencia. No guarda. python avisos_puente.py <ensamble>"""
import sys

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
sw, propio = cp.conectar()
try:
    d, err, av = sw.OpenDoc6(sys.argv[1], 2, 3, "", 0, 0)
    asm = como("IModelDoc2", d)
    como("IAssemblyDoc", d).ResolveAllLightWeightComponents(False)
    print("error", err, "aviso al abrir", av, "| avisos", asm.Extension.GetWhatsWrongCount(), flush=True)
    r = asm.Extension.GetWhatsWrong()
    ops, codigos, leves = r[-3:] if isinstance(r, tuple) else ((), (), ())
    for o, c, w in zip(ops or (), codigos or (), leves or ()):
        f = como("IFeature", o)
        print(f.Name, "|", f.GetTypeName2(), "| código", c, "| advertencia", w)
finally:
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
print("Resumen: fin")
