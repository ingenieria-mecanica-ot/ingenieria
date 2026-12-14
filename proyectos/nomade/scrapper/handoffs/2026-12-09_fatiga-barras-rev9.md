# Handoff — fatiga de barras del puente, Rev. 9 (9 dic 2026)

Hilo: fatiga de barras (HILOS.md §1). Rama `claude/project-thread-vb6dtp`. Todo sigue A VERIFICAR (D-30).

## Qué se hizo
- Memoria `memorias/fatiga-barras/rev-9/` (PDF, .tex y scripts), sobre la Rev. 8. Orden de corrida: `V19_DIR=/tmp/v19 python3 prep_v19.py`, `fat9_datos.py`, `roz.py`, `calc.py`. Los .npy/.pkl no entran al repo.
- **Hallazgo principal:** RISA V19 reporta solo 5 estaciones por barra física. En 22 de las 28 barras del riel HEB hay nudos intermedios (rueda del carro, montantes) entre estaciones, y la Rev. 8 no veía el pico bajo la rueda. `recon.py` reconstruye los esfuerzos por equilibrio con las fuerzas de extremo de las barras que llegan a cada nudo (error ≤ 1,3 contra las estaciones).
- Resultados en clase C con K3 (sin rozamiento): riel HEB 0,989 en el extremo de la ranura R-ALA del L300 (caso 441, K4; M641, x = 50); 0,983 bajo la rueda (M431, x = 1600); 0,953 en la envolvente de los topes (344); salientes 0,85; cordón 0,83; montantes 0,70; Pratt 0,48.
- **Liberaciones de la cinta:** bien tratadas por RISA; los bits del README quedan confirmados por los resultados. Pero RISA no modela rozamiento. Con μ = 0,30 acumulado en el apoyo fijo (criterio de la unión cinta–puente Rev. 2), el poste fijo no verifica: U = 2,31 en la base de M306 y 1,54 en M610 (control sin cubrejunta). Por acuerdo con el hilo de la unión cinta–puente, esos puntos se verifican en su memoria (cubrejunta de 90 mm, detalle 345).
- **Clase:** con ISO 5049-1 §7.2 leído, se recomienda C en todo. Los ciclos dan clase C para cualquier frente de pila menor que 22,4 m, así que el supuesto de 1 m no gobierna.
- **Fatiga Rev. 3 (0,89):** la causa de la diferencia no se pudo determinar: el archivo está en el proyecto clásico. Además, el `fat_datos.json` de la Rev. 8 en el repo está desactualizado (da 0,795); la Rev. 9 usa `rev8_reproducida.json` (0,934).
- STEP: topes laterales no modelados (S-034). El STEP queda 56 mm más afuera que RISA, así que se mide desde el nudo vecino.
- Registro: INDICE, ESTADO §2, INTERPRETACIONES (3, 10 y nuevas 15 y 16), README V19 (bloques y barras físicas) y supuestos S-026, S-033, S-034 y S-035. Lectores `_cargas-v19/v19lib.py` y `memlib.py` ahora toman rutas de variables de entorno.

## Revisión independiente
Agente revisor-independiente, 9 dic. Veredicto: **no se puede emitir.**
- **H-01 (bloquea):** la rueda del carro es una carga móvil y solo se evaluó en las 7 posiciones de RISA. Con la rueda sobre un extremo de R-ALA (K4) la estimación da U = 1,2–1,4. La envolvente pide superponer el efecto local de la rueda, y D-32 no lo permite: queda como interpretación 16 para Fede.
- Corregido: elección del lado por componente en `recon.py` (error 1,27 → 0,52; tensión HEB 3,1 MPa, Pratt 3,9 MPa, declarados); J de Bredt en `roz.py` (2,29 → 2,31); "%" de más en la tabla del rozamiento; puntos distintos (2 519); §7.3; S-026 en la memoria; D-23 citado; curvas (difieren hasta 7 MPa en tracción K3 con κ 0,6–0,75, no gobierna); bloque de máximos de RISA (U bajo la rueda 0,995); límites del pórtico del apoyo fijo; empalme de la unión central sobre el extremo de R-ALA L300 y largo de la punta (pendientes).

## Corrección de rumbo (17:15, D-46, D-47, D-48)
- La rueda móvil propia (movil.py, ex D-44), la reconstrucción entre estaciones (recon.py), el rozamiento a mano (roz.py) y el empalme del riel (empalme_riel.py) salen de la rama: normas §6.8. La propuesta de topes sin soldar + R-ALA 341 (ex D-45) queda en DESCARTES.md. El artefacto "Riel HEB del carro: fatiga y propuesta" queda obsoleto (fuente retirada del repo).
- Fatiga Rev. 9 rehecha solo con las estaciones de RISA: todo verifica; riel HEB 0,93 (344, K3), igual que la Rev. 8.
- Resistencia Rev. 2 rehecha igual: máximo 0,69 en el riel HEB (Shigley n = 2,18), igual que la Rev. 1.
- D-48 cierra H-01: no se piden posiciones nuevas del carro.
- Context Mode: ctx_doctor FAIL (Node 22; pide ≥ 24.15.0). No se pudo instalar desde el hilo.

## Pendiente
1. Cerrar la R-ALA en 1,03 (8 montantes, un detalle K2 o perfil); Fede frenó las alternativas hasta convencerse del resultado.
2. Revisión independiente: B-1, B-2, B-3, I-4, I-6 e I-9.
3. Rozamiento final y fijos pretensados (hilo cinta–puente).
4. Clase C (I-1) y la causa de la Rev. 3 (0,89).
