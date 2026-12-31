"""Motor genérico de un tipo de nudo soldado del puente: demanda (RISA), estática (AISC 360-22 rige, ISO de control)
y fatiga (ISO 5049-1 §7, clase C).

Un tipo se define con un dict (ver nudos/<tipo>/calc.py):
  roles(d, n) -> {rol: barra}  (barra = dict de nudo.barras_en)
  cartelas: chapas de nudo (geometría en el plano de la chapa) con su barra, ejes globales y filetes
  caras(res, ext) -> [(id, dict)]: paredes de tubo cargadas (CIRSOC 302, ver verif.py)
  k5: barras soldadas a la cara de un tubo (AISC K5 + pared CIRSOC 302 9.4.22)
  fatiga: magnitudes con su detalle ISO
Toda la búsqueda es por combinación: cada chequeo guarda la combinación que da su mayor DCR (D-68).
"""
import os
from multiprocessing import get_context
import json
import numpy as np
import nudo as ND
import base as B
import verif as V
from cartela import Cartela, mt


# Pared que recibe cada filete de cartela: espesor de diseño y Fu (D-119)
RECIBE = {'larguero': dict(t=B.K_T * 6.35, Fu=B.FU_TUBO), 'cordón': dict(t=B.K_T * 6.35, Fu=B.FU_TUBO), 'transversal': dict(t=B.K_T * 6.35, Fu=B.FU_TUBO),
          'columna': dict(t=B.K_T * 4.75, Fu=B.FU_TUBO), 'riel': dict(t=11.0, Fu=B.FU_F24)}


def instancias(T, d, n):
    """Cartelas del nudo n con sus ejes globales (dependen del lado del nudo)."""
    R = T['roles'](d, n)
    out = []
    for c in T['cartelas']:
        b = R[c['rol']]
        ex, ey = c['ejes'](R)
        a = b['dir']
        th = float(np.degrees(np.arctan2(a @ ex, a @ ey)))
        tb = B.SEC_NOM[B.SHAPE[b['set']]]
        bt = B.PERFIL[B.SHAPE[b['set']]]
        tubo = dict(B=bt[0], t=B.K_T * bt[1], Fy=B.FY_TUBO, Fu=B.FU_TUBO)
        args = (c['id'], c['poli'], c['t'], c['Fy'], c['Fu'], c['eb'], c['ec'], th)
        kw = dict(K=0.5, n_g=np.cross(ex, ey), a_g=a, eje_x=ex, rigido=c.get('rigido', 'b'))
        # el extremo del tubo queda a Lov del borde lejano de la chapa sobre el eje (la ranura llega a ese borde)
        P = [np.array(p, float) for p in c['poli']]
        u = np.array([np.sin(np.radians(th)), np.cos(np.radians(th))])
        sW = mt.tramo_en_contorno(P, np.zeros(2), u)[1] - c['Lov']
        cc = Cartela(*args, sW, c['Lov'], tubo, c['viga'], c['columna'], **kw)
        out.append((c, cc, b))
    return R, out


def eval_nudo(T, d, lc, n, cs):
    """Todos los chequeos estáticos de un nudo en una combinación: {id: dict(dcr, ...)}."""
    R, inst = instancias(T, d, n)
    ext = {k: (b, *ND.extremo(d, lc, b)) for k, b in R.items()}
    res = {}
    for c, cc, b in inst:
        v, F, M = ext[c['rol']][1:]
        ac = cc.accion(v, F, M)
        h = c['h']
        res[c['id'] + '.rotura'] = cc.rotura_tubo(ac['N'])
        res[c['id'] + '.filete_tubo'] = cc.filetes_tubo(ac, h, cs)
        res[c['id'] + '.corte_pared'] = cc.corte_pared(ac['N'])
        res[c['id'] + '.whitmore'] = cc.whitmore_seccion(ac)
        res[c['id'] + '.bloque'] = cc.bloque(ac['N'])
        fb = cc.interfaz('b', ac, h, cs); fc = cc.interfaz('c', ac, c.get('h_col', h), cs)
        res[c['id'] + '.filete_viga'] = fb
        res[c['id'] + '.filete_col'] = fc
        res[c['id'] + '.borde_viga'] = cc.borde('b', fb)
        res[c['id'] + '.borde_col'] = cc.borde('c', fc)
        res[c['id'] + '.base_tubo'] = cc.metal_base(res[c['id'] + '.filete_tubo']['q'], dict(t=cc.tubo['t'], Fu=cc.tubo['Fu']))
        res[c['id'] + '.base_viga'] = cc.metal_base(fb['qpk'], {**RECIBE, **T.get('recibe', {})}[c['viga_n']])
        res[c['id'] + '.base_col'] = cc.metal_base(fc['qpk'], {**RECIBE, **T.get('recibe', {})}[c['col_n']])
        for r in (fb, fc):
            r['ac'] = ac
    fop = T['fop'](ext)
    ext['__ctx'] = (d, lc, n)
    for cid, r in T['caras'](res, ext, fop, cs):
        res[cid] = r
    for k in T['k5']:
        b, v, F, M = ext[k['rol']]
        P = v[0] * 1000
        Mf = M - np.cross(k.get('off', 0.0) / 1000 * b['dir'], F)       # momento en la cara del tubo
        Mip = (Mf @ k['eje_ip'](R)) * 1e6; Mop = (Mf @ k['eje_op'](R)) * 1e6
        Be = V.k1_Be(k['B'], k['t'], k['Fy'], k['Bb'], k['tb'], k['Fyb'])
        w = V.k5(P, Mip, Mop, k['Bb'], k['Bb'], k['th'], k['h'], Be, beta=k['Bb'] / k['B'])
        w.update(P=P, Mip=Mip, Mop=Mop)
        res[k['id'] + '.filete'] = w
        if k.get('pared', True):
            p = V.pared_T(P, Mip, Mop, k['B'], k['t'], k['Fy'], k['Bb'], k['Bb'], k['tb'], k['Fyb'], k['th'], fop)
            p.update(P=P, Mip=Mip, Mop=Mop, fop=fop)
            if 'le' in k:                                  # AISC 360-22 K1.4: cerca de un extremo no reforzado, la mitad de la resistencia
                lr = k['B'] * (1 - k['Bb'] / k['B']) ** .5
                p.update(dcr0=p['dcr'], lend=k['le'], lreq=lr, kfin=.5 if k['le'] < lr else 1.0)
                p['dcr'] /= p['kfin']
            res[k['id'] + '.pared'] = p
    return res


P40 = 'RUEDA IZQ - CENTRO DERECHO'      # corrida hecha con contrapeso de 40 kN (aviso del 14 dic): se informa aparte


_TRAB = None                     # (T, C, nudos) para los procesos hijos (fork: T lleva funciones que no se serializan)


def _estatica_pos(p0):
    T, C, nudos = _TRAB
    best = {}
    for p, d, lc in C.estatica():
        if p != p0:
            continue
        cs = B.caso(lc)
        for n in nudos:
            for cid, r in eval_nudo(T, d, lc, n, cs).items():
                if r['dcr'] > best.get(cid, dict(dcr=-1))['dcr']:
                    best[cid] = dict(dcr=r['dcr'], nudo=n, pos=p, lc=lc, caso=cs, res=r)
    return best


def estatica(T, C, nudos):
    """Devuelve (mejor con todas las corridas, mejor sin la posición P40). Un proceso por corrida."""
    global _TRAB
    _TRAB = (T, C, nudos)
    pos = list(dict.fromkeys(p for p, _, _ in C.estatica()))
    best, sin = {}, {}
    with get_context('fork').Pool(os.cpu_count()) as pool:
        for p, b in zip(pos, pool.map(_estatica_pos, pos, chunksize=1)):
            for cid, r in b.items():
                for B_, ok in ((best, True), (sin, not p.startswith(P40))):
                    if ok and r['dcr'] > B_.get(cid, dict(dcr=-1))['dcr']:
                        B_[cid] = r
    return best, sin


def fatiga(T, C, nudos):
    """Series de servicio (caso I / 1,5) de cada magnitud de fatiga, por nudo; ciclo ISO §7 con su detalle.
    Solo con PUENTE_FATIGA=1: norma y ciclos en definición (D-123); mientras tanto las memorias son de resistencia."""
    if os.environ.get('PUENTE_FATIGA') != '1':
        return {}, {}, {}
    cic = B.ciclos()
    ser = {}
    for p, d, lc in C.fatiga():
        for n in nudos:
            R, inst = instancias(T, d, n)
            ext = {k: (b, *ND.extremo(d, lc, b)) for k, b in R.items()}
            ext['__ctx'] = (d, lc, n)
            for mid, f in T['fatiga'](d, lc, n, R, inst, ext):
                ser.setdefault((mid, n), []).append((f / B.NU['I'], p, lc))
    out, out_sin = {}, {}
    for (mid, n), L0 in ser.items():
      for L, O in ((L0, out), ([x for x in L0 if x[1] != P40], out_sin)):
        det = T['detalles'][mid.split('@')[0]]
        for lc_ in sorted({x[2] for x in L}):          # batch: ciclo dentro de una misma combinación, recorriendo las posiciones
            Ll = [x for x in L if x[2] == lc_]
            v = np.array([a for a, _, _ in Ll])
            smax, sotro, kap, i = B.ciclo(v)
            if det['tipo'] == 'corte':
                cap = V.tau_D(kap)
            else:
                cap = B.sigma_D(cic['clase'], det['grupo'], kap, smax, det['Fy'])
            r = dict(nudo=n, smax=smax, sotro=sotro, kappa=kap, cap=cap, dcr=abs(smax) / cap, pos=Ll[i][1], lc=lc_,
                     pos_otro=Ll[int(np.argmin(np.abs(v - sotro)))][1])
            if r['dcr'] > O.get(mid, dict(dcr=-1))['dcr']:
                O[mid] = r
    return cic, out, out_sin


def limpiar(o):
    if isinstance(o, dict):
        return {k: limpiar(v) for k, v in o.items() if k not in ('pandeo',) or v is not None}
    if isinstance(o, (list, tuple)):
        return [limpiar(v) for v in o]
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    return o


def guardar(path, **kw):
    json.dump(limpiar(kw), open(path, 'w'), indent=1, ensure_ascii=False, default=str)


def geometria(T, d, n):
    """Datos geométricos de cada cartela (iguales en todos los nudos del tipo, salvo el signo)."""
    R, inst = instancias(T, d, n)
    g = {}
    for c, cc, b in inst:
        g[c['id']] = dict(th=abs(cc.th_deg), sW=cc.sW, Lov=cc.Lov, eb=cc.eb, ec=cc.ec, abar=cc.abar, bbar=cc.bbar,
                          Lfree=cc.Lfree, bW=cc.W['b'], b0=cc.W['b0'], lb=cc.lb, lc=cc.lc, poli=c['poli'], t=c['t'],
                          viga=c['viga'], columna=c['columna'], barra=B.SHAPE[b['set']], viga_n=c['viga_n'],
                          col_n=c['col_n'], h=c['h'], h_col=c.get('h_col', c['h']), ranura=cc.ranura)
    return g
