# Handoff 25 dic 2026: IDEA StatiCa y Code_Aster

Hilo «Modelar el proyecto en IDEA y Code_Aster». Rama `claude/project-thread-6nw1l4`.

**Hecho**
- 15 modelos del puente (RISA V23) y 22 del carro (RISA V15, pistones), armados y calculados. Resultados y límites: `idea/RESULTADOS-modelos.md`.
- FEA de la chapa G1 (NS-10 superior): 0,41 con la cruz del CAD; 1,10 con la de RISA, no verifica (corregido el 25 dic; antes figuraba 0,90 por un signo invertido en `marco.py`). `simulacion/g1-cruz-vertical/CASO.md`.
- FEA del nudo NS-10 superior completo, con las siete barras de RISA (pedido de Fede, 25 dic): `simulacion/ns10-superior/CASO.md`. G1 da 0,40 a fatiga con la cruz 50×50.
- Regla para los próximos FEA (Fede, 25 dic): cada nudo lleva todas las barras que RISA junta en él.
- STEP de nudos contra RISA: completos NS-1, NS-2, NS-7a, NS-7b, NS-9 y NS-10. NS-8 trae tres de las seis barras del puente; la columna, la cruz vertical y el saliente están en los STEP UA-5 y UA-6.
- Revisión independiente, con sus correcciones aplicadas: cargas de NC-05 en ejes globales, momento del apoyo de la cinta (UCP-F), tabla de comparación, vínculo del FEA.

**Cómo se rehace:** `spec_*.py` escribe geometría y cargas; `armar.py` (puente) y `armar_carro.py` (carro) arman; `calcular_todo.py` calcula; `auditar.py` controla cordones. Trabajo en LaurusFede, `C:\Users\fedea\build-ideacon`. No se tocaron los modelos de `RISA\IDEAStatica`.

**Abierto**
- Cruz vertical del pórtico central: 50×50 en el CAD y 80×80 en RISA (I-J1, S-ID2).
- 20 apoyos deslizantes de la cinta: esperan el clip (D-UC2). Carro con tensores.
- Pivote del redler (NC-14): no verifica en IDEA ni en la memoria; propuesta D-CR19.
- Nervios BLT-G3 (D-136): en el modelo, no en el STEP del 24 dic.
- Agregar el FEA como anexo de la memoria de uniones: falta la memoria de IDEA en formato C.

**Skills usadas:** inicio-tarea, verificacion-uniones, connection-api. Context Mode, activo.
