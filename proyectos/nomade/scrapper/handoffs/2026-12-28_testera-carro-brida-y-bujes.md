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
- Sujeción simplificada (28 dic, 20:25, pedido de Fede): planchuela recta de 25,4 × 100 en las dos patas del lado del cajón (2 M16 en lugar de 4), taco a 91 mm del rodamiento en lugar de 146. Repisa 57 MPa, planchuela 173 MPa contra 202,5; M16 16,5 kN de 90,5. Lentax tiene que admitir la carga en dos patas.
- Lo investigado: SEW (download.sew-eurodrive.com, 31981496, «Mounting of hollow-shaft gear units» y «Torque arm /T»): con dos rodamientos en el eje, el reductor va solo sobre el eje con brazo de reacción, sin patas ni brida fijas; el brazo, del lado de la máquina. Demag RS y DRS: eje hueco y soporte de par abulonado al bloque de rueda (D1) o a la estructura (D2). Con un solo rodamiento el reductor hace de segundo apoyo: carga estimada 10,9 kN en el KL2 (admite 18,8), pero el otro rodamiento sube a 38,3 kN; no conviene.
- DXF pedidos a Fede: KL2 con patas y sin brida, H1, 90 L con freno; F2T3 sin brida.
- Preliminar: rodamiento 0,87; reductor 0,90 con la rueda patinando; pared sobre la ranura 80, labio 88 y planos de la caja 87 MPa contra 211,5.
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

## Selección por catálogo Lentax (28 dic, 21:44 ART; preliminar, sin revisión independiente)

Pedido de Fede: calcular cada línea con el método de su catálogo y dar el modelo exacto para bajar el CAD. Script: `memorias/testera-carro/rev-0/seleccion_lentax.py`. Catálogos leídos: C 222, F 622, KL 723, U 122, BLOC2 423.

- Demanda por rueda motriz: 251 N·m a 31.8 rpm (0.84 kW). Factor de servicio 1.8: grúas, mecanismo de traslación, 16 y 24 h (KL y F pág. 13, C pág. 11; D-TR22). El catálogo U no trae esa tabla: usa un gráfico y pone los puentes grúa en la clase II (pág. 7 y 8); se mantiene 1.8.
- Qué cambia: antes se exigía además que el par nominal cubriera la rueda patinando (1490 N·m). KL, F y C admiten sobrecargas instantáneas de 2.5 veces la potencia nominal (pág. 6; C pág. 5). Con eso alcanza el F1T3, que se había descartado. U y BLOC2 no dan factor de sobrecarga: lo tiene que informar Lentax.
- Modelos para el CAD: KL2 (H1a), F1T3 (HB3), U 25 (PN1a, Hu), BLOC2 B2-110 i 50 (H1A), todos con motor 90 L, 2 HP, 4 polos, con freno y eje hueco. C2T3 solo como referencia: la línea C trae eje macizo.
- El B2-150 deja de hacer falta: sale el B2-110, que admite motor 90 con i 50, 60 u 80 (pág. 7).
- Rueda directa sobre eje macizo: solo el C5T la soporta (5840 contra unos 4920 daN), con 385 kg y 10 HP.
- Los nombres de los DXF siguen el catálogo F, pág. 62: HB5 es la posición con brida; HB3, la misma sin brida.
- Main integrado (PR 60 y 67). `numeros.py` pasa a leer RISA V26; los usos no cambian en las cifras informadas.
- Con el margen de 0.80 para lo nuevo (normas §6.9, D-152) hay que rever: rodamiento 22213 (0.87 con KL2) y B2-110 i 50 con motor 90 (0.86). El B2-110 pasa a i 40 con motor 100 L de 3 HP (0.72, 35 rpm, 45 Hz).

## Eje macizo clavado en la rueda (28 dic, 22 h ART; concepto, sin revisión independiente)
Pedido de Fede: clavar el eje macizo del reductor en la rueda, sin tacos de goma, con bulones. Pasó el catálogo de testeros de GH Cranes como guía.
- GH (pág. 3): «Las ruedas, sobre las que van instalados los rodamientos, son de doble pestaña, con motoreductores de ataque directo, por medio de eje estriado». Es el mismo principio. En los cabezales de pórtico (pág. 7) el reductor se toma con una varilla abulonada a la viga.
- Geometría: `cabezal_macizo.py`. Rueda Ø200 con cubo de una pieza, dos 22216 sobre el cubo, eje Ø50 × 100 del KL2 con chaveta 14 × 9 y tornillo M16. Planchuela 50 × 12.7 con un M16 en cada punta. Salen el eje propio, la chaveta de la rueda, la repisa y los tacos.
- Cálculo: `numeros_macizo.py`. Más justos: rodamiento 0.80, pared sobre la ranura 0.80 (chapa de 19.05; con 12.7 no verifica, 237 contra 211.5 MPa) y chaveta 0.75 con la rueda patinando.
- Vistas: `vistas_macizo.py` y `lamina_macizo.py`. La rueda sale por la punta y el reductor hacia afuera, sin choques (KL2 esquemático).
- Si se elige, el CAD de Lentax se baja con eje macizo y patas. Falta: fatiga del cubo, del eje y de la pared, uniones nuevas, revisión independiente.
- El artefacto sigue mostrando el F2T3 con brida hasta que Fede elija.

## Eje propio escalonado, con criterio de Shigley (28 dic, 23 h) — PROPUESTO

Fede rechazó el corte de «Eje macizo clavado en la rueda» por mal diseño y pidió leer el Shigley (11.ª ed., 7-2, 7-3, 7-7 y 11-12, con figuras).

- **Qué estaba mal:** chavetero bajo el asiento del rodamiento con unos 11 mm de pared; eje Lentax de 100 mm que no llega al centro de la rueda (el de GH la atraviesa); los dos rodamientos retenidos; chaveta de 90 mm, mayor que 1.5 d; asientos de precisión en la pieza de desgaste.
- **Propuesta** (en el historial de git, commit anterior a `cabezal_tapas.py`): eje SAE 4140 75–80–collar 100–85–75–60–50; KL2 de eje hueco con chaveta y M16; rodamiento 22215 de la punta fijo y el del lado del motor flotante; planchuela abulonada, sin goma; el cartucho sale entero por la punta.
- **Usos:** rodamiento fijo 0.82 (pasa el límite de 0.80, a resolver), pared sobre la ranura 0.80, rueda 0.78, chaveta del reductor 0.76, fatiga del eje 0.71.
- **Revisión independiente:** hecha sobre la versión anterior; se corrigieron el tope del aro flotante, el roce del collar, los tornillos propios de las tapas y la placa de la punta. Los arreglos no se volvieron a revisar.
- **Falta:** CAD del KL2 de eje hueco. Si el agujero apoya solo en dos tramos, la chaveta de 75 puede subir a 0.98 y hay que repartirla. Fatiga de cordones, uniones nuevas, material y tolerancias.
- **CAD a pedir:** KL2 con eje HUECO, patas, sin brida, posición H1, motor 90 L con freno. Reemplaza al pedido de eje macizo.

## Alojamientos embutidos, sin ranura (28 dic, 23:26 h) — PROPUESTO, reemplaza al anterior

Fede: el eje escalonado va bien encaminado, pero la ranura para el montaje no es práctica ni usual; quiere todo embutido y con tapas, como FORVIS, GH y las tres fotos que pasó, y más simple.

- **Propuesta** (`cabezal_tapas.py`, `numeros_tapas.py`, `lamina_tapas.py`, `vistas_macizo.py ... tap`): cajón cerrado con un agujero Ø160 por pared (dos chapas iguales de 12.7); alojamiento torneado igual en los dos lados, espiga embutida; tapa plana con los mismos 6 M12; anillo Seeger 75 en lugar de placa y tornillos; tapa de cabecera con 4 M10.
- **Armado:** rueda por la punta; eje con el alojamiento del lado del motor ya puesto, por el agujero de ese lado; del otro lado casquillo, alojamiento, rodamiento, Seeger y tapa; reductor y cabecera. Controlado en 3D: las cuatro salidas quedan libres.
- **Rueda a presión (CMAA 70-2015, 4.13.5: a presión sola o con chaveta):** H7/p6, se monta con la rueda calentada. Para sacarla, hasta 105 kN con un extractor que tira de 4 roscas M10 del cubo y empuja la punta del eje; no carga el cajón.
- **Usos:** rodamiento fijo 0.83 con clase F (40 000 h; S-CR26), rueda 0.78, chaveta del reductor 0.76, chaveta de la rueda 0.73, fatiga del eje 0.64, pared sobre el agujero 0.54.
- **Revisión independiente:** la cadena axial cierra. Se corrigieron el choque de la rueda con el taco de la cabecera, el extractor y la rosca de la punta interior; esos arreglos no se volvieron a revisar.
- **Falta:** fijar juego y suplementos de la tapa interior; comprobar la planchuela, su oreja y cordón; bulones de la planchuela sin apretar en z (tuerca autofrenante) para no fijar el eje dos veces; cómo se alinean los dos agujeros Ø160 en el taller; CAD del KL2; medida comercial de los retenes 85 x 110 x 9.

### Respuesta de Fede y motores (29 dic, 00:23 h)

- Fede: «MUCHÍSIMO MEJOR». Se sigue con los alojamientos embutidos; falta elegir el motorreductor.
- Pedidos los CAD de **KL2** (33 rpm, i 42.72, con patas, H1; recomendado) y **F2T3** (32 rpm, i 44.23), los dos de eje hueco Ø50, sin brida, motor 90 L de 2 HP con freno.
- **F1T3 sale de la lista:** eje hueco Ø40, chaveta 12 x 8 (catálogo 622, pág. 65); con la rueda patinando y largo 1.5 d da 1.38. U 25 y B2-110 también salen: sin factor de sobrecarga en su catálogo.

### Motores reales y opción de compra (29 dic, 00:39 h)

- Fede pasó los STEP `3D_KL2_90_PH_H1a` y `3D_F2T3_90_PH_HB3`. Montados con `motores_reales.py` (choques y luces) y `lamina_motores.py`. Los dos traen el motor estándar: con freno crece 60 mm (catálogo 723, pág. 41).
- **KL2 (recomendado):** agujero Ø50 continuo, así que la chaveta queda en 0.76 (S-CR42 cerrado). Sobresale 268 mm, freno incluido. Se corrió 5 mm hacia afuera (Z1 = 878) porque pasaba a 2 mm de la garra. Las patas coinciden con la planchuela. **Pendiente:** queda a 1.6 mm de los bulones de la garra; hay que correrlos.
- **F2T3:** el agujero está rebajado a Ø60 en el medio y solo apoya 68 mm en cada punta: una chaveta sola da 0.98; irían dos. Eje propio (chavetero girado y largo) sin dibujar. Sobresale 580 mm, unos 640 con freno.
- **Compra:** `memorias/testera-carro/COMPRAR-TESTERA.md` (MH-2520, cabezal equivalente, proveedores y qué pedir).
- Sin revisión independiente de este ajuste. Falta que Fede elija el motor.

### Casos con partes de FORVIS (29 dic, 01:09 h)

- Fede pidió los dos casos: testera comprada entera, o cabezal comprado con viga nuestra. La cotización incluye motores y reductores, sin marca ni modelo. Respondió «Okey genial» a la propuesta del KL2: se sigue con ese motor en la testera propia.
- Resultado en `memorias/testera-carro/COMPRAR-TESTERA.md` §5; texto para mandar en `PEDIDO-FORVIS.md`. Falta: respuesta de FORVIS y precio.
