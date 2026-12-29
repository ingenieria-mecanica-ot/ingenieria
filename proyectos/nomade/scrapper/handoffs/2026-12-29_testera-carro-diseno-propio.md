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

Repetidos: sin choques, desarme libre, KL2 sin choque. **Estos últimos cambios no pasaron por una tercera revisión.**

## Falta
1. Aceptar 2856 h como vida del rodamiento fijo (0.38) o pasar a un 22216, que cambia eje, rueda y alojamiento.
2. Cargas de rueda de la V27 (S-CR50). El cajón ya se repitió con V18 Articulada y V16 de tensores (D-156): ningún uso cambia más de 0.01. Datos en `carro/datos-v18/`.
3. Lentax: par en dos patas, largo con freno, centro de gravedad y giro de 180° de la posición H1a.
4. Torsión de la pierna de la garra por debajo de los bulones: el revisor da 34 MPa; falta su fila en `calculo.py`.
5. Hojas del 22215, retenes y anillo; tolerancias de largo; mecanizado de los agujeros Ø160 enfrentados; plazo de engrase.
6. Revisión de los últimos cambios, memoria en formato C y planos.

## Dependencias
- **Del hilo del carro:** nada pendiente para el cajón. UC-01 a UC-03 esperan la geometría final de esta testera.
- **Traslación depende de esta testera** para fijar la garra: pierna de 12.7, 4 M16 a 200 × 130, centro a 340 mm del eje de la rueda.
