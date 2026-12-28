"""Estados de carga de las imagenes del post proceso (post_campos.py, post_imagenes.py): una sola combinacion de RISA V26 en cada uno.
Uso: python estados_post.py <r.npz> <secciones.json> <malla.npz> <salida.json>"""
import json, sys
SAL = sys.argv[4]
import comparar as C
E = dict(diagonal=('V26_Tensores', 'IZQUIERDA-CENTRO', 'N18', 8, 'sin M'), diagonal_conM=('V26_Tensores', 'IZQUIERDA-CENTRO', 'N18', 8, 'con M'),
         cruz=('V26_Tensores', 'CENTRADO', 'N13', 11, 'sin M'))
R = {}
for k, (var, pos, n, lc, modo) in E.items():
    q, lib, A, sx = C.cargas(C.risa.corrida(pos, var), lc, n, modo)
    r = C.z['R'] @ q; R[k] = dict(var=var, pos=pos, nudo=n, lc=lc, modo=modo, q=q.tolist(), orden=[str(o) for o in C.ORD], reaccion=r.tolist(), risa=lib.tolist())
    print(k, {g: (q[6 * i:6 * i + 3] / 1e3).round(1).tolist() for i, g in enumerate(C.ORD)}, 'reaccion', (r[:3] / 1e3).round(1), 'RISA', (lib[:3] / 1e3).round(1))
json.dump(R, open(SAL, 'w'))
