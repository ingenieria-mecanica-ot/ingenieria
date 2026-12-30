# Memorias y documentos de Nómade

El texto de estos archivos está en el proyecto clásico "Laurus Fede" de claude.ai (ruta `claude/<archivo>`). El paquete completo de cada memoria (tex + figuras + scripts) está en la PC de FEA, `D:\LAURUS\NEXA`. **Pendiente:** subir ese paquete al repo desde Claude Code en esa PC (ver `handoffs/2026-12-08_migracion.md`).

**TODO A VERIFICAR (D-30, 8 dic 2026).** Ninguna memoria está emitida bajo las normas 2.0. Las de V19 son la base de trabajo: se revisan, no se rehacen de cero.

## Última versión de cada memoria (relevado el 9 dic 2026)

El 8 dic a la noche tres sesiones recalcularon en paralelo con V19. Esta tabla es la única lista vigente.

| Sistema | Memoria | Última | Cargas | Dónde está | Resultado que gobierna |
|---|---|---|---|---|---|
| Puente | Puente ISO 5049-1 | Rev. 2 (9 dic) | V19 | `puente-iso5049/rev-2/` | Resistencia en las estaciones de RISA (D-46): máximo 0,69 en el riel HEB (Shigley n = 2,18 ≥ 1,5); factores explícitos (ν una vez). Sin emitir. |
| Puente | Puente ISO 5049-1 | Rev. 1 (8 dic) | V19 | `puente-iso5049/rev-1/` | Reemplazada por la Rev. 2 |
| Puente | Fatiga de barras | Rev. 9 (9 dic) | V19 | `fatiga-barras/rev-9/` | Estaciones de RISA (D-46, D-48): todo verifica, riel HEB 0,93 (344, K3), igual que la Rev. 8. Sin emitir: extremos de R-ALA y R-AL sin estación de RISA, rozamiento caso II pendiente. |
| Puente | Fatiga de barras | Rev. 8 (8 dic) | V19 | `fatiga-barras/rev-8/` | Reemplazada por la Rev. 9 (no veía el pico bajo la rueda) |
| Puente | Fatiga (duplicada, otra sesión) | Rev. 3 (8 dic) | V19 | Proyecto clásico, `claude/memoria-fatiga-rev3.tex` | Riel HEB 0,89: reemplazada por la Rev. 9 (causa de la diferencia sin determinar: falta el archivo) |
| Puente | Fatiga de barras | Rev. 9 (9 dic, en pausa, sin revisión independiente) | V19 | `fatiga-barras/rev-9-desde-cero/` | Clase C (7,28e5). K3: riel HEB 0,93. Extremos a escuadra R-ALA/cartelas K4: 1,48 → arreglo R > 50 mm: 0,93 |
| Puente | Fatiga de uniones soldadas | Rev. 7 (1 dic) | Corridas del 30 nov (= V19) | `uniones-v19/` | — |
| Unión central | Junta del larguero inferior | Rev. 5 (8 dic) | V19 | `uniones-v19/` (tex, figuras y PDF; sin scripts) | Chapa 80 %, deslizamiento 42 % |
| Unión central | Llaves de las columnas (dos memorias) | Rev. 1 (8 dic) | V19 | `uniones-v19/` | ≤ 15 % y ≤ 11 % |
| Unión central | Empalme del riel | Rev. 1 (8 dic) | V19 | `uniones-v19/` | Aplastamiento 98 %; **la cota sin contacto entre rieles da 107 %, no verifica** |
| Bridas a la testera | Lateral, superior y de refuerzo | Rev. 1 (8 dic) | V19 | `uniones-v19/` | 20 %, 12 % y 16 %; rosca 58 % |
| Nudos | Nudos soldados | Rev. 6 (8 dic) | V19 | `uniones-v19/` | Cordones 68 % (ISO), 67 % (CIRSOC), 66 % (Shigley). Los chequeos por CIDECT quedan fuera (D-29) |
| Nudos | Criterios de uniones abulonadas | Rev. 0 (7 dic) | — | `uniones-v19/` | — |
| Nudos | Verificación de nudos en IDEA | Rev. 3 (25 nov) | Anteriores | `uniones-v19/` | Soldaduras ≤ 80,5 % |
| Cinta–puente | Unión cinta–puente | **Rev. 8 (29 dic)** | V26 | `union-cinta-puente/rev-8/` | 2 fijos y 20 deslizantes con clip VA 105/36/13. AISC 360-22: resistencia 0.87, fatiga 0.71; ISO 5049-1 de control |
| Traslación | Vía del puente | Rev. 1 (28 dic) | V26 | `via-puente/rev-7/` | Durmiente cada 350 mm: tosca 0.91 (límite 80 %), riel A75 0.87 (límite 70 %). Cada 300: 0.82 y 0.84. Sin levantamiento. Reemplaza `rev-6` |
| Testera y traslación | Rueda–riel del puente | Rev. 5 (9 dic) | V19 | `rueda-riel-puente/rev-5/` | Desgaste 97 % sin ν en T5 (con ν 145 %, no corresponde; servicio 96 %). Sección de factores. Reemplaza a la Rev. 4 |
| Testera y traslación | Motores de traslación del puente | Rev. 0 (9 dic) | V19 | `motores-traslacion-puente/rev-0/` | Par 32–58 % (η 0,9–0,5), η mínimo 0,29; adherencia 60 % (FEM μ 0,20); 24,9 m/min |
| `rueda-riel-puente/rev-6/` | 2026-12-11 | Rueda–riel del puente con RISA V19_V2 (contrapeso 35 kN): desgaste 93 %, carga máxima 75 % | A verificar |
| `motores-traslacion-puente/rev-1/` | 2026-12-11 | Motores de traslación del puente con V19_V2 | A verificar |
| `rueda-riel-puente/rev-7/` | 2026-12-28 | Rueda–riel del puente con V26: carga máxima 0.74; desgaste 0.96 con SAE 1045 de Rm 570 | Vigente (D-TR70) |
| `topes-fin-via-puente/rev-1/` | 2026-12-14 | Tope de fin de vía: F = μΣP 63,2 kN (una testera), M20×110 10.9 + ISO 4775, barra con arista en z = 90; máx. 88 % (barra) | A verificar |
| `topes-fin-via-puente/rev-2/` | 2026-12-14 | Tope de fin de vía, concepto A (D-TR13): F = 0,25·P_riel 44,2 kN, barra y placa base 1½″, postes 400, M20×120 10.9 + ISO 4775; máx. 88 % (placa base en la línea de bulones) | A verificar: 2.ª revisión independiente sin modos que no verifiquen; I-7, I-8 e I-9 aprobadas (D-TR14); falta la revisión de Fede |
| `motores-traslacion-puente/rev-2/` | 2026-12-14 | Motores TEM 5,5 kW a 1440 rpm; adherencia rueda por rueda 61 % (ISO μ 0,25), FEM 76 %; par 32–58 % | A verificar |
| `motores-traslacion-puente/rev-3/` | 2026-12-28 | Potencia del puente con V26: F 15.93 kN; par 0.43 con η 0.7; adherencia 0.56; sin freno, variador + encoder (D-TR21) | Abierto: S-M03 (inercia del rotor) |
| `potencia-traslacion-carro/rev-0/` | 2026-12-28 | **DESACTUALIZADA (29 dic): falta pasar al motorreductor KL2 y a la testera propia.** Potencia del carro con V26: F 5.03 kN; 2 motorreductores con freno en el riel z = +750 (D-TR60), Lentax F2T3 i 44,23, 1.5 kW; par 0.80; adherencia 0.27 y 0.37 al excavar; 7 arreglos comparados | A verificar |
| `rueda-riel-carro/rev-5/` | 2026-12-28 | **DESACTUALIZADA (29 dic): falta pasar a la rueda de la testera propia.** Rueda del carro sobre la barra □2¼″ con V26: Demag GGG70 carga 0.57 y desgaste 0.68 (T4); FORVIS 0.45 y 0.53 | A verificar |
| `sujecion-barra-carro/rev-0/` | 2026-12-28 | Tope-grapa con V26: chapas ½″ + 3 M12 10.9, 3 por media barra; gobierna el barrido de la rosca 0.75; rozamiento 0.68; fatiga del ala del HEB 0.56 | A verificar: S-SB01 |
| `regulacion-punta-cilindros/rev-0/` | 2026-12-21 | Cilindros de regulación de la punta (opción pistón): 2 × Moro 70009 en paralelo, bomba 60133, bloqueo pilotado; gobierna un cilindro con las dos cargas 0,88; traba 0,24/0,58/0,70 | A verificar: revisión independiente, perno del 70009, colisos, diferencia entre lados |
| `carro/salida/NC-01` a `NC-19`, `UC-01` a `UC-03`, `BARRAS` | 2026-12-24 | Carro del redler V8 (Pistones), RISA V15: 17 nudos, 3 bridas y barras, a resistencia y a fatiga. Rev. 0. Con D-CR19 y D-CR20 el uso máximo es 0,92 (pivote, NC-14) | Vigentes |
| `puente/` (12 nudos NS, 7 uniones UA y barras) | 2026-12-24 | Puente, RISA V23, a resistencia y a fatiga. Las uniones UA-1 y UA-3 a UA-7 se reemitieron el 24 dic con la bulonería ISO 7412 | Vigentes |
| `topes-fin-via-puente/rev-0/` | 2026-12-11 | Tope de fin de vía del puente: abulonado al patín del A75, 44,2 kN, uso 66 % | A verificar |
| Riel del carro | Topes laterales □⅝″ de la barra | Rev. 3 (28 dic) | V26 | `topes-barra-rodadura/rev-2/` | Doble bisel, cada 1000 mm; gobierna la fatiga del ala en el pie, 0.49 (K4) |
| Puente | Garra antivuelco del puente | Rev. 0 (21 dic) | V19_Roz | `garra-puente/rev-0/` | **Descartada (D-TR68):** el puente no lleva garras. Queda como antecedente |
| Carro | Rueda, eje y rodamientos de la testera | Rev. 2 (30 dic) | V28 y V20 | `testera-carro/rev-1/memoria-1/` | Máx. 0.79, extractor M10 de la rueda. Contacto rueda–riel: ver `rueda-riel-carro` |
| Carro | Cajón de la testera y sus cordones | Rev. 2 (30 dic) | V28 y V20 | `testera-carro/rev-1/memoria-2/` | Máx. 0.79, rincón R25 de la pared |
| Carro | Soporte del motorreductor KL2 | Rev. 2 (30 dic) | V28 y V20 | `testera-carro/rev-1/memoria-3/` | Máx. 0.76, chapa entre las patas y los nervios. Abiertos: S-CR70, momento sobre el eje hueco del KL2, y S-CR71, regla de fatiga de los bulones de las patas (0.49 por Shigley, 1.02 por AISC literal): no habilita a fabricar hasta definirla |
| Carro | Garra antivuelco del carro, a 990 del centro | Rev. 1 (30 dic) | V28 y V20 | `testera-carro/rev-1/memoria-4/` | Máx. 0.79, alma del riel HEB 120. Reemplaza a `garra-carro/rev-0/` |
| Carro | Garra antivuelco del carro, diseño anterior | Rev. 1 (28 dic), reemplazada | V26 | `garra-carro/rev-0/` | PL ½″, patín 150 (D-TR63); tiro 4.7 kN; 0.59. Abierto: S-042 y fijación a la testera |
| Riel del carro | Rueda–riel del carro | Rev. 4 (9 dic) | V19 | `rueda-riel-carro/rev-4/` | Desgaste 88 % sin ν en T7 (con ν 131 %, no corresponde; servicio 86 %). Empuje de la pestaña 1,43 kN. Reemplaza a la Rev. 3 |
| Carro | Carro | Rev. 4 (26 nov) | Anteriores | Proyecto clásico, `claude/memoria-carro-rev4.tex` | Con V19 la garra sube 22 % (46 kN) |
| Carro | Motorreductor del carro | Rev. 0 (27 nov) | Anteriores | Chat «Diseño de testera y traslación» | — |
| Contrapeso | Contrapeso: uniones | Rev. 0 (27 nov) | Anteriores | Chat «Contrapeso para redler» | — |
| Carro–redler | Uniones carro–redler | Rev. 0 (7 dic) | Modelo del carro solo | Proyecto clásico, `claude/memoria-uniones-carro-redler-rev0.tex` | 72 % |
| Carro–redler | Especificación de interfaz | Rev. C (24 nov) | — | Chat «Contrapeso para redler» | — |

| Traslación | Tope de fin de vía del puente | Rev. 1 (28 dic) | V26 | `topes-fin-via-puente/rev-3/` | F 46.6 kN; 0.98 (largo del bulón); tacos 3″ a 140–200 sobre el riel (D-TR59). Abierto: S-053 |
| Traslación | Riel ASCE 50/55/60 con clip soldable en el carro | Rev. 0 (22 dic) | V22 | `riel-asce-carro/rev-0/` | La rueda verifica; la fijación no: 1,56 a fatiga bajo el clip (D-TR64) |
| Traslación | Tope de fin de carrera del carro (chapa ¾″, cartela central, taco de poliuretano) | Rev. 1 (28 dic) | V26 | `tope-fin-carro/rev-0/` | 0.78 (ala del HEB); control ISO 0.93 (D-TR62, D-TR69) |

Sin memoria: sujeción vertical del riel del carro (grapa), testera del carro, canasto del contrapeso soldado. Planos emitidos en chats: testera del carro y canasto Rev. 1 (2 dic, «Contrapeso para redler»); riel del carro VC-03 a VC-05 Rev. 3 (2 dic, «Diseño de testera y traslación»).

Las memorias de `uniones-v19/` compilan (controlado el 9 dic); sus scripts de cálculo no vinieron en el paquete.

Cargas V19 ya procesadas por unión: `_cargas-v19/uniones_datos.json` (junta central: 319 kN de tracción en el larguero y 319 kN de compresión en el riel).

## Memorias de cálculo (.tex)

| Archivo | Fecha | Tema | Revisión |
|---|---|---|---|
| `memoria-uniones-carro-redler-rev0.tex` | 2026-12-07 | Uniones carro–redler J1/J2 | Rev. 0 |
| `especificacion-interfaz-carro-redler-revA.tex` | 2026-11-24 | Especificación de interfaz carro–redler (doc interno) | Rev. A |
| `memoria-via-puente-costos-rev5.tex` | 2026-12-02 | Vía del puente: apoyo, dimensiones y costos (D1 recomendado) | Rev. 5 (vigente; Rev. 1–4 en el proyecto clásico) |
| `memoria-via-integrada-colectora-rev0.tex` | 2026-12-02 | Vía integrada a la colectora (descartada en Rev. 5) | Rev. 0 |
| `memoria-topes-barra-rodadura-rev0.tex` | 2026-12-02 | Topes de la barra de rodadura del carro | Rev. 0 |
| `memoria-vias-detalle-rev1.tex` | 2026-11-25 | Vías: detalle | Rev. 1 (Rev. 0 también) |
| `memoria-carro-rev4.tex` | 2026-11-26 | Carro del redler | Rev. 4 |
| `memoria-carro-macizo-rev3.tex` | 2026-11-26 | Carro: riel macizo | Rev. 3 |
| `memoria-rieles-uniones-rev2.tex` | 2026-11-26 | Rieles y uniones | Rev. 2 |
| `memoria-puente-iso5049-rev0.tex` | 2026-11-25 | Puente completo según ISO 5049-1 | Rev. 0 |
| `memoria-verificacion-nudos-rev3.tex` | 2026-11-25 | Verificación de nudos | Rev. 3 |
| `memoria-nudos-rev3.tex` | 2026-11-17 | Nudos soldados | Rev. 3 (estado Rev. 5 en estado-memorias-uniones) |
| `memoria-fatiga-rev2.tex` | 2026-11-25 | Fatiga del puente | Rev. 2 |
| `memoria-sintonia-fatiga.tex` | 2026-11-08 | Sintonía de fatiga | — |
| `memoria-rigidez-union-central-rev1.tex` | 2026-11-24 | Rigidez de la unión central | Rev. 1 |
| `memoria-union-central-rev13.tex` | 2026-11-18 | Unión central del puente V18 (STEP 18/11) | Rev. 13 |
| `memoria-union-central-fem-rev0.tex` | 2026-11-17 | Unión central: FEM | Rev. 0 |
| `memoria-uniones-testera-rev0.tex` | 2026-11-18 | Uniones a la testera | Rev. 0 |
| `memoria-uniones-v18-rev0.tex` | 2026-11-18 | Uniones V18 | Rev. 0 |
| `memoria-bridas-rev0.tex` | 2026-11-16 | Bridas | Rev. 0 |
| `memoria-u6-bsr-rev5.tex` | 2026-11-15 | Unión U6 BSR | Rev. 5 |
| `memoria-traslacion-puente.tex` | 2026-11-12 | Traslación del puente (motores) | — |
| `memoria-puente-perfiles-nuevos.tex` | 2026-11-12 | Puente con perfiles nuevos | — |
| `memoria-peor-caso-testera.tex` | 2026-11-10 | Peor caso de la testera | — |
| `memoria-revision-normativa.tex` | 2026-11-08 | Revisión normativa | — |
| `memoria-testeras-comerciales.tex` | 2026-11-07 | Testeras comerciales | — |
| `memoria-testera-puente-redler.tex` | 2026-11-06 | Testera del puente redler (formato base de las memorias) | — |
| `formulario-reticuladas.tex` | 2026-11-06 | Formulario de reticuladas | — |
| `guia-reticulados-espaciales.tex` | 2026-11-05 | Guía de reticulados espaciales | — |

## Notas y métodos (.md)

| Archivo | Fecha | Tema | Nota |
|---|---|---|---|
| `estado-memorias-uniones.md` | 2026-12-07 | Estado de las memorias de uniones | copiado en memoria-inicial/ |
| `resumen-ejecutivo-puente-arena.md` | 2026-12-03 | Resumen para Dirección | copiado en memoria-inicial/ |
| `testera-carro-drs.md` | 2026-11-24 | Testera del carro con DRS |  |
| `carro-redler-contrapeso.md` | 2026-11-24 | Contrapeso del carro |  |
| `union-central-superior.md` | 2026-11-23 | Unión central superior |  |
| `union-central-llave-pasante.md` | 2026-11-16 | Unión central: llave pasante |  |
| `procedimiento-ranura-larguero.md` | 2026-11-17 | Procedimiento de ranura del larguero (taller) |  |
| `material-placas-sae1010.md` | 2026-11-17 | Material de placas SAE 1010 | superado por D-038 |
| `blt-conceptos.md` | 2026-11-18 | Brida lateral BLT: conceptos |  |
| `cargas-uniones-ml.md` | 2026-11-15 | Cargas de uniones (MovingLoads) | superado: cargas V19 |
| `plan-uniones-v18.md` | 2026-11-15 | Plan de uniones V18 |  |
| `metodo-fem-uniones.md` | 2026-11-14 | Método FEM de uniones |  |
| `metodo-uniones-gussets.md` | 2026-11-03 | Método de uniones con gussets |  |
| `metodo-verificacion-reclamador.md` | 2026-10-30 | Método de verificación del reclamador |  |
| `plan-risa-idea-claude-code.md` | 2026-11-20 | Plan RISA → IDEA con Claude Code |  |

## Bibliografía adjunta al proyecto clásico

Va a Drive `02 - Bibliografía Técnica`, no al repo: ISO 5049-1, IRAM-IAS U500-503-2012, AISC 360-22, CIRSOC 301-18, CIRSOC 304, Kulak (2.ª ed.), CIDECT 3 y 8.
