# NS-2: hoja de lectura del FEA, escrita antes de correr

**Estado:** aprobada el 25 dic (D-144). NS-2 es el nudo inferior intermedio sobre el larguero 120×120. Resultados: `RESULTADOS.md`.
**Cordones (D-146):** cateto igual al espesor de la pieza más delgada: 6,35 mm entre piezas de 6,35 y 4,75 mm donde llega un tubo de 4,75.

Dibujo de los cortes: `hoja_lectura.png` (posiciones medidas sobre la malla). «Usos» de comparación: memoria NS-2 Rev. 3, con RISA V23. La comparación final usa los mismos esfuerzos en los dos lados.

## 1. Con qué cargas
- RISA V24. Las 14 corridas y todas las combinaciones, en los 16 nudos del tipo. Cada lectura usa una sola combinación; nunca se mezclan máximos.
- Se combina dos veces:
  - **Estado 1, como la memoria:** diagonales y cruces sin momento de extremo (D-107). Controla el reparto de fuerzas.
  - **Estado 2, con los momentos que da RISA.** Mide cuánto momento toman de verdad las chapas (control abierto en D-134).
- Fatiga: LC 8 a 17 divididas por 1,5; rango = máximo menos mínimo del mismo punto entre posiciones del carro (D-125, D-127).

## 2. Qué se lee para resistencia
| Dónde | Qué se lee | Límite (AISC 360-22) | Uso en la memoria |
|---|---|---|---|
| Cordones de la diagonal con su chapa (4 de 79,5 mm) | Fuerza total y momento de cada cordón; con eso, fuerza por mm | J2.4 y J4 | 0,32 aporte; 0,57 metal base |
| Chapa de la diagonal contra larguero y columna | Ídem | J2.4 y J4 | 0,24 y 0,19 aporte; 0,41 y 0,27 base |
| Cordones de la cruz horizontal con su chapa (4 de 53,5 mm) | Ídem | J2.4 y J4 | 0,26 aporte; 0,47 base |
| Chapa de la cruz horizontal contra larguero y transversal | Ídem | J2.4 y J4 | 0,19 y 0,15 aporte; 0,35 y 0,21 base |
| Cruz vertical: cordones de barra, transversal y columna | Ídem | J2.4 y J4 | 0,07 / 0,15 / 0,07 aporte; 0,12 / 0,26 / 0,10 base |
| Cordón de la columna y de la transversal contra el larguero | Fuerza y momentos del anillo completo | K5 | 0,20 y 0,25 |
| **Corte A**, chapas | Fuerza normal, corte y momentos en el ancho de Whitmore, en el plano y fuera de él | Interacción de la memoria | 0,52 diagonal; 0,59 cruz horizontal; 0,15 cruz vertical |
| Pared del tubo bajo cada chapa o barra | Fuerza y momento que le entrega el cordón. No la tensión de la pared | Líneas de fluencia, las mismas de la memoria | **0,61 larguero bajo la transversal (gobierna)**; 0,51 bajo la chapa de la diagonal; 0,49 bajo la columna |

En la pared la capacidad de la norma es plástica. Una tensión elástica no se compara con ella: por eso se lee la fuerza.
No se repiten acá la rotura de la barra en la ranura, el bloque de corte ni el corte de pared de la barra. Dependen de la fuerza de la barra, que es dato de RISA.

## 3. Qué se lee para fatiga
AISC 360-22, Apéndice 3, § 3.2 (p. 16.1-205): la tensión sale de un análisis elástico y no se aumenta por concentración en discontinuidades geométricas.

| Dónde | Qué se lee | Categoría | Uso en la memoria |
|---|---|---|---|
| **Corte A**, chapas | Axil y flexión del corte, sobre el ancho de Whitmore | E | 0,43 diagonal; 0,44 cruz horizontal; 0,23 cruz vertical |
| **Corte B**, chapas, a 1,5 catetos del pie (9,5 o 7,1 mm) | Tensión perpendicular al cordón, promedio en el espesor, ajustada a una recta a lo largo del cordón | C (pie) y C″ (raíz) | 0,18 o menos |
| Garganta de cada cordón | Fuerza por mm sobre la garganta | F | 0,32 o menos |
| **Corte C**, tubos, a 1,5 catetos de la punta de la chapa | Axil y flexión de la sección completa | E | 0,29 larguero; 0,30 columna |

- La distancia de 1,5 catetos es la que usa IDEA StatiCa; no es de AISC.
- **Corte B junto a la columna, chapa de la cruz vertical:** cruza un cordón de la barra. Se lee sólo la parte libre.
- **Corte C** es casi un control de equilibrio: la fuerza del tubo la fija RISA. No agrega verificación.

## 4. Qué se muestra y no verifica nada
- Tensión pegada a los cordones y en las esquinas de los tubos.
- Flexión de la pared del tubo junto a la punta de la chapa. Queda **abierta**: el control con el nudo de Ladendorf no cumplió el 10 %.
- Mapa de colores: sólo para ubicar por dónde pasa la fuerza.

## 5. Cuándo vale una lectura
Los límites marcados «propio» no tienen fuente: se proponen acá.

| Control | Límite | Origen |
|---|---|---|
| Reacción del extremo fijo contra RISA | 2 % | propio, aprobado el 25 dic |
| Fuerzas de los cordones de cada chapa contra la fuerza de su barra | 2 % | propio |
| Cambio entre la malla media y la fina, en las lecturas con uso mayor que 0,2 | 5 % | propio |
| Si no cumple | La lectura se informa como no convergida | |

## 6. Qué se hace con el resultado
1. La fuerza leída entra en la misma fórmula de la memoria y da un uso nuevo.
2. Se muestran lado a lado: memoria, FEA estado 1, FEA estado 2 e IDEA StatiCa.
3. Diferencia de más de 10 % (límite propio) en un cordón o chapa con uso mayor que 0,2: se busca la causa antes de seguir con otro nudo.
4. Uso mayor que 1: se informa como «No verifica» y decide el responsable. El puente no se cambia (D-140).
