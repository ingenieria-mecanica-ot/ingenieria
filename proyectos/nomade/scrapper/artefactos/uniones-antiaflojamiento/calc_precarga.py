"""Precarga M20 10.9 y dispersión por par de apriete. Fuentes leídas 10 dic 2026:
ISO 5049-1:1994 §6.3.1 y tabla 14; CIRSOC 301-2018 tabla J.3.1; Shigley 9.ª ed. tabla 8-11 y 8-15, ec. 8-27;
Kulak 2.ª ed. §4.4 (relajación)."""
As = 245e-6          # m², ISO 5049-1 tabla 14, M20
Rp = 900e6           # Pa, ISO 5049-1 §6.3.1.3, clase 10.9
Sp = 830e6           # Pa, resistencia de prueba 10.9, Shigley tabla 8-11
d = 0.020            # m
F_iso = 155e3        # N, ISO tabla 14
Ma = 610.0           # N·m, ISO tabla 14
F_cir = 178e3        # N, CIRSOC 301 tabla J.3.1, M20 ISO 10.9

sig = lambda F: F / As
print(f"ISO 155 kN: sigma = {sig(F_iso)/1e6:.0f} MPa = {sig(F_iso)/Rp:.3f} Rp0,2 = {sig(F_iso)/Sp:.2f} Sp")
print(f"CIRSOC 178 kN: sigma = {sig(F_cir)/1e6:.0f} MPa = {sig(F_cir)/Rp:.3f} Rp0,2 (ISO: normal 0,7; excepcional 0,8)")
print(f"K implícito en tabla 14: {Ma/(F_iso*d):.3f}")
for cond, K in [("negro sin recubrimiento", 0.30), ("galvanizado", 0.20), ("lubricado", 0.18), ("cadmio", 0.16)]:
    F = Ma / (K * d)
    print(f"  610 N·m con K={K} ({cond}): Fi = {F/1e3:.0f} kN = {F/F_iso:.2f} x 155 kN, sigma = {sig(F)/Rp:.2f} Rp0,2")
# relajación Kulak §4.4: 5 % promedio al soltar la llave + 4 % adicional en 21 días
F_rel = F_iso * (1 - 0.05) * (1 - 0.04)
print(f"155 kN tras relajación 5 % + 4 %: {F_rel/1e3:.0f} kN ({F_rel/F_iso:.2f}); con 2-11 % inicial: "
      f"{F_iso*(1-0.11)*(1-0.04)/1e3:.0f} a {F_iso*(1-0.02)*(1-0.04)/1e3:.0f} kN")
# Dispersión por par (Shigley ej. ensayos: desv. 4,91/34,3 sin lubricar, 2,88/34,18 lubricado)
for n, s, m in [("sin lubricar", 4.91, 34.3), ("lubricado", 2.88, 34.18)]:
    cv = s / m
    print(f"CV par-precarga {n}: {cv:.3f}; media-2 sigma = {1-2*cv:.2f} de la media")
assert abs(sig(F_iso)/Rp - 0.70) < 0.01
