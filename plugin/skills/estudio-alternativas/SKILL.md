---
name: estudio-alternativas
description: Comparar alternativas de diseño o de compra (make or buy, opciones de apoyo, uniones, materiales, proveedores) con criterio técnico y económico a la vez, y dejar una recomendación con su memo de decisión. Usar cuando hay que elegir entre opciones, descartar variantes o justificar una decisión ante la empresa.
---

# Estudio de alternativas

Fuente: `.claude/rules/normas-de-trabajo.md` §1.5, §4, §6 y §11.8 (make or buy, técnico y económico a la vez).

## 1. Fijar el marco con el responsable (skill `inicio-tarea`)
- Qué se decide y qué queda fijo (decisiones vigentes D-NNN que no se tocan).
- Criterio de aceptación técnico (p. ej. todo aprovechamiento ≤ 70 %) y restricciones duras del proyecto (espacio, taller, no excavar, sin ensayos).
- Qué costos entran (p. ej. solo materiales) y con qué fecha y moneda.

## 2. Listar opciones
Todas las razonables, cada una con un ID corto (D1, C1…). Las que violan una restricción dura se descartan de entrada, con el motivo, en un anexo de descartes.

## 3. Verificar cada opción
Primero lo técnico, por norma y con cálculo por código (skill `memoria-calculo` si se emite). Una opción que no verifica no pasa a la comparación económica. Barrer el parámetro incierto (p. ej. 0,5k–2k) en lugar de elegir un valor.

## 4. Costos
- Precios con fuente y fecha (cotización, web, dato del responsable). Los estimados son SUPUESTOS con rango bajo/alto.
- Rango total: todos los supuestos en su valor bajo y alto a la vez.
- Calcular cuánto tendría que cambiar un precio para que gane otra opción (empate).

## 5. Comparar y recomendar
- Tabla técnica: aprovechamientos, holguras y estado (verifica / no).
- Tabla constructiva: montaje, fabricación en el taller, abastecimiento, mantenimiento, riesgo.
- Tabla de costos con rango.
- **Una sola recomendación**, con la alternativa de respaldo y la condición que la cambiaría. Las demás opciones van aparte.
- Esquemas "HOY / PROPUESTA" si cambia geometría.

## 6. Registrar
Recomendación aprobada: decisión nueva en `DECISIONES.md` (DECIDIDO); sin aprobar: PROPUESTO. Supuestos en `supuestos.csv`. Cierre con la skill `handoff`.
