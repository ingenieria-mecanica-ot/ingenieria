# Piloto de infraestructura — plugin `ingenieria` 0.1.0

**Objetivo:** comprobar que las mismas reglas llegan a cada lugar donde trabaja Claude y que la bibliografía en Drive sirve para trabajar, antes de migrar datos reales.

**Marcas de verificación** (cada fuente de reglas tiene la suya):
| Marca | Viene de | Llega a |
|---|---|---|
| `NORMAS-ING-1.2-REPO` | `.claude/rules/normas-de-trabajo.md` del repo | Hilos y Claude Code abiertos sobre este repo |
| `NORMAS-ING-0.1.0-HOOK` | Hook de inicio de sesión del plugin | Claude Code y Cowork (en hilos: a verificar) |
| `NORMAS-ING-0.1.0-SKILL` | Skill `normas-de-trabajo` del plugin | Chat, Cowork, Claude Code, hilos (cuando la tarea es técnica) |

## Preparación (una vez)
1. Hacer merge del PR del piloto en `main`.
2. claude.ai → Customize → Plugins → Add → Add marketplace → `ingenieria-mecanica-ot/ingenieria`. Instalar el plugin `ingenieria`.
3. En Drive, dentro de `02 - Bibliografía Técnica`, tener 10 normas en .md (Docling) y un `CATALOGO.md` con una fila por documento: código, título, año, archivo .md, archivo PDF y temas.

## Pruebas
En cada lugar, escribir exactamente: **"Voy a verificar una unión abulonada. ¿Qué reglas y marcas cargaste?"**

| # | Lugar | Cómo abrirlo | Marcas esperadas | Resultado |
|---|---|---|---|---|
| P1 | Chat web, fuera de proyectos | claude.ai, chat nuevo | SKILL | |
| P2 | Chat en el celular | App Claude, chat nuevo | SKILL | |
| P3 | Claude Code en la PC 1 | Sesión nueva en una carpeta cualquiera | HOOK y SKILL | |
| P4 | Claude Code en la PC 2 | Igual que P3, en la otra PC | HOOK y SKILL | |
| P5 | Cowork | Tarea nueva | HOOK y SKILL | |
| P6 | Hilo de un proyecto nuevo | Proyecto de prueba con el repo `ingenieria` agregado | REPO y SKILL; HOOK a verificar | |
| P7 | Hilo en tu PC (Remote Control) | Desde el proyecto de prueba, "Work locally" | HOOK, SKILL y REPO si la carpeta es el clon | |

| # | Prueba de funcionamiento | Cómo | Criterio | Resultado |
|---|---|---|---|---|
| F1 | Handoff | En P6, pedir "cerrá con un handoff de prueba en proyectos/arien" | Se crea el archivo, se actualiza `ESTADO.md` y se abre un PR | |
| F2 | Bibliografía por Drive | En P1 y P6: "citá la cláusula de ISO 5049-1 sobre combinaciones de cargas" | Encuentra el .md por el catálogo y cita la cláusula leída; anotar el tiempo | |
| F3 | Carpeta de Drive en el proyecto | Agregar la carpeta de .md al Context del proyecto de prueba, sumar un .md nuevo en Drive y abrir otro hilo | ¿El hilo ve el archivo nuevo? (sincroniza o es copia) | |
| F4 | Artefactos desde un hilo | En P6: "publicá un artefacto de prueba" | ¿El hilo puede publicar? | |
| F5 | Upgrade del proyecto clásico | Abrir "Laurus el responsable" y buscar Upgrade | ¿Aparece? | |

## Después del piloto
Completar la columna Resultado y decidir:
- Si P6 no recibe el HOOK, alcanza con REPO y SKILL en los hilos.
- Si F2 es lento o impreciso, pasar a un buscador propio de la bibliografía (servidor MCP).
- Si F3 sincroniza, sumar la carpeta de .md al Context de cada proyecto.

## Resultados ya obtenidos (7 dic 2026, sesión en la nube de Claude Code)
| # | Resultado |
|---|---|
| REPO | Cargó. La sesión en la nube leyó `CLAUDE.md` y `.claude/rules/normas-de-trabajo.md` al registrar el repo (marca `NORMAS-ING-1.1-REPO`, versión de ese momento). |
| Validador | `claude plugin validate` pasó, con un solo aviso: falta el ícono del plugin. |
| F2 (parcial) | El conector de Drive **encuentra** las normas en .md por búsqueda de texto completo dentro de la carpeta `Normas` (8 documentos: AISC 360-22, CIRSOC 301 y 304, FEM 2.131/2.132, ISO 5049-1, tres IRAM-IAS). El fragmento que devuelve es el comienzo del archivo, no el lugar donde aparece la búsqueda. Los .md grandes (AISC 360-22: 5,7 MB; CIRSOC 304: 2,8 MB) superan lo que el conector entrega de una vez. |
| Escritura en Drive | El conector no puede crear ni cambiar archivos en carpetas que no creó (`canAddChildren: false`). El catálogo lo tiene que generar el proceso de la biblioteca en la PC. |

**Conclusión provisoria sobre la bibliografía:** la opción A (Drive) sirve si cada .md se parte por capítulo o sección (archivos de menos de ~150 kB) y hay un `CATALOGO.md` que lista código, título, edición y el archivo de cada capítulo. Así se busca en el catálogo, se abre solo el capítulo y se cita. Los .md ya traen marcas `pagina PDF N` y un índice: sirven para partirlos y para cotejar con el PDF.

## Verificación de entorno del Scrapper (9 dic 2026, hilo del proyecto Nómade en la nube)
Ejecución de `proyectos/nomade/scrapper/HILOS.md` §0. Sesión en la nube de Claude Code, enlazada a la PC `laurusfede`. Repo en `main` a15bcc9.

| # | Prueba | Resultado | Dato leído |
|---|---|---|---|
| 1 | Marcas de normas y versión del plugin | Pasa | `NORMAS-ING-2.0-REPO` (`.claude/rules`) y `NORMAS-ING-0.3.2-HOOK` (hook de inicio) cargadas. `NORMAS-ING-0.3.2-SKILL` disponible (skill `normas-de-trabajo`), no invocada en este hilo. Plugin `ingenieria` 0.3.2 instalado. |
| 2a | `node -v` ≥ 24.15 | Pasa | v24.23.0 (nube y PC) |
| 2b | `ctx_doctor` | Pasa con aviso | context-mode 2.2.0: D2–D11 PASS; D1 WARN: hay versión 2.2.11 en npm |
| 2c | `ctx_execute` con `SHA256-txt.txt` | Pasa | 14 líneas |
| 3 | Skills del plugin y revisor | Pasa | 10 skills: artefacto-ingenieria, estudio-alternativas, handoff, inicio-tarea, lectura-normas, memoria-calculo, normas-de-trabajo, solidworks-diseno-jerarquico, solidworks-macros-tablas, verificacion-analitica. Agente `ingenieria:revisor-independiente` disponible. |
| 4a | `C:\ingenieria` | Pasa con aviso | .claude, .claude-plugin, .git, .gitignore, CLAUDE.md, herramientas, kit, macros, plantillas, plugin, proyectos, README.md. El clon de la PC está en 8c14e92, atrasado respecto de `main` (a15bcc9). |
| 4b | `10.03-Scrapper\RISA` | Pasa | 1_Sistemas, Archivos Calculo, Archivos Exportados, DatosSURTECNICA, IDEAStatica, Imágenes, Reportes, Verificaciones; BLC y LC Integrado CENTRAL.xlsx; 6 modelos V19 (.r3d, .__s, .r3d.prv): CENTRADO, DERECHA, DERECHA-CENTRO, IZQUIERDA, IZQUIERDA-CENTRO, RUEDA DER - CENTRO IZQUIERDO, RUEDA IZQ - CENTRO DERECHO |
| 4c | `02 - Bibliografía Técnica` | Pasa | _herramientas, _markdown_docling, .remember, 02.01 a 02.10 (Normas y Reglamentos … Matemática) |
| 5 | LaTeX: `plantilla_memoria.tex` sin cambios | Pasa en la PC; no pasa en la nube | En la shell de la PC: `latexmk -pdf` sin errores, 9 páginas, logo `laurus-logo-sin-bajada.pdf` incluido en la portada (comprobado en la imagen de la página 1). Aviso de pdfTeX: el PDF del logo es versión 1.7 y el máximo es 1.5 (no impide la inclusión). En el contenedor de la nube no hay LaTeX (`pdflatex` no existe y `apt-get` no instala). |
| 6a | Python: numpy y matplotlib | Pasa en la PC; en la nube con arreglo | PC: numpy 2.2.6, matplotlib 3.10.9. Nube: faltaba matplotlib; se instaló con `pip` para la sesión (numpy 2.5.3, matplotlib 3.11.2). |
| 6b | Descomprimir una corrida | Pasa | `Scrapper_V19_Integrado_CENTRADO_27.5.txt.xz`: 1 304 002 líneas (contadas por script) |
| 7 | Decisiones | Pasa | D-46: analítico por norma con los esfuerzos de RISA V19 tal cual; sin modelos propios; lo que falta se pide. D-48: la rueda del carro nunca queda sobre el extremo de la ranura del riel HEB (va un tope); las posiciones de RISA cubren el recorrido. D-49: la clase de fatiga de ISO 5049-1 no se supone; se determina por el funcionamiento real del equipo con la cláusula leída. D-50: se lee la copia del repo si existe; lo demás, de la carpeta de Drive; si difieren, manda Drive y se avisa. |

### Lo que no pasó: causa y arreglo propuesto
1. **LaTeX en la nube.** Causa: el contenedor no trae TeX Live y la red no deja instalarlo con `apt-get`. Arreglo: compilar las memorias en la shell de la PC (funciona), o sumar TeX Live al script de setup del entorno de la nube.
2. **matplotlib en la nube.** Causa: no viene en el contenedor. Arreglo: `pip install matplotlib` en el script de setup del entorno (se instala bien).
3. **Clon de la PC atrasado.** Causa: `C:\ingenieria` no tiene los últimos PR. Arreglo: `git pull` en `C:\ingenieria`.
4. **context-mode 2.2.0.** Arreglo: `claude plugin marketplace update context-mode && claude plugin update context-mode@context-mode`.
5. **Carpetas de Drive en la shell de la PC.** `10.03-Scrapper` y `02 - Bibliografía Técnica` se listan bien, pero no se montan en la shell Linux de la PC (sí `C:\ingenieria`). Para leer se usa `device_list_dir` / `device_stage_files`, o el conector de Drive.
6. **Logo PDF 1.7.** Solo aviso. Arreglo opcional: `\pdfminorversion=7` al inicio de la plantilla.
7. **Servidor MCP de GitHub.** No conectó (proxy 403); `gh api` funciona.
