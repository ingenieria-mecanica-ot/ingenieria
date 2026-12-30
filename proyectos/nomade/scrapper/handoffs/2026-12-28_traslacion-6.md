# Handoff — Traslación (28 dic 2026)

## Hecho
1. **Testera del puente (D-TR67):** valen 2594 mm entre ruedas, como el CAD. En el STEP del 24 dic los centros están a z = 1523 y z = −1071; RISA los tenía en 1900 y −1100.
2. **RISA V25 (reemplazada por la V26):** 14 modelos en Drive `10.03-Scrapper\RISA\V25_Tensores` y `V25_Piston`. Salen de V23 con las ruedas en su lugar y la cruz del pórtico central en 50×50 (como V24). Script: `memorias/_cargas-v25/v25_ruedas_step.py`. El V23 Pistón CENTRADO de Drive se guardó después de correr, con los ejes rotados: se rehízo desde V22.
3. **Garra del puente eliminada (D-TR68):** registro, memorias del tope y de la vía, plano del tope y artefacto al día. El tope queda con las medidas de D-TR59.

## Cargas V26 (D-TR70)
La V26 reemplaza a la V25. Son 14 corridas CON momentos en Drive `10.03-Scrapper\RISA\V26` (las carpetas `_SM_` no se usan). Extracción: `memorias/_cargas-v26/extraer_v26.py`.

| Memoria | V22 | V26 |
|---|---|---|
| Rueda del puente, desgaste | 1.04 | 0.96 (carga 0.74) |
| Vía cada 350 mm: tosca / riel | 0.90 / 0.90 | 0.91 / 0.87 |
| Motores del puente, adherencia | 0.61 | 0.56 |
| Tope de fin de vía | 0.98 (47.3 kN) | 0.98 (46.6 kN) |
| Rueda Demag del carro, desgaste | 0.77 (T6) | 0.68 (T4, 2 856 h) |
| Motores del carro, potencia | 0.80 | 0.80 |
| Tope-grapa de la barra | 0.75 | 0.75 |
| Topes ⅝″ | 0.49 | 0.49 |
| Tope del carro | 0.78 | 0.78 |
| Garra del carro | 0.57 | 0.59 |

Rueda del puente: máxima 149.2 kN × ν (N2, IZQUIERDA Tensores, LC 8); mínima 25.0 kN (N1, LC 90). Ninguna se levanta. Memorias, planos y artefacto con punto decimal (`_formatoC/fc.py`).

Revisión independiente: extracción de las 14 corridas sin diferencias y resultados que gobiernan recalculados. Corregido: empuje de la pestaña en la sujeción (1.83 kN, estaba escrito a mano con el valor de V22), rótulo de las combinaciones de vuelco en la vía, citas y fechas. La vía se recalculó aparte con otro método (fuerzas): tosca y riel dan lo mismo. Las cláusulas de norma no se volvieron a cotejar.

## Control con RISA V27 (29 dic)
Se corrieron los `calc.py` de las 10 memorias, en una copia, con las 14 corridas V27 (V26 con el carro V18; D-156, PR 75). Todo sigue verificando y no hace falta cambiar medidas. Las memorias no se reemitieron: siguen con V26.

| Memoria | V26 | V27 |
|---|---|---|
| Rueda del puente, desgaste | 0.96 | 0.96 |
| Vía, tosca con durmiente cada 350 mm | 0.91 | 0.92 |
| Motores del puente, adherencia | 0.56 | 0.56 |
| Tope de fin de vía del puente | 0.98 | 0.98 |
| Rueda Demag del carro, desgaste | 0.68 | 0.68 |
| Motores del carro, potencia (F2T3, 1.5 kW) | 0.80 | 0.81 |
| Tope-grapas de la barra | 0.75 | 0.75 |
| Topes de 5/8" | 0.49 | 0.49 |
| Tope de fin de carrera del carro (control ISO) | 0.78 (0.93) | 0.78 (0.93) |
| Garra del carro | 0.59 | 0.56 |

- Reacciones del puente: vertical máxima 149.3 kN (era 149.2); las dos horizontales cambian como máximo 0.15 kN. Ninguna rueda se levanta (mínima 25.0 kN).
- Tiro de la garra: 3.7 kN (era 4.7). Empuje de la pestaña hacia arriba: 1.73 kN (era 1.83); la barra sube 14.7 mm como cota superior, menos que los topes de 15.9 mm.
- Al reemitir: `sujecion-barra-carro/rev-0/calc.py` tiene dos asertos atados al texto del arqueo (líneas 58 y 61) que cortan con V27; hay que rehacer ese texto.

## Qué falta
0. Sujeción de la barra: con 1.83 kN la barra subiría 16.3 mm como cota superior y los topes ⅝″ miden 15.9. La rueda sigue apoyada en esa combinación. Informado a Fede.
1. (Cerrado) Fede aprobó las medidas de D-TR62 del tope del carro el 28 dic 21:51.
2. Garra del carro: la fijación depende de la testera propia del carro (PR 60).
3. En «Vías de rodadura» del artefacto, la comparación vieja de opciones de vía todavía menciona 10.6 kN de levantamiento.

## Al aprobarse la testera propia del carro (PR 60)
- PDF: garra, motores y rueda–riel del carro van en `10.04-Carro Redler` (Accesorios, Motores, Ruedas). Barra, tope-grapas, topes de 5/8" y tope de fin de carrera del carro quedan en `10.03-Scrapper`: van montados sobre el HEB del puente.
- Garra vigente (D-CR41, PR 71, 29 dic), igual en las dos testeras: pierna 12.7 × 150 × 310, 2 M16 uno sobre otro a 130 mm, centro a 900 mm del eje de la rueda, hacia el medio de la testera (350 del centro). Labio a 7.85 mm del ala. En `garra-carro/rev-0` cambiar la posición (hoy 260 mm hacia afuera de la rueda: cambia la tensión longitudinal del HEB en la garra), los brazos y la fijación (S-042). El patín de 150 mm ya coincide.
- El eje de la rueda queda a 209.35 mm de la cara de la puerta de punta (hoy 170, DRS 200). En `tope-fin-carro/rev-0`: L_CARC, posición de la rueda (182 pasa a 221 mm), figura, textos «carcasa DRS 200», plano y artefacto. La fuerza no cambia.
- Se pidió subir la fila baja de bulones M10 de la puerta por encima de 130 mm sobre el ala, fuera de la banda del taco (64 a 120 mm).
