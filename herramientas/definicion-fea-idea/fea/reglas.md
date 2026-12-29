# FEA de uniones: forma de trabajo

Generado por `construir.py` desde `reglas.json` (28 dic 2026). No editar a mano.

El color no verifica nada. Una simulación vale cuando está escrito antes de correr qué se lee, dónde y contra qué límite, y cuando la malla, el equilibrio y un caso conocido lo respaldan.

## Pasos
1. **¿Hace falta?.** Existe la verificación por norma del nudo y queda una pregunta que la norma no contesta: cómo se reparte la fuerza, o una pieza fuera de tabla. Puerta: Pregunta escrita y acuerdo para simular (responsable).
2. **Ficha del nudo.** Se cuentan las barras que RISA junta en el nudo y se comparan con el STEP. Se anotan materiales, cordones, combinaciones y supuestos. Puerta: Barras de RISA = barras del modelo (ia).
3. **Criterios y control del método.** Se fija elemento, malla, vínculos y límites, cada uno con su fuente. Se corre un caso conocido por cada tipo de lectura que se va a usar. Puerta: Criterios aprobados y un caso conocido dentro del límite para cada tipo de lectura (responsable).
4. **Hoja de lectura.** Un dibujo con los cortes y cordones a leer, y una tabla: qué magnitud, dónde, para qué y contra qué cláusula. Puerta: Hoja aprobada antes de correr (responsable).
5. **Armado y malla.** Geometría del STEP, cordones como sólidos, barras barridas y encuentro en tetraedros parejos. Se generan las tres mallas. Puerta: Controles de malla cumplidos y figura del armado revisada (ia y responsable).
6. **Corrida.** Primero la malla gruesa, para probar todo el circuito. Después la media y la fina. Seis cargas unitarias por extremo de barra. Puerta: Sin errores en el informe del programa (ia).
7. **Controles de la corrida.** Reacciones, fuerza de los cordones contra la carga y cambio entre mallas. Puerta: Controles de corrida dentro del límite (ia).
8. **Combinar y comparar.** Se combinan las cargas unitarias con los esfuerzos de RISA, de una combinación por vez. Se compara con la memoria y con IDEA StatiCa. Puerta: Toda diferencia mayor que 10 %, con causa o declarada abierta (ia).
9. **Post proceso.** Las nueve figuras tipo, con su lectura. Se busca lo que la hoja no preveía. Puerta: Catálogo completo y cada figura mirada (ia).
10. **Revisión e informe.** Otro revisor rehace los casos que gobiernan. Se informa qué verifica, qué no y qué queda abierto. Puerta: Revisión independiente hecha; los cambios van como propuesta (revisor y responsable).

## Alcance: para qué sirve
- **ALC-1** (Ya vigente) Primero se verifica por norma. El FEA se hace después, si hace falta y con acuerdo. Motivo: La capacidad de la norma ya incluye plasticidad, tolerancias y ensayos que un modelo elástico no ve. Fuente: Normas de trabajo §6.3 y §6.8.
- **ALC-2** (Regla del responsable) No alcanza con leer números o ver colores. El modelo, los criterios y la lectura se justifican por escrito. Motivo: El FEA siempre da un resultado, también cuando el modelo está mal. Fuente: Fede, 25 dic.
- **ALC-3** (Regla del responsable) El armado se revisa conceptualmente antes de tomar resultados. Motivo: Un error de armado no se ve en el mapa de tensiones. Fuente: Fede, 25 dic.
- **ALC-4** (Regla del responsable) El alcance se escribe en cada informe: acero elástico, con contacto y pretensado de bulones en las uniones abulonadas. Cada unión abulonada cierra con su propio control. Motivo: Un modelo sin contacto ni pretensado no representa a una unión abulonada. Fuente: Responsable, 28 dic 2026.
- **ALC-5** (Regla del responsable) El FEA se hace en la unión más exigida de cada tipo, en lo que la norma no cubre y donde la memoria e IDEA StatiCa difieran más de 10 % sin causa. No se hace en todas las uniones. Motivo: El FEA de todas las uniones puede llevar demasiado tiempo. IDEA StatiCa se corre en todas y alcanza para las demás. Fuente: Responsable, 28 dic 2026 (D-152).

## Geometría
- **GEO-1** (Regla del responsable) El modelo lleva todas las barras que RISA junta en el nudo. Motivo: Si falta una, sus esfuerzos no se pueden cargar y el nudo no está en equilibrio. Fuente: Fede, 25 dic.
- **GEO-2** (Aprobada) La geometría sale del STEP real. Si al STEP le falta una barra, se toma del STEP vecino y se anota. Motivo: El eje de RISA no tiene espesores, luces ni despuntes. Fuente: Normas de trabajo §4.5; Responsable, 28 dic 2026.
- **GEO-3** (Aprobada) Cada barra se corta a tres anchos o más del último cordón. Si no se puede, se declara y ahí no se leen tensiones. Motivo: La carga entra repartida como en una barra. Cerca del corte la tensión es la de esa carga ideal. Fuente: CIDECT 8, apéndice C; Saint-Venant en Cook, p. 128 y 250.
- **GEO-4** (Aprobada) Cada cordón de filete es un sólido propio, pegado solo por sus dos catetos, con la raíz abierta. Una soldadura de penetración completa se modela continua. Motivo: Si la raíz de un filete se pega, parte de la fuerza pasa por la raíz y el cordón informa otra: en el control dio 1,44 y 0,66 veces la real, con las reacciones bien. Fuente: Guía de uniones del repo; la forma del cordón, CIDECT 8, apéndice C, p. 92 a 97.
- **GEO-5** (Regla del responsable) El cateto es el espesor de la pieza más delgada de las dos, salvo que quede muy sobredimensionado. Una chapa apoyada de plano sobre otra pieza y soldada por su borde tiene además un máximo: AISC 360-22, J2.2b, borde de menos de 6 mm, hasta el espesor; desde 6 mm, el espesor menos 2 mm. Motivo: El STEP no trae cordones. En un borde de 4,75 mm el máximo es 4,75 mm; con más cateto el modelo da un uso menor que el real. El tamaño del filete se mide por cateto: AISC 360-22, tabla J2.4, nota [a]. La resistencia se calcula con la garganta, 0,707 del cateto si los dos catetos son iguales (J2.2a). El máximo existe porque el soldador puede fundir la esquina del borde y el cordón parece más grande de lo que es (comentario de AISC 360-22, J2.2b). Una pieza apoyada de canto no tiene ese borde: con 6,35 mm de espesor, el cateto puede ser 6,35 mm. IDEA StatiCa controla el máximo sólo en chapas de plano, soldadas por el borde. Fuente: AISC 360-22, J2.2b y su comentario; IDEA StatiCa, control de componentes AISC; Responsable, 28 dic 2026.
- **GEO-6** (Aprobada) El espesor de los tubos se declara: nominal, como el STEP, o de cálculo, como la norma. Al comparar con otro método se dice cuál usa cada uno. Motivo: NS-2 usa el nominal del STEP. La memoria y IDEA usan 0,93 del nominal con AISC. Fuente: D-119.

## Malla
- **MAL-1** (Regla del responsable) Malla uniforme, sin nodos ni elementos duplicados o superpuestos. Motivo: Un elemento duplicado suma rigidez. Un nodo duplicado abre una fisura que no se ve. Fuente: Fede, 25 dic.
- **MAL-2** (Regla del responsable) Se controla distorsión, ortogonalidad y jacobiano en todos los elementos. Motivo: Un elemento muy torcido da una tensión falsa sin avisar. Fuente: Fede, 25 dic.
- **MAL-3** (Aprobada) Barras en malla barrida. Encuentro en tetraedros parejos de 10 nodos. Las dos zonas comparten nodos. Motivo: La malla barrida da estable desde la gruesa. En el encuentro la geometría no se deja mapear. Fuente: Comparación propia con hexaedros; los nudos usan prismas, sin probar por separado. Cook, p. 273 (el de 4 nodos se traba).
- **MAL-4** (Aprobada) En los radios los elementos son curvos, con 12 divisiones por vuelta. Motivo: Con lados rectos a los tubos les faltaba entre 1,4 y 2,7 % de área. Fuente: Propio, aprobado (D-143).
- **MAL-5** (Aprobada) Tres mallas con razón de tamaño constante, cerca de 1,41, en los cordones y también en el resto. Con las tres se extrapola al valor límite. Motivo: Con dos mallas no se sabe si el resultado se acerca a un valor o sigue subiendo. Si solo se refina el cordón, la prueba es incompleta. Fuente: Cook, § 9.7, p. 330 y 331.
- **MAL-6** (Aprobada) La malla fina lleva tres elementos o más sobre la cara del cordón. Motivo: Con menos, la fuerza del cordón todavía puede cambiar al refinar. Fuente: Gokhale, p. 74.

## Cargas y vínculos
- **CAR-1** (Ya vigente) Los esfuerzos son los de RISA, tal cual, de la corrida vigente. Se anota versión y fecha. Motivo: En el puente la V23 traía un perfil equivocado y hubo que rehacer con la V24. Fuente: Normas de trabajo §6.8.
- **CAR-2** (Regla del responsable) Cada lectura de resistencia usa una sola combinación. Nunca se mezclan máximos. El rango de fatiga compara el mismo punto en dos combinaciones completas. Motivo: Los máximos de combinaciones distintas no ocurren juntos y no están en equilibrio. Fuente: Fede, 10 dic; la aclaración de fatiga sale de D-125 y D-127.
- **CAR-3** (Aprobada) Se corren seis cargas unitarias por extremo: tres fuerzas y tres momentos. Después se combinan. Motivo: En elástico lineal una corrida sirve para todas las posiciones del carro. Sirve para una nueva versión de RISA solo si en el nudo no cambió ninguna sección, espesor ni posición. Fuente: Superposición lineal.
- **CAR-4** (Aprobada) Un solo extremo fijo. Con los esfuerzos completos de RISA, su reacción tiene que dar el esfuerzo de RISA de esa barra. Motivo: Es el control de equilibrio más barato. Con dos extremos fijos se pierde. Fuente: Equilibrio.
- **CAR-5** (Aprobada) La reacción de una rueda u otra carga aplicada en el nudo se incluye como una carga más. Motivo: En los nudos del riel la rueda del carro cae sobre el nudo en dos posiciones. Fuente: Puente, NS-1 y NS-10.
- **CAR-6** (Aprobada) Si la memoria anula momentos de extremo, el nudo se combina dos veces: sin esos momentos y con todos los de RISA. Se informan los dos y el momento que queda sin equilibrar. Motivo: Es lo que más cambia el resultado. En NS-2 la chapa de la diagonal pasa de 0,32 a 0,58 a fatiga. Fuente: D-107 y D-134, que son decisiones del puente.
- **CAR-7** (Aprobada) Con contacto o pretensado no se suman cargas unitarias. Se corre completa cada combinación que gobierna, con el pretensado aplicado antes. Motivo: El contacto abre y cierra según la carga: el resultado deja de ser proporcional. Fuente: Linealidad: solo vale sin contacto; Responsable, 28 dic 2026.
- **CAR-8** (PROPUESTA, sin aprobar) La fricción se resuelve con multiplicadores de Lagrange (ALGO_FROT='STANDARD'), nunca penalizada. Motivo: En un bloque con 3 000 N teóricos, la penalizada dio 848 N con pasos chicos y no avisó. Fuente: Control de un bulón, 29 dic 2026: proyectos/nomade/scrapper/simulacion/control-bulon.

## Lectura
- **LEC-1** (Regla del responsable) Antes de correr se escribe qué tensión se lee, dónde y contra qué límite. Motivo: Así el criterio no se acomoda al resultado. Fuente: Fede, 25 dic (D-144).
- **LEC-2** (Aprobada) En cordones se lee la fuerza total, no el pico de tensión. Motivo: El pico del pie del cordón crece cada vez que se refina la malla. Fuente: Cook, p. 17 y 18.
- **LEC-3** (Aprobada) Donde la capacidad de la norma es plástica, se lee la fuerza que recibe la pieza, no su tensión elástica. Motivo: Son dos magnitudes distintas. La comparación daría un uso falso. Fuente: AISC 360-22, capítulo K, líneas de fluencia.
- **LEC-4** (Aprobada) En fatiga la tensión no se aumenta por concentración. Junto a un cordón se lee la nominal a 1,5 catetos del pie. La garganta y la punta de la barra tienen su propia lectura. Motivo: La categoría de la norma ya incluye el efecto del detalle, pero solo si ese detalle está en la tabla. Si no está, se para y se pregunta. Fuente: AISC 360-22, Apéndice 3, § 3.2; la distancia es la de IDEA StatiCa.
- **LEC-5** (Aprobada) La tensión pegada al cordón y en esquinas se muestra, pero no verifica nada. Motivo: Los dos controles con tubos publicados no cumplieron el 10 % en esa zona. Fuente: D-144.
- **LEC-6** (Regla del responsable) Los dos cordones de una chapa se verifican juntos, como grupo. La lectura por separado se informa al lado. Motivo: En NS-2 se empujan entre sí con 40 kN y al sumarlos queda 0,2 kN: 0,42 juntos y 0,95 por separado. En el control de filete el empuje baja de 1,37 a 0,23 veces el tiro si la pared del tubo no puede flexionar: lo produce esa flexión. Fuente: AISC 360-22, J2.4; NS-2.
- **LEC-7** (Regla del responsable) La fuerza de cada pieza se cierra por equilibrio: los cordones de la barra suman la fuerza de la barra y los de borde la devuelven. La chapa se verifica con la fuerza completa; lo que pasa por el corte leído es solo un dato. Motivo: En NS-2 el equilibrio cierra con 0,04 % de diferencia. Por el corte leído pasan 73 de los 91 kN y el resto llega a los bordes sin cruzarlo: con 73 el uso parecería menor que el real. Fuente: Equilibrio; Decisión interna (D-149).

## Gráficos
- **GRA-1** (Aprobada) Escala fija de 0 a la fluencia, en 11 bandas. Lo que la pasa va en magenta. Motivo: Con escala automática, dos figuras del mismo nudo no se pueden comparar. Fuente: Serie de NS-2.
- **GRA-2** (Aprobada) Cada figura dice corrida, posición del carro, nudo, caso de carga y si lleva el factor de RISA. Motivo: Sin eso nadie puede repetirla ni discutirla. Fuente: Serie de NS-2.
- **GRA-3** (Aprobada) La tensión se promedia por nodo dentro de cada pieza, nunca entre piezas distintas. Motivo: En la frontera entre chapa y cordón el promedio borra el salto real. Fuente: Cook, p. 28; Bathe, p. 269; normas §7.6.
- **GRA-4** (Regla del responsable) Se muestran las aristas reales de los elementos, no líneas agregadas por el dibujo. Motivo: Un corte mal dibujado hizo pensar que la malla estaba encimada. Fuente: Fede, 25 dic.
- **GRA-5** (Aprobada) Las nueve figuras tipo son obligatorias en cada nudo. Cada una lleva una frase con lo que hay que mirar. Motivo: En NS-2 fueron las figuras 5 a 8 las que mostraron la flexión de la pared, que ninguna tabla traía. Fuente: Serie de NS-2, elogiada por Fede el 25 dic.

## Informe y registro
- **INF-1** (Ya vigente) Todo queda «a verificar» hasta la revisión independiente. Motivo: Quien arma el modelo no ve sus propios errores. Fuente: Normas de trabajo §15.
- **INF-2** (Aprobada) Si la revisión obliga a corregir algo, se vuelve a revisar. Motivo: Una corrección también puede traer un error. Fuente: NS-2 está en esa situación.
- **INF-3** (Regla del responsable) El FEA no cambia ninguna pieza. Informa, y los cambios van como propuesta al final de la memoria, con alternativas. Motivo: La decisión sobre el diseño es del responsable. Fuente: D-141.
- **INF-4** (Ya vigente) El caso queda como texto en el repo: malla, cargas, corrida y lectura en scripts. Mallas y resultados pesados, no. Motivo: Cualquiera tiene que poder repetirlo sin preguntar. Fuente: Procedimiento de simulación, reglas 3 y 10.
- **INF-5** (Aprobada) El FEA va como anexo de la memoria del nudo, con la hoja de lectura, los controles y las nueve figuras. Recién cuando cierre la comparación con IDEA StatiCa. Motivo: La guía del repo no permite usarlo en una memoria hasta cerrar ese piloto. Fuente: Guía de uniones del repo.
- **INF-6** (Aprobada) El informe dice programa y versión. Si cambia la versión, se repite el control del método. Motivo: El mismo caso puede dar distinto con otra versión. Fuente: Procedimiento de simulación, regla 5; Responsable, 28 dic 2026.

## Controles
- **C-MAL-1** Área de cada barra contra el STEP. Límite: 0,1 % (Aprobado).
- **C-MAL-2** Volumen de cada chapa contra el STEP. Límite: 0,5 % (Aprobado).
- **C-MAL-3** Nodos coincidentes. Límite: 0 (Tu regla).
- **C-MAL-4** Caras en más de dos elementos. Límite: 0 (Tu regla).
- **C-MAL-5** Volumen por elementos contra el encerrado por la superficie. Límite: Iguales (Propio).
- **C-MAL-6** Razón de tamaño entre mallas. Límite: Cerca de 1,41 en cordones y en el resto (Aprobado).
- **C-MAL-7** Elementos sobre la cara del cordón, malla fina. Límite: 3 o más (Gokhale, p. 74).
- **C-MAL-8** Jacobiano, mínimo sobre máximo. Límite: ≥ 0,5 (Propio).
- **C-MAL-9** Colapso (altura relativa del tetraedro). Límite: ≥ 0,1 (Gokhale, p. 129).
- **C-MAL-10** Sesgo volumétrico en los cordones. Límite: ≤ 0,7 (Gokhale, p. 130).
- **C-MAL-11** Sesgo volumétrico en el resto. Límite: ≤ 0,7 (Gokhale, p. 130).
- **C-MAL-12** Ángulo entre caras. Límite: 10° a 160° (Propio).
- **C-MAL-13** Calidad de los prismas de las barras. Límite: Igual que tetraedros (Aprobado).
- **C-MAL-14** Área pegada de cada cordón. Bloquea la corrida. Límite: Cateto × largo (Guía de uniones del repo).
- **C-COR-1** Reacción contra la carga unitaria. Límite: 2 % (Aprobado).
- **C-COR-2** Fuerza de los cordones de cada pieza contra su carga. Límite: 2 % (Aprobado).
- **C-COR-3** Reacción contra RISA, por combinación, con esfuerzos completos. Límite: 2 % (Aprobado).
- **C-COR-4** Malla media contra fina, usos mayores que 0,2. Límite: 5 % (Gokhale, p. 70 (5 a 10 %)).
- **C-COR-5** Extrapolación al valor límite con las tres mallas. Límite: Diferencia informada (Aprobado).
- **C-COR-6** Fuerza que pasa por cada corte contra la fuerza de la barra. Límite: Total, o diferencia explicada (Aprobado).
- **C-COR-7** Simetría: carga simétrica, respuesta simétrica. Límite: 2 % (Aprobado).
- **C-RES-1** Caso publicado: tensión junto a una punta de chapa. Límite: 10 % (Aprobado).
- **C-RES-2** Caso publicado: pared de tubo junto a una chapa. Límite: 10 % (Aprobado).
- **C-RES-3** Caso conocido: filete con raíz abierta y fuerza por cordón. Límite: 10 % (Aprobado).
- **C-RES-4** Uso contra la memoria, usos mayores que 0,2. Límite: 10 %, o causa escrita (Aprobado).
- **C-RES-5** Cordón por cordón contra IDEA StatiCa. Límite: Causa escrita (Aprobado).
- **C-RES-6** Todas las fuerzas del nudo tienen su verificación. Límite: Ninguna sin cubrir (Aprobado).
- **C-RES-7** Tensión sobre la fluencia lejos del pie del cordón. Límite: Explicada (Aprobado).
- **C-RES-8** Revisión independiente. Límite: Hecha, y repetida si hubo cambios (Normas §15).

## Qué se lee
- **Cordones:** Fuerza total y momento de la interfaz; con eso, fuerza por milímetro. Para: Resistencia y fatiga. Contra: AISC 360-22, J2.4 y J4; Apéndice 3, categoría F.
- **Corte A: chapa en la punta de la barra:** Fuerza normal, corte y momentos en el ancho de Whitmore (ancho de chapa que trabaja). Para: Resistencia y fatiga. Contra: Interacción del Manual AISC; categoría E.
- **Corte B: chapa a 1,5 catetos del pie:** Tensión perpendicular al cordón, promediada en el espesor. Para: Fatiga. Contra: Categorías C y C″.
- **Corte C: tubo a 1,5 catetos de la chapa:** Fuerza y momento de la sección completa. Para: Fatiga; casi un control de equilibrio. Contra: Categoría E.
- **Pared del tubo que recibe:** Fuerza y momento que le entrega el cordón. Para: Resistencia. Contra: AISC 360-22, capítulo K.
- **Pie del cordón, esquinas y punta de chapa:** Mapa de tensión. Para: Ubicar el camino de la fuerza. Contra: No verifica.

## Gráficos
- **Deformada.** Cómo se mueve el nudo, ampliado, con el contorno original. Mirar: Que el movimiento sea el esperado para esa carga y que ninguna pieza se despegue o atraviese otra. Evita: Vínculos o cargas al revés, piezas sueltas.
- **Tensión en el nudo completo, dos estados.** Por dónde pasa la fuerza con dos posiciones de la carga. Mirar: Qué barras trabajan en cada estado y si el camino coincide con la ficha. Evita: Tomar como única una combinación que carga solo parte del nudo.
- **Chapas solas, con los cortes.** Las chapas aisladas y los cortes donde se lee. Mirar: Que el corte no caiga en el pico ni sobre un cordón. Evita: Leer en un lugar distinto del que dice la hoja.
- **Segundo grupo de chapas.** Lo mismo, con el estado que carga esas chapas. Mirar: Que cada chapa se mire con la combinación que la gobierna. Evita: Dar por descargada una chapa mirada con el estado equivocado.
- **Pieza que recibe, sola.** La barra pasante sin las demás. Mirar: Las huellas de cada chapa en la pared y si hay flexión local. Evita: Terminar la verificación en el cordón y olvidar la pared.
- **Corte por los cordones.** Garganta, raíz abierta y espesor de la pared. Mirar: Que la fuerza pase por la garganta y no por la raíz. Signo contrario en las dos caras indica flexión. Evita: Raíz pegada por error.
- **Las tres mallas, lado a lado.** La misma zona con malla gruesa, media y fina. Mirar: Si una zona es igual en las tres, es real. Si solo sube junto al cordón, es numérica. Evita: Confundir un pico de malla con una tensión, o al revés.
- **Convergencia.** Perfil de tensión al alejarse del cordón y uso de cada lectura por malla. Mirar: A qué distancia se juntan las tres curvas y cuánto cambia cada uso. Evita: Informar un número que todavía depende de la malla.
- **FEA contra memoria.** Los usos de cada verificación, uno al lado del otro. Mirar: Dónde el FEA da más que la memoria: ahí hay una fuerza que no se contó. Evita: Mirar solo el uso máximo.

## Cuándo parar y preguntar
- Falta un dato o dos fuentes se contradicen.
- Un control falla y la única salida es aflojar el límite.
- Una pieza queda suelta y habría que inventar una unión para que corra.
- La malla no entra en la memoria de la PC. Con 16 GB, la mayor que corrió tiene 669 962 nodos.
- El FEA contradice a la memoria y la causa no aparece.
- Aparece tensión sobre la fluencia donde la hoja de lectura no preveía leer.
- El detalle no está en la tabla de fatiga de la norma.

## Qué se entrega
- **CASO.md:** Ficha: pregunta, barras, materiales, corrida de RISA, supuestos
- **LECTURA.md y su dibujo:** Qué se lee, dónde y contra qué, aprobado antes de correr
- **datos.py y mesh.py:** Geometría del STEP, cordones y las tres mallas
- **params.json y check.py:** Datos del caso en un solo lugar y controles que cortan si algo falla
- **calidad.py:** Controles de malla
- **caso.comm y correr.sh:** Corrida de cargas unitarias en Code_Aster
- **equilibrio.py, lectura.py y comparar.py:** Controles de corrida, lectura y comparación con la memoria
- **post_imagenes.py e imagenes/:** Las nueve figuras tipo
- **RESULTADOS.md:** Conclusión, controles, tablas, causas y lo que queda abierto

## Por definir
- **Mallas de NS-2.** No cumplen la razón de tamaño, falta medir el área pegada de los cordones y se corrieron con cordones de 6 mm. Propuesta: Rehacer las tres con el cateto de la norma y volver a correr antes de otro nudo.
- **Límite de sesgo.** El 0,7 de Gokhale no se cumple en 13,5 % de los tetraedros de los cordones de NS-2 ni en 7,2 % del resto. Propuesta: Mantener 0,7. Donde no se cumpla se prueba otra malla: si las lecturas cambian más de 5 %, no se acepta.
- **Pared del tubo junto a una chapa, a fatiga.** En NS-2 la pared del larguero se flexiona y no hay verificación que la cubra. Propuesta: Buscar el detalle en AISC 360-22, Apéndice 3. Si no está, lo decide el responsable.
