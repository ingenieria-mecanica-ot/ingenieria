"""Grabado del código en una chapa (GRA-1 a GRA-6): Mark Pro negrita, 1 mm, en zona libre de agujeros, paralelo al lado largo."""


def zona(cara, eje, bx, w, h, libre):
    """Centro y dirección de un rectángulo w×h (más `libre` alrededor) que entra en la cara, lo más cerca posible del centro de la chapa."""
    ej = [i for i in range(3) if i != eje]; ej.sort(key=lambda i: bx[i + 3] - bx[i], reverse=True); c0 = [(bx[i] + bx[i + 3]) / 2 for i in range(3)]; ya = {}

    def en(u, v):
        k = (round(u, 5), round(v, 5))
        if k not in ya:
            q = [0] * 3; q[eje] = cara_z; q[ej[0]], q[ej[1]] = u, v; r = cara.GetClosestPointOn(*q); ya[k] = math.dist(r[:3], q) < 1e-6
        return ya[k]
    cara_z = cara.GetBox()[eje]; L, H = [bx[i + 3] - bx[i] for i in ej]
    if L > 1: c0[ej[0]] = bx[ej[0]] + .1 * L; L *= .2                 # chapa larga del cajón: cerca del extremo, lejos del momento máximo
    paso = max(.004, H / 24); cand = []
    for i in range(-int(L / 2 / paso), int(L / 2 / paso) + 1):
        for j in range(-int(H / 2 / paso), int(H / 2 / paso) + 1): cand.append((math.hypot(i, j), i * paso, j * paso))
    for _, du, dv in sorted(cand):
        u, v = c0[ej[0]] + du, c0[ej[1]] + dv; a, b = w / 2 + libre, h / 2 + libre
        if en(u, v) and all(en(u + x * a, v + y * b) for x in (-1, 1) for y in (-1, 1)) and all(en(u + x * a, v + y * b) for x in (-1, -.5, 0, .5, 1) for y in (-1, 0, 1)):
            q = [0] * 3; q[eje] = cara_z; q[ej[0]], q[ej[1]] = u, v; return q, ej[0]
    return None


def grabar(p, codigo, alto=12., lado=1):
    """`lado`: cara del lado + o − del espesor. Devuelve el volumen sacado (mm³)."""
    sw.ActivateDoc3(p.GetTitle(), False, 2, 0); ocultar(); b, = como('IPartDoc', p).GetBodies2(0, False); b = como('IBody2', b); bx = b.GetBodyBox(); eje = min(range(3), key=lambda i: bx[i + 3] - bx[i]); mejor = None
    for f in b.GetFaces():
        f = como('IFace2', f); s = como('ISurface', f.GetSurface())
        if s.IsPlane() and abs(abs(f.Normal[eje]) - 1) < 1e-6 and f.Normal[eje] * lado > 0 and (mejor is None or f.GetArea() > mejor.GetArea()): mejor = f
    for h in (alto, 10., 8.):
        z = zona(mejor, eje, bx, h * .8 * len(codigo) / 1000, h / 1000, .004)
        if z: break
    assert z, (codigo, 'sin lugar para el grabado'); c, el = z; v0 = vol(p); antes = set(croquis_de(p)); ext = p.Extension
    p.ClearSelection2(True); como('IEntity', mejor).Select4(False, None); p.SketchManager.InsertSketch(True); k = Croquis(p); Tm = mxs(p); T = lambda q: Tm(*[v * 1000 for v in q])
    m = h * .4 * len(codigo) / 1000; q0, q1 = list(c), list(c); e2 = next(i for i in range(3) if i not in (eje, el))
    P0, P1 = (T(q) for q in (q0, q1)); d = [T([c[i] + (.001 if i == el else 0) for i in range(3)])[j] - P0[j] for j in (0, 1)]; n = math.hypot(*d); d = [x / n for x in d]
    if d[0] < -.5 or (abs(d[0]) < .5 and d[1] < 0): d = [-x for x in d]                       # se lee de izquierda a derecha o de abajo hacia arriba
    nn = (-d[1], d[0]); M = 1000 * m; H = h / 2; A = [P0[j] - d[j] * M - nn[j] * H for j in (0, 1)]; B = [P0[j] + d[j] * M - nn[j] * H for j in (0, 1)]
    g_ = k.linea(A, B, aux=True); k.rel('sgHORIZONTAL2D' if abs(d[0]) > .5 else 'sgVERTICAL2D', g_)
    a_, O = k.ini(g_), type('Origen', (), {'Select4': lambda _, mas, dato: ext.SelectByID2('Point1@Origin', 'EXTSKETCHPOINT', 0, 0, 0, mas, 0, None, 0)})()
    for nombre, cosas, metodo, valor in (('Largo guía', (g_,), 'AddDimension2', 2 * M), ('Guía X', (a_, O), 'AddHorizontalDimension2', A[0]), ('Guía Y', (a_, O), 'AddVerticalDimension2', A[1])):
        if len(cosas) == 2 and abs(valor) < 1e-6: k.rel('sgVERTPOINTS2D' if 'X' in nombre else 'sgHORIZPOINTS2D', a_, O); continue
        k.cota(nombre, abs(valor), (A[0] + 5, A[1] - 5), *cosas, metodo=metodo)
    p.ClearSelection2(True); g_.Select4(False, None); t = p.InsertSketchText(P0[0] / 1000, P0[1] / 1000, 0, codigo, 1, 0, 0, 100, 100); assert t is not None, (codigo, 'texto'); t = como('ISketchText', t)
    tf = como('ITextFormat', t.GetTextFormat()); tf.TypeFaceName = 'Mark Pro'; tf.Bold = True; tf.CharHeight = h / 1000; t.SetTextFormat(False, tf); st = cp.croquis_activo(p).GetConstrainedStatus()
    p.SketchManager.InsertSketch(True); n_, = [x for x in croquis_de(p) if x not in antes]; f = croquis_de(p)[n_]; f.Name = 'Croquis Grabado'; p.ClearSelection2(True); f.Select2(False, 0)
    x = p.FeatureManager.FeatureCut4(True, False, False, 0, 0, MM(1), 0, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 0, 0, False, False); assert x is not None, (codigo, 'corte'); como('IFeature', x).Name = 'Grabado'
    dv = v0 - vol(p); print(codigo, 'alto', h, 'eje', 'xyz'[eje], 'centro', [round(v * 1000, 1) for v in c], 'saca', round(dv, 1), f'({dv / v0 * 100:.2f} %)', errores(p)); assert 20 < dv < 1200, (codigo, dv); return dv
