---
name: verificacion-uniones
description: Verificar una unión (abulonada, soldada, empalme, cartela, nudo de reticulado o de tubos, brida, unión roscada) por norma. Usar SIEMPRE antes de calcular o revisar bulones, cordones, chapas de unión, cartelas, cubrejuntas, nudos o roscas, y antes de opinar sobre cómo trabaja o cómo mejorar una unión.
---

# Verificación de uniones

Fuente: `.claude/rules/normas-de-trabajo.md` §3, §4 y §6. El entregable es una memoria: seguir también la skill `memoria-calculo`.

Una unión se verifica mal por dos motivos: se identifican mal las piezas y el camino de la carga, o se aplica una fórmula que no corresponde al caso. Las cuentas casi nunca son el problema. Por eso **no se calcula nada hasta tener escrita la ficha de la unión** (pasos 1 a 4).

## Qué normas y en qué orden
Lo fija el `CLAUDE.md` del subproyecto (tabla de normas). Esta skill no elige normas. Si el subproyecto no lo definió, se pregunta al responsable. Una norma rige; otra puede ir como control, lado a lado y rotulada. El procedimiento que sigue está escrito con la lógica de AISC 360 y del Steel Construction Manual, que es la que usan IDEA StatiCa y CalcBook; con otra norma cambian las cláusulas, no los pasos.

## Archivos de esta skill
- `reparto-de-fuerzas.md`: tabla de tipos de unión con el reparto de fuerzas y su cita. Se lee en el paso 3.
- `ejemplo-nudo-cartelas.md`: un nudo de reticulado con cartelas resuelto completo, con las cuentas, el porqué de cada paso, los errores típicos y la comparación con IDEA StatiCa. **Se lee antes de la primera unión de una tarea**: muestra el nivel de detalle y el razonamiento que se espera.
- `ejemplo-empalme-bulones.md`: un empalme abulonado con cubrejuntas resuelto: una vía por fuerza, grupo de bulones con excentricidad, agujero en la pieza más delgada, mínimos de un empalme a tope y comparación con IDEA StatiCa. **Se lee antes de la primera unión abulonada de una tarea.**

## Las cinco preguntas
Antes de cualquier fórmula, y por escrito:
1. ¿Qué barra pasa de largo y cuáles terminan en la unión? La que pasa es el apoyo.
2. ¿Por qué superficies pasa la fuerza de cada barra que termina, una tras otra, hasta la barra que pasa?
3. ¿A qué tipo conocido se parece cada tramo de ese camino?
4. ¿Qué fuerza y qué momento le toca a cada superficie, y cierra el equilibrio?
5. ¿Cuál es la pieza más delgada cargada fuera de su plano? Suele ser la que gobierna y la que se olvida.

## Paso 1. Inventario de piezas
Del CAD o STEP real, con los nombres del CAD. Una tabla con:
- **Barras**: perfil, material, y si pasa de largo por la unión o termina en ella.
- **Chapas**: función (cartela, cubrejunta de alma, cubrejunta de ala, placa de extremo, rigidizador, relleno, placa base), espesor y material.
- **Bulones**: diámetro, grado, cantidad, tipo de agujero y tipo de junta (ajustada, pretensada o de deslizamiento crítico).
- **Cordones**: tipo, cateto, largo medido (con despuntes y chaflanes) y posición.

Si falta una pieza en la tabla, falta en el cálculo. Antes de seguir se cuenta que estén todas las piezas del STEP que tocan la unión.

## Paso 2. Interfaces
Una interfaz es cada superficie por donde pasa fuerza de una pieza a otra. Para cada una se anota: qué piezas une, con qué (bulones, cordón o contacto) y qué puede transmitir.
- Una chapa es rígida en su plano y blanda fuera de él: transmite corte y fuerza normal en su plano; fuera del plano solo lo que su flexión permita.
- El contacto transmite solo compresión.
- Un grupo de bulones o de cordones transmite fuerza y momento en su plano.

Con las interfaces se dibuja el camino de la carga: de la barra al apoyo o a la otra barra, sin saltearse eslabones.

## Paso 3. Clasificar contra un tipo conocido
Cada unión, o cada parte de una unión compuesta, se asigna a un tipo del Manual. El tipo dice cómo se reparten las fuerzas. La tabla de tipos, con el reparto y su cita, está en `reparto-de-fuerzas.md` (misma carpeta): **leerla en este paso**.

- Una unión compuesta se descompone: por ejemplo, empalme del cordón + llegada de diagonales por cartela + llave entre columnas. Cada parte lleva su tipo.
- Si una parte no encaja en ningún tipo, se declara. El reparto que se proponga es una interpretación: se presenta al responsable antes de calcular (normas §4.1).

## Paso 4. Demanda: reparto de fuerzas
1. Esfuerzos de extremo de barra del modelo estructural, tal cual, de **una sola combinación** por chequeo.
2. Control de equilibrio del nudo con esos esfuerzos.
3. Reparto a las interfaces con la regla del tipo (paso 3). El resultado son fuerzas y momentos en cada interfaz.
4. Control: la suma de las fuerzas de las interfaces devuelve la carga aplicada.

Reglas del reparto:
- **Cada fuerza va por un solo camino o se reparte; nunca entera por dos caminos a la vez.** Si dos piezas pueden llevar la misma fuerza (cubrejunta y llave, alma y alas), se asigna con la regla del tipo. Cargar las dos con el total no es conservador: es un cálculo de otra unión.
- El reparto tiene que estar en equilibrio y cada pieza tiene que verificar con su parte (teorema del límite inferior, base de todo el diseño de uniones: AISC Design Guide 29 §1.2). Vale para estados límite dúctiles de resistencia.
- **Para fatiga el reparto no es libre**: la tensión real depende de las rigideces. Se usa el reparto del tipo, se declara, y si hay caminos en paralelo lo decide el responsable (elementos finitos o criterio aceptado).
- La compresión entre piezas terminadas a tope pasa por contacto, y la cubrejunta se dimensiona con el mínimo de la norma.
- Las excentricidades se cuentan: entre el eje de la barra y el baricentro del grupo, y entre ejes de barras que no concurren.

**Ficha de la unión** (se escribe antes de calcular y abre la memoria): inventario, interfaces, tipo de cada parte con su cita, combinación, fuerzas por interfaz y control de equilibrio. Si el reparto no sale de un tipo del Manual, la ficha va al responsable.

## Paso 5. Estados límite
Cada eslabón del camino, todos sus modos de falla. La lista sale de la norma, no de la costumbre; un modo que no aplica se declara con el motivo. Lista de trabajo con ecuaciones: `herramientas/calcbook/metodologia/README.md` §3 (repo). En orden:
1. Barra: fluencia, rotura en área neta efectiva (retraso de cortante), pandeo si comprime.
2. Conector barra–chapa: bulón (corte, tracción, combinado, deslizamiento si corresponde), agujero (aplastamiento y desgarro) o cordón.
3. Chapa: fluencia y rotura a tracción (ancho de Whitmore), fluencia y rotura a corte, bloque de corte, compresión y pandeo, flexión.
4. Conector chapa–apoyo: igual que 2.
5. Apoyo: ala, alma o pared de tubo con carga concentrada. La cadena no termina en el cordón de soldadura: termina en la pieza que lo recibe.

Reglas:
- Chapas con axial, corte y momento a la vez: se verifican por resistencia con la interacción plástica del Manual (parte 9, ecuación 9-1), no sumando tensiones elásticas en las esquinas. La suma de tensiones es para fatiga.
- Todo cordón se verifica tres veces: el metal de aporte y el metal base de cada una de las dos piezas que une (AISC 360-22 J4.2; Manual, parte 9, ecuaciones 9-2 y 9-3). Una chapa con filete en las dos caras reparte su espesor entre los dos. El factor 1,25 de ductilidad es solo para el metal de aporte.
- Uniones roscadas: siempre el barrido de rosca.
- Una unión que no verifica no se produce.

## Paso 6. Detalle constructivo
Separaciones y distancias a bordes por la norma. Largo del bulón: la punta al ras de la tuerca o más afuera, sin que la caña lisa haga tope. Cateto mínimo y máximo. Garganta efectiva si hay luz de raíz. Comprobar en el CAD que entra la herramienta de apriete.

## Paso 7. Controles
- Norma de control del subproyecto, lado a lado y rotulada, con las mismas fuerzas de interfaz.
- Fatiga, si el subproyecto la pide: tensión nominal de cada detalle con la categoría leída en la norma, figura por figura.
- IDEA StatiCa, si existe el modelo (skill `ideastatica:connection-api`): se comparan las fuerzas por grupo de bulones y por cordón contra el reparto del paso 4. En cordones se compara con la «estimación de capacidad» (uso parejo), no con el pico del elemento más cargado. Una diferencia grande indica que el camino de carga supuesto no es el real: se revisa la ficha antes de seguir. IDEA es control del analítico, no lo reemplaza.
- Orden de magnitud: gobierna lo más delgado, lo más corto o lo más excéntrico.

## Errores que esta skill evita
| Error | Regla |
|---|---|
| Omitir una pieza que cruza la junta | Inventario contado contra el STEP (paso 1) |
| Dar el total de la fuerza a dos piezas en paralelo | Un camino o un reparto (paso 4) |
| Inventar un reparto sin tipo de referencia | Tipo del Manual con cita, o interpretación al responsable (paso 3) |
| Verificar chapas a resistencia sumando tensiones elásticas | Interacción plástica (paso 5) |
| Omitir un modo de falla | Lista de la norma, "no aplica" con motivo (paso 5) |
| Opinar sobre una mejora sin la ficha | Ficha primero, también para responder preguntas |

## Esquemas
Vista del plano de la junta con las piezas de atrás en relleno suave, zonas libres rayadas y bulones con su arandela; cotas desde bordes de chapa. Diagrama de fuerzas por interfaz en la ficha. Toda propuesta de cambio, con "HOY" al lado de "PROPUESTA".

## Citas
Antes de aplicar una cláusula se abre y se lee (skill `lectura-normas`). Las citas de `reparto-de-fuerzas.md` dicen dónde leer; no reemplazan la lectura.
