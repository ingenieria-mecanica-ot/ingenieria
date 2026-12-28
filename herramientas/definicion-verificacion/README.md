# Definición: verificación analítica de uniones y piezas

Página donde se cierran las reglas de la skill `verificacion-analitica` (antes `verificacion-uniones`). Mismo método que `definicion-fea-idea` (FEA e IDEA StatiCa).

- `reglas.json`: fuente única. Se edita solo este archivo.
- `esquemas.js`: un esquema de línea por caso, con el estilo del artefacto de reglas de SolidWorks.
- `construir.py`: arma `index.html` (la página) y `plugin/skills/verificacion-analitica/reglas.md` (lo que lee la skill). Controla que cada referencia exista.
- Las respuestas quedan en la base de la página, colección `respuestas`, un documento por punto. Las de la primera tanda (V01 a V13 y S01 a S06, 28 dic 2026) ya son reglas. Faltan F01 a F06.

Página: https://claude.ai/artifact/JaUmXCqeLKVMDqCs8zyK4R (carpeta Común). Se actualiza siempre en ese mismo link.
