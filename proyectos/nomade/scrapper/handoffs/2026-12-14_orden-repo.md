# Handoff — Nómade / scrapper — Orden del repo y reglas de memoria — 2026-12-14

**ID:** H-20261214-orden-repo · **Rama / PR:** `claude/project-thread-5oh4ub` / PR de integración a `main` · **Sesión:** hilo "Ordenar repo y mergear PRs pendientes"

## Objetivo de la sesión
Pedido de Fede (14 dic): dejar `main` al día con todas las ramas de los hilos, resolver choques de numeración y llevar a las reglas (normas, plantilla, skill y `CLAUDE.md`) lo definido para las memorias, incluidas las reglas de las memorias de motores.

## Estado al cerrar
| Tema | Estado | Detalle |
|---|---|---|
| Integración de ramas | hecho | Base: rama de Traslación `wpd2ku` (a0ac674), que ya traía 5yjj5n, 7ox5qx, bx9wuc, hl8v0i, qrexff y vb6dtp. Se sumaron 2m5xlj, 8sf6z2, p3uxis, 6xod6a (handoffs en pausa), 3885zk (antivuelco), mct6xt y qa0yor (nudos) y rblnmh (fatiga Rev. 9 desde cero). |
| Rama `faq8ap` (cinta–puente, 11 dic) | descartada | Superada por `hl8v0i` (confirmado por el hilo de la unión): D-87 ya está en la Rev. 6 y la pintura del alma de la UPN vive como S-U28 cerrado. Sus S-U23..S-U25 no se traen. |
| Rama `3igdsn` (cinta–puente Rev. 3 borrador, 9 dic) | descartada | Superada por la Rev. 3 y siguientes de `hl8v0i`. |
| Fatiga Rev. 9 duplicada | hecho | Dos versiones del 9 dic: la de `vb6dtp` queda en `memorias/fatiga-barras/rev-9/` (la usan `puente-iso5049/rev-2` y `_cargas-v19`); la de `rblnmh` (D-54, "desde cero") pasa a `memorias/fatiga-barras/rev-9-desde-cero/` con su handoff `2026-12-09_fatiga-barras-rev9-desde-cero.md`. El PDF de esa carpeta no se regeneró: muestra los ID viejos. Ambas son con V19 y se rehacen con V19_V2. |
| Plantilla y reglas de memoria | hecho | `plantillas/plantilla_memoria.tex` Rev. 2 en formato C; `calc.py` de ejemplo al día (compila, 0 errores); skill `memoria-calculo`, regla 8 del hook y de la skill `normas-de-trabajo` (plugin 0.3.3); `CLAUDE.md` del scrapper con las reglas de motores. Normas §7.7–7.11 ya estaban (rama 5yjj5n). |

## Renumeración (choques entre ramas)
| Antes | Ahora | Qué es | Dónde se cambió |
|---|---|---|---|
| D-92 (CalcBook) | D-97 | Norma de los nudos del puente (AISC 360-22 rige) | DECISIONES, CLAUDE.md |
| D-93 (CalcBook) | D-98 | Norma base de lo que está en diseño y de la app de memorias | DECISIONES, CLAUDE.md |
| D-92 / D-93 (unión cinta–puente) | sin cambio | Rev. 6 en formato C con AISC; bulonería 10.9 | — |
| D-51 (fatiga, rama rblnmh) | D-55 | Regla de normas ISO + CIRSOC (= D-63) | DECISIONES, D-63, fatiga rev-9-desde-cero, artefacto `fatiga-extremos-heb`, handoff |
| D-51 (marca de artefactos) | sin cambio | Estilo Laurus | — |
| S-034..S-039 (fatiga, rama rblnmh) | S-045..S-050 | Frente de pila, radios de tubos, HEB 120, corrimiento STEP–RISA, topes laterales, categoría CIRSOC | supuestos.csv, ESTADO, fatiga rev-9-desde-cero |

## Reglas nuevas en el registro
- `CLAUDE.md` del scrapper, criterios: combinaciones que pide cada norma (D-TR10); mecanismos de traslación (D-TR11, D-TR12: ΣZ/ν, caso III no es demanda del motor, par nominal, μ de la norma); redler quieto al excavar (dato de Fede, 14 dic; falta su ID de decisión, lo asigna el hilo Traslación); memorias definitivas con Rev. 0 y una línea por revisión (D-TR15, D-TR16).

## Pendientes
1. PR #28 (unión cinta–puente) recibe hoy la Rev. 6 reescrita al estándar: entra a `main` con su propio PR cuando el hilo la cierre.
2. Hilos activos (Traslación, Unión): mergear `main` en su rama antes de seguir.
3. Recomendación para no repetir choques: cada hilo numera con su prefijo (D-TR, S-U, S-T…) o toma el siguiente número libre de `main` recién actualizado.
4. Regenerar el PDF de `fatiga-barras/rev-9-desde-cero/` cuando se retome la fatiga (hoy muestra S-034..S-039 y D-51).

## Skills y herramientas
Usadas: Context Mode (ctx_doctor, ctx_execute), git, gh api, pdflatex. Skills que correspondían: `handoff` (este archivo). No disponibles: conector de GitHub (MCP) por bloqueo de red; se usó `gh api`.
