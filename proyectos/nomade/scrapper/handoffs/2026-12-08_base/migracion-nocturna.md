# Handoff — Nómade — migración al repo — 2026-12-08

**ID:** H-20261208-migracion · **Rama / PR:** `migracion/nomade` / PR a `main` (a mergear por Fede) · **Sesión:** chat del proyecto clásico "Laurus Fede", trabajo nocturno sin supervisión

## Objetivo de la sesión
Pasar al repo lo que el proyecto Nómade tenía solo en el proyecto clásico de claude.ai, para que los hilos nuevos arranquen con el historial completo.

## Estado al cerrar
| Tema | Estado | Detalle |
|---|---|---|
| Registro de decisiones sep–dic 2026 | hecho | Copia fiel en `memoria-inicial/registro-proyecto-sep-dic-2026.md` y `registro-uniones-dic-2026.md` |
| `DECISIONES.md` | hecho, a revisar | D-001 a D-038 extraídas por script de las líneas "decisión"/"definido". Revisar temas y reemplazos |
| `ESTADO.md` | hecho | Armado con el estado de uniones del 7 dic y el resumen ejecutivo del 3 dic |
| `supuestos.csv` | parcial | Solo los 20 supuestos de la memoria de la vía Rev. 5 (S-001 a S-020). Los registros de supuestos de las otras memorias siguen dentro de cada .tex |
| Índice de memorias | hecho | `memorias/INDICE.md`: 29 memorias .tex y 15 notas .md, con fecha y revisión |
| Texto de las memorias | **no migrado** | Leer cada .tex desde el proyecto clásico lo mete entero al contexto (40 kB cada una) y no trae figuras ni scripts. El paquete completo está en `D:\LAURUS\NEXA`: se sube desde la PC (paso 2 abajo) |
| Organización del CAD 10.03 / 10.04 | hecho | Copia fiel en `memoria-inicial/organizacion-cad-10.03-10.04.md` |

## Decisiones de Fede
Ninguna nueva en esta sesión. Las históricas están en `DECISIONES.md`.

## Supuestos
| ID | Dato | Valor | Estado |
|---|---|---|---|
| S-001 a S-020 | Vía del puente (memoria Rev. 5) | ver `supuestos.csv` | siguen abiertos. Renumerados en orden desde los IDs de la memoria (S1/S4, S3, S10–S12, S14–S18, S21–S30; el ID original está en la columna de justificación). No se migraron S13 (cerrado en la memoria) ni los que la tabla de la Rev. 5 ya no lista. S-010 contradice el registro del 2 dic y S-009 pide un ensayo: consultar |

## Entregables y archivos tocados
| Qué | Ruta |
|---|---|
| Registro y copias fieles | `proyectos/nomade/memoria-inicial/` |
| Estado, decisiones, supuestos | `proyectos/nomade/ESTADO.md`, `DECISIONES.md`, `supuestos.csv` |
| Índice de memorias | `proyectos/nomade/memorias/INDICE.md` |
| Script de extracción | `herramientas/scripts/decisiones.py` |

## Pendientes y próximos pasos
1. **Fede:** revisar `DECISIONES.md` (temas, reemplazos, decisiones que falten) y mergear el PR.
2. **Fede, en la PC de FEA, con Claude Code abierto en el repo:** subir el paquete de memorias de `D:\LAURUS\NEXA`. Prompt sugerido:
   > Copiá a `proyectos/nomade/memorias/<tema>/rev-N/` las memorias vigentes de `D:\LAURUS\NEXA` (tex, calc.py y demás scripts, figuras, PDF). Ningún archivo de más de 50 MB; nada de STEP, RISA ni SolidWorks (eso queda en Drive). Actualizá `memorias/INDICE.md` con la ruta de cada una, commit en una rama `migracion/nomade-memorias` y PR.
3. Recalcular las memorias de uniones con RISA V19 (bloqueo en `ESTADO.md`): conviene hacerlo en Claude Code en la PC, porque los .txt pesan ~75 MB.
4. Pasar a `supuestos.csv` los registros de supuestos de las demás memorias cuando se reabra cada una.

## Revisión independiente (8 dic)
Un agente que no participó revisó la rama: confirmó las 37 decisiones contra su línea fuente y marcó cadenas de reemplazo mal o no vinculadas, cuatro filas de `ESTADO.md` y detalles de supuestos. Todo corregido en el commit siguiente. Las 8 líneas que suenan a decisión sin rótulo quedaron en `DECISIONES.md` › "Candidatas a decisión".

## Preguntas abiertas para Fede
1. ¿Confirmás las 8 candidatas a decisión?
2. ¿El tema y los reemplazos de D-001 a D-038 están bien? ¿Falta alguna decisión?
3. ¿Las 15 notas .md del proyecto clásico (métodos, planes) se suben al repo o quedan como archivo histórico?

## Primer mensaje sugerido para retomar
> Leé `proyectos/nomade/ESTADO.md` y el último handoff. Quiero seguir con <tema>.

## Skills y herramientas
Usadas: Projects (lectura del proyecto clásico), memoria del proyecto, caveman, ponytail. · Correspondían y no se usaron: context-mode (recién instalado; corre desde la próxima sesión de Code/Cowork). · No disponibles en este entorno: acceso a `D:\LAURUS\NEXA` (la PC no tiene carpetas conectadas a esta sesión).
