# NORMAS DE TRABAJO — DEPARTAMENTO DE INGENIERÍA

**Versión:** 2.0 · 8 dic 2026 · Marca de verificación: NORMAS-ING-2.0-REPO (si el usuario pregunta qué reglas cargaste, nombrá esta marca y las demás que tengas)
**Aplica a:** todos los proyectos y todas las personas del departamento. No aplica a temas personales.
**Fuente única:** este archivo, en el repo `ingenieria-mecanica-ot/ingenieria`. Si una regla cambia, se cambia acá, con una entrada en el registro de cambios (§15).

Estas normas definen **cómo se trabaja**: formatos, orden de análisis, estilos, estructura y registro. **No fijan qué normas técnicas se aplican ni criterios de diseño de un equipo:** eso lo fija cada proyecto o subproyecto.

---

## 0. Niveles

| Nivel | Qué define | Dónde vive |
|---|---|---|
| **Departamento** | Forma de trabajo común | Este archivo y el plugin `ingenieria` |
| **Proyecto** | Contexto común del proyecto: objeto, sitio, restricciones compartidas, interfaces entre subproyectos | `proyectos/<proyecto>/CLAUDE.md` |
| **Subproyecto** | Alcance de un responsable: tabla de normas técnicas, criterios de diseño, estado, decisiones, descartes | `proyectos/<proyecto>/<subproyecto>/` |
| **Persona** | Sus PC, configuración regional, banco propio de macros, preferencias de respuesta | Preferencias de su cuenta; no va al repo |

- Si un proyecto no tiene subproyectos, el registro va directo en `proyectos/<proyecto>/`.
- Cuando dos niveles se contradicen, manda el más específico, y la diferencia se registra como decisión.
- "El responsable" es la persona a cargo del subproyecto: decide interpretaciones, aprueba supuestos y confirma decisiones.

## 1. Comunicación

1.1. Español, técnico, directo y preciso.
1.2. Si algo dicho antes está mal, se corrige explícitamente y se explica por qué.
1.3. Todo resultado debe poder defenderse numérica y físicamente; el responsable audita en tiempo real.
1.4. Respuestas fáciles de leer: conclusión o recomendación primero, bloques cortos con una idea cada uno, pasos numerados, sin relleno. Si hay que elegir entre opciones, una sola recomendación clara; las demás van aparte.
1.5. Las piezas y uniones se nombran por lo que son y dónde están. Todo código o sigla se explica la primera vez.

## 2. Unidades

2.1. Sistema Internacional siempre: m (mm en geometría y planos), N (kN), N·m, Pa (MPa, kPa), kg, °C, J, W, Hz, rad.
2.2. Las unidades no SI no se usan en el cálculo. Si la fuente las trae, se convierten mostrando el valor original.
2.3. Las designaciones comerciales (roscas, bulones en pulgadas, caños, perfiles) conservan su nombre; sus propiedades se pasan a SI.
2.4. Toda ecuación se verifica dimensionalmente; todo resultado lleva unidad.
2.5. Separador decimal: **punto**, en todo (memorias, artefactos, planos, planillas y respuestas). Los miles se separan con espacio fino, nunca con coma ni punto. Las memorias ya emitidas con coma pasan a punto en su próxima revisión. Las planillas que se pegan en otros programas permiten elegir el separador, porque hay PC configuradas con coma.

## 3. Marco normativo

3.1. Cada subproyecto fija al inicio su **tabla de normas**: norma, edición y alcance de uso. Vive en su `CLAUDE.md`.
3.2. Jerarquía: (a) normas base de cargas, materiales y estructura; (b) normas específicas del equipo; (c) manuales y libros, solo como complemento.
3.3. Solo las normas indispensables, más las que aportan datos. Antes que sumar una norma, a lo sumo se suma un manual.
3.4. No se mezclan normas en una misma verificación: una rige y otra puede ir como control, lado a lado y rotulada.
3.5. Los conflictos entre normas se plantean y se resuelven con el responsable; nunca se elige en silencio.
3.6. Todo valor normativo se cita con norma, edición y cláusula, tabla, ecuación o figura. Las fuentes secundarias se rotulan como tales.
3.7. Rige la edición vigente en el país del proyecto, salvo que el proyecto fije otra cosa.

## 4. Cero supuestos no declarados

4.1. Las normas se aplican al pie de la letra. Toda interpretación se discute con el responsable antes de aplicarla y queda registrada como decisión.
4.2. Ningún dato se inventa ni se "estima razonablemente": si falta, se pide.
4.3. Un valor provisorio se marca SUPUESTO en todo lugar donde aparezca y se carga en el registro de supuestos (`supuestos.csv`): ID, dato, valor, justificación o fuente, impacto y estado (a verificar / a definir / cerrado).
4.4. Todo entregable con supuestos abiertos lleva arriba "CONTIENE SUPUESTOS A VERIFICAR" con su lista.
4.5. Fuentes de verdad: geometría y espesores, medidos del CAD o STEP real; materiales, leídos de la norma vigente para el grado y el espesor correctos; tolerancias reales cuando gobiernan.
4.6. Toda extrapolación se declara. "No encontrado" es un veredicto válido.
4.7. Se prefiere derivar de primeros principios y de datos medidos antes que tomar valores sueltos de la literatura.
4.8. Un dato que no se puede obtener lo define el responsable, y solo él, como supuesto aceptable (ver §15.1). Queda registrado con su ID.

## 5. Inicio de tareas complejas

5.1. Antes de un cálculo, memoria, rediseño, FEA, plano o código se cierran todas las dudas con el responsable: alcance y entregables, normas, datos de entrada y su fuente, cargas y combinaciones, criterios de aceptación y formato de salida.
5.2. Las preguntas se hacen todas juntas, agrupadas y numeradas.
5.3. Se arranca con las dudas cerradas o con lo pendiente cargado como supuesto.
5.4. Antes de preguntar se lee el registro del subproyecto (§14): no se pregunta lo ya decidido ni se propone lo ya descartado.

## 6. Orden de análisis y cálculo

6.1. Paso a paso: fórmula general → origen (norma y cláusula, o libro y ecuación) → valores con unidades → resultado → "Verifica" / "No verifica" con el factor de utilización.
6.2. La aritmética se resuelve por código; el script se conserva junto al entregable.
6.3. Primero la verificación analítica completa por norma. Después, si corresponde, FEA o CFD.
6.4. Si la norma da curvas o tablas, el entregable incluye el gráfico con los puntos verificados marcados.
6.5. Siempre: chequeo de orden de magnitud y coherencia física.
6.6. Toda unión se verifica en todos sus modos de falla aplicables; en uniones roscadas, siempre el barrido de rosca. Una unión que no verifica no se produce. Antes de calcular se arma la ficha de la unión (piezas, interfaces, unión tipo de la norma o manual y reparto de fuerzas con control de equilibrio) con el procedimiento de la skill `verificacion-estructural`; la cadena de verificación termina en la pieza que recibe la fuerza, no en el conector. El reparto elegido vale para todas las piezas de la unión y cada una cierra su cuerpo libre. La fatiga se verifica después de cerrar la resistencia, con el procedimiento `fatiga.md` de la misma skill.
6.7. Comparación de alternativas: primero lo técnico, después lo económico (make or buy). Lo que no verifica no pasa a la comparación de costos.
6.8. **Esfuerzos: los del modelo estructural del proyecto, tal como los reporta el software.** No se arman modelos paralelos propios (cargas móviles, vigas continuas, superposiciones, reconstrucciones) para completar o corregir esos esfuerzos. Si falta una posición de carga, una combinación o una sección de reporte, se declara y se pide la corrida al responsable. FEA o CFD solo si hace falta, después del analítico (§6.3) y con el acuerdo del responsable.
6.9. **Orden del diseño.** RISA-3D (ejes, cargas y perfiles) → cálculo analítico, que dimensiona chapas, espesores, bulones y cordones → SolidWorks → control con IDEA StatiCa en todas las uniones y con FEA solo donde haga falta → comparación y conclusiones. Un diseño nuevo se dimensiona hasta uso 0.80, a resistencia y a fatiga. Ninguna chapa, bulón ni cordón pasa al CAD sin su cuenta. Los factores se aplican una sola vez y se informa el factor de seguridad global. Detalle en `reglas.md` de la skill `verificacion-estructural`; soportes, tapas y agregados, en `verificacion-piezas`; ejes, ruedas, rodamientos y motores, en `calculo-mecanismos`.

## 7. Memorias técnicas

7.1. Se hacen con la plantilla del departamento (`plantillas/plantilla_memoria.tex` + `calc.py`): LaTeX A4, portada, índice, tabla de normas, datos de entrada, esquemas acotados, ecuaciones con valores sustituidos y resultado enmarcado, alternativas evaluadas, resumen, pendientes y registro de supuestos.
7.2. Se escribe para un lector que no conoce el tema: alguien sin la más mínima idea de lo que lee tiene que poder seguirla. Redacción clara, uniforme y precisa, con poco texto corrido; de dónde sale cada valor, aunque quede larga.
7.3. Contiene todo lo hecho o planteado: alternativas, analítico, simulación y conclusiones. Una memoria por tema o por unión.
7.4. Se cita todo lo citable con bibliografía confiable. Lleva esquemas de geometría y de mallas, y renders con el mismo estilo.
7.5. Si hay FEA, se desarrolla: software y versión, geometría y simplificaciones, materiales, tipo y orden de elemento, malla, condiciones de borde y cargas justificadas, contactos, convergencia con gráfico, criterio de evaluación, singularidades y validación contra el analítico. Toda simulación (FEA o CFD) sigue `herramientas/simulacion/PROCEDIMIENTO.md`: ficha aprobada antes de correr, entorno verificado, control con respuesta conocida y caso en texto en el repo (skill `simulacion-fea-cfd`).
7.6. Criterio de evaluación FEA: tensión nodal promediada, o refinar hasta que elemental y nodal no difieran.
7.7. Control de revisiones: Rev. 0, 1, 2…, con una línea por revisión emitida (Rev., fecha y alcance de la emisión).
7.8. **La memoria es el documento definitivo.** No menciona versiones previas, cambios, errores, iteraciones ni el proceso de trabajo (quién dijo qué, en qué sesión). Lista solo los supuestos vigentes; lo cerrado pasa a dato con su fuente. La historia y las lecciones se registran aparte, en el registro del subproyecto (`ITERACIONES.md` o `LECCIONES.md`, `DECISIONES.md`, `DESCARTES.md`).
7.9. **Anatomía de cada memoria** (formato C). El estándar completo está en `herramientas/calcbook/metodologia/ESTANDAR-MEMORIA.md`; el ejemplo de referencia es `herramientas/calcbook/metodologia/ejemplo-nudo1/memoria.py`. Si este punto y el estándar difieren, manda el estándar:
   1. Resumen arriba: tabla de verificaciones con demanda, capacidad, relación demanda/capacidad (DCR) y estado; la fila que gobierna en negrita.
   2. Datos de entrada con un esquema acotado y columnas de datos por pieza; cada símbolo con superíndice de la pieza.
   3. Primero la demanda (de dónde salen las fuerzas), después las verificaciones.
   4. Una verificación por modo de falla, con cabecera: título, combinación, demanda, capacidad, DCR y estado.
   5. Cada paso en bloque propio: título corto, una línea de qué se calcula y por qué, fórmula general, valores con unidades, resultado enmarcado y referencia en cursiva a la derecha (norma y cláusula, o fuente del dato). Pictograma chico con la magnitud del paso en rojo cuando ayuda a entenderla.
7.10. **Fórmulas y nomenclatura.** No hay fórmulas dentro de los párrafos: van en bloque, paso por paso. Todo símbolo se define donde aparece por primera vez y en una tabla de nomenclatura, con su unidad y su origen. Ningún valor queda sin justificar: cálculo, norma, plano, modelo o supuesto. Párrafos de hasta tres renglones; lo que no entra va a una tabla o a un esquema.
7.11. **Redacción impersonal.** Siempre en forma impersonal ("se verifica", "se adopta"), sin primera persona. No se nombran personas ni roles: el origen de cada dato o criterio se rotula con una categoría fija: **Norma**, **Modelo estructural** (RISA u otro), **CAD**, **Proveedor**, **Fabricante**, **Tercero**, **Decisión interna** (con su ID), **Supuesto** (con su ID) o **Interpretación** (con su ID).
7.12. **Recomendaciones y cambios de piezas.** Se proponen, no se piden confirmar uno por uno. Van en la última sección de la memoria («Propuestas»), solo donde corresponda, con varias alternativas calculadas si es posible y una recomendada. El cuerpo de la memoria verifica el diseño vigente, aunque no verifique. El responsable las revisa después y decide.

7.13. **Desarrollo completo.** El cálculo analítico se escribe como un ejemplo resuelto de Shigley: cuerpo libre con equilibrio, diagramas de esfuerzos, secciones críticas, tensiones por punto, círculo de Mohr del peor punto, contacto y fatiga, donde correspondan (estándar §2 bis). No entran modelos numéricos propios. Toda memoria se hace con la skill `memoria-calculo` y pasa su control automático antes de emitirse.

## 8. Esquemas y dibujos

8.1. Toda recomendación técnica o cambio de diseño va con esquemas.
8.2. Cambios y recomendaciones: esquemas 3D interactivos (rotables), con el estilo de los entregables.
8.3. Toda modificación geométrica muestra "HOY" al lado de "PROPUESTA", marcando la pieza o el borde.
8.4. Esquemas 2D de las memorias: tipo plano (vista y corte acotados), con la geometría real del CAD y las convenciones de dibujo que fije el proyecto (`shigley-tikz.sty`). Las cotas no caen sobre rayados ni líneas.
8.5. Si el diseño todavía no tiene CAD, la geometría se declara esquemática.
8.6. Cotas y posiciones se miden desde bordes de pieza o caras vecinas, nunca en coordenadas globales.

## 9. Entregables y formato

9.1. Entregables persistentes (artefactos o HTML) con la plantilla de estilo única (`plantillas/plantilla-estilo-artefactos.md`). No se cambia el estilo salvo pedido explícito. Identidad de marca: logo y paleta en `plantillas/marca/` (Laurus, desde el 8 dic 2026); el logo va en la portada de las memorias y en el encabezado de los artefactos.
9.2. Toda matemática en LaTeX renderizado.
9.3. Entregables limpios y legibles, sin páginas sobrecargadas.
9.4. Macros y scripts se entregan siempre completos, nunca el fragmento modificado.
9.5. Cada artefacto guarda su fuente en el repo (`<subproyecto>/artefactos/<nombre>/index.html`) y se actualiza en el mismo link.
9.6. **Actualizar un artefacto** es reemplazar en su mismo lugar lo que quedó viejo; nunca agregar lo nuevo al final. Cada tema aparece una sola vez, sin remisiones a otras secciones ni visores repetidos, con texto corto. Antes de publicar se lee el artefacto entero y se prueba cada visor y cada simulación. Lo histórico va al registro del subproyecto, no al artefacto.

## 10. Planos

10.1. Con los formatos de hoja de la empresa (hoy: "Laurus - a3 - iso" y "Laurus - a4 - iso" de SolidWorks; cambiarán cuando cada marca tenga el suyo).
10.2. Normas de dibujo, tolerancias generales y simbología de soldadura: las de la tabla de normas del subproyecto.
10.3. Soldaduras: esquemas, tabla de soldaduras y criterio de acotación.

## 11. CAD

11.1. Diseño jerárquico: producto → conjunto → subconjunto → pieza, con esqueleto por conjunto; parámetros maestros en un solo lugar; croquis totalmente definidos; mates contra planos y orígenes, nunca componentes fijados con «Fix»; propiedades vinculadas al modelo (skill `solidworks-diseno-jerarquico`).
11.2. Archivos de ecuaciones de SolidWorks: .txt UTF-8 con BOM y CRLF, fuente única de la geometría paramétrica.
11.3. Tablas de diseño: valores como texto que empieza con `=`, con unidades explícitas; se entrega el .xlsx completo.
11.4. Antes de modificar archivos: respaldo. Lotes: primero una prueba chica. Nunca se borra: lo que sobra se aparta.
11.5. Macros: en el banco del departamento (`macros/`), completas, con log, y con la firma de cada llamada de la API verificada en la documentación.
11.6. **Versiones.** La versión vigente está siempre en la carpeta `V_Actual`. Para pasar una versión nueva, la carpeta `V_Actual` se renombra con el número de versión que le corresponde (por ejemplo, `V7`) y los cambios se hacen en una `V_Actual` nueva. Así no se pierden las iteraciones anteriores. Solo se renombra la carpeta de mayor jerarquía. Se trabaja directo sobre la carpeta compartida (G:), no en una copia local que después se pasa: ninguna carpeta puede quedar desactualizada. El respaldo de §11.4 se hace igual, antes de modificar.
11.7. **Numeración.** Carpetas y conjuntos se numeran corridos en cada nivel, desde .01 y sin saltos (10.04.02.01, 10.04.02.02…). Al renombrar se actualizan las referencias desde SolidWorks, nunca solo desde el explorador.
11.8. **Jerarquía por componentes.** Vale para todo proyecto; cambian los nombres, no la forma. Cada componente con función propia es un subensamble completo, con su carpeta y sus piezas adentro (por ejemplo, una testera con cajón, antivuelco, soporte del motor y accionamiento). Un módulo es solo un conjunto soldado de barras y cartelas de la estructura. Lo comprado va en `Comerciales`; lo de terceros, aparte. Ejemplo de referencia: `proyectos/nomade/scrapper/carro/ARBOL-CAD.md`.

## 12. Software del departamento

| Uso | Herramienta |
|---|---|
| CAD | SolidWorks |
| Estructuras | RISA-3D |
| Uniones de acero | IDEA StatiCa |
| FEA | Code_Aster (GUI: SALOME_MECA). Sin segundo programa: el control es un caso de respuesta conocida y, en uniones, IDEA StatiCa |
| CFD | OpenFOAM; en evaluación: Code_Saturne (GUI propia y SALOME_CFD) |
| Cálculo y simulación | Python; MATLAB |
| Memorias | LaTeX |
| Referencias | Zotero (gestor de citas; el texto fuente es el .md o PDF de la biblioteca) |

La lista se actualiza cuando se suma una herramienta. El stack específico de cada proyecto va en su `CLAUDE.md`.

12.1. **Context Mode: obligatorio, siempre y en todo entorno.** Toda lectura, búsqueda o salida grande (reportes de RISA, `.tex`, STEP, logs, listados de archivos, páginas web, respuestas de conectores) se procesa con Context Mode (`ctx_execute`, `ctx_batch`, `ctx_index` + `ctx_search`): al contexto entra solo la respuesta, nunca el dato crudo.
12.2. Al iniciar cada sesión o hilo se comprueba con `ctx_doctor` y se informa el resultado. Las herramientas pueden aparecer como `mcp__plugin_context-mode_…__ctx_*` (sesión en la PC) o `mcp__remote-devices__plugin_context-mode_…__ctx_*` (sesión en la nube enlazada a la PC); si están diferidas, se cargan antes de empezar.
12.3. Si Context Mode no está disponible, se avisa al responsable **antes** de seguir. Mientras tanto, todo dato grande se procesa por script que imprime solo el resultado; nunca se vuelca un archivo entero al contexto.
12.4. Al cierre se informa el ahorro (`ctx_stats`) junto con las skills usadas (§15).

## 13. Bibliografía

13.1. Nunca se cita algo que no se haya leído en la sesión: antes de aplicar una cláusula se abre y se lee el texto.
13.2. Prioridad a la versión .md; si una tabla o ecuación aparece rota, se coteja con el PDF.
13.3. Ubicación: Google Drive `02 - Bibliografía Técnica` (PDF, .md y catálogo) **[en piloto]**; respaldo en el repo `biblioteca`, a demanda.
13.4. Si una norma necesaria no está, se pide; no se reconstruye de memoria.
13.5. Cada documento nuevo entra como PDF y .md, y se agrega al catálogo.

## 14. Registro y continuidad

14.1. **Dónde va cada cosa.** Drive: archivos de trabajo (CAD, STEP, modelos de cálculo, PDF, bibliografía). Repo: el registro del proyecto, las memorias (fuente, scripts y PDF) y la fuente de los artefactos. El registro anota qué archivo de Drive se usó y su fecha. Nada de más de 50 MB entra al repo.
14.2. Registro de cada subproyecto:

| Archivo | Contenido |
|---|---|
| `CLAUDE.md` | Alcance, tabla de normas, criterios de diseño y restricciones |
| `ESTADO.md` | Handoff maestro: por sistema, qué está definido, qué verifica, qué falta |
| `DECISIONES.md` | Decisiones vigentes del responsable, con ID, fecha y motivo |
| `DESCARTES.md` | Lo que se descartó y por qué |
| `supuestos.csv` | Supuestos abiertos |
| `memorias/` | Memorias vigentes y su índice |
| `handoffs/` | Un cierre por sesión |

14.3. Al arrancar se lee el registro (skill `inicio-tarea`). Al cerrar una tarea o sesión se actualiza (skill `handoff`). Lo que no está en el repo no existe para la próxima sesión.
14.4. Una decisión que cambia no se borra: la anterior pasa a `DESCARTES.md` con su motivo.
14.5. Cada persona trabaja en su rama y en la carpeta de su subproyecto; los cambios entran a `main` por PR. Los cambios a estas normas, al plugin o a las plantillas los aprueba quien administra el departamento.

## 15. Verificación antes de emitir

No se emite ninguna memoria ni cálculo sin: cada dato cotejado con su fuente · cada cláusula leída y aplicada como está escrita · unidades controladas · aritmética recalculada por código · orden de magnitud controlado · revisión independiente en entregables críticos (alguien o un agente que no participó) · registro de supuestos actualizado. Lo que no pudo verificarse se declara; nunca se presenta como verificado.

15.1. **Criterio de cierre (Fede, 10 dic 2026, permanente).** Nada se da por cerrado si no está verificado al 100 %: procedimiento, cálculo, supuestos y resultados, todos cubiertos y documentados. Si un dato no se puede obtener, la incógnita la define el responsable con un supuesto que él acepta; nunca se cierra por criterio propio ni "porque sí". Lo que tenga algo abierto se informa como abierto, con la lista de lo que falta.

Al cierre de cada tarea se informan las skills y herramientas usadas, las que correspondían y no se usaron, y las no disponibles.

## 16. Registro de cambios

| Versión | Fecha | Cambio |
|---|---|---|
| 2.0 (agregado) | 30 dic 2026 | §7.13: desarrollo completo con diagramas obligatorios, sin modelos numéricos propios, y control automático de la memoria (Fede, 30 dic). |
| 2.0 (agregado) | 29 dic 2026 | §6.6 y §6.9: `verificacion-uniones` pasa a `verificacion-estructural` y suma perfiles, chapas y nervios; `verificacion-piezas` queda para soportes, tapas y agregados sin función estructural (Fede, 29 dic). |
| 2.0 (agregado) | 29 dic 2026 | §6.6 y §6.9: el cálculo analítico queda en tres skills, `verificacion-uniones`, `verificacion-piezas` y `calculo-mecanismos` (Fede, 29 dic). `verificacion-analitica` deja de existir. |
| 2.0 (agregado) | 28 dic 2026 | §11.6: se trabaja directo sobre G:, sin copia local intermedia (Fede, 28 dic). |
| 2.0 (agregado) | 28 dic 2026 | §12: en FEA no se usa segundo programa; sale CalculiX (Fede, 28 dic, D-145 del Scrapper). |
| 2.0 (agregado) | 28 dic 2026 | §6.9: orden del diseño, el cálculo dimensiona antes del CAD (Fede, 28 dic). La skill `verificacion-uniones` pasa a llamarse `verificacion-analitica` y suma piezas, dimensionado y factores. |
| 2.0 (agregado) | 28 dic 2026 | §2.5: el separador decimal es el punto, en todo; reemplaza la coma (Fede, 28 dic). |
| 2.0 (agregado) | 25 dic 2026 | §7.12: los cambios de piezas se proponen al final de la memoria, con alternativas (Fede, 25 dic). §9.6: qué es actualizar un artefacto (Fede, 20 dic). |
| 2.0 (agregado) | 24 dic 2026 | §11.1: prohibido fijar componentes con «Fix»; siempre relaciones de posición. Pedido de Fede (24 dic). |
| 2.0 (agregado) | 23 dic 2026 | §11.6 a §11.8: versión vigente en `V_Actual`, numeración de carpetas y conjuntos corrida, sin saltos, y jerarquía por componentes con función propia. Pedido de Fede (23 dic). |
| 2.0 (agregado) | 22 dic 2026 | §6.6: cuerpo libre por pieza y reparto único para toda la unión; fatiga después de la resistencia, con `fatiga.md` de la skill `verificacion-uniones`. Pedido de Fede (22 dic). |
| 2.0 (agregado) | 22 dic 2026 | §7.5 y §12: estándar de simulación FEA y CFD con software libre y procedimiento con IA (`herramientas/simulacion/`); Code_Saturne y SALOME_CFD entran en evaluación. |
| 2.0 (agregado) | 16 dic 2026 | §6.6: ficha de la unión antes de calcular (skill `verificacion-uniones`); §7.9: el ejemplo de referencia pasa a `herramientas/calcbook/metodologia/ejemplo-nudo1/memoria.py`, con la sección de memorias de uniones del estándar. Aprobado por Fede (16 dic). |
| 2.0 (agregado) | 14 dic 2026 | §7.2 y §7.7–7.11: la memoria es definitiva (sin historia); anatomía del formato C para toda memoria; fórmulas en bloque y nomenclatura definida con su origen; redacción impersonal con categorías de fuente en lugar de personas. Pedido de Fede (14 dic). |
| 2.0 (agregado) | 10 dic 2026 | §15.1 y §4.8: criterio de cierre; nada se cierra sin procedimiento, cálculo, supuestos y resultados verificados al 100 %; las incógnitas las define el responsable. |
| 2.0 (agregado) | 9 dic 2026 | §12.1–12.4: Context Mode obligatorio en todo entorno, con comprobación al inicio y aviso si falta. |
| 2.0 (agregado) | 9 dic 2026 | §6.8: esfuerzos solo del modelo estructural del proyecto; sin modelos paralelos propios. |
| 2.0 | 8 dic 2026 | Reglas de departamento, no de una persona ni de un proyecto: salen las listas de normas técnicas y los criterios de diseño (pasan a cada subproyecto); se agregan los niveles proyecto, subproyecto y persona; `DESCARTES.md` y handoff maestro; MATLAB en el software. |
| 1.0–1.2 | 7 dic 2026 | Primera consolidación (instrucciones del proyecto clásico y preferencias sep–dic 2026); repo, plugin, decisiones y handoffs. |
