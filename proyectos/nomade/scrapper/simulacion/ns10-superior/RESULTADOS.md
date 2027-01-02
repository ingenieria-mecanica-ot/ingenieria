# FEA de NS-10 superior: resultados

**CONTIENE SUPUESTOS A VERIFICAR:** S-ID4 (cordones que el STEP no trae) y S-ID5 (huella de la rueda del carro).

**A VERIFICAR.** Revisión independiente hecha el 28 dic; lo que marcó está corregido o declarado. Nudo del riel junto a la unión central. RISA V26 (D-154), cordones según D-146. Acero elástico, sin contacto ni pretensado. Hoja de lectura aprobada el 28 dic (`LECTURA.md`).

**Conclusión, solo a resistencia: ninguna lectura pasa de 1, con o sin momentos en las diagonales y cruces.** A fatiga, las lecturas del FEA en chapas y cordones dan 0.63 o menos, pero **la cuenta de la memoria pasa de 1 en tres casos** (§ 4), y la fatiga por flexión de la chapa lateral del riel y de las paredes de tubo junto a la punta de cada chapa **no está verificada** (§ 6).
- **El mayor uso es 0.54: chapa de la cruz horizontal, en el corte A.** La memoria da 0.78.
- **La chapa de la diagonal le entrega a la columna más fuerza que la que supone la memoria:** cordón 0.19 contra 0.08, y su metal base 0.35 contra 0.12. Verifica.
- **A fatiga, en la memoria la chapa de la cruz horizontal da 0.74, y 1.03 en el control por ISO 5049-1, sin momentos.** Con momentos, las tres chapas pasan de 1 por AISC: 1.15, 1.08 y 1.01. El FEA da 0.47 o menos en los mismos puntos, pero no reemplaza esa cuenta.
- **El riel da 0.68 a fatiga (0.89 por ISO).** Sale de la memoria: el FEA no lo lee (§ 4).
- **Los cordones de la chapa lateral del riel y del rigidizador, que la memoria no verifica, dan 0.31 o menos.**
- **Cordón por cordón, el mayor es 0.91 (0.96 con momentos),** en el metal base de la chapa de la cruz horizontal contra la chapa lateral. Es solo un dato (D-147): los dos cordones juntos dan 0.38.

El puente no se cambia (D-140): esto solo informa.

## 1. Corrida
Code_Aster 17.4 en LaurusFede, 42 cargas unitarias por malla (siete secciones, seis componentes). Se combinan con las 14 corridas V26 en los cuatro nudos del tipo.

| Malla | Nodos |
|---|---|
| Gruesa | 258 000 |
| Media | 388 000 |
| Fina | 806 000 |

La corrida de la malla fina terminó con el aviso `CPU_LIMIT` en el último comando, al escribir el archivo. Las 42 soluciones están guardadas y completas: ningún valor nulo ni infinito, y el equilibrio de cada carga cierra (§ 2). El límite de tiempo ya está subido en `caso.export`.

## 2. Controles
| Control | Límite | Resultado |
|---|---|---|
| Reacción contra la carga unitaria | — | 0.02 % en la malla fina |
| Fuerza de los cordones de cada pieza contra la fuerza de su barra | 2 % | 0.09 % o menos |
| Reacción contra RISA | 2 % | 0.002 % o menos. **No es un control independiente:** la carga de la rueda se saca del equilibrio con las siete barras |
| Rueda por equilibrio contra la barra de RISA | 600 N | Hasta 427 N y 21 N·m con la rueda encima, de unos 70 kN; hasta 232 N y 10.8 N·m sin rueda |
| Malla media contra fina, usos mayores que 0.2 | 5 % | 0.8 % en resistencia; 1.0 % en fatiga sin momentos. **Con momentos, una lectura no cumple:** corte B de la chapa de la cruz vertical junto a la columna (0.21, 0.26 y 0.21) |
| Caras con más de dos elementos | 0 | 0 |
| Altura relativa del tetraedro, malla fina | Mayor que 0.1 (`../CRITERIOS.md`) | 12 elementos de 454 958 no llegan; el menor da 0.081 |
| Jacobiano, colapso, estiramiento y diedros, malla fina | `../calidad.py` | Hasta 0.04 % fuera, ninguno en cordones |
| Sesgo volumétrico, malla fina | 0.7 (`../MALLAS.md`) | **No cumple el 7.7 %.** Los usos no cambian al refinar |

La llave que une las dos columnas toca el cordón de la chapa de la diagonal. Por eso el equilibrio de la columna y de la llave no se puede cerrar por separado: comparten nodos. Del lado de la columna se toma la fuerza completa del cordón, igual y opuesta a la de la chapa.

## 3. Resistencia (malla fina)
«Por grupo»: los dos cordones de una chapa juntos (D-147). «Por separado»: solo como dato.

¹ Con toda la fuerza del cordón sobre la pared de la columna. Cerca del 74 % entra por la llave que une las dos columnas, así que 0.38 y 0.50 son cotas altas y no lecturas.

La hoja de lectura daba la llave como pieza sin carga, y no es así. La llave y sus cordones con la columna no se verifican acá: por orden de magnitud, 8.7 kN por cordón, uso medio 0.02.

**El corte A usa dos anchos.** A resistencia, la fuerza leída en 82.5 mm se compara con la capacidad de 55.3 mm, como en la memoria. Con 82.5 mm en los dos lados daría 0.34. El 0.54 queda del lado seguro.

En los cordones de borde la memoria toma el mayor entre el pico y 1.25 veces el promedio; el FEA, solo el pico. Los cordones de la chapa lateral y del rigidizador van por separado porque la memoria no define un grupo para ellos.

### Diagonales y cruces sin momento (D-107)
| Verificación | Memoria | FEA, por grupo | FEA, cordón por separado |
|---|---|---|---|
| Corte A, chapa de la cruz horizontal | 0.78 | 0.54 | — |
| Pared de la columna bajo la chapa de la diagonal, con el momento (D-153) ¹ | 0.13 | 0.50 | — |
| Chapa lateral del riel bajo la transversal | 0.62 | 0.49 | — |
| Chapa lateral del riel bajo la chapa de la cruz horizontal, con el momento (D-153) | 0.40 | 0.41 | — |
| Metal base: chapa de la cruz horizontal con la chapa lateral del riel | 0.34 | 0.38 | 0.91 |
| Pared de la columna bajo la chapa de la diagonal, solo la fuerza ¹ | 0.13 | 0.38 | — |
| Metal base: chapa de la diagonal con la columna | 0.12 | 0.35 | 0.38 |
| Metal base: chapa de la cruz horizontal con su barra | 0.33 | 0.35 | 0.48 |
| Metal base: rigidizador con la chapa lateral | — | — | 0.31 |
| Metal base: rigidizador con el ala superior | — | — | 0.30 |
| Metal base: rigidizador con el ala inferior | — | — | 0.28 |
| Chapa lateral del riel bajo la chapa de la cruz horizontal, solo la fuerza | 0.26 | 0.26 | — |
| Metal base: chapa de la diagonal con su barra | 0.26 | 0.25 | 0.40 |
| Cordones: chapa de la cruz horizontal con su barra | 0.24 | 0.25 | 0.34 |
| Corte A, chapa de la diagonal | 0.23 | 0.24 | — |
| Cordón de la columna con el riel | 0.12 | 0.23 | — |
| Metal base: chapa de la cruz vertical con la transversal | 0.18 | 0.23 | 0.31 |
| Metal base: chapa de la cruz horizontal con la transversal | 0.17 | 0.22 | 0.30 |
| Metal base: chapa de la diagonal con el riel | 0.18 | 0.22 | 0.23 |
| Cordones: chapa de la cruz horizontal con la chapa lateral del riel | 0.18 | 0.20 | 0.48 |
| Pared de la transversal bajo la chapa de la cruz horizontal, con el momento (D-153) | 0.18 | 0.20 | — |
| Pared de la transversal bajo la chapa de la cruz horizontal, solo la fuerza | 0.18 | 0.20 | — |
| Cordones: chapa de la diagonal con la columna | 0.08 | 0.19 | 0.20 |
| Cordón: rigidizador con la chapa lateral | — | — | 0.16 |
| Cordón: rigidizador con el ala superior | — | — | 0.16 |
| Cordón: rigidizador con el ala inferior | — | — | 0.15 |
| Cordón de la transversal con la chapa lateral | 0.17 | 0.14 | — |
| Cordones: chapa de la diagonal con su barra | 0.14 | 0.14 | 0.21 |
| Metal base: rigidizador con el alma del riel | — | — | 0.13 |
| Metal base: chapa de la cruz vertical con la columna | 0.06 | 0.13 | 0.18 |
| Cordón: chapa lateral con el riel | — | — | 0.13 |
| Cordones: chapa de la cruz vertical con la transversal | 0.09 | 0.12 | 0.16 |
| Metal base: chapa lateral con el riel | — | — | 0.12 |
| Cordones: chapa de la cruz horizontal con la transversal | 0.11 | 0.12 | 0.16 |
| Alma del riel sobre la columna | 0.10 | 0.12 | — |
| Cordones: chapa de la diagonal con el riel | 0.10 | 0.12 | 0.12 |
| Borde: chapa de la diagonal con la columna | 0.00 | 0.11 | — |
| Pared de la transversal bajo la chapa de la cruz vertical, con el momento (D-153) | 0.10 | 0.11 | — |
| Pared de la columna bajo la chapa de la cruz vertical, con el momento (D-153) | 0.06 | 0.11 | — |
| Metal base: chapa de la cruz vertical con su barra | 0.09 | 0.10 | 0.15 |
| Borde: chapa de la cruz horizontal con la chapa lateral del riel | 0.09 | 0.09 | — |
| Borde: chapa de la cruz vertical con la transversal | 0.06 | 0.09 | — |
| Pared de la transversal bajo la chapa de la cruz vertical, solo la fuerza | 0.06 | 0.09 | — |
| Pared de la columna bajo la chapa de la cruz vertical, solo la fuerza | 0.06 | 0.08 | — |
| Borde: chapa de la diagonal con el riel | 0.03 | 0.08 | — |
| Cordón: rigidizador con el alma del riel | — | — | 0.07 |
| Cordones: chapa de la cruz vertical con la columna | 0.04 | 0.07 | 0.10 |
| Cordones: chapa de la cruz vertical con su barra | 0.06 | 0.07 | 0.11 |
| Corte A, chapa de la cruz vertical | 0.11 | 0.06 | — |
| Borde: chapa de la cruz horizontal con la transversal | 0.01 | 0.05 | — |
| Borde: chapa de la cruz vertical con la columna | 0.00 | 0.05 | — |
| Alma del riel sobre la chapa de la diagonal | 0.03 | 0.04 | — |

### Con los momentos de RISA (control D-134)
| Verificación | Memoria | FEA, por grupo | FEA, cordón por separado |
|---|---|---|---|
| Corte A, chapa de la cruz horizontal | 0.91 | 0.54 | — |
| Pared de la columna bajo la chapa de la diagonal, con el momento (D-153) ¹ | 0.13 | 0.50 | — |
| Chapa lateral del riel bajo la transversal | 0.62 | 0.48 | — |
| Chapa lateral del riel bajo la chapa de la cruz horizontal, con el momento (D-153) | 0.39 | 0.41 | — |
| Metal base: chapa de la cruz horizontal con la chapa lateral del riel | 0.36 | 0.41 | 0.96 |
| Pared de la columna bajo la chapa de la diagonal, solo la fuerza ¹ | 0.13 | 0.38 | — |
| Metal base: chapa de la diagonal con la columna | 0.12 | 0.36 | 0.39 |
| Metal base: chapa de la cruz horizontal con su barra | 0.34 | 0.34 | 0.49 |
| Metal base: rigidizador con la chapa lateral | — | — | 0.32 |
| Metal base: rigidizador con el ala superior | — | — | 0.30 |
| Metal base: rigidizador con el ala inferior | — | — | 0.29 |
| Metal base: chapa de la diagonal con su barra | 0.27 | 0.27 | 0.42 |
| Metal base: chapa de la diagonal con el riel | 0.26 | 0.27 | 0.29 |
| Chapa lateral del riel bajo la chapa de la cruz horizontal, solo la fuerza | 0.26 | 0.26 | — |
| Metal base: chapa de la cruz vertical con la transversal | 0.29 | 0.25 | 0.35 |
| Cordones: chapa de la cruz horizontal con su barra | 0.24 | 0.24 | 0.35 |
| Corte A, chapa de la diagonal | 0.50 | 0.24 | — |
| Cordón de la columna con el riel | 0.12 | 0.24 | — |
| Metal base: chapa de la cruz horizontal con la transversal | 0.17 | 0.23 | 0.32 |
| Cordones: chapa de la cruz horizontal con la chapa lateral del riel | 0.19 | 0.22 | 0.51 |
| Pared de la transversal bajo la chapa de la cruz horizontal, con el momento (D-153) | 0.18 | 0.21 | — |
| Pared de la transversal bajo la chapa de la cruz horizontal, solo la fuerza | 0.18 | 0.20 | — |
| Cordones: chapa de la diagonal con la columna | 0.08 | 0.19 | 0.21 |
| Metal base: chapa de la cruz vertical con la columna | 0.06 | 0.17 | 0.26 |
| Cordón: rigidizador con la chapa lateral | — | — | 0.17 |
| Cordón: rigidizador con el ala superior | — | — | 0.16 |
| Cordón: rigidizador con el ala inferior | — | — | 0.15 |
| Cordones: chapa de la diagonal con su barra | 0.14 | 0.14 | 0.22 |
| Cordones: chapa de la diagonal con el riel | 0.14 | 0.14 | 0.15 |
| Cordón de la transversal con la chapa lateral | 0.17 | 0.14 | — |
| Metal base: rigidizador con el alma del riel | — | — | 0.13 |
| Cordones: chapa de la cruz vertical con la transversal | 0.16 | 0.13 | 0.18 |
| Cordones: chapa de la cruz horizontal con la transversal | 0.11 | 0.12 | 0.17 |
| Cordón: chapa lateral con el riel | — | — | 0.12 |
| Alma del riel sobre la columna | 0.10 | 0.12 | — |
| Pared de la transversal bajo la chapa de la cruz vertical, con el momento (D-153) | 0.07 | 0.12 | — |
| Metal base: chapa de la cruz vertical con su barra | 0.11 | 0.12 | 0.19 |
| Metal base: chapa lateral con el riel | — | — | 0.12 |
| Borde: chapa de la diagonal con la columna | 0.00 | 0.11 | — |
| Pared de la transversal bajo la chapa de la cruz vertical, solo la fuerza | 0.06 | 0.11 | — |
| Pared de la columna bajo la chapa de la cruz vertical, con el momento (D-153) | 0.06 | 0.11 | — |
| Borde: chapa de la cruz horizontal con la chapa lateral del riel | 0.09 | 0.10 | — |
| Borde: chapa de la cruz vertical con la transversal | 0.07 | 0.09 | — |
| Corte A, chapa de la cruz vertical | 0.31 | 0.09 | — |
| Cordones: chapa de la cruz vertical con la columna | 0.04 | 0.09 | 0.14 |
| Cordones: chapa de la cruz vertical con su barra | 0.08 | 0.08 | 0.13 |
| Pared de la columna bajo la chapa de la cruz vertical, solo la fuerza | 0.06 | 0.07 | — |
| Cordón: rigidizador con el alma del riel | — | — | 0.07 |
| Borde: chapa de la diagonal con el riel | 0.03 | 0.07 | — |
| Borde: chapa de la cruz horizontal con la transversal | 0.01 | 0.05 | — |
| Borde: chapa de la cruz vertical con la columna | 0.00 | 0.05 | — |
| Alma del riel sobre la chapa de la diagonal | 0.03 | 0.03 | — |

### Diferencias de más de 10 % con la memoria
Usos mayores que 0.2. Con causa comprobada:
- **Corte A de la chapa de la cruz horizontal:** por el ancho que lee el FEA cruza el 57 % de la fuerza de la barra (§ 4).
- **Pared de la columna bajo la chapa de la diagonal:** el FEA carga ahí también lo que toma la llave (nota ¹).
- **Metal base de la chapa de la diagonal con la columna:** el FEA le da a ese borde más fuerza que el reparto de la memoria.

Sin causa comprobada:

| Diagonales y cruces | Verificación | Memoria | FEA, por grupo |
|---|---|---|---|
| Sin momentos | Chapa lateral del riel bajo la transversal | 0.62 | 0.49 |
| Sin momentos | Metal base: chapa de la cruz horizontal con la chapa lateral del riel | 0.34 | 0.38 |
| Sin momentos | Cordón de la columna con el riel | 0.12 | 0.23 |
| Sin momentos | Metal base: chapa de la cruz vertical con la transversal | 0.18 | 0.23 |
| Sin momentos | Metal base: chapa de la cruz horizontal con la transversal | 0.17 | 0.22 |
| Sin momentos | Metal base: chapa de la diagonal con el riel | 0.18 | 0.22 |
| Sin momentos | Cordones: chapa de la cruz horizontal con la chapa lateral del riel | 0.18 | 0.20 |
| Sin momentos | Pared de la transversal bajo la chapa de la cruz horizontal, con el momento (D-153) | 0.18 | 0.20 |
| Con momentos | Chapa lateral del riel bajo la transversal | 0.62 | 0.48 |
| Con momentos | Corte A, chapa de la diagonal | 0.50 | 0.24 |
| Con momentos | Metal base: chapa de la cruz horizontal con la chapa lateral del riel | 0.36 | 0.41 |
| Con momentos | Corte A, chapa de la cruz vertical | 0.31 | 0.09 |
| Con momentos | Metal base: chapa de la cruz vertical con la transversal | 0.29 | 0.25 |
| Con momentos | Cordón de la columna con el riel | 0.12 | 0.24 |
| Con momentos | Metal base: chapa de la cruz horizontal con la transversal | 0.17 | 0.23 |
| Con momentos | Cordones: chapa de la cruz horizontal con la chapa lateral del riel | 0.19 | 0.22 |
| Con momentos | Pared de la transversal bajo la chapa de la cruz horizontal, con el momento (D-153) | 0.18 | 0.21 |

## 4. Fatiga (AISC 360-22, Apéndice 3)
Lecturas de 0.20 o más.
| Lectura | Categoría | Sin momentos | Con momentos |
|---|---|---|---|
| Chapa de la cruz horizontal: garganta del cordón con la chapa lateral del riel, por separado | F | 0.60 | 0.63 |
| Chapa de la diagonal: corte B junto al cordón con el riel, con la flexión de la chapa | C″ | 0.15 | 0.49 |
| Chapa de la diagonal: corte B junto al cordón con el riel, con la flexión de la chapa | C | 0.14 | 0.48 |
| Chapa de la diagonal: corte A | E | 0.27 | 0.47 |
| Chapa de la diagonal: garganta del cordón con su barra, por separado | F | 0.43 | 0.46 |
| Chapa de la cruz horizontal: corte A | E | 0.25 | 0.46 |
| Chapa de la cruz horizontal: garganta del cordón con su barra, por separado | F | 0.41 | 0.45 |
| Chapa de la cruz horizontal: garganta del cordón con su barra, por grupo | F | 0.21 | 0.31 |
| Chapa de la diagonal: corte B junto al cordón con la columna, con la flexión de la chapa | C″ | 0.18 | 0.30 |
| Chapa de la diagonal: garganta del cordón con su barra, por grupo | F | 0.28 | 0.30 |
| Chapa de la diagonal: corte B junto al cordón con la columna, con la flexión de la chapa | C | 0.17 | 0.30 |
| Chapa de la cruz horizontal: garganta del cordón con la chapa lateral del riel, por grupo | F | 0.26 | 0.27 |
| Chapa de la cruz vertical: garganta del cordón con la transversal, por separado | F | 0.25 | 0.26 |
| Chapa de la diagonal: garganta del cordón con el riel, por separado | F | 0.25 | 0.25 |
| Chapa de la diagonal: garganta del cordón con el riel, por grupo | F | 0.25 | 0.25 |
| Chapa de la cruz vertical: corte A | E | 0.08 | 0.25 |
| Chapa de la cruz vertical: corte B junto al cordón con la transversal, con la flexión de la chapa | C″ | 0.13 | 0.22 |
| Chapa de la cruz vertical: corte B junto al cordón con la transversal, con la flexión de la chapa | C | 0.13 | 0.22 |
| Chapa de la cruz vertical: corte B junto al cordón con la columna, con la flexión de la chapa | C″ | 0.06 | 0.21 |
| Chapa de la cruz vertical: corte B junto al cordón con la columna, con la flexión de la chapa | C | 0.06 | 0.21 |
| Chapa de la cruz horizontal: garganta del cordón con la transversal, por separado | F | 0.20 | 0.21 |
| Chapa de la cruz horizontal: corte B junto al cordón con la chapa lateral del riel, con la flexión de la chapa | C″ | 0.20 | 0.18 |

### Contra la memoria, chapas en el corte A, categoría E
| Chapa | Memoria, sin / con momentos | FEA, sin / con momentos |
|---|---|---|
| Diagonal | 0.38 / **1.08** | 0.27 / 0.47 |
| Cruz horizontal | 0.74 / **1.15** | 0.25 / 0.46 |
| Cruz vertical | 0.17 / **1.01** | 0.08 / 0.25 |


| Borde de la chapa de la cruz vertical contra la transversal | Memoria, sin / con momentos | FEA, sin / con momentos |
|---|---|---|
| Categoría C | 0.09 / 0.88 | 0.13 / 0.22 |
| Categoría C″ | 0.09 / 0.94 | 0.13 / 0.22 |

- **El corte C (riel y tubos) no se lee del FEA.** Su fuerza la fija RISA y vale lo de la memoria, categoría E: riel 0.68 (0.89 por ISO); columna y transversal 0.18.
- **El 0.97 de la cruz vertical ya no vale:** venía de RISA V23, con esa barra de 80×80.
- **La chapa de la cruz horizontal pasa a ser la más exigida en la memoria: 0.74, y 1.03 en el control por ISO 5049-1.** Con V23 daba 0.44.
- **Causa de la diferencia con el FEA en esa chapa,** comprobada con `corte_a_reparto.py`: la memoria pone toda la fuerza de la barra en 55 mm de ancho, porque recorta los dos lados por igual. El FEA lee 82 mm, y por ese ancho pasa el 57 % de la fuerza. El resto sale antes hacia los bordes soldados. En la diagonal pasa el 71 % y en la cruz vertical, el 59 %. Esas dos cosas llevan 0.74 a cerca de 0.30; el resto, hasta 0.25, no está separado.
- **El FEA no reemplaza la cuenta de la memoria.** Cambiar el ancho o el reparto es una interpretación a decidir.

## 5. Contra IDEA StatiCa
Modelo «Union central superior» V26, los mismos 73 casos sin momentos en diagonales y cruces. En IDEA todos los cordones verifican. El mayor de todo el modelo es 0.84, en la unión central; los de este nudo llegan a 0.75.

| Cordones | Memoria | FEA, por grupo | FEA, por separado | IDEA, elemento más cargado |
|---|---|---|---|---|
| Chapa de la diagonal con su barra | 0.14 | 0.14 | 0.21 | 0.36 |
| Chapa de la cruz horizontal con su barra | 0.24 | 0.25 | 0.34 | 0.73 |
| Chapa de la cruz vertical con su barra | 0.07 | 0.07 | 0.11 | 0.16 |
| Chapa de la diagonal con el riel | 0.10 | 0.12 | 0.12 | 0.47 |
| Chapa de la diagonal con la columna | 0.08 | 0.19 | 0.20 | 0.75 |
| Chapa de la cruz horizontal con la chapa lateral del riel | 0.18 | 0.20 | 0.48 | 0.33 |
| Chapa de la cruz horizontal con la transversal | 0.11 | 0.12 | 0.16 | 0.16 |
| Chapa de la cruz vertical con la transversal | 0.10 | 0.12 | 0.16 | 0.16 |
| Chapa de la cruz vertical con la columna | 0.04 | 0.07 | 0.10 | 0.17 |

- **Las columnas no miden lo mismo:** IDEA informa el elemento más cargado, ya en régimen plástico. El 0.75 es la meseta del cordón, no una reserva.
- **En la chapa de la diagonal con la columna, IDEA y el FEA coinciden en que trabaja más de lo que da la memoria.**
- La fuerza total de cada cordón en IDEA no está comparada todavía.

## 6. Abierto
- Fatiga por flexión de la chapa lateral del riel y de las paredes de tubo junto a la punta de cada chapa.
- Chapa de la cruz horizontal: 1.03 a fatiga por ISO en la memoria. Pide una propuesta en la memoria.
- Causa de las diferencias del cuadro de § 3.
- Llave entre columnas y sus cordones: sin verificar en este nudo.
- Giro de los bordes de la chapa lateral del riel, que la memoria toma como empotrados: falta medirlo.
- Fuerza por cordón en IDEA contra el FEA.
- Sesgo de los elementos fuera del límite.
- Lectura no convergida del corte B de la cruz vertical, con momentos.

## 7. Cómo se repite
`run.sh` en la PC y `lectura.py` por malla. Después `comparar.py`, `contra_idea.py` y `corte_a_reparto.py`, con `PUENTE_CACHE` en la carpeta de los `V26_*.pkl` y `PUENTE_VERSION=V26`. Las tablas salen de `informe.py`.

## Imágenes

En `imagenes/`: 1 deformada, 2 tensión en el nudo completo, 3 y 4 chapas de la cruz horizontal y de la diagonal, 5 riel con su chapa lateral, 6 las tres mallas, 7 convergencia, 8 comparación con la memoria. Se generan con `estados_post.py`, `../ns2-inferior/post_campos.py` y `post_imagenes.py`.

Las zonas del riel que pasan 220 MPa junto a los agujeros del empalme no se leen: los bulones no están en el modelo y el esfuerzo entra repartido en la sección. Esa unión se verifica aparte.
