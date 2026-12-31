"""Exceso vertical sobre la cara interior del techo (grilla X-Z de 100 mm, altura más baja de la tela con Y > 6 m)."""
from recorridos import *
V = puntos(np.load(PA + 'carpa-planta.npy'), 50.0); V = V[(V[:, 1] > 6000) & (abs(V[:, 2]) < 9000)]
q = lambda p: (np.floor((p[:, 0] + 22000) / 100).astype(int).clip(0, 439) * 200 + np.floor((p[:, 2] + 10000) / 100).astype(int).clip(0, 199))
F = np.full(88000, np.inf); np.minimum.at(F, q(V), V[:, 1])
for s in ('Elevador', 'CT Puente'):
    R = []
    for i in range(len(P)):
        if P[i]['s'][:5] == ('10.08' if s == 'Elevador' else '10.07') and s in P[i]['s'] and 'Torre' not in P[i]['s'] and HI[i, 1] > 10500:
            m = malla(i)
            if m is None: continue
            p = puntos(m, 50.0); e = F[q(p)] - p[:, 1]; k = e.argmin(); R.append((round(float(e[k])), nom(i)[-62:], p[k].round().tolist()))
    R.sort(); print(s, 'piezas a menos de 300 mm', sum(r[0] < 300 for r in R)); [print('   ', *r) for r in R[:9]]
print('techo interior en Z 1500/3200/4150 por X', {z: [round(float(F[(x + 22000) // 100 * 200 + (z + 10000) // 100])) for x in (-11000, -5000, 0, 5000, 8000, 11000)] for z in (0, 1500, 3200, 4150)})
