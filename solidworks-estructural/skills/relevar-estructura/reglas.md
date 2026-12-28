# Reglas de modelado

Generado desde `reglas.json` (28 dic 2026). No editar a mano. Todas son inviolables, salvo las marcadas PROPUESTA: esas no se aplican sin preguntar.

## De RISA al modelo

- **RIS-1.** Se releva desde RISA-3D, más alguna consulta puntual.
- **RIS-2.** Los centros de los nudos no cambian y los perfiles siempre convergen a ellos. Lo que puede variar es la geometría real del nudo: cartelas, placas de nudo o bridas.
- **RIS-3.** La línea de RISA es el eje del centro de gravedad del perfil. Idealmente todo corre por esos ejes.
- **RIS-4.** RISA fija los croquis y los ejes generales, no los largos de corte. El largo real sale de la geometría del CAD, con sus cartelas, bridas y testera verdadera.
- **RIS-5.** Las barras rígidas se ignoran: representan uniones o cuerpos que no se dimensionan, como el redler.
- **RIS-6.** El alcance se aclara en cada caso. Acá son el puente y el carro del redler; la cinta y el redler son de terceros.
- **RIS-7.** Si cambia el modelo de RISA, se genera otra versión del CAD.
- **RIS-8.** Al empezar, el plugin pide todo junto: modelo .r3d, alcance, árbol de carpetas, largos de barra disponibles, espesores de placas, bulones, filetes, tablas de perfiles y piezas compradas.
- **RIS-9.** En un perfil armado con chapas, como el cajón de la testera, también vale: el centroide real de la sección, calculado con sus chapas, va sobre el eje de RISA. Si una pieza comprada impide moverlo, como la rueda, se avisa y se propone corregir la altura en RISA.

## Estructura y árbol de operaciones

- **ARB-1.** Jerarquía: ensamble maestro, subensambles soldados, piezas soldadas con función propia (por ejemplo, bridas) y piezas (perfiles y chapas). Un módulo soldado es un ensamble con sus barras y cartelas adentro.
- **ARB-2.** Las carpetas respetan siempre esa jerarquía. El árbol lo puede dar el ingeniero; la guía es el puente y el carro.
- **ARB-3.** Se repite todo lo posible la misma pieza. No se crean perfiles, cartelas, bridas o nervios distintos por diferencias geométricas menores. Si no se puede, no se puede.
- **ARB-4.** Siempre se parte de un croquis maestro: geometría del módulo soldado, uniones, etc. Las operaciones se apoyan en él.
- **ARB-5.** Se usan relaciones geométricas antes que cotas. Una cota suelta o medida a mano tiene que justificarse. Ejemplo: extruir desde el plano de inicio hasta un vértice del croquis maestro.
- **ARB-6.** La cantidad de variables es mínima: solo las generales de tamaño, definidas al inicio y, a lo sumo, las medidas de RISA. No hay variables de largo. Los largos salen del croquis, con esas variables y fórmulas hechas con ellas.
- **ARB-7.** En las piezas, la menor cantidad de operaciones posible y en el orden en que se fabrican.
- **ARB-8.** Los ensambles también se ubican con croquis maestros, con las relaciones de posición justas y pocas cotas.
- **ARB-9.** En los ensambles, la menor cantidad de operaciones posible: se aprovechan patrones y simetrías.
- **ARB-10.** Si el ensamble se llena, se ordena en carpetas por tipo de pieza o de ensamble.
- **ARB-11.** Todos los planos y croquis quedan ocultos, en todas las configuraciones.
- **ARB-12.** Un archivo por tipo de perfil, con una configuración por barra.
- **ARB-13.** Las referencias externas van solo hacia el croquis maestro; nunca de una pieza a otra.
- **ARB-14.** Una pieza repetida se dibuja una sola vez; las demás se ubican con patrones, simetrías o el croquis maestro. Si solo sirve espejada, lleva el mismo código con «-M».
- **ARB-15.** En el archivo de cada perfil hay una sola extrusión, hasta un vértice. Cada configuración mueve ese vértice al largo que resulta del croquis maestro. Así se cumplen las dos reglas: una configuración por barra y sin cotas sueltas.
- **ARB-16.** En lo que se diseña está prohibido fijar componentes con «Fix» («Fijar»). Todo se ubica con relaciones de posición: el primer componente, contra los planos generales del ensamble; los demás, desde ahí. El componente que SolidWorks fija solo al insertarlo también se libera y se relaciona.
- **ARB-17.** El contorno de toda chapa se dibuja atado al croquis maestro de su unión, con relaciones (coincidente, colineal, paralela, tangente, igual). Están prohibidas las cotas sueltas a coordenadas, al origen o a centros de arco. Solo se acotan medidas propias de la chapa: radios, chaflanes y vuelos.
- **ARB-18.** El croquis maestro de una unión dibuja la unión, no solo puntos: caras de apoyo, largo de los cordones, agujeros y topes. La posición de la chapa en el ensamble también sale de ese maestro. Control: al cambiar una medida del maestro la chapa lo sigue, sin errores.
- **ARB-19.** PROPUESTA, sin aprobar: Una relación de posición se apoya en planos, ejes o agujeros, nunca en un borde redondeado o un chaflán: esos bordes cambian al redibujar la pieza y la relación se suelta.
- **ARB-20.** Una tapa o platabanda va en una sola chapa en todo su largo. Si un tramo pide más espesor, se agrega un suplemento ahí o se usa una brida más gruesa; no se parte la chapa.

## Carpetas, jerarquía y numeración

- **JER-1.** Esta jerarquía y esta numeración valen para todo proyecto. Cambian los nombres, no la forma.
- **JER-2.** Cada componente con función propia es un subensamble completo, con su carpeta y sus piezas adentro. Ejemplo: la testera es el subensamble 10.04.02 y lleva adentro sus propios subensambles: cajón, antivuelco, soporte motor, y rueda y accionamiento.
- **JER-3.** Un módulo es solo un conjunto soldado de barras y cartelas de la estructura. Ejemplo: el lateral es un módulo; la testera no.
- **JER-4.** La estructura es un componente más. Adentro va siempre en este orden: perfiles, gussets, bridas y módulos. Los perfiles y los gussets que usan varios módulos se guardan una sola vez, en su carpeta.
- **JER-5.** Lo comprado va en «Comerciales». Lo de terceros va aparte, con su propio número, y no se modifica.
- **JER-6.** Las carpetas y los conjuntos se numeran corridos en cada nivel, desde .01 y sin saltos. Cada nivel agrega dos cifras: 10.04, 10.04.02, 10.04.02.01. La carpeta y su ensamble llevan el mismo número.
- **JER-7.** Si se quita o se mueve un conjunto, los que siguen se renumeran, y las referencias se actualizan desde SolidWorks, nunca solo desde el explorador.
- **JER-8.** El código de la pieza (T80-05, G1) no depende de la carpeta: si la pieza cambia de lugar, conserva su código y su grabado.
- **JER-9.** La versión vigente está siempre en la carpeta «V_Actual».
- **JER-10.** Para pasar una versión nueva, la «V_Actual» se renombra con su número y los cambios se hacen en una «V_Actual» nueva. Ejemplo: la anterior quedó como «V7» y la V8 es «V_Actual». Solo se renombra la carpeta de mayor jerarquía.
- **JER-11.** Después de renombrar se controla que los vínculos de cada versión, incluido el archivo de variables, apunten a su propia carpeta.
- **JER-12.** La jerarquía de la versión anterior no se copia sin controlarla contra estas reglas.

## Perfiles

- **PER-1.** La barra se hace con el croquis de la sección y una extrusión. No se usa la librería de perfiles.
- **PER-2.** Tubos cuadrados: radio interno `r_i = e` y radio externo `r_e = 2e`, con `e` el espesor.
- **PER-3.** Para HEB, UPN y demás perfiles se piden las tablas de medidas.
- **PER-4.** Los tramos alineados del mismo perfil se unen en una sola barra, salvo donde chocan con un perfil más grande.
- **PER-5.** El perfil más grande siempre es el continuo. Si un 50×50 se cruza con un 80×80, se corta el 50×50; si no, no se podría soldar.
- **PER-6.** La luz para soldar es de 1 mm.
- **PER-7.** Las barras vienen de 6 m o de 12 m como máximo. El usuario define qué largos hay disponibles.
- **PER-8.** Materiales (14 y 18 dic): tubos TE-20; perfiles laminados y placas F-24; placas con rosca F-36. El material no se copia de RISA. En SolidWorks, toda pieza de acero lleva «Plain Carbon Steel»; el grado va escrito en la propiedad Material.
- **PER-9.** Si una barra supera el largo disponible, el plugin frena y pregunta en qué unión va el empalme. En el ejemplo pasa con el cordón 120 (20,6 m) y el HEB 120 (21,4 m).
- **PER-10.** Si se cruzan dos perfiles iguales, el más largo pasa entero y el otro se corta en dos. Los nombres del puente ya siguen ese criterio: cruz larga y cruz corta. En el ejemplo hay 49 cruces así.
- **PER-11.** Las barras inclinadas llevan la punta recta, cortada a 90°, con su esquina más cercana a la luz de 1 mm. Excepción: donde se cruzan dos diagonales, la que se corta sigue el ángulo del cruce, con 1 mm de luz pareja.
- **PER-12.** Tapas para las puntas abiertas de los tubos: las piezas se dejan hechas, pero no se colocan en los ensambles. Primero se termina la estructura; después se pregunta si van.
- **PER-13.** La tapa va por fuera, apoyada sobre la punta del tubo, y se suelda desde afuera en todo el borde: así es fácil de armar y soldar.
- **PER-14.** Medidas de la tapa: el mismo espesor que el tubo, lado `b-e` y radio de esquina `1,5e`. El borde cae en el medio de la pared: queda un escalón para el cordón y la tapa no sobresale del tubo. Un 50×50×3,2 lleva 46,8 mm; un 80×80×6,35, 73,65 mm.
- **PER-15.** En una punta ranurada sobre una cartela van dos medias tapas, una a cada lado, con 1 mm de luz, soldadas a la cartela y al tubo. No lleva tapa la punta que ya cierra un cordón en todo el contorno.
- **PER-16.** La tapa es un agregado posterior: no acorta el tubo. El largo del tubo y las separaciones a las piezas vecinas se definen sin contarla. Si en algún lugar no entra, se pregunta.
- **PER-17.** La estructura no se galvaniza: los tubos se cierran con las tapas, sin agujeros de venteo.

## Agujeros, bulones y soldadura

- **BUL-1.** Los agujeros se hacen siempre con el Asistente para taladro, en norma ISO.
- **BUL-2.** Distancia mínima del bulón a cualquier borde: `1,5 D`. Distancia mínima entre bulones: `3 D`.
- **BUL-3.** Se deja el lugar que necesita el filete elegido, según el tamaño de sus catetos.
- **BUL-4.** Las piezas son uniformes, continuas y suaves: sin puntas ni cantos vivos agresivos.
- **BUL-5.** No se modelan ni los cordones de soldadura ni los bulones.
- **BUL-6.** Radio mínimo de las esquinas exteriores libres: en bridas, el espesor de la placa más fina; en las demás piezas, su propio espesor. El redondeo no va en un borde que lleva cordón de soldadura ni donde topa otra pieza: ahí la esquina queda viva. Los nervios y las cartelas que trabajan como nervio no llevan esquinas redondeadas. Excepción: el contorno tangente de una pieza con agujero, como la del pasador pivotante.
- **BUL-7.** `D` es el diámetro nominal del bulón y se mide desde el centro del agujero. Agujero pasante normal: M20 con Ø22, como en el puente. Si la norma del proyecto pide más distancia, rige la norma.
- **BUL-8.** También se deja lugar para la llave y para la torcha.
- **BUL-9.** Una unión que no verifica no se fabrica. El plugin modela; los espesores, bulones y filetes salen de la memoria o de una consulta.
- **BUL-10.** La bulonería sale de la Toolbox del departamento y queda asociada a «C:\SOLIDWORKS Data»; no se copia a la carpeta del proyecto ni se renombra ahí. La biblioteca maestra está en «REC-Componentes CAD Standard\REC.CAD.BUL-Bulonería\Toolbox Maestra» y se instala en cada PC antes de abrir y guardar un ensamble con bulones.

## Cartelas

- **CAR-1.** Forma general: cara recta sobre cada perfil de apoyo, salida a 90° y después una cara en ángulo, paralela a la cara de llegada del perfil que se suelda a la cartela.
- **CAR-2.** La cara en ángulo sobresale lo mismo a cada lado del perfil que llega: `a=b`, siempre mayor que cero. Puede ser 10, 20 o 30 mm.
- **CAR-3.** El valor de `a` se ajusta para que una misma cartela sirva en varios casos.
- **CAR-4.** El largo de apoyo lo fija la norma en uso; suele ser el lado del perfil: 80 mm en un 80×80, 50 mm en un 50×50.
- **CAR-5.** Entre los dos perfiles de apoyo va un chaflán de 10 mm. Si un perfil transversal más grande asoma en ese rincón, rige CAR-11.
- **CAR-6.** Si apoya en un solo perfil, se agregan nervios perpendiculares, se la hace simétrica, o las dos cosas. Simétrica: la forma general más su espejo, en una sola pieza.
- **CAR-7.** El espesor se pregunta. También se consultan los perfiles disponibles, por si la cartela puede salir de uno.
- **CAR-8.** Lado máximo que da un tubo: su cara plana, `b-4e`. Un 120×120×6,35 da 94 mm.
- **CAR-9.** Por defecto, `a=20` mm. Se cambia solo si así se repite una cartela. Con el mismo ángulo, una cara de 110 mm sirve a un 80×80 con `a=15` y a un 50×50 con `a=30`.
- **CAR-10.** El perfil se ranura y entra en la cartela con 1 mm de holgura, como hacen las macros 09 y 13. Su punta queda separada de los perfiles de apoyo: el cateto del filete más 1 mm.
- **CAR-11.** Muesca: cuando en el rincón asoma un perfil transversal más grande que los de apoyo y el chaflán no alcanza, la cartela lo esquiva con una muesca. Sale recta y a 90° de cada perfil, y las dos rectas se unen con un radio: los cambios de forma son suaves. Por ejemplo, una columna y un horizontal de 50×50 con un 80×80 que sale del plano.
- **CAR-12.** Tamaño de la muesca, por lado: lo que asoma el transversal más 10 mm, con radio interior de 10 mm. Con apoyos de 50×50 y un 80×80 centrado asoman `(80-50)/2=15` mm: muesca de 25×25, con 15 mm rectos y radio de 10, como la G2 del carro.
- **CAR-13.** Cartela en un solo perfil, en este orden: 1) si llega a un segundo perfil sin estorbar, se la alarga hasta él; 2) si no llega, se la hace simétrica, centrada donde el eje de la diagonal corta la cara del perfil, y lleva un nervio de cada lado. Si la simétrica no entra, quedan los nervios.
- **CAR-14.** Nervios: siguen la misma geometría que las cartelas, pero no les llega ningún perfil. Cara recta sobre cada apoyo, que son la cartela y el perfil; salida a 90°; cara en ángulo que une las dos salidas, y chaflán de 10 mm en el rincón.
- **CAR-15.** Los nervios van perpendiculares a la cartela, soldados a ella y al perfil, con su mismo espesor y uno enfrente del otro, donde el eje de la diagonal corta la cara del perfil.
- **CAR-16.** El nervio llega hasta el borde de la cara plana del perfil y deja lugar para el cordón de la diagonal, la llave y la torcha. Si no entra, se pregunta.
- **CAR-17.** Dos perfiles con sus caras de apoyo en un mismo plano cuentan como uno solo.
- **CAR-18.** Un nervio va solo donde todo su borde apoya en la cara plana del perfil. Si apoya en un tramo corto de cordón, se cambia por una forma que entre bien o se deja el nervio de un solo lado.
- **CAR-19.** Un módulo que se repite por simetría se coloca espejado, no dos veces igual. Después se controla, pieza por pieza, que nervios y cartelas caigan del mismo lado respecto de la estructura.

## Bridas

- **BRI-1.** Las dos placas son iguales en contorno. El espesor puede variar: la roscada suele ser más gruesa, para que el bulón tenga más agarre.
- **BRI-2.** Siempre hay una inferior y una superior. La inferior suele llevar los agujeros roscados; la superior, los pasantes del bulón y los nervios o cartelas donde llegan otros perfiles.

## Grabado

- **GRA-1.** Se graba el código de la pieza.
- **GRA-2.** Letra Mark Pro Negrita, legible.
- **GRA-3.** Alto de letra: en perfiles, la mitad de la cara plana, `(b-4e)/2`. En las demás piezas, lo que convenga. Por ejemplo, 18 mm en un 50×50×3,2 y 27 mm en un 80×80×6,35.
- **GRA-4.** Paralelo a alguna cara recta de la pieza; nunca en diagonal.
- **GRA-5.** Mejor pequeño que grande: no llena la pieza.
- **GRA-6.** Profundidad: 1 mm.
- **GRA-7.** No hace falta que se vea con todo armado: sirve para que el operario identifique la pieza con el plano.
- **GRA-8.** Sin grabado: piezas de hormigón y bujes redondos.

## Códigos y propiedades

- **COD-1.** El código dice qué es la pieza: una mención corta al tipo y un número en orden.
- **COD-2.** Las dos placas de una misma brida llevan el mismo número.
- **COD-3.** Se completan solo las propiedades que piden las plantillas A3 y A4: Description, Project, SubAssembly, Quant, QuantxSubassembly, QuantxProject, Perfil, Material, Operación Manuf, Weight, Revision, DrawnBy, DrawnDate, CheckedBy y CheckedDate. Operación Manuf dice cómo se fabrica: corte láser, plegado u otra. DrawnBy es el usuario que está trabajando. CheckedBy y CheckedDate quedan vacías, para completar a mano. Finish no se usa nunca.
- **COD-4.** Todo en sistema métrico. Se define la variable «Weight in Kg», igual a SW-Mass / 1000. La propiedad de peso llama a esa variable y le agrega «kg».
- **COD-5.** Los planos no los hace este plugin: irán en otro aparte, más general.
- **COD-6.** El documento va en milímetros y gramos (MMGS). Si estuviera en kilos, dividir por 1000 daría mal el peso.
- **COD-7.** Cada pieza lleva la operación «Caja envolvente». La plantilla lee de ahí el largo principal; sin ella, ese dato sale vacío.
- **COD-8.** La configuración se llama igual que el código (C50-01), porque la plantilla muestra el nombre de la configuración.

## Cómo trabaja y cómo se controla

- **EJE-1.** Todas las reglas son inviolables. Si una no se puede cumplir, se pregunta.
- **EJE-2.** Claude trabaja directamente en SolidWorks por su interfaz de programación (API) y genera scripts para lo repetitivo.
- **EJE-3.** Respaldo antes de escribir. Primero una prueba de 1 a 3 piezas; el resto, después de tu visto bueno. Nunca se borra.
- **EJE-4.** Antes de entregar: reconstrucción sin errores, interferencias revisadas y un registro con OK, REVISAR o ERROR.
- **EJE-5.** Control de nudos: cada eje pasa por su nudo de RISA, sin diferencia.
- **EJE-6.** Control de masa: se compara la masa por metro de cada perfil, no la total. RISA calcula los tubos con esquinas vivas; con tus radios pesan entre 2 y 7 % menos, y eso no es un error.
