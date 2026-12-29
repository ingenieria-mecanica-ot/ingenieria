"""Estados de carga de las imagenes del post proceso de NS-10 superior (V26): una sola combinacion en cada uno.
Uso: PUENTE_CACHE=... python estados_post.py <r.npz> <secciones.json> <malla.npz> <salida.json>"""
import json, sys
SAL = sys.argv[4]
import comparar as K
C = K.C
E = dict(cruz=('V26_Tensores', 'CENTRADO', 'N372', 11, 'sin M'), diagonal=('V26_Tensores', 'RUEDA IZQ - CENTRO DERECHO', 'N36', 13, 'sin M'),
         rueda=('V26_Tensores', 'RUEDA IZQ - CENTRO DERECHO', 'N526', 12, 'sin M'))
R = {}; C.ND.ALMA = C.ALMA
for k, (var, pos, n, lc, modo) in E.items():
    es = C.F.estados(var); K.nudos(es); e = [t for t in es if t[0] == pos and not t[1]]; assert len(e) == 1, [t[:2] for t in es]
    q, lib, A, sx = K.cargas(e[0][2], lc, n, modo); r = C.z['R'] @ q
    R[k] = dict(var=var, pos=pos, nudo=n, lc=lc, modo=modo, q=q.tolist(), orden=[str(o) for o in C.ORD], reaccion=r.tolist())
    print(k, {g: (q[6 * i:6 * i + 3] / 1e3).round(1).tolist() for i, g in enumerate(C.ORD)}, 'reaccion', (r[:3] / 1e3).round(1), 'RISA', (lib[:3] / 1e3).round(1))
json.dump(R, open(SAL, 'w'))
