# Lecciones aprendidas — memorias de nudos

Regla (Fede, 14 dic 2026, D-95): la memoria de cálculo es el documento definitivo. No menciona versiones previas, errores corregidos ni iteraciones. Su tabla de revisiones dice solo Rev., fecha y alcance de la emisión. El historial vive acá y en `DECISIONES.md` / `DESCARTES.md` del subproyecto.

| # | Fecha | Qué pasó | Regla que queda |
|---|---|---|---|
| L-01 | 13 dic | Formato A (bloques propios, `memoria-paso.sty`): rechazado por desprolijo. | Partir siempre de la plantilla de la oficina; no inventar maquetas. |
| L-02 | 13 dic | Formato B: flechas, cotas y textos superpuestos; faltaban esquemas. | Esquemas de línea, una sola magnitud en rojo por paso, rótulos dentro de las piezas, `needspace` por bloque, 0 Overfull. |
| L-03 | 14 dic | La Rev. 0 del nudo A no verificaba la rotura de la Pratt ranurada (AISC 360-22 tabla D3.1, caso 5). | La lista de modos sale de la tabla de la guía de metodología; un modo omitido es un error. |
| L-04 | 14 dic | Largos de filete tomados enteros: el STEP tenía despunte de 10 mm y chaflán. | Toda longitud se mide en el STEP: despuntes, chaflanes, ranuras y solapes. |
| L-05 | 14 dic | Ancho de Whitmore sin recortar en el borde libre (166 vs 157 mm). | Whitmore se corta en todo borde no unido (Manual 15.ª parte 9); el motor lo hace con el contorno real. |
| L-06 | 14 dic | Reparto del grupo elástico en L en la cartela. | Demanda por el método de fuerza uniforme (Manual 15.ª parte 13, D-90/D-91). |
| L-07 | 14 dic | Fu 370 MPa del F-24 tomado sin leer la norma; IRAM-IAS U 500-42 tabla 1 da 360. | Materiales siempre leídos de la norma IRAM para grado y espesor (D-94). |
| L-08 | 14 dic | Se supuso un tubo "F-24": la norma de tubos con costura (U 500-2592) no tiene grado 24, y se los tomó como tubos sin costura (U 500-218). Son con costura, TE-20 (D-119, 18 dic). | Preguntar primero proceso de fabricación (con o sin costura) y norma del tubo; sin certificado, el grado más bajo de la norma. |
| L-09 | 14 dic | Se volvió a preguntar el electrodo (E70) ya confirmado varias veces. | Leer DECISIONES.md y la memoria del proyecto antes de preguntar; lo confirmado no se pregunta. |
| L-10 | 16 dic | Unión central superior del puente: la llave entre columnas (ES/HS) y la cubrejunta del alma del riel (BPJ) se calcularon cada una con el total de los esfuerzos del riel, y se opinó sobre una mejora sin contar la BPJ. El reporte de IDEA muestra que el riel cruza por la BPJ (bulones al 43–80 %) y que la llave casi no trabaja (hasta 15 %). | Ficha de la unión antes de calcular: inventario contado contra el STEP, interfaces, tipo del Manual y reparto con una sola vía por fuerza (skill `verificacion-estructural`, pasos 1 a 4). |
| L-11 | 16 dic | Chapas de unión verificadas a resistencia sumando tensiones elásticas en las esquinas. | A resistencia, interacción plástica del Manual AISC (parte 9, ec. 9-1); la suma de tensiones nominales queda para fatiga. |
