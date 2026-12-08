# Sistema de recuperación de arena: puente móvil y carro del redler

> Copia fiel del doc `claude/resumen-ejecutivo-puente-arena.md` del proyecto clásico "Laurus Fede", exportada el 8 dic 2026.

**Resumen para Dirección** · Federico Allegri · 3 de diciembre de 2026

---

## 1. Qué es

Es el equipo que recupera la arena de la pila de acopio de la planta de fractura y la manda al resto de la planta. Tiene tres partes que se mueven juntas:

1. **Puente móvil.** Una estructura metálica de 20,5 m de luz que se traslada a lo largo de la pila sobre dos rieles apoyados en el piso. Lleva encima la cinta transportadora.
2. **Carro del redler.** Va montado arriba del puente y se mueve a lo ancho, sobre su propio riel. Lleva el redler y un contrapeso.
3. **Redler** (equipo de un tercero). Una banda con cangilones que rasca la pila y carga la arena en la cinta del puente.

El puente avanza hacia la pila mientras el carro barre a lo ancho en recorridos en U. Los dos movimientos nunca se hacen a la vez.

| Dato de planta | Valor |
|---|---|
| Sistemas | **2 puentes con su redler**, enfrentados; cada uno barre media pila |
| Capacidad | Pila de 2.500 t; recuperación de 450 t/h en total |
| Ubicación | Dentro de una carpa de 40 × 30 m (sin viento ni lluvia) |
| Piso | Tosca compactada; no se excava ni se ancla nada |
| Operación | 24 h con paradas cortas. **Se desarma y se muda todos los meses** |
| Vida de diseño | 10 años, 13 locaciones por año |
| Montaje | Primero un sistema completo; el segundo, unos 30 días después |

---

## 2. Datos finales por sistema (por cada puente)

### 2.1 Puente

| Dato | Valor |
|---|---|
| Luz entre apoyos | 20,5 m |
| Altura de la estructura | 1,85 m |
| Construcción | **Dos mitades** que se abulonan en el centro. Para la mudanza se separan y viajan por separado |
| Peso de cada mitad | ≈ 3,3 t |
| Peso del puente armado | ≈ 6,6 t |
| Riel del carro, montado arriba | ≈ 1,1 t |
| Apoyos | Cada extremo se abulona a una **testera** (viga con 2 ruedas) que rueda sobre el riel del piso |
| Distancia de la punta del redler al piso | 30 mm de luz libre |

### 2.2 Traslación del puente (testeras)

| Dato | Valor |
|---|---|
| Testeras | 2, comerciales, de 80 t. Se compran armadas |
| Ruedas | 4 en total, de Ø300 mm |
| Motores | **4 × 7,5 HP (4 × 5,6 kW = 22,4 kW instalados)**, uno por rueda, con caja 1:30 |
| Potencia necesaria | ≈ 5 kW en marcha y ≈ 7,4 kW al arrancar: los motores sobran |
| Control | Variador de frecuencia con encoder para que las dos testeras avancen sincronizadas (el control lo hace otra empresa) |
| Velocidad | Máxima 25 m/min; operación real de 8 a 10 m/min |
| Carga por rueda | ≈ 9 t en operación normal y ≈ 11 t en el caso excepcional (punta del redler apoyada en el piso) |

### 2.3 Vía del puente (en el piso)

| Dato | Valor |
|---|---|
| Recorrido | 2 vías de 24 m |
| Riel | Riel de grúa A75 (DIN 536), ≈ 2,7 t por sistema |
| Base | **Durmientes cortos de hormigón** (1,08 m de largo, uno cada 0,35 m, ≈ 138 piezas de ≈ 175 kg), simplemente apoyados sobre la tosca. Sin excavación ni anclajes |
| Presión sobre el piso | 67 % de la admisible (el límite que fijamos es 70 %) |
| Costo de materiales | ≈ ARS 25 M por sistema (rango de 16 a 30 M), a confirmar con la cotización del durmiente a medida |

### 2.4 Carro del redler

| Dato | Valor |
|---|---|
| Redler (tercero) | ≈ 4,5 t |
| Estructura del carro | ≈ 0,6 t según el modelo de cálculo; el carro definitivo va a pesar algo más (a confirmar) |
| Contrapeso | **3,5 a 4,0 t**, en losas de hormigón que se pueden sacar o agregar para regularlo |
| Total del carro cargado | ≈ 8,5 a 9 t |
| Ruedas | 4 bloques Demag DRS 200 (Ø200 mm) |
| Motores | **2 × 0,75 kW** con freno, en las 2 ruedas del lado más cargado |
| Antivuelco | 4 garras que se enganchan al riel del puente |
| Velocidad | Máxima 25 m/min |

### 2.5 Pesos del conjunto en movimiento

| Componente | Peso aproximado |
|---|---|
| Puente | 6,6 t |
| Riel del carro | 1,1 t |
| Carro + redler + contrapeso | 8,5 – 9 t |
| Testeras, cinta y equipos | resto |
| **Total que mueve la traslación del puente** | **≈ 23 – 24 t** |

> Los pesos se cierran con los pesos de fabricación. La norma del equipo (ISO 5049-1) pide repetir la verificación si el peso real supera en más de 5 % al calculado.

### 2.6 Estado de la verificación

El puente y el carro **verifican según la norma internacional del equipo (ISO 5049-1)**, complementada con los reglamentos argentinos (CIRSOC). Se verificaron con el redler en 7 posiciones distintas, incluidos los casos excepcionales: choque contra la pila, punta del redler apoyada, rueda bloqueada y vuelco. El componente más exigido trabaja a dos tercios de su capacidad. También verifica la fatiga para la vida de diseño de 10 años.

---

## 3. Cómo se llegó al diseño actual

| Etapa | Período | Qué se definió |
|---|---|---|
| **1. Concepto** | Octubre | Puente tipo grúa con un carro arriba para el redler. Se evaluaron puentes con apoyos intermedios (orugas de miniexcavadora o ruedas sobre la tosca) para reducir la flecha. Se fijó que todos los accionamientos fueran eléctricos y que hubiera antivuelco en las dos traslaciones. El proveedor cambió el redler de cadena por uno de cangilones, lo que obligó a rehacer el modelo |
| **2. Configuración** | Fin de octubre | **Se descartaron los apoyos intermedios**: el puente apoya solo en sus dos extremos, sobre rieles. Es más simple, más confiable y más fácil de mudar |
| **3. Geometría y compras principales** | 1.ª quincena de noviembre | Se cerró la geometría (20,5 m de luz y 1,85 m de altura, la máxima posible) y el puente dividido en dos mitades para fabricarlo y transportarlo. Para las testeras se pasó de diseñarlas en casa a comprarlas: se eligió **la de 80 t**, que trae los 4 motores, y se verificó que alcanzan. Se optimizó la estructura con material que ya estaba en el taller y se bajó la caída de la punta del redler de 28 a 21 mm |
| **4. Desarme mensual** | 2.ª quincena de noviembre | Se diseñaron las uniones desmontables: la central entre las dos mitades y las uniones del puente a las testeras, todas abulonadas y pensadas para rearmar cada mes sin dañar la testera. Se verificó todo el conjunto con el redler integrado en 7 posiciones y se fijó la calidad de soldadura necesaria para la vida de diseño |
| **5. Rieles y carro** | Fin de noviembre | No se consiguen barras macizas del tamaño necesario en el país, así que **el puente va sobre riel de grúa A75**. El carro va sobre una barra de acero apoyada en el puente. El contrapeso pasó de acero a **hormigón regulable**, por costo. El carro se adaptó a los puntos de unión que propuso el fabricante del redler, que ya estaba fabricando |
| **6. Vía y planta** | Diciembre | Para apoyar la vía sobre la tosca sin excavar se compararon chapa continua y distintos durmientes. Se eligieron **durmientes cortos de hormigón**: es la opción más barata y la única que entra entre la cinta colectora y la pila. Se empezó a integrar el sistema en el layout de la planta (dos puentes, pila, colectora, carpa) |

---

## 4. Compras

| Ítem | Estado | Monto conocido |
|---|---|---|
| Testeras de 80 t (con motores) | Definidas | USD 37.220 + IVA por juego |
| Ruedas del carro Demag DRS 200 (4) | Definidas; hay que revalidar la oferta | USD 5.200 + IVA |
| Riel A75 | Cotizado (voestalpine) | — |
| Perfiles del puente y del carro | Orden emitida | — |
| Chapas cortadas con láser | Cotizadas | — |
| Durmientes de hormigón a medida | El proveedor los está desarrollando | ≈ ARS 25 M estimado (con fijaciones) |

---

## 5. Qué falta

1. **Cotización y desarrollo del durmiente a medida** de la vía del puente.
2. **Detalle final del carro y del contrapeso**, y su verificación tal como se va a construir.
3. **Apoyo de la cinta sobre el puente**: se está simplificando.
4. **Peso actualizado del redler** (el fabricante agregó estructura) y ajuste del contrapeso.
5. **Certificados de material** de ruedas y rieles (no se pueden hacer ensayos en obra).
6. **Topes de fin de carrera** y **secuencia de montaje y desmontaje** para la mudanza mensual.
7. **Pesos finales de fabricación** y planos para el taller.
