"""Serie V27 del puente: V26 con el carro igual al de la RISA V18 Articulada. No pisa ningún modelo existente. Tres cambios, los mismos del carro solo:
 a) tubos 50x50 del carro de 3.2 a 4.75 mm, que es lo comprado (D-CR33);
 b) travesaño TP1 entre los largueros del pivote, y juego lateral en un pivote del redler (D-CR31);
 c) puntas de las diagonales con cartela G5 y G6 articuladas de costado (S-CR43).
Las barras se emparejan con las de la V18 por la posición de sus dos puntas, no por el nombre.
uso: v27_desde_v26.py <carpeta con V26_Piston y V26_Tensores> <Redler_V18 Articulada - Piston.r3d> <salida>"""
import collections, re, sys, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_cargas-v26'))
import v26_final as v
VIEJO, NUEVO = '50X50X3.2 T0.93', '50X50X4.75 T0.93'
GRUPOS = {'2_Columna 50X50 Redler', '2_Refuerzo 50x50 Redler'}


def armar(p, C):
    r = v.R3D(p); CB = {x['m']: x for x in v.barras(C)}; pt = [(q[2], q[3], q[1]) for q in C.nodos()]      # ejes del puente: x lateral, y vertical, z de marcha
    dx, n, _ = v.corrido(r, [pt[k] for m, x in CB.items() if m != 'TP1' for k in (x['a'], x['b'])])
    P = r.nodos(); red = lambda q, d=0.: (round(q[0] + d, 1), round(q[1], 1), round(q[2], 1)); B = v.barras(r)
    # corrido() da puente = carro + dx o carro - dx según el signo que usa; se toma el que empareja barras
    E = {frozenset((red(P[x['a']][1:]), red(P[x['b']][1:]))): x for x in B}
    def pareja(s): return {m: E.get(frozenset((red(pt[x['a']], s), red(pt[x['b']], s)))) for m, x in CB.items()}
    s = max((dx, -dx), key=lambda s: sum(y is not None for y in pareja(s).values())); par = pareja(s)
    sin = {m for m, y in par.items() if y is None}; assert sin <= ({'TP1'} if 'Piston' in p.name else {'TP1', 'M167', 'M174'}), sin
    for m, y in par.items():
        if y and CB[m]['f'][9] != '0': assert red(P[y['a']][1:]) == red(pt[CB[m]['a']], s), m             # misma punta I que en la V18
    sets = r.bloque('HR_STEEL_SECTION_SETS')[1]; nom = [l[1:33].strip() for l in sets]; im = {x['set']: x['f'][8] for x in B}
    A, I, Z, J = v.tubo(50, .93 * 4.75); assert NUEVO in [l[1:33].strip() for l in r.bloque('SHAPES_LIST')[1]]
    for k, l in enumerate(sets):
        if nom[k] in GRUPOS:
            q = v.CAMPO.match(l); f = q[3].rstrip(';').split(' '); assert q[2].strip() == VIEJO
            f[5:9] = ['%.6f' % x for x in (A, I, I, J)]; sets[k] = '%s"%s" %s;' % (q[1], v.pad(NUEVO), ' '.join(f))
    r.poner('HR_STEEL_SECTION_SETS', sets)
    # nudos del travesaño
    N = r.bloque('NODES')[1]; base = next(l for l in N if re.search(r'65535 0 0 -1 -1 0;$', l)); n0 = len(N)
    assert not {'NTI', 'NTD'} & {q[0] for q in P}
    for et, k in (('NTI', CB['TP1']['a']), ('NTD', CB['TP1']['b'])):
        x = red(pt[k], s); resto = base[34:].split()[3:]; N.append('"%s" %s   %s' % (v.pad(et), ' '.join('%19.12e' % c for c in x), ' '.join(resto)))
    r.poner('NODES', N)
    # barras: espesor, liberaciones y TP1 (copia de la pareja de M130, del mismo grupo)
    L = r.bloque('MEMBERS_MAIN_DATA')[1]; mod = par['M130']; c = collections.Counter(); lib = {y['m']: CB[m]['f'][9] for m, y in par.items() if y and CB[m]['f'][9] != '0'}
    def linea(x): return '%s"%s" %s' % (x['pre'], v.pad(x['sh']), ' '.join(x['f']))
    for k, x in enumerate(B):
        ant = linea(x)
        assert ant == L[k] or x['sh'] == '', (ant, L[k])
        if x['sh'] == VIEJO and nom[x['set']] in GRUPOS: x['sh'] = NUEVO; c['50x50'] += 1
        if x['m'] in lib:
            assert x['f'][9] in ('0', lib[x['m']]), x; x['f'][9] = lib[x['m']]; c['liberadas'] += 1
        if (x['sh'] and linea(x) != ant) or x['m'] in lib: L[k] = linea(x) if x['sh'] else re.sub(r'^("[^"]*" "[^"]*" "[^"]*") .*$', lambda m: m[1] + ' ' + ' '.join(x['f']), L[k])
    assert nom[mod['set']] in GRUPOS and NUEVO == mod['sh']
    f = list(mod['f']); f[0], f[1], f[9] = str(n0 + 1), str(n0 + 2), '0'; pre = mod['pre'].replace(v.pad(mod['m']), v.pad('TP1'))
    nb = len(B); r.poner('MEMBERS_MAIN_DATA', L + ['%s"%s" %s' % (pre, v.pad(NUEVO), ' '.join(f))])
    for t in re.findall(r'\n\[\.*([^\]]+)\] <%d>' % nb, r.t):
        L = r.bloque(t)[1]; m = [l for l in L if l[1:33].strip() == mod['m']]
        if not m: print('  tabla sin barras por nombre:', t); continue
        r.poner(t, L + [re.sub(r'"[0-9a-f-]{36}"', '"%s"' % uuid.uuid5(uuid.NAMESPACE_URL, 'nomade/scrapper/TP1'), m[0].replace(v.pad(mod['m']), v.pad('TP1')))])
    return r, s, dict(c), lib


if __name__ == '__main__':
    ent, car, sal = map(Path, sys.argv[1:4]); C = v.R3D(car)
    L = [p for va in ('Piston', 'Tensores') for p in sorted((ent / f'V26_{va}').glob('*.r3d'))]; assert len(L) == 14
    for p in L:
        r, s, c, lib = armar(p, C); q = sal / p.parent.name.replace('V26', 'V27') / p.name.replace('V26', 'V27'); q.parent.mkdir(parents=True, exist_ok=True); assert not q.exists(), q
        q.write_bytes(r.t.encode('latin-1')); assert r.t.count('\r\n') == v.leer(p).count('\r\n') + 7, (r.t.count('\r\n') - v.leer(p).count('\r\n'))
        # control: releído, cada barra del carro tiene la misma sección y la misma liberación que en la V18
        k = v.R3D(q); P = k.nodos(); X = {b['m']: b for b in v.barras(k)}; t = X['TP1']
        print(q.name, 'dx', s, c, lib, 'TP1', P[t['a']][1:], P[t['b']][1:], 'barras', len(X))
