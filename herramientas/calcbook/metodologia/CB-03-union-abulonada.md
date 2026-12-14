# CB-03 — Unión abulonada simple a tracción (solape de dos chapas)

Fuente: reporte de CalcBook, datos por defecto, 10 páginas leídas. Sin demanda por defecto (P = 0).

## Qué resuelve
Dos chapas solapadas (piezas 1 y 2) con n_bolt × n_row bulones en corte simple, cargadas a tracción P en su plano.

## Cómo piensa
1. **Corte de bulones** (J3-1, J3.7): R_nv = F_nv·A_b × n_bolt × n_row, en un solo plano.
2. **Aplastamiento** (J3-6a): 2,4·d·t·F_u por agujero × cantidad, en cada chapa; gobierna la menor.
3. **Desgarro** (J3-6c), en tres variantes:
   - borde cargado de la chapa 1;
   - borde cargado de la chapa 2;
   - **desgarro simultáneo de las dos**: filas extremas de cada chapa por desgarro, más las filas intermedias por el menor entre corte y aplastamiento.

   El grupo suma el desgarro de la fila del borde y el menor entre corte del bulón y aplastamiento para las demás filas. Criterio de Modern Steel Construction (2017), fuente secundaria.
4. **Fluencia en tracción** (J4-1): ancho B = 2·e_y + (n_row − 1)·s_y, en cada chapa.
5. **Rotura en tracción** (J4-2): A_e = (A_g − n_row·d_net·t)·U, con U = 1 y d_net = d_h + 2 mm.
6. **Bloque de corte** (J4-5): **enumera los caminos de falla posibles** en cada chapa y toma el menor:
   - "centro": dos planos de corte por las filas exteriores y la tracción entre ellas;
   - "doble borde": los planos de corte por las filas y la tracción hacia los dos bordes;
   - "un borde": la mitad del corte y la tracción hacia un borde.

## Esquemas
- Resumen: planta acotada (e_x, s_x, e_y, s_y), con el corte de las chapas debajo.
- Cada camino de bloque de corte tiene su propio croquis, con A_gv, A_nv y A_nt marcadas y rotuladas sobre la chapa.
- Desgarro: los dos bordes cargados en rojo, sobre el corte.

## Observaciones para nuestro motor
- Lección buena: **enumerar todos los caminos de bloque de corte** y mostrar cuál gobierna.
- Error del reporte: en la chapa 2, el camino "centro" usa A_nt = 925 mm². Es el valor del camino "un borde"; la chapa 1, con la misma geometría, da 600. El menor no cambia por esto, pero es un error de armado.
  → Los caminos se arman con una sola función, la misma para cada chapa, y se prueban con un caso simétrico.
- U = 1 sin justificar (D3, tabla D3.1). Para chapas abulonadas es correcto, pero hay que citarlo.
