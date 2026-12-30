"""Sistemas que ya son nativos (cintas y containers): nombres nuevos, material, color, Light Weight y control contra el origen."""
import os
import re
from types import SimpleNamespace

import numpy as np
import pythoncom
from win32com.client import VARIANT

import crear_perfil as cp
from crear_perfil import como
from armador import matriz, planos_de
from mudar import deps
from rearmar_sistema import Sistema

ACERO, FUND = "Plain Carbon Steel", "Gray Cast Iron"


def conjuntos(sw, raiz: str) -> list:
    """Conjuntos que usa raiz, de adentro hacia afuera."""
    vistos = []

    def baja(r):
        for x in deps(sw, r):
            if x.lower().endswith(".sldasm") and x.lower() not in {v.lower() for v in vistos}:
                baja(x)
        if r.lower() not in {v.lower() for v in vistos}:
            vistos.append(r)
    baja(raiz)
    return vistos


def liviano(sw, raiz: str, sal: str, ligera: str):
    s = SimpleNamespace(m=SimpleNamespace(LIGERA=ligera, SAL=sal), ARMAR=[(r, None) for r in conjuntos(sw, raiz)], RAIZ=raiz)
    Sistema.liviana(s, sw)
    return Sistema.medir(s, sw)


def puestas(sw, raiz: str) -> tuple:
    """Matrices de todas las piezas, errores y fijos."""
    q = como("IModelDoc2", sw.OpenDoc6(raiz, 2, 1, "", 0, 0)[0])
    a = como("IAssemblyDoc", q)
    a.ResolveAllLightWeightComponents(False)
    cs = [como("IComponent2", c) for c in a.GetComponents(False)]
    P = sorted((os.path.basename(c.GetPathName()).lower(), *np.round(matriz(como("IMathTransform", c.Transform2).ArrayData)[:3].ravel(), 3) + 0.0) for c in cs if c.GetSuppression2())
    r = P, q.Extension.GetWhatsWrongCount(), sum(bool(c.IsFixed()) for c in cs), len(cs), [c.GetPathName() for c in cs]
    sw.CloseAllDocuments(True)
    return r


def materiales(sw, piezas: list, tabla: list, color) -> dict:
    """tabla: [(regex del nombre, material)], la primera que coincide; None = queda sin material y se lista. color(nombre) -> rgb o None para no tocarlo."""
    n = {}
    for r in piezas:
        b = os.path.basename(r)[:-7]
        mat = next(m for p, m in tabla if re.search(p, b, re.I))
        n.setdefault(mat, []).append(b)
        q = como("IModelDoc2", sw.OpenDoc6(r, 1, 1, "", 0, 0)[0])
        p = como("IPartDoc", q)
        for c in q.GetConfigurationNames() if mat else ():
            p.SetMaterialPropertyName2(c, "SOLIDWORKS Materials", mat)
            assert p.GetMaterialPropertyName2(c, "")[0] == mat, (r, c, mat)
        k = color(b)
        if k:
            v = list(p.MaterialPropertyValues)
            v[:3] = k
            p.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, v)
        cp.guardar(q, r)
        sw.CloseAllDocuments(True)
    return n


def asentar(sw, conj: str) -> list:
    """Cambia cada «Fijo» del primer nivel por tres relaciones entre planos (paralelos a los del conjunto), sin mover nada."""
    q = como("IModelDoc2", sw.OpenDoc6(conj, 2, 1, "", 0, 0)[0])
    a, ext, hechos = como("IAssemblyDoc", q), q.Extension, []
    a.ResolveAllLightWeightComponents(False)
    for c in [como("IComponent2", x) for x in a.GetComponents(True)]:
        if not c.IsFixed():
            continue
        c.SetSuppression2(2)
        T = matriz(como("IMathTransform", c.Transform2).ArrayData)
        assert np.abs(T[:3, :3] - np.eye(3)).max() < 1e-9, (c.Name2, "girado")
        suyos, pl, tit = planos_de(como("IModelDoc2", c.GetModelDoc2())), planos_de(q), os.path.splitext(q.GetTitle())[0]
        q.ClearSelection2(True)
        c.Select4(False, None, False)
        a.UnfixComponent()
        for eje, k in ((0, 2), (1, 1), (2, 0)):                # eje X, Y, Z -> plano lateral, superior, frontal
            d = abs(T[eje, 3]) / 1000
            for alin, inv in ((0, False), (0, True), (1, False), (1, True)):
                q.ClearSelection2(True)
                assert ext.SelectByID2(f"{suyos[k]}@{c.Name2}@{tit}", "PLANE", 0, 0, 0, True, 1, None, 0) and ext.SelectByID2(pl[k], "PLANE", 0, 0, 0, True, 1, None, 0), (c.Name2, suyos[k], pl[k])
                m, err = a.AddMate5(5, alin, inv, d, d, d, 0, 0, 0, 0, 0, False, False, 0, 0)
                if m is not None and err == 1 and np.abs(matriz(como("IMathTransform", c.Transform2).ArrayData) - T).max() < 1e-3:
                    break
                if m is not None:
                    q.EditUndo2(1)
            else:
                raise RuntimeError(f"{c.Name2}: el eje {eje} no queda en su lugar")
        assert not c.IsFixed()
        hechos.append(c.Name2)
    q.ForceRebuild3(False)
    cp.guardar(q, conj)
    sw.CloseAllDocuments(True)
    return hechos
