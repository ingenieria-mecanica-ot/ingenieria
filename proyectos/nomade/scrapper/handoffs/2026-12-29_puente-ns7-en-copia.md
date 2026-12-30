# Puente: planchuelas NS-7 y grabado del nervio BLT, en copia local

29 dic 2026, 21:30 ART, PC LaurusFede. **Nada de esto está en G:.** Copia: `C:\ingenieria\puente-clip-20261229\V_Actual`. Originales apartados en `apartado-antes-ns7`.

## Planchuelas NS7-G6-N (D-130)
- 2 chapas G6 activas en el puente (extremos E y H): 4 planchuelas de 25×6.35×100, 0.123 kg cada una.
- Pieza nueva `10.03.01.02 - NS7-G6-N.SLDPRT`, insertada en `10.03.01 - Medio Scrapper` con 3 relaciones de distancia por pieza contra los planos de la G6: eje a 168 bajo el ala inferior del HEB, canto sobre la cara de la chapa y punta sobre la columna. Sin Fix. Cada configuración (E, H) lleva 2 activas y 2 suprimidas.
- El STEP del paquete tiene el eje a 168.5; se usó 168, como dicen D-130 y el plano.
- Material Plain Carbon Steel; operación «Corte».
- Grabado de 9 mm de alto y 0.5 de profundidad: a 10.4 del canto soldado a la chapa, 24.5 de la punta soldada a la columna y 5.4 del canto libre. GRA-6 pide 1 mm; se usó 0.5 porque así están la G6 y el nervio BLT.
- Luces: 68 al refuerzo 80×80; 43 o más a la chapa G9 (medido por cajas).

## Nervio BLT-G3
Grabado de 11.15 a 9 mm de alto y corrido: queda a 10.9 del larguero y a 23.7 de la placa. A la altura original no entraba con ese margen. Contorno y posición sin cambios.

## Control del puente completo
0 errores; 14169 componentes (14161 más 4 planchuelas activas y 4 suprimidas); 54 choques, los mismos de antes; las planchuelas no chocan con nada. Peso 34363.16 kg antes y 34363.66 después. Los choques se buscaron alrededor de la unión cinta–puente, la brida BLT y las planchuelas.

## Material: solo listado
Se leyeron las 235 piezas de las dos copias. Todas las piezas propias de acero de 10.03 y 10.04 ya tienen Plain Carbon Steel, incluida la arandela AR1 (Ø70×8), que no se tocó. Quedan sin material los 2 caños de los tambores del redler:

| Pieza | Material | Hoy | Con el tubo en acero |
|---|---|---|---|
| `10.06.04.02 - Caño` (tambor de cola) | ninguno | 24.46 kg | 111.1 kg |
| `10.06.05.02 - Caño` (tambor de mando) | ninguno | 24.46 kg | 111.1 kg |

Son 2 sólidos por pieza: tubo (12.75 dm³) y una capa exterior de Ø406.4 a Ø426.4 (11.71 dm³), que parece el recubrimiento. El material va solo en el tubo; en toda la pieza pesaría 190.8 kg. El carro sube 173 kg sobre 9525.9.

## Medición de la tuerca M16 del clip (corrige 2026-12-29_puente-clip-y-nervios-en-copia.md)
- Los «15.6 mm a la estructura de la cinta» no se pudieron reproducir. El valor es **17.6 mm**, en los 20 clips, en diagonal hacia abajo y afuera, de la arandela al labio del ala inferior de la UPN 140.
- +4219, los dos lados: 76.6 del eje del M16 al alma de la UPN, hacia afuera; nada hacia arriba en un cilindro de Ø36.
- −2169, lado +x: placa nodal de la cinta a 22 mm sobre la punta del bulón.

## Falta
1. Autorización de Fede para pasar a G: los 3 archivos de `cad-puente-clip/pase-a-G-ns7-pendiente.csv`.
2. Definir si se carga el acero en el tubo de los 2 caños.
3. Después del pase, rehacer el STEP `10.03.01.03 - BLT - G`: lleva el grabado viejo.
