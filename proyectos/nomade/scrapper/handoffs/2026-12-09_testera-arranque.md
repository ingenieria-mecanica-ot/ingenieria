# Handoff — Testera (HILOS.md §3) · arranque · 9 dic 2026

**Estado:** EN PAUSA por pedido de Fede (9 dic, 18:58 UTC): se trabaja una sola cosa a la vez; hoy, unión puente–cinta. No se calculó nada.
**Rama:** `claude/project-thread-6xod6a`. Sin entregables todavía (sin PR).

## Entorno al arrancar
- Marcas: NORMAS-ING-2.0-REPO (repo) y NORMAS-ING-0.3.2-HOOK (plugin ingenieria 0.3.2).
- ctx_doctor: 12 chequeos PASS; aviso de versión (2.2.0 instalada, 2.2.11 disponible).

## Hallazgos de la lectura
1. El STEP del repo (`cad/10.03 - Scrapper.STEP`, 7 dic) trae solo la testera comercial del puente (piezas «TS80», «Testero motorizado 80 t SLS»). **No existe CAD del carro (10.04) ni de su testera** (Fede: está todo en etapa de diseño).
2. En RISA V19 la testera del carro es el grupo «2_Viga Ruedas Redler» (M484, M486): tubo 120×120×6,35, A = 2 887 mm². No es el cajón.
3. El registro tiene datos viejos y contradictorios del cajón (handoff C: dos almas ½″ × 280 × 3 200, ala sup. ½″ × 200, "pasadores Ø35"; ESTADO: A = 11 316 mm²) y de los marcos del carro (±640 / ±730). Fede: no hay diseño; todo eso son antecedentes, no datos.
4. En Drive hay `DRS 200 - A50 - A - 65 - B - H - X - A40.SLDASM`, `Bloque DRS (2).pdf` y una carpeta DEMAG (catálogo a leer al retomar).

## Respuestas de Fede (9 dic) a las preguntas de inicio
| # | Pregunta | Respuesta |
|---|---|---|
| 1 | STEP / planos de la testera del carro | No hay: está todo en etapa de diseño. **Es lo que se quiere hacer en este hilo.** |
| 2 | Medidas del cajón | Hay que definirlas (proponer) |
| 3 | Esfuerzos: corrida del modelo carro+redler solo con la sección real | Sí, se correrá (cuando haya diseño) |
| 4 | Marcos del carro ±640 / ±730 | Se puede adaptar; no está diseñado |
| 5 | Bloque DRS 200 del SLDASM de Drive y catálogo DEMAG como fuente | Sí |
| 6 | Pasadores Ø35 | No: la unión bloque–testera va **con bulones** |
| 7 | Alcance: cajón, unión bloque–testera, soldaduras, rueda DRS por catálogo y fatiga; la unión testera–marcos del carro va al hilo Carro | Sí |
| 8 | Quién suelda las bases roscadas de 1¼″ en la testera del puente | **Nosotros** |
| 9 | Novedades de SLS (entre ejes, freno, variador) | Respondió: "la testera del carro redler la diseñamos nosotros". Datos de SLS: siguen abiertos (S-023) |

## Criterio de trabajo fijado por Fede (9 dic)
- Solo el puente está en producción y es lo único que hay que terminar de verificar sí o sí.
- Carro, testera del carro, contrapeso y antivuelco están **sin diseñar**: no se cierran con preguntas definitorias. Se **proponen opciones, se calculan, se visualizan en artefactos (HOY / PROPUESTA, 3D)** y, cuando las mejores verifican, se cierra.

## Para retomar
1. Leer el catálogo Demag DRS 200 (Drive, carpeta DEMAG y `Bloque DRS (2).pdf`): capacidad de rueda, conexión del bloque (agujeros y bulones de la conexión «H»), cotas.
2. Proponer 2–3 secciones de testera del carro (cajón soldado, ancho según bloque DRS) con unión abulonada al bloque; verificación analítica preliminar con las cargas de rueda V19 (51,3 / 60,3 kN, ESTADO §9) y artefacto 3D.
3. Con la opción elegida: pedir a Fede la corrida del modelo carro+redler solo (redler 4 500 kg; carro 700–1 000 kg; tubos 80×80 en 6,35) y hacer la memoria.
4. Planos de agujeros de la testera del puente: cotas desde el STEP (bridas lateral, superior y de refuerzo; Ø22 sin rosca y bases roscadas 1¼″ soldadas por nosotros), en SolidWorks con hoja «Laurus - a3 - iso».
