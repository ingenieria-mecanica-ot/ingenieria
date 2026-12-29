# Repo `ingenieria` — oficina técnica (ingeniería mecánica)

Repo de trabajo de la organización `ingenieria-mecanica-ot`. Es genérico: sirve para todos los proyectos y para todo el equipo que se sume. Nada personal va acá.

## Antes de cualquier tarea
1. Las normas de trabajo están en `.claude/rules/normas-de-trabajo.md` y se cargan solas. Rigen siempre.
2. Identificá el proyecto y leé `proyectos/<proyecto>/CLAUDE.md`, `ESTADO.md`, `DECISIONES.md` y el último archivo de `handoffs/`.
3. Las preguntas de inicio van todas juntas y numeradas (skill `inicio-tarea`).

## Mapa del repo
| Ruta | Qué hay |
|---|---|
| `.claude/rules/normas-de-trabajo.md` | Normas de trabajo (fuente única) |
| `CONTRIBUTING.md` | Manual de uso del repositorio: ramas, zonas protegidas, roles, altas y bajas |
| `plugin/` | Plugin `ingenieria`: skills y hook de reglas para chat, Cowork, Claude Code e hilos |
| `solidworks-estructural/` | Plugin que pasa estructuras de RISA-3D a SolidWorks; su artefacto de reglas, en `herramientas/solidworks-estructural/` |
| `fea-uniones/` y `idea-statica-uniones/` | Plugins para uniones de acero en Code_Aster y en IDEA StatiCa; sus reglas se editan en `herramientas/definicion-fea-idea/` |
| `.claude-plugin/marketplace.json` | Convierte este repo en el marketplace del plugin |
| `plantillas/` | Memoria de cálculo (`plantilla_memoria.tex` + `calc.py`), `shigley-tikz.sty`, estilo de artefactos, handoff, estado y decisiones |
| `macros/` | Banco de macros de SolidWorks |
| `herramientas/` | Piloto, instalación del entorno, setup de la cuenta, cómo crear los proyectos con hilos (`proyectos-claude.md`), preferencias de la cuenta y scripts |
| `herramientas/simulacion/` | Estándar de FEA y CFD: procedimiento con IA, entorno, controles y guías |
| `proyectos/<proyecto>/` | Estado, decisiones, handoffs, supuestos, memorias y fuente de artefactos de cada proyecto |

## Fuera del repo
- CAD, STEP, exportaciones de RISA y PDF: Google Drive. El repo guarda la ruta y la fecha del archivo usado.
- Bibliografía: Google Drive `02 - Bibliografía Técnica` (.md Docling + catálogo), con el conector de Drive. Respaldo versionado: repo `ingenieria-mecanica-ot/biblioteca`, nunca agregado por defecto a un proyecto.
- Ningún archivo de más de 50 MB entra a este repo.

## Al cerrar una tarea
Skill `handoff`: handoff en `proyectos/<proyecto>/handoffs/`, actualizar `ESTADO.md`, `DECISIONES.md` y `supuestos.csv`, commit en la rama del hilo y PR. Lo que no queda en el repo no existe para la próxima sesión.
