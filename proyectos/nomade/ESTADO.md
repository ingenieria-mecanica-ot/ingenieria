# Estado — Nómade (arena)

**Actualizado:** 2026-12-08 · **Último handoff:** `handoffs/2026-12-08_migracion.md`

Fuentes de este estado: docs del proyecto clásico `claude/estado-memorias-uniones.md` (7 dic, 19:50) y `claude/resumen-ejecutivo-puente-arena.md` (3 dic), copiados en `memoria-inicial/`.

## Resumen del sistema (por cada puente)
| Parte | Estado |
|---|---|
| Puente | Cerrado: 20,5 m de luz, 1,85 m de alto, dos mitades de ≈ 3,3 t abulonadas en el centro |
| Testeras del puente | Definidas (compra decidida, resumen del 3 dic): comerciales de 80 t, 4 ruedas Ø300, 4 × 7,5 HP, caja 1:30 |
| Vía del puente | Riel A75 definido. Base: durmiente corto de hormigón 1080 mm c/350 (opción D1 de la memoria de la vía Rev. 5) recomendado; espera cotización del durmiente a medida |
| Riel del carro | Macizo 2¼″ sobre HEB 120; tiene que ir sujeto (sin agujeros en el ala ni en el macizo); retención en estudio |
| Carro del redler | En diseño de detalle: testeras armadas con Demag DRS 200, contrapeso de hormigón en canasto soldado, garra antivuelco |
| Uniones | Memorias emitidas con cargas viejas: hay que recalcular con RISA V19 |

## En curso
| Tema | Qué falta | Fuente |
|---|---|---|
| Memorias de uniones | Recalcular todas con los datos V19 de Drive › Datos RISA (14 corridas `Scrapper_V19_Integrado_<POS>_<27.5\|40>.txt` + `LC/BLC Integrado CENTRAL.xlsx`). Todo lo entregado usa Batch 7 posiciones + contrapeso 45 kN | estado-memorias-uniones |
| Nudos soldados Rev. 5 | No verifican con cargas viejas: cara del cordón bajo G8 (138 % como placa aislada; par 20,2 kN·m que CIDECT 3 no cubre → CBFEM con V19 o refuerzo I-4) y corte de pared lateral (cruces 50×50 106 %, cruce Pratt 110 %) | estado-memorias-uniones |
| Decisiones de uniones abiertas | P-1, C-1, C-1b, I-2, I-3, I-4, I-5, I-6, I-7, M-1, S-7, S-14 | estado-memorias-uniones |
| Revisión independiente | EI/HI, llaves, BPJ y bridas, cuando estén con V19 | estado-memorias-uniones |
| Unión cinta–puente | Memoria LaTeX por norma (opción R2, fatiga clase B) y después IDEA StatiCa | registro-uniones |
| Uniones carro–redler (J1/J2) | Responder la propuesta R01 del fabricante; regulación de altura mecánica | registro-uniones |
| Vía del puente | Cotización del durmiente a medida (D1 o D2); confirmar rueda a ≥ 1,0 m del extremo del riel (S-006) | memoria-via-puente-costos-rev5 |
| Carro y contrapeso | Detalle final y verificación tal como se construye; peso actualizado del redler | resumen-ejecutivo |
| Topes y secuencia de montaje | Topes definidos: tope apretado al A75 en la vía y macizo ⅝″ en el riel del carro (candidatas a decisión), memoria de topes Rev. 0. Falta la secuencia de montaje/desmontaje mensual | registro, memorias/INDICE |
| Verificación global de puente y carro | Verificaba con las cargas anteriores (resumen del 3 dic); hay que recalcularla con V19, con el riel sujeto (D-036) y el peso actualizado del redler | estado-memorias-uniones, resumen-ejecutivo |

## Bloqueado
| Tema | Qué lo bloquea | Quién lo destraba |
|---|---|---|
| Recalcular memorias con V19 | Los .txt de RISA pesan ~75 MB y el conector de Drive corta en 10 MB | Fede: correr el recálculo en Claude Code en su PC (`D:\LAURUS\NEXA`) o subir un .zip < 10 MB |
| Certificados de material de ruedas y rieles | No se pueden hacer ensayos en obra | Proveedores |

## Cerrado
| Tema | Resultado | Entregable | Fecha |
|---|---|---|---|
| Configuración del puente | Solo testeras sobre riel, sin apoyos intermedios | — | 2026-10-30 |
| Testera del puente | Comercial de 80 t | — | 2026-11-12 |
| Riel de la vía del puente | A75 (DIN 536) | — | 2026-11-26 |
| Uniones abulonadas a la testera | Pieza roscada F-36, resto F-24 (D-038; confirmar con Fede qué piezas roscadas abarca: bases de la testera y chapa interior del empalme E1); M20×60 10.9 en todo el puente; agujeros sin rosca en la testera (D-033) | — | 2026-12-07 |
| Material | Pieza roscada F-36; todo lo demás F-24 | — | 2026-12-07 |

## Dónde están los archivos
- Memorias (.tex): índice en `memorias/INDICE.md`. El texto está en el proyecto clásico "Laurus Fede"; el paquete completo (tex + figuras + scripts) en la PC de FEA, `D:\LAURUS\NEXA`.
- Artefactos: `artefactos/INDICE.md`.
