# Ejemplo resuelto: empalme abulonado del riel (cubrejunta del alma)

Unión real: empalme del riel HEB 120 en la unión central superior del puente recuperador (memoria UA-4). Sirve para ver cómo se razona un grupo de bulones: qué fuerza le llega, cómo se reparte entre los bulones y qué se verifica. No reemplaza a la memoria.

Números por código: `herramientas/calcbook/metodologia/ejemplo-bulones/ejemplo.py` (repo). Un solo estado de carga, el de mayor corte en la junta: posición «rueda izquierda, centro derecho», LC 11 (caso I), barra M643. Esfuerzos del modelo estructural, ya con $\nu$.

## Paso 1. Inventario de piezas

| Pieza | Qué es | Dato |
|---|---|---|
| Riel, tramo A y tramo B | HEB 120, alma de 6,5 mm, F-24 | Las dos barras terminan en la junta |
| Chapa exterior | ⅜″ (9,53 mm) × 70 × 400, F-24, agujeros de 22 | Cubrejunta de un lado del alma |
| Chapa interior | 1¼″ (31,75 mm) × 70 × 400, F-36, roscada M20 | Cubrejunta del otro lado; hace de tuerca |
| Bulones | 3 M20 10.9 por lado, en una fila sobre el eje del alma | A 35, 95 y 155 mm del plano de la junta |

## Paso 2. Interfaces

1. Riel A contra riel B: contacto a tope de las dos secciones.
2. Grupo de 3 bulones del lado A: une las dos chapas con el alma del tramo A.
3. Grupo de 3 bulones del lado B: ídem con el tramo B.

Cada bulón atraviesa chapa exterior, alma y chapa interior: trabaja con **dos planos de corte**.

## Paso 3. Tipo de unión

Son dos tipos del Manual a la vez, uno por cada camino:

| Parte | Tipo | Fuente |
|---|---|---|
| Contacto riel–riel | Barra comprimida terminada a tope | AISC 360-22 J1.4(b) |
| Chapas y bulones | Empalme de corte con cubrejuntas del alma | Manual AISC 15.ª, parte 10 (empalmes de corte) |

## Paso 4. Reparto de fuerzas

Cada fuerza de la junta tiene **una sola vía**:

| Fuerza en la junta | Valor | Vía | Por qué |
|---|---|---|---|
| Compresión del riel | 297,6 kN | Contacto a tope | J1.4(b): los extremos apoyan uno contra el otro |
| Momentos | menores que 0,1 kN·m | Contacto | Mientras la sección no se despegue |
| Corte vertical $V$ | 29,6 kN | Cubrejuntas y bulones | Es lo único que el contacto no pasa |

El corte cruza la junta por las chapas. Cada grupo de bulones lo recibe a una distancia $e$ = 95 mm de su centro (del plano de la junta al centro del grupo). Por eso el grupo lleva **corte y momento**:

1. Corte directo, igual en los 3 bulones: $r_p = V/n = 29{,}6/3 = 9{,}86$ kN.
2. Momento $V \cdot e = 29{,}6 \cdot 95 = 2\,810$ kN·mm. Momento polar del grupo: $I_p = \sum r^2 = 60^2 + 0 + 60^2 = 7\,200$ mm².
3. Fuerza por momento en el bulón extremo: $r_m = V e\, r_{max} / I_p = 2\,810 \cdot 60 / 7\,200 = 23{,}41$ kN.
4. Los bulones están en fila horizontal: la fuerza por momento es vertical, igual que el corte directo. En el bulón extremo se suman: $r_u = 9{,}86 + 23{,}41 = 33{,}27$ kN.

El bulón más cargado lleva 33,3 kN con un corte de 29,6 kN: **más que todo el corte de la junta**. Repartir $V/3$ es el error típico.

Método elástico del Manual (parte 7). Es el conservador; el del centro instantáneo de rotación da más resistencia y se usa solo si hace falta.

## Paso 5. Estados límite del grupo de bulones

Con $r_u$ = 33,3 kN en el bulón extremo:

| Chequeo | Capacidad | Uso | Fuente |
|---|---|---|---|
| Corte del bulón, 2 planos: $0{,}75 \cdot 470 \cdot 314 \cdot 2$ | 221,5 kN | 0,15 | AISC 360-22 J3.7, ec. J3-1, tabla J3.2 |
| Alma del riel, aplastamiento y desgarro: $0{,}75 \cdot \min(2{,}4\,d\,t\,F_u;\ 1{,}2\,l_c\,t\,F_u)$ | 80,0 kN | **0,42** | J3.11, ec. J3-6a y J3-6c |
| Chapa exterior, ídem con $l_c$ = 24 mm | 74,1 kN | 0,45 | J3.11 |

- La luz libre $l_c$ se mide **en la dirección de la fuerza**. Acá la fuerza es vertical: en el alma, del borde del agujero al ala (38 mm); en la chapa, al borde de la chapa (24 mm).
- La resistencia efectiva del bulón es la menor entre el corte y el aplastamiento o desgarro de lo que atraviesa (Manual, parte 7): 80,0 kN. Manda el alma de 6,5 mm, no el bulón.
- La chapa exterior comparte la fuerza con la interior. En la memoria se verifica con la fuerza completa, como cota segura.

Quedan fuera de este ejemplo y están en la memoria UA-4: deslizamiento con el pretensado (0,38), tracción del bulón por el corte horizontal, corte, bloque de corte y flexión de las chapas, apoyo de las secciones en contacto y barrido de rosca.

## Paso 6. Mínimos de la norma para un empalme a tope

AISC 360-22 J1.4(b) pide que el empalme, además, resista **el menor** de estos dos:

1. Una tracción igual al 50 % de la compresión: $0{,}5 \cdot 297{,}6 = 148{,}8$ kN. Reparto parejo, 49,6 kN por bulón, horizontal. Uso del alma 0,71 (el primer bulón tiene solo 24 mm libres hacia la junta) y del bulón 0,22.
2. El corte y el momento de una carga transversal del 2 % de la compresión (6,0 kN). Uso 0,03 (memoria UA-4).

Basta con cumplir el menor. El empalme cumple los dos.

## Paso 7. Comparación con IDEA StatiCa

Reporte «UP SUPERIOR», estado LE1: compresión del riel 164,0 kN, cortes de 2,6 y 1,6 kN.

| Corte por bulón | Valor |
|---|---|
| Por este procedimiento (compresión por contacto) | 1,8 kN |
| IDEA StatiCa | 25,7 a 46,8 kN |
| Si toda la compresión pasara por los bulones | 54,7 kN |

IDEA queda entre los dos extremos: en su modelo, buena parte de la compresión cruza por los bulones y no por el contacto. La diferencia no es de fórmulas: es de **camino de carga**.

Qué se hace con esto:
1. El contacto a tope es una condición de fabricación. La norma lo acepta solo si los extremos están terminados para apoyar (J1.4). Va al plano y a la inspección.
2. Sin contacto la unión no verifica: 99,2 kN por bulón y uso 1,41 en el alma con la compresión de 297,6 kN. Se informa como control, no como diseño.
3. La decisión de qué camino se garantiza es del responsable.

## Lo que enseña el ejemplo

1. Un empalme tiene tantas vías como interfaces. Primero se decide qué fuerza va por cada una.
2. El grupo de bulones recibe el corte con excentricidad: corte directo más momento. El bulón extremo manda.
3. Con los bulones en una fila, la fuerza por momento tiene la dirección del corte y se suma entera.
4. El bulón casi nunca gobierna: gobierna el agujero en la pieza más delgada, con la luz libre medida en la dirección de la fuerza.
5. Cada estado de carga cambia la dirección de la fuerza y, con ella, la luz libre que cuenta (vertical para el corte, horizontal para la tracción de J1.4).
6. Cuando IDEA y la cuenta difieren mucho, se compara el camino de carga antes que las fórmulas.

## Lectura de las cláusulas

Manual AISC 15.ª ed., parte 7 (grupos de bulones excéntricos, método elástico y resistencia efectiva) y parte 10 (empalmes de corte): leídos el 16 dic 2026. AISC 360-22 J1.4, J3.7, J3.11 y tablas J3.1M y J3.2: leídos en la sesión. Corrida «rueda izquierda, centro derecho» con contrapeso de 40 kN (Supuesto S-PN2).
