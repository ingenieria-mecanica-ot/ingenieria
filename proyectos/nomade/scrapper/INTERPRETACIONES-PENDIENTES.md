# Scrapper — interpretaciones y desvíos pendientes de aprobación

**Fecha:** 8 dic 2026 · **Responsable:** Federico Allegri · **Fuente:** `ESTADO.md` y `handoffs/2026-12-08_base/` (A, B, C, D).

Cada ítem espera una decisión del responsable (normas §4.1). Al decidir, pasa a `DECISIONES.md` o a `DESCARTES.md`. El código entre paréntesis es el que usan las memorias. Ninguna cláusula fue releída para armar esta lista: antes de decidir cada ítem se abre el texto de la norma.

## A. Cambian un veredicto (primero)

| N.º | Dónde | Qué hay que decidir | Efecto |
|---|---|---|---|
| 1 | Nudos donde dos cartelas abrazan la columna, sobre la cara del cordón (I-4) | Si las dos cartelas y la columna se toman como una sola placa apoyada en el cordón | Como placas aisladas: 138 %. Como placa única: fuerza neta ≈ 1 kN, pero queda un par de 20,2 kN·m que CIDECT 3 no cubre → elementos finitos con cargas V19 o refuerzo |
| 2 | Cruces en X: cruces de piso de tubo 50×50 y cruce de las diagonales (I-7) | Lectura de la nota 1 de la tabla 3 de CIDECT 3 (corte de la pared lateral con ángulo menor a 90°) | Literal: 106 % y 110 %. Con la otra lectura el chequeo no aplica |
| 3 | Unión central, larguero inferior: separación entre bulones (P-1) | Aceptar 55–56 mm, menos que los 3 diámetros de CIRSOC 301. Las chapas ya están cortadas | Desvío de norma a registrar o rehacer chapas |
| 4 | Todas las uniones abulonadas pretensadas (C-1) | Método de apriete y precarga: 155 kN (ISO 5049-1) o 178 kN (CIRSOC 301) | Cambia deslizamiento y fatiga del bulón |
| 5 | Fatiga de todo el puente | Clase de ciclos B o C. El 25 nov se verificó todo en C; el 4 dic se aprobó B para la unión cinta–puente | Hay que dejar una sola regla escrita |

## B. Nudos soldados de tubos (CIDECT 3)

| N.º | Dónde | Qué hay que decidir |
|---|---|---|
| 6 | Tubos ranurados sobre cartela (C-1b) | Largo mínimo del cordón: L ≥ ancho efectivo |
| 7 | Nudos con cordón comprimido (I-3) | Tope del factor f(n) de la tabla 12 |
| 8 | Nudos con momento y ángulo distinto de 90° (I-5) | Uso de la tabla 10 fuera de 90° |
| 9 | Pared lateral del cordón (I-6) | Criterio de pandeo de la pared lateral |
| 10 | Cruce de las diagonales (M-1) | En el CAD están soldadas entre sí; en RISA no hay nudo. Definir cuál vale y corregir el otro |
| 11 | Tubo 50×50 (S-14) | El STEP mide 4,8 mm de espesor; el cálculo usa 4,75 mm |
| 12 | (S-7) | **Sin detalle en el registro.** Hay que leerlo en el chat «IDEA Statica y RISA 3D» |

## C. Uniones abulonadas y fatiga

| N.º | Dónde | Qué hay que decidir |
|---|---|---|
| 13 | Chapas cortadas con láser (I-2) | Tratar el borde láser como corte térmico |
| 14 | Fatiga de soldaduras | Tensión tomada en el pie del cordón |
| 15 | Fatiga de cartelas | Ancho de reparto de la carga en la cartela (Whitmore) |

## D. Riel del carro y carro–redler

| N.º | Dónde | Qué hay que decidir |
|---|---|---|
| 16 | Topes laterales del riel del carro | Detalle de fatiga sin cordón del lado de la barra (ítem 344) |
| 17 | Topes laterales del riel del carro | Empuje aplicado a media altura del tope |
| 18 | Unión carro–redler (I-1) | Factor de agujero ovalado de CIRSOC 301 J.3.8 aplicado sobre la ISO 5049-1 |
| 19 | Unión carro–redler (I-2) | Tensiones admisibles del acero F-24 escaladas |
| 20 | Unión carro–redler (I-3) | Reparto de la fuerza normal entre bulones |

La correspondencia I-1/I-2/I-3 del carro–redler con los ítems 18–20 sale del orden del handoff C; confirmar contra la memoria.

## E. Datos a confirmar (no son interpretaciones)

- Soldadura base–testera: garganta de 12 mm en IDEA y 7,1 mm en el plan (29 % → ~49 %).
- Sujeción del riel del carro: abierta; se acepta un bulón menor a M20 (aclarado el 8 dic).
