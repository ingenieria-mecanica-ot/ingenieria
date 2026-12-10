@echo off
rem Actualiza los plugins de Claude Code y el clon del repo ingenieria en esta PC.
rem Se copia fuera del clon (%LOCALAPPDATA%\ingenieria-actualizar) y lo corre el Programador de tareas:
rem las sesiones de Claude cambian de rama en C:\ingenieria y el archivo desaparece del clon.
rem El git pull va al final: este archivo puede cambiar con el pull.
set REPO=C:\ingenieria
set LOG=%LOCALAPPDATA%\ingenieria-actualizar.log
echo ==== %DATE% %TIME% >> "%LOG%"
for %%M in (ingenieria-mecanica-ot context-mode caveman i-have-adhd ponytail) do call claude plugin marketplace update %%M >> "%LOG%" 2>&1
for %%P in (ingenieria@ingenieria-mecanica-ot context-mode@context-mode caveman@caveman i-have-adhd@i-have-adhd ponytail@ponytail) do call claude plugin update %%P >> "%LOG%" 2>&1
rem Si una sesion dejo el clon en otra rama, no se toca esa rama: solo se adelanta main.
for /f %%B in ('git -C "%REPO%" branch --show-current') do set RAMA=%%B
if /i "%RAMA%"=="main" (git -C "%REPO%" pull --ff-only >> "%LOG%" 2>&1) else (git -C "%REPO%" fetch origin main:main >> "%LOG%" 2>&1 & echo Clon en la rama %RAMA%: main actualizado sin cambiar de rama >> "%LOG%")
