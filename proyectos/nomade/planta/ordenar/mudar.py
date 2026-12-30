"""Copia un sistema con nombres nuevos y le corrige las referencias. El origen no se toca. Documentos cerrados."""
import os
import shutil

EXT = (".sldasm", ".sldprt", ".slddrw")


def deps(sw, f: str) -> list:
    d = sw.GetDocumentDependencies2(f, False, False, False) or ()
    return list(d[1::2])


def mudar(sw, mapa: dict, otras: dict) -> list:
    """mapa: {archivo de origen: archivo nuevo}. otras: {raíz citada adentro: raíz real del origen}. Devuelve lo citado que quedó afuera."""
    assert len({os.path.basename(n).lower() for n in mapa.values()}) == len(mapa), "nombres nuevos repetidos"
    bajo = {v.lower(): n for v, n in mapa.items()}
    for v, n in mapa.items():
        assert n.lower().startswith("c:\\ingenieria\\") and not os.path.exists(n), n
        os.makedirs(os.path.dirname(n), exist_ok=True)
        shutil.copy2(v, n)
        os.chmod(n, 0o666)

    def nuevo(r: str):
        for a, b in otras.items():
            if r.lower().startswith(a.lower()):
                r = b + r[len(a):]
        return bajo.get(r.lower()) if r.lower().endswith(EXT) else None      # los .stp de origen no se cargan ni se pueden cambiar
    fuera = []
    for n in mapa.values():
        if n.lower().endswith(EXT):
            for r in deps(sw, n):
                d = nuevo(r)
                if d and d.lower() != r.lower():
                    assert sw.ReplaceReferencedDocument(n, r, d), (n, r, d)
                elif not d:
                    fuera.append((os.path.basename(n), r))
            malas = [r for r in deps(sw, n) if nuevo(r) or not (r.lower() in {x.lower() for x in mapa.values()} or (os.path.basename(n), r) in fuera)]
            assert not malas, (n, malas)
    return fuera
