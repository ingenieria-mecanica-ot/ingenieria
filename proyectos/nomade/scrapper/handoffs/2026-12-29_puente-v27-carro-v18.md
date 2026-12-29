# Handoff 29 dic 2026: puente V27 y carro V18

## Hecho
- Carro cerrado en RISA con la V18 Articulada, y puente corrido entero otra vez: V27, 14 modelos (D-156). Resultados y controles: `memorias/_cargas-v27/RESULTADOS.md`.
- Drive ordenado: V27 y V18 en `V_Actual`; V26 y V16 de pistones en `_Archivo`. El carro de tensores conserva su corrida propia V16.
- Uniones de las diagonales del carro con sus momentos: 54 cartelas y 78 uniones de tubo contra tubo, dos revisiones independientes (`memorias/carro/DIAGONALES-CON-MOMENTO.md`). Verifican si M14 y M16 llevan tapa en la punta delantera y la G6 es de 9.53 mm.

## Abierto
1. Memorias del carro: siguen con V15, 50×50 de 3.2 mm y coma decimal. Se reemiten una sola vez (D-151), cuando estén el cilindro, la testera propia y el PR 72 en `main`.
2. Memorias del puente: siguen con V23. Se reemiten una sola vez con V27.
3. Largueros del carro (M490): 0.85 con pistones y 0.92 con tensores; pasan el 0.80 de diseño nuevo (D-152).
4. Carro de tensores: sus uniones no están calculadas; la V27 le supone el mismo travesaño y los mismos 50×50 que al de pistones.
5. NS-10 del puente: definir el ancho de la chapa cruzada (55 o 82 mm).
6. UA-5 del puente: recalcular cuando estén los nervios finales en el CAD.

## Herramientas
Skills: `verificacion-analitica`, `lectura-normas`, `computer-use`, `handoff`. RISA-3D 23 en la PC. Revisor independiente en las uniones del carro; la comparación V26 contra V27 se controló por script, sin revisor.
