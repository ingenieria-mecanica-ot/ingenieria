"""Combina las cargas unitarias (red.json) con los esfuerzos de RISA V23 de las siete barras: 14 corridas, todas las combinaciones, los cuatro nudos NS-10 superiores.
Cada fila es una sola combinacion. Da la reaccion del tramo fijo contra RISA y la tension media en la garganta de cada cordon contra phi Rn (AISC 360-22 J2.4, sin aumento por direccion).
Uso: python combinar.py <red.json> <secciones.json> <carpeta con V23_*.pkl> [salida.json]"""
import glob, json, pickle, sys
import numpy as np
sys.path.insert(0, '../../memorias/puente/lib'); import nudo as ND, base

RED = json.load(open(sys.argv[1])); SEC = json.load(open(sys.argv[2])); ORD = RED['orden']; IF = {k: np.array(v) for k, v in RED['IF'].items()}; RR = np.array(RED['R'])
ND.ALMA = ND.AXIL = ()                                                  # esfuerzos de RISA tal cual, con sus momentos
FW = .75 * .6 * 480                                                     # MPa, electrodo E70 (480 MPa), D-94
DIR = {'RIEL_C': (0, 0, 1), 'RIEL_L': (0, 0, -1), 'COL': (0, -1, 0), 'TRANS': (-1, 0, 0), 'PRATT': (0, -.689, -.725), 'CRUZV': (-.604, -.797, 0), 'CRUZH': (-.59, 0, -.807)}      # por direccion: en RISA hay barras con el rotulo de otro grupo (M632, M633)
DIAG = {'PRATT', 'CRUZV', 'CRUZH'}


# largo de cada cordon, de mesh.py (mm)
L = dict(w_G9_riel=160.5, w_G9_col=133.5, w_G1_trans=49, w_G1_col=81, w_G5_rala1=80.5, w_G5_rala2=37.5, w_G5_trans=79, w_RALA_riel=300, w_LLAVE_col=380, w_RP_alma=80, w_RP_rala=82, w_RP_ala=47, w_COL_riel=298, w_TRANS_RALA=298,
         w_PRATT=79.5, w_CRUZV=45, w_CRUZV_p=46.75, w_CRUZH=57.25, w_CRUZH_m=63.25)
L = {k: next(v for q, v in sorted(L.items(), key=lambda t: -len(t[0])) if k.startswith(q)) for k in {a.split('>')[0] for a in IF}}
filas = []; peor = {}; mr = 0
for f in sorted(glob.glob(sys.argv[3] + '/V23_*.pkl')):
    d = pickle.load(open(f, 'rb')); cor = f.split('/')[-1][4:-4]
    for n, p in d['N'].items():
        if not (abs(abs(p[0]) - 63) < 1 and abs(p[1] - 2200) < 1 and abs(abs(p[2]) - 750) < 1): continue
        A = np.array([[0, 0, np.sign(p[2])], [0, 1, 0], [-np.sign(p[0]), 0, 0]]); det = round(np.linalg.det(A)); B = {}
        for b in ND.barras_en(d, n):
            if b['set'].startswith('RIGID'): B['RUEDA'] = b; continue          # rueda del carro sobre el nudo
            u = A @ b['dir']; g = max(DIR, key=lambda k: np.dot(DIR[k], u)); assert g not in B and np.dot(DIR[g], u) > .995, (n, g, u); B[g] = b
        assert set(B) | {'RUEDA'} == {*ORD, 'RIEL_L'}, (n, sorted(B))
        for lc in d['LC']:
            if not base.caso(lc): continue                              # vuelco y servicio, fuera
            for modo in ('con M', 'sin M'):
                q = np.zeros(42); lib = None
                for g, b in B.items():
                    _, F, M = ND.extremo(d, lc, b); F = A @ F * 1e3; M = det * A @ M * 1e6
                    if modo == 'sin M' and g in DIAG: M = 0 * M      # diagonales sin momentos de extremo (D-107)
                    if g == 'RIEL_L': lib = np.r_[F, M]; continue
                    a = 6 * ORD.index(g); q[a:a + 3] = F; q[a + 3:a + 6] = M - np.cross(SEC[g]['centro'], F)      # la fuerza pasa por el nudo; momento en el centro del corte
                if modo == 'con M': r = RR @ q; e = np.abs(r - lib) / np.r_[[np.abs(lib[:3]).max()] * 3, [max(np.abs(lib[3:]).max(), 1e6)] * 3]; mr = max(mr, e.max())
                if [cor, n, str(lc)] == sys.argv[5:8] and modo == 'con M': json.dump(dict(corrida=cor, nudo=n, lc=lc, q=q.tolist(), F={g: [round(float(v), 1) for v in (A @ ND.extremo(d, lc, b)[1] * 1e3)] for g, b in B.items()}), open('/tmp/ns10/estado.json', 'w'))
                for k, m in IF.items():
                    w, pz = k.split('>'); s = np.linalg.norm(m[:3] @ q) / (.7071 * 6 * L[w]) / FW
                    if s > peor.get((modo, k), (0,))[0]: peor[modo, k] = (s, cor, n, lc)
print('reaccion del tramo fijo contra RISA, peor diferencia relativa: %.1e' % mr)
for modo in ('con M', 'sin M'):
    print(modo)
    for k, v in sorted([x for x in peor.items() if x[0][0] == modo], key=lambda t: -t[1][0])[:14]: print('  %-26s %.2f  %s %s LC%s' % (k[1], *v))
if len(sys.argv) > 4: json.dump({f'{a}|{b}': v for (a, b), v in peor.items()}, open(sys.argv[4], 'w'), indent=0)
