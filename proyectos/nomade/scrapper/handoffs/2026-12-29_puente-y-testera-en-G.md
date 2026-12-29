# Puente (clip y nervios) y testera del carro: pasados a G:

29 dic 2026, 20:45 ART, PC LaurusFede. Fede autorizó el pase en la tarjeta «Sí, reemplazar en G:» (20:30 ART). El detalle de los cambios, las masas y los choques está en `2026-12-29_puente-y-testera-en-copia-listos.md`.

## Qué se pasó
Lista con el sha1 de cada archivo en G: y el MD5 de los STEP: `cad-puente-clip/pasado-a-G-20261229.csv` (29 archivos).
- **Puente:** 7 archivos, 2 de ellos nuevos (`10.03.01.03 - BLT - G - G3` y `Comerciales\Clips\Clip VA 105-36-13`), y 4 STEP.
- **Carro:** 10 archivos.
- **STEP del carro** a 539 y 639, con sus partes (6 archivos) en la carpeta nueva `_partes`.

El sha1 de los conjuntos y piezas con referencias no es el de `pase-a-G-20261229.csv`: se reescribieron 69 rutas de `C:` a `V_Actual` de G: antes de copiar.

## Respaldo y vuelta atrás
`C:\ingenieria\respaldo-G-20261229-antes-puente-y-testera`: los 19 archivos reemplazados y los 2 STEP del carro, con la misma estructura de carpetas que G:. Para volver: copiarlos encima y apartar los 2 archivos nuevos y `_partes`.

## Control, abierto desde G: en solo lectura
| | Puente | Carro (Pistones) |
|---|---|---|
| Componentes (copia / G:) | 14161 / 14161 | 1188 / 1188 |
| Errores | 0 | 0 |
| Archivos que faltan | 0 | 0 |
| Componentes cargados de `C:\ingenieria` | 0 | 0 |
| Choques | 54, los mismos pares y volúmenes que en la copia | 161, idénticos a los de la copia |

- Puente: 20 clips y 8 nervios activos, 0 componentes con Fix, carro en configuración Pistones. Los choques se buscaron alrededor de la unión cinta–puente y de la brida BLT, no en todo el puente.
- 5 piezas comerciales del carro (LENTAX KL2, retén SKF, NSK 22216, cuerpo y vástago Rexroth) recuerdan el STEP de `C:\ingenieria` del que se importaron. No están en la lista del pase, abren bien y no dependen de esa ruta para cargar.
- El sha1 de los 29 archivos no cambió después de abrir.

## Abierto
1. Choques conocidos, sin tocar por decisión de Fede: 3 soportes de retorno (−4219, +6269, +8319) y los 4 agujeros Ø22 que faltan en la UPN 140 de los fijos.
2. Planos y DXF de las piezas que cambiaron: desactualizados, no pedidos.
3. No se probó la apertura en la DESKTOP.
4. Dos candados viejos (`~$`, 4 dic) de KBP y KBR M20x60 en `10.03.01.04 - Accesorios`: no estorbaron, no se tocaron.
5. Las copias de trabajo de `C:\ingenieria` quedan viejas: desde ahora la buena es G:.
