"""Datos comunes de las memorias del puente: materiales, secciones, factores y fatiga.

Fuentes (registro del subproyecto):
  - Materiales D-119: tubos con costura IRAM-IAS U 500-2592:2005 TE-20 (Fy 220, Fu 310 MPa), espesor de
    diseño 0,93·t (AISC 360-22 B4.2); chapas y perfiles F-24 IRAM-IAS U 500-42 (Fy 235 hasta 16 mm,
    225 de 16 a 40 mm; Fu 360); piezas roscadas F-36 (Fy 355, Fu 490); electrodo E70 (FEXX 480).
  - Factores D-65/D-66: las combinaciones de RISA ya traen ν (I 1,5; II 1,33; III 1,2). ISO: σ(×ν)
    contra la resistencia sin dividir. AISC: ×ν contra φ·Rn. FS global limpio = ν / U.
  - Fatiga D-52 (clase C), curvas ISO 5049-1 t.20/t.21 leídas en fatiga-barras/rev-9-desde-cero.
    Techo D-101: σD ≤ Fy/ν_I (tubo TE-20 220/1,5 = 146,7 MPa; F-24 235/1,5 = 156,7 MPa).
"""
import importlib.util, json
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
MEM = AQUI.parents[1]
R9 = MEM / 'fatiga-barras' / 'rev-9-desde-cero'

NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}
FY_TUBO, FU_TUBO = 220.0, 310.0   # TE-20, cuadrados y rectangulares
FY_F24, FU_F24 = 235.0, 360.0
def corte(Fy, Fu): return min(0.6 * Fy, 0.45 * Fu)      # AISC 360-22 J4-3 (φ = 1,00) y J4-4 (φ = 0,75), por unidad de área
FY_F36, FU_F36 = 355.0, 490.0
FEXX = 480.0
K_T = 0.93                      # espesor de diseño de tubos (D-94)
FY_RISA = 220.0                 # material del modelo RISA: «IRAM-IAS U 500-2592», Fy 220 MPa (archivo .r3d)


def caso(lc):
    if 8 <= lc <= 17: return 'I'
    if 18 <= lc <= 53 or 97 <= lc <= 132: return 'II'
    if 54 <= lc <= 68: return 'III'
    return None                 # 69–96: vuelco y servicio, fuera de esta memoria


def tubo(b, t, n=3000):
    """Tubo cuadrado de lado b y espesor t (radio exterior 2t, interior t): A, I, S, Av, Wt."""
    ro, ri = 2 * t, t
    x = (np.arange(n) + 0.5) / n * b - b / 2
    X, Y = np.meshgrid(x, x)

    def dentro(h, r):
        qx, qy = np.abs(X) - (h - r), np.abs(Y) - (h - r)
        return (np.abs(X) <= h) & (np.abs(Y) <= h) & ~((qx > 0) & (qy > 0) & (qx ** 2 + qy ** 2 > r ** 2))
    m = dentro(b / 2, ro) & ~dentro(b / 2 - t, ri)
    dA = (b / n) ** 2
    A = m.sum() * dA
    I = (Y[m] ** 2).sum() * dA
    return dict(A=A, I=I, Sy=I / (b / 2), Sz=I / (b / 2), Avy=A / 2, Avz=A / 2, Wt=2 * (b - t) ** 2 * t,
                tipo='tubo', b=b, t=t, Fy=FY_TUBO, Fu=FU_TUBO)


# HEB 120 (catálogo): A 34,0 cm²; W fuerte 144 cm³; W débil 52,9 cm³; It 13,84 cm⁴; tw 6,5; tf 11.
HEB120 = dict(A=3400.0, Sz=144.0e3, Sy=52.9e3, Avy=120 * 6.5, Avz=2 * 120 * 11 / 1.5, Wt=13.84e4 / 11,
              tipo='HEB', b=120, t=11, Fy=FY_F24, Fu=FU_F24)
PERFIL = {'80X80X6.35': (80, 6.35), '50X50X4.75': (50, 4.75), '120X120X6.35': (120, 6.35)}
SEC = {k: tubo(b, K_T * t) for k, (b, t) in PERFIL.items()}
SEC_NOM = {k: tubo(b, t) for k, (b, t) in PERFIL.items()}
SEC['HEB120'] = SEC_NOM['HEB120'] = HEB120

SHAPE = {'1_Columas C80': '80X80X6.35', '1_Columna C50': '50X50X4.75', '1_Cruces C50': '50X50X4.75',
         '1_Cruces Verticales C80': '80X80X6.35', '1_Larguero C120': '120X120X6.35', '1_Larguero HEB120': 'HEB120',
         '1_Montante C50': '50X50X4.75', '1_Pratt C80': '80X80X6.35', '1_Refuerzo Puente C80': '80X80X6.35',
         '1_Saliente C50': '50X50X4.75', '1_Transversal Puente C80': '80X80X6.35'}
NOMBRE = {'1_Columas C80': 'Columnas 80×80', '1_Columna C50': 'Columnas 50×50', '1_Cruces C50': 'Cruces horizontales 50×50',
          '1_Cruces Verticales C80': 'Cruces verticales 80×80', '1_Larguero C120': 'Cordón inferior 120×120',
          '1_Larguero HEB120': 'Riel HEB 120 (cordón superior)', '1_Montante C50': 'Montantes 50×50',
          '1_Pratt C80': 'Diagonales Pratt 80×80', '1_Refuerzo Puente C80': 'Refuerzo de extremo 80×80',
          '1_Saliente C50': 'Salientes 50×50', '1_Transversal Puente C80': 'Transversales 80×80'}
CONTINUOS = {'1_Larguero HEB120', '1_Larguero C120'}


def fy(shape):
    return SEC[shape]['Fy']


# ------------------------------------------------------------------ fatiga
def _r9():
    spec = importlib.util.spec_from_file_location('r9', R9 / 'calc.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R9M = _r9()


def ciclos():
    """Ciclos de la vida (D-TR9, operacion/REQUISITOS.md, corrida del 13 dic): pasadas 4,88e5 (cada una
    con excavación y avance del puente) y arranques del puente 1,70e6. ISO 5049-1 §7.2.1: clase C si
    N > 6e5 (la norma no tiene clase por encima de C)."""
    pas, arr = 4.88e5, 1.70e6
    n = pas + arr
    clase = 'A' if n < 2e5 else 'B' if n <= 6e5 else 'C'
    return dict(pasadas=pas, arranques=arr, N=n, clase=clase)

ciclo = R9M.ciclo                   # σmax, σotro, κ
extremos_libres = R9M.extremos_libres


def ciclo_lc(v, lcs, capf):
    """Ciclo en batch: dentro de cada combinación (LC) se recorren las posiciones del carro; se devuelve el de
    mayor |σmax|/admisible. capf(κ, σmax) -> admisible. Devuelve (σmax, σotro, κ, índice en v)."""
    v = np.asarray(v, float); lcs = np.asarray(lcs)
    best = None
    for lc in dict.fromkeys(lcs.tolist()):
        idx = np.flatnonzero(lcs == lc)
        smax, sotro, kap, i = ciclo(v[idx])
        if abs(smax) < 1e-12:
            continue
        u = abs(smax) / capf(kap, smax)
        if best is None or u > best[0]:
            best = (u, smax, sotro, kap, int(idx[i]))
    return best[1:] if best else ciclo(v)


def sigma_D(clase, grupo, kappa, smax, Fy):
    """σD de las curvas ISO t.20/t.21 (grupo K3/K4) con el techo Fy/ν_I (D-101)."""
    if grupo in ('W1', 'W2'):   # metal base perforado: curvas W1 y W2 = K0 de la t.21, leídas con lib/curvas_w.py
        assert clase == 'C', 'curvas W relevadas solo para la clase C'
        c = _CURV_W[f"C {'traccion' if smax > 0 else 'compresion'} {grupo}"]
        ks = sorted(c)
        return min(abs(float(np.interp(kappa, ks, [c[k] for k in ks]))), Fy / NU['I'])
    return min(R9M.sigma_D(clase, grupo, kappa, smax), Fy / NU['I'])


_CURV_W = {n: {float(k): v for k, v in c.items()} for n, c in
           json.load(open(Path(__file__).resolve().parent / 'curvas_w.json')).items()}
