# Handoff — fatiga de barras del puente, Rev. 9 (9 dic 2026)

Hilo: fatiga de barras (HILOS.md §1). Rama `claude/project-thread-vb6dtp`. Todo sigue A VERIFICAR (D-30).

## Qué se hizo
- Memoria `memorias/fatiga-barras/rev-9/` (PDF, .tex y scripts), sobre la Rev. 8. Orden de corrida: `V19_DIR=/tmp/v19 python3 prep_v19.py`, `fat9_datos.py`, `roz.py`, `calc.py`. Los .npy/.pkl no entran al repo.
- **Hallazgo principal:** RISA V19 reporta solo 5 estaciones por barra física. En 22 de las 28 barras del riel HEB hay nudos intermedios (rueda del carro, montantes) entre estaciones, y la Rev. 8 no veía el pico bajo la rueda. `recon.py` reconstruye los esfuerzos por equilibrio con las fuerzas de extremo de las barras que llegan a cada nudo (error ≤ 1,3 contra las estaciones).
- Resultados en clase C con K3 (sin rozamiento): riel HEB 0,989 en el extremo de la ranura R-ALA del L300 (caso 441, K4; M641, x = 50); 0,983 bajo la rueda (M431, x = 1600); 0,953 en la envolvente de los topes (344); salientes 0,85; cordón 0,83; montantes 0,70; Pratt 0,48.
- **Liberaciones de la cinta:** bien tratadas por RISA; los bits del README quedan confirmados por los resultados. Pero RISA no modela rozamiento. Con μ = 0,30 acumulado en el apoyo fijo (criterio de la unión cinta–puente Rev. 2), el poste fijo no verifica: U = 2,29 / 1,53 (M306 / M308).
- **Clase:** con ISO 5049-1 §7.2 leído, se recomienda C en todo. Los ciclos dan clase C para cualquier frente de pila menor que 22,4 m, así que el supuesto de 1 m no gobierna.
- **Fatiga Rev. 3 (0,89):** la causa de la diferencia no se pudo determinar: el archivo está en el proyecto clásico. Además, el `fat_datos.json` de la Rev. 8 en el repo está desactualizado (da 0,795); la Rev. 9 usa `rev8_reproducida.json` (0,934).
- STEP: topes laterales no modelados (S-034). El STEP queda 56 mm más afuera que RISA, así que se mide desde el nudo vecino.
- Registro: INDICE, ESTADO §2, INTERPRETACIONES (3, 10 y nueva 14), README V19 (bloques y barras físicas) y supuestos S-026, S-033, S-034 y S-035. Lectores `_cargas-v19/v19lib.py` y `memlib.py` ahora toman rutas de variables de entorno.

## Revisión independiente
Agente revisor-independiente, 9 dic: ver la sección «Revisión» del PR.

## Pendiente (decisiones de Fede)
1. Clase C en todo (recomendado), o barrida B / pila C.
2. ¿Entra el rozamiento de los deslizantes en la fatiga de barras? Si entra, hay que rediseñar el apoyo fijo.
3. Detalle 344 para los topes laterales y su posición real (no están en el STEP).
4. Subir la fatiga Rev. 3 para cerrar la causa de 0,89 contra 0,93.
