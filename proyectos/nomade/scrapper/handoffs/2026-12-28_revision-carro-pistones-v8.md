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
- **Pivote con la V17** (`memorias/carro/pivote-v17/pivote_v17.py`): resistencia: bulones 0.62, EN2 0.78, EN1 0.66, perno 0.78, cordón del perno 0.59. Fatiga (AISC 360-22 ap. 3): EN1 0.80, EN2 0.49, perno 0.28, bulones 0.07. El empuje lateral va por contacto en un solo sentido por pivote; con tuerca en los dos sentidos EN1 no daría a fatiga (0.88 en 15.88, 1.30 en 12.7). EN2 en F-24 da 1.33.
- **Otros espesores revisados:** cartelas G de 6.35 a 4.76 ahorra unos 10 kg y agrega un espesor: no conviene. Tubos 80×80 de 6.35 a 4.75 (24 tubos, 55 de 246 kg): Fede no lo quiso, quedan en 6.35 (D-CR32); la V18 no se corrió.
- **Falta:** soldadura del travesaño y pared del larguero, revisión independiente y memoria. El Warning Log de RISA no se abrió.
- Reporte de la V17: solo en la PC, carpeta temporal `carro_v17`; hay que pasarlo a su lugar si Fede acepta la propuesta.

## Ahorro en placas (29 dic, PRELIMINAR con esfuerzos V15; se rehace con la V18)
Cálculo: `memorias/carro/optimizacion-placas/`. Tubos 50×50 de 4.75 (D-CR33): el carro pesa unos 109 kg más.
- **Cartelas G: quedan en 6.35, no se afinan.** Sin momentos de punta daban hasta 0.65 en 4.76, pero ese cálculo anula los momentos de las diagonales (D-107, decidido para el puente) y en el carro no corresponde. Con ellos (hilo de la rama `claude/project-thread-qa0yor`, `memorias/carro/lib/momentos.py`, RISA V16) en 4.76 la G3 da 1.53, la G7 1.21 a fatiga y la G9 0.94. La G6 en 9.53 no verifica con nudo rígido; articulando la flexión de costado de M169 a M172, M238 y M239 da 0.99 (criterio sin aprobar por Fede). También pide 4 tapas soldadas en puntas de tubo. Se rehace con la V18.
- Bridas BR1-G de 15.88 a 12.7: flexión 0.48. En 9.53 da 0.86. Falta la fatiga de los M16 con efecto palanca. Ahorra 8.7 kg.
- Bases roscadas BR1-UT: UT1 de 28.58 a 22.23, UT2 y UT3 de 22.23 a 15.88. La rosca resiste 154 kN contra 125 kN del bulón. Ahorra 18 kg; toca la testera, que se rediseña en otro hilo.
- Fondo del canasto CP2 de 6.35 a 4.76: flexión 0.40. Ahorra 9.6 kg; el contrapeso queda en 35.1 kN (mínimo 35).
- EN7 y EN11 de 15.88 a 12.7: 0.52 y 0.34, sin fatiga ni bulones. Ahorra 5.7 kg; esperan el plano del cilindro.

## Sin verificar
- Uniones del carro con V16 y los momentos de extremo de las diagonales. Sin esos momentos, la columna 50×50 da 1.50.
- La placa del redler donde se abulona el carro (Tercero). Soldaduras, bulones y tapas de tubo no están en el STEP.
- La testera del STEP es la vieja: se rediseña en su hilo.

V16 contra V15: los esfuerzos del pivote, los cilindros y las barras vecinas son prácticamente iguales, así que el diagnóstico del pivote y el cambio 2 siguen valiendo.
Imágenes: `/mnt/project-files/scrapper/carro/revision-v8/`.
