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
1. La CT Colectora sobresale de la carpa.
2. Rampa 2 y CT Colectora: posible superposición en planta (Z 11206 contra 9970 a 12860).
3. El STEP de posiciones pone el corralito de la CT Puente y la capota del elevador unos 2 m más abajo que el maestro. No se movieron.
4. Antecámara: avisos de ecuaciones del lateral y del techo al reconstruir. Container de ventilación: aviso heredado en la caja de tomas y una pieza virtual sin nombre (`Part1`).
5. 9 STEP de `10.03-Scrapper\V_Actual\Archivos Exportados\STEP` quedaron viejos (lista en el handoff).
