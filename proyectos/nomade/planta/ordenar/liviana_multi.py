"""Light Weight para conjuntos con varias configuraciones en uso (puente y carro): una liviana por cada configuración usada, de abajo hacia arriba."""
import re

import crear_perfil as cp
from crear_perfil import como

LW = "Light Weight"
CHICO = (r"solidworks data|\\Buloner[ií]a\\|\\(KBP|KBR) |O-ring|\\DSL |\\Varios\\Fijaci[oó]n cónica|\\SKF 6205|\\(Arandela|Bulón|Tuerca|Tornillo|Circlip|Chaveta|Prensacable)"
         r"|\\10\.06\.07 - Banda con cangil")          # la banda con cangilones es la cadena del redler
nombre = lambda c: LW if c in ("Default", "Predeterminado") else f"{c} - {LW}"


def hijos(q):
    return [como("IComponent2", c) for c in como("IAssemblyDoc", q).GetComponents(True)]


def liviana(sw, raiz: str, cfg: str = "Default") -> list:
    sw.CloseAllDocuments(True)
    arbol, orden = {}, []
    q = como("IModelDoc2", sw.OpenDoc6(raiz, 2, 1, cfg, 0, 0)[0])

    def leer(r, g, C):
        if (r.lower(), g) in arbol:
            return
        arbol[r.lower(), g] = r
        for c in C:
            c = como("IComponent2", c)
            p = c.GetPathName()
            if p.lower().endswith("asm") and c.GetSuppression2() and not re.search(CHICO, p, re.I):
                leer(p, c.ReferencedConfiguration, c.GetChildren() or ())
        orden.append((r, g))
    leer(raiz, cfg, como("IAssemblyDoc", q).GetComponents(True))
    sw.CloseAllDocuments(True)
    con, info = set(), []
    for r, g in orden:
        assert r.lower().startswith("c:\\ingenieria\\planta-"), r
        q = como("IModelDoc2", sw.OpenDoc6(r, 2, 1, "", 0, 0)[0])
        n, C = nombre(g), q.GetConfigurationNames()
        if n in C:
            con.add((r.lower(), g))
            sw.CloseAllDocuments(True)
            continue
        activa = q.ConfigurationManager.ActiveConfiguration.Name
        if activa != g:
            assert q.ShowConfiguration2(g), (r, g)
        foto = lambda: sorted((c.Name2, c.GetSuppression2() == 0, c.ReferencedConfiguration) for c in hijos(q))
        antes = foto()
        toca = lambda: ([c for c in hijos(q) if c.GetSuppression2() and re.search(CHICO, c.GetPathName(), re.I)], [c for c in hijos(q) if c.GetSuppression2() and (c.GetPathName().lower(), c.ReferencedConfiguration) in con])
        ch, su = toca()
        if ch or su or r == raiz:
            assert q.ConfigurationManager.AddConfiguration2(n, "Sin bulonería ni piezas chicas", "", 0, "", "", False), (r, n)
            ch, su = toca()
            for c in su:
                c.ReferencedConfiguration = nombre(c.ReferencedConfiguration)
            for c in ch:
                c.SetSuppression2(0)
            q.EditRebuild3()
            assert not [c.Name2 for c in ch if c.GetSuppression2()], r
            q.ShowConfiguration2(g)
            q.EditRebuild3()
            assert foto() == antes, (r, "la configuración completa cambió")
            if activa != g:
                q.ShowConfiguration2(activa)
            cp.guardar(q, r)
            con.add((r.lower(), g))
            info.append((r.rsplit("\\", 1)[1][:-7], n, len(ch), len(su)))
        sw.CloseAllDocuments(True)
    return info
