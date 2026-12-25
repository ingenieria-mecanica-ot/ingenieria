# Handoff — Traslación (15 dic 2026)

Rama `claude/project-thread-wpd2ku`, PR #34 (con main integrado el 15 dic). Artefacto único: Traslación (`artefactos/traslacion/`), siempre se actualiza el mismo.

## Qué quedó hecho
| Tema | Memoria | Estado |
|---|---|---|
| Motores del puente | `motores-traslacion-puente/rev-3` | RISA V19_Roz; abierto S-M03 (inercia del rotor, Fabricante) |
| Motores del carro | `potencia-traslacion-carro/rev-0` | Arreglos A (4 × Lentax F1T3, adoptado) y B (2 × F2T3) desarrollados; abierto S-C07 (Fabricante) |
| Rueda–riel puente y carro | `rueda-riel-puente/rev-7`, `rueda-riel-carro/rev-5` | V19_Roz |
| Sujeción de la barra al HEB | `sujecion-barra-carro/rev-0` | 3 M12 10.9 por tope-grapa, sin tratamiento (D-TR32); gobierna fatiga del ala 0,84 |
| Topes ⅝″ de la barra | `topes-barra-rodadura/rev-2` | Doble bisel K 7 mm (D-TR35 a D-TR41); gobierna fatiga del ala 0,73; sin supuestos abiertos |
| Tope de fin de vía del puente | `topes-fin-via-puente/rev-3` | Abiertos S-T04 a S-T09 (Proveedor) |
| Garra antivuelco del carro | `antivuelco/` | 44,8 kN, 0,87; falta la fijación |

## Decisiones del 15 dic
- D-TR40: solo por norma; los efectos locales (alma del HEB bajo el empuje lateral de la rueda) no van en las memorias, quedan para un FEA posterior.
- D-TR41: calidad K3 de la ISO con solo inspección visual, aceptada; cierra S-043.
- CIRSOC reemplazada por AISC en soldaduras. Taller: MIG con gas Atal.

## Qué falta
1. Testera del carro y fijación de la garra: esperan los datos de bulones del Demag DRS 200.
2. Garra del puente: sin diseñar.
3. Datos de proveedores y fabricantes: S-M03, S-C07, S-T04 a S-T09, S-SB03, S-SB04.
4. Pestañas Garras, Tope de fin de vía y Vía del puente del artefacto: sin cotejar contra sus memorias después del paso a V19_Roz.
5. Topes ⅝″: la tercera revisión independiente dejó observaciones menores de formato (fórmulas dentro de los criterios C-3 a C-5, ejes del gráfico con punto decimal). No se repitió la revisión después de sacar el chequeo del alma.
6. Tolerancia de laminación del cuadrado ⅝″ sin leer (el talón máximo de 2,9 mm queda a 0,1 mm del límite de la ISO t.9).

## Lecciones
- No agregar chequeos locales que el responsable no pidió: se consultan antes.
- Al actualizar un tema se actualizan juntos memoria, plano, registro y artefacto.
