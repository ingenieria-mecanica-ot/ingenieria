"""Nudo tipo J2 del puente (NS-10, abajo): nudo del cordón inferior 120×120 junto a la unión central (x = ±63 en el
modelo), con la columna 80 de la llave, una diagonal Pratt 80 sobre la chapa G9, la transversal 80 sobre la cara
lateral del cordón, la cruz vertical sobre G2 y la cruz de piso 50 sobre G5. La junta abulonada del cordón (HI/EI)
es de otra memoria.

Geometría: STEP del CAD (cad/10.03 - Scrapper.STEP, 7 dic 2026), nudo en (±750, −975, ±119) del STEP. El cordón de
cada mitad empieza en z = ±79 del STEP: la columna y la transversal quedan en su extremo (AISC 360-22 K1.4).
Demanda: RISA V19_Roz (estática) y V19_V2 caso I ÷ 1,5 (fatiga), los 4 nudos J2, todas las combinaciones.
Roles, rótulos de nudos y cruz vertical 50×50 (interpretación I-J1): de ../J1/calc.py.
"""
import sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
sys.path.insert(0, str(AQUI.parent / 'J1'))
import base as B
import nudo as ND
import tipo as TP
import verif as V
import risa
from calc import roles, nudos_J, POS_N, X, Y, Z            # noqa: E402  (J1: mismo criterio de roles)

T_CORD = B.K_T * 6.35; T_C80 = B.K_T * 6.35; T_TI = B.K_T * 6.35
H = 6.0
Y_NUDO = 250.0
K_FIN = 0.5             # AISC 360-22 K1.4: conexión a menos de l_end de un extremo no reforzado del cordón


def l_end(beta, Bc=120.0):
    """AISC 360-22 K1-7 (β ≤ 0,85): distancia mínima al extremo del cordón."""
    return Bc * (1 - beta) ** .5


G9 = dict(poli=[(50, 60), (211.3, 60), (211.3, 132), (142.4, 204.5), (40, 204.5), (40, 70)], eb=60, ec=40,
          viga=(50, 211.3), columna=(70, 204.5), Lov=79.6)
G2 = dict(poli=[(68, 40), (130, 40), (130, 123.9), (86.4, 157.4), (40, 157.4), (40, 68), (50.4, 68), (68, 50.4)],
          eb=40, ec=40, viga=(68, 130), columna=(68, 157.4), Lov=63.5)
G5 = dict(poli=[(40, 70), (40, 150), (150, 150), (190.2, 95), (190.2, 60), (50, 60)], eb=60, ec=40,
          viga=(50, 190.2), columna=(70, 150), Lov=53.6)
COM = dict(t=6.35, Fy=B.FY_F24, Fu=B.FU_F24, h=H)


def _sx(b):
    return X if b['dir'][0] > 0 else -X


CARTELAS = [dict(id='G9', rol='P', ejes=lambda R: (_sx(R['P']), Y), viga_n='cordón', col_n='columna', **G9, **COM),
            dict(id='G2', rol='XV', ejes=lambda R: (R['T']['dir'], Y), viga_n='transversal', col_n='columna', **G2, **COM),
            dict(id='G5', rol='X', ejes=lambda R: (_sx(R['X']), R['T']['dir']), viga_n='cordón', col_n='transversal', **G5, **COM)]

SC = B.SEC['120X120X6.35']; SC80 = B.SEC['80X80X6.35']; ST = B.SEC['80X80X6.35']


def f_comp(e, sec):
    v = e[1]
    return v[0] * 1e3 / sec['A'] + abs(v[4]) * 1e6 / sec['Sy'] + abs(v[5]) * 1e6 / sec['Sz']


def fop(ext):
    return max(f_comp(ext['Lo'], SC), f_comp(ext['Li'], SC), 0.0)


def _fin(r, le, beta):
    """Reducción de K1.4 sobre el DCR de una pared del cordón: se guarda el DCR sin reducir para la memoria."""
    lr = l_end(beta)
    r.update(dcr0=r['dcr'], lend=le, lreq=lr, kfin=K_FIN if le < lr else 1.0)
    r['dcr'] = r['dcr0'] / r['kfin']
    return r


def _long(Rk, Mk, N, B_, t, fo, t1=6.35):
    R = abs(Rk) * 1e3                     # fuerza normal a la cara (DG 24 t.7-2: chapa longitudinal bajo carga axial)
    r = V.placa_long(R, B_, t, B.FY_TUBO, t1, N, fo, Fu=B.FU_TUBO, Mk=Mk)
    r.update(R=R, Rk=Rk, Mk=Mk, N=N, B=B_, t=t, fop=fo, Fy=B.FY_TUBO)
    return r


def _pared(k, ext, R, fo):
    """Pared del cordón bajo una barra soldada (igual que lib/tipo.py) con la reducción de K1.4."""
    b, v, F, M = ext[k['rol']]
    P = v[0] * 1000
    Mf = M - np.cross(k['off'] / 1000 * b['dir'], F)
    Mip = (Mf @ k['eje_ip'](R)) * 1e6; Mop = (Mf @ k['eje_op'](R)) * 1e6
    p = V.pared_T(P, Mip, Mop, k['B'], k['t'], k['Fy'], k['Bb'], k['Bb'], k['tb'], k['Fyb'], k['th'], fo)
    p.update(P=P, Mip=Mip, Mop=Mop, fop=fo)
    return _fin(p, k['lend'], k['Bb'] / k['B'])


def caras(res, ext, fo, cs):
    out = []
    R = {k: v[0] for k, v in ext.items() if k != '__ctx'}
    fb = res['G9.filete_viga']                       # G9 empieza a 80 mm del extremo del cordón (z 159 − 79 del STEP)
    out.append(('cordon_sup_G9', _fin(_long(fb['F'][1], fb['M'][2], 161.3, 120, T_CORD, fo), 80.0, 6.35 / 120)))
    fb = res['G5.filete_viga']
    out.append(('cordon_lat_G5', _fin(_long(fb['F'][1], fb['M'][2], 140.2, 120, T_CORD, fo), 80.0, 6.35 / 120)))
    fc = res['G5.filete_col']
    out.append(('TI_lat_G5', _long(fc['F'][0], 0.0, 80.0, 80, T_TI, max(f_comp(ext['T'], ST), 0))))
    fc = res['G9.filete_col']
    out.append(('col_G9', _long(fc['F'][0], 0.0, 134.5, 80, T_C80, max(f_comp(ext['C'], SC80), 0))))
    fb = res['G2.filete_viga']
    out.append(('TI_sup_G2', _long(fb['F'][1], fb['M'][2], 62.0, 80, T_TI, max(f_comp(ext['T'], ST), 0))))
    fc = res['G2.filete_col']
    out.append(('col_G2', _long(fc['F'][0], 0.0, 89.4, 80, T_C80, max(f_comp(ext['C'], SC80), 0))))
    for k in K5:
        out.append((k['id'] + '.pared', _pared(k, ext, R, fo)))
    return out


# columna y transversal en el extremo del cordón (l_end = 0); la pared se calcula en caras() con la reducción de K1.4
K5 = [dict(id='TI', rol='T', B=120, t=T_CORD, Fy=B.FY_TUBO, Bb=80, tb=T_TI, Fyb=B.FY_TUBO, th=90, h=H, off=60, lend=0.0,
           pared=False, eje_ip=lambda R: Y, eje_op=lambda R: X),
      dict(id='COL', rol='C', B=120, t=T_CORD, Fy=B.FY_TUBO, Bb=80, tb=T_C80, Fyb=B.FY_TUBO, th=90, h=H, off=60, lend=0.0,
           pared=False, eje_ip=lambda R: Z, eje_op=lambda R: X)]


def esquinas(f, s):
    """Tensión normal en el eje de las caras soldadas del cordón [MPa], tracción +; f = (N, Vy, Vz, T, My, Mz), N > 0 compresión.
    Cara superior (G9 y columna): Mz > 0 tracciona la fibra +y (convención de la memoria del nudo A). Caras laterales
    (G5 y transversal): los dos signos de My."""
    ax = -f[0] * 1e3 / s['A']
    return [ax + f[5] * 1e6 / s['Sz']] + [ax + sg * f[4] * 1e6 / s['Sy'] for sg in (1, -1)]


DETALLES = {'fts': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO), 'fvs': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO),
            'fcs': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO), 'fk5s': dict(tipo='normal', grupo='K4', det=448, Fy=B.FY_TUBO),
            'ftl': dict(tipo='corte'), 'fvl': dict(tipo='corte'), 'fcl': dict(tipo='corte'), 'fk5l': dict(tipo='corte'),
            'tr': dict(tipo='normal', grupo='K4', det=443, Fy=B.FY_TUBO), 'gw': dict(tipo='normal', grupo='K3', det=345, Fy=B.FY_F24),
            'rcord': dict(tipo='normal', grupo='K4', det=442, Fy=B.FY_TUBO)}


def magnitudes(d, lc, n, R, inst, ext):
    for c, cc, b in inst:
        v, Fg, Mg = ext[c['rol']][1:]
        ac = cc.accion(v, Fg, Mg)
        sg = -np.sign(ac['N']) or 1.0
        a = 0.707 * H
        for k_, r_ in (('ft', cc.filetes_tubo(ac, H, 'I')), ('fv', cc.interfaz('b', ac, H, 'I')), ('fc', cc.interfaz('c', ac, H, 'I'))):
            yield k_ + 's@' + c['id'], sg * r_['qs'] / a        # σ⊥ (ISO 5049-1 §7.3: t.21 con su caso de t.18)
            yield k_ + 'l@' + c['id'], sg * r_['ql'] / a        # τ∥ (t.24)
        yield 'tr@' + c['id'], -ac['N'] * 1e3 / cc.rotura_tubo(-1.0)['An']
        yield 'gw@' + c['id'], (-np.sign(ac['N']) or 1.0) * (abs(ac['N']) * 1e3 / (cc.W['b'] * cc.t) + abs(ac['Mip']) * 1e6 / (cc.t * cc.W['b'] ** 2 / 6) + abs(ac['Mop']) * 1e6 / (cc.W['b'] * cc.t ** 2 / 6))   # chapa en el extremo de la barra, sección de Whitmore (345)
    for k in K5:
        bb, v, Fg, Mg = ext[k['rol']]
        Mf = Mg - np.cross(k['off'] / 1000 * bb['dir'], Fg)
        Be = V.k1_Be(k['B'], k['t'], k['Fy'], k['Bb'], k['tb'], k['Fyb'])
        w = V.k5(1.0, 1.0, 1.0, k['Bb'], k['Bb'], k['th'], k['h'], Be)
        fw = abs(v[0]) * 1e3 / (w['tw'] * w['le']) + abs(Mf @ k['eje_ip'](R)) * 1e6 / w['Sip'] + abs(Mf @ k['eje_op'](R)) * 1e6 / w['Sop']
        yield 'fk5s@' + k['id'], (-np.sign(v[0]) or 1.0) * fw
    ix = d['LC'].index(lc)
    for s in ('Lo', 'Li'):
        b = R[s]
        for e in ((0,) if b['e'] == 'I' else (4,)):   # estación del nudo (D-110)
            sig = esquinas(d['S'][b['m']][ix, e], SC)
            for q in range(3):
                yield f'rcord@{s}e{e}q{q}', sig[q]


TIPO = dict(id='J2', roles=roles, cartelas=CARTELAS, caras=caras, k5=K5, fop=fop, fatiga=magnitudes, detalles=DETALLES)


def main():
    C = ND.Corridas()
    d0 = C.roz['CENTRADO']
    nudos = nudos_J(d0, Y_NUDO)
    POS_N.update({n: d0['N'][n] for n in nudos})
    print('nudos J2:', len(nudos), nudos)
    est, est35 = TP.estatica(TIPO, C, nudos)
    cic, fat, fat35 = TP.fatiga(TIPO, C, nudos)
    TP.guardar(AQUI / 'datos.json', nudos=nudos, estatica=est, estatica35=est35, fatiga=fat, fatiga35=fat35, ciclos=cic,
               geo=TP.geometria(TIPO, C.roz['CENTRADO'], nudos[0]))
    for k, r in sorted(est.items(), key=lambda kv: -kv[1]['dcr']):
        print(f"{k:22s} {r['dcr']:.3f} {est35[k]['dcr']:.3f} {r['nudo']} {r['pos'][:12]} LC{r['lc']} {r['caso']}")
    for k, r in sorted(fat.items(), key=lambda kv: -kv[1]['dcr'])[:12]:
        print(f"FAT {k:16s} {r['dcr']:.3f} {fat35[k]['dcr']:.3f} smax {r['smax']:.1f} k {r['kappa']:.2f} cap {r['cap']:.1f}")


if __name__ == '__main__':
    main()
