"""Fatiga (caso I) del asiento de 1/4 en la cara del poste: clip VA 105 y grapa vigente. A VERIFICAR.
Momento de la parte volada por equilibrio (sin repartos): M = F_up·(40 − x_nariz) + F_t,salida·(h + t/2).
F_t con signo, por corrida, poste y LC. No se sabe aquí hacia qué lado apunta la punta del ala: se dan los dos."""
import json, gzip, pathlib, numpy as np
AQ = pathlib.Path(__file__).resolve().parent; D = AQ.parent/'rev-4'
CV = json.loads((D/'curvas_iso5049_t20_t21.json').read_text(encoding='utf-8'))
sD = lambda k: float(np.interp(k, CV['kappa'], CV['C_t_K4']))
t, h = 6.35, 14.0
IF = json.load(gzip.open(D/'iface_v2.json.gz', 'rt'))
res = {}
for nom, xn in (('clip', 11.3), ('grapa', 20.0)):
    for sg in (1, -1):
        for p in next(iter(IF.values())):
            if p in ('M306', 'M308'): continue
            S = []
            for r in IF:
                for lc in range(8, 18):
                    F = IF[r][p][str(lc)]
                    S.append((max(0, -F[1])*(40 - xn) + max(0, sg*F[2])*(h + t/2))*1e3/1.5)
            for b in (76., 200.):
                hi, lo = max(S)/(b*t*t/6), min(S)/(b*t*t/6)
                k = lo/hi if hi else 1
                res[nom, sg, p, b] = (hi, lo, k, hi/sD(k) if hi else 0)
for nom in ('clip', 'grapa'):
    for sg in (1, -1):
        for b in (76., 200.):
            L = sorted(((v[3], k[2], v) for k, v in res.items() if k[0] == nom and k[1] == sg and k[3] == b), reverse=True)[:4]
            print(nom, sg, b, [(q, round(u, 2), [round(x, 1) for x in v[:3]]) for u, q, v in L])
print('sD(0)', sD(0))
json.dump({'|'.join(map(str, k)): v for k, v in res.items()}, open(AQ/'fatiga_asiento.json', 'w'), indent=0)
