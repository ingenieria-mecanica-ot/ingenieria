# Planta Nómade: choques entre sistemas y espacio disponible

**Hoy la planta no entra completa: hay 8 problemas.** Tres son del corredor donde se juntan la CT Colectora, la CT Móvil y las patas de los arcos. Tres son de altura o de abertura de la carpa.

CONTIENE SUPUESTOS A VERIFICAR (ver «Qué se midió»). Las propuestas son geométricas: ninguna tiene cálculo estructural.

Tablas: `problemas.csv` (medida y piezas de cada problema) y `luces.csv` (luz mínima entre vecinos).

## Problemas y propuesta para cada uno

| N.º | Problema | Medida | Propuesta | Qué más arrastra |
|---|---|---|---|---|
| 1 | La CT Móvil choca con el arco 1 al avanzar el puente | Avance libre: 5739 mm. Lo primero que toca es el motor del cabezal | Vano en la pata de los dos arcos, del lado de la CT Colectora: de Z 10 784 a 12 250 y 3.6 m de alto | Rediseño y cálculo de esa pata. Mientras tanto, tope de avance del puente en 5.6 m |
| 2 | La CT Colectora atraviesa la pata de los dos arcos | Entra 502 mm en la pata | El mismo vano del problema 1 | Entre la vía y la pata quedan 608 mm y la cinta ocupa 1260 mm: correrla no alcanza |
| 3 | La CT Colectora atraviesa la cabecera cerrada de la carpa | Sale 5858 mm de la cara interior | Pasamuros en la cabecera, de 1560 mm de ancho x 1150 mm de alto | Lo define el proveedor de la carpa |
| 4 | El cabezal del elevador se pasa del techo | Capota 424 mm y motorreductor 182 mm, en vertical | Levantar la carpa 600 mm sobre un zócalo perimetral | Anclajes, viento y cierre del zócalo |
| 5 | El tripper y su mando, en la CT Puente, se pasan del techo | Mando 386 mm y deflectores 344 mm, en vertical | La misma suba de 600 mm: quedan 214 mm sobre el mando | Igual que el 4 |
| 6 | Containers y antecámara no entran en la abertura | Ocupan 20 437 mm y la abertura tiene 19 845: faltan 592 mm. El de ventilación entra 645 mm en la jamba | Pedir la abertura del lado control de 20 700 mm. Correr el container de ventilación 750 mm hacia el lado del elevador (-X) | La suba de 600 mm también libra el borde sobre containers (190 mm) y antecámara (527 mm) |
| 7 | La CT Colectora pisa los durmientes y la rampa del container de control | 70 mm en el primer durmiente; pata sobre la rampa, 109.5 x 381 mm. La rampa queda 839 mm debajo de la cinta | Correr la cinta 100 mm hacia el container y cortar la rampa 1050 mm | El vano del problema 2 se corre los mismos 100 mm |
| 8 | El carro, en el extremo de su carrera, no pasa bajo los arcos | Se superponen 1146 mm a 4550 mm de altura | Enclavamiento: centro del carro a no más de 8000 mm del eje mientras el puente cruza un arco | Unos 1.2 m menos de alcance por lado, solo en esa franja |

**Recomendación:** resolver primero el vano de los arcos (1 y 2) y la suba de la carpa (4, 5 y parte del 6). Son dos cambios y alcanzan a cinco problemas.

## Espacio disponible

- **Arena del modelo:** 27.66 m x 19.50 m y 7.28 m de alto. Llega a 109 mm de los durmientes y a 1057 mm de la cabecera.
- **Puente estacionado:** la arena se mete 2583 mm por debajo del puente donde está hoy.
- **Altura:** quedan 2079 mm entre la cresta y la estructura de la CT Puente. El requisito R-11 pide una pila de 9.90 m, que no entra debajo de esa cinta (9354 mm).
- **Vecinos muy justos, sin choque:** CT Puente y arcos 3 y 4 mm (apoyo); elevador y chilindrina 3 mm; torre y CT Puente 20 mm; antecámara y container 35 mm; CT Puente y elevador 41 mm; antecámara y chilindrina 52 mm.
- **Fuera de la carpa:** CT Colectora 5858 mm; chilindrina, antecámara y containers salen por la abertura lateral.

## Qué se midió, qué es supuesto y qué no se controló

**Medido:** geometría de G: del 31 dic 2026, planta completa. Choques quietos con sólidos; carpa, luces y recorridos con las mallas de las piezas, en grilla de 20 mm para los recorridos.

**Supuesto, a confirmar:**
- El puente termina a 250 mm del extremo del riel, igual que hoy. La vía del modelo tiene 12 m; el requisito R-15 da 24 m de playón.
- La carrera del carro es la de R-13 (18.04 m, de -9247 a +8791 mm), con el centro del carro en la mitad de su caja.
- La carpa es la malla del modelo, sin deformación por viento ni por presión.
- Las medidas propuestas del vano, el pasamuros y el zócalo salen solo de la geometría.

**No controlado:**
- El tripper de la CT Puente en otras posiciones de su recorrido, y el de la CT Móvil corrido.
- La tornillería y las piezas interiores que la configuración «Light Weight» de cada sistema no muestra.
- Cuatro piezas de los soportes SKF SNL 524-620 del carro, que no dan malla.
- El par tolva del elevador / soporte SNL 524 de la chilindrina: la intersección de sólidos falló; por malla hay 3 mm.
- La arena contra los arcos y el carro contra la CT Colectora en todo el recorrido del puente.
- Pasillos de circulación de personas: falta que se defina el ancho mínimo.
