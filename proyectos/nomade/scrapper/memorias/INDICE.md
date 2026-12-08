# Memorias y documentos de Nómade

El texto de estos archivos está en el proyecto clásico "Laurus Fede" de claude.ai (ruta `claude/<archivo>`). El paquete completo de cada memoria (tex + figuras + scripts) está en la PC de FEA, `D:\LAURUS\NEXA`. **Pendiente:** subir ese paquete al repo desde Claude Code en esa PC (ver `handoffs/2026-12-08_migracion.md`).

## Recalculadas con RISA V19 (8 dic 2026) — vigentes

Paquete completo (tex, PDF, scripts) en cada carpeta. Cargas: `_cargas-v19/` (lectura de las 14 corridas de Drive `03 - Datos RISA`).

| Carpeta | Tema | Rev. | Resultado que gobierna |
|---|---|---|---|
| `puente-iso5049/rev-1/` | Puente completo, ISO 5049-1 §5.3 + estabilidad CIRSOC 301 | 1 | 87 % (HEB, estabilidad) |
| `fatiga-barras/rev-8/` | Fatiga de barras, clase C K3 | 8 | 0,93 (HEB M431) |
| `union-cinta-puente/rev-2/` | Apoyos de la cinta | 2 | estática 79 %, fatiga 0,95 |
| `via-puente/rev-6/` | Vía D1/D2 | 6 | D1: riel 74 %, tosca 71 % |
| `rueda-riel-puente/rev-3/` | Rueda Ø300 / A75, FEM 2.131 | 3 | **desgaste 112 % con T8: no verifica** |
| `topes-barra-rodadura/rev-1/` | Topes de la barra de rodadura | 1 | sin cambio (K4 1,114) |

No recalculadas (fuentes fuera del repo): unión central, bridas, nudos soldados, nudos IDEA, carro, carro–redler. Las de abajo siguen con cargas anteriores a V19.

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
