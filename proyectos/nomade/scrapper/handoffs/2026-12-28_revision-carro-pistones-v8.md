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
| 1 | Pivote inferior: EN1, EN2, EN3, EN4, EN14, EP1 | EN2 5.43 y EN1 2.79 (NC-14, RISA V15) | D-CR19. Alternativa B: EN2 de 28.58, uso 0.81 |
| 2 | Cartela G6 (4) | 6.35 mm, 1.01 a fatiga | 9.53 mm, 0.46 (D-CR20) |
| 3 | Unión superior | Sin la traba mecánica de D-CR1 | Dibujar la de `memorias/regulacion-punta-cilindros/rev-0`: 2 planchuelas 2½″ × ½″ por lado con M20 en coliso, uso 0.58 por ISO. Falta acotar los colisos y el control por AISC (S-CR15); depende del plano del cilindro |
| 4 | Cilindro, EN7, EN11, EN13 | Moro 70008, pernos Ø25 | No cortar hasta tener el plano del cilindro |
| 5 | Nervio EN14 | 4.7 mm entre la arandela del M20 y el nervio | Sale con el cambio 1 |
| 6 | Bastidor central del redler | Rodillos 04 a 07 repetidos con 08 a 11, unos 51 kg | Quitar los repetidos |

## Sin verificar
- Uniones del carro con V16 y los momentos de extremo de las diagonales. Sin esos momentos, la columna 50×50 da 1.50.
- La placa del redler donde se abulona el carro (Tercero). Soldaduras, bulones y tapas de tubo no están en el STEP.
- La testera del STEP es la vieja: se rediseña en su hilo.

V16 contra V15: los esfuerzos del pivote, los cilindros y las barras vecinas son prácticamente iguales, así que los cambios 1 y 2 siguen valiendo.
Imágenes: `/mnt/project-files/scrapper/carro/revision-v8/`.
