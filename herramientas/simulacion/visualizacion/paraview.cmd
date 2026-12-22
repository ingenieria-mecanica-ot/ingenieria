@echo off
rem ParaView con lo que hace falta para leer resultados de WSL.
rem
rem   paraview.cmd                      abre ParaView (MED de Code_Aster habilitado)
rem   paraview.cmd ruta1 ruta2 ...      abre y muestra esas rutas (vista.py)
rem   paraview.cmd --png salida.png ruta1 ...   imagen sin ventana (pvpython)
rem
rem Dos ajustes que ParaView no trae de fabrica:
rem  - MEDReader (lector de Code_Aster) viene con ParaView pero sus DLL no estan
rem    en el PATH: sin esto el plugin falla con "No se puede encontrar el modulo".
rem  - HDF5 (base del formato MED) bloquea archivos y eso falla en rutas de red
rem    como \\wsl.localhost\...: HDF5_USE_FILE_LOCKING=FALSE lo evita.
setlocal
set "PV="
for /d %%D in ("%ProgramFiles%\ParaView *") do set "PV=%%D"
if not defined PV (
    echo No se encuentra ParaView en "%ProgramFiles%". Instalarlo con herramientas\simulacion\entorno\instalar_windows.ps1
    exit /b 1
)
for /d %%P in ("%PV%\bin\paraview-*") do set "PVPLUG=%%P\plugins"
set "PATH=%PVPLUG%\MEDReader;%PATH%"
set "HDF5_USE_FILE_LOCKING=FALSE"

if "%~1"=="--png" (
    "%PV%\bin\pvpython.exe" "%~dp0vista.py" %*
    exit /b %ERRORLEVEL%
)
if "%~1"=="" (
    start "" "%PV%\bin\paraview.exe"
    exit /b 0
)
rem Las rutas van a vista.py por variable de entorno, separadas por "|":
rem paraview.exe --script no le pasa argumentos al script.
set "SIM_VER="
:juntar
if "%~1"=="" goto abrir
set "SIM_VER=%SIM_VER%%~1|"
shift
goto juntar
:abrir
start "" "%PV%\bin\paraview.exe" --script="%~dp0vista.py"
