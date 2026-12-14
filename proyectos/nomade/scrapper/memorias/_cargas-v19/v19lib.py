"""Base de cargas RISA V19 (Drive › 03 - Datos RISA, 14 corridas del 08/12 staging) y propiedades de sección.
Uso: from v19lib import *  ->  POS, SEC[pos] (barra, LC-8, estación, N,Vy,Vz,T,My,Mz), BAR, IX, MEM, NOD, PROP
Convenciones RISA: N>0 compresión; kN, kN·m, mm. LC: 8–17 caso I (×1,5), 18–53 II (×1,33), 54–68 III (×1,2),
69–93 vuelco (pesos ×1, vuelco ×ν_k), 94–96 servicio. Contrapeso: sufijo _27.5 / _40 de la corrida."""
import glob, os, pickle, numpy as np

D = os.environ.get('V19_DIR', '/home/claude/risa/v19')   # caché de prep (fatiga-barras/rev-9/prep_v19.py)
POS = sorted(os.path.basename(f)[4:-4] for f in glob.glob(f'{D}/sec_*.npy'))
SEC = {p: np.load(f'{D}/sec_{p}.npy') for p in POS}
BAR = open(f'{D}/barras.txt').read().split('\n')
IX = {b: i for i, b in enumerate(BAR)}
NOD, MEM = pickle.load(open(os.environ.get('V19_GEO', '/home/claude/risa/geo.pkl'), 'rb'))
RAW = {p: pickle.load(open(f'{D}/{p}.pkl', 'rb')) for p in POS if os.path.exists(f'{D}/{p}.pkl')}   # R reacciones, E extremos, UC code check
LC = np.arange(8, 97)
GRUPOS = {'I': range(8, 18), 'II': range(18, 54), 'III': range(54, 69), 'VU': range(69, 94), 'S': range(94, 97)}
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}
def caso(lc):
    return next(g for g, r in GRUPOS.items() if lc in r)
def cp(pos):            # contrapeso de la corrida [kN]
    return float(pos.rsplit('_', 1)[1])

# ---------------- propiedades de sección (tubos con radio exterior 2t e interior t: criterio del proyecto)
def tubo(b, t, n=4000):
    """A, I, S, Av=A/2, Wt (Bredt aprox. 2(b-t)^2 t) por integración numérica de la sección redondeada."""
    ro, ri = 2 * t, t
    x = (np.arange(n) + 0.5) / n * b - b / 2
    X, Y = np.meshgrid(x, x)
    def dentro(X, Y, h, r):  # cuadrado de semilado h con esquinas de radio r
        qx, qy = np.abs(X) - (h - r), np.abs(Y) - (h - r)
        return ((np.abs(X) <= h) & (np.abs(Y) <= h)) & ~((qx > 0) & (qy > 0) & (qx**2 + qy**2 > r**2))
    m = dentro(X, Y, b / 2, ro) & ~dentro(X, Y, b / 2 - t, ri)
    dA = (b / n) ** 2
    A = m.sum() * dA
    I = (Y[m] ** 2).sum() * dA
    return dict(A=A, I=I, Sy=I / (b / 2), Sz=I / (b / 2), Avy=A / 2, Avz=A / 2, Wt=2 * (b - t) ** 2 * t, tipo='tubo', b=b, t=t)

HEB120 = dict(A=3400.0, Sz=144.0e3, Sy=52.9e3, Avy=120 * 6.5, Avz=2 * 120 * 11 / 1.5, Wt=13.84e4 / 11, tipo='HEB', b=120, t=11)
# HEB 120: catálogo (A 34,0 cm², W_y fuerte 144 cm³, W_z débil 52,9 cm³, I_t 13,84 cm⁴); RISA: Mz = eje fuerte, My = eje débil
_T = {('80X80X6.35'): tubo(80, 6.35), '50X50X4.75': tubo(50, 4.75), '120X120X6.35': tubo(120, 6.35), '80X80X4.763': tubo(80, 4.763)}
SETSHAPE = {'1_Columas C80': '80X80X6.35', '1_Columna C50': '50X50X4.75', '1_Cruces C50': '50X50X4.75',
            '1_Cruces Verticales C80': '80X80X6.35', '1_Larguero C120': '120X120X6.35', '1_Larguero HEB120': 'HEB120',
            '1_Montante C50': '50X50X4.75', '1_Pratt C80': '80X80X6.35', '1_Refuerzo Puente C80': '80X80X6.35',
            '1_Saliente C50': '50X50X4.75', '1_Transversal Puente C80': '80X80X6.35', '1_Union Cinta Puente': '80X80X6.35',
            '2_Columna 50X50 Redler': '50X50X4.75', '2_Columna 80x80 Redler': '80X80X6.35', '2_Refuerzo 50x50 Redler': '50X50X4.75',
            '2_Refuerzo 80x80 Redler': '80X80X6.35', '2_Viga Ruedas Redler': '120X120X6.35'}
# Nota: en RISA los 80×80 del carro figuran con 4,763 mm; el proyecto es 6,35 (memoria de fatiga Rev. 2, §3.4). Se usa 6,35.
NOMBRE = {'1_Columas C80': 'Columnas 80×80', '1_Columna C50': 'Columnas 50×50', '1_Cruces C50': 'Cruces 50×50',
          '1_Cruces Verticales C80': 'Cruces verticales 80×80', '1_Larguero C120': 'Cordón inferior 120×120',
          '1_Larguero HEB120': 'Riel HEB 120', '1_Montante C50': 'Montantes 50×50', '1_Pratt C80': 'Diagonales Pratt 80×80',
          '1_Refuerzo Puente C80': 'Refuerzo de extremo 80×80', '1_Saliente C50': 'Salientes 50×50',
          '1_Transversal Puente C80': 'Transversales 80×80', '1_Union Cinta Puente': 'Postes unión cinta–puente 80×80',
          '2_Columna 50X50 Redler': 'Carro: columnas 50×50', '2_Columna 80x80 Redler': 'Carro: columnas 80×80',
          '2_Refuerzo 50x50 Redler': 'Carro: refuerzos 50×50', '2_Refuerzo 80x80 Redler': 'Carro: refuerzos 80×80',
          '2_Viga Ruedas Redler': 'Carro: viga de ruedas 120×120'}
def prop(m):
    s = SETSHAPE[MEM[m]['set']]
    return HEB120 if s == 'HEB120' else _T[s]
PUENTE = [m for m in BAR if MEM[m]['set'] in SETSHAPE and MEM[m]['set'].startswith('1_')]
CARRO = [m for m in BAR if MEM[m]['set'] in SETSHAPE and MEM[m]['set'].startswith('2_')]

if __name__ == '__main__':
    for k, v in _T.items():
        print(k, {q: round(w, 1) for q, w in v.items() if isinstance(w, float)})
    print(len(POS), POS[:2], len(PUENTE), len(CARRO))
