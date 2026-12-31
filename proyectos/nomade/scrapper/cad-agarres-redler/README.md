# Agarres del redler (D-CR61) en el CAD del carro

Estado: **en G: desde el 30 dic 2026** (respaldo de lo anterior: `C:\ingenieria\respaldo-G-20261230-antes-agarres`). Paquete: `cad-cambios-pistones/CAMBIOS-CAD.md`, secciones 3 y 4 (rama `claude/project-thread-yvcnnf`).

## Definido por el cálculo del carro
- Salen los topes EN6 del agarre superior, en los dos lados.
- Luz de 4.85 mm a la placa de anclaje: alcanza.
- EN7 en 15.88 mm F-36. Se acepta el roce del perno superior con el ojo (36 a 43 mm³) por la inclinación de la rótula.

## Control
0 errores y 0 choques, salvo el roce aceptado, en 539 y 639 mm. Peso por lado: inferior 11.2 → 25.3 kg, superior 18.1 → 14.3 kg. Carro completo, 9549.2 kg en el modelo.

## Control en G:
Carro: 0 errores, 9549.2 kg. Puente en solo lectura: 0 errores, carga el carro de G: con los agarres nuevos. El código 2 al abrir el carro (archivo no encontrado) ya estaba antes del cambio: viene de los soportes SKF importados de un DXF.

## Códigos grabados
EN2, EN2-I, EN7 y EN20 en 12 mm; EN18 en 8 mm; profundidad 1 mm. EN19 y EN21 sin código: las dos caras quedan tapadas. EN18 se ve en un lado del carro; en el otro mira al ojo del cilindro, a 4.1 mm. Lugar elegido con `scripts/libre.py`.

## Desactualizado en G:
`Archivos Exportados/STEP/_partes`: trozos de los STEP anteriores.

## Sin revisar
EN1 se comparó en espesor, no en contorno. EN11, EN13, travesaño y secciones 1, 2, 5 y 6 del paquete: no se tocaron.

## Luces medidas (mm, cilindros de 539 a 639)
| Luz | Paquete | 539 | 639 |
|---|---|---|---|
| Rama interior – anclaje | 5.3 | 4.85 | 4.85 |
| Suplemento – anclaje | 5.7 | 4.85 | 4.85 |
| Suplemento – EN1 | 10 | 11.03 | 29.58 |
| Rama interior – diagonal 50×50 | 12.7 | 12.97 | 20.93 |
| Suplemento superior – ojo del cilindro | 4 | 3.94 | no medida |
| Suplemento superior – anclaje | 4 | 4.23 | no medida |
| Ojo – EN7 / ojo – rama superior | 1.9 | 1.43 / 1.75 | no medida |

## Archivos pasados a G: (`10.04-Carro Redler/V_Actual/`)
- Nuevos: `10.04.05.01 - EN20.SLDPRT` (rama interior), `10.04.05.01 - EN21.SLDPRT` (suplemento).
- Reemplazados: `10.04 - Carro Redler.SLDASM`; `10.04.05.01 - Enganche inferior.SLDASM`, `EN2`, `EP1`; `10.04.05.02 - Enganche superior.SLDASM`, `EN7`, `EN18`, `EN19`, `EP2`.
- Salen: `10.04.05.01 - EN5.SLDPRT`, `10.04.05.01 - EN6.SLDPRT`, `10.04.05.01 - EN16.SLDPRT`.

STEP del carro (`step/`), AP214, con los cilindros a 539 y 639 mm. Para rearmarlos: `cat archivo.STEP.xz.* > archivo.STEP.xz` y descomprimir. MD5 en `step/MD5.txt`.
