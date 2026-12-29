# Handoff: testera propia del carro del redler (29 dic 2026)

**Estado:** geometría cerrada por Fede para pasar a CAD (D-CR44, 29 dic 14:26). No apta para fabricar hasta cerrar «Por definir». FORVIS queda archivado (D-CR34).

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

Repetidos: sin choques, desarme libre, KL2 sin choque. 

## Tercera revisión independiente
Faltaban en la testera conducida las dos bases BR1-UT3, donde se abulona el larguero (UC-02). En el CAD V8 están en `Testera_Libre`. Se agregaron con 220 de alto en lugar de 164: así la tira entra por el canto de la tapa y del fondo, y no por el alma de 4.8.

| Hallazgo | Qué se hizo |
|---|---|
| Cordones de la base con 1.8 mm de luz en la raíz (chaflán de 6) | Chaflán de 4 y filetes de 4: 0.30; el fondo en el extremo de la base, categoría E', 0.76 |
| El cordón diafragma–fondo no se podía hacer con el fondo cerrado al final | En la conducida, platina de 6.35 × 40 × 60 bajo los diafragmas de ±612.5 y agujero alargado de 42 × 20 en el fondo, soldado desde afuera: fondo 0.70 |
| Nada verificaba los cordones que cargan la pared: hasta 1.29 contando el corte | Fondo de 2220 (solape 62), cordón pared–tapa de 6 corrido y ranura de 50 × 20 en el alma, soldada a la pared: 0.65; alma en la ranura 0.79 con la pared en el 40 % de su parte (S-CR51, lo acepta el responsable) y pared 0.74 |
| El cordón del borde inferior del alma terminaba cerca del rincón: 0.93 | Se elimina; ese borde se sella |
| El pie del Ø236 no sumaba la fuerza del cajón | Sumada: 0.79 |
| Rincón con 243 de alto en lugar de 220 | 0.63 |
| Faltaban filas | Rosca de la base con pretensado 0.71; torsión de la pierna 0.33; pierna con vuelco 0.71; brida de la diagonal entre almas 0.31 |
| Fy de F-36 en más de 16 mm | 345 en todas las filas |

Espesor de las bases BR1-UT: se dejan 28.6 arriba y 22.23 al costado. 22.23 arriba verifica (0.54 según el revisor), pero baja 6.4 mm la junta y obliga a corregir columnas y diagonales; tampoco mejora la fatiga de la tapa.

## Aprobación y pendientes cerrados (29 dic, 10:10 ART)
- Fede aprobó el diseño propio (D-CR37) y sigue él con piezas, planos, materiales, memorias y cotización.
- Ruedas con la V28 de pistones (`rev-1/carro-v28.json`): ver «Cuentas con la V28». S-CR50 cerrado.
- Alma en los M16 de la garra: las barras roscadas pasan a 263.2 y se sueldan por las puntas a dos diafragmas; la motriz suma dos, a 777.6 del centro. Barra 0.10, cordones 0.07. Pasó la revisión independiente.

## Rodamiento 22216 y cotejo con catálogo (29 dic, 10:26 ART)
- Fede eligió 40 000 h (D-CR38): 22216 en lugar de 22215. Eje Ø80 n6 / Ø85 p6 / collar Ø100 / Ø90 h9; rueda Ø85 H7; alojamiento Ø140 H7, 39.6 hacia adentro; retén 90 × 110 × 10; anillo DIN 471 de 80. El cajón no cambia.
- Catálogos leídos: NSK 22216EAE4 (docs.rs-online.com/ac2d/A700000014900929.pdf); SKF 140-710 BIMG, julio 2019 (eje n6 con P > 0.05 C y Ø61 a 100, juego mayor que el normal); SKF retenes 2009 (eje h11, 30 HRC, asiento H8); DIN 471 en fasten.it.
- Revisión independiente del cambio y de los diafragmas de la garra: cierran. Corregido: largos en la lista, interferencia del calado de Ø85 (0.059; extractor 0.79) y plano de casquillos.
## Soporte del reductor y unión pared–alma (29 dic, 10:41 y 10:44 ART)
- Fede rechazó el 40 % en la pared (tiene que salir de la estática) y el agarre con planchuela (D-CR39, D-CR40).
- **Unión pared–alma:** se verifican los dos extremos. Fondo de 6.35 × 2260, solapado 82 con la pared; sin ranura en el alma ni diafragmas a 777.6.
- **Soporte:** placa de 19.05 × 230 × 238.1 con dos nervios de 9.53 y cierre de 6.35, soldada a un brazo de 12.7 × 127 de la misma chapa de la garra (F-36, 560 × 377). El par entra al cajón por los 4 M16 de la garra, con caras granalladas sin pintar (AISC 360-22 J3.8, clase B).
- **Fuerza que toma el soporte:** 9.8 kN, de la flexión y el corte del cajón entre garra y rueda (0.06 mm), el eje (0.003) y el rodamiento (0.02, S-CR58), por la rigidez del brazo (117 kN/mm). Más 3.6 kN por 0.03 mm de luz al armar (S-CR59).
- **Interpretaciones:** U de la tabla D3.1 caso 4 usado también en fatiga; M16 de las patas a fatiga con el reparto de Shigley (ec. 8-23): 0.49. Al pie de la letra de AISC 360-22, apéndice 3 §3.4, el bulón toma todo el rango y da 1.40. Lo decide el responsable.
- Tres vueltas de revisión independiente; en la última nada bloquea el cálculo. Todos los usos quedan hasta 0.80.
- Modelo del 22216 E: `cad/SKF-22216-E.stp.xz`, del STEP que pasó Fede.

## Garra y soporte separados (29 dic, 11:50 ART, D-CR41)
Reemplaza lo de arriba sobre el soporte unido a la garra y los 9.8 kN.
- **Garra:** pierna 12.7 × 150 × 310 y labio, 2 M16 uno sobre otro a 350 del centro, una barra roscada vertical de 48 × 19.05 × 186 por dentro. Tiro 5.75 kN. Igual en las dos testeras.
- **Soporte:** pierna con brazo 12.7 × 710 × 365 F-36 (brazo de 95 de alto), centro a 760, 4 M16 a dos barras roscadas de 260. Placa, nervios y cierre como antes.
- **Fuerza entre soporte y eje:** se resuelve por compatibilidad en vertical y horizontal (`marco()` en `calculo.py`), con el eje entre sin rigidez y rígido. La cuenta anterior (9.8 kN) estaba incompleta: faltaban la fuerza que produce el par al doblar el brazo y la componente horizontal. Hoy: 6.1 kN por movimiento de la rueda, 2.1 por el par de servicio, 1.1 por láminas; total 8.9 de servicio y 13.4 con la rueda patinando, contra 18.8 del catálogo (0.71).
- **M16 de las patas:** 0.78 con todo el rango en el bulón, AISC al pie de la letra. No hace falta elegir criterio.
- Revisión independiente en tres vueltas: no bloquea y ninguna fila pasa de 0.80. La barra vertical de la garra se acota 48 como máximo; contando los cordones pasaría a categoría D y daría 0.51.
- Se propusieron a Fede reglas de cálculo; esperan su respuesta.

## Falta
1. Momento de RISA en la testera a 350 del centro (S-CR61).
2. En el pedido del KL2: agujero Ø50 H7 y fuerza radial de hasta 8.9 kN en servicio y 13.4 kN con la rueda patinando, en cualquier dirección. Lo demás sale del catálogo 723 (Fede, 29 dic 11:43): eje hueco con patas, H1a, con el agujero pasante, vale para los dos lados (pág. 17 y 50); base rígida y láminas (pág. 7); 18.8 kN (pág. 16); fundición gris (pág. 5); 649 mm del eje de la rueda a la cola del motor 90 L con freno (pág. 37 y 41); 85 + 23.5 kg.
3. Respuesta de Fede a las reglas de cálculo propuestas el 29 dic.
4. Taller que mecaniza los Ø160 enfrentados; plazo de engrase.
5. Memorias en formato C, cuando el detalle quede fijo en CAD, y planos.

## Dependencias
- **Del hilo del carro:** nada pendiente para el cajón. UC-01 a UC-03 esperan la geometría final de esta testera.
- **Carro (UC-02):** la brida del larguero va contra una base de 22.23 con M16 × 35 (la brida BR1-G del carro pasó a 12.7: entran 19.3 en la rosca; con × 40 tocan el alma); la cara queda 1.55 mm más adentro que en el CAD V8.
- **Traslación depende de esta testera** para fijar la garra: pierna de 12.7 × 150, 2 M16 a 130 uno sobre otro, centro a 900 mm del eje de la rueda.

## Soporte del reductor alrededor de la tapa (D-CR42, 29 dic)
Reemplaza el soporte de brazo a 760 del centro. Es una sola chapa F-24 de 12.7 plegada en L (desarrollo aproximado de 531), con 4 M16 roscados en la pared de 19.05 y las 4 patas del KL2 sobre la cara horizontal.

- **Arrastra:** KL2 30 mm más afuera y eje motriz 30 más largo (450.8), fondo de 6.35 × 2300, pared lateral de 372, diafragmas de punta corridos y, en el alma de afuera de la motriz, 4 agujeros Ø18 por rueda, a ±140 y ±55 del eje, en lugar de los de 660 y 860.
- **Fuerza sobre el eje hueco:** 8.8 kN en servicio y 11.9 kN patinando, contra 18.8 del catálogo.
- **Revisión independiente:** no bloquea. Se corrigieron el par repartido entre las filas de patas, el corrimiento horizontal del eje por la tracción, la chapa horizontal corrida 25 mm, el par sobre la pared y la flexión de la pared fuera de su plano. Ninguna fila pasa de 0.80; soporte, 0.73.
- **RISA V19 del carro:** cuentas repetidas con `carro/datos-v19`; el mayor cambio es de +0.02 (cajón junto a las bridas, 0.71) y ninguna fila pasa de 0.80.
- **Peso:** testera motriz de 363.8 a 327.4 kg.
- **Pendiente:** S-CR58, S-CR59, S-CR61 y S-CR62; acceso de llave (27 mm) a los 2 bulones del lado del motor.

## Soporte del reductor con nervios (D-CR43, 29 dic)
Reemplaza la chapa plegada. Dos chapas F-24 de 12.7 soldadas en L, horizontal de 270 de ancho, y dos nervios de 9.5 × 30 por abajo, a 10 de los bordes; filetes de 6 por los dos lados. No cambia ninguna otra pieza ni los agujeros. Testera motriz: 334.4 kg.

- **Por qué el nervio es bajo:** el soporte tiene que ceder un poco cuando la rueda se carga. Con nervios de 40 los M16 de las patas dan alrededor de 0.90 a fatiga.
- **Rodamiento (S-CR58):** la estimación de 0.045 mm se reemplaza por la fórmula de NSK con los rodillos del CAD de SKF: 0.0214 mm. Con la cota vieja, el nervio no verificaba.
- **Fuerza sobre el eje hueco:** 9.5 kN en servicio y 12.8 kN patinando, contra 18.8 del catálogo.
- **Revisión independiente:** bloqueaba por los nervios a ras del borde (sin lugar para el cordón de afuera) y por el alto del nervio en la primera fila de patas (0.82). Corregidos los dos; esa fila da 0.70 y los M16 de las patas, 0.73. El revisor controló la rigidez con un FEA propio: la fuerza en el eje da menos, 9.5 a 10.0 kN. Ese FEA es solo control de la revisión.
- **Sin cuantificar:** efecto palanca en los M16 de las patas.

## Paso a SolidWorks (29 dic, 14:31 ART)
Fede: «Deja todo preparado para pasarselo al hilo de Solidworks y que haga todo el dibujo en solidworks el mismo». El paquete está en `cad-testera-propia/` (guía, 37 piezas con código, material, peso y posición, y los STEP). Los 37 STEP se releyeron contra `piezas.csv` sin diferencias.
- Comerciales: retén SKF 90X110X10 HMSA10 RG (10 en el carro; ficha SKF leída; CAD de Fede en `cad/SKF-90x110x10-HMSA10-RG.stp`, calza en sus posiciones sin choques), rodamiento SKF 22216 E C3 (8), anillo DIN 471 80 × 2.5 (6).
- Tapa de cabecera sin los 2 M10 (29 dic, pregunta de Fede): eran para el taco del tope, que ya va abulonado a la chapa del tope con sus propios M10 (D-TR69).
- Memorias copiadas a G: el 29 dic a las 19:25, en `10.04-Carro Redler\V_Actual\Archivos Exportados\PDF\Memorias de Cálculo`: rueda y eje en Ruedas, cajón en Estructura, soporte del motor en Motores y garra en Accesorios.
- El soporte del reductor es de mano derecha e izquierda; las chapas sueltas son las mismas.

## Cuentas con la V28 (29 dic, 15:13 ART)
La V28 es el puente con la testera propia adentro. Las ruedas del lado del motor suben 1.4 % como máximo (70.9 kN con el factor de carga).
- **Ninguna medida cambia.** Máximos: alma donde termina el fondo 0.795, rodamiento fijo 0.792, extractor 0.788, rueda 0.783. Bulones de las patas del motor 0.737.
- Fuerza sobre el eje hueco del KL2: 9.6 kN en servicio y 13.0 kN patinando (admite 18.8).
- En `numeros_tapas.py`, RS pasó de 11.8 a 12.0 para que la fuerza supuesta en el eje cubra la calculada.
- El cajón, la base del larguero y las diagonales usan los extremos de barra del carro solo (V19). La V20 difiere en 0.2 kN como máximo. Los extremos de esas barras dentro del puente con la V28 no se extrajeron.
- Bulones de la brida BR1-G (12.7): × 35 en la base del larguero, × 40 en las bridas.

## Dónde va la memoria (Fede, 29 dic, 15:26 ART)
Las memorias del carro, y la de la testera es una, se guardan directo en `G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.04-Carro Redler\V_Actual\Archivos Exportados\PDF\Memorias de Cálculo`, con las mismas subcarpetas que las del puente. Las del puente siguen en `10.03-Scrapper` (D-TR66). La de la testera todavía no está emitida.
## Ajustes del dibujo en SolidWorks (29 dic, 16:10 ART)
El hilo de SolidWorks dibujó las dos testeras en `V_Actual` (faltan bulones y anillos Seeger) y encontró dos detalles. Corregidos en `testera.py`, STEP, planos y artefacto; sin choques y con el desarme libre.
- Chaflán de 2 × 45° en el agujero Ø85 de la rueda, solo del lado del collar del eje, y en el Ø60 del casquillo del reductor, solo del lado del rodamiento: libran el radio de 1.5 del eje. Del otro lado de la rueda no va, porque ahí apoya el casquillo de Ø90.
- Bridas de la columna y de la diagonal: 28.575 exacto (estaba redondeado a 28.6).
## Puntos del hilo del puente cotejados con las cuentas (29 dic)
- **Rodamiento 22216:** calculado con la capacidad de NSK (264 kN); la lista dice SKF (243 kN, uso 0.86). Fede elige la marca en «Cálculo de mecanismos», punto 6. No se cambia nada antes. Punto 9: dónde apoya el retén exterior.
- **Chavetas:** ya usan la altura real de contacto (5 en la rueda, 3.5 en el eje hueco), no h/2.
- **Empuje lateral en el eje:** ya entra como momento, empuje por radio de rueda, y la tracción flexiona en horizontal.
- **Cubo de la rueda, montaje a presión:** faltaba. Con la interferencia máxima de 0.059, presión 39.7 MPa, tangencial 99.1, von Mises 123.8 MPa. Falta la fila en la memoria, contra la fluencia del acero de la rueda.
- **Motor KL2 2 HP, 33 rpm:** factor fz 4.00 en el catálogo (pág. 20) contra 1.8 de la tabla de grúas con 16 a 24 h. La potencia sale de la memoria de traslación del carro, con resistencia 0.03 de la ISO, más exigente que las 16 lb/ton de la CMAA. Falta cotejar el gráfico de la página 10.
## Respuestas de Fede en «Cálculo de mecanismos» aplicadas (29 dic, D-CR50)
- **Eje con la CMAA 4.11.4, seis secciones (`rev-1/eje_cmaa.py`):** cumple. Máximos: 0.72 a resistencia y 0.75 a fatiga, en la punta del reductor; torsión más corte 0.71 y 0.52.
- **Eje con Shigley (dato):** a fatiga queda bajo 2.0 en tres secciones: 1.11 en el escalón de la punta, 1.16 bajo la rueda y 1.22 en el chavetero del reductor. A fluencia, 1.91 como mínimo. Supone todo alternado y los factores de tanteo de la tabla 7-1. Bajo la rueda usa 3.9 de aro calado; con el chavetero solo daba 2.27. No cambia el diámetro; la memoria lo marca y lo rehace con Peterson y los radios definidos.
- **Rodamiento:** NSK 22216EAE4 C3, 0.79; reserva estática 3.28. Falta κ: depende de la grasa, sin elegir.
- **Camisa 99352** (catálogo SKF Speedi-Sleeve, docs.rs-online.com/f75e/A700000014065182.pdf): eje de 89.92 a 90.07, ancho útil 11.13, ancho total 13.67, pestaña Ø101.6, pared 0.25. El Ø90 del eje tiene que ser h8, y el collar Ø100 pasa de 5 a 4 de ancho para que el labio contra el polvo apoye en la parte lisa. Con el collar de 5 quedaba justo en el borde.
- **Chavetas:** SAE 1045, fluencia 430 a 550. Uso 0.72 y 0.80 contra una reserva de 1.5, con la rueda patinando (el par máximo del motor no está en el catálogo).
- **KL2:** fz 4.00. El gráfico de la página 10 llega a 4.0 solo en su extremo (carga III, 24 h, unas 1300 maniobras por hora).

## Garra junto al motor y soporte sin puntas vivas (Fede, 29 dic 17:20 ART, D-CR51)
- Garra de 350 a 990 del centro, en las dos testeras. El tiro baja de 6.2 a 4.4 kN.
- Fila nueva: alma del HEB 120 por el tiro de un solo lado, con solo los 150 del labio trabajando. Da 0.79 a 990; a 350 daba 1.11 y no se había calculado.
- R12 en las dos puntas donde el Ø230 del soporte corta el borde de arriba. Suplementos del soporte de 154.
- `rev-1/agujeros.py` mide borde y separación de todos los agujeros para bulón.
- Revisión independiente hecha: sus observaciones están aplicadas.
- Pendiente: repetir el cajón con RISA V20; barrido de rosca de M8 y M10 en la memoria.

## Memorias de cálculo (29 dic)
- **Cuatro memorias en formato C, Rev. 0**, en `memorias/testera-carro/rev-1/memoria-1` a `memoria-4`: rueda y eje, cajón, soporte del motorreductor y garra. Se generan con `memoria_1.py` a `memoria_4.py`, que leen `calculo.py` y cotejan cada número. La cuenta usa RISA V28 (ruedas) y V20 (cajón), D-CR46, que está en la rama del carro.
- **Corregido con la revisión independiente:** par de placa del KL2, 434 N·m (1410 rpm, i = 42.72; antes se usaban datos del F2T3); factor ν en el peso del KL2 y en la fuerza del soporte; punta del fondo en categoría E′ (antes E); rango de la carga de rueda tomado rueda por rueda y en el caso I (9.1 kN; antes 43.5, que juntaba las dos testeras); empuje lateral sumado en el cajón, con su vuelco en el tramo sin fondo; vaciado y viento comprobados aparte como ciclos menos frecuentes; contacto de la garra en la punta del labio.
- **Oblicuidad del carro en la punta del fondo (memoria 2, §6.3):** control de más, porque la ISO 5049-1 §7.1 pide la fatiga solo con el caso I y las fuerzas laterales de traslación son caso II. Con los 1.15 millones de movimientos de `operacion/horas_traslacion.py`, todos con la oblicuidad máxima e invertida cada vez, el daño suma 0.88, con límite 1. A Fede se le informó ese 0.88. El empuje del giro que se suma a RISA es el criterio C-5 (D-TR22).
- **Filas nuevas:** pestaña de la rueda, ranura del anillo, corte de almas, J10.2 y J10.3 bajo la brida de la diagonal, apoyo del empuje en el diafragma.
- **Requisitos nuevos de plano y compra:** radio 1.0 en el fondo de los chaveteros, chaflán 1.2 × 45° en las chavetas solo del lado del eje (ver «Chavetas»), inspección visual del eje terminado con certificado de material y dureza, anillo Seeger de 80 con carga axial de 10.8 kN o más.
- **Abierto:** fijación del riel HEB 120 al puente contra el tiro de la garra (4.40 kN hacia arriba).
- El supuesto del factor de forma a corte pasó de S-CR63 a S-CR65, porque el S-CR63 lo usa el hilo del carro para el perno de la horquilla.

## Chavetas (29 dic, 18:40 ART)
El hilo de SolidWorks vio que el chaflán de 1.2 en todas las aristas le quitaba apoyo a la chaveta y que la memoria 1 no lo descontaba: la del reductor pasaba de 0.80 a 1.21. Corregido y con revisión independiente.
- **Rueda:** 22 × 14 × 60 (antes 56), dos puntas redondas, 0.77. **Reductor:** 14 × 9 × 107 (antes 75), punta redonda hacia adentro y recta hacia afuera, 0.72.
- Radio 1.0 a 1.1 en los chaveteros del eje, con chaflán de 1.2 × 45° en la chaveta solo de ese lado, que se marca. Del lado del cubo, los valores de la DIN 6885 (tabla del catálogo OPAC, en Drive). Lentax fabrica sus chaveteros por esa misma norma (Lentax 723, pág. 7).
- Sin choques en 3D. Cambian los dos ejes, las dos chavetas, los STEP, los planos y la memoria 1.

## ABIERTO: soporte del motor y punta del eje motriz (29 dic, 21:00 ART)
Al definir la arandela Ø70 × 8 se vio que aprieta el eje hueco del KL2 contra el eje. La memoria 3 supone que el eje hueco corre libre a lo largo (Fz = 0), y eso no se cumple. **La memoria 3 no vale en ese punto y el soporte no se puede fabricar así** (S-CR66).
- El empuje lateral corre el eje de 0.27 a 0.50 mm hacia un lado, por el juego del 22216.
- Con el eje hueco trabado y 0.3 mm, la cara vertical llega a 377 MPa contra 211.5.
- Con el eje hueco suelto queda el rozamiento, que tampoco se contó: con 2 kN la cara vertical da 215 MPa. La chaveta sola, con el par de servicio, puede frenar más que eso.
- Engrosar todo el soporte a 15.9 o 19.05 aumenta la fuerza en el plano sobre el eje (10.65 y 11.64 kN en servicio) y pasa las cotas con que se calcularon eje y rodamientos.
- Pendiente: elegir el arreglo (arandela contra la punta del eje, con luz al eje hueco; casquillo fijado aparte; cara vertical más resistente), recalcular memorias 1 y 3, revisar y avisar a SolidWorks, que tiene en espera la punta del eje, el casquillo, la arandela y el soporte.
