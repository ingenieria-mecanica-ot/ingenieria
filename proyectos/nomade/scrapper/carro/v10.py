"""Lectura de los reportes RISA V10 finales (.txt exportados por Fede, 18 dic 2026; copia en datos-v10/).
Tablas: nodos, barras, combinaciones, reacciones, esfuerzos por barra y sección, code check AISC.
Unidades del reporte: kN, kN·m, mm. Los esfuerzos ya traen ν de la ISO 5049-1 (combinaciones de Fede)."""
import gzip, os, functools

H = os.path.dirname(os.path.abspath(__file__))
VAR = {'T': 'Redler_V10_Tensores.txt.gz', 'P': 'Redler_V10_Piston.txt.gz',
       'T12': '../datos-v12/Redler_V12_Tensores.txt.gz', 'P12': '../datos-v12/Redler_V12_Piston.txt.gz',
       'T14': '../datos-v14/Redler_V14_Tensores.txt.gz', 'P14': '../datos-v14/Redler_V14_Piston.txt.gz'}  # V14 = testera final (20 dic)  # V12 = V10 + MONT-1/2 (Fede, 19 dic)
q = lambda s: s.strip("'")


@functools.lru_cache(None)
def leer(var):
    L = [l.split(',') for l in gzip.open(os.path.join(H, 'datos-v10', VAR[var]), 'rt', encoding='latin-1').read().replace('\r', '').split('\n')]
    lc = m = None; fin_reac = False; seq = 0
    R = dict(nodos={}, barras={}, lc={}, reac=[], esf=[], cc={})
    for c in L:
        n = len(c)
        if n == 7 and c[1].startswith("'") and c[6] in ("'No'", "'Yes'"):   # V14 tiene nudos con rótulo propio (PVD, OJD…)
            R['nodos'][q(c[1])] = tuple(float(x) for x in c[2:5])
        elif n == 11 and c[1].startswith("'") and q(c[2]) in R['nodos'] and q(c[3]) in R['nodos']:   # V14: rígidos ROD, RAD…
            R['barras'][q(c[1])] = dict(i=q(c[2]), j=q(c[3]), set=q(c[6]))
        elif n == 17 and c[1].startswith("'"):
            R['lc'][int(c[0])] = q(c[1])
        elif n == 9 and c[2].startswith("'N") and not fin_reac:
            if R['reac'] and int(c[0]) < seq:
                fin_reac = True                     # la tabla siguiente (9 columnas) son desplazamientos
                continue
            seq = int(c[0]); R['reac'].append((int(c[1]), q(c[2]), *map(float, c[3:9])))
        elif n == 10 and c[3].isdigit() and (c[2].startswith("'M") or c[2] == "''"):
            if c[2] != "''":
                lc, m = int(c[1]), q(c[2])          # las filas de las secciones 2..5 traen LC y barra vacíos
            R['esf'].append((lc, m, int(c[3]), *map(float, c[4:10])))
        elif n == 16 and c[1].startswith("'M"):
            R['cc'][q(c[1])] = dict(shp=q(c[2]), uc=float(c[3]), lc=int(c[5]), uv=float(c[6]), lcv=int(c[9]), pnc=float(c[10]), pnt=float(c[11]), mny=float(c[12]), mnz=float(c[13]), cb=float(c[14]), ec=q(c[15]))
    return R


def esf(var, barra):
    """[(lc, sec, N, Vy, Vz, T, My, Mz)] de una barra (N > 0 compresión en RISA)."""
    return [e[:1] + e[2:] for e in leer(var)['esf'] if e[1] == barra]


def reac(var, nodo):
    return [r[:1] + r[2:] for r in leer(var)['reac'] if r[1] == nodo]


def barras_entre(var, pa=None, pb=None, tol=1.0):
    """Barras con un extremo en pa y el otro en pb (coordenadas mm; None = cualquiera)."""
    R = leer(var); out = []
    near = lambda p, x: x is None or max(abs(a - b) for a, b in zip(p, x)) < tol
    for m, b in R['barras'].items():
        A, B = R['nodos'][b['i']], R['nodos'][b['j']]
        if (near(A, pa) and near(B, pb)) or (near(B, pa) and near(A, pb)):
            out.append(m)
    return out


if __name__ == '__main__':
    for v in 'TP':
        R = leer(v)
        print(v, 'nodos', len(R['nodos']), 'barras', len(R['barras']), 'lc', len(R['lc']), 'reac', len(R['reac']), 'esf', len(R['esf']), 'cc', len(R['cc']))
        assert len(R['esf']) > 1000 and len(R['cc']) > 50
