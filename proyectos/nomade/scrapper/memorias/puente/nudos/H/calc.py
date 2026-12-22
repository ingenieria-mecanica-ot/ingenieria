"""Nudo H del puente (NS-8): nudo inferior de cabecera, sobre la testera (RISA N17, N19, N373, N383; x = ±10 313, y = 250).

Alcance: soldaduras de las barras al nudo y a las bridas, y los modos de la barra y de la chapa en la ranura.
  - Larguero 120×120 a tope sobre la placa BLT-G (filete perimetral).
  - Columna 80×80 a tope sobre la placa BS-G (filete perimetral).
  - Diagonal Pratt 80 ranurada sobre BLT-G2 (chapa GP), cruz de piso 50 sobre BLT-G1 (GX),
    saliente 50 sobre BS-G1 (GS) y cruz vertical 80 sobre BS-G2 (GV).
  - Filetes chapa–larguero (GP, GX) y chapa–columna (GS, GV) y las paredes de esos tubos.
  - Filetes chapa–placa G (BLT-G, BS-G) por la misma UFM (acordado con UA-5 y UA-6).
Frontera: los rigidizadores N1, las placas G y UT, los bulones y la soldadura UT–testera son de las memorias de las
bridas (UA-5 BLT, UA-6 BS).

Geometría: STEP del CAD (lib/step_chapas.json, lib/step_solidos.json), esquina x < 0, z < 0 del STEP; punto de trabajo
PT = (−750, −975, −10 369) del STEP = intersección de los ejes de larguero, columna y las cuatro barras (medido: < 1 mm).
Demanda: RISA V19_Roz (estática, LC 8–68 y 97–132) y V19_V2 caso I ÷ 1,5 (fatiga), extremos tal cual (lib/nudo.py).
"""
import sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
import base as B
import nudo as ND
import tipo as TP
import tubos as TU
import verif as V
import risa

Y = np.array([0, 1., 0])
L120, C80, P80, X50, V80, S50 = ('1_Larguero C120', '1_Columas C80', '1_Pratt C80', '1_Cruces C50',
                                 '1_Cruces Verticales C80', '1_Saliente C50')
H = 6.0                                     # cateto de todos los filetes (D-94, D-102)
T_LAR = B.K_T * 6.35; T_COL = B.K_T * 6.35
SL = B.SEC['120X120X6.35']; SCO = B.SEC['80X80X6.35']
# Distancias del PT a la cara soldada del tubo a tope (STEP): larguero contra BLT-G, columna contra BS-G.
E_LAR, E_COL = 185.5, 244.4


def nudos(d):
    return sorted([n for n, p in d['N'].items() if abs(abs(p[0]) - 10313) < 2 and abs(p[1] - 250) < 2 and abs(abs(p[2]) - 750) < 2])


def roles(d, n):
    R = {}
    m = {L120: 'L', C80: 'C', P80: 'P', X50: 'X', V80: 'V', S50: 'S'}
    for b in ND.barras_en(d, n):
        if b['set'] in m:
            R[m[b['set']]] = b
    assert set(R) == set('LCPXVS'), (n, sorted(R))
    return R


def _h(u):
    u = np.array([u[0], 0.0, u[2]]); return u / np.linalg.norm(u)


def _perp(a, ex):
    v = a - (a @ ex) * ex; return v / np.linalg.norm(v)


# Chapas en su plano (STEP, mm, origen PT). x: a lo largo de la cara «viga»; y: a lo largo de la cara «columna».
# Filetes de interfaz: tramo del borde de la chapa en contacto con su apoyo (las placas BLT-G y BS-G terminan antes que
# BLT-G2 (y_STEP −775), BLT-G1 (x_STEP −600) y BS-G1 (z_STEP −10 479)).
# «Viga» = interfaz que recibe el momento (D-91): el larguero en BLT-G2 y BLT-G1, como el cordón en el nudo A;
# la placa BS-G en BS-G1 y BS-G2 (Interpretación I-H1).
GP = dict(poli=[(317.0, 232.6), (248.1, 305.0), (185.5, 305.0), (185.5, 70.0), (195.5, 60.0), (317.0, 60.0)],
          eb=60.0, ec=185.5, viga=(195.5, 317.0), columna=(70.0, 200.0), Lov=92.2)
GX = dict(poli=[(287.0, 166.6), (245.6, 223.1), (185.5, 223.1), (185.5, 70.0), (195.5, 60.0), (287.0, 60.0)],
          eb=60.0, ec=185.5, viga=(195.5, 287.0), columna=(70.0, 150.0), Lov=86.0)
GS = dict(poli=[(65.2, 467.3), (124.0, 455.3), (124.0, 244.4), (50.0, 244.4), (40.0, 254.4), (40.0, 467.3)],
          eb=244.4, ec=40.0, viga=(50.0, 110.0), columna=(254.4, 467.3), Lov=55.5)
GV = dict(poli=[(226.5, 368.3), (40.0, 368.3), (40.0, 254.4), (50.0, 244.4), (297.8, 244.4), (297.8, 313.4)],
          eb=244.4, ec=40.0, viga=(50.0, 297.8), columna=(254.4, 368.3), Lov=82.0)
COM = dict(t=12.7, Fy=B.FY_F24, Fu=B.FU_F24, h=H)
CARTELAS = [
    dict(id='GP', rol='P', ejes=lambda R: (R['L']['dir'], Y), viga_n='larguero', col_n='placa BLT-G', lado='b', rigido=0.8, h_col=8.0, **GP, **COM),
    dict(id='GX', rol='X', ejes=lambda R: (R['L']['dir'], _perp(R['X']['dir'], R['L']['dir'])), viga_n='larguero',
         col_n='placa BLT-G', lado='b', **GX, **COM),
    dict(id='GS', rol='S', ejes=lambda R: (_h(R['S']['dir']), Y), viga_n='placa BS-G', col_n='columna', lado='c', **GS, **COM),
    dict(id='GV', rol='V', ejes=lambda R: (_h(R['V']['dir']), Y), viga_n='placa BS-G', col_n='columna', lado='c', **GV, **COM)]
LADO = {c['id']: c['lado'] for c in CARTELAS}
# Se verifican las dos interfaces de cada chapa (también contra las placas G de las bridas, acordado con UA-5/UA-6).
FRONTERA = set()


def f_comp(e, sec):
    return TU.f_comp(e[1], sec)


def fop(ext):
    return max(f_comp(ext['L'], SL), 0.0)


def _long(Rk, Mk, N, B_, t, fo):
    R = abs(Rk) * 1e3
    r = V.placa_long(R, B_, t, B.FY_TUBO, 12.7, N, fo, Fu=B.FU_TUBO)
    r.update(R=R, Rk=Rk, Mk=Mk, N=N, B=B_, t=t, fop=fo, Fy=B.FY_TUBO)
    if Mk:                                 # momento de interfaz en el plano de la chapa: líneas de fluencia, DG 24 t.9-2 (K3-11)
        be, et = 12.7 / B_, N / B_
        Mn = B.FY_TUBO * t ** 2 * N * (1 / (2 * et) + 2 / (1 - be) ** .5 + et / (1 - be)) * r['Qf'] / 1e6
        r.update(Mn=Mn, dcr_R=r['dcr'], dcr=r['dcr'] + abs(Mk) / Mn)
    return r


def _glob(cc, v):
    """Vector del plano de la chapa (x, y, z) a ejes globales de RISA."""
    return v[0] * cc.eje_x + v[1] * np.cross(cc.n_g, cc.eje_x) + v[2] * cc.n_g


def interfaces_tubo(R, inst, ext, cs):
    """Fuerzas que las chapas descargan sobre el larguero ('L') y la columna ('C') por su filete de interfaz:
    [(tubo, F global [kN], M global en el PT [kN·m], resultado del filete)]."""
    out = []
    for c, cc, b in inst:
        v, F, M = ext[c['rol']][1:]
        ac = cc.accion(v, F, M)
        r = cc.interfaz(c['lado'], ac, c['h'], cs)
        if c['lado'] == 'b':
            cen = np.array([(c['viga'][0] + c['viga'][1]) / 2, c['eb'], 0.0])
        else:
            cen = np.array([c['ec'], (c['columna'][0] + c['columna'][1]) / 2, 0.0])
        # r['F'], r['M']: acción de la chapa sobre el apoyo (las dos interfaces suman la acción de la barra: control_equilibrio)
        Fg = _glob(cc, r['F']); Mg = _glob(cc, r['M'])
        pg = _glob(cc, cen) / 1000
        out.append(('L' if c['lado'] == 'b' else 'C', Fg, Mg + np.cross(pg, Fg), r))
    return out


def tope(R, inst, ext, cs):
    """Filete perimetral del larguero contra BLT-G y de la columna contra BS-G (método elástico). Demanda: extremo
    de RISA del tubo (en el PT) más lo que le descargan sus chapas, trasladado al baricentro del filete."""
    carga = {k: [np.array(ext[k][2], float), np.array(ext[k][3], float)] for k in ('L', 'C')}
    for t, Fg, Mg, _ in interfaces_tubo(R, inst, ext, cs):
        carga[t][0] = carga[t][0] + Fg; carga[t][1] = carga[t][1] + Mg
    res = {}
    for k, e in (('L', E_LAR), ('C', E_COL)):
        b = R[k]
        F, M = carga[k]
        u = b['dir']
        M_c = M - np.cross(e / 1000 * u, F)                  # momento respecto del baricentro del filete
        r = TU.perimetral((b, ext[k][1], F, M_c), cs, 0.0)
        r.update(F=F, M=M_c, e=e, B=B.PERFIL[B.SHAPE[b['set']]][0])
        res[k] = r
    return res


def caras(res, ext, fo, cs=None):
    d, lc, n = ext['__ctx']
    R, inst = TP.instancias(TIPO, d, n)
    out = []
    fb = res['GP.filete_viga']; out.append(('LAR_sup_GP', _long(fb['F'][1], fb['M'][2], GP['viga'][1] - GP['viga'][0], 120, T_LAR, fo)))
    fb = res['GX.filete_viga']; out.append(('LAR_lat_GX', _long(fb['F'][1], fb['M'][2], GX['viga'][1] - GX['viga'][0], 120, T_LAR, fo)))
    fcol = max(f_comp(ext['C'], SCO), 0.0)
    fc = res['GS.filete_col']; out.append(('COL_GS', _long(fc['F'][0], 0.0, GS['columna'][1] - GS['columna'][0], 80, T_COL, fcol)))
    fc = res['GV.filete_col']; out.append(('COL_GV', _long(fc['F'][0], 0.0, GV['columna'][1] - GV['columna'][0], 80, T_COL, fcol)))
    # Punzonado (corte) de la pared a los dos lados de la chapa con la fuerza normal real por unidad de largo de chapa
    # (dos filetes: 2·q⊥ máx.):
    # DG 24 ec. 7-1 escrita con la demanda (la chapa de 12,7 no cumple tp ≤ Fu·t/Fyp). Interpretación I-H2.
    for cid, rr, t_, nom in (('PGP', res['GP.filete_viga'], T_LAR, 'larguero'), ('PGX', res['GX.filete_viga'], T_LAR, 'larguero'),
                             ('PGS', res['GS.filete_col'], T_COL, 'columna'), ('PGV', res['GV.filete_col'], T_COL, 'columna')):
        cap = 0.75 * 0.6 * B.FU_TUBO * 2 * t_
        out.append((cid + '.punz', dict(dcr=2 * rr['qs'] / cap, q=2 * rr['qs'], phiRn=cap, t=t_, Fu=B.FU_TUBO, tp_max=B.FU_TUBO * t_ / B.FY_F24, tubo=nom)))
    tp = tope(R, inst, ext, cs)
    out.append(('LAR.filete_tope', tp['L'])); out.append(('COL.filete_tope', tp['C']))
    return out


H_PROP = (8, 10)                            # catetos de propuesta para el filete BLT-G2–larguero (D-108)
DETALLES = {'fts': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO), 'ftl': dict(tipo='corte', iso='t.24'),
            'fvs': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO), 'fvl': dict(tipo='corte', iso='t.24'),
            'fcs': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO), 'fcl': dict(tipo='corte', iso='t.24'),
            'fps': dict(tipo='normal', grupo='K4', det=448, Fy=B.FY_TUBO), 'fpl': dict(tipo='corte', iso='t.24'),
            'tr': dict(tipo='normal', grupo='K4', det=443, Fy=B.FY_TUBO), 'gw': dict(tipo='normal', grupo='K3', det=345, Fy=B.FY_F24),
            'rtub': dict(tipo='normal', grupo='K4', det=442, Fy=B.FY_TUBO),
            **{f'P{hp}fvs': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO) for hp in (8, 10)}}


def caras_tubo(f, s):
    """Tensión normal en el eje de las cuatro caras de un tubo [MPa], tracción +; f = (N, Vy, Vz, T, My, Mz), N > 0 compresión.
    Se toman las cuatro caras (las dos caras de cada plano de flexión), sin elegir signo."""
    ax = -f[0] * 1e3 / s['A']
    return [ax + g * f[5] * 1e6 / s['Sz'] for g in (1, -1)] + [ax + g * f[4] * 1e6 / s['Sy'] for g in (1, -1)]


def magnitudes(d, lc, n, R, inst, ext):
    a = 0.707 * H
    for c, cc, b in inst:
        v, Fg, Mg = ext[c['rol']][1:]
        ac = cc.accion(v, Fg, Mg)
        sg = -np.sign(ac['N']) or 1.0                    # tracción +
        for k_, r_ in (('ft', cc.filetes_tubo(ac, H, 'I')), ('fv', cc.interfaz('b', ac, H, 'I')), ('fc', cc.interfaz('c', ac, H, 'I'))):
            yield k_ + 's@' + c['id'], sg * r_['qs'] / a     # σ⊥ (ISO 5049-1 §7.3: t.21 con su caso de t.18)
            yield k_ + 'l@' + c['id'], sg * r_['ql'] / a     # τ∥ (t.24)
            if k_ == 'fv' and c['id'] == 'GP':                # propuesta D-108: aumento de garganta del filete chapa–larguero
                for hp in H_PROP:
                    yield f'P{hp}fvs@GP', sg * r_['qs'] / (0.707 * hp)
        yield 'tr@' + c['id'], -ac['N'] * 1e3 / cc.rotura_tubo(-1.0)['An']
        yield 'gw@' + c['id'], (-np.sign(ac['N']) or 1.0) * (abs(ac['N']) * 1e3 / (cc.W['b'] * cc.t) + abs(ac['Mip']) * 1e6 / (cc.t * cc.W['b'] ** 2 / 6) + abs(ac['Mop']) * 1e6 / (cc.W['b'] * cc.t ** 2 / 6))   # chapa en el extremo de la barra, sección de Whitmore (345)
    tp = tope(R, inst, ext, 'I')
    for k in ('L', 'C'):
        sg = -np.sign(tp[k]['F'] @ R[k]['dir']) or 1.0     # fuerza sobre la placa hacia afuera del tubo = tracción
        yield 'fps@' + k, sg * tp[k]['qs'] / a
        yield 'fpl@' + k, sg * tp[k]['ql'] / a
    ix = d['LC'].index(lc)
    for k, s in (('L', SL), ('C', SCO)):
        b = R[k]
        for e in ((0,) if b['e'] == 'I' else (4,)):   # estación del nudo (D-110)
            for q, sig in enumerate(caras_tubo(d['S'][b['m']][ix, e], s)):
                yield f'rtub@{k}e{e}q{q}', sig


TIPO = dict(id='H', recibe={'columna': dict(t=B.K_T * 6.35, Fu=B.FU_TUBO), 'placa BLT-G': dict(t=12.7, Fu=B.FU_F24), 'placa BS-G': dict(t=12.7, Fu=B.FU_F24)}, roles=roles, cartelas=CARTELAS, caras=caras, k5=[], fop=fop, fatiga=magnitudes, detalles=DETALLES)

# Las interfaces con las placas G de las bridas son frontera: se sacan de la verificación y se guarda su peor demanda.
_eval0 = TP.eval_nudo
FRONT = {}


def _eval(T, d, lc, n, cs):
    res = _eval0(T, d, lc, n, cs)
    for k in FRONTERA:
        r = res.pop(k)
        if k.endswith('filete_col') or k.endswith('filete_viga'):
            if r['q'] > FRONT.get(k, dict(q=-1))['q']:
                FRONT[k] = dict(q=r['q'], F=r['F'], M=r['M'], L=r['L'], nudo=n, lc=lc, caso=cs)
    return res


TP.eval_nudo = _eval


def control_equilibrio(C, ns):
    """La suma de las acciones de la chapa sobre sus dos apoyos debe igualar la acción de la barra sobre el nudo."""
    p = risa.POS[3]; d = C.roz[p]; err = 0.0
    for lc in (8, 30, 60):
        for n in ns:
            R, inst = TP.instancias(TIPO, d, n)
            ext = {k: (b, *ND.extremo(d, lc, b)) for k, b in R.items()}
            for c, cc, b in inst:
                v, F, M = ext[c['rol']][1:]
                ac = cc.accion(v, F, M)
                tot = sum(_glob(cc, cc.interfaz(s, ac, H, 'I')['F']) for s in 'bc')
                err = max(err, np.linalg.norm(tot - F) / max(np.linalg.norm(F), 1e-6))
    return err


def main():
    C = ND.Corridas()
    d0 = C.roz[risa.POS[0]]
    ns = nudos(d0)
    print('nudos H:', ns)
    print('equilibrio de chapas (error relativo máx.):', round(control_equilibrio(C, ns), 4))
    est, est35 = TP.estatica(TIPO, C, ns)
    cic, fat, fat35 = TP.fatiga(TIPO, C, ns)
    TP.guardar(AQUI / 'datos.json', nudos=ns, estatica=est, estatica35=est35, fatiga=fat, fatiga35=fat35, ciclos=cic,
               geo=TP.geometria(TIPO, d0, ns[0]), frontera=FRONT)
    for k, r in sorted(est.items(), key=lambda kv: -kv[1]['dcr']):
        print(f"{k:22s} {r['dcr']:.3f} (sin 40 kN {est35[k]['dcr']:.3f}) {r['nudo']} {r['pos'][:14]} LC{r['lc']} {r['caso']}")
    fam = {}
    for k, r in fat.items():
        f = k.split('@')[0] + '@' + k.split('@')[1][:2]
        if r['dcr'] > fam.get(f, (0,))[0]:
            fam[f] = (r['dcr'], k, r['smax'], r['sotro'], r['kappa'], r['cap'])
    for f, r in sorted(fam.items(), key=lambda kv: -kv[1][0]):
        print(f"FAT {f:10s} {r[0]:.3f} {r[1]} smax {r[2]:.1f} otro {r[3]:.1f} k {r[4]:.2f} cap {r[5]:.1f}")
    for k, r in FRONT.items():
        print('FRONTERA', k, round(r['q']), 'N/mm', r['nudo'], 'LC', r['lc'])


if __name__ == '__main__':
    main()
