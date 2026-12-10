# Instalar el entorno: mismas reglas y plugins en todos lados

Se hace **una sola vez**. Después, todo lugar donde se use la cuenta carga lo mismo.

## Qué se instala
| Plugin | Marketplace | Qué hace | Dónde funciona |
|---|---|---|---|
| `ingenieria` | `ingenieria-mecanica-ot/ingenieria` | Normas, inicio de tarea, handoff | Skills: en todos lados. Hook de reglas: Claude Code y Cowork |
| `context-mode` | `mksglu/context-mode` | Saca las salidas grandes del contexto (ahorro de tokens) | Claude Code y Cowork. **No en el chat web ni en el celular**: el chat no corre hooks ni servidores MCP locales |
| `caveman` | `JuliusBrussee/caveman` | Respuestas cortas | Siempre activo donde corren hooks; en el chat, como skill |
| `i-have-adhd` | `ayghri/i-have-adhd` | Respuesta primero, pasos numerados | Se activa con `/i-have-adhd`; siempre activo solo con su hook opcional |
| `ponytail` | `DietrichGebert/ponytail` | Código y scripts mínimos | Claude Code (necesita `node`) |

## Paso 1 — Cuenta de claude.ai (cubre chat, celular, Cowork, Claude Code e hilos)
1. claude.ai → Customize → Plugins → Add → **Add marketplace**, cinco veces:
   `ingenieria-mecanica-ot/ingenieria` · `mksglu/context-mode` · `JuliusBrussee/caveman` · `ayghri/i-have-adhd` · `DietrichGebert/ponytail`
2. Activar: `ingenieria`, `context-mode`, `caveman`, `i-have-adhd`, `ponytail`. **No** activar `ingenieria-kit` acá: en claude.ai las dependencias no se instalan solas.
3. Lo activado en la cuenta llega a Claude Code en cada PC como `<plugin>@synced` al iniciar sesión, y a los hilos y sesiones en la nube.

## Paso 2 — Cada PC (solo si algo no aparece después del paso 1)
```
claude plugin list
claude plugin install ingenieria-kit --marketplace ingenieria-mecanica-ot/ingenieria
```
- Si un plugin aparece dos veces (copia local vieja + `@synced`), dejar una sola: `claude plugin uninstall <plugin>@<marketplace>` para la local.
- `context-mode`: verificar con `/context-mode:ctx-doctor`. Requiere Node.js 18 o más.
- Repo privado: si falla el clon, `gh auth login` o `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1`.

## Paso 3 — Repo `ingenieria`
`.claude/settings.json` ya declara los cinco marketplaces y los plugins activos. Quien abra el repo en Claude Code los tiene declarados; si falta alguno, Claude Code avisa que está activado y no instalado.

## Límite que no se puede saltear
El chat de claude.ai (web, escritorio, celular) solo carga **skills**: no corre hooks ni MCP locales. Ahí no hay context-mode ni activación automática por hook. Lo que llega al chat: la skill `normas-de-trabajo` (con la regla de respuestas cortas) y tus preferencias de cuenta.

## Node 24 en la nube (9 dic 2026)

Context Mode pide Node 24.15 o más nuevo; los contenedores de la nube traen Node 22. `.claude/settings.json` tiene un hook de inicio de sesión que instala Node 24 por npm (`npm i -g --force node@24`) cuando encuentra una versión menor. Aprobado por Fede el 9 dic. Probado a mano en un contenedor: `context-mode doctor` pasa con Node 24.23. Si `ctx_doctor` sigue fallando en D2 en la primera sesión, abrir una sesión nueva: el servidor de Context Mode arranca antes que el hook.

## Actualización automática en la PC (9–10 dic 2026)

`herramientas/actualizar.bat` actualiza los plugins de Claude Code y adelanta `main` en `C:\ingenieria` (si el clon quedó en la rama de un hilo, no la toca). Se instala **fuera del clon**, porque las sesiones de Claude cambian de rama en `C:\ingenieria` y el archivo desaparece. Una vez por PC, en cmd:

```
git -C C:\ingenieria fetch origin main
mkdir "%LOCALAPPDATA%\ingenieria-actualizar"
git -C C:\ingenieria show origin/main:herramientas/actualizar.bat > "%LOCALAPPDATA%\ingenieria-actualizar\actualizar.bat"
git -C C:\ingenieria show origin/main:herramientas/actualizar.vbs > "%LOCALAPPDATA%\ingenieria-actualizar\actualizar.vbs"
schtasks /create /tn "Ingenieria - actualizar" /tr "wscript.exe \"%LOCALAPPDATA%\ingenieria-actualizar\actualizar.vbs\"" /sc hourly /f
```

Corre cada hora sin ventana. Registro: `%LOCALAPPDATA%\ingenieria-actualizar.log`. Si cambia el `.bat` en el repo, se repiten las dos líneas de `git show`. Para quitarla: `schtasks /delete /tn "Ingenieria - actualizar" /f`.
