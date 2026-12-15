# Auditoría de la fatiga del puente — 15 dic 2026

Alcance: cada punto de fatiga de las memorias de nudos (NS-1 a NS-10), uniones abulonadas (UA-1 a UA-7) y barras,
contrastado con ISO 5049-1:1994 §7 (tabla 18 con sus figuras, tabla 9, tabla 21 y tabla 24), leídas del PDF de la norma.
Clase de solicitación C (N = 2,19·10⁶). Ciclo en batch: dentro de cada combinación del caso I se recorren las 7 posiciones
del carro y rige la combinación de mayor DCR (D-111). Techo σD ≤ Fy/1,5 (D-101). Esfuerzos: RISA V19_V2, LC 8–17 ÷ 1,5.

## 1. Qué se contrastó y cómo

1. **Caso de la tabla 18** de cada punto: se comparó la pieza real con la figura y el texto del caso (páginas 28–33 de la norma).
2. **Curva de la tabla 21** (clase C, Fe 360): es un gráfico. K3 y K4 ya estaban leídas píxel a píxel; en esta auditoría se leyeron
   igual W1 y W2 = K0 (`lib/curvas_w.py`, imagen de control `lib/curvas_w_control.png`). Precisión de lectura: ±2 a 3 N/mm².
3. **Tensión usada** en cada punto: la del reporte de RISA o la del método elástico de la estática, sin modelos propios.
4. **Calidad de soldadura**: la tabla 9 define el filete de calidad especial como cordón sin entallas en el pie, amolado si hace
   falta. No pide radiografía en filetes; es compatible con solo inspección visual.

## 2. Hallazgos

1. **Faltaba un chequeo en los nudos con chapa: la chapa de nudo en el extremo de la barra soldada.** Las memorias verificaban los
   filetes, el tubo en el fin de la ranura y el cordón, pero no el metal base de la chapa donde termina la barra. Se agregó con la
   tensión nominal en la sección de Whitmore. Caso de la tabla 18: 345 (K3) si el extremo del filete barra–chapa es de calidad
   especial; 449 (K4) si es de calidad normal. Con K3 verifica en todos los nudos salvo la chapa G6 del refuerzo de NS-7 (1,09).
   Con K4 no verifica en NS-2 y NS-1 (chapas G8, 1,5 a 1,6), NS-7 (G6 y G5) y NS-10 inferior (G9).
   **Consecuencia de taller:** el extremo del filete barra–chapa se amola sin entallas (tabla 9; control visual). Es lo que ya pide D-11.
2. **Las barras verifican solo con calidad especial.** La memoria de barras usa los casos 347 y 348 (K3). Con filete de calidad normal
   (447 y 448, K4) el riel HEB da 1,46, el cordón inferior 1,32 y los montantes 50×50 1,25. Toda la fatiga del puente depende de
   que los filetes de las barras sobre los cordones queden sin entallas en el pie (D-11).
3. **Secciones netas abulonadas: se usaba la curva K3 en lugar de W1 y W2.** Las chapas perforadas con bulones pretensados son
   casos W12 (curva W1) y W21 (curva W2). Con las curvas leídas: UA-1 chapa EI 1,60 → 1,01 sola y 0,86 con el paquete;
   UA-1 par de HI 1,17 → 0,82; UA-2 chapas HS 2,21 → 0,96 y chapa ES 1,11 → 0,48; UA-3 chapa agujereada 0,06.
4. **Rótulo corregido sin cambio numérico:** el filete barra–chapa a tensión normal figuraba como 448 (tubo con tubo); es 451
   (unión en cruz). Las dos son K4.
5. **Extremos a escuadra sobre el riel y el cordón (442, K4):** el caso corresponde por figura. No hay caso K3 sin cortar las
   esquinas de la chapa (342), que no se hará.
6. **Ciclo de fatiga:** todas las memorias quedaron en batch por combinación (D-111). La norma (§7.1, §7.2.2) no dice lo contrario.
7. **IDEA StatiCa:** los reportes de noviembre son estáticos; los de «fatiga» listan tensiones elásticas sin verificación de fatiga.


## 3. Lo que NO está verificado

**No verifican hoy (DCR > 1,04):**

| Memoria | Punto | DCR | Nota |
|---|---|---|---|
| Barras | Riel HEB en los extremos a escuadra de R-ALA y cartelas (442, K4) | 1,46 | Barra M431. Sin arreglo decidido. |
| NS-8 | Filete chapa BLT-G2–tubo, tensión normal (451) | 1,65 | Propuesta pendiente: filete de 10 mm. |
| NS-8 | Filete chapa P8–tubo (451) | 1,23 | Ídem. |
| NS-10 inferior | Cordón en el extremo de la chapa (442) | 1,15 | 0,92 a 0,97 sin la corrida de contrapeso 40 kN. |
| NS-7 | Chapa G6 del refuerzo, extremo de la barra (345) | 1,09 | Con el momento de extremo del refuerzo; depende de extender D-107 al refuerzo. |
| UA-1 | Chapa EI en la boca del larguero (442) | 2,10 | Chapas sueltas; pendiente definir si el paquete apretado trabaja junto. |
| UA-1 | Par de HI en la boca del larguero (442) | 1,22 | Ídem. |
| UA-1 | Larguero en el fondo de la ranura (443) | 1,09 | 1,01 sin la corrida de 40 kN. |
| UA-2 | Chapas HS y ES en el pie del filete (451) | 2,81 y 1,41 | Demanda con M_y del riel; sin M_y 1,32 y 0,67. Demanda no tomada de RISA tal cual (abierto). |
| UA-3 | Filete de la chapa E (451) | 1,48 | 1,30 sin la corrida de 40 kN. Misma observación de demanda. |
| UA-5 | Filete de la chapa G2 de la brida BLT (451) | 1,62 | Coincide con el filete de NS-8. |

**En el límite de la precisión de lectura del gráfico (0,96 a 1,04): no se dan por verificados ni por fallados.**
NS-1 riel en el extremo de G8 (1,03); UA-1 chapa EI sola en la sección neta (1,01, en el techo Fy/1,5); UA-2 chapas HS (0,96);
UA-3 chapa E (0,99) y filete de la chapa H (1,01); NS-8 filete de P10 (0,99).

**No auditado o abierto:**
- Bridas UA-5, UA-6 y UA-7: los casos (444, 448, 451) se contrastaron con el texto de la tabla 18, no pieza por pieza con el CAD.
- Fatiga de los bulones pretensados a tracción en las bridas: no se auditó en esta pasada.
- La corrida «RUEDA IZQ – CENTRO DERECHO» tiene contrapeso de 40 kN (supuesto S-PN2): los valores se informan con y sin ella.
- Extremos de R-ALA en barras: rotulados 442; por figura es 441 (misma K4). Falta cambiar el rótulo.
- Revisión independiente de todo el paquete: pendiente.


## 4. Tabla punto por punto: nudos

| Memoria | Punto | Caso t.18 | Tensión usada | σmáx [MPa] | κ | σD [MPa] | DCR | Combinación | Auditoría |
|---|---|---|---|---|---|---|---|---|---|
| NS-1 | Filete barra–chapa de nudo, tensión normal | 451 (K4): unión en cruz con filete doble, transversal a la tensión | σ⊥ en la garganta, método elástico (D-105) | 2.7 | -0.45 | 31.0 | **0.09** Verifica | LC 8, RUEDA DER - CENTRO IZQUIERDO | Corresponde. Antes rotulado 448 (tubo con tubo); misma curva K4, sin cambio numérico. |
| NS-1 | Filete chapa–cordón o riel, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | -28.4 | 0.13 | 62.7 | **0.45** Verifica | LC 13, DERECHA-CENTRO | Corresponde. No hay caso K3 para filete en cruz. |
| NS-1 | Filete chapa–columna o montante, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | 4.1 | -0.25 | 35.9 | **0.11** Verifica | LC 8, RUEDA DER - CENTRO IZQUIERDO | Corresponde. |
| NS-1 | Barra (tubo) en el fin de la ranura | 443 (K4): elemento atravesado por una chapa que termina a escuadra, filete de calidad especial | N / área neta del tubo | 23.8 | -0.25 | 35.9 | **0.66** Verifica | LC 8, RUEDA DER - CENTRO IZQUIERDO | Corresponde. La t.18 pide filete de calidad especial en el extremo: requisito de taller (t.9, sin entallas). |
| NS-1 | Chapa de nudo en el extremo de la barra | 345 (K3): elemento en cuyo extremo se fijan piezas con filete, extremo del cordón de calidad especial | N / (ancho de Whitmore × espesor), más momentos si los hay | 40.3 | -0.83 | 44.7 | **0.90** Verifica | LC 9, RUEDA DER - CENTRO IZQUIERDO | CHEQUEO AGREGADO en esta auditoría: no estaba en las memorias. Exige amolar sin entallas el extremo del filete barra–chapa (D-11). Con filete de calidad normal (449, K4): 1.60. Sin la corrida de contrapeso 40 kN: 0.90. |
| NS-1 | Filete tubo contra tubo (transversal o columna sobre cordón) | 448 (K4): barras tubulares unidas con filete | σ en la garganta efectiva, AISC K5 (D-105) | 47.1 | 0.34 | 67.0 | **0.70** Verifica | LC 8, CENTRADO | Corresponde, calidad normal. Con filete de calidad especial sería 348 (K3). |
| NS-1 | Filete columna o montante sobre el riel o cordón | 448 (K4); 348 (K3) donde D-108 pide calidad especial | σ en la garganta efectiva (D-105) | -16.0 | -0.29 | 41.9 | **0.38** Verifica | LC 13, DERECHA | Corresponde. Donde figura K3, el taller debe dejar el pie del filete sin entallas (t.9). |
| NS-1 | Cordón o riel en el extremo de una chapa soldada | 442 (K4) | Tensión de la barra en la estación del nudo de RISA (D-110) | -77.8 | 0.30 | 75.3 | **1.03** NO VERIFICA | LC 13, RUEDA IZQ - CENTRO DERECHO | Corresponde por figura. No hay caso K3 sin cortar las esquinas de la chapa (342), que no se hará. Sin la corrida de contrapeso 40 kN: 0.95. |
| NS-2 | Filete barra–chapa de nudo, tensión normal | 451 (K4): unión en cruz con filete doble, transversal a la tensión | σ⊥ en la garganta, método elástico (D-105) | 2.0 | -0.99 | 23.9 | **0.08** Verifica | LC 10, DERECHA | Corresponde. Antes rotulado 448 (tubo con tubo); misma curva K4, sin cambio numérico. |
| NS-2 | Filete chapa–cordón o riel, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | 16.2 | -0.09 | 40.4 | **0.40** Verifica | LC 11, RUEDA IZQ - CENTRO DERECHO | Corresponde. No hay caso K3 para filete en cruz. |
| NS-2 | Filete chapa–columna o montante, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | 10.3 | 0.42 | 74.5 | **0.14** Verifica | LC 10, CENTRADO | Corresponde. |
| NS-2 | Barra (tubo) en el fin de la ranura | 443 (K4): elemento atravesado por una chapa que termina a escuadra, filete de calidad especial | N / área neta del tubo | 48.2 | 0.42 | 74.5 | **0.65** Verifica | LC 10, CENTRADO | Corresponde. La t.18 pide filete de calidad especial en el extremo: requisito de taller (t.9, sin entallas). |
| NS-2 | Chapa de nudo en el extremo de la barra | 345 (K3): elemento en cuyo extremo se fijan piezas con filete, extremo del cordón de calidad especial | N / (ancho de Whitmore × espesor), más momentos si los hay | 51.7 | -0.40 | 57.6 | **0.90** Verifica | LC 12, CENTRADO | CHEQUEO AGREGADO en esta auditoría: no estaba en las memorias. Exige amolar sin entallas el extremo del filete barra–chapa (D-11). Con filete de calidad normal (449, K4): 1.60. |
| NS-2 | Filete tubo contra tubo (transversal o columna sobre cordón) | 448 (K4): barras tubulares unidas con filete | σ en la garganta efectiva, AISC K5 (D-105) | -18.9 | -0.36 | 38.7 | **0.49** Verifica | LC 11, IZQUIERDA | Corresponde, calidad normal. Con filete de calidad especial sería 348 (K3). |
| NS-2 | Cordón o riel en el extremo de una chapa soldada | 442 (K4) | Tensión de la barra en la estación del nudo de RISA (D-110) | 71.1 | 0.45 | 76.6 | **0.93** Verifica | LC 8, RUEDA IZQ - CENTRO DERECHO | Corresponde por figura. No hay caso K3 sin cortar las esquinas de la chapa (342), que no se hará. Sin la corrida de contrapeso 40 kN: 0.89. |
| NS-3 | Filete columna o montante sobre el riel o cordón | 448 (K4); 348 (K3) donde D-108 pide calidad especial | σ en la garganta efectiva (D-105) | -46.6 | -0.19 | 78.2 | **0.60** Verifica | LC 11, CENTRADO | Corresponde. Donde figura K3, el taller debe dejar el pie del filete sin entallas (t.9). |
| NS-4 | Filete tubo contra tubo (transversal o columna sobre cordón) | 448 (K4): barras tubulares unidas con filete | σ en la garganta efectiva, AISC K5 (D-105) | -65.6 | 0.34 | 78.4 | **0.84** Verifica | LC 8, DERECHA | Corresponde, calidad normal. Con filete de calidad especial sería 348 (K3). |
| NS-5 | Filete tubo contra tubo (transversal o columna sobre cordón) | 448 (K4): barras tubulares unidas con filete | σ en la garganta efectiva, AISC K5 (D-105) | 49.9 | 0.42 | 74.6 | **0.67** Verifica | LC 10, CENTRADO | Corresponde, calidad normal. Con filete de calidad especial sería 348 (K3). |
| NS-6 (C50) | Filete tubo contra tubo (transversal o columna sobre cordón) | 448 (K4): barras tubulares unidas con filete | σ en la garganta efectiva, AISC K5 (D-105) | -14.3 | 0.11 | 60.7 | **0.24** Verifica | LC 13, DERECHA-CENTRO | Corresponde, calidad normal. Con filete de calidad especial sería 348 (K3). |
| NS-6 (C80) | Filete tubo contra tubo (transversal o columna sobre cordón) | 448 (K4): barras tubulares unidas con filete | σ en la garganta efectiva, AISC K5 (D-105) | -32.2 | 0.47 | 93.2 | **0.35** Verifica | LC 13, IZQUIERDA | Corresponde, calidad normal. Con filete de calidad especial sería 348 (K3). |
| NS-7 | Filete barra–chapa de nudo, tensión normal | 451 (K4): unión en cruz con filete doble, transversal a la tensión | σ⊥ en la garganta, método elástico (D-105) | 1.1 | -0.80 | 25.8 | **0.04** Verifica | LC 16, DERECHA | Corresponde. Antes rotulado 448 (tubo con tubo); misma curva K4, sin cambio numérico. |
| NS-7 | Filete chapa–cordón o riel, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | -30.4 | 0.51 | 98.6 | **0.31** Verifica | LC 13, IZQUIERDA | Corresponde. No hay caso K3 para filete en cruz. |
| NS-7 | Filete chapa–columna o montante, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | -16.6 | 0.40 | 85.4 | **0.19** Verifica | LC 11, IZQUIERDA | Corresponde. |
| NS-7 | Barra (tubo) en el fin de la ranura | 443 (K4): elemento atravesado por una chapa que termina a escuadra, filete de calidad especial | N / área neta del tubo | 38.3 | 0.39 | 71.5 | **0.53** Verifica | LC 8, DERECHA | Corresponde. La t.18 pide filete de calidad especial en el extremo: requisito de taller (t.9, sin entallas). |
| NS-7 | Chapa de nudo en el extremo de la barra | 345 (K3): elemento en cuyo extremo se fijan piezas con filete, extremo del cordón de calidad especial | N / (ancho de Whitmore × espesor), más momentos si los hay | -128.5 | 0.31 | 118.2 | **1.09** NO VERIFICA | LC 11, IZQUIERDA | CHEQUEO AGREGADO en esta auditoría: no estaba en las memorias. Exige amolar sin entallas el extremo del filete barra–chapa (D-11). Con filete de calidad normal (449, K4): 1.68. Sin la corrida de contrapeso 40 kN: 1.09. |
| NS-7 | Filete tubo contra tubo (transversal o columna sobre cordón) | 448 (K4): barras tubulares unidas con filete | σ en la garganta efectiva, AISC K5 (D-105) | -20.7 | 0.61 | 115.3 | **0.18** Verifica | LC 8, IZQUIERDA | Corresponde, calidad normal. Con filete de calidad especial sería 348 (K3). |
| NS-7 | Filete columna o montante sobre el riel o cordón | 448 (K4); 348 (K3) donde D-108 pide calidad especial | σ en la garganta efectiva (D-105) | 12.2 | -0.96 | 24.1 | **0.51** Verifica | LC 10, IZQUIERDA-CENTRO | Corresponde. Donde figura K3, el taller debe dejar el pie del filete sin entallas (t.9). |
| NS-7 | Cordón o riel en el extremo de una chapa soldada | 442 (K4) | Tensión de la barra en la estación del nudo de RISA (D-110) | -20.7 | 0.41 | 86.2 | **0.24** Verifica | LC 8, DERECHA | Corresponde por figura. No hay caso K3 sin cortar las esquinas de la chapa (342), que no se hará. |
| NS-8 | Filete barra–chapa de nudo, tensión normal | 451 (K4): unión en cruz con filete doble, transversal a la tensión | σ⊥ en la garganta, método elástico (D-105) | 1.4 | -0.95 | 24.3 | **0.06** Verifica | LC 8, IZQUIERDA-CENTRO | Corresponde. Antes rotulado 448 (tubo con tubo); misma curva K4, sin cambio numérico. |
| NS-8 | Filete chapa–cordón o riel, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | -129.3 | 0.34 | 78.6 | **1.65** NO VERIFICA | LC 8, DERECHA | Corresponde. No hay caso K3 para filete en cruz. Sin la corrida de contrapeso 40 kN: 1.65. |
| NS-8 | Filete chapa P8–tubo, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | -97.0 | 0.34 | 78.6 | **1.23** NO VERIFICA | LC 8, DERECHA | Corresponde. Sin la corrida de contrapeso 40 kN: 1.23. |
| NS-8 | Filete chapa P10–tubo, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | -77.6 | 0.34 | 78.6 | **0.99** Verifica | LC 8, DERECHA | Corresponde. Sin la corrida de contrapeso 40 kN: 0.99. |
| NS-8 | Filete chapa–columna o montante, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | -56.9 | 0.34 | 78.4 | **0.73** Verifica | LC 8, DERECHA | Corresponde. |
| NS-8 | Barra (tubo) en el fin de la ranura | 443 (K4): elemento atravesado por una chapa que termina a escuadra, filete de calidad especial | N / área neta del tubo | -44.8 | 0.34 | 78.4 | **0.57** Verifica | LC 8, DERECHA | Corresponde. La t.18 pide filete de calidad especial en el extremo: requisito de taller (t.9, sin entallas). |
| NS-8 | Chapa de nudo en el extremo de la barra | 345 (K3): elemento en cuyo extremo se fijan piezas con filete, extremo del cordón de calidad especial | N / (ancho de Whitmore × espesor), más momentos si los hay | -40.0 | 0.35 | 121.1 | **0.33** Verifica | LC 10, DERECHA | CHEQUEO AGREGADO en esta auditoría: no estaba en las memorias. Exige amolar sin entallas el extremo del filete barra–chapa (D-11). Con filete de calidad normal (449, K4): 0.51. |
| NS-8 | Filete tubo contra tubo | 448 (K4) | σ⊥ en la garganta (D-105) | 12.0 | -0.94 | 24.3 | **0.49** Verifica | LC 8, IZQUIERDA | Corresponde. |
| NS-8 | Tubo en el extremo de sus chapas | 442 (K4) | Tensión de la barra en la estación del nudo (D-110) | -33.6 | 0.66 | 118.2 | **0.28** Verifica | LC 17, IZQUIERDA | Corresponde. |
| NS-10 superior | Filete barra–chapa de nudo, tensión normal | 451 (K4): unión en cruz con filete doble, transversal a la tensión | σ⊥ en la garganta, método elástico (D-105) | 2.5 | -0.80 | 25.9 | **0.10** Verifica | LC 8, DERECHA-CENTRO | Corresponde. Antes rotulado 448 (tubo con tubo); misma curva K4, sin cambio numérico. |
| NS-10 superior | Filete chapa–cordón o riel, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | -24.4 | 0.13 | 62.2 | **0.39** Verifica | LC 9, RUEDA IZQ - CENTRO DERECHO | Corresponde. No hay caso K3 para filete en cruz. |
| NS-10 superior | Filete chapa–columna o montante, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | -4.4 | -0.56 | 35.2 | **0.12** Verifica | LC 8, RUEDA DER - CENTRO IZQUIERDO | Corresponde. |
| NS-10 superior | Barra (tubo) en el fin de la ranura | 443 (K4): elemento atravesado por una chapa que termina a escuadra, filete de calidad especial | N / área neta del tubo | -45.7 | 0.39 | 84.3 | **0.54** Verifica | LC 8, RUEDA IZQ - CENTRO DERECHO | Corresponde. La t.18 pide filete de calidad especial en el extremo: requisito de taller (t.9, sin entallas). |
| NS-10 superior | Chapa de nudo en el extremo de la barra | 345 (K3): elemento en cuyo extremo se fijan piezas con filete, extremo del cordón de calidad especial | N / (ancho de Whitmore × espesor), más momentos si los hay | 25.6 | -0.83 | 44.7 | **0.57** Verifica | LC 8, DERECHA-CENTRO | CHEQUEO AGREGADO en esta auditoría: no estaba en las memorias. Exige amolar sin entallas el extremo del filete barra–chapa (D-11). Con filete de calidad normal (449, K4): 1.02. |
| NS-10 superior | Filete tubo contra tubo (transversal o columna sobre cordón) | 448 (K4): barras tubulares unidas con filete | σ en la garganta efectiva, AISC K5 (D-105) | 26.4 | 0.37 | 69.3 | **0.38** Verifica | LC 8, RUEDA IZQ - CENTRO DERECHO | Corresponde, calidad normal. Con filete de calidad especial sería 348 (K3). |
| NS-10 superior | Filete columna o montante sobre el riel o cordón | 448 (K4); 348 (K3) donde D-108 pide calidad especial | σ en la garganta efectiva (D-105) | -16.0 | -0.47 | 36.9 | **0.43** Verifica | LC 9, RUEDA IZQ - CENTRO DERECHO | Corresponde. Donde figura K3, el taller debe dejar el pie del filete sin entallas (t.9). |
| NS-10 superior | Cordón o riel en el extremo de una chapa soldada | 442 (K4) | Tensión de la barra en la estación del nudo de RISA (D-110) | -68.7 | 0.42 | 87.6 | **0.78** Verifica | LC 9, RUEDA IZQ - CENTRO DERECHO | Corresponde por figura. No hay caso K3 sin cortar las esquinas de la chapa (342), que no se hará. |
| NS-10 inferior | Filete barra–chapa de nudo, tensión normal | 451 (K4): unión en cruz con filete doble, transversal a la tensión | σ⊥ en la garganta, método elástico (D-105) | -1.7 | -0.91 | 31.5 | **0.05** Verifica | LC 11, RUEDA IZQ - CENTRO DERECHO | Corresponde. Antes rotulado 448 (tubo con tubo); misma curva K4, sin cambio numérico. |
| NS-10 inferior | Filete chapa–cordón o riel, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | 10.8 | -0.57 | 28.8 | **0.38** Verifica | LC 11, RUEDA DER - CENTRO IZQUIERDO | Corresponde. No hay caso K3 para filete en cruz. |
| NS-10 inferior | Filete chapa–columna o montante, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | 4.9 | -0.68 | 27.4 | **0.18** Verifica | LC 11, RUEDA DER - CENTRO IZQUIERDO | Corresponde. |
| NS-10 inferior | Barra (tubo) en el fin de la ranura | 443 (K4): elemento atravesado por una chapa que termina a escuadra, filete de calidad especial | N / área neta del tubo | 17.8 | -0.68 | 27.4 | **0.65** Verifica | LC 11, RUEDA DER - CENTRO IZQUIERDO | Corresponde. La t.18 pide filete de calidad especial en el extremo: requisito de taller (t.9, sin entallas). |
| NS-10 inferior | Chapa de nudo en el extremo de la barra | 345 (K3): elemento en cuyo extremo se fijan piezas con filete, extremo del cordón de calidad especial | N / (ancho de Whitmore × espesor), más momentos si los hay | 34.4 | -0.74 | 47.5 | **0.72** Verifica | LC 11, RUEDA DER - CENTRO IZQUIERDO | CHEQUEO AGREGADO en esta auditoría: no estaba en las memorias. Exige amolar sin entallas el extremo del filete barra–chapa (D-11). Con filete de calidad normal (449, K4): 1.29. |
| NS-10 inferior | Filete tubo contra tubo (transversal o columna sobre cordón) | 448 (K4): barras tubulares unidas con filete | σ en la garganta efectiva, AISC K5 (D-105) | -21.5 | -0.48 | 36.7 | **0.59** Verifica | LC 9, RUEDA IZQ - CENTRO DERECHO | Corresponde, calidad normal. Con filete de calidad especial sería 348 (K3). |
| NS-10 inferior | Cordón o riel en el extremo de una chapa soldada | 442 (K4) | Tensión de la barra en la estación del nudo de RISA (D-110) | 85.0 | 0.42 | 74.2 | **1.15** NO VERIFICA | LC 8, RUEDA IZQ - CENTRO DERECHO | Corresponde por figura. No hay caso K3 sin cortar las esquinas de la chapa (342), que no se hará. Sin la corrida de contrapeso 40 kN: 0.92. |
| NS-9 | Filete tubo contra tubo (transversal o columna sobre cordón) | 448 (K4): barras tubulares unidas con filete | σ en la garganta efectiva, AISC K5 (D-105) | -15.1 | 0.70 | 118.2 | **0.13** Verifica | LC 17, IZQUIERDA | Corresponde, calidad normal. Con filete de calidad especial sería 348 (K3). |
| NS-9 | Filete tubo contra tubo (transversal o columna sobre cordón) | 448 (K4): barras tubulares unidas con filete | σ en la garganta efectiva, AISC K5 (D-105) | 2.6 | 0.38 | 70.1 | **0.04** Verifica | LC 11, DERECHA | Corresponde, calidad normal. Con filete de calidad especial sería 348 (K3). |
| NS-9 | Filete chapa–cordón o riel, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | 7.2 | 0.24 | 57.7 | **0.12** Verifica | LC 11, DERECHA | Corresponde. No hay caso K3 para filete en cruz. |
| NS-9 | Chapa R-ALA, metal base junto al filete | 447 (K4): perfiles armados unidos con filete | tensión de la chapa | 3.6 | -0.84 | 25.2 | **0.14** Verifica | LC 11, DERECHA | Corresponde. |
| NS-9 | Filete chapa–cordón o riel, tensión normal | 451 (K4) | σ⊥ en la garganta (D-105) | -20.0 | 0.73 | 118.2 | **0.17** Verifica | LC 17, IZQUIERDA | Corresponde. No hay caso K3 para filete en cruz. |
| NS-9 | Cordón o riel en el extremo de una chapa soldada | 442 (K4) | Tensión de la barra en la estación del nudo de RISA (D-110) | 1.6 | 0.27 | 60.8 | **0.03** Verifica | LC 11, DERECHA | Corresponde por figura. No hay caso K3 sin cortar las esquinas de la chapa (342), que no se hará. |

## 5. Tabla punto por punto: uniones abulonadas y barras

| Memoria | Punto | Caso t.18 | Curva | DCR | Auditoría |
|---|---|---|---|---|---|
| UA-1 junta EI/HI | Chapa EI, sección neta | W12 | W1 | **1,01** sola; 0,86 paquete | Antes con K3 (1,60). Corresponde W1. |
| UA-1 | Par de HI, sección neta | W21 | W2 | **0,82** | Antes con K3 (1,17). Corresponde W2. |
| UA-1 | Chapa EI en la boca del larguero | 442 (K4) | K4 | **2,10** | Corresponde: el tubo termina a escuadra sobre la chapa. |
| UA-1 | Par de HI en la boca | 442 (K4) | K4 | **1,22** | Corresponde. |
| UA-1 | Larguero en el fondo de la ranura | 443 (K4) | K4 | **1,09** | Corresponde. |
| UA-1 | Filetes chapa–larguero | 443 σ⊥ y t.24 τ∥ | K4, t.24 | 0,27 y 0,48 | Corresponde. |
| UA-2 llave ES/HS | Chapas HS y ES, sección neta | W12 | W1 | **0,96** y 0,48 | Antes con K3 (2,21 y 1,11). |
| UA-2 | Chapas en el pie del filete | 451 (K4) | K4 | **2,81** y **1,41** | Caso corresponde; demanda abierta. |
| UA-2 | Filetes | 451 σ⊥, t.24 | K4 | 0,71 y 0,05 | Corresponde. |
| UA-3 llave E/H | Chapa E y chapa H en la cara del tubo | 451 (K4) | K4 | **0,99** y 0,68 | Corresponde. |
| UA-3 | Filetes de E y de H | 451 (K4) | K4 | **1,48** y **1,01** | Corresponde. |
| UA-3 | Chapa agujereada | W12 | W1 | 0,06 | Antes con K4. |
| UA-4 empalme del riel | Chapas y alma del riel en los agujeros | W11, W12 | W1, valor mínimo 98 N/mm² para todo κ | 0,69 y 0,66 | Lado seguro, declarado. |
| UA-5 brida BLT | Filetes UT, G1 y G2 | 451 (K4), t.24 | K4 | 0,29; 0,87; **1,62** | Contrastado por texto. |
| UA-6 brida BS | Chapa G y filetes G1, G2 | 451 (K4), t.24 | K4 | 0,60; 0,42; 0,21 | Contrastado por texto. |
| UA-7 brida BSR | Filetes W1 (448), W2 y W3 (451) | K4, t.24 | K4 | 0,58 máx. | Contrastado por texto. |
| Barras | Riel HEB, sección corriente | 347 (K3) | K3 | 0,92 | Exige calidad especial. Con 447 (K4): 1,46. |
| Barras | Cordón inferior 120×120 | 347 (K3) | K3 | 0,88 | Con K4: 1,32. |
| Barras | Montantes 50×50, extremo soldado | 348 (K3) | K3 | 0,71 | Con 448 (K4): 1,25. |
| Barras | Demás barras, extremo soldado | 348 (K3) | K3 | ≤ 0,51 | Con K4: ≤ 0,91. |
| Barras | Riel HEB en extremos a escuadra de R-ALA y cartelas | 442 (K4) | K4 | **1,46** | Por figura, R-ALA es 441 (misma K4). |
