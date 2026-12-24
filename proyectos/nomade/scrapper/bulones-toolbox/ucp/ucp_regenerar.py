"""Busca conjuntos guardados sin regenerar y corrige Apoyos cinta en una copia local, en una sola sesión de SolidWorks.

python ucp_regenerar.py <copia del puente> <copia del carro> <salida> [corregir | buscar]
Guarda solo Apoyos cinta, y solo en la copia. Lo demás se abre en lectura.
"""
import glob
import json
import os
import re
import sys
import time

from ucp_medir import como, cp

PUENTE, CARRO, SAL = (os.path.abspath(a) for a in sys.argv[1:4])
assert not PUENTE.lower().startswith("g:") and not CARRO.lower().startswith("g:"), "solo en copia local"
os.makedirs(SAL, exist_ok=True)
MAESTRO = os.path.join(PUENTE, "10.03 - Scrapper.SLDASM")
PASO = sys.argv[4] if len(sys.argv) > 4 else ""
APOYOS = os.path.join(PUENTE, r"10.03.01\10.03.01.05 - Apoyos cinta\10.03.01.05 - Apoyos cinta.SLDASM")
T0 = time.time()


def di(*a) -> None:
    print(f"[{time.time() - T0:5.0f} s]", *a, flush=True)


def foto(m) -> dict:
    r = {}
    for c in como("IAssemblyDoc", m).GetComponents(False):
        c = como("IComponent2", c)
        t = como("IMathTransform", c.Transform2) if c.GetSuppression2() else None
        r[c.Name2] = (os.path.basename(c.GetPathName()), c.ReferencedConfiguration, c.GetSuppression2() != 0, [round(x, 7) for x in t.ArrayData[:12]] if t else [])
    return r


def movidos(a: dict, b: dict) -> list:
    """Componentes que cambian: posición en mm (más de 0,01), giro, pieza, configuración o supresión."""
    r = [(k, "falta o sobra") for k in a.keys() ^ b.keys()]
    for k in a.keys() & b.keys():
        p, q = a[k], b[k]
        if p[:3] != q[:3]:
            r.append((k, p[:3], q[:3]))
        elif p[3] and (max(abs(x - y) for x, y in zip(p[3][9:], q[3][9:])) > 1e-5 or max(abs(x - y) for x, y in zip(p[3][:9], q[3][:9])) > 1e-5):
            r.append((k, [round((y - x) * 1000, 3) for x, y in zip(p[3][9:], q[3][9:])]))
    return r


def choques(m) -> list:
    g = como("IInterferenceDetectionMgr", como("IAssemblyDoc", m).InterferenceDetectionManager)
    g.TreatCoincidenceAsInterference = False
    r = sorted((sorted(como("IComponent2", c).Name2.split("/")[-1] for c in i.Components), round(i.Volume * 1e9, 1)) for i in (como("IInterference", x) for x in g.GetInterferences() or ()))
    g.Done()
    return r


def abrir(ruta: str, modo: int = 3):
    d, err, av = sw.OpenDoc6(ruta, 2, modo, "", 0, 0)
    m = como("IModelDoc2", d)
    como("IAssemblyDoc", m).ResolveAllLightWeightComponents(False)
    return m, err, av


sw, propio = cp.conectar()
R = {}
try:
    m, err, av = abrir(MAESTRO)
    antes = foto(m)
    R["maestro antes"] = {"err": err, "aviso": av, "malos": m.Extension.GetWhatsWrongCount(), "comp": len(antes)}
    di("maestro antes", R["maestro antes"])
    sw.CloseAllDocuments(True)

    lista = [a for raiz in (PUENTE, CARRO) for a in sorted(glob.glob(raiz + r"\**\*.SLDASM", recursive=True)) if not re.search(r"\\Nesting\\|~\$|10\.03 - Scrapper\.SLDASM", a)]
    for a in lista if PASO != "corregir" else ():
        n = os.path.relpath(a, os.path.dirname(PUENTE))
        try:
            m, err, av = abrir(a)
            for c in m.GetConfigurationNames():
                m.ShowConfiguration2(c)
                w0, f0 = m.Extension.GetWhatsWrongCount(), foto(m)
                m.ForceRebuild3(False)
                mov = movidos(f0, foto(m))
                R[f"{n} | {c}"] = {"err": err, "aviso": av, "malos": [w0, m.Extension.GetWhatsWrongCount()], "cambian": mov[:40], "n": len(mov)}
                if mov or w0 or m.Extension.GetWhatsWrongCount():
                    di("CAMBIA" if mov else "aviso", n, "|", c, "|", len(mov), mov[:4], "| avisos", R[f"{n} | {c}"]["malos"])
        except Exception as e:                                # un conjunto que no abre queda anotado y se sigue
            R[n] = {"error": repr(e)}
            di("ERROR", n, repr(e))
        sw.CloseAllDocuments(True)
    di(0 if PASO == "corregir" else len(lista), "conjuntos revisados")
    if PASO == "buscar":
        sys.exit()

    m, err, av = abrir(APOYOS, 1)
    activa = como("IConfiguration", m.GetActiveConfiguration()).Name
    for c in m.GetConfigurationNames():
        m.ShowConfiguration2(c)
        R["choques antes " + c] = choques(m)
        m.ForceRebuild3(False)
        R["choques después " + c] = choques(m)
        di(c, "choques antes", R["choques antes " + c], "| después", R["choques después " + c])
    m.ShowConfiguration2(activa)
    di("guardado Apoyos cinta", m.Save3(1, 0, 0), "activa", activa)
    sw.CloseAllDocuments(True)

    m, err, av = abrir(MAESTRO)
    f1 = foto(m)
    d1 = movidos(antes, f1)
    m.ForceRebuild3(False)
    d2 = movidos(f1, foto(m))
    R["maestro después"] = {"err": err, "aviso": av, "malos": m.Extension.GetWhatsWrongCount(), "comp": len(f1), "cambian contra antes": d1, "cambian al regenerar": d2[:60], "n regenerar": len(d2)}
    di("maestro después", {k: v for k, v in R["maestro después"].items() if not k.startswith("cambian")}, "| cambian contra antes", len(d1), d1[:8], "| al regenerar", len(d2), d2[:8])
finally:
    json.dump(R, open(os.path.join(SAL, f"regenerar{PASO}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sw.CloseAllDocuments(True)
    if propio:
        sw.ExitApp()
    di("fin")
