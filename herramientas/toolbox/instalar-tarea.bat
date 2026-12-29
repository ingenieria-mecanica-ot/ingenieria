@echo off
rem Da de alta la tarea que mantiene la Toolbox al dia. Con Baja, la quita.
set ACCION=%1
if "%ACCION%"=="" set ACCION=Alta
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tarea.ps1" -Accion %ACCION%
pause
