Attribute VB_Name = "PropiedadesPlano"
' ============================================================================
' 23 - PROPIEDADES DEL PLANO EN TODAS LAS PIEZAS DEL ENSAMBLE ABIERTO
' ----------------------------------------------------------------------------
' Recorre el ensamble ACTIVO (todos los niveles), toma cada pieza (.SLDPRT)
' y cada una de sus configuraciones, y completa las propiedades que pide el
' formato de hoja "Laurus - a3/a4 - iso" y la plantilla
' "Custom Properties template.prtprp".
'
' Propiedades del ARCHIVO (iguales para todas las configuraciones):
'   Revision        REVISION_INICIAL si está vacía
'   Material        vínculo "SW-Material@<archivo>" (material asignado en SW)
'   Perfil          chapa: "Chapa 5/8" - 15.875 mm" (espesor de la chapa);
'                   otras piezas: no se toca ([REVISAR] si queda vacía)
'   Operación Manuf chapa: OP_CHAPA; otras: OP_PERFIL
'   Finish          TERMINACION
'   Project         PROYECTO (o el nombre del ensamble abierto)
'   SubAssembly     subensamble que contiene la pieza (si está en el
'                   ensamble principal: el nombre del ensamble principal)
' Propiedades de cada CONFIGURACIÓN:
'   DrawnBy         AUTOR
'   DrawnDate       fecha de hoy si está vacía
'   Weight          vínculo "SW-Mass@@<config>@<archivo>"
'   Configuración   nombre de la configuración; VACÍO si es Default, Mirror
'                   o Predeterminado (ver CONFIG_OCULTAS). El plano la
'                   muestra con $PRPSHEET:"Configuración".
'   Código          código que se graba con láser (lo usan las macros 10 y
'                   11): lo que va después de " - " en el nombre del
'                   archivo; si la configuración no es Default se agrega
'                   "-<config>"; si es Mirror, SUFIJO_MIRROR.
'   QuantxSubassembly  cantidad de esa pieza y configuración en UNA unidad
'                   del subensamble que la contiene (siempre se recalcula)
'   CuantxProject   cantidad total en el ensamble abierto x N_EQUIPOS
'                   (siempre se recalcula; nombre tal cual la plantilla)
'
' No se tocan: Aprobado, CheckedBy, CheckedDate (las carga quien aprueba),
' Quant (cantidad presupuestada) ni Description (opcional).
'
' Regla de llenado: las propiedades que ya tienen valor NO se pisan, salvo
' SOBREESCRIBIR = True. Las calculadas (Configuración, Weight, cantidades)
' se escriben siempre.
' Se saltean: componentes suprimidos, excluidos de la lista de materiales
' (también si lo está un subensamble padre), piezas de Toolbox y
' subensambles (solo se procesan piezas).
'
' No guarda (GUARDAR = False): revisar el log y usar Archivo > Guardar todo.
' Log: log_propiedades_plano.txt junto al ensamble, con [OK] / [REVISAR] /
' [ERROR]. Modo prueba: SOLO_PRUEBA_N = 3 procesa solo las 3 primeras piezas.
'
' Uso: abrir el ensamble (resuelto, no aligerado) y correr. Antes: copia de
' respaldo de la carpeta.
' ============================================================================
Option Explicit

' ================== CONFIGURACIÓN ==================
Const PROYECTO As String = ""             ' "" = nombre del ensamble abierto
Const AUTOR As String = ""                ' ej. "Ing. Juan Pablo Mendito"; "" = no tocar
Const TERMINACION As String = ""          ' ej. "Pintado blanco al horno"; "" = no tocar
Const OP_CHAPA As String = "Corte Laser"  ' Operación Manuf de las chapas
Const OP_PERFIL As String = ""            ' Operación Manuf de las demás piezas; "" = no tocar
Const REVISION_INICIAL As String = "0"
Const N_EQUIPOS As Long = 1               ' CuantxProject = cantidad en el ensamble x N_EQUIPOS
Const SUFIJO_MIRROR As String = "-M"      ' Código de la configuración Mirror = base & SUFIJO_MIRROR
Const CONFIG_OCULTAS As String = "|default|mirror|predeterminado|"   ' en minúsculas, entre barras
Const PROP_CONFIG As String = "Configuración"
Const PROP_CODIGO As String = "Código"
Const SOBREESCRIBIR As Boolean = False    ' True = pisa también lo que ya tiene valor
Const GUARDAR As Boolean = False          ' True = guarda cada pieza al terminar
Const SOLO_PRUEBA_N As Long = 0           ' 0 = todas; N = solo las N primeras piezas

Dim swApp As SldWorks.SldWorks
Dim sLog As String
Dim nOk As Long, nRev As Long, nErr As Long

Sub main()
    Set swApp = Application.SldWorks
    Dim swM As SldWorks.ModelDoc2
    Set swM = swApp.ActiveDoc
    If swM Is Nothing Then MsgBox "Abrir un ensamble.", vbExclamation: Exit Sub
    If swM.GetType <> swDocASSEMBLY Then MsgBox "El documento activo no es un ensamble.", vbExclamation: Exit Sub

    Dim asm As SldWorks.AssemblyDoc
    Set asm = swM
    asm.ResolveAllLightWeightComponents False

    Dim sTop As String, sProy As String
    sTop = NombreSinExt(swM.GetPathName)
    sProy = PROYECTO: If sProy = "" Then sProy = sTop
    Lg "Ensamble: " & swM.GetPathName
    Lg "Fecha: " & Format(Now, "dd/mm/yyyy hh:nn") & " | Proyecto: " & sProy & " | N_EQUIPOS: " & N_EQUIPOS
    Lg String(76, "-")

    ' --- 1. Contar instancias ---
    Dim dDoc As Object, dTot As Object, dSub As Object, dSubInst As Object, dSubCant As Object, dSubVarios As Object
    Set dDoc = CreateObject("Scripting.Dictionary")      ' ruta -> ModelDoc2
    Set dTot = CreateObject("Scripting.Dictionary")      ' ruta|config -> cantidad total
    Set dSub = CreateObject("Scripting.Dictionary")      ' ruta -> subensamble (primero encontrado)
    Set dSubInst = CreateObject("Scripting.Dictionary")  ' ruta|config -> instancia del padre que se cuenta
    Set dSubCant = CreateObject("Scripting.Dictionary")  ' ruta|config -> cantidad en esa instancia
    Set dSubVarios = CreateObject("Scripting.Dictionary") ' ruta -> lista de subensambles distintos
    dDoc.CompareMode = vbTextCompare: dTot.CompareMode = vbTextCompare: dSub.CompareMode = vbTextCompare
    dSubInst.CompareMode = vbTextCompare: dSubCant.CompareMode = vbTextCompare: dSubVarios.CompareMode = vbTextCompare

    Dim vC As Variant, i As Long, c As SldWorks.Component2, md As SldWorks.ModelDoc2
    Dim sRuta As String, sCfg As String, k As String, par As SldWorks.Component2, sPadre As String, sInst As String
    vC = asm.GetComponents(False)
    If IsEmpty(vC) Then MsgBox "El ensamble no tiene componentes.", vbExclamation: Exit Sub

    For i = 0 To UBound(vC)
        Set c = vC(i)
        If Not Contar(c) Then GoTo Siguiente
        Set md = c.GetModelDoc2
        If md Is Nothing Then
            Er "Componente no cargado (aligerado o sin archivo): " & c.Name2
            GoTo Siguiente
        End If
        If md.GetType <> swDocPART Then GoTo Siguiente
        If md.Extension.ToolboxPartType <> 0 Then GoTo Siguiente     ' 0 = no es Toolbox

        sRuta = md.GetPathName
        sCfg = c.ReferencedConfiguration
        k = sRuta & "|" & sCfg
        If Not dDoc.Exists(sRuta) Then dDoc.Add sRuta, md
        dTot(k) = dTot(k) + 1

        Set par = c.GetParent
        If par Is Nothing Then
            sPadre = sTop: sInst = "<principal>"
        Else
            sPadre = NombreSinExt(par.GetPathName): sInst = par.Name2
        End If
        If Not dSub.Exists(sRuta) Then dSub.Add sRuta, sPadre
        If InStr(1, "|" & dSubVarios(sRuta) & "|", "|" & sPadre & "|", vbTextCompare) = 0 Then
            dSubVarios(sRuta) = IIf(dSubVarios(sRuta) = "", "", dSubVarios(sRuta) & "|") & sPadre
        End If
        If Not dSubInst.Exists(k) Then dSubInst.Add k, sInst
        If StrComp(dSubInst(k), sInst, vbTextCompare) = 0 Then dSubCant(k) = dSubCant(k) + 1
Siguiente:
    Next i
    Lg "Piezas distintas encontradas: " & dDoc.Count
    Lg String(76, "-")

    ' --- 2. Completar cada pieza y configuración ---
    Dim vR As Variant, n As Long, j As Long, vCfg As Variant
    Dim cp As SldWorks.CustomPropertyManager, sArch As String, sBase As String
    Dim sPerfil As String, esChapa As Boolean, sCod As String, sVis As String
    Dim lE As Long, lW As Long
    vR = dDoc.Keys
    For n = 0 To UBound(vR)
        If SOLO_PRUEBA_N > 0 And n >= SOLO_PRUEBA_N Then
            Lg "MODO PRUEBA: se procesaron " & SOLO_PRUEBA_N & " piezas."
            Exit For
        End If
        sRuta = vR(n)
        Set md = dDoc(sRuta)
        sArch = Mid(sRuta, InStrRev(sRuta, "\") + 1)
        sBase = CodigoBase(NombreSinExt(sRuta))
        Lg ""
        Lg sArch

        ' Propiedades del archivo
        Set cp = md.Extension.CustomPropertyManager("")
        DatosPieza md, sPerfil, esChapa
        PropSi cp, "Revision", REVISION_INICIAL
        PropSi cp, "Material", Chr(34) & "SW-Material@" & sArch & Chr(34)
        If sPerfil <> "" Then PropSi cp, "Perfil", sPerfil
        If esChapa Then PropSi cp, "Operación Manuf", OP_CHAPA Else PropSi cp, "Operación Manuf", OP_PERFIL
        PropSi cp, "Finish", TERMINACION
        PropSi cp, "Project", sProy
        PropSi cp, "SubAssembly", dSub(sRuta)
        If InStr(dSubVarios(sRuta), "|") > 0 Then
            Rv "  está en varios subensambles (" & Replace(dSubVarios(sRuta), "|", ", ") & "): SubAssembly = " & dSub(sRuta)
        End If
        If Valor(cp, "Perfil") = "" Then Rv "  Perfil vacío (no es chapa): completar a mano."

        ' Propiedades de cada configuración
        vCfg = md.GetConfigurationNames
        For j = 0 To UBound(vCfg)
            sCfg = vCfg(j)
            k = sRuta & "|" & sCfg
            Set cp = md.Extension.CustomPropertyManager(sCfg)

            If EsOculta(sCfg) Then sVis = "" Else sVis = sCfg
            Prop cp, PROP_CONFIG, sVis

            If LCase(sCfg) = "mirror" Then
                sCod = sBase & SUFIJO_MIRROR
            ElseIf sVis = "" Then
                sCod = sBase
            Else
                sCod = sBase & "-" & sCfg
            End If
            PropSi cp, PROP_CODIGO, sCod

            PropSi cp, "DrawnBy", AUTOR
            PropSi cp, "DrawnDate", Format(Date, "dd/mm/yyyy")
            Prop cp, "Weight", Chr(34) & "SW-Mass@@" & sCfg & "@" & sArch & Chr(34)

            If dTot.Exists(k) Then
                Prop cp, "QuantxSubassembly", CStr(dSubCant(k))
                Prop cp, "CuantxProject", CStr(dTot(k) * N_EQUIPOS)
                Ok "  [" & sCfg & "] Código " & Valor(cp, PROP_CODIGO) & " | " & PROP_CONFIG & " '" & sVis & "' | x subens. " & dSubCant(k) & " | x proyecto " & dTot(k) * N_EQUIPOS
            Else
                Rv "  [" & sCfg & "] configuración no usada en el ensamble: cantidades sin tocar. Código " & Valor(cp, PROP_CODIGO)
            End If
        Next j

        If GUARDAR Then
            If Not md.Save3(swSaveAsOptions_Silent, lE, lW) Then Er "  no se pudo guardar (error " & lE & ")"
        End If
    Next n

    SaveLog swM
    MsgBox "Listo. Piezas: " & dDoc.Count & vbCrLf & _
           "[OK] " & nOk & "   [REVISAR] " & nRev & "   [ERROR] " & nErr & vbCrLf & vbCrLf & _
           IIf(GUARDAR, "Las piezas se guardaron.", "NO se guardó nada: revisar y usar Archivo > Guardar todo.") & vbCrLf & _
           "Detalle en log_propiedades_plano.txt", vbInformation, "Propiedades del plano"
End Sub

' El componente cuenta si ni él ni ningún padre está suprimido o excluido de la lista de materiales
Function Contar(ByVal c As SldWorks.Component2) As Boolean
    Dim p As SldWorks.Component2
    Set p = c
    Do While Not p Is Nothing
        If p.IsSuppressed Then Exit Function
        If p.ExcludeFromBOM Then Exit Function
        Set p = p.GetParent
    Loop
    Contar = True
End Function

' Chapa: Perfil con el espesor. Otras piezas: Perfil = "" (no se toca)
Sub DatosPieza(ByVal md As SldWorks.ModelDoc2, ByRef sPerfil As String, ByRef esChapa As Boolean)
    Dim f As SldWorks.Feature, sm As SldWorks.SheetMetalFeatureData
    sPerfil = "": esChapa = False
    Set f = md.FirstFeature
    Do While Not f Is Nothing
        If f.GetTypeName2 = "SheetMetal" Then
            Set sm = f.GetDefinition
            If Not sm Is Nothing Then
                esChapa = True
                sPerfil = "Chapa " & EspPerfil(sm.Thickness * 1000)
            End If
            Exit Sub
        End If
        Set f = f.GetNextFeature
    Loop
End Sub

Function EsOculta(ByVal sCfg As String) As Boolean
    EsOculta = (InStr(1, CONFIG_OCULTAS, "|" & LCase(Trim(sCfg)) & "|") > 0)
End Function

' "10.03.01.02 - G1" -> "G1"; sin " - " devuelve el nombre entero
Function CodigoBase(ByVal nombre As String) As String
    Dim p As Long
    p = InStrRev(nombre, " - ")
    If p > 0 Then CodigoBase = Trim(Mid(nombre, p + 3)) Else CodigoBase = Trim(nombre)
End Function

Function NombreSinExt(ByVal ruta As String) As String
    Dim s As String
    s = Mid(ruta, InStrRev(ruta, "\") + 1)
    If InStrRev(s, ".") > 0 Then s = Left(s, InStrRev(s, ".") - 1)
    NombreSinExt = s
End Function

' ---------- Propiedades ----------
Sub Prop(ByVal cp As SldWorks.CustomPropertyManager, ByVal nombre As String, ByVal sVal As String)
    cp.Add3 nombre, swCustomInfoText, sVal, swCustomPropertyReplaceValue
End Sub

' Escribe solo si está vacía (o si SOBREESCRIBIR). Valor "" = no tocar.
Sub PropSi(ByVal cp As SldWorks.CustomPropertyManager, ByVal nombre As String, ByVal sVal As String)
    If sVal = "" Then Exit Sub
    If SOBREESCRIBIR Or Valor(cp, nombre) = "" Then Prop cp, nombre, sVal
End Sub

Function Valor(ByVal cp As SldWorks.CustomPropertyManager, ByVal nombre As String) As String
    Dim v As String, r As String
    cp.Get4 nombre, False, v, r
    Valor = Trim(v)
End Function

' Espesor: 5/8" - 15.875 mm (o "12 mm" si no es fraccionario). Igual que la macro 17.
Function EspPerfil(ByVal mm As Double) As String
    Dim fr As Variant, vals As Variant, i As Long
    fr = Array("1/8""", "3/16""", "1/4""", "5/16""", "3/8""", "1/2""", "5/8""", "3/4""", "1""")
    vals = Array(3.175, 4.7625, 6.35, 7.9375, 9.525, 12.7, 15.875, 19.05, 25.4)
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

' ---------- Log ----------
Sub Lg(ByVal s As String): sLog = sLog & s & vbCrLf: End Sub
Sub Ok(ByVal s As String): nOk = nOk + 1: Lg "[OK] " & s: End Sub
Sub Rv(ByVal s As String): nRev = nRev + 1: Lg "[REVISAR] " & s: End Sub
Sub Er(ByVal s As String): nErr = nErr + 1: Lg "[ERROR] " & s: End Sub

Sub SaveLog(ByVal swM As SldWorks.ModelDoc2)
    Dim sP As String, f As Integer
    sP = Left(swM.GetPathName, InStrRev(swM.GetPathName, "\")) & "log_propiedades_plano.txt"
    Lg "": Lg "[OK] " & nOk & " | [REVISAR] " & nRev & " | [ERROR] " & nErr
    f = FreeFile
    Open sP For Output As #f
    Print #f, sLog
    Close #f
End Sub
