# Testera del carro con los dos rodamientos sujetos (D-CR52), en el CAD de G:
29 dic 2026, noche, PC LaurusFede. Fede autorizó el pase en la tarjeta «Sí, pasarlo a G:» (23:45 ART). Paquete: `cad-testera-propia/` de la rama `claude/project-thread-hy9xd7`, zip MD5 ee5b48759a80cf32bb456df670db5a1d. Lista con sha1: `cad-carro-v9/dcr52/pasado-a-G.csv`. Respaldo: `C:\ingenieria\respaldo-G-20261229-antes-DCR52`. Copia de trabajo: `C:\ingenieria\testera-DCR52-20261229`.

## Qué cambió (`10.04.02.04 - Rueda y Accionamiento`)
| Pieza | Cambio | Volumen en el CAD (mm³) | Paquete (mm³) |
|---|---|---|---|
| EJ1, eje motriz | Hombro del rodamiento del lado del motor corrido 2 mm | 1540539 | 1540234 (sin los radios) |
| EJ2, eje conducido | 188.8 de largo | 1005849 | 1005534 (sin los radios) |
| CQ2, casquillo del reductor | 70 de largo | 247015 | 247015 |
| TP1, tapa ciega | Centrado de 6.8; F-36; 2 en la Motriz y 4 en la Libre | 393854 | 393854 |
| TP2, tapa del lado del motor | Centrado de 6.8; F-36; 2 en la Motriz | 362733 | 362733 |
| AR1, arandela de la punta | 10 de espesor | 36215 | no está en la lista |
| TP3 | Ya no va: apartada en el respaldo | | |

- Los cambios se hicieron en los croquis maestros y sus ecuaciones. La segunda tapa ciega de la Libre es la misma pieza girada 180°. Todo con relaciones de posición, sin Fix.
- Se corrieron el rodamiento y el retén del lado del motor, el anillo de afuera de la Libre, los M12 de las tapas y el tornillo de la punta, que pasa a M16 × 50 y entra 30.0 en el eje.
- Luz de 0.2 bajo la brida de cada tapa, a propósito.

## Control
- Centros de gravedad de EJ1, EJ2, CQ2, TP1 y TP2: a 0.02 mm o menos de `posiciones.csv`, en las dos testeras.
- Testera desde la copia: Motriz 542.08 kg (antes 541.79), Libre 299.89 kg (antes 299.91), con lo comprado. Mismos pares en contacto que en G: antes del cambio.
- Carro abierto desde G:: 1324 componentes, 0 errores, 9527.03 kg (antes 9526.76). Choques de las piezas que cambiaron contra todo el carro: solo las roscas, M12 en la pared y M16 en el eje.
- Peso de las piezas propias, abiertas desde G: 317.46 kg la Motriz y 292.78 kg la Libre, a 7850 kg/m³. El paquete da 318.6 y 294.0. Pieza por pieza coinciden a 0.01 kg, salvo TT18: 6.477 contra 6.524. AR1 no figura en el paquete.
- Rodamientos centrados en z 680.1 y 819.9; retén del lado del motor corrido 0.2, con la tapa.
- Luz entre la tapa Ø222 del lado del motor (TP2) y el agujero Ø230 del soporte (TT33): 4.0 medidos en el CAD. El LEEME del paquete dice 3.8.
- El STEP de 539, releído, trae las piezas nuevas con su volumen y ninguna TP3.

## STEP del carro (`10.04-Carro Redler\V_Actual\Archivos Exportados\STEP`)
| Cilindros a | Bytes | MD5 |
|---|---|---|
| 539 | 90751656 | 78843f018dd626d3e0e062299728e8bf |
| 639 | 90751106 | c95a37c0520863c56f7fc3f016e3a409 |

`_partes` rehecho, recompuesto y comparado.

## Toolbox
Configuración nueva `ISO 4017 - M16 x 50` en `ISO 4017 - M16.SLDPRT`, solo en LaurusFede (sha1 b3a36d694e5090e5b9711bd5d88a887a02c0b761). Las demás configuraciones no cambiaron. La maestra sigue con la anterior (f6644868f4127c0b514eb9df99a52b24c2b26341).

## Falta
1. Sí de Fede para pasar ese archivo a la Toolbox maestra y a sus 2 listas. Hasta entonces, en las otras PC falta el M16 × 50.
2. `10.03 - Scrapper - con Carro Redler.STEP` quedó viejo: tiene la testera anterior. No se rehízo, por pedido.
3. Material de AR1: el modelo dice «A definir»; la memoria 1 de la testera la calcula en F-24.
