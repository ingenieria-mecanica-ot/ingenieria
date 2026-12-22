"""Demanda de los nudos del puente desde RISA (extremos de barra) y búsqueda de la combinación que gobierna.

Convenciones (verificadas por equilibrio de nudos libres, nudos-v19/ejes.py):
  - Ejes globales de RISA: x = luz, y = vertical, z = lateral (±750).
  - Ejes locales: x de I a J; barra vertical: z = ±Z global; si no, z = x × Y; y = z × x.
  - Fuerza del extremo e de la barra sobre el nudo: sg·(N·x + Vy·y + Vz·z), sg = −1 en I y +1 en J (N > 0 compresión).
Estática: corrida vigente risa.VIG (LC 8–68 y 97–132). Fatiga: la misma, LC 8–17 ÷ 1,5.
"""
import numpy as np
import risa, base as B

Y = np.array([0, 1., 0]); Z = np.array([0, 0, 1.])


def ejes(d, m):
    i, j, _ = d['M'][m]
    x = np.subtract(d['N'][j], d['N'][i]); L = np.linalg.norm(x); x = x / L
    if abs(abs(x @ Y) - 1) < 1e-6:
        z = Z if x @ Y > 0 else -Z
    else:
        z = np.cross(x, Y); z /= np.linalg.norm(z)
    return x, np.cross(z, x), z, L


def barras_en(d, n):
    """[(barra, set, extremo, dirección saliente desde el nudo, ejes)]"""
    out = []
    for m, (i, j, s) in d['M'].items():
        for e, nn in (('I', i), ('J', j)):
            if nn == n:
                x, y, z, L = ejes(d, m)
                out.append(dict(m=m, set=s, e=e, dir=x if e == 'I' else -x, ejes=(x, y, z), L=L))
    return out


def nudos_por_firma(d, y, firma):
    """Nudos de RISA a la altura y cuyo conjunto de grupos de barras coincide con firma (lista con repeticiones)."""
    at = {}
    for m, (i, j, s) in d['M'].items():
        at.setdefault(i, []).append(s); at.setdefault(j, []).append(s)
    return sorted([n for n, L in at.items() if abs(d['N'][n][1] - y) < 2 and sorted(L) == sorted(firma)],
                  key=lambda n: (d['N'][n][2], d['N'][n][0]))


# Diagonales de reticulado: momentos y torsión de extremo ignorados (AISC DG 24 §8.4, análisis de pórtico rígido; D-107).
ALMA = {'1_Pratt C80', '1_Cruces C50', '1_Cruces Verticales C80'}
# Refuerzo columna-testera: solo el axil, en sus dos extremos (D-124). El corte sale de los momentos de extremo y se anula con ellos.
AXIL = {'1_Refuerzo Puente C80'}


def extremo(d, lc, b):
    """Esfuerzos locales del extremo (N, Vy, Vz, T, My, Mz) y su acción global sobre el nudo (F, M).
    En las barras de ALMA se toman N y V de RISA y T = My = Mz = 0 (D-107); en las de AXIL, solo N (D-124)."""
    v = d['E'][(lc, b['m'], b['e'])]
    if b['set'] in ALMA:
        v = np.concatenate([v[:3], np.zeros(3)])
    elif b['set'] in AXIL:
        v = np.concatenate([v[:1], np.zeros(5)])
    x, y, z = b['ejes']; sg = -1 if b['e'] == 'I' else 1
    F = sg * (v[0] * x + v[1] * y + v[2] * z)
    M = sg * (v[3] * x + v[4] * y + v[5] * z)
    return v, F, M


class Corridas:
    def __init__(self):
        self.roz = {p: risa.corrida(p, risa.VIG) for p in risa.POS}
        self.v2 = self.roz

    def estatica(self):
        # las dos variantes de RISA V22: cada chequeo queda con una sola corrida y combinación (nunca se mezclan)
        for var in ('V22_Tensores', 'V22_Piston'):
            for p in risa.POS:
                d = self.roz[p] if var == risa.VIG else risa.corrida(p, var)
                for lc in d['LC']:
                    if B.caso(lc):
                        yield p + (' (pistón)' if var.endswith('Piston') else ' (tensores)'), d, lc

    def fatiga(self):
        for p, d in self.v2.items():
            for lc in range(8, 18):
                yield p, d, lc


def gobierna(C, nudos, roles, chequeos):
    """Para cada chequeo (función de (rol -> datos del extremo)) busca la combinación de mayor DCR.
    roles(d, n) -> {rol: barra-dict}; chequeo(ext, caso) -> dict con 'dcr'.
    Devuelve {id: dict(dcr, nudo, pos, lc, caso, res)}."""
    best = {}
    for p, d, lc in C.estatica():
        cs = B.caso(lc)
        for n in nudos:
            R = roles(d, n)
            ext = {k: (b, *extremo(d, lc, b)) for k, b in R.items()}
            for cid, f in chequeos.items():
                r = f(ext, cs)
                if r is None:
                    continue
                if r['dcr'] > best.get(cid, dict(dcr=-1))['dcr']:
                    best[cid] = dict(dcr=r['dcr'], nudo=n, pos=p, lc=lc, caso=cs, res=r)
    return best


def fatiga_ciclos(C, nudos, roles, magnitudes):
    """magnitudes: {id: f(ext) -> tensión de servicio ×1,5 (se divide acá por 1,5)}.
    Devuelve por id y por nudo el ciclo (σmax, σotro, κ) en las 7 posiciones × LC 8–17."""
    ser = {}
    for p, d, lc in C.fatiga():
        for n in nudos:
            R = roles(d, n)
            ext = {k: (b, *extremo(d, lc, b)) for k, b in R.items()}
            for cid, f in magnitudes.items():
                ser.setdefault((cid, n), []).append((f(ext) / B.NU['I'], p, lc))
    out = {}
    for (cid, n), L in ser.items():
        for lc_ in sorted({x[2] for x in L}):          # batch: ciclo dentro de una misma combinación, recorriendo las posiciones
            Ll = [x for x in L if x[2] == lc_]
            v = np.array([a for a, _, _ in Ll])
            smax, sotro, kap, i = B.ciclo(v)
            out.setdefault(cid, []).append(dict(nudo=n, smax=smax, sotro=sotro, kappa=kap, pos=Ll[i][1], lc=lc_,
                                                pos_otro=Ll[int(np.argmin(np.abs(v - sotro)))][1]))
    return out


def pasantes(d, n, conj=None):
    """Barras que pasan por el nudo n sin terminar en él (barras físicas del modelo): [(barra-dict, estación 0..4 más cercana)]."""
    P = np.asarray(d['N'][n], float)
    out = []
    for m, (i, j, s) in d['M'].items():
        if n in (i, j) or (conj and s not in conj):
            continue
        a, b = np.asarray(d['N'][i], float), np.asarray(d['N'][j], float)
        L = np.linalg.norm(b - a); u = (b - a) / L
        t = (P - a) @ u
        if 1 < t < L - 1 and np.linalg.norm(a + t * u - P) < 1.0:
            x, y, z, _ = ejes(d, m)
            out.append((dict(m=m, set=s, e='I', dir=x, ejes=(x, y, z), L=L), int(round(4 * t / L))))
    return out
