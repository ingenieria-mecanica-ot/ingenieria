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
| Faltaba la flexión de la pared por el empuje lateral | Se agregó: 0.15 y 0.74 a fatiga. El reparto es S-CR49; **el revisor no volvió a verlo** |
| Pared y fondo terminaban en la misma sección | Se solapan 24 mm; fatiga 0.43 |
| Agarre sin el factor ν | Corregido: 11.4 kN en la planchuela |
| Oreja: categoría de fatiga E y no C | Corregido: 0.60 |
| Tapa de cabecera con luz corta y Fy de más | Corregido: 0.60 |
| M8 a 6.35 de la cara | Corridos: 8 a la cara interna |
| Rodamiento fijo 0.83 | Abierto: lo decide el responsable |
| Cajón con cargas V15 | Abierto: falta exportar la V16 (S-CR50) |

Controles repetidos después de los cambios: sin choques, alojamiento, eje y rueda salen libres.

## Falta
1. Aceptar 2856 h como vida del rodamiento fijo (0.38) o pasar a un 22216, que cambia eje, rueda y alojamiento.
2. V16 (o la corrida que cierre el carro) exportada, y repetir `calculo.py`.
3. Lentax: par en dos patas, largo con freno, centro de gravedad y giro de 180° de la posición H1a.
4. Torsión de la pierna de la garra por debajo de los bulones: el revisor da 34 MPa; falta su fila en `calculo.py`.
5. Hojas del 22215, retenes y anillo; tolerancias de largo; mecanizado de los agujeros Ø160 enfrentados; plazo de engrase.
6. Segunda revisión independiente, memoria en formato C y planos.

## Dependencias
- **Del hilo del carro:** corrida final de RISA y cargas de las diagonales.
- **Traslación depende de esta testera** para fijar la garra: pierna de 12.7, 4 M16 a 200 × 130, centro a 340 mm del eje de la rueda.
