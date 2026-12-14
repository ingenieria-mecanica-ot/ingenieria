"""Tensiones de los 22 postes 80×80×6,35 de la unión cinta–puente, tal como las reporta RISA V19 (D-46, normas §6.8).

Fuente: bloque 12 del reporte (tensiones por sección: axil, corte y, corte z, flexión y-arriba, y-abajo, z-arriba,
z-abajo [MPa]; RISA: compresión positiva). 5 estaciones por poste: 0, L/4, L/2, 3L/4, L desde el nudo I (pie, eje
del TS); L = 292,71 mm. No se interpola entre estaciones.
Rozamiento cinta–puente: NO incluido (RISA no lo modela; decisión de Fede del 9 dic: queda pendiente en el fijo).

Factores (criterio de Fede: a la vista):
- Las combinaciones de RISA ya traen ν (ISO 5049-1 §5.3): caso I = LC 8–17 (ν = 1,5), II = 18–53 (1,33), III = 54–68 (1,2).
- Estática: σ(×ν) ≤ f_y = 235 MPa  ⇔  σ(sin ν) ≤ σ_a = f_y/ν.
- Fatiga (ISO 5049-1 §7.1): cargas de caso I sin mayorar = σ(LC 8–17)/1,5.
Fatiga por esquina (4 esquinas) y por contrapeso: con las 7 posiciones × 10 combinaciones de caso I (70 valores),
σ_max = el de mayor valor absoluto, σ_min = el extremo opuesto, κ = σ_min/σ_max (§7.2.2), U = |σ_max|/σ_D(κ).
σ_D: clase C (decidida el 9 dic), tablas 20/21 leídas en la Rev. 8/9 de fatiga de barras (S-025), Fe 360.
Uso: V19_TXT=<carpeta .txt> python3 postes_risa.py -> postes_risa.json
"""
import glob, json, os
import numpy as np
D = os.environ.get('V19_TXT', '.')
HERE = os.path.dirname(os.path.abspath(__file__))
CV = json.load(open(os.path.join(HERE, 'curvas_iso5049_t20_t21.json')))
def sD(k, det, cls='C'):
    """σ_D [MPa] clase C, caso constructivo det ('K3'|'K4'); tracción si σ_max > 0 (t.20), compresión si < 0 (t.21)."""
    return lambda smax: float(np.interp(k, CV['kappa'], CV[f'{cls}_{"t" if smax > 0 else "c"}_{det}']))
POSTES = None
S = {}                      # (run, LC, poste, estación) -> 7 valores
for f in sorted(glob.glob(f'{D}/Scrapper_V19_Integrado_*.txt')):
    run = os.path.basename(f)[len('Scrapper_V19_Integrado_'):-4]
    mem = set()
    with open(f, errors='replace') as h:
        for l in h:
            if l.count(',') == 10 and "'1_Union Cinta Puente'" in l and ",'M" in l:
                mem.add(l.split(',')[1].strip("'"))
    POSTES = sorted(mem, key=lambda m: int(m[1:]))
    lc = m = None                                # RISA deja vacíos LC y barra en las secciones 2 a 5
    with open(f, errors='replace') as h:
        for l in h:
            if l.count(',') == 10 and (",'" not in l or ",'',''," in l):
                r = l.rstrip('\n').split(',')
                if r[1] != "''": lc, m = r[1], r[2]
                r[1], r[2] = lc, m
                if r[2] in mem:
                    S[(run, int(r[1]), r[2], int(r[3]))] = [float(x) for x in r[4:11]]
RUNS = sorted({k[0] for k in S})
CP = {'27.5': [r for r in RUNS if r.endswith('27.5')], '40': [r for r in RUNS if r.endswith('_40')]}
assert len(CP['27.5']) == len(CP['40']) == 7
SIG = [(+1, +1), (+1, -1), (-1, +1), (-1, -1)]
def corners(v):
    a, _, _, y1, _, z1, _ = v
    return [-a + sy * y1 + sz * z1 for sy, sz in SIG]
out = {}
for p in POSTES:
    for st in range(1, 6):
        e = dict(est=st)
        allv = [S[(r, lc, p, st)] for r in RUNS for lc in range(8, 69)]
        e['estatica_xnu'] = round(max(max(abs(c) for c in corners(v)) for v in allv), 2)
        e['U_estatica'] = round(e['estatica_xnu'] / 235.0, 3)

        for cp, rr in CP.items():
            vals = np.array([corners(S[(r, lc, p, st)]) for r in rr for lc in range(8, 18)]) / 1.5
            for c in range(4):
                col = vals[:, c]
                smax = col[np.argmax(np.abs(col))]
                smin = col.min() if smax > 0 else col.max()
                k = smin / smax if smax else 0.0
                for det in ('K3', 'K4'):
                    U = abs(smax) / sD(k, det)(smax)
                    key = f'U_{det}'
                    if U > e.get(key, -1):
                        e[key] = round(U, 3); e[f'{det}_dato'] = dict(cp=cp, esquina=c, smax=round(smax, 2), smin=round(smin, 2), kappa=round(k, 3), sD=round(sD(k, det)(smax), 1))
        out[f'{p}|{st}'] = e
json.dump(out, open(os.path.join(HERE, 'postes_risa.json'), 'w'), indent=1)
print('poste est | estática ×ν [MPa] U | fatiga C: U_K3 (σmax, κ) U_K4')
for p in POSTES:
    for st in (1, 2, 3):
        e = out[f'{p}|{st}']; d = e['K3_dato']
        print(p, st, '| %.1f %.2f | %.2f (%.1f, %.2f) %.2f' % (e['estatica_xnu'], e['U_estatica'], e['U_K3'], d['smax'], d['kappa'], e['U_K4']))
