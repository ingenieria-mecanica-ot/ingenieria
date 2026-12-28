# Fatiga de uniones: procedimiento

Rev. 0 · 22 dic 2026. Complemento de la skill `verificacion-analitica`. Se usa **después** de cerrar la resistencia.

Qué norma rige la fatiga, y si otra va como control, lo fija el `CLAUDE.md` del subproyecto. Acá está el procedimiento y cómo lo pide cada norma. Lecturas: ANSI/AISC 360-22, Apéndice 3 con las figuras de la tabla A-3.1; ISO 5049-1:1994 §7.

## Paso 1. El ciclo y su cantidad
1. **El ciclo es la secuencia real de operación de la máquina**, de un estado hasta que ese estado se repite. En un puente con carro: el carro sale de un extremo, llega al otro y vuelve. La estructura nunca se descarga: el carro siempre está encima.
2. Las cargas de arranque, frenado y trabajo entran **en el valor** de la tensión, dentro de las combinaciones. No agregan ciclos de ese rango.
3. La cantidad sale de la operación (recorrido total, viajes), con su fuente. No se suman arranques ni maniobras al número de ciclos del rango principal.
4. **Se lee punto por punto cuántas veces aparece el rango en la secuencia.** Un punto que alcanza su máximo con la carga en un extremo tiene un rango por ida y vuelta. Uno que lo alcanza con la carga en el medio lo ve a la ida y a la vuelta: dos.
5. Las variaciones que ocurren con la carga quieta se controlan aparte: se comprueba que su rango quede por debajo del umbral $F_{TH}$ del detalle. Si alguna lo supera, se informa al responsable; no se suma por cuenta propia.

## Paso 2. Máximo y mínimo
- Los dos salen de la **misma combinación**, recorriendo las posiciones de la carga móvil. No se mezclan combinaciones ni se arma una envolvente.
- El peso propio está en los dos extremos. El mínimo es otra posición de la carga, no la estructura vacía.
- Cargas de servicio, sin mayorar. Si el modelo trae factores incluidos, se quitan y se muestra cuál.

## Paso 3. Tensión nominal en el detalle
- Se calcula con las fuerzas de interfaz de la ficha y la sección que cruza el detalle. Elástica, sin factor de concentración: el concentrador está en la categoría.
- Acá sí se suman tensiones: $N/A + M/W$. La interacción plástica es solo para resistencia.
- **El reparto de fuerzas no es libre**: rige la rigidez. Si hay caminos en paralelo, decide el responsable.
- Los efectos locales que la norma no define no se inventan: se declaran y quedan para elementos finitos si el responsable lo pide.

## Paso 4. Clasificar el detalle
Para cada cordón hay por lo menos tres lugares donde puede empezar la fisura: el metal base en el tramo corrido, el metal base donde el cordón **termina**, y la garganta. Cada uno lleva su caso. Se clasifica con la figura a la vista y se anota: qué dirección tiene la tensión respecto del cordón, si hay bisel o filete, si hay extremo, y el espesor. En la memoria va la figura redibujada con la fisura marcada.

El tramo corrido casi no penaliza; penalizan los extremos.

**Cada detalle lleva su categoría y su tensión.** No se aplica la categoría más desfavorable de la unión a todas las piezas: la categoría E de un extremo de cordón se compara con la tensión que hay en ese extremo, y la garganta con la suya. Tampoco se combina la tensión de un punto con la categoría de otro.

## Paso 5. Verificar

| | ISO 5049-1 §7 | AISC 360-22, Apéndice 3 |
|---|---|---|
| Se compara | $\sigma_{max}$ con $\sigma_D(\kappa)$ | $\Delta\sigma$ con $F_{SR}$ |
| Mínimo | $\kappa = \sigma_{min}/\sigma_{max}$ | Resta; con cambio de signo, suma de módulos |
| Ciclos | Clase A hasta $2\cdot10^5$, B hasta $6\cdot10^5$, C por encima | $n_{SR}$ en la fórmula |
| Tope | — | Tensión máxima $\le 0{,}66\,F_y$ |

$$F_{SR} = 6900\left(\frac{C_f}{n_{SR}}\right)^{0{,}333} \ge F_{TH} \quad \text{(A-3-1M)} \qquad F_{SR} = 690\left(\frac{1{,}5}{n_{SR}}\right)^{0{,}167} \ge 55\ \text{MPa} \quad \text{(A-3-2M, categoría F)}$$

En AISC, si $\Delta\sigma < F_{TH}$ no hace falta seguir.

## Casos de la tabla A-3.1 más usados (figuras vistas)

| Detalle | Caso | Categoría |
|---|---|---|
| Metal base sin soldar | 1.1 | A |
| Barra con agujeros: bulón pretensado / agujero abierto | 1.5 | C / D |
| Junta de deslizamiento crítico, sección bruta | 2.1 | B |
| Junta de aplastamiento con bulones **pretensados y sin inversión de carga**, sección neta | 2.2 | B |
| Metal base junto a un filete longitudinal continuo | 3.1 | B |
| Extremo de platabanda más angosta que el ala, ala hasta 20 mm | 3.5 | E |
| Extremo de platabanda más ancha que el ala, **con** cordón de extremo | 3.6 | E |
| Extremo de platabanda más ancha que el ala, **sin** cordón de extremo (ala hasta 20 mm) | 3.7 | **E′** |
| Extremo de barra soldada con filetes longitudinales, espesor hasta 13 mm | 4.1 | E |
| Chapa traccionada con filetes transversales: pie / raíz | 5.7 | C / C″ |
| Pie de filete transversal de un accesorio | 5.8 | C |
| Accesorio soldado, largo mayor de 100 mm y espesor hasta 20 mm, sin radio | 7.1 | E |
| Accesorio con radio de transición amolado mayor de 50 mm | 6.4 / 7.2 | D |
| Garganta de cualquier filete, a corte (incluye el filete longitudinal de una chapa en te) | 8.2 | F |
| Bulón a tracción | 8.5 | G |

## Bulones
- Con inversión del sentido de la carga, la junta tiene que ser de deslizamiento crítico (nota de la tabla A-3.1, que remite a RCSC §4.3).
- Tracción en bulones pretensados: AISC permite tomar el 20 % de la carga cíclica (Apéndice 3.4), solo si el agarre es todo de acero y la pretensión llega a la de la tabla J3.1M. Con una pretensión menor, la misma sección obliga a cargar los bulones con **toda** la fuerza y el momento, más el efecto palanca.

## Errores que evita
| Error | Regla |
|---|---|
| Contar arranques y maniobras como ciclos del rango principal | Secuencia real de operación (paso 1) |
| Aplicar la peor categoría a toda la unión | Cada detalle con la suya (paso 4) |
| Clasificar solo el cordón corrido | Los tres lugares (paso 4) |
| Elegir la categoría por la descripción, sin la figura | Figura a la vista (paso 4) |
| Usar el estado vacío como mínimo | Misma combinación, otra posición (paso 2) |
