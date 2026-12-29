@echo off
rem Sin argumentos controla; con Instalar copia la maestra a esta PC; con Volver repone el respaldo; con Actualizar copia lo que falta, sin preguntar.
set ACCION=%1
if "%ACCION%"=="" set ACCION=Controlar
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0toolbox.ps1" -Accion %ACCION%
if /i not "%ACCION%"=="Actualizar" pause
