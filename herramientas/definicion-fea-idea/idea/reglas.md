# IDEA StatiCa: forma de trabajo

Generado por `construir.py` desde `reglas.json` (28 dic 2026). No editar a mano.

IDEA StatiCa controla la memoria, no la reemplaza. El modelo tiene que ser la unión real: mismas piezas, mismos cordones y una combinación por caso. Un 75 % en soldaduras no significa 25 % de reserva.

## Pasos
1. **Ficha de la unión.** Piezas, cordones, bulones, barra que pasa de largo y corridas de RISA. Se busca si ya hay un modelo hecho. Puerta: Piezas contadas contra el STEP (ia).
2. **Copia de trabajo.** Se trabaja sobre una copia. Los modelos del responsable no se tocan. Puerta: Copia identificada con unión y versión de RISA (ia).
3. **Materiales y espesores.** Aceros del proyecto y espesor de cálculo de los tubos. Puerta: Materiales leídos de vuelta del modelo (ia).
4. **Geometría.** Barras en su posición real, chapas del CAD, cortes, bulones y cordones. Puerta: Modelo comparado con el CAD y con el original (ia).
5. **Cargas.** Una combinación por caso, llevada al punto donde actúa cada barra. Puerta: Suma de fuerzas y momentos del nudo cerrada (ia).
6. **Auditoría del armado.** Largo de cada cordón contra el borde de su chapa, y una imagen por modelo. Puerta: Controles de armado cumplidos y láminas revisadas (ia y responsable).
7. **Cálculo.** Todos los casos en una sola llamada. Puerta: Todos los casos llegan al 100 % de la carga (ia).
8. **Lectura.** Soldaduras, bulones, placas, avisos de detalle y casos que no llegan al total. Puerta: Controles de resultado cumplidos (ia).
9. **Comparación.** Contra la memoria y, donde exista, contra el FEA, cordón por cordón. Puerta: Toda diferencia grande, con causa o declarada abierta (ia).
10. **Revisión e informe.** Tabla de uniones, imágenes, diferencias con la obra y lo que falta modelar. Puerta: Revisión independiente hecha; los cambios van como propuesta (revisor y responsable).

## Alcance: para qué sirve
- **ALC-1** (Ya vigente) IDEA es un control lado a lado con la memoria. La verificación que rige es la de la norma del proyecto. Motivo: Si los dos dan distinto, primero se revisa la ficha y el camino de la fuerza. Fuente: Skill de verificación de uniones, paso 7.
- **ALC-2** (Aprobada) En fatiga se usa solo la tensión nominal a 1,5 catetos del pie del cordón, que después se compara con la norma. Motivo: IDEA entrega la tensión, no la verificación. Fuente: Documentación de IDEA StatiCa, análisis de fatiga.
- **ALC-3** (Aprobada) La tensión pegada al cordón no se lee en IDEA. Motivo: IDEA declara que su modelo no sirve para eso y recomienda uno aparte, más fino. Fuente: Documentación de IDEA StatiCa, límites del punto caliente.
- **ALC-4** (Regla del responsable) Los hallazgos se informan. Ninguna pieza se cambia desde el modelo de IDEA. Motivo: Lo que está en producción lo decide el responsable. Fuente: D-140 y D-141.
- **ALC-5** (Regla del responsable) IDEA StatiCa se corre en todas las uniones. Motivo: Es rápido, y con la verificación por norma alcanza. El FEA queda para las uniones que elige la regla de alcance del FEA. Fuente: Responsable, 28 dic 2026 (D-152).

## Armado
- **ARM-1** (Regla del responsable) Se toman como guía los modelos que el responsable ya hizo. Motivo: Muestran la lógica de armado que se espera. Fuente: Fede, 25 dic.
- **ARM-2** (Aprobada) Siempre se trabaja sobre una copia, con la unión y la versión de RISA en el nombre. Motivo: Pisar un modelo ajeno no se puede deshacer. Fuente: Modelos del Scrapper.
- **ARM-3** (Aprobada) La geometría sale del CAD: punta de cada tubo, contorno de chapa, luz y despunte. Motivo: El eje de RISA junta en un punto lo que en obra está separado. En la unión central, RISA pone los nudos a 63 mm y el CAD a 119. Fuente: Modelos del Scrapper.
- **ARM-4** (Aprobada) La barra que pasa de largo se fija como portante y continua. Motivo: Si se elige otra, el desequilibrio del nudo pasa por la unión y la carga de más. Fuente: Modelos del Scrapper.
- **ARM-5** (Regla del responsable) Toda barra se corta recta, por la caja que envuelve a la otra pieza. Después se cuenta cada cordón y se repone el que falte. Excepción: donde se cruzan dos diagonales, la punta sigue el ángulo del cruce con 1 mm de luz. Motivo: Así sale el tubo de la cortadora. Con este corte IDEA puede perder cordones sin avisar. Fuente: Responsable, 28 dic 2026.
- **ARM-6** (Aprobada) El apoyo entre piezas que en obra se tocan se modela como contacto. Si no se modela, se declara. Motivo: En la unión central los rieles no se tocan en el modelo y los bulones llevan toda la compresión: 98,6 %. Fuente: Modelo UP S.
- **ARM-7** (Aprobada) Una pieza auxiliar, como el tubo que representa la rueda, se nombra como auxiliar y no entra en el resultado. Motivo: Al abrir el archivo, su cordón aparece con 89,8 % y no existe en la obra. Fuente: Modelo UP S.
- **ARM-8** (Regla del responsable) El cateto es el espesor de la pieza más delgada de las dos, salvo que quede muy sobredimensionado. Una chapa apoyada de plano sobre otra pieza y soldada por su borde tiene además un máximo: AISC 360-22, J2.2b, borde de menos de 6 mm, hasta el espesor; desde 6 mm, el espesor menos 2 mm. Motivo: Un borde de 4,75 mm admite 4,75 mm. Un cateto mayor da un uso menor que el real. El tamaño del filete se mide por cateto: AISC 360-22, tabla J2.4, nota [a]. La resistencia se calcula con la garganta, 0,707 del cateto si los dos catetos son iguales (J2.2a). El máximo existe porque el soldador puede fundir la esquina del borde y el cordón parece más grande de lo que es (comentario de AISC 360-22, J2.2b). Una pieza apoyada de canto no tiene ese borde: con 6,35 mm de espesor, el cateto puede ser 6,35 mm. IDEA StatiCa controla el máximo sólo en chapas de plano, soldadas por el borde. Fuente: AISC 360-22, J2.2b y su comentario; IDEA StatiCa, control de componentes AISC; Responsable, 28 dic 2026.
- **ARM-9** (Aprobada) IDEA StatiCa guarda el tamaño del cordón como garganta. Se carga el cateto por 0,707: 4,49 mm para un cateto de 6,35 y 3,36 mm para uno de 4,75. Después se lee en el reporte que el cateto sea el pedido. Motivo: Si se carga el cateto en ese campo, el cordón queda 1,41 veces más grande y su uso sale menor que el real. Fuente: Reportes de IDEA StatiCa del 21 nov 2026: garganta 6,0 mm, cateto 8,5 mm.

## Materiales
- **MAT-1** (Aprobada) Aceros con los valores de la norma del proyecto. En el Scrapper: chapas F-24, placas con rosca F-36 y tubos TE-20. Motivo: La biblioteca de IDEA trae aceros de otros países. Fuente: IRAM-IAS U 500-42 y U 500-2592 (D-119).
- **MAT-2** (Aprobada) Tubos con costura con 0,93 del espesor nominal, si se calcula con AISC. Motivo: Es el espesor de cálculo de la norma. El nominal da de menos. Fuente: AISC 360, B4.2, según el registro del proyecto; releer antes de usar.
- **MAT-3** (Aprobada) Después de cambiar un material se vuelve a leer del modelo, uno por uno. Motivo: La importación puede cambiar cordones, orígenes y largos sin avisar. Fuente: Modelos del Scrapper.

## Cargas
- **CAR-1** (Ya vigente) Los esfuerzos salen de la corrida vigente de RISA, sin cargas propias agregadas. Motivo: Un modelo propio para completar cargas no está en equilibrio con la estructura. Fuente: Normas de trabajo §6.8.
- **CAR-2** (Regla del responsable) Cada caso es una sola combinación. Motivo: Los máximos mezclados no están en equilibrio. Fuente: Fede, 10 dic.
- **CAR-3** (Aprobada) Si el eje de la barra está corrido del nudo, la fuerza se lleva con su momento. En una articulación, el punto de carga va en el eje del pasador. Motivo: Sin el momento la unión parece menos cargada. En un pasador libre aparece un momento que no existe: 1387 N·m en el apoyo del pistón. Fuente: Modelos del Scrapper.
- **CAR-4** (Aprobada) El signo y los ejes se prueban con un caso simple antes de cargar todos. Motivo: IDEA toma la fuerza que la barra hace sobre la unión, en los ejes de la barra: tracción positiva. Fuente: Modelos del Scrapper.
- **CAR-5** (Aprobada) Si se agrupan casos o se dejan afuera, se escribe cuáles y por qué. Motivo: En la unión central se calcularon 70 de 87: los otros solo cambian momentos que no se aplican. Fuente: Modelo UP S.
- **CAR-6** (Regla del responsable) Si la memoria anula momentos de extremo, se calculan los dos juegos: sin esos momentos y con todos los de RISA. Motivo: Las diagonales trabajan como bielas: CIDECT 3 no recomienda el análisis con uniones rígidas porque exagera sus momentos. A fatiga no se pueden descartar sin mirar: AISC 360-22, Apéndice 3, §3.2 pide sumar las tensiones por excentricidad y CIDECT 8, tabla 2.2 las amplifica. Por eso el juego con momentos queda como control. Fuente: Decisión interna (D-149, D-107 y D-124); CIDECT 3; AISC 360-22, Apéndice 3.

## Lectura
- **LEC-1** (Aprobada) En soldaduras, cerca de 75 % el cordón ya está plastificando. No se informa como reserva. Motivo: IDEA reparte el pico a lo largo del cordón. Muchos nudos dan 75 % con usos de 0,24 a 0,91 en la memoria. Fuente: Documentación de IDEA StatiCa, soldaduras; 37 modelos.
- **LEC-2** (Ya vigente) Para comparar con la memoria o el FEA se usa la estimación de capacidad del cordón (uso parejo). El elemento más cargado queda para la verificación propia de IDEA. Motivo: El pico y el uso medio no son la misma magnitud. Fuente: Skill de verificación de uniones, paso 7.
- **LEC-3** (Aprobada) En placas se lee la deformación plástica, con límite de 5 %. Todo valor mayor que 1 % se comenta. Motivo: La placa del apoyo del pistón da 4,04 %: pasa, pero cerca del límite. Fuente: Documentación de IDEA StatiCa; el 1 % es propio.
- **LEC-4** (Aprobada) Se mira qué porcentaje de la carga llegó a aplicar. Si es menos de 100 %, no verifica. Motivo: En el pivote del redler llegó a 84 %. Fuente: Modelo NC-14.
- **LEC-5** (Aprobada) Todo resultado en cero o «no calculado» es un modelo mal armado hasta demostrar lo contrario. Motivo: Es la señal de una pieza suelta. Fuente: Modelos del Scrapper.
- **LEC-6** (Aprobada) Los avisos de detalle de soldadura se informan con su causa probable. Motivo: Marcan tamaños mínimos y máximos, no resistencia, y no dicen en qué cordón. Fuente: Tres modelos del Scrapper.

## Gráficos
- **GRA-1** (Regla del responsable) Una imagen de cada modelo, para revisar el armado. Motivo: Es la forma más rápida de ver una barra suelta o una chapa de más. Fuente: Fede, 25 dic.
- **GRA-2** (Aprobada) Barras celestes, chapas azules, cordones y bulones amarillos, con el nombre de cada barra. Motivo: Con los mismos colores siempre, una pieza rara salta a la vista. Fuente: Láminas del Scrapper.
- **GRA-3** (Regla del responsable) Cada unión lleva las cuatro figuras del catálogo. El FEA y la memoria se comparan en el mismo gráfico. Motivo: Un porcentaje suelto no dice de qué método sale. Fuente: Catálogo de esta página.

## Uso del programa
- **AUT-1** (Aprobada) Todos los casos en una sola llamada de cálculo. Motivo: Cada operación se descuenta del cupo de la cuenta. Fuente: Modelos del Scrapper.
- **AUT-2** (Aprobada) El servicio que se abre se cierra al terminar. Motivo: Mientras está abierto ocupa la licencia. Fuente: Skill de la API de IDEA StatiCa.
- **AUT-3** (Aprobada) Cada cambio se comprueba en el modelo, no en la respuesta del programa. Motivo: El servicio puede contestar que salió bien y no haber creado la pieza. Fuente: Skill de la API de IDEA StatiCa.
- **AUT-4** (Aprobada) Los scripts quedan en el repo y los archivos .ideaCon en la carpeta del proyecto. Motivo: Un modelo tiene que poder rehacerse cuando cambia RISA. Fuente: Normas de trabajo §14.1.

## Controles
- **C-ARM-1** Piezas del modelo contra el STEP. Límite: Todas (Skill de uniones).
- **C-ARM-2** Largo de cada cordón contra el borde de su chapa. Límite: ≥ 80 %, o contacto parcial justificado (Propio).
- **C-ARM-3** Geometría contra el modelo original. Límite: Sin cambios no buscados (Aprobado).
- **C-ARM-4** Tipo y perfil de cada barra. Límite: Iguales a RISA y al CAD (Aprobado).
- **C-ARM-5** Materiales y espesor de cálculo leídos de vuelta. Límite: Iguales a la norma (Aprobado).
- **C-ARM-6** Imagen de cada modelo mirada. Límite: Ninguna barra suelta ni pieza fuera de lugar (Regla).
- **C-CGA-1** Corrida de RISA vigente. Límite: La última aprobada (Normas §6.8).
- **C-CGA-2** Equilibrio del nudo en cada caso, con esfuerzos completos. Límite: 2 %. Sin momentos, se informa lo que falta (Aprobado).
- **C-CGA-3** Caso simple de signos y ejes. Límite: Tracción pura da tracción (Aprobado).
- **C-CGA-4** Casos calculados contra casos de RISA. Límite: Todos, o los omitidos con motivo (Aprobado).
- **C-CGA-5** Juego con todos los momentos de RISA. Límite: Calculado e informado (Aprobado).
- **C-RES-1** Carga aplicada. Límite: 100 % en todos los casos (IDEA StatiCa).
- **C-RES-2** Deformación plástica en placas. Límite: ≤ 5 % (IDEA StatiCa).
- **C-RES-3** Soldaduras y bulones. Límite: ≤ 100 % (AISC 360-22 en IDEA StatiCa).
- **C-RES-4** Avisos de detalle. Límite: Ninguno sin explicar (Aprobado).
- **C-RES-5** Sensibilidad a la malla en la unión que gobierna. Límite: 5 % (Aprobado).
- **C-RES-6** Pandeo de cartelas esbeltas. Límite: A fijar leyendo la documentación (Aprobado).
- **C-RES-7** Cordón por cordón contra memoria o FEA, con la estimación de capacidad. Límite: Causa escrita (Skill de verificación de uniones).
- **C-RES-8** Versión del programa en el informe. Límite: Una sola, escrita (Normas §7.5).
- **C-RES-9** Revisión independiente. Límite: Hecha, y repetida si hubo cambios (Normas §15).

## Qué se lee
- **Cordones:** Uso del elemento más cargado y estimación de capacidad. Para: Resistencia y comparación. Contra: φ·Rn de la norma. La estimación, contra memoria y FEA.
- **Bulones:** Tracción, corte, aplastamiento y combinado. Para: Resistencia. Contra: φ·Rn. El barrido de rosca va por la memoria.
- **Placas y paredes:** Deformación plástica. Para: Resistencia. Contra: 5 %.
- **Corte a 1,5 catetos del pie:** Tensión nominal. Para: Fatiga. Contra: Se compara afuera, con la categoría de la norma.
- **Carga aplicada:** Porcentaje alcanzado en el cálculo. Para: Validez. Contra: 100 %.
- **Avisos:** Tamaños mínimos y máximos de cordón, separación de bulones. Para: Detalle. Contra: Se revisa en el plano.

## Gráficos
- **Lámina de modelos.** Todos los modelos con la misma vista y los mismos colores. Mirar: Barras sueltas, chapas de más o de menos, cordones que faltan. Evita: Calcular un modelo mal armado.
- **Uso en IDEA contra uso en la memoria.** Un punto por modelo: el mayor uso de la memoria y el de soldaduras en IDEA. Mirar: Los puntos sobre la franja naranja: el cordón plastifica y el porcentaje ya no mide reserva. Evita: Informar 75 % como si sobrara 25 %.
- **El mismo cordón según cada método.** Memoria, FEA e IDEA para cada cordón de una unión. Mirar: Las barras grises largas: ahí los métodos no coinciden y falta una causa. En este ejemplo IDEA entra con el elemento más cargado. Evita: Comparar solo el máximo de cada método.
- **Tabla de resultados por unión.** Casos, soldaduras, bulones, placas, carga aplicada y uso de la memoria. Mirar: Qué gobierna cada unión y si coincide con lo que gobierna la memoria. Evita: Perder un caso que no llegó al total de la carga.

## Cuándo parar y preguntar
- El CAD y RISA tienen perfiles distintos en la misma barra.
- Un cálculo no llega al 100 % de la carga.
- Falta el detalle de una pieza comercial, como el clip de la cinta.
- IDEA y la memoria difieren mucho y la causa no aparece.
- El cupo de cálculo de la cuenta puede no alcanzar.
- Para que el modelo corra habría que agregar un cordón o un apoyo que no existe.

## Qué se entrega
- **Un archivo .ideaCon por unión:** Con el nombre de la unión y la versión de RISA
- **Láminas del armado:** Todos los modelos, con la misma vista
- **RESULTADOS.md:** Tabla de uniones, comparación con la memoria y diferencias con la obra
- **Scripts de armado, cargas, auditoría y cálculo:** Para rehacer todo cuando cambie RISA
- **Lista de lo que falta modelar:** Con el dato que se espera
- **Memoria en formato C:** Con el FEA como anexo donde exista

## Por definir
- **Clip de los apoyos deslizantes de la cinta.** Los 20 apoyos no tienen modelo. El clip probable es el VA 105, sin confirmar. Propuesta: No modelarlos hasta tener el clip definido y su plano o catálogo.
- **Cupo de cálculo de la cuenta.** La licencia está activa hasta diciembre de 2027. El saldo de cálculos no se conoce. Propuesta: Buscarlo en el portal de usuario de IDEA StatiCa. Mientras tanto, todos los casos en una sola llamada.
- **Modelos ya hechos.** Los 15 del puente usan RISA V23. En los 37 falta comparar cada cordón con el máximo de la norma. Faltan los momentos de RISA como control, el contacto entre rieles y el carro con tensores. Propuesta: Recalcularlos con estas reglas.
