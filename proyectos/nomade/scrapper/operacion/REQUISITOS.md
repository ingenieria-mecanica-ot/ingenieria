# Requisitos de servicio — Scrapper (traslación y operación)

Fijados por el responsable (Federico Allegri) el 13 dic 2026, en el hilo «Traslación». Son **requisitos de diseño**, no supuestos: si cambian, se recalcula todo lo que los usa. Decisión: D-TR9.

| ID | Requisito | Valor | Origen del dato |
|---|---|---|---|
| R-01 | Vida de diseño | 5 años (piloto; la memoria comenta la vida esperada) | Fede 13/12 |
| R-02 | Locaciones por año | 13 | D-52; Fede 13/12 |
| R-03 | Operación por locación | 210 etapas de fractura (25 alternativas de 233,63 t + 185 estándar de 231,8 t) = 48 731 t; lavado 1,5 h entre etapas → 27,6 días | Simulador Rascador_ST_final.html y «Programa de despacho de arena.xlsx» (Drive Otros/Simulaciones/Simulaciones HTML); el CWOP de PAD 15 (5 pozos, 260 etapas) no se usa |
| R-04 | Horas por día | 24 h (operación continua, día y noche) | Plan del simulador (662 h en 27,6 d) y secuencia de operación (iluminación continua) |
| R-05 | Montaje / desmontaje | 48 h / 48 h | Manual de instalación Nomade V3 (montaje 48 h máx.); desmontaje: Fede 13/12 |
| R-06 | Velocidad máxima del puente (Z) | 20 m/min | Fede 13/12 (el simulador admitía 40; la tabla de motores, 14) |
| R-07 | Velocidad máxima del carro (X) | 20 m/min | D-43; Fede 13/12 (el simulador usaba 7,2) |
| R-08 | Rampa del variador | 10 s de 0 a la velocidad máxima (a = 0,0333 m/s²) | Fede 13/12 («curva típica» del proveedor) |
| R-09 | Pasada | El puente avanza 1 m contra la pila y retrocede hasta liberar los costados; después el carro se corre 0,74 m (ancho de la huella de las 3 hileras); pausa 3 s. Movimientos no simultáneos | Simulador (plunge 1,0 m, indexStep 0,74 m, pause 3 s); carrera 1 m confirmada el 9/12 |
| R-10 | Caudal del rascador | 449 t/h nominal; 231 t/h medio del ciclo de vaciado | Opción 4 «datos finales» (ST6 3 hileras, KL45 i 22,19, 1,65 m/s, 6 bulones) |
| R-11 | Pila | Cónica Ø 22 m, talud 42°, altura 9,90 m, ≈ 1 880 t, centrada en la carrera del carro; reposición casi continua | Simulador (memoria REV06 de arena húmeda) |
| R-12 | Densidad de la arena | 1,5 t/m³ para volúmenes y pasadas; 1,6 t/m³ para cargas | Fede 13/12 (simulador 1,5; D-52 1,6) |
| R-13 | Carrera del carro | 18,04 m (x −9,247 a +8,791 m) | Simulador, sobre la cinta del STEP CT Móvil |
| R-14 | Arranque | Ambas traslaciones arrancan cargadas, con variador | Tabla de motores de la secuencia de operación |
| R-15 | Recorrido del puente | Piloto: 24 m de playón; con dos puentes, la mitad cada uno | Fede 13/12 (S-010, S-012) |
| R-16 | Electrodo | E70 (FEXX 480 MPa) | Fede 13/12 (cierra S-T03) |

## Resultado (corrida del 13/12, `horas_traslacion.py`)

Corrida del simulador con R-06 a R-09 y R-11 (`simulador/correr_vaciado.js`, 3000 t recuperadas). Las horas se escalan por tonelada recuperada.

| Magnitud | Puente (Z) | Carro (X) |
|---|---|---|
| Horas por locación | 154,4 h | 110,9 h |
| Horas en la vida (65 locaciones) | 10 035 h → **T6** | 7 207 h → **T6** |
| Arranques en la vida | 1,70 × 10⁶ | 1,23 × 10⁶ |
| Recorrido en la vida | 3 388 km | 1 886 km |

- Tiempo activo del rascador: 285,7 h por locación, de 662 h disponibles.
- Pasadas en la vida: **9,7 × 10⁵** (22 dic). El valor anterior, 4,88 × 10⁵, está mal: el contador `plunges` del simulador vuelve a cero cada vez que se repone la pila. Recuento en `ciclos/`: 9,4 × 10⁵ con 3000 t y 9,7 × 10⁵ con 12 000 t. No cambia horas, arranques ni recorridos, que no usan ese contador.
- Clases T según FEM 2.131 tabla T.2-1.3.2, leída el 11/12.
- Falta el espectro de carga (km, clase L) y con él el grupo M.

**Limitación declarada.** El ciclo es el modelo del simulador de FLB, no un modelo propio. Ese modelo incluye:
- la pila cónica y su redistribución,
- la regulación del avance por la toma,
- la vuelta al inicio cuando la pila se repone,
- la pala auxiliar en los laterales (unos 20 t de cada 3000 t).

Lo que se modificó en el simulador:
- R-08: aceleración constante de 0,0333 m/s² en X y en Z (el original usaba 0,08 y 0,04);
- R-06: velocidad máxima del chasis 20 m/min (el original, 40 m/min);
- relación de transmisión de la traslación X: de 125 a 83, para que el carro pueda llegar a 20 m/min.
