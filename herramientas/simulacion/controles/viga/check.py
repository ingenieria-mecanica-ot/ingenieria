"""Control de la viga: Code_Aster y CalculiX contra la teoría y entre sí.

Timoshenko, voladizo con carga uniforme q = rho·g·b·h:
    flecha = q·L^4/(8·E·I) + q·L^2/(2·k·G·A)     k = 5/6
Equilibrio: reacción vertical = peso. Sale con código 1 si algo falla.
"""
import json
import re
import sys

TOL_THEORY, TOL_CROSS, TOL_BALANCE = 0.02, 0.005, 1e-6

p = json.load(open("params.json"))
L, b, h, E, nu = (p[k] for k in ("length_m", "width_m", "height_m", "E_Pa", "nu"))
q = p["density_kg_m3"] * p["g_m_s2"] * b * h
I, A, G = b * h**3 / 12, b * h, E / (2 * (1 + nu))
theory = q * L**4 / (8 * E * I) + q * L**2 / (2 * 5 / 6 * G * A)
weight = q * L

aster = json.load(open("aster.json"))
block = re.search(r"displacements.*?for set TIP.*?\n\s*\n(.*?)(?:\n\s*\n|\Z)", open("beam_ccx.dat").read(), re.S)
uz = [float(line.split()[3]) for line in block.group(1).splitlines() if line.strip()]
tip = {"Code_Aster": -aster["tip_uz_m"], "CalculiX": -sum(uz) / len(uz)}

checks = [(abs(v - theory) / theory, TOL_THEORY, f"{k}: flecha {v:.6e} m, teoría {theory:.6e} m") for k, v in tip.items()]
checks.append((abs(tip["Code_Aster"] - tip["CalculiX"]) / theory, TOL_CROSS, "Code_Aster contra CalculiX"))
checks.append((abs(aster["reaction_z_N"] - weight) / weight, TOL_BALANCE,
               f"equilibrio: reacción {aster['reaction_z_N']:.4f} N, peso {weight:.4f} N"))
failed = 0
for err, tol, text in checks:
    ok = err < tol                       # un NaN da False: también es falla
    failed += not ok
    print(f"{'OK   ' if ok else 'FALLA'} {text}: diferencia {err:.2e} (límite {tol:g})")
sys.exit(bool(failed))
