# Handoff, 24 dic 2026: redler móvil, motorreductor del puente y STEP

Detalle, imágenes y listas en `cad-recorrido-motor-step/LEEME.md`. Los modelos y los STEP están en la PC, en `C:\ingenieria\piloto-solidworks\REVISAR`.

- **Hecho en copia local:** carro sin piezas fijas y con cuatro configuraciones de recorrido; motorreductor NMRV110 en el testero del puente; 25 STEP de display states, conjuntos y motorreductores del puente, con el motorreductor nuevo; 21 STEP de nudos del puente y 22 del carro.
- **Regla nueva (Fede, 24 dic):** en lo que se diseña está prohibido el FIX; siempre relaciones de posición desde los planos generales. En el plugin es la regla ARB-16.
- **Pasado a G: el 24 dic**, con la aprobación de Fede: carro con recorrido, puente con el motorreductor, 68 STEP (25 en `STEP\Conjuntos` y 21 en `STEP\Nudos` del puente; 22 en `STEP\Nudos` del carro). De los 5 STEP viejos, 4 se borraron y uno se reemplazó por el del mismo nombre. Respaldo de los 7 archivos: `C:\ingenieria\respaldo-G-20261224`.
- **Control desde G::** carro y testero, 0 errores, 0 avisos y 0 FIX; puente, 0 errores, 0 FIX y la advertencia que ya tenía. 68 STEP iguales a su origen. Fuera de la lista solo cambió la fecha de `Ecuaciones - RISA V14.txt`, con el mismo contenido.
- **Rutas a C::** con el carro resuelto, ninguna pieza sale de `C:`. Hay 21 archivos del redler 10.06, anteriores a este pase, que guardan rutas a `C:\ingenieria\carro-v8`; todas tienen su par en `V_Actual`. Sin corregir.
- **Abierto:** corregir las rutas a `C:` del redler 10.06; tamaño del reductor (S-M05, supuesto aceptado hasta leer la chapa); corregir en el modelo el display state que dice «Sin Vias» y las muestra; probar con el mouse el arrastre de la configuración «Recorrido».
