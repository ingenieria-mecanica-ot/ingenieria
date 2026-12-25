"""Tension elastica en el punto mas cargado de cada cordon: fuerza y momento, metodo de lineas, contra 216 MPa. Todas las combinaciones de RISA V23, con sus momentos.
Uso, desde la carpeta del caso: python momento_cordon.py <red.json> <secciones.json> <carpeta con V23_*.pkl o V24_*.pkl>"""
import glob, json, pickle, sys
import numpy as np
sys.path[:0] = ['.', '../../memorias/puente/lib']; import nudo as ND, base
from datos import DIR, RECTOS, ANILLOS, CHAPAS, es_nudo

ND.ALMA = ND.AXIL = (); r = json.load(open(sys.argv[1])); S = json.load(open(sys.argv[2])); O = r['orden']; Q, tag = [], []
for f in sorted(glob.glob(sys.argv[3] + '/V2[34]_*.pkl')):
    d = pickle.load(open(f, 'rb'))
    for n, p in d['N'].items():
        if not es_nudo(p) or len(ND.barras_en(d, n)) < 4: continue
        A = np.array([[0, 0, np.sign(p[2])], [0, 1, 0], [-np.sign(p[0]), 0, 0]]); det = round(np.linalg.det(A))
        for lc in d['LC']:
            if not base.caso(lc): continue
            q = np.zeros(6 * len(O))
            for b in ND.barras_en(d, n):
                g = 'RUEDA' if b['set'].startswith('RIGID') else max(DIR, key=lambda k: np.dot(DIR[k], A @ b['dir']))
                if g == 'RIEL_L': continue
                _, F, M = ND.extremo(d, lc, b); F = A @ F * 1e3; a = 6 * O.index(g); q[a:a + 3] = F; q[a + 3:a + 6] = det * A @ M * 1e6 - np.cross(S[g]['centro'], F)
            Q.append(q); tag.append((f.split('/')[-1][4:-4], n, lc))
Q = np.array(Q); t = .7071 * 6; sal = []
for k, v in r['IF'].items():
    w, pz = k.split('>'); X = np.array(v) @ Q.T; F = X[:3]
    if w in RECTOS and pz not in CHAPAS:
        c, ax, L = RECTOS[w]; M = X[3:] - np.cross(c, F.T).T; M[ax] = 0; pts = [np.eye(3)[ax] * s * L / 2 for s in (1, -1)]; P0 = F / (t * L); inc = lambda e: np.cross(M.T, e).T / (t * L ** 3 / 12)
    elif k in ANILLOS:
        c, ax, a, L = ANILLOS[k]; M = X[3:] - np.cross(c, F.T).T; I = t * L * a ** 2 * 2 / 3 * .95; o = [i for i in range(3) if i != ax]; pts = []; P0 = F / (t * L)      # tubo cuadrado de pared t; J = 2 I
        for s in (a, -a):
            for u in (a, -a): e = np.zeros(3); e[o] = s, u; pts.append(e)
        Mf, Mt = M.copy(), 0 * M; Mf[ax] = 0; Mt[ax] = M[ax]; inc = lambda e: np.cross(Mf.T, e).T / I + np.cross(Mt.T, e).T / 2 / I
    else: continue
    pico = np.max([np.linalg.norm(P0 + inc(e), axis=0) for e in pts], 0) / 216; i = pico.argmax(); sal.append((pico[i], k, np.linalg.norm(P0, axis=0).max() / 216, tag[i]))
for p, k, m, g in sorted(sal, reverse=True): print(f'{k:22s} media {m:.3f}  punta {p:.3f}', *g)
