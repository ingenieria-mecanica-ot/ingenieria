# FEA del nudo inferior NS-2: resultados

**A VERIFICAR:** tuvo una revisión independiente que rehízo los casos que gobiernan y coincide; las correcciones que pidió están hechas y sin segunda revisión. **CONTIENE SUPUESTOS A VERIFICAR:** cordones de 6 mm en todos los contactos (el STEP no los trae). Alcance: acero elástico, sin contacto ni pretensado.

**Conclusión.** Ninguna lectura pasa de 1, con o sin momentos en las diagonales.
- **Leídos como en la memoria** (los cordones de cada interfaz como un grupo), los cordones de las barras y los de la chapa de la diagonal con el larguero coinciden con ella.
- **El mayor uso es 0,95 (0,97 con momentos).** Sale de leer cada cordón por separado: es el metal base de la chapa de la diagonal (6,35 mm), en su borde contra el larguero. En la pared del larguero, ahí, el uso es 0,59 (0,61).
- **La columna llega al larguero con un corte de 23 kN que la memoria no verifica.** Uso 0,26 en su cordón y 0,60 en la pared de la columna: verifica (§ 5).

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
| Reacción contra RISA | 2 % | Cumple salvo 13 casos (8 de Tensores y 5 de Pistón, sobre unos 10 900 por variante), de 2 a 3,6 %. Son fuerzas de 0,2 kN con error de 5 a 7 N |
| Malla media contra fina, usos mayores que 0,2 | 5 % | 1,1 % |
| Lado memoria de `comparar.py` corrido con V23 | — | Reproduce los usos de la Rev. 3 (0,61; 0,59; 0,57; 0,52…) |

## 3. Usos: memoria contra FEA (malla fina, V24)
«Por grupo»: fuerza y momento totales del FEA en los cordones de la interfaz, repartidos con el método elástico de la memoria (`verif.grupo`). «Por separado»: fuerza y momento de cada cordón, como pide `LECTURA.md` § 2. **La lectura por grupo no estaba en ese criterio:** se agregó después de ver la primera corrida, para comparar con la misma cuenta de la memoria. Se informan las dos.

En las filas «Cordones», la memoria toma el mayor entre el pico y 1,25 veces la media (factor de ductilidad); el FEA no aplica ese factor.

### Resistencia, diagonales y cruces sin momento (criterio de la memoria, D-107)

| Verificación | Memoria | FEA, por grupo | FEA, cordón por separado |
|---|---|---|---|
| Pared del larguero bajo la transversal | 0,60 | 0,27 | — |
| Chapa de la cruz horizontal: sección en la punta de la barra | 0,58 | 0,53 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con su barra | 0,57 | 0,57 | 0,86 |
| Chapa de la diagonal: sección en la punta de la barra | 0,52 | 0,42 | — |
| Pared del larguero bajo la chapa de la diagonal | 0,51 | 0,48 | — |
| Pared del larguero bajo la columna | 0,49 | 0,17 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con su barra | 0,47 | 0,47 | 0,70 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con el larguero | 0,41 | 0,42 | 0,95 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con el larguero | 0,34 | 0,31 | 0,58 |
| Pared lateral del larguero bajo la chapa de la cruz horizontal | 0,32 | 0,25 | — |
| Cordones, chapa de la diagonal con su barra | 0,32 | 0,32 | 0,48 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con la columna | 0,27 | 0,32 | 0,37 |
| Cordones, chapa de la cruz horizontal con su barra | 0,26 | 0,26 | 0,39 |
| Pared de la columna bajo la chapa de la diagonal | 0,26 | 0,33 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con la transversal | 0,26 | 0,23 | 0,39 |
| Cordón de la transversal con el larguero | 0,25 | 0,12 | — |
| Cordones, chapa de la diagonal con el larguero | 0,24 | 0,24 | 0,53 |
| Pared de la transversal bajo la chapa de la cruz horizontal | 0,23 | 0,12 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con la transversal | 0,21 | 0,36 | 0,45 |
| Cordón de la columna con el larguero | 0,20 | 0,09 | — |
| Cordones, chapa de la cruz horizontal con el larguero | 0,19 | 0,17 | 0,32 |
| Cordones, chapa de la diagonal con la columna | 0,19 | 0,18 | 0,21 |
| Chapa de la cruz vertical: sección en la punta de la barra | 0,15 | 0,07 | — |
| Cordones, chapa de la cruz horizontal con la transversal | 0,15 | 0,20 | 0,25 |
| Cordones, chapa de la cruz vertical con la transversal | 0,15 | 0,13 | 0,22 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con su barra | 0,12 | 0,13 | 0,21 |
| Pared de la transversal bajo la chapa de la cruz vertical | 0,11 | 0,15 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con la columna | 0,10 | 0,20 | 0,28 |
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
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con su barra | 0,58 | 0,58 | 0,89 |
| Chapa de la cruz horizontal: sección en la punta de la barra | 0,57 | 0,49 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con la transversal | 0,54 | 0,17 | 0,30 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con el larguero | 0,53 | 0,48 | 0,97 |
| Pared del larguero bajo la chapa de la diagonal | 0,51 | 0,47 | — |
| Pared del larguero bajo la columna | 0,49 | 0,16 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con su barra | 0,47 | 0,48 | 0,73 |
| Chapa de la cruz vertical: sección en la punta de la barra | 0,38 | 0,09 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con el larguero | 0,34 | 0,30 | 0,57 |
| Cordones, chapa de la diagonal con su barra | 0,32 | 0,33 | 0,50 |
| Pared lateral del larguero bajo la chapa de la cruz horizontal | 0,32 | 0,24 | — |
| Cordones, chapa de la cruz vertical con la transversal | 0,30 | 0,09 | 0,17 |
| Cordones, chapa de la diagonal con el larguero | 0,30 | 0,27 | 0,55 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con la columna | 0,27 | 0,33 | 0,40 |
| Cordones, chapa de la cruz horizontal con su barra | 0,27 | 0,27 | 0,41 |
| Pared de la columna bajo la chapa de la diagonal | 0,26 | 0,35 | — |
| Cordón de la transversal con el larguero | 0,25 | 0,12 | — |
| Pared de la transversal bajo la chapa de la cruz horizontal | 0,23 | 0,14 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con la transversal | 0,21 | 0,38 | 0,45 |
| Cordón de la columna con el larguero | 0,20 | 0,09 | — |
| Cordones, chapa de la diagonal con la columna | 0,19 | 0,19 | 0,23 |
| Cordones, chapa de la cruz horizontal con el larguero | 0,19 | 0,17 | 0,32 |
| Cordones, chapa de la cruz horizontal con la transversal | 0,15 | 0,21 | 0,25 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con su barra | 0,13 | 0,14 | 0,26 |
| Pared de la transversal bajo la chapa de la cruz vertical | 0,11 | 0,13 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con la columna | 0,10 | 0,27 | 0,33 |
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

### Fatiga contra la memoria, mismos esfuerzos V24
Memoria: `fatiga_nudos.py` corrido con V24 (`resultados/fatiga_memoria_v24.json`). FEA de cordones, por grupo.

| Punto | Categoría | Memoria, sin / con momentos | FEA, sin / con momentos |
|---|---|---|---|
| Chapa de la diagonal, punta de la barra | E | 0,43 / **1,09** | 0,32 / 0,58 |
| Chapa de la cruz horizontal, punta de la barra | E | 0,44 / 0,49 | 0,27 / 0,28 |
| Chapa de la cruz vertical, punta de la barra | E | 0,23 / 0,81 | 0,07 / 0,12 |
| Chapa de la cruz vertical, borde contra la transversal | C″ | 0,18 / 0,95 | 0,19 / 0,23 |
| Chapa de la diagonal, borde contra el larguero | C″ | 0,11 / 0,46 | 0,18 / 0,55 |
| Cordones de la diagonal con su chapa | F | 0,32 / 0,32 | 0,32 / 0,33 |
| Cordones de esa chapa con el larguero | F | 0,23 / 0,24 | 0,24 / 0,24 |
| Cordones de la cruz horizontal con su chapa | F | 0,21 / 0,22 | 0,21 / 0,22 |

- Con los momentos de RISA, la fórmula de la memoria no verifica en la chapa de la diagonal (1,09). El FEA da 0,58: sirve para el control abierto D-134, en este nudo.
- El corte C (tubos) no se lee del FEA: su fuerza la fija RISA y vale lo de la memoria (larguero 0,29; columna 0,30).
- El corte de la columna suma 0,25 en su cordón (F, 27 MPa).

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

IDEA da más que la memoria en todos los cordones. En los de la columna y la transversal con el larguero, IDEA da 0,45 y 0,43, y el FEA 0,09 y 0,12.
- **Columna:** explicado en parte. El 0,09 no cuenta el corte (§ 5.1); con él, el FEA llega a 0,26.
- **Transversal: sin explicar.** Su corte es chico (2,6 kN).

## 5. Diferencias con la memoria
### 5.1. Corte en la base de la columna: falta en la memoria
Las dos chapas de las diagonales empujan la columna para el mismo lado, a lo largo del larguero. La memoria reparte esa fuerza a la columna (22,8 kN en N18, IZQUIERDA-CENTRO, LC 8), pero el cordón de la columna con el larguero se verifica sólo a axil y momento. El FEA la confirma: 23,1 kN, contra 1,5 kN de axil. `corte_anillos.py`, malla fina, todas las corridas:

| Pieza | Fórmula | Uso |
|---|---|---|
| Cordón, corte sólo por los dos lados paralelos (acota) | AISC 360-22 J2.4 | 0,26 |
| Pared de la columna 50×50×4,75, corte | AISC 360-22 G4, h = H − 3t | 0,60 |
| Cordón, fatiga | Apéndice 3, categoría F | 0,25 |

En la transversal el corte llega a 5,4 kN y el uso a 0,06. **Verifica.** Es un agregado para la memoria de NS-2; en los demás nudos con diagonales a los dos lados hay que mirar lo mismo.

### 5.2. Causas comprobadas
1. **Pared del larguero bajo la transversal y la columna, y sus cordones: el FEA da menos.** N379, RUEDA IZQ - CENTRO DERECHO, LC 13: de 46,6 kN de la transversal, su cordón lleva 16,7; las dos chapas de la cruz horizontal, 31,6 (la cruz vertical descuenta 1,7).
2. **Chapa de la cruz horizontal con la transversal: el FEA da más (0,36 contra 0,21 en el metal base).** Mismo caso: aparece un momento en el plano de la chapa de 0,24 kN·m, que el método de fuerza uniforme toma como nulo. Sin él, el uso sería 0,21. La fuerza a lo largo de la transversal es de 16,2 kN (12,8 en la memoria) y la normal a ella, 4,2 (10,2 en la memoria); por eso su pared baja de 0,23 a 0,12.
3. **Chapas en la punta de la barra: el FEA da menos.** En la diagonal pasan por el corte 73,3 de los 91,1 kN. El resto entra a los cordones de borde antes del corte o rodea la franja leída por la chapa, que sigue 40 mm más allá; la proporción no se separó. Con momentos, además, el corte lee 0,04 kN·m fuera del plano contra 0,12 de la memoria.
4. **Cordón por separado contra grupo.** Los dos cordones de una chapa se hacen una fuerza igual y contraria a través de su espesor. Junto al larguero, en la punta más cargada: 416 N/mm hacia cada lado, contra 141 N/mm normales. Se anula al sumar los dos. La causa física no está comprobada.

### 5.3. Diferencias de más de 10 % sin causa comprobada
Memoria / FEA por grupo. Sin momentos: metal base de la chapa de la diagonal con la columna 0,27 / 0,32; pared de la columna bajo esa chapa 0,26 / 0,33 y bajo la de la cruz vertical 0,09 / 0,21; pared lateral del larguero 0,32 / 0,25; metal base de la cruz vertical con la transversal 0,26 / 0,23 y con la columna 0,10 / 0,20. Con momentos: metal base de la cruz vertical con la transversal 0,54 / 0,17; sección de esa chapa 0,38 / 0,09.

## 6. Abierto
- Segunda revisión, sobre las correcciones.
- Causas de § 5.3.
- Si la fuerza interna entre los dos cordones debe contarse en la verificación: decide el responsable.
- Diferencia con IDEA en el cordón de la transversal.
- Flexión de la pared del larguero junto a la punta de la chapa de la diagonal (`LECTURA.md` § 4). N18, IZQUIERDA-CENTRO, LC 8, a 195 mm del centro: la tensión elástica transversal pasa los 220 MPa hasta unos 11 mm del pie del cordón (300 MPa a 5 mm, ×ν; 200 MPa sin ν), con signo contrario en la cara interior. Coincide en las tres mallas, así que no es un pico numérico. A resistencia, la pared se verifica en plástico por norma (0,48). A fatiga no está verificada.

## 7. Cómo se repite
Imágenes: `estados_post.py`, `post_campos.py` (LaurusFede) y `post_imagenes.py`; están en `imagenes/`.
`correr.sh` (LaurusFede), `equilibrio.py`, `comparar.py` por malla, `corte_anillos.py`, `informe.py`, `contra_idea.py`; `detalle.py` abre un caso.

## Observaciones de la segunda lectura independiente (25 dic)

- La razón de tamaño entre mallas aprobada es cerca de 1,41. Se usó 1,32 y 1,36 en los cordones, y 1,25 y 1,14 en el resto. El cambio de 1,1 % entre media y fina prueba menos de lo que indica.
- Falta la extrapolación al valor límite que pide `../CRITERIOS.md` §2.
- Falta medir el área pegada de cada cordón (`herramientas/simulacion/guias/uniones.md`).
- Sesgo mayor que 0,7: 13,5 % de los tetraedros de los cordones y 7,2 % del resto.
- El volumen de las chapas difiere del STEP entre 0,991 y 1,005, sin causa escrita.
