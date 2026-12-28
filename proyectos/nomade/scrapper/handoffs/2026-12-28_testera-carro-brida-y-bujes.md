# Handoff — Testera del carro del redler: brida con bujes de goma y montaje (28 dic 2026)
**Estado:** no apto para fabricar. Propuesta calculada, modelada y con planos de pieza en el artefacto. Falta el visto bueno de Fede (D-CR27).
## Propuesta
- Lentax F2T3 de eje hueco con brida Ø350. Cuatro pernos Ø32 con espiga M16 entran en bujes de goma 32 × 56 × 55/50, en casquillos soldados a una placa de 15,9 abulonada a la pared con 4 M16 × 45.
- El eje de la rueda lleva el peso del motorreductor; los bujes toman el giro.
- Paredes laterales con ranura en U de 150 abierta abajo: rueda, eje, rodamientos, cajas y tapas entran armados.
- Usos más altos: rodamiento 0,96 (con 0,15 mm de desalineación), puerta 0,80, rueda 0,78, eje bajo la rueda 0,75.
## Descartado
Opción B, rueda directo en el eje macizo del Lentax y brazo superior: ver `DESCARTES.md`.
## Archivos
`memorias/testera-carro/rev-0/`: `numeros.py` (cálculo), `alternativas.py` (ejes de salida y agarres), `cabezal_3d.py` (3D, interferencias, bajada y salida del conjunto), `vistas.py`, `lamina.py`. `artefactos/testera-carro/`. STEP y PDF: `/mnt/project-files/scrapper/carro/testera-nueva/brida-y-bujes/`.
## Revisión independiente
Dos vueltas. De la primera se corrigieron pernos, armado en banco, cambio de rueda, límites de desalineación y verificaciones faltantes. De la segunda: aparejo antes de soltar los M12, límite de 0,15 mm, datos para Lentax, par de las tuercas, M16 × 45 y ancho neto de la placa. Lo corregido en la segunda vuelta no se volvió a revisar.
## Brida real (28 dic, 17:41 ART)
Fede pasó el DXF `3D_F3T2_90_BH_HB5` (en las cargas del proyecto, `f1d8f048-c562-4af0-ba17-b4ce2f4d7a11`). Medido: eje hueco Ø60 × 265, brida Ø450 con 8 agujeros Ø18 en Ø400. Es un F3T2, no el F2T3 calculado (Ø50 × 225, brida Ø350, 4 agujeros en Ø300). En el catálogo 622 el F3T2 arranca en 7,5 HP y 57 rpm. De ahí sale la forma: disco macizo atornillado al resalte de la carcasa. La brida del F2T3 quedó apoyada en su resalte: la carcasa se acercó 5 mm y el eje pasó de 500 a 495. Lectura del DXF: `dxf_a_brep.py`. Este ajuste no tuvo revisión independiente.
## Falta
0. Que Fede confirme que sigue el F2T3 y pida a Lentax el 3D del F2T3 con brida.
1. Visto bueno de Fede.
2. Lentax por escrito: eje hueco con brida, carga y momento por agujero, lugar para las tuercas, arandela de la punta, peso y centro de gravedad (S-CR28, S-CR29).
3. Proveedor del buje de goma (S-CR35).
4. Fatiga de cordones y chapas.
5. Memoria en formato C: `calc.py` y el PDF de `rev-0/` son viejos y tienen errores.
6. Brida de la diagonal con la base de 28,6.
7. Reemplazar la testera en el artefacto «Carro del redler».
## Skills
Usadas: inicio-tarea, verificacion-uniones, artefacto-ingenieria, memoria-calculo. Agente revisor-independiente. Context Mode: 31,7 % retenido.
