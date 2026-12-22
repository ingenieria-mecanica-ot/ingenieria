"""Control del canal laminar contra la solución de Poiseuille.

    python check.py <solver> <caso.foam | RESULTS_FLUID_DOMAIN.case>

Placas separadas h, velocidad media U, viscosidad cinemática nu (params.json):
    u(y) = 6·U·(y/h)·(1 − y/h)        dp/dx = −12·rho·nu·U/h²
Se mide en flujo desarrollado (x = 0,8·L; presión entre 0,5·L y 0,9·L).
"""
import json
import os
import sys

import numpy as np
import pyvista as pv

TOL = 0.01
solver, path = sys.argv[1:]
p = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")))
U, nu, h, L = p["U_m_s"], p["nu_m2_s"], p["h_m"], p["L_m"]

reader = pv.get_reader(path)
reader.set_active_time_value(reader.time_values[-1])
data = reader.read()
if solver == "OpenFOAM":
    mesh, u_name, p_name, rho = data["internalMesh"], "U", "p", 1.0      # p cinemática
else:
    mesh, u_name, p_name, rho = data[0], "Velocity", "Pressure", p["rho_kg_m3"]
xc = mesh.cell_centers().points
u, pres = mesh.cell_data[u_name][:, 0], mesh.cell_data[p_name]

column = np.isclose(xc[:, 0], xc[np.argmin(np.abs(xc[:, 0] - 0.8 * L)), 0], atol=1e-6)
order = np.argsort(xc[column, 1])
y, uc = xc[column, 1][order], u[column][order]
mean = np.trapezoid(np.r_[0, uc, 0], np.r_[0, y, h]) / h
zone = (xc[:, 0] > 0.5 * L) & (xc[:, 0] < 0.9 * L)
dpdx, dpdx_th = np.polyfit(xc[zone, 0], pres[zone], 1)[0], -12 * rho * nu * U / h**2

checks = [
    (abs(mean - U) / U, f"conservación de masa: velocidad media {mean:.6f} m/s, entrada {U:g} m/s"),
    (np.max(np.abs(uc - 6 * U * y / h * (1 - y / h))) / (1.5 * U), f"perfil parabólico, error máximo en {len(y)} celdas"),
    (abs(dpdx - dpdx_th) / abs(dpdx_th), f"caída de presión: {dpdx:.4e}, teoría {dpdx_th:.4e}"),
]
failed = 0
for err, text in checks:
    ok = err < TOL                       # un NaN da False: también es falla
    failed += not ok
    print(f"{'OK   ' if ok else 'FALLA'} {solver}: {text}: diferencia {err:.2%} (límite {TOL:.0%})")
sys.exit(bool(failed))
