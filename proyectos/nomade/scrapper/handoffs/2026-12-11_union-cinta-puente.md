# Handoff — Unión cinta–puente (11 dic 2026)

Rama `claude/project-thread-hl8v0i`, PR #28. Artefacto: https://claude.ai/artifact/VYvm9CEEt2EKNXKhw4MJRD (fuente `artefactos/cinta-puente/`).

## Hecho
- Opción B adoptada (D-87): grapa ½″ soldada al suplemento ¾″, 1 M20 10.9 pretensado; A pasa a DESCARTES.
- Bordes a 1,5·d = 30 en todo (Shigley §8-12): deslizante con canto exterior a 98 (asiento 148, suplemento 60,5×80, grapa 78×64).
- Largos de bulón por Shigley t.8-7 y §8-3: deslizante M20×75 (sobresale 4,55), fijo M20×50 (sobresale 4,3).
- Método permanente: rige ISO 5049-1; si no aclara, CIRSOC; siempre Shigley como control.
- S-U24, S-U26, S-U27, S-U28 cerrados (pintura del alma retirada en los 2 fijos, ISO §6.3.1).
- Doc "cómo se verificó y dónde buscar errores" borrado: era de la opción A y su contenido está en las secciones de método del artefacto.
- Sesión de la PC (rama faq8ap) cerrada: este hilo es el único editor.

## Abierto (no se cierra, criterio D-81)
1. Orden de módulos de la cinta (real: 1×6 + 2×3 + 4×2 m). Recomendado desde z −9086: 2-2-6 (girado 180°)-2-2-3-3, empalmes con 80 libres a la chapa vertical. Falta el STEP de los módulos reales (Fede lo sube) para revisar diagonales sobre los apoyos +6269, +8319 y los fijos.
2. Dos choques con la cinta (retorno z +2169, diagonal z −6269).
3. S-U21 (criterio N/Ft de servicio), límite de flecha, IDEA StatiCa del fijo.
4. CAD de Fede: canto a 98 en los deslizantes y M20×50 en los fijos.
5. Memoria Rev. 6 de B, revisión independiente y revisión de Fede.

## Retomar
Con el STEP de módulos: correr el análisis de `stepchk/diag.py` (scratchpad, recrear desde el STEP) para empalmes y diagonales contra la línea de bulones x ±462.

## 14 dic
- Orden de módulos con los STEP reales de Fede (M2m, M3m, M6m de 6000; armado «CT MOVIL – REAL»): del tensor 2-2-6 girado-2-3-2-3, coincide con rev-5/modulos y rev-6/modulos. Los bulones de la unión no se mueven. Hay que correr 3 soportes de retorno (−4219: 21; +6269: 145; +8319: 129).
- Memoria Rev. 6 (rev-6/build.py, formato C de D-89, normas de D-87 mientras Fede no elija en la tarjeta): resumen DCR, una banda por chequeo, sección de orden de módulos. La revisión independiente marcó 5 bloqueantes; se corrigieron los restos de A, la geometría, la portada y los supuestos. Quedan abiertos los modos del bulón B (barrido de rosca, apriete, respaldo, punzonado) y el metal base de W10.
- G3 ahora usa la F_x de RISA en la misma combinación: 0,54 (antes 0,40, con el roce estimado). Las interpretaciones I-R6a (toda la F_x a la grapa, en la nariz) e I-R6b (interacción lineal con r_m) son para Fede.
- Para retomar: leer ISO 898-2 o Shigley cap. 8 y hacer el barrido de rosca; método de apriete; respaldo; W10.
