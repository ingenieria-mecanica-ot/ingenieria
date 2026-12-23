# Puente: plan de verificación completa

22 dic 2026. Procedimiento: skill `verificacion-uniones`. Orden: resistencia de todo (D-118) y después fatiga. Las 20 memorias del 15 dic **no valen como cierre**: son anteriores a las corridas V22, al cambio de material de los tubos y a la ficha de unión. Se reutilizan sus datos de geometría y sus esquemas.

## Bases
| Dato | Valor | Origen |
|---|---|---|
| Esfuerzos | RISA V23, 7 posiciones del carro, variantes Tensores y Pistón | `RISA\V23_Tensores` y `RISA\V23_Piston` (Drive) |
| Tratamiento de las variantes | Se verifica con las dos, cada chequeo con una sola corrida y combinación; se informa la que gobierna. Diferencia en el puente: hasta 1 % | Comparación de `resultados_v14_v22` (PR #42) |
| Tubos | TE-20 con costura: $F_y$ 220 (cuadrados y rectangulares), 200 (circulares), $F_u$ 310 MPa; espesor de diseño $0,93\,t$ | D-119 (PR #45) |
| Perfiles y chapas / piezas roscadas | F-24 / F-36 | D-119 |
| Soldadura / bulones | E70, filetes de 6 mm / M20 10.9 EN 14399-4 | Decisiones vigentes, D-114 |
| Norma, resistencia | AISC 360-22 LRFD; ISO 5049-1 para cargas y control | D-97 |
| Norma, fatiga | AISC 360-22 Apéndice 3; ISO 5049-1 §7 de control | D-122 |

## Preparación
1. Leer V22 con el lector común y comprobarlo contra las tablas de PR #42.
2. Pasar los materiales de `lib/base.py` a D-119.
3. Agregar a `lib/` lo que falta: metal base en cada cordón, $k_{ds}$ según J2.4, $K$ de cartela según bordes soldados, par de borde aplicado al apoyo.

## Orden de trabajo
| Tanda | Unidad | Qué hay que resolver | Modelo de IDEA |
|---|---|---|---|
| 1 | NS-2, nudo inferior intermedio | Completar el ejemplo G8 con las otras cartelas y la pared del larguero | Nudo 1: existe |
| 1 | NS-1, nudo superior intermedio | Igual, con el riel como barra que recibe | Nudo 2: confirmar a qué nudo corresponde |
| 2 | UA-4, empalme del riel | Rehacer: hoy carga con el total del riel | BUP S: confirmar |
| 2 | UA-2, llave superior | Rehacer con la ficha; falta la carga mínima | BUP S: confirmar |
| 2 | UA-1 y UA-3, junta y llave inferiores | Ficha nueva; reparto entre junta y llave | BUP I: confirmar |
| 2 | NS-10, nudos junto a la unión central | Depende del reparto de UA-1 a UA-4 | Confirmar |
| 3 | NS-7 y NS-8, nudos de cabecera | Barras de 80 y cartelas G6, G7, G9 | Extremo superior, con y sin refuerzo |
| 3 | UA-5, UA-6 y UA-7, bridas | Efecto palanca y anclaje en la testera | BLT + BS, BSR |
| 4 | NS-3, montante contra el riel | Ala del riel como pieza que recibe | Montante-HEB |
| 4 | NS-4, montante contra la diagonal | Pared de la diagonal | Cruce Pratt-Montante |
| 4 | NS-5 y NS-6, cruces | Pared de los tubos | Cruces C50 y C80 |
| 4 | NS-9, punta en voladizo | Chapas y cordones | Punta del voladizo |
| 5 | Barras | Uso de RISA V23 como control y materiales D-119 | No aplica |
| 6 | Fatiga de todo | `lib/fatiga.py`, `fatiga_nudos.py`, `fatiga_uniones.py`, `barras/fatiga.py` | Hecho (23 dic): 19 memorias emitidas; UA-5 (Rev. 4 preparada) espera las medidas definitivas de los nervios BLT-G3 (D-136) |

La correspondencia de los modelos de IDEA se toma del nombre de la carpeta; se confirma al abrir cada uno.

## Puerta de salida de cada unidad
Ficha con cuerpos libres que cierran · todos los estados límite con su cláusula leída · comparación con IDEA si hay modelo · supuestos en `supuestos.csv` · revisión independiente · memoria en PDF revisada página por página. Hasta entonces figura «a verificar».

## Abierto
1. Fatiga: calculada, con revisión independiente (23 dic). Abierto: control por FEA de la chapa G1 de NS-10 (D-134) y aceptación de la placa BLT-G (12,7 mm confirmados, D-135): la tensión máxima de servicio de BLT-G es 1,001 de 0,66 Fy (AISC 360-22, ap. 3, 3.1).
2. Carga mínima de las llaves (UA-2 y UA-3): 44 kN, pendiente de aprobación.
3. Revisión independiente de las 19 memorias: hecha (22 dic); correcciones aplicadas en la Rev. 2. La de barras la tuvo después y salió en Rev. 2 con sus correcciones; de ahí también sale la rotura del cordón inferior en las ranuras de la unión central (UA-1 Rev. 3, uso 0,67).
4. NS-8: filete de 8 mm entre BLT-G2 y la placa BLT-G, decidido (D-132) y usado en resistencia y fatiga. Falta pasarlo al plano de taller.
5. Carga de la rueda sobre el alma del riel (AISC 360-22 J10.2 y J10.3): resuelta en la memoria de barras: 70,3 kN, uso 0,40 lejos de los extremos del HEB y 0,80 en los extremos de cada tramo (J10-3).

## Puntos resueltos o abiertos del cálculo (22 dic)

- **NS-8, chapa de la diagonal Pratt contra el larguero.** El Manual AISC 15.ª, parte 13, permite repartir el momento de cierre entre los dos bordes de la chapa (ec. 13-15, 13-20 a 13-24). El momento que queda en el borde del larguero se suma en la pared (Design Guide 24, ec. K3-11). Con filete de 8 mm contra la placa BLT-G y el punto a 0,8 de la recta de equilibrio (D-132): pared 0,91, metal base de la chapa 0,87, filete 0,73. Con 6 mm el máximo era 0,98. Falta el contraste con IDEA («BLT + BS»).
- **NS-7, chapa G6 del refuerzo 80×80: nervios perpendiculares (D-130).** Refuerzo solo con axil (D-124), 98 kN con V23. Con el ancho de Whitmore recortado en forma simétrica (92 mm), el uso es 0,97 sin nervios y 0,83 con una planchuela 25×6,35×100 por cara (tramo libre de 169 a 85 mm; K = 0,7, DG 29 tabla C-1). El nervio y su cordón: 0,22 (AISC 360-22 ap. 6.2). Falta la fatiga.
- **Cobertura.** Se agregaron los 10 cruces superiores de NS-5 (y = 2200) y el cruce N527 de NS-6, cuya cuarta rama (M633) figura en RISA con el nombre de transversal.
- **Uniones con la variante Pistón.** Calculadas las siete. Mayor diferencia contra Tensores: 0,023, en la llave ES/HS (0,871 contra 0,894). En los máximos gobierna Tensores.
- **NS-1 y NS-2, pared de la columna 50×50 junto a las chapas.** La condición K1-10 (chapa de 6,35 contra 5,83 mm) no se cumple: con la chapa plastificada, la pared cortaría antes. Se verifica en su lugar el corte de la pared con la fuerza real del filete y la misma resistencia (AISC 360-22 J4.2; Design Guide 24, ec. 7-1), que da por debajo de 1. Interpretación a confirmar por el responsable.
- **NS-7 y UA-7, eje del refuerzo: resuelto (D-129).** Los 14 modelos V23 llevan el refuerzo a la testera en z = 1282 (15,3° con la vertical), como el CAD, y están corridos. Reemplazan a V22.
- **Pretensado de los M20 en uniones con fatiga: 179 kN (D-126, PR 48).** El barrido de la rosca F-36 verifica (0,77 en UA-4 y 0,71 en UA-5). Falta el par de apriete con el factor K del lote (S-B01) y declararlo como apartamiento del 70 % de la ISO 5049-1.

## Estado al 22 dic (resistencia, Rev. 1, corridas V23)

Máxima relación demanda/capacidad. Todo queda «a verificar» hasta la revisión independiente.

| Unidad | DCR | Modo que gobierna o nota |
|---|---|---|
| NS-1 / NS-2 / NS-3 / NS-4 / NS-5 | 0,73 / 0,61 / 0,33 / 0,47 / 0,36 | Rev. 2 en NS-1 y NS-2 |
| NS-6 C50 / C80 | 0,10 / 0,16 | |
| NS-7 / NS-8 / NS-9 | 0,83 / 0,91 / 0,14 | NS-7 con nervios; NS-8 con filete de 8 mm (D-132) |
| NS-10 superior / inferior | 0,86 / 0,68 | Whitmore de G5 / extremo no reforzado K1.4 |
| UA-1, junta del larguero inferior | 0,96 | Sección neta de EI sola, agujero + 2 mm. Control ISO: 0,94 con las tres chapas apretadas. Sin apriete no verifica (1,04 AISC; 1,11 ISO) |
| UA-2, llave superior | 0,04 | Carga mínima. La separación entre grupos de bulones no cumple J3.6(a) (1,46): apartamiento aceptado, D-131 |
| UA-3, llave inferior | 0,49 | Carga mínima; pared de la columna |
| UA-4, empalme del riel | 0,77 | Barrido de rosca |
| UA-5 / UA-6 / UA-7, bridas | 0,85 / 0,89 / 0,63 | UA-6: distancias a borde; rosca 0,78 |
| Barras del puente | 0,80 | Alma del riel HEB 120 bajo la rueda, en el extremo de un tramo (0,79 como barra). Tubos hasta 0,70 con 0,93·t |
