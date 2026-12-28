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
1. Fede responde F08 en la página (colección `respuestas`): tubos con 0,93 del espesor en la biblioteca de RISA, RISA cierra los perfiles. Falta probar esa carga en RISA. Con 0,93 y esquinas vivas, la sección de RISA queda 2 a 7 % mayor en área y 3 a 13 % en módulo que la real (radio exterior de dos espesores, seis tubos calculados).
2. Biblioteca única de fórmulas, con una prueba por fórmula.
3. Corregir la plantilla automática y reemitir las 41 memorias una sola vez.

**No verificado.** La skill ampliada no se probó en un caso nuevo de punta a punta. Placa base y anclajes no tienen procedimiento hasta el primer caso real.

## Espesor de los tubos: qué se leyó (28 dic)
- AISC 360-22 B4.2: 0,93 del nominal en todo tubo que no sea ASTM A1065 o A1085. Rige, porque AISC rige la resistencia.
- CIRSOC 302-2005 §1.4: dimensiones nominales si se cumplen las tolerancias IRAM. No se aplica: sería mezclar normas.
- IRAM-IAS U 500-2592 §4.10.3 y U 500-42 tablas 6 y 7: la pared puede venir hasta 6 % más fina (3,2, 4,75 y 6,35 mm).
- F08 abierto: mantener 0,93 cargado una vez en la biblioteca de RISA. Si Fede elige el nominal, se cambia D-119.
- Falta probar la carga de los tubos con 0,93 en RISA. RISA queda 2 a 8 % por debajo de la memoria por las esquinas vivas, y el peso propio de los tubos baja hasta 5 % (se compensa en la densidad).
