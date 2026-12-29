# Piezas: forma de trabajo

Generado por `construir.py` desde `reglas.json` (29 dic 2026). No editar a mano.

El cálculo dimensiona y el CAD dibuja lo calculado. Ninguna chapa, bulón ni cordón llega a SolidWorks sin su cuenta.

## Flujo
1. **RISA-3D: modelo estructural.** Ejes, cargas, combinaciones y perfiles. Verifica la resistencia y la flecha de cada barra y entrega sus esfuerzos. Para pasar: Perfiles hasta 0.80, largos de pandeo y equilibrio revisados. Vuelve atrás si: Cambia un perfil, un eje, un apoyo o una carga.
2. **Cálculo: dimensionado por norma.** Puntas de barra, chapas, bulones y cordones, a resistencia. Después, la fatiga de todo, también de los perfiles. Para pasar: Todo hasta 0.80. Lista de medidas emitida. Vuelve atrás si: Una medida no entra en el CAD, o IDEA StatiCa o FEA muestran una fuerza no contada.
3. **SolidWorks: modelo y planos.** Se dibuja con la lista de medidas. Se controla que las piezas entren, se suelden y se ajusten. Para pasar: STEP medido contra la lista: sin diferencias. Vuelve atrás si: El CAD no respeta la lista.
4. **IDEA StatiCa y FEA: control.** IDEA StatiCa en todas las uniones. FEA solo donde haga falta. Con la geometría del STEP y las mismas cargas. Para pasar: Controles de cada método cumplidos. Vuelve atrás si: El modelo no representa la unión.
5. **Conclusiones: comparación.** Una tabla por unión: cálculo, IDEA StatiCa y FEA. Memoria, propuestas y hoja resumen. Para pasar: Diferencias mayores de 10 %, con causa. Revisión independiente. Vuelve atrás si: —.

## Quién verifica
- **Perfil: tracción, pandeo, flexión, corte y torsión**: RISA. Da el uso por combinación, con φ incluido. La memoria copia el resultado y no rehace la cuenta.
- **Flecha**: RISA. Se informa siempre.
- **Punta de la barra: ranura, agujeros y pared bajo la chapa**: Cálculo. RISA ve la barra como una línea: no sabe que tiene una ranura.
- **Ala y alma bajo una rueda o un apoyo**: Cálculo. RISA no calcula el aplastamiento ni la flexión local del ala.
- **Chapas, cordones, bulones, roscas y pasadores**: Cálculo. No están en el modelo.
- **Fatiga de perfiles, chapas, cordones y bulones**: Cálculo. Con los esfuerzos de RISA de cada posición, sin ν.
- **Ejes, chavetas, rodamientos y ruedas**: Cálculo. Con las reacciones de RISA.

## Factores
- **Carga: ν de ISO 5049-1**: 1.50, 1.33 o 1.20 según el caso. Lo pone: RISA, en las combinaciones. Se aplica: Resistencia de perfiles y uniones. No se aplica: Fatiga y flecha.
- **Rigidez: 0.8**: 0.8 en la rigidez. Lo pone: RISA, en el análisis. Se aplica: Esfuerzos de segundo orden. No se aplica: No es un margen de seguridad.
- **Espesor: 0.93**: 0.93 del nominal. Lo pone: RISA, en la biblioteca de perfiles. El cálculo, en la pared. Se aplica: Todo cálculo con la pared de un tubo: resistencia, uniones y fatiga. No se aplica: HEB, UPN, chapas y bulones. Tampoco el peso ni los planos.
- **Resistencia: φ de AISC 360-22**: 0.90 a fluencia y 0.75 a rotura. Lo pone: RISA en perfiles. El cálculo en uniones. IDEA StatiCa ya lo trae. Se aplica: Resistencia. No se aplica: Fatiga.
- **Margen propio**: Uso hasta 0.80. Lo pone: Quien elige la medida. Se aplica: Todo diseño nuevo, a resistencia y a fatiga. No se aplica: No multiplica nada: es el tope del uso.

## Factores en una barra (M272 del puente)
- Fuerza de servicio: 65.6 kN. Lo que lleva la barra en operación normal, sin factores.
- Carga: × ν = 1.50: 98.4 kN. ISO 5049-1, §5.3, caso I. Cubre lo que la carga puede pasarse. La norma divide la fluencia por ν; en RISA se multiplica la carga, que es equivalente.
- Rigidez: 0.8: Ya está en los 98.4 kN. AISC 360-22, C2.3. RISA ablanda la estructura para sacar los esfuerzos de segundo orden. No agrega margen.
- Espesor: 6.35 × 0.93: 5.91 mm. AISC 360-22, B4.2. Cubre que la pared venga más fina.
- Resistencia a pandeo con 5.91 mm: 294.8 kN. AISC 360-22, capítulo E, con fluencia de 220 MPa.
- Resistencia: × φ = 0.90: 265.3 kN. AISC 360-22, capítulo E. Cubre el acero y la fórmula.
- Uso: 0.37 por la fuerza + 0.10 por los momentos = 0.47. Límite: 0.80 en diseño nuevo, 1.00 en lo que ya existe.
- Seguridad global: 1.50 / 0.90 / 0.47 = 3.6. Contra la carga de servicio, con el espesor ya reducido.

## Lectura de tensiones (Shigley, 11.ª edición SI)
- Primero se corta la pieza. En la cara cortada están N, V, M y T; de ahí sale la tensión de cada punto.
- Por N: σ = N/A, igual en toda la sección.
- Por M: σ = M·y/I (3-24), cero en el medio y máxima en los bordes, tracción de un lado y compresión del otro.
- Por V: τ = V·Q/(I·b) (3-31), máxima a media altura y cero arriba y abajo. En un redondo macizo, 4V/3A (tabla 3-2).
- Por T: τ = 16T/πd³ en un redondo macizo (3-37); τ = T/(2·Am·t) en un tubo cerrado de pared fina (3-45).
- En cada punto se suman las σ entre sí y las τ entre sí, con su signo. Nunca σ con τ.
- Círculo de Mohr: centro σ/2 y radio √((σ/2)² + τ²). Tensiones principales, centro más y menos radio (3-13); corte máximo, el radio (3-14).
- Von Mises: √(σ² + 3τ²) (5-15). Es la que se compara con la fluencia en un material dúctil.

## Caso: Barra completa (pieza, ok)
- Reconocer: Tubo o perfil entre dos nudos del modelo.
- Reparto: Todos los esfuerzos de RISA en cada sección y en cada combinación, sin mezclar máximos. RISA verifica estas filas; el cálculo toma la punta y la fatiga.
- Dimensionar: El perfil se elige en RISA, hasta 0.80. Antes de cerrarlo se mira la punta: el ancho tiene que dejar lugar a la chapa y a sus cordones.
- 1. Sección: Paredes esbeltas (B4.1 y B4.2; φ —)
- 2. Barra: Tracción o compresión con pandeo (D2 y E3; φ 0.90)
- 2. Barra: Flexión (F2, F6 o F7; φ 0.90)
- 2. Barra: Corte (G2 o G4; φ 0.90)
- 2. Barra: Normal y flexión juntas (H1-1; φ —)
- 2. Barra: Con torsión en tubos (H3-6; φ —)
- 3. Punta: Zona de nudo (Caso de la unión; φ —)
- Fatiga: Metal base sin soldar: 1.1, A. Las puntas y los accesorios soldados van con la unión.
- Cuidado: El uso de RISA vale si los largos de pandeo están bien cargados y el tubo entró con 0.93 del espesor. Queda una diferencia chica, porque RISA toma las esquinas vivas.

## Caso: Chapa, nervio o asiento (pieza, parcial)
- Reconocer: Pieza plana que lleva la fuerza de un lugar a otro.
- Reparto: En su plano es rígida. Fuera de su plano se dobla y casi siempre gobierna.
- Dimensionar: El espesor sale de la flexión fuera del plano. Si se va de medida, conviene un nervio que lleve la fuerza en su plano.
- 1. En su plano: Fluencia y rotura a tracción (J4-1 y J4-2; φ 0.90 y 0.75)
- 1. En su plano: Fluencia y rotura a corte (J4-3 y J4-4; φ 1.00 y 0.75)
- 1. En su plano: Compresión y pandeo (J4.4; φ 0.90)
- 1. En su plano: Normal, corte y momento juntos (Manual 9-1; φ —)
- 2. Fuera del plano: Flexión (F11; φ 0.90)
- 3. Bordes soldados: Aporte y metal base (J2.4 y J4.2; φ 0.75 y 1.00)
- Fatiga: Según lo que tenga soldado: 5.7 en filetes transversales, 7.1 en accesorios largos.
- Cuidado: A resistencia no se suman tensiones elásticas en las esquinas. Esa suma es solo para fatiga.

## Caso: Carga puntual sobre una barra (pieza, ok)
- Reconocer: Una rueda, un asiento o una chapa empuja el ala, el alma o la pared de un tubo.
- Reparto: La carga se abre desde la superficie de apoyo hacia el alma.
- Dimensionar: Primero se alarga el apoyo. Si no alcanza, nervio en el alma. Lo último es cambiar el perfil.
- 1. Ala: Flexión local, si la carga tira (J10-1; φ 0.90)
- 2. Alma: Fluencia local (J10-2 y J10-3; φ 1.00)
- 2. Alma: Abolladura local (J10-4 y J10-5; φ 0.75)
- 2. Alma: Pandeo lateral (J10-6 y J10-7; φ 0.85)
- 3. Cara de tubo: Líneas de fluencia (J10.10; DG 24, tabla 7-2; φ según modo)
- Fatiga: El efecto local de la rueda no se inventa: se declara y queda para FEA.
- Cuidado: Cerca de la punta de la barra la norma da menos capacidad.

## El flujo
- **FLU-1** El orden es RISA, cálculo, SolidWorks, IDEA StatiCa y FEA, y al final la comparación. Motivo: En el puente se dibujó antes de calcular y hubo que corregir piezas ya dibujadas. Fuente: 28 dic.
- **FLU-2** El cálculo define espesores, medidas, bulones y cordones. SolidWorks los recibe. Motivo: El CAD no es la fuente de una medida que nadie calculó. Fuente: 28 dic.
- **FLU-3** Los factores de RISA se declaran antes de empezar el cálculo analítico. Motivo: Así no se cuentan dos veces ni se olvidan. Fuente: 28 dic, D-65.
- **FLU-4** IDEA StatiCa se corre en todas las uniones. Motivo: Es un control independiente del cálculo. Fuente: 28 dic, tus respuestas.
- **FLU-5** Después del CAD se mide el STEP y se compara con la lista de medidas. Motivo: La memoria se emite con la geometría real. Fuente: Normas §4.5.
- **FLU-6** Hay una sola biblioteca de fórmulas, con una prueba por fórmula contra un ejemplo publicado. Motivo: Hoy están en tres lugares y una corrección puede quedar en uno solo. Fuente: 28 dic, tus respuestas.
- **FLU-7** Si el equipo ya está construido, se entra por el STEP: se verifica lo que hay y los cambios se proponen. Motivo: Es el caso del puente. Fuente: D-140, D-141.
- **FLU-8** FEA va solo en la unión más exigida de cada tipo, en lo que la norma no cubre y donde la memoria e IDEA StatiCa difieren más de 10 % sin causa. Motivo: Un FEA de todas las uniones lleva demasiado tiempo. Con IDEA StatiCa alcanza en las demás. Fuente: 28 dic, tus respuestas.
- **FLU-9** Se vuelve a RISA si cambia un perfil, un eje, un apoyo, una carga o la forma de unir. Si solo cambia una chapa, un bulón o un cordón, se rehace esa unión. Motivo: Los esfuerzos dependen de la rigidez y de los ejes, no de una chapa. Fuente: 28 dic, tus respuestas.
- **FLU-10** RISA cierra los perfiles hasta uso 0.80 y el cálculo cierra uniones, puntas de barra y fatiga. Los tubos con costura se cargan en la biblioteca de RISA con 0.93 del espesor, una sola vez, y con la densidad corregida para que el peso no cambie. Motivo: Así la memoria copia el uso de RISA y no corrige nada. En el Scrapper ya quedó en las corridas V26 y V16. Fuente: Fede, 28 dic (D-154).

## Fuerzas
- **FUE-1** Los esfuerzos salen de RISA, tal cual. No se arman modelos propios para completarlos. Motivo: Si falta una posición o una sección, se pide la corrida. Fuente: Normas §6.8, D-46.
- **FUE-2** Cada chequeo usa una sola combinación. No se mezclan máximos de combinaciones distintas. Motivo: Un máximo mezclado no ocurre nunca en la máquina. Fuente: Normas del Scrapper, 10 dic.
- **FUE-3** Las diagonales trabajan como bielas, sin momento en las puntas. Motivo: Todo converge al nudo. Los momentos de RISA quedan como control. Fuente: D-107, D-149.
- **FUE-4** Cada factor se muestra: esfuerzo con y sin el factor de la ISO, resistencia con y sin φ, y factor global limpio. Motivo: Así se ve cuánto margen hay de verdad. Fuente: D-65, D-66.
- **FUE-5** Una unión principal sin fuerza en RISA se calcula con 44 kN. En piezas chicas, con una carga acorde y escrita como supuesto. Motivo: La norma lo sugiere como valor razonable. Fuente: 28 dic; AISC 360-22, comentario J1.1.
- **FUE-6** En un proyecto nuevo, la diagonal va articulada en RISA si su unión se calcula sin momento. Una segunda corrida, con nudos rígidos, controla la fatiga. Motivo: En el puente, RISA usó nudos rígidos y la memoria tomó la diagonal sin momento. Fuente: 28 dic, tus respuestas.

## Resistencia
- **RES-1** AISC 360-22 decide en el Scrapper. ISO 5049-1 da las cargas y va de control. Motivo: Una sola norma decide en cada chequeo. Fuente: D-97, D-122.
- **RES-2** Se verifican todos los modos de cada eslabón. El que no aplica se escribe con su motivo. Motivo: Un modo omitido no se nota en el resultado. Fuente: Normas §6.6, L-03.
- **RES-3** El espesor de cálculo de los tubos con costura es 0.93 del nominal: en su resistencia, en la pared de las uniones y en la fatiga. No va en perfiles laminados, chapas, peso ni planos. Motivo: Con el nominal, RISA da un uso entre 11 y 13 % más bajo. Fuente: AISC 360-22, B4.2.
- **RES-4** Las chapas se verifican con interacción plástica, no por el pico elástico de una esquina. Motivo: El pico elástico subestima la resistencia. Fuente: Manual AISC 15.ª, 9-3 y 9-4.
- **RES-5** Un diseño nuevo se dimensiona hasta uso 0.80. Una pieza que ya existe verifica hasta 1.00; entre 0.90 y 1.00 se marca como «justa» y lleva un segundo cálculo independiente. Motivo: Con 0.80, la seguridad en operación normal es 2.08 a fluencia y 2.50 a rotura. Fuente: 28 dic, tus respuestas.
- **RES-6** Si la ISO de control pasa de 1, la memoria lleva una propuesta de mejora. Motivo: AISC sigue decidiendo si verifica. Fuente: 28 dic, tus respuestas.
- **RES-7** La flecha en servicio se informa siempre. El límite lo fija cada subproyecto. Motivo: Sin límite fijado, se informa sin veredicto. Fuente: 28 dic, tus respuestas.
- **RES-8** Ejes y mecanismos van con su propia skill, calculo-mecanismos. Motivo: Usan otra norma y otra forma de calcular. Uniones, piezas y mecanismos se separaron en tres. Fuente: Fede, 29 dic.
- **RES-9** Las placas base quedan afuera hasta el primer caso real. Ahí se lee la guía AISC y se fija la norma de hormigón. Motivo: Hoy no hay ninguna para calcular. Fuente: 28 dic, tus respuestas.

## Fatiga
- **FAT-1** Primero se cierra la resistencia de todo. Motivo: El orden evita rehacer la fatiga. Fuente: D-118.
- **FAT-2** El ciclo es la secuencia real de operación. En el puente, ida y vuelta del carro. Motivo: Arranques y frenadas entran en el valor, no suman ciclos. Fuente: D-123.
- **FAT-3** Cada barra, chapa, filete y bulón lleva su categoría y su tensión. Motivo: No se aplica la peor categoría a toda la unión. Fuente: D-133.
- **FAT-4** Se usa la tensión nominal, sin factor de concentración. Motivo: La categoría ya incluye el efecto del detalle. Fuente: AISC 360-22, Apéndice 3, §3.2.
- **FAT-5** Los efectos locales que la norma no define se declaran. Van a FEA si deciden la unión. Motivo: No se inventan análisis. Fuente: D-113.
- **FAT-6** La memoria muestra una fila de control con los momentos de las diagonales. Informa, no decide. Motivo: En la chapa G1 de NS-10 el uso pasa de 0.97 a 5.28. Fuente: 28 dic; D-134.
- **FAT-7** La pared del tubo junto a una chapa se declara no cubierta hasta encontrar su detalle en el Apéndice 3. Motivo: El FEA de NS-2 mostró que esa pared se flexiona. Fuente: 28 dic, tus respuestas.
- **FAT-8** Un diseño nuevo se dimensiona hasta 0.80 del rango admisible de fatiga. Motivo: Donde la vida va con el cubo de la tensión, da cerca del doble de ciclos. Fuente: 28 dic, tus respuestas.

## Memoria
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
- **MEM-11** Las 41 memorias emitidas se corrigen y se reemiten una sola vez: partes que faltan, RISA V26 y V16, y cateto nuevo. Motivo: Reemitirlas por partes daría tres revisiones. Fuente: 28 dic, tus respuestas.

## Esquemas
- **ESQ-1** Dibujos 2D tipo plano, con la geometría real del CAD y cotas desde bordes de pieza. Motivo: No se usan coordenadas del modelo. Fuente: D-74, normas §8.
- **ESQ-2** Un esquema chico por paso, con solo la magnitud de ese paso en rojo. Motivo: El ojo va directo a lo que se calcula. Fuente: Estándar de memoria, §2.
- **ESQ-3** Nada superpuesto: ni flechas, ni cotas, ni textos. Motivo: Un esquema tapado no se puede revisar. Fuente: L-02, estándar §4.
- **ESQ-4** Todo cambio de geometría muestra HOY al lado de PROPUESTA. Motivo: Se ve qué cambia sin leer el texto. Fuente: Normas §8.3.
- **ESQ-5** La unión desarmada lleva una vista 3D separada, sacada del STEP, y al lado un cuerpo libre en 2D por pieza. Motivo: La 3D sirve para reconocer; la 2D, para controlar fuerzas. Fuente: 28 dic, tus respuestas.
- **ESQ-6** Los esfuerzos internos se dibujan solo en una cara cortada: se corta la pieza y se mira adentro. Rojo, fuerza de afuera; azul, esfuerzo interno. Motivo: Una flecha de N, V o M sobre la pieza entera se confunde con una carga. Fuente: Fede, 29 dic; Shigley 11 SI, 3-1 y 3-2.
- **ESQ-7** Todo filete se dibuja en todas las vistas donde existe. Lo cortado va rayado. Motivo: Un filete que no se ve en el esquema se olvida en la cuenta y en el plano. Fuente: Fede, 29 dic.

## El 0.93 del espesor
Sí aplica, y solo a los tubos. Rige porque la resistencia se verifica con AISC 360-22. No es una ley física: el reglamento argentino de tubos usa el espesor nominal.
- AISC 360-22, B4.2: 0.93 del nominal en todo tubo que no sea ASTM A1065 o A1085. Es la que rige nuestra resistencia.
- Comentario de AISC, B4.2: El tubo ASTM A500 admite ±10 % de pared y en Estados Unidos se fabrica cerca del mínimo. Explica el motivo. Nuestros tubos no son A500.
- IRAM-IAS U 500-2592, 4.10.3: La pared del tubo tiene la tolerancia de la chapa con que se hizo. Es la norma de nuestros tubos.
- IRAM-IAS U 500-42, tablas 6 y 7: La chapa de 3.2 mm admite 0.20 mm menos; la de 4.75, hasta 0.30; la de 6.35, hasta 0.38. La pared puede venir hasta 6 % más fina: casi lo que descuenta el 0.93.
- CIRSOC 302-2005, 1.4: Dimensiones nominales, si el tubo cumple las tolerancias IRAM. Usarlo sería mezclar dos normas en una misma cuenta.
- Resistencia del tubo: área, módulos, esbeltez y corte: Sí.
- Pared del tubo en una unión: bajo la chapa, en la ranura y junto al cordón: Sí.
- Fatiga del tubo: Sí.
- Perfiles HEB y UPN, chapas, cartelas, bulones y ejes: No.
- Peso propio, planos y compra: No: va el nominal.
