# Verificación analítica de uniones y piezas: forma de trabajo

Generado por `construir.py` desde `reglas.json` (28 dic 2026). No editar a mano.

El cálculo dimensiona y el CAD dibuja lo calculado. Ninguna chapa, bulón ni cordón llega a SolidWorks sin su cuenta.

## Flujo
1. **RISA-3D: modelo estructural.** Ejes, cargas, combinaciones y perfiles. Entrega los esfuerzos de cada barra. Para pasar: Perfiles dentro del uso fijado, equilibrio y cargas revisados. Vuelve atrás si: Cambia un perfil, un eje, un apoyo o una carga.
2. **Cálculo: dimensionado por norma.** Chapas, espesores, bulones y cordones, a resistencia y a fatiga. Para pasar: Todas las uniones verifican. Lista de medidas emitida. Vuelve atrás si: Una medida no entra en el CAD, o IDEA StatiCa o FEA muestran una fuerza no contada.
3. **SolidWorks: modelo y planos.** Se dibuja con la lista de medidas. Se controla que las piezas entren, se suelden y se ajusten. Para pasar: STEP medido contra la lista: sin diferencias. Vuelve atrás si: El CAD no respeta la lista.
4. **IDEA StatiCa y FEA: control.** IDEA StatiCa en todas las uniones. FEA donde corresponda. Con la geometría del STEP y las mismas cargas. Para pasar: Controles de cada método cumplidos. Vuelve atrás si: El modelo no representa la unión.
5. **Conclusiones: comparación.** Una tabla por unión: cálculo, IDEA StatiCa y FEA. Memoria, propuestas y hoja resumen. Para pasar: Diferencias mayores de 10 %, con causa. Revisión independiente. Vuelve atrás si: —.

## Factores
- **Carga** (RISA): ν de ISO 5049-1: 1,50 en operación normal, 1,33 con viento de servicio y 1,20 en casos excepcionales. Los esfuerzos ya salen multiplicados. No se vuelven a multiplicar.
- **Análisis** (RISA): Rigidez reducida: 0,8. No es un factor de seguridad. Se declara.
- **Espesor de tubos** (Memoria e IDEA StatiCa): 0,93 del nominal. RISA no lo descuenta. El FEA usa el del STEP y lo declara.
- **Resistencia** (Memoria e IDEA StatiCa): φ de AISC 360-22: 0,90 a fluencia y 0,75 a rotura, bulones y cordones. IDEA StatiCa ya lo aplica. No se vuelve a aplicar.
- **Fatiga** (Memoria): Sin ν y sin φ: esfuerzo de RISA dividido por ν. La categoría de la norma ya trae su margen.
- **Resultado** (Memoria): Uso y factor de seguridad global. Se informan los dos en cada verificación.

## Cálculo, paso a paso
1. **Datos de entrada.** Esfuerzos de RISA, perfiles y materiales. Norma que decide y norma de control, fijadas por el subproyecto. Puerta: Corrida vigente y tabla de normas leídas.
2. **Elegir la unión.** Se elige el caso conocido que mejor lleva la fuerza. Se dibuja el camino hasta la barra que sigue de largo. Puerta: Caso con su cita, o interpretación aprobada.
3. **Repartir la fuerza.** Una sola combinación por chequeo. La fuerza se reparte a cada superficie de paso. Puerta: Cada barra y cada chapa cierran su equilibrio.
4. **Primera medida.** Cordones y bulones primero: su largo o su cantidad fija el tamaño de la chapa. Después, el espesor. Puerta: Medidas comerciales y repetidas entre uniones.
5. **Resistencia.** Todos los modos de falla de cada eslabón, hasta la pieza que recibe la fuerza. Se ajusta la medida hasta entrar en el margen. Puerta: Un modo que no aplica lleva su motivo.
6. **Detalle constructivo.** Separaciones, bordes, cateto, largo de bulón, lugar para la llave y la torcha. Puerta: Tabla de detalle cumplida.
7. **Fatiga.** Con la resistencia cerrada. Cada punto con su tensión, su categoría y sus ciclos. Puerta: Ciclos y rango con su fuente.
8. **Lista de medidas.** Cada pieza con material, espesor, medidas, bulones y cordones. Es lo que recibe SolidWorks. Puerta: Cada medida apunta a su cuenta.

## Caso: Cartela entre barras (unión, ok)
- Reconocer: La diagonal termina ranurada en una chapa. La chapa va soldada de canto a una o dos barras.
- Reparto: Dos bordes soldados: método de la fuerza uniforme (Manual AISC, parte 13). Si la geometría no lo cumple, el momento va al borde más rígido. Un solo borde: toda la fuerza por ese borde.
- Dimensionar: El filete toma el espesor más chico y su largo sale de la fuerza. Ese largo fija el ancho de Whitmore y el tamaño de la chapa. El espesor sale de fluencia, bloque de corte y pandeo. Si falla la pared del tubo, conviene una chapa más larga antes que más gruesa.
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
- Dimensionar: No hay chapa para agrandar. Se eligen anchos parecidos y más espesor en el tubo que sigue de largo. Si no alcanza, se pasa a cartela.
- 1. Tubo que llega: Fluencia (D2-1; φ 0,90)
- 2. Filete perimetral: Largo efectivo: no trabaja todo el perímetro (K5; φ 0,75)
- 3. Cara del tubo que sigue: Flexión de la cara, líneas de fluencia (K4.2; DG 24, tablas 8-2 y 9-2; φ según modo)
- 4. Paredes laterales: Fluencia y abolladura local (J10.2 y J10.3; φ 1,00 y 0,75)
- Fatiga: Garganta del filete: 8.2, F. El borde de la pared del tubo está sin cubrir.
- Cuidado: El aumento por ángulo del filete vale 1,0 en puntas de tubo rectangular a tracción (J2.4).

## Caso: Empalme abulonado (unión, ok)
- Reconocer: La barra se corta y sigue. Hay chapas sobre el alma, sobre las alas o las dos.
- Reparto: Corte por el alma, momento como par en las alas y normal repartida. Si solo hay chapa en el alma, cada grupo toma el corte y la mitad del momento de excentricidad. La compresión a tope pasa por contacto.
- Dimensionar: La cantidad de bulones sale del corte o del deslizamiento. Con las separaciones mínimas queda el largo de la chapa. El espesor sale de la sección neta y del bloque de corte.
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
- Dimensionar: Bulones tan cerca de la barra como deje la llave. Su cantidad sale de la tracción. El espesor de la placa sale de la flexión; si queda muy gruesa, se agregan nervios.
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
- Dimensionar: El espesor de la chapa roscada es el engrane que hace romper antes al bulón, más dos pasos.
- 1. Bulón: Tracción, corte y los dos juntos (J3-1 y J3-3; φ 0,75)
- 2. Rosca de la chapa: Barrido: el bulón debe romper antes (J4-4 sobre el área nominal de corte; φ 0,75)
- 3. Chapa pasante: Aplastamiento y desgarro (J3-6; φ 0,75)
- 4. Largo: La punta entra sin que la caña haga tope (CAD y norma del bulón; φ —)
- Fatiga: La chapa roscada: 2.1, B, si la junta no desliza (D-133).
- Cuidado: La pieza roscada es siempre F-36. El barrido no se acepta nunca.

## Caso: Pasador y oreja (unión, parcial)
- Reconocer: Una pieza gira alrededor de un perno. La fuerza pasa por el borde de un agujero.
- Reparto: Corte en el pasador, simple o doble. El brazo entre orejas lo dobla. Un empuje a lo largo del eje dobla también la oreja.
- Dimensionar: El diámetro sale de corte y flexión, con las orejas lo más juntas posible. El ancho y el borde de la oreja salen de D5. El espesor, del aplastamiento y del empuje lateral.
- 1. Oreja: Rotura a tracción junto al agujero (D5-1; φ 0,75)
- 1. Oreja: Rotura a corte hacia el borde (D5-2; φ 0,75)
- 1. Oreja: Aplastamiento (J7-1; φ 0,75)
- 1. Oreja: Flexión fuera del plano (F11; φ 0,90)
- 2. Pasador: Corte (J3-1; φ 0,75)
- 2. Pasador: Flexión (F11; φ 0,90)
- 3. Geometría: Agujero centrado, juego y borde mínimos (D5.2; φ —)
- Fatiga: Cada oreja y su cordón, con su propio detalle.
- Cuidado: El corte del pasador se toma con la tabla de bulones. Es una interpretación: AISC no trae un caso propio.

## Caso: Unión sin fuerza en el modelo (unión, ok)
- Reconocer: La pieza existe, pero en RISA ninguna barra le pasa fuerza: llaves, topes, piezas de montaje.
- Reparto: Carga mínima: 44 kN en barras principales. En piezas chicas, una carga acorde a la pieza, escrita como supuesto.
- Dimensionar: Con la carga mínima y los mínimos de detalle constructivo.
- 1. Unión: Los modos del caso que corresponda, con la carga mínima (Comentario J1.1; φ según modo)
- 2. Detalle: Separaciones y bordes (J3.4 a J3.6; φ —)
- Fatiga: No aplica: sin fuerza no hay rango.
- Cuidado: No se le asigna la fuerza de la pieza vecina.

## Caso: Barra completa (pieza, ok)
- Reconocer: Tubo o perfil entre dos nudos del modelo.
- Reparto: Todos los esfuerzos de RISA en cada sección y en cada combinación, sin mezclar máximos.
- Dimensionar: El perfil se elige en RISA. Antes de cerrarlo se mira la punta: el ancho tiene que dejar lugar a la chapa y a sus cordones.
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
- Dimensionar: El espesor sale de la flexión fuera del plano. Si se va de medida, conviene un nervio que lleve la fuerza en su plano.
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
- Dimensionar: Primero se alarga el apoyo. Si no alcanza, nervio en el alma. Lo último es cambiar el perfil.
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
- Dimensionar: Todavía sin procedimiento. Shigley queda como guía común.
- 1. Eje: Resistencia en cada escalón y en el chavetero (Norma del equipo; Shigley; φ —)
- 1. Eje: Fatiga con flexión giratoria (Norma del equipo; Shigley; φ —)
- 2. Chaveta: Corte y aplastamiento en eje y cubo (Norma del equipo; Shigley; φ —)
- 3. Rodamiento: Vida y carga estática (Catálogo del fabricante; φ —)
- 4. Rueda: Presión sobre el riel (Norma del equipo; φ —)
- Fatiga: Con otra lógica: cada vuelta del eje es un ciclo.
- Cuidado: La norma la fija cada equipo. En la testera del carro es CMAA 70.

## Caso: Placa base y anclajes (pieza, falta)
- Reconocer: Una columna apoya en hormigón.
- Reparto: Compresión al hormigón y tracción a los anclajes.
- Dimensionar: Todavía sin procedimiento.
- 1. Hormigón: Aplastamiento (J8; φ 0,65)
- 2. Placa: Flexión (Design Guide 1, sin leer; φ —)
- 3. Anclajes: Tracción, corte y arrancamiento (J9 y norma de hormigón; φ —)
- Fatiga: Por definir.
- Cuidado: Se desarrolla con la primera placa base real.

## El flujo
- **FLU-1** El orden es RISA, cálculo, SolidWorks, IDEA StatiCa y FEA, y al final la comparación. Motivo: En el puente se dibujó antes de calcular y hubo que corregir piezas ya dibujadas. Fuente: 28 dic.
- **FLU-2** El cálculo define espesores, medidas, bulones y cordones. SolidWorks los recibe. Motivo: El CAD no es la fuente de una medida que nadie calculó. Fuente: 28 dic.
- **FLU-3** Los factores de RISA se declaran antes de empezar el cálculo analítico. Motivo: Así no se cuentan dos veces ni se olvidan. Fuente: 28 dic, D-65.
- **FLU-4** IDEA StatiCa se corre en todas las uniones. Motivo: Es un control independiente del cálculo. Fuente: 28 dic, tus respuestas.
- **FLU-5** Después del CAD se mide el STEP y se compara con la lista de medidas. Motivo: La memoria se emite con la geometría real. Fuente: Normas §4.5.
- **FLU-6** Hay una sola biblioteca de fórmulas, con una prueba por fórmula contra un ejemplo publicado. Motivo: Hoy están en tres lugares y una corrección puede quedar en uno solo. Fuente: 28 dic, tus respuestas.
- **FLU-7** Si el equipo ya está construido, se entra por el STEP: se verifica lo que hay y los cambios se proponen. Motivo: Es el caso del puente. Fuente: D-140, D-141.

## Fuerzas
- **FUE-1** Los esfuerzos salen de RISA, tal cual. No se arman modelos propios para completarlos. Motivo: Si falta una posición o una sección, se pide la corrida. Fuente: Normas §6.8, D-46.
- **FUE-2** Cada chequeo usa una sola combinación. No se mezclan máximos de combinaciones distintas. Motivo: Un máximo mezclado no ocurre nunca en la máquina. Fuente: Normas del Scrapper, 10 dic.
- **FUE-3** Las diagonales trabajan como bielas, sin momento en las puntas. Motivo: Todo converge al nudo. Los momentos de RISA quedan como control. Fuente: D-107, D-149.
- **FUE-4** Cada factor se muestra: esfuerzo con y sin el factor de la ISO, resistencia con y sin φ, y factor global limpio. Motivo: Así se ve cuánto margen hay de verdad. Fuente: D-65, D-66.
- **FUE-5** Una unión principal sin fuerza en RISA se calcula con 44 kN. En piezas chicas, con una carga acorde y escrita como supuesto. Motivo: La norma lo sugiere como valor razonable. Fuente: 28 dic; AISC 360-22, comentario J1.1.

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
- **RES-5** Verifica hasta uso 1,00. Entre 0,90 y 1,00 la memoria lo marca como «justa» y lleva un segundo cálculo independiente. Motivo: En el pivote del redler, el cálculo dio 0,96 y la revisión 0,99. Fuente: 28 dic, tus respuestas.
- **RES-6** Si la ISO de control pasa de 1, la memoria lleva una propuesta de mejora. Motivo: AISC sigue decidiendo si verifica. Fuente: 28 dic, tus respuestas.
- **RES-7** La flecha en servicio se informa siempre. El límite lo fija cada subproyecto. Motivo: Sin límite fijado, se informa sin veredicto. Fuente: 28 dic, tus respuestas.
- **RES-8** Cada equipo fija la norma de sus ejes y mecanismos. Shigley es la guía común. Motivo: La testera del carro será el primer ejemplo. Fuente: 28 dic; D-CR24 y D-CR25.
- **RES-9** Las placas base quedan afuera hasta el primer caso real. Ahí se lee la guía AISC y se fija la norma de hormigón. Motivo: Hoy no hay ninguna para calcular. Fuente: 28 dic, tus respuestas.

## Cordones
- **SOL-1** Todo cordón son tres chequeos: el aporte y el metal base de cada pieza. Motivo: En la cartela del ejemplo, el borde pasó de 0,19 a 0,37 al contar el metal base. Fuente: AISC 360-22, J4.2; Manual, parte 9.
- **SOL-2** Los dos cordones de una chapa se verifican juntos. Por separado, solo como dato. Motivo: «Lo que diga la norma o la estática». Fuente: D-147.
- **SOL-3** El filete se mide por el cateto. La resistencia se calcula con la garganta. Motivo: Con catetos iguales, la garganta es 0,707 del cateto. Fuente: AISC 360-22, J2.2 y tabla J2.4.
- **SOL-4** Todos los largos se miden en el STEP, con despuntes, chaflanes y ranuras. Motivo: Un largo tomado entero dio de más. Fuente: L-04.
- **SOL-5** El cateto lo define ingeniería y el taller suelda lo que se le pide: el espesor de la pieza más delgada. En una chapa de plano soldada por su borde, de 6 mm o más, espesor menos 2 mm. Motivo: En un borde de 4,75 mm, pasar de 6 a 4,75 sube 26 % el uso del cordón. Las memorias emitidas todavía usan 6 mm. Fuente: 28 dic, D-146; AISC 360-22, J2.2b.

## Bulones
- **BUL-1** La resistencia de cada bulón es la menor entre su corte y la de su propio agujero. Después se suma el grupo. Motivo: Los bulones del borde suelen valer menos. Fuente: Manual AISC 15.ª, 7-6.
- **BUL-2** En toda unión roscada se verifica el barrido de la rosca. Motivo: El bulón tiene que romper antes que la chapa. Fuente: Normas §6.6.
- **BUL-3** Si la fuerza cambia de signo en el ciclo, la junta es de fricción. Motivo: Una junta que se mueve gasta el agujero y el bulón. Fuente: AISC 360-22, tabla A-3.1, nota.
- **BUL-4** En proyectos nuevos, todo M20 10.9 pretensado lleva 179 kN. El puente no cambia. Motivo: Es el mínimo de la norma para ese bulón. Fuente: 28 dic; AISC 360-22, tabla J3.1M.

## Fatiga
- **FAT-1** Primero se cierra la resistencia de todo. Motivo: El orden evita rehacer la fatiga. Fuente: D-118.
- **FAT-2** El ciclo es la secuencia real de operación. En el puente, ida y vuelta del carro. Motivo: Arranques y frenadas entran en el valor, no suman ciclos. Fuente: D-123.
- **FAT-3** Cada barra, chapa, filete y bulón lleva su categoría y su tensión. Motivo: No se aplica la peor categoría a toda la unión. Fuente: D-133.
- **FAT-4** Se usa la tensión nominal, sin factor de concentración. Motivo: La categoría ya incluye el efecto del detalle. Fuente: AISC 360-22, Apéndice 3, §3.2.
- **FAT-5** Los efectos locales que la norma no define se declaran y quedan para FEA. Motivo: No se inventan análisis. Fuente: D-113.
- **FAT-6** La memoria muestra una fila de control con los momentos de las diagonales. Informa, no decide. Motivo: En la chapa G1 de NS-10 el uso pasa de 0,97 a 5,28. Fuente: 28 dic; D-134.
- **FAT-7** La pared del tubo junto a una chapa se declara no cubierta hasta encontrar su detalle en el Apéndice 3. Motivo: El FEA de NS-2 mostró que esa pared se flexiona. Fuente: 28 dic, tus respuestas.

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
- **MEM-11** Las 41 memorias emitidas se corrigen y se reemiten una sola vez: partes que faltan, RISA V24 y cateto nuevo. Motivo: Reemitirlas por partes daría tres revisiones. Fuente: 28 dic, tus respuestas.

## Esquemas
- **ESQ-1** Dibujos 2D tipo plano, con la geometría real del CAD y cotas desde bordes de pieza. Motivo: No se usan coordenadas del modelo. Fuente: D-74, normas §8.
- **ESQ-2** Un esquema chico por paso, con solo la magnitud de ese paso en rojo. Motivo: El ojo va directo a lo que se calcula. Fuente: Estándar de memoria, §2.
- **ESQ-3** Nada superpuesto: ni flechas, ni cotas, ni textos. Motivo: Un esquema tapado no se puede revisar. Fuente: L-02, estándar §4.
- **ESQ-4** Todo cambio de geometría muestra HOY al lado de PROPUESTA. Motivo: Se ve qué cambia sin leer el texto. Fuente: Normas §8.3.
- **ESQ-5** La unión desarmada lleva una vista 3D separada, sacada del STEP, y al lado un cuerpo libre en 2D por pieza. Motivo: La 3D sirve para reconocer; la 2D, para controlar fuerzas. Fuente: 28 dic, tus respuestas.

## Por definir
- **F01. Factor de seguridad global propio.** RISA ya trae el factor de carga ν y la norma pone φ. Con uso 1,00 en operación normal quedan 1,67 a fluencia y 2,00 a rotura. Un factor más, puesto aparte, se puede contar dos veces. Propuesta: Fijar el margen propio con el uso: dimensionar hasta 0,90. En operación normal da 1,85 a fluencia y 2,22 a rotura.
- **F02. Margen a fatiga.** En fatiga no hay ν ni φ. La norma compara el rango de tensión en servicio con un rango admisible. Propuesta: Dimensionar también hasta 0,90 del rango admisible. En la mayoría de los detalles eso da un 37 % más de ciclos.
- **F03. Uso de los perfiles en RISA.** RISA calcula los tubos con el espesor nominal. La norma pide 0,93 del nominal. Por eso su uso sale entre 11 y 13 % más bajo que el real. Propuesta: En RISA, elegir perfiles hasta 0,80. La memoria recalcula cada tubo con 0,93.
- **F04. Puntas de las diagonales en RISA.** En el puente, RISA usó nudos rígidos y la memoria tomó las diagonales sin momento. Son dos supuestos distintos. Propuesta: Desde el inicio, la diagonal va articulada en RISA si su unión se calcula sin momento. Una segunda corrida, con nudos rígidos, queda de control a fatiga.
- **F05. Qué uniones van a FEA en un proyecto nuevo.** En el Scrapper ya lo definiste: primero NS-2, después los demás nudos del puente y del carro, soldados y abulonados. Falta el criterio general. FEA lleva mucho más trabajo por unión que IDEA StatiCa. Propuesta: FEA en la unión más exigida de cada tipo, en lo que la norma no cubre y donde memoria e IDEA StatiCa difieran más de 10 % sin causa.
- **F06. Qué cambio obliga a volver a RISA.** Al dimensionar, una unión puede pedir otro perfil o correr un eje. Propuesta: Se vuelve a RISA si cambia un perfil, un eje, un apoyo, una carga o la forma de unir. Si solo cambia una chapa, un bulón o un cordón, se rehace esa unión.
