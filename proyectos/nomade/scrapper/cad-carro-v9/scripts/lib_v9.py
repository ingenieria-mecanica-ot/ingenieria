"""Piezas del carro atadas a croquis maestros paramétricos (se ejecuta dentro de repl.py, después de base_sw.py).

Un croquis maestro es una grilla de líneas de construcción, cada una con su cota ligada a las variables del ensamble, más los
contornos y agujeros apoyados en ella. La chapa toma su contorno con «Convertir entidades», en contexto. Medidas en mm del ensamble."""
import re


def ev(e, G):
    return eval(e, {}, G) if isinstance(e, str) else float(e)


def ecu(e, G):
    return re.sub(r"[A-Za-z_]\w*", lambda t: f'"{t[0]}"', e) if isinstance(e, str) else f"{e}mm"


def croquis_de(doc):
    r, f = {}, doc.FirstFeature()
    while f:
        f = como("IFeature", f)
        if f.GetTypeName2() == "ProfileFeature": r[f.Name] = f
        f = f.GetNextFeature()
    return r


def variables(doc, G):
    em = como("IEquationMgr", doc.GetEquationMgr())
    hay = {em.Equation(i).split("=")[0].strip().strip('"'): i for i in range(em.GetCount())}
    for n, v in G.items():
        if n not in hay:
            assert em.Add2(-1, f'"{n}"= {v}mm', True) >= 0, n


def maestro(doc, G, nombre, plano, U, V, contornos=(), circulos=(), ranuras=()):
    """U y V: {nombre de línea: expresión} en los dos ejes del modelo del plano (Front: x, y; Right: z, y; Top: x, z).
    contornos: {id: [(u, v[, radio])]} con nombres de línea; circulos: {id: (u, v, diámetro)}; ranuras: {id: (u, v1, v2, diámetro)}, larga en v."""
    antes = croquis_de(doc)
    f = planos(doc)[plano]; doc.ClearSelection2(True); f.Select2(False, 0); doc.SketchManager.InsertSketch(True)
    k = Croquis(doc); T = mxs(doc)
    a3 = {0: lambda u, v: (u, v, 0), 1: lambda u, v: (u, 0, v), 2: lambda u, v: (0, v, u)}[plano]
    s = lambda u, v: T(*a3(u, v))[:2]
    vu, vv = {n: ev(e, G) for n, e in U.items()}, {n: ev(e, G) for n, e in V.items()}
    r = 40; u0, u1, v0, v1 = min([*vu.values(), 0]) - r, max([*vu.values(), 0]) + r, min([*vv.values(), 0]) - r, max([*vv.values(), 0]) + r
    O = k.punto((0, 0))
    doc.ClearSelection2(True); O.Select4(True, None); doc.Extension.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0); doc.SketchAddConstraints("sgCOINCIDENT")
    LU, LV, eqs, D_ = {}, {}, [], {}
    for eje, vals, exps, L in ((0, vu, U, LU), (1, vv, V, LV)):
        for n, x in vals.items():
            p, q = (s(x, v0), s(x, v1)) if eje == 0 else (s(u0, x), s(u1, x))
            l = k.linea(p, q, True); k.rel("sgVERTICAL2D" if abs(p[0] - q[0]) < 1e-9 else "sgHORIZONTAL2D", l); L[n] = l
            if abs(x) < 1e-9: k.rel("sgCOINCIDENT", O, l)
            else:
                k.cota(n, abs(x), ((p[0] + 5, p[1] - 8 - 7 * len(L)) if eje == 0 else (p[0] - 8 - 7 * len(L), p[1] + 5)), O, l, metodo=H if eje == 0 else V_)
                eqs.append((n, ("" if x > 0 else "-1 * ") + "( " + ecu(exps[n], G) + " )"))
            for t in (k.ini(l), k.fin(l)): D_.setdefault(eje, []).append(t)
    ids = {**{'U:' + n: [(l.GetType(), *l.GetID())] for n, l in LU.items()}, **{'V:' + n: [(l.GetType(), *l.GetID())] for n, l in LV.items()}}
    for c, pts_ in dict(contornos).items():
        P = [s(vu[p[0]], vv[p[1]]) for p in pts_]; n = len(P); R = [p[2] if len(p) > 2 else 0 for p in pts_]
        tr = []
        for i in range(n):                                     # puntos de tangencia de cada vértice redondeado (lados a escuadra)
            if not R[i]: tr.append((P[i], P[i])); continue
            h = []
            for j in (i - 1, (i + 1) % n):
                d = [P[j][m_] - P[i][m_] for m_ in (0, 1)]; L_ = math.hypot(*d); h.append(tuple(P[i][m_] + R[i] * d[m_] / L_ for m_ in (0, 1)))
            c0 = sum((h[0][m_] - P[i][m_]) * (h[1][m_] - P[i][m_]) for m_ in (0, 1)) / R[i] ** 2      # coseno del ángulo interior
            t_ = math.sqrt((1 + c0) / (1 - c0)); tr.append(tuple(tuple(P[i][m_] + t_ * (q_[m_] - P[i][m_]) for m_ in (0, 1)) for q_ in h))
        seg, quien = [], []
        for i in range(n):
            if R[i]:
                a_, b_ = tr[i]; m2 = ((a_[0] + b_[0]) / 2 - P[i][0], (a_[1] + b_[1]) / 2 - P[i][1]); e2 = math.dist(a_, P[i]) ** 2 + R[i] ** 2; f2 = e2 / (math.dist(a_, P[i]) ** 2)
                f2 = math.sqrt(e2) / math.hypot(*m2); c_ = (P[i][0] + m2[0] * f2, P[i][1] + m2[1] * f2)
                g = (a_[0] - c_[0]) * (b_[1] - c_[1]) - (a_[1] - c_[1]) * (b_[0] - c_[0])
                seg.append(k.arco(c_, a_, b_, 1 if g > 0 else -1)); quien.append(("a", i))
            seg.append(k.linea(tr[i][1], tr[(i + 1) % n][0])); quien.append(("l", i))
        seg = k.contorno(seg)
        for w, (t, i) in zip(seg, quien):
            if t == "l":
                j = (i + 1) % n
                if pts_[i][0] != pts_[j][0] and pts_[i][1] != pts_[j][1]:           # lado oblicuo: pasa por los vértices del maestro
                    for x_, rr, q_ in ((i, R[i], k.ini), (j, R[j], k.fin)):
                        if rr:
                            v_ = k.punto(P[x_]); k.rel("sgCOINCIDENT", v_, LU[pts_[x_][0]]); k.rel("sgCOINCIDENT", v_, LV[pts_[x_][1]]); k.rel("sgCOINCIDENT", v_, w)
                        else: k.rel("sgCOINCIDENT", q_(w), LU[pts_[x_][0]]); k.rel("sgCOINCIDENT", q_(w), LV[pts_[x_][1]])
                    continue
                if not R[i]: k.rel("sgCOINCIDENT", k.ini(w), LU[pts_[i][0]]); k.rel("sgCOINCIDENT", k.ini(w), LV[pts_[i][1]])
                else: k.rel("sgCOINCIDENT", k.ini(w), LU[pts_[i][0]] if pts_[i][0] == pts_[j][0] else LV[pts_[i][1]])
                if R[j]: k.rel("sgCOINCIDENT", k.fin(w), LU[pts_[i][0]] if pts_[i][0] == pts_[j][0] else LV[pts_[i][1]])
        for x, (w, (t, i)) in enumerate(zip(seg, quien)):
            if t == "a":
                k.rel("sgTANGENT", seg[x - 1], w); k.rel("sgTANGENT", w, seg[(x + 1) % len(seg)])
                k.cota(f"Radio {c} {i}", R[i], (P[i][0] + 9, P[i][1] + 9), w)
        ids[c] = [(w.GetType(), *w.GetID()) for w in seg]
    for c, (u, v, d) in dict(circulos).items():
        p = s(vu[u], vv[v]); w = k.circulo(p, ev(d, G) / 2, aux=False)
        k.rel("sgCOINCIDENT", k.cen(w), LU[u]); k.rel("sgCOINCIDENT", k.cen(w), LV[v]); k.cota(f"D {c}", ev(d, G), (p[0] + ev(d, G), p[1] + ev(d, G)), w)
        ids[c] = [(w.GetType(), *w.GetID())]
    for c, (u, va, vb, d) in dict(ranuras).items():
        A_, B_, R_ = s(vu[u], vv[va]), s(vu[u], vv[vb]), ev(d, G) / 2; n_ = math.hypot(B_[0] - A_[0], B_[1] - A_[1]); e_ = ((B_[0] - A_[0]) / n_ * R_, (B_[1] - A_[1]) / n_ * R_); w_ = (-e_[1], e_[0])
        P = [(A_[0] - w_[0], A_[1] - w_[1]), (B_[0] - w_[0], B_[1] - w_[1]), (B_[0] + w_[0], B_[1] + w_[1]), (A_[0] + w_[0], A_[1] + w_[1])]
        seg = k.contorno([k.linea(P[0], P[1]), k.arco(B_, P[1], P[2], 1), k.linea(P[2], P[3]), k.arco(A_, P[3], P[0], 1)])
        for q, v_ in ((1, vb), (3, va)): k.rel("sgCOINCIDENT", k.cen(seg[q]), LU[u]); k.rel("sgCOINCIDENT", k.cen(seg[q]), LV[v_])
        for q in range(4): k.rel("sgTANGENT", seg[q], seg[(q + 1) % 4])
        k.rel("sgVERTICAL2D" if abs(P[0][0] - P[1][0]) < 1e-9 else "sgHORIZONTAL2D", seg[0])
        k.cota(f"R {c}", R_, (P[1][0] + 9, P[1][1] + 9), seg[1])
        ids[c] = [(w.GetType(), *w.GetID()) for w in seg]
    for eje, L_ in D_.items():                                 # largo de las líneas de la grilla: sus puntas, alineadas
        a0, b0 = L_[0], L_[1]
        for i in range(2, len(L_), 2):
            t = "sgHORIZONTALPOINTS2D" if (eje == 0) else "sgVERTICALPOINTS2D"
            k.rel(t, a0, L_[i]); k.rel(t, b0, L_[i + 1])
    st = k.estado(); doc.SketchManager.AddToDB = False
    if st != 3:                                                # quedan libres solo las puntas de la primera línea de cada eje
        for eje, L_ in D_.items():
            for t, q in ((L_[0], 1), (L_[1], 2)):
                x, y = t.X * 1000, t.Y * 1000; w = y if eje == 0 else x
                k.cota(f"Punta {'UV'[eje]}{q}", abs(w), (x + 3, y + 3), O, t, metodo=V_ if eje == 0 else H)
    st = k.estado(); doc.SketchManager.AddToDB = False
    doc.SketchManager.InsertSketch(True); F, = [f for n, f in croquis_de(doc).items() if n not in antes]; F.Name = nombre
    assert F.GetTypeName2() == "ProfileFeature" and F.Name == nombre, F.Name
    em = como("IEquationMgr", doc.GetEquationMgr())
    for n, e in eqs:
        assert em.Add2(-1, f'"{n}@{nombre}" = {e}', False) >= 0, (n, e)
    print(nombre, "estado", st, "líneas", len(LU) + len(LV)); assert st == 3, nombre
    return dict(nombre=nombre, ids=ids)


V_ = "AddVerticalDimension2"


def segs(doc, M, c):
    """Segmentos de un contorno del maestro, tomados otra vez del modelo."""
    S = {(q.GetType(), *q.GetID()): q for q in (como("ISketchSegment", x) for x in como("ISketch", oper(doc, M["nombre"]).GetSpecificFeature2()).GetSketchSegments())}
    return [S[i] for i in M["ids"][c]]


# ---------------------------------------------------------------- piezas y su posición
import win32com.client as w32
DISP = lambda l: w32.VARIANT(cp.pythoncom.VT_ARRAY | cp.pythoncom.VT_DISPATCH, list(l))
MM = lambda v: v / 1000


RECTO, GIRADO = (1, 0, 0, 0, 1, 0, 0, 0, 1), (-1, 0, 0, 0, 1, 0, 0, 0, -1)     # filas = ejes de la pieza en el ensamble; GIRADO: 180° alrededor de la vertical
# (la rotación de Transform2, tal como la da SolidWorks)


def relacionar(doc, comp, pos, G, nombre, R=RECTO):
    """Tres relaciones, plano de la pieza contra plano del ensamble. pos: (x, y, z) del origen de la pieza, números o expresiones."""
    asm, PC, PA = como("IAssemblyDoc", doc), planos(como("IModelDoc2", comp.GetModelDoc2())), planos(doc); eqs = []
    for eje, j in (("Z", 2), ("Y", 1), ("X", 0)):
        i = max(range(3), key=lambda f: abs(R[3 * f + j])); signo = R[3 * i + j]      # eje i de la pieza sobre el eje j del ensamble
        e = pos[j]; v = ev(e, G); dist = abs(v) > 1e-9
        for flip in ((v < 0), not (v < 0)):
            md = como("IDistanceMateFeatureData" if dist else "ICoincidentMateFeatureData", asm.CreateMateData(5 if dist else 0))
            md.EntitiesToMate = DISP([PA[2 - j], como("IFeature", comp.FeatureByName(PC[2 - i].Name))]); md.MateAlignment = 0 if signo > 0 else 1
            if dist: md.Distance = MM(abs(v)); md.FlipDimension = flip
            doc.ClearSelection2(True); f = asm.CreateMate(md); assert f is not None, (nombre, eje, como("IMateFeatureData", md).ErrorStatus)
            f = como("IFeature", f); t = como("IMathTransform", comp.Transform2).ArrayData[9 + j] * 1000
            if abs(t - v) < 1e-4: break
            doc.ClearSelection2(True); f.Select2(False, 0); doc.Extension.DeleteSelection2(0)     # quedó del otro lado del plano
        assert abs(t - v) < 1e-4, (nombre, eje, t, v)
        f.Name = f"{nombre} {eje}"
        if dist and isinstance(e, str):
            c = como("IDimension", como("IDisplayDimension", f.GetFirstDisplayDimension()).GetDimension2(0)).FullName.split("@")[0]
            eqs.append(f'"{c}@{f.Name}" = {"" if v > 0 else "-1 * "}( {ecu(e, G)} )')
    em = como("IEquationMgr", doc.GetEquationMgr())
    for t in eqs: assert em.Add2(-1, t, False) >= 0, (nombre, t)
    r = como("IMathTransform", comp.Transform2).ArrayData[:9]; assert max(abs(x - y) for x, y in zip(r, R)) < 1e-9, (nombre, r)


def insertar(doc, ruta, pos, G, nombre, cfg="", R=RECTO):
    if sw.GetOpenDocumentByName(ruta) is None: sw.OpenDoc6(ruta, 2 if ruta.lower().endswith('.sldasm') else 1, 1, '', 0, 0)          # AddComponent5 la necesita abierta
    sw.ActivateDoc3(doc.GetTitle(), False, 2, 0); ocultar()           # las ecuaciones fallan si el activo es una pieza
    asm = como("IAssemblyDoc", doc)
    c = como("IComponent2", asm.AddComponent5(ruta, 0, "", False, cfg, *[MM(ev(e, G)) for e in pos])); assert c is not None, ruta
    doc.ClearSelection2(True); c.Select4(False, None, False); asm.UnfixComponent()
    mu = como("IMathUtility", sw.GetMathUtility()); c.Transform2 = mu.CreateTransform(w32.VARIANT(cp.pythoncom.VT_ARRAY | cp.pythoncom.VT_R8, [*R, *[MM(ev(e, G)) for e in pos], 1, 0, 0, 0]))
    relacionar(doc, c, pos, G, nombre, R); assert not c.IsFixed(), nombre
    return c


def chaflan(p, medida, elige):
    """elige(caja de la arista en mm) -> bool."""
    p.ClearSelection2(True); n = 0
    for b in como("IPartDoc", p).GetBodies2(0, False):
        for x in como("IBody2", b).GetEdges():
            x = como("IEdge", x); v = [como("IVertex", q) for q in (x.GetStartVertex(), x.GetEndVertex()) if q]
            if len(v) == 2 and elige(*[[round(c * 1000, 3) for c in q.GetPoint()] for q in v]): n += como("IEntity", x).Select4(True, None)
    f = p.FeatureManager.InsertFeatureChamfer(4, 1, MM(medida), math.radians(45), 0, 0, 0, 0); assert f is not None, "chaflán"; como("IFeature", f).Name = "Chaflán para el cordón"
    return n


def datos(p, codigo, cfg, desc, perfil, material, sub, cant, proceso):
    """Las mismas propiedades que llevan las demás piezas del carro."""
    como("IPartDoc", p).SetMaterialPropertyName2(cfg, "SOLIDWORKS Materials", "Plain Carbon Steel")
    pm = como("ICustomPropertyManager", p.Extension.CustomPropertyManager(cfg)); arch = os.path.basename(p.GetPathName())
    for n, v in {"Description": desc, "Perfil": perfil, "Material": material, "Weight": f'"Weight in Kg@{cfg}@{arch}" kg', "Revision": "0", "DrawnDate": "29/12/2026", "Project": "10.04 - Carro Redler",
                 "SubAssembly": sub, "Quant": cant, "QuantxSubassembly": cant, "QuantxProject": cant, "Operación Manuf": proceso, "DrawnBy": "Federico Allegri", "CheckedBy": "", "CheckedDate": ""}.items(): pm.Add3(n, 30, str(v), 2)


def pieza_en_contexto(doc, G, M, id_, codigo, ruta, esp, pos, plano, agujeros=(), cortes=()):
    """Chapa a plano medio, paralela a `plano`. agujeros: [(nombre, tipo 'paso'|'rosca', 'M8', diámetro o None, [ids de círculos del maestro])]."""
    asm = como("IAssemblyDoc", doc); tit = doc.GetTitle()
    p = como("IModelDoc2", sw.NewDocument(sw.GetUserPreferenceStringValue(8), 0, 0, 0)); p.Extension.SetUserPreferenceInteger(cp.UNIDADES, 0, cp.MMGS)
    como("IConfiguration", p.GetActiveConfiguration()).Name = codigo
    em = como("IEquationMgr", p.GetEquationMgr()); assert em.Add2(-1, f'"Espesor"= {esp}mm', True) >= 0
    r = p.Extension.SaveAs3(ruta, 0, 1, None, None, 0, 0); assert os.path.exists(ruta), (ruta, r)
    sw.ActivateDoc3(tit, False, 2, 0); c = insertar(doc, ruta, pos, G, codigo)
    doc.ClearSelection2(True); c.Select4(False, None, False); asm.EditPart2(True, False, 0)
    pp = planos(p)[plano]; doc.ClearSelection2(True); como("IFeature", c.FeatureByName(pp.Name)).Select2(False, 0); doc.SketchManager.InsertSketch(True)
    huecos = [h for a_ in agujeros for h in a_[4]]
    doc.ClearSelection2(True)
    for i in (id_, *huecos):
        for s in segs(doc, M, i): assert s.Select4(True, None), (codigo, i)
    assert doc.SketchManager.SketchUseEdge3(False, False), codigo
    sk = cp.croquis_activo(doc); S = [como("ISketchSegment", x) for x in sk.GetSketchSegments()]
    for s in S:
        if s.GetType() == 1 and huecos and como("ISketchArc", s).IsCircle(): s.ConstructionGeometry = True
    st = sk.GetConstrainedStatus(); assert st == 3, (codigo, "estado", st)
    doc.SketchManager.InsertSketch(True); doc.ClearSelection2(True)
    if cortes:
        como("IFeature", c.FeatureByName(pp.Name)).Select2(False, 0); doc.SketchManager.InsertSketch(True); doc.ClearSelection2(True)
        for i in cortes:
            for s in segs(doc, M, i): assert s.Select4(True, None), (codigo, i)
        assert doc.SketchManager.SketchUseEdge3(False, False), codigo
        st = cp.croquis_activo(doc).GetConstrainedStatus(); assert st == 3, (codigo, "recortes, estado", st)
        doc.SketchManager.InsertSketch(True); doc.ClearSelection2(True)
    asm.EditAssembly()
    for f, n in zip(croquis_de(p).values(), ("Contorno", "Recortes")): f.Name = n
    return c, terminar(p, codigo, plano, esp, agujeros)


def terminar(p, codigo, plano, esp, agujeros):
    """Extrusión y agujeros, dentro de la pieza."""
    sw.ActivateDoc3(p.GetTitle(), False, 2, 0); ocultar(); f = oper(p, "Contorno"); p.ClearSelection2(True); f.Select2(False, 0)
    x = p.FeatureManager.FeatureExtrusion3(True, False, False, 6, 0, MM(esp), 0, False, False, False, False, 0, 0, False, False, False, False, True, False, True, 0, 0, False)
    assert x is not None, codigo; x = como("IFeature", x); x.Name = "Chapa"
    n = como("IDimension", como("IDisplayDimension", x.GetFirstDisplayDimension()).GetDimension2(0)); n.Name = "Espesor"
    em = como("IEquationMgr", p.GetEquationMgr())
    for t in ('"Espesor@Chapa" = "Espesor"', '"Weight in Kg"= "SW-Mass" / 1000'): assert em.Add2(-1, t, True) >= 0, (codigo, t)
    f = oper(p, "Recortes")
    if f:
        p.ClearSelection2(True); f.Select2(False, 0)
        x = p.FeatureManager.FeatureCut4(False, False, False, 1, 1, 0, 0, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
        assert x is not None, (codigo, "recorte"); como("IFeature", x).Name = "Recorte"
    for a_ in agujeros: taladrar(p, codigo, plano, *a_)
    return p


def taladrar(p, codigo, plano, nombre, tipo, medida, diam, ids, canto=None, prof=0, rosca=0, fuente="Contorno", lado=0):
    """Asistente para taladro, ISO, pasante; con canto (eje de la normal), ciego de `prof` y roscado `rosca`; con `lado` (±1), entra desde la cara de afuera de ese lado. Los centros salen de los círculos auxiliares del contorno, por diámetro."""
    sk = como("ISketch", oper(p, fuente).GetSpecificFeature2()); A = como("IMathTransform", sk.ModelToSketchTransform).Inverse(); A = como("IMathTransform", A).ArrayData
    aux = [como("ISketchArc", s) for s in (como("ISketchSegment", x) for x in sk.GetSketchSegments()) if s.GetType() == 1 and s.ConstructionGeometry]
    cen = [como("ISketchPoint", c.GetCenterPoint2()) for c in aux if abs(c.GetRadius() * 2000 - diam) < 1e-3]; assert len(cen) == len(ids), (codigo, nombre, len(cen), len(ids))
    eje = {0: 2, 1: 1, 2: 0}[plano] if canto is None else canto; caras = [como("IFace2", q) for b in como("IPartDoc", p).GetBodies2(0, False) for q in como("IBody2", b).GetFaces()]
    cara = max((q for q in caras if como("ISurface", q.GetSurface()).IsPlane() and abs(q.Normal[eje]) > .999), key=lambda q: (round(q.GetArea(), 9), q.Normal[eje]))
    p3 = lambda q: [q.X * A[j] + q.Y * A[3 + j] + q.Z * A[6 + j] + A[9 + j] for j in range(3)]
    q0 = p3(cen[0])
    if lado: q0[eje] = lado * 2.
    elif canto is None: q0[eje] = cara.GetBox()[eje]
    else: cara = next(q for q in caras if como("ISurface", q.GetSurface()).IsPlane() and abs(q.Normal[eje]) > .999 and all(q.GetBox()[j] - 1e-7 <= q0[j] <= q.GetBox()[j + 3] + 1e-7 for j in range(3)))
    n_ = [0., 0., 0.]; n_[eje] = lado or (1. if cara.Normal[eje] > 0 else -1.)   # rayo perpendicular, desde afuera: la coordenada sola puede tomar otra cara
    p.ClearSelection2(True); assert p.Extension.SelectByRay(*[q0[j] + n_[j] * .001 for j in range(3)], *[-v for v in n_], 1e-5, 2, False, 0, 0), (codigo, nombre, "cara")
    x_ = como("IFace2", como("ISelectionMgr", p.SelectionManager).GetSelectedObject6(1, -1)); assert abs(x_.Normal[eje] - n_[eje]) < 1e-6, (codigo, nombre, "cara equivocada", x_.Normal)
    if tipo == "paso": h = p.FeatureManager.HoleWizard5(2, 8, 144, medida, 1, MM(diam), 0, 0, *([0] * 12), "", False, True, True, True, True, False)
    else: h = p.FeatureManager.HoleWizard5(4, 8, 147, medida, 0 if prof else 1, MM(diam), MM(prof), MM(rosca), *([0] * 12), "", False, True, True, True, True, False)
    assert h is not None, (codigo, nombre, "asistente"); h = como("IFeature", h); h.Name = nombre
    g = como("IFeature", h.GetFirstSubFeature()); g2 = como("IFeature", g.GetNextSubFeature()); ps = g if len(como("ISketch", g.GetSpecificFeature2()).GetSketchPoints2() or ()) == 1 and not como("ISketch", g.GetSpecificFeature2()).GetSketchSegments() else g2
    p.ClearSelection2(True); ps.Select2(False, 0); p.EditSketch(); k = Croquis(p); s2 = cp.croquis_activo(p); T = mxs(p)
    P = [como("ISketchPoint", q) for q in s2.GetSketchPoints2()]
    for q in cen[len(P):]: P.append(k.punto(T(*[v * 1000 for v in p3(q)])[:2]))
    for w, q in zip(P, cen): k.rel("sgCOINCIDENT", w, q)
    st = k.estado(); p.SketchManager.AddToDB = False; p.SketchManager.InsertSketch(True); ps.Name = "Posiciones " + nombre
    w = como("IWizardHoleFeatureData2", h.GetDefinition()); que = [n for n in ("HoleDiameter", "ThruHoleDiameter", "ThruTapDrillDiameter", "TapDrillDiameter") if getattr(w, n) > 0]
    if tipo == "rosca":                                        # el asistente deja Ø50.8 × 31.75
        w.CosmeticThreadType = 1; w.ThreadDiameter = MM(float(medida[1:])); w.ThreadEndCondition = 0; w.ThreadDepth = MM(rosca) if prof else como("IDimension", p.Parameter("Espesor@Chapa")).SystemValue
        if prof: w.TapDrillDepth = MM(prof); w.DrillAngle = math.radians(118)
    if que and abs(getattr(w, que[0]) - MM(diam)) > 1e-7: setattr(w, que[0], MM(diam))
    assert h.ModifyDefinition(w, p, None), (codigo, nombre, "definición")
    if prof:                                                   # recién ahora el tipo: ciega con rosca cosmética (47). Directo desde el 31 deforma el perfil; pasando por el 46, no
        for ty in (46, 47):
            w = como("IWizardHoleFeatureData2", h.GetDefinition()); w.Type = ty; assert h.ModifyDefinition(w, p, None), (codigo, nombre, "tipo", ty); p.EditRebuild3()
        w = como("IWizardHoleFeatureData2", h.GetDefinition()); L_ = [round(x[2][canto + 3] - x[2][canto], 2) for x in cilindros(p, diam / 2)]
        assert w.Type == 47 and MM(rosca) - .0012 < w.ThreadDepth < MM(rosca) + 1e-7 and sum(prof - 1.2 < x < prof + .02 for x in L_) == len(ids), (codigo, nombre, w.Type, w.ThreadDepth, L_)
    assert st == 3, (codigo, nombre, "posiciones", st)


def medir(p):
    p.EditRebuild3(); b = [round(v * 1000, 3) for v in como("IPartDoc", p).GetPartBox(True)]
    c = [como("IBody2", q).GetBodyBox() for q in como("IPartDoc", p).GetBodies2(0, False)]; assert len(c) == 1, len(c)
    return vol(p), [round((c[0][i + 3] - c[0][i]) * 1000, 2) for i in range(3)], errores(p)


def borrar(doc, nombre):
    """Quita un croquis maestro y las ecuaciones de sus cotas."""
    em = como("IEquationMgr", doc.GetEquationMgr())
    for i in range(em.GetCount() - 1, -1, -1):
        if f"@{nombre}\"" in em.Equation(i): em.Delete(i)
    f = oper(doc, nombre)
    if f: doc.ClearSelection2(True); f.Select2(False, 0); assert doc.Extension.DeleteSelection2(0), nombre


def cilindros(p, r=None):
    """(diámetro, punto del eje, caja) de cada cara cilíndrica, en mm."""
    R = []
    for b in como("IPartDoc", p).GetBodies2(0, False):
        for f in como("IBody2", b).GetFaces():
            f = como("IFace2", f); u = como("ISurface", f.GetSurface())
            if u.IsCylinder() and (r is None or abs(u.CylinderParams[6] * 1000 - r) < 1e-3): R.append((round(u.CylinderParams[6] * 2000, 2), [round(v * 1000, 1) for v in u.CylinderParams[:3]], [round(v * 1000, 2) for v in f.GetBox()]))
    return R
