"""Validación de la superposición de movil.py: las ruedas de una corrida se llevan a la posición que tienen en otra
corrida del mismo contrapeso y el momento Mz predicho se compara con el de RISA en esa otra corrida (riel z = +750,
LC 8 a 17, puntos a menos de 1 100 mm de las ruedas). Sale movil_val.json."""
import json, numpy as np, rutas
src = open(rutas.AQUI / 'movil.py').read().split('# ---- 1)')[0]; exec(src)
MV = json.load(open(rutas.AQUI / 'movil.json')); SG1 = MV['signo']['1']
MZ, _ = viga(E * IZ, COL, MON, MV['k_montante'])
loc = lambda rr, xs, D=0.0: sum(Fy * interp_cols(MZ, np.array([x + D]))[[jx(v) for v in xs], 0] for _, x, Fy, _ in rr)
pares = [('DERECHA-CENTRO', 'RUEDA IZQ - CENTRO DERECHO'), ('IZQUIERDA-CENTRO', 'RUEDA DER - CENTRO IZQUIERDO'),
         ('DERECHA', 'DERECHA-CENTRO'), ('CENTRADO', 'RUEDA IZQ - CENTRO DERECHO')]
out = []
for a, b in pares:
    for c in ('27.5', '40'):
        A_, B_ = f'{a}_{c}', f'{b}_{c}'; e = []; pk = []
        for lc in range(8, 18):
            ra, rb = ruedas(A_, lc)[750], ruedas(B_, lc)[750]; D = rb[0][1] - ra[0][1]
            xs = np.array([x for x in XG if min(abs(x - xx) for _, xx, _, _ in rb) < 1100])[::4]
            pa = np.array([risa(A_, 750, lc, x, 1)[1] for x in xs]) - SG1 * loc(ra, xs) + SG1 * loc(ra, xs, D)
            pb = np.array([risa(B_, 750, lc, x, 1)[1] for x in xs])
            e.append(np.abs(pa - pb).max()); pk.append((abs(pa).max(), abs(pb).max()))
        out.append(dict(de=A_, a=B_, D=float(D), err=float(max(e)), err_MPa=float(max(e) * 1e6 / SZ / 1.5),
                        pico_pred=float(max(p[0] for p in pk)), pico_risa=float(max(p[1] for p in pk))))
        print(out[-1])
json.dump(out, open(rutas.AQUI / 'movil_val.json', 'w'), indent=1)
