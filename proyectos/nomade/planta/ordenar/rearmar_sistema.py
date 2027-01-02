"""Rearma un sistema de Sur Técnica desde su STEP, con el método de las cintas: piezas nativas sin vínculo, conjuntos sin «Fijar», carpetas y números por §11.7 y §11.8.

Se importa dentro de la sesión oculta de SolidWorks:  R = Sistema(modulo_mapa); R.arbol(); R.piezas(sw, abrir); R.armar(sw); R.controlar(sw)
El mapa (mapa_<sistema>.py) trae COD, NOMBRE, STEP, SAL, SUB, REGLAS y CONJ. Solo escribe bajo C:\\ingenieria. No remodela: cada pieza conserva el sólido del fabricante.
"""
import collections
import csv
import json
import os
import re
import time

import numpy as np
import pythoncom
from win32com.client import VARIANT

from arbol_step import Step, base, iguales
from armador import armar, como, controlar, cp, di, exigir, matriz, medidas


def limpio(s: str) -> str:
    return base(re.sub(r"(_Predeterminado)?<.*$", "", base(s)))


def acero(tipo: str) -> str:
    """Fede, 30 dic 2026: todo el acero va como Plain Carbon Steel. El tipo del mapa solo elige el color."""
    return "Plain Carbon Steel" if tipo.startswith(("AISI", "ASTM")) else tipo


def mismos(a: list, b: list) -> bool:
    """Mismos archivos en los mismos lugares, a menos de 0.03 mm: el redondeo del STEP."""
    b = list(b)
    for r, t in a:
        i = next((i for i, (q, u) in enumerate(b) if q == r and np.abs(u - t).max() < 0.03), None)
        if i is None:
            return False
        b.pop(i)
    return not b


class Sistema:
    def __init__(self, m) -> None:
        self.m, self.S = m, Step(m.STEP)
        exigir(m.SAL.lower().startswith("c:\\ingenieria\\"), "solo copia local")
        self.reglas = [(g, re.compile(p, re.I), n, mat) for g, p, n, mat in m.REGLAS]
        self.ARCHIVO, self.MATERIAL, self.PIEZA, num, grupos = {}, {}, {}, collections.Counter(), collections.defaultdict(list)
        usados = {h for v in self.S.hijos.values() for h, _ in v}
        self.S.reps = {k: v for k, v in self.S.reps.items() if k in usados or k in self.S.hijos}     # productos sueltos sin uso
        self.S.raices = [k for k in self.S.raices if k in self.S.hijos]
        for pd in self.S.reps:                                 # mismo nombre y otra forma: archivos distintos, con - 01, - 02
            if self.S.pieza(pd):
                G = grupos[self.regla(self.S.nombre(pd))]
                d = next((x for x in G if iguales(self.S.pieza(x[0]), self.S.pieza(pd)) == "iguales"), None)
                d.append(pd) if d else G.append([pd])
        for g, _, n, mat in self.reglas:
            for i, pds in enumerate(grupos.pop((g, n), [])):
                v = n + (f" - {i + 1:02d}" if (g, n + " - 02") in self.ARCHIVO or len(pds) != self._total(g, n) else "")
                if g != "C":
                    num[g] += 1
                r = os.path.join(m.SAL, "Comerciales", self.unico(v) + ".SLDPRT") if g == "C" else os.path.join(m.SAL, f"{m.COD}.{g} - {m.SUB[g]}", f"{m.COD}.{g}.{num[g]:02d} - {v}.SLDPRT")
                self.ARCHIVO[(g, v)], self.MATERIAL[r] = r, mat
                self.PIEZA.update(dict.fromkeys(pds, r))
        self.J = m.SAL + "-medidas.json"
        self._conjuntos(num)

    def _total(self, g: str, n: str) -> int:
        return sum(1 for pd in self.S.reps if self.S.pieza(pd) and self.regla(self.S.nombre(pd)) == (g, n))

    def unico(self, n: str) -> str:
        """SolidWorks no abre dos archivos con el mismo nombre: el comercial que ya existe en otro sistema de la planta lleva el nombre de este."""
        return n + self.m.SUFIJO if re.search(getattr(self.m, "REPETIDOS", "$^"), n) else n

    def regla(self, nombre: str):
        r = next(((g, n) for g, p, n, _ in self.reglas if p.search(limpio(nombre))), None)
        exigir(r, f"pieza sin nombre nuevo: {nombre!r} -> {limpio(nombre)!r}")
        return r

    def hijos(self, pd: str, T=np.eye(4)) -> list:
        r = []
        for h, t in self.S.hijos[pd]:
            r += [(self.PIEZA[h], T @ t)] if self.S.pieza(h) else [(self.VARIANTE[h], T @ t)] if h in self.VARIANTE else self.hijos(h, T @ t)
        return r

    def _conjuntos(self, num) -> None:
        """Conjuntos de adentro hacia afuera: los iguales son un solo archivo. El que se llama como su carpeta lleva el número de la carpeta."""
        m, self.VARIANTE, self.ARMAR = self.m, {}, []
        for p, g, n in m.CONJ:
            pds = [q for q in self.S.hijos if re.search(p, limpio(self.S.nombre(q)), re.I)]
            exigir(pds, f"conjunto sin origen: {p}")
            distintos = []
            for pd in pds:
                H = self.hijos(pd)
                d = next((d for d in distintos if mismos(H, d[1])), None)
                if d is None:
                    v = f" - variante {len(distintos) + 1}" if distintos else ""
                    if g == "C":
                        r = os.path.join(m.SAL, "Comerciales", self.unico(n + v))
                    elif not g:
                        r = os.path.join(m.SAL, f"{m.COD} - {n}{v}")
                    elif n == m.SUB[g] and not v:
                        r = os.path.join(m.SAL, f"{m.COD}.{g} - {n}", f"{m.COD}.{g} - {n}")
                    else:
                        num[g] += 1
                        r = os.path.join(m.SAL, f"{m.COD}.{g} - {m.SUB[g]}", f"{m.COD}.{g}.{num[g]:02d} - {n}{v}")
                    d = (r + ".SLDASM", H)
                    distintos.append(d)
                    self.ARMAR.append(d)
                self.VARIANTE[pd] = d[0]
        r, H = self.ARMAR.pop()                                # lo suelto del nivel de arriba se junta por función, en los ejes del conjunto
        for p, g, n in getattr(m, "AGRUPAR", ()):
            suyos = [h for h in H if re.search(p, os.path.basename(h[0]), re.I)]
            exigir(suyos, f"grupo vacío: {p}")
            if n != m.SUB[g]:
                num[g] += 1
            q = os.path.join(m.SAL, f"{m.COD}.{g} - {m.SUB[g]}", f"{m.COD}.{g} - {n}.SLDASM" if n == m.SUB[g] else f"{m.COD}.{g}.{num[g]:02d} - {n}.SLDASM")
            exigir(q not in dict(self.ARMAR), f"ya existe {q}")
            self.ARMAR.append((q, suyos))
            H = [h for h in H if not any(h is x for x in suyos)] + [(q, np.eye(4))]
        self.ARMAR.append((r, H))
        self.RAIZ = r

    def hojas(self, H=None, T=np.eye(4)) -> list:
        de = dict(self.ARMAR)
        return [x for r, t in (H if H is not None else self.ARMAR[-1][1]) for x in (self.hojas(de[r], T @ t) if r in de else [(r, T @ t)])]

    def hojas_pd(self) -> list:
        """[(producto del STEP, matriz)] de cada pieza suelta."""
        def baja(pd, T):
            return [x for h, t in self.S.hijos[pd] for x in ([(h, T @ t)] if self.S.pieza(h) else baja(h, T @ t))]
        return [x for q in self.S.raices for x in baja(q, np.eye(4))]

    def arbol(self) -> None:
        """Control sin SolidWorks: todo tiene nombre, las copias de una pieza son iguales y no falta ninguna instancia."""
        S, grupos = self.S, collections.defaultdict(list)
        for pd in S.reps:
            if S.pieza(pd):
                grupos[self.PIEZA[pd]].append(S.pieza(pd))
        malas = [os.path.basename(r) for r, v in grupos.items() if any(iguales(v[0], x) != "iguales" for x in v[1:])]
        cuenta = lambda pd: sum(1 if S.pieza(h) else cuenta(h) for h, _ in S.hijos[pd])
        n = sum(cuenta(q) for q in S.raices)
        print("piezas distintas", len(grupos), "| con copias que no son iguales", malas, "| sin uso en el mapa", [k for k, r in self.ARCHIVO.items() if r not in grupos], "| instancias", len(self.hojas()), "de", n)
        exigir(len(self.hojas()) == n and not malas, "el árbol no cierra")
        for r, H in self.ARMAR:
            print(" ", os.path.relpath(r, self.m.SAL), "|", len(H), dict(collections.Counter(os.path.basename(h[0])[:-7] for h in H)))

    def mapa_csv(self, ruta: str) -> None:
        S, vistos = self.S, {}
        for pd in S.reps:
            vistos[(S.nombre(pd), pd)] = self.PIEZA[pd] if S.pieza(pd) else self.VARIANTE.get(pd, "(nivel sin función propia: se aplana)")
        with open(ruta, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["nombre_en_STEP", "archivo_nuevo", "material"])
            for v, n in sorted({(k[0], x) for k, x in vistos.items()}, key=lambda x: x[1]):
                w.writerow([v, os.path.relpath(n, self.m.SAL) if ":" in n else n, acero(self.MATERIAL.get(n, ""))])

    def piezas(self, sw, doc) -> None:
        """doc: el STEP ya importado en la sesión. Guarda cada pieza nativa una vez, con su material y su color de origen."""
        exigir(not os.path.exists(self.m.SAL), "la carpeta de salida ya existe")
        como("IAssemblyDoc", doc).ResolveAllLightWeightComponents(False)
        cs = [como("IComponent2", x) for x in como("IAssemblyDoc", doc).GetComponents(False)]
        libres, forma = self.hojas_pd(), {}                    # se empareja por lugar y forma: al importar, SolidWorks altera los nombres
        TT = np.array([t for _, t in libres])
        vivo = np.ones(len(libres), bool)
        ocultos, med, hoy = {c.Name2 for c in cs if c.IsHidden(False)}, {}, []
        for c in cs:
            cuerpos = c.GetBodies3(-1, None)                   # también superficies: hay reductores que vienen sin sólido
            cuerpos = cuerpos[0] if isinstance(cuerpos, tuple) and cuerpos else None
            if c.GetChildren() or not cuerpos:
                continue
            T = matriz(como("IMathTransform", c.Transform2).ArrayData)
            cand = np.flatnonzero(vivo & (np.abs(TT - T).max((1, 2)) < 0.03))
            if len({self.PIEZA[libres[i][0]] for i in cand}) > 1:
                k = c.GetPathName() or c.Name2
                if k not in forma:
                    forma[k] = np.array([como("IVertex", v).GetPoint() for b in cuerpos for v in como("IBody2", b).GetVertices() or ()]).reshape(-1, 3) * 1000
                V, F = forma[k], lambda i: self.S.pieza(libres[i][0])[2]
                cand = [i for i in cand if np.linalg.norm(V[:, None] - F(i)[None], axis=2).min(1).max() < 0.03 and np.linalg.norm(V[:, None] - F(i)[None], axis=2).min(0).max() < 0.03]
            exigir(len({self.PIEZA[libres[i][0]] for i in cand}) == 1, f"{c.Name2}: {[self.S.nombre(libres[i][0]) for i in cand]}")
            r = self.PIEZA[libres[cand[0]][0]]
            vivo[cand[0]] = False
            visible = not any("/".join(c.Name2.split("/")[:i + 1]) in ocultos for i in range(c.Name2.count("/") + 1))
            hoy.append((r, matriz(como("IMathTransform", c.Transform2).ArrayData).tolist(), visible, medidas(cuerpos)))
            if r in med:
                continue
            med[r] = {"hoy": hoy[-1][3]}
            p = como("IModelDoc2", sw.NewDocument(sw.GetUserPreferenceStringValue(cp.PLANTILLA_PIEZA), 0, 0, 0))
            p.Extension.SetUserPreferenceInteger(cp.UNIDADES, 0, cp.MMGS)
            for i, b in enumerate(cuerpos):
                f = como("IPartDoc", p).CreateFeatureFromBody3(como("IBody2", como("IBody2", b).Copy()), False, 0)
                exigir(f, f"cuerpo de {r}")
                como("IFeature", f).Name = "Sólido del fabricante" + (f" {i + 1}" if i else "")
            os.makedirs(os.path.dirname(r), exist_ok=True)
            cp.guardar(p, r)
            med[r]["nueva"] = medidas(como("IPartDoc", p).GetBodies2(-1, False))
            sw.CloseDoc(p.GetTitle())
        exigir(not vivo.any(), f"{vivo.sum()} piezas del STEP sin componente")
        exigir(set(med) == set(self.ARCHIVO.values()), f"piezas contra la tabla {set(self.ARCHIVO.values()) ^ set(med)}")
        json.dump((med, hoy), open(self.J, "w", encoding="utf-8"), ensure_ascii=False)
        sw.CloseAllDocuments(True)
        di("piezas nativas", len(med), "| instancias", len(hoy))

    def armar(self, sw, tope: int = 99) -> None:
        """Arma lo que falta; reanuda si se cortó."""
        for r, H in [x for x in self.ARMAR if not os.path.exists(x[0])][:tope]:
            di("conjunto", os.path.basename(r), "| hijos", len(H), "| relaciones", armar(sw, r, H))

    def controlar(self, sw) -> int:
        med, hoy = json.load(open(self.J, encoding="utf-8"))
        return controlar(sw, self.ARMAR, self.m.SAL, med, hoy)

    def materiales(self, sw) -> None:
        """Material y color por el patrón del mapa. El color es el que trae cada material en la CT Colectora."""
        COLOR = {"AISI 1020": (0.776, 0.757, 0.737)}
        for r, tipo in self.MATERIAL.items():
            mat = acero(tipo)
            if not mat:
                di("SIN MATERIAL", os.path.basename(r))
                continue
            q = como("IModelDoc2", sw.OpenDoc6(r, 1, 1, "", 0, 0)[0])
            p, cfg = como("IPartDoc", q), q.ConfigurationManager.ActiveConfiguration.Name
            p.SetMaterialPropertyName2(cfg, "SOLIDWORKS Materials", mat)
            exigir(p.GetMaterialPropertyName2(cfg, "")[0] == mat, f"{r}: no toma {mat!r}, queda {p.GetMaterialPropertyName2(cfg, '')}")
            v = list(p.MaterialPropertyValues)
            v[:3] = COLOR.get(tipo, (0.12, 0.12, 0.12) if mat == "Rubber" else (0.651, 0.62, 0.588))
            p.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, v)
            cp.guardar(q, r)
            sw.CloseDoc(q.GetTitle())

    def liviana(self, sw, nombre: str = "Light Weight") -> None:
        """Configuración que suprime lo chico en cada conjunto; el conjunto de arriba usa la liviana de sus hijos."""
        con = set()
        sw.CloseAllDocuments(True)
        for r, H in self.ARMAR:
            q = como("IModelDoc2", sw.OpenDoc6(r, 2, 1, "", 0, 0)[0])
            normal = next(c for c in q.GetConfigurationNames() if c != nombre)
            hijos = [como("IComponent2", c) for c in como("IAssemblyDoc", q).GetComponents(True)]
            chicos = [c for c in hijos if re.search(self.m.LIGERA, c.GetPathName()[len(self.m.SAL):], re.I)]
            subs = [c for c in hijos if c.GetPathName().lower() in con]
            if chicos or subs or r == self.RAIZ:
                exigir(q.ShowConfiguration2(nombre) if nombre in q.GetConfigurationNames() else q.ConfigurationManager.AddConfiguration2(nombre, "Sin bulonería ni piezas chicas", "", 0, "", "", False), f"configuración en {r}")
                exigir(q.ConfigurationManager.ActiveConfiguration.Name == nombre, "no quedó activa")
                hijos = [como("IComponent2", c) for c in como("IAssemblyDoc", q).GetComponents(True)]     # las referencias de antes caducan
                chicos = [c for c in hijos if re.search(self.m.LIGERA, c.GetPathName()[len(self.m.SAL):], re.I)]
                subs = [c for c in hijos if c.GetPathName().lower() in con]
                for c in chicos:
                    e = c.SetSuppression2(0)
                    exigir(c.GetSuppression2() == 0, f"no suprime {c.Name2}: devuelve {e}, estado {c.GetSuppression2()}")
                for c in subs:
                    c.ReferencedConfiguration = nombre
                q.EditRebuild3()
                q.ShowConfiguration2(normal)
                q.EditRebuild3()
                exigir(not any(c.GetSuppression2() == 0 for c in map(lambda x: como("IComponent2", x), como("IAssemblyDoc", q).GetComponents(True))), f"{r}: la configuración completa perdió piezas")
                exigir(all(c.ReferencedConfiguration != nombre for c in map(lambda x: como("IComponent2", x), como("IAssemblyDoc", q).GetComponents(True))), f"{r}: la completa apunta a la liviana")
                cp.guardar(q, r)
                con.add(r.lower())
            sw.CloseAllDocuments(True)

    def medir(self, sw, nombre: str = "Light Weight") -> list:
        """[(configuración, componentes, caras, apertura s, regeneración s, masa kg)]"""
        q = como("IModelDoc2", sw.OpenDoc6(self.RAIZ, 2, 3, "", 0, 0)[0])
        normal, sal = next(c for c in q.GetConfigurationNames() if c != nombre), []
        for cfg in (normal, nombre):
            sw.CloseAllDocuments(True)
            t = time.time()
            q = como("IModelDoc2", sw.OpenDoc6(self.RAIZ, 2, 3, cfg, 0, 0)[0])
            ta = time.time() - t
            exigir(q.ConfigurationManager.ActiveConfiguration.Name == cfg, "configuración")
            como("IAssemblyDoc", q).ResolveAllLightWeightComponents(False)
            cs = [c for c in (como("IComponent2", x) for x in como("IAssemblyDoc", q).GetComponents(False)) if c.GetSuppression2()]
            caras = sum(como("IBody2", b).GetFaceCount() for c in cs if c.GetPathName().lower().endswith("prt") for b in (c.GetBodies3(0, None)[0] or ()))
            t = time.time()
            q.ForceRebuild3(False)
            tr = time.time() - t
            sal.append((cfg, len(cs), caras, round(ta, 1), round(tr, 1), round(como("IMassProperty2", q.Extension.CreateMassProperty2()).Mass, 1), q.Extension.GetWhatsWrongCount()))
        sw.CloseAllDocuments(True)
        return sal
