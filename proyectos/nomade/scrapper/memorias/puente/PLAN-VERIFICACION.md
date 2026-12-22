# Puente: plan de verificación completa

22 dic 2026. Procedimiento: skill `verificacion-uniones`. Orden: resistencia de todo (D-118) y después fatiga. Las 20 memorias del 15 dic **no valen como cierre**: son anteriores a las corridas V22, al cambio de material de los tubos y a la ficha de unión. Se reutilizan sus datos de geometría y sus esquemas.

## Bases
| Dato | Valor | Origen |
|---|---|---|
| Esfuerzos | RISA V22, 7 posiciones del carro, variantes Tensores y Pistón | `RISA\V22_Tensores` y `RISA\V22_Piston` (Drive) |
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
| 5 | Barras | Uso de RISA V22 como control y materiales D-119 | No aplica |
| 6 | Fatiga de todo | `fatiga.md`, con las decisiones pendientes | No |

La correspondencia de los modelos de IDEA se toma del nombre de la carpeta; se confirma al abrir cada uno.

## Puerta de salida de cada unidad
Ficha con cuerpos libres que cierran · todos los estados límite con su cláusula leída · comparación con IDEA si hay modelo · supuestos en `supuestos.csv` · revisión independiente · memoria en PDF revisada página por página. Hasta entonces figura «a verificar».

## Abierto
1. Fatiga: norma (D-122) y ciclo (D-123) en revisión en el hilo «Definir ciclos de fatiga del puente»; no se cierra hasta que concluya. Falta aprobar la tabla de categorías (`FATIGA-CRITERIOS.md` §7), pasar `lib/base.py` a los ciclos nuevos y relevar la tabla 19 de la ISO.
2. Pretensión de 155 kN frente a los 179 kN de AISC 360-22, tabla J3.1M (M20, grupo 150).
3. Carga mínima de la llave superior (UA-2).

## Puntos resueltos o abiertos del cálculo con V22 (22 dic)

- **NS-8, chapa de la diagonal Pratt contra el larguero.** Con todo el momento de cierre del método de fuerza uniforme en el borde del larguero (β = β̄), la pared del larguero daba 1,03. El Manual AISC 15.ª, parte 13, permite repartir el momento entre los dos bordes cuando son de rigidez parecida (ec. 13-20 a 13-24). Se adopta un punto intermedio de la recta de equilibrio (ec. 13-15), a 0,4 entre β = β̄ y el de excentricidades mínimas: gobierna el filete contra la placa BLT con 0,74 y la pared queda en 0,71. Interpretación a confirmar por el responsable y a contrastar con IDEA («BLT + BS»).
- **NS-7, chapa G6 del refuerzo 80×80.** El refuerzo se toma solo con axil (D-124). Chapa soldada en un solo borde, K = 1,2 (Design Guide 29): 94 kN contra 97 kN, 0,97. Verifica con 3 % de margen y sin nervios; le falta la fatiga. La brida BSR (UA-7), con el mismo criterio, baja de 0,80 a 0,55.
- **Cobertura.** Se agregaron los 10 cruces superiores de NS-5 (y = 2200) y el cruce N527 de NS-6, cuya cuarta rama (M633) figura en RISA con el nombre de transversal.
- **Uniones con la variante Pistón.** Calculadas las siete. Mayor diferencia contra Tensores: 0,023, en la llave ES/HS (0,871 contra 0,894). En los máximos gobierna Tensores.
- **NS-1 y NS-2, pared de la columna 50×50 junto a las chapas.** La condición K1-10 (chapa de 6,35 contra 5,83 mm) no se cumple: con la chapa plastificada, la pared cortaría antes. Se verifica en su lugar el corte de la pared con la fuerza real del filete y la misma resistencia (AISC 360-22 J4.2; Design Guide 24, ec. 7-1), que da por debajo de 1. Interpretación a confirmar por el responsable.
- **NS-7 y UA-7, eje del refuerzo: definido, falta la corrida (D-129).** Vale el CAD: el refuerzo llega a la testera en z = 1282 (15,3° con la vertical). Modelos V23 generados en Drive, sin correr. Con V23 se rehacen NS-7 y UA-7 y se vuelve a controlar todo el puente. Las memorias se guardan en Drive, `V_Actual\Archivos Exportados\PDF\Memorias de Cálculo\Nudos`; cada cambio sube la Rev. y sobrescribe.
- **Pretensado de los M20 en uniones con fatiga: 179 kN (D-126, PR 48).** Falta verificar el barrido de la rosca F-36 con 179 kN y el par de apriete, y declararlo como apartamiento del 70 % de la ISO 5049-1.
