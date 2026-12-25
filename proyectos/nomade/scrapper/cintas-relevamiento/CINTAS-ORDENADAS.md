# 10.07 - CT Móvil y 10.08 - CT Colectora, ordenadas

24 dic 2026. Armadas en copia local; nada pasado a G:. Los archivos de Sur Técnica no se tocaron. CT = cinta transportadora.

## Controles
| Control | 10.07 - CT Móvil | 10.08 - CT Colectora |
|---|---|---|
| Piezas activas, nueva contra hoy | 4115 de 4115 | 6179 de 6179 |
| Mayor diferencia de posición | 0,00005 mm | 0,00005 mm |
| Cuerpos, caras y volumen | iguales | iguales |
| Componentes con «Fijar» | 0 de 318 | 0 de 424 |
| Componentes con grados libres | 0 | 0 |
| Avisos | 0 en 87 archivos | 0 en 102 archivos |

- Copia del puente con las dos cintas nuevas (`puente_cintas.py`): 0 errores, 0 avisos, 0 fijos en el ensamble general; el resto del puente no se mueve; las 7 vistas muestran las mismas piezas de cinta que hoy.
- Choques de las dos cintas con el puente y entre sí (`ucp_choques.py`): 92 pares vecinos y 4 choques, los mismos antes y después (bulones M20x50 de los 2 apoyos fijos contra el alma, 2199,1 mm³ cada uno). Base de la CT Móvil sobre los calces: 1225,00 mm.
- Mudanza de carpeta (`mudanza.py`): las 187 piezas y conjuntos abren desde el destino aunque los originales sigan existiendo; 0 avisos, 0 mm de corrimiento.
- Al abrir, SolidWorks pide regenerar (aviso 32); al regenerar no se mueve nada.

## Qué hay que saber
- La 10.07 y los comprados quedan como sólidos, sin operaciones. En la 10.08 la mayoría de las piezas de estructura conserva sus operaciones; van como sólido los 6 bastidores, el poncho de motores y el UPN 100 de los soportes de motor, porque sus agujeros están hechos en el ensamble.
- Bastidores de la Colectora: 3 distintos de 2 m y 3 de 6 m (`- 01`, `- 02`, `- 03`).
- Estación portante, rodillo de carga y rodillo de retorno de la Móvil tienen una variante `- módulo 6 m`: ese módulo trae otro rodamiento.
- `Comerciales` es una sola para las dos cintas. En 8 comprados el modelo de la Colectora difiere del de la Móvil y lleva `- CT Colectora` en el nombre.
- Las 57 piezas suprimidas de la Colectora no pasaron; entre ellas hay 4 `CT 7 - PATA 1`.
- La 10.07 abre con todo visible. La vista «Retorno oculto» repite las 208 piezas ocultas de hoy y es la que usa la copia del puente.
- Agujeros corridos, faltantes y patas de los tramos 6 y 7: tal cual.
- `SKF 6205` y `Circlip DIN 471 25x1,2` se llaman igual que en `10.04-Carro Redler`: SolidWorks no abre a la vez dos archivos homónimos. No hay nombres repetidos con el puente.

## Bulonería de la Colectora sin medida
2515 piezas de Toolbox están en la configuración genérica. Falta la medida de: rodamientos (630), circlips (1260), arandelas (213), arandelas elásticas (198), bulones (198) y tuercas (16). Ninguna pieza tiene material cargado.

## (a) Se puede pasar a G: sin tocar el puente
Carpeta nueva propuesta `10-Frac-sand Silo\10.07 y 10.08 - Cintas\V_Actual`, con `10.07 - CT Móvil`, `10.08 - CT Colectora` y `Comerciales`: 187 archivos, 70,3 MB, uno por uno en `lista-para-g.csv`. Son todos nuevos: no se reemplaza ni se borra nada. Hoy no existe ninguna carpeta 10.07 ni 10.08 en G:. Falta la aprobación de Fede.

## (b) Obliga a tocar el puente: en espera
Fede, 24 dic: «El puente ya está terminado, no cambies nada en eso».
- `10.03-Scrapper\V_Actual\10.03 - Scrapper.SLDASM`: cambiar las dos cintas por las nuevas y sus 6 relaciones. Es el único archivo CAD del puente que cambia.
- Los STEP del puente que muestran las cintas habría que volver a exportarlos.

Mientras tanto el puente sigue cargando las cintas de Sur Técnica: un cambio hecho en 10.07 o 10.08 no se ve en el puente.
