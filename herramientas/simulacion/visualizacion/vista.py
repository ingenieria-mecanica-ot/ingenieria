"""Vista estándar del departamento en ParaView. Corre dentro de ParaView (Windows).

Modo ventana (lo usa 'ver' vía paraview.cmd):
    paraview.exe --script=vista.py      con SIM_VER="ruta1|ruta2|..."
Modo imagen, sin ventana (lo usa 'ver --png'):
    pvpython.exe vista.py --png salida.png ruta1 [ruta2 ...]

Para cada archivo: elige el lector (OpenFOAM, MED de Code_Aster, VTK/VTU de
CalculiX, Kratos o Gmsh), va al último paso de tiempo y aplica una vista:
  - estructura (hay un campo de desplazamiento): deformada con factor de escala
    automático (indicado en pantalla), coloreada por |desplazamiento|;
  - fluido (OpenFOAM): coloreado por |U|, o por p si no hay U;
  - malla sola: superficie con aristas.
Es un punto de partida: todo se puede cambiar después en la interfaz.
"""
import glob
import math
import os
import sys

from paraview.simple import (Calculator, CellSize, Clip, ColorBy, Delete, GetActiveViewOrCreate,
                             GetAnimationScene,
                             GetColorTransferFunction, GetScalarBar, LoadPlugin, OpenDataFile, OpenFOAMReader, Outline, Render, ResetCamera,
                             SaveScreenshot, Show, Slice, Text, WarpByVector)

DESPLAZAMIENTO = ("DEPL", "DISPLACEMENT", "U", "DISP")  # Code_Aster, Kratos, CalculiX


def cargar_medreader():
    """MEDReader viene con ParaView pero no se carga solo. Sus DLL tienen que
    estar en el PATH desde el arranque (lo hace paraview.cmd)."""
    bin_pv = os.path.dirname(sys.executable)
    dll = glob.glob(os.path.join(bin_pv, "paraview-*", "plugins", "MEDReader", "MEDReader.dll"))
    if not dll:
        raise RuntimeError("no se encuentra el plugin MEDReader de ParaView")
    LoadPlugin(dll[0], remote=False, ns=globals())


def abrir(ruta):
    ext = os.path.splitext(ruta)[1].lower()
    if ext == ".foam":
        caso = os.path.dirname(ruta)
        reconstruido = any(_es_tiempo_positivo(n) for n in os.listdir(caso))
        lector = OpenFOAMReader(FileName=ruta)
        lector.CaseType = "Reconstructed Case" if reconstruido else "Decomposed Case"
        lector.MeshRegions = ["internalMesh"]
        return lector, "fluido"
    if ext in (".rmed", ".med"):
        if "MEDReader" not in globals():
            cargar_medreader()
        return globals()["MEDReader"](FileNames=[ruta]), "estructura"
    return OpenDataFile(ruta), "fluido" if ext == ".case" else "estructura"


def _es_tiempo_positivo(nombre):
    try:
        return float(nombre) > 0
    except ValueError:
        return False


def ultimo_tiempo(fuentes):
    escena = GetAnimationScene()
    escena.UpdateAnimationUsingDataTimeSteps()
    tiempos = [t for f in fuentes for t in (getattr(f, "TimestepValues", None) or [])]
    if tiempos:
        escena.AnimationTime = max(tiempos)


def campo_vectorial(fuente, nombres):
    info = fuente.GetDataInformation().GetPointDataInformation()
    for i in range(info.GetNumberOfArrays()):
        a = info.GetArrayInformation(i)
        nombre = a.GetName()
        if a.GetNumberOfComponents() == 3 and any(nombre.upper().endswith(n) for n in nombres):
            return nombre, a
    return None, None


def factor_deformada(fuente, info_campo):
    """Factor para que la deformada se vea: si el desplazamiento máximo es menor
    que el 5 % del tamaño del modelo, se amplifica hasta ese 5 % (número redondo)."""
    lo, hi = info_campo.GetComponentRange(-1)  # rango de la magnitud
    b = fuente.GetDataInformation().GetBounds()
    diag = math.dist((b[0], b[2], b[4]), (b[1], b[3], b[5]))
    if hi <= 0 or diag <= 0 or hi >= 0.05 * diag:
        return 1.0
    f = 0.05 * diag / hi
    decada = 10 ** math.floor(math.log10(f))
    paso = 5 if f / decada >= 5 else 2 if f / decada >= 2 else 1   # redondeo a 1-2-5
    return float(paso * decada)


def es_3d(fuente, ruta):
    """Volumen de verdad, no un caso 2D. En OpenFOAM un caso 2D tiene un patch
    'empty' (una celda de espesor, aunque sea gruesa); en el resto se mira la
    proporción de la caja que lo contiene."""
    if ruta.endswith(".foam"):
        boundary = os.path.join(os.path.dirname(ruta), "constant", "polyMesh", "boundary")
        if os.path.isfile(boundary):
            with open(boundary) as f:
                return "empty" not in f.read()
    b = fuente.GetDataInformation().GetBounds()
    ext = sorted(b[2 * i + 1] - b[2 * i] for i in range(3))
    return ext[0] > 0.2 * ext[1]


def centro(fuente):
    b = fuente.GetDataInformation().GetBounds()
    return [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]


def tiene_volumen(fuente):
    """True si la malla tiene celdas de volumen (una superficie en 3D no)."""
    tam = CellSize(Input=fuente, ComputeVertexCount=0, ComputeLength=0, ComputeArea=0, ComputeVolume=1)
    tam.UpdatePipeline()
    info = tam.GetDataInformation().GetCellDataInformation().GetArrayInformation("Volume")
    hay = info is not None and info.GetComponentRange(0)[1] > 0
    Delete(tam)
    return hay


def sale_del_plano(fuente, info_campo):
    """Estructura plana (membrana, placa) que se deforma fuera de su plano:
    se ve en 3D aunque la geometría sea plana."""
    b = fuente.GetDataInformation().GetBounds()
    ext = [b[2 * i + 1] - b[2 * i] for i in range(3)]
    fino = ext.index(min(ext))
    if ext[fino] > 0.2 * sorted(ext)[1]:
        return False
    lo, hi = info_campo.GetComponentRange(fino)
    total = info_campo.GetComponentRange(-1)[1]
    return total > 0 and max(abs(lo), abs(hi)) > 0.3 * total


# Cómo pide ser visto cada objeto; la cámara la decide el conjunto (main).
VISTA_2D, VISTA_3D, VISTA_2D_FIJA = "2d", "3d", "2d_fija"


def mostrar(ruta, vista, textos):
    """Muestra un resultado y devuelve cómo pide ser visto (VISTA_*)."""
    fuente, tipo = abrir(ruta)
    fuente.UpdatePipeline()
    ultimo_tiempo([fuente])
    fuente.UpdatePipeline(GetAnimationScene().AnimationTime)
    nombre = os.path.basename(ruta)
    tres_d = es_3d(fuente, ruta)
    modo = VISTA_3D if tres_d else VISTA_2D
    if tipo == "fluido" and not tres_d:
        modo = VISTA_2D_FIJA          # un caso 2D de OpenFOAM solo se entiende de frente
    if tipo == "estructura":
        campo, info = campo_vectorial(fuente, DESPLAZAMIENTO)
        if campo:
            if not tres_d and sale_del_plano(fuente, info):
                modo = VISTA_3D
            k = factor_deformada(fuente, info)
            # ParaView comparte la escala de colores entre campos de igual nombre:
            # el 'U' de CalculiX (desplazamiento) y el 'U' de OpenFOAM (velocidad)
            # quedarían con la misma escala. Se renombra.
            calc = Calculator(Input=fuente, AttributeType="Point Data", Function=campo,
                              ResultArrayName="desplazamiento")
            warp = WarpByVector(Input=calc, Vectors=["POINTS", "desplazamiento"], ScaleFactor=k)
            d = Show(warp, vista)
            ColorBy(d, ("POINTS", "desplazamiento", "Magnitude"))
            textos.append(f"{nombre}: |{campo}| [desplazamiento], deformada x{k:g}")
        else:
            # Malla sola: si es de volumen, se corta a la mitad para ver el
            # interior; una superficie (membrana) se muestra entera.
            cortar = tres_d and tiene_volumen(fuente)
            mostrada = Clip(Input=fuente, ClipType="Plane") if cortar else fuente
            if cortar:
                mostrada.ClipType.Origin = centro(fuente)
                mostrada.ClipType.Normal = [0.0, 1.0, 0.0]
                mostrada.Invert = 0   # queda la mitad y+: la cara cortada mira a la cámara (y−)
            d = Show(mostrada, vista)
            d.SetRepresentationType("Surface With Edges")
            textos.append(f"{nombre}: malla" + (" (cortada en y = centro)" if cortar else ""))
    else:
        celdas = fuente.GetDataInformation().GetCellDataInformation()
        nombres = [celdas.GetArrayInformation(i).GetName() for i in range(celdas.GetNumberOfArrays())]
        campo = "U" if "U" in nombres else ("p" if "p" in nombres else None)
        if tres_d:
            # Fluido 3D: corte vertical por el centro (plano x-z) más el contorno del dominio.
            corte = Slice(Input=fuente, SliceType="Plane")
            corte.SliceType.Origin = centro(fuente)
            corte.SliceType.Normal = [0.0, 1.0, 0.0]
            d = Show(corte, vista)
            Show(Outline(Input=fuente), vista)
        else:
            d = Show(fuente, vista)
        if campo:
            ColorBy(d, ("CELLS", campo, "Magnitude") if campo == "U" else ("CELLS", campo))
        textos.append(f"{nombre}: {'|U|' if campo == 'U' else campo or 'malla'}"
                      + (" en el corte y = centro" if tres_d else ""))
    if d.ColorArrayName and d.ColorArrayName[1]:
        d.RescaleTransferFunctionToDataRange(False, True)
        d.SetScalarBarVisibility(vista, True)
        # Una barra por campo, apiladas a la derecha y con el título horizontal
        # para que no se pisen.
        barra = GetScalarBar(GetColorTransferFunction(d.ColorArrayName[1]), vista)
        n = len(textos) - 1
        barra.WindowLocation = "Any Location"
        barra.Position = [0.80, 0.05 + 0.47 * min(n, 1)]
        barra.ScalarBarLength = 0.33
        barra.HorizontalTitle = 1
        barra.ComponentTitle = ""
    return modo


def main(rutas, png=None):
    vista = GetActiveViewOrCreate("RenderView")
    textos, modos = [], set()
    for r in rutas:
        try:
            modos.add(mostrar(r, vista, textos))
        except Exception as e:  # un archivo que no abre no impide ver los demás
            textos.append(f"{os.path.basename(r)}: ERROR {e}")
            print(f"ERROR al abrir {r}: {e}", file=sys.stderr)
    # Un caso 2D de OpenFOAM fija la vista de frente; si no, cualquier objeto 3D la pide isométrica.
    tres_d = VISTA_3D in modos and VISTA_2D_FIJA not in modos
    t = Text(Text="\n".join(textos))
    td = Show(t, vista)
    td.FontSize = 16
    td.WindowLocation = "Upper Left Corner"
    if tres_d:
        # Isométrica con z vertical (convención del proyecto y de los STEP):
        # mirando desde x−, y−, z+ hacia el centro.
        ResetCamera(vista)
        foco = list(vista.CameraFocalPoint)
        vista.CameraPosition = [foco[0] - 1.0, foco[1] - 1.3, foco[2] + 0.9]
        vista.CameraViewUp = [0.0, 0.0, 1.0]
    ResetCamera(vista)
    Render(vista)
    if png:
        # Sin escalar las fuentes con la resolución: si no, textos y barras
        # salen enormes y se cortan.
        SaveScreenshot(png, vista, ImageResolution=[1600, 1000], FontScaling="Do not scale fonts")
        print(f"IMAGEN {png}")
    return textos


if "--png" in sys.argv:
    i = sys.argv.index("--png")
    main(sys.argv[i + 2:], png=sys.argv[i + 1])
elif os.environ.get("SIM_VER"):
    main([r for r in os.environ["SIM_VER"].split("|") if r])
