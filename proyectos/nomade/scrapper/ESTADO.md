# Nómade · Scrapper — Handoff maestro

**Actualizado:** 9 dic 2026 · **Responsable:** Federico Allegri
**Cómo leerlo:** por cada sistema, qué está definido, qué verifica, qué se descartó (detalle en `DESCARTES.md`) y qué falta. El detalle completo, con tablas por memoria, está en `handoffs/2026-12-08_base/` (A puente y testera, B uniones, C vías y carro, D chats).

> **TODO A VERIFICAR (decisión D-30, 8 dic 2026).** Ningún cálculo de este subproyecto está vigente para emitir: fatiga del puente, barras, uniones abulonadas y soldadas, bridas, unión central, rueda–riel, antivuelco, vía, riel del carro, carro, contrapeso, carro–redler y cinta–puente. Cada "verificaba" de abajo es con cargas anteriores a V19. Pasa a "verifica" recién cuando se recalcula con las 14 corridas V19 de Drive › Datos RISA, bajo las normas de trabajo 2.0 (cláusulas leídas, aritmética por código, revisión independiente) y la memoria nueva entra al repo.

## 0. Lo que hay que saber antes de tocar nada

1. **Qué es.** Puente reticulado de 20,5 m de luz y 1,85 m de alto que se traslada sobre dos rieles de piso y lleva la cinta de arena. Arriba rueda el carro del redler (recuperador de cangilones, de un tercero) con su contrapeso. Son dos equipos iguales; primero se arma uno. Se desarma y se muda cada mes.
2. **Cargas vigentes en traslación: RISA V22 (D-TR61, 22 dic).** Lo que sigue describe la etapa anterior. Solo las 14 corridas RISA V19 de `datos-risa/V19/` (copia comprimida del Drive, D-31): 7 posiciones del carro × contrapeso 27,5 y 40 kN. El 8 dic a la noche se recalcularon con V19 casi todas las memorias, en tres sesiones en paralelo: la lista con la última revisión de cada una y dónde está es `memorias/INDICE.md`. **Siguen con cargas viejas:** carro, contrapeso, carro–redler, rueda–riel y garra del carro, y nudos en IDEA. Todo sigue "a verificar" (D-30) hasta revisarlo bajo las normas 2.0.
3. **No hay más corridas del modelo integrado de RISA.** Solo se puede correr el modelo del carro y el redler solos.
4. **Dónde está la última versión de cada memoria:** `memorias/INDICE.md`. Seis están en el repo; las de uniones siguen en el chat «IDEA Statica y RISA 3D».
5. **Restricciones permanentes:** sin ensayos (solo inspección visual); taller sin fresado, sin curvado y sin agujerear macizos; un solo bulón en todo el puente (M20×60 10.9); toda pieza roscada F-36, el resto F-24; nunca se acepta barrido de rosca; prohibido excavar; la testera comprada no se modifica.

## 1. Puente (estructura)

- **Definido:** cordón inferior 120×120×6,35; riel del carro HEB 120; diagonales, transversales y pórticos extremos 80×80×6,35; montantes y cruces 50×50×4,75; cruces en X en las cuatro caras; F-24. Dos mitades de ≈ 3,3 t. Sin contraflecha (las chapas de la unión central ya estaban hechas).
- **Cargas anteriores** (memoria puente ISO 5049-1 Rev. 0, 25 nov): barras 67 %, pandeo 66 %, soldaduras 79 %. La punta del redler baja 20,7 mm en servicio (luz libre 30 mm).
- **V19 (memoria puente ISO 5049-1 Rev. 2, 9 dic, A VERIFICAR):** con los esfuerzos de RISA en sus estaciones (D-46), todas las barras verifican la resistencia (§5.3, ν una sola vez): máximo 0,69 en el riel HEB (Shigley n = 2,18 ≥ 1,5), igual que la Rev. 1. El empalme central del riel (U4) lo verifica el hilo de nudos.
- **Rev. 1 (8 dic):** tensión combinada 69 % (riel HEB 120); estabilidad por CIRSOC 301 87 % (riel HEB 120); en el caso excepcional las ruedas de un riel se levantan: tiro de 9,5 kN por rueda, lo toman las garras. V19 respecto de V18: el puente es 125 mm más largo, la junta central tiene doble columna y el riel HEB toma 60 % más de compresión (319 kN en la junta, nunca tracción).
- **Falta:** nudos montante–riel, extremo superior con refuerzo y punta en voladizo; el cruce de diagonales está soldado en el CAD y no tiene nudo en RISA.

## 2. Fatiga

- **Definido:** soldadura de calidad especial (K3) en todo, con inspección visual al 100 %. Los casos de detalle se asignan por geometría, pieza por pieza. Operación (D-52): 5 años, 13 locaciones por año, 210 eventos por locación (HTML de secuencias), 1,6 t/m³.
- **Cargas anteriores:** con K3, máximo 76–80 % (fatiga Rev. 2).
- **Fatiga de barras Rev. 9 (9 dic, D-46 y D-48, A VERIFICAR):** con las 14 corridas en las estaciones de RISA todo verifica; gobierna el riel HEB en una estación interior bajo topes, 0,93 (344, K3), igual que la Rev. 8. La rueda móvil propia (ex D-44) y la propuesta de topes sin soldar + R-ALA 341 (ex D-45) quedan descartadas (DESCARTES.md). H-01 (rueda entre posiciones) cerrado por D-48. Abierto: los extremos de R-ALA (441, K4) y los R-AL no caen en estaciones de RISA (decidir si se piden secciones de reporte en las mismas 14 corridas); rozamiento como caso II (corrida pendiente); fatiga por corte del alma (tablas 22–24); empalme del riel modelado continuo (S-044).
- **V19 (fatiga de barras Rev. 9, 9 dic, A VERIFICAR), clase C con K3, en las 7 posiciones de RISA:** riel HEB 0,99 en el extremo de la ranura R-ALA del L300 (caso 441, K4), 0,98 bajo la rueda del carro y 0,95 en la envolvente de los topes laterales; salientes 0,85, cordón 0,83, montantes 0,70, Pratt 0,48. La Rev. 8 no veía el pico bajo la rueda: RISA da solo 5 estaciones por barra física y la Rev. 9 reconstruye por equilibrio los nudos intermedios.
- **Apoyos fijos de la cinta en el centro (M646/M648, decisión de Fede 9 dic):** con la fuerza longitudinal de RISA pasada de la punta al centro, poste y saliente del centro verifican a fatiga (≤ 0,35). El rozamiento (μ = 0,25, caso II, en fatiga solo control) con la suma sin compensar mitades da 2,38 en la base del poste: rige la memoria de la unión cinta–puente, criterio de suma a decidir por Fede.
- **Ciclos:** barrida del carro 5,2 × 10⁵ y entrada a la pila 1,3 × 10⁷ (Rev. 7). La Rev. 9 muestra que la barrida queda en clase C (N > 6 × 10⁵) para cualquier frente de pila menor que 22,4 m, así que el frente de 1 m ya no gobierna la clase (S-026).
- **Clase:** la Rev. 9 recomienda C en todo según ISO 5049-1 §7.2 (texto leído). Decide Fede (interpretación 3).
- **Fatiga Rev. 3 (otra sesión, 0,89):** reemplazada por la Rev. 9; la causa de la diferencia no se pudo determinar porque el archivo está en el proyecto clásico.
- **Falta:** decisión de clase y de rozamiento; topes laterales no modelados en el STEP (S-034, detalle 344, interpretación 10); fatiga local en esquinas de tubo; detalles de nudos (hilo de nudos: G8 da 1,13 en clase C según la Rev. 7 de uniones).
- **Fatiga de barras Rev. 9 (9 dic, EN PAUSA, sin revisión independiente)** en `memorias/fatiga-barras/rev-9-desde-cero/`: desde cero (D-54). Clase C por §7.2.1 con 7,28e5 ciclos (D-52). Con K3 todo verifica: riel HEB 0,93 (M431), salientes 0,84, cordón inferior 0,83. Hallazgo: los extremos libres a escuadra de las R-ALA y de las cartelas G8/G9 sobre el riel son K4 (D-53) y no verifican en 13 barras (máx. 1,48; CIRSOC 1,42). Arreglo propuesto sin rediseño: cartela con esquina R 60, R-ALA con doble arco R 100 (punta ojival), cordones amolados → ISO 0,93 y CIRSOC 0,80. Falta la aprobación de Fede. Esquema 3D: https://claude.ai/artifact/5xEiaAGdZ4BJjyZKQVpJbm
- **Falta (fatiga de barras):** revisión independiente de la Rev. 9 (cortada por la pausa), aprobación del arreglo, topes laterales (S-049), detalles de nudos (hilo de nudos). Ver `handoffs/2026-12-09_fatiga-barras-rev9-desde-cero.md`.

## 3. Testera y traslación del puente

- **VIGENTE (22 dic, RISA V22, D-TR61; lo que sigue debajo con V19, V19_V2 o V19_Roz es histórico):**
  - Rueda del puente (`rueda-riel-puente/rev-7`): carga máxima 0,78; **desgaste 1,04, no verifica** con SAE 1045 de Rm 570 MPa; aceptado (D-TR65): la rueda se repone por desgaste; verifica hasta 6 300 h, 3,1 de los 5 años.
  - Motores (`motores-traslacion-puente/rev-3`): par 0,43, adherencia 0,61.
  - Tope de fin de vía (`topes-fin-via-puente/rev-3`): 47,3 kN, 0,98 (largo del bulón), tacos de 3″ por encima de la garra (D-TR59).
  - Garra del puente: ninguna rueda se levanta (mínimo 23,3 kN de apoyo). A decidir si se elimina.
  - Abierto: distancia entre ruedas de la testera 2594 mm (STEP) contra 3000 mm (RISA).

- **Definido:** testera comercial de 80 t, 4 ruedas de SAE 1045 con banda de rodadura Ø250 × 100 mm y pestañas Ø300 (D-39), garganta de 100 mm, 4 motores de 7,5 HP con caja 1:30, variador y encoder (de otra empresa). Velocidad máxima 25 m/min.
- **Cargas anteriores:** rueda, eje de 100 mm y arranque con caja 1:30 (memorias del 10–12 nov; rueda–riel Rev. 2).
- **V19 (rueda–riel del puente Rev. 4, 9 dic, A VERIFICAR, revisión independiente hecha):** FEM 2.131 §4-2.4 leída. Con la banda Ø250 la rueda verifica a desgaste si el mecanismo trabaja ≤ 6300 h en la vida (T5). Con 2 movimientos por barrida (D-38) da 3322 h (T5, S-036): **desgaste 97 %, carga máxima 78 %** (rueda N392, contrapeso 40 kN). T5 alcanza mientras la carrera de cada movimiento sea ≤ 2,37 m. Con Ø300 el límite sería 25 000 h. Los 112 % de la Rev. 3 venían de T8 adoptada y D = 300. Detalle: `handoffs/2026-12-09_traslacion.md`.
- **Rev. 5 y motores (9 dic, hilo Traslación, A VERIFICAR, sin revisión independiente):** rueda–riel del puente Rev. 5: 97 % sin ν (con ν daría 145 %, no corresponde; control con combinaciones de servicio 96 %); carrera de 1 m confirmada (S-036 cerrado). Motores Rev. 0: relación 30 × 58/38 = 45,8 → 24,9 m/min a 1450 rpm (confirma la banda Ø250); fuerza de traslación 15,6 kN sin ν; par 32 % (η 0,9) a 58 % (η 0,5), verifica con η ≥ 0,29; adherencia 60 % de μ = 0,20 (FEM). Entre ejes de la testera en el STEP: 2594 mm.
- **V19_V2 (11 dic, hilo Traslación, A VERIFICAR, revisión independiente en curso):** rueda–riel del puente Rev. 6: desgaste 93 % (T5, rueda N392), carga máxima 75 %; con ν daría 139 %, no corresponde; servicio 91 %. Motores Rev. 1: sin cambios (15,6 kN de traslación, par al 32 % con η 0,9).
- **Potencia de traslación (14 dic, hilo Traslación, cerrada salvo datos del Fabricante):** puente (`motores-traslacion-puente/rev-3`, Rev. 0): el puente avanza mientras el redler excava (D-TR22): F 16,79 kN, 5,6 kW en llanta, 8,0 kW en el eje con η 0,7 contra 22 kW; adherencia 0,61; sin freno, variador + encoder (D-TR21). La BLC 35 de RISA vale 0,045·ΣP (mayor que el 0,03 de la ISO, lado seguro). Abierto: S-M03 (inercia del rotor TEM). Carro (`potencia-traslacion-carro/rev-0`): 4 motorreductores Lentax F1T3 con freno, 0,75 kW, freno ≥ 11,8 N·m en el motor (584 N·m por rueda); abierto S-C07.
- **Topes de fin de vía (11 dic, Rev. 0, A VERIFICAR):** tope abulonado a fricción al patín del A75 (sin agujerear el riel), 4 M20 10.9 a 155 kN, chapas de 1¼″ y ½″ F-24, tacos contra la chapa frontal de la testera frente a sus paredes. Fuerza 44,2 kN por riel (μ = 0,25, ISO §3.3.4). Uso máximo 66 % (barra de mordaza por el apriete); deslizamiento 27 %. Falta: pared de la testera (S-T01) y tramo libre bajo el riel (S-T02). Artefacto: https://claude.ai/artifact/GR5REVVaoha6VRBC8yt4hH
- **Datos medidos del plano del proveedor (1 dic):** bajo las paredes de la testera quedan 31 mm libres sobre la cabeza del riel (45 mm en el ancho interior); eje de rueda a 150 mm; 5 mm de luz por lado entre pestaña y chapa; 4 posiciones posibles de motor.
- **Falta:** el material de la rueda (S-029); rendimiento de la caja y rpm del motor (supuestos de la memoria de motores); entre ejes real, freno y variador; planos de agujeros para el fabricante; garra antivuelco del puente contra el A75: carga 9,22 kN (N1, LC 90, D-TR42); memoria Rev. 0 con la chapa en C y un bulón paralelo al riel (D-TR43): fijación a la testera con placa roscada 1¼″ F-36 soldada al frente, buje y M20×60 (D-TR45; testera medida en el STEP del 15 dic, `cad/`): gobierna la rosca de la placa 0,86, pierna 0,81, ligamento 0,79; revisión independiente hecha y corregida; abierto: aprobar D-TR45, I-G1 e I-G2; S-052, S-053 (riel corrido 25 mm respecto de la testera: cotejar el tope de fin de vía), S-054; traba del bulón; control ISO; paso por el tope de fin de vía y grampas.

## 4. Unión central entre mitades (desarmable)

- **Definido:** llaves en horquilla (chapa de ½″ de una mitad entre dos de ¼″ de la otra), sin bridas, sin granallar. Larguero inferior: 8 M20 en chapas pasantes soldadas dentro del tubo, en ranuras hechas a mano. Columnas: dos llaves. Riel HEB: empalme con chapa interior roscada de 1¼″, bulones desde afuera, rieles a tope; en cada rearmado se cambian chapa roscada y bulones. Chapas ya fabricadas.
- **V19 (8 dic, en el chat «IDEA Statica y RISA 3D», A VERIFICAR):** junta del larguero Rev. 5 (deslizamiento 42 %, chapa 80 %); llaves de columnas Rev. 1 (≤ 15 %); empalme del riel Rev. 1 (aplastamiento 98 %). **La cota del empalme del riel sin contacto entre extremos da 107 %: no verifica; con los rieles a tope sí.**
- **Falta:** las dos columnas de bulones del larguero están a 40–56 mm, menos que lo que pide la norma (chapas ya cortadas: decisión pendiente); confirmar el calce a tope del riel en el CAD (de eso depende el 107 %).

## Bulonería: criterio antiaflojamiento (10 dic, propuesta)
- Propuesta en `handoffs/2026-12-10_uniones-antiaflojamiento.md` y artefacto "Uniones abulonadas antiaflojamiento": todo pretensado a 155 kN con K del lote certificado, sin Grower ni trabarroscas, bulonería nueva por mudanza, buje en los deslizantes cinta–puente. Supuestos S-B01 a S-B03. Esperan respuesta de Fede.

## 5. Bridas puente–testera

- **Definido:** base roscada de 1¼″ en F-36 soldada a la testera (filete de 10 mm) + placa del puente con agujeros pasantes; M20×60 10.9 pretensado a 155 kN; agujeros sin rosca en la testera. Tres bridas: lateral, superior y de refuerzo.
- **V19 (8 dic, en el chat «IDEA Statica y RISA 3D», A VERIFICAR):** lateral 20 %, superior 12 %, de refuerzo 16 %; rosca en F-36 58 %. Una memoria por brida, Rev. 1.
- **Falta:** método de apriete; garganta real de la soldadura base–testera; respuesta del fabricante de la testera.

## 6. Nudos soldados

- **Definido:** todo lo que está en contacto o a ≤ 2 mm se suelda; cartelas con recorte de 14 mm a 45° sin soldar; cartelas rectas y chapas de cierre del riel ya cortadas, se usan como están.
- **V19 (nudos soldados Rev. 6, 8 dic, chat «IDEA Statica y RISA 3D», A VERIFICAR):** cordones 68 % por ISO 5049-1, 67 % por CIRSOC 301 y 66 % por Shigley. IDEA StatiCa Rev. 3 (25 nov, 10 nudos, cargas anteriores): soldaduras ≤ 80,5 %.
- **Pared de los tubos:** los chequeos por el manual CIDECT quedaron fuera (D-29). Ese modo de falla se verifica por CIRSOC 301 / AISC 360-22 o con IDEA: pendiente. Referencia de la Rev. 6 con CIDECT: 150 % bajo la cartela de las diagonales y 112–114 % en los cruces en X.
- **Falta:** fatiga y verificación completa de todos los nudos con V19, incluidos los de IDEA.

## 7. Vía del puente (piso)

- **VIGENTE (22 dic, RISA V22, `via-puente/rev-7`; lo que sigue debajo es histórico):** durmiente cada 350 mm: tosca 0,90 y riel A75 0,90; cada 300 mm: 0,81 y 0,86. El empuje lateral sobre el durmiente queda fuera del alcance de la memoria.

- **V19_V2 (11 dic):** las cargas de rueda bajan respecto de V19: suma por riel caso I 174,9 kN (antes 179,9), rueda máxima 96,4 kN (antes 101,6), levantamiento 9,2 kN (antes 9,5). La Rev. 6 de la vía queda del lado seguro. Modelo de riel sobre apoyos elásticos aceptado (D-TR8, 11/12): la Rev. 6 queda como base para cotizar durmientes. Lista de compra en `cotizar-traslacion.md`.

- **Definido:** riel de grúa A75; todo simplemente apoyado sobre la tosca (admisible 2 kg/cm²), sin excavar ni lastre; tope de fin de vía apretado al riel.
- **Recomendado, sin cerrar:** durmiente corto de hormigón a medida, 1080×260×260 cada 350 mm, sin anclajes: tosca 67 %, ≈ 25 M ARS por sistema (memoria vía Rev. 5).
- **V19 (vía Rev. 6, 8 dic):** D1 tosca 71 %, riel 74 %; D2 tosca 63 %, riel 71 %. Desde el 9 dic el límite de la tosca es 80 % (D-41): D1 y D2 verifican; la elección es de costo.
- **Falta:** cotización del durmiente; confirmar que la rueda queda a ≥ 1,0 m del extremo del riel.

## 8. Riel del carro (sobre el puente)

- **VIGENTE (22 dic, RISA V22; los números de abajo son históricos):**
  - Riel: barra □2¼″. ASCE 50/55/60 con clip soldable estudiado y descartado (D-TR64, `riel-asce-carro/rev-0`): la rueda verifica, pero ninguno de los clips relevados (Gantrail, Gantrex, Atlantic Track, voestalpine) entra en el ala de 120 mm y la soldadura no verifica a fatiga (1,56 y 1,02). **Decidido (Fede, 22 dic): se mantiene la barra.**
  - Rueda Demag DRS 200: carga 0,57, desgaste 0,77. FORVIS: 0,45 y 0,60.
  - Tope-grapas (`sujecion-barra-carro/rev-0`): 0,75 (barrido de la rosca). Topes ⅝″ (`topes-barra-rodadura/rev-2`): 0,49.
  - Tope de fin de carrera (`tope-fin-carro/rev-0`): 0,78; falta diseñar el paragolpe (S-057: 722 J o más, 26,6 kN o menos).
  - Garra (`garra-carro/rev-0`): PL ½″ con patín de 150, tiro 4,4 kN, 0,57; falta la fijación a la testera (S-042).
  - Motores (`potencia-traslacion-carro/rev-0`): 2 Lentax F2T3 de 1,5 kW con freno, par 0,80, adherencia 0,26.

- **Definido:** barra maciza □2¼″ SAE 1045 laminada sobre el HEB 120; topes laterales de cuadrado ⅝″. **Desde el 7 dic: el riel tiene que ir sujeto también en vertical.**
- **Estado:** **Rueda Demag sobre la barra (rueda–riel del carro Rev. 3, 9 dic, V19, A VERIFICAR): desgaste 88 % en T7, carga máxima 59 %**, con 20 m/min máx. (D-43) y 15 088 h (S-037). pL con el material de la rueda, como lo pide FEM T.4-2.4.1.3; con el de la barra (control) da 98 %. Si la velocidad media baja de 11,7 m/min pasa a T8: 99 % (110 % con la barra).
- **14 dic (A VERIFICAR):** rueda–riel del carro Rev. 5 (V19_V2, T6 7207 h): Demag GGG70 75 % a desgaste, FORVIS 262 BHN 59 %, control con la barra 84 %; con CP 35 ninguna rueda se despega en los casos I y II; caso III 32 kN a la garra; empuje de la pestaña 0,46 kN. Potencia del carro: ver §3 (4 motorreductores F1T3 con freno; giro 5,49 kN por eje con I-T5, sin corrida del carro solo, D-TR22). Sujeción de la barra: tope-grapa (D-TR19), falta elegir la variante del bulón (1A recomendada).
- **Puede el carro levantar la barra:** la pestaña empuja hacia arriba hasta 1,43 kN (contrapeso 27,5, μ = 0,25); con 40 kN nunca. Las ruedas del lado z = −750 se despegan con contrapeso 27,5 (−2,8 kN caso I, −4,5 kN caso II); en el caso III las ruedas A y D tiran −30,2 y −33,1 kN (27,5 y 40). Ese tiro va a la garra, no a la barra.
- **Detalle definido (1–2 dic):** topes de cuadrado ⅝″ × 200 en pares en un patrón de 1212,5 mm desde la mitad de la media barra de 10 800, con tope-grapas en 250, 5400 y 10 550 (D-TR48, CAD 16 dic), soldados con doble bisel (K) de 7 mm por lado (mínimo 6,5), enrasado del lado de la barra (D-TR39), y filete 6 en las puntas, luz barra–tope 6 mm (D-TR35, D-TR36; D-TR38: MIG/MAG en posición plana u horizontal; memoria topes Rev. 2, gobierna la fatiga del ala 0,73; efectos locales del alma del HEB a FEA posterior (D-TR40); sin supuestos abiertos (D-TR41)); topes de punta de 300 mm; 168 piezas por puente; luz de 6 ± 2 mm entre barras en la junta central; barra pedida enderezada. Planos del riel del carro Rev. 3 (2 dic). Los topes no pueden salir del tubo 120×120×6,35: no verifican.
- **14 dic (A VERIFICAR): sujeción de la barra del carro** = tope-grapa con chapas ½″ × 36 × 300 y 3 M12 10.9 pretensados (D-TR27), 3 por media barra de 10 800, con eje en 250 / 5400 / 10 550 (D-TR26, D-TR48), 36 bulones por carro; memoria `sujecion-barra-carro/rev-0` y plano A3 (`plano.py`). Con el giro de traslación y de excavación del carro: gobierna la fatiga del ala del HEB, detalle 331 K3 (D-TR29), 0,84; rozamiento ISO 0,80; fatiga del filete 0,77; ala 0,51; barrido con área nominal 0,75. Revisión independiente hecha (14 dic) y corregida. Abiertos: S-SB01 (quién agujerea la barra), S-SB03, S-SB04, S-040.
- **Sujeción vertical (7 dic, sin cerrar):** retención positiva también en vertical; no se acepta sumar 1,35 t por puente (riel A55 descartado). Última propuesta, que al responsable le gusta: grapa hecha con recortes del tubo 120×120×6,35 y bulón M12, con una placa del otro lado soldada al HEB; cada grapa se corre hasta 250 mm para caer entre topes. Desde el 7 dic se acepta evaluar agujerear la barra y el ala del HEB.
- **Falta para pasar a planos:** carga de diseño de la retención: max(2 × peso de la barra ≈ 0,5 kN/m, 1,43 kN por rueda) (D-42); decisión de agujerear la barra (en espera, D-42); confirmar que la barra 1045 se puede agujerear (Ø22, 6 agujeros por media barra); ancho plano real de las paredes del tubo; largo real de cada HEB en el CAD; altura de pestaña de la rueda (supuesta 15 mm); radio del canto de la barra (supuesto 3 mm).

## 9. Carro del redler y contrapeso

- **Definido:** 4 bloques de rueda Demag DRS 200 (2 motrices); testera del carro de diseño propio en cajón; garras antivuelco bajo el ala del HEB; contrapeso de losas de hormigón regulable (35–40 kN) en canasto soldado al carro; el carro se adapta a los puntos de unión del fabricante del redler.
- **Cargas anteriores (A VERIFICAR):** soporte del contrapeso 50–69 %; garra 54 % (memorias carro Rev. 4 y contrapeso Rev. 0). Rueda del carro sobre la barra: rehecha con V19 (§8). Con V19 la garra sube 22 % (46 kN): sin recalcular. En RISA V19 los tubos 80×80 del carro siguen en 4,763 mm (proyecto: 6,35).
- **Diseño de detalle (1–2 dic):** testera del carro en cajón (A = 11 316 mm²), marcos del carro en ±640 mm (modificable), canasto del contrapeso soldado al carro con parantes soldados a los anillos y sin vigas de cuelgue; el canasto pasa al costado del puente con 290 mm de luz; contrapeso 39,2 kN máximo y 37,85 kN nominal. Redler, carro y contrapeso se desmontan cada mes: falta la secuencia. Planos de testera y canasto Rev. 1 (2 dic). El visor 3D del artefacto todavía muestra el canasto colgado viejo.
- **Falta:** verificación del carro como se va a construir; peso actualizado del redler (≈ +430 kg); planos del canasto soldado; memoria de la testera del carro. Tope de fin de carrera del carro: memoria tope-fin-carro/rev-0 (D-TR49, D-TR51 a D-TR53: chapa ¾″ con una cartela central ¾″ sobre el ala y el alma, 12 mm después del final de la barra, y paragolpes de poliuretano; verifica, gobierna la flexión local del ala del HEB 0,75 (J10.1); rigidizadores ⅜″ en la punta (J10.7); interpretaciones aprobadas (D-TR55); S-056 aceptado (D-TR56); abierto S-057, paragolpes de diseño propio).

## 10. Uniones con terceros

- **Carro–redler:** la propuesta del fabricante (un M20 por unión) no verifica (desliza, hasta 217 %). Propuesta propia: 4 M20 10.9 y placa de 1″, verifica (72 %) y regula la altura en forma mecánica (memoria Rev. 0, 7 dic). Falta cerrar con el fabricante y el análisis de su cartela.
- **Cinta–puente (14 dic, tarde): Rev. 6 rehecha con AISC 360-22 LRFD rigiendo la estática (D-92, Fede) e ISO 5049-1 de control y en fatiga** (rev-6/aisc_union.py → aisc.json; build.py). Máximo AISC 0,78 (S10, filete asiento–poste del fijo); S15 bulones del fijo 0,47; G3 roce de la grapa 0,28 (T_b 179 kN, D-93); modos nuevos G13–G15 y S15t/S15bs/S15g ≤ 0,13 (separación y bordes 0,65). Revisión independiente del 14/12 incorporada (F_u 340, J4-3, G9 sin J7, G3 con su propia combinación). Abierto: I-R6a–c, e–g (I-R6d cerrada por D-93), barrido de rosca y método de apriete (RCSC no leída), soportes de retorno en el CAD, S-U21, límite de flecha, IDEA del fijo, revisión de Fede.
- **Cinta–puente (14 dic): memoria Rev. 6 en formato C (rev-6/, opción B, D-87), a verificar.** Todo verifica: fijo máx. 0,91 (S8b), deslizante G3 0,54 (con la F_x de RISA, I-R6a/b a confirmar), G6 1,00 (borde = 1,5·d), fatiga 0,68 (F12). Orden de módulos adoptado (armado real de Fede 14/12): del tensor 2-2-6 girado-2-3-2-3. Revisión independiente hecha y corregida, salvo los modos que quedan abiertos. Abierto: barrido de rosca, método de apriete, aplastamiento/corte de respaldo y punzonado del bulón B; metal base de W10; I-R6a/b; S-U21; 3 soportes de retorno a correr en el CAD; CAD a 98 y M20×50; límite de flecha; IDEA del fijo; revisión de Fede. Handoff: handoffs/2026-12-11_union-cinta-puente.md (sección 14 dic).
- **Cinta–puente (11 dic, memoria Rev. 5, a verificar; rama claude/project-thread-faq8ap):** configuración decidida (D-75, D-76, D-77, D-78): 22 apoyos con asiento 94×200 y chapa vertical 80×200 de ½″, calce 20×180×6,35 con doble filete, poste 190,95, bulones a 50; 20 deslizantes con 1 M20 sin pretensar (§6.2.2 aceptada) y 2 fijos (M306/M308) con 2 M20 pretensados. Rozamiento cinta–puente corrido en RISA (BLC 41, LC 18–53 y 97–132) en las 7 posiciones (datos-risa/V19_Roz, 10–11 dic): todo verifica. Máximos: estático 0,88 (S10, fijo M308, LC 115, RUEDA DER – CENTRO IZQUIERDO), S15 bulones del fijo 0,85, S5 torsión del TS 0,28, fatiga 0,68 (F12); deslizante 0,25. S-U12 resuelto por equilibrio; S-U18/S-U19/S-U20 cerrados (D-78). Fijar los 22 descartado (larguero 3,29). **Falta:** confirmar S-U21 (regla de la fuerza de rozamiento por poste); S-U15 (CAD); corte térmico de bordes (confirmar); límite de flecha (dato); IDEA del fijo; revisión del responsable. Memoria rev-5/; detalles y piezas rev-4/detalles/; artefacto VYvm9CEEt2EKNXKhw4MJRD.
- **Cinta–puente (10 dic, memoria Rev. 4 en borrador, rama claude/project-thread-hl8v0i, PR #28):** cargas RISA V19_V2 35 kN (D-67), geometría STEP UCP del 9 dic. 22 apoyos: 2 fijos M306/M308 en el extremo H (el CAD tenía 4 fijos al centro: pasarlos a deslizantes). Propuesta, pendiente de decisión de Fede (cambia D-62 y D-18): 20 deslizantes con una L de 6,35 cortada de la esquina del tubo 120×120×6,35 (máx. 0,95, cota), 2 fijos con asiento y chapa vertical ½″ (máx. 0,85; filete interior chapa–asiento pasa a 5 por CIRSOC t.J.2.4); cartelas 65×65 y cubrejuntas 50×150 del tubo en todos. Bulones del fijo con M_z del poste: 0,45. Fatiga máx. 0,68 (F12). **No se emite (D-61: rozamiento del fijo).** Falta: calce UPN–L (radio de esquina) y medir el radio de un tubo del taller (S-U10), despeje de la banda de retorno (26 mm a la cartela), Shigley, t.18 (S-U01), columna CIRSOC de bulones, desgarro de la colisa en la L, IDEA cuando vuelva la licencia, contrapeso 40 kN cuando se corra.

## 11. Memorias vigentes y dónde están

La lista única, con la última revisión de cada memoria, sus cargas y dónde está, es `memorias/INDICE.md`.

Uniones cinta–puente en el modelo: 22 apoyos, 2 fijos en la punta del puente (barras M306 y M308) y 20 deslizantes. **El reporte de RISA no exporta las liberaciones de extremo:** no se puede suponer que todo extremo es rígido.

## 12. Aclarado el 8 dic con el responsable

1. **Largo de vía:** 24 m por lado; el riel A75 se compra en barras de 12 m (4 barras por sistema). No hay contradicción.
2. **Marcos del carro (±640 o ±730 mm):** sin definir; se puede modificar. Se fija con el diseño de detalle del carro.
3. **Sujeción del riel del carro:** sigue abierta. Para la sujeción se acepta un bulón más chico que M20 (excepción a la regla de un solo bulón: un M20 solo para sujetar no tiene sentido).
4. **Superficies de las uniones:** no se granalla. La memoria global del 25 nov verificaba bulones con caras granalladas; las memorias de uniones posteriores usan rozamiento sin granallar y verifican. Al recalcular con V19, la memoria global se rehace sin granallado.
5. **Ensayo de placa en la tosca:** no se hace.

## 13. Decidido el 8 dic (tarde)

- **CIDECT 3 y 8 salen como criterio de verificación** (D-29). Criterios: ISO 5049-1 (rige), CIRSOC 301 / AISC 360-22 y Shigley de control. La pared de los tubos (cara del cordón bajo cartelas, cruces en X) se verifica con el capítulo de uniones de tubos de CIRSOC 301 / AISC 360-22; pendiente de leer y calcular. Los 138 % y 106–110 % de nudos soldados Rev. 5 quedan sin efecto como veredicto: eran con CIDECT y cargas viejas.
- **Todo lo calculado queda "a verificar"** hasta el recálculo V19 bajo normas (D-30). El recálculo está pedido en los chats del proyecto clásico (8 dic); lo que llegue de ahí se controla antes de entrar al repo.
- **Las memorias reenviadas desde los chats (8 dic) valen solo como información** (observación del responsable): no cumplen las normas 2.0 — redacción, orden, legibilidad y esquemas tipo plano (`shigley-tikz.sty`). No se emiten ni se copian como vigentes: cada una se rehace con la skill `memoria-calculo` (plantilla del departamento, una por unión) al recalcular con V19.
- Últimas versiones de cada memoria y en qué chat están: `memorias/INDICE.md` § Últimas versiones en chats.

## 14. Artefactos (9 dic)
- Los 10 artefactos accesibles pasaron a la plantilla de estilo única: logo y verde Laurus, selector claro/oscuro, fórmulas en LaTeX y leyenda «A VERIFICAR (D-30)» (D-51). Solo estilo: textos y números sin cambios. Detalle y links en `artefactos/INDICE.md`; handoff `handoffs/2026-12-09_marca-artefactos.md`.
- «Unión superior: soluciones (23 nov)» y «Testera del carro del redler (24 nov)» se borraron por obsoletos (responsable, 9 dic).
- Criterios confirmados por el responsable (9 dic): los dibujos «en amarillo» siguen en amarillo; los rótulos cortos de visores 3D y SVG quedan en texto; los botones activos de Testera, Mecanismos y Brida BLT conservan su estilo.
- Aprobado y en pausa: pasar también la redacción (no solo las fórmulas) a tipografía LaTeX. Cambia la plantilla de estilo; se retoma cuando el responsable lo pida (hoy se trabaja un tema a la vez).
