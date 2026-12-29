# Revisión del CAD del carro, opción pistones (V8), 28 dic 2026

**Archivo:** `10.04 - Carro Redler - Pistones V8 2.STEP`, 105 766 449 bytes, exportado el 28 dic a las 21:08. Tiene el mismo tamaño que el de Drive (`V_Actual`). No se comparó por hash.

**Resultado: geometría limpia, no liberada para fabricar.** Fede dijo que la opción pistones es «por el que terminaremos yendo creo»: todavía no es una decisión firme.

## Medido en el STEP
- 777 pares de piezas vecinas (distancia mínima y volumen común): 0 choques entre piezas propias. Fuera del control: DRS 200, Lentax y el interior del redler.
- Ranuras: 0.5 mm por lado (CAR-10). Simetría completa. Ninguna pieza suelta: las que no se tocan están a 0.5 o 1 mm, para soldar.
- Contrapeso: 3 553 kg de hormigón (a 2 500 kg/m³) más la base de 38 kg, 35.2 kN.

## Qué cambiar
| N.º | Dónde | Hoy | Cambio |
|---|---|---|---|
| 1 | Pivote inferior: EN1, EN2, EN3, EN4, EN14, EP1 | EN2 5.43 y EN1 2.79 (NC-14, RISA V15) | Rediseño propuesto con travesaño (abajo). Placas de 25.4 y 28.58 mm: rechazadas por Fede |
| 2 | Cartela G6 (4) | 6.35 mm, 1.01 a fatiga | 9.53 mm, 0.46 (D-CR20) |
| 3 | Unión superior | Sin la traba mecánica de D-CR1 | Dibujar la de `memorias/regulacion-punta-cilindros/rev-0`: 2 planchuelas 2½″ × ½″ por lado con M20 en coliso, uso 0.58 por ISO. Falta acotar los colisos y el control por AISC (S-CR15); depende del plano del cilindro |
| 4 | Cilindro, EN7, EN11, EN13 | Moro 70008, pernos Ø25 | No cortar hasta tener el plano del cilindro |
| 5 | Nervio EN14 | 4.7 mm entre la arandela del M20 y el nervio | Sale con el cambio 1 |
| 6 | Bastidor central del redler | Rodillos 04 a 07 repetidos con 08 a 11, unos 51 kg | Quitar los repetidos |

Fede (28 dic 23:32) aceptó los cambios 2 a 6 y rechazó el 1: «no es posible usar una placa de 28.58 milímetros de espesor ahí».

## Pivote: travesaño entre los dos pivotes (aceptado, D-CR31)
- **Causa del 5.43:** las diagonales 80×80 empujan los pivotes hacia adentro (23 a 51 kN) y no hay barra entre ellos; el redler hace de puntal y ese empuje dobla EN2.
- **Propuesta:** tubo 50×50×3.2 de 1145 mm entre las caras interiores de los largueros, 70 mm detrás del eje del perno. EN2 15.88 F-36 sin EN3, EN4 ni EN14; EN1 12.7 F-24 (se afina por adentro); perno Ø40 soldado a EN2, arandela Ø60×3.2 entre placas y disco Ø60×6.35 soldado en la punta, con 6 mm de juego y sin carga. Espesores optimizados por pedido de Fede (28 dic 23:55: «Hay que reducir el costo que sea posible»).
- **RISA V17 Piston** (V16 más el travesaño TP1; `carro/v17_desde_v16.py`; corrida en DESKTOP-4L9MS8T con permiso de Fede, 0 errores, 74 combinaciones; la V16 no se tocó). El empuje sobre los pivotes baja de 51 a 6.1 kN; TP1 toma 26.8 a 59.1 kN de compresión.
- **Usos de barra V17:** M14 0.805 (era 0.664), M16 0.788 (0.649), TP1 0.788, M207 y M223 0.745. M14 supera por 0.005 el 0.80 de los diseños nuevos; verifica hasta 1.00.
- **Pivote con la V18, rígida y articulada** (`memorias/carro/pivote-v18/pivote.py`): resistencia: bulones 0.62, EN2 0.78, EN1 0.66, perno 0.78, cordón del perno 0.59. Fatiga (AISC 360-22 ap. 3): EN1 0.80, EN2 0.49, perno 0.28, bulones 0.07. El empuje lateral va por contacto en un solo sentido por pivote; con tuerca en los dos sentidos EN1 no daría a fatiga (0.88 en 15.88, 1.30 en 12.7). EN2 en F-24 da 1.33.
- **Otros espesores revisados:** cartelas G de 6.35 a 4.76 ahorra unos 10 kg y agrega un espesor: no conviene. Tubos 80×80 de 6.35 a 4.75 (24 tubos, 55 de 246 kg): Fede no lo quiso, quedan en 6.35 (D-CR32).
- **Falta:** revisión independiente y memoria. El Warning Log de RISA no se abrió.
- Reporte de la V17: solo en la PC, carpeta temporal `carro_v17`; hay que pasarlo a su lugar si Fede acepta la propuesta.

## Travesaño y placas con la RISA V18 (29 dic)
Se verifica con las dos versiones, rígida y articulada, y vale la peor. La revisión independiente se hizo el 29 dic, con un segundo control de las correcciones; aplicado lo que marcaron los dos:
- **Corte horizontal del larguero en los 70 mm entre el travesaño y el pivote** (`memorias/carro/pivote-v18/corte_larguero.py`): hasta 58.2 kN, por las caras ranuradas para EN1. Tubo 0.67 (G4) y 0.71 en la sección neta (J4-4), filetes z6 de EN1 0.71 sumando lo del pivote, pared junto a la ranura 0.76; fatiga 0.18 en el filete y 0.39 en el larguero (EN1 y la placa como accesorios soldados, categoría E). Larguero a axil y flexión en el travesaño 0.82 (H1-1), igual que en RISA: es tubo existente, límite 1.00.
- **La placa de 60 mm pasa 2.7 mm sobre cada esquina redondeada del 80×80** (cara plana 54.6): filete de 6 mm, con garganta de 3.1 sobre la curva; los 6 mm se miden sobre la placa y sobre la curva. La pared usa β = 60/80; con solo la parte plana daría 0.88 (V27).
- EN1 en F-24 y EN2 en F-36 con Fy 355; línea de flexión de EN2 al borde del cordón del perno.
- Sigue abierto: EN7 y EN11 a 12.7 (ancho efectivo del ojo, flexión fuera del plano, fatiga) hasta elegir el cilindro.
- **Travesaño contra el larguero** (`memorias/carro/pivote-v18/travesano.py`): hasta 60.3 kN de compresión. Directo contra la pared, el larguero da 1.25 y no verifica (208 MPa de compresión junto al travesaño, por equilibrio del tramo). Con una placa de 75×60×9.53 F-24 en cada punta: pared 0.67, placa 0.73, filete del tubo de 4.75 mm 0.78, filete de 6 mm de la placa 0.42; fatiga, con signo: placa 0.40, tubo 0.37, garganta del tubo 0.35, garganta de la placa 0.24. El tubo pasa a 1126 mm. La pared con placa usa las líneas de fluencia de K1/K4 con el contorno de la placa: interpretación, AISC 360-22 no trae una fórmula para esa placa.
- **Diagonales 50×50 M129 y M130 en EN1** (`memorias/carro/pivote-v18/punta_m129.py`): con axil y momentos, solape de 130 mm y filetes de 4.75. Gobierna el tubo ranurado, 0.67; EN1 0.23; fatiga 0.26.
- **Bridas y placas** (`memorias/carro/optimizacion-placas/bridas_y_cilindro.py`), con los momentos de extremo:
  - BR1-G de 15.88 a 12.7: flexión 0.49, fatiga de la placa 0.72, rosca del bulón a fatiga 0.32, garganta del filete 0.44, tubo 0.37, pie de las diagonales 0.19. Ahorra 8.7 kg.
  - Bases BR1-UT: UT1 a 22.23, UT2 y UT3 a 15.88. Barrido de rosca 0.07. Ahorra 18 kg; se define con la testera nueva.
  - Fondo CP2 de 6.35 a 4.76: flexión 0.45. Ahorra 9.6 kg; el contrapeso queda en 35.1 kN (mínimo 35).
  - EN7 y EN11 a 12.7: 0.52 y 0.34 a resistencia, sin fatiga ni bulones. Ahorra 5.7 kg; esperan el plano del cilindro.
  - Pivote, contando EN3, EN4 y EN14 que salen: 13 kg.
- **Cartelas G: quedan en 6.35**, y G6 en 9.53 con tapa en la punta delantera de los largueros M14 y M16. Cálculo en la rama `claude/project-thread-qa0yor` (PR 75, `DIAGONALES-CON-MOMENTO.md`): máximo 0.94, en la G9.
- Tubos 50×50 de 4.75 (D-CR33): el carro pesa unos 109 kg más que con 3.2.

## Control con el carro dentro del puente (RISA V27, pistones, 29 dic)
7 posiciones × 125 combinaciones; cada posición por separado. Scripts de `memorias/carro/pivote-v18/` con el argumento `V27`; datos en `esfuerzos_v27.json` (`extraer_v27.py`).

| Verificación | V18, carro solo | V27, en el puente |
|---|---|---|
| EN2 y perno, resistencia | 0.78 | 0.80 (0.802) |
| EN1, fatiga | 0.80 | 0.81 (0.806) |
| Pared del larguero bajo la placa del travesaño | 0.67 | 0.69 |
| Placa del travesaño | 0.73 | 0.76 |
| Filete del tubo del travesaño, cateto 4.75 | 0.78 | 0.83 |
| Filete del tubo del travesaño, cateto 5 | – | 0.79 |
| Larguero en el travesaño, axil y flexión (H1-1; tubo existente, límite 1.00) | 0.82 | 0.85 |
| Pared junto a la ranura, corte más pivote | 0.76 | 0.77 |
| Fatiga del larguero junto a EN1 | 0.39 | 0.45 |
| Puntas de M129 y M130 en EN1 | 0.67 | 0.73 |
| Cilindros, axil máximo ×ν | 58.6 kN | 60.7 kN |

- **Cambia una sola medida:** el filete del tubo del travesaño pasa de 4.75 a 5 mm. Supera en 0.25 mm el espesor del tubo (D-146): es una propuesta.
- EN2, el perno y EN1 pasan el margen propio de 0.80 en menos de 1 %; el límite de la norma es 1.00. No se cambian.
- Las bridas, el fondo del canasto, EN7 y EN11 no se repitieron con la V27. EN7 y EN11 se recalculan cuando se elija el cilindro.
- El control con la V27 no tuvo revisión independiente; el cálculo es el mismo ya revisado, con otros esfuerzos.

## Opción cilindros elegida (Fede, 29 dic 10:10; D-CR35) y CAD del Rexroth
- CAD del configurador, CDT3MP1/80/36/220, cerrado y abierto: `/mnt/project-files/scrapper/carro/cilindro-rexroth/`. Medido: 554 y 774 entre pernos; cuerpo 115 × 115; 34.5 kg; horquilla con luz de 40 y perno Ø28; ojo de 28 de ancho con perno Ø40. El modelo no está definido.
- Entra en el CAD V8 en todo el recorrido (606.4 a 660.7), con el eje en x del EN11: luz mínima 18 mm contra la diagonal T50-07 (`carro/cilindro_rexroth_en_cad.py`, cajas envolventes; sin mangueras ni bocas).
- Variante con ojo y rótula también en la base (CDT3MP5, CAD de Fede de las 10:16): 563 a 783 entre pernos, dos ojos iguales de 28 de ancho con perno Ø40, 34 kg. El largo sirve, pero queda a 2 mm de la diagonal T50-07 junto al perno de la torre, y ahí tendrían que ir las dos orejas, a los costados del ojo. La horquilla MP1 toma una sola placa (EN11) y deja 18 mm. Se propone MP1.
- Fede pasó los mismos cuatro CAD en SolidWorks (.SLDPRT, 10:18) y los dio como los correctos. Los pernos coinciden con los STEP en posición y diámetro (leído de la geometría Parasolid de cada archivo); están en la misma carpeta.
- El pistón va con carrera 220 y el catálogo da 210 como máximo por pandeo a 160 bar empujando: no empujar a esa presión (la bomba va limitada a 150 bar y el vínculo trabaja a tracción).
- **La traba al costado no sirve con un cilindro de Ø80:** el cuerpo de 115 aleja las planchuelas y el perno Ø28 da 1.49 a flexión. La memoria `regulacion-punta-cilindros` no lo verificaba.
- **Propuesta:** traba 95 mm por encima, con un M20 10.9 por punta en ovalado 22×50 (AISC tabla J3.3M; dos ovalados dan 56 mm y hacen falta 54.3). Deslizamiento 0.71 (J3-4). Cuentas y esquema: `carro/traba_separada.py`.
- **Falta de la traba:** RISA con la línea de fuerza corrida 95 mm (cambia el brazo al pivote); EN7, EN11 y sus bulones; sección neta, bloque y fatiga; EN7 toma más momento que hoy.

## Sin traba: el cilindro sostiene la carga (Fede, 29 dic 10:25; D-CR49)
- `carro/cilindro_sin_traba.py`, RISA V27, 1750 fuerzas de vínculo, cada posición por separado. Siempre tira (mínimo 24.8 kN ×ν). Sin ν: caso I 31.2 kN y 78 bar; caso III (III-5a) 50.5 kN y 126 bar. Límites del catálogo RE 17051: 160 bar nominal (0.79) y 57.6 kN en la rótula con carga alternada (0.88). Rango en el caso I: 4.8 kN (12 bar).
- Se bloquea solo la cámara anular; el otro lado queda abierto al depósito. Con los dos lados bloqueados, la dilatación del aceite sube la presión. Circuito: `carro/circuito_sin_traba.py`.
- Propuesta: carrera 100 y vástago prolongado 105 (LY): 539 a 639 entre pernos, `CDT3MP1/80/36/100Z3X/B11CFUMWYWWW LY = 105 mm`, aceptado por el configurador de Rexroth. El cilindro abierto es el tope de la punta. Reemplaza a LY 135 y LY 150, que se habían elegido sin mirar el piso: abiertos, la punta tocaba la tosca.
- Altura de la punta (`carro/altura_punta.py`): riel del carro a tosca 2609.1 mm (STEP «10.03 - Scrapper - Completo»), cangilón R 425.3 (esquema), flecha de RISA V27 Pistón en 3 de las 7 posiciones (gobierna centrado) y 3.0 mm de vía (S-009). Abierto 639: 86 mm sin cargas, 47 con peso y arena, 43 en servicio, 17 en choque (III-5a) y 10 en VU-III5a con sus factores. Tolerancias sumadas en contra: 15.5 mm; el choque queda en 2 mm y el vuelco no las cubre (−5).
- Los ±65 mm pedidos no entran hacia abajo: no hay piso. Hacia arriba quedan 220 mm.
- STEP de Rexroth del LY 105 (Fede, 29 dic 11:54), en `/mnt/project-files/scrapper/carro/cilindro-rexroth/`: 539.0 y 639.0 mm entre pernos, pernos Ø28 y Ø40, 27 kg. Puesto en el CAD V8 (`carro/cilindro_rexroth_en_cad.py <carpeta> LY105`) queda a 18 mm o más de toda pieza entre 539 y 639, sin contar válvula ni mangueras.
- **Medir antes de comprar:** altura real de riel a piso con la membrana, y el cangilón real. 1 mm de LY son 2.2 mm de punta.
- El catálogo recomienda 30 mm/s como velocidad mínima con el sello M y 1 mm/s con T o S. Con bomba de mano se está por debajo: consultar qué sello conviene para sostener carga.
- La fuerza no cambia de línea: no hace falta correr RISA otra vez.
- **Falta:** pérdida interna (S-CR46), modelo de la válvula, respaldo de los pernos y EN7, EN11, EN13, y la memoria `regulacion-punta-cilindros`, que todavía describe la traba.

## RISA con la testera propia: V19 del carro corrida (29 dic)
- La testera cerró con la garra y el soporte separados (D-CR41). STEP nuevos: conducida 306.8 kg, motriz 361.1 sin reductores; con 2 Lentax KL2 y motor (108.5 cada uno), 578.
- `carro/v19_desde_v18.py` cambia 8 líneas de la V18 Articulada: M2 y M4 pasan de 160×160×4.8 (1197 cm⁴) al cajón propio (3781 cm⁴ vertical, 2094 horizontal), y los pesos de rueda para dar 307 y 578 kg (el modelo tenía 323 y 457).
- No se modela: pared de 19.05 de las puntas, 8 mm del eje del cajón, excentricidad del reductor. El uso que RISA dé en M2 y M4 no vale.
- Corrida con permiso de Fede (12:21): sin errores, 74 combinaciones, eje fuerte de M2 y M4 vertical. Drive: `10.04-Carro Redler\RISA\V_Actual\V19_Piston`; la V18 pasó a `_Archivo`. Copia: `/mnt/project-files/scrapper/risa-v19-carro/`.
- V18 a V19, uso máximo: larguero M16 0.819 a 0.769, M14 0.796 a 0.753, travesaño TP1 0.626 a 0.525. Lo que más sube es la columna M21, de 0.153 a 0.164.
- Reacción por rueda (con ν): lado motor 68.07 a 68.88 kN (I-1e); lado libre 19.19 a 18.95. Mayor cambio en una combinación: 1.39 kN.
- Uniones con los scripts de la V18 y esfuerzos de la V19: pivote sube 0.01 como máximo (EN1, 0.66 a 0.67 en el barrido); travesaño, corte del larguero, punta de M129 y bridas iguales o más bajos; cilindro 58.5 kN en las dos. Es un control, no la memoria.
- Puente: la V27 no incluye la testera propia. Falta decidir si se corre otra vez.

## Sin verificar
- La memoria del pivote, el travesaño, las bridas y las cartelas con la V18, y su control con IDEA StatiCa. El tramo de 70 mm entre el travesaño y el pivote es más corto que el alto del tubo: es el primero a controlar.
- La interpretación β = 60/80 en la pared del larguero (con solo la cara plana, 0.88 con la V27): la define Fede.
- La placa del redler donde se abulona el carro (Tercero). Soldaduras, bulones y tapas de tubo no están en el STEP.
- La testera del STEP es la vieja: se rediseña en su hilo.

V16 contra V15: los esfuerzos del pivote, los cilindros y las barras vecinas son prácticamente iguales, así que el diagnóstico del pivote y el cambio 2 siguen valiendo.
Imágenes: `/mnt/project-files/scrapper/carro/revision-v8/`.
