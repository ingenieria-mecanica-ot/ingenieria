# Nómade · Scrapper — Handoff maestro

**Actualizado:** 8 dic 2026 · **Responsable:** Federico Allegri
**Cómo leerlo:** por cada sistema, qué está definido, qué verifica, qué se descartó (detalle en `DESCARTES.md`) y qué falta. El detalle completo, con tablas por memoria, está en `handoffs/2026-12-08_base/` (A puente y testera, B uniones, C vías y carro, D chats).

## 0. Lo que hay que saber antes de tocar nada

1. **Qué es.** Puente reticulado de 20,5 m de luz y 1,85 m de alto que se traslada sobre dos rieles de piso y lleva la cinta de arena. Arriba rueda el carro del redler (recuperador de cangilones, de un tercero) con su contrapeso. Son dos equipos iguales; primero se arma uno. Se desarma y se muda cada mes.
2. **Cargas vigentes.** Solo las 14 corridas RISA V19 de Drive › Datos RISA (7 posiciones del carro × contrapeso 27,5 y 40 kN). **Recalculadas con V19 el 8 dic** (envolvente de los dos contrapesos): puente global, fatiga de barras, cinta–puente, vía, rueda–riel y topes (`memorias/INDICE.md`). **Siguen con cargas viejas:** unión central, bridas, nudos soldados, nudos IDEA, carro y carro–redler.
3. **No hay más corridas del modelo integrado de RISA.** Solo se puede correr el modelo del carro y el redler solos.
4. **Las últimas memorias están solo en los chats** del proyecto clásico (PDF entregados ahí). Lista en §11. Hay que rescatarlas.
5. **Restricciones permanentes:** sin ensayos (solo inspección visual); taller sin fresado, sin curvado y sin agujerear macizos; un solo bulón en todo el puente (M20×60 10.9); toda pieza roscada F-36, el resto F-24; nunca se acepta barrido de rosca; prohibido excavar; la testera comprada no se modifica.

## 1. Puente (estructura)

- **Definido:** cordón inferior 120×120×6,35; riel del carro HEB 120; diagonales, transversales y pórticos extremos 80×80×6,35; montantes y cruces 50×50×4,75; cruces en X en las cuatro caras; F-24. Dos mitades de ≈ 3,3 t. Sin contraflecha (las chapas de la unión central ya estaban hechas).
- **Verifica** (memoria puente ISO 5049-1 Rev. 0, 25 nov): barras 67 %, pandeo 66 %, soldaduras 79 %. La punta del redler baja 20,7 mm en servicio (luz libre 30 mm). En el caso excepcional las ruedas de un riel se levantan: garras de ≥ 10,6 kN por rueda.
- **V19 (memoria puente ISO 5049 Rev. 1, 8 dic):** §5.3 69 % (HEB M428); estabilidad CIRSOC 301 87 % (HEB); tiro de vuelco 9,5 kN por apoyo.
- **Falta:** nudos montante–riel, extremo superior con refuerzo y punta en voladizo; el cruce de diagonales está soldado en el CAD y no tiene nudo en RISA.

## 2. Fatiga

- **Definido:** soldadura de calidad especial (K3) en todo, con inspección visual al 100 %. Los casos de detalle se asignan por geometría, pieza por pieza. Operación: 10 años, 13 locaciones por año, 4 pozos, 168 etapas.
- **Verifica:** con K3, máximo 76–80 % (memoria fatiga Rev. 2 en docs; Rev. 7 citada en chats). Con filete común no verifican 19 extremos.
- **V19 (fatiga barras Rev. 8, 8 dic), clase C K3:** HEB 0,93 (M431), salientes 0,85, cordón 0,83. Con K4: 41 puntos > 1. Alternativa clase B/C (Rev. 7, sin aprobar): 0,74.
- **Falta:** decidir el criterio de clase (C registrado o B/C); aprobar 3 interpretaciones (tensión en el pie del cordón, ancho de reparto en cartelas, clase de ciclos B o C); fatiga local en extremos de ranuras y esquinas de tubo; recalcular con V19.

## 3. Testera y traslación del puente

- **Definido:** testera comercial de 80 t, 4 ruedas Ø300 de SAE 1045 con garganta de 100 mm, 4 motores de 7,5 HP con caja 1:30, variador y encoder (de otra empresa). Velocidad máxima 25 m/min.
- **Verifica:** rueda, eje de 100 mm y arranque con caja 1:30 (memorias del 10–12 nov; rueda–riel Rev. 2 en chats).
- **V19 (rueda–riel Rev. 3, 8 dic): desgaste 112 % con T8, no verifica** (rueda N392, contrapeso 40 kN); carga máxima 93 %. Hace falta $c_2 \ge 0,90$: calcular la clase T del puente y leer FEM T.4-2.4.1.5.
- **Falta:** datos del proveedor (entre ejes real, freno, variador); planos de agujeros para el fabricante; garra antivuelco del puente contra el A75, sin diseñar.

## 4. Unión central entre mitades (desarmable)

- **Definido:** llaves en horquilla (chapa de ½″ de una mitad entre dos de ¼″ de la otra), sin bridas, sin granallar. Larguero inferior: 8 M20 en chapas pasantes soldadas dentro del tubo, en ranuras hechas a mano. Columnas: dos llaves. Riel HEB: empalme con chapa interior roscada de 1¼″, bulones desde afuera, rieles a tope; en cada rearmado se cambian chapa roscada y bulones. Chapas ya fabricadas.
- **Verifica:** una memoria por unión en chats: junta del larguero Rev. 4 (deslizamiento 54 %, chapa 73 %), llaves de columnas Rev. 0 (< 15 %), empalme del riel Rev. 0 (rosca 58 %). En docs, unión central Rev. 13.
- **Falta:** las dos columnas de bulones del larguero están a 40–56 mm, menos que lo que pide la norma (chapas ya cortadas: decisión pendiente); confirmar el calce a tope del riel en el CAD; recalcular con V19.

## 5. Bridas puente–testera

- **Definido:** base roscada de 1¼″ en F-36 soldada a la testera (filete de 10 mm) + placa del puente con agujeros pasantes; M20×60 10.9 pretensado a 155 kN; agujeros sin rosca en la testera. Tres bridas: lateral, superior y de refuerzo.
- **Verifica:** uniones abulonadas Rev. 5 final (chats): todas verifican; máximo 84 % (deslizamiento de la brida lateral); **rosca con factor 1,86 frente a la rotura del bulón**.
- **Falta:** memoria por unión de las tres bridas en el formato nuevo; método de apriete; garganta real de la soldadura base–testera; respuesta del fabricante de la testera.

## 6. Nudos soldados

- **Definido:** todo lo que está en contacto o a ≤ 2 mm se suelda; cartelas con recorte de 14 mm a 45° sin soldar; cartelas rectas y chapas de cierre del riel ya cortadas, se usan como están.
- **Verifica:** IDEA StatiCa Rev. 3 (25 nov), 10 nudos: soldaduras ≤ 80,5 %. Nudos soldados Rev. 5 (7 dic, chats): uniones directas, cartelas y tubos ranurados ≤ 72 %.
- **Abierto (no son fallas confirmadas):**
  1. Pared superior del larguero inferior, debajo de la cartela donde llegan las diagonales: 138 % con el modelo más conservador de la guía de tubos; IDEA da 58,7 % en ese nudo. Se cierra con V19 y un modelo de elementos finitos, o con refuerzo.
  2. Corte de la pared lateral en los cruces en X (cruces de piso 50×50 y cruce de diagonales): 106–110 % con la lectura literal de una nota de la guía; con la otra lectura no aplica. Es una interpretación a decidir.

## 7. Vía del puente (piso)

- **Definido:** riel de grúa A75; todo simplemente apoyado sobre la tosca (admisible 2 kg/cm²), sin excavar ni lastre; tope de fin de vía apretado al riel.
- **Recomendado, sin cerrar:** durmiente corto de hormigón a medida, 1080×260×260 cada 350 mm, sin anclajes: tosca 67 %, ≈ 25 M ARS por sistema (memoria vía Rev. 5).
- **V19 (vía Rev. 6, 8 dic):** D1 tosca 71 % (caso I sin ν, criterio 70 %), riel 74 %; D2 tosca 63 %, riel 71 %. D1 queda en el límite: elegir D1/D2.
- **Falta:** cotización del durmiente; confirmar que la rueda queda a ≥ 1,0 m del extremo del riel.

## 8. Riel del carro (sobre el puente)

- **Definido:** barra maciza □2¼″ SAE 1045 laminada sobre el HEB 120; topes laterales de cuadrado ⅝″. **Desde el 7 dic: el riel tiene que ir sujeto también en vertical.**
- **Verifica:** rueda Demag sobre la barra 75–90 %; topes 70–75 % a fatiga (memoria topes Rev. 0).
- **Abierto:** cómo sujetarlo. Última propuesta, sin aprobar: grapa en C que abraza el borde del ala con un bulón transversal por la barra. Es la única decisión de diseño sin cerrar que cambia piezas.

## 9. Carro del redler y contrapeso

- **Definido:** 4 bloques de rueda Demag DRS 200 (2 motrices); testera del carro de diseño propio en cajón; garras antivuelco bajo el ala del HEB; contrapeso de losas de hormigón regulable (35–40 kN) en canasto soldado al carro; el carro se adapta a los puntos de unión del fabricante del redler.
- **Verifica:** soporte del contrapeso 50–69 %; rueda al 96–97 %; garra 54 % (memorias carro Rev. 4 y contrapeso Rev. 0).
- **Falta:** verificación del carro como se va a construir; peso actualizado del redler (≈ +430 kg); planos del canasto soldado; memoria de la testera del carro; topes y paragolpes.

## 10. Uniones con terceros

- **Carro–redler:** la propuesta del fabricante (un M20 por unión) no verifica (desliza, hasta 217 %). Propuesta propia: 4 M20 10.9 y placa de 1″, verifica (72 %) y regula la altura en forma mecánica (memoria Rev. 0, 7 dic). Falta cerrar con el fabricante y el análisis de su cartela.
- **Cinta–puente:** 22 apoyos; poste 80×80; 20 deslizantes con M20 sin pretensar en agujero ovalado y 2 fijos pretensados; se mantienen las cubrejuntas. V19 (memoria Rev. 2, 8 dic): estática 79 %, fatiga 0,95 (poste fijo, F1). Falta el modelo en IDEA.

## 11. Memorias vigentes y dónde están

| Tema | Memoria vigente | Dónde |
|---|---|---|
| Puente global | Puente ISO 5049-1 Rev. 1 (V19) | Repo `memorias/puente-iso5049/rev-1` |
| Fatiga | Barras Rev. 8 (V19); soldaduras Rev. 4 | Repo `memorias/fatiga-barras/rev-8`; soldaduras solo chats |
| Uniones abulonadas | Rev. 5 final + criterios Rev. 0 | Solo chats |
| Unión central | Larguero Rev. 4; columnas Rev. 0; empalme del riel Rev. 0 | Solo chats |
| Nudos soldados | Rev. 5 | Solo chats |
| Nudos en IDEA | Verificación de nudos Rev. 3 | Docs |
| Vía del puente | Rev. 6 (V19) | Repo `memorias/via-puente/rev-6` |
| Rueda–riel | Rev. 3 (V19) | Repo `memorias/rueda-riel-puente/rev-3` |
| Topes del riel del carro | Rev. 1 (V19) | Repo `memorias/topes-barra-rodadura/rev-1` |
| Carro | Rev. 4 | Docs |
| Contrapeso | Rev. 0 | Solo chats |
| Carro–redler | Rev. 0 | Docs |
| Cinta–puente | Rev. 2 (V19) | Repo `memorias/union-cinta-puente/rev-2` |

Chat principal de memorias: "IDEA Statica y RISA 3D". Links de todos los chats: `handoffs/2026-12-08_base/D-chats.md`.

## 12. Aclarado el 8 dic con el responsable

1. **Largo de vía:** 24 m por lado; el riel A75 se compra en barras de 12 m (4 barras por sistema). No hay contradicción.
2. **Marcos del carro (±640 o ±730 mm):** sin definir; se puede modificar. Se fija con el diseño de detalle del carro.
3. **Sujeción del riel del carro:** sigue abierta. Para la sujeción se acepta un bulón más chico que M20 (excepción a la regla de un solo bulón: un M20 solo para sujetar no tiene sentido).
4. **Superficies de las uniones:** no se granalla. La memoria global del 25 nov verificaba bulones con caras granalladas; las memorias de uniones posteriores usan rozamiento sin granallar y verifican. Al recalcular con V19, la memoria global se rehace sin granallado.
5. **Ensayo de placa en la tosca:** no se hace.
