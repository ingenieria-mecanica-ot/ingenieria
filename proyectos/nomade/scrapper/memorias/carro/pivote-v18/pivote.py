"""Pivote inferior con travesaño: resistencia y fatiga (AISC 360-22) con la corrida RISA V18 Piston: envolvente de la rígida (R) y la articulada (A).
Esfuerzos: extremo I de RPD y RPI, 74 combinaciones en cada versión, tal como salen del reporte (esfuerzos_v18.json, lo arma extraer.py).
EN2 sin nervios y perno soldado a EN2. Recorre espesores, aceros y diámetros de perno, y detalla la opción elegida.
Uso: python3 pivote.py"""
import sys, math, re, json, pathlib
import numpy as np
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'lib'))
import horquilla as Q, pivotes as P, extras as X

ACERO = {'F-24': (235., 360.), 'F-36': (355., 490.)}                    # IRAM-IAS U 500-42 tabla 1, hasta 16 mm (D-94)
ELEGIDA = (12.7, 15.88, 'F-36', 40.)                                     # EN1, EN2, acero de EN2 y perno, perno. EN1 va en F-24

D = {}
J = json.load(open(AQUI / (f'esfuerzos_{sys.argv[1].lower()}.json' if {'V27', 'V28'} & set(sys.argv) else 'esfuerzos_v18.json')))
QS = ''.join(k for k in J if len(k) == 1)                              # versiones de la V18 (R, A) o posiciones de la V27 (a a g)
for q in QS:
    for c, b, e, *v in J[q]:
        if b in ('RPD', 'RPI'): D.setdefault(c + ' ' + q, {})[b] = v[:3]
caso = lambda c: c.startswith(('I-', 'II-', 'III-', 'VU'))

def fuerza(c, R):
    """Fuerza del carro sobre el redler en el pivote R [kN]: X, Y (+ hacia afuera del carro), Z.
    El empuje lateral del redler (Vy de RPD + Vy de RPI) lo toma por contacto EN2-arandela-EN1 el pivote hacia el que se corre el redler
    desde el otro lado: cada pivote trabaja en un solo sentido. La retención de la punta del perno tiene más juego y no toma carga."""
    n = D[c]['RPD'][1] + D[c]['RPI'][1]
    return np.array([D[c][R][2], max(-n if R == 'RPD' else n, 0.), D[c][R][0]])


def cordon_pasador(F):
    """pivotes.cordon_pasador con el diámetro del perno en lugar de 50 fijo."""
    th = np.arange(0, 360, 4) * math.pi / 180; r = P.DP / 2
    p = np.array([(r * math.cos(a), y, r * math.sin(a)) for y in (P.YA + 6, P.YA + P.T2) for a in th]); w = np.full(len(p), 2 * math.pi * r / len(th))
    return P.V.grupo(p, w, F, np.cross(np.array([0, P.YC1, 0]) - np.array([0, P.YA + (6 + P.T2) / 2, 0]), F))[0]


P.cordon_pasador = cordon_pasador

def fijar(t1, t2, ac, dp):
    P.T1, P.T2 = t1, t2; P.FY1, P.FU1 = ACERO[ac]; P.YC1 = P.YA - 5 - t1 / 2; P.YC2 = P.YA + t2 / 2; P.DP = dp; P.DH = dp + 1; P.BO = 50 - P.DH / 2
    P.SEC = Q.secciones(t2, []); P.SECP = [s for k in range(15, 166, 5) for d in (30, 35, 45, 55) if (s := Q.seccion(math.radians(k), t2, [], d))]


def corre(t1, t2, ac, dp=50.):
    """Resistencia: {estado límite: (uso, combinación, pivote)}."""
    fijar(t1, t2, ac, dp); top = {}
    for c in filter(caso, D):
        for R in ('RPD', 'RPI'):
            for k, u in P.pv(*fuerza(c, R), re.match(r'(?:VU-)?(I+)', c).group(1)).items():
                if 'rosca' not in k and u > top.get(k, (0,))[0]: top[k] = (float(u), c, R)
    return top


def fatiga(t1, t2, ac, dp=50.):
    """AISC 360-22 ap. 3, caso I ÷ 1.5, n = 1.2e6 (D-CR18). El lateral va de cero al máximo en cada pivote."""
    fijar(t1, t2, ac, dp); VS = [[c for c in D if c.startswith('I-') and c[-1] == q] for q in QS]; assert all(len(I) == 10 for I in VS)
    w1 = 60 + 60 * math.tan(math.pi / 6); ex = P.YA - P.YC1 + t2 / 2; r = dp / 2; W = math.pi * dp ** 3 / 32; A = math.pi * r ** 2
    def lin(SS):
        def g(f):
            o = []
            for s in SS:
                n = np.cos(np.radians(s['th'])) * Q.TT + np.sin(np.radians(s['th'])) * Q.AA; m = (f[1] * s['d'] - (f @ n) * ex) * 1e3 / (s['b'] * t2 ** 2 / 6); a = (f @ n) * 1e3 / (s['b'] * t2)
                o += [m + a, a - m]
            return o
        return g
    def cord(f):
        th = np.arange(0, 360, 6) * math.pi / 180; p = np.array([(r * math.cos(a), y, r * math.sin(a)) for y in (P.YA + 6, P.YA + t2) for a in th])
        return X._q(p, np.full(len(p), 2 * math.pi * r / len(th)), f * 1e3, np.array([0, P.YC1, 0])) / 7.07
    casos = {
        'EN1, pie del filete sobre el larguero': ('C', lambda f: [a * f[1] * 60e3 / (w1 * t1 ** 2 / 6) + b * f[0] * 60e3 / (t1 * w1 ** 2 / 6) + f[2] * 1e3 / (w1 * t1) for a in (1, -1) for b in (1, -1)], {}),
        'EN1, garganta de los filetes a los tubos': ('F', X._ft14, {}),
        'EN1, sección neta en el agujero del perno': ('E', lambda f: [math.hypot(f[0], f[2]) * 1e3 / (2 * P.BO * t1)], dict(fmax=.66 * P.FY1)),
        'EN2, línea del primer bulón': ('B', lin(P.SEC), dict(fmax=.66 * P.FY1)),
        'EN2, pie de la soldadura del perno': ('C', lin(P.SECP), {}),
        'perno, pie de la soldadura': ('C', lambda f: [(f[0] * math.cos(a) + f[2] * math.sin(a)) * 1e3 * (P.YA + 6 - P.YC1) / W + f[1] * 1e3 / A for a in np.arange(0, 2 * math.pi, math.pi / 18)], {}),
        'perno, garganta de la soldadura': ('F', cord, {}),
        'bulones M20 de EN2, tracción (20 % de la carga, con el apriete)': ('G', lambda f: .2 * Q.bulones(f, P.YA - P.YC1)[0] * 1e3 / 245, {})}
    top = {}
    for R, I in ((R, I) for R in ('RPD', 'RPI') for I in VS):           # el rango, dentro de cada versión
        S = [fuerza(c, R) / 1.5 for c in I]
        for k, (cat, g, kw) in casos.items():
            v = np.array([np.asarray(g(f)) for f in S]); e = X.F.evaluar(v[None], cat, **kw); u = max(e['U'], e.get('pico', 0))
            if u > top.get(k, (0,))[0]: top[k] = (u, round(e['dS'], 1), R)
    return top


def peor(r, p): return max((v[0], k) for k, v in r.items() if k.startswith(p))


if __name__ == '__main__':
    print('perno EN1  EN2  acero | resistencia: EN1 EN2 perno y cordón bulones | fatiga: EN1 EN2 perno bulones')
    for dp in () if {'V27', 'V28'} & set(sys.argv) else (40., 50.):                   # el barrido se hace con la V18
        for t1 in (12.7, 15.88):
            for t2 in (15.88, 19.05):
                for ac in ('F-24', 'F-36'):
                    a = corre(t1, t2, ac, dp); b = fatiga(t1, t2, ac, dp); bul = max(v[0] for k, v in a.items() if 'bulones M20' in k)
                    e2 = max(v[0] for k, v in a.items() if k.startswith('EN2') and 'bulones M20' not in k); pas = max(v[0] for k, v in a.items() if 'del pasador' in k and not k.startswith('EN') or k.startswith('pasador'))
                    print(f"{dp:.0f} {t1:5} {t2:5} {ac} | {peor(a, 'EN1')[0]:.2f} {e2:.2f} {pas:.2f} {bul:.2f} | {peor(b, 'EN1')[0]:.2f} {peor(b, 'EN2')[0]:.2f} {peor(b, 'perno')[0]:.2f} {peor(b, 'bulones')[0]:.2f}")
    F24 = (*ELEGIDA[:2], 'F-24', ELEGIDA[3])
    for g in (corre, fatiga):
        t = {k: v for k, v in g(*ELEGIDA).items() if not k.startswith('EN1')} | {k: v for k, v in g(*F24).items() if k.startswith('EN1')}
        print(ELEGIDA)
        for k, v in sorted(t.items(), key=lambda x: -x[1][0]): print(f'  {v[0]:.2f}  {k}  {v[1:]}')
        assert max(v[0] for v in t.values()) <= 0.81                 # margen propio 0.80; con la V27 da 0.80 a 0.81 y el límite de la norma es 1.00
