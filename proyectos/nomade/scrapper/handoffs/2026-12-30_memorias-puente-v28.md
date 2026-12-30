# Handoff · 30 dic 2026 · Memorias del puente con formato desarrollado y RISA V28

## Hecho
- Las 20 memorias de `memorias/puente/` (barras, 12 nudos NS y 7 uniones UA) usan RISA V28 (D-CR46) y el formato de la skill `memoria-calculo`; todas pasan `control_memoria.py`.
- Revisión independiente de barras, uniones y nudos, y correcciones: reparto espejado en la brida UA-5, corte con el menor entre fluencia y rotura, boca del larguero en UA-1 a fatiga, pared del tubo con fuerza y momento (D-153) en UA-3 y en los nudos, control ISO de las gargantas por el estado de mayor módulo y sensibilidad con momentos con V28.

## Resultado (AISC 360-22 decide)
| Memoria | Resistencia | Fatiga | Control ISO mayor que 1 |
|---|---|---|---|
| Barras | 0.81 | 0.80 | riel 1.15 |
| NS-1 | 0.67 | 0.99 (chapa G5) | 1.26 |
| NS-2 | 0.61 | 0.44 | |
| NS-7 | 0.70 | 0.85 | 1.12 |
| NS-8 | 0.93 (pared del larguero) | 0.71 | |
| NS-10 superior | 0.78 | 0.75 | 1.04 |
| NS-10 inferior | 0.87 (pared del cordón junto a G5) | 0.39 | 1.02 |
| UA-1 | 0.76 | 0.63 (sección neta informada 0.79) | 1.97 |
| UA-4 | 0.76 | 0.48 en sección completa, que rige por decisión del 23 dic (neta informada 1.02) | 2.29 |
| UA-5 | 0.71 | 0.62 | 1.51 |

Las que pasan de 1 en el control llevan «Propuestas» (D-151).

Segunda revisión de los nudos: 350 chequeos coinciden; corregidos la tabla resumen de las paredes, el criterio D-153 y los nervios de G6 con el chaflán descontado (0.20). PDF copiados a `Memorias de Cálculo` de G: el 30 dic y comprobados por MD5. La revisión de uniones y barras fue una sola: lo corregido después no tuvo segunda revisión.

## Abierto
- A aprobar por el responsable: I-EH6 (UA-3), I-H1 a I-H4, I-NS9a a I-NS9e, I-ESHS1 e I-EH1.
- Caso 5.7 de la tabla A-3.1 para la placa BLT-G a flexión: cuestionado en la revisión, sin cambio.
- Fatiga de los tubos con sección bruta en la ranura: criterio a definir.
- Ancho de placa del NS-10 (55 u 82 mm) y llave para los M20 de la brida BLT (35.1 mm libres).
- IDEA StatiCa de todos los nudos; memorias del carro con V20.

## Cómo se recalcula
`PUENTE_V28` con las corridas (`/mnt/project-files/scrapper/datos-risa-V28`); `nudos/<tipo>/calc.py` y `nudos/simples.py`, después `fatiga_nudos.py` (y con `PUENTE_CON_M=1`), y por último las memorias. Compilar sin correr antes `calc.py` deja los valores viejos.
