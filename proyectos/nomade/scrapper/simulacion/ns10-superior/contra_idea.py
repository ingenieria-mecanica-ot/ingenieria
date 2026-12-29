"""Mismos casos V26 que el modelo de IDEA StatiCa «Union central superior» (diagonales y cruces sin momento), con el FEA y la memoria de NS-10 superior en los dos nudos del plano de cada caso.
IDEA da el elemento mas cargado de cada cordon, ya redistribuido en plastico; aca, el uso elastico por grupo y por cordon separado.
Uso: python contra_idea.py <r_malla.npz> <secciones.json> <malla.npz> <salida.json>"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar as K
C, F = K.C, K.F if hasattr(K, 'F') else K.C.F
CAS = [c for c in json.load(open(Path(__file__).resolve().parents[2] / 'idea/cargas/V26/ups.json')) if not c.get('solo_M')]
ID = json.load(open(Path(__file__).resolve().parent / 'resultados/idea_v26.json')); M = {}; C.ND.ALMA = C.ALMA
for var, ini in (('V26_Tensores', 'tens'), ('V26_Piston', 'pist')):
    E = F.estados(var); ns = C.nudos(E); D = {e[0]: e[2] for e in E if not e[1]}
    for c in CAS:
        pos, v = re.match(r'(.*) \((\w+)', c['pos']).groups()
        if not v.startswith(ini): continue
        d = D[pos]; q2 = [n for n in ns if d['N'][n][2] * c['z'] > 0]; assert len(q2) == 2, (pos, q2)
        for n in q2:
            cs = C.B.caso(c['lc']) or next(iter(C.V.ISO_W)); q, _, _, sx = C.cargas(d, c['lc'], n, 'sin M')
            x, y = C.TP.eval_nudo(C.CA.TIPO, d, c['lc'], n, cs), C.eval_fea(d, c['lc'], n, cs, q, sx)
            for k in y:
                f = re.sub('[+-]', '', k)
                if '.filete' in f: M[f] = [max(a, b) for a, b in zip(M.get(f, (0, 0)), (C.a_norma(k, x[k.split('~')[0]], n, sx, C.ROL), y[k]['dcr']))]
R = {k: dict(memoria=round(float(M[k][0]), 3), fea_grupo=round(float(M.get(k + '~grupo', M[k])[1]), 3), fea_separado=round(float(M[k][1]), 3), idea=u) for k, u in ID.items()}
json.dump(R, open(sys.argv[4], 'w'), indent=0)
for k, v in R.items(): print(f'{k:18s}', *v.values())
