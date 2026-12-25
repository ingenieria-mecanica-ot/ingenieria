# Cambios para el CAD del carro (sobre la V4 del 21 dic)

Base: ensambles `10.04 - Carro Redler - Tensores 2` y `Pistones 2` (STEP del 21 dic, 16:20). Este archivo dice **qué** cambia; el **cómo** lo decide el chat de SolidWorks con sus reglas.

**Regla de posición (normas §8.6):** toda cota de este archivo se mide desde una cara o un borde de una pieza vecina, o desde el eje de un agujero o un perno. Ninguna cota está en coordenadas del ensamble. Cada pieza se relaciona (mates) con esas caras, no con el origen.

**Códigos:** los de la V4 (los grabados quedan como están). Las piezas nuevas llevan el siguiente número libre de su familia.

**Estado:** dimensionamiento con RISA V14 (20 dic). Falta la memoria de cálculo y la revisión independiente antes de fabricar.

---

## 1. Nudo inferior (pivote del redler y diagonal 50×50), las dos opciones

Cálculo: `placa_nudo_inferior.py` con RISA V14. La PL 1″ **no hace falta**: con PL ⅝″ el ojo y el anillo verifican. La placa pasante tiene más largo de soldadura que la oreja sobre el larguero (uso 0,72 en la base): su verificación propia queda pendiente.

### 1.1 Sale
- **EN1** (PL 22,2 pasante). La reemplaza la placa ⅝″ de 1.2, con el mismo concepto que en el puente.
- **EP1** (barra 40 × 40 × 110 en el eje del perno pivote): el perno pivote es redondo, Ø40 (ver 1.5).

### 1.2 Entra: placa pasante del pivote, PL ⅝″ (15,9) F-24 (plano `nudo_inferior_horquilla`, vista B)
- Mismo plano medio que EN1 (plano de la estructura). Pasa por dentro del larguero transversal 80×80 y de la columna 80×80.
- **Referencia de las cotas:** arista entre la cara superior del larguero y la cara exterior de la columna (la del extremo del larguero). h hacia arriba, e hacia afuera del carro (negativo = hacia adentro).
- **Contorno** (vértices en orden, h ; e en mm):
  1. (−280 ; −80): abajo, a ras de la cara interior de la columna.
  2. (+80 ; −297): borde recto, sigue la diagonal 50×50 por debajo.
  3. (+132 ; −258): toma de la diagonal.
  4. (+110 ; −47): arranque del lóbulo.
  5. Lóbulo R50 concéntrico al ojo, y recta tangente hasta (+4 ; +34).
  6. Borde exterior recto, 34 por fuera de la cara exterior de la columna, hasta (−265 ; +34).
  7. Radio R15 hasta (−280 ; +15), y base recta hasta el vértice 1.
- **Ojo:** agujero Ø40,5 con centro en (h +60 ; e −40): 60 sobre la cara superior del larguero, en el eje de la columna.
- **Ranuras de 17,9 (15,9 + 1 mm por lado):**
  - Larguero, cara superior: desde su extremo hasta 249 hacia adentro.
  - Larguero, cara inferior: desde su extremo hasta 201 hacia adentro.
  - Columna, caras interior y exterior: desde la cara inferior del larguero hasta 200 hacia abajo.
  - Cada ranura termina 1 mm después del borde de la placa, nunca más allá.
- **Soldadura:** filete z6 de la placa a cada cara ranurada, a los dos lados de la placa (plano, vista A).

### 1.3 Rigidizadores del ojo: no van
- La placa pasante toma la flexión fuera de su plano a través de las cuatro caras ranuradas. Los rigidizadores ⅜″ de la versión anterior salen.

### 1.4 Diagonal 50×50 a la placa pasante
- Ranura en el extremo del tubo: ancho 15,9 + 2 = **17,9** (1 mm por lado), largo **100**, centrada en el tubo y en el plano de la placa.
- El extremo del tubo queda en su posición actual (sin cambio), a ≥ 20 de la cara superior del larguero.
- Filete z5 en los 4 bordes de la ranura (2 por cara de la placa), 100 de largo.
- **Fondo de la ranura:** termina en la placa (el fondo apoya en el borde de la placa con 1 mm de luz). La ranura nunca sigue más allá de la chapa.

### 1.5 Horquilla del lado del redler y perno a doble corte (plano `nudo_inferior_horquilla`)
- **Rama exterior:** la placa de enganche EN2 (PL 1″, 4 M20 10.9 al anclaje del redler), con lóbulo R50 concéntrico al ojo.
- **Rama interior:** PL 1″ nueva, paralela a EN2, del lado del redler; lóbulo R50 concéntrico al ojo, 100 de ancho, hasta el separador.
- **Separador PL ¾″ × 150** entre las dos ramas, centrado en el ojo, 1 mm (laina) debajo del canto inferior de la placa ⅝″ del redler: hace de tope inferior. Filete z8 a las dos ramas. Queda 10 mm sobre el lóbulo de la lengua.
- **Tope superior PL ¾″** sobre EN2, 1 mm (laina) sobre el canto superior de la placa ⅝″.
- La placa pasante ⅝″ de la estructura (1.2) entra entre las ramas con 1,6 mm por lado. Queda 3,4 mm corrida del plano de la estructura: se declara.
- Perno Ø40 a doble corte: cabeza del lado de la rama interior; arandela y tuerca con contratuerca del lado de EN2.
- Los topes EN3 de 1.7 quedan reemplazados por el separador y el tope superior.

### 1.6 Unión larguero–columna
- Como en la V4: el larguero apoya sobre la columna, filete z6 todo alrededor. La placa pasante cruza los dos tubos.

### 1.7 Topes del agarre inferior (EN3): salen
- Los reemplazan el separador y el tope superior de 1.5.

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

### 8.1 Nudo superior: horquilla del lado del redler (plano `nudo_superior_horquilla`, vista C)
Reemplaza la lengua EN13 colgada entre EN8 y EN15 (D-CR9): era débil, dos filetes en 40 mm. Mismo concepto que el nudo inferior (1.5).
- **Rama exterior:** EN8 (PL 1″, 4 M20 10.9 al anclaje superior del redler), con lóbulo R50 concéntrico al ojo.
- **Rama interior:** PL 1″ nueva, paralela a EN8, del lado del redler, con lóbulo R50 concéntrico. Luz entre ramas 25,4.
- **Separador PL 1″ × 100** entre las dos ramas, 1 mm (laina) debajo del canto inferior de la placa ⅝″ del anclaje superior: hace de tope. Filete z8 a las dos ramas.
- **Tope PL ¾″** sobre EN8, 1 mm sobre el canto superior de la placa ⅝″.
- Entre las ramas entra el ojo del tensor o la rótula ER05 del cilindro (ancho 22; arandelas de 1,7 por lado). Perno a doble corte.
- Salen EN13 (lengua) y EN15.
- **Lado torre:** la oreja de la torre pasa a PL 1″ pasante por el tubo 50×50, ranura 27,4 (25,4 + 1 por lado), filete z6 a las caras ranuradas. Toma la horquilla del tensor o el montaje H del cilindro.
- Las posiciones del ojo no cambian respecto de D-CR9 (`CAMBIO-AGARRE-SUPERIOR.md`).
- Opción pistón: el cilindro se está cotizando (ALECAR CD 6020). **No se cambian todavía** los pernos ni las horquillas del cilindro hasta cerrar el modelo.
