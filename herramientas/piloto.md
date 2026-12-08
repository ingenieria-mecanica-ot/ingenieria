# Piloto de infraestructura — plugin `ingenieria` 0.1.0

**Objetivo:** comprobar que las mismas reglas llegan a cada lugar donde trabaja Claude y que la bibliografía en Drive sirve para trabajar, antes de migrar datos reales.

**Marcas de verificación** (cada fuente de reglas tiene la suya):
| Marca | Viene de | Llega a |
|---|---|---|
| `NORMAS-ING-1.1-REPO` | `.claude/rules/normas-de-trabajo.md` del repo | Hilos y Claude Code abiertos sobre este repo |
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
| F1 | Handoff | En P6, pedir "cerrá con un handoff de prueba en proyectos/silo" | Se crea el archivo, se actualiza `ESTADO.md` y se abre un PR | |
| F2 | Bibliografía por Drive | En P1 y P6: "citá la cláusula de ISO 5049-1 sobre combinaciones de cargas" | Encuentra el .md por el catálogo y cita la cláusula leída; anotar el tiempo | |
| F3 | Carpeta de Drive en el proyecto | Agregar la carpeta de .md al Context del proyecto de prueba, sumar un .md nuevo en Drive y abrir otro hilo | ¿El hilo ve el archivo nuevo? (sincroniza o es copia) | |
| F4 | Artefactos desde un hilo | En P6: "publicá un artefacto de prueba" | ¿El hilo puede publicar? | |
| F5 | Upgrade del proyecto clásico | Abrir "Laurus Fede" y buscar Upgrade | ¿Aparece? | |

## Después del piloto
Completar la columna Resultado y decidir:
- Si P6 no recibe el HOOK, alcanza con REPO y SKILL en los hilos.
- Si F2 es lento o impreciso, pasar a un buscador propio de la bibliografía (servidor MCP).
- Si F3 sincroniza, sumar la carpeta de .md al Context de cada proyecto.
