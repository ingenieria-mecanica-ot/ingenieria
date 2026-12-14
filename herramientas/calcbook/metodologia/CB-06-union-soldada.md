# CB-06 — Unión soldada simple a tracción (chapa sobre chapa, filetes longitudinales)

Fuente: reporte de CalcBook, 4 páginas leídas. Sin demanda por defecto.

## Qué resuelve
La chapa 1 (h_1 × t_1) se suelda sobre la chapa 2 (h_2 × t_2) con dos filetes longitudinales de largo L_x y sale traccionada.

## Cómo piensa
1. **Filetes:**
   - largo efectivo l_ef = L_x, porque l < 100·w (J2.2b(d)(1)): la regla del largo efectivo se chequea y se escribe;
   - A_we = 2·l·w/√2, k_ds = 1, R_n = F_nw·A_we·k_ds (J2-4), con φ = 0,75.
2. **Fluencia en tracción** de cada chapa (J4-1); gobierna la menor.
3. **Bloque de corte de la chapa 2** (J4-5):
   - corte por los dos bordes soldados: A_gv = A_nv = 2·L_x·t_2;
   - tracción en el ancho de la chapa 1: A_nt = h_1·t_2.

## Esquemas
- Resumen: planta con L_x, h_1, h_2 y las chapas numeradas; corte con el detalle del filete.
- Filetes en rojo sobre la planta.
- Sección A_g de cada chapa como línea roja.
- Camino del bloque de corte en rojo, con A_gv, A_nv y A_nt.

## Observaciones para nuestro motor (importante)
- **Falta la rotura en tracción con retraso de cortante** de la chapa 1 (J4-2 con A_e = U·A_n, tabla D3.1, chapas con filetes solo longitudinales, U según l/w). Es un modo de falla real, y con l = w = 150 mm puede gobernar.
  → La lista de modos de falla de cada tipo de unión tiene que ser nuestra, sacada de la norma, no copiada de CalcBook (normas §6.6: todos los modos aplicables).
- No usa el aumento k_ds de J2-5 en filetes cargados en ángulo; acá no aplica porque son longitudinales.
- El bloque de corte se hace solo en la chapa 2.
