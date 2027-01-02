# Modelos de IDEA StatiCa del puente y del carro: resultados y comparación con las memorias

**Estado:** a verificar. La revisión independiente se hizo el 25 dic; sus correcciones se aplicaron, sin segunda pasada. Calculado el 28 dic 2026 con IDEA StatiCa Connection 26.1.1.2809, AISC 360-22 LRFD.
**Cordones:** cateto igual al espesor de la pieza más delgada (D-146), cargado como garganta, que es lo que guarda IDEA. Tabla del puente: `CORDONES-PUENTE.md`. Estos resultados reemplazan a los del 25 dic, que tenían el cateto cargado como garganta.
**Dónde están (D-RG8):** puente, G: `10.03-Scrapper\RISA\IDEAStatica\V_Actual`; carro, G: `10.04-Carro Redler\RISA\IDEAStatica\V_Actual`.
**RISA:** V26 en el puente y V16 en el carro (D-154).
**CONTIENE SUPUESTOS A VERIFICAR:** ver «Diferencias con la obra».

## Qué se compara
- **IDEA:** porcentaje del límite de la verificación más cargada, con las cargas de RISA ya multiplicadas por ν. Soldaduras y bulones contra φ·Rn; placas, deformación plástica (límite 5 %).
- **Memoria:** uso máximo a resistencia de la memoria analítica. IDEA no verifica fatiga. A fatiga gobiernan otros usos: en el puente, NS-10 superior 0.97, NS-7 0.88 y NS-1 0.82 (`ESTADO.md` §1); en el carro se indica en la fila.
- Los cordones de IDEA redistribuyen: cerca de 75 % el tramo más cargado ya trabaja en su meseta plástica. Por eso muchos nudos dan 75 % con usos muy distintos en la memoria. El número no es una reserva de 25 %.

## Puente (RISA V26, tensores y pistón, 7 posiciones del carro)
Los 15 modelos verifican. El uso de la memoria es el de la emisión vigente: RISA V23, y V24 en el apoyo fijo de la cinta.

| Modelo | Unión | Casos | Soldaduras % | Bulones % | Placas % | Memoria |
|---|---|---|---|---|---|---|
| UP S | Unión central superior | 73 | 83.7 | 98.6 | 1.11 | UA-2 0.04 en resistencia, pero la separación entre bulones no verifica (1.46): queda así por D-131; UA-4 0.77; NS-10 superior 0.86 |
| UP I | Unión central inferior | 65 | 76.8 | 61.7 | 0.27 | UA-1 0.96; UA-3 0.49; NS-10 inferior 0.68 |
| BLT + BS | Placa roscada del riel contra la testera | 50 | 75.9 | 88.5 | 0.10 | NS-8 0.91; UA-5 0.85; UA-6 0.89 |
| Base refuerzo | Base del refuerzo sobre la testera | 20 | 71.7 | 24.2 | 0.00 | UA-7 0.63 |
| Extremo superior con refuerzo | Riel, montante y refuerzo del extremo | 48 | 77.6 ¹ | — | 0.06 | NS-7a 0.83 |
| Extremo superior | Riel y montante del extremo | 49 | 76.5 | — | 0.24 | NS-7b 0.83 |
| Nudo 1 | Cordón, montante y cartelas (NS-2) | 57 | 75.1 | — | 0.62 | NS-2 0.61 |
| Nudo 2 | Cordón, montante y diagonales (NS-1) | 60 | 75.4 | — | 0.04 | NS-1 0.73 |
| Punta del voladizo | Extremo del cordón en voladizo | 22 | 17.9 | — | 0.00 | NS-9 0.14 |
| Montante-HEB | Montante contra el riel | 19 | 76.4 | — | 0.03 | NS-3 0.33 |
| Cruce Pratt-Montante | Diagonales del lateral con el montante | 18 | 75.2 | — | 0.01 | NS-4 0.47 |
| Cruce horizontal C50 | Cruz horizontal 50×50 | 8 | 75.2 | — | 0.00 | NS-5 y NS-6: 0.36 el mayor |
| Cruce transversal C50 | Cruz transversal 50×50 | 7 | 28.6 | — | 0.00 | ídem |
| Cruce vertical C80 | Cruz vertical 80×80 | 10 | 30.6 | — | 0.00 | NS-6 0.16 |
| UCP-F | Apoyo fijo de la cinta (M306 y M308) | 8 | 75.2 | 29.1 | 0.16 | 0.78 en el filete asiento–poste (el 0.87 es de bordes de agujeros) |

## Carro (RISA V16, solo corridas con pistones)
Cada modelo se calculó dos veces: sin y con los momentos de RISA en las puntas de las diagonales. **Vale el juego con momentos:** sin ellos la columna de 50×50 no verifica en RISA (`memorias/_cargas-v26/RESULTADOS.md`, lectura 2). **Verifican 21 de 22; el pivote del redler (NC-14) no.**

| Modelo | Casos (sin / con) | Soldaduras % sin momentos | Soldaduras % con momentos | Bulones % | Placas % sin momentos | Placas % con momentos | Memoria (V15, sin momentos) |
|---|---|---|---|---|---|---|---|
| NC-01 | 10 / 13 | 75.1 | 75.0 | — | 0.00 | 0.00 | 0.32 |
| NC-01b (gemelo de NC-01 con una diagonal menos) | 8 / 10 | 75.5 | 75.6 | — | 0.00 | 0.00 | sin memoria propia |
| NC-02 | 11 / 14 | 11.5 | 31.9 | — | 0.00 | 0.00 | 0.07 |
| NC-03 | 12 / 12 | 29.1 | 29.1 | — | 0.00 | 0.00 | 0.11 |
| NC-04 | 7 / 7 | 25.9 | 25.9 | — | 0.00 | 0.00 | 0.10 |
| NC-05 (cruce en X del canasto) | 6 / 6 | 20.4 | 20.4 | — | 0.00 | 0.00 | sin memoria |
| NC-06 | 16 / 19 | 75.6 | 75.6 | — | 0.00 | 0.00 | 0.24 |
| NC-07 | 16 / 18 | 75.7 | 75.9 | — | 0.00 | 0.00 | 0.28 |
| NC-09 | 3 / 7 | 21.1 | 31.5 | — | 0.00 | 0.00 | 0.13 |
| NC-10 | 10 / 12 | 76.2 | 76.2 | — | 0.15 | 0.17 | 0.37 |
| NC-11 | 16 / 19 | 75.0 | 75.1 | — | 0.00 | 0.00 | 0.33 |
| NC-12 | 15 / 16 | 52.1 | 88.4 | — | 0.00 | 4.70 | 1.01 a fatiga: no verifica |
| NC-13 | 17 / 18 | 72.7 | 75.4 | — | 0.00 | 0.00 | 0.40 |
| NC-14 (pivote del redler) ² | 19 / 20 | 81.0 | 79.2 | — | no verifica | no verifica | 5.43 en la placa EN2 (no modelada), 2.79 en la placa EN1 y 1.06 a fatiga: no verifica |
| NC-15 | 5 / 11 | 75.2 | 76.1 | — | 0.00 | 0.00 | 0.43 |
| NC-16 | 12 / 16 | 88.2 | 89.6 | — | 3.06 | 3.50 | 0.57 |
| NC-17 (apoyo del pistón) ² ³ | 14 / 17 | 76.3 | 89.0 | — | 4.83 | 3.15 | 0.78 |
| NC-18 | 16 / 16 | 11.7 | 11.7 | — | 0.00 | 0.00 | 0.05 |
| NC-19 | 8 / 10 | 21.0 | 57.9 | — | 0.00 | 0.00 | 0.10 |
| UC-01 (columna sobre la testera) | 10 / 10 | 22.1 ¹ | 22.1 ¹ | 5.7 | 0.00 | 0.00 | 0.49 |
| UC-02 (columna y larguero a la testera; en el STEP, NC-08) | 10 / 10 | 46.9 ¹ | 46.9 ¹ | 9.2 | 0.00 | 0.00 | 0.54 |
| UC-03 (pie de diagonal a la testera) | 4 / 8 | 76.2 | 76.2 | 25.3 | 0.01 | 0.00 | 0.50 |

¹ IDEA marca además un aviso de detalle en las soldaduras (medidas mínimas o máximas), no de resistencia. No informa el cordón. Causas probables, sin confirmar: el filete de 5 mm sobre el diafragma de 4.76 mm en las bridas del carro, y el cordón de 10 mm de largo de la chapa RP en el extremo superior.

² La fuerza entra por un tramo macizo auxiliar, que no existe en la obra. Se informa el mayor cordón real. Sin momentos, en el tramo auxiliar están la mayor deformación plástica (4.83 % en NC-17 y 95.5 % en NC-14) y el cordón más cargado (82.5 % y 117.6 %). En NC-14, IDEA aplica el 87.5 % de la carga sin momentos y el 43.0 % con momentos. En los dos casos el tramo auxiliar pasa el límite de 5 % y las piezas reales quedan por debajo (3.8 % la mayor), así que ese porcentaje no mide la capacidad del nudo. Que no verifica lo da la memoria.

³ Con momentos, el pistón entra a 8.5 mm del plano de la placa, la medida del CAD (D-CR21, confirmado el 29 dic). Con el desfase de 38 mm que tiene la barra en RISA, la placa llega a 9.87 % y el cordón más cargado a 126.8 %: no verificaría. Los momentos de las demás barras se dejan como en RISA, que sí incluyen ese desfase; la barra apoyada del modelo toma la diferencia (`excentricidad_nc17.py`).

**Control de armado:** en los 37 modelos se comparó el largo de cada cordón con el del borde de su chapa (`auditar.py`). Quedan cortos solo los de borde en contacto parcial, varios ya así en los modelos originales.

## Qué falta modelar
- **Los 20 apoyos deslizantes de la cinta:** esperan el detalle del clip comercial (D-UC2).
- **Carro con tensores:** los modelos llevan solo las corridas con pistones.

## Diferencias con la obra
- **Costillas de la placa del riel** (dos BLT-G3 de 60×120×12.7, D-136): están en el modelo y no en el STEP del 24 dic.
- **Unión central superior:** 73 casos de RISA V26, sin momentos en las diagonales (D-107). Los rieles no se tocan de punta, así que los bulones llevan toda la compresión. En la memoria pasa por contacto (S-UA4-1).
- **Puente, piezas que quedaron como en el modelo original de IDEA y no se ajustaron al CAD:** STIFF1, SP1 del ala, GUSS5, GUSS2 y RP; en la unión central inferior, GUSS3 y GUSS4.
- **Testera del carro:** tramo de cajón soldado, empotrado en una punta y sin cargas propias. El control es de la brida, no de la testera. Los bulones a rosca en placa entran como pasantes: el barrido de rosca lo cubre la memoria.
- **Pivote (NC-14) y apoyo del pistón (NC-17):** la fuerza del redler entra por un tramo macizo soldado a la placa en el eje del pasador. En el apoyo del pistón el eje del pasador está a 95 y 40 mm del nudo de RISA: sin los momentos de las diagonales queda un momento que un pasador libre no transmite; con ellos, casi se anula. El pivote usa la placa EN1 del CAD, de 15.88 mm F-24, no la propuesta de 25.4 mm F-36 (D-CR19). No se modelan el agujero, el pasador ni las placas EN2 y EN3; el aplastamiento y la fatiga los cubre la memoria.
- **NC-12:** sin los dos nervios chicos de la cartela G6. **NC-10:** cordón G15–M125 de 148.4 mm contra 163.4 del STEP.
- **NC-05:** RISA no tiene nudo en el cruce; se aplica el axil de cada diagonal.
- **Apoyo fijo de la cinta:** solo la cabeza del poste; la unión del poste con el larguero no está. El calce apoya por contacto. La memoria no define de qué lado queda la chapa, así que cada caso entra en los dos sentidos. El modelo usa V26, con todas sus combinaciones, incluida la de vuelco.
- **Diagonales:** en el puente, sin torsión ni momentos de extremo (D-107 y D-124). En el carro, los dos juegos.
