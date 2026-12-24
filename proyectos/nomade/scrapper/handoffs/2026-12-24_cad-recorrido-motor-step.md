# Handoff, 24 dic 2026: redler móvil, motorreductor del puente y STEP

Detalle, imágenes y listas en `cad-recorrido-motor-step/LEEME.md`. Los modelos y los STEP están en la PC, en `C:\ingenieria\piloto-solidworks\REVISAR`.

- **Hecho en copia local:** carro sin piezas fijas y con cuatro configuraciones de recorrido; motorreductor NMRV110 en el testero del puente; 25 STEP de display states, conjuntos y motorreductores del puente, con el motorreductor nuevo; 21 STEP de nudos del puente y 22 del carro.
- **Regla nueva (Fede, 24 dic):** en lo que se diseña está prohibido el FIX; siempre relaciones de posición desde los planos generales. En el plugin es la regla ARB-16.
- **Pasado a G: el 24 dic**, con la aprobación de Fede: carro con recorrido, puente con el motorreductor, 68 STEP (25 en `STEP\Conjuntos` y 21 en `STEP\Nudos` del puente; 22 en `STEP\Nudos` del carro). De los 5 STEP viejos, 4 se borraron y uno se reemplazó por el del mismo nombre. Respaldo de los 7 archivos: `C:\ingenieria\respaldo-G-20261224`.
- **Control desde G::** carro y testero, 0 errores, 0 avisos y 0 FIX; puente, 0 errores, 0 FIX y la advertencia que ya tenía. 68 STEP iguales a su origen. Fuera de la lista solo cambió la fecha de `Ecuaciones - RISA V14.txt`, con el mismo contenido.
- **Rutas a C: corregidas en G:** (aprobado por Fede, 24 dic): 148 de las 149 rutas guardadas en el redler 10.06 apuntan ahora a su par dentro de `V_Actual`. La restante es el enlace de `Lentax KL45-180 30HP.SLDPRT` al DXF del que se importó; no carga ninguna pieza y SolidWorks no lo cambia por esa vía. Control en los 22 ensambles (10.06 y carro completo): 0 errores, mismas piezas y mismo peso (carro 867 piezas y 9 115,99 kg; redler 396 y 4 474,02 kg). Respaldo: `C:\ingenieria\respaldo-G-20261224-rutas-redler`. Script: `scripts/rutas_redler.py`.
- **Variables del carro:** el ensamble general lee `V_Actual\Ecuaciones - RISA V14.txt` de G:.
- **Abierto:** tamaño del reductor (S-M05, supuesto aceptado hasta leer la chapa); corregir en el modelo el display state que dice «Sin Vias» y las muestra; probar con el mouse el arrastre de la configuración «Recorrido».
