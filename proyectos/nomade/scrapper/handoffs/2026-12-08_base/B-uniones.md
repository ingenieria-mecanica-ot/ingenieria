# B — Uniones del puente Scrapper (Nómade)

Elaborado el 8 dic 2026 a partir de 19 documentos del proyecto clásico "Laurus Fede" (lista al final), leídos completos en esta sesión. Unidades SI. No se recalculó nada: son los resultados que figuran en cada memoria.

**Aviso que vale para todo el archivo (estado del 7 dic 2026):** todas las verificaciones de abajo usan cargas de modelos RISA anteriores a la corrida V19 (14 corridas en Drive › Datos RISA), que es la base vigente. Ninguna está recalculada con V19. Además usan resistencia a rotura del F-24 de 370 MPa; IRAM-IAS U 500-503 da 340–470 MPa, así que el aplastamiento y la rosca se recalculan con 340.

## Nombres usados

| Nombre | Qué es y dónde está |
|---|---|
| Unión central | Junta abulonada entre las dos mitades del puente, en el centro de la luz |
| Lengüeta / horquilla | Chapa de ½″ de una mitad que entra entre dos chapas de ¼″ de la otra (dos planos de corte) |
| E1 | Empalme del riel HEB 120 en la unión central: chapa interior de 1¼″ roscada + chapa exterior de ⅜″ |
| BLT (antes U4) | Brida lateral: une el larguero inferior 120×120, la diagonal y la cruz de 50 a la cara de la testera |
| BS (antes U5) | Brida superior: une la columna exterior y las cruces sobre el ala de la testera |
| BSR (antes U6) | Brida de refuerzo: une la diagonal de refuerzo 80×80 a la viga de ruedas |
| U1, U2, U3, U7 | Nudos soldados: superior intermedio sobre el riel, superior junto a la unión central, inferior intermedio sobre el larguero, superior de cabecera |
| Cartela G8 / G5 / G3 | Chapas de nudo: G8 donde las diagonales llegan al larguero inferior; G5 en las cruces de piso; G3 en la cruz vertical |

---

## 1. Unión central entre mitades

### Definido hoy
- Llaves abulonadas y desarmables (desarme mensual), sin bridas. Todo M20 10.9 pretensado, placa comercial sin granallar (rozamiento 0,30), chapas F-24 con certificado.
- Larguero inferior: lengüeta ½″ entre horquilla 2×¼″, 8 M20 en 2 columnas × 4 filas, chapas pasantes soldadas dentro del tubo en ranuras hechas a mano en el taller (el tubo de 10 033 mm no entra en la CNC).
- Columnas: llave superior de 740 mm (2×10 bulones) y llave inferior de 250 mm (2×4).
- Riel HEB 120: empalme E1, 3 M20 por lado en doble corte, colocados desde afuera; dos de cada lado roscan en la chapa de 1¼″. En cada rearmado: bulones nuevos y chapa roscada nueva.
- Recomendado y sin confirmar en CAD: calzar a tope la junta del riel; lainas de 2 mm entre lengüeta y horquilla; ranuras de espesor + 3 mm o filete de 7 mm.

### Verificación
| Memoria | Rev. | Fecha | Norma que rige | Qué verifica | Uso máx. | Resultado |
|---|---|---|---|---|---|---|
| Unión central (analítica) | 13 | 18 nov | ISO 5049-1 método A; AISC 360-22 J y K | Larguero, columnas, riel, cartelas vecinas | 98 % (bulones del riel, cota con máximos no simultáneos); filetes de ranura 89 %; horquilla 76 %; deslizamiento 74 % | Verifica, salvo un detalle geométrico: separación entre las dos columnas de bulones 40 mm < 53,3 mm (AISC J3.3). Pide 60 mm |
| Rigidez de la unión central | 1 | 24 nov | EN 1993-1-8 (clasificación) | Si la junta es rígida como supone RISA | Deslizamiento del empalme E1: 58 % (FEM propio) a 80 % (IDEA) | Rígida mientras no deslice: +0,14 mm de flecha. Si desliza: +8 mm |
| Verificación de nudos (IDEA StatiCa) | 3 | 25 nov | AISC 360-22 LRFD; fatiga ISO 5049-1 §7 | Unión central superior e inferior | Sup.: bulones 79,5 %, soldaduras 75,2 %. Inf.: soldaduras 77,9 %, bulones 44,1 % | Verifica. Fatiga ≤ 0,75 |
| Uniones V18 (FEM) | 0 | 18 nov | ISO 5049-1 método A | Versión de 8 bulones con cordones cortos | Soldaduras 206–338 % | (memoria superada) |
| Unión central FEM | 0 | 17 nov | ISO 5049-1 método A | Versión de 6 bulones en una columna | Deslizamiento 124–151 %; cordones 115–148 % | (memoria superada) |

### Descartado y por qué
| Alternativa | Motivo |
|---|---|
| 6 M20 en una columna, grupo excéntrico | Desliza (124 % analítico, 151 % FEM) |
| 8 M20 con chapas soldadas solo por fuera del tubo | Cordones de 88–114 mm: 206–338 %. Hacen falta 365 mm en la lengüeta y 175 mm por chapa de horquilla |
| Tapa de extremo, placas laterales | Descartadas por Fede (16–18 nov) |
| M24 | No mezclar diámetros ni herramientas |
| Cuatro planos de corte | Quedó dibujado como alternativa |
| Riel: placas de testa | Cortan el paso del antivuelco |
| Riel: cubrejunta solo en la ventana interior | Entra un bulón por lado |
| Riel: chapa larga de 10 mm | Pandea (carga crítica ≈ 50 kN) |
| Acero comercial sin certificado para las placas | ISO 5049-1 §5.3 exige propiedades garantizadas; los usos subían 33 % |

### Pendiente
- Separar a 60 mm las dos columnas de bulones del larguero.
- Confirmar en el STEP el calce a tope del riel (plan del 21 nov: riel con 1 mm de luz).
- Fatiga de los filetes de ranura y de las cartelas; cruz del pórtico central; espacio bajo el larguero (las chapas sobresalen 65 mm).
- Engrane de rosca en la chapa de 1¼″: 52 % con rotura 370 MPa. Recalcular con F-36 (decisión posterior: toda pieza roscada es F-36).

---

## 2. Bridas puente–testera

### Definido hoy
- BLT y BS: base de 1¼″ roscada soldada a la testera + placa del puente con agujeros pasantes Ø22. Sin cajón, sin nervios, sin tuercas.
- BLT, patrón del STEP del 19 nov: 8 M20; base 250×275; placa ½″ 300×325; cartelas de ½″. Soldadura base–testera: filete 10 mm abajo, 8 mm arriba y costados, solo en caras planas.
- BS: base 355×240, filete 8 mm en todo el contorno; placa superior ⅝″; 6 M20 desde arriba.
- BSR: placas de ⅝″, verticales de ½″, filetes 5 mm, 6 M20. Sin cambios.
- Procedimiento de soldadura precalificado (CIRSOC 304): electrodo E7018 o equivalentes, posición horizontal girando la testera.
- Decisiones del 1 y 7 dic tomadas en chats (no figuran en estos documentos): M20×60 10.9 y pieza roscada en F-36. Las memorias de abajo todavía dicen M20×45 y F-24.

### Verificación
| Memoria | Rev. | Fecha | Norma que rige | Qué verifica | Uso máx. | Resultado |
|---|---|---|---|---|---|---|
| BLT versión V2 (FEM, nota `blt-conceptos`) | — | 18 nov | ISO 5049-1 método A; fatiga CIRSOC 301 Ap. 3 | Base roscada, 8 M20, cartelas modeladas | Cordón inferior 82 % con filete 10 (102 % con 8); rosca 81 %; placa 53 %; deslizamiento 36 % | Verifica. Patrón de bulones distinto del STEP del 19 nov |
| Uniones a la testera (analítica) | 0 | 18 nov | ISO 5049-1 método A; CIRSOC 301 | Base roscada con 6 M20 (concepto anterior al de 8) | BS: rosca 92 %. BLT: rosca 81 %, cordón inferior 72 % | Verifica (memoria superada para la BLT; única para la BS) |
| Verificación de nudos (IDEA StatiCa) | 3 | 25 nov | AISC 360-22 LRFD | BLT + BS y BSR, geometría del 19–21 nov | BLT + BS: soldaduras 76,2 %, bulones 73,0 %. BSR: soldaduras 80,5 %, bulones 30,5 % | Verifica |
| BSR, brida de refuerzo | 5 | 15 nov | ISO 5049-1 método A | Analítico + FEM con filetes sólidos y pretensado | 66 % (filetes) | Verifica |
| Uniones V18 (FEM) | 0 | 18 nov | ISO 5049-1 método A | BLT con cajón y 5 nervios | Cordón larguero–placa 103 % con filete 5 | (memoria superada) |
| Bridas U4 y U5 | 0 | 16 nov | ISO 5049-1 método A | Placas A/B de ⅝″, 10 M20, 3 nervios | Nervios 92–99 %; cordón 95 % | (memoria superada) |

### Descartado y por qué
| Alternativa | Motivo |
|---|---|
| Cajón con 3 nervios de ½″ | Nervios 148 % (14 nov); no se pueden alargar, la BS queda a 2,5 mm |
| 3 nervios de 1″ / 5 de ½″ | Verificaban (84 % / 97 %); reemplazados por la base roscada, más simple |
| Tapones de soldadura en la base | No bajan el pico y agregan detalles de fatiga |
| Rosca de paso fino | Empeora la rosca (bulón más resistente) y no cambia los cordones |
| Agrandar la placa de la BLT hacia arriba sin cartela | Empeora: 135 % |

### Pendiente
- BLT con el patrón del 19 nov: solo verificada en IDEA. Falta la memoria analítica (iba a ser Rev. 1, con la BS).
- Rehacer rosca y bulones con M20×60 y F-36.
- Número real de pasadas para la fatiga del cordón inferior de la BLT (hoy 86–92 % del umbral).
- Pretensado controlado y superficies (rozamiento 0,30) en fabricación.

---

## 3. Nudos soldados y cartelas

### Definido hoy
- Regla de Fede: toda zona en contacto o con luz ≤ 2 mm se suelda (salvo juntas abulonadas). Filetes de 5 mm.
- Nudo de cabecera (U7): el encastre de la chapa bajo el ala del riel no se suelda y se dejan 2 mm de luz.
- Cruce diagonal–montante: soldado en todo el perímetro (solo en caras planas no verificaba).
- Fatiga: calidad de soldadura K3 con extremos achaflanados en las cartelas de las diagonales del nudo superior con rueda, y K3 en columna y transversal sobre el larguero inferior.

### Verificación
| Memoria | Rev. | Fecha | Norma que rige | Qué verifica | Uso máx. | Resultado |
|---|---|---|---|---|---|---|
| Nudos soldados (CIDECT 3), según el estado del 7 dic | 5 | dic | ISO 5049-1 + CIDECT 3 | Tubos directos, cartelas, tubos ranurados | Verifican: uniones en T ≤ 68 %, G5 72 %, G3 37 %, tubos ranurados ≤ 56 %, cruces verticales 53 % | **Dos chequeos abiertos** (ver abajo) |
| Verificación de nudos (IDEA StatiCa) | 3 | 25 nov | AISC 360-22 LRFD; fatiga ISO 5049-1 §7 | 10 nudos, 7 posiciones del carro | Soldaduras 80,5 %; deformación plástica 0,4 % (límite 5 %); pandeo ≥ 46 | Verifica a resistencia. Fatiga: 1,08 con K4 → 0,63 con K3 |
| Nudos U1, U2, U3, U7 (FEM) | 3 | 17 nov | ISO 5049-1 método A; AISC 360-22 J10 y K3 | Cordones por fuerza en garganta, punto caliente | U1 80 %, U2 41 %, U3 59 %, U7 86 % (gargantas ≤ 90 %) | Verifica. U7: tres pies de filete a 106–125 % de tensión local, tema de fatiga |
| Uniones V18 (FEM) | 0 | 18 nov | AISC 360-22 K3.2 | Cruces | 71 % | Verifica |

**Los dos chequeos abiertos de la Rev. 5 (cargas anteriores a V19):**
1. **Cara superior del larguero inferior 120×120, bajo las cartelas G8** (donde apoyan las diagonales). Como placa aislada da 138 % en 5 nudos. Tomando las dos cartelas juntas queda un par de 20,2 kN·m que CIDECT 3 no cubre. Salida: modelo de elementos finitos con V19 o refuerzo. IDEA StatiCa (Rev. 3) da ese nudo verificado con 58,7 %.
2. **Corte de la pared lateral en los cruces en X**, con lectura literal de la nota 1 de la tabla 3 de CIDECT 3: cruces de piso 50×50 106 % y cruce de las diagonales 110 %. Con la otra lectura de la nota el chequeo no aplica. Es una decisión de interpretación a tomar con Fede.

Ninguno de los dos es una falla confirmada: uno depende de las cargas nuevas y el otro de cómo se lee la norma.

### Descartado y por qué
| Alternativa | Motivo |
|---|---|
| Soldar el encastre chapa–ala del riel en U7 | Toma 68 kN en 20 mm: 215 %, pide un filete mayor que la chapa. Esa fuerza no hace falta para el equilibrio |
| Verificar con la envolvente de máximos | Combina máximos que no ocurren juntos (daba 144 % donde el caso real da 24 %) |
| Fatiga con envolvente entre los 16 nudos de un tipo | No es un ciclo real (daba 2,24 donde el nudo real da 1,08) |
| Pico de tensión nodal junto al cordón | Singular, no converge con la malla (532–765 MPa) |

### Pendiente
- Cerrar los dos chequeos de arriba con V19.
- Otros hallazgos del 7 dic: el cruce de diagonales está soldado en el STEP y no tiene nudo en RISA; el tubo 50×50 mide 4,8 mm en el STEP (IDEA lo tiene con 5,0); largo mínimo de cordón en tubos ranurados.
- Modelos de IDEA sin terminar: montante–riel, extremo superior con refuerzo, punta en voladizo. Desequilibrios de 10–14 kN en tres modelos.
- Fatiga local: extremos de ranura de tubos y esquinas de tubo (no verifican por punto caliente en el modelo de cordones sólidos del 21 nov); pies de filete del rincón de U7.

---

## 4. Método y cargas de verificación

### Definido hoy
- ISO 5049-1:1994 método A: las cargas de RISA ya llevan el coeficiente de cada caso; admisibles constantes: 239,4 MPa en chapas, 168,9 MPa en filetes. Son valores de F-24.
- Bulones M20 10.9 pretensados a 155 kN; corte admisible sin deslizar 33,2 kN por bulón y plano; tracción 63,84 kN.
- Criterio desde el 7 dic: ISO 5049-1 primero; después CIRSOC 301 / AISC 360 LRFD y Shigley como control. Una memoria por unión, analítica completa, FEA al final.
- Cordones: fuerza en la garganta por lado. Pies de filete: tensión de punto caliente. Piezas: percentiles lejos de los cordones.
- Fede corre los modelos de Code_Aster en su PC (los modelos grandes necesitan ≥ 32 GB).

### Evolución de las cargas
| Fecha | Fuente | Problema |
|---|---|---|
| 14–15 nov | Envolvente de carga móvil (6 pasos) | Máximos no simultáneos |
| 16–18 nov | Tres corridas simultáneas (carro al centro, derecha, izquierda) | No cubre la posición que gobierna en varias barras (cociente 0,29–0,77) |
| 21–25 nov | Modelo integrado, 7 posiciones, contrapeso 45 kN | Base de casi todo lo entregado |
| 7 dic | **V19, 14 corridas** | Vigente. Nada recalculado. Bloqueo: archivos de ≈ 75 MB |

### Descartado y por qué
| Alternativa | Motivo |
|---|---|
| Tomar los admisibles como F-36 y dividir otra vez por 1,5 | Doble coeficiente |
| Reparto de tracción por grupo rígido sin pretensado | Subestima 2 a 3 veces el bulón más cargado |
| Rozamiento en el contacto del FEM | No converge; el deslizamiento se verifica con la fórmula de ISO §6.3 |
| Bulones comunes en ojales para uniones con fatiga | ISO 5049-1 §6.2.2 no lo admite |

### Pendiente
- Recalcular todas las uniones con V19.
- Deslizamiento: hoy se compara 33,2 kN contra cargas ya mayoradas (lado seguro); definir el criterio coherente.
- Analítico contra FEM: en cordones cortos y rígidos el FEM da hasta el doble; en cordones largos coinciden.

---

## Fuentes (carpeta `claude/` del proyecto clásico)
`memoria-union-central-rev13.tex` · `memoria-union-central-fem-rev0.tex` · `memoria-rigidez-union-central-rev1.tex` · `memoria-uniones-testera-rev0.tex` · `memoria-uniones-v18-rev0.tex` · `memoria-bridas-rev0.tex` · `memoria-u6-bsr-rev5.tex` · `memoria-nudos-rev3.tex` · `memoria-verificacion-nudos-rev3.tex` · `estado-memorias-uniones.md` · `union-central-superior.md` · `union-central-llave-pasante.md` · `blt-conceptos.md` · `procedimiento-ranura-larguero.md` · `material-placas-sae1010.md` · `cargas-uniones-ml.md` · `plan-uniones-v18.md` · `metodo-fem-uniones.md` · `metodo-uniones-gussets.md`

No leído: el .tex de la memoria de nudos soldados Rev. 5 (no está en el proyecto; sus datos salen de `estado-memorias-uniones.md`).
