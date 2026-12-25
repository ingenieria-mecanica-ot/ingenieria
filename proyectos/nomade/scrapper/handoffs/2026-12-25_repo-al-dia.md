# Handoff, 25 dic 2026: repo al día

Rama `claude/project-thread-b14mjm`. Pedido de Fede (25 dic): «Hay que dejar el repo al día, actualiza todo».

## Integrado
| PR | Rama | Qué trae |
|---|---|---|
| 34 | wpd2ku | Traslación con RISA V22 |
| 41 | c4anne | Idea del puente en 3 tramos (conceptual) |
| 42 | p3uxis (incluye g51ogv y extracto-v22) | Carro del redler: estructura, regulación, resultados V14 y V22 |
| 43 | y4dylu | Macro 23 de propiedades del plano, sin probar en SolidWorks |
| 44 | qa0yor | Puente y carro a resistencia y fatiga, planos de nervios |
| 45 | n8l97w | Tubos con costura TE-20 (D-119) |
| 47 | hl8v0i | Cinta–puente: clip comercial (D-UC2) |
| 48 | h60hc2 | Ciclos de fatiga (D-125 a D-128) |
| 55 | yvcnnf (incluye 2avns4, 1oblm6 y bwtssx) | CAD: Toolbox, apoyos de la cinta, cintas 10.07 y 10.08 |
| sin PR | 6nw1l4, hasta 9d80c69 | Control con IDEA StatiCa y ficha del FEA de la chapa G1 |

El PR 49 (estándar de simulación) ya lo había fusionado Fede.

## Registro
- `ESTADO.md` reescrito con solo lo vigente. El anterior, completo, en `2026-12-25_estado-historico.md`.
- **IDs renumeradas:** las D-CR18 y D-CR19 del PR 55 (apoyos de la cinta y orden de las cintas) son ahora **D-CR22 y D-CR23**. Las D-CR18 a D-CR21 quedan para el cálculo del carro.
- D-RG1 a D-RG7: decisiones de Fede que solo estaban en la memoria del proyecto.
- Normas §7.12 (propuestas al final de la memoria) y §9.6 (qué es actualizar un artefacto). Plugin `ingenieria` 0.3.8.
- `DESCARTES.md` por secciones; `supuestos.csv` con las 9 columnas en todas las filas.

## No integrado, a propósito
- `6nw1l4` después de 9d80c69: trabajo en curso del hilo de IDEA; va en su propio PR.
- `om4yk9` (evaluación de Nodal e iCalPad): PR 46 cerrado; en pausa por Fede.
- `4kx1n3` (script de largos de bulones, superado por D-114), `7ox5qx` (traslación del 9 dic, superada), `faq8ap` (superada por hl8v0i).

## Pendiente
1. Borrar ramas viejas: espera el OK de Fede.
2. Macro 23: usa `CuantxProject` y las plantillas de plano piden `QuantxProject`; así la cantidad por proyecto sale vacía. Corregir y probar.
3. Separador decimal: las normas piden coma; Fede pidió punto el 10 dic para las planillas de RISA (D-RG2). Confirmar si el punto vale también para memorias.
4. `HILOS.md`: los primeros mensajes son del 9 al 14 dic; rehacerlos cuando se abra un hilo nuevo.
5. Actualizar el plugin `ingenieria` a 0.3.8 en cada cuenta o PC.
