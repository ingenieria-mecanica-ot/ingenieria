"""Mismos 54 casos V24 que el modelo de IDEA StatiCa «Nudo 1» (diagonales y cruces sin momento), evaluados con el FEA y con la memoria.
IDEA da por cordon el uso del elemento mas cargado, ya redistribuido en plastico; aca se da el uso de la punta mas cargada, elastico.
Uso: python contra_idea.py <r_malla.npz> <secciones.json> <malla.npz> <idea.json>   idea.json = {grupo: [uso %, caso]} """
import json, re, sys
from pathlib import Path
sys.argv = [sys.argv[0], *sys.argv[1:4], '', *sys.argv[4:]]
import comparar as C
CAS = json.load(open(Path(__file__).resolve().parents[2] / 'idea/cargas/V24/sinM/Nudo 1.json')); ID = json.load(open(sys.argv[5])); M = {}
C.ND.ALMA = C.ALMA
for c in CAS:
    pos, var = re.match(r'(.*) \((\w+)\)', c['pos']).groups(); var = 'V24_Tensores' if var.startswith('tens') else 'V24_Piston'
    d = C.risa.corrida(pos, var); q, _, _, sx = C.cargas(d, c['lc'], c['nudo'], 'sin M'); cs = C.B.caso(c['lc']) or next(iter(C.V.ISO_W))      # el caso solo cambia el control ISO, que aca no se usa
    x, y = C.TP.eval_nudo(C.CA.TIPO, d, c['lc'], c['nudo'], cs), C.eval_fea(d, c['lc'], c['nudo'], cs, q, sx)
    for k in y:
        f = k.replace('+', '').replace('-', '')
        if '.filete' in f: M[f] = [max(a, b) for a, b in zip(M.get(f, (0, 0)), (C.a_norma(k, x[k.split('~')[0]], c['nudo'], sx, C.ROL), y[k]['dcr']))]
for k, (u, lc) in ID.items(): print(f'{k:16s} memoria {M[k][0]:.2f} | FEA grupo {M.get(k + '~grupo', M[k])[1]:.2f}, cordon por separado {M[k][1]:.2f} | IDEA {u / 100:.2f}  ({lc})')
