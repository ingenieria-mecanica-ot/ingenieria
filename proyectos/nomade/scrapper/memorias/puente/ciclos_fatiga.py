"""Ciclos de fatiga del puente por ida y vuelta del carro (criterio del 22 dic 2026).

Un ciclo = el carro sale de un extremo, llega al otro y vuelve. En cada punto se lee la tensión nominal que da RISA en las
7 posiciones, dentro de una misma combinación del caso I (LC 8-17, ya con inercias de arranque y excavación) ÷ 1,5, y se
recorre la secuencia ida + vuelta. Se separan los rangos que contiene esa secuencia (conteo de flujo de lluvia, secuencia
cerrada): r1 = rango completo (una vez por ida y vuelta); r2 = segundo rango, si lo hay.
Uso: PUENTE_V23=<carpeta de .txt.xz> python3 ciclos_fatiga.py
"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent / 'lib'))
import risa, base as B

RECORRIDO_VIDA, CARRERA = 1886e3, 18.04       # m; operacion/REQUISITOS.md (corrida del 13 dic) y R-13
N_VIAJES = RECORRIDO_VIDA / (2 * CARRERA)     # ida y vuelta en la vida
LCS = range(8, 18)
SECC = [('HEB120', 'HEB120'), ('C120', '120X120X6.35'), ('C80', '80X80X6.35'), ('C50', '50X50X4.75')]


def rangos(v):
    """Rangos de la secuencia cerrada ida+vuelta. v: tensión en las posiciones, de izquierda a derecha."""
    s = list(v) + list(v[-2:0:-1])
    k = int(np.argmax(s)); s = s[k:] + s[:k] + [s[k]]
    pila, out = [], []
    for x in s:
        pila.append(x)
        while len(pila) >= 4:
            a, b, c, d = pila[-4:]
            if (b - a) * (c - b) >= 0: del pila[-3]; continue
            if (c - b) * (d - c) >= 0: del pila[-2]; continue
            if abs(c - b) <= abs(b - a) and abs(c - b) <= abs(d - c): out.append(abs(c - b)); del pila[-3:-1]
            else: break
    out.append(max(pila) - min(pila))
    return sorted((r for r in out if r > 1e-9), reverse=True)


assert rangos([0, 1, 2, 3]) == [3]                       # extremos en las puntas: un ciclo
assert rangos([0, 2, 5, 2, 0]) == [5, 5]                 # máximo en el centro, puntas iguales: dos
assert rangos([0, 2, 5, 3, 2]) == [5, 3]                 # máximo en el centro, puntas distintas

if __name__ == '__main__':
    D = [risa.corrida(p) for p in risa.POS]
    print(risa.VIG, 'viajes ida y vuelta en la vida:', f'{N_VIAJES:.3g}')
    fam = {}
    for m, (i, j, s) in D[0]['M'].items():
        sec = next((B.SEC[q] for k, q in SECC if s.startswith('1_') and k in s), None)
        if sec is None or any(m not in d['S'] or d['M'][m][2] != s for d in D): continue
        ix = [[d['LC'].index(l) for l in LCS] for d in D]
        F = np.stack([d['S'][m][q] for d, q in zip(D, ix)])             # (pos, lc, estación, 6)
        N, My, Mz = F[..., 0] * 1e3, F[..., 4] * 1e6, F[..., 5] * 1e6
        sig = np.stack([-N / sec['A'] + a * My / sec['Sy'] + b * Mz / sec['Sz'] for a in (1, -1) for b in (1, -1)]) / 1.5
        r = sig.max(1) - sig.min(1)                                     # (esquina, lc, estación)
        q = np.unravel_index(np.argmax(r), r.shape)
        g = rangos(sig[q[0], :, q[1], q[2]])
        v = sig[q[0], :, q[1], q[2]]
        fam.setdefault(s, []).append((g[0], g[1] / g[0] if len(g) > 1 else 0., m, 8 + q[1], v.round(0).astype(int).tolist()))
    for s, L in sorted(fam.items(), key=lambda t: -max(t[1])[0]):
        a = np.array([x[:2] for x in L]); t = max(L)
        print(f"{s:26s} {len(L):3d} | r1 max {t[0]:5.0f} MPa {t[2]} LC{t[3]} r2/r1 {t[1]:.2f} {t[4]} | con r2/r1>0,8: {(a[:,1]>.8).sum()}; <0,3: {(a[:,1]<.3).sum()}")
    Cf = dict(A=25, B=12, C=4.4, D=2.2, E=1.1, Ep=0.39); th = dict(A=165, B=110, C=69, D=48, E=31, Ep=18)
    for n in (N_VIAJES, 2 * N_VIAJES, 2.19e6):
        print(f'n={n:.3g}', {k: round(max(6900 * (c / n) ** 0.333, th[k])) for k, c in Cf.items()}, 'F', round(max(690 * (1.5 / n) ** 0.167, 55)))
    # Control: variaciones que ocurren con el carro quieto, leídas como diferencia entre combinaciones informadas en la misma
    # posición, ÷ 1,5. Se comparan con el umbral F_TH de AISC (31 MPa en categoría E, 18 en E'); no se cuentan como ciclos.
    pares = {'excavación (I-1a menos I-3a)': (8, 16), 'excavación (I-1d menos I-3a)': (11, 16), 'excavación (I-1e menos I-3a)': (12, 16),
             'puente: arranque contra frenado (I-3a menos I-3b)': (16, 17), 'carro: arranque contra frenado (I-2a menos I-2b)': (14, 15)}
    for nom, (a1, a2) in pares.items():
        L = []
        for p, d in zip(risa.POS, D):
            for m, (i, j, s) in d['M'].items():
                sec = next((B.SEC[q] for k, q in SECC if s.startswith('1_') and k in s), None)
                if sec is None or m not in d['S']: continue
                x = (d['S'][m][d['LC'].index(a1)] - d['S'][m][d['LC'].index(a2)]) / 1.5
                r = (abs(x[:, 0]) * 1e3 / sec['A'] + abs(x[:, 4]) * 1e6 / sec['Sy'] + abs(x[:, 5]) * 1e6 / sec['Sz']).max()
                L.append((r, m, s, p))
        L.sort(reverse=True); r = np.array([x[0] for x in L])
        print(f'{nom}: máx {r[0]:.0f} MPa {L[0][1:]}; barras con más de 31: {len({x[1] for x in L if x[0] > 31})}; más de 18: {len({x[1] for x in L if x[0] > 18})}')
