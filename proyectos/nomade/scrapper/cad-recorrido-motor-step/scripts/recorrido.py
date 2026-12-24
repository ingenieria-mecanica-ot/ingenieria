"""En la copia local del carro: configuración Recorrido (redler libre entre los límites del cilindro) y las posiciones mínima, actual y máxima.

python recorrido.py <raíz> activar|controlar <configuración>      python recorrido.py <raíz> medir
Una sesión por configuración, abierta directamente en ella: cambiar de configuración varias veces en la misma sesión cierra SolidWorks.
"""
from __future__ import annotations

import csv
import os
import sys

import numpy as np

import crear_perfil as cp
from crear_perfil import anotar, como, controlar, exigir
from movil import ABIERTO, CERRADO, CIL, RED, matriz

sys.stdout.reconfigure(encoding="utf-8")
ACTUAL = 633.8127
LARGOS = {"Recorrido mínimo": CERRADO, "Recorrido actual": ACTUAL, "Recorrido máximo": ABIERTO}
POSICIONES = [CERRADO, 545.4, 570.8, 596.1, ACTUAL, 656.0, 678.0, 700.6, ABIERTO]


def choques(ens) -> list:
    im = como("IInterferenceDetectionMgr", ens.InterferenceDetectionManager)
    im.TreatCoincidenceAsInterference = False
    im.TreatSubAssembliesAsComponents = True
    im.IncludeMultibodyPartInterferences = False
    ch = []
    for i in im.GetInterferences() or ():
        i = como("IInterference", i)
        ch.append((round(i.Volume * 1e9, 1), sorted(como("IComponent2", c).Name2 for c in i.Components)))
    im.Done()
    return [c for c in ch if c[0] > .1]


def main() -> None:
    raiz, paso = os.path.abspath(sys.argv[1]), sys.argv[2]
    g = sys.argv[3] if paso != "medir" else "Recorrido actual"
    sw, propio = cp.conectar()
    try:
        d, err, _ = sw.OpenDoc6(os.path.join(raiz, "10.04 - Carro Redler.SLDASM"), 2, 1, g, 0, 0)
        asm = como("IModelDoc2", d)
        ens, ext = como("IAssemblyDoc", asm), asm.Extension
        ens.ResolveAllLightWeightComponents(False)
        exigir(err == 0 and asm.ConfigurationManager.ActiveConfiguration.Name == g, f"Abre en {g}")
        C = {como("IComponent2", c).Name2: como("IComponent2", c) for c in ens.GetComponents(True)}
        f, rel = como("IFeature", next(o for o in cp.operaciones(asm) if o.GetTypeName2() == "MateGroup").GetFirstSubFeature()), {}
        while f is not None:
            rel[f.Name] = f
            f = como("IFeature", f.GetNextSubFeature())
        angulo, largo, limite = (rel[n] for n in ("Redler - ángulo fijo 30°", "Cilindro - largo entre ojos", "Cilindro - límites de carrera"))
        cota = como("IDimension", como("IDisplayDimension", largo.GetFirstDisplayDimension()).GetDimension2(0))

        def estado() -> str:
            ojos = np.linalg.norm(matriz(C[CIL + "1"])[1] - matriz(C[CIL + "4"])[1]) if C[CIL + "1"].GetSuppression2() else 0
            libres = [n for n, c in C.items() if c.GetSuppression2() and c.GetConstrainedStatus() != 3]
            fijos = [n for n, c in C.items() if c.GetSuppression2() and c.IsFixed()]
            avisos = ext.GetWhatsWrongCount()
            controlar(avisos == 0 and not fijos and bool(libres) == (g == "Recorrido"), f"{g}: avisos {avisos}, FIX {fijos}, piezas con movimiento {len(libres)}, largo entre ojos {ojos:.3f}")
            return f"{ojos:.3f}"

        if paso == "activar":
            (largo if g in LARGOS else limite).SetSuppression2(1, 1, None)
            asm.EditRebuild3()
            angulo.SetSuppression2(0, 1, None)
            asm.ForceRebuild3(False)
            if g in LARGOS:
                exigir(cota.SetSystemValue3(LARGOS[g] / 1000, 1, None) == 0, f"largo {LARGOS[g]}")
                asm.ForceRebuild3(False)
            estado()
            ok, err, av = asm.Save3(1, 0, 0)
            controlar(ok and err == 0, f"Guardado (error {err}, aviso {av})")
        elif paso == "controlar":
            estado()
            ch = choques(ens)
            controlar(not ch, f"{g}: choques {ch[:6]}")
        else:
            filas = []
            R = matriz(C[RED])[0]
            for v in POSICIONES:
                exigir(cota.SetSystemValue3(v / 1000, 1, None) == 0, f"largo {v}")
                asm.ForceRebuild3(False)
                R1, o1 = matriz(C[RED])
                giro = np.degrees(np.arctan2(R1[0][2], R1[0][1]) - np.arctan2(R[0][2], R[0][1]))
                ch = choques(ens)
                filas.append([v, giro, *o1, *R1.ravel(), len(ch)])
                controlar(not ch, f"largo {v}: gira {giro:.3f}°, choques {len(ch)} {ch[:6]}")
            with open("../_control/recorrido.csv", "w", newline="", encoding="utf-8") as h:
                csv.writer(h, delimiter=";").writerows([["largo", "giro", "ox", "oy", "oz", *[f"r{i}{j}" for i in range(3) for j in range(3)], "choques"], *filas])
    finally:
        if propio:
            sw.CloseAllDocuments(True)
            sw.ExitApp()
    print("Resumen:", cp.CUENTA)


if __name__ == "__main__":
    main()
