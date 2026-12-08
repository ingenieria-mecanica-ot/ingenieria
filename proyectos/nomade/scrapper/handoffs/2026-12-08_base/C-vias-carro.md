# C — Vías y carro del redler (Nómade › Scrapper)
Armado el 8 dic 2026 solo con los documentos del proyecto "Laurus Fede" (lista en "Fuentes"). Si dos documentos se contradicen, vale el más nuevo y se anota. Unidades SI.

**Palabras usadas**
- **Puente**: viga de 20,5 m que cruza la pila de arena y se traslada sobre dos vías apoyadas en el piso.
- **Redler**: elevador de cangilones inclinado 52° que saca la arena de la pila. Va colgado del carro.
- **Carro**: bastidor de tubos que lleva el redler y corre a lo largo del puente, sobre los perfiles HEB 120 del puente.
- **Colectora**: cinta que corre paralela a la vía del piso y recibe la arena.
- **Tosca**: suelo calcáreo compactado del piso. Admisible adoptado: 196,2 kPa (2 kg/cm²).
- **Rueda DRS 200**: bloque de rueda Demag de Ø200 mm, fundición nodular, con doble pestaña.
- **Garra antivuelco**: gancho abulonado a la testera del carro que queda bajo el ala exterior del HEB 120 y no deja que el carro se levante.
- **J1 / J2**: las cuatro uniones abulonadas carro–redler. J1 son las dos de arriba y J2 las dos de abajo, una por lado.
- **Casos I, II, III** (ISO 5049-1): operación normal, operación con acciones anormales y excepcional (choque, rueda bloqueada, punta apoyada).
- **Uso %**: solicitación dividida por resistencia. 100 % es el límite.

---

## 1. Vía del puente en el piso
### Definido hoy
- 2 vías de 24 m, riel A75 (riel de grúa DIN 536-1). Fede (8 dic): los 24 m continuos, a priori, porque al inicio hay un solo puente.
- Criterio de aceptación: todo al 70 % o menos.
- Cargas por rueda del puente: 100 kN de servicio, 153,8 kN de diseño, 10,6 kN de tiro a lo largo.
- Lugar disponible: 555 mm del riel hacia la colectora y 619 mm hacia la pila.
- **Opción recomendada (D1): durmientes de hormigón de 1080×260×260 mm cada 350 mm, sin anclajes a la tosca.** Costo 25,2 millones de ARS (rango 16,1 a 29,7).
- Condición crítica: la rueda no puede acercarse a menos de 1,0 m del extremo del riel (a 0,75 m el riel se levanta 5,1 mm).
- Otras que verifican, más caras: D2 durmiente 1080×260×220 cada 300 (26,3 M ARS); C1 chapa 750×1½″ empalmada con 18 anclajes (43,8 M); C2 chapa 1000×1¼″ (48,7 M); C3 chapa 1080×2″ a tope (68,7 M).
### Verificación
| Memoria | Rev | Fecha | Norma que rige | Qué verifica | Uso máx % | Resultado |
|---|---|---|---|---|---|---|
| Vía del puente, costos | 5 | 2 dic 2026 | ISO 5049-1 | D1: presión sobre la tosca | 67,0 | Verifica |
| ídem | 5 | 2 dic 2026 | ISO 5049-1 | D1: riel A75 a flexión | 67 | Verifica |
| ídem | 5 | 2 dic 2026 | ISO 5049-1 | D1: levantamiento del riel (0,62 de 1,4 mm) | 44 | Verifica |
| ídem | 5 | 2 dic 2026 | ISO 5049-1 | D2 / C1 / C2 / C3 (el mayor de cada una) | 62 / 68 / 69,9 / 62,5 | Verifica |
| Rieles y uniones | 2 | 25 nov 2026 | FEM 2.131/2.132 §4-2.4 | Contacto rueda Ø300 del puente sobre A75 | 93 | Verifica con condición (certificado de la rueda) |
| Vía integrada a la colectora (memoria superada) | 0 | 2 dic 2026 | ISO 5049-1 | I1 base corrida unida a los pies de la colectora: levantamiento | 136 | No verifica |
| ídem (memoria superada) | 0 | 2 dic 2026 | ISO 5049-1 | I2 viga HEB 220 entre patas: tosca bajo la pata (644 kPa) | 328 | No verifica |
| Vías, detalle (memoria superada) | 1 | 25 nov 2026 | ISO 5049-1 / FEM | A75 grapado sobre chapa 1000×¾″ con anclajes químicos | 93 | Superada: usaba tosca de 100 kPa y vías de 12 m |
### Descartado y por qué
| Opción | Motivo |
|---|---|
| Durmientes de 1400 a 2700 mm | Chocan con la colectora |
| Alejar la colectora | No se puede |
| Durmientes por debajo de la colectora | Tocan el retorno de la banda y entran en la pila |
| Durmiente excéntrico | Tosca al 111–140 % |
| Durmientes 1000/1080 cada 400 | 77–80 %, o levantamiento de 1,6 mm |
| Chapas de 1″ | 82–91 % por flexión transversal |
| Chapas de 1¼″ a 1½″ a tope | 70,04–80 % (no entran en el 70 %) |
| Vía integrada a la colectora (I1, I2) | I1 no evita el anclaje; I2 pide una zapata de 0,58 m² por pata |
| Chapa 1000×¾″ con anclajes químicos (Rev. 1 de detalle) | Reemplazada por la Rev. 5 de costos |
### Pendiente
- Precio del durmiente a medida y de los kits de fijación del riel (W14).
- Tiro a lo largo con el contrapeso de 40 kN.
- La flexión del durmiente la certifica el proveedor.
- Stock de chapa, si se va por una opción C.
- Ensayo de placa sobre la tosca: la memoria lo pedía; Fede dijo después que **no se hace**.
- Certificado de la rueda del puente: resistencia a tracción mayor a 600 MPa o dureza de 180 HB o más (con eso da 97 %; sin eso, 108 %).
- Supuestos S1 a S30 de la memoria Rev. 5, abiertos.

---

## 2. Riel del carro sobre el puente y sus topes
### Definido hoy
- Riel: **barra maciza cuadrada de 2¼″ (57,15 mm) de acero SAE 1045**, apoyada sobre el ala superior de cada HEB 120 del puente. Dos rieles de 20,5 m; 1 109 kg agregados por puente.
- Rueda DRS 200 con llanta de 65 mm: juego lateral total de 7,85 mm.
- **Vigente desde el 7 dic (posterior a las memorias): el riel tiene que ir sujeto, sin agujerear el ala del HEB ni el macizo.** La forma de sujetarlo está en estudio.
- Topes laterales (memoria del 2 dic): cuadrado macizo de ⅝″ × 200 mm acostado sobre el ala, cada 500 mm, a los dos lados de la barra, con 1 mm de juego; soldadura de filete de 7 mm de garganta del lado de afuera más las dos puntas, calidad especial. Topes dobles de 300 mm en la junta central del puente.
- **Contradicciones anotadas:**
  1. La memoria del carro Rev. 4 (26 nov) usa topes de planchuela 16×26×100, un pasador Ø30 en un agujero Ø32 de la barra y bulones M12 que atraviesan la barra en la junta. La de topes (2 dic) cambia los topes al cuadrado de ⅝″. Vale la de topes.
  2. El pasador y los M12 agujerean el macizo: quedan sin efecto por la regla del 7 dic.
  3. La memoria de topes supone la barra "apoyada sin soldar"; desde el 7 dic debe ir sujeta. Hay que rehacer la retención a lo largo y hacia arriba.
### Verificación
| Memoria | Rev | Fecha | Norma que rige | Qué verifica | Uso máx % | Resultado |
|---|---|---|---|---|---|---|
| Vía del carro (macizo + DRS 200 + garra) | 4 | 26 nov 2026 | FEM 2.131/2.132 §4-2.4 e ISO 16881-1 | Contacto rueda–riel, desgaste | 90 | Verifica si el certificado del 1045 da 510 MPa o más (si no, 105 %) |
| ídem | 4 | 26 nov 2026 | FEM / ISO 16881-1 | Contacto rueda–riel, carga máxima | 56 | Verifica |
| ídem | 4 | 26 nov 2026 | Criterio Demag (20 %) | Carga lateral en la pestaña | 66 | Verifica |
| ídem | 4 | 26 nov 2026 | ISO 16881-1 anexo A | Alma del HEB 120 bajo la rueda (local) | 30 | Verifica; falta sumar la tensión global |
| ídem | 4 | 26 nov 2026 | Equilibrio | Vuelco de la barra por la carga lateral | 47 | Verifica |
| ídem | 4 | 26 nov 2026 | AISC 360-22 | Barra en voladizo en la junta central | 23 | Verifica |
| ídem | 4 | 26 nov 2026 | ISO 12488-1 tabla 3 | Juego lateral contra tolerancia de trocha (±3 mm) | — | Entra en clase 1 |
| Topes de la barra de rodadura | 0 | 2 dic 2026 | ISO 5049-1 tabla 18 (fatiga) | Fatiga del ala del HEB junto al tope de ⅝″ | 70 | Verifica |
| ídem | 0 | 2 dic 2026 | CIRSOC 301 Ap. 3 (control) | Ídem, categoría E | 75 | Verifica |
| ídem | 0 | 2 dic 2026 | ISO 5049-1 | Soldadura del tope: estática / fatiga | 23 / 72 | Verifica |
| ídem | 0 | 2 dic 2026 | ISO 5049-1 | Tope anterior (planchuela 1″×¼″ de canto): fatiga del ala 112, soldadura 148 | 148 | No verifica |
| Carro: macizo 2¼″ (memoria superada) | 3 | 26 nov 2026 | FEM / ISO 16881-1 | Mismas cuentas que la Rev. 4; ala bajo la garra con patín de 200: 72 | 90 | Reemplazada por la Rev. 4 |
| Rieles y uniones | 2 | 25 nov 2026 | FEM 2.131/2.132 | Comparación de rieles para el carro | ver descartes | — |
### Descartado y por qué
| Opción | Motivo |
|---|---|
| Barra cuadrada de 2″ | Contacto 103–108 %: no verifica |
| Riel A45 | 117 % |
| Riel A55 | 96 %, 1,13 t más pesado y 21 mm más alto |
| Barra cuadrada de 60 mm | Verifica (86 %), pero deja 5 mm de juego y pide trocha de ±2 mm; queda de reserva si el 1045 viene sin certificado |
| Barras de 3″ | No hay laminadas |
| Tope de planchuela de canto | Fatiga y soldadura no verifican |
| Topes sacados del tubo 120×120×6,35 | Ninguno verifica |
| Tacos cruzados, planchuela acostada, esquina de tubo | Fatiga 135 % o 85 % sin margen |
| Grapas abulonadas | Agujerean el ala y estorban la garra |
| Soldar la barra al ala | El SAE 1045 no se suelda |
### Pendiente
- **Definir cómo se sujeta el riel** sin agujerear ala ni macizo (regla del 7 dic) y verificarlo.
- Certificado de colada del SAE 1045 (510 MPa o más) y de la rueda.
- Altura real de la pestaña de la DRS 200 (supuesta 15 mm) y radio de canto de la barra (supuesto 3 mm).
- Tensión global del HEB 120 bajo la rueda (del modelo RISA) para sumarla a la local.
- Aprobar dos interpretaciones de la memoria de topes: detalle de fatiga sin cordón del lado de la barra, y empuje aplicado a media altura del tope.
- Material del cuadrado de ⅝″. Placa y fuerza de choque de fin de carrera.

---

## 3. Carro del redler, testeras del carro y contrapeso
### Definido hoy
- Carro: reticulado de tubos cuadrados 80×80×6,35 y 50×50×4,8 mm sobre 4 ruedas. Entre ejes 2 500 mm a lo largo del puente; rieles a 1 500 mm entre sí.
- **Decisión 26 nov: el carro se adapta al redler** (el fabricante ya está fabricando). Los marcos laterales pasan de ±612,5 a ±730 mm del plano medio: así no choca ningún perfil.
- Testera (viga que lleva las dos ruedas de cada riel): cajón soldado de dos almas de ½″ × 280 × 3 200 mm, ala superior ½″ × 200; ruedas colgadas de 2 pasadores Ø35.
- Ruedas: 4 DRS 200 de la oferta Schoss n.º 17397 (2 libres, 2 motrices; USD 1 300 c/u + IVA; **vencida el 11 nov**). Carga por rueda: 46,7 kN característica, 51,5 kN en caso III, 66,6 kN de diseño.
- Garra antivuelco: chapa de 1″ con 4 bulones M20 10.9 en ranuras, patín de bronce de 300 mm bajo el ala del HEB, 5 ± 1 mm de juego. Fuerza 37,7 kN.
- Accionamiento: 2 motorreductores de 0,75 kW (uno por rueda motriz, lado pila), 25 m/min, reducción ≈ 35, eje estriado.
- **Contrapeso: de hormigón, regulable**, en un canasto colgado del carro del lado opuesto a la pila. Nominal 37,4 kN; rango 35,3–40,0 kN; tope 40,6 kN por la rueda. Mínimo para que no despegue ninguna rueda: 79,5 kN·m.
- Redler en el modelo: 45,0 kN propios más 6,9 kN de arena.
### Verificación
| Memoria | Rev | Fecha | Norma que rige | Qué verifica | Uso máx % | Resultado |
|---|---|---|---|---|---|---|
| Testera del carro (nota) | 0 | 24 nov 2026 | Tabla de selección Demag | Rueda DRS 200: grupo M6 75 (I–II) / 83 (III); M7 extrapolado 82 / 91 | 91 | Verifica |
| ídem | 0 | 24 nov 2026 | — | Cajón: 47 MPa; pasadores: flexión 145 MPa | — | Informado sin uso % |
| ídem | 0 | 24 nov 2026 | ISO 5049-1 tabla 14 | Bulones de la garra, corte 9,8 de 42,2 kN | 23 | Verifica |
| Vía del carro | 4 | 26 nov 2026 | ISO 5049-1 | Garra: deslizamiento | 36 | Verifica |
| ídem | 4 | 26 nov 2026 | AISC 360-22 | Ala del HEB bajo la garra, patín de 300 | 54 | Verifica (la Rev. 3 daba 52) |
| Contrapeso (nota) | — | 24–26 nov 2026 | Tabla Demag | Rueda con contrapeso nominal de 37,4 kN | 96 | Verifica |
| ídem | — | 24–26 nov 2026 | Tabla Demag | Rueda con 45 kN a 1 300 mm, punta apoyada | 101 | No verifica |
### Descartado y por qué
| Opción | Motivo |
|---|---|
| Contrapeso de chapa de acero | Costo (25 nov) |
| Marcos del carro a ±612,5 o ±660 mm | Chocan 12 y 6 perfiles con los anclajes del redler |
| Soporte de par "A40" de los bloques motrices | No se monta: el brazo del reductor reacciona en el alma |
| Rodillos guía laterales | Los bloques ofertados no traen los agujeros |
| Artefacto suelto "Testera del carro del redler" | Obsoleto; todo está en el artefacto único del carro |
### Pendiente
- **Rehacer el canasto del contrapeso** para los marcos a ±730 (propuesta: 1 336 mm de ancho, 6 losas de 1280×640×300, unos 38 kN), sin confirmar.
- Segunda corrida del modelo con el carro "como se construye" (marcos ±730, riel 57 mm más alto, garras, contrapeso 35 / 38 / 40 kN).
- La testera de la nota es Rev. 0 del 24 nov: no hay memoria formal de la testera del carro entre los documentos leídos.
- Revalidar la oferta de Schoss. Respuesta de Lentax por el reductor.
- Zona ATEX (atmósfera explosiva por polvo) sin clasificar; pedir declaración del reductor y motor certificado.
- Gálibo de la garra y del motorreductor contra el CAD; topes de fin de carrera.
- Peso actualizado del redler: el STEP nuevo tiene unos 430 kg más.

---

## 4. Uniones carro–redler (J1 y J2)
### Definido hoy
- Cuatro uniones abulonadas sobre la "cartela brida" del redler (chapa de ⅜″ debajo del canal lateral).
- El 7 dic el fabricante mandó la propuesta R01: una silla soldada y **un solo bulón M20 por unión. No se acepta: desliza.**
- **Propuesta nuestra (memoria Rev. 0 del 7 dic):**
  - Del fabricante, igual en J1 y J2: placa de 280×240×1″ con 4 agujeros Ø22 (200×100 mm), 2 escuadras nuevas de ⅝″, soldaduras de filete de 6 mm, silla acortada 9,5 mm.
  - Del carro, J1: chapa de ¾″ con 4 ranuras cortas 22×26; hace de pivote.
  - Del carro, J2: chapa de 1¼″ con 4 ranuras largas 22×50 en arco y 2 bulones M30 de empuje. Regula la altura girando el redler ±0,541°: ±34,7 mm en la punta.
  - Bulones M20 10.9 pretensados a 155 kN; unión por rozamiento, superficies sin pintar.
  - Regulación de altura solo mecánica.
- Cargas (especificación de interfaz): J1 hasta 45 kN en el plano y 5 kN normal; J2 hasta 65 kN y 45 kN (caso III, características).
- **Contradicciones anotadas:**
  1. La nota del contrapeso (26 nov) definía silla del carro con 4 bulones M24 8.8 sobre la placa de 200×200 del fabricante. El fabricante cambió esa placa en la R01: vale la memoria del 7 dic.
  2. El archivo de la especificación se llama "revA" y por dentro dice Rev. C (24 nov). La memoria la cita como Rev. A. Las cargas coinciden.
  3. La memoria corrige cálculos previos: el acero F-24 va con 225 MPa de fluencia (placa de 1″) y 340 MPa de rotura, no 370.
### Verificación
| Memoria | Rev | Fecha | Norma que rige | Qué verifica | Uso máx % | Resultado |
|---|---|---|---|---|---|---|
| Uniones carro–redler | 0 | 7 dic 2026 | ISO 5049-1 §6.3 | Propuesta R01 (1 M20): deslizamiento J1 97–110, J2 181–217 | 217 | No verifica |
| ídem | 0 | 7 dic 2026 | ISO 5049-1 §6.3 + factor de ranura CIRSOC 301 J.3.8 | Deslizamiento J1 / J2 | 32 / 72 | Verifica |
| ídem | 0 | 7 dic 2026 | ISO 5049-1 tabla 16 | Tracción por bulón | 53 | Verifica |
| ídem | 0 | 7 dic 2026 | CIRSOC 301 J.3.10 | Aplastamiento; distancias al borde | 8 | Verifica |
| ídem | 0 | 7 dic 2026 | ISO 5049-1 §5.3 | Flexión de la placa de 1″ del fabricante | 49 | Verifica |
| ídem | 0 | 7 dic 2026 | ISO 5049-1 §6.1 | Soldaduras de silla y escuadras / escuadras nuevas | 42 / 32 | Verifica |
| ídem | 0 | 7 dic 2026 | ISO 5049-1 §5.3 | Corte en la cartela brida de ⅜″ | 44 | Verifica |
| ídem | 0 | 7 dic 2026 | — | Flexión fuera de plano de la cartela brida | — | Sin verificar (elementos finitos) |
| ídem | 0 | 7 dic 2026 | Control de sólidos | Interferencias con el redler girado ±0,541° | — | Sin choques |
| Nota del contrapeso (superada en esto) | — | 26 nov 2026 | — | Silla con 4 M24 en J2: chapa de ¾″ | 59 | Superada por la R01 |
### Descartado y por qué
| Opción | Motivo |
|---|---|
| R01 con 1 M20 por unión | Desliza: 97–217 % |
| Placa del fabricante de ⅝″ apoyada solo en la silla | Flexión por encima del admisible |
| Placa de regulación intermedia "en serie" | No suma carrera: el mismo bulón cruza las dos placas |
| Ranura única de 22×76 | Fuera de la tabla del CIRSOC; queda como alternativa a decidir |
| Corredera en ventana (opción E) | Necesitaba los 4 M24 de la placa anterior |
| Silla con 4 M24 (26 nov) | El fabricante cambió la placa |
### Pendiente
- Elementos finitos de la cartela brida de ⅜″ con el STEP R01; si no verifica, pedir refuerzo.
- Carrera para el peor caso (+53 / −40 mm en la punta): lainas de ±25 mm entre testera y bastidor, o ranura fuera de tabla. Sin decidir.
- Aprobar tres interpretaciones: factor de ranura del CIRSOC sobre la ISO; admisibles del F-24 escalados; reparto de la fuerza normal entre bulones.
- Supuestos abiertos S1–S6: acero del fabricante F-24; cargas sin actualizar al peso de la R01; superficies sin pintura; contorno de las chapas del carro esquemático (falta el STEP del carro); filetes de 6.
- Elementos finitos de las chapas del carro y sus tubos, con el STEP del carro. Fatiga de las uniones. Revisión independiente: no hecha.

---

## Fuentes
Documentos del proyecto, carpeta `claude/`:
- `memoria-via-puente-costos-rev5.tex` (2 dic 2026)
- `memoria-via-integrada-colectora-rev0.tex` (2 dic 2026, superada)
- `memoria-vias-detalle-rev1.tex` (25 nov 2026, superada)
- `memoria-rieles-uniones-rev2.tex` (25 nov 2026)
- `memoria-topes-barra-rodadura-rev0.tex` (2 dic 2026)
- `memoria-carro-rev4.tex` (26 nov 2026)
- `memoria-carro-macizo-rev3.tex` (26 nov 2026, superada)
- `memoria-uniones-carro-redler-rev0.tex` (7 dic 2026)
- `especificacion-interfaz-carro-redler-revA.tex` (24 nov 2026)
- `testera-carro-drs.md` (24 nov 2026)
- `carro-redler-contrapeso.md` (24–26 nov 2026)

No salen de los documentos: la regla del 7 dic sobre el riel, el riel de 24 m continuos y el "no" al ensayo de placa (dichos de Fede).
