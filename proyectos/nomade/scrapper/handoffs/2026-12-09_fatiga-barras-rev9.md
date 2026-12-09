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

## Segunda parte (tarde del 9 dic)
- **Rueda móvil (D-44, antes D-38: renumerada para no chocar con el PR de Traslación):** `movil.py`. La rueda se corre solo hasta mitad de camino a la posición RISA vecina, así κ sale de estados reales. La primera versión mezclaba estados y daba κ ≈ 0 (1,93). Resultado: R-ALA 1,80 (K4, x = −8 513, tracción con inversión), topes 1,17 (K3), R-AL 0,63.
- **Validación contra RISA en los extremos R-ALA:** `movil_val_rala.py`, 3 960 comparaciones. La flexión local tiene un error ≤ 12 MPa. El pico está en tramos donde ninguna corrida pone rueda (por ejemplo, de −9 288 a −8 263); en los tramos con rueda de RISA, la rueda queda a 200 mm del extremo, no encima. Fede dudó del resultado ("todos los casos tienen una rueda entre montante y columna"): esta es la respuesta.
- **Alternativas** (artefacto "Riel HEB del carro: fatiga y propuesta", https://claude.ai/artifact/Muo24fbBMAZzDvsXUWP51L):

  | Variante | R-ALA | Topes |
  |---|---|---|
  | Topes W0 | 1,80 | 0,85 |
  | 20 montantes por riel | 1,46 | 0,97 |
  | R-ALA 341 | 1,03 | — |
  | Las tres | 0,89 | 0,68 |
  | 341 + topes W0 + 8 montantes por riel bajo las R-ALA (±1 600, ±3 650, ±5 700, ±8 775) | 0,97 | — |

  **D-45:** Fede eligió topes sin soldar + 341, sin montantes. Con eso las R-ALA quedan en 1,03, sin cerrar.
- **Apoyos fijos de la cinta en el centro** (M646/M648): `roz.py` pasa la X de RISA desde la punta al centro. Sin rozamiento da ≤ 0,35. El rozamiento es control: Fede eligió la cota de una mitad (H = 11,8 kN con ν, en el caso II), y el hilo cinta–puente pasará los valores finales. Además, M647, M649, M290 y M298 pasan a fijos pretensados (decisión de Fede en ese hilo): hay que actualizar `roz.py` cuando lleguen.
- **Resistencia Rev. 2** (`memorias/puente-iso5049/rev-2/`), con ν una sola vez:
  - Riel fuera del empalme: 0,88 (n = 1,71).
  - Resto de las barras: ≤ 0,57.
  - Empalme del riel: envolvente en `empalme_riel.json`, pasada al hilo de Nudos (U4). V = 136 kN con ν, con la rueda a 520 mm.
- **Segunda revisión independiente** (no se emite): B-1, la máscara de |x| > 300 deja sin verificar los tramos de 63 a 300; B-2, 163 kN contra 136 kN en el empalme; B-3, el empalme está modelado continuo (S-044); I-4, faltan las soldaduras de los montantes al ala inferior con la rueda móvil; I-6, el corte en los nudos de columna; I-9, la fatiga por corte del alma (tablas 22–24) no está verificada y puede gobernar; I-3, falta digitalizar W0; I-7, la geometría del chaflán del caso 341; M-1 a M-8, menores. Interpretaciones nuevas: 16, 17 y 18.

## Pendiente
1. Cerrar la R-ALA en 1,03 (8 montantes, un detalle K2 o perfil); Fede frenó las alternativas hasta convencerse del resultado.
2. Revisión independiente: B-1, B-2, B-3, I-4, I-6 e I-9.
3. Rozamiento final y fijos pretensados (hilo cinta–puente).
4. Clase C (I-1) y la causa de la Rev. 3 (0,89).
