# Handoff · Fatiga de barras del puente Rev. 9 · 9 dic 2026 (EN PAUSA)

Hilo "Fatiga de barras del puente" (HILOS.md §1), rama `claude/project-thread-rblnmh`. Pausado por Fede el 9 dic: se trabaja una cosa a la vez; hoy el foco es la unión puente–cinta. Retomar solo cuando lo pida.

## Hecho
- Ciclos y clase desde cero (D-52): 210 eventos/locación del HTML de secuencias (leído de primera mano, Drive `10-Frac-sand Silo/Otros/Simulaciones/Simulaciones HTML/HTML Simulations/Simulaciones/`), 13,05 t por barrida, 3 734 barridas por locación, 65 locaciones → 2,43e5 barridas + 4,85e5 movimientos del puente = 7,28e5 → clase C.
- Curvas de las tablas 20 y 21 releídas (`curvas.py`), K3 y K4; coinciden con la Rev. 8 en ~2 MPa.
- Piezas soldadas sobre el HEB desde el STEP (`step_heb.py`): R-ALA 6×94 (100/300/500 mm), R-AL, cartelas G8/G9 bajo el ala inferior, tubos. Corrimiento STEP–RISA 56 mm (S-037).
- `calc.py`: 9 472 puntos. K3 verifica todo (riel HEB 0,93). Extremos a escuadra (442, K4, D-53): 13 barras > 1, máx. 1,48.
- Arreglo propuesto (regla D-51): cartela con esquina R 60, R-ALA doble arco R 100 (punta ojival), cordones amolados → caso 342 K3: 0,93; CIRSOC 7.2 categoría D: 0,80. Chaflán recto a 60°: CIRSOC 1,01 (descartado).
- Memoria `memoria-fatiga-barras-rev9.tex/.pdf` (10 págs., plantilla Laurus) generada por `memoria.py`.
- Artefacto 3D HOY / PROPUESTA: https://claude.ai/artifact/5xEiaAGdZ4BJjyZKQVpJbm (fuente `artefactos/fatiga-extremos-heb/index.html`, carpeta "Nómade (arena)").
- Desglose de ciclos enviado al hilo de nudos (commit d4fad4e).

## Pendiente al retomar
1. Revisión independiente (se lanzó y se cortó por la pausa; no dejó hallazgos).
2. Corregir en la memoria: la R-ALA, soldada en las puntas de las alas, es más precisamente el caso 441 (K4, "at the edges"); la cartela queda 442. Mismo K4, mismo resultado.
3. Aprobación de Fede del arreglo y de la clasificación 342 (interpretación) y de la analogía CIRSOC 7.1 (S-039).
4. Topes laterales (S-038): si se sueldan a escuadra sobre el HEB son K4.
5. Agregar el artefacto nuevo a la tabla de `CLAUDE.md` del subproyecto. PR de la rama.
