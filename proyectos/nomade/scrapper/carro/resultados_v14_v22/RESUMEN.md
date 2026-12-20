# Resultados de RISA: carro V14 y puente V22 (20 dic 2026)

> **20 dic, D-CR7 (Fede):** la punta del redler apoyada queda en 0. La advertencia 1, el punto 4 de la conclusión y el despegue delantero de la sección D quedan resueltos: los V14/V22 valen como están.

Datos tal como los reporta RISA-3D V23, sin modelos propios. kN, kN·m, mm. N > 0 es compresión.
Los esfuerzos ya traen el ν de las combinaciones (I 1,5 · II 1,33 · III 1,2); VU, S y MONT van con ν = 1.
UC es el uso del code check AISC de RISA: es control, no la verificación por ISO 5049-1 / CIRSOC. A VERIFICAR.

## Conclusión

1. En el puente V22 ninguna barra pasa de UC 1. El máximo es 0,794 (Tensores) y 0,789 (Pistón), en el HEB120 del riel
   (M428). En V19 era 1,140 (M57, larguero de la cinta) y 0,820 en el HEB120.
2. El pistón carga menos al puente, pero la diferencia es de 1 % o menos. El puente no decide entre las dos opciones.
3. La diferencia está en el carro: la viga transversal 80x80x6,35 (Y 3000; M489 y M490) llega a 0,905 con tensores y a
   0,576 con pistón.
4. **Los V22 no cubren la punta del redler apoyada** (ver la advertencia 1). Falta definirlo antes de cerrar.

## Advertencias

1. **BLC 25 «Punta redler apoyada» vale 0 en V22.** En V19 eran 45 kN hacia arriba (22,5 en cada lado de la punta).
   Las combinaciones III-2a, III-2b, VU-III2a y VU-III2b la incluyen, así que en V22 salen sin ese efecto. En V19 daban
   −38,4 kN (III-2b) y −44,8 kN (VU-III2b) de despegue en las ruedas delanteras del carro y −9,2 kN en una rueda del
   puente. Que esos despegues falten en V22 no es una mejora del diseño. `ESTADO.md` (18 dic) anota «punta apoyada 0», sin el
   motivo. No se encontró una decisión en los registros revisados (`DECISIONES.md`, `DESCARTES.md`, `ESTADO.md` y
   `supuestos.csv` de esta rama).
2. **La baja del UC del HEB120 no es por menos carga.** En M428 (I-1f) N sube de 241,1 a 254,1 kN (+5 %) y Mz de 11,68 a
   12,46 kN·m (+7 %). El UC baja porque V22 usa F-24 (Fy 235 MPa) y V19 el material de 220 MPa. Con las resistencias de
   V19, la misma fórmula H1-1a da 0,84.
3. La baja de los largueros de la cinta (M57, de 1,140 a 0,103) es por las longitudes sin arriostrar cargadas, no por el carro.
4. Las combinaciones auxiliares «AUX-» no están resueltas (Solve = No): 7 de 132 en el puente y 3 de 77 en el carro. Todas
   las demás lo están: 125 y 74.
5. La punta del redler no está en el mismo lugar en V19 (Y 446,6; Z 3510,1) y en V22 (Y 82,7; Z 3322,7).
6. El registro de avisos de RISA (Warning Log) no se revisó.
7. M489 y M490 son otras barras en V19 (diagonales del carro anterior): no se comparan con las de V22.
8. RISA corre con rigidez reducida («Adjust Stiffness» iterativo, S-U08). No se cuantificó el efecto.

## A) Puente, 7 posiciones

| | V19_Roz | V22 Tensores | V22 Pistón |
|---|---|---|---|
| UC máx del puente | 1,140 (M57) | 0,794 (M428) | 0,789 (M428) |
| HEB120 del riel | 0,820 (M431) | 0,794 (M428) | 0,789 (M428) |
| Larguero de la cinta | 1,140 (M57) | 0,534 (M50) | 0,535 (M50) |
| Ángulo de la cinta | 0,714 (M112) | 0,714 (M112) | 0,714 (M112) |
| Larguero 120x120 | 0,623 (M640) | 0,632 (M640) | 0,630 (M640) |
| Transversal 80x80 del puente | 0,532 (M42) | 0,530 (M42) | 0,531 (M42) |
| Barras del puente con UC > 1 | 1 | 0 | 0 |
| Flecha máx del puente en servicio | 17,7 | 18,5 | 18,4 |
| Flecha máx del puente con ν | 26,5 | 27,7 | 27,6 |
| Ry máx por rueda del puente (I-3b, IZQUIERDA) | 144,6 | 152,0 | 150,8 |
| Ry mín por rueda del puente (VU-III2b, advertencia 1) | −9,2 | 23,3 | 23,3 |

Ninguna barra del puente sube más de 0,03 de UC respecto de V19.

Descenso de la punta del redler en servicio, con la flecha del puente incluida:

| Posición | V22 Tensores | V22 Pistón |
|---|---|---|
| IZQUIERDA | 16,1 | 17,4 |
| IZQUIERDA-CENTRO | 25,4 | 26,6 |
| RUEDA DER - CENTRO IZQUIERDO | 31,7 | 32,9 |
| CENTRADO | 32,5 | 33,7 |
| RUEDA IZQ - CENTRO DERECHO | 31,7 | 32,9 |
| DERECHA-CENTRO | 29,6 | 30,8 |
| DERECHA | 21,7 | 22,9 |

En el recorrido la punta varía 16,4 (Tensores) y 16,3 (Pistón). Con ν, el descenso máximo es 73,8 y 76,1 (CENTRADO).

Regulación dentro del puente: ninguna pieza entra en compresión. Tracción máx 30,8 por tensor y 60,7 por pistón (III-5a).

## B) Barras más cargadas

Peor posición de cada barra. Las 10 de cada corrida están en `barras_1_diez_mas_cargadas.csv`.

| Barra | Qué es | Tensores | Pistón | Combinación |
|---|---|---|---|---|
| M490 | Viga transversal 80x80x6,35 del carro, lado +X, Y 3000, entre Z +750 y −750 | 0,905 IZQUIERDA | 0,562 CENTRADO | III-5a |
| M489 | La misma viga, lado −X | 0,873 DERECHA | 0,576 CENTRADO | III-5a |
| M428 | HEB120, X −4163 a −2113, Z +750 | 0,794 | 0,789 | I-1f |
| M431 | HEB120, X 4163 a 2113, Z +750 | 0,791 | 0,787 | I-1f |
| M429 | HEB120, X −2113 a −63, Z +750 | 0,767 CENTRADO | 0,761 CENTRADO | I-1f |
| M112 | Ángulo 1½ x 3/16 de la cinta, extremo X −12 029 a −12 572 | 0,714 IZQUIERDA | 0,714 IZQUIERDA | I-1d |

- M490 con tensores (IZQUIERDA): la sección que gobierna es el extremo Z −750, con N 29,4 y Mz 8,02 contra 10,26 de
  resistencia. Es flexión (H1-1b). Fuera del caso de choque, M489/M490 llegan a 0,787 (I-3b) con tensores y 0,342 con pistón.
- M428 y M431: la sección que gobierna está bajo una rueda del carro, a 1602 del nudo I.
- Longitudes de pandeo cargadas: M489 y M490, 1100 en los dos ejes; HEB120 de 2050, 2050 en el eje débil y 1025 en el
  fuerte. K vacío en todas, que RISA toma como 1,0 (ayuda del programa, «Unbraced Lengths»).

## C) Carro solo, V14

| | Tensores | Pistón |
|---|---|---|
| UC máx | 0,869 M16 y 0,846 M14 (80X80X6.35, III-5a) | 0,652 M207 y M223 (50X50X3.2, III-5a) |
| Viga transversal 80x80 (M16) | 0,869 | 0,576 |
| Pieza de regulación, tracción máx (III-5a) | 30,6 M104/M105 · 23,5 M131/M132 | 58,6 M131/M132 |
| Pieza de regulación, menor tracción | 6,3 | 21,4 |
| Combinaciones con la regulación en compresión | ninguna de 74 | ninguna de 74 |
| Descenso de la punta en servicio (S1) | 11,5 | 12,8 |
| Descenso de la punta en montaje (MONT-1 / MONT-2) | 4,3 / 4,9 | 5,6 / 6,2 |
| Descenso máx con ν (III-5a) | 47,0 | 49,4 |
| Rueda, Ry máx (I-1e) | 68,3 | 68,3 |
| Ruedas que despegan (Z −750, solo VU-III5a) | hasta −2,0 | hasta −2,4 |

En el carro solo M16 tiene longitud de pandeo 1500; la misma viga dentro del puente (M490) tiene 1100.

## D) Ruedas del carro sobre el HEB120

Fuerza por rueda, leída en el rígido que une la rueda con el riel. Máximo vertical con ν, despegue máximo y horizontal
resultante máxima en una sola combinación:

| Posición | Tensores: vertical · despegue · horizontal | Pistón: vertical · despegue · horizontal |
|---|---|---|
| IZQUIERDA | 70,3 · −3,9 · 14,7 | 70,2 · −4,2 · 14,7 |
| IZQUIERDA-CENTRO | 68,6 · −2,3 · 13,9 | 68,5 · −2,7 · 13,9 |
| RUEDA DER - CENTRO IZQUIERDO | 69,0 · −2,8 · 14,0 | 69,0 · −3,1 · 14,0 |
| CENTRADO | 68,2 · −2,0 · 14,0 | 68,2 · −2,4 · 14,0 |
| RUEDA IZQ - CENTRO DERECHO | 69,4 · −3,2 · 14,4 | 69,4 · −3,6 · 14,4 |
| DERECHA-CENTRO | 69,1 · −2,9 · 14,3 | 69,0 · −3,3 · 14,3 |
| DERECHA | 69,4 · −3,2 · 14,2 | 69,4 · −3,5 · 14,2 |

- El vertical máximo es siempre I-1e, en una rueda delantera (Z +750): 70,3 con ν = 46,9 sin ν.
- El despegue es VU-III5a (choque contra la pila), en una rueda trasera (Z −750). Con ν llega a −0,9 (Tensores) y −1,3
  (Pistón), en III-5a. Vale la advertencia 1: falta el despegue delantero con la punta apoyada.
- El horizontal es III-4a o III-4b (bloqueo de rueda), casi todo a lo largo del riel, en la rueda X −1250, Z +750.

Uso del HEB120, máximo de las 28 barras en cada posición:

| Posición | V19 | Tensores | Pistón |
|---|---|---|---|
| IZQUIERDA | 0,467 | 0,440 | 0,437 |
| IZQUIERDA-CENTRO | 0,603 | 0,589 | 0,586 |
| RUEDA DER - CENTRO IZQUIERDO | 0,811 | 0,794 | 0,789 |
| CENTRADO | 0,796 | 0,767 | 0,761 |
| RUEDA IZQ - CENTRO DERECHO | 0,820 | 0,791 | 0,787 |
| DERECHA-CENTRO | 0,733 | 0,714 | 0,710 |
| DERECHA | 0,669 | 0,648 | 0,645 |

El uso por cada una de las 125 combinaciones está en `riel_1_HEB120_uso_por_combinacion.csv`.

## Controles

- V19: SHA256 de los 7 .txt igual al del repo. Las columnas V19 de las tablas 1 a 5 del puente son idénticas a las de
  `resultados_v12_v20` (2999 comparaciones, 0 distintas).
- En los 23 reportes, filas = barras (o nudos) × combinaciones resueltas. Ningún esfuerzo ni desplazamiento «NC».
- El uso por combinación del HEB120 da el de la envolvente en las 28 barras de las 21 corridas.
- Reacciones extremas del puente V22 leídas otra vez sin `lector.py`: 56 de 56 iguales.
- Las ruedas no toman momento. En el carro solo, la fuerza del rígido coincide con la reacción: vertical igual,
  horizontal con diferencia de hasta 0,32.
- UC recalculado con N, My y Mz (H1-1): coincide en las 5 barras de la parte B que usan esa
  ecuación (M112 usa H2-1 y no se recalculó). En `riel_2` hay barras HEB120 donde RISA da
  más que esa cuenta, sobre todo los tramos de 63 de la unión central (0,036 en M643). Parece ser la flexión de alas por
  torsión, que RISA suma aparte; no se confirmó. Vale el UC de RISA.

## Archivos

Los CSV usan punto decimal y separador «;».

- `puente_1` a `puente_6` y `carro_1` a `carro_5` (_Tensores / _Piston): las mismas tablas que en `resultados_v12_v20`.
- `barras_1_diez_mas_cargadas`: 10 por corrida, con nudos, coordenadas, esfuerzos, resistencias, Lb y K.
- `barras_2_pedidas`: M489, M490, M428, M429, M431 y M112 en cada posición.
- `riel_1` uso del HEB120 por combinación · `riel_2` por barra · `riel_3` extremos por rueda · `riel_4` todas las
  combinaciones por rueda (signos de la reacción sobre el carro; sobre el riel van al revés).
- Lb y K solo existen en V22 y V14: el reporte de V19 no los trae. `M_en` = «estacion» marca momentos tomados en la
  estación más cercana y no en la sección exacta.
- Para repetir: `leer_a_pkl.py`, después `tablas_puente.py`, `tablas_carro.py` y `tablas_detalle.py`.

Fuente: `10.04-Carro Redler\RISA\Redler_V14 - *.txt`, `10.03-Scrapper\RISA\V22_*\*.txt` (plantilla VerifUniones_completa,
20 dic) y `datos-risa/V19_Roz` del repo.
