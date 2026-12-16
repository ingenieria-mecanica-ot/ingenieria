"""Lectura digital de las curvas W1 y W2 (= K0) de ISO 5049-1:1994, tabla 21 (clase C), acero Fe 360,
tracción y compresión, con el mismo método de fatiga-barras/rev-9-desde-cero/curvas.py (calibración con
la grilla y seguimiento del trazo píxel a píxel; la guía solo da el arranque y desempata curvas vecinas).
Fuente: PDF de la norma, página 40, rasterizada a 600 dpi (pdftoppm -r 600 -f 40 -l 40 -gray -png).
Salida: curvas_w.json (kappa cada 0,025) y curvas_w_control.png.
Uso: python3 curvas_w.py <carpeta con p-40.png>"""
import importlib.util, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('cv', AQUI.parents[1] / 'fatiga-barras/rev-9-desde-cero/curvas.py')
CV = importlib.util.module_from_spec(spec); spec.loader.exec_module(CV)

# guía (lectura a ojo del gráfico, solo arranque y desempate)
GUIA = {('traccion', 'W1'): ([-1, -.8, -.6, -.4, -.2, -.08, 0, 1], [101, 111, 120.5, 132, 148, 160, 175, 175]),
        ('traccion', 'W2'): ([-1, -.8, -.6, -.4, -.2, 0, .2, .27, .4, 1], [82, 89.5, 100, 111, 124, 141, 155, 160, 175, 175]),
        ('compresion', 'W1'): ([-1, -.8, -.6, -.4, -.28, -.15, 1], [105, 113, 126, 143, 160, 175, 175]),
        ('compresion', 'W2'): ([-1, -.8, -.6, -.4, -.2, -.07, .05, 1], [85, 92, 104, 120, 142, 160, 175, 175])}


# tramo de κ en que el trazo de la curva está libre de rótulos (W1, W2 = K0) y se lee; fuera de él se
# prolonga con la pendiente del extremo leído (recta tangente: queda por debajo de la curva, que es convexa)
LIBRE = {('traccion', 'W1'): (-0.86, 1), ('traccion', 'W2'): (-1, 1),
         ('compresion', 'W1'): (-1, -0.60), ('compresion', 'W2'): (-1, -0.47)}


def seguir(osc, kx, eje, paso, hy, vx, guia, signo):
    """Sigue una curva columna por columna sobre la imagen sin limpiar. En cada columna se toman los trazos
    oscuros de espesor de curva (no rótulos), fuera de las líneas de grilla, y se elige el más cercano a la
    prolongación del tramo ya leído; la guía solo acota la búsqueda a ±6 N/mm² (las curvas vecinas distan
    8 N/mm² o más). Donde la curva cruza una línea de grilla no se lee: se interpola."""
    a, b = kx; ppm = paso / 20.0
    gk, gs = np.array(guia[0]), np.array(guia[1])
    out, xs, ys = {}, [], []
    for x in range(int(b - a) + 12, int(a + b) - 3):
        if min(abs(x - v) for v in vx) < 14:
            continue
        k = (x - b) / a
        sg = abs(np.interp(k, gk, gs))
        if sg > 168:
            break
        yg = eje - signo * sg * ppm
        lo, hi = int(yg - 6 * ppm), int(yg + 6 * ppm) + 1
        col = osc[lo:hi, x]; idx = np.where(col)[0] + lo
        cand = []
        if len(idx):
            cortes = np.where(np.diff(idx) > 2)[0]
            for g in np.split(idx, cortes + 1):
                c, e = g.mean(), len(g)
                if not 4 <= e <= 22 or g[0] == lo or g[-1] == hi - 1:
                    continue
                if min(abs(c - h) for h in hy) < 0.5 * e + 6:
                    continue
                cand.append(c)
        if not cand:
            continue
        n = [i for i in range(len(xs)) if xs[i] > x - 80]
        if len(n) > 8:
            m, q = np.polyfit([xs[i] for i in n], [ys[i] for i in n], 1); yp = m * x + q
            c = min(cand, key=lambda c: abs(c - yp))
            if abs(c - yp) > 8:
                continue
        else:
            c = min(cand, key=lambda c: abs(c - yg))
        xs.append(x); ys.append(c); out[k] = abs(eje - c) / ppm
    return out


def main(carpeta):
    img = np.array(Image.open(Path(carpeta) / 'p-40.png').convert('L'))
    osc = img < 140
    kx, eje, paso, hy, vx = CV.calibrar(osc)
    rgb = np.stack([img] * 3, -1)
    res = {}
    malla = np.round(np.arange(-1, 1.0001, 0.025), 3)
    for (nom, det), guia in GUIA.items():
        signo = 1 if nom == 'traccion' else -1
        pts = seguir(osc, kx, eje, paso, hy, vx, guia, signo)
        k = np.array(sorted(x for x in pts if LIBRE[nom, det][0] <= x <= LIBRE[nom, det][1]))
        s = np.array([pts[x] for x in k])
        sm = np.array([np.median(s[max(0, i - 10):i + 11]) for i in range(len(s))])
        assert len(k) > 150 and np.all(np.diff(sm) > -1.5), f'{nom} {det}: lectura no monótona'
        dg = np.abs(sm - np.abs(np.interp(k, *guia))).max()
        hueco = np.diff(k).max()
        print(f'{nom} {det}: {len(k)} columnas, κ de {k[0]:.2f} a {k[-1]:.2f}, σ de {sm[0]:.1f} a {sm[-1]:.1f}; '
              f'mayor hueco Δκ {hueco:.3f}; mayor distancia a la guía {dg:.1f} N/mm²')
        p0, p1 = np.polyfit(k[:60], sm[:60], 1), np.polyfit(k[-60:], sm[-60:], 1)
        fin = np.interp(malla, k, sm)
        fin = np.where(malla < k[0], np.polyval(p0, malla), np.where(malla > k[-1], np.polyval(p1, malla), fin))
        fin = np.minimum(fin, 160.0)
        res[f'C {nom} {det}'] = {float(a): round(float(signo * b), 1) for a, b in zip(malla, fin)}
        for a, b in zip(malla, fin):
            x = int(kx[0] * a + kx[1]); y = int(eje - signo * b / 20 * paso)
            rgb[y - 6:y + 7, x - 6:x + 7] = (255, 0, 0) if det == 'W1' else (0, 90, 255)
    json.dump(res, open(AQUI / 'curvas_w.json', 'w'), indent=0)
    x0, y0, x1, y1 = CV.REG
    Image.fromarray(rgb[y0:y1 + 900, x0:x1]).resize(((x1 - x0) // 2, (y1 + 900 - y0) // 2)).save(AQUI / 'curvas_w_control.png')
    for c, v in res.items():
        print(c, ' '.join(f'{k:+.2f}:{v[k]}' for k in (-1.0, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5)))


if __name__ == '__main__':
    main(sys.argv[1])
