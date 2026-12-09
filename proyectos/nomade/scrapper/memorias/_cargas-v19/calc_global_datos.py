"""Puente global ISO 5049-1 §5.3 con RISA V19: tensión combinada por barra (cargas×ν vs R_p0,2), code check AISC→CIRSOC, vuelco."""
import json, numpy as np
from v19lib import *
RP = 235.0
out = {'barras': {}, 'grupos': {}, 'uc': {}, 'reac': {}}
for m in PUENTE + CARRO:
    p = prop(m); best = (0, None)
    for pos in POS:
        S = SEC[pos][IX[m], :61]                       # LC 8–68
        N, Vy, Vz, T, My, Mz = [S[..., i].astype(float) for i in range(6)]
        sig = np.abs(N) * 1e3 / p['A'] + np.abs(My) * 1e6 / p['Sy'] + np.abs(Mz) * 1e6 / p['Sz']
        tau = np.maximum(np.abs(Vy) * 1e3 / p['Avy'], np.abs(Vz) * 1e3 / p['Avz']) + np.abs(T) * 1e6 / p['Wt']
        scp = np.sqrt(sig**2 + 3 * tau**2)
        i = np.unravel_index(scp.argmax(), scp.shape)
        if scp[i] > best[0]:
            best = (float(scp[i]), dict(pos=pos, lc=int(i[0] + 8), est=int(i[1] + 1), sig=float(sig[i]), tau=float(tau[i])))
        for g in ('I', 'II', 'III'):
            r = np.array(GRUPOS[g]) - 8
            out.setdefault('caso', {}).setdefault(g, 0)
            out['caso'][g] = max(out['caso'][g], float(scp[r].max() / RP)) if m in PUENTE else out['caso'][g]
    out['barras'][m] = dict(scp=best[0], U=best[0] / RP, **best[1], set=MEM[m]['set'])
for m in PUENTE + CARRO:
    s = MEM[m]['set']; b = out['barras'][m]
    if b['U'] > out['grupos'].get(s, {}).get('U', -1):
        out['grupos'][s] = dict(barra=m, **b)
# code check AISC 360 de RISA (cargas×ν como mayoradas), LC 8–68
for pos in POS:
    for (lc, m), (uc, ucv, eq) in RAW[pos]['UC'].items():
        if lc > 68 or m not in MEM or MEM[m]['set'] not in SETSHAPE: continue
        s = MEM[m]['set']
        if uc > out['uc'].get(s, {}).get('uc', -1):
            out['uc'][s] = dict(barra=m, uc=uc, ucv=ucv, eq=eq, pos=pos, lc=lc)
# reacciones (RISA: 4 apoyos de testera)
for pos in POS:
    for (lc, n), v in RAW[pos]['R'].items():
        g = caso(lc) if lc <= 96 else None
        d = out['reac'].setdefault(n, {})
        if lc <= 68:
            if v[1] > d.get('max', (-1e9,))[0]: d['max'] = (v[1], pos, lc)
            if v[1] < d.get('min_dis', (1e9,))[0]: d['min_dis'] = (v[1], pos, lc)
        elif lc <= 93:
            if v[1] < d.get('min_vu', (1e9,))[0]: d['min_vu'] = (v[1], pos, lc)
        else:
            if v[1] > d.get('max_s', (-1e9,))[0]: d['max_s'] = (v[1], pos, lc)
out['nodos_apoyo'] = {n: NOD[n] for n in out['reac']}
json.dump(out, open('/home/claude/memorias_v19/global_datos.json', 'w'), indent=0, default=float)
for s, g in sorted(out['grupos'].items(), key=lambda x: -x[1]['U']):
    print(f"{NOMBRE[s]:34s} {g['barra']:6s} U={g['U']:.3f} σ={g['sig']:.1f} τ={g['tau']:.1f} {g['pos']} LC{g['lc']} e{g['est']}")
print('caso', out['caso'])
for s, u in sorted(out['uc'].items(), key=lambda x: -x[1]['uc']): print(f"UC {NOMBRE[s]:34s} {u['barra']} {u['uc']:.3f} {u['eq']} {u['pos']} {u['lc']}")
for n, d in out['reac'].items(): print(n, out['nodos_apoyo'][n], d)
