"""En la copia local del carro: saca todos los FIX del conjunto general y agrega la configuración Recorrido, donde el redler gira según el largo del cilindro.

python movil.py <raíz>

Redler: tres distancias a los planos del conjunto de enganches, al que va abulonado.
Cilindros y tensores: cada ojo es una rótula (centro sobre el eje del agujero de la oreja y a la distancia del plano medio); el vástago desliza en la camisa.
Recorrido: se suprime la relación que fija los 30° y manda la distancia entre ojos, con límites 520 y 723 mm (catálogo Moro, código 70008).
"""
from __future__ import annotations

import os
import sys

import numpy as np

import crear_perfil as cp
from crear_perfil import anotar, como, controlar, exigir

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.abspath(sys.argv[1])
GENERAL = os.path.join(RAIZ, "10.04 - Carro Redler.SLDASM")
CERRADO, ABIERTO = 520.0, 723.0
COINCIDE, CONCENTRICA, PERPENDICULAR, DISTANCIA, CERCANA = 0, 1, 2, 5, 2
CIL, TEN = "Cilindro Moro 70008-", "Tensor Green Pin G-6313 JJ-"
PARES = {"Pistones": [(CIL + "1", CIL + "4"), (CIL + "2", CIL + "3")],
         "Tensores": [(TEN + "2", TEN + "3"), (TEN + "7", TEN + "5"), (TEN + "4", TEN + "1"), (TEN + "8", TEN + "6")]}
ENG, RED = "10.04.05 - Enganches Redler-1", "10.06 - Redler-1"


def matriz(c) -> tuple[np.ndarray, np.ndarray]:
    t = como("IMathTransform", c.Transform2).ArrayData
    return np.array(t[:9]).reshape(3, 3), np.array(t[9:12]) * 1000


def main() -> None:
    sw, propio = cp.conectar()
    try:
        d, err, _ = sw.OpenDoc6(GENERAL, 2, 1, "", 0, 0)
        asm = como("IModelDoc2", d)
        exigir(asm is not None and err == 0, "Abre el general")
        ens, ext, titulo = como("IAssemblyDoc", asm), asm.Extension, os.path.splitext(os.path.basename(GENERAL))[0]
        exigir("Recorrido" not in asm.GetConfigurationNames(), "Recorrido todavía no existe")
        planos = [f.Name for f in cp.operaciones(asm) if f.GetTypeName2() == "RefPlane"][:3]

        def comps() -> dict:
            return {como("IComponent2", c).Name2: como("IComponent2", c) for c in ens.GetComponents(True)}

        def planos_de(c) -> list[str]:
            m = como("IModelDoc2", c.GetModelDoc2())
            return [f.Name for f in cp.operaciones(m) if f.GetTypeName2() == "RefPlane"][:3]

        def agujero(centro: np.ndarray, eje: np.ndarray):
            """Cara cilíndrica de una oreja (EN) cuyo eje pasa por el centro del ojo."""
            for c in ens.GetComponents(False):
                c = como("IComponent2", c)
                if c.GetSuppression2() == 0 or " - EN" not in c.GetPathName():
                    continue
                R, o = matriz(c)
                for b in c.GetBodies3(0, None)[0] or ():
                    for f in como("IBody2", b).GetFaces():
                        f = como("IFace2", f)
                        s = como("ISurface", f.GetSurface())
                        if not s.IsCylinder():
                            continue
                        p = s.CylinderParams
                        a, p0 = np.array(p[3:6]) @ R, (np.array(p[:3]) * 1000) @ R + o
                        if abs(abs(a @ eje) - 1) < 1e-6 and np.linalg.norm(np.cross(centro - p0, eje)) < 1e-2:
                            return f, c.Name2.split("/")[-1]
            raise RuntimeError(f"sin agujero en {centro}")

        def ultima():
            """Última operación de la carpeta de relaciones: la recién creada."""
            f = como("IFeature", next(o for o in cp.operaciones(asm) if o.GetTypeName2() == "MateGroup").GetFirstSubFeature())
            while (s := f.GetNextSubFeature()) is not None:
                f = como("IFeature", s)
            return f

        def relacion(nombre: str, tipo: int, *cosas, dist: float = 0.0, lim: tuple[float, float] | None = None, mueve=None) -> None:
            antes = matriz(mueve) if mueve is not None else None
            for invertida in (False, True):
                asm.ClearSelection2(True)
                for x in cosas:
                    if x[0] == "plano":
                        ok = ext.SelectByID2(x[1] + (f"@{x[2].Name2}@{titulo}" if x[2] else ""), "PLANE", 0, 0, 0, True, 1, None, 0)
                    elif x[0] == "origen":
                        ok = ext.SelectByID2(f"Point1@Origin@{x[1].Name2}@{titulo}", "EXTSKETCHPOINT", 0, 0, 0, True, 1, None, 0)
                    else:
                        s = como("ISelectData", como("ISelectionMgr", asm.SelectionManager).CreateSelectData())
                        s.Mark = 1
                        ok = como("IEntity", x[1]).Select4(True, s)
                    exigir(ok, f"{nombre}: selección de {x[0]}")
                a, b = lim or (dist, dist)
                r, e = ens.AddMate5(tipo, CERCANA, invertida, dist / 1000, b / 1000, a / 1000, 0, 0, 0, 0, 0, False, False, 0, 0)
                exigir(r is not None and e == 1, f"{nombre}: relación (estado {e})")
                if antes is None or max(abs(matriz(mueve)[0] - antes[0]).max(), abs(matriz(mueve)[1] - antes[1]).max()) < 1e-3:
                    ultima().Name = nombre
                    return
                asm.EditUndo2(1)
            raise RuntimeError(f"{nombre}: la pieza se movía")

        base = {}
        for g in PARES:                                       # posiciones de partida y FIX afuera, configuración por configuración
            asm.ShowConfiguration2(g)
            asm.ForceRebuild3(False)
            base[g] = {n: matriz(c) for n, c in comps().items() if c.GetSuppression2()}
            fijos = [n for n, c in comps().items() if c.GetSuppression2() and c.IsFixed()]
            for n in fijos:
                comps()[n].Select4(False, None, False)
                ens.UnfixComponent()
            controlar(not [n for n, c in comps().items() if c.GetSuppression2() and c.IsFixed()], f"{g}: {len(fijos)} FIX sacados")
        asm.ShowConfiguration2("Pistones")
        C = comps()
        F, S, D = planos
        eF, eS, eD = planos_de(C[ENG])
        rF, rS, rD = planos_de(C[RED])
        R, o = matriz(C[ENG])
        dx, dy, dz = R @ (matriz(C[RED])[1] - o)
        relacion("Redler - lateral", DISTANCIA, ("plano", rF, C[RED]), ("plano", eD, C[ENG]), dist=abs(dx), mueve=C[RED])
        relacion("Redler - altura", DISTANCIA, ("plano", rD, C[RED]), ("plano", eS, C[ENG]), dist=abs(dy), mueve=C[RED])
        relacion("Redler - avance", DISTANCIA, ("plano", rS, C[RED]), ("plano", eF, C[ENG]), dist=abs(dz), mueve=C[RED])
        for g, pares in PARES.items():
            asm.ShowConfiguration2(g)
            for a, b in pares:
                C = comps()
                A, B = C[a], C[b]
                lado = ("derecho" if matriz(A)[1][0] > 0 else "izquierdo") + (" alto" if matriz(A)[1][1] > 2000 else "")
                q = f"{'Cilindro' if g == 'Pistones' else 'Tensor'} {lado}"
                pF, pS, pD = planos_de(A)
                X = np.array([1.0, 0, 0])
                for c, donde, plano, comp in ((A, "carro", D, None), (B, "redler", eD, C[ENG])):
                    cara, quien = agujero(matriz(c)[1], X)
                    anotar("OK", f"{q}, ojo del {donde}: agujero de {quien}")
                    relacion(f"{q} - ojo {donde}", CONCENTRICA, ("origen", c), ("cara", cara), mueve=c)
                    relacion(f"{q} - centro {donde}", DISTANCIA, ("origen", c), ("plano", plano, comp), dist=abs(matriz(c)[1][0]), mueve=c)
                relacion(f"{q} - desliza 1", COINCIDE, ("plano", pD, A), ("plano", pD, B), mueve=B)
                relacion(f"{q} - desliza 2", COINCIDE, ("plano", pS, A), ("plano", pS, B), mueve=B)
                relacion(f"{q} - giro", PERPENDICULAR, ("plano", pS, A), ("plano", D, None), mueve=A)
        for g in PARES:
            asm.ShowConfiguration2(g)
            asm.ForceRebuild3(False)
            C = {n: c for n, c in comps().items() if c.GetSuppression2()}
            peor = max(max(abs(matriz(C[n])[0] - m[0]).max(), abs(matriz(C[n])[1] - m[1]).max()) for n, m in base[g].items())
            controlar(peor < 1e-3, f"{g}: ninguna pieza se movió ({peor:.6f} mm)")
            controlar(not [n for n, c in C.items() if c.IsFixed() or c.GetConstrainedStatus() != 3], f"{g}: todo ubicado por relaciones, sin FIX: {[(n, c.GetConstrainedStatus()) for n, c in C.items() if c.GetConstrainedStatus() != 3]}")
            controlar(ext.GetWhatsWrongCount() == 0, f"{g}: errores y avisos {ext.GetWhatsWrongCount()}")
        ok, err, av = asm.Save3(1, 0, 0)
        controlar(ok and err == 0, f"Guardado (error {err}, aviso {av})")
    finally:
        if propio:
            sw.CloseAllDocuments(True)
            sw.ExitApp()
    print("Resumen:", cp.CUENTA)


if __name__ == "__main__":
    main()
