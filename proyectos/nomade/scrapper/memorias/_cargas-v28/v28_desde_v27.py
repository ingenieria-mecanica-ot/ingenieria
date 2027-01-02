"""Serie V28 del puente, pistones: V27 con la testera propia del carro, igual que la RISA V20 del carro solo. No pisa ningún modelo.
Los datos (sección del cajón y peso de cada testera) salen de carro/v19_desde_v18.py y carro/carro_v20_desde_v19.py; la sección se copia del V20 ya armado.
uso: v28_desde_v27.py <V27_Piston> <Redler_V20 Articulada - Piston.r3d> <salida>"""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / 'carro'), str(R / 'memorias/_cargas-v26')]
import v19_desde_v18 as q, carro_v20_desde_v19 as w20, v26_final as v
f3 = lambda x: '%.6f' % x


def armar(p, sal, C):
    r = v.R3D(p); N = r.nodos(); B = v.barras(r)
    M = [x for x in B if x['sh'] and q.VIEJO in x['sh']]; assert [x['m'] for x in M] == ['M484', 'M485']
    CM = [x for x in v.barras(C) if x['m'] in ('M2', 'M4')]; assert all(x['sh'].strip() == q.NUEVO for x in CM)
    # sección: los mismos renglones del V20
    for b, viejo in (('SHAPES_LIST', q.VIEJO), ('HR_STEEL_SECTION_SETS', q.VIEJO)):
        L = r.bloque(b)[1]; i, = [i for i, l in enumerate(L) if viejo in l]; n, = [l for l in C.bloque(b)[1] if q.NUEVO in l]
        if b == 'HR_STEEL_SECTION_SETS':
            h, resto = L[i].split(v.pad(viejo) + '" '); c = resto.rstrip(';').split(' '); d = n.split(v.pad(q.NUEVO) + '" ')[1].rstrip(';').split(' ')
            assert '2_Viga Ruedas' in h and c[:5] == d[:5] and c[9:] == d[9:]; c[5:9] = d[5:9]; n = h + v.pad(q.NUEVO) + '" ' + ' '.join(c) + ';'
        L[i] = n; r.poner(b, L)
    L = r.bloque('MEMBERS_MAIN_DATA')[1]
    for i, l in enumerate(L):
        if re.match(r'"M48[45] ', l): assert v.pad(q.VIEJO) in l; L[i] = l.replace(v.pad(q.VIEJO), v.pad(q.NUEVO))
    r.poner('MEMBERS_MAIN_DATA', L)
    # pesos: los cuatro nudos de rueda, por la posición de cada testera (z de marcha = -750 o +750)
    L = r.bloque('NODE_LOADS')[1]; ruedas = {k for x in M for k in (x['a'], x['b'])}; n = 0
    pv = {round(-(P - q.A * 2500 * 7.85e-6) / 2 * q.G / 1e3, 6): z for z, P in w20.PESO.items()}
    for i, l in enumerate(L):
        c = l.split(); z = N[int(c[0]) - 1][3]
        if int(c[0]) - 1 in ruedas and c[2] in ('-1.298297', '-1.955343'):
            assert (c[2] == '-1.298297') == (z == -750.) and c[1] == L[0].split()[1]
            w, = [w for w, zz in pv.items() if zz == z]; L[i] = l.replace(c[2], f3(w), 1); n += 1
    assert n == 4, n; r.poner('NODE_LOADS', L)
    out = sal / p.name.replace('V27', 'V28'); assert not out.exists(), out; out.write_bytes(r.t.encode('latin-1'))
    a, b = (Path(x).read_bytes().decode('latin-1').splitlines() for x in (p, out)); assert len(a) == len(b)
    d = [(x, y) for x, y in zip(a, b) if x != y]; print(out.name, len(d), 'renglones distintos')
    return d


if __name__ == '__main__':
    sal = Path(sys.argv[3]); C = v.R3D(Path(sys.argv[2])); ps = sorted(Path(sys.argv[1]).glob('*V27*.r3d')); assert len(ps) == 7
    for k, p in enumerate(ps):
        d = armar(p, sal, C)
        if not k: [print(' -', re.sub(' +', ' ', x)[:120], '\n +', re.sub(' +', ' ', y)[:120]) for x, y in d]
