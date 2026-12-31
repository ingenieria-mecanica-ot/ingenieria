"""Nudo tipo J1 del puente (NS-10, arriba): nudo del riel HEB 120 junto a la unión central (x = ±63 en el modelo),
con la columna 80 de la llave, una diagonal Pratt 80 sobre la chapa G9 bajo el ala inferior, la transversal 80 sobre
R-ALA, la cruz vertical sobre G1 y la cruz de techo 50 sobre G5. La llave abulonada (HS/ES) y el empalme del riel (BPJ)
son de otras memorias.

Geometría: STEP del CAD (cad/10.03 - Scrapper.STEP, 7 dic 2026), nudo en (±750, 975, ±119) del STEP; contornos de chapa
de lib/step_chapas.json en el plano de cada chapa, origen en el punto de trabajo (cruce de ejes del STEP).
Demanda: RISA V19_Roz (estática) y V19_V2 caso I ÷ 1,5 (fatiga), los 4 nudos J1, todas las combinaciones.
"""
import sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
import base as B
import nudo as ND
import tipo as TP
import verif as V
import risa

X = np.array([1., 0, 0]); Y = np.array([0, 1., 0]); Z = np.array([0, 0, 1.])
HEB, P80, X50, XV80 = '1_Larguero HEB120', '1_Pratt C80', '1_Cruces C50', '1_Cruces Verticales C80'
# La cruz vertical del pórtico central es 50×50×4,8 en el CAD (piezas CVCUP y CVL-UP) y 80×80 en el modelo estructural:
# la unión se verifica con el tubo real 50×50 y los esfuerzos del modelo tal cual (interpretación I-J1).
B.SHAPE = dict(B.SHAPE, **{XV80: '50X50X4.75'})
T_C80 = B.K_T * 6.35; T_TI = B.K_T * 6.35; T_RALA = 6.35
H = 6.0
# HEB 120 (perfil europeo): d = 120, tf = 11, tw = 6,5, r = 12 -> k = tf + r = 23
D_HEB, TF, TW, K_HEB = 120.0, 11.0, 6.5, 23.0
Y_NUDO = 2200.0


def nudos_J(d, y):
    return sorted([n for n, p in d['N'].items() if abs(p[1] - y) < 2 and abs(abs(p[0]) - 63) < 2 and abs(abs(p[2]) - 750) < 2],
                  key=lambda n: (d['N'][n][2], d['N'][n][0]))


POS_N = {}      # rótulo del nudo (numeración de la corrida CENTRADO) -> coordenadas; otras corridas numeran distinto


def nudo_en(d, n):
    p = POS_N[n]
    return next(m for m, q in d['N'].items() if np.allclose(q, p, atol=1.0))


def roles(d, n):
    """Roles por dirección: en x = +63 el modelo rotula la transversal y la cruz vertical con grupos de otras barras
    (M632 «Columas», M633 «Transversal»); las barras de alma llevan su grupo real para D-107 y para el tubo de la chapa."""
    R = {}
    for b in ND.barras_en(d, nudo_en(d, n)):
        s, u = b['set'], b['dir']
        if s.startswith('RIGID'): continue                  # vínculo rígido de la rueda del carro (posiciones sobre el nudo)
        if s in (HEB, '1_Larguero C120'): R['Li' if b['L'] < 100 else 'Lo'] = b
        elif abs(u[1]) > 0.99: R['C'] = b
        elif abs(u[2]) > 0.99: R['T'] = b
        elif abs(u[0]) < 0.01: R['XV'] = dict(b, set=XV80)  # cruz vertical: plano transversal
        elif abs(u[2]) < 0.01: R['P'] = dict(b, set=P80)    # diagonal Pratt: plano del reticulado
        elif abs(u[1]) < 0.01: R['X'] = dict(b, set=X50)    # cruz de techo o de piso: plano horizontal
    assert set(R) == {'Li', 'Lo', 'C', 'T', 'XV', 'P', 'X'}, (n, sorted(R))
    return R


# contornos del STEP en el plano de cada chapa (mm): x a lo largo de la «viga», y a lo largo de la «columna»
G9 = dict(poli=[(50, 60), (211.3, 60), (211.3, 132), (142.4, 204.5), (40, 204.5), (40, 70)], eb=60, ec=40,
          viga=(50, 211.3), columna=(70, 204.5), Lov=79.6)
G1 = dict(poli=[(74.4, 40), (124.3, 40), (124.3, 116.5), (80.7, 150), (40, 150), (40, 68), (64.3, 68), (74.4, 58)],
          eb=40, ec=40, viga=(74.4, 124.3), columna=(68, 150), Lov=49.5)
G5 = dict(poli=[(40, 76.3), (40, 156.3), (150, 156.3), (190.2, 101.3), (190.2, 66.3), (50, 66.3)], eb=66.3, ec=40,
          viga=(50, 190.2), columna=(76.3, 156.3), Lov=63.3)
COM = dict(t=6.35, Fy=B.FY_F24, Fu=B.FU_F24, h=H)


def _sx(b):
    return X if b['dir'][0] > 0 else -X


CARTELAS = [dict(id='G9', rol='P', ejes=lambda R: (_sx(R['P']), -Y), viga_n='riel', col_n='columna', **G9, **COM),
            dict(id='G1', rol='XV', ejes=lambda R: (R['T']['dir'], -Y), viga_n='transversal', col_n='columna', **G1, **COM),
            dict(id='G5', rol='X', ejes=lambda R: (_sx(R['X']), R['T']['dir']), viga_n='riel', col_n='transversal', **G5, **COM)]

SH = B.SEC['HEB120']; SC80 = B.SEC['80X80X6.35']; ST = B.SEC['80X80X6.35']


def f_comp(e, sec):
    v = e[1]
    return v[0] * 1e3 / sec['A'] + abs(v[4]) * 1e6 / sec['Sy'] + abs(v[5]) * 1e6 / sec['Sz']


def fop(ext):
    return max(f_comp(ext['Lo'], SH), f_comp(ext['Li'], SH), 0.0)


def _long(Rk, Mk, N, B_, t, Fy, fo, t1=6.35):
    R = abs(Rk) * 1e3                     # fuerza normal a la cara (DG 24 t.7-2: chapa longitudinal bajo carga axial)
    r = V.placa_long(R, B_, t, Fy, t1, N, fo, Fu=(B.FU_F24 if Fy > 230 else B.FU_TUBO), Mk=Mk)
    r.update(R=R, Rk=Rk, Mk=Mk, N=N, B=B_, t=t, fop=fo, Fy=Fy)
    return r


def alma(Rk, Mk, lb, fin=False):
    """AISC 360-22 J10.2 (fluencia local del alma, φ = 1,00) y J10.3 (pandeo local, φ = 0,75; Qf = 1).
    fin: la fuerza está a una distancia del extremo del riel ≤ d (J10-3, 2,5k); en todos los casos esa distancia es ≥ d/2 (J10-4)."""
    R = abs(Rk) * 1e3
    Ry = B.FY_F24 * TW * ((2.5 if fin else 5) * K_HEB + lb)
    Rc = 0.80 * TW ** 2 * (1 + 3 * (lb / D_HEB) * (TW / TF) ** 1.5) * np.sqrt(200000 * B.FY_F24 * TF / TW)
    u = max(R / (1.0 * Ry), R / (0.75 * Rc))
    return dict(dcr=u, R=R, Rk=Rk, Mk=Mk, lb=lb, Ry=Ry, Rc=Rc, uy=R / Ry, uc=R / (0.75 * Rc), fin=fin)


def filete_columna(b, v, F, M, caso):
    """Filete perimetral de la columna 80×80 contra el ala inferior del HEB (4 lados de 80), método elástico."""
    segs = [((0, a1, a2), (0, b1, b2)) for (a1, a2), (b1, b2) in
            (((-40, -40), (40, -40)), ((40, -40), (40, 40)), ((40, 40), (-40, 40)), ((-40, 40), (-40, -40)))]
    P, W = V.lineas(segs)
    u = b['dir']; e2 = Z if abs(u @ Z) < 0.9 else X; e3 = np.cross(u, e2)
    Mf = M - np.cross(0.06 * u, F)                       # del eje del riel a la cara del ala (d/2 = 60 mm)
    Fl = np.array([F @ u, F @ e2, F @ e3]) * 1e3
    Ml = np.array([Mf @ u, Mf @ e2, Mf @ e3]) * 1e6
    q, i, L, c = V.grupo(P, W, Fl, Ml)
    qs, ql = V.grupo_comp(P, W, Fl, Ml, np.array([1.0, 0.0, 0.0]))
    return dict(q=q, L=L, qs=qs, ql=ql)


def caras(res, ext, fo, cs):
    out = []
    fb = res['G9.filete_viga']
    out.append(('alma_G9', alma(fb['F'][1], fb['M'][2], 161.3)))
    fb = res['G5.filete_viga']
    out.append(('rala_G5', _long(fb['F'][1], fb['M'][2], 140.2, 120, T_RALA, B.FY_F24, fo)))
    fc = res['G5.filete_col']
    out.append(('TI_lat_G5', _long(fc['F'][0], 0.0, 80.0, 80, T_TI, B.FY_TUBO, max(f_comp(ext['T'], ST), 0))))
    fc = res['G9.filete_col']
    out.append(('col_G9', _long(fc['F'][0], 0.0, 134.5, 80, T_C80, B.FY_TUBO, max(f_comp(ext['C'], SC80), 0))))
    fb = res['G1.filete_viga']
    out.append(('TI_inf_G1', _long(fb['F'][1], fb['M'][2], 49.9, 80, T_TI, B.FY_TUBO, max(f_comp(ext['T'], ST), 0))))
    fc = res['G1.filete_col']
    out.append(('col_G1', _long(fc['F'][0], 0.0, 82.0, 80, T_C80, B.FY_TUBO, max(f_comp(ext['C'], SC80), 0))))
    # columna bajo el ala inferior, en línea con el alma; a 79 mm del extremo del riel en el CAD (< d = 120): J10-3
    b, v, F, M = ext['C']
    out.append(('alma_COL', alma(v[0], 0.0, 80.0, fin=True)))
    g = filete_columna(b, v, F, M, cs)
    r = V.filete(g['q'], H, cs, Fy_base=B.FY_TUBO); r.update(L=g['L'])
    out.append(('COL.filete_perim', r))
    return out


K5 = [dict(id='TI', rol='T', B=120, t=T_RALA, Fy=B.FY_F24, Bb=80, tb=T_TI, Fyb=B.FY_TUBO, th=90, h=H, off=66, le=79.0 - 40.0,
           eje_ip=lambda R: Y, eje_op=lambda R: X)]

DETALLES = {'fts': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO), 'fvs': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO),
            'fcs': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO), 'fk5s': dict(tipo='normal', grupo='K4', det=448, Fy=B.FY_TUBO),
            'fcols': dict(tipo='normal', grupo='K4', det=448, Fy=B.FY_TUBO),
            'ftl': dict(tipo='corte'), 'fvl': dict(tipo='corte'), 'fcl': dict(tipo='corte'), 'fcoll': dict(tipo='corte'),
            'tr': dict(tipo='normal', grupo='K4', det=443, Fy=B.FY_TUBO), 'gw': dict(tipo='normal', grupo='K3', det=345, Fy=B.FY_F24),
            'rcord': dict(tipo='normal', grupo='K4', det=442, Fy=B.FY_F24)}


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
    b, v, F, M = ext['C']
    fcq = filete_columna(b, v, F, M, None)
    yield 'fcols@COL', (-np.sign(v[0]) or 1.0) * fcq['qs'] / (0.707 * H)
    yield 'fcoll@COL', (-np.sign(v[0]) or 1.0) * fcq['ql'] / (0.707 * H)
    ix = d['LC'].index(lc)
    for s in ('Lo', 'Li'):
        b = R[s]
        for e in ((0,) if b['e'] == 'I' else (4,)):   # estación del nudo (D-110)
            f_ = d['S'][b['m']][ix, e]
            # G9 y la columna van bajo el ala inferior, en el eje del alma: fibra inferior sin My (Mz > 0 tracciona la superior)
            yield f'rcord@{s}e{e}', -f_[0] * 1e3 / SH['A'] - f_[5] * 1e6 / SH['Sz']


TIPO = dict(id='J1', roles=roles, cartelas=CARTELAS, caras=caras, k5=K5, fop=fop, fatiga=magnitudes, detalles=DETALLES)


def main():
    C = ND.Corridas()
    d0 = C.roz['CENTRADO']
    nudos = nudos_J(d0, Y_NUDO)
    POS_N.update({n: d0['N'][n] for n in nudos})
    print('nudos J1:', len(nudos), nudos)
    est, est35 = TP.estatica(TIPO, C, nudos)
    cic, fat, fat35 = TP.fatiga(TIPO, C, nudos)
    TP.guardar(AQUI / 'datos.json', nudos=nudos, estatica=est, estatica35=est35, fatiga=fat, fatiga35=fat35, ciclos=cic,
               geo=TP.geometria(TIPO, C.roz[risa.POS[0]], nudos[0]))
    for k, r in sorted(est.items(), key=lambda kv: -kv[1]['dcr']):
        print(f"{k:22s} {r['dcr']:.3f} {est35[k]['dcr']:.3f} {r['nudo']} {r['pos'][:12]} LC{r['lc']} {r['caso']}")
    for k, r in sorted(fat.items(), key=lambda kv: -kv[1]['dcr'])[:12]:
        print(f"FAT {k:16s} {r['dcr']:.3f} {fat35[k]['dcr']:.3f} smax {r['smax']:.1f} k {r['kappa']:.2f} cap {r['cap']:.1f}")


if __name__ == '__main__':
    main()
