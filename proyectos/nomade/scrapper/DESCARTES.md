# Nómade · Scrapper — Lo que se descartó y por qué

No volver a proponer nada de esta lista sin un dato nuevo. Detalle y fuente de cada fila: `handoffs/2026-12-08_base/` (A, B, C, D).

## Configuración y traslación
- **Sujeción de la barra del carro, 1 bulón M12 8.8 con tuerca ISO 7042 (D-TR19, 14 dic):** reemplazado por 2 M12 10.9 pretensados (D-TR24). Un bulón sin pretensar tracciona en cada pasada: no lo admiten ISO 5049-1 §6.2.2 ni AISC 360-22 J3.2. Con 1 M12 10.9, ISO §6.3.2 al pie de la letra da 1,68.
- **Variante 1B, topes ⅝″ + grapa M12 8.8 sin pretensar entre topes (14 dic):** ISO 5049-1 §6.2.2 no admite bulón sin ajuste en uniones con fatiga; además la grapa flanquea la barra y recibe empuje igual que la tope-grapa. Cálculo en memorias/sujecion-barra-carro/estudio/variante_1b.py.
| Descartado | Motivo |
|---|---|
| Apoyos intermedios (orugas de miniexcavadora, ruedas sobre tosca) | El puente se resolvió solo con testeras sobre riel: más simple y más fácil de mudar (30 oct) |
| Accionamientos hidráulicos | Todo eléctrico con reductor |
| Testera de diseño propio | Se compra comercial (precios y plazos) |
| Testera comercial de 40 t | Eje de 80 mm (106 %) y rodamiento no verifican en el peor caso |
| Testera de 60 t | Reemplazada por la de 80 t |
| Bloques Demag DRS 200 en el puente | 108 % con la punta del redler apoyada; quedan solo para el carro |
| Dos ruedas motrices en el puente | La adherencia no alcanza para arrancar |
| Reductor sinfín-corona o engranajes abiertos | Bajo rendimiento y desgaste con la arena |
| Contraflecha por corrimiento de agujeros | Las chapas de la unión central ya estaban hechas |

## Puente y fatiga
| Descartado | Motivo |
|---|---|
| Riel HEB 140 | El HEB 120 alcanza y ahorra ≈ 300 kg |
| Subir perfiles para resolver fatiga | Un perfil más rígido atrae más esfuerzo; con soldadura de calidad especial no hace falta |
| Filete común en todo | 19 extremos no verifican a fatiga (hasta 139 %) |
| Gusset continuo o por diagonal sacado del tubo 120×120 | No sale del perfil |
| Cargas de la envolvente de carga móvil | Máximos que no ocurren juntos: todo salía sobredimensionado |
| Tres posiciones del carro | No cubren la posición que gobierna en varias barras |

## Unión central
| Descartado | Motivo |
|---|---|
| Bridas en la unión central y placas de testa en el riel | Obstruyen el paso del redler y de la garra antivuelco |
| 6 M20 en una columna | Desliza (124–151 %) |
| 8 M20 con chapas soldadas solo por fuera del tubo | Cordones cortos: 206–338 % |
| Tapa de extremo y placas laterales en el larguero | No convencieron (16–18 nov) |
| M24 | Un solo diámetro y una sola herramienta |
| Granallar las caras | Placa comercial sin tratamiento |
| Solo 2 bulones en el empalme del riel | Sin redundancia |
| Acero sin certificado en las placas | La norma exige propiedades garantizadas |

## Bridas a la testera
| Descartado | Motivo |
|---|---|
| Cajón con nervios (3 de ½″, 3 de 1″, 5 de ½″) | Nervios al 148 % o sin lugar; la base roscada es más simple |
| Espárragos e insertos | No hay acceso por detrás de la testera |
| Chapa roscada F-24 con bulón 10.9 | Rosca al 107–122 % |
| Todo en bulón 8.8 | Reemplazado por 10.9 con base F-36 |
| Lubricante en la rosca | Sube el pretensado a ≈ 225 kN |
| Rosca de paso fino, tapones de soldadura | Empeoran o no ayudan |

## Vía del puente
| Descartado | Motivo |
|---|---|
| Barras macizas o palanquilla | No se consiguen laminadas; el taller no las puede enderezar ni mecanizar |
| Riel A55, riel ferroviario, barra F-24 | La rueda no verifica o el riel se deforma |
| Hormigón en sitio, excavar, lastre | Prohibido o imposible en la planta |
| Durmientes de fábrica enteros o cortados | Chocan con la colectora o no verifican la tosca |
| Chapa continua bajo el riel | Solo verifica con anclajes y cuesta ≈ 74 % más |
| Vía integrada a la colectora | No mejora la presión ni evita anclajes |

## Riel del carro y carro
| Descartado | Motivo |
|---|---|
| Riel A55 o A45 sobre el puente | Peso (+1,35 t por puente) y A45 no verifica (117 %) |
| Macizo 60×60 | Reemplazado por □2¼″, verificado con la rueda Demag |
| Riel simplemente apoyado | No se acepta: tiene que ir sujeto (7 dic) |
| Bulón vertical por el ala del HEB, pasante por la pista, taco soldado, cuñas, tornillos de presión | No entran, cortan la pista, peor caso de fatiga o solo fricción |
| Topes de planchuela de ¼″ o tacos transversales | No verifican (135–148 %) |
| Contrapeso de acero en piezas | Costo |
| Canasto del contrapeso colgado y desmontable | 10 mm de luz y riesgo en cada desarme |
| Pedirle cambios al fabricante del redler (26 nov) | Ya estaba fabricando; el carro se adapta |
| Tope-grapa con 2 M12 10.9 pretensados (D-TR24) | Con el giro de traslación del carro sumado al empuje de la rueda, el rozamiento ISO §6.3.2 da DCR 1,17: pasa a 3 M12 (D-TR27) |
| Fatiga del ala bajo la chapa con detalle 451 (K4) | DCR 1,44 a 1,73: no verifica sin reforzar el ala, y la cartela choca con el labio de la garra; se adopta el detalle 331 (D-TR29) |

## Uniones con terceros
| Descartado | Motivo |
|---|---|
| Carro–redler con un solo M20 (propuesta del fabricante) | Desliza: hasta 217 % |
| Cinta–puente con grapa | Montaje y cantidad de piezas |
| Cinta–puente con bronce o PTFE | No viable; mantenimiento |
| Cinta–puente sin retención, poste 50×50, sin cubrejuntas | No verificable sin correr RISA o no verifica |
| Cinta–puente: chapa vertical 5/8″ en los 2 fijos (propuesta del 9 dic) | Salía de tomar κ = 0 como cota; con el rango real de RISA la ½″ verifica (0,40). Fede eligió ½″ en los 22 (D-62) |
| Cinta–puente: rozamiento μ·N acumulado en el apoyo fijo (memoria Rev. 2, μ 0,30) | Modelo propio; se usa RISA tal cual y el rozamiento queda pendiente (D-61, 9 dic) |
| Cinta–puente: cubrejunta 50×150 (Rev. 1) | Con los esfuerzos de RISA de cada poste la cubrejunta actual 50×120 verifica (memoria Rev. 3, F1 0,23) |
| Cinta–puente: brazos de ménsula propios para poste, asiento y soldaduras (Rev. 0–2) | Normas §6.8 y D-46: se usan los esfuerzos de barra del poste que reporta RISA (bloque 8) |

## Planta
| Descartado | Motivo |
|---|---|
| Mover o programar los trippers | Ya están fabricados; la pila es fija |
| Alejar la colectora | Hay otros sistemas |

## Criterios de verificación (8 dic)
| Descartado | Motivo |
|---|---|
| CIDECT 3 y 8 como criterio de verificación de nudos de tubos | Es un manual; ya hay dos normas (ISO 5049-1, CIRSOC 301 / AISC 360-22) y Shigley de control (D-29) |
| Interpretaciones de CIDECT 3 de nudos soldados Rev. 5: cartelas + columna como placa única (I-4), nota 1 de la tabla 3 en cruces en X (I-7), tope de f(n) de la tabla 12 (I-3), tabla 10 fuera de 90° (I-5), pandeo de pared lateral (I-6), largo mínimo de cordón en tubos ranurados (C-1b) | Caen con CIDECT. El modo de falla de la pared del tubo no se descarta: se verifica por CIRSOC 301 / AISC 360-22 |
| Topes del riel sin soldar y extremos de R-ALA chaflanados (341), elegido por Fede el 9 dic (numerado D-45 en la rama del hilo de fatiga) | Suspendido por D-46: respondía a los resultados de la rueda móvil propia. Se retoma solo si las corridas de RISA pedidas muestran que hace falta |
| Rueda del carro como carga móvil propia (`movil.py` del hilo de fatiga de barras, 9 dic): viga continua del riel HEB superpuesta a RISA, y sus resultados (R-ALA 1,80; topes 1,17; variantes de montantes) | No es dato de RISA: es un modelo paralelo (D-46). La rueda no llega al extremo de la ranura: va un tope (D-48) |
| Clase de fatiga supuesta: "clase B" en la unión cinta–puente (D-23) y "clase C" en la fatiga de barras Rev. 8 y Rev. 9 | No se supone: se determina por el funcionamiento del equipo según ISO 5049-1 (D-49) |
| Decisión de topes sin soldar y detalle 341 en la ranura del riel (numerada D-45 en la rama del hilo de fatiga) | Salía de los resultados de la rueda móvil, descartada (D-46, D-48). El propio hilo la retiró |
| Tope de fin de vía, concepto B: bloque de hormigón al final de la vía (≈13,5 t por tope con μ 0,5 y FS 1,5, supuestos), 14 dic | Fede eligió A (D-TR13): 4 bloques por puente a mover en cada mudanza; el tope al patín verifica con 4 bulones |
| Apoyo fijo de la cinta con asiento y chapa vertical de 6,35 del tubo 120×120 (2 chapas soldadas, una L o dos L anidadas) | No verifica con RISA V19_V2 (rev-4/calc.py, 10 dic): voladizo de la pata horizontal 2,19 (una L) / 1,09 (dos L); filete asiento–poste en 3 lados 1,04; fatiga de la chapa de 6,35 soldada 1,05. Fede, 10 dic: "lo que no verifica ya descartémoslo". El fijo queda con ½″ (verifica, máx. 0,85) |
| Fijos de la cinta en el centro del puente (CAD del 9 dic, 4 fijos junto a la unión central) | RISA V19_V2 tiene los fijos en el extremo (M306/M308); otra disposición no se puede verificar sin re-correr y además carga la unión central |
| Apoyo deslizante de la cinta con una L cortada de la esquina del tubo 120×120 (asiento y chapa vertical de una pieza) | Fede, 10 dic: la UPN no apoya bien en el radio interior de la esquina (¼″) y el filete asiento–poste entra solo en 3 lados. Se eligen 2 chapas de 6,35 del tubo soldadas (verifican, máx. 0,90) |
| UPN de la cinta apoyada directo sobre el asiento (sin calce) | El talón choca con el filete 5 de la chapa vertical y el peso queda lejos de la chapa: se usa un calce de 6,35 del tubo (opción C, 10 dic) |
| Material deslizante (UHMW/PTFE) bajo la UPN | Fede, 10 dic: no se puede implementar. Con μ = 0,25 de ISO 5049-1 §3.2.5 (caso II) el fijo verifica igual |
| Todos los apoyos de la cinta deslizantes | La cinta queda sin restricción longitudinal (solo el rozamiento) y RISA no lo modela |
| D-61: sin rozamiento cinta–puente | Reemplazada por D-70 (10 dic): el rozamiento ISO §3.2.5 se corrió en RISA y cambia el filete del fijo (D-69) |
| Deslizante de 6,35 del tubo 120 (opción C de D-72 y D-80) | 10 dic: F6 no verifica (1,02) y depende del ancho efectivo y del contacto; reemplazado por ½″ (D-75) |
| F6: bajar el bulón a 45 o alargar la chapa vertical a 220 | Con un solo bulón el ancho efectivo no crece con el largo; sin sustento (revisión independiente 10/12) |
| F6: bisel en K de la chapa de 6,35 (ISO t.18 caso 352, K3) | Verifica solo con contacto repartido y ancho ≥ 180; con ancho 137 y contacto en el borde da 1,20 |
| Fijar los 22 apoyos de la cinta (o pretensar el bulón del deslizante por el alma, que traba la cinta) | Corrida V19_V2_Fijo: flecha −4 mm, pero el larguero de la cinta llega a 3,29 y los postes reciben 31 kN / 6,7 kN·m |
| Deslizante opción A: 1 M20 4.6 sin pretensar por chapa vertical y alma de la UPN, en colisa 22×50, con arandela Ø84 (D-76, D-82, D-85) | Fede 11/12: no quiere nada fuera de norma. La unión es un apoyo de máquina en operación con vibración y retroceso alternado (fatiga): ISO 5049-1 §6.2.2 tolera el bulón no calibrado solo en uniones secundarias con poca carga y no en uniones con fatiga; CIRSOC 301-2018 J.1.10(d) pide bulones de alta resistencia pretensados, de deslizamiento crítico o soldadura en apoyos de maquinaria en operación; J.3.1(b) admite el ajuste sin juego solo si el aflojamiento por vibración no es condición de proyecto; CIRSOC 305 Comentarios C4.1 y C4.2 dicen lo mismo. Ninguna norma acepta una traba como reemplazo del pretensado. Para pretensarla hacían falta buje o bulón calibrado con agujero escariado (mecanizado de terceros, descartado). Reemplazada por la grapa pretensada (D-87). |
| Grapa con suplemento de 3 chapas de 6,35 soldadas entre sí (B v2) | Fede 11/12: demasiada soldadura y material. Reemplazada por suplemento ¾″ de una pieza y grapa ½″, sin soldar (B v4) |
| Bulón M20×60 en la grapa (un solo largo en toda la estructura) | El apriete de la B es 52,45: hace falta ≥ M20×70. Solo entraría con grapa 6,35 de ≈130, sin arandela bajo la cabeza y 1,9 de rosca afuera (depende de EN 1090-2, no disponible) |
| Asiento del fijo de 100×200 (D-72) | 10 dic: el STEP final y D-75 usan 94×200 en los 22 apoyos |
| Cinta–puente: todos los apoyos fijos pretensados (1 bulón en los móviles) | Si no desliza: larguero de la cinta 3,29 (V19_V2_Fijo); si desliza: unión pretensada deslizando con carga alternada, fuera de ISO §6.3 y CIRSOC 305 C 4.3 (11/12) |
| Cinta–puente: bulón pretensado con buje / bulón calibrado (escariado) | Mecanizado y tolerancias finas de terceros, costo (Fede 11/12) |
| Sujeción barra del carro: bulón vertical desde abajo (opción 2) | No entra: por la garra solo cabe del lado interior y la rosca M12 sale 3,1 mm por el costado de la barra; agujerea el ala del HEB (fatiga 0,93) y rosca el SAE 1045 (lo roscado es F-36). D-TR19, 14/12 |
| Sujeción barra del carro: soldadura barra–HEB (opción 3) | SAE 1045 fuera de CIRSOC 304 tabla 3.1: EPS a calificar con ensayos (el proyecto no admite ensayos); precalentamiento; barra no reemplazable. D-TR19, 14/12 |
| Unificar la fatiga de barras Rev. 9 con la Rev. 3 de la otra sesión (HILOS §1, punto 1) | Fede, 9 dic: se calcula todo desde cero (D-54) |
| Ciclos de la Rev. 7/8: 5,2e5 barridas en 130 locaciones y 1,3e7 entradas a la pila; clase B para la barrida y C para la entrada (Rev. 7) | Reemplazados por la cuenta de D-52 (vida 5 años, D-38, HTML de secuencias): 7,28e5 sumados → clase C |
| 168 eventos por locación (2 dic) | El HTML de secuencias trae 210 (5 pozos × 42); Fede eligió usar el HTML (D-52) |
| Chaflán recto a 60° en los extremos libres de R-ALA y cartelas (ISO 341) como arreglo recomendado | Verifica por ISO (0,93) pero el control CIRSOC queda en categoría E con 1,01; se recomienda el radio R > 50 mm (fatiga de barras Rev. 9) |
| Carro: 2 motrices del lado z = +750 (una sola testera) | Fede quiere motor en las dos testeras (14 dic); reemplazado por 4 motrices, 2 por testera (D-TR20). Verificaba (μ 0,067 / 0,059). **Vuelve a ser lo vigente desde el 18–22 dic (D-TR60): el plano eléctrico admite solo 2 motores.** |
| Carro: 1 motor por testera, misma X y Z opuestas | No verifica la adherencia: rueda motriz del riel z = −750 con 8 kN, μ 0,253–0,288 > 0,25 en traslación; frenos al excavar 0,96–1,91 (14 dic). |
| Carro: frenos al excavar contando solo los 2 del lado +750 con F_E/2 (232 N·m) y giro sumando valores absolutos (3,93 kN) | Revisión independiente (14 dic): no es conservador; riel por riel da 584 N·m y el giro con signo 5,49 kN (D-TR20 actualizada). |

## Unión cinta–puente y bulones del puente
| Descartado | Motivo |
|---|---|
| Asiento y chapa vertical ½″ en los 20 deslizantes (D-75) | Sobrados con la grapa: pasan a ¼″ y ⅜″ (D-99, costo) |
| Chapa vertical ¼″ en los deslizantes | Fatiga del pie de los filetes G8 = 1,25 |
| Grapa ⅜″ | El filete de 8 (mín. por el suplemento ¾″) no entra en el borde de 9,5 (máx. t − 2) |
| Filete 5 en los deslizantes y 6 solo en los fijos (D-69) | D-102: filete mínimo 6 en toda la unión donde el espesor lo permite (Fede, 14 dic) |
| M20×60 10.9 en todo el puente, con agujeros sin rosca en la testera (D-21) | D-114 (Fede, 15 dic): M20×45 en las bridas, M20×50 en el empalme del riel y M20×60 en las pasantes, EN 14399-4. El ×60 obligaba a agujerear la testera y su caña lisa hace tope en las chapas roscadas |
| Mantener la grapa y pausar la antivibración de los deslizantes (D-UC1, 22 dic) | D-UC2 (Fede, 25 dic): se usará un clip comercial |
| Fila intermedia de dos M20 en cada llave superior ES/HS (UA-2) para cumplir la separación de AISC J3.6(a) | D-131 (Fede, 22 dic): se deja la disposición del CAD; apartamiento aceptado |
| Bulones M20 del puente EN 14399-4 con arandela EN 14399-6 (D-114) | D-CR17 (Fede, 24 dic): se dejan ISO 7412, 7414 y 7416, como en la Toolbox y la lista de materiales. Los largos de D-114 siguen |
| Nervios AS-N de 6,35 × 50 × 50 bajo el asiento de M646 y M647 | 24 dic: chocan con la arandela y con el filete del poste. Reemplazados por el asiento de 12,7 mm (D-138) |
| Asiento P1B de 9,53 mm en M646 y M647 | 24 dic: con el brazo real de 28 mm da 1,14 a fatiga. Reemplazado por 12,7 mm (D-138) |

## Materiales
| Descartado | Motivo |
|---|---|
| Tubos sin costura IRAM-IAS U 500-218:2004 grado I (Fy 205, Fu 310), parte de tubos de D-94 | D-119 (Fede, 18 dic): los tubos son con costura, desde chapa laminada en caliente; rige IRAM-IAS U 500-2592 TE-20 |

## Carro: regulación de la punta del redler (Fede, 18 dic, D-CR3)
| Descartado | Motivo |
|---|---|
| Rev. 1 (pivote arriba, colisos y tornillos abajo), E (corredera ±65), E+ (ventana larga ±104), F (gato de husillo ±156), H (traslación con guías ±100), B (lainas ±43), C (tensor ±43, pivote arriba) | El pivote va en el agarre inferior y se regula en el superior (D-CR1 corregida 17 dic). Quedan pistón y tensores, y A (colisos + empuje) como única mecánica. Siguen en el selector del visor del artefacto como «Descartadas 18/12». |
| Nervios EN1-N en el pivote del redler (4 de 9,53 × 32 × 50 por pivote, larguero 40 mm más largo) | 24 dic: caen sobre el radio de esquina del larguero y no resuelven la placa EN2, que tampoco verifica. Reemplazados por EN1 y EN2 de 25,4 mm F-36 (D-CR19) |
| Pivote del redler con EN3 corrida y taco EN3–EN2 de 15,88 mm | 24 dic: el taco no toma el empuje según el eje (1,28 a 1,42), y limita el giro. Reemplazado por el pasador soldado a EN2 (D-CR19) |

## Traslación, riel y topes del carro (14–22 dic)
| Descartado | Motivo |
|---|---|
| Tope-grapa con 2 M12 y caras granalladas (μ 0,5, ISO t.12; 24 agujeros, rozamiento 0,72) | Verificaba, pero suma el granallado: se mantienen 3 M12 sin tratamiento (Fede, 15 dic) |
| Tope-grapa con 2 M12 sin tratamiento | Rozamiento 1,19 |
| Tope-grapa con M16 | Borde mínimo 22 (AISC J3.4M) lleva la chapa a 44 de alto, sobre la pestaña de la rueda (42,75) |
| Chapas del tope-grapa cortadas del tubo 120×120×6,35 (Fy 205) | Flexión de la chapa 0,99 y fatiga del filete 1,23 |
| Topes ⅝″ con bisel HV de 10 mm de un solo lado (D-TR37) | Verificaba (fatiga 0,66), pero el comentario de AISC 360-22 J2.1b desaconseja el bisel parcial de un lado con giro sobre el pie, y el talón de 5,9 no cumple la «K-weld» de la ISO t.9. Reemplazado por el doble bisel de 6,5 (D-TR39, 15 dic). |

| Decisión reemplazada | Qué era | Motivo |
|---|---|---|
| Topes ⅝″ con un solo filete exterior (6) | Con AISC J2.2b(c) en las puntas y brazo e = b no verifica (AISC 1,04, fatiga 1,72–2,15). Reemplazado por filete perimetral (D-TR35). | 15 dic 2026 |
| Tope cuadrado 1″ | No entra sobre el ala del HEB (31,4 mm libres) y suma costo y peso (Fede, 15 dic). | 15 dic 2026 |
| Topes ⅝″ con filete perimetral (exterior 6, interior 5, luz 6) | El filete interior queda en el camino de la barra: la barra apoya primero sobre la soldadura y la levanta (revisión independiente, 15 dic). Reemplazado por bisel HV exterior (D-TR35). | 15 dic 2026 |
| D-TR34: fatiga del filete del tope ⅝″ con K3 | Reemplazada por D-TR35/D-TR36: el tope ya no lleva filete longitudinal (bisel HV, caso 451 K4). | 15 dic 2026 |
| Topes ⅝″ con bisel HV de 12,9 mm (talón 3) | Verificaba (fatiga del bisel 0,40), pero exige más amolado y soldadura. Reemplazado por bisel de 10 mm (D-TR37, fatiga 0,66). Bisel de 9 mm: 0,81, sin margen. | 15 dic 2026 |
| D-TR44 (15 dic) | Topes ⅝″ en pares cada 500 mm desde 150 mm de la junta central, tope-grapas en 150, 5150 y 10 650 | Reemplazada por D-TR46 (15 dic): cotas distintas en cada punta rompían el patrón; Fede pidió un solo patrón desde la mitad y paso de 1000 mm. El paso de 500 no salía de ningún cálculo. |
| D-TR45 (15 dic) | Garra del puente colgada de un bulón M20 con buje en ranura, roscado en placa F-36 de 1¼″ soldada al frente de la testera; C de PL 1″ 140 × 129 | Rechazada por Fede (15 dic): demasiado grande y «no se permiten bujes». La garra se mueve con la testera, guiada por las pestañas: no necesita flotar. Reemplazada por D-TR47. |
| D-TR46 (15 dic) | Patrón de 1000 mm desde la mitad (5450) de una media barra de 10 900; tope-grapas en 450, 5450 y 10 450 | Reemplazada por D-TR48 (16 dic): el CAD del responsable fija la media barra en 10 800 y el patrón en 1212,5 mm con tope-grapas en 250, 5400 y 10 550. |
| Tope del carro con amortiguador PU (8 dic, memoria del carro Rev. 4) | Placa de choque PL 1″ 120 × 257 con nervio sobre el HEB y amortiguador de poliuretano Ø100 × 100 en cada testera, 60 kN | Reemplazado por D-TR49 (16 dic): a menos de 0,5 m/s la ISO §3.3.7 no pide efecto paragolpes; la barra ya no apoya contra la placa (termina 100 mm antes de la punta del HEB, D-TR48). |
| Tope del carro de chapa maciza 1¼″ (D-TR49, 16 dic) | Chapa F-24 1¼″ × 120 × 255 soldada con z8 a la punta del HEB 120; flexión 0,61 | Reemplazada por D-TR52 (16 dic): una pieza gruesa es tosca para producción; chapa ¾″ con dos cartelas ½″, como los postes del tope del puente. |
| Tope del carro con dos cartelas ½″ laterales (D-TR52, 16 dic) | Chapa ¾″ con dos cartelas ½″ a 10 mm de los bordes, sobre el ala del HEB | Reemplazada por D-TR53 (16 dic): la compresión de las cartelas caía sobre las puntas del ala, lejos del alma (la flexión de las puntas del ala no verificaba, ≈ 1,24); una cartela central ¾″ apoya sobre el alma y es una pieza menos. |
| Tope del carro soldado al contorno de la punta del HEB (D-TR49/D-TR52, 16 dic) | Chapa en la cara de la punta del HEB 120, 120 sobre el ala y 15 bajo el ala inferior, filete z8 en el contorno | Reemplazada por D-TR53 (16 dic): la rueda llegaba a 70 mm del final de la barra; el tramo sin barra de 100 mm es para el tope, así la rueda nunca se acerca al borde. |
| Garra del puente con bulón M24 roscado en placa (D-TR56, 21 dic) | Placa 1¾″ F-36 roscada M24 soldada al frente de la testera; bulón M24×80 10.9 con tuerca de traba; C ¾″ | Reemplazada por D-TR57 y D-TR58 (21 dic): la rosca hecha en taller en la placa se barría antes que el bulón (D-TR50) y la tapa recibía el momento; después, la C ¾″ y el M24 no verificaban con F_z y la envolvente. |
| Carro con 4 motores, 2 por testera (D-TR20, 14 dic) | 4 motorreductores Lentax F1T3 0,75 kW | Reemplazada por D-TR60 (22 dic): el plano eléctrico admite solo 2 motores. |
| Cargas RISA V19_Roz en traslación (D-TR31) y punta apoyada en las garras (D-TR42) | 7 posiciones, carro anterior, BLC 25 = 22,5 kN por punta | Reemplazadas por D-TR61 (22 dic): RISA V22 con el carro nuevo y la punta sin apoyar (D-CR7). |
| Garra del carro PL 1″ con patín de 500 (15 dic) | Gancho dimensionado para 44,8 kN | Reemplazada por D-TR63 (22 dic): con V22 el tiro es de 4,4 kN. |
| Garra antivuelco del puente (D-TR43, D-TR56 a D-TR58; memoria `garra-puente/rev-0`) | Chapa en C bajo la cabeza del A75, colgada de un bulón al frente de la testera | Eliminada por Fede (28 dic, D-TR68): con V22 ninguna rueda del puente se levanta; la menos cargada apoya con 23,3 kN. Se retoma solo si una corrida nueva da levantamiento. |
| Riel ASCE 50, 55 o 60 con clip soldable en el carro (D-TR64, 22 dic) | Reemplazar la barra □2¼″ sobre el HEB 120 | Descartado por Fede (22 dic): ningún clip relevado entra en el ala de 120 mm; con placas soldadas la fatiga da 1,56 y 1,02 y la garra choca. Memoria `riel-asce-carro/rev-0`. |

- **Garra del puente: montura de dos mordazas en J con bulón M20 transversal al riel (15 dic).** Descartada por la revisión independiente: el bulón atraviesa la mordaza por el canto (agujero de 22 en chapa de 25,4: 1,7 mm de pared), no es fabricable; además faltaba el equilibrio del momento de cada mordaza. Se rehace con el agujero perpendicular a la chapa (bulón paralelo al riel).
- **Pared de tubo bajo chapa, sólo con la fuerza normal (parte de D-104, 15 dic):** reemplazado por D-153 (28 dic). El FEA de NS-2 muestra que la chapa de la diagonal carga la pared con momento: 0.63 con él, 0.48 sin él.
- **Resistencia de la pared a momento igual a Rn·L/4 (28 dic):** fórmula propia, reemplazada el mismo día por la ec. 9-32 del Manual AISC, que da unas 2.2 veces más en NS-2.
- **Grapa ½″ + suplemento ¾″ + M20×70 en los 20 deslizantes, con asiento ¼″ (D-87, D-99).** Reemplazada por el clip VA 105 (D-UC3, 28 dic): dejaba luz entre la nariz y el ala (golpe y vibración) y el asiento ¼″ volado no verificaba a fatiga en M646 y M647. Sigue descartado el clip VA 206 (no entra) y sin uso el VA K16 y el VA 205.
- **Testera del carro: motorreductor de eje macizo con soporte rígido y acople ROTEX 75 (opción B, 28 dic).** Descartada por Fede (D-CR27). Más piezas, 241 mm más ancha y pide alinear ejes.
- **Testera del carro: rueda montada directo en el eje macizo del Lentax (28 dic).** No verifica: la rueda carga 49,2 kN y la punta del F2T admite 15,8 (F4T: 38), Lentax 622 pág. 16. Cálculo: `memorias/testera-carro/rev-0/alternativas.py`.
- **Testera del carro: brazo de reacción superior en la oreja (28 dic).** Verificaba, pero empuja 5,4 kN en un solo punto y de costado al eje; Fede pidió un agarre mejor. Reemplazo propuesto: brida con 4 bujes de goma.
- **Testera del carro: F2T3 con brida y cuatro bujes de goma (29 dic).** No convenció a Fede (28 dic 19:43 ART): peso sobre el eje, muchas piezas, ajuste de 0.15 mm y cambio de rueda incómodo. Lo reemplaza el KL2 con una planchuela abulonada (D-CR34).
- **Testera del carro: eje macizo del reductor clavado en la rueda, con los rodamientos sobre el cubo (28 dic).** Rechazado por Fede (23:00 ART): el chavetero pasaba bajo el rodamiento y el eje de 100 mm no llega al centro de la rueda.
- **Testera del carro: ranura en la pared para montar el conjunto de rueda (28 dic).** Rechazada por Fede (23:26 ART). Queda un agujero redondo por pared, con alojamiento y tapa.
- **Pivote inferior del carro con placas gruesas: 25.4 mm (D-CR19) o EN2 de 28.58 mm (28 dic).** Rechazadas por Fede: no es posible ese espesor ahí. Compensaban un empuje de 51 kN que aparece porque falta una barra entre los pivotes.
- **Tubos 80×80 del carro en 4.75 mm (29 dic).** Fede eligió dejarlos en 6.35 (D-CR32). Eran 24 tubos y 55 kg de ahorro; no se corrió en RISA.
- **Carro: regulación de la punta con tensores (29 dic).** Descartada por ahora por Fede (D-CR35). No verificaba con la corrida V16 (uso máximo de barra 1.03); con el carro V18 dentro del puente (V27) da 0.92.
- **Testera del carro: planchuela de dos bulones para el reductor (29 dic).** Rechazada por Fede (D-CR39): «lo que hiciste no tiene sentido».
- **Testera del carro: soporte del reductor abulonado a la pared (29 dic).** Descartado en la revisión independiente: quedaba tan rígido que tomaba reacción de la rueda y pasaba de 0.80. El soporte sale de la garra.
- **Testera del carro: ranura del alma y diafragmas a 777.6 (29 dic).** Ya no hacen falta: fondo de 6.35 y 2260 de largo, solapado 82 con la pared.
- **Testera del carro: soporte del reductor en la misma chapa de la garra (29 dic).** Descartado por Fede (D-CR41): cada función, su pieza. Además, con el brazo corto y alto la fuerza entre soporte y eje era mayor, y los M16 de las patas no verificaban a fatiga con AISC al pie de la letra (1.40).
- **Testera del carro: soporte del reductor con brazo en voladizo, a 760 del centro (29 dic).** Descartado por Fede (D-CR42): demasiada pieza. El soporte abulonado a la pared, descartado antes por rígido, vuelve con datos nuevos: chapa única flexible, KL2 corrido 30 mm y armado sobre el reductor antes que sobre la pared; la fuerza en el eje baja de 13.4 a 11.9 kN.
- **Testera del carro: soporte del reductor en una sola chapa plegada, sin nervios (29 dic).** Verificaba; Fede prefiere la versión soldada con nervios (D-CR43).
- **Testera del carro: nervios de 40 o más bajo el soporte del reductor (29 dic).** Los M16 de las patas pasan de 0.80 a fatiga (0.90 con 40 mm y 1.08 con 50 mm).
- **Testera del carro: cara vertical fina de 6.35 en el soporte del motor (29 dic).** Rechazada por Fede («no me convence para nada»). El problema era el eje suelto a lo largo, no la chapa.
- **Testera del carro: láminas de ajuste bajo el alojamiento (29 dic).** Rechazadas por Fede: complican el armado. Se sujetan los dos rodamientos y listo (D-CR52).
- **Testera del carro: un rodamiento suelto, o los dos con juego libre extra (30 dic).** El motorreductor va apretado al eje y abulonado: el empuje que el eje no entrega a los rodamientos va al soporte. Con el del motor suelto recibe 5.6 kN, repartido con el rodamiento de la punta, y la chapa del soporte no verifica (0.87 a resistencia; 1.12 en el control con oblicuidad). Los 7.9 kN informados antes eran el empuje total. Con 0.2 mm de juego libre se había estimado de 4.7 a 7.9 kN, sin recalcular con el criterio vigente.
- **Testera del carro: disposición fija y libre, o flotante, de los rodamientos (30 dic).** SKF las indica para rodamientos oscilantes, pero el motorreductor va abulonado al cajón y también sujeta el eje. A fatiga, el soporte da 0.78 con los dos sujetos, 1.07 con uno fijo y otro libre, y 1.38 en flotante. Engrosar la chapa del soporte empeora el resultado.
- **Testera del carro: 6 M12 a 20 N·m, o M16, por alojamiento (30 dic).** Reemplazados por 8 M12 a 15 N·m (D-CR54).
- **Testera del carro: retenes con el labio hacia el rodamiento y sin tope (30 dic).** Retiene la grasa, pero no frena la arena, y el retén quedaba sujeto solo por el apriete (D-CR55).
