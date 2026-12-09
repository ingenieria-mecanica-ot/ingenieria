# Estado — Laurus (invernadero)

**Actualizado:** 2026-12-09 · **Último handoff:** `handoffs/2026-12-09-handoff-maestro.md` · **Situación:** PROYECTO EN PAUSA

> **CONTIENE SUPUESTOS A VERIFICAR** — ver `supuestos.csv` (S-001 a S-008) y la sección 6.
>
> **Origen de este estado.** Armado el 9 dic 2026 solo a partir de `memoria-inicial/` (copia fiel del proyecto clásico "Laurus Fede", registros del 6 sep al 2 oct 2026). No se abrió ningún archivo de Drive (CAD, STEP, RISA, MATLAB, catálogos) ni se calculó nada. Todo lo que figura acá es **lo declarado** en ese registro; nada está verificado en este repo. Las fechas entre paréntesis son las del registro de origen.

## 1. Resumen por frente

| Frente | Definido | Verificado en el repo | Estado al pausar |
|---|---|---|---|
| A. Estructura de aluminio | Material, tipología de uniones, método de verificación, cadena de producción | Nada | Pasando a producción (sep 2026); nudos en L sin resolver |
| B. Simulación climática | Arquitectura de dos pasadas, principios de modelado | Nada | Modelo MATLAB descartado como verdad; migración a Python sin empezar en el repo |
| C. Chiller | Dos candidatos | Nada | Selección abierta hasta correr la pasada B |
| D. Pump Box (bombeo) | Componentes comprados, cañería PPR, librería CAD de accesorios | Nada (son tablas CAD, no cálculos) | Librería de accesorios avanzada; gabinete en diseño |

"Verificado en el repo" = existe una memoria o un cálculo trazable en `proyectos/laurus/`. Hoy no hay ninguno: `memorias/` no existe y `artefactos/INDICE.md` está vacío.

## 2. Frente A — Estructura de aluminio (nudos, uniones, producción)

**Definido**
1. Estructura 16 × 8 × 3 m, íntegramente de aluminio 6005-T5; una sola pieza en 6061-T6; lo único de acero son los bulones comprados (1 oct 2026). Corrige un registro anterior que decía nudos de acero 1010.
2. Uniones: abulonadas con placas o ángulos (L) de aluminio, y soldadas por láser con material de aporte.
3. Método de verificación: programa MATLAB que lee el STEP de la estructura y los resultados de RISA-3D y aplica ADM 2020 (Aluminum Design Manual).
4. Producción: archivos SAT (ACIS) para la cortadora láser; perfiles como configuraciones de una pieza de SolidWorks, sección en la propiedad `Description`, cantidades desde la BOM (lista de materiales) del ensamble maestro. Exportación SAT y regeneración de planos y PDF automatizadas con macros VBA que funcionaron (sep 2026).
5. Archivos CAD en la unidad compartida de Drive, numerados por módulos y marcos (p. ej. `00.03-Side Modules > 00.03.01 - A Side Module > 00.03.01.02 - H Frame`), un plano por configuración con su PDF al lado.
6. Chapa plegada: el DXF desplegado de SolidWorks es solo referencia; manda la deducción de plegado del proveedor. K = 0,50 inicial (S-006).
7. Mercado de fabricación: Argentina (corte láser, plegado, galvanizado).

**Verifica:** nada registrado. El programa MATLAB con ADM 2020 existe según el registro, pero no hay en el repo ni el programa, ni sus resultados, ni la edición de las normas usadas.

**Falta**
1. Problema de los nudos en L: unos 592 nudos con dos nervios cada uno, más de 2.300 soldaduras, con una sola máquina y un operario en formación. Alternativas planteadas, ninguna verificada ni elegida:
   - remaches ciegos estructurales (agujeros en el mismo programa de láser), propuesta principal;
   - remache más adhesivo para los nudos más exigidos;
   - escuadra plegada sin nervios (cambio de diseño);
   - fundición para piezas chicas que hoy llevan soldadura (en evaluación).
   Para verificar los remaches faltan el espesor de pared y las cargas de diseño de los nervios.
2. BOM de perfilería de aluminio (peso, largo, cantidad) desde el ensamble maestro, para optimizar la carga de pallets en el contenedor.
3. Cotización formal de galvanizado con el peso total (ver inconsistencia I-2).
4. Tabla de normas con ediciones para los mercados EE. UU., Europa y resto del mundo (ver I-3).
5. Pendientes menores del registro: visor 3D con código QR para seguimiento del armado (Speckle es el candidato); STEP envolvente simplificado del motorreductor StepperOnline F6D250-48GU-18S/6GU200K.

## 3. Frente B — Simulación climática

**Definido**
1. Datos del sitio (Hilo, Hawaiʻi): humedad ~80 %, temperatura media anual ~23 °C, agua de red ~21–24 °C (S-001: sin fuente citada). Clima: archivo `.clm` Data2018.txt, 8760 h, hora local. TMY3 descartado.
2. Recinto: 650 m³, 128 m² de piso, ~300 m² de cubierta de doble film TPU (poliuretano termoplástico); 81 torres × 90 plantas = 7.290 plantas.
3. Recinto ventilado, no hermético, sin inyección de CO₂. Circuito de agua de riego independiente a 18 °C y circuitos de deshumidificación del lado aire.
4. Salidas: cargas de frío, deshumidificación y calefacción como resultados termodinámicos puros, sin elegir máquinas.
5. Arquitectura en dos pasadas: Pass A sin límite de capacidad ni economía (curvas de duración de carga); Pass B con capacidad fija y economía (costo operativo y horas fuera de banda). Un modelo de dimensionado no aplica políticas de control.
6. Principios: la humedad gobierna, no el CO₂ (el aire exterior es más húmedo que el interior, ΔW ≈ +10,5 g/kg); el COP (coeficiente de performance) es salida, no dato; el chiller de riego se dimensiona por carga de enfriamiento inicial (pull-down), no por caudal.
7. Stack Python objetivo: psychrolib, CoolProp, pvlib, ht, pydantic, SALib, uv, indeterminatebeam. Citas con Zotero, a nivel DOI.

**Verifica:** nada. El modelo MATLAB existente está condenado como estructuralmente defectuoso (nomenclatura mezclada, valores fijos en el código, τ = 0,77 aplicado igual las 8760 h, sin análisis coherente del cultivo). Falta además el término de condensación en el balance de vapor (Stanghellini §3.4.4, ec. 3.4.18–3.4.22), según el registro; la cita no se leyó en esta sesión.

**Falta**
1. Migración a Python desde primeros principios: no hay código en el repo.
2. Fase 0: decidir si GreenLight 2.0 (Wageningen) sirve como plataforma.
3. Propiedades ópticas del TPU en infrarrojo largo (ε, τ_LW, ρ_LW): incertidumbre principal; camino recomendado, medición FTIR del film del proveedor (S-002).
4. K_CO₂ de Michaelis-Menten para lechuga: "no encontrado" en fuente directa (S-003).
5. CFD en OpenFOAM (barridos, transitorios, radiación) y la compra de un servidor Linux físico en Argentina: en evaluación.

## 4. Frente C — Chiller

**Definido:** candidatos del proveedor argentino (todochiller.com, serie Alfaliq HTI): HTI-7.5A y HTI-10AD. El chiller se elige por capacidad térmica, corrigiendo las condiciones de catálogo a las temperaturas reales.

**Verifica:** nada. Carga P99 registrada: ~6,1 kW eléctricos y ~25,5 kW térmicos (S-004). El registro no dice con qué modelo salió; si es del MATLAB condenado, no vale para dimensionar.

**Falta:** correr la pasada B con las dos capacidades fijas; análisis de sensibilidad con agua de entrada entre 21 y 28 °C; recién después, elegir.

## 5. Frente D — Pump Box (sistema de bombeo)

**Definido**
1. Comprados y recibidos (sep 2026): electrobomba centrífuga Elektrim LE 200; electroválvulas Hunter PGV-100G-B (globo, 1″).
2. Modelos CAD: bomba representada por la Ebara CMA 2.00 M (oficial; mismas bocas G1¼″ × 1″, 1,5 kW, monorodete; S-005); válvula modelada por código desde el DXF oficial de Hunter.
3. Cañería PPR (polipropileno random) por termofusión. Librería de accesorios en SolidWorks con tablas de diseño (.xlsx completo que devuelve Claude, estructura de SolidWorks: título en fila 1, encabezados en fila 2, configuraciones desde la fila 3, valores como texto con `=`).
4. Convención de nombres: configuraciones con ceros de relleno a 3 dígitos (p. ej. "BR 025-020"); `$DESCRIPTION` sin ceros; caños con sufijo " D" (largo terminado en 0) o " P" (el resto).
5. Piezas con tabla terminada (2 oct 2026):

| Código | Pieza | Configuraciones | Observación |
|---|---|---|---|
| — | Reducción | Fusion25-20 … Fusion110-90 | Primer formato, antes de la convención definitiva |
| REC.CAD.PLO.01.01 | Unión Normal | "UN {d}", d 20–110 | |
| REC.CAD.PLO.01.02 | Codo 90 | "C90 {ddd}" | |
| REC.CAD.PLO.01.03 | Buje de Reducción | "BR {ddd}-{ddd}" | |
| REC.CAD.PLO.01.04 | Tapa | "Tapa {ddd}" | Usa t en vez de p |
| REC.CAD.PLO.01.05 | Tubo Macho | "TM {ddd} - {rosca}" | +14 mm en H para 40+ (S-007) |
| REC.CAD.PLO.01.06 | Tubo Hembra | "TH {ddd} - {rosca}" | +14 mm en H para 40+; 32×1 con cuerpo de la 32×¾ (S-007) |
| REC.CAD.PLO.01.07 | Codo 90 con Rosca Macho | "C90RM - {ddd} - {rosca}", 20–32 | D1 = D2 + 2 mm, falta ver que escale por configuración |
| REC.CAD.PLO.01.08 | Caño PN12 | "CPN12 - {ddd} - L{llll}" | Solo 20/25/32/40/63; requiere variables globales en Ecuaciones |

También modelados: Tee Termofusión Reducción Central, codo roscado y caja de paso Roker PR 1009-109.

**Verifica:** no aplica cálculo; las tablas son geometría de catálogo. Pesos de catálogo cargados como provisorios en `$PRP@Weight` (S-008).

**Falta:** diámetros 50/75/90/110 del caño PN12; escalado de D1 en el codo con rosca; medir el +14 mm en el resto de los tamaños; diseño del gabinete y del circuito (sin cálculo hidráulico registrado).

## 6. Inconsistencias del registro de origen (a resolver por el responsable)

| ID | Qué dice | Por qué no cierra |
|---|---|---|
| I-1 | Aluminio 6005-T5 (overview, CLAUDE.md) y "6005-T6" en la nota de compatibilidad galvánica | Dos tratamientos térmicos distintos para el mismo material |
| I-2 | Proceso de nudos: corte láser + plegado + galvanizado en caliente (ISO 1461), con cotización de galvanizado pendiente | Es anterior a la corrección "todo aluminio"; el aluminio no se galvaniza. Solo aplicaría a piezas de acero, y hoy solo los bulones son de acero (comprados) |
| I-3 | Referencias de uniones: EN 1993-1-8 y guías CIDECT | EN 1993-1-8 es de acero; la estructura es de aluminio. No hay tabla de normas por mercado (EE. UU., Europa, resto) con ediciones |
| I-4 | La pieza de 6061-T6 | El registro no dice cuál es |
| I-5 | Compatibilidad galvánica cinc-aluminio "confirmada", arandelas de nylon/EPDM recomendadas | Sin fuente citada; además depende de I-2 |

## 7. Descartes
Ver `DESCARTES.md` (X-001 a X-007).

## En curso
| Tema | Qué falta | Último handoff |
|---|---|---|
| — | Proyecto en pausa: nada en curso | `handoffs/2026-12-09-handoff-maestro.md` |

## Bloqueado
| Tema | Qué lo bloquea | Quién lo destraba |
|---|---|---|
| Verificación de remaches en nudos en L | Espesor de pared y cargas de diseño de los nervios | Fede (CAD y RISA en Drive) |
| Selección del chiller | Pass B sin correr; modelo Python sin empezar | Reanudar el frente B |
| Modelo de radiación de la cubierta | Propiedades LWIR del TPU | Medición FTIR del film del proveedor |
| Toda verificación estructural para vender | Tabla de normas por mercado e inconsistencias I-1 a I-5 | Fede |

## Cerrado
| Tema | Resultado | Entregable | Fecha |
|---|---|---|---|
| Exportación SAT para corte láser | Macro VBA que funcionó | Macro no está en `macros/` | sep 2026 |
| Regeneración de planos y PDF | Macro VBA recursiva por carpetas | Macro no está en `macros/` | sep 2026 |
| Tablas de diseño de accesorios PPR (8 piezas) | Ver tabla del frente D | .xlsx en Drive | 2 oct 2026 |
