# Testera del carro del redler: comprar la testera, el cabezal o fabricarla (29 dic 2026)

Relevamiento, no es una selección cerrada. Carga por rueda usada: 49.2 kN sin ν (RISA), 5 017 kg.

## 1. Qué es la FORVIS MH-2520
- **No figura en las tablas de FORVIS** (página vigas-testeras, leída el 29 dic: series M, MV y B; ninguna MH ni rueda Ø200).
- **Lectura del código (inferencia, S-CR52):** en todas las series el primer número es la distancia entre ruedas en dm y el segundo el diámetro en cm (B 36-25: 3600 mm y Ø250; MV 26-16: 2600 mm y Ø160). MH-2520 sería 2500 mm entre ruedas y rueda Ø200. El carro tiene 2500 mm entre ruedas (x = ±1250) y rueda Ø200: coincide. Qué significa la «H» no se sabe.
- Con la misma regla, la B 3650 de la oferta Z10710 lleva rueda Ø500; los «50 mm» de esa oferta son el riel.

## 2. Cabezal equivalente
| Cabezal | Carga admisible FORVIS (CMAA 70, 262 BHN), ASCE 25 / 40 / 60 | Uso con 5 017 kg |
|---|---|---|
| Ø160 | 3 700 / 4 600 / 6 500 kg | 1.36 / 1.09 / 0.77 |
| Ø200 (no está en tabla) | 4 620 / 5 750 / 8 120 kg, proporcional al diámetro: ESTIMADO, S-CR52 | 1.09 / 0.87 / 0.62 |
| Ø250 | 5 900 / 7 400 / 10 300 kg | 0.85 / 0.68 / 0.49 |

- El equivalente es el cabezal Ø200 de la propia MH-2520, si FORVIS lo vende suelto. El normalizado que sigue es el Ø250: 473 mm de largo, 140 kg sin motor, 880 mm del eje a la punta del motor más grande.
- El Ø250 choca con la brida de la diagonal: obliga a correr las ruedas y a correr RISA de nuevo.
- El riel es una barra □57.15 mm, no un ASCE: la garganta y la carga sobre cabeza plana las tiene que confirmar FORVIS.

## 3. Qué pedirle a FORVIS
El texto completo está en `PEDIDO-FORVIS.md`.

## 4. Otros proveedores (páginas leídas el 29 dic; ninguno publica tabla de cargas)
| Proveedor | Qué dice su página | Contacto |
|---|---|---|
| Scheper | Fábrica de puentes grúa; testeras monoviga y biviga, punteras y carros como componente; representa a Nante | info@scheper.com.ar, WhatsApp +54 3471 590-103, scheper.com.ar/componentes-para-gruas |
| Maroni y Cía | Vigas testeras con ruedas SAE 1045 sobre rodamientos | maroni.com.ar/puentes-grua-maroni-3 |
| TAJ Transmisiones Industriales (CABA) | Fabricación y provisión de testeras monoviga y biviga | +54 11 3441-1694, mercadoindustria.com.ar/mercado/testera-para-puente-grua |
| Metalúrgica Bermúdez | Lista «testeras» entre sus servicios | info@metalurgicabermudez.com |
| MDS (Metalúrgica del Sur) | Puentes grúa; no menciona testeras sueltas | mds.com.ar |

**Catálogo claro, pero importado:** Donati (Italia), grupo rueda DGT Ø200: 72 kN por rueda, garganta 60 mm normal y 70 mm máxima; la barra de 57.15 entra. Uso 0.68 sobre la carga máxima, sin la verificación de su catálogo. No se encontró distribuidor argentino.

## 5. Los tres caminos (`numeros_forvis.py`, `forvis_3d.py`, `lamina_forvis.py`)
PRELIMINAR, sin revisión independiente. Cabezal Ø200: medidas interpoladas (S-CR53). Esfuerzos de RISA V15; el momento de la viga es la reacción de la rueda por la distancia a la brida.

| | 1. MH-2520 entera | 2. Cabezal Ø200 y viga nuestra | 3. Testera propia |
|---|---|---|---|
| Altura del carro | Sube unos 54 mm, o se acortan las 8 patas | Igual | Igual |
| Brida de la diagonal | Entra 133 mm (de 1103 a 970) | Entra 133 mm | Igual |
| RISA | Correr de nuevo | Correr de nuevo | No |
| Viga | De FORVIS, sin memoria | Cajón de hoy, acortado: 0.44 | 0.58 |
| Unión nueva | 4 placas de apoyo | Además, junta de 8 M16 8.8 (0.28) con placa de 19 | — |
| Del centro de la rueda a la punta del motor | unos 820 mm (la tabla da el motor más grande) | unos 820 mm | unos 350 mm |
| Motor y reductor | Marca desconocida | Marca desconocida | Lentax KL2 |

- **Con el Ø250 normalizado (caso 2):** la junta queda en x = 1050, la brida de la diagonal en 930, la viga en 0.49; el eje sube 25 mm y el par por rueda pasa a 314 N·m a 25.5 rpm.
- **Oferta Z10710 como antecedente:** no entregan memoria; motores IP 54 y freno IP 23. IP 23 no protege contra el polvo.
- **Solo una testera es motriz,** con las dos ruedas (D-TR60). Las tablas de FORVIS dibujan un motor por testera.
- **Falta en los casos 1 y 2:** fatiga, soldadura de la placa frontal, garra antivuelco (queda pegada a la junta) y espacio libre para el motor.
- **Recomendación:** seguir con la propia; si se compra, el caso 2. Falta el precio para la comparación económica.

## 6. Oferta EISA, presupuesto 9836 (30 dic 2026)
Evaluación preliminar. El diseño propio sigue como está (Fede, 30 dic, 14:28 ART). Fuentes: presupuesto 9836, manual de testeras y kit de punteras de EISA, y plano de la puntera L250-1.1.

| Dato | Carro | 4 punteras L250-110 (US$ 4 850 + IVA) | 2 testeras G250-25 (US$ 6 840 + IVA) |
|---|---|---|---|
| Transmisión | Reductor cerrado de eje hueco | Piñón abierto: dientes tallados en la rueda | Piñón abierto (la «G» del código, manual pág. 3) |
| Potencia por motor | Pide 1.198 kW con η 0.7 (memoria de potencia) | 1.1 kW: 1.09 | 0.75 kW: 1.60 |
| Freno | Obligatorio (D-TR21); 414 N·m por rueda Ø200 | No figura | No figura |
| Rueda | Ø200, garganta 65, 262 BHN | Ø250 × 80, SAE 1045, dureza sin dato | Igual |
| Juego sobre la barra de 57.15 | 7.85 | 22.85, si los 80 son la garganta | Igual |
| Entre ruedas | 2500 | Lo da la viga nuestra | 2500, leído del código |

- **Rueda, CMAA 70 4.13.3, clase F:** 49.6 kN de servicio, Pe 71.9 kN con Cs = 1. A 200 BHN, 0.68 con Ø250 y 0.78 con Ø220. El plano acota Ø250 y dibuja otro círculo de unos 220: falta saber cuál es la banda.
- **Altura:** la cara de las bridas sube entre 81 y 96 mm respecto de hoy (272.95 sobre el riel), con placa de 28.575 encima.
- **Punteras:** la unión con la viga queda a x = 1050 y choca con la brida de la diagonal (993 a 1213). La punta queda en 1550, más el tope de goma; hoy, 1459.
- **η 0.95** en lugar de 0.7: 1.1 kW daría 0.80 y 0.75 kW, 1.18.
- **Alternativa en su catálogo:** serie europea UL, eje hueco, rueda 42CrMo/4140 y rodamientos oscilantes. Para Ø200 a 20 m/min admite 58.8 kN (P22) y 61.2 kN (P30); es para riel ferroviario y grupo M5.
- **A pedir:** UL Ø200, 2500 entre ruedas, garganta 65 para barra de 57.15, 2 motores de 1.5 kW con freno en la misma testera, protección para arena, carga por rueda, dureza, horas de vida y plano con cotas.
- **No comparado:** costo contra el diseño propio, que no está cotizado.

BR1-UT2: los agujeros Ø28 quedan como están (Fede, 30 dic: «por ahora queda todo como hicimos hasta ahora»).
