# Cambios para el CAD del carro (V3 → V4)

Fuente: `testera_final.py` / `testera_final.json` y tolva (Fede, 20 dic). Base: ensambles V3 (19 dic 23:44/23:46). Se trabaja sobre una copia V4; V3 no se toca. El **qué** lo fija este archivo; el **cómo** lo decide el chat de SolidWorks con sus reglas (si algo choca con ellas, se frena y se pregunta).

**Estado: A VERIFICAR** — los espesores marcados «a verificar» esperan su cálculo; no fabricar con este archivo.

Marco del carro: x = eje del riel (desde el centro del carro), y vertical, z transversal. Testera z = +750 (lado motores, afuera); z = −750 es la simétrica sin motores.

## 1. Testera (las dos, salvo indicación)

- Largo total 2875,1 mm: chapa de extremo TT-10 (⅜″) apoyada contra el lateral del bloque (cara interior en x = ±1428); hace de diafragma. Hoy ±1700. Bloques DRS sin mover (x 1080–1420, ruedas a 2500).
- Se eliminan TT-04 (ala inferior de punta), los 2 TT-05 exteriores (x = ±1428) y el tramo de almas y ala superior más allá de x = ±1428.
- Garras antivuelco (TT-11, TT-12, TT-13, 4 × TE-01) se mudan entre la columna y la rueda: x = 780–1040 (hoy 1440–1700), misma altura y misma z, misma disposición de agujeros en el alma. Sin choques con sólidos de la V3 (controlado); el motor del CAD es superficie: controlar.
- Nervios internos TT-29 nuevos en x = 0 y x = ±612,5 (bajo los tacos de columna), mismo contorno que TT-05.
- Ala superior: ¼″ con un inserto TT-18I de ½″ × 360 sobre cada bloque (centrado en x = ±1250), soldado a tope a penetración completa con la de ¼″. Los 4 M16 del bloque (274,8 × 65) pasan por el inserto. No se usa suplemento suelto: dos chapas sin unir no trabajan como una de ½″.
- TT-28 (22 mm, 2 piezas, solo testera z = −750, lado canasto): sin cambio.

| Código | Pieza | Cant. | t (mm) | Ancho | Largo | kg | Estado |
|---|---|---|---|---|---|---|---|
| TT-18 | Ala superior ¼″ (2 tramos de punta + 1 central) | 1 | 6,35 | 180 | 2136,0 | 19,2 | a verificar |
| TT-18I | Inserto ½″ sobre bloque, soldado a tope con TT-18 | 2 | 12,7 | 180 | 360 | 12,9 | a verificar |
| TT-24 | Alma interior | 1 | 4,8 | 220 | 2856,0 | 23,7 | HOY |
| TT-25 | Alma exterior | 1 | 4,8 | 220 | 2856,0 | 23,7 | HOY |
| TT-03 | Ala inferior entre bloques | 1 | 4,8 | 180 | 2140 | 14,5 | HOY |
| TT-05 | Diafragma, lado interior del bloque | 2 | 4,8 | 162 | 220 | 2,7 | HOY |
| TT-29 | Nervio interno (x = 0 y ±612,5) | 3 | 4,8 | 162 | 220 | 4,0 | nuevo |
| TT-10 | Chapa de extremo (hace de diafragma) | 2 | 9,52 | 180 | 237,5 | 6,4 | a verificar |
| TT-16 | Lateral del bloque, lado exterior | 2 | 15,88 | 208 | 355,2 | 18,4 | HOY |
| TT-17 | Lateral del bloque, lado interior | 2 | 12,7 | 208 | 355,2 | 14,7 | HOY |
| TT-26 | Taco de columna (M16 roscado) | 2 | 22,2 | 150 | 200 | 10,5 | a verificar |
| TT-27 | Taco de diagonal (M16 roscado) | 2 | 22,2 | 150 | 240 | 12,5 | a verificar |
| TT-11 | Garra, placa | 2 | 15,88 | 260 | 317 | 20,5 | a verificar |
| TT-12 | Garra, labio | 2 | 15,88 | 82 | 260 | 5,3 | a verificar |
| TT-13 | Garra, suplemento | 2 | 6,0 | 35 | 260 | 0,9 | HOY |
| TT-23 | Soporte motor, base | 2 | 12,7 | 216,8 | 240 | 10,4 | a verificar |
| TT-15 | Soporte motor, placa | 2 | 9,52 | 240 | 320 | 11,5 | a verificar |
| TT-30 | Soporte motor, nervio | 2 | 6,35 | 100 | 240 | 2,4 | nuevo |

Peso testera z = +750 con bloques y motores de 55 kg: 453 kg (hoy 604 en el CAD). Chapas 214 kg.

- TT-16/TT-17: agujeros laterales Ø35 de los pernos TE-03 con holgura y suplementos, para no forzar el bloque contra los M16 (holgura a definir). Orden de apriete: alinear ruedas, M16 de arriba, después laterales.
- Soporte del motor: TT-23 de ½″, TT-15 de ⅜″ y nervio TT-30 de ¼″ entre ambas (centrado, perpendicular a las dos).

## 2. Tolva del carro (10.04.01.07)

- TV1, TV2 y TV3: de ¼″ a ⅛″ (3,2 mm), mismo contorno. Sin plegados (el taller no tiene plegadora).
- Planchuela 1″ × ⅛″ de canto, soldada por afuera en el borde superior e inferior de cada pared (≈ 6 m).
- TV4 (orejas) sin cambio en ⅜″, con plaquita de ⅛″ entre oreja y pared.
- Peso ≈ 42 kg (hoy 73). Soldado: puntear todo, esquinas por afuera filete 3 mm en tramos salteados; planchuelas salteadas.

## 3. Pendiente (no tocar todavía)

- Eje estriado Lentax ↔ DRS (falta la norma del estriado del cubo, a pedir a Demag/Schoss), contrapeso (posición), enganches de la opción elegida (Tensores/Pistón), cartelas de esquina y nudo del pivote (planos P1/P2 del artefacto).
