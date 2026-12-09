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
| 15 | Apoyos de la cinta (fatiga de barras Rev. 9, I-3) | Si el rozamiento de los 20 deslizantes (μ = 0,30) entra en la fatiga y se acumula en el apoyo fijo: con rozamiento el poste fijo no verifica |
| 16 | Riel HEB, rueda del carro como carga móvil (fatiga de barras Rev. 9, I-6) | Superponer el efecto local de la rueda (línea de influencia) sobre las 14 corridas, como excepción a D-32, para armar la envolvente. Sin eso el riel no queda demostrado: en los extremos de R-ALA (K4) la estimación da U = 1,2–1,4 |

La correspondencia I-1/I-2/I-3 del carro–redler con los ítems 12–14 sale del orden del handoff C; confirmar contra la memoria.

## E. Datos a confirmar (no son interpretaciones)

- Soldadura base–testera: garganta de 12 mm en IDEA y 7,1 mm en el plan (29 % → ~49 %).
- Sujeción del riel del carro: abierta; se acepta un bulón menor a M20 (aclarado el 8 dic).
