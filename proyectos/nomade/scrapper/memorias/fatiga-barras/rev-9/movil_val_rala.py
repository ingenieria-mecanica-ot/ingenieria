"""Validación de movil.py en los extremos de R-ALA (pedido de Fede, 9/12): las ruedas de la corrida A se llevan a la posición
que tienen en la corrida B (mismo contrapeso, misma LC) y se compara σ en las 4 esquinas de los extremos R-ALA cercanos con
el σ de RISA en B. σ sin ν (÷1,5). Sale movil_val_rala.json."""
import json, numpy as np, rutas
src = open(rutas.AQUI / 'movil.py').read().split('# ---- 1)')[0]; exec(src)
MV = json.load(open(rutas.AQUI / 'movil.json')); SG = {int(k): v for k, v in MV['signo'].items()}
MZ, _ = viga(E * IZ, COL, MON, MV['k_montante']); MY, _ = viga(E * IY, COL, [], 0.0)
PR = [x * s for x in RALA for s in (1, -1)]
def loc(M, rr, xs, D, comp):
    return sum((Fy if comp == 1 else Fz) * interp_cols(M, np.array([x + D]))[[jx(v) for v in xs], 0] for _, x, Fy, Fz in rr)
def sig(N, Mz, My):
    return np.array([(-N * 1e3 / A + a * My * 1e6 / SY + b * Mz * 1e6 / SZ) / 1.5 for a in (1, -1) for b in (1, -1)])
out = []
for c in ('27.5', '40'):
    ks = [k for k in POS if k.endswith(c)]
    for A_ in ks:
        for B_ in ks:
            if A_ == B_: continue
            for lc in range(8, 18):
                ra, rb = ruedas(A_, lc)[750], ruedas(B_, lc)[750]; D = rb[0][1] - ra[0][1]
                xs = np.array([x for x in PR if min(abs(x - xx) for _, xx, _, _ in rb) < 1100])
                if not len(xs): continue
                RA = np.array([risa(A_, 750, lc, x, 1) for x in xs]); RB = np.array([risa(B_, 750, lc, x, 1) for x in xs])
                Mz = RA[:, 1] - SG[1] * loc(MZ, ra, xs, 0, 1) + SG[1] * loc(MZ, ra, xs, D, 1)
                My = RA[:, 2] - SG[2] * loc(MY, ra, xs, 0, 2) + SG[2] * loc(MY, ra, xs, D, 2)
                sp = sig(RA[:, 0], Mz, My); sb = sig(RB[:, 0], RB[:, 1], RB[:, 2])
                for j, x in enumerate(xs):
                    out.append(dict(de=A_, a=B_, lc=lc, D=float(D), x=float(x), pred=float(sp[:, j][np.argmax(abs(sp[:, j]))]),
                                    risa=float(sb[:, j][np.argmax(abs(sb[:, j]))]), err=float(abs(sp[:, j] - sb[:, j]).max()),
                                    errN=float(abs(RA[j, 0] - RB[j, 0]) * 1e3 / A / 1.5)))
e = np.array([o['err'] for o in out]); en = np.array([o['errN'] for o in out]); d = np.array([abs(o['pred']) - abs(o['risa']) for o in out])
print('casos', len(out), 'error σ máx', e.max().round(1), 'medio', e.mean().round(1), '| parte por N distinto', en.max().round(1),
      '| pred-RISA en |σ|: min', d.min().round(1), 'max', d.max().round(1))
w = max(out, key=lambda o: abs(o['risa'])); print('peor R-ALA en RISA:', w)
json.dump(out, open(rutas.AQUI / 'movil_val_rala.json', 'w'), indent=0)
