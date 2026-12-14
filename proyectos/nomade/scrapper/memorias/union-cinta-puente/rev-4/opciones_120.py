"""Rev. 4 (en curso): chapa vertical de cada apoyo como L cortada de la esquina del tubo 120×120×6,35 (opción "todo del 120", Fede 9 dic).
Preliminar: flexión de la pata vertical en su raíz con F_t de RISA V19 (fuerza apoyo–cinta, iface_todos.json) a 40 mm
(contacto uniforme en los 80 de altura, SUPUESTO), ancho 200 (STEP UCP 9 dic). Estática ISO 5049-1 §5.3 (×ν contra fy = 235).
Fatiga caso I (÷1,5) contra la t.21 clase C, curva K3 como cota del metal base de la esquina (la curva W no está digitalizada).
L1 = una L; L2 = dos L anidadas (cada una toma la mitad).
Uso: python3 opciones_120.py -> opciones_120.json
"""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, 'iface_todos.json')))
cv = json.load(open(os.path.join(H, '..', 'rev-3', 'curvas_iso5049_t20_t21.json')))
fy, t, b, e = 235.0, 6.35, 200.0, 40.0
S = b*t**2/6
out = {}
for p in sorted(d[next(iter(d))]):
    v = [d[r][p][lc][2] for r in d for lc in d[r][p]]           # F_t (Z global) ×ν, casos I (LC 8–17), 14 corridas
    mx = max(v) if abs(max(v)) >= abs(min(v)) else min(v)
    k = (min(v) if mx == max(v) else max(v))/mx                  # κ = σmin/σmax
    s = abs(mx)*1e3*e/S
    r = dict(Ft_kN=round(mx, 2), kappa=round(k, 2))
    for n in (1, 2):
        sf = s/n/1.5
        r[f'L{n}'] = dict(sigma=round(s/n, 1), U_est=round(s/n/fy, 2),
                          U_fat_K3=round(sf/float(np.interp(k, cv['kappa'], cv['C_t_K3'])), 2),
                          U_fat_K4=round(sf/float(np.interp(k, cv['kappa'], cv['C_t_K4'])), 2))
    out[p] = r
assert len(out) == 22
json.dump(out, open(os.path.join(H, 'opciones_120.json'), 'w'), indent=1)
for p, r in out.items(): print(p, r['Ft_kN'], r['kappa'], r['L1']['U_est'], r['L1']['U_fat_K3'], r['L2']['U_est'], r['L2']['U_fat_K3'])
