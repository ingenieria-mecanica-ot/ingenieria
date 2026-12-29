"""Cartelas y ramas del carro con los momentos de extremo de las diagonales: versión rígida contra versión con G5 y G6 articuladas fuera de su plano (S-CR43).
Reportes: Drive 10.04-Carro Redler/RISA/_Archivo/V18_en_revision (articulada: flexión fuera del plano liberada en la punta con cartela de M169 a M172, M238 y M239).
Uso: python3 momentos.py "<rígida>.txt.xz" "<articulada>.txt.xz" [espesor de G6 en mm] [tapas=M14,M16] [t=espesor de las demás cartelas en mm]"""
import sys, json
from pathlib import Path
import calc_nudos as C, risa, fatiga_carro as FC

if __name__ == '__main__':
    G = json.loads((C.AQ.parent / 'datos/uniones.json').read_text()); t6 = float(sys.argv[3]) if len(sys.argv) > 3 else 6.35; C.TAPAS = {b for a in sys.argv if a.startswith('tapas=') for b in a[6:].split(',')}
    resto = next((float(a[2:]) for a in sys.argv if a.startswith('t=')), None)
    for g in G['cartelas']:
        if g['pieza'] == 'G6': g['t'] = t6
        elif resto: g['t'] = resto
    A, P = (risa._parse(Path(a)) for a in sys.argv[1:3])
    for lc in A['LC']:                                   # la prueba tiene que traer momento nulo fuera del plano en esas puntas
        assert all(abs(P['E'][(lc, m, 'I')][4]) < .002 for m in ('M169', 'M170', 'M171', 'M172')) and all(abs(P['E'][(lc, m, 'I')][5]) < .002 for m in ('M238', 'M239'))
    for nom, D in (('rígida', A), ('articulada', P)):
        M = C.Modelo(D, G); K = {g['id']: C.armar_cartela(M, g) for g in G['cartelas']}
        for tipo, ev, L in (('cartelas', lambda g, lc, cs: C.eval_cartela(M, *K[g['id']], g, lc, cs), G['cartelas']), ('ramas', lambda u, lc, cs: C.eval_rama(M, u, lc, cs), G['ramas'])):
            R = {}; F = {}; pz = lambda x: x.get('pieza', 'rama')
            for (i, k), r in C.correr(M, ev, L).items():
                p = next(pz(x) for x in L if x['id'] == i); R[p] = max(R.get(p, (0,)), (round(r[0], 2), i, k, r[1]))
            for x in L:
                for k, r in FC.fat(ev, x).items(): F[pz(x)] = max(F.get(pz(x), (0,)), (round(max(r['U'], r.get('pico', 0)), 2), x['id'], k))
            print(nom, tipo); [print('  ', p, 'resistencia', *R[p], '| fatiga', *F[p]) for p in sorted(R, key=lambda p: -R[p][0])]
        print('  barra más usada', max((max(v[:2]), m, lc) for (lc, m), v in D['UC'].items()))
