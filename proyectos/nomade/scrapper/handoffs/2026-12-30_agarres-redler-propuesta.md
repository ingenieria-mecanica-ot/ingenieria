# 30 dic 2026: agarres del redler, propuesta de simplificación (espera OK de Fede)

Pedido (Fede, 30 dic 12:43 ART): más detalle de diseño en las uniones del carro con el redler; Seeger abajo, placa extra, chapas salientes, separador y punta de la horquilla superior.

**Qué es cada pieza hoy.** EN16: disco soldado en la punta del perno, solo retiene. EN15: arandela, recibe el empuje lateral. EN5 y EN6: topes contra el borde de la placa del redler; se agregaron el 20 dic porque los 4 M20 no alcanzaban por rozamiento con las corridas V14. EN18 y EN19: rama interior y separador de la horquilla.

**Propuesta.**
- Inferior: sale EN16 y entra un Seeger DIN 471 de 40, cara a 6 mm de EN1; perno de 60 mm. EN15 y la soldadura del perno a EN2 quedan. Salen los topes y la oreja de EN2 que los llevaba (borde a 41 mm del eje de los bulones).
- Superior: perno Ø40 × 68 soldado a EN7 igual que abajo, un Seeger en la punta. Salen EN18, los dos EN19 y los topes. EN7 pasa a 15.88 mm F-36, como EN2, y se acorta arriba (borde a 40 mm del eje de los bulones).
- Unos 9 kg menos por lado, sin contar los recortes de EN2 y EN7.

**Cuentas** (RISA V28, AISC 360-22): `carro/agarre_superior_voladizo.py 61 15.88 F-36`: EN7 0.68, perno 0.66, cordones 0.45, bulones 0.32. Inferior sin oreja: EN2 0.81 junto al perno, igual que hoy, y bulones a corte 0.64. Deslizamiento, clase A (μ 0.30, caras sin pintura) y 179 kN: superior 0.60; inferior 0.83 en operación y 1.18 solo en la III-5a, donde la unión trabaja a corte. Empuje lateral neto máximo 6.1 kN.

**Alternativa.** Mantener la horquilla con separador de una pieza y rama interior sin puntas: verifica (0.77), con más piezas y soldadura.

**Falta si se aprueba:** revisión independiente, fatiga formal del perno superior (rangos de 17 MPa en el perno y 25 en EN7), `CAMBIOS-CAD.md`, decisión, artefacto y aviso al hilo de SolidWorks. Esquemas: `/mnt/project-files/scrapper/carro/agarres-redler/`, con `carro/esquema_agarres_redler.py`.

**Respuesta de Fede (14:59 ART):** «Si, de todas formas fijate que creo que hay filetes al reves en los esquemas, el perno tiene que ir soldado si o si? No hay otra forma?». Aprueba la propuesta; queda abierto si el perno va soldado.
- El triángulo de adentro es un chaflán de 12 × 45° hecho en la placa y relleno al ras; se rotuló aparte del filete de 10 de afuera.
- Solo se puede poner placa por afuera: la del redler tiene nervios por adentro (`Anclaje 4xM20`, medido en el STEP V9). Con una sola placa el perno trabaja en voladizo y tiene que quedar empotrado.
- Sin soldar: B, horquilla (dos Seeger, separador soldado; abajo habría que agregar rama y separador, sin calcular); C, resalte torneado y tuerca M36, precarga de unos 177 kN y 1270 N·m (estimado con K = 0.2, sin verificar la rosca).
- En la horquilla de hoy la rama interior termina al ras del separador: arriba no hay lugar para el filete calculado. Si se elige B, la rama sigue unos 15 mm más.
- Fatiga del perno superior soldado, AISC apéndice 3, contra el umbral de la categoría (V28, rango 4.8 kN): perno 0.24, EN7 0.37, garganta 0.14. A revisar.

## Tercera propuesta: perno suelto apoyado en dos placas (30 dic, tarde)

Motivo: a Fede no lo convence el perno soldado y pidió buscar en la bibliografía. Falta su aprobación.

- **Fuentes leídas:** Bhandari, *Design of Machine Elements*, 3.ª ed., §4.11 (unión de horquilla: pocas piezas, desarme simple); Rexroth RE 17051 (2022-10) pág. 35, soporte CLCB 40 (ISO 8133): perno Ø40 suelto entre dos orejas, trabado con una placa atornillada, para ojo de 28 mm y 80 kN. El CLCB no se puede usar: su perno va paralelo a la base y el nuestro es perpendicular a la placa del redler.
- **Superior:** EN7 de 15.88 F-36, suplemento único de 31.75, rama interior de 15.88 × 80 redondeada (F-24), 2 M20 10.9 a 80 y 145 mm del perno, dos Seeger. Sin soldadura. Perno 0.25, deslizamiento de los 2 M20 0.38, EN7 0.68 (cuenta anterior).
- **Inferior:** EN17 (hoy 75 × 60 × 9.53, cierra la punta del travesaño) pasa a 12.7 y sube hasta el perno. El perno pasa por EN17, EN1 y EN2, con dos Seeger. Perno 0.65 en SAE 1045 (310/570 MPa, S-040), EN1 0.64 y tiene que ser F-36, filetes de EN17 0.33 sin las cargas del travesaño. Salen el disco, los topes y la oreja de EN2.
- **Una horquilla en EN2 no entra:** la rama interior y los bulones caen sobre EN1.
- **Pendiente antes de pasar al CAD:** EN17 y el larguero con el travesaño y el perno a la vez; fatiga de los dos agarres; espacio de montaje; revisión independiente.
- Cuentas: `carro/horquillas_abulonadas.py`. Esquemas: `carro/esquema_perno_dos_placas.py`.

## Cuarta propuesta: horquilla abulonada también abajo (30 dic, 15:18, pedido de Fede)

Fede: «Me gustaría aplicar algo similar al agarre superior pero al inferior, el inferior sigue sin gustarme». Falta su aprobación.

- EN2 (15.88 F-36) se ensancha 56 mm hacia la diagonal 50×50; suplemento de 22.23 al costado de la placa del redler (5 mm de luz); rama interior de 15.88 F-24; 4 M20 10.9 a 132 y 192 mm del perno. EN1 queda entre las dos ramas, con una arandela de cada lado, y se le recorta la esquina de arriba para que pase el suplemento en todo el giro.
- Perno Ø40 suelto con dos Seeger, a doble corte: flexión 0.44 en F-24.
- Usos (RISA V28, `carro/horquilla_inferior.py`): EN1 en el agujero 0.62; cuello de la rama 0.60; 4 M20 de la horquilla a corte 0.53; deslizamiento de la horquilla 0.88 en el caso I, 0.81 en el II y 1.04 solo en III-5a (apoya en los bulones).
- Luz con la diagonal 50×50: 19 mm con el cilindro abierto y 6 mm cerrado (539 mm).
- Sin verificar: EN1 recortada (un borde de la diagonal pasa de 130 a 115 mm de filete), cuello de EN2 con el contorno nuevo, fatiga, acceso de la llave, revisión independiente.
- Esquema: `carro/esquema_horquilla_inferior.py`.

**Regla de Fede (30 dic 15:31):** «Rehace los esquemas con la forma final pensada, siempre». Esquema inferior rehecho con contornos finales: rama interior de bordes rectos tangentes al extremo redondo (R40) y al suplemento; suplemento de 120 × 120 con radios de 15; placa del redler ensanchada con borde recto; placa del larguero con muesca a escuadra de radio 12. Luz con la diagonal 50×50: 17.9 mm abierto y 5.3 mm cerrado. El filete de un borde de la diagonal sobre la placa del larguero baja de 131 a 111 mm (sin verificar).

**¿Hace falta la muesca en la placa del larguero? (Fede, 30 dic 15:34).** Barrido del suplemento de 120 × 120 a lo largo de la placa del redler: recién libra la placa del larguero (8.3 mm en todo el giro) subiéndolo 80 mm (U 180 a 300); con 75 mm (bulones en U 207 y 267) los 4 M20 de la horquilla pasan a deslizar en servicio (1.15 en caso I, 1.06 en caso II, 1.39 en caso III; corte 0.70). Con el suplemento en su lugar (U 102 a 222) no deslizan en servicio (0.88) y hace falta la muesca. Cuenta: `carro/horquilla_inferior.py` cambiando `B`. Sin evaluar: 6 bulones con el suplemento arriba.

**Sin muesca (Fede, 30 dic 15:39: «prefiero sin muesca… ¿no da con 2?»).** Con 2 M20 no da: corte 1.10 (abajo, lado a lado), 1.41 (abajo, en línea) y 1.62 (arriba). Versión sin muesca que queda en los scripts: suplemento de 120 × 180 arriba de la placa del larguero (U 180 a 360, T −106 a 14), 4 M20 en (−76, 210), (−16, 210), (−76, 330), (−16, 330). Deslizamiento 0.86 caso I, 0.79 caso II, 0.96 VU, 1.05 caso III (ahí apoya); corte 0.54. Luces: 14.5 mm a la placa del larguero en todo el giro, 35.2 mm a la diagonal con el cilindro cerrado. La placa del redler crece de 812 a 981 cm² y sube 58 mm sobre su borde actual. Un suplemento más ancho hacia la diagonal (120 entre columnas) no entra: choca. Sin verificar: flexión de la rama interior con el brazo nuevo (el script sigue con el brazo de 72 mm), placa del redler con el contorno nuevo, fatiga, acceso de la llave.

**Aprobado (Fede, 30 dic 15:47, D-CR61). Geometría ajustada contra el STEP V9** (ejes T y U desde el perno, perpendiculares entre sí; cortes a x 545, 570, 595, 615, 648 y 670):
- Inferior, rama interior de 15.88 F-24: extremo redondo R49.75, borde recto en T 14 desde U 85 para librar los nervios del anclaje del redler (luz 5.3 mm); 10.3 mm al larguero 80×80 y 19.4 mm a la diagonal en todo el giro. Uso 0.73 (sección a 90 mm del perno).
- Inferior, placa del redler EN2 de 15.88 F-36 con contorno nuevo, sin oreja y con 8 agujeros: 0.42; con la fuerza entera junto al perno (conservador) 0.68. Contorno `EN2C` en `carro/horquilla_inferior.py`.
- Superior, corrección de la propuesta: el suplemento iba de 48 a 175 mm del perno y tocaba el ojo del cilindro (R50) y quedaba a 3 mm del nervio del anclaje. Pasa a 54–174 (120 × 80), M20 a 84 y 144 mm; luz de 4 mm a cada lado. Deslizamiento 0.40.
- Llave: vaso de Ø42 (supuesto) libra 9.3 mm arriba y 14.9 mm abajo contra el anclaje del redler.
- Fatiga (caso I, `carro/fatiga_horquillas.py`): agujero de la placa del larguero 0.19, rama 0.13, perno 0.10. El filete de la placa del larguero sobre el larguero sigue en 0.79, igual que antes: depende de la fuerza lateral.

**En pausa (Fede, 30 dic 15:58).** Para retomar, en este orden:
1. Revisión independiente de los dos agarres: empezada y cortada, sin resultado. Nada de esto está cerrado hasta pasarla. Puntos a mirar: suplemento como relleno, desgarro y bloque de corte en los M20, fuerza lateral en cada pieza, categorías de fatiga.
2. Largo de los M20 nuevos y del perno Ø40 de cada agarre (sin definir).
3. `carro/CAMBIOS-CAD.md`, secciones 3 y 4: siguen con el diseño anterior. El hilo de SolidWorks todavía no fue avisado de D-CR61.
4. Artefacto del carro y contornos en DXF.

**Retomado (30 dic 18:30). Primera revisión independiente:** el superior verifica en lo revisado; el inferior no se podía fabricar así. Correcciones hechas en los scripts:
- **Rama interior inferior en F-24: no verificaba en la primera fila de M20** (sección neta, flexión en el plano 1.09). Pasa a F-36 y el suplemento a 140 × 200 (T −126 a 14, U 192 a 392), con los 4 M20 en (−96, 222), (−16, 222), (−96, 362), (−16, 362): 0.80 sumando la flexión fuera del plano. La rama superior también pasa a F-36, para usar un solo acero.
- **Deslizamiento de los 4 M20 de la horquilla:** 0.79 caso I, 0.73 caso II, 0.87 VU, 0.96 caso III (antes 1.05). Corte 0.50, o 0.59 con la reducción por suplemento (0.85, AISC 360-22 J5.2(a)).
- **Una sola arandela** de 3.2 mm, entre la placa del redler y la del larguero. Con arandela de los dos lados la rama interior recibía la fuerza lateral y el filete de la placa del larguero subía a 1.28 en fatiga.
- Punta de la placa del redler con R50 real en el contorno `EN2C`. Fatiga de la rama en los M20 con momento: 0.18.
- Luces: 10.0 mm a la placa del larguero en todo el giro, 21.3 mm del suplemento y 12.7 mm de la rama a la diagonal 50×50 con el cilindro cerrado.
- Los 4 M20 de la placa del redler al anclaje deslizan en caso III (1.18) y apoyan: corte 0.64. No cambian con esta unión.

**Segunda revisión independiente (30 dic): los dos agarres verifican** en resistencia y fatiga, con estas condiciones:
- Apriete real de 179 kN en los M20 (S-B01 sigue abierto). Con 102 kN la horquilla desliza en caso I (1.39) y los 4 M20 al redler también (1.46).
- Juego lateral controlado en el montaje: la luz de EN1 a la rama interior, 1 mm o más por encima de la luz de la arandela del otro pivote. Si la rama toca, el filete de EN1 puede pasar de 0.79 a 1.28 en fatiga.
- Superficies abulonadas preparadas, también las dos caras del suplemento.
- Los M20 al redler dan 0.83 a deslizamiento en caso I (margen propio 0.80) y no cumplen el control ISO 5049-1 tabla 13 en caso III (0.92 contra 1.1). La memoria tiene que llevar una propuesta de mejora (D-151).
- Abiertos: S-CR71 (módulo plástico neto), S-CR72 (fuerza de costado arriba), S-CR73 (placa del anclaje), S-CR24 (acero del perno), criterio del rango de fatiga entre posiciones del carro (0.83 en el filete de EN1).

**Entregado:** `carro/CAMBIOS-CAD.md` §3 y §4, contornos en `/mnt/project-files/scrapper/carro/agarres-redler/dxf/` (`carro/agarres_dxf.py`) y artefacto del carro. Los largos M20×90 y M20×95, con ISO 7412 sin leer: confirmar en la Toolbox.

**Largos de los bulones nuevos (30 dic).** La pieza de Toolbox de Fede (ISO 7412 M20) llega a 75 mm: faltan 90 y 95, y el hilo de SolidWorks le preguntó a Fede si los agrega. En una búsqueda web figura el M20×90 10.9 (DIN 6914 / ISO 7412 / EN 14399-4) en varios proveedores del exterior (Aspen Fasteners, Zoro, Peiner) y el M20×95 en uno solo, por el título de un repuesto Fabory, sin abrir la ficha. **Abierto:** disponibilidad en el país y largos de la norma (ISO 7412 sin leer en este hilo). Confirmar antes de comprar.

**Copia local de SolidWorks, primeras luces (30 dic 20:24).** Informado por el hilo de SolidWorks; falta controlarlo contra el STEP.
- Agarre superior: los topes EN6 pisaban 6.7 mm el suplemento. Salen todos: la decisión ya sacaba los topes en los dos agarres y la lista de cambios omitía los de arriba. Los 4 M20 de EN7 al anclaje no los necesitan (deslizamiento 0.60, corte 0.32, `carro/agarre_superior_voladizo.py`; no dependen del espesor de EN7).
- Pivote: 4.85 mm a la placa de anclaje (acá se había medido 5.3 y 5.7). Se acepta: son piezas abulonadas entre sí, sin movimiento relativo, y el juego de los agujeros Ø22 suma como mucho 4 mm en las dos juntas.
- Peso: unos 22 kg más en el carro (pivote de 11.2 a 25.3 kg por lado; superior de 18.1 a 15.0). RISA no lo incluye.

**Control del STEP con los agarres nuevos (30 dic, copia local, todavía no está en G:): coincide con la lista de cambios.** Archivos: `/mnt/project-files/scrapper/carro/agarres-redler/cad/carro-cilindros-539.STEP` (MD5 b6c2f2f2…) y `-639.STEP` (MD5 1553424b…).
- Contornos de EN2, EN7, ramas y suplementos contra los DXF, los dos lados y las dos posiciones: desvío máximo 0.54 mm; agujeros, 0.08 mm. Espesores y cotas entre caras según la lista.
- Bulones: 16 M20×70, 8 M20×90 y 4 M20×95, con 28 tuercas y 56 arandelas; 8 Seeger de 40. No quedan EN5, EN6, EN16 ni el separador viejo. EN1, EN11, EN13 y EN17 no cambiaron.
- Choques de los agarres con el resto del carro (740 pares a 539 mm y 706 a 639): ninguno, salvo el roce aceptado del perno superior con la rótula (37 a 44 mm³) y la rosca con su tuerca. A 539 mm el vástago figura metido 100 mm en el cuerpo del cilindro: es el STEP de Rexroth, con el cuerpo macizo.
- Luces mínimas: pivote al anclaje 4.85 mm; superior al anclaje 4.23; ojo del cilindro 1.4 y 1.8 por lado; suplemento de arriba al ojo 3.9; EN2 y rama a la diagonal 50×50, 13.0 a 539 mm.
- Estructura: los tubos no se movieron respecto del CAD controlado el 29 dic; solo se les sumó el grabado del código. La testera cambió por su propio hilo y no entra en este control.
- Peso informado: 9549 kg, unos 21 kg más por los agarres. RISA V20 y V28 no lo incluyen.

**Memorias (31 dic).** AR-1 (pivote) y AR-3 (travesaño), Rev. 0, en `memorias/carro/agarres/`. Revisión independiente en dos pasadas cada una; las observaciones de la segunda se corrigieron después y no tuvieron una tercera pasada.
- Límite nuevo aplicado: AISC 360-22, apéndice 3, 3.1 (tensión máxima del ciclo hasta 0.66Fy). EN1 0.99 y placa EN17 0.90 con F-24.
- La ranura de EN1 (13.7 mm, abierta en la punta, hasta 144 mm del eje del travesaño, medida en el STEP) cruza la sección del larguero junto al travesaño: uso 0.90, no 0.80.
- Falta: decisión de Fede sobre las propuestas y sobre los ciclos (S-CR75), IDEA StatiCa, copiar los PDF a G: y AR-2 cuando se elija el cilindro (aplicar también 0.66Fy).
