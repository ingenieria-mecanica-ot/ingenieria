# Handoff — Nómade / Scrapper — Traslación (HILOS §4) — 2026-12-09

**ID:** H-20261209-traslacion · **Rama / PR:** `claude/project-thread-7ox5qx` / ver PR hacia `main` · **Sesión:** hilo «Traslación» del proyecto en claude.ai (nube)

## Objetivo de la sesión
HILOS.md §4: resolver la rueda–riel del puente (112 % con T8), la sujeción vertical del riel del carro, formalizar la rueda–riel del carro con V19, vía (durmiente cada 350 o 300 mm) y topes de fin de vía.

## Estado al cerrar
| Tema | Estado | Detalle |
|---|---|---|
| Rueda–riel del puente | hecho (a verificar) | M-rueda-riel-puente-Rev4: desgaste 97 % en T5 (3322 h), carga máxima 78 %. Ø250 verifica hasta 6300 h. Depende de S-036 |
| Rueda–riel del carro | hecho (a verificar) | M-rueda-riel-carro-Rev3: desgaste 90 % en T6 a 25 m/min. **Por debajo de 24,6 m/min pasa a T7 y da 100,2 %: no verifica** con pL de la barra (interpretación 15). Depende de S-037 |
| Sujeción vertical del riel del carro (grapa) | en espera | Fede eligió «Esperar» sobre agujerear o no la barra. Carga de diseño ya calculada: max(2 × peso de la barra ≈ 0,5 kN/m, 1,43 kN por rueda) (D-42) |
| Vía | decidido sin elegir | Límite de la tosca 80 % (D-41): D1 y D2 verifican; elegir por costo. Sin recálculo (la Rev. 6 sigue) |
| Topes y paragolpes de fin de vía | en curso, sin memoria | Base: ISO 5049-1 §3.3.7 (< 0,5 m/s sin efecto de paragolpes; la máquina anda a 0,42 m/s). Carga propuesta: rueda bloqueada / motor, ≈ 27 kN para el puente sin mayorar (III-4c/d: 32,7 kN de Z total). FEM §2-2.3.7: sin efecto de paragolpes debajo de 0,7 m/s. Sin CAD de topes. En V19 las BLC 16, 19 y 31 (inercia de frenado contra tope) no entran en ninguna combinación |

## Decisiones del responsable
| ID | Decisión | Motivo | Reemplaza |
|---|---|---|---|
| D-38 | 2 movimientos del puente por barrida (adelante y atrás); el carro va en U | Definición de «entrada a la pila» (Fede, 9/12) | La cuenta de 1,3e7 entradas de S-026 |
| D-39 | Rueda Ø300 exterior, banda Ø250; FEM con la banda | Fede, 9/12; coincide con el STEP | D = 300 de las Rev. 2 y 3 |
| D-40 | Velocidad para C1: a conveniencia, 25 m/min | Fede, 9/12 | — |
| D-41 | Límite de la tosca 80 % | Fede, 9/12 | 70 % |
| D-42 | Retención vertical: 2 × peso de la barra salvo que el carro pueda levantarla; agujerear la barra a definir | Fede, 9/12 | — |

## Supuestos
| ID | Dato | Valor | Estado |
|---|---|---|---|
| S-028 | Clase T del puente | T8 | cerrado (pasa a S-036) |
| S-036 | Horas de traslación del puente | 3322 h (T5) | nuevo, a definir |
| S-037 | Velocidad y horas del carro | 25 m/min, 12 302 h (T6) | nuevo, a definir |
| S-038 | Riel A75 l y r | 75 / 8 mm | nuevo, a verificar |
| S-039 | Rm rueda DRS 200 | 700 MPa (GGG 70) | nuevo, a verificar |
| S-040 | Rm barra 1045 | 570 MPa | nuevo, a verificar |
| S-041 | Radio de canto de la barra | 3 mm | nuevo, a verificar |
| S-023, S-024, S-026, S-029, S-033 | — | — | siguen abiertos; ahora también los usan estas memorias |

**Nota para el hilo de fatiga:** S-026 dice «1,3e7 entradas a la pila». Con D-38 son 2 movimientos por barrida, ≈ 1,04e6 en la vida. No toqué esa fila porque la rama de fatiga la está editando; ya se le avisó a ese hilo.

## Entregables y archivos tocados
| Qué | Ruta | Versión |
|---|---|---|
| Memoria rueda–riel del puente | `memorias/rueda-riel-puente/rev-4/` (`reacciones_v19.py`, `fem_rueda.py`, `calc.py`, PDF) | M-rueda-riel-puente-Rev4 |
| Memoria rueda–riel del carro | `memorias/rueda-riel-carro/rev-3/` (`cargas_carro_v19.py`, `calc.py`, PDF) | M-rueda-riel-carro-Rev3 |
| Registro | `ESTADO.md` §3, §7, §8, §9; `DECISIONES.md`; `supuestos.csv`; `INTERPRETACIONES-PENDIENTES.md` §F; `memorias/INDICE.md` | — |

Revisión independiente (agente que no participó, 9/12) hecha sobre las dos memorias; observaciones incorporadas: rampa en las horas del carro, velocidad del carro como supuesto, Pmin = 0 en ruedas despegadas, tiro en caso III, texto de la pestaña y sensibilidad a μ, sensibilidad a la correspondencia de casos FEM–RISA, supuestos del proyecto en las tablas.

## Datos de entrada usados
| Dato | Archivo | Fecha del archivo |
|---|---|---|
| Cargas | `datos-risa/V19/*.txt.xz` (14 corridas; copia del Drive «03 - Datos RISA») | 30 nov 2026 |
| Geometría | `cad/10.03 - Scrapper.STEP.xz` («TS80 - Rueda», «Riel 2.25in», HEB) | 7 dic 2026 |
| FEM 2.131/2.132 (1997) | Drive «02 - Bibliografía Técnica», .md id 1er-5QeUAcZbesp5CVLVyFf2FVvOkAHkz (§4-2.4 en págs. PDF 173–178) | leída el 9 dic |
| ISO 5049-1:1994 | Drive, .md id 1dfF6H_xVGbXl-kW-fygY38sGcO9CVYal (§3.3.4, §3.3.7) | leída el 9 dic |
| Catálogo Demag 20872244 | web (texto; figuras no) | leído el 9 dic |

## Para el hilo Antivuelco (HILOS §8)
1. Cargas de rueda del carro por combinación: `memorias/rueda-riel-carro/rev-3/cargas_carro_v19.json` (vínculos M508–M511, extremos I y J en ejes locales; dividir por ν). Ejes: y local = X global (a lo largo del riel), z local = Z global (transversal); axil positivo = compresión = carga de rueda.
2. Despegue de ruedas, sin ν: contrapeso 27,5 → ruedas del lado z = −750 hasta −2,8 kN (caso I) y −4,5 kN (caso II, M509). Caso III (LC 55, punta del redler apoyada): ruedas A y D (z = +750) −30,2 kN (27,5) y −33,1 kN (40). Ese tiro va a la garra bajo el ala del HEB 120.
3. El modelo tiene los vínculos rígidos a tracción (D-32): supone garra sin juego en la posición de la rueda. Con juego, el reparto cambia y no está evaluado.
4. Empuje de la pestaña sobre la barra: hasta 1,43 kN (μ = 0,25, contrapeso 27,5); negativo con 40.
5. Puente: III-4c/d (rueda bloqueada) da 32,7 kN de Z total; garra del puente contra el A75 sin diseñar.

## Pendientes y próximos pasos
1. Velocidad real del carro (S-037) y decisión sobre la interpretación 15 (pL de rueda o barra): definen si la rueda del carro verifica.
2. Carrera de cada movimiento del puente (S-036).
3. Grapa del riel del carro: decidir agujerear o no (D-42) y hacer la memoria.
4. Topes y paragolpes de fin de vía: memoria por ISO 5049-1 §3.3.7; falta CAD.
5. Elegir D1 o D2 en la vía por costo.
6. Leer DIN 536-1 (S-038); certificados del 1045 y de las ruedas (S-029, S-039, S-040).
7. Entre ejes de la testera 2300 contra 3000 en RISA (S-023).
8. Interpretaciones 15 a 19 (`INTERPRETACIONES-PENDIENTES.md` §F).

## Preguntas abiertas para el responsable
1. ¿A qué velocidad anda el carro? (si es menos de 24,6 m/min, la rueda del carro pasa a T7).
2. Para pL del carro, ¿rige el material de la rueda o el de la barra?
3. ¿Qué carrera tiene cada movimiento del puente al atacar la pila?

## Primer mensaje sugerido para retomar
> Leé `handoffs/2026-12-09_traslacion.md`. El carro anda a ___ m/min y pL se toma con ___. Rehacé la rueda–riel del carro con eso y seguí con la grapa del riel del carro.

## Skills y herramientas
Usadas: inicio-tarea, lectura-normas (FEM e ISO desde Drive), memoria-calculo (plantilla vía memlib), handoff; agente revisor-independiente; Python (OCP para el STEP, matplotlib), LaTeX. · Correspondían y no se usaron: artefacto-ingenieria (la grapa quedó en espera, no hubo propuesta geométrica); verificacion-uniones (sin unión a verificar todavía). · No disponibles: DIN 536-1 y certificados de material.
