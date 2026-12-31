# Handoff · 30 dic 2026 · Memorias del carro con formato desarrollado y RISA V20

## Hecho
- 21 memorias Rev. 1 en `memorias/carro/salida/`: 17 nudos (NC), 3 bridas a la testera (UC) y barras. RISA V20 Articulada (D-CR46), STEP `carro-cilindros-639`, formato de la skill `memoria-calculo`; todas pasan `control_memoria.py`.
- Una revisión independiente, con las correcciones hechas: máximos reales de la tensión pico y del control ISO, tapas de los tubos declaradas, módulo plástico de los tubos, esfuerzos junto a un nudo que cae sobre una sección de RISA, categoría E′ en chapas de más de 13 mm. No hubo segunda revisión.
- El módulo plástico corregido (Z 1.5 % menor) también cambia la memoria de barras del puente: un solo valor, de 0.74 a 0.75. Reemitida.
- PDF copiados a G: (carpetas del carro y del puente) y comprobados por MD5.

## Resultado
Todo verifica por AISC 360-22. Los de mayor uso:

| Memoria | Resistencia | Fatiga | Control ISO mayor que 1 |
|---|---|---|---|
| Barras | 0.79 (M16) | 0.43 | |
| NC-01 | 0.61 | 0.30 | 1.34 (G7) |
| NC-13 | 0.73 | 0.42 | 1.20 (G3) |
| NC-14 | 0.69 con tapas; 1.38 sin tapas | 0.35 | |
| NC-17 | 0.83 (G3) | 0.25 | 1.16 (G3) |
| UC-03 | 0.78 (G16) | 0.96 (G16) | 1.24 (G16) |

Las que pasan de 1 llevan «Propuestas»: G3, G7 y G9 de 9.53 mm; G16 de 12.7 mm.

## Abierto
- S-CR74: las tapas de M14 y M16 (medias tapas TA6 y TA7) y de M125 y M127 (TA4) están en el STEP; falta indicar en el plano su soldadura en todo el borde. S-CR20 (cordones) y S-CR22 (bulones M16).
- La sección neta de M14 y M16 en la ranura de EN1 va en AR-3 (0.90, informado por el hilo del carro).
- La revisión no cotejó las curvas ISO 5049-1, las Design Guides ni la geometría contra el STEP; 12 nudos se revisaron solo por coherencia. Los nervios de G16 no se cuentan ni se verifican.
- `lib/pivotes.py`, `extras.py` y `alternativas.py` quedan porque los usa el hilo del carro.

## Cómo se recalcula
En `memorias/carro/lib`: `resultados.py`, `prop.py` si cambian chapas, y después `memoria_nc.py`, `memoria_uc.py` y `memoria_barras.py`. Las vistas 3D salen de `vistas.py`.
