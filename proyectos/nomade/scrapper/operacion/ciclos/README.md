# Conteo de ciclos de fatiga del puente (22 dic 2026)

Criterio definido en D-125, D-127 y D-128 y explicado en el artefacto «Operación del puente y ciclos de fatiga».

1. `../simulador/correr_vaciado.js` arma `page.html` con los requisitos R-06 a R-08, incluida la ley de frenado acorde a la rampa.
2. `penetracion.py page.html page_mordida.html`: mordida completa (forma adoptada). `penetracion_saltando.py page.html salida.html 3.5 .999`: variante descartada.
3. `traza.js`: recorrido y altura de la pila. `traza_3000t.json` es la corrida que usa la página.
4. `conteo.py` y `todas.py`: ciclos por barra y por punto (flujo de lluvia y Miner, exponente 3) contra las 7 posiciones de RISA V22. `simetria.py`: pares simétricos. Usan `memorias/puente/lib` (PR 44, variable `PUENTE_LIB`).

Interpolar entre posiciones se usa solo para contar; las tensiones son las que informa RISA.

| Forma de operar | Caudal medio | Pasadas < 1 t | Pasadas en la vida | n_eq máx, rango > 31 MPa |
|---|---|---|---|---|
| Rascar apenas aparece arena, 3000 t | 217 t/h | 26 % | 9,8e5 | 6,1e4 |
| Mordida completa, 3000 t | 218 t/h | 17 % | 9,6e5 | 5,8e4 |
| Mordida completa, 3000 t, con 449 t/h nominal (vc 1,65 m/s, llenado 0,6837) | 220 t/h | 17 % | 1,02e6 | 6,1e4 |
| Mordida completa, 9000 t | 214 t/h | 21 % | 1,03e6 | 6,3e4 |
| Mordida prevista, barriendo (0,6), 1650 t | 200 t/h | 15 % | 1,2e6 | 8,3e4 |
| Saltando al carril con más arena, 1650 t | 180 t/h | 7 % | 8,4e5 | 1,24e5 (no cubierta) |

Las corridas usan 419 t/h nominal (1,62 m/s, llenado 65 %, arena 1,5 t/m³), salvo la indicada.
