"""Deja los resultados de cualquier solver listos para abrir en ParaView.

    python preparar.py <archivo o carpeta> [...]

Imprime, una por línea, las rutas (Linux) de lo que ParaView tiene que abrir.
Lo llama la función 'ver' de activar.sh; también sirve solo.

Qué hace según lo que encuentra (en carpetas busca recursivamente):
  caso de OpenFOAM (system/controlDict)  -> crea <caso>.foam (archivo vacío que
                                            el lector de OpenFOAM de ParaView usa
                                            como punto de entrada)
  .frd  (CalculiX)                       -> convierte a .vtu con ccx2paraview
  .rmed / .med  (Code_Aster, Salome)     -> tal cual (ParaView lo lee con MEDReader)
  .msh  (Gmsh)                           -> convierte a .vtu con meshio
  .case (Code_Saturne, EnSight)           -> tal cual
  .vtu .vtk .vtm .pvd .pvtu (Kratos y otros) -> tal cual

Una conversión ya hecha no se repite si el .vtu es más nuevo que el original.
"""
import os
import sys
from pathlib import Path

DIRECTOS = {".case", ".rmed", ".med", ".vtu", ".vtk", ".vtm", ".pvd", ".pvtu"}
# Carpetas que no se recorren: datos internos de solvers o de corridas paralelas.
IGNORAR = {"processor", "polyMesh", "__pycache__", "precice-profiling", "REPE_OUT", "REPE_IN"}


def es_caso_openfoam(d: Path) -> bool:
    return (d / "system" / "controlDict").is_file()


def tiene_resultados(d: Path) -> bool:
    """Algún tiempo distinto de 0 (reconstruido o en processor*)."""
    def tiempos(c):
        out = []
        for h in c.iterdir():
            try:
                out.append(float(h.name))
            except ValueError:
                pass
        return out
    if any(t > 0 for t in tiempos(d)):
        return True
    return any(any(t > 0 for t in tiempos(p)) for p in d.glob("processor*") if p.is_dir())


def foam(d: Path) -> Path:
    archivo = d / f"{d.name}.foam"
    archivo.touch(exist_ok=True)
    return archivo


def actualizado(origen: Path, destino: Path) -> bool:
    return destino.exists() and destino.stat().st_mtime >= origen.stat().st_mtime


def frd_a_vtu(frd: Path) -> list[Path]:
    """CalculiX .frd -> .vtu (uno por paso si hay varios, más un .pvd)."""
    previos = sorted(frd.parent.glob(f"{frd.stem}*.vtu"))
    if previos and all(actualizado(frd, p) for p in previos):
        pvd = frd.with_suffix(".pvd")
        return [pvd] if pvd.exists() else previos
    import numpy as np
    from ccx2paraview import common

    # ccx2paraview 3.2.0 usa np.linalg.eigvals para las tensiones principales;
    # con numpy 2 un tensor simétrico casi degenerado da autovalores complejos
    # (parte imaginaria de redondeo) y sorted() falla. Para una matriz simétrica
    # el método correcto es eigvalsh, que devuelve reales. Solo afecta a este proceso.
    common.np.linalg.eigvals = np.linalg.eigvalsh
    common.Converter(str(frd), ["vtu"]).run()
    nuevos = sorted(frd.parent.glob(f"{frd.stem}*.vtu"))
    pvd = frd.with_suffix(".pvd")
    if len(nuevos) > 1:
        escribir_pvd(pvd, nuevos)
        return [pvd]
    return nuevos


def escribir_pvd(pvd: Path, vtus: list[Path]) -> None:
    """Serie temporal para ParaView: un índice por archivo, en orden."""
    filas = "\n".join(f'    <DataSet timestep="{i}" file="{v.name}"/>' for i, v in enumerate(vtus))
    pvd.write_text('<?xml version="1.0"?>\n<VTKFile type="Collection" version="0.1">\n'
                   f"  <Collection>\n{filas}\n  </Collection>\n</VTKFile>\n")


def msh_a_vtu(msh: Path) -> list[Path]:
    vtu = msh.with_suffix(".vtu")
    if not actualizado(msh, vtu):
        import meshio
        # .msh no es exclusivo de Gmsh (CalculiX lo usa para includes): un
        # archivo de Gmsh empieza con $MeshFormat.
        with open(msh, "rb") as f:
            if not f.read(64).lstrip().startswith(b"$MeshFormat"):
                print(f"se saltea {msh}: no es una malla de Gmsh", file=sys.stderr)
                return []
        m = meshio.read(msh, file_format="gmsh")
        # ParaView no mezcla dimensiones bien en un mismo bloque: se dejan las
        # celdas de mayor dimensión (volumen si hay, si no superficie).
        dim = {"vertex": 0, "line": 1, "line3": 1, "triangle": 2, "quad": 2, "triangle6": 2,
               "quad8": 2, "quad9": 2, "tetra": 3, "hexahedron": 3, "wedge": 3, "pyramid": 3,
               "tetra10": 3, "hexahedron20": 3, "hexahedron27": 3}
        dmax = max(dim.get(c.type, 0) for c in m.cells)
        celdas = [c for c in m.cells if dim.get(c.type, 0) == dmax]
        meshio.write(vtu, meshio.Mesh(m.points, celdas))
    return [vtu]


def preparar(ruta: Path) -> list[Path]:
    if ruta.is_dir():
        if es_caso_openfoam(ruta):
            if tiene_resultados(ruta):
                return [foam(ruta)]
            print(f"se saltea {ruta}: caso de OpenFOAM sin resultados", file=sys.stderr)
            return []
        salida = []
        for hijo in sorted(ruta.iterdir()):
            if hijo.name in IGNORAR or hijo.name.startswith(("processor", ".")):
                continue
            if hijo.is_dir() or hijo.suffix in DIRECTOS | {".frd", ".msh"}:
                salida += preparar(hijo)
        # Una serie .pvd ya agrupa sus .vtu: no se listan sueltos.
        en_pvd = {v.stem for p in salida if p.suffix == ".pvd" for v in p.parent.glob(f"{p.stem}*.vtu")}
        return [p for p in salida if not (p.suffix == ".vtu" and p.stem in en_pvd)]
    if ruta.suffix == ".frd":
        return frd_a_vtu(ruta)
    if ruta.suffix == ".msh":
        return msh_a_vtu(ruta)
    if ruta.suffix in DIRECTOS:
        return [ruta]
    return []


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    total = []
    for arg in sys.argv[1:]:
        p = Path(arg).resolve()
        if not p.exists():
            print(f"no existe: {arg}", file=sys.stderr)
            continue
        encontrados = preparar(p)
        if not encontrados:
            print(f"nada para visualizar en {arg}", file=sys.stderr)
        total += encontrados
    for p in dict.fromkeys(total):  # sin duplicados, en orden
        print(p)
    sys.exit(0 if total else 1)
