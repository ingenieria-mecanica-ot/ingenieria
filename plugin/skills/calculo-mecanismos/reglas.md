# Cálculo de mecanismos: forma de trabajo

Generado por `construir.py` desde `reglas.json` (29 dic 2026). No editar a mano.

Primero el cuerpo libre y el origen de cada fuerza. Después la cuenta.

## El orden
1. **Datos.** Cargas de rueda de RISA, sin el factor ν. Velocidad, horas de uso, clase de servicio, ambiente y materiales. Para pasar: corrida vigente y clase fijada.
2. **Cuerpo libre.** Se separa cada pieza y se dibujan sus fuerzas: riel, rodamientos, reductor y peso. Cada fuerza lleva escrito de dónde sale. Para pasar: la suma de fuerzas y de momentos da cero.
3. **Rueda y riel.** Diámetro, ancho y dureza con la CMAA 70, 4.13.3. Para pasar: carga equivalente menor que la admisible.
4. **Motor y reductor.** Potencia con la CMAA 70, 5.2.9. Modelo, par y diámetro del eje hueco con el catálogo Lentax. Para pasar: potencia, factor de servicio y carga radial cumplen.
5. **Esquema del eje.** Se ubican rueda, rodamientos, reductor y retenes. Cada escalón tiene una función. Se define cuál rodamiento es fijo y cuál flotante. Para pasar: se puede armar y desarmar sin golpear un rodamiento.
6. **Eje.** Diagramas de corte, momento y par. Se listan las secciones críticas y se dimensiona cada una con Shigley. Después se controla con la CMAA. Para pasar: fatiga, fluencia y giro en los apoyos cumplen.
7. **Chaveta y ajustes.** Largo de la chaveta, ajuste del cubo y de cada aro. Para pasar: largo de chaveta menor que el cubo.
8. **Rodamientos.** Horas, carga estática y carga mínima, con SKF. Si el agujero cambia, se vuelve al eje. Para pasar: las tres cuentas cumplen.
9. **Retenes y grasa.** Retén por diámetro, velocidad y ambiente. Dureza y pulido del eje. Cámara de grasa. Para pasar: el polvo no llega al rodamiento.
10. **Lista de medidas.** Diámetros con su ajuste, radios, chaveteros y terminación. Recién ahí se dibuja en SolidWorks. Para pasar: cada medida con su cuenta o su catálogo.

## Con qué se calcula cada pieza
| Pieza | Se dimensiona con | Se controla con | Por qué |
|---|---|---|---|
| Rueda y riel | CMAA 70, 4.13 | Nada más | Vale al pie de la letra. No se mezcla con otra norma |
| Eje: diámetro, fluencia y fatiga | Shigley, cap. 6 y 7 | CMAA 70, 4.11 | La CMAA pide una fatiga más simple y con factores teóricos completos |
| Concentración de tensiones | Peterson | Shigley, tabla 7-1, solo para arrancar | La CMAA 70 (4.1.4) manda a Peterson. La tabla 7-1 deja de valer cuando hay medidas |
| Chaveta y ajustes | Shigley, 7-7 y 7-8 | Medidas de la chaveta según su norma | La CMAA solo los nombra |
| Rodamientos | Catálogo SKF | CMAA 70, 4.8.2, para las horas | SKF dice cómo se calcula. La CMAA, cuánto tiene que durar |
| Retenes | Catálogo SKF | CMAA 70, 4.8.4 | La CMAA solo pide que no entre suciedad |
| Potencia del motor | CMAA 70, 5.2.9 | Potencia necesaria con el catálogo Lentax | El puente al aire libre lleva además la cuenta con viento, y se toma la mayor. El carro, no |
| Motorreductor | Catálogo Lentax | CMAA 70, 5.2.9 | Siempre Lentax |

## Clase de servicio (CMAA 70-2015, 4.8.2, tablas 4.13.3-3 y 4.11.1-2)
| Clase | Horas | Sm | Kwl mínimo | Kc |
|---|---|---|---|---|
| A | 1 250 | 0.80 | 0.75 | 1.00 |
| B | 2 500 | 0.90 | 0.75 | 1.015 |
| C | 5 000 | 1.00 | 0.80 | 1.03 |
| D | 10 000 | 1.12 | 0.85 | 1.06 |
| E | 20 000 | 1.25 | 0.90 | 1.125 |
| F | 40 000 | 1.45 | 0.95 | 1.25 |

## Rueda y riel
- Reconocer: Una rueda de acero con pestañas apoya sobre la cabeza del riel.
- Fuerzas: La reacción vertical sale de RISA, sin ν ni impacto. El empuje lateral va por la pestaña.
- Dimensionar: Se elige el diámetro para que la carga equivalente no pase la admisible. Si no da, se sube primero la dureza y después el diámetro.
- Banda de rodadura. Carga equivalente: Contacto con el riel (CMAA 4.13.3: Pe ≤ P = D·W·K)
- Riel. Ancho útil de la cabeza: Entre los radios de la cabeza (W en la misma cuenta)
- Pestañas. Luz con el riel: Las dos juntas (CMAA 4.13.4: 19 a 25 mm en total (¾ a 1 pulgada). Está escrita para el puente; en el carro es criterio propio)
- Cubo. Unión con el eje: Asiento (CMAA 4.13.5: ajuste con apriete, solo o con chaveta)
- Fatiga y desgaste: No hay cuenta aparte: la dureza y la clase de servicio cubren el desgaste. La carga mínima es solo el peso muerto (CMAA 4.1.1).
- Ejemplo: Rueda Ø200 de la testera propia del carro, 262 BHN.
- Cuidado: Si la dureza pasa de 260 BHN cambia la fórmula de K. Una rueda motriz y su par llevan el mismo diámetro (4.13.1). Una rueda templada lleva temple profundo, y con 58 Rc el riel tiene 320 BHN o más (notas de la tabla 4.13.3-4).

## Eje con sus diagramas
- Reconocer: Un eje que gira, con la rueda entre dos rodamientos y el reductor en la punta.
- Fuerzas: Se corta el eje y se mira adentro: en cada sección hay un corte V, un momento M y un par T. El par va del reductor a la rueda; más allá de la rueda no hay. El empuje lateral entra a la altura del riel: suma un momento igual al empuje por el radio de la rueda. La tracción flexiona el eje en horizontal.
- Dimensionar: Diámetro con la ecuación 7-8 en cada sección crítica. Como la resistencia depende del diámetro, se repite hasta que no cambia.
- Bajo la rueda. Fatiga y fluencia: Momento máximo, con chavetero y apriete (Shigley 7-7, 7-15 y 7-16)
- Escalón junto al rodamiento. Fatiga y fluencia: Radio del escalón (Shigley 7-7, 7-15 y 7-16)
- Punta del reductor. Fatiga por torsión: Escalón y chavetero (Shigley 7-7)
- Además. Control con la CMAA: Las mismas secciones (4.11.4.1: σ ≤ σu/5. 4.11.4.2: fatiga ≤ σe/Kc)
- Rodamientos. Giro del eje en el apoyo: Centro de cada rodamiento (Desalineación admisible del catálogo: 2° en el 22216 (SKF 2018, cap. 9))
- Fatiga y desgaste: El momento gira con el eje y cambia de signo en cada vuelta: es todo alternado. El par es medio si no se invierte; con arranques y frenadas en los dos sentidos, es alternado.
- Ejemplo: Shigley, ejemplo 7-1: Ø27.94 da un factor de 1.52. La fórmula de la skill se controla contra ese ejemplo.
- Cuidado: El peso y la reacción del reductor también flexionan el eje. No se dejan afuera sin decirlo.

## Escalones, ranuras y chaveteros
- Reconocer: Todo cambio brusco de forma: un escalón, una ranura de anillo, el final de un chavetero, el borde de un cubo prensado.
- Fuerzas: La tensión calculada con la fórmula común sube justo en el cambio de forma. Ese pico es el factor Kt.
- Dimensionar: Se agranda el radio y se achica el salto de diámetro. Si el rodamiento exige radio chico, se usa un anillo separador con chaflán o un rebaje.
- Radio del escalón. Kt a flexión y a torsión: Con D/d y r/d reales (Peterson, cap. 3)
- Final del chavetero. Kt del chavetero: Fondo y punta (Peterson, 5.2. Shigley, sección 7-7: 2.14 a flexión y 3.0 a torsión, con r/d = 0.02)
- Borde del cubo. Desgaste por roce: Donde termina el apriete (Peterson, 5.5)
- Además. Factor real a fatiga: Kf = 1 + q(Kt − 1) (Shigley 6-32 a 6-36. En la CMAA entra Kt completo)
- Fatiga y desgaste: Es la causa de casi todas las roturas de ejes. Por eso se verifica en el cambio de forma y no en el centro del tramo.
- Ejemplo: Valores para arrancar: Shigley, tabla 7-1. Radio filoso 2.7 a flexión y 2.2 a torsión; radio generoso 1.7 y 1.5.
- Cuidado: Dos cambios de forma no se juntan: el chavetero termina a un décimo del diámetro del radio, o más (Shigley, sección 7-7).

## Chaveta
- Reconocer: Una barra encastrada parte en el eje y parte en el cubo. Pasa el par.
- Fuerzas: La fuerza es el par dividido por el radio del eje. Una parte de la altura de la chaveta empuja contra el eje y el resto contra el cubo. Manda la menor.
- Dimensionar: Las medidas salen del diámetro del eje. Se calcula el largo.
- Chaveta. Corte: Plano entre eje y cubo (Shigley, sección 7-7: 0.577·Sy / n)
- Chaveta, eje y cubo. Aplastamiento: Altura real de apoyo, la menor (Shigley, sección 7-7: Sy / n. Usar el acero más débil de los tres es criterio propio)
- Chaveta. Largo: A lo largo del cubo (Hasta 1.5 diámetros y nunca más que el cubo)
- Eje. Fatiga en el chavetero: Fondo y punta de la ranura (Ver escalones, ranuras y chaveteros)
- Fatiga y desgaste: La del eje, en el chavetero. La chaveta se dimensiona con el par mayor.
- Ejemplo: Shigley, ejemplo 7-6: chaveta de 9.525 en eje Ø36.513. Manda el aplastamiento, con 22.1 mm.
- Cuidado: Si el largo no alcanza, se agranda el eje. Shigley admite más de una chaveta, a 90° entre sí.

## Ajuste con apriete
- Reconocer: El eje se fabrica algo más grande que el agujero y entra a presión o con calor.
- Fuerzas: La diferencia de diámetros genera una presión. Esa presión por el rozamiento da el par que la unión aguanta.
- Dimensionar: Se elige el ajuste normalizado. El par se verifica con el apriete mínimo y el cubo con el máximo.
- Contacto. Par y fuerza sin deslizar: Con el apriete mínimo (Shigley 7-42 y 7-49)
- Cubo. Tensión en el agujero: Con el apriete máximo (Shigley 7-43, 7-45 y 7-47: tangencial y radial combinadas con von Mises, contra la fluencia)
- Eje. Fatiga en el borde del cubo: Donde termina el contacto (Peterson, 5.5)
- Fatiga y desgaste: El borde del cubo roza y marca el eje. Un cubo con el borde aliviado baja ese efecto.
- Ejemplo: Cubo Ø130 sobre eje Ø85 de la rueda del carro.
- Cuidado: Si hay chaveta, el reparto del par entre apriete y chaveta no se supone: cada uno se verifica con el par completo o se demuestra.

## Rodamientos: uno fijo y uno flotante
- Reconocer: Dos apoyos. El fijo toma el empuje lateral. El flotante deja que el eje se dilate.
- Fuerzas: La carga radial sale del equilibrio del eje. El empuje lateral va entero al fijo, y su momento carga más a un apoyo que al otro. Para las horas se usa la carga máxima por Kw, el factor de carga media (CMAA 4.1.2). Sin Kw queda del lado seguro.
- Dimensionar: Se busca el rodamiento más chico que cumpla las horas y la reserva estática. Su agujero fija el diámetro del eje.
- Fijo. Horas de vida: Carga radial y empuje combinados (SKF, B.3: L10h ≥ horas de la CMAA 4.8.2)
- Flotante. Horas de vida: Solo carga radial (La misma cuenta)
- Además. Carga estática: Carga máxima, con la rueda patinando (SKF, B.3: C0/P0, tabla 8)
- Además. Carga mínima: Con el equipo vacío (SKF, 9: 0.01·C0 en rodillos a rótula)
- Aros. Ajuste: Eje y alojamiento (SKF, B.6, tablas 6 y 8. El aro que gira, con apriete)
- Resaltes. Altura y radio: Contra cada aro (Tabla del producto: da, Da y ra)
- Fatiga y desgaste: Es la cuenta de horas. Con poca vuelta y polvo, la vida real depende de la grasa y del retén.
- Ejemplo: SKF 22216 E: C 243 kN y C0 270 kN (catálogo 2018, producto 9.1).
- Cuidado: Si los dos quedan fijos, el eje se dilata y los carga entre sí. A baja velocidad la cuenta de horas sola no alcanza.

## Retén y grasa
- Reconocer: Un labio de goma apoya en el eje. Separa la grasa del polvo.
- Fuerzas: No lleva fuerza. Un anillo de resorte aprieta el labio.
- Dimensionar: Se elige por diámetro del eje, velocidad y ambiente. El labio principal mira hacia lo que se quiere frenar.
- Labio. Hacia dónde mira: Contra el polvo, hacia afuera (SKF, B.8, figuras 14 y 15)
- Eje. Dureza: 45 HRC o más, con 0.3 mm de profundidad (SKF, B.8)
- Además. Terminación: Ra 0.2 a 0.5 µm, sin marcas en espiral (SKF, B.8)
- Cámara de grasa. Relleno y engrase: Entre retén y rodamiento (SKF, B.8 y CMAA 4.8.4)
- Eje. Velocidad del borde: Bajo el labio (Tabla del retén elegido)
- Fatiga y desgaste: No lleva. Pero el labio gasta el eje: ahí no se deja un escalón ni una ranura.
- Ejemplo: Retén SKF 90×110×10 HMSA10 RG de la testera del carro.
- Cuidado: Un mismo labio no cumple bien las dos funciones. Con arena, doble labio y grasa que salga hacia afuera al engrasar.

## Motorreductor de eje hueco
- Reconocer: El reductor se monta sobre la punta del eje. Un soporte le impide girar.
- Fuerzas: El par que entrega al eje vuelve como reacción en el soporte: fuerza igual al par dividido por la distancia. En un sentido de marcha se suma al peso y en el otro se resta. Esa fuerza y el peso también cargan el eje.
- Dimensionar: Potencia con la CMAA, relación con la velocidad y modelo con las tablas de Lentax.
- Motor. Potencia: Rodadura y arranque; en el puente, también viento (CMAA 5.2.9.1.2)
- Reductor. Factor de servicio: El del catálogo, fz, no menor que el pedido, Fs (Lentax 723, selección del motorreductor, p. 9 a 11)
- Además. Arranque: Hasta 2.5 veces la nominal (Lentax 723, selección)
- Eje hueco. Carga radial y axial: Reacción del soporte más peso (Lentax 723, paso 9 y tabla de eje hueco)
- Soporte. Reacción del par: Bulones y chapa (Skill verificacion-analitica)
- Rueda. Que no patine: Al arrancar (CMAA, tabla 5.2.9.1.2.1-B: rozamiento 0.2 seco y 0.12 mojado)
- Fatiga y desgaste: La del eje en la punta y la del soporte, con el par que va y viene.
- Ejemplo: Lentax KL2 de eje hueco Ø50 H7, testera del carro.
- Cuidado: Si el reductor queda atornillado rígido y también apoyado en el eje, está sostenido en dos lugares: se calcula el peor caso.

## Forma de trabajo
- **GEN-1** La rueda y el riel se calculan con la CMAA 70 al pie de la letra. Motivo: Es la norma de grúas elegida para estos mecanismos. Fuente: Fede, 29 dic.
- **GEN-2** Los ejes se dimensionan con Shigley, y rodamientos y retenes con SKF. Motivo: Son métodos conocidos y con tablas completas. Fuente: Fede, 29 dic.
- **GEN-3** Los motorreductores son siempre Lentax. Motivo: El catálogo trae el cálculo de selección y los esquemas. Fuente: Fede, 29 dic.
- **GEN-4** Los esquemas van en formato plano. Los esfuerzos internos se muestran en una cara cortada. Motivo: Así están en Shigley y en cualquier texto de cálculo. Fuente: Fede, 29 dic.
- **GEN-5** Las cargas de rueda salen de RISA. En fatiga, desgaste y horas entran sin ν ni impacto. Motivo: La CMAA excluye el impacto en ejes y ruedas. Fuente: CMAA 70-2015, 4.11.4 y 4.13.3.

## Ejes
- **EJE-1** El límite de fatiga parte de la mitad de la rotura, hasta 700 MPa, y se corrige por terminación, tamaño y confiabilidad. Motivo: La probeta de ensayo es chica y pulida. El eje no. Fuente: Shigley, 6-10 y 6-17 a 6-19.
- **EJE-2** Las tensiones medias y alternadas se combinan con Goodman. Motivo: Es una recta simple. Vale con tensión media de tracción o nula. Fuente: Shigley, 7-6 a 7-8.
- **EJE-3** La fluencia se controla aparte, con el momento y el par máximos. Motivo: Cumplir fatiga no asegura cumplir la primera carga grande. Fuente: Shigley, 7-15 y 7-16.
- **EJE-4** En la CMAA la resistencia a fatiga es 0.36 de la rotura mínima, por el factor de terminación. Motivo: Los factores son 1.4, 1.0 y 0.75. Uso general mecanizado: 0.75. Fuente: CMAA 70-2015, 4.11.1.
- **EJE-5** La distancia entre rodamientos tiene un máximo. Motivo: Evita ejes demasiado flexibles. Fuente: CMAA 70-2015, 4.11.2.
- **EJE-6** Los valores de Kt de la tabla 7-1 sirven para el primer tanteo. Con medidas definidas se leen de Peterson. Motivo: La tabla supone proporciones típicas. Fuente: Shigley, tabla 7-1.

## Rodamientos y retenes
- **ROD-1** Las horas las fija la clase de servicio. Motivo: Va de 1 250 h en clase A a 40 000 h en clase F. Fuente: CMAA 70-2015, 4.8.2.
- **ROD-2** Un rodamiento fijo y uno flotante. Motivo: El eje se dilata y el montaje nunca es perfecto. Fuente: SKF 2018, B.2, y Shigley, 11-12.
- **ROD-3** El aro que gira respecto de la carga va con apriete. El otro puede ir con juego. Motivo: Con juego, el aro camina sobre el eje y lo gasta. Fuente: SKF 2018, B.6.
- **ROD-4** Con velocidad por diámetro medio menor que 10 000 se calcula κ, la calidad de la película de grasa. Si κ da menos de 0.1, se elige por carga estática y no por horas. Motivo: Sin película de grasa, los metales se tocan y la cuenta de horas deja de valer. Fuente: SKF 2018, B.3.
- **ROD-5** El labio mira hacia afuera cuando lo principal es frenar el polvo. Motivo: Hacia adentro sirve para retener la grasa. Fuente: SKF 2018, B.8.

## Motor y transmisión
- **MOT-1** La potencia sale de la rodadura más la aceleración. En el puente al aire libre se compara con la cuenta con viento y se toma la mayor. Motivo: En el carro al aire libre la norma pide la misma cuenta que bajo techo. Fuente: CMAA 70-2015, 5.2.9.1.2.1, 5.2.9.1.2.3 y 5.2.9.1.2.4.
- **MOT-2** El motorreductor se elige con factor de servicio de tabla, fz, igual o mayor que el que pide la aplicación, Fs. Motivo: Fs sale del gráfico (tipo de carga, horas por día y arranques por hora) y de la tabla por máquina. Fuente: Lentax 723, selección.
- **MOT-3** La chaveta se verifica a corte y a aplastamiento. Motivo: En el ejemplo del libro manda el aplastamiento. Fuente: Shigley, 7-7.
- **MOT-4** El par de un ajuste se cuenta con el apriete mínimo; la tensión del cubo, con el máximo. Motivo: Las tolerancias dan un rango, no un valor. Fuente: Shigley, 7-8.

## Se para y se pregunta
- Falta la clase de servicio o las horas reales.
- Una pieza queda sostenida en dos lugares y no se sabe cuánto toma cada uno.
- El catálogo no trae el dato para esa medida.
- Las dos cuentas del eje dan resultados distintos en más de un tamaño.

## Por definir: hasta que haya respuesta, se usa la propuesta y se declara como supuesto
- **M01. ¿Quién decide en el eje?.** Shigley da un factor de seguridad. La CMAA 70 pide otra cosa: tensión hasta un quinto de la rotura, y su propia fatiga. Propuesta: Las dos cuentas tienen que cumplir. Shigley fija el diámetro y la CMAA lo controla.
- **M02. Factor de seguridad del eje con Shigley.** Las cargas entran sin el factor ν, porque la fatiga se calcula con la carga real. Hay que fijar qué factor se pide. Propuesta: 1.5 como mínimo, a fatiga y a fluencia. Es el mismo margen que la ISO 5049-1 pide en operación normal.
- **M03. Confiabilidad del límite de fatiga.** La tabla 6-4 de Shigley baja la resistencia según la confiabilidad que se quiera: 0.897 con 90 %, 0.814 con 99 %, 0.753 con 99.9 %. Propuesta: 99 %, la del ejemplo 7-1 del libro.
- **M04. Qué par se usa.** La CMAA 70 (4.11.4) usa el par de placa del motor. Con un reductor grande, el motor puede dar más, hasta que la rueda patina. Propuesta: Fatiga con el par de placa. Resistencia, chaveta y ajuste con el menor entre el par máximo del motor y el par con la rueda patinando.
- **M05. Clase de servicio de cada mecanismo.** La clase fija las horas del rodamiento y los factores de la rueda y del eje. En la testera del carro elegiste 40 000 h, clase F. Propuesta: La fija cada subproyecto según las horas reales de su mecanismo. Sin ese dato no se calcula.
- **M06. Marca del rodamiento.** Con la misma designación, la capacidad cambia según la marca. El 22216 de la testera se contó con NSK (264 kN), pero en la lista de compra figura SKF. El SKF 22216 E tiene 243 kN en el catálogo 2018: el uso pasa de 0.79 a 0.86 y la vida queda en unas 66 000 h, contra las 40 000 pedidas. Propuesta: Regla general: se calcula con SKF, y otra marca se acepta con su propio catálogo si iguala o supera sus capacidades. En la testera del carro se compra el NSK 22216EAE4 C3: mismas medidas (80 × 140 × 33), queda en 0.79 y no cambia ninguna pieza.
- **M07. Carga estática del rodamiento.** SKF manda a elegir por carga estática cuando la película de grasa casi no existe (κ menor que 0.1). A baja velocidad hay que revisarlo: una rueda Ø200 a 20 m/min da unos 3 500 en velocidad por diámetro medio, y la alerta empieza en 10 000. Con carga de pico y giro continuo, SKF pide una reserva de 3 si se acepta alguna marca leve en la pista, y de 4 si no se acepta ninguna. Propuesta: Reserva estática de 3 o más, siempre, además de las horas. Grasa con aditivo EP y cálculo de κ en cada rodamiento.
- **M08. La chaveta como fusible.** Shigley (7-7) recomienda que la chaveta falle antes que las piezas caras. Propuesta: Chaveta de acero más blando que el eje y con menos reserva que el eje, sin bajar de 1.5.
- **M09. Superficie donde apoya el retén.** SKF pide 45 HRC o más y un pulido de Ra 0.2 a 0.5 µm. Acepta menos dureza solo con poca suciedad, y acá hay arena. En la testera del carro casi todos los retenes ya apoyan en casquillos templados a 45 HRC, que se cambian. El único que apoya directo en el eje, a 30 HRC, es el del alojamiento del lado del motor: uno por rueda, 4 en el carro. Propuesta: El retén apoya siempre en una superficie dura que se pueda cambiar: casquillo templado o camisa de desgaste. Para esos 4 de la testera, camisa SKF Speedi-Sleeve 99352, a confirmar con sus medidas antes de dibujarla.
- **M10. Factor de servicio del motorreductor Lentax.** Para traslación de grúas, la tabla del catálogo pide 1.65 con 8 horas y 1.8 con 16 o 24. El mismo catálogo trae un gráfico que depende de los arranques por hora y puede pedir más. La CMAA 70 trae otro factor, para la potencia del motor. Propuesta: El de la CMAA en la potencia del motor. En el motorreductor, el mayor entre la tabla y el gráfico de Lentax. No se multiplican entre sí.
- **M11. Las siete reglas que salieron de la testera.** Cuerpo libre primero; fuerzas de afuera separadas de los esfuerzos internos; avisar si una pieza queda sostenida en dos lugares; no elegir un supuesto para que la cuenta dé; leer el catálogo antes de preguntar; una función por pieza; explicar el porqué antes de pedir una decisión. Propuesta: Valen para todo mecanismo.
