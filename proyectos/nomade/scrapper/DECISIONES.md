# Nómade · Scrapper — Decisiones vigentes

Solo lo vigente. Lo reemplazado está en `DESCARTES.md`. Historial textual completo: `memoria-inicial/`.

| ID | Fecha | Tema | Decisión |
|---|---|---|---|
| D-01 | oct | Traslación | Accionamientos eléctricos con reductor; garras antivuelco en las dos traslaciones |
| D-02 | 30 oct | Puente | Solo testeras sobre riel, sin apoyos intermedios |
| D-03 | 12 nov | Testera | Comercial de 80 t, tal como viene; garganta de 100 mm |
| D-04 | 12 nov | Perfiles | HEB 120; 80×80×6,35; 50×50×4,75; cordón 120×120×6,35 |
| D-05 | 13 nov | Bridas | Placas abulonadas ⅝″; cartelas y verticales ½″ |
| D-06 | 16–17 nov | Unión central | Llaves en horquilla sin bridas, sin granallar; 8 M20 en el larguero; chapas pasantes soldadas dentro del tubo |
| D-07 | 18 nov | Bridas a la testera | Doble placa con base roscada soldada a la testera, filete de 10 mm |
| D-08 | 20 nov | Cargas | Modelo RISA con el redler integrado; desde el 7 dic, solo Drive › Datos RISA (V19) |
| D-09 | 23 nov | Empalme del riel | Bulones desde afuera, chapa interior roscada de 1¼″; se cambian chapa y bulones en cada rearmado |
| D-10 | 23 nov | Operación | Desarme mensual |
| D-11 | 25 nov | Soldadura | Calidad especial (K3) en todo; solo inspección visual |
| D-12 | 25 nov | Piso | Tosca admisible 2 kg/cm²; sin lastre; sin más corridas del modelo integrado |
| D-13 | 26 nov | Vía del puente | Riel A75; sin excavar; durmiente a medida |
| D-14 | 26 nov | Unión central | Rieles HEB a tope; no se rosca nada más |
| D-15 | 26 nov | Riel del carro | Macizo □2¼″ sobre el HEB 120 |
| D-16 | 26 nov | Carro–redler | El carro se adapta a la unión del fabricante |
| D-17 | 25 nov–2 dic | Contrapeso | Hormigón regulable, canasto soldado al carro |
| D-18 | 27 nov | Cinta–puente | Postes 80×80, saliente 50×50, misma unión en todos los apoyos |
| D-19 | 1 dic | Roscas | Nunca se acepta el barrido; factor grande; área nominal |
| D-20 | 1 dic | Rueda–riel | Solo ISO 5049-1 + FEM 2.131/2.132; Shigley de control |
| D-21 | 1 dic | Bulones | M20×60 10.9 en todo el puente; agujeros sin rosca en la testera |
| D-22 | 1–2 dic | Topes | Fin de vía apretado al A75; riel del carro con cuadrado ⅝″ |
| D-23 | 4 dic | Cinta–puente | Retención con M20 sin pretensar en agujero ovalado; 2 apoyos fijos pretensados. Clase de fatiga: ver D-49 |
| D-24 | 7 dic | Cinta–puente | Se mantienen las cubrejuntas |
| D-25 | 7 dic | Riel del carro | Tiene que ir sujeto, no simplemente apoyado |
| D-26 | 7 dic | Material | Toda pieza roscada F-36; todo lo demás F-24 |
| D-27 | 7 dic | Uniones | Orden: ISO 5049-1, después CIRSOC/AISC, Shigley de control; una memoria por unión |
| D-28 | 8 dic | Vía | No se hace ensayo de placa en la tosca |
| D-29 | 8 dic | Uniones | CIDECT 3 y 8 salen como criterio. La pared de los tubos se verifica por CIRSOC 301 / AISC 360-22 (capítulo de uniones de tubos) |
| D-30 | 8 dic | Todo | Todo lo calculado queda "a verificar" hasta recalcular con RISA V19 bajo las normas de trabajo 2.0 |
| D-31 | 9 dic | Cargas | Las 14 corridas RISA V19 se guardan comprimidas en el repo (`datos-risa/V19/`): es la copia que leen los hilos. Excepción a normas §14.1; el original sigue en Drive (D-50) |
| D-32 | 9 dic | Modelo RISA | Las 14 corridas V19 son con P-Delta y sin barras que trabajen solo a tracción. No se superponen ni se escalan combinaciones |
| D-33 | 9 dic | Modelo RISA | Las posiciones «RUEDA IZQ – CENTRO DERECHO» y «RUEDA DER – CENTRO IZQUIERDO» son posiciones adicionales del carro, agregadas para buscar un caso más crítico. Entran en la envolvente y en el ciclo de fatiga |
| D-34 | 9 dic | Fatiga | El redler vuelve vacío: cuando el puente retrocede no queda arena que rascar. La traslación del puente (entrada a la pila) cuenta como ciclo de fatiga del puente |
| D-35 | 9 dic | Fatiga y nudos | Dos hilos separados: fatiga de barras del puente, y fatiga más verificación completa de todos los nudos |
| D-36 | 9 dic | Geometría | Tubos 50×50: espesor 4,75 mm (el 4,8 del STEP es de modelado). El cruce de diagonales va soldado en todo el perímetro, como en el CAD |
| D-37 | 9 dic | CAD | STEP de referencia en `cad/` (exportado el 7 dic) |
| D-38 | 9 dic | Traslación | Entrada a la pila: por cada barrida el puente hace 1 arranque hacia adelante (ataca la pila) y 1 hacia atrás; el redler se reposiciona y el puente vuelve a atacar. Son 2 movimientos del puente por barrida (≈ 1,04 × 10⁶ en la vida). El carro hace un movimiento en U a lo largo del puente |
| D-39 | 9 dic | Testera | La rueda de la testera tiene Ø300 exterior (pestañas) y banda de rodadura Ø250 (coincide con el STEP «TS80 - Rueda»). FEM se aplica con la banda |
| D-40 | 9 dic | Traslación | La velocidad para el factor C1 de FEM se elige a conveniencia: se usa 25 m/min (lado seguro) |
| D-41 | 9 dic | Vía | El límite de uso de la tosca sube de 70 % a 80 %; D1 (cada 350 mm) y D2 (cada 300 mm) quedan posibles. La elección es de costo |
| D-42 | 9 dic | Riel del carro | Carga de diseño de la sujeción vertical: a priori 2 veces el peso de la barra, salvo que el carro pueda levantarla. Agujerear la barra 1045: a definir (en espera) |
| D-43 | 9 dic | Carro | Velocidad máxima del carro: 20 m/min |
| D-46 | 9 dic | Método | Verificación analítica por norma con los esfuerzos de RISA V19 tal como salen del reporte, y nada más. No se arman modelos propios para completar a RISA (rueda móvil, viga continua, superposiciones). Si falta una posición del carro o una sección de reporte, se pide la corrida de RISA. FEA solo si hace falta, después del analítico y con acuerdo de Fede. Deja sin efecto la rueda móvil del hilo de fatiga (numerada D-44 en su rama) |
| D-47 | 9 dic | Datos de entrada | Todo lo de RISA y de IDEA StatiCa sale de la carpeta de Drive `10.03-Scrapper\RISA` (Unidades compartidas › Ingeniería › Proyectos › 10-Frac-sand Silo). Es el original; cómo se lee: D-50 |
| D-48 | 9 dic | Fatiga del riel del carro | La rueda del carro nunca queda sobre el extremo de la ranura del riel HEB: ahí va un tope. Las posiciones del carro corridas en RISA V19 cubren el recorrido real; no se agregan posiciones intermedias ni se evalúa la rueda sobre ese extremo. Cierra el hallazgo H-01 de la revisión independiente de la fatiga de barras Rev. 9 |
| D-49 | 9 dic | Fatiga | La clase de fatiga (grupo de ISO 5049-1) no se supone: se determina analizando el funcionamiento real del equipo (ciclos y movimientos de D-34 y D-38) con la cláusula de la norma leída. Vale para barras, nudos y la unión cinta–puente. Reemplaza la "clase B" de D-23 y la "clase C" usada en la fatiga de barras |
| D-50 | 9 dic | Datos de entrada | Se lee de donde mejor pueda leer Claude: si el dato tiene copia en el repo (`datos-risa/V19/`, `cad/`, memorias), se usa la copia; lo que no está en el repo (IDEA StatiCa, otros archivos de RISA) se lee de la carpeta de Drive de D-47, y si se usa se anota archivo y fecha. Si la copia y el original difieren, manda Drive y se avisa |
| D-89 | 14 dic | Memorias de nudos | El formato C (`herramientas/calcbook/formato-memoria/g8c.py`, cartela G8 del nudo A) es la metodología, el diseño y el formato de la memoria de todos los nudos: plantilla de la oficina con la anatomía de CalcBook (resumen con DCR, demanda por interfaz, un chequeo por modo de falla con cabecera, pasos con esquema de línea y la magnitud en rojo) y la guía `herramientas/calcbook/metodologia/README.md`. Fede, 14 dic 10:24 ART. Numerado D-89 porque D-51 a D-88 están en ramas de otros hilos sin mergear |
| D-90 | 14 dic | Memorias de nudos | Demanda en cartelas de nudo por el método de fuerza uniforme del Manual AISC 15.ª ed., parte 13 (ec. 13-1 a 13-19). Reemplaza al reparto elástico del grupo en L (I-B6 de la Rev. 0 del nudo A) |
| D-91 | 14 dic | Memorias de nudos | Si la geometría no cumple la ec. 13-1, el momento va a la interfaz más rígida. En la cartela G8 del nudo A es la del cordón (β = β̄, M_b = V_b(α − ᾱ), Manual 15.ª ec. 13-15 a 13-17). Interpretación I-C1, confirmada por Fede |
| D-92 | 14 dic | Norma de los nudos del puente | Las memorias de nudos del puente las rige AISC 360-22 (resistencias con φ, formato C de D-89); ISO 5049-1 va lado a lado como control. Para los nudos del puente reemplaza el orden de D-65/D-66 (ISO rige, AISC control). Pendiente: esquema de factores para comparar los esfuerzos de RISA (ya ×ν de ISO) contra φRn. Motivo: elección de Fede (tarjeta, 14 dic 10:45 ART), misma base que D-93. |
| D-93 | 13 dic | Norma base de lo que está en diseño y de la app de memorias | ISO 5049-1 para cargas, casos y fatiga; AISC 360-22 para resistencias; ISO lado a lado como control. Aplica a carro, testera del carro, contrapeso, garras antivuelco y al motor de memorias. Motivo: elección de Fede (tarjeta, 13 dic 17:51 ART); el detalle está en herramientas/calcbook/analisis-calcbook.md. |
| D-94 | 14 dic | Materiales y consumibles (todo el proyecto) | Chapas: IRAM-IAS U 500-42:2000 F-24, tabla 1: Fy 235 MPa (e ≤ 16 mm), 225 (16 < e ≤ 40), Fu 360 MPa mín. Piezas roscadas: F-36, Fy 355 (e ≤ 16), Fu 490. Tubos (sin costura, dicho por Fede): IRAM-IAS U 500-218:2004 grado I, tabla 2: Fy 205 MPa, Fu 310 MPa; espesor de diseño 0,93·t (AISC 360-22 B4.2: aplica a todo tubo fuera de ASTM A1065/A1085). Electrodo del taller E70 (FEXX 480 MPa). Filete de las cartelas de nudo: 6 mm. Cierra S-B1, S-B2 (el Fu 370 MPa estaba mal: es 360) y S-12 de la memoria del nudo A (rama claude/project-thread-mct6xt). Motivo: Fede 14 dic 10:45 y 14:42 ART (grado I por tarjeta: sin certificado, el grado más bajo de la norma). Si aparece el certificado del tubo, se reemplaza. |
| D-95 | 14 dic | Contenido de las memorias de cálculo (todo el proyecto) | La memoria es el entregable definitivo: no menciona versiones previas, cambios, errores ni iteraciones. La tabla de revisiones lleva solo Rev., fecha y alcance; los supuestos listados son solo los vigentes. El historial se registra aparte como lecciones aprendidas (herramientas/calcbook/metodologia/LECCIONES.md) y en DECISIONES/DESCARTES. Motivo: Fede, 14 dic 15:17 ART. |
| D-96 | 14 dic | Redacción de las memorias (todo el proyecto) | Impersonal, sin nombres de personas ni "responsable"; origen de datos y criterios con vocabulario fijo (Decisión interna, Supuesto, Interpretación, Proveedor, Fabricante, Tercero, Norma); fórmulas solo en bloque; tabla de nomenclatura con unidad y origen; ningún número sin origen; párrafos de hasta tres renglones; entendible por alguien ajeno. Estándar escrito: herramientas/calcbook/metodologia/ESTANDAR-MEMORIA.md. Motivo: Fede, 14 dic 15:26 ART. |
