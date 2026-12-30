# Cambios del carro para la versión nueva del CAD

**CONTIENE SUPUESTOS A VERIFICAR:** modelo de cilindro sin definir para la compra y acero del perno Ø28, que entrega el fabricante del cilindro (S-CR63).

- **Base:** STEP V8 de pistones (28 dic 2026). Se trabaja sobre `V_Actual` según normas §11.6: la actual pasa a llamarse `V8`.
- **Alcance:** solo la configuración de **pistones**. La de tensores no se desarrolla (D-CR35).
- **Códigos:** los del CAD V8. Las piezas nuevas toman el siguiente número libre de su familia; los códigos «nuevo» de abajo son provisorios.
- **Cotas:** desde bordes, caras o ejes de agujeros vecinos. No hay coordenadas del ensamble.
- **Estado:** se puede dibujar todo. No se corta nada todavía: faltan la memoria y el control con IDEA StatiCa. Verificado con RISA V20 (carro) y V28 (dentro del puente).
- **Testera, garras, motores y bases roscadas:** los manda el hilo de la testera. Acá no se repiten.

## 1. Tubos
| Pieza | Hoy (V8) | Versión nueva |
|---|---|---|
| Todos los tubos 50×50 | 3.2 mm | **4.75 mm** (ya comprados, D-CR33). Los agujeros, largos y ejes no cambian |
| Todos los tubos 80×80 | 6.35 mm | No cambian (D-CR32) |

## 2. Travesaño nuevo entre los dos pivotes inferiores
Esquema: `esquema-travesano-pivote.png`.
1. Tubo 50×50×4.75 entre las caras interiores de los dos largueros 80×80 que llevan los pivotes (T80-02). Largo del tubo: 1126 mm, entre las dos placas de punta (1145 mm entre caras de largueros).
2. En cada punta, una placa de 75 (a lo largo del larguero) × 60 (alto) × 9.53 mm (⅜″), F-24, apoyada en la cara interior del larguero. El tubo termina contra las placas.
3. Eje del tubo a 70 mm del eje del perno del pivote, hacia la torre, y centrado en la altura del larguero.
4. Soldadura: filete de 6 mm en todo el borde de la placa contra el larguero, y de 5 mm en todo el borde del tubo contra la placa.

## 3. Pivote inferior (uno por lado)
Esquema: `../agarres-redler/inferior-horquilla-abulonada.png` (D-CR61). Contornos 1:1 con agujeros, en `../agarres-redler/dxf/`: origen en el eje del perno Ø40, eje Y a lo largo de la rama interior. Travesaño: `esquema-travesano-pivote.png`.
| Pieza | Hoy (V8) | Versión nueva |
|---|---|---|
| EN2, placa del redler | 15.88 mm F-24, con oreja y topes | 15.88 mm (⅝″) **F-36**, contorno nuevo `inferior-placa-del-redler-EN2.dxf`: sin oreja, con 4 agujeros Ø22 más. Los 4 agujeros al anclaje no se mueven y siguen con M20×70 (paquete de 31.76 mm) |
| EN1, placa que atraviesa el larguero | 15.88 mm | **12.7 mm (½″)** F-24, mismo contorno. La cara exterior queda donde está; se afina por adentro. La ranura del larguero acompaña |
| EN3, taco EN4 y nervios EN14 | Colocados | **Salen** |
| Perno Ø40 | Suelto | Ø40 × **68 mm**, suelto, sin soldadura, centrado en el paquete de 53.99 mm. Acero con Fy 225 MPa o más (S-CR24). Un anillo Seeger 40 × 1.75 (DIN 471) en cada punta, con 55 mm entre las caras interiores de las ranuras |
| Arandela nueva | – | Ø60 × 3.2 mm, agujero Ø40.5. **Una sola por pivote, entre EN1 y EN2.** Del lado de la rama interior no va: ahí quedan 4.6 mm libres |
| Rama interior, nueva | – | 15.88 mm F-36, `inferior-rama-interior.dxf`, con agujero Ø41 para el perno. Su cara queda a 22.23 mm de EN2, del otro lado de EN1 |
| Suplemento, nuevo | – | Una pieza de 22.23 mm (⅞″) F-24, 140 × 200 mm con esquinas R15, `inferior-suplemento.dxf`, entre EN2 y la rama interior. No se suelda |
| 4 bulones nuevos | – | M20×**90** 10.9 ISO 7412, tuerca ISO 7414 y 2 arandelas ISO 7416, agujeros Ø22, apriete 179 kN. Paquete de 53.99 mm, la punta asoma 10 mm. Tuerca del lado de afuera |
| EN5, EN6 y EN16 (topes y disco) | Colocados | **Salen** |

Luces para controlar en el armado, con el redler en todo el giro: 5.3 mm de la rama interior a la placa de anclaje del redler, 5.7 mm del suplemento a esa misma placa, 10 mm del suplemento a EN1 y 12.7 mm de la rama a la diagonal 50×50.

Superficies abulonadas (EN2, suplemento por las dos caras, rama interior y anclaje) sin pintura. En el montaje, en cada pivote, la luz entre EN1 y la rama interior tiene que superar en 1 mm o más la luz de la arandela del otro pivote.

Soldadura de EN1 en la ranura del larguero: filete de 6 mm en los dos lados de la placa, arriba y abajo del tubo, en todo el largo.

## 4. Cilindros Rexroth (uno por lado)
Plano: `soporte_cilindro_rexroth.pdf`. Contorno de EN7 a escala 1:1, en `../agarres-redler/dxf/`.

**STEP que valen, los dos del CDT3 MP1 80/36, carrera 100, vástago prolongado 105:**
- `CDT3-MP1-80-36-100-LY105-cerrado-539.stp`: 539 mm entre pernos.
- `CDT3-MP1-80-36-100-LY105-abierto-639.stp`: 639 mm entre pernos.

Los otros STEP de la carpeta (carrera 220 y montaje MP5) no se usan. Sale el cilindro Moro 70008. Horquilla del cilindro del lado de la torre; ojo con rótula del lado del redler. El recorrido del mecanismo se limita entre 539 y 639 mm con topes; no se hacen configuraciones de posición. Bocas de aceite hacia arriba en los dos cilindros. No hay traba mecánica (D-CR49).

**El modelo todavía se está cotizando: estas placas se dibujan, no se cortan hasta que se elija.**

### Agarre superior, en el redler
Esquema: `../agarres-redler/superior-horquilla-abulonada.png` (D-CR61). Contornos 1:1 en `../agarres-redler/dxf/`.

| Pieza | Hoy (V8) | Versión nueva |
|---|---|---|
| EN7 | 22.23 mm F-24 | 15.88 mm (⅝″) **F-36**, contorno `superior-placa-del-redler-EN7.dxf`: punta con redondeo R47, agujero Ø41 y 2 agujeros Ø22 nuevos, a 84 y 144 mm del eje del perno. Los 4 agujeros al anclaje quedan donde están. Bulones: 4 por placa, iguales a los de EN2, 16 en todo el carro: **M20×70 10.9 ISO 7412**, tuerca ISO 7414 y 2 arandelas ISO 7416, tuerca del lado de afuera, apriete 179 kN. Paquete de 31.76 mm, la punta asoma 12.2 mm (D-CR53) |
| Rama interior, nueva | – | 15.88 mm F-36, 80 mm de ancho, punta redonda R40 y agujero Ø41, `superior-rama-interior.dxf`. Termina a 174 mm del eje del perno, igual que el suplemento |
| EN6 (topes soldados a EN7) | Colocados | **Salen todos**, en los dos lados. Los 4 M20 al anclaje toman la fuerza solos: deslizamiento 0.60, corte 0.32 |
| Suplemento, nuevo | – | **Una sola pieza** de 31.75 mm (1¼″) F-24, 80 × 120 mm con esquinas R15, `superior-suplemento.dxf`, entre EN7 y la rama interior. Va de 54 a 174 mm del eje del perno: 4 mm libres al ojo del cilindro y 4 mm al nervio del anclaje. No se suelda |
| 2 bulones nuevos | – | M20×**95** 10.9 ISO 7412, tuerca ISO 7414 y 2 arandelas ISO 7416, agujeros Ø22, apriete 179 kN. Paquete de 63.51 mm, la punta asoma 5.5 mm. Tuerca del lado de afuera |
| Discos EN13 de arriba | Colocados | **Salen** |
| Perno | El de hoy | Ø40 × **78 mm**, suelto, a doble corte entre EN7 y la rama interior, centrado en el paquete de 63.51 mm. Un anillo Seeger 40 × 1.75 (DIN 471) en cada punta (D-CR52), con 64.5 mm entre las caras interiores de las ranuras |

- Las caras abulonadas de EN7, el suplemento (las dos) y la rama interior van sin pintura.
- El ojo del cilindro (28 mm de ancho) va centrado entre EN7 y la rama interior, con 1.9 mm libres por lado. Queda 3 mm más adentro que EN11; la rótula lo absorbe (0.32°).

### Agarre inferior, en la torre
| Pieza | Hoy (V8) | Versión nueva |
|---|---|---|
| EN11 | 15.88 mm, agujero Ø26 | Mismo espesor y contorno, agujero **Ø29** |
| Discos EN13 | Uno por lado del carro | Ø64 × 9.53 mm, **uno en cada cara de EN11**, agujero Ø29, soldados en todo el borde |
| Perno | El de hoy | Ø28. **No se dibuja aparte:** viene con el cilindro (Rexroth RE 17051, 2022-10, pág. 27, montaje MP1, nota 3) y ya está en su STEP, de 89 mm de largo, con su placa de retención atornillada a la horquilla y el engrasador en una punta. EN11 con sus dos discos entra en la separación de 40 mm con 2.5 mm libres por lado |

## 5. Placas y tapas
| Pieza | Hoy (V8) | Versión nueva |
|---|---|---|
| Cartela G6, diagonal con larguero (4) | 6.35 mm | **9.53 mm (⅜″)**, con el mismo plano medio. Los nervios N2 que apoyan en ella (6) se corren 1.59 mm hacia afuera, sin cambiar de tamaño |
| Demás cartelas G | 6.35 mm | No cambian |
| Bridas BR1-G (10) | 15.88 mm | **12.7 mm (½″)** F-24. Queda fija la cara contra la base roscada; las columnas 80×80 y los nervios N5, N6 y N7 se alargan 3.18 mm, y los 2 largueros con sus nervios, 4.73 mm. En el pie de la diagonal se alarga la cartela G16, no el tubo |
| Fondo del canasto CP2 | 6.35 mm | **4.76 mm (3⁄16″)** F-24 |
| Punta delantera de los dos largueros de los pivotes (T80-02) | Abierta | **Tapa colocada**, soldada en todo el borde |
| Puntas abiertas de los dos tubos 80×80 traseros, en la cartela G15 | Abiertas | **Tapa colocada**, soldada en todo el borde |

## 6. Redler
En el bastidor central hay 4 rodillos repetidos: los 04 a 07 ocupan el mismo lugar que los 08 a 11. Sale un juego (unos 51 kg). Aprobado por Fede (D-CR47); no cambia nada más del redler, que es de terceros.

## 7. Falta colocar en el CAD
Las soldaduras y los bulones de las bridas y de los agarres.

## Control al terminar
1. Exportar el STEP de pistones con el cilindro en 539 y en 639 mm.
2. Sin choques en las dos posiciones, y el travesaño a 30 mm o más del redler (medido en la V8: 37 mm).
3. Avisar en el hilo del carro para comparar pesos y ejes contra RISA.
