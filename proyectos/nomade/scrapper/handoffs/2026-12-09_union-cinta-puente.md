# Handoff · 9 dic 2026 · Unión cinta–puente (memoria Rev. 3, borrador)

Hilo: "Unión puente–cinta" (HILOS.md §7). Rama `claude/project-thread-hl8v0i`. Responsable: Federico Allegri.

## Qué quedó hecho
- Memoria Rev. 3 en `memorias/union-cinta-puente/rev-3/` (16 páginas, plantilla y marca Laurus). **No se emite**: el rozamiento del apoyo fijo queda pendiente (D-61).
- Cargas: RISA V19, 14 corridas, sin rozamiento. Poste, filetes poste–TS y asiento–poste, cubrejuntas, torsión y pared del TS con los **esfuerzos de barra de cada poste tal como los reporta RISA** (bloque 8, `postes_fuerzas.py` → `postes_fuerzas.json.gz`; bloque 12, `postes_risa.py`; bloque 9, `ts_global.py`). Sin brazos propios (normas §6.8, D-46). Las fuerzas por apoyo (`_cargas-v19/cargas_apoyos.json`) quedan solo para las piezas locales que RISA no modela (chapa vertical, asiento, bulones, alma de la UPN).
- Clase C (D-60): t.21 (tracción y compresión) y t.24 (corte). Pared del TS por CIRSOC 302-2005 cap. 8 (D-63).
- Resultados: estática máxima 0,88 (S10, filete asiento–poste del fijo: RISA da M_z = 2,72 kN·m ×ν en el poste fijo, que no tiene liberaciones); fatiga máxima 0,69 (F12, filete asiento–poste del fijo (K4, SUPUESTO S-U01). Chapa vertical ½″ del fijo 0,40 con el rango real de RISA (`iface_fijo.py`, κ ≈ 0,77). La cubrejunta actual 50×120 alcanza (F1 0,23): la 50×150 de la Rev. 1 pasa a descartes.
- Chapa vertical ½″ en los 22, como en producción (D-62, Fede 9 dic). La 5/8″ preliminar salía de κ = 0 y pasó a descartes.
- Datos para planos: `planos-notas.md` (piezas, tabla de soldaduras W1–W8, notas). Fede dibuja en hojas Laurus (D-64).
- Artefacto https://claude.ai/artifact/VYvm9CEEt2EKNXKhw4MJRD actualizado (versión 1796845176-9954); fuente en `artefactos/cinta-puente/index.html`.
- Primera revisión independiente hecha (13 observaciones); corregidas salvo las pendientes de abajo.

## Pendiente (en orden)
1. Rozamiento cinta–puente en el apoyo fijo: definir cómo se cierra con Fede (sin modelo propio). Sin esto no se emite.
2. Releer ISO 5049-1 t.18: casos 342, 345, 331, 452, el del filete asiento–poste (hoy K4, S-U01) y el criterio W12 del bulón deslizante (levantamiento 5,90 kN ×ν).
3. Tamaño mínimo de filete de CIRSOC 304 para W8 (filete 4 sobre asiento ½″); si pide 5, va 5.
4. Shigley como comparación final de los chequeos que gobiernan (regla de Fede, D-63).
5. Modelo de IDEA del apoyo fijo por la API cuando IDEA esté instalado en la PC de Fede (al 9 dic no lo estaba; venv `%LOCALAPPDATA%\laurus-idea\venv`).
6. Segunda revisión independiente antes de emitir.
7. Confirmar el mínimo del ciclo de F_t en el fijo si la cinta opera vacía (S-U07).

## Para regenerar
`V19_TXT=<carpeta con los .txt de datos-risa/V19 descomprimidos>`: `python3 ts_global.py`, `python3 postes_risa.py`, `python3 postes_fuerzas.py`; después `python3 build.py` (corre `calc.py` y `build_old.py`).

## Numeración
D-60 a D-64 y S-U01 a S-U07 se tomaron altos para no chocar con la rama de fatiga de barras (D-51 a D-54, S-034 a S-039). D-63 es la misma regla que D-51: unificar al mergear.

## Addendum 9 dic, noche (Rev. 4 en curso)
- Fede: los apoyos de la cinta están en diseño; quiere **todas las chapas del tubo 120×120×6,35** (chapa más gruesa encarece). Pidió memoria completa y artefacto actualizado.
- STEP nuevo (Drive del proyecto: `10.03 - Scrapper.STEP` con la cinta, `10.03 - Scrapper - Estructural.STEP`, `UCP - Fijo/Movil.STEP`): 22 apoyos; mitad H (Z = +10 369 del CAD) = extremo X = −10 313 de RISA (M306/M308). El CAD tenía 4 fijos al centro.
- Piezas del UCP nuevo: poste 80×80×6,35 de 197; asiento 200×100×½″; chapa vertical 200×80×½″ (agujeros ±60 en el fijo, colisas ±50–70 en el móvil); G10 = cartelas 65×65×6,35; Refuerzo UC = cubrejuntas 50×150×6,35. Sin diagonal 50×50 en los postes (RISA sí la tiene).
- Banda de retorno: borde a 26 mm de la cartela interior (base de rodillos de retorno Y = 1076; cartelas Y 1015–1080). Banda no modelada: ancho y flecha a confirmar.
- Tarjetas abiertas: disposición de fijos (recomendado: 2 en el extremo H, como RISA); diagonal 50×50 (recomendado: poste sin diagonal con fuerzas de RISA, SUPUESTO). Elegido por Fede: L del 120 (asiento + chapa vertical en una pieza).
- `memorias/union-cinta-puente/rev-4/`: `iface_todos.py` (fuerza apoyo–cinta de los 22, casos I) y `opciones_120.py` (pata vertical de la L: 16 móviles con una L verifican; M646/M647 y fijos necesitan dos L anidadas; fijos además fallan la torsión de los voladizos, 1,30 → buscar cartelas alineadas con las caras del poste).
- Falta: asiento 6,35, soldaduras y bulones con la geometría nueva; esquina de la L 10 mm afuera de la cara del poste (UPN se corre); curvas W de la t.21 sin digitalizar (se usó K3 como cota); artefacto y memoria Rev. 4.

## Addendum 9–10 dic, sesión en la PC de Fede (Remote Control): Rev. 4 con V19_V2
- Datos: `datos-risa/V19_V2/` (7 corridas .txt.xz del 9 dic, contrapeso 35 kN, SHA256 del original; modelo V2 IZQUIERDA-CENTRO .r3d.xz). En V2 los fijos siguen siendo M306/M308 (sin liberación) y los 20 deslizantes tienen el código 2176; no hay salientes.
- `rev-4/datos_v2.py` (bloque 8 de los 22 postes y fuerza apoyo→cinta = extremo J, signo de rev-3/iface_fijo.py), `rev-4/ts_global_v2.py` (TS bajo los postes), `rev-4/calc.py` (todas las verificaciones de la Rev. 3 con V2 y la geometría del STEP UCP del 9 dic; opciones A ½″, B 2 chapas 6,35, L1/L2 del hilo) → `checks_v2.json`. `rev-4/artefacto_rev24.py` → sección Rev. 24 del artefacto.
- Resultado (a verificar, sin revisión independiente): con V2 una sola L de 6,35 del tubo verifica en los 20 deslizantes (máx. 0,47, fatiga de la raíz con K3 como cota); 2 chapas de 6,35 soldadas también (0,90). Fijos: corregida la torsión de los voladizos de la L (la Rev. 3 tomaba max(M_y, M_z); el M_z longitudinal del fijo, 2,44 kN·m, lo lleva la L como viga, S9d, y el filete, S10): con M_y + peso excéntrico (S-U12) una L da 0,96 y **dos L anidadas 0,48** → todas las chapas de los 22 apoyos salen del tubo (salvo la arandela de 8). Nuevo chequeo S9e (faja transversal del asiento sobre el poste). Artefacto versión 1796861189-9fe9.
- Comunes con V2: S10 filete asiento–poste del fijo 0,85 (ISO), F12 0,68, F3 0,65, F11 0,61; el resto ≤ 0,46.
- CIRSOC 301-2018 leído en la sesión: F.1 (φb 0,90), F.11.1, tabla J.2.5 (filete φ 0,60, 0,6 F_EXX). IRAM-IAS U 500-2592:2005 §4.10.7 (radio ≤ 3t). Supuestos nuevos S-U09 a S-U11.
- IDEA StatiCa: licencia vencida (prueba de 14 días); Fede pidió extensión. El modelo del fijo sigue pendiente.
- Falta: fatiga de la torsión del voladizo del fijo; memoria Rev. 4 en LaTeX; revisión independiente; curva W de la t.21.
- **Revisión independiente (agente revisor-independiente, 10 dic) incorporada:** flexión local de la pata horizontal en los voladizos (S9f, cota m = q·36), interacción σ–τ (S9g), peso en 180 de calce (S-U04), filete asiento–poste en 3 lados para la L (S10L: bajo la esquina redondeada no entra el filete). **Conclusión final de la sesión: 20 deslizantes con una L de 6,35 del tubo (máx. 0,95, cota); 2 fijos con asiento 100×200 y chapa vertical de ½″ (máx. 0,85)**; las 2 L anidadas no alcanzan en el fijo (1,09 y S10L 1,04). Pendiente del revisor: S15 con posible ν doble (conservador), mínimo de filete t. J.2.4 para la opción de 2 chapas, ancho y cotas reales de la L en el CAD.


## Addendum 10 dic, madrugada: memoria Rev. 4 (borrador)
- `memorias/union-cinta-puente/rev-4/build.py` arma la memoria (18 págs.) desde `calc.py` / `checks_v2.json`. PDF también en archivos del proyecto `nomade/cinta-puente/`.
- Revisión independiente de la memoria (10/12) incorporada: S6/S7 con uso ISO sin φ y CIRSOC con φ; S15 reemplazado por el grupo de 2 bulones del fijo con V_y, M_z, M_y y V_z del extremo del poste (est. 5), contra μ(F − N) de ISO §6.3.1–6.3.2 (leídos): 0,45; S13b deslizantes con M_z (en V2 M_z = 0 arriba); levantamiento solo LC 8–68 (69–93 son vuelco); aplastamiento con 6,35; F12L/F12bL fatiga del filete de 3 lados (0,84 fijo, 0,39 deslizante); filete interior ½″ 4 → 5 (CIRSOC t.J.2.4); S9g con el ν de sus LC; S-U13 (K3 en la esquina de la L); S-033 en la lista.
- Lectura de ISO §6.3.2: la prohibición de tracción adicional aplica a la precarga de 0,8 R_p0,2 (×1,14); con 0,7 R_p0,2 la tracción se admite reduciendo T. Queda como interpretación a confirmar.
- Bloqueos para emitir: D-61 (rozamiento del fijo) y la decisión de Fede sobre L en deslizantes / ½″ en fijos (cambia D-62 y D-18; si aprueba → D-68 y D-62/D-18 a DESCARTES).
- 10 dic (Fede): cada verificación con una sola combinación, sin sumar máximos de combinaciones distintas. calc.py reescrito para el asiento y la chapa (S9–S12) y S13b: todo de la misma (corrida, poste, LC), est. 4 y 5 por separado. Deslizante con L: máx. 0,89 (S9gb); fijo en 6,35 sigue sin verificar; fijo ½″ 0,85. Memoria Rev. 4 y artefacto (1796907978-dae1) regenerados.
- 10 dic (Fede): prefiere 2 chapas soldadas del tubo a la L; radio del tubo 120: ½″ exterior, ¼″ interior (S-U10 cerrado; cara plana 94,6, asiento 94, filete asiento–poste en 4 lados). Deslizantes con 2 chapas: máx. 0,90 (F6bB). Rozamiento: RISA V2 da corrimientos cinta–poste de hasta 6,9 mm (rango 3,8 caso I, 2,5 servicio); con μ 0,3 llegan ≈ 11 kN ×ν al fijo contra 1,3 de RISA: propuesto UHMW/PTFE en el asiento de los deslizantes (μ a confirmar). Artefacto 1796908196-1ab0.
- 10 dic (Fede: sin material deslizante, buscar opciones simples). Opción C: calce 20×180×6,35 del tubo bajo el ala de la UPN a 1 mm del filete (levanta la UPN sobre el filete, peso a 19 mm de la chapa, S-U14); deslizantes con chapas simples (máx. 0,90, F6bC), fijos con asiento y chapa vertical dobles 2×6,35 (máx. de esas piezas 0,61; unión 0,85 por S10). Rozamiento por ISO 5049-1 §3.2.5 a) (μ = 0,25, caso II, leído 10/12) sumado por estática en la misma combinación: R1 0,58, R4 0,63, R10 0,64, R15 0,30, R2 0,14: verifica. Todo del tubo 120×120×6,35. Artefacto 1796908920-b791; memoria Rev. 4 regenerada.
- 10 dic (Fede): fijos con asiento y chapa vertical de ½″ láser (D-70, calc.py opción D, e_v = 22,35 con el calce); deslizantes en C con 1 bulón centrado (S13b exige M_z = 0 en la punta: se cumple en todas las LC). Esquemas tipo plano A3 1:3 de las dos uniones: rev-4/planos.py -> planos-union-cinta-puente-rev4.pdf (calce, bulón con calce y arandela-placa esquemáticos; bulón a 40 sobre el ala de la UPN). Largo 200 no se achica (F6b 0,90 ∝ 1/L). Falta: memoria Rev. 4 con V19_Roz y D-70.
