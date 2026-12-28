# Reparto de fuerzas por tipo de unión

Rev. 1 · 22 dic 2026. Complemento de la skill `verificacion-analitica` (paso 3 y paso 4).

Cómo leer esta tabla: cada tipo dice **quién lleva qué**. Las citas indican dónde está escrito; antes de aplicar la regla en una memoria se abre el texto y se lee (skill `lectura-normas`).

Fuentes: ANSI/AISC 360-22; AISC Steel Construction Manual, 15.ª ed. (2017), citado por su página impresa (parte-página); AISC Design Guide 29 (2014) y Design Guide 24 (2010). Estado de lectura al 16 dic 2026: **[L]** leído ese día en el texto; **[N]** tomado de las notas `herramientas/calcbook/metodologia/CB-xx` (lectura del 13–14 dic); **[P]** pendiente de lectura.

**[T]**: Tamboli (ed.), *Handbook of Structural Steel Connection Design and Details*, 3.ª ed., McGraw-Hill, 2017, leído el 22 dic 2026. Es un manual (fuente secundaria), escrito sobre AISC 360-16 y con ejemplos en unidades de EE. UU.: de ahí se toma el reparto; la resistencia se verifica con la cláusula de la edición vigente.

## 0. Principio común

- El reparto de fuerzas dentro de una unión es una elección de diseño, no un dato. Es válido si está en equilibrio con la carga aplicada y si cada pieza verifica todos sus estados límite con la parte que le toca. Es el teorema del límite inferior del análisis límite (Design Guide 29 §1.2 **[L]**). Vale para estados límite dúctiles.
- El Manual fija, para cada tipo, el reparto aceptado. Se usa ese. Un reparto distinto es una interpretación y la aprueba el responsable.
- La resistencia requerida de la unión sale del análisis estructural; si los ejes de las barras cargadas axialmente no concurren, se cuenta la excentricidad (AISC 360-22 J1.1 **[L]**).
- Los estados límite de cualquier tipo salen siempre de tres lugares: bulones (Manual parte 7), soldaduras (parte 8) y elementos de unión (parte 9) (Manual 12-3, 13-11, 13-14, 13-15, 10-124 **[L]**).

## 1. Tipos y su reparto

| Tipo | Cómo se reconoce | Reparto | Dónde está |
|---|---|---|---|
| **Empalme de viga o cordón con cubrejuntas de alma y de alas** | La barra se corta y sigue; chapas sobre el alma y sobre las alas | Corte: por la unión del alma, sin excentricidad. Momento: par de fuerzas en las alas, $P_{uf} = M_u / d_m$. Axial: repartida uniforme en las alas; la unión del alma puede participar si tiene rigidez suficiente | Manual 12-11, ec. 12-2a; 12-3 **[L]** |
| **Empalme solo de alma (empalme de corte)** | Una o dos chapas sobre el alma, sin chapas en las alas | Corte más su momento de excentricidad. Empalme simétrico: cada grupo toma el corte y la mitad del momento $R_u\,e$, con $e$ = distancia entre baricentros de los dos grupos. Si no es simétrico, el lado más rígido (el soldado) se lleva más | Manual 10-124 y 10-125 **[L]** |
| **Barra comprimida terminada a tope** (cordón o columna) | Extremos mecanizados en contacto | La compresión pasa por contacto. Columnas: conectores suficientes para mantener las partes en su lugar. Otras barras comprimidas: la cubrejunta y sus conectores mantienen las partes alineadas y resisten el menor de (1) una tracción igual al 50 % de la compresión requerida, o (2) el momento y el corte de una carga transversal del 2 % de la compresión requerida, aplicada en el empalme con la barra articulada. Además, la tracción que den las combinaciones | AISC 360-22 J1.4 y su nota **[L]**; Manual 13-17 (empalmes de cordón de reticulado) **[L]**; aplastamiento J7 **[N]** |
| **Grupo de bulones con excentricidad en su plano** | La fuerza no pasa por el baricentro del grupo | Corte directo repartido igual entre bulones, más corte por momento proporcional a la distancia al baricentro (método elástico, ec. 7-2 a 7-8). Alternativa menos conservadora: centro instantáneo de rotación | Manual 7-6 a 7-10 **[L]** |
| **Grupo de bulones con excentricidad normal a su plano** (ménsula) | El momento separa las chapas | Corte igual por bulón; el momento da tracción arriba del eje neutro y compresión por contacto abajo. Caso I: eje neutro fuera del baricentro, bloque comprimido de ancho $8t_f$. Caso II: eje neutro en el baricentro, más simple y conservador. Los bulones traccionados llevan además el efecto palanca | Manual 7-10 a 7-12 **[L]**; palanca 9-10 **[P]** |
| **Riostra o diagonal con cartela a viga y columna** | Cartela en la esquina entre dos barras | Método de la fuerza uniforme, con $\theta$ medido desde la columna: $\alpha - \beta\tan\theta = e_b\tan\theta - e_c$ para que no haya momento en las interfaces; $V_c = \beta P/r$, $H_c = e_c P/r$, $V_b = e_b P/r$, $H_b = \alpha P/r$, $r = \sqrt{(\alpha+e_c)^2+(\beta+e_b)^2}$. Unión existente: el borde más rígido lleva el momento, $M_b = V_b(\alpha - \bar{\alpha})$ o $M_c = H_c(\beta - \bar{\beta})$; si son igual de rígidos, se reparte minimizando excentricidades. Un solo borde soldado: caso especial 3. Cordón de la cartela: el mayor entre el pico y 1,25 veces el promedio. Ejemplo resuelto: `ejemplo-nudo-cartelas.md` | Manual 13-3 a 13-11, ec. 13-1 a 13-24 **[L]** |
| **Nudo de reticulado (barras de alma al cordón)** | Diagonales y montantes llegan a un cordón que pasa | Si los ejes concurren, solo fuerzas axiales. Si no concurren, la excentricidad da un momento que se considera en el cordón. La excepción que permite ignorar la excentricidad en extremos de ángulos (J1.7) es para carga estática | Manual 13-13 y 13-14 **[L]** |
| **Nudo de tubos (HSS)** | Tubos soldados entre sí, sin cartela | Capítulo K y Design Guide 24. Barras de alma con fuerza axial solamente. La excentricidad se ignora entre −55 % y +25 % de la altura del cordón | Manual 13-17 **[L]**; 360-22 K y DG 24 **[P]** en esta fecha |
| **Apoyo de reticulado** | Extremo del reticulado sobre columna | Si los ejes no concurren, el momento de excentricidad se reparte por rigidez entre columna, cordón y diagonal; con columna mucho más rígida, columna y unión cartela–columna se diseñan con toda la excentricidad. Fuerzas concentradas en ala y alma: J10 | Manual 13-15 **[L]** |
| **Unión de momento con chapas en las alas** | Viga a columna con chapas soldadas a la columna | Igual que el empalme con cubrejuntas: corte por el alma sin excentricidad, momento como par en las alas | Manual 12-3 y 12-4 **[L]** |
| **Unión simple de corte** (chapa simple, doble ángulo, te) | Solo se une el alma | Corte más la excentricidad que corresponda según la rigidez del apoyo | Manual parte 10 **[N]** (notas CB-02 y CB-07) |
| **Unión sin carga definida por el análisis** | El modelo estructural no hace pasar fuerza por esa unión (piezas de montaje, llaves, uniones redundantes) | Se considera una carga mínima de diseño. Valores históricos: 44 kN en LRFD y 27 kN en ASD; en piezas chicas, una carga acorde a su tamaño y uso. Qué valor se usa lo aprueba el responsable | AISC 360-22, comentario de J1.1 **[L]**; Manual 13-12 **[L]** |
| **Placa base, apoyos sobre hormigón** | — | Nota CB-04 | Design Guide 1 **[P]** |

### 1.1 Casos que completan la tabla

| Tipo | Cómo se reconoce | Reparto | Dónde está |
|---|---|---|---|
| **Riostra o diagonal con barras que no son perpendiculares** (reticulado inclinado) | El cordón y el montante forman un ángulo distinto de 90° | Método de la fuerza uniforme generalizado, fórmulas debajo de la tabla. Con $\gamma = 0$ devuelve el caso común. Programado y comprobado contra el ejemplo del libro en `herramientas/calcbook/metodologia/comprobaciones/ufm_general.py` | §2.2.2, fig. 2.20 **[T]** |
| **Borde que no puede tomar fuerza normal** | El apoyo es una pared o un alma flexible, o la unión simple del extremo no admite más corte | Caso especial 2: se lleva a cero $V_b$ y el momento que aparece lo toma el borde de la viga | §2.2.1.4 **[T]**; Manual 13-3 a 13-11 **[L]** |
| **Momento en un borde de cartela** | Queda $M$ en la interfaz después del reparto | Par de fuerzas normales $V_s = M/(L/2)$, una en cada mitad del borde. Fuerza normal equivalente para fluencia y abolladura local del alma: $N_{eq} = N + 2V_s$. El par también produce corte en la barra que recibe: se verifica | §2.2.1.4 **[T]** |
| **Ejes que no concurren en el punto de trabajo** | Desvío $e$ entre el eje de la diagonal y el cruce de los otros dos | Momento adicional $M = P\,e$. Va al lado más rígido, o se reparte por rigidez entre las barras. Llega también a las barras, no solo a la cartela | §2.2.1.8 **[T]** |
| **Empalme de cordón traccionado** | La barra se corta y trabaja a tracción | La fuerza se reparte entre alas y alma en proporción a sus áreas; en cada ala, mitad a la cubrejunta exterior y mitad a las interiores | §2.2.5 **[T]** |
| **Placa traccionada por bulones** (colgante, brida) | El bulón trabaja a tracción y la placa a flexión | Tracción por bulón más efecto palanca, con el ancho tributario de cada bulón. Si el apoyo se dobla, líneas de fluencia en el apoyo | §2.2.3 **[T]** |

$$\alpha - \beta(\cos\gamma\tan\theta - \sin\gamma) = e_b(\tan\theta - \tan\gamma) - \frac{e_c}{\cos\gamma}$$

$$r = \sqrt{\left(\alpha + e_b\tan\gamma + \beta\sin\gamma + \frac{e_c}{\cos\gamma}\right)^2 + (e_b + \beta\cos\gamma)^2}$$

$$V_b = \frac{e_b}{r}P \qquad H_b = \frac{\alpha + e_b\tan\gamma}{r}P \qquad V_c = \frac{\beta\cos\gamma}{r}P \qquad H_c = \frac{\beta\sin\gamma + e_c/\cos\gamma}{r}P$$

$\theta$: ángulo de la diagonal; $\gamma$: inclinación del montante respecto de la perpendicular al cordón; $\alpha$, $\beta$: distancias al centro de cada borde soldado; $e_b$, $e_c$: semialturas de cordón y montante; $P$: axial de la diagonal.

**Momentos de pórtico.** El manual no los suma en el diseño habitual de la cartela (§2.2.1.5 **[T]**). Si el modelo estructural da momento en el extremo de la barra, se declara cómo se trata.

## 2. Elementos de unión (chapas)

- Tracción: fluencia en área bruta y rotura en área neta efectiva; el ancho efectivo lo limita la sección de Whitmore, que se abre a 30° desde el inicio de la junta y no pasa de un borde libre (Manual 9-3 **[L]**).
- Axial, corte y momento en su plano a la vez: interacción plástica (Manual 9-4, ec. 9-1 **[L]**):

$$\frac{M_r}{M_c} + \left(\frac{P_r}{P_c}\right)^2 + \left(\frac{V_r}{V_c}\right)^4 \le 1{,}0$$

  Con $V_r/V_c \le 0{,}40$ se puede omitir el término de corte. El Manual indica que la teoría de vigas con criterio de primera fluencia subestima la resistencia de los elementos de unión (9-3 **[L]**).
- Corte, bloque de corte y compresión: J4.2, J4.3 y J4.4 (Manual 9-5 y 9-6 **[L]**).
- Chapa cargada fuera de su plano, palanca, ductilidad rotacional y rellenos: Manual 9-10 a 9-19 **[P]**. Leer antes de aplicar.

## 3. Bulones

- La resistencia efectiva de un bulón es la menor entre su corte y el aplastamiento o desgarro de su agujero; la del grupo es la suma (Manual 7-6 **[L]**).
- Largo del bulón: agarre más arandelas más el suplemento de la tabla 7-14; la punta queda al ras de la tuerca o más afuera. No se pide un sobrante mínimo mayor que cero, porque la tuerca puede trabarse en el fin de la rosca (Manual 7-3 **[L]**).
- Deslizamiento crítico: 360-22 J3.9, con $\mu$, $D_u$, $h_f$, $T_b$, $n_s$ y $k_{sc}$ cuando hay tracción (así lo aplica IDEA StatiCa; cláusula **[N]**).

## 4. Cómo usar un reporte de IDEA StatiCa o de CalcBook como referencia

- **CalcBook** resuelve un tipo por módulo, con el mismo orden: geometría, demanda (reparto) y un chequeo por estado límite con su cláusula. Sirve de plantilla de pasos y de esquemas. Tiene errores conocidos: ver `herramientas/calcbook/metodologia/README.md` §4.
- **IDEA StatiCa** no reparte fuerzas a mano: calcula el reparto por elementos finitos (chapas como cáscaras, contacto solo a compresión) y después aplica las fórmulas de AISC a bulones y cordones. Las chapas las verifica por deformación plástica (límite 5 %), no por fórmula.
- Por eso IDEA sirve para **comprobar el reparto**: se compara la fuerza de cada grupo de bulones y de cada cordón con la del paso 4. Si un grupo que la ficha da por muy cargado aparece casi descargado en IDEA, la ficha está mal.

## 5. Ejemplo de ficha: unión central superior del puente recuperador

Reporte de IDEA «UP SUPERIOR» (21 nov 2026, AISC 360-22 LRFD). Sirve de ejemplo de los pasos 1 a 4; no reemplaza la memoria.

1. **Piezas**: dos tramos de riel HEB 120 (LA, LB); cubrejunta del alma BPJ (chapas SP6 y SP7, 6 M20); llave entre columnas (chapa de 12,7 mm entre dos de 6,4 mm, 20 M20); columnas, travesaños y diagonales con sus cartelas.
2. **Interfaces del riel**: contacto a tope HEB–HEB; BPJ–alma de cada tramo; llave–columnas.
3. **Tipos**: el riel es un cordón comprimido terminado a tope con empalme solo de alma. La llave une las columnas, no el riel.
4. **Reparto**: compresión del riel por contacto; cubrejunta con el mínimo de J1.4(b) y con el corte y el momento que cruzan la junta (empalme de corte). En el modelo estructural las columnas de las dos mitades no están unidas entre sí: por la llave no pasa ninguna fuerza del análisis. Le corresponde una carga mínima (fila «Unión sin carga definida por el análisis»), a aprobar por el responsable.

Comprobación con IDEA: los 6 bulones de la BPJ llevan entre 25,7 y 46,8 kN de corte cada uno (uso al deslizamiento hasta 79,5 %); los 20 de la llave, entre 0,8 y 9,1 kN (uso hasta 15,1 %). El riel cruza por su cubrejunta, no por la llave. Un cálculo que asigne a la llave los esfuerzos del riel no representa esta unión.
