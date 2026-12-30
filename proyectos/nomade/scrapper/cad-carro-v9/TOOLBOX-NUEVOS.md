# Toolbox: archivos nuevos en la maestra

**En la maestra de G: desde el 29 dic 2026** (Fede, tarjeta, 18:02 ART). Son los 8 de la tabla, iguales por sha1 a los de LaurusFede. La maestra pasó de 1894 a 1902 archivos y ningún archivo previo cambió. Respaldo: `C:\ingenieria\respaldo-Toolbox-Maestra-20261229`. La base de datos `swbrowser.sldedb` es la misma en las dos.

**Listas al día** (Fede, tarjeta, 18:09 ART): los 8 están en `lista-sha1.csv` (1891 a 1899 filas) y en `piezas-propias.csv` (1152 a 1160), sin cambiar ninguna fila previa. Respaldo: `C:\ingenieria\respaldo-Toolbox-Maestra-20261229-listas`. Con `toolbox.ps1 Controlar`: la maestra da 0 diferencias contra su lista; LaurusFede da solo las 3 DIN de abajo. La instalación en DESKTOP no se corrió.

**Descripciones corregidas** (Fede, tarjeta, 18:29 ART), en LaurusFede y en la maestra, sin cambiar geometría ni nombres: «Bulón M16 ISO 4017 - 8.8» (igual en M8 y M12), «Tuerca M16 ISO 4032 - 8», «Anillo de retención 80 x 2.5 DIN 471». Las arandelas ya decían «Arandela M16 ISO 7089». Listas de la maestra al día en las 5 filas; `Controlar` da 0 diferencias en la maestra. Respaldo: `C:\ingenieria\respaldo-Toolbox-20261229-antes-descripciones`. Carro abierto desde G: sin guardar: 130 bulones, 128 arandelas, 8 tuercas y 6 anillos resueltos, 0 errores.

**Número de pieza con el largo** (Fede, tarjeta, 29 dic 18:59 ART), cargado en LaurusFede y en la maestra: «ISO 4017 - M16 x 40», igual que las ISO 7412. Las dos listas al día (8 filas cada una); `Controlar`: 0 piezas propias con problema. En el carro de G:, abierto en solo lectura, los M16 salen en renglones separados: ×35 8, ×40 32, ×45 18, ×60 8. Respaldo: `C:\ingenieria\respaldo-Toolbox-20261229-antes-numero-de-pieza`.

**Tarea «Toolbox al día»** activa en LaurusFede desde el 29 dic, al iniciar sesión y cada 2 horas; dos corridas desde el programador, 0 copias. En DESKTOP falta correr `instalar-tarea.bat`.

Aparte: 3 piezas DIN originales de la Toolbox (tuerca grado C, anillo para eje y arandela grado A) difieren entre LaurusFede y la maestra. Ya eran así antes de generar los bulones.

Aprobado por Fede (tarjeta, 29 dic 2026, 16:24 ART): generarlos en `C:\SOLIDWORKS Data` de LaurusFede. Ningún archivo existente cambió (comparado contra el respaldo). Medidas: `swbrowser.sldedb`, la base de datos de la Toolbox.

Un archivo por diámetro, como los ISO 7412 del puente. Rutas dentro de `browser`:

| Archivo | Configuraciones | En el carro |
|---|---|---|
| `ISO/bolts and screws/hex bolts and screws/ISO 4017 - M8.SLDPRT` | M8 x 45 | 16 |
| `ISO/bolts and screws/hex bolts and screws/ISO 4017 - M12.SLDPRT` | M12 x 40 | 48 |
| `ISO/bolts and screws/hex bolts and screws/ISO 4017 - M16.SLDPRT` | M16 x 35 / 40 / 45 / 50 / 60 (el 50, solo en LaurusFede: falta en la maestra) | 8 / 32 / 16 / 2 / 8 |
| `ISO/nuts/hex nuts/ISO 4032 - M16.SLDPRT` | M16 | 8 |
| `ISO/washers/plain washers/ISO 7089 - M8.SLDPRT` | M8 | 16 |
| `ISO/washers/plain washers/ISO 7089 - M12.SLDPRT` | M12 | 48 |
| `ISO/washers/plain washers/ISO 7089 - M16.SLDPRT` | M16 | 64 |
| `DIN/retaining rings/external/DIN 471 - 80 x 2.5.SLDPRT` | 80 x 2.5 | 6 |

Todos los bulones son clase 8.8 (lista de la página de la testera). Norma confirmada por el cálculo (29 dic): ISO 4017, 4032 y 7089.
