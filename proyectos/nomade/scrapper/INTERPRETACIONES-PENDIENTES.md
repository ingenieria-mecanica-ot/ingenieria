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
| 16–18 | Retiradas (9 dic) | Dependían de la rueda móvil propia y de D-45, descartadas por D-46 |

La correspondencia I-1/I-2/I-3 del carro–redler con los ítems 12–14 sale del orden del handoff C; confirmar contra la memoria.

## E. Datos a confirmar (no son interpretaciones)

- Soldadura base–testera: garganta de 12 mm en IDEA y 7,1 mm en el plan (29 % → ~49 %).
- Sujeción del riel del carro: abierta; se acepta un bulón menor a M20 (aclarado el 8 dic).

## F. Rueda–riel (9 dic, hilo Traslación)

FEM 2.131/2.132 (1997) §4-2.4 leída el 9 dic. Los códigos son los de las memorias rueda–riel del puente Rev. 4 y del carro Rev. 3.

| N.º | Dónde | Qué hay que decidir | Efecto |
|---|---|---|---|
| 15 | Rueda del carro (I-2) | pL con el menor Rm entre rueda y barra. T.4-2.4.1.3 lo da por el material de la rueda; el riel solo aparece en la nota de ruedas endurecidas. Hoy rige la letra (rueda, 5,6) y la barra va de control | T7: 88 % con la rueda, 98 % con la barra; las dos verifican |
| 16 | Rueda del carro (I-3) | Roce de la pestaña contra la barra con $\mu$ = 0,25 (FEM 2-2.2.5) | Empuje hacia arriba sobre la barra: 1,43 kN (0,3: 1,75; 0,5: 2,99) |
| 17 | Rueda del carro (I-4) | Rueda despegada: $P_{min}$ = 0 en $P_{mean}$ | No cambia el veredicto |
| 18 | Las dos ruedas (I-5) | Casos I y II de FEM iguales a los casos estructurales I y II de RISA (FEM §2-5 tiene casos propios para mecanismos) | Puente: (1) 78 → 90 %, (2) 97 → 98 %; carro sin cambio |
| 19 | Las dos ruedas | $C_1$ sin interpolar (fila de velocidad igual o mayor) y cargas de FEM = combinación RISA / ν | Lado seguro |
- Unión cinta–puente Rev. 6 (AISC rige, D-92, 14 dic): I-R6a a I-R6g aceptadas por Fede (D-100, 14 dic). Abierta: I-R6h, tablas ISO t.10/t.8 de Fe 360 en filetes sobre tubo (hoy TE-20 de IRAM-IAS U 500-2592, Fy 220, D-119; la D-101 se escribió con grado I, Fy 205: el techo de fatiga 205/1,5 = 136,7 MPa pasa a 220/1,5 = 146,7 MPa al reemitir, del lado seguro mientras tanto). I-R6d toca el ítem del pretensado (154 kN ISO o 179 kN de la t.J3.1M de AISC).

**14 dic, 18:10 (D-TR23):** Fede aprobó todas las interpretaciones del hilo Traslación: ítems 10, 11 y 15–19, I-6 de la rueda del carro, I-T1 a I-T6, I-M1 a I-M6 e I-S1 a I-S5. Ya no están pendientes. En las memorias figuran como criterios de cálculo.

**14 dic, 18:40 — Sujeción de la barra del carro (texto de I-S1 a I-S5, aprobadas en D-TR23, y I-S6 nueva):**
- I-S1: bulón ISO 10.9 como parte roscada de AISC Tabla J3.2 (F_nt 0,75F_u, F_nv 0,450F_u, rosca en el plano de corte).
- I-S2: una sujeción toma sola el empuje lateral de una rueda y toda la fuerza longitudinal de su riel en la misma combinación; todo el corte en un plano; todo el filete en una chapa.
- I-S3: altura de contacto barra–chapa y_c como envolvente 0–36 mm; la chapa empujada gira en su base y la retienen los bulones; el filete de la chapa B toma el par T·y_b.
- I-S4: flexión lateral de la barra entre apoyos laterales (paso 500) acotada con viga simple (centro) y empotrada (apoyo).
- I-S5: levantamiento de diseño D-42 (2 × peso de la barra en un paso) con ν del caso I en todas las combinaciones; la pestaña empuja 0,46 kN con CP 35 (rueda–riel Rev. 5), menos que 2 × peso.
- **I-S6 (aprobada, D-TR25):** fatiga del filete chapa–ala, que transmite carga y es de un solo lado: caso K4 de la tabla 18 (452, el más cercano: doble filete con flexión y corte; no hay caso para filete simple), clase C, κ = 0.
- **I-S7 (aprobada, D-TR25):** μ 0,3 de la tabla 12 (Fe 360/430/510, superficies simplemente preparadas) aplicado a la cara laminada de la barra SAE 1045 y a la chapa F-24.
