#Requires -RunAsAdministrator
<#
.SYNOPSIS
  Paso 1 de 2 de la instalación del entorno de simulación (lado Windows).

.DESCRIPTION
  - Habilita WSL2 e instala Ubuntu 24.04.
  - Crea %USERPROFILE%\.wslconfig con límites de memoria y núcleos SI NO EXISTE
    (si existe, no lo toca y muestra lo que propondría).
  - Instala ParaView (post-proceso) con winget.

  Se corre UNA vez por PC, en PowerShell como administrador:
      powershell -ExecutionPolicy Bypass -File herramientas\simulacion\entorno\instalar_windows.ps1

  Después: REINICIAR, abrir "Ubuntu 24.04" desde el menú Inicio, crear usuario
  y contraseña de Linux, y seguir con el paso 2 (instalar_wsl.sh). Ver
  herramientas/simulacion/README.md.
#>
$ErrorActionPreference = 'Stop'
$distro = 'Ubuntu-24.04'

Write-Host "== WSL2 + $distro"
# En PowerShell 5.1, redirigir el stderr de un ejecutable con
# ErrorActionPreference = Stop lanza una excepción; sin WSL instalado,
# 'wsl -l' escribe en stderr. Se consulta con Continue.
$ErrorActionPreference = 'Continue'
$instaladas = (& wsl.exe -l -q 2>&1 | Out-String) -replace "`0", '' -split "`r?`n" |
    ForEach-Object { $_.Trim() } | Where-Object { $_ -ne '' }
$ErrorActionPreference = 'Stop'
if ($instaladas -contains $distro) {
    Write-Host "   $distro ya está instalada"
} else {
    & wsl.exe --install -d $distro --no-launch
    if ($LASTEXITCODE -ne 0) { throw "wsl --install devolvió $LASTEXITCODE" }
    Write-Host "   Instalada. Si Windows lo pide, REINICIAR antes de abrirla."
}
& wsl.exe --set-default-version 2 | Out-Null

Write-Host "== .wslconfig"
$cfg = Join-Path $env:USERPROFILE '.wslconfig'
$ramGB = [math]::Floor((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)
$hilos = (Get-CimInstance Win32_Processor | Measure-Object NumberOfLogicalProcessors -Sum).Sum
# A WSL: 75 % de la RAM y todos los hilos menos 2, para que Windows siga usable.
$memWSL = [math]::Floor($ramGB * 0.75)
$procWSL = [math]::Max(1, $hilos - 2)
$propuesto = @"
[wsl2]
memory=${memWSL}GB
processors=$procWSL
swap=8GB
"@
if (Test-Path $cfg) {
    Write-Host "   Ya existe $cfg; no se modifica. Propuesta:"
    Write-Host $propuesto
} else {
    Set-Content -Path $cfg -Value $propuesto -Encoding ascii
    Write-Host "   Creado con memory=${memWSL}GB processors=$procWSL"
}

Write-Host "== ParaView"
$ErrorActionPreference = 'Continue'
$pv = winget list --id Kitware.ParaView -e | Select-String 'Kitware.ParaView'
if ($pv) { Write-Host "   ya instalado" }
else { winget install --id Kitware.ParaView -e --accept-package-agreements --accept-source-agreements }

Write-Host "== Acceso directo 'ParaView simulacion'"
# ParaView con el lector de Code_Aster (MED) habilitado y lectura desde WSL.
# Ver herramientas/simulacion/visualizacion/paraview.cmd.
$lanzador = Join-Path $PSScriptRoot '..\visualizacion\paraview.cmd' | Resolve-Path
$menu = Join-Path ([Environment]::GetFolderPath('Programs')) 'ParaView simulacion.lnk'
$pvExe = Get-ChildItem "$env:ProgramFiles\ParaView *\bin\paraview.exe" -ErrorAction SilentlyContinue |
    Select-Object -Last 1
$atajo = (New-Object -ComObject WScript.Shell).CreateShortcut($menu)
$atajo.TargetPath = $lanzador.Path
$atajo.WorkingDirectory = $env:USERPROFILE
$atajo.WindowStyle = 7   # la consola del .cmd, minimizada
if ($pvExe) { $atajo.IconLocation = $pvExe.FullName }
$atajo.Save()
Write-Host "   $menu"

Write-Host ""
Write-Host "Listo el paso 1. Reiniciar, abrir Ubuntu 24.04, crear el usuario y seguir con README.md, paso 2."
