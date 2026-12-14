"""Fatiga de barras del puente — Rev. 9 (desde cero). ISO 5049-1:1994 §7; control CIRSOC 301-2018 Ap. 3.

Entradas (todas del repo):
  - Esfuerzos: datos-risa/V19/*.txt.xz (14 corridas RISA V19, D-31), bloque de fuerzas de sección
    (5 estaciones por barra). Caso I = LC 8 a 17 (llevan nu_I = 1,5 en las cargas): se dividen por 1,5.
    Convención RISA: N > 0 compresión; kN, kN·m.
  - Curvas sigma_D K3 y K4: curvas.json (curvas.py, lectura del PDF de la norma, tablas 20 y 21).
  - Piezas soldadas sobre el riel HEB: step_heb.json (step_heb.py, STEP del 7 dic, D-37).
Salida: fat_datos.json (todos los puntos) y resumen por pantalla.

Puntos verificados (alcance: barras del puente, grupos 1_ de RISA):
  E  extremos de barras tubulares soldadas (estaciones 1 y 5): tabla 18 n.º 348, K3.
  C  cordón inferior 120×120 y riel HEB 120, continuos, con barras soldadas en los nudos
     (estaciones 1 y 5) y, en el HEB, el montante soldado a mitad de barra (estación 3):
     tabla 18 n.º 347, K3. El HEB se verifica además en las estaciones 2 y 4 (topes laterales
     sin definir: ver memoria).
  R  extremos de las chapas de cierre R-ALA sobre el HEB, terminadas a escuadra (tal como están
     cortadas): tabla 18 n.º 442, K4 (no hay variante K3 para extremos a escuadra). Tensión: la
     mayor de las dos estaciones de RISA que encierran el extremo (no se interpola).
Ciclo en cada punto y esquina: sigma_max = la de mayor valor absoluto entre las 7 posiciones del
carro y las 10 combinaciones del caso I, con su signo; el otro extremo del ciclo es el valor
algebraico opuesto; kappa = sigma_otro / sigma_max (§7.2.2). Un contrapeso por vez (27,5 o 40 kN).
"""
import csv, glob, json, lzma, os, re
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
V19 = os.path.join(AQUI, '../../../datos-risa/V19')
NU_I = 1.5
LC_I = range(8, 18)

# ---------------------------------------------------------------- ciclos (§7.2.1)
# HTML = "Nomade-Secuencias-Programacion - Chilindrina y Redler STEP.html" (Drive, Otros/Simulaciones/
# Simulaciones HTML/HTML Simulations/Simulaciones, modificado 4 nov 2026), leído el 9 dic 2026:
#   FRAC: 5 pozos x 42 etapas = 210 eventos; las 5 primeras de cada pozo con perfil alternativo (25) y el
#   resto estándar (185); integralT = 231,85 t (estándar) y 233,63 t (alternativo); "210 eventos a 12 por día".
#   RG.swath = 0,725 m (ancho de carril); RPLAN.D = 0,45 m (avance hacia la pila por barrida);
#   cfg.travelMin/Max = -9,247 / 8,791 m: 18,04 m de recorrido -> floor(18,04/0,725) + 1 = 25 carriles.
OPER = dict(anios=5, loc_por_anio=13,                      # Fede, 9 dic (vida 5 años); registro (13 locaciones/año)
            eventos=(185, 25), t_evento=(231.8, 233.6),    # HTML (FRAC, integralT)
            carril=0.725, n_carriles=25, avance=0.45,      # HTML (RG.swath, carriles, RPLAN.D) [m]
            frente=1.0, rho=1.6)                           # SUPUESTO S-026: frente de pila 1 m; 1,6 t/m³ (Fede, 9 dic)


def ciclos(o=OPER):
    arena = sum(n * t for n, t in zip(o['eventos'], o['t_evento']))                   # t por locación
    t_barr = o['avance'] * o['carril'] * o['n_carriles'] * o['frente'] * o['rho']      # t por barrida
    n_loc = o['anios'] * o['loc_por_anio']
    nb = arena / t_barr * n_loc            # barridas en la vida = pasadas del carro sobre cada barra
    npnt = 2 * nb                          # D-38: 2 movimientos del puente por barrida
    n = nb + npnt
    clase = 'A' if n < 2e5 else 'B' if n <= 6e5 else 'C'
    return dict(arena=arena, t_barr=t_barr, n_loc=n_loc, barridas_loc=arena / t_barr, N_barr=nb, N_puente=npnt,
                N=n, clase=clase)


# ---------------------------------------------------------------- secciones
def tubo(b, t, n=4000):
    """Tubo cuadrado con radio exterior 2t e interior t (criterio del proyecto): A, S por integración."""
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
    return dict(A=A, Sy=I / (b / 2), Sz=I / (b / 2))


# HEB 120 (catálogo): A = 34,0 cm²; W fuerte = 144 cm³; W débil = 52,9 cm³. En RISA Mz es el eje fuerte.
HEB120 = dict(A=3400.0, Sz=144.0e3, Sy=52.9e3)
SEC = {'80X80X6.35': tubo(80, 6.35), '50X50X4.75': tubo(50, 4.75), '120X120X6.35': tubo(120, 6.35), 'HEB120': HEB120}
CONTINUOS = {'1_Larguero HEB120', '1_Larguero C120'}


# ---------------------------------------------------------------- lectura de RISA
def leer(path):
    with lzma.open(path, 'rt', encoding='latin-1') as h:
        L = h.read().split('\n')
    nodos, barras = {}, {}
    for l in L:
        if l.count(',') == 6 and "'N" in l:
            r = next(csv.reader([l], quotechar="'"))
            if r[1].startswith('N'):
                nodos[r[1]] = tuple(map(float, r[2:5]))
        elif l.count(',') == 10 and ",'M" in l:
            r = next(csv.reader([l], quotechar="'"))
            if r[1].startswith('M') and r[2].startswith('N'):
                barras[r[1]] = dict(i=r[2], j=r[3], set=r[6])
    a = next(i for i, l in enumerate(L) if l.startswith("1,8,'M1',1,"))
    F = {}
    lc = m = None
    for l in L[a:]:
        p = l.split(',')
        if len(p) != 10 or p[3] in ('I', 'J', 'max', 'min'):
            break
        r = next(csv.reader([l], quotechar="'"))
        if r[1] != '':
            lc, m = int(r[1]), r[2]
        if lc in LC_I and barras[m]['set'] in SETS:
            F.setdefault(m, np.zeros((10, 5, 6)))[lc - 8, int(r[3]) - 1] = list(map(float, r[4:10]))
    return nodos, barras, F


SHAPE = {'1_Columas C80': '80X80X6.35', '1_Columna C50': '50X50X4.75', '1_Cruces C50': '50X50X4.75',
         '1_Cruces Verticales C80': '80X80X6.35', '1_Larguero C120': '120X120X6.35', '1_Larguero HEB120': 'HEB120',
         '1_Montante C50': '50X50X4.75', '1_Pratt C80': '80X80X6.35', '1_Refuerzo Puente C80': '80X80X6.35',
         '1_Saliente C50': '50X50X4.75', '1_Transversal Puente C80': '80X80X6.35', '1_Union Cinta Puente': '80X80X6.35'}
SETS = set(SHAPE)


def tensiones(f, s):
    """f: (..., 6) = N, Vy, Vz, T, My, Mz -> (..., 4) tensión normal en las 4 esquinas [MPa], tracción +, /nu_I."""
    N, My, Mz = f[..., 0], f[..., 4], f[..., 5]
    out = []
    for sy in (1, -1):
        for sz in (1, -1):
            out.append((-N * 1e3 / s['A'] + sy * My * 1e6 / s['Sy'] + sz * Mz * 1e6 / s['Sz']) / NU_I)
    return np.stack(out, -1)


# ---------------------------------------------------------------- curvas
CURV = json.load(open(os.path.join(AQUI, 'curvas.json')))
KG = np.round(np.arange(-1, 1.0001, 0.025), 3)


def sigma_D(clase, det, kappa, smax):
    nom = 'traccion' if smax > 0 else 'compresion'
    c = CURV[f'{clase} {nom} {det}']
    v = np.array([np.nan if c[str(float(k))] is None else c[str(float(k))] for k in KG], float)
    ok = ~np.isnan(v)
    if kappa > KG[ok].max():  # fuera del tramo leído: sigma_D crece con kappa, se toma el último valor leído (lado seguro)
        return abs(v[ok][-1])
    return abs(np.interp(kappa, KG[ok], v[ok]))


def ciclo(serie):
    """serie: valores de una esquina en todas las posiciones y combinaciones."""
    i = int(np.argmax(np.abs(serie)))
    smax = float(serie[i])
    sotro = float(serie.min() if smax > 0 else serie.max())
    return smax, sotro, sotro / smax if smax else 1.0, i


TUBOS = ('_CT', '_C', '_M', '_CUP-E', '_S')   # piezas tubulares soldadas al HEB (sufijo del nombre en el STEP)


def extremos_libres(off=None):
    """Extremos libres a escuadra de las piezas longitudinales soldadas al HEB, en |x| de RISA [mm].
    Familias: 'R-ALA' (chapa de cierre de 6 mm entre las puntas de las alas, extremos rectos) y
    'G' (cartelas G8/G9 de 6 mm bajo el ala inferior, en el plano del alma; el extremo que no apoya
    en un tubo baja a escuadra 72 mm antes del chaflán: vértices (915; z) y (843; z) del STEP).
    Un extremo de cartela a <= 2 mm de un tubo está soldado al tubo y no es libre.
    El STEP está corrido respecto de RISA: se alinea la columna del extremo (CT) con el nudo de RISA
    x = ±10 313 (off = |z_CT| - 10 313)."""
    R = json.load(open(os.path.join(AQUI, 'step_heb.json')))
    ext = {}
    for h in R:
        z0 = h['caja'][2]
        ct = [z0 + (p['desde'] + p['hasta']) / 2 for p in h['piezas'] if p['pieza'].endswith('_CT')]
        o = abs(ct[0]) - 10313.0 if off is None else off
        tubos = [(p['desde'], p['hasta']) for p in h['piezas'] if p['pieza'].endswith(TUBOS)]
        for p in h['piezas']:
            fam = 'R-ALA' if 'R - ALA' in p['pieza'] else 'G' if re.search(r'G[89]_G[89]', p['pieza']) else None
            if not fam:
                continue
            for s in (p['desde'], p['hasta']):
                if fam == 'G' and any(a - 2 <= s <= b + 2 for a, b in tubos):
                    continue
                ext.setdefault(round(abs(z0 + s) - o), set()).add(fam)
    return {k: sorted(v) for k, v in sorted(ext.items())}, o


# ---------------------------------------------------------------- control CIRSOC 301-2018 Ap. 3 (lado a lado)
FY = 235.0                   # F-24 (registro: F-24 = Fe 360) [MPa]
CIRSOC_CAT = {'E1': (3.9e8, 18.0), 'E': (11e8, 31.0), 'D': (22e8, 48.0)}   # Tabla 3.1: E', E y D (Cf, FTH [MPa])


def F_SR(cat, N):
    """Ec. (3.1): F_SR = (327 Cf / N)^0,333 >= F_TH [MPa]."""
    cf, fth = CIRSOC_CAT[cat]
    return max((327.0 * cf / N) ** 0.333, fth)


def main():
    cic = ciclos()
    clase = cic['clase']
    print('Ciclos:', {k: (round(v) if isinstance(v, float) else v) for k, v in cic.items()})
    runs = sorted(glob.glob(os.path.join(V19, '*.txt.xz')))
    por_cp = {}
    for f in runs:
        m = re.search(r'Integrado_(.+)_(27\.5|40)\.txt\.xz', os.path.basename(f))
        pos, cp = m.group(1), float(m.group(2))
        nodos, barras, F = leer(f)
        por_cp.setdefault(cp, {})[pos] = F
    pos_l = sorted(next(iter(por_cp.values())))
    assert len(pos_l) == 7 and all(len(v) == 7 for v in por_cp.values())
    rala, off = extremos_libres()
    print('Extremos libres |x| [mm]:', rala, ' corrimiento STEP-RISA', off)

    puntos = []
    for cp, P in por_cp.items():
        for mb in sorted(P[pos_l[0]], key=lambda s: int(s[1:])):
            st = barras[mb]['set']; sec = SEC[SHAPE[st]]
            arr = np.stack([P[p][mb] for p in pos_l])          # (7 pos, 10 LC, 5 est, 6)
            sig = tensiones(arr, sec)                           # (7, 10, 5, 4)
            xi, xj = nodos[barras[mb]['i']][0], nodos[barras[mb]['j']][0]
            if st == '1_Larguero HEB120':
                cand = [('C', e, 347, 'K3') for e in range(5)]
                Lm = abs(xj - xi)
                for xe, fam in rala.items():  # extremo libre dentro de la barra (no en los nudos)
                    lo, hi = sorted((abs(xi), abs(xj)))
                    if lo + 1 < xe < hi - 1 and np.sign(xi) * np.sign(xj) >= 0:
                        d = abs(xe - abs(xi)) / Lm * 4       # posición en estaciones desde I
                        for e in sorted({int(np.floor(d)), int(np.ceil(d))}):
                            cand.append(('R', e, 442, 'K4', xe, '+'.join(fam)))   # hoy: a escuadra
                            cand.append(('P', e, 342, 'K3', xe, '+'.join(fam)))   # propuesta: transición R >= 50 mm y finales amolados
            elif st in CONTINUOS:
                cand = [('C', 0, 347, 'K3'), ('C', 4, 347, 'K3')]
            else:
                cand = [('E', 0, 348, 'K3'), ('E', 4, 348, 'K3')]
            for c in cand:
                tipo, e, caso, det = c[:4]
                cat = {'R': 'E1', 'P': 'D'}.get(tipo)   # P con chaflán recto en vez de radio: 'E' (Uc_E)
                for q in range(4):
                    serie = sig[:, :, e, q].ravel()
                    smax, sotro, kap, i = ciclo(serie)
                    sD = sigma_D(clase, det, kap, smax)
                    ip, il = divmod(i, 10)
                    dsig = abs(smax - sotro)
                    fsr = F_SR(cat, cic['N']) if cat else None
                    puntos.append(dict(barra=mb, set=st, cp=cp, tipo=tipo, est=e + 1, esq=q, caso=caso, det=det,
                                       xe=c[4] if len(c) > 4 else None, fam=c[5] if len(c) > 5 else None,
                                       smax=smax, sotro=sotro, kappa=kap, dsig=dsig, sD=sD, U=abs(smax) / sD,
                                       cat=cat, FSR=fsr, Uc=dsig / fsr if fsr else None,
                                       Uc_E=dsig / F_SR('E', cic['N']) if tipo == 'P' else None, U066=abs(smax) / (0.66 * FY),
                                       pos=pos_l[ip], lc=il + 8))
    json.dump(dict(ciclos=cic, oper=OPER, puntos=puntos, rala=rala, off=off),
              open(os.path.join(AQUI, 'fat_datos.json'), 'w'))
    # resumen: peor por barra y tipo, el peor contrapeso
    peor = {}
    for p in puntos:
        k = (p['barra'], p['tipo'])
        if k not in peor or p['U'] > peor[k]['U']:
            peor[k] = p
    top = sorted(peor.values(), key=lambda p: -p['U'])
    print(f"puntos {len(puntos)}; U > 1: {sum(1 for p in peor.values() if p['U'] > 1)} barras-tipo")
    for p in top[:25]:
        print(f"{p['barra']:5s} {p['set'][2:24]:22s} {p['tipo']} e{p['est']} {p['det']} cp{p['cp']:4.1f} "
              f"smax {p['smax']:7.1f} k {p['kappa']:+.2f} sD {p['sD']:6.1f} U {p['U']:.2f} {p['pos']} LC{p['lc']}"
              + (f" xe={p['xe']}" if p['xe'] else ''))
    # por grupo
    g = {}
    for p in top:
        k = (p['set'], p['tipo'])
        if k not in g or p['U'] > g[k]['U']:
            g[k] = p
    print('--- máximo por grupo')
    for (s, tp), p in sorted(g.items(), key=lambda kv: -kv[1]['U']):
        print(f"{s:28s} {tp} U {p['U']:.2f} ({p['barra']} e{p['est']}, {p['det']})")


if __name__ == '__main__':
    main()
