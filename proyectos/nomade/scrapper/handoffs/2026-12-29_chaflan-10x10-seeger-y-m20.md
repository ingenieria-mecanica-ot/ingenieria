# Chaflán 10×10 en BLT-G3 y NS7-G6-N y anillos Seeger y bulones M20 de los anclajes, en G:

29 dic 2026, noche, PC LaurusFede. Fede autorizó el pase a G: en la tarjeta «Sí, pasar todo a G:» (22:00 ART). Lista con sha1: `cad-chaflan-10x10/pasado-a-G.csv`. Respaldo: `C:\ingenieria\respaldo-G-20261229-antes-chaflan-y-seeger`. Los M20, los STEP viejos y los archivos de corte los autorizó después, en la tarjeta «Sí, y rehacer lo viejo» (22:39 ART). Respaldo de esa parte: `C:\ingenieria\respaldo-G-20261229-antes-M20`.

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


**Segunda tanda (rutas desde `10.03-Scrapper\V_Actual\Archivos Exportados`; el carro, desde `10.04-Carro Redler\V_Actual\Archivos Exportados`)**

| Archivo | Bytes | MD5 |
|---|---|---|
| carro `STEP\10.04 - Carro Redler - Pistones - cilindros a 539.STEP` | 90738514 | 1ad85d894607c93b7df12a4faa3f3675 |
| carro `STEP\10.04 - Carro Redler - Pistones - cilindros a 639.STEP` | 90737741 | d2916b6b37a880d010cbc59dcd097c7d |
| `STEP\Conjuntos\10.03 - Scrapper - con Carro Redler.STEP` (nuevo) | 116660133 | b3d21dbb075f0da7df9b0c3782530fc2 |
| `STEP\Conjuntos\10.03 - Scrapper - Completo.STEP` | 96723874 | f2469002b10d09cf339c1677108d1e8d |
| `STEP\Conjuntos\10.03 - Scrapper - Estructural Puente.STEP` | 24498222 | ff287f7b6e6a85119360a77838223cd3 |
| `STEP\Conjuntos\10.03 - Scrapper - Puente + CT Movil + Sin Vias.STEP` | 57671553 | 434e39763449e4e3a6388d5e8a24d4c0 |
| `STEP\Conjuntos\10.03 - Scrapper - Puente + CT Movil + CT Colectora + Sin Vias.STEP` | 96606314 | 1474dfcf4328ebec10e0baba5d3ace6f |
| `PDF\Planos\Nervios y refuerzos\BLT-G3.dxf` | 39955 | 6fedae3f052eb6566769f7fc2b7e4f30 |
| `PDF\Planos\Nervios y refuerzos\BLT-G3.step` | 565395 | 1dc9fe028043d258ca16323264dc55bb |
| `PDF\Planos\Nervios y refuerzos\NS7-G6-N.dxf` | 31666 | cf0495bee69c6355a7c869b51b2b9aaa |
| `PDF\Planos\Nervios y refuerzos\NS7-G6-N.step` | 465746 | 4050222ff1bdc257e5f056ac45ca9ec1 |

- **Carro 539 y 639:** las mismas piezas que el STEP anterior más los 64 elementos M20 y los 4 anillos. El de 539, releído, tiene los mismos sólidos por pieza que el modelo, salvo el motorreductor LENTAX KL45, que en el modelo es 1 sólido y en el STEP sale en 48. `_partes` rehecho en trozos de 9 MB o menos, con sus MD5, recompuesto y comparado.
- **Puente con el carro:** contenido igual a la suma del STEP del puente y el del carro. El carro está como en el archivo del puente: centro de sus testeras a 2188.7 mm del centro del puente, sobre el Medio Scrapper-2, y cilindros a 633.7 mm entre ojos. Ninguno de los otros STEP de Conjuntos lleva el carro.
- **Los 4 rehechos no llevan el carro**, como antes: en las vistas actuales está visible y se ocultó para exportar. En «Puente + CT Movil + CT Colectora + Sin Vias» también se ocultaron las 2 vías, hoy visibles en esa vista.
- **Diferencias con los del 24/12, por pieza:** entran 8 nervios BLT-G3, 4 planchuelas NS7-G6-N y 20 clips; salen los 20 conjuntos de apoyo horizontal con sus bulones M20. En Completo y en el de la CT Colectora faltan además 198 tornillos, 198 arandelas de presión y 198 planas DIN: ya no están en el ensamble de la CT Colectora, guardado el 28/12 a las 14:24 fuera de este trabajo.
- **Corte:** contorno 1:1 en la capa `CORTE`, con la orientación del anterior, y el grabado en una capa aparte, `GRABADO` (el anterior no lo tenía). Área del DXF igual a la cara lisa de la pieza (5150 y 2450 mm²); STEP releídos con el volumen de la pieza. Copia en `cad-chaflan-10x10/corte/`.

**Planos Rev. 1** (en `PDF\Planos\Nervios y refuerzos`; autorizados en la tarjeta «Sí, reemplazarlos», 23:24 ART; hechos en la rama `claude/project-thread-qa0yor`, `planos/nervios/`): `SCR-NR-01.pdf` MD5 c7ff5d0c25c1e071a2d1083cd702bc1f y `SCR-NR-02.pdf` MD5 3815f9ff605eb0eb06b3de4be7dffd5a. El contorno dibujado coincide con el de las piezas del CAD. Respaldo: `C:\ingenieria\respaldo-G-20261229-antes-planos-rev1`.

## Bulones M20 de los anclajes del redler (en G:)
- 16 iguales, 4 por anclaje: ISO 7412 M20 x 70, tuerca ISO 7414 y 2 arandelas ISO 7416, con las configuraciones existentes. Van como piezas sueltas de Toolbox: el conjunto KBP M20x70 del puente tiene la tuerca fija para 38.1 de paquete y no sirve en EN2.
- Semilla en el primer agujero (concéntrica al agujero, contra las caras) y patrón según los agujeros `Bulones` de EN2 y EN7. Sin Fix, todo definido, separado por configuración.
- Medido: EN2 paquete 31.78, asoma 12.2; EN7 paquete 38.12, asoma 5.9. El anclaje del redler queda a 0.03 de EN2 y EN7 en el modelo (así estaba).
- Carro abierto desde G:: 1324 componentes, 0 errores, 9526.76 kg. Puente desde G: con este carro: 14305 componentes, 0 errores. Sin choques de los M20, salvo la rosca con su tuerca (como en el puente). Radio libre de llave: cabeza 42.1 (lo limita el anclaje), tuerca más de 60.
- Sin choques también a 539 y 639. Lista con sha1: `cad-chaflan-10x10/pasado-a-G.csv`. Los de la copia local, antes de los M20, están en `C:\ingenieria\carro-v9-20261229\apartado-antes-M20`.

## Falta
1. `STEP\Conjuntos\Scrapper.zip` es del 24/12 y no se tocó.
2. Material de los tubos del tambor del redler: sin respuesta de Fede.
