"""Control de los STEP: cierre del archivo, esquema, sólidos, hojas del árbol y productos, comparado con la copia anterior."""
import re, sys, os, collections
from multiprocessing import Pool
A = 'C:/ingenieria/respaldo-G-20261231-step-10.03/'; N = 'C:/ingenieria/planta-20261230/step-10.03/'
def lee(p):
    if not os.path.exists(p): return None
    s = open(p, encoding='latin-1').read(); s = s.replace('\r', '').replace('\n', '')
    pr = dict(re.findall(r"#(\d+) ?= ?PRODUCT ?\( ?'([^']*)'", s)); f = dict(re.findall(r"#(\d+) ?= ?PRODUCT_DEFINITION_FORMATION\w* ?\([^#]*#(\d+)", s))
    d = {k: pr.get(f.get(v)) for k, v in re.findall(r"#(\d+) ?= ?PRODUCT_DEFINITION ?\( ?'[^']*' ?, ?'[^']*' ?, ?#(\d+)", s)}
    H = collections.defaultdict(list); hijos = set()
    for a, b in re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE ?\([^#]*#(\d+) ?, ?#(\d+)", s): H[a].append(b); hijos.add(b)
    c = collections.Counter()
    def baja(k):
        if k in H: [baja(x) for x in H[k]]
        else: c[d[k]] += 1
    [baja(k) for k in d if k not in hijos]
    return dict(fin=s.rstrip().endswith('END-ISO-10303-21;'), esquema=re.search(r"FILE_SCHEMA ?\(\( ?'([^' ]*)", s)[1], solidos=len(re.findall('= ?(?:MANIFOLD_SOLID_BREP|BREP_WITH_VOIDS)', s)), hojas=sum(c.values()), c=c)
def uno(f):
    v, n = lee(A + f), lee(N + f)
    if n is None: return f + ' FALTA'
    q = n['c'] - v['c']; z = v['c'] - n['c']; clip = {k: x for k, x in n['c'].items() if 'VA 105' in k}
    return f"{f}\n  nuevo {[n[k] for k in ('fin', 'esquema', 'solidos', 'hojas')]} viejo {[v[k] for k in ('fin', 'esquema', 'solidos', 'hojas')]}\n  clip {clip} | colectora {sum(x for k, x in n['c'].items() if 'olectora' in k)}\n  aparece {sum(q.values())} {q.most_common(9)}\n  desaparece {sum(z.values())} {z.most_common(9)}"
if __name__ == '__main__':
    F = [os.path.relpath(os.path.join(a, x), A).replace('\\', '/') for a, _, fs in os.walk(A) for x in fs if x.endswith('.STEP')]
    F = [f for f in F if not sys.argv[1:] or re.search(sys.argv[1], f)]
    with Pool(3) as p: [print(r, flush=True) for r in p.imap(uno, F)]
