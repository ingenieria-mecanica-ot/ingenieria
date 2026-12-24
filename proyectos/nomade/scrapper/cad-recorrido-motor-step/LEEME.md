# Para revisar: redler móvil, motorreductor del puente y STEP

24 dic 2026. Todo está en esta PC. En G: no se copió ni se borró nada. Un solo archivo de G: cambió de fecha, `10.04-Carro Redler\V_Actual\Ecuaciones - RISA V14.txt` (24 dic, 00:45): SolidWorks lo reescribió al vincular la copia. El contenido es el mismo.

**CONTIENE SUPUESTOS A VERIFICAR:** el tamaño del reductor (S-M05) y las formas exteriores del motorreductor.

## 1 - Redler

El recorrido está en la copia del carro: `C:\ingenieria\piloto-solidworks\carro\10.04 - Carro Redler.SLDASM`.

| Configuración | Para qué |
|---|---|
| Recorrido mínimo / actual / máximo | Cilindro a 520, 633,8 y 723 mm entre ojos |
| Recorrido actual | Cambiando la cota «Cilindro - largo entre ojos» se ve cualquier otra posición |
| Recorrido | Redler suelto, para arrastrar. Sin tope automático en 520 y 723: la relación de límite está puesta pero suprimida, porque trababa el redler |

- `redler-tres-posiciones.png`, `recorrido-punta.png` y `recorrido-punta.csv` (9 posiciones, 0 choques entre conjuntos).
- Carrera del cilindro: catálogo Moro, Rubro 7, pág. 8, modelo 70008.
- El carro tenía 14 piezas fijas (FIX) y ahora 0. Contados en 20 ensambles de cada equipo, en la configuración activa de cada uno; el puente ya tenía 0. El redler 10.06, de terceros, conserva las suyas por dentro.

## 2 - Motorreductor

Reductor NMRV110 1:30 con brida de salida FA y motor TEM MS112M1-4 de 5,5 kW, brida B5, en sus dos manos. Ya está puesto en la copia del puente, en `Comerciales\Testera 80t`.

- Medidas del reductor: catálogo NMRV, págs. 52 y 53. Del motor: catálogo de un IEC 112M equivalente (SOGA MT3), págs. 22 y 23.
- Posición: `Testera80t_cotas_deducidas.pdf`, hoja 2 (eje a 457 mm del extremo, motor hacia adentro) y hoja 4 (altura del eje y salientes).
- El bloque de hoy sobresale 282 mm desde la placa del motor. El plano mide esos 282 mm desde el alma, así que el bloque estaba unos 25 mm salido de más. El nuevo sobresale 256 mm desde la placa.
- SUPUESTO S-M05: tamaño 110, por coincidir con el plano SLS. Aceptado por el responsable el 24 dic 2026; se cierra leyendo la chapa de la caja.
- SUPUESTO: formas que el catálogo no acota (carcasa, aletas, chaflanes, cuello). Sirve para ver el volumen, no para fabricar.
- Control: 0 FIX, 0 avisos, 0 choques en el testero y ninguna de las otras 12 080 piezas del puente dentro de la caja de los cuatro motorreductores.
- La placa de motor del testero no tiene modelados los agujeros de la brida.

## 3 - STEP de nudos

- Puente: 21 archivos, con los códigos del inventario de nudos (NS y UA). NS-7 y NS-10 van partidos en «a» y «b». UCP-M y UCP-F son los apoyos móvil y fijo de la cinta.
- Carro: 22 archivos. NC son nudos soldados (39 nudos, 19 tipos) y UC son bridas a la testera. `tipos del carro.csv` dice cuántas veces se repite cada uno y dónde está uno de ellos.
- Los tipos del carro salen de comparar la geometría; los códigos NC y UC son una propuesta.
- Son cortes del CAD: las barras terminan donde corta la caja. No llevan cordones de soldadura ni el riel del carro con sus bulones.

## 4 - Para pasar a G:

- `Conjuntos`: 25 STEP del puente con el motorreductor nuevo. Son 7 por display state, 16 de conjuntos y subconjuntos y 2 de los motorreductores.
- `Conjuntos con el bloque viejo`: los 7 donde se ve la testera, como está hoy en G:. Son para usar si el motorreductor no se aprueba.
- `nuevos.csv`: los 68 STEP y su carpeta de destino.
- `viejos-a-borrar.csv`: los 5 de `STEP\Conjuntos`, cada uno con su reemplazo.
- `viejos-que-quedan.csv`: 76 archivos de piezas, bridas y uniones, que no tienen reemplazo en este lote.
- El display state «Puente + CT Movil + CT Colectora + Sin Vias» muestra las vías en el modelo. En el STEP se ocultaron; falta corregir el estado en el modelo.

### Cambios de CAD

| Dónde | Qué cambia |
|---|---|
| Carro | `10.04 - Carro Redler.SLDASM`: relaciones en lugar de FIX y las cuatro configuraciones de recorrido |
| Puente | `Comerciales\Testera 80t\Testero motorizado 80 t SLS.SLDASM`: motorreductores en lugar de los dos bloques |
| Puente | Carpeta nueva `Comerciales\Testera 80t\Motorreductor NMRV110` |

### Cómo se pasa

Con un solo comando, `pasar_a_g.py`, que en este orden:

1. Comprueba con `base.csv` que en G: no cambió ninguno de los 7 archivos que se pisan o se borran. Si alguno cambió, se detiene sin escribir nada.
2. Respalda esos 7 archivos y comprueba la copia.
3. Copia el CAD, lo vincula a los archivos de G: y abre carro, testero y puente para controlar errores, avisos nuevos, FIX y referencias.
4. Recién entonces copia los STEP y borra los 4 viejos que cambian de nombre. El quinto, `10.03 - Scrapper - Puente.STEP`, se reemplaza por el nuevo.

Se ensayó completo sobre una copia local. El puente ya abre hoy con 1 advertencia, en «Medio Scrapper-2»; no viene del motorreductor.
