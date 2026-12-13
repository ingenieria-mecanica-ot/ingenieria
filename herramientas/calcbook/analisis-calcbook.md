# CalcBook: análisis de features y factibilidad de una app propia

**Fecha:** 13 dic 2026 · **Rev. 1:** 13 dic 2026, recorrido de la app instalada, norma base y plan por fases (§11–§14) · **Pedido de:** Fede · **Estado:** investigación y propuesta (Fede eligió arrancar por la opción A)
**Material leído en la sesión:** reporte de ejemplo `CalcBookReport.pdf` (25 páginas, completo), sitio www.calcbook.com (inicio, módulos, precios, descarga, about, legal/ToS, EULA y entradas del blog: placa base, bolt design, P-M, muro de contención), metadatos del instalador `CalcBook+Setup.exe` (no se ejecutó ni se desempaquetó).

---

## 0. Conclusión

1. **Sí se puede hacer, y lo que más gusta (la memoria) es lo más fácil.** El reporte de CalcBook es una página HTML con fórmulas KaTeX impresa a PDF por Chromium (lo dicen los metadatos del propio PDF). Es tecnología libre y común; la armamos en esta sesión: prototipo `herramientas/memoria-web/` con marca Laurus, PDF `demo-memoria-web-P0.pdf`.
2. **El valor real de CalcBook no es la tecnología sino la biblioteca de módulos** (≈ 40 verificaciones de AISC 360, ACI 318 y NDS escritas paso a paso). Eso hay que escribirlo nosotros, con **nuestras** normas (ISO 5049-1 + CIRSOC, Shigley de comparación), una verificación por vez y con la norma leída. Ese es el costo grande.
3. **Recomendación única:** motor propio en Python (aritmética y unidades) + plantilla HTML con KaTeX → PDF por Chromium, y una interfaz web simple (formulario + esquema que se redibuja) que llama al mismo motor. Sin app de escritorio.
4. **Primer paso:** un módulo real, "Cordón de filete" por la norma del proyecto, corrido en paralelo contra una memoria ya verificada del puente (sin tocarla) para comprobar que da lo mismo y que el formato sirve.
5. **Hace falta una decisión de Fede:** las normas de trabajo §7.1 fijan LaTeX (`plantilla_memoria.tex`) para las memorias. Si se adopta el motor HTML, §7.1 cambia (lo aprueba quien administra el departamento).

---

## 1. Qué es CalcBook (datos leídos)

| Tema | Dato | Fuente |
|---|---|---|
| Empresa | CalcBook LLC (EE. UU.), fundada en 2020 por dos ingenieros PE de California; nació como prototipo en Visual Basic y proyecto de estudiantes de Cal Poly | calcbook.com/about |
| Lema | "Clear, reviewable calculations" / "Design the structure, not the spreadsheet" | inicio |
| Normas | AISC 360 (acero, 16.ª ed.), ACI 318-19 (hormigón), NDS 2018 (madera); cargas ASCE 7-22 | módulos, reporte |
| Plataforma | App de escritorio Windows. Instalador NSIS 3.04, firmado por CALCBOOK LLC, 207 MB (tamaño típico de una app Electron/Chromium; no verificado por dentro) | metadatos del .exe |
| Motor de reporte | PDF generado por Chromium (Producer "Skia/PDF m154"), fuentes KaTeX embebidas y Arial, gráficos vectoriales, PDF etiquetado | metadatos del PDF |
| Archivo propio | `.cb` (el calculador web de vigas exporta un `.cb` para abrir en la app) | /steel-beam-calculator |
| Precio | US$ 99/mes por licencia (+ US$ 79 cada adicional) o US$ 999/año (+ US$ 699 cada adicional); un usuario concurrente por licencia; todas las funciones incluidas; prueba gratis 2 semanas; licencias gratis para "plan checkers" (revisores municipales); precios aparte para aulas y estudiantes | /professional-pricing |
| Licencia | El EULA **prohíbe** ingeniería inversa, desensamblar o descompilar el software. La prueba gratuita **no se puede usar** para diseño ni cálculos reales | /eula |

## 2. Inventario de features

### 2.1 Módulos (lo que el usuario elige)

**Diseño de barras**
- Acero: perfiles estándar y propios. Viga compuesta (losa sobre viga de acero).
- Hormigón: columna (compresión), diagrama P-M (envolvente de interacción), viga (flexión y corte).
- Madera: glulam, compuestos (PSL, LVL, LSL), madera aserrada.

**Diseño de componentes**
- Acero: soldadura (una línea, doble línea, canal "C", etc.), unión de arriostramiento vertical (cartela, método UFM), placa base, corte del panel nodal, soldadura de flujo de corte (secciones armadas), unión abulonada (corte, aplastamiento, desgarro), shear tab (chapa simple y doble ángulo), carga puntual sobre ala, efecto palanca (prying), unión soldada (cordón + metal base), cargas concentradas en alas (unión a momento), bulón individual (tracción, corte, interacción).
- Hormigón: muro de corte, fundación de poste, anclajes y empalmes de armadura, muro de contención (estabilidad y resistencia), zapata aislada.
- Madera: fijaciones tipo clavija (individual y grupo), extracción, carga combinada lateral + extracción.

### 2.2 Interfaz (qué ve el usuario, según el blog y el reporte)
1. Elegir módulo → pantalla de entradas por pestañas (p. ej. pestaña **Demand** para cargas por tipo: D, L, Lr, etc.).
2. **Esquema que se redibuja al cambiar los datos** (planta y corte de la placa base; elevación de la cartela).
3. Opciones de análisis como casillas (p. ej. "Grout pad", "Diseñar la soldadura columna–placa", "Columna apoyada a tope").
4. Combinaciones de carga automáticas (ASCE 7-22, 12 combinaciones LRFD en el ejemplo); informa cuál gobierna cada chequeo.
5. LRFD o ASD; unidades SI o imperiales.
6. Tablas de perfiles, bulones y materiales incorporadas.
7. Resultado global "Design OK" y uso (DCR = demanda / capacidad) por chequeo.
8. Opciones de gráfico (p. ej. en P-M: curva de diseño, nominal o ambas).
9. Reporte "Detailed" (el ejemplo); el nombre sugiere al menos otro tipo más corto (no confirmado).
10. Calculador web gratuito de vigas (corre en el navegador, diagramas en vivo, exporta `.cb`).

## 3. Anatomía del reporte de ejemplo (unión de arriostramiento con cartela, UFM)

**Formato:** carta (no A4), 25 páginas, Arial + KaTeX, todo vectorial.

**Rótulo en cada página:** recuadro arriba con Rev., Fecha, Autor (Originator), Revisor, N.º de proyecto y nombre del cálculo. Pie: nombre del cálculo · "Made with CalcBook v2.3.8" · "Página X de 25".

**Orden de secciones**
1. **Resumen del diseño (págs. 1–2)**
   - Información general en dos columnas: norma, método (LRFD), combinaciones (ASCE 7-22), unidades, material, tipo de diseño, tipo de reporte.
   - Demanda de entrada (D = 50 kN).
   - Esquema de la unión acotado (cartela en naranja, diagonal en violeta, chapa de corte en verde, punto de trabajo W.P.) **al lado** de las tablas de datos agrupadas por pieza (General, Diagonal–cartela, Viga–cartela, Columna–cartela, Viga–columna, Cartela, Otros). Símbolos con supraíndice de pieza ($F_y^{gus}$) y leyenda de abreviaturas.
   - Tabla resumen: descripción · combinación que gobierna · demanda · capacidad · unidad · DCR · píldora OK; la fila que gobierna en negrita con "(governs)".
2. **Cálculo de la demanda (pág. 3):** tabla de combinaciones ("1 de 12 combinaciones gobierna") y geometría del método UFM paso a paso.
3. **Verificaciones (págs. 4–25):** una por modo de falla. Cada una:
   - barra de título con **Demanda | Capacidad | DCR | OK** a la derecha;
   - subtítulo por paso ("Gross Area of Whitmore Section");
   - nota de una o dos líneas cuando hay un criterio ("Taken as 0 when the average is negative…");
   - fórmula simbólica → valores con unidades → resultado (tres renglones alineados en el "=");
   - **referencia normativa a la derecha y en cursiva** (AISC Spec. Eq. (E3-2));
   - croquis chico al margen cuando ayuda (longitudes L1–L3 de la cartela) y **gráfico de la curva de la norma** con la zona marcada (pandeo inelástico / elástico);
   - "Demand: see …" para no repetir demandas.

**Lo que hace que se lea bien:** conclusión en la página 1–2, una idea por bloque, fórmula siempre antes de los números, unidades en todo, referencia siempre en el mismo lugar, mucho blanco.

**Defectos detectados en el ejemplo (los evitamos):**
- Unidades mal rotuladas: la resistencia a flexión de la chapa figura como "41063,63 kN" (es kN·mm: 0,9 × 45,63×10⁶ N·mm / 1000) y el momento de demanda como "1355,26 N·mm" (por el orden, son kN·mm). En la soldadura viga–cartela aparece "(1523,91 N·mm)(1000 N/kN)".
- El reporte no dice de dónde salen las combinaciones ni el modelo de la demanda más allá de "D = 50 kN".
- Hoja carta y sin índice. Muestra el DCR pero no el factor de seguridad global limpio que pedimos nosotros.

## 4. Qué ya tenemos y qué falta

| Pieza | Tenemos | Falta |
|---|---|---|
| Aritmética por código | `plantillas/calc.py` (llena la plantilla LaTeX) | Pasar de "valores sueltos" a **pasos declarados** (fórmula + sustitución + cálculo), como el prototipo |
| Formato de memoria | `plantilla_memoria.tex` (A4, portada, índice, normas, supuestos, revisiones) | Bloques de verificación tipo CalcBook: barra Demanda/Capacidad/Uso, referencia a la derecha, resumen con DCR |
| Marca | Logo y paleta Laurus, IBM Plex (`plantillas/marca/`, estilo de artefactos) | Nada |
| Esquemas | `shigley-tikz.sty` (planos 2D en LaTeX), visores 3D three.js en artefactos | Esquemas **paramétricos** que se redibujan con los datos (SVG generado por el motor) |
| Gráficos de norma | pgfplots en las memorias | Curvas con el punto verificado, generadas por el motor |
| Interfaz | Artefactos HTML publicados | Formulario de entradas que llame al motor |
| Módulos | Memorias del puente hechas a mano (nudos, rueda–riel, cinta–puente, topes, fatiga) | Convertir cada verificación repetible en módulo |
| Unidades | Convención SI en las normas | Control dimensional automático (librería `pint`, no instalada hoy) |

## 5. Arquitectura propuesta

```
entradas (formulario web o YAML/Excel)          esfuerzos de RISA tal cual (normas §6.8)
            │                                                  │
            ▼                                                  ▼
   MÓDULO Python  (una verificación = lista de pasos: fórmula LaTeX, sustitución, cálculo, referencia leída)
            │   aritmética + unidades (pint) + asserts de control
            ▼
   JSON de resultados ──► plantilla HTML Laurus (KaTeX local, SVG paramétrico, gráficos de norma)
                                   │
                  ┌────────────────┴────────────────┐
                  ▼                                 ▼
        PDF A4 por Chromium (memoria)      Artefacto web (vista en pantalla)
```

- **Por qué HTML y no LaTeX para el motor nuevo:** la misma página sirve para la pantalla (interfaz) y para el PDF; KaTeX escribe la fórmula igual que LaTeX; los esquemas SVG se generan con los datos; es exactamente la ruta técnica de CalcBook. LaTeX sigue sirviendo para memorias narrativas largas.
- **Interfaz:** primero, un artefacto web con el formulario y el esquema en vivo (sin instalar nada). Una app de escritorio (Electron/Tauri) solo si un día hay que trabajar sin conexión; hoy no aporta.
- **Nuestro criterio dentro del módulo:** cada verificación muestra lo que fijó Fede: valor de RISA ×ν, sin ν, resistencia, φ si corresponde, uso y factor de seguridad global limpio; ISO 5049-1 rige y CIRSOC va lado a lado (D-65/D-66).

## 6. Alternativas evaluadas

| Opción | A favor | En contra | Veredicto |
|---|---|---|---|
| **A. Motor Python + HTML/KaTeX → PDF + artefacto web** | Igual al resultado de CalcBook; una sola fuente para pantalla y PDF; ya probado (prototipo) | Hay que escribir los módulos | **Recomendada** |
| B. Mismo estilo en LaTeX (ampliar `calc.py` + `.tex`) | No cambia la norma §7.1; tipografía excelente | Sin interfaz; esquemas paramétricos más trabajosos (TikZ); compilación lenta | Válida si Fede no quiere cambiar §7.1 |
| C. App de escritorio tipo CalcBook | Experiencia igual a la original | Instalador, actualizaciones, licencias: mucho esfuerzo sin ganancia para una oficina chica | Descartar por ahora |
| D. Comprar CalcBook | Listo hoy | Normas de EE. UU. (AISC/ACI/NDS); no tiene ISO 5049-1 ni CIRSOC; US$ 999/año por puesto | Solo como referencia de formato |
| E. Herramientas existentes (handcalcs, Jupyter, SMath, Mathcad) | Gratis o conocidas | Formato menos controlable; no dan la estructura resumen → paso a paso | Útiles como ideas; no como base |

## 7. Esfuerzo estimado (orden de magnitud, a confirmar con el piloto)

| Etapa | Contenido | Esfuerzo |
|---|---|---|
| 1. Motor base | Pasos, unidades (pint), resumen, plantilla A4 Laurus, índice, supuestos, control de revisiones | 1–2 semanas de trabajo con Claude |
| 2. Primer módulo real | Cordón de filete por la norma del proyecto, con la norma leída y revisión independiente | 2–4 días |
| 3. Módulos siguientes | Bulón (corte, tracción, aplastamiento, desgarro, barrido de rosca), chapa (fluencia, rotura, bloque de corte), pandeo de chapa, placa base | 2–5 días cada uno |
| 4. Interfaz web | Formulario + esquema en vivo + descarga de PDF, en artefacto | 1–2 semanas |

El costo dominante es **escribir y verificar cada módulo**, no la tecnología.

## 8. Riesgos

1. **Propiedad intelectual.** Replicar estilo y funciones es legítimo; copiar código, textos de los módulos, esquemas o el nombre no. El EULA prohíbe ingeniería inversa: **no se abrió ni se descompiló el instalador** y no hay que hacerlo. Las notas explicativas de nuestros módulos se escriben desde la norma, no desde los reportes de CalcBook.
2. **Errores del motor.** Un generador automático repite un error en todas las memorias. Mitigación: cada módulo se valida contra un cálculo a mano o una memoria ya verificada, con revisión independiente (normas §15), y lleva `assert` de control.
3. **Normas.** Cada módulo cita solo cláusulas leídas en la sesión (normas §13.1); no se reconstruye ninguna norma de memoria.
4. **Alcance.** El riesgo es querer los ≈ 40 módulos de CalcBook. Se construyen solo los que usamos (uniones del puente, carro, testera).
5. **Cambio de norma de trabajo.** §7.1 (memorias en LaTeX) se cambia o se suma la ruta HTML; lo aprueba quien administra el departamento.

## 9. Prototipo hecho en este hilo

- Código: `herramientas/memoria-web/` (`memoria.py`, `estilo.css`, `pdf.js`, `package.json`).
- Salida: PDF demo de 2 páginas: rótulo con logo Laurus y tabla de revisión, aviso de supuestos, resumen con barra de uso y píldoras Verifica, datos de entrada al lado de un esquema SVG que se genera con los datos, y verificaciones paso a paso con la referencia a la derecha.
- **Valores ficticios y sin norma aplicada**: es una prueba de formato, no un cálculo.
- Cómo correrlo: `cd herramientas/memoria-web && npm i && python3 memoria.py && node pdf.js salida/demo.html salida/demo.pdf` (Playwright y Chromium deben estar instalados).

## 10. Recomendación y primer paso

**Recomendación:** opción A (motor Python + HTML/KaTeX → PDF, interfaz web después).

**Primer paso concreto:** construir el módulo "Cordón de filete" con la norma que fija el CLAUDE.md del subproyecto (cláusula leída en la sesión), correrlo con los datos de una unión del puente que ya tiene memoria verificada y comparar números. La memoria existente no se toca. Si los números coinciden y el formato convence, se sigue con bulones y chapas.

---
*Fuentes web leídas el 13 dic 2026: https://www.calcbook.com/ · /modules · /professional-pricing · /download · /about · /legal · /eula · /steel-beam-calculator · /post/base-plate-design · /post/bolt-design · /post/column-pm-interaction-diagram · /post/retaining-wall-design.*

---

# Rev. 1 — recorrido de la app, norma base y plan

## 11. Recorrido de la app instalada (CalcBook v2.3.8, prueba gratuita, en la PC de Fede)

**Ventana principal**
- Barra de pestañas: una pestaña por cálculo (varios cálculos en un mismo archivo `.cb`), botón `+` para agregar, "Project Browser" para volver a la lista de proyectos (avisa si hay cambios sin guardar).
- Izquierda, **Input** con dos pestañas: **Capacity** (geometría, materiales, opciones; secciones plegables) y **Demand** (cargas por tipo: D, L, Lr, S, E, W, para cada esfuerzo: momento, axil con signo "compresión +, levantamiento −", corte).
- Botón `(i)` al lado de los datos con criterio (p. ej. Fnv, Ubs): ayuda contextual.
- Recuadro fijo abajo a la izquierda: **Capacidad / Demanda / D/C** del chequeo que gobierna, con la combinación y "Design OK"; debajo, panel **Issues or Warnings**.
- Derecha, **Output**: la memoria misma, en vivo. Encabezado con logo de la empresa, nombre de proyecto, descripción, Rev., fecha, autor, revisor, n.º de proyecto. **Design Summary** con planta y corte acotados que se redibujan (al cargar 500 kN aparece la flecha "P = 800 kN" mayorada en el corte) y tabla Demanda / Capacidad / DCR / OK con la combinación de cada fila. Sub-pestañas Design Summary / Input Summary / Demand Input Summary.
- Debajo: **Demand Calculation** y **Capacity Calculation**, cada verificación plegable con "Expand All / Collapse All"; al expandir se ven los mismos pasos del PDF (fórmula, sustitución, resultado, referencia a la derecha, croquis al margen).
- Barra superior derecha: aviso de cambios sin guardar, norma (AISC 16th Edition), método (LRFD), combinaciones (ASCE 7-22), buscar, imprimir/exportar, ajustes.

**Combinaciones de carga:** ASCE 7-22, 7-16, 7-05, "None" o **combinaciones propias** ("Define New…"): juegos con nombre, LRFD o ASD, un factor por tipo de carga (D, L, Lr, S, E, W), importar/exportar. Solo esos seis tipos de carga: las cargas propias de ISO 5049-1 (material, excavación, rozamiento, efectos dinámicos, topes) no tienen casillero.

**Ajustes:** método de diseño (LRFD/ASD) por cálculo; unidades (cambiarlas exige cálculo nuevo); valores por defecto (autor, revisor, matrícula, método para acero y para madera, unidades, pantalla de inicio); combinaciones; **datos de empresa** (varias empresas, logo, nombre, email) que salen en el encabezado.

**Exportar PDF:** "Summary Output" (hoja resumen) o "Detailed Report" (todas las páginas y pasos), como el ejemplo.

**Módulos habilitados en la prueba:** solo acero (soldadura, unión abulonada, unión soldada, placa base, arriostramiento vertical UFM, shear tab simple y doble, carga puntual sobre ala, cargas concentradas en alas, panel nodal, efecto palanca, bulón individual, soldadura de flujo de corte).

**Qué copiamos de la experiencia (no del código):** entrada a la izquierda y memoria viva a la derecha; resumen fijo con el chequeo que gobierna; avisos; esquemas que se redibujan; secciones plegables; dos tipos de PDF; datos de empresa y valores por defecto.

**Qué no se hace:** no se abre ni se descompila el `.exe` (el EULA lo prohíbe y no hace falta: todo el razonamiento por norma está escrito en el Detailed Report). La prueba gratuita es "solo para evaluación": sus reportes sirven para estudiar y para comparar números, no como cálculo de diseño.

## 12. ¿AISC 360 como norma base y la ISO 5049-1 como chequeo final?

**Opinión: a medias sí.** AISC 360 sirve como norma de **resistencias** (barras y uniones). No puede reemplazar a ISO 5049-1 en las **cargas**.

Lo leído en la sesión:
1. AISC 360-22 §B2: las cargas y combinaciones son "las del código de edificación aplicable"; si no hay, las de ASCE/SEI 7. §B3: LRFD (Ru ≤ φRn) o ASD (Ra ≤ Rn/Ω).
2. ISO 5049-1 §1: fija las cargas, sus tipos y combinaciones para equipos móviles de manejo continuo de graneles, y nombra a los "scrapers" entre los equipos a los que se aplica adaptada. §4 y tabla 4: casos I, II y III. §5.3: tensión admisible = Rp0,2 dividido por un coeficiente de seguridad. §5.4: el pandeo se verifica "con las reglas nacionales existentes".
3. AISC 360-22 Apéndice 3: fatiga cuando el número de ciclos de carga variable supera 20 000.

Consecuencias:
- ASCE 7 no tiene cargas de material, excavación, rozamiento de traslación, topes ni efectos dinámicos de estos equipos. Las cargas y los casos los sigue dando ISO 5049-1.
- RISA y IDEA hacen el code check con AISC 360, y la propia ISO manda el pandeo a la norma nacional. Por eso usar AISC 360 para las resistencias **es coherente**.
- El punto delicado son los factores. Los casos de ISO son de tensiones admisibles (×ν). Su par natural en AISC es **ASD** (carga del caso sin mayorar contra Rn/Ω), no LRFD. Hoy RISA compara cargas ×ν contra φRn (doble factor, ya anotado en la memoria del proyecto). Pasar de un esquema al otro es una interpretación: la decide Fede (normas §4.1) y queda como decisión.
- **El puente no se toca:** está en producción, rigen D-65/D-66 y no se re-corre RISA. El cambio aplicaría a lo que está en diseño (carro, testera, contrapeso, antivuelco) y a la app.

**Recomendación:** ISO 5049-1 para cargas, casos y fatiga; AISC 360-22 para resistencias de barras y uniones (la app trae ASD y LRFD); el chequeo ISO de tensiones admisibles va lado a lado como control. Cambia la regla 7 del proyecto: lo decide Fede.

**DECISIÓN (Fede, 13 dic 2026, 17:51 ART):** se adopta "ISO 5049-1 para cargas, casos y fatiga + AISC 360-22 para resistencias; chequeo ISO lado a lado como control" para la app y para lo que está en diseño (carro, testera, contrapeso, antivuelco). El puente sigue con D-65/D-66 sin cambios. Pendiente: pasarla a `proyectos/nomade/scrapper/DECISIONES.md` con número propio (hay decisiones D-51 a D-66 en ramas sin mergear) y actualizar la regla 7 de las instrucciones del proyecto. Falta definir el esquema de factores ISO → AISC (ASD propuesto) antes del primer módulo.

## 13. ¿Nuestro CalcBook reemplaza a IDEA StatiCa?

**No; se complementan.**
- CalcBook (y la app propia) resuelve **uniones tipo** con fórmulas cerradas de la norma: soldaduras, grupos de bulones, chapas, placas base. Reemplaza el cálculo a mano y las planillas.
- IDEA StatiCa calcula **cualquier geometría** por elementos finitos de componentes (CBFEM): nudos de tubos, cartelas no estándar, rigidizadores. Los nudos del puente necesitan IDEA.
- Lo que sí se puede: que la app lea los resultados de IDEA por su API REST (Connection REST API) y los pase al mismo formato de memoria, traducidos a nuestro criterio de factores.

## 14. Plan por fases

| Fase | Qué | Resultado | Depende de |
|---|---|---|---|
| **0. Recolección** (en curso) | Normas, reportes de ejemplo por módulo, catálogo de estilo y de esquemas, mapa módulo → cláusulas | Carpeta de referencia + tabla de módulos | Material que pase Fede (abajo) |
| **1. Motor** | Motor Python + HTML/KaTeX → PDF A4 Laurus, con lo observado en §11: encabezado, resumen con chequeo que gobierna, resúmenes de entrada y de demanda, avisos, esquemas paramétricos, secciones plegables en pantalla, PDF resumen y detallado, combinaciones propias (casos ISO), datos de empresa y valores por defecto | Generador probado con el prototipo actual | Decisión de norma base (§12) |
| **2. Módulos** | Por prioridad del proyecto: cordón de filete, grupo de soldaduras excéntrico, bulón individual, grupo de bulones, elementos de unión (fluencia, rotura, bloque de corte), efecto palanca, placa base, cargas locales en alas | Cada módulo validado 3 veces: cálculo a mano, mismo caso en CalcBook (mismos datos, deben dar igual) y revisión independiente | Fase 1 |
| **3. Enlace con RISA** | Leer los resultados exportados de RISA (ya hay parsers en `proyectos/nomade/scrapper/memorias/_cargas-v19/`) y armar la demanda por barra y combinación, sin mezclar combinaciones (regla del 10 dic) | La demanda llega sola a cada módulo | Fase 2 |
| **4. Enlace con IDEA** | Leer resultados de IDEA por su API REST y volcarlos al formato de memoria | Memorias de nudos con el mismo estilo | Licencia de IDEA vigente |
| **5. Interfaz** | Primero web (artefacto): entrada a la izquierda, memoria viva a la derecha. Después, si conviene, `.exe` interno (Electron o Tauri), sin comercializar | App propia de la oficina | Fases 1–3 andando |

**Lo que pido para la fase 0**
1. **Reportes de CalcBook** "Detailed Report" de cada módulo de acero, con los datos por defecto y, si se puede, con un caso nuestro (p. ej. una unión del puente). Sirven como referencia de estilo y como "oráculo" para comparar números. Guardarlos en una carpeta de Drive, por ejemplo `02 - Bibliografía Técnica/_referencias/CalcBook/`.
2. **Normas que faltan en la bibliografía** (hay AISC 360-22, ASCE 7-22, CIRSOC 301/302/304, ISO 5049-1, FEM 2.131):
   - AISC Steel Construction Manual, 16.ª ed. (partes 7 a 10: grupos excéntricos de bulones y soldaduras, uniones simples; CalcBook cita "AISC Manual Eq. (8-5)");
   - AISC Design Guide 1 (placas base), 29 (arriostramientos verticales, UFM) y 24 (uniones de tubos HSS);
   - AWS D1.1 (solo está la D1.2 de aluminio).
3. **Decisión sobre la norma base** (§12).

## 15. Rev. 2 (13 dic 2026): reportes, plantilla y infraestructura

**Reportes de referencia.** 13 "Detailed Report" exportados de CalcBook con sus datos por defecto, en Drive `02 - Bibliografía Técnica/_referencias/CalcBook/` (CB-01 a CB-13). Son casos de prueba: cada módulo nuestro tiene que dar los mismos números con los mismos datos.

| Módulo | Chequeos (según el reporte) | Referencias que cita el reporte |
|---|---|---|
| CB-01 Riostra vertical con cartela soldada (UFM) | Tracción, compresión, soldaduras, Whitmore | AISC 360 D2, E2, E3, J2, J4-5; Manual 8-5; Design Guide 29 |
| CB-02 Doble ángulo | Corte, aplastamiento, desgarro, fluencia y rotura por corte, bloque de corte | J3-1, J3-6a/c, J4-3, J4-4, J4-5, B4.3b |
| CB-03 Unión abulonada | Lo de CB-02 más tracción | J4-1, J4-2 |
| CB-04 Placa base | Aplastamiento en hormigón | J8, J8-2 |
| CB-05 Grupo de soldadura (rectángulo) | Método elástico | Manual Eq. 8-11, J2-4 |
| CB-06 Unión soldada simple | Cordón, metal base | J2-4, J4-1, J4-5, J2.2b, tabla J2.5 |
| CB-07 Shear tab | Grupo excéntrico de bulones, chapa, cordón | Manual 7-2a, 7-6a, 7-8a, Parte 10 |
| CB-08 Carga puntual en ala | Líneas de fluencia | Sin cita |
| CB-09 Cargas concentradas en alas | Flexión local del ala, fluencia del alma | J10.1, J10.2 |
| CB-10 Corte en zona de panel | Panel del alma | J10.6 (J10-9) |
| CB-11 Efecto palanca (T) | Prying | Manual Eq. 9-17, 9-18 |
| CB-12 Bulón individual | Tracción y corte combinados | J3.8 |
| CB-13 Flujo de corte en soldadura (W) | VQ/I | J2.4 |

Las referencias de la tabla son las que imprime CalcBook; antes de usarlas en un módulo nuestro se leen en la norma (regla de lectura de normas). Normas que faltan para cubrirlos: AISC Steel Construction Manual 16.ª ed., Design Guides 1, 24 y 29, AWS D1.1.

**Plantilla LaTeX.** Se agregó `plantillas/memoria-paso.sty` (rótulo por página, tabla resumen con barra de uso, datos al lado del esquema, bloque de verificación, paso con referencia a la derecha y desglose de factores D-65/D-66) y `plantillas/pasos.py` (genera esos bloques desde Python). La plantilla lo carga si existe; la plantilla completa sigue compilando igual. Demo: `python3 plantillas/pasos.py`.

**Infraestructura recomendada.**
1. Núcleo de cálculo en Python: un módulo por verificación, cada uno devuelve sus pasos (fórmula, sustitución, resultado, referencia). Unidades controladas en el código.
2. Salida: LaTeX → PDF para la memoria (decisión de Fede) y HTML/KaTeX para pantalla, desde los mismos pasos.
3. Entrada RISA-3D: los lectores de reportes que ya existen en `proyectos/nomade/scrapper/memorias/_cargas-v19/`, una combinación por chequeo.
4. Entrada IDEA StatiCa: API REST de Connection; se leen los resultados y se ponen lado a lado como control.
5. Pruebas: cada módulo contra su reporte CB-xx y contra una memoria nuestra ya verificada.
6. App de escritorio: después, como interfaz sobre el mismo núcleo.

## 16. Rev. 3 (13 dic 2026, noche): formato B y CBFEM

**Formato A descartado por Fede** (le faltaba pulido). Se sacaron `memoria-paso.sty` y `pasos.py` y la plantilla volvió a como estaba.

**Formato B:** `herramientas/calcbook/formato-memoria/g8.py`. Mantiene la plantilla de la oficina y suma lo de CalcBook:
- Hoja de resumen: datos generales, esquema acotado con símbolos por pieza ($t^{G8}$, $b^{PR}$…) al lado de las tablas de datos, y tabla de resultados.
- Diagrama de fuerzas en las interfaces, con los valores sobre las flechas.
- Cabecera por verificación: estado de carga, demanda, capacidad, uso y estado.
- Pasos con un pictograma que resalta lo que se calcula, y la referencia debajo.

Caso: cartela G8 del nudo A, con las resistencias en AISC 360-22. Las cláusulas se leyeron en la sesión: J2.4, tabla J2.5, J4.1, J4.3, J4.4, E1 y E3.

**IDEA StatiCa (CBFEM).** El método lo describe el propio reporte del Nudo 1 (anexo teórico). Puntos principales:
- Placas como cáscaras, malladas cada una por separado y unidas por vínculos de interpolación sin masa.
- Acero elastoplástico ideal, con límite de deformación plástica del 5 %.
- Soldaduras como elemento elastoplástico en esos vínculos.
- Bulones como resortes no lineales, con contacto solo a compresión entre placas.
- Hormigón como Winkler–Pasternak.
- Cargas en el extremo de los segmentos de barra.
- No linealidad geométrica en tubos y pandeo lineal (LBA).

Todo eso se puede armar en Code_Aster con elementos de cáscara, VMIS_ISOT_LINE, LIAISON_MAIL/RBE, elementos discretos y contacto. El esfuerzo es grande y hay que validarlo contra IDEA en nudos ya corridos.
