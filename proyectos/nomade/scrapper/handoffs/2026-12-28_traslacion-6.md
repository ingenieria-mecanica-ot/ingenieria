# Handoff — Traslación (28 dic 2026)

## Hecho
1. **Testera del puente (D-TR67):** valen 2594 mm entre ruedas, como el CAD. En el STEP del 24 dic los centros están a z = 1523 y z = −1071; RISA los tenía en 1900 y −1100.
2. **RISA V25, sin correr:** 14 modelos en Drive `10.03-Scrapper\RISA\V25_Tensores` y `V25_Piston`. Salen de V23 con las ruedas en su lugar y la cruz del pórtico central en 50×50 (como V24). Script: `memorias/_cargas-v25/v25_ruedas_step.py`. El V23 Pistón CENTRADO de Drive se guardó después de correr, con los ejes rotados: se rehízo desde V22.
3. **Garra del puente eliminada (D-TR68):** registro, memorias del tope y de la vía, plano del tope y artefacto al día. El tope queda con las medidas de D-TR59.

## Control previo (no reemplaza la corrida)
Con las reacciones de V22 y equilibrio de cada testera al mover los apoyos, la rueda más cargada queda en 151,6 kN × ν (hoy 152,0; pasa de N392 a N2) y la menos cargada en 26,3 kN (hoy 23,3). No se usa en ninguna memoria (normas §6.8).

## Qué falta
1. Correr V25 (14 modelos), extraer las reacciones y pasar a esas cargas: rueda–riel del puente, motores del puente, tope de fin de vía y vía. En esa emisión, actualizar también las horas del PR 48.
2. Paragolpe del carro (S-057): el proveedor no tiene curva y no se consigue. Decisión pedida a Fede (28 dic): almohadilla sin exigencia de energía (recomendada, ISO 5049-1 §3.3.7: menos de 0,5 m/s), curva medida en prensa, o sin paragolpe.
3. Garra del carro: la fijación depende de la testera propia del carro (PR 60).
4. En «Vías de rodadura» del artefacto, la comparación vieja de opciones de vía todavía menciona 10,6 kN de levantamiento.
