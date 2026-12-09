@echo off
rem Actualiza los plugins de Claude Code y el clon del repo ingenieria en esta PC.
rem Lo corre solo el Programador de tareas de Windows (ver herramientas/instalar-entorno.md).
rem El git pull va al final: este archivo puede cambiar con el pull.
set LOG=%LOCALAPPDATA%\ingenieria-actualizar.log
echo ==== %DATE% %TIME% >> "%LOG%"
for %%M in (ingenieria-mecanica-ot context-mode caveman i-have-adhd ponytail) do call claude plugin marketplace update %%M >> "%LOG%" 2>&1
for %%P in (ingenieria@ingenieria-mecanica-ot context-mode@context-mode caveman@caveman i-have-adhd@i-have-adhd ponytail@ponytail) do call claude plugin update %%P >> "%LOG%" 2>&1
git -C "%~dp0.." pull --ff-only >> "%LOG%" 2>&1
