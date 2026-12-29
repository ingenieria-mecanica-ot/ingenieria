# Handoff: testera propia del carro del redler (29 dic 2026)

**Estado:** diseño completo y dibujable. No apto para fabricar. FORVIS queda archivado (D-CR34).

## Dónde está
- Geometría: `memorias/testera-carro/rev-1/testera.py`; cuentas: `calculo.py`; luces con el KL2: `luces.py`.
- Artefacto: https://claude.ai/artifact/8QmYsuMcmu6CZpHwiYb2XV (`artefactos/testera-carro/`).
- STEP de las dos testeras: carpeta de archivos del proyecto, `scrapper/carro/testera-nueva/testera-completa/`.

## Revisión independiente y qué se hizo
| Hallazgo | Qué se hizo |
|---|---|
| Borde de los M12 de 10 mm | Bridas a Ø222: borde 18, tabla J3.4M. Agujero del alma a Ø236 |
| Faltaba la flexión de la pared por el empuje lateral | Se agregó la cuenta; ver la segunda revisión |
| Pared y fondo terminaban en la misma sección | Se solapan 48 mm; extremo de la pared, 0.43 |
| Agarre sin el factor ν | Corregido: 11.4 kN en la planchuela |
| Oreja: categoría de fatiga E y no C | Corregido: 0.60 |
| Tapa de cabecera con luz corta y Fy de más | Corregido: 0.60 |
| M8 a 6.35 de la cara | Ver la segunda revisión |
| Rodamiento fijo 0.83 | Abierto: lo decide el responsable |
| Cajón con cargas V15 | Repetido con V18 y V16 de tensores |

Controles repetidos después de los cambios: sin choques, alojamiento, eje y rueda salen libres.

## Segunda revisión independiente y ajuste pedido por Traslación
| Hallazgo | Qué se hizo |
|---|---|
| Pared de 12.7: fatiga 1.61 en el cordón con el alma (categoría E, no B) | Pared de 19.05: 0.71. Crece hacia adentro; no mueve rodamientos ni eje |
| La reacción de la cabecera no tenía apoyo | Cordón de 5 entre pared y tapa superior; M8 más cargado, 0.60 |
| M8 con 0.7 mm de pared hacia afuera | Centrados en el canto de 19.05 |
| Rincón vivo en la pared | R25 amolado, categoría C: 0.52 |
| Faltaba la entrega de la fuerza del fondo | Solape de 48 mm; cordones 0.78 y alma 0.75 |
| Labio de la garra: 12.85 mm de luz contra 14 de pestaña | Labio 5 mm más arriba (7.85 de luz), a tope contra la cara interna de la pierna, que pasa a 310 de alto |

Repetidos: sin choques, desarme libre, KL2 sin choque. 

## Tercera revisión independiente
Faltaban en la testera conducida las dos bases BR1-UT3, donde se abulona el larguero (UC-02). En el CAD V8 están en `Testera_Libre`. Se agregaron con 220 de alto en lugar de 164: así la tira entra por el canto de la tapa y del fondo, y no por el alma de 4.8.

| Hallazgo | Qué se hizo |
|---|---|
| Cordones de la base con 1.8 mm de luz en la raíz (chaflán de 6) | Chaflán de 4 y filetes de 4: 0.30; el fondo en el extremo de la base, categoría E', 0.76 |
| El cordón diafragma–fondo no se podía hacer con el fondo cerrado al final | En la conducida, platina de 6.35 × 40 × 60 bajo los diafragmas de ±612.5 y agujero alargado de 42 × 20 en el fondo, soldado desde afuera: fondo 0.70 |
| Nada verificaba los cordones que cargan la pared: hasta 1.29 contando el corte | Fondo de 2220 (solape 62), cordón pared–tapa de 6 corrido y ranura de 50 × 20 en el alma, soldada a la pared: 0.65; alma en la ranura 0.79 con la pared en el 40 % de su parte (S-CR51, lo acepta el responsable) y pared 0.74 |
| El cordón del borde inferior del alma terminaba cerca del rincón: 0.93 | Se elimina; ese borde se sella |
| El pie del Ø236 no sumaba la fuerza del cajón | Sumada: 0.79 |
| Rincón con 243 de alto en lugar de 220 | 0.63 |
| Faltaban filas | Rosca de la base con pretensado 0.71; torsión de la pierna 0.33; pierna con vuelco 0.71; brida de la diagonal entre almas 0.31 |
| Fy de F-36 en más de 16 mm | 345 en todas las filas |

Espesor de las bases BR1-UT: se dejan 28.6 arriba y 22.23 al costado. 22.23 arriba verifica (0.54 según el revisor), pero baja 6.4 mm la junta y obliga a corregir columnas y diagonales; tampoco mejora la fatiga de la tapa.

## Falta
1. Aceptar 2856 h como vida del rodamiento fijo (0.38) o pasar a un 22216, que cambia eje, rueda y alojamiento.
2. Cargas de rueda de la V27 (S-CR50). El cajón ya se repitió con V18 Articulada y V16 de tensores (D-156): ningún uso cambia más de 0.01. Datos en `carro/datos-v18/`.
3. Lentax: par en dos patas, largo con freno, centro de gravedad y giro de 180° de la posición H1a.
4. Alma de 4.8 fuera de su plano por el par de la planchuela en los M16 de la garra: el revisor la estima en 0.77 (ancho de reparto supuesto); falta una cuenta firme.
5. Hojas del 22215, retenes y anillo; tolerancias de largo; mecanizado de los agujeros Ø160 enfrentados; plazo de engrase.
6. Memoria en formato C y planos.

## Dependencias
- **Del hilo del carro:** nada pendiente para el cajón. UC-01 a UC-03 esperan la geometría final de esta testera.
- **Carro (UC-02):** la brida del larguero va contra una base de 22.23 con M16 × 40; la cara queda 1.55 mm más adentro que en el CAD V8.
- **Traslación depende de esta testera** para fijar la garra: pierna de 12.7, 4 M16 a 200 × 130, centro a 340 mm del eje de la rueda.
