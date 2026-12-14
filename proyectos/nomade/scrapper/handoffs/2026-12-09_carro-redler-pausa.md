# Handoff — Carro del redler (HILOS.md §5) — EN PAUSA

**Fecha:** 9 dic 2026 · **Rama:** `claude/project-thread-p3uxis` · **Estado:** en pausa por pedido de Fede (se trabaja una sola cosa a la vez; hoy, unión puente–cinta). No se hizo ningún cálculo.

## Arranque hecho
- Normas cargadas: NORMAS-ING-2.0-REPO y NORMAS-ING-0.3.2-HOOK.
- `ctx_doctor`: todo PASS; solo aviso de versión (context-mode 2.2.0, última 2.2.11).
- Registro leído: CLAUDE.md, ESTADO.md, DECISIONES.md, DESCARTES.md, supuestos.csv, INTERPRETACIONES-PENDIENTES.md, memorias/INDICE.md, datos-risa/V19/README.md, handoff 2026-12-08_recalculo-v19.md, HILOS.md §5.

## Hallazgos del arranque
- El carro está dentro del modelo integrado RISA V19 (secciones «2_Columna 80x80 Redler» y «2_Refuerzo 80x80 Redler» en 80X80X4.763; «2_Columna/Refuerzo 50x50 Redler» en 50X50X4.75; «2_Viga Ruedas Redler» en 120X120X6.35).
- El STEP del repo (10.03, 7 dic) no tiene el carro.
- En Drive hay «Redler - Conjunto completo con anclajes R01.STEP» (7 dic) y «Redler_V4.r3d» (24 nov); no se abrieron.

## Respuestas de Fede (9 dic, 18:58 UTC)
**Cambio de enfoque (vale para carro, testera del carro, contrapeso y antivuelco):** todo lo del carro está sin diseñar; lo único en producción es el puente. No sirven preguntas definitorias: hay que **proponer, calcular y visualizar en los artefactos**, y cerrar cuando las mejores opciones verifiquen. Fede hace el CAD cuando las definiciones estén cerradas.

1. Las memorias carro Rev. 4 y carro–redler Rev. 0 ya no existen (probablemente obsoletas). Se arranca de nuevo.
2. No hay STEP del carro: hay que diseñarlo.
3. Marcos del carro: a definir en el diseño (misma respuesta que 2).
4. **Redler: 4500 kg. Carro: entre 700 y 1000 kg.**
5. Corrida del modelo del carro solo: se hará cuando exista el diseño (Fede correrá el carro con el canasto y demás).
6. Sí (lo que convenga respecto del uso del integrado como control).
7. **Unión carro–redler: con la placa de 5/8″ que propuso el fabricante verificaba bien.**
8. Sí: rehacer las interpretaciones 12–14 con ISO 5049-1 rigiendo, CIRSOC 301 de control y **Shigley de comparación**.
9. Fatiga del carro (clase y qué es un ciclo): están por terminar de definirlo.
10. Alcance y entregables como se propusieron: estructura del carro (columnas, refuerzos, viga de ruedas, marcos), uniones J1/J2 y fatiga del carro; fuera la testera del carro, el canasto y la garra (otros hilos); memoria de la estructura y una por unión.

## Para retomar
1. Proponer la estructura del carro (2–3 alternativas simples) con esquemas 3D HOY/PROPUESTA en el artefacto «Carro del redler» y prediseño con 4500 kg de redler y 700–1000 kg de carro, marcado SUPUESTO donde corresponda.
2. Unión carro–redler: partir de la placa de 5/8″ del fabricante y verificarla (ISO 5049-1 rige; CIRSOC 301 control; Shigley comparación).
3. Pedir a Fede la corrida RISA del carro solo cuando haya diseño; hasta entonces no hay veredictos definitivos (D-46).
4. Fatiga: esperar la definición de Fede de clase y ciclos del carro.
