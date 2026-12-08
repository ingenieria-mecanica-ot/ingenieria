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
