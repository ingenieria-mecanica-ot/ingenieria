# Control de un bulón con contacto y pretensado

**CUMPLE.** El método reproduce la respuesta conocida en pretensado, tracción, separación y deslizamiento, con dos mallas. Habilita el FEA de la primera unión abulonada (regla «un caso abulonado simple con respuesta conocida, antes de la primera unión abulonada»). Es un control del método: no verifica ninguna pieza del proyecto.

![Bulón y junta en tracción y corte](control-bulon.png)

## Caso
| Dato | Valor | Origen |
|---|---|---|
| Bulón | M20, caña lisa de 20 mm, cabeza 12.5 mm y tuerca 16 mm como discos de 30 mm | Geometría simplificada, sin rosca |
| Placas | Dos discos de 60 mm de diámetro y 12.7 mm de espesor, agujero de 22 mm | Definidos para el control |
| Pretensado | 179 kN, por enfriamiento de la caña | Valor del proyecto para uniones con fatiga |
| Rozamiento | 0.30 en la junta y bajo cabeza y tuerca | Definido para el control, no es dato de proyecto |
| Material | Elástico, E = 200 000 MPa, ν = 0.3 | Definido para el control |
| Malla | Hexaedros de 27 nodos, de 3 y 2 mm. Medio modelo por simetría | `mesh.py` |
| Programa | Code_Aster 17.4.22, contacto continuo | `caso.comm` |

## Resultados (`leer.py`)
| Control | Respuesta conocida | Malla de 3 mm | Malla de 2 mm | Tolerancia |
|---|---|---|---|---|
| Pretensado en la cabeza, kN | 179.0 | 178.95 | 178.95 | 1 % |
| Bulón menos apriete entre placas, con 6 cargas de 44.75 a 313.25 kN | La carga aplicada (equilibrio) | Coincide | Coincide | 1 % |
| Placas separadas, con 313.25 kN: fuerza del bulón / carga | 1 | 1.000 | 1.000 | 1 % |
| Placas separadas: apriete entre placas | 0 | 0 | 0 | 0.1 % del pretensado |
| Deslizando: roce / apriete en la junta | 0.300 | 0.2989 | 0.2990 | 2 % |

Entre las dos mallas, la fuerza del bulón, el apriete y el roce difieren menos de 0.1 %.

**Dato orientativo:** de cada kN de tracción, el bulón toma 0.263 kN en el FEA y 0.306 kN con las rigideces de Shigley (ecs. 8-22 y 8-24). No es un criterio de aceptación: la fórmula supone un cono de presión de 30° y no cuenta la flexibilidad de la cabeza y la tuerca.

**Alcance del corte:** hasta 0.19 mm entre placas con la malla de 3 mm (roce entre 0.2986 y 0.2992) y hasta 0.06 mm con la de 2 mm, siempre con la junta ya deslizando. Más allá no se siguió.

## Lecciones para las uniones abulonadas
1. **No usar la fricción penalizada de Code_Aster con este armado.** En un bloque simple (`bloque.comm`), con 3 000 N teóricos, dio 848 N con 15 pasos y ningún aviso; con 3 pasos dio 3 000 N. En el bulón dio 0.174 en vez de 0.30. Con multiplicadores de Lagrange (`ALGO_FROT='STANDARD'`, `COEF_FROT=100`) dio 3 000 N.
2. **La fricción de Lagrange no converge con cualquier paso.** Se prueba otro largo de paso y se registra; no se aflojan tolerancias. Al fallar se corta con error, no da un valor falso.
3. **El pretensado y la tracción se corren sin fricción**, y la fricción entra en la etapa de corte. Con fricción desde el inicio, el pretensado no convergió. En una unión real hay que justificar ese orden.
4. **Dónde entra la carga cambia la fuerza del bulón.** Con la tracción en el borde de las placas en lugar de junto al bulón, aparece palanca: 255 kN en el bulón con 233 kN aplicados. La unión se modela con sus placas completas.
