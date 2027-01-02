# Handoff 29 dic 2026: FEA e IDEA StatiCa de las uniones

Hilo «Modelar el proyecto en IDEA y Code_Aster». Rama `claude/project-thread-6nw1l4`, PR 73. Reemplaza al del 28 dic.

**Hecho**
- IDEA StatiCa con las corridas vigentes: puente V26, 15 modelos, todos verifican; carro V16, 22 modelos, 21 verifican (no el pivote del redler, D-CR19). Tablas en `idea/RESULTADOS-modelos.md`; archivos en G:, `RISA\IDEAStatica\V_Actual` de cada equipo.
- Soporte del pistón a 8.5 mm del plano de la placa: confirmado (D-CR21).
- FEA de NS-2 y NS-10 superior: verifican a resistencia.
- Control de un bulón con contacto y pretensado: cumple (`simulacion/control-bulon/RESULTADOS.md`). Habilita el FEA de uniones abulonadas.

**Falta, en este orden**
1. Apoyo deslizante de la cinta con el clip en IDEA StatiCa (D-UC3 a D-UC7).
2. FEA de NS-8 y de la unión central inferior: hoja de lectura aprobada antes de correr (`simulacion/UNIONES-FEA.md`).
3. Comparar la fuerza de cada cordón entre memoria e IDEA (tercera condición de D-152). Conviene con las memorias ya reemitidas con V26.
4. Carro: los 22 modelos son con V16 y el carro ya va por la V18 (hilo del carro, PR 72 y 75). Se rehacen una sola vez, con el cilindro y la testera definidos; empezar por el travesaño contra el larguero. Después, elegir qué va a FEA.
   Puente: vigente la V27 (D-156, PR 75). Ningún uso de barra cambia más de 0.01 y la axial cambia hasta 2.1 kN. Recalcular en IDEA al menos la unión central superior, que con V26 tiene los bulones al 98.6 %.
5. Testera propia del carro: IDEA cuando esté definida.
6. Memoria de IDEA StatiCa en formato C, con el FEA como anexo.

**Abierto**
- Fatiga de NS-10 superior: 1.03 en el control ISO. Fatiga de la pared del tubo junto a una chapa: sin detalle asignado (NS-2).

**Trampas**
- IDEA guarda la garganta, no el cateto.
- La malla fina de Code_Aster y el cálculo de IDEA no entran juntos en la memoria de la PC.
- Fricción penalizada de Code_Aster: da valores falsos sin avisar. Usar Lagrange.
- El servicio REST de IDEA quedó apagado; se arranca con `idea/servicio.py`.
