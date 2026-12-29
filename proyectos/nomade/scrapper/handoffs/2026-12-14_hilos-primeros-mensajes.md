> **Archivo histórico (9 al 14 dic 2026). No usar:** cita RISA V19, la norma ISO como la que decide y garras en el puente, todo reemplazado. El arranque vigente está en `../HILOS.md`.

# Scrapper — hilos de trabajo y primer mensaje de cada uno

**Fecha:** 9 dic 2026. Un hilo por sistema. Cada hilo trabaja en su rama y actualiza el registro al cerrar (skill `handoff`).

> **Aviso 25 dic 2026.** Los primeros mensajes de abajo son del 9 al 14 dic y citan cargas V19, hoy reemplazadas. Antes de usar uno, leer `ESTADO.md` §0: corridas vigentes, puente terminado (D-140) y propuestas al final de cada memoria (D-141).

## Preámbulo común

Cada primer mensaje empieza con esta línea, que manda al hilo a leer el bloque de abajo:

`Subproyecto Scrapper. Hacé git pull de main, leé proyectos/nomade/scrapper/HILOS.md y seguí su preámbulo común antes de empezar. Decime qué marcas de normas cargaste.`

```
Subproyecto Scrapper (proyectos/nomade/scrapper/). Antes de nada: git pull de main y leé CLAUDE.md, ESTADO.md, DECISIONES.md, DESCARTES.md, supuestos.csv, INTERPRETACIONES-PENDIENTES.md, memorias/INDICE.md y datos-risa/V19/README.md. Decime qué marcas de normas cargaste.
Reglas de este trabajo:
- Método (D-46, normas §6.8): analítico por norma con los esfuerzos de RISA V19 tal como salen del reporte, y nada más. Prohibido armar modelos propios (rueda móvil, viga continua, superposiciones, envolventes entre posiciones). Si falta una posición del carro o una sección de reporte, se declara como pendiente y se le pide la corrida a Fede. FEA solo si hace falta, después del analítico y con su acuerdo.
- Context Mode es obligatorio (normas §12.1): corré ctx_doctor al empezar y decime el resultado. Reportes de RISA, .tex, STEP y toda salida grande se procesan con ctx_execute / ctx_batch / ctx_index; nunca se leen enteros al contexto. Si no lo tenés disponible, avisame antes de seguir.
- No preguntes lo que ya está en el registro. Lo que puedas averiguar solo (ayuda de RISA, normas, CAD, datos), averigualo.
- Carro (D-48): la rueda nunca queda sobre el extremo de la ranura del riel HEB; va un tope. Las posiciones de RISA cubren el recorrido; no se piden ni se inventan posiciones intermedias.
- Clase de fatiga (D-49): no se supone B ni C. Se determina con el funcionamiento real del equipo y la cláusula de ISO 5049-1 leída.
- Lectura de datos (D-50): si hay copia en el repo, se lee la copia; lo demás, de la carpeta de Drive.
- Datos de entrada (D-47): todo lo de RISA y de IDEA StatiCa sale de la carpeta de Drive `G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.03-Scrapper\RISA` (subcarpetas: 1_Sistemas, Archivos Calculo, Archivos Exportados, DatosSURTECNICA, IDEAStatica, Imágenes, Reportes, Verificaciones). Se lee con el conector de Drive o desde la PC. En el repo, `datos-risa/V19/` es copia de `Reportes`. Si un dato no está ahí, se pide; no se genera.
- Cargas: solo datos-risa/V19/ (14 corridas, con P-Delta, compresión positiva). Lectores ya hechos en memorias/_cargas-v19/.
- Geometría: cad/10.03 - Scrapper.STEP.xz (exportado el 7 dic). Medí ahí; no supongas.
- Las memorias V19 del 8 dic son la base: se revisan y se completan con la plantilla del departamento (logo y verde de marca, esquemas tipo plano), no se rehacen de cero. Todo sigue "a verificar" (D-30) hasta pasar la revisión independiente.
- Preguntas: todas juntas, una sola vez, y solo las que el registro no contesta.
```

## 0. Verificación de entorno (primero, antes de cualquier cálculo)

```
Hilo de verificación de entorno. No calcules nada. git pull de main y devolvé una tabla pasa / no pasa con el dato leído:
1. Marcas de normas cargadas (repo y plugin ingenieria) y versión del plugin.
2. node -v (tiene que ser 24.15 o más nuevo) y resultado completo de ctx_doctor. Probá ctx_execute con una cuenta de líneas de datos-risa/V19/SHA256-txt.txt.
3. Skills del plugin ingenieria disponibles (lista) y agente revisor-independiente.
4. Acceso a la PC: listá solo los nombres de C:\ingenieria, de G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.03-Scrapper\RISA y de G:\Mi unidad\02 - Bibliografía Técnica.
5. LaTeX: compilá plantillas/plantilla_memoria.tex sin cambios y decí si sale el logo de la marca en la portada.
6. Python: importá numpy y matplotlib; descomprimí una corrida de datos-risa/V19 y decí cuántas líneas tiene (por script, sin volcarla).
7. Leé el preámbulo de HILOS.md y DECISIONES.md y decime en una línea cada una: D-46, D-48, D-49 y D-50.
Lo que no pase: causa y arreglo propuesto. Guardá el resultado en herramientas/piloto.md por PR.
```

## 9. Marca en los artefactos existentes

```
Hilo de marca. Pasá los artefactos de Nómade listados en proyectos/nomade/scrapper/CLAUDE.md a la plantilla de estilo única (plantillas/plantilla-estilo-artefactos.md, skill artefacto-ingenieria): verde de marca, logo Laurus en el encabezado, misma tipografía. No cambies contenido técnico ni números: solo estilo. Cada artefacto se actualiza en su mismo link y su fuente queda en scrapper/artefactos/<nombre>/index.html. Empezá por el cuaderno de diseño del puente y mostrame ese antes de seguir con el resto. Los que tengan resultados anteriores a V19 llevan arriba la leyenda "A VERIFICAR (D-30)".
```

## Trabajo de los hilos borrados (proyecto Nomade anterior)

- PR #16 (rama `claude/project-thread-7ox5qx`): rueda–riel del puente Rev. 4 y del carro Rev. 3, analíticas por FEM 2.131. El hilo de Traslación lo revisa contra D-38 a D-43 y D-46 y sigue desde ahí.
- PR #15 (rama `claude/project-thread-vb6dtp`): fatiga de barras Rev. 9 y resistencia Rev. 2. Usa la rueda móvil (`movil.py`) y una reconstrucción de esfuerzos entre estaciones (`recon.py`): las dos violan D-46. Sirve solo como referencia de hallazgos; no es base.

## 1. Fatiga de barras del puente

```
No hagas una memoria Rev. 0 nueva: ya existe "Fatiga de barras" Rev. 8 con V19 en memorias/fatiga-barras/rev-8/ (tex, PDF, calc.py y curvas digitalizadas). Tu tarea es la Rev. 9: revisarla y completarla.
Ya definido (no preguntar):
- Combinaciones: caso I (8 a 17) dividido por 1,5, en las 7 posiciones. Incluye las inercias con los dos signos.
- Dos familias de ciclos: barrida del carro y entrada a la pila (avance del puente). Movimientos por barrida: D-38. La traslación del puente cuenta y el redler vuelve vacío (D-34). La cantidad de ciclos se calcula desde esas decisiones, mostrando la cuenta; la Rev. 8 usó 5,2e5 y 1,3e7: revisalos contra D-38.
- Esfuerzos: solo los que reporta RISA en sus secciones y en las posiciones corridas (D-46, D-48). Sin reconstrucciones ni rueda móvil.
- Contrapeso: 27,5 y 40 kN por separado; gobierna el peor.
- Las posiciones "RUEDA ... – CENTRO ..." son posiciones extra para buscar el caso crítico; entran en el ciclo.
- Acero F-24 = Fe 360 de la ISO; K3 en todo; 50×50 de 4,75 mm; cruce de diagonales soldado.
- Alcance: barras del puente (grupos 1_). El carro va en su hilo y los nudos en el hilo de nudos.
A resolver en la Rev. 9:
1. Unificar con la fatiga Rev. 3 de la otra sesión (0,89 contra 0,93 en el riel HEB): encontrá por qué difieren.
2. Clase de fatiga (D-49): determinála con el funcionamiento real del equipo y el texto de ISO 5049-1 leído, mostrando la cuenta. No la supongas.
3. Liberaciones: el reporte no las exporta. Los apoyos de la cinta son 2 fijos (M306 y M308) y 20 deslizantes; no supongas extremos rígidos ahí.
4. Soldaduras a mitad de barra sobre el riel HEB (topes laterales cada 500 mm, rigidizadores, chapas de cierre): sacalas del STEP.
5. Revisión independiente y handoff.
```

## 2. Nudos: fatiga y verificación completa de todos los nudos

```
Tarea: verificación completa, a resistencia y a fatiga, de TODOS los nudos y uniones del puente con V19, una memoria por unión.
Base (8 dic, V19): junta del larguero inferior Rev. 5, llaves de columnas Rev. 1, empalme del riel Rev. 1, bridas a la testera Rev. 1 (lateral, superior y de refuerzo), nudos soldados Rev. 6, criterios de uniones Rev. 0, fatiga de uniones soldadas Rev. 7 y nudos en IDEA Rev. 3 (cargas anteriores). Fuentes y PDF en memorias/uniones-v19/ (sin scripts de cálculo: hay que rehacerlos). Cargas por unión ya procesadas en memorias/_cargas-v19/uniones_datos.json.
Criterio: ISO 5049-1 rige; CIRSOC 301 / AISC 360-22 y Shigley al lado. CIDECT quedó fuera (D-29): la pared de los tubos se verifica por CIRSOC 301 / AISC 360-22 (capítulo de uniones de tubos) o con IDEA.
Puntos que ya se sabe que hay que cerrar:
1. Empalme del riel: la cota sin contacto entre extremos da 107 %. Confirmá en el STEP si los rieles quedan a tope.
2. Pared del larguero bajo la cartela de las diagonales y cruces en X: rehacer por la norma que rige.
3. Nudos en IDEA con V19.
4. Fatiga de cada nudo: detalle asignado por geometría sobre el STEP, pieza por pieza.
5. Inventario: listá todos los nudos del STEP y marcá cuáles no tienen memoria.
Primero el inventario y el plan; después las preguntas.
```

## 3. Testera

```
Tarea: testera del carro del redler (diseño propio en cajón con bloques de rueda Demag DRS 200) e interfaz con la testera comercial de 80 t del puente.
Estado: ESTADO.md §3 y §9. La testera del carro no tiene memoria. De la del puente faltan datos del proveedor (entre ejes real ≈ 2300 mm contra 3000 mm en RISA, freno, variador) y los planos de agujeros para el fabricante.
Diseño hecho el 1–2 dic: cajón con A = 11 316 mm², planos de testera Rev. 1. De la testera del puente (proveedor SLS): confirmar si la banda de rodadura es Ø250 o Ø300 (con Ø250 la rueda no verifica); bajo la testera quedan 31 mm libres sobre el riel.
Entregables: memoria de la testera del carro y planos de agujeros de la testera del puente.
```

## 4. Traslación (rieles, ruedas, vía y motores)

```
Tarea: todo lo que rueda. Vía del puente (riel A75 sobre durmientes), rueda–riel del puente, riel del carro (barra maciza 2¼″ sobre el HEB), rueda–riel del carro, topes y motores.
Estado: ESTADO.md §3, §7 y §8. Memorias V19: via-puente/rev-6, rueda-riel-puente/rev-3, topes-barra-rodadura/rev-1.
Abierto:
1. Rueda–riel del puente: desgaste 112 % con clase T8. Calculá la clase real del mecanismo con las horas de traslación y leé FEM 2.131 (tabla T.4-2.4.1.5).
2. Vía: durmiente cada 350 mm (tosca 71 %, riel 74 %) o cada 300 mm (63 % y 71 %).
3. Riel del carro: sujeción vertical. Propuesta en curso: grapa de recortes del tubo 120×120×6,35 con bulón M12 y placa soldada al HEB del otro lado. Faltan tres confirmaciones (ESTADO.md §8). Con V19 la carga lateral sube 66 % (16,3 kN).
4. Rueda–riel del carro con V19: estaba al 75 % con margen hasta 62,3 kN; V19 da 60,3 kN. Formalizarlo.
5. Topes de fin de carrera y paragolpes.
```

## 5. Carro del redler (incluye el contrapeso desde el 14 dic)

```
Tarea: diseño completo del carro del redler: estructura, uniones con el redler (J1/J2), canasto y contrapeso de hormigón, orejas de izaje y montaje/desmontaje. Todo está sin diseñar (solo el puente está en producción): se proponen opciones simples, se calculan, se muestran en el artefacto «Carro del redler» (único artefacto del carro, HOY / PROPUESTA en 3D) y se cierra cuando las mejores verifican. Fede hace el CAD después.
Registro: handoffs 2026-12-09_carro-redler-pausa.md y 2026-12-09_contrapeso-arranque.md.
Datos (Fede, 9 dic): redler 4500 kg; carro 700–1000 kg; contrapeso mínimo 35 kN (nunca llega a 40 kN); hormigón 2500 kg/m³; la placa de 5/8″ del fabricante del redler verificaba; marcos del carro, losas, insertos, orejas, secuencia de montaje y transporte: a proponer. Sin STEP del carro ni memorias anteriores vigentes.
Abierto:
1. Estructura del carro: alternativas y prediseño; la corrida RISA del carro solo (con canasto) se pide a Fede cuando haya diseño (D-46).
2. Uniones carro–redler J1/J2 desde la placa de 5/8″ del fabricante: ISO 5049-1 rige, CIRSOC 301 control, Shigley comparación.
3. Contrapeso: losas (medidas y cantidad para 35 kN), insertos, canasto soldado al carro.
4. Orejas de izaje y secuencia de montaje/desmontaje mensual con vuelco por etapa.
5. Fatiga del carro: clase y ciclo a definir por Fede.
Fuera de este hilo (van a Traslación, porque son la rodadura y el riel): testera del carro con bloques DRS 200, ruedas, motor y reductor, barra de rodadura y su sujeción al HEB, topes y garra antivuelco.
Entregables: una memoria por pieza o unión (estructura, J1, J2, canasto y su unión, orejas, montaje) y el artefacto «Carro del redler» actualizado (sin crear artefactos nuevos). Contenido del artefacto: estructura del carro, uniones carro–redler y regulación de altura, contrapeso y canasto, vuelco del carro y reacciones por rueda (dato de salida para Traslación), izaje y montaje. Su sección «Testera del carro: DRS 200, antivuelco y accionamiento» pasa al artefacto de Traslación y recién después se quita de este.
```

## 6. Contrapeso

Integrado en la sección 5 (pedido de Fede, 14 dic). El hilo «Contrapeso» se cerró.

## 7. Unión puente–cinta

```
Tarea: cerrar la unión cinta–puente (22 apoyos: 20 deslizantes con M20 sin pretensar en agujero ovalado y 2 fijos pretensados en la punta).
Estado: ESTADO.md §10. Memoria: union-cinta-puente/rev-2 (V19): estática 79 %, fatiga 0,95 en el poste fijo; con filete común daría 1,50, así que la calidad especial es obligatoria.
Abierto: modelo en IDEA StatiCa; interacción con la tensión global de la transversal bajo el poste; decidir si la fatiga de esta unión va en clase B (aprobado el 4 dic) o C como el resto; planos.
```

## 8. Antivuelco

```
Tarea: garras antivuelco de las dos traslaciones.
- Puente contra el riel A75: sin diseñar. Tiro de 9,5 kN por rueda con V19 (caso excepcional, punta del redler apoyada).
- Carro bajo el ala del HEB 120: con V19 la garra toma 46 kN (+22 %); memoria anterior al 54 %.
Estado: ESTADO.md §1, §3 y §9. Restricciones: no se excava; nada puede obstruir el paso del redler ni de la garra; bajo la testera del puente quedan 31 mm libres sobre el riel. Desde el 7 dic se acepta evaluar agujerear el ala del HEB.
Entregables: diseño con esquemas HOY / PROPUESTA y memoria de cada garra.
```

## Otros hilos que conviene abrir

- **CAD y planos:** reorganización del SolidWorks (10.03 y 10.04), planos con los formatos de la empresa y tabla de soldaduras.
- **Planta (interfaces):** pila, colectora, carpa y posiciones; es del proyecto Nómade, no solo de Scrapper. Último estado (3 dic, chat «Integración del puente con cinta»): estudio de opciones con dos puentes, carpa simulada con presión interna y muro de contención lateral; el muro solo rinde si sube la cresta, y eso choca con bajar la boca a 9,0 m. Sin decidir.
