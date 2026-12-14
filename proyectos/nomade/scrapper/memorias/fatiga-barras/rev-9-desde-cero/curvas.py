"""Lectura digital de las curvas K3 y K4 de ISO 5049-1:1994, tablas 20 (clase B)
y 21 (clase C), acero Fe 360, tracción y compresión.

Fuente: PDF de la norma (Drive, 02 - Bibliografía Técnica / 02.01), páginas 39 (tabla 20) y
40 (tabla 21), rasterizadas a 600 dpi con pdftoppm:
    pdftoppm -r 600 -f 39 -l 40 -gray -png "<ISO 5049-1 ... 1994.pdf>" p
Método:
  1. Calibración con la grilla del gráfico: líneas verticales en kappa = -1; -0,8; ...; 1 y
     líneas horizontales cada 20 N/mm² a partir del eje (sigma = 0).
  2. Cada curva K3 se sigue columna por columna (1 px = 0,001 en kappa) por continuidad, con
     la pendiente de los últimos 60 px. La lectura de la Rev. 8 (10 puntos) solo da el arranque y
     desempata entre curvas vecinas; el valor sale de los píxeles (centro del trazo). Las líneas
     de la grilla tapan la curva: ese hueco se interpola. Se hacen dos lecturas (sin rótulos y
     solo sin grilla); se descarta la que salta de curva (|sigma_D| tiene que crecer con kappa) o
     deja huecos; si quedan dos, rige la menor punto a punto.
  3. El tope del Fe 360 es 160 N/mm² (línea de la tabla): sigma_D = min(curva, 160).
Salida: curvas.json (kappa cada 0,025) y curvas_control.png (trazo leído, en rojo, sobre la tabla).
K3: calidad especial (D-11). K4: extremos de chapas a escuadra (tabla 18, n.º 442), sin variante K3.
Uso: python curvas.py <carpeta con p-39.png y p-40.png>
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
GUIA = json.load(open(os.path.join(AQUI, '../rev-8/curvas_iso5049_t20_t21.json')))
REG = (1250, 1300, 3450, 3450)  # x0, y0, x1, y1 del gráfico superior (Fe 360 y Fe 430), 600 dpi


def grupos(idx, gap):
    g = []
    for i in idx:
        if g and i - g[-1][-1] <= gap:
            g[-1].append(i)
        else:
            g.append([i])
    return [float(np.mean(a)) for a in g]


def calibrar(osc):
    x0, y0, x1, y1 = REG
    sub = osc[y0:y1, x0:x1]
    vx = [x + x0 for x in grupos(np.where(sub.mean(0) > 0.25)[0], 25)]
    hy = [y + y0 for y in grupos(np.where(sub.mean(1) > 0.25)[0], 25)]
    # eje: la línea horizontal más gruesa
    filas = sub.sum(1)
    eje = y0 + int(np.argmax(filas))
    vx = [v for v in vx if v < x1 - 30]
    assert len(vx) >= 11, f'grilla vertical incompleta: {vx}'
    vx = vx[:11]  # kappa -1 ... 1
    kx = np.polyfit(np.linspace(-1, 1, 11), vx, 1)  # x = a*kappa + b
    arriba = sorted([y for y in hy if eje - 1000 < y < eje - 30], reverse=True)
    paso = np.median(np.diff([eje] + arriba)) * -1  # px por cada 20 N/mm²
    return kx, eje, paso, hy, vx


def limpiar_grilla(osc, hy, eje):
    """Saca solo las líneas horizontales de la grilla y el eje (los rótulos los evita el seguimiento)."""
    m = osc.copy()
    for g in hy:
        m[int(g) - 9:int(g) + 10, :] = False
    m[eje - 20:eje + 21, :] = False
    return m


def limpiar(osc, hy, vx, eje):
    """Saca grilla y rótulos: quedan solo los trazos largos (curvas)."""
    m = osc.copy()
    for g in hy:
        m[int(g) - 9:int(g) + 10, :] = False
    m[eje - 20:eje + 21, :] = False
    lab, n = ndimage.label(m)  # con las verticales de la grilla: las curvas quedan unidas a ellas
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl[0].stop - sl[0].start < 100 and sl[1].stop - sl[1].start < 100:
            m[sl][lab[sl] == i] = False  # rótulo o mancha: menos de 100 px (4 mm) de lado
    return m


def leer_guiado(osc, kx, eje, paso, vx, guia, signo):
    """Sigue la curva por continuidad (pendiente de los últimos 60 px). La guía (lectura de la
    Rev. 8, 10 puntos) solo da el arranque en kappa = -1 y desempata entre curvas vecinas:
    el valor sale de los píxeles de la tabla."""
    a, b = kx
    gk, gs = np.array(guia[0]), np.array(guia[1])
    out, xs, ys = {}, [], []
    for x in range(int(b - a) + 12, int(a + b) - 3):
        if min(abs(x - v) for v in vx) < 12:
            continue
        k = (x - b) / a
        yg = eje - signo * abs(np.interp(k, gk, gs)) / 20.0 * paso
        if xs:
            n = [i for i in range(len(xs)) if xs[i] > xs[-1] - 60]
            m = np.polyfit(xs[n[0]:], ys[n[0]:], 1)[0] if len(n) > 5 else 0.0
            yp = ys[-1] + m * (x - xs[-1]); tol = 10 + 3 * abs(m) + 0.08 * (x - xs[-1])
        else:
            yp, tol = yg, 45
        lo, hi = int(yp - tol), int(yp + tol) + 1
        idx = np.where(osc[lo:hi, x])[0] + lo
        if not len(idx):
            continue
        c = min(grupos(idx, 3), key=lambda c: abs(c - yp) + 0.2 * abs(c - yg))
        if abs((eje - c) / paso * 20.0) > 176:
            break  # la curva llegó al borde superior del gráfico (175)
        xs.append(x); ys.append(c)
        out[k] = (eje - c) / paso * 20.0
    return out


def tabla(pts, signo):
    k = np.array(sorted(pts)); s = np.array([pts[x] for x in k])
    s = np.array([np.median(s[max(0, i - 10):i + 11]) for i in range(len(s))])  # mediana de ±10 px
    malla = np.round(np.arange(-1, 1.0001, 0.025), 3)
    v = np.interp(malla, k, s, right=signo * 160.0)  # pasado el último punto leído la curva está en el tope
    cap = 160.0  # Fe 360 (tablas 20 y 21)
    v = np.sign(v) * np.minimum(np.abs(v), cap)
    return dict(zip(map(float, malla), map(lambda z: round(float(z), 1), v)))


def main(carpeta):
    res, figs = {}, []
    for pag, clase in ((39, 'B'), (40, 'C')):
        img = np.array(Image.open(os.path.join(carpeta, f'p-{pag}.png')).convert('L'))
        osc = img < 140
        kx, eje, paso, hy, vx = calibrar(osc)
        mascaras = {'sin rótulos': limpiar(osc, hy, vx, eje), 'solo grilla': limpiar_grilla(osc, hy, eje)}
        rgb = np.stack([img] * 3, -1)
        for signo, nom, c, det in ((s, n, cc, d) for s, n, cc in ((1, 'traccion', 't'), (-1, 'compresion', 'c')) for d in ('K3', 'K4')):
            lect = {}
            for mn, m in mascaras.items():
                pts = leer_guiado(m, kx, eje, paso, vx, (GUIA['kappa'], GUIA[f'{clase}_{c}_{det}']), signo)
                if not pts:
                    continue
                ks = sorted(pts)

                def hueco_ok(k1, k2):  # hueco corto, o la curva va tapada por una línea de la grilla
                    s1, s2 = abs(pts[k1]), abs(pts[k2]); r = round(s1 / 20) * 20
                    tapada = abs(s1 - r) < 3.5 and abs(s2 - r) < 3.5
                    rotulo = k1 >= -0.3 and k2 <= 0.1 and k2 - k1 < 0.2  # rótulo «50» / «-50» pegado a kappa = 0
                    return k2 - k1 < 0.04 or tapada or rotulo
                # tramo válido: desde kappa = -1 hasta el primer hueco que no se puede cerrar
                corte = next((i for i, (u, w) in enumerate(zip(ks, ks[1:])) if not hueco_ok(u, w)), len(ks) - 1)
                kv = ks[corte]
                llega = abs(pts[kv]) > 155 or kv > 0.95   # llegó al tope: el resto vale 160
                tb = tabla({k: pts[k] for k in ks[:corte + 1]}, signo)
                if not llega:
                    tb = {k: (v if k <= kv else None) for k, v in tb.items()}
                v = [abs(tb[k]) for k in sorted(tb) if tb[k] is not None]
                if not all(y >= x - 3 for x, y in zip(v, v[1:])):  # |sigma_D| crece con kappa: si baja, saltó de curva
                    print(f'{clase} {nom} {det}: lectura "{mn}" descartada (saltó de curva)')
                    continue
                lect[mn] = (kv if not llega else 1.0, tb)
                print(f'   {clase} {nom} {det} [{mn}]: válida hasta kappa = {lect[mn][0]:.2f}')
            assert lect, f'{clase} {nom} {det}: ninguna lectura'
            kmax = max(v[0] for v in lect.values())
            usa = [tb for kv, tb in lect.values() if kv >= kmax - 1e-9]
            if len(usa) == 2:
                dif = max(abs(usa[0][k] - usa[1][k]) for k in usa[0] if usa[0][k] is not None)
                print(f'{clase} {nom} {det}: dos lecturas, diferencia máxima {dif:.1f} N/mm²')
            # si quedan dos, gobierna la de menor |sigma_D| punto a punto (lado seguro)
            fin = {k: (None if usa[0][k] is None else min((u[k] for u in usa), key=abs)) for k in usa[0]}
            if kmax < 1:
                print(f'{clase} {nom} {det}: LECTURA INCOMPLETA, válida hasta kappa = {kmax:.2f}')
            res[f'{clase} {nom} {det}'] = fin
            for k, s in fin.items():
                if s is None: continue
                x = int(kx[0] * k + kx[1]); y = int(eje - s / 20 * paso)
                rgb[y - 6:y + 7, x - 6:x + 7] = (255, 0, 0) if det == 'K3' else (0, 90, 255)
        x0, y0, x1, y1 = REG
        figs.append(Image.fromarray(rgb[y0:y1 + 900, x0:x1]).resize(((x1 - x0) // 3, (y1 + 900 - y0) // 3)))
        print(f'tabla {pag} (clase {clase}): eje y={eje}, {paso:.1f} px cada 20 N/mm², kappa: x = {kx[0]:.1f}·k + {kx[1]:.1f}')
    json.dump(res, open(os.path.join(AQUI, 'curvas.json'), 'w'), indent=0)
    w = sum(f.width for f in figs); h = max(f.height for f in figs)
    lam = Image.new('RGB', (w, h), 'white'); x = 0
    for f in figs:
        lam.paste(f, (x, 0)); x += f.width
    lam.save(os.path.join(AQUI, 'curvas_control.png'))
    for c, v in res.items():
        print(c, ' '.join(f'{k:+.2f}:{v[k]}' for k in (-1.0, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75)))


if __name__ == '__main__':
    main(sys.argv[1])
