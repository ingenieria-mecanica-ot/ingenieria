# Testera del carro del redler: concepto y predimensionado del cabezal (28 dic 2026)

**Estado: concepto. CONTIENE SUPUESTOS A VERIFICAR (S-CR26 a S-CR30). No apto para fabricar.** Falta la memoria en formato C y la revisión independiente.

## Marco
- CMAA 70, edición 2015 (la vigente es la 2025, según la ficha de Intertek; D-CR24): rueda (4.13), eje (4.11.4), rodamientos (4.8.2) y tensiones admisibles del cabezal (3.4). Leída el 28 dic.
- Cargas: RISA V22 (carro sobre el puente, 14 corridas), casos I y II divididos por ν. La CMAA pide la carga de rueda sin impacto (4.13.3 y 4.11.4).
- Sin cambios: AISC 360-22 en cajón y uniones; FEM 2.131 como control de la rueda (`rueda-riel-carro/rev-5`: Ø200 con 262 BHN, carga 0,45 y desgaste 0,60).

## Por qué el cabezal va integrado al cajón y no abulonado en la punta como el de FORVIS
- El cabezal Ø250 de FORVIS mide 473 mm de largo. Con la rueda en x = 1250 su plano de unión caería cerca de x = 1014, debajo de la brida de la diagonal (x 993 a 1213).
- Para usarlo habría que correr las ruedas hacia afuera, y eso obliga a volver a correr RISA.
- Se conserva de FORVIS lo que sirve: rueda con eje giratorio, cajas de rodamiento abulonadas a las paredes y reductor de eje hueco colgado con brazo de reacción.

## Resultados del predimensionado (`predim.py`, `resultados.txt`)
| Pieza | Verificación | Uso |
|---|---|---|
| Rueda Ø200, 262 BHN | CMAA 4.13.3, clase F, carga siempre máxima | 0,78 |
| Rueda Ø200, 200 BHN | ídem | 1,01, no verifica |
| Eje Ø75, SAE 1045 / 4140 | CMAA 4.11.4.1 estático | 0,50 / 0,33 |
| Eje, fatiga | CMAA 4.11.4.2: concentrador admisible 2,2 (1045) y 4,3 (4140) | falta fijar el concentrador real |
| Rodamiento 22213 (C 221 kN, NSK) | CMAA 4.8.2, clase F, 40 000 h | 0,91 |

Carga máxima de rueda: 49,2 kN sin ν. Par de placa en la rueda: 446 N·m.

## Qué queda por calcular
Cajón con la tapa única de 6,35 y sin bloque; paredes con el agujero Ø150; cajas y sus bulones; brazo de reacción y oreja; garra y rosca de los M20; brida de la diagonal de 28,6; puerta y paragolpe; el caso III y las combinaciones de vuelco en eje y rodamientos; chaveta y ajuste de la rueda.

## Archivos
`cabezal_3d.py` (modelo y control de interferencias: ninguna entre las piezas modeladas; el motorreductor no entró en el control final), `vistas.py`, `lamina.py`. STEP y PDF en Archivos del proyecto, `scrapper/carro/testera-nueva/`.
