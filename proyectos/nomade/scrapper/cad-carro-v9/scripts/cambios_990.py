"""Garra a 990, R12 en TT33, TT36 de 154, tornillo y arandela AR1, y masa del KL2 (D-CR51). Corre después de arranque.py, sobre la testera ya dibujada por los demás scripts."""
DR = os.path.dirname(RL(r'.* - EJ1\.SLDPRT')); HB = r'C:\SOLIDWORKS Data\browser\ISO\bolts and screws\hex bolts and screws'; ZM = (0, 0, -1, 0, 1, 0, 1, 0, 0)
CJ, SM, RA, TE = (doc_de(rf'.* - {n}\.SLDASM') for n in ('Cajón', 'Soporte Motor', 'Rueda y Accionamiento', 'Testera'))


def pon(doc, ruta, pos, nombre, cfg, R):
    y = insertar(doc, ruta, pos, {}, nombre, cfg, R); y.ReferencedConfiguration = cfg; return y


def ecraw(doc, ini, nuevo):
    e = como('IEquationMgr', doc.GetEquationMgr()); i = next(i for i in range(e.GetCount()) if e.Equation(i).startswith(ini)); e._oleobj_.Invoke(e._oleobj_.GetIDsOfNames('Equation'), 0, 4, 0, i, nuevo)


# garra a 990: el cajón arrastra la barra TT20 y los agujeros de TT22 y TT23
sw.ActivateDoc3(CJ.GetTitle(), False, 2, 0); ocultar(); poner(CJ, 'XG', 990.)
for c in ('Libre', 'Motriz'): CJ.ShowConfiguration2(c); CJ.ForceRebuild3(False); assert not errores(CJ)
g = doc_de(r'.* - TT20\.SLDPRT'); sw.ActivateDoc3(g.GetTitle(), False, 2, 0)
for n in ('Grabado', 'Croquis Grabado'): g.ClearSelection2(True); oper(g, n).Select2(False, 0); assert g.Extension.DeleteSelection2(0)     # el grabado está acotado al origen: se rehace
grabar(g, 'TT20')
# suplemento TT36 de 154
sw.ActivateDoc3(SM.GetTitle(), False, 2, 0)
for n, s in (('Sup bajo', '-1 * ( -77.0mm )'), ('Sup alto', '( 77.0mm )')): ecraw(SM, f'"{n}@Maestro cara vertical"', f'"{n}@Maestro cara vertical" = {s}')
for c in SM.GetConfigurationNames(): SM.ShowConfiguration2(c); SM.ForceRebuild3(False); assert not errores(SM)
# R12 en las dos puntas donde el Ø230 corta el borde de arriba de TT33
p = doc_de(r'.* - TT33\.SLDPRT'); sw.ActivateDoc3(p.GetTitle(), False, 2, 0); fd = como('ISimpleFilletFeatureData2', p.FeatureManager.CreateDefinition(1)); fd.Initialize(0); fd.DefaultRadius = .012; p.ClearSelection2(True); n = 0
for b in como('IPartDoc', p).GetBodies2(0, False):
    for x in como('IBody2', b).GetEdges():
        x = como('IEdge', x); v = [como('IVertex', q).GetPoint() for q in (x.GetStartVertex(), x.GetEndVertex()) if q]
        if len(v) == 2 and v[0][0] * v[1][0] > 0 and all(abs(abs(a[0]) - .0774597) < 2e-5 and abs(a[1] - .085) < 1e-6 for a in v):
            sd = como('ISelectData', como('ISelectionMgr', p.SelectionManager).CreateSelectData()); sd.Mark = 1; n += como('IEntity', x).Select4(True, sd)
assert n == 2; f = p.FeatureManager.CreateFeature(fd); assert f is not None; como('IFeature', f).Name = 'Redondeo de las puntas del Ø230'
# arandela AR1 y M16 x 45 en la punta del eje motriz: la cara del eje hueco está a 366.4 del centro de la rueda
disco('AR1', DR + r'\10.04.02.04 - AR1.SLDPRT', 70., 17., 8., desc='Arandela de la punta del eje motriz, Ø70 x 8', perfil='Redondo', material='A definir', sub='Rueda y Accionamiento', cant='2', proceso='Corte y torneado')
sw.ActivateDoc3(RA.GetTitle(), False, 2, 0); RA.ShowConfiguration2('Motriz'); B45 = 'ISO 4017 - M16 x 45'
CF = {pon(RA, DR + r'\10.04.02.04 - AR1.SLDPRT', (0, 0, 370.4), 'Arandela de la punta', 'AR1', RECTO).Name2: 'AR1', pon(RA, HB + r'\ISO 4017 - M16.SLDPRT', (0, 0, 384.4), 'M16 punta del motor', B45, ZM).Name2: B45}
for c in ('Libre', 'Motriz izquierda', 'Motriz'):          # componentes tomados de nuevo en cada configuración: con los viejos no queda guardada la supresión
    RA.ShowConfiguration2(c); RA.EditRebuild3()
    for y in comps(RA):
        if y.Name2 in CF:
            y.SetSuppression2(0 if c == 'Libre' else 2)
            if c != 'Libre': y.ReferencedConfiguration = CF[y.Name2]
    RA.ForceRebuild3(False); assert not errores(RA)
# masa del KL2: el STEP llega con densidad 1000 y daba 22 kg
k = doc_de(r'LENTAX KL2 90 L PH H1a\.SLDPRT'); sw.ActivateDoc3(k.GetTitle(), False, 2, 0); m = como('IMassProperty2', k.Extension.CreateMassProperty2()); o = como('IMassPropertyOverrideOptions', m.GetOverrideOptions()); o.OverrideMass = True; assert o.SetOverrideMassValue(108.5)
assert m.SetOverrideOptions(o._oleobj_, 1, w32.VARIANT(cp.pythoncom.VT_ARRAY | cp.pythoncom.VT_BSTR, ['Default']))
# posición de las garras
sw.ActivateDoc3(TE.GetTitle(), False, 2, 0); poner(TE, 'XGarra', 990.)
for c in ('Libre', 'Motriz'): TE.ShowConfiguration2(c); TE.ForceRebuild3(False); assert not errores(TE)
for x in (como('IModelDoc2', z) for z in sw.GetDocuments()):
    if x.GetPathName().startswith(LO) and x.GetSaveFlag(): assert x.Save3(1, 0, 0)[0], x.GetTitle()
