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

## Cómo se regenera
`memorias/carro/lib/memorias.py [NC-xx]`, `memorias_uc.py [UC-xx]`, `planos/nervios/planos.py`. Las vistas del pivote salen de `vista_pivote.py` con la región del STEP V8.
