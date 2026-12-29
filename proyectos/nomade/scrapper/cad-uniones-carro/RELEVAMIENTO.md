# Uniones, cartelas y testera del carro: relevamiento de los 7 puntos de Fede

28 dic 2026. Solo lectura de G:. Copia de trabajo: `C:\ingenieria\carro-uniones-20261228`, con lo guardado por Fede a las 14:24 y el sha1 de cada archivo de G: en `_control\base-g.csv`.

## A. Qué cambió Fede

Once chapas de la testera y los ensambles que las contienen. El guardado de las 14:24 tocó 30 archivos más; en los 18 ensambles del 10.04 y en EN11 no cambió ningún componente, posición ni croquis. Los del 10.06 y el tensor no se compararon por dentro.

| Chapa | Antes | Como la dejó |
|---|---|---|
| TT1, TT2, TT4, TT6, TT11, TT13 | 4 esquinas redondeadas | 4 esquinas vivas |
| TT3 (diafragma) | 4 esquinas R4,8 | 4 chaflanes de 10 × 10, para el paso de los cordones |
| TT5, TT8, TT12 | 4 esquinas redondeadas | Vivas las 2 del borde soldado; redondeadas las 2 libres |
| TT15 | 2 esquinas R9,5 | Igual (pide sacarlas en el punto 7) |

El nervio que quitó no figura quitado en ningún ensamble guardado: N3 y N4 siguen en los dos laterales.

## B. Croquis de contorno

72 piezas; todos los contornos están totalmente definidos. Ninguna tiene referencias externas: nada las ata a un croquis maestro.

| Grupo | Piezas | Cómo está |
|---|---|---|
| Coordenadas sueltas, contorno irregular (12) | EN1, EN2, EN3, EN7, EN8, EN9, EN10, EN11, EN14, TT15, TV1, TV4 | Una cota X y una Y al origen por cada centro de arco. EN9 y EN11: 18 de 22 cotas; EN2: 15 de 20 |
| Coordenadas sueltas, contorno rectangular (22) | TT1 a TT14, TV2, TV3, TV5, CP1, CP2, EN4, EN5, EN6 | Cuatro medias medidas al origen |
| Con relaciones y cotas con nombre (33) | G1 a G17, N1 a N7, BR1-G, BR1-UT1 a UT3, TA1 a TA7 | Paralela, colineal y simétrica al eje de la barra |
| Redondas (5) | EN12, EN13, EP1, TE1, TE2 | Un diámetro |

**Croquis maestros.** Hay uno o más en cada ensamble, pero casi todos tienen solo puntos de ubicación. Ninguno dibuja la unión: ni caras de apoyo, ni bulones, ni largos de cordón. Es la causa del punto 1.

## C. Redondeos sobre un borde que se suelda a tope

| Pieza | Borde soldado contra | Redondeo |
|---|---|---|
| TT14 (alma, gemela de TT13) | TT1, TT4, TT11 | 4 × R4,8 |
| TT9, TT10 (laterales del bloque de rueda) | TT2, TT4 | 4 × R15,9 y 4 × R12,7 |
| TV2, TV3 (tolva) | TV1 | 4 × R3,2 |
| CP2 (contrapeso) | tubos 80 × 80 | 4 × R6,4 |
| EN9, EN10, EN11 (orejas de la torre) | tubo 50 × 50 | R15,9 y R6 en las puntas del borde de 58 |
| TT15 (nervio) | TT8, TT12 | 2 × R9,5, en las puntas libres |

En las placas apoyadas de plano (BR1, TT7, TT12, TV5) el cordón da la vuelta y el redondeo no lo corta.
EN1 (placa pasante ranurada en los tubos) queda sin clasificar.

## D. Tapa superior de la testera

- Hoy: TT11 central, 1900 × 180 × 6,35, y dos TT2 de punta, 478 × 180 × 12,7. A tope en x = ±950. La cara de abajo está a la misma altura; la de arriba tiene un escalón de 6,35.
- Ese escalón obliga a dos bridas distintas: BR1-UT1 de 28,6 en el centro y BR1-UT2 de 22,2 en las puntas. Las dos terminan a la misma altura (172,9).
- Motivo del tramo grueso: la flexión de la chapa bajo el bloque de la rueda (uso 0,93 con 12,7, V14; `carro/testera_cierre.py`, `inserto`). También apoya entera ahí la brida de la diagonal. No es la rosca: los M16 de las bridas roscan en las bridas.

Por testera. Altura del centroide de la sección sin bridas, contra el eje de RISA en y = 2336; áreas en mm²; pesos nominales, sin descontar agujeros.

| Opción | Tramo central: área / centroide | Bloque de rueda: área / centroide | Tapa (kg) | Tapa y bridas (kg) | Contra hoy |
|---|---|---|---|---|---|
| (a) Hoy | 4096 / 2336,1 (0) | 10 325 / 2357,2 (+21) | 34,2 | 61,9 | — |
| (b) Única de 12,7; BR1-UT1 de 28,6 a 22,2 | 5239 / 2360,4 (+24) | 10 325 / 2357,2 (+21) | 51,3 | 75,4 | +13,5 kg |
| (c) Única de 6,35; BR1-UT2 de 22,2 a 28,6 | 4096 / 2336,1 (0) | 9182 / 2346,0 (+10) | 25,6 | 56,7 | −5,2 kg |

- La brida más gruesa de (c) no cubre la rueda: BR1-UT2 va de x = 993 a 1213 y el bloque de 1080 a 1420. Bajo la rueda, 6,35 solo daría 0,93 × 4 = 3,7: no verifica.
- (c) necesita además un refuerzo sobre cada rueda. Una chapa de 12,7 × 180 × 340 por rueda suma 12,2 kg por testera y choca con BR1-UT2: habría que rediseñar esa zona.
- Entre x = 950 y 1070 el centroide ya está hoy a 2360,4: los tramos con tapa de 12,7 ya están fuera del eje de RISA.
- Falta calcular (b) con el centroide corrido 24 mm en el tramo central.

## E. Antivuelco

- Son bulones pasantes enteros: 4 agujeros Ø22 (M20) por garra que cruzan TT5 y las dos almas, TT14 y TT13, de lado a lado. Son 16 por carro. Agarre de 191,7 mm; bulón de unos 220 mm.
- Adentro del cajón hay 4 bujes TE1 (Ø33,7 × 4,5 × 162) por garra, para que el apriete no aplaste las almas.
- Los bulones no están modelados.
- TT5 no apoya en el alma: quedan 4,2 mm, porque la frena el borde de la tapa. No hay suplemento.
- La fijación nunca se calculó: S-042 y la memoria `garra-carro/rev-0` la dejan fuera («sin diseñar»). La carga es 44,8 kN por garra (D-TR42).

## F. La chapa al revés

Es N3, el nervio grande de la cartela G10 en el módulo Lateral. El módulo se usa dos veces en la misma orientación, sin simetría. En el lateral de x = +612,5, N3 cae hacia adentro y apoya 37 mm en el travesaño. En el de x = −612,5 cae hacia afuera, casi sin tubo donde apoyar. N4, el chico, queda adentro. Ver `n3-planta.png`.

Se buscó lo mismo en todas las cartelas G y nervios N: es el único caso.

## G. Nervios: largo que apoya

| Nervio | Cantidad (Recorrido) | Contra el perfil o la brida | Contra la cartela |
|---|---|---|---|
| N1 | 4 | **14** | 40 |
| N2 | 6 | 70 | 70 |
| N3 | 2 | 37 / **casi nada** | 30 |
| N4 | 2 | **7** | 30 |
| N5 | 12 | 45 (brida) | 90 (tubo) |
| N6 | 12 | **20** (brida) | 90 (tubo) |
| N7 | 8 | 55 (brida) | 70 (G16) |
| TT15 | 4 | 100 (TT8) | 80 (TT12) |

N4 apoya solo 7 mm en el tubo: el tubo termina ahí.

**N1** (4 piezas, a los dos lados de G15, en los dos laterales; `n1-apoyo.png`). La cara plana del 80 × 80 termina a 24,1 mm de la cartela; con el chaflán de 10 quedan 14.

| Alternativa | Apoyo en el tubo | Observación |
|---|---|---|
| Quitarlo | — | Recomendada; falta verificar G15 sola |
| Correrlo a lo largo del tubo | 14 | No gana nada: el ancho del tubo es el mismo |
| Forma tipo N4 | 7 a 14 | No gana nada: limita el tubo, no la forma |
| Sin chaflán | 24 | Pisa el cordón de la cartela (regla CAR-14) |

## Prueba del método en 3 piezas (solo en la copia local)

Un croquis maestro por unión en el ensamble, y el contorno de la chapa atado a él con relaciones. Antes a la izquierda y después a la derecha: `par_EN2.png`, `par_TT15.png`, `par_TT3.png`.

| Pieza | Maestro nuevo (cotas) | Cotas del contorno, antes / después | Volumen |
|---|---|---|---|
| EN2 | `Maestro union pivote` (6): lóbulo, anclaje, bulones, tope | 20 / 9; más 6 / 0 en las posiciones de los agujeros | igual |
| TT15 | `Maestro union TT15` (4): caras de apoyo y largo de los 2 cordones | 9 / 1 (salida de 15), esquinas vivas | +el material de las 2 esquinas |
| TT3 | `Maestro seccion cajon` (4): las 4 caras interiores del cajón | 8 / 2 (paso del cordón 10 × 10) | igual |

- Los tres contornos quedan totalmente definidos, sin «Fijar» y con las mismas operaciones.
- Se movieron 9 medidas de los maestros: la chapa siguió en todas, sin errores, y volvió exacta a su forma.
- Carro completo, configuración Pistones: 113 interferencias distintas antes y las mismas después; ninguna toca EN2, TT15 ni TT3. Las otras 5 configuraciones no se controlaron en la prueba.
- Aviso previo, igual en el modelo sin tocar: «Rueda y Accionamiento» 1 y 2 y la matriz «Rueda del otro lado», en la testera Motriz.
- Pendiente al aplicar: las posiciones de las chapas todavía salen de sus propias cotas de montaje, no de estos maestros.
