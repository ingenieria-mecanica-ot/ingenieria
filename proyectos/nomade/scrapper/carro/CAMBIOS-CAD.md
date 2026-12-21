# Cambios para el CAD del carro (V3 → V4)

Fuente: `testera_final.py` / `testera_final.json` y tolva (Fede, 20 dic). Base: ensambles V3 (19 dic 23:44/23:46). Se trabaja sobre una copia V4; V3 no se toca. El **qué** lo fija este archivo; el **cómo** lo decide el chat de SolidWorks con sus reglas (si algo choca con ellas, se frena y se pregunta).

**Estado:** espesores cerrados con RISA V14 (`testera_cierre.py`, 20 dic) como dimensionamiento; falta la memoria de cálculo y la revisión independiente antes de fabricar.

Marco del carro: x = eje del riel (desde el centro del carro), y vertical, z transversal. Testera z = +750 (lado motores, afuera); z = −750 es la simétrica sin motores.

## 1. Testera (las dos, salvo indicación)

- Largo total 2875,1 mm: chapa de extremo TT-10 (⅜″) apoyada contra el lateral del bloque (cara interior en x = ±1428); hace de diafragma. Hoy ±1700. Bloques DRS sin mover (x 1080–1420, ruedas a 2500).
- Se eliminan TT-04 (ala inferior de punta), los 2 TT-05 exteriores (x = ±1428) y el tramo de almas y ala superior más allá de x = ±1428.
- Garras antivuelco (TT-11, TT-12, TT-13, 4 × TE-01) se mudan entre la columna y la rueda: x = 780–1040 (hoy 1440–1700), misma altura y misma z, misma disposición de agujeros en el alma. Sin choques con sólidos de la V3 (controlado); el motor del CAD es superficie: controlar.
- Nervios internos TT-29 nuevos en x = 0 y x = ±612,5 (bajo los tacos de columna), mismo contorno que TT-05.
- Ala superior: tramo central TT-18 de ¼″ entre x = ±950 (1900 mm) e insertos TT-18I de ½″ desde x = ±950 hasta la chapa de extremo (478 mm), soldados a tope a penetración completa. Los 4 M16 del bloque (274,8 × 65) y el taco de diagonal TT-27 quedan enteros sobre el inserto. No se usa suplemento suelto: dos chapas sin unir no trabajan como una de ½″.
- Taco de columna TT-26 de 28,6 mm (antes 22,2) para compensar el escalón de 6,35 entre inserto y tramo central: la columna queda a la misma altura.
- Taco de diagonal TT-27: 2 agujeros Ø28 sobre los M16 interiores del bloque, para llegar con la llave (sacando la brida de la diagonal). Sirve también para cambiar una rueda.
- TT-28 (22 mm, 2 piezas, solo testera z = −750, lado canasto): sin cambio.

| Código | Pieza | Cant. | t (mm) | Ancho | Largo | kg | Estado |
|---|---|---|---|---|---|---|---|
| TT-18 | Ala superior ¼″, tramo central | 1 | 6,35 | 180 | 1900,0 | 17,0 | verifica V14 (uso 0,87) |
| TT-18I | Inserto ½″ de punta (bloque y taco de diagonal), soldado a tope con TT-18 | 2 | 12,7 | 180 | 478,0 | 17,2 | verifica V14 (uso 0,93) |
| TT-24 | Alma interior | 1 | 4,8 | 220 | 2856,0 | 23,7 | HOY |
| TT-25 | Alma exterior | 1 | 4,8 | 220 | 2856,0 | 23,7 | HOY |
| TT-03 | Ala inferior entre bloques | 1 | 4,8 | 180 | 2140 | 14,5 | HOY |
| TT-05 | Diafragma, lado interior del bloque | 2 | 4,8 | 162 | 220 | 2,7 | HOY |
| TT-29 | Nervio interno (x = 0 y ±612,5) | 3 | 4,8 | 162 | 220 | 4,0 | nuevo |
| TT-10 | Chapa de extremo (hace de diafragma) | 2 | 9,52 | 180 | 237,5 | 6,4 | verifica V14 (uso 0,39) |
| TT-16 | Lateral del bloque, lado exterior | 2 | 15,88 | 208 | 355,2 | 18,4 | HOY |
| TT-17 | Lateral del bloque, lado interior | 2 | 12,7 | 208 | 355,2 | 14,7 | HOY |
| TT-26 | Taco de columna (M16 roscado), compensa el escalón de 6,35 | 2 | 28,6 | 150 | 200 | 13,5 | verifica V14 (M16 0,08; rosca) |
| TT-27 | Taco de diagonal (M16 roscado) + 2 Ø28 de acceso a los M16 del bloque | 2 | 22,2 | 150 | 240 | 12,5 | verifica V14 (M16 0,47; rosca) |
| TT-11 | Garra, placa | 2 | 15,88 | 260 | 317 | 20,5 | verifica V14 (uso 0,05) |
| TT-12 | Garra, labio | 2 | 15,88 | 82 | 260 | 5,3 | verifica V14 (uso 0,05) |
| TT-13 | Garra, suplemento | 2 | 6,0 | 35 | 260 | 0,9 | HOY |
| TT-23 | Soporte motor, base | 2 | 12,7 | 216,8 | 240 | 10,4 | verifica (uso 0,98, cota superior) |
| TT-15 | Soporte motor, asiento (sin nervios: el Lentax ocupa todo el espacio de arriba) | 2 | 15,88 | 240 | 320 | 19,1 | HOY |

Peso testera z = +750 con bloques y motores de 55 kg: 463 kg (hoy 604 en el CAD). Chapas 225 kg.

- TT-16/TT-17: agujeros laterales Ø35 de los pernos TE-03 con holgura y suplementos, para no forzar el bloque contra los M16 (holgura a definir). Orden de apriete: alinear ruedas, M16 de arriba, después laterales.
- Soporte del motor: TT-23 pasa de 22,3 a ½″; TT-15 queda en ⅝″ (HOY) y sin nervios: arriba del asiento el Lentax ocupa x 1115–1405 desde z 877 (STEP), no hay lugar para un nervio. En la V3 el fondo del Lentax (y = −136,9) pisa 5,6 mm la cara del asiento (y = −131,3): bajar TT-15 5,6 mm (TT-23 se alarga lo mismo hacia abajo).

### Agujeros de las chapas nuevas (por testera, simétricos en ±x; z desde el eje de la testera)

- TT-18: 4 × Ø20 en x = 537,5 y 687,5; z = ±45 (paso de las puntas de los M16 del taco de columna).
- TT-18I: 4 × Ø20 en x = 983,1 y 1173,1; z = ±45 (M16 del taco de diagonal) y 4 pasantes para los M16 del bloque en x = 1112,5 y 1387,5; z = ±32,5.
- TT-27: 2 × Ø28 en x = 1112,5; z = ±32,5 (acceso con llave a los M16 interiores del bloque).
- Bulones de la brida de la diagonal: M16 × 45, nunca más de 55 mm (debajo pasa el separador TE-01 de la garra; queda a 61 mm de la cara de la brida).
- Fuente de las cotas: `control_cambios_cad/CONTROL.md` (medidas del STEP V3).

## 2. Tolva del carro (10.04.01.07)

- TV1, TV2 y TV3: de ¼″ a ⅛″ (3,2 mm), mismo contorno. Sin plegados (el taller no tiene plegadora).
- Planchuela 1″ × ⅛″ de canto, soldada por afuera en el borde superior e inferior de cada pared (≈ 6 m).
- TV4 (orejas) sin cambio en ⅜″, con plaquita de ⅛″ entre oreja y pared.
- Peso ≈ 42 kg (hoy 73). Soldado: puntear todo, esquinas por afuera filete 3 mm en tramos salteados; planchuelas salteadas.

## 3. Enganches carro–redler y regulación de la punta (las dos opciones, sin elegir todavía)

Fuente: RISA V14 (20 dic) con `dim_v10.py V14` → `dim_v14.json` y `testera_cierre.py`. Punta del redler apoyada = 0 (D-CR7).

### Común a las dos

- Agarre inferior (pivote): perno Ø40 en horquilla 2 × PL 1″ (base 240 con lados tangentes al R60, tipo gusset, sobre base PL ⅝″ 160 × 280; flexión en la base 0,18) y placa de enganche PL 1″ (usos 0,2–0,7). Los 4 M20 del fabricante no alcanzan por rozamiento (1,9 T / 2,3 P): **2 topes PL ¾″ × 150 con laina**, soldados a la placa de enganche con filete z8 (2 × 150) y apoyados contra dos cantos opuestos de la placa ⅝″ del fabricante (usos 0,31–0,69).
- Agarre superior: **los mismos 2 topes PL ¾″ × 150 con laina** (los 4 M20 dan 1,33 T / 1,12 P por rozamiento; con topes 0,21–0,45). Los M20 quedan para la tracción (0,03).
- Nudo del pivote y de la diagonal 50×50 (planos P1 del artefacto): oreja EN-30 agrandada en PL 22 (15,7 kg), con el borde inferior en una sola recta que baja por dentro de la columna hasta el pie de la cartela (y 460 del STEP), diagonal ranurada 23 × 140, sin la cartela G1.
- **Agarre superior sin excentricidad (plano `agarre_superior.pdf`, propuesta 20 dic):** hoy la línea del tensor o del cilindro pasa por x 650,8, 38,3 mm afuera del plano de la torre (x 612,5): 3,5 kN·m ×ν con el pistón que RISA no ve. Se copia la idea del agarre inferior: (1) sale la EN-12 ½″ y la EN-37 1″ va directo sobre la placa ⅝″ del redler (x 625,4–650,8); (2) lengua PL 1″ en x 600–625,4 (eje 612,7), de z 160 a 330, debajo del anclaje del redler (que empieza en z 334), con el ojo en z 210; (3) chapa interior PL 1″ en x 574,6–600, z 290–330; filete z8 de la lengua a la EN-37 y a la interior en todo el largo de la EN-37 (315; uso 0,48 con el cilindro M131); (4) la oreja de la torre (EN-35) pasa a ser pasante por una ranura del tubo 50×50, centrada en x 612,5, como la EN-30. Ojo del cilindro y del tensor diagonal: z 269 → 210 (largo entre pernos 677,9 → 633,5; Moro 520–723 y tensor 1″ entran). En la opción tensores el tensor horizontal (ojo hoy en z 433) también baja bajo z 334: queda ≈ 481 entre pernos, justo en el rango del 1″ × 6″ (a confirmar). Se re-corren en RISA solo los nudos superiores; el agarre inferior no cambia.
- Orejas de la torre PL 1″ (tensores y cilindro): base 240 contra el tubo con lados tangentes al R50 (tipo gusset), filete z8 a los dos lados (2 × 240, uso ≤ 0,13). Confirmar en el CAD que los 240 entran en el tubo del nudo.
- Placas de enganche PL 1″ (los tres agarres): contorno continuo, rectas tangentes a los lóbulos de los ojos y esquinas inferiores R30, sin escalones ni rincones entrantes (planos `enganche_*.pdf`).
- Bridas tipo 4 M16 10.9: 80×80 en cuadrado de 140 (0,64 T / 0,34 P) y 50×50 en cuadrado de 110 (0,58 / 0,56).

### Opción tensores

- 4 tensores Green Pin G-6313 de 1″ (2 por lado; WLL 0,57 los de arriba, 0,44 los de abajo). Orejas PL 1″ R 50, base 240, filete 8 a ambos lados (usos ≤ 0,14).
- Cartelas de esquina viga transversal 80×80 – columna, PL 8 130 × 200 (planos P2: G5 espejada en z = −750; en z = +750 la hace la EN-30). Hacen falta: la viga 80×80 llega a 0,87 en el carro y a 0,905 en el modelo del puente.

### Opción pistón

- 2 cilindros Moro 70008 (Ø63,5 × 203, vástago Ø38,1), pernos Ø25, orejas PL 1″ R 50, base 240, filete 8 (usos ≤ 0,23). Regulan solo en el montaje: MONT-2 pide 21,8 kN por cilindro (108 bar en el anular).
- Traba mecánica por cilindro (D-CR1): 2 planchuelas 2½″ × ½″ en paralelo con el cilindro, 1 M20 10.9 pretensado por planchuela y extremo en coliso 22 × 80 (sección neta 0,24; rozamiento 0,58). En servicio la traba toma hasta 58,6 kN ×ν; el cilindro queda sin presión. **A confirmar en la memoria:** la tabla 12 de la ISO 5049-1 no trata agujeros ovalados.
- Sin cartelas de esquina: la viga 80×80 llega a 0,58.

## 4. Pendiente (no tocar todavía)

- Eje estriado Lentax ↔ DRS: cubo medido en el STEP de Demag con 24 dientes, Ø50 / Ø46, ≈ 36 mm de contacto (parece DIN 5480 N50 × 2 × 24, norma no leída: pedir a Schoss designación, ajuste y material).

- Contrapeso: queda como está (D-CR6). Con la V14 solo despega una rueda trasera 2,0 kN (T) / 2,4 kN (P) en VU-III5a y la toma la garra (uso 0,05): no hace falta agregar peso.
