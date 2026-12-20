# Control de CAMBIOS-CAD.md contra el STEP de la V3 — 20 dic 2026

Marco: x a lo largo del riel, y vertical, z transversal (mm). Cotas en el marco del CAD.

## Versión efabfde (vigente): la geometría cierra

- Tabla igual al JSON y pesos = t·ancho·largo·7,85 en todas las piezas; largos de la testera, agujeros de las chapas nuevas
  y largo del bulón de la brida, correctos.
- **Garra nueva contra motor:** libre, 75 mm en x y 11 en z (se leyó la superficie del Lentax).
- **Soporte del motor:** TT-15 queda en 5/8" sin nervios y baja 5,6 mm, porque en la V3 el fondo del Lentax (y = -136,9)
  pisa su cara (-131,3). Los nervios en ±157 de la versión 44f4689 quedaban fuera de las chapas de 240.
  Alternativa controlada, si se quiere más rígido: 2 nervios de 1/4" x 75 debajo del asiento, en x = 1250 ± 110, con TT-23
  75 mm más larga; libre contra el carro y el puente.

## Carro V3 completo contra el puente: libre

Barrido a lo largo de las posiciones de RISA (-9063 a 7013), Tensores y Pistones, contra el STEP `10.03 - Scrapper` del
19 dic 22:20. Con cajas aparecían la cartela y los laterales del cabezal de mando del redler (10.06.02.01, .02 y .08);
con su contorno real no cortan ninguna pieza del puente. Garra y rueda solo pisan la caja del riel y del HEB120, como
corresponde. Los bulones M12 del riel quedan 16 mm por debajo de la caja del bloque DRS.

**Regulación del redler contra el puente: libre.** Girando el redler sobre el pivote (z 750, y 800) desde la posición de la
V3, no toca el puente entre -20° y +20°. Cada 2° la punta se mueve unos 90 mm en altura. Recién a -25° (punta 811 mm más
abajo) la cartela del cabezal de mando toca el riel. Control positivo: con -30° y más, y con +60°, detecta contactos.

**Regulación del redler contra el propio carro: libre entre -15° y +15°**, igual en Tensores y Pistones. A -20° la cartela
del cabezal de mando (10.06.02.08) toca la testera; a +20° la tolva del redler toca la tolva de descarga (TV3). No hay
contactos previos a 0°. Es con la testera y la tolva de la V3: la testera nueva es más corta y la tolva, más fina.
No incluye enganches, pernos, tensores ni cilindros: la carrera de esas piezas es la que fija la regulación real.

**Sin controlar:** la pila y los testeros del puente, que no se identificaron en el STEP.

## Contrapeso 200 mm más atrás: entra

El canasto cuelga entre 1110 y 1890 mm del eje del puente. Entre 860 y 2300 mm no hay ningún sólido del puente en el
recorrido de ±9715 mm (control positivo: 903 cajas entre 600 y 860). El primer obstáculo está a 10 329 mm del centro.
Moverlo a 2090 no toca nada.

**Sin controlar:** los testeros del puente, si no están en el STEP `10.03 - Scrapper` del 19 dic 22:20, la pila, y las
barras que sostienen el canasto, que se alargan 200 mm y hay que verificar con RISA.

## Sigue abierto

9 piezas con espesor «a verificar» y la sección 3 (eje estriado, contrapeso, enganches, cartelas de esquina y pivote).
