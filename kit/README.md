# ingenieria-kit

Plugin sin contenido propio: solo declara como dependencias los plugins de terceros que la oficina técnica usa siempre. En Claude Code, instalarlo instala los cuatro.

| Plugin | Marketplace (repo) | Para qué |
|---|---|---|
| context-mode | `mksglu/context-mode` | Procesa salidas grandes (logs, lecturas, búsquedas) fuera del contexto y guarda el historial de la sesión |
| caveman | `JuliusBrussee/caveman` | Respuestas cortas en la conversación |
| i-have-adhd | `ayghri/i-have-adhd` | Respuesta primero, pasos numerados, sin relleno |
| ponytail | `DietrichGebert/ponytail` | Código y scripts mínimos, sin sobreingeniería |

Instalar en Claude Code (un paso):

```
/plugin install ingenieria-kit --marketplace ingenieria-mecanica-ot/ingenieria
```

En claude.ai las dependencias no se instalan solas: cada plugin se activa una vez en Customize → Plugins (ver `herramientas/instalar-entorno.md`).
