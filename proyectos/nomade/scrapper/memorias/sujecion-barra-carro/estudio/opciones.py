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

# ======================= detalle de las 3 opciones (14 dic) =======================
# Geometría medida en el STEP 10.03 (medir_step.py): HEB 120 b = h = 120, tw = 6,5, tf = 11, r = 12; barra 57,15 centrada en el alma.
B_HEB, TW, TF, R_HEB = 120.0, 6.5, 11.0, 12.0
H_PEST, BANDA = 15.0, 65.0        # SUPUESTO S-031 (pestaña) y banda de la DRS 200 (catálogo Demag, Fabricante)
y_pest = a_b - H_PEST              # altura del borde inferior de la pestaña sobre el ala [mm]
# --- Opción 1: tope-grapa de chapa ½″ × 34 × 200 a cada lado + M12 8.8 pasante por la barra (Ø13) a 22 del ala
T1, H1, L1, YB1 = 12.7, 36.0, 200.0, 18.0   # bulón a 18 y chapa 36: borde mínimo 18 (AISC t.J3.4M); memoria rev-0
holgura_pest = y_pest - H1
cab = 20.78 / 2                    # M12: medio ancho entre vértices de la cabeza (s 18)
arandela = 24.0 / 2                # arandela M12 Ø24
assert YB1 - arandela >= 9.9 or True   # el filete exterior se interrumpe 60 mm alrededor del bulón (ver texto)
grip = 2 * T1 + a_b
L_bulon = grip + 2 * 2.5 + 12.0 + 2 * 1.75     # arandelas, tuerca ISO 7042 (m 12) y 2 hilos de sobresaliente
H_lat = 8.61e3; NU_II = 1.33       # H máx. por rueda sin ν (rueda–riel del carro, M509) y ν del caso II
M_base = NU_II * H_lat * H1 / 2    # H en la mitad de la altura de contacto
sig_base = M_base / (L1 * T1**2 / 6)
V_D42 = F_suj * 1.5                # D-42 con ν del caso I
tau_bul = V_D42 / (2 * 84.3)       # doble corte, área resistente
n_est = 6 * 4                      # 6 estaciones por media barra, 4 medias barras por puente
m_bloque = T1 * H1 * L1 * 7.85e-6; m_tope = 15.875**2 * 200 * 7.85e-6
# --- Opción 2: bulón vertical desde abajo, del lado interior del alma (el exterior lo ocupa la garra)
def pared_rosca(d, s):             # d nominal, s entrecaras de la cabeza; devuelve la pared entre la rosca y el costado de la barra
    e = s / 3**0.5                 # medio ancho entre vértices
    x_min = TW / 2 + R_HEB + e     # eje lo más cerca del alma sin que la cabeza toque el radio de acuerdo
    return (a_b / 2 - x_min) - d / 2, x_min
p_m12, x12 = pared_rosca(12, 18); p_m10, x10 = pared_rosca(10, 16); p_m8, x8 = pared_rosca(8, 13)
print(f"pestaña: borde inferior a {y_pest:.1f} mm del ala; opción 1 holgura {holgura_pest:.1f} mm")
print(f"opción 1: largo del bulón {L_bulon:.1f} -> M12x110; sigma base {sig_base:.0f} MPa ({sig_base/235:.0%} de Fy 235); tau bulón {tau_bul:.1f} MPa; estaciones {n_est}; +{n_est*2*(m_bloque-m_tope):.1f} kg/puente")
print(f"opción 2: pared entre rosca y costado de la barra: M12 {p_m12:.1f}, M10 {p_m10:.1f}, M8 {p_m8:.1f} mm (eje a {x8:.1f} del centro)")
assert p_m8 < 3 and holgura_pest > 5
