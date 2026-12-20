# Control de CAMBIOS-CAD.md (commit 3cc8c21) contra el STEP de la V3 — 20 dic 2026

Estado: **con observaciones**. No pasarlo a SolidWorks hasta resolver 1 a 3. Marco: x a lo largo del riel, y vertical, z transversal (mm).

## Cierra
- Tabla igual al JSON en las 18 piezas; pesos = t·ancho·largo·7,85; chapas 214,2 kg.
- Largo entre extremos 2856,0; chapa de extremo a 0,4 mm del lateral del bloque.
- Garra completa (TT-11, TT-12, TT-13 y TE-01) en x = 780 a 1040: sin choque con los sólidos de la V3 (cajas). El motor es superficie: sin controlar.
- El bloque DRS variante B del CAD trae los 4 agujeros de arriba, Ø14 (taladro de M16), en x = 1112,5 y 1387,5; z = 717,5 y 782,5.

## No cierra
1. **M16 interiores tapados.** Los dos de x = 1112,6 caen debajo del taco de diagonal TT-27 (x 958 a 1198) y de su brida BD-02.
2. **Escalón bajo el taco TT-27.** El inserto empieza en x = 1070, debajo del taco. Arriba hay 6,35 mm de diferencia (y = 144,35 con 1/4" y 150,7 con 1/2").
3. **Taco de columna TT-26 en el aire.** Apoya en y = 150,7 y la chapa de 1/4" queda en 144,35.
4. **Punta sin lugar.** El inserto de 360 centrado en 1250 llega a 1430 y el extremo está en 1428. No hay tramos de punta de TT-18: el central mide 2140 y la tabla dice 2136 en 3 tramos.

## Propuesta (a verificar)
- Inserto TT-18I de x = 950 a 1428 (478 mm): el taco apoya entero sobre 1/2". Lleva los Ø20 de x = 983,1 y 1173,1.
- TT-18 en un solo tramo de 1900 mm, de 1/4".
- TT-26 de 28,6 mm (1 1/8") en lugar de 22,2: compensa los 6,35 mm y la columna no baja.
- TT-27 con 2 agujeros pasantes Ø28 en x = 1112,6; z = 717,5 y 782,5, para llegar con la llave a los M16 sacando la brida BD-02.
- Peso: unos 5 kg más por testera.
