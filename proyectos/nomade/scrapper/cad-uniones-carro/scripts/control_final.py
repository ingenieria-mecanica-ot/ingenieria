"""Control del carro completo: errores, componentes sueltos o fijos, peso y choques por configuración (corre dentro de repl.py)."""
import collections, pickle, time


def control(raiz, sal):
    global m, a, cs
    R = pickle.load(open(sal, 'rb')) if os.path.exists(sal) else {}
    sw.CloseAllDocuments(True)
    d, e, w = sw.OpenDoc6(raiz + r'\10.04 - Carro Redler.SLDASM', 2, 3, '', 0, 0)
    ocultar()
    m = como('IModelDoc2', d)
    a = como('IAssemblyDoc', m)
    print(raiz[-12:], 'abre', e, w, vis())
    for cf in m.GetConfigurationNames():
        t = time.time()
        m.ShowConfiguration2(cf)
        ocultar()
        m.ForceRebuild3(False)
        cs = [como('IComponent2', c) for c in a.GetComponents(False)]
        act = [c for c in cs if c.GetSuppression2() > 0]
        fuera = [c.GetPathName() for c in act if not c.GetPathName().upper().startswith(raiz.upper())]
        err = []
        vistos = {m.GetPathName(): m}
        for c in act:
            q = c.GetModelDoc2()
            if q:
                vistos.setdefault(c.GetPathName(), como('IModelDoc2', q))
        for p, q in vistos.items():
            for f in iter_(q):
                x = f.GetErrorCode2()
                x = x if isinstance(x, tuple) else (x, False)
                if x[0]:
                    err.append((os.path.basename(p), f.Name, x))
        dm = como('IInterferenceDetectionMgr', a.InterferenceDetectionManager)
        dm.TreatCoincidenceAsInterference = False
        o = collections.Counter()
        for i in dm.GetInterferences() or ():
            i = como('IInterference', i)
            o[(tuple(sorted(como('IComponent2', c).Name2 for c in i.Components)), round(i.Volume * 1e9))] += 1
        dm.Done()
        kg = como('IMassProperty', m.Extension.CreateMassProperty()).Mass
        R[cf] = dict(err=sorted(err), choques=o, kg=kg, fijos=[c.Name2 for c in act if c.IsFixed()], n=len(act), fuera=len(set(fuera)))
        pickle.dump(R, open(sal, 'wb'))
        print(cf, 'piezas', len(act), 'fuera', len(set(fuera)), 'avisos', len(err), 'choques', sum(o.values()), 'kg', round(kg, 2), 'fijos', len(R[cf]['fijos']), vis(), round(time.time() - t), 's')
