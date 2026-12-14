"""Control del relevamiento de la ISO 5049-1 t.21 (tracción, clase C, Fe 360/430): lee los puntos de las curvas K3 y K4 de
la página escaneada (biblioteca: ISO 5049-1 ... _paginas/p0040.webp) por columnas de píxeles y los compara con
rev-4/curvas_iso5049_t20_t21.json. Uso: python _relevar_t21.py RUTA_p0040.webp -> relevamiento_t21_control.json
Calibración (píxeles del recorte x 600–1700, y 640–1220 de la página a 2471 px de ancho): σ = 0 en y = 531, σ = 200 en y = 27
(grilla cada 20 MPa); κ = −1, 0, +1 en x = 51,5, 560, 1066,5. Se descartan las columnas sobre líneas de grilla verticales."""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent
im = np.array(Image.open(sys.argv[1]).convert('L'))[640:1220, 600:1700] < 120
GRH = [27, 77, 127, 178, 227, 279, 330, 381, 431, 482, 531]
X = lambda k: 560 + k*(506.5 if k >= 0 else 508.5)
S = lambda y: (531 - y)/2.52
CV = json.loads((H.parent / 'rev-4' / 'curvas_iso5049_t20_t21.json').read_text(encoding='utf-8'))
def curvas(x):
    col = im[20:526, int(round(x)) - 1:int(round(x)) + 2].any(1)
    ys = [i + 20 for i, v in enumerate(col) if v and all(abs(i + 20 - g) > 6 for g in GRH)]
    cl = []
    for y in sorted(ys, reverse=True):
        if cl and cl[-1][-1] - y <= 3: cl[-1].append(y)
        else: cl.append([y])
    return [S(np.mean(c)) for c in cl]
out = {}
# κ donde las curvas K3 y K4 son las dos de más abajo y no hay rótulos encima (fuera de −0,2…+0,1 y de las columnas de grilla)
KS = [-0.95, -0.85, -0.75, -0.65, -0.55, -0.45, -0.35, 0.15, 0.25, 0.35, 0.45]
for det, i in (('K4', 0), ('K3', 1)):
    kk, ss, dd = [], [], []
    for k in KS:
        c = [v for v in curvas(X(k)) if v > 20.5]           # el doble trazo de la grilla de 20 MPa queda fuera
        if len(c) > i:
            ref = float(np.interp(k, CV['kappa'], CV[f'C_t_{det}']))
            if abs(c[i] - ref) < 6 and all(abs(c[i] - gg) > 2.5 for gg in range(20, 201, 20)):   # fuera cruces, rótulos y trazos de grilla
                kk.append(k); ss.append(round(c[i], 1)); dd.append(abs(c[i] - ref))
    out[det] = dict(kappa=kk, sigma=ss, dif_max=round(max(dd), 1), dif_media=round(float(np.mean(dd)), 1))
(H / 'relevamiento_t21_control.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print(json.dumps(out))
