# Nudo superior junto a la unión central (NS-10 arriba), completo

| | |
|---|---|
| Proyecto / subproyecto | Nómade / Scrapper, puente recuperador |
| Responsable | Federico Allegri |
| Estado | corrido el 25 dic 2026; a verificar: falta la revisión independiente |
| Tipo y programa | FEA elástico lineal, Code_Aster 17.4.22 |

**CONTIENE SUPUESTOS A VERIFICAR:** I-J1 y S-ID2 (cruz vertical 50×50×4,75 del CAD; RISA tiene 80×80×6,35), S-ID4 (cordones que el STEP no trae) y S-ID5 (huella de la rueda).

## 1. Ficha
- **Pregunta:** tensiones y fuerza en cada cordón del nudo, con las siete barras que RISA une en él cargadas a la vez.
- **Pedido:** el nudo lleva todos los perfiles que llegan a él (responsable, 25 dic). Reemplaza al modelo parcial de `../g1-cruz-vertical`, que tenía la columna, la transversal y la cruz vertical.
- **Geometría:** STEP `NS-10a` del 24 dic. Barras: riel HEB 120 a los dos lados, columna 80×80, transversal 80×80, diagonal Pratt 80×80, cruz vertical 50×50 y cruz horizontal 50×50. Chapas: G9 (Pratt), G1 (cruz vertical), G5 (cruz horizontal), R-ALA y RP (costado e interior del riel) y placa de la llave entre columnas. El STEP trae todas las barras; no trae cordones.
- **Cordones:** filete de 6 mm, con la raíz abierta: la fuerza pasa solo por el cordón. Cada uno es un volumen propio.
- **Material:** E = 200 000 MPa, ν = 0,3.
- **Cargas:** esfuerzos de extremo de RISA V23, con sus momentos, en la sección cortada de cada barra y pasando por el nudo. Todos de una misma combinación: 14 corridas, casos I, II y III, los cuatro nudos iguales. En dos posiciones la rueda del carro cae sobre el nudo y entra por el ala superior.
- **Vínculo:** el extremo del riel del lado del puente va fijo. Como las barras cierran el equilibrio, su reacción tiene que dar el esfuerzo de RISA de esa barra.
- **Cómo se combina:** 42 cargas unitarias; cualquier combinación es una suma (`combinar.py`).

## 2. Controles
| Control | Resultado | Límite |
|---|---|---|
| Equilibrio de las barras de RISA en el nudo, combinación 8 | 1,6·10⁻⁴ | 0,5 % |
| Equilibrio de cada carga unitaria | 2·10⁻¹⁰ | 0,5 % |
| Reacción del extremo fijo contra RISA, peor caso | 0,28 % | 0,5 % |
| Malla: uso de los cordones más cargados, 204 000 contra 354 000 nodos | menor que 1 % | 3 % |

## 3. Resultados
**Con las siete barras cargadas, los cordones trabajan como mucho al 0,28 de su resistencia en promedio y al 0,61 en la punta más cargada, y la chapa G1 da 0,40 a fatiga con la cruz del CAD (50×50).** El modelo parcial daba 0,41: las barras que faltaban casi no cambian esa chapa. Con la cruz de RISA (80×80) el modelo parcial da 1,10 en el borde de G1 junto a la transversal: no verifica. Ese caso no se corre en el nudo completo porque no hay geometría: con la punta del tubo donde la pone el CAD (118,5 mm del cruce de ejes), un tubo de 80 mm queda a 0,5 mm de la columna y pisa el cordón de 6 mm de G1 contra ella. El CAD dibuja ahí una pieza propia de 50×50×4,8 («Cruces Verticales 50x50x4.8»). Con 80×80 harían falta otra chapa G1 u otro corte del tubo (I-J1).

**Fuerza por cordón**, tensión media en la garganta contra φ·Rn = 0,75·0,6·480 = 216 MPa (AISC 360-22 J2.4, sin aumento por dirección), peor combinación de RISA con sus momentos:

| Cordón | Uso | Combinación |
|---|---|---|
| G5 (cruz horizontal) contra R-ALA, tramo de atrás | 0,28 | Piston, CENTRADO, LC8, N372 |
| Tubo de la cruz horizontal contra G5 | 0,22 | Tensores, RUEDA IZQ - CENTRO DERECHO, LC8, N372 |
| RP contra R-ALA | 0,18 | Piston, CENTRADO, LC97, N372 |
| G5 contra la transversal | 0,17 | Piston, CENTRADO, LC97, N372 |
| Tubo de la Pratt contra G9 | 0,17 | Tensores, RUEDA IZQ - CENTRO DERECHO, LC13, N36 |
| Tubo de la cruz vertical contra G1 | 0,16 | Tensores, RUEDA IZQ - CENTRO DERECHO, LC13, N476 |
| G1 contra la transversal | 0,14 | Piston, RUEDA DER - CENTRO IZQUIERDO, LC13, N36 |
| G1 contra la columna | 0,14 | Piston, RUEDA DER - CENTRO IZQUIERDO, LC13, N36 |
| Columna contra el riel | 0,12 | Tensores, RUEDA IZQ - CENTRO DERECHO, LC9, N36 |
| G9 contra el riel | 0,08 | Tensores, DERECHA-CENTRO, LC11, N526 |
| R-ALA contra el riel | 0,08 | Tensores, RUEDA IZQ - CENTRO DERECHO, LC97, N372 |
| Transversal contra R-ALA | 0,07 | Tensores, RUEDA DER - CENTRO IZQUIERDO, LC10, N36 |

Otros cordones: G9 contra columna y llave, 0,12; RP contra las alas del riel, 0,12.

**Punta más cargada, con el momento que recibe cada cordón** (método elástico de líneas, `momento_cordon.py`): G5 contra R-ALA, tramo de atrás, 0,61 (pistón, carro centrado, LC97, N372); G1 contra columna 0,35; G1 contra la transversal 0,28; columna contra el riel 0,24; los demás cordones rectos, hasta 0,24. Los cordones de los tubos de las diagonales no están en este control.

**Tensión de Von Mises a más de 7 mm de todo cordón** (pistón, carro centrado, LC8, nudo N372; malla fina), contra Fy de 235 MPa en chapas y riel y 220 MPa en tubos:

| Pieza | Máximo, MPa |
|---|---|
| Riel HEB 120, borde de un agujero del empalme | 176 |
| Cruz horizontal | 101 |
| Chapa G5 | 99 |
| R-ALA | 66 |
| Columna | 60 |
| Chapa G1 | 52 |
| Chapa G9 | 52 |

Estos máximos no están convergidos: de la malla gruesa a la fina la cruz horizontal pasa de 87 a 101 MPa y la columna de 50 a 60. Sirven como orden de magnitud. Los cordones tienen unos 2 elementos por cateto; `guias/uniones.md` pide 3.

**Fatiga de la chapa G1** (AISC 360-22, apéndice 3, `../g1-cruz-vertical/marco.py` con la rigidez del nudo completo, cruz 50×50):

| Sección | Con momentos de RISA | Con la rigidez del nudo completo | Sin momentos (D-107) |
|---|---|---|---|
| Final del tubo (Whitmore, categoría E) | 5,28 | **0,40** | 0,97 |
| Borde junto a la transversal (C2) | 4,92 | 0,38 | 0,35 |
| Cordón con la transversal | 1,79 | 0,30 | 0,23 |

**Comparación:** la memoria NS-10 arriba da 0,53 como mayor uso estático (G5, Whitmore) y 0,29 en R-ALA junto a G5. IDEA StatiCa da 77,2 % en el cordón más cargado de toda la unión central superior; mide el tramo más cargado, no la media del cordón.

Imagen: `resultados/ns10-von-mises.png`.

## 4. Límites
- Elástico lineal: sin contacto, pretensado ni plastificación. Las chapas que apoyan solo por contacto no transmiten.
- Los bulones de la llave y del empalme del riel no están: esas uniones tienen su memoria (UA-2 y UA-4). El esfuerzo entra repartido en la sección del riel, con sus agujeros.
- La placa de la llave termina libre. RISA no informa esfuerzo en ella.
- RISA ubica el nudo a 63 mm del centro y el CAD a 119 mm: cada fuerza se aplica en el nudo del CAD.
- El máximo junto a un cordón crece al refinar: no se compara con ninguna resistencia. Se leen fuerzas por cordón y tensiones a más de 7 mm.

## 5. Cómo se rehace
`mesh.py` (malla), `run.sh` (corrida), `reducir.py` (fuerzas por cordón), `combinar.py` (combinaciones de RISA), `campo.py` e `imagen.py` (tensiones), `rigidez_g1.py` (rigidez de G1 para `../g1-cruz-vertical/marco.py`).

**Revisión independiente (25 dic):** halló el signo invertido del acople de G1 en los nudos de z = +750, corregido en `../g1-cruz-vertical/marco.py`; sus demás observaciones están aplicadas o declaradas arriba. La corrección se recalculó y coincide con la del revisor.
