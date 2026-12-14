# Handoff — Traslación: cierre del puente y cotización (11 dic 2026)

Hilo «Traslación: rieles, ruedas, vía y motores». Rama `claude/project-thread-wpd2ku`. Retomado por Fede a las 17:36: «cerrar por completo el puente y empezar a cotizar lo faltante».

## Hecho
1. Corridas RISA V19_V2 (contrapeso 35 kN, datos finales) copiadas a `datos-risa/V19_V2/` (.txt.xz + SHA256). DERECHA-CENTRO solo existe con rozamiento (V19_V2_Roz): se usa esa (D-TR5).
2. Rueda–riel del puente Rev. 6 (V19_V2): desgaste 93 % (T5), carga máxima 75 %, servicio 91 %; con ν 139 % (no corresponde).
3. Motores del puente Rev. 1 (V19_V2): sin cambios respecto de la Rev. 0.
4. Tope de fin de vía del puente Rev. 0 (nuevo): abulonado al patín del A75 sin agujerear el riel; 44,2 kN por riel; uso máximo 66 %. Artefacto 3D HOY/PROPUESTA: https://claude.ai/artifact/GR5REVVaoha6VRBC8yt4hH (fuente `artefactos/tope-fin-via-puente/`).
5. Vía: con V19_V2 las cargas bajan 3–5 %; la Rev. 6 (V19) queda del lado seguro. No se rehízo.
6. `cotizar-traslacion.md`: lista de compra del puente (topes, bulonería, A75, durmientes D1/D2, grampas) y traslación del carro (FORVIS vs Demag, barra vs ASCE 60), con lo que hay que pedir a cada proveedor.
7. Catálogo y cotización FORVIS Z10710 en `/mnt/project-files/scrapper/forvis/` (no en el repo).
8. DECISIONES D-TR1 a D-TR6; supuestos S-T01 a S-T03.

## Falta
- Resultado de la revisión independiente de rueda–riel Rev. 6, motores Rev. 1 y tope Rev. 0 (lanzada el 11/12).
- Fede: ¿se acepta el modelo de riel sobre apoyos elásticos de la vía Rev. 6 frente a D-46 (RISA no modela la vía)?
- Proveedor de la testera del puente: pared y chapa frontal (S-T01).
- FORVIS: cotización del carro con datos técnicos (garganta para □2¼″, dureza, motorreductor, ASCE 60).
- Rueda–riel del carro con V19_V2 (Rev. 5) cuando se defina la rueda (Demag o FORVIS); tope del carro y grapa (D-TR2).

## Normas leídas en la sesión
ISO 5049-1 §3.3.4, §3.3.7, tabla 4, §5.3, §6.1, tablas 10, 12–16; CIRSOC 301 J.3.1, J.3.8, J.3.9, J.2; Shigley §9-4 y tabla 9-2; DIN 536-1 tabla 1; FEM 2.131 §4-2.4 (9/12).

## Agregado 13 dic 2026
- Revisión independiente de las 3 memorias de PR #34: no se emiten.
  - Rueda: dividir las combinaciones por ν choca con D-32; con las combinaciones de servicio 94–96 da 91 %.
  - Motores: la adherencia rueda por rueda da μ 0,153.
  - Tope: falta el barrido de rosca; con sección neta la barra da 84 %; faltan modos de falla.
  - Siguen pendientes de Fede: la rueda con servicio y qué μ rige.
- Requisitos de servicio R-01 a R-16 en `operacion/REQUISITOS.md` (D-TR9). Horas de traslación salen del simulador de FLB corrido con los requisitos (`operacion/horas_traslacion.py`):
  - puente 10 035 h (T6);
  - carro 7 207 h (T6).
- **Impacto:** la rueda–riel del puente (Rev. 6) usaba 3322 h (T5) y el Ø250 verifica solo hasta 6300 h. Hay que rehacer el desgaste con T6.
- Falta:
  - espectro de carga (km, clase L) con las posiciones del carro y los grupos M;
  - S-T01: espesores de la testera, medirlos del STEP;
  - calidad del riel A75 (690 u 880).
