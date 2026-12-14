"""Sujeción de la barra □2¼″ SAE 1045 al HEB 120 (riel del carro): números para comparar opciones.
Viga de peso propio sobre apoyo rígido levantada por una fuerza puntual (equilibrio y elástica de Euler-Bernoulli).
Cargas: empuje de la pestaña 0,46 kN (rueda–riel del carro Rev. 5, CP 35) y D-42 (2 × peso de la barra, hacia arriba)."""
a_b = 57.15                       # mm, lado de la barra 2¼″
E = 200e3                         # MPa
q = a_b**2 * 7.85e-6 * 9.81       # N/mm, peso propio
I = a_b**4 / 12; W = a_b**3 / 6
EI = E * I
P = 460.0                         # N, empuje de la pestaña (Rev. 5)

# 1) Sin sujeción, rueda en el medio de la barra: tramo levantado 2a, a = 3P/(4q), flecha q a^4/(72 EI)
a_mid = 3 * P / (4 * q); d_mid = q * a_mid**4 / (72 * EI)
# 2) Sin sujeción, rueda sobre la junta central (extremo libre): a = 2P/q, flecha q a^4/(24 EI)
a_end = 2 * P / q; d_end = q * a_end**4 / (24 * EI)
# 3) D-42: levantamiento neto = 2q - q = q hacia arriba, tramo simplemente apoyado de luz s entre sujeciones
def flecha(s): return 5 * q * s**4 / (384 * EI)
s_1mm = (384 * EI * 1.0 / (5 * q)) ** 0.25
s = 10000 / 5                     # 6 sujeciones por media barra de ~10 m
F_suj = 2 * q * s                 # N por sujeción con D-42 (2 × peso del tramo)
sig = q * s**2 / 8 / W
# M12 8.8: As 84,3 mm², fub 800 MPa (control de orden de magnitud)
u_m12 = F_suj / (0.9 * 800 * 84.3)
print(f"q = {q*1e3:.1f} N/m  ({q*1e3/9.81:.1f} kg/m)  EI = {EI:.3e} N·mm²")
print(f"(1) medio barra: tramo levantado 2a = {2*a_mid/1e3:.2f} m, sube {d_mid:.3f} mm")
print(f"(2) junta central: tramo levantado a = {a_end/1e3:.2f} m, sube {d_end:.1f} mm")
print(f"(3) D-42: luz para 1 mm = {s_1mm/1e3:.2f} m; con s = {s/1e3:.1f} m: flecha {flecha(s):.2f} mm, sigma {sig:.1f} MPa, F por sujeción {F_suj/1e3:.2f} kN, uso M12 {u_m12:.3f}")
assert d_mid < 0.1 and d_end > 5 and s_1mm > 2500
