# Carro del redler: uniones de las diagonales con sus momentos (29 dic 2026)

**Estado: PRELIMINAR.** Esfuerzos de RISA V16 (tubos 50×50 en 3.2 mm, sin travesaño). Se rehace con la corrida que traiga el travesaño (D-CR31) y los 50×50 de 4.75 mm (D-CR33). Las memorias emitidas del carro siguen con V15 y sin momentos: sus cartelas no valen como cerradas.

## Por qué
D-107 anula los momentos de punta de las diagonales y se decidió para el puente. En el carro, sin esos momentos la columna 50×50 llega a 1.50 (`../_cargas-v26/RESULTADOS.md`). Por eso las uniones se verifican con los momentos.

## Resultado (uso; cartelas de 6.35 mm salvo indicación)
| Cartela | Nudo rígido (V16) | Prueba: G5 y G6 articuladas de costado |
|---|---|---|
| G6, 6.35 mm | 3.90 resistencia, 6.83 fatiga | 1.12 resistencia, 1.02 tensión máxima de fatiga, con tapas |
| G6, 9.53 mm (aceptada, D-CR20) | 1.45 y 3.05 | **0.99** y 0.64, con tapas; 1.97 sin tapas |
| G5 | 1.09 y 1.11 | 0.25 y 0.18 |
| G10 | 0.73 con tapas | 0.73 con tapas; 1.35 sin tapas |
| G3 | 0.77 y 0.62 | 0.76 y 0.60 |
| Resto | hasta 0.69 | hasta 0.69 |

La barra más usada de la prueba es M207, 0.758 (0.729 en V16).

**Con las demás cartelas en 4.76 mm no verifica:** G3 1.54 a resistencia y 1.02 a fatiga; G7 1.21 a fatiga.

## Tapas
AISC 360-22 K1.4 reduce a la mitad la resistencia cuando la chapa está a menos de B√(1−β) de un extremo sin refuerzo, y el comentario admite una tapa soldada en todo el borde. En el STEP V8 hay cuatro puntas abiertas que la necesitan: delanteras de los largueros M14 y M16 (36.8 mm libres contra 40) y las dos de M182 (22 mm contra 32).

## Cómo se calcula
- Pared del tubo: N/Rn + M/Mn ≤ 1 (D-153), con Mn de las ecuaciones 9-32 y 9-34 del Manual AISC 15.ª.
- Chapa y cordones: fuerza, momento en el plano, flexión de costado y torsión.
- G10, dos apoyos: el momento va como par entre ellos en la pared; los cordones toman el mayor de los dos repartos.
- Prueba de RISA: V16 con la flexión de costado liberada en la punta con cartela de M169 a M172, M238 y M239. Drive `10.04-Carro Redler\RISA\_Archivo\V16_prueba_G5_G6`.

Para repetirlo: `python3 lib/momentos.py "<reporte>.txt.xz" [espesor de G6] [tapas] [t=espesor de las demás]`.

## Abierto
1. Que el responsable acepte articular de costado G5 y G6 (S-CR43). Es defendible porque la chapa tiene entre 0.7 y 2.6 % de la rigidez del tubo.
2. Rehacer todo con la corrida nueva: el travesaño carga más a M14 y M16, y G6 ya está en 0.99. Supera el 0.80 de un diseño nuevo.
3. Segunda revisión independiente. La primera encontró siete puntos; se corrigieron y sus valores coinciden (0.985 en G6), pero el código corregido no se volvió a revisar.
