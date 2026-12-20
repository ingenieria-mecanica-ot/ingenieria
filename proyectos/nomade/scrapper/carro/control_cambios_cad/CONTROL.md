# Control de CAMBIOS-CAD.md contra el STEP de la V3 — 20 dic 2026

Marco: x a lo largo del riel, y vertical, z transversal (mm). Cotas en el marco del CAD.

## Versión 9846133 (vigente)

**Geometría: cierra.** Quedaron resueltas las 4 observaciones de la versión 3cc8c21 (M16 interiores tapados, escalón de
6,35 bajo los tacos, taco de columna en el aire y tramos de punta sin lugar).

- Tabla igual al JSON en las 18 piezas; chapas 219,3 kg; testera z = +750, 458 kg.
- Tramo central de 1900 + 2 insertos de 478 = 2856, el largo entre chapas de extremo.
- Garra completa en x = 780 a 1040 sin choque con los sólidos de la V3 (cajas). El motor es superficie: sin controlar.

**Falta agregar al archivo:**

1. Agujeros de las chapas nuevas, por testera y simétricos en ±x; z respecto del eje de la testera (750):
   - TT-18: 4 Ø20 en x = 537,5 y 687,5; z = ±45 (paso de los M16 del taco de columna).
   - TT-18I: 4 Ø20 en x = 983,1 y 1173,1; z = ±45 (M16 del taco de diagonal) y 4 pasantes para los M16 del
     bloque en x = 1112,5 y 1387,5; z = ±32,5.
   - TT-27: 2 Ø28 en x = 1112,5; z = ±32,5.
2. Largo máximo del M16 de la brida de diagonal: el perno de la garra TE-01 (Ø33,7) queda en x = 980, y = 110,7, y llega
   a y = 127,6, debajo del bulón de x = 983,1. Desde la cara de arriba de la brida (y = 188,8) hay 61 mm. Con M16 x 45 la
   punta queda en y = 144. No pasar de 55 mm. Los bulones no están modelados en la V3.

**Sigue abierto:** 9 piezas con espesor «a verificar», y la sección 3 (eje estriado, contrapeso, enganches, cartelas de
esquina y nudo del pivote).
