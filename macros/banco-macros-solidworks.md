# Banco de macros SolidWorks — Puente 10.03.01 (actualizado 23/11/2026)

BANCO DE MACROS SOLIDWORKS - Puente 10.03.01
Actualizado: 18/11/2026
============================================================================

CÓMO CARGAR CADA MACRO (una macro = un archivo .swp)
1. SolidWorks: Tools > Macro > New. Guardar con el nombre de la macro (.swp).
2. En el editor VBA, borrar todo el código que aparece.
3. File > Import File... y elegir el .bas. Si queda un "Module1" vacío, borrarlo.
   (También se puede abrir el .bas con el Bloc de notas, copiar y pegar.)
4. Tools > References: tildar "SldWorks Type Library" y
   "SOLIDWORKS Constant type library" (vienen tildadas por defecto).
5. Debug > Compile VBAProject. Guardar.
6. Correr con Tools > Macro > Run.

Siempre guardar una copia del archivo antes de correr macros que modifican.

----------------------------------------------------------------------------
01_ExportarPiezas
  Exporta las piezas de los maestros E y H a .01 Perfiles / .02 Gussets /
  .03 Bridas. Piezas iguales en ambos maestros salen una vez; las distintas
  salen con sufijo -E / -H. Carga las propiedades del rótulo (Description,
  Perfil, Material, Quant, QuantxProject, QuantxSubassembly, SubAssembly,
  Weight con ecuación, DrawnBy, DrawnDate, etc.).
  Si el part ya existe, le actualiza las propiedades (no lo recrea).
  Uso: abrir uno de los maestros y correr. Log: log_piezas.txt y
  resumen_piezas.csv junto a los maestros.
  Configurar arriba: MAESTROS, SUFIJOS, SUBCONJ, PROYECTO, N_EQUIPOS,
  OP_PERFIL / OP_CHAPA, TERMINACION, prefijos de bridas y gussets.
  Clasificación: bridas por primer tramo del nombre (BLT, BS, BSR, BP, E, EI,
  ES, H, HI, HS, con sus gussets); gussets por patrón (G#*, GX*, R - AL*) o
  cualquier chapa sin LENGTH; perfiles = carpetas con LENGTH. El log anota
  a qué carpeta va cada una.

02_DiagnosticoErrores
  Lista todos los features con error o aviso, incluidos los anidados en
  patterns y carpetas, con ruta y tipo. Abre el resultado en el Bloc de notas.

03_BorrarHuerfanos
  Borra connection elements huérfanos (StockInstanceFeat) y sus
  Body-Move/Copy con error, aunque no se vean en el árbol. Si no se pueden
  borrar, los suprime en todas las configuraciones.

04_BuscarNombre
  Busca un feature por nombre en todo el árbol (también ocultos). Para el
  error "el nombre ya existe".

05_LiberarNombreCarpeta
  Libera un nombre de carpeta de cut list tomado por carpetas fantasma:
  borra las vacías y renombra las otras a <nombre>_viejoN.

06_RenombrarCuerpos
  Renombra los cuerpos con el nombre de su carpeta de cut list
  (LS, LS-02, LS-03...).

07_CrearEsqueletoEnsamble
  Crea "<maestro> - Esqueleto.SLDPRT" (solo planos y croquis) y
  "<maestro> - Ensamble.SLDASM" con el esqueleto fijo. Configurar
  PRIMER_FEATURE con el nombre del Structure System.

08_RebuildForzado
  Rebuild forzado en todas las configuraciones de los documentos que YA
  están abiertos (no abre ni cierra nada); guarda y lista en log_rebuild.txt
  los que siguen con errores o marcados como modificados.
  SOLO_ACTIVO = True para procesar solo el documento activo.

09_IndentGussets
  Hace un Indent con corte y 1 mm de holgura en cada miembro que choca con
  gussets o bridas (un Indent por miembro). Pide confirmación antes de crear.
  Si se preseleccionan cuerpos, usa solo esos como gussets (útil para probar
  o rehacer un nudo). Log: IndentGussets_log.txt.
  Los perfiles se reconocen por la cut list (carpetas con LENGTH); MEMBER_PATTERNS
  queda como respaldo para cuerpos fuera de la cut list.
  Ojo: si el gusset no es perpendicular a la cara del tubo, la ranura queda
  en bisel (no apta para láser de tubo sin cabezal 3D).

10_GrabarCodigo
  Graba el código en la pieza ACTIVA: croquis totalmente definido en la cara
  plana exterior más grande (eje entre puntos medios de los extremos, guía paralela de
  650 mm, línea perpendicular con la cota eje-guía), texto $PRP:"Código" sobre
  la guía (Mark Pro negrita 100 pt), Extrude Cut 0,5 mm. Mide el grabado y
  corrige la cota para centrarlo. No guarda. Para probar una pieza.
  DIST_GUIA_MM = 15 fija la cota; 0 = automática (centrado).
  Si sale cabeza abajo: VOLTEAR_VERTICAL = 1 y ESPEJAR_HORIZONTAL = 1.

11_GrabarCodigoLote
  Lo mismo que la 10 en todas las piezas de una carpeta, una por vez (abre,
  graba, guarda, cierra; cierra también lo que se haya cargado al abrirla).
  Graba solo en caras EXTERIORES. Piezas ya grabadas: REHACER = 1 rehace las
  que quedaron en la cara interna, 0 no toca nada, 2 rehace todas.
  Log: log_grabado.txt con
  [OK] / [REVISAR] / [YA] / [ERROR]. SOLO_PRUEBA_N = 3 para probar con 3.

12_HolguraIndents
  Cambia la holgura de TODOS los Indent existentes a HOLGURA_MM (1 mm),
  sin tocar nada más. Solo documentos abiertos (la pieza activa, o todas
  las abiertas con TODOS_ABIERTOS = True). No guarda.
  Log: log_holgura_indents.txt.

13_IndentsCompleto
  Todo junto sobre el maestro activo: (1) holgura HOLGURA_MM (1 mm) en todos
  los Indent existentes, (2) crea los Indent que faltan (miembros que todavía
  chocan con gussets/bridas), (3) junta todos los Indent en la carpeta
  "Indents" del árbol (si no existe, los lleva al final y la crea). Pide
  confirmación antes de crear y de mover. No guarda. Log: log_indents.txt.

14_ActualizarConnectionElements
  Fuerza que cada connection element se regenere desde su part de origen
  (el "editar + OK" de cada uno, en lote): METODO 1 editar+OK por API,
  2 suprimir/activar, 3 prueba 1 y si falla 2. FILTRO por nombre.
  Probar primero con SOLO_PRUEBA_N = 1. No guarda.
  Log: log_connection_elements.txt.

15_DiagnosticoRebuild
  Por qué no se va el ícono de rebuild: estado antes y después de dos
  rebuilds (y si lo pendiente está arriba de la freeze bar), features con
  error/aviso/suprimidos/congelados, ecuaciones (marca las que usan SW-Mass),
  referencias externas y fechas del maestro. No guarda. Informe en el Bloc
  de notas.

16_PropiedadesEnsamble
  Carga en el ensamble maestro las propiedades del rótulo (las mismas que
  las piezas), con Weight vinculado a SW-Mass del ensamble. Valores arriba
  de todo. No guarda.

17_PropiedadesCutList
  Completa las propiedades de cada carpeta de la cut list del maestro activo
  (Description con el mismo formato que las piezas, Perfil, Código, Tipo,
  Material, Operación Manuf, Project, SubAssembly ("Encastre y Horquilla" si
  la pieza es igual en los dos maestros: abrir AMBOS), Quant, Weight = MASS,
  medidas de chapas, DrawnBy...). Solo agrega lo que falta (Description se
  reescribe si REESCRIBIR_DESCRIPCION = True). No guarda. Log: log_cutlist.txt.

18_ColorSoldadura
  Orden de soldadura por carpeta de cut list: lee "Orden Soldadura" (o lo
  asigna por ORDEN_POR_PATRON), escribe "Color Soldadura" (1 rojo, 2 naranja,
  3 amarillo, 4 verde, 5 cian, 6 azul, 7 violeta, 8 magenta...) y pinta los
  cuerpos con ese color. Sin orden = gris. No guarda. Log: log_soldadura.txt.
  Correr antes de la 01 para que las piezas exportadas lleven las propiedades.

19_ExportarSAT
  Con los ensambles Encastre y Horquilla ABIERTOS: cuenta cada perfil en cada
  ensamble, verifica que coincida con "Cantidad <subconjunto>" (del maestro)
  y que la pieza no tenga errores, y lo exporta a SAT en
  <carpeta>\<subconjunto>\<archivo> <perfil> Q<cantidad>.SAT
  (ej. 10.03.01.01 - BC 80x80x6.35 Q16.SAT). Los que no coinciden no se
  exportan y quedan como [REVISAR] en log_sat.txt.

20_ExportarSTEP
  Igual que la 19 pero para gussets y bridas (chapas), en STEP:
  <carpeta>\<subconjunto>\<archivo>.STEP, con el mismo nombre del archivo
  (ej. 10.03.01.02 - G1.STEP). Cantidades en log_step.txt.

17_ExportarSTEPCarpetas  (numeración de Fede: 17)
  Abrís una pieza de cada carpeta (ej. una brida y un gusset) y exporta a
  STEP TODAS las piezas de esas carpetas, con el mismo nombre del archivo,
  en la MISMA carpeta de cada pieza. De a una pieza: abre, exporta y cierra.
  Log: log_step.txt.

18_ExportarSATPerfiles  (numeración de Fede: 18)
  Abrís una pieza de .01 - Perfiles: exporta todos los perfiles de esa
  carpeta a SAT en <SAT>\E\ y <SAT>\H\ como "<archivo> <perfil> Q<n>.SAT",
  con n = "Cantidad Encastre/Horquilla" de la pieza. Si los maestros E / H
  están abiertos, verifica la cantidad contra la carpeta de cut list del
  maestro con el código de la pieza. No exporta LS, LI ni T (EXCLUIR).
  Log: log_sat.txt.

19_ActualizarUniones  (numeración de Fede: 19)  - RÁPIDA
  "Editar + OK" SOLO donde hace falta (cada uno = un rebuild del maestro):
  A) los connection elements ORIGINALES preseleccionados en el árbol, o
  B) sin selección: uno por cada pieza de origen más nueva que el maestro
  (nivel superior; las copias de patrones siguen a su original).
  Muestra cuántos y el tiempo estimado antes de empezar. Sin suprimir/
  reactivar. Después Ctrl+Q, 21 y guardar. Log: log_connection_elements.txt.

20_ActualizarCarpetas  (numeración de Fede: 20)
  Abrís una pieza de cada carpeta: reconstruye, revisa errores y guarda TODAS
  las piezas de esas carpetas (en silencio, de a una). Las que ya están
  abiertas no se tocan. Log: log_actualizar.txt en cada carpeta.

21_RepararIndents  (numeración de Fede: 21)
  Borra SOLO los Indent (Punch) que quedaron con error y rehace los que
  faltan, igual que la 09 (1 mm). No toca carpetas ni propiedades de la cut
  list. Los nuevos quedan al final del árbol. Log: RepararIndents_log.txt.

22_VerificarTodo  (numeración de Fede: 22)
  Solo revisa (no modifica): Indent rotos, perfiles que todavía chocan,
  carpetas de cut list sin nombre / vacías / con propiedades faltantes o
  cantidad vieja, y cada pieza exportada (existe, cantidad, errores, y que
  su cuerpo coincida en posición y tamaño con el maestro). Informe con la
  lista de qué macro correr. verificacion_E.txt / verificacion_H.txt.

23_PropiedadesPlano  (código en macros/23_PropiedadesPlano.bas, ANSI + CRLF)
  Con el ensamble ABIERTO: recorre todos los niveles, toma cada pieza y
  cada configuración y completa las propiedades del formato de hoja
  "Laurus - a3/a4 - iso" (plantilla Custom Properties template.prtprp):
  Revision, Material (vínculo SW-Material), Perfil (chapas: espesor),
  Operación Manuf, Finish, Project, SubAssembly, DrawnBy, DrawnDate,
  Weight (vínculo SW-Mass de la config), "Código" (grabado láser: lo que
  va después de " - " en el nombre, + "-<config>", Mirror = SUFIJO_MIRROR),
  "Configuración" (nombre de la config; vacío si es Default, Mirror o
  Predeterminado), QuantxSubassembly y CuantxProject (recalculadas).
  No pisa lo que ya tiene valor (salvo SOBREESCRIBIR). No toca Aprobado,
  CheckedBy, CheckedDate, Quant ni Description. Saltea suprimidos,
  excluidos de la lista de materiales y Toolbox. No guarda (GUARDAR).
  SOLO_PRUEBA_N. Log: log_propiedades_plano.txt junto al ensamble.

----------------------------------------------------------------------------
CADENA DESPUÉS DE CAMBIAR PIEZAS DE UNIÓN (numeración de Fede)
  Con una COPIA de los maestros como respaldo. Para cada maestro (E y después H):
   1. Subir la freeze bar arriba de todo.
   2. 19 ActualizarUniones          -> regenera los connection elements
   3. 21 RepararIndents             -> borra los Indent rotos y rehace los que faltan
   4. Ctrl+Q y guardar
  Con los DOS maestros abiertos:
   5. 14 PropiedadesCutList (en E y en H) -> nombres/propiedades/cantidades
   6. 01 ExportarPiezas             -> actualiza las piezas existentes (no recrea:
                                       los planos siguen apuntando a los mismos archivos)
   7. 20 ActualizarCarpetas         -> rebuild + guardar de todas las piezas
   8. 22 VerificarTodo (en E y en H) -> repetir lo que diga hasta "TODO OK"
   9. Bajar la freeze bar debajo de los Indent y guardar los maestros
  10. 17 STEP / 18 SAT              -> archivos de corte
  Los planos se actualizan solos al abrirlos.

----------------------------------------------------------------------------
FLUJO SUGERIDO DESPUÉS DE CAMBIOS EN UN MAESTRO
  1. 02_DiagnosticoErrores  -> ver si hay errores
  2. 03_BorrarHuerfanos     -> si aparecen connection elements huérfanos
  3. 09_IndentGussets       -> rehacer ranuras (borrar los Indent y correrla)
  4. 01_ExportarPiezas      -> exportar / actualizar piezas
  5. 11_GrabarCodigoLote    -> grabar el código en las piezas nuevas
  6. 08_RebuildForzado      -> dejar todo reconstruido y guardado
  Cambios en piezas de unión: 19 (uniones) en E y H, guardar maestros,
  20 en las carpetas, 17 / 18 para regenerar STEP y SAT.


## 01_ExportarPiezas.bas

```vba
' ============================================================================
' 01 - EXPORTAR PIEZAS DESDE VARIOS MAESTROS (Encastre / Horquilla)
' ----------------------------------------------------------------------------
' Recorre la cut list de cada maestro, compara las carpetas con el mismo nombre
' entre maestros y exporta un part derivado por pieza distinta:
'   - igual en todos los maestros  -> un solo archivo (compartida)
'   - distinta entre maestros      -> un archivo por maestro, con sufijo -E / -H
'   - existe en un solo maestro    -> un archivo, sin sufijo
' Guarda en <proyecto>.01 - Perfiles / .02 - Gussets / .03 - Bridas y carga las
' propiedades del rótulo en la configuración del part (Description, Perfil,
' Material, Quant..., Weight vinculado a ecuación, etc.).
' Uso: abrir cualquiera de los maestros (los demás se abren solos) y correr.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
' Maestros (en la misma carpeta que el maestro abierto), sufijo y nombre de subconjunto
Const MAESTROS As String = "10.03.01 - Medio Scrapper - E.SLDPRT|10.03.01 - Medio Scrapper - H.SLDPRT"
Const SUFIJOS As String = "E|H"
Const SUBCONJ As String = "Encastre|Horquilla"
Const PREF_SUBASM As String = "Reticulado "          ' SubAssembly = PREF_SUBASM & subconjunto
' Clasificación de cada carpeta de cut list (en este orden):
'   1) BRIDAS: el primer tramo del nombre (lo que va antes de " - ") es uno de
'      PREF_BRIDAS, exacto. Ej.: "BLT - UT", "BS - G - G1", "H", "ES".
'      Los gussets de brida ("BLT - G - G1") van con su brida, salvo que
'      GUSSET_BRIDA_EN_BRIDAS = False (entonces van a Gussets).
'   2) GUSSETS: el nombre cumple uno de PREF_GUSSETS (patrones Like) y la
'      carpeta NO tiene LENGTH. Ej.: "G1", "G10", "R - AL", "R - ALA - L290".
'   3) Cualquier otra chapa (sin LENGTH): a Gussets si CHAPAS_A_GUSSETS = True
'      (ej. "N1"); si no, a Perfiles.
'   4) El resto (con LENGTH): Perfiles.
Const PREF_BRIDAS As String = "BLT|BS|BSR|BP|E|EI|ES|H|HI|HS"
Const PREF_GUSSETS As String = "G#*|GX*|R - AL*"
Const GUSSET_BRIDA_EN_BRIDAS As Boolean = True
Const CHAPAS_A_GUSSETS As Boolean = True
Const SUF_PERFILES As String = ".01 - Perfiles"
Const SUF_GUSSETS As String = ".02 - Gussets"
Const SUF_BRIDAS As String = ".03 - Bridas"
' Datos para el rótulo
Const PROYECTO As String = "10.03 - Scrapper"
Const N_EQUIPOS As Long = 1                          ' equipos completos en el proyecto
Const DIBUJO As String = "Ing. Federico Allegri"
Const MATERIAL As String = "Acero estructural F24"
Const OP_PERFIL As String = "Corte láser"
Const OP_CHAPA As String = "Corte láser"
Const TERMINACION As String = ""
Const REVISION As String = "0"
Const DENSIDAD As Double = 7850                      ' kg/m3 (chequeo y respaldo del peso)
' Comportamiento
Const ACTUALIZAR_EXISTENTES As Boolean = True        ' si el part existe, actualizar propiedades
Const TOL_REL As Double = 0.001                      ' elegir representativo dentro de la carpeta
Const TOL_VOL_ABS As Double = 0.000000001            ' 1 mm3: comparar entre maestros
Const TOL_AREA_ABS As Double = 0.000001              ' 1 mm2
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swM As SldWorks.ModelDoc2                        ' maestro actual
Dim docs() As SldWorks.ModelDoc2, abiertoAntes() As Boolean
Dim nomM() As String, suf() As String, subc() As String, nM As Long
Dim colFolders As Collection
Dim vistos As Object
Dim sCsv As String, sLogFile As String
Dim sDir As String, sProy As String
Dim datos() As Object
Dim plan As Object
Dim nOk As Long, nAct As Long, nErr As Long

Sub main()
    Set swApp = Application.SldWorks
    Dim swAct As SldWorks.ModelDoc2
    Set swAct = swApp.ActiveDoc
    If swAct Is Nothing Then MsgBox "Abrí uno de los maestros primero.": Exit Sub
    If swAct.GetPathName = "" Then MsgBox "Guardá el maestro primero.": Exit Sub
    sDir = Left(swAct.GetPathName, InStrRev(swAct.GetPathName, "\"))

    ' Listas de maestros
    Dim vM As Variant, vS As Variant, vC As Variant, i As Long, lE As Long, lW As Long
    vM = Split(MAESTROS, "|"): vS = Split(SUFIJOS, "|"): vC = Split(SUBCONJ, "|")
    If UBound(vM) <> UBound(vS) Or UBound(vM) <> UBound(vC) Then
        MsgBox "MAESTROS, SUFIJOS y SUBCONJ deben tener la misma cantidad de elementos.": Exit Sub
    End If
    nM = UBound(vM) + 1
    ReDim docs(nM - 1): ReDim abiertoAntes(nM - 1): ReDim nomM(nM - 1): ReDim suf(nM - 1): ReDim subc(nM - 1)

    ' Código de proyecto: lo que va antes del primer " - " en el nombre del primer maestro
    Dim p As Long
    p = InStr(CStr(vM(0)), " - ")
    If p = 0 Then MsgBox "El nombre del maestro no tiene el formato 'CÓDIGO - Nombre'.": Exit Sub
    sProy = Trim(Left(CStr(vM(0)), p - 1))
    CrearCarpeta CarpetaDe("P"): CrearCarpeta CarpetaDe("G"): CrearCarpeta CarpetaDe("B")

    sLogFile = sDir & "log_piezas.txt"
    IniciarLog
    Anotar "Inicio: " & Now

    ' Abrir maestros
    For i = 0 To nM - 1
        nomM(i) = Trim(CStr(vM(i))): suf(i) = Trim(CStr(vS(i))): subc(i) = Trim(CStr(vC(i)))
        Set docs(i) = swApp.GetOpenDocumentByName(sDir & nomM(i))
        abiertoAntes(i) = Not docs(i) Is Nothing
        If docs(i) Is Nothing Then
            Set docs(i) = swApp.OpenDoc6(sDir & nomM(i), swDocPART, swOpenDocOptions_Silent, "", lE, lW)
        End If
        If docs(i) Is Nothing Then
            MsgBox "No pude abrir " & sDir & nomM(i): Exit Sub
        End If
    Next i

    sCsv = "Archivo;Tipo;Descripción;Carpeta cut list;Subconjunto;Cant. proyecto;Peso unit.;Resultado" & vbCrLf

    ' Fase 1: medir
    ReDim datos(nM - 1)
    For i = 0 To nM - 1
        Anotar "== Midiendo " & nomM(i)
        Activar i
        Set datos(i) = CreateObject("Scripting.Dictionary")
        Recolectar datos(i), subc(i)
    Next i

    ' Fase 2: decidir
    Decidir

    ' Fase 3: exportar
    For i = 0 To nM - 1
        Anotar "== Exportando desde " & nomM(i)
        Activar i
        ExportarMaestro i
    Next i

    ' Cerrar los maestros que abrió la macro
    For i = 0 To nM - 1
        If Not abiertoAntes(i) Then swApp.CloseDoc docs(i).GetTitle
    Next i
    swApp.ActivateDoc3 swAct.GetTitle, False, swDontRebuildActiveDoc, lE

    EscribirArchivo sDir & "resumen_piezas.csv", sCsv
    Anotar "Fin: " & Now & "  |  creadas: " & nOk & "  actualizadas: " & nAct & "  errores: " & nErr
    MsgBox "Terminado." & vbCrLf & "Creadas: " & nOk & "   Actualizadas: " & nAct & "   Errores: " & nErr & _
           vbCrLf & vbCrLf & "Detalle en: " & sLogFile
End Sub

' ---------- Maestro activo ----------
Sub Activar(ByVal i As Long)
    Dim lE As Long
    Set swM = docs(i)
    swApp.ActivateDoc3 swM.GetTitle, False, swDontRebuildActiveDoc, lE
    swM.ForceRebuild3 False
    Dim f As SldWorks.Feature, bf As SldWorks.BodyFolder
    Set f = swM.FirstFeature
    Do While Not f Is Nothing
        If f.GetTypeName2 = "SolidBodyFolder" Then
            Set bf = f.GetSpecificFeature2
            bf.UpdateCutList
            Exit Do
        End If
        Set f = f.GetNextFeature
    Loop
End Sub

' ---------- Fase 1 ----------
Sub Recolectar(ByVal d As Object, ByVal etiqueta As String)
    Dim i As Long, f As SldWorks.Feature, bf As SldWorks.BodyFolder, vB As Variant
    Dim idx As Long, v As Double, a As Double, k As String
    Set colFolders = New Collection
    Set vistos = CreateObject("Scripting.Dictionary")
    RecorrerNivel swM.FirstFeature, True
    For i = 1 To colFolders.Count
        Set f = colFolders(i)
        Set bf = f.GetSpecificFeature2
        vB = bf.GetBodies
        If Not IsEmpty(vB) Then
            idx = Representativo(vB, v, a, "[" & etiqueta & "] " & f.Name)
            k = LCase(Trim(f.Name))
            If Not d.Exists(k) Then
                d.Add k, Array(v, a, UBound(vB) + 1, TipoDe(f), Limpiar(Trim(f.Name)))
                Anotar "[" & etiqueta & "] " & f.Name & " -> " & Choose(InStr("PGB", TipoDe(f)), "Perfiles", "Gussets", "Bridas")
                If LCase(Left(f.Name, 13)) = "cut-list-item" Then _
                    Anotar "[" & etiqueta & "] AVISO: carpeta sin nombrar (" & f.Name & ")."
            End If
        End If
    Next i
End Sub

Function Representativo(ByVal vB As Variant, ByRef vol As Double, ByRef area As Double, ByVal nombre As String) As Long
    Dim nb As Long, i As Long, j As Long, mp As Variant, swB As SldWorks.Body2
    nb = UBound(vB) + 1
    Dim vv() As Double, aa() As Double: ReDim vv(nb - 1): ReDim aa(nb - 1)
    For i = 0 To nb - 1
        Set swB = vB(i)
        mp = swB.GetMassProperties(1)
        vv(i) = mp(3): aa(i) = mp(4)
    Next i
    Dim best As Long, bestCnt As Long, cnt As Long, nDif As Long
    bestCnt = -1
    For i = 0 To nb - 1
        cnt = 0
        For j = 0 To nb - 1
            If Abs(vv(i) - vv(j)) <= TOL_REL * Abs(vv(i)) Then cnt = cnt + 1
        Next j
        If cnt > bestCnt Then bestCnt = cnt: best = i
    Next i
    If nombre <> "" Then
        For i = 0 To nb - 1
            If Abs(vv(i) - vv(best)) > TOL_VOL_ABS Or Abs(aa(i) - aa(best)) > TOL_AREA_ABS Then nDif = nDif + 1
        Next i
        If nDif > 0 Then Anotar nombre & ": AVISO, " & nDif & " de " & nb & " cuerpos no son idénticos al representativo."
    End If
    vol = vv(best): area = aa(best)
    Representativo = best
End Function

' ---------- Fase 2 ----------
Sub Decidir()
    Dim todas As Object, k As Variant, i As Long, ref As Long, nPres As Long, iguales As Boolean, it As Variant
    Set todas = CreateObject("Scripting.Dictionary")
    Set plan = CreateObject("Scripting.Dictionary")
    For i = 0 To nM - 1
        For Each k In datos(i).Keys
            If Not todas.Exists(k) Then todas.Add k, True
        Next k
    Next i
    For Each k In todas.Keys
        ref = -1: nPres = 0: iguales = True
        For i = 0 To nM - 1
            If datos(i).Exists(k) Then
                nPres = nPres + 1
                If ref = -1 Then
                    ref = i
                ElseIf Abs(datos(ref)(k)(0) - datos(i)(k)(0)) > TOL_VOL_ABS Or _
                       Abs(datos(ref)(k)(1) - datos(i)(k)(1)) > TOL_AREA_ABS Then
                    iguales = False
                End If
            End If
        Next i
        it = datos(ref)(k)
        If nPres = 1 Then
            plan.Add ref & "|" & k, Array(it(4), "unica")
        ElseIf iguales And nPres = nM Then
            plan.Add ref & "|" & k, Array(it(4), "compartida")
        Else
            For i = 0 To nM - 1
                If datos(i).Exists(k) Then plan.Add i & "|" & k, Array(datos(i)(k)(4) & "-" & suf(i), "propia")
            Next i
        End If
    Next k
End Sub

' ---------- Fase 3 ----------
Sub ExportarMaestro(ByVal m As Long)
    Dim i As Long, f As SldWorks.Feature, bf As SldWorks.BodyFolder, vB As Variant
    Dim k As String, pk As String, idx As Long, v As Double, a As Double, it As Variant
    Dim swB As SldWorks.Body2, lE As Long
    Set colFolders = New Collection
    Set vistos = CreateObject("Scripting.Dictionary")
    RecorrerNivel swM.FirstFeature, True
    For i = 1 To colFolders.Count
        Set f = colFolders(i)
        k = LCase(Trim(f.Name))
        pk = m & "|" & k
        If plan.Exists(pk) Then
            Set bf = f.GetSpecificFeature2
            vB = bf.GetBodies
            If Not IsEmpty(vB) Then
                idx = Representativo(vB, v, a, "")
                Set swB = vB(idx)
                it = plan(pk)
                Exportar swB, CStr(it(0)), CStr(it(1)), f, m, k
                swApp.ActivateDoc3 swM.GetTitle, False, swDontRebuildActiveDoc, lE
            End If
            plan.Remove pk
        End If
    Next i
End Sub

Sub Exportar(ByVal swBody As SldWorks.Body2, ByVal codigo As String, ByVal modo As String, _
             ByVal swFeat As SldWorks.Feature, ByVal m As Long, ByVal k As String)
    Dim tipo As String, nombre As String, sFile As String, sArch As String, existia As Boolean
    Dim lErr As Long, lWarn As Long, bRet As Boolean, i As Long
    tipo = datos(m)(k)(3)
    nombre = PrefijoDe(tipo) & " - " & codigo
    sArch = nombre & ".SLDPRT"
    sFile = CarpetaDe(tipo) & sArch
    existia = (Dir(sFile) <> "")
    If existia And Not ACTUALIZAR_EXISTENTES Then Anotar nombre & ": ya existe -> omitido": Exit Sub

    ' ---- Datos de la cut list y de la geometría (del cuerpo en el maestro)
    Dim cpF As SldWorks.CustomPropertyManager, vN As Variant, v As String, r As String, pn As String
    Dim sPerfil As String, sLength As String
    Set cpF = swFeat.CustomPropertyManager
    cpF.Get4 "Perfil", False, v, sPerfil: sPerfil = Trim(sPerfil)
    cpF.Get4 "LENGTH", False, v, sLength: sLength = Trim(sLength)

    Dim esPerfil As Boolean, esp As Double, lg As Double, an As Double, okGeo As Boolean
    esPerfil = (Len(sLength) > 0 And Val(Replace(sLength, ",", ".")) > 0)
    okGeo = Geometria(swBody, esp, lg, an)

    Dim sDesc As String, sPerfilOut As String, sLargo As String, largoMM As Double
    If esPerfil Then
        sDesc = DescPerfil(sPerfil)
        If sDesc = "" Then sDesc = "Perfil " & codigo
        sPerfilOut = IIf(sPerfil <> "", sPerfil, sDesc)
        largoMM = Val(Replace(sLength, ",", "."))
    Else
        If okGeo Then
            sDesc = "Chapa " & EspTexto(esp * 1000)
            sPerfilOut = "Chapa " & EspPerfil(esp * 1000)
            largoMM = lg * 1000
        Else
            sDesc = "Pieza " & codigo: sPerfilOut = "": largoMM = 0
        End If
    End If
    sLargo = IIf(largoMM > 0, Num(largoMM), "")

    ' Cantidades y subconjunto
    Dim qProj As Long, sQSub As String, sSub As String, sOrigen As String
    If modo = "compartida" Then
        For i = 0 To nM - 1
            qProj = qProj + datos(i)(k)(2)
            sQSub = sQSub & IIf(sQSub = "", "", " / ") & subc(i) & ": " & datos(i)(k)(2)
            sSub = sSub & IIf(sSub = "", PREF_SUBASM, " y ") & subc(i)
        Next i
        sOrigen = "Todos"
    Else
        qProj = datos(m)(k)(2)
        sQSub = CStr(datos(m)(k)(2))
        sSub = PREF_SUBASM & subc(m)
        sOrigen = nomM(m)
    End If
    qProj = qProj * N_EQUIPOS

    Dim pesoU As Double
    pesoU = datos(m)(k)(0) * DENSIDAD

    ' ---- Crear el part si no existe
    If Not existia Then
        Dim swPartM As SldWorks.PartDoc
        Set swPartM = swM
        swM.ClearSelection2 True
        swBody.Select2 False, Nothing
        bRet = swPartM.SaveToFile3(sFile, swSaveAsOptions_Silent, swCutListTransferOptions_CutListProperties, _
                                   False, "", lErr, lWarn)
        If Dir(sFile) = "" Then
            nErr = nErr + 1
            Anotar nombre & ": ERROR al crear el part (error " & lErr & ", aviso " & lWarn & ")"
            sCsv = sCsv & sArch & ";" & tipo & ";" & sDesc & ";" & swFeat.Name & ";;;;ERROR" & vbCrLf
            Exit Sub
        End If
    End If

    Dim swPiece As SldWorks.ModelDoc2
    Set swPiece = swApp.GetOpenDocumentByName(sFile)
    If swPiece Is Nothing Then Set swPiece = swApp.OpenDoc6(sFile, swDocPART, swOpenDocOptions_Silent, "", lErr, lWarn)
    If swPiece Is Nothing Then
        nErr = nErr + 1
        Anotar nombre & ": ERROR al abrir el part (error " & lErr & ", aviso " & lWarn & ")"
        Exit Sub
    End If

    Dim sCfgP As String
    sCfgP = swPiece.ConfigurationManager.ActiveConfiguration.Name

    ' ---- Ecuaciones de peso (masa / 1000 redondeada a 1 decimal)
    Dim okEq As Boolean
    okEq = SetEcuacion(swPiece, "Weight in Kg", "int(""SW-Mass@" & sArch & """ / 100 + 0.5) / 10")
    If okEq Then okEq = SetEcuacion(swPiece, "Peso total en Kg", """Weight in Kg"" * " & qProj)
    swPiece.ForceRebuild3 False

    ' ---- Propiedades en la configuración activa del part
    Dim cp As SldWorks.CustomPropertyManager
    Set cp = swPiece.Extension.CustomPropertyManager(sCfgP)

    vN = cpF.GetNames
    If Not IsEmpty(vN) Then
        For i = 0 To UBound(vN)
            pn = CStr(vN(i))
            cpF.Get4 pn, False, v, r
            Prop cp, pn, r
        Next i
    End If

    Prop cp, "Description", sDesc
    Prop cp, "Perfil", sPerfilOut
    Prop cp, "Material", MATERIAL
    Prop cp, "Operación Manuf", IIf(esPerfil, OP_PERFIL, OP_CHAPA)
    Prop cp, "Project", PROYECTO
    Prop cp, "SubAssembly", sSub
    Prop cp, "Quant", CStr(qProj)
    Prop cp, "QuantxProject", CStr(qProj)
    Prop cp, "QuantxSubassembly", sQSub
    Prop cp, "DrawnBy", DIBUJO
    Prop cp, "DrawnDate", Format(Date, "dd/mm/yyyy")
    If sLargo <> "" Then Prop cp, "Total Bounding Box Length", sLargo
    If Not esPerfil And okGeo Then
        Prop cp, "Total Bounding Box Width", Num(an * 1000)
        Prop cp, "Total Bounding Box Thickness", Num(esp * 1000)
    End If
    PropSiVacia cp, "Revision", REVISION
    PropSiVacia cp, "Finish", TERMINACION
    PropSiVacia cp, "CheckedBy", ""
    PropSiVacia cp, "CheckedDate", ""

    If okEq Then
        Prop cp, "Weight", """Weight in Kg@" & sCfgP & "@" & sArch & """ kg"
        Prop cp, "Peso total", """Peso total en Kg@" & sCfgP & "@" & sArch & """ kg"
        ' Chequeo de unidades: si la masa del part está en kg, sacar la división por 1000
        Dim sEval As String, wEval As Double
        cp.Get4 "Weight", False, v, sEval
        wEval = Val(Replace(sEval, ",", "."))
        If pesoU > 0.05 And wEval < pesoU / 100 Then
            SetEcuacion swPiece, "Weight in Kg", "int(""SW-Mass@" & sArch & """ * 10 + 0.5) / 10"
            swPiece.ForceRebuild3 False
            Anotar nombre & ": la masa del part está en kg, se ajustó la ecuación de peso."
        End If
    Else
        Prop cp, "Weight", Format(pesoU, "0.0") & " kg"
        Prop cp, "Peso total", Format(pesoU * qProj, "0.0") & " kg"
        Anotar nombre & ": AVISO, no se pudo crear la ecuación de peso; se cargó un valor fijo."
    End If

    Prop cp, "Código", codigo
    Prop cp, "Pieza", nombre
    Prop cp, "Maestro origen", sOrigen
    If modo = "compartida" Then
        For i = 0 To nM - 1
            Prop cp, "Cantidad " & subc(i), CStr(datos(i)(k)(2))
        Next i
    Else
        Prop cp, "Cantidad " & subc(m), CStr(datos(m)(k)(2))
    End If
    If esPerfil And largoMM > 0 Then Prop cp, "Largo total", Format(largoMM * qProj / 1000, "0.00") & " m"

    swPiece.ForceRebuild3 False
    swPiece.Save3 swSaveAsOptions_Silent, lErr, lWarn
    swApp.CloseDoc swPiece.GetTitle

    Dim res As String
    If existia Then
        nAct = nAct + 1: res = "actualizado"
    Else
        nOk = nOk + 1: res = "creado"
    End If
    Anotar nombre & ": " & res & " (" & modo & ") | " & sDesc & " | " & sSub & " | cant. proyecto " & qProj
    sCsv = sCsv & sArch & ";" & tipo & ";" & sDesc & ";" & swFeat.Name & ";" & sSub & ";" & _
           qProj & ";" & Format(pesoU, "0.0") & ";" & res & vbCrLf
End Sub

' ---------- Ecuaciones ----------
Function SetEcuacion(ByVal md As SldWorks.ModelDoc2, ByVal nombre As String, ByVal expr As String) As Boolean
    Dim em As SldWorks.EquationMgr, i As Long, s As String, idx As Long
    Set em = md.GetEquationMgr
    If em Is Nothing Then Exit Function
    For i = em.GetCount - 1 To 0 Step -1
        s = Trim(em.Equation(i))
        If InStr(1, s, """" & nombre & """", vbTextCompare) = 1 Then em.Delete i
    Next i
    idx = em.Add2(-1, """" & nombre & """ = " & expr, True)
    SetEcuacion = (idx >= 0)
End Function

' ---------- Propiedades ----------
Sub Prop(ByVal cp As SldWorks.CustomPropertyManager, ByVal nombre As String, ByVal valor As String)
    cp.Add3 nombre, swCustomInfoText, valor, swCustomPropertyReplaceValue
End Sub

Sub PropSiVacia(ByVal cp As SldWorks.CustomPropertyManager, ByVal nombre As String, ByVal valor As String)
    Dim v As String, r As String
    cp.Get4 nombre, False, v, r
    If Trim(v) = "" Then cp.Add3 nombre, swCustomInfoText, valor, swCustomPropertyReplaceValue
End Sub

' "Perfil estructural 80x80x6,35" -> "Perfil cuadrado 80x80x6.35"
Function DescPerfil(ByVal perfil As String) As String
    Dim re As Object, mt As Object, a As String, b As String, t As String
    Set re = CreateObject("VBScript.RegExp")
    re.IgnoreCase = True
    re.Pattern = "(HEB|IPN|UPN|IPE|HEA)\s*(\d+)"
    If re.Test(perfil) Then
        Set mt = re.Execute(perfil)(0)
        DescPerfil = "Perfil " & UCase(mt.SubMatches(0)) & " " & mt.SubMatches(1)
        Exit Function
    End If
    re.Pattern = "(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)"
    If re.Test(perfil) Then
        Set mt = re.Execute(perfil)(0)
        a = Replace(mt.SubMatches(0), ",", "."): b = Replace(mt.SubMatches(1), ",", "."): t = Replace(mt.SubMatches(2), ",", ".")
        If a = b Then
            DescPerfil = "Perfil cuadrado " & a & "x" & b & "x" & t
        Else
            DescPerfil = "Perfil rectangular " & a & "x" & b & "x" & t
        End If
        Exit Function
    End If
    DescPerfil = perfil
End Function

Function EspTexto(ByVal mm As Double) As String
    Dim fr As Variant, vals As Variant, i As Long
    fr = Array("3/16""", "1/4""", "5/16""", "3/8""", "1/2""", "5/8""", "3/4""", "1""")
    vals = Array(4.7625, 6.35, 7.9375, 9.525, 12.7, 15.875, 19.05, 25.4)
    For i = 0 To UBound(vals)
        If Abs(mm - vals(i)) < 0.05 Then EspTexto = fr(i) & " (" & Num(mm) & " mm)": Exit Function
    Next i
    EspTexto = Num(mm) & " mm"
End Function

' Espesor para la propiedad Perfil: 5/8" - 15.875 mm (o "12 mm" si no es fraccionario)
Function EspPerfil(ByVal mm As Double) As String
    Dim fr As Variant, vals As Variant, i As Long
    fr = Array("3/16""", "1/4""", "5/16""", "3/8""", "1/2""", "5/8""", "3/4""", "1""")
    vals = Array(4.7625, 6.35, 7.9375, 9.525, 12.7, 15.875, 19.05, 25.4)
    For i = 0 To UBound(vals)
        If Abs(mm - vals(i)) < 0.05 Then EspPerfil = fr(i) & " - " & Replace(Format(vals(i), "0.0##"), ",", ".") & " mm": Exit Function
    Next i
    EspPerfil = Num(mm) & " mm"
End Function

Function Num(ByVal x As Double) As String
    Dim s As String
    s = Format(Round(x, 2), "0.00")
    s = Replace(s, ",", ".")
    Do While Right(s, 1) = "0": s = Left(s, Len(s) - 1): Loop
    If Right(s, 1) = "." Then s = Left(s, Len(s) - 1)
    Num = s
End Function

' Espesor, largo y ancho de una chapa (en m), a partir de sus caras planas
Function Geometria(ByVal b As SldWorks.Body2, ByRef esp As Double, ByRef largo As Double, ByRef ancho As Double) As Boolean
    Dim vF As Variant, i As Long, f As SldWorks.Face2, fMax As SldWorks.Face2, s As SldWorks.Surface
    Dim aMax As Double, pp As Variant, q As Variant, n(2) As Double, p0(2) As Double, d As Double, dt As Double
    vF = b.GetFaces
    If IsEmpty(vF) Then Exit Function
    For i = 0 To UBound(vF)
        Set f = vF(i): Set s = f.GetSurface
        If s.IsPlane Then
            If f.GetArea > aMax Then aMax = f.GetArea: Set fMax = f
        End If
    Next i
    If fMax Is Nothing Then Exit Function
    Set s = fMax.GetSurface: pp = s.PlaneParams
    n(0) = pp(0): n(1) = pp(1): n(2) = pp(2): p0(0) = pp(3): p0(1) = pp(4): p0(2) = pp(5)

    esp = 1E+30
    For i = 0 To UBound(vF)
        Set f = vF(i): Set s = f.GetSurface
        If s.IsPlane Then
            q = s.PlaneParams
            dt = n(0) * q(0) + n(1) * q(1) + n(2) * q(2)
            If Abs(Abs(dt) - 1) < 0.000001 Then
                d = Abs((q(3) - p0(0)) * n(0) + (q(4) - p0(1)) * n(1) + (q(5) - p0(2)) * n(2))
                If d > 0.00001 And d < esp Then esp = d
            End If
        End If
    Next i
    If esp > 1E+29 Then Exit Function

    Dim vE As Variant, e As SldWorks.Edge, sv As SldWorks.Vertex, ev As SldWorks.Vertex
    Dim a1 As Variant, a2 As Variant, L As Double, Lmax As Double, u(2) As Double, v(2) As Double
    vE = fMax.GetEdges
    For i = 0 To UBound(vE)
        Set e = vE(i)
        If e.GetCurve.IsLine Then
            Set sv = e.GetStartVertex: Set ev = e.GetEndVertex
            If Not sv Is Nothing And Not ev Is Nothing Then
                a1 = sv.GetPoint: a2 = ev.GetPoint
                L = Sqr((a2(0) - a1(0)) ^ 2 + (a2(1) - a1(1)) ^ 2 + (a2(2) - a1(2)) ^ 2)
                If L > Lmax Then
                    Lmax = L
                    u(0) = (a2(0) - a1(0)) / L: u(1) = (a2(1) - a1(1)) / L: u(2) = (a2(2) - a1(2)) / L
                End If
            End If
        End If
    Next i
    If Lmax = 0 Then Exit Function
    v(0) = n(1) * u(2) - n(2) * u(1): v(1) = n(2) * u(0) - n(0) * u(2): v(2) = n(0) * u(1) - n(1) * u(0)

    Dim vV As Variant, pt As Variant, pu As Double, pv As Double
    Dim uMin As Double, uMax As Double, vMin As Double, vMax As Double
    uMin = 1E+30: vMin = 1E+30: uMax = -1E+30: vMax = -1E+30
    vV = b.GetVertices
    If IsEmpty(vV) Then Exit Function
    For i = 0 To UBound(vV)
        pt = vV(i).GetPoint
        pu = pt(0) * u(0) + pt(1) * u(1) + pt(2) * u(2)
        pv = pt(0) * v(0) + pt(1) * v(1) + pt(2) * v(2)
        If pu < uMin Then uMin = pu
        If pu > uMax Then uMax = pu
        If pv < vMin Then vMin = pv
        If pv > vMax Then vMax = pv
    Next i
    largo = uMax - uMin: ancho = vMax - vMin
    If ancho > largo Then d = largo: largo = ancho: ancho = d
    Geometria = True
End Function

' ---------- Carpetas y tipos ----------
Function CarpetaDe(ByVal tipo As String) As String
    Select Case tipo
        Case "B": CarpetaDe = sDir & sProy & SUF_BRIDAS & "\"
        Case "G": CarpetaDe = sDir & sProy & SUF_GUSSETS & "\"
        Case Else: CarpetaDe = sDir & sProy & SUF_PERFILES & "\"
    End Select
End Function

Function PrefijoDe(ByVal tipo As String) As String
    Select Case tipo
        Case "B": PrefijoDe = sProy & Left(SUF_BRIDAS, 3)
        Case "G": PrefijoDe = sProy & Left(SUF_GUSSETS, 3)
        Case Else: PrefijoDe = sProy & Left(SUF_PERFILES, 3)
    End Select
End Function

Function TipoDe(ByVal fCarpeta As SldWorks.Feature) As String
    Dim nombre As String, t As String, esPerfil As Boolean
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String
    nombre = Trim(fCarpeta.Name)
    Set cp = fCarpeta.CustomPropertyManager
    cp.Get4 "LENGTH", False, v, r
    esPerfil = (Val(Replace(Trim(r), ",", ".")) > 0)
    t = PrimerToken(nombre)
    If EnLista(t, PREF_BRIDAS) Then
        TipoDe = "B"
        If Not GUSSET_BRIDA_EN_BRIDAS And Not esPerfil And InStr(1, nombre, " - G", vbTextCompare) > 0 Then TipoDe = "G"
    ElseIf Not esPerfil And CumplePatron(nombre, PREF_GUSSETS) Then
        TipoDe = "G"
    ElseIf Not esPerfil And CHAPAS_A_GUSSETS Then
        TipoDe = "G"
    Else
        TipoDe = "P"
    End If
End Function

Function CumplePatron(ByVal nombre As String, ByVal lista As String) As Boolean
    Dim e As Variant
    For Each e In Split(lista, "|")
        If UCase(nombre) Like UCase(CStr(e)) Then CumplePatron = True: Exit Function
    Next e
End Function

Function PrimerToken(ByVal s As String) As String
    Dim p As Long
    s = Trim(s)
    p = InStr(s, " - "): If p > 0 Then s = Left(s, p - 1)
    p = InStr(s, "("): If p > 0 Then s = Left(s, p - 1)
    PrimerToken = LCase(Trim(s))
End Function

Function EnLista(ByVal tok As String, ByVal lista As String) As Boolean
    Dim e As Variant
    For Each e In Split(lista, "|")
        If tok = LCase(CStr(e)) Then EnLista = True: Exit Function
    Next e
End Function

Sub CrearCarpeta(ByVal ruta As String)
    If Dir(ruta, vbDirectory) = "" Then MkDir ruta
End Sub

' ---------- Recorrido del árbol (cada carpeta una sola vez) ----------
Sub RecorrerNivel(ByVal swFeat As SldWorks.Feature, ByVal esNivelSuperior As Boolean)
    Dim swSub As SldWorks.Feature
    Do While Not swFeat Is Nothing
        If swFeat.GetTypeName2 = "CutListFolder" Then
            If Not vistos.Exists(LCase(swFeat.Name)) Then
                vistos.Add LCase(swFeat.Name), True
                colFolders.Add swFeat
            End If
        End If
        Set swSub = swFeat.GetFirstSubFeature
        If Not swSub Is Nothing Then RecorrerNivel swSub, False
        If esNivelSuperior Then
            Set swFeat = swFeat.GetNextFeature
        Else
            Set swFeat = swFeat.GetNextSubFeature
        End If
    Loop
End Sub

' ---------- Utilidades ----------
Function Limpiar(ByVal s As String) As String
    Dim c As Variant
    For Each c In Array("\", "/", ":", "*", "?", """", "<", ">", "|")
        s = Replace(s, CStr(c), "-")
    Next c
    Limpiar = s
End Function

Sub IniciarLog()
    Dim f As Integer: f = FreeFile
    Open sLogFile For Output As #f
    Close #f
End Sub

Sub Anotar(ByVal s As String)
    If s = "" Then Exit Sub
    Dim f As Integer: f = FreeFile
    Open sLogFile For Append As #f
    Print #f, s
    Close #f
End Sub

Sub EscribirArchivo(ByVal ruta As String, ByVal texto As String)
    Dim f As Integer: f = FreeFile
    Open ruta For Output As #f
    Print #f, texto
    Close #f
End Sub
```

## 02_DiagnosticoErrores.bas

```vba
' ============================================================================
' 02 - DIAGNÓSTICO DE ERRORES
' ----------------------------------------------------------------------------
' Recorre TODO el árbol (incluidos los hijos de patterns, mirrors y carpetas)
' y lista los features con error o aviso, con su ruta y su tipo.
' Selecciona los de primer nivel para verlos en el árbol y en pantalla.
' El resultado se abre en el Bloc de notas.
' Uso: abrir la pieza y correr.
' ============================================================================
Option Explicit
Dim sOut As String
Dim swModel As SldWorks.ModelDoc2

Sub main()
    Dim swApp As SldWorks.SldWorks
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "Abrí la pieza primero.": Exit Sub

    swModel.ClearSelection2 True
    Recorrer swModel.FirstFeature, "", True
    If sOut = "" Then sOut = "No se encontraron features con error ni avisos."

    sOut = "Pieza: " & swModel.GetTitle & vbCrLf & _
           "Configuración: " & swModel.ConfigurationManager.ActiveConfiguration.Name & vbCrLf & _
           "Fecha: " & Now & vbCrLf & String(60, "-") & vbCrLf & sOut

    Dim sFile As String, f As Integer
    sFile = Environ("TEMP") & "\errores_solidworks.txt"
    f = FreeFile
    Open sFile For Output As #f
    Print #f, sOut
    Close #f
    Shell "notepad.exe """ & sFile & """", vbNormalFocus
End Sub

Sub Recorrer(ByVal swFeat As SldWorks.Feature, ByVal ruta As String, ByVal nivelSuperior As Boolean)
    Dim esAviso As Boolean, cod As Long
    Dim swSub As SldWorks.Feature
    Do While Not swFeat Is Nothing
        cod = swFeat.GetErrorCode2(esAviso)
        If cod <> 0 Then
            sOut = sOut & IIf(esAviso, "[Aviso] ", "[ERROR] ") & ruta & swFeat.Name & _
                   "   (tipo: " & swFeat.GetTypeName2 & ", código: " & cod & ")" & vbCrLf
            If nivelSuperior Then swFeat.Select2 True, 0
        End If
        Set swSub = swFeat.GetFirstSubFeature
        If Not swSub Is Nothing Then Recorrer swSub, ruta & swFeat.Name & " > ", False
        If nivelSuperior Then
            Set swFeat = swFeat.GetNextFeature
        Else
            Set swFeat = swFeat.GetNextSubFeature
        End If
    Loop
End Sub
```

## 03_BorrarHuerfanos.bas

```vba
' ============================================================================
' 03 - BORRAR CONNECTION ELEMENTS HUÉRFANOS
' ----------------------------------------------------------------------------
' Busca connection elements (StockInstanceFeat) y sus Body-Move/Copy que tienen
' error (referencias perdidas), aunque no aparezcan en el árbol, y los borra
' todos juntos con una sola reconstrucción.
' Si alguno no se puede borrar, ofrece suprimirlo en todas las configuraciones.
' Uso: guardar una copia, abrir la pieza y correr. Después Ctrl+Shift+Q.
' ============================================================================
Option Explicit
Dim colF As Collection

Sub main()
    Dim swApp As SldWorks.SldWorks, swModel As SldWorks.ModelDoc2
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "Abrí la pieza primero.": Exit Sub

    Set colF = New Collection
    Recorrer swModel.FirstFeature, True
    If colF.Count = 0 Then MsgBox "No hay connection elements huérfanos con error.": Exit Sub

    Dim i As Long, nSel As Long, sOut As String, f As SldWorks.Feature
    swModel.ClearSelection2 True
    For i = 1 To colF.Count
        Set f = colF(i)
        sOut = sOut & f.Name & " (" & f.GetTypeName2 & ")" & vbCrLf
        If f.Select2(True, 0) Then nSel = nSel + 1
    Next i

    If nSel > 0 Then
        If swModel.Extension.DeleteSelection2(swDelete_Absorbed + swDelete_Children) Then
            swModel.ForceRebuild3 False
            MsgBox nSel & " features eliminados:" & vbCrLf & vbCrLf & sOut
            Exit Sub
        End If
    End If

    ' No se pudieron borrar: suprimir en todas las configuraciones
    Dim nSup As Long
    For i = 1 To colF.Count
        Set f = colF(i)
        If f.SetSuppression2(swSuppressFeature, swAllConfiguration, Empty) Then nSup = nSup + 1
    Next i
    swModel.ForceRebuild3 False
    MsgBox "No se pudieron borrar. Se suprimieron " & nSup & " de " & colF.Count & _
           " en todas las configuraciones:" & vbCrLf & vbCrLf & sOut
End Sub

Sub Recorrer(ByVal swFeat As SldWorks.Feature, ByVal nivelSuperior As Boolean)
    Dim esAviso As Boolean, t As String, swSub As SldWorks.Feature
    Do While Not swFeat Is Nothing
        t = swFeat.GetTypeName2
        If (t = "StockInstanceFeat" Or t = "MoveCopyBody") And swFeat.GetErrorCode2(esAviso) <> 0 Then
            On Error Resume Next
            colF.Add swFeat, swFeat.Name
            On Error GoTo 0
        End If
        Set swSub = swFeat.GetFirstSubFeature
        If Not swSub Is Nothing Then Recorrer swSub, False
        If nivelSuperior Then
            Set swFeat = swFeat.GetNextFeature
        Else
            Set swFeat = swFeat.GetNextSubFeature
        End If
    Loop
End Sub
```

## 04_BuscarNombre.bas

```vba
' ============================================================================
' 04 - BUSCAR FEATURE POR NOMBRE
' ----------------------------------------------------------------------------
' Busca en TODO el árbol (incluidos features ocultos y anidados) los que tienen
' el nombre indicado, sin distinguir mayúsculas. Sirve cuando SolidWorks dice
' "el nombre ya existe" y el filtro del árbol no muestra nada.
' Uso: abrir la pieza, correr y escribir el nombre.
' ============================================================================
Option Explicit
Dim sBuscado As String, sOut As String

Sub main()
    Dim swApp As SldWorks.SldWorks, swModel As SldWorks.ModelDoc2
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "Abrí la pieza primero.": Exit Sub

    sBuscado = LCase(Trim(InputBox("Nombre a buscar:")))
    If sBuscado = "" Then Exit Sub

    Recorrer swModel.FirstFeature, "", True
    If sOut = "" Then sOut = "No hay ningún feature con ese nombre." & vbCrLf & _
        "Probá con espacios al final o un guion distinto (- / –)."
    MsgBox sOut
End Sub

Sub Recorrer(ByVal swFeat As SldWorks.Feature, ByVal ruta As String, ByVal nivelSuperior As Boolean)
    Dim swSub As SldWorks.Feature
    Do While Not swFeat Is Nothing
        If LCase(Trim(swFeat.Name)) = sBuscado Then
            sOut = sOut & "Encontrado: " & ruta & swFeat.Name & "   (tipo: " & swFeat.GetTypeName2 & ")" & vbCrLf
        End If
        Set swSub = swFeat.GetFirstSubFeature
        If Not swSub Is Nothing Then Recorrer swSub, ruta & swFeat.Name & " > ", False
        If nivelSuperior Then
            Set swFeat = swFeat.GetNextFeature
        Else
            Set swFeat = swFeat.GetNextSubFeature
        End If
    Loop
End Sub
```

## 05_LiberarNombreCarpeta.bas

```vba
' ============================================================================
' 05 - LIBERAR NOMBRE DE CARPETA DE CUT LIST (carpetas fantasma)
' ----------------------------------------------------------------------------
' Busca carpetas de cut list con el nombre indicado (aunque no se vean).
'   - vacías        -> las borra
'   - con cuerpos   -> las renombra a <nombre>_viejo1, _viejo2...
' Así queda libre el nombre para la carpeta que corresponde.
' Uso: abrir la pieza, correr, escribir el nombre y después renombrar a mano
' la carpeta correcta.
' ============================================================================
Option Explicit
Dim sBuscado As String, colF As Collection

Sub main()
    Dim swApp As SldWorks.SldWorks, swModel As SldWorks.ModelDoc2
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "Abrí la pieza primero.": Exit Sub

    sBuscado = Trim(InputBox("Nombre de carpeta a liberar:"))
    If sBuscado = "" Then Exit Sub

    Set colF = New Collection
    Recorrer swModel.FirstFeature, True
    If colF.Count = 0 Then MsgBox "No hay carpetas de cut list con ese nombre.": Exit Sub

    Dim i As Long, f As SldWorks.Feature, bf As SldWorks.BodyFolder
    Dim n As Long, k As Long, sOut As String, nombre As String
    For i = 1 To colF.Count
        Set f = colF(i)
        nombre = f.Name
        Set bf = f.GetSpecificFeature2
        n = bf.GetBodyCount
        If n = 0 Then
            swModel.ClearSelection2 True
            If f.Select2(False, 0) And swModel.Extension.DeleteSelection2(0) Then
                sOut = sOut & nombre & " (vacía): borrada" & vbCrLf
            Else
                k = k + 1
                f.Name = sBuscado & "_viejo" & k
                sOut = sOut & nombre & " (vacía): no se pudo borrar, renombrada a " & f.Name & vbCrLf
            End If
        Else
            k = k + 1
            f.Name = sBuscado & "_viejo" & k
            sOut = sOut & nombre & " (" & n & " cuerpos): renombrada a " & f.Name & vbCrLf
        End If
    Next i
    swModel.ClearSelection2 True
    MsgBox sOut & vbCrLf & "Ahora podés renombrar la carpeta que quieras a """ & sBuscado & """."
End Sub

Sub Recorrer(ByVal swFeat As SldWorks.Feature, ByVal nivelSuperior As Boolean)
    Dim swSub As SldWorks.Feature
    Do While Not swFeat Is Nothing
        If swFeat.GetTypeName2 = "CutListFolder" And LCase(Trim(swFeat.Name)) = LCase(sBuscado) Then
            On Error Resume Next
            colF.Add swFeat, CStr(swFeat.GetID)
            On Error GoTo 0
        End If
        Set swSub = swFeat.GetFirstSubFeature
        If Not swSub Is Nothing Then Recorrer swSub, False
        If nivelSuperior Then
            Set swFeat = swFeat.GetNextFeature
        Else
            Set swFeat = swFeat.GetNextSubFeature
        End If
    Loop
End Sub
```

## 06_RenombrarCuerpos.bas

```vba
' ============================================================================
' 06 - RENOMBRAR CUERPOS SEGÚN SU CARPETA DE CUT LIST
' ----------------------------------------------------------------------------
' Cada cuerpo toma el nombre de su carpeta de cut list:
'   primer cuerpo -> "LS", siguientes -> "LS-02", "LS-03"...
' Útil para que Save Bodies / Auto-assign Titles use nombres legibles.
' Ojo: los cuerpos del Structure System pueden volver a su nombre por defecto
' al reconstruir; correrla justo antes de usarlos.
' Uso: abrir la pieza y correr.
' ============================================================================
Option Explicit
Dim vistos As Object

Sub main()
    Dim swApp As SldWorks.SldWorks, swModel As SldWorks.ModelDoc2
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "Abrí la pieza primero.": Exit Sub
    If swModel.GetType <> swDocPART Then MsgBox "Solo funciona en una pieza.": Exit Sub

    ' Pasada 1: nombres temporales (evita choques)
    Set vistos = CreateObject("Scripting.Dictionary")
    Recorrer swModel.FirstFeature, 1, True
    ' Pasada 2: nombres finales
    Set vistos = CreateObject("Scripting.Dictionary")
    Recorrer swModel.FirstFeature, 2, True

    MsgBox "Cuerpos renombrados."
End Sub

Sub Recorrer(ByVal swFeat As SldWorks.Feature, ByVal pasada As Integer, ByVal nivelSuperior As Boolean)
    Dim swSub As SldWorks.Feature
    Do While Not swFeat Is Nothing
        If swFeat.GetTypeName2 = "CutListFolder" Then
            If Not vistos.Exists(LCase(swFeat.Name)) Then
                vistos.Add LCase(swFeat.Name), True
                Renombrar swFeat, pasada
            End If
        End If
        Set swSub = swFeat.GetFirstSubFeature
        If Not swSub Is Nothing Then Recorrer swSub, pasada, False
        If nivelSuperior Then
            Set swFeat = swFeat.GetNextFeature
        Else
            Set swFeat = swFeat.GetNextSubFeature
        End If
    Loop
End Sub

Sub Renombrar(ByVal swFeat As SldWorks.Feature, ByVal pasada As Integer)
    Dim swFolder As SldWorks.BodyFolder, vBodies As Variant, i As Long, base As String
    Dim swB As SldWorks.Body2
    Set swFolder = swFeat.GetSpecificFeature2
    vBodies = swFolder.GetBodies
    If IsEmpty(vBodies) Then Exit Sub
    base = Limpiar(Trim(swFeat.Name))
    For i = 0 To UBound(vBodies)
        Set swB = vBodies(i)
        If pasada = 1 Then
            swB.Name = "TMP_" & base & "_" & i
        ElseIf i = 0 Then
            swB.Name = base
        Else
            swB.Name = base & "-" & Format(i + 1, "00")
        End If
    Next i
End Sub

Function Limpiar(ByVal s As String) As String
    Dim c As Variant
    For Each c In Array("\", "/", ":", "*", "?", """", "<", ">", "|")
        s = Replace(s, CStr(c), "-")
    Next c
    Limpiar = s
End Function
```

## 07_CrearEsqueletoEnsamble.bas

```vba
' ============================================================================
' 07 - CREAR ESQUELETO + ENSAMBLE DESDE EL MAESTRO
' ----------------------------------------------------------------------------
' 1) Guarda una copia del maestro como "<nombre> - Esqueleto.SLDPRT".
' 2) En la copia borra el Structure System y todo lo que viene después
'    (corners, connection elements, indents...), más Bounding Box y Weldment.
'    Quedan solo planos y croquis, editables.
' 3) Crea "<nombre> - Ensamble.SLDASM" con el esqueleto fijo en el origen.
' El maestro no se modifica.
' Uso: ajustar PRIMER_FEATURE, abrir el maestro y correr.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const PRIMER_FEATURE As String = "Estructural - Medio Puente"   ' nombre EXACTO del Structure System
Const BORRAR_EXTRA As String = "Bounding Box|Weldment"
' ===================================================

Sub main()
    Dim swApp As SldWorks.SldWorks
    Set swApp = Application.SldWorks
    Dim swMaster As SldWorks.ModelDoc2
    Set swMaster = swApp.ActiveDoc
    If swMaster Is Nothing Then MsgBox "Abrí la pieza maestra primero.": Exit Sub
    If swMaster.GetType <> swDocPART Then MsgBox "El documento activo no es una pieza.": Exit Sub
    If swMaster.GetPathName = "" Then MsgBox "Guardá la pieza maestra primero.": Exit Sub

    Dim sDir As String, sBase As String, sSk As String, sAsm As String
    sDir = Left(swMaster.GetPathName, InStrRev(swMaster.GetPathName, "\"))
    sBase = Mid(swMaster.GetPathName, Len(sDir) + 1)
    sBase = Left(sBase, InStrRev(sBase, ".") - 1)
    sSk = sDir & sBase & " - Esqueleto.SLDPRT"
    sAsm = sDir & sBase & " - Ensamble.SLDASM"
    If Dir(sSk) <> "" Or Dir(sAsm) <> "" Then
        MsgBox "Ya existe el esqueleto o el ensamble. Borralos o renombralos primero.": Exit Sub
    End If

    ' 1) Copia del maestro
    Dim lErr As Long, lWarn As Long
    If Not swMaster.Extension.SaveAs3(sSk, swSaveAsCurrentVersion, swSaveAsOptions_Copy + swSaveAsOptions_Silent, _
                                      Nothing, Nothing, lErr, lWarn) Then
        MsgBox "No se pudo guardar la copia (error " & lErr & ").": Exit Sub
    End If

    ' 2) Abrir la copia
    Dim swSk As SldWorks.ModelDoc2
    Set swSk = swApp.OpenDoc6(sSk, swDocPART, swOpenDocOptions_Silent, "", lErr, lWarn)
    If swSk Is Nothing Then MsgBox "No se pudo abrir la copia.": Exit Sub

    If swSk.FeatureByName(PRIMER_FEATURE) Is Nothing Then
        MsgBox "No encontré el feature """ & PRIMER_FEATURE & """. Revisá el nombre en la configuración.": Exit Sub
    End If
    swSk.FeatureManager.EditRollback swMoveRollbackBarToBeforeFeature, PRIMER_FEATURE

    ' 3) Seleccionar el Structure System, todo lo que sigue y los extra
    Dim swFeat As SldWorks.Feature, borrar As Boolean, n As Long, e As Variant
    swSk.ClearSelection2 True
    Set swFeat = swSk.FirstFeature
    Do While Not swFeat Is Nothing
        If swFeat.Name = PRIMER_FEATURE Then borrar = True
        If borrar Then
            If swFeat.Select2(True, 0) Then n = n + 1
        Else
            For Each e In Split(BORRAR_EXTRA, "|")
                If swFeat.Name = CStr(e) Then
                    If swFeat.Select2(True, 0) Then n = n + 1
                End If
            Next e
        End If
        Set swFeat = swFeat.GetNextFeature
    Loop

    If Not swSk.Extension.DeleteSelection2(swDelete_Absorbed + swDelete_Children) Then
        MsgBox "No se pudieron borrar los features seleccionados (" & n & "). Revisá la copia a mano.": Exit Sub
    End If
    swSk.FeatureManager.EditRollback swMoveRollbackBarToEnd, ""
    swSk.ForceRebuild3 False
    swSk.Save3 swSaveAsOptions_Silent, lErr, lWarn

    ' 4) Ensamble nuevo con el esqueleto fijo en el origen
    Dim sTpl As String, swAsmDoc As SldWorks.ModelDoc2, swAssy As SldWorks.AssemblyDoc
    sTpl = swApp.GetUserPreferenceStringValue(swDefaultTemplateAssembly)
    Set swAsmDoc = swApp.NewDocument(sTpl, 0, 0, 0)
    If swAsmDoc Is Nothing Then MsgBox "No se pudo crear el ensamble (revisá la plantilla por defecto).": Exit Sub
    Set swAssy = swAsmDoc

    Dim swComp As SldWorks.Component2
    Set swComp = swAssy.AddComponent5(sSk, swAddComponentConfigOptions_CurrentSelectedConfig, "", False, "", 0, 0, 0)
    If swComp Is Nothing Then MsgBox "No se pudo insertar el esqueleto.": Exit Sub
    swAsmDoc.ClearSelection2 True
    swComp.Select4 False, Nothing, False
    swAssy.FixComponent
    swAsmDoc.ClearSelection2 True

    swAsmDoc.Extension.SaveAs3 sAsm, swSaveAsCurrentVersion, swSaveAsOptions_Silent, Nothing, Nothing, lErr, lWarn
    MsgBox "Listo:" & vbCrLf & sSk & vbCrLf & sAsm
End Sub
```

## 08_RebuildForzado.bas

```vba
' ============================================================================
' 08 - REBUILD FORZADO DE LOS DOCUMENTOS ABIERTOS
' ----------------------------------------------------------------------------
' Trabaja SOLO con los documentos que ya están abiertos en SolidWorks
' (parts y ensambles). No abre ni carga otros archivos y no cierra nada.
' Para cada documento: rebuild forzado en todas sus configuraciones,
' guarda y anota si quedó con errores o sigue marcado como modificado.
' Si SOLO_ACTIVO = True, procesa únicamente el documento activo.
' Log: log_rebuild.txt junto al documento activo.
' Uso: abrir lo que se quiera reconstruir y correr.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const SOLO_ACTIVO As Boolean = False      ' True = solo el documento activo
Const GUARDAR As Boolean = True           ' guardar después del rebuild
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim sLogFile As String, nOk As Long, nProb As Long

Sub main()
    Set swApp = Application.SldWorks
    Dim swAct As SldWorks.ModelDoc2
    Set swAct = swApp.ActiveDoc
    If swAct Is Nothing Then MsgBox "No hay documentos abiertos.": Exit Sub

    If swAct.GetPathName <> "" Then
        sLogFile = Left(swAct.GetPathName, InStrRev(swAct.GetPathName, "\")) & "log_rebuild.txt"
    Else
        sLogFile = Environ("TEMP") & "\log_rebuild.txt"
    End If
    Dim f As Integer: f = FreeFile
    Open sLogFile For Output As #f
    Print #f, "Rebuild forzado (documentos abiertos) - " & Now
    Close #f

    ' Lista de documentos abiertos (primero las piezas, después los ensambles)
    Dim colP As New Collection, colA As New Collection, md As SldWorks.ModelDoc2, i As Long
    If SOLO_ACTIVO Then
        colP.Add swAct
    Else
        Set md = swApp.GetFirstDocument
        Do While Not md Is Nothing
            If md.GetType = swDocPART Then
                colP.Add md
            ElseIf md.GetType = swDocASSEMBLY Then
                colA.Add md
            End If
            Set md = md.GetNext
        Loop
    End If

    For i = 1 To colP.Count
        Procesar colP(i)
    Next i
    For i = 1 To colA.Count
        Procesar colA(i)
    Next i

    Dim lE As Long
    swApp.ActivateDoc3 swAct.GetTitle, False, swDontRebuildActiveDoc, lE
    Anotar "Total OK: " & nOk & "   Con problemas: " & nProb
    MsgBox "Terminado." & vbCrLf & "OK: " & nOk & "   Con problemas: " & nProb & vbCrLf & vbCrLf & "Detalle: " & sLogFile
End Sub

Sub Procesar(ByVal md As SldWorks.ModelDoc2)
    Dim vCfg As Variant, j As Long, sAct As String, problemas As String, lE As Long, lW As Long
    If md.GetPathName = "" Then Exit Sub        ' documento sin guardar: se saltea

    sAct = md.ConfigurationManager.ActiveConfiguration.Name
    vCfg = md.GetConfigurationNames
    For j = 0 To UBound(vCfg)
        If UBound(vCfg) > 0 Then md.ShowConfiguration2 CStr(vCfg(j))
        md.ForceRebuild3 False
        problemas = problemas & ErroresDe(md, CStr(vCfg(j)))
    Next j
    If UBound(vCfg) > 0 Then
        md.ShowConfiguration2 sAct
        md.ForceRebuild3 False
    End If

    If GUARDAR Then
        md.Save3 swSaveAsOptions_Silent, lE, lW
        If md.GetSaveFlag Then problemas = problemas & "   - sigue marcado como modificado después de guardar" & vbCrLf
    End If

    If problemas = "" Then
        nOk = nOk + 1
        Anotar "[OK] " & md.GetTitle
    Else
        nProb = nProb + 1
        Anotar "[REVISAR] " & md.GetTitle & vbCrLf & problemas
    End If
End Sub

' Features con error en la configuración activa
Function ErroresDe(ByVal md As SldWorks.ModelDoc2, ByVal cfg As String) As String
    Dim f As SldWorks.Feature, esAviso As Boolean, cod As Long, s As String
    Set f = md.FirstFeature
    Do While Not f Is Nothing
        cod = f.GetErrorCode2(esAviso)
        If cod <> 0 And Not esAviso Then s = s & "   - [" & cfg & "] error en " & f.Name & " (" & f.GetTypeName2 & ")" & vbCrLf
        Set f = f.GetNextFeature
    Loop
    ErroresDe = s
End Function

Sub Anotar(ByVal s As String)
    Dim f As Integer: f = FreeFile
    Open sLogFile For Append As #f
    Print #f, s
    Close #f
End Sub
```

## 09_IndentGussets.bas

```vba
' ============================================================================
' 09 - INDENT AUTOMÁTICO DE MIEMBROS CONTRA GUSSETS / BRIDAS
' ----------------------------------------------------------------------------
' Hace un Indent (con corte) en cada miembro del Structure System que choca
' con un gusset o elemento de conexión, con una holgura CLEARANCE alrededor.
'   - Miembros (perfiles): cuerpos de carpetas de cut list con LENGTH (así
'     funciona aunque los cuerpos se hayan renombrado con la 06); si un cuerpo
'     no está en ninguna carpeta, se usa MEMBER_PATTERNS sobre su nombre.
'   - Herramientas (gussets): el resto de los cuerpos, o SOLO los cuerpos
'     preseleccionados en el árbol si hay selección al correr la macro.
'   - Choque: volumen común > 1 mm3 (con prefiltro por caja envolvente).
'   - Un Indent por miembro, con todos los gussets que lo cortan.
'   - Pide confirmación antes de crear nada.
'   - Log: IndentGussets_log.txt junto al part.
' Selección según la grabación de SW 2025: miembro como SOLIDBODY mark 1,
' gusset como CARAS mark 4.
' Nota: Indent copia la forma exacta del gusset; si el gusset no es
' perpendicular a la cara del tubo, la ranura queda en bisel (revisar para
' corte láser).
' Uso: guardar una copia, abrir el part y correr.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const CLEARANCE As Double = 0.001          ' m  (1 mm de holgura)
Const THICK As Double = 0.01               ' m  (valor de la grabación; con corte no influye)
Const MIN_VOL As Double = 0.000000001      ' m3 (1 mm3) volumen común mínimo para considerar choque
' Cuerpos que son MIEMBROS (patrones Like, separados por |). Ver nombres en Solid Bodies / Cut list.
Const MEMBER_PATTERNS As String = "Corner Management*|Intersect*|Structure System*|Member*|Trim*"
Const RENAME_FEATURES As Boolean = True    ' nombra cada operación "Indent - <miembro>"
Const ACELERAR As Boolean = False         ' True = apaga árbol y gráficos mientras crea (más rápido)
Const SOLO_PRUEBA_N As Long = 0            ' >0 = crear solo los primeros N Indent (para probar rápido)
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swModel As SldWorks.ModelDoc2
Dim swPart As SldWorks.PartDoc
Dim logTxt As String
Dim gDiag As String                         ' diagnóstico de la última selección
Dim dicMiembro As Object                    ' nombre de cuerpo -> True (perfil) / False (chapa)

Sub main()
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "No hay documento abierto.": Exit Sub
    If swModel.GetType <> swDocPART Then MsgBox "El documento activo debe ser un part.": Exit Sub
    Set swPart = swModel
    logTxt = "IndentGussets - " & Now & vbCrLf

    ' ---------- 1. Clasificar cuerpos ----------
    Dim vBodies As Variant, i As Long
    vBodies = swPart.GetBodies2(swSolidBody, True)
    If IsEmpty(vBodies) Then MsgBox "No hay cuerpos sólidos.": Exit Sub

    Dim toolNames As Collection, memNames As Collection
    Set toolNames = New Collection: Set memNames = New Collection

    Dim selTools As Collection: Set selTools = SelectedBodyNames()
    ClasificarPorCutList
    Dim b As SldWorks.Body2
    For i = 0 To UBound(vBodies)
        Set b = vBodies(i)
        If selTools.Count > 0 Then
            If InColl(selTools, b.Name) Then
                toolNames.Add b.Name
            ElseIf IsMember(b.Name) Then
                memNames.Add b.Name
            End If
        Else
            If IsMember(b.Name) Then
                memNames.Add b.Name
            Else
                toolNames.Add b.Name
            End If
        End If
    Next i
    Lg "Herramientas (gussets): " & toolNames.Count & "   Miembros: " & memNames.Count

    ' ---------- 2. Detectar choques ----------
    Dim pairs As Collection: Set pairs = New Collection      ' cada item: Array(miembro, Collection de gussets)
    Dim mName As Variant, tName As Variant, hits As Collection, nPairs As Long
    For Each mName In memNames
        Set hits = New Collection
        For Each tName In toolNames
            If Collide(GetBody(CStr(mName)), GetBody(CStr(tName))) Then hits.Add tName
        Next tName
        If hits.Count > 0 Then
            pairs.Add Array(mName, hits)
            nPairs = nPairs + hits.Count
            Lg "  " & mName & "  <-  " & JoinColl(hits)
        End If
    Next mName
    Lg "Miembros a indentar: " & pairs.Count & "   Pares: " & nPairs

    If pairs.Count = 0 Then
        SaveLog
        MsgBox "No se encontraron choques. Revisar MEMBER_PATTERNS."
        Exit Sub
    End If
    If MsgBox("Se encontraron " & pairs.Count & " miembros que chocan con " & nPairs & _
              " gussets." & vbCrLf & "¿Crear los Indent con " & CLEARANCE * 1000 & " mm de holgura?", _
              vbYesNo + vbQuestion, "IndentGussets") <> vbYes Then
        SaveLog
        Exit Sub
    End If

    ' ---------- 3. Crear un Indent por miembro ----------
    Dim fm As SldWorks.FeatureManager: Set fm = swModel.FeatureManager
    Dim mv As SldWorks.ModelView: Set mv = swModel.ActiveView
    If ACELERAR Then fm.EnableFeatureTree = False
    If ACELERAR And Not mv Is Nothing Then mv.EnableGraphicsUpdate = False

    Dim p As Variant, ok As Long, fail As Long, f As SldWorks.Feature, cHits As Collection
    For Each p In pairs
        If SOLO_PRUEBA_N > 0 And ok + fail >= SOLO_PRUEBA_N Then Exit For
        Set cHits = p(1)
        Set f = MakeIndent(CStr(p(0)), cHits)
        If f Is Nothing Then
            fail = fail + 1
            Lg "  FALLÓ: " & p(0)
        Else
            ok = ok + 1
            If RENAME_FEATURES Then
                On Error Resume Next
                f.Name = "Indent - " & Left(p(0), 40)
                On Error GoTo 0
            End If
        End If
    Next p

    fm.EnableFeatureTree = True
    If Not mv Is Nothing Then mv.EnableGraphicsUpdate = True
    swModel.ClearSelection2 True
    swModel.ForceRebuild3 False
    Lg "Indent creados: " & ok & "   Fallidos: " & fail
    SaveLog
    MsgBox "Listo. Indent creados: " & ok & "   Fallidos: " & fail & vbCrLf & "Ver IndentGussets_log.txt", vbInformation
End Sub

' Crea el Indent de un miembro con sus gussets (prueba 3 formas de selección)
Function MakeIndent(ByVal memName As String, ByVal tools As Collection) As SldWorks.Feature
    Dim attempt As Integer, f As SldWorks.Feature
    For attempt = 1 To 3
        If SelectForIndent(memName, tools, attempt) Then
            Set f = swModel.FeatureManager.InsertIndent(THICK, CLEARANCE, False, True, True, False)
            If Not f Is Nothing Then
                Lg "  OK (" & attempt & "): " & memName & "   [" & gDiag & "]"
                Set MakeIndent = f
                Exit Function
            End If
            Lg "  " & memName & ", intento " & attempt & ": selección OK [" & gDiag & "] pero InsertIndent devolvió Nothing"
        Else
            Lg "  " & memName & ", intento " & attempt & ": falló la selección [" & gDiag & "]"
        End If
    Next attempt
    swModel.ClearSelection2 True
End Function

' Selección según la grabación de SW 2025 (Indent con corte):
'   cuerpo destino (miembro) -> SOLIDBODY con mark 1
'   región del cuerpo herramienta (gusset) -> CARAS del gusset con mark 4
' El miembro se selecciona primero con Body2.Select2 y, si falla, por nombre con
' SelectByID2(...,"SOLIDBODY",...) que es como lo graba SolidWorks.
' attempt 1: todas las caras de cada gusset / 2: una sola cara / 3: el cuerpo del gusset
Function SelectForIndent(ByVal memName As String, ByVal tools As Collection, ByVal attempt As Integer) As Boolean
    Dim sm As SldWorks.SelectionMgr: Set sm = swModel.SelectionManager
    Dim sd As SldWorks.SelectData: Set sd = sm.CreateSelectData
    Dim mb As SldWorks.Body2, tb As SldWorks.Body2, t As Variant
    Dim fc As SldWorks.Face2, ent As SldWorks.Entity, nT As Long, nCaras As Long, sMem As String
    swModel.ClearSelection2 True
    gDiag = ""
    Set mb = GetBody(memName)
    If mb Is Nothing Then gDiag = "no se encontró el cuerpo """ & memName & """": Exit Function
    sd.Mark = 1
    If mb.Select2(False, sd) Then
        sMem = "miembro por Select2"
    ElseIf swModel.Extension.SelectByID2(memName, "SOLIDBODY", 0, 0, 0, False, 1, Nothing, swSelectOptionDefault) Then
        sMem = "miembro por nombre (SelectByID2)"
    Else
        gDiag = "el miembro no se pudo seleccionar ni con Select2 ni por nombre"
        Exit Function
    End If
    sd.Mark = 4
    For Each t In tools
        Set tb = GetBody(CStr(t))
        If Not tb Is Nothing Then
            Select Case attempt
                Case 1
                    Set fc = tb.GetFirstFace
                    Do While Not fc Is Nothing
                        nCaras = nCaras + 1
                        Set ent = fc
                        If ent.Select4(True, sd) Then nT = nT + 1
                        Set fc = fc.GetNextFace
                    Loop
                Case 2
                    Set fc = tb.GetFirstFace
                    If Not fc Is Nothing Then
                        nCaras = nCaras + 1
                        Set ent = fc
                        If ent.Select4(True, sd) Then nT = nT + 1
                    End If
                Case 3
                    nCaras = nCaras + 1
                    If tb.Select2(True, sd) Then nT = nT + 1
            End Select
        End If
    Next t
    gDiag = sMem & "; herramienta: " & nT & " de " & nCaras & " seleccionadas; total en selección: " & sm.GetSelectedObjectCount2(-1)
    SelectForIndent = (sm.GetSelectedObjectCount2(-1) >= 2)
End Function

' Choque = volumen común > MIN_VOL (con prefiltro de cajas)
Function Collide(ByVal a As SldWorks.Body2, ByVal b As SldWorks.Body2) As Boolean
    If a Is Nothing Or b Is Nothing Then Exit Function
    Dim ba As Variant, bb As Variant, k As Integer
    ba = a.GetBodyBox: bb = b.GetBodyBox
    For k = 0 To 2
        If ba(k) > bb(k + 3) + CLEARANCE Or bb(k) > ba(k + 3) + CLEARANCE Then Exit Function
    Next k
    Dim ca As SldWorks.Body2, cb As SldWorks.Body2, res As Variant, errCode As Long, r As Variant
    Set ca = a.Copy: Set cb = b.Copy
    res = ca.Operations2(swBodyOperationType_e.SWBODYINTERSECT, cb, errCode)
    If IsEmpty(res) Then Exit Function
    Dim v As Double, mp As Variant
    For Each r In res
        mp = r.GetMassProperties(1#)
        If Not IsEmpty(mp) Then v = v + mp(3)
    Next r
    Collide = (v > MIN_VOL)
End Function

Function GetBody(ByVal nm As String) As SldWorks.Body2
    Dim vB As Variant, i As Long
    vB = swPart.GetBodies2(swSolidBody, False)
    If IsEmpty(vB) Then Exit Function
    For i = 0 To UBound(vB)
        If vB(i).Name = nm Then Set GetBody = vB(i): Exit Function
    Next i
End Function

Function SelectedBodyNames() As Collection
    Dim c As New Collection, sm As SldWorks.SelectionMgr, i As Long, o As Object
    Set sm = swModel.SelectionManager
    For i = 1 To sm.GetSelectedObjectCount2(-1)
        If sm.GetSelectedObjectType3(i, -1) = swSelSOLIDBODIES Then
            Set o = sm.GetSelectedObject6(i, -1)
            c.Add o.Name
        End If
    Next i
    Set SelectedBodyNames = c
End Function

Function IsMember(ByVal nm As String) As Boolean
    If Not dicMiembro Is Nothing Then
        If dicMiembro.Exists(nm) Then IsMember = dicMiembro(nm): Exit Function
    End If
    Dim pats As Variant, k As Integer
    pats = Split(MEMBER_PATTERNS, "|")
    For k = 0 To UBound(pats)
        If nm Like pats(k) Then IsMember = True: Exit Function
    Next k
End Function

Function InColl(ByVal c As Collection, ByVal s As String) As Boolean
    Dim x As Variant
    For Each x In c
        If x = s Then InColl = True: Exit Function
    Next x
End Function

Function JoinColl(ByVal c As Collection) As String
    Dim x As Variant, s As String
    For Each x In c
        s = s & x & "; "
    Next x
    JoinColl = s
End Function

Sub Lg(ByVal s As String)
    logTxt = logTxt & s & vbCrLf
    Debug.Print s
End Sub

Sub SaveLog()
    Dim pth As String, ff As Integer
    pth = swModel.GetPathName
    If pth = "" Then Exit Sub
    pth = Left(pth, InStrRev(pth, "\")) & "IndentGussets_log.txt"
    ff = FreeFile
    Open pth For Output As #ff
    Print #ff, logTxt
    Close #ff
End Sub

' Perfil = cuerpo dentro de una carpeta de cut list con LENGTH > 0
Sub ClasificarPorCutList()
    Set dicMiembro = CreateObject("Scripting.Dictionary")
    Dim f As SldWorks.Feature, bf As SldWorks.BodyFolder, vB As Variant, i As Long
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, esPerfil As Boolean
    Dim nP As Long, nC As Long
    Set f = swModel.FirstFeature
    Do While Not f Is Nothing
        If f.GetTypeName2 = "SolidBodyFolder" Then
            Set bf = f.GetSpecificFeature2
            bf.UpdateCutList
        End If
        Set f = f.GetNextFeature
    Loop
    Set f = swModel.FirstFeature
    Do While Not f Is Nothing
        ClasificarNivel f.GetFirstSubFeature, nP, nC
        Set f = f.GetNextFeature
    Loop
    Lg "Clasificación por cut list: " & nP & " cuerpos de perfiles, " & nC & " de chapas/bridas"
End Sub

Sub ClasificarNivel(ByVal f As SldWorks.Feature, nP As Long, nC As Long)
    Dim bf As SldWorks.BodyFolder, vB As Variant, i As Long, b As SldWorks.Body2
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, esPerfil As Boolean
    Do While Not f Is Nothing
        If f.GetTypeName2 = "CutListFolder" Then
            Set cp = f.CustomPropertyManager
            v = "": r = ""
            cp.Get4 "LENGTH", False, v, r
            esPerfil = (Val(Replace(r, ",", ".")) > 0)
            Set bf = f.GetSpecificFeature2
            vB = bf.GetBodies
            If Not IsEmpty(vB) Then
                For i = 0 To UBound(vB)
                    Set b = vB(i)
                    If Not dicMiembro.Exists(b.Name) Then
                        dicMiembro.Add b.Name, esPerfil
                        If esPerfil Then nP = nP + 1 Else nC = nC + 1
                    End If
                Next i
            End If
        End If
        ClasificarNivel f.GetFirstSubFeature, nP, nC
        Set f = f.GetNextSubFeature
    Loop
End Sub
```

## 10_GrabarCodigo.bas

```vba
' ============================================================================
' 10 - GRABAR CÓDIGO EN LA PIEZA ABIERTA (PRUEBA)
' ----------------------------------------------------------------------------
' Graba el código de la pieza sobre su cara lateral plana más grande:
'   - Código: propiedad "Código" (configuración activa o archivo); si no
'     existe, lo que va después de " - " en el nombre del archivo.
'   - Croquis TOTALMENTE DEFINIDO en la cara: eje entre los puntos medios de
'     las aristas de los extremos, línea guía paralela de LARGO_GUIA_MM y línea
'     perpendicular que une sus puntos medios (cota = distancia eje-guía). El texto va sobre la guía, centrado, vinculado a
'     $PRP:"Código" (se actualiza si cambia la propiedad).
'   - Fuente FUENTE, negrita, ALTURA_PT puntos (se achica si no entra).
'   - Si SolidWorks no pega el texto a la línea (queda en el origen), modo de
'     respaldo: lo gira con el ángulo de la cara y lo ubica sobre la guía.
'   - Extrude Cut de PROFUNDIDAD_MM y control: mide dónde quedó el grabado.
' NO guarda el archivo: revisar y guardar a mano (o cerrar sin guardar).
' Uso: abrir el part (un perfil o una chapa) y correr.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const PROP_CODIGO As String = "Código"
Const FUENTE As String = "Mark Pro"
Const NEGRITA As Boolean = True
Const ALTURA_PT As Double = 100           ' tamaño de letra en puntos (100 pt = 27,87 mm en SolidWorks)
Const MM_POR_PT As Double = 0.2787        ' relación que muestra SolidWorks en el diálogo de fuente
Const ALTO_MAYUS_REL As Double = 1#       ' alto real de las mayúsculas / altura de fuente (medido: 100 pt Mark Pro negrita ~ 28 mm)
Const PROFUNDIDAD_MM As Double = 0.5
Const MAX_ALTURA_REL As Double = 0.6      ' alto de mayúsculas máximo = 60 % del ancho de la cara
Const LARGO_GUIA_MM As Double = 650       ' largo de la línea sobre la que va el texto (se acorta si la cara es corta)
Const DIST_GUIA_MM As Double = 0          ' cota eje -> línea guía (la de 15 en tu croquis); 0 = automática, centra el texto midiendo
Const REDONDEO_MM As Double = 0.5         ' la cota automática se redondea a este paso
Const VINCULAR_PROPIEDAD As Boolean = True ' texto = $PRP:"Código" (se actualiza solo); False = texto fijo
' Los dos botones de "dar vuelta" del Sketch Text (0 = sin tocar, 1 = activado).
' Si el texto sale cabeza abajo sobre la línea, poner los DOS en 1 (lo mismo que hacés a mano).
Const VOLTEAR_VERTICAL As Long = 0
Const ESPEJAR_HORIZONTAL As Long = 0
Const JUSTIFICACION As Long = 1         ' valor que graba SolidWorks con alineación centrada
Const ANCHO_LETRA_REL As Double = 0.68    ' ancho medio de una mayúscula / altura de fuente (solo para el modo de respaldo)
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swModel As SldWorks.ModelDoc2
Dim codigoDePropiedad As Boolean      ' True si el código salió de la propiedad (se puede vincular)
Dim gMU As SldWorks.MathUtility, gXfInv As SldWorks.MathTransform   ' croquis -> modelo

Sub main()
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "Abrí la pieza primero.": Exit Sub
    If swModel.GetType <> swDocPART Then MsgBox "El documento activo no es una pieza.": Exit Sub

    ' ---- 1. Código
    Dim sCod As String
    sCod = LeerCodigo()
    If sCod = "" Then MsgBox "No encontré el código de la pieza.": Exit Sub
    If Not swModel.FeatureByName("Grabado " & sCod) Is Nothing Then
        MsgBox "La pieza ya tiene el feature ""Grabado " & sCod & """. Borralo si querés volver a grabar.": Exit Sub
    End If

    ' ---- 2. Cara lateral plana más grande
    Dim swPart As SldWorks.PartDoc, vB As Variant, swBody As SldWorks.Body2
    Set swPart = swModel
    vB = swPart.GetBodies2(swSolidBody, True)
    If IsEmpty(vB) Then MsgBox "La pieza no tiene cuerpos sólidos.": Exit Sub
    Set swBody = vB(0)

    Dim vF As Variant, i As Long, f As SldWorks.Face2, fMax As SldWorks.Face2, s As SldWorks.Surface, aMax As Double
    ' Solo caras EXTERIORES: la normal hacia afuera del material tiene que alejarse del centro
    ' de gravedad (en un tubo, la cara interna mira hacia el eje y queda descartada).
    Dim mpB As Variant, vNf As Variant, ppF As Variant, offF As Double
    mpB = swBody.GetMassProperties(1)
    vF = swBody.GetFaces
    For i = 0 To UBound(vF)
        Set f = vF(i): Set s = f.GetSurface
        If s.IsPlane Then
            vNf = f.Normal: ppF = s.PlaneParams
            offF = (ppF(3) - mpB(0)) * vNf(0) + (ppF(4) - mpB(1)) * vNf(1) + (ppF(5) - mpB(2)) * vNf(2)
            If offF > 0.001 And f.GetArea > aMax Then aMax = f.GetArea: Set fMax = f
        End If
    Next i
    If fMax Is Nothing Then MsgBox "No encontré una cara plana exterior.": Exit Sub

    ' ---- 3. Ejes de la cara: n (normal), u (lado largo), v = n x u; centro y medidas
    Dim pp As Variant, n(2) As Double, p0(2) As Double
    Set s = fMax.GetSurface: pp = s.PlaneParams
    n(0) = pp(0): n(1) = pp(1): n(2) = pp(2): p0(0) = pp(3): p0(1) = pp(4): p0(2) = pp(5)

    Dim vE As Variant, e As SldWorks.Edge, sv As SldWorks.Vertex, ev As SldWorks.Vertex
    Dim a1 As Variant, a2 As Variant, L As Double, Lmax As Double, u(2) As Double, v(2) As Double
    vE = fMax.GetEdges
    For i = 0 To UBound(vE)
        Set e = vE(i)
        If e.GetCurve.IsLine Then
            Set sv = e.GetStartVertex: Set ev = e.GetEndVertex
            If Not sv Is Nothing And Not ev Is Nothing Then
                a1 = sv.GetPoint: a2 = ev.GetPoint
                L = Sqr((a2(0) - a1(0)) ^ 2 + (a2(1) - a1(1)) ^ 2 + (a2(2) - a1(2)) ^ 2)
                If L > Lmax Then
                    Lmax = L
                    u(0) = (a2(0) - a1(0)) / L: u(1) = (a2(1) - a1(1)) / L: u(2) = (a2(2) - a1(2)) / L
                End If
            End If
        End If
    Next i
    If Lmax = 0 Then MsgBox "No encontré una arista recta en la cara.": Exit Sub
    v(0) = n(1) * u(2) - n(2) * u(1): v(1) = n(2) * u(0) - n(0) * u(2): v(2) = n(0) * u(1) - n(1) * u(0)

    ' Extensión de la cara en u y v (con los vértices de sus aristas)
    Dim uMin As Double, uMax As Double, vMin As Double, vMax As Double, pu As Double, pv As Double, pt As Variant
    uMin = 1E+30: vMin = 1E+30: uMax = -1E+30: vMax = -1E+30
    For i = 0 To UBound(vE)
        Set e = vE(i)
        Set sv = e.GetStartVertex: Set ev = e.GetEndVertex
        If Not sv Is Nothing Then
            pt = sv.GetPoint: ExtU pt, u, v, uMin, uMax, vMin, vMax
        End If
        If Not ev Is Nothing Then
            pt = ev.GetPoint: ExtU pt, u, v, uMin, uMax, vMin, vMax
        End If
    Next i
    Dim largoCara As Double, anchoCara As Double, uc As Double, vc As Double, nd As Double
    largoCara = uMax - uMin: anchoCara = vMax - vMin
    uc = (uMin + uMax) / 2: vc = (vMin + vMax) / 2
    nd = p0(0) * n(0) + p0(1) * n(1) + p0(2) * n(2)
    Dim c(2) As Double
    For i = 0 To 2
        c(i) = uc * u(i) + vc * v(i) + nd * n(i)
    Next i

    ' Tamaño del texto (en puntos) y alto real de las mayúsculas (m)
    Dim pts As Double, capH As Double, sAviso As String
    pts = ALTURA_PT
    capH = pts * MM_POR_PT * ALTO_MAYUS_REL / 1000
    If capH > MAX_ALTURA_REL * anchoCara Then
        pts = Int(MAX_ALTURA_REL * anchoCara * 1000 / (MM_POR_PT * ALTO_MAYUS_REL))
        capH = pts * MM_POR_PT * ALTO_MAYUS_REL / 1000
        sAviso = vbCrLf & "Aviso: la letra se redujo a " & pts & " pt (cara de " & _
                 Format(anchoCara * 1000, "0.0") & " mm de ancho)."
    End If

    ' ---- 4. Croquis en la cara
    Dim metodo As String
    metodo = SeleccionarCara(fMax, c)
    If metodo = "" Then
        MsgBox "No se pudo seleccionar la cara por ninguno de los 3 métodos (directo, rayo, coordenadas)." & vbCrLf & _
               "Centro de la cara (mm): " & Format(c(0) * 1000, "0.0") & " ; " & Format(c(1) * 1000, "0.0") & " ; " & _
               Format(c(2) * 1000, "0.0")
        Exit Sub
    End If
    swModel.SketchManager.InsertSketch True
    Dim swSketch As SldWorks.Sketch
    Set swSketch = swModel.SketchManager.ActiveSketch
    If swSketch Is Nothing Then MsgBox "No se pudo abrir el croquis en la cara.": Exit Sub

    ' Centro y dirección en coordenadas del croquis
    Dim swMU As SldWorks.MathUtility, swXf As SldWorks.MathTransform
    Dim swMP As SldWorks.MathPoint, swMV As SldWorks.MathVector, dP(2) As Double, dV(2) As Double
    Dim vP As Variant, vV As Variant
    Set swMU = swApp.GetMathUtility
    Set swXf = swSketch.ModelToSketchTransform
    dP(0) = c(0): dP(1) = c(1): dP(2) = c(2)
    dV(0) = u(0): dV(1) = u(1): dV(2) = u(2)
    Set swMP = swMU.CreatePoint(dP): Set swMP = swMP.MultiplyTransform(swXf): vP = swMP.ArrayData
    Set swMV = swMU.CreateVector(dV): Set swMV = swMV.MultiplyTransform(swXf): vV = swMV.ArrayData

    ' Dirección de lectura: hacia +x del croquis (o +y si es vertical), para que no quede al revés
    Dim dx As Double, dy As Double, dn As Double
    dx = vV(0): dy = vV(1): dn = Sqr(dx * dx + dy * dy)
    If dn = 0 Then MsgBox "No se pudo orientar el texto.": Exit Sub
    dx = dx / dn: dy = dy / dn
    If dx < -0.000001 Or (Abs(dx) <= 0.000001 And dy < 0) Then dx = -dx: dy = -dy
    Dim px As Double, py As Double     ' perpendicular "hacia arriba" del texto
    px = -dy: py = dx

    ' ---- Geometría de construcción (como el croquis hecho a mano):
    '   1) eje a lo largo de toda la cara, por el centro
    '   2) línea guía paralela de LARGO_GUIA_MM, corrida hacia el "piso" para que el texto quede centrado
    '   3) línea que une los puntos medios de ambas
    Dim lc As Double, lg As Double, desc As Double
    lc = largoCara
    lg = LARGO_GUIA_MM / 1000
    If lg > 0.9 * lc Then lg = Int(0.9 * lc * 1000) / 1000
    If DIST_GUIA_MM > 0 Then
        desc = DIST_GUIA_MM / 1000                ' distancia eje -> guía fija
    Else
        desc = Redondear(capH / 2)                ' automático: mayúsculas centradas (se corrige midiendo)
    End If
    If desc < 0.001 Then desc = 0.001

    Dim cx As Double, cy As Double, gx As Double, gy As Double
    cx = vP(0): cy = vP(1)
    gx = cx - px * desc: gy = cy - py * desc    ' punto medio de la guía

    swModel.SketchManager.AddToDB = True
    Dim sEje As SldWorks.SketchSegment, sGuia As SldWorks.SketchSegment, sMed As SldWorks.SketchSegment
    Set sEje = swModel.SketchManager.CreateLine(cx - dx * lc / 2, cy - dy * lc / 2, 0, cx + dx * lc / 2, cy + dy * lc / 2, 0)
    Set sGuia = swModel.SketchManager.CreateLine(gx - dx * lg / 2, gy - dy * lg / 2, 0, gx + dx * lg / 2, gy + dy * lg / 2, 0)
    Set sMed = swModel.SketchManager.CreateLine(cx, cy, 0, gx, gy, 0)
    swModel.SketchManager.AddToDB = False
    If sGuia Is Nothing Or sEje Is Nothing Or sMed Is Nothing Then
        swModel.SketchManager.InsertSketch True
        MsgBox "No se pudieron crear las líneas del croquis.": Exit Sub
    End If
    sEje.ConstructionGeometry = True
    sGuia.ConstructionGeometry = True
    sMed.ConstructionGeometry = True

    ' Transformación croquis -> modelo (para ubicar cotas y elegir aristas)
    Set gMU = swMU
    Set gXfInv = swXf.Inverse

    ' ---- Relaciones y cotas: croquis totalmente definido
    '   eje: extremos en el punto medio de las aristas de los extremos de la cara
    '   línea de medios: arranca en el medio del eje, perpendicular al eje, cota = distancia eje-guía
    '   guía: paralela al eje, su punto medio en el extremo de la línea de medios, cota = largo
    Dim swDimDist As SldWorks.Dimension, swDimLg As SldWorks.Dimension, sRel As String
    sRel = Restringir(sEje, sGuia, sMed, vE, u, cx, cy, gx, gy, px, py, desc, lg, swDimDist, swDimLg)

    ' ---- Texto sobre la línea guía, centrado
    Dim sTexto As String
    If VINCULAR_PROPIEDAD And codigoDePropiedad Then
        sTexto = "$PRP:""" & PROP_CODIGO & """"
    Else
        sTexto = sCod
    End If

    ' Punto medio real de la guía (después de las relaciones), en croquis y en modelo
    Dim swSP1 As SldWorks.SketchPoint, swSP2 As SldWorks.SketchPoint, gM As Variant
    Set swSP1 = sGuia.GetStartPoint2: Set swSP2 = sGuia.GetEndPoint2
    gx = (swSP1.X + swSP2.X) / 2: gy = (swSP1.Y + swSP2.Y) / 2
    gM = SkAModelo(gx, gy)

    ' La línea sobre la que va el texto se selecciona con MARK 1 (así lo graba SolidWorks;
    ' con mark 0 el texto no se pega a la línea y cae en el origen).
    ' Antes se sale de cualquier comando activo (la cota inteligente queda activa después de
    ' acotar y con eso InsertSketchText devuelve Nothing). Se prueban 3 formas de seleccionar.
    Dim okSel As Boolean, selMetodo As String, swSD As SldWorks.SelectData, k As Integer, gQ As Variant
    Dim swTxt As SldWorks.SketchText
    gQ = SkAModelo(gx + dx * lg / 4, gy + dy * lg / 4)
    For k = 1 To 3
        swModel.SetPickMode
        swModel.ClearSelection2 True
        Select Case k
            Case 1
                Set swSD = swModel.SelectionManager.CreateSelectData
                swSD.Mark = 1
                okSel = sGuia.Select4(False, swSD)
                selMetodo = "directa"
            Case 2
                okSel = swModel.Extension.SelectByID2(sGuia.GetName, "SKETCHSEGMENT", gQ(0), gQ(1), gQ(2), False, 1, Nothing, swSelectOptionDefault)
                selMetodo = "nombre+punto"
            Case 3
                okSel = swModel.Extension.SelectByID2("", "SKETCHSEGMENT", gQ(0), gQ(1), gQ(2), False, 1, Nothing, swSelectOptionDefault)
                selMetodo = "punto"
        End Select
        If okSel Then
            Set swTxt = swModel.InsertSketchText(0, 0, 0, sTexto, JUSTIFICACION, VOLTEAR_VERTICAL, ESPEJAR_HORIZONTAL, 100, 100)
            If Not swTxt Is Nothing Then Exit For
        End If
    Next k
    If swTxt Is Nothing Then
        swModel.SketchManager.InsertSketch True
        MsgBox "No se pudo insertar el texto (se probaron 3 formas de seleccionar la guía)." & vbCrLf & _
               "El croquis quedó hecho: podés agregar el texto a mano sobre la guía.": Exit Sub
    End If

    ' ¿Quedó pegado a la línea? Se insertó con punto (0,0): si sigue en el origen, no se pegó.
    Dim oTxt As Object, vCoord As Variant, pegado As Boolean, sCoord As String
    Set oTxt = swTxt
    pegado = True: sCoord = "sin dato"
    On Error Resume Next
    vCoord = oTxt.GetCoordinates
    If Err.Number = 0 And IsArray(vCoord) Then
        sCoord = Format(vCoord(0) * 1000, "0.0") & " ; " & Format(vCoord(1) * 1000, "0.0") & " mm"
        If Sqr(vCoord(0) ^ 2 + vCoord(1) ^ 2) < 0.0001 And Sqr(gx ^ 2 + gy ^ 2) > 0.01 Then pegado = False
    End If
    Err.Clear
    On Error GoTo 0

    Dim swTF As SldWorks.TextFormat, ang As Double, H As Double, W As Double, ax As Double, ay As Double
    Set swTF = swTxt.GetTextFormat
    swTF.TypeFaceName = FUENTE
    swTF.Bold = NEGRITA
    swTF.CharHeightInPts = pts
    If Not pegado Then
        ' Respaldo: SolidWorks no lo pegó a la línea -> se gira y se ubica a mano sobre la guía
        ang = Atan2(dy, dx)
        swTF.Escapement = ang
    End If
    swTxt.SetTextFormat False, swTF

    Dim sModo As String
    If pegado Then
        sModo = "pegado a la línea guía (selección: " & selMetodo & ")"
    Else
        ' Punto de inserción = inicio de la línea base, corrido medio ancho estimado para que quede centrado
        H = pts * MM_POR_PT / 1000
        W = Len(sCod) * ANCHO_LETRA_REL * H
        ax = gx - dx * W / 2: ay = gy - dy * W / 2
        On Error Resume Next
        oTxt.SetCoordinates ax, ay, 0
        If Err.Number <> 0 Then
            Err.Clear
            oTxt.SetCoordinates ax, ay
        End If
        If Err.Number <> 0 Then sModo = " (SetCoordinates falló: " & Err.Description & ")"
        Err.Clear
        vCoord = oTxt.GetCoordinates
        If IsArray(vCoord) Then sCoord = sCoord & " -> " & Format(vCoord(0) * 1000, "0.0") & " ; " & Format(vCoord(1) * 1000, "0.0") & " mm"
        Err.Clear
        On Error GoTo 0
        sModo = "RESPALDO: no se pegó a la línea (selección: " & selMetodo & "); girado " & _
                Format(ang * 180 / 3.14159265358979, "0.0") & "° y ubicado a mano" & sModo
    End If

    ' Cerrar croquis
    swModel.SketchManager.InsertSketch True
    Dim swSkFeat As SldWorks.Feature
    Set swSkFeat = swSketch
    swSkFeat.Name = "Croquis Grabado " & sCod

    ' ---- 5. Corte (4 intentos: FeatureCut4 / FeatureCut3, en ambos sentidos)
    Dim swCut As SldWorks.Feature, intento As String
    Set swCut = Cortar(swSkFeat, intento)
    If swCut Is Nothing Then
        MsgBox "Se creó el croquis pero falló el corte en los 4 intentos." & vbCrLf & _
               "Texto: " & sModo & vbCrLf & "Coordenadas del texto: " & sCoord & vbCrLf & vbCrLf & _
               "Si el texto quedó fuera de la cara, el corte no puede hacerse: mandame captura del croquis." & vbCrLf & _
               "Si el texto está bien y a mano el corte funciona, grabalo con Tools > Macro > Record y pasame el código."
        Exit Sub
    End If
    swCut.Name = "Grabado " & sCod
    swModel.ClearSelection2 True
    swModel.ForceRebuild3 False

    ' ---- 6. Control: dónde quedó realmente el grabado (caja del corte en los ejes de la cara)
    '      y, con cota automática, corrección de la distancia eje-guía para que el texto quede centrado
    Dim cu As Double, cv As Double, du As Double, dvv As Double, sMed2 As String, medido As Boolean
    Dim pm(2) As Double, pn As Double, sSig As Double, eCorr As Double, descN As Double, sCorr As String
    medido = MedirCorte(swCut, u, v, cu, cv, du, dvv)
    If medido And DIST_GUIA_MM <= 0 And Not swDimDist Is Nothing Then
        ' dirección guía -> eje (hacia donde "mira" la parte de arriba de las letras)
        For i = 0 To 2
            pm(i) = c(i) - gM(i)
        Next i
        pn = Sqr(pm(0) ^ 2 + pm(1) ^ 2 + pm(2) ^ 2)
        If pn > 0 Then
            sSig = (pm(0) * v(0) + pm(1) * v(1) + pm(2) * v(2)) / pn       ' +1 o -1
            eCorr = (cv - vc) * sSig                                           ' centro del texto pasado del eje
            descN = Redondear(desc + eCorr)
            If Abs(descN - desc) > 0.0001 Then
                swDimDist.SetSystemValue3 descN, swSetValue_InAllConfigurations, Nothing
                swModel.EditRebuild3
                sCorr = vbCrLf & "Cota eje-guía corregida: " & Format(desc * 1000, "0.0") & " -> " & Format(descN * 1000, "0.0") & " mm"
                desc = descN
                medido = MedirCorte(swCut, u, v, cu, cv, du, dvv)
            End If
        End If
    End If
    If medido Then
        sMed2 = "Grabado medido: largo " & Format(du * 1000, "0.0") & " mm x alto " & Format(dvv * 1000, "0.0") & " mm" & vbCrLf & _
                "Corrimiento del centro: a lo largo " & Format((cu - (c(0) * u(0) + c(1) * u(1) + c(2) * u(2))) * 1000, "0.0") & _
                " mm, a lo ancho " & Format((cv - vc) * 1000, "0.0") & " mm" & sCorr
        If Len(sCod) > 1 And du < dvv Then sMed2 = sMed2 & vbCrLf & "OJO: el texto parece estar ATRAVESADO a la cara (no a lo largo)."
    Else
        sMed2 = "(no se pudo medir el grabado)"
    End If
    sMed2 = "Croquis: " & sRel & "   (eje-guía " & Format(desc * 1000, "0.0") & " mm, guía " & Format(lg * 1000, "0") & " mm)" & vbCrLf & sMed2

    MsgBox "Grabado """ & sCod & """ creado (cara: " & metodo & ", corte: " & intento & ")." & vbCrLf & _
           "Texto: " & sModo & vbCrLf & _
           "Letra: " & pts & " pt (mayúsculas ~ " & Format(capH * 1000, "0.0") & " mm)   Profundidad: " & _
           PROFUNDIDAD_MM & " mm" & sAviso & vbCrLf & vbCrLf & sMed2 & _
           vbCrLf & vbCrLf & "Revisá posición y orientación. La pieza NO se guardó."
End Sub

' Caja del grabado (todas las caras del corte, por teselado) proyectada sobre los ejes u, v de la cara
Function MedirCorte(ByVal fCut As SldWorks.Feature, u() As Double, v() As Double, _
                    cu As Double, cv As Double, du As Double, dv As Double) As Boolean
    Dim vF As Variant, i As Long, j As Long, fc As SldWorks.Face2, vT As Variant
    Dim pu As Double, pv As Double, uMn As Double, uMx As Double, vMn As Double, vMx As Double
    uMn = 1E+30: vMn = 1E+30: uMx = -1E+30: vMx = -1E+30
    vF = fCut.GetFaces
    If IsEmpty(vF) Then Exit Function
    For i = 0 To UBound(vF)
        Set fc = vF(i)
        vT = fc.GetTessTriangles(True)
        If Not IsEmpty(vT) Then
            For j = 0 To UBound(vT) - 2 Step 3
                pu = vT(j) * u(0) + vT(j + 1) * u(1) + vT(j + 2) * u(2)
                pv = vT(j) * v(0) + vT(j + 1) * v(1) + vT(j + 2) * v(2)
                If pu < uMn Then uMn = pu
                If pu > uMx Then uMx = pu
                If pv < vMn Then vMn = pv
                If pv > vMx Then vMx = pv
            Next j
        End If
    Next i
    If uMx < uMn Then Exit Function
    cu = (uMn + uMx) / 2: cv = (vMn + vMx) / 2
    du = uMx - uMn: dv = vMx - vMn
    MedirCorte = True
End Function

Function Atan2(ByVal y As Double, ByVal x As Double) As Double
    Const PI As Double = 3.14159265358979
    If x > 0 Then
        Atan2 = Atn(y / x)
    ElseIf x < 0 Then
        If y >= 0 Then Atan2 = Atn(y / x) + PI Else Atan2 = Atn(y / x) - PI
    Else
        If y > 0 Then
            Atan2 = PI / 2
        ElseIf y < 0 Then
            Atan2 = -PI / 2
        End If
    End If
End Function

' Selecciona la cara: 1) directa, 2) por rayo desde afuera, 3) por coordenadas.
' Devuelve el método que funcionó, o "" si ninguno.
Function SeleccionarCara(ByVal fc As SldWorks.Face2, c() As Double) As String
    Dim swEnt As SldWorks.Entity, ext As SldWorks.ModelDocExtension
    Dim vN As Variant, no(2) As Double, d As Double
    Set ext = swModel.Extension

    ' Normal hacia afuera del material
    vN = fc.Normal
    no(0) = vN(0): no(1) = vN(1): no(2) = vN(2)
    d = 0.01                                   ' 10 mm afuera de la cara

    ' 1) Directa
    swModel.ClearSelection2 True
    Set swEnt = fc
    If swEnt.Select4(False, Nothing) Then
        If EsCara() Then SeleccionarCara = "directa": Exit Function
    End If

    ' 2) Rayo desde afuera hacia la cara
    swModel.ClearSelection2 True
    If ext.SelectByRay(c(0) + no(0) * d, c(1) + no(1) * d, c(2) + no(2) * d, _
                       -no(0), -no(1), -no(2), 0.001, swSelFACES, False, 0, swSelectOptionDefault) Then
        If EsCara() Then SeleccionarCara = "rayo": Exit Function
    End If

    ' 3) Por coordenadas del centro de la cara
    swModel.ClearSelection2 True
    If ext.SelectByID2("", "FACE", c(0), c(1), c(2), False, 0, Nothing, swSelectOptionDefault) Then
        If EsCara() Then SeleccionarCara = "coordenadas": Exit Function
    End If

    swModel.ClearSelection2 True
End Function

Function EsCara() As Boolean
    Dim sm As SldWorks.SelectionMgr
    Set sm = swModel.SelectionManager
    If sm.GetSelectedObjectCount2(-1) < 1 Then Exit Function
    EsCara = (sm.GetSelectedObjectType3(1, -1) = swSelFACES)
End Function

' Extruded cut del croquis: prueba FeatureCut4 y FeatureCut3, en ambos sentidos.
' Sin Feature Scope (corta el único cuerpo de la pieza).
Function Cortar(ByVal sk As SldWorks.Feature, ByRef intento As String) As SldWorks.Feature
    Dim fm As SldWorks.FeatureManager, f As SldWorks.Feature, k As Integer, inv As Boolean
    Set fm = swModel.FeatureManager
    For k = 1 To 4
        inv = (k = 2 Or k = 4)
        swModel.ClearSelection2 True
        sk.Select2 False, 0
        Set f = Nothing
        On Error Resume Next
        If k <= 2 Then
            Set f = fm.FeatureCut4(True, False, inv, swEndCondBlind, swEndCondBlind, PROFUNDIDAD_MM / 1000, 0, _
                False, False, False, False, 0, 0, False, False, False, False, _
                False, False, False, False, False, False, _
                swStartSketchPlane, 0, False, False)
        Else
            Set f = fm.FeatureCut3(True, False, inv, swEndCondBlind, swEndCondBlind, PROFUNDIDAD_MM / 1000, 0, _
                False, False, False, False, 0, 0, False, False, False, False, _
                False, False, False, False, False, False, _
                swStartSketchPlane, 0, False)
        End If
        On Error GoTo 0
        If Not f Is Nothing Then
            intento = IIf(k <= 2, "FeatureCut4", "FeatureCut3") & IIf(inv, " invertido", "")
            Set Cortar = f
            Exit Function
        End If
    Next k
End Function

Sub ExtU(ByVal pt As Variant, u() As Double, v() As Double, uMin As Double, uMax As Double, vMin As Double, vMax As Double)
    Dim pu As Double, pv As Double
    pu = pt(0) * u(0) + pt(1) * u(1) + pt(2) * u(2)
    pv = pt(0) * v(0) + pt(1) * v(1) + pt(2) * v(2)
    If pu < uMin Then uMin = pu
    If pu > uMax Then uMax = pu
    If pv < vMin Then vMin = pv
    If pv > vMax Then vMax = pv
End Sub

' Código: propiedad de la configuración activa, del archivo o del nombre del archivo
Function LeerCodigo() As String
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, nom As String, p As Long
    Set cp = swModel.Extension.CustomPropertyManager(swModel.ConfigurationManager.ActiveConfiguration.Name)
    cp.Get4 PROP_CODIGO, False, v, r
    If Trim(r) = "" Then
        Set cp = swModel.Extension.CustomPropertyManager("")
        cp.Get4 PROP_CODIGO, False, v, r
    End If
    If Trim(r) <> "" Then codigoDePropiedad = True: LeerCodigo = Trim(r): Exit Function
    nom = swModel.GetTitle
    p = InStrRev(nom, ".")
    If p > 0 Then nom = Left(nom, p - 1)
    p = InStr(nom, " - ")
    If p > 0 Then LeerCodigo = Trim(Mid(nom, p + 3))
End Function

' ============================================================================
' Relaciones y cotas del croquis. Devuelve el estado del croquis.
Function Restringir(ByVal sEje As SldWorks.SketchSegment, ByVal sGuia As SldWorks.SketchSegment, _
                    ByVal sMed As SldWorks.SketchSegment, ByVal vE As Variant, u() As Double, _
                    ByVal cx As Double, ByVal cy As Double, ByVal gx As Double, ByVal gy As Double, _
                    ByVal px As Double, ByVal py As Double, ByVal desc As Double, ByVal lg As Double, _
                    dDist As SldWorks.Dimension, dLg As SldWorks.Dimension) As String
    Dim sd As SldWorks.SelectData, sp As SldWorks.SketchPoint, ent As SldWorks.Entity
    Dim eA As SldWorks.Edge, eB As SldWorks.Edge, vPt As Variant, dd As SldWorks.DisplayDimension
    Dim prefDim As Boolean, sFalla As String, st As Long

    Set sd = swModel.SelectionManager.CreateSelectData
    prefDim = swApp.GetUserPreferenceToggle(swInputDimValOnCreate)
    swApp.SetUserPreferenceToggle swInputDimValOnCreate, False      ' que no aparezca el cuadro de la cota
    On Error Resume Next

    ' 1) Extremos del eje en el punto medio de las aristas de los extremos de la cara
    Set sp = sEje.GetStartPoint2
    Set eA = AristaExtremo(vE, u, SkAModelo(sp.X, sp.Y))
    Set sp = sEje.GetEndPoint2
    Set eB = AristaExtremo(vE, u, SkAModelo(sp.X, sp.Y))
    If eA Is Nothing Or eB Is Nothing Or eA Is eB Then
        sFalla = sFalla & " extremos del eje;"
    Else
        swModel.ClearSelection2 True
        Set sp = sEje.GetStartPoint2: sp.Select4 False, sd
        Set ent = eA: ent.Select4 True, sd
        swModel.SketchAddConstraints "sgATMIDDLE"
        swModel.ClearSelection2 True
        Set sp = sEje.GetEndPoint2: sp.Select4 False, sd
        Set ent = eB: ent.Select4 True, sd
        swModel.SketchAddConstraints "sgATMIDDLE"
    End If

    ' 2) Línea de medios: inicio en el medio del eje, fin en el medio de la guía, perpendicular al eje
    swModel.ClearSelection2 True
    Set sp = sMed.GetStartPoint2: sp.Select4 False, sd
    sEje.Select4 True, sd
    swModel.SketchAddConstraints "sgATMIDDLE"
    swModel.ClearSelection2 True
    Set sp = sMed.GetEndPoint2: sp.Select4 False, sd
    sGuia.Select4 True, sd
    swModel.SketchAddConstraints "sgATMIDDLE"
    swModel.ClearSelection2 True
    sMed.Select4 False, sd
    sEje.Select4 True, sd
    swModel.SketchAddConstraints "sgPERPENDICULAR"

    ' 3) Guía paralela al eje
    swModel.ClearSelection2 True
    sGuia.Select4 False, sd
    sEje.Select4 True, sd
    swModel.SketchAddConstraints "sgPARALLEL"

    ' 4) Cota de la línea de medios (distancia eje - guía)
    swModel.ClearSelection2 True
    sMed.Select4 False, sd
    vPt = SkAModelo((cx + gx) / 2 + py * 0.03, (cy + gy) / 2 - px * 0.03)
    Set dd = swModel.AddDimension2(vPt(0), vPt(1), vPt(2))
    If dd Is Nothing Then
        sFalla = sFalla & " cota eje-guía;"
    Else
        Set dDist = dd.GetDimension2(0)
        dDist.SetSystemValue3 desc, swSetValue_InAllConfigurations, Nothing
    End If

    ' 5) Cota del largo de la guía
    swModel.ClearSelection2 True
    sGuia.Select4 False, sd
    vPt = SkAModelo(gx - px * 0.03, gy - py * 0.03)
    Set dd = swModel.AddDimension2(vPt(0), vPt(1), vPt(2))
    If dd Is Nothing Then
        sFalla = sFalla & " cota largo guía;"
    Else
        Set dLg = dd.GetDimension2(0)
        dLg.SetSystemValue3 lg, swSetValue_InAllConfigurations, Nothing
    End If

    swModel.SetPickMode                       ' salir del comando de cota
    swModel.ClearSelection2 True
    st = swModel.SketchManager.ActiveSketch.GetConstrainedStatus
    Err.Clear
    On Error GoTo 0
    swApp.SetUserPreferenceToggle swInputDimValOnCreate, prefDim

    Select Case st
        Case 3: Restringir = "totalmente definido"
        Case 2: Restringir = "SIN DEFINIR del todo"
        Case 4: Restringir = "SOBREDEFINIDO"
        Case Else: Restringir = "estado " & st
    End Select
    If sFalla <> "" Then Restringir = Restringir & " (falló:" & sFalla & ")"
End Function

' Arista de un extremo de la cara (transversal a u) más cercana al punto dado
Function AristaExtremo(ByVal vE As Variant, u() As Double, ByVal pt As Variant) As SldWorks.Edge
    Dim i As Long, ed As SldWorks.Edge, sv As SldWorks.Vertex, ev As SldWorks.Vertex
    Dim a1 As Variant, a2 As Variant, L As Double, du As Double, uMed As Double, uPt As Double, dMin As Double
    uPt = pt(0) * u(0) + pt(1) * u(1) + pt(2) * u(2)
    dMin = 1E+30
    For i = 0 To UBound(vE)
        Set ed = vE(i)
        Set sv = ed.GetStartVertex: Set ev = ed.GetEndVertex
        If Not sv Is Nothing And Not ev Is Nothing Then
            a1 = sv.GetPoint: a2 = ev.GetPoint
            L = Sqr((a2(0) - a1(0)) ^ 2 + (a2(1) - a1(1)) ^ 2 + (a2(2) - a1(2)) ^ 2)
            du = Abs((a2(0) - a1(0)) * u(0) + (a2(1) - a1(1)) * u(1) + (a2(2) - a1(2)) * u(2))
            If L > 0 And du < 0.5 * L Then              ' transversal (no es una arista larga)
                uMed = ((a1(0) + a2(0)) * u(0) + (a1(1) + a2(1)) * u(1) + (a1(2) + a2(2)) * u(2)) / 2
                If Abs(uMed - uPt) < dMin Then dMin = Abs(uMed - uPt): Set AristaExtremo = ed
            End If
        End If
    Next i
End Function

' Punto del croquis (x, y) -> coordenadas del modelo
Function SkAModelo(ByVal x As Double, ByVal y As Double) As Variant
    Dim d(2) As Double, mp As SldWorks.MathPoint
    d(0) = x: d(1) = y: d(2) = 0
    Set mp = gMU.CreatePoint(d)
    Set mp = mp.MultiplyTransform(gXfInv)
    SkAModelo = mp.ArrayData
End Function

Function Redondear(ByVal x As Double) As Double
    Dim paso As Double
    paso = REDONDEO_MM / 1000
    If paso <= 0 Then Redondear = x: Exit Function
    Redondear = Round(x / paso, 0) * paso
End Function
```

## 11_GrabarCodigoLote.bas

```vba
' ============================================================================
' 11 - GRABAR CÓDIGO EN TODAS LAS PIEZAS DE UNA CARPETA (LOTE)
' ----------------------------------------------------------------------------
' Hace lo mismo que la macro 10 en cada .SLDPRT de la carpeta elegida:
'   croquis totalmente definido en la cara plana más grande, texto vinculado a
'   $PRP:"Código" sobre la línea guía, Extrude Cut y control de posición.
' Procesa UNA pieza por vez: la abre, la graba, la guarda y la cierra. Si al
' abrirla SolidWorks cargó otros archivos (por ejemplo el maestro), también
' los cierra. Las piezas que ya estaban abiertas se graban pero no se cierran.
' - Piezas que ya tienen "Grabado <código>": según REHACER (por defecto se
'   rehacen solo las que quedaron grabadas en la cara interna del tubo).
' - Si algo falla: la pieza se cierra SIN guardar y queda anotada.
' - Si queda para revisar (no pegado, croquis sin definir o descentrado):
'   se guarda igual si GUARDAR_REVISAR = True.
' Log: log_grabado.txt en la carpeta.
' Uso: correr, elegir la carpeta (por ej. 10.03.01.01 - Perfiles) y confirmar.
' Antes: hacer una copia de la carpeta.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const PROP_CODIGO As String = "Código"
Const FUENTE As String = "Mark Pro"
Const NEGRITA As Boolean = True
Const ALTURA_PT As Double = 100           ' tamaño de letra en puntos (100 pt = 27,87 mm en SolidWorks)
Const MM_POR_PT As Double = 0.2787        ' relación que muestra SolidWorks en el diálogo de fuente
Const ALTO_MAYUS_REL As Double = 1#       ' alto real de las mayúsculas / altura de fuente (medido: 100 pt Mark Pro negrita ~ 28 mm)
Const PROFUNDIDAD_MM As Double = 0.5
Const MAX_ALTURA_REL As Double = 0.6      ' alto de mayúsculas máximo = 60 % del ancho de la cara
Const LARGO_GUIA_MM As Double = 650       ' largo de la línea sobre la que va el texto (se acorta si la cara es corta)
Const DIST_GUIA_MM As Double = 0          ' cota eje -> línea guía (la de 15 en tu croquis); 0 = automática, centra el texto midiendo
Const REDONDEO_MM As Double = 0.5         ' la cota automática se redondea a este paso
Const VINCULAR_PROPIEDAD As Boolean = True ' texto = $PRP:"Código" (se actualiza solo); False = texto fijo
' Los dos botones de "dar vuelta" del Sketch Text (0 = sin tocar, 1 = activado).
' Si el texto sale cabeza abajo sobre la línea, poner los DOS en 1 (lo mismo que hacés a mano).
Const VOLTEAR_VERTICAL As Long = 0
Const ESPEJAR_HORIZONTAL As Long = 0
Const JUSTIFICACION As Long = 1         ' valor que graba SolidWorks con alineación centrada
Const ANCHO_LETRA_REL As Double = 0.68    ' ancho medio de una mayúscula / altura de fuente (solo para el modo de respaldo)
Const GUARDAR_REVISAR As Boolean = True   ' guardar también las que quedan para revisar
Const REHACER As Long = 1                 ' piezas ya grabadas: 0 = no tocar, 1 = rehacer solo las grabadas en cara interna, 2 = rehacer todas
Const SOLO_PRUEBA_N As Long = 0           ' >0 = procesar solo las primeras N piezas (para probar)
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swModel As SldWorks.ModelDoc2
Dim codigoDePropiedad As Boolean      ' True si el código salió de la propiedad (se puede vincular)
Dim gEstado As String                 ' OK / REVISAR / YA / ERROR de la última pieza
Dim gMU As SldWorks.MathUtility, gXfInv As SldWorks.MathTransform   ' croquis -> modelo

Sub main()
    Set swApp = Application.SldWorks
    Dim sCarp As String, sIni As String
    If Not swApp.ActiveDoc Is Nothing Then
        If swApp.ActiveDoc.GetPathName <> "" Then sIni = Left(swApp.ActiveDoc.GetPathName, InStrRev(swApp.ActiveDoc.GetPathName, "\") - 1)
    End If
    sCarp = ElegirCarpeta(sIni)
    If sCarp = "" Then Exit Sub
    If Right(sCarp, 1) <> "\" Then sCarp = sCarp & "\"

    ' Lista de piezas
    Dim col As New Collection, f As String
    f = Dir(sCarp & "*.sldprt")
    Do While f <> ""
        If Left(f, 2) <> "~$" Then col.Add f
        f = Dir()
    Loop
    If col.Count = 0 Then MsgBox "No hay piezas (.SLDPRT) en " & sCarp: Exit Sub
    Dim nTot As Long: nTot = col.Count
    If SOLO_PRUEBA_N > 0 And SOLO_PRUEBA_N < nTot Then nTot = SOLO_PRUEBA_N
    If MsgBox("Se van a grabar " & nTot & " piezas de:" & vbCrLf & sCarp & vbCrLf & vbCrLf & _
              "Una por vez: abrir, grabar, guardar y cerrar." & vbCrLf & "¿Seguir?", vbYesNo + vbQuestion, "Grabar código") <> vbYes Then Exit Sub

    Dim sLog As String, ff As Integer
    sLog = sCarp & "log_grabado.txt"
    ff = FreeFile: Open sLog For Output As #ff: Print #ff, "Grabado de código - " & Now & " - " & sCarp: Close #ff

    Dim i As Long, sPath As String, yaAbierto As Boolean, abiertosAntes As Collection
    Dim lE As Long, lW As Long, res As String, nOk As Long, nRev As Long, nYa As Long, nErr As Long, guardar As Boolean
    For i = 1 To nTot
        sPath = sCarp & col(i)
        Set abiertosAntes = TitulosAbiertos()
        Set swModel = swApp.GetOpenDocumentByName(sPath)
        yaAbierto = Not swModel Is Nothing
        If Not yaAbierto Then
            lE = 0: lW = 0
            Set swModel = swApp.OpenDoc6(sPath, swDocPART, swOpenDocOptions_Silent, "", lE, lW)
        End If
        If swModel Is Nothing Then
            res = "no se pudo abrir (error " & lE & ")": gEstado = "ERROR"
        Else
            swApp.ActivateDoc3 swModel.GetTitle, False, swDontRebuildActiveDoc, lE
            On Error Resume Next
            res = GrabarPieza()
            If Err.Number <> 0 Then res = "error de VBA: " & Err.Description: gEstado = "ERROR"
            Err.Clear
            On Error GoTo 0
            guardar = (gEstado = "OK") Or (gEstado = "REVISAR" And GUARDAR_REVISAR)
            If guardar Then
                swModel.Save3 swSaveAsOptions_Silent, lE, lW
                If lE <> 0 Then res = res & " | ERROR AL GUARDAR (" & lE & ")": gEstado = "ERROR"
            End If
            If Not yaAbierto Then swApp.CloseDoc swModel.GetTitle
        End If
        CerrarNuevos abiertosAntes
        Select Case gEstado
            Case "OK": nOk = nOk + 1
            Case "REVISAR": nRev = nRev + 1
            Case "YA": nYa = nYa + 1
            Case Else: nErr = nErr + 1
        End Select
        ff = FreeFile: Open sLog For Append As #ff
        Print #ff, "[" & gEstado & "] " & col(i) & "  ->  " & res
        Close #ff
        DoEvents
    Next i

    ff = FreeFile: Open sLog For Append As #ff
    Print #ff, "OK: " & nOk & "   Revisar: " & nRev & "   Ya grabadas: " & nYa & "   Error: " & nErr
    Close #ff
    MsgBox "Terminado." & vbCrLf & "OK: " & nOk & "   Revisar: " & nRev & "   Ya grabadas: " & nYa & "   Error: " & nErr & _
           vbCrLf & vbCrLf & "Detalle: " & sLog, vbInformation, "Grabar código"
End Sub

Function TitulosAbiertos() As Collection
    Dim c As New Collection, md As SldWorks.ModelDoc2
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        On Error Resume Next
        c.Add md.GetTitle, LCase(md.GetTitle)
        On Error GoTo 0
        Set md = md.GetNext
    Loop
    Set TitulosAbiertos = c
End Function

' Cierra los documentos que se abrieron durante la pieza (referencias cargadas), sin guardar
Sub CerrarNuevos(ByVal antes As Collection)
    Dim md As SldWorks.ModelDoc2, cerrar As New Collection, t As Variant, x As String
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        x = ""
        On Error Resume Next
        x = antes(LCase(md.GetTitle))
        On Error GoTo 0
        If x = "" Then cerrar.Add md.GetTitle
        Set md = md.GetNext
    Loop
    For Each t In cerrar
        swApp.CloseDoc CStr(t)
    Next t
End Sub

Function ElegirCarpeta(ByVal sIni As String) As String
    Dim sh As Object, fo As Object
    Set sh = CreateObject("Shell.Application")
    Set fo = sh.BrowseForFolder(0, "Elegí la carpeta con las piezas a grabar", 0, IIf(sIni = "", 0, sIni))
    If fo Is Nothing Then Exit Function
    ElegirCarpeta = fo.Self.Path
End Function

Function GrabarPieza() As String
    gEstado = "ERROR"
    If swModel Is Nothing Then GrabarPieza = "documento no disponible": Exit Function
    If swModel.GetType <> swDocPART Then GrabarPieza = "no es una pieza": Exit Function

    ' ---- 1. Código
    Dim sCod As String
    sCod = LeerCodigo()
    If sCod = "" Then GrabarPieza = "No encontré el código de la pieza.": Exit Function
    If Not swModel.FeatureByName("Grabado " & sCod) Is Nothing Then
        Dim fG As SldWorks.Feature, bRehacer As Boolean
        Set fG = swModel.FeatureByName("Grabado " & sCod)
        bRehacer = (REHACER = 2) Or (REHACER = 1 And GrabadoInterno(fG))
        If Not bRehacer Then gEstado = "YA": GrabarPieza = "ya tenía ""Grabado " & sCod & """ (no se tocó)": Exit Function
        ' Borrar el grabado anterior y su croquis
        swModel.ClearSelection2 True
        fG.Select2 False, 0
        swModel.Extension.DeleteSelection2 swDelete_Absorbed
        swModel.ClearSelection2 True
        If Not swModel.FeatureByName("Grabado " & sCod) Is Nothing Then GrabarPieza = "no se pudo borrar el grabado anterior": Exit Function
        If Not swModel.FeatureByName("Croquis Grabado " & sCod) Is Nothing Then
            swModel.FeatureByName("Croquis Grabado " & sCod).Select2 False, 0
            swModel.Extension.DeleteSelection2 0
            swModel.ClearSelection2 True
        End If
        swModel.ForceRebuild3 False
    End If

    ' ---- 2. Cara lateral plana más grande
    Dim swPart As SldWorks.PartDoc, vB As Variant, swBody As SldWorks.Body2
    Set swPart = swModel
    vB = swPart.GetBodies2(swSolidBody, True)
    If IsEmpty(vB) Then GrabarPieza = "La pieza no tiene cuerpos sólidos.": Exit Function
    Set swBody = vB(0)

    Dim vF As Variant, i As Long, f As SldWorks.Face2, fMax As SldWorks.Face2, s As SldWorks.Surface, aMax As Double
    ' Solo caras EXTERIORES: la normal hacia afuera del material tiene que alejarse del centro
    ' de gravedad (en un tubo, la cara interna mira hacia el eje y queda descartada).
    Dim mpB As Variant, vNf As Variant, ppF As Variant, offF As Double
    mpB = swBody.GetMassProperties(1)
    vF = swBody.GetFaces
    For i = 0 To UBound(vF)
        Set f = vF(i): Set s = f.GetSurface
        If s.IsPlane Then
            vNf = f.Normal: ppF = s.PlaneParams
            offF = (ppF(3) - mpB(0)) * vNf(0) + (ppF(4) - mpB(1)) * vNf(1) + (ppF(5) - mpB(2)) * vNf(2)
            If offF > 0.001 And f.GetArea > aMax Then aMax = f.GetArea: Set fMax = f
        End If
    Next i
    If fMax Is Nothing Then GrabarPieza = "No encontré una cara plana exterior.": Exit Function

    ' ---- 3. Ejes de la cara: n (normal), u (lado largo), v = n x u; centro y medidas
    Dim pp As Variant, n(2) As Double, p0(2) As Double
    Set s = fMax.GetSurface: pp = s.PlaneParams
    n(0) = pp(0): n(1) = pp(1): n(2) = pp(2): p0(0) = pp(3): p0(1) = pp(4): p0(2) = pp(5)

    Dim vE As Variant, e As SldWorks.Edge, sv As SldWorks.Vertex, ev As SldWorks.Vertex
    Dim a1 As Variant, a2 As Variant, L As Double, Lmax As Double, u(2) As Double, v(2) As Double
    vE = fMax.GetEdges
    For i = 0 To UBound(vE)
        Set e = vE(i)
        If e.GetCurve.IsLine Then
            Set sv = e.GetStartVertex: Set ev = e.GetEndVertex
            If Not sv Is Nothing And Not ev Is Nothing Then
                a1 = sv.GetPoint: a2 = ev.GetPoint
                L = Sqr((a2(0) - a1(0)) ^ 2 + (a2(1) - a1(1)) ^ 2 + (a2(2) - a1(2)) ^ 2)
                If L > Lmax Then
                    Lmax = L
                    u(0) = (a2(0) - a1(0)) / L: u(1) = (a2(1) - a1(1)) / L: u(2) = (a2(2) - a1(2)) / L
                End If
            End If
        End If
    Next i
    If Lmax = 0 Then GrabarPieza = "No encontré una arista recta en la cara.": Exit Function
    v(0) = n(1) * u(2) - n(2) * u(1): v(1) = n(2) * u(0) - n(0) * u(2): v(2) = n(0) * u(1) - n(1) * u(0)

    ' Extensión de la cara en u y v (con los vértices de sus aristas)
    Dim uMin As Double, uMax As Double, vMin As Double, vMax As Double, pu As Double, pv As Double, pt As Variant
    uMin = 1E+30: vMin = 1E+30: uMax = -1E+30: vMax = -1E+30
    For i = 0 To UBound(vE)
        Set e = vE(i)
        Set sv = e.GetStartVertex: Set ev = e.GetEndVertex
        If Not sv Is Nothing Then
            pt = sv.GetPoint: ExtU pt, u, v, uMin, uMax, vMin, vMax
        End If
        If Not ev Is Nothing Then
            pt = ev.GetPoint: ExtU pt, u, v, uMin, uMax, vMin, vMax
        End If
    Next i
    Dim largoCara As Double, anchoCara As Double, uc As Double, vc As Double, nd As Double
    largoCara = uMax - uMin: anchoCara = vMax - vMin
    uc = (uMin + uMax) / 2: vc = (vMin + vMax) / 2
    nd = p0(0) * n(0) + p0(1) * n(1) + p0(2) * n(2)
    Dim c(2) As Double
    For i = 0 To 2
        c(i) = uc * u(i) + vc * v(i) + nd * n(i)
    Next i

    ' Tamaño del texto (en puntos) y alto real de las mayúsculas (m)
    Dim pts As Double, capH As Double, sAviso As String
    pts = ALTURA_PT
    capH = pts * MM_POR_PT * ALTO_MAYUS_REL / 1000
    If capH > MAX_ALTURA_REL * anchoCara Then
        pts = Int(MAX_ALTURA_REL * anchoCara * 1000 / (MM_POR_PT * ALTO_MAYUS_REL))
        capH = pts * MM_POR_PT * ALTO_MAYUS_REL / 1000
        sAviso = vbCrLf & "Aviso: la letra se redujo a " & pts & " pt (cara de " & _
                 Format(anchoCara * 1000, "0.0") & " mm de ancho)."
    End If

    ' ---- 4. Croquis en la cara
    Dim metodo As String
    metodo = SeleccionarCara(fMax, c)
    If metodo = "" Then
        GrabarPieza = "no se pudo seleccionar la cara": Exit Function
    End If
    swModel.SketchManager.InsertSketch True
    Dim swSketch As SldWorks.Sketch
    Set swSketch = swModel.SketchManager.ActiveSketch
    If swSketch Is Nothing Then GrabarPieza = "No se pudo abrir el croquis en la cara.": Exit Function

    ' Centro y dirección en coordenadas del croquis
    Dim swMU As SldWorks.MathUtility, swXf As SldWorks.MathTransform
    Dim swMP As SldWorks.MathPoint, swMV As SldWorks.MathVector, dP(2) As Double, dV(2) As Double
    Dim vP As Variant, vV As Variant
    Set swMU = swApp.GetMathUtility
    Set swXf = swSketch.ModelToSketchTransform
    dP(0) = c(0): dP(1) = c(1): dP(2) = c(2)
    dV(0) = u(0): dV(1) = u(1): dV(2) = u(2)
    Set swMP = swMU.CreatePoint(dP): Set swMP = swMP.MultiplyTransform(swXf): vP = swMP.ArrayData
    Set swMV = swMU.CreateVector(dV): Set swMV = swMV.MultiplyTransform(swXf): vV = swMV.ArrayData

    ' Dirección de lectura: hacia +x del croquis (o +y si es vertical), para que no quede al revés
    Dim dx As Double, dy As Double, dn As Double
    dx = vV(0): dy = vV(1): dn = Sqr(dx * dx + dy * dy)
    If dn = 0 Then GrabarPieza = "No se pudo orientar el texto.": Exit Function
    dx = dx / dn: dy = dy / dn
    If dx < -0.000001 Or (Abs(dx) <= 0.000001 And dy < 0) Then dx = -dx: dy = -dy
    Dim px As Double, py As Double     ' perpendicular "hacia arriba" del texto
    px = -dy: py = dx

    ' ---- Geometría de construcción (como el croquis hecho a mano):
    '   1) eje a lo largo de toda la cara, por el centro
    '   2) línea guía paralela de LARGO_GUIA_MM, corrida hacia el "piso" para que el texto quede centrado
    '   3) línea que une los puntos medios de ambas
    Dim lc As Double, lg As Double, desc As Double
    lc = largoCara
    lg = LARGO_GUIA_MM / 1000
    If lg > 0.9 * lc Then lg = Int(0.9 * lc * 1000) / 1000
    If DIST_GUIA_MM > 0 Then
        desc = DIST_GUIA_MM / 1000                ' distancia eje -> guía fija
    Else
        desc = Redondear(capH / 2)                ' automático: mayúsculas centradas (se corrige midiendo)
    End If
    If desc < 0.001 Then desc = 0.001

    Dim cx As Double, cy As Double, gx As Double, gy As Double
    cx = vP(0): cy = vP(1)
    gx = cx - px * desc: gy = cy - py * desc    ' punto medio de la guía

    swModel.SketchManager.AddToDB = True
    Dim sEje As SldWorks.SketchSegment, sGuia As SldWorks.SketchSegment, sMed As SldWorks.SketchSegment
    Set sEje = swModel.SketchManager.CreateLine(cx - dx * lc / 2, cy - dy * lc / 2, 0, cx + dx * lc / 2, cy + dy * lc / 2, 0)
    Set sGuia = swModel.SketchManager.CreateLine(gx - dx * lg / 2, gy - dy * lg / 2, 0, gx + dx * lg / 2, gy + dy * lg / 2, 0)
    Set sMed = swModel.SketchManager.CreateLine(cx, cy, 0, gx, gy, 0)
    swModel.SketchManager.AddToDB = False
    If sGuia Is Nothing Or sEje Is Nothing Or sMed Is Nothing Then
        swModel.SketchManager.InsertSketch True
        GrabarPieza = "No se pudieron crear las líneas del croquis.": Exit Function
    End If
    sEje.ConstructionGeometry = True
    sGuia.ConstructionGeometry = True
    sMed.ConstructionGeometry = True

    ' Transformación croquis -> modelo (para ubicar cotas y elegir aristas)
    Set gMU = swMU
    Set gXfInv = swXf.Inverse

    ' ---- Relaciones y cotas: croquis totalmente definido
    '   eje: extremos en el punto medio de las aristas de los extremos de la cara
    '   línea de medios: arranca en el medio del eje, perpendicular al eje, cota = distancia eje-guía
    '   guía: paralela al eje, su punto medio en el extremo de la línea de medios, cota = largo
    Dim swDimDist As SldWorks.Dimension, swDimLg As SldWorks.Dimension, sRel As String
    sRel = Restringir(sEje, sGuia, sMed, vE, u, cx, cy, gx, gy, px, py, desc, lg, swDimDist, swDimLg)

    ' ---- Texto sobre la línea guía, centrado
    Dim sTexto As String
    If VINCULAR_PROPIEDAD And codigoDePropiedad Then
        sTexto = "$PRP:""" & PROP_CODIGO & """"
    Else
        sTexto = sCod
    End If

    ' Punto medio real de la guía (después de las relaciones), en croquis y en modelo
    Dim swSP1 As SldWorks.SketchPoint, swSP2 As SldWorks.SketchPoint, gM As Variant
    Set swSP1 = sGuia.GetStartPoint2: Set swSP2 = sGuia.GetEndPoint2
    gx = (swSP1.X + swSP2.X) / 2: gy = (swSP1.Y + swSP2.Y) / 2
    gM = SkAModelo(gx, gy)

    ' La línea sobre la que va el texto se selecciona con MARK 1 (así lo graba SolidWorks;
    ' con mark 0 el texto no se pega a la línea y cae en el origen).
    ' Antes se sale de cualquier comando activo (la cota inteligente queda activa después de
    ' acotar y con eso InsertSketchText devuelve Nothing). Se prueban 3 formas de seleccionar.
    Dim okSel As Boolean, selMetodo As String, swSD As SldWorks.SelectData, k As Integer, gQ As Variant
    Dim swTxt As SldWorks.SketchText
    gQ = SkAModelo(gx + dx * lg / 4, gy + dy * lg / 4)
    For k = 1 To 3
        swModel.SetPickMode
        swModel.ClearSelection2 True
        Select Case k
            Case 1
                Set swSD = swModel.SelectionManager.CreateSelectData
                swSD.Mark = 1
                okSel = sGuia.Select4(False, swSD)
                selMetodo = "directa"
            Case 2
                okSel = swModel.Extension.SelectByID2(sGuia.GetName, "SKETCHSEGMENT", gQ(0), gQ(1), gQ(2), False, 1, Nothing, swSelectOptionDefault)
                selMetodo = "nombre+punto"
            Case 3
                okSel = swModel.Extension.SelectByID2("", "SKETCHSEGMENT", gQ(0), gQ(1), gQ(2), False, 1, Nothing, swSelectOptionDefault)
                selMetodo = "punto"
        End Select
        If okSel Then
            Set swTxt = swModel.InsertSketchText(0, 0, 0, sTexto, JUSTIFICACION, VOLTEAR_VERTICAL, ESPEJAR_HORIZONTAL, 100, 100)
            If Not swTxt Is Nothing Then Exit For
        End If
    Next k
    If swTxt Is Nothing Then
        swModel.SketchManager.InsertSketch True
        GrabarPieza = "no se pudo insertar el texto": Exit Function
    End If

    ' ¿Quedó pegado a la línea? Se insertó con punto (0,0): si sigue en el origen, no se pegó.
    Dim oTxt As Object, vCoord As Variant, pegado As Boolean, sCoord As String
    Set oTxt = swTxt
    pegado = True: sCoord = "sin dato"
    On Error Resume Next
    vCoord = oTxt.GetCoordinates
    If Err.Number = 0 And IsArray(vCoord) Then
        sCoord = Format(vCoord(0) * 1000, "0.0") & " ; " & Format(vCoord(1) * 1000, "0.0") & " mm"
        If Sqr(vCoord(0) ^ 2 + vCoord(1) ^ 2) < 0.0001 And Sqr(gx ^ 2 + gy ^ 2) > 0.01 Then pegado = False
    End If
    Err.Clear
    On Error GoTo 0

    Dim swTF As SldWorks.TextFormat, ang As Double, H As Double, W As Double, ax As Double, ay As Double
    Set swTF = swTxt.GetTextFormat
    swTF.TypeFaceName = FUENTE
    swTF.Bold = NEGRITA
    swTF.CharHeightInPts = pts
    If Not pegado Then
        ' Respaldo: SolidWorks no lo pegó a la línea -> se gira y se ubica a mano sobre la guía
        ang = Atan2(dy, dx)
        swTF.Escapement = ang
    End If
    swTxt.SetTextFormat False, swTF

    Dim sModo As String
    If pegado Then
        sModo = "pegado a la línea guía (selección: " & selMetodo & ")"
    Else
        ' Punto de inserción = inicio de la línea base, corrido medio ancho estimado para que quede centrado
        H = pts * MM_POR_PT / 1000
        W = Len(sCod) * ANCHO_LETRA_REL * H
        ax = gx - dx * W / 2: ay = gy - dy * W / 2
        On Error Resume Next
        oTxt.SetCoordinates ax, ay, 0
        If Err.Number <> 0 Then
            Err.Clear
            oTxt.SetCoordinates ax, ay
        End If
        If Err.Number <> 0 Then sModo = " (SetCoordinates falló: " & Err.Description & ")"
        Err.Clear
        vCoord = oTxt.GetCoordinates
        If IsArray(vCoord) Then sCoord = sCoord & " -> " & Format(vCoord(0) * 1000, "0.0") & " ; " & Format(vCoord(1) * 1000, "0.0") & " mm"
        Err.Clear
        On Error GoTo 0
        sModo = "RESPALDO: no se pegó a la línea (selección: " & selMetodo & "); girado " & _
                Format(ang * 180 / 3.14159265358979, "0.0") & "° y ubicado a mano" & sModo
    End If

    ' Cerrar croquis
    swModel.SketchManager.InsertSketch True
    Dim swSkFeat As SldWorks.Feature
    Set swSkFeat = swSketch
    swSkFeat.Name = "Croquis Grabado " & sCod

    ' ---- 5. Corte (4 intentos: FeatureCut4 / FeatureCut3, en ambos sentidos)
    Dim swCut As SldWorks.Feature, intento As String
    Set swCut = Cortar(swSkFeat, intento)
    If swCut Is Nothing Then
        GrabarPieza = "falló el corte (" & sModo & ")": Exit Function
    End If
    swCut.Name = "Grabado " & sCod
    swModel.ClearSelection2 True
    swModel.ForceRebuild3 False

    ' ---- 6. Control: dónde quedó realmente el grabado (caja del corte en los ejes de la cara)
    '      y, con cota automática, corrección de la distancia eje-guía para que el texto quede centrado
    Dim cu As Double, cv As Double, du As Double, dvv As Double, sMed2 As String, medido As Boolean
    Dim pm(2) As Double, pn As Double, sSig As Double, eCorr As Double, descN As Double, sCorr As String
    medido = MedirCorte(swCut, u, v, cu, cv, du, dvv)
    If medido And DIST_GUIA_MM <= 0 And Not swDimDist Is Nothing Then
        ' dirección guía -> eje (hacia donde "mira" la parte de arriba de las letras)
        For i = 0 To 2
            pm(i) = c(i) - gM(i)
        Next i
        pn = Sqr(pm(0) ^ 2 + pm(1) ^ 2 + pm(2) ^ 2)
        If pn > 0 Then
            sSig = (pm(0) * v(0) + pm(1) * v(1) + pm(2) * v(2)) / pn       ' +1 o -1
            eCorr = (cv - vc) * sSig                                           ' centro del texto pasado del eje
            descN = Redondear(desc + eCorr)
            If Abs(descN - desc) > 0.0001 Then
                swDimDist.SetSystemValue3 descN, swSetValue_InAllConfigurations, Nothing
                swModel.EditRebuild3
                sCorr = vbCrLf & "Cota eje-guía corregida: " & Format(desc * 1000, "0.0") & " -> " & Format(descN * 1000, "0.0") & " mm"
                desc = descN
                medido = MedirCorte(swCut, u, v, cu, cv, du, dvv)
            End If
        End If
    End If
    If medido Then
        sMed2 = "Grabado medido: largo " & Format(du * 1000, "0.0") & " mm x alto " & Format(dvv * 1000, "0.0") & " mm" & vbCrLf & _
                "Corrimiento del centro: a lo largo " & Format((cu - (c(0) * u(0) + c(1) * u(1) + c(2) * u(2))) * 1000, "0.0") & _
                " mm, a lo ancho " & Format((cv - vc) * 1000, "0.0") & " mm" & sCorr
        If Len(sCod) > 1 And du < dvv Then sMed2 = sMed2 & vbCrLf & "OJO: el texto parece estar ATRAVESADO a la cara (no a lo largo)."
    Else
        sMed2 = "(no se pudo medir el grabado)"
    End If
    sMed2 = "Croquis: " & sRel & "   (eje-guía " & Format(desc * 1000, "0.0") & " mm, guía " & Format(lg * 1000, "0") & " mm)" & vbCrLf & sMed2

    ' Estado: OK si el texto quedó pegado, el croquis definido y el grabado centrado (±1 mm a lo ancho)
    gEstado = "REVISAR"
    If pegado And sRel = "totalmente definido" And medido Then
        If Abs(cv - vc) < 0.001 And Not (Len(sCod) > 1 And du < dvv) Then gEstado = "OK"
    End If
    GrabarPieza = "Grabado """ & sCod & """: " & sModo & " | " & pts & " pt | " & Replace(sMed2, vbCrLf, " | ")
End Function

' Caja del grabado (todas las caras del corte, por teselado) proyectada sobre los ejes u, v de la cara
Function MedirCorte(ByVal fCut As SldWorks.Feature, u() As Double, v() As Double, _
                    cu As Double, cv As Double, du As Double, dv As Double) As Boolean
    Dim vF As Variant, i As Long, j As Long, fc As SldWorks.Face2, vT As Variant
    Dim pu As Double, pv As Double, uMn As Double, uMx As Double, vMn As Double, vMx As Double
    uMn = 1E+30: vMn = 1E+30: uMx = -1E+30: vMx = -1E+30
    vF = fCut.GetFaces
    If IsEmpty(vF) Then Exit Function
    For i = 0 To UBound(vF)
        Set fc = vF(i)
        vT = fc.GetTessTriangles(True)
        If Not IsEmpty(vT) Then
            For j = 0 To UBound(vT) - 2 Step 3
                pu = vT(j) * u(0) + vT(j + 1) * u(1) + vT(j + 2) * u(2)
                pv = vT(j) * v(0) + vT(j + 1) * v(1) + vT(j + 2) * v(2)
                If pu < uMn Then uMn = pu
                If pu > uMx Then uMx = pu
                If pv < vMn Then vMn = pv
                If pv > vMx Then vMx = pv
            Next j
        End If
    Next i
    If uMx < uMn Then Exit Function
    cu = (uMn + uMx) / 2: cv = (vMn + vMx) / 2
    du = uMx - uMn: dv = vMx - vMn
    MedirCorte = True
End Function

Function Atan2(ByVal y As Double, ByVal x As Double) As Double
    Const PI As Double = 3.14159265358979
    If x > 0 Then
        Atan2 = Atn(y / x)
    ElseIf x < 0 Then
        If y >= 0 Then Atan2 = Atn(y / x) + PI Else Atan2 = Atn(y / x) - PI
    Else
        If y > 0 Then
            Atan2 = PI / 2
        ElseIf y < 0 Then
            Atan2 = -PI / 2
        End If
    End If
End Function

' Selecciona la cara: 1) directa, 2) por rayo desde afuera, 3) por coordenadas.
' Devuelve el método que funcionó, o "" si ninguno.
Function SeleccionarCara(ByVal fc As SldWorks.Face2, c() As Double) As String
    Dim swEnt As SldWorks.Entity, ext As SldWorks.ModelDocExtension
    Dim vN As Variant, no(2) As Double, d As Double
    Set ext = swModel.Extension

    ' Normal hacia afuera del material
    vN = fc.Normal
    no(0) = vN(0): no(1) = vN(1): no(2) = vN(2)
    d = 0.01                                   ' 10 mm afuera de la cara

    ' 1) Directa
    swModel.ClearSelection2 True
    Set swEnt = fc
    If swEnt.Select4(False, Nothing) Then
        If EsCara() Then SeleccionarCara = "directa": Exit Function
    End If

    ' 2) Rayo desde afuera hacia la cara
    swModel.ClearSelection2 True
    If ext.SelectByRay(c(0) + no(0) * d, c(1) + no(1) * d, c(2) + no(2) * d, _
                       -no(0), -no(1), -no(2), 0.001, swSelFACES, False, 0, swSelectOptionDefault) Then
        If EsCara() Then SeleccionarCara = "rayo": Exit Function
    End If

    ' 3) Por coordenadas del centro de la cara
    swModel.ClearSelection2 True
    If ext.SelectByID2("", "FACE", c(0), c(1), c(2), False, 0, Nothing, swSelectOptionDefault) Then
        If EsCara() Then SeleccionarCara = "coordenadas": Exit Function
    End If

    swModel.ClearSelection2 True
End Function

Function EsCara() As Boolean
    Dim sm As SldWorks.SelectionMgr
    Set sm = swModel.SelectionManager
    If sm.GetSelectedObjectCount2(-1) < 1 Then Exit Function
    EsCara = (sm.GetSelectedObjectType3(1, -1) = swSelFACES)
End Function

' Extruded cut del croquis: prueba FeatureCut4 y FeatureCut3, en ambos sentidos.
' Sin Feature Scope (corta el único cuerpo de la pieza).
Function Cortar(ByVal sk As SldWorks.Feature, ByRef intento As String) As SldWorks.Feature
    Dim fm As SldWorks.FeatureManager, f As SldWorks.Feature, k As Integer, inv As Boolean
    Set fm = swModel.FeatureManager
    For k = 1 To 4
        inv = (k = 2 Or k = 4)
        swModel.ClearSelection2 True
        sk.Select2 False, 0
        Set f = Nothing
        On Error Resume Next
        If k <= 2 Then
            Set f = fm.FeatureCut4(True, False, inv, swEndCondBlind, swEndCondBlind, PROFUNDIDAD_MM / 1000, 0, _
                False, False, False, False, 0, 0, False, False, False, False, _
                False, False, False, False, False, False, _
                swStartSketchPlane, 0, False, False)
        Else
            Set f = fm.FeatureCut3(True, False, inv, swEndCondBlind, swEndCondBlind, PROFUNDIDAD_MM / 1000, 0, _
                False, False, False, False, 0, 0, False, False, False, False, _
                False, False, False, False, False, False, _
                swStartSketchPlane, 0, False)
        End If
        On Error GoTo 0
        If Not f Is Nothing Then
            intento = IIf(k <= 2, "FeatureCut4", "FeatureCut3") & IIf(inv, " invertido", "")
            Set Cortar = f
            Exit Function
        End If
    Next k
End Function

Sub ExtU(ByVal pt As Variant, u() As Double, v() As Double, uMin As Double, uMax As Double, vMin As Double, vMax As Double)
    Dim pu As Double, pv As Double
    pu = pt(0) * u(0) + pt(1) * u(1) + pt(2) * u(2)
    pv = pt(0) * v(0) + pt(1) * v(1) + pt(2) * v(2)
    If pu < uMin Then uMin = pu
    If pu > uMax Then uMax = pu
    If pv < vMin Then vMin = pv
    If pv > vMax Then vMax = pv
End Sub

' Código: propiedad de la configuración activa, del archivo o del nombre del archivo
Function LeerCodigo() As String
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, nom As String, p As Long
    Set cp = swModel.Extension.CustomPropertyManager(swModel.ConfigurationManager.ActiveConfiguration.Name)
    cp.Get4 PROP_CODIGO, False, v, r
    If Trim(r) = "" Then
        Set cp = swModel.Extension.CustomPropertyManager("")
        cp.Get4 PROP_CODIGO, False, v, r
    End If
    If Trim(r) <> "" Then codigoDePropiedad = True: LeerCodigo = Trim(r): Exit Function
    nom = swModel.GetTitle
    p = InStrRev(nom, ".")
    If p > 0 Then nom = Left(nom, p - 1)
    p = InStr(nom, " - ")
    If p > 0 Then LeerCodigo = Trim(Mid(nom, p + 3))
End Function

' ============================================================================
' Relaciones y cotas del croquis. Devuelve el estado del croquis.
Function Restringir(ByVal sEje As SldWorks.SketchSegment, ByVal sGuia As SldWorks.SketchSegment, _
                    ByVal sMed As SldWorks.SketchSegment, ByVal vE As Variant, u() As Double, _
                    ByVal cx As Double, ByVal cy As Double, ByVal gx As Double, ByVal gy As Double, _
                    ByVal px As Double, ByVal py As Double, ByVal desc As Double, ByVal lg As Double, _
                    dDist As SldWorks.Dimension, dLg As SldWorks.Dimension) As String
    Dim sd As SldWorks.SelectData, sp As SldWorks.SketchPoint, ent As SldWorks.Entity
    Dim eA As SldWorks.Edge, eB As SldWorks.Edge, vPt As Variant, dd As SldWorks.DisplayDimension
    Dim prefDim As Boolean, sFalla As String, st As Long

    Set sd = swModel.SelectionManager.CreateSelectData
    prefDim = swApp.GetUserPreferenceToggle(swInputDimValOnCreate)
    swApp.SetUserPreferenceToggle swInputDimValOnCreate, False      ' que no aparezca el cuadro de la cota
    On Error Resume Next

    ' 1) Extremos del eje en el punto medio de las aristas de los extremos de la cara
    Set sp = sEje.GetStartPoint2
    Set eA = AristaExtremo(vE, u, SkAModelo(sp.X, sp.Y))
    Set sp = sEje.GetEndPoint2
    Set eB = AristaExtremo(vE, u, SkAModelo(sp.X, sp.Y))
    If eA Is Nothing Or eB Is Nothing Or eA Is eB Then
        sFalla = sFalla & " extremos del eje;"
    Else
        swModel.ClearSelection2 True
        Set sp = sEje.GetStartPoint2: sp.Select4 False, sd
        Set ent = eA: ent.Select4 True, sd
        swModel.SketchAddConstraints "sgATMIDDLE"
        swModel.ClearSelection2 True
        Set sp = sEje.GetEndPoint2: sp.Select4 False, sd
        Set ent = eB: ent.Select4 True, sd
        swModel.SketchAddConstraints "sgATMIDDLE"
    End If

    ' 2) Línea de medios: inicio en el medio del eje, fin en el medio de la guía, perpendicular al eje
    swModel.ClearSelection2 True
    Set sp = sMed.GetStartPoint2: sp.Select4 False, sd
    sEje.Select4 True, sd
    swModel.SketchAddConstraints "sgATMIDDLE"
    swModel.ClearSelection2 True
    Set sp = sMed.GetEndPoint2: sp.Select4 False, sd
    sGuia.Select4 True, sd
    swModel.SketchAddConstraints "sgATMIDDLE"
    swModel.ClearSelection2 True
    sMed.Select4 False, sd
    sEje.Select4 True, sd
    swModel.SketchAddConstraints "sgPERPENDICULAR"

    ' 3) Guía paralela al eje
    swModel.ClearSelection2 True
    sGuia.Select4 False, sd
    sEje.Select4 True, sd
    swModel.SketchAddConstraints "sgPARALLEL"

    ' 4) Cota de la línea de medios (distancia eje - guía)
    swModel.ClearSelection2 True
    sMed.Select4 False, sd
    vPt = SkAModelo((cx + gx) / 2 + py * 0.03, (cy + gy) / 2 - px * 0.03)
    Set dd = swModel.AddDimension2(vPt(0), vPt(1), vPt(2))
    If dd Is Nothing Then
        sFalla = sFalla & " cota eje-guía;"
    Else
        Set dDist = dd.GetDimension2(0)
        dDist.SetSystemValue3 desc, swSetValue_InAllConfigurations, Nothing
    End If

    ' 5) Cota del largo de la guía
    swModel.ClearSelection2 True
    sGuia.Select4 False, sd
    vPt = SkAModelo(gx - px * 0.03, gy - py * 0.03)
    Set dd = swModel.AddDimension2(vPt(0), vPt(1), vPt(2))
    If dd Is Nothing Then
        sFalla = sFalla & " cota largo guía;"
    Else
        Set dLg = dd.GetDimension2(0)
        dLg.SetSystemValue3 lg, swSetValue_InAllConfigurations, Nothing
    End If

    swModel.SetPickMode                       ' salir del comando de cota
    swModel.ClearSelection2 True
    st = swModel.SketchManager.ActiveSketch.GetConstrainedStatus
    Err.Clear
    On Error GoTo 0
    swApp.SetUserPreferenceToggle swInputDimValOnCreate, prefDim

    Select Case st
        Case 3: Restringir = "totalmente definido"
        Case 2: Restringir = "SIN DEFINIR del todo"
        Case 4: Restringir = "SOBREDEFINIDO"
        Case Else: Restringir = "estado " & st
    End Select
    If sFalla <> "" Then Restringir = Restringir & " (falló:" & sFalla & ")"
End Function

' Arista de un extremo de la cara (transversal a u) más cercana al punto dado
Function AristaExtremo(ByVal vE As Variant, u() As Double, ByVal pt As Variant) As SldWorks.Edge
    Dim i As Long, ed As SldWorks.Edge, sv As SldWorks.Vertex, ev As SldWorks.Vertex
    Dim a1 As Variant, a2 As Variant, L As Double, du As Double, uMed As Double, uPt As Double, dMin As Double
    uPt = pt(0) * u(0) + pt(1) * u(1) + pt(2) * u(2)
    dMin = 1E+30
    For i = 0 To UBound(vE)
        Set ed = vE(i)
        Set sv = ed.GetStartVertex: Set ev = ed.GetEndVertex
        If Not sv Is Nothing And Not ev Is Nothing Then
            a1 = sv.GetPoint: a2 = ev.GetPoint
            L = Sqr((a2(0) - a1(0)) ^ 2 + (a2(1) - a1(1)) ^ 2 + (a2(2) - a1(2)) ^ 2)
            du = Abs((a2(0) - a1(0)) * u(0) + (a2(1) - a1(1)) * u(1) + (a2(2) - a1(2)) * u(2))
            If L > 0 And du < 0.5 * L Then              ' transversal (no es una arista larga)
                uMed = ((a1(0) + a2(0)) * u(0) + (a1(1) + a2(1)) * u(1) + (a1(2) + a2(2)) * u(2)) / 2
                If Abs(uMed - uPt) < dMin Then dMin = Abs(uMed - uPt): Set AristaExtremo = ed
            End If
        End If
    Next i
End Function

' Punto del croquis (x, y) -> coordenadas del modelo
Function SkAModelo(ByVal x As Double, ByVal y As Double) As Variant
    Dim d(2) As Double, mp As SldWorks.MathPoint
    d(0) = x: d(1) = y: d(2) = 0
    Set mp = gMU.CreatePoint(d)
    Set mp = mp.MultiplyTransform(gXfInv)
    SkAModelo = mp.ArrayData
End Function

Function Redondear(ByVal x As Double) As Double
    Dim paso As Double
    paso = REDONDEO_MM / 1000
    If paso <= 0 Then Redondear = x: Exit Function
    Redondear = Round(x / paso, 0) * paso
End Function

' True si el grabado quedó en una cara interna: el piso de las letras (cara plana más grande
' del corte) mira hacia el centro de gravedad del cuerpo.
Function GrabadoInterno(ByVal fG As SldWorks.Feature) As Boolean
    Dim vF As Variant, i As Long, fc As SldWorks.Face2, s As SldWorks.Surface, fMx As SldWorks.Face2, aMx As Double
    Dim vB As Variant, swPart As SldWorks.PartDoc, mp As Variant, vN As Variant, pp As Variant
    vF = fG.GetFaces
    If IsEmpty(vF) Then Exit Function
    For i = 0 To UBound(vF)
        Set fc = vF(i): Set s = fc.GetSurface
        If s.IsPlane Then
            If fc.GetArea > aMx Then aMx = fc.GetArea: Set fMx = fc
        End If
    Next i
    If fMx Is Nothing Then Exit Function
    Set swPart = swModel
    vB = swPart.GetBodies2(swSolidBody, True)
    If IsEmpty(vB) Then Exit Function
    mp = vB(0).GetMassProperties(1)
    Set s = fMx.GetSurface
    vN = fMx.Normal: pp = s.PlaneParams
    GrabadoInterno = ((pp(3) - mp(0)) * vN(0) + (pp(4) - mp(1)) * vN(1) + (pp(5) - mp(2)) * vN(2) < 0)
End Function
```

## 12_HolguraIndents.bas

```vba
' ============================================================================
' 12 - CAMBIAR LA HOLGURA (CLEARANCE) DE TODOS LOS INDENT EXISTENTES
' ----------------------------------------------------------------------------
' Recorre todo el árbol de la pieza activa (también dentro de carpetas) y a cada
' feature Indent le pone la holgura HOLGURA_MM, sin tocar nada más.
' Trabaja solo sobre documentos YA abiertos: la pieza activa, o todas las
' piezas abiertas si TODOS_ABIERTOS = True. No abre ni cierra archivos.
' No guarda: revisar y guardar a mano.
' Log: log_holgura_indents.txt junto a la pieza.
' Uso: abrir el maestro (o la pieza), guardar una copia y correr.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const HOLGURA_MM As Double = 1             ' holgura nueva
Const TODOS_ABIERTOS As Boolean = False    ' True = todas las piezas abiertas; False = solo la activa
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swModel As SldWorks.ModelDoc2
Dim colInd As Collection
Dim sLog As String

Sub main()
    Set swApp = Application.SldWorks
    Dim swAct As SldWorks.ModelDoc2
    Set swAct = swApp.ActiveDoc
    If swAct Is Nothing Then MsgBox "Abrí la pieza primero.": Exit Sub

    Dim docs As New Collection, md As SldWorks.ModelDoc2, i As Long
    If TODOS_ABIERTOS Then
        Set md = swApp.GetFirstDocument
        Do While Not md Is Nothing
            If md.GetType = swDocPART And md.Visible Then docs.Add md
            Set md = md.GetNext
        Loop
    Else
        If swAct.GetType <> swDocPART Then MsgBox "El documento activo no es una pieza.": Exit Sub
        docs.Add swAct
    End If

    sLog = "Holgura de Indent -> " & HOLGURA_MM & " mm - " & Now & vbCrLf
    Dim nOk As Long, nIgual As Long, nErr As Long, lE As Long
    For i = 1 To docs.Count
        Set swModel = docs(i)
        swApp.ActivateDoc3 swModel.GetTitle, False, swDontRebuildActiveDoc, lE
        sLog = sLog & vbCrLf & "== " & swModel.GetTitle & vbCrLf
        Procesar nOk, nIgual, nErr
    Next i
    swApp.ActivateDoc3 swAct.GetTitle, False, swDontRebuildActiveDoc, lE

    sLog = sLog & vbCrLf & "Cambiados: " & nOk & "   Ya estaban en " & HOLGURA_MM & " mm: " & nIgual & "   Error: " & nErr
    GuardarLog swAct
    MsgBox "Terminado." & vbCrLf & "Indent cambiados: " & nOk & vbCrLf & _
           "Ya estaban en " & HOLGURA_MM & " mm: " & nIgual & vbCrLf & "Con error: " & nErr & vbCrLf & vbCrLf & _
           "La pieza NO se guardó. Detalle en log_holgura_indents.txt", vbInformation, "Holgura de Indent"
End Sub

Sub Procesar(nOk As Long, nIgual As Long, nErr As Long)
    Set colInd = New Collection
    Juntar swModel.FirstFeature, True
    If colInd.Count = 0 Then sLog = sLog & "  (no tiene Indent)" & vbCrLf: Exit Sub

    Dim i As Long, f As SldWorks.Feature, dat As Object, hAnt As Double, ok As Boolean
    Dim fm As SldWorks.FeatureManager
    Set fm = swModel.FeatureManager
    fm.EnableFeatureTree = False
    For i = 1 To colInd.Count
        Set f = colInd(i)
        ok = False
        On Error Resume Next
        Set dat = f.GetDefinition
        If Not dat Is Nothing Then
            hAnt = dat.Clearance
            If Abs(hAnt - HOLGURA_MM / 1000) < 0.0000001 Then
                nIgual = nIgual + 1
                sLog = sLog & "  [=]  " & f.Name & vbCrLf
                Set dat = Nothing
                GoTo Siguiente
            End If
            dat.AccessSelections swModel, Nothing      ' algunas versiones lo piden antes de modificar
            Err.Clear
            dat.Clearance = HOLGURA_MM / 1000
            ok = f.ModifyDefinition(dat, swModel, Nothing)
            If Not ok Then dat.ReleaseSelectionAccess
        End If
        If ok Then
            nOk = nOk + 1
            sLog = sLog & "  [OK] " & f.Name & ": " & Format(hAnt * 1000, "0.0#") & " -> " & HOLGURA_MM & " mm" & vbCrLf
        Else
            nErr = nErr + 1
            sLog = sLog & "  [ERROR] " & f.Name & IIf(Err.Number <> 0, " (" & Err.Description & ")", "") & vbCrLf
        End If
Siguiente:
        Err.Clear
        On Error GoTo 0
        Set dat = Nothing
    Next i
    fm.EnableFeatureTree = True
    swModel.ClearSelection2 True
    swModel.ForceRebuild3 False
End Sub

' Junta todos los Indent del árbol (también los que están dentro de carpetas)
Sub Juntar(ByVal f As SldWorks.Feature, ByVal nivelSuperior As Boolean)
    Dim sb As SldWorks.Feature
    Do While Not f Is Nothing
        If InStr(LCase(f.GetTypeName2), "indent") > 0 Or LCase(f.GetTypeName2) = "punch" Then   ' en SW 2025 el Indent es tipo "Punch"
            On Error Resume Next
            colInd.Add f, CStr(f.GetID)
            On Error GoTo 0
        End If
        Set sb = f.GetFirstSubFeature
        If Not sb Is Nothing Then Juntar sb, False
        If nivelSuperior Then
            Set f = f.GetNextFeature
        Else
            Set f = f.GetNextSubFeature
        End If
    Loop
End Sub

Sub GuardarLog(ByVal md As SldWorks.ModelDoc2)
    Dim p As String, ff As Integer
    p = md.GetPathName
    If p = "" Then p = Environ("TEMP") & "\x" Else p = Left(p, InStrRev(p, "\"))
    If Right(p, 2) = "\x" Then p = Left(p, Len(p) - 1)
    ff = FreeFile
    Open p & "log_holgura_indents.txt" For Output As #ff
    Print #ff, sLog
    Close #ff
End Sub
```

## 13_IndentsCompleto.bas

```vba
' ============================================================================
' 13 - INDENT COMPLETO: HOLGURA, FALTANTES Y CARPETA
' ----------------------------------------------------------------------------
' En la pieza activa (maestro):
'   1) A todos los Indent existentes les pone la holgura HOLGURA_MM.
'   2) Busca los miembros que todavía chocan con gussets o bridas (los que ya
'      tienen Indent no chocan: el corte sacó el material) y les crea el Indent
'      que falta, con la misma holgura. Un Indent por miembro.
'   3) Junta todos los Indent en la carpeta CARPETA del árbol. Si la carpeta no
'      existe, primero lleva los Indent al final del árbol (uno detrás del otro)
'      y crea la carpeta con todos. Si ya existe, mete adentro los que falten.
' Pide confirmación antes de crear y antes de mover. No guarda.
' Solo trabaja en el documento activo (no abre ni cierra archivos).
' Log: log_indents.txt junto a la pieza.
' OJO: mover los Indent al final cambia el orden del árbol. Si algún feature
' posterior usa caras de las ranuras, revisarlo después del rebuild.
' Uso: guardar una copia, abrir el maestro y correr.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const HOLGURA_MM As Double = 1             ' holgura de todos los Indent
Const THICK As Double = 0.01               ' m (valor de la grabación; con corte no influye)
Const MIN_VOL As Double = 0.000000001      ' m3 (1 mm3) volumen común mínimo para considerar choque
' Miembros (perfiles): cuerpos de carpetas de cut list con propiedad LENGTH (los
' gussets y bridas no la tienen). Si un cuerpo no está en ninguna carpeta, se usa
' MEMBER_PATTERNS sobre su nombre como respaldo.
Const MEMBER_PATTERNS As String = "Corner Management*|Intersect*|Structure System*|Member*|Trim*"
Const CARPETA As String = "Indents"        ' nombre de la carpeta del árbol
Const CREAR_FALTANTES As Boolean = True
Const JUNTAR_EN_CARPETA As Boolean = True
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swModel As SldWorks.ModelDoc2
Dim swPart As SldWorks.PartDoc
Dim colInd As Collection
Dim logTxt As String
Dim gDiag As String                         ' diagnóstico de la última selección
Dim dicMiembro As Object                    ' nombre de cuerpo -> True (perfil) / False (chapa)

Sub main()
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "Abrí la pieza primero.": Exit Sub
    If swModel.GetType <> swDocPART Then MsgBox "El documento activo debe ser una pieza.": Exit Sub
    Set swPart = swModel
    logTxt = "Indents - " & swModel.GetTitle & " - " & Now & vbCrLf

    Dim fm As SldWorks.FeatureManager, mv As SldWorks.ModelView
    Set fm = swModel.FeatureManager
    Set mv = swModel.ActiveView

    ' ---------- 1. Holgura de los existentes ----------
    Dim nCamb As Long, nIgual As Long, nErrH As Long
    Lg "== 1. Holgura de los Indent existentes -> " & HOLGURA_MM & " mm"
    ActualizarHolguras nCamb, nIgual, nErrH
    Lg "Cambiados: " & nCamb & "   Ya estaban: " & nIgual & "   Error: " & nErrH

    ' ---------- 2. Indent faltantes ----------
    Dim nNuevos As Long, nFall As Long
    If CREAR_FALTANTES Then
        Lg vbCrLf & "== 2. Miembros que todavía chocan"
        Dim vBodies As Variant, i As Long, b As SldWorks.Body2
        Dim toolB As New Collection, memB As New Collection, toolK As New Collection, memK As New Collection
        Dim dicOcc As Object, sK As String
        Set dicOcc = CreateObject("Scripting.Dictionary")
        ClasificarPorCutList
        vBodies = swPart.GetBodies2(swSolidBody, True)
        If Not IsEmpty(vBodies) Then
            For i = 0 To UBound(vBodies)
                Set b = vBodies(i)
                ' clave = nombre|n° de aparición (hay cuerpos con el mismo nombre)
                dicOcc(b.Name) = dicOcc(b.Name) + 1
                sK = b.Name & "|" & dicOcc(b.Name)
                If IsMember(b.Name) Then
                    memB.Add b: memK.Add sK
                Else
                    toolB.Add b: toolK.Add sK
                End If
            Next i
        End If
        Lg "Miembros: " & memB.Count & "   Gussets/bridas: " & toolB.Count

        ' Se trabaja con los cuerpos (no con los nombres: hay cuerpos con el mismo nombre)
        Dim pairs As New Collection, mb As SldWorks.Body2, tb As SldWorks.Body2, hits As Collection
        Dim nPairs As Long, vol As Double, sHits As String, k As Long, j As Long
        For i = 1 To memB.Count
            Set mb = memB(i)
            Set hits = New Collection: sHits = ""
            For j = 1 To toolB.Count
                Set tb = toolB(j)
                vol = VolComun(mb, tb)
                If vol > MIN_VOL Then
                    hits.Add toolK(j)
                    sHits = sHits & tb.Name & " (" & Format(vol * 1000000000#, "0") & " mm3); "
                End If
            Next j
            If hits.Count > 0 Then
                pairs.Add Array(memK(i), hits)
                nPairs = nPairs + hits.Count
                Lg "  " & mb.Name & "  <-  " & sHits
            End If
        Next i
        Lg "Miembros sin Indent: " & pairs.Count & "   Pares: " & nPairs

        If pairs.Count > 0 Then
            If MsgBox("Holgura actualizada en " & nCamb & " Indent (" & nIgual & " ya estaban en " & HOLGURA_MM & " mm)." & vbCrLf & vbCrLf & _
                      "Faltan Indent en " & pairs.Count & " miembros (" & nPairs & " choques con gussets/bridas)." & vbCrLf & _
                      "La lista con el volumen de cada choque queda en el log." & vbCrLf & vbCrLf & _
                      "¿Crearlos con " & HOLGURA_MM & " mm de holgura?", vbYesNo + vbQuestion, "Indents") = vbYes Then
                fm.EnableFeatureTree = False
                If Not mv Is Nothing Then mv.EnableGraphicsUpdate = False
                Dim p As Variant, f As SldWorks.Feature, cHits As Collection, sNom As String
                For Each p In pairs
                    Set cHits = p(1)
                    sNom = Left(p(0), InStrRev(p(0), "|") - 1)
                    Set f = MakeIndent(CStr(p(0)), cHits)
                    If f Is Nothing Then
                        nFall = nFall + 1
                        Lg "  FALLÓ: " & sNom
                    Else
                        nNuevos = nNuevos + 1
                        On Error Resume Next
                        f.Name = "Indent - " & Left(sNom, 40)
                        On Error GoTo 0
                    End If
                Next p
                fm.EnableFeatureTree = True
                If Not mv Is Nothing Then mv.EnableGraphicsUpdate = True
                swModel.ClearSelection2 True
                swModel.ForceRebuild3 False
            End If
        End If
        Lg "Indent nuevos: " & nNuevos & "   Fallidos: " & nFall
    End If

    ' ---------- 3. Carpeta ----------
    Dim sCarp As String
    If JUNTAR_EN_CARPETA Then
        Lg vbCrLf & "== 3. Carpeta """ & CARPETA & """"
        sCarp = JuntarEnCarpeta()
        Lg sCarp
    End If

    swModel.ClearSelection2 True
    swModel.ForceRebuild3 False
    SaveLog
    MsgBox "Terminado." & vbCrLf & vbCrLf & _
           "Holgura " & HOLGURA_MM & " mm: " & nCamb & " cambiados, " & nIgual & " ya estaban, " & nErrH & " con error." & vbCrLf & _
           "Indent nuevos: " & nNuevos & "   Fallidos: " & nFall & vbCrLf & _
           "Carpeta: " & sCarp & vbCrLf & vbCrLf & _
           "La pieza NO se guardó. Detalle en log_indents.txt", vbInformation, "Indents"
End Sub

' ---------- 1. Holgura ----------
Sub ActualizarHolguras(nOk As Long, nIgual As Long, nErr As Long)
    Set colInd = New Collection
    Juntar swModel.FirstFeature, True
    If colInd.Count = 0 Then Lg "  (no hay Indent)": Exit Sub
    Dim i As Long, f As SldWorks.Feature, dat As Object, hAnt As Double, ok As Boolean
    swModel.FeatureManager.EnableFeatureTree = False
    For i = 1 To colInd.Count
        Set f = colInd(i)
        ok = False
        On Error Resume Next
        Set dat = f.GetDefinition
        If Not dat Is Nothing Then
            hAnt = dat.Clearance
            If Abs(hAnt - HOLGURA_MM / 1000) < 0.0000001 Then
                nIgual = nIgual + 1
                Lg "  [=]  " & f.Name
                GoTo Siguiente
            End If
            dat.AccessSelections swModel, Nothing
            Err.Clear
            dat.Clearance = HOLGURA_MM / 1000
            ok = f.ModifyDefinition(dat, swModel, Nothing)
            If Not ok Then dat.ReleaseSelectionAccess
        End If
        If ok Then
            nOk = nOk + 1
            Lg "  [OK] " & f.Name & ": " & Format(hAnt * 1000, "0.0#") & " -> " & HOLGURA_MM & " mm"
        Else
            nErr = nErr + 1
            Lg "  [ERROR] " & f.Name & " (definición: " & IIf(dat Is Nothing, "Nothing", TypeName(dat)) & IIf(Err.Number <> 0, "; " & Err.Description, "") & ")"
        End If
Siguiente:
        Err.Clear
        On Error GoTo 0
        Set dat = Nothing
    Next i
    swModel.FeatureManager.EnableFeatureTree = True
    swModel.ClearSelection2 True
    swModel.ForceRebuild3 False
End Sub

' Junta todos los Indent del árbol (también los que están dentro de carpetas), en orden
Sub Juntar(ByVal f As SldWorks.Feature, ByVal nivelSuperior As Boolean)
    Dim sb As SldWorks.Feature
    Do While Not f Is Nothing
        If EsIndent(f) Then
            On Error Resume Next
            colInd.Add f, CStr(f.GetID)
            On Error GoTo 0
        End If
        Set sb = f.GetFirstSubFeature
        If Not sb Is Nothing Then Juntar sb, False
        If nivelSuperior Then
            Set f = f.GetNextFeature
        Else
            Set f = f.GetNextSubFeature
        End If
    Loop
End Sub

' ---------- 3. Carpeta ----------
Function JuntarEnCarpeta() As String
    Dim i As Long, f As SldWorks.Feature, ext As SldWorks.ModelDocExtension, nMov As Long, nNo As Long
    Set ext = swModel.Extension
    Set colInd = New Collection
    Juntar swModel.FirstFeature, True
    If colInd.Count = 0 Then JuntarEnCarpeta = "no hay Indent": Exit Function

    Dim fC As SldWorks.Feature
    Set fC = swModel.FeatureByName(CARPETA)
    If Not fC Is Nothing Then
        If fC.GetTypeName2 <> "FtrFolder" Then JuntarEnCarpeta = "ya existe un feature """ & CARPETA & """ que no es carpeta": Exit Function
    End If

    If MsgBox("Se van a juntar " & colInd.Count & " Indent en la carpeta """ & CARPETA & """." & vbCrLf & _
              IIf(fC Is Nothing, "Para eso se mueven al final del árbol (uno detrás del otro).", "Se mueven adentro de la carpeta existente.") & vbCrLf & _
              "¿Seguir?", vbYesNo + vbQuestion, "Indents") <> vbYes Then
        JuntarEnCarpeta = "no se movió (cancelado)": Exit Function
    End If

    If Not fC Is Nothing Then
        ' La carpeta ya existe: meter los que estén afuera
        For i = 1 To colInd.Count
            Set f = colInd(i)
            If Not EnCarpeta(f, fC) Then
                If ext.ReorderFeature(f.Name, CARPETA, swMoveToFolder) Then
                    nMov = nMov + 1
                Else
                    nNo = nNo + 1: Lg "  no se pudo mover a la carpeta: " & f.Name
                End If
            End If
        Next i
        JuntarEnCarpeta = nMov & " movidos a la carpeta existente" & IIf(nNo > 0, ", " & nNo & " no se pudieron mover", "")
        Exit Function
    End If

    ' La carpeta no existe: llevar todos al final, contiguos, y crearla
    Dim sUlt As String
    sUlt = UltimoFeature()
    For i = 1 To colInd.Count
        Set f = colInd(i)
        If f.Name <> sUlt Then
            If ext.ReorderFeature(f.Name, sUlt, swMoveAfter) Then
                nMov = nMov + 1
                sUlt = f.Name
            Else
                nNo = nNo + 1: Lg "  no se pudo mover al final: " & f.Name
            End If
        End If
    Next i
    swModel.ForceRebuild3 False

    swModel.ClearSelection2 True
    Dim nSel As Long
    For i = 1 To colInd.Count
        Set f = colInd(i)
        If f.Select2(True, 0) Then nSel = nSel + 1
    Next i
    Set fC = swModel.FeatureManager.InsertFeatureTreeFolder2(swFeatureTreeFolder_Containing)
    swModel.ClearSelection2 True
    If fC Is Nothing Then
        JuntarEnCarpeta = "se movieron " & nMov & " al final pero no se pudo crear la carpeta" & IIf(nNo > 0, " (" & nNo & " no se pudieron mover y cortan el grupo)", "")
    Else
        fC.Name = CARPETA
        JuntarEnCarpeta = "creada con " & nSel & " Indent" & IIf(nNo > 0, " (" & nNo & " no se pudieron mover)", "")
    End If
End Function

' Último feature del árbol (nivel superior)
Function UltimoFeature() As String
    Dim f As SldWorks.Feature
    Set f = swModel.FirstFeature
    Do While Not f Is Nothing
        UltimoFeature = f.Name
        Set f = f.GetNextFeature
    Loop
End Function

' ¿El feature está dentro de la carpeta?
Function EnCarpeta(ByVal f As SldWorks.Feature, ByVal fC As SldWorks.Feature) As Boolean
    Dim fld As SldWorks.FeatureFolder, v As Variant, i As Long
    Set fld = fC.GetSpecificFeature2
    If fld Is Nothing Then Exit Function
    v = fld.GetFeatures
    If IsEmpty(v) Then Exit Function
    For i = 0 To UBound(v)
        If v(i).Name = f.Name Then EnCarpeta = True: Exit Function
    Next i
End Function

' Crea el Indent de un miembro con sus gussets (prueba 3 formas de selección).
' Igual que la 09: los cuerpos se buscan de nuevo en cada intento (después de cada
' Indent los cuerpos se regeneran y las referencias viejas dejan de servir).
Function MakeIndent(ByVal memKey As String, ByVal tools As Collection) As SldWorks.Feature
    Dim attempt As Integer, f As SldWorks.Feature
    For attempt = 1 To 4
        If SelectForIndent(memKey, tools, attempt) Then
            Set f = swModel.FeatureManager.InsertIndent(THICK, HOLGURA_MM / 1000, False, True, True, False)
            If Not f Is Nothing Then
                Lg "  OK (" & attempt & "): " & memKey
                Set MakeIndent = f
                Exit Function
            End If
        Else
            Lg "  (" & memKey & ", intento " & attempt & ": no se pudo seleccionar -> " & gDiag & ")"
        End If
    Next attempt
    swModel.ClearSelection2 True
End Function

' Selección según la grabación de SW 2025 (Indent con corte), igual que la 09:
'   cuerpo destino (miembro) -> SOLIDBODY con mark 1
'   región del cuerpo herramienta (gusset) -> CARA del gusset con mark 4
' attempt 1: todas las caras de cada gusset / 2: una sola cara / 3: el cuerpo con mark 4
Function SelectForIndent(ByVal memKey As String, ByVal tools As Collection, ByVal attempt As Integer) As Boolean
    Dim sm As SldWorks.SelectionMgr: Set sm = swModel.SelectionManager
    Dim sd As SldWorks.SelectData: Set sd = sm.CreateSelectData
    Dim mb As SldWorks.Body2, tb As SldWorks.Body2, t As Variant
    Dim fc As SldWorks.Face2, ent As SldWorks.Entity, nT As Long, nNo As Long
    Dim fT As SldWorks.Feature, vFc As Variant, i As Long, sNomT As String
    swModel.ClearSelection2 True
    gDiag = ""
    Set mb = CuerpoPorClave(memKey)
    If mb Is Nothing Then gDiag = "no se encontró el cuerpo del miembro": Exit Function
    sd.Mark = 1
    If Not mb.Select2(False, sd) Then gDiag = "el cuerpo del miembro no se deja seleccionar": Exit Function
    sd.Mark = 4
    For Each t In tools
        sNomT = Left(CStr(t), InStrRev(CStr(t), "|") - 1)
        Set tb = CuerpoPorClave(CStr(t))
        If tb Is Nothing Then
            nNo = nNo + 1
        Else
            Select Case attempt
                Case 1
                    Set fc = tb.GetFirstFace
                    Do While Not fc Is Nothing
                        Set ent = fc
                        If ent.Select4(True, sd) Then nT = nT + 1
                        Set fc = fc.GetNextFace
                    Loop
                Case 2
                    Set fc = tb.GetFirstFace
                    If Not fc Is Nothing Then
                        Set ent = fc
                        If ent.Select4(True, sd) Then nT = nT + 1
                    End If
                Case 3
                    If tb.Select2(True, sd) Then nT = nT + 1
                Case 4
                    ' caras tomadas del FEATURE (connection element) con el mismo nombre que el cuerpo
                    Set fT = swModel.FeatureByName(sNomT)
                    If Not fT Is Nothing Then
                        vFc = fT.GetFaces
                        If Not IsEmpty(vFc) Then
                            For i = 0 To UBound(vFc)
                                Set ent = vFc(i)
                                If ent.Select4(True, sd) Then nT = nT + 1
                            Next i
                        End If
                    End If
            End Select
        End If
    Next t
    gDiag = "miembro OK, caras/cuerpos de herramienta seleccionados: " & nT & IIf(nNo > 0, ", herramientas no encontradas: " & nNo, "")
    SelectForIndent = (sm.GetSelectedObjectCount2(-1) >= 2)
End Function

' Cuerpo visible por clave "nombre|n° de aparición" (buscado de nuevo cada vez)
Function CuerpoPorClave(ByVal clave As String) As SldWorks.Body2
    Dim vB As Variant, i As Long, nm As String, n As Long, c As Long, p As Long
    p = InStrRev(clave, "|")
    nm = Left(clave, p - 1): n = CLng(Mid(clave, p + 1))
    vB = swPart.GetBodies2(swSolidBody, True)
    If IsEmpty(vB) Then Exit Function
    For i = 0 To UBound(vB)
        If vB(i).Name = nm Then
            c = c + 1
            If c = n Then Set CuerpoPorClave = vB(i): Exit Function
        End If
    Next i
End Function

' Volumen común entre dos cuerpos (m3), con prefiltro de cajas
Function VolComun(ByVal a As SldWorks.Body2, ByVal b As SldWorks.Body2) As Double
    If a Is Nothing Or b Is Nothing Then Exit Function
    Dim ba As Variant, bb As Variant, k As Integer
    ba = a.GetBodyBox: bb = b.GetBodyBox
    For k = 0 To 2
        If ba(k) > bb(k + 3) Or bb(k) > ba(k + 3) Then Exit Function
    Next k
    Dim ca As SldWorks.Body2, cb As SldWorks.Body2, res As Variant, errCode As Long, r As Variant, mp As Variant
    Set ca = a.Copy: Set cb = b.Copy
    res = ca.Operations2(swBodyOperationType_e.SWBODYINTERSECT, cb, errCode)
    If IsEmpty(res) Then Exit Function
    For Each r In res
        mp = r.GetMassProperties(1#)
        If Not IsEmpty(mp) Then VolComun = VolComun + mp(3)
    Next r
End Function

' Choque = volumen común > MIN_VOL (con prefiltro de cajas)
Function Collide(ByVal a As SldWorks.Body2, ByVal b As SldWorks.Body2) As Boolean
    If a Is Nothing Or b Is Nothing Then Exit Function
    Dim ba As Variant, bb As Variant, k As Integer
    ba = a.GetBodyBox: bb = b.GetBodyBox
    For k = 0 To 2
        If ba(k) > bb(k + 3) + HOLGURA_MM / 1000 Or bb(k) > ba(k + 3) + HOLGURA_MM / 1000 Then Exit Function
    Next k
    Dim ca As SldWorks.Body2, cb As SldWorks.Body2, res As Variant, errCode As Long, r As Variant
    Set ca = a.Copy: Set cb = b.Copy
    res = ca.Operations2(swBodyOperationType_e.SWBODYINTERSECT, cb, errCode)
    If IsEmpty(res) Then Exit Function
    Dim v As Double, mp As Variant
    For Each r In res
        mp = r.GetMassProperties(1#)
        If Not IsEmpty(mp) Then v = v + mp(3)
    Next r
    Collide = (v > MIN_VOL)
End Function

Function GetBody(ByVal nm As String) As SldWorks.Body2
    Dim vB As Variant, i As Long
    vB = swPart.GetBodies2(swSolidBody, False)
    If IsEmpty(vB) Then Exit Function
    For i = 0 To UBound(vB)
        If vB(i).Name = nm Then Set GetBody = vB(i): Exit Function
    Next i
End Function

Function SelectedBodyNames() As Collection
    Dim c As New Collection, sm As SldWorks.SelectionMgr, i As Long, o As Object
    Set sm = swModel.SelectionManager
    For i = 1 To sm.GetSelectedObjectCount2(-1)
        If sm.GetSelectedObjectType3(i, -1) = swSelSOLIDBODIES Then
            Set o = sm.GetSelectedObject6(i, -1)
            c.Add o.Name
        End If
    Next i
    Set SelectedBodyNames = c
End Function

Function IsMember(ByVal nm As String) As Boolean
    If Not dicMiembro Is Nothing Then
        If dicMiembro.Exists(nm) Then IsMember = dicMiembro(nm): Exit Function
    End If
    Dim pats As Variant, k As Integer
    pats = Split(MEMBER_PATTERNS, "|")
    For k = 0 To UBound(pats)
        If nm Like pats(k) Then IsMember = True: Exit Function
    Next k
End Function

Function InColl(c As Collection, s As String) As Boolean
    Dim x As Variant
    For Each x In c
        If x = s Then InColl = True: Exit Function
    Next x
End Function

Function JoinColl(c As Collection) As String
    Dim x As Variant, s As String
    For Each x In c
        s = s & x & "; "
    Next x
    JoinColl = s
End Function

Sub Lg(ByVal s As String)
    logTxt = logTxt & s & vbCrLf
End Sub

Sub SaveLog()
    Dim pth As String, ff As Integer
    pth = swModel.GetPathName
    If pth = "" Then pth = Environ("TEMP") & "\" Else pth = Left(pth, InStrRev(pth, "\"))
    ff = FreeFile
    Open pth & "log_indents.txt" For Output As #ff
    Print #ff, logTxt
    Close #ff
End Sub

' ¿Es un Indent? Por tipo, o por el tipo de su definición (IIndentFeatureData)
Function EsIndent(ByVal f As SldWorks.Feature) As Boolean
    Dim t As String, d As Object
    t = LCase(f.GetTypeName2)
    If InStr(t, "indent") > 0 Or t = "punch" Then EsIndent = True: Exit Function     ' en SW 2025 el Indent es tipo "Punch"
    If t = "ftrfolder" Or t = "cutlistfolder" Or t = "solidbodyfolder" Then Exit Function
    If InStr(LCase(f.Name), "indent") = 0 And InStr(LCase(f.Name), "hendidura") = 0 Then Exit Function
    On Error Resume Next
    Set d = f.GetDefinition
    If Not d Is Nothing Then EsIndent = (InStr(LCase(TypeName(d)), "indent") > 0)
    Err.Clear
    On Error GoTo 0
    If Not EsIndent Then Lg "  (aviso: """ & f.Name & """ tiene tipo " & f.GetTypeName2 & " y no se reconoció como Indent)"
End Function

' Perfil = cuerpo dentro de una carpeta de cut list con LENGTH > 0
Sub ClasificarPorCutList()
    Set dicMiembro = CreateObject("Scripting.Dictionary")
    Dim f As SldWorks.Feature, bf As SldWorks.BodyFolder, vB As Variant, i As Long
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, esPerfil As Boolean
    Dim nP As Long, nC As Long
    Set f = swModel.FirstFeature
    Do While Not f Is Nothing
        If f.GetTypeName2 = "SolidBodyFolder" Then
            Set bf = f.GetSpecificFeature2
            bf.UpdateCutList
        End If
        Set f = f.GetNextFeature
    Loop
    Set f = swModel.FirstFeature
    Do While Not f Is Nothing
        ClasificarNivel f.GetFirstSubFeature, nP, nC
        Set f = f.GetNextFeature
    Loop
    Lg "Clasificación por cut list: " & nP & " cuerpos de perfiles, " & nC & " de chapas/bridas"
End Sub

Sub ClasificarNivel(ByVal f As SldWorks.Feature, nP As Long, nC As Long)
    Dim bf As SldWorks.BodyFolder, vB As Variant, i As Long, b As SldWorks.Body2
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, esPerfil As Boolean
    Do While Not f Is Nothing
        If f.GetTypeName2 = "CutListFolder" Then
            Set cp = f.CustomPropertyManager
            v = "": r = ""
            cp.Get4 "LENGTH", False, v, r
            esPerfil = (Val(Replace(r, ",", ".")) > 0)
            Set bf = f.GetSpecificFeature2
            vB = bf.GetBodies
            If Not IsEmpty(vB) Then
                For i = 0 To UBound(vB)
                    Set b = vB(i)
                    If Not dicMiembro.Exists(b.Name) Then
                        dicMiembro.Add b.Name, esPerfil
                        If esPerfil Then nP = nP + 1 Else nC = nC + 1
                    End If
                Next i
            End If
        End If
        ClasificarNivel f.GetFirstSubFeature, nP, nC
        Set f = f.GetNextSubFeature
    Loop
End Sub
```

## 14_ActualizarConnectionElements.bas

```vba
' ============================================================================
' 14 - ACTUALIZAR CONNECTION ELEMENTS (el "editar + OK" de cada uno, en lote)
' ----------------------------------------------------------------------------
' Recorre los connection elements de la pieza activa (features tipo
' StockInstanceFeat o con nombre "Connection Element*") y fuerza que cada uno
' se regenere desde su part de origen:
'   METODO 1: GetDefinition + ModifyDefinition (equivale a editar y dar OK)
'   METODO 2: suprimir y volver a activar el feature
'   METODO 3: prueba el 1 y, si falla, el 2
' Al final hace un rebuild forzado. No guarda.
' Solo trabaja en el documento activo (no abre ni cierra archivos).
' Log: log_connection_elements.txt junto a la pieza.
' Uso: guardar una copia, abrir el maestro, probar con SOLO_PRUEBA_N = 1 y
' después correr con 0.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const METODO As Long = 3                  ' 1 = editar+OK, 2 = suprimir/activar, 3 = 1 y si falla 2
Const FILTRO As String = "*"              ' solo los que cumplan este nombre (Like), ej. "*Soldada - B*"
Const SOLO_PRUEBA_N As Long = 1           ' >0 = solo los primeros N (para probar)
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swModel As SldWorks.ModelDoc2
Dim colCE As Collection
Dim logTxt As String

Sub main()
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "Abrí la pieza primero.": Exit Sub
    If swModel.GetType <> swDocPART Then MsgBox "El documento activo debe ser una pieza.": Exit Sub
    logTxt = "Actualizar connection elements - " & swModel.GetTitle & " - " & Now & vbCrLf

    Set colCE = New Collection
    Juntar swModel.FirstFeature, True
    Lg "Connection elements encontrados: " & colCE.Count
    If colCE.Count = 0 Then SaveLog: MsgBox "No se encontraron connection elements.": Exit Sub

    Dim nTot As Long: nTot = colCE.Count
    If SOLO_PRUEBA_N > 0 And SOLO_PRUEBA_N < nTot Then nTot = SOLO_PRUEBA_N
    If MsgBox("Se van a actualizar " & nTot & " connection elements (de " & colCE.Count & ")." & vbCrLf & _
              "¿Seguir?", vbYesNo + vbQuestion, "Connection elements") <> vbYes Then Exit Sub

    Dim i As Long, f As SldWorks.Feature, res As String, nOk As Long, nErr As Long
    For i = 1 To nTot
        Set f = colCE(i)
        res = ""
        If METODO = 1 Or METODO = 3 Then res = PorDefinicion(f)
        If (METODO = 2) Or (METODO = 3 And Left(res, 2) <> "OK") Then
            res = res & IIf(res = "", "", " | ") & PorSupresion(f)
        End If
        If InStr(res, "OK") > 0 Then nOk = nOk + 1 Else nErr = nErr + 1
        Lg "  " & f.Name & " (" & f.GetTypeName2 & "): " & res
        DoEvents
    Next i

    swModel.ClearSelection2 True
    swModel.ForceRebuild3 False
    swModel.GraphicsRedraw2
    Lg "OK: " & nOk & "   Sin actualizar: " & nErr
    SaveLog
    MsgBox "Terminado." & vbCrLf & "Actualizados: " & nOk & "   Sin actualizar: " & nErr & vbCrLf & vbCrLf & _
           "La pieza NO se guardó. Detalle en log_connection_elements.txt", vbInformation, "Connection elements"
End Sub

' Método 1: abrir la definición y volver a aplicarla (como editar + OK)
Function PorDefinicion(ByVal f As SldWorks.Feature) As String
    Dim d As Object, ok As Boolean
    On Error Resume Next
    Set d = f.GetDefinition
    If d Is Nothing Then PorDefinicion = "editar: sin definición accesible": Exit Function
    d.AccessSelections swModel, Nothing
    Err.Clear
    ok = f.ModifyDefinition(d, swModel, Nothing)
    If Err.Number <> 0 Then
        PorDefinicion = "editar: error (" & Err.Description & ", " & TypeName(d) & ")"
    ElseIf ok Then
        PorDefinicion = "OK editar (" & TypeName(d) & ")"
    Else
        d.ReleaseSelectionAccess
        PorDefinicion = "editar: ModifyDefinition devolvió False (" & TypeName(d) & ")"
    End If
    Err.Clear
    On Error GoTo 0
End Function

' Método 2: suprimir y volver a activar
Function PorSupresion(ByVal f As SldWorks.Feature) As String
    Dim a As Boolean, b As Boolean
    On Error Resume Next
    a = f.SetSuppression2(swSuppressFeature, swThisConfiguration, Empty)
    b = f.SetSuppression2(swUnSuppressFeature, swThisConfiguration, Empty)
    If Err.Number <> 0 Then
        PorSupresion = "suprimir: error (" & Err.Description & ")"
    ElseIf a And b Then
        PorSupresion = "OK suprimir/activar"
    Else
        PorSupresion = "suprimir: " & IIf(a, "", "no se suprimió ") & IIf(b, "", "no se reactivó")
    End If
    Err.Clear
    On Error GoTo 0
End Function

Sub Juntar(ByVal f As SldWorks.Feature, ByVal nivelSuperior As Boolean)
    Dim sb As SldWorks.Feature, t As String
    Do While Not f Is Nothing
        t = f.GetTypeName2
        If (t = "StockInstanceFeat" Or f.Name Like "Connection Element*") And f.Name Like FILTRO Then
            If InStr(LCase(t), "folder") = 0 And InStr(LCase(t), "pattern") = 0 Then
                On Error Resume Next
                colCE.Add f, CStr(f.GetID)
                On Error GoTo 0
            End If
        End If
        Set sb = f.GetFirstSubFeature
        If Not sb Is Nothing Then Juntar sb, False
        If nivelSuperior Then
            Set f = f.GetNextFeature
        Else
            Set f = f.GetNextSubFeature
        End If
    Loop
End Sub

Sub Lg(ByVal s As String)
    logTxt = logTxt & s & vbCrLf
End Sub

Sub SaveLog()
    Dim pth As String, ff As Integer
    pth = swModel.GetPathName
    If pth = "" Then pth = Environ("TEMP") & "\" Else pth = Left(pth, InStrRev(pth, "\"))
    ff = FreeFile
    Open pth & "log_connection_elements.txt" For Output As #ff
    Print #ff, logTxt
    Close #ff
End Sub
```

## 15_DiagnosticoRebuild.bas

```vba
' ============================================================================
' 15 - DIAGNÓSTICO DE REBUILD (por qué no se va el ícono de "reconstruir")
' ----------------------------------------------------------------------------
' Sobre el documento activo:
'   1) Estado de rebuild antes, después de un rebuild forzado y después de un
'      segundo rebuild (si vuelve a pedir rebuild, hay algo que se "ensucia"
'      solo: típicamente ecuaciones con SW-Mass o referencias circulares).
'      Distingue si lo que falta reconstruir está ARRIBA de la freeze bar.
'   2) Features con error o aviso (también anidados), suprimidos y congelados.
'   3) Ecuaciones y variables globales: estado, valor y las que usan
'      propiedades de masa (SW-Mass, SW-Volume...) que suelen dejar el ícono.
'   4) Referencias externas: part base (Stock / Insert Part) y su fecha frente
'      a la del maestro, y features con referencias en contexto.
'   5) Tiempo de cada rebuild.
' No guarda nada. El informe se abre en el Bloc de notas.
' Uso: abrir la pieza (o el maestro) y correr.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const HACER_REBUILD As Boolean = True     ' False = solo mira el estado, sin reconstruir
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swModel As SldWorks.ModelDoc2
Dim sOut As String
Dim nErr As Long, nAviso As Long, nSup As Long, nCong As Long, nRefExt As Long

Sub main()
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "Abrí la pieza primero.": Exit Sub

    W "DIAGNÓSTICO DE REBUILD"
    W "Documento: " & swModel.GetPathName
    W "Configuración activa: " & swModel.ConfigurationManager.ActiveConfiguration.Name
    W "Fecha: " & Now
    W String(70, "=")

    ' ---------- 1. Estado de rebuild ----------
    Dim e0 As Long, e1 As Long, e2 As Long, t As Double, t1 As Double, t2 As Double
    W ""
    W "1) ESTADO DE REBUILD"
    e0 = EstadoRebuild()
    W "   Al abrir el diagnóstico: " & TextoEstado(e0) & IIf(swModel.GetSaveFlag, "   (hay cambios sin guardar)", "")
    If HACER_REBUILD Then
        t = Timer: swModel.ForceRebuild3 False: t1 = Timer - t
        e1 = EstadoRebuild()
        W "   Después de un rebuild forzado (" & Format(t1, "0.0") & " s): " & TextoEstado(e1)
        t = Timer: swModel.EditRebuild3: t2 = Timer - t
        e2 = EstadoRebuild()
        W "   Después de un segundo rebuild (" & Format(t2, "0.0") & " s): " & TextoEstado(e2)
    End If

    ' ---------- 2. Features ----------
    W ""
    W "2) FEATURES CON ERROR / AVISO / SUPRIMIDOS / CONGELADOS"
    Recorrer swModel.FirstFeature, "", True
    W "   Errores: " & nErr & "   Avisos: " & nAviso & "   Suprimidos: " & nSup & "   Congelados (freeze bar): " & nCong

    ' ---------- 3. Ecuaciones ----------
    W ""
    W "3) ECUACIONES Y VARIABLES GLOBALES"
    Dim nMasa As Long
    nMasa = Ecuaciones()

    ' ---------- 4. Referencias externas ----------
    W ""
    W "4) REFERENCIAS EXTERNAS"
    Referencias
    W "   Features con referencias externas: " & nRefExt

    ' ---------- Conclusión ----------
    W ""
    W String(70, "=")
    W "CONCLUSIÓN"
    Dim eFin As Long
    eFin = IIf(HACER_REBUILD, e2, e0)
    If eFin = 0 Then
        W " - El modelo queda totalmente reconstruido."
        If e0 <> 0 Then W "   El ícono era de cambios pendientes: con un rebuild (Ctrl+B) y guardar alcanza."
        If swModel.GetSaveFlag Then W " - Quedan cambios sin guardar (el rebuild modificó el modelo): guardá para que no vuelva a aparecer al abrir."
    ElseIf eFin = 2 Then
        W " - Lo que falta reconstruir está ARRIBA de la freeze bar (features congelados)."
        W "   El rebuild normal (Ctrl+B / Ctrl+Q) no reconstruye lo congelado, por eso el ícono no se va."
        W "   Solución: bajá la freeze bar al principio del árbol, Ctrl+Q, guardá y volvé a subirla."
    Else
        W " - Después de dos rebuilds el modelo SIGUE pidiendo rebuild: algo se modifica solo en cada rebuild."
        If nMasa > 0 Then
            W "   Sospechoso principal: " & nMasa & " ecuación(es) que usan propiedades de masa (ver punto 3)."
            W "   La masa se calcula después del rebuild, la ecuación cambia y el modelo vuelve a quedar 'sucio'."
            W "   Solución: sacar la ecuación y vincular la propiedad directo a ""SW-Mass@<archivo>"" con la masa"
            W "   del documento en kg y 1 decimal (Document Properties > Units)."
        End If
        If nErr > 0 Then W "   Hay " & nErr & " feature(s) con error (punto 2): los features con error quedan siempre para reconstruir."
        If nRefExt > 0 Then W "   Revisá las referencias externas (punto 4): una referencia fuera de contexto o un maestro más nuevo"
        If nRefExt > 0 Then W "   también deja el ícono."
        If nMasa = 0 And nErr = 0 And nRefExt = 0 Then W "   No encontré una causa típica: puede ser una referencia circular entre croquis/features."
    End If

    ' ---------- Guardar y mostrar ----------
    Dim sFile As String, f As Integer
    sFile = Environ("TEMP") & "\diagnostico_rebuild.txt"
    f = FreeFile
    Open sFile For Output As #f
    Print #f, sOut
    Close #f
    Shell "notepad.exe """ & sFile & """", vbNormalFocus
End Sub

' 0 = reconstruido, 1 = features sin congelar para reconstruir, 2 = features congelados para reconstruir
Function EstadoRebuild() As Long
    Dim oExt As Object               ' late binding: no falla al compilar si la versión no tiene el método
    On Error Resume Next
    EstadoRebuild = -1
    Set oExt = swModel.Extension
    EstadoRebuild = oExt.NeedsRebuild2
    On Error GoTo 0
End Function

Function TextoEstado(ByVal e As Long) As String
    Select Case e
        Case 0: TextoEstado = "TOTALMENTE RECONSTRUIDO"
        Case 1: TextoEstado = "NECESITA REBUILD (features normales)"
        Case 2: TextoEstado = "NECESITA REBUILD (features CONGELADOS, arriba de la freeze bar)"
        Case Else: TextoEstado = "no se pudo leer (" & e & ")"
    End Select
End Function

Sub Recorrer(ByVal f As SldWorks.Feature, ByVal ruta As String, ByVal nivelSuperior As Boolean)
    Dim sb As SldWorks.Feature, cod As Long, esAviso As Boolean, sup As Variant, cong As Boolean, oF As Object
    Do While Not f Is Nothing
        cod = f.GetErrorCode2(esAviso)
        If cod <> 0 Then
            If esAviso Then nAviso = nAviso + 1 Else nErr = nErr + 1
            W "   " & IIf(esAviso, "[Aviso] ", "[ERROR] ") & ruta & f.Name & "  (tipo " & f.GetTypeName2 & ", código " & cod & ")"
        End If
        If nivelSuperior Then
            sup = f.IsSuppressed2(swThisConfiguration, Empty)
            If Not IsEmpty(sup) Then
                If sup(0) Then nSup = nSup + 1
            End If
            cong = False
            On Error Resume Next
            Set oF = f
            cong = oF.IsFrozen
            On Error GoTo 0
            If cong Then nCong = nCong + 1
        End If
        Set sb = f.GetFirstSubFeature
        If Not sb Is Nothing Then Recorrer sb, ruta & f.Name & " > ", False
        If nivelSuperior Then
            Set f = f.GetNextFeature
        Else
            Set f = f.GetNextSubFeature
        End If
    Loop
End Sub

' Lista las ecuaciones; devuelve cuántas usan propiedades de masa
Function Ecuaciones() As Long
    Dim em As Object, i As Long, s As String, v As Double, st As Long, n As Long
    Set em = swModel.GetEquationMgr
    If em Is Nothing Then W "   (no se pudo leer el administrador de ecuaciones)": Exit Function
    n = em.GetCount
    If n = 0 Then W "   No hay ecuaciones.": Exit Function
    On Error Resume Next
    st = em.Status
    If Err.Number = 0 Then W "   Estado general de las ecuaciones: " & IIf(st = 0, "OK", "CON ERROR (código " & st & ")")
    Err.Clear
    For i = 0 To n - 1
        s = em.Equation(i)
        v = 0: v = em.Value(i)
        W "   " & s & "   = " & v
        If InStr(1, s, "SW-Mass", vbTextCompare) > 0 Or InStr(1, s, "SW-Volume", vbTextCompare) > 0 Or _
           InStr(1, s, "SW-SurfaceArea", vbTextCompare) > 0 Or InStr(1, s, "SW-Density", vbTextCompare) > 0 Then
            Ecuaciones = Ecuaciones + 1
            W "      ^ usa una propiedad de masa: candidata a dejar el ícono de rebuild"
        End If
        Err.Clear
    Next i
    On Error GoTo 0
End Function

Sub Referencias()
    Dim f As SldWorks.Feature, n As Long, t As String, oF As Object
    Dim vMod As Variant, vComp As Variant, vFeat As Variant, vData As Variant, vSt As Variant
    Dim vRef As Variant, vFC As Variant, cfgOpt As Long, j As Long
    Dim sMiArch As String, dMio As Date
    sMiArch = swModel.GetPathName
    If sMiArch <> "" Then
        On Error Resume Next
        dMio = FileDateTime(sMiArch)
        On Error GoTo 0
    End If
    Set f = swModel.FirstFeature
    Do While Not f Is Nothing
        n = 0
        On Error Resume Next
        Set oF = f
        n = oF.ListExternalFileReferencesCount
        On Error GoTo 0
        If n > 0 Then
            nRefExt = nRefExt + 1
            t = f.GetTypeName2
            W "   " & f.Name & " (tipo " & t & "): " & n & " referencia(s)"
            On Error Resume Next
            oF.ListExternalFileReferences2 vMod, vComp, vFeat, vData, vSt, vRef, vFC, cfgOpt
            If Err.Number = 0 And IsArray(vMod) Then
                For j = 0 To UBound(vMod)
                    W "      -> " & vMod(j) & "   (estado " & vSt(j) & IIf(CStr(vFeat(j)) <> "", ", feature " & vFeat(j), "") & ")"
                    InformarFecha CStr(vMod(j)), dMio
                Next j
            End If
            Err.Clear
            On Error GoTo 0
        End If
        Set f = f.GetNextFeature
    Loop
End Sub

Sub InformarFecha(ByVal sRef As String, ByVal dMio As Date)
    Dim dRef As Date
    If sRef = "" Or dMio = 0 Then Exit Sub
    On Error Resume Next
    dRef = FileDateTime(sRef)
    If Err.Number <> 0 Then
        W "         el archivo referenciado NO se encuentra en esa ruta"
    ElseIf dRef > dMio Then
        W "         el archivo referenciado es MÁS NUEVO que este (" & dRef & " vs " & dMio & "): esta pieza queda desactualizada hasta reconstruir y guardar"
    End If
    Err.Clear
    On Error GoTo 0
End Sub

Sub W(ByVal s As String)
    sOut = sOut & s & vbCrLf
End Sub
```

## 16_PropiedadesEnsamble.bas

```vba
' ============================================================================
' 16 - PROPIEDADES DEL ENSAMBLE MAESTRO PARA EL RÓTULO
' ----------------------------------------------------------------------------
' Carga en el documento activo (ensamble final) las mismas propiedades que
' usan las piezas en el rótulo, como propiedades del ARCHIVO (pestaña Custom):
' Description, Código, Project, SubAssembly, Material, Operación Manuf,
' Finish, Quant, QuantxProject, QuantxSubassembly, Weight (vinculado a la masa
' del ensamble), DrawnBy, DrawnDate, Revision, CheckedBy, CheckedDate.
' Revision / Finish / CheckedBy / CheckedDate solo se cargan si están vacías.
' No guarda: revisar en File > Properties y guardar.
' Uso: abrir el ensamble maestro, ajustar los valores de abajo y correr.
' ============================================================================
Option Explicit

' ================== VALORES ==================
Const DESCRIPCION As String = "Medio Scrapper - Conjunto general"
Const CODIGO As String = "10.03.01"
Const PROYECTO As String = "10.03 - Scrapper"
Const SUBCONJUNTO As String = "Conjunto general"
Const MATERIAL As String = "Acero estructural F24"
Const OPERACION As String = "Soldadura y abulonado"
Const TERMINACION As String = ""
Const CANTIDAD As String = "1"
Const DIBUJO As String = "Ing. Federico Allegri"
Const REVISION As String = "0"
' =============================================

Sub main()
    Dim swApp As SldWorks.SldWorks, swModel As SldWorks.ModelDoc2
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "Abrí el ensamble primero.": Exit Sub
    If swModel.GetPathName = "" Then MsgBox "Guardá el ensamble primero (el peso se vincula al nombre del archivo).": Exit Sub

    Dim sArch As String, cp As SldWorks.CustomPropertyManager
    sArch = Mid(swModel.GetPathName, InStrRev(swModel.GetPathName, "\") + 1)
    Set cp = swModel.Extension.CustomPropertyManager("")      ' "" = propiedades del archivo

    Prop cp, "Description", DESCRIPCION
    Prop cp, "Código", CODIGO
    Prop cp, "Project", PROYECTO
    Prop cp, "SubAssembly", SUBCONJUNTO
    Prop cp, "Material", MATERIAL
    Prop cp, "Operación Manuf", OPERACION
    Prop cp, "Quant", CANTIDAD
    Prop cp, "QuantxProject", CANTIDAD
    Prop cp, "QuantxSubassembly", CANTIDAD
    Prop cp, "Weight", """SW-Mass@" & sArch & """ kg"
    Prop cp, "DrawnBy", DIBUJO
    Prop cp, "DrawnDate", Format(Date, "dd/mm/yyyy")
    PropSiVacia cp, "Revision", REVISION
    PropSiVacia cp, "Finish", TERMINACION
    PropSiVacia cp, "CheckedBy", ""
    PropSiVacia cp, "CheckedDate", ""

    Dim v As String, r As String
    cp.Get4 "Weight", False, v, r
    MsgBox "Propiedades cargadas en " & sArch & "." & vbCrLf & vbCrLf & _
           "Weight evalúa: " & r & vbCrLf & _
           "(si no sale en kg con 1 decimal: Tools > Options > Document Properties > Units >" & vbCrLf & _
           " Mass = kilograms, Decimals = .1)" & vbCrLf & vbCrLf & _
           "El ensamble NO se guardó.", vbInformation, "Propiedades del ensamble"
End Sub

Sub Prop(ByVal cp As SldWorks.CustomPropertyManager, ByVal nombre As String, ByVal valor As String)
    cp.Add3 nombre, swCustomInfoText, valor, swCustomPropertyReplaceValue
End Sub

Sub PropSiVacia(ByVal cp As SldWorks.CustomPropertyManager, ByVal nombre As String, ByVal valor As String)
    Dim v As String, r As String
    cp.Get4 nombre, False, v, r
    If Trim(v) = "" Then cp.Add3 nombre, swCustomInfoText, valor, swCustomPropertyReplaceValue
End Sub
```

## 17_ExportarSTEPCarpetas.bas

```vba
' ============================================================================
' 17 - EXPORTAR A STEP TODAS LAS PIEZAS DE LAS CARPETAS DE LOS PARTS ABIERTOS
' ----------------------------------------------------------------------------
' Abrí una pieza de cada carpeta que quieras exportar (por ejemplo una brida
' de ".03 - Bridas" y un gusset de ".02 - Gussets") y corré la macro.
'   1) Toma la carpeta de cada PART abierto (sin repetir).
'   2) Exporta a STEP todos los .SLDPRT de esas carpetas, con el MISMO nombre
'      del archivo (10.03.01.02 - G1.SLDPRT -> 10.03.01.02 - G1.STEP).
'   3) Los STEP se guardan en LA MISMA CARPETA de cada pieza (junto al
'      .SLDPRT). Si se pone una ruta en DESTINO, van ahí, en una subcarpeta
'      por carpeta de origen.
' Trabaja en silencio (piezas sin ventana, sin redibujar). Abre las piezas DE A UNA, exporta y cierra (también cierra lo que se haya
' cargado al abrirlas). Las que ya estaban abiertas no se cierran.
' No modifica ni guarda las piezas. Log: log_step.txt en cada carpeta.
' La versión de STEP y las unidades salen de Tools > Options > Export > STEP.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const DESTINO As String = ""              ' "" = en la misma carpeta de cada pieza; o una ruta fija
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim logTxt As String

Sub main()
    Set swApp = Application.SldWorks

    ' Carpetas de los parts abiertos
    Dim carpetas As Object, md As SldWorks.ModelDoc2, p As String, sLista As String, k As Variant
    Set carpetas = CreateObject("Scripting.Dictionary")
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        If md.GetType = swDocPART And md.Visible And md.GetPathName <> "" Then
            p = Left(md.GetPathName, InStrRev(md.GetPathName, "\"))
            If Not carpetas.Exists(LCase(p)) Then carpetas.Add LCase(p), p
        End If
        Set md = md.GetNext
    Loop
    If carpetas.Count = 0 Then MsgBox "Abrí al menos una pieza de cada carpeta que quieras exportar.": Exit Sub

    Dim nTot As Long
    For Each k In carpetas.Keys
        sLista = sLista & "  - " & NombreCarpeta(carpetas(k)) & "  (" & ContarPartes(carpetas(k)) & " piezas)" & vbCrLf
        nTot = nTot + ContarPartes(carpetas(k))
    Next k

    Dim sDest As String
    sDest = DESTINO
    If sDest <> "" And Right(sDest, 1) <> "\" Then sDest = sDest & "\"

    If MsgBox("Se exportan a STEP " & nTot & " piezas de:" & vbCrLf & sLista & vbCrLf & _
              IIf(sDest = "", "Cada STEP se guarda junto a su pieza.", "Destino: " & sDest) & _
              vbCrLf & vbCrLf & "¿Seguir?", vbYesNo + vbQuestion, "Exportar STEP") <> vbYes Then Exit Sub

    Dim nOk As Long, nErr As Long, sOut As String, f As String, col As Collection, i As Long, ff As Integer
    Silencio True
    On Error GoTo Restaurar
    For Each k In carpetas.Keys
        logTxt = "Exportar STEP - " & Now & vbCrLf
        If sDest = "" Then
            sOut = carpetas(k)
        Else
            sOut = sDest & NombreCarpeta(carpetas(k)) & "\"
            If Dir(sOut, vbDirectory) = "" Then MkDir sOut
        End If
        Lg "== " & carpetas(k) & "  ->  " & sOut
        Set col = New Collection
        f = Dir(carpetas(k) & "*.sldprt")
        Do While f <> ""
            If Left(f, 2) <> "~$" Then col.Add f
            f = Dir()
        Loop
        For i = 1 To col.Count
            If Exportar(carpetas(k) & col(i), sOut) Then nOk = nOk + 1 Else nErr = nErr + 1
            DoEvents
        Next i
        ff = FreeFile
        Open sOut & "log_step.txt" For Output As #ff
        Print #ff, logTxt
        Close #ff
    Next k
Restaurar:
    Silencio False
    If Err.Number <> 0 Then MsgBox "Se cortó por un error: " & Err.Description, vbExclamation
    On Error GoTo 0

    MsgBox "Terminado." & vbCrLf & "Exportados: " & nOk & "   Con error: " & nErr & vbCrLf & vbCrLf & _
           "Detalle en log_step.txt de cada carpeta.", vbInformation, "Exportar STEP"
End Sub

Function Exportar(ByVal sPath As String, ByVal sOut As String) As Boolean
    Dim swP As SldWorks.ModelDoc2, lE As Long, lW As Long, yaAbierto As Boolean
    Dim antes As Collection, sNom As String, sFile As String
    sNom = Mid(sPath, InStrRev(sPath, "\") + 1)
    sNom = Left(sNom, InStrRev(sNom, ".") - 1)
    sFile = sOut & sNom & ".STEP"

    Set antes = Titulos()
    Set swP = swApp.GetOpenDocumentByName(sPath)
    yaAbierto = Not swP Is Nothing
    If Not yaAbierto Then Set swP = swApp.OpenDoc6(sPath, swDocPART, swOpenDocOptions_Silent, "", lE, lW)
    If swP Is Nothing Then
        Lg "  [ERROR] " & sNom & ": no se pudo abrir (error " & lE & ")"
        CerrarNuevos antes
        Exit Function
    End If

    If Dir(sFile) <> "" Then Kill sFile
    lE = 0: lW = 0
    swP.Extension.SaveAs3 sFile, swSaveAsCurrentVersion, swSaveAsOptions_Silent + swSaveAsOptions_Copy, Nothing, Nothing, lE, lW
    If Dir(sFile) <> "" Then
        Lg "  [OK] " & sNom & ".STEP"
        Exportar = True
    Else
        Lg "  [ERROR] " & sNom & ": no se pudo guardar el STEP (error " & lE & ")"
    End If

    If Not yaAbierto Then swApp.CloseDoc swP.GetTitle
    CerrarNuevos antes
End Function

Function ContarPartes(ByVal sDir As String) As Long
    Dim f As String
    f = Dir(sDir & "*.sldprt")
    Do While f <> ""
        If Left(f, 2) <> "~$" Then ContarPartes = ContarPartes + 1
        f = Dir()
    Loop
End Function

Function NombreCarpeta(ByVal sDir As String) As String
    Dim s As String
    s = sDir
    If Right(s, 1) = "\" Then s = Left(s, Len(s) - 1)
    NombreCarpeta = Mid(s, InStrRev(s, "\") + 1)
End Function

Function Titulos() As Collection
    Dim c As New Collection, md As SldWorks.ModelDoc2
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        On Error Resume Next
        c.Add md.GetTitle, LCase(md.GetTitle)
        On Error GoTo 0
        Set md = md.GetNext
    Loop
    Set Titulos = c
End Function

' Cierra (sin guardar) lo que se cargó al abrir la pieza, por ejemplo el maestro
Sub CerrarNuevos(ByVal antes As Collection)
    Dim md As SldWorks.ModelDoc2, cerrar As New Collection, t As Variant, x As String
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        x = ""
        On Error Resume Next
        x = antes(LCase(md.GetTitle))
        On Error GoTo 0
        If x = "" Then cerrar.Add md.GetTitle
        Set md = md.GetNext
    Loop
    For Each t In cerrar
        swApp.CloseDoc CStr(t)
    Next t
End Sub

Function ElegirCarpeta() As String
    Dim sh As Object, fo As Object
    Set sh = CreateObject("Shell.Application")
    Set fo = sh.BrowseForFolder(0, "Elegí la carpeta donde guardar los STEP", 0)
    If fo Is Nothing Then Exit Function
    ElegirCarpeta = fo.Self.Path
End Function

Sub Lg(ByVal s As String)
    logTxt = logTxt & s & vbCrLf
End Sub

' Modo silencioso: las piezas se abren sin ventana y SolidWorks no redibuja.
' Mucho más rápido. Siempre se vuelve a dejar normal al final (también si hay error).
Sub Silencio(ByVal bActivar As Boolean)
    On Error Resume Next
    swApp.DocumentVisible Not bActivar, swDocPART
    swApp.CommandInProgress = bActivar
    On Error GoTo 0
End Sub
```

## 17_PropiedadesCutList.bas

```vba
' ============================================================================
' 17 - COMPLETAR PROPIEDADES DE LA CUT LIST (part maestro)
' ----------------------------------------------------------------------------
' Para cada carpeta de la cut list del part activo agrega las propiedades del
' rótulo / tabla, con los mismos criterios que la 01 usa en las piezas:
'   Description  "Perfil cuadrado 80x80x6.35", "Perfil HEB 120", "Chapa 5/8" (15.88 mm)"
'   Perfil (perfiles: el del Structure System; chapas: Chapa 5/8" - 15.875 mm), Código (= nombre de la carpeta), Tipo (Perfil / Gusset / Brida),
'   Material, Operación Manuf, Project, SubAssembly ("Reticulado Encastre y
'   Horquilla" si la pieza es igual en los dos maestros: abrir AMBOS antes),
'   Quant, QuantxProject, QuantxSubassembly, Cantidad <subconjunto>,
'   Weight (vinculado a la MASS de la cut list), Largo / Ancho / Espesor de
'   chapas, DrawnBy, DrawnDate, Revision, Finish.
' Solo AGREGA las que faltan o están vacías. Description se reescribe si
' REESCRIBIR_DESCRIPCION = True (para que quede igual que en las piezas).
' No toca las automáticas de SolidWorks (LENGTH, ANGLE1/2, QUANTITY, MASS...).
' No guarda. Log: log_cutlist.txt junto al part.
' Uso: abrir el maestro (E o H) y correr.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const REESCRIBIR_DESCRIPCION As Boolean = True
Const MAESTROS As String = "10.03.01 - Medio Scrapper - E.SLDPRT|10.03.01 - Medio Scrapper - H.SLDPRT"
Const SUFIJOS As String = "E|H"                     ' sufijo del nombre del maestro -> subconjunto
Const SUBCONJ As String = "Encastre|Horquilla"
Const PREF_SUBASM As String = "Reticulado "
' Clasificación (igual que la 01)
Const PREF_BRIDAS As String = "BLT|BS|BSR|BP|E|EI|ES|H|HI|HS"
Const PREF_GUSSETS As String = "G#*|GX*|R - AL*"
Const GUSSET_BRIDA_EN_BRIDAS As Boolean = True
Const CHAPAS_A_GUSSETS As Boolean = True
' Datos para el rótulo
Const PROYECTO As String = "10.03 - Scrapper"
Const N_EQUIPOS As Long = 1
Const DIBUJO As String = "Ing. Federico Allegri"
Const MATERIAL As String = "Acero estructural F24"
Const OP_PERFIL As String = "Corte láser"
Const OP_CHAPA As String = "Corte láser"
Const TERMINACION As String = ""
Const REVISION As String = "0"
' Comparación con el otro maestro (igual que la 01): mismo nombre de carpeta y
' mismo cuerpo (volumen y área dentro de estas tolerancias) = pieza compartida
Const TOL_VOL_ABS As Double = 0.000000001            ' 1 mm3
Const TOL_AREA_ABS As Double = 0.000001              ' 1 mm2
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swM As SldWorks.ModelDoc2
Dim colFolders As Collection
Dim vistos As Object
Dim logTxt As String
Dim dicOtro As Object          ' carpetas del otro maestro: nombre -> Array(vol, área, cantidad)
Dim sSubOtro As String, sCorto As String, sCortoOtro As String

Sub main()
    Set swApp = Application.SldWorks
    Set swM = swApp.ActiveDoc
    If swM Is Nothing Then MsgBox "Abrí el part maestro primero.": Exit Sub
    If swM.GetType <> swDocPART Then MsgBox "El documento activo debe ser un part.": Exit Sub
    logTxt = "Propiedades de cut list - " & swM.GetTitle & " - " & Now & vbCrLf

    ' Subconjunto según el sufijo del nombre del archivo (" - E" / " - H")
    Dim sTit As String, vS As Variant, vC As Variant, vM As Variant, j As Long, sSub As String, jOtro As Long
    sTit = swM.GetTitle
    If InStr(sTit, ".") > 0 Then sTit = Left(sTit, InStrRev(sTit, ".") - 1)
    vS = Split(SUFIJOS, "|"): vC = Split(SUBCONJ, "|"): vM = Split(MAESTROS, "|")
    jOtro = -1
    For j = 0 To UBound(vS)
        If Right(sTit, Len(vS(j)) + 3) = " - " & vS(j) Then
            sSub = PREF_SUBASM & vC(j): sCorto = vC(j)
            jOtro = IIf(j = 0, 1, 0)
        End If
    Next j
    Lg "Subconjunto: " & IIf(sSub = "", "(no se reconoció por el nombre)", sSub)

    ' El otro maestro tiene que estar ABIERTO (la macro no abre archivos)
    Dim swO As SldWorks.ModelDoc2, sDir As String
    If jOtro >= 0 And jOtro <= UBound(vM) Then
        sDir = Left(swM.GetPathName, InStrRev(swM.GetPathName, "\"))
        Set swO = swApp.GetOpenDocumentByName(sDir & Trim(vM(jOtro)))
        sSubOtro = PREF_SUBASM & vC(jOtro): sCortoOtro = vC(jOtro)
        If swO Is Nothing Then
            If MsgBox("El otro maestro (" & Trim(vM(jOtro)) & ") no está abierto." & vbCrLf & vbCrLf & _
                      "Sin él no puedo saber qué perfiles van en los dos subconjuntos, y todos" & vbCrLf & _
                      "quedarían como """ & sSub & """." & vbCrLf & vbCrLf & _
                      "¿Seguir igual? (No = cancelar, abrirlo y volver a correr)", vbYesNo + vbQuestion, "Propiedades de cut list") <> vbYes Then Exit Sub
            Lg "AVISO: el otro maestro no estaba abierto; no se detectaron piezas compartidas."
        Else
            Set dicOtro = CreateObject("Scripting.Dictionary")
            LeerMaestro swO, dicOtro
            Lg "Otro maestro: " & swO.GetTitle & " (" & dicOtro.Count & " carpetas)"
        End If
    End If

    ' Actualizar la cut list
    Dim f As SldWorks.Feature, bfS As SldWorks.BodyFolder
    Set f = swM.FirstFeature
    Do While Not f Is Nothing
        If f.GetTypeName2 = "SolidBodyFolder" Then
            Set bfS = f.GetSpecificFeature2
            bfS.UpdateCutList
        End If
        Set f = f.GetNextFeature
    Loop

    Set colFolders = New Collection
    Set vistos = CreateObject("Scripting.Dictionary")
    RecorrerNivel swM.FirstFeature, True
    Lg "Carpetas de cut list: " & colFolders.Count

    Dim i As Long, n As Long
    For i = 1 To colFolders.Count
        If Completar(colFolders(i), sSub) Then n = n + 1
    Next i

    swM.ForceRebuild3 False
    SaveLog
    MsgBox "Listo. Carpetas completadas: " & n & " de " & colFolders.Count & vbCrLf & vbCrLf & _
           "La pieza NO se guardó. Detalle en log_cutlist.txt", vbInformation, "Propiedades de cut list"
End Sub

Function Completar(ByVal fC As SldWorks.Feature, ByVal sSub As String) As Boolean
    Dim bf As SldWorks.BodyFolder, vB As Variant, b As SldWorks.Body2, nb As Long
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String
    Dim nombre As String, tipo As String, sPerfil As String, sLen As String, esPerfil As Boolean
    Dim sDesc As String, sPerfilOut As String, esp As Double, lgo As Double, an As Double, okGeo As Boolean
    Dim sMasa As String

    Set bf = fC.GetSpecificFeature2
    vB = bf.GetBodies
    If IsEmpty(vB) Then
        Lg "  VACÍA (sin cuerpos en esta configuración, no se tocó): " & fC.Name
        Exit Function
    End If
    nb = UBound(vB) + 1
    Set b = vB(0)
    nombre = Trim(fC.Name)
    Set cp = fC.CustomPropertyManager

    v = "": sPerfil = "": cp.Get4 "Perfil", False, v, sPerfil: sPerfil = Trim(sPerfil)
    If sPerfil = "" Then v = "": cp.Get4 "Description", False, v, sPerfil: sPerfil = Trim(sPerfil)
    v = "": sLen = "": cp.Get4 "LENGTH", False, v, sLen
    esPerfil = (Val(Replace(Trim(sLen), ",", ".")) > 0)
    tipo = TipoDe(fC)
    okGeo = Geometria(b, esp, lgo, an)

    If esPerfil Then
        sDesc = DescPerfil(sPerfil)
        If sDesc = "" Then sDesc = "Perfil " & nombre
        sPerfilOut = Replace(IIf(sPerfil <> "", sPerfil, sDesc), ",", ".")
    ElseIf okGeo Then
        sDesc = "Chapa " & EspTexto(esp * 1000)
        sPerfilOut = "Chapa " & EspPerfil(esp * 1000)
    Else
        sDesc = "Pieza " & nombre
    End If

    If REESCRIBIR_DESCRIPCION Then Prop cp, "Description", sDesc Else PropSiVacia cp, "Description", sDesc
    PropSiVacia cp, "Perfil", sPerfilOut
    PropSiVacia cp, "Código", nombre
    PropSiVacia cp, "Tipo", Choose(InStr("PGB", tipo), "Perfil", "Gusset", "Brida")
    PropSiVacia cp, "Material", MATERIAL
    PropSiVacia cp, "Operación Manuf", IIf(esPerfil, OP_PERFIL, OP_CHAPA)
    PropSiVacia cp, "Project", PROYECTO

    ' Subconjunto y cantidades: compartida si el otro maestro tiene la misma carpeta con el mismo cuerpo
    Dim mp As Variant, vol As Double, area As Double, it As Variant, compartida As Boolean, nOtro As Long, sQSub As String
    mp = b.GetMassProperties(1)
    vol = mp(3): area = mp(4)
    If Not dicOtro Is Nothing Then
        If dicOtro.Exists(LCase(nombre)) Then
            it = dicOtro(LCase(nombre))
            If Abs(it(0) - vol) <= TOL_VOL_ABS And Abs(it(1) - area) <= TOL_AREA_ABS Then
                compartida = True: nOtro = it(2)
            Else
                Lg "  " & nombre & ": existe en los dos maestros pero es DISTINTA (sale como -E / -H)"
            End If
        End If
    End If
    If compartida Then
        sQSub = sCorto & ": " & nb & " / " & sCortoOtro & ": " & nOtro
        Prop cp, "SubAssembly", PREF_SUBASM & IIf(sCorto < sCortoOtro, sCorto & " y " & sCortoOtro, sCortoOtro & " y " & sCorto)
        Prop cp, "Quant", CStr((nb + nOtro) * N_EQUIPOS)
        Prop cp, "QuantxProject", CStr((nb + nOtro) * N_EQUIPOS)
        Prop cp, "QuantxSubassembly", sQSub
        Prop cp, "Cantidad " & sCorto, CStr(nb)
        Prop cp, "Cantidad " & sCortoOtro, CStr(nOtro)
    ElseIf sSub <> "" Then
        Prop cp, "SubAssembly", sSub
        Prop cp, "Quant", CStr(nb * N_EQUIPOS)
        Prop cp, "QuantxProject", CStr(nb * N_EQUIPOS)
        Prop cp, "QuantxSubassembly", CStr(nb)
        Prop cp, "Cantidad " & sCorto, CStr(nb)
    Else
        PropSiVacia cp, "Quant", CStr(nb * N_EQUIPOS)
        PropSiVacia cp, "QuantxProject", CStr(nb * N_EQUIPOS)
    End If
    PropSiVacia cp, "DrawnBy", DIBUJO
    PropSiVacia cp, "DrawnDate", Format(Date, "dd/mm/yyyy")
    PropSiVacia cp, "Revision", REVISION
    PropSiVacia cp, "Finish", TERMINACION
    If Not esPerfil And okGeo Then
        PropSiVacia cp, "Total Bounding Box Length", Num(lgo * 1000)
        PropSiVacia cp, "Total Bounding Box Width", Num(an * 1000)
        PropSiVacia cp, "Total Bounding Box Thickness", Num(esp * 1000)
    End If
    ' Weight = misma expresión que la MASS automática de la cut list
    v = "": r = ""
    cp.Get4 "MASS", False, v, r
    If Trim(v) <> "" Then PropSiVacia cp, "Weight", v

    Lg "  " & nombre & " (" & Choose(InStr("PGB", tipo), "Perfil", "Gusset", "Brida") & ", " & nb & " cuerpos" & _
       IIf(compartida, ", COMPARTIDA con " & sCortoOtro & " (" & nOtro & ")", "") & "): " & sDesc
    Completar = True
End Function

Function DescPerfil(ByVal perfil As String) As String
    Dim re As Object, mt As Object, a As String, b As String, t As String
    Set re = CreateObject("VBScript.RegExp")
    re.IgnoreCase = True
    re.Pattern = "(HEB|IPN|UPN|IPE|HEA)\s*(\d+)"
    If re.Test(perfil) Then
        Set mt = re.Execute(perfil)(0)
        DescPerfil = "Perfil " & UCase(mt.SubMatches(0)) & " " & mt.SubMatches(1)
        Exit Function
    End If
    re.Pattern = "(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)"
    If re.Test(perfil) Then
        Set mt = re.Execute(perfil)(0)
        a = Replace(mt.SubMatches(0), ",", "."): b = Replace(mt.SubMatches(1), ",", "."): t = Replace(mt.SubMatches(2), ",", ".")
        If a = b Then
            DescPerfil = "Perfil cuadrado " & a & "x" & b & "x" & t
        Else
            DescPerfil = "Perfil rectangular " & a & "x" & b & "x" & t
        End If
        Exit Function
    End If
    DescPerfil = perfil
End Function

Function EspTexto(ByVal mm As Double) As String
    Dim fr As Variant, vals As Variant, i As Long
    fr = Array("3/16""", "1/4""", "5/16""", "3/8""", "1/2""", "5/8""", "3/4""", "1""")
    vals = Array(4.7625, 6.35, 7.9375, 9.525, 12.7, 15.875, 19.05, 25.4)
    For i = 0 To UBound(vals)
        If Abs(mm - vals(i)) < 0.05 Then EspTexto = fr(i) & " (" & Num(mm) & " mm)": Exit Function
    Next i
    EspTexto = Num(mm) & " mm"
End Function

' Espesor para la propiedad Perfil: 5/8" - 15.875 mm (o "12 mm" si no es fraccionario)
Function EspPerfil(ByVal mm As Double) As String
    Dim fr As Variant, vals As Variant, i As Long
    fr = Array("3/16""", "1/4""", "5/16""", "3/8""", "1/2""", "5/8""", "3/4""", "1""")
    vals = Array(4.7625, 6.35, 7.9375, 9.525, 12.7, 15.875, 19.05, 25.4)
    For i = 0 To UBound(vals)
        If Abs(mm - vals(i)) < 0.05 Then EspPerfil = fr(i) & " - " & Replace(Format(vals(i), "0.0##"), ",", ".") & " mm": Exit Function
    Next i
    EspPerfil = Num(mm) & " mm"
End Function

Function Num(ByVal x As Double) As String
    Dim s As String
    s = Format(Round(x, 2), "0.00")
    s = Replace(s, ",", ".")
    Do While Right(s, 1) = "0": s = Left(s, Len(s) - 1): Loop
    If Right(s, 1) = "." Then s = Left(s, Len(s) - 1)
    Num = s
End Function

Function Geometria(ByVal b As SldWorks.Body2, ByRef esp As Double, ByRef largo As Double, ByRef ancho As Double) As Boolean
    Dim vF As Variant, i As Long, f As SldWorks.Face2, fMax As SldWorks.Face2, s As SldWorks.Surface
    Dim aMax As Double, pp As Variant, q As Variant, n(2) As Double, p0(2) As Double, d As Double, dt As Double
    vF = b.GetFaces
    If IsEmpty(vF) Then Exit Function
    For i = 0 To UBound(vF)
        Set f = vF(i): Set s = f.GetSurface
        If s.IsPlane Then
            If f.GetArea > aMax Then aMax = f.GetArea: Set fMax = f
        End If
    Next i
    If fMax Is Nothing Then Exit Function
    Set s = fMax.GetSurface: pp = s.PlaneParams
    n(0) = pp(0): n(1) = pp(1): n(2) = pp(2): p0(0) = pp(3): p0(1) = pp(4): p0(2) = pp(5)

    esp = 1E+30
    For i = 0 To UBound(vF)
        Set f = vF(i): Set s = f.GetSurface
        If s.IsPlane Then
            q = s.PlaneParams
            dt = n(0) * q(0) + n(1) * q(1) + n(2) * q(2)
            If Abs(Abs(dt) - 1) < 0.000001 Then
                d = Abs((q(3) - p0(0)) * n(0) + (q(4) - p0(1)) * n(1) + (q(5) - p0(2)) * n(2))
                If d > 0.00001 And d < esp Then esp = d
            End If
        End If
    Next i
    If esp > 1E+29 Then Exit Function

    Dim vE As Variant, e As SldWorks.Edge, sv As SldWorks.Vertex, ev As SldWorks.Vertex
    Dim a1 As Variant, a2 As Variant, L As Double, Lmax As Double, u(2) As Double, v(2) As Double
    vE = fMax.GetEdges
    For i = 0 To UBound(vE)
        Set e = vE(i)
        If e.GetCurve.IsLine Then
            Set sv = e.GetStartVertex: Set ev = e.GetEndVertex
            If Not sv Is Nothing And Not ev Is Nothing Then
                a1 = sv.GetPoint: a2 = ev.GetPoint
                L = Sqr((a2(0) - a1(0)) ^ 2 + (a2(1) - a1(1)) ^ 2 + (a2(2) - a1(2)) ^ 2)
                If L > Lmax Then
                    Lmax = L
                    u(0) = (a2(0) - a1(0)) / L: u(1) = (a2(1) - a1(1)) / L: u(2) = (a2(2) - a1(2)) / L
                End If
            End If
        End If
    Next i
    If Lmax = 0 Then Exit Function
    v(0) = n(1) * u(2) - n(2) * u(1): v(1) = n(2) * u(0) - n(0) * u(2): v(2) = n(0) * u(1) - n(1) * u(0)

    Dim vV As Variant, pt As Variant, pu As Double, pv As Double
    Dim uMin As Double, uMax As Double, vMin As Double, vMax As Double
    uMin = 1E+30: vMin = 1E+30: uMax = -1E+30: vMax = -1E+30
    vV = b.GetVertices
    If IsEmpty(vV) Then Exit Function
    For i = 0 To UBound(vV)
        pt = vV(i).GetPoint
        pu = pt(0) * u(0) + pt(1) * u(1) + pt(2) * u(2)
        pv = pt(0) * v(0) + pt(1) * v(1) + pt(2) * v(2)
        If pu < uMin Then uMin = pu
        If pu > uMax Then uMax = pu
        If pv < vMin Then vMin = pv
        If pv > vMax Then vMax = pv
    Next i
    largo = uMax - uMin: ancho = vMax - vMin
    If ancho > largo Then d = largo: largo = ancho: ancho = d
    Geometria = True
End Function

Function TipoDe(ByVal fCarpeta As SldWorks.Feature) As String
    Dim nombre As String, t As String, esPerfil As Boolean
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String
    nombre = Trim(fCarpeta.Name)
    Set cp = fCarpeta.CustomPropertyManager
    cp.Get4 "LENGTH", False, v, r
    esPerfil = (Val(Replace(Trim(r), ",", ".")) > 0)
    t = PrimerToken(nombre)
    If EnLista(t, PREF_BRIDAS) Then
        TipoDe = "B"
        If Not GUSSET_BRIDA_EN_BRIDAS And Not esPerfil And InStr(1, nombre, " - G", vbTextCompare) > 0 Then TipoDe = "G"
    ElseIf Not esPerfil And CumplePatron(nombre, PREF_GUSSETS) Then
        TipoDe = "G"
    ElseIf Not esPerfil And CHAPAS_A_GUSSETS Then
        TipoDe = "G"
    Else
        TipoDe = "P"
    End If
End Function

Function CumplePatron(ByVal nombre As String, ByVal lista As String) As Boolean
    Dim e As Variant
    For Each e In Split(lista, "|")
        If UCase(nombre) Like UCase(CStr(e)) Then CumplePatron = True: Exit Function
    Next e
End Function

Function PrimerToken(ByVal s As String) As String
    Dim p As Long
    s = Trim(s)
    p = InStr(s, " - "): If p > 0 Then s = Left(s, p - 1)
    p = InStr(s, "("): If p > 0 Then s = Left(s, p - 1)
    PrimerToken = LCase(Trim(s))
End Function

Function EnLista(ByVal tok As String, ByVal lista As String) As Boolean
    Dim e As Variant
    For Each e In Split(lista, "|")
        If tok = LCase(CStr(e)) Then EnLista = True: Exit Function
    Next e
End Function

Sub RecorrerNivel(ByVal swFeat As SldWorks.Feature, ByVal esNivelSuperior As Boolean)
    Dim swSub As SldWorks.Feature
    Do While Not swFeat Is Nothing
        If swFeat.GetTypeName2 = "CutListFolder" Then
            If Not vistos.Exists(LCase(swFeat.Name)) Then
                vistos.Add LCase(swFeat.Name), True
                colFolders.Add swFeat
            End If
        End If
        Set swSub = swFeat.GetFirstSubFeature
        If Not swSub Is Nothing Then RecorrerNivel swSub, False
        If esNivelSuperior Then
            Set swFeat = swFeat.GetNextFeature
        Else
            Set swFeat = swFeat.GetNextSubFeature
        End If
    Loop
End Sub

Sub Prop(ByVal cp As SldWorks.CustomPropertyManager, ByVal nombre As String, ByVal valor As String)
    cp.Add3 nombre, swCustomInfoText, valor, swCustomPropertyReplaceValue
End Sub

Sub PropSiVacia(ByVal cp As SldWorks.CustomPropertyManager, ByVal nombre As String, ByVal valor As String)
    Dim v As String, r As String
    cp.Get4 nombre, False, v, r
    If Trim(v) = "" Then cp.Add3 nombre, swCustomInfoText, valor, swCustomPropertyReplaceValue
End Sub


Sub Lg(ByVal s As String)
    logTxt = logTxt & s & vbCrLf
End Sub

Sub SaveLog()
    Dim pth As String, ff As Integer
    pth = swM.GetPathName
    If pth = "" Then pth = Environ("TEMP") & "\" Else pth = Left(pth, InStrRev(pth, "\"))
    ff = FreeFile
    Open pth & "log_cutlist.txt" For Output As #ff
    Print #ff, logTxt
    Close #ff
End Sub

' Carpetas del otro maestro: nombre -> Array(volumen, área, cantidad) del primer cuerpo
Sub LeerMaestro(ByVal md As SldWorks.ModelDoc2, ByVal d As Object)
    Dim col As Collection, vis As Object, i As Long, f As SldWorks.Feature, bf As SldWorks.BodyFolder
    Dim vB As Variant, b As SldWorks.Body2, mp As Variant, k As String
    Set col = New Collection: Set vis = CreateObject("Scripting.Dictionary")
    JuntarCarpetas md.FirstFeature, True, col, vis
    For i = 1 To col.Count
        Set f = col(i)
        Set bf = f.GetSpecificFeature2
        vB = bf.GetBodies
        If Not IsEmpty(vB) Then
            Set b = vB(0)
            mp = b.GetMassProperties(1)
            k = LCase(Trim(f.Name))
            If Not d.Exists(k) Then d.Add k, Array(mp(3), mp(4), UBound(vB) + 1)
        End If
    Next i
End Sub

Sub JuntarCarpetas(ByVal f As SldWorks.Feature, ByVal nivelSup As Boolean, ByVal col As Collection, ByVal vis As Object)
    Dim sb As SldWorks.Feature
    Do While Not f Is Nothing
        If f.GetTypeName2 = "CutListFolder" Then
            If Not vis.Exists(LCase(f.Name)) Then vis.Add LCase(f.Name), True: col.Add f
        End If
        Set sb = f.GetFirstSubFeature
        If Not sb Is Nothing Then JuntarCarpetas sb, False, col, vis
        If nivelSup Then
            Set f = f.GetNextFeature
        Else
            Set f = f.GetNextSubFeature
        End If
    Loop
End Sub
```

## 18_ColorSoldadura.bas

```vba
' ============================================================================
' 18 - ORDEN DE SOLDADURA: PROPIEDAD + COLOR POR CARPETA DE CUT LIST
' ----------------------------------------------------------------------------
' Para cada carpeta de la cut list del part activo:
'   1) Toma el orden de soldadura:
'        - de la propiedad "Orden Soldadura" de la carpeta, si ya tiene número;
'        - si no, de ORDEN_POR_PATRON (por nombre de carpeta) y lo escribe.
'   2) Escribe la propiedad "Color Soldadura" con el nombre del color de ese
'      orden (paleta de abajo: 1 rojo, 2 naranja, 3 amarillo...).
'   3) Pinta todos los cuerpos de la carpeta con ese color (en todas las
'      configuraciones). Las carpetas sin orden quedan en gris claro.
' Para cambiar el orden: editar "Orden Soldadura" en la carpeta (o el patrón)
' y volver a correr. No guarda. Log: log_soldadura.txt junto al part.
' Uso: abrir el maestro y correr.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
' Orden por nombre de carpeta (patrones Like separados por |, grupos por ;).
' Ejemplo (ajustar a tu secuencia):
'   "G#*|GX*|R - AL*=1;LS*|LI*=2;CUP*|CVCUP*=3;BC*|BL*|BTL*|BTC*=4;CT*|CB*|CV*=5;BLT*|BS*|BSR*|BP*|E*|H*=6"
Const ORDEN_POR_PATRON As String = ""
Const PISAR_ORDEN_EXISTENTE As Boolean = False   ' True = el patrón manda aunque la carpeta ya tenga número
Const PINTAR As Boolean = True
' Paleta: orden 1..12 (nombre=R,G,B)
Const PALETA As String = "Rojo=230,25,25;Naranja=245,130,30;Amarillo=250,210,20;Verde=40,170,60;" & _
                         "Cian=30,190,210;Azul=30,80,220;Violeta=140,60,200;Magenta=230,50,170;" & _
                         "Marrón=140,90,40;Verde oliva=128,128,0;Azul marino=20,30,110;Negro=30,30,30"
Const GRIS_SIN_ORDEN As String = "200,200,200"
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swM As SldWorks.ModelDoc2
Dim colFolders As Collection
Dim vistos As Object
Dim logTxt As String
Dim nomCol() As String, rgbCol() As String, nCol As Long

Sub main()
    Set swApp = Application.SldWorks
    Set swM = swApp.ActiveDoc
    If swM Is Nothing Then MsgBox "Abrí el part maestro primero.": Exit Sub
    If swM.GetType <> swDocPART Then MsgBox "El documento activo debe ser un part.": Exit Sub
    logTxt = "Orden de soldadura - " & swM.GetTitle & " - " & Now & vbCrLf
    CargarPaleta

    Set colFolders = New Collection
    Set vistos = CreateObject("Scripting.Dictionary")
    RecorrerNivel swM.FirstFeature, True

    Dim i As Long, f As SldWorks.Feature, ord As Long, nCon As Long, nSin As Long
    Dim resumen As Object: Set resumen = CreateObject("Scripting.Dictionary")
    For i = 1 To colFolders.Count
        Set f = colFolders(i)
        ord = Procesar(f)
        If ord > 0 Then
            nCon = nCon + 1
            resumen(ord) = resumen(ord) & f.Name & ", "
        Else
            nSin = nSin + 1
            resumen(0) = resumen(0) & f.Name & ", "
        End If
    Next i

    Lg ""
    Lg "RESUMEN POR ORDEN"
    For ord = 1 To nCol
        If resumen.Exists(ord) Then Lg "  " & ord & " - " & nomCol(ord) & ": " & resumen(ord)
    Next ord
    If resumen.Exists(0) Then Lg "  SIN ORDEN (gris): " & resumen(0)

    swM.ForceRebuild3 False
    swM.GraphicsRedraw2
    SaveLog
    MsgBox "Listo." & vbCrLf & "Carpetas con orden: " & nCon & "   Sin orden (gris): " & nSin & vbCrLf & vbCrLf & _
           "La pieza NO se guardó. Detalle en log_soldadura.txt", vbInformation, "Orden de soldadura"
End Sub

' Devuelve el orden asignado a la carpeta (0 = sin orden)
Function Procesar(ByVal fC As SldWorks.Feature) As Long
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, ord As Long, ordPat As Long
    Dim bf As SldWorks.BodyFolder, vB As Variant, j As Long, sRGB As String, sNom As String
    Set cp = fC.CustomPropertyManager
    v = "": r = ""
    cp.Get4 "Orden Soldadura", False, v, r
    ord = Val(r)
    ordPat = OrdenPorPatron(Trim(fC.Name))
    If ordPat > 0 And (ord = 0 Or PISAR_ORDEN_EXISTENTE) Then ord = ordPat
    If ord > nCol Then Lg "  AVISO: " & fC.Name & " tiene orden " & ord & " y la paleta llega a " & nCol & " (se usa gris)"

    If ord > 0 Then
        cp.Add3 "Orden Soldadura", swCustomInfoText, CStr(ord), swCustomPropertyReplaceValue
        If ord <= nCol Then
            sNom = ord & " - " & nomCol(ord): sRGB = rgbCol(ord)
        Else
            sNom = ord & " - Gris": sRGB = GRIS_SIN_ORDEN
        End If
        cp.Add3 "Color Soldadura", swCustomInfoText, sNom, swCustomPropertyReplaceValue
    Else
        cp.Add3 "Orden Soldadura", swCustomInfoText, "", swCustomPropertyReplaceValue
        cp.Add3 "Color Soldadura", swCustomInfoText, "Sin orden", swCustomPropertyReplaceValue
        sRGB = GRIS_SIN_ORDEN
    End If

    If PINTAR Then
        Set bf = fC.GetSpecificFeature2
        vB = bf.GetBodies
        If Not IsEmpty(vB) Then
            For j = 0 To UBound(vB)
                Pintar vB(j), sRGB
            Next j
        End If
    End If
    Lg "  " & fC.Name & " -> " & IIf(ord > 0, sNom, "sin orden")
    Procesar = ord
End Function

Sub Pintar(ByVal b As SldWorks.Body2, ByVal sRGB As String)
    Dim c As Variant, mp(8) As Double, ok As Boolean, oB As Object
    c = Split(sRGB, ",")
    mp(0) = Val(c(0)) / 255: mp(1) = Val(c(1)) / 255: mp(2) = Val(c(2)) / 255
    mp(3) = 1: mp(4) = 1: mp(5) = 0.3: mp(6) = 0.3: mp(7) = 0: mp(8) = 0   ' ambiente, difuso, especular, brillo, transparencia, emisión
    Set oB = b                       ' late binding: no falla al compilar
    On Error Resume Next
    ok = oB.SetMaterialPropertyValues2(mp, swAllConfiguration, Empty)
    If Err.Number <> 0 Or Not ok Then
        Err.Clear
        oB.MaterialPropertyValues2 = mp
    End If
    If Err.Number <> 0 Then Lg "    no se pudo pintar " & b.Name & " (" & Err.Description & ")"
    Err.Clear
    On Error GoTo 0
End Sub

Function OrdenPorPatron(ByVal nombre As String) As Long
    Dim grupos As Variant, g As Variant, p As Long, pats As Variant, k As Long
    If Trim(ORDEN_POR_PATRON) = "" Then Exit Function
    grupos = Split(ORDEN_POR_PATRON, ";")
    For Each g In grupos
        p = InStrRev(g, "=")
        If p > 0 Then
            pats = Split(Left(g, p - 1), "|")
            For k = 0 To UBound(pats)
                If UCase(nombre) Like UCase(Trim(pats(k))) Then OrdenPorPatron = Val(Mid(g, p + 1)): Exit Function
            Next k
        End If
    Next g
End Function

Sub CargarPaleta()
    Dim it As Variant, i As Long, p As Long
    it = Split(PALETA, ";")
    nCol = UBound(it) + 1
    ReDim nomCol(1 To nCol): ReDim rgbCol(1 To nCol)
    For i = 1 To nCol
        p = InStr(it(i - 1), "=")
        nomCol(i) = Trim(Left(it(i - 1), p - 1))
        rgbCol(i) = Trim(Mid(it(i - 1), p + 1))
    Next i
End Sub

' Cada carpeta de cut list una sola vez
Sub RecorrerNivel(ByVal swFeat As SldWorks.Feature, ByVal esNivelSuperior As Boolean)
    Dim swSub As SldWorks.Feature
    Do While Not swFeat Is Nothing
        If swFeat.GetTypeName2 = "CutListFolder" Then
            If Not vistos.Exists(LCase(swFeat.Name)) Then
                vistos.Add LCase(swFeat.Name), True
                colFolders.Add swFeat
            End If
        End If
        Set swSub = swFeat.GetFirstSubFeature
        If Not swSub Is Nothing Then RecorrerNivel swSub, False
        If esNivelSuperior Then
            Set swFeat = swFeat.GetNextFeature
        Else
            Set swFeat = swFeat.GetNextSubFeature
        End If
    Loop
End Sub

Sub Lg(ByVal s As String)
    logTxt = logTxt & s & vbCrLf
End Sub

Sub SaveLog()
    Dim pth As String, ff As Integer
    pth = swM.GetPathName
    If pth = "" Then pth = Environ("TEMP") & "\" Else pth = Left(pth, InStrRev(pth, "\"))
    ff = FreeFile
    Open pth & "log_soldadura.txt" For Output As #ff
    Print #ff, logTxt
    Close #ff
End Sub
```

## 18_ExportarSATPerfiles.bas

```vba
' ============================================================================
' 18 - EXPORTAR PERFILES A SAT (ACIS) POR SUBCONJUNTO, CON CANTIDAD
' ----------------------------------------------------------------------------
' Abrí UNA pieza de la carpeta de perfiles (".01 - Perfiles") y corré.
'   1) Recorre todos los .SLDPRT de esa carpeta, de a uno (salvo los de EXCLUIR:
'      LS, LI y T, con o sin sufijo -E / -H).
'   2) Cantidad por subconjunto = propiedad "Cantidad Encastre" /
'      "Cantidad Horquilla" de cada pieza (la carga la 01 desde el maestro).
'   3) Control (si los MAESTROS E / H están ABIERTOS): cuenta los cuerpos de
'      la carpeta de cut list del maestro con el código de la pieza (BC, LI...
'      sin el sufijo -E / -H) y tiene que dar la misma cantidad. Si no
'      coincide, o la pieza tiene errores -> [REVISAR] y no se exporta.
'      Si un maestro no está abierto, exporta sin ese control (avisa).
'   4) Guarda en  <carpeta SAT>\E\  y  <carpeta SAT>\H\  con el nombre:
'      <archivo> <perfil> Q<cantidad>.SAT    Ej.: 10.03.01.01 - BC 80x80x6.35 Q16.SAT
'      Una pieza compartida sale en las dos carpetas, cada una con su cantidad.
' Trabaja en silencio (piezas sin ventana, sin redibujar): mucho más rápido.
' No modifica ni guarda las piezas. Log: log_sat.txt en la carpeta SAT.
' Unidades y versión: Tools > Options > Export > SAT (en mm).
' (No se compara contra los Reticulado: ahí las carpetas no tienen los nombres
' y las piezas grabadas ya no tienen el mismo volumen que los cuerpos.)
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const SUBCONJ As String = "Encastre|Horquilla"     ' nombre en la propiedad "Cantidad <...>"
Const MAESTROS As String = "10.03.01 - Medio Scrapper - E|10.03.01 - Medio Scrapper - H"   ' título del maestro de cada subconjunto
Const SUFIJOS As String = "E|H"                    ' sufijo de las piezas propias (LI-E, LI-H)
Const SUBCARPETA As String = "E|H"                 ' subcarpeta de la carpeta SAT para cada subconjunto
Const DESTINO As String = ""                       ' carpeta SAT fija; "" = preguntar
Const EXIGIR_CONTROL As Boolean = True             ' False = exporta aunque no coincida (lo anota)
Const BORRAR_SAT_VIEJOS As Boolean = True          ' borra el SAT anterior de la pieza si cambió la cantidad
Const SOLO_PRUEBA_N As Long = 0                    ' >0 = solo las primeras N piezas
' Perfiles que NO se exportan (código exacto, también con sufijo: LI-E, LI-H, LS-02...)
Const EXCLUIR As String = "LS|LI|T"
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim logTxt As String
Dim vSub As Variant, vCarp As Variant
Dim dicM() As Object, mOk() As Boolean, vMae As Variant, vSuf As Variant

Sub main()
    Set swApp = Application.SldWorks
    vSub = Split(SUBCONJ, "|"): vCarp = Split(SUBCARPETA, "|")
    If UBound(vSub) <> UBound(vCarp) Then MsgBox "SUBCONJ y SUBCARPETA deben tener la misma cantidad de elementos.": Exit Sub

    ' Carpeta de perfiles = carpeta de la pieza activa
    Dim swAct As SldWorks.ModelDoc2, sOrig As String
    Set swAct = swApp.ActiveDoc
    If swAct Is Nothing Then MsgBox "Abrí una pieza de la carpeta de perfiles.": Exit Sub
    If swAct.GetPathName = "" Then MsgBox "La pieza activa no está guardada.": Exit Sub
    sOrig = Left(swAct.GetPathName, InStrRev(swAct.GetPathName, "\"))

    ' Carpeta SAT
    Dim sSat As String
    sSat = DESTINO
    If sSat = "" Then sSat = ElegirCarpeta()
    If sSat = "" Then Exit Sub
    If Right(sSat, 1) <> "\" Then sSat = sSat & "\"

    ' Maestros abiertos para el control
    Dim j As Long, sCtrl As String
    vMae = Split(MAESTROS, "|"): vSuf = Split(SUFIJOS, "|")
    ReDim dicM(UBound(vSub)): ReDim mOk(UBound(vSub))
    For j = 0 To UBound(vSub)
        mOk(j) = CargarMaestro(CStr(vMae(j)), j)
        sCtrl = sCtrl & "  - " & vSub(j) & ": " & IIf(mOk(j), "control contra el maestro abierto", "SIN control (maestro " & vMae(j) & " no abierto)") & vbCrLf
        If Dir(sSat & vCarp(j), vbDirectory) = "" Then MkDir sSat & vCarp(j)
    Next j

    ' Piezas de la carpeta
    Dim col As New Collection, f As String
    f = Dir(sOrig & "*.sldprt")
    Do While f <> ""
        If Left(f, 2) <> "~$" Then col.Add f
        f = Dir()
    Loop
    If MsgBox("Perfiles de: " & sOrig & vbCrLf & "(" & col.Count & " piezas)" & vbCrLf & vbCrLf & _
              "Destino: " & sSat & " " & Replace(SUBCARPETA, "|", " / ") & vbCrLf & vbCrLf & sCtrl & vbCrLf & "¿Seguir?", _
              vbYesNo + vbQuestion, "Exportar SAT") <> vbYes Then Exit Sub

    logTxt = "Exportar SAT - " & Now & vbCrLf & "Origen: " & sOrig & vbCrLf & logTxt & sCtrl
    Dim i As Long, nOk As Long, nRev As Long, nErr As Long, nTot As Long
    nTot = col.Count
    If SOLO_PRUEBA_N > 0 And SOLO_PRUEBA_N < nTot Then nTot = SOLO_PRUEBA_N
    Silencio True
    On Error GoTo Restaurar
    For i = 1 To nTot
        ProcesarPieza sOrig & col(i), sSat, nOk, nRev, nErr
        DoEvents
    Next i
Restaurar:
    Silencio False
    If Err.Number <> 0 Then MsgBox "Se cortó por un error: " & Err.Description, vbExclamation
    On Error GoTo 0

    Dim lE As Long
    swApp.ActivateDoc3 swAct.GetTitle, False, swDontRebuildActiveDoc, lE
    Lg vbCrLf & "SAT exportados: " & nOk & "   Revisar (no exportados): " & nRev & "   Error: " & nErr
    Dim ff As Integer
    ff = FreeFile
    Open sSat & "log_sat.txt" For Output As #ff
    Print #ff, logTxt
    Close #ff
    MsgBox "Terminado." & vbCrLf & "SAT exportados: " & nOk & "   Revisar: " & nRev & "   Error: " & nErr & vbCrLf & vbCrLf & _
           "Detalle en " & sSat & "log_sat.txt", vbInformation, "Exportar SAT"
End Sub

Sub ProcesarPieza(ByVal sPath As String, ByVal sSat As String, nOk As Long, nRev As Long, nErr As Long)
    Dim swP As SldWorks.ModelDoc2, lE As Long, lW As Long, yaAbierto As Boolean, antes As Collection
    Dim sNom As String, sMed As String, j As Long, q As Long, qRet As Long, problemas As String, sFile As String
    Dim hayCant As Boolean, conErr As Boolean

    sNom = Mid(sPath, InStrRev(sPath, "\") + 1)
    sNom = Left(sNom, InStrRev(sNom, ".") - 1)
    If Excluido(sNom) Then Lg "  [EXCLUIDO] " & sNom: Exit Sub
    Set antes = Titulos()
    Set swP = swApp.GetOpenDocumentByName(sPath)
    yaAbierto = Not swP Is Nothing
    If Not yaAbierto Then Set swP = swApp.OpenDoc6(sPath, swDocPART, swOpenDocOptions_Silent, "", lE, lW)
    If swP Is Nothing Then
        nErr = nErr + 1
        Lg "  [ERROR] " & sNom & ": no se pudo abrir (error " & lE & ")"
        CerrarNuevos antes
        Exit Sub
    End If
    sMed = Medida(LeerProp(swP, "Perfil"))
    If sMed = "" Then sMed = Medida(LeerProp(swP, "Description"))
    conErr = TieneErrores(swP)

    For j = 0 To UBound(vSub)
        q = Val(LeerProp(swP, "Cantidad " & vSub(j)))
        If q > 0 Then
            hayCant = True
            problemas = ""
            If conErr Then problemas = problemas & " la pieza tiene features con error;"
            If mOk(j) Then
                qRet = ContarEnMaestro(j, CodigoBase(sNom))
                If qRet <> q Then problemas = problemas & " en el maestro " & vSuf(j) & " la carpeta """ & CodigoBase(sNom) & """ tiene " & qRet & " y la pieza dice " & q & " (¿volver a correr la 01?);"
            End If
            sFile = sSat & vCarp(j) & "\" & Limpiar(sNom & IIf(sMed <> "", " " & sMed, "") & " Q" & q) & ".SAT"
            If problemas <> "" And (EXIGIR_CONTROL Or conErr) Then
                nRev = nRev + 1
                Lg "  [REVISAR] " & vCarp(j) & "\" & sNom & " (Q" & q & "):" & problemas & " -> NO se exportó"
            Else
                If BORRAR_SAT_VIEJOS Then BorrarViejos sSat & vCarp(j) & "\", Limpiar(sNom)
                lE = 0: lW = 0
                swP.Extension.SaveAs3 sFile, swSaveAsCurrentVersion, swSaveAsOptions_Silent + swSaveAsOptions_Copy, Nothing, Nothing, lE, lW
                If Dir(sFile) <> "" Then
                    nOk = nOk + 1
                    Lg "  [OK] " & vCarp(j) & "\" & Mid(sFile, InStrRev(sFile, "\") + 1) & IIf(problemas <> "", "   (aviso:" & problemas & ")", "")
                Else
                    nErr = nErr + 1
                    Lg "  [ERROR] " & sNom & ": no se pudo guardar el SAT en " & vCarp(j) & " (error " & lE & ")"
                End If
            End If
        End If
    Next j
    If Not hayCant Then Lg "  [SIN CANTIDAD] " & sNom & ": no tiene la propiedad Cantidad <subconjunto> (correr la 01)"

    If Not yaAbierto Then swApp.CloseDoc swP.GetTitle
    CerrarNuevos antes
End Sub

' Cantidad de cuerpos por carpeta de cut list del maestro abierto (si lo está)
Function CargarMaestro(ByVal sTit As String, ByVal j As Long) As Boolean
    Dim md As SldWorks.ModelDoc2
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        If md.GetType = swDocPART And InStr(1, md.GetTitle, sTit, vbTextCompare) = 1 Then Exit Do
        Set md = md.GetNext
    Loop
    If md Is Nothing Then Exit Function
    Set dicM(j) = CreateObject("Scripting.Dictionary")
    JuntarCarpetas md.FirstFeature, True, dicM(j)
    logTxt = logTxt & "Maestro " & vSub(j) & ": " & md.GetTitle & " (" & dicM(j).Count & " carpetas de cut list)" & vbCrLf
    CargarMaestro = True
End Function

Sub JuntarCarpetas(ByVal f As SldWorks.Feature, ByVal nivelSup As Boolean, ByVal d As Object)
    Dim sb As SldWorks.Feature, bf As SldWorks.BodyFolder, k As String
    Do While Not f Is Nothing
        If f.GetTypeName2 = "CutListFolder" Then
            k = LCase(Trim(f.Name))
            If Not d.Exists(k) Then
                Set bf = f.GetSpecificFeature2
                d.Add k, bf.GetBodyCount
            End If
        End If
        Set sb = f.GetFirstSubFeature
        If Not sb Is Nothing Then JuntarCarpetas sb, False, d
        If nivelSup Then
            Set f = f.GetNextFeature
        Else
            Set f = f.GetNextSubFeature
        End If
    Loop
End Sub

Function ContarEnMaestro(ByVal j As Long, ByVal cod As String) As Long
    If dicM(j).Exists(LCase(cod)) Then ContarEnMaestro = dicM(j).Item(LCase(cod))
End Function

' Código de la carpeta del maestro: después del primer " - ", sin el sufijo -E / -H
Function CodigoBase(ByVal sNom As String) As String
    Dim p As Long, cod As String, e As Variant
    p = InStr(sNom, " - ")
    If p > 0 Then cod = Trim(Mid(sNom, p + 3)) Else cod = sNom
    For Each e In vSuf
        If UCase(Right(cod, Len(e) + 1)) = "-" & UCase(e) Then cod = Left(cod, Len(cod) - Len(e) - 1): Exit For
    Next e
    CodigoBase = cod
End Function

' Código = lo que va después del primer " - " del nombre ("10.03.01.01 - LI-H" -> "LI-H").
' Excluido si es exactamente uno de EXCLUIR o eso seguido de "-algo".
Function Excluido(ByVal sNom As String) As Boolean
    Dim p As Long, cod As String, e As Variant
    p = InStr(sNom, " - ")
    If p = 0 Then Exit Function
    cod = UCase(Trim(Mid(sNom, p + 3)))
    For Each e In Split(EXCLUIR, "|")
        If cod = UCase(Trim(e)) Or cod Like UCase(Trim(e)) & "-*" Then Excluido = True: Exit Function
    Next e
End Function

Function ElegirCarpeta() As String
    Dim sh As Object, fo As Object
    Set sh = CreateObject("Shell.Application")
    Set fo = sh.BrowseForFolder(0, "Elegí la carpeta SAT (adentro están E y H)", 0)
    If fo Is Nothing Then Exit Function
    ElegirCarpeta = fo.Self.Path
End Function

Sub Lg(ByVal s As String)
    logTxt = logTxt & s & vbCrLf
End Sub

Function LeerProp(ByVal md As SldWorks.ModelDoc2, ByVal nombre As String) As String
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, sCfg As String
    sCfg = md.ConfigurationManager.ActiveConfiguration.Name
    Set cp = md.Extension.CustomPropertyManager(sCfg)
    cp.Get4 nombre, False, v, r
    If Trim(r) = "" Then
        Set cp = md.Extension.CustomPropertyManager("")
        v = "": r = ""
        cp.Get4 nombre, False, v, r
    End If
    LeerProp = Trim(r)
End Function

Function Medida(ByVal perfil As String) As String
    Dim re As Object, mt As Object
    Set re = CreateObject("VBScript.RegExp")
    re.IgnoreCase = True
    re.Pattern = "(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)"
    If re.Test(perfil) Then
        Set mt = re.Execute(perfil)(0)
        Medida = Replace(mt.SubMatches(0) & "x" & mt.SubMatches(1) & "x" & mt.SubMatches(2), ",", ".")
        Exit Function
    End If
    re.Pattern = "(HEB|HEA|IPE|IPN|UPN|UPE)\s*(\d+)"
    If re.Test(perfil) Then
        Set mt = re.Execute(perfil)(0)
        Medida = UCase(mt.SubMatches(0)) & mt.SubMatches(1)
    End If
End Function

Function TieneErrores(ByVal md As SldWorks.ModelDoc2) As Boolean
    Dim f As SldWorks.Feature, esAviso As Boolean
    Set f = md.FirstFeature
    Do While Not f Is Nothing
        If f.GetErrorCode2(esAviso) <> 0 And Not esAviso Then TieneErrores = True: Exit Function
        Set f = f.GetNextFeature
    Loop
End Function

Sub BorrarViejos(ByVal sDir As String, ByVal sBaseNom As String)
    Dim f As String, col As New Collection, x As Variant
    f = Dir(sDir & sBaseNom & " *.sat")
    Do While f <> ""
        col.Add f
        f = Dir()
    Loop
    On Error Resume Next
    For Each x In col
        Kill sDir & x
    Next x
    On Error GoTo 0
End Sub

Function Limpiar(ByVal s As String) As String
    Dim c As Variant
    For Each c In Array("\", "/", ":", "*", "?", """", "<", ">", "|")
        s = Replace(s, CStr(c), "-")
    Next c
    Limpiar = s
End Function

Function Titulos() As Collection
    Dim c As New Collection, md As SldWorks.ModelDoc2
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        On Error Resume Next
        c.Add md.GetTitle, LCase(md.GetTitle)
        On Error GoTo 0
        Set md = md.GetNext
    Loop
    Set Titulos = c
End Function

Sub CerrarNuevos(ByVal antes As Collection)
    Dim md As SldWorks.ModelDoc2, cerrar As New Collection, t As Variant, x As String
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        x = ""
        On Error Resume Next
        x = antes(LCase(md.GetTitle))
        On Error GoTo 0
        If x = "" Then cerrar.Add md.GetTitle
        Set md = md.GetNext
    Loop
    For Each t In cerrar
        swApp.CloseDoc CStr(t)
    Next t
End Sub

' Modo silencioso: las piezas se abren sin ventana y SolidWorks no redibuja.
' Mucho más rápido. Siempre se vuelve a dejar normal al final (también si hay error).
Sub Silencio(ByVal bActivar As Boolean)
    On Error Resume Next
    swApp.DocumentVisible Not bActivar, swDocPART
    swApp.CommandInProgress = bActivar
    On Error GoTo 0
End Sub
```

## 19_ActualizarUniones.bas

```vba
' ============================================================================
' 19 - ACTUALIZAR UNIONES (CONNECTION ELEMENTS) - RÁPIDA
' ----------------------------------------------------------------------------
' Hace "editar + OK" SOLO en los connection elements que hace falta, porque
' cada uno dispara un rebuild del maestro (~30 s):
'   A) Si preseleccionás en el árbol los connection elements ORIGINALES que
'      cambiaste (uno por tipo de unión), actualiza solo esos.
'   B) Sin selección: toma los connection elements de nivel superior (no las
'      copias de los patrones, que copian a su original) cuya pieza de origen
'      es MÁS NUEVA que el maestro guardado, y de cada pieza de origen
'      actualiza UNO solo.
' Antes de empezar muestra cuántos va a actualizar y cuánto va a tardar.
' Sin suprimir/reactivar (eso era lo que la hacía eterna). No guarda.
' Log: log_connection_elements.txt junto al maestro.
' Uso: maestro abierto y activo -> (opcional) seleccionar los CE -> correr.
'      Después Ctrl+Q, 21 (reparar Indents) y guardar.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const UNO_POR_ORIGEN As Boolean = True    ' modo B: uno por pieza de origen (las copias lo siguen)
Const SEG_POR_REBUILD As Double = 30      ' para estimar el tiempo (lo que tarda un Ctrl+Q)
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swModel As SldWorks.ModelDoc2
Dim logTxt As String

Sub main()
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "Abrí el maestro primero.": Exit Sub
    If swModel.GetType <> swDocPART Then MsgBox "El documento activo debe ser el part maestro.": Exit Sub
    logTxt = "Actualizar uniones - " & swModel.GetTitle & " - " & Now & vbCrLf

    Dim col As New Collection, sModo As String
    ' --- A) preselección
    Dim sm As SldWorks.SelectionMgr, i As Long, o As Object, f As SldWorks.Feature
    Set sm = swModel.SelectionManager
    For i = 1 To sm.GetSelectedObjectCount2(-1)
        Set o = sm.GetSelectedObject6(i, -1)
        If TypeOf o Is SldWorks.Feature Then
            Set f = o
            If EsCE(f) Then col.Add f
        End If
    Next i
    If col.Count > 0 Then
        sModo = "seleccionados en el árbol"
    Else
        ' --- B) automáticos
        sModo = "piezas de origen más nuevas que el maestro"
        Candidatos col
    End If

    If col.Count = 0 Then
        Lg "No hay connection elements para actualizar (" & sModo & ")."
        SaveLog
        MsgBox "No hay connection elements para actualizar." & vbCrLf & vbCrLf & _
               "Si cambiaste piezas de unión y no las detecta, seleccioná en el árbol el connection element" & vbCrLf & _
               "ORIGINAL de cada tipo que cambiaste y volvé a correr.", vbInformation, "Actualizar uniones"
        Exit Sub
    End If

    Dim sLista As String
    For i = 1 To col.Count
        sLista = sLista & "  - " & col(i).Name & vbCrLf
        If i = 15 And col.Count > 15 Then sLista = sLista & "  ... y " & col.Count - 15 & " más" & vbCrLf: Exit For
    Next i
    If MsgBox("Se van a actualizar " & col.Count & " connection elements (" & sModo & "):" & vbCrLf & sLista & vbCrLf & _
              "Tiempo estimado: ~" & Format(col.Count * SEG_POR_REBUILD / 60, "0") & " min." & vbCrLf & vbCrLf & "¿Seguir?", _
              vbYesNo + vbQuestion, "Actualizar uniones") <> vbYes Then Exit Sub

    Dim nOk As Long, nErr As Long, t As Double
    swApp.CommandInProgress = True
    For i = 1 To col.Count
        Set f = col(i)
        t = Timer
        If EditarOK(f) Then
            nOk = nOk + 1
            Lg "  [OK] " & f.Name & "  (" & Format(Timer - t, "0") & " s)"
        Else
            nErr = nErr + 1
            Lg "  [NO SE PUDO] " & f.Name & ": hacerlo a mano (Edit Feature > OK)"
        End If
        DoEvents
    Next i
    swApp.CommandInProgress = False

    Lg "Actualizados: " & nOk & "   Sin actualizar: " & nErr
    SaveLog
    MsgBox "Listo. Actualizados: " & nOk & "   Sin actualizar: " & nErr & vbCrLf & vbCrLf & _
           "Ahora: Ctrl+Q, 21 (reparar Indents) y guardar." & vbCrLf & "Detalle en log_connection_elements.txt", _
           vbInformation, "Actualizar uniones"
End Sub

' Editar + OK por API (sin suprimir / reactivar)
Function EditarOK(ByVal f As SldWorks.Feature) As Boolean
    Dim d As Object
    On Error Resume Next
    Set d = f.GetDefinition
    If d Is Nothing Then Exit Function
    d.AccessSelections swModel, Nothing
    Err.Clear
    EditarOK = f.ModifyDefinition(d, swModel, Nothing)
    If Not EditarOK Then d.ReleaseSelectionAccess
    Err.Clear
    On Error GoTo 0
End Function

' Connection elements de nivel superior cuya pieza de origen es más nueva que el maestro
Sub Candidatos(ByVal col As Collection)
    Dim f As SldWorks.Feature, sOrig As String, dMae As Date, vistos As Object, nTot As Long
    Set vistos = CreateObject("Scripting.Dictionary")
    On Error Resume Next
    dMae = FileDateTime(swModel.GetPathName)
    On Error GoTo 0
    Set f = swModel.FirstFeature
    Do While Not f Is Nothing                    ' solo nivel superior: las copias de patrones no
        If EsCE(f) Then
            nTot = nTot + 1
            sOrig = Origen(f)
            If sOrig <> "" Then
                If MasNuevo(sOrig, dMae) Then
                    If Not UNO_POR_ORIGEN Then
                        col.Add f
                    ElseIf Not vistos.Exists(LCase(sOrig)) Then
                        vistos.Add LCase(sOrig), True
                        col.Add f
                        Lg "  origen modificado: " & sOrig & "  -> se actualiza " & f.Name
                    End If
                End If
            End If
        End If
        Set f = f.GetNextFeature
    Loop
    Lg "Connection elements de nivel superior: " & nTot & "   A actualizar: " & col.Count
End Sub

Function EsCE(ByVal f As SldWorks.Feature) As Boolean
    Dim t As String
    t = LCase(f.GetTypeName2)
    If InStr(t, "pattern") > 0 Or InStr(t, "folder") > 0 Or InStr(t, "mirror") > 0 Then Exit Function
    EsCE = (t = "stockinstancefeat") Or (f.Name Like "Connection Element*")
End Function

' Ruta de la pieza de origen del connection element (primera referencia externa)
Function Origen(ByVal f As SldWorks.Feature) As String
    Dim oF As Object, vMod As Variant, vComp As Variant, vFeat As Variant, vData As Variant
    Dim vSt As Variant, vRef As Variant, vFC As Variant, cfgOpt As Long, j As Long
    Set oF = f
    On Error Resume Next
    oF.ListExternalFileReferences2 vMod, vComp, vFeat, vData, vSt, vRef, vFC, cfgOpt
    If IsArray(vMod) Then
        For j = 0 To UBound(vMod)
            If LCase(Right(CStr(vMod(j)), 7)) = ".sldprt" Then Origen = CStr(vMod(j)): Exit For
        Next j
    End If
    Err.Clear
    On Error GoTo 0
End Function

Function MasNuevo(ByVal sPath As String, ByVal dRef As Date) As Boolean
    Dim d As Date
    On Error Resume Next
    d = FileDateTime(sPath)
    If Err.Number = 0 Then MasNuevo = (d > dRef)
    Err.Clear
    On Error GoTo 0
End Function

Sub Lg(ByVal s As String)
    logTxt = logTxt & s & vbCrLf
End Sub

Sub SaveLog()
    Dim pth As String, ff As Integer
    pth = swModel.GetPathName
    If pth = "" Then pth = Environ("TEMP") & "\" Else pth = Left(pth, InStrRev(pth, "\"))
    ff = FreeFile
    Open pth & "log_connection_elements.txt" For Output As #ff
    Print #ff, logTxt
    Close #ff
End Sub
```

## 19_ExportarSAT.bas

```vba
' ============================================================================
' 19 - EXPORTAR PERFILES A SAT (ACIS) POR SUBCONJUNTO, CON CANTIDAD
' ----------------------------------------------------------------------------
' Trabaja con los ENSAMBLES QUE YA ESTÁN ABIERTOS (Encastre / Horquilla):
'   1) Reconoce cada ensamble por su nombre (SUBCONJ: "Encastre", "Horquilla").
'   2) Cuenta cuántas veces aparece cada pieza (todos los niveles, sin las
'      suprimidas) = cantidad para UNA unidad de ese ensamble.
'   3) Solo toma los PERFILES (piezas con LENGTH > 0 o en la carpeta ".01 - Perfiles").
'   4) Control "todo bien" de cada perfil antes de exportar:
'        - la cantidad del ensamble coincide con la propiedad
'          "Cantidad <subconjunto>" que cargó la 01 desde el maestro;
'        - la pieza no tiene features con error.
'      Si algo no coincide NO se exporta y queda en el log como [REVISAR].
'   5) Guarda cada perfil como SAT en <carpeta elegida>\<subconjunto>\ con el
'      nombre:  <archivo> <perfil> Q<cantidad>.SAT
'      Ej.:  10.03.01.01 - BC 80x80x6.35 Q16.SAT
' Abre cada pieza de a una (ya está en memoria por el ensamble), exporta y
' cierra su ventana. No modifica ni guarda las piezas.
' Log: log_sat.txt en la carpeta elegida.
' Uso: abrir los ensambles Encastre y Horquilla, correr y elegir la carpeta SAT.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const SUBCONJ As String = "Encastre|Horquilla"      ' texto que identifica cada ensamble (y nombre de subcarpeta)
Const CARPETA_PERFILES As String = ".01 - Perfiles"  ' también se toma como perfil lo que está en esta carpeta
Const EXIGIR_CANTIDAD_OK As Boolean = True           ' False = exporta aunque no coincida la cantidad (avisa igual)
Const BORRAR_SAT_VIEJOS As Boolean = True            ' borra los SAT anteriores de la misma pieza (otra Q)
Const SOLO_PRUEBA_N As Long = 0                      ' >0 = exportar solo los primeros N (para probar)
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim logTxt As String
Dim nOk As Long, nRev As Long, nErr As Long, nExp As Long

Sub main()
    Set swApp = Application.SldWorks
    Dim swAct As SldWorks.ModelDoc2
    Set swAct = swApp.ActiveDoc

    ' Ensambles abiertos que se reconocen por nombre
    Dim vS As Variant, md As SldWorks.ModelDoc2, i As Long, j As Long
    Dim asm As New Collection, nom As New Collection
    vS = Split(SUBCONJ, "|")
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        If md.GetType = swDocASSEMBLY Then
            For j = 0 To UBound(vS)
                If InStr(1, md.GetTitle, Trim(vS(j)), vbTextCompare) > 0 Then
                    asm.Add md: nom.Add Trim(vS(j))
                End If
            Next j
        End If
        Set md = md.GetNext
    Loop
    If asm.Count = 0 Then
        MsgBox "No hay ensambles abiertos cuyo nombre contenga " & Replace(SUBCONJ, "|", " o ") & "." & vbCrLf & _
               "Abrí los ensambles y volvé a correr.": Exit Sub
    End If

    Dim sLista As String
    For i = 1 To asm.Count
        sLista = sLista & "  - " & nom(i) & ": " & asm(i).GetTitle & vbCrLf
    Next i
    Dim sBase As String
    sBase = ElegirCarpeta(CarpetaDe(swAct))
    If sBase = "" Then Exit Sub
    If Right(sBase, 1) <> "\" Then sBase = sBase & "\"
    If MsgBox("Ensambles encontrados:" & vbCrLf & sLista & vbCrLf & "Se exportan los perfiles a:" & vbCrLf & sBase & "<subconjunto>\" & _
              vbCrLf & vbCrLf & "¿Seguir?", vbYesNo + vbQuestion, "Exportar SAT") <> vbYes Then Exit Sub

    logTxt = "Exportar SAT - " & Now & vbCrLf
    For i = 1 To asm.Count
        ProcesarEnsamble asm(i), CStr(nom(i)), sBase
    Next i

    Dim lE As Long
    If Not swAct Is Nothing Then swApp.ActivateDoc3 swAct.GetTitle, False, swDontRebuildActiveDoc, lE
    Lg vbCrLf & "Exportados: " & nOk & "   Revisar (no exportados): " & nRev & "   Error: " & nErr
    GuardarLog sBase
    MsgBox "Terminado." & vbCrLf & "Exportados: " & nOk & "   Revisar: " & nRev & "   Error: " & nErr & vbCrLf & vbCrLf & _
           "Detalle en " & sBase & "log_sat.txt", vbInformation, "Exportar SAT"
End Sub

Sub ProcesarEnsamble(ByVal swA As SldWorks.ModelDoc2, ByVal sSub As String, ByVal sBase As String)
    Dim swAsm As SldWorks.AssemblyDoc, vC As Variant, comp As SldWorks.Component2, i As Long
    Dim cuenta As Object, docs As Object, sPath As String, k As Variant, sDest As String
    Lg vbCrLf & "== " & sSub & ": " & swA.GetTitle
    Set swAsm = swA
    swAsm.ResolveAllLightWeightComponents False
    Set cuenta = CreateObject("Scripting.Dictionary")
    Set docs = CreateObject("Scripting.Dictionary")
    vC = swAsm.GetComponents(False)              ' todos los niveles
    If IsEmpty(vC) Then Lg "  (sin componentes)": Exit Sub
    For i = 0 To UBound(vC)
        Set comp = vC(i)
        If Not comp.IsSuppressed Then
            sPath = comp.GetPathName
            If LCase(Right(sPath, 7)) = ".sldprt" Then
                cuenta(LCase(sPath)) = cuenta(LCase(sPath)) + 1
                If Not docs.Exists(LCase(sPath)) Then docs.Add LCase(sPath), sPath
            End If
        End If
    Next i

    sDest = sBase & sSub & "\"
    If Dir(sDest, vbDirectory) = "" Then MkDir sDest

    For Each k In cuenta.Keys
        If SOLO_PRUEBA_N > 0 And nExp >= SOLO_PRUEBA_N Then Exit For
        ExportarPerfil CStr(docs(k)), CLng(cuenta(k)), sSub, sDest
    Next k
End Sub

Sub ExportarPerfil(ByVal sPath As String, ByVal qAsm As Long, ByVal sSub As String, ByVal sDest As String)
    Dim swP As SldWorks.ModelDoc2, lE As Long, lW As Long, yaVisible As Boolean
    Dim sLen As String, sPerfil As String, sCantEsp As String, sNomArch As String, sBaseNom As String
    Dim sMed As String, sFile As String, problemas As String

    sNomArch = Mid(sPath, InStrRev(sPath, "\") + 1)
    sBaseNom = Left(sNomArch, InStrRev(sNomArch, ".") - 1)

    Set swP = swApp.GetOpenDocumentByName(sPath)
    If swP Is Nothing Then
        Set swP = swApp.OpenDoc6(sPath, swDocPART, swOpenDocOptions_Silent, "", lE, lW)
        yaVisible = False                       ' la abrió la macro: se cierra al final
    Else
        yaVisible = swP.Visible                 ' en memoria por el ensamble: solo se cierra la ventana si la abre la macro
    End If
    If swP Is Nothing Then
        nErr = nErr + 1: Lg "  [ERROR] " & sNomArch & ": no se pudo abrir": Exit Sub
    End If

    ' ¿Es perfil?
    sLen = LeerProp(swP, "LENGTH")
    If Val(Replace(sLen, ",", ".")) <= 0 And InStr(1, sPath, CARPETA_PERFILES, vbTextCompare) = 0 Then
        If Not yaVisible And swP.Visible Then swApp.CloseDoc swP.GetTitle
        Exit Sub
    End If

    nExp = nExp + 1
    swApp.ActivateDoc3 swP.GetTitle, False, swDontRebuildActiveDoc, lE

    ' Controles
    sCantEsp = LeerProp(swP, "Cantidad " & sSub)
    If sCantEsp = "" Then
        problemas = problemas & " sin propiedad ""Cantidad " & sSub & """ para comparar;"
        If EXIGIR_CANTIDAD_OK Then problemas = problemas & " (no se puede verificar)"
    ElseIf Val(sCantEsp) <> qAsm Then
        problemas = problemas & " cantidad en el ensamble " & qAsm & " <> maestro " & sCantEsp & ";"
    End If
    If TieneErrores(swP) Then problemas = problemas & " la pieza tiene features con error;"

    sPerfil = LeerProp(swP, "Perfil")
    If sPerfil = "" Then sPerfil = LeerProp(swP, "Description")
    sMed = Medida(sPerfil)
    sFile = sDest & Limpiar(sBaseNom & IIf(sMed <> "", " " & sMed, "") & " Q" & qAsm) & ".SAT"

    If problemas <> "" And (EXIGIR_CANTIDAD_OK Or InStr(problemas, "error") > 0) Then
        nRev = nRev + 1
        Lg "  [REVISAR] " & sNomArch & " (Q" & qAsm & "):" & problemas & " -> NO se exportó"
    Else
        If BORRAR_SAT_VIEJOS Then BorrarViejos sDest, Limpiar(sBaseNom)
        swP.Extension.SaveAs3 sFile, swSaveAsCurrentVersion, swSaveAsOptions_Silent + swSaveAsOptions_Copy, Nothing, Nothing, lE, lW
        If Dir(sFile) <> "" Then
            nOk = nOk + 1
            Lg "  [OK] " & Mid(sFile, InStrRev(sFile, "\") + 1) & IIf(problemas <> "", "   (aviso:" & problemas & ")", "")
        Else
            nErr = nErr + 1
            Lg "  [ERROR] " & sNomArch & ": no se pudo guardar el SAT (error " & lE & ")"
        End If
    End If

    ' Cerrar la ventana si la abrió la macro (la pieza sigue en memoria por el ensamble)
    If Not yaVisible Then swApp.CloseDoc swP.GetTitle
End Sub

' Propiedad de la configuración activa y, si no está, la del archivo (valor evaluado)
Function LeerProp(ByVal md As SldWorks.ModelDoc2, ByVal nombre As String) As String
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, sCfg As String
    sCfg = md.ConfigurationManager.ActiveConfiguration.Name
    Set cp = md.Extension.CustomPropertyManager(sCfg)
    cp.Get4 nombre, False, v, r
    If Trim(r) = "" Then
        Set cp = md.Extension.CustomPropertyManager("")
        v = "": r = ""
        cp.Get4 nombre, False, v, r
    End If
    LeerProp = Trim(r)
End Function

' "Perfil estructural 80x80x6,35" -> "80x80x6.35"; "HEB 120" -> "HEB120"
Function Medida(ByVal perfil As String) As String
    Dim re As Object, mt As Object
    Set re = CreateObject("VBScript.RegExp")
    re.IgnoreCase = True
    re.Pattern = "(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)"
    If re.Test(perfil) Then
        Set mt = re.Execute(perfil)(0)
        Medida = Replace(mt.SubMatches(0) & "x" & mt.SubMatches(1) & "x" & mt.SubMatches(2), ",", ".")
        Exit Function
    End If
    re.Pattern = "(HEB|HEA|IPE|IPN|UPN|UPE)\s*(\d+)"
    If re.Test(perfil) Then
        Set mt = re.Execute(perfil)(0)
        Medida = UCase(mt.SubMatches(0)) & mt.SubMatches(1)
    End If
End Function

Function TieneErrores(ByVal md As SldWorks.ModelDoc2) As Boolean
    Dim f As SldWorks.Feature, esAviso As Boolean
    Set f = md.FirstFeature
    Do While Not f Is Nothing
        If f.GetErrorCode2(esAviso) <> 0 And Not esAviso Then TieneErrores = True: Exit Function
        Set f = f.GetNextFeature
    Loop
End Function

' Borra "<base> *.SAT" de la carpeta (versiones anteriores con otra cantidad)
Sub BorrarViejos(ByVal sDir As String, ByVal sBaseNom As String)
    Dim f As String, col As New Collection, x As Variant
    f = Dir(sDir & sBaseNom & " *.sat")
    Do While f <> ""
        col.Add f
        f = Dir()
    Loop
    On Error Resume Next
    For Each x In col
        Kill sDir & x
    Next x
    On Error GoTo 0
End Sub

Function Limpiar(ByVal s As String) As String
    Dim c As Variant
    For Each c In Array("\", "/", ":", "*", "?", """", "<", ">", "|")
        s = Replace(s, CStr(c), "-")
    Next c
    Limpiar = s
End Function

Function CarpetaDe(ByVal md As SldWorks.ModelDoc2) As String
    If md Is Nothing Then Exit Function
    If md.GetPathName = "" Then Exit Function
    CarpetaDe = Left(md.GetPathName, InStrRev(md.GetPathName, "\") - 1)
End Function

Function ElegirCarpeta(ByVal sIni As String) As String
    Dim sh As Object, fo As Object
    Set sh = CreateObject("Shell.Application")
    If sIni = "" Then
        Set fo = sh.BrowseForFolder(0, "Elegí la carpeta SAT (adentro se crean Encastre y Horquilla)", 0)
    Else
        Set fo = sh.BrowseForFolder(0, "Elegí la carpeta SAT (adentro se crean Encastre y Horquilla)", 0, sIni)
    End If
    If fo Is Nothing Then Exit Function
    ElegirCarpeta = fo.Self.Path
End Function

Sub Lg(ByVal s As String)
    logTxt = logTxt & s & vbCrLf
End Sub

Sub GuardarLog(ByVal sBase As String)
    Dim ff As Integer
    ff = FreeFile
    Open sBase & "log_sat.txt" For Output As #ff
    Print #ff, logTxt
    Close #ff
End Sub
```

## 20_ActualizarCarpetas.bas

```vba
' ============================================================================
' 20 - ACTUALIZAR (REBUILD + GUARDAR) TODAS LAS PIEZAS DE LAS CARPETAS
' ----------------------------------------------------------------------------
' Para que los cambios del maestro lleguen a las piezas derivadas sin abrirlas
' una por una.
' Abrí una pieza de cada carpeta que quieras actualizar (por ejemplo una de
' ".01 - Perfiles", una de ".02 - Gussets", una de ".03 - Bridas") y corré.
'   1) Toma la carpeta de cada PART abierto (sin repetir).
'   2) Cada .SLDPRT de esas carpetas que NO esté abierto: lo abre en silencio,
'      rebuild forzado, revisa errores, guarda y cierra (también cierra lo que
'      se haya cargado al abrirlo).
'   3) Las piezas que ya tenés abiertas (por ejemplo los maestros) no se tocan:
'      esas reconstruilas y guardalas vos.
' Log: log_actualizar.txt en cada carpeta, con [OK] / [REVISAR] (quedó con
' errores después del rebuild) / [ERROR] (no abrió o no guardó).
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const GUARDAR As Boolean = True           ' False = solo reconstruye y revisa (no guarda)
Const SOLO_PRUEBA_N As Long = 0           ' >0 = solo las primeras N piezas por carpeta
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim logTxt As String

Sub main()
    Set swApp = Application.SldWorks

    ' Carpetas de los parts abiertos
    Dim carpetas As Object, md As SldWorks.ModelDoc2, p As String, sLista As String, k As Variant, nTot As Long
    Set carpetas = CreateObject("Scripting.Dictionary")
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        If md.GetType = swDocPART And md.Visible And md.GetPathName <> "" Then
            p = Left(md.GetPathName, InStrRev(md.GetPathName, "\"))
            If Not carpetas.Exists(LCase(p)) Then carpetas.Add LCase(p), p
        End If
        Set md = md.GetNext
    Loop
    If carpetas.Count = 0 Then MsgBox "Abrí al menos una pieza de cada carpeta que quieras actualizar.": Exit Sub
    For Each k In carpetas.Keys
        sLista = sLista & "  - " & NombreCarpeta(carpetas(k)) & "  (" & ContarPartes(carpetas(k)) & " piezas)" & vbCrLf
        nTot = nTot + ContarPartes(carpetas(k))
    Next k

    If MsgBox("Se reconstruyen" & IIf(GUARDAR, " y guardan", "") & " hasta " & nTot & " piezas de:" & vbCrLf & sLista & vbCrLf & _
              "Las piezas que ya están abiertas no se tocan." & vbCrLf & vbCrLf & _
              "Antes: el maestro tiene que estar actualizado y guardado." & vbCrLf & "¿Seguir?", _
              vbYesNo + vbQuestion, "Actualizar carpetas") <> vbYes Then Exit Sub

    Dim nOk As Long, nRev As Long, nErr As Long, nSalt As Long, f As String, col As Collection, i As Long, n As Long, ff As Integer
    Silencio True
    On Error GoTo Restaurar
    For Each k In carpetas.Keys
        logTxt = "Actualizar carpeta - " & Now & vbCrLf & carpetas(k) & vbCrLf
        Set col = New Collection
        f = Dir(carpetas(k) & "*.sldprt")
        Do While f <> ""
            If Left(f, 2) <> "~$" Then col.Add f
            f = Dir()
        Loop
        n = col.Count
        If SOLO_PRUEBA_N > 0 And SOLO_PRUEBA_N < n Then n = SOLO_PRUEBA_N
        For i = 1 To n
            Select Case Actualizar(carpetas(k) & col(i))
                Case 0: nOk = nOk + 1
                Case 1: nRev = nRev + 1
                Case 2: nErr = nErr + 1
                Case 3: nSalt = nSalt + 1
            End Select
            DoEvents
        Next i
        ff = FreeFile
        Open carpetas(k) & "log_actualizar.txt" For Output As #ff
        Print #ff, logTxt
        Close #ff
    Next k
Restaurar:
    Silencio False
    If Err.Number <> 0 Then MsgBox "Se cortó por un error: " & Err.Description, vbExclamation
    On Error GoTo 0

    MsgBox "Terminado." & vbCrLf & "OK: " & nOk & "   Revisar: " & nRev & "   Error: " & nErr & _
           "   Abiertas (no tocadas): " & nSalt & vbCrLf & vbCrLf & _
           "Detalle en log_actualizar.txt de cada carpeta.", vbInformation, "Actualizar carpetas"
End Sub

' 0 = OK, 1 = quedó con errores, 2 = no abrió / no guardó, 3 = ya estaba abierta (no se toca)
Function Actualizar(ByVal sPath As String) As Long
    Dim swP As SldWorks.ModelDoc2, lE As Long, lW As Long, antes As Collection, sNom As String, sErr As String
    sNom = Mid(sPath, InStrRev(sPath, "\") + 1)
    If Not swApp.GetOpenDocumentByName(sPath) Is Nothing Then
        Lg "  [ABIERTA, no se tocó] " & sNom
        Actualizar = 3
        Exit Function
    End If

    Set antes = Titulos()
    Set swP = swApp.OpenDoc6(sPath, swDocPART, swOpenDocOptions_Silent, "", lE, lW)
    If swP Is Nothing Then
        Lg "  [ERROR] " & sNom & ": no se pudo abrir (error " & lE & ")"
        Actualizar = 2
        CerrarNuevos antes
        Exit Function
    End If

    swP.ForceRebuild3 False
    sErr = Errores(swP)
    If GUARDAR Then
        lE = 0: lW = 0
        swP.Save3 swSaveAsOptions_Silent, lE, lW
        If lE <> 0 Then
            Lg "  [ERROR] " & sNom & ": no se pudo guardar (error " & lE & ")"
            Actualizar = 2
        End If
    End If
    If Actualizar = 0 Then
        If sErr <> "" Then
            Lg "  [REVISAR] " & sNom & ": quedó con errores ->" & sErr
            Actualizar = 1
        Else
            Lg "  [OK] " & sNom
        End If
    End If

    swApp.CloseDoc swP.GetTitle
    CerrarNuevos antes
End Function

Function Errores(ByVal md As SldWorks.ModelDoc2) As String
    Dim f As SldWorks.Feature, esAviso As Boolean, cod As Long
    Set f = md.FirstFeature
    Do While Not f Is Nothing
        cod = f.GetErrorCode2(esAviso)
        If cod <> 0 And Not esAviso Then Errores = Errores & " " & f.Name & " (" & f.GetTypeName2 & ");"
        Set f = f.GetNextFeature
    Loop
End Function

Function ContarPartes(ByVal sDir As String) As Long
    Dim f As String
    f = Dir(sDir & "*.sldprt")
    Do While f <> ""
        If Left(f, 2) <> "~$" Then ContarPartes = ContarPartes + 1
        f = Dir()
    Loop
End Function

Function NombreCarpeta(ByVal sDir As String) As String
    Dim s As String
    s = sDir
    If Right(s, 1) = "\" Then s = Left(s, Len(s) - 1)
    NombreCarpeta = Mid(s, InStrRev(s, "\") + 1)
End Function

Function Titulos() As Collection
    Dim c As New Collection, md As SldWorks.ModelDoc2
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        On Error Resume Next
        c.Add md.GetTitle, LCase(md.GetTitle)
        On Error GoTo 0
        Set md = md.GetNext
    Loop
    Set Titulos = c
End Function

Sub CerrarNuevos(ByVal antes As Collection)
    Dim md As SldWorks.ModelDoc2, cerrar As New Collection, t As Variant, x As String
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        x = ""
        On Error Resume Next
        x = antes(LCase(md.GetTitle))
        On Error GoTo 0
        If x = "" Then cerrar.Add md.GetTitle
        Set md = md.GetNext
    Loop
    For Each t In cerrar
        swApp.CloseDoc CStr(t)
    Next t
End Sub

' Modo silencioso: piezas sin ventana y sin redibujar (se restaura siempre al final)
Sub Silencio(ByVal bActivar As Boolean)
    On Error Resume Next
    swApp.DocumentVisible Not bActivar, swDocPART
    swApp.CommandInProgress = bActivar
    On Error GoTo 0
End Sub

Sub Lg(ByVal s As String)
    logTxt = logTxt & s & vbCrLf
End Sub
```

## 20_ExportarSTEP.bas

```vba
' ============================================================================
' 20 - EXPORTAR GUSSETS Y BRIDAS A STEP POR SUBCONJUNTO, CON CANTIDAD
' ----------------------------------------------------------------------------
' Igual que la 19, pero para las CHAPAS (gussets y bridas) y en STEP:
'   1) Trabaja con los ensambles ABIERTOS cuyo nombre contiene "Encastre" /
'      "Horquilla" y cuenta cada pieza (todos los niveles, sin suprimidas).
'   2) Toma las piezas que NO son perfiles: sin LENGTH, o que están en
'      ".02 - Gussets" / ".03 - Bridas".
'   3) Controla que la cantidad coincida con "Cantidad <subconjunto>" (del
'      maestro) y que la pieza no tenga errores; si no, [REVISAR] y no exporta.
'   4) Guarda en <carpeta elegida>\<subconjunto>\ con el MISMO nombre del archivo:
'      Ej.:  10.03.01.02 - G1.STEP   (la cantidad queda en el log)
' La versión de STEP (AP203/AP214/AP242) se toma de Tools > Options > Export.
' No modifica ni guarda las piezas. Log: log_step.txt en la carpeta elegida.
' Uso: abrir los ensambles Encastre y Horquilla, correr y elegir la carpeta STEP.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const SUBCONJ As String = "Encastre|Horquilla"      ' texto que identifica cada ensamble (y nombre de subcarpeta)
Const CARPETAS_CHAPAS As String = ".02 - Gussets|.03 - Bridas"   ' también se toma como chapa lo que está en estas carpetas
Const EXIGIR_CANTIDAD_OK As Boolean = True           ' False = exporta aunque no coincida la cantidad (avisa igual)
Const BORRAR_STEP_VIEJOS As Boolean = False          ' (no hace falta: el nombre no cambia, se sobrescribe)
Const SOLO_PRUEBA_N As Long = 0                      ' >0 = exportar solo los primeros N (para probar)
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim logTxt As String
Dim nOk As Long, nRev As Long, nErr As Long, nExp As Long

Sub main()
    Set swApp = Application.SldWorks
    Dim swAct As SldWorks.ModelDoc2
    Set swAct = swApp.ActiveDoc

    ' Ensambles abiertos que se reconocen por nombre
    Dim vS As Variant, md As SldWorks.ModelDoc2, i As Long, j As Long
    Dim asm As New Collection, nom As New Collection
    vS = Split(SUBCONJ, "|")
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        If md.GetType = swDocASSEMBLY Then
            For j = 0 To UBound(vS)
                If InStr(1, md.GetTitle, Trim(vS(j)), vbTextCompare) > 0 Then
                    asm.Add md: nom.Add Trim(vS(j))
                End If
            Next j
        End If
        Set md = md.GetNext
    Loop
    If asm.Count = 0 Then
        MsgBox "No hay ensambles abiertos cuyo nombre contenga " & Replace(SUBCONJ, "|", " o ") & "." & vbCrLf & _
               "Abrí los ensambles y volvé a correr.": Exit Sub
    End If

    Dim sLista As String
    For i = 1 To asm.Count
        sLista = sLista & "  - " & nom(i) & ": " & asm(i).GetTitle & vbCrLf
    Next i
    Dim sBase As String
    sBase = ElegirCarpeta(CarpetaDe(swAct))
    If sBase = "" Then Exit Sub
    If Right(sBase, 1) <> "\" Then sBase = sBase & "\"
    If MsgBox("Ensambles encontrados:" & vbCrLf & sLista & vbCrLf & "Se exportan los gussets y bridas a:" & vbCrLf & sBase & "<subconjunto>\" & _
              vbCrLf & vbCrLf & "¿Seguir?", vbYesNo + vbQuestion, "Exportar STEP") <> vbYes Then Exit Sub

    logTxt = "Exportar STEP - " & Now & vbCrLf
    For i = 1 To asm.Count
        ProcesarEnsamble asm(i), CStr(nom(i)), sBase
    Next i

    Dim lE As Long
    If Not swAct Is Nothing Then swApp.ActivateDoc3 swAct.GetTitle, False, swDontRebuildActiveDoc, lE
    Lg vbCrLf & "Exportados: " & nOk & "   Revisar (no exportados): " & nRev & "   Error: " & nErr
    GuardarLog sBase
    MsgBox "Terminado." & vbCrLf & "Exportados: " & nOk & "   Revisar: " & nRev & "   Error: " & nErr & vbCrLf & vbCrLf & _
           "Detalle en " & sBase & "log_step.txt", vbInformation, "Exportar STEP"
End Sub

Sub ProcesarEnsamble(ByVal swA As SldWorks.ModelDoc2, ByVal sSub As String, ByVal sBase As String)
    Dim swAsm As SldWorks.AssemblyDoc, vC As Variant, comp As SldWorks.Component2, i As Long
    Dim cuenta As Object, docs As Object, sPath As String, k As Variant, sDest As String
    Lg vbCrLf & "== " & sSub & ": " & swA.GetTitle
    Set swAsm = swA
    swAsm.ResolveAllLightWeightComponents False
    Set cuenta = CreateObject("Scripting.Dictionary")
    Set docs = CreateObject("Scripting.Dictionary")
    vC = swAsm.GetComponents(False)              ' todos los niveles
    If IsEmpty(vC) Then Lg "  (sin componentes)": Exit Sub
    For i = 0 To UBound(vC)
        Set comp = vC(i)
        If Not comp.IsSuppressed Then
            sPath = comp.GetPathName
            If LCase(Right(sPath, 7)) = ".sldprt" Then
                cuenta(LCase(sPath)) = cuenta(LCase(sPath)) + 1
                If Not docs.Exists(LCase(sPath)) Then docs.Add LCase(sPath), sPath
            End If
        End If
    Next i

    sDest = sBase & sSub & "\"
    If Dir(sDest, vbDirectory) = "" Then MkDir sDest

    For Each k In cuenta.Keys
        If SOLO_PRUEBA_N > 0 And nExp >= SOLO_PRUEBA_N Then Exit For
        ExportarChapa CStr(docs(k)), CLng(cuenta(k)), sSub, sDest
    Next k
End Sub

Sub ExportarChapa(ByVal sPath As String, ByVal qAsm As Long, ByVal sSub As String, ByVal sDest As String)
    Dim swP As SldWorks.ModelDoc2, lE As Long, lW As Long, yaVisible As Boolean
    Dim sLen As String, sCantEsp As String, sNomArch As String, sBaseNom As String
    Dim sMed As String, sFile As String, problemas As String

    sNomArch = Mid(sPath, InStrRev(sPath, "\") + 1)
    sBaseNom = Left(sNomArch, InStrRev(sNomArch, ".") - 1)

    Set swP = swApp.GetOpenDocumentByName(sPath)
    If swP Is Nothing Then
        Set swP = swApp.OpenDoc6(sPath, swDocPART, swOpenDocOptions_Silent, "", lE, lW)
        yaVisible = False                       ' la abrió la macro: se cierra al final
    Else
        yaVisible = swP.Visible                 ' en memoria por el ensamble: solo se cierra la ventana si la abre la macro
    End If
    If swP Is Nothing Then
        nErr = nErr + 1: Lg "  [ERROR] " & sNomArch & ": no se pudo abrir": Exit Sub
    End If

    ' ¿Es chapa (gusset / brida)?
    sLen = LeerProp(swP, "LENGTH")
    If Val(Replace(sLen, ",", ".")) > 0 And Not EnCarpetaChapas(sPath) Then
        If Not yaVisible And swP.Visible Then swApp.CloseDoc swP.GetTitle
        Exit Sub
    End If

    nExp = nExp + 1
    swApp.ActivateDoc3 swP.GetTitle, False, swDontRebuildActiveDoc, lE

    ' Controles
    sCantEsp = LeerProp(swP, "Cantidad " & sSub)
    If sCantEsp = "" Then
        problemas = problemas & " sin propiedad ""Cantidad " & sSub & """ para comparar;"
        If EXIGIR_CANTIDAD_OK Then problemas = problemas & " (no se puede verificar)"
    ElseIf Val(sCantEsp) <> qAsm Then
        problemas = problemas & " cantidad en el ensamble " & qAsm & " <> maestro " & sCantEsp & ";"
    End If
    If TieneErrores(swP) Then problemas = problemas & " la pieza tiene features con error;"

    sFile = sDest & sBaseNom & ".STEP"           ' mismo nombre que el archivo

    If problemas <> "" And (EXIGIR_CANTIDAD_OK Or InStr(problemas, "error") > 0) Then
        nRev = nRev + 1
        Lg "  [REVISAR] " & sNomArch & " (Q" & qAsm & "):" & problemas & " -> NO se exportó"
    Else
        If BORRAR_STEP_VIEJOS Then BorrarViejos sDest, Limpiar(sBaseNom)
        swP.Extension.SaveAs3 sFile, swSaveAsCurrentVersion, swSaveAsOptions_Silent + swSaveAsOptions_Copy, Nothing, Nothing, lE, lW
        If Dir(sFile) <> "" Then
            nOk = nOk + 1
            Lg "  [OK] " & Mid(sFile, InStrRev(sFile, "\") + 1) & "   Q" & qAsm & IIf(problemas <> "", "   (aviso:" & problemas & ")", "")
        Else
            nErr = nErr + 1
            Lg "  [ERROR] " & sNomArch & ": no se pudo guardar el STEP (error " & lE & ")"
        End If
    End If

    ' Cerrar la ventana si la abrió la macro (la pieza sigue en memoria por el ensamble)
    If Not yaVisible Then swApp.CloseDoc swP.GetTitle
End Sub

' Propiedad de la configuración activa y, si no está, la del archivo (valor evaluado)
Function LeerProp(ByVal md As SldWorks.ModelDoc2, ByVal nombre As String) As String
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, sCfg As String
    sCfg = md.ConfigurationManager.ActiveConfiguration.Name
    Set cp = md.Extension.CustomPropertyManager(sCfg)
    cp.Get4 nombre, False, v, r
    If Trim(r) = "" Then
        Set cp = md.Extension.CustomPropertyManager("")
        v = "": r = ""
        cp.Get4 nombre, False, v, r
    End If
    LeerProp = Trim(r)
End Function

' Espesor en mm: de "Total Bounding Box Thickness", o del número en mm de la
' propiedad Perfil ("Chapa 5/8"" - 15.875 mm" -> 15.875)
Function Espesor(ByVal md As SldWorks.ModelDoc2) As String
    Dim s As String, re As Object, mt As Object
    s = LeerProp(md, "Total Bounding Box Thickness")
    If Val(Replace(s, ",", ".")) > 0 Then Espesor = Replace(s, ",", "."): Exit Function
    s = LeerProp(md, "Perfil")
    Set re = CreateObject("VBScript.RegExp")
    re.Pattern = "(\d+(?:[.,]\d+)?)\s*mm"
    If re.Test(s) Then
        Set mt = re.Execute(s)(0)
        Espesor = Replace(mt.SubMatches(0), ",", ".")
    End If
End Function

Function EnCarpetaChapas(ByVal sPath As String) As Boolean
    Dim c As Variant
    For Each c In Split(CARPETAS_CHAPAS, "|")
        If InStr(1, sPath, CStr(c), vbTextCompare) > 0 Then EnCarpetaChapas = True: Exit Function
    Next c
End Function

Function TieneErrores(ByVal md As SldWorks.ModelDoc2) As Boolean
    Dim f As SldWorks.Feature, esAviso As Boolean
    Set f = md.FirstFeature
    Do While Not f Is Nothing
        If f.GetErrorCode2(esAviso) <> 0 And Not esAviso Then TieneErrores = True: Exit Function
        Set f = f.GetNextFeature
    Loop
End Function

' Borra "<base> *.STEP" de la carpeta (versiones anteriores con otra cantidad)
Sub BorrarViejos(ByVal sDir As String, ByVal sBaseNom As String)
    Dim f As String, col As New Collection, x As Variant
    f = Dir(sDir & sBaseNom & " *.step")
    Do While f <> ""
        col.Add f
        f = Dir()
    Loop
    On Error Resume Next
    For Each x In col
        Kill sDir & x
    Next x
    On Error GoTo 0
End Sub

Function Limpiar(ByVal s As String) As String
    Dim c As Variant
    For Each c In Array("\", "/", ":", "*", "?", """", "<", ">", "|")
        s = Replace(s, CStr(c), "-")
    Next c
    Limpiar = s
End Function

Function CarpetaDe(ByVal md As SldWorks.ModelDoc2) As String
    If md Is Nothing Then Exit Function
    If md.GetPathName = "" Then Exit Function
    CarpetaDe = Left(md.GetPathName, InStrRev(md.GetPathName, "\") - 1)
End Function

Function ElegirCarpeta(ByVal sIni As String) As String
    Dim sh As Object, fo As Object
    Set sh = CreateObject("Shell.Application")
    If sIni = "" Then
        Set fo = sh.BrowseForFolder(0, "Elegí la carpeta STEP (adentro se crean Encastre y Horquilla)", 0)
    Else
        Set fo = sh.BrowseForFolder(0, "Elegí la carpeta STEP (adentro se crean Encastre y Horquilla)", 0, sIni)
    End If
    If fo Is Nothing Then Exit Function
    ElegirCarpeta = fo.Self.Path
End Function

Sub Lg(ByVal s As String)
    logTxt = logTxt & s & vbCrLf
End Sub

Sub GuardarLog(ByVal sBase As String)
    Dim ff As Integer
    ff = FreeFile
    Open sBase & "log_step.txt" For Output As #ff
    Print #ff, logTxt
    Close #ff
End Sub
```

## 21_RepararIndents.bas

```vba
' ============================================================================
' 21 - REPARAR INDENTS ROTOS (borra los rotos y los rehace como la 09)
' ----------------------------------------------------------------------------
' Paso 0: busca los Indent (tipo "Punch") que quedaron con ERROR, los anota en
' el log, los borra (solo esos; los sanos no se tocan) y reconstruye.
' Después hace lo mismo que la 09: los perfiles que vuelven a chocar con
' gussets/bridas (justamente los que perdieron su Indent) reciben uno nuevo.
' No toca carpetas de cut list ni propiedades. Los Indent nuevos quedan al
' final del árbol: arrastralos a tu carpeta de Indents.
' ----------------------------------------------------------------------------
' Hace un Indent (con corte) en cada miembro del Structure System que choca
' con un gusset o elemento de conexión, con una holgura CLEARANCE alrededor.
'   - Miembros (perfiles): cuerpos de carpetas de cut list con LENGTH (así
'     funciona aunque los cuerpos se hayan renombrado con la 06); si un cuerpo
'     no está en ninguna carpeta, se usa MEMBER_PATTERNS sobre su nombre.
'   - Herramientas (gussets): el resto de los cuerpos, o SOLO los cuerpos
'     preseleccionados en el árbol si hay selección al correr la macro.
'   - Choque: volumen común > 1 mm3 (con prefiltro por caja envolvente).
'   - Un Indent por miembro, con todos los gussets que lo cortan.
'   - Pide confirmación antes de crear nada.
'   - Log: IndentGussets_log.txt junto al part.
' Selección según la grabación de SW 2025: miembro como SOLIDBODY mark 1,
' gusset como CARAS mark 4.
' Nota: Indent copia la forma exacta del gusset; si el gusset no es
' perpendicular a la cara del tubo, la ranura queda en bisel (revisar para
' corte láser).
' Uso: guardar una copia, abrir el part y correr.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const CLEARANCE As Double = 0.001          ' m  (1 mm de holgura)
Const THICK As Double = 0.01               ' m  (valor de la grabación; con corte no influye)
Const MIN_VOL As Double = 0.000000001      ' m3 (1 mm3) volumen común mínimo para considerar choque
' Cuerpos que son MIEMBROS (patrones Like, separados por |). Ver nombres en Solid Bodies / Cut list.
Const MEMBER_PATTERNS As String = "Corner Management*|Intersect*|Structure System*|Member*|Trim*"
Const RENAME_FEATURES As Boolean = True    ' nombra cada operación "Indent - <miembro>"
Const ACELERAR As Boolean = False         ' True = apaga árbol y gráficos mientras crea (más rápido)
Const SOLO_PRUEBA_N As Long = 0            ' >0 = crear solo los primeros N Indent (para probar rápido)
Const BORRAR_ROTOS As Boolean = True       ' paso 0: borrar los Indent con error antes de rehacer
Const INCLUIR_AVISOS As Boolean = False    ' True = también borra los Indent con aviso (no solo error)
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swModel As SldWorks.ModelDoc2
Dim swPart As SldWorks.PartDoc
Dim logTxt As String
Dim gDiag As String                         ' diagnóstico de la última selección
Dim dicMiembro As Object                    ' nombre de cuerpo -> True (perfil) / False (chapa)

Sub main()
    Set swApp = Application.SldWorks
    Set swModel = swApp.ActiveDoc
    If swModel Is Nothing Then MsgBox "No hay documento abierto.": Exit Sub
    If swModel.GetType <> swDocPART Then MsgBox "El documento activo debe ser un part.": Exit Sub
    Set swPart = swModel
    logTxt = "Reparar Indents - " & Now & vbCrLf

    ' ---------- 0. Borrar los Indent rotos ----------
    If BORRAR_ROTOS Then
        Dim nRotos As Long
        nRotos = BorrarIndentsRotos()
        If nRotos < 0 Then SaveLog: Exit Sub
    End If

    ' ---------- 1. Clasificar cuerpos ----------
    Dim vBodies As Variant, i As Long
    vBodies = swPart.GetBodies2(swSolidBody, True)
    If IsEmpty(vBodies) Then MsgBox "No hay cuerpos sólidos.": Exit Sub

    Dim toolNames As Collection, memNames As Collection
    Set toolNames = New Collection: Set memNames = New Collection

    Dim selTools As Collection: Set selTools = SelectedBodyNames()
    ClasificarPorCutList
    Dim b As SldWorks.Body2
    For i = 0 To UBound(vBodies)
        Set b = vBodies(i)
        If selTools.Count > 0 Then
            If InColl(selTools, b.Name) Then
                toolNames.Add b.Name
            ElseIf IsMember(b.Name) Then
                memNames.Add b.Name
            End If
        Else
            If IsMember(b.Name) Then
                memNames.Add b.Name
            Else
                toolNames.Add b.Name
            End If
        End If
    Next i
    Lg "Herramientas (gussets): " & toolNames.Count & "   Miembros: " & memNames.Count

    ' ---------- 2. Detectar choques ----------
    Dim pairs As Collection: Set pairs = New Collection      ' cada item: Array(miembro, Collection de gussets)
    Dim mName As Variant, tName As Variant, hits As Collection, nPairs As Long
    For Each mName In memNames
        Set hits = New Collection
        For Each tName In toolNames
            If Collide(GetBody(CStr(mName)), GetBody(CStr(tName))) Then hits.Add tName
        Next tName
        If hits.Count > 0 Then
            pairs.Add Array(mName, hits)
            nPairs = nPairs + hits.Count
            Lg "  " & mName & "  <-  " & JoinColl(hits)
        End If
    Next mName
    Lg "Miembros a indentar: " & pairs.Count & "   Pares: " & nPairs

    If pairs.Count = 0 Then
        SaveLog
        MsgBox "No se encontraron choques. Revisar MEMBER_PATTERNS."
        Exit Sub
    End If
    If MsgBox("Se encontraron " & pairs.Count & " miembros que chocan con " & nPairs & _
              " gussets." & vbCrLf & "¿Crear los Indent con " & CLEARANCE * 1000 & " mm de holgura?", _
              vbYesNo + vbQuestion, "IndentGussets") <> vbYes Then
        SaveLog
        Exit Sub
    End If

    ' ---------- 3. Crear un Indent por miembro ----------
    Dim fm As SldWorks.FeatureManager: Set fm = swModel.FeatureManager
    Dim mv As SldWorks.ModelView: Set mv = swModel.ActiveView
    If ACELERAR Then fm.EnableFeatureTree = False
    If ACELERAR And Not mv Is Nothing Then mv.EnableGraphicsUpdate = False

    Dim p As Variant, ok As Long, fail As Long, f As SldWorks.Feature, cHits As Collection
    For Each p In pairs
        If SOLO_PRUEBA_N > 0 And ok + fail >= SOLO_PRUEBA_N Then Exit For
        Set cHits = p(1)
        Set f = MakeIndent(CStr(p(0)), cHits)
        If f Is Nothing Then
            fail = fail + 1
            Lg "  FALLÓ: " & p(0)
        Else
            ok = ok + 1
            If RENAME_FEATURES Then
                On Error Resume Next
                f.Name = "Indent - " & Left(p(0), 40)
                On Error GoTo 0
            End If
        End If
    Next p

    fm.EnableFeatureTree = True
    If Not mv Is Nothing Then mv.EnableGraphicsUpdate = True
    swModel.ClearSelection2 True
    swModel.ForceRebuild3 False
    Lg "Indent creados: " & ok & "   Fallidos: " & fail
    SaveLog
    MsgBox "Listo. Indent creados: " & ok & "   Fallidos: " & fail & vbCrLf & "Ver RepararIndents_log.txt", vbInformation
End Sub

' Crea el Indent de un miembro con sus gussets (prueba 3 formas de selección)
Function MakeIndent(ByVal memName As String, ByVal tools As Collection) As SldWorks.Feature
    Dim attempt As Integer, f As SldWorks.Feature
    For attempt = 1 To 3
        If SelectForIndent(memName, tools, attempt) Then
            Set f = swModel.FeatureManager.InsertIndent(THICK, CLEARANCE, False, True, True, False)
            If Not f Is Nothing Then
                Lg "  OK (" & attempt & "): " & memName & "   [" & gDiag & "]"
                Set MakeIndent = f
                Exit Function
            End If
            Lg "  " & memName & ", intento " & attempt & ": selección OK [" & gDiag & "] pero InsertIndent devolvió Nothing"
        Else
            Lg "  " & memName & ", intento " & attempt & ": falló la selección [" & gDiag & "]"
        End If
    Next attempt
    swModel.ClearSelection2 True
End Function

' Selección según la grabación de SW 2025 (Indent con corte):
'   cuerpo destino (miembro) -> SOLIDBODY con mark 1
'   región del cuerpo herramienta (gusset) -> CARAS del gusset con mark 4
' El miembro se selecciona primero con Body2.Select2 y, si falla, por nombre con
' SelectByID2(...,"SOLIDBODY",...) que es como lo graba SolidWorks.
' attempt 1: todas las caras de cada gusset / 2: una sola cara / 3: el cuerpo del gusset
Function SelectForIndent(ByVal memName As String, ByVal tools As Collection, ByVal attempt As Integer) As Boolean
    Dim sm As SldWorks.SelectionMgr: Set sm = swModel.SelectionManager
    Dim sd As SldWorks.SelectData: Set sd = sm.CreateSelectData
    Dim mb As SldWorks.Body2, tb As SldWorks.Body2, t As Variant
    Dim fc As SldWorks.Face2, ent As SldWorks.Entity, nT As Long, nCaras As Long, sMem As String
    swModel.ClearSelection2 True
    gDiag = ""
    Set mb = GetBody(memName)
    If mb Is Nothing Then gDiag = "no se encontró el cuerpo """ & memName & """": Exit Function
    sd.Mark = 1
    If mb.Select2(False, sd) Then
        sMem = "miembro por Select2"
    ElseIf swModel.Extension.SelectByID2(memName, "SOLIDBODY", 0, 0, 0, False, 1, Nothing, swSelectOptionDefault) Then
        sMem = "miembro por nombre (SelectByID2)"
    Else
        gDiag = "el miembro no se pudo seleccionar ni con Select2 ni por nombre"
        Exit Function
    End If
    sd.Mark = 4
    For Each t In tools
        Set tb = GetBody(CStr(t))
        If Not tb Is Nothing Then
            Select Case attempt
                Case 1
                    Set fc = tb.GetFirstFace
                    Do While Not fc Is Nothing
                        nCaras = nCaras + 1
                        Set ent = fc
                        If ent.Select4(True, sd) Then nT = nT + 1
                        Set fc = fc.GetNextFace
                    Loop
                Case 2
                    Set fc = tb.GetFirstFace
                    If Not fc Is Nothing Then
                        nCaras = nCaras + 1
                        Set ent = fc
                        If ent.Select4(True, sd) Then nT = nT + 1
                    End If
                Case 3
                    nCaras = nCaras + 1
                    If tb.Select2(True, sd) Then nT = nT + 1
            End Select
        End If
    Next t
    gDiag = sMem & "; herramienta: " & nT & " de " & nCaras & " seleccionadas; total en selección: " & sm.GetSelectedObjectCount2(-1)
    SelectForIndent = (sm.GetSelectedObjectCount2(-1) >= 2)
End Function

' Choque = volumen común > MIN_VOL (con prefiltro de cajas)
Function Collide(ByVal a As SldWorks.Body2, ByVal b As SldWorks.Body2) As Boolean
    If a Is Nothing Or b Is Nothing Then Exit Function
    Dim ba As Variant, bb As Variant, k As Integer
    ba = a.GetBodyBox: bb = b.GetBodyBox
    For k = 0 To 2
        If ba(k) > bb(k + 3) + CLEARANCE Or bb(k) > ba(k + 3) + CLEARANCE Then Exit Function
    Next k
    Dim ca As SldWorks.Body2, cb As SldWorks.Body2, res As Variant, errCode As Long, r As Variant
    Set ca = a.Copy: Set cb = b.Copy
    res = ca.Operations2(swBodyOperationType_e.SWBODYINTERSECT, cb, errCode)
    If IsEmpty(res) Then Exit Function
    Dim v As Double, mp As Variant
    For Each r In res
        mp = r.GetMassProperties(1#)
        If Not IsEmpty(mp) Then v = v + mp(3)
    Next r
    Collide = (v > MIN_VOL)
End Function

Function GetBody(ByVal nm As String) As SldWorks.Body2
    Dim vB As Variant, i As Long
    vB = swPart.GetBodies2(swSolidBody, False)
    If IsEmpty(vB) Then Exit Function
    For i = 0 To UBound(vB)
        If vB(i).Name = nm Then Set GetBody = vB(i): Exit Function
    Next i
End Function

Function SelectedBodyNames() As Collection
    Dim c As New Collection, sm As SldWorks.SelectionMgr, i As Long, o As Object
    Set sm = swModel.SelectionManager
    For i = 1 To sm.GetSelectedObjectCount2(-1)
        If sm.GetSelectedObjectType3(i, -1) = swSelSOLIDBODIES Then
            Set o = sm.GetSelectedObject6(i, -1)
            c.Add o.Name
        End If
    Next i
    Set SelectedBodyNames = c
End Function

Function IsMember(ByVal nm As String) As Boolean
    If Not dicMiembro Is Nothing Then
        If dicMiembro.Exists(nm) Then IsMember = dicMiembro(nm): Exit Function
    End If
    Dim pats As Variant, k As Integer
    pats = Split(MEMBER_PATTERNS, "|")
    For k = 0 To UBound(pats)
        If nm Like pats(k) Then IsMember = True: Exit Function
    Next k
End Function

Function InColl(ByVal c As Collection, ByVal s As String) As Boolean
    Dim x As Variant
    For Each x In c
        If x = s Then InColl = True: Exit Function
    Next x
End Function

Function JoinColl(ByVal c As Collection) As String
    Dim x As Variant, s As String
    For Each x In c
        s = s & x & "; "
    Next x
    JoinColl = s
End Function

Sub Lg(ByVal s As String)
    logTxt = logTxt & s & vbCrLf
    Debug.Print s
End Sub

Sub SaveLog()
    Dim pth As String, ff As Integer
    pth = swModel.GetPathName
    If pth = "" Then Exit Sub
    pth = Left(pth, InStrRev(pth, "\")) & "RepararIndents_log.txt"
    ff = FreeFile
    Open pth For Output As #ff
    Print #ff, logTxt
    Close #ff
End Sub

' Perfil = cuerpo dentro de una carpeta de cut list con LENGTH > 0
Sub ClasificarPorCutList()
    Set dicMiembro = CreateObject("Scripting.Dictionary")
    Dim f As SldWorks.Feature, bf As SldWorks.BodyFolder, vB As Variant, i As Long
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, esPerfil As Boolean
    Dim nP As Long, nC As Long
    Set f = swModel.FirstFeature
    Do While Not f Is Nothing
        If f.GetTypeName2 = "SolidBodyFolder" Then
            Set bf = f.GetSpecificFeature2
            bf.UpdateCutList
        End If
        Set f = f.GetNextFeature
    Loop
    Set f = swModel.FirstFeature
    Do While Not f Is Nothing
        ClasificarNivel f.GetFirstSubFeature, nP, nC
        Set f = f.GetNextFeature
    Loop
    Lg "Clasificación por cut list: " & nP & " cuerpos de perfiles, " & nC & " de chapas/bridas"
End Sub

Sub ClasificarNivel(ByVal f As SldWorks.Feature, nP As Long, nC As Long)
    Dim bf As SldWorks.BodyFolder, vB As Variant, i As Long, b As SldWorks.Body2
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, esPerfil As Boolean
    Do While Not f Is Nothing
        If f.GetTypeName2 = "CutListFolder" Then
            Set cp = f.CustomPropertyManager
            v = "": r = ""
            cp.Get4 "LENGTH", False, v, r
            esPerfil = (Val(Replace(r, ",", ".")) > 0)
            Set bf = f.GetSpecificFeature2
            vB = bf.GetBodies
            If Not IsEmpty(vB) Then
                For i = 0 To UBound(vB)
                    Set b = vB(i)
                    If Not dicMiembro.Exists(b.Name) Then
                        dicMiembro.Add b.Name, esPerfil
                        If esPerfil Then nP = nP + 1 Else nC = nC + 1
                    End If
                Next i
            End If
        End If
        ClasificarNivel f.GetFirstSubFeature, nP, nC
        Set f = f.GetNextSubFeature
    Loop
End Sub

' Borra los Indent (Punch) con error. Devuelve cuántos borró, o -1 si el usuario canceló.
Function BorrarIndentsRotos() As Long
    Dim f As SldWorks.Feature, cod As Long, esAviso As Boolean, col As New Collection, sLista As String, i As Long
    Set f = swModel.FirstFeature
    Do While Not f Is Nothing
        If LCase(f.GetTypeName2) = "punch" Or InStr(LCase(f.GetTypeName2), "indent") > 0 Then
            cod = f.GetErrorCode2(esAviso)
            If cod <> 0 And (Not esAviso Or INCLUIR_AVISOS) Then
                col.Add f
                sLista = sLista & f.Name & ", "
            End If
        End If
        Set f = f.GetNextFeature
    Loop
    Lg "Indent con error: " & col.Count & IIf(col.Count > 0, " -> " & sLista, "")
    If col.Count = 0 Then Exit Function
    If MsgBox("Hay " & col.Count & " Indent rotos (con error)." & vbCrLf & vbCrLf & _
              "Se van a BORRAR (solo esos) y después se rehacen los que falten." & vbCrLf & _
              "Las carpetas de cut list y sus propiedades no se tocan." & vbCrLf & vbCrLf & "¿Seguir?", _
              vbYesNo + vbQuestion, "Reparar Indents") <> vbYes Then BorrarIndentsRotos = -1: Exit Function

    swModel.ClearSelection2 True
    For i = 1 To col.Count
        Set f = col(i)
        f.Select2 True, 0
    Next i
    If Not swModel.Extension.DeleteSelection2(0) Then
        ' si falla en bloque, de a uno
        For i = 1 To col.Count
            Set f = col(i)
            swModel.ClearSelection2 True
            If f.Select2(False, 0) Then swModel.Extension.DeleteSelection2 0
        Next i
    End If
    swModel.ClearSelection2 True
    swModel.ForceRebuild3 False
    BorrarIndentsRotos = col.Count
    Lg "Borrados: " & col.Count
End Function
```

## 22_VerificarTodo.bas

```vba
' ============================================================================
' 22 - VERIFICACIÓN COMPLETA DEL MAESTRO Y DE LAS PIEZAS EXPORTADAS
' ----------------------------------------------------------------------------
' Sobre el maestro ACTIVO (E o H). No modifica nada: solo revisa e informa.
'   1) Indent rotos (tipo Punch con error)                   -> correr 21
'   2) Perfiles que todavía chocan con gussets/bridas         -> correr 21
'   3) Carpetas de cut list: sin nombre (Cut-List-Item...), vacías, o sin
'      las propiedades del rótulo / con cantidad desactualizada -> correr 14
'      (propiedades de cut list) o renombrar la carpeta
'   4) Piezas exportadas (.01 Perfiles / .02 Gussets / .03 Bridas):
'        - que exista el archivo de cada carpeta            -> correr 01
'        - que su "Cantidad <subconjunto>" coincida          -> correr 01
'        - que no tenga errores y que su cuerpo esté en el mismo lugar y con
'          el mismo tamaño que un cuerpo de esa carpeta del maestro
'                                                           -> correr 20
'      (abre cada pieza en silencio, de a una, y la cierra sin guardar)
' Al final: informe en el Bloc de notas con la lista de qué macro correr.
' Uso: abrir el maestro E (después el H), dejarlo activo y correr.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const SUFIJOS As String = "E|H"                     ' sufijo del maestro / de las piezas propias
Const SUBCONJ As String = "Encastre|Horquilla"
Const SUF_CARPETAS As String = ".01 - Perfiles|.02 - Gussets|.03 - Bridas"
Const VERIFICAR_CHOQUES As Boolean = True
Const VERIFICAR_PIEZAS As Boolean = True            ' abre cada pieza exportada (más lento)
Const MIN_VOL As Double = 0.000000001               ' 1 mm3: choque
Const TOL_CAJA As Double = 0.0005                   ' 0,5 mm: tolerancia de posición/tamaño de la pieza
Const PROPS_REQUERIDAS As String = "Description|Código|Perfil|Material|Quant"
' ===================================================

Dim swApp As SldWorks.SldWorks
Dim swM As SldWorks.ModelDoc2
Dim sOut As String
Dim dicMiembro As Object
Dim nAcc21 As Long, nAcc14 As Long, nAcc01 As Long, nAcc20 As Long, nRen As Long

Sub main()
    Set swApp = Application.SldWorks
    Set swM = swApp.ActiveDoc
    If swM Is Nothing Then MsgBox "Abrí el maestro (E o H) y dejalo activo.": Exit Sub
    If swM.GetType <> swDocPART Then MsgBox "El documento activo debe ser el part maestro.": Exit Sub

    ' Subconjunto y código de proyecto según el nombre del maestro
    Dim sTit As String, vS As Variant, vC As Variant, j As Long, sSuf As String, sSub As String, sProy As String, p As Long
    sTit = swM.GetTitle
    If InStr(sTit, ".") > 0 And LCase(Right(sTit, 7)) = ".sldprt" Then sTit = Left(sTit, Len(sTit) - 7)
    vS = Split(SUFIJOS, "|"): vC = Split(SUBCONJ, "|")
    For j = 0 To UBound(vS)
        If Right(sTit, Len(vS(j)) + 3) = " - " & vS(j) Then sSuf = vS(j): sSub = vC(j)
    Next j
    p = InStr(sTit, " - ")
    If p > 0 Then sProy = Trim(Left(sTit, p - 1))

    W "VERIFICACIÓN COMPLETA - " & Now
    W "Maestro: " & swM.GetPathName
    W "Subconjunto: " & IIf(sSub = "", "(no reconocido por el nombre)", sSub) & "    Proyecto: " & sProy
    W String(78, "=")

    ' ---------- 1. Indent rotos ----------
    W ""
    W "1) INDENT ROTOS"
    Dim f As SldWorks.Feature, cod As Long, esAviso As Boolean, nRot As Long, nInd As Long
    Set f = swM.FirstFeature
    Do While Not f Is Nothing
        If LCase(f.GetTypeName2) = "punch" Then
            nInd = nInd + 1
            cod = f.GetErrorCode2(esAviso)
            If cod <> 0 Then
                If Not esAviso Then nRot = nRot + 1
                W "   " & IIf(esAviso, "[aviso] ", "[ROTO]  ") & f.Name
            End If
        End If
        Set f = f.GetNextFeature
    Loop
    W "   Indent: " & nInd & "   Rotos: " & nRot
    If nRot > 0 Then nAcc21 = nAcc21 + nRot

    ' ---------- 2. Choques sin Indent ----------
    Dim nCh As Long
    W ""
    W "2) PERFILES QUE TODAVÍA CHOCAN CON GUSSETS / BRIDAS"
    ClasificarPorCutList
    If VERIFICAR_CHOQUES Then
        nCh = Choques()
        W "   Perfiles con choque: " & nCh
        If nCh > 0 Then nAcc21 = nAcc21 + nCh
    Else
        W "   (no verificado: VERIFICAR_CHOQUES = False)"
    End If

    ' ---------- 3 y 4. Carpetas de cut list y piezas exportadas ----------
    W ""
    W "3) CARPETAS DE CUT LIST   |   4) PIEZAS EXPORTADAS"
    Dim col As New Collection, vis As Object, i As Long
    Set vis = CreateObject("Scripting.Dictionary")
    JuntarCarpetas swM.FirstFeature, True, col, vis
    W "   Carpetas: " & col.Count

    Dim sBase As String, vCarp As Variant
    sBase = Left(swM.GetPathName, InStrRev(swM.GetPathName, "\"))
    vCarp = Split(SUF_CARPETAS, "|")

    If VERIFICAR_PIEZAS Then Silencio True
    On Error GoTo Restaurar
    For i = 1 To col.Count
        RevisarCarpeta col(i), sSuf, sSub, sProy, sBase, vCarp
        DoEvents
    Next i
Restaurar:
    If VERIFICAR_PIEZAS Then Silencio False
    If Err.Number <> 0 Then W "   (se cortó por un error: " & Err.Description & ")"
    On Error GoTo 0

    ' ---------- Conclusión ----------
    W ""
    W String(78, "=")
    W "QUÉ HACER (en este orden)"
    If nAcc21 + nAcc14 + nAcc01 + nAcc20 + nRen = 0 Then
        W "   TODO OK: maestro e indents sanos, cut list completa y piezas exportadas al día."
    Else
        If nAcc21 > 0 Then W "   - Correr 21 (Reparar Indents): " & nRot & " rotos, " & nCh & " perfiles con choque."
        If nRen > 0 Then W "   - Renombrar " & nRen & " carpeta(s) de cut list sin nombre (ver punto 3) con el código que corresponde."
        If nAcc14 > 0 Then W "   - Correr 14 (Propiedades de cut list) con los dos maestros abiertos: " & nAcc14 & " carpeta(s) con propiedades faltantes o cantidad vieja."
        If nAcc01 > 0 Then W "   - Correr 01 (Exportar piezas): " & nAcc01 & " pieza(s) faltantes o con cantidad vieja (las existentes se ACTUALIZAN, no se recrean: los planos no se pierden)."
        If nAcc20 > 0 Then W "   - Correr 20 (Actualizar carpetas): " & nAcc20 & " pieza(s) con error o con geometría distinta al maestro."
        W "   Después volver a correr esta 22 hasta que dé TODO OK, y recién ahí 17 (STEP) y 18 (SAT)."
    End If

    Dim sFile As String, ff As Integer
    sFile = sBase & "verificacion_" & IIf(sSuf = "", "maestro", sSuf) & ".txt"
    ff = FreeFile
    Open sFile For Output As #ff
    Print #ff, sOut
    Close #ff
    Shell "notepad.exe """ & sFile & """", vbNormalFocus
End Sub

' ---------- 2. Choques ----------
Function Choques() As Long
    Dim swPart As SldWorks.PartDoc, vB As Variant, i As Long, j As Long, b As SldWorks.Body2
    Dim mem As New Collection, herr As New Collection, s As String, n As Long
    Set swPart = swM
    vB = swPart.GetBodies2(swSolidBody, True)
    If IsEmpty(vB) Then Exit Function
    For i = 0 To UBound(vB)
        Set b = vB(i)
        If EsPerfil(b.Name) Then mem.Add b Else herr.Add b
    Next i
    For i = 1 To mem.Count
        s = ""
        For j = 1 To herr.Count
            If Collide(mem(i), herr(j)) Then s = s & herr(j).Name & "; "
        Next j
        If s <> "" Then
            n = n + 1
            W "   [CHOCA] " & mem(i).Name & "  <-  " & s
        End If
    Next i
    Choques = n
End Function

Function Collide(ByVal a As SldWorks.Body2, ByVal b As SldWorks.Body2) As Boolean
    Dim ba As Variant, bb As Variant, k As Integer
    ba = a.GetBodyBox: bb = b.GetBodyBox
    For k = 0 To 2
        If ba(k) > bb(k + 3) Or bb(k) > ba(k + 3) Then Exit Function
    Next k
    Dim ca As SldWorks.Body2, cb As SldWorks.Body2, res As Variant, errCode As Long, r As Variant, v As Double, mp As Variant
    Set ca = a.Copy: Set cb = b.Copy
    res = ca.Operations2(swBodyOperationType_e.SWBODYINTERSECT, cb, errCode)
    If IsEmpty(res) Then Exit Function
    For Each r In res
        mp = r.GetMassProperties(1#)
        If Not IsEmpty(mp) Then v = v + mp(3)
    Next r
    Collide = (v > MIN_VOL)
End Function

' ---------- 3 y 4. Una carpeta de la cut list ----------
Sub RevisarCarpeta(ByVal fC As SldWorks.Feature, ByVal sSuf As String, ByVal sSub As String, _
                   ByVal sProy As String, ByVal sBase As String, ByVal vCarp As Variant)
    Dim bf As SldWorks.BodyFolder, vB As Variant, nb As Long, nombre As String, cp As SldWorks.CustomPropertyManager
    Dim v As String, r As String, e As Variant, falt As String, sLinea As String
    nombre = Trim(fC.Name)
    Set bf = fC.GetSpecificFeature2
    vB = bf.GetBodies
    If IsEmpty(vB) Then
        W "   [vacía]  " & nombre & "  (sin cuerpos en esta configuración; si es un nombre viejo, borrarla con la 05)"
        Exit Sub
    End If
    nb = UBound(vB) + 1

    ' Nombre
    If LCase(nombre) Like "cut-list-item*" Then
        nRen = nRen + 1
        W "   [SIN NOMBRE] " & nombre & " (" & nb & " cuerpos): renombrar con su código; ni la 14 ni la 01 pueden ubicarla"
        Exit Sub
    End If

    ' Propiedades
    Set cp = fC.CustomPropertyManager
    For Each e In Split(PROPS_REQUERIDAS, "|")
        v = "": r = ""
        cp.Get4 CStr(e), False, v, r
        If Trim(r) = "" Then falt = falt & e & ", "
    Next e
    If sSub <> "" Then
        v = "": r = ""
        cp.Get4 "Cantidad " & sSub, False, v, r
        If Trim(r) = "" Then
            falt = falt & "Cantidad " & sSub & ", "
        ElseIf Val(r) <> nb Then
            falt = falt & "Cantidad " & sSub & " dice " & r & " y hay " & nb & ", "
        End If
    End If
    If falt <> "" Then
        nAcc14 = nAcc14 + 1
        sLinea = "   [PROPIEDADES] " & nombre & ": " & falt
        W sLinea
    End If

    ' Pieza exportada
    If Not VERIFICAR_PIEZAS Or sProy = "" Then Exit Sub
    Dim sFile As String
    sFile = BuscarPieza(nombre, sSuf, sProy, sBase, vCarp)
    If sFile = "" Then
        nAcc01 = nAcc01 + 1
        W "   [FALTA PIEZA] " & nombre & ": no hay archivo en Perfiles / Gussets / Bridas"
        Exit Sub
    End If
    RevisarPieza sFile, vB, nb, sSub, nombre
End Sub

' Busca "<proy>.0X - <código>.SLDPRT" o "<proy>.0X - <código>-<suf>.SLDPRT"
Function BuscarPieza(ByVal nombre As String, ByVal sSuf As String, ByVal sProy As String, _
                     ByVal sBase As String, ByVal vCarp As Variant) As String
    Dim k As Long, sDir As String, sPref As String, cand As String, sCod As String
    sCod = Limpiar(nombre)
    For k = 0 To UBound(vCarp)
        sDir = sBase & sProy & vCarp(k) & "\"
        sPref = sProy & Left(vCarp(k), 3) & " - "
        If sSuf <> "" Then
            cand = sDir & sPref & sCod & "-" & sSuf & ".SLDPRT"
            If Dir(cand) <> "" Then BuscarPieza = cand: Exit Function
        End If
        cand = sDir & sPref & sCod & ".SLDPRT"
        If Dir(cand) <> "" Then BuscarPieza = cand: Exit Function
    Next k
End Function

Sub RevisarPieza(ByVal sPath As String, ByVal vB As Variant, ByVal nb As Long, ByVal sSub As String, ByVal nombre As String)
    Dim swP As SldWorks.ModelDoc2, lE As Long, lW As Long, yaAbierto As Boolean, antes As Collection
    Dim sNom As String, prob As String, q As String, swPart As SldWorks.PartDoc, vP As Variant
    Dim bx As Variant, bm As Variant, i As Long, k As Integer, ok As Boolean, b As SldWorks.Body2
    sNom = Mid(sPath, InStrRev(sPath, "\") + 1)
    Set antes = Titulos()
    Set swP = swApp.GetOpenDocumentByName(sPath)
    yaAbierto = Not swP Is Nothing
    If Not yaAbierto Then Set swP = swApp.OpenDoc6(sPath, swDocPART, swOpenDocOptions_Silent + swOpenDocOptions_ReadOnly, "", lE, lW)
    If swP Is Nothing Then
        nAcc20 = nAcc20 + 1
        W "   [PIEZA NO ABRE] " & sNom & " (error " & lE & ")"
        CerrarNuevos antes
        Exit Sub
    End If

    ' Cantidad
    If sSub <> "" Then
        q = LeerProp(swP, "Cantidad " & sSub)
        If Val(q) <> nb Then
            nAcc01 = nAcc01 + 1
            prob = prob & " Cantidad " & sSub & " = " & IIf(q = "", "(vacía)", q) & " y el maestro tiene " & nb & ";"
        End If
    End If
    ' Errores
    If TieneErrores(swP) Then
        nAcc20 = nAcc20 + 1
        prob = prob & " tiene features con error;"
    Else
        ' Geometría: la caja del cuerpo de la pieza tiene que coincidir con la de algún cuerpo de la carpeta
        Set swPart = swP
        vP = swPart.GetBodies2(swSolidBody, True)
        If IsEmpty(vP) Then
            nAcc20 = nAcc20 + 1
            prob = prob & " no tiene cuerpos;"
        Else
            Set b = vP(0)
            bx = b.GetBodyBox
            For i = 0 To UBound(vB)
                Set b = vB(i)
                bm = b.GetBodyBox
                ok = True
                For k = 0 To 5
                    If Abs(bx(k) - bm(k)) > TOL_CAJA Then ok = False: Exit For
                Next k
                If ok Then Exit For
            Next i
            If Not ok Then
                nAcc20 = nAcc20 + 1
                prob = prob & " su cuerpo NO coincide con ningún cuerpo de la carpeta en el maestro (desactualizada o apuntando a otro cuerpo);"
            End If
        End If
    End If

    If prob <> "" Then W "   [PIEZA] " & sNom & ":" & prob
    If Not yaAbierto Then swApp.CloseDoc swP.GetTitle
    CerrarNuevos antes
End Sub

' ---------- Utilidades ----------
Function LeerProp(ByVal md As SldWorks.ModelDoc2, ByVal nombre As String) As String
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String
    Set cp = md.Extension.CustomPropertyManager(md.ConfigurationManager.ActiveConfiguration.Name)
    cp.Get4 nombre, False, v, r
    If Trim(r) = "" Then
        Set cp = md.Extension.CustomPropertyManager("")
        v = "": r = ""
        cp.Get4 nombre, False, v, r
    End If
    LeerProp = Trim(r)
End Function

Function TieneErrores(ByVal md As SldWorks.ModelDoc2) As Boolean
    Dim f As SldWorks.Feature, esAviso As Boolean
    Set f = md.FirstFeature
    Do While Not f Is Nothing
        If f.GetErrorCode2(esAviso) <> 0 And Not esAviso Then TieneErrores = True: Exit Function
        Set f = f.GetNextFeature
    Loop
End Function

Function EsPerfil(ByVal nm As String) As Boolean
    If Not dicMiembro Is Nothing Then
        If dicMiembro.Exists(nm) Then EsPerfil = dicMiembro(nm)
    End If
End Function

' Perfil = cuerpo de una carpeta de cut list con LENGTH > 0
Sub ClasificarPorCutList()
    Set dicMiembro = CreateObject("Scripting.Dictionary")
    Dim f As SldWorks.Feature
    Set f = swM.FirstFeature
    Do While Not f Is Nothing
        ClasificarNivel f.GetFirstSubFeature
        Set f = f.GetNextFeature
    Loop
End Sub

Sub ClasificarNivel(ByVal f As SldWorks.Feature)
    Dim bf As SldWorks.BodyFolder, vB As Variant, i As Long, b As SldWorks.Body2
    Dim cp As SldWorks.CustomPropertyManager, v As String, r As String, esP As Boolean
    Do While Not f Is Nothing
        If f.GetTypeName2 = "CutListFolder" Then
            Set cp = f.CustomPropertyManager
            v = "": r = ""
            cp.Get4 "LENGTH", False, v, r
            esP = (Val(Replace(r, ",", ".")) > 0)
            Set bf = f.GetSpecificFeature2
            vB = bf.GetBodies
            If Not IsEmpty(vB) Then
                For i = 0 To UBound(vB)
                    Set b = vB(i)
                    If Not dicMiembro.Exists(b.Name) Then dicMiembro.Add b.Name, esP
                Next i
            End If
        End If
        ClasificarNivel f.GetFirstSubFeature
        Set f = f.GetNextSubFeature
    Loop
End Sub

Sub JuntarCarpetas(ByVal f As SldWorks.Feature, ByVal nivelSup As Boolean, ByVal col As Collection, ByVal vis As Object)
    Dim sb As SldWorks.Feature
    Do While Not f Is Nothing
        If f.GetTypeName2 = "CutListFolder" Then
            If Not vis.Exists(LCase(f.Name)) Then vis.Add LCase(f.Name), True: col.Add f
        End If
        Set sb = f.GetFirstSubFeature
        If Not sb Is Nothing Then JuntarCarpetas sb, False, col, vis
        If nivelSup Then
            Set f = f.GetNextFeature
        Else
            Set f = f.GetNextSubFeature
        End If
    Loop
End Sub

Function Limpiar(ByVal s As String) As String
    Dim c As Variant
    For Each c In Array("\", "/", ":", "*", "?", """", "<", ">", "|")
        s = Replace(s, CStr(c), "-")
    Next c
    Limpiar = s
End Function

Function Titulos() As Collection
    Dim c As New Collection, md As SldWorks.ModelDoc2
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        On Error Resume Next
        c.Add md.GetTitle, LCase(md.GetTitle)
        On Error GoTo 0
        Set md = md.GetNext
    Loop
    Set Titulos = c
End Function

Sub CerrarNuevos(ByVal antes As Collection)
    Dim md As SldWorks.ModelDoc2, cerrar As New Collection, t As Variant, x As String
    Set md = swApp.GetFirstDocument
    Do While Not md Is Nothing
        x = ""
        On Error Resume Next
        x = antes(LCase(md.GetTitle))
        On Error GoTo 0
        If x = "" Then cerrar.Add md.GetTitle
        Set md = md.GetNext
    Loop
    For Each t In cerrar
        swApp.CloseDoc CStr(t)
    Next t
End Sub

Sub Silencio(ByVal bActivar As Boolean)
    On Error Resume Next
    swApp.DocumentVisible Not bActivar, swDocPART
    swApp.CommandInProgress = bActivar
    On Error GoTo 0
End Sub

Sub W(ByVal s As String)
    sOut = sOut & s & vbCrLf
End Sub
```
