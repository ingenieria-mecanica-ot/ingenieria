"""Fuerzas por cordon en un caso: memoria contra FEA. Uso: python detalle.py <r.npz> <secciones.json> <malla.npz> <var> <pos> <nudo> <lc> [modo]"""
import sys
A_ = sys.argv[4:]; sys.argv = sys.argv[:4] + ['']
import comparar as C, numpy as np
np.set_printoptions(precision=1, suppress=True, linewidth=150)
var, pos, n, lc = A_[:4]; lc = int(lc); modo = A_[4] if len(A_) > 4 else 'sin M'; C.ND.ALMA = C.ALMA if modo == 'sin M' else set()
d = C.risa.corrida(pos, var); q, lib, A, sx = C.cargas(d, lc, n, modo); cs = C.B.caso(lc); x, y = C.TP.eval_nudo(C.CA.TIPO, d, lc, n, cs), C.eval_fea(d, lc, n, cs, q, sx)
print('barras, fuerza en ejes del modelo (kN):', {g: (q[6*i:6*i+3] / 1e3).round(1).tolist() for i, g in enumerate(C.ORD)}); r = C.z['R'] @ q; print('reaccion FEA', r[:3] / 1e3, r[3:] / 1e6, '| RISA', lib[:3] / 1e3, lib[3:] / 1e6)
for k in x:
    if '.filete_' in k and 'tubo' not in k: print(f"{k:16s} F memoria {np.array(x[k]['F'])} M {np.array(x[k]['M']).round(3)} | FEA {y[k]['F']} M {y[k]['M'].round(3)} | q {x[k]['q']:.0f} / {y[k]['q']:.0f} N/mm")
    if k.endswith('filete') and 'P' in y[k]: print(f"{k:16s} FEA P {y[k]['P']/1e3:.1f} Mip {y[k]['Mip']/1e6:.2f} Mop {y[k]['Mop']/1e6:.2f}")
for g, P in C.PLACA.items():
    print(g, 'cordones de barra, kN y pico/media:', [(round(float(np.linalg.norm(C.IF[c[0]][:3] @ q)) / 1e3, 1), round(float(np.linalg.norm(C.linea(c, q), axis=1).max() * c[3] / np.linalg.norm(C.IF[c[0]][:3] @ q)), 2)) for c in P['barra']])
for g, P in C.PLACA.items():
    if not g.startswith(('G8P', 'G5P')): continue
    for l, par in (('viga', P['viga']), ('col', P['col']), ('barra', P['barra'][:2])):
        for c in par:
            e3 = P['B'][2]; t = np.cross(e3, c[2]); q2 = C.linea(c, q); print(g, l, c[0], 'L %.0f' % c[3], 'q en cada punta [a lo largo, normal al borde, fuera del plano]', (q2 @ np.array([c[2], t, e3]).T).round(0).tolist())
