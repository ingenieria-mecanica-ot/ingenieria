# Testera del carro: 8 bulones por tapa, retenes, camisas y O-rings (D-CR54 a D-CR56), EN COPIA LOCAL
30 dic 2026, PC LaurusFede. **No está en G:.** Espera el sí de Fede. Copia: `C:\ingenieria\testera-DCR54-20261230\V_Actual`. Paquete: `cad-testera-propia/` de la rama `claude/project-thread-hy9xd7`, zip MD5 457d92fbed6abe987d5604c404b6c64d.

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

## Irían a G: (bajo `10.04-Carro Redler\V_Actual`)
- Reemplazados (8): `10.04.02.01 - Cajón.SLDASM`, TT16, TT17, `10.04.02.04 - Rueda y Accionamiento.SLDASM`, AL1, CQ2, TP1, TP2.
- Nuevos (2): `Comerciales\SKF\SKF 99352 Speedi-Sleeve.SLDPRT` y `Comerciales\Parker\Parker 2-257 O-ring 148.82 x 3.53.SLDPRT`.
- Después: STEP del carro a 539 y 639, con sus `_partes`.
