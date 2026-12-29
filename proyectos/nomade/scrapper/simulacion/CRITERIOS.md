# FEA de los nudos del puente: criterios y armado, para aprobar antes de correr

**Estado: criterios aprobados el 25 dic (D-144). Los cambios del 28 dic (cateto, D-146; momento en la pared, D-153; cargas V26, D-154) están en la hoja `LECTURA.md` de cada nudo, que manda si difiere.** Los resultados anteriores de NS-10 y NS-1 salen de mallas y largos de barra previos (con las esquinas de los tubos facetadas) y quedan como antecedente. No se modifica ninguna pieza del puente: el FEA es un control.

CONTIENE SUPUESTOS A VERIFICAR: cordones de 6 mm en todos los contactos (el STEP no trae cordones); esfuerzos V24 sin aprobar como corrida vigente.

## 1. Qué contesta cada modelo
Cuánta fuerza toma cada cordón del nudo cuando todas las barras trabajan juntas, y si el reparto que usa la memoria por norma es correcto. La verificación por norma ya existe (`memorias/puente/nudos`). El FEA no la reemplaza.

## 2. Criterios, con su fuente
Páginas del PDF de la biblioteca. «Propio»: valor fijado para este trabajo, sin fuente bibliográfica.

| Tema | Criterio | Fuente |
|---|---|---|
| Barras | Todas las que RISA une en el nudo, con esfuerzos de una misma combinación | Decisión interna |
| Elemento | Tetraedro de 10 nodos. El de 4 nodos se traba y no se usa | Cook, 4.ª ed., p. 273 |
| Cordón | Sólido propio de 6 mm, pegado solo por sus dos catetos, con la raíz abierta | CIDECT 8, ap. C, p. 92 a 97 (modelar la forma del cordón); `guias/uniones.md` |
| Malla en el cordón | Al menos 3 elementos sobre la cara del filete en la malla fina | Gokhale, p. 74 |
| Calidad | Altura relativa del tetraedro mayor que 0,1. Los que no llegan se cuentan y se ubican; ninguno dentro de un cordón | Gokhale, p. 129 (la medida usada es equivalente, no idéntica) |
| Superficies curvas | Elementos de lados curvos, con 12 divisiones por vuelta en los radios. Área de cada barra contra el STEP: hasta 0,1 % de diferencia; si no cumple, la malla no se genera. Jacobiano positivo en todos | Propio |
| Convergencia | Tres mallas con razón de tamaño constante (1,41) y extrapolación al valor límite | Cook, § 9.7, p. 330 y 331 |
| Límite de convergencia | Fuerza de cada cordón: hasta 5 % entre las dos mallas más finas | Gokhale, p. 70 (da 5 a 10 %) |
| Largo de las barras | Corte cargado a 3 anchos o más del último cordón | CIDECT 8, ap. C; Saint-Venant en Cook, p. 128 y 250 |
| Carga | Fuerza y momento unitarios en cada corte, repartidos como en una barra; después se combinan con RISA (vale por ser lineal) | Superposición lineal |
| Vínculo | Un extremo del cordón del reticulado fijo. Su reacción tiene que dar el esfuerzo de RISA de esa barra | Equilibrio; límite 2 %, propio |
| Resistencia del cordón | Fuerza en el cordón contra φ·Rn = 216 MPa en la garganta, sin aumento por dirección | AISC 360-22, J2.4, p. 198 y 199 |
| Tensión en chapas | Se lee fuera del pie del cordón y de las esquinas entrantes. Ahí la tensión crece al refinar y no significa nada | Cook, p. 17 y 18 |
| Calidad de la tensión | Se compara la tensión sin promediar con la promediada. Si difieren, se refina | Cook, p. 28; Bathe, 2.ª ed., p. 269; normas § 7.6 |

## 3. Los tres modelos armados
Figura: `/mnt/project-files/scrapper/idea/fea-modelos-armados.png`. Naranja: cordones. Verde: chapas. Flecha negra: extremo fijo. Flecha roja: extremo cargado.

| | NS-10 superior | NS-1 | NS-2 |
|---|---|---|---|
| Dónde está | Riel HEB 120, junto a la unión central | Riel HEB 120, nudo intermedio | Larguero 120×120, nudo intermedio |
| Cortes con esfuerzos de RISA | 7 | 9 | 9 |
| Rueda del carro sobre el nudo | sí | sí | no llega |
| Nodos, malla gruesa / media / fina | 252 552 / 348 347 / 583 041 | 344 949 / 464 797 / 760 456 | 337 950 / 437 347 / 674 675 |
| Elementos sobre la cara del cordón (8,5 mm) | 2,4 / 3,0 / 3,7 | 2,4 / 3,0 / 3,7 | 2,4 / 3,1 / 3,8 |
| Elementos con altura relativa menor que 0,1, malla fina | 158 de 328 365 | 262 de 424 746 | 180 de 372 169 |

Los elementos de baja calidad de la malla fina están todos en chapas, junto a la luz de 0,5 mm de la raíz. Ninguno está en un cordón.

**Corregido en el armado.** El riel, el larguero y las diagonales Pratt estaban cortados a entre 1,0 y 2,5 anchos del último cordón. Se prolongaron, con la misma sección, hasta 3 anchos.

**Corregido en la malla.** Las esquinas redondeadas de los tubos quedaban recortadas en facetas: los elementos de 16 a 32 mm tenían lados rectos y eran más grandes que el radio. Faltaba entre 1,4 y 2,7 % del área de los tubos, igual en las tres mallas, así que la convergencia no lo detectaba. Con los elementos curvos la diferencia con el STEP es de 0,01 %.

**Excepción.** En NS-10, el riel termina a 69 mm del último cordón (0,6 anchos), porque ahí está el empalme real de la unión central. La fuerza entra repartida como en una barra y no por los bulones del empalme. Cerca de ese extremo no se leen tensiones.

## 4. Lo que estos modelos no dicen
- **Bulones:** no hay contacto ni pretensado. El empalme del riel y la llave entre columnas siguen por norma (memorias UA) y por IDEA StatiCa.
- **Plasticidad:** el acero es elástico lineal. No dan carga última.
- **Fatiga por punto caliente:** no se lee. Si se quiere, va aparte con el método de CIDECT 8: malla de 0,5 veces el espesor y lectura entre 0,4 y 1,4 espesores del pie del cordón. CIDECT recomienda ahí sólidos de 20 nodos.
- **Deformaciones de fabricación y tensiones residuales:** no están.

## 5. Control del método con resultado conocido (falta mallar)
Nudo en T de tubos cuadrados del ejemplo resuelto de CIDECT 8, p. 71 a 74: barra 140×140×5 sobre cordón 200×200×12,5, filete de garganta 5 mm, cordón de 1 500 mm. El manual publica el factor de concentración de tensiones de la barra, 10,3. Se corre con el mismo elemento, el mismo tipo de cordón y el mismo criterio de malla. Límite propuesto: 10 %, propio.

## 6. Esfuerzos: RISA V24
Son los 14 modelos V23 con un solo cambio: la cruz vertical del pórtico central pasa de 80×80×6,35 a 50×50×4,75 (barras M232 a M235 y M633 a M636; D-142). Corridos en RISA-3D 23 el 25 dic 2026. Comparación de máximos por barra, `leer_v24.py`:

| Barras | Cambio de axil más grande |
|---|---|
| Cruz vertical central (M234) | 13,0 a 9,1 kN |
| Columnas junto a la unión central (M2) | 19,5 a 21,1 kN |
| Pratt, larguero y riel | menor que 5 kN sobre 40 a 320 kN |

De 327 barras del puente con más de 3 kN, 11 suben más de 2 %. La mayor suba relativa es de 22,8 %, en la columna M14 (5,9 a 7,2 kN).

Con las cargas unitarias anteriores, el cordón más cargado de NS-10 pasa de 0,611 a 0,599 en la punta y el de NS-1 no cambia (0,444 y 0,445).

## 7. Qué hay que aprobar
1. Los criterios de § 2, en especial los límites propios: 2 % en la reacción (§ 2) y 10 % en el control (§ 5).
2. Los tres modelos de § 3, con la excepción del riel en NS-10.
3. El alcance de § 4: elástico lineal, sin contacto ni pretensado.
4. V24 como corrida vigente del puente.

Aprobado esto, se corre primero el control de § 5, después estos tres nudos, y con el mismo método se arman los restantes: NS-7a, NS-7b, NS-8, NS-9 y NS-10 inferior.

## Reproducir
`python mesh.py <STEP> <contornos.json> <malla.med> <h> <H>` con h/H de 4/32, 2,83/22,6 y 2/16. En NS-2 la malla media usa 2,8/22,6: con 2,83 un elemento curvo queda invertido y el programa la rechaza. Figura: `armado.py`.

## Lectura de tensiones como IDEA StatiCa (Fede, 25 dic: investigar IDEA en lugar de CIDECT)

Documentación de IDEA StatiCa leída el 25 dic 2026:
| Tema | IDEA StatiCa | Estos modelos | Página |
|---|---|---|---|
| Chapas | Cáscara de 4 nodos, elementos de 10 a 50 mm | Sólidos, 3 mm en cordones y 6 mm en el resto | [malla](https://www.ideastatica.com/support-center/plate-model-and-mesh-convergence) |
| Material | Elastoplástico, límite de 5 % de deformación plástica | Elástico lineal | [fundamentos](https://www.ideastatica.com/support-center/theoretical-background/general-theoretical-background) |
| Cordón | Elemento elastoplástico en la garganta, unido por ecuaciones; controla el elemento más cargado, con los picos redistribuidos | Sólido propio; se lee la fuerza del cordón | [soldaduras](https://www.ideastatica.com/support-center/welds) |
| Fatiga | Tensión nominal en una sección a 1,5 catetos del pie del cordón; el usuario la compara con la norma | Se adopta la misma sección | [fatiga](https://www.ideastatica.com/support-center/fatigue-analysis-type) |
| Punto caliente | Declara que su modelo no sirve para eso y recomienda un submodelo aparte, de cáscara o sólidos | No se informa como verificación | [límites](https://www.ideastatica.com/support-center/limitations-for-hot-spot-stress-hss-fatigue-analysis) |

Consecuencia: en fatiga se lee la tensión nominal a 1,5 catetos del pie, que es la que pide AISC 360-22 Apéndice 3. El método de punto caliente (CIDECT 8) deja de ser criterio de lectura y su diferencia en paredes de tubo queda registrada, sin resolver, en `validacion-nudo-t/`.
A verificar: el control directo es comparar, en los tres nudos, fuerza por cordón y tensión nominal contra el modelo de IDEA con las mismas cargas.

**Controles según el detalle (25 dic):** punta de cartela, caso IIW (`validacion-iiw/`, dentro del 1 %). Pared de tubo con cartela, nudo en K de Ladendorf 2024 (`validacion-nudo-k/`): reproduce la tendencia, no cumple el límite de 10 %. Por eso la tensión pegada a la unión en la pared de un tubo se informa como abierta y no se usa para verificar. CIDECT 8 no cubre los nudos del puente.
