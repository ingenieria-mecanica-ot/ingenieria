# A — Puente, fatiga y testera (Nómade / Scrapper)

Síntesis de 9 memorias del proyecto de claude.ai "Laurus Fede", leídas completas el 8 dic 2026. Solo contiene lo que dicen esos documentos. Si dos se contradicen, vale el más nuevo y se anota.

**Vocabulario.** *Puente*: reticulado de 20,5 m de luz que lleva la cinta de arena y el riel del carro. *Carro*: lleva el redler (recuperador de banda con cangilones) y corre sobre el puente. *Testera*: viga con dos ruedas en cada extremo del puente, apoyada sobre el riel del piso. *Testero guía*: el que toma las fuerzas laterales (lado −X); *libre*: el otro (+X). *Casos I, II, III* de ISO 5049-1: servicio normal, servicio con cargas ocasionales y excepcional; las cargas se multiplican por ν = 1,5 / 1,33 / 1,2. *K3 / K4*: calidad del detalle soldado para fatiga (K3 = filete de calidad especial; K4 = filete común, peor). *Clase B / C*: cantidad de ciclos de carga en la vida útil (C = más ciclos). *Uso*: tensión actuante / admisible; verifica si ≤ 100 %.

**Aviso general.** Todas estas memorias son anteriores a la corrida RISA V19. Sus números valen como estado al 25 nov 2026 y quedan a recalcular.

---

## 1. Puente / estructura global

### Definido hoy
- Perfiles (cambio del 12 nov, para usar material del taller): riel del carro **HEB 120** (antes HEB 140); diagonales, transversales superiores e inferiores y pórticos extremos **80×80×6,35**; cordón inferior 120×120×6,35; montantes y cruces 50×50×4,75; transversales de la unión central 160×80×6,35; puntales nuevos riel–cinta 50×50×4,75.
- Acero F-24, límite de fluencia 235 MPa (225 MPa entre 16 y 40 mm de espesor).
- Norma que rige: ISO 5049-1:1994. Pandeo y estados no cubiertos: CIRSOC 301-2018 / AISC 360-22.
- Bulones de las uniones del puente: M20 calidad 10.9 pretensados a 155 kN.
- Condiciones de la verificación del 25 nov: soldadura de calidad especial (K3) en todos los nudos; superficies de las uniones abulonadas granalladas; garras antivuelco; control de pesos ±5 %.
- La cinta es del proveedor y queda fuera del alcance.

### Verificación
| Memoria | Rev | Fecha | Norma que rige | Qué verifica | Uso máx % | Resultado |
|---|---|---|---|---|---|---|
| Puente según ISO 5049-1 | 0 | 25 nov | ISO 5049-1 §5.3 | Tensión combinada en barras | 67 (salientes 50×50 de la cinta) | Verifica |
| ídem | 0 | 25 nov | ISO 5049-1 §5.4 vía CIRSOC 301 | Pandeo de barras | 66 (riel HEB 120) | Verifica |
| ídem | 0 | 25 nov | ISO 5049-1 §6.1 | Soldaduras, cálculo nominal | 79 (cartela sobre columna, unión central inferior) | Verifica |
| ídem | 0 | 25 nov | ISO 5049-1 §6.3 | Bulones por fricción, superficies granalladas | 58 (97 si solo se cepillan) | Verifica con granallado |
| ídem | 0 | 25 nov | ISO 5049-1 §9 | Vuelco, caso III con punta del redler apoyada | — | Las ruedas del riel z = +1900 se levantan: garras ≥ 10,6 kN por rueda |
| Estado del puente con perfiles nuevos *(memoria superada por la del 25 nov)* | 0 | 12 nov | AISC 360 (chequeo de RISA), límite 94,4 | Resistencia de barras del puente | 87,5 (transversal superior M100) | Verifica |
| ídem | 0 | 12 nov | ídem | Resistencia del carro | 54 | Verifica |
| ídem | 0 | 12 nov | — | Flecha del riel en servicio | 13,6 mm (luz/1507) | Sin cambio respecto del HEB 140 |
| ídem | 0 | 12 nov | — | Luz al piso de la punta del redler | baja 20,7 mm; sobran 1,3 mm | Verifica justo, con tolerancias provisorias |

Nota: en tres uniones (central inferior, brida lateral y superior a la testera, brida de refuerzo) el pico de tensión del modelo de elementos finitos (IDEA StatiCa) supera el admisible (hasta 148 %), pero el cálculo nominal verifica.

### Descartado y por qué
| Qué | Motivo | Fuente |
|---|---|---|
| Riel HEB 140 | El HEB 120 alcanza: la flecha casi no cambia y ahorra unos 300 kg | Perfiles nuevos, 12 nov |
| Diagonales 80×80×4,75 y transversal superior 100×100×6,35 | Se unifica en 80×80×6,35, material ya comprado | Perfiles nuevos, 12 nov |
| Subir perfiles para resolver la fatiga | Un perfil más rígido atrae más esfuerzo; con K3 no hace falta | Sintonía y fatiga, 8 nov |
| Verificar deriva (que el puente se desplace solo) | Está bajo techo y tiene frenos | Puente ISO, 25 nov |

### Pendiente
- Recalcular todo con RISA V19.
- Verificar nudos montante–riel HEB, extremo superior con refuerzo y punta en voladizo.
- Corregir desbalance de 10 a 14 kN en tres modelos de IDEA (nudo 2, extremo superior, unión central superior).
- Unificar el modelo de cargas móviles y el integrado (difieren en el pórtico extremo y en las cruces de la unión).
- Confirmar tolerancias de piso (5 mm) y de rieles (3 mm), hoy provisorias; correr el caso de solo pesos para saber cuánto baja la punta de forma permanente.
- Verificar la soldadura de los extremos de las transversales superiores M98 y M100 (corte alto).

### Contradicciones anotadas
- **Unión cinta–puente:** doble ángulo 2½″ (12 nov) → poste HEB 100 (25 nov). Vale HEB 100 dentro de estos documentos.
- **Rozamiento en bulones:** 0,30 sin granallar (memoria de la testera, 6 nov) contra 0,50 granallado (25 nov). La verificación vigente exige granallar.

---

## 2. Fatiga

### Definido hoy
- Criterio vigente (25 nov): **clase C con K3 en todos los extremos soldados**, es decir filete continuo de calidad especial, sin mordeduras ni cráteres, con procedimiento de soldadura según CIRSOC 304 e inspección visual al 100 %.
- La fatiga se calcula con el caso I sin multiplicar por ν (ISO 5049-1 §7).
- Ciclos estimados: plan de 42 etapas y 5 pads, 1,91 millones de toneladas, 5,9 t por pasada en U del redler → unos 325 000 ciclos.
- No se cambian perfiles por fatiga.

### Verificación
| Memoria | Rev | Fecha | Norma que rige | Qué verifica | Uso máx % | Resultado |
|---|---|---|---|---|---|---|
| Fatiga del puente y del carro | 2 | 25 nov | ISO 5049-1 §7 | 836 extremos de barra, clase C con K4 | 139 (refuerzos 50×50 del carro) | No verifica en 19 extremos |
| ídem | 2 | 25 nov | ídem | Los mismos, clase C con K3 | 80 | Verifica |
| Puente según ISO 5049-1 | 0 | 25 nov | ídem | Barras y nudos, clase C con K3 | 76 barras / 63 nudos | Verifica |
| Sintonía y fatiga *(memoria superada)* | 0 | 8 nov | ídem | Clase B con K3, modelo anterior | 51 | Verificaba |
| Perfiles nuevos *(memoria superada)* | 0 | 12 nov | ídem | Riel HEB 120, estimado por escala | 55 a 63 en clase B | Estimación, no corrida |

### Descartado y por qué
| Qué | Motivo | Fuente |
|---|---|---|
| Filete común (K4) en todo | 19 extremos no verifican (hasta 139 %) | Fatiga rev. 2, 25 nov |
| Montante 50×50×6,35 con K4 | Queda en 96 %; se prefirió K3 | Fatiga rev. 2, 25 nov |
| Poste cinta–puente en T armada | Sección asimétrica | Fatiga rev. 2, 25 nov |
| Clase B como criterio | La rev. 2 pasa a clase C por ser conservadora | Fatiga rev. 2 contra sintonía, 8 nov |

### Pendiente
- Datos reales de operación (toneladas por pasada, cantidad de pasadas): definen si la clase es B o C.
- Corregir en RISA los tubos 80×80 del carro: figuran con 4,75 mm y el proyecto dice 6,35 mm.
- Base de los postes cinta–puente.
- Fatiga con el modelo V19.

### Contradicción anotada
- **Clase B o C:** el 8 y el 12 nov se adoptó clase B (C solo si el redler trabaja con menos de 3,2 t por pasada). El 25 nov se verifica todo en clase C. Vale clase C.

---

## 3. Testera y traslación del puente

### Definido hoy
- **Testera comercial de 80 t** (decisión del 10 nov, confirmada el 12 nov): viga cajón 3000×400×250 mm de chapa de 15,9 mm, eje de 100 mm, rueda de 300 mm de diámetro, 4 motores de 5,59 kW (7,5 HP), uno por rueda.
- **Garganta de rueda de 100 mm** en las cuatro ruedas (ancho entre pestañas).
- **Riel del piso:** barra maciza de acero SAE 1045 con dureza ≥ 200 HB y juntas soldadas; 80×40 mm del lado guía y 60×40 mm del lado libre.
- Caja reductora 1:30, dato del proveedor del 12 nov.
- Velocidad máxima 25 m/min; operación real 8 a 10 m/min.
- Ajustes del variador: tracción limitada a unos 5 kN por rueda (20 kN en total), rampa de arranque de al menos 3 s (se recomiendan 4 s), frecuencia máxima limitada para no pasar de 25 m/min.
- Norma del sistema de traslación: FEM 2.131/2.132 (1997), que reemplazó a ocho normas usadas antes. CIRSOC 301 para el acero.
- Unión testera–puente: abrazadera propia, a fabricar con las medidas reales de la testera recibida.

### Verificación
| Memoria | Rev | Fecha | Norma que rige | Qué verifica | Uso máx % | Resultado |
|---|---|---|---|---|---|---|
| Peor caso, testera comercial | 0 | 10 nov | FEM §4-2.4 | Rueda 300 mm sobre barra, con el acero de rueda más blando | 83 guía / 90 libre | Verifica |
| ídem | 0 | 10 nov | FEM §4-1 | Eje de 100 mm (80 t), fatiga, peor acero y peor geometría | 73 | Verifica |
| ídem | 0 | 10 nov | FEM §4-1 | Eje de 80 mm (40 t), ídem | 106 | No verifica |
| ídem | 0 | 10 nov | FEM §4-2.1 | Rodamiento de bolas 6320 (80 t) | carga estática: margen 1,33 | Verifica; dura unas 22 000 h, se recambia |
| Traslación del puente | 1 | 12 nov | ISO 5049-1 §3 y §10 | Fuerza de arranque con caja 1:30 | 80 con rueda de 400 mm | Verifica |
| ídem | 1 | 12 nov | ídem | Reducción 1:10 tomada literal | — | No verifica |
| ídem | 1 | 12 nov | ISO 5049-1 §3.3.7 | Topes | — | No hacen falta (0,42 m/s < 0,5 m/s) |
| Testeras comerciales *(memoria superada en la elección)* | 4 | 7 nov | FEM 2.131/2.132 | Viga cajón de 40 t y de 80 t | 23 y 17 | Verifican |
| Testera, diseño propio *(memoria superada)* | 4 | 6 nov | FEM 2.131/2.132 | Tubo 200×200×8, rueda 315 mm, eje 100 mm | 47 viga / 77 rueda | Verificaba |

### Descartado y por qué
| Qué | Motivo | Fuente |
|---|---|---|
| Testera de diseño propio | Se pasó a comercial | Testeras comerciales, 7 nov |
| Testera comercial de 40 t | Eje de 80 mm y rodamiento de bolas no verifican en el peor caso; obligaba a modificar lo comprado | Peor caso, 10 nov |
| Testera de 60 t | Reemplazada por la de 80 t | Sintonía (8 nov) contra peor caso (10 nov) |
| Bloques de rueda Demag DRS 200 en el puente | 108 % en el caso de punta apoyada | Testera rev. 4, 6 nov |
| Riel de grúa A55, riel ferroviario, barra de acero común F-24 | La rueda no verifica o el riel se deforma bajo la rueda | Testeras comerciales, 7 nov |
| Barra libre de 63,5 mm (2½″) o de 70 mm con garganta 100 | No deja los 40 mm de juego que piden las tolerancias de FEM | Revisión normativa rev. 1, 8 nov |
| Dos ruedas motrices | La adherencia no alcanza para arrancar (margen 0,85) | Testera rev. 4, 6 nov |
| Reductor sinfín-corona y engranajes abiertos | Bajo rendimiento; desgaste con la arena | Testeras comerciales, 7 nov |
| Acero 4140 en eje con chaveta | Más sensible a la entalla: rinde menos que el 1045 | Revisión normativa rev. 1, 8 nov |

### Pendiente
- Datos del proveedor: diámetro de rueda, confirmar que 1:30 es la reducción total, ventilación del motor (trabajaría a 5–11 Hz), freno, modelo de variador, tracción máxima por rueda.
- Al recibir la testera: medir distancia entre rodamientos, largo del cubo y diámetro del eje, y rehacer la verificación del eje.
- Confirmar el entre ejes real (unos 2300 mm con la rueda dentro del cajón, contra 3000 mm en RISA) y volver a correr el modelo con peso y sección de la testera de 80 t.
- Revisar la alerta de patinaje de la planilla con las reacciones nuevas.
- Diseñar la fijación de la barra del riel a la viga de apoyo anclada al hormigón.
- Definir desgaste admitido de pestaña y salto térmico (hoy 4 mm y 15 K, supuestos).
- Confirmar a mayor resolución los coeficientes leídos de figuras de FEM.

### Contradicciones anotadas
- **Velocidad:** 20 m/min (6 a 8 nov), 30 m/min (10 nov), 25 m/min máximo (12 nov). Vale 25 m/min.
- **Vida útil:** 132 000 h, 20 años (6 a 8 nov) contra 87 600 h, 10 años (10 nov). Vale la del 10 nov, que es la que decidió la compra.
- **Accionamiento:** el 7 nov se adoptó motorreductor de eje hueco directo, de 1,5 kW por rueda. El 10 nov se decidió comprar la testera de 80 t sin otra exigencia que la garganta, y el 12 nov se calcula con los motores de 7,5 HP y la caja 1:30 del proveedor. Vale lo del proveedor; el requisito de eje hueco quedó sin efecto en los documentos.
- **Adherencia con 4 ruedas motrices:** 30,8 kN (6 nov) contra 20,9 kN (12 nov, suma por rueda con la carga mínima). Vale 20,9 kN.
- **Garras del puente:** 28,3 kN de tracción (6 nov) contra ≥ 10,6 kN por rueda (25 nov). Además, el 6 nov se decía que ninguna rueda se levantaba en los casos I a III; el 25 nov sí se levantan en el caso III. Vale el 25 nov.
- **Riel del carro citado en testeras comerciales:** HEB 140. Superado por HEB 120.

---

## Fuentes
| Documento | Rev | Fecha |
|---|---|---|
| `claude/memoria-puente-iso5049-rev0.tex` | 0 | 25 nov 2026 |
| `claude/memoria-fatiga-rev2.tex` | 2 | 25 nov 2026 |
| `claude/memoria-puente-perfiles-nuevos.tex` | 0 | 12 nov 2026 |
| `claude/memoria-traslacion-puente.tex` | 1 | 12 nov 2026 |
| `claude/memoria-peor-caso-testera.tex` | 0 | 10 nov 2026 |
| `claude/memoria-sintonia-fatiga.tex` | 0 | 8 nov 2026 |
| `claude/memoria-revision-normativa.tex` | 1 | 8 nov 2026 |
| `claude/memoria-testeras-comerciales.tex` | 4 | 7 nov 2026 |
| `claude/memoria-testera-puente-redler.tex` | 4 | 6 nov 2026 |

Las fechas de las cuatro memorias de testera salen de la fecha de carga al proyecto; el documento no trae fecha fija.

**Fuera de estos documentos.** El hilo principal registra decisiones posteriores de Fede que cambian lo de arriba y no figuran en ninguna memoria leída: postes cinta–puente en 80×80, no granallar, pieza roscada en F-36. No se incorporaron acá.
