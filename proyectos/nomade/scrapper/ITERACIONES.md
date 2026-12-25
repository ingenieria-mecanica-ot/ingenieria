# Iteraciones y lecciones aprendidas — Scrapper

Registro interno, no entregable (D-TR15). Las memorias de cálculo son el documento definitivo y no mencionan revisiones anteriores, errores ni iteraciones; esa historia vive acá. Cada tema: qué se hizo en cada vuelta, qué se corrigió y por qué, y la lección para no repetirlo. La carpeta `memorias/<tema>/rev-N` conserva cada vuelta como antecedente interno.

## Lecciones generales (traslación, dic 2026)
1. **Leer la cláusula antes de aplicarla.** Rueda–riel del puente Rev. 3 dio desgaste 112 % con T8 porque no se leyó la tabla de C₂ y se usó P_max de los casos I a III en lugar de P_mean,II como escribe FEM 2.131 ec. (1).
2. **Medir la geometría en el STEP, no en el catálogo.** La banda de la rueda del puente es Ø250; Ø300 es la pestaña. Con Ø300 el desgaste salía favorable de más.
3. **Las horas de uso salen del funcionamiento, no de una estimación.** Rueda del puente: 3322 h (T5, barridas a 8 m/min, S-036) pasaron a 10 035 h (T6) con los requisitos R-01 a R-16 (D-TR9). Rueda del carro: 15 088 h (T7) → 7207 h (T6).
4. **Factores con y sin ν.** Los mecanismos (rueda, motores) no llevan el ν de la estructura: se dividen las fuerzas de RISA por ν (D-TR10) y se muestra el uso con y sin él.
5. **Datos finales de RISA:** V19_V2 con contrapeso 35 kN. Todo lo hecho con V19 (27,5 y 40 kN) quedó como antecedente.
6. **El coeficiente de adherencia lo fija la norma** (ISO §3.3.4 μ 0,25 rige; FEM 0,20 control), no el catálogo del motor. FEM 3-7 es contra el arrastre por viento, no de tracción: no aplica (D-TR11).
7. **El bulón desde abajo para sujetar la barra del carro** se recomendó el 14/12 sin chequear dos reglas permanentes: agujerea el ala del HEB (fatiga 0,93) y rosca el 1045 (lo roscado es F-36). Antes de recomendar, repasar las restricciones de `CLAUDE.md` y `ESTADO.md §5`.
9. **Preguntar cómo funciona el equipo antes de armar los casos.** La potencia del carro se calculó con la excavación sumada a la traslación (todas las LC 8–53), y el carro está quieto mientras excava (D-TR17). La traslación son solo las combinaciones con la inercia del carro (I-2, II-2); la excavación la toman los frenos. Antes de elegir combinaciones, leer su tabla de cargas básicas en el reporte y confirmar qué se mueve en cada una.
8. **La revisión independiente encuentra errores de concepto, no solo de cuentas** (tope Rev. 1: postes fuera del patín, bulones mal ubicados). Correrla antes de mostrar resultados como definitivos.

## Potencia y motores de traslación del puente (`motores-traslacion-puente/`)
| Vuelta | Fecha | Qué se hizo / corrigió |
|---|---|---|
| rev-0 | 9 dic | Primera versión: RISA V19 y relación de la testera dada por el responsable. |
| rev-1 | 11 dic | Cargas V19_V2 con contrapeso 35 kN; DERECHA-CENTRO de la corrida V19_V2_Roz. Resultados prácticamente iguales. |
| rev-2 | 14 dic | Revisión independiente (11/12) y datos del responsable: motor TEM MS112M1-4 5,5 kW a 1440 rpm; 20 m/min (R-06); adherencia rueda por rueda; ISO μ 0,25 con FEM 0,20 de control; se quitó FEM 3-7. |
| rev-3 | 14 dic | Pasa a memoria de potencia: desglose de la fuerza por carga de RISA; caso I del mecanismo con resistencia a la traslación (FEM T.2-5.1.3, interpretación 6); controles ISO 0,03 y rampa R-08; masas rotantes; inclinación; potencia en llanta, eje y red. La revisión independiente sacó recombinaciones de BLC que mezclaban casos y agregó el bloqueo al caso II de FEM. |

## Potencia de traslación del carro (`potencia-traslacion-carro/`)
| Vuelta | Fecha | Qué se hizo / corrigió |
|---|---|---|
| rev-0 | 14 dic | Primera versión. La revisión independiente corrigió el par de giro sobre las pestañas: 2,3 → 5,3 kN por eje (se había tomado F·t/b en lugar de las fuerzas X de RISA en M509 y M510). |
| rev-0 (rehecha) | 14 dic | Con D-TR17 (carro quieto al excavar): traslación solo con I-2 y II-2, F 7,66 → 4,65 kN; motores 2,2 → 1,5 kW. Se agrega el frenado al excavar (adherencia de las ruedas frenadas). Siguen las 2 motrices del lado z = +750: ahora las decide el frenado (con 4 ruedas, una rueda del lado z = −750 queda con 1,1 kN). Formato C (D-TR16). |
| rev-0 (4 motores) | 14 dic | Fede pide un motor por testera. Con 1 por testera no verifica la adherencia (la rueda motriz del riel z = −750 lleva 8 kN). Se adoptan 4 motrices, 2 por testera (D-TR20): μ 0,144 en traslación, 4 × 0,75 kW; al excavar se cuentan los 2 frenos del lado cargado (I-T6). Lección: preguntar la disposición de testeras y motores antes de elegir las ruedas motrices. |
| rev-0 (4 motores, corrección) | 14 dic | Revisión independiente: el giro en traslación sumaba valores absolutos (daba 3,93 kN, correcto 5,49 kN con signo) y los frenos al excavar se dimensionaban con F_E/2 contando solo el riel +750 (232 N·m); riel por riel da 583 N·m. | Sumar fuerzas por riel con su signo; dimensionar frenos riel por riel con la adherencia real de cada riel. |

## Rueda–riel del carro (`rueda-riel-carro/`)
| Vuelta | Fecha | Qué se hizo / corrigió |
|---|---|---|
| rev-0 a 2 | 24 nov – 1 dic | Cargas anteriores a V19 (chat «Diseño de testera y traslación»). |
| rev-3 | 9 dic | Rehecha con V19 y FEM leída en la sesión; horas con el ciclo de barridas; empuje de la pestaña. |
| rev-4 | 9 dic | Factores con y sin ν; servicio sin escalar; 20 m/min. |
| rev-5 | 14 dic | V19_V2 con CP 35; horas R-01 a R-13 (7207 h, T6); C₁ de la tabla T.4-2.4.1.4.b; FORVIS 262 BHN como alternativa (Rm por Shigley ec. 2-21). |

## Rueda–riel del puente (`rueda-riel-puente/`)
| Vuelta | Fecha | Qué se hizo / corrigió |
|---|---|---|
| rev-2 | 3 dic | FEM 2.131 §4-2.4: 96 % desgaste y 65 % carga máxima, cargas anteriores. |
| rev-3 | 8 dic | Cargas V19. Desgaste 112 % con T8, sin leer la tabla de C₂ (lección 1). |
| rev-4 | 9 dic | FEM leída: ec. (1) con P_mean,II; C₁ de la tabla T.4-2.4.1.4.a a 25 m/min; banda Ø250 medida en el STEP (antes Ø300, la pestaña); clase T con horas. |
| rev-5 | 9 dic | Sección de factores; servicio sin escalar; carrera de 1 m confirmada; vida 5 años. |
| rev-6 | 11 dic | V19_V2 con CP 35 en lugar de V19 con 27,5 y 40; DERECHA-CENTRO de V19_V2_Roz (I-6). |
| rev-7 | 14 dic | Horas de requisitos: 10 035 h T6 (antes 3322 h T5, C₂ 1,12 → 1,00); 20 m/min (C₁ 1,03 en lugar de 0,99 a 25); cargas sin ν (D-TR10); sensibilidad al material; correcciones de la revisión del 11/12. |

## Tope de fin de vía del puente (`topes-fin-via-puente/`)
| Vuelta | Fecha | Qué se hizo / corrigió |
|---|---|---|
| rev-0 | 11 dic | Tope sobre el patín del A75, con V19_V2. |
| rev-1 | 14 dic | Revisión del 11/12: fuerza μΣP, arista, sección neta, rosca, placa base, torsión del poste, pared medida. La segunda revisión lo bloqueó por concepto: postes fuera del patín (z = 170). |
| rev-2 | 14 dic | Concepto A (D-TR13; B de hormigón descartado por peso). F = 0,25·P de las 2 ruedas de un riel (I-2 rechazada); F-24 por IRAM tabla 1, 225 MPa para 16 < e ≤ 40 (I-5 rechazada); postes de 400 (antes 250), taco bajo (centro a 135, antes 175), barra y placa base 1½″, calce ⅜″, bulón a 30 de los bordes y 60 del extremo; palanqueo (Kulak), torsión en filetes, pendiente real del ala (DIN 536-1), N_a interpolada, figuras. Segunda revisión: I-7 con la menor σw/Rp (Fe 430), I-8 e I-9, rango de k, aplastamiento J.3.10, cabeza del bulón abajo. |

## Sujeción de la barra del carro (`sujecion-barra-carro/`)
- 7 dic: opciones A–E; descartadas M20 vertical y desde abajo (no entran), pasante por la pista, taco soldado (K4, riel 1,12), A55 + chapa + grapas (peso), cuñas y tornillos de presión (fricción). Quedó la grapa en C con bulón transversal (E).
- 14 dic: se recomendó por error el bulón M12 desde abajo (lección 7); corregido el mismo día. Recomendada E; estudio en `estudio/opciones.py`.
- 14 dic: memorias por variante (1A M12 10.9, 1B topes + grapa 8.8). Revisión independiente: ISO §6.3.2 al pie de la letra resta N_a admisible → 1 bulón da 1,68 (no verifica). Fede: 2 bulones (D-TR24). La fatiga del filete (K4, 52 MPa > 45,3 con chapa 200) obligó a chapa 300 con filete 2 × 110. 1B no cumple ISO §6.2.2; su cálculo queda en `estudio/variante_1b.py`. Lección: aplicar la cláusula tal como está escrita antes de proponer una interpretación favorable.
- 14 dic: Fede pidió bajar de 48 a 24 bulones → 3 tope-grapas por media barra (D-TR26). En la tarjeta no se informó el arqueo de la barra bajo D-42 (11 mm con paso 4,95 m contra 0,3 mm con 2 m); se avisó después con tarjeta aparte. LECCIÓN: al cambiar el paso entre apoyos, revisar también la flecha de la pieza apoyada, no solo las uniones. Plano A3 (`rev-0/plano.py`): la primera salida tenía la hoja en blanco (el dibujo pasaba a la hoja 2 y salía del marco); se fijó con \useasboundingbox y margen 8 mm.
- 14 dic 19:55: la tope-grapa no incluía el giro de traslación del carro (I-T5, 5,49 kN por eje, memoria de potencia del carro). Sumado con ν al |V_Z| de RISA en LC 122 (II-2 _Roz): H 13,2 kN, rozamiento ISO 1,17 → no verifica con 2 M12; con 3 M12 ≈ 0,78 (tarjeta a Fede). LECCIÓN: toda fuerza que otra memoria deriva para una pieza (giro → pestañas → barra) se propaga a las memorias de esa pieza antes de cerrarlas.

## Puente: barras y nudos (`memorias/puente/`, 14 dic)
- **Lectura del reporte de RISA:** las tablas de 10 columnas posteriores a las fuerzas de sección (tensiones, deformaciones) pisaban las fuerzas en la primera lectura; los tramos de HEB de la junta central daban un uso de 3,77 imposible (momentos = 2·T y corte nulo). Arreglo: se toma la primera tabla (fuerzas) y se ignoran las siguientes (`lib/risa.py`). Lección: comprobar el equilibrio de un nudo libre y el orden de magnitud antes de confiar en una lectura nueva.
- **Pared superior del cordón en el nudo A:** sumar columna y dos diagonales como una sola chapa de 422 mm daba 1,31 por el par de las componentes horizontales de las diagonales (que van al cordón como axil, no flexan su pared). Se verifica cada G8 con sus propias fuerzas de interfaz (UFM): 0,89.
- **Corrida de 40 kN:** la posición «Rueda izq. – centro der.» de V19_V2/V19_Roz salió con contrapeso de 40 kN (aviso de Traslación). Se informa cada resultado con y sin esa posición (S-PN2) hasta que se re-corra.
- **Nudos con barra física pasante:** RISA no lista en el nudo la barra física que lo atraviesa (riel en los montantes C, diagonal pasante en D); se busca por geometría (`nudo.pasantes`) y su tensión sale de la estación del modelo en el nudo.
- **Fatiga del cordón del nudo A (revisión independiente, 15 dic):** se tomaba la peor de las 4 esquinas del tubo (1,01, «no verifica»), donde no hay soldaduras. Se pasa a la tensión en el eje de cada cara soldada: 0,95 (cara lateral, G5), verifica sin la propuesta de radio + amolado (D-53 queda solo para el HEB). Signo de RISA deducido del peso propio: Mz > 0 tracciona la fibra +y (M406, LC 8: M1 + M5 − 2·M3 = +w·L²/4).
- **Modos agregados tras la revisión:** corte de las paredes del tubo junto a la ranura (AISC J4.2), distorsión del cordón (AISC K4-7) y factor limpio n = ν/(U·φ) en los modos sin control ISO. Corregido Fcr de 9.4.47 (kL/r = 3,46 (H/t − 2)) y la condición β > 0,85 de K5.

## Materiales de tubos (18 dic)
| Fecha | Qué pasó | Lección |
|---|---|---|
| 14 → 18 dic | D-94 fijó tubos sin costura (IRAM-IAS U 500-218 grado I, Fy 205) por un dato mal dicho; Fede lo corrigió el 18 dic: son con costura, desde chapa laminada en caliente (U 500-2592 TE-20, Fy 220). El 0,93·t de AISC B4.2 ya era el de tubo con costura y no se cruzó con la norma elegida. | Cuando la norma del material y un coeficiente de diseño apuntan a procesos distintos (sin costura vs. soldado), preguntar antes de fijar la regla. |
