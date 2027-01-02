# Nómade · Scrapper — Handoff maestro

**Actualizado:** 28 dic 2026 · **Responsable:** Federico Allegri

**Cómo leerlo:** por cada sistema, qué está definido, qué da el cálculo vigente y qué falta. Lo descartado está en `DESCARTES.md`; las decisiones, en `DECISIONES.md`; la última revisión de cada memoria, en `memorias/INDICE.md`. El estado anterior completo, con la historia del 9 al 25 dic, está en `handoffs/2026-12-25_estado-historico.md`.

**Regla de cierre (D-81):** nada se da por cerrado sin procedimiento, cálculo, supuestos y resultados verificados al 100 %. Los supuestos abiertos están en `supuestos.csv`.

> **CONTIENE SUPUESTOS A VERIFICAR.** Lista completa: `supuestos.csv`, estados «a verificar», «a definir», «a aprobar» y «a confirmar».

## 0. Lo que hay que saber antes de tocar nada

1. **Qué es.** Puente reticulado de 20,5 m de luz y 1,85 m de alto que se traslada sobre dos rieles de piso y lleva la cinta de arena. Arriba rueda el carro del redler (recuperador de cangilones, de un tercero) con su contrapeso. Son dos equipos iguales; primero se arma uno. Se desarma y se muda cada mes.
2. **El puente está terminado (D-140, 24 dic).** Ningún hilo lo modifica ni le propone cambios nuevos; lo que se encuentre se informa.
3. **Los cambios de piezas se proponen, no se piden por tarjeta (D-141).** Van al final de cada memoria, con alternativas y una recomendada. El cuerpo de la memoria verifica el CAD vigente.
4. **Corridas RISA vigentes** (contrapeso 35 kN y punta del redler apoyada en 0, D-CR7):

| Uso | Corrida | Dónde |
|---|---|---|
| Puente completo | **V27** (29 dic, D-156): V26 con el carro igual a la V18 (travesaño, 50×50 de 4.75 mm, G5 y G6 articuladas de costado). El puente no cambia: usos dentro de ±0.02. Las memorias del puente siguen emitidas con V23 | Drive `10.03-Scrapper\RISA\V_Actual`; `memorias/_cargas-v27/RESULTADOS.md` |
| Traslación: vías, ruedas, motores, topes y garras | Memorias emitidas con **V26** (D-TR70). Con V27 la reacción máxima en rueda pasa de 149.2 a 149.3 kN | V26 en `RISA\_Archivo\V26` |
| Carro del redler solo | **V18 Articulada**, variante pistones (29 dic, D-156); la rígida es control. La variante con tensores quedó descartada por ahora (D-CR35); su última corrida propia es la V16. Las memorias siguen con V15 | Drive `10.04-Carro Redler\RISA\V_Actual` |

   Pendiente: reemitir las memorias del puente con V27 y las del carro con V18. Largueros del carro (M490): 0.85 con pistones.
   Uniones de las diagonales del carro con momentos, RISA V18: `memorias/carro/DIAGONALES-CON-MOMENTO.md`. G6 de 9.53 mm da 0.84 articulada de costado (S-CR43, aceptado) y con tapa en la punta delantera de los dos largueros. G15 da 0.94, o 0.47 con tapa. Pivote, travesaño y placas nuevas: hilo del carro, PR 72.
5. **Normas:** cargas ISO 5049-1. En el puente y en el carro la resistencia es AISC 360-22 (D-97, D-CR18). La fatiga del puente la rige AISC 360-22, apéndice 3, con la ISO de control (D-122). La unión cinta–puente va igual (D-UC6).
6. **Materiales:** chapas y perfiles laminados F-24; piezas roscadas F-36 (IRAM-IAS U 500-42); tubos con costura TE-20 (IRAM-IAS U 500-2592; Fy 220 en cuadrado y rectangular, 200 en circular; D-119), con espesor de diseño 0,93·t; electrodo E70 (D-94). La estructura del carro no se galvaniza (D-CR14).
7. **Bulones del puente:** M20 10.9 ISO 7412, tuerca ISO 7414 y arandela ISO 7416 (D-CR17). Largos: ×45 en las bridas a la testera, ×50 en el empalme del riel y ×60 pasantes (D-114). Los largos 45 y 50 no figuran en la tabla de ISO 7412: se piden especiales (D-137). Pretensado de 179 kN en uniones con fatiga (D-126).
8. **Restricciones permanentes:** sin ensayos, solo inspección visual; taller sin fresado, sin curvado y sin agujerear macizos; nunca se acepta el barrido de rosca; prohibido excavar; la testera comprada no se modifica.
9. **CAD:** la copia buena es la de `V_Actual` en G:. OneDrive y `C:\ingenieria` no se actualizan solas (D-RG6). Antes de abrir y guardar el puente en una PC hay que instalar la Toolbox maestra (`herramientas/toolbox`, D-CR16); hoy está en DESKTOP-4L9MS8T y LaurusFede. Carro: V8 archivada; la V_Actual del 29 dic lleva la testera propia y los cilindros Rexroth, y necesita 8 archivos de Toolbox que hoy están solo en LaurusFede (`cad-carro-v9/AVANCE.md`).

## 1. Puente: barras, nudos y uniones

- **Estado:** terminado (D-140). 20 memorias a resistencia y fatiga con RISA V23, en `memorias/puente/`: 12 nudos soldados (NS), 7 uniones abulonadas (UA) y las barras. Criterio de fatiga: `memorias/puente/FATIGA-CRITERIOS.md`.
- **Gobierna:** fatiga de la chapa G1 del nudo NS-10 (junto a la unión central), 0,97. Le siguen la G5 de NS-7, 0,88, y la G5 de NS-1, 0,82.
- **Nervios aprobados:** dos BLT-G3 de 60 × 120 × 12,7 por brida lateral a la testera (D-136) y NS7-G6-N en la chapa del refuerzo (D-130). Planos: `planos/nervios/`.
- **Falta:**
  1. Chapa G1 (D-134): con la cruz de obra (50×50) la memoria da 0.17 a fatiga con RISA V26 (D-154); el 0.97 anterior venía de V23. FEA hechos con V26, criterio de lectura aprobado: `simulacion/ns2-inferior/RESULTADOS.md` y `simulacion/ns10-superior/RESULTADOS.md`. Los dos nudos verifican a resistencia (mayor uso 0.62 y 0.54). **Abierto a fatiga:** en NS-10 superior la chapa de la cruz horizontal da 0.74 en la memoria y 1.03 en el control ISO; la flexión de las paredes no está verificada. La memoria de NS-2 no verifica el corte en la base de la columna (uso 0.57 en la pared: verifica); revisar lo mismo en los demás nudos con diagonales a los dos lados. Qué uniones van a FEA: D-152 y `simulacion/UNIONES-FEA.md`.
  2. Pasar los nervios BLT-G3 al CAD. Si cambian sus medidas, se recalcula UA-5.
  3. Confirmar los 44 kN de diseño de las llaves de la unión central (I-UA-LLAVES).
- **Control con IDEA StatiCa (28 dic):** los modelos del 25 dic tenían el cateto cargado como garganta y no valen en soldadura. Rehechos con cordones según D-146: 14 del puente con V24, todos verifican; 22 del carro con V15, 21 verifican (falta el pivote del redler, D-CR19 sin pasar al CAD). **En curso:** el puente con V26; el carro con V16 está pendiente. Tablas: `idea/RESULTADOS-modelos.md`; cordones para los planos: `idea/CORDONES-PUENTE.md`. Faltan los 20 apoyos deslizantes de la cinta, sin detalle definido (D-UC2).

## 2. Fatiga: operación y ciclos

- **Definido (D-125 a D-128):** un ciclo es una ida y vuelta del carro. 1,05 × 10⁵ ciclos con el rango total; 1,2 × 10⁶ donde el rango de la pasada pasa de 0,25 del total. Se usan las 7 posiciones del carro y sus simétricas. Vida: 5 años.
- **Horas corregidas:** carro 2 856 h y 862 km. Las memorias de rueda–riel ya las usan: carro 2 856 h (clase T4) y puente 10 429 h (clase T6).
- **Falta:** actualizar esas horas en la próxima emisión de las memorias de traslación. Supuesto abierto: S-063, recorrido del simulador.

## 3. Testera y traslación del puente

- **Definido:** testera comercial de 80 t; 4 ruedas SAE 1045 con banda Ø250; 4 motores TEM de 7,5 HP con caja 1:30, variador y encoder, sin freno mecánico (D-TR21). Todo comprado. El puente avanza mientras el redler excava (D-TR22).
- **Rueda sobre el riel A75** (`rueda-riel-puente/rev-7`): carga máxima 0.74; desgaste 0.96 con Rm 570 MPa. Verifica los 5 años (D-TR70).
- **Motores** (`motores-traslacion-puente/rev-3`): par 0.43 y adherencia 0.56.
- **Tope de fin de vía** (`topes-fin-via-puente/rev-3`): 46.6 kN, uso 0.98.
- **Distancia entre ruedas:** 2594 mm, como el CAD (D-TR67). Ya está así en la V26.
- **Garra antivuelco:** eliminada (D-TR68).
- **Falta:** confirmar el modelo del reductor con la foto de la chapa (S-M05).

## 4. Vía del puente (piso)

- **Definido:** riel A75 apoyado sobre la tosca, sin excavar.
- **Vía** (`via-puente/rev-7`): con durmiente cada 350 mm, tosca 0.91 y riel 0.87; cada 300 mm, 0.82 y 0.84. El empuje lateral sobre el durmiente queda fuera de la memoria.
- **Falta:** cotizar y elegir el durmiente (`cotizar-traslacion.md`).

## 5. Riel, ruedas y motores del carro (sobre el puente)

- **Riel:** barra maciza □2¼″ SAE 1045 sobre el HEB 120. El riel ASCE con clip quedó descartado (D-TR64).
- **Desactualizadas (Fede, 29 dic):** las memorias de garra, motores y rueda–riel del carro no corresponden a la testera propia; hay que rehacerlas, junto con la del tope de fin de carrera. Hay un aviso en la carpeta de PDF de `10.04-Carro Redler`, que se saca al rehacerlas.
- **Rueda Demag DRS 200** (`rueda-riel-carro/rev-5`): carga 0.57 y desgaste 0.68. Alternativa FORVIS: 0.45 y 0.53. **Las ruedas Demag salen del diseño (D-RG7).** Desde el 28 dic la testera se diseña completa en el departamento (D-CR24): cabezal integrado, rueda Ø200, chaveta (D-CR25). Memoria `memorias/testera-carro/rev-0/`, **el PDF tiene errores, se rehace**. Montaje del motor: B descartada (D-CR27); propuesta vigente, F2T3 de eje hueco con brida y 4 bujes de goma, y conjunto de rueda que entra armado por abajo (`handoffs/2026-12-28_testera-carro-brida-y-bujes.md`). Espera el visto bueno de Fede.
- **Sujeción de la barra** (`sujecion-barra-carro/rev-0`): tope-grapa con 3 M12, uso 0.75. Topes ⅝″ (`topes-barra-rodadura/rev-2`): 0.49.
- **Tope de fin de carrera** (`tope-fin-carro/rev-0`): 0.78. **Garra antivuelco** (`garra-carro/rev-0`): 0.59.
- **Motores** (`potencia-traslacion-carro/rev-0`): 2 motorreductores Lentax F2T3 de 1,5 kW con freno, los dos en la testera del riel z = +750 (D-TR60). Par 0.80 y adherencia 0.37 (al excavar).
- **Falta:** fijación de la garra a la testera (S-042). Con la testera propia terminada hay que rehacer también la memoria rueda–riel (hoy con rueda Demag), la de motores (hoy con F2T3; Fede sigue con el KL2) y la posición de la rueda en el tope de fin de carrera. La barra la agujerea el taller (S-SB01, cerrado).

## 6. Carro del redler y contrapeso

- **Revisión del V8, Pistones (28 dic):** 0 choques entre piezas propias; no liberado para fabricar. Pivote: travesaño aceptado (D-CR31); con espesores optimizados verifica a resistencia (0.80) y fatiga (0.81) con la peor de RISA V18 y V27; largueros 0.85 dentro del puente (V27). Las puntas del travesaño llevan una placa de 75×60×9.53 contra el larguero (0.79, con el filete del tubo en 5 mm; sin ella la pared da 1.30). G6 en 9.53 da 0.84 con tapa en la punta delantera de los dos largueros. Bridas, bases y fondo del canasto se afinan. Pasó la revisión independiente y un segundo control (29 dic). **Para cerrar:** cilindro (propuesto Rexroth CDT3 80/36/200, `carro/cilindro_rexroth.py`; define EN7, EN11, EN13 y la traba), corrida de RISA con la traba separada del cilindro (propuesta), testera nueva aprobada por Fede (PR 71), memoria, IDEA StatiCa y CAD de Fede. Los tubos 80×80 quedan en 6.35 (D-CR32) y los 50×50 son de 4.75, no de 3.2 (D-CR33): RISA V18 (`carro/v18_desde_v17.py`) corrida rígida y articulada; pivote, travesaño y placas usan la envolvente de las dos. El puente ya se corrió con este carro: V27, 14 modelos (PR 75). La testera y los motores nuevos no están en ese modelo. G6, traba, rodillos y esperar el plano del cilindro: aceptados. Detalle: `handoffs/2026-12-28_revision-carro-pistones-v8.md`.
- **CAD vigente: versión nueva (será V9 al archivarla)**, solo Pistones, en `10.04-Carro Redler\V_Actual` (29 dic): testera propia, cilindros Rexroth CDT3 MP1 80/36 carrera 100 como mecanismo con topes entre 539 y 639 mm, bridas BR1-G de 12.7, travesaño entre pivotes, tubos 50×50 de 4.75. La anterior quedó en `V8`, con Pistones y Tensores. Detalle y pendientes: `cad-carro-v9/AVANCE.md`. Árbol: `carro/ARBOL-CAD.md`.
- **Piezas compradas del carro, STEP de origen en G: (30 dic):** las 7 piezas ya no citan `C:\ingenieria`; carro y puente con 0 errores. Ver `handoffs/2026-12-30_piezas-compradas-STEP-de-origen-en-G.md`.
- **Testera del carro, 8 bulones por tapa, retenes dados vuelta, camisas y O-rings (D-CR54 a D-CR56), en G: (30 dic):** carro con 1368 componentes, 0 errores, 9528.56 kg. STEP a 539 y 639 rehechos. El Scrapper completo se revisó: no marca errores. Ver `handoffs/2026-12-30_testera-8-bulones-retenes-camisas-orings-en-G.md`.
- **Testera del carro, rodamientos sujetos (D-CR52), en G: (29 dic, noche):** ejes EJ1 y EJ2, casquillo CQ2, arandela AR1 y tapas TP1 y TP2; TP3 ya no va. Carro con 1324 componentes, 0 errores, 9527.02 kg. El 30 dic se sumaron el chaflán de 10 × 10 de los nervios TT35 y el M16 × 50 en la Toolbox maestra. STEP a 539 y 639 rehechos. Ver `handoffs/2026-12-30_testera-rodamientos-sujetos-en-G.md`.
- **Testera en G: (29 dic):** chavetas CH1 22×14×60 y CH2 14×9×107 con chaflán, ejes, rueda y tapa TT18 sin los 2 M10; carro con 1188 componentes, 0 errores. STEP a 539 y 639 rehechos. Ver `handoffs/2026-12-29_puente-y-testera-en-G.md` y `handoffs/2026-12-29_puente-ns7-en-G.md` y `handoffs/2026-12-29_chaflan-10x10-seeger-y-m20.md`.
- **Uniones del carro (28 dic, en G:):** 29 chapas atadas a croquis maestros, esquinas vivas donde hay cordón y N3 hacia adentro en los dos laterales. El redler queda como mecanismo con topes, solo con «Pistones» y «Tensores»; el puente usa «Pistones». Los STEP del conjunto y de 5 nudos se rehicieron el 28 dic. Tabla, controles y pendientes: `cad-uniones-carro/APLICACION.md` y `MECANISMO.md`.
- **Recorrido del redler (28 dic):** en «Pistones» frena al arrastrar en 520 y 723 mm entre ojos del cilindro (25,54° a 35,62°); en «Tensores», de 26,94° a 31,67°. La tolva de descarga bajó 40 mm y apoya en los largueros, como en V7. Detalle: `cad-uniones-carro/MECANISMO.md` y `cad-limites-carro/LEEME.md`.
- **Cálculo** (RISA V15, solo Pistones): 21 memorias en `memorias/carro/salida/` (nudos NC, bridas UC y barras).
- **No apto para fabricar. Con las piezas del CAD no verifican:**

| Pieza | Uso hoy | Propuesta recomendada | Uso |
|---|---|---|---|
| Pivote del redler: placas EN2 y EN1 (NC-14) | 5,43 y 2,79 | EN1 y EN2 de 25,4 mm F-36 y pasador Ø50 soldado a EN2 (D-CR19) | 0,96 |
| Cartela G6, fatiga (NC-12) | 1,01 | Espesor 9,53 mm (D-CR20) | 0,46 |

- **Falta:**
  1. Decidir las propuestas y pasarlas al CAD, junto con las soldaduras, que el CAD no trae (catetos en S-CR20).
  2. Definir el material del pasador Ø50 (S-CR24) y el diámetro del pasador del pistón (S-CR25).
  3. Elegir el modelo de cilindro: la opción es cilindros (D-CR35), los tensores quedan descartados por ahora.
  4. Pasar al fabricante del redler las fuerzas del pivote sobre su chapa: hasta 78 kN de tracción y 68 kN de corte por bulón, sin verificar.
  5. Planos del canasto del contrapeso y memoria de la testera del carro.
- **Cilindros de regulación** (`regulacion-punta-cilindros/rev-0`): memoria hecha; falta la revisión independiente.

## 7. Unión cinta–puente

- **Definido:** 22 apoyos, 2 fijos en el extremo H (M306 y M308) y 20 deslizantes. La cinta va plana sobre el puente (D-RG4).
- **Deslizantes (D-UC3, 28 dic):** clip soldable VA 105/36/13, asiento de 12.7 mm sin agujero y poste de 190.95. Plano de cambios: `memorias/union-cinta-puente/clip-va105/plano-clip.pdf`.
- **CAD en G: (29 dic):** el puente ya lleva los 20 clips, los asientos y postes nuevos los 8 nervios de la brida BLT y las 4 planchuelas NS7-G6-N de las chapas G6 (D-130), los dos últimos con chaflán 10×10 (D-158); 14177 componentes, 0 errores. Quedan los choques con 3 soportes de retorno y los 4 agujeros Ø22 de la UPN 140. Ver `handoffs/2026-12-29_puente-y-testera-en-G.md`.
- **Memoria:** Rev. 8 (`union-cinta-puente/rev-8`), cargas RISA V26. AISC 360-22 en resistencia y en fatiga (apéndice 3), ISO 5049-1 de control (D-UC6). Verifica: resistencia 0.87 (fijo) y 0.61 (deslizante); fatiga 0.24 (fijo) y 0.71 (tapa del clip en M646 y M647).
- **Se puede cortar:** asientos y postes. Los clips se sueldan con la ficha como base (D-UC4), sin muestra.
- **CAD:** los 20 deslizantes con clip ya están en G:, dibujados con `memorias/union-cinta-puente/clip-va105/PAQUETE-CAD.md`. La CT Móvil no se toca por ahora (D-UC8): lo de la UPN 140 y los soportes de retorno queda pendiente.
- **CAD controlado (29 dic):** los STEP nuevos coinciden con el plano. Llave en la tuerca del M16: entra en +4219; en −2169, lado +x, una placa de la cinta deja 22 mm sobre el bulón y se aprieta con llave de boca, de costado.
- **Falta:** comprar 22 clips (20 más 2 de repuesto); 4 agujeros Ø22 en la UPN 140, solo en los 2 apoyos fijos; correr 3 soportes de retorno de la cinta; IDEA StatiCa del apoyo con clip, a cargo del hilo de IDEA y Code_Aster (el del apoyo fijo ya está recalculado con V26 en el PR 73).

## 8. Cintas (solo CAD)

- 10.07 - CT Móvil y 10.08 - CT Colectora (D-CR23): **en G:** desde el 25 dic, en `10.07 y 10.08 - Cintas\V_Actual`, controladas (`cintas-relevamiento/CINTAS-ORDENADAS.md`). El puente no se tocó: sigue cargando las cintas de Sur Técnica.
- **A definir:** agujeros corridos y faltantes de la CT Móvil, patas de los tramos 6 y 7 y medidas de la bulonería de la CT Colectora.

## 9. Ideas y opciones en pausa

- Puente en 3 tramos: idea conceptual, sin verificar (`ideas/puente-3-tramos/`).
- Antiaflojamiento de bulones: `handoffs/2026-12-10_uniones-antiaflojamiento.md`. Falta el factor de par del lote (S-B01).

## 10. Artefactos

Uno por sistema: Puente recuperador, Traslación y Carro del redler. Links y versiones: `artefactos/INDICE.md`. Reglas para actualizarlos: normas §9.5 y §9.6.
