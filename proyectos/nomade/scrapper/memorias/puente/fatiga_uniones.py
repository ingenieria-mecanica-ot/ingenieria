"""Fatiga (AISC 360-22 Apéndice 3) de las uniones abulonadas UA-1, UA-4, UA-5, UA-6 y UA-7. Mismas fuerzas por bulón, por filete y por
sección que la verificación a resistencia; rango y ciclos de lib/fatiga.py. UA-2 y UA-3: el modelo no les pasa fuerza (sin rango).
Chapas de las juntas de deslizamiento crítico: bruta 2.1 B, rige; neta 1.5 C, control (campo «control», no entra en el uso); alma del riel: 1.5 C.
Bulones pretensados a 179 kN (D-126): 20 % de la tracción cíclica (3.4), categoría G; el corte va por fricción y se controla en las chapas.
Uso: PUENTE_V28=<carpeta> python3 fatiga_uniones.py [UA1 …]   -> fatiga_uniones.json"""
import importlib.util, json, math, sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI / 'lib'), str(AQUI)]
import base as B, fatiga as F, nudo as ND

DIR = dict(UA1='UA1-junta-EIHI', UA4='UA4-empalme-BPJ', UA5='UA5-brida-BLT', UA6='UA6-brida-BS', UA7='UA7-brida-BSR')
AT = math.pi / 4 * (20 - .9382 * 2.5) ** 2                               # A-3-7M, M20
SG4 = [(a, b) for a in (1, -1) for b in (1, -1)]


def modulo(u):
    p = AQUI / 'uniones' / DIR[u]; sys.path.insert(0, str(p))
    sp = importlib.util.spec_from_file_location(u, p / ('nucleo.py' if u == 'UA1' else 'calc.py')); m = importlib.util.module_from_spec(sp)
    sys.modules[u] = m; sp.loader.exec_module(m); return m


FY = {'BPJ-R': 345., 'Base': B.FY_F36 if hasattr(B, 'FY_F36') else 345., 'Larguero': B.FY_TUBO}           # el resto, F-24
def fy(k): return next((v for a, v in FY.items() if k.startswith(a)), B.FY_F24)


def bulon(t): return .2 * np.asarray(t) / AT                              # 3.4: 20 % de la carga cíclica
def esq(N, M1, M2, A, S1, S2): return np.array([N / A + a * M1 / S1 + b * M2 / S2 for a, b in SG4])


def ua1(m, d, lc, ins):
    """Larguero inferior M639 / M637: chapa central EI entre dos chapas HI."""
    v = d['E'][(lc, m.BARRA[ins], 'J')]; o = {}
    q = lambda pl: field(m, v, pl)
    _, c, bl = m.bulones(v, 1, 1)
    o['Bulón a tracción'] = (bulon([b['Nt'] for b in bl]), 'G')
    for nom, us, sec, k in (('EI bruta', (m.U_BE, m.U_HI[0]), m.SG_EI, 'B'), ('EI neta', m.COLS, m.SN_EI, 'C')):
        o[nom] = (np.concatenate([esq((f := m.fuerzas(v, u))['P'], f['Mz'], f['My'], sec['A'], sec['Sz'], sec['Sy']) for u in us]), k)
    for nom, us, sec, k in (('HI bruta', (m.U_BH, m.U_EI[1]), m.SG_HI, 'B'), ('HI neta', m.COLS, m.SN_HI, 'C')):
        o[nom] = (np.concatenate([esq((f := m.fuerzas(v, u))['P'], f['Mz'], f['My'], 2 * sec['A'], 2 * sec['Sz'], m.S_HIc * sec['A']) for u in us]), k)
    # 4.1: metal base donde terminan los filetes longitudinales, en la boca de cada larguero
    f = m.fuerzas(v, m.U_BE); o['Chapa EI en la boca del larguero'] = (esq(f['P'], f['Mz'], f['My'], m.SG_EI['A'], m.SG_EI['Sz'], m.SG_EI['Sy']), 'E')
    f = m.fuerzas(v, m.U_BH); o['Chapas HI en la boca del larguero'] = (esq(f['P'], f['Mz'], f['My'], 2 * m.SG_HI['A'], 2 * m.SG_HI['Sz'], m.S_HIc * m.SG_HI['A']), 'E')
    for pl in ('EI', 'HI'): o[f'Filetes tubo–{pl}, garganta'] = (q(pl) / (.707 * m.H_W), 'F')
    b = d['S'][m.BARRA[ins]][d['LC'].index(lc), 4]
    o['Larguero en la ranura, neta'] = (F.esquinas(b, '120X120X6.35') * 1.5 * m.CORDON['Ag'] / m.CORDON['An'], 'E')
    return o


def campo(P, W, Fz, M):
    L = W.sum(); r = P - (P * W[:, None]).sum(0) / L
    K = sum(w * (x @ x * np.eye(3) - np.outer(x, x)) for x, w in zip(r, W))
    return Fz / L + np.cross(np.linalg.pinv(K) @ M, r)


def field(m, v, pl):
    import verif as V
    segs, _, _ = m.lineas_sold(pl, 1); P, W = V.lineas(segs, 60); f = m.fuerzas(v, P.mean(0)[0])
    return campo(P, W, np.array([f['N'], f['Vy'], f['Vz']]), np.array([f['T'], f['My'], f['Mz']]))


def ua4(m, d, lc, bar):
    N, Vy, Vz, T, My, Mz = d['E'][(lc, bar, 'J')]; o = {}
    o['Bulón a tracción'] = (bulon([a * m.kV * Vz * 1e3 + b * T * 1e6 / (m.n_b * m.c_T) for a, b in SG4]), 'G')
    for pz, c in m.CH.items():
        t = c['t']; M1 = Vy * 1e3 * m.sc * t / m.SUMT; M2 = Vz * 1e3 * m.sc * t ** 3 / m.SUMT3; h, dn = m.hp, c['dh'] + 2
        o[f'BPJ-{pz} bruta'] = (esq(0, M1, M2, 1, t * h ** 2 / 6, h * t ** 2 / 6), 'B')
        o[f'BPJ-{pz} neta'] = (esq(0, M1, M2, 1, t * (h ** 3 - dn ** 3) / 6 / h, (h - dn) * t ** 2 / 6), 'C')
    o['Alma del riel en los agujeros, neta'] = (F.esquinas(d['S'][bar][d['LC'].index(lc), 4], 'HEB120') * 1.5 * m.A_H / (m.A_H - 24 * 6.5), 'C')
    return o


def ua5(m, d, lc, n):
    sx, sz = m.D.NUDOS[n]; rN = np.array(d['N'][n], float); a = m.D.accion(d, lc, m.D.barras(d, n)); o = {}
    Fz = sum(f for f, _ in a.values()) * 1e3; M = sum(x for _, x in a.values()) * 1e6
    T = m.fuerzas_pernos(Fz, M, rN, sx, sz)['T']; o['Bulón a tracción'] = (bulon(T), 'G')
    P, W = m.grupo_risa(m.filete_UT(), sx, sz); o['Filete base–testera, garganta'] = (m.campo(P, W, Fz, M, rN)[0] / (.707 * m.H_W), 'F')
    g, u = m.flex_G(T)['sig'], m.flex_UT(T)['sig']                        # una tensión por línea de flexión
    for k in ('arriba', 'abajo', 'adentro', 'afuera'): o[f'Placa BLT-G a flexión, línea {k}'] = (np.array([g.get(k, 0.)]), 'C')
    o['Base BLT-UT a flexión'] = (np.array(list(u.values())), 'C')
    for lin, w in (('abajo', 'inferior'), ('afuera', 'exterior')):         # nervios G3 (D-136)
        r = m.nervio(T, lin); n = m.NV; s = np.array([2 * r['qp'] / n['t']])
        o[f'Filetes nervio {w}–cordón, garganta'] = (np.array([r['qv'], r['qm']])[None] / (.707 * n['h']), 'F')
        o[f'Filetes nervio {w}–placa, garganta'] = (np.array([r['qp'] / (.707 * n['h'])]), 'F')
        o[f'Nervio {w} junto a la placa, pie'] = (s, 'C'); o[f'Nervio {w} junto a la placa, raíz'] = (s, 'C2', dict(w=n['h'], tp=n['t']))
    return o


def ua6(m, d, lc, n):
    A = m.acciones(d, lc, n); Fz = sum(a[0] for a in A.values()); M = sum(a[1] for a in A.values()); o = {}
    _, cb = m.bulones(d, n); t = m.fuerzas_bulones(d, n, Fz, m.traslada(Fz, M, cb))[1]
    o['Bulón a tracción'] = (bulon(t), 'G')
    o['Filete base–testera, garganta'] = (m.campo(m.lineas_ut(d, n), Fz, M)[1] / (.707 * m.H_UT), 'F')
    o['Placa BS-G a flexión'] = (t * m.B_FLEX / (m.P_FLEX * m.G['t'] ** 2 / 6), 'C')
    return o


def ua7(m, d, lc, inst):
    b = m.barra(d, *inst); Fz, M, _ = m.accion(d, lc, b, 'A'); t, _, _ = m.bulones(Fz, M); o = {}
    o['Bulón a tracción'] = (bulon(np.maximum(t, 0)), 'G')
    for k, g in m.GRUPOS.items(): o[g['nombre'] + ', garganta'] = (m.campo(g, Fz, M) / (.707 * g['h']), 'F')
    o['Chapa G1, Whitmore'] = (np.array([Fz @ m.A_TUBO / (m.BW * m.T_G1)]), 'E')
    Mb = M + np.cross(m.P_APP - np.array([0, 12.7, (-74.8 + 70) / 2]), Fz); s = esq(Fz[1], Mb[0], Mb[2], m.T_G1 * m.L_G1, m.T_G1 * m.L_G1 ** 2 / 6, m.L_G1 * m.T_G1 ** 2 / 6)
    o['Chapa G1 en la placa, pie'] = (s, 'C'); o['Chapa G1 en la placa, raíz'] = (s, 'C2', dict(w=m.GRUPOS['W2']['h'], tp=m.T_G1))
    o['Placa BSR-G a flexión'] = (np.maximum(t, 0) * m.BP / (m.P_EF * m.T_G ** 2 / 6), 'C')
    return o


def tarea(a):
    u, var = a; m = modulo(u); E = F.estados(var); d0 = E[0][2]; best = {}
    L = dict(UA1=lambda: list(m.BARRA), UA4=lambda: list(m.INST), UA5=lambda: list(m.D.NUDOS), UA6=lambda: m.nodos(d0), UA7=lambda: list(m.INST))[u]()
    f = globals()[u.lower()]
    for x in L:
        S = {}
        for p, r, d in E:
            for lc in F.LCS:
                for k, w in f(m, d, lc, x).items(): S.setdefault(k, []).append(w)
        for k, w in S.items():
            v = np.array([z[0] for z in w]).reshape(len(E), len(F.LCS), *np.shape(w[0][0])) / 1.5
            G = w[0][1] == 'G'
            r = dict(F.evaluar(v, w[0][1], fmax=None if G or w[0][1] == 'F' else .66 * fy(k), **(w[0][2] if len(w[0]) > 2 else {})), inst=str(x), var=var)
            if G:                                                   # 3.4: 20 % de la tracción total, permanente incluida; umbral como admisible
                r.update(dS=float(np.abs(v).max()), n=F.N2, FSR=F.fsr('G', F.N2, None, None)[0]); r['U'] = r['dS'] / r['FSR']; r['smax'] = r['dS']
            if k.endswith(' neta') and k[:3] in ('EI ', 'HI ', 'BPJ'): r['control'] = True
            a = best.get(k, r); pm = max((a.get('pico', 0), a.get('picoen')), (r.get('pico', 0), str(x)), key=lambda z: z[0])
            best[k] = b = r if r['U'] >= a['U'] else a
            if pm[0]: b.update(pico=pm[0], picoen=pm[1])
    return u, best


if __name__ == '__main__':
    us = sys.argv[1:] or list(DIR); out = AQUI / 'fatiga_uniones.json'; R = json.loads(out.read_text()) if out.exists() else {}
    with ProcessPoolExecutor(3, mp_context=get_context('spawn'), max_tasks_per_child=1) as ex:
        for u in us: R[u] = {}
        for u, b in ex.map(tarea, [(u, v) for u in us for v in F.VARS]):
            for k, r in b.items():
                a = R[u].get(k, r); pm = max(a, r, key=lambda z: z.get('pico', 0)); pm = (pm.get('pico', 0), pm.get('picoen'))
                R[u][k] = b_ = r if r['U'] >= a['U'] else a
                if pm[0]: b_.update(pico=pm[0], picoen=pm[1])
    out.write_text(json.dumps(R, ensure_ascii=False, indent=0))
    for u in us:
        print('==', u)
        for k, r in sorted(R[u].items(), key=lambda z: -z[1]['U']):
            print(f"  {k:38s} U {r['U']:.2f} pico {r.get('pico', 0):.3f} dS {r['dS']:.0f} dQ {r['dQ']:.0f} n {r['n']:.1e} FSR {r['FSR']:.0f} {r['cat']} max {r['smax']:.0f} min {r['smin']:.0f} {r['inst']} {r['var'][4:]} iso {r.get('iso', {}).get('U', 0):.2f}")
