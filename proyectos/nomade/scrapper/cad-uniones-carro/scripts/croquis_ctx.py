"""Croquis de contorno en contexto: la chapa se ata al croquis maestro de su unión.

Coordenadas en milímetros del croquis que está abierto.
"""
import crear_perfil as cp
from crear_perfil import como

H, V, D = "AddHorizontalDimension2", "AddVerticalDimension2", "AddDimension2"


class Croquis:
    def __init__(self, doc):
        self.doc, self.sm = doc, doc.SketchManager
        self.sm.AddToDB = True

    def _del_croquis(self, s):
        """La misma entidad, tomada del croquis activo: la recién creada se selecciona en la pieza, no en el ensamble."""
        i = (s.GetType(), *s.GetID())                       # el ID se repite entre tipos
        return next(q for q in map(lambda q: como("ISketchSegment", q), cp.croquis_activo(self.doc).GetSketchSegments()) if (q.GetType(), *q.GetID()) == i)

    def linea(self, p, q, aux=False):
        s = como("ISketchSegment", self.sm.CreateLine(p[0] / 1000, p[1] / 1000, 0, q[0] / 1000, q[1] / 1000, 0))
        s.ConstructionGeometry = aux
        return self._del_croquis(s)

    def arco(self, c, p, q, s):
        """Centro, inicio, fin; s = 1 antihorario, -1 horario."""
        return self._del_croquis(como("ISketchSegment", self.sm.CreateArc(*(v / 1000 for v in (c[0], c[1], 0, p[0], p[1], 0, q[0], q[1], 0)), s)))

    def circulo(self, c, r, aux=True):
        s = como("ISketchSegment", self.sm.CreateCircleByRadius(c[0] / 1000, c[1] / 1000, 0, r / 1000))
        s.ConstructionGeometry = aux
        return self._del_croquis(s)

    def punto(self, p):
        i = tuple(como("ISketchPoint", self.sm.CreatePoint(p[0] / 1000, p[1] / 1000, 0)).GetID())
        return next(q for q in map(lambda q: como("ISketchPoint", q), cp.croquis_activo(self.doc).GetSketchPoints2()) if tuple(q.GetID()) == i)

    @staticmethod
    def _t(s):
        return como("ISketchArc" if s.GetType() == 1 else "ISketchLine", s)

    def ini(self, s):
        return como("ISketchPoint", self._t(s).GetStartPoint2())

    def fin(self, s):
        return como("ISketchPoint", self._t(s).GetEndPoint2())

    def cen(self, s):
        return como("ISketchPoint", como("ISketchArc", s).GetCenterPoint2())

    def rel(self, tipo, *cosas):
        self.doc.ClearSelection2(True)
        for x in cosas:
            if not x.Select4(True, None): raise RuntimeError(f"{tipo}: selección")
        self.doc.SketchAddConstraints(tipo)

    def contorno(self, lados):
        """lados: segmentos en orden; une el fin de cada uno con el inicio del siguiente."""
        n = len(lados)
        for k, s in enumerate(lados):
            p, q = self.fin(s), self.ini(lados[(k + 1) % n])
            if tuple(p.GetID()) != tuple(q.GetID()):            # SolidWorks ya pudo haberlos unido
                self.doc.ClearSelection2(True)
                if p.Select4(True, None) and q.Select4(True, None):
                    self.doc.SketchAddConstraints("sgMERGEPOINTS")
        lados = [self._del_croquis(s) for s in lados]
        sueltos = [k for k in range(n) if tuple(self.fin(lados[k]).GetID()) != tuple(self.ini(lados[(k + 1) % n]).GetID())]
        if sueltos:
            raise RuntimeError(f"contorno: vértices sin unir {sueltos}")
        return lados

    def cota(self, nombre, valor, pos, *cosas, metodo=D):
        """Mide lo dibujado y controla que dé el valor pedido."""
        self.sm.AddToDB = False
        self.doc.ClearSelection2(True)
        for x in cosas:
            if not x.Select4(True, None): raise RuntimeError(f"{nombre}: selección")
        d = getattr(self.doc, metodo)(pos[0] / 1000, pos[1] / 1000, 0)
        cp.exigir(d is not None, f"Cota {nombre}")
        m = como("IDimension", como("IDisplayDimension", d).GetDimension2(0))
        m.Name = nombre
        cp.exigir(abs(m.SystemValue * 1000 - valor) < 1e-3, f"{nombre} = {m.SystemValue * 1000:.3f} (esperado {valor:.3f})")
        self.sm.AddToDB = True

    def estado(self):
        return cp.croquis_activo(self.doc).GetConstrainedStatus()   # 3 = totalmente definido
