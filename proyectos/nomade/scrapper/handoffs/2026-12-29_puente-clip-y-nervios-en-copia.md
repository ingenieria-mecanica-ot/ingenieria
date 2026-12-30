# Puente: clip de la cinta y nervios de la brida BLT, en copia local

Estado al 29 dic 2026, 19:05 ART. **Nada del puente ni de las chavetas pasó a G:.** El trabajo queda guardado y SolidWorks cerrado. No está terminado: ver «Falta».

**Copia de trabajo (PC LaurusFede):** `C:\ingenieria\puente-clip-20261229\V_Actual`, con todas las referencias apuntando a la copia. Paquetes de entrada en `C:\ingenieria\puente-clip-20261229\paq`.

## Hecho en la copia
### Unión cinta–puente, configuración «Movil» (20 apoyos)
| Pieza | Antes | Ahora |
|---|---|---|
| Asiento AHM | 150×200×6.35 con Ø22 | 150×200×12.7, sin agujero |
| Poste CUCM | 197.3 | 190.95 |
| AHG, AHS y M20×70 | puestos | suprimidos (no se borró nada) |
| Clip VA 105/36/13 | no estaba | 1 por apoyo, con relaciones, sin Fix, 0.735 kg de catálogo |

- Cotas maestras que cambiaron en «Movil»: D22 de 12.7 a 19.05 (con su ecuación) y D38 de 6.35 a 12.7 del croquis `Union`.
- Clip nuevo: `Comerciales\Clips\Clip VA 105-36-13.SLDPRT`, sin vínculo externo. Frente de la base a 67 de la chapa vertical, fondo a 12.5 del borde del asiento, centrado en los 200.
- La cara de arriba del asiento no se movió: 243.65. La cara de arriba de la chapa AHC queda a 1225.00 en los 22 apoyos, igual que la cara inferior de la UPN.
- «Fijo»: quedó sin errores y con las mismas cotas en asiento y poste. Falta compararlo pieza por pieza contra el original de G:.
- Interferencia de la goma con la UPN: 49.7 mm³ y 0.45 mm de alto. Es la esperada por el paquete (menos de 1).

### Nervios BLT-G3 (unión UA-5)
- Pieza nueva `BLT - G - G3.SLDPRT`: F-24, 12.7, 60 contra la placa, 120 contra el larguero, punta de 20, recorte 15×15, grabado BLTG-G3, 0.40 kg. 8 piezas, 2 por brida.
- La punta de 20 es paralela al larguero y sale de la placa, en el extremo del lado de 60, como en el plano y el STEP del paquete. El texto del pedido la ponía en el lado de 120.
- Contorno agregado a los croquis maestros `Union Izquierda - G1`, `Union Izquierda - G2` y `Union Derecha - G1`, con variables LargoG3, AltoG3, PuntaG3, ChaflanG3 y EspG3.
- Posición en el puente: coincide con `UA5-brida-BLT-con-nervios.step`.
- Del nervio al borde de la placa quedan 30 en el del costado y 5 en el inferior.

## Medido en el puente de la copia
- 0 errores después de regenerar todo; 20 clips, 20 asientos AHM, 20 postes CUCM, 8 nervios.
- Nervios: sin choques. Del nervio a la cabeza del bulón M20, 21.8 como mínimo; a la arandela, 19.9; al eje del bulón, 39.9.
- Tuerca M16 del clip: 17.6 en diagonal a la UPN de la cinta en los 20 clips (corregido; antes decía 15.6, ver `2026-12-29_puente-ns7-en-copia.md`). En −4219, 94.7 a la diagonal del conjunto de retorno; en +4219 no hay diagonal a menos de 90.

## Choque abierto
**Los 4 clips de +6269 y +8319 (los dos lados) pisan el soporte del rodillo de retorno de la cinta:** 183.7 mm³ cada uno, en una franja de 2.0 × 2.7 × 60 mm sobre la tapa del clip. Ahí la tuerca M16 queda a 11.4 del soporte. El paquete ya prevé correr esos soportes (+6269, 145 hacia el motriz; +8319, 129 hacia el tensor), pero falta el OK de Fede. No se tocaron.

## Falta
1. Comparar «Fijo» contra el original.
2. STEP de `UCP - Movil`, `UCP - Fijo`, `Union Cinta Puente` y `UA-5 - Brida lateral a testera BLT`, con MD5.
3. Pasar a G:, con respaldo y solo con el puente cerrado en la DESKTOP. Archivos: `10.03.01.05 - Apoyos cinta.SLDASM`, `10.03.01.05.01 - Apoyo Horizontal.SLDPRT`, `10.03.01.05.02 - Columna 80x80x6.35.SLDPRT`, `10.03.01.03 - BLT - G.SLDASM`, los dos nuevos, y los conjuntos de arriba regenerados.
4. Chavetas y chaveteros de la testera del carro: **no empezado.** El detalle corregido (chavetas 22×14×60 y 14×9×107) todavía no está en `claude/project-thread-hy9xd7`, donde `piezas.csv` sigue con 56 y 75.
