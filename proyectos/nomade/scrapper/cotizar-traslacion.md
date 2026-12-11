---
name: Scrapper — lo que falta cotizar (vía, topes, traslación del carro)
description: Lista para pedir precios del cierre del puente y la traslación del carro, con especificación y origen de cada dato (11 dic 2026)
---
# Lo que falta cotizar — puente y traslación (11 dic 2026)

**Estado:** propuesta para cotizar. Todo cálculo citado está **a verificar** hasta pasar la revisión independiente y la del responsable. Cargas: RISA V19_V2 (contrapeso 35 kN).

## 1. Puente (en producción): lo que falta comprar o fabricar

| # | Ítem | Cantidad | Especificación | Origen |
|---|---|---|---|---|
| 1 | Topes de fin de vía (fabricación propia) | 4 (uno por riel en cada extremo) | Por tope: placa base 400 × 420 × 1¼″; 2 barras de mordaza 400 × 60 × 1¼″; 2 calces 400 × 20 × ½″; 2 postes trapecio (base 250, cabeza 80, alto 225) × 1¼″; 2 tacos 100 × 100 × 1¼″. Todo F-24, oxicorte, filetes de 8 mm K3. | Memoria `memorias/topes-fin-via-puente/rev-0`; artefacto https://claude.ai/artifact/GR5REVVaoha6VRBC8yt4hH |
| 2 | Bulonería de los topes | 16 juegos por montaje | M20 × 110 clase 10.9, tuerca 10, 2 arandelas templadas; pretensado 155 kN con llave calibrada (610 N·m según ISO tabla 14, K del lote a certificar). Bulonería nueva en cada mudanza (criterio antiaflojamiento, 10 dic). | ISO 5049-1 §6.3 |
| 3 | Riel A75 de la vía | 2 × largo de vía + topes (el tope ocupa 400 mm detrás de la testera) | DIN 536-1 A75, 56,2 kg/m; grado 690 u 880 a fijar en la orden (DIN §4.1). Extremos: el tope necesita un tramo sin durmiente de 450 mm con 60 mm libres bajo el patín. | Rueda–riel del puente Rev. 6 |
| 4 | Durmientes de hormigón con insertos W14 | D1: 2,86 por metro de riel (cada 350 mm); D2: 3,33 por metro (cada 300 mm) | D1 1080 × 260 × 260; D2 1080 × 260 × 220. Ambas verifican con el límite de tosca de 80 % (D-41); la elección es de costo. | Vía del puente Rev. 6 (cargas V19; con V19_V2 las cargas bajan 3–5 %) |
| 5 | Grampas del riel A75 (W14) | 2 por durmiente | Del mismo distribuidor del durmiente. | D-41, hilo Antivuelco |

**Pedir al proveedor de la testera del puente (no es compra):** espesor de las paredes y de la chapa frontal, y confirmar que nada sobresale de la cara frontal frente a los tacos del tope (S1 de la memoria del tope); entre ejes real (STEP 2594 mm, RISA 3000 mm: S-023); Rm certificado de la rueda (S5).

## 2. Carro del redler (en diseño): traslación

Cargas de rueda del carro con V19_V2, sin ν (vínculos M508–M511): caso I 47,1 kN (Pmean,I = 43,2 kN, FEM 4-2.4.1.1); caso II 49,5 kN; caso III 59,1 kN; servicio 45,7 kN. En el caso II una rueda baja a 1,0 kN (casi se despega con contrapeso de 35 kN).

| Opción de rueda | Lectura de la tabla del fabricante | FEM §4-2.4.1 (2) sobre □2¼″: b = 53,2 mm, pL = 5,0 MPa, C1 a 20 m/min, C2 = 0,9 (T7), sin ν, a verificar |
|---|---|---|
| Demag DRS 200 (base actual) | — | ≈ 91 % a desgaste (D 200; la Rev. 4 con V19 daba 88 %) |
| FORVIS cabezal Ø250 | 7400 kg (72,6 kN) sobre ASCE 40; 10 300 kg sobre ASCE 60 (CMAA 70, 262 BHN) | ≈ 71 % a desgaste (D 250) |
| FORVIS cabezal Ø160 | 4600 kg (45,1 kN) sobre ASCE 40: no alcanza para 47,1 kN; 6500 kg sobre ASCE 60 | ≈ 116 %: no verifica |

**Recomendación preliminar:** cabezal FORVIS Ø250, si la garganta acepta la barra □2¼″ (57,15 mm). Es la opción con más margen.

**Riel del carro: barra □2¼″ o ASCE 60.**
- Peso: la barra pesa 25,6 kg/m (57,15² × 7,85 kg/dm³). El ASCE 60 pesa 60 lb/yd = 29,8 kg/m. Son +4,2 kg/m, unos +0,18 t por puente con dos rieles de 21,8 m. El descarte por peso (DESCARTES: A55 o A45, +1,35 t) no aplica igual.
- Lo que resolvería: el ASCE tiene patín, así que se sujeta con grampas comerciales sin agujerear ni soldar. Hoy la grapa de la barra sigue sin resolver, porque la banda del DRS 200 cubre toda la cara superior.
- Lo que cambia: el riel es más alto que la barra (dimensiones del ASCE 60 a confirmar con FORVIS o el proveedor del riel). Cambia la altura del carro y la garra antivuelco.

**Datos a pedir a FORVIS con la cotización del carro:**
1. Ancho de garganta y pestañas de la rueda Ø250 (y Ø160): ¿acepta la barra cuadrada de 57,15 mm con cantos vivos?
2. Material y dureza de la rueda (la tabla dice 262 BHN), y si su carga admisible vale para cabeza plana.
3. Diámetro de banda real, entre ejes, motorreductor para 20 m/min, freno y variador.
4. Si prevén garra antivuelco o topes con paragolpes en el cabezal.
5. Dimensiones del ASCE 60 que usan (alto, cabeza, patín) y su grampa.

## 3. Cotización FORVIS Z10710 (10 dic 2026) — lo que dice

Testeras B 3650: 40 t, trocha 24 m, entre ejes 3600 mm, 20 m/min, motores 2 × 2 HP, CMAA 74 clase C, freno a disco, ruedas 180–255 HB, FEM 1Am, carga máxima por rueda 26 000 kg, **ruedas para vía de 50 mm**. Precio U$S 20 500 + IVA; oferta válida 10 días (hasta el 20 dic). Sin memoria de cálculo ni fines de carrera.

Es una testera de puente: no sirve para el carro del redler, y para el puente actual no encaja con el riel A75 (cabeza de 75 mm). Falta saber para qué se pidió.

## 4. Pliegos para pedir cotización a FORVIS (11 dic 2026)

Pedido de Fede: la Z10710 sirvió de referencia para futuros puentes (la de 80 t costó 37 kUSD + IVA y la B 3650 de 40 t, 20,5 kUSD + IVA). La B 3650 admite 26 t por rueda y la nuestra lleva 15 t con ν, así que podría alcanzar una testera más chica. Hay que pedirla con estos datos y que el proveedor declare norma, clase y grupo. Norma: rige FEM 2.131/2.132 para la rueda–riel. CMAA 70/74, la norma de FORVIS, entra solo como control si Fede la consigue.

### 4.1 Testera del puente (próximos puentes)
| Dato | Valor | Origen |
|---|---|---|
| Carga máxima por rueda para compra | 15 t (valor con ν, decisión de Fede del 10 dic) | Memoria del proyecto |
| Carga máxima por rueda sin ν: caso I / caso III / servicio | 96,4 / 118,9 / 93,8 kN | RISA V19_V2, rueda N392 |
| Carga media FEM, caso I | 82,7 kN | Rueda–riel Rev. 6 |
| Levantamiento máximo de una rueda (vuelco) | 9,2 kN | RISA V19_V2 |
| Fuerza de traslación del puente sin ν: caso II / caso III | 15,6 / 27,3 kN | Motores Rev. 1 |
| Adherencia requerida | μ = 0,12 (4 ruedas motrices) | Motores Rev. 1 |
| Velocidad | máxima 25 m/min con variador; trabajo 8–10 m/min | Registro 12 nov |
| Horas de traslación en la vida | 3322 h (clase T5 de FEM, 10 años); 1661 h con 5 años | Rueda–riel Rev. 6 |
| Trocha (entre rieles) | 20 626 mm | RISA |
| Riel | A75 (DIN 536-1), cabeza 75 mm | — |
| Entre ejes | a definir con el proveedor (la actual: 2594 mm en el STEP) | S-023 |
| Pedir que declaren | norma y clase (CMAA), grupo FEM, carga admisible por rueda y dureza, Ø de banda, freno, rendimiento de la transmisión, par de arranque o límite del variador | — |

### 4.2 Cabezales del carro del redler
| Dato | Valor | Origen |
|---|---|---|
| Carga por rueda sin ν: caso I / caso II / caso III / servicio | 47,1 / 49,5 / 59,1 / 45,7 kN | RISA V19_V2, vínculos M508–M511 |
| Carga media FEM, caso I | 43,2 kN | Cálculo del 11 dic |
| Carga mínima de una rueda en operación | 1,0 kN (caso II, contrapeso 35 kN): lleva garra antivuelco | RISA V19_V2 |
| Velocidad | 20 m/min | D-43 |
| Horas de traslación | 15 088 h (T7, 10 años); 7544 h (T6, 5 años) | Rueda–riel del carro Rev. 4 |
| Riel | barra cuadrada □2¼″ (57,15 mm) SAE 1045, cantos vivos, sobre HEB 120 | D-42 |
| Rueda propuesta | Ø250 (preliminar FEM 71 %); Ø160 no verifica | Sección 2 |
| Pedir | garganta para la barra de 57,15 mm (nota 4.3 de los cabezales: «diferentes tamaños de riel»), dureza y material de la rueda, carga admisible sobre cabeza plana, motorreductor y freno para 20 m/min, entre ejes mínimo, peso del cabezal | — |
