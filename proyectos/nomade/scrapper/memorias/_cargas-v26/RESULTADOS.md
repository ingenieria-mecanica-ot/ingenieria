# Corridas RISA V26 (puente) y V16 (carro), 28 dic 2026

V26 = V25 (ruedas de la testera a 2594 mm, cruz central 50×50×4.75) + testera del carro a su altura real (D-CR10) + tubos con costura con 0.93 del espesor (AISC 360-22 B4.2; D-154). V16 = V15 del carro + tubos con 0.93.

- 32 modelos corridos en RISA-3D 23: 14 del puente y 2 del carro, cada uno con y sin momentos en las puntas de diagonal (series SM, solo control).
- Generador: `v26_final.py`. Modelos y reportes (`.txt.xz`): Drive `10.03-Scrapper\RISA\V_Actual` (puente, V26, con `resumen-usos-V26.json`) y `10.04-Carro Redler\RISA\V_Actual` (carro solo, V16). La prueba sin momentos está en `10.03-Scrapper\RISA\_Archivo\V26_prueba_sin_momentos`.
- Controles hechos: 32 reportes completos, sin avisos de inestabilidad, vertical máxima igual en las 7 posiciones (373.1 kN Tensores, 371.8 kN Piston), mismas barras que V24.

Valores: uso máximo del chequeo de RISA (AISC, con φ) de las 7 posiciones, y la barra que lo da.

## Puente con carro de tensores

| Grupo de barras | V24, tubo sin 0.93 | **V26, vigente** | V26 SM, sin momentos en diagonales |
|---|---|---|---|
| 1_Columas C80 | 0.172 (M24) | 0.178 (M24) | 0.2 (M24) |
| 1_Columna C50 | 0.246 (M6) | 0.27 (M3) | 0.285 (M3) |
| 1_Cruces C50 | 0.385 (M317) | 0.403 (M317) | 0.421 (M319) |
| 1_Cruces Verticales C80 | 0.115 (M210) | 0.113 (M208) | 0.105 (M210) |
| 1_Larguero C120 | 0.631 (M640) | 0.689 (M640) | 0.692 (M640) |
| 1_Larguero HEB120 | 0.792 (M428) | 0.801 (M428) | 0.814 (M428) |
| 1_Montante C50 | 0.399 (M450) | 0.443 (M450) | 0.449 (M450) |
| 1_Pratt C80 | 0.343 (M463) | 0.381 (M463) | 0.357 (M463) |
| 1_Refuerzo Puente C80 | 0.413 (M272) | 0.381 (M272) | 0.312 (M272) |
| 1_Saliente C50 | 0.094 (M477) | 0.093 (M477) | 0.106 (M477) |
| 1_Testera | 0.223 (M200) | 0.16 (M200) | 0.161 (M200) |
| 1_Transversal Puente C80 | 0.531 (M42) | 0.59 (M42) | 0.541 (M42) |
| 1_Union Cinta Puente | 0.413 (M306) | 0.473 (M306) | 0.508 (M306) |
| 2_Columna 50X50 Redler | 0.563 (M605) | 0.628 (M605) | 0.68 (M605) |
| 2_Columna 80x80 Redler | 0.347 (M487) | 0.398 (M487) | 0.648 (M492) |
| 2_Refuerzo 50x50 Redler | 0.668 (M560) | 0.739 (M560) | 0.822 (M547) |
| 2_Refuerzo 80x80 Redler | 0.905 (M490) | 1.03 (M490) | 1.017 (M490) |
| 2_Viga Ruedas Redler | 0.245 (M484) | 0.258 (M484) | 0.282 (M484) |
| 3_Angulo Cinta | 0.714 (M112) | 0.714 (M112) | 0.714 (M112) |
| 3_Angulo Columna Cinta | 0.58 (M113) | 0.58 (M113) | 0.58 (M113) |
| 3_Angulo Transversal Cinta | 0.102 (M132) | 0.108 (M132) | 0.123 (M132) |
| 3_Cabezal Motor Cinta | 0.288 (M87) | 0.288 (M87) | 0.288 (M87) |
| 3_Cabezal Tensor Cinta | 0.022 (M118) | 0.022 (M118) | 0.023 (M118) |
| 3_Larguero Cinta | 0.532 (M50) | 0.533 (M50) | 0.544 (M50) |
| 3_Transversal Central Cinta | 0.085 (M49) | 0.085 (M49) | 0.085 (M49) |
| 3_Transversal Cinta | 0.382 (M101) | 0.382 (M101) | 0.382 (M101) |
| Tensor 3/4 G-6313 | 0.726 (M550) | 0.707 (M550) | 0.706 (M550) |

## Puente con carro de pistones

| Grupo de barras | V24, tubo sin 0.93 | **V26, vigente** | V26 SM, sin momentos en diagonales |
|---|---|---|---|
| 1_Columas C80 | 0.17 (M24) | 0.175 (M24) | 0.199 (M24) |
| 1_Columna C50 | 0.246 (M6) | 0.271 (M3) | 0.286 (M3) |
| 1_Cruces C50 | 0.384 (M317) | 0.402 (M317) | 0.42 (M319) |
| 1_Cruces Verticales C80 | 0.114 (M210) | 0.113 (M208) | 0.105 (M210) |
| 1_Larguero C120 | 0.628 (M640) | 0.686 (M640) | 0.689 (M640) |
| 1_Larguero HEB120 | 0.788 (M428) | 0.797 (M428) | 0.812 (M428) |
| 1_Montante C50 | 0.399 (M450) | 0.443 (M450) | 0.449 (M450) |
| 1_Pratt C80 | 0.342 (M463) | 0.38 (M463) | 0.357 (M463) |
| 1_Refuerzo Puente C80 | 0.413 (M272) | 0.381 (M272) | 0.312 (M272) |
| 1_Saliente C50 | 0.093 (M477) | 0.092 (M477) | 0.106 (M477) |
| 1_Testera | 0.223 (M200) | 0.16 (M200) | 0.16 (M200) |
| 1_Transversal Puente C80 | 0.532 (M42) | 0.591 (M42) | 0.542 (M42) |
| 1_Union Cinta Puente | 0.413 (M306) | 0.474 (M306) | 0.509 (M306) |
| 2_Columna 50X50 Redler | 0.41 (M539) | 0.457 (M539) | 1.502 (M539) |
| 2_Columna 80x80 Redler | 0.309 (M491) | 0.368 (M491) | 0.654 (M492) |
| 2_Refuerzo 50x50 Redler | 0.674 (M651) | 0.754 (M651) | 0.622 (M538) |
| 2_Refuerzo 80x80 Redler | 0.576 (M489) | 0.693 (M489) | 0.736 (M490) |
| 2_Viga Ruedas Redler | 0.242 (M484) | 0.256 (M484) | 0.281 (M484) |
| 3_Angulo Cinta | 0.714 (M112) | 0.714 (M112) | 0.714 (M112) |
| 3_Angulo Columna Cinta | 0.58 (M113) | 0.58 (M113) | 0.58 (M113) |
| 3_Angulo Transversal Cinta | 0.102 (M132) | 0.108 (M132) | 0.124 (M132) |
| 3_Cabezal Motor Cinta | 0.288 (M87) | 0.288 (M87) | 0.288 (M87) |
| 3_Cabezal Tensor Cinta | 0.022 (M118) | 0.023 (M118) | 0.023 (M118) |
| 3_Larguero Cinta | 0.532 (M50) | 0.533 (M50) | 0.544 (M50) |
| 3_Transversal Central Cinta | 0.085 (M49) | 0.085 (M49) | 0.085 (M49) |
| 3_Transversal Cinta | 0.382 (M101) | 0.382 (M101) | 0.382 (M101) |
| Piston vastago 38.1 | 0.271 (M555) | 0.271 (M555) | 0.271 (M555) |

## Carro solo (V16)

| Grupo | Tensores V16 | Tensores SM | Pistones V16 | Pistones SM |
|---|---|---|---|---|
| Refuerzo 80×80 | 0.991 | 0.979 | 0.664 | 0.696 |
| Refuerzo 50×50 | 0.691 | 0.822 | 0.729 | 0.598 |
| Columna 50×50 | 0.628 | 0.681 | 0.430 | **1.451** |
| Columna 80×80 | 0.381 | 0.624 | 0.362 | 0.631 |

## Lectura

1. **Puente:** verifica; el mayor uso es 0.80 (riel HEB 120, M428). Sin momentos en las diagonales sube a 0.81, y la fuerza axial máxima de cada diagonal cambia entre −3 y +5 % (barras con más de 15 kN).
2. **Carro de pistones:** verifica, 0.75 dentro del puente. Sin momentos en las diagonales no verifica: la columna 50×50 llega a 1.50. Sus uniones tienen que transmitir momento. Por qué, en el carro solo (M79, columna de 700 mm, combinación III-5a, la de mayor uso): el axil casi no cambia (15.0 a 14.5 kN) y lo que crece es el corte (0.76 a 2.85 kN), la flexión (0.47 a 1.54 kN·m, resultante) y la torsión (0.09 a 0.48 kN·m), que las cinco diagonales 50×50 del nudo N61 dejan de tomar. Uso 0.43 = axil 0.08 + flexión 0.36; uso 1.45 = axil 0.15 + flexión 1.16 + corte y torsión 0.14 (RISA pasa de H1-1b a H3-6).
   **Consecuencia abierta:** las memorias de nudos del carro (Rev. 0 y 1) anulan los momentos de punta de las diagonales por D-107, que se decidió para el puente. En el carro ese criterio no queda respaldado por esta prueba: al reemitirlas hay que verificar esas uniones con los momentos de la V16 y la V26, a resistencia y a fatiga. Hecho con la V16, preliminar: `../carro/DIAGONALES-CON-MOMENTO.md`.
3. **Carro de tensores:** no verifica: el refuerzo 80×80×6.35 (M490) da 1.03 en la posición IZQUIERDA, combinación 66.

## Fuera de estas corridas

- Testera propia nueva del carro (PR 60, propuesta): si se aprueba cambian sección, peso y excentricidad del motor.
- La testera del carro sigue modelada como tubo 160×160×4.8.
- Las columnas de las dos mitades del puente no están unidas en RISA (llaves UA-2 y UA-3, 44 kN sin aprobar).
