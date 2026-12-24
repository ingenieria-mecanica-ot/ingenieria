"""Foto de los componentes de un ensamble y qué cambia entre dos fotos."""
import os

from ucp_medir import como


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
