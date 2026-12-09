# Nómade · Scrapper — Handoff maestro

**Actualizado:** 9 dic 2026 · **Responsable:** Federico Allegri
**Cómo leerlo:** por cada sistema, qué está definido, qué verifica, qué se descartó (detalle en `DESCARTES.md`) y qué falta. El detalle completo, con tablas por memoria, está en `handoffs/2026-12-08_base/` (A puente y testera, B uniones, C vías y carro, D chats).

> **TODO A VERIFICAR (decisión D-30, 8 dic 2026).** Ningún cálculo de este subproyecto está vigente para emitir: fatiga del puente, barras, uniones abulonadas y soldadas, bridas, unión central, rueda–riel, antivuelco, vía, riel del carro, carro, contrapeso, carro–redler y cinta–puente. Cada "verificaba" de abajo es con cargas anteriores a V19. Pasa a "verifica" recién cuando se recalcula con las 14 corridas V19 de Drive › Datos RISA, bajo las normas de trabajo 2.0 (cláusulas leídas, aritmética por código, revisión independiente) y la memoria nueva entra al repo.

## 0. Lo que hay que saber antes de tocar nada

1. **Qué es.** Puente reticulado de 20,5 m de luz y 1,85 m de alto que se traslada sobre dos rieles de piso y lleva la cinta de arena. Arriba rueda el carro del redler (recuperador de cangilones, de un tercero) con su contrapeso. Son dos equipos iguales; primero se arma uno. Se desarma y se muda cada mes.
2. **Cargas vigentes.** Solo las 14 corridas RISA V19 de `datos-risa/V19/` (copia comprimida del Drive, D-31): 7 posiciones del carro × contrapeso 27,5 y 40 kN. El 8 dic a la noche se recalcularon con V19 casi todas las memorias, en tres sesiones en paralelo: la lista con la última revisión de cada una y dónde está es `memorias/INDICE.md`. **Siguen con cargas viejas:** carro, contrapeso, carro–redler, rueda–riel y garra del carro, y nudos en IDEA. Todo sigue "a verificar" (D-30) hasta revisarlo bajo las normas 2.0.
3. **No hay más corridas del modelo integrado de RISA.** Solo se puede correr el modelo del carro y el redler solos.
4. **Dónde está la última versión de cada memoria:** `memorias/INDICE.md`. Seis están en el repo; las de uniones siguen en el chat «IDEA Statica y RISA 3D».
5. **Restricciones permanentes:** sin ensayos (solo inspección visual); taller sin fresado, sin curvado y sin agujerear macizos; un solo bulón en todo el puente (M20×60 10.9); toda pieza roscada F-36, el resto F-24; nunca se acepta barrido de rosca; prohibido excavar; la testera comprada no se modifica.

## 1. Puente (estructura)

- **Definido:** cordón inferior 120×120×6,35; riel del carro HEB 120; diagonales, transversales y pórticos extremos 80×80×6,35; montantes y cruces 50×50×4,75; cruces en X en las cuatro caras; F-24. Dos mitades de ≈ 3,3 t. Sin contraflecha (las chapas de la unión central ya estaban hechas).
- **Cargas anteriores** (memoria puente ISO 5049-1 Rev. 0, 25 nov): barras 67 %, pandeo 66 %, soldaduras 79 %. La punta del redler baja 20,7 mm en servicio (luz libre 30 mm).
- **V19 (memoria puente ISO 5049-1 Rev. 2, 9 dic, A VERIFICAR):** con la rueda móvil sobre el riel, todas las barras verifican la resistencia (§5.3, ν una sola vez): máximo 0,88 en el riel HEB fuera del empalme central (Shigley n = 1,71 ≥ 1,5); el resto ≤ 0,57. El tramo del empalme central (x = ±63) toma hasta 136 kN de corte con la rueda a 520 mm: lo verifica el hilo de nudos (U4) con `memorias/puente-iso5049/rev-2/empalme_riel.json`.
- **Rev. 1 (8 dic):** tensión combinada 69 % (riel HEB 120); estabilidad por CIRSOC 301 87 % (riel HEB 120); en el caso excepcional las ruedas de un riel se levantan: tiro de 9,5 kN por rueda, lo toman las garras. V19 respecto de V18: el puente es 125 mm más largo, la junta central tiene doble columna y el riel HEB toma 60 % más de compresión (319 kN en la junta, nunca tracción).
- **Falta:** nudos montante–riel, extremo superior con refuerzo y punta en voladizo; el cruce de diagonales está soldado en el CAD y no tiene nudo en RISA.

## 2. Fatiga

- **Definido:** soldadura de calidad especial (K3) en todo, con inspección visual al 100 %. Los casos de detalle se asignan por geometría, pieza por pieza. Operación: 10 años, 13 locaciones por año, 4 pozos, 168 etapas.
- **Cargas anteriores:** con K3, máximo 76–80 % (fatiga Rev. 2).
- **Riel HEB NO VERIFICA a fatiga con la rueda móvil (Rev. 9, D-44, 9 dic, A VERIFICAR):** extremos de R-ALA 1,80 (441, K4) y topes soldados 1,17 (344, K3); R-AL 0,63. κ sale de estados reales (rueda corrida hasta mitad de camino a la posición RISA vecina). **Propuesta** (artefacto "Riel HEB del carro: fatiga y propuesta"): topes engrapados sin soldar (W0), extremos de R-ALA chaflanados y amolados (341, K3) y 20 montantes intermedios por riel: R-ALA 0,89, topes 0,68. Ninguna medida sola alcanza. **Fede adoptó topes sin soldar + R-ALA 341, sin montantes (D-45): R-ALA queda en 1,03, sin cerrar.** Con 8 montantes por riel solo bajo las R-ALA críticas daría 0,97 (no decidido). Validación contra RISA en los extremos R-ALA (movil_val_rala.py): error de la flexión local ≤ 12 MPa; el pico está en tramos donde ninguna corrida pone rueda (p. ej. −9 288 a −8 263). Pendientes de la revisión independiente: empalme del riel modelado continuo (S-044), fatiga por corte del alma (tablas 22–24), soldadura de montantes al ala inferior con la rueda móvil, curva W0 digitalizada.
- **V19 (fatiga de barras Rev. 9, 9 dic, A VERIFICAR), clase C con K3, en las 7 posiciones de RISA:** riel HEB 0,99 en el extremo de la ranura R-ALA del L300 (caso 441, K4), 0,98 bajo la rueda del carro y 0,95 en la envolvente de los topes laterales; salientes 0,85, cordón 0,83, montantes 0,70, Pratt 0,48. La Rev. 8 no veía el pico bajo la rueda: RISA da solo 5 estaciones por barra física y la Rev. 9 reconstruye por equilibrio los nudos intermedios.
- **Apoyos fijos de la cinta en el centro (M646/M648, decisión de Fede 9 dic):** con la fuerza longitudinal de RISA pasada de la punta al centro, poste y saliente del centro verifican a fatiga (≤ 0,35). El rozamiento (μ = 0,25, caso II, en fatiga solo control) con la suma sin compensar mitades da 2,38 en la base del poste: rige la memoria de la unión cinta–puente, criterio de suma a decidir por Fede.
- **Ciclos:** barrida del carro 5,2 × 10⁵ y entrada a la pila 1,3 × 10⁷ (Rev. 7). La Rev. 9 muestra que la barrida queda en clase C (N > 6 × 10⁵) para cualquier frente de pila menor que 22,4 m, así que el frente de 1 m ya no gobierna la clase (S-026).
- **Clase:** la Rev. 9 recomienda C en todo según ISO 5049-1 §7.2 (texto leído). Decide Fede (interpretación 3).
- **Fatiga Rev. 3 (otra sesión, 0,89):** reemplazada por la Rev. 9; la causa de la diferencia no se pudo determinar porque el archivo está en el proyecto clásico.
- **Falta:** decisión de clase y de rozamiento; topes laterales no modelados en el STEP (S-034, detalle 344, interpretación 10); fatiga local en esquinas de tubo; detalles de nudos (hilo de nudos: G8 da 1,13 en clase C según la Rev. 7 de uniones).

## 3. Testera y traslación del puente

- **Definido:** testera comercial de 80 t, 4 ruedas Ø300 de SAE 1045 con garganta de 100 mm, 4 motores de 7,5 HP con caja 1:30, variador y encoder (de otra empresa). Velocidad máxima 25 m/min.
- **Cargas anteriores:** rueda, eje de 100 mm y arranque con caja 1:30 (memorias del 10–12 nov; rueda–riel Rev. 2).
- **V19 (rueda–riel del puente Rev. 3, 8 dic, A VERIFICAR): desgaste 112 % con clase de utilización T8, no verifica** (contrapeso 40 kN); carga máxima 93 %. Hay que calcular la clase real del mecanismo de traslación con las horas de uso y leer FEM 2.131 tabla T.4-2.4.1.5 (no se leyó en esa sesión).
- **Datos medidos del plano del proveedor (1 dic):** bajo las paredes de la testera quedan 31 mm libres sobre la cabeza del riel (45 mm en el ancho interior); eje de rueda a 150 mm; 5 mm de luz por lado entre pestaña y chapa; 4 posiciones posibles de motor.
- **Falta:** confirmar con el proveedor si la banda de rodadura es de Ø250 o Ø300 (**con Ø250 la rueda no verifica**), el material de la rueda, cómo transmite el reductor y la relación total; entre ejes real, freno y variador; planos de agujeros para el fabricante; garra antivuelco del puente contra el A75, sin diseñar.

## 4. Unión central entre mitades (desarmable)

- **Definido:** llaves en horquilla (chapa de ½″ de una mitad entre dos de ¼″ de la otra), sin bridas, sin granallar. Larguero inferior: 8 M20 en chapas pasantes soldadas dentro del tubo, en ranuras hechas a mano. Columnas: dos llaves. Riel HEB: empalme con chapa interior roscada de 1¼″, bulones desde afuera, rieles a tope; en cada rearmado se cambian chapa roscada y bulones. Chapas ya fabricadas.
- **V19 (8 dic, en el chat «IDEA Statica y RISA 3D», A VERIFICAR):** junta del larguero Rev. 5 (deslizamiento 42 %, chapa 80 %); llaves de columnas Rev. 1 (≤ 15 %); empalme del riel Rev. 1 (aplastamiento 98 %). **La cota del empalme del riel sin contacto entre extremos da 107 %: no verifica; con los rieles a tope sí.**
- **Falta:** las dos columnas de bulones del larguero están a 40–56 mm, menos que lo que pide la norma (chapas ya cortadas: decisión pendiente); confirmar el calce a tope del riel en el CAD (de eso depende el 107 %).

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

- **Definido:** riel de grúa A75; todo simplemente apoyado sobre la tosca (admisible 2 kg/cm²), sin excavar ni lastre; tope de fin de vía apretado al riel.
- **Recomendado, sin cerrar:** durmiente corto de hormigón a medida, 1080×260×260 cada 350 mm, sin anclajes: tosca 67 %, ≈ 25 M ARS por sistema (memoria vía Rev. 5).
- **V19 (vía Rev. 6, 8 dic):** D1 tosca 71 % (caso I sin ν, criterio 70 %), riel 74 %; D2 tosca 63 %, riel 71 %. D1 queda en el límite: elegir D1/D2.
- **Falta:** cotización del durmiente; confirmar que la rueda queda a ≥ 1,0 m del extremo del riel.

## 8. Riel del carro (sobre el puente)

- **Definido:** barra maciza □2¼″ SAE 1045 laminada sobre el HEB 120; topes laterales de cuadrado ⅝″. **Desde el 7 dic: el riel tiene que ir sujeto también en vertical.**
- **Estado:** topes Rev. 1 (8 dic, V19): 0,69 a fatiga con K3. Rueda Demag sobre la barra 75–90 % con cargas anteriores; con V19 la carga de rueda sube 10–17 % y la lateral 66 % (16,3 kN): sin recalcular.
- **Detalle definido (1–2 dic):** topes de cuadrado ⅝″ × 200 en pares cada 500 mm, filete de 7 mm de garganta por afuera y en las puntas; topes de punta de 300 mm; 168 piezas por puente; luz de 6 ± 2 mm entre barras en la junta central; barra pedida enderezada. Planos del riel del carro Rev. 3 (2 dic). Los topes no pueden salir del tubo 120×120×6,35: no verifican.
- **Sujeción vertical (7 dic, sin cerrar):** retención positiva también en vertical; no se acepta sumar 1,35 t por puente (riel A55 descartado). Última propuesta, que al responsable le gusta: grapa hecha con recortes del tubo 120×120×6,35 y bulón M12, con una placa del otro lado soldada al HEB; cada grapa se corre hasta 250 mm para caer entre topes. Desde el 7 dic se acepta evaluar agujerear la barra y el ala del HEB.
- **Falta para pasar a planos:** carga de diseño de la retención (propuesta: dos veces el peso); confirmar que la barra 1045 se puede agujerear (Ø22, 6 agujeros por media barra); ancho plano real de las paredes del tubo; largo real de cada HEB en el CAD; altura de pestaña de la rueda (supuesta 15 mm); radio del canto de la barra (supuesto 3 mm).

## 9. Carro del redler y contrapeso

- **Definido:** 4 bloques de rueda Demag DRS 200 (2 motrices); testera del carro de diseño propio en cajón; garras antivuelco bajo el ala del HEB; contrapeso de losas de hormigón regulable (35–40 kN) en canasto soldado al carro; el carro se adapta a los puntos de unión del fabricante del redler.
- **Cargas anteriores (A VERIFICAR):** soporte del contrapeso 50–69 %; garra 54 % (memorias carro Rev. 4 y contrapeso Rev. 0). Rueda del carro sobre la barra: 75 % (rueda–riel Rev. 2, 1 dic), con margen hasta 62,3 kN por rueda; clase de utilización del carro T3, calculada con la operación real. Con V19 la rueda da 51,3 kN (casos I y II) y 60,3 kN (caso III), dentro del margen, y la garra sube 22 % (46 kN): sin recalcular. En RISA V19 los tubos 80×80 del carro siguen en 4,763 mm (proyecto: 6,35).
- **Diseño de detalle (1–2 dic):** testera del carro en cajón (A = 11 316 mm²), marcos del carro en ±640 mm (modificable), canasto del contrapeso soldado al carro con parantes soldados a los anillos y sin vigas de cuelgue; el canasto pasa al costado del puente con 290 mm de luz; contrapeso 39,2 kN máximo y 37,85 kN nominal. Redler, carro y contrapeso se desmontan cada mes: falta la secuencia. Planos de testera y canasto Rev. 1 (2 dic). El visor 3D del artefacto todavía muestra el canasto colgado viejo.
- **Falta:** verificación del carro como se va a construir; peso actualizado del redler (≈ +430 kg); planos del canasto soldado; memoria de la testera del carro; topes y paragolpes.

## 10. Uniones con terceros

- **Carro–redler:** la propuesta del fabricante (un M20 por unión) no verifica (desliza, hasta 217 %). Propuesta propia: 4 M20 10.9 y placa de 1″, verifica (72 %) y regula la altura en forma mecánica (memoria Rev. 0, 7 dic). Falta cerrar con el fabricante y el análisis de su cartela.
- **Cinta–puente:** 22 apoyos; poste 80×80×6,35 soldado en todo el perímetro, sin diagonal; 20 deslizantes con M20 10.9 sin pretensar en agujero ovalado 22×50 y arandela-placa de 8 mm, y 2 fijos pretensados en la punta del puente; cubrejuntas iguales en los 22; asiento y chapa vertical de ½″; cinta a 183 mm sobre la transversal; el contacto entre el alma de la cinta y la chapa vertical se toma repartido. Filete de calidad especial obligatorio. Falta confirmar: posición del par fijo (−119 mm en el STEP contra −63 en RISA) y acceso de la llave a la tuerca dentro de la U. V19 (memoria Rev. 2, 8 dic): estática 79 %, fatiga 0,95 (poste fijo, F1). Falta el modelo en IDEA.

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
