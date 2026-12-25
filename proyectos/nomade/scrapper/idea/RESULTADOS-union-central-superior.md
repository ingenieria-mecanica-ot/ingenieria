# Unión central superior: control con IDEA StatiCa (24 dic 2026). A VERIFICAR

IDEA StatiCa 26.1.2, AISC 360-22 LRFD, CBFEM. Modelo armado con `armar_ups.py`; 70 casos de `cargas_ups.json` (RISA V23, 14 corridas), diagonales sin momento de extremo (D-107). Sin revisión independiente.

Los 70 casos pasan. Máximos informados por IDEA:

| Qué | Uso | Caso |
|---|---|---|
| Bulones M20 del empalme del riel (6, deslizamiento) | 98,6 % | LC13, rueda izq. - centro derecho (tensores), z +750 |
| Bulones M20 de la llave entre columnas (20) | 22,3 % | LC13, rueda der. - centro izquierdo (tensores), z +750 |
| Soldadura de las chapas de la llave a la columna | 77,2 % | LC13, rueda izq. - centro derecho (tensores), z +750 |
| Soldadura de la columna al ala inferior del riel | 75,1 % | LC9, rueda izq. - centro derecho (tensores), z +750 |
| Chapas, deformación plástica | 1,2 % (límite 5 %) | alma del riel, LC9, la misma posición |

El 89,8 % que IDEA informa como máximo de soldaduras es del cordón del tubo 50×50 que representa la rueda: no existe en la obra.

## Límites del modelo
- Los dos rieles no tienen contacto a tope: los bulones llevan todo el axil (hasta 283 kN). La memoria UA-4 lo lleva por contacto. El 98,6 % es, por eso, una cota alta y no se compara directo con ella.
- La rueda entra por un tubo 50×50 sobre el ala, a X = ±119 mm (eje de la columna). En RISA está en ±63 mm, el nudo.
- Chapa lateral del riel (R-ALA) 5,2 mm más adentro que en el CAD; ver `armar_ups.py`.
- Casos elegidos por máximo y mínimo de cada componente de cada barra, no los 3500.
- Un cordón a tope (GUSS2 con SP1) sale sin valor: IDEA lo toma como de resistencia completa.
- Falta el juego con los momentos de RISA en las diagonales.
