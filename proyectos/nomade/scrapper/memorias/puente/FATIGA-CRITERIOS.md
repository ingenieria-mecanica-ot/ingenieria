# Fatiga del puente: revisión de criterios (17 dic 2026, actualizado el 22 dic)

Estado: **criterio aprobado y cálculo hecho** (23 dic 2026), a la espera de dos definiciones: momentos de extremo de las diagonales en fatiga (D-107) y chapas de las juntas de deslizamiento crítico (D-133). Rige la sección «Criterio vigente de ciclos y rango»; las secciones 2 a 6 quedan como antecedente.

Lecturas del 17 dic: ANSI/AISC 360-22, Apéndice 3 completo (3.1 a 3.6) y tabla A-3.1, secciones 1 a 8, en texto. El 22 dic se vieron las figuras de la tabla A-3.1 (páginas impresas 16.1-210 a 16.1-229): los casos de §3 están confirmados contra la figura. ISO 5049-1:1994 §7.1 a §7.3 y textos de la tabla 18 (casos 023, 123, 351 a 354, 451 a 453).

## 1. Cómo mide cada norma

| Tema | ISO 5049-1 §7 | AISC 360-22, Apéndice 3 |
|---|---|---|
| Qué se compara | La tensión máxima $\sigma_{max}$ contra $\sigma_D$ | El rango $\Delta\sigma$ contra $F_{SR}$ |
| Cómo entra el mínimo | Por $\kappa = \sigma_{min}/\sigma_{max}$ (§7.2.2) | Por la resta. Con inversión de signo, suma de módulos (3.1) |
| Cargas | Fuerzas del caso I (§7.1) | Cargas cíclicas de servicio, análisis elástico (3.1, 3.2) |
| Cantidad de ciclos | Tres clases: A hasta $2\cdot10^5$, B hasta $6\cdot10^5$, C por encima (§7.2.1) | Entra directo en la fórmula, $n_{SR}$ (ec. A-3-1M) |
| Detalle | Ocho casos, W0 a K4 (tabla 18) | Categorías A a G (tabla A-3.1) |
| Umbral | No verifica por debajo de $2\cdot10^4$ ciclos | Ídem; además, si $\Delta\sigma < F_{TH}$ no hace falta seguir |
| Concentradores | Los cubre el caso | Tensión nominal, sin factores de concentración (3.2) |
| Tope | — | Tensión máxima cíclica $\le 0{,}66\,F_y$ (3.1) |
| Bulones pretensados | Los de fricción conformes a §6.3 no se verifican (§7.3) | Tracción: categoría G (caso 8.5), con el 20 % de la carga cíclica si están pretensados (3.4) |

La clase de la ISO (A, B, C) y la clasificación FEM no intervienen en AISC. En AISC la cantidad de ciclos pesa mucho más: $F_{SR}$ varía con $n_{SR}^{-1/3}$.

## 2. Planteos del responsable y resultado de la lectura

| Planteo | Resultado | Fuente |
|---|---|---|
| El rango es módulo de máximo más módulo de mínimo | Correcto en AISC cuando hay inversión de signo. En la ISO no se usa rango: se usa $\kappa$ | AISC App. 3.1; ISO §7.2.2 |
| La referencia en cero infla el rango: el puente ya está cargado por peso propio | Correcto. El peso propio está en el máximo y en el mínimo y se cancela. El mínimo es otra posición del carro con todas las cargas permanentes, no el estado vacío | AISC App. 3.1 («applied cyclic load»); ISO §7.1 |
| El ciclo es una pasada del carro: máximo con el carro sobre la barra, mínimo con el carro lejos | Coincide con las dos normas, que cuentan repeticiones de la tensión en cada pieza | ISO §7.2.1; AISC App. 3.3 ($n_{SR}$) |
| Las barras que entran en la cartela son el caso 023 (K0), no K4 | A lo largo del cordón no es K4, de acuerdo. Pero el 023 pide **tope en doble bisel más filete**. Con filete solo, sin bisel, el caso escrito es el **123 (K1)** | ISO tabla 18 |
| Cartela sobre la cara del tubo: ¿352 (K3) o 452 (K4)? | Misma solicitación (flexión y corte). **352 = cordón continuo en doble bisel (soldadura en K, con penetración). 452 = doble filete, sin bisel.** Las cartelas del puente llevan filete de 6 mm: hoy es el 452 (K4) | ISO tabla 18 |
| Las curvas se dividen entre perfil y material de aporte | En tensión normal no: tablas 19 a 21 valen para el metal base y la soldadura, por caso y por acero. En corte sí hay valores aparte para la soldadura: tablas 22 a 24. No hay curva por electrodo | ISO §7.3 |
| En AISC, material sin soldar: «clase C seguro» | El material liso es **A** (caso 1.1). C es para rebajes con radio (1.3, 1.4) y para barras con agujeros con bulón pretensado (1.5) | AISC tabla A-3.1 |
| El 8.2(b) aplica a los filetes de cartelas | Sí, el caso es el **8.2**: corte en la garganta de cualquier filete, categoría F, ec. A-3-2M. La figura (b) es exactamente el filete longitudinal de una chapa en te: la cita del responsable es correcta | AISC tabla A-3.1 |
| Secciones 3, 5, 6 y 7 | Ver §3. Falta la **sección 4**, que es la que describe el extremo de una barra soldada con filetes longitudinales | AISC tabla A-3.1 |

## 3. Categorías de AISC candidatas para los detalles del puente

Confirmadas con las figuras el 22 dic. Falta la aprobación del responsable. Ninguna está aplicada.

| Detalle del puente | Caso | Categoría | $F_{TH}$ |
|---|---|---|---|
| Barra lejos de toda soldadura | 1.1 | A | 170 MPa |
| Chapa o alma con agujeros y bulón pretensado, sección neta (2.2 solo sin inversión de carga) | 1.5 o 2.2 | C o B | 69 o 110 MPa |
| Chapas de unión de deslizamiento crítico, sección bruta (obligatoria si la carga se invierte) | 2.1 | B | 110 MPa |
| **Extremo de la barra soldada a la cartela con filetes longitudinales** (metal base, espesor hasta 13 mm) | **4.1** | **E** | 31 MPa |
| Cartela traccionada contra la cara del tubo con par de filetes: pie del cordón | 5.7 | C | 69 MPa |
| Ídem, raíz del cordón: $R_{FIL} = 0{,}94$ con filete de 6 mm y chapa de 6,35 mm | 5.7 | C″ | sin umbral |
| **Cordón o columna con la cartela soldada encima** (largo mayor de 100 mm, espesor hasta 20 mm, sin radio) | **7.1** | **E** | 31 MPa |
| Ídem con radio de transición amolado mayor de 50 mm | 7.2 o 6.4 | D | 48 MPa |
| Garganta de cualquier filete a corte | 8.2 | F | 55 MPa |
| Bulón a tracción | 8.5 | G | 48 MPa |
| Refuerzos soldados sobre el ala del riel HEB, en sus extremos: más angostos que el ala, o más anchos con cordón de extremo | 3.5 o 3.6 | E | 31 MPa |
| Ídem, más anchos que el ala y **sin** cordón de extremo | 3.7 | **E′** | 18 MPa |

Lectura común a las dos normas: **el tramo corrido del cordón casi no penaliza; penaliza donde termina** (fin del filete de la barra, extremos de la cartela sobre el tubo). En la ISO son los casos de extremo (345 o 449 en la chapa, 443 en el tubo, 442 en el cordón); en AISC, los casos 4.1 y 7.1, categoría E.

Rango admisible de AISC según la cantidad de ciclos (ec. A-3-1M y A-3-2M, por código):

| $n_{SR}$ | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| $2{,}43\cdot10^5$ | 324 | 254 | 182 | 144 | 115 | 93 MPa |
| $7{,}28\cdot10^5$ | 225 | 176 | 126 | 100 | 80 | 78 MPa |
| $2{,}19\cdot10^6$ | 170 | 122 | 87 | 69 | 55 | 65 MPa |

## 4. Qué de lo hecho hay que revisar

1. **Cantidad de ciclos.** Definida el 22 dic, ver §6. Quedan sin efecto $7{,}28\cdot10^5$ (D-52) y $2{,}19\cdot10^6$ (auditoría del 15 dic).
2. **Filetes longitudinales barra–cartela.** Se clasificó su componente normal como 451 (K4, unión en cruz). El metal base a lo largo del cordón es 123 (K1) y no estaba verificado como tal. A rehacer con las figuras a la vista.
3. **Casos de extremo** (345 o 449, 443, 442): gobiernan los resultados actuales. Se mantienen como candidatos, pero cada uno se confirma con el responsable frente a la figura de la tabla 18.
4. **Cartela sobre el tubo: 452 (K4)** por ser filete. Pasar a 352 (K3) exige bisel doble, que no se hará en lo fabricado.
5. **Mínimo del ciclo.** Las memorias ya toman máximo y mínimo entre las 7 posiciones del carro dentro de una misma combinación (D-111), con peso propio en los dos: no usan referencia en cero. Coincide con el planteo. Queda por confirmar que las 7 posiciones contienen el máximo y el mínimo de cada barra.
6. **AISC no estaba aplicada** a la fatiga: regía solo la ISO (decisión del 15 dic). Resuelto el 22 dic (D-122): AISC Apéndice 3 rige, ISO de control.
7. **IDEA StatiCa:** el estado de referencia tiene que ser la posición del carro que da el mínimo, con las cargas permanentes, y la tensión tiene que ser nominal (AISC App. 3.2).

## 5. Preguntas para el arranque

1. ~~Norma que rige~~: AISC 360-22 Apéndice 3, con ISO 5049-1 §7 de control (D-122, 22 dic).
2. ~~Ciclos por pieza~~: ida y vuelta del carro (§6).
3. ¿Se corre o se exporta algo más de RISA para tener el máximo y el mínimo de cada barra, o alcanzan las 7 posiciones?
4. Casos de extremo de la ISO y casos 4.1 y 7.1 de AISC: revisión conjunta frente a las figuras.
5. Flujo en IDEA StatiCa: qué estados de carga se cargan y cuál es la referencia.
6. Pretensión: el proyecto usa 155 kN; la tabla J3.1M pide 179 kN para M20 del grupo 150 (10.9). Con menos pretensión que la de la tabla, el Apéndice 3.4 asigna toda la carga a los bulones traccionados (no el 20 %). Los casos 1.5, 2.1 y 2.2 también suponen junta pretensada: definir cómo se tratan.


## 6. Ciclo de fatiga definido por el responsable (22 dic 2026)

**Criterio:** un ciclo es la ida y vuelta del carro. El puente siempre está cargado: con el carro a la izquierda cada barra tiene una tensión, a la derecha otra, y al volver recupera la inicial. Arranques y frenados de carro y puente entran como carga, no como ciclos.

**Cantidad:** recorrido del carro en la vida, 1886 km, y carrera, 18,04 m (`operacion/REQUISITOS.md`).

$$n = \frac{1886\,000}{2 \cdot 18{,}04} = 5{,}2\cdot10^4 \text{ idas y vueltas}$$

Las $2{,}43\cdot10^5$ barridas de D-52 correspondían a excavar mientras el carro barre. Hoy el carro excava quieto, y esa cuenta no representa la operación.

**Lectura en RISA V22** (`ciclos_fatiga.py`, caso I ÷ 1,5, 7 posiciones, tensión nominal en la barra, las dos variantes):

- Los puntos con el máximo cerca del centro ven dos rangos por ida y vuelta. Con dos rangos iguales, $n = 1{,}05\cdot10^5$. Se lee punto por punto.
- Rango nominal mayor: riel 78 MPa, montantes 68, larguero 58, diagonales 41, cruces 33.
- **Excavación, arranques y frenados con el carro quieto:** hasta 16, 9 y 4 MPa. Quedan por debajo del umbral de la categoría E (31 MPa) y de la E′ (18 MPa). La norma no pide evaluar un rango menor que el umbral (Apéndice 3.1): confirma que no se cuentan. Es tensión de barra; se repite en cada detalle con su propia sección.

| $n$ | A | B | C | D | E | E′ | F |
|---|---|---|---|---|---|---|---|
| $5{,}2\cdot10^4$ | 541 | 424 | 303 | 241 | 191 | 135 | 120 MPa |
| $1{,}05\cdot10^5$ | 429 | 336 | 241 | 191 | 152 | 107 | 107 MPa |

Tope aparte: tensión máxima cíclica hasta $0{,}66F_y$. Para la ISO de control corresponde la clase A (tabla 19).

**Abierto.** (a) Las 7 posiciones pueden no contener el pico local del riel bajo cada rueda ni la cantidad de ruedas que pasan. (b) En los montantes el máximo aparece en una sola posición: falta saber si entre posiciones hay un valor mayor.

## 7. Qué categoría lleva cada cordón y cada bulón (aprobada, D-133)

Cada fila es un punto distinto, con su tensión. No se traslada la categoría de una fila a otra.

| Dónde | Qué tensión se usa | AISC | ISO, control |
|---|---|---|---|
| Barra, justo donde terminan los filetes que la unen a la cartela | $N/A + M/W$ de la barra | 4.1, E | 123 (K1) en el tramo corrido; caso del extremo a confirmar |
| Garganta de esos filetes | Corte: fuerza de la barra sobre el área de garganta | 8.2, F | Corte en la soldadura, tablas 22 a 24 |
| Cartela, en la sección de Whitmore | Fuerza de la barra sobre esa sección | 4.1, E | Extremo sobre la chapa, a confirmar |
| Cordón o columna, en los extremos de la cartela | $N/A + M/W$ **de esa barra**, no la fuerza de la cartela | 7.1, E | 442 o 443 |
| Cartela contra el tubo, donde tracciona | Normal en el borde de la cartela | 5.7, C (pie) y C″ (raíz) | 452 (K4) con filete |
| Garganta de ese filete | Corte en la garganta | 8.2, F | Tablas 22 a 24 |
| Chapa o barra con agujeros, junta pretensada | Neta | 1.5, C | W1 o W2 |
| Chapas de una junta de deslizamiento crítico | Bruta; de control, neta | 2.1, B; de control 1.5, C | W1 o W2 |
| Bulón a corte en junta de fricción | No se verifica a fatiga | — | §7.3 |
| Bulón a tracción (bridas) | Tracción más palanca sobre el área neta | 8.5, G | — |

## Criterio vigente de ciclos y rango (22 dic, D-125, D-127 y D-128 en el PR 48)
Reemplaza el conteo del §6. Fede aprobó la metodología en el hilo «Definir ciclos de fatiga del puente». Detalle en `operacion/ciclos/README.md` del PR 48.
- **Rango:** máximo menos mínimo del mismo punto entre las 7 posiciones del carro y todos los estados del caso I (LC 8 a 17), dividido 1,5. Modifica D-111.
- **Ciclos:** $n = 1,05\cdot10^5$. Si el rango de la pasada con el carro quieto supera 0,25 del total, $n = 1,2\cdot10^6$ con el rango total.
- **Simetría:** cada barra y unión toma máximo y mínimo entre sus posiciones y las de su simétrica. Si una unión de la derecha queda con uso mayor de 0,9, se pide la corrida.
- **Pasadas en la vida:** $1,0\cdot10^6$. Los 1886 km del §6 quedan reemplazados (862 a 948 km). Falta pasarlo a `lib/base.py` (`ciclos()`) y a la memoria de UA-5 cuando se calcule la fatiga.
- **Pretensado de los M20 en uniones con fatiga:** 179 kN (D-126, PR 48); sin fatiga siguen en 155 kN. Corte con categoría B o C sobre la chapa; tracción con categoría G y el 20 % de la fuerza cíclica. UA-6 cambia de signo: deslizamiento crítico.

### Uniones abulonadas cuya fuerza cambia de signo en el ciclo
Servicio (÷ 1,5), por instancia y con su simétrica; `signos_uniones.py`. Tensores; Pistón difiere hasta 1 kN.

| Unión | Fuerza principal [kN] | Cambia de signo | Componentes que sí cambian [kN] |
|---|---|---|---|
| UA-1 y UA-3, larguero inferior | Tracción 95 a 216 | No | Corte vertical +14 / −12; lateral ±3 |
| UA-2 y UA-4, riel superior | Compresión 95 a 216 | No | Corte vertical ±20; lateral ±3 |
| UA-5, brida BLT | Vertical 15 a 48 hacia la testera | No | Longitudinal +8 / −9; lateral +3 / −9 |
| UA-6, brida BS | Vertical 72 hacia la testera, 16 de arranque | **Sí** | Vertical, lateral +22 / −3 |
| UA-7, brida BSR | Axil del refuerzo, siempre compresión | No | Ninguna (con el refuerzo solo a axil, D-124; posición por definir) |

Es la fuerza que llega a la unión, no la de cada bulón: en los grupos excéntricos el corte de cada bulón se verifica aparte.
