"""Regulación con pivote en J2: fuerza y carrera del vínculo de J1 (opciones L1–L4).
Orden de magnitud con el peso del redler solo (45 kN, CG del modelo); a confirmar con RISA (Redler_V8_P1_montaje.r3d).
Coordenadas (y, z) en mm, plano del marco x = ±612,5 de Redler_V8.r3d.
"""
import numpy as np
J1 = np.array([3000, 750.]); J2 = np.array([4394.9, 164.6])
G = np.array([2759, 1676.]); W = 45.0                       # kN, peso del redler y su CG
TIP = np.array([446.6, 3510.1]); DTIP = 65.0                 # punta y regulación vertical pedida, mm
A_EMP, A_TIRO = np.pi/4*63.5**2, np.pi/4*(63.5**2-38.1**2)   # cilindro Moro 70008, mm²

def perp(v): return np.array([-v[1], v[0]])
M = W*(G-J2)[1]/1000                                         # kN·m, momento del peso alrededor de J2 (brazo horizontal = Δz)
r1, rt = J1-J2, TIP-J2
dth = DTIP/abs(perp(rt)[0])                                  # rad, giro para ±65 mm verticales en la punta
dJ1 = dth*np.linalg.norm(r1); t = perp(r1)/np.linalg.norm(r1)  # desplazamiento y dirección de J1
VINC = {"L1 vertical bajo J1": (2300, 750), "L2 horizontal hacia la torre": (3000, -350),
        "L3 a lo largo de M129": (3700, -350), "L4 desde (4400, −1150)": (4400, -1150),
        "L4' desde (4400, −350)": (4400, -350)}
print(f"M alrededor de J2 = {M:.1f} kN·m; giro ±{np.degrees(dth):.2f}°; J1 se mueve ±{dJ1:.1f} mm")
for n, P in VINC.items():
    u = (J1-np.array(P)); L = np.linalg.norm(u); u /= L
    brazo = abs(r1[0]*u[1]-r1[1]*u[0])/1000                        # m
    F = M/brazo/2                                            # kN por lado
    e = abs(t@u)
    print(f"{n}: L {L:.0f} mm, eficiencia {e:.2f}, F {F:.1f} kN/lado, carrera ±{dJ1*e:.1f} mm, "
          f"70008 empujando {F*1e4/A_EMP:.0f} bar")
