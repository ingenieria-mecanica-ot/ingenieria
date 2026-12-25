"""Demandas para el dimensionamiento del carro, tomadas tal cual de RISA V10 final (Tensores y Pistón).
Regla: cada chequeo usa una sola combinación (la que gobierna ese chequeo), con sus esfuerzos completos.
Combinaciones de tensión: I (ν 1,5), II (ν 1,33), III (ν 1,2) = LC 4 a 46. VU (vuelco, peso propio ×1) y S (servicio) no se usan para tensiones."""
import math, numpy as np
import v10

NU = lambda nombre: 1.5 if nombre.startswith('I-') else 1.33 if nombre.startswith('II-') else 1.2 if nombre.startswith('III-') else None
LC_TENSION = lambda var: {k: v for k, v in v10.leer(var)['lc'].items() if NU(v)}


def ejes_locales(var, barra):
    """Ejes locales RISA por defecto (sin nodo K ni rotación): x de I a J; z paralelo al plano global XZ; y = z × x."""
    R = v10.leer(var); b = R['barras'][barra]
    A, B = np.array(R['nodos'][b['i']]), np.array(R['nodos'][b['j']])
    x = (B - A) / np.linalg.norm(B - A)
    if abs(x[1]) > 0.9999:                       # barra vertical: RISA toma z = global Z
        z = np.array([0, 0, 1.0]); y = np.cross(z, x)
    else:
        z = np.cross(x, [0, 1.0, 0]); z /= np.linalg.norm(z); y = np.cross(z, x)
    return A, B, x, y, z


def fuerza_global(var, barra, lc, sec):
    """Vector fuerza interna de la sección (kN, ejes globales X, Y, Z): N a lo largo de x (RISA: + compresión), Vy, Vz."""
    e = [r for r in v10.esf(var, barra) if r[0] == lc and r[1] == sec][0]
    _, _, x, y, z = ejes_locales(var, barra)
    N, Vy, Vz = e[2], e[3], e[4]
    return -N * x + Vy * y + Vz * z, e


def barras_en(var, p, tol=1.0):
    R = v10.leer(var)
    return [m for m, b in R['barras'].items() if any(max(abs(a - c) for a, c in zip(R['nodos'][b[k]], p)) < tol for k in ('i', 'j'))]


def peor(var, barra, f, secs=(1, 2, 3, 4, 5)):
    """Combinación de tensión y sección que maximizan f(fila) = (lc, sec, N, Vy, Vz, T, My, Mz)."""
    L = LC_TENSION(var)
    filas = [r for r in v10.esf(var, barra) if r[0] in L and r[1] in secs]
    r = max(filas, key=f)
    return dict(lc=r[0], comb=L[r[0]], nu=NU(L[r[0]]), sec=r[1], N=r[2], Vy=r[3], Vz=r[4], T=r[5], My=r[6], Mz=r[7])


if __name__ == '__main__':
    for v in 'TP':
        print('==', v)
        for b in ('M104', 'M105', 'M131', 'M132') if v == 'T' else ('M131', 'M132'):
            if b not in v10.leer(v)['barras']: continue
            t = peor(v, b, lambda r: -r[2]); c = peor(v, b, lambda r: r[2])
            print(f'  {b} tracción máx {-t["N"]:.1f} kN ({t["comb"]}) · compresión máx {c["N"]:.1f} kN ({c["comb"]})')
        for b in ('M111', 'M113'):
            p = peor(v, b, lambda r: math.hypot(r[2], r[3], r[4]), secs=(1,))
            print(f'  pivote {b}: |F| {math.hypot(p["N"], p["Vy"], p["Vz"]):.1f} kN ({p["comb"]}) N {p["N"]} Vy {p["Vy"]} Vz {p["Vz"]} T {p["T"]} My {p["My"]} Mz {p["Mz"]}')
