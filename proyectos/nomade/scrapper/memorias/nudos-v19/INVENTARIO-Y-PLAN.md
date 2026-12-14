# Nudos del puente (V19): inventario del STEP y plan de verificación

**Fecha:** 9 dic 2026 · **Hilo:** HILOS.md §2 (Nudos) · **Responsable:** Federico Allegri
**Estado:** inventario hecho; plan propuesto, pendiente de las respuestas del responsable. Todo "a verificar" (D-30).

## 1. Cómo se hizo el inventario

- Geometría: `cad/10.03 - Scrapper.STEP.xz` (exportado el 7 dic, D-37). Se leyó el árbol del ensamble (650 instancias, 99 piezas) con scripts propios, sin OCC: `inventario/stepinv.py` (árbol y ubicación de cada sólido), `bars.py` (eje de cada tubo por componentes principales), `nodes.py` (agrupa extremos de barra a menos de 260 mm y busca las chapas y las barras continuas que pasan) y `clasif.py` (tipo de nudo). Salida: `inventario/inventario_nudos_step.csv` (una fila por nudo, con coordenadas, barras y chapas).
- Ejes del STEP: z = largo del puente, x = transversal (líneas en ±750), y = vertical (riel HEB arriba en y = +975, cordón 120×120 abajo en y = −975).
- Control contra RISA V19: `inventario/risa.py` lee nudos, barras y grupos del modelo (`datos-risa/V19/modelo/*.r3d`). Todos los tipos de nudo del STEP tienen nudo en RISA, incluido el cruce de diagonales Pratt (20 nudos con montante, D-36).
- Para correrlo: descomprimir el STEP como `scrapper.step` en la carpeta de trabajo y correr `stepinv.py`, `bars.py`, `nodes.py`, `clasif.py` en ese orden.

## 2. Nudos soldados (126)

| Tipo | Cant. | Qué es (dónde) | Barras y chapas | Memoria hoy |
|---|---|---|---|---|
| A | 16 | Nudo inferior tipo, sobre el cordón 120×120 continuo | Columna 50×50, Pratt BC/BL, transversal TI, diagonales de piso y vertical; cartelas G8 ×2, G3, G5 ×2 | Cordones: nudos soldados Rev. 6 (V19). Pared del cordón: solo CIDECT (fuera, D-29). IDEA "Nudo 1" Rev. 3 (cargas viejas). Fatiga Rev. 7 (G8, G5) |
| B | 16 | Nudo superior tipo, bajo el riel HEB 120 continuo | Ídem arriba + rigidizador R-AL y chapa de cierre R-ALA L500; cartelas G8 ×2, G4, G5 ×2. En RISA llega además el saliente de la cinta | Cordones Rev. 6. IDEA "Nudo 2" Rev. 3 (viejas). Fatiga Rev. 7: **G8 1,13 en clase C** |
| C | 20 | Montante 50×50 bajo el riel HEB a mitad de vano, donde pasa la rueda del carro | Montante soldado al ala inferior del HEB, sin chapas | Solo el cordón del montante (Rev. 6). **Sin memoria del nudo** (ESTADO §1) |
| D | 20 | Cruce de las diagonales Pratt con el montante, a media altura | BL continua, dos medias BC, montante | Cordones Rev. 6; IDEA Rev. 3 (viejas). Pared: CIDECT 112–114 % (fuera) |
| E | 20 | Cruce de diagonales horizontales 50×50, techo y piso | CTL/CBL continua + dos medias CTC/CBC | Cordones Rev. 6; IDEA Rev. 3 (viejas) |
| F | 12 | Cruce de diagonales verticales en los planos transversales | 50×50 (8 + 2 en la junta); 80×80 en los extremos (2) | Cordones Rev. 6; IDEA Rev. 3 (viejas) |
| G | 4 | Extremo superior, sobre el riel HEB | Columna CT, Pratt BL, cruces CVCT/CVLT, transversal TS, refuerzo R (en un lado); G7, G9, G5, G6, R-ALA L300, R-AL | IDEA "Extremo superior" Rev. 3 (viejas). **Sin memoria V19** |
| H | 4 | Punta en voladizo del riel HEB | Transversal TS + saliente 50×50; R-AL, R-ALA L100 | **Sin memoria** |
| I | 4 | Pie de la columna de extremo sobre las bridas | Columna CT, Pratt BCT, cruces, saliente; placas BLT-G y BS-G, nervios N1 | Bulones: bridas Rev. 1. Soldaduras tubo–placa: **sin memoria V19** |
| J | 4 | Extremo del cordón 120×120 sobre la brida lateral | Cordón + (en 2 de los 4) diagonal de piso CBLT; BLT | Ídem I |
| K | 2 | Refuerzo 80×80 sobre la brida BSR | Refuerzo R; BSR-G, N1 | Ídem I |
| L | 2 | Junta central superior (parte soldada) | Columnas CUP, Pratt BC, TS, cruces; G1, G9, R-ALA L300, llaves ES/HS | IDEA "UP_S" Rev. 3 (viejas) |
| M | 2 | Junta central inferior (parte soldada) | Columnas CUP, Pratt BL, TI, cruces; G2, G9, chapas EI/HI en el cordón ranurado | IDEA "UP_I" Rev. 3 (viejas) |

## 3. Uniones abulonadas (7 memorias V19 de base)

| ID | Unión | Cant. | Memoria de base |
|---|---|---|---|
| U1 | Junta del larguero inferior, chapas EI/HI, 8 M20 | 2 | Rev. 5 |
| U2 | Llave superior de columnas ES/HS | 2 | Rev. 1 |
| U3 | Llave de columnas E/H | 2 | Rev. 1 |
| U4 | Empalme del riel HEB, BPJ | 2 | Rev. 1 (sin contacto 107 %) |
| U5 | Brida lateral BLT | 4 | Rev. 1 |
| U6 | Brida superior BS | 4 | Rev. 1 |
| U7 | Brida de refuerzo BSR | 2 | Rev. 1 |

En el STEP hay 144 bulones ISO 7412 M20×60, todos en estas uniones.

## 4. Datos medidos que ya contestan puntos de HILOS §2

- **Empalme del riel (punto 1):** en el STEP los dos HEB 120 terminan exactamente en z = 0,000 mm: el CAD los dibuja a tope, sin luz. La chapa BPJ-R (32 mm) y la BPJ-P (10 mm) van de z = −200 a +200. Que el contacto exista en la obra depende del corte, no del CAD (ver pregunta 2).
- **Riel del carro 2¼″:** en el STEP también termina a tope en z = 0; el registro dice luz de 6 ± 2 mm. Es una diferencia del CAD, para el hilo de Traslación o de CAD.
- **Fuera de este hilo:** postes y salientes de la unión cinta–puente (no están en el STEP; hilo §7), topes laterales del riel del carro (no están en el STEP; hilo §4), carro (hilo §5).

## 5. Plan

**Una memoria por unión**, con la plantilla del departamento, scripts nuevos y la fatiga adentro de cada una:

1. Criterios de nudos Rev. 1 (sobre criterios Rev. 0): cordones, pared de tubos por AISC 360-22 cap. K y CIRSOC 301-2018 cap. K (D-29), cartelas, ala y alma del HEB, fatiga ISO 5049-1 §7 con la asignación pieza por pieza.
2. Nudos soldados, en este orden (por riesgo): **B**, **A**, **D/E/F** (cruces), **C**, **G**, **H**.
3. Uniones abulonadas U1 a U7 revisadas, cada una con las soldaduras de sus chapas (tipos I, J, K, L y M van dentro de su unión) y su fatiga. U4 primero (107 %).
4. IDEA StatiCa con V19 como control de los tipos A, B, D, G y de la junta central.
5. Revisión independiente, handoff y PR.

Modos de falla en cada nudo soldado: cordones (ISO 5049-1 rige; CIRSOC 301/304 y Shigley cap. 9 al lado); pared del tubo por cap. K (plastificación de cara, fluencia y pandeo de pared lateral, punzonado); cartela (Whitmore, bloque de corte, pandeo); en C, H y B además el ala y el alma del HEB bajo carga concentrada; fatiga de cada pie de soldadura.

Cargas: las 14 corridas V19, fuerzas de extremo de las barras que llegan a cada nudo, con la reconstrucción por equilibrio en los nudos intermedios (`fatiga-barras/rev-9/recon.py` del hilo §1, cuando entre a main).

## 6. Respuestas del responsable (9 dic 2026, 16:01)

Pasan a `DECISIONES.md` en el handoff del hilo.

1. **Empalme del riel:** se acepta el contacto a tope, con corte (sin fresar). La luz máxima no está fijada: la propone este hilo con la verificación (bulones hasta que la luz se cierra).
2. **Precarga:** la de ISO 5049-1 (155 kN para M20 10.9). Método de apriete: el que recomiende la norma; el responsable supone torquímetro. Este hilo lo propone con su cláusula.
3. **Separación 55–56 mm de los bulones del larguero:** se registra el desvío (se verifican aplastamiento y desgarro con la separación real).
4. **Criterios de fatiga:** se aprueban (a) borde láser como corte térmico, (b) tensión en el pie del cordón y (c) ancho de Whitmore con 30° en las cartelas.
5. **IDEA StatiCa:** corre en la PC del responsable. Él arma el nudo a mano (se puede automatizar si conviene) y este hilo genera el Excel de cargas desde RISA V19.
6. **Garganta de la soldadura base roscada–testera:** la que pida la verificación (este hilo la dimensiona).

## 7. Hallazgo normativo (9 dic 2026): la pared de los tubos no tiene fórmulas en CIRSOC 301-2018 ni en AISC 360-22

Leído en la sesión (Drive, Bibliografía Técnica):

- **CIRSOC 301-2018, cap. K** (pág. K-181, PDF 235): "Este Capítulo no se ha desarrollado dado que parte de su contenido se puede consultar en el Reglamento CIRSOC 302-05 Reglamento Argentino de Elementos Estructurales de Tubos de Acero para Edificios."
- **AISC 360-22, cap. K** (16.1-157 a 16.1-164, PDF 225–232): K2.3, para tubos rectangulares con fuerzas concentradas, remite a los estados límite del capítulo J. K3.3 nombra la tabla K3.2, pero esa tabla no está en la especificación. La nota de usuario de la pág. 16.1-164 dice que la resistencia de las uniones entre tubos rectangulares sale del capítulo J y del *Steel Construction Manual*, parte 9, que no está en la biblioteca. Solo los tubos redondos tienen tablas (K2.1 y K3.1).
- **CIRSOC 302-2005** (está en Drive, .md y PDF) sí cubre lo que hace falta: cap. 8, fuerzas concentradas sobre tubos (cartelas sobre la cara del cordón); 9.4.3, nudos entre tubos rectangulares (T, Y, X, K); 9.4.4, barras de alma sobre un cordón doble Te (el riel HEB); 9.5, bridas.

Consecuencia: D-29 ("pared de los tubos por CIRSOC 301 / AISC 360-22, capítulo de uniones de tubos") no se puede aplicar tal como está escrita. Propuesta al responsable: sumar CIRSOC 302-2005 (cap. 8 y 9.4) a la tabla de normas, para la pared de los tubos, que es a donde remite CIRSOC 301-2018, con IDEA StatiCa como control.

**Decidido (Fede, 9 dic 2026, 16:09):** se suma CIRSOC 302-2005 (cap. 8 y 9.4) a la tabla de normas para la pared de los tubos, con IDEA de control. Corrige D-29; entra a `CLAUDE.md` y `DECISIONES.md` en el handoff.

## Corrección de rumbo (D-46, D-47, normas §6.8), 9 dic
- La envolvente del empalme del riel con rueda móvil (hilo de fatiga de barras) queda descartada: U4 se hace solo con las 14 corridas de RISA V19.
- `nudo-B/fatiga_G8.py` calcula el momento del riel a 0,211 m del nudo desde las fuerzas de extremo (sección no reportada): queda frenado. El 79 % pasa a pendiente; hay que pedirle a Fede la sección de reporte del HEB en el extremo de G8 (0,211 m de cada nudo B) o usar una estación reportada.
- La carga de rueda en los nudos B sale de la suma de fuerzas de extremo del reporte; se confirma contra las cargas aplicadas del reporte de RISA antes de emitir.
- D-48 (9 dic): la rueda nunca queda sobre el extremo de la ranura del riel (tope). U4 se verifica con las fuerzas de extremo de las 14 corridas tal cual; no se evalúa la rueda sobre el empalme.
