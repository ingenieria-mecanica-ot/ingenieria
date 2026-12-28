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

Medidos una sola vez, abriendo «Pistones» de la copia local. El archivo pasó de 10,4 a 8,4 MB y la apertura de 97,7 a 79,3 s. La reconstrucción total dio 30 s antes y 60 s después, pero la PC tenía menos de 1 GB de memoria libre: **el dato no es confiable y falta repetirlo**.

## STEP

Ninguno salía de una configuración de posición. Los dos del conjunto son «Pistones V8» y «Tensores V8», y los demás son nudos sueltos. Para sacar un STEP en otra posición: arrastrar hasta ahí y exportar. Para la nominal, activar «Redler - ángulo fijo 30°».

## El puente depende de una configuración quitada

`10.03 - Scrapper.SLDASM`, en G:, carga el carro en «Recorrido mínimo» (leído el 28 dic, en solo lectura). De 94 ensambles de los otros equipos con `V_Actual`, es el único que usa el carro. Antes de pasar el carro a G: hay que cambiarlo a «Pistones», que ya existe hoy en G:. Espera el OK de Fede.

## Pase a G: (preparado, sin hacer)

Fede aprobó pasar el carro el 28 dic a las 16:50. Se frenó por lo del puente.

- 39 archivos en `_control\paso`: 29 chapas y 10 ensambles, con las rutas ya cambiadas de C: a G:. Lista: `_control\paso-lista.json`.
- Otros 39 archivos de la copia tienen otro sha1 solo porque los ensambles los regrabaron. No se pasan.
- G: tenía los mismos 226 archivos que al copiar y ninguno abierto. Hay que volver a comprobarlo justo antes de escribir.

## Volver atrás

`C:\ingenieria\carro-uniones-20261228\_control\antes-mecanismo\10.04 - Carro Redler.SLDASM` (sha1 `dfdd097f9139…`), con las seis configuraciones.
