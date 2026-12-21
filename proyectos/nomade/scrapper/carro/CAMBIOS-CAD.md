# Cambios para el CAD del carro (sobre la V4 del 21 dic)

Base: ensambles `10.04 - Carro Redler - Tensores 2` y `Pistones 2` (STEP del 21 dic, 16:20). Este archivo dice **qué** cambia; el **cómo** lo decide el chat de SolidWorks con sus reglas.

**Regla de posición (normas §8.6):** toda cota de este archivo se mide desde una cara o un borde de una pieza vecina, o desde el eje de un agujero o un perno. Ninguna cota está en coordenadas del ensamble. Cada pieza se relaciona (mates) con esas caras, no con el origen.

**Códigos:** los de la V4 (los grabados quedan como están). Las piezas nuevas llevan el siguiente número libre de su familia.

**Estado:** dimensionamiento con RISA V14 (20 dic). Falta la memoria de cálculo y la revisión independiente antes de fabricar.

---

## 1. Nudo inferior (pivote del redler y diagonal 50×50), las dos opciones

Cálculo: `placa_nudo_inferior.py` con RISA V14. La PL 1″ **no hace falta**: con PL ⅝″ el uso máximo es 0,72 (filetes de la base, pistón, III-5a). Con PL ½″ no verifica (1,06 en la base, pistón).

### 1.1 Sale
- **EN1** (PL 22,2 que pasa por dentro del larguero y de la columna). Con ella salen las ranuras de 22,2 + 1 en el larguero y en la columna: los dos tubos quedan enteros.
- **EP1** (barra 40 × 40 × 110 en el eje del perno pivote): el perno pivote es redondo, Ø40 (ver 1.4).

### 1.2 Entra: oreja del pivote, PL ⅝″ (15,9) F-24, 4,4 kg (hoy 15,7)
- **Apoyo:** parada sobre la cara superior del larguero transversal 80×80 (el que une las dos columnas), centrada en su ancho (32,05 mm a cada cara lateral del tubo).
- **Extremo exterior:** a ras de la cara del extremo del larguero (la que queda a ras de la cara exterior de la columna).
- **Ojo:** agujero Ø40,5 con centro a 40 de la cara del extremo del larguero y a 60 sobre su cara superior. Lóbulo R50 concéntrico (sobresale 10 mm de la cara del extremo; queda 10 mm sobre la cara superior del tubo).
- **Contorno** (medido desde la arista entre la cara del extremo y la cara superior del larguero; z′ hacia adentro del carro, y′ hacia arriba):
  1. Base recta sobre el tubo, de z′ 0 a 330.
  2. Borde interior recto de (330; 0) a (285; 80).
  3. Recta de (285; 80) a (253; 131): borde paralelo a la diagonal, 30 mm por fuera de su cara superior.
  4. Recta tangente al lóbulo R50 del ojo.
- **Soldadura:** filete z6 a los dos lados, en todo el largo de la base (330). Rincón real y accesible: no hay ranuras ni chapas embutidas.

### 1.3 Rigidizadores del ojo: 2 × PL ⅜″ (9,5), piezas nuevas
- Uno a cada lado de la oreja, perpendiculares a ella, con el plano medio en el eje del ojo (a 40 de la cara del extremo del larguero).
- Ancho: de la cara de la oreja hasta la cara lateral del tubo (32,05). Alto: 50 sobre la cara superior del tubo, chaflán 10 × 10 en el rincón con la oreja.
- Apoyan sobre las dos almas del larguero: llevan la flexión de la oreja fuera de su plano a las almas, no a la cara superior.
- Filete z5 a los dos lados, contra la oreja y contra el tubo.

### 1.4 Diagonal 50×50 a la oreja
- Ranura en el extremo del tubo: ancho 15,9 + 2 = **17,9** (1 mm por lado), largo **100**, centrada en el tubo y en el plano de la oreja.
- El extremo del tubo queda a 151,5 del cruce de ejes larguero–columna (posición actual, sin cambio) y a ≥ 20 de la cara superior del larguero.
- Filete z5 en los 4 bordes de la ranura (2 por cara de la oreja), 100 de largo.
- **Fondo de la ranura:** termina en la oreja (el fondo apoya en el borde de la oreja con 1 mm de luz). La ranura nunca sigue más allá de la chapa.

### 1.5 Horquilla del lado del redler y perno a doble corte (plano `nudo_inferior_horquilla`)
- **Rama exterior:** la placa de enganche EN2 (PL 1″, 4 M20 10.9 al anclaje del redler), con lóbulo R50 concéntrico al ojo.
- **Rama interior:** PL 1″ nueva, paralela a EN2, del lado del redler; lóbulo R50 concéntrico al ojo, 100 de ancho, hasta el separador.
- **Separador PL ¾″ × 150** entre las dos ramas, centrado en el ojo, 1 mm (laina) debajo del canto inferior de la placa ⅝″ del redler: hace de tope inferior. Filete z8 a las dos ramas. Queda 10 mm sobre el lóbulo de la lengua.
- **Tope superior PL ¾″** sobre EN2, 1 mm (laina) sobre el canto superior de la placa ⅝″.
- La lengua ⅝″ de la estructura (1.2) entra entre las ramas con 1,6 mm por lado. Queda 3,4 mm corrida del plano de la estructura: se declara.
- Perno Ø40 a doble corte: cabeza del lado de la rama interior; arandela y tuerca con contratuerca del lado de EN2.
- Los topes EN3 de 1.7 quedan reemplazados por el separador y el tope superior.

### 1.6 Unión larguero–columna
- Con la oreja afuera, el larguero apoya sobre la columna sin ranuras: filete z6 todo alrededor, como los demás nudos 80×80.

### 1.7 Topes del agarre inferior (EN3): reemplazados por 1.5
- 2 topes PL ¾″ (19,1) × 150, soldados a la **placa de enganche EN2** (cara del lado del redler), no a la oreja.
- Cada uno apoya, con laina de 1 mm, contra un canto de la placa ⅝″ del fabricante. Van en dos cantos opuestos, centrados en el largo de cada canto.
- Filete z8 a los dos lados, 150 de largo.

---

## 2. Cartelas de esquina larguero–columna (solo opción tensores)

- **Sale G4** en las esquinas de la columna: está afuera de la columna y no toma el nudo.
- **Entra** una cartela PL 5/16″ (7,9), triángulo de catetos 130 × 200, en cada esquina interior larguero–columna de los dos pórticos de la torre:
  - Cateto de 130 contra la cara inferior del larguero, desde la cara interior de la columna hacia el centro del carro.
  - Cateto de 200 contra la cara interior de la columna, desde la cara inferior del larguero hacia abajo.
  - Centrada en el ancho de los tubos (plano medio de los dos tubos). Chaflán 15 × 15 en el vértice del rincón, para que pase el cordón larguero–columna.
  - Filete z5 a los dos lados en los dos catetos. Sin ranuras en los tubos.
- En la opción pistón no van (el larguero llega a 0,58).

## 3. Ranuras de las diagonales en las cartelas (G1 y demás), las dos opciones

- Ancho de ranura = espesor de la cartela + 2 (1 mm por lado).
- Largo de ranura = largo de solape con la cartela. El fondo de la ranura queda a 1 mm del borde de la cartela: la ranura termina donde termina la chapa.
- El eje de la diagonal pasa por el cruce de ejes de las barras del nudo. La cartela se ubica desde las caras de los tubos que toca, no desde el origen.

## 4. Soporte del motor (TT12 base, TT8 asiento): nervios nuevos

- **2 nervios PL ⅜″ (9,5) por soporte, debajo del asiento TT8** (el Lentax ocupa el espacio de arriba; abajo está libre).
- Cara exterior de cada nervio a ras de cada canto lateral de TT8 (los dos cantos de 320).
- Triángulo: cateto horizontal 280 contra la cara inferior de TT8, desde la cara exterior de TT12 hacia afuera (deja 40 libres al borde del asiento). Cateto vertical 200 contra la cara exterior de TT12, desde la cara inferior de TT8 hacia abajo.
- Chaflán 20 × 20 en el rincón TT8–TT12 para el cordón de esas dos chapas.
- Filete z5 a los dos lados en los dos catetos.
- Controlar interferencia con la garra (TT5, TT6) y con el bloque DRS al armar.

## 5. Eje estriado Lentax ↔ DRS

- Insertar el eje de Demag `DRS_200_Shaft_F.SLDPRT` (Fabricante, archivo de Fede del 21 dic) en cada bloque DRS motriz:
  - Coaxial con el eje de la rueda del bloque.
  - Extremo estriado dentro del cubo del DRS, con el resalto del eje contra la cara del cubo.
- El Lentax F2T3 de eje hueco va montado sobre el otro extremo del eje, coaxial, con su brida contra la cara de TT8 según su catálogo.
- Pendiente de proveedor: designación del estriado, ajuste y material (pedir a Schoss).

## 6. Testera (sin cambios de diseño respecto de la V4)

Tabla de referencia con los códigos de la V4:

| V4 | Pieza | t (mm) | Estado |
|---|---|---|---|
| TT11 | Ala superior ¼″, tramo central | 6,35 | verifica V14 (0,87) |
| TT2 | Inserto ½″ de punta, a tope con TT11 | 12,7 | verifica V14 (0,93) |
| TT13, TT14 | Almas | 4,8 | — |
| TT1 | Ala inferior entre bloques | 4,8 | — |
| TT3 | Diafragmas y nervios internos | 4,8 | — |
| TT4 | Chapa de extremo | 9,5 | verifica V14 (0,39) |
| TT9, TT10 | Laterales del bloque | 15,9 / 12,7 | — |
| BC-UT | Taco de columna | 28,6 | verifica V14 |
| BD-UT | Taco de diagonal | 22,2 | verifica V14 |
| TT5, TT6, TT7 | Garra: placa, labio, suplemento | 15,9 / 15,9 / 6,0 | verifica V14 (0,05) |
| TT12 | Soporte motor, base | 12,8 | verifica (0,98) |
| TT8 | Soporte motor, asiento | 15,9 | + nervios (punto 4) |

## 7. Tolva (10.04.01.07): sin cambios respecto de la V4

## 8. Regulación de la punta

- Agarre superior concéntrico (D-CR9): sin cambios respecto del archivo `CAMBIO-AGARRE-SUPERIOR.md`.
- Opción pistón: el cilindro se está cotizando (ALECAR CD 6020). **No se cambian todavía** los pernos ni las horquillas del cilindro hasta cerrar el modelo.
