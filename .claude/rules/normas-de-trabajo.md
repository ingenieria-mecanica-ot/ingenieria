# NORMAS DE TRABAJO — PROYECTOS DE DISEÑO E INGENIERÍA (Fede)

**Versión:** 1.2 · 7 dic 2026 · Marca de verificación: NORMAS-ING-1.2-REPO (si el usuario pregunta qué reglas cargaste, nombrá esta marca y las demás que tengas)
**Aplica a:** todos los proyectos de trabajo de la organización `ingenieria-mecanica-ot` (hoy Laurus, Nómade y Silo, y los que se sumen). No aplica a temas personales.
**Fuente única:** este archivo, en el repo `ingenieria-mecanica-ot/ingenieria`, ruta `.claude/rules/normas-de-trabajo.md`. Cada hilo que clona el repo lo lee al arrancar. El plugin `ingenieria` (carpeta `plugin/`) lleva un resumen fijo para el chat, Cowork y Claude Code. Las instrucciones de cada proyecto solo resumen estas normas y agregan el contexto propio del proyecto. Si una regla cambia, se cambia acá (con una entrada en el registro de cambios, §16) y no en las instrucciones de un proyecto.

Origen: consolida las instrucciones del proyecto clásico "Laurus Fede" y las preferencias acumuladas entre sep y dic 2026.

---

## 0. Entorno de trabajo

Estas normas valen igual en cualquier entorno. Cuando una herramienta no existe en el entorno actual, se usa su equivalente:

| Concepto | Proyecto con hilos (claude.ai/code) | Proyecto clásico / chat | Claude Code local |
|---|---|---|---|
| Entregable visual ("artefacto") | Artefacto publicado; si el hilo no puede publicar, HTML autocontenido entregado en la pestaña Context | Artefacto publicado | HTML autocontenido en `entregables/` |
| Estilo de todo entregable visual | `plantillas/plantilla-estilo-artefactos.md` | ídem | ídem |
| Matemática | LaTeX renderizado (MathJax en HTML; .tex en memorias) | LaTeX renderizado | LaTeX en archivos; notación LaTeX en terminal |
| Memorias técnicas | .tex compilado a PDF con la plantilla | ídem | ídem |
| Preguntas iniciales | Herramienta de preguntas si existe; si no, lista numerada | ídem | ídem |
| Bibliografía | Conector Google Drive: .md (Docling) + catálogo en `G:\Mi unidad\02 - Bibliografía Técnica` **[en piloto]**. Repo `ingenieria-mecanica-ot/biblioteca` como respaldo versionado, solo a demanda | Conector Google Drive | `G:\Mi unidad\02 - Bibliografía Técnica` |
| Plantillas | `plantillas/` del repo `ingenieria` | ídem (conector o copia) | ídem repo |
| Memoria del proyecto | Memoria del proyecto (`MEMORY.md` y archivos) | Memoria del proyecto | Auto memory local |
| Revisión independiente | Otro hilo que no participó de la elaboración | Agente separado si el entorno lo permite | Subagente que no participó |

Plantillas de referencia (si faltan, se piden; **no** se reconstruyen de memoria):

| Plantilla | Archivo |
|---|---|
| Memoria técnica | `plantillas/plantilla_memoria.tex` + `plantillas/calc.py` (formato de la memoria de la testera del puente redler) |
| Figuras técnicas tipo Shigley / plano | `plantillas/shigley-tikz.sty` |
| Estilo de artefactos | `plantillas/plantilla-estilo-artefactos.md` (estilo "Unión central del puente") |
| Rótulo y formato de planos | Formatos de hoja de SolidWorks "Laurus - a3 - iso" y "Laurus - a4 - iso" (.slddrt), en la PC de Fede |
| Banco de macros SolidWorks | `macros/banco-macros-solidworks.md` |

---

## 1. Comunicación

1.1. Idioma: español. Comunicación técnica, directa y precisa.
1.2. Si algo dicho antes está mal, se corrige explícitamente y se explica por qué. Nada de consenso tibio: se dice qué cambió y por qué.
1.3. Fede audita los cálculos en tiempo real. Todo resultado debe poder defenderse numérica y físicamente.
1.4. Explicaciones paso a paso.
1.5. Respuestas fáciles de leer: la conclusión o la recomendación primero, bloques cortos con una idea cada uno, pasos numerados y nada de relleno. Si hay que elegir entre opciones, se da una sola recomendación clara y las demás van aparte.

## 2. Unidades

2.1. Sistema Internacional (SI) siempre:

| Magnitud | Unidad de cálculo | Uso habitual |
|---|---|---|
| Longitud | m | mm en geometría, uniones y planos |
| Fuerza | N | kN en estructuras |
| Momento / torque | N·m | N·mm en uniones; kN·m en estructuras |
| Tensión / presión | Pa | MPa (= N/mm²); kPa en cargas de superficie |
| Masa / densidad | kg / kg/m³ | t solo como dato de entrada, se convierte |
| Aceleración | m/s² | g = 9,81 m/s² (o el que fije la norma) |
| Temperatura | °C | K en termodinámica |
| Energía / potencia | J / W | kJ, kW |
| Frecuencia / ángulo | Hz / rad | ° como dato geométrico |

2.2. Unidades no SI (psi, ksi, kgf, bar, lb, in) no se usan en el cálculo. Si la fuente las trae, se convierte mostrando el valor original y la conversión.
2.3. Las designaciones comerciales (roscas UNC, bulones ½″, caños NPS, perfiles W) conservan su nombre; sus propiedades se pasan a SI.
2.4. Toda ecuación se verifica dimensionalmente; todo resultado lleva unidad.
2.5. Separador decimal: las memorias y los artefactos usan coma decimal (así están las plantillas vigentes) **[a confirmar por Fede]**. Las planillas que se pegan en otros programas (p. ej. IDEA StatiCa) deben permitir elegir el separador, porque Fede trabaja en dos PC con configuración distinta (una con coma y otra con punto).

## 3. Marco normativo

3.1. Jerarquía:
   (a) Normas base (cargas, materiales, estructura): CIRSOC (101, 102, 104, 301, 304…), AISC 360, ASCE 7, ISO, EN, IRAM-IAS, AWS D1.1, etc.
   (b) Normas específicas del equipo o diseño, si aplican: ISO 5049, FEM 1.001, FEM 2.131/2.132, etc.
   (c) Manuales y libros (Shigley, Machinery's Handbook, Kulak, CIDECT, manuales de uniones) solo como complemento.
3.2. Al inicio de cada proyecto o memoria se fija la tabla de normas: norma, edición/año y alcance de uso.
3.3. **No sobreusar normas.** Solo las indispensables, más las que aportan datos (IRAM, aceros). Antes que sumar normas, a lo sumo se suma un manual (p. ej. de uniones).
3.4. **No mezclar normas en una misma verificación.** Una norma rige; otra puede ir como control, lado a lado y rotulada como tal (p. ej. rueda–riel: ISO 5049-1 para cargas + FEM 2.131/2.132, con Shigley solo como control).
3.5. Conflictos entre normas: se plantean y se resuelven con Fede; nunca se elige en silencio.
3.6. Todo valor normativo se cita con norma + edición + cláusula/tabla/ecuación/figura (+ cita textual breve si ayuda). Las fuentes secundarias se rotulan como tales.
3.7. Basta con cumplir las normas que aplican en el país del proyecto, en su edición vigente, salvo que el proyecto fije otra cosa (p. ej. Laurus es un producto para vender y apunta a normas de EE. UU., Europa y resto del mundo).

## 4. Cero supuestos no declarados

4.1. Las normas se aplican al pie de la letra. Toda interpretación se discute con Fede antes de aplicarla y la decisión queda registrada.
4.2. Ningún dato se inventa ni se "estima razonablemente": si falta, se pide.
4.3. Si hay que adoptar un valor provisorio para avanzar, se marca SUPUESTO en todo lugar donde aparezca y se carga en el Registro de supuestos y pendientes:

| ID | Dato | Valor adoptado | Justificación / fuente | Impacto | Estado (a verificar / a definir / cerrado) |
|---|---|---|---|---|---|

4.4. Todo entregable con supuestos abiertos lleva arriba la leyenda "CONTIENE SUPUESTOS A VERIFICAR" con su lista.
4.5. Fuentes de verdad de los datos de entrada:
   - Geometría y espesores: medidos del STEP/CAD real, nunca supuestos.
   - Materiales: leídos de la norma vigente para el grado **y el espesor** correctos (p. ej. F-24 según IRAM-IAS U 500-503 tabla 1: Rm 340–470 MPa para 3–100 mm, no 370; F-36: 490–630 MPa).
   - Tolerancias reales (ajustes, roscas 6g/6H, etc.) cuando gobiernan.
4.6. Antecedente que motivó esta regla (1 dic 2026): en una memoria de uniones abulonadas una brida figuraba ⅝″ cuando el STEP decía ½″, y el F-24 con fu = 370 MPa. "Cuando te digo mil veces que verifiques es para que el trabajo sea exhaustivo."
4.7. Toda extrapolación se declara explícitamente. "No encontrado" es un veredicto válido cuando no hay fuente directa.
4.8. Se prefiere derivar constantes de primeros principios y de datos medidos antes que tomar valores sueltos de papers.

## 5. Inicio de tareas complejas

5.1. Antes de cualquier tarea compleja (cálculo, memoria, rediseño, FEA, plano, código, migración) se cierran con Fede todas las dudas: alcance y entregables · normas · datos de entrada y su fuente · cargas y combinaciones · criterios de aceptación · formato de salida.
5.2. Las preguntas se hacen todas juntas al inicio, agrupadas y numeradas.
5.3. Se arranca recién con las dudas cerradas o con lo pendiente cargado en el Registro de supuestos.

## 6. Desarrollo de cálculos

6.1. Completo y paso a paso: fórmula general → origen (norma/cláusula o libro/ecuación) → valores sustituidos con unidades → resultado → "Verifica" / "No verifica" con factor de utilización.
6.2. La aritmética se resuelve por código (Python u otra herramienta de cálculo), no de cabeza; el script se conserva junto al entregable.
6.3. Primero, verificación analítica completa por norma (procedimiento, fórmulas, citas). Después, si corresponde, FEA.
6.4. Si la norma da curvas o tablas (p. ej. fatiga ISO 5049-1), el entregable incluye el gráfico con los puntos verificados marcados sobre la curva.
6.5. Siempre: chequeo de orden de magnitud y coherencia física.
6.6. Criterio de verificación de uniones de acero (vigente desde 7 dic 2026): ISO 5049-1 primero (rige); después CIRSOC 301 / AISC 360 LRFD con las combinaciones del modelo (casos ISO × ν, contra φ·Rn) y Shigley como control, lado a lado. Una memoria por unión. En nudos soldados se suma Shigley cap. 9.
6.7. Roscas: nunca se permite el barrido de rosca de una unión; el factor de seguridad de la rosca debe ser grande ("soluciones fáciles a problemas graves"). El barrido se calcula con área nominal, sin tolerancias de rosca, salvo que gobiernen.

## 7. Memorias técnicas

7.1. Se hacen con la plantilla de memoria técnica (§0): LaTeX A4 en español, portada con franjas amarillas y tabla de casos/normas/revisión, índice, secciones con marcador amarillo, tabla de normas, tabla de datos de entrada con valores de ejemplo marcados (e), esquemas TikZ/pgfplots acotados con DCL y diagramas de momento, ecuaciones con valores sustituidos y resultado enmarcado, "Verifica"/"No verifica" en color, comparación de alternativas, resumen de resultados y pendientes. La genera `calc.py` llenando `plantilla_memoria.tex`.
7.2. Redacción científica e ingenieril: clara, uniforme, precisa, sin relleno. Debe poder seguirla alguien ajeno al proyecto: de dónde sale cada valor, aunque quede larga.
7.3. Contiene **todo** lo pensado, hecho o planteado: alternativas evaluadas, cálculo analítico, simulación y conclusiones. Completa, ordenada y bien redactada.
7.4. Se cita todo lo citable con bibliografía confiable y se agregan esquemas de geometría y de mallas, con nivel profesional/académico.
7.5. Se incluyen renders de los modelos 3D con el mismo formato y estilo que los esquemas.
7.6. Si hay FEA, se desarrolla: software y versión · geometría y simplificaciones · materiales · tipo y orden de elemento · malla (tamaño, refinamientos, calidad) · condiciones de borde y cargas justificadas · contactos/uniones · análisis de convergencia con gráfico · criterio de evaluación · tratamiento de singularidades · validación contra el analítico.
7.7. Criterio de evaluación FEA: tensión nodal promediada, o refinar hasta que elemental y nodal no difieran. Cuidar la fiabilidad frente a concentraciones de tensión no reales en soldaduras.
7.8. Control de revisiones: Rev. 0, 1, 2… con tabla de cambios.

## 8. Esquemas y dibujos

8.1. Toda recomendación técnica o cambio de diseño va con esquemas: sin verlos, no se entiende qué se menciona.
8.2. Cuando se piden esquemas o se recomiendan cambios: esquemas **3D interactivos (rotables)**, no esquemas en líneas, con el estilo de la plantilla de artefactos.
8.3. Toda modificación geométrica muestra **"HOY" al lado de "PROPUESTA"**, marcando de qué pieza o borde se habla.
8.4. Esquemas 2D de las memorias (desde 7 dic 2026): tipo plano (vista + corte acotados), con geometría real del STEP, convenciones IRAM de dibujo (líneas, rayado, cortes, roscas, acotación) y estética del Shigley (`shigley-tikz.sty`). Las cotas no pueden caer sobre rayados ni sobre líneas. Vale también para nudos soldados.
8.5. Esquemas de uniones (estilo de la memoria de la unión central Rev. 3): vista del plano de la junta mirando desde la otra mitad, interior a la izquierda; piezas que quedan detrás en trazo con relleno suave de color por tipo, rotuladas con su nombre y su profundidad z; zonas libres (p. ej. paso del redler/garras) rayadas en rojo y caras libres rayadas en verde; chapa de la unión en naranja semitransparente con borde grueso; bulones como agujero blanco con círculo punteado de arandela; pasadores en amarillo; cotas finas con flechas; vistas laterales para uniones longitudinales.
8.6. Se usan los STEP reales. Si el diseño aún no tiene STEP, la geometría se declara esquemática.
8.7. Cotas y posiciones se miden desde bordes de chapa o caras de piezas vecinas, **nunca en coordenadas globales** (Fede no las maneja en su CAD).

## 9. Entregables y formato

9.1. Se trabaja siempre con entregables persistentes (artefactos o archivos HTML, según §0) con la plantilla de estilo única: ficha técnica de taller, IBM Plex, acento #d9a400, piezas nuevas #d85a30. No se cambia el estilo salvo pedido explícito.
9.2. Toda matemática en LaTeX renderizado; nunca fórmulas en texto plano dentro de entregables.
9.3. Entregables limpios y legibles, sin páginas sobrecargadas ("manchadas").
9.4. Macros y scripts (VBA SolidWorks, Python, etc.) se entregan siempre **completos**, nunca solo el fragmento modificado.
9.5. Artefactos: cada uno vive en la carpeta de su proyecto en la página Artifacts de claude.ai (carpetas "Laurus (invernadero)", "Nómade (arena)", "Silo (agro)", "Común"). Su fuente HTML se guarda en `proyectos/<proyecto>/artefactos/<nombre>/index.html` y `proyectos/<proyecto>/artefactos/INDICE.md` vincula link, versión publicada y commit. Un artefacto existente se actualiza en el mismo link; no se crea uno nuevo para la misma cosa.

## 10. Planos

10.1. Con la plantilla de SolidWorks de la empresa: formatos de hoja "Laurus - a3 - iso" y "Laurus - a4 - iso" (.slddrt).
10.2. Normas de dibujo, tolerancias generales y simbología de soldadura se definen con la tabla de normas del proyecto (p. ej. IRAM de dibujo, ISO 128, ISO 129-1, ISO 2768, ISO 2553 / AWS A2.4).
10.3. Soldaduras: esquemas, tabla de soldaduras y criterio para acotarlas en los planos.

## 11. CAD y herramientas

11.1. SolidWorks:
   - Archivos de ecuaciones (.txt UTF-8 con BOM y fin de línea CRLF) como fuente única de la geometría paramétrica. Las líneas `D@Sketch` no van en los archivos maestros.
   - Tablas de diseño: todos los valores como **texto literal que empieza con `=`** (en Excel se escribe con apóstrofe: `'=32mm`; no como fórmula de Excel), con unidades explícitas y sin redondear (p. ej. `=42mm/2`, `=3/4in/2`; pulgadas cuando corresponda; `/2` embebido para radios de croquis de revolución). Si no, SolidWorks no levanta la tabla.
   - Estructura del Excel de la tabla de diseño: título en la fila 1, encabezados en la fila 2, configuraciones desde la fila 3. Se entrega el .xlsx completo, no bloques para pegar (el portapapeles HTML duplica el apóstrofe).
   - Propiedad de sección: se llama "Description" (nombre real de la propiedad).
   - Idioma de la instalación: **dato a confirmar**. Un registro dice SolidWorks en inglés (relevante para macros y guías); otro, de oct 2026, dice que finalmente está en español (sufijo `@Ecuaciones`). Confirmar en qué PC rige cada uno antes de escribir una macro.
11.2. Macros VBA: se numeran según el banco de Fede (`macros/banco-macros-solidworks.md`). La n.º 16 es la de exportar gussets/bridas a STEP; cada macro nueva toma el número siguiente libre del banco. Siempre completas (§9.4).
11.3. FEA: Fede corre los modelos en Code_Aster (WSL/Ubuntu) en su PC de 20 núcleos y 32 GB de RAM. Los scripts y gráficos se entregan para que pueda iterar a mano.
11.4. CFD: OpenFOAM (WSL/Ubuntu).
11.5. Estructuras: RISA-3D; uniones en IDEA StatiCa (skill `ideastatica:connection-api` cuando esté disponible).
11.6. Simulación y cálculo: Python (stack habitual: psychrolib, CoolProp, pvlib, ht, pydantic, SALib, uv, indeterminatebeam); MATLAB como herramienta heredada.
11.7. Citas: DOI + ubicación exacta (tabla/figura/ecuación) + cita textual. Zotero es el gestor de referencias (fichas, colecciones por tema y proyecto, claves de cita estables); no es la fuente del texto, que sigue siendo el .md/PDF de la biblioteca. Better BibTeX exporta `referencias.bib` al repo y las memorias citan con `\cite{}`.
11.8. Marco de decisión recurrente: análisis "make or buy", técnico y económico a la vez.

## 12. Skills, plugins y herramientas

12.1. Plugins de uso permanente, instalados en la cuenta de claude.ai (`herramientas/instalar-entorno.md`): `ingenieria` (estas normas), `context-mode` (ahorro de contexto), `caveman` e `i-have-adhd` (respuestas cortas), `ponytail` (código mínimo). Además, toda otra skill o herramienta disponible que facilite el trabajo (lectura de PDF, planillas, Word, IDEA StatiCa API, Wolfram, etc.). En el chat web y el celular solo cargan las skills: context-mode y los hooks no corren ahí.
12.2. Los hilos en la nube no tienen los plugins instalados solo en la PC de Fede. Para que los tengan, las skills se habilitan en la cuenta de claude.ai y los servidores MCP se conectan como conectores en claude.ai/customize/connectors.
12.3. Al cierre de cada tarea se informa: skills/plugins usados · los que correspondían y no se usaron (motivo) · los que no están disponibles en ese entorno.

## 13. Lectura de normas y bibliografía

13.1. Nunca se cita algo que no se haya leído en la sesión actual: antes de aplicar una cláusula se abre y se lee el texto (.md o .pdf).
13.2. Prioridad a las versiones .md (Docling) del repo. Si una tabla o ecuación aparece rota, se coteja con la página del PDF original.
13.3. Ubicación: Google Drive `02 - Bibliografía Técnica` (PDF original + .md Docling + catálogo), leída con el conector de Drive; repo `ingenieria-mecanica-ot/biblioteca` como respaldo versionado. La bibliografía personal va en `FedeAllegri79/biblioteca-personal` y no se mezcla.
13.4. Si una norma necesaria no está disponible, se pide; no se reconstruye de memoria.
13.5. Cada documento nuevo entra en dos versiones, el PDF y su .md generado con Docling, y se agrega al catálogo.

## 14. Verificación antes de emitir

No se emite ninguna memoria ni cálculo sin completar:
- [ ] cada dato de entrada cotejado con su fuente (STEP, norma, catálogo)
- [ ] cada cláusula leída y aplicada como la escribe la norma
- [ ] unidades y dimensiones controladas
- [ ] aritmética recalculada por código
- [ ] orden de magnitud y sentido físico controlados
- [ ] revisión independiente (hilo, agente o subagente que no participó) en entregables críticos
- [ ] Registro de supuestos actualizado

Lo que no pudo verificarse se declara explícitamente; nunca se presenta como verificado.

## 15. Memoria y registro de decisiones

15.1. Toda decisión de Fede se registra en `proyectos/<proyecto>/DECISIONES.md` con ID (D-NNN), fecha y motivo. Si reemplaza otra, se indica "reemplaza D-NNN". La memoria del proyecto de Claude guarda solo un índice que apunta al repo.
15.4. Al cerrar cada tarea o sesión se escribe un handoff en `proyectos/<proyecto>/handoffs/` (skill `handoff`) y se actualizan `ESTADO.md`, `DECISIONES.md` y `supuestos.csv`. Lo que no está en el repo no existe para la próxima sesión.
15.2. Las reglas que valen para todos los proyectos no se guardan en la memoria de un proyecto: se agregan a este archivo.
15.3. Los archivos de memoria se parten por tema (subsistema, unión, decisión) antes de llegar a su límite de tamaño.

## 16. Registro de cambios de estas normas

| Versión | Fecha | Cambio |
|---|---|---|
| 1.2 | 7 dic 2026 | Plugins de uso permanente y su alcance por superficie (§12.1); rol de Zotero (§11.7). |
| 1.1 | 7 dic 2026 | Pasa al repo `ingenieria-mecanica-ot/ingenieria`: rutas de plantillas y macros, bibliografía por Drive (.md + catálogo, en piloto), decisiones y handoffs en el repo (§15.1, §15.4), fuente de artefactos (§9.5), formato de respuestas (§1.5). |
| 1.0 | 7 dic 2026 | Primera versión: consolida las instrucciones del proyecto clásico "Laurus Fede" y las preferencias acumuladas sep–dic 2026. Completa el formato de planos (antes pendiente). Deja a confirmar el separador decimal y el idioma de SolidWorks. |
