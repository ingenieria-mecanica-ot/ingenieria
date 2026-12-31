# Definición: verificación analítica de uniones y piezas

Página donde se cierran las reglas de la skill `verificacion-estructural` (antes `verificacion-analitica`): uniones, perfiles, chapas y nervios. Soportes y agregados: `../definicion-piezas`. Ejes y mecanismos: `../definicion-mecanismos`. Mismo método que `definicion-fea-idea` (FEA e IDEA StatiCa).

- `reglas.json`: fuente única. Se edita solo este archivo.
- `esquemas.js`: un esquema de línea por caso, con el estilo del artefacto de reglas de SolidWorks.
- `construir.py`: arma `index.html` (la página) y el `reglas.md` de las dos skills. Controla que cada referencia exista.
- Las respuestas quedan en la base de la página, colección `respuestas`, un documento por punto. V01 a V13, S01 a S06 y F01 a F06 (28 dic 2026) ya son reglas, salvo F03, que Fede devolvió: siguió como F07 y, con el desglose del 0.93, como F08. Los números de la barra M272 salen de `ejemplo_factores.py`.

Página: https://claude.ai/artifact/JaUmXCqeLKVMDqCs8zyK4R (carpeta Común). Se actualiza siempre en ese mismo link.
