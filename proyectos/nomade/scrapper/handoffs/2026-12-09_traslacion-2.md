# Handoff — Nómade / Scrapper — Traslación (HILOS §4), segunda sesión — 2026-12-09

**Rama:** `claude/project-thread-wpd2ku` (incluye el PR #16 mergeado en la rama) · **Estado:** EN PAUSA por pedido del responsable (9/12, 19 h): se trabaja una cosa a la vez; hoy el foco es la unión puente–cinta.

## Hecho
| Tema | Estado | Detalle |
|---|---|---|
| Revisión del PR #16 | hecha | Cumple D-38 a D-43 y D-46 (cargas de RISA tal cual). Única objeción: dividir por ν es un escalado (D-32); se resolvió mostrando los factores (regla de abajo) y con control sin escalar con las combinaciones de servicio 94–96. Se une a `main` sin conflictos. |
| Rueda–riel del puente | Rev. 5 (a verificar) | 97 % sin ν en T5; con ν 145 % (no corresponde); servicio S1/S3 96 %. Carrera 1 m confirmada (S-036 cerrado). DIN 536-1 leída (S-038 cerrado). Vida 5 años: 1661 h, mismo C2. |
| Rueda–riel del carro | Rev. 4 (a verificar) | 88 % sin ν en T7; con ν 131 %; servicio 86 %. 20 m/min confirmada. |
| Motores de traslación del puente | Rev. 0 (a verificar) | i = 30 × 58/38 = 45,8; 24,9 m/min a 1450 rpm (confirma Ø250). F = 15,6 kN sin ν (caso II). Par 32 % (η 0,9) a 58 % (η 0,5); η mínimo 0,29. Adherencia 60 % de μ 0,20 (FEM 2-2.3.4). |
| Medidas del STEP | hechas | Tubo 120×120×6,35: radio ext. 12,7 → pared plana 94,6 mm. HEB 120: 10 900 mm por mitad. Barra □2¼″: 10 809 mm por mitad, cantos vivos. Testera: entre ejes de rueda 2594 mm (S-023). |

Ninguna de las tres memorias pasó todavía por la revisión independiente de esta sesión.

## Reglas del responsable (9/12) para registrar como decisiones
1. **Factores explícitos:** en todo cálculo se identifica qué factores se usan, por qué y si corresponden; se dice si verifica con el factor aplicado y se muestra el factor final al quitarlos.
2. **Normas del proyecto:** ISO + CIRSOC; AISC solo para pasar los resultados de IDEA a ISO + CIRSOC; Shigley como comparación final. Fijo para siempre en este proyecto.
3. **Propuestas, no preguntas:** todo problema se resuelve con propuestas simples que no rediseñen lo que está en producción. Solo el puente está en producción; carro, testera del carro, contrapeso, antivuelco, topes y grapa están en diseño: se proponen, se calculan, se muestran en artefactos y recién ahí se cierran.
4. Carrera de cada movimiento del puente: 1 m. Velocidad del carro: ≈ 20 m/min. Testera 80 t: caja 1:30 + corona–piñón Z58/Z38 m5.

## Pendiente al retomar (proponer, no preguntar)
1. **Tope de fin de vía (puente):** fuerza de diseño 45 kN por tope (μ 0,25 de ISO §3.3.4 × 180 kN del riel, caso I sin ν); sin efecto de paragolpes (v < 0,5 m/s, ISO §3.3.7). Tiene que frenar la rueda a ≥ 1,0 m del extremo del riel (S-006). Propuesta recomendada: mordaza al alma del A75 con dos cachetes y 4 M20 10.9 pasantes (riel agujereado) y poste que choca con el extremo de la testera (diafragma de 15,9 mm; cara libre de +20 a +436 mm sobre el riel según el STEP). Alternativas: abulonado a los insertos W14 del último durmiente; mordaza al patín en un tramo sin durmiente. Roce de 4 M20 (Fp 154 kN, μ 0,3, 2 caras, νT 1,1): uso ≈ 13 %. Se dejó una tarjeta de decisión; retirada por la pausa.
2. **Tope del carro:** sin datos de los motores del carro (no están definidos). Propuesta: fuerza por adherencia de 2 ruedas, μ 0,25 × 89,5 kN = 22,4 kN (caso I sin ν), tope soldado al extremo del HEB.
3. **Grapa del riel del carro:** la banda de la DRS 200 (65 mm) cubre toda la cara de la barra (57 mm): nada puede apretar desde arriba. Proponer (a) bulón M12 embutido por la barra y el ala del HEB, (b) cordones cortos en los costados entre topes ⅝″. Carga: max(2 × peso de la barra ≈ 0,5 kN/m; 1,43 kN por rueda) (D-42).
4. Artefacto de propuestas (topes y grapa) con 3D HOY/PROPUESTA, después memorias.
5. Revisión independiente de rueda–riel Rev. 5, carro Rev. 4 y motores Rev. 0. PR a `main`.

## Datos de entrada
| Dato | Archivo | Fecha |
|---|---|---|
| Cargas | `datos-risa/V19/*.txt.xz` | 30 nov 2026 |
| Geometría | `cad/10.03 - Scrapper.STEP.xz` | 7 dic 2026 |
| FEM 2.131/2.132 (1997), ISO 5049-1:1994, DIN 536-1:1991 | Drive `02 - Bibliografía Técnica/_markdown_docling/02.01` (.md) | leídas el 9/12 (FEM §2-2.2.5, 2-2.3.4, 2-2.3.7, 2-4.2.1, 2-5, 3-7, 4-1.1, 4-2.4; ISO §3.2.5, 3.3.4, 3.3.7, 5.3, tablas 12 y 13; DIN tablas 1 a 3) |

## Skills y herramientas
Usadas: lectura-normas (FEM, ISO, DIN desde la PC), memoria-calculo (memlib), artefacto-ingenieria (leída, artefacto no hecho), handoff; Context Mode (ctx_doctor PASS con aviso de versión 2.2.0 → 2.2.11). No usadas y correspondían: revisor-independiente (pendiente por la pausa), verificacion-uniones (topes todavía en propuesta).
