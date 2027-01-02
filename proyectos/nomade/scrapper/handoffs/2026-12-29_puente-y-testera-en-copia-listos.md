# Puente (clip y nervios) y testera del carro: terminados en la copia, sin pasar a G:

Estado al 29 dic 2026, 20:40 ART, PC LaurusFede. **Nada pasó a G:.** El modo automático de Claude Code frenó la copia a G: y falta que Fede la autorice. Sigue a `2026-12-29_puente-clip-y-nervios-en-copia.md`.

## Rutas del carro en G:
Abierto desde G: en solo lectura: 1188 componentes, 0 errores, **ninguno carga de `C:\ingenieria`**. Cargan de `V_Actual` de G: y de la Toolbox local; 14 son virtuales, guardados dentro del soporte SKF SNL 524-620.
Lo que se vio desde la DESKTOP son 5 piezas comerciales importadas que recuerdan el STEP de origen en `C:\ingenieria\carro-v9-20261229`: reductor Lentax KL2, retén SKF 90x110x10, rodamiento NSK 22216, y cuerpo y vástago del cilindro Rexroth. No es una ruta de carga. No se tocó.

## Testera del carro (copia `C:\ingenieria\carro-v9-20261229\V_Actual`)
| Pieza | Cambio | Masa (kg) |
|---|---|---|
| CH1, chaveta de la rueda | 22×14×60, forma A; 1.2×45° del lado del eje, 0.7 del lado del cubo | 0.132 |
| CH2, chaveta del reductor | 14×9×107, forma AB, R7 hacia adentro, recta al ras de la punta; 1.2×45° del lado del eje, 0.5 del lado del cubo | 0.102 |
| EJ1 y EJ2, ejes | Chaveteros al largo nuevo, fondo R1.0 | 12.071 y 7.945 |
| RU1, rueda | Fondo del chavetero R0.5 | 18.148 |
| TT18, tapa de cabecera | Sin los 2 M10; operación «Corte láser» | 6.435 |

- Antes de los chaflanes, los volúmenes de CH1 y CH2 son los de `piezas.csv` (17026 y 13293 mm³). TT18 da menos que los 6.524 kg del paquete porque el modelo lleva esquinas R19.05 y grabado.
- Los M10 no tenían tornillos ni piezas asociadas. Se quitaron también sus círculos y ecuaciones del croquis `Maestro cabecera`.
- 0 errores en las tres configuraciones de la rueda, en las dos del cajón y en el carro; ningún componente cambió de posición.
- El chaflán 1.2×45° del lado del eje sigue por las puntas redondas de CH1 y CH2 (fuente: `cad-testera-propia/LEEME.md`, 4590ea58). La punta recta de CH2 queda sin chaflán de ese lado. Choque de las chavetas con el radio del chavetero: 0. Costado de apoyo recto sin cambio: 38 mm en CH1 y 100 mm en CH2.

## Puente (copia `C:\ingenieria\puente-clip-20261229\V_Actual`)
- **2 fijos:** iguales al original de G:, pieza por pieza (posición, cantidad de caras y área). La configuración suma el clip, suprimido.
- **Corregido:** el asiento y el poste abrían con el código grabado de otra configuración, y la chapa AHC con error de regeneración. Se resolvió con la marca «reconstruir al guardar» en todas las configuraciones y un segundo guardado sin tocar nada.
- **Control:** 0 errores en el puente y en sus 191 subconjuntos, 0 componentes con Fix; 20 deslizantes, 2 fijos, 20 clips, 20 AHM, 20 CUCM, 22 AHC, 8 nervios. Tope de AHC a 1225.00 en los 22 apoyos.
- **Llave en la brida BLT (32 M20×45 roscados):** radio libre alrededor de la cabeza, 35.1 como mínimo, contra el larguero 120×120, que ya estaba. Ningún nervio es el obstáculo más cercano. No hay criterio de llave escrito en el registro: se informa la medida.

### Choques conocidos, sin tocar (decisión de Fede: solo el puente)
| Choque | Medida |
|---|---|
| Soporte de retorno de −4219, los 2 lados | Asiento: 12.7×12.7×21 (1459 mm³). Chapa AHC: 11 de largo (314 mm³) |
| Soporte de +6269, los 2 lados | Asiento: 12.7×12.7×125 (8685 mm³). Chapa AHC: 125 de largo (6785 mm³). Clip: 184 mm³ |
| Soporte de +8319, los 2 lados | Asiento: 12.7×12.7×125 (8685 mm³). Chapa AHC: 120 de largo (6681 mm³). Clip: 184 mm³ |
| 4 M20 de los fijos con el alma de la UPN 140 | Ø20 por 7 de alma (2199 mm³ cada uno): faltan los 4 agujeros Ø22 |

La goma del clip aprieta 0.45 contra la UPN (49.7 mm³), como prevé el paquete.

### STEP
En `C:\ingenieria\puente-clip-20261229\step-salida`, AP214, con MD5 en `cad-puente-clip/MD5.txt`: `UCP - Movil` (13 sólidos), `UCP - Fijo` (16), `10.03 - Scrapper - Union Cinta Puente` y `10.03.01.03 - BLT - G` (5, con los 2 nervios). El conjunto se exportó con el carro oculto: el estado de visualización «Union Cinta Puente» del modelo lo deja a la vista.

## Pase a G:, pendiente
Lista exacta en `cad-puente-clip/pase-a-G-20261229.csv`: 21 archivos (7 del puente, 4 STEP, 10 del carro), con sha1 de origen y del archivo que hoy está en G:.
1. Comprobar que no haya candados en las carpetas de destino y que el sha1 de G: siga siendo el de la lista. A las 20:12 estaba igual en los 21.
2. Respaldar los 19 que se reemplazan en `C:\ingenieria\respaldo-G-<fecha>-puente-y-testera` (2 son nuevos: nervio G3 y clip).
3. Copiar, y reescribir en los 7 conjuntos las rutas de `C:` a `V_Actual` de G:.
4. Abrir los dos desde G: y repetir el control de rutas y errores.

Los STEP del carro a 539 y 639, con las chavetas nuevas, están en `C:\ingenieria\carro-v9-20261229\step-salida-testera`, con sus partes y MD5 en `_partes`. También falta pasarlos a G:, con respaldo de los actuales. Después del pase quedan viejos los planos y DXF de las piezas cambiadas.
