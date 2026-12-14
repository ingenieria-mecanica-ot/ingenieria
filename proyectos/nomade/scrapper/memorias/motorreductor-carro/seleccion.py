"""Selección preliminar del motorreductor de traslación del carro del redler (10 dic 2026).
Catálogo Lentax 622 (28-10-2022), pasos de la pág. 6; fs de la pág. 13; tablas págs. 22-25; medidas pág. 48.
Resistencia a la rodadura: FEM 2.131/2.132 (1997) §2-4.2.1, ruedas con rodamientos, mu máx = 0,01 (accionamientos)."""
from math import pi
g = 9.81
# Masas y cargas [kg, N]
m_redler, m_carro = 4500, 1000          # Fede 9 dic (carro 700-1000: se toma 1000)
W_cp = 40e3                             # contrapeso: máximo regulable (lado seguro; Fede: nunca llega a 40)
W_arena = 6.9e3                         # arena en el redler, modelo RISA (handoff C) - a verificar con V19
W = (m_redler + m_carro) * g + W_cp + W_arena
m = W / g
# Cinemática
D = 0.200                               # rueda DRS 200 [m]
v = 20 / 60                             # D-43: 20 m/min
t_a = 3.0                               # SUPUESTO: rampa del variador 3 s (igual criterio que el puente)
a = v / t_a
mu = 0.01                               # FEM 2-4.2.1
F_rod = mu * W
F_acc = m * a
F = F_rod + F_acc
n_mot = 2                               # ruedas motrices
eta = 0.985 ** 3                        # Lentax pág. 5-6: 98,5 % por etapa, 3 etapas (F1T3)
fs = 1.8                                # Lentax pág. 13: grúas, mecanismo de traslación, 16-24 h
n_w = v / (pi * D) * 60                 # rpm de rueda
T_w = F / n_mot * D / 2                 # par por motorreductor en la rueda [N·m]
P_abs = F * v / n_mot                   # potencia absorbida por motor [W]
P_e = P_abs / eta
# Candidato: Lentax F1T3 1,00 HP (0,75 kW), 28,6 rpm, i=49,64, fz=3,95, M útil 239 N·m, eje hueco Ø40 chav. 12x8
Pn, n2, i, fz, Mu = 750, 28.6, 49.64, 3.95, 239
v_50 = n2 * pi * D                      # m/min a 50 Hz
f_20 = 50 * 20 / v_50                   # Hz para 20 m/min
print(f"W = {W/1e3:.1f} kN; m = {m:.0f} kg; a = {a:.3f} m/s2")
print(f"F_rod = {F_rod:.0f} N; F_acc = {F_acc:.0f} N; F total = {F:.0f} N")
print(f"n rueda a 20 m/min = {n_w:.1f} rpm; i ideal (1420 rpm) = {1420/n_w:.1f}")
print(f"Por motor: T = {T_w:.0f} N·m; P_abs = {P_abs:.0f} W; P_e = {P_e:.0f} W; Neq = P_e·fs = {P_e*fs:.0f} W")
print(f"Lentax Nmotor·fz = {Pn*fz:.0f} W >= Neq {P_e*fs:.0f} W -> {'VERIFICA' if Pn*fz>=P_e*fs else 'NO'}; uso {P_e*fs/(Pn*fz):.0%}")
print(f"fz = {fz} >= fs = {fs}: {fz>=fs}; par: T {T_w:.0f} / M útil {Mu} = {T_w/Mu:.0%}; con fs: {T_w*fs/Mu:.0%}")
print(f"Motor: P_e/Pn = {P_e/Pn:.0%} (sin fs); arranque 2,5·Pn = {2.5*Pn:.0f} W")
print(f"Velocidad a 50 Hz = {v_50:.1f} m/min; 20 m/min con variador a {f_20:.1f} Hz")
# Margen para pendiente del riel (flecha del puente) con los 2 motores a Pn, en régimen y en aceleración
F_disp = n_mot * Pn * eta / v
print(f"Fuerza disponible a Pn: {F_disp:.0f} N; margen en aceleración = {(F_disp-F)/W:.2%} de pendiente; en régimen = {(F_disp-F_rod)/W:.2%}")
# Un solo motor (falla de uno): régimen
print(f"Un motor solo en régimen: P = {F_rod*v/eta:.0f} W de {Pn} W")
assert F_disp > F
