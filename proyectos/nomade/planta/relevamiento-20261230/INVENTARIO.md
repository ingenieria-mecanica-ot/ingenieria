# Planta 10.00: inventario de partida

30 dic 2026, PC LaurusFede. Solo lectura: no se escribió nada en G: para este inventario. STEP = archivo de intercambio 3D. «Light Weight» = configuración sin piezas chicas.

## Por qué es pesada
- Abre en **281 s**: 26379 componentes, 1775 documentos, 5261 fijos.
- **La CT Colectora (6282 componentes) está cargada dos veces:** suelta en la planta y dentro del puente 10.03.
- El redler también está dos veces: el STEP suelto (332) y el 10.06 dentro del carro.
- Más de la mitad de los componentes son del 10.03 - Scrapper (14349). El puente todavía usa las cintas viejas, no 10.07 ni 10.08.
- Sacar solo bulones no alcanza: las piezas chicas son cerca del 18 % de las caras. También pesan las rejillas, la cadena del tripper, la reja cubre-tripper y los pisos. *Porcentaje de un conteo parcial, con piezas livianas sin contar.*

## Estado por sistema
Tabla completa: `estado-sistemas.csv`. Material pieza por pieza: `piezas-material-color.csv`.

| Sistema | Componentes | Piezas distintas | Sin material | Fijos | Archivos con error |
|---|---|---|---|---|---|
| Container ventilación | 124 | 23 | 23 | 1 | 3 |
| Elevador, versión nativa parcial (30 suprimidos) | 17 | 9 | 9 | 0 | 0 |
| CT Colectora original | 6225 | 74 | 22 | 0 | 0 |
| CT Puente, nativa de Sur Técnica | 4161 | 155 | 50 | 781 | 0 |
| CT Puente R01, la de la planta | 4110 | 240 | 240 | 0 | 0 |
| 10.08 - CT Colectora | 6718 | 80 | 35 | 0 | 0 |
| 10.07 - CT Móvil | 4476 | 68 | 68 | 0 | 0 |
| 10.02 Torre | 89 | 9 | 0 | 0 | 0 |
| Container control | 24 | 9 | 9 | 1 | 0 |
| 10.01 Arco | 179 | 18 | 0 | 0 | 0 |
| 10.05 Antecámara | 808 | 12 | 5 | 0 | 0 |
| Chilindrina | 1980 | 153 | 153 | 1980 | 0 |
| 10.06 Redler | 344 | 65 | 14 | 344 | 0 |
| 10.03 Scrapper | 13940 | 431 | 182 | 0 | 0 |

- **Fijos:** componentes con «Fix», que las normas prohíben.
- Los containers, el arco, la antecámara y la torre son diseño nuestro (archivos de SolidWorks 2025); los demás vienen de Sur Técnica (SolidWorks 2020 o archivos «FLB»).
- Container ventilación: la «Caja de tomas ventilación» y la pieza `Toma3P+N+T` abren con errores.

## Última versión de cada entrega
Carpeta «ST + FLB» de Drive, por fecha de subida.

| Sistema | Última | Qué usamos hoy |
|---|---|---|
| Redler | Conjunto completo con anclajes **R02**, 10 dic | La planta usa el anterior, del 26 nov. El 10.06 es del 16 dic: no pude confirmar de qué revisión salió |
| CT Móvil | **REV L R01**, 12 dic | 10.07 sale de «CT MOVIL - REAL», que tiene otros módulos y empalmes |
| CT Colectora | REV K, 6 a 10 nov | 10.08 sale de esa |
| CT Puente | R01 (B852mm), 12 nov | La planta usa esa |
| Torre CT Puente | 11 nov | 10.02, diseño propio |
| Chilindrina | 4 nov | La planta no la tiene cargada |
| Elevador | 21 oct | La planta usa esa |
| Tripper | Solo documentos, sin 3D propio | Está dentro de CT Puente |

## Patrón de material y color de la CT Colectora
La original de Sur Técnica tiene material en 52 de 74 piezas: **no está completa**.

| Tipo de pieza | Material en la CT Colectora | Color (RGB, 0 a 1) |
|---|---|---|
| Estructuras, platinas, tambores | AISI 1020 | 0.78 0.76 0.74 |
| Chapa plegada, cobertores, soportes de rodillo | AISI 1010 laminado en caliente | 0.65 0.62 0.59 |
| Patas y riendas de ángulo | ASTM A36 | 0.65 0.62 0.59 |
| Ejes | AISI 1045 estirado en frío | 0.65 0.62 0.59 |
| Placa nodal del bastidor | 1023 chapa | 0.65 0.62 0.59 |
| Bulonería, rodamientos, soportes SKF, motor, piezas simétricas | Sin material | — |

## Numeración propuesta (provisoria)
| Hoy | Propuesta | Qué referencia cambia |
|---|---|---|
| 10.07 y 10.08 - Cintas | 10.06 - Cintas: .01 CT Puente (con tripper), .02 CT Móvil, .03 CT Colectora | Ninguna en 10.00 a 10.05: nadie las usa todavía |
| 10.06 - Redler (dentro de 10.04) | 10.07 - Redler | 77 archivos citados por el carro 10.04, el puente 10.03 y la planta |
| Elevador, sin código | 10.08 - Elevador | 1, en la planta |
| Chilindrina, sin código | 10.09 - Chilindrina | Ninguna |
| Containers, sin código | 10.10 - Containers: .01 Control, .02 Ventilación | 32, en la planta |

Dentro de 10.01 hay carpetas con códigos 10.02 y 10.03, y `V_Actual` está escrito de tres maneras. Hay 78 nombres de archivo repetidos entre carpetas vigentes.

## Prueba chica: elevador
En `C:\ingenieria\planta-20261230\salida\10.08 - Elevador`, con el método de las cintas. Guiones y tabla de nombres en `../ordenar/`.

- 33 piezas y 9 conjuntos. 180 de 180 piezas en su lugar (0 mm), 0 fijos, 0 con grados libres, 0 avisos; cuerpos, caras y volumen iguales.
- **Light Weight:** de 191 a 80 componentes, de 10627 a 7554 caras, regeneración de 1.7 a 0.5 s. Saca tuercas, arandelas, bulones y cáncamos de los soportes, fijaciones cónicas y los 79 cangilones, que quedan adentro.
- **Material:** 28 piezas por el patrón de arriba, a confirmar. Sin material: banda, base y tapa del soporte SKF, acople BR 110 y motorreductor WEG.

## Orden y tiempo
Referencia: las dos cintas se ordenaron en 2 h 13 min (24 dic, entre los dos commits). El elevador llevó unos 5 min de máquina.

| Orden | Sistema | Estimado |
|---|---|---|
| 1 | Elevador | Hecho |
| 2 | Containers: material, 2 fijos y la caja de tomas | 30 min |
| 3 | Chilindrina: 153 piezas, 148 conjuntos | 1 a 1.5 h |
| 4 | CT Puente con tripper: 240 piezas, 315 conjuntos | 2 a 3 h |
| 5 | Material en 10.07 y 10.08 | 30 min |
| 6 | Redler: 344 componentes fijos. Toca el carro 10.04 | 1 h, con permiso |

## Sin verificar
- De qué revisión de Sur Técnica salió el 10.06 - Redler.
- El reparto de caras por sistema con todas las piezas cargadas.
- Los materiales asignados: son del patrón, no de Sur Técnica.
