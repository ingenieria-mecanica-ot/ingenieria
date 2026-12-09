"""Puente — resistencia de las barras según ISO 5049-1:1994 §5.3, con RISA V19. Rev. 2.

Factores (ver la tabla de factores de la memoria):
  - Las combinaciones de RISA LC 8–68 traen las cargas × ν del caso (I 1,5; II 1,33; III 1,2; ISO §5.3).
  - ISO §5.3: σ(cargas) ≤ σa = R_p0,2/ν  ⇔  σ(cargas × ν) ≤ R_p0,2. Se usa la segunda forma: U = σcp(RISA)/R_p0,2.
    Un solo factor (ν). No se vuelve a dividir R_p0,2 por ν.
  - Shigley (control): n = R_p0,2 / σcp(cargas sin ν) = ν / U. Verifica si n ≥ ν del caso.
Esfuerzos en todo punto de cada barra física (recon.py de la fatiga Rev. 9): extremos, nudos intermedios y, en el riel
HEB, la rueda del carro como carga móvil (D-44: superposición de la flexión local, movil.py).
Barras sin carga móvil: σ = |N|/A + |My|/Sy + |Mz|/Sz (suma de valores absolutos, del lado seguro, igual que la Rev. 1).
Riel HEB con la rueda móvil: σ en las 4 esquinas con su signo, N, My y Mz de la misma posición de la rueda; la rueda se
corre sólo hasta mitad de camino a la posición RISA vecina (estado global y rueda coherentes, igual que movil.py).
τ = max(|Vy|/Avy, |Vz|/Avz) + |T|/Wt, en la misma posición de la rueda (Vy del riel = dMz/dX del momento total,
el lado mayor);  σcp = √(σ² + 3τ²)."""
import os, sys, json, numpy as np
from pathlib import Path
AQUI = Path(__file__).resolve().parent
R9 = AQUI.parents[1] / 'fatiga-barras' / 'rev-9'
sys.path.insert(0, str(R9)); os.chdir(R9)
src = open(R9 / 'movil.py').read().split('# ---- 1)')[0]
g = {'__name__': 'movil_lib', '__file__': str(R9 / 'movil.py')}; exec(compile(src, 'movil.py', 'exec'), g)
C, fuerzas, risa, ruedas, viga, interp_cols, XG, jx, COL, MON, E, IZ, IY = (g[k] for k in ('C', 'fuerzas', 'risa', 'ruedas', 'viga', 'interp_cols', 'XG', 'jx', 'COL', 'MON', 'E', 'IZ', 'IY'))
from v19lib import PUENTE, MEM, POS, prop, NOMBRE, GRUPOS, cp
MV = json.load(open(R9 / 'movil.json')); KMON = MV['k_montante']; SG = {int(k): v for k, v in MV['signo'].items()}
RANGO = MV['recorrido']
MZ, _ = viga(E * IZ, COL, MON, KMON); MY, _ = viga(E * IY, COL, [], 0.0)
RP = 235.0                                              # F-24, IRAM-IAS U 500-503 tabla 1 (e ≤ 16 mm)
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}
LCS = list(range(8, 69)); caso = lambda lc: next(k for k in ('I', 'II', 'III') if lc in GRUPOS[k])

def scp(S, p):
    N, Vy, Vz, T, My, Mz = (S[..., i] for i in range(6))
    sig = np.abs(N) * 1e3 / p['A'] + np.abs(My) * 1e6 / p['Sy'] + np.abs(Mz) * 1e6 / p['Sz']
    tau = np.maximum(np.abs(Vy) * 1e3 / p['Avy'], np.abs(Vz) * 1e3 / p['Avz']) + np.abs(T) * 1e6 / p['Wt']
    return np.sqrt(sig**2 + 3 * tau**2), sig, tau

res = {}                                                # set -> caso -> mejor
SOLO_RIEL = os.environ.get('SOLO_RIEL') == '1'          # rehace sólo el riel; el resto sale del json anterior
if SOLO_RIEL:
    res = {st: d for st, d in json.load(open(AQUI / 'resist_datos.json'))['res'].items() if st not in ('1_Larguero HEB120', 'HEB fuera de la junta central')}
def guardar(st, cs, U, info):
    d = res.setdefault(st, {}).setdefault(cs, dict(U=0))
    if U > d['U']: res[st][cs] = dict(U=float(U), n=float(NU[cs] / U), **info)

# 1) todas las barras del puente, sin carga móvil: extremos y nudos intermedios, los dos lados
for m in ([] if SOLO_RIEL else PUENTE):
    p = prop(m); st = MEM[m]['set']
    for k in POS:
        c = C[k]; xs = sorted({0.0, c.L[m], *[round(x, 1) for x, _ in c.interior(m)]})
        for lc in LCS:
            w, ld, _ = fuerzas(k, m, lc)
            S = np.array([c.at(m, lc, x, w, sd, ld) for x in xs for sd in (-1, 1)])
            s, sg, ta = scp(S, p); i = int(s.argmax())
            guardar(st, caso(lc), s[i] / RP, dict(barra=m, x=float(xs[i // 2]), pos=k, lc=lc, sig=float(sg[i]), tau=float(ta[i]), movil=False))
    print(m, end=' ', flush=True)
print()
# 2) riel HEB con la rueda como carga móvil (cada 50 mm y puntos especiales)
def full(k, zr, lc, X, side):
    m, t, sx = g['ubicar'](zr, X); w, ld, _ = fuerzas(k, m, lc)
    S = C[k].at(m, lc, t, w, side * sx, ld); Mg = -sx * (C[k].R[m].T @ S[3:])
    return np.r_[S[0], S[1], S[2], S[3], Mg[1], Mg[2]]
PTS = np.unique(np.r_[XG[::5], COL, MON]); PTS = PTS[(PTS > -10713) & (PTS < 10713)]; iP = np.array([jx(x) for x in PTS])
iL = np.maximum(np.searchsorted(XG, PTS - 9.0, side='right') - 1, 0); iR = np.minimum(np.searchsorted(XG, PTS + 9.0), len(XG) - 1)   # vecinos a ≥ 9 mm
BAR = {zr: [g['ubicar'](zr, x)[0] for x in XG] for zr in (750, -750)}
P = prop('M431')
XS = {}
for k in POS:
    for zr_, rr_ in ruedas(k, 8).items():
        for L, x, _, _ in rr_: XS.setdefault((L, cp(k)), set()).add(round(x, 1))
def vent(L, x, c):
    """mitades del camino a las posiciones RISA vecinas del mismo vínculo; en los extremos, el recorrido (movil.py)."""
    xs = sorted(XS[(L, c)]); i = int(np.argmin([abs(v - x) for v in xs]))
    a = (xs[i - 1] + xs[i]) / 2 if i > 0 else RANGO[L][0]; b = (xs[i] + xs[i + 1]) / 2 if i < len(xs) - 1 else RANGO[L][1]
    return a, b
for zr in (750, -750):
    for k in POS:
        for lc in LCS:
            rr = ruedas(k, lc)[zr]
            lo = max(vent(L, x, cp(k))[0] - x for L, x, _, _ in rr); hi = min(vent(L, x, cp(k))[1] - x for L, x, _, _ in rr)
            D = np.unique(np.r_[np.arange(lo, hi + 0.1, 10.0), 0.0]); D = D[(D >= lo - 0.1) & (D <= hi + 0.1)]
            mz0 = sum(Fy * interp_cols(MZ, np.array([x]))[iP, 0] for _, x, Fy, _ in rr)
            my0 = sum(Fz * interp_cols(MY, np.array([x]))[iP, 0] for _, x, _, Fz in rr)
            mzD = sum(Fy * interp_cols(MZ, x + D)[iP] for _, x, Fy, _ in rr)
            myD = sum(Fz * interp_cols(MY, x + D)[iP] for _, x, _, Fz in rr)
            # momento total en los nudos vecinos de la grilla (corte vertical = dMz/dX, sin ambigüedad de signo)
            mz0L = sum(Fy * interp_cols(MZ, np.array([x]))[iL, 0] for _, x, Fy, _ in rr); mzDL = sum(Fy * interp_cols(MZ, x + D)[iL] for _, x, Fy, _ in rr)
            mz0R = sum(Fy * interp_cols(MZ, np.array([x]))[iR, 0] for _, x, Fy, _ in rr); mzDR = sum(Fy * interp_cols(MZ, x + D)[iR] for _, x, Fy, _ in rr)
            mL = np.array([BAR[zr][a] == BAR[zr][b] for a, b in zip(iL, iP)])[:, None]; mR = np.array([BAR[zr][a] == BAR[zr][b] for a, b in zip(iR, iP)])[:, None]
            assert (mL | mR).all()
            for side in (-1, 1):
                F = np.array([full(k, zr, lc, x, side) for x in PTS])   # N, Vy, Vz, T, My_g, Mz_g
                Mz = F[:, 5:6] - SG[1] * mz0[:, None] + SG[1] * mzD          # [pts, nD], misma posición de rueda
                My = F[:, 4:5] - SG[2] * my0[:, None] + SG[2] * myD
                FL = np.array([full(k, zr, lc, x, side) for x in XG[iL]]); FR = np.array([full(k, zr, lc, x, side) for x in XG[iR]])
                MzL = FL[:, 5:6] - SG[1] * mz0L[:, None] + SG[1] * mzDL; MzR = FR[:, 5:6] - SG[1] * mz0R[:, None] + SG[1] * mzDR
                vL = np.abs(Mz - MzL) / (PTS - XG[iL])[:, None]; vR = np.abs(MzR - Mz) / (XG[iR] - PTS)[:, None]
                # lado del corte = lado de la sección (side): en un nudo con carga puntual Mz salta; del otro lado sólo si el vecino es otra barra
                Vy = (np.where(mL, vL, vR) if side < 0 else np.where(mR, vR, vL)) * 1e3     # [kN]
                sN = -F[:, 0:1] * 1e3 / P['A']                                    # compresión + en RISA
                sig = np.max([np.abs(sN + a * My * 1e6 / P['Sy'] + b * Mz * 1e6 / P['Sz']) for a in (1, -1) for b in (1, -1)], axis=0)
                tau = np.maximum(Vy * 1e3 / P['Avy'], np.abs(F[:, 2:3]) * 1e3 / P['Avz']) + np.abs(F[:, 3:4]) * 1e6 / P['Wt']
                s2 = np.sqrt(sig**2 + 3 * tau**2)
                for st_, msk in (('1_Larguero HEB120', np.ones(len(PTS), bool)), ('HEB fuera de la junta central', np.abs(PTS) > 300)):
                    s3 = np.where(msk[:, None], s2, -1); i, j = np.unravel_index(int(s3.argmax()), s3.shape)
                    guardar(st_, caso(lc), s2[i, j] / RP, dict(barra=g['ubicar'](zr, PTS[i])[0], x=float(PTS[i]), pos=k, lc=lc, sig=float(sig[i, j]), tau=float(tau[i, j]), delta=float(D[j]), movil=True, riel=zr))
    print('riel', zr, flush=True)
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
    print(f"{NOMBRE.get(st, st):34s}", ' '.join(f"{cs}: U={v['U']:.3f} n={v['n']:.2f} {v['barra']} {'móvil' if v['movil'] else ''}" for cs, v in d.items()))
for st, d in uc.items(): print('UC', NOMBRE.get(st, st), {cs: (v['uc'], v['eq']) for cs, v in d.items()})
