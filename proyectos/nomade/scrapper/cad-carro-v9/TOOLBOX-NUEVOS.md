# Toolbox: archivos nuevos en la maestra

**En la maestra de G: desde el 29 dic 2026** (Fede, tarjeta, 18:02 ART). Son los 8 de la tabla, iguales por sha1 a los de LaurusFede. La maestra pasó de 1894 a 1902 archivos y ningún archivo previo cambió. Respaldo: `C:\ingenieria\respaldo-Toolbox-Maestra-20261229`. La base de datos `swbrowser.sldedb` es la misma en las dos.

**Falta antes de instalar en otra PC:** agregar los 8 a `lista-sha1.csv` y `piezas-propias.csv` de la maestra. Sin eso, `toolbox.bat Instalar` los toma como sobrantes y se detiene. No se tocaron porque la autorización era solo para los 8 archivos.

Aparte: 3 piezas DIN originales de la Toolbox (tuerca grado C, anillo para eje y arandela grado A) difieren entre LaurusFede y la maestra. Ya eran así antes de generar los bulones.

Aprobado por Fede (tarjeta, 29 dic 2026, 16:24 ART): generarlos en `C:\SOLIDWORKS Data` de LaurusFede. Ningún archivo existente cambió (comparado contra el respaldo). Medidas: `swbrowser.sldedb`, la base de datos de la Toolbox.

Un archivo por diámetro, como los ISO 7412 del puente. Rutas dentro de `browser`:

| Archivo | Configuraciones | En el carro |
|---|---|---|
| `ISO/bolts and screws/hex bolts and screws/ISO 4017 - M8.SLDPRT` | M8 x 45 | 16 |
| `ISO/bolts and screws/hex bolts and screws/ISO 4017 - M12.SLDPRT` | M12 x 40 | 48 |
| `ISO/bolts and screws/hex bolts and screws/ISO 4017 - M16.SLDPRT` | M16 x 35 / 40 / 45 / 60 | 8 / 32 / 18 / 8 |
| `ISO/nuts/hex nuts/ISO 4032 - M16.SLDPRT` | M16 | 8 |
| `ISO/washers/plain washers/ISO 7089 - M8.SLDPRT` | M8 | 16 |
| `ISO/washers/plain washers/ISO 7089 - M12.SLDPRT` | M12 | 48 |
| `ISO/washers/plain washers/ISO 7089 - M16.SLDPRT` | M16 | 64 |
| `DIN/retaining rings/external/DIN 471 - 80 x 2.5.SLDPRT` | 80 x 2.5 | 6 |

Todos los bulones son clase 8.8 (lista de la página de la testera). Norma confirmada por el cálculo (29 dic): ISO 4017, 4032 y 7089.
