# Handoff — Traslación (22 dic 2026)

Rama `claude/project-thread-wpd2ku`, PR #34. Artefacto único: Traslación (`artefactos/traslacion/`).

## Qué quedó hecho
- Todas las memorias de traslación recalculadas con RISA V22 (D-TR61). Números vigentes: `ESTADO.md` §3, §7 y §8; lista: `memorias/INDICE.md`.
- Estudio del riel ASCE 50/55/60 con clip soldable en el carro (`riel-asce-carro/rev-0`, D-TR64), con las fichas de Gantrail, Gantrex, Atlantic Track y voestalpine.
- Artefacto al día: pestañas Sujeción, Garras, Tope de fin de vía, Vía y planos. `planos/recortar_fin.py` regenera las vistas de los dos topes.
- Dos revisiones independientes hechas y corregidas. Las últimas correcciones (vía, garra del carro, ASCE, fila que gobierna en la sujeción) no pasaron por otra revisión.

## Qué falta
1. Riel del carro: decidido, se mantiene la barra □2¼″ (D-TR64).
2. Rueda del puente: certificado de material (Rm > 600 MPa) por el desgaste 1,04.
3. Garra del puente: decidir si se elimina (sin tiro con V22).
4. Distancia entre ruedas de la testera: 2594 o 3000 mm.
5. Diseño del paragolpe del carro (S-057) y fijación de la garra del carro a la testera (S-042).
6. ASCE: flexión y torsión del alma del riel sin verificar (declarado en la memoria; solo importa si se retoma).

## Lecciones
- Las ediciones por script informan cuántas coincidencias tuvo cada reemplazo: un assert silencioso dejó una memoria sin corregir.
