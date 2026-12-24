"""Avisos del árbol del puente. No guarda. python bul_avisos.py <raíz> [reconstruir]"""
import os, sys
import crear_perfil as cp
from crear_perfil import como
sys.stdout.reconfigure(encoding="utf-8")
sw, propio = cp.conectar()
def ver(m, t):
    r = m.Extension.GetWhatsWrong()
    print(t, m.Extension.GetWhatsWrongCount(), [(como("IFeature", f).Name, como("IFeature", f).GetTypeName2(), e, "aviso" if w else "ERROR") for f, e, w in zip(*r[1:4])] if r[0] and r[1] else r, flush=True)
try:
    for raiz in sys.argv[1:]:
        m = como("IModelDoc2", sw.OpenDoc6(os.path.join(raiz, "10.03 - Scrapper.SLDASM"), 2, 3, "", 0, 0)[0])
        como("IAssemblyDoc", m).ResolveAllLightWeightComponents(False)
        print("\n##", raiz); ver(m, "al abrir")
        for c in como("IAssemblyDoc", m).GetComponents(False):
            c = como("IComponent2", c)
            if c.GetPathName().upper().endswith("SLDASM") and c.GetSuppression2():
                d = c.GetModelDoc2()
                if d is not None:
                    d = como("IModelDoc2", d)
                    if d.GetTitle() not in globals().setdefault("vistos", set()):
                        vistos.add(d.GetTitle())
                        if d.Extension.GetWhatsWrongCount(): ver(d, "   " + d.GetTitle())
        vistos.clear()
        sw.CloseAllDocuments(True)
finally:
    if propio: sw.ExitApp()
