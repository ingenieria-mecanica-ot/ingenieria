"""Fatiga (AISC 360-22 Apéndice 3) de los nudos NS-1 a NS-10: cada filete, chapa y barra con su categoría y su rango (D-122, D-123, D-125, D-127).
Se corre el mismo cálculo de la verificación a resistencia para cada estado del ciclo y se registra el campo q(r) completo de
cada grupo de filetes (verif.grupo) o las cuatro esquinas de la sección efectiva (verif.k5); después se toma el rango por punto.
Uso: PUENTE_V28=<carpeta .txt.xz> python3 fatiga_nudos.py [tipos…]   -> fatiga_nudos.json"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from resistencia_nudos import cargar, NS
import base as B, fatiga as F, verif as V, cartela as CA, nudo as ND, tipo as TP

CON_M = bool(os.environ.get('PUENTE_CON_M'))                          # sensibilidad: con los momentos de extremo que D-107 y D-124 no llevan a la unión
T_CH = float(os.environ.get('PUENTE_T_CH', 0))                            # propuestas: espesor de chapa supuesto en la sección de Whitmore, a fatiga
if CON_M: ND.ALMA, ND.AXIL = set(), set()
REG, CTX = [], []                                                       # registros de una evaluación; pila de contexto


def _envolver(obj, nom, f): setattr(obj, nom, f(getattr(obj, nom)))


def _ctx(met, eje=None):
    def w(orig):
        def g(self, *a):
            cual = a[0] if met == 'interfaz' else ''
            CTX.append((f'{self.nombre}.{met}{cual}', self.t, {'b': 1, 'c': 0}.get(cual)))
            try: return orig(self, *a)
            finally: CTX.pop()
        return g
    return w


def _grupo(orig):
    def g(P, W, Fz, M):
        P = np.asarray(P, float); w = np.asarray(W, float); L = w.sum(); r = P - (P * w[:, None]).sum(0) / L
        K = sum(wi * (ri @ ri * np.eye(3) - np.outer(ri, ri)) for ri, wi in zip(r, w))
        q = np.asarray(Fz, float) / L + np.cross(np.linalg.pinv(K) @ np.asarray(M, float), r)
        m = np.linalg.norm(q, axis=1); i = int(m.argmax()); o = (m[i], i, L, (P * w[:, None]).sum(0) / L)      # mismo resultado que verif.grupo
        fn = sys._getframe(1).f_code.co_name
        c = CTX[-1] if CTX else (fn, 6.35 if fn == 'g6_interfaz' else None, 0 if fn in ('g6_interfaz', 'perimetral', 'filete_columna') else None)
        REG.append(dict(id=c[0], q=q / 1.5, t=c[1], eje=c[2], h=None)); return o
    return g


def _filete(orig):
    def g(q, h, *a, **k):
        if REG and REG[-1]['h'] is None: REG[-1]['h'] = h
        return orig(q, h, *a, **k)
    return g


def _k5(orig):
    def g(P, Mip, Mop, Bb, Hb, th, h, Be, beta=0.0):
        w = orig(P, Mip, Mop, Bb, Hb, th, h, Be, beta=beta)
        s = np.array([-P / (w['tw'] * w['le']) + a * Mip / w['Sip'] + b * Mop / w['Sop'] for a in (1, -1) for b in (1, -1)]) / 1.5
        REG.append(dict(id='rama', k5=s, tw=w['tw'], h=h)); return w
    return g


for m in ('filetes_tubo', 'interfaz'): _envolver(CA.Cartela, m, _ctx(m))
_envolver(V, 'grupo', _grupo); _envolver(V, 'filete', _filete); _envolver(V, 'k5', _k5)
V.grupo_comp = lambda *a: (0.0, 0.0)                                 # solo lo usa el control ISO
_wh = CA.Cartela.whitmore_seccion
def _whit(self, ac):
    b, t = self.W['b'], T_CH or self.t
    REG.append(dict(id=self.nombre + '.whitmore', d=(ac['N'], ac['Mip'], ac['Mop'], b, t), s=np.array([-ac['N'] * 1e3 / (b * t) + i * ac['Mip'] * 1e6 / (t * b ** 2 / 6) + j * ac['Mop'] * 1e6 / (b * t ** 2 / 6)
                                                               for i in (1, -1) for j in (1, -1)]) / 1.5, h=0))
    return _wh(self, ac)
CA.Cartela.whitmore_seccion = _whit


def ns9(d, lc, n, g):
    """NS-9: filetes del transversal contra R-ALA, de R-ALA contra las alas y del saliente contra el ala (nudos/I/calc.py)."""
    import calc_I as m
    A = m.acciones(d, lc, g)
    for k, z, rol, h in (('saliente', 'S', 'SA', m.G['hS']), ('transversal', 'T', 'TR', m.G['hT']), ('RALA', 'RA', 'TR', m.G['hPe'])):
        P, W = g[z][:2]; _, Fg, Mg = A[rol]
        Fc, Mc = m.en(Fg * 1e3, Mg * 1e6, g['P0'], (P * W[:, None]).sum(0) / W.sum())
        V.grupo(P, W, Fc, Mc); REG[-1].update(id=k, h=h, eje=None)
    _, Ft, Mt = A['TR']; F_, M_ = m.en(Ft * 1e3, Mt * 1e6, g['P0'], g['P0'] + m.G['er'] * g['dT'])
    REG.append(dict(id='RALA_flexion', s=m.franja(float(F_ @ g['dT']), float(M_ @ g['ex'])) / (m.G['Bt'] * m.G['tr'] ** 2 / 6) / 1.5, h=0))


def tarea(a):
    t, var = a
    E = F.estados(var); f, ns = cargar(t, E[0][2])
    if t == 'I':
        import importlib.util as iu
        sp = iu.spec_from_file_location('calc_I', AQUI / 'nudos/I/calc.py'); m = iu.module_from_spec(sp); sys.modules['calc_I'] = m; sp.loader.exec_module(m)
        geo = {n: m.geometria(E[0][2], n) for n in ns}
        f = lambda d, lc, n, cs: ns9(d, lc, n, geo[n])
    for _, _, d in E: d['M']['M633'] = E[0][2]['M']['M633']
    best = {}
    for n in ns:
        serie, bars = {}, {}
        for i, (p, r, d) in enumerate(E):
            for j, lc in enumerate(F.LCS):
                REG.clear(); f(d, lc, n, B.caso(lc)); visto = {}
                for x in REG:
                    k = visto[x['id']] = visto.get(x['id'], 0) + 1
                    serie.setdefault(f"{x['id']}#{k}", []).append(dict(x))
                for b in ND.barras_en(d, n):
                    if b['set'] not in B.SHAPE: continue                # enlace rígido del modelo
                    e = 0 if b['e'] == 'I' else 4
                    bars.setdefault((b['set'], b['m'], e), []).append((F.esquinas((z := d['S'][b['m']][d['LC'].index(lc), e]), B.SHAPE[b['set']]), z))
        ne = len(E) * len(F.LCS); sh = lambda v: np.array(v).reshape(len(E), len(F.LCS), *np.shape(v)[1:])
        def poner(k, r):
            r.update(nudo=n, var=var)
            a = best.get(k, r); p = max(a.get('pico', 0), r.get('pico', 0)); best[k] = b = r if r['U'] >= a['U'] else a
            if p: b['pico'] = p
        for (s, m, e), v in bars.items():
            fy = B.FY_F24 if 'HEB' in B.SHAPE[s] else B.FY_TUBO
            poner(f'{s}.metal_base', dict(F.evaluar(sh([x[0] for x in v]), 'E', fmax=.66 * fy, dat=lambda i, j, k: sh([x[1] for x in v])[i, j, [0, 4, 5]]), barra=m, sec=B.SHAPE[s]))
        for k, L in serie.items():
            assert len(L) == ne, (n, k, len(L)); x = L[0]
            if 's' in x: poner(k, F.evaluar(sh([y['s'] for y in L]), 'E', fmax=.66 * B.FY_F24, dat=(lambda i, j, k: L[i * len(F.LCS) + j]['d']) if 'd' in x else None)); continue
            if 'k5' in x:
                v = sh([y['k5'] for y in L]); tb = None
                poner(k + '.garganta', F.evaluar(v, 'F')); continue
            assert x['h'], (n, k, 'sin cateto'); q = sh([y['q'] for y in L])
            poner(k + '.garganta', dict(F.evaluar(q / (.707 * x['h']), 'F'), h=x['h']))
            if x['t'] and x['eje'] is not None:
                qn = q[..., x['eje']]; m2 = qn.shape[-1] // 2; q1, q2 = qn[..., :m2], qn[..., m2:]
                s = np.concatenate([(q1 + q2) / x['t'] + 3 * z * (q1 - q2) / x['t'] for z in (1, -1)], -1)
                dq = lambda i, j, m: (q1[i, j, m % m2], q2[i, j, m % m2])
                poner(k + '.borde_C', dict(F.evaluar(s, 'C', fmax=.66 * B.FY_F24, dat=dq), h=x['h'], t=x['t'])); poner(k + '.borde_C2', dict(F.evaluar(s, 'C2', w=x['h'], tp=x['t'], dat=dq), h=x['h'], t=x['t']))
    return t, len(ns), best


if __name__ == '__main__':
    tipos = sys.argv[1:] or list(NS)
    out = AQUI / ('fatiga_nudos_con_M.json' if CON_M else f'fatiga_nudos_t{T_CH:g}.json' if T_CH else 'fatiga_nudos.json'); R = json.loads(out.read_text()) if out.exists() else {}
    with ProcessPoolExecutor(os.cpu_count(), mp_context=get_context('spawn'), max_tasks_per_child=1) as ex:
        for t in tipos: R.pop(t, None)
        for t, nn, b in ex.map(tarea, [(t, v) for t in tipos for v in F.VARS]):
            print('listo', t, flush=True)
            x = R.setdefault(t, dict(ns=NS[t], nudos=nn, chequeos={}))['chequeos']
            for k, r in b.items():
                a = x.get(k, r); p = max(a.get('pico', 0), r.get('pico', 0)); x[k] = r if r['U'] >= a['U'] else a
                if p: x[k]['pico'] = p
    out.write_text(json.dumps(R, ensure_ascii=False, indent=0))
    for t in tipos:
        print('==', NS[t], R[t]['nudos'])
        for k, r in sorted(R[t]['chequeos'].items(), key=lambda z: -z[1]['U'])[:7]:
            print(f"  {k:34s} U {r['U']:.2f} dS {r['dS']:.0f} dQ {r['dQ']:.0f} n {r['n']:.1e} FSR {r['FSR']:.0f} {r['cat']} max {r['smax']:.0f} min {r['smin']:.0f} {r['nudo']} {r['var'][4:]} iso {r.get('iso', {}).get('U', 0):.2f}")
