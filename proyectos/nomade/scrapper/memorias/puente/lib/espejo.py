"""Corrida reflejada en x (D-127): a cada barra le asigna los esfuerzos de su simétrica respecto del centro del puente.
La fuerza se refleja como vector y el momento como seudovector, en ejes globales; después se vuelve a los ejes locales de la barra.
Así, cualquier cálculo de unión o de barra da también las posiciones del carro que el modelo tiene solo del otro lado."""
import numpy as np
import nudo as ND, base as B

RF, RM = np.diag([-1.0, 1, 1]), np.diag([1.0, -1, -1])
TOL = 12.0                                                              # mm entre un nudo y el reflejo de su simétrico


def pares(d):
    """{barra: (simétrica, invertida)}; invertida: el extremo I de la barra cae sobre el J de la simétrica."""
    N = {k: np.asarray(v, float)[:3] for k, v in d['N'].items()}
    por = {}                                                            # por sección: en el centro el modelo cruza nombres de familia (M7/M630)
    for m, (i, j, s) in d['M'].items():
        if m in d['S']: por.setdefault(B.SHAPE.get(s, s), []).append((m, N[i], N[j]))
    out = {}
    for s, L in por.items():
        A = np.array([[a, b] for _, a, b in L])
        for m, a, b in L:
            ra, rb = RF @ a, RF @ b
            for inv, (p, q) in ((False, (ra, rb)), (True, (rb, ra))):
                e = np.maximum(np.linalg.norm(A[:, 0] - p, axis=1), np.linalg.norm(A[:, 1] - q, axis=1))
                if e.min() < TOL:
                    out[m] = (L[int(e.argmin())][0], inv); break
    return out


def reflejar(d, P=None):
    P = P or pares(d)
    S, E = {}, {}
    for m, (o, inv) in P.items():
        X = np.array(ND.ejes(d, m)[:3], float); Xo = np.array(ND.ejes(d, o)[:3], float)      # filas: x, y, z locales
        sg = -1.0 if inv else 1.0                                       # el eje x se invierte: la fuerza es la de la otra cara del corte
        TF, TM = sg * X @ RF @ Xo.T, sg * X @ RM @ Xo.T
        f = d['S'][o][:, ::-1] if inv else d['S'][o]
        S[m] = np.concatenate([f[..., :3] @ TF.T, f[..., 3:] @ TM.T], -1)
        for lc in range(8, 18):
            for e in 'IJ':
                v = d['E'].get((lc, o, {'I': 'J', 'J': 'I'}[e] if inv else e))
                if v is not None: E[(lc, m, e)] = np.concatenate([TF @ v[:3], TM @ v[3:]])
    return dict(d, S=S, E=E)


if __name__ == '__main__':
    import risa
    for var in (risa.VIG, *[x for x in ('V23_Piston',) if x != risa.VIG]):
        c, i, dd = (risa.corrida(p, var) for p in ('CENTRADO', risa.POS[2], risa.POS[4]))
        P = pares(c); b = [m for m, (_, _, s) in c['M'].items() if s in B.SHAPE and m in c['S']]
        print(var, 'barras', len(b), 'con simétrica', sum(m in P for m in b), 'sin:', [m for m in b if m not in P][:8])
        a = reflejar(i, P); peor = []                                   # la posición izquierda reflejada debe dar la derecha (LC 8, sin fuerzas laterales)
        for m in b:
            if m in P:
                q = a['S'][m][i['LC'].index(8)] - dd['S'][m][dd['LC'].index(8)]; peor.append((np.abs(q[:, 0]).max(), np.abs(q[:, 5]).max(), m))
        print(' dif N [kN] mediana %.2f máx %.2f %s | N máx %.0f' % (np.median([x[0] for x in peor]), max(peor)[0], max(peor)[2], max(np.abs(dd['S'][m][dd['LC'].index(8), :, 0]).max() for m in b)),
              '| dif Mz mediana %.3f máx %.2f' % (np.median([x[1] for x in peor]), max(x[1] for x in peor)))
