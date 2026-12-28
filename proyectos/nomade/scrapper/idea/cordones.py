"""Pone en un modelo abierto el cordon por norma (D-146) y lista los cordones: cateto = espesor de la pieza mas delgada.
IDEA guarda la garganta: size = cateto * api.GARG. Uso: python cordones.py <archivo.ideaCon> [...]  (solo lista)"""
import collections, json, os, re, sys
import api

KINDS = ('weld', 'cut', 'plate-cut', 'stiffening-plate', 'stiffening-member')


def bloques(o, r=''):
    """Bloques con tamano de cordon dentro de una operacion: (ruta, dict)."""
    if isinstance(o, dict):
        if 'size' in o and 'type' in o: yield r, o
        for k, v in o.items(): yield from bloques(v, r + '/' + k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from bloques(v, f'{r}/{i}')


HEB = {'HEB120': (6.5, 11.0), 'HEB160': (8.0, 13.0), 'HEB200': (9.0, 15.0)}      # alma, ala (mm)


def pared(seccion, cordon):
    """Espesor nominal de la pared de una barra donde llega el cordon (mm). None si no se conoce la seccion."""
    s = seccion.replace(' ', '')
    if s in HEB: return HEB[s]['lange' in cordon]
    if s.startswith('RHS50x50'): return 3.2                                             # tubo 50 del carro
    if s.startswith(('BoxFl', 'RHS400x300', 'RHS40x40', 'Pasador', 'UNP140')): return 99.              # testeras (12 mm o mas), macizo y UPN: nunca son la pieza fina
    m = re.search(r'x([\d.]+)(?:\(tdis|$)', s)
    return float(m[1]) if m and s.count('x') == 2 else None


def leer(P, C):
    """Cordones del IOM: nombre, garganta y largo (mm), piezas con su espesor nominal y si la placa va de plano."""
    x = api.req('GET', C + '/export-iom', raw=True).decode('utf-8-sig'); esp = {}; nom = {}; W = []
    sec = {c['id']: c['name'] for c in api.req('GET', P + '/materials/cross-sections')}; bar = {m['name']: sec[m['crossSectionId']] for m in api.req('GET', C + '/members')}
    nor = {}
    for d in re.findall(r'<PlateData>.*?</PlateData>', x, re.S):
        i = re.search(r'<Id>(\d+)</Id>', d)[1]; esp[i] = float(re.search(r'<Thickness>(.*?)</Thickness>', d)[1]) * 1e3; nom['PlateData', i] = re.search(r'<Name>(.*?)</Name>', d)[1]
        u, v = ([float(q) for q in re.findall(r'<[XYZ]>(.*?)</[XYZ]>', re.search(rf'<Axis{e}>(.*?)</Axis{e}>', d, re.S)[1])] for e in 'XY'); nor[i] = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    for b in re.findall(r'<BeamData>.*?</BeamData>', x, re.S): nom['BeamData', re.search(r'<Id>(\d+)</Id>', b)[1]] = re.search(r'<Name>(.*?)</Name>', b)[1]
    for w in re.findall(r'<WeldData>.*?</WeldData>', x, re.S):
        n = re.search(r'<Name>(.*?)</Name>', w)[1]; q = [float(z) * 1e3 for z in re.findall(r'<[XYZ]>(.*?)</[XYZ]>', w)]
        L = sum(sum((a - b) ** 2 for a, b in zip(q[i:i + 3], q[i + 3:i + 6])) ** .5 for i in range(0, len(q) - 5, 6))
        p = [(nom.get((k, i), i), esp[i] if k == 'PlateData' else pared(bar.get(nom.get((k, i)), '?'), n)) for k, i in re.findall(r'<TypeName>(\w+)</TypeName>\s*<Id>(\d+)</Id>', re.search(r'<ConnectedParts>.*?</ConnectedParts>', w, re.S)[0])]
        W.append(dict(n=n, g=float(re.search(r'<Thickness>(.*?)</Thickness>', w)[1]) * 1e3, tipo=re.search(r'<WeldType>(.*?)</WeldType>', w)[1], L=L, p=p))
    return W


def ops(C):
    for k in KINDS:
        for o in api.req('GET', f'{C}/operations/{k}') or []:
            for r, b in bloques(o): yield k, o, r, b


def cateto(w):
    """Cateto por norma (D-146). Con piezas de mas de 6,5 mm queda el de diseno: 6 mm, u 8 mm donde bridas.py lo pone."""
    e = min(x for _, x in w['p'] if x) if any(x for _, x in w['p']) else 99
    if any(x is None for _, x in w['p']): raise ValueError(f"{w['n']}: falta el espesor de {w['p']}")
    if e <= 6.5: return min(e, 6.35)
    return round(w['g'] / api.GARG, 2) if abs(w['g'] - 6) > .01 and abs(w['g'] - 8) > .01 else round(w['g'], 2)      # 6 y 8 son catetos cargados como garganta


def aplicar(P, C):
    """Escribe la garganta de cada cordon y la relee. Devuelve {cateto: cantidad}."""
    W = {w['n']: w for w in leer(P, C) if w['tipo'] not in ('Contact', 'Bevel', 'CJP')}; n = collections.Counter()
    for q in api.req('GET', C + '/operations/weld'):
        if not q['active'] or q['name'] not in W: continue
        c = cateto(W[q['name']]); q['weld']['size'] = c / 1e3 * api.GARG; r = api.req('PUT', C + '/operations/weld', q); n[c] += 1
        assert r['addedWithoutIssues'], (q['name'], r['issues'])
        W[q['name']]['c'] = c
    sec = {c['id']: c['name'] for c in api.req('GET', P + '/materials/cross-sections')}; bar = {m['id']: sec[m['crossSectionId']] for m in api.req('GET', C + '/members')}
    x = api.req('GET', C + '/export-iom', raw=True).decode('utf-8-sig'); esp = {}; ops_ = {o['id']: o['name'] for o in api.req('GET', C + '/operations')}
    for d in re.findall(r'<PlateData>.*?</PlateData>', x, re.S): k = re.search(r'<Name>(.*?)</Name>', d)[1]; esp[k] = min(esp.get(k, 99), float(re.search(r'<Thickness>(.*?)</Thickness>', d)[1]) * 1e3)
    for q in api.req('GET', C + '/operations/cut'):                       # extremos de barra soldados: el cordon va en el recorte, no en una operacion propia
        B = [q[k] for k in ('websWeld', 'flangesWeld') if q.get(k) and q[k].get('type') not in (None, 'noWeld') and q[k].get('size')]
        if not q['active'] or not B or q['name'] == 'Tapa Redler': continue      # tramo macizo auxiliar que mete la fuerza del pasador: no es un cordon real
        e = [pared(bar[q[k]['memberId']], 'Web') for k in ('member', 'cutBy') if q[k]['kind'] == 'member']; assert None not in e and e, (q['name'], e)
        if q['cutBy']['kind'] != 'member':                                  # chapa que recibe el extremo
            k = ops_.get(q['cutBy'].get('operationId')); assert k in esp, (q['name'], 'no se encuentra la chapa del recorte', q['cutBy'], k); e.append(esp[k])
        c = round(min(e + [6.35]), 2)
        for b in B: b['size'] = c / 1e3 * api.GARG
        r = api.req('PUT', C + '/operations/cut', q); n['extremo', c] += 1; assert r['addedWithoutIssues'], (q['name'], r['issues'])
        z = next(o for o in api.req('GET', C + '/operations/cut') if o['id'] == q['id']); assert all(abs(z[k]['size'] - c / 1e3 * api.GARG) < 1e-5 for k in ('websWeld', 'flangesWeld') if q.get(k) and q[k].get('size'))
    for w in leer(P, C):
        if w['n'] in W: assert abs(w['g'] - W[w['n']].get('c', -1) * api.GARG) < .02, ('garganta sin aplicar', w['n'], w['g'], W[w['n']].get('c'))
    return dict(n)


if __name__ == '__main__':
    sys.stdout.reconfigure(errors='replace')
    for f in sys.argv[1:]:
        pid = api.abrir(f); P = f'/projects/{pid}'; C = f"{P}/connections/{api.req('GET', P + '/connections')[0]['id']}"; W = leer(P, C); O = {o['name']: b for k, o, r, b in ops(C) if k == 'weld'}
        print('#', os.path.basename(f), len(W), 'cordones;', len(O), 'operaciones; sin operacion:', sum(w['n'] not in O for w in W))
        for k, n in collections.Counter((w['tipo'][:9], round(w['g'], 2), tuple(sorted((e or 0) for _, e in w['p']))) for w in W).items(): print('  ', n, *k, next(w['n'][:40] for w in W if (w['tipo'][:9], round(w['g'], 2), tuple(sorted((e or 0) for _, e in w['p']))) == k))
        api.cerrar(pid)
