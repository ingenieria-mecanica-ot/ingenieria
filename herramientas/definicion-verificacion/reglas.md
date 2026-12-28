# Verificación analítica de uniones y piezas: forma de trabajo

Generado por `construir.py` desde `reglas.json` (28 dic 2026). No editar a mano.

Las cuentas casi nunca fallan. Falla el camino de la fuerza o la elección del caso. Por eso no se calcula nada sin la ficha: piezas, superficies de paso, caso conocido y equilibrio.

## Pasos
1. **Alcance y normas.** Qué se verifica, qué queda afuera, qué norma decide y cuál va de control. Lo fija el subproyecto. Puerta: Tabla de normas y registro leídos.
2. **Inventario.** Todas las piezas que tocan la unión, medidas del STEP: barras, chapas, bulones y cordones, con material y espesor. Puerta: Piezas contadas contra el STEP.
3. **Superficies de paso.** Por dónde pasa la fuerza de una pieza a otra: bulones, cordón o contacto. Se dibuja el camino hasta la barra que sigue de largo. Puerta: Ningún eslabón salteado.
4. **Caso conocido.** Cada parte de la unión se asigna a un caso de la norma o del Manual AISC. El caso dice cómo se reparte la fuerza. Puerta: Caso con su cita, o interpretación aprobada.
5. **Fuerzas.** Esfuerzos de RISA, de una sola combinación por chequeo. Se reparten a cada superficie de paso. Puerta: Cada barra y cada chapa cierran su equilibrio.
6. **Resistencia.** Todos los modos de falla de cada eslabón, hasta la pieza que recibe la fuerza. Puerta: Un modo que no aplica lleva su motivo.
7. **Detalle constructivo.** Separaciones, bordes, cateto mínimo y máximo, largo de bulón, entrada de la llave. Puerta: Tabla de detalle cumplida, o apartamiento aceptado.
8. **Fatiga.** Solo después de cerrar la resistencia. Cada punto con su tensión y su categoría. Puerta: Ciclos y rango con su fuente.
9. **Controles.** Norma de control, orden de magnitud y, si corresponde, IDEA StatiCa o FEA. Puerta: Toda diferencia grande, con causa o declarada abierta.
10. **Memoria y revisión.** Se escribe con el estándar. Otro revisor rehace lo que gobierna. Los cambios van como propuesta al final. Puerta: Revisión independiente hecha.

## Caso: Cartela entre barras (unión, ok)
- Reconocer: La diagonal termina ranurada en una chapa. La chapa va soldada de canto a una o dos barras.
- Reparto: Dos bordes soldados: método de la fuerza uniforme (Manual AISC, parte 13). Si la geometría no lo cumple, el momento va al borde más rígido. Un solo borde: toda la fuerza por ese borde.
- 1. Diagonal: Fluencia del tubo (D2-1; φ 0,90)
- 1. Diagonal: Rotura del tubo en la ranura (D2-2, tabla D3.1; φ 0,75)
- 2. Filetes diagonal–chapa: Metal de aporte (J2.4; φ 0,75)
- 2. Filetes diagonal–chapa: Metal base de tubo y chapa (J4.2; φ 1,00 y 0,75)
- 3. Chapa: Fluencia en el ancho de Whitmore (J4-1; φ 0,90)
- 3. Chapa: Bloque de corte (J4-5; φ 0,75)
- 3. Chapa: Pandeo: K = 0,50 con dos bordes, 0,7 con uno (J4.4, capítulo E; φ 0,90)
- 3. Chapa: Borde: normal, corte y momento juntos (Manual 9-1; φ —)
- 4. Filetes chapa–barra: Metal de aporte y metal base (J2.4 y J4.2; φ 0,75 y 1,00)
- 5. Barra que recibe: Flexión de la cara y paredes laterales (DG 24, tabla 7-2; J10; φ según modo)
- Fatiga: Punta de la barra: 4.1, E. Chapa en Whitmore: 4.1, E. Barra en la punta de la chapa: 7.1, E. Pie y raíz del filete transversal: 5.7, C y C″. Garganta: 8.2, F.
- Cuidado: La cadena no termina en el cordón. Termina en la pared del tubo.

## Caso: Tubo contra tubo (unión, ok)
- Reconocer: Un tubo termina soldado sobre la cara de otro, sin chapa.
- Reparto: La fuerza entra por la cara del tubo que sigue. Según los anchos, la toman la cara o las paredes laterales.
- 1. Tubo que llega: Fluencia (D2-1; φ 0,90)
- 2. Filete perimetral: Largo efectivo: no trabaja todo el perímetro (K5; φ 0,75)
- 3. Cara del tubo que sigue: Flexión de la cara, líneas de fluencia (K4.2; DG 24, tablas 8-2 y 9-2; φ según modo)
- 4. Paredes laterales: Fluencia y abolladura local (J10.2 y J10.3; φ 1,00 y 0,75)
- Fatiga: Garganta del filete: 8.2, F. El borde de la pared del tubo está sin cubrir.
- Cuidado: El aumento por ángulo del filete vale 1,0 en puntas de tubo rectangular a tracción (J2.4).

## Caso: Empalme abulonado (unión, ok)
- Reconocer: La barra se corta y sigue. Hay chapas sobre el alma, sobre las alas o las dos.
- Reparto: Corte por el alma, momento como par en las alas y normal repartida. Si solo hay chapa en el alma, cada grupo toma el corte y la mitad del momento de excentricidad. La compresión a tope pasa por contacto.
- 1. Bulones: Corte (J3-1; φ 0,75)
- 1. Bulones: Deslizamiento, si la junta es de fricción (J3-4; φ 1,00 con agujero común)
- 2. Agujeros: Aplastamiento y desgarro, bulón por bulón (J3-6; φ 0,75)
- 3. Chapas: Sección bruta y sección neta (J4-1 y J4-2; φ 0,90 y 0,75)
- 3. Chapas: Bloque de corte (J4-5; φ 0,75)
- 4. Barra: Rotura en la sección con agujeros (D2-2; φ 0,75)
- 5. Contacto a tope: Mínimo: tracción del 50 % o carga transversal del 2 % de la compresión, la menor (J1.4(b); φ —)
- 5. Contacto a tope: Aplastamiento de las puntas (J7; φ 0,75)
- Fatiga: Junta de fricción: 2.1, B, sección bruta. Junta pretensada común: 1.5, C, sección neta.
- Cuidado: Bulones y cordones no se reparten la misma fuerza, salvo J1.8.

## Caso: Brida con bulones a tracción (unión, parcial)
- Reconocer: La fuerza separa la placa de su apoyo. El bulón trabaja a tracción y la placa se dobla.
- Reparto: Tracción por bulón, más el efecto palanca de la placa. El momento da un par entre bulones y contacto.
- 1. Bulones: Tracción más palanca (J3-1 y J3.7; φ 0,75)
- 1. Bulones: Tracción y corte juntos (J3-3; φ 0,75)
- 2. Placa: Flexión en la línea del cordón o del nervio (F11; Manual 9-10; φ 0,90)
- 3. Nervios: Corte, flexión y sus filetes (J4 y J2.4; φ según modo)
- 4. Filetes barra–placa: Metal de aporte y metal base (J2.4 y J4.2; φ 0,75 y 1,00)
- 5. Apoyo: Rosca o flexión de la pieza que recibe (Caso «Unión roscada»; φ 0,75)
- Fatiga: Bulón a tracción: 8.5, G. Con el pretensado de la tabla J3.1M se toma el 20 % de la carga cíclica.
- Cuidado: Las páginas 9-10 a 9-19 del Manual AISC (palanca) figuran como pendientes de lectura.

## Caso: Unión roscada en chapa (unión, ok)
- Reconocer: El bulón entra en una rosca hecha en la chapa, sin tuerca.
- Reparto: Todo el tiro pasa por los filetes de la chapa. Corta el largo de engrane, menos dos pasos.
- 1. Bulón: Tracción, corte y los dos juntos (J3-1 y J3-3; φ 0,75)
- 2. Rosca de la chapa: Barrido: el bulón debe romper antes (J4-4 sobre el área nominal de corte; φ 0,75)
- 3. Chapa pasante: Aplastamiento y desgarro (J3-6; φ 0,75)
- 4. Largo: La punta entra sin que la caña haga tope (CAD y norma del bulón; φ —)
- Fatiga: La chapa roscada: 2.1, B, si la junta no desliza (D-133).
- Cuidado: La pieza roscada es siempre F-36. El barrido no se acepta nunca.

## Caso: Pasador y oreja (unión, parcial)
- Reconocer: Una pieza gira alrededor de un perno. La fuerza pasa por el borde de un agujero.
- Reparto: Corte en el pasador, simple o doble. El brazo entre orejas lo dobla. Un empuje a lo largo del eje dobla también la oreja.
- 1. Oreja: Rotura a tracción junto al agujero (D5-1; φ 0,75)
- 1. Oreja: Rotura a corte hacia el borde (D5-2; φ 0,75)
- 1. Oreja: Aplastamiento (J7-1; φ 0,75)
- 1. Oreja: Flexión fuera del plano (F11; φ 0,90)
- 2. Pasador: Corte (J3-1; φ 0,75)
- 2. Pasador: Flexión (F11; φ 0,90)
- 3. Geometría: Agujero centrado, juego y borde mínimos (D5.2; φ —)
- Fatiga: Cada oreja y su cordón, con su propio detalle.
- Cuidado: El corte del pasador se toma con la tabla de bulones. Es una interpretación: AISC no trae un caso propio.

## Caso: Unión sin fuerza en el modelo (unión, falta)
- Reconocer: La pieza existe, pero en RISA ninguna barra le pasa fuerza: llaves, topes, piezas de montaje.
- Reparto: Carga mínima de diseño. El valor todavía no está fijado.
- 1. Unión: Los modos del caso que corresponda, con la carga mínima (Comentario J1.1; φ según modo)
- 2. Detalle: Separaciones y bordes (J3.4 a J3.6; φ —)
- Fatiga: No aplica: sin fuerza no hay rango.
- Cuidado: No se le asigna la fuerza de la pieza vecina.

## Caso: Barra completa (pieza, ok)
- Reconocer: Tubo o perfil entre dos nudos del modelo.
- Reparto: Todos los esfuerzos de RISA en cada sección y en cada combinación, sin mezclar máximos.
- 1. Sección: Paredes esbeltas (B4.1 y B4.2; φ —)
- 2. Barra: Tracción o compresión con pandeo (D2 y E3; φ 0,90)
- 2. Barra: Flexión (F2, F6 o F7; φ 0,90)
- 2. Barra: Corte (G2 o G4; φ 0,90)
- 2. Barra: Normal y flexión juntas (H1-1; φ —)
- 2. Barra: Con torsión en tubos (H3-6; φ —)
- 3. Punta: Zona de nudo (Caso de la unión; φ —)
- Fatiga: Metal base sin soldar: 1.1, A. Las puntas y los accesorios soldados van con la unión.
- Cuidado: RISA usa el espesor nominal del tubo. La norma pide 0,93 del nominal en tubos soldados por resistencia eléctrica (B4.2).

## Caso: Chapa, nervio o asiento (pieza, parcial)
- Reconocer: Pieza plana que lleva la fuerza de un lugar a otro.
- Reparto: En su plano es rígida. Fuera de su plano se dobla y casi siempre gobierna.
- 1. En su plano: Fluencia y rotura a tracción (J4-1 y J4-2; φ 0,90 y 0,75)
- 1. En su plano: Fluencia y rotura a corte (J4-3 y J4-4; φ 1,00 y 0,75)
- 1. En su plano: Compresión y pandeo (J4.4; φ 0,90)
- 1. En su plano: Normal, corte y momento juntos (Manual 9-1; φ —)
- 2. Fuera del plano: Flexión (F11; φ 0,90)
- 3. Bordes soldados: Aporte y metal base (J2.4 y J4.2; φ 0,75 y 1,00)
- Fatiga: Según lo que tenga soldado: 5.7 en filetes transversales, 7.1 en accesorios largos.
- Cuidado: A resistencia no se suman tensiones elásticas en las esquinas. Esa suma es solo para fatiga.

## Caso: Carga puntual sobre una barra (pieza, ok)
- Reconocer: Una rueda, un asiento o una chapa empuja el ala, el alma o la pared de un tubo.
- Reparto: La carga se abre desde la superficie de apoyo hacia el alma.
- 1. Ala: Flexión local, si la carga tira (J10-1; φ 0,90)
- 2. Alma: Fluencia local (J10-2 y J10-3; φ 1,00)
- 2. Alma: Abolladura local (J10-4 y J10-5; φ 0,75)
- 2. Alma: Pandeo lateral (J10-6 y J10-7; φ 0,85)
- 3. Cara de tubo: Líneas de fluencia (J10.10; DG 24, tabla 7-2; φ según modo)
- Fatiga: El efecto local de la rueda no se inventa: se declara y queda para FEA.
- Cuidado: Cerca de la punta de la barra la norma da menos capacidad.

## Caso: Eje, chaveta, rodamiento y rueda (pieza, falta)
- Reconocer: Pieza que gira o transmite par.
- Reparto: Diagrama de momentos y par del eje. El par pasa por la chaveta; la carga radial, por los rodamientos.
- 1. Eje: Resistencia en cada escalón y en el chavetero (Por definir; φ —)
- 1. Eje: Fatiga con flexión giratoria (Por definir; φ —)
- 2. Chaveta: Corte y aplastamiento en eje y cubo (Por definir; φ —)
- 3. Rodamiento: Vida y carga estática (Catálogo del fabricante; φ —)
- 4. Rueda: Presión sobre el riel (Norma del equipo; φ —)
- Fatiga: Con otra lógica: cada vuelta del eje es un ciclo.
- Cuidado: Todavía no hay procedimiento escrito.

## Caso: Placa base y anclajes (pieza, falta)
- Reconocer: Una columna apoya en hormigón.
- Reparto: Compresión al hormigón y tracción a los anclajes.
- 1. Hormigón: Aplastamiento (J8; φ 0,65)
- 2. Placa: Flexión (Design Guide 1, sin leer; φ —)
- 3. Anclajes: Tracción, corte y arrancamiento (J9 y norma de hormigón; φ —)
- Fatiga: Por definir.
- Cuidado: Se desarrolla con la primera placa base real.

## Fuerzas
- **FUE-1** Los esfuerzos salen de RISA, tal cual. No se arman modelos propios para completarlos. Motivo: Si falta una posición o una sección, se pide la corrida. Fuente: Normas §6.8, D-46.
- **FUE-2** Cada chequeo usa una sola combinación. No se mezclan máximos de combinaciones distintas. Motivo: Un máximo mezclado no ocurre nunca en la máquina. Fuente: Normas del Scrapper, 10 dic.
- **FUE-3** Las diagonales trabajan como bielas, sin momento en las puntas. Motivo: Todo converge al nudo. Los momentos de RISA quedan como control. Fuente: D-107, D-149.
- **FUE-4** Cada factor se muestra: esfuerzo con y sin el factor de la ISO, resistencia con y sin φ, y factor global limpio. Motivo: Así se ve cuánto margen hay de verdad. Fuente: D-65, D-66.

## Reparto
- **REP-1** Cada fuerza va por un camino o se reparte. Nunca entera por dos caminos a la vez. Motivo: Dar el total a dos piezas calcula otra unión. Fuente: Skill de uniones, paso 4.
- **REP-2** El camino elegido vale para todas las piezas, hasta la barra que sigue de largo. Motivo: No se elige un camino cómodo para el cordón y otro para el tubo. Fuente: Skill de uniones; Tamboli, §2.1 y §2.2.
- **REP-3** Cada barra y cada chapa cierra su propio equilibrio. Motivo: Si una pieza no cierra, no se calcula. Fuente: Normas §6.6, D-120.
- **REP-4** Un reparto sin caso conocido es una interpretación y se aprueba antes de calcular. Motivo: Es donde más errores hubo. Fuente: Normas §4.1.

## Resistencia
- **RES-1** AISC 360-22 decide en el Scrapper. ISO 5049-1 da las cargas y va de control. Motivo: Una sola norma decide en cada chequeo. Fuente: D-97, D-122.
- **RES-2** Se verifican todos los modos de cada eslabón. El que no aplica se escribe con su motivo. Motivo: Un modo omitido no se nota en el resultado. Fuente: Normas §6.6, L-03.
- **RES-3** El espesor de cálculo de los tubos soldados por resistencia eléctrica es 0,93 del nominal. Motivo: RISA usa el nominal y da un uso más bajo. Fuente: AISC 360-22, B4.2.
- **RES-4** Las chapas se verifican con interacción plástica, no por el pico elástico de una esquina. Motivo: El pico elástico subestima la resistencia. Fuente: Manual AISC 15.ª, 9-3 y 9-4.

## Cordones
- **SOL-1** Todo cordón son tres chequeos: el aporte y el metal base de cada pieza. Motivo: En la cartela del ejemplo, el borde pasó de 0,19 a 0,37 al contar el metal base. Fuente: AISC 360-22, J4.2; Manual, parte 9.
- **SOL-2** Los dos cordones de una chapa se verifican juntos. Por separado, solo como dato. Motivo: «Lo que diga la norma o la estática». Fuente: D-147.
- **SOL-3** El filete se mide por el cateto. La resistencia se calcula con la garganta. Motivo: Con catetos iguales, la garganta es 0,707 del cateto. Fuente: AISC 360-22, J2.2 y tabla J2.4.
- **SOL-4** Todos los largos se miden en el STEP, con despuntes, chaflanes y ranuras. Motivo: Un largo tomado entero dio de más. Fuente: L-04.

## Bulones
- **BUL-1** La resistencia de cada bulón es la menor entre su corte y la de su propio agujero. Después se suma el grupo. Motivo: Los bulones del borde suelen valer menos. Fuente: Manual AISC 15.ª, 7-6.
- **BUL-2** En toda unión roscada se verifica el barrido de la rosca. Motivo: El bulón tiene que romper antes que la chapa. Fuente: Normas §6.6.
- **BUL-3** Si la fuerza cambia de signo en el ciclo, la junta es de fricción. Motivo: Una junta que se mueve gasta el agujero y el bulón. Fuente: AISC 360-22, tabla A-3.1, nota.

## Fatiga
- **FAT-1** Primero se cierra la resistencia de todo. Motivo: El orden evita rehacer la fatiga. Fuente: D-118.
- **FAT-2** El ciclo es la secuencia real de operación. En el puente, ida y vuelta del carro. Motivo: Arranques y frenadas entran en el valor, no suman ciclos. Fuente: D-123.
- **FAT-3** Cada barra, chapa, filete y bulón lleva su categoría y su tensión. Motivo: No se aplica la peor categoría a toda la unión. Fuente: D-133.
- **FAT-4** Se usa la tensión nominal, sin factor de concentración. Motivo: La categoría ya incluye el efecto del detalle. Fuente: AISC 360-22, Apéndice 3, §3.2.
- **FAT-5** Los efectos locales que la norma no define se declaran y quedan para FEA. Motivo: No se inventan análisis. Fuente: D-113.

## Memoria
- **MEM-1** Una memoria por unión, nudo, sistema o pieza. Resistencia y fatiga van en la misma. Motivo: Se corrige una sin tocar las demás. Fuente: Scrapper, 9 y 22 dic.
- **MEM-2** Es el documento definitivo: sin historia, errores ni versiones anteriores. Motivo: La historia queda en el registro del repo. Fuente: D-95, normas §7.8.
- **MEM-3** La entiende alguien ajeno: poco texto, impersonal, y cada símbolo definido con su unidad y su origen. Motivo: Cada número es un dato o sale de un paso anterior. Fuente: D-96, normas §7.9 a §7.11.
- **MEM-4** Los cambios van en la última sección, «Propuestas», con alternativas calculadas y una recomendada. Motivo: El cuerpo verifica la pieza actual, aunque no dé. Fuente: D-141, normas §7.12.
- **MEM-5** Cada paso: título, una línea de qué se calcula, fórmula, valores, resultado y cita. Motivo: Se puede seguir y rehacer a mano. Fuente: Estándar de memoria, §2.
- **MEM-6** El PDF se guarda en la carpeta del proyecto en Drive, con el mismo nombre. La revisión cambia adentro. Motivo: Hay un solo archivo vigente. Fuente: D-TR66.

## Esquemas
- **ESQ-1** Dibujos 2D tipo plano, con la geometría real del CAD y cotas desde bordes de pieza. Motivo: No se usan coordenadas del modelo. Fuente: D-74, normas §8.
- **ESQ-2** Un esquema chico por paso, con solo la magnitud de ese paso en rojo. Motivo: El ojo va directo a lo que se calcula. Fuente: Estándar de memoria, §2.
- **ESQ-3** Nada superpuesto: ni flechas, ni cotas, ni textos. Motivo: Un esquema tapado no se puede revisar. Fuente: L-02, estándar §4.
- **ESQ-4** Todo cambio de geometría muestra HOY al lado de PROPUESTA. Motivo: Se ve qué cambia sin leer el texto. Fuente: Normas §8.3.

## Por definir
- **V01. Dónde viven estas reglas.** FEA e IDEA StatiCa tienen plugin propio porque traen programas y scripts. La verificación analítica ya está en el plugin ingenieria, que cargan todos los hilos. Propuesta: Ampliar verificacion-uniones con piezas y cambiarle el nombre a verificacion-analitica.
- **V02. Cateto de los filetes en las memorias.** Las memorias usan 6 mm en general (D-94). FEA e IDEA StatiCa usan el espesor de la pieza más delgada (D-146). En un borde de 4,75 mm, pasar de 6 a 4,75 sube 26 % el uso del cordón. Propuesta: Vale el cateto del plano. Si el plano no lo dice, el espesor de la pieza más delgada, igual que en FEA e IDEA StatiCa.
- **V03. Hasta qué uso se acepta.** Hoy verifica todo uso hasta 1,00. En el pivote del redler, el cálculo dio 0,96 y la revisión independiente 0,99. Propuesta: Verifica hasta 1,00. Entre 0,90 y 1,00 la memoria lo marca como «justa» y pide un segundo cálculo independiente.
- **V04. Momentos de las diagonales, como control.** La memoria trata las diagonales como bielas, sin momento (D-107 y D-149). FEA e IDEA StatiCa calculan los dos juegos. A fatiga la diferencia es grande: la chapa G1 de NS-10 pasa de 0,97 a más de 5. Propuesta: Agregar en la fatiga de cada memoria una fila de control con los momentos de RISA. Se informa y no decide.
- **V05. Pretensado de los bulones M20 10.9.** El puente usa 155 kN en general y 179 kN donde hay fatiga (D-126). AISC 360-22, tabla J3.1M, da 179 kN para su grupo 150. Propuesta: En proyectos nuevos, 179 kN en toda unión pretensada. El puente no cambia.
- **V06. Carga mínima de una unión sin fuerza en el modelo.** Pasa en las llaves de la unión central. El comentario J1.1 de AISC 360-22 menciona 44 kN como valor razonable y admite menos en piezas chicas. Esa consulta sigue sin respuesta. Propuesta: 44 kN en uniones de barras principales. En piezas chicas, una carga acorde a la pieza, escrita como supuesto.
- **V07. Ejes, chavetas, rodamientos y ruedas.** No hay procedimiento escrito. En la testera del carro se eligió CMAA 70 para rueda, eje y rodamientos, con Shigley como guía de detalle (D-CR24 y D-CR25). Propuesta: Cada subproyecto fija la norma del equipo. Shigley queda como guía común de ejes, chavetas y ajustes. La testera del carro, cuando cierre su revisión, pasa a ser el ejemplo.
- **V08. Flecha y rigidez.** Hoy se verifica resistencia y fatiga. No hay regla de flecha para barras ni para conjuntos. Propuesta: Informar siempre la flecha en servicio. El límite lo fija cada subproyecto; sin límite, se informa sin veredicto.
- **V09. Cuando la ISO de control pasa de 1.** AISC decide e ISO 5049-1 va al lado. En la placa BLT-G, antes de los nervios, el control llegó a 1,57. Propuesta: Se informa con su causa y no cambia el veredicto.
- **V10. Pared del tubo junto a una chapa, a fatiga.** El FEA de NS-2 mostró que la pared se flexiona. La tabla de categorías aprobada no tiene un detalle para eso. El hilo de FEA dejó la misma duda abierta. Propuesta: Buscar el detalle en AISC 360-22, Apéndice 3. Mientras tanto, cada memoria lo declara como no cubierto.
- **V11. Cuándo pasar a IDEA StatiCa o a FEA.** Para IDEA StatiCa hay cuatro disparadores escritos. Para FEA la regla dice solo «si hace falta». Propuesta: FEA cuando la norma no cubre la pieza, o cuando la memoria e IDEA StatiCa difieren más de 10 % y no aparece la causa.
- **V12. Un solo programa de cálculo.** Las fórmulas de AISC están en tres lugares: el motor común, las memorias del puente y las del carro. Una corrección puede quedar en uno solo. Propuesta: Una biblioteca común en herramientas, con una prueba por fórmula contra un ejemplo publicado. Las memorias ya emitidas no se tocan.
- **V13. Placas base y anclajes.** Hay una ficha sacada de CalcBook. La AISC Design Guide 1 no se leyó y no hay norma de hormigón fijada. Propuesta: Dejarlo fuera de la skill hasta la primera placa base real. Ahí se lee la guía y el subproyecto fija la norma de hormigón.
- **S01. Lo que les falta a las 41 memorias emitidas.** No siguen todo el estándar: falta la tabla de identificación de la unión, la unión desarmada, las vistas con cada filete y la figura de la fisura. Propuesta: Agregarlo a la plantilla automática y reemitirlas una sola vez, junto con RISA V24 y el cateto que definas en el punto 2.
- **S02. Dibujo de la unión desarmada.** La regla la pide (D-120), pero no dice cómo se dibuja. Propuesta: Una vista 3D separada, sacada del STEP, para reconocer las piezas. Al lado, un cuerpo libre en 2D por pieza con sus fuerzas.
- **S03. Verificaciones repetidas.** Un nudo con varias cartelas repite las mismas cuentas y la memoria crece. NS-10 tiene 43 páginas. Propuesta: Desarrollo completo del caso que gobierna cada modo de falla. Los demás, en una tabla con demanda, capacidad y uso.
- **S04. FEA e IDEA StatiCa dentro de la memoria.** El FEA ya va como anexo de la memoria del nudo (INF-5). Para IDEA StatiCa no está escrito. Propuesta: Los dos como anexos, y una sola tabla que compare memoria, IDEA StatiCa y FEA pieza por pieza.
- **S05. Resumen del equipo.** Cada unión y cada grupo de piezas tiene su memoria. No hay una hoja que muestre todo junto. Propuesta: Una hoja por equipo con todas las memorias, su revisión, su uso máximo y qué lo gobierna. La arma el programa.
- **S06. Elaboró, revisó y aprobó.** La redacción es impersonal y no nombra personas. Tampoco queda escrito quién aprobó. Propuesta: Tres casillas en la portada, con nombre y fecha. Es el único lugar con nombres.
