"""Riel HEB 120: envolvente de la rueda del carro como carga móvil (interpretación 16; decisión D-44 del 9/12/2026).

Estado con las ruedas corridas Δ a lo largo del riel, para cada corrida y cada LC del caso I:
    S(X; Δ) = S_RISA(X) − S_loc(X; ruedas en su lugar) + S_loc(X; ruedas corridas Δ)
S_RISA: esfuerzos de RISA V19 reconstruidos por equilibrio (recon.py, mismo ajuste que fat9_datos.py).
S_loc: flexión local del riel por las cargas de rueda, viga continua Euler-Bernoulli a lo largo del riel:
  - vertical (Mz, eje fuerte): apoyos rígidos en los nudos de columna y en los extremos; apoyo elástico k en los
    montantes C50 (apoyan a mitad de la diagonal Pratt). k se ajusta para que la reacción del montante del modelo
    iguale el axil del montante en RISA.
  - lateral (My, eje débil): apoyos en los nudos de columna y extremos (transversales y cruces). Sin montantes.
  - torsión del riel: no se considera.
Todas las ruedas de un riel se corren juntas, dentro del recorrido de las 7 posiciones de RISA. El estado global de
cada corrida se combina con las ruedas corridas hasta mitad de camino a la posición RISA vecina (MOVIL_VENTANA=1,
valor por defecto: estado global y rueda coherentes, así σmin, σmax y κ salen de estados físicos). Con MOVIL_VENTANA=0,
cualquier posición del recorrido (envolvente mezclada, κ del lado inseguro para el uso). Clase C, caso I / 1,5."""
import rutas, json, numpy as np
from v19lib import PUENTE, MEM, POS, cp, prop, SEC, IX
from recon import Corrida
CV = json.load(open(rutas.AQUI / 'curvas_iso5049_t20_t21.json')); KG = np.array(CV['kappa'])
sD = lambda s, K, k: np.interp(k, KG, np.array(CV[f'C_{s}_{K}']))
RALA = [13, 313, 1863, 2363, 3913, 4413, 5963, 6463, 8013, 8513, 10063, 10363, 10663]   # igual que fat9_datos.py
RAL = [263, 10710]
C = {k: Corrida(k) for k in POS}
FIT = {}
def fuerzas(k, m, lc):
    """w y cargas de nudo de la barra (mismo ajuste que fat9_datos.py)."""
    if (k, m, lc) not in FIT:
        if C[k].interior(m):
            FIT[(k, m, lc)] = C[k].fit(m, lc, SEC[k][IX[m], lc - 8].astype(float))
        else:
            st = np.linspace(0, C[k].L[m], 5); R = SEC[k][IX[m], lc - 8].astype(float)
            b = np.array([C[k].at(m, lc, x, np.zeros(3), 1, []) for x in st])
            w = np.array([np.sum(st * (b - R)[:, i]) / np.sum(st * st) for i in range(3)]); FIT[(k, m, lc)] = (w, [], 0.0)
    return FIT[(k, m, lc)]
E = 200000.0; IZ, IY = 864e4, 318e4                    # HEB 120 [mm4]: eje fuerte y débil (catálogo)
P = prop('M431'); A, SZ, SY = P['A'], P['Sz'], P['Sy']
HEB = [m for m in PUENTE if MEM[m]['set'] == '1_Larguero HEB120']
LINKS = ['M508', 'M509', 'M510', 'M511']                # vínculos de rueda del carro (barra redonda de 40)
c0 = C[POS[0]]
RIEL = {zr: [m for m in HEB if round(c0.NOD[MEM[m]['I']][2]) == zr] for zr in (750, -750)}
COL = [-10713, -10313, -8263, -6213, -4163, -2113, -63, 63, 2113, 4163, 6213, 8263, 10313, 10713]
MON = [-9288, -7238, -5188, -3138, -1088, 1088, 3138, 5188, 7238, 9288]

def ubicar(zr, X):
    best = None
    for m in RIEL[zr]:
        a, b = c0.NOD[MEM[m]['I']][0], c0.NOD[MEM[m]['J']][0]
        if min(a, b) - 0.5 <= X <= max(a, b) + 0.5:
            best = (m, min(abs(X - a), c0.L[m]), np.sign(b - a))
            if 0.5 < abs(X - a) < c0.L[m] - 0.5: break
    return best

def risa(k, zr, lc, X, side):
    """N [kN, compresión +], Mz_g, My_g [kN·m]: momento de la parte de X menor, en ejes globales."""
    m, t, sx = ubicar(zr, X); w, ld, _ = fuerzas(k, m, lc)
    S = C[k].at(m, lc, t, w, side * sx, ld)
    Mg = -sx * (C[k].R[m].T @ S[3:])
    return S[0], Mg[2], Mg[1]

def ruedas(k, lc):
    """{zr: [(vínculo, X, Fy, Fz)]}: fuerzas [kN] que cada rueda aplica al riel, en ejes globales."""
    c = C[k]; out = {750: [], -750: []}
    for L in LINKS:
        for e in ('I', 'J'):
            n = c.MEM[L][e]; X, Y, Z = c.NOD[n]
            if abs(Y - 2200) < 1:                      # nudo de la rueda sobre el riel
                f, _ = c.fjm(L, e, lc)                 # fuerza del nudo (riel) sobre el vínculo
                out[round(Z)].append((L, X, -f[1], -f[2]))   # fuerza del vínculo (rueda) sobre el riel
    return out

XW = sorted({round(x, 1) for k in POS for rr in ruedas(k, 8).values() for _, x, _, _ in rr})
XG = np.unique(np.round(np.r_[np.arange(-10713, 10713.1, 10.0), COL, MON, [s * x for x in RALA + RAL for s in (1, -1)], XW], 1))
XG = XG[(XG >= -10713) & (XG <= 10713)]; NG = len(XG)
jx = lambda X: int(np.argmin(abs(XG - X)))

def viga(EI, rig, spr, k):
    """Mo[i, j]: momento interno [kN·m] en XG[i] por 1 kN en +Y en XG[j]; Rs[s, j]: reacción del resorte s [kN]."""
    n = NG; K = np.zeros((2 * n, 2 * n)); KE = []
    for i in range(n - 1):
        L = XG[i + 1] - XG[i]
        ke = EI / L**3 * np.array([[12, 6*L, -12, 6*L], [6*L, 4*L*L, -6*L, 2*L*L], [-12, -6*L, 12, -6*L], [6*L, 2*L*L, -6*L, 4*L*L]])
        K[2*i:2*i+4, 2*i:2*i+4] += ke; KE.append(ke)
    js = [jx(x) for x in spr]
    for j in js: K[2*j, 2*j] += k
    fix = [2 * jx(x) for x in rig]; free = np.setdiff1d(np.arange(2 * n), fix)
    F = np.zeros((2 * n, n)); F[2 * np.arange(n), np.arange(n)] = 1e3
    U = np.zeros((2 * n, n)); U[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    Mo = np.zeros((n, n))
    for i in range(n - 1):
        Mo[i] = -(KE[i][1] @ U[2*i:2*i+4]) / 1e6        # momento del elemento a la derecha sobre su nudo izquierdo
    Rs = np.array([-k * U[2 * j] / 1e3 for j in js])
    return Mo, Rs

def interp_cols(M, X):
    """columnas de M para cargas en las abscisas X (reparto lineal entre nudos de XG)."""
    X = np.clip(X, XG[0], XG[-1]); i = np.clip(np.searchsorted(XG, X) - 1, 0, NG - 2)
    t = (X - XG[i]) / (XG[i + 1] - XG[i])
    return M[:, i] * (1 - t) + M[:, i + 1] * t

# ---- 1) k del montante: reacción del modelo contra el axil del montante en RISA (LC 8 a 17, 14 corridas)
def montante_risa(k, zr, xm, lc):
    c = C[k]; n = [nn for nn, p in c.NOD.items() if abs(p[0] - xm) < 1 and abs(p[2] - zr) < 1 and abs(p[1] - 2200) < 1][0]
    mm, e = [(m, e) for m, e in c.att[n] if MEM.get(m, {}).get('set') == '1_Montante C50'][0]
    f, _ = c.fjm(mm, e, lc); return -f[1]           # fuerza del montante sobre el riel, +Y
casos = [(k, lc, zr, rr) for k in POS for lc in range(8, 18) for zr, rr in ruedas(k, lc).items()]
ajuste = []
for kk in np.logspace(2.5, 6.5, 17):
    _, Rs = viga(E * IZ, COL, MON, kk); e2 = []
    for k, lc, zr, rr in casos:
        for s, xm in enumerate(MON):
            if min(abs(xm - x) for _, x, _, _ in rr) > 2100: continue
            mod = sum(Fy * interp_cols(Rs[s:s+1], np.array([x]))[0, 0] for _, x, Fy, _ in rr)
            e2.append((montante_risa(k, zr, xm, lc), mod))
    e2 = np.array(e2); ajuste.append((kk, float(np.sqrt(np.mean((e2[:, 0] - e2[:, 1])**2))), e2))
KMON, RMS, E2 = min(ajuste, key=lambda a: a[1])
print(f"k montante = {KMON:.3g} N/mm; error RMS de la reacción = {RMS:.2f} kN (reacción RISA entre {E2[:,0].min():.1f} y {E2[:,0].max():.1f})")
MZ, _ = viga(E * IZ, COL, MON, KMON)
MY, _ = viga(E * IY, COL, [], 0.0)

# ---- 2) signo: la superposición tiene que borrar el quiebre del momento bajo la rueda (control de convención)
def quiebre(k, lc, zr, rr, comp, Mloc, sg):
    q = []
    for _, x, Fy, Fz in rr:
        xs = np.array([x - 100, x, x + 100]); loc = sum((Fy if comp == 1 else Fz) * interp_cols(Mloc, np.array([xx]))[[jx(v) for v in xs], 0] for _, xx, Fy, Fz in rr)
        r = np.array([risa(k, zr, lc, v, 1)[comp] for v in xs]) - sg * loc
        q.append(abs(r[0] - 2 * r[1] + r[2]))
    return max(q)
SG = {}
for comp, Mloc in ((1, MZ), (2, MY)):
    tot = {sg: sum(quiebre(k, lc, zr, rr, comp, Mloc, sg) for k, lc, zr, rr in casos[::7]) for sg in (1, -1)}
    SG[comp] = min(tot, key=tot.get); print('componente', comp, 'quiebre residual', {s: round(v, 2) for s, v in tot.items()})

# ---- 3) envolvente
# esquinas del ala superior: bajo la rueda el momento local comprime el ala superior (Fy de la rueda > 0 en esta convención)
s_sag = np.sign(SG[1] * MZ[jx(5617.0), jx(5617.0)])
ESUP = [e for e, (a, b) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))) if b * s_sag < 0]
PTS = np.array([x for x in XG if -10713 < x < 10713])
tipo = {x: ('RALA' if any(abs(abs(x) - r) < 0.6 for r in RALA) else 'RAL' if any(abs(abs(x) - r) < 0.6 for r in RAL) else 'riel') for x in PTS}
rango = {}
for k in POS:
    for zr, rr in ruedas(k, 8).items():
        for L, x, _, _ in rr: rango.setdefault(L, [x, x]); rango[L] = [min(rango[L][0], x), max(rango[L][1], x)]
import os
VENTANA = os.environ.get('MOVIL_VENTANA', '1') == '1'
MONT2 = os.environ.get('MOVIL_MONT2') == '1'          # alternativa: montantes intermedios a mitad de cada tramo columna–montante
MID = sorted({(a + b) / 2 for a in COL for b in MON if abs(a - b) < 1100})
if os.environ.get('MOVIL_MID'): MID = [float(v) for v in os.environ['MOVIL_MID'].split(',')]   # montantes solo en esos X
SAL_MID = os.environ.get('MOVIL_SAL')
MZN = viga(E * IZ, COL, MON + MID, KMON)[0] if MONT2 else MZ   # SUPUESTO: mismo k que los montantes C50 actuales
SAL = os.environ.get('MOVIL_SAL') or ('movil_mont2.json' if MONT2 else 'movil.json')
XS = {}
for k in POS:
    for zr, rr in ruedas(k, 8).items():
        for L, x, _, _ in rr: XS.setdefault((L, cp(k)), set()).add(round(x, 1))
def vent(L, x, c):
    """mitades del camino a las posiciones RISA vecinas del mismo vínculo (en los extremos, el recorrido)."""
    xs = sorted(XS[(L, c)]); i = int(np.argmin([abs(v - x) for v in xs]))
    a = (xs[i - 1] + xs[i]) / 2 if i > 0 else rango[L][0]; b = (xs[i] + xs[i + 1]) / 2 if i < len(xs) - 1 else rango[L][1]
    return a, b
res = {}; det = {}
iP = np.array([jx(x) for x in PTS])
for zr in (750, -750):
    for c in (27.5, 40.0):
        vmax = np.full((2, len(PTS), 4), -np.inf); vmin = np.full((2, len(PTS), 4), np.inf)
        for k in [k for k in POS if cp(k) == c]:
            for lc in range(8, 18):
                rr = ruedas(k, lc)[zr]
                lo = max(rango[L][0] - x for L, x, _, _ in rr); hi = min(rango[L][1] - x for L, x, _, _ in rr)
                if VENTANA:   # estado global y rueda coherentes: la rueda sólo se corre hasta mitad de camino a la posición vecina
                    lo = max(lo, max(vent(L, x, c)[0] - x for L, x, _, _ in rr)); hi = min(hi, min(vent(L, x, c)[1] - x for L, x, _, _ in rr))
                D = np.unique(np.r_[np.arange(lo, hi + 0.1, 10.0), [p - x for p in PTS[[tipo[p] != 'riel' for p in PTS]] for _, x, _, _ in rr], 0.0])
                D = D[(D >= lo - 0.1) & (D <= hi + 0.1)]
                mz0 = sum(Fy * interp_cols(MZ, np.array([x]))[iP, 0] for _, x, Fy, _ in rr)
                my0 = sum(Fz * interp_cols(MY, np.array([x]))[iP, 0] for _, x, _, Fz in rr)
                mzD = sum(Fy * interp_cols(MZN, x + D)[iP] for _, x, Fy, _ in rr)   # con montantes intermedios si MONT2       # [pts, nD]
                myD = sum(Fz * interp_cols(MY, x + D)[iP] for _, x, _, Fz in rr)
                for si, side in enumerate((-1, 1)):
                    R = np.array([risa(k, zr, lc, x, side) for x in PTS])             # N, Mz, My
                    N = R[:, 0:1]; Mz = R[:, 1:2] - SG[1] * mz0[:, None] + SG[1] * mzD; My = R[:, 2:3] - SG[2] * my0[:, None] + SG[2] * myD
                    for e, (a, b) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
                        s = (-N * 1e3 / A + a * My * 1e6 / SY + b * Mz * 1e6 / SZ) / 1.5
                        vmax[si, :, e] = np.maximum(vmax[si, :, e], s.max(1)); vmin[si, :, e] = np.minimum(vmin[si, :, e], s.min(1))
        sm = np.where(np.abs(vmax) >= np.abs(vmin), vmax, vmin); so = np.where(sm == vmax, vmin, vmax); kap = so / sm
        for si in range(2):
            for j, x in enumerate(PTS):
                K = 'K4' if tipo[x] == 'RALA' else 'K3'
                for e in (ESUP if tipo[x] == 'riel' else range(4)):   # topes: sólo el ala superior
                    U = abs(sm[si, j, e]) / sD('t' if sm[si, j, e] > 0 else 'c', K, kap[si, j, e])
                    key = (zr, round(float(x), 1), tipo[x])
                    if U > res.get(key, (0,))[0]: res[key] = (float(U), float(sm[si, j, e]), float(kap[si, j, e]), c, K)
                    if tipo[x] == 'riel':                                   # topes: σ y κ para curvas sin soldadura (W0, W1)
                        q = det.setdefault(key, []); q.append((float(sm[si, j, e]), float(kap[si, j, e]), c))
top = sorted(res.items(), key=lambda kv: -kv[1][0])
out = dict(ventana=VENTANA, mont2=MONT2, mid=MID,
           topes_det=[[z, x, sorted(v, key=lambda r: -abs(r[0]))] for (z, x, _), v in det.items()], esquinas_sup=ESUP, k_montante=KMON, rms_montante=RMS, signo=SG, recorrido={L: v for L, v in rango.items()},
           max_tipo={t: max(([kv for kv in top if kv[0][2] == t]), key=lambda kv: kv[1][0]) for t in ('RALA', 'RAL', 'riel')},
           rala=sorted([(z, x, *v) for (z, x, t), v in res.items() if t == 'RALA'], key=lambda r: -r[2]),
           perfil={str(z): [(x, res[(z, x, tipo[x])][0]) for x in map(lambda v: round(float(v), 1), PTS[::5])] for z in (750, -750)},
           n_fuera=sum(1 for v in res.values() if v[0] > 1),
           tabla=[[z, x, t, *v] for t in ('RALA', 'riel', 'RAL') for z in (750, -750)
                  for (zz, x, tt), v in [max(((k_, v_) for k_, v_ in res.items() if k_[0] == z and k_[2] == t), key=lambda kv: kv[1][0])]],
           perfil_topes={str(z): [(x, res[(z, x, 'riel')][0]) for x in map(lambda v: round(float(v), 1), PTS[::5]) if (z, x, 'riel') in res] for z in (750, -750)})
json.dump(out, open(rutas.AQUI / SAL, 'w'), indent=1, default=float)
for t, kv in out['max_tipo'].items(): print(t, kv)
print('puntos con U > 1:', out['n_fuera'])
for r in out['rala'][:12]: print('RALA', r)
