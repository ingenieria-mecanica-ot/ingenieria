# Carro del redler: método de croquis aplicado a las chapas de unión

28 dic 2026. Solo en la copia local `C:\ingenieria\carro-uniones-20261228\V_Actual`. La versión de producción en G: no se tocó.

## Qué cambió

1. **Croquis (punto 1).** Cada unión tiene su croquis maestro en el ensamble, con pocas medidas y con sentido. El contorno de cada chapa, los agujeros y la posición de la chapa se atan a ese maestro con relaciones. Sin «Fijar».
2. **Esquinas vivas donde hay cordón (puntos 2 y 7).** TT9, TT10, TT14, TT15, TV2, TV3, CP2, EN9, EN10 y EN11. La excepción quedó escrita en la regla BUL-6.
3. **Lateral izquierdo (punto 5).** N3 cae hacia adentro en los dos lados.

## Tabla por pieza

Cotas del croquis del contorno y de los croquis de posición de agujeros, antes y ahora. Volumen en mm³; una diferencia de hasta 2 mm³ es redondeo de las coordenadas viejas.

| Pieza | Contorno, antes / ahora | Agujeros, antes / ahora | Cambio de volumen | Esquinas |
|---|---|---|---|---|
| TT1 | 5 / 0 | — | 0 | igual |
| TT3 | 8 / 2 | — | 0 | igual |
| TT4 | 5 / 0 | — | +1 | igual |
| TT8 | 6 / 1 | 6 / 0 | 0 | igual (las de Fede) |
| TT9 | 5 / 0 | 4 / 0 | +3434 | 4 vivas |
| TT10 | 5 / 0 | 4 / 0 | +1758 | 4 vivas |
| TT12 | 6 / 1 | 1 / 0 | 0 | igual (las de Fede) |
| TT13 | 5 / 0 | 5 / 0 (rueda) | 0 | igual |
| TT14 | 5 / 0 | 8 / 0 (rueda y eje) | +93 | 4 vivas |
| TT15 | 9 / 1 | — | + las 2 esquinas | vivas |
| EN1 | 15 / 3 | 1 / 0 | +2 | igual |
| EN2 | 20 / 9 | 6 / 0 | 0 | igual |
| EN3 | 8 / 1 | 2 / 0 | −1 | igual |
| EN4 | 5 / 0 | — | 0 | igual |
| EN5 | 5 / 1 | — | 0 | igual |
| EN6 | 5 / 1 | — | 0 | igual |
| EN7 | 9 / 1 | 6 / 0 | +1 | igual |
| EN8 | 10 / 1 | 8 / 0 | 0 | igual |
| EN9 | 22 / 3 | 2 / 0 | +2077 | 5 vivas |
| EN10 | 18 / 3 | 2 / 0 | +1220 | 3 vivas |
| EN11 | 22 / 3 | 2 / 0 | +2077 | 5 vivas |
| EN14 | 8 / 1 | — | 0 | igual |
| CP1 | 4 / 0 | — | 0 | igual |
| CP2 | 5 / 0 | — | +220 | 4 vivas |
| TV1 | 8 / 1 | — | +1 | igual |
| TV2 | 5 / 0 | — | +25 | 4 vivas |
| TV3 | 5 / 0 | — | +29 | 4 vivas |
| TV4 | 7 / 1 | — | 0 | igual |
| TV5 | 5 / 1 | — | 0 | igual |

Las medidas que quedan en las piezas son radios de esquinas libres, el paso del cordón de TT3 y el resto de EN2.

**Sin convertir: 5 chapas de la testera** (TT2, TT5, TT6, TT7, TT11). La testera se rediseña completa en otro hilo. En TT13 y TT14 los agujeros de la garra tampoco se tocaron.

## Croquis maestros

| Ensamble | Maestros | Medidas principales |
|---|---|---|
| Cajón | sección, alas y laterales, elevación, planta | ancho interior 162; las caras salen de los puntos de las tapas y los laterales |
| Soporte Motor | unión TT15, ménsula del motor, placa del eje motriz, posiciones | TT8 260 × 320; bulones 160 × 155 |
| Enganche inferior | unión del pivote, pivote inclinado, topes EN6, nervios EN14, espesores | EN3 a 85 del pivote y a 30,5°; EN4 15 × 80; EN14 60 × 200 con punta de 80 |
| Enganche superior | placa superior, espesores | placa 200 × 260, bulones a 100, lóbulos Ø72 en los pasadores |
| Contrapeso | planta | CP2 1200 × 640; CP1 1100 × 600 |
| Tolva | lateral, soportes TV5, repisa TV4, espesores | TV2 370 y TV3 520 en horizontal; borde de TV1 a 10 de la cara de cada chapa |
| Piso Torre | contorno orejas, oreja alta | 74 de ancho (tubo de 50 + 12 por lado); extremos a 182 y 169,5 del nudo; lóbulo Ø72 |
| Lateral | contorno EN1 | 74 de ancho; extremo a 281,5 del nudo; lóbulo Ø100 |

## Decisiones de dibujo para revisar

- **EN9, EN10 y EN11.** Quedaron vivas las esquinas de los tres bordes donde topa un tubo de 50. El rincón entrante R6 se conservó: no lleva cordón, libra la punta del tubo horizontal.
- **EN1.** Tiene el mismo caso (la diagonal de 50 y el tubo de 80 topan en bordes con puntas redondeadas), pero no estaba en la lista y no se tocó.
- **N3 y N4.** Son chapas planas: del lado izquierdo es la misma pieza dada vuelta, sin pieza «-M». El módulo Lateral tiene dos configuraciones nuevas, «Pistones izquierdo» y «Tensores izquierdo», y Estructura usa esas en x = −612,5. Los ejes no cambiaron. N4 queda hacia afuera en los dos lados, a la espera de la respuesta sobre quitarlo.

## Controles

Carro completo, seis configuraciones, comparado con la copia previa al cambio (`scripts/control_final.py`).

| Configuración | Peso antes / ahora (kg) | Choques antes / ahora | Errores nuevos | Fijos |
|---|---|---|---|---|
| Pistones | 9115,76 / 9116,05 | 188 / 188 | 0 | 0 |
| Tensores | 9211,22 / 9211,55 | 188 / 188 | 0 | 0 |
| Recorrido | 9115,76 / 9116,05 | 188 / 188 | 0 | 0 |
| Recorrido mínimo | 9115,76 / 9116,05 | 188 / 188 | 0 | 0 |
| Recorrido actual | 9115,76 / 9116,05 | 188 / 188 | 0 | 0 |
| Recorrido máximo | 9115,76 / 9116,05 | 188 / 188 | 0 | 0 |

- Los choques son los mismos de antes, uno por uno (casi todos son tornillería y piezas comerciales). No hay ninguno nuevo.
- Quedan los 6 avisos que ya estaban, de la superficie importada del motorreductor Lentax y de los conjuntos que lo contienen.
- La diferencia de peso viene de las esquinas que ahora son vivas.
- Prueba de arrastre: al cambiar una medida de cada maestro, las chapas la siguieron y al volver quedaron igual.

### Errores míos que encontró el control, ya corregidos

1. **Seis mates sueltos.** Dos cilindros y cuatro tensores se apoyaban en el borde redondeado de EN7, EN8 y EN9, que cambió al redibujar la chapa. En «Recorrido máximo» los cilindros quedaban fuera de lugar y pisaban EN7 y EN13. Ahora se apoyan en el agujero del pasador, que tiene el mismo eje. Al rehacerlos no se movió ninguna pieza.
2. **N3 y N4 en «Tensores».** Al armar las configuraciones del lateral izquierdo quedaron activados también en «Tensores», donde el modelo original no los lleva. Se volvieron a suprimir.

## Pendiente

- Llevar los cambios a G:, cuando Fede lo indique. Al guardar, los ensambles también regrabaron piezas que no cambiaron: antes de copiar hay que separar las realmente modificadas.
- N4 y N1: quitarlos o no, a la espera de Fede.
- Tapa superior única, antivuelco y las 5 chapas TT sin convertir: van con la testera nueva, en otro hilo.
