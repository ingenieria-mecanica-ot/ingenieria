# Chaflán 10×10 en BLT-G3 y NS7-G6-N y anillos Seeger, en G:; bulones M20 de los anclajes, en copia

29 dic 2026, noche, PC LaurusFede. Fede autorizó el pase a G: en la tarjeta «Sí, pasar todo a G:» (22:00 ART). Lista con sha1: `cad-chaflan-10x10/pasado-a-G.csv`. Respaldo: `C:\ingenieria\respaldo-G-20261229-antes-chaflan-y-seeger`. **Los M20 no están en G:.**

**Abiertos desde G: en solo lectura:** puente 14177 componentes, 0 errores, los mismos 54 choques, 34364.48 kg; carro 1196 componentes, 0 errores, ningún choque de los anillos, 9525.88 kg.

## Puente (copia `C:\ingenieria\puente-clip-20261229\V_Actual`)
- **Nervio BLT-G3 (8):** contorno (u al larguero, z a la placa) (10,0) (60,0) (60,20) (20,120) (0,120) (0,10), espesor 12.7. Croquis maestro y ecuaciones de la pieza (`LadoLarguero` = 20 nueva; chaflán 10). Grabado a 10.9 del larguero y 23.7 de la placa.
- **Planchuela NS7-G6-N (4):** chaflán 10×10 en el rincón columna–G6. Grabado a 24.5 de la columna y 10.4 de la G6.
- **Control:** 14169 componentes, 0 errores, 34364.49 kg, los mismos 54 choques (buscados alrededor de la unión cinta–puente, la brida BLT y las planchuelas). Bulones M20×45 junto a los nervios (32): luz mínima al nervio 21.8; radio libre de llave 35.1 a 41.3, sin cambio y nunca limitado por el BLT-G3.
- STEP para el control CAR-14: `cad-chaflan-10x10/` (BLT `d05d3ec5…`, NS-7 `e8f918c0…`).
- El ensamble Medio Scrapper no cambia: solo cambian las dos piezas.

## Carro (copia `C:\ingenieria\carro-v9-20261229\V_Actual`)
- **Perno EP2:** dos ranuras Ø37.5 × 1.85 (base de datos de la Toolbox), 71 entre aristas internas, atadas al largo del perno.
- **Anillo Seeger 40 x 1.75 DIN 471:** 2 por perno, 4 en total, apoyados en la pared exterior de la ranura. Luz del anillo a la placa 0.67 por lado; del anillo a la punta 4.65.
- **Control en Pistones:** 0 errores, ningún choque de los anillos; el perno solo conserva el choque conocido con el ojo del vástago (36.8 mm³, rótula). No se repitió la búsqueda en el resto del carro, que no cambió.

## Toolbox
`DIN 471 - 40 x 1.75.SLDPRT` agregada a la maestra de G: y a `lista-sha1.csv` y `piezas-propias.csv`. Las 1900 piezas de la lista comparadas con la Toolbox de LaurusFede: iguales salvo 3 originales de SolidWorks, que en la PC se regrabaron el 28/12 a las 12:04 (`hex nut gradec_din`, `circlip for shafts normal_din`, `plain washer grade a_din`). Las otras PC necesitan la Toolbox al día para abrir el carro.

## STEP en G: (`10.03-Scrapper\V_Actual\Archivos Exportados\STEP`)
| Archivo | Bytes | MD5 | Control |
|---|---|---|---|
| `Conjuntos\10.03.01.03 - BLT - G.STEP` | 1904337 | 994b095fe6e57a75ea79cee97147e0e4 | 5 sólidos, volúmenes iguales |
| `Nudos\NS-7a - Nudo superior de cabecera con refuerzo.STEP` | 3002177 | 6d69c376f187b41eb93e6ec86f3a53fd | 15 sólidos, volúmenes iguales |
| `Conjuntos\10.03.01 - Medio Scrapper.STEP` | 21080721 | 5c38af488cabf37c920cbe14dc306457 | 463 sólidos, los del ensamble sin la testera; incluye piezas ocultas en la vista activa (32 topes, 50 clips, 2 planchuelas) |
| `Conjuntos\10.03 - Scrapper - Puente.STEP` | 25417900 | c2bed3a888449f464ed9a7fdc9cf35cc | 1724 sólidos, mismo volumen que el ensamble. Sin el carro, que se ocultó para exportar |

**Quedaron viejos (24/12), no se tocaron:** en `Conjuntos`, Completo, Estructural Puente, Puente + CT Movil + Sin Vias y Puente + CT Movil + CT Colectora + Sin Vias. En `Archivos Exportados\PDF\Planos\Nervios y refuerzos`, `BLT-G3.dxf/.step` y `NS7-G6-N.dxf/.step`: son de corte y tienen la forma anterior.

## Bulones M20 de los anclajes del redler (copia `C:\ingenieria\carro-v9-20261229\V_Actual`)
- 16 iguales, 4 por anclaje: ISO 7412 M20 x 70, tuerca ISO 7414 y 2 arandelas ISO 7416, con las configuraciones existentes. Van como piezas sueltas de Toolbox: el conjunto KBP M20x70 del puente tiene la tuerca fija para 38.1 de paquete y no sirve en EN2.
- Semilla en el primer agujero (concéntrica al agujero, contra las caras) y patrón según los agujeros `Bulones` de EN2 y EN7. Sin Fix, todo definido, separado por configuración.
- Medido: EN2 paquete 31.78, asoma 12.2; EN7 paquete 38.12, asoma 5.9. El anclaje del redler queda a 0.03 de EN2 y EN7 en el modelo (así estaba).
- Carro en la copia: 0 errores, 9526.76 kg. Sin choques de los M20, salvo la rosca con su tuerca (como en el puente). Radio libre de llave: cabeza 42.1 (lo limita el anclaje), tuerca más de 60.
- Lista: `cad-chaflan-10x10/pase-a-G-M20-pendiente.csv` (2 ensambles). Los originales están en `C:\ingenieria\carro-v9-20261229\apartado-antes-M20`.

## Falta
1. Sí de Fede para pasar los 2 ensambles de los M20 a G:.
2. Después: STEP del carro a 539 y 639 con `_partes`, y el nuevo `10.03 - Scrapper - con Carro Redler.STEP`, con la posición del carro y el largo de los cilindros. En la vista «Puente » el carro está visible: para el STEP del puente solo hay que ocultarlo.
3. Decidir si se rehacen los STEP y DXF viejos listados arriba.
