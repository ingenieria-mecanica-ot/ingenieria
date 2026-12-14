"""Puente — resistencia de las barras según ISO 5049-1:1994 §5.3, con RISA V19. Rev. 2.

Factores (ver la tabla de factores de la memoria):
  - Las combinaciones de RISA LC 8–68 traen las cargas × ν del caso (I 1,5; II 1,33; III 1,2; ISO §5.3).
  - ISO §5.3: σ(cargas) ≤ σa = R_p0,2/ν  ⇔  σ(cargas × ν) ≤ R_p0,2. Se usa la segunda forma: U = σcp(RISA)/R_p0,2.
    Un solo factor (ν). No se vuelve a dividir R_p0,2 por ν.
  - Shigley (control): n = R_p0,2 / σcp(cargas sin ν) = ν / U. Verifica si n ≥ ν del caso.
Esfuerzos: los de RISA en sus 5 estaciones por barra física, tal como salen del reporte (D-46, normas §6.8);
sin reconstrucciones ni carga móvil propia.
σ = |N|/A + |My|/Sy + |Mz|/Sz (suma de valores absolutos, del lado seguro, igual que la Rev. 1);
τ = max(|Vy|/Avy, |Vz|/Avz) + |T|/Wt;  σcp = √(σ² + 3τ²)."""
import os, sys, json, numpy as np
from pathlib import Path
AQUI = Path(__file__).resolve().parent
R9 = AQUI.parents[1] / 'fatiga-barras' / 'rev-9'
sys.path.insert(0, str(R9)); os.chdir(R9)
import rutas  # noqa: F401  (rutas de la caché V19 y de v19lib)
from v19lib import PUENTE, MEM, POS, prop, NOMBRE, GRUPOS, SEC, IX
RP = 235.0                                              # F-24, IRAM-IAS U 500-503 tabla 1 (e ≤ 16 mm)
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}
LCS = list(range(8, 69)); caso = lambda lc: next(k for k in ('I', 'II', 'III') if lc in GRUPOS[k])

def scp(S, p):
    N, Vy, Vz, T, My, Mz = (S[..., i] for i in range(6))
    sig = np.abs(N) * 1e3 / p['A'] + np.abs(My) * 1e6 / p['Sy'] + np.abs(Mz) * 1e6 / p['Sz']
    tau = np.maximum(np.abs(Vy) * 1e3 / p['Avy'], np.abs(Vz) * 1e3 / p['Avz']) + np.abs(T) * 1e6 / p['Wt']
    return np.sqrt(sig**2 + 3 * tau**2), sig, tau

res = {}                                                # set -> caso -> mejor
def guardar(st, cs, U, info):
    d = res.setdefault(st, {}).setdefault(cs, dict(U=0))
    if U > d['U']: res[st][cs] = dict(U=float(U), n=float(NU[cs] / U), **info)

# 1) todas las barras del puente, en las 5 estaciones de RISA
for m in PUENTE:
    p = prop(m); st = MEM[m]['set']
    for k in POS:
        for lc in LCS:
            s, sg, ta = scp(SEC[k][IX[m], lc - 8].astype(float), p); j = int(s.argmax())
            guardar(st, caso(lc), s[j] / RP, dict(barra=m, est=j + 1, pos=k, lc=lc, sig=float(sg[j]), tau=float(ta[j])))
# 3) code check AISC 360 de RISA (LRFD; cargas × ν tomadas como cargas mayoradas) y su paso al CIRSOC 301-2018
uc = {}
import pickle
for k in POS:
    d = pickle.load(open(f"{os.environ['V19_DIR']}/geoE_{k}.pkl", 'rb'))
    for (lc, m), (u, uv, eq) in d['UC'].items():
        if lc > 68 or m not in MEM or m not in PUENTE: continue
        st = MEM[m]['set']; cs = caso(lc)
        if u > uc.setdefault(st, {}).get(cs, {}).get('uc', -1): uc[st][cs] = dict(uc=u, ucv=uv, eq=eq, barra=m, pos=k, lc=lc)
out = dict(RP=RP, NU=NU, res=res, uc=uc)
json.dump(out, open(AQUI / 'resist_datos.json', 'w'), indent=1, default=float)
for st, d in sorted(res.items(), key=lambda kv: -max(v['U'] for v in kv[1].values())):
    print(f"{NOMBRE.get(st, st):34s}", ' '.join(f"{cs}: U={v['U']:.3f} n={v['n']:.2f} {v['barra']} est.{v['est']}" for cs, v in d.items()))
for st, d in uc.items(): print('UC', NOMBRE.get(st, st), {cs: (v['uc'], v['eq']) for cs, v in d.items()})
