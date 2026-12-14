"""Comparación de conceptos del tope de fin de vía (14 dic 2026), orden de magnitud para elegir concepto; no reemplaza la memoria.
F = 0,25·P de un riel (responsable 14/12: una testera sola contra el tope no debería suceder). Rp F-24 = 225 MPa (ISO 5049-1 tabla 5, 16 < e ≤ 40; IRAM a cotejar).
Palanqueo: placa base rígida en z, gira contra el patín del lado opuesto (z = −100): ΔN = D·(z_poste + 100)/(z_bulón + 100)."""
import math
F = 0.25 * 176.642e3; FP = 155e3; RP = 225.0; SA_I, SA_III = RP / 1.5, RP / 1.2; NA = 74.7e3; NUT, MU = 1.1, 0.30
def tope(nombre, t_bar, z_ar, z_bul, z_cal, x_bul, L_post, y_c, z_post=170.0):
    a, c = z_bul - z_ar, z_cal - z_bul; k = c / (a + c)
    b_ef = 37 + 2 * t_bar; b_n = b_ef - 22
    sig_bar = FP * a * c / (a + c) / (b_n * t_bar ** 2 / 6)
    m_t = F * y_c; brazo = x_bul[1] - x_bul[0]; dn_x = m_t / brazo / 2
    D = m_t / (2 * L_post / 3)                         # resultante de cada mitad del pie del poste (triangular)
    dn_p = D * (z_post + 100) / (z_bul + 100)          # palanqueo transversal
    dn = dn_x + dn_p
    ta = k * MU * 2 * (4 * FP - 2 * dn) / NUT
    borde = z_bul - z_ar
    return dict(concepto=nombre, k=round(k, 3), u_barra=round(sig_bar / SA_I, 2), dN_kN=round(dn / 1e3, 1), u_bulon=round(dn / NA, 2),
                u_desl=round(F / ta, 2), borde_mm=borde, borde_ok=borde >= 26)
HOY = tope('Rev. 1 (hoy)', 31.75, 90, 112, 135, (40, 360), 250, 175)
A = tope('A: al patín rediseñado', 38.1, 90, 116, 139, (60, 340), 400, 135)
for r in (HOY, A): print(r)
# B: bloque de hormigón que no desliza sobre la tosca (μ y FS: SUPUESTOS para elegir concepto)
MU_T, FS_B, RHO = 0.5, 1.5, 2400
W = F * FS_B / MU_T; print(dict(concepto='B: bloque de hormigón', W_kN=round(W / 1e3), m_t=round(W / 9.81 / 1e3, 1), vol_m3=round(W / 9.81 / RHO, 1)))
assert A['u_barra'] < 1 and A['u_bulon'] < 1 and A['borde_ok']
