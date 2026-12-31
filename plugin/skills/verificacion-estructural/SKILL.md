---
name: verificacion-estructural
description: Dimensionar y verificar por norma, con cálculo analítico, todo lo que forma parte de una estructura de acero. Uniones (abulonada, soldada, empalme, cartela, nudo, brida, rosca, pasador, placa base), perfiles y barras, chapas, nervios, asientos y cargas puntuales sobre un ala, un alma o una pared. Incluye cómo leer la tensión en cada punto de una sección y el círculo de Mohr. Usar SIEMPRE antes de definir un bulón, un cordón, un espesor o un nervio de la estructura, antes de pasar una unión de RISA a SolidWorks, y antes de calcular, revisar u opinar sobre cómo trabaja. Para soportes, tapas, guardas y agregados, verificacion-piezas; para lo que gira o transmite par, calculo-mecanismos.
---

# Verificación estructural

Fuente: `.claude/rules/normas-de-trabajo.md` §3, §4 y §6. El entregable es una memoria: seguir también la skill `memoria-calculo`.

**Tres skills de cálculo, una por tema:**
- `verificacion-estructural` (esta): lo que está en el camino de carga de la estructura. Decide la norma de acero.
- `verificacion-piezas`: soportes, tapas, guardas y agregados, sin función estructural clara.
- `calculo-mecanismos`: lo que gira o transmite par.

Un trabajo puede usar más de una: cada pieza va con la suya. **Si se calcula una unión**, se sigue esta página desde acá. **Si se calcula un perfil o una chapa suelta**, se lee «Piezas de la estructura», más abajo.

Una unión se verifica mal por dos motivos: se identifican mal las piezas y el camino de la carga, o se aplica una fórmula que no corresponde al caso. Las cuentas casi nunca son el problema. Por eso **no se calcula nada hasta tener escrita la ficha de la unión** (pasos 1 a 4).

## Dónde entra en el flujo
Orden de todo proyecto nuevo (Fede, 28 dic 2026):
1. **RISA-3D**: ejes, cargas, combinaciones y perfiles.
2. **Cálculo analítico (esta skill)**: con esos esfuerzos se dimensionan chapas, espesores, bulones y cordones, a resistencia y a fatiga.
3. **SolidWorks**: se dibuja con la lista de medidas del paso 2. Ninguna chapa, bulón ni cordón llega al CAD sin su cuenta.
4. **IDEA StatiCa y FEA**: control, con la geometría del STEP y las mismas cargas. IDEA StatiCa en todas las uniones; FEA solo en la más exigida de cada tipo, en lo que la norma no cubre y donde la memoria e IDEA StatiCa difieran más de 10 % sin causa.
5. **Comparación y conclusiones**: una tabla por unión con los tres métodos.

Qué hay que cumplir para pasar de etapa y cuándo se vuelve atrás: `reglas.md`, «Flujo». Si la unión ya está dibujada, se verifica igual con los pasos de abajo y se declara que el orden fue otro.

**Dimensionar** es recorrer los pasos 3 a 7 con la medida como incógnita: primero cordones y bulones, porque su largo o su cantidad fija el tamaño de la chapa; después el espesor; después todos los modos de falla con la medida comercial elegida. Cómo empezar en cada caso: `reglas.md`, línea «Dimensionar».

**Factores: cada uno se aplica una sola vez.** Los esfuerzos de RISA ya traen el factor de carga ν; la resistencia lleva φ de la norma; IDEA StatiCa ya aplica φ; a fatiga no va ninguno de los dos. En cada verificación se informan el uso U y el factor de seguridad global, FS = ν/(φ·U). El detalle y la tabla están en `reglas.md`, «Factores». **Margen propio: un diseño nuevo se dimensiona hasta uso 0.80**, a resistencia y a fatiga; una pieza que ya existe verifica hasta 1.00. Lo que figura en `reglas.md` como «Por definir» no se toma como regla hasta que el responsable lo apruebe.

## Qué normas y en qué orden
Lo fija el `CLAUDE.md` del subproyecto (tabla de normas). Esta skill no elige normas. Si el subproyecto no lo definió, se pregunta al responsable. Una norma rige; otra puede ir como control, lado a lado y rotulada. El procedimiento que sigue está escrito con la lógica de AISC 360 y del Steel Construction Manual, que es la que usan IDEA StatiCa y CalcBook; con otra norma cambian las cláusulas, no los pasos.

## Archivos de esta skill
- `reglas.md`: flujo, factores, reglas vigentes, los casos de unión y de pieza con lo que se dimensiona y se verifica, y la lectura de tensiones. **Se lee siempre, primero.** Se genera desde `herramientas/definicion-verificacion/reglas.json`: no se edita a mano.
- `reparto-de-fuerzas.md`: tabla de tipos de unión con el reparto de fuerzas y su cita. Se lee en el paso 3.
- `ejemplo-nudo-cartelas.md`: un nudo de reticulado con cartelas resuelto completo, con las cuentas, el porqué de cada paso, los errores típicos y la comparación con IDEA StatiCa. **Se lee antes de la primera unión de una tarea**: muestra el nivel de detalle y el razonamiento que se espera.
- `ejemplo-empalme-bulones.md`: un empalme abulonado con cubrejuntas resuelto: una vía por fuerza, grupo de bulones con excentricidad, agujero en la pieza más delgada, mínimos de un empalme a tope y comparación con IDEA StatiCa. **Se lee antes de la primera unión abulonada de una tarea.**
- `fatiga.md`: procedimiento de fatiga (qué es un ciclo y cuántos hay, tensión nominal, clasificación del detalle por figura). Se lee solo cuando la resistencia de la unión está terminada.

## Piezas de la estructura: perfiles, chapas, nervios y asientos
1. **Cuerpo libre.** Se separa la pieza y se dibujan todas las fuerzas de afuera, con su origen. La suma de fuerzas y de momentos da cero. Si la fuerza llega por una unión, es la de su reparto, igual y opuesta.
2. **Secciones críticas.** Se corta donde el esfuerzo es máximo y donde la sección cambia. En la cara cortada se ponen N, V, M y T.
3. **Modos de falla.** Todos los de la norma para esa pieza: fluencia, rotura, pandeo, corte, flexión fuera del plano, aplastamiento. El que no aplica se escribe con su motivo.
4. **Forma.** Nervios y cartelas siguen las reglas CAR de `solidworks-estructural/skills/relevar-estructura/reglas.md`, antes de calcular: cara recta sobre cada apoyo, salida a 90° en los dos extremos (nunca en punta), cara en ángulo que une las salidas y chaflán de 10×10 en el rincón.
5. **Medida.** Se despeja y se elige la comercial. Diseño nuevo, hasta uso 0.80; pieza que ya existe, hasta 1.00.
6. **Fatiga**, después de cerrar la resistencia, con `fatiga.md`.

- **Los perfiles los cierra RISA-3D**, hasta uso 0.80 y con el 0.93 del espesor de los tubos. Acá se verifican la punta de la barra y la fatiga.
- **A resistencia no se suman tensiones elásticas** en las esquinas de una chapa: se usa la interacción plástica. La suma es para fatiga y para entender la sección.

## Forma de pensar
1. **La unión se elige, no se adivina.** Todo reparto en equilibrio cuyas piezas verifican es seguro (teorema del límite inferior). Entre los repartos admisibles, el que da más capacidad es el más cercano al real. Por eso un reparto que «no da» obliga a revisar el reparto antes de concluir que la unión falla.
2. **El teorema vale para lo dúctil.** Fluencia, sí. Rotura de cordones y bulones, pandeo y fatiga se verifican aparte, con cuidado de que ninguna pieza frágil dependa de una redistribución.
3. **El camino elegido se sigue hasta el final y obliga a todos.** Si para el cordón se supuso una fuerza en una cara, esa misma fuerza llega a la chapa, al alma o pared que la recibe **y a la barra**. No se elige un camino cómodo para el cordón y otro para el apoyo.
4. **La fuerza busca lo rígido.** No se manda fuerza normal contra una pared delgada o un alma sin respaldo si hay un camino en el plano de una chapa.
5. **Un cuerpo libre por pieza.** Se dibuja la unión desarmada: cada barra y cada chapa con las fuerzas y los momentos de sus interfaces, iguales y opuestos en la pieza vecina. Cada cuerpo cierra solo. Si uno no cierra, no se calcula.
6. **Primero la barra con su chapa, después la chapa con el apoyo.** La primera unión fija el tamaño de la chapa.

Fuente: Tamboli (ed.), *Handbook of Structural Steel Connection Design and Details*, 3.ª ed., 2017, §2.1.1, §2.1.2, §2.2.1.2, §2.2.1.6 y §2.2.2 (manual, fuente secundaria: está escrito sobre AISC 360-16 y no reemplaza la cláusula vigente).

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
4. Control: la suma de las fuerzas de las interfaces devuelve la carga aplicada, en cada pieza por separado (cuerpo libre de cada barra y de cada chapa).
5. El momento que queda en un borde se convierte en un par de fuerzas normales sobre ese borde, y ese par se le aplica también al apoyo (ver `reparto-de-fuerzas.md` §1.1).

Reglas del reparto:
- **Cada fuerza va por un solo camino o se reparte; nunca entera por dos caminos a la vez.** Si dos piezas pueden llevar la misma fuerza (cubrejunta y llave, alma y alas), se asigna con la regla del tipo. Cargar las dos con el total no es conservador: es un cálculo de otra unión.
- El reparto tiene que estar en equilibrio y cada pieza tiene que verificar con su parte (teorema del límite inferior, base de todo el diseño de uniones: AISC Design Guide 29 §1.2). Vale para estados límite dúctiles de resistencia.
- **Para fatiga el reparto no es libre**: la tensión real depende de las rigideces. Se usa el reparto del tipo, se declara, y si hay caminos en paralelo lo decide el responsable (elementos finitos o criterio aceptado).
- La compresión entre piezas terminadas a tope pasa por contacto, y la cubrejunta se dimensiona con el mínimo de la norma.
- **Bulones y cordones no comparten la misma fuerza** en una misma superficie, salvo lo que permite AISC 360-22 J1.8.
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
- Todo cordón se verifica tres veces: el metal de aporte y el metal base de cada una de las dos piezas que une (AISC 360-22 J4.2; Manual, parte 9, ecuaciones 9-2 y 9-3). Una chapa con filete en las dos caras reparte su espesor entre los dos. El factor 1.25 de ductilidad es solo para el metal de aporte: se usa el mayor entre el pico y 1.25 veces el promedio. No hace falta si el apoyo es flexible.
- El aumento de resistencia del filete por ángulo de carga ($k_{ds}$) **vale 1.0 en los extremos de tubos rectangulares a tracción** (AISC 360-22 J2.4). En los demás casos exige compatibilidad de deformaciones entre los cordones del grupo.
- Cartelas: no se juzgan por el pico elástico $P/A + Mc/I$. Se verifica la sección de Whitmore, el bloque de corte y la interacción plástica en cada borde.
- Pandeo de cartela: $K$ según cómo está sostenida. Con dos bordes soldados, $K = 0.50$; con un solo borde y una sola barra, la tabla C-1 de la Design Guide 29 da $K = 0.7$ con $l_1$ («single brace», figura C-2(d)), calibrado con ensayos y citado por el comentario J4.4 de AISC 360-22: es el que se usa. El $K = 1.2$ del ejemplo 5.4 de la guía es el valor general de columna con extremo desplazable, más conservador. Usar 1.2 con dos bordes es conservador y se declara.
- Bulones: resistencia de cada bulón = la menor entre corte, aplastamiento y desgarro de **ese** agujero; después se suma el grupo.
- Efecto palanca: se evalúa en toda placa traccionada por bulones. Si la placa de apoyo es la que se dobla, el mecanismo es el de sus líneas de fluencia.
- Uniones roscadas: siempre el barrido de rosca.
- Una unión que no verifica no se produce.

## Paso 6. Detalle constructivo
Separaciones y distancias a bordes por la norma. Largo del bulón: la punta al ras de la tuerca o más afuera, sin que la caña lisa haga tope. Cateto mínimo y máximo. Garganta efectiva si hay luz de raíz. Comprobar en el CAD que entra la herramienta de apriete.

## Paso 7. Controles
- Norma de control del subproyecto, lado a lado y rotulada, con las mismas fuerzas de interfaz.
- Fatiga, si el subproyecto la pide: con `fatiga.md`, después de cerrar la resistencia.
- IDEA StatiCa, si existe el modelo (skill `ideastatica:connection-api`): se comparan las fuerzas por grupo de bulones y por cordón contra el reparto del paso 4. En cordones se compara con la «estimación de capacidad» (uso parejo), no con el pico del elemento más cargado. Una diferencia grande indica que el camino de carga supuesto no es el real: se revisa la ficha antes de seguir. IDEA es control del analítico, no lo reemplaza.
- **IDEA StatiCa se corre en todas las uniones** (Fede, 28 dic 2026). Se revisan primero las que no salen de un tipo del Manual, las que tienen dos caminos en paralelo, las que gobierna una pared o un alma cargada fuera de su plano y las de uso analítico mayor que 0.90.
- Orden de magnitud: gobierna lo más delgado, lo más corto o lo más excéntrico.

## Errores que esta skill evita
| Error | Regla |
|---|---|
| Omitir una pieza que cruza la junta | Inventario contado contra el STEP (paso 1) |
| Dar el total de la fuerza a dos piezas en paralelo | Un camino o un reparto (paso 4) |
| Inventar un reparto sin tipo de referencia | Tipo del Manual con cita, o interpretación al responsable (paso 3) |
| Verificar chapas a resistencia sumando tensiones elásticas | Interacción plástica (paso 5) |
| Omitir un modo de falla | Lista de la norma, "no aplica" con motivo (paso 5) |
| Un camino para el cordón y otro para el apoyo | El camino se sigue hasta la barra que recibe |
| Dejar un momento de borde sin aplicarlo al apoyo | Par de fuerzas normales también en el apoyo (paso 4) |
| Aumentar por ángulo el filete en el extremo de un tubo rectangular | $k_{ds} = 1.0$ (paso 5) |
| Sumar arranques y maniobras como ciclos del rango principal | El ciclo es la secuencia real de operación (`fatiga.md`) |
| Opinar sobre una mejora sin la ficha | Ficha primero, también para responder preguntas |

## Esquemas
Vista del plano de la junta con las piezas de atrás en relleno suave, zonas libres rayadas y bulones con su arandela; cotas desde bordes de chapa. En la ficha, la unión desarmada: un cuerpo libre por barra y por chapa, con el valor de cada fuerza y momento, el mismo signo de referencia en todos y el punto de trabajo marcado. Toda propuesta de cambio, con "HOY" al lado de "PROPUESTA".

## Citas
Antes de aplicar una cláusula se abre y se lee (skill `lectura-normas`). Las citas de `reparto-de-fuerzas.md` dicen dónde leer; no reemplazan la lectura.
