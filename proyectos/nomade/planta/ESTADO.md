# Planta de Acopio — estado

Al 31 dic 2026. **La planta ordenada está en G:**, en `10.00-Planta de Acopio\10.00 - Planta de Acopio.SLDASM`. Detalle del pase: `handoffs/2026-12-31_planta-en-G.md`. Decisiones: `DECISIONES.md`. Supuestos: `supuestos.csv`.

## Cómo trabajar con el maestro
- Abre en `Light Weight + SpeedPak`. `Default` es la Light Weight, mucho más lenta.
- El SpeedPak no se actualiza solo: después de cambiar un sistema hay que actualizarlo en su ensamble.
- Cada sistema se mueve con sus cotas del croquis maestro. No hay componentes con Fix.
- `10.04 - Carro Redler` y `10.04.01 - Estructura` están vinculados a `Ecuaciones - RISA V14.txt` de G:. SolidWorks reescribe ese archivo al abrirlos, aunque no se guarde nada; el contenido no cambia.

## Abierto
**Para la tercerizada**
1. La tolva inferior del elevador no recibe a la Chilindrina: hay que alargarla unos 1150 mm o hacer una específica. El elevador no puede correrse más: el tope es la CT Puente.
2. Confirmar el M5 de las estaciones de la CT Colectora (S-PL01).
3. CT Puente: 80 tornillos M12×40 dibujados en agujeros que no son de M12. Sin tocar.
4. 1260 circlips y 630 rodamientos sin medida.
5. UPN 140 repetidas en los bastidores de 6 m de la CT Colectora y de la CT Móvil, unos 190 kg de más en la Colectora. Ya venían así. Sin tocar, por indicación del chat del proyecto.
6. Pesos irreales: 8 infladores centrífugos de 11998 kg cada uno, container de 40 ft 8806, puertas 1903, extractores Airtec 1711.7 cada uno, rampas 670. No usar el peso total de la planta.

**Para revisar**
1. **La planta no entra completa: 8 problemas de choque o espacio**, medidos en `colisiones/README.md`. Las propuestas esperan decisión de Fede; no se movió nada.
2. Rampa 2 y CT Colectora: superposición confirmada, 109.5 x 381 mm y 30.7 mm de alto (problema 7).
3. El STEP de posiciones pone el corralito de la CT Puente y la capota del elevador unos 2 m más abajo que el maestro. No se movieron.
4. Antecámara: el error de ecuaciones venía de la Light Weight agregada en el pase. Corregido el 31 dic: los 3 ensambles y el maestro volvieron al original, 0 errores. Container de ventilación: aviso heredado en la caja de tomas y una pieza virtual sin nombre (`Part1`).
5. STEP de 10.03: 8 reemplazados en G: el 31 dic, con el clip VA 105 completo y sin la CT Colectora. El noveno, «Puente + CT Movil + CT Colectora + Sin Vias», quedó de la versión vieja. Respaldo en `C:\ingenieria\respaldo-G-20261231-step-10.03`.
6. Plano de planta: en G: desde el 31 dic 2026, 23:35 (`10.00.03 - Plano de planta.SLDPRT`). Se ve con los estados de visualización «Plano de planta» y «Plano de planta + sistemas». La planta abre mostrando los sistemas, como antes. En `Display State-1` el plano también se ve.
7. Clip VA 105: los 7 archivos de G: abren con 0 errores y con material. Goma de 40 mm de ancho, SUPUESTO (S-PL03).
