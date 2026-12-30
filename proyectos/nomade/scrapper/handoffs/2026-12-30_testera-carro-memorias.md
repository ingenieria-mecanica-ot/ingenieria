# Testera del carro: memorias rehechas (30 dic 2026)

## Hecho
- Las cuatro memorias (`memorias/testera-carro/rev-1/`) tienen cuerpos libres, diagramas de esfuerzos, tensiones por punto y Mohr, sin modelo de placa. Cumplen el control de forma del estándar.
- Dos revisiones independientes y un recontrol; todo lo observado está corregido.
- PDF en G: (`10.04-Carro Redler`, carpetas Ruedas, Estructura, Motores y Accesorios), copiados el 30 dic a las 19:32 ART.
- Artefacto actualizado en el mismo link.

| Memoria | Máximo | Dónde |
|---|---|---|
| Rueda, eje y rodamientos | 0.79 | Extractor M10 y pared sobre el agujero Ø160 |
| Cajón | 0.79 | Rincón R25 de la pared |
| Soporte del motorreductor | 0.76 | Chapa entre patas y nervios. Fatiga de los M16 de las patas, pendiente |
| Garra | 0.79 | Alma del riel HEB 120 |

Controles que la norma no pide, hasta 1.00 (D-CR53): el mayor es 0.92, pared en las roscas M12.

## Abierto
1. **S-CR71, decide Fede (tarjeta en el hilo):** fatiga de los 4 M16 de las patas del KL2. Shigley con la rigidez de la junta da 0.49; AISC 360-22 ap. 3.4 al pie de la letra da 1.02, porque el pie es de fundición. Si elige Shigley: registrar D-CR62, cerrar S-CR71 y quitar el «Pendiente» (`M.pend` y el texto del resumen en `memoria_3.py`). Si elige AISC: proponer el cambio del soporte.
2. S-CR70: Lentax confirma el momento sobre el eje hueco (1.43 kN·m en servicio, 1.66 patinando), junto con 6.7 y 9.4 kN radiales y 4.4 a lo largo.
3. D-CR61: acero de la rueda con fluencia de 430 MPa o más en el cubo; la revisa Fede con la memoria.
4. Lista «Por definir» del artefacto.

## No cotejado contra el texto en la revisión
AISC 360-22 J2.4, J3, J4, J5, J10 y tabla A-3.1; Peterson; NSK; SKF; DIN 6885; Lentax; IRAM.

## Aparte
Contacto rueda–riel (Hertz) y CMAA 4.13.3: memoria de rueda y riel, hilo de traslación.
