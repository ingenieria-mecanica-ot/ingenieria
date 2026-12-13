# CalcBook: análisis de features y factibilidad de una app propia

**Fecha:** 13 dic 2026 · **Pedido de:** Fede · **Estado:** investigación y propuesta (no se construyó la app; Fede decide)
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
