"""Datos de RISA V28 Pistón (vigente, D-CR46) para los 22 postes de la cinta. 7 corridas: las 7 posiciones del carro.
Uso: python datos_v28.py -> v28_postes.json.xz, v28_iface.json.xz, v28_ts.json (con las 5 estaciones de la TS, para sus diagramas), v28_uc.json, v28_pie.json (esfuerzos ×ν, kN y kN·m, tal como salen de RISA).
Interfaz: extremo J del poste, N comprime (= +Y), Vy = −X, Vz = +Z (control numérico contra rev-4/datos_v2.py).
TS M42 (bajo el fijo): 5 estaciones y el pie del poste, a 195 del extremo, desde la estación vecina de cada lado (M_y = M_y,i + V_z·x; M_z = M_z,i − V_y·x: signos controlados entre estaciones)."""
import glob, json, lzma, os, pathlib, pickle
from concurrent.futures import ProcessPoolExecutor
import numpy as np
H = pathlib.Path(__file__).resolve().parent; SRC = os.environ.get('V28_PKL', '/mnt/project-files/scrapper/datos-risa-V28/pkl') + '/*.pkl'
A, S, T_ = 1870.71, 1.704e6/40, 6.35; AM = (80 - T_)**2
LCU = [*range(8, 69), *range(97, 133)]
def leer(f):
    d = pickle.load(open(f, 'rb')); ix = {l: i for i, l in enumerate(d['LC'])}
    P = [m for m, v in d['M'].items() if v[2] == '1_Union Cinta Puente']; assert len(P) == 22
    post = {m: {str(s + 1): {str(l): [round(float(x), 4) for x in d['S'][m][ix[l], s]] for l in LCU} for s in range(5)} for m in P}
    E = d['E']; iface = {m: {str(l): [round(float(-E[l, m, 'J'][1]), 4), round(float(E[l, m, 'J'][0]), 4), round(float(E[l, m, 'J'][2]), 4)] for l in LCU} for m in P}
    ts, pie = {}, {}
    for p, m in (('M306', 'M42'), ('M308', 'M41')):
        xp = np.array(d['N'][d['M'][p][0]]); q = next(k for k, v in d['M'].items() if v[2].endswith('Transversal Puente C80') and k not in P
            and abs(sum(np.linalg.norm(np.array(d['N'][v[i]]) - xp) for i in (0, 1)) - 1500) < .5)
        a = np.array(d['N'][d['M'][q][0]]); x = np.linalg.norm(xp - a)/1e3; V = d['S'][q]
        k = int(x/.375); o = {}
        for l in LCU:
            v = V[ix[l]]; c = [list(z) for z in v]
            for j, sg in ((k, x - k*.375), (k + 1, x - (k + 1)*.375)):
                z = v[j].copy(); z[4] = v[j][4] + v[j][2]*sg; z[5] = v[j][5] - v[j][1]*sg; c.append(list(z))
            pie.setdefault(p, {})[str(l)] = [[round(float(z), 4) for z in q_] for q_ in c[-2:]]
            c = np.array(c); My, Mz = abs(c[:, 4]).max()*1e6, abs(c[:, 5]).max()*1e6
            o[l] = (-c[:, 0].min()*1e3/A + (My + Mz)/S, -c[:, 0].max()*1e3/A - (My + Mz)/S, abs(c[:, 3]).max()*1e6/(2*AM*T_))
        ts[p] = dict(barra=q, x=round(x*1e3, 1), est={str(l): [[round(float(z), 4) for z in e_] for e_ in V[ix[l]]] for l in LCU}, lc={str(l): [round(float(z), 2) for z in v] for l, v in o.items()})
    uc = {k: {str(l): [float(z) if not isinstance(z, str) else z for z in d['UC'][l, k]] for l in LCU if (l, k) in d['UC']} for k in [*P, *{t['barra'] for t in ts.values()}]}
    return pathlib.Path(f).name[4:-4], post, iface, ts, uc, pie
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(leer, sorted(glob.glob(SRC))))
    assert len(R) == 7
    for i, n in ((1, 'v28_postes.json.xz'), (2, 'v28_iface.json.xz')): lzma.open(H/n, 'wt').write(json.dumps({r[0]: r[i] for r in R}))
    for i, n in ((3, 'v28_ts.json'), (4, 'v28_uc.json'), (5, 'v28_pie.json')): (H/n).write_text(json.dumps({r[0]: r[i] for r in R}))
    for p in ('M306', 'M308'):
        for g, L in (('I', range(8, 18)), ('I-III', LCU)):
            v = np.array([r[3][p]['lc'][str(l)] for r in R for l in L]); print(p, R[0][3][p]['barra'], R[0][3][p]['x'], g, v[:, 0].max(), v[:, 1].min(), v[:, 2].max())
