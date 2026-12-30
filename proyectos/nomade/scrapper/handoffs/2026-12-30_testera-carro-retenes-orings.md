# Testera del carro: 8 M12, retenes, O-rings y camisa (30 dic 2026)

**Hecho.** Decisiones D-CR54 a D-CR56. Modelo, planos, STEP, artefacto y memorias 1, 2 y 3 (Rev. 1) al día. Revisión independiente hecha y corregida.

**Qué cambió en las piezas**
- Alojamiento: 8 agujeros Ø13.5 en Ø186, el primero a 22.5°; 42.9 de espiga; asiento del retén de 10.3 con resalte de 3 (Ø interior 104); ranura del O-ring en la cara de la tapa (Ø148.9 a Ø158.7, 2.7 de profundidad).
- Tapa del lado del motor: asiento del retén de 10.3 con resalte de 3, Ø interior 104.
- Los 6 retenes de la testera motriz y los 4 de la conducida, con el labio con resorte hacia afuera.
- Suman a la lista: 8 O-rings Parker 2-257 y 4 camisas SKF 99352. M12 × 40: 64 en el carro.

**Resultados.** Lo que pide la norma, 0.79 o menos. Los 8 M12 a fatiga, 0.53; brida del alojamiento con la ranura, 0.72. Controles con la mayor oblicuidad: 0.84 y 0.81 en la punta del eje.

**Acero.** El F-36 se toma de la IRAM-IAS U 500-503:2012, tabla 1: 345 de 16 a 40 mm y 325 de 63 a 80 (alojamiento). La U 500-42:2000 da 335 de 16 a 40; con ese valor la pared del agujero Ø160 daría 0.81. La compra tiene que pedir 345 con certificado. El F-24 sigue con la U 500-42 (D-94).

**Falta**
1. Que Fede acepte S-CR68 (categoría de fatiga al final del cordón del nervio) y S-CR69 (empuje sin contar dos veces la oblicuidad).
2. Revisar el criterio C-5 en las memorias de potencia, rueda-riel y sujeción de la barra del carro: cuenta la oblicuidad dos veces.
3. La memoria 4 (garra) cita la U 500-42 para el F-36 con 345: corregir la cita a la U 500-503 en su próxima revisión.
4. Lista «Por definir» del artefacto. Shigley informa 0.99 bajo la rueda y 0.97 en el chavetero del reductor, con la mayor oblicuidad en todas las vueltas; con la carga normal, 1.06 y 1.17.

## Control del CAD de SolidWorks contra el cálculo (30 dic, tarde)

**Resultado: la testera de `V_Actual` coincide con el cálculo.** STEP «Pistones - cilindros a 539» de G:, MD5 `1bb2b43afd377290a98dba9ee5d5cc87`. El de 639 no se leyó. Scripts en `cad-testera-propia/control-cad/`.

- **Piezas propias:** cantidad, posición y forma iguales en las dos testeras. Las diferencias son los grabados del código, los radios de esquina, los radios de 1.5 del eje y los chaflanes de CQ2, de las chavetas y de las bocas de los retenes, todos pedidos en `LEEME.md`.
- **Comerciales:** 10 retenes, 4 camisas, 8 O-rings, 8 rodamientos y 64 M12×40. Los 10 retenes tienen el labio con resorte hacia afuera del rodamiento.
- **Choques:** ninguno real, tampoco con la estructura del carro. Aparecen solo roscas, el O-ring sin aplastar (552 mm³), la camisa y los ajustes sin juego.
- **TRAMPA:** la intersección de OpenCascade da 0 cuando dos cilindros comparten eje y costura. Hay que correr una de las piezas 0.01 a 0.02 mm en los dos sentidos y tomar el menor valor.
- **BR1-UT2 (placa de la diagonal soldada a la testera, 4 en el carro):** tiene dos agujeros Ø28 que eran el acceso a los bulones del bloque de rueda comprado, que ya no existe. En el STEP propio, además, quedaron del lado equivocado en `x < 0`. Sin ellos, la placa es idéntica a la BR1-UT1. Propuesta a Fede: sacarlos y usar una sola pieza, 8 iguales. Abierto.
