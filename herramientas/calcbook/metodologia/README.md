# Metodología de verificación de uniones — guía integral

Rev. 0 · 14 dic 2026 · Investigación (hilo CalcBook). Norma de resistencias: ANSI/AISC 360-22. Cargas, casos y fatiga: ISO 5049-1 (decisión de Fede, 13 dic 2026).

Esta guía junta lo aprendido al leer completos los 13 reportes de CalcBook (CB-01 a CB-13, datos por defecto, en Drive `02 - Bibliografía Técnica/_referencias/CalcBook/`) y las cláusulas de la norma que usan. Cada nota `CB-xx-*.md` de esta carpeta detalla un módulo. Esta guía es la forma de pensar común a todos y la base del motor propio.

Solo se citan cláusulas leídas en la sesión del 13–14 dic 2026 (lista al final). Lo que no se leyó figura como pendiente.

**Procedimiento y reparto de fuerzas por tipo de unión (16 dic 2026):** skill `verificacion-estructural` del plugin (`plugin/skills/verificacion-estructural/SKILL.md` y `reparto-de-fuerzas.md`). Esta guía queda como lista de estados límite (§3) y de errores de CalcBook (§4). El Manual AISC 15.ª ed. está en Drive (`02.01 - Normas y Reglamentos`); se leyeron las partes 7, 9, 10 (empalmes de corte), 12 y 13 que cita la skill.

---

## 1. La forma de pensar, en seis pasos

1. **Seguir la carga de punta a punta.** Se arranca en el extremo de la barra y se llega al apoyo. Cada pieza y cada costura que la carga cruza es un eslabón: barra, unión barra–chapa, chapa, unión chapa–apoyo, apoyo (ala, alma o cara de tubo). Un eslabón que no se nombra no se verifica.
2. **Fuerzas en cada interfaz antes que tensiones.** Primero se resuelve el equilibrio de la unión (método de fuerza uniforme, grupo de bulones o de cordones, palanca). El resultado son fuerzas en cada costura con su signo: H, V y M. La suma de las fuerzas en las interfaces tiene que devolver la carga aplicada (control obligatorio).
3. **Cada eslabón, todos sus modos de falla.** La lista sale de la norma, no del reporte ni de la costumbre (tabla de la sección 3). Un modo que no aplica se declara "no aplica" con el motivo (por ejemplo: "carga a compresión, no hay rotura neta").
4. **Una sola combinación por chequeo.** Cada chequeo usa los esfuerzos de una misma combinación y un mismo nudo de RISA. No se mezclan máximos de combinaciones distintas (regla de Fede, 10 dic). El resumen muestra la combinación que gobierna.
5. **Paso a paso, con la magnitud dibujada.** Fórmula → valores con unidades → resultado → referencia (norma, cláusula, ecuación). Cada paso lleva un croquis chico del mismo dibujo base con solo la magnitud de ese paso resaltada (ancho de Whitmore, área de corte, largo de pandeo, garganta). Así quien revisa ve de dónde sale cada número.
6. **Cierre con control de coherencia.** Orden de magnitud, simetría (dos caminos iguales dan lo mismo) y el modo que gobierna tiene sentido físico (lo más delgado, lo más excéntrico o lo más corto).

## 2. Qué hace bien CalcBook y qué copiamos de la forma (no del contenido)

- Resumen arriba: tabla con descripción, combinación que gobierna, demanda, capacidad, relación demanda/capacidad (DCR, *demand-to-capacity ratio*) y estado. La fila que gobierna va en negrita.
- Esquema acotado con columnas de datos por pieza y símbolos con superíndice de pieza (por ejemplo $L^{gus}$, $F_y^{brc}$).
- "Demand Calculation" separada de "Design Checks": primero se reparten las fuerzas y después se verifica.
- Cada chequeo con una cabecera en banda: título, combinación, demanda, capacidad, DCR y estado.
- La referencia normativa en cursiva debajo de cada paso.

## 3. Modos de falla por eslabón (AISC 360-22)

$\phi$ en LRFD (diseño por factores de carga y resistencia); $\Omega$ en ASD (diseño por tensiones admisibles) entre paréntesis.

| Eslabón | Modo | Ecuación | $\phi$ ($\Omega$) |
|---|---|---|---|
| Barra a tracción | Fluencia en área bruta | D2-1 | 0,90 (1,67) |
| | Rotura en área neta efectiva, $A_e = A_n U$ | D2-2, D3, tabla D3.1 | 0,75 (2,00) |
| Chapa de unión a tracción | Fluencia (área de Whitmore) | J4-1 | 0,90 (1,67) |
| | Rotura | J4-2 | 0,75 (2,00) |
| Chapa a corte | Fluencia | J4-3 | 1,00 (1,50) |
| | Rotura | J4-4 | 0,75 (2,00) |
| Chapa o barra en el extremo | Bloque de corte (todos los caminos posibles) | J4-5, $U_{bs}$ = 1 ó 0,5 | 0,75 (2,00) |
| Chapa a compresión | $L_c/r \le 25$: fluencia | J4-6 | 0,90 (1,67) |
| | $L_c/r > 25$: pandeo por flexión | Capítulo E (E3) | 0,90 (1,67) |
| Cordón de filete | Rotura del metal de soldadura, $F_{nw} = 0{,}60 F_{EXX}(1 + 0{,}5\sin^{1,5}\theta)$ | J2-4, J2-5, tabla J2.5 | 0,75 (2,00) |
| | Metal base junto al cordón | J4-3, J4-4 en el plano del cateto | según J4 |
| Bulón | Tracción o corte | J3-1, tabla J3.2 | 0,75 (2,00) |
| | Tracción y corte combinados | J3-2, J3-3a/b | 0,75 (2,00) |
| | Deslizamiento (unión de deslizamiento crítico) | J3-4, $D_u$ = 1,13 | 1,00 / 0,85 / 0,70 según agujero |
| | Tracción que reduce el apriete | J3-5a/b ($k_{sc}$) | — |
| Agujero | Aplastamiento | J3-6a (2,4 d t F_u) o J3-6b (3,0) | 0,75 (2,00) |
| | Desgarro, con $l_c$ = distancia libre | J3-6c (1,2) o J3-6d (1,5) | 0,75 (2,00) |
| Ala con carga concentrada | Flexión local del ala | J10-1 | 0,90 (1,67) |
| Alma con carga concentrada | Fluencia local | J10-2 / J10-3 | 1,00 (1,50) |
| | Abollamiento (*crippling*) | J10-4 / J10-5a/b | 0,75 (2,00) |
| | Pandeo lateral del alma | J10-6 / J10-7 | 0,85 (1,76) |
| | Pandeo por compresión (par de fuerzas) | J10-8 | 0,90 (1,67) |
| | Corte en el panel | J10-9 a J10-12 | 0,90 (1,67) |
| Placa base sobre hormigón | Aplastamiento del hormigón | J8-1 / J8-2 | 0,65 (2,31) |
| | Pernos de anclaje | J9 → tabla J3.2 y ACI 318 | — |

Reglas de detalle leídas que el motor tiene que controlar además de la resistencia:

- Separación mínima entre centros de agujeros: $2\tfrac{2}{3} d$, con luz libre $\ge d$; preferida $3d$ (J3.4).
- Distancia mínima al borde: tabla J3.4M (M20: 26 mm); para agujeros agrandados u ovalados, más $C_2$ de la tabla J3.5M (J3.5).
- Distancia máxima al borde: $12t$ y no más de 150 mm (J3.6).
- Agujeros: tabla J3.3M; agrandados solo en uniones de deslizamiento crítico (J3.3).
- Corte del bulón en uniones con largo mayor de 950 mm: $F_{nv}$ al 83,3 % (nota [c] de la tabla J3.2).
- La tracción del bulón incluye el efecto palanca (J3.7). La interacción tracción–corte puede omitirse si una de las dos tensiones es $\le$ 30 % de su admisible (nota de J3.8).
- Grupos de cordones con orientaciones distintas: J2-6, combinación 0,85 / 1,5 o centro instantáneo (J2.4).

Soldadura según AWS D1.1/D1.1M:2020 (leída, cláusula 4.4.2 y 7.13):

- Largo efectivo = largo total del cordón a tamaño completo, sin descontar cráteres (4.4.2.1).
- Largo mínimo = 4 veces el cateto; si no, el cateto efectivo no supera el 25 % del largo (4.4.2.3).
- Cordones cargados en el extremo de más de 100 catetos: factor $\beta = 1{,}2 - 0{,}2\,L/(100w) \le 1{,}0$; más de 300 catetos, largo efectivo = 180 catetos (4.4.2.5).
- Garganta efectiva: ángulo entre caras de 80° a 100°, la del cordón de 90°; de 60° a 80° o más de 100°, anexo A; de 30° a 60°, sumar la pérdida Z (4.4.2.6).
- Cateto máximo a lo largo de un borde en junta solapada: el espesor si $t <$ 6 mm; $t - 2$ mm si $t \ge$ 6 mm, salvo que el plano pida llenar la garganta (4.4.2.9).
- Cateto mínimo (tabla 7.7): $T \le$ 6 → 3 mm; 6 < $T \le$ 12 → 5 mm; 12 < $T \le$ 20 → 6 mm; $T$ > 20 → 8 mm. En estructuras con carga cíclica, mínimo 5 mm. Con procesos de bajo hidrógeno, $T$ es la pieza más delgada.

## 4. Errores que encontramos en CalcBook (y la regla que los evita en nuestro motor)

| Error en el reporte | Dónde | Regla del motor |
|---|---|---|
| Unidades mal rotuladas (kN·mm como N·mm o kN; $R_{nt}$ en "kN" que son N) | Varios | Cálculo con magnitudes con unidades (pint); el rótulo sale del valor, no se escribe a mano |
| $A_{nt}$ mal tomado en un camino del bloque de corte | CB-03 | Una sola función por camino y prueba de simetría: dos caminos espejados dan lo mismo |
| Mezcla del criterio por bulón crítico con el de grupo | CB-07 | Un criterio declarado por chequeo, nunca mezclado |
| Falta la rotura con retraso de cortante (D3, tabla D3.1) | CB-06 | Lista de modos sacada de la sección 3; un modo omitido es un error de compilación del módulo |
| Falta la flexión de la chapa en la *shear tab* | CB-07 | Ídem |
| Faltan J10.3, J10.4 y J10.5 | CB-09 | Ídem; "no aplica" con motivo escrito |
| Procedimiento de palanca incompleto | CB-11 | Procedimiento completo o el chequeo no se emite |
| Ruido numérico ($t_{req}$ = 0,0008 mm con P = 0) | CB-04 | Si la demanda es nula, el chequeo dice "sin demanda" |

## 5. Hallazgo para el proyecto: nudo A, Pratt ranurada sobre la cartela G8

La Pratt 80×80×6,35 entra ranurada sobre la cartela G8 y se suelda en la ranura. Es exactamente el **caso 5 de la tabla D3.1** (tubo rectangular con una cartela concéntrica pasante). La memoria Rev. 0 del nudo A (9 dic, CIRSOC 301/302 + ISO) no tiene la rotura de la Pratt con retraso de cortante: verifica Whitmore, bloque de corte, pandeo de la cartela y el cordón, pero no este modo.

Orden de magnitud (script en la sesión; **SUPUESTOS**: área por línea media con esquinas vivas, ancho de ranura entre 6,35 y 9,35 mm):

- $b = B/2 - t_p/2$ = 36,8 mm; $\bar{x}$ = 25,7 mm; $U = 1 - \bar{x}/l$ = 0,68 con $l$ = 80 mm.
- $\phi R_n$ = 309 a 337 kN contra $N_t$ = 89,3 kN (DER40, LC 8): uso 0,26 a 0,29.

Verifica con margen, pero falta en la memoria. Para la Rev. 1 hacen falta el área real del tubo (catálogo del proveedor) y el ancho de la ranura del plano.

## 6. Cómo arma IDEA StatiCa su modelo FEA (CBFEM)

Esto sale del anexo teórico del reporte del Nudo 1 (leído). Es la base para reproducirlo en Code_Aster:

- Chapas como cáscaras con mallas independientes, unidas por vínculos de interpolación sin masa.
- Acero elastoplástico ideal; límite de deformación plástica del 5 %.
- Soldaduras como elementos elastoplásticos en los vínculos; bulones como resortes no lineales; contacto solo a compresión.
- Hormigón como apoyo Winkler–Pasternak. Cargas en los extremos de los segmentos de barra.
- Pandeo por análisis no lineal geométrico y material (GMNA); en huecos, deformación local límite del 3 % (CIDECT DG 1/3).

En Code_Aster: cáscaras (DKT o COQUE_3D), material VMIS_ISOT_LINE, vínculos LIAISON_MAIL o RBE, discretos para bulones y contacto. Antes de usarlo en un proyecto hay que validarlo contra el Nudo 1 de IDEA.

## 7. Qué hace el motor propio (resumen para la integración)

1. Entrada: esfuerzos de RISA por barra, nudo y combinación, tal como salen del reporte (normas §6.8), más la geometría del CAD.
2. Reparto de fuerzas por interfaz, con control de equilibrio.
3. Lista de modos por eslabón (sección 3), con su cláusula; cada modo da demanda, capacidad, DCR y estado, en una sola combinación.
4. Salida LaTeX con la plantilla de la oficina: resumen con esquema y DCR, "demanda" y "chequeos", un paso por bloque con su croquis.
5. Pruebas: cada módulo reproduce los 13 casos de CalcBook (donde CalcBook está bien) y las memorias ya verificadas del proyecto.

Falta definir el esquema de factores ISO 5049-1 → AISC 360-22 (se propuso ASD, porque los casos de la ISO ya vienen ×ν). Lo decide Fede.

## 8. Pendientes de lectura

- Steel Construction Manual AISC 16.ª ed., partes 9 (Whitmore, palanca), 10 y 13: **no está en la bibliografía**. Lo que hoy citamos de la parte 9 sale de la Design Guide 29.
- Design Guide 29: ecuaciones del método de fuerza uniforme del §4.2.1, leídas en el reporte CB-01. La extracción de texto del PDF sale rota: cotejar con el PDF antes de citarlas en una memoria.
- Design Guide 1 (§3.1, placa base) y Design Guide 24 (uniones de tubos): sin leer todavía.
- AWS D1.1: tabla 4.3 de tensiones admisibles y cláusula 10 (tubulares), sin leer.

## Cláusulas leídas en esta sesión

AISC 360-22: B2, B3, apéndice 3 (encabezado), D2, D3, tabla D3.1 completa, E1, E2, E3, E4 (encabezado), J2.4, tabla J2.5, J2-6, J3.2 a J3.11 (tablas J3.1M a J3.5M), J4.1 a J4.4, J7, J8, J9, J10.1 a J10.7. Design Guide 29: Whitmore (pág. 59), $K$ = 0,5 para el pandeo de la cartela (Gross 1990, o Dowswell 2006), factor de ductilidad de la soldadura de 1,25. AWS D1.1:2020: 4.4.2.1 a 4.4.2.9, 7.13 y tabla 7.7. ISO 5049-1: §1, §4, tabla 4, §5.3 y §5.4.


## Memoria definitiva (D-95)
La memoria es lo definitivo: sin menciones de versiones, errores, iteraciones ni del proceso de trabajo (quién dijo qué, en qué sesión). Revisiones: solo Rev., fecha y alcance. Supuestos: solo los vigentes; lo cerrado pasa a dato con su fuente. El historial y lo aprendido van a `LECCIONES.md` (este directorio) y al registro del subproyecto.
