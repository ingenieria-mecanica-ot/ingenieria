# Testera del carro: 8 bulones por tapa, retenes, camisas y O-rings (D-CR54 a D-CR56)
30 dic 2026, PC LaurusFede. **En G: desde las 11:40.** Fede autorizó en la tarjeta «Sí, no estoy tocando el carro» (11:39 ART). Copia de trabajo: `C:\ingenieria\testera-DCR54-20261230\V_Actual`. Paquete: `cad-testera-propia/` de la rama `claude/project-thread-hy9xd7`, zip MD5 457d92fbed6abe987d5604c404b6c64d.

## Hecho
- AL1 (alojamiento), TP1, TP2, TT16 y TT17: volumen igual al paquete a 0.001 %, sin contar los grabados ni el chaflán de abajo. TT16 y TT17 llevan un croquis maestro nuevo con los 8 M12; la rueda también.
- Agregado por el LEEME, sin estar en el STEP: boca del retén con chaflán de 1 a 20° en AL1 y TP2 (63 mm³ cada una), y punta de CQ2 de Ø90 a Ø85.5 a 20° (1934 mm³).
- 10 retenes dados vuelta: cara cerrada contra el rodamiento.
- 4 camisas SKF 99352 y 8 O-rings Parker 2-257, con descripción y código; no están excluidos de la lista de materiales.
- 64 M12 × 40 con arandela. La configuración ya estaba en la Toolbox: no hay nada nuevo para la maestra.

## Control en copia
- Carro: 1368 componentes, 0 errores, 9528.56 kg. Todo con relaciones de posición, sin Fix.
- Peso de la testera sin bulones, rodamientos ni KL2: 319.16 kg la Motriz, con la arandela AR1 (0.57); 294.23 kg la Libre. El paquete da 318.6 (sin AR1) y 294.0.
- Contactos de las piezas cambiadas: roscas, camisa con eje (119 mm³), camisa con labio del retén (41), O-ring sin aplastar con la tapa (566) y con la ranura (9). Ningún otro.

## Pasado a G: (bajo `10.04-Carro Redler\V_Actual`)
- Reemplazados (8): `10.04.02.01 - Cajón.SLDASM`, TT16, TT17, `10.04.02.04 - Rueda y Accionamiento.SLDASM`, AL1, CQ2, TP1, TP2.
- Nuevos (2): `Comerciales\SKF\SKF 99352 Speedi-Sleeve.SLDPRT` y `Comerciales\Parker\Parker 2-257 O-ring 148.82 x 3.53.SLDPRT`.
- Lista con sha1: `cad-carro-v9/dcr54/pasado-a-G.csv`. Respaldo: `C:\ingenieria\respaldo-G-20261230-antes-DCR54`, STEP incluidos.
- Los chaflanes agregados quedan en el modelo, confirmados por el hilo de cálculo. El radio de fondo de la ranura del O-ring (0.2 a 0.6) va solo en el plano.

## Control desde G:
- Carro: 1368 componentes, 0 errores, 9528.56 kg. Mismos contactos que en la copia.
- Lista de materiales de SolidWorks, generada sin guardar: «SKF 99352 Speedi-Sleeve», camisa de desgaste, 4; «Parker 2-257 O-ring 148.82 x 3.53», 8; M12 × 40, 64; retenes, 10.
- STEP del carro rehechos y releídos los dos: 1393 sólidos. 539: 90926984 bytes, MD5 1bb2b43afd377290a98dba9ee5d5cc87. 639: 90926025 bytes, MD5 325e26895829285fb0611de529a91302.

## Revisión de errores del Scrapper (pedido de Fede, solo lectura)
- `10.03 - Scrapper.SLDASM`: 14349 componentes, 517 documentos. 0 errores y 0 avisos al abrir y al reconstruir cada documento en memoria. Ninguna relación sobredefinida, archivo faltante, configuración de Toolbox sin resolver ni ecuación sin vincular. El carro solo, con 136 documentos, tampoco marca nada. El detector se probó con un error a propósito.
- Se revisó con SolidWorks oculto, en LaurusFede. No prueba que otra PC no marque algo.
- 7 piezas comerciales del carro guardan el vínculo a su STEP de origen en `C:\ingenieria` de LaurusFede: LENTAX KL2, SKF HMSA10, SKF 99352, NSK 22216, Rexroth cuerpo y vástago, Parker 2-257. En otra PC ese archivo no está. Sin corregir.
- 4 piezas FLB de la CT Colectora citan ensambles de origen de la OT 2372 que ya no están. No dan error.
- Quedan dos `~$` del 4 dic en `10.03.01.04 - Accesorios` (KBP y KBR M20x60).
