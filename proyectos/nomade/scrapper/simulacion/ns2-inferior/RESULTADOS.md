# FEA del nudo inferior NS-2: resultados

**A VERIFICAR: falta la revisión independiente.** **CONTIENE SUPUESTOS A VERIFICAR:** cordones de 6 mm en todos los contactos (el STEP no los trae). Alcance: acero elástico, sin contacto ni pretensado.

**Conclusión.** Ninguna lectura pasa de 1. Leídos como en la memoria (los cordones de cada interfaz como un grupo), los cordones de barra y los de la chapa de la diagonal con el larguero coinciden con ella. La fuerza de la columna y de la transversal baja más por las chapas y menos por su propio cordón que en la memoria. El mayor uso, 0,95 (0,97 con momentos), sale de leer cada cordón por separado, en la pared del larguero junto a la chapa de la diagonal.

El puente no se cambia (D-140): esto solo informa.

## 1. Corrida
Criterio de lectura fijado antes de correr: `LECTURA.md`. Code_Aster 17.4.22, tetraedros de 10 nodos y prismas en las barras, 48 cargas unitarias por malla. Esfuerzos: las 14 corridas de RISA V24, 16 nudos, todas las combinaciones con caso de carga de la memoria. Cada uso sale de una sola combinación.

| Malla | Nodos |
|---|---|
| Gruesa | 334 002 |
| Media | 456 638 |
| Fina | 669 962 |

## 2. Controles
| Control | Límite | Resultado |
|---|---|---|
| Reacción contra la carga unitaria | — | 0,01 % |
| Fuerza de los cordones de cada pieza contra su carga unitaria | 2 % | 0,10 % o menos |
| Reacción contra RISA | 2 % | Cumple salvo 8 de 10 864 casos de la variante Tensores (malla gruesa), de 2 a 3,5 %. Son fuerzas de 0,2 kN con error de 6 N |
| Malla media contra fina, usos mayores que 0,2 | 5 % | 1,1 % |
| Lado memoria de `comparar.py` corrido con V23 | — | Reproduce los usos de la Rev. 3 (0,61; 0,59; 0,57; 0,52…) |

## 3. Usos: memoria contra FEA (malla fina, V24)
«Por grupo»: fuerza y momento totales del FEA en los cordones de la interfaz, repartidos con el método elástico de la memoria (`verif.grupo`). «Por separado»: fuerza y momento de cada cordón, como pide `LECTURA.md` § 2.

### Resistencia, diagonales y cruces sin momento (criterio de la memoria, D-107)

| Verificación | Memoria | FEA, por grupo | FEA, cordón por separado |
|---|---|---|---|
| Pared del larguero bajo la transversal | 0,60 | 0,27 | — |
| Chapa de la cruz horizontal: sección en la punta de la barra | 0,58 | 0,53 | — |
| Metal base junto a los cordones, chapa de la diagonal con su barra | 0,57 | 0,57 | 0,86 |
| Chapa de la diagonal: sección en la punta de la barra | 0,52 | 0,42 | — |
| Pared del larguero bajo la chapa de la diagonal | 0,51 | 0,48 | — |
| Pared del larguero bajo la columna | 0,49 | 0,17 | — |
| Metal base junto a los cordones, chapa de la cruz horizontal con su barra | 0,47 | 0,47 | 0,70 |
| Metal base junto a los cordones, chapa de la diagonal con el larguero | 0,41 | 0,42 | 0,95 |
| Metal base junto a los cordones, chapa de la cruz horizontal con el larguero | 0,34 | 0,31 | 0,58 |
| Pared lateral del larguero bajo la chapa de la cruz horizontal | 0,32 | 0,25 | — |
| Cordones, chapa de la diagonal con su barra | 0,32 | 0,32 | 0,48 |
| Metal base junto a los cordones, chapa de la diagonal con la columna | 0,27 | 0,32 | 0,37 |
| Cordones, chapa de la cruz horizontal con su barra | 0,26 | 0,26 | 0,39 |
| Pared de la columna bajo la chapa de la diagonal | 0,26 | 0,33 | — |
| Metal base junto a los cordones, chapa de la cruz vertical con la transversal | 0,26 | 0,23 | 0,39 |
| Cordón de la transversal con el larguero | 0,25 | 0,12 | — |
| Cordones, chapa de la diagonal con el larguero | 0,24 | 0,24 | 0,53 |
| Pared de la transversal bajo la chapa de la cruz horizontal | 0,23 | 0,12 | — |
| Metal base junto a los cordones, chapa de la cruz horizontal con la transversal | 0,21 | 0,36 | 0,45 |
| Cordón de la columna con el larguero | 0,20 | 0,09 | — |
| Cordones, chapa de la cruz horizontal con el larguero | 0,19 | 0,17 | 0,32 |
| Cordones, chapa de la diagonal con la columna | 0,19 | 0,18 | 0,21 |
| Chapa de la cruz vertical: sección en la punta de la barra | 0,15 | 0,07 | — |
| Cordones, chapa de la cruz horizontal con la transversal | 0,15 | 0,20 | 0,25 |
| Cordones, chapa de la cruz vertical con la transversal | 0,15 | 0,13 | 0,22 |
| Metal base junto a los cordones, chapa de la cruz vertical con su barra | 0,12 | 0,13 | 0,21 |
| Pared de la transversal bajo la chapa de la cruz vertical | 0,11 | 0,15 | — |
| Metal base junto a los cordones, chapa de la cruz vertical con la columna | 0,10 | 0,20 | 0,28 |
| Borde de la chapa, chapa de la diagonal con el larguero | 0,09 | 0,10 | — |
| Pared de la columna bajo la chapa de la cruz vertical | 0,09 | 0,21 | — |
| Cordones, chapa de la cruz vertical con la columna | 0,07 | 0,11 | 0,16 |
| Cordones, chapa de la cruz vertical con su barra | 0,07 | 0,08 | 0,12 |
| Borde de la chapa, chapa de la cruz horizontal con la transversal | 0,01 | 0,12 | — |

### Resistencia, con los momentos de RISA en diagonales y cruces (control D-134)

| Verificación | Memoria | FEA, por grupo | FEA, cordón por separado |
|---|---|---|---|
| Chapa de la diagonal: sección en la punta de la barra | 0,85 | 0,49 | — |
| Pared del larguero bajo la transversal | 0,60 | 0,26 | — |
| Metal base junto a los cordones, chapa de la diagonal con su barra | 0,58 | 0,58 | 0,89 |
| Chapa de la cruz horizontal: sección en la punta de la barra | 0,57 | 0,49 | — |
| Metal base junto a los cordones, chapa de la cruz vertical con la transversal | 0,54 | 0,17 | 0,30 |
| Metal base junto a los cordones, chapa de la diagonal con el larguero | 0,53 | 0,48 | 0,97 |
| Pared del larguero bajo la chapa de la diagonal | 0,51 | 0,47 | — |
| Pared del larguero bajo la columna | 0,49 | 0,16 | — |
| Metal base junto a los cordones, chapa de la cruz horizontal con su barra | 0,47 | 0,48 | 0,73 |
| Chapa de la cruz vertical: sección en la punta de la barra | 0,38 | 0,09 | — |
| Metal base junto a los cordones, chapa de la cruz horizontal con el larguero | 0,34 | 0,30 | 0,57 |
| Cordones, chapa de la diagonal con su barra | 0,32 | 0,33 | 0,50 |
| Pared lateral del larguero bajo la chapa de la cruz horizontal | 0,32 | 0,24 | — |
| Cordones, chapa de la cruz vertical con la transversal | 0,30 | 0,09 | 0,17 |
| Cordones, chapa de la diagonal con el larguero | 0,30 | 0,27 | 0,55 |
| Metal base junto a los cordones, chapa de la diagonal con la columna | 0,27 | 0,33 | 0,40 |
| Cordones, chapa de la cruz horizontal con su barra | 0,27 | 0,27 | 0,41 |
| Pared de la columna bajo la chapa de la diagonal | 0,26 | 0,35 | — |
| Cordón de la transversal con el larguero | 0,25 | 0,12 | — |
| Pared de la transversal bajo la chapa de la cruz horizontal | 0,23 | 0,14 | — |
| Metal base junto a los cordones, chapa de la cruz horizontal con la transversal | 0,21 | 0,38 | 0,45 |
| Cordón de la columna con el larguero | 0,20 | 0,09 | — |
| Cordones, chapa de la diagonal con la columna | 0,19 | 0,19 | 0,23 |
| Cordones, chapa de la cruz horizontal con el larguero | 0,19 | 0,17 | 0,32 |
| Cordones, chapa de la cruz horizontal con la transversal | 0,15 | 0,21 | 0,25 |
| Metal base junto a los cordones, chapa de la cruz vertical con su barra | 0,13 | 0,14 | 0,26 |
| Pared de la transversal bajo la chapa de la cruz vertical | 0,11 | 0,13 | — |
| Metal base junto a los cordones, chapa de la cruz vertical con la columna | 0,10 | 0,27 | 0,33 |
| Pared de la columna bajo la chapa de la cruz vertical | 0,09 | 0,19 | — |
| Cordones, chapa de la cruz vertical con su barra | 0,07 | 0,08 | 0,14 |
| Cordones, chapa de la cruz vertical con la columna | 0,07 | 0,15 | 0,19 |
| Borde de la chapa, chapa de la cruz horizontal con la transversal | 0,01 | 0,12 | — |

### Fatiga (AISC 360-22, Apéndice 3)

| Lectura | Categoría | Sin momentos | Con momentos |
|---|---|---|---|
| Chapa de la diagonal: Corte A, punta de la barra | E | 0,32 | 0,58 |
| Chapa de la diagonal: corte B junto al cordón con el larguero, con la flexión de la chapa | C″ | 0,18 | 0,55 |
| Chapa de la diagonal: garganta del cordón con el larguero, cordón por separado | F | 0,54 | 0,53 |
| Chapa de la diagonal: corte B junto al cordón con el larguero, con la flexión de la chapa | C | 0,17 | 0,51 |
| Chapa de la diagonal: garganta del cordón con su barra, cordón por separado | F | 0,48 | 0,49 |
| Chapa de la cruz horizontal: garganta del cordón con su barra, cordón por separado | F | 0,32 | 0,34 |
| Chapa de la diagonal: garganta del cordón con su barra, por grupo | F | 0,32 | 0,33 |
| Chapa de la diagonal: corte B junto al cordón con la columna, con la flexión de la chapa | C″ | 0,11 | 0,30 |
| Chapa de la cruz horizontal: garganta del cordón con el larguero, cordón por separado | F | 0,30 | 0,29 |
| Chapa de la cruz horizontal: Corte A, punta de la barra | E | 0,27 | 0,28 |
| Chapa de la diagonal: corte B junto al cordón con la columna, con la flexión de la chapa | C | 0,11 | 0,28 |
| Chapa de la diagonal: garganta del cordón con el larguero, por grupo | F | 0,24 | 0,24 |
| Chapa de la cruz vertical: corte B junto al cordón con la transversal, con la flexión de la chapa | C″ | 0,19 | 0,23 |
| Chapa de la cruz horizontal: garganta del cordón con su barra, por grupo | F | 0,21 | 0,22 |
| Chapa de la cruz vertical: corte B junto al cordón con la transversal, con la flexión de la chapa | C | 0,18 | 0,22 |
| Chapa de la cruz vertical: garganta del cordón con la transversal, cordón por separado | F | 0,23 | 0,22 |
| Chapa de la diagonal: garganta del cordón con la columna, cordón por separado | F | 0,20 | 0,21 |
| Chapa de la cruz horizontal: garganta del cordón con la transversal, cordón por separado | F | 0,20 | 0,20 |
| Chapa de la diagonal: garganta del cordón con la columna, por grupo | F | 0,17 | 0,18 |
| Chapa de la cruz vertical: garganta del cordón con la transversal, por grupo | F | 0,13 | 0,17 |
| Chapa de la cruz vertical: garganta del cordón con su barra, cordón por separado | F | 0,15 | 0,17 |
| Chapa de la cruz horizontal: garganta del cordón con la transversal, por grupo | F | 0,16 | 0,16 |
| Chapa de la cruz vertical: garganta del cordón con la columna, cordón por separado | F | 0,16 | 0,16 |
| Chapa de la cruz horizontal: garganta del cordón con el larguero, por grupo | F | 0,15 | 0,15 |

## 4. Contra IDEA StatiCa
Los mismos 57 casos V23 del modelo «Nudo 1». IDEA da el elemento más cargado del cordón, en plástico; no es una fuerza media. Por eso no se espera el mismo número.

| Cordones | Memoria | FEA, grupo | FEA, por separado | IDEA |
|---|---|---|---|---|
| Chapa de la diagonal con su barra | 0,32 | 0,32 | 0,49 | 0,62 |
| Chapa de la cruz horizontal con su barra | 0,26 | 0,26 | 0,40 | 0,60 |
| Chapa de la cruz vertical con su barra | 0,07 | 0,07 | 0,11 | 0,20 |
| Chapa de la diagonal con larguero | 0,24 | 0,24 | 0,53 | 0,49 |
| Chapa de la diagonal con columna | 0,19 | 0,18 | 0,21 | 0,32 |
| Chapa de la cruz horizontal con larguero | 0,19 | 0,18 | 0,33 | 0,47 |
| Chapa de la cruz horizontal con transversal | 0,15 | 0,20 | 0,25 | 0,28 |
| Chapa de la cruz vertical con transversal | 0,14 | 0,11 | 0,20 | 0,15 |
| Chapa de la cruz vertical con columna | 0,07 | 0,11 | 0,15 | 0,23 |
| Columna con larguero | 0,20 | 0,09 | 0,09 | 0,45 |
| Transversal con larguero | 0,24 | 0,12 | 0,12 | 0,43 |

IDEA da más que la memoria en todos los cordones. En los de la columna y la transversal con el larguero, IDEA da 0,45 y 0,43, y el FEA 0,09 y 0,12: **sin explicar**. Una causa posible es que ahí el valor de IDEA sea el pico de una esquina.

## 5. Diferencias de más de 10 % y su causa
1. **Pared del larguero bajo la transversal y la columna, y sus cordones: el FEA da menos.** La memoria manda al cordón propio más fuerza que la que le llega. Caso N379, RUEDA IZQ - CENTRO DERECHO, LC 13: de 46,6 kN de la transversal, su cordón lleva 16,7 kN; el resto va por las chapas de la cruz horizontal.
2. **Chapa de la cruz horizontal con la transversal: el FEA da más (0,36 contra 0,21 en el metal base).** Mismo caso: la chapa entrega 16,2 kN normales a la transversal (12,8 en la memoria) y un momento en su plano de 0,2 kN·m. El método de fuerza uniforme de la memoria toma ese momento como nulo.
3. **Chapas en la punta de la barra: el FEA da menos (0,42 contra 0,52).** En la diagonal pasan por el corte 73,3 de los 91,1 kN. El resto ya entró a los cordones de borde antes del corte.
4. **Cordón por separado contra grupo.** Los dos cordones de una chapa se hacen una fuerza igual y contraria a través de su espesor. Junto al larguero, en la punta más cargada: 422 N/mm hacia un lado y 422 hacia el otro, contra 141 N/mm normales (malla gruesa). Se anula al sumar los dos. Interpretación, sin comprobar: es la flexión de la pared del tubo, que tiende a abrir los cordones. AISC 360-22 J2.4 verifica la resultante del grupo; esa fuerza interna no está en la memoria.

Las demás diferencias (paredes laterales, columna, cruz vertical) siguen el mismo reparto por las chapas; no se siguió cada una por separado.

## 6. Abierto
- Revisión independiente.
- Si la fuerza interna entre los dos cordones debe contarse en la verificación: decide el responsable.
- Diferencia con IDEA en los cordones de la columna y la transversal.
- Flexión de la pared del tubo junto a la punta de la chapa (`LECTURA.md` § 4).

## 7. Cómo se repite
`correr.sh` (LaurusFede), `equilibrio.py`, `comparar.py` por malla, `informe.py`, `contra_idea.py`; `detalle.py` abre un caso.
