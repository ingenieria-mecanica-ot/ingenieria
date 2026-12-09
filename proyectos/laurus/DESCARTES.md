# Descartes — Laurus (invernadero)

Lo que se descartó y por qué. No se vuelve a proponer sin un dato nuevo. Fuente de las entradas X-001 a X-007: `memoria-inicial/` (registro del proyecto clásico, sep–oct 2026), pasadas acá el 9 dic 2026 sin cambios de fondo.

| ID | Fecha | Qué se descartó | Motivo | Reemplazo vigente | Fuente |
|---|---|---|---|---|---|
| X-001 | ≤ 1 oct 2026 | Nudos de acero 1010 | Registro erróneo: la estructura es toda de aluminio | Aluminio 6005-T5 (una pieza 6061-T6); solo bulones de acero | overview.md |
| X-002 | ≤ 6 sep 2026 | Portar el modelo MATLAB tal cual o usarlo como verdad | Errores estructurales conocidos y sin validar contra mediciones | Reescritura en Python desde primeros principios; MATLAB solo como contraste | principios-ingenieria.md, overview.md |
| X-003 | ≤ 6 sep 2026 | Aplicar políticas de control dentro del modelo de dimensionado | Censura la carga pico de diseño | Pass A (sin límite) y Pass B (capacidad fija) | principios-ingenieria.md |
| X-004 | ≤ 6 sep 2026 | Datos climáticos TMY3 | Calidad de datos | Data2018.txt (.clm, 8760 h) | principios-ingenieria.md |
| X-005 | sep 2026 | Stand-ins oficiales de válvulas de otras marcas | No representan la Hunter PGV-100G-B | Modelo por código desde el DXF oficial de Hunter | overview.md |
| X-006 | ≤ 2 oct 2026 | Pegar bloques de tablas de diseño desde el chat a Excel | El portapapeles HTML duplica el apóstrofe | .xlsx completo generado por Claude | fittings-termofusion.md |
| X-007 | sep 2026 | Alquilar servidor para CFD | Preferencia por equipo físico (por ahora) | Evaluar servidor Linux físico en Argentina | overview.md |
