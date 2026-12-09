# Handoff · 9 dic 2026 · Unión cinta–puente (memoria Rev. 3, borrador)

Hilo: "Unión puente–cinta" (HILOS.md §7). Rama `claude/project-thread-hl8v0i`. Responsable: Federico Allegri.

## Qué quedó hecho
- Memoria Rev. 3 en `memorias/union-cinta-puente/rev-3/` (16 páginas, plantilla y marca Laurus). **No se emite**: el rozamiento del apoyo fijo queda pendiente (D-61).
- Cargas: RISA V19, 14 corridas, sin rozamiento. Poste, filetes poste–TS y asiento–poste, cubrejuntas, torsión y pared del TS con los **esfuerzos de barra de cada poste tal como los reporta RISA** (bloque 8, `postes_fuerzas.py` → `postes_fuerzas.json.gz`; bloque 12, `postes_risa.py`; bloque 9, `ts_global.py`). Sin brazos propios (normas §6.8, D-46). Las fuerzas por apoyo (`_cargas-v19/cargas_apoyos.json`) quedan solo para las piezas locales que RISA no modela (chapa vertical, asiento, bulones, alma de la UPN).
- Clase C (D-60): t.21 (tracción y compresión) y t.24 (corte). Pared del TS por CIRSOC 302-2005 cap. 8 (D-63).
- Resultados: estática máxima 0,88 (S10, filete asiento–poste del fijo: RISA da M_z = 2,72 kN·m ×ν en el poste fijo, que no tiene liberaciones); fatiga máxima 0,69 (F12, filete asiento–poste del fijo (K4, SUPUESTO S-U01). Chapa vertical ½″ del fijo 0,40 con el rango real de RISA (`iface_fijo.py`, κ ≈ 0,77). La cubrejunta actual 50×120 alcanza (F1 0,23): la 50×150 de la Rev. 1 pasa a descartes.
- Chapa vertical ½″ en los 22, como en producción (D-62, Fede 9 dic). La 5/8″ preliminar salía de κ = 0 y pasó a descartes.
- Datos para planos: `planos-notas.md` (piezas, tabla de soldaduras W1–W8, notas). Fede dibuja en hojas Laurus (D-64).
- Artefacto https://claude.ai/artifact/VYvm9CEEt2EKNXKhw4MJRD actualizado (versión 1796845176-9954); fuente en `artefactos/cinta-puente/index.html`.
- Primera revisión independiente hecha (13 observaciones); corregidas salvo las pendientes de abajo.

## Pendiente (en orden)
1. Rozamiento cinta–puente en el apoyo fijo: definir cómo se cierra con Fede (sin modelo propio). Sin esto no se emite.
2. Releer ISO 5049-1 t.18: casos 342, 345, 331, 452, el del filete asiento–poste (hoy K4, S-U01) y el criterio W12 del bulón deslizante (levantamiento 5,90 kN ×ν).
3. Tamaño mínimo de filete de CIRSOC 304 para W8 (filete 4 sobre asiento ½″); si pide 5, va 5.
4. Shigley como comparación final de los chequeos que gobiernan (regla de Fede, D-63).
5. Modelo de IDEA del apoyo fijo por la API cuando IDEA esté instalado en la PC de Fede (al 9 dic no lo estaba; venv `%LOCALAPPDATA%\laurus-idea\venv`).
6. Segunda revisión independiente antes de emitir.
7. Confirmar el mínimo del ciclo de F_t en el fijo si la cinta opera vacía (S-U07).

## Para regenerar
`V19_TXT=<carpeta con los .txt de datos-risa/V19 descomprimidos>`: `python3 ts_global.py`, `python3 postes_risa.py`, `python3 postes_fuerzas.py`; después `python3 build.py` (corre `calc.py` y `build_old.py`).

## Numeración
D-60 a D-64 y S-U01 a S-U07 se tomaron altos para no chocar con la rama de fatiga de barras (D-51 a D-54, S-034 a S-039). D-63 es la misma regla que D-51: unificar al mergear.
