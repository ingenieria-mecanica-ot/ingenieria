"""Recorrido queda libre para arrastrar: la relación de límites del cilindro se suprime solo ahí. python soltar.py <raíz> guardar|probar

guardar: suprime y guarda. probar: abre de nuevo, mueve el redler en los dos sentidos con reconstrucción completa y vuelve; no guarda.
"""
import os
import sys

import numpy as np

import crear_perfil as cp
from crear_perfil import como, controlar, exigir
from movil import CIL, matriz

sys.stdout.reconfigure(encoding="utf-8")
sw, propio = cp.conectar()
try:
    d, err, _ = sw.OpenDoc6(os.path.join(sys.argv[1], "10.04 - Carro Redler.SLDASM"), 2, 1, "Recorrido", 0, 0)
    asm = como("IModelDoc2", d)
    ens = como("IAssemblyDoc", asm)
    ens.ResolveAllLightWeightComponents(False)
    exigir(err == 0 and asm.ConfigurationManager.ActiveConfiguration.Name == "Recorrido", "Abre en Recorrido")
    C = {como("IComponent2", c).Name2: como("IComponent2", c) for c in ens.GetComponents(True)}
    eng, mu = C["10.04.05 - Enganches Redler-1"], como("IMathUtility", sw.GetMathUtility())

    def largo() -> float:
        return float(np.linalg.norm(matriz(C[CIL + "1"])[1] - matriz(C[CIL + "4"])[1]))

    if sys.argv[2] == "guardar":
        f = como("IFeature", next(o for o in cp.operaciones(asm) if o.GetTypeName2() == "MateGroup").GetFirstSubFeature())
        while f.Name != "Cilindro - límites de carrera":
            f = como("IFeature", f.GetNextSubFeature())
        f.SetSuppression2(0, 1, None)
    else:
        for grados in (3, -3, -3, 3):
            t = como("IMathTransform", eng.Transform2).ArrayData
            a = np.radians(grados)
            R = np.array(t[:9]).reshape(3, 3) @ np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])
            antes = largo()
            eng.SetTransformAndSolve3(mu.CreateTransform(cp.VARIANT(cp.pythoncom.VT_ARRAY | cp.pythoncom.VT_R8, [*R.ravel().tolist(), *t[9:]])), True)
            asm.ForceRebuild3(False)
            controlar(abs(largo() - antes) > 20, f"giro pedido {grados}°: cilindro de {antes:.1f} a {largo():.1f} mm, avisos {asm.Extension.GetWhatsWrongCount()}")
    libres = [n for n, c in C.items() if c.GetSuppression2() and c.GetConstrainedStatus() != 3]
    controlar(asm.Extension.GetWhatsWrongCount() == 0 and len(libres) == 6, f"piezas con movimiento {len(libres)} (redler, enganches, 2 cilindros), largo {largo():.2f}")
    if sys.argv[2] == "guardar":
        ok, err, av = asm.Save3(1, 0, 0)
        controlar(ok and err == 0, f"Guardado (error {err}, aviso {av})")
finally:
    if propio:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
print("Resumen:", cp.CUENTA)
