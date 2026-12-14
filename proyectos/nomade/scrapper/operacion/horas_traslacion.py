"""Horas de vida y arranques de las traslaciones del puente (Z) y del carro (X).

Fuente del ciclo: simulador Rascador_ST_final.html (FLB, 28/10/2026, Drive Otros/Simulaciones),
corrido con correr_vaciado.js y los requisitos R-05 a R-08 (20 m/min, rampa 10 s, reposición de la pila).
Resultado de la corrida: simulador/resultado_requisitos_3000t.json (3000 t recuperadas).
"""
import json, os
H = os.path.dirname(__file__)
r = json.loads(open(os.path.join(H, 'simulador/resultado_requisitos_3000t.json')).read().strip().splitlines()[-1])['r']

M_LOC = 48731.15      # t por locación: 25 etapas × 233,63 t + 185 × 231,8 t (R-03; Programa de despacho de arena.xlsx)
LOC_ANIO = 13         # R-02 (D-52)
VIDA = 5              # años, R-01
N_LOC = LOC_ANIO * VIDA

por_t = {k: r[k] / r['rec_t'] for k in ('tZ_h', 'tX_h', 'time_h', 'startsZ', 'startsX', 'distZ_m', 'distX_m', 'plunges')}
loc = {k: v * M_LOC for k, v in por_t.items()}
vida = {k: v * N_LOC for k, v in loc.items()}

def clase_T(h):  # FEM 2.131 T.2-1.3.2 (leída 11/12)
    lim = [(200, 'T0'), (400, 'T1'), (800, 'T2'), (1600, 'T3'), (3200, 'T4'), (6300, 'T5'), (12500, 'T6'), (25000, 'T7'), (50000, 'T8')]
    return next((c for l, c in lim if h <= l), 'T9')

assert 0.9 < (r['tZ_h'] + r['tX_h'] + r['tIdle_h'] - r['tBoth_h']) / r['time_h'] < 1.1
print(f"Por locación ({M_LOC:,.0f} t): activo {loc['time_h']:.1f} h; puente {loc['tZ_h']:.1f} h; carro {loc['tX_h']:.1f} h")
print(f"Vida ({N_LOC} locaciones): puente {vida['tZ_h']:,.0f} h → {clase_T(vida['tZ_h'])}; carro {vida['tX_h']:,.0f} h → {clase_T(vida['tX_h'])}")
print(f"Arranques en la vida: puente {vida['startsZ']:.2e}; carro {vida['startsX']:.2e}")
print(f"Recorrido en la vida: puente {vida['distZ_m']/1000:,.0f} km; carro {vida['distX_m']/1000:,.0f} km")
print(f"Pasadas (avances del puente contra la pila) en la vida: {vida['plunges']:.2e}")
