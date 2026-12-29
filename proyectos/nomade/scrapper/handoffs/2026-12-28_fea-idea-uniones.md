# Handoff 28 dic 2026: FEA e IDEA StatiCa de las uniones

Hilo «Modelar el proyecto en IDEA y Code_Aster». Rama `claude/project-thread-6nw1l4`, PR 58.

**Hecho**
- Método cerrado con el responsable: plugins `fea-uniones` e `idea-statica-uniones` (D-145 a D-149). Sus reglas se editan en `herramientas/definicion-fea-idea/*/reglas.json`.
- Pared de tubo con fuerza y momento, Manual AISC 15.ª, ec. 9-32 (D-153).
- FEA de NS-2 y NS-10 superior con tres mallas y revisión independiente: verifican a resistencia. RISA V26 (D-154).
- IDEA StatiCa: puente V24 y carro V15 rehechos con los cordones bien cargados. Con V26 van la unión central superior, el apoyo fijo de la cinta, NS-1 y NS-2: verifican.

**En curso, en LaurusFede (`C:\\Users\\fedea\\build-ideacon`)**
- `v26_todo.py`: los otros 11 modelos del puente en IDEA con V26 (`cola26b.log`, modelos en `V26n`, resultados en `R26`).

**Falta**
- Pasar a V26 las tablas de `idea/RESULTADOS-modelos.md` y entregar los modelos en OneDrive, «IDEA Statica».
- Carro en IDEA con RISA V16.
- Caso de control de un bulón con contacto y pretensado, antes del FEA de la unión central.
- Fatiga abierta: ver § 6 de los dos `RESULTADOS.md`.
- Al entrar el PR 61: cambiar `verificacion-uniones` por `verificacion-analitica` en las skills de los dos plugins.

**Trampas**
- IDEA guarda la garganta, no el cateto.
- La malla fina y el cálculo de IDEA no entran juntos en la memoria de la PC.
- Las figuras de NS-2 son con V24.
