# Handoff — Traslación (22 dic 2026)

Rama `claude/project-thread-wpd2ku`, PR #34. Artefacto único: Traslación (`artefactos/traslacion/`).

## Qué quedó hecho
- Todas las memorias de traslación recalculadas con RISA V22 (D-TR61). Números vigentes: `ESTADO.md` §3, §7 y §8; lista: `memorias/INDICE.md`.
- Estudio del riel ASCE 50/55/60 con clip soldable en el carro (`riel-asce-carro/rev-0`, D-TR64), con las fichas de Gantrail, Gantrex, Atlantic Track y voestalpine.
- Artefacto al día: pestañas Sujeción, Garras, Tope de fin de vía, Vía y planos. `planos/recortar_fin.py` regenera las vistas de los dos topes.
- Dos revisiones independientes hechas y corregidas. Las últimas correcciones (vía, garra del carro, ASCE, fila que gobierna en la sujeción) no pasaron por otra revisión.

## Qué falta
1. Riel del carro: decidido, se mantiene la barra □2¼″ (D-TR64).
2. Rueda del puente: cerrado, se acepta el desgaste 1,04 con reposición de la rueda (D-TR65).
3. Garra del puente: decidir si se elimina (sin tiro con V22).
4. Distancia entre ruedas de la testera: 2594 o 3000 mm.
5. Paragolpe del carro (S-057): candidato de poliuretano celular Ø95 × 100 (nominal 100). Karl Georg lo lista para sus bloques de rueda RB 200: 2,6 kJ, 70 mm y 27 kN, a velocidades de grúa de 120–240 m/min (karl-georg.de, cellular plastic buffer). A la velocidad del carro absorbe menos: KORO (KPZ 100) da la curva solo en gráfico, con el eje de energía hasta 1,0 kJ, sin leer. Falta esa curva; el Ø95 no entra en la chapa de 120 y obliga a recalcular el tope. El tamaño 70 queda descartado: su gráfico llega a 0,5 kJ, menos que los 722 J y fijación de la garra del carro a la testera (S-042).
6. ASCE: flexión y torsión del alma del riel sin verificar (declarado en la memoria; solo importa si se retoma).
7. Horas de servicio corregidas en el PR 48 (aviso del hilo que lo abrió, sin mergear al 22 dic): carro 2 856 h (T4) en lugar de 7 207 h (T6); puente 10 429 h (T6) en lugar de 10 035 h. De las memorias de este hilo solo las usan las de rueda–riel y el ASCE. Carro: queda del lado seguro (0,77 a desgaste). Puente: misma clase, el 1,04 no cambia; las 6 300 h pasan de 3,1 a 3,0 años. Actualizar los números en la próxima emisión, con el PR 48 ya en main.

## Lecciones
- Las ediciones por script informan cuántas coincidencias tuvo cada reemplazo: un assert silencioso dejó una memoria sin corregir.
