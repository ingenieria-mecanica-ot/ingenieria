# Pruebas de toolbox.ps1 en carpetas de ensayo. No toca C:\SOLIDWORKS Data ni G:.
$ErrorActionPreference = 'Stop'
$t = Join-Path $env:TEMP "ensayo-toolbox-$PID"
$m = "$t\maestra"; $b = "$t\pc\SOLIDWORKS Data"
$script:fallas = 0
function Armar {
    if (Test-Path $t) { Get-ChildItem $t -Recurse -File | ForEach-Object { $_.IsReadOnly = $false }; Remove-Item $t -Recurse -Force }
    New-Item -ItemType Directory "$m\SOLIDWORKS Data\browser\ISO", "$b\browser\ISO" -Force | Out-Null
    'bulon' | Set-Content "$m\SOLIDWORKS Data\browser\ISO\ISO 1 - Bulón.SLDPRT"; 'dos' | Set-Content "$m\SOLIDWORKS Data\browser\ISO\b.sldprt"
    (Get-Item "$m\SOLIDWORKS Data\browser\ISO\b.sldprt").IsReadOnly = $true
    'vieja' | Set-Content "$b\browser\ISO\b.sldprt"; 'local' | Set-Content "$b\browser\local.txt"
    'sldworks.exe 1.2.3.4' | Set-Content "$m\version.txt"
    Get-ChildItem "$m\SOLIDWORKS Data" -Recurse -File | ForEach-Object { [pscustomobject]@{ ruta = $_.FullName.Substring("$m\SOLIDWORKS Data\".Length); sha1 = (Get-FileHash $_.FullName -Algorithm SHA1).Hash } } | Export-Csv "$m\lista-sha1.csv" -NoTypeInformation -Encoding UTF8
    [pscustomobject]@{ grupo = '1-propia'; carpeta = 'browser\ISO'; archivo = 'ISO 1 - Bulón.SLDPRT' } | Export-Csv "$m\piezas-propias.csv" -NoTypeInformation -Encoding UTF8
}
function Correr([string]$Accion, [string]$Version = '1.2.3.4', [string]$Proceso = 'no-existe') {
    $script:salida = (powershell -NoProfile -ExecutionPolicy Bypass -File "$PSScriptRoot\toolbox.ps1" -Accion $Accion -Maestra $m -Biblioteca $b -VersionPC $Version -Proceso $Proceso -Registro "$t\log") -join "`n"
    $script:codigo = $LASTEXITCODE
}
function Verificar([string]$Nombre, [bool]$Bien) {
    if (-not $Bien) { $script:fallas++ }
    "$(if ($Bien) { 'OK   ' } else { 'FALLA' }) $Nombre$(if (-not $Bien) { "`n$($script:salida)" })"
}
function Intacta { (Get-Content "$b\browser\ISO\b.sldprt") -eq 'vieja' -and (Test-Path "$b\browser\local.txt") -and -not (Get-ChildItem "$t\pc" -Filter '*respaldo*') }

Armar; Correr 'Controlar'
Verificar 'Controlar avisa la pieza propia que falta, la distinta y la que sobra' ($codigo -eq 1 -and $salida -match 'PIEZA PROPIA FALTA' -and $salida -match 'DIFIERE' -and $salida -match 'SOBRA' -and (Intacta))
Correr 'Instalar'
Verificar 'Instalar deja la maestra, con solo lectura, y respalda la anterior' ($codigo -eq 0 -and (Get-Item "$b\browser\ISO\b.sldprt").IsReadOnly -and (Get-ChildItem "$t\pc\*respaldo*\browser\local.txt"))
Correr 'Controlar'; Verificar 'Controlar da 0 diferencias después de instalar' ($codigo -eq 0)
Correr 'Volver'; Verificar 'Volver repone la anterior' ($codigo -eq 0 -and (Get-Content "$b\browser\ISO\b.sldprt") -eq 'vieja')
Correr 'Volver'; Verificar 'Volver sin respaldo falla' ($codigo -eq 2)
Armar; Correr 'Instalar' '9.9.9.9'; Verificar 'Versión distinta: no toca nada' ($codigo -eq 2 -and (Intacta))
Armar; Correr 'Instalar' '1.2.3.4' 'powershell'; Verificar 'SolidWorks abierto: no toca nada' ($codigo -eq 2 -and (Intacta))
Armar; Remove-Item "$m\SOLIDWORKS Data\browser\ISO\ISO 1 - Bulón.SLDPRT"; Correr 'Instalar'; Verificar 'Copia incompleta: no toca la biblioteca' ($codigo -eq 2 -and $salida -match 'FALTA' -and (Intacta))
Armar; $abierto = [IO.File]::Open("$b\browser\local.txt", 'Open', 'Read', 'None'); Correr 'Instalar'; $abierto.Close()
Verificar 'Archivo en uso: la biblioteca queda como estaba' ($codigo -eq 2 -and (Intacta))
Armar; Correr 'Instalar'; $abierto = [IO.File]::Open("$b\browser\ISO\ISO 1 - Bulón.SLDPRT", 'Open', 'Read', 'None'); Correr 'Controlar'; $abierto.Close()
Verificar 'Controlar con un archivo bloqueado falla, no informa diferencia' ($codigo -eq 2 -and $salida -notmatch 'DIFIERE')
Armar; Correr 'Controlar' '1.2.3.4' 'powershell'; Verificar 'Controlar con SolidWorks abierto se detiene' ($codigo -eq 2)

$propia = 'browser\ISO\ISO 1 - Bulón.SLDPRT'
function Lineas { @(Get-Content "$t\log\toolbox.log" -Encoding UTF8).Count }
Armar; Correr 'Actualizar'
Verificar 'Actualizar copia la que falta; no pisa la que no es propia ni borra la que sobra' ($codigo -eq 0 -and $salida -match '1 copiadas: ISO 1 - Bulón' -and $salida -match 'no es propia, no se toca: b.sldprt' -and (Get-Content "$b\$propia") -eq 'bulon' -and (Intacta))
Correr 'Actualizar'; Verificar 'Actualizar otra vez: 0 copiadas y una línea por corrida' ($salida -match ' 0 copiadas' -and (Lineas) -eq 2)
'anterior' | Set-Content "$b\$propia"; (Get-Item "$b\$propia").LastWriteTime = (Get-Date).AddDays(-9); Correr 'Actualizar'
Verificar 'Propia cambiada en la maestra: la respalda y la reemplaza' ((Get-Content "$b\$propia") -eq 'bulon' -and (Get-Content (Get-ChildItem "$t\log\respaldo-*\$propia").FullName) -eq 'anterior')
'medida nueva' | Set-Content "$b\$propia"; (Get-Item "$b\$propia").LastWriteTime = (Get-Date).AddDays(1); Correr 'Actualizar'
Verificar 'Propia más nueva en esta PC: no se toca' ($salida -match 'más nueva en esta PC' -and (Get-Content "$b\$propia") -eq 'medida nueva')
Armar; 'otra cosa' | Set-Content "$m\SOLIDWORKS Data\$propia"; Correr 'Actualizar'
Verificar 'Maestra a medio sincronizar: no copia ni deja restos' ($salida -match 'no coincide con su lista' -and -not (Get-ChildItem "$b\browser\ISO" -Filter 'ISO 1*'))
Armar; Correr 'Actualizar' '1.2.3.4' 'powershell'; Verificar 'Actualizar con SolidWorks abierto: solo anota' ($salida -match 'SolidWorks está abierto' -and (Lineas) -eq 1 -and -not (Test-Path "$b\$propia"))
Armar; Correr 'Actualizar' '9.9.9.9'; Verificar 'Actualizar con otra versión: solo anota' ($salida -match 'Versión distinta' -and -not (Test-Path "$b\$propia"))
foreach ($mala in '..\..\fuera.txt', 'C:\fuera.txt') {
    Armar; 'x' | Set-Content "$m\fuera.txt"; Add-Content "$m\lista-sha1.csv" "`"$mala`",`"$((Get-FileHash "$m\fuera.txt" -Algorithm SHA1).Hash)`"" -Encoding UTF8
    Correr 'Actualizar'; Verificar "Ruta fuera de la biblioteca ($mala): no copia nada" ($codigo -eq 2 -and $salida -match 'Ruta no permitida' -and -not (Test-Path "$t\fuera.txt") -and -not (Test-Path "$b\$propia"))
}
Armar; Rename-Item $m 'desmontada'; Correr 'Actualizar'; Verificar 'Actualizar sin G: solo anota' ($salida -match 'sin cambios' -and (Lineas) -eq 1 -and (Intacta))
Armar; Remove-Item $t -Recurse -Force
"$fallas fallas"; exit $fallas
