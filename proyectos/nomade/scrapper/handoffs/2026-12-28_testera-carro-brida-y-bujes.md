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
## Brida real (28 dic, 17:52 ART)
Fede pasó el DXF `3D_F2T3_90_BH_HB5` (cargas del proyecto, `b161d792-6107-45cd-8e10-81641513c514`). El anterior, `3D_F3T2_90_BH_HB5`, era de otro motor por error. Medido: brida Ø350 de 18 mm (catálogo 16) con 4 agujeros Ø18 en Ø300, centraje Ø250 de 5 mm; eje hueco Ø50 × 230 (catálogo 225) con alivio Ø60 al medio; 26 a 36 mm entre la brida y la carcasa detrás de cada perno. El eje pasa a 498 mm. Lectura del DXF: `dxf_a_malla.py`; la malla real va en el 3D y en las vistas.
Revisión independiente de este ajuste: corregidos el origen del peso, los asientos del eje, la arandela de punta (Ø70) y las llaves (27 de chapa de 6 mm para el perno, 24 de boca abierta para la tuerca). Lo corregido no se volvió a revisar.
Separador decimal del artefacto: punto (Fede, 28 dic). Lo convierte `construir.py`; las fuentes siguen con coma.
Pasado al hilo de verificación del puente para la serie RISA final: lo aprobado no cambia el modelo V15; la tapa única de 6,35 y el peso del motor siguen en propuesta.
Tope de fin de carrera (hilo Traslación, D-TR69): del eje de la rueda al frente hay 209,35 mm; la fila baja de M10 de la puerta subió a más de 130 mm sobre el ala para dejar libre el taco. Si Fede aprueba esta testera, avisar a Traslación: la rueda queda a 221 mm del final de la barra y se pierden 39 mm de recorrido por punta.
## Propuesta KL2 (28 dic, noche): espera a Fede
A Fede no lo convencen tres cosas del F2T3 con brida: el motor cargado sobre el eje, la brida con bujes y el cambio de rueda. Pidió explorar otros tipos de Lentax. El artefacto sigue mostrando el F2T3.
- Candidato: Lentax 722, KL2 de eje hueco Ø50, 2 HP, 33 rpm, i 42,72 (pág. 20 y 32). Motor paralelo al riel.
- Agarre: placa de 25,4 en las patas y un solo perno M20 con dos tacos de goma sobre una repisa soldada a la placa de la garra antivuelco. El apoyo lleva cerca del 48 % del peso; el resto queda en el eje.
- Cambio de rueda: ranura abierta hacia la punta; el conjunto sale rodando con el cajón 3 mm más alto.
- Fede, 19:58: «Okey, me gusta, desarrolla varias opciones igual»; 20:00: solo Lentax.
- Otras dos que sirven, al mismo nivel: F2T3 sin brida, acostado y tomado de su oreja (rodamiento 0,89; reductor 0,91; el apoyo lleva 31 % del peso; sobresale 587 mm); sinfín BLOC2 B2-150, catálogo 423 (0,88; 0,93; 46 %; 276 mm; pide motor IEC 112 o mayor, pág. 7; cuerpo de aluminio; 137,5 kg).
- No sirven: B2-130 (936 N·m contra 1490 con la rueda patinando), F1T3 y F0T3 (menos par), coaxial 222 (sin eje hueco), P y PB (desde 10 000 y 3 000 N·m). Línea U (sinfín, hasta 2200 N·m, eje hueco): falta el catálogo 122.
- Archivos: `cabezal_opciones.py`, `numeros_opciones.py`, `lamina_opciones.py` en `memorias/testera-carro/rev-0/`. Lámina y STEP en `/mnt/project-files/scrapper/carro/testera-nueva/opciones-lentax/` (el STEP del F2T3 va sin el motorreductor).
- Preliminar: rodamiento 0,87; reductor 0,90 con la rueda patinando; repisa 105 y placa de apoyo 151 MPa contra 202,5; pared sobre la ranura 80, labio 88 y planos de la caja 87 MPa contra 211,5.
- Falta: cordón de la repisa, placa y bulones de la garra con la carga sumada, bulones de las cajas en su posición nueva, puerta, tacos, fatiga, DXF del KL2 y revisión independiente.
## Falta
1. Visto bueno de Fede.
2. Lentax por escrito: eje hueco con brida, carga y momento por agujero, lugar para las tuercas, arandela de la punta, peso y centro de gravedad (S-CR28, S-CR29).
3. Proveedor del buje de goma (S-CR35).
4. Fatiga de cordones y chapas.
5. Memoria en formato C: `calc.py` y el PDF de `rev-0/` son viejos y tienen errores.
6. Brida de la diagonal con la base de 28,6.
7. Reemplazar la testera en el artefacto «Carro del redler».
## Skills
Usadas: inicio-tarea, verificacion-uniones, artefacto-ingenieria, memoria-calculo. Agente revisor-independiente. Context Mode: 31,7 % retenido.
