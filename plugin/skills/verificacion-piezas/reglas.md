# Piezas generales: forma de trabajo

Generado por `construir.py` desde `reglas.json` (29 dic 2026). No editar a mano.

Primero se decide si la pieza entra acá. Después se busca su carga real. La cuenta es corta.

## El orden
1. **¿Entra acá?.** Se mira qué pasa si la pieza se rompe. Si está en el camino de carga, va con verificacion-estructural. Si gira o transmite par, con calculo-mecanismos. Para pasar: está escrito qué hace la pieza y qué pasa si falla.
2. **Carga real.** Peso propio y de lo que sostiene, del CAD o del catálogo. Se suman viento, material apoyado o una persona, si pueden aparecer. Para pasar: cada carga tiene su origen.
3. **Cuerpo libre.** Se dibuja la pieza sola, con la carga donde actúa y las reacciones en su fijación. Para pasar: la suma de fuerzas y de momentos da cero.
4. **Sección crítica.** Casi siempre está en la fijación o en un pliegue. Se corta ahí y se buscan N, V, M y T. Para pasar: el corte y sus esfuerzos están dibujados.
5. **Medida.** Se despeja el espesor y se elige una chapa o un perfil que ya se use en el proyecto. Para pasar: cumple a tensión y a flecha.
6. **Fijación.** Bulones o cordones, y la chapa o el tubo que los recibe. Se controla también qué le hace a la estructura. Para pasar: la cadena termina en la pieza que recibe la fuerza.
7. **Registro.** Una fila en la tabla de accesorios. Si no hizo falta una cuenta, va el motivo. Para pasar: ninguna pieza del cad queda sin fila.

## Con qué se calcula cada pieza
| Pieza | Se dimensiona con | Se controla con | Por qué |
|---|---|---|---|
| Cuerpo de la pieza | Shigley, 5-5: von Mises contra la fluencia | — | Es una pieza chica, no una barra de la estructura |
| Momento y flecha | Shigley, tabla A-9 | — | Un voladizo o una viga simple cubren casi todos los casos |
| Carga que se repite | Shigley, cap. 6 | — | Solo si la carga cambia muchas veces: vibración, golpes, abrir y cerrar |
| Bulones y cordones | Skill verificacion-estructural | — | La fijación es la misma aunque la pieza sea chica |
| Barra que la recibe | Skill verificacion-estructural, a resistencia y a fatiga | — | Soldar o agujerear una barra le cambia la fatiga |
| Persona que pisa o se apoya | ISO 5049-1, 3.1.8 | — | Es la única carga de personas que da la norma del equipo |

## Soporte en voladizo
- Reconocer: Una chapa o un perfil sale de la estructura y sostiene algo en la punta: un sensor, un motorcito, un caño, una bandeja de cables.
- Fuerzas: El peso baja en la punta. En la fijación aparecen la misma fuerza hacia arriba y un momento igual a la fuerza por el largo. El peso propio de la chapa se suma, repartido.
- Dimensionar: El espesor sale del momento en la raíz. Si queda grande, conviene un nervio o un pliegue antes que más espesor.
- Raíz. Flexión y corte: Donde sale de la fijación (Shigley, tabla A-9, caso 1, y ec. 5-19)
- Punta. Flecha: Donde está lo que sostiene (Shigley, tabla A-9, caso 1)
- Fijación. Bulones con tracción por el momento: Los de arriba son los más cargados (Skill verificacion-estructural)
- Barra que recibe. Flexión local de la pared o del ala: Detrás de los bulones o cordones (Skill verificacion-estructural)
- Fatiga y desgaste: Solo si vibra o recibe golpes. Lo que siempre se mira es la fatiga de la barra donde se suelda.
- Ejemplo: Soporte de un sensor o de una caja de conexión sobre el puente.
- Cuidado: El peso no está sobre la chapa, está en el centro de lo que sostiene: ese largo entra en el momento. Si además queda corrido hacia un costado, tuerce la chapa, que a torsión es muy floja.

## Tapa o guarda
- Reconocer: Chapa fina apoyada o abulonada en su contorno. Cierra un hueco o evita que alguien toque algo que se mueve.
- Fuerzas: La carga entra perpendicular a la chapa y va a los dos bordes más cercanos.
- Dimensionar: Se toma una franja entre los dos bordes más cercanos y se la calcula como viga simple. Si no da, se agrega un pliegue o un apoyo en el medio.
- Centro de la franja. Flexión: A mitad de la luz corta (Shigley, tabla A-9, casos 5 y 7, y ec. 5-19)
- Centro de la franja. Flecha: Contra lo que se mueve detrás (Shigley, tabla A-9, casos 5 y 7)
- Bulones del borde. Tracción o corte: Según hacia dónde empuje la carga (Skill verificacion-estructural)
- Fatiga y desgaste: No, salvo que vibre con el equipo.
- Ejemplo: Guarda de la transmisión del carro o tapa de inspección.
- Cuidado: La franja deja afuera la ayuda de los otros dos bordes, así que queda del lado seguro. Con una carga puntual, el ancho de la franja es solo el de la zona donde apoya.

## Separador, buje o taco
- Reconocer: Pieza corta entre otras dos, que mantiene una distancia. Trabaja apretada.
- Fuerzas: La fuerza la cruza de una cara a la otra. Si la atraviesa un bulón apretado, recibe todo su apriete, y la carga de compresión se suma.
- Dimensionar: El área sale de la compresión. El diámetro de afuera, de no marcar la pieza más blanda.
- Cuerpo. Compresión, y pandeo si es largo o de pared fina: En la sección más chica (Shigley, ec. 5-19 y 4-12, ec. 4-43)
- Caras de apoyo. Aplastamiento: Contra la pieza más blanda (Skill verificacion-estructural)
- Bulón. Flexión, si el separador es largo y queda flojo: En las caras de las piezas unidas (Skill verificacion-estructural)
- Fatiga y desgaste: No, si el bulón queda apretado.
- Ejemplo: Buje entre dos chapas o taco de nivelación.
- Cuidado: Con bulón pretensado, la carga es el pretensado más lo que comprime desde afuera. No es solo el peso de lo que sostiene.

## Agregado sin carga
- Reconocer: Cartel, clip, tope de cable, chapita de identificación. Solo lleva su peso.
- Fuerzas: Su peso va a la fijación. No recibe nada más.
- Dimensionar: Se usa la chapa mínima y la fijación más chica del proyecto. No se inventa una cuenta.
- Pieza. Nada que calcular: Se escribe el motivo (Punto P03, por definir)
- Barra que la recibe. Fatiga por el cordón o el agujero: Donde se fija (AISC 360-22, tabla A-3.1, secciones 7 y 1.5)
- Fatiga y desgaste: De la pieza, no. De la barra, sí: un cordón chico alcanza para que nazca una grieta.
- Ejemplo: Clip de cable sobre un larguero.
- Cuidado: Es la pieza que menos se mira y puede ser la que arruine una barra. Primero abrazadera, después bulón, y soldada solo donde la barra tenga reserva a fatiga.

## Qué entra y con qué carga
- **GEN-1** Acá van los soportes, tapas, guardas y agregados que no tienen una función estructural clara. Motivo: Lo estructural va todo junto en otra skill, con los perfiles y las uniones. Fuente: Fede, 29 dic.
- **GEN-2** El peso sale del CAD o del catálogo de lo que se sostiene. Lo que falta se pide. Motivo: Son piezas chicas y el error más común es olvidarse de algo que cuelga. Fuente: Normas de trabajo, 4.2 y 4.5.
- **GEN-3** Escaleras, plataformas y pasarelas: 3 kN concentrados en la peor posición. Sus barandas y protecciones: 0.3 kN horizontales. Motivo: Es la carga de personas de la norma del equipo. No habla de guardas de máquina. Fuente: ISO 5049-1:1994, 3.1.8.

## La cuenta
- **CAL-1** En acero dúctil se compara la tensión de von Mises con la fluencia. Motivo: Reúne tensión normal y corte en un solo número, y es el criterio preferido para materiales dúctiles. Fuente: Shigley, 5-5, 5-11 y ec. 5-15 y 5-19.
- **CAL-2** Con carga quieta y acero dúctil no se aplica el factor por agujeros o radios. Motivo: El pico fluye en un punto y la carga se reparte. Con carga repetida o material frágil sí se aplica. Fuente: Shigley, 5-2.
- **CAL-3** Un material frágil no va con von Mises. Se calcula con la teoría de Mohr modificada y con el factor por agujeros, salvo la fundición gris. Motivo: No fluye: se rompe de golpe. La fundición gris ya trae grietas de grafito adentro, y su resistencia medida las incluye. Fuente: Shigley, 5-2 y 5-9 a 5-11.
- **CAL-4** Si la carga se repite muchas veces, se verifica a fatiga. Motivo: Una vibración chica rompe con el tiempo lo que aguanta quieto. Fuente: Shigley, cap. 6.

## La fijación y lo que le hace a la estructura
- **FIJ-1** Todo lo que se suelda a una barra de la estructura le crea un detalle de fatiga, aunque no lleve carga. Motivo: La categoría depende del largo a del agregado, medido en la dirección de la tensión, y de su espesor b. Menos de 50 mm es C. De 50 a 100, D si a no pasa de 12b y E si pasa. Más de 100, E o E′. Conviene quedarse por debajo de 50 mm. Fuente: AISC 360-22, apéndice 3, tabla A-3.1, caso 7.1.
- **FIJ-2** Un agujero en una barra también es un detalle de fatiga, en la sección neta: C con bulón pretensado, D si queda abierto. Motivo: No es gratis cambiar un cordón por un bulón. El bulón sin pretensar no figura en ese caso: se toma D y se declara como interpretación. Fuente: AISC 360-22, apéndice 3, tabla A-3.1, caso 1.5.
- **FIJ-3** Bulones y cordones se verifican en todos sus modos, hasta la pieza que recibe la fuerza. Motivo: La fijación suele ser más débil que el soporte. Fuente: Normas de trabajo, 6.6.
- **FIJ-4** La carga de un accesorio no pasó por RISA. El factor de carga se aplica en la cuenta de la fijación, una sola vez. Motivo: Sin eso, la carga real se compararía con una resistencia pensada para carga mayorada. Fuente: Normas de trabajo, 6.9.

## Memoria (común a las tres skills)
- **MEM-1** Una memoria por unión, nudo, sistema o pieza. Resistencia y fatiga van en la misma. Motivo: Se corrige una sin tocar las demás. Fuente: Scrapper, 9 y 22 dic.
- **MEM-2** Es el documento definitivo: sin historia, errores ni versiones anteriores. Motivo: La historia queda en el registro del repo. Fuente: D-95, normas §7.8.
- **MEM-3** La entiende alguien ajeno: poco texto, impersonal, y cada símbolo definido con su unidad y su origen. Motivo: Cada número es un dato o sale de un paso anterior. Fuente: D-96, normas §7.9 a §7.11.
- **MEM-4** Los cambios van en la última sección, «Propuestas», con alternativas calculadas y una recomendada. Motivo: El cuerpo verifica la pieza actual, aunque no dé. Fuente: D-141, normas §7.12.
- **MEM-5** Cada paso: título, una línea de qué se calcula, fórmula, valores, resultado y cita. Motivo: Se puede seguir y rehacer a mano. Fuente: Estándar de memoria, §2.
- **MEM-6** El PDF se guarda en la carpeta del proyecto en Drive, con el mismo nombre. La revisión cambia adentro. Motivo: Hay un solo archivo vigente. Fuente: D-TR66.
- **MEM-7** Se desarrollan todas las verificaciones, aunque se repitan. Motivo: Cada pieza se puede revisar sola. Fuente: 28 dic, tus respuestas.
- **MEM-8** IDEA StatiCa y FEA van como anexos. Una sola tabla compara los tres, pieza por pieza. Motivo: La comparación se lee en un solo lugar. Fuente: 28 dic, tus respuestas.
- **MEM-9** Cada equipo tiene una hoja con todas sus memorias, su revisión, su uso máximo y qué lo gobierna. Motivo: Hoy no hay dónde ver todo junto. Fuente: 28 dic, tus respuestas.
- **MEM-10** La portada lleva tres casillas: elaboró, revisó y aprobó, con nombre y fecha. Motivo: Es el único lugar con nombres. Fuente: 28 dic, tus respuestas.
- **MEM-11** Las 41 memorias emitidas se corrigen y se reemiten una sola vez: partes que faltan, RISA V28 y V20, y cateto nuevo. Motivo: Reemitirlas por partes daría tres revisiones. Fuente: 28 dic, tus respuestas.

## Esquemas (común a las tres skills)
- **ESQ-1** Dibujos 2D tipo plano, con la geometría real del CAD y cotas desde bordes de pieza. Motivo: No se usan coordenadas del modelo. Fuente: D-74, normas §8.
- **ESQ-2** Un esquema chico por paso, con solo la magnitud de ese paso en rojo. Motivo: El ojo va directo a lo que se calcula. Fuente: Estándar de memoria, §2.
- **ESQ-3** Nada superpuesto: ni flechas, ni cotas, ni textos. Motivo: Un esquema tapado no se puede revisar. Fuente: L-02, estándar §4.
- **ESQ-4** Todo cambio de geometría muestra HOY al lado de PROPUESTA. Motivo: Se ve qué cambia sin leer el texto. Fuente: Normas §8.3.
- **ESQ-5** La unión desarmada lleva una vista 3D separada, sacada del STEP, y al lado un cuerpo libre en 2D por pieza. Motivo: La 3D sirve para reconocer; la 2D, para controlar fuerzas. Fuente: 28 dic, tus respuestas.
- **ESQ-6** Los esfuerzos internos se dibujan solo en una cara cortada: se corta la pieza y se mira adentro. Rojo, fuerza de afuera; azul, esfuerzo interno. Motivo: Una flecha de N, V o M sobre la pieza entera se confunde con una carga. Fuente: Fede, 29 dic; Shigley 11 SI, 3-1 y 3-2.
- **ESQ-7** Todo filete se dibuja en todas las vistas donde existe. Lo cortado va rayado. Motivo: Un filete que no se ve en el esquema se olvida en la cuenta y en el plano. Fuente: Fede, 29 dic.

## Lectura de tensiones (Shigley, 11.ª edición SI)
- Primero se corta la pieza. En la cara cortada están N, V, M y T; de ahí sale la tensión de cada punto.
- Por N: σ = N/A, igual en toda la sección.
- Por M: σ = M·y/I (3-24), cero en el medio y máxima en los bordes, tracción de un lado y compresión del otro.
- Por V: τ = V·Q/(I·b) (3-31), máxima a media altura y cero arriba y abajo. En un redondo macizo, 4V/3A (tabla 3-2).
- Por T: τ = 16T/πd³ en un redondo macizo (3-37); τ = T/(2·Am·t) en un tubo cerrado de pared fina (3-45).
- En cada punto se suman las σ entre sí y las τ entre sí, con su signo. Nunca σ con τ.
- Círculo de Mohr: centro σ/2 y radio √((σ/2)² + τ²). Tensiones principales, centro más y menos radio (3-13); corte máximo, el radio (3-14).
- Von Mises: √(σ² + 3τ²) (5-15). Es la que se compara con la fluencia en un material dúctil.

## Las cuentas
- **Tensión de von Mises con flexión y corte.** $\sigma'=\sqrt{\sigma^2+3\tau^2}\le\dfrac{S_y}{n}$. Shigley, ec. 5-15 con una sola tensión normal, y ec. 5-19. \(S_y\): fluencia. \(n\): reserva.
- **Voladizo con carga en la punta.** $M=F\,l\qquad \delta=\dfrac{F\,l^3}{3\,E\,I}$. Shigley, tabla A-9, caso 1. \(l\): de la fijación al centro de la carga.
- **Franja apoyada, carga en el centro.** $M=\dfrac{F\,l}{4}\qquad \delta=\dfrac{F\,l^3}{48\,E\,I}$. Shigley, tabla A-9, caso 5. \(l\): luz corta de la tapa.
- **Franja apoyada, carga repartida.** $M=\dfrac{w\,l^2}{8}\qquad \delta=\dfrac{5\,w\,l^4}{384\,E\,I}$. Shigley, tabla A-9, caso 7. \(w\): carga por metro de franja.
- **Espesor de una chapa a flexión.** $t\ge\sqrt{\dfrac{6\,M\,n}{b\,S_y}}$. Se despeja de \(\sigma=6M/(b\,t^2)\). \(b\): ancho que trabaja. El corte se controla aparte.
- **Separador apretado.** $\sigma=\dfrac{F_i+P}{A}\qquad A=\dfrac{\pi}{4}(D^2-d^2)$. \(F_i\): pretensado del bulón. \(P\): compresión de afuera, sumada entera; es una cota segura (Shigley, 8-7, ec. 8-25). \(D\) y \(d\): diámetros de afuera y de adentro.
- **Pandeo de un separador largo.** $P_{cr}=\dfrac{C\,\pi^2 E\,I}{l^2}$. Shigley, 4-12, ec. 4-43. Vale para columnas largas; las intermedias van con 4-13. \(C\): según cómo apoyan las puntas.
- **Torsión de una chapa.** $\tau=\dfrac{3\,T}{b\,t^2}$. Shigley, 3-12, sección abierta de pared fina. \(T\): fuerza por la distancia al eje de la chapa. Se suma a la flexión con von Mises.

## Se para y se pregunta
- No se sabe cuánto pesa lo que sostiene ni quién lo provee.
- La pieza parece un agregado, pero si se saca la estructura queda floja.
- Hay que soldar en una barra que ya está cerca de su límite a fatiga.
- Alguien va a pisarla o colgarse, y no estaba previsto.

## Por definir: hasta que haya respuesta, se usa la propuesta y se declara como supuesto
- **P01. ¿Dónde está el límite con la estructura?.** Un soporte también lleva carga, y casi todo lo que cuelga en altura puede lastimar al caer. Hace falta una pregunta simple. Propuesta: Decide el camino de carga. Si al sacar la pieza la estructura y la máquina siguen trabajando, va acá. Si al caer puede lastimar a alguien, queda acá pero siempre lleva cuenta.
- **P02. ¿Con qué se calcula el cuerpo y qué reserva se pide?.** Shigley compara la tensión de von Mises con la fluencia. No fija un factor único: lo elige quien diseña. Propuesta: Shigley en el cuerpo, con la carga real: reserva 1.5 a fluencia y 2.0 a fatiga, sin sumarle el tope de 0.80. En la fijación, la carga por 1.50 y uso hasta 0.80, igual que la estructura.
- **P03. ¿Cuándo no hace falta una cuenta?.** Calcular la chapita de un cartel no aporta. Dejarlo a criterio de cada uno tampoco. Propuesta: Sin cuenta si cumple las cuatro: solo lleva su propio peso, pesa 5 kg o menos, no le pegan viento ni vibración, y al caer no puede lastimar a nadie. La barra donde se fija se controla igual. Los 5 kg son criterio propio.
- **P04. ¿Qué carga mínima lleva una pieza sin carga definida?.** La ISO 5049-1, 3.1.8, da 3 kN concentrados para escaleras, plataformas y pasarelas, y 0.3 kN horizontales para sus barandas y protecciones. De soportes y guardas de máquina no dice nada. Propuesta: 3 kN donde alguien puede pisar. 0.3 kN horizontales donde puede apoyarse. 1 kN hacia abajo donde puede colgarse, unos 100 kg. Llevarlo a soportes y guardas, y el 1 kN, son criterio propio.
- **P05. ¿Cómo se cubre el movimiento?.** Una pieza montada en el carro o en el puente recibe arranques, frenadas y vibración. Propuesta: Si va montada en algo que se mueve: el peso por 2 hacia abajo y, aparte, una carga horizontal igual al peso en la dirección más débil. Es criterio propio y no reemplaza la cuenta de fatiga si vibra. Si pasa el uso 0.50, se busca la aceleración real.
- **P06. ¿Qué espesor mínimo se usa?.** La cuenta suele dar chapas muy finas, que se deforman al soldar y se perforan con el óxido y la arena. Propuesta: 4.75 mm (3/16″) en soportes y 3.2 mm (1/8″) en tapas y guardas. Es criterio propio.
- **P07. ¿Qué flecha se acepta?.** Un soporte puede resistir y doblarse tanto que el sensor mida mal o la guarda roce. Propuesta: La que pide su función: luz libre con lo que se mueve, o tolerancia del aparato. Sin función que la limite, L/100 en voladizos y L/200 entre apoyos, como criterio propio.
- **P08. ¿Cómo se documentan?.** La regla es una memoria por pieza. Con decenas de soportes chicos salen decenas de PDF. Propuesta: Una memoria «Accesorios» por conjunto (puente, carro), con una hoja por pieza y una tabla con todas, también las que no llevan cuenta.
