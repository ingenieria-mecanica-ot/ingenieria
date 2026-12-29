# Control del CAD nuevo del carro (29 dic 2026, solo pistones)

STEP: `10.04-Carro Redler\V_Actual\Archivos Exportados\STEP\10.04 - Carro Redler - Pistones - cilindros a 639.STEP` (29 dic 17:23 ART, MD5 842c113c4bed5383642e3dbd04cb40d1). Es anterior a los últimos cambios de la testera (garra a 990, TT33, TT36 y tornillo M16 × 45).

## Resultado
- **Medidas:** coincide con `carro/CAMBIOS-CAD.md` en todas las piezas de la estructura y de los agarres.
- **Ejes contra RISA V20** (`carro/ejes_cad_risa.py`): los 80 tubos caen sobre su barra; desvío máximo 1.5 mm y 0.3°, en las diagonales de 50×50 (en la V8, 1.0 mm).
- **Choques** (distancia mínima y volumen común de 908 pares, a 639 mm, sin bulones): solo el perno superior con el ojo del vástago, 37 mm³ por lado, por la inclinación de 0.32° que toma la rótula.
- **Pesos** (volumen del STEP × 7850; hormigón 2500):

| | CAD | RISA V20 |
|---|---|---|
| Testera motriz, con dos reductores de 108.5 kg | 547 kg | 551 kg |
| Testera conducida | 304 kg | 307 kg |
| Contrapeso con su base | 35.1 kN | 35.0 kN |
| Estructura, agarres, cilindros y tolva | 846 kg | 735 kg |

La estructura pesa 111 kg más que en RISA (placas, cilindros y tolva), 1.1 % del peso del carro con el redler. No justifica otra corrida.

## Abierto
1. Masa del reductor en el CAD: la testera motriz figura con 360.4 kg y el STEP sin reductores da 330.3. Parecen faltar unos 187 kg de los dos KL2; no afecta a RISA. A confirmar por el hilo de SolidWorks.
2. Anillos elásticos del perno superior: propuesta, falta el visto de Fede.
3. Bulones M20 de los agarres, grapas y demás uniones: sin dibujar.
4. STEP rehecho con los últimos cambios de la testera: repetir choques y pesos de la testera.
