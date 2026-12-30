# Propuesta: sujetar los dos rodamientos del eje motriz (S-CR66)

**Estado: aplicada sin láminas (D-CR52, 30 dic 2026).** Lo vigente está en `testera.py`, `calculo.py` y las memorias 1 a 3 en Rev. 1: los dos rodamientos sujetos, diferencia de armado de hasta 0.10 mm hacia cada lado (S-CR67). `juego_axial.py` y `juego_flotante.py` comparan un rodamiento suelto, juego libre y los dos sujetos; `juego.py` hace la figura, con números anteriores a la tolerancia de 0.10. Lo que sigue es el estudio con láminas, descartado por Fede el 29 dic: es historia.

**Problema.** El KL2 va apretado al eje. Hoy solo el 22216 de la punta sujeta el eje a lo largo; mientras recorre su juego (hasta 0.42 mm a cada lado con C3), el empuje lateral de RISA (7.9 kN de servicio, caso II) va al soporte.

- Chapa del soporte (12.7): resistencia 0.70; fatiga del caso I 0.57. Con la oblicuidad en cada movimiento (caso II-2, control extra, 0.575e6 ciclos): 190 MPa contra 136, **1.39**.
- Punta del eje Ø50: momento 1.65 kN·m (la memoria 3 usa 0.77), fatiga **1.27**, estático 0.81.
- Empuje axial en el KL2: 7.9 contra 7.52 kN, **1.05**.

**Cambio.** El aro exterior del 22216 del lado motor queda sujeto entre resalte y tapa, como el de la punta, y la posición del alojamiento se ajusta con láminas bajo la brida (1.0 nominal). Cambian dos medidas: fondo del alojamiento exterior motriz de 27.6 a 26.6, y centrado de la tapa exterior motriz de 9.4 a 6.4 (luz de brida de 0 a 0.05). Se conserva el juego interno C3. `testera.patch` es una versión previa, con láminas de 2.0 y tapa a 5.4: controló choques (ninguno) y desarme (libre); falta repetirlo con las medidas finales.

**Ajuste.** Medir con comparador el juego del eje con un solo rodamiento sujeto y con los dos; centrar y correr el alojamiento de +0.07 a +0.15 mm hacia el motor.

| Punto | Uso con +0.07 a +0.15 |
|---|---|
| Vida del 22216 lado motor, sin factor medio | 0.78 |
| Vida del 22216 de la punta | 0.61 |
| Fatiga de la punta del eje | 0.70 |
| Pie de la chapa, con oblicuidad en cada movimiento | 0.63 |
| Empuje axial en el KL2 (2.85 contra 7.52 kN) | 0.38 |

Fuera de esa tolerancia: 0.82 a 0.84 con el eje 40 °C más caliente que el cajón y ajuste 0; 0.83 con +0.25.

**Sin verificar:** pared, resalte y tapa del lado motor con empuje; ángulo real del NSK (medido en el CAD de SKF); rozamiento; temperatura real. `h4.py`, `par.py`, `par2.py`, `jt2.py` y `v.py` se corren desde `rev-1/` con los módulos de `propuesta-soporte/`.

**Corrección (30 dic 2026, pregunta de Fede).** Los 7.9 kN de arriba son el empuje lateral total, cargado entero al soporte. Repartido entre el rodamiento de la punta y el soporte, con el criterio vigente (S-CR67), en fijo-libre el soporte recibe 5.6 kN: KL2 0.75, chapa del soporte 0.87 a resistencia y 1.12 en el control con oblicuidad en cada movimiento. Con los dos sujetos: 4.1 kN, 0.54, 0.65 y 0.70. La decisión D-CR52 no cambia. Cuenta: `python3 fijo_libre.py libre` (o `dos`), desde `rev-1/`; sin revisión independiente.

**Empuje lateral, a corregir en las memorias (30 dic 2026, abierto).** `empuje_ii2.py` y `fijo_libre.py <dos|libre> roz0.25`.
- El criterio C-5 (D-TR22) suma el giro por los motores con las fuerzas X de RISA, que ya traen el par X de la oblicuidad (BLC 21: 3.5 kN a lo largo y 2.1 de costado por rueda, dos pares que se anulan). La oblicuidad queda contada dos veces: 7.9 y 8.1 kN en lugar de 3.9 y 4.1 por rueda. Confirmado por el revisor independiente. El mismo criterio se usa en potencia de traslación, rueda-riel y sujeción de la barra del carro: avisar si se cambia.
- Excavación, sin motores: RISA da en la rueda sin motor hasta 7.06 kN (caso II) y 3.78 (caso I) con solo 8.6 kN de peso. Con rozamiento 0.25 (ISO 5049-1, 3.3.4) el resto puede pasar a la rueda con motor: 6.0 y 2.7 kN.
- Con eso, límite 0.80 (vigente, dos sujetos, fijo-libre): KL2 a lo largo 0.54, 0.40, 0.41; chapa a resistencia 0.65, 0.52, 0.52; raíz a fatiga 0.61, 0.65, 0.66; control del pie 0.70, 0.54, 0.78 (límite 1.00). **Alma del cajón donde termina el fondo, fatiga: 0.75, 0.85, 0.85:.** Esa fila suma máximos que no conviven (par del motor y empuje de excavación, con el carro frenado). Por estados (`alma_fondo.py`) da 0.59 como máximo, con y sin rozamiento. Falta la revisión independiente.
- Cota extrema, todo el eje en una pestaña sin rozamiento: 8.15 kN; dos sujetos 0.86 en la raíz, fijo-libre 1.12; alma del cajón 1.10.
- **Revisor, 30 dic:** el 0.25 de ISO 5049-1 §3.3.4 es la tracción de ruedas motrices, no una retención lateral garantizada: restarlo queda del lado inseguro. Falta además el giro en excavación. Techo que se adopta para calcular: mu = 0 más giro, 5.24 kN (caso I) y 8.41 kN (caso II), igual en las ruedas con y sin motor. Reemplaza los números de arriba con rozamiento.
- Resistencia con ese techo: dos sujetos, máximo 0.79; fijo-libre no verifica (cara vertical 0.87).
- Fatiga por estados que conviven (`fijo_libre.py <dos|libre> eje estados`): raíz de la chapa 0.77 con los dos sujetos y 1.06 en fijo-libre; final del cordón del nervio 0.78 y 1.07. Sin separar estados: 0.89 y 1.26.
- Alma del cajón donde termina el fondo: el script suma flexión y vuelco con el mismo signo. Con los signos físicos, el revisor obtiene 0.53, y 0.70 con el empuje invertido: verifica.
- **Abierto: 6 M12 del alojamiento, fatiga sin contar la precarga, 0.94 con ese techo** (0.91 con la parte del empuje que toma cada rodamiento; 0.79 con rozamiento 0.14; 0.67 con 0.25). A estudiar: 8 M12.
- Revisor, segunda vuelta: la fatiga del soporte por estados es correcta con el par limitado a TN = 434 N·m. **Falta el par nominal del freno del motor**: si frena con más, el rango sube.
- **PROPUESTA para los bulones: 8 M12 a 15 N·m**, mismo círculo Ø186, girados 22.5° (`fijo_libre.py dos eje estados 8M12`): fatiga 0.70, control 0.64, tapa 0.72, resalte 0.68, junta 0.52. Pared en los agujeros: 0.70 estimado por el revisor, falta la fila. A 20 N·m la tapa daría 0.88. Figura: `bulones_fig.py`.
- Descartado: 6 M16 a 30 N·m (0.51); el centro de la rosca queda a 13 del agujero Ø160, menos de un diámetro (AISC 360-22, tabla J3.4M, nota [a]).
