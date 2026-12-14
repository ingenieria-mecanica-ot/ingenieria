# Handoff — Nómade / Scrapper — Marca en artefactos — 2026-12-09

**ID:** H-20261209-marca-artefactos · **Rama / PR:** claude/project-thread-bx9wuc / (ver PR) · **Sesión:** hilo «Marca en artefactos» (nube)

## Objetivo de la sesión
Sección 9 de `HILOS.md`: pasar los artefactos de Nómade a la plantilla de estilo única, solo estilo, en el mismo link, con la fuente en el repo.

## Estado al cerrar
| Tema | Estado | Detalle |
|---|---|---|
| 10 artefactos accesibles | hecho | Marca Laurus, tema claro/oscuro, fórmulas en LaTeX, leyenda A VERIFICAR (D-30). Publicados en su link (`artefactos/INDICE.md`) |
| Unión superior (23 nov) y Testera del carro (24 nov) | cerrado | Borrados por obsoletos (responsable, 9 dic) |
| Plantilla de estilo | hecho | Acento oscuro #80C342, selector de tema, regla de LaTeX (D-51) |

## Decisiones del responsable
| ID | Decisión | Motivo | Reemplaza |
|---|---|---|---|
| D-51 | Acento verde claro de marca en tema oscuro, selector claro/oscuro en cada artefacto, toda fórmula en LaTeX | Pedido de Fede en el hilo (9 dic) | acento amarillo #f0c33c del tema oscuro |

## Supuestos
| ID | Dato | Valor | Estado |
|---|---|---|---|
| — | no aplica | — | — |

## Entregables y archivos tocados
| Qué | Ruta o link | Versión |
|---|---|---|
| Artefactos (10) | `artefactos/INDICE.md` | versiones del 9 dic en el índice |
| Plantilla | `plantillas/plantilla-estilo-artefactos.md` | 9 dic |
| Herramienta | `artefactos/_marca/` | — |

## Datos de entrada usados
| Dato | Archivo | Fecha |
|---|---|---|
| HTML de cada artefacto | versión publicada leída el 9 dic (ids en el PR) | 9 dic |
| Logo | `plantillas/marca/laurus-logo-sin-bajada.svg` | 8 dic |

## Pendientes y próximos pasos
1. «Unión superior» y «Testera del carro»: borrados por obsoletos (responsable, 9 dic). Cerrado.
2. Criterios tomados sin regla escrita, confirmados por el responsable el 9 dic: (a) los dibujos que decían «en amarillo» siguen en amarillo (`--hl`); (b) los rótulos cortos de los visores 3D y de los SVG quedan en texto (MathJax no entra ahí); (c) en Testera, Mecanismos y Brida BLT los botones activos quedan con su estilo propio.
3. Redacción en tipografía LaTeX: aprobada, en pausa hasta que el responsable la pida (cambia la plantilla de estilo).
4. Cuando cambie un artefacto, editar su fuente en `artefactos/<carpeta>/` y republicar en el mismo link.

## Preguntas abiertas para el responsable
Ninguna.

## Primer mensaje sugerido para retomar
> Subproyecto Scrapper. Hacé git pull de main, leé artefactos/INDICE.md y el handoff 2026-12-09_marca-artefactos. Pasá la redacción de los artefactos a tipografía LaTeX (aprobado el 9 dic): primero la plantilla de estilo, después los 10 artefactos con artefactos/_marca/aplicar.py, en el mismo link.

## Skills y herramientas
Usadas: artefacto-ingenieria, handoff, Context Mode (ctx_doctor, ctx_execute, ctx_search), Chromium/Playwright para el control. · Correspondían y no se usaron: revisor-independiente (cambio de estilo sin contenido técnico nuevo). · No disponibles: conector de GitHub (falló la conexión; se usó git/gh).
