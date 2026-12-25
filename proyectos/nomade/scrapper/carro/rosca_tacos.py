"""Largo de rosca necesario en los tacos roscados M16 de la testera (TT-26, TT-27, F-36).

Método: Machinery's Handbook 31.ª ed., «Formulas for Stress Areas and Lengths of Engagement
of Screw Threads», p. 1668–1669, fórmulas (1), (2a), (3), (4), (5), (6) (leídas 20/12/2026).
Las fórmulas son homogéneas en longitud: con n = 1/p (hilos por mm) se usan en mm.

Diámetros: perfil básico ISO de 60° (H = 0,866·p): d2 = d − 0,6495·p ; D1 = d − 1,0825·p.
SUPUESTO: diámetros básicos, sin las tolerancias 6H/6g (no leídas): con tolerancias Q crece; se informa el margen.
Material interno F-36: Rm ≥ 490 MPa (IRAM-IAS U 500-42, tabla de características mecánicas, e ≤ 100).
Bulón: SUPUESTO clase 8.8 (Rm 800) y control 10.9 (Rm 1000), no leídos de ISO 898-1.
"""
import math
d, p = 16.0, 2.0
n = 1 / p
d2 = d - 0.6495 * p          # diámetro medio (E_s mín ≈ E_n máx ≈ d2 básico)
D1 = d - 1.0825 * p          # diámetro menor de la tuerca (K_n máx ≈ D1 básico)
At = 0.7854 * (d - 0.9743 / n) ** 2                                      # (2a)
Le = 2 * At / (math.pi * D1 * (0.5 + 0.57735 * n * (d2 - D1)))           # (1)
As = math.pi * n * Le * D1 * (1 / (2 * n) + 0.57735 * (d2 - D1))         # (5)
An = math.pi * n * Le * d * (1 / (2 * n) + 0.57735 * (d - d2))           # (6)
RM_INT = 490.0
res = {}
for clase, rm in (('8.8', 800.0), ('10.9', 1000.0)):
    J = As * rm / (An * RM_INT)                                           # (3)
    Q = max(1.0, J) * Le                                                  # (4)
    res[clase] = (J, Q)
if __name__ == '__main__':
    print(f'At = {At:.1f} mm² ; Le = {Le:.2f} mm ; As = {As:.0f} mm² ; An = {An:.0f} mm²')
    for k, (J, Q) in res.items():
        print(f'bulón {k}: J = {J:.3f} ; Q = {Q:.1f} mm ; taco 22,2 → margen {22.2 / Q:.2f} ; taco 28,6 → {28.6 / Q:.2f}')
    assert abs(At - 155.1) < 0.5          # M16: área resistente ≈ 155 mm² con (2a)
    assert all(22.2 >= Q for _, Q in res.values())   # el taco más fino (22,2) alcanza para el 10.9
