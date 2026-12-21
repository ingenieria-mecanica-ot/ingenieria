"""Taco antivibración de polietileno bajo la nariz de la grapa de los deslizantes (concepto, 21/12/2026).
Geometría de rev-6/grapa.py (ala inclinada 8 %); material: ficha «Tabla de propiedades» de Dataplast (Proveedor).
Pendiente: STEP nuevos (luz real) y tolerancia del ala laminada de la UPN 140 (norma no disponible)."""
import json, math as m
from pathlib import Path
G = Path(__file__).resolve().parents[1] / 'rev-6'
g = json.loads((G / 'grapa.json').read_text(encoding='utf-8'))
TAS, TS, T6, TF, PEND, X_ESP = 6.35, 19.05, 6.35, 10.0, 0.08, -24.5
XG0, X_ALA = 20.0, 35.5                         # punta de la nariz; punta del ala de la UPN
t_ala = lambda x: TF + PEND*((X_ESP + 30.0) - x)
luz = lambda x: (TAS + TS) - (TAS + T6 + t_ala(x))
H = 0.5                                         # holgura nominal de montaje (a fijar con la tolerancia del ala)
X1 = 35.0; BZ = 64.0                            # cuña de x = 20 a 35, 64 a lo largo de la cinta (ancho de la grapa)
t0, t1 = luz(XG0) - H, luz(X1) - H
A = (X1 - XG0)*BZ
Fup = g['Fup']                                  # N, ×ν (máximo de las 22 120 combinaciones)
FupI = 2369.0/1.5                               # N, servicio, caso I (M646/M647)
p = Fup/A
FC_PE = 250*0.0980665                           # ficha: 250 (unidad no indicada; se toma kg/cm²) -> MPa
MU_PE = 0.25                                    # ficha: coeficiente de deslizamiento del polietileno
Fz = MU_PE*Fup                                  # arrastre del ala sobre el taco cuando corre la cinta
n_t, d_t, e_top = 2, 6.0, 8.0                   # 2 tornillos avellanados M6 por la pata superior de 8
p_ap = Fz/(n_t*d_t*e_top)
R = dict(luz_punta=luz(XG0), luz_fin=luz(X1), t_punta=t0, t_fin=t1, area=A, p_comp=p, uso_comp=p/FC_PE,
         Fz=Fz, p_aplast=p_ap, uso_aplast=p_ap/FC_PE, energia_rel=H/luz(XG0), FupI=FupI)
assert 3.8 < luz(XG0) < 3.9 and t0 > 3 and R['uso_comp'] < 1 and R['uso_aplast'] < 1
json.dump(R, open(Path(__file__).with_name('taco.json'), 'w'), indent=1)
for k, v in R.items(): print(k, round(v, 3))
