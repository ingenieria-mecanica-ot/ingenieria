---
name: Inventario de nudos y uniones del puente (V19)
description: Lista de todos los nudos del puente (STEP + RISA V19), qué memoria los cubre y plan de memorias
---

# Scrapper · Inventario de nudos y uniones del puente y plan de memorias

**Fecha:** 9 dic 2026 · **Hilo:** «Nudos: fatiga y verificación completa» (HILOS.md §2) · **Estado:** A VERIFICAR (D-30).
**Fuentes:** STEP `cad/10.03 - Scrapper.STEP.xz` (7 dic, D-37) y topología de RISA V19 (`CENTRADO_40`, bloques de nudos y barras; estructura inferida, S-033). Script: `inventario.py` (imprime todo lo de abajo).

## Ejes y cómo se arma el inventario
- RISA: x a lo largo de la luz (testeras en ±10 313 mm, unión central en x = 0), y vertical (larguero inferior 250, riel 2200), z lateral (±750).
- STEP: z a lo largo de la luz, y vertical, x lateral. Mismo origen en la unión central.
- Un "tipo de nudo" es el conjunto de familias de barras de RISA que llegan al nudo. Las cartelas y chapas se ubican en el STEP por su posición.
- RISA usa barras físicas: un nudo con una sola barra (por ejemplo, el montante 50×50 arriba) es un nudo interno del riel o de la diagonal, no un extremo libre.
- Fuera de este hilo: apoyos de la cinta (UCP, salientes en su apoyo: hilo «Unión puente–cinta»), testera por dentro, carro y su riel □2¼″.

## 1. Nudos soldados del puente (132 nudos de RISA)

| ID | Nudo (qué es y dónde está) | Cant. | Barras que llegan (RISA) | Chapas del STEP | Memoria que lo cubre hoy |
|---|---|---|---|---|---|
| NS-1 | Nudo superior intermedio sobre el riel HEB 120 (x = ±2169 a ±8319) | 16 | columna 50, 2 diagonales 80, transversal 80, 3 cruces 50 de techo, saliente 50, riel | G8 (2 por nudo), G4, G5, R-AL | Nudos soldados Rev. 6 (cordones), fatiga Rev. 7. **Sin pared del tubo** |
| NS-2 | Nudo inferior intermedio sobre el larguero 120×120 (mismas x) | 16 | columna 50, 2 diagonales 80, transversal 80, 3 cruces 50 de piso, larguero | G8 (2 por nudo), G3, G5 | Ídem. **Pared del larguero bajo G8 abierta** (punto 2 de HILOS) |
| NS-3 | Montante 50×50 contra el riel HEB (x = ±1088 a ±9288) | 20 | montante (nudo interno del riel) | — | Rev. 6 y Rev. 7 (cordones). Sin pared del riel |
| NS-4 | Montante 50×50 contra la diagonal 80×80 (cruce, D-36) | 20 | montante + diagonal pasante | — | Rev. 6 y Rev. 7 (cordones). Sin pared |
| NS-5 | Cruce en X de las cruces 50×50 de piso y techo | 28 | 4 tramos de cruz 50 | G5 (parte) | Rev. 6 con CIDECT (fuera, D-29). **Pared lateral abierta** |
| NS-6 | Cruce de la cruz vertical 80×80 de los pórticos (extremos y centro) | 4 | 4 tramos de cruz vertical 80 (en x = +63, 3 + transversal) | — | Rev. 6 con CIDECT (fuera). Pared abierta |
| NS-7 | Nudo superior de cabecera, sobre la testera (x = ±10 313, y = 2200) | 4 | columna 80, diagonal 80, cruz vertical 80, cruz 50, transversal 80, riel; 2 de ellos con refuerzo 80 | G6, G7, G9, R-AL | Rev. 6 (cordones). U7 viejo con pies de filete a 106–125 % (fatiga) |
| NS-8 | Nudo inferior de cabecera, sobre la testera (x = ±10 313, y = 250) | 4 | columna 80, diagonal 80, cruz vertical 80, cruz 50, larguero, saliente | BLT, BS (sección 2) | Bridas Rev. 1 + Rev. 6 |
| NS-9 | Punta del riel en voladizo (x = ±10 713) | 4 | riel, transversal 80, saliente 50 | R-AL, R-ALA L100 | **Sin memoria** (IDEA sin terminar) |
| NS-10 | Nudos soldados junto a la unión central (x = ±63, arriba y abajo) | 8 | columna 80 (llave), diagonal 80, cruz vertical 80, cruz 50, larguero o riel, transversal | G1 (arriba), G2 (abajo), G9 | Rev. 6 (cordones); IDEA Rev. 3 con cargas viejas |

## 2. Uniones abulonadas (todas desmontables)

| ID | Unión | Cant. | Piezas del STEP | Memoria base (8 dic, V19) | Abierto |
|---|---|---|---|---|---|
| UA-1 | Junta del larguero inferior (lengüeta ½″ entre horquilla 2×¼″, 8 M20) | 2 | EI, HI | Junta EIHI Rev. 5 | Separación entre columnas de bulones 55–56 mm (interpretación 1) |
| UA-2 | Llave superior de las columnas (2×10 M20) | 2 | ES, HS | Llave ESHS Rev. 1 | — |
| UA-3 | Llave inferior de las columnas (2×4 M20) | 2 | E, H | Llave EH Rev. 1 | — |
| UA-4 | Empalme del riel HEB (chapa interior roscada 1¼″ + exterior ⅜″, 3 M20 por lado) | 2 | BPJ-R, BPJ-P | Empalme BPJ Rev. 1 | Ver nota de contacto |
| UA-5 | Brida lateral a la testera | 4 | BLT-UT (base 1¼″), BLT-G, G1, G2 | BLT Rev. 1 | Garganta base–testera |
| UA-6 | Brida superior a la testera | 4 | BS-UT, BS-G, G1, G2, N1 | BS Rev. 1 | Ídem |
| UA-7 | Brida del refuerzo diagonal a la testera | 2 | BSR-UT, BSR-G, G1, N1 | BSR Rev. 1 | Ídem |

**Nota de contacto del riel (punto 1 de HILOS):** en el STEP los dos rieles HEB terminan en z = 0,0 mm: quedan a tope, sin luz. Coincide con D-14 («rieles HEB a tope»). La cota "sin contacto" (107 %) no es el caso de diseño; queda como control.
El larguero 120×120 de cada mitad termina a 79 mm del centro: entre los dos tubos hay 158 mm cubiertos por la lengüeta y la horquilla.

## 3. Sin memoria hoy

1. NS-9, punta del riel en voladizo.
2. Pared de los tubos (CIRSOC 301 / AISC 360-22, uniones de tubos) en NS-1 a NS-7 y NS-10: ninguna memoria la cubre desde D-29.
3. NS-3 y NS-4 solo tienen cordones; NS-10 solo cordones e IDEA viejo.
4. Fatiga por nudo con detalle asignado pieza por pieza: la Rev. 7 es la base, pero es del 1 dic y usa la clase de entonces.
5. IDEA StatiCa con V19: ningún nudo.

## 4. Plan de memorias (una por unión; plantilla del departamento)

Orden de cada memoria: geometría del STEP → cargas V19 por extremo de barra (tal cual, D-46) → ISO 5049-1 (rige) → CIRSOC 301-2018 / AISC 360-22 lado a lado → Shigley de control → fatiga ISO 5049-1 §7 con el detalle del STEP → resumen y supuestos. Aritmética con `calc.py`, scripts junto a cada memoria.

| N.º | Memoria | Cubre | Base |
|---|---|---|---|
| 0 | Criterios de uniones Rev. 1 | Materiales, precarga 155 kN (ISO), apriete, combinaciones, clase de fatiga y ciclos comunes | Criterios Rev. 0 |
| 1 | Junta del larguero inferior Rev. 6 | UA-1 (separación 55–56 mm: desvío aceptado) | Rev. 5 |
| 2 | Llave superior de columnas Rev. 2 | UA-2 | Rev. 1 |
| 3 | Llave inferior de columnas Rev. 2 | UA-3 | Rev. 1 |
| 4 | Empalme del riel Rev. 2 | UA-4 (a tope, D-14) | Rev. 1 |
| 5 | Brida lateral BLT Rev. 2 | UA-5 | Rev. 1 |
| 6 | Brida superior BS Rev. 2 | UA-6 | Rev. 1 |
| 7 | Brida de refuerzo BSR Rev. 2 | UA-7 | Rev. 1 |
| 8 | Nudo superior intermedio sobre el riel Rev. 0 | NS-1 | Rev. 6 y Rev. 7 |
| 9 | Nudo inferior intermedio Rev. 0 | NS-2 (incluye pared del larguero bajo G8) | Rev. 6 y Rev. 7 |
| 10 | Montante contra el riel Rev. 0 | NS-3 | Rev. 6 y Rev. 7 |
| 11 | Montante contra la diagonal Rev. 0 | NS-4 | Rev. 6 y Rev. 7 |
| 12 | Cruce en X de piso y techo Rev. 0 | NS-5 | Rev. 6 |
| 13 | Cruce de la cruz vertical Rev. 0 | NS-6 | Rev. 6 |
| 14 | Nudo superior de cabecera Rev. 0 | NS-7 | Rev. 6, Rev. 7, IDEA Rev. 3 |
| 15 | Nudo inferior de cabecera Rev. 0 | NS-8 (soldaduras; las bridas van en 5 y 6) | Rev. 6, IDEA Rev. 3 |
| 16 | Punta en voladizo Rev. 0 | NS-9 | — |
| 17 | Nudos junto a la unión central Rev. 0 | NS-10 | Rev. 6, IDEA Rev. 3 |
| 18 | Nudos en IDEA con V19 | Control de 1 a 17 | Corridas de IDEA en Drive `10.03-Scrapper\RISA\IDEAStatica` (por API si se puede); después del analítico (D-46) |

Decisiones de Fede del 9 dic para este plan: una memoria por nudo, sistema, equipo o pieza, todo separado; precarga 155 kN por ISO 5049-1; filete base–testera el que convenga, preferible igual en todas; fatiga con borde láser = corte térmico, tensión nominal en el pie del cordón y ancho de Whitmore; soldaduras sobre el riel entre nudos (R-ALA, chapas de cierre) en el hilo de barras, las del nudo (R-AL, transversal–R-ALA) acá.

Cada memoria cubre todas las instancias de su tipo y muestra la que gobierna. Todo queda "a verificar" hasta la revisión independiente.
