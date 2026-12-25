"""Testera del carro, propuesta P3 (Fede 19 dic 23:43): garras entre ruedas, testera más corta, espesores menores.
Pesos del STEP «10.04 - Carro Redler - Tensores» (volumen × 7,85 t/m³) y esfuerzos de RISA V12 (barras M2 y M4,
tubo 160×160×4,8 que representa la testera; columnas M21/M22/M5/M6 y diagonales M169–M172), tal como salen.
ISO 5049-1 rige: esfuerzo de RISA (ya ×ν) contra Re = 235 MPa (F-24, e ≤ 16 mm). Uso = σ/Re. Sin modelos propios.
Uso: python testera_p3.py  (imprime todo)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v10

RE = 235.0
# --- Sección de la testera (CAD): ala sup. TT-18 180×12,7 (y 138–150,7); almas TT-24/25 220×4,8 (y −82–138);
#     ala inf. TT-03 180×4,8 (y −86,8–−82) solo entre bloques DRS (|x| < 1070). Ejes: y vertical, z horizontal.
def seccion(t_sup, cerrada):
    R = [(180.0, t_sup, 138 + t_sup / 2, 0.0), (4.8, 220.0, 28.0, -87.6), (4.8, 220.0, 28.0, 87.6)]
    if cerrada: R.append((180.0, 4.8, -84.4, 0.0))
    A = sum(b * h for b, h, _, _ in R)
    yc = sum(b * h * y for b, h, y, _ in R) / A
    Iz = sum(b * h ** 3 / 12 + b * h * (y - yc) ** 2 for b, h, y, _ in R)   # flexión vertical (Mz de RISA)
    Iy = sum(h * b ** 3 / 12 + b * h * z ** 2 for b, h, _, z in R)          # flexión lateral (My)
    ymax = max(abs(138 + t_sup - yc), abs((-86.8 if cerrada else -82) - yc))
    return A, Iz / ymax, Iy / 90.0

def caja(t_sup):
    out = []
    for var in ('T12', 'P12'):
        lc = dict(v10.leer(var)['lc'])
        for m in ('M2', 'M4'):
            for cer in (True, False):
                A, Wz, Wy = seccion(t_sup, cer)
                best = max(v10.esf(var, m), key=lambda r: abs(r[2]) / A + abs(r[7]) * 1e6 / Wz + abs(r[6]) * 1e6 / Wy)
                s = abs(best[2]) * 1e3 / A + abs(best[7]) * 1e6 / Wz + abs(best[6]) * 1e6 / Wy
                out.append((var, m, 'cerrada' if cer else 'abierta (ventana DRS)', lc[best[0]], round(s, 1), round(s / RE, 3)))
    return out

# --- Garra antivuelco entre ruedas: mismo esquema que memorias/antivuelco/garra_carro.py (labio en voladizo)
F_G, NU_G, E_L = 45.966, 1.2, 33.15     # kN ×ν (V19, VU), brazo del labio [mm]: garra_carro_res.json
def garra(t, L):
    return round(6 * F_G * 1e3 * E_L / (L * t ** 2), 1)

if __name__ == '__main__':
    for t in (12.7, 9.5, 6.35):
        print(f'Caja con ala superior {t}:')
        for r in caja(t): print('  ', r)
    for t in (25.4, 15.9, 12.7):
        for L in (260.0, 400.0):
            s = garra(t, L); print(f'Garra PL {t} largo {L}: labio {s} MPa, uso {s / RE:.2f}')
    # autocontrol: el tubo 160×160×4,8 de RISA debe dar A ≈ 2980 mm²
    assert abs(4 * 160 * 4.8 - 4 * 4.8 ** 2 - 2980) < 10
