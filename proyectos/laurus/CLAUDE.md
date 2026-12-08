# PROYECTO LAURUS — INVERNADERO

## Objeto
Invernadero vertical hidropónico de lechuga en Hilo, Hawaiʻi (Invernadero Laurus / GrowthStructure). Tiene 81 torres de 90 plantas bajo una cubierta de doble film TPU, sobre una estructura de 16 × 8 × 3 m. Laurus es un producto para vender: debe cumplir las normas pertinentes de EE. UU., Europa y el resto del mundo.

## Frentes de trabajo
1. Estructura de aluminio 6005-T5 (una pieza en 6061-T6; solo los bulones son de acero). Incluye los nudos en L y horquillas, las uniones abulonadas y soldadas por láser, la verificación con ADM 2020 (programa MATLAB sobre STEP + RISA-3D) y la producción (SAT para corte láser, BOM, pallets).
2. Simulación climática: cargas de frío, deshumidificación y calefacción como salidas termodinámicas puras, sin elegir máquinas antes de tiempo. El modelo MATLAB se migra a Python desde primeros principios, con dos pasadas: Pass A sin límite de capacidad y Pass B con capacidad fija y economía. Más adelante, CFD en OpenFOAM.
3. Equipos: selección del chiller (Alfaliq HTI-7.5A / HTI-10AD) y Pump Box (bomba Elektrim LE 200, válvulas Hunter PGV-100G-B, cañería PPR por termofusión con librería de tablas de diseño).

## Normas y referencias propias (además de las normas comunes)
- Aluminio: ADM 2020 (Aluminum Design Manual).
- Estructura y uniones: EN 1993-1-8, guías CIDECT, DIN 6885-1, DIN 6892 Método B.
- Galvanizado (piezas de acero, si las hay): ISO 1461.
- Equipos de clima: ANSI/AHRI 550/590, AHRI 210/240, EN 14511/14825, AHAM DH-1-2022, ASHRAE 90.1.
- Literatura de cultivo y clima: van Henten (1994), Stanghellini, Bakker et al. (1995), Zhou et al. (2020), Zolnier et al. (2004), López Mora et al. (2024), Kreith & Bohn. Clima: archivo .clm (Data2018.txt, 8760 h).
- Las ediciones se fijan en la tabla de normas de cada memoria, leyendo el documento en el repo.

## Reglas propias
- Cada parámetro lleva cita rastreable: DOI, ubicación exacta y cita textual. Las extrapolaciones se declaran. "No encontrado" es un veredicto válido.
- El modelo MATLAB es un contraste de diagnóstico, no la verdad: no se porta tal cual.
- La humedad es la restricción que gobierna, no el CO₂.
- Galvanizado: toda soldadura y plegado antes del baño, secciones abiertas y proyecciones limpias.

## Registro del proyecto
- Estado: `ESTADO.md`. Decisiones: `DECISIONES.md`. Supuestos: `supuestos.csv`. Cierres de sesión: `handoffs/`.
- Memoria heredada del proyecto clásico (copia fiel, 7 dic 2026): `memoria-inicial/`. Pasar sus registros a `DECISIONES.md` con fecha cuando se usen.
- Los archivos CAD viven en la unidad compartida de Google Drive, con estructura numerada por módulos y marcos.

## Artefactos
Carpeta "Laurus (invernadero)" en la página Artifacts de claude.ai; hoy no tiene artefactos publicados. Los artefactos viejos de Laurus que estén dentro de chats del proyecto clásico viajan con esos chats al moverlos.
