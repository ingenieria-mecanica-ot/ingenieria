# Ejemplo resuelto: nudo de reticulado con cartelas

Rev. 0 · 16 dic 2026. Complemento de la skill `verificacion-analitica`. Muestra el razonamiento completo sobre una unión real, con el orden de un reporte de CalcBook (módulo de riostra con cartela soldada) y la comparación con IDEA StatiCa.

**Unión:** «Nudo 1» del puente recuperador del proyecto Nómade: nudo inferior intermedio del reticulado, sobre el larguero 120×120. **Norma:** AISC 360-22, LRFD. **Demanda:** combinación LE8 del reporte de IDEA StatiCa «NUDO 1» (20 nov 2026), para poder comparar. **Script:** `herramientas/calcbook/metodologia/ejemplo-nudo1/ejemplo.py` (repo `ingenieria`); todos los números de este ejemplo salen de ahí.

El ejemplo es didáctico. No reemplaza la memoria del nudo, que usa las combinaciones vigentes del modelo estructural.

---

## Paso 1. Inventario de piezas

| Pieza | Qué es | Sección o espesor | Material |
|---|---|---|---|
| Larguero | Cordón inferior. **Pasa de largo** por el nudo | Tubo 120×120×6,35 | Tubo, $F_y$ 205, $F_u$ 310 MPa |
| Columna | Montante vertical. Termina sobre la cara superior del cordón | Tubo 50×50×4,75 | Ídem |
| Diagonal izquierda y derecha | Diagonales del reticulado, a 43,6° del cordón. Terminan ranuradas sobre una cartela | Tubo 80×80×6,35 | Ídem |
| Transversal | Une los dos reticulados. Termina contra la cara lateral del cordón | Tubo 80×80×6,35 | Ídem |
| Cruces de piso (2) y cruz vertical | Arriostramientos. Terminan ranurados sobre cartelas | Tubo 50×50×4,75 | Ídem |
| Cartela G8 (2) | Chapa en el plano del reticulado, en el rincón entre el cordón y la columna | 6,35 mm | F-24, $F_y$ 235, $F_u$ 360 MPa |
| Cartelas G5 (2) y G3 | Chapas de las cruces, en el rincón cordón–transversal y transversal–columna | 6,35 mm | F-24 |
| Cordones | Todos filetes de 6 mm, electrodo E70 ($F_{EXX}$ 480 MPa) | — | — |

Espesor de diseño de los tubos: 0,93 del nominal (AISC 360-22 B4.2).

**Qué mirar:** qué barra pasa y cuáles terminan. La que pasa es el apoyo de las demás. Acá el cordón pasa; todo lo demás le entrega fuerza.

## Paso 2. Interfaces

Se sigue una barra por vez. Para la diagonal izquierda:

| N.º | Interfaz | Con qué | Qué transmite |
|---|---|---|---|
| 1 | Diagonal – cartela G8 | 4 filetes a lo largo de la ranura (2 paredes del tubo × 2 caras de la chapa), solape 79,7 mm | Fuerza axial de la diagonal, como corte a lo largo de los 4 filetes |
| 2 | Cartela G8 – cordón | Filete doble de 176,3 mm sobre la cara superior del cordón | Corte a lo largo del cordón y fuerza normal a la cara |
| 3 | Cartela G8 – columna | Filete doble de 134,5 mm sobre la cara de la columna | Corte a lo largo de la columna y fuerza normal a la cara |
| 4 | Columna – cordón | Filete perimetral | Lo que la columna trae, más lo que la cartela le entrega |

Camino de la carga: diagonal → 4 filetes → cartela → dos bordes soldados → pared del cordón y pared de la columna → cordón.

**Qué mirar:** la cartela tiene **dos bordes soldados**. Eso define el tipo (paso 3) y obliga a repartir (paso 4).

## Paso 3. Tipo de cada parte

| Parte | Tipo | Dónde está el método |
|---|---|---|
| Diagonal sobre cartela G8, cartela soldada a cordón y columna | Riostra con cartela de esquina. El cordón hace de «viga» y la columna de «columna» | Manual 15.ª, parte 13: método de la fuerza uniforme, y «análisis de uniones existentes» (13-10) |
| Cruces sobre G5 y G3 | Igual, con sus dos apoyos | Ídem |
| Columna y transversal contra el cordón | Nudo de tubos en T, sin cartela | AISC 360-22 capítulo K; Design Guide 24 |
| Pared del cordón o de la columna bajo el borde de una cartela | Chapa longitudinal sobre la cara de un tubo | Design Guide 24, tabla 7-2 |

Este ejemplo resuelve completa la primera fila. Las demás cartelas se resuelven igual; los tubos en T, con el capítulo K.

**Qué mirar:** una cartela con un solo borde soldado no es este tipo: toda la fuerza va a ese borde, con su excentricidad (caso especial 3 del método).

## Paso 4. Demanda: reparto en la cartela

### 4.1 Datos geométricos del método

Origen en el punto de trabajo: el cruce de los ejes del cordón, la columna y la diagonal. Todo se mide en el plano de la cartela, sobre el STEP.

| Símbolo | Qué es | Valor |
|---|---|---|
| $\theta$ | Ángulo de la diagonal **con el eje de la columna** | 90 − 43,6 = 46,4° |
| $e_b$ | Media altura del cordón (del punto de trabajo a la cara donde se suelda la cartela) | 60 mm |
| $e_c$ | Media altura de la columna | 25 mm |
| $\bar{\alpha}$ | Del frente de la columna al centro real del filete sobre el cordón | 98,15 mm |
| $\bar{\beta}$ | De la cara del cordón al centro real del filete sobre la columna | 77,25 mm |

**Error típico:** medir $\theta$ desde el cordón. En el Manual, $H = P\sin\theta$ y $V = P\cos\theta$ (ec. 13-7 y 13-9): $\theta$ se mide desde la columna.

### 4.2 Condición de fuerza uniforme

Para que ningún borde tenga momento tiene que cumplirse (Manual ec. 13-1):

$$\alpha - \beta\tan\theta = e_b\tan\theta - e_c$$

La cartela ya existe, así que sus centros reales $\bar{\alpha}$ y $\bar{\beta}$ no tienen por qué cumplirla. El Manual (13-10) indica qué hacer: el borde más rígido se lleva el momento que falta para el equilibrio. Aquí se toma como más rígido el borde sobre el cordón, que es la barra que pasa. Entonces $\beta = \bar{\beta}$ y se calcula el $\alpha$ ideal (ec. 13-15 y 13-16):

$$K = e_b\tan\theta - e_c = 60 \cdot 1{,}050 - 25 = 38{,}0\ \text{mm}$$

$$\alpha = K + \bar{\beta}\tan\theta = 38{,}0 + 77{,}25 \cdot 1{,}050 = 119{,}1\ \text{mm}$$

Como $\alpha \ne \bar{\alpha}$ (119,1 contra 98,15), el borde sobre el cordón lleva un momento.

### 4.3 Fuerzas en los bordes

Con $P$ = 84,0 kN (ec. 13-2 a 13-6 y 13-17):

$$r = \sqrt{(\alpha + e_c)^2 + (\beta + e_b)^2} = \sqrt{144{,}1^2 + 137{,}25^2} = 199{,}0\ \text{mm}$$

| Borde | Fuerza | Fórmula | Valor |
|---|---|---|---|
| Columna | Corte $V_c$ | $\beta P / r$ | 32,6 kN |
| Columna | Normal $H_c$ | $e_c P / r$ | 10,6 kN |
| Cordón | Normal $V_b$ | $e_b P / r$ | 25,3 kN |
| Cordón | Corte $H_b$ | $\alpha P / r$ | 50,3 kN |
| Cordón | Momento $M_b$ | $V_b(\alpha - \bar{\alpha})$ | 0,53 kN·m |

### 4.4 Control de equilibrio

- A lo largo del cordón: $H_b + H_c$ = 50,3 + 10,6 = 60,8 kN = $P\sin\theta$. Cierra.
- A lo largo de la columna: $V_b + V_c$ = 25,3 + 32,6 = 57,9 kN = $P\cos\theta$. Cierra.

**Qué mirar:** si no cierra, no se sigue. Y cada fuerza aparece una sola vez: lo que va a la columna no se le carga también al cordón.

## Paso 5. Estados límite, eslabón por eslabón

Capacidad del filete de 6 mm por unidad de largo, que se usa en tres chequeos (AISC 360-22 J2-4, tabla J2.5):

$$\phi r_n = 0{,}75 \cdot 0{,}60 \cdot F_{EXX} \cdot \frac{w}{\sqrt{2}} = 0{,}75 \cdot 0{,}60 \cdot 480 \cdot 4{,}24 = 916\ \text{N/mm}$$

### Eslabón 1. La diagonal

| Chequeo | Cómo se piensa | Cuenta | Uso |
|---|---|---|---|
| Fluencia en área bruta (D2-1) | Toda la sección tira | $0{,}90 \cdot 205 \cdot 1651$ = 304,7 kN | 0,28 |
| Rotura en área neta efectiva (D2-2, tabla D3.1 caso 5) | La ranura quita área, y la fuerza entra solo por dos paredes: retraso de cortante. $U = 1 - \bar{x}/l$ con $\bar{x}$ = 25,8 mm y $l$ = 79,7 mm | $U$ = 0,676; $A_n$ = 1553; $A_e$ = 1049 mm²; $0{,}75 \cdot 310 \cdot 1049$ = 244,0 kN | 0,34 |
| Corte de las paredes del tubo junto a los filetes (J4-3, J4-4) | La fuerza sale del tubo por 4 planos de corte de largo igual al solape | $A$ = 4 · 79,7 · 5,91 = 1883 mm²; fluencia 231,6 kN, rotura 262,6 kN | 0,36 |

### Eslabón 2. Filetes diagonal–cartela

Fuerza axial centrada en 4 filetes paralelos a la fuerza:

$$q = \frac{84\,000}{4 \cdot 79{,}7} = 263\ \text{N/mm} \le 916\ \text{N/mm} \quad\Rightarrow\quad 0{,}29$$

### Eslabón 3. La cartela

| Chequeo | Cómo se piensa | Cuenta | Uso |
|---|---|---|---|
| Fluencia a tracción en la sección de Whitmore (J4-1) | La fuerza se abre a 30° desde el inicio de los filetes: $80 + 2 \cdot 79{,}7 \cdot \tan 30°$ = 172 mm. Se recorta en el borde libre de la chapa: quedan 159,7 mm | $0{,}90 \cdot 235 \cdot 159{,}7 \cdot 6{,}35$ = 214,5 kN | 0,39 |
| Bloque de corte (J4-5) | Se arranca el rectángulo de chapa que abraza el tubo: dos planos de corte de 79,7 mm y uno de tracción de 80 mm | $A_{gv}$ = 1012; $A_{nt}$ = 508 mm²; $\phi R_n$ = 244,2 kN | 0,34 |
| Pandeo, si la diagonal comprime (J4.4) | Franja de Whitmore como columna, largo libre 77,4 mm del extremo del tubo al borde soldado, $K$ = 0,5 | $KL/r$ = 21,1 ≤ 25: rige fluencia, 214,5 kN | 0,39 con 84 kN |
| Bordes soldados, con axial, corte y momento (Manual ec. 9-1) | Cada borde como sección rectangular con interacción plástica | Cordón 0,07; columna 0,01 | 0,07 |

Rotura a tracción de la cartela (J4-2): no aplica, la chapa no tiene agujeros en la sección de Whitmore.

### Eslabón 4. Filetes de los bordes de la cartela

Fuerza por unidad de largo en cada filete (son 2 por borde). El Manual (13-11) pide diseñar con el mayor entre el pico y 1,25 veces el promedio:

| Borde | Normal | Corte | Momento | Pico | Promedio | De diseño | Uso |
|---|---|---|---|---|---|---|---|
| Cordón, $l$ = 176,3 mm | 71,8 | 142,6 | 51,3 | 188,4 | 159,7 | 199,6 N/mm | 0,22 |
| Columna, $l$ = 134,5 mm | 39,2 | 121,2 | 0 | 127,4 | 127,4 | 159,2 N/mm | 0,17 |

Normal: $N/(2l)$. Corte: $V/(2l)$. Momento: $6M/(2l^2)$. Pico: $\sqrt{(q_N + q_M)^2 + q_V^2}$.

Metal base junto a esos filetes (AISC 360-22 J4.2, ecuación J4-4; Manual, parte 9, ecuaciones 9-2 y 9-3). Se compara con el pico, sin el 1,25, que es un factor de ductilidad del metal de aporte:

| Borde | Pico | Cartela: $\tfrac12 \cdot 0{,}75 \cdot 0{,}6 \cdot 360 \cdot 6{,}35$ = 514 N/mm | Pared del tubo: $0{,}75 \cdot 0{,}6 \cdot 310 \cdot 0{,}93\,t$ |
|---|---|---|---|
| Cordón | 188,4 N/mm | 0,37 | 824 N/mm, 0,23 |
| Columna | 127,4 N/mm | 0,25 | 616 N/mm, 0,21 |

La cartela lleva un filete por cara y reparte su espesor entre los dos: por eso su metal base gobierna el borde (0,37), no el cordón de soldadura (0,22).

### Eslabón 5. Las paredes de los tubos que reciben a la cartela

La fuerza normal de cada borde empuja o tira de la cara de un tubo. Es una chapa longitudinal sobre la cara de un tubo rectangular (Design Guide 24, tabla 7-2): plastificación de la pared por líneas de fluencia.

| Pared | Fuerza normal | Capacidad | Uso |
|---|---|---|---|
| Cara superior del cordón 120×120 | $V_b$ = 25,3 kN | 50,8 kN ($Q_f$ = 0,97) | **0,50** |
| Cara de la columna 50×50 | $H_c$ = 10,6 kN | 41,8 kN | 0,25 |

**Qué mirar:** este eslabón es el que más se olvida y acá es el que gobierna. La cartela y sus cordones sobran; la pared delgada del tubo no.

## Resumen

| Eslabón | Chequeo | Demanda | Capacidad | Uso |
|---|---|---|---|---|
| Diagonal | Fluencia | 84,0 kN | 304,7 kN | 0,28 |
| Diagonal | Rotura con retraso de cortante | 84,0 kN | 244,0 kN | 0,34 |
| Diagonal | Corte de paredes | 84,0 kN | 231,6 kN | 0,36 |
| Filetes diagonal–cartela | Corte del filete | 263 N/mm | 916 N/mm | 0,29 |
| Cartela | Whitmore | 84,0 kN | 214,5 kN | 0,39 |
| Cartela | Bloque de corte | 84,0 kN | 244,2 kN | 0,34 |
| Cartela | Bordes (interacción) | — | — | 0,07 |
| Filetes cartela–cordón | Pico o 1,25 × promedio | 199,6 N/mm | 916 N/mm | 0,22 |
| Filetes cartela–columna | Ídem | 159,2 N/mm | 916 N/mm | 0,17 |
| Metal base de la cartela, borde del cordón | Rotura por corte junto al filete | 188,4 N/mm | 514 N/mm | 0,37 |
| Metal base de la cartela, borde de la columna | Ídem | 127,4 N/mm | 514 N/mm | 0,25 |
| **Pared del cordón** | **Plastificación** | **25,3 kN** | **50,8 kN** | **0,50** |
| Pared de la columna | Plastificación | 10,6 kN | 41,8 kN | 0,25 |

Gobierna la pared del cordón bajo la cartela. Tiene sentido físico: es la pieza más delgada cargada fuera de su plano.

## Paso 7. Comparación con IDEA StatiCa

IDEA informa por cada cordón dos valores: el uso del elemento más cargado (Ut, pico) y la «estimación de la capacidad del cordón» (Utc), que es el uso con todo el cordón trabajando parejo. El reparto a mano se compara con el segundo, que acá se llama promedio. Los largos de cordón del modelo de IDEA son algo menores que los del STEP, así que se corrige por largo.

| Cordón | A mano, promedio | A mano, con el largo de IDEA | IDEA, promedio | IDEA, pico |
|---|---|---|---|---|
| Diagonal–cartela (4 filetes) | 0,29 | 0,31 (75 mm) | 0,30 a 0,37 | 0,50 a 0,59 |
| Cartela–cordón | 0,17 | 0,20 (154 mm) | 0,24 a 0,26 | 0,43 a 0,44 |
| Cartela–columna | 0,14 | 0,15 (124 mm) | 0,16 | 0,32 |

Lectura:
- El reparto entre cordón y columna del método coincide con el de IDEA en la columna y queda algo por debajo en el cordón. El camino de carga está bien identificado.
- El pico de IDEA es una concentración local del modelo de elementos finitos. La norma la cubre con el 1,25 y con la ductilidad del cordón; no se compara contra el promedio.
- IDEA no da un número para la pared del cordón: verifica las chapas por deformación plástica (0,3 % contra 5 %). El chequeo a mano de la pared agrega información que el reporte no muestra.

## Lo que enseña el ejemplo

1. Primero se decide qué barra pasa y cuáles terminan.
2. Una cartela con dos bordes soldados se reparte con el método de la fuerza uniforme, con $\theta$ medido desde la columna.
3. En una cartela existente los centros reales no cumplen la condición: el borde más rígido lleva el momento.
4. El equilibrio se controla antes de verificar nada.
5. La cadena tiene cinco eslabones y termina en la pared del apoyo, no en el cordón de soldadura.
6. Lo que gobierna suele ser lo más delgado cargado fuera de su plano.
7. IDEA confirma el reparto por el uso promedio de cada cordón, no por el pico.
8. Un cordón son tres chequeos: el metal de aporte y el metal base de las dos piezas. En una chapa fina con filete en las dos caras, gobierna la chapa.

La memoria completa de este ejemplo, en formato C y con los esfuerzos del modelo estructural, se genera con `herramientas/calcbook/metodologia/ejemplo-nudo1/memoria.py` (repo).

## Lectura de las cláusulas

Manual AISC 15.ª ed., partes 9 y 13 (13-3 a 13-11, 9-3 y 9-4) y Design Guide 29 §1.2: leídos el 16 dic 2026. AISC 360-22 D2, D3 (tabla D3.1), J2.4, J4.1 a J4.5 y capítulo K, y Design Guide 24 tabla 7-2: leídos el 13–15 dic 2026 en el mismo proyecto. Antes de usar una de estas cláusulas en una memoria se vuelve a abrir el texto.
