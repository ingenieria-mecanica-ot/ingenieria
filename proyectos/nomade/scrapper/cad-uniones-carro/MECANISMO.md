# Carro del redler: mecanismo con topes, sin configuraciones de posición

28 dic 2026, pedido de Fede: que quede como mecanismo con los topes bien delimitados, porque las configuraciones ralentizan el ensamble. Hecho solo en la copia local `C:\ingenieria\carro-uniones-20261228\V_Actual`. G: no se tocó. Cambió un solo archivo: `10.04 - Carro Redler.SLDASM`.

## Configuraciones del carro

| Configuración | Tipo | Ahora |
|---|---|---|
| Pistones | Variante | Queda. Mecanismo con tope |
| Tensores | Variante | Queda. Mecanismo con tope |
| Recorrido | Posición | Quitada (era la que tenía el tope) |
| Recorrido mínimo, actual y máximo | Posición | Quitadas |

Las de posición solo cambiaban tres relaciones: el ángulo fijo de 30°, el largo del cilindro entre ojos y el límite de giro. Las configuraciones de los subensambles son todas de variante o de mano (izquierda o derecha, motriz o libre, atrás o adelante) y no se tocaron. Los display states no dependían de ellas.

## Topes

Son dos límites de giro de los enganches del redler alrededor del bulón, uno por variante. Los ángulos salen de las posiciones medidas del bulón y de los ojos.

| Variante | Qué hace tope | Largo entre ojos (mm) | Giro (°) | Giro desde la posición nominal de 30° |
|---|---|---|---|---|
| Pistones | Cilindro Moro 70008 | 520 a 723 | 25,54 a 35,62 | −4,46 / +5,62 |
| Tensores | Tensor de arriba, Green Pin G-6313 1″×6″ | 447 a 554 | 26,94 a 31,67 | −3,06 / +1,67 |

- En «Tensores» el redler estaba clavado a 30°. Ahora se mueve, y los tensores se alargan o se acortan solos.
- El tensor de abajo (1″×12″, 598 a 859 mm) admite de 18,63° a 31,78°: llega al tope después que el de arriba.
- Los largos de los tensores son los del catálogo Green Pin que ya estaban en el registro (`carro/detalle_regulacion.py` y `carro/detalle_componentes.py`). El catálogo no se volvió a leer en esta sesión.
- El tope es un ángulo: si cambian el bulón o los ojos, hay que recalcularlo.
- La relación «Redler - ángulo fijo 30°» quedó suprimida, para volver a la posición nominal cuando haga falta.

## Prueba de arrastre y choques en los extremos

Arrastre por programa (`scripts/mecanismo.py`): pasos de 1°, de 0,01° hasta el tope y tirones de 3° contra él.

| Variante | Extremo | Giro (°) | Largo medido (mm) | Choques nuevos contra 30° |
|---|---|---|---|---|
| Pistones | Abierto | 25,55 | 722,8 | 0 |
| Pistones | Cerrado | 35,62 | 520,1 | 0 |
| Tensores | Abierto | 26,94 | arriba 554,0; abajo 695,1 | 0 |
| Tensores | Cerrado | 31,67 | arriba 447,1; abajo 600,2 | 0 |

Un tirón brusco de 3° por programa contra el tope puede dejar los enganches fuera de lugar en pantalla. Al reconstruir vuelven al tope.

Carro completo a 30°, contra la copia previa: 0 errores nuevos, los mismos 188 choques uno por uno, 0 componentes fijos y las mismas piezas (779 y 815).

## Tiempos

Apertura de «Pistones» en solo lectura, 28 dic a la tarde, alternando los archivos. Reemplaza la medición única anterior, hecha con la PC sin memoria libre.

| Qué se abre | Apertura (s) | Reconstrucción (s) |
|---|---|---|
| Chapas nuevas, general con 6 configuraciones (mediana de 3, disco local) | 44,1 | 4,6 |
| Chapas nuevas, general con 2 configuraciones (mediana de 3, disco local) | 42,3 | 5,5 |
| Carro de la mañana, antes de las chapas nuevas (5 pasadas, disco local; 30 piezas las toma de G:) | 25,6 a 27,9 | 3,9 a 5,6 |
| Carro de ahora, desde G: (2 pasadas) | 59,1 y 48,0 | 4,6 y 4,5 |

- Quitar las configuraciones de posición casi no cambia la apertura: 1,8 s.
- El carro abre más lento que a la mañana, entre 11 y 23 s más en disco local (39 a 49 s en todas las pasadas). La causa probable son los croquis maestros y las relaciones en contexto de las chapas. **Sin comprobar:** Fede aceptó estos tiempos el 28 dic y la búsqueda se frenó.

## STEP

Ninguno salía de una configuración de posición. Los dos del conjunto son «Pistones V8» y «Tensores V8», y los demás son nudos sueltos. Para sacar un STEP en otra posición: arrastrar hasta ahí y exportar. Para la nominal, activar «Redler - ángulo fijo 30°».

**Rehechos el 28 dic a las 18:26, a pedido de Fede:** los dos conjuntos («Pistones V8» y «Tensores V8»), NC-08, NC-17, UC-01, UC-02, UC-03 y `Nudos Carro.zip`. Mismos nombres, AP214 (el de Tensores estaba en AP203). Los demás nudos siguen vigentes.

- Control: 715 y 748 piezas en los conjuntos, una más que las visibles con sólido: el STEP incluye `eBom-FreeParts`, vacía, del soporte SKF. Nudos con las mismas piezas y volumen.
- Volumen pieza por pieza de «Pistones»: coinciden todas las propias. Difieren comprados: el STEP lleva los 48 sólidos del Lentax y en el ensamble se midió 1; el STEP viejo tenía los mismos.
- El STEP de Tensores tiene 2 N2 menos que el del 23 dic (pórtico delantero): el modelo ya venía así.
- «Tensores» abre con el aviso 2 de SolidWorks (archivo no encontrado). Ya salía a la mañana, antes de estos cambios, y no falta ninguna pieza. Causa sin buscar.
- Respaldo de los anteriores y sha1: `C:\ingenieria\respaldo-G-20261228-step`.

## Puente

`10.03 - Scrapper.SLDASM` cargaba el carro en «Recorrido mínimo», una de las configuraciones quitadas. Con OK de Fede (28 dic, 17:05) pasó a «Pistones»; no cambió nada más en ese archivo. De 94 ensambles de los otros equipos con `V_Actual`, es el único que usa el carro.

## Pase a G: (28 dic, 17:23)

Aprobado por Fede el 28 dic a las 16:50 (carro) y 17:05 (puente). Script: `scripts/pasar_a_g.py`.

- 40 archivos: el puente, 29 chapas y 10 ensambles del carro. No se borró ni se agregó ninguno.
- Respaldo y listas sha1 (`sha1.txt`, anteriores; `sha1-nuevos.txt`, los de ahora): `C:\ingenieria\respaldo-G-20261228-uniones`.
- Otros 39 archivos de la copia tenían otro sha1 solo porque los ensambles los regrabaron. No se pasaron.
- Después del pase: los otros 187 archivos del carro y 113 del puente siguen con su sha1, y la Toolbox de la PC no cambió.

| Control abriendo desde G:, en solo lectura | Resultado |
|---|---|
| Carro, «Pistones» | 779 piezas, 9 115,95 kg, 0 errores nuevos, 0 fijos, mismos 188 choques, topes 25,55° y 35,62° |
| Carro, «Tensores» | 815 piezas, 9 211,44 kg, 0 errores nuevos, 0 fijos, mismos 188 choques, topes 26,94° y 31,67° |
| Puente | 0 errores; mismas piezas, configuraciones, posiciones y bulones que antes, salvo el carro; 33 931 kg |

- El peso del puente no se había medido antes del cambio; se comparó la lista completa de piezas y configuraciones (13 022 sin el carro).
- El carro pesa 0,1 kg menos que en la copia local. Es el grabado del código en los tubos 80×80 y 50×50, que se rehízo al regrabarlos en la copia. En G: están los tubos originales.

## Los 188 choques

Ya estaban antes de estos cambios. El control de la mañana daba 0 porque tomaba cada subensamble como una pieza. Entre subensambles sigue habiendo 0; los 188 están adentro.

| Dónde | Cantidad | Qué son |
|---|---|---|
| Testera, comprados | 56 | DRS 200 con su eje motriz (48) y eje con Lentax (8) |
| Redler (10.06), rodillos repetidos | 80 | Los rodillos Ø101x998 04 a 07 del Bastidor central ocupan el lugar de los 08 a 11 del ensamble 10.06 |
| Redler (10.06), otros | 52 | Banda con cangilón esquemático, soportes SKF con sus bulones y cáncamos, contactos de 0 a 1 mm³ |

Entre piezas propias del carro (10.04): ninguno. A revisar en 10.06, no se tocó: los rodillos repetidos, que suman piezas y peso de más, y el «Cáncamo módulos-3», que entra 124 789 mm³ en la base del soporte SKF SNL 524-620 «cola 1».

## Volver atrás

`C:\ingenieria\carro-uniones-20261228\_control\antes-mecanismo\10.04 - Carro Redler.SLDASM` (sha1 `dfdd097f9139…`), con las seis configuraciones.
