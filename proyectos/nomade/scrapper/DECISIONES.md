# Nómade · Scrapper — Decisiones vigentes

Solo lo vigente. Lo reemplazado está en `DESCARTES.md`. Historial textual completo: `memoria-inicial/`.

| ID | Fecha | Tema | Decisión |
|---|---|---|---|
| D-01 | oct | Traslación | Accionamientos eléctricos con reductor; garras antivuelco en las dos traslaciones |
| D-02 | 30 oct | Puente | Solo testeras sobre riel, sin apoyos intermedios |
| D-03 | 12 nov | Testera | Comercial de 80 t, tal como viene; garganta de 100 mm |
| D-04 | 12 nov | Perfiles | HEB 120; 80×80×6,35; 50×50×4,75; cordón 120×120×6,35 |
| D-05 | 13 nov | Bridas | Placas abulonadas ⅝″; cartelas y verticales ½″ |
| D-06 | 16–17 nov | Unión central | Llaves en horquilla sin bridas, sin granallar; 8 M20 en el larguero; chapas pasantes soldadas dentro del tubo |
| D-07 | 18 nov | Bridas a la testera | Doble placa con base roscada soldada a la testera, filete de 10 mm |
| D-08 | 20 nov | Cargas | Modelo RISA con el redler integrado; desde el 7 dic, solo Drive › Datos RISA (V19) |
| D-09 | 23 nov | Empalme del riel | Bulones desde afuera, chapa interior roscada de 1¼″; se cambian chapa y bulones en cada rearmado |
| D-10 | 23 nov | Operación | Desarme mensual |
| D-11 | 25 nov | Soldadura | Calidad especial (K3) en todo; solo inspección visual |
| D-12 | 25 nov | Piso | Tosca admisible 2 kg/cm²; sin lastre; sin más corridas del modelo integrado |
| D-13 | 26 nov | Vía del puente | Riel A75; sin excavar; durmiente a medida |
| D-14 | 26 nov | Unión central | Rieles HEB a tope; no se rosca nada más |
| D-15 | 26 nov | Riel del carro | Macizo □2¼″ sobre el HEB 120 |
| D-16 | 26 nov | Carro–redler | El carro se adapta a la unión del fabricante |
| D-17 | 25 nov–2 dic | Contrapeso | Hormigón regulable, canasto soldado al carro |
| D-18 | 27 nov | Cinta–puente | Postes 80×80, saliente 50×50, misma unión en todos los apoyos (confirmado 9 dic, D-62) |
| D-19 | 1 dic | Roscas | Nunca se acepta el barrido; factor grande; área nominal |
| D-20 | 1 dic | Rueda–riel | Solo ISO 5049-1 + FEM 2.131/2.132; Shigley de control |
| D-21 | 1 dic | Bulones | M20×60 10.9 en todo el puente; agujeros sin rosca en la testera |
| D-22 | 1–2 dic | Topes | Fin de vía apretado al A75; riel del carro con cuadrado ⅝″ |
| D-23 | 4 dic | Cinta–puente | Retención con M20 sin pretensar en agujero ovalado; 2 apoyos fijos pretensados. Clase de fatiga: ver D-49 |
| D-24 | 7 dic | Cinta–puente | Se mantienen las cubrejuntas |
| D-25 | 7 dic | Riel del carro | Tiene que ir sujeto, no simplemente apoyado |
| D-26 | 7 dic | Material | Toda pieza roscada F-36; todo lo demás F-24 |
| D-27 | 7 dic | Uniones | Orden: ISO 5049-1, después CIRSOC/AISC, Shigley de control; una memoria por unión |
| D-28 | 8 dic | Vía | No se hace ensayo de placa en la tosca |
| D-29 | 8 dic | Uniones | CIDECT 3 y 8 salen como criterio. La pared de los tubos se verifica por CIRSOC 301 / AISC 360-22 (capítulo de uniones de tubos) |
| D-30 | 8 dic | Todo | Todo lo calculado queda "a verificar" hasta recalcular con RISA V19 bajo las normas de trabajo 2.0 |
| D-31 | 9 dic | Cargas | Las 14 corridas RISA V19 se guardan comprimidas en el repo (`datos-risa/V19/`): es la copia que leen los hilos. Excepción a normas §14.1; el original sigue en Drive (D-50) |
| D-32 | 9 dic | Modelo RISA | Las 14 corridas V19 son con P-Delta y sin barras que trabajen solo a tracción. No se superponen ni se escalan combinaciones |
| D-33 | 9 dic | Modelo RISA | Las posiciones «RUEDA IZQ – CENTRO DERECHO» y «RUEDA DER – CENTRO IZQUIERDO» son posiciones adicionales del carro, agregadas para buscar un caso más crítico. Entran en la envolvente y en el ciclo de fatiga |
| D-34 | 9 dic | Fatiga | El redler vuelve vacío: cuando el puente retrocede no queda arena que rascar. La traslación del puente (entrada a la pila) cuenta como ciclo de fatiga del puente |
| D-35 | 9 dic | Fatiga y nudos | Dos hilos separados: fatiga de barras del puente, y fatiga más verificación completa de todos los nudos |
| D-36 | 9 dic | Geometría | Tubos 50×50: espesor 4,75 mm (el 4,8 del STEP es de modelado). El cruce de diagonales va soldado en todo el perímetro, como en el CAD |
| D-37 | 9 dic | CAD | STEP de referencia en `cad/` (exportado el 7 dic) |
| D-38 | 9 dic | Traslación | Entrada a la pila: por cada barrida el puente hace 1 arranque hacia adelante (ataca la pila) y 1 hacia atrás; el redler se reposiciona y el puente vuelve a atacar. Son 2 movimientos del puente por barrida (≈ 1,04 × 10⁶ en la vida). El carro hace un movimiento en U a lo largo del puente |
| D-39 | 9 dic | Testera | La rueda de la testera tiene Ø300 exterior (pestañas) y banda de rodadura Ø250 (coincide con el STEP «TS80 - Rueda»). FEM se aplica con la banda |
| D-40 | 9 dic | Traslación | La velocidad para el factor C1 de FEM se elige a conveniencia: se usa 25 m/min (lado seguro) |
| D-41 | 9 dic | Vía | El límite de uso de la tosca sube de 70 % a 80 %; D1 (cada 350 mm) y D2 (cada 300 mm) quedan posibles. La elección es de costo |
| D-42 | 9 dic | Riel del carro | Carga de diseño de la sujeción vertical: a priori 2 veces el peso de la barra, salvo que el carro pueda levantarla. Agujerear la barra 1045: a definir (en espera) |
| D-43 | 9 dic | Carro | Velocidad máxima del carro: 20 m/min |
| D-46 | 9 dic | Método | Verificación analítica por norma con los esfuerzos de RISA V19 tal como salen del reporte, y nada más. No se arman modelos propios para completar a RISA (rueda móvil, viga continua, superposiciones). Si falta una posición del carro o una sección de reporte, se pide la corrida de RISA. FEA solo si hace falta, después del analítico y con acuerdo de Fede. Deja sin efecto la rueda móvil del hilo de fatiga (numerada D-44 en su rama) |
| D-47 | 9 dic | Datos de entrada | Todo lo de RISA y de IDEA StatiCa sale de la carpeta de Drive `10.03-Scrapper\RISA` (Unidades compartidas › Ingeniería › Proyectos › 10-Frac-sand Silo). Es el original; cómo se lee: D-50 |
| D-48 | 9 dic | Fatiga del riel del carro | La rueda del carro nunca queda sobre el extremo de la ranura del riel HEB: ahí va un tope. Las posiciones del carro corridas en RISA V19 cubren el recorrido real; no se agregan posiciones intermedias ni se evalúa la rueda sobre ese extremo. Cierra el hallazgo H-01 de la revisión independiente de la fatiga de barras Rev. 9 |
| D-49 | 9 dic | Fatiga | La clase de fatiga (grupo de ISO 5049-1) no se supone: se determina analizando el funcionamiento real del equipo (ciclos y movimientos de D-34 y D-38) con la cláusula de la norma leída. Vale para barras, nudos y la unión cinta–puente. Reemplaza la "clase B" de D-23 y la "clase C" usada en la fatiga de barras |
| D-50 | 9 dic | Datos de entrada | Se lee de donde mejor pueda leer Claude: si el dato tiene copia en el repo (`datos-risa/V19/`, `cad/`, memorias), se usa la copia; lo que no está en el repo (IDEA StatiCa, otros archivos de RISA) se lee de la carpeta de Drive de D-47, y si se usa se anota archivo y fecha. Si la copia y el original difieren, manda Drive y se avisa |
| D-60 | 9 dic | Cinta–puente | Fatiga de la unión en clase C (ISO 5049-1 §7.2.1): ve los mismos ciclos que las barras (Fede) |
| D-62 | 9 dic | Cinta–puente | Chapa vertical de ½″ en los 22 apoyos, como en producción: con el rango real de la fuerza transversal de RISA (κ ≈ 0,77) la del fijo verifica a fatiga (0,40). Par fijo en la punta (M306/M308), como en RISA (Fede) |
| D-63 | 9 dic | Normas (todo Nómade) | ISO 5049-1 + CIRSOC; pared de tubo bajo cargas concentradas por CIRSOC 302-2005 cap. 8; AISC solo para pasar a ISO + CIRSOC los resultados de IDEA; Shigley como comparación final; todo problema con propuestas simples que no rediseñen lo que está en producción (Fede). Es la misma regla que D-51 de la rama de fatiga de barras: unificar al mergear |
| D-64 | 9 dic | Cinta–puente | Planos: Claude entrega piezas, tabla de soldaduras, notas y croquis (`memorias/union-cinta-puente/rev-3/planos-notas.md`); Fede dibuja en las hojas Laurus de SolidWorks (Fede) |
| D-65 | 9 dic | Factores (todo el puente) | No se re-corre RISA. V19 se usa tal cual con el Método de Análisis Directo de la AISC activo (Adjust Stiffness = Yes (Iterative): 0,8·EA, 0,8·τb·EI) y sin cargas nocionales (las combinaciones solo llevan ν de la ISO). Se declara en cada memoria (S-U08). Todo factor que aplique se informa y cada verificación muestra el factor de seguridad global final (Fede) |
| D-66 | 9 dic | Factores (todo el puente) | Cada norma con sus factores, sin mezclarlos: ISO 5049-1 rige con esfuerzo ×ν contra la resistencia sin dividir (sin φ); CIRSOC/AISC (e IDEA) como control con φ·Rn de esa norma, informando también el uso sin φ; cada verificación cierra con el factor de seguridad global limpio (resistencia / esfuerzo sin ν). Regla escrita en el CLAUDE.md del Scrapper (Fede) |
| D-67 | 9 dic | Cargas (todo el Scrapper) | Corridas finales de RISA: **V19_V2**, contrapeso 35 kN (Drive `10.03-Scrapper\RISA\Reportes\V19_V2`). Sin diagonales 50×50 en los postes de la cinta, postes con la columna correcta y perfiles del carro corregidos. Reemplazan a V19 en todas las verificaciones; la de 40 kN no está prevista (Fede puede correrla después). Reemplaza la fuente de cargas de D-31 |
| D-68 | 10 dic | Factores (todo el Scrapper) | En toda verificación de barras se suma el code check de RISA (AISC 360-22 LRFD) como control al lado de la ISO: UC con φ, uso sin φ (UC·0,9 cuando gobierna el cap. H) y FS limpio = ν/(UC·0,9). Se declaran los factores que trae: φ, espesor de diseño 0,93·t de tubos con costura (AISC B4.2, a leer) y rigidez del DAM (S-U08). No sirve para uniones. La ISO 5049-1 sigue rigiendo; para el pandeo de barras comprimidas el φPnc del cap. E es la norma nacional que pide la ISO §5.4. Fede, 10 dic |
| D-69 | 10 dic | Cinta–puente | Filete asiento–poste **6** (en los 4 lados) en los 2 postes fijos (M306/M308); 5 en los deslizantes. Motivo: corrida de RISA con el rozamiento ISO 5049-1 §3.2.5 (V19_Roz, caso 41 ×1,33 en caso II, dos sentidos, posición RUEDA DER – CENTRO IZQUIERDO): con 5 daba 0,93 ISO / 1,03 CIRSOC (F_EXX 480 supuesto); con 6 da 0,78 / 0,86. Elegido por Fede en tarjeta. **Ampliación (Fede, 10 dic):** el filete 6 va en todo el perímetro del 80×80, esquinas R 12,7 incluidas, sin cortar el cordón (S10P): con el rozamiento μ·(N + |F_t|) corrido en RISA da 0,60 ISO / 0,59 CIRSOC (E70, S-U09 cerrado); solo en las caras planas daba 0,88 / 0,97. Así va al plano. |
| D-70 | 10 dic | Cinta–puente | Rozamiento cinta–puente por ISO 5049-1 §3.2.5 (μ = 0,25, caso II), en el asiento y en la chapa vertical (μ·(N + \|F_t\|)), corrido en RISA como caso 41 (par a cada lado de la liberación de los 20 deslizantes; ×1,33 en caso II, dos sentidos) en la posición RUEDA DER – CENTRO IZQUIERDO (V19_Roz). Sin material deslizante (Fede, 10 dic). Reemplaza a D-61 |
| D-71 | 10 dic | Cinta–puente | Bulones: **1 M20 10.9 centrado** en los 20 deslizantes (sin pretensar, en colisa horizontal; solo toma el levantamiento, uso 0,09); **2 M20 10.9 pretensados a ±60** en los 2 fijos (toman V_y y M_z como par; con el rozamiento 0,61). Elegido por Fede en tarjeta |
| D-72 | 10 dic | Cinta–puente | Fijos: asiento 100×200 y chapa vertical 80×200 de **½″** (como el CAD de hoy, sin calce) en lugar de las chapas dobles de 6,35 (soldar dos chapas es más trabajo que cortar una de ½″). Con el rozamiento de RISA las chapas quedan en 0,53 como máximo. Deslizantes: opción C (6,35 del tubo 120 + calce). Elegido por Fede en tarjeta |
| D-75 | 10 dic | Cinta–puente | **Los 22 apoyos con asiento 94×200 y chapa vertical 80×200 de ½″** (chapa láser), calce 20×180×6,35 del tubo 120 con doble filete, poste de 190,95 único, bulones a 50 del asiento (STEP UCP del 10/12 20:59). Motivo: con 6,35 la fatiga de la chapa vertical del deslizante (F6) no verifica (1,02 con ancho 200; 1,1–2,1 con anchos efectivos y contactos realistas); con ½″ verifica en todo el rango (peor 0,53). Reemplaza la opción C de D-72 para los deslizantes. Elegido por Fede ("vamos con todo de ½ salvo el calce") |
| D-76 | 10 dic | Cinta–puente | **Bulón del deslizante sin pretensar** (1 M20 10.9 en colisa) aunque la unión tiene verificación de fatiga y toma el retroceso de F_t (tracción alternada ≈ 2 MPa): interpretación de ISO 5049-1 §6.2.2 aceptada por Fede. Pretensarlo convertiría los apoyos en fijos: la corrida V19_V2_Fijo (Fede, 10/12) da en el larguero de la cinta code check 3,29 (M57) y 31 kN / 6,7 kN·m en la punta de cada poste. Se mantienen 20 deslizantes y 2 fijos (extremo H). Amplía I18-1 y D-71 |
| D-77 | 10 dic | Cinta–puente | Supuestos de cálculo de la unión **definidos por el responsable**: S-U11 (contacto UPN–chapa vertical repartido de la cara del calce al borde superior, e_c = 43,2), S-U12 (M_z del poste mitad a cada voladizo), S-U14 (peso de la cinta en el centro del calce, e_v = 31,35), S-U16 (retroceso de F_t tomado por el bulón a 50 del asiento) y S-U17 (ancho efectivo 200 de la chapa vertical; con ½″ verifica aun con 137 y contacto en el borde, F6 0,53). Pasan a cerrados en supuestos.csv. Siguen a verificar los datos que se miden o leen (S-U15 CAD, S-U18 largo de postes en RISA, S-U01/02/03/05/08, S-025). Fede: "Acepto los supuestos, dejalos bien registrados" |
| D-71/D-76 (corrección) | 10 dic | Cinta–puente | 2.ª revisión independiente: los bulones del fijo se verifican por ISO 5049-1 §6.3.2 al pie de la letra (T_a con N_a y ν_T): uso 0,84 con rozamiento (antes 0,61 con el criterio propio). La tracción alternada de servicio del bulón del deslizante es ≈ 3,3 MPa (0,82 kN), no ≈ 2; la de diseño la verifica S13t (0,05). No cambian las decisiones |
| D-78 | 10 dic | Cinta–puente (y todo el Scrapper) | Material: se usan los datos de IRAM-IAS U 500-503:2012 t.1 para F-24 (R_p0,2 = 235 para e ≤ 16; R_m = 340–470). Las tablas de la ISO 5049-1 que van por grado (t.10, t.11, t.12, t.21) se entran con la columna Fe 360, que tiene el mismo R_p0,2; se declara que el R_m mínimo de F-24 (340) es menor que el de Fe 360 (360). S-U20: arandelas de 4 mm. S-U18: diferencia de 6,35 mm en el largo de los postes deslizantes de RISA, insignificante. Fede |
