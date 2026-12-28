# Handoff — Traslación (28 dic 2026)

## Hecho
1. **Testera del puente (D-TR67):** valen 2594 mm entre ruedas, como el CAD. En el STEP del 24 dic los centros están a z = 1523 y z = −1071; RISA los tenía en 1900 y −1100.
2. **RISA V25, sin correr:** 14 modelos en Drive `10.03-Scrapper\RISA\V25_Tensores` y `V25_Piston`. Salen de V23 con las ruedas en su lugar y la cruz del pórtico central en 50×50 (como V24). Script: `memorias/_cargas-v25/v25_ruedas_step.py`. El V23 Pistón CENTRADO de Drive se guardó después de correr, con los ejes rotados: se rehízo desde V22.
3. **Garra del puente eliminada (D-TR68):** registro, memorias del tope y de la vía, plano del tope y artefacto al día. El tope queda con las medidas de D-TR59.

## Control previo (no reemplaza la corrida)
Con las reacciones de V22 y equilibrio de cada testera al mover los apoyos, la rueda más cargada queda en 151,6 kN × ν (hoy 152,0; pasa de N392 a N2) y la menos cargada en 26,3 kN (hoy 23,3). No se usa en ninguna memoria (normas §6.8).

## Qué falta
1. Correr V25 (14 modelos), extraer las reacciones y pasar a esas cargas: rueda–riel del puente, motores del puente, tope de fin de vía y vía. En esa emisión, actualizar también las horas del PR 48.
2. Tope del carro: taco de poliuretano 120 × 56 × 25 con 2 M10, solo almohadilla (D-TR69, S-057 cerrado). Memoria y plano reemitidos con punto decimal. Las corridas de RISA las hace siempre Claude, con permiso de Fede. Las V25 no se corren por separado: el hilo de verificación del puente corre una sola serie V26 = V25 + tubos a 0.93.
3. Garra del carro: la fijación depende de la testera propia del carro (PR 60).
4. En «Vías de rodadura» del artefacto, la comparación vieja de opciones de vía todavía menciona 10,6 kN de levantamiento.

## Al aprobarse la testera propia del carro (PR 60)
- El eje de la rueda queda a 209.35 mm de la cara de la puerta de punta (hoy 170, DRS 200). En `tope-fin-carro/rev-0`: L_CARC, posición de la rueda (182 pasa a 221 mm), figura, textos «carcasa DRS 200», plano y artefacto. La fuerza no cambia.
- Se pidió subir la fila baja de bulones M10 de la puerta por encima de 130 mm sobre el ala, fuera de la banda del taco (64 a 120 mm).
