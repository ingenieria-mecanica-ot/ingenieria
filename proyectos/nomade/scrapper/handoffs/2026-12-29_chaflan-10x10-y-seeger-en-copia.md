# Nervio BLT-G3 y planchuelas NS-7 con chaflán 10×10; anillos Seeger del perno superior — en copia local

29 dic 2026, noche, PC LaurusFede. **Nada de esto está en G:.** Lista con sha1: `cad-chaflan-10x10/pase-a-G-pendiente.csv`.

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
- Pieza nueva `DIN 471 - 40 x 1.75.SLDPRT` en la Toolbox local de LaurusFede, copiada de la original, con descripción y número de pieza. **Falta en la maestra de G: y en sus dos listas**: su `version.txt` dice que solo Fede modifica esa carpeta, así que se le pregunta antes.

## G:
- STEP del nudo `NS-7a - Nudo superior de cabecera con refuerzo.STEP` reemplazado esta noche (MD5 `133a5de31a637bb63a2934cba0eafede`), con las planchuelas **sin** chaflán: rehacerlo cuando pasen las piezas. Anterior en `C:\ingenieria\respaldo-G-20261229-antes-step-nudo`.

## Falta
1. Control del cálculo contra CAR-14 y autorización de Fede para pasar a G: (puente, carro y Toolbox).
2. Después: STEP del nudo NS-7a y de la brida BLT; STEP de Medio Scrapper, puente completo y puente con el carro del redler encima (pedido de Fede, 21:35 ART), con la posición del carro y el largo entre ojos de los cilindros. Lista de los demás STEP viejos de Conjuntos y Nudos.
3. Bulones M20 de los agarres del cilindro y grapas: sin definir en `CAMBIOS-CAD.md` (solo posición de los 4 M20 de EN7 y «6.35 más largo», sin largo de partida).
