# Carro V_Actual (29 dic 2026): estado del CAD

Todo está en `10.04-Carro Redler/V_Actual` de G:. V8 quedó archivada y completa.

## Hecho
| Tema | Resultado |
|---|---|
| Testera propia | Motriz y conducida. Collar del eje de 4, Ø90 h8, rodamiento NSK 22216EAE4 C3, chavetas SAE 1045 |
| Tubos 50×50 | 4.75 de pared; el archivo pasó de `50x50x3.2` a `50x50x4.75` con sus referencias |
| Cartela G6, nervios N2 y fondo CP2 | G6 a 9.53; los 6 N2 corridos 1.59 hacia afuera; el fondo del canasto y las losas bajan 1.59 |
| Pivote inferior del redler | EN1 a 12.7; EN2 en F-36, dos piezas (EN2 derecha, EN2-I izquierda); perno EP1 Ø40×64 en F-24; arandela EN15 y disco EN16 |
| Travesaño | T50-33 con placas EN17. Luz al redler: 47.3 a 539, 43.8 a 633.7 y 43.6 a 639 (pide 30) |
| Pivote superior | EN7 a 22.23 y rama EN18 a 15.88, las dos con lóbulo R47; separadores EN19; perno EP2 Ø40×84 en F-24 |
| Cilindros Rexroth | Cuerpo y vástago separados. Distancia límite 539–639, sin configuraciones de posición |
| Bridas BR1-G (10) | 12.7. Columnas +3.175, largueros del canasto +4.725, nervios N5 a N7 y cartela G16 alargados. La diagonal y sus soldaduras no cambian |
| Nervios nuevos | N8 y N9: N5 y N6 de la brida del larguero, 1.55 más largos |
| Redler | Salen los rodillos 04 a 07, repetidos de 08 a 11. −51.07 kg. Los archivos quedan |
| Bulones y anillos | 128 bulones, 128 arandelas, 8 tuercas y 6 anillos: `TOOLBOX-NUEVOS.md` |

## Controles
- Abierto desde G: en solo lectura: 1180 componentes, 0 errores, ninguna pieza fija fuera del redler, 9305 kg.
- Recorrido: 0 errores en 539 (redler a 34.68°), 633.7 (30.00°) y 639 (29.74°).
- Choques a 539, 633.7 y 639, con los bulones puestos. Quedan solo tres clases de solape:
  - roscas, con el mismo volumen en cada grupo;
  - perno superior contra el ojo del vástago, 36 a 43 mm³: Ø40 en Ø40 con 0.32° de inclinación, que toma la rótula;
  - vástago dentro del cuerpo del cilindro: el STEP de Rexroth trae el cuerpo macizo y perforado solo para la posición abierta.
- STEP AP214 a 539 y a 639 en `Archivos Exportados/STEP`.

## Abierto
1. Tornillo M16 de la punta del reductor y su arandela Ø70 × 8 (2 de cada uno): el paquete no da el largo ni la pieza. Sin dibujar.
2. Perno EP2, retención: PROPUESTA sin ver por Fede. Anillo DIN 471 de 40 × 1.75; ranura Ø37.5 × 1.85 (base de datos de la Toolbox), con 71 entre bordes internos. Quedan 4.65 hasta la punta. Ranura y anillo sin dibujar.
3. Toolbox: los 8 archivos nuevos están solo en LaurusFede. En otra PC faltan hasta que Fede los pase a la maestra (D-CR16).
4. Bulones M20 de EN7 (6.35 más largos), de las grapas y del resto de las uniones del carro: no están en el CAD.
5. Cordones de soldadura: no se modelan. Valen los de `CAMBIOS-CAD.md` §7.
6. Radio R1.5 del eje (S-CR48): sigue como supuesto. Con el chaflán de RU1 y CQ2 ya no pisa la rueda ni el casquillo.
7. Esquinas vivas por falta de lugar o por llevar soldadura: TT18, TT30, TT33 y TT34.
8. Sin grabado: piezas torneadas, EN15, EN16 y chavetas. La PC no tiene Mark Pro negrita: al regenerar, el trazo sale en Regular.
9. Sin uso en `Comerciales`: DRS 200 y Lentax F2T3. Tapas TA1, TA2, TA3 y TA5 sin uso.
10. EN7-contorno.dxf y el CAD difieren 0.65 en una esquina R30: manda la tangencia.
11. Los STEP de la V8 y de los nudos siguen en `Archivos Exportados/STEP`: no describen esta versión.
12. Pesos y ejes contra RISA V18: a comparar en el hilo del carro.

## Lista de comprados
- Camisa SKF Speedi-Sleeve 99352, 4 en el carro, pared 0.25. No se modela.
- Rodamiento NSK 22216EAE4 C3, 8.

## Volver atrás
- `C:\ingenieria\respaldo-G-20261229-antes-cambios-carro`: los archivos reemplazados; en `retiradas-de-V_Actual`, los 6 que salieron (50x50x3.2, EN3, EN4, EN14, Moro 70008, SKF 22216 E).
- `C:\ingenieria\respaldos-toolbox\LaurusFede-20261229-antes-bulones-testera`: la Toolbox antes de agregar los bulones.

## Scripts
`arranque.py` prepara la sesión oculta; `toolbox_bulones.py` genera los bulones; `bulones_colocar.py` los coloca. Los demás dibujan la testera.
