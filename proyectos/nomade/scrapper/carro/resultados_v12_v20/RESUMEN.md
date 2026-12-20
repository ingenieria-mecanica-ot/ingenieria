# Resultados de RISA: carro V12 y puente V20 (19 dic 2026)

Datos tal como los reporta RISA-3D V23, sin modelos propios. kN, kN·m, mm. N > 0 es compresión.
Los esfuerzos ya traen el ν de las combinaciones (I 1,5 · II 1,33 · III 1,2); VU, S y MONT van con ν = 1.
UC es el uso del code check AISC de RISA: es control, no la verificación por ISO 5049-1 / CIRSOC.

## ADVERTENCIA: los resultados del V20 (parte B) no son válidos para verificar

Al armar los V20 se perdieron las liberaciones del vínculo rueda-riel que tenía la V19 (3584 en las ruedas del
lado -X y 3712 en las del lado +X). El carro quedó fijo al riel: en M431, I-1f, cada rueda delantera le pasa
147 kN horizontales y 7,4 kN·m al HEB120, y la compresión del HEB cae de 248 a 101 kN entre ruedas. Afecta usos,
flechas, descenso de la punta, testera y piezas de regulación de la parte B. La parte A (carro solo) no cambia:
sus apoyos ya liberan X en dos ruedas. Reemplazado por los V21 (`carro/v21_desde_v19.py`).

## Antes de usar los datos

1. **El V20 lleva la geometría del carro V10, no la V12.** En la V12 la punta del redler (N20/N59) está en
   (±612,5; 82,7; 3322,7) y en la V10/V20 en (±612,5; 446,6; 3510,1). El puente no se corrió con la V12.
2. **Los .r3d V20 guardados en Drive no son los que se corrieron:** los 14 reportes tienen los tubos 80x80 del
   carro (columnas y refuerzos) en 80X80X6.35 y los .r3d dicen 80X80X4.75. Nudos y barras coinciden en los 14.
3. La comparación con V19_Roz mezcla tres cambios: carro nuevo, nudos sueltos eliminados y longitudes sin
   arriostrar cargadas (18 dic). La baja de los largueros de la cinta es por las longitudes, no por el carro.
4. Sin límite de flecha del puente ni de la punta (D-100): las flechas se informan para corregir alturas.

## A) Carro solo, V12

| | Tensores | Pistón |
|---|---|---|
| UC máx | 0,859 M16 y 0,836 M14 (80X80X6.35, III-5a) | 0,652 M207 y M223 (50X50X3.2, III-5a) |
| Pieza de regulación, tracción máx (III-5a) | 30,5 M104/M105 · 23,6 M131/M132 | 58,6 M131/M132 |
| Pieza de regulación, menor tracción | 6,3 (S2, M131/M132) | 21,4 (S2) |
| Combinaciones con la regulación en compresión | ninguna de 74 | ninguna de 74 |
| Descenso de la punta en servicio (S1) | 11,5 | 12,8 |
| Descenso de la punta en montaje (MONT-1 / MONT-2) | 4,3 / 4,9 | 5,6 / 6,2 |
| Descenso máx con ν (III-5a) | 47,0 | 49,4 |
| Rueda, Ry máx (I-1e) | 65,2 | 65,2 |
| Ruedas que despegan (z = −750, N2 y N74) | III-5a y VU-III5a, hasta −3,8 | III-5a y VU-III5a, hasta −4,1 |

Uso del tensor G-6313 (modelado como barra D16.6): 0,72 en III-5a.

## B) Puente V20, 7 posiciones

| | V19_Roz | V20 Tensores | V20 Pistón |
|---|---|---|---|
| UC máx del puente | 1,140 (M57, larguero cinta) | 0,890 (M431, HEB120) | 0,883 (M431, HEB120) |
| HEB120 del riel del carro | 0,820 | 0,890 | 0,883 |
| Larguero de la cinta | 1,140 | 0,530 | 0,530 |
| Transversal C80 | 0,532 | 0,613 | 0,626 |
| Barras del puente con UC > 1 | 1 | 0 | 0 |
| Flecha máx del puente en servicio | 17,7 | 16,6 | 16,5 |
| Flecha máx del puente con ν | 26,5 | 24,9 | 24,8 |
| Ry máx por rueda del puente (I-3b, IZQUIERDA) | 144,6 | 149,0 | 148,0 |
| Ry mín por rueda del puente (VU-III2b) | −9,2 (DERECHA) | 23,0 | 23,0 |

HEB120 con UC > 0,8 en V20: M428, M429, M430, M431, M439 y M443.

Descenso de la punta del redler en servicio (V19 / Tensores / Pistón):

| Posición | V19 | Tensores | Pistón |
|---|---|---|---|
| IZQUIERDA | 7,9 | 17,1 | 18,6 |
| IZQUIERDA-CENTRO | 17,1 | 25,4 | 26,8 |
| RUEDA DER - CENTRO IZQUIERDO | 23,2 | 30,8 | 32,3 |
| CENTRADO | 24,0 | 31,3 | 32,9 |
| RUEDA IZQ - CENTRO DERECHO | 23,1 | 30,8 | 32,3 |
| DERECHA-CENTRO | 21,2 | 29,0 | 30,5 |
| DERECHA | 13,4 | 22,1 | 23,6 |

En todo el recorrido la punta varía 14,2 mm (Tensores) y 14,3 mm (Pistón) en servicio.

Carro dentro del puente: ninguna pieza de regulación entra en compresión; tracción máx 30,6 por tensor y
45,4 por pistón (III-5a).

## Controles

- Los .txt de V19 tienen el SHA256 del repo. El tamaño de los 14 de V20 es igual al de Drive.
- Cantidad de filas = nudos × combinaciones resueltas (74 en el carro, 125 en el puente).
- Reacciones extremas de los 14 V20 recalculadas con otra lectura (awk) sobre el texto: iguales.
- Orden de Lb y-y / Lb z-z cargado el 18 dic, confirmado por la resistencia que reporta RISA: HEB120 M431 sigue en
  531,6 kN (no cambió el eje débil) y el larguero M50 pasó de 238,5 a 330,8 kN.
- No se revisó la verificación por ISO 5049-1 / CIRSOC: queda para el hilo de verificación.

## Archivos

- `carro_1_usos`, `carro_2_axial_regulacion`, `carro_3_extremos`, `carro_4_punta`, `carro_5_ruedas` (Tensores y Piston).
- `puente_1_usos_por_barra`, `puente_2_usos_por_familia`, `puente_3_flechas`, `puente_4_punta_redler`,
  `puente_5_reacciones`, `puente_6_axial_regulacion`.
- `lector.py`, `tablas_carro.py`, `leer_a_pkl.py` (un reporte a .pkl) y `tablas_puente.py`.

Fuente: `10.04-Carro Redler\RISA\Redler_V12 - *.txt` (19 dic 20:50), `10.03-Scrapper\RISA\V20_*\*.txt`
(19 dic 21:18 a 22:00) y `datos-risa/V19_Roz` del repo.
