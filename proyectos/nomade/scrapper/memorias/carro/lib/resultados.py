"""Corre resistencia y fatiga de las cartelas, ramas, pivotes, bridas y barras del carro y agrupa por nudo -> datos/resultados.pkl"""
import json, pickle, sys
import numpy as np
import calc_nudos as C, fatiga_carro as FC, bridas, pivotes, nodos


def main():
    dt = C.AQ.parent / 'datos'; D = pickle.load(open(dt / 'P.pkl', 'rb')); G = json.loads((dt / 'uniones.json').read_text()); M = C.Modelo(D, G)
    K = {g['id']: C.armar_cartela(M, g) for g in G['cartelas']}
    ev = {'c': (lambda g, l, cs: C.eval_cartela(M, *K[g['id']], g, l, cs), G['cartelas']), 'r': (lambda u, l, cs: C.eval_rama(M, u, l, cs), G['ramas'])}
    R, F = {}, {}
    for k, (e, it) in ev.items():
        R.update(C.correr(M, e, it))
        for x in it:
            for q, r in FC.fat(e, x).items(): F[(x['id'], q)] = r
    N = {(m, l): M.ext(l, *m.split('|')[-2:][::-1])[1] for m in () for l in ()}
    dem = {}
    for x in G['cartelas'] + G['ramas']:
        L = [l for l in D['LC'] if C.caso(l)]; v = np.array([M.ext(l, x['barra'], x['nodo'])[1] for l in L])
        dem[x['id']] = {j: (C.LC[L[int(i)]].strip(' "'), v[int(i)].tolist()) for j, i in (('Nmax', v[:, 0].argmax()), ('Nmin', v[:, 0].argmin()), ('M', (abs(v[:, 4]) + abs(v[:, 5])).argmax()))}
    pickle.dump(dict(R=R, F=F, dem=dem, geo={k: dict(b0=c.b0 if hasattr(c, 'b0') else None, bW=getattr(c, 'bW', None), Lfree=getattr(c, 'Lfree', None), th=getattr(c, 'th', None)) for k, (c, _) in K.items()}),
                open(dt / 'resultados.pkl', 'wb'))
    print(len(R), len(F), max((r[0], k) for k, r in R.items()), max((float(r['U']), k) for k, r in F.items()))


if __name__ == '__main__': main()
