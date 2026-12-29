# Handoff — Testera del carro del redler: revisión independiente y montaje del motor (28 dic 2026)

**Estado:** no apto para fabricar. El PDF de `memorias/testera-carro/rev-0/` y el artefacto son de antes de la revisión: tienen errores.

## Corregido en `numeros.py`, `cabezal_3d.py` y `planos.py`
- Chaveta del reductor: el contacto real es de 3,5 mm (el catálogo confirma 14 × 9). Con SAE 1045 daba 1,13; pasa a SAE 4140 bonificado (Fy 600 MPa, SUPUESTO S-CR27).
- Hombro interior de la caja 1 mm hacia la rueda: juego axial total de 1 mm, cada rodamiento toca solo su tapa. Tapa ciega 12 mm de fondo.
- Rueda a presión H7/p6 más chaveta (CMAA 4.13.5): se calienta la rueda y se pasa el eje frío.
- Filete del recorte a 4,5 (AISC J2.2b); bulones M12 girados 30°, fuera del centro del puente; puerta de 19,05 con huella mínima de 56 mm (S-057).
- Columna vertical de RISA V15 en Pistón (`Z_V15`); fuerza a lo largo del riel sumada a la rueda; chequeos nuevos: pestaña, corte del eje, escalón Ø65/Ø50, cordones de la lengüeta y del labio de la garra.

## Falta
1. Elección del responsable (tarjeta del 28 dic): eje hueco con brazo y tacos de goma, o eje macizo con soporte rígido y acople.
2. Según eso: brazo, oreja, punta del eje; después `calc.py`, `cuerpo.html`, `visor.js` (separador del reductor en el paso 5) y republicar.
3. Segunda revisión; nomenclatura completa; fatiga de cordones; par de apriete y traba de los M12; S-CR29 a 266,8 mm.

## Catálogo Lentax 622 (carga del proyecto `1eefb0a0-6e7b-4faf-85a4-5cce32a28996`)
- Pág. 3: eje hueco con patas o brazo de torsión; con brida. Eje macizo con patas o brida.
- Pág. 65, F2 de eje hueco: eje Ø50 h8 × 220, chaveta 14 × 9, rosca M16, hombro Ø55, radio 1,6, apoyos de 65 en cada punta; tacos Ø73 × 25 en la oreja superior.
- Pág. 49, F2T de eje macizo: Ø50 × 100, chaveta 14 × 9; brida Ø350, centraje Ø250, agujeros en Ø300.
- Pág. 16, F2T: carga radial 1580 daN a 21–40 rpm. No sirve para montar la rueda (49,2 kN) sobre el eje del reductor.
