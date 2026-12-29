"""Paquete para dibujar la testera propia en SolidWorks: un STEP por pieza distinta y piezas.csv para controlar cada una.
Uso: python3 piezas.py <brep V8> <carpeta de salida>. La geometría sale de memorias/testera-carro/rev-1/testera.py, sin copiar medidas acá."""
import csv, itertools, sys
from pathlib import Path
import cadquery as cq
AQUI = Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI.parent / 'memorias/testera-carro/rev-1'))
import testera as t
V8, OUT = sys.argv[1], Path(sys.argv[2]); (OUT / 'piezas').mkdir(parents=True, exist_ok=True)
SIN = ('Bulones', 'Tornillo', 'Rodamiento')          # Toolbox y CAD de SKF
MANO = [r for r in ((a, b) for a in itertools.product((1, -1), repeat=3) for b in itertools.permutations(range(3)))]
def det(sg, p): return sg[0] * sg[1] * sg[2] * (1 if p in ((0, 1, 2), (1, 2, 0), (2, 0, 1)) else -1)
def mover(s, sg, p):                                  # gira o espeja sobre los ejes, con la caja centrada en 0
    from OCP.gp import gp_GTrsf, gp_Mat, gp_XYZ
    from OCP.BRepBuilderAPI import BRepBuilderAPI_GTransform
    m = [[sg[i] if p[i] == j else 0 for j in range(3)] for i in range(3)]
    return cq.Shape.cast(BRepBuilderAPI_GTransform(s.wrapped, gp_GTrsf(gp_Mat(*[float(v) for f in m for v in f]), gp_XYZ(0, 0, 0)), True).Shape())
def centrar(s): c = s.BoundingBox().center; return s.translate(cq.Vector(-c.x, -c.y, -c.z))
def dims(s): b = s.BoundingBox(); return [b.xlen, b.ylen, b.zlen]
def igual(a, b):                                      # 'igual' si b es a girada; 'espejo' si solo coincide espejada; None si son distintas
    if abs(a.Volume() - b.Volume()) > 1 + 1e-5 * a.Volume() or max(abs(p - q) for p, q in zip(sorted(dims(a)), sorted(dims(b)))) > .02: return None
    a, b = centrar(a), centrar(b); r = None
    for sg, p in sorted(MANO, key=lambda m: -det(*m)):
        d = dims(b)
        if any(abs(d[p[i]] - dims(a)[i]) > .02 for i in range(3)): continue
        if abs(a.intersect(mover(b, sg, p)).Volume() - a.Volume()) < 1e-4 * a.Volume():
            if det(sg, p) > 0: return 'igual'
            r = 'espejo'
    return r
def chapas(k, s):                                     # los conjuntos soldados que testera.py da fundidos en un solo cuerpo, separados chapa por chapa
    G = 1e4; c = lambda x=(-G, G), y=(-G, G), z=(-G, G): t.caja(x, y, z).val(); f = 1 if '·2' not in k else -1
    if k.startswith('Soporte'):
        X = lambda a, b: tuple(sorted((f * a, f * b))); h = (t.YP - t.S_T, t.YP); n = [t.S_X[0] + t.S_N[3], t.S_X[1] - t.S_N[3] - t.S_N[0]]
        return [('Soporte del reductor, cara vertical', s.intersect(c(z=(0, t.ZGE)))), ('Soporte del reductor, cara horizontal', s.intersect(c(y=h, z=(t.ZGE, G))))] + [('Soporte del reductor, nervio', s.intersect(c(X(x, x + t.S_N[0]), (-G, h[0]), (t.ZGE, G)))) for x in n]
    if k == 'Diafragmas':
        o = []
        for b in s.Solids():
            if b.BoundingBox().xlen < 5: o.append((k, b)); continue
            y = (t.YI, t.YI + 6.35); o += [('Diafragma de 612.5', b.intersect(c(y=(y[1], G)))), ('Platina del diafragma de 612.5', b.intersect(c(y=y, z=(t.Z0 - 30, t.Z0 + 30))))]
        return o
    return [(k, b) for b in s.Solids()]
T = {v: t.testera(v == 'motriz', V8) for v in ('motriz', 'conducida')}
D = []                                               # [nombre, sólido, {variante: [posiciones]}, variantes espejadas]
for var in T:
    for k0, s in T[var].items():
        if k0.startswith(SIN): continue
        for k, c in chapas(k0, s):
            for d in D:
                if (r := igual(d[1], c)): d[2 if r == 'igual' else 3].setdefault(var, []).append((k, c)); break
            else: D.append([k.replace(' ·2', ''), c, {var: [(k, c)]}, {}])
def nombre(d):
    n = d[0]; u = {v for x in d[2:] for v in x}
    n = {'Diafragmas': 'Diafragma', 'Barras roscadas de la garra': 'Barra roscada de la garra', 'Suplementos de la garra': 'Suplemento de la garra', 'Suplementos del soporte': 'Suplemento del soporte'}.get(n, n)
    n = T0.get(n, n); return n + ('' if len(u) == 2 else ' - ' + u.pop())
T0 = {'Anillo Seeger interior': 'Anillo Seeger de eje 80', 'Alojamiento interior': 'Alojamiento de rodamiento', 'Retén interior': 'Retén 90x110x10', 'Tapa interior': 'Tapa ciega, rodamiento fijo', 'Tapa exterior': 'Tapa del lado del motor', 'Pared lateral interior': 'Pared lateral', 'Pared lateral exterior': 'Pared lateral con 4 roscas M16', 'Alma interior': 'Alma del lado de la vía', 'Alma exterior': 'Alma del lado del motor'}
# código propuesto, subensamble (carro/ARBOL-CAD.md), material y cómo se fabrica; los códigos nuevos siguen después de TT15 para no repetir uno del CAD V8
L, M_ = 'corte láser', 'torneado y mecanizado'; CJ, AV, SM, RA = '10.04.02.01 - Cajón', '10.04.02.02 - Antivuelco', '10.04.02.03 - Soporte Motor', '10.04.02.04 - Rueda y Accionamiento'
FICHA = {'Rueda': ('RU1', RA, 'acero de 262 BHN', M_), 'Eje - motriz': ('EJ1', RA, 'SAE 4140 bonificado, 30 HRC o más', M_), 'Eje - conducida': ('EJ2', RA, 'SAE 4140 bonificado, 30 HRC o más', M_),
  'Chaveta de la rueda': ('CH1', RA, 'SAE 1045, fluencia 430 a 550 MPa', 'mecanizado'), 'Chaveta del reductor - motriz': ('CH2', RA, 'SAE 1045, fluencia 430 a 550 MPa', 'mecanizado'), 'Anillo Seeger de eje 80': ('DIN 471 80 x 2.5', RA, 'comercial', 'comercial'),
  'Casquillo de la rueda': ('CQ1', RA, 'SAE 1045, Ø90 templado a 45 HRC', M_), 'Casquillo del reductor - motriz': ('CQ2', RA, 'SAE 1045, Ø90 templado a 45 HRC', M_), 'Alojamiento de rodamiento': ('AL1', RA, 'F-36', M_), 'Retén 90x110x10': ('SKF 90X110X10 HMSA10 RG', RA, 'comercial', 'comercial'),
  'Tapa ciega, rodamiento fijo': ('TP1', RA, 'F-24', M_), 'Tapa del lado del motor - motriz': ('TP2', RA, 'F-24', M_), 'Tapa del lado del motor - conducida': ('TP3', RA, 'F-24', M_),
  'Pared lateral': ('TT16', CJ, 'F-36', L + ' y mecanizado'), 'Pared lateral con 4 roscas M16 - motriz': ('TT17', CJ, 'F-36', L + ' y mecanizado'), 'Tapa de cabecera': ('TT18', CJ, 'F-36', L + ' y roscado'), 'Barrevías': ('TT19', CJ, 'F-24', L), 'Barra roscada de la garra': ('TT20', CJ, 'F-36', 'corte y roscado'),
  'Alma del lado de la vía': ('TT21', CJ, 'F-24', L), 'Alma del lado del motor - motriz': ('TT22', CJ, 'F-24', L), 'Alma del lado del motor - conducida': ('TT23', CJ, 'F-24', L), 'Tapa superior': ('TT24', CJ, 'F-24', L), 'Fondo - motriz': ('TT25', CJ, 'F-24', L), 'Fondo - conducida': ('TT26', CJ, 'F-24', L),
  'Diafragma': ('TT27', CJ, 'F-24', L), 'Diafragma de 612.5 - conducida': ('TT28', CJ, 'F-24', L), 'Platina del diafragma de 612.5 - conducida': ('TT29', CJ, 'F-24', L), 'Brida de la columna': ('BR1-UT1', CJ, 'F-36', L + ' y roscado'), 'Brida de la diagonal': ('BR1-UT2', CJ, 'F-36', L + ' y roscado'), 'Base del larguero - conducida': ('BR1-UT3', CJ, 'F-36', L + ' y roscado'),
  'Pierna de la garra': ('TT30', AV, 'F-24', L), 'Labio de la garra': ('TT31', AV, 'F-24', L), 'Suplemento de la garra': ('TT32', AV, 'F-24', L),
  'Soporte del reductor, cara vertical - motriz': ('TT33', SM, 'F-24', L), 'Soporte del reductor, cara horizontal - motriz': ('TT34', SM, 'F-24', L), 'Soporte del reductor, nervio - motriz': ('TT35', SM, 'F-24', L), 'Suplemento del soporte - motriz': ('TT36', SM, 'F-24', L)}
F = []; usados = {}
for d in D:
    n = nombre(d); usados[n] = usados.get(n, 0) + 1
    if usados[n] > 1: n += f' ({usados[n]})'
    cod, sub, mat, fab = FICHA[n]; f = f'{len(F) + 1:02d} - {n}.step'; cq.exporters.export(cq.Workplane(d[1]), str(OUT / 'piezas' / f)); s = d[1]; c = s.Center(); b = s.BoundingBox()
    assert s.isValid() and len(s.Solids()) == 1, n; cant = lambda v: len(d[2].get(v, [])); esp = lambda v: len(d[3].get(v, []))
    F.append(dict(n=len(F) + 1, codigo=cod, pieza=n, subensamble=sub, material=mat, fabricacion=fab, motriz=cant('motriz'), motriz_espejada=esp('motriz'), conducida=cant('conducida'), conducida_espejada=esp('conducida'), caja_x=round(b.xlen, 2), caja_y=round(b.ylen, 2), caja_z=round(b.zlen, 2),
                  volumen_mm3=round(s.Volume()), kg=round(s.Volume() * t.RHO, 3), cg_x=round(c.x, 2), cg_y=round(c.y, 2), cg_z=round(c.z, 2), step=f))
with open(AQUI / 'piezas.csv', 'w', newline='', encoding='utf-8-sig') as h:
    w = csv.DictWriter(h, F[0]); w.writeheader(); w.writerows(F)
with open(AQUI / 'posiciones.csv', 'w', newline='', encoding='utf-8-sig') as h:
    w = csv.writer(h); w.writerow(['testera', 'n', 'pieza', 'cg_x', 'cg_y', 'cg_z'])
    for v in T:
        for f, d in zip(F, D):
            for k, s in d[2].get(v, []) + d[3].get(v, []): w.writerow([v, f['n'], f['pieza']] + [round(q, 2) for q in s.Center().toTuple()])
for v in ('motriz', 'conducida'):
    kg = sum(f['kg'] * (f[v] + f[v + '_espejada']) for f in F); tot = sum(s.Volume() for k, s in T[v].items() if not k.startswith(SIN)) * t.RHO
    assert abs(kg - tot) < .1, (v, kg, tot); print(v, round(kg, 1), 'kg sin bulones ni rodamientos')
assert len(F) == len(FICHA)
for f in F: print(f['n'], f['pieza'], f['motriz'], f['motriz_espejada'], f['conducida'], f['conducida_espejada'], f['caja_x'], f['caja_y'], f['caja_z'], f['kg'])
