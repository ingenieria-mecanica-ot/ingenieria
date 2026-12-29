# NS-10 superior: hoja de lectura del FEA, escrita antes de correr

**CONTIENE SUPUESTOS A VERIFICAR:** S-ID4 (el STEP no trae los cordones) y S-ID5 (huella de la rueda del carro sobre el riel).

**Estado:** aprobada por Fede el 28 dic 2026 (tarjeta, 20:28 ART). NS-10 superior es el nudo del riel HEB 120 junto a la unión central. Llegan siete tramos: riel a los dos lados, columna 80×80, transversal 80×80, diagonal 80×80, cruz vertical 50×50 y cruz horizontal 50×50.
**Cordones (D-146):** cateto de 6.35 mm, salvo 4.75 mm en las dos cruces con su chapa.
**Dibujo de los cortes:** `hoja_lectura.png`, medido sobre la malla.

Sigue el método ya aprobado para NS-2 (D-144). **Lo que cambia está marcado con «Nuevo».** Los usos de comparación son de la memoria NS-10 arriba, Rev. 3 (RISA V23, cateto 6 mm). La comparación final rehace esa cuenta con RISA V26 y los catetos nuevos, para usar los mismos datos en los dos lados.

## 1. Con qué cargas
- RISA V26 (D-154): las 14 corridas y todas las combinaciones, en los cuatro nudos del tipo. Cada lectura usa una sola combinación.
- Dos estados: diagonal y cruces sin momento de extremo, que es el que vale (D-107, D-149); y con los momentos de RISA, sólo como control.
- **Nuevo:** en dos posiciones la rueda del carro cae sobre el nudo. Su carga entra por el ala superior del riel, en la huella de S-ID5.
- Fatiga: LC 8 a 17 divididas por 1.5; rango entre posiciones del carro (D-125, D-127).

## 2. Qué se lee para resistencia
| Dónde | Qué se lee | Límite (AISC 360-22) | Uso en la memoria |
|---|---|---|---|
| Cordones de cada barra con su chapa | Fuerza y momento; valen los cordones de una chapa juntos, por separado sólo como dato (D-147) | J2.4 y J4 | Metal base: 0.37 cruz horizontal; 0.26 diagonal; 0.14 cruz vertical |
| Cada chapa contra riel, columna, transversal y chapa lateral del riel | Ídem | J2.4 y J4 | Metal base: 0.37 cruz horizontal; 0.33 cruz vertical; 0.18 diagonal |
| Transversal contra la chapa lateral del riel, y columna contra el riel | Fuerza y momentos del anillo completo | K5 y J2.4 | 0.21 y 0.12 |
| **Corte A**, chapas | Fuerza normal, corte y momentos en el ancho de Whitmore | Interacción de la memoria | **0.86 cruz horizontal (gobierna)**; 0.27 cruz vertical; 0.22 diagonal |
| Chapa lateral del riel (R-ALA) bajo la transversal | Fuerza y dos momentos que le entrega la transversal | Líneas de fluencia, como la memoria | 0.72 |
| Chapa lateral del riel y paredes de tubo bajo cada chapa | **Nuevo:** fuerza **y** momento (D-153) | Manual AISC 15.ª, ec. 9-30 y 9-32, sumadas | Sólo con la fuerza: 0.29 chapa lateral; 0.20 transversal; 0.14 columna |
| **Nuevo:** cordones de la chapa lateral con el riel y del rigidizador (RP) | Fuerza y momento de cada cordón | J2.4 y J4 | La memoria no los tiene |
| Alma del riel sobre la columna y sobre la chapa de la diagonal | Fuerza que entra | J10.2 y J10.3 | 0.09 y 0.03 |

- **La chapa lateral del riel no es la pared de un tubo.** Es una chapa plana de 6.35 mm, soldada a los bordes de las dos alas. La memoria la verifica como pared de tubo de 120 mm de ancho con los bordes empotrados. Es una interpretación: el FEA va a informar cuánto giran esos bordes, sin usarlo para cambiar el límite.
- No se repiten la rotura de la barra en la ranura, el bloque de corte ni el corte de pared de la barra: dependen de la fuerza de la barra, que es dato de RISA.

## 3. Qué se lee para fatiga
AISC 360-22, Apéndice 3: tensión elástica nominal, sin aumento por concentración.

| Dónde | Qué se lee | Categoría | Uso en la memoria |
|---|---|---|---|
| **Corte A**, chapas | Axil y flexión del corte, en el ancho de Whitmore | E | **0.97 cruz vertical (gobierna)**; 0.44 cruz horizontal; 0.37 diagonal |
| **Corte B**, chapas, a 1.5 catetos del pie (9.5 mm) | Tensión perpendicular al cordón, promedio en el espesor | C (pie) y C″ (raíz) | 0.35 o menos |
| Garganta de cada cordón | Fuerza por mm sobre la garganta | F | 0.29 o menos |
| **Corte C**, riel y tubos, a 1.5 catetos de la punta de la chapa | Axil y flexión de la sección completa | E | 0.68 riel; 0.19 columna y transversal |

- **El 0.97 de la cruz vertical** se calculó con RISA V23, que la tenía de 80×80. En la V26 es de 50×50, como en obra, y la misma cuenta da 0.17 (`resultados/fatiga_memoria_v26.json`). Es la lectura que más interesa.
- La línea B de las chapas de la cruz horizontal y de la vertical cruza un cordón de la barra. Se lee sólo la parte libre.

## 4. Qué se muestra y no verifica nada
- Tensión pegada a los cordones y en las esquinas de los tubos.
- Flexión de las paredes y de la chapa lateral junto a la punta de cada chapa. A fatiga queda **abierta**, igual que en NS-2.
- Mapa de colores: sólo para ubicar por dónde pasa la fuerza.

## 5. Cuándo vale una lectura
Límites propios, los mismos que se aprobaron para NS-2.

| Control | Límite |
|---|---|
| Reacción del extremo fijo contra RISA | 2 % |
| Fuerzas de los cordones de cada chapa contra la fuerza de su barra | 2 % |
| Cambio entre la malla media y la fina, en usos mayores que 0.2 | 5 % |
| Si no cumple | La lectura se informa como no convergida |

## 6. Qué no entra
La llave abulonada entre columnas y el empalme del riel son de la unión central y van en su propio FEA, con contacto y pretensado. En este modelo la chapa de la llave está, pero sin carga.

## 7. Qué se hace con el resultado
1. La fuerza leída entra en la fórmula de la memoria y da un uso nuevo.
2. Se comparan memoria, FEA e IDEA StatiCa. Diferencia mayor que 10 % en un uso mayor que 0.2: se busca la causa.
3. Uso mayor que 1: se informa como «No verifica». El puente no se cambia (D-140).
