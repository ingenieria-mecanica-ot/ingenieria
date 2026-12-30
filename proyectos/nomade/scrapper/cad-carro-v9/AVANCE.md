# Carro V_Actual (29 dic 2026): estado del CAD

Todo está en `10.04-Carro Redler/V_Actual` de G:. V8 quedó archivada y completa.

## Hecho
| Tema | Resultado |
|---|---|
| Testera propia | Motriz y conducida. Collar del eje de 4, Ø90 h8, rodamiento NSK 22216EAE4 C3, chavetas SAE 1045 |
| Garra antivuelco (D-CR51) | Centro a 990 en las dos testeras y de los dos lados, con TT20, TT30, TT31, TT32, los M16 y los Ø18 de TT22 y TT23. Quedan 15.0 hasta el soporte del motor |
| Soporte del motor (D-CR51) | TT33 con R12 en las dos puntas del Ø230; TT36 de 154 de alto, agujeros en el mismo lugar |
| Punta del eje motriz | M16 × 50 8.8 (ISO 4017) y arandela AR1 Ø70 / Ø17 × 10, 2 de cada uno. Entra 30.0 en el eje. Solo en la Motriz |
| Lentax KL2 | 108.5 kg asignados por unidad (reductor 85 + motor 23.5; dato del fabricante que pasó el cálculo del carro, no cotejado acá). El STEP daba 22.0 kg con densidad de agua. El centro de gravedad es el de la forma |
| Masas de comprados | Asignadas, sin tocar la geometría. Cilindro Rexroth: 19.3 kg cada uno sin aceite, 16.321 el cuerpo y 2.979 el vástago, repartidos por volumen (catálogo RE 17051: 14 + 2.2 por 100 mm de carrera + 2.3 de la rótula + 0.8 del vástago prolongado; dato del cálculo, no leído acá; modelo candidato). Rodamiento NSK 2.011 y retén SKF 0.164: volumen del CAD × 7850 kg/m³, no masa de catálogo |
| Tubos 50×50 | 4.75 de pared; el archivo pasó de `50x50x3.2` a `50x50x4.75` con sus referencias |
| Cartela G6, nervios N2 y fondo CP2 | G6 a 9.53; los 6 N2 corridos 1.59 hacia afuera; el fondo del canasto y las losas bajan 1.59 |
| Pivote inferior del redler | EN1 a 12.7; EN2 en F-36, dos piezas (EN2 derecha, EN2-I izquierda); perno EP1 Ø40×64 en F-24; arandela EN15 y disco EN16 |
| Travesaño | T50-33 con placas EN17. Luz al redler: 47.3 a 539, 43.8 a 633.7 y 43.6 a 639 (pide 30) |
| Pivote superior | EN7 a 22.23 y rama EN18 a 15.88, las dos con lóbulo R47; separadores EN19; perno EP2 Ø40×84 en F-24 |
| Cilindros Rexroth | Cuerpo y vástago separados. Distancia límite 539–639, sin configuraciones de posición |
| Bridas BR1-G (10) | 12.7. Columnas +3.175, largueros del canasto +4.725, nervios N5 a N7 y cartela G16 alargados. La diagonal y sus soldaduras no cambian |
| Nervios nuevos | N8 y N9: N5 y N6 de la brida del larguero, 1.55 más largos |
| Redler | Salen los rodillos 04 a 07, repetidos de 08 a 11. −51.07 kg. Los archivos quedan |
| Bulones y anillos | 130 bulones, 128 arandelas ISO, 8 tuercas y 6 anillos: `TOOLBOX-NUEVOS.md` |

## Controles
- Abierto desde G: en solo lectura: 1188 componentes, 0 errores, ninguna pieza fija fuera del redler, 9478.5 kg.
- Pesos del CAD, abierto desde G:: testera motriz 541.7 kg, conducida 299.9 kg, carro 9525.7 kg. La bulonería de Toolbox sigue con densidad de agua: con 7850 suma unos 4.5 kg a la motriz y 2.0 a la conducida.
- Testera contra el paquete (rama hy9xd7, c1541752): las 130 posiciones coinciden dentro de 0.3, salvo retenes (0.55) y anillos (6.34), donde el paquete usa un cuerpo simple, y BR1-UT2 de −x (0.66 en el centro de gravedad): vale la del modelo, simétrica con la de +x, según el cálculo. Volúmenes dentro de 0.5 %, salvo TT18, TT19, TT31 y TT36 (−0.52 a −0.96 %, por radios y grabado) y el retén.
- Recorrido: 0 errores en 539 (redler a 34.68°), 633.7 (30.00°) y 639 (29.74°).
- Choques a 539, 633.7 y 639, con los bulones puestos. Ninguno nuevo, salvo la rosca del M16 × 45 (1230 mm³). Quedan solo tres clases de solape:
  - roscas, con el mismo volumen en cada grupo;
  - perno superior contra el ojo del vástago, 36 a 43 mm³: Ø40 en Ø40 con 0.32° de inclinación, que toma la rótula;
  - vástago dentro del cuerpo del cilindro: el STEP de Rexroth trae el cuerpo macizo y perforado solo para la posición abierta.
- Carro en el puente (`10.03 - Scrapper.SLDASM`, abierto en solo lectura, sin guardar): apunta a `10.04-Carro Redler\V_Actual`, configuración Pistones, y carga la versión nueva. 0 errores y avisos al abrir; 0 errores al regenerar; 95 relaciones sin error. Lo ubica una sola relación, Coincident54, con el puente; SolidWorks lo da como no definido del todo.
- Choques del carro contra el puente, en la posición guardada: ninguno. Las 4 ruedas tocan el riel sin penetrar. Luces al riel: barrevías 2.42 y tapa de cabecera 5.0; labio de la garra a la HEB 120 lateral 7.85.
- STEP AP214 a 539 y a 639 en `Archivos Exportados/STEP`, rehechos el 29/12 a la noche, con los anillos, los M20 y los rodamientos de la testera sujetos (D-CR52, `handoffs/2026-12-30_testera-rodamientos-sujetos-en-G.md`):
  - 539: 90 751 656 bytes, MD5 `78843f018dd626d3e0e062299728e8bf`;
  - 639: 90 751 106 bytes, MD5 `c95a37c0520863c56f7fc3f016e3a409`. Los trozos .xz ya leídos salieron de G:.
- Archivos que aparecieron en `Comerciales`, sin usar: el retén SKF nuevo es la misma geometría que el colocado (20 932.99 mm³, 22 caras de igual área); los STEP de Rexroth 539 y 639 son byte a byte los que ya se usaron.

## Abierto
1. Arandela AR1: falta el material (en el modelo dice «A definir»; la memoria 1 de la testera la calcula en F-24). El código AR1 es una propuesta.
2. Perno EP2, retención: PROPUESTA sin ver por Fede. Anillo DIN 471 de 40 × 1.75; ranura Ø37.5 × 1.85 (base de datos de la Toolbox), con 71 entre bordes internos. Quedan 4.65 hasta la punta. Ranura y anillo sin dibujar.
3. Toolbox: archivos y listas de la maestra al día. Falta que se instale en DESKTOP (`TOOLBOX-NUEVOS.md`).
4. Bulones M20×70 de los 4 anclajes del redler: puestos y en G: (`handoffs/2026-12-29_chaflan-10x10-seeger-y-m20.md`). El carro no lleva grapas.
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

## Chaveteros y chavetas (29 dic, sin aplicar en G:)
Pedido del cálculo (`cad-testera-propia/LEEME.md`, S-CR48): R1.0 en el fondo de los tres chaveteros (dos del eje y el del cubo) y chaflán 1.2 × 45° en las chavetas. Probado en memoria sobre la copia local, sin guardar: entra, 0 errores.

| Pieza | Volumen (mm³) | Masa (kg) |
|---|---|---|
| EJ1 | +64.1 | 12.0938 a 12.0943 |
| EJ2 | +29.1 | 7.9505 a 7.9507 |
| RU1 | +30.1 | 18.1483 a 18.1485 |
| CH1 | −193.9 | 0.1232 a 0.1217 |
| CH2 | −216.0 | 0.0737 a 0.0720 |

**No cierra:** el chaflán en las aristas de arriba quita apoyo, y la memoria 1 no lo descuenta. Con su misma fórmula y 286.7 MPa admisibles:

| Chaveta | Apoyo sin / con chaflán (mm) | Presión (MPa) | Uso |
|---|---|---|---|
| De la rueda, en el cubo | 5.0 / 3.8 | 207.4 a 272.9 | 0.72 a 0.95 |
| Del reductor, en el eje hueco | 3.5 / 2.3 | 228.4 a 347.5 | 0.80 a 1.21, no verifica |

- **A definir por el cálculo:** chaflán solo en las aristas del lado del eje en la chaveta del reductor (ahí quedan 4.3 de apoyo), y qué hacer en la de la rueda, porque el cubo también lleva R1.0.
- **A confirmar:** el chavetero del reductor termina en un extremo recto a 75 de la punta, contra el que apoya la chaveta de puntas rectas; con fresa de punta queda redondo.
- **Pendiente de plano del eje:** inspección visual, certificado de material y dureza.
- **Pendiente de lista de comerciales:** anillo Seeger de 80 con carga axial de 10.8 kN o más.

## Volver atrás
- `C:\ingenieria\respaldo-G-20261229-antes-masas-comprados`: cuerpo y vástago Rexroth, rodamiento NSK y retén SKF, antes de asignarles la masa.
- `C:\ingenieria\carro-v9-20261229\apartado-STEP-_partes-20261229-garra-990`: los trozos .xz del STEP de 639 con la garra a 990, y su MD5.
- `C:\ingenieria\respaldo-G-20261229-antes-garra-990`: los 13 archivos de G: reemplazados por los cambios de la D-CR51, STEP incluidos. Lo único nuevo es `10.04.02.04 - AR1.SLDPRT`.
- `C:\ingenieria\carro-v9-20261229\apartado-STEP-_partes-20261229-anterior`: los 2 trozos .xz y el MD5 que estaban en `_partes`.
- `C:\ingenieria\respaldo-G-20261229-antes-cambios-carro`: los archivos reemplazados; en `retiradas-de-V_Actual`, los 6 que salieron (50x50x3.2, EN3, EN4, EN14, Moro 70008, SKF 22216 E).
- `C:\ingenieria\respaldos-toolbox\LaurusFede-20261229-antes-bulones-testera`: la Toolbox antes de agregar los bulones.

## Scripts
`arranque.py` prepara la sesión oculta; `toolbox_bulones.py` genera los bulones; `bulones_colocar.py` los coloca. `cambios_990.py` lleva la testera a la D-CR51 (reúne los pasos corridos; como archivo único no se corrió). Los demás dibujan la testera anterior a esos cambios.
