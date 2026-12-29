# Estructura: forma de trabajo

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

## Cálculo, paso a paso
1. **Datos de entrada.** Esfuerzos de RISA, perfiles y materiales. Norma que decide y norma de control, fijadas por el subproyecto. Puerta: Corrida vigente y tabla de normas leídas.
2. **Elegir la unión.** Se elige el caso conocido que mejor lleva la fuerza. Se dibuja el camino hasta la barra que sigue de largo. Puerta: Caso con su cita, o interpretación aprobada.
3. **Repartir la fuerza.** Una sola combinación por chequeo. La fuerza se reparte a cada superficie de paso. Puerta: Cada barra y cada chapa cierran su equilibrio.
4. **Primera medida.** Cordones y bulones primero: su largo o su cantidad fija el tamaño de la chapa. Después, el espesor. Puerta: Medidas comerciales y repetidas entre uniones.
5. **Resistencia.** Todos los modos de falla de cada eslabón, hasta la pieza que recibe la fuerza. Se ajusta la medida hasta un uso de 0.80. Puerta: Un modo que no aplica lleva su motivo.
6. **Detalle constructivo.** Separaciones, bordes, cateto, largo de bulón, lugar para la llave y la torcha. Puerta: Tabla de detalle cumplida.
7. **Fatiga.** Con la resistencia cerrada. Cada punto con su tensión, su categoría y sus ciclos, hasta 0.80 del rango admisible. Puerta: Ciclos y rango con su fuente.
8. **Lista de medidas.** Cada pieza con material, espesor, medidas, bulones y cordones. Es lo que recibe SolidWorks. Puerta: Cada medida apunta a su cuenta.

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

## Caso: Cartela entre barras (unión, ok)
- Reconocer: La diagonal termina ranurada en una chapa. La chapa va soldada de canto a una o dos barras.
- Reparto: Dos bordes soldados: método de la fuerza uniforme (Manual AISC, parte 13). Si la geometría no lo cumple, el momento va al borde más rígido. Un solo borde: toda la fuerza por ese borde.
- Dimensionar: El filete toma el espesor más chico y su largo sale de la fuerza. Ese largo fija el ancho de Whitmore y el tamaño de la chapa. El espesor sale de fluencia, bloque de corte y pandeo. Si falla la pared del tubo, conviene una chapa más larga antes que más gruesa.
- 1. Diagonal: Fluencia del tubo (D2-1; φ 0.90)
- 1. Diagonal: Rotura del tubo en la ranura (D2-2, tabla D3.1; φ 0.75)
- 2. Filetes diagonal–chapa: Metal de aporte (J2.4; φ 0.75)
- 2. Filetes diagonal–chapa: Metal base de tubo y chapa (J4.2; φ 1.00 y 0.75)
- 3. Chapa: Fluencia en el ancho de Whitmore (J4-1; φ 0.90)
- 3. Chapa: Bloque de corte (J4-5; φ 0.75)
- 3. Chapa: Pandeo: K = 0.50 con dos bordes, 0.7 con uno (J4.4, capítulo E; φ 0.90)
- 3. Chapa: Borde: normal, corte y momento juntos (Manual 9-1; φ —)
- 4. Filetes chapa–barra: Metal de aporte y metal base (J2.4 y J4.2; φ 0.75 y 1.00)
- 5. Barra que recibe: Flexión de la cara y paredes laterales (DG 24, tabla 7-2; J10; φ según modo)
- Fatiga: Punta de la barra: 4.1, E. Chapa en Whitmore: 4.1, E. Barra en la punta de la chapa: 7.1, E. Pie y raíz del filete transversal: 5.7, C y C″. Garganta: 8.2, F.
- Cuidado: La cadena no termina en el cordón. Termina en la pared del tubo.

## Caso: Tubo contra tubo (unión, ok)
- Reconocer: Un tubo termina soldado sobre la cara de otro, sin chapa.
- Reparto: La fuerza entra por la cara del tubo que sigue. Según los anchos, la toman la cara o las paredes laterales.
- Dimensionar: No hay chapa para agrandar. Se eligen anchos parecidos y más espesor en el tubo que sigue de largo. Si no alcanza, se pasa a cartela.
- 1. Tubo que llega: Fluencia (D2-1; φ 0.90)
- 2. Filete perimetral: Largo efectivo: no trabaja todo el perímetro (K5; φ 0.75)
- 3. Cara del tubo que sigue: Flexión de la cara, líneas de fluencia (K4.2; DG 24, tablas 8-2 y 9-2; φ según modo)
- 4. Paredes laterales: Fluencia y abolladura local (J10.2 y J10.3; φ 1.00 y 0.75)
- Fatiga: Garganta del filete: 8.2, F. El borde de la pared del tubo está sin cubrir.
- Cuidado: El aumento por ángulo del filete vale 1.0 en puntas de tubo rectangular a tracción (J2.4).

## Caso: Empalme abulonado (unión, ok)
- Reconocer: La barra se corta y sigue. Hay chapas sobre el alma, sobre las alas o las dos.
- Reparto: Corte por el alma, momento como par en las alas y normal repartida. Si solo hay chapa en el alma, cada grupo toma el corte y la mitad del momento de excentricidad. La compresión a tope pasa por contacto.
- Dimensionar: La cantidad de bulones sale del corte o del deslizamiento. Con las separaciones mínimas queda el largo de la chapa. El espesor sale de la sección neta y del bloque de corte.
- 1. Bulones: Corte (J3-1; φ 0.75)
- 1. Bulones: Deslizamiento, si la junta es de fricción (J3-4; φ 1.00 con agujero común)
- 2. Agujeros: Aplastamiento y desgarro, bulón por bulón (J3-6; φ 0.75)
- 3. Chapas: Sección bruta y sección neta (J4-1 y J4-2; φ 0.90 y 0.75)
- 3. Chapas: Bloque de corte (J4-5; φ 0.75)
- 4. Barra: Rotura en la sección con agujeros (D2-2; φ 0.75)
- 5. Contacto a tope: Mínimo: tracción del 50 % o carga transversal del 2 % de la compresión, la menor (J1.4(b); φ —)
- 5. Contacto a tope: Aplastamiento de las puntas (J7; φ 0.75)
- Fatiga: Junta de fricción: 2.1, B, sección bruta. Junta pretensada común: 1.5, C, sección neta.
- Cuidado: Bulones y cordones no se reparten la misma fuerza, salvo J1.8.

## Caso: Brida con bulones a tracción (unión, parcial)
- Reconocer: La fuerza separa la placa de su apoyo. El bulón trabaja a tracción y la placa se dobla.
- Reparto: Tracción por bulón, más el efecto palanca de la placa. El momento da un par entre bulones y contacto.
- Dimensionar: Bulones tan cerca de la barra como deje la llave. Su cantidad sale de la tracción. El espesor de la placa sale de la flexión; si queda muy gruesa, se agregan nervios.
- 1. Bulones: Tracción más palanca (J3-1 y J3.7; φ 0.75)
- 1. Bulones: Tracción y corte juntos (J3-3; φ 0.75)
- 2. Placa: Flexión en la línea del cordón o del nervio (F11; Manual 9-10; φ 0.90)
- 3. Nervios: Corte, flexión y sus filetes (J4 y J2.4; φ según modo)
- 4. Filetes barra–placa: Metal de aporte y metal base (J2.4 y J4.2; φ 0.75 y 1.00)
- 5. Apoyo: Rosca o flexión de la pieza que recibe (Caso «Unión roscada»; φ 0.75)
- Fatiga: Bulón a tracción: 8.5, G. Con el pretensado de la tabla J3.1M se toma el 20 % de la carga cíclica.
- Cuidado: Las páginas 9-10 a 9-19 del Manual AISC (palanca) figuran como pendientes de lectura.

## Caso: Unión roscada en chapa (unión, ok)
- Reconocer: El bulón entra en una rosca hecha en la chapa, sin tuerca.
- Reparto: Todo el tiro pasa por los filetes de la chapa. Corta el largo de engrane, menos dos pasos.
- Dimensionar: El espesor de la chapa roscada es el engrane que hace romper antes al bulón, más dos pasos.
- 1. Bulón: Tracción, corte y los dos juntos (J3-1 y J3-3; φ 0.75)
- 2. Rosca de la chapa: Barrido: el bulón debe romper antes (J4-4 sobre el área nominal de corte; φ 0.75)
- 3. Chapa pasante: Aplastamiento y desgarro (J3-6; φ 0.75)
- 4. Largo: La punta entra sin que la caña haga tope (CAD y norma del bulón; φ —)
- Fatiga: La chapa roscada: 2.1, B, si la junta no desliza (D-133).
- Cuidado: La pieza roscada es siempre F-36. El barrido no se acepta nunca.

## Caso: Pasador y oreja (unión, parcial)
- Reconocer: Una pieza gira alrededor de un perno. La fuerza pasa por el borde de un agujero.
- Reparto: Corte en el pasador, simple o doble. El brazo entre orejas lo dobla. Un empuje a lo largo del eje dobla también la oreja.
- Dimensionar: El diámetro sale de corte y flexión, con las orejas lo más juntas posible. El ancho y el borde de la oreja salen de D5. El espesor, del aplastamiento y del empuje lateral.
- 1. Oreja: Rotura a tracción junto al agujero (D5-1; φ 0.75)
- 1. Oreja: Rotura a corte hacia el borde (D5-2; φ 0.75)
- 1. Oreja: Aplastamiento (J7-1; φ 0.75)
- 1. Oreja: Flexión fuera del plano (F11; φ 0.90)
- 2. Pasador: Corte (J3-1; φ 0.75)
- 2. Pasador: Flexión (F11; φ 0.90)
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

## Caso: Placa base y anclajes (unión, falta)
- Reconocer: Una columna apoya en hormigón.
- Reparto: Compresión al hormigón y tracción a los anclajes.
- Dimensionar: Todavía sin procedimiento.
- 1. Hormigón: Aplastamiento (J8; φ 0.65)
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
- **FLU-8** FEA va solo en la unión más exigida de cada tipo, en lo que la norma no cubre y donde la memoria e IDEA StatiCa difieren más de 10 % sin causa. Motivo: Un FEA de todas las uniones lleva demasiado tiempo. Con IDEA StatiCa alcanza en las demás. Fuente: 28 dic, tus respuestas.
- **FLU-9** Se vuelve a RISA si cambia un perfil, un eje, un apoyo, una carga o la forma de unir. Si solo cambia una chapa, un bulón o un cordón, se rehace esa unión. Motivo: Los esfuerzos dependen de la rigidez y de los ejes, no de una chapa. Fuente: 28 dic, tus respuestas.
- **FLU-10** RISA cierra los perfiles hasta uso 0.80 y el cálculo cierra uniones, puntas de barra y fatiga. Los tubos con costura se cargan en la biblioteca de RISA con 0.93 del espesor, una sola vez, y con la densidad corregida para que el peso no cambie. Motivo: Así la memoria copia el uso de RISA y no corrige nada. En el Scrapper ya está en las corridas vigentes, V28 y V20. Fuente: Fede, 28 dic (D-154).

## Fuerzas
- **FUE-1** Los esfuerzos salen de RISA, tal cual. No se arman modelos propios para completarlos. Motivo: Si falta una posición o una sección, se pide la corrida. Fuente: Normas §6.8, D-46.
- **FUE-2** Cada chequeo usa una sola combinación. No se mezclan máximos de combinaciones distintas. Motivo: Un máximo mezclado no ocurre nunca en la máquina. Fuente: Normas del Scrapper, 10 dic.
- **FUE-3** Las diagonales trabajan como bielas, sin momento en las puntas. Motivo: Todo converge al nudo. Los momentos de RISA quedan como control. Fuente: D-107, D-149.
- **FUE-4** Cada factor se muestra: esfuerzo con y sin el factor de la ISO, resistencia con y sin φ, y factor global limpio. Motivo: Así se ve cuánto margen hay de verdad. Fuente: D-65, D-66.
- **FUE-5** Una unión principal sin fuerza en RISA se calcula con 44 kN. En piezas chicas, con una carga acorde y escrita como supuesto. Motivo: La norma lo sugiere como valor razonable. Fuente: 28 dic; AISC 360-22, comentario J1.1.
- **FUE-6** En un proyecto nuevo, la diagonal va articulada en RISA si su unión se calcula sin momento. Una segunda corrida, con nudos rígidos, controla la fatiga. Motivo: En el puente, RISA usó nudos rígidos y la memoria tomó la diagonal sin momento. Fuente: 28 dic, tus respuestas.

## Reparto
- **REP-1** Cada fuerza va por un camino o se reparte. Nunca entera por dos caminos a la vez. Motivo: Dar el total a dos piezas calcula otra unión. Fuente: Skill de uniones, paso 4.
- **REP-2** El camino elegido vale para todas las piezas, hasta la barra que sigue de largo. Motivo: No se elige un camino cómodo para el cordón y otro para el tubo. Fuente: Skill de uniones; Tamboli, §2.1 y §2.2.
- **REP-3** Cada barra y cada chapa cierra su propio equilibrio. Motivo: Si una pieza no cierra, no se calcula. Fuente: Normas §6.6, D-120.
- **REP-4** Un reparto sin caso conocido es una interpretación y se aprueba antes de calcular. Motivo: Es donde más errores hubo. Fuente: Normas §4.1.

## Resistencia
- **RES-1** AISC 360-22 decide en el Scrapper. ISO 5049-1 da las cargas y va de control. Motivo: Una sola norma decide en cada chequeo. Fuente: D-97, D-122.
- **RES-2** Se verifican todos los modos de cada eslabón. El que no aplica se escribe con su motivo. Motivo: Un modo omitido no se nota en el resultado. Fuente: Normas §6.6, L-03.
- **RES-3** El espesor de cálculo de los tubos con costura es 0.93 del nominal: en su resistencia, en la pared de las uniones y en la fatiga. No va en perfiles laminados, chapas, peso ni planos. Motivo: Con el nominal, RISA da un uso entre 11 y 13 % más bajo. Fuente: AISC 360-22, B4.2.
- **RES-4** Las chapas se verifican con interacción plástica, no por el pico elástico de una esquina. Motivo: El pico elástico subestima la resistencia. Fuente: Manual AISC 15.ª, 9-3 y 9-4.
- **RES-5** Un diseño nuevo se dimensiona hasta uso 0.80. Una pieza que ya existe verifica hasta 1.00; entre 0.90 y 1.00 se marca como «justa» y lleva un segundo cálculo independiente. Motivo: Con 0.80, la seguridad en operación normal es 2.08 a fluencia y 2.50 a rotura. Fuente: 28 dic, tus respuestas.
- **RES-6** Si la ISO de control pasa de 1, la memoria lleva una propuesta de mejora. Motivo: AISC sigue decidiendo si verifica. Fuente: 28 dic, tus respuestas.
- **RES-7** La flecha en servicio se informa siempre. El límite lo fija cada subproyecto. Motivo: Sin límite fijado, se informa sin veredicto. Fuente: 28 dic, tus respuestas.
- **RES-8** Ejes y mecanismos van con la skill calculo-mecanismos. Soportes, tapas y agregados, con verificacion-piezas. Motivo: Usan otra norma y otra forma de calcular. Uniones, piezas y mecanismos se separaron en tres. Fuente: Fede, 29 dic.
- **RES-9** Las placas base quedan afuera hasta el primer caso real. Ahí se lee la guía AISC y se fija la norma de hormigón. Motivo: Hoy no hay ninguna para calcular. Fuente: 28 dic, tus respuestas.

## Cordones
- **SOL-1** Todo cordón son tres chequeos: el aporte y el metal base de cada pieza. Motivo: En la cartela del ejemplo, el borde pasó de 0.19 a 0.37 al contar el metal base. Fuente: AISC 360-22, J4.2; Manual, parte 9.
- **SOL-2** Los dos cordones de una chapa se verifican juntos. Por separado, solo como dato. Motivo: «Lo que diga la norma o la estática». Fuente: D-147.
- **SOL-3** El filete se mide por el cateto. La resistencia se calcula con la garganta. Motivo: Con catetos iguales, la garganta es 0.707 del cateto. Fuente: AISC 360-22, J2.2 y tabla J2.4.
- **SOL-4** Todos los largos se miden en el STEP, con despuntes, chaflanes y ranuras. Motivo: Un largo tomado entero dio de más. Fuente: L-04.
- **SOL-5** El cateto lo define ingeniería y el taller suelda lo que se le pide: el espesor de la pieza más delgada. En una chapa de plano soldada por su borde, de 6 mm o más, espesor menos 2 mm. Motivo: En un borde de 4.75 mm, pasar de 6 a 4.75 sube 26 % el uso del cordón. Las memorias emitidas todavía usan 6 mm. Fuente: 28 dic, D-146; AISC 360-22, J2.2b.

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
- **MEM-11** Las 41 memorias emitidas se corrigen y se reemiten una sola vez: partes que faltan, RISA V28 y V20, y cateto nuevo. Motivo: Reemitirlas por partes daría tres revisiones. Fuente: 28 dic, tus respuestas.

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
