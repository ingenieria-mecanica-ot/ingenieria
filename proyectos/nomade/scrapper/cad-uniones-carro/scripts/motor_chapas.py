"""Motor: rehace el contorno de una chapa en contexto y lo ata, por geometría, a los croquis maestros del ensamble.

Se ejecuta dentro de repl.py, después de base_sw.py. Coordenadas en milímetros del ensamble.
"""
import numpy as np

FILAS = []          # una fila por chapa: nombre, cotas antes, cotas ahora, estado, volumen antes y ahora
ATADURAS = {}


def iter_(d):
    f = d.FirstFeature()
    while f:
        f = como('IFeature', f)
        yield f
        f = f.GetNextFeature()


def comp(n):
    return next(c for c in cs if c.Name2.split(' - ')[-1] == n)


def pts(s):
    if s.GetType() == 1:
        o = como('ISketchArc', s)
        return [como('ISketchPoint', p) for p in (o.GetStartPoint2(), o.GetEndPoint2(), o.GetCenterPoint2())]
    o = como('ISketchLine', s)
    return [como('ISketchPoint', p) for p in (o.GetStartPoint2(), o.GetEndPoint2())]


def matriz(A):
    A = np.array(A[:12], float)
    return A[:9].reshape(3, 3), A[9:12] * 1000


class Maestro:
    """Croquis maestro nuevo en un plano del ensamble (0 frente XY, 1 superior XZ, 2 derecho YZ)."""

    def __init__(self, nombre, plano):
        self.n = nombre
        m.ClearSelection2(True)
        planos(m)[plano].Select2(False, 0)
        m.SketchManager.InsertSketch(True)
        self.k = Croquis(m)
        self.R, self.t = matriz(cp.croquis_activo(m).ModelToSketchTransform.ArrayData)
        self.libre = {0: 2, 1: 1, 2: 0}[plano]

    def s(self, *uv):
        """Coordenadas del ensamble (las dos del plano, en orden xyz) -> croquis."""
        p = list(uv)
        p.insert(self.libre, 0.0)
        q = np.array(p) @ self.R + self.t
        return float(q[0]), float(q[1])

    def linea(self, a, b):
        return self.k.linea(self.s(*a), self.s(*b), True)

    def rect(self, a, b):
        """Rectángulo a-b: devuelve [lado v=a1, lado u=b0, lado v=b1, lado u=a0] según las dos coordenadas del plano."""
        L = self.k.contorno([self.linea(*x) for x in (((a[0], a[1]), (b[0], a[1])), ((b[0], a[1]), (b[0], b[1])), ((b[0], b[1]), (a[0], b[1])), ((a[0], b[1]), (a[0], a[1])))])
        for l in L:
            self.recta(l)
        return L

    def recta(self, l):
        a, b = pts(l)
        self.k.rel('sgHORIZONTAL2D' if abs(a.Y - b.Y) < 1e-7 else 'sgVERTICAL2D', l)

    def medio(self, punto, lado):
        self.k.rel('sgATMIDDLE', punto, lado)

    def cota(self, nombre, valor, *cosas):
        """Cota horizontal, vertical o alineada según lo que midan los elementos."""
        P = [p for c in cosas for p in (pts(c)[:2] if hasattr(c, 'ConstructionGeometry') else [c])]
        xs, ys = [p.X * 1000 for p in P], [p.Y * 1000 for p in P]
        x, y = sum(xs) / len(xs), sum(ys) / len(ys)
        dx, dy = max(xs) - min(xs), max(ys) - min(ys)
        if len(cosas) == 1:
            met = D
        elif any(hasattr(c, 'ConstructionGeometry') for c in cosas):
            l = next(c for c in cosas if hasattr(c, 'ConstructionGeometry'))
            a, b = pts(l)[:2]
            met = V if abs(a.Y - b.Y) < 1e-7 else H
        else:
            met = H if abs(dx - valor) < abs(dy - valor) else V
        self.k.cota(nombre, valor, (x + 12, y + 12), *cosas, metodo=met)

    def cerrar(self):
        st = self.k.estado()
        m.SketchManager.AddToDB = False
        cp.cerrar_croquis(m, self.n)
        print('MAESTRO', self.n, 'estado', st)
        if st != 3:
            raise RuntimeError(f'{self.n}: no quedó definido ({st})')


def reabrir(nombre, plano):
    M = Maestro.__new__(Maestro)
    M.n = nombre
    m.ClearSelection2(True)
    oper(m, nombre).Select2(False, 0)
    m.EditSketch()
    M.k = Croquis(m)
    M.R, M.t = matriz(cp.croquis_activo(m).ModelToSketchTransform.ArrayData)
    M.libre = {0: 2, 1: 1, 2: 0}[plano]
    return M


def cerrar_reabierto(M):
    st = M.k.estado()
    m.SketchManager.AddToDB = False
    m.SketchManager.InsertSketch(True)
    print('MAESTRO', M.n, 'estado', st)
    if st != 3:
        raise RuntimeError(f'{M.n}: no quedó definido ({st})')


def maestros():
    """Líneas, arcos y puntos de todos los croquis maestros, en coordenadas del ensamble."""
    L, A, Q = [], [], []
    for f in iter_(m):
        if f.GetTypeName2() != 'ProfileFeature' or not f.Name.startswith(('Maestro', 'Croquis maestro')):
            continue
        s = como('ISketch', f.GetSpecificFeature2())
        R, t = matriz(s.ModelToSketchTransform.ArrayData)
        a = lambda p: (np.array([p.X, p.Y, p.Z]) * 1000 - t) @ R.T
        for q in map(lambda q: como('ISketchSegment', q), s.GetSketchSegments() or ()):
            (A if q.GetType() == 1 else L).append((f.Name, q, [a(p) for p in pts(q)]))
        Q += [(f.Name, q, a(q)) for q in map(lambda q: como('ISketchPoint', q), s.GetSketchPoints2() or ())]
    return L, A, Q


def anillo(seg):
    """Ordena los segmentos del contorno viejo y devuelve lados rectos y radios: [(a, b, radio del rincón siguiente)]."""
    seg = [(q[0], q[2]) for q in seg if not q[1]]
    r = [seg.pop(0)]
    fin = r[0][1][1]
    while seg:
        i = next(i for i, (_, p) in enumerate(seg) if min(math.dist(p[0], fin), math.dist(p[1], fin)) < 1e-3)
        t, p = seg.pop(i)
        if math.dist(p[1], fin) < 1e-3:
            p = [p[1], p[0], *p[2:]]
        r.append((t, p))
        fin = p[1]
    return r


def poligono(seg):
    """Vértices virtuales (sin redondeos) y radio de cada uno; None si el contorno tiene un lóbulo entre rectas paralelas."""
    r = anillo(seg)
    while r[0][0] != 0 or (r[-1][0] == 0 and r[0][0] == 0 and False):
        r.append(r.pop(0))
    rectas = [(i, p) for i, (t, p) in enumerate(r) if t == 0]
    V_, rad = [], []
    for j, (i, p) in enumerate(rectas):
        i2, p2 = rectas[(j + 1) % len(rectas)]
        medio = r[i + 1] if i + 1 < len(r) else None
        if medio and medio[0] == 1:
            d1, d2 = np.subtract(p[1], p[0]), np.subtract(p2[1], p2[0])
            u = np.linalg.solve(np.array([d1, -d2]).T, np.subtract(p2[0], p[0]))[0]
            V_.append(tuple(np.add(p[0], u * d1)))
            rad.append(math.dist(medio[1][0], medio[1][2]))
        else:
            V_.append(tuple(p[1]))
            rad.append(0.0)
    return V_, rad


def redondeo(A, P_, B, r):
    u = lambda p, q: ((q[0] - p[0]) / math.dist(p, q), (q[1] - p[1]) / math.dist(p, q))
    a_, b_ = u(P_, A), u(P_, B)
    med = math.acos(a_[0] * b_[0] + a_[1] * b_[1]) / 2
    d, e = r / math.tan(med), r / math.sin(med)
    h = (a_[0] + b_[0], a_[1] + b_[1])
    n = math.hypot(*h)
    s = 1 if (P_[0] - A[0]) * (B[1] - P_[1]) - (P_[1] - A[1]) * (B[0] - P_[0]) > 0 else -1
    return (P_[0] + a_[0] * d, P_[1] + a_[1] * d), (P_[0] + h[0] / n * e, P_[1] + h[1] / n * e), (P_[0] + b_[0] * d, P_[1] + b_[1] * d), s


def leer(sk):
    return [(q.GetType(), q.ConstructionGeometry, [(p.X * 1000, p.Y * 1000) for p in pts(q)]) for q in map(lambda q: como('ISketchSegment', q), sk.GetSketchSegments() or ())]


def ncotas(f):
    n, dd = 0, f.GetFirstDisplayDimension()
    while dd:
        n, dd = n + 1, f.GetNextDisplayDimension(dd)
    return n


def chapa(nombre, vivas=False, extra=None, nombres_radio=('Radio', 'Radio 2', 'Radio 3'), ver=False):
    """Rehace el contorno. vivas: True (todas), o función(vértice en el ensamble) -> bool."""
    c = comp(nombre)
    pm = como('IModelDoc2', c.GetModelDoc2())
    op = oper(pm, 'Contorno')
    sk = como('ISketch', op.GetSpecificFeature2())
    n0, v0, viejo = ncotas(op), vol(pm), leer(sk)
    Rs, ts = matriz(sk.ModelToSketchTransform.ArrayData)
    Rc, tc = matriz(c.Transform2.ArrayData)
    aen = lambda p: ((np.array([p[0], p[1], 0.0]) - ts) @ Rs.T) @ Rc + tc      # croquis de la pieza -> ensamble
    den = lambda q: ((np.array(q) - tc) @ Rc.T) @ Rs + ts                      # ensamble -> croquis de la pieza
    V_, rad = poligono(viejo)
    rad = [0.0 if (vivas is True or (callable(vivas) and vivas(aen(p)))) else r for p, r in zip(V_, rad)]
    ML, MA, MP = maestros()
    ML = [(n, q, [den(p) for p in P]) for n, q, P in ML]
    MP = [(n, q, den(p)) for n, q, p in MP]
    MA = [(q, [den(p)[:2] for p in P]) for _, q, P in MA]
    if ver:
        print([tuple(np.round(aen(p), 2)) for p in V_], rad)
    editar(c, 'Contorno')
    k, n = Croquis(m), len(V_)
    F_ = [redondeo(V_[i - 1], V_[i], V_[(i + 1) % n], rad[i]) if rad[i] else None for i in range(n)]
    S, E_, arcos = [], [], []
    for i in range(n):                                   # lado i: del vértice i-1 al i
        a = F_[i - 1][2] if F_[i - 1] else V_[i - 1]
        b = F_[i][0] if F_[i] else V_[i]
        S.append(k.linea(a, b))
        E_.append(len(S) - 1)
        if F_[i]:
            arcos.append((len(S), rad[i]))
            S.append(k.arco(F_[i][1], F_[i][0], F_[i][2], F_[i][3]))
    S = k.contorno(S)
    for i, r in list(arcos):                             # lóbulo: el arco es el círculo del maestro
        ce = [v * 1000 for v in (pts(S[i])[2].X, pts(S[i])[2].Y)]
        c_ = next((q for q, P in MA if math.dist(P[2], ce) < 5e-3 and abs(math.dist(P[0], P[2]) - r) < 5e-3), None)
        if c_ is not None:
            k.rel('sgCORADIAL', S[i], c_)
            arcos.remove((i, r))
    for i, _ in arcos:
        k.rel('sgTANGENT', S[i - 1], S[i])
        k.rel('sgTANGENT', S[i], S[(i + 1) % len(S)])
    grupos = collections.OrderedDict()
    for i, r in arcos:
        grupos.setdefault(round(r, 1), []).append(i)
    atados = []
    for j in range(n):
        a, b = np.array(V_[j - 1]), np.array(V_[j])
        u = (b - a) / np.linalg.norm(b - a)
        nor = np.array([-u[1], u[0]])
        cand = [(q, P) for _, q, P in ML if np.linalg.norm((P[1] - P[0])[:2]) > 1 and all(abs((p[:2] - a) @ nor) < 2e-3 for p in P)]
        if cand:
            k.rel('sgCOLINEAR', S[E_[j]], cand[0][0])
            atados.append(j)
    for j in [j for j in range(n) if j not in atados]:   # lado normal al plano del maestro: pasa por un punto suyo
        a, b = np.array(V_[j - 1]), np.array(V_[j])
        u = (b - a) / np.linalg.norm(b - a)
        q = next((q for _, q, p in MP if abs((p[:2] - a) @ np.array([-u[1], u[0]])) < 2e-3 and -1e-3 <= (p[:2] - a) @ u <= np.linalg.norm(b - a) + 1e-3), None)
        v = [i for i in ((j - 1) % n, (j + 1) % n) if i in atados]
        if q is not None and v:
            k.rel('sgCOINCIDENT', q, S[E_[j]])
            k.rel('sgPERPENDICULAR', S[E_[j]], S[E_[v[0]]])
            atados.append(j)
    L_ = [S[i] for i in E_]
    if extra:
        extra(k, L_, V_, dict(ML=ML, MP=MP, den=den, aen=aen, atados=atados, S=S, arcos=arcos))
    for (r, ids), nom in zip(grupos.items(), nombres_radio):
        for i in ids[1:]:
            k.rel('sgSAMELENGTH', S[ids[0]], S[i])
        r0 = next(x for i, x in arcos if i == ids[0])
        p = F_[[a[0] for a in arcos].index(ids[0])] if False else None
        ce = pts(S[ids[0]])[2]
        k.cota(nom, r0, (ce.X * 1000 + 5, ce.Y * 1000 + 5), S[ids[0]])
    st = k.estado()
    m.SketchManager.AddToDB = False
    m.SketchManager.InsertSketch(True)
    a.EditAssembly() if False else como('IAssemblyDoc', m).EditAssembly()
    m.ForceRebuild3(False)
    salud(pm)
    v1 = vol(pm)
    FILAS.append((nombre.rsplit('-', 1)[0], n0, ncotas(oper(pm, 'Contorno')), st, v0, v1))
    print('CHAPA', nombre, 'lados', n, 'atados', atados, 'estado', st, 'cotas', n0, '->', FILAS[-1][2], 'vol', v0, '->', v1)
    return pm


def punto_m(x, y, z=None, croquis=None, libre=None):
    """Punto de un maestro por coordenadas del ensamble; libre: eje que no se compara."""
    for n, q, p in maestros()[2]:
        if croquis and n != croquis:
            continue
        if all(v is None or abs(p[i] - v) < 2e-3 for i, v in enumerate((x, y, z))):
            return q
    raise RuntimeError(f'sin punto maestro en {x}, {y}, {z}')


def apoyar(nombre, punto, eje=2):
    """Cambia la cota de montaje (Distance) de la chapa por una coincidencia de su plano con un punto del maestro.

    eje: dirección de esa cota en el ensamble (0 x, 1 y, 2 z)."""
    c = comp(nombre)
    antes = list(c.Transform2.ArrayData[:12])
    g = next(f for f in iter_(m) if f.GetTypeName2() == 'MateGroup').GetFirstSubFeature()
    while g:
        g = como('IFeature', g)
        try:
            q = como('IMate2', g.GetSpecificFeature2())
            z = [como('IMateEntity2', q.MateEntity(i)) for i in range(q.GetMateEntityCount())]
        except Exception:
            z = []
        yo = [e for e in z if e.ReferenceComponent and como('IComponent2', e.ReferenceComponent).Name2 == c.Name2]
        if yo and q.Type == 5:
            break
        g = g.GetNextSubFeature()
    viejo = g.Name if g else 'sin cota previa'
    if g:
        m.ClearSelection2(True)
        g.Select2(False, 0)
        m.EditDelete()
    sd = como('ISelectData', como('ISelectionMgr', m.SelectionManager).CreateSelectData())
    sd.Mark = 1
    R = np.abs(np.array(antes[:9]).reshape(3, 3))
    frente = como('IFeature', c.FeatureByName(('Right Plane', 'Top Plane', 'Front Plane')[int(R[:, eje].argmax())]))
    par = planos(m)[{2: 0, 1: 1, 0: 2}[eje]]                   # plano del ensamble normal al mismo eje
    ok = []
    for tipo, otro in ((0, punto), (3, par)):                  # coincidente con el punto; paralelo, para no perder la orientación
        m.ClearSelection2(True)
        s2 = otro.Select4(True, sd) if tipo == 0 else otro.Select2(True, 1)
        ok += [frente.Select2(True, 1), s2]
        r = como('IAssemblyDoc', m).AddMate5(tipo, 2, False, 0, 0, 0, 0, 0, 0, 0, 0, False, False, 0)
        ok.append(r[1] if isinstance(r, tuple) else r)
    m.ForceRebuild3(False)
    des = list(c.Transform2.ArrayData[:12])
    dif = max(abs(x - y) for x, y in zip(antes, des))
    print('APOYO', nombre, viejo, ok, 'corrimiento', round(dif * 1000, 5), 'mm; estado', c.GetConstrainedStatus())


AGUJEROS = []


def puntos_agujeros(nombre):
    """Coordenadas en el ensamble de los puntos de cada croquis de posiciones de la chapa."""
    c = comp(nombre)
    pm = como('IModelDoc2', c.GetModelDoc2())
    Rc, tc = matriz(c.Transform2.ArrayData)
    r = {}
    for f in iter_(pm):
        g = f.GetFirstSubFeature() if f.GetTypeName2() == 'HoleWzd' else None
        while g:
            g = como('IFeature', g)
            if g.Name.startswith('Posiciones'):
                s = como('ISketch', g.GetSpecificFeature2())
                Rs, ts = matriz(s.ModelToSketchTransform.ArrayData)
                r[g.Name] = [((np.array([p.X, p.Y, p.Z]) * 1000 - ts) @ Rs.T) @ Rc + tc for p in map(lambda p: como('ISketchPoint', p), s.GetSketchPoints2())]
            g = g.GetNextSubFeature()
    return r


def agujeros(nombre):
    """Ata los agujeros del Asistente a los puntos del maestro que caen en su eje; informa los que no tienen punto."""
    c = comp(nombre)
    Rc, _ = matriz(c.Transform2.ArrayData)
    en_plano = lambda q, p: np.linalg.norm(((q - p) @ Rc.T)[:2]) < 5e-3
    for croq, Q in puntos_agujeros(nombre).items():
        MP = maestros()[2]
        ref = [next((q for _, q, p in MP if en_plano(x, p)), None) for x in Q]
        if any(r is None for r in ref):
            print('AGUJEROS', nombre, croq, 'sin punto maestro en', [tuple(np.round(x, 3)) for x, r in zip(Q, ref) if r is None])
            continue
        pm, sk, rm, P_, N = posicion(c, croq, None)
        for r in [como('ISketchRelation', r) for r in rm.GetRelations(0) or ()]:
            rm.DeleteRelation(r)
        k = Croquis(m)
        for i, r in enumerate(ref):
            k.rel('sgCOINCIDENT', como('ISketchPoint', sk.GetSketchPoints2()[i]), r)
        st = k.estado()
        m.SketchManager.AddToDB = False
        m.SketchManager.InsertSketch(True)
        como('IAssemblyDoc', m).EditAssembly()
        m.ForceRebuild3(False)
        salud(pm)
        AGUJEROS.append((nombre.rsplit('-', 1)[0], croq, len(N), 0, st))
        print('AGUJEROS', nombre, croq, 'cotas', len(N), '-> 0, estado', st, 'vol', vol(pm))


def contorno_igual(nombre, nombres_radio=('Radio', 'Radio 2', 'Radio 3'), tangentes=()):
    """Como chapa(), para contornos con lóbulos: conserva rectas y arcos, y los ata a rectas y círculos del maestro.

    tangentes: pares (punto del ensamble sobre el arco, línea del maestro) cuando el arco se define por tangencia.
    """
    c = comp(nombre)
    pm = como('IModelDoc2', c.GetModelDoc2())
    op = oper(pm, 'Contorno')
    sk = como('ISketch', op.GetSpecificFeature2())
    n0, v0, r = ncotas(op), vol(pm), anillo(leer(sk))
    while r[0][0]:
        r.append(r.pop(0))
    Rs, ts = matriz(sk.ModelToSketchTransform.ArrayData)
    Rc, tc = matriz(c.Transform2.ArrayData)
    den = lambda q: (((np.array(q) - tc) @ Rc.T) @ Rs + ts)[:2]
    ML, MA, _ = maestros()
    ML = [(q, [den(p) for p in P]) for _, q, P in ML]
    MA = [(q, [den(p) for p in P]) for _, q, P in MA]
    editar(c, 'Contorno')
    k, S = Croquis(m), []
    for i, (t, p) in enumerate(r):
        if t == 0:
            S.append(k.linea(p[0], p[1]))
        else:
            d = np.subtract(r[i - 1][1][1], r[i - 1][1][0])
            u = np.subtract(p[0], p[2])
            S.append(k.arco(p[2], p[0], p[1], 1 if u[0] * d[1] - u[1] * d[0] > 0 else -1))
    S = k.contorno(S)
    grupos = collections.OrderedDict()
    atadas = lob = 0
    for i, (t, p) in enumerate(r):
        if t == 0:
            a_, b_ = map(np.array, p[:2])
            u = (b_ - a_) / np.linalg.norm(b_ - a_)
            nor = np.array([-u[1], u[0]])
            q = next((q for q, P in ML if np.linalg.norm(P[1] - P[0]) > 1 and all(abs((x - a_) @ nor) < 2e-3 for x in P)), None)
            if q is not None:
                k.rel('sgCOLINEAR', S[i], q)
                atadas += 1
            continue
        rad = math.dist(p[0], p[2])
        q = next((q for q, P in MA if math.dist(P[2], p[2]) < 2e-3 and abs(math.dist(P[0], P[2]) - rad) < 2e-3), None)
        tg = [l for x, l in tangentes if abs(math.dist(den(x), p[2]) - rad) < 0.05]
        if q is not None:
            k.rel('sgCORADIAL', S[i], q)
            lob += 1
        else:
            k.rel('sgTANGENT', S[i - 1], S[i])
            k.rel('sgTANGENT', S[i], S[(i + 1) % len(S)])
            if tg:
                k.rel('sgTANGENT', S[i], tg[0])
            else:
                grupos.setdefault(round(rad, 2), []).append(i)
    for (rad, ids), nom in zip(grupos.items(), nombres_radio):
        for i in ids[1:]:
            k.rel('sgSAMELENGTH', S[ids[0]], S[i])
        ce = pts(S[ids[0]])[2]
        k.cota(nom, math.dist(r[ids[0]][1][0], r[ids[0]][1][2]), (ce.X * 1000 + 5, ce.Y * 1000 + 5), S[ids[0]])
    st = k.estado()
    m.SketchManager.AddToDB = False
    m.SketchManager.InsertSketch(True)
    como('IAssemblyDoc', m).EditAssembly()
    m.ForceRebuild3(False)
    salud(pm)
    v1 = vol(pm)
    FILAS.append((nombre.rsplit('-', 1)[0], n0, ncotas(oper(pm, 'Contorno')), st, v0, v1))
    print('CONTORNO', nombre, 'rectas', atadas, 'de', sum(1 for t, _ in r if t == 0), 'lóbulos', lob, 'estado', st, 'cotas', n0, '->', FILAS[-1][2], 'vol', v0, '->', v1)


def atar_sin_redibujar(nombre):
    """Conserva los segmentos (hay operaciones colgadas de sus aristas): quita cotas y ata cada recta a la del maestro."""
    c = comp(nombre)
    pm = como('IModelDoc2', c.GetModelDoc2())
    op = oper(pm, 'Contorno')
    sk = como('ISketch', op.GetSpecificFeature2())
    n0, v0 = ncotas(op), vol(pm)
    Rs, ts = matriz(sk.ModelToSketchTransform.ArrayData)
    Rc, tc = matriz(c.Transform2.ArrayData)
    den = lambda q: (((np.array(q) - tc) @ Rc.T) @ Rs + ts)[:2]
    ML = [(q, [den(p) for p in P]) for _, q, P in maestros()[0]]
    m.ClearSelection2(True)
    c.Select4(False, None, False)
    como('IAssemblyDoc', m).EditPart2(True, False, 0)
    m.ClearSelection2(True)
    como('IFeature', c.FeatureByName('Contorno')).Select2(False, 0)
    m.EditSketch()
    s = cp.croquis_activo(m)
    k = Croquis(m)
    rm = como('ISketchRelationManager', s.RelationManager)
    for r in [como('ISketchRelation', r) for r in rm.GetRelations(0) or ()]:
        if r.GetRelationType() == 1:   # cota
            rm.DeleteRelation(r)
    ata = 0
    for q in [como('ISketchSegment', q) for q in s.GetSketchSegments()]:
        if q.GetType() or q.ConstructionGeometry:
            continue
        a, b = [np.array([p.X, p.Y]) * 1000 for p in pts(q)]
        u = (b - a) / np.linalg.norm(b - a)
        nor = np.array([-u[1], u[0]])
        l = next((l for l, P in ML if np.linalg.norm(P[1] - P[0]) > 1 and all(abs((x - a) @ nor) < 2e-3 for x in P)), None)
        if l is not None:
            k.rel('sgCOLINEAR', q, l)
            ata += 1
    st = k.estado()
    m.SketchManager.AddToDB = False
    m.SketchManager.InsertSketch(True)
    como('IAssemblyDoc', m).EditAssembly()
    m.ForceRebuild3(False)
    salud(pm)
    v1 = vol(pm)
    FILAS.append((nombre.rsplit('-', 1)[0], n0, ncotas(oper(pm, 'Contorno')), st, v0, v1))
    print('ATADA', nombre, 'rectas', ata, 'estado', st, 'cotas', n0, '->', FILAS[-1][2], 'vol', v0, '->', v1)
