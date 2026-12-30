# Handoff: Traslación, memorias con RISA V28 y formato completo (30 dic 2026)

**Rama y PR:** `claude/project-thread-wpd2ku`, PR 81 (abierto, espera el OK de Fede).

## Hecho
- 9 memorias rehechas con RISA V28 Pistón, cuerpos libres, diagramas y Hertz (D-TR71). La garra del carro quedó en la memoria de la testera.
- Vía del puente sin modelo numérico: Roark 7.ª ed., tabla 8.6 (D-TR72).
- Dos revisiones independientes. Se corrigió lo que marcaron. Lo corregido después de la segunda no se volvió a revisar: durmiente de la punta con el tope cargado, peso del tope, huelgo y fatiga de la barra y la chapa en los agujeros.
- PDF sobrescritos en G: (10.03 y 10.04) y artefacto Traslación actualizado.

## Usos máximos
Rueda del puente 0.97 · motores del puente 0.56 · tope de fin de vía 0.98 · vía 0.92 (0.97 junto al tope) · rueda–riel del carro 0.78 · motores del carro 0.80 · tope-grapa 0.86 (barra en los agujeros 0.84) · topes ⅝″ 0.61 · tope de fin de carrera 0.79.

## Espera a Fede
1. I-SB1 e I-TB1: casos de fatiga de la AISC para la tope-grapa y los topes ⅝″.
2. Tope-grapa a 0.86, por encima del objetivo 0.80 (D-152).
3. Disposición de durmientes junto al tope (D-TR72) y separación general, 350 o 300 mm.
4. S-V02: fijación del riel A75 a los durmientes para 46.9 kN por riel.
5. S-TR02: par del freno del Lentax KL2, a pedir al fabricante (se necesitan 9.42 N·m).

## Herramientas
`esquemas.py`, `control_memoria.py` y el `shigley-tikz.sty` nuevo son del PR 79; las memorias no compilan desde esta rama hasta que se integre.
