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

## Segundo control: STEP con los últimos cambios de la testera
STEP a 639 rehecho (29 dic 17:59 ART, MD5 6e2de6e42fe980e7c41c07781f902f8c), 991 piezas.
- Contra el anterior solo cambian la garra antivuelco (a 990 del centro), el soporte del motor (TT33), los suplementos TT36 (154 de alto) y la arandela y el tornillo de la punta del reductor. El resto queda igual.
- Choques: 910 pares, sin bulones, y el mismo único solape del perno superior.
- Testera motriz 330.9 kg sin reductores, 548 con los dos (RISA 551). Conducida 303.7 (RISA 307).
- El KL2 traía densidad de agua en el CAD; el hilo de SolidWorks le asignó 108.5 kg.
- Cilindro Rexroth candidato: 19.3 kg cada uno, sin aceite: 14 + 2.2 por 100 mm de carrera (RE 17051, «Weight for cylinder», MP1, 80/36), 0.8 por los 105 mm de vástago prolongado (calculado) y 2.3 de la rótula CGKA 40.
- Brida BR1-UT2 del lado -x: queda como está en el modelo, simétrica con la del lado +x. Los 4 M16 caen igual en los dos sentidos; solo cambian de lugar los dos accesos de 28 mm.

**STEP posterior (29 dic 20:41 ART), sin controlar en este hilo:** según el hilo de SolidWorks cambian solo las chavetas y los chaveteros de la testera y la tapa TT18, que pierde los 2 M10. MD5 en la rama `claude/project-thread-yvcnnf`, `cad-puente-clip/pasado-a-G-20261229.csv`. Se controla junto con la bulonería, cuando esté dibujada.

## Abierto
1. Anillos Seeger (DIN 471) del perno superior: aprobados (D-CR52), sin dibujar.
2. Bulones de los agarres del cilindro y del pivote: 16 M20×70 10.9, definidos en `carro/CAMBIOS-CAD.md`, sin dibujar. Es la única bulonería que falta: las 10 bridas BR1 ya tienen sus 40 M16. El carro no lleva grapas; las tope-grapas de la barra son del puente. Lugar para tuerca y llave, medido sobre el STEP: libre un radio de 20.5 mm y 70 mm de largo hacia afuera, y un radio de 27 mm y 99 mm de largo hacia adentro.
