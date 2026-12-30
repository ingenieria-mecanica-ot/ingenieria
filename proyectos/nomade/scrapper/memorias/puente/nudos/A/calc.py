"""Nudo tipo A del puente: nudo inferior de cordón 120×120 con columna 50, dos diagonales Pratt 80 sobre
cartelas G8, transversal 80 y tres cruces 50 (vertical sobre G3, horizontales sobre G5).

Geometría: STEP del CAD (cad/10.03 - Scrapper.STEP, nudo en (−750, −975, −8319) del STEP), contornos de chapa
en el plano de cada chapa, origen en el punto de trabajo (lib/step_chapas.py).
Demanda: RISA V19_Roz (estática) y V19_V2 caso I ÷ 1,5 (fatiga), los 16 nudos A, todas las combinaciones.
"""
import sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
import base as B
import nudo as ND
import tipo as TP
import risa

X = np.array([1., 0, 0]); Y = np.array([0, 1., 0]); Z = np.array([0, 0, 1.])
L120, C50, P80, T80, X50 = '1_Larguero C120', '1_Columna C50', '1_Pratt C80', '1_Transversal Puente C80', '1_Cruces C50'
FIRMA = [C50, L120, L120, P80, P80, T80, X50, X50, X50]
T_CORD = B.K_T * 6.35; T_COL = B.K_T * 4.75; T_TI = B.K_T * 6.35
H = 6.0                                                  # cateto de todos los filetes (D-102, filete único)


def roles(d, n):
    R = {}
    for b in ND.barras_en(d, n):
        s, u = b['set'], b['dir']
        sg = '+' if u[0] > 0 else '-'
        if s == L120: R['L' + sg] = b
        elif s == C50: R['C'] = b
        elif s == T80: R['T'] = b
        elif s == P80: R['P' + sg] = b
        elif s == X50: R['XV' if abs(u[1]) > 0.3 else 'X' + sg] = b
    assert set(R) == {'L+', 'L-', 'C', 'T', 'P+', 'P-', 'XV', 'X+', 'X-'}, (n, sorted(R))
    return R


G8 = dict(poli=[(35, 60), (211.3, 60), (211.3, 132), (142.4, 204.5), (25, 204.5), (25, 70)], eb=60, ec=25,
          viga=(35, 211.3), columna=(70, 204.5), Lov=79.7)
G3 = dict(poli=[(68, 40), (68, 50.4), (50.4, 68), (25, 68), (25, 137.9), (71.4, 137.9), (115, 104.4), (115, 40)],
          eb=40, ec=25, viga=(68, 115), columna=(68, 137.9), Lov=57.9)
G5 = dict(poli=[(40, 70), (40, 150), (150, 150), (190.2, 95), (190.2, 60), (50, 60)], eb=60, ec=40,
          viga=(50, 190.2), columna=(70, 150), Lov=53.6)
COM = dict(t=6.35, Fy=B.FY_F24, Fu=B.FU_F24, h=H)


def _sx(s):
    return X if s == '+' else -X


CARTELAS = [dict(id='G8' + s, rol='P' + s, ejes=lambda R, s=s: (_sx(s), Y), viga_n='cordón', col_n='columna', **G8, **COM)
            for s in '+-'] + \
           [dict(id='G3', rol='XV', ejes=lambda R: (R['T']['dir'], Y), viga_n='transversal', col_n='columna', **G3, **COM)] + \
           [dict(id='G5' + s, rol='X' + s, ejes=lambda R, s=s: (_sx(s), R['T']['dir']), viga_n='cordón',
                 col_n='transversal', **G5, **COM) for s in '+-']


def f_comp(e, sec):
    """Tensión de compresión máxima del extremo (MPa, > 0 compresión) para Qf y kp."""
    v = e[1]
    return v[0] * 1e3 / sec['A'] + abs(v[4]) * 1e6 / sec['Sy'] + abs(v[5]) * 1e6 / sec['Sz']


SC = B.SEC['120X120X6.35']; SCOL = B.SEC['50X50X4.75']; ST = B.SEC['80X80X6.35']


def esquinas(f, s):
    """Tensión normal en el eje de las caras soldadas del cordón [MPa], tracción +; f = (N, Vy, Vz, T, My, Mz), N > 0 compresión.
    Cara superior (G8 y columna): Mz > 0 tracciona la fibra +y (convención de RISA deducida del peso propio del larguero,
    M1 + M5 - 2·M3 = +w·L²/4 en M406, LC 8). Caras laterales (G5 a ambos lados): los dos signos de My. La cara inferior no tiene soldaduras."""
    ax = -f[0] * 1e3 / s['A']
    return [ax + f[5] * 1e6 / s['Sz']] + [ax + sg * f[4] * 1e6 / s['Sy'] for sg in (1, -1)]


def fop(ext):
    return max(f_comp(ext['L+'], SC), f_comp(ext['L-'], SC), 0.0)


def _long(Rk, Mk, N, B_, t, fo, t1=6.35):
    import verif as V
    R = abs(Rk) * 1e3                     # fuerza normal a la cara (DG 24 t.7-2: chapa longitudinal bajo carga axial)
    r = V.placa_long(R, B_, t, B.FY_TUBO, t1, N, fo, Fu=B.FU_TUBO, Mk=Mk)
    r.update(R=R, Rk=Rk, Mk=Mk, N=N, B=B_, t=t, fop=fo, Fy=B.FY_TUBO)
    return r


def caras(res, ext, fo, cs=None):
    out = []
    for s in '+-':                                     # cara superior del cordón bajo cada G8 (UFM: Vb y Mb, D-91)
        fb = res['G8' + s + '.filete_viga']
        out.append(('cordon_sup_G8' + s, _long(fb['F'][1], fb['M'][2], 176.3, 120, T_CORD, fo)))
    for s in '+-':
        fb = res['G5' + s + '.filete_viga']
        out.append(('cordon_lat_G5' + s, _long(fb['F'][1], fb['M'][2], 140.2, 120, T_CORD, fo)))
        fc = res['G5' + s + '.filete_col']
        out.append(('TI_lat_G5' + s, _long(fc['F'][0], 0.0, 80.0, 80, T_TI, max(f_comp(ext['T'], ST), 0))))
        fc = res['G8' + s + '.filete_col']
        out.append(('col_G8' + s, _long(fc['F'][0], 0.0, 134.5, 50, T_COL, max(f_comp(ext['C'], SCOL), 0))))
    fb = res['G3.filete_viga']
    out.append(('TI_sup_G3', _long(fb['F'][1], fb['M'][2], 47.0, 80, T_TI, max(f_comp(ext['T'], ST), 0))))
    fc = res['G3.filete_col']
    out.append(('col_G3', _long(fc['F'][0], 0.0, 69.9, 50, T_COL, max(f_comp(ext['C'], SCOL), 0))))
    return out


K5 = [dict(id='TI', rol='T', B=120, t=T_CORD, Fy=B.FY_TUBO, Bb=80, tb=T_TI, Fyb=B.FY_TUBO, th=90, h=H, off=60,
           eje_ip=lambda R: Y, eje_op=lambda R: X),
      dict(id='COL', rol='C', B=120, t=T_CORD, Fy=B.FY_TUBO, Bb=50, tb=T_COL, Fyb=B.FY_TUBO, th=90, h=H, off=60,
           eje_ip=lambda R: Z, eje_op=lambda R: X)]

DETALLES = {'fts': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO), 'fvs': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO),
            'fcs': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO), 'fk5s': dict(tipo='normal', grupo='K4', det=448, Fy=B.FY_TUBO),
            'ftl': dict(tipo='corte', iso='t.24'), 'fvl': dict(tipo='corte', iso='t.24'), 'fcl': dict(tipo='corte', iso='t.24'),
            'tr': dict(tipo='normal', grupo='K4', det=443, Fy=B.FY_TUBO), 'gw': dict(tipo='normal', grupo='K3', det=345, Fy=B.FY_F24),
            'rcord': dict(tipo='normal', grupo='K4', det=442, Fy=B.FY_TUBO)}


def magnitudes(d, lc, n, R, inst, ext):
    import verif as V
    for c, cc, b in inst:
        v, Fg, Mg = ext[c['rol']][1:]
        ac = cc.accion(v, Fg, Mg)
        sg = -np.sign(ac['N']) or 1.0                 # tracción +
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
    for s in '+-':
        b = R['L' + s]
        est = (0,) if b['e'] == 'I' else (4,)   # estación del nudo (D-110)
        for e in est:
            sig = esquinas(d['S'][b['m']][ix, e], SC)
            for q in range(3):
                yield f'rcord@L{s}e{e}q{q}', sig[q]


TIPO = dict(id='A', roles=roles, cartelas=CARTELAS, caras=caras, k5=K5, fop=fop, fatiga=magnitudes, detalles=DETALLES)


def main():
    C = ND.Corridas()
    d0 = C.roz[risa.POS[0]]
    nudos = ND.nudos_por_firma(d0, 250, FIRMA)
    print('nudos A:', len(nudos), nudos)
    est, est35 = TP.estatica(TIPO, C, nudos)
    cic, fat, fat35 = TP.fatiga(TIPO, C, nudos)
    TP.guardar(AQUI / 'datos.json', nudos=nudos, estatica=est, estatica35=est35, fatiga=fat, fatiga35=fat35, ciclos=cic,
               geo=TP.geometria(TIPO, C.roz[risa.POS[0]], nudos[0]))
    for k, r in sorted(est.items(), key=lambda kv: -kv[1]['dcr']):
        print(f"{k:24s} {r['dcr']:.3f} {r['nudo']} {r['pos'][:12]} LC{r['lc']} {r['caso']}")
    # fatiga: peor por familia
    fam = {}
    for k, r in fat.items():
        f = k.split('@')[0] + '@' + k.split('@')[1][:3]
        if r['dcr'] > fam.get(f, (0, ''))[0]:
            fam[f] = (r['dcr'], k, r['smax'], r['sotro'], r['kappa'], r['cap'])
    for f, r in sorted(fam.items(), key=lambda kv: -kv[1][0]):
        print(f"FAT {f:14s} {r[0]:.3f} {r[1]} smax {r[2]:.1f} otro {r[3]:.1f} k {r[4]:.2f} cap {r[5]:.1f}")


if __name__ == '__main__':
    main()
