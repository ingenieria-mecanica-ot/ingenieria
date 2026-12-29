# Corridas RISA V27 (puente) y V18 (carro), 29 dic 2026

V27 = V26 con el carro igual al de la V18 Articulada. Tres cambios, solo en el carro: tubos 50×50 de 4.75 mm (D-CR33), travesaño TP1 con juego lateral en un pivote del redler (D-CR31) y cartelas G5 y G6 articuladas de costado (S-CR43). D-CR31 y D-CR33 están registradas en la rama del hilo del carro (PR 72).

- 14 modelos corridos en RISA-3D 23: 7 posiciones del carro, con pistones y con tensores. Generador: `v27_desde_v26.py`.
- Modelos, reportes (`.txt.xz`) y `resumen-usos-V27.json`: Drive `10.03-Scrapper\RISA\V_Actual`. La V26 está en `_Archivo\V26`. Carro solo: `10.04-Carro Redler\RISA\V_Actual\V18_Piston`.
- Controles: 14 reportes completos y sin avisos de inestabilidad; vertical máxima igual en las 7 posiciones (373.5 kN pistones, 375.3 kN tensores; con V26, 371.8 y 373.1). Las barras del carro dan dentro del puente los mismos esfuerzos que en el carro solo (TP1 60.3 kN en los dos; diagonales del pivote 81 a 82 kN; pivote libre con fuerza lateral nula).

Uso máximo del chequeo de RISA (AISC, con φ) en las 7 posiciones, y la barra que lo da.

| Grupo de barras | V26 pistones | **V27 pistones** | V26 tensores | **V27 tensores** |
|---|---|---|---|---|
| Puente: riel HEB 120 | 0.797 (M428) | 0.799 (M428) | 0.801 (M428) | 0.802 (M428) |
| Puente: larguero 120×120 | 0.686 (M640) | 0.690 (M640) | 0.689 (M640) | 0.694 (M640) |
| Puente: transversal 80×80 | 0.591 (M42) | 0.590 (M42) | 0.590 (M42) | 0.589 (M42) |
| Puente: unión con la cinta | 0.474 (M306) | 0.473 (M306) | 0.473 (M306) | 0.472 (M306) |
| Puente: montante 50×50 | 0.443 (M450) | 0.441 (M450) | 0.443 (M450) | 0.441 (M450) |
| Carro: refuerzo 80×80 (largueros) | 0.693 (M489) | **0.847 (M490)** | 1.030 (M490) | **0.922 (M490)** |
| Carro: refuerzo 50×50 | 0.754 (M651) | 0.652 (TP1) | 0.739 (M560) | 0.712 (M560) |
| Carro: columna 50×50 | 0.457 (M539) | 0.371 (M539) | 0.628 (M605) | 0.529 (M605) |
| Carro: columna 80×80 | 0.368 (M491) | 0.203 (M492) | 0.398 (M487) | 0.425 (M487) |
| Tensor 3/4" G-6313 | | | 0.707 (M550) | 0.791 (M550) |

## Lectura
1. **Puente:** prácticamente no cambia. Ningún uso fuera del carro sube más de 0.01; la fuerza axial de las barras del puente cambia como máximo 2.1 kN (HEB 120, sobre 316 kN). Reacción vertical máxima en una rueda del puente: 149.2 a 149.3 kN.
2. **Carro de pistones:** verifica. Los largueros del pivote dan 0.85 dentro del puente (0.82 en el carro solo): cumplen el límite de 1.00 y pasan el 0.80 de diseño nuevo (D-152).
3. **Carro de tensores:** ahora verifica, 0.92 (con V26, 1.03). También pasa el 0.80. Supuesto de esta serie: el carro de tensores lleva el mismo travesaño, los mismos 50×50 y las mismas puntas articuladas que el de pistones; sus uniones no están calculadas.

## Fuera de estas corridas
- La testera propia del carro (PR 71) no está en el modelo.
- Las memorias siguen con sus corridas anteriores: puente V23, carro V15, traslación y unión cinta–puente V26.
