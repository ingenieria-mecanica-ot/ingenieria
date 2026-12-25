# Handoff — Carro del redler: revisión de los STEP y detalle de las dos opciones (19–20 dic 2026)

## Hecho
- Revisión de `10.04 - Carro Redler - Tensores.STEP`, `- Pistones.STEP` y `10.03 - Scrapper 3.STEP` con la RISA V12 (artefacto «Carro del redler», secciones rev19, det20, mec3d).
- Planos D-74: `nudo_pivote`, `esquina_contrapeso`, `regulacion_opciones` (artefactos/carro-redler/planos/). Fuentes: carro/planos_nudos.py, carro/detalle_regulacion.py, datos-cad19/contornos_nudo.json (cad_scripts/contornos_nudo.py sobre la malla del STEP).
- Visor del mecanismo: botón «Nudos del pórtico» HOY/PROPUESTA.
- Puente: resultados V20 (resultados_v12_v20/RESUMEN.md); V21 con el carro V12 armados en Drive (v21_desde_v19.py), sin correr.

## Pendiente
1. Fede: elegir Tensores o Pistones (tarjeta; recomendado Tensores 1″×12″).
2. Fede: correr V21 (primero RUEDA IZQ - CENTRO DERECHO - V21 Tensores; guardar el .r3d si cambia algo).
3. Demag: espesor admitido de la chapa de la unión K (define si el ala superior de la testera baja a ¼″).
4. Moro 70008: presión nominal (catálogo no legible). Solo si se elige Pistones; además falta la traba mecánica.
5. Verificación completa de uniones (fichas) y de barras/fatiga: hilo de verificación (Fede).
6. Rueda N74 despega 3,8 kN en VU-III5a: garra o más contrapeso (decide Fede).
