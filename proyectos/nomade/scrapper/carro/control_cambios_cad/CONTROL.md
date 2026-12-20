# Control de CAMBIOS-CAD.md contra el STEP de la V3 — 20 dic 2026

Marco: x a lo largo del riel, y vertical, z transversal (mm). Cotas en el marco del CAD.

## Versión 44f4689 (vigente)

**Cierra:** tabla igual al JSON en las 18 piezas, largos de la testera, agujeros de las chapas nuevas y largo del bulón
de la brida. Testera z = +750, 460 kg.

**La garra nueva no toca el motor.** Se leyó la superficie del Lentax (antes sin controlar): faltan 75 mm en x y 11 en z
entre la garra (x 780 a 1040) y la caja del motor (x 1115 a 1404).

**No cierra: nervios TT-30 del soporte del motor en ±157.**
- En la V3, TT-15 y TT-23 miden 240 a lo largo del riel (x 1130 a 1370) y los 320 de TT-15 van hacia afuera. Un nervio
  en ±157 queda fuera de las dos chapas.
- Si TT-23 se ensancha a 320, pisa los pernos TE-03 del bloque (x = 1112,5 y 1387,5; y = 75; Ø35; salen hasta z = 847).
- En los bordes reales (±117) y por arriba, los nervios chocan con la caja del motor, que ocupa ±135.

**Propuesta (a verificar): nervios por debajo del asiento.**
- 2 nervios de 1/4" x 75, en x = 1250 ± 110, debajo de TT-15.
- TT-23 75 mm más larga hacia abajo (hasta y = -222), mismo ancho 240.
- Libre contra el carro y contra el puente en todo el recorrido (cajas de los sólidos, hasta 10 500 mm del centro).
- Con la estimación de `soporte_motor.py` y el ancho real de 240: 60 MPa, uso 0,26 (TT-15 de 3/8").

**Asiento del motor:** en la V3 el fondo del Lentax está en y = -136,9 y la cara de TT-15 en -131,3: se pisan 5,6 mm.
Al rehacer el soporte, bajar el asiento esa medida.

## Contrapeso 200 mm más atrás: entra

El canasto cuelga entre 1110 y 1890 mm del eje del puente. Entre 860 y 2300 mm no hay ningún sólido del puente en el
recorrido de ±9715 mm (control positivo: 903 cajas entre 600 y 860). El primer obstáculo está a 10 329 mm del centro.
Moverlo a 2090 no toca nada.

**Sin controlar:** los testeros del puente, si no están en el STEP `10.03 - Scrapper` del 19 dic 22:20, la pila, y las
barras que sostienen el canasto, que se alargan 200 mm y hay que verificar con RISA.

## Sigue abierto

9 piezas con espesor «a verificar» y la sección 3 (eje estriado, contrapeso, enganches, cartelas de esquina y pivote).
