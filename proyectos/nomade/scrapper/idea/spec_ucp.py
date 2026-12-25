"""Apoyo fijo de la cinta sobre el puente (M306 y M308) para IDEA StatiCa: poste, asiento, chapa vertical, calce, UPN 140 y 2 M20. Geometria: memoria de la union cinta-puente (rev-6, STEP);
esfuerzos: punta del poste en las 14 corridas RISA V23. El lado de la chapa respecto de la cinta no esta definido en la memoria (S-U16): cada caso entra en los dos sentidos transversales.
Ejes del modelo: x a lo largo de la cinta, la chapa vertical del lado -y, z arriba; origen en la cara superior del asiento, sobre el eje del poste. Uso: python spec_ucp.py <pickles V23> <carpeta de salida>"""
import glob, json, pickle, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'memorias/puente/lib'))
import nudo as ND
r = lambda P: [[v / 1e3 for v in p] for p in P]
hor = lambda a, b, z: r([(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]); ver = lambda a, y, z0, z1: r([(-a, y, z0), (a, y, z0), (a, y, z1), (-a, y, z1)])
g = dict(nc='UCP-F', corrida='V23', nudo='N144/N250', titulo='Apoyo fijo de la cinta sobre el puente', chapas=[], tapas={'Poste': 'ASIENTO'}, w_tapa=6, bulon='20 A490M',
         miembros=[dict(barra='Poste', m='Poste', B=80, origen=[0, 0, -.0127], x=[0., 0., -1.], y=[1., 0., 0.], continua=False, ends=[]),
                   dict(barra='Cinta', m='Cinta', B='upn', origen=[0, 0, 0], corre=[-.007, .07635], x=[1., 0., 0.], y=[0., 1., 0.], continua=True, ends=[['End', 'Cinta', 'J']])],
         placas=[dict(nombre='ASIENTO', t=.0127, acero='F-24', V=hor(100, 47, -6.35)), dict(nombre='CHAPA', t=.0127, acero='F-24', V=ver(100, -30.85, 0, 80)), dict(nombre='CALCE', t=.02, acero='F-24', V=ver(90, .5, 0, 6.35))],
         cordones=[['CHAPA', 'ASIENTO', 6], ['CALCE', 'ASIENTO', 6]], contactos=[['CALCE', 'Cinta']], grupos=[dict(nombre='M20', placas=['CHAPA'], barra='Cinta', desde=[.1, .05], pos=[[-.06, 0.], [.06, 0.]])])
TOPE = 2240 + 190.95 + 12.7                                                 # cara superior del asiento, en y de RISA
F, I = [], []
for f in sorted(glob.glob(sys.argv[1] + '/V23_*.pkl')):
    D = pickle.load(open(f, 'rb')); run = Path(f).stem.replace('V23_', '')
    for m in ('M306', 'M308'):
        i, j, s = D['M'][m]; b = dict(m=m, e='J', set=s, ejes=ND.ejes(D, m)[:3]); assert b['ejes'][0][1] > .9999, m
        for lc in D['LC']:
            _, q, mo = ND.extremo(D, lc, b); q, mo = -q * 1e3, -mo * 1e3     # lo que la cinta hace sobre el poste
            mo = mo + np.cross([0, (D['N'][j][1] - TOPE) / 1e3, 0], q)       # llevado a la cara superior del asiento
            for lado in (1, -1):                                             # y del modelo = -z de RISA (giro) o +z (reflexion)
                R = np.array([[1, 0, 0], [0, 0, -lado], [0, 1, 0]], float); F.append(np.r_[R @ q, lado * (R @ mo)]); I.append((lc, j, run, 'chapa a +z' if lado > 0 else 'chapa a -z'))
F = np.array(F); sel = {}
for c in range(6):
    for h in (int(F[:, c].argmax()), int(F[:, c].argmin())): sel.setdefault(h, []).append('Cinta.' + 'FFFMMM'[c] + 'XYZ'[c % 3])
L = [dict(nombre=f'LC{I[h][0]} {I[h][1]} {I[h][2]} {I[h][3]}', lc=I[h][0], nudo=I[h][1], motivo=mo, barras=[dict(barra='Cinta', extremo='End', F=[round(float(v), 1) for v in F[h, :3]], M=[round(float(v), 2) for v in F[h, 3:]])]) for h, mo in sorted(sel.items())]
s = Path(sys.argv[2]); json.dump(g, open(s / 'UCP-F.json', 'w'), ensure_ascii=False, indent=0); json.dump(L, open(s / 'cargas/UCP-F.json', 'w'), ensure_ascii=False, indent=0)
print(len(F), 'estados;', len(L), 'casos'); print('max', F.max(0).round(0), '\nmin', F.min(0).round(0))
