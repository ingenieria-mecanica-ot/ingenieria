# Scrapper — interpretaciones y desvíos pendientes de aprobación

**Fecha:** 8 dic 2026 · **Responsable:** Federico Allegri · **Fuente:** `ESTADO.md` y `handoffs/2026-12-08_base/` (A, B, C, D).

Cada ítem espera una decisión del responsable (normas §4.1). Al decidir, pasa a `DECISIONES.md` o a `DESCARTES.md`. El código entre paréntesis es el que usan las memorias. Ninguna cláusula fue releída para armar esta lista: antes de decidir cada ítem se abre el texto de la norma.

**8 dic (tarde):** CIDECT sale como criterio (D-29). Las seis interpretaciones de CIDECT 3 (I-3, I-4, I-5, I-6, I-7, C-1b) pasaron a `DESCARTES.md`. La pared de los tubos se verifica por CIRSOC 301 / AISC 360-22.

## A. Cambian un veredicto (primero)

| N.º | Dónde | Qué hay que decidir | Efecto |
|---|---|---|---|
| 1 | Unión central, larguero inferior: separación entre bulones (P-1) | Aceptar 55–56 mm, menos que los 3 diámetros de CIRSOC 301. Las chapas ya están cortadas | Desvío de norma a registrar o rehacer chapas |
| 2 | Todas las uniones abulonadas pretensadas (C-1) | Método de apriete y precarga: 155 kN (ISO 5049-1) o 178 kN (CIRSOC 301) | Cambia deslizamiento y fatiga del bulón |
| 3 | Fatiga de todo el puente | Clase de ciclos B o C. El 25 nov se verificó todo en C; el 4 dic se aprobó B para la unión cinta–puente | Hay que dejar una sola regla escrita. La fatiga de barras Rev. 9 recomienda C en todo (§7.2 leído) |

## B. Modelo y datos de los nudos soldados

| N.º | Dónde | Qué hay que decidir |
|---|---|---|
| 4 | Cruce de las diagonales (M-1) | En el CAD están soldadas entre sí; en RISA no hay nudo. Definir cuál vale y corregir el otro |
| 5 | Tubo 50×50 (S-14) | El STEP mide 4,8 mm de espesor; el cálculo usa 4,75 mm |
| 6 | (S-7) | Sin detalle en el registro. Según el chat principal se resuelve sola al recalcular con V19 |

## C. Uniones abulonadas y fatiga

| N.º | Dónde | Qué hay que decidir |
|---|---|---|
| 7 | Chapas cortadas con láser (I-2) | Tratar el borde láser como corte térmico |
| 8 | Fatiga de soldaduras | Tensión tomada en el pie del cordón |
| 9 | Fatiga de cartelas | Ancho de reparto de la carga en la cartela (Whitmore) |

## D. Riel del carro y carro–redler

| N.º | Dónde | Qué hay que decidir |
|---|---|---|
| 10 | Topes laterales del riel del carro | Detalle de fatiga sin cordón del lado de la barra (ítem 344). La fatiga de barras Rev. 9 usa 344 (K3) en la envolvente: 0,95 |
| 11 | Topes laterales del riel del carro | Empuje aplicado a media altura del tope |
| 12 | Unión carro–redler (I-1) | Factor de agujero ovalado de CIRSOC 301 J.3.8 aplicado sobre la ISO 5049-1 |
| 13 | Unión carro–redler (I-2) | Tensiones admisibles del acero F-24 escaladas |
| 14 | Unión carro–redler (I-3) | Reparto de la fuerza normal entre bulones |
| 15 | Apoyos de la cinta (fatiga de barras Rev. 9, I-3) | **Resuelta (Fede, 9 dic):** rige la letra de la ISO. μ = 0,25 (§3.2.5 a), solo en el caso II de la estática; en la fatiga, solo control rotulado. Falta decidir la posición de los apoyos fijos (hilo de la unión cinta–puente) |
| 16 | Topes engrapados sin soldar (D-45) | El ala bajo la grapa se trata como metal base W0 (tabla 18, W01); el contacto de la grapa puede generar entalla y desgaste por rozamiento |
| 17 | Extremos de R-ALA ya fabricados (D-45) | Pasar de 441 (K4) a 341 (K3) chaflanando y amolando el fin de cordón en piezas ya cortadas; falta la geometría del chaflán del croquis de 341 (PDF pág. 29) |
| 18 | Resistencia del riel con la rueda móvil (Rev. 2) | La superposición de D-44 (aprobada para fatiga) se usa también en la resistencia |

La correspondencia I-1/I-2/I-3 del carro–redler con los ítems 12–14 sale del orden del handoff C; confirmar contra la memoria.

## E. Datos a confirmar (no son interpretaciones)

- Soldadura base–testera: garganta de 12 mm en IDEA y 7,1 mm en el plan (29 % → ~49 %).
- Sujeción del riel del carro: abierta; se acepta un bulón menor a M20 (aclarado el 8 dic).
