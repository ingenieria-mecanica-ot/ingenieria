# CB-10 y CB-11 — Corte en la zona de panel y efecto palanca

Fuente: reportes de CalcBook, 2 + 2 páginas leídas. Sin demanda por defecto.

## CB-10 — Corte en la zona de panel del alma (J10.6)
1. Propiedades de la columna:
   - A_g = 2·b_cf·t_cf + (d_c − 2t_cf)·t_w;
   - P_y = A_g·F_y.
2. Factor de nivel de fuerza: α = 1 en LRFD.
3. **Elige la ecuación por condición escrita:**
   - si no se considera en el análisis la deformación del panel y α·P_r ≤ 0,4·P_y, va J10-9: R_n = 0,6·F_y·d_c·t_w, con φ = 0,9;
   - si no, la otra rama.
4. Esquema: nudo viga–columna con ΣF_u en el ala y las cotas d_b y d_c.

Lección: la condición que elige la ecuación (P_r contra 0,4P_y, y si el análisis incluye o no la deformación del panel) se muestra con sus números. Para nosotros, esa segunda condición se responde con el modelo de RISA. Es un dato que se pide, no se supone.

## CB-11 — Efecto palanca en una T (Manual parte 9)
1. Ancho tributario por bulón (líneas de fluencia): p = mín(3,5b; s), con el esquema 1,75b a cada lado.
2. b' = b − d_b/2 (Manual 9-18).
3. **Solo calcula la fuerza por bulón por debajo de la cual se puede ignorar la palanca:**
   - Manual 9-17 despejada: T_np = t²·p·F_u/(4b');
   - φ = 0,9.

## Observaciones (importante)
- No hace el procedimiento completo de palanca: la fuerza de palanca q, la tracción del bulón con q y el espesor requerido con α', δ y ρ. Si T > φT_np, el reporte no dice qué pasa.
  → Nuestro módulo tiene que hacer el procedimiento completo del Manual parte 9 (cuando esté en Drive), o declarar que solo verifica "sin palanca".
- Usa F_u, como pide el Manual 16.ª para la palanca. Hay que confirmarlo en el Manual, que todavía no se leyó.
