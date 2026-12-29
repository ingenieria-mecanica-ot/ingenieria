"""Armado de la testera propia: garras a ±350, ruedas y soportes a ±1250. Sin patrones: la rueda de −x lleva la otra mano."""
PRR = {'RU1': ('Rueda Ø200, llanta 60', 'Acero 262 BHN', 'Torneado y mecanizado', 4), 'EJ1': ('Eje de la rueda motriz', 'SAE 4140 bonificado', 'Torneado y mecanizado', 2), 'EJ2': ('Eje de la rueda conducida', 'SAE 4140 bonificado', 'Torneado y mecanizado', 2),
       'CQ1': ('Casquillo de la rueda', 'SAE 1045, Ø90 templado', 'Torneado y mecanizado', 4), 'CQ2': ('Casquillo del reductor', 'SAE 1045, Ø90 templado', 'Torneado y mecanizado', 2), 'AL1': ('Alojamiento del rodamiento', 'F-36', 'Torneado y mecanizado', 8),
       'TP1': ('Tapa ciega, rodamiento fijo', 'F-24', 'Torneado y mecanizado', 4), 'TP2': ('Tapa del lado del motor, motriz', 'F-24', 'Torneado y mecanizado', 2), 'TP3': ('Tapa del lado del motor, conducida', 'F-24', 'Torneado y mecanizado', 2),
       'CH1': ('Chaveta de la rueda 22 x 14 x 56', 'SAE 4140 bonificado', 'Mecanizado', 4), 'CH2': ('Chaveta del reductor 14 x 9 x 75', 'SAE 4140 bonificado', 'Mecanizado', 2)}


def armar_testera(doc):
    fm, asm = doc.FeatureManager, como('IAssemblyDoc', doc)
    doc.ShowConfiguration2('Motriz'); doc.ClearSelection2(True)
    for n in ('Antivuelco del otro lado', 'Rueda del otro lado Motriz', 'Rueda del otro lado'): como('IFeature', doc.FeatureByName(n)).Select2(True, 0) if hasattr(doc, 'FeatureByName') else oper(doc, n).Select2(True, 0)
    assert doc.Extension.DeleteSelection2(0); doc.ClearSelection2(True)
    for x in [como('IComponent2', q) for q in asm.GetComponents(True)]:
        if 'Cajón' not in x.Name2: x.Select4(True, None, False)
    assert doc.Extension.DeleteSelection2(0)
    em = como('IEquationMgr', doc.GetEquationMgr()); assert em.Add2(-1, '"XGarra"= 350mm', True) >= 0
    d_ = os.path.dirname(doc.GetPathName()); G_ = dict(XGarra=350., XRueda=1250.); R = {}
    f = lambda t: next(os.path.join(a_, x) for a_, _, fs_ in os.walk(d_) for x in fs_ if x == t + '.SLDASM')
    for n, t_, x, cm, cl in (('Garra +', '10.04.02.02 - Antivuelco', 'XGarra', 'Default', 'Default'), ('Garra -', '10.04.02.02 - Antivuelco', '-XGarra', 'Default', 'Default'), ('Rueda +', '10.04.02.04 - Rueda y Accionamiento', 'XRueda', 'Motriz', 'Libre'),
                             ('Rueda -', '10.04.02.04 - Rueda y Accionamiento', '-XRueda', 'Motriz izquierda', 'Libre'), ('Soporte +', '10.04.02.03 - Soporte Motor', 'XRueda', 'Derecha', None), ('Soporte -', '10.04.02.03 - Soporte Motor', '-XRueda', 'Izquierda', None)):
        R[n] = (insertar(doc, f(t_), (x, 0, 0), G_, n, cfg=cm).Name2, cm, cl)
    for cf, j in (('Libre', 2), ('Motriz', 1)):
        doc.ShowConfiguration2(cf)
        for x in [como('IComponent2', q) for q in asm.GetComponents(True)]:
            for v in R.values():
                if v[0] == x.Name2: x.SetSuppression2(2 if v[j] else 0); v[j] and setattr(x, 'ReferencedConfiguration', v[j])
        doc.ForceRebuild3(False)
    return R
