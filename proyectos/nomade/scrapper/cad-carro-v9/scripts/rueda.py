"""Rueda y accionamiento (origen: eje de la rueda, centro del riel). Cada pieza torneada: contorno del maestro convertido y girado alrededor del eje de la rueda."""
exec(open(os.path.join(os.path.dirname(LIB), 'perfiles.py'), encoding='utf-8').read().split("if __name__")[0], globals())
GR = dict(R93=93.)
HIJ = lambda n: f'{n:g}'
AG6 = [(93 * math.cos(math.radians(a_)), 93 * math.sin(math.radians(a_))) for a_ in range(0, 360, 60)]
M10P = [(52.5 * math.cos(math.radians(a_)), 52.5 * math.sin(math.radians(a_))) for a_ in (45, 135, 225, 315)]


def grilla(P): return {HIJ(round(v, 4)): float(round(v, 4)) for v in sorted(set(P))}


def m_frente(doc):
    """Agujeros y chavetero de la rueda, vistos por la punta del eje."""
    cir = {**{f'A{i}': (x, y, 13.5) for i, (x, y) in enumerate(AG6)}, **{f'E{i}': (x, y, 8.5) for i, (x, y) in enumerate(M10P)}, 'Punta': (0., 0., 14.)}
    U, V = {'Eje': 0., 'Chavetero -': -11., 'Chavetero +': 11.}, {'Eje': 0., 'Chavetero alto': 47.9}
    n = lambda D, pre, v: next((k for k, w in D.items() if abs(w - v) < 1e-6), None) or D.setdefault(f'{pre} {v:.4g}', v)
    C = {}
    for k, (x, y, dia) in cir.items():
        for D, pre, v in ((U, 'x', x), (V, 'y', y)):
            if not any(abs(w - v) < 1e-6 for w in D.values()): D[f'{pre} {v:.4g}'] = v
        C[k] = (next(q for q, w in U.items() if abs(w - x) < 1e-6), next(q for q, w in V.items() if abs(w - y) < 1e-6), dia)
    MA['frente'] = maestro(doc, GR, 'Maestro agujeros del cabezal', 0, U, V, {'Chavetero': rec('Chavetero -', 'Chavetero +', 'Eje', 'Chavetero alto')}, C)


def m_chavetas(doc):
    MA['chavetas'] = maestro(doc, GR, 'Maestro chavetas', 1, {'Eje': 0., 'Reductor -': -7., 'Reductor +': 7.}, {'Rueda -': -17., 'Rueda +': 17., 'Reductor z-': 281.4, 'Reductor z+': 356.4},
                             {'Reductor': rec('Reductor -', 'Reductor +', 'Reductor z-', 'Reductor z+')}, ranuras={'Rueda': ('Eje', 'Rueda -', 'Rueda +', 22.)})


def m_perfil(doc, k):
    P = PERFIL[k]; U, V = grilla(z for z, _ in P), grilla(r_ for _, r_ in P); V = {**({'Eje': 0.}), **{n: v for n, v in V.items() if v}}
    nv = lambda v: 'Eje' if v == 0 else HIJ(round(v, 4))
    MA[k] = maestro(doc, GR, f'Maestro {k}', 2, {'z ' + n: v for n, v in U.items()}, {(n if n == 'Eje' else 'r ' + n): v for n, v in V.items()}, {'Perfil': [('z ' + HIJ(round(z, 4)), 'Eje' if r_ == 0 else 'r ' + nv(r_)) for z, r_ in P]})


def nueva(doc, k, ruta, G_):
    """Pieza vacía en el origen del ensamble, lista para editar en contexto."""
    p = como('IModelDoc2', sw.NewDocument(sw.GetUserPreferenceStringValue(8), 0, 0, 0)); p.Extension.SetUserPreferenceInteger(cp.UNIDADES, 0, cp.MMGS); como('IConfiguration', p.GetActiveConfiguration()).Name = k
    p.Extension.SaveAs3(ruta, 0, 1, None, None, 0, 0); assert os.path.exists(ruta), ruta
    return insertar(doc, ruta, (0, 0, 0), G_, k), p


def convertir(doc, c, p, plano, M, ids, nombre, aux=()):
    """Croquis de la pieza hecho con entidades del maestro; `aux` quedan como líneas auxiliares."""
    antes = set(croquis_de(p)); como('IFeature', c.FeatureByName(planos(p)[plano].Name)).Select2(False, 0); doc.SketchManager.InsertSketch(True)
    for grupo, es_aux in ((ids, False), (aux, True)):
        if not grupo: continue
        ya = {(x.GetType(), *x.GetID()) for x in (como('ISketchSegment', q) for q in cp.croquis_activo(doc).GetSketchSegments() or ())}; doc.ClearSelection2(True)
        for i in grupo:
            for s_ in segs(doc, M, i): assert s_.Select4(True, None), (nombre, i)
        assert doc.SketchManager.SketchUseEdge3(False, False), nombre
        if es_aux:
            for x in (como('ISketchSegment', q) for q in cp.croquis_activo(doc).GetSketchSegments()):
                if (x.GetType(), *x.GetID()) not in ya: x.ConstructionGeometry = True
    st = cp.croquis_activo(doc).GetConstrainedStatus(); assert st == 3, (nombre, 'estado', st); doc.SketchManager.InsertSketch(True); doc.ClearSelection2(True)
    f, = [f for n, f in croquis_de(p).items() if n not in antes]; f.Name = nombre


# código: (croquis extra [(plano, maestro, ids, nombre, aux)], volumen del paquete)
AGU = (0, 'frente', (), 'Centros', [f'A{i}' for i in range(6)])
TOR = {'RU1': ([(0, 'frente', ('Chavetero',), 'Chavetero', ()), (0, 'frente', (), 'Centros', [f'E{i}' for i in range(4)])], 2327415), 'EJ1': ([(1, 'chavetas', ('Rueda',), 'Chavetero rueda', ()), (1, 'chavetas', ('Reductor',), 'Chavetero reductor', ()), (0, 'frente', (), 'Centros', ['Punta'])], 1551759),
       'EJ2': ([(1, 'chavetas', ('Rueda',), 'Chavetero rueda', ()), (0, 'frente', (), 'Centros', ['Punta'])], 1020499), 'AL1': ([AGU], 520026), 'TP1': ([AGU], 392861), 'TP2': ([AGU], 352309), 'TP3': ([AGU], 383430), 'CQ1': ([], 24567), 'CQ2': ([], 240332)}


def tornear(doc, k, dir_, pre='10.04.02.04'):
    t = time.time(); f_ = os.path.join(dir_, f'{pre} - {k}.SLDPRT'); c = next((x for x in map(lambda x: como('IComponent2', x), como('IAssemblyDoc', doc).GetComponents(True)) if x.Name2 == f'{pre} - {k}-1'), None)
    if c is None: m_perfil(doc, k); c, p = nueva(doc, k, f_, GR)
    else: p = como('IModelDoc2', sw.OpenDoc6(f_, 1, 1, '', 0, 0)[0]); sw.ActivateDoc3(doc.GetTitle(), False, 2, 0); ocultar()         # ya insertada: se rehace en su lugar
    asm = como('IAssemblyDoc', doc)
    doc.ClearSelection2(True); c.Select4(False, None, False); asm.EditPart2(True, False, 0); convertir(doc, c, p, 2, MA[k], ('Perfil',), 'Contorno', ('V:Eje',))
    for pl, ma, ids, n, aux in TOR[k][0]: convertir(doc, c, p, pl, MA[ma], ids, n, aux)
    asm.EditAssembly(); sw.ActivateDoc3(p.GetTitle(), False, 2, 0); ocultar(); f = oper(p, 'Contorno'); p.ClearSelection2(True); f.Select2(False, 0)
    ej, = [x for x in (como('ISketchSegment', q) for q in como('ISketch', f.GetSpecificFeature2()).GetSketchSegments()) if x.ConstructionGeometry]
    sd = como('ISelectData', como('ISelectionMgr', p.SelectionManager).CreateSelectData()); sd.Mark = 16; assert ej.Select4(True, sd)
    x = p.FeatureManager.FeatureRevolve2(True, True, False, False, False, False, 0, 0, 2 * math.pi, 0, False, False, 0, 0, 0, 0, 0, True, True, True); assert x is not None, (k, 'giro'); como('IFeature', x).Name = 'Torneado'
    print(k, 'torneado', round(vol(p), 1), round(pappus(PERFIL[k]), 1), errores(p), round(time.time() - t, 1), 's'); assert abs(vol(p) / pappus(PERFIL[k]) - 1) < 1e-4, k
    return c, p


def cortar(p, croquis, nombre, desde=None):
    """Corte pasante a los dos lados; con `desde` (mm), sólo del plano desplazado hacia +y."""
    f = oper(p, croquis); p.ClearSelection2(True); f.Select2(False, 0); a_ = (True, True, True, True, False)
    if desde is None: x = p.FeatureManager.FeatureCut4(False, False, False, 1, 1, 0, 0, False, False, False, False, 0, 0, False, False, False, False, False, *a_, 0, 0, False, False)
    else:
        cy_ = lambda: como('IMassProperty', p.Extension.CreateMassProperty()).CenterOfMass[1]; y0 = cy_()
        for dir_ in (False, True):                                  # el sentido bueno saca material de arriba: baja el centro de gravedad
            p.ClearSelection2(True); f.Select2(False, 0); x = p.FeatureManager.FeatureCut4(True, False, dir_, 1, 0, 0, 0, False, False, False, False, 0, 0, False, False, False, False, False, *a_, 3, MM(desde), False, False)
            if x is None: continue
            if cy_() < y0: break
            p.ClearSelection2(True); como('IFeature', x).Select2(False, 0); p.Extension.DeleteSelection2(0); x = None
    assert x is not None, (nombre, 'corte'); como('IFeature', x).Name = nombre


def radios_eje(p, k, r_=1.5):
    """S-CR48: R1.5 en los rincones de los cambios de diámetro (no en las ranuras de los anillos)."""
    P, L = PERFIL[k], []
    for i in range(1, len(P) - 1):
        (za, ra), (z, r1), (zb, rb) = P[i - 1], P[i], P[i + 1]
        if za == z and zb != z and ra > r1 > 0: L.append((z, r1))
        if za != z and zb == z and rb > r1 > 0: L.append((z, r1))
    L = [x for x in L if x[1] != 38.25]; p.ClearSelection2(True); n = 0
    for b in como('IPartDoc', p).GetBodies2(0, False):
        for e in como('IBody2', b).GetEdges():
            e = como('IEdge', e); u = como('ICurve', e.GetCurve())
            if u.IsCircle():
                q = u.CircleParams
                if abs(abs(q[5]) - 1) < 1e-9 and any(abs(q[2] * 1000 - z) < 1e-4 and abs(q[6] * 1000 - r1) < 1e-4 for z, r1 in L): n += como('IEntity', e).Select4(True, None)
    v0 = vol(p); f = p.FeatureManager.FeatureFillet3(195, MM(r_), 0, 0, 0, 0, 0, *[None] * 7); assert f is not None, (k, 'radios', L); como('IFeature', f).Name = 'Radios S-CR48'
    print(k, 'radios R1.5 en', L, 'aristas', n, 'agregan', round(vol(p) - v0, 1), 'mm³')


CHAF = {'RU1': (35., 42.5), 'CQ2': (88.4, 30.)}          # borde (z, radio) que apoya contra un hombro del eje: chaflán 2 × 45°


def chaflan_borde(p, z, r_, c_=2.):
    p.ClearSelection2(True); n = 0
    for b in como('IPartDoc', p).GetBodies2(0, False):
        for e in como('IBody2', b).GetEdges():
            e = como('IEdge', e); u = como('ICurve', e.GetCurve())
            if u.IsCircle() and abs(u.CircleParams[2] * 1000 - z) < 1e-3 and abs(u.CircleParams[6] * 1000 - r_) < 1e-3: n += como('IEntity', e).Select4(True, None)
    v0 = vol(p); f = p.FeatureManager.InsertFeatureChamfer(4, 1, MM(c_), math.radians(45), 0, 0, 0, 0); assert f is not None and n, ('chaflán', n); como('IFeature', f).Name = 'Chaflán del hombro'; print('chaflán', n, 'aristas, saca', round(v0 - vol(p), 1))


def terminar_torno(p, k):
    """Agujeros, chaveteros y radios. Devuelve el volumen antes de los radios, que es el que compara con el paquete."""
    sw.ActivateDoc3(p.GetTitle(), False, 2, 0); ocultar(); a6 = [f'A{i}' for i in range(6)]
    if k in ('AL1', 'TP1', 'TP2', 'TP3'): taladrar(p, k, 0, 'Paso de los M12', 'paso', 'M12', 13.5, a6, 2, 0, 0, 'Centros', -1 if k in ('AL1', 'TP1') else 1)
    if k == 'RU1': cortar(p, 'Chavetero', 'Chavetero 22'); taladrar(p, k, 0, 'Roscas M10 del extractor', 'rosca', 'M10', 8.5, [0] * 4, 2, 25., 25., 'Centros', -1)
    if k in ('EJ1', 'EJ2'):
        cortar(p, 'Chavetero rueda', 'Chavetero 22 P9', 33.5)
        if k == 'EJ1': cortar(p, 'Chavetero reductor', 'Chavetero 14 P9', 19.5); taladrar(p, k, 0, 'Rosca M16 punta del motor', 'rosca', 'M16', 14., [0], 2, 40., 35., 'Centros', 1)
        taladrar(p, k, 0, 'Rosca M16 punta de la vía', 'rosca', 'M16', 14., [0], 2, 35., 35., 'Centros', -1)
    if k in CHAF: chaflan_borde(p, *CHAF[k])
    v, v0 = vol(p), TOR[k][1]; print(k, v, v0, f'{(v / v0 - 1) * 100:+.3f} %', errores(p))
    if k in ('EJ1', 'EJ2'): radios_eje(p, k)
    assert p.Save3(1, 0, 0)[0], k                                   # guardar el ensamble en silencio no guarda las piezas
    return v


EJE_X = (0, 0, 1, 1, 0, 0, 0, 1, 0)            # pieza con su eje en X: queda a lo largo del eje de la rueda, su Y hacia +x y su Z hacia arriba
EJE_X_IZQ = (0, 0, -1, -1, 0, 0, 0, 1, 0)      # lo mismo, girado 180° alrededor de la vertical
MZ, TODAS = ('Motriz', 'Motriz izquierda'), ('Motriz', 'Motriz izquierda', 'Libre')


def armar_rueda(doc):
    """Repetidas y comerciales; devuelve {componente: configuraciones}."""
    q = lambda k: os.path.join(DR, f'10.04.02.04 - {k}.SLDPRT'); r = {PT[k][0].Name2: z for k, z in (('RU1', TODAS), ('AL1', TODAS), ('TP1', TODAS), ('CQ1', TODAS), ('CH1', TODAS), ('EJ1', MZ), ('CQ2', MZ), ('CH2', MZ), ('TP2', MZ), ('EJ2', ('Libre',)), ('TP3', ('Libre',)))}
    # retenes: la cara cerrada (x = 0) mira a la suciedad: a la rueda en los alojamientos, al motor en la tapa
    for n, f, pos, R, z in (('AL1 motor', q('AL1'), (0, 0, 0), GIRADO, TODAS), ('Rodamiento vía', CO + r'\SKF\SKF 22216 E.SLDPRT', (0, 0, Z_SEE), EJE_X, TODAS), ('Rodamiento motor', CO + r'\SKF\SKF 22216 E.SLDPRT', (0, 0, Z_RE), EJE_X, TODAS),
                            ('Retén vía', CO + r'\SKF\SKF 90X110X10 HMSA10 RG.SLDPRT', (0, 0, -41.4), EJE_X_IZQ, TODAS), ('Retén rueda', CO + r'\SKF\SKF 90X110X10 HMSA10 RG.SLDPRT', (0, 0, 41.4), EJE_X, TODAS),
                            ('Retén motor', CO + r'\SKF\SKF 90X110X10 HMSA10 RG.SLDPRT', (0, 0, 105.), EJE_X_IZQ, MZ), ('KL2 derecha', CO + r'\LENTAX\LENTAX KL2 90 L PH H1a.SLDPRT', (0, 0, 261.4), EJE_X, ('Motriz',)), ('KL2 izquierda', CO + r'\LENTAX\LENTAX KL2 90 L PH H1a.SLDPRT', (0, 0, 261.4), EJE_X_IZQ, ('Motriz izquierda',))):
        r[insertar(doc, f, pos, GR, n, R=R).Name2] = z
    return r


def configurar(doc, por, cfgs):
    """Suprime en cada configuración lo que no lleva."""
    for cf in cfgs:
        doc.ShowConfiguration2(cf)
        for x in [como('IComponent2', q) for q in como('IAssemblyDoc', doc).GetComponents(True)]: x.SetSuppression2(2 if cf in por[x.Name2] else 0)
