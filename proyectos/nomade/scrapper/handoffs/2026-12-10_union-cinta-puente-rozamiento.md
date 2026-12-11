# Handoff · Unión cinta–puente · 10 dic 2026 (noche)

Rama `claude/project-thread-faq8ap`. Responsable: Federico Allegri.

## Qué quedó hecho
1. **Rozamiento en RISA en 6 de 7 posiciones.** `rev-5/generar_r3d_roz.py` genera los `.r3d` con el BLC 41 desde los modelos V19_V2 y el `CENTRADO_Roz` de Fede (control: el CENTRADO generado sale igual al de Fede en casos, cargas y combinaciones). Fede corrió 6 en RISA (`RISA\Roz_generados\`, reportes en `Reportes\V19_V2_Roz`). Controlado que RISA guardó las mismas cargas y factores. Copia comprimida en `datos-risa/V19_Roz/` (README y SHA256); la corrida de prueba vieja de RUEDA DER queda aparte en `parcial_RUEDA-DER_1213/`.
2. **Cálculo y memoria Rev. 5** regenerados con las 6 posiciones: todo verifica. Estático 0,88 (S10, fijo M308, LC 111, IZQUIERDA-CENTRO), S15 0,84, fatiga 0,68 (F12), deslizante 0,25. S10L > 1 es la opción B (L de 6,35), descartada; no aplica.
3. **Supuestos:** S-U12 resuelto por equilibrio (par de bulones a ±60, M = |M_z|/6); S-U18, S-U19, S-U20 cerrados con D-78.
4. Revisión independiente incorporada: S5 (torsión del TS) ahora con la corrida de rozamiento (0,28; antes 0,23 solo V2), textos de LC 18–53/97–132, D-70 y fuentes al día, S-U21 registrado.
5. Artefacto VYvm9CEEt2EKNXKhw4MJRD actualizado (estado y rozamiento); fuente en `artefactos/cinta-puente/index.html`.

## Qué falta (abierto, no se cierra sin esto)
1. **Correr RUEDA DER – CENTRO IZQUIERDO con rozamiento:** abrir `RISA\Roz_generados\Scrapper_V19_Integrado_RUEDA DER - CENTRO IZQUIERDO_Roz.r3d`, resolver y exportar a `Reportes\V19_V2_Roz` como los otros. Después: copiar el .xz a `datos-risa/V19_Roz/`, `DATOS=V19_Roz python rev-4/datos_v2.py`, `DATOS=V19_Roz python rev-4/ts_global_v2.py`, `python rev-5/build.py`.
2. Confirmar S-U21: F = 0,25·(N + |F_t|) con N y |F_t| máximos de servicio de cada posición (pueden venir de combinaciones distintas), aplicada igual en todo el caso II (cota). Hallazgo de la revisión independiente.
3. S-U15 (holgura arandela–radio de la UPN) en el CAD.
4. Confirmar corte térmico de los bordes con agujeros (t.J.3.4).
5. Límite de flecha (dato del responsable).
6. IDEA StatiCa del fijo cuando vuelva la licencia.
7. Revisión del responsable de la memoria Rev. 5.

## Para retomar
Leer `ESTADO.md` (entrada cinta–puente), `DECISIONES.md` D-75 a D-78, `supuestos.csv` S-U*, memoria `memorias/union-cinta-puente/rev-5/`.

## Actualización 11 dic
- Fede corrió RUEDA DER – CENTRO IZQUIERDO con el modelo generado (09:33). Controlado: BLC 41 con 20 + 20 cargas, iguales a las generadas. Incorporado a `datos-risa/V19_Roz/` (7 posiciones).
- Con las 7: S10 0,88 y S15 0,85 (M308, LC 115, RUEDA DER – CENTRO IZQUIERDO), S5 0,28, fatiga 0,68, deslizante 0,25. Todo verifica. Memoria, artefacto y registro al día.
- El punto 1 de "Qué falta" queda hecho. Sigue abierto desde el punto 2 (S-U21 a confirmar por Fede).

## Actualización 11 dic (artefactos)
- Artefacto principal VYvm9CEEt2EKNXKhw4MJRD rehecho (versión 1796993668-e400) con `artefactos/cinta-puente/actualizar.py` (entrada fija `index.base.html` = versión 1796992773-c0e2): estado, visor 3D con las piezas de D-75/D-76 armadas con las medidas de los STEP UCP del 10/12 (cinta del STEP FLB subida 27 mm a la cota final, botón «Corte por la unión»), planos, verificaciones generadas de `checks_v5*.json`, rozamiento por posición, registro; lo anterior queda en «Historial».
- «Cómo se verificó» (DCL, DCE, cargas y norma) integrado como sección del artefacto único VYvm9CEEt2EKNXKhw4MJRD (11/12, pedido de Fede: un solo artefacto por unión). El artefacto aparte ALubCxGL4uj77syoXM4bzm se borró; fuente `rev-5/procedimiento/build.py`.
- Corrección en calc: aplastamiento del bulón contra el alma de la UPN 140 (7), la parte más delgada (antes 12,7 / 6,35). Usos sin cambio (gobierna el corte del bulón).

## Actualización 11 dic (esquemas y planos)
- Cartela G10 con la forma real del STEP UCP (pieza 10.03.01.02 - G10: 65×65×6,35, despunte 10×10 en el rincón poste–TS, chaflán 32,5×32,5): cálculo (filetes y apoyo de 55: S3 0,27, S6 0,28, S8 0,16, S8b 0,21), plano de detalle, plano de pieza P6 y visor 3D.
- DCL rehechos en formato plano (shigley-tikz) con `rev-5/dcl.py` → `dcl-union-cinta-puente.pdf` (memoria) y `fig/dcl-*.svg` (artefacto): apoyo, chapa vertical (empuje y retroceso), asiento, W6 en planta, bulones del fijo.
- Figura de sensibilidad F6 corregida (estaba escalada desde 6,35 con la tensión de ½″).
- Artefacto VYvm9CEEt2EKNXKhw4MJRD publicado con la versión del repo (1796995471-5211), por pedido de Fede (opción A) sobre dos publicaciones paralelas del asistente.
- Bulón: M20×60 sirve para fijos y deslizantes en todas las opciones de arandela (apriete 27,7 a 31,7 + tuerca 18–20 + ≈5).
- **Abierto:** arandela del deslizante. Fede no quiere arandela-placa de 8 (P8). CIRSOC 301 J.3.2 la exige sobre ovalado largo. Opciones: (1) colisa corta 22×26 con arandela normal (recomendada); (2) arandela de 6,35 como apartamiento registrado; (3) placa de 8. Hasta que decida, planos y cálculo siguen con P8.

## 11 dic, tarde: cierre con la opción B (D-85)
- Fede: "si da con eso cerramos con eso"; pidió planos completos y cálculo detallado de B y aclarar el descarte de A.
- M20×60 no alcanza en B: apriete asiento 12,7 + suplemento 19,05 + grapa 12,7 + 2 arandelas HV 4 = 52,45; con tuerca 16 y salida pide 73,5 → M20×75 HV. El suplemento ¾″ lo fija la altura del ala de la UPN sobre el asiento y la grapa ½″ la flexión en el agujero (G1b con 6,35 daba 1,34). Mismo sistema HV que los fijos, otro largo.
- Borde del agujero llevado a 27 (asiento a +93, grapa 73, suplemento 55,5): G6 0,96.
- `rev-4/detalles/detalles.py` genera ahora también `detalles-B-union-cinta-puente.pdf` (corte, lateral, detalle A, lista de piezas).
- Artefacto: pestaña B adoptada por defecto, con planos, cálculo desarrollado (ecuación de cada G), supuestos de B; los botones del visor 3D cambian la pestaña de abajo (desl→A, grapa→B, fijo→A). Comparación con el porqué del descarte de A.
- Registro: D-85, D-86; A, todo-fijo, buje/calibrado y suplemento soldado a DESCARTES; S-U15, S-U16, S-027 no aplican; nuevos S-U22, S-U23, S-U24.
- Nota: el asistente publicó en paralelo (b012) una arandela redonda Ø84 para la A rotulada "D-85" y "S-U21 aceptado (10/12)"; la A quedó descartada y D-85 en el repo es la opción B. S-U21 sigue "a confirmar" en supuestos.csv hasta que Fede lo confirme acá.
- Pendiente: revisión independiente de la parte B, CAD, S-U21/22/23/24.

