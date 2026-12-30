"""Nudo tipo B del puente: nudo del riel HEB 120 (cordón superior, cerrado del lado interior con la chapa R-ALA y con
el diafragma R-AL en el nudo) con columna 50, dos diagonales Pratt 80 sobre cartelas G8 bajo el ala inferior,
transversal 80 sobre R-ALA y tres cruces 50 (vertical sobre G4, horizontales sobre G5).

Geometría: STEP del CAD (nudo en (750, 975, 2169) del STEP). Demanda: RISA V19_Roz / V19_V2, los 16 nudos B.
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
HEB, C50, P80, T80, X50 = '1_Larguero HEB120', '1_Columna C50', '1_Pratt C80', '1_Transversal Puente C80', '1_Cruces C50'
FIRMA = [C50, HEB, HEB, P80, P80, T80, X50, X50, X50]
T_COL = B.K_T * 4.75; T_TI = B.K_T * 6.35; T_RALA = 6.35
H = 6.0
# HEB 120 (perfil europeo): d = 120, tf = 11, tw = 6,5, r = 12 -> k = tf + r = 23
D_HEB, TF, TW, K_HEB = 120.0, 11.0, 6.5, 23.0


def roles(d, n):
    R = {}
    for b in ND.barras_en(d, n):
        s, u = b['set'], b['dir']
        sg = '+' if u[0] > 0 else '-'
        if s == HEB: R['L' + sg] = b
        elif s == C50: R['C'] = b
        elif s == T80: R['T'] = b
        elif s == P80: R['P' + sg] = b
        elif s == X50: R['XV' if abs(u[1]) > 0.3 else 'X' + sg] = b
    assert set(R) == {'L+', 'L-', 'C', 'T', 'P+', 'P-', 'XV', 'X+', 'X-'}, (n, sorted(R))
    return R


G8 = dict(poli=[(35, 60), (211.3, 60), (211.3, 132), (142.4, 204.5), (25, 204.5), (25, 70)], eb=60, ec=25,
          viga=(35, 211.3), columna=(70, 204.5), Lov=79.7)
G4 = dict(poli=[(74, 58), (74, 40), (116, 40), (116, 105), (72, 139), (25, 139), (25, 68), (64, 68)],
          eb=40, ec=25, viga=(74, 116), columna=(68, 139), Lov=57.9)
G5 = dict(poli=[(40, 76), (40, 156), (150, 156), (190, 101), (190, 66), (50, 66)], eb=66, ec=40,
          viga=(50, 190), columna=(76, 156), Lov=53.6)
COM = dict(t=6.35, Fy=B.FY_F24, Fu=B.FU_F24, h=H)


def _sx(s):
    return X if s == '+' else -X


CARTELAS = [dict(id='G8' + s, rol='P' + s, ejes=lambda R, s=s: (_sx(s), -Y), viga_n='riel', col_n='columna', **G8, **COM)
            for s in '+-'] + \
           [dict(id='G4', rol='XV', ejes=lambda R: (R['T']['dir'], -Y), viga_n='transversal', col_n='columna', **G4, **COM)] + \
           [dict(id='G5' + s, rol='X' + s, ejes=lambda R, s=s: (_sx(s), R['T']['dir']), viga_n='riel',
                 col_n='transversal', **G5, **COM) for s in '+-']

SH = B.SEC['HEB120']; SCOL = B.SEC['50X50X4.75']; ST = B.SEC['80X80X6.35']


def esquinas(f, s):
    return [-f[0] * 1e3 / s['A'] + sy * f[4] * 1e6 / s['Sy'] + sz * f[5] * 1e6 / s['Sz'] for sy in (1, -1) for sz in (1, -1)]


def f_comp(e, sec):
    v = e[1]
    return v[0] * 1e3 / sec['A'] + abs(v[4]) * 1e6 / sec['Sy'] + abs(v[5]) * 1e6 / sec['Sz']


def fop(ext):
    return max(f_comp(ext['L+'], SH), f_comp(ext['L-'], SH), 0.0)


def _long(Rk, Mk, N, B_, t, Fy, fo, t1=6.35):
    R = abs(Rk) * 1e3                     # fuerza normal a la cara (DG 24 t.7-2: chapa longitudinal bajo carga axial)
    r = V.placa_long(R, B_, t, Fy, t1, N, fo, Fu=(B.FU_F24 if Fy > 230 else B.FU_TUBO), Mk=Mk)
    r.update(R=R, Rk=Rk, Mk=Mk, N=N, B=B_, t=t, fop=fo, Fy=Fy)
    return r


def alma(Rk, Mk, lb):
    """AISC 360-22 J10.2 (fluencia local del alma, φ = 1,00) y J10.3 (pandeo local, φ = 0,75; Qf = 1)."""
    R = abs(Rk) * 1e3                     # fuerza concentrada normal al ala (J10.2, J10.3)
    Ry = B.FY_F24 * TW * (5 * K_HEB + lb)
    Rc = 0.80 * TW ** 2 * (1 + 3 * (lb / D_HEB) * (TW / TF) ** 1.5) * np.sqrt(200000 * B.FY_F24 * TF / TW)
    u = max(R / (1.0 * Ry), R / (0.75 * Rc))
    return dict(dcr=u, R=R, Rk=Rk, Mk=Mk, lb=lb, Ry=Ry, Rc=Rc, uy=R / Ry, uc=R / (0.75 * Rc))


def caras(res, ext, fo, cs):
    out = []
    for s in '+-':
        fb = res['G8' + s + '.filete_viga']
        out.append(('alma_G8' + s, alma(fb['F'][1], fb['M'][2], 176.3)))
        fb = res['G5' + s + '.filete_viga']
        out.append(('rala_G5' + s, _long(fb['F'][1], fb['M'][2], 140.0, 120, T_RALA, B.FY_F24, fo)))
        fc = res['G5' + s + '.filete_col']
        out.append(('TI_lat_G5' + s, _long(fc['F'][0], 0.0, 80.0, 80, T_TI, B.FY_TUBO, max(f_comp(ext['T'], ST), 0))))
        fc = res['G8' + s + '.filete_col']
        out.append(('col_G8' + s, _long(fc['F'][0], 0.0, 134.5, 50, T_COL, B.FY_TUBO, max(f_comp(ext['C'], SCOL), 0))))
    fb = res['G4.filete_viga']
    out.append(('TI_inf_G4', _long(fb['F'][1], fb['M'][2], 42.0, 80, T_TI, B.FY_TUBO, max(f_comp(ext['T'], ST), 0))))
    fc = res['G4.filete_col']
    out.append(('col_G4', _long(fc['F'][0], 0.0, 71.0, 50, T_COL, B.FY_TUBO, max(f_comp(ext['C'], SCOL), 0))))
    # columna bajo el ala inferior, en línea con el alma
    b, v, F, M = ext['C']
    out.append(('alma_COL', alma(v[0], 0.0, 50.0)))
    g = filete_columna(b, v, F, M, cs)
    r = V.filete(g['q'], H, cs, Fy_base=B.FY_TUBO); r.update(L=g['L'])
    out.append(('COL.filete_perim', r))
    return out


def filete_columna(b, v, F, M, caso):
    """Filete perimetral de la columna 50×50 contra el ala del HEB (4 lados de 50), método elástico."""
    x, y, z = b['ejes']
    c0 = np.zeros(3)
    segs = []
    for (a1, a2), (b1, b2) in (((-25, -25), (25, -25)), ((25, -25), (25, 25)), ((25, 25), (-25, 25)), ((-25, 25), (-25, -25))):
        segs.append(((0, a1, a2), (0, b1, b2)))
    P, W = V.lineas(segs)
    # ejes locales del filete: 1 = eje de la columna (saliente), 2 y 3 en la cara
    u = b['dir']; e2 = Z if abs(u @ Z) < 0.9 else X; e3 = np.cross(u, e2)
    Mf = M - np.cross(0.06 * u, F)
    Fl = np.array([F @ u, F @ e2, F @ e3]) * 1e3
    Ml = np.array([Mf @ u, Mf @ e2, Mf @ e3]) * 1e6
    q, i, L, c = V.grupo(P, W, Fl, Ml)
    qs, ql = V.grupo_comp(P, W, Fl, Ml, np.array([1.0, 0.0, 0.0]))       # cara unida normal al eje del tubo
    return dict(q=q, L=L, qs=qs, ql=ql)


K5 = [dict(id='TI', rol='T', B=120, t=T_RALA, Fy=B.FY_F24, Bb=80, tb=T_TI, Fyb=B.FY_TUBO, th=90, h=H, off=66,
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
    for s in '+-':
        b = R['L' + s]
        for e in ((0,) if b['e'] == 'I' else (4,)):   # estación del nudo (esfuerzos de extremo de RISA)
            f_ = d['S'][b['m']][ix, e]
                        # G8 está soldada bajo el ala inferior, en el eje del alma: fibra inferior sin My (Mz > 0 tracciona la superior).
            # G5 va sobre R-ALA (a media altura), no sobre el ala; los extremos de R-ALA los verifica la memoria de barras.
            for q, v_ in (('w', -f_[0] * 1e3 / SH['A'] - f_[5] * 1e6 / SH['Sz']),):
                yield f'rcord@L{s}e{e}q{q}', v_


TIPO = dict(id='B', roles=roles, cartelas=CARTELAS, caras=caras, k5=K5, fop=fop, fatiga=magnitudes, detalles=DETALLES)


def main():
    C = ND.Corridas()
    d0 = C.roz[risa.POS[0]]
    nudos = ND.nudos_por_firma(d0, 2200, FIRMA)
    print('nudos B:', len(nudos), nudos)
    est, est35 = TP.estatica(TIPO, C, nudos)
    cic, fat, fat35 = TP.fatiga(TIPO, C, nudos)
    TP.guardar(AQUI / 'datos.json', nudos=nudos, estatica=est, estatica35=est35, fatiga=fat, fatiga35=fat35, ciclos=cic,
               geo=TP.geometria(TIPO, C.roz[risa.POS[0]], nudos[0]))
    for k, r in sorted(est.items(), key=lambda kv: -kv[1]['dcr'])[:12]:
        print(f"{k:22s} {r['dcr']:.3f} {est35[k]['dcr']:.3f} {r['nudo']} {r['pos'][:12]} LC{r['lc']} {r['caso']}")
    for k, r in sorted(fat.items(), key=lambda kv: -kv[1]['dcr'])[:8]:
        print(f"FAT {k:16s} {r['dcr']:.3f} {fat35[k]['dcr']:.3f} smax {r['smax']:.1f} k {r['kappa']:.2f} cap {r['cap']:.1f}")


if __name__ == '__main__':
    main()
