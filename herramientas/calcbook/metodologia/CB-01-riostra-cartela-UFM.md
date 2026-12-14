# CB-01 — Riostra vertical con cartela soldada (UFM)

Fuente: reporte "Detailed" de CalcBook 2.3.8, datos por defecto con D = 50 kN (Drive `_referencias/CalcBook/CB-01`). Se leyeron las 25 páginas.

## Qué resuelve
Unión de una riostra vertical a una cartela, que va soldada a la columna y a la viga. La viga se une a la columna con una chapa simple abulonada al alma y soldada a la columna.

## Cómo piensa (orden del reporte)
1. **Combinaciones.** Se prueban 12 (ASCE 7-22) y se informa cuál gobierna cada chequeo. Con solo D gobierna 1,4D en todo.
2. **Geometría del método de la fuerza uniforme (UFM).** Se definen el punto de trabajo (P.T.) y los centroides de las dos interfaces de la cartela:
   - β̄ = L_y1/2 (centro del cordón contra la columna) y β = β̄ (supuesto: sin momento en la interfaz con la columna).
   - α = e_b·tanθ + β·tanθ − e_c, la condición del UFM para que no haya momentos en las interfaces.
   - ᾱ = L_x1/2, el centro real del cordón contra la viga. Si ᾱ ≠ α, aparece un momento M_b = V_b·|α − ᾱ| en el cordón contra la viga.
   - r = √((α + e_c)² + (β + e_b)²).
3. **Fuerzas en las interfaces** (UFM): V_c = β·P/r, H_c = e_c·P/r, V_b = e_b·P/r, H_b = α·P/r. Se dibujan en el diagrama de cuerpo libre de la cartela, que va en el resumen.
4. **Chequeos en el orden del camino de la carga:**
   1. Riostra a fluencia en tracción (D2-1).
   2. Cartela a pandeo, en la sección de Whitmore:
      - B = W + 2·L_w·tan30°;
      - L_1, L_2 y L_3 medidas desde la sección de Whitmore hasta el borde de la viga o la columna;
      - L = máx(promedio; 0), K = 0,5, después E3.
   3. Cordón riostra–cartela: 4 filetes × L_w, J2.4, con A_we = L·w/√2.
   4. Bloque de corte de la cartela (J4-5).
   5. Cordones de la cartela contra la columna y contra la viga, por unidad de largo:
      - fuerza paralela y perpendicular divididas por 2·L (Manual 8-5);
      - momento: M·(L/2)/I_w (Manual 8-8);
      - resultante vectorial (Manual 8-11);
      - capacidad φ·0,6F_EXX·w/√2.
   6. Unión viga–columna, con V_b + V (corte de la viga) y H_c:
      - cordón de la chapa;
      - bulones: grupo excéntrico por el **método elástico**, Manual 7-2a, 7-6a y 7-8a, con un solo bulón crítico;
      - aplastamiento J3-6a y desgarro J3-6c, el menor entre chapa y alma de la viga;
      - fluencia por corte J4-3 y por tracción J4-1;
      - rotura por corte J4-4 y por tracción J4-2;
      - bloque de corte J4-5;
      - interacciones de fluencia y de rotura de la chapa (DG 29).
5. **Capacidad de un grupo excéntrico:** la de un bulón, contra la fuerza del bulón más cargado.

## Cómo asocia los esquemas
- Cada paso de geometría o de fuerza lleva un croquis chico del nudo con **solo esa magnitud en rojo**: la cota β̄, la cota α, la fuerza H_c o V_b, la línea de Whitmore, las longitudes L1, L2 y L3, el área A_gv o A_nt.
- El croquis es siempre el mismo dibujo base, cambia lo resaltado. El punto de trabajo (W.P.) está siempre marcado.
- Los bulones se dibujan aparte: la columna de bulones con c_y, la carga aplicada y las fuerzas sobre el bulón crítico.
- La curva de pandeo de E3 aparece con la zona marcada.

## Errores del reporte (lección para nuestro motor)
- Unidades mal rotuladas con números bien:
  - M_b = 1523,91 "N·mm", que es kN·mm;
  - M_u = 1355,26 "N·mm";
  - φM_n = 23232 "kN", que es kN·mm;
  - la interacción da 0,05957 "kN", cuando es adimensional.

  → Nuestro motor tiene que llevar las unidades en el cálculo (pint) y rotularlas desde ahí.
- No aplica el factor 1,25 de ductilidad del cordón de la cartela que recomienda la AISC en el UFM. **No se leyó en esta sesión**: hay que cotejarlo en DG 29 antes de usarlo.
- β = β̄ es un supuesto ("los momentos los toma la interfaz viga–cartela"), escrito en el reporte. Nosotros lo dejaríamos como interpretación registrada.
- La chapa de la viga se verifica con interacciones (DG 29):
  - fluencia: M_u/φM_n + (N_u/φN_n)² + (V_u/φV_n)⁴ ≤ 1, con Z = t·h²/4;
  - rotura: igual, con Z_n = t·(h − n·d_h)²/4 y las áreas netas.
  - Inconsistencia: el Z_n usa d_h = 18 mm, pero las áreas netas usan d_h + 2 = 20 mm (B4.3b).
- El bloque de corte de la unión viga–columna toma solo el corte vertical V; la fuerza horizontal H_c va aparte, a tracción. No combina las dos direcciones en el mismo camino de falla.
- El bloque de corte de la cartela usa la demanda P completa contra el área del contorno de los cordones de la riostra (A_gv = 2·L_w·t, A_nt = W·t).
