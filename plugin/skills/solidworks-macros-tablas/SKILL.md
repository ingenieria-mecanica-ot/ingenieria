---
name: solidworks-macros-tablas
description: Escribir o corregir macros VBA de SolidWorks, archivos de ecuaciones y tablas de diseño (Excel) para SolidWorks. Usar cuando el responsable pide una macro, cambiar una macro del banco, exportar piezas o STEP, cargar propiedades, o armar una tabla de diseño o un archivo de ecuaciones.
---

# SolidWorks: macros, ecuaciones y tablas de diseño

Fuente: `.claude/rules/normas-de-trabajo.md` §9.4 y §11.1–11.2, y el banco `macros/banco-macros-solidworks.md`.

## Macros VBA
1. Leer el banco antes de escribir: ¿ya existe una macro que lo haga? Reusar.
2. Numeración: la del banco del responsable. La n.º 16 exporta gussets/bridas a STEP; cada macro nueva toma el número libre siguiente del banco.
3. **Firma de cada llamada de la API:** antes de usar un método que el banco no usó, buscarlo en la documentación (Context7 tiene la API de SolidWorks: `/websites/help_solidworks_english_api`). No adivinar métodos ni argumentos.
4. Confirmar el idioma de la instalación en esa PC (nombres de planos, sufijos `@Ecuaciones`/`@Equations`): es un dato a confirmar en las normas.
5. Macros que modifican: no guardan solas salvo pedido; dejan log `log_<macro>.txt` con `[OK] / [REVISAR] / [ERROR]`; tienen modo `SOLO_PRUEBA_N`.
6. Se entregan **siempre completas** (el .bas entero), nunca el fragmento modificado.
7. Agregar la macro al banco: número, nombre, qué hace, configuración, si guarda o no, log que genera.

## Archivos de ecuaciones
- `.txt` en UTF-8 **con BOM** y fin de línea **CRLF**.
- Son la fuente única de la geometría paramétrica. Sin líneas `D@Sketch` en los maestros.

## Tablas de diseño (Excel)
- Fila 1: título. Fila 2: encabezados. Configuraciones desde la fila 3.
- Todos los valores como **texto literal que empieza con `=`**, con unidades explícitas y sin redondear: `=42mm/2`, `=3/4in/2`; pulgadas cuando corresponda; `/2` embebido para radios de croquis de revolución. En Excel se escribe con apóstrofe (`'=32mm`), no como fórmula. Si no, SolidWorks no levanta la tabla.
- Se entrega el **.xlsx completo** (skill xlsx), no bloques para pegar: el portapapeles HTML duplica el apóstrofe.
- Propiedad de sección: se llama "Description".

## Separador decimal
Hay PC con coma y PC con punto como separador. Toda planilla que se pegue en otro programa (IDEA StatiCa, SolidWorks) permite elegir el separador.
