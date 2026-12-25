"""El lateral HEB120 del puente pasa a leer las variables de su propio V_Actual. Controla cotas, volumen, caras y peso, y que el archivo de variables no cambie. python vars_heb.py <V_Actual puente>"""
import os
import sys

import crear_perfil as cp
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
raiz = os.path.abspath(sys.argv[1])
a = raiz + r"\10.03.01\10.03.01.01 - Perfiles\10.03.01.01 - Lateral HEB120.SLDPRT"
v = raiz + r"\10.03.01\10.03.01 - Variables.txt"
texto = open(v, "rb").read()


def medidas(d) -> tuple:
    m, e = d.Extension.CreateMassProperty(), d.GetEquationMgr()
    kg = m.Mass
    cuerpos = [como("IBody2", b) for b in como("IPartDoc", d).GetBodies2(-1, False) or ()]
    cotas = {e.Equation(i).split("=")[0].strip(): round(e.Value(i), 6) for i in range(e.GetCount())}
    return round(kg, 5), round(m.Volume * 1e9, 2), sum(b.GetFaceCount() for b in cuerpos), {k: x for k, x in cotas.items() if "@" in k or k in ('"AnchoModulo"', '"VueloLS"', '"SolapeLS"') or "HEB120" in k}


sw, propio = cp.conectar()
try:
    d = como("IModelDoc2", sw.OpenDoc6(a, 1, 1, "", 0, 0)[0])
    antes, e = medidas(d), d.GetEquationMgr()
    e.LinkToFile = False
    e.FilePath, e.LinkToFile = v, True
    e.UpdateValuesFromExternalEquationFile()
    d.ForceRebuild3(False)
    igual = medidas(d) == antes and d.Extension.GetWhatsWrongCount() == 0
    print("igual que antes", igual, antes[:3], medidas(d)[:3])
    if igual:
        print("guardado", d.Save3(1, 0, 0))
    sw.CloseAllDocuments(True)
    d = como("IModelDoc2", sw.OpenDoc6(a, 1, 3, "", 0, 0)[0])
    e = d.GetEquationMgr()
    print("Resumen:", "OK" if igual and e.LinkToFile and e.FilePath.lower() == v.lower() and medidas(d) == antes and open(v, "rb").read() == texto else "FALLA", e.FilePath, "| ecuaciones", e.GetCount())
finally:
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
