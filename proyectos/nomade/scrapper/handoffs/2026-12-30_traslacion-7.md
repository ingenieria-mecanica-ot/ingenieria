# Handoff: Traslación, memorias con RISA V28 y formato completo (30 dic 2026)

**Rama y PR:** `claude/project-thread-wpd2ku`, PR 81 (abierto, espera el OK de Fede).

## Hecho
- 9 memorias rehechas con RISA V28 Pistón, cuerpos libres, diagramas y Hertz (D-TR71). La garra del carro quedó en la memoria de la testera.
- Vía del puente sin modelo numérico: Roark 7.ª ed., tabla 8.6 (D-TR72).
- Dos revisiones independientes. Se corrigió lo que marcaron. Lo corregido después de la segunda no se volvió a revisar: durmiente de la punta con el tope cargado, peso del tope, huelgo y fatiga de la barra y la chapa en los agujeros.
- PDF sobrescritos en G: (10.03 y 10.04) y artefacto Traslación actualizado.

## Usos máximos
Rueda del puente 0.97 · motores del puente 0.56 · tope de fin de vía 0.98 · vía 0.92 (0.97 junto al tope) · rueda–riel del carro 0.78 · motores del carro 0.80 · tope-grapa 0.86 (barra en los agujeros 0.84) · topes ⅝″ 0.61 · tope de fin de carrera 0.79.

## Resuelto por Fede (30 dic, 19:03)
Durmientes junto al tope (D-TR73), bulón de la tope-grapa a 0.86 (D-TR74), casos de fatiga I-SB1 e I-TB1 en forma provisoria (D-TR75) y fijación W14 del riel (D-TR76).

## Falta
1. Ficha de la W14 del proveedor: resistencia longitudinal por durmiente y versión para el patín de 200 mm del A75 (S-V02).
2. Par del freno del Lentax KL2, a pedir al fabricante: se necesitan 9.42 N·m (S-TR02).
3. Revisión de Fede de I-SB1 e I-TB1, y su OK para integrar el PR 81.

## Herramientas
`esquemas.py`, `control_memoria.py` y el `shigley-tikz.sty` nuevo son del PR 79; las memorias no compilan desde esta rama hasta que se integre.
