"""Combina las cargas unitarias (red.json) con los esfuerzos de RISA V23 de las siete barras: 14 corridas, todas las combinaciones, los cuatro nudos NS-10 superiores.
Cada fila es una sola combinacion. Da la reaccion del tramo fijo contra RISA y la tension media en la garganta de cada cordon contra phi Rn (AISC 360-22 J2.4, sin aumento por direccion).
Uso: python combinar.py <red.json> <secciones.json> <carpeta con V23_*.pkl o V24_*.pkl> [salida.json]"""
import glob, json, pickle, sys
import numpy as np
sys.path[:0] = ['.', '../../memorias/puente/lib']; import nudo as ND, base
from datos import DIR, DIAG, L, es_nudo                                 # del caso: se corre desde su carpeta

RED = json.load(open(sys.argv[1])); SEC = json.load(open(sys.argv[2])); ORD = RED['orden']; IF = {k: np.array(v) for k, v in RED['IF'].items()}; RR = np.array(RED['R'])
ND.ALMA = ND.AXIL = ()                                                  # esfuerzos de RISA tal cual, con sus momentos
FW = .75 * .6 * 480                                                     # MPa, electrodo E70 (480 MPa), D-94


L = {k: next(v for q, v in sorted(L.items(), key=lambda t: -len(t[0])) if k.startswith(q)) for k in {a.split('>')[0] for a in IF}}
filas = []; peor = {}; mr = 0
for f in sorted(glob.glob(sys.argv[3] + '/V2[34]_*.pkl')):
    d = pickle.load(open(f, 'rb')); cor = f.split('/')[-1][4:-4]
    for n, p in d['N'].items():
        if not es_nudo(p) or len(ND.barras_en(d, n)) < 4: continue          # fuera los nudos de paso
        A = np.array([[0, 0, np.sign(p[2])], [0, 1, 0], [-np.sign(p[0]), 0, 0]]); det = round(np.linalg.det(A)); B = {}
        for b in ND.barras_en(d, n):
            if b['set'].startswith('RIGID'): B['RUEDA'] = b; continue          # rueda del carro sobre el nudo
            u = A @ b['dir']; g = max(DIR, key=lambda k: np.dot(DIR[k], u)); assert g not in B and np.dot(DIR[g], u) > .995, (n, g, u); B[g] = b
        assert set(B) - {'RUEDA'} == {*ORD, 'RIEL_L'} - {'RUEDA'} and ('RUEDA' in ORD or 'RUEDA' not in B), (n, sorted(B))
        for lc in d['LC']:
            if not base.caso(lc): continue                              # vuelco y servicio, fuera
            for modo in ('con M', 'sin M'):
                q = np.zeros(6 * len(ORD)); lib = None
                for g, b in B.items():
                    _, F, M = ND.extremo(d, lc, b); F = A @ F * 1e3; M = det * A @ M * 1e6
                    if modo == 'sin M' and g in DIAG: M = 0 * M      # diagonales sin momentos de extremo (D-107)
                    if g == 'RIEL_L': lib = np.r_[F, M]; continue
                    a = 6 * ORD.index(g); q[a:a + 3] = F; q[a + 3:a + 6] = M - np.cross(SEC[g]['centro'], F)      # la fuerza pasa por el nudo; momento en el centro del corte
                if modo == 'con M': r = RR @ q; e = np.abs(r - lib) / np.r_[[np.abs(lib[:3]).max()] * 3, [max(np.abs(lib[3:]).max(), 1e6)] * 3]; mr = max(mr, e.max())
                if [cor, n, str(lc)] == sys.argv[5:8] and modo == 'con M': json.dump(dict(corrida=cor, nudo=n, lc=lc, q=q.tolist(), F={g: [round(float(v), 1) for v in (A @ ND.extremo(d, lc, b)[1] * 1e3)] for g, b in B.items()}), open('estado.json', 'w'))
                for k, m in IF.items():
                    w, pz = k.split('>'); s = np.linalg.norm(m[:3] @ q) / (.7071 * 6 * L[w]) / FW
                    if s > peor.get((modo, k), (0,))[0]: peor[modo, k] = (s, cor, n, lc)
print('reaccion del tramo fijo contra RISA, peor diferencia relativa: %.1e' % mr)
for modo in ('con M', 'sin M'):
    print(modo)
    for k, v in sorted([x for x in peor.items() if x[0][0] == modo], key=lambda t: -t[1][0])[:14]: print('  %-26s %.2f  %s %s LC%s' % (k[1], *v))
if len(sys.argv) > 4: json.dump({f'{a}|{b}': v for (a, b), v in peor.items()}, open(sys.argv[4], 'w'), indent=0)
