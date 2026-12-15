# Idea conceptual: puente en 3 tramos con empalmes de cordón tipo cubrejunta

**Estado:** exploratorio, para futuras iteraciones (Fede, 15 dic 2026). El puente actual está en producción y no se modifica. Nada de esto está verificado: no hay corrida de RISA con esta geometría y no se leyó ninguna cláusula en la sesión.

## Origen
Fotos de una pasarela peatonal reticulada (15 dic): 3 tramos; cada cordón se empalma con cubrejuntas abulonadas en la cara lateral, al costado de un nudo; cordones superior e inferior de la misma sección (abierta).

Motivo de Fede: mejora estructural y de fabricación. El camión de transporte mide 13 m de largo: los tramos 3-4-3 (6,15 / 8,2 / 6,15 m) entran. El HEB superior es lo que más problemas trae hoy en el taller (Fede, 15 dic).

## Datos usados
- Esfuerzo axial de los cordones, tal cual RISA V19_V2 (7 corridas, LC 8–96, ya ×ν): `esfuerzos_cordones.py`.

| Zona (x desde el centro) | HEB 120 superior, compresión | Tubo 120×120×6,35 inferior, tracción |
|---|---|---|
| Centro (junta actual) | 314 kN | 319 kN |
| ±0,1–2,1 m | 276 kN | 278 kN |
| ±2,1–4,2 m | 252 kN | 256 kN |
| ±4,2–6,2 m | 204 kN | 208 kN |

El HEB nunca trabaja a tracción (mínimo −0,8 kN). Paneles de 2,05 m, 10 paneles.

- Secciones (cálculo propio de geometría):

| Sección | I (cm⁴) | W (cm³) | kg/m |
|---|---|---|---|
| HEB 120 | 864 | 144 | 26,7 |
| Tubo 120×120×6,35 | 587 | 98 | 21,8 |
| Tubo 120×120×6,35 + chapa 200×12,7 arriba | 1180 | 128 (fibra inferior) | 41,8 |

## Lectura conceptual
1. **3 tramos (3-4-3 paneles):** las juntas quedan junto al nudo de x ≈ ±4,1 m, con 65–80 % del esfuerzo de la junta central. Los tramos miden 6,15 / 8,2 / 6,15 m (verificar contra el camión). Quedan 2 juntas por mudanza en lugar de 1.
2. **Larguero superior igual al inferior (tubo):** pierde 32 % de I y W, y no tiene alma bajo la barra del riel. La carga de rueda flexiona la pared de 6,35 mm. Para el riel y la garra necesita una chapa superior (200×12,7, con 40 mm de vuelo por lado para la garra): unos +0,6 t por puente.
3. **Recomendación conceptual:** hacer lo contrario, **ambos cordones de sección abierta (HEB 120)**. El empalme de la foto pide acceso a las tuercas, y en un tubo cerrado hacen falta chapas roscadas por dentro.
   - Arriba (siempre comprimido): empalme por contacto, a tope, con cubrejuntas de alineación en el alma.
   - Abajo (tracción): cubrejuntas en alas y alma, con todos los bulones accesibles.
   - Costo: unos +0,2 t por puente frente al tubo inferior.
   - Hay que revisar los apoyos de la cinta y las uniones soldadas de diagonales al ala.

## Sin HEB (pedido de Fede, 15 dic): tubo + planchuela superior
Larguero superior igual al inferior (tubo 120×120×6,35) con una planchuela soldada arriba en todo el largo, con dos filetes corridos:

| Larguero superior | I (cm⁴) | W mínimo (cm³) | kg/m | Δ peso por puente |
|---|---|---|---|---|
| HEB 120 | 864 | 144 | 26,7 | — |
| Tubo + planchuela 160×12,7 | 1107 | 126 | 37,8 | +0,46 t |
| Tubo + planchuela 180×9,5 (recomendada) | 1032 | 122 | 35,3 | +0,35 t |
| Tubo + planchuela 200×12,7 | 1175 | 128 | 41,8 | +0,62 t |

- Los nudos superiores pasan a ser tubo–tubo, iguales a los inferiores. No hay ranuras en el ala, ni R-ALA, ni cartelas G8/G9 (hoy son detalles K4 a fatiga).
- La barra del riel y los topes van sobre la planchuela; la garra se engancha bajo los vuelos de 30 mm.
- El empalme es igual en los dos cordones.
- A verificar: flexión local de la planchuela entre las paredes del tubo (107 mm) bajo la rueda; fatiga de los filetes bajo la rueda; W inferior −15 % frente al HEB.
- Alternativa más liviana: el tubo solo, con la barra encima de una pared (el tubo cerrado toma la torsión). Necesita planchuelas laterales aparte para los topes y la garra.

## Para pasar de idea a diseño
Modelo de RISA con la nueva geometría; tabla de normas (empalmes por contacto y abulonados); límite del camión; esquemas 3D HOY / PROPUESTA.
