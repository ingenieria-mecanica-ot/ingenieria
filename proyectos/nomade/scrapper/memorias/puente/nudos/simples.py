"""Nudos de tubo a tubo sin chapas del puente: tipos C (montante bajo el riel), D (montante sobre la diagonal Pratt),
E (cruce de cruces horizontales inferiores), E2 (superiores), F (cruce de cruces verticales 50) y F2 (cruce de cruces verticales 80 de extremo).

Uso: python3 simples.py C D E E2 F F2   (escribe nudos/<tipo>/datos.json)
"""
import sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'lib'))
import base as B
import nudo as ND
import tipo as TP
import tubos as TU
import risa

MON, P80, X50, X80 = '1_Montante C50', '1_Pratt C80', '1_Cruces C50', '1_Cruces Verticales C80'


def roles_simple(d, n):
    R = {}
    for k, b in enumerate(ND.barras_en(d, n)):
        R[f"b{k}"] = b
    return R


def fop_de(ext, claves):
    return max([TU.f_comp(ext[k][1], TU.prop(ext[k][0])[2]) for k in claves] + [0.0])


# ---------------------------------------------------------------- C: montante bajo el ala inferior del HEB
def caras_C(res, ext, fo, cs):
    e = ext['b0']
    return [('MON.filete_perim', TU.perimetral(e, cs, 60.0)), ('alma_MON', TU.alma(e[1][0], 50.0))]


def fat_C(d, lc, n, R, inst, ext):
    e = ext['b0']
    pr = TU.perimetral(e, None, 60.0); sg = (-np.sign(e[1][0]) or 1.0)
    yield 'fcols@MON', sg * pr['qs'] / (0.707 * TU.H)       # σ⊥ (ISO 5049-1 §7.3, t.21, caso 348 con calidad especial, D-108)
    yield 'fcoll@MON', sg * pr['ql'] / (0.707 * TU.H)       # τ∥ (t.24)


# ---------------------------------------------------------------- D: montante sobre la diagonal Pratt
def _D(ext):
    """Montante, mitades de la diagonal interrumpida y diagonal pasante (barra física del modelo) con su tensión."""
    d, lc, n = ext['__ctx']
    m = next(k for k in ext if k != '__ctx' and ext[k][0]['set'] == MON)
    ps = [k for k in ext if k != '__ctx' and ext[k][0]['set'] == P80]
    pas, est = ND.pasantes(d, n, [P80])[0]
    f = d['S'][pas['m']][d['LC'].index(lc), est]
    fop = max(TU.f_comp(f, TU.prop(pas)[2]), 0.0)
    return m, ps, pas, fop


def caras_D(res, ext, fo, cs):
    m, ps, pas, fop = _D(ext)
    w, p, _ = TU.rama(ext[m], pas, fop, cs)
    out = [('MON.filete', w), ('MON.pared', p)]
    best = {}
    for k in ps:
        w, p, _ = TU.rama(ext[k], pas, fop, cs, X_=True)
        for cid, r in (('DIAG.filete', w), ('DIAG.pared', p)):
            if r['dcr'] > best.get(cid, dict(dcr=-1))['dcr']:
                best[cid] = r
    return out + list(best.items())


def fat_D(d, lc, n, R, inst, ext):
    m, ps, pas, fop = _D(ext)
    yield 'fk5s@MON', TU.rama(ext[m], pas, 0.0, 'I')[2]
    for j, k in enumerate(ps):
        yield f'fk5s@DIAG{j}', TU.rama(ext[k], pas, 0.0, 'I', X_=True)[2]


# ---------------------------------------------------------------- E, F, F2: cruce de cuatro barras (X)
def caras_X(res, ext, fo, cs):
    ext = {k: e for k, e in ext.items() if k != '__ctx'}
    pares = TU.pares_colineales({k: e[0] for k, e in ext.items()}, ext.keys())
    best = {}
    for i in (0, 1):                     # par pasante
        pas, ram = pares[i], pares[1 - i]
        f = fop_de(ext, pas)
        for k in ram:
            w, p, _ = TU.rama(ext[k], ext[pas[0]][0], f, cs, X_=True)
            for cid, r in (('RAMA.filete', w), ('RAMA.pared', p)):
                r['pasante'] = f"{ext[pas[0]][0]['m']}/{ext[pas[1]][0]['m']}"
                if r['dcr'] > best.get(cid, dict(dcr=-1))['dcr']:
                    best[cid] = r
    return list(best.items())


def fat_X(d, lc, n, R, inst, ext):
    ext = {k: e for k, e in ext.items() if k != '__ctx'}
    pares = TU.pares_colineales({k: e[0] for k, e in ext.items()}, ext.keys())
    for i in (0, 1):
        pas, ram = pares[i], pares[1 - i]
        for j, k in enumerate(ram):
            yield f'fk5s@op{i}r{j}', TU.rama(ext[k], ext[pas[0]][0], 0.0, 'I', X_=True)[2]


DET = {'fk5s': dict(tipo='normal', grupo='K4', det=448, Fy=B.FY_TUBO), 'fcols': dict(tipo='normal', grupo='K3', det=348, Fy=B.FY_TUBO),  # fcols: calidad especial, D-108
       'fcoll': dict(tipo='corte')}
TIPOS = {
    'C': dict(y=2200, firma=[MON], caras=caras_C, fatiga=fat_C),
    'D': dict(y=1225, firma=[MON, P80, P80], caras=caras_D, fatiga=fat_D),
    'E': dict(y=250, firma=[X50] * 4, caras=caras_X, fatiga=fat_X),
    'E2': dict(y=2200, firma=[X50] * 4, caras=caras_X, fatiga=fat_X),
    'F': dict(y=1210, firma=[X50] * 4, caras=caras_X, fatiga=fat_X),
    'F2': dict(y=1210, firma=[X80] * 4, caras=caras_X, fatiga=fat_X),
}


def correr(t):
    cfg = TIPOS[t]
    T = dict(id=t, roles=roles_simple, cartelas=[], caras=cfg['caras'], k5=[], fop=lambda ext: 0.0,
             fatiga=cfg['fatiga'], detalles=DET)
    C = ND.Corridas()
    nudos = ND.nudos_por_firma(C.roz[risa.POS[0]], cfg['y'], cfg['firma'])
    est, est35 = TP.estatica(T, C, nudos)
    cic, fat, fat35 = TP.fatiga(T, C, nudos)
    out = AQUI / t
    out.mkdir(exist_ok=True)
    TP.guardar(out / 'datos.json', nudos=nudos, estatica=est, estatica35=est35, fatiga=fat, fatiga35=fat35, ciclos=cic, geo={})
    print(t, len(nudos), nudos[:4])
    for k, r in sorted(est.items(), key=lambda kv: -kv[1]['dcr']):
        print(f"  {k:18s} {r['dcr']:.3f} {est35[k]['dcr']:.3f} {r['nudo']} {r['pos'][:12]} LC{r['lc']}")
    for k, r in sorted(fat.items(), key=lambda kv: -kv[1]['dcr'])[:2]:
        print(f"  FAT {k:14s} {r['dcr']:.3f} {fat35[k]['dcr']:.3f} smax {r['smax']:.1f} k {r['kappa']:.2f} cap {r['cap']:.1f}")


if __name__ == '__main__':
    for t in sys.argv[1:]:
        correr(t)
