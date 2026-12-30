# Iteraciones y lecciones — unión cinta–puente

Registro interno, no entregable (regla de Fede, 14 dic 2026). La memoria Rev. 6 es el documento definitivo y no menciona revisiones anteriores, errores ni iteraciones; esa historia vive acá, en `DECISIONES.md`, `DESCARTES.md` y `handoffs/`. Las carpetas `rev-N` anteriores quedan como antecedente interno. Cuando se junte con `proyectos/nomade/scrapper/ITERACIONES.md` (rama de traslación), esta tabla pasa allá como un tema más.

## Vueltas

| Vuelta | Qué se hizo | Qué cambió y por qué |
|---|---|---|
| Rev. 1–3 (9 dic) | Chapa vertical 5/8″, regla ISO + CIRSOC, sin rozamiento | La 5/8″ salía de κ = 0; con κ real 0,77 alcanza la ½″ (D-62/D-75) |
| Rev. 4 (10 dic) | Rozamiento ISO §3.2.5 corrido en RISA (V19_Roz, 7 posiciones) | Fijo en los 2 sobre la testera; 20 deslizantes |
| Rev. 5 (10–11 dic) | Deslizante con bulón 4.6 por el alma, colisa y arandela Ø84 (opción A, D-76/D-85) | No cumple ISO §6.2.2 ni CIRSOC J.1.10(d)/J.3.1(b) sin pretensar: a DESCARTES |
| Rev. 5 → 6 (11 dic) | Grapa abulonada pretensada sobre el ala de la UPN (opción B, D-87); bordes a 1,5·d, deslizante a 98 | El retroceso por un solo bulón con arandela-placa 80 daba F6 = 1,13–1,48; con la grapa F6 baja a 0,25 |
| Rev. 6 (14 dic) | AISC 360-22 LRFD rige la estática (D-92); ISO de control; fatiga ISO. Bulonería ISO 7412 10.9 con Tb = 179 kN (D-93) | Pedido de Fede: formato C de los nudos |
| Rev. 6 (14 dic) | Revisión independiente | Fu 360 → 340 (D-78); §7 y tabla de normas seguían diciendo que regía la ISO; interpretaciones aplicadas sin confirmar; faltaban J4-3, modos del fijo (tracción con palanca, bloque, separaciones) |

## Lecciones

1. **Cambiar la norma que rige obliga a revisar todo el texto**, no solo los cálculos: tabla de normas, §7, portada, pendientes y `CLAUDE.md`.
2. **Una interpretación no se aplica antes de que Fede la confirme**: se carga como I-R6x en `supuestos.csv` y se marca abierta.
3. **Un modo de falla nuevo del diseño (fijo pretensado) trae modos nuevos**: tracción con palanca, bloque de corte y separaciones. Barrer la lista del capítulo J completa.
4. **El pretensado alto (0,8·Rp0,2) deja abierto el barrido de rosca** hasta tener ISO 898-2 / ISO 4775.
5. **La memoria se escribe definitiva desde el principio**: nada de "opción A/B", "HOY", "Rev. anterior", "propuesta del 10/12" en notas de cálculo, rótulos de figuras ni listas de scripts.

## Rev. 6, legibilidad (14 dic, D-96)

| Qué cambió | Por qué |
|---|---|
| Cuerpo reescrito en formato C de `ESTANDAR-MEMORIA.md`: banda por chequeo, línea "qué se verifica", tabla de esfuerzos de RISA, pasos con fórmula en bloque, valores y resultado enmarcado, referencia a la derecha | Pedido de Fede: mucho texto, fórmulas dentro del párrafo y nomenclatura sin origen |
| Tabla de nomenclatura con símbolo, qué es, unidad y origen | Ídem |
| Redacción impersonal: "Decisión interna", "Supuesto", "Tercero", "Norma" en lugar de nombres de personas | Ídem |
| S10P (soldadura de la placa, AISC): la demanda se toma con la tensión combinada del punto gobernante, √(σ²+2τ²)/(φ·0,6·FEXX) | Antes se escalaba el uso ISO por el límite del punto traccionado y subestimaba el caso en que gobierna el punto comprimido (79,5 vs 90,8 MPa) |
| Figura de la grapa: un solo panel (el deslizante) | El panel del bulón por el alma era historia de diseño |

6. **La memoria se arma desde el estándar del formato C** (`herramientas/calcbook/metodologia/ESTANDAR-MEMORIA.md`), no desde una memoria previa en prosa: el cuerpo viejo arrastró párrafos con fórmulas y nombres de personas.
7. **Escribir cada paso con su fórmula explícita destapa errores**: el S10P subestimado salió al tener que escribir la demanda AISC en un paso propio.

## Rev. 6, costo (14 dic, D-99)

| Qué cambió | Por qué |
|---|---|
| Deslizante: asiento ½″ → ¼″, chapa vertical ½″ → ⅜″, M20×75 → M20×70; medidas a los DXF (asiento 150, suplemento 63,5, grapa 80) | Cotización 5319: el asiento y la chapa eran el 58 % del costo y trabajaban a 0,15–0,31 |
| `calc.py`: la L asiento + chapa admite espesores distintos (t_a, t); F10 usa el módulo del asiento; e_v = 24,5 + t/2 + 0,5 | Antes un solo espesor para las dos piezas |
| `calc.py` saltea la corrida con rozamiento que quedó copiada en `datos-risa/V19_V2` | La integración de main la sumó y rompía el V2 |
| `build.py` usa la plantilla Rev. 1 fijada en `rev-6/plantilla-r1/` | La plantilla del repo pasó a Rev. 2 con otra estructura |

8. **Revisar el costo con la cotización antes de cerrar**: con la grapa, la chapa vertical del deslizante dejó de ser la pieza crítica y la ½″ de D-75 quedó sin motivo.

## Rev. 6, supuestos aceptados y D-94 (14 dic, D-100)

| Qué | Antes | Ahora | Por qué |
|---|---|---|---|
| Acero de chapas | F-24 por U 500-503: Fy 235, Fu 340 | U 500-42 t.1: Fy 235, Fu 360 | D-94 |
| Acero de tubos (poste, TS, G10, cubrejuntas, calce) | Fy ≥ 235 (S-U05) | U 500-218 grado I: Fy 205, Fu 310, t_d 0,93·t | D-94 corrige S-U05 |
| Code check RISA de postes | UC tal cual | UC × 235/205 | RISA corrió con 235 |
| Supuestos e interpretaciones | 14 a verificar | cerrados (D-100); abierta I-R6h | «Todo ok» de Fede |

Máximos después: AISC 0,79 (S9gbC), ISO 0,95 (G6), fatiga 0,68 (F12); ninguno > 1.

Lección: el material de los tubos cambió tarde (D-94) y tocó tres scripts; las constantes de material deben vivir en un solo lugar (como espesores.py).

## Rev. 6, revisión independiente (14 dic)

| Hallazgo | Corrección |
|---|---|
| Borde del agujero del fijo tomado 40; el bulón está a 50 en chapa de 80 (borde 30) | S15g 26/30 = 0,87 (gobierna AISC); aplastamiento con l_c 19 |
| Deslizante: retroceso de F_t "por el bulón" (no existe; lo toma la grapa, G3) | Chapa vertical del deslizante solo con empuje (estática y fatiga F5/F6/F10bC) |
| G8 con 12,7 en el texto (cálculo con ⅜″) | Texto con TCV |
| Fatiga de chapas: texto "curva de compresión" y uso con tracción | PFAT con la curva de tracción (cara traccionada) |
| F12 con garganta a5; el filete del fijo es 6 (D-69) | Garganta 0,707·W10 |
| Máximo AISC de portada excluía G6 y S15g | Incluidos |
| Fig. 1 rotulada deslizante dibuja el fijo | Leyenda corregida |
| Supuestos abiertos sin rótulo en portada (S-033, S-U07, I-R6h) | En la lista: portada con "CONTIENE SUPUESTOS A VERIFICAR" |
| E = 210 000 en el código | 200 000 (AISC) |

Lección: el detalle cambió (bulón → grapa) y quedaron modelos del detalle anterior en checks que no se renombraron. Al cambiar un detalle, buscar en los scripts toda referencia a la pieza que se va (h_b, "bulón").

- 14 dic, D-101: techo de la t.21 para tubo = 205/1,5 (F12 0,57 → 0,66). Primera propuesta decía "escalar" las tablas: mal dicho, se pierde trazabilidad; lo correcto es el techo por §5.3 con las curvas intactas.

## D-102 (14 dic, 18:32): cierre de la Rev. 6
- Fede aceptó como supuestos el barrido (S-U29) y el apriete (S-U30). IDEA queda para cuando haya licencia. Se cerraron S-U07 y S-033.
- Filete mínimo 6 donde el espesor lo permite. Antes había filetes de 5 en las cartelas, cubrejuntas, chapa–asiento y asiento–poste del deslizante. S8b bajó de 0,71 a 0,61 (AISC).
- H3.2: no hacía falta un reporte nuevo. El code check de RISA de la barra M42 ya aplica H3-6 (columna de ecuación «H3-6» en el bloque de code check).
- Lección: el material de los tubos en RISA es Fy 220 (U 500-2592). Los reportes detallados lo muestran. El escalado 235/205 era del lado seguro, pero tenía mal el origen. Antes de suponer el Fy del modelo, hay que mirar el reporte detallado.
- Lección (artefacto): no recortar páginas con filtros automáticos de texto, porque se pierde casi todo. Se migra el contenido completo y se revisa a mano.

### Revisión independiente de D-102 (14 dic, noche)
- Con filete 6 el ancho efectivo del filete transversal sobre el tubo pasa a Bb/2 = 40 (AISC t.K5.1). Antes no se había limitado.
- La torsión por H3-6 es cuadrática: el code check de RISA se escala por (220/205)², no lineal (K3 0,57 → 0,61).
- Faltaba el metal base de la cartela G10 en la línea de soldadura (S8c). Primer cálculo dio ISO 1,01 por usar 0,93·t en el control ISO; el resto de los chequeos ISO usa t nominal, y con t nominal da 0,94. AISC: F11 y J4.2 por separado (0,69); la suma lineal daba 1,06 y no es criterio de la norma.
- Lección: al cambiar un filete, revisar también el metal base de cada chapa que lo recibe.

## Rev. 7 (28 dic): clip en lugar de grapa, cargas V24

- La Rev. 7 anterior (grapa, propuesta del asiento de M646 y M647) no se emitió; se rehízo con el clip.
- La revisión independiente encontró que el plano pedía cordón solo en el fondo y los lados y el cálculo contaba también el chaflán: sin él la fatiga del cordón da 1,31. Lección: el plano y el cálculo se cotejan tramo por tramo.
- El asiento se había verificado en la cara del poste (0,69). El momento sigue creciendo hasta donde empiezan los cordones: máximo a x = 53, uso 0,87. Lección: en un voladizo con la carga entrando por cordones, se recorre toda la longitud.
- La tapa del clip se había verificado en el borde de la base (110 MPa); gobierna el agujero del bulón (213 MPa).
- Cargas V24 en lugar de V19: el levantamiento sube de 2,56 a 2,84 kN (×ν); los fijos casi no cambian.
- El code check de RISA usa el espesor nominal y esquinas vivas: se escala por 1,152 (nominal sobre diseño) y, en H3-6, por su cuadrado.
- Se avisó que con 5 mm de diferencia en el clip el asiento no verificaba (1,05). Estaba mal planteado: sumaba la base 5 mm hacia afuera y la nariz 5 mm hacia adentro, un clip 10 mm más largo que la cota 74 de la ficha. Cada corrimiento por separado da 0,96. Lección: la sensibilidad se hace con variaciones compatibles con las cotas que sí están.

## Rev. 8 (29 dic): fatiga por AISC 360-22, cargas V26

- La Rev. 7 decidía la fatiga con la ISO 5049-1. Fede: decide AISC y la ISO queda de control (D-UC6). El uso máximo a fatiga pasa de 0.87 (ISO, asiento) a 0.48 (AISC, filete cartela–poste del deslizante).
- V26 ya trae los tubos con 0.93·t: se quitó la escala del code check de la Rev. 7.
- La revisión independiente agregó tres lugares que la primera lista no tenía: grupo de filetes poste–TS, filete cartela–poste y cartela G10. El segundo gobierna. También el asiento en la cara del poste (categoría E). Lección: la lista de fatiga se arma recorriendo todos los cordones de la resistencia, no solo los que gobernaban con la otra norma.
- La fórmula impresa del rango admisible llevaba Cf×10⁶ (el resultado estaba bien). En las ecuaciones en SI de la AISC 360-22 (A-3-1M y siguientes), Cf entra como está y n en ciclos.
- Tapa del clip a fatiga: se informó 1.18 y 1.49 en M646 y M647, y se llegaron a dibujar dos clips en esos apoyos. Estaba mal: la regla simplificada de D-125 aplica 1.2×10⁶ ciclos al rango total cuando el rango con el carro quieto pasa de 0.25 (acá 0.278). El rango total ocurre 1.05×10⁵ veces. Con cada rango y sus ciclos (Palmgren–Miner) da 0.71 con un clip. Fede lo objetó porque el resultado no tenía sentido físico. Lección: cuando la regla simplificada hace fallar algo, se cuenta el daño real antes de proponer un cambio de piezas; el daño ya estaba calculado (0.37) y contradecía el 1.49.
- El levantamiento de M646 y M647 está exagerado en RISA: los postes centrales están a ±63 en el modelo y a ±119 en el CAD. Queda del lado seguro.

## Rev. 9 — emitida (30 dic 2026)
- Cargas RISA V28 Pistón (D-CR46). Todo verifica y no cambia ninguna pieza: resistencia 0.87 (fijo) y 0.62 (deslizante); fatiga 0.24 (fijo) y 0.72 (tapa del clip).
- Formato nuevo (PR 79): un esquema por verificación, cuerpos libres, diagramas de esfuerzos, tensiones por punto y círculo de Mohr. `esquemas.py` y `control_memoria.py` son copia sin cambios de esa rama (a2dfc2e).
- Revisión independiente hecha: ningún uso cambia. Sus correcciones de esquemas y textos se aplicaron y se controlaron sin una segunda revisión independiente. No cubrió la geometría contra el STEP ni la lectura de las cláusulas de resistencia.
- No se volvió a controlar con V28 la asimetría entre postes que sustenta D-127; el rango combinado que se usa queda del lado seguro.
