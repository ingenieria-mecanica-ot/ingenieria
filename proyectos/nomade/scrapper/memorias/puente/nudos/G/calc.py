"""Nudo tipo G del puente (NS-7): nudo superior de cabecera, sobre la testera (RISA N43, N47, N356, N362;
x = ±10 313, y = 2200). Riel HEB 120 pasante (tramo de 2050 hacia la luz y voladizo de 400 hacia el extremo), cerrado del
lado interior con R-ALA (L300) y con el diafragma R-AL en el nudo. Llegan: columna 80×80 (filete perimetral bajo el ala
inferior), diagonal Pratt 80 sobre G9 (bajo el ala inferior), cruz vertical 80 sobre G7 (bajo la transversal), cruz
horizontal 50 sobre G5 (sobre R-ALA), transversal 80 (K5 sobre R-ALA) y, en N43 y N47, el refuerzo 80 sobre G6 (cara
exterior de la columna).

Geometría: STEP del CAD (cad/10.03 - Scrapper.STEP, 7 dic 2026), nudo en (±750, 975, ±10 369) del STEP; contornos de
lib/step_chapas.json en el plano de cada chapa, origen en el punto de trabajo (eje de la columna en el eje del HEB).
Extremos de tubo medidos sobre los sólidos del STEP (medir_step()).
Demanda: RISA V19_Roz (estática, LC 8–68 y 97–132) y V19_V2 caso I ÷ 1,5 (fatiga), los 4 nudos, todas las combinaciones.
"""
import os
import sys
import math
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
import base as B
import nudo as ND
import tipo as TP
import verif as V
import risa
from cartela import Cartela, mt

X = np.array([1., 0, 0]); Y = np.array([0, 1., 0]); Z = np.array([0, 0, 1.])
HEB, C80, P80, T80, XV80, X50, RF80 = ('1_Larguero HEB120', '1_Columas C80', '1_Pratt C80', '1_Transversal Puente C80',
                                       '1_Cruces Verticales C80', '1_Cruces C50', '1_Refuerzo Puente C80')
NUDOS = ['N43', 'N47', 'N356', 'N362']                 # N43 y N47 llevan el refuerzo (z = +750)
T_COL = B.K_T * 6.35; T_TI = B.K_T * 6.35; T_RALA = 6.35
SIN_M_RF = os.environ.get('G_RF_SIN_M') == '1'
H = 6.0                                                 # cateto de todos los filetes (D-94, D-102)
D_HEB, TF, TW, K_HEB = 120.0, 11.0, 6.5, 23.0           # HEB 120: d, tf, tw, k = tf + r


def roles(d, n):
    R = {}
    for b in ND.barras_en(d, n):
        s, u = b['set'], b['dir']
        if s == HEB: R['L+' if u[0] * np.sign(d['N'][n][0]) < 0 else 'L-'] = b     # L+: hacia la luz; L−: voladizo
        elif s == C80: R['C'] = b
        elif s == T80: R['T'] = b
        elif s == P80: R['P'] = b
        elif s == XV80: R['XV'] = b
        elif s == X50: R['X'] = b
        elif s == RF80: R['RF'] = b
        elif s == 'RIGID_1': R['RG'] = b                # apoyo de la rueda del carro sobre el riel (no es barra del nudo)
    base = {'L+', 'L-', 'C', 'T', 'P', 'XV', 'X'}
    assert base <= set(R) <= base | {'RF', 'RG'}, (n, sorted(R))
    return R


def _sx(R):
    return X if R['P']['dir'][0] > 0 else -X


# ---- chapas (CAD, mm). Ejes de cada chapa: x a lo largo de la «viga», y a lo largo de la «columna».
G9 = dict(poli=[(50, 60), (211.3, 60), (211.3, 132), (142.4, 204.5), (40, 204.5), (40, 70)], eb=60, ec=40,
          viga=(50, 211.3), columna=(70, 204.5))
G7 = dict(poli=[(74.4, 58), (74.4, 40), (158.1, 40), (158.1, 135.9), (90.8, 187.7), (40, 187.7), (40, 68), (64.4, 68)],
          eb=40, ec=40, viga=(74.4, 158.1), columna=(68, 187.7))
G5 = dict(poli=[(40, 76.4), (40, 156.4), (150, 156.4), (190.2, 101.4), (190.2, 66.4), (50, 66.4)], eb=66.4, ec=40,
          viga=(50, 190.2), columna=(76.4, 156.4))
G6 = dict(poli=[(40, 70), (50, 60), (70, 60), (168.4, 279.4), (168.4, 389.4), (52.7, 421), (40, 421)], eb=60, ec=40,
          viga=(50, 60), columna=(70, 421))
# Extremo del tubo sobre su eje desde el punto de trabajo (STEP, medir_step) -> Lov = borde lejano − extremo
S_END = {'G9': 164.5, 'G7': 124.3, 'G5': 149.9, 'G6': 321.5}
TH_G6_CAD = math.degrees(math.atan2(0.263, 0.965))     # eje del refuerzo en el CAD: 15,2° con la vertical
COM = dict(t=6.35, Fy=B.FY_F24, Fu=B.FU_F24, h=H)


def _lov(poli, th, send):
    u = np.array([math.sin(math.radians(th)), math.cos(math.radians(th))])
    return mt.tramo_en_contorno([np.array(p, float) for p in poli], np.zeros(2), u)[1] - send


TH_RISA = {'G9': math.degrees(math.atan2(0.725, 0.689)), 'G7': math.degrees(math.atan2(0.604, 0.797)),
           'G5': math.degrees(math.atan2(0.807, 0.591))}
for _k, _g in (('G9', G9), ('G7', G7), ('G5', G5)):
    _g['Lov'] = round(_lov(_g['poli'], TH_RISA[_k], S_END[_k]), 1)
G6['Lov'] = round(_lov(G6['poli'], TH_G6_CAD, S_END['G6']), 1)

CARTELAS = [dict(id='G9', rol='P', ejes=lambda R: (_sx(R), -Y), viga_n='riel', col_n='columna', **G9, **COM),
            dict(id='G7', rol='XV', ejes=lambda R: (R['T']['dir'], -Y), viga_n='transversal', col_n='columna', **G7, **COM),
            dict(id='G5', rol='X', ejes=lambda R: (_sx(R), R['T']['dir']), viga_n='riel', col_n='transversal', **G5, **COM)]

SH = B.SEC['HEB120']; SCOL = B.SEC['80X80X6.35']; ST = B.SEC['80X80X6.35']
TUBO80 = dict(B=80.0, t=B.K_T * 6.35, Fy=B.FY_TUBO, Fu=B.FU_TUBO)


# ---------------------------------------------------------------- chapa G6 (refuerzo): una sola interfaz, con la columna
def g6_cartela(R):
    """G6 con el eje del refuerzo del CAD (θ = 15,2° con la columna). Ejes: x hacia afuera (−transversal), y hacia abajo."""
    ex, ey = -R['T']['dir'], -Y
    th = TH_G6_CAD
    a = math.sin(math.radians(th)) * ex + math.cos(math.radians(th)) * ey
    P = [np.array(p, float) for p in G6['poli']]
    u = np.array([math.sin(math.radians(th)), math.cos(math.radians(th))])
    sW = mt.tramo_en_contorno(P, np.zeros(2), u)[1] - G6['Lov']
    cc = Cartela('G6', G6['poli'], 6.35, B.FY_F24, B.FU_F24, G6['eb'], G6['ec'], th, sW, G6['Lov'], TUBO80,
                   G6['viga'], G6['columna'], K=0.7, n_g=np.cross(ex, ey), a_g=a, eje_x=ex)     # DG 29 tabla C-1, «single brace»
    cc.Lfree /= 2                                        # nervio perpendicular a la mitad del tramo libre (D-130)
    return cc


def g6_accion(cc, ext):
    """Esfuerzos del extremo del refuerzo (RISA, tal cual) aplicados sobre el eje del CAD: se giran los ejes locales de la
    barra al eje del CAD y se conservan N, V, T y M del reporte (Supuesto S-G01)."""
    b, v, F0, M0 = ext['RF']
    if SIN_M_RF:                                         # variante informativa: refuerzo sin momentos de extremo (como D-107)
        v = np.concatenate([v[:3], np.zeros(3)])
    xr = b['ejes'][0]
    xc = cc.a_g if cc.a_g @ b['dir'] > 0 else -cc.a_g     # eje del CAD orientado como la barra en el nudo
    xc = xc if xc @ xr > 0 else -xc                      # y con el sentido I -> J del modelo
    zc = np.cross(xc, Y); zc /= np.linalg.norm(zc); yc = np.cross(zc, xc)
    sg = -1 if b['e'] == 'I' else 1
    F = sg * (v[0] * xc + v[1] * yc + v[2] * zc)
    M = sg * (v[3] * xc + v[4] * yc + v[5] * zc)
    return cc.accion(v, F, M)


def g6_interfaz(cc, ac, h, cs):
    """Filete doble G6–columna (única interfaz: el contacto con el ala del HEB es de 10 mm y no se cuenta).
    Toda la acción de la barra, trasladada del extremo del tubo al centro del filete (método elástico)."""
    ex = cc.eje_x; n = cc.n_g; ey = np.cross(n, ex)
    F, Mt = ac['F'], ac['M']
    Fq = np.array([F @ ex, F @ ey, F @ n])
    Me = np.array([Mt @ ex, Mt @ ey, Mt @ n])
    y0, y1 = cc.columna; x = cc.ec
    cen = np.array([x, (y0 + y1) / 2, 0.0])
    r = (np.r_[cc.u * cc.sW, 0.0] - cen) / 1000
    Mq = Me + np.cross(r, Fq)
    segs = [((x, y0, -cc.t / 2), (x, y1, -cc.t / 2)), ((x, y0, cc.t / 2), (x, y1, cc.t / 2))]
    P, W = V.lineas(segs)
    qpk, i, L, c = V.grupo(P, W, Fq * 1000, Mq * 1e6)
    qs, ql = V.grupo_comp(P, W, Fq * 1000, Mq * 1e6, np.array([1.0, 0.0, 0.0]))
    qav = np.linalg.norm(Fq) * 1000 / L
    q = max(qpk, 1.25 * qav)
    out = V.filete(q, h, cs, Fy_base=B.FY_F24)
    out.update(qpk=qpk, qav=qav, L=L, F=Fq, M=Mq, l=cc.lc, qs=qs, ql=ql, ac=ac)
    return out


def g6_borde(cc, rf):
    """DG 29 §5.1 en la sección de G6 junto a la columna, más el momento fuera del plano (suma lineal)."""
    r = cc.borde('c', rf)
    Mo = abs(rf['M'][1])                                 # momento fuera del plano alrededor del eje de la columna (y)
    Mco = 0.90 * B.FY_F24 * cc.lc * cc.t ** 2 / 4 / 1e6
    r.update(Mo=Mo, Mco=Mco, dcr=r['dcr'] + Mo / Mco, dcr_ip=r['dcr'])
    return r


def nervio(N, cc, bn=25.0, tn=6.35, ln=100.0, ch=10.0):
    """Nervios de G6 (D-130) como apoyo puntual contra el pandeo, AISC 360-22 ap. 6.2.2 (A-6-3, A-6-4a): resistencia, rigidez y
    filete contra la columna. Ménsula de largo ln empotrada en la columna: los dos nervios y la chapa, flexión fuera del plano de G6.
    ch: chaflán del rincón (D-158); la sección y el filete se cuentan sin él en todo el largo (lado seguro)."""
    Pbr = 0.01 * N; Lbr = cc.Lfree
    hs = 2 * bn + cc.t; hc = cc.t + 2 * ch; I = tn * (hs ** 3 - hc ** 3 + cc.t ** 3) / 12; Sx = 2 * I / hs
    M = Pbr * ln / 1e3                                                # kN·m
    phiM = 0.90 * B.FY_F24 * Sx / 1e6
    breq = 8 * N / Lbr / 0.75; bet = 3 * 200.0 * I / ln ** 3           # kN/mm
    If = 2 * (hs ** 3 - hc ** 3) / 12                               # filetes arriba y abajo de cada nervio, por unidad de garganta
    q = math.hypot(M * 1e6 * hs / 2 / If, Pbr * 1e3 / (4 * (bn - ch))); phiq = 0.75 * 0.6 * 480 * 0.707 * H
    us = dict(res=M / phiM, rig=breq / bet, fil=q / phiq)
    return dict(dcr=max(us.values()), us=us, N=N, Pbr=Pbr, Lbr=Lbr, hs=hs, I=I, Sx=Sx, M=M, phiM=phiM, breq=breq, bet=bet, q=q, phiq=phiq, ln=ln, tn=tn, bn=bn, hc=hc, t=cc.t)


def g6_checks(ext, cs):
    R = {k: v[0] for k, v in ext.items() if not k.startswith('__')}
    cc = g6_cartela(R)
    ac = g6_accion(cc, ext)
    out = {'G6.rotura': cc.rotura_tubo(ac['N']), 'G6.filete_tubo': cc.filetes_tubo(ac, H, cs),
           'G6.corte_pared': cc.corte_pared(ac['N']), 'G6.whitmore': cc.whitmore_seccion(ac), 'G6.bloque': cc.bloque(ac['N'])}
    fu = g6_interfaz(cc, ac, H, cs)
    out['G6.filete_unico'] = fu
    out['G6.borde_unico'] = g6_borde(cc, fu)
    out['G6.base_tubo'] = cc.metal_base(out['G6.filete_tubo']['q'], dict(t=cc.tubo['t'], Fu=cc.tubo['Fu']))
    out['G6.base_col'] = cc.metal_base(fu['qpk'], dict(t=T_COL, Fu=B.FU_TUBO))
    out['G6.nervio'] = nervio(max(ac['N'], 0.0), cc)
    # Pared de la columna bajo G6: fuerza normal equivalente = pico de q⊥ (de los dos filetes) en todo el largo (Interpretación I-G02)
    Req = 2 * fu['qs'] * cc.lc / 1e3
    r = _long(Req, 0.0, cc.lc, 80, T_COL, B.FY_TUBO, max(f_comp(ext['C'], SCOL), 0))
    r.update(Req=Req, qs=fu['qs'])
    out['col_G6'] = r
    return cc, ac, out


# ---------------------------------------------------------------- paredes, alma y filetes de interfaz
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
    R = abs(Rk) * 1e3
    Ry = B.FY_F24 * TW * (5 * K_HEB + lb)
    Rc = 0.80 * TW ** 2 * (1 + 3 * (lb / D_HEB) * (TW / TF) ** 1.5) * np.sqrt(200000 * B.FY_F24 * TF / TW)
    u = max(R / (1.0 * Ry), R / (0.75 * Rc))
    return dict(dcr=u, R=R, Rk=Rk, Mk=Mk, lb=lb, Ry=Ry, Rc=Rc, uy=R / Ry, uc=R / (0.75 * Rc))


def filete_columna(b, v, F, M, caso):
    """Filete perimetral de la columna 80×80 contra el ala inferior del HEB (4 lados de 80), método elástico."""
    segs = [((0, a1, a2), (0, b1, b2)) for (a1, a2), (b1, b2) in
            (((-40, -40), (40, -40)), ((40, -40), (40, 40)), ((40, 40), (-40, 40)), ((-40, 40), (-40, -40)))]
    P, W = V.lineas(segs)
    u = b['dir']; e2 = Z if abs(u @ Z) < 0.9 else X; e3 = np.cross(u, e2)
    Mf = M - np.cross(0.06 * u, F)                       # del PT (eje del HEB) a la cara inferior del ala (60 mm)
    Fl = np.array([F @ u, F @ e2, F @ e3]) * 1e3
    Ml = np.array([Mf @ u, Mf @ e2, Mf @ e3]) * 1e6
    q, i, L, c = V.grupo(P, W, Fl, Ml)
    qs, ql = V.grupo_comp(P, W, Fl, Ml, np.array([1.0, 0.0, 0.0]))
    return dict(q=q, L=L, qs=qs, ql=ql)


def caras(res, ext, fo, cs):
    out = []
    fb = res['G9.filete_viga']
    out.append(('alma_G9', alma(fb['F'][1], fb['M'][2], G9['viga'][1] - G9['viga'][0])))
    fc = res['G9.filete_col']
    out.append(('col_G9', _long(fc['F'][0], 0.0, G9['columna'][1] - G9['columna'][0], 80, T_COL, B.FY_TUBO,
                                max(f_comp(ext['C'], SCOL), 0))))
    fb = res['G7.filete_viga']
    out.append(('TI_inf_G7', _long(fb['F'][1], fb['M'][2], G7['viga'][1] - G7['viga'][0], 80, T_TI, B.FY_TUBO,
                                   max(f_comp(ext['T'], ST), 0))))
    fc = res['G7.filete_col']
    out.append(('col_G7', _long(fc['F'][0], 0.0, G7['columna'][1] - G7['columna'][0], 80, T_COL, B.FY_TUBO,
                                max(f_comp(ext['C'], SCOL), 0))))
    fb = res['G5.filete_viga']
    out.append(('rala_G5', _long(fb['F'][1], fb['M'][2], G5['viga'][1] - G5['viga'][0], 120, T_RALA, B.FY_F24, fo)))
    fc = res['G5.filete_col']
    out.append(('TI_lat_G5', _long(fc['F'][0], 0.0, G5['columna'][1] - G5['columna'][0], 80, T_TI, B.FY_TUBO,
                                   max(f_comp(ext['T'], ST), 0))))
    b, v, F, M = ext['C']
    out.append(('alma_COL', alma(v[0], 0.0, 80.0)))
    g = filete_columna(b, v, F, M, cs)
    r = V.filete(g['q'], H, cs, Fy_base=B.FY_TUBO); r.update(L=g['L'])
    out.append(('COL.filete_perim', r))
    if 'RF' in ext:
        out += list(g6_checks(ext, cs)[2].items())
    return out


K5 = [dict(id='TI', rol='T', B=120, t=T_RALA, Fy=B.FY_F24, Bb=80, tb=T_TI, Fyb=B.FY_TUBO, th=90, h=H, off=66.4,
           eje_ip=lambda R: Y, eje_op=lambda R: X)]

DETALLES = {'fts': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO), 'fvs': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO),
            'fcs': dict(tipo='normal', grupo='K4', det=451, Fy=B.FY_TUBO), 'fk5s': dict(tipo='normal', grupo='K4', det=448, Fy=B.FY_TUBO),
            'fcols': dict(tipo='normal', grupo='K4', det=448, Fy=B.FY_TUBO),
            'ftl': dict(tipo='corte'), 'fvl': dict(tipo='corte'), 'fcl': dict(tipo='corte'), 'fcoll': dict(tipo='corte'),
            'tr': dict(tipo='normal', grupo='K4', det=443, Fy=B.FY_TUBO), 'gw': dict(tipo='normal', grupo='K3', det=345, Fy=B.FY_F24),
            'rcord': dict(tipo='normal', grupo='K4', det=442, Fy=B.FY_F24)}


def _fil(prefix, cid, r_, sg):
    a = 0.707 * H
    yield prefix + 's@' + cid, sg * r_['qs'] / a        # σ⊥ (ISO 5049-1 §7.3: t.21 con su caso de t.18)
    yield prefix + 'l@' + cid, sg * r_['ql'] / a        # τ∥ (t.24)


def magnitudes(d, lc, n, R, inst, ext):
    for c, cc, b in inst:
        v, Fg, Mg = ext[c['rol']][1:]
        ac = cc.accion(v, Fg, Mg)
        sg = -np.sign(ac['N']) or 1.0
        for k_, r_ in (('ft', cc.filetes_tubo(ac, H, 'I')), ('fv', cc.interfaz('b', ac, H, 'I')), ('fc', cc.interfaz('c', ac, H, 'I'))):
            yield from _fil(k_, c['id'], r_, sg)
        yield 'tr@' + c['id'], -ac['N'] * 1e3 / cc.rotura_tubo(-1.0)['An']
        yield 'gw@' + c['id'], (-np.sign(ac['N']) or 1.0) * (abs(ac['N']) * 1e3 / (cc.W['b'] * cc.t) + abs(ac['Mip']) * 1e6 / (cc.t * cc.W['b'] ** 2 / 6) + abs(ac['Mop']) * 1e6 / (cc.W['b'] * cc.t ** 2 / 6))   # chapa en el extremo de la barra, sección de Whitmore (345)
    if 'RF' in R:
        cc = g6_cartela(R)
        ac = g6_accion(cc, ext)
        sg = -np.sign(ac['N']) or 1.0
        yield from _fil('ft', 'G6', cc.filetes_tubo(ac, H, 'I'), sg)
        yield from _fil('fc', 'G6', g6_interfaz(cc, ac, H, 'I'), sg)
        yield 'tr@G6', -ac['N'] * 1e3 / cc.rotura_tubo(-1.0)['An']
        yield 'gw@G6', (-np.sign(ac['N']) or 1.0) * (abs(ac['N']) * 1e3 / (cc.W['b'] * cc.t) + abs(ac['Mip']) * 1e6 / (cc.t * cc.W['b'] ** 2 / 6) + abs(ac['Mop']) * 1e6 / (cc.W['b'] * cc.t ** 2 / 6))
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
        for e in ((0,) if b['e'] == 'I' else (4,)):   # estación del nudo (D-110)
            f_ = d['S'][b['m']][ix, e]
            # Ala inferior (la única soldada: G9 bajo el alma, columna, R-ALA en las puntas). Mz > 0 tracciona la fibra +y.
            sig = [-f_[0] * 1e3 / SH['A'] + sy * f_[4] * 1e6 / SH['Sy'] - f_[5] * 1e6 / SH['Sz'] for sy in (1, -1)]
            for q, v_ in ((1, sig[0]), (3, sig[1]), ('w', -f_[0] * 1e3 / SH['A'] - f_[5] * 1e6 / SH['Sz'])):
                yield f'rcord@L{s}e{e}q{q}', v_


TIPO = dict(id='G', recibe={'columna': dict(t=B.K_T * 6.35, Fu=B.FU_TUBO)}, roles=roles, cartelas=CARTELAS, caras=caras, k5=K5, fop=fop, fatiga=magnitudes, detalles=DETALLES)


def geometria(d, n):
    g = TP.geometria(TIPO, d, n)
    R = roles(d, n)
    cc = g6_cartela(R)
    g['G6'] = dict(th=cc.th_deg, sW=cc.sW, Lov=cc.Lov, eb=cc.eb, ec=cc.ec, abar=cc.abar, bbar=cc.bbar, Lfree=cc.Lfree,
                   bW=cc.W['b'], b0=cc.W['b0'], lb=0.0, lc=cc.lc, poli=G6['poli'], t=6.35, viga=G6['viga'],
                   columna=G6['columna'], barra='80X80X6.35', viga_n='riel', col_n='columna', h=H, ranura=cc.ranura,
                   th_risa=math.degrees(math.atan2(abs(R['RF']['dir'][2]), abs(R['RF']['dir'][1]))))
    return g


def medir_step(pkl='/tmp/step/solidos.pkl'):
    """Extremo de cada tubo sobre su eje, desde el punto de trabajo del STEP (750, 975, 10 369): mínimo de la proyección
    de los vértices del sólido sobre su eje principal. Devuelve {pieza: (eje, extremo)}."""
    import pickle
    S = pickle.load(open(pkl, 'rb'))
    W = np.array([750, 975, 10369.])
    out = {}
    for nm, tri in S:
        Vx = np.unique(tri.reshape(-1, 3).round(2), axis=0)
        if np.linalg.norm(Vx.mean(0) - W) > 1500 or not any(nm.endswith(k) for k in ('_BL', 'CVCT - 1', '_R', '_CTC')):
            continue
        c = Vx.mean(0); w, e = np.linalg.eigh(np.cov((Vx - c).T)); u = e[:, -1]
        s = (Vx - W) @ u
        if abs(s.min()) > abs(s.max()): u, s = -u, -s
        out[nm] = (u.round(3), round(float(s.min()), 1))
    return out


def main():
    C = ND.Corridas()
    d0 = C.roz[risa.POS[0]]
    for n in NUDOS:
        print(n, sorted(roles(d0, n)))
    est, est35 = TP.estatica(TIPO, C, NUDOS)
    cic, fat, fat35 = TP.fatiga(TIPO, C, NUDOS)
    TP.guardar(AQUI / ('datos_rf_sin_m.json' if SIN_M_RF else 'datos.json'), nudos=NUDOS, estatica=est, estatica35=est35, fatiga=fat, fatiga35=fat35, ciclos=cic,
               geo=geometria(d0, NUDOS[0]))
    for k, r in sorted(est.items(), key=lambda kv: -kv[1]['dcr']):
        print(f"{k:22s} {r['dcr']:.3f} {est35[k]['dcr']:.3f} {r['nudo']} {r['pos'][:14]} LC{r['lc']} {r['caso']}")
    for k, r in sorted(fat.items(), key=lambda kv: -kv[1]['dcr'])[:14]:
        print(f"FAT {k:16s} {r['dcr']:.3f} {fat35[k]['dcr']:.3f} smax {r['smax']:.1f} k {r['kappa']:.2f} cap {r['cap']:.1f}")


if __name__ == '__main__':
    if sys.argv[1:] == ['step']:
        for k, v in medir_step().items():
            print(k, v)
    else:
        main()
