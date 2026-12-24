"""STEP del puente en la copia local: uno por display state del maestro y uno por conjunto. No guarda ningún documento.

python exportar.py <raíz> <salida> ds [estado ...]      python exportar.py <raíz> <salida> conj [filtro ...]
Control: piezas visibles en SolidWorks contra piezas del árbol del STEP.
"""
import glob
import os
import re
import sys
import time

import crear_perfil as cp
from contar_step import contar
from crear_perfil import como

sys.stdout.reconfigure(encoding="utf-8")
RAIZ, SAL, MODO, SOLO = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3], sys.argv[4:]


def visibles(ens) -> int:
    """Piezas con cuerpo sólido que se ven: ni ellas ni ninguno de sus conjuntos están ocultos o suprimidos."""
    def baja(c) -> int:
        if c.GetSuppression2() == 0 or c.Visible != 1:
            return 0
        hijos = c.GetChildren()
        if hijos:
            return sum(baja(como("IComponent2", h)) for h in hijos)
        return 1 if c.GetBodies3(0, None)[0] else 0
    return sum(baja(como("IComponent2", c)) for c in ens.GetComponents(True))


def uno(sw, asm, destino: str) -> None:
    ens = como("IAssemblyDoc", asm)
    t0 = time.time()
    v = visibles(ens)
    asm.ClearSelection2(True)
    ok, err, av = asm.Extension.SaveAs3(destino, 0, 1, None, None, 0, 0)
    s = sum(contar(destino).values()) if os.path.exists(destino) else 0
    print("OK" if ok and err == 0 and s == v else "FALLA", os.path.basename(destino), "| piezas visibles", v, "| piezas en el STEP", s,
          "| MB", round(os.path.getsize(destino) / 1e6, 1) if s else 0, "| error", err, "aviso", av, "| s", round(time.time() - t0), flush=True)


os.makedirs(SAL, exist_ok=True)
sw, propio = cp.conectar()
try:
    sw.SetUserPreferenceIntegerValue(75, 214)                 # swStepAP
    if MODO == "ds":
        lista = [os.path.join(RAIZ, "10.03 - Scrapper.SLDASM")]
    else:
        lista = [a for a in sorted(glob.glob(RAIZ + r"\**\*.SLDASM", recursive=True)) if not re.search(r"\\Nesting\\|\\Comerciales\\Buloner|~\$|10\.03 - Scrapper\.SLDASM|ArregloHEB", a)]
        lista = [a for a in lista if not SOLO or any(s in a for s in SOLO)]
    for a in lista:
        d, err, av = sw.OpenDoc6(a, 2, 1, "", 0, 0)
        asm = como("IModelDoc2", d)
        como("IAssemblyDoc", asm).ResolveAllLightWeightComponents(False)
        base = os.path.splitext(os.path.basename(a))[0]
        if MODO == "ds":
            cfg = como("IConfiguration", asm.GetActiveConfiguration())
            for e in SOLO or cfg.GetDisplayStates():
                print("estado", repr(e), "aplicado", cfg.ApplyDisplayState(e))
                vias = [como("IComponent2", c) for c in como("IAssemblyDoc", asm).GetComponents(True) if como("IComponent2", c).Name2.startswith("10.03.03 - Vía")]
                if "Sin Vias" in e and any(c.Visible == 1 for c in vias):   # el estado del modelo las deja a la vista, contra su nombre
                    for c in vias:
                        c.Visible = 0
                    print("vías ocultas solo para exportar, el modelo no se guarda", [c.Visible for c in vias])
                uno(sw, asm, os.path.join(SAL, f"{base} - {e.strip()}.STEP"))
        else:
            uno(sw, asm, os.path.join(SAL, base + ".STEP"))
            sw.CloseAllDocuments(True)
finally:
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
