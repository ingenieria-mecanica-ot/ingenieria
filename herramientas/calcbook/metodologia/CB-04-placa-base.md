# CB-04 — Placa base (compresión, con momento opcional)

Fuente: reporte de CalcBook, datos por defecto (sin cargas), 5 páginas leídas. Método: AISC Design Guide 1, 2.ª ed., y AISC 360 J8.

## Cómo piensa
1. **Aplastamiento del hormigón** (J8, J8-2):
   - A_1 = B·N;
   - A_2 = mín(N_ped/N; B_ped/B)²·A_1, el área geométricamente semejante (DG 1 §3.1.1);
   - se clasifica el confinamiento: caso III, parcial, con A_1 < A_2 < 4A_1;
   - P_p = 0,85·f'_c·A_1·√(A_2/A_1), con φ_c = 0,65.
2. **Excentricidad:**
   - e = M/P (DG 1 ec. 3.3.6);
   - e_crit = N/2 − P/(2·q_max), con q_max = f_p,máx·B (ec. 3.3.7).
   - Si e ≤ e_crit, la presión es uniforme. Si no, hay momento grande y tracción en los anclajes. Con P = 0 da e = ∞; el reporte lo muestra tal cual.
3. **Flexión de la placa** (DG 1 §3.1.2):
   - voladizos m = (N − 0,95d)/2, n = (B − 0,8b_f)/2 y n' = √(d·b_f)/4, con **λ = 1** del lado seguro, declarado en el texto;
   - l = máx(m, n, λn');
   - M_upl = f_p·l²/2 por ancho B, contra φM_n = 0,9·F_y·B·t_p²/4;
   - espesor requerido t_req = l·√(2P/(φF_y·B·N)), Thornton 1990.

## Esquemas
- Resumen: planta acotada (B, N, B_ped, N_ped, s_b, s_d, l_e) y corte A-A con el espesor t_p.
- A_1 y A_2 sobre la planta.
- Voladizo con presión f_p, en el corte.
- m, n y 0,8b_f, 0,95d sobre la planta.
- Posición de los anclajes.

## Observaciones para nuestro motor
- Explica en el texto por qué toma λ = 1 y cómo se relacionan los factores del DG 1 con φ (1,5 = √(2/φ_b)…). Es buen criterio: cada simplificación, escrita y con su fuente.
- Con P = 0 informa t_req = 0,0008339 mm, ruido numérico. Hay que redondear y tratar el caso sin carga aparte.
- Faltan, con cargas por defecto nulas, la tracción en anclajes, el corte y el arrancamiento del hormigón (ACI 318 cap. 17). CalcBook solo hace aplastamiento y flexión.
