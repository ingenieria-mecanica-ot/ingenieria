# CB-05 — Grupo de soldaduras (rectángulo), método elástico por unidad de largo

Fuente: reporte de CalcBook, 4 páginas leídas. Sin cargas por defecto. Hay 8 formas: redondo, rectángulo, línea, doble línea, ángulo, W tipo 1, W tipo 2 y canal. Se leyó el rectángulo.

## Cómo piensa
1. **El cordón se trata como línea** (espesor unitario), con las propiedades de Blodgett:
   - l = 2(B + H);
   - S_x = BH + H²/3 y S_y = HB + B²/3, en mm²;
   - J_w = (B + H)³/6, en mm³.
2. **Fuerza por unidad de largo**, por componente:
   - directas: f_x = F_x/l, f_y = F_y/l, f_z = F_z/l (f_z fuera del plano);
   - flexión fuera del plano: m_x = M_x/S_x y m_y = M_y/S_y;
   - torsión en el plano: m_z,h = M_z·(H/2)/J y m_z,v = M_z·(B/2)/J, en la esquina.
3. **Combinación en el punto más cargado** (la esquina), todo en el mismo punto y con el mismo signo, del lado seguro:
   - en el plano: f_long = √((f_x + m_z,h)² + (f_y + m_z,v)²);
   - fuera del plano: f_trans = f_z + m_x + m_y;
   - resultante: f_R = √(f_long² + f_trans²) (Manual 8-11).
4. **Capacidad por unidad de largo:**
   - φR_nw = 0,75·0,6·F_EXX·(w/√2)·k_ds;
   - con **k_ds = 1** sin explicar: no usa el aumento direccional de J2-5.

## Esquemas
- Resumen: el contorno del cordón en rojo, con ejes x e y, cotas B y H y el detalle del filete (cateto w).
- Croquis 3D de dos chapas con el cordón en rojo y la flecha de la componente en el plano o fuera del plano.

## Observaciones para nuestro motor
- Es el método del nudo A (grupo en L). En el nuestro, las propiedades salen del grupo real (centroide, I_x, I_y, J); no conviene usar fórmulas cerradas por forma.
- Suma los máximos de todas las componentes en la esquina aunque vengan de puntos distintos: es del lado seguro y hay que declararlo.
- k_ds = 1: está permitido por J2.4(a)(3), pero se escribe el porqué.
