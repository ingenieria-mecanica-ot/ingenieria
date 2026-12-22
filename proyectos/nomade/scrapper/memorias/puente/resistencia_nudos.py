"""Resistencia (AISC 360-22 LRFD) de los nudos NS-1 a NS-10 con las dos variantes de RISA V23: peor DCR por chequeo.
Cada chequeo usa una sola posición y combinación; entre variantes no se mezcla nada, se informa la que gobierna.
Uso: PUENTE_V23=<carpeta .txt.xz> python3 resistencia_nudos.py [tipos…]   -> resistencia_nudos.json"""
import importlib.util, json, sys, os
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI / 'lib')); sys.path.insert(0, str(AQUI / 'nudos'))
import risa, nudo as ND, tipo as TP, base as B

NS = dict(A='NS-2', B='NS-1', C='NS-3', D='NS-4', E='NS-5', F='NS-6 (C50)', F2='NS-6 (C80)', G='NS-7', H='NS-8', J1='NS-10 (J1)', J2='NS-10 (J2)', I='NS-9')
VAR = ('V23_Tensores', 'V23_Piston')


def cargar(t, d):
    """(función de chequeo (d, lc, n, cs) -> {id: dict(dcr)}, nudos)"""
    if t in ('C', 'D', 'E', 'F', 'F2'):
        import simples as S
        c = S.TIPOS[t]
        d['M']['M633'] = d['M']['M633'][:2] + ('1_Cruces Verticales C80',)    # 4.ª rama del cruce N527: diagonal con nombre de transversal en RISA
        T = dict(id=t, roles=S.roles_simple, cartelas=[], caras=c['caras'], k5=[], fop=lambda e: 0.0)
        return (lambda d, lc, n, cs: TP.eval_nudo(T, d, lc, n, cs)), [n for y in (c['y'] if isinstance(c['y'], tuple) else (c['y'],)) for n in ND.nudos_por_firma(d, y, c['firma'])]
    sp = importlib.util.spec_from_file_location('nudo_' + t, AQUI / 'nudos' / t / 'calc.py')
    m = importlib.util.module_from_spec(sp); sys.path.insert(0, str(AQUI / 'nudos' / t)); sp.loader.exec_module(m)
    if t == 'I':
        g = {n: m.geometria(d, n) for n in m.NUDOS}
        return (lambda d, lc, n, cs: m.estaticos(d, lc, g[n], cs)), m.NUDOS
    if t in 'AB': ns = ND.nudos_por_firma(d, 250 if t == 'A' else 2200, m.FIRMA)
    elif t in ('J1', 'J2'): ns = m.nudos_J(d, m.Y_NUDO); m.POS_N.update({n: d['N'][n] for n in ns})
    elif t == 'G': ns = m.NUDOS
    else: ns = m.NUDOS if hasattr(m, 'NUDOS') else m.nudos(d)
    return (lambda d, lc, n, cs: TP.eval_nudo(m.TIPO, d, lc, n, cs)), ns


def tarea(a):
    t, v, p = a
    d = risa.corrida(p, v); f, ns = cargar(t, d); best = {}
    for lc in d['LC']:
        cs = B.caso(lc)
        if not cs: continue
        for n in ns:
            for k, r in f(d, lc, n, cs).items():
                if float(r['dcr']) > best.get(k, (-1,))[0]:
                    best[k] = (float(r['dcr']), v, p, lc, cs, n + ' ' + str([round(x) for x in d['N'][n]]), r.get('rige') or r.get('modo') or '')
    return t, len(ns), best


if __name__ == '__main__':
    tipos = sys.argv[1:] or list(NS)
    R = {}
    # un proceso por tarea: el nudo H reemplaza TP.eval_nudo y J2 importa el calc de J1
    with ProcessPoolExecutor(os.cpu_count(), mp_context=get_context('spawn'), max_tasks_per_child=1) as e:
        for t, nn, b in e.map(tarea, [(t, v, p) for t in tipos for v in VAR for p in risa.POS]):
            r = R.setdefault(t, dict(ns=NS[t], nudos=nn, chequeos={}))['chequeos']
            for k, x in b.items():
                if x[0] > r.get(k, (-1,))[0]: r[k] = x
    f = AQUI / 'resistencia_nudos.json'
    J = json.load(open(f)) if f.exists() else {}
    J.update(R); json.dump(J, open(f, 'w'), ensure_ascii=False, indent=0)
    for t in tipos:
        c = sorted(R[t]['chequeos'].items(), key=lambda kv: -kv[1][0])
        print(NS[t], R[t]['nudos'], 'nudos |', '; '.join(f"{k} {x[0]:.2f} ({x[1][4:7]} {x[2][:9]} LC{x[3]} {x[5]})" for k, x in c[:6]))
