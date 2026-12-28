# FEA del nudo inferior NS-2: resultados

**A VERIFICAR.** Cordones según D-146: cateto igual al espesor de la pieza más delgada, 6.35 mm entre piezas de 6.35 y 4.75 mm donde llega un tubo de 4.75. Alcance: acero elástico, sin contacto ni pretensado. Revisión independiente hecha el 28 dic; lo que marcó está corregido.

**Conclusión, sólo a resistencia.** Ninguna lectura pasa de 1, con o sin momentos en las diagonales. Las lecturas de fatiga hechas tampoco (0.57 o menos), pero **la fatiga de la pared del larguero junto a la chapa de la diagonal no está verificada** (§ 6): el nudo no se puede dar por cerrado a fatiga.
- **El mayor uso es 0.63: pared superior del larguero bajo la chapa de la diagonal,** con su fuerza y su momento. La memoria la verifica sólo con la fuerza (0.51); con el momento daría 0.61.
- **En los cordones y su metal base, con los dos cordones de cada chapa juntos (D-147), el mayor es 0.57:** chapa de la diagonal con su barra. La memoria da lo mismo.
- **Leído cordón por cordón, el mayor es 0.96** (0.98 con momentos), en el metal base de la chapa de la diagonal contra el larguero. Se informa sólo como dato.
- **La columna llega al larguero con un corte de 22 kN que la memoria no verifica.** Uso 0.31 en su cordón y 0.57 en la pared de la columna: verifica (§ 5.1).

El puente no se cambia (D-140): esto solo informa.

**Con las corridas vigentes, RISA V26 (D-154), la conclusión no cambia.** Las tablas de abajo son con V24. La misma cuenta con las 14 corridas V26 (`resultados/cmp_c_v26.json`, malla fina) da, sin momentos en las diagonales:

| | V24 | V26 |
|---|---|---|
| Mayor uso: pared del larguero bajo la chapa de la diagonal, con el momento | 0.63 | 0.62 |
| Ídem, con las fuerzas de la memoria | 0.61 | 0.60 |
| Mayor uso de fatiga leído, cordón por separado | 0.51 | 0.51 |

De los usos mayores que 0.2, el FEA sube como máximo 0.01 y baja como máximo 0.024.

## 1. Corrida
Criterio de lectura fijado antes de correr: `LECTURA.md`. Code_Aster 17.4.22, tetraedros de 10 nodos y prismas en las barras, 48 cargas unitarias por malla. Esfuerzos: las 14 corridas de RISA V24, 16 nudos, todas las combinaciones con caso de carga de la memoria. Cada uso sale de una sola combinación.

| Malla | Nodos |
|---|---|
| Gruesa: 4.4 mm en los cordones y 16 mm lejos | 259 949 |
| Media: 3.1 y 11.3 mm | 399 555 |
| Fina: 2.2 y 8 mm | 732 068 |

El tamaño baja 1.41 veces entre una malla y la siguiente.

## 2. Controles
| Control | Límite | Resultado |
|---|---|---|
| Reacción contra la carga unitaria | — | 0.01 % |
| Fuerza de los cordones de cada pieza contra su carga unitaria | 2 % | 0.07 % o menos |
| Reacción contra RISA | 2 % | Cumple salvo 12 casos (8 de Tensores y 4 de Pistón, sobre unos 10 900 por variante), de 2 a 3.5 %. Son fuerzas de 0.2 kN con error de 5 a 7 N. La reacción depende del equilibrio, no de la malla ni del cateto |
| Malla media contra fina, usos mayores que 0.2 | 5 % | 0.1 % en el mayor uso de resistencia (pared con el momento, 0.633); 1.0 % en el peor de resistencia (cordones de la chapa de la cruz horizontal con la transversal); 3.2 % en el peor de fatiga con momentos (0.223 a 0.230) |
| Extrapolación al tamaño cero | — | No se puede ajustar el orden. El mayor uso (pared con el momento, 0.633) y el mayor por grupo en cordones (0.571) no cambian al refinar. El mayor por separado da 0.967, 0.966 y 0.957: el cambio crece al refinar, así que ese valor no está convergido; con orden 1 iría a 0.94, sólo indicativo |
| Superposiciones y uniones repetidas | 0 | 0 caras con más de dos elementos; volumen encerrado igual a la suma de elementos |
| Área pegada de cada cordón | Igual en las tres mallas | Cumple (lista en la salida de `mesh.py`) |
| Forma: jacobiano, colapso, estiramiento y diedros en los cordones de la malla fina | Límites de `../CRITERIOS.md` | Cumple |
| Forma: sesgo volumétrico hasta 0.7, malla fina | 0.7 | **No cumple el 8.2 % de los elementos; en los cordones, el 12.1 %.** El uso no cambia al refinar, así que no altera la conclusión |
| Volumen de las chapas contra el STEP | 1.000 | 0.991 a 1.005, sin causa escrita |
| Lado memoria de `comparar.py` corrido con V23 | — | Reproduce los usos de la Rev. 3 (0.61; 0.59; 0.57; 0.52…) |

## 3. Usos: memoria contra FEA (malla fina, V24)
«Por grupo»: fuerza y momento totales del FEA en los cordones de la interfaz, repartidos con el método elástico de la memoria (`verif.grupo`). «Por separado»: fuerza y momento de cada cordón, como pide `LECTURA.md` § 2. **La lectura por grupo no estaba en ese criterio:** se agregó después de ver la primera corrida, para comparar con la misma cuenta de la memoria. Se informan las dos.

En las filas «Cordones», la memoria toma el mayor entre el pico y 1.25 veces la media (factor de ductilidad); el FEA no aplica ese factor.

Las filas «con el momento» suman la fuerza sobre su resistencia y el momento en el plano de la chapa sobre la suya (D-153). La resistencia a momento es la ec. 9-32 del Manual AISC 15.ª, parte 9 (pared de tubo rectangular con los bordes empotrados, φ = 1.00), a la que remite la AISC 360-22 en K2.3 y J10.10. La suma lineal es la ec. K3-20 de la AISC Design Guide 24, escrita para tubo contra tubo: **aplicarla a una chapa es una analogía.** No incluye el corte a lo largo de la cara ni la acción simultánea de las chapas vecinas. La memoria no hace esta verificación: toma el momento como nulo en la cara de la columna y en la de la transversal bajo la cruz horizontal (método de fuerza uniforme); bajo la cruz vertical sí lo tiene.

### Resistencia, diagonales y cruces sin momento (criterio de la memoria, D-107)

| Verificación | Memoria | FEA, por grupo | FEA, cordón por separado |
|---|---|---|---|
| Pared del larguero bajo la chapa de la diagonal, con el momento | 0.61 | 0.63 | — |
| Pared lateral del larguero bajo la chapa de la cruz horizontal, con el momento | 0.45 | 0.32 | — |
| Pared del larguero bajo la transversal | 0.60 | 0.28 | — |
| Chapa de la cruz horizontal: sección en la punta de la barra | 0.58 | 0.54 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con su barra | 0.57 | 0.57 | 0.86 |
| Chapa de la diagonal: sección en la punta de la barra | 0.52 | 0.42 | — |
| Pared del larguero bajo la chapa de la diagonal | 0.51 | 0.48 | — |
| Pared del larguero bajo la columna | 0.49 | 0.17 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con su barra | 0.47 | 0.47 | 0.70 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con el larguero | 0.41 | 0.43 | 0.96 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con el larguero | 0.34 | 0.32 | 0.58 |
| Cordones, chapa de la cruz horizontal con su barra | 0.33 | 0.33 | 0.50 |
| Pared lateral del larguero bajo la chapa de la cruz horizontal | 0.32 | 0.25 | — |
| Cordones, chapa de la diagonal con su barra | 0.30 | 0.30 | 0.46 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con la columna | 0.27 | 0.31 | 0.37 |
| Pared de la columna bajo la chapa de la diagonal | 0.26 | 0.31 | — |
| Pared de la columna bajo la chapa de la diagonal, con el momento | 0.26 | 0.36 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con la transversal | 0.26 | 0.24 | 0.39 |
| Cordón de la columna con el larguero | 0.25 | 0.11 | — |
| Cordones, chapa de la diagonal con la columna | 0.24 | 0.22 | 0.26 |
| Cordón de la transversal con el larguero | 0.23 | 0.12 | — |
| Pared de la transversal bajo la chapa de la cruz horizontal | 0.23 | 0.13 | — |
| Pared de la transversal bajo la chapa de la cruz horizontal, con el momento | 0.23 | 0.24 | — |
| Cordones, chapa de la diagonal con el larguero | 0.23 | 0.23 | 0.51 |
| Pared de la transversal bajo la chapa de la cruz vertical, con el momento | 0.15 | 0.15 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con la transversal | 0.21 | 0.38 | 0.46 |
| Cordones, chapa de la cruz horizontal con el larguero | 0.18 | 0.17 | 0.31 |
| Chapa de la cruz vertical: sección en la punta de la barra | 0.15 | 0.08 | — |
| Cordones, chapa de la cruz horizontal con la transversal | 0.14 | 0.20 | 0.24 |
| Cordones, chapa de la cruz vertical con la transversal | 0.14 | 0.13 | 0.21 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con su barra | 0.12 | 0.13 | 0.20 |
| Pared de la transversal bajo la chapa de la cruz vertical | 0.11 | 0.14 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con la columna | 0.10 | 0.20 | 0.27 |
| Cordones, chapa de la cruz vertical con la columna | 0.09 | 0.14 | 0.19 |
| Borde de la chapa, chapa de la diagonal con el larguero | 0.09 | 0.10 | — |
| Pared de la columna bajo la chapa de la cruz vertical | 0.09 | 0.20 | — |
| Pared de la columna bajo la chapa de la cruz vertical, con el momento | 0.09 | 0.26 | — |
| Cordones, chapa de la cruz vertical con su barra | 0.09 | 0.09 | 0.14 |
| Borde de la chapa, chapa de la cruz horizontal con la transversal | 0.01 | 0.12 | — |

### Resistencia, con los momentos de RISA en diagonales y cruces (control D-134)

| Verificación | Memoria | FEA, por grupo | FEA, cordón por separado |
|---|---|---|---|
| Chapa de la diagonal: sección en la punta de la barra | 0.85 | 0.48 | — |
| Pared del larguero bajo la chapa de la diagonal, con el momento | 0.61 | 0.61 | — |
| Pared del larguero bajo la transversal | 0.60 | 0.26 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con su barra | 0.58 | 0.58 | 0.90 |
| Chapa de la cruz horizontal: sección en la punta de la barra | 0.57 | 0.50 | — |
| Pared lateral del larguero bajo la chapa de la cruz horizontal, con el momento | 0.43 | 0.31 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con la transversal | 0.54 | 0.18 | 0.31 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con el larguero | 0.53 | 0.49 | 0.98 |
| Pared del larguero bajo la chapa de la diagonal | 0.51 | 0.47 | — |
| Pared del larguero bajo la columna | 0.49 | 0.16 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con su barra | 0.47 | 0.48 | 0.72 |
| Chapa de la cruz vertical: sección en la punta de la barra | 0.38 | 0.11 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con el larguero | 0.34 | 0.30 | 0.58 |
| Cordones, chapa de la cruz horizontal con su barra | 0.34 | 0.34 | 0.51 |
| Pared lateral del larguero bajo la chapa de la cruz horizontal | 0.32 | 0.25 | — |
| Cordones, chapa de la diagonal con su barra | 0.31 | 0.31 | 0.48 |
| Cordones, chapa de la cruz vertical con la transversal | 0.29 | 0.10 | 0.16 |
| Cordones, chapa de la diagonal con el larguero | 0.28 | 0.26 | 0.52 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con la columna | 0.27 | 0.32 | 0.41 |
| Pared de la columna bajo la chapa de la diagonal | 0.26 | 0.33 | — |
| Pared de la columna bajo la chapa de la diagonal, con el momento | 0.26 | 0.38 | — |
| Cordón de la columna con el larguero | 0.25 | 0.11 | — |
| Pared de la transversal bajo la chapa de la cruz vertical, con el momento | 0.16 | 0.13 | — |
| Cordones, chapa de la diagonal con la columna | 0.24 | 0.23 | 0.29 |
| Cordón de la transversal con el larguero | 0.23 | 0.11 | — |
| Pared de la transversal bajo la chapa de la cruz horizontal | 0.23 | 0.14 | — |
| Pared de la transversal bajo la chapa de la cruz horizontal, con el momento | 0.23 | 0.25 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con la transversal | 0.21 | 0.40 | 0.46 |
| Cordones, chapa de la cruz horizontal con el larguero | 0.18 | 0.16 | 0.31 |
| Cordones, chapa de la cruz horizontal con la transversal | 0.14 | 0.21 | 0.24 |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con su barra | 0.13 | 0.14 | 0.24 |
| Pared de la transversal bajo la chapa de la cruz vertical | 0.11 | 0.12 | — |
| Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con la columna | 0.10 | 0.26 | 0.32 |
| Cordones, chapa de la cruz vertical con su barra | 0.09 | 0.10 | 0.17 |
| Cordones, chapa de la cruz vertical con la columna | 0.09 | 0.19 | 0.22 |
| Pared de la columna bajo la chapa de la cruz vertical | 0.09 | 0.18 | — |
| Pared de la columna bajo la chapa de la cruz vertical, con el momento | 0.09 | 0.27 | — |
| Borde de la chapa, chapa de la cruz horizontal con la transversal | 0.01 | 0.12 | — |

### Fatiga (AISC 360-22, Apéndice 3)

| Lectura | Categoría | Sin momentos | Con momentos |
|---|---|---|---|
| Chapa de la diagonal: Corte A, punta de la barra | E | 0.32 | 0.57 |
| Chapa de la diagonal: corte B junto al cordón con el larguero, con la flexión de la chapa | C″ | 0.18 | 0.53 |
| Chapa de la diagonal: corte B junto al cordón con el larguero, con la flexión de la chapa | C | 0.17 | 0.52 |
| Chapa de la diagonal: garganta del cordón con el larguero, cordón por separado | F | 0.51 | 0.51 |
| Chapa de la diagonal: garganta del cordón con su barra, cordón por separado | F | 0.45 | 0.47 |
| Chapa de la cruz horizontal: garganta del cordón con su barra, cordón por separado | F | 0.40 | 0.42 |
| Chapa de la diagonal: corte B junto al cordón con la columna, con la flexión de la chapa | C″ | 0.13 | 0.36 |
| Chapa de la diagonal: garganta del cordón con su barra, por grupo | F | 0.30 | 0.31 |
| Chapa de la cruz horizontal: Corte A, punta de la barra | E | 0.27 | 0.29 |
| Chapa de la cruz horizontal: garganta del cordón con su barra, por grupo | F | 0.27 | 0.28 |
| Chapa de la diagonal: corte B junto al cordón con la columna, con la flexión de la chapa | C | 0.10 | 0.27 |
| Chapa de la cruz horizontal: garganta del cordón con el larguero, cordón por separado | F | 0.28 | 0.27 |
| Chapa de la cruz vertical: corte B junto al cordón con la columna, con la flexión de la chapa | C″ | 0.15 | 0.27 |
| Chapa de la diagonal: garganta del cordón con la columna, cordón por separado | F | 0.26 | 0.27 |
| Chapa de la diagonal: garganta del cordón con el larguero, por grupo | F | 0.23 | 0.24 |
| Chapa de la cruz vertical: corte B junto al cordón con la transversal, con la flexión de la chapa | C″ | 0.17 | 0.23 |
| Chapa de la cruz vertical: corte B junto al cordón con la transversal, con la flexión de la chapa | C | 0.17 | 0.23 |
| Chapa de la diagonal: garganta del cordón con la columna, por grupo | F | 0.22 | 0.22 |
| Chapa de la cruz vertical: corte B junto al cordón con la columna, con la flexión de la chapa | C | 0.11 | 0.21 |
| Chapa de la cruz vertical: garganta del cordón con la transversal, cordón por separado | F | 0.21 | 0.21 |
| Chapa de la cruz vertical: garganta del cordón con su barra, cordón por separado | F | 0.18 | 0.20 |
| Chapa de la cruz vertical: garganta del cordón con la columna, cordón por separado | F | 0.19 | 0.20 |
| Chapa de la cruz horizontal: garganta del cordón con la transversal, cordón por separado | F | 0.19 | 0.20 |
| Chapa de la cruz vertical: garganta del cordón con la columna, por grupo | F | 0.14 | 0.17 |
| Chapa de la cruz vertical: garganta del cordón con la transversal, por grupo | F | 0.12 | 0.17 |
| Chapa de la cruz horizontal: garganta del cordón con la transversal, por grupo | F | 0.16 | 0.16 |
| Chapa de la cruz vertical: Corte A, punta de la barra | E | 0.07 | 0.15 |

### Fatiga contra la memoria, mismos esfuerzos V24
Memoria: `fatiga_nudos.py` corrido con V24 (`resultados/fatiga_memoria_v24.json`). FEA de cordones, por grupo. Los usos de la memoria en cordones (categoría F) están pasados de 6 mm al cateto de D-146: son proporcionales a la inversa del cateto. Los de categoría C″ también, con el factor (0.06 + 0.72·w/t) de la ec. A-3-6.

| Punto | Categoría | Memoria, sin / con momentos | FEA, sin / con momentos |
|---|---|---|---|
| Chapa de la diagonal, punta de la barra | E | 0.43 / **1.09** | 0.32 / 0.57 |
| Chapa de la cruz horizontal, punta de la barra | E | 0.44 / 0.49 | 0.27 / 0.29 |
| Chapa de la cruz vertical, punta de la barra | E | 0.23 / 0.81 | 0.07 / 0.15 |
| Chapa de la cruz vertical, borde contra la transversal | C″ | 0.17 / 0.90 | 0.17 / 0.23 |
| Chapa de la diagonal, borde contra el larguero | C″ | 0.10 / 0.44 | 0.18 / 0.53 |
| Chapa de la diagonal, borde contra la columna | C″ | 0.04 / 0.04 | 0.13 / 0.36 |
| Chapa de la cruz vertical, borde contra la columna | C″ | 0.02 / 0.02 | 0.15 / 0.27 |
| Cordones de la diagonal con su chapa | F | 0.30 / 0.30 | 0.30 / 0.31 |
| Cordones de esa chapa con el larguero | F | 0.22 / 0.23 | 0.23 / 0.24 |
| Cordones de la cruz horizontal con su chapa | F | 0.27 / 0.28 | 0.27 / 0.28 |

- Con los momentos de RISA, la fórmula de la memoria no verifica en la chapa de la diagonal (1.09). El FEA da 0.57: sirve para el control abierto D-134, en este nudo.
- El corte C (tubos) no se lee del FEA: su fuerza la fija RISA y vale lo de la memoria (larguero 0.29; columna 0.30).
- El corte de la columna suma 0.31 en su cordón (F, 33 MPa).

## 4. Contra IDEA StatiCa
Modelo «Nudo 1», RISA V24, los mismos 54 casos en los tres (diagonales y cruces sin momento). **IDEA también verifica:** cordones 75 %, deformación plástica 0.68 % en el larguero (límite 5 %). Usos por cordón: `resultados/idea_v24.json`.

| Cordones | Memoria | FEA, por grupo | FEA, por separado | IDEA, elemento más cargado |
|---|---|---|---|---|
| Chapa de la diagonal con su barra | 0.30 | 0.30 | 0.46 | 0.75 |
| Chapa de la cruz horizontal con su barra | 0.33 | 0.33 | 0.50 | 0.75 |
| Chapa de la cruz vertical con su barra | 0.09 | 0.09 | 0.13 | 0.24 |
| Chapa de la diagonal con el larguero | 0.23 | 0.23 | 0.51 | 0.69 |
| Chapa de la diagonal con la columna | 0.24 | 0.22 | 0.26 | 0.60 |
| Chapa de la cruz horizontal con el larguero | 0.18 | 0.17 | 0.31 | 0.61 |
| Chapa de la cruz horizontal con la transversal | 0.14 | 0.20 | 0.24 | 0.39 |
| Chapa de la cruz vertical con la transversal | 0.13 | 0.11 | 0.19 | 0.21 |
| Chapa de la cruz vertical con la columna | 0.09 | 0.13 | 0.18 | 0.46 |
| Columna con el larguero ² | 0.25 | 0.11 | 0.11 | 0.60 |
| Transversal con el larguero ² | 0.23 | 0.12 | 0.12 | 0.54 |

² Sin el corte en la base. Con el corte de 22.1 kN, el cordón de la columna llega a 0.31 (§ 5.1). El de la transversal, con 5.3 kN, a 0.06 (§ 5.1).

- **Las columnas no miden lo mismo.** IDEA informa el elemento más cargado, con las piezas en régimen plástico; la memoria y el FEA «por grupo» dan una fuerza repartida. IDEA da más en todos; la causa no está comprobada, porque las fuerzas por cordón no se compararon.
- Las barras de las diagonales y de la cruz horizontal dan casi lo mismo en IDEA (74 a 75 %). **Interpretación:** el metal de aporte ya reparte en plástico; ese número no se puede escalar con la carga.
- La fuerza total de cada cordón en IDEA contra la del FEA no está comparada todavía.

## 5. Diferencias con la memoria
### 5.1. Corte en la base de la columna: falta en la memoria
Las dos chapas de las diagonales empujan la columna para el mismo lado, a lo largo del larguero. La memoria reparte esa fuerza a la columna (22.8 kN en N18, IZQUIERDA-CENTRO, LC 8), pero el cordón de la columna con el larguero se verifica sólo a axil y momento. El FEA la confirma: 22.1 kN en LC 11, contra 1.4 kN de axil. `corte_anillos.py`, malla fina, todas las corridas:

| Pieza | Fórmula | Uso |
|---|---|---|
| Cordón, corte sólo por los dos lados paralelos (acota) | AISC 360-22 J2.4 | 0.31 |
| Pared de la columna 50×50×4.75, corte | AISC 360-22 G4, h = H − 3t | 0.57 |
| Cordón, fatiga | Apéndice 3, categoría F | 0.31 |

En la transversal el corte llega a 5.3 kN y el uso a 0.06. **Verifica.** Es un agregado para la memoria de NS-2; en los demás nudos con diagonales a los dos lados hay que mirar lo mismo.

### 5.2. Causas comprobadas
1. **Pared del larguero bajo la transversal y la columna, y sus cordones: el FEA da menos.** N379, RUEDA IZQ - CENTRO DERECHO, LC 13: de 46.6 kN de la transversal, su cordón lleva 17.1; las dos chapas de la cruz horizontal, 31.5 (la cruz vertical descuenta el resto).
2. **Chapa de la cruz horizontal con la transversal: el FEA da más (0.38 contra 0.21 en el metal base).** Mismo caso: aparece un momento en el plano de la chapa de 0.25 kN·m, que el método de fuerza uniforme toma como nulo. Sin él, el uso sería 0.21. La fuerza a lo largo de la transversal es de 16.1 kN (12.8 en la memoria) y la normal a ella, 4.3 (10.2 en la memoria); por eso su pared baja de 0.23 a 0.13.
3. **Chapas en la punta de la barra: el FEA da menos.** En la diagonal pasa por el corte cerca del 80 % de la fuerza de la barra. El resto entra a los cordones de borde antes del corte o rodea la franja leída por la chapa, que sigue 40 mm más allá; la proporción no se separó. Con momentos, además, el corte lee 0.04 kN·m fuera del plano contra 0.12 de la memoria.
4. **Cordón por separado contra grupo.** Los dos cordones de una chapa se hacen una fuerza igual y contraria a través de su espesor. Junto al larguero, en la punta más cargada (N18, LC 8, sin momentos): 442 N/mm hacia cada lado, contra 155 N/mm normales. Se anula al sumar los dos. La causa física no está comprobada.

### 5.3. Diferencias de más de 10 % sin causa comprobada
Usos mayores que 0.2 en la memoria o en el FEA.

| Diagonales y cruces | Verificación | Memoria | FEA, por grupo |
|---|---|---|---|
| Sin momentos | Pared lateral del larguero bajo la chapa de la cruz horizontal, con el momento | 0.61 | 0.41 |
| Sin momentos | Pared lateral del larguero bajo la chapa de la cruz horizontal | 0.32 | 0.25 |
| Sin momentos | Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con la columna | 0.27 | 0.31 |
| Sin momentos | Pared de la columna bajo la chapa de la diagonal | 0.26 | 0.31 |
| Sin momentos | Pared de la columna bajo la chapa de la diagonal, con el momento | 0.26 | 0.44 |
| Sin momentos | Pared de la transversal bajo la chapa de la cruz horizontal, con el momento | 0.23 | 0.39 |
| Sin momentos | Pared de la columna bajo la chapa de la cruz vertical, con el momento | 0.09 | 0.33 |
| Con momentos | Pared lateral del larguero bajo la chapa de la cruz horizontal, con el momento | 0.56 | 0.40 |
| Con momentos | Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con la transversal | 0.54 | 0.18 |
| Con momentos | Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz horizontal con el larguero | 0.34 | 0.30 |
| Con momentos | Pared lateral del larguero bajo la chapa de la cruz horizontal | 0.32 | 0.25 |
| Con momentos | Cordones, chapa de la cruz vertical con la transversal | 0.29 | 0.10 |
| Con momentos | Metal base (chapa o pared, la menor) junto a los cordones, chapa de la diagonal con la columna | 0.27 | 0.32 |
| Con momentos | Pared de la columna bajo la chapa de la diagonal | 0.26 | 0.33 |
| Con momentos | Pared de la columna bajo la chapa de la diagonal, con el momento | 0.26 | 0.45 |
| Con momentos | Pared de la transversal bajo la chapa de la cruz vertical, con el momento | 0.25 | 0.14 |
| Con momentos | Pared de la transversal bajo la chapa de la cruz horizontal, con el momento | 0.23 | 0.40 |
| Con momentos | Metal base (chapa o pared, la menor) junto a los cordones, chapa de la cruz vertical con la columna | 0.10 | 0.26 |
| Con momentos | Pared de la columna bajo la chapa de la cruz vertical, con el momento | 0.09 | 0.37 |
| Las dos | Fatiga, borde de la chapa de la diagonal contra la columna (C″) | 0.04 | 0.13 / 0.36 |
| Las dos | Fatiga, borde de la chapa de la cruz vertical contra la columna (C″) | 0.02 | 0.15 / 0.27 |
| Con momentos | Fatiga, borde de la chapa de la diagonal contra el larguero (C″) | 0.44 | 0.53 |
| Con momentos | Fatiga, borde de la chapa de la cruz vertical contra la transversal (C″) | 0.90 | 0.23 |

En las caras de la columna hay una diferencia de criterio conocida: la memoria no pone momento ahí y el FEA sí lo encuentra. No se separó cuánto explica.

## 6. Abierto
- Confirmar la interacción de fuerza y momento en la pared (§ 3).
- Segunda pasada de la revisión independiente, sobre lo corregido.
- Causas de § 5.3.
- Fuerza total por cordón, IDEA contra FEA (§ 4).
- Flexión de la pared del larguero junto a la punta de la chapa de la diagonal (`LECTURA.md` § 4). N18, IZQUIERDA-CENTRO, LC 8, a 195 mm del centro: la tensión elástica transversal pasa los 220 MPa hasta unos 11 mm del pie del cordón (300 MPa a 5 mm, ×ν; 200 MPa sin ν), con signo contrario en la cara interior. Coincide en las tres mallas, así que no es un pico numérico. A resistencia, la pared se verifica en plástico: 0.48 sólo con la fuerza, por norma, y 0.63 con el momento (D-153). A fatiga no está verificada.

## 7. Cómo se repite
Imágenes: `estados_post.py`, `post_campos.py` (LaurusFede) y `post_imagenes.py`; están en `imagenes/`.
`correr.sh` (LaurusFede), `equilibrio.py`, `comparar.py` por malla, `corte_anillos.py`, `informe.py`, `contra_idea.py`; `detalle.py` abre un caso.
