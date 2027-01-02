"""Croquis «Plano de planta»: un rectángulo por sistema con su nombre, y cotas ordenadas afuera. El rectángulo manda la posición del sistema.
Coordenadas de entrada en mm de la planta (X, Z). En el plano superior la segunda coordenada del croquis es -Z."""
from armador import planos_de
import crear_perfil as cp
from crear_perfil import como

NOMBRE = "Plano de planta"
H_TEXTO = 900.0
FUENTE = "Segoe UI Light"                                # trazo fino y puntos visibles: la fuente de un solo trazo pierde los puntos de los códigos
OCULTA = 3                                            # swAnnotationHidden


def herramientas(doc):
    sm, ext = doc.SketchManager, doc.Extension
    P = lambda s, fin=False: como("ISketchPoint", getattr(como("ISketchLine", s), "GetEndPoint2" if fin else "GetStartPoint2")())

    def seg(x0, y0, x1, y1, aux=False):
        s = como("ISketchSegment", sm.CreateLine(x0 / 1000, y0 / 1000, 0, x1 / 1000, y1 / 1000, 0))
        if aux:
            s.ConstructionGeometry = True
        return s                                                             # en un modelo SolidWorks no admite color ni grosor por línea: solo continua o auxiliar

    def elegir(cosas):
        doc.ClearSelection2(True)
        for c in cosas:
            if c is None:
                assert ext.SelectByID2("", "EXTSKETCHPOINT", 0, 0, 0, True, 0, None, 0)
            else:
                assert c.Select4(True, None)

    def rel(tipo, *cosas):
        elegir(cosas)
        doc.SketchAddConstraints(tipo)

    def cota(nombre, x, y, *cosas, oculta=False):
        elegir(cosas)
        d = doc.AddDimension2(x / 1000, 0, -y / 1000)
        assert d, nombre
        d = como("IDisplayDimension", d)
        d.GetDimension2(0).Name = nombre
        d.SetPrecision3(0, 0, 0, 0)
        d.CenterText = False
        if oculta:
            como("IAnnotation", d.GetAnnotation()).Visible = OCULTA
        return d

    def rect(x0, z0, x1, z1, **k):
        """Lados en orden: abajo, derecha, arriba, izquierda (del dibujo)."""
        a, b, c, d = x0, -z1, x1, -z0
        sm.AddToDB = True
        R = [seg(a, b, c, b, **k), seg(c, b, c, d, **k), seg(c, d, a, d, **k), seg(a, d, a, b, **k)]
        sm.AddToDB = False
        for i, s in enumerate(R):
            rel("sgHORIZONTAL2D" if i % 2 == 0 else "sgVERTICAL2D", s)
            rel("sgMERGEPOINTS", P(R[i - 1], True), P(s))
        return dict(zip(("abajo", "der", "arriba", "izq"), R))
    return P, seg, elegir, rel, cota, rect


def dibujar(doc, D: dict, plano: int = 1):
    """D: carpa, anclajes, sistemas y cotas. Devuelve {sistema: {lado: nombre del segmento}} y el estado del croquis."""
    pl, sm, ext = planos_de(doc), doc.SketchManager, doc.Extension
    doc.ClearSelection2(True)
    assert ext.SelectByID2(pl[plano], "PLANE", 0, 0, 0, False, 0, None, 0)
    sm.InsertSketch(True)
    P, seg, elegir, rel, cota, rect = herramientas(doc)

    L, A = D["carpa"]
    carpa = rect(-L / 2, -A / 2, L / 2, A / 2)
    sm.AddToDB = True
    ejx = seg(-L / 2, 0, L / 2, 0, aux=True)
    ejz = seg(0, -A / 2, 0, A / 2, aux=True)
    sm.AddToDB = False
    rel("sgHORIZONTAL2D", ejx)
    rel("sgVERTICAL2D", ejz)
    rel("sgCOINCIDENT", None, ejx)
    rel("sgCOINCIDENT", None, ejz)
    for e, l0, l1 in ((ejx, "izq", "der"), (ejz, "abajo", "arriba")):
        rel("sgCOINCIDENT", P(e), carpa[l0])
        rel("sgCOINCIDENT", P(e, True), carpa[l1])
    simet = lambda R, lados, eje: rel("sgSYMMETRIC", R[lados[0]], R[lados[1]], eje)
    simet(carpa, ("izq", "der"), ejz)
    simet(carpa, ("abajo", "arriba"), ejx)
    La, Aa = D["anclajes"]
    ancl = rect(-La / 2, -Aa / 2, La / 2, Aa / 2)
    simet(ancl, ("izq", "der"), ejz)
    simet(ancl, ("abajo", "arriba"), ejx)
    ref = {"carpa": carpa, "anclajes": ancl}
    for n, s in D["sistemas"].items():
        ref[n] = rect(*s["caja"])
        if s.get("simetrico"):
            simet(ref[n], ("abajo", "arriba"), ejx)
    for a, b, l in D.get("iguales", ()):
        rel("sgSAMELENGTH", ref[a][l], ref[b][l])
    for c in D["cotas"]:
        cota(c["nombre"], *c["en"], *[ref[r][l] for r, l in c["entre"]], oculta=c.get("oculta", False))
    for n in ["anclajes"] + [k for k, v in D["sistemas"].items() if v.get("aux")]:
        for s in ref[n].values():
            s.ConstructionGeometry = True                                    # recién ahora: con todo auxiliar, la simetría no sabe cuál es el eje
    doc.ClearSelection2(True)
    estado = como("ISketch", doc.GetActiveSketch2()).GetConstrainedStatus()
    nombres = {n: {l: s.GetName() for l, s in R.items()} for n, R in ref.items()}
    sm.InsertSketch(True)
    f = [x for x in cp.operaciones(doc) if x.GetTypeName2() == "ProfileFeature"][-1]
    f.Name = NOMBRE
    return nombres, estado


def nombrar(doc, D: dict, nombres: dict, plano: int = 1):
    """Segundo croquis: nombres, líneas de referencia y equipos que viajan con el puente. Todo se acota a los lados del «Plano de planta», así que lo sigue."""
    sm, ext = doc.SketchManager, doc.Extension
    base = como("ISketch", next(f for f in cp.operaciones(doc) if f.Name == NOMBRE).GetSpecificFeature2())
    B = {s.GetName(): s for s in (como("ISketchSegment", x) for x in base.GetSketchSegments())}
    lado = lambda n, l: B[nombres[n][l]]
    doc.ClearSelection2(True)
    assert ext.SelectByID2(planos_de(doc)[plano], "PLANE", 0, 0, 0, False, 0, None, 0)
    sm.InsertSketch(True)
    P, seg, elegir, rel, cota, rect = herramientas(doc)
    CJ = {n: s["caja"] for n, s in D["sistemas"].items()}

    def atar(n, etiqueta, x, y, p):
        x0, _, _, z1 = CJ[n]
        cota(f"{etiqueta} x", x, y, p, lado(n, "izq"), oculta=True)
        cota(f"{etiqueta} y", x, y, p, lado(n, "abajo"), oculta=True)

    propios = {}
    for n, (dueno, (x0, z0, x1, z1)) in D["sobre"].items():
        R = propios[n] = rect(x0, z0, x1, z1)
        cota(f"{n} - largo X", x0, -z1, R["abajo"], oculta=True)
        cota(f"{n} - largo Z", x0, -z1, R["izq"], oculta=True)
        atar(dueno, f"{n} -", x0, -z1, P(R["abajo"]))
        for s in R.values():
            s.ConstructionGeometry = True
    for k, t in enumerate(D["textos"]):
        n, x, y, largo, vertical = t["n"], t["x"], t["y"], t["largo"], t.get("vertical", False)
        dueno = D["sobre"][n][0] if n in D["sobre"] else n
        sm.AddToDB = True
        g = seg(x, y, x, y + largo, aux=True) if vertical else seg(x, y, x + largo, y, aux=True)
        sm.AddToDB = False
        rel("sgVERTICAL2D" if vertical else "sgHORIZONTAL2D", g)
        cota(f"nombre {k} largo", x, y, g, oculta=True)
        atar(dueno, f"nombre {k}", x, y, P(g))
        doc.ClearSelection2(True)
        sd = como("ISelectData", como("ISelectionMgr", doc.SelectionManager).CreateSelectData())
        sd.Mark = 1                                                          # sin la marca, el texto no sigue la línea
        assert g.Select4(False, sd)
        tx = doc.InsertSketchText(x / 1000, y / 1000, 0, t["texto"], 0, 0, 0, 100, 100)
        assert tx, t["texto"]
        tx = como("ISketchText", tx)
        f = como("ITextFormat", tx.GetTextFormat())
        f.CharHeight = t.get("alto", H_TEXTO) / 1000
        f.TypeFaceName = FUENTE
        f.Bold = False
        tx.SetTextFormat(False, f)
        ini = P(g)
        for w in como("ISketch", doc.GetActiveSketch2()).GetSketchPoints2():  # el texto trae su propio punto: se une al inicio de la línea
            w = como("ISketchPoint", w)
            if w.Status != 3 and abs(w.X - x / 1000) < 1e-7 and abs(w.Y - y / 1000) < 1e-7 and tuple(w.GetID()) != tuple(ini.GetID()):
                rel("sgCOINCIDENT", w, ini)
        if "guia" in t:                                                      # del extremo del texto a una esquina del rectángulo
            l, fin = t["guia"]
            R = propios.get(n)
            q = P(R[l] if R else lado(n, l), fin)
            e = P(g, True)
            sm.AddToDB = True
            u = seg(e.X * 1000, e.Y * 1000, q.X * 1000, q.Y * 1000)
            sm.AddToDB = False
            rel("sgMERGEPOINTS" , P(u), e)
            rel("sgMERGEPOINTS" if R else "sgCOINCIDENT", P(u, True), q)
    doc.ClearSelection2(True)
    ac = como("ISketch", doc.GetActiveSketch2())
    estado = ac.GetConstrainedStatus()
    if estado != 3:
        for x in ac.GetSketchSegments():
            x = como("ISketchSegment", x)
            if x.Status != 3:
                print("suelto", x.GetName(), x.Status, x.GetType())
        for x in ac.GetSketchPoints2():
            x = como("ISketchPoint", x)
            if x.Status != 3:
                print("punto suelto", round(x.X * 1000), round(x.Y * 1000), x.Status)
    sm.InsertSketch(True)
    f = [x for x in cp.operaciones(doc) if x.GetTypeName2() == "ProfileFeature"][-1]
    f.Name = NOMBRE + " - nombres"
    return estado


def conducir(doc, D: dict, nombres: dict, comp: dict, viejo="Croquis maestro de planta", linea=None) -> list:
    """Cambia las dos relaciones en planta de cada sistema por distancias a los lados de su rectángulo que llevan la cota de posición. La altura no se toca.
    comp: {rectángulo: nombre del componente}. Al final borra el croquis viejo (o los de la lista). linea(rectángulo, lado) selecciona el lado con marca 1; por defecto, en el croquis del conjunto."""
    linea = linea or (lambda r, l: linea_de(doc, NOMBRE, nombres[r][l]))
    import numpy as np
    from armador import matriz
    from maestro import PLANO_DE_EJE, linea_de
    ext, asm, tit = doc.Extension, como("IAssemblyDoc", doc), doc.GetTitle().rsplit(".SLDASM", 1)[0]
    H = {y.Name2: y for y in (como("IComponent2", z) for z in asm.GetComponents(True))}
    mg = next(f for f in cp.operaciones(doc) if f.GetTypeName2() == "MateGroup")
    viejas, f = {}, mg.GetFirstSubFeature()
    while f:
        f = como("IFeature", f)
        m = como("IMate2", f.GetSpecificFeature2())
        E = [como("IMateEntity2", m.MateEntity(i)) for i in range(m.GetMateEntityCount())]
        if any(e.ReferenceType2 != 4 for e in E):                            # 4 = plano; la otra es una línea del croquis viejo
            viejas.setdefault(next(como("IComponent2", e.ReferenceComponent).Name2 for e in E if como("IComponent2", e.ReferenceComponent).Name2 in H), []).append(f)
        f = f.GetNextSubFeature()
    pos = {}
    for c in D["cotas"]:                                                     # lado con cota de posición de cada rectángulo
        (r0, l0), (r1, l1) = (c["entre"] * 2)[:2]
        if r0 != r1:
            for r, l in ((r0, l0), (r1, l1)):
                if r != "carpa":
                    pos.setdefault(r, set()).add(l)
    hechas = []
    for r, n in comp.items():
        c = H[n]
        T = matriz(como("IMathTransform", c.Transform2).ArrayData)
        caja = D["sistemas"][r]["caja"] if r != "carpa" else (-D["carpa"][0] / 2, -D["carpa"][1] / 2, D["carpa"][0] / 2, D["carpa"][1] / 2)
        lugar = dict(izq=caja[0], arriba=caja[1], der=caja[2], abajo=caja[3])
        assert len(viejas.get(n, [])) == 2, (n, len(viejas.get(n, [])))
        for v in viejas[n]:
            doc.ClearSelection2(True)
            v.Select2(False, 0)
            assert ext.DeleteSelection2(0)
        suyos = planos_de(como("IModelDoc2", c.GetModelDoc2()))
        for k, par in ((2, ("arriba", "abajo")), (0, ("izq", "der"))):
            l = next((x for x in par if x in pos.get(r, ())), par[0])
            i = int(np.abs(T[k, :3]).argmax())
            d = abs(T[k, 3] - lugar[l]) / 1000
            for alin, inv in ((0, False), (0, True), (1, False), (1, True)):
                doc.ClearSelection2(True)
                assert ext.SelectByID2(f"{suyos[PLANO_DE_EJE[i]]}@{n}@{tit}", "PLANE", 0, 0, 0, True, 1, None, 0) and linea(r, l), (n, k)
                m, err = asm.AddMate5(5 if d > 1e-7 else 0, alin, inv, d, d, d, 0, 0, 0, 0, 0, False, False, 0, 0)
                if m is not None and err == 1 and np.abs(matriz(como("IMathTransform", c.Transform2).ArrayData) - T).max() < 1e-2:
                    hechas.append((r, "X" if k == 0 else "Z", l, round(d * 1000, 2)))
                    break
                if m is not None:
                    doc.EditUndo2(1)
            else:
                raise RuntimeError(f"{n}: no queda en su lugar, eje {k}")
    L, f = [], mg.GetFirstSubFeature()
    while f:
        f = como("IFeature", f)
        L.append(f)
        f = f.GetNextSubFeature()
    for f, h in zip(L[-len(hechas):], hechas):                               # las nuevas quedan al final, en orden
        f.Name = f"{h[0]} - {h[1]}"
    for v in (viejo,) if isinstance(viejo, str) else viejo:
        doc.ClearSelection2(True)
        next(f for f in cp.operaciones(doc) if f.Name == v).Select2(False, 0)
        assert ext.DeleteSelection2(0)
    return hechas
