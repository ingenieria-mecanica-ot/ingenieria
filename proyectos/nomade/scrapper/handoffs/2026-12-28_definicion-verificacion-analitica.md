# Definición de la verificación analítica (28 dic 2026)

**Hecho.**
- Fede respondió los 18 puntos y definió el orden del diseño (D-150 a D-152).
- La skill `verificacion-uniones` pasó a `verificacion-analitica` (plugin 0.3.9): suma flujo, dimensionado, factores y piezas. Lee `reglas.md`, generado desde `herramientas/definicion-verificacion/reglas.json`.
- Página al día, con 61 reglas, 12 casos con esquemas en el estilo de SolidWorks y 1 punto por definir: https://claude.ai/artifact/JaUmXCqeLKVMDqCs8zyK4R.
- Normas §6.9.

**Hallazgos, sin corregir todavía.**
- Las memorias usan 6 mm de cateto (D-94); rige el espesor de la pieza más delgada (D-146).
- Las memorias del puente están con RISA V23; la vigente es V24.
- Ninguna de las 41 memorias tiene la tabla de identificación de la unión (D-115), la unión desarmada completa (D-120) ni las vistas finales (D-117). Control hecho buscando en el texto de los `.tex`.

**Sigue.**
1. Fede responde F07 en la página (colección `respuestas`): tubos con 0,93 del espesor en la biblioteca de RISA, RISA cierra los perfiles. Falta probar esa carga en RISA. Con 0,93 y esquinas vivas, la sección de RISA queda 2 a 7 % mayor en área y 3 a 13 % en módulo que la real (radio exterior de dos espesores, seis tubos calculados).
2. Biblioteca única de fórmulas, con una prueba por fórmula.
3. Corregir la plantilla automática y reemitir las 41 memorias una sola vez.

**No verificado.** La skill ampliada no se probó en un caso nuevo de punta a punta. Placa base y anclajes no tienen procedimiento hasta el primer caso real.
