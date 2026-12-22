# Conteo de ciclos de fatiga del puente (22 dic 2026)

Estado: **propuesta, sin aprobar**. Explicada en el artefacto «Operación y ciclos de fatiga del puente».

- `traza.js`: corre el simulador `Rascador_ST.html` (con R-06 a R-08) y guarda posición del carro, del puente y fase. `traza_3000t.json` es la corrida usada.
- `conteo.py`: ciclos por barra con flujo de lluvia, contra las 7 posiciones de RISA V22. `todas.py`: lo mismo en todos los puntos de barra. Usan `memorias/puente/lib` (PR 44).
- Interpolar entre posiciones se usa solo para contar; las tensiones son las que informa RISA.

| Resultado | 3000 t | 12 000 t |
|---|---|---|
| Pasadas en la vida | 9,4e5 | 9,7e5 |
| Ciclos equivalentes máximos, rango > 31 MPa | 5,8e4 | 5,9e4 |

Propuesta: n = 1,05e5 con el rango total del caso I; 9,7e5 donde el rango de la pasada supera 0,4 veces el total.
Barras con rango mayor de 31 MPa y tracción en el ciclo: 37 de 314, en las dos variantes.
