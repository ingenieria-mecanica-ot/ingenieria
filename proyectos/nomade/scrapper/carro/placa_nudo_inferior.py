"""Placa del nudo inferior (pivote del redler + diagonal 50×50) — ¿hace falta la PL 1″?

Esfuerzos: RISA V14 (Tensores y Pistón, 20 dic), tal cual (×ν). Cada chequeo con una sola combinación;
se recorren todas las de tensión (I, II, III) y se informa la que gobierna.
- Fuerza del pivote: rígido M111 (PVD–N31), sección 1, ejes globales (X = eje del perno, fuera del plano de la placa).
- Diagonal: M129 (Refuerzo 50×50×3,2), axial.
- Larguero: M16 (80×80×6,35), extremo en N14 (para la tensión de la cara superior, U de AISC K1).

Propuesta evaluada (sin chapa pasante): oreja PL ⅝″ (15,9) F-24 parada SOBRE la cara superior del larguero M16,
centrada en su ancho; dos rigidizadores PL ⅜″ (9,5) a 90°, uno a cada lado de la oreja bajo el ojo, de ancho = ancho del
tubo (apoyan sobre las dos almas). La diagonal 50×50 entra a la oreja con ranura de t + 2 (1 mm por lado).

Uso: python3 placa_nudo_inferior.py   (imprime la tabla de chequeos para t = 12,7 / 15,9 / 19,1 / 22,2)
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, v10, demandas_v10 as D
from dim_v10 import FY, TAU_W

# --- geometría (CAD STEP 10.04 Tensores 2, 21 dic; plano y–z en x = +612,5; cotas desde caras de pieza)
D_PERNO, D_AGUJ = 40.0, 40.5     # perno pivote Ø40, agujero Ø40,5 (CAD)
H_OJO = 60.0                     # centro del ojo sobre la cara superior del larguero (y 800 − 740)
R_OJO = 50.0                     # radio exterior del ojo (contorno actual del CAD, 49,95)
L_BASE = 330.0                   # largo de la base de la oreja sobre el larguero (desde la cara exterior de la columna)
Z_W, A_W = 6.0, 0.7 * 6.0        # filetes de la base: z6 a los dos lados
L_DIAG, Z_D = 100.0, 5.0         # ranura de la diagonal: 100 de largo, 4 filetes z5 (2 por cara de la oreja)
T_RIG = 9.5                      # rigidizadores PL ⅜″
B, T_TUBO = 80.0, 6.35 * 0.93    # larguero 80×80×6,35 TE-20, espesor de diseño 0,93·t (AISC B4.2, D-119)
FY_TUBO = 220.0                  # IRAM-IAS U 500-2592 TE-20 tubo cuadrado (D-119)
A_TUBO = 4 * (B - T_TUBO) * T_TUBO
I_TUBO = (B ** 4 - (B - 2 * T_TUBO) ** 4) / 12; S_TUBO = I_TUBO / (B / 2)


def casos(var):
    L = D.LC_TENSION(var)
    for lc, nom in L.items():
        nu = D.NU(nom)
        F, _ = D.fuerza_global(var, 'M111', lc, 1)
        N129 = max((e for e in v10.esf(var, 'M129') if e[0] == lc), key=lambda e: abs(e[2]))[2]
        e16 = [e for e in v10.esf(var, 'M16') if e[0] == lc and e[1] == 1][0]
        fop = abs(e16[2]) * 1e3 / A_TUBO + (abs(e16[6]) + abs(e16[7])) * 1e6 / S_TUBO   # cara superior (conservador: suma)
        yield lc, nom, nu, F, N129, fop


def chequeos(t, var):
    out = {}
    def put(k, u, nom, nu, txt):
        if k not in out or u > out[k][0]: out[k] = (u, nom, nu, txt)
    for lc, nom, nu, F, N129, fop in casos(var):
        Fx, Fy_, Fz = abs(F[0]), abs(F[1]), abs(F[2]); Fp = math.hypot(Fy_, Fz); Ft = np.linalg.norm(F)
        Fy_t = FY(t)
        # 1 aplastamiento del ojo: ISO 5049-1 tabla 11, σL = 1,75·σa → ×ν: 1,75·Fy
        s = Fp * 1e3 / (D_PERNO * t); put('1 Ojo · aplastamiento', s / (1.75 * Fy_t), nom, nu, f'{s:.0f} / {1.75*Fy_t:.0f} MPa')
        # 2 anillo del ojo (desgarro), método simplificado de dim_v10
        s = Fp * 1e3 / (2 * t * (R_OJO - D_AGUJ / 2)); put('2 Ojo · anillo R50', s / Fy_t, nom, nu, f'{s:.0f} / {Fy_t:.0f} MPa')
        # 3 sección de la base de la oreja: flexión fuera del plano (Fx·h) + flexión en el plano (Fz·h) + normal (Fy)
        Wx = L_BASE * t ** 2 / 6; Wz = t * L_BASE ** 2 / 6
        s = Fx * H_OJO * 1e3 / Wx + Fz * H_OJO * 1e3 / Wz + Fy_ * 1e3 / (L_BASE * t)
        tau = Fz * 1e3 / (L_BASE * t); sv = math.hypot(s, math.sqrt(3) * tau)
        put('3 Base de la oreja · von Mises', sv / Fy_t, nom, nu, f'{sv:.0f} / {Fy_t:.0f} MPa')
        # 4 filetes de la base (2 × z6 × L_BASE): ISO 5049-1 tabla 10, resultante sobre la garganta
        Aw = 2 * L_BASE * A_W
        s_m = Fx * H_OJO * 1e3 / (L_BASE * A_W * (t + A_W))       # cupla entre los dos cordones
        s_n = Fy_ * 1e3 / Aw + Fz * H_OJO * 1e3 / (2 * A_W * L_BASE ** 2 / 6)
        s = math.sqrt((s_m + s_n) ** 2 + (Fz * 1e3 / Aw) ** 2)
        put('4 Filetes z6 de la base', s / (TAU_W[nu] * nu), nom, nu, f'{s:.0f} / {TAU_W[nu]*nu:.0f} MPa')
        # 5 filetes de la diagonal en la ranura (4 × z5 × 100)
        s = abs(N129) * 1e3 / (4 * L_DIAG * 0.7 * Z_D)
        put('5 Filetes z5 de la diagonal', s / (TAU_W[nu] * nu), nom, nu, f'{s:.0f} / {TAU_W[nu]*nu:.0f} MPa')
        # 6 oreja en el corte de la ranura: bloque de la diagonal sobre la oreja (corte en dos planos de 100)
        s = abs(N129) * 1e3 / (2 * L_DIAG * t)
        put('6 Oreja · corte bajo la diagonal', s * math.sqrt(3) / Fy_t, nom, nu, f'τ {s:.0f} MPa')
        # 7 cara superior del larguero: oreja longitudinal con fuerza normal Fy (AISC 360-22 K1-3, DG 24 t.7-2), φ 1,00
        U = min(fop / FY_TUBO, 1.0); qf = 1 - 0.3 * U * (1 + U)
        Rn = FY_TUBO * T_TUBO ** 2 / (1 - t / B) * (2 * L_BASE / B + 4 * math.sqrt(1 - t / B) * qf)
        put('7 Cara del larguero · plastificación (K1-3)', Fy_ * 1e3 / Rn, nom, nu, f'{Fy_:.1f} / {Rn/1e3:.0f} kN, U {U:.2f}')
        # 8 almas del larguero bajo los rigidizadores: la cupla Fx·h baja a las almas (brazo B − t), más Fy/2 por alma
        Pw = Fx * H_OJO / (B - T_TUBO) + Fy_ / 2
        lb = T_RIG + 2 * Z_W; k = 1.5 * T_TUBO
        Ry = FY_TUBO * T_TUBO * (5 * k + lb)                     # AISC 360-22 J10-2 (un alma), φ 1,00
        put('8 Alma del larguero · fluencia local (J10-2)', Pw * 1e3 / Ry, nom, nu, f'{Pw:.1f} / {Ry/1e3:.0f} kN')
    return out


if __name__ == '__main__':
    for var in ('T14', 'P14'):
        for t in (12.7, 15.9, 19.1, 22.2):
            o = chequeos(t, var); g = max(o.items(), key=lambda kv: kv[1][0])
            print(f'{var} PL {t}: gobierna {g[0]} {g[1][0]:.2f} ({g[1][1]})')
            if t == 15.9:
                for k, (u, nom, nu, txt) in sorted(o.items()):
                    print(f'   {k:45s} {u:5.2f}  {nom:7s} ν {nu}  {txt}')
    # chequeo de la cupla: oreja ⅝″ contra 1″, masas
    kg = lambda t, a: t * a * 7.85e-6
    assert abs(kg(10, 1e5) - 7.85) < 1e-9


# --- contorno de la oreja nueva (cotas desde caras de pieza): z' desde la cara del extremo del larguero hacia adentro,
#     y' desde la cara superior del larguero hacia arriba. Nudo de ejes larguero–columna en (40, −40) (tubos 80).
def contorno():
    ojo = (40.0, H_OJO); nodo = (40.0, -40.0)
    ang = math.atan2(0.537, 0.8436)                      # diagonal 50×50: 32,5° sobre la horizontal (STEP)
    u = (math.cos(ang), math.sin(ang)); n = (-u[1], u[0])
    s0 = math.hypot(781.3 - 700.0, 622.2 - 750.0)       # extremo del tubo de la diagonal desde el nudo (STEP): 151,5
    pts = [(0.0, 0.0), (L_BASE, 0.0)]
    pts += [(ojo[0] + R_OJO * math.cos(a), ojo[1] + R_OJO * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 73)]
    for s in (s0, s0 + L_DIAG + 20):
        for w in (-30.0, 30.0):
            pts.append((nodo[0] + s * u[0] + w * n[0], nodo[1] + s * u[1] + w * n[1]))
    pts = [p for p in pts if p[1] >= 0]
    P = hull(pts)
    A = 0.5 * abs(sum(P[i][0] * P[i - 1][1] - P[i - 1][0] * P[i][1] for i in range(len(P))))
    return P, A, s0


def hull(p):
    """Envolvente convexa (cadena monótona de Andrew)."""
    p = sorted(set(p)); cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in p:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(up) >= 2 and cr(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


if __name__ == '__main__':
    P, A, s0 = contorno()
    print(f'oreja: área {A:.0f} mm²; PL ⅝″ {A*15.9*7.85e-6:.1f} kg (hoy EN1 PL 22,2: 15,7 kg); extremo de la diagonal a {s0:.1f} del nudo')
    print('vértices (z′, y′):', [(round(z), round(y)) for z, y in P if abs(math.hypot(z-40, y-H_OJO)-R_OJO) > 0.5])
