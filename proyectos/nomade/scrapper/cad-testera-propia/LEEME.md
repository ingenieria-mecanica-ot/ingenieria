# Testera propia del carro: paquete para dibujarla en SolidWorks

Geometría cerrada por Fede (29 dic 2026, D-CR44). **No apta para fabricar** hasta cerrar la lista «Por definir» del artefacto https://claude.ai/artifact/8QmYsuMcmu6CZpHwiYb2XV. El modelo se dibuja nativo con las reglas de `solidworks-estructural/skills/relevar-estructura/reglas.md`; los STEP son para medir y controlar, no para insertar como pieza final (salvo lo comercial).

## Qué hay
| Archivo | Para qué |
|---|---|
| `piezas.csv` | Las 36 piezas distintas: código propuesto, subensamble, material, cantidad por testera, caja, volumen, peso y centro de gravedad de la primera |
| `posiciones.csv` | Centro de gravedad de cada pieza repetida, en cada testera |
| `testera-propia-step.zip` | Un STEP por pieza en su posición, las dos testeras armadas, el rodamiento 22216 y el Lentax KL2 |
| `piezas.py` | Genera todo desde `memorias/testera-carro/rev-1/testera.py`, que es la fuente de las medidas |

Los planos acotados y la tabla de soldaduras están en el artefacto.

## Coordenadas
Milímetros. `x` a lo largo de la testera, con 0 en el centro. `y` vertical, con 0 en el eje de las ruedas. `z` transversal, con 750 en el centro del riel; el motor va hacia `+z`. Es el mismo sistema del CAD V8 del carro, en la testera de `z = +750` (Motriz). La Libre es la «conducida» de los archivos: se arma igual y se gira 180° alrededor de la vertical para ir a `z = -750`.

La cara de arriba de las bridas queda a 172.95 del eje de las ruedas, como en el V8, y las bridas siguen a ±612.5 y ±1103.3. El carro no sube ni baja.

## Árbol (`carro/ARBOL-CAD.md`)
Reemplaza el contenido de `10.04.02 - Testera`, con dos configuraciones: Motriz y Libre.

| Subensamble | Por testera | Piezas |
|---|---|---|
| `10.04.02.01 - Cajón` | 1 | TT16 a TT29 y BR1-UT1, UT2 y UT3. Dos configuraciones: cambian alma del lado del motor, fondo, pared de afuera, diafragmas de ±612.5 y base del larguero |
| `10.04.02.02 - Antivuelco` | 2 | TT30, TT31 y 2 × TT32 |
| `10.04.02.03 - Soporte Motor` | 2, solo Motriz | TT33, TT34, 2 × TT35 y 2 × TT36. **El conjunto soldado es de mano derecha e izquierda** (uno es espejo del otro); las chapas sueltas son las mismas |
| `10.04.02.04 - Rueda y Accionamiento` | 2 | RU1, EJ1 o EJ2, chavetas, casquillos, alojamientos, tapas y lo comercial. El KL2 va solo en la Motriz, girado 180° en la segunda rueda |

Salen del CAD: rueda y eje DEMAG DRS 200, Lentax F2T3, separadores TE1 y TE2 y las chapas TT1 a TT15. Los códigos nuevos arrancan en TT16 para no repetir ninguno; son una propuesta y el hilo de SolidWorks puede cambiarlos.

## Qué cambia respecto del V8 en piezas que se conservan
- **BR1-UT2:** pasa de 22.225 a 28.575 de espesor (1⅛″ exacta, sin redondear). Contorno y agujeros no cambian, y la cara de arriba queda donde está.
- **BR1-UT3:** es una pieza nueva de 22.23 × 220 × 220. Conserva los 4 M16 a ±82 y ±58. La cara donde apoya el larguero queda 1.55 más adentro que en el V8: el larguero se alarga 4.73 en total, contando la brida BR1-G nueva (`carro/CAMBIOS-CAD.md`).

## Roscas y agujeros
Los STEP traen la rosca como agujero liso. Se hacen con el Asistente para taladro, en ISO.

| En el STEP | Es | Dónde |
|---|---|---|
| Ø6.8 | M8 × 25 | Canto de las paredes laterales |
| Ø8.5 | M10 | Cubo de la rueda, 4 de 25 de profundidad para el extractor |
| Ø10.2 | M12 pasante | Paredes laterales, 8 en Ø186, el primero a 22.5° |
| Ø14 | M16 pasante, salvo en los ejes: M16 × 35 | Barra roscada de la garra, pared TT17, base del larguero y puntas de los ejes |
| Ø9, Ø13.5 y Ø18 | Paso de M8, M12 y M16 | |

## Ajustes
| Pieza | Superficie | Ajuste |
|---|---|---|
| Eje | Ø80, asiento del rodamiento | n6 |
| Eje | Ø85, asiento de la rueda | p6 |
| Eje | Ø90 (lleva la camisa 99352) | h8 |
| Eje | Ø60 | h9 |
| Eje | Ø50, eje hueco del KL2 | h6 (agujero H7) |
| Eje y rueda | Chaveteros | P9 |
| Rueda | Agujero Ø85 | H7 |
| Alojamiento | Ø140 / Ø110 / Ø160 exterior | H7 / H8 / h7 |
| Tapa del lado del motor | Ø110, asiento del retén | H8 |
| Pared lateral | Ø160 | H7, mecanizado con las dos paredes ya soldadas |

**SUPUESTO S-CR48:** radios de 1.5 en los cambios de diámetro del eje y de 1.0 a 1.1 en el fondo de los dos chaveteros del eje. El chavetero del cubo de la rueda lleva 0.4 a 0.6, el de la DIN 6885. Las chavetas llevan chaflán de 1.2 × 45° solo del lado del eje, en las dos aristas largas y siguiendo por las puntas redondas, para no tocar ese radio. Del lado del cubo llevan el comercial: 0.6 a 0.8 la de la rueda y 0.4 a 0.6 la del reductor. La de la rueda es 22 × 14 × 60 con las dos puntas redondas (forma A). La del reductor es 14 × 9 × 107, con la punta de adentro redonda y la de afuera recta (forma AB): 100 de tramo recto más 7 de radio. Como los dos lados tienen chaflán distinto, el lado del eje se marca: al revés no asienta. El STEP no los trae; van en el modelo. Por ese radio, el agujero Ø85 de la rueda (solo del lado del collar del eje) y el Ø60 del casquillo del reductor (solo del lado del rodamiento) llevan un chaflán de 2 × 45°, que ya está en el STEP.

## Rodamientos y tapas (D-CR52)
- Los dos 22216 de cada rueda quedan sujetos entre el resalte de su alojamiento y su tapa. No hay láminas de ajuste.
- La tapa ciega TP1 es la misma en los tres lugares donde va: 2 en la motriz y 4 en la conducida. TP2, con paso para el eje, va solo del lado del motor en la motriz.
- Centrado de las tapas: 6.8 +0.05/0 de largo, contra un alojamiento de 39.6 0/−0.05 de profundidad. Aprieta el rodamiento, que mide 33 0/−0.15 de ancho, y deja una luz de 0.05 a 0.3 bajo la brida (0.2 en el modelo).
- Las tapas son de acero F-36, no F-24. Son 8 M12 por alojamiento en Ø186, el primero a 22.5° de la horizontal, para que ninguno caiga contra el borde de abajo de la pared. Se aprietan a 15 N·m con fijador de rosca: más apriete dobla la tapa.
- Los 4 alojamientos de cada testera se dibujan iguales, con la medida final. Uno por rueda, el del lado de la vía, se fabrica con 0.5 de más en la cara de apoyo de la brida y se tornea a medida en el armado.
- Montaje: los 4 M16 del soporte del motor contra la pared se aprietan al final, con el carro rodado unos metros y apoyado en sus ruedas.

## Retenes
- Cada retén apoya en un resalte de 3 mm del lado de afuera: Ø interior 104, para librar la pestaña de Ø101.6 de la camisa 99352, del lado de la rueda en los alojamientos y del lado del motor en la tapa TP2. Entra desde el lado del rodamiento, antes de montarlo (SKF Sellos, pág. 79).
- Asiento de 10.3 de profundidad, H8, con la boca en chaflán de 1 a 20° (SKF Sellos, pág. 83: 0.3 más que el retén como mínimo y entrada de 15 a 30°). El chaflán no está en el STEP: se modela en SolidWorks.
- La punta libre del casquillo CQ2 lleva un chaflán de Ø90 a Ø85.5 a 20°, para no dañar el labio al calar la tapa (SKF Sellos, tabla 8). En los otros dos se usa manga de montaje. El chaflán no está en el STEP: se modela en SolidWorks.

## O-rings
- Cierran la luz de 0.05 a 0.30 que queda bajo la brida de cada tapa. Ranura en la cara del alojamiento: Ø148.9 interior, 4.9 ±0.1 de ancho, 2.7 de profundidad, radio de fondo de 0.2 a 0.6 y rugosidad Ra 0.8. Aplastamiento de 15 a 22 %; el catálogo Parker pide de 12 a 25 % en uso estático (pág. 2). Compuesto N3000-70A, nitrilo.
- La cara de la tapa que apoya en el O-ring va torneada lisa.
- El radio de fondo de la ranura va solo como nota de plano: 0.2 a 0.6.

## Comerciales
| Pieza | Cantidad en el carro | CAD |
|---|---|---|
| Lentax KL2 90 L, patas, H1a | 2 | En el zip, sin freno. Con freno, la cola del motor queda a 649 del eje de la rueda, no a 589: reservar 60 más. Al importarlo, comprobar que el agujero mida Ø50: el archivo puede venir en otra unidad |
| Rodamiento NSK 22216EAE4, juego C3 | 8 | Elegido por Fede (29 dic). Mide lo mismo que el SKF 22216 E del zip: se usa ese cuerpo y se cambian el nombre y el código |
| Camisa SKF Speedi-Sleeve 99352 | 4 | Va calada sobre el Ø90 de cada eje, con la pestaña contra el collar. CAD de SKF en `comerciales`, bajado por Fede. Para comprar, la versión Gold, que SKF indica para ambientes muy abrasivos (pág. 240) |
| O-ring Parker 2-257, 148.82 × 3.53, nitrilo de 70 Shore A | 8 | Uno por tapa, en la ranura del alojamiento. Cuerpo en `comerciales`, sin aplastar |
| Retén SKF 90X110X10 HMSA10 RG | 10 | En el zip (`comerciales`), bajado por Fede de SKF. Reemplaza al cuerpo simple 07. El labio con resorte (cara abierta) mira hacia la suciedad: a la rueda en los alojamientos y al motor en la tapa. La cara cerrada mira al rodamiento (SKF Rodamientos, pág. 197, fig. 15; SKF Sellos, pág. 22) |
| Anillo Seeger DIN 471, 80 × 2.5 | 6 | Toolbox |
| Bulones de la testera | Lista del artefacto | Toolbox maestra |
| M16 8.8 con arandela, brida BR1-G de 12.7 con la testera | × 35 en la base del larguero (BR1-UT3); × 40 en las bridas de la columna y de la diagonal | Toolbox maestra. **Un × 40 en la base toca el alma** |

## Controles antes de darlo por terminado
1. Volumen de cada pieza contra `piezas.csv`: diferencia de hasta 0.5 %. Más que eso se explica (radios de esquina, roscas, radios del eje).
2. Peso sin bulones, rodamientos ni KL2, con 7850 kg/m³: 319.2 kg la motriz y 294.7 kg la conducida. Incluye los retenes, contados como anillo macizo, y los anillos Seeger (1.5 y 1.0 kg) y no incluye la arandela de la punta (0.3 kg, F-24, Ø70 × 10).
3. Interferencias: ninguna, salvo las de rosca. Luz de 4 entre el agujero Ø230 del soporte y la tapa Ø222.
4. Posición de cada pieza contra `posiciones.csv`.
5. Las esquinas libres llevan el radio de la regla BUL-6. No va radio donde hay cordón. Si un radio se acerca a un agujero, avisar al hilo de la testera.
6. Si algo no cierra, no se cambia la medida: se avisa. Cualquier cambio de chapa, bulón o cordón necesita su cuenta.
