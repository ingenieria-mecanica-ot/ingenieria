# Puente: planchuelas NS-7 y grabado del nervio BLT, pasados a G:

29 dic 2026, 21:35 ART, PC LaurusFede. Fede autorizó el pase en la tarjeta «Sí, pasarlas a G:» (21:22 ART). Lista con sha1 y MD5: `cad-puente-clip/pasado-a-G-ns7.csv`. Respaldo de los 2 archivos reemplazados y del STEP: `C:\ingenieria\respaldo-G-20261229-antes-ns7`.

**Abierto desde G: en solo lectura:** 14169 componentes, 0 errores, 4 planchuelas, 8 nervios y 20 clips activos, 0 con Fix, nada carga de `C:\ingenieria`, no falta ningún archivo, 34363.66 kg y los mismos 54 choques. STEP de la brida BLT rehecho y releído: 5 sólidos; solo cambia el volumen de los 2 nervios, por el grabado.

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
1. Material de los 2 caños de los tambores del redler: no se cambió. Fede pidió Plain Carbon Steel en todo lo que sea acero (29 dic, 20:43 ART), pero el coordinador pidió esperar su respuesta sobre estos caños. Se probó en la copia: asignar el material solo al cuerpo del tubo por la API no tomó (la masa quedó igual) y se restauraron los archivos originales.
2. Planos y DXF de las piezas que cambiaron: desactualizados, no pedidos.

## STEP del nudo NS-7 para el cálculo
`cad-ns7-planchuelas/NS7a-extremo-E-con-planchuelas.step` (MD5 `341a619207861713c4e7d75d1077bdde`, 7 sólidos), tomado del CAD de G: en solo lectura. Extremo E, el opuesto a los soportes fijos de la cinta; el H es su espejo, salvo los grabados. Recorte: por encima de y = 330 y z entre −10520 y −10215 mm, como el paquete anterior.
- Punta de 25 de cada planchuela: separación 0 contra la cara de la columna, salvo la franja del borde libre (menos de 1 mm), que cae sobre el radio de la esquina del tubo (0.03 mm de separación).
- Canto de 100 contra la G6: separación 0. Las dos planchuelas están enfrentadas, una por cara. Al refuerzo, 68.5 mm.
- Grabado: 24.5 a la columna y 10.4 a la G6. En una planchuela queda hacia arriba y en la otra hacia abajo.
- En G: quedó viejo `Archivos Exportados\STEP\Nudos\NS-7a - Nudo superior de cabecera con refuerzo.STEP` (24 dic 01:56), sin planchuelas. No se tocó.
