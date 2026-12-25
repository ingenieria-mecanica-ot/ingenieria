# Handoff, 24 dic 2026: verificación del puente y del carro del redler

## Hecho
- **STEP nuevos** (puente, nudos, carro V8 Pistones) comparados con la geometría de cada memoria.
- **Puente** (terminado, D-140): 20 memorias a resistencia y fatiga; los M20 citan ISO 7412/7414/7416. En Drive, `Memorias de Cálculo\Nudos`, `Uniones` y `Estructura`.
- **Carro del redler V8** (RISA V15 Pistones, D-CR18): 21 memorias, 17 nudos NC, 3 bridas UC y barras, en `memorias/carro/salida/`.
- **Planos** en `planos/nervios/` (PDF A3, DXF 1:1 y STEP): SCR-NR-01 nervio de la brida BLT, 02 nervio de la chapa G6 de NS-7, 03 pivote del redler, 04 cartela G6 del carro, 05 asiento de la cinta.

## A confirmar por el responsable
| Tema | Registro |
|---|---|
| Pivote del redler: EN1 y EN2 de 25,4 mm F-36 y pasador Ø50 soldado a EN2 | D-CR19 |
| Cartela G6 del carro de 9,53 mm | D-CR20 |
| Asiento de M646 y M647 de la cinta de 12,7 mm | D-138 |
| Excentricidades del soporte del pistón según el CAD | D-CR21 |
| Supuestos del carro (filetes, clase de bulones, pasadores) | S-CR20 a S-CR25 |
| 44 kN en las llaves de la unión central del puente | tarjeta en el hilo |

## Pendiente
1. Actualizar el CAD con los 5 planos; con el STEP nuevo de la brida BLT se recalcula UA-5 con las medidas definitivas.
2. Chapa G1 de NS-10: control por FEA (D-134), en el hilo de IDEA y Code_Aster.
3. Variante Tensores del carro: sin calcular.
4. Cinta: faltan en el CAD los agujeros de los 2 apoyos fijos.
5. M20×45 y M20×50: fuera de la tabla de ISO 7412, se piden especiales.
6. Chapa del redler (Tercero) en el pivote: recibe hasta 78 kN de tracción y 68 kN de corte por bulón; sin verificar. Pasar las fuerzas al Tercero.
7. Pasador del pivote: certificado con Fy 225 y Fu 360 MPa como mínimo, soldable (S-CR24).

Larguero M16 con la ranura de 26 mm, sin contar la placa EN1 que la rellena: le queda 0,77 del módulo, uso cercano a 0,85 (0,65 en la memoria de barras). Es un control de orden de magnitud, no está en la memoria.

## Cómo se regenera
`memorias/carro/lib/memorias.py [NC-xx]`, `memorias_uc.py [UC-xx]`, `planos/nervios/planos.py`. Las vistas del pivote salen de `vista_pivote.py` con la región del STEP V8.

## Actualización del 25 dic
- Regla nueva D-141: los cambios se proponen al final de cada memoria, con alternativas, sin tarjetas. El cuerpo verifica el CAD vigente.
- NC-12, NC-14 y NC-17 pasan a Rev. 1; la unión cinta–puente, a Rev. 7 (se genera en `rev-6/build.py`, con `propuestas.py`).
- Alternativas: `memorias/carro/lib/alternativas.py`, resultado en `datos/alternativas.json`.
- El espesor de G6 vuelve a 6,35 mm en `datos/uniones.json`, que es el del CAD.
- El pivote del CAD da 2,79 en EN1 y 5,43 en EN2, con el ancho y la torsión que corresponden; reemplazan a 2,36 y «1,8 o más».
- Revisión independiente de las cuatro hecha y corregida. Pivote: la alternativa A tiene poco margen (0,96; el recálculo independiente da 0,99); la B, 0,81. En F-24 de 38,1 mm EN1 no entra entre los tubos.
- El pasador Ø40, EN3 y el taco del CAD quedan declarados sin verificar en NC-14.
- **Unión cinta–puente Rev. 7: no emitida.** La grapa de los deslizantes se reemplaza por un clip soldable (D-UC2, rama claude/project-thread-hl8v0i), así que esa memoria hay que rehacerla con el clip. Dos datos a resolver ahí: el agujero del asiento está en x = 70 en el STEP del 24 dic (brazo de 30 mm a la cara del poste, no 28), y el hilo de la unión calcula el momento por equilibrio (1,86 con la grapa contra 2,51 con el brazo hasta el bulón). Con los dos caminos, 6,35 mm no verifica y 12,7 mm sí.
