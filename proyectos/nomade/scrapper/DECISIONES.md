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
| D-TR1 | 9 dic | Factores | En todo cálculo se identifica cada factor (ν, νT, φ, etc.), por qué entra y si corresponde; se dice si verifica con el factor aplicado y se muestra el factor final sin factores (Fede, hilo Traslación). Prefijo TR para no chocar con los D-51 en adelante de otras ramas |
| D-TR2 | 9 dic | Topes y grapa | No hay modelo comercial: los topes de fin de vía y del carro y la grapa del riel del carro se diseñan. Como están en diseño, se proponen y calculan sin preguntas definitorias (Fede, 9 dic) |
| D-TR3 | 9 dic | Testera del puente | Transmisión: caja 1:30 y corona–piñón Z58/Z38 módulo 5 (relación 45,79) |
| D-TR4 | 9 dic | Traslación | Carrera de cada movimiento del puente al atacar la pila: 1 m (cierra S-036) |
| D-TR5 | 11 dic | Datos de entrada | Cargas finales: RISA V19_V2 con contrapeso de 35 kN (Fede, 9 dic). Copia comprimida en `datos-risa/V19_V2/`; la posición DERECHA-CENTRO solo existe en V19_V2_Roz (con rozamiento cinta–puente en el caso II) y se usa esa |
| D-TR6 | 11 dic | Carro | Posibilidad, no decidida: cabezales o testeras FORVIS en lugar de los bloques Demag. Evaluar si se adaptan a la barra □2¼″ o si el riel ASCE 60 (para el que están pensados) resuelve problemas del riel del carro. Fede espera la cotización con datos técnicos |
| D-TR7 | 11 dic | Testera y norma | La cotización FORVIS Z10710 es referencia para futuros puentes (posible testera más chica: 26 t admisibles contra 15 t necesarias). Para el carro, FORVIS puede cambiar la garganta de la rueda (nota 4.3): se mantiene la barra □2¼″. No se migra a CMAA: rige FEM 2.131/2.132 y CMAA 70/74 entra como control si Fede la consigue (propuesta, a confirmar) |
| D-TR8 | 11 dic | Vía | Se acepta el modelo de riel sobre apoyos elásticos de la vía Rev. 6 como verificación de componente: RISA no modela la vía y el modelo solo reparte las cargas de rueda de RISA sobre los durmientes. No contradice D-46 (Fede, tarjeta del 11/12) |
| D-TR9 | 13 dic | Operación | Requisitos de servicio R-01 a R-16 fijados por Fede (`operacion/REQUISITOS.md`): 5 años, 13 locaciones/año, 210 etapas en 27,6 d a 24 h, 48 h de montaje y desmontaje, 20 m/min puente y carro, rampa 10 s, pasada 1 m × 0,74 m, ρ 1,5 (volumen) / 1,6 (cargas), E70. Las horas de traslación salen de correr el simulador Rascador ST de FLB con esos requisitos: puente 10 035 h (T6), carro 7 207 h (T6). Reemplazan a S-026, S-036 y S-037. |
| D-TR10 | 14 dic | Rueda–riel | Fede: «la rueda se verifica para las combinaciones que la norma pida». FEM 2.131 §4-2.4.1 toma Pmean de los casos de carga I y II sin el ν de ISO: se usan las cargas de RISA divididas por ν. Clase del mecanismo T6 (10 035 h, R-01 a R-10). Rueda–riel puente Rev. 7.
| D-TR11 | 14 dic | Motores | Adherencia rueda por rueda (cada rueda transmite F/4). Rige ISO 5049-1 §3.3.4 μ 0,25; FEM 2-2.3.4 μ 0,20 de control. FEM 3-7 μ 0,14 no aplica (arrastre por viento). Motores TEM MS112M1-4, 5,5 kW, 1440 rpm, η motor 83,4 % (Fede). Motores Rev. 2.
| D-TR12 | 14 dic | Motores | Fede aprueba las interpretaciones de motores Rev. 2: fuerza = ΣZ de RISA / ν; el caso III (bloqueo) no es demanda del motor; límite = par nominal. SAE 1045 de la rueda del puente definido (Rm 570 sigue a verificar; no cambia el resultado entre 500 y 600 MPa).
| D-TR13 | 14 dic | Tope fin de vía | Concepto A: tope abulonado al patín del A75 rediseñado (postes de 400 a lo largo del riel, taco bajo, barra 1½″, bulones a 60 del extremo); B (bloque de hormigón ≈13,5 t) descartado por peso en cada mudanza. Interpretaciones de Rev. 1: I-1 bloqueo ISO §3.3.4 caso III sin efecto paragolpes (aprobada); I-2 una testera sola contra el tope NO se considera («no debería suceder»): F = 0,25·(2 ruedas del riel) = 44,2 kN; I-3 escalado σa/σw en filetes (aprobada); I-4 μ 0,30 con caras cepilladas y desengrasadas en cada mudanza (aprobada); I-5 rechazada: F-24 con los valores de la IRAM-IAS U 500-503, no como Fe 360; I-6 criterio siempre: rompe antes el bulón que la rosca. | Fede, tarjetas y mensajes 14/12 |
| D-TR14 | 14 dic | Tope fin de vía | Interpretaciones del tope Rev. 2: I-7 σw de ISO tabla 10 para F-24 con la peor (menor) relación σw/Rp de la tabla, la del Fe 430 (0,556 × 225 = 125 MPa), por pedido de «la peor»; I-9 aprobada: N_a de ISO tabla 16 con el hueco de 10,7 mm bajo la barra (extrapolación). I-8 aprobada: palanqueo con placa rígida y control por Kulak §17.5 ec. 17.5 (Q = 0 con placa de 1½″). Fede 14/12 13:15. | Fede, 14/12 13:10 |
| D-TR15 | 14 dic | Memorias (todo el proyecto) | Aplica D-95 (rama del hilo CalcBook, PR #35): memoria definitiva, sin historia; una línea por revisión; las memorias de traslación no emitidas salen como Rev. 0. Historia y lecciones de traslación en `ITERACIONES.md`. Las carpetas `rev-N` quedan como antecedente interno (Fede, 14 dic 15:17) |
| D-TR16 | 14 dic | Formato de toda memoria | Aplica D-89 (formato C), D-95 (definitiva) y D-96 (redacción) a todas las memorias de traslación; estándar en `herramientas/calcbook/metodologia/ESTANDAR-MEMORIA.md`. Pasado a normas §7.2 y §7.7–7.11 y a la skill memoria-calculo para todo el departamento (Fede, 14 dic 15:26: «si falta agregar algo de esto a las reglas, agregalas») |
| D-51 | 9 dic | Artefactos | Estilo de todos los artefactos: verde de marca Laurus; en tema oscuro el acento es el verde claro de la marca #80C342 (no el amarillo); cada artefacto lleva selector claro/oscuro; toda fórmula va en LaTeX renderizado (MathJax). Pedido del responsable en el hilo «Marca en artefactos». Confirmado el 9 dic: el resaltado de los dibujos que dicen «en amarillo» sigue en amarillo y los rótulos cortos de 3D y SVG quedan en texto |
