"""Alternativas de espesor de las chapas con control ISO a fatiga mayor que 1 o uso mayor que 0.80 -> datos/propuestas.json (vuelve a verificar la pieza entera, con las mismas acciones)."""
import json, pickle
import calc_nudos as C, fatiga_carro as FC, nodos
dt = C.AQ.parent / 'datos'; D = pickle.load(open(dt / 'P.pkl', 'rb')); G = json.loads((dt / 'uniones.json').read_text()); M = C.Modelo(D, G); out = {}
INV = {n: k for k, v in nodos.NC.items() for n in v[0]}
for p in sorted({g['pieza'] for g in G['cartelas']}):
    for t in (6.35, 7.94, 9.53):
        gs = [dict(g, t=t) for g in G['cartelas'] if g['pieza'] == p]
        if p not in ('G3', 'G4', 'G7', 'G9'): continue
        K = {g['id']: C.armar_cartela(M, g) for g in gs}; e = lambda g, l, cs: C.eval_cartela(M, *K[g['id']], g, l, cs)
        for (i, k), v in C.correr(M, e, gs).items():
            q = out.setdefault(p, {}).setdefault(INV[i.split('|')[1]], {}).setdefault(str(t), dict(R=0, F=0, ISO=0, pico=0)); q['R'] = max(q['R'], float(v[0]))
        for g in gs:
            for r in FC.fat(e, g).values():
                q = out[p][INV[g['nodo']]][str(t)]; q['F'] = max(q['F'], float(r['U'])); q['pico'] = max(q['pico'], float(r.get('pico', 0)))
                if r.get('iso'): q['ISO'] = max(q['ISO'], float(r['iso']['U']))
(dt / 'propuestas.json').write_text(json.dumps(out, indent=1))
for p, a in out.items():
    for n, b in a.items(): print(p, n, {t: [round(x, 2) for x in v.values()] for t, v in b.items()})
