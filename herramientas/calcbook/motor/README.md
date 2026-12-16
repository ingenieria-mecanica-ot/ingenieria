# Motor de verificaciones de nudos

`aisc.py`: una función por modo de falla (AISC 360-22, Manual AISC 15.ª partes 9 y 13, DG 29). Devuelve los valores intermedios que la memoria muestra paso a paso. La capa de dibujo y redacción LaTeX sigue en `../metodologia/ejemplo-nudo1/memoria.py` (formato C, D-89), que ya calcula con este motor.

Pruebas: `python3 test_aisc.py`. Reproducen la memoria formato C de G8 y el UFM del reporte CalcBook CB-01 (caso donde CalcBook es correcto).

Pendiente: muros del cordón y de la columna bajo la cartela (capítulo K, sin leer), esquema de factores ISO 5049-1 → AISC, y pasar los pictogramas a funciones por modo.
