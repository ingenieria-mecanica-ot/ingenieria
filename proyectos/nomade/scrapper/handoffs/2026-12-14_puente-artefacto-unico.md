# Handoff · 14 dic 2026 · Artefacto único del Puente y D-101

Hilo: Unión cinta–puente (rama `claude/project-thread-hl8v0i`).

## Hecho
- **D-101** (Fede, tarjeta): fatiga sobre tubos grado I (Fy 205) con las curvas de ISO 5049-1 t.21 tal cual y techo 205/1,5 = 136,7 MPa (§5.3). Aplicado en F1/F2, F11, F12/F12L de `memorias/union-cinta-puente/rev-6/calc.py`; memoria recompilada. Máx. fatiga 0,66 (F12).
- **Artefacto único del Puente** «Puente recuperador» (https://claude.ai/artifact/VYvm9CEEt2EKNXKhw4MJRD, versión 1797282912-659a), armado con `artefactos/puente/construir.py`:
  - Pestañas: Resumen, Unión cinta–puente, Unión central, Bridas a la testera, Método: caminos de carga.
  - Solo lo vigente: sin historial de revisiones, sin opción A, sin el cálculo y los planos de detalle del 11/12; planos de pieza de los deslizantes regenerados de `rev-6/grapa-piezas.pdf` (D-99); recuadros con D-99/D-100/D-101 y los pendientes de la Rev. 6.
  - Control: Chromium por file://, 5 pestañas con barra, sin errores de script salvo la CDN de three.js (bloqueada en el sandbox).
- Borrados (absorbidos, con confirmación de Fede): cuaderno de diseño, Unión central del puente, Brida lateral BLT, Caminos de carga, Uniones abulonadas antiaflojamiento. Fuentes en el repo.
- **No borrados** (pedido del coordinador): «Riel HEB 120 · extremos R-ALA y cartelas» y «Riel HEB del carro»: Fede tiene que confirmar qué se definió (D-53 y S-047 a S-050 siguen abiertos en el repo).

## Inconsistencias del registro (las ordena el hilo de repo)
1. `ESTADO.md` línea 11 todavía dice «14 corridas V19 27,5/40 kN»; rigen las V19_V2 de 35 kN (D-67).
2. `ESTADO.md` §2 tiene dos entradas «Rev. 9».
3. D-55 y D-63 no están marcadas como reemplazadas por D-97/D-98.
4. `INDICE.md` del proyecto lista antiaflojamiento y antivuelco sin carpeta.
5. `memorias/INDICE.md`: la fila de cinta–puente sigue en rev-3; la vigente es rev-6.

## Abierto en la memoria Rev. 6
Barrido de rosca y apriete RCSC (faltan ISO 898-2 / 4775), torsión H3.2 (reporte M42), bloque de corte del ala de la UPN (CAD), filete 5 en bordes de 6,35 (J2.2b), AISC cap. K, presión de arandela sobre el asiento ¼″ y luz de llave, soportes de retorno en el CAD, IDEA del fijo, supuestos S-U07 y S-033.

## Corrección (14 dic 18:21 ART)
Fede: las pestañas Unión central, Bridas y Método habían perdido casi todo al recortarlas, porque el filtro automático sacaba los párrafos con cifras. Se retiraron y el artefacto quedó solo con la unión cinta–puente (versión 1797283316-58d4). Lo nuevo se agrega ahí. Al cerrar lo que falta, se arma el artefacto completo desde las páginas enteras del repo, actualizadas con planos, esquemas y simulaciones.
Lección: no recortar páginas con filtros automáticos. Se migra el contenido completo y se revisa a mano qué está superado.
