# Handoff, 24 dic 2026: redler móvil, motorreductor del puente y STEP

Detalle, imágenes y listas en `cad-recorrido-motor-step/LEEME.md`. Los modelos y los STEP están en la PC, en `C:\ingenieria\piloto-solidworks\REVISAR`.

- **Hecho en copia local:** carro sin piezas fijas y con cuatro configuraciones de recorrido; motorreductor NMRV110 en el testero del puente; 25 STEP de display states, conjuntos y motorreductores del puente, con el motorreductor nuevo; 21 STEP de nudos del puente y 22 del carro.
- **Regla nueva (Fede, 24 dic):** en lo que se diseña está prohibido el FIX; siempre relaciones de posición desde los planos generales. En el plugin es la regla ARB-16.
- **Paso a G::** `scripts/pasar_a_g.py` respalda, copia, vincula, controla y borra los viejos. Ensayado completo sobre una copia local: 68 STEP y 7 respaldos comprobados, 0 fallas. En G: no se ejecutó.
- **Abierto:** visto bueno para pasar todo a G: y borrar los 5 STEP viejos; tamaño del reductor (S-M05, supuesto aceptado hasta leer la chapa); corregir en el modelo el display state que dice «Sin Vias» y las muestra; probar con el mouse el arrastre de la configuración «Recorrido».
