# Handoff · Antivuelco (HILOS.md §8) · 9 dic 2026 · EN PAUSA

**Estado:** hilo pausado por Fede (9 dic) para trabajar una cosa a la vez. No se calculó nada. Retomar desde acá.

## Respuestas de Fede a las preguntas de inicio (9 dic)
| N.º | Pregunta | Respuesta |
|---|---|---|
| 1 | ¿Garra del carro fabricada? | No; ni siquiera diseñada. La garra de la memoria carro Rev. 4 no está en producción |
| 2 | Geometría del carro / .tex Rev. 4 | No existe (no hay STEP del carro: todo el carro está en definición) |
| 3 | Cara inferior del ala exterior del HEB libre para la garra; la grapa (hilo Traslación) va por otro lado | Sí |
| 4 | ¿Se puede agujerear o soldar la testera comercial de 80 t para colgar la garra? | Sí |
| 5 | Fijación del A75 al durmiente | Comercial, del mismo distribuidor del durmiente; probablemente W14 (a confirmar modelo y geometría) |
| 6 | ¿Grampa y levantamiento del durmiente con el tiro: en este hilo o en la vía? | Lo que convenga; lo define el orquestador |
| 7 | Juego vertical y apoyo de la garra | Lo que convenga; a priori chapa directa (sin patín) |
| 8 | Montaje (grúa o por el extremo de la vía) | A definir: proponer la mejor manera |
| 9 | Artefacto nuevo "Garras antivuelco" (HOY / PROPUESTA) + una memoria por garra | Sí |

## Enfoque fijado por Fede (9 dic)
- Lo único en producción es el **puente**. Carro, garras, testera del carro y contrapeso están sin diseñar.
- No hacer preguntas definitorias: **proponer, calcular y visualizar en el artefacto**; se cierra cuando las mejores opciones verifican.
- Normas: ISO 5049-1 + CIRSOC; AISC solo para traducir IDEA; Shigley comparación final. Factores a la vista, con y sin ellos.

## Datos ya relevados (sin calcular)
- Puente: tiro máximo 9,5 kN en apoyo N1 (riel z = +1900), combinación 90 de vuelco (memoria puente ISO 5049 Rev. 1, `calc.py`). En combinaciones 8–68 ninguna rueda se levanta: la garra del puente no trabaja a fatiga (confirmar con RISA al retomar).
- Carro: fuerza de garra desde la tracción de los vínculos de rueda M508–M511 de RISA V19 (no hay barras solo a tracción, D-32). Memoria vieja: 46 kN con V19 (+22 %).
- Testera del puente: 31 mm libres bajo las paredes sobre la cabeza del riel (45 mm en el ancho interior).
- STEP del repo: solo testera TS80 y riel □2¼″; no hay A75, carro ni garras. En Drive: `DIN 536 A75` (SLDPRT), `DIN 536_paginas` (bibliografía) e ISO 5049-1 (.md).
- Pendiente declarado: entre ejes de la testera 3000 mm en RISA vs ≈ 2300 mm real (S-023); se usa RISA tal cual (D-46).

## Para retomar
1. Garra del puente contra el A75: proponer 2–3 conceptos (chapa directa bajo la cabeza, colgada de la testera agujereada/soldada), verificar con ISO 5049-1 + CIRSOC, incluir montaje.
2. Garra del carro bajo el ala exterior del HEB 120: proponer, con la fuerza de RISA V19.
3. Artefacto "Garras antivuelco" con HOY / PROPUESTA y una memoria por garra.
4. Coordinar con Traslación (grapa del riel del carro) y con la vía (fijación W14, levantamiento del durmiente).
