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
| Cinta–puente | Unión cinta–puente | Rev. 3 (9 dic, borrador: no se emite hasta cerrar el rozamiento del fijo) | V19 | `union-cinta-puente/rev-3/` | Clase C, sin rozamiento, esfuerzos de los postes de RISA: estática 88 % (filete asiento–poste del fijo), fatiga 0,69 (filete asiento–poste del fijo); chapa vertical ½″ en los 22 |
| Vía del puente | Vía del puente | Rev. 6 (8 dic) | V19 | `via-puente/rev-6/` | Durmiente cada 350 mm: tosca 71 %, riel 74 % |
| Testera y traslación | Rueda–riel del puente | Rev. 5 (9 dic) | V19 | `rueda-riel-puente/rev-5/` | Desgaste 97 % sin ν en T5 (con ν 145 %, no corresponde; servicio 96 %). Sección de factores. Reemplaza a la Rev. 4 |
| Testera y traslación | Motores de traslación del puente | Rev. 0 (9 dic) | V19 | `motores-traslacion-puente/rev-0/` | Par 32–58 % (η 0,9–0,5), η mínimo 0,29; adherencia 60 % (FEM μ 0,20); 24,9 m/min |
| `rueda-riel-puente/rev-6/` | 2026-12-11 | Rueda–riel del puente con RISA V19_V2 (contrapeso 35 kN): desgaste 93 %, carga máxima 75 % | A verificar |
| `motores-traslacion-puente/rev-1/` | 2026-12-11 | Motores de traslación del puente con V19_V2 | A verificar |
| `rueda-riel-puente/rev-7/` | 2026-12-14 | Rueda–riel del puente, formato C (Rev. 0), rueda SAE 1045 (decisión interna), clase T6 (10 035 h), 20 m/min, riel grado 880, C1 1,03: carga máxima 0,75, desgaste 0,998 (89 % con Rm > 600) | Abierto: S-033 |
| `topes-fin-via-puente/rev-1/` | 2026-12-14 | Tope de fin de vía: F = μΣP 63,2 kN (una testera), M20×110 10.9 + ISO 4775, barra con arista en z = 90; máx. 88 % (barra) | A verificar |
| `topes-fin-via-puente/rev-3/` | 2026-12-15 | Tope de fin de vía del puente, formato C: V19_Roz, F = 0,25·P_riel 45,4 kN (caso III); ISO §6.3.2 al pie de la letra para bulones, AISC 360-22 resistencias con ISO de control; máx. AISC 0,65, control ISO 0,88 (placa base) | A verificar |
| `topes-fin-via-puente/rev-2/` | 2026-12-14 | Tope de fin de vía, concepto A (D-TR13): F = 0,25·P_riel 44,2 kN, barra y placa base 1½″, postes 400, M20×120 10.9 + ISO 4775; máx. 88 % (placa base en la línea de bulones) | A verificar: 2.ª revisión independiente sin modos que no verifiquen; I-7, I-8 e I-9 aprobadas (D-TR14); falta la revisión de Fede |
| `motores-traslacion-puente/rev-2/` | 2026-12-14 | Motores TEM 5,5 kW a 1440 rpm; adherencia rueda por rueda 61 % (ISO μ 0,25), FEM 76 %; par 32–58 % | A verificar |
| `motores-traslacion-puente/rev-3/` | 2026-12-14 | Potencia del puente, formato C (emitida como Rev. 0): F 16,79 kN (el puente avanza mientras el redler excava; caso I con 0,03·ΣP, I-M6 aprobada D-TR22), 5,6 kW en llanta, 8,0 kW en el eje (η 0,7) de 22 kW; adherencia 0,61; sin freno, variador + encoder (D-TR21) | Abierto solo S-M03 (inercia del rotor, Fabricante) |
| `potencia-traslacion-carro/rev-0/` | 2026-12-14 | Potencia del carro, formato C, carro quieto al excavar (D-TR17): F 4,65 kN; 4 motorreductores con freno, 2 por testera (D-TR20, D-TR21); Lentax F1T3 i 49,64, 0,75 kW 4p 1420 rpm; freno 584 N·m por rueda = 11,8 N·m en el motor; μ 0,144 traslación, 0,153 excavación; giro 5,49 kN por eje; 7 arreglos comparados | Abierto solo S-C07 (freno, caja estática e inercia del rotor, Fabricante) |
| `rueda-riel-carro/rev-5/` | 2026-12-14 | Rueda del carro con V19_V2 y T6 (7207 h): Demag GGG70 75 % (carga 57 %), FORVIS 262 BHN 59 %, control con barra 84 %; empuje de pestaña 0,46 kN; caso III 32 kN a la garra | A verificar: I-6 |
| `sujecion-barra-carro/rev-0/` | 2026-12-14 | Tope-grapa (D-TR24, D-TR26 a D-TR29), formato C: chapas ½″ × 36 × 300 + 3 M12 10.9 pretensados, 3 por media barra de 10 900 (36 bulones por carro), con el giro de traslación y de excavación sumados. Gobierna la fatiga del ala del HEB (detalle 331 K3) 0,84; rozamiento ISO 0,80; N_a 0,21; fatiga del filete K4 0,77; ala 0,51; barrido 0,75. Plano A3 en `plano.py`. Revisión independiente corregida (14 dic).
| `topes-fin-via-puente/rev-0/` | 2026-12-11 | Tope de fin de vía del puente: abulonado al patín del A75, 44,2 kN, uso 66 % | A verificar |
| Riel del carro | Topes de la barra de rodadura | Rev. 2 (15 dic) | V19_Roz | `topes-barra-rodadura/rev-2/` | Doble bisel K 7 mm por lado (mín. 6,5), MIG/MAG plana u horizontal (D-TR38, D-TR39); gobierna la fatiga del ala en el pie, 0,73 (K4); efectos locales del alma del HEB fuera de alcance, a FEA posterior (D-TR40); sin supuestos abiertos (D-TR41) |
| Puente | Garra antivuelco del puente | Rev. 0 (15 dic) | V19_Roz | `garra-puente/rev-0/` | Chapa de 1″ en C sobre la cabeza del A75, colgada de un bulón M20 10.9 paralelo al riel (D-TR43; segunda opción en `garra-puente/alternativas/`). Tiro 9,22 kN (N1, DERECHA, LC 90; D-TR42). Fijación a la testera: placa roscada 1¼″ F-36 soldada al frente, buje y M20×60 (D-TR45). Gobierna la rosca de la placa 0,86; pierna en dos ejes 0,81 (con F_z a lo largo del riel); ligamento sobre la ranura 0,79; bulón 0,48. Revisión independiente hecha y corregida (15 dic). Abierto: aprobar D-TR45, I-G1 e I-G2; S-052, S-053, S-054, S-T06; traba del bulón; control ISO (ν de LC 90); paso por el tope de fin de vía y grampas |
| Carro | Garra antivuelco del carro | Rev. 0 (15 dic) | V19_Roz | `garra-carro/rev-0/` | Tiro 44,8 kN con punta apoyada (ISO §3.3.2, D-TR30); gobierna el ala del HEB, tensión de comparación 0,87 (control ISO); AISC 0,55. Abierto: S-042 (geometría esquemática), fijación a la testera, carga de diseño en decisión, revisión independiente |
| Riel del carro | Rueda–riel del carro | Rev. 4 (9 dic) | V19 | `rueda-riel-carro/rev-4/` | Desgaste 88 % sin ν en T7 (con ν 131 %, no corresponde; servicio 86 %). Empuje de la pestaña 1,43 kN. Reemplaza a la Rev. 3 |
| Carro | Carro | Rev. 4 (26 nov) | Anteriores | Proyecto clásico, `claude/memoria-carro-rev4.tex` | Con V19 la garra sube 22 % (46 kN) |
| Carro | Motorreductor del carro | Rev. 0 (27 nov) | Anteriores | Chat «Diseño de testera y traslación» | — |
| Contrapeso | Contrapeso: uniones | Rev. 0 (27 nov) | Anteriores | Chat «Contrapeso para redler» | — |
| Carro–redler | Uniones carro–redler | Rev. 0 (7 dic) | Modelo del carro solo | Proyecto clásico, `claude/memoria-uniones-carro-redler-rev0.tex` | 72 % |
| Carro–redler | Especificación de interfaz | Rev. C (24 nov) | — | Chat «Contrapeso para redler» | — |

| Traslación | Tope de fin de vía del puente | Rev. 0 (16 dic) | V19_Roz | `topes-fin-via-puente/rev-3/` | 98 % |
| Traslación | Tope de fin de carrera del carro (chapa ¾″ con cartela central sobre el ala, paragolpes) | Rev. 0 (16 dic) | V19_Roz | `tope-fin-carro/rev-0/` | 75 % |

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
