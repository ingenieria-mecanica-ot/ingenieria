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
1. F08 cerrado (D-154): tubos con 0.93 en RISA. Corridas V26 y V16 hechas; resultados en `memorias/_cargas-v26/RESULTADOS.md`.
2. Biblioteca única de fórmulas, con una prueba por fórmula.
3. Corregir la plantilla automática y reemitir las 41 memorias una sola vez, con V26 y V16, el momento en la pared del tubo (D-153, Manual AISC ec. 9-32) y el cateto pedido al taller.

**No verificado.** La skill ampliada no se probó en un caso nuevo de punta a punta. Placa base y anclajes no tienen procedimiento hasta el primer caso real.

## Espesor de los tubos: qué se leyó (28 dic)
- AISC 360-22 B4.2: 0,93 del nominal en todo tubo que no sea ASTM A1065 o A1085. Rige, porque AISC rige la resistencia.
- CIRSOC 302-2005 §1.4: dimensiones nominales si se cumplen las tolerancias IRAM. No se aplica: sería mezclar normas.
- IRAM-IAS U 500-2592 §4.10.3 y U 500-42 tablas 6 y 7: la pared puede venir hasta 6 % más fina (3,2, 4,75 y 6,35 mm).
- Decidido: 0.93 cargado una vez en RISA (D-154).
- Probado: RISA toma las propiedades cargadas (con esquinas redondeadas) y el peso se mantiene con la densidad corregida.

## Para la reemisión: dato del hilo de FEA sobre NS-10 superior (sin comprobar acá)
- Corrieron `fatiga_nudos.py` (J1) con la V26. Chapa de la cruz vertical: 0.97 a 0.17 (ya es 50×50). Chapa de la cruz horizontal: 0.44 a 0.74 por AISC y 1.03 por ISO 5049-1 de control (N525, tensores): lleva propuesta al final de la memoria.
- Ancho de Whitmore: `lib/cartela.py` recorta los dos lados por igual y da 55 mm; el FEA lee 82 mm. Es una interpretación: la decide Fede.
- Cordón de la chapa de la diagonal contra la columna: 0.19 en el FEA y 0.08 en la memoria. Verifica, pero hay que revisar el reparto.
- Fuente: rama claude/project-thread-6nw1l4 (PR 58), `simulacion/ns10-superior/RESULTADOS.md` §4. Su revisión independiente seguía en curso.
