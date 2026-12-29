# Biblioteca Toolbox de esta PC contra la maestra de G:. Uso y pruebas en LEEME.md.
param(
    [ValidateSet('Controlar', 'Instalar', 'Volver', 'Actualizar')][string]$Accion = 'Controlar',
    [string]$Maestra = 'G:\Unidades compartidas\Ingeniería\Recursos\REC-Componentes CAD Standard\REC.CAD.BUL-Bulonería\Toolbox Maestra',
    [string]$Biblioteca,
    [string]$VersionPC,
    [string]$Proceso = 'SLDWORKS',
    [string]$Registro = 'C:\ingenieria\toolbox-log'    # solo lo usa Actualizar: registro y respaldos
)
$ErrorActionPreference = 'Stop'

function Leer-Registro([string]$Clave, [string]$Valor) {
    foreach ($raiz in 'HKCU:', 'HKLM:') {
        $hallado = Get-ChildItem "$raiz\Software\SolidWorks" -ErrorAction SilentlyContinue |
            Where-Object { $_.PSChildName -match '^SOLIDWORKS 20\d\d$' } | Sort-Object PSChildName -Descending |
            ForEach-Object { (Get-ItemProperty "$($_.PSPath)\$Clave" -ErrorAction SilentlyContinue).$Valor } |
            Where-Object { $_ } | Select-Object -First 1
        if ($hallado) { return $hallado }
    }
    throw "No está en el registro: $Clave, $Valor"
}

function Comparar([string]$Carpeta, $Lista) {
    # Devuelve una fila por cada archivo que falta, difiere o sobra respecto de la lista.
    $esperados = @{}
    foreach ($f in $Lista) {
        $esperados[$f.ruta] = 1
        $archivo = Join-Path $Carpeta $f.ruta
        if (-not (Test-Path -LiteralPath $archivo)) { [pscustomobject]@{ Estado = 'FALTA'; Ruta = $f.ruta } }
        elseif ((Get-FileHash -LiteralPath $archivo -Algorithm SHA1 -ErrorAction Stop).Hash -ne $f.sha1) { [pscustomobject]@{ Estado = 'DIFIERE'; Ruta = $f.ruta } }
    }
    $base = (Get-Item -LiteralPath $Carpeta).FullName.TrimEnd('\').Length + 1
    Get-ChildItem -LiteralPath $Carpeta -Recurse -File -Force | ForEach-Object { $_.FullName.Substring($base) } |
        Where-Object { -not $esperados.ContainsKey($_) } | ForEach-Object { [pscustomobject]@{ Estado = 'SOBRA'; Ruta = $_ } }
}

function Exigir-SolidWorksCerrado {
    if (Get-Process -Name $Proceso -ErrorAction SilentlyContinue) { throw 'SolidWorks está abierto: guardá, cerralo y volvé a correr esto.' }
}

function Anotar([string]$Texto) {
    New-Item -ItemType Directory -Path $Registro -Force | Out-Null
    $linea = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $env:COMPUTERNAME  $Texto"
    Add-Content -LiteralPath "$Registro\toolbox.log" -Value $linea -Encoding UTF8
    $linea
}

function Actualizar($Lista, $Propias) {
    # Copia lo que falta y las piezas propias más nuevas en la maestra. No borra ni pisa nada más.
    $copiadas = @(); $avisos = @()
    foreach ($d in @(Comparar $Biblioteca $Lista | Where-Object { $_.Estado -ne 'SOBRA' })) {
        $origen = Join-Path "$Maestra\SOLIDWORKS Data" $d.Ruta
        $destino = Join-Path $Biblioteca $d.Ruta
        $nombre = Split-Path $d.Ruta -Leaf
        $sha = ($Lista | Where-Object { $_.ruta -eq $d.Ruta }).sha1
        if ($d.Estado -eq 'DIFIERE') {
            if ($Propias -notcontains $d.Ruta) { $avisos += "difiere y no es propia, no se toca: $nombre"; continue }
            # Una medida nueva hecha en esta PC todavía no está en la maestra: pisarla la perdería.
            if ((Get-Item -LiteralPath $destino).LastWriteTimeUtc -gt (Get-Item -LiteralPath $origen).LastWriteTimeUtc) { $avisos += "más nueva en esta PC, no se toca: $nombre"; continue }
        }
        $temporal = "$destino.nuevo"
        try {
            New-Item -ItemType Directory -Path (Split-Path $destino) -Force | Out-Null
            Copy-Item -LiteralPath $origen -Destination $temporal -Force
            if ((Get-FileHash -LiteralPath $temporal -Algorithm SHA1).Hash -ne $sha) { throw 'la maestra no coincide con su lista' }
            Exigir-SolidWorksCerrado
            if ($d.Estado -eq 'DIFIERE') {
                $respaldo = Join-Path "$Registro\respaldo-$fecha" $d.Ruta
                New-Item -ItemType Directory -Path (Split-Path $respaldo) -Force | Out-Null
                Copy-Item -LiteralPath $destino -Destination $respaldo
            }
            Move-Item -LiteralPath $temporal -Destination $destino -Force
            $copiadas += $nombre
        }
        catch {
            if (Test-Path -LiteralPath $temporal) { Remove-Item -LiteralPath $temporal -Force }
            $avisos += "sin copiar ${nombre}: $($_.Exception.Message)"
        }
    }
    $texto = "$($copiadas.Count) copiadas"
    if ($copiadas) { $texto += ": $($copiadas -join ', ')" }
    if ($avisos) { $texto += " | $($avisos.Count) avisos: $($avisos -join '; ')" }
    $texto
}

function Cambiar([string]$Actual, [string]$Nueva, [string]$Apartada) {
    # Dos cambios de nombre en el mismo disco; si falla el segundo, se deshace el primero.
    # Directory.Move es todo o nada; Move-Item, con un archivo en uso, deja la carpeta partida.
    [IO.Directory]::Move($Actual, $Apartada)
    try { [IO.Directory]::Move($Nueva, $Actual) }
    catch { [IO.Directory]::Move($Apartada, $Actual); throw }
}

try {
    if (-not $Biblioteca) { $Biblioteca = Leer-Registro 'General' 'Toolbox Data Location' }
    $Biblioteca = $Biblioteca.TrimEnd('\')
    $fecha = Get-Date -Format 'yyyyMMdd-HHmmss'

    Exigir-SolidWorksCerrado    # abierto, bloquea las piezas que usa y no se pueden comparar

    if ($Accion -eq 'Volver') {
        $respaldo = Get-ChildItem -Directory -Path (Split-Path $Biblioteca) -Filter "$(Split-Path $Biblioteca -Leaf) - respaldo *" |
            Sort-Object Name | Select-Object -Last 1
        if (-not $respaldo) { throw 'No hay ningún respaldo para volver.' }
        Cambiar $Biblioteca $respaldo.FullName "$Biblioteca - retirada $fecha"
        "OK: volvió la biblioteca de '$($respaldo.Name)'. La retirada queda en '$Biblioteca - retirada $fecha'."
        exit 0
    }

    $lista = @(Import-Csv -LiteralPath "$Maestra\lista-sha1.csv" -Encoding UTF8)
    if ($lista.Count -eq 0) { throw 'La lista de la maestra está vacía.' }
    # La tarea copia sola: una ruta de la lista no puede escribir fuera de la biblioteca.
    $base = [IO.Path]::GetFullPath($Biblioteca).TrimEnd('\') + '\'
    foreach ($f in $lista) {
        if ([IO.Path]::IsPathRooted($f.ruta) -or -not [IO.Path]::GetFullPath("$base$($f.ruta)").StartsWith($base, [StringComparison]::OrdinalIgnoreCase)) { throw "Ruta no permitida en la lista: $($f.ruta)" }
    }
    $propias = @(Import-Csv -LiteralPath "$Maestra\piezas-propias.csv" -Encoding UTF8 | Where-Object { $_.grupo -like '1-*' } |
        ForEach-Object { Join-Path $_.carpeta $_.archivo })

    if ($Accion -eq 'Actualizar') {
        $versionMaestra = [regex]::Match((Get-Content -Raw -LiteralPath "$Maestra\version.txt"), '\d+\.\d+\.\d+\.\d+').Value
        if (-not $VersionPC) { $VersionPC = (Get-Item (Join-Path (Leer-Registro 'Setup' 'SolidWorks Folder') 'sldworks.exe')).VersionInfo.ProductVersion }
        if ($VersionPC.Trim() -ne $versionMaestra) { throw "Versión distinta: esta PC tiene $VersionPC y la maestra es de $versionMaestra." }
        Anotar (Actualizar $lista $propias)
        exit 0
    }

    if ($Accion -eq 'Controlar') {
        $dif = @(Comparar $Biblioteca $lista)
        $dif | Group-Object Estado | ForEach-Object { "$($_.Name): $($_.Count)" }
        $dif | Select-Object -First 40 | ForEach-Object { "  $($_.Estado)  $($_.Ruta)" }
        $mal = @($dif | Where-Object { $propias -contains $_.Ruta })
        $mal | ForEach-Object { "PIEZA PROPIA $($_.Estado): $($_.Ruta)" }
        "$($lista.Count) archivos en la maestra, $($propias.Count) piezas propias, $($mal.Count) piezas propias con problema, $($dif.Count) diferencias."
        if ($dif.Count) { exit 1 } else { exit 0 }
    }

    if (-not $VersionPC) { $VersionPC = (Get-Item (Join-Path (Leer-Registro 'Setup' 'SolidWorks Folder') 'sldworks.exe')).VersionInfo.ProductVersion }
    $versionMaestra = [regex]::Match((Get-Content -Raw -LiteralPath "$Maestra\version.txt"), '\d+\.\d+\.\d+\.\d+').Value
    if ($VersionPC.Trim() -ne $versionMaestra) { throw "Versión distinta: esta PC tiene $VersionPC y la maestra es de $versionMaestra." }

    $nueva = "$Biblioteca - nueva $fecha"
    robocopy "$Maestra\SOLIDWORKS Data" $nueva /E /COPY:DAT /DCOPY:T /MT:16 /R:2 /W:2 /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Falló la copia (robocopy $LASTEXITCODE). La biblioteca en uso no se tocó; queda '$nueva'." }
    $dif = @(Comparar $nueva $lista)
    if ($dif.Count) {
        $dif | Select-Object -First 20 | ForEach-Object { "  $($_.Estado)  $($_.Ruta)" }
        throw "La copia no coincide con la lista ($($dif.Count) diferencias). La biblioteca en uso no se tocó; queda '$nueva'."
    }
    if ((Get-Acl -LiteralPath $nueva).AccessToString -ne (Get-Acl -LiteralPath $Biblioteca).AccessToString) {
        throw "Los permisos de '$nueva' no son los de la biblioteca en uso, que no se tocó."
    }
    Exigir-SolidWorksCerrado
    Cambiar $Biblioteca $nueva "$Biblioteca - respaldo $fecha"
    "OK: $($lista.Count) archivos iguales a la maestra, $($propias.Count) piezas propias presentes. La anterior queda en '$Biblioteca - respaldo $fecha'."
    exit 0
}
catch {
    if ($Accion -eq 'Actualizar') { Anotar "sin cambios: $($_.Exception.Message)"; exit 2 }
    "FALLA: $($_.Exception.Message)"
    exit 2
}
