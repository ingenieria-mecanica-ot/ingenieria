"""Propuesta de formato de memoria, iteración C (14/12/2026): cartela G8 del nudo inferior A.

Qué cambia respecto de B (pedido de Fede del 13/12, 21:31):
- Estructura completa de la plantilla de la oficina (portada, índice, normas, datos, resumen,
  demanda, verificaciones, supuestos) con la anatomía de los reportes de CalcBook adentro.
- Esquemas al estilo CalcBook: dibujo de línea (sin rellenos), cortes de pieza, ejes de trazo
  y punto, y SOLO la magnitud del paso en rojo. Cotas fuera de las piezas, sin superposiciones.
- Más esquemas: geometría del método de fuerza uniforme (UFM), diagrama de cuerpo libre de la
  cartela, detalle de la Pratt en su propio eje, corte del tubo ranurado.
- Demanda por el método de fuerza uniforme (Manual AISC 15.ª ed., parte 13), como CalcBook.
- Modos de falla que faltaban: rotura de la Pratt con retraso de cortante (D3.1 caso 5),
  filetes Pratt–G8, bordes de la cartela con la interacción 9-1 del Manual.
- Ancho de Whitmore recortado en el borde soldado al cordón (Manual 15.ª, parte 9).

Datos y esfuerzos: Rev. 0 del nudo A (rama claude/project-thread-mct6xt, verif_A.py).
Es un estudio de formato: no reemplaza a la memoria del nudo A.
Uso: python3 g8c.py  (escribe y compila salida/memoria-G8-formatoC.tex)
"""
import math, os, re, subprocess
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[2]
PLANTILLA = REPO / "plantillas" / "plantilla_memoria.tex"
SAL = AQUI / "salida"


def fm(x, d=1):
    s = f"{x:,.{d}f}".replace(",", "\u2009").replace(".", "{,}")
    return s.replace("\u2009", "\\,")


def pc(u):
    return fm(100 * u, 0) + "\\,\\%"


# =============================================================== datos
E, Fy, Fu, FEXX = 200000.0, 235.0, 370.0, 480.0            # MPa (Fu: S-B2, FEXX: S-12)
t, LG, HG = 6.35, 186.33, 144.47                            # cartela G8 1/4" (STEP 7 dic)
bP, tPn, Lov, thH = 80.0, 6.35, 79.7, 43.6                  # Pratt 80x80x6,35; solape (STEP); ángulo con la horizontal
ro, ri = 2 * tPn, tPn                                       # radios de esquina exterior e interior (STEP)
desp = 10.0                                                  # despunte de G8 en el rincón columna-cordón (STEP)
tP = 0.93 * tPn                                             # espesor de diseño (B4.2, S-C1)
bC, tC, BCh, tCh = 50.0, 4.8, 120.0, 6.35                   # columna y cordón
h_w = 6.0; a_w = 0.707 * h_w                                # filete (S-B1)
K = 1.2                                                     # pandeo de G8 (I-B2)
ranura = 8.35                                               # ancho de la ranura (STEP: t + 2)
nu = 1.5                                                    # caso I, ISO 5049-1
Nt = dict(N=89.29310899503946, lc="LC 8", pos="DER40", nudo="N15", barra="M266")
Nc = dict(N=91.15115132021097, lc="LC 11", pos="IZC27,5", nudo="N18", barra="M455")
est = lambda d: f"{d['pos']} · {d['lc']} · caso I"
iso_w = 0.2281875104089662                                  # control ISO del filete G8 (Rev. 0)

# =============================================================== geometría (mm, origen en el punto de trabajo)
u = np.array([math.cos(math.radians(thH)), math.sin(math.radians(thH))])
n = np.array([-u[1], u[0]])
x0, y0, x1, y1 = bC / 2, BCh / 2, bC / 2 + LG, BCh / 2 + HG  # cartela: caras de columna y cordón
sW = 164.5                                                  # extremo del tubo dentro de G8 (STEP)
sE = sW + Lov                                               # comienzo de la unión (borde de G8)
cR, cT = np.array([x0 + 186.33, y0 + 72.01]), np.array([x0 + 117.41, y1])   # chaflán de G8 (STEP)
G8 = [np.array(p) for p in [(x0 + desp, y0), (x1, y0), cR, cT, (x0, y1), (x0, y0 + desp)]]
lb, lc = LG - desp, HG - desp                               # largos de los filetes de interfaz
Lfree = sW - y0 / math.sin(math.radians(thH))               # I-B2: de Whitmore al borde soldado, por el eje
gl = lambda s, k: s * u + k * n                              # local (s, k) -> global
lo = lambda p: np.array([p @ u, p @ n])                      # global -> local

# =============================================================== Pratt: fluencia y rotura (D2, D3, tabla D3.1 caso 5)
ri_d = ro - tP                                              # radio interior con el espesor de diseño
Ag = bP**2 - (bP - 2 * tP)**2 - (4 - math.pi) * (ro**2 - ri_d**2)   # sección real con esquinas redondeadas
An = Ag - 2 * ranura * tP                                   # B4.3b: tubo ranurado
bb = bP / 2 - t / 2                                         # b de la tabla D3.1 caso 5
xb = bb - (2 * bb**2 + tP * bP - 2 * tP**2) / (2 * bP + 4 * bb - 4 * tP)
U = 1 - xb / Lov
Ae = An * U
phiPy = 0.90 * Fy * Ag / 1000
phiPr = 0.75 * Fu * Ae / 1000

# =============================================================== filetes Pratt–G8 (4 cordones longitudinales)
nfil = 4
qP = Nc["N"] * 1000 / (nfil * Lov)                          # N/mm por cordón
phiRw = 0.75 * 0.60 * FEXX * a_w                            # N/mm, k_ds = 1 (carga paralela al eje)
phiRbm = min(1.00 * 0.60 * Fy * tP, 0.75 * 0.60 * Fu * tP)  # metal base: pared del tubo (J4-3, J4-4)
phiRP = min(phiRw, phiRbm)

# =============================================================== Whitmore recortado en el borde de G8
def rango_k(s):
    """Tramo de la recta s = cte (normal a la Pratt) que queda dentro del contorno de G8."""
    ks = []
    P0 = gl(s, 0)
    for i in range(len(G8)):
        a, b = G8[i], G8[(i + 1) % len(G8)]
        d = b - a
        M = np.c_[n, -d]
        if abs(np.linalg.det(M)) < 1e-9:
            continue
        k, tt = np.linalg.solve(M, a - P0)
        if 0 <= tt <= 1:
            ks.append(k)
    return min(ks), max(ks)
bW0 = (bP - tP) + 2 * Lov * math.tan(math.radians(30))     # sin recorte
kmin, kmax = rango_k(sW)
kW1, kW2 = max(-bW0 / 2, kmin), min(bW0 / 2, kmax)
bW = kW2 - kW1
Aw = bW * t
phiRty = 0.90 * Fy * Aw / 1000

# pandeo (J4.4 -> E3) con la misma área de Whitmore
r = t / math.sqrt(12); esb = K * Lfree / r
Fe = math.pi**2 * E / esb**2
Fn = 0.658**(Fy / Fe) * Fy if esb <= 4.71 * math.sqrt(E / Fy) else 0.877 * Fe
phiPn = 0.90 * Fn * Aw / 1000

# bloque de corte en G8 (J4-5)
Agv = 2 * Lov * t; Ant = (bP - tP) * t
bs1, bs2 = (0.6 * Fu * Agv + Fu * Ant) / 1000, (0.6 * Fy * Agv + Fu * Ant) / 1000
phiRbs = 0.75 * min(bs1, bs2)

# =============================================================== demanda: método de fuerza uniforme (Manual 15.ª, parte 13)
P = Nc["N"]
th = math.radians(90 - thH)                                 # ángulo de la Pratt con la vertical
eb, ec = BCh / 2, bC / 2
abar, bbar = desp + lb / 2, desp + lc / 2
Kufm = eb * math.tan(th) - ec                               # (13-16)
beta = bbar
alpha = Kufm + beta * math.tan(th)                          # (13-15)
rr = math.hypot(alpha + ec, beta + eb)                      # (13-6)
Vc, Hc, Vb, Hb = beta * P / rr, ec * P / rr, eb * P / rr, alpha * P / rr
Mb = Vb * (alpha - abar) / 1000                             # (13-17), kN·m
assert abs(Hb + Hc - P * math.sin(th)) < 1e-6 and abs(Vb + Vc - P * math.cos(th)) < 1e-6
# equilibrio de momentos de la cartela alrededor del punto de trabajo (fuerzas sobre la cartela)
mom = (x0 + abar) * Vb - y0 * Hb + x0 * Vc - (y0 + bbar) * Hc + Mb * 1000
assert abs(mom) < 1e-6 * P * 100, mom                      # la Pratt pasa por el P.T.: no aporta

# =============================================================== filetes de las interfaces (DG 29, fpeak / 1,25 favg)
def interfaz(N_, V_, M_, l):
    fa = N_ * 1000 / (2 * l); fv = V_ * 1000 / (2 * l); fb = 2 * M_ * 1e6 / l**2
    fpk = math.hypot(fa + fb, fv)
    fav = 0.5 * (math.hypot(fa - fb, fv) + fpk)
    f = max(fpk, 1.25 * fav)
    ang = math.degrees(math.atan2(fa + fb, fv))
    kds = 1 + 0.5 * math.sin(math.radians(ang))**1.5
    cap = 0.75 * 0.60 * FEXX * kds * a_w
    return dict(fa=fa, fv=fv, fb=fb, fpk=fpk, fav=fav, f=f, ang=ang, kds=kds, cap=cap)
Wb = interfaz(Vb, Hb, abs(Mb), lb)
Wc = interfaz(Hc, Vc, 0.0, lc)

# bordes de la cartela: interacción plástica del Manual 15.ª, ec. 9-1
def borde(Pr, Vr, Mr, l):
    Pc = 0.90 * Fy * l * t / 1000; Vcap = 1.00 * 0.60 * Fy * l * t / 1000
    Mc = 0.90 * Fy * t * l**2 / 4 / 1e6
    ratio = Mr / Mc + (Pr / Pc)**2 + (Vr / Vcap)**4
    return dict(Pc=Pc, Vc=Vcap, Mc=Mc, ratio=ratio)
Bb = borde(Vb, Hb, abs(Mb), lb)
Bc = borde(Hc, Vc, 0.0, lc)

# =============================================================== resumen
#  (id, título, demanda, capacidad, unidad, estado, Rn nominal o None, símbolo demanda, símbolo capacidad)
chk = [
    ("pr_y", "Pratt: fluencia en el área bruta", Nt["N"], phiPy, "kN", Nt, phiPy / 0.90, r"N_t^{PR}", r"\phi_t P_n"),
    ("pr_r", "Pratt: rotura en la ranura", Nt["N"], phiPr, "kN", Nt, phiPr / 0.75, r"N_t^{PR}", r"\phi_t P_n"),
    ("pr_w", "Filetes Pratt--G8", qP, phiRP, "N/mm", Nc, None, r"q^{PR}", r"\phi R_n"),
    ("g8_y", "G8: fluencia en Whitmore", Nt["N"], phiRty, "kN", Nt, phiRty / 0.90, r"N_t^{PR}", r"\phi R_n"),
    ("g8_b", "G8: pandeo", Nc["N"], phiPn, "kN", Nc, phiPn / 0.90, r"N_c^{PR}", r"\phi_c P_n"),
    ("g8_s", "G8: bloque de corte", Nt["N"], phiRbs, "kN", Nt, phiRbs / 0.75, r"N_t^{PR}", r"\phi R_n"),
    ("w_b", "Filetes G8--cordón", Wb["f"], Wb["cap"], "N/mm", Nc, None, r"f^{w}_{b}", r"\phi R_n"),
    ("w_c", "Filetes G8--columna", Wc["f"], Wc["cap"], "N/mm", Nc, None, r"f^{w}_{c}", r"\phi R_n"),
    ("e_b", "G8: borde contra el cordón", Bb["ratio"], 1.0, "", Nc, None, r"\textstyle\sum", "1"),
    ("e_c", "G8: borde contra la columna", Bc["ratio"], 1.0, "", Nc, None, r"\textstyle\sum", "1"),
]
ix = {c[0]: i for i, c in enumerate(chk)}
gob = max(range(len(chk)), key=lambda i: chk[i][2] / chk[i][3])

# =============================================================== dibujo
def pt(p):
    return f"({p[0]:.1f},{p[1]:.1f})"

ROJO = "bad"
ZZ = 6  # amplitud del corte de pieza (mm)

def corte(a, b):
    """Línea de corte de pieza (zigzag) de a a b."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a; L = np.linalg.norm(d); e = d / L; m = np.array([-e[1], e[0]])
    pts = [a, a + 0.42 * d, a + 0.47 * d + ZZ * m, a + 0.53 * d - ZZ * m, a + 0.58 * d, b]
    return r"\draw[thin] " + " -- ".join(pt(p) for p in pts) + ";"

def linea_global(xmin=-70, xmax=260, ytop=280, sfin=345, ejes=True, soldar=True):
    """Alzado de línea al estilo CalcBook: piezas sin relleno, cortes y ejes."""
    g = []
    g.append(rf"\draw[thick] ({xmin},60) -- ({xmax},60) ({xmin},-60) -- ({xmax},-60);")
    g.append(rf"\draw[thin] ({xmin},{60-tCh}) -- ({xmax},{60-tCh}) ({xmin},{-60+tCh}) -- ({xmax},{-60+tCh});")
    g.append(corte((xmin, -60), (xmin, 60)) + corte((xmax, -60), (xmax, 60)))
    g.append(rf"\draw[thick] (-25,60) -- (-25,{ytop}) (25,60) -- (25,{ytop});")
    g.append(rf"\draw[thin] ({-25+tC},60) -- ({-25+tC},{ytop}) ({25-tC},60) -- ({25-tC},{ytop});")
    g.append(corte((-25, ytop), (25, ytop)))
    g.append(r"\draw[thick,fill=white] " + " -- ".join(pt(p) for p in G8) + " -- cycle;")
    a1, a2 = gl(sW, -bP / 2), gl(sfin, -bP / 2)
    b1, b2 = gl(sW, bP / 2), gl(sfin, bP / 2)
    g.append(rf"\draw[thick] {pt(a2)} -- {pt(a1)} -- {pt(b1)} -- {pt(b2)};")
    g.append(rf"\draw[thin,densely dashed] {pt(gl(sW,-bP/2+tP))} -- {pt(gl(sfin,-bP/2+tP))} {pt(gl(sW,bP/2-tP))} -- {pt(gl(sfin,bP/2-tP))};")
    g.append(corte(a2, b2))
    if soldar:
        g.append(rf"\draw[line width=1.4pt,densely dotted] ({x0+desp},{y0}) -- ({x1},{y0}) ({x0},{y0+desp}) -- ({x0},{y1});")
        g.append(rf"\draw[line width=1.4pt,densely dotted] {pt(gl(sW,-bP/2))} -- {pt(gl(sE,-bP/2))} {pt(gl(sW,bP/2))} -- {pt(gl(sE,bP/2))};")
    if ejes:
        g.append(rf"\draw[dash dot,very thin,black!55] ({xmin-10},0) -- ({xmax+10},0) (0,-70) -- (0,{ytop+10}) (0,0) -- {pt(gl(sfin+15,0))};")
        g.append(r"\fill (0,0) circle (3.2);")
    return "\n".join(g)

def tikz(esc, cuerpo, clip=None, extra_opts=""):
    c = rf"\clip {clip};" if clip else ""
    return (rf"\begin{{tikzpicture}}[x={esc}cm,y={esc}cm,font=\scriptsize,{extra_opts}]" + c + "\n"
            + cuerpo + "\n\\end{tikzpicture}")

def cota(a, b, txt, off, lado="above", color="black", ext=True):
    """Cota paralela al segmento a-b, desplazada off (mm) hacia la izquierda de a->b."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a; e = d / np.linalg.norm(d); m = np.array([-e[1], e[0]])
    A, B = a + off * m, b + off * m
    s = ""
    if ext:
        g = 2 * np.sign(off)
        s += rf"\draw[very thin,{color}!70] {pt(a + g*m)} -- {pt(A + 2*np.sign(off)*m)} {pt(b + g*m)} -- {pt(B + 2*np.sign(off)*m)};"
    ang = math.degrees(math.atan2(e[1], e[0]))
    if ang > 90 or ang < -90:
        ang += 180
    s += rf"\draw[dim,{color}] {pt(A)} -- {pt(B)} node[midway,{lado},sloped,inner sep=1.5pt,fill=white] {{{txt}}};"
    return s

# ---- 1) Esquema del resumen (con color, como la hoja 1 de CalcBook)
def esquema_resumen():
    g = [r"\draw[black!7,very thin] (-110,-100) grid[step=20] (330,300);"]
    g.append(r"\fill[acero!14] (-80,-60) rectangle (290,60); \fill[acero!14] (-25,60) rectangle (25,285);")
    g.append(r"\fill[nueva!22] " + " -- ".join(pt(p) for p in G8) + " -- cycle;")
    pr = [gl(sW, -bP/2), gl(345, -bP/2), gl(345, bP/2), gl(sW, bP/2)]
    g.append(r"\fill[union!30] " + " -- ".join(pt(p) for p in pr) + " -- cycle;")
    g.append(linea_global(xmin=-80, xmax=290, ytop=285, sfin=345))
    # cotas fuera de las piezas
    g.append(cota((x0, -60), (x1, -60), rf"$L^{{G8}}={fm(LG,1)}$", -22, "below", ext=False))
    g.append(rf"\draw[very thin,black!60] ({x0},{y0-3}) -- ({x0},-86) ({x1},{y0-3}) -- ({x1},-86);")
    g.append(cota((-25, y0), (-25, y1), rf"$H^{{G8}}={fm(HG,1)}$", 26, "above", ext=False))
    g.append(rf"\draw[very thin,black!60] ({x0-3},{y0}) -- (-55,{y0}) ({x0-3},{y1}) -- (-55,{y1});")
    # rótulos dentro de cada pieza, sin líneas de referencia
    g.append(r"\node[font=\footnotesize] at (62,182) {\textbf{G8}};")
    g.append(rf"\node[rotate={thH},font=\scriptsize,fill=union!30,inner sep=1pt] at {pt(gl(292,0))} {{Pratt $80\times80\times6{{,}}35$}};")
    g.append(r"\node[font=\scriptsize] at (200,-30) {cordón $120\times120\times6{,}35$};")
    g.append(r"\node[rotate=90,font=\scriptsize,fill=acero!14,inner sep=1pt] at (0,185) {columna $50\times50\times4{,}8$};")
    g.append(r"\node[anchor=north east,inner sep=2pt] at (-3,-3) {P.T.};")
    return tikz(0.0215, "\n".join(g), clip="(-100,-100) rectangle (300,292)")

# ---- 2) Pictogramas de línea (alzado)
CLIP_G = "(-45,-35) rectangle (240,250)"
def pic_g(rojo, esc=0.0178):
    return tikz(esc, linea_global(xmin=-45, xmax=240, ytop=250, sfin=330) + "\n" + rojo, clip=CLIP_G)

def pic_eb_ec():
    s = cota((-35, 0), (-35, 60), r"$e_b$", 0, "left", ROJO, ext=False)
    s += rf"\draw[{ROJO},very thin] (-38,0) -- (-30,0) (-38,60) -- (-30,60);"
    s += cota((0, 225), (25, 225), r"$e_c$", 0, "above", ROJO, ext=False)
    return pic_g(s)

def pic_ab():
    s = cota((x0, y0 + 14), (x0 + abar, y0 + 14), r"$\bar\alpha$", 0, "above", ROJO, ext=False)
    s += rf"\draw[{ROJO},very thin] ({x0+abar},{y0+5}) -- ({x0+abar},{y0+20});"
    s += cota((x0 + 16, y0), (x0 + 16, y0 + bbar), r"$\bar\beta$", 0, "right", ROJO, ext=False)
    s += rf"\draw[{ROJO},very thin] ({x0+8},{y0+bbar}) -- ({x0+24},{y0+bbar});"
    s += rf"\fill[{ROJO}] ({x0+abar},{y0}) circle (3.5) ({x0},{y0+bbar}) circle (3.5);"
    return pic_g(s)

def pic_alfa():
    s = cota((x0, y0 + 14), (x0 + alpha, y0 + 14), r"$\alpha$", 0, "above", ROJO, ext=False)
    s += rf"\draw[{ROJO},very thin] ({x0+alpha},{y0+5}) -- ({x0+alpha},{y0+20});"
    s += rf"\draw[{ROJO},densely dashed,thin] ({x0+alpha},{y0}) -- (0,0) -- ({x0},{y0+beta});"
    return pic_g(s)

def pic_whit():
    A1, A2 = gl(sW, kW1), gl(sW, kW2)
    s = rf"\draw[{ROJO},line width=1.6pt] {pt(A1)} -- {pt(A2)};"
    s += rf"\draw[{ROJO},thin,densely dashed] {pt(gl(sE,-(bP-tP)/2))} -- {pt(gl(sW,-bW0/2))} {pt(gl(sE,(bP-tP)/2))} -- {pt(gl(sW,bW0/2))};"
    s += rf"\fill[{ROJO}] {pt(A1)} circle (3);"
    s += rf"\node[{ROJO},anchor=south east,inner sep=1pt] at {pt(A2)} {{$b_W$}};"
    return pic_g(s)

def pic_lpandeo():
    a, b = gl(sW, 0), gl(sW - Lfree, 0)
    s = rf"\draw[{ROJO},line width=1.6pt] {pt(a)} -- {pt(b)};"
    s += cota(a, b, r"$L$", 16, "above", ROJO)
    s += rf"\draw[{ROJO},very thin] {pt(gl(sW,kW1))} -- {pt(gl(sW,kW2))};"
    return pic_g(s)

def pic_sold_int():
    s = rf"\draw[{ROJO},line width=2.2pt,densely dotted] ({x0+desp},{y0}) -- ({x1},{y0});"
    s += rf"\draw[{ROJO},line width=2.2pt,densely dotted] ({x0},{y0+desp}) -- ({x0},{y1});"
    s += rf"\node[{ROJO},anchor=north] at ({(x0+x1)/2},{y0-9}) {{$l_b$}};"
    s += rf"\node[{ROJO},anchor=east] at ({x0-31},{(y0+y1)/2}) {{$l_c$}};"
    return pic_g(s)

# ---- 3) Pictogramas en el eje de la Pratt (vista girada)
def linea_local(s0=120, s1=330):
    """Detalle con la Pratt horizontal: G8 entera, tubo y filetes."""
    g = []
    poly = [lo(p) for p in G8]
    g.append(r"\draw[thick] " + " -- ".join(pt(p) for p in poly) + " -- cycle;")
    g.append(rf"\draw[line width=1.4pt,densely dotted] {pt(poly[4])} -- {pt(poly[0])} -- {pt(poly[1])};")
    g.append(rf"\draw[thick] ({s1},{-bP/2}) -- ({sW},{-bP/2}) -- ({sW},{bP/2}) -- ({s1},{bP/2});")
    g.append(rf"\draw[thin,densely dashed] ({sW},{-bP/2+tP}) -- ({s1},{-bP/2+tP}) ({sW},{bP/2-tP}) -- ({s1},{bP/2-tP});")
    g.append(corte((s1, -bP / 2), (s1, bP / 2)))
    g.append(rf"\draw[line width=1.4pt,densely dotted] ({sW},{-bP/2}) -- ({sE},{-bP/2}) ({sW},{bP/2}) -- ({sE},{bP/2});")
    g.append(rf"\draw[dash dot,very thin,black!55] ({s0-60},0) -- ({s1+12},0);")
    return "\n".join(g)

CLIP_L = "(48,-112) rectangle (342,138)"
def pic_l(rojo, esc=0.0215):
    """Zoom de la unión Pratt-G8 en el alzado; lo rojo se dibuja en coordenadas del eje de la Pratt (s, k)."""
    return tikz(esc, linea_global(xmin=-45, xmax=260, ytop=260, sfin=330) + "\n"
                + rf"\begin{{scope}}[rotate={thH}]" + rojo + r"\end{scope}", clip="(55,30) rectangle (262,232)")

def pic_lov():
    s = rf"\draw[{ROJO},line width=2.2pt,densely dotted] ({sW},{-bP/2}) -- ({sE},{-bP/2}) ({sW},{bP/2}) -- ({sE},{bP/2});"
    s += cota((sW, 18), (sE, 18), rf"$L_{{ov}}$", 0, "above", ROJO, ext=False)
    return pic_l(s)

def pic_bloque():
    w = (bP - tP) / 2
    s = rf"\draw[{ROJO},line width=1.6pt] ({sE},{-w}) -- ({sW},{-w}) -- ({sW},{w}) -- ({sE},{w});"
    s += rf"\node[{ROJO},anchor=east,inner sep=2pt] at ({sW},0) {{$A_{{nt}}$}};"
    s += rf"\node[{ROJO},anchor=south,inner sep=6pt] at ({(sW+sE)/2},{bP/2}) {{$A_{{gv}}$}};"
    return pic_l(s)

def pic_whit_local():
    s = rf"\draw[{ROJO},line width=1.6pt] ({sW},{kW1}) -- ({sW},{kW2});"
    s += rf"\draw[{ROJO},thin,densely dashed] ({sE},{-(bP-tP)/2}) -- ({sW},{-bW0/2}) ({sE},{(bP-tP)/2}) -- ({sW},{bW0/2});"
    s += rf"\draw[{ROJO},thin] ({sE-26},{(bP-tP)/2 + 26*math.tan(math.radians(30)):.1f}) arc (150:180:26);"
    s += rf"\node[{ROJO},anchor=south] at ({sE-30},{(bP-tP)/2+16}) {{$30^\circ$}};"
    s += rf"\node[{ROJO},anchor=east,inner sep=2pt] at ({sW},{kW2-10}) {{$b_W$}};"
    return pic_l(s)

# ---- 4) Corte del tubo ranurado (tabla D3.1, caso 5)
def pic_corte_tubo():
    B = H = bP; tt = tP; tp = t
    g = [rf"\draw[thick] ({-H/2},{-B/2}) rectangle ({H/2},{B/2}); \draw[thin] ({-H/2+tt},{-B/2+tt}) rectangle ({H/2-tt},{B/2-tt});",
         rf"\fill[white] ({-H/2-1},{-ranura/2}) rectangle ({H/2+1},{ranura/2});",
         rf"\draw[thick,fill=black!8] (-66,{-tp/2}) rectangle (66,{tp/2});",
         rf"\draw[dash dot,very thin,black!55] (-75,0) -- (75,0) (0,-48) -- (0,48);",
         rf"\fill[{ROJO}] (0,{tp/2+xb}) circle (2.4);"]
    g.append(cota((-H/2, B/2), (H/2, B/2), r"$H$", 10, "above", ext=False))
    g.append(cota((H/2 + 12, tp/2), (H/2 + 12, B/2), r"$b$", 0, "right", ext=False))
    g.append(rf"\draw[very thin] ({H/2+2},{tp/2}) -- ({H/2+16},{tp/2}) ({H/2+2},{B/2}) -- ({H/2+16},{B/2});")
    g.append(cota((-H/2 - 12, tp/2), (-H/2 - 12, tp/2 + xb), r"$\bar x$", 0, "left", ROJO, ext=False))
    g.append(rf"\draw[{ROJO},very thin] ({-H/2-16},{tp/2+xb}) -- (-2,{tp/2+xb}) ({-H/2-16},{tp/2}) -- ({-H/2-2},{tp/2});")
    g.append(r"\node[anchor=north west,inner sep=1pt] at (44,-8) {$t_p$};")
    g.append(rf"\node[anchor=north,inner sep=1pt] at ({-H/2+tt+8},{-B/2+tt+2}) {{$t$}};")
    return tikz(0.03, "\n".join(g), clip="(-80,-50) rectangle (80,58)")

# ---- 5) Diagrama de cuerpo libre de G8 (método de fuerza uniforme)
def dcl_g8():
    Lf = 52
    xa = x0 + abar; yb = y0 + bbar
    g = [r"\draw[thick,fill=nueva!10] " + " -- ".join(pt(p) for p in G8) + " -- cycle;"]
    g.append(rf"\draw[dash dot,very thin,black!55] (0,0) -- {pt(gl(330,0))} (0,0) -- (0,{y1+20}) (-12,0) -- (40,0);")
    g.append(r"\fill (0,0) circle (3); \node[anchor=north east,inner sep=2pt] at (0,0) {P.T.};")
    g.append(rf"\draw[very thin] (0,48) arc (90:{thH}:48); \node[inner sep=0pt] at ({58*math.cos(math.radians(67)):.1f},{58*math.sin(math.radians(67)):.1f}) {{$\theta$}};")
    V = r"\draw[-{Stealth[length=2.6mm]},very thick,ok]"
    lab = lambda p, txt, anc: rf"\node[anchor={anc},inner sep=2pt,ok!60!black] at {pt(p)} {{{txt}}};"
    # interfaz con el cordón: V_b (normal), H_b (corte), M_b
    g.append(rf"{V} ({xa},{y0-Lf}) -- ({xa},{y0-2});" + lab((xa + 3, y0 - Lf + 6), rf"$V_b={fm(Vb,1)}\kN$", "west"))
    g.append(rf"{V} ({xa+40},{y0-10}) -- ({xa+40+Lf},{y0-10});" + lab((xa + 40 + Lf / 2, y0 - 14), rf"$H_b={fm(Hb,1)}\kN$", "north"))
    g.append(rf"\draw[momento] ({xa+14},{y0+32}) arc (0:270:13);")
    g.append(rf"\node[union,anchor=west] at ({xa+18},{y0+36}) {{$M_b={fm(abs(Mb),2)}\kNm$}};")
    # interfaz con la columna: H_c (normal), V_c (corte)
    g.append(rf"{V} ({x0-Lf},{yb+20}) -- ({x0-2},{yb+20});" + lab((x0 - Lf / 2, yb + 24), rf"$H_c={fm(Hc,1)}\kN$", "south"))
    g.append(rf"{V} ({x0-12},{yb-12-Lf}) -- ({x0-12},{yb-12});" + lab((x0 - 16, yb - 12 - Lf + 8), rf"$V_c={fm(Vc,1)}\kN$", "east"))
    g.append(rf"\fill[ok] ({xa},{y0}) circle (2.6) ({x0},{yb}) circle (2.6);")
    # fuerza de la Pratt (compresión: empuja la cartela hacia el P.T.)
    a, b = gl(330, 0), gl(sE - 20, 0)
    g.append(rf"\draw[carga] {pt(a)} -- {pt(b)}; \node[bad,anchor=south west,inner sep=2pt] at {pt(a)} {{$P={fm(P,1)}\kN$}};")
    return tikz(0.026, "\n".join(g), clip="(-130,-25) rectangle (330,262)")

# =============================================================== bloques LaTeX
CAB = r"""
% --- bloques del formato C
\usepackage{needspace}
\definecolor{banda}{HTML}{EEF4EF}
\newcommand{\okbox}{\fcolorbox{ok}{white}{\scriptsize\bfseries\textcolor{ok}{OK}}}
\newcommand{\nobox}{\fcolorbox{bad}{white}{\scriptsize\bfseries\textcolor{bad}{NO}}}
% \chequeo{título}{estado de carga}{demanda}{capacidad}{DCR}{estado}
\newcommand{\chequeo}[6]{\par\needspace{16\baselineskip}\bigskip\noindent
  {\setlength{\fboxsep}{6pt}\colorbox{banda}{\begin{minipage}{\dimexpr\linewidth-12pt}
  \begin{tabularx}{\linewidth}{@{}X l l c c@{}}
  {\large\bfseries #1} & {\scriptsize\color{black!60}Demanda} & {\scriptsize\color{black!60}Capacidad} & {\scriptsize\color{black!60}DCR} & \\[-1pt]
  {\footnotesize\itshape\color{black!65}#2} & {\small #3} & {\small #4} & \textbf{#5} & #6
  \end{tabularx}\end{minipage}}}\par\nopagebreak\medskip}
% \tema{subtítulo dentro de un chequeo}
\newcommand{\tema}[1]{\par\needspace{10\baselineskip}\medskip\noindent{\bfseries\color{black!85}#1}\par\vspace{-5pt}\noindent{\color{black!70}\rule{\linewidth}{0.5pt}}\par\nopagebreak}
% \paso{título}{explicación}{ecuación}{referencia}
\newcommand{\paso}[4]{\par\noindent\begin{minipage}{\linewidth}\textbf{\small #1}\par
  \ifx&#2&\else{\small\color{black!75}#2\par}\fi #3
  \ifx&#4&\else\hfill{\footnotesize\itshape\color{black!60}#4}\par\fi\end{minipage}\par\medskip}
% \pasofig{título}{explicación}{ecuación}{referencia}{figura}
\newcommand{\pasofig}[5]{\par\noindent\begin{minipage}{\linewidth}
  \begin{minipage}[t]{0.60\linewidth}\vspace{0pt}\textbf{\small #1}\par
  \ifx&#2&\else{\small\color{black!75}#2\par}\fi #3\end{minipage}\hfill
  \begin{minipage}[t]{0.37\linewidth}\vspace{2pt}\centering #5\end{minipage}\par
  \ifx&#4&\else\vspace{2pt}\hfill{\footnotesize\itshape\color{black!60}#4}\par\fi\end{minipage}\par\medskip}
\newcommand{\grupo}[1]{\multicolumn{3}{@{}l}{\small\bfseries #1}\\[-2pt]\cmidrule(r){1-3}}
"""

def al(*lineas):
    return (r"\par\vspace{3pt}\hspace*{1.4em}$\displaystyle\begin{aligned}" + "\\\\[2pt]\n".join(lineas)
            + r"\end{aligned}$\par\vspace{2pt}")

def paso(tit, eq, ref="", exp="", fig=None):
    if fig:
        return f"\\pasofig{{{tit}}}{{{exp}}}{{{eq}}}{{{ref}}}{{{fig}}}\n"
    return f"\\paso{{{tit}}}{{{exp}}}{{{eq}}}{{{ref}}}\n"

def unid(un):
    return {"kN": r"\kN", "N/mm": r"\,\mathrm{N/mm}", "": ""}[un]

def chequeo(cid):
    _, tit, d, c, un, e, _, sd, sc = chk[ix[cid]]
    d_txt = f"${sd}={fm(d, 2 if un=='' else 1)}{unid(un)}$"
    c_txt = f"${sc}={fm(c, 2 if un=='' else 1)}{unid(un)}$"
    okb = r"\okbox" if d <= c else r"\nobox"
    return f"\\chequeo{{{tit}}}{{{est(e)}}}{{{d_txt}}}{{{c_txt}}}{{{fm(d/c,2)}}}{{{okb}}}\n"

def caja(x, un):
    return rf"\boxed{{{x}{unid(un)}}}"

tx = []
# ------------------------------------------------------------------ 1. objeto
tx.append(r"""
\section{Objeto, alcance y revisiones}
Esta memoria verifica la cartela G8 del nudo inferior A del puente recuperador (Scrapper): la chapa de ¼″ que recibe la diagonal Pratt y la une al cordón inferior y a la columna, con todas sus uniones. Es la propuesta de formato C. Sigue la estructura de la plantilla de la oficina y, dentro de ella, el orden de los reportes de CalcBook: primero los datos y el resumen, después la demanda en cada unión y por último cada verificación paso a paso, con un esquema que muestra la magnitud que se calcula.

\textbf{Fuera del alcance:} las paredes del cordón y de la columna bajo la cartela (AISC 360-22, cap.~K, sin leer en esta sesión) y el control ISO 5049-1 completo de cada modo. Ambos siguen en la Rev.~0 del nudo A.

\begin{center}\small\begin{tabular}{@{}l l p{10cm}@{}}\toprule Rev. & Fecha & Cambio\\\midrule
A & 13 dic 2026 & Formato A (bloques propios): descartado por Fede.\\
B & 13 dic 2026 & Formato B: plantilla anterior + anatomía de CalcBook.\\
C & 14 dic 2026 & Estructura completa de la plantilla, esquemas de línea, demanda por el método de fuerza uniforme y modos de falla que faltaban.\\\bottomrule
\end{tabular}\end{center}

\section{Normas y documentos de referencia}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Norma o documento & Uso & Estado\\\midrule
ISO 5049-1:1994 & Cargas, casos y factores $\nu$ (ya aplicados por RISA) & Rige cargas\\
ANSI/AISC 360-22 & Resistencias: B4, D2, D3, E3, F11, J2, J4 & Rige resistencias\\
AISC Steel Construction Manual, 15.ª ed. & Parte 9: Whitmore y ec.~9-1; parte 13: método de fuerza uniforme & Complemento\\
AISC Design Guide 29 (2014) & Filetes de interfaz: $f_{peak}$ y $1{,}25 f_{avg}$; $K$ de la cartela & Complemento\\
AWS D1.1/D1.1M:2020 & 4.4.2 (largo y garganta), tabla 7.7 (cateto mínimo) & Rige soldadura\\
RISA-3D V19\_V2 & Esfuerzos por barra, nudo y combinación, ya $\times\nu$ & Dato\\\bottomrule
\end{tabularx}\end{center}
La 15.ª edición del Manual reemplaza a la 16.ª, que no está en la bibliografía. Lo que se cita de ella queda marcado para revisarlo si aparece la 16.ª.

\textbf{Interpretaciones (a confirmar por el responsable):}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{I-B2} (Rev.~0): pandeo de G8 con $K=1{,}2$ y $L=77\mm$, desde la sección de Whitmore hasta el borde soldado al cordón. La práctica del Manual y de la DG~29 es $K=0{,}5$ con el largo promedio; aquí se mantiene la de la Rev.~0, que es más conservadora.
\item \textbf{I-C1} (nueva): en el método de fuerza uniforme, el borde contra el cordón se toma como el más rígido (más largo y sobre pared más gruesa). Por eso $\beta=\bar\beta$ y el momento por $\alpha\ne\bar\alpha$ queda en esa interfaz (Manual 15.ª, ec.~13-15 a 13-17). Reemplaza al reparto elástico del grupo en L de la Rev.~0 (I-B6).
\item \textbf{I-C2} (nueva): en los bordes de G8 no se considera pandeo lateral (F11.2), porque están soldados en todo su largo.
\end{itemize}
""")

# ------------------------------------------------------------------ 3. datos de entrada
tx.append(r"""
\section{Datos de entrada}
\begin{center}""" + esquema_resumen() + r"""\end{center}
\vspace{-4pt}
{\footnotesize Esquema del nudo en alzado. Cotas en mm, tomadas del STEP 10.03 del 7 dic 2026. P.T.: punto de trabajo, nudo de RISA donde se cortan los ejes. Contorno de G8, ranura, solape y radios de la Pratt medidos en el STEP.}

\medskip\noindent
\begin{minipage}[t]{0.32\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Cartela G8}
$t^{G8}$ & """ + fm(t, 2) + r""" & mm\\
$L^{G8}$ & """ + fm(LG, 2) + r""" & mm\\
$H^{G8}$ & """ + fm(HG, 2) + r""" & mm\\
$F_y^{G8}$ & """ + fm(Fy, 0) + r""" & MPa\\
$F_u^{G8}$ & """ + fm(Fu, 0) + r"""\supu{S-B2} & MPa\\
$E$ & 200\,000 & MPa\\
\end{tabular}\end{minipage}\hfill
\begin{minipage}[t]{0.32\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Diagonal Pratt}
$B^{PR}=H^{PR}$ & """ + fm(bP, 0) + r""" & mm\\
$t^{PR}$ nominal & """ + fm(tPn, 2) + r""" & mm\\
$t^{PR}$ de diseño & """ + fm(tP, 2) + r""" & mm\\
$\theta^{PR}$ (horiz.) & """ + fm(thH, 1) + r""" & $^\circ$\\
$L_{ov}^{PR}$ & """ + fm(Lov, 1) + r""" & mm\\
ranura & """ + fm(ranura, 2) + r""" & mm\\
despunte $d$ & """ + fm(desp, 0) + r""" & mm\\
\end{tabular}\end{minipage}\hfill
\begin{minipage}[t]{0.32\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Soldadura y apoyos}
$h^{w}$ (cateto) & """ + fm(h_w, 1) + r"""\supu{S-B1} & mm\\
$a^{w}=0{,}707\,h^w$ & """ + fm(a_w, 2) + r""" & mm\\
$F_{EXX}$ (E70) & """ + fm(FEXX, 0) + r"""\supu{S-12} & MPa\\
$e_b$ (cordón) & """ + fm(eb, 1) + r""" & mm\\
$e_c$ (columna) & """ + fm(ec, 1) + r""" & mm\\
\end{tabular}\end{minipage}

\smallskip{\footnotesize Superíndices: G8 = cartela; PR = diagonal Pratt; w = filete. Acero F-24 de la Rev.~0 del nudo A.}
""")

# ------------------------------------------------------------------ 4. resumen
tx.append(r"""
\section{Resumen de verificaciones}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}X l r r r c@{}}\toprule
Verificación & Estado que gobierna & Demanda & Capacidad & DCR & \\\midrule
""")
for i, (cid, tit, d, c, un, e, Rn, *_ ) in enumerate(chk):
    B = (lambda s: f"\\textbf{{{s}}}") if i == gob else (lambda s: s)
    dd = 2 if un == "" else 1
    tx.append(f"{B(tit)} & \\textit{{\\footnotesize {est(e)}}} & {B(fm(d,dd))} & {B(fm(c,dd))}~{{\\footnotesize {un}}} & {B(fm(d/c,2))} & {r'\okbox' if d<=c else r'\nobox'}\\\\\n")
tx.append(r"""\bottomrule\end{tabularx}\end{center}
{\footnotesize DCR: relación demanda/capacidad (\emph{demand-to-capacity ratio}). En negrita, la que gobierna. Demanda de RISA, ya $\times\nu$; capacidad $\phi R_n$ de AISC 360-22 (LRFD). Control ISO 5049-1 del filete G8 (Rev.~0): """ + pc(iso_w) + r""".}

\subsection*{Desglose de factores (D-65/D-66)}
\begin{center}\small\begin{tabular}{@{}l r r r r r r@{}}\toprule
Verificación & RISA $\times\nu$ & sin $\nu$ & $R_n$ & $\phi$ & DCR & FS global\\\midrule
""")
for cid, tit, d, c, un, e, Rn, *_ in chk:
    if Rn is None:
        continue
    tx.append(f"{tit} & {fm(d,1)} & {fm(d/nu,1)} & {fm(Rn,1)} & {fm(c/Rn,2)} & {fm(d/c,2)} & {fm(Rn/(d/nu),2)}\\\\\n")
tx.append(r"""\bottomrule\end{tabular}\end{center}
{\footnotesize kN. FS global $=R_n/(\text{RISA}/\nu)$, con $\nu=1{,}5$ (caso I). El esquema de factores ISO~5049-1 $\to$ AISC~360-22 está pendiente de decisión: acá se muestra el de D-65/D-66.}
""")

# ------------------------------------------------------------------ 5. demanda
tx.append(r"""
\section{Cálculo de la demanda}
\subsection{Estados de carga}
Esfuerzos de RISA tal como salen del reporte, ya multiplicados por $\nu$. Cada verificación usa un solo estado, sin mezclar combinaciones.
\begin{center}\small\begin{tabular}{@{}l l l l l r l@{}}\toprule
Estado & Posición & Combinación & Nudo & Barra & $N^{PR}$ [kN] & Gobierna\\\midrule
""" + f"Tracción & {Nt['pos']} & {Nt['lc']} (caso I) & {Nt['nudo']} & {Nt['barra']} & {fm(Nt['N'],2)} & fluencia, rotura, Whitmore, bloque\\\\\n"
      + f"Compresión & {Nc['pos']} & {Nc['lc']} (caso I) & {Nc['nudo']} & {Nc['barra']} & {fm(Nc['N'],2)} & pandeo, filetes, bordes\\\\\n" + r"""\bottomrule\end{tabular}\end{center}
Los filetes y los bordes se verifican con la mayor fuerza en valor absoluto ($P=N_c^{PR}$). Con la Pratt traccionada, las fuerzas son las mismas con el signo cambiado.

\subsection{Geometría del método de fuerza uniforme}
El método reparte la fuerza de la Pratt entre las dos uniones de la cartela de modo que cada una reciba fuerzas sin momento. Para eso los centroides de las uniones tienen que cumplir la ec.~13-1. Si la geometría real no la cumple, aparece un momento en la interfaz más rígida.
""")
tx.append(paso("Excentricidades de las piezas de apoyo",
    al(rf"e_b &= \tfrac12\,B^{{ch}} = \tfrac12\,({fm(BCh,0)}\mm) = {fm(eb,1)}\mm",
       rf"e_c &= \tfrac12\,b^{{col}} = \tfrac12\,({fm(bC,0)}\mm) = {fm(ec,1)}\mm"),
    "Manual AISC 15.ª, parte 13, definiciones de la ec.~13-1",
    "Mitad de la altura del cordón y mitad del ancho de la columna, desde el punto de trabajo.", pic_eb_ec()))
tx.append(paso("Ángulo de la Pratt con la vertical",
    al(rf"\theta &= 90^\circ-\theta^{{PR}} = 90^\circ-{fm(thH,1)}^\circ = {fm(90-thH,1)}^\circ"),
    "Manual AISC 15.ª, fig.~13-2", "El método mide el ángulo desde el eje de la columna."))
tx.append(paso("Centroides reales de las uniones",
    al(rf"l_b &= L^{{G8}}-d = {fm(LG,2)}-{fm(desp,0)} = {fm(lb,2)}\mm",
       rf"l_c &= H^{{G8}}-d = {fm(HG,2)}-{fm(desp,0)} = {fm(lc,2)}\mm",
       rf"\bar\alpha &= d+\tfrac12\,l_b = {fm(desp,0)}+\tfrac12\,({fm(lb,2)}) = {fm(abar,2)}\mm",
       rf"\bar\beta &= d+\tfrac12\,l_c = {fm(desp,0)}+\tfrac12\,({fm(lc,2)}) = {fm(bbar,2)}\mm"),
    "Geometría (STEP)", r"$d$: despunte de G8 en el rincón columna--cordón. $\bar\alpha$ se mide desde la cara de la columna y $\bar\beta$ desde la cara del cordón.", pic_ab()))
tx.append(paso("Centroide ideal de la unión con el cordón",
    al(r"K &= e_b\tan\theta-e_c",
       rf"&= ({fm(eb,1)}\mm)\tan{fm(90-thH,1)}^\circ-{fm(ec,1)}\mm = {fm(Kufm,2)}\mm",
       r"\alpha &= K+\bar\beta\tan\theta",
       rf"&= {fm(Kufm,2)}\mm+({fm(bbar,2)}\mm)\tan{fm(90-thH,1)}^\circ = {fm(alpha,2)}\mm"),
    "Manual AISC 15.ª, ec.~13-16 y 13-15",
    r"Con $\beta=\bar\beta$ (I-C1). Como $\alpha\ne\bar\alpha$, la unión con el cordón recibe un momento.", pic_alfa()))
tx.append(paso("Distancia del centroide de la unión al punto de trabajo",
    al(r"r &= \sqrt{(\alpha+e_c)^2+(\beta+e_b)^2}",
       rf"&= \sqrt{{({fm(alpha,2)}+{fm(ec,1)})^2+({fm(beta,2)}+{fm(eb,1)})^2}}\mm = {fm(rr,2)}\mm"),
    "Manual AISC 15.ª, ec.~13-6"))
tx.append(r"\subsection{Fuerzas en las interfaces}" + "\n")
tx.append(paso("Unión con la columna",
    al(r"V_c &= \frac{\beta}{r}\,P = \frac{" + fm(beta, 2) + r"}{" + fm(rr, 2) + r"}\," + f"({fm(P,2)}\\kN) = {fm(Vc,2)}\\kN",
       r"H_c &= \frac{e_c}{r}\,P = \frac{" + fm(ec, 1) + r"}{" + fm(rr, 2) + r"}\," + f"({fm(P,2)}\\kN) = {fm(Hc,2)}\\kN"),
    "Manual AISC 15.ª, ec.~13-2 y 13-3", r"$V_c$: corte a lo largo de la columna; $H_c$: fuerza normal a la cara."))
tx.append(paso("Unión con el cordón",
    al(r"V_b &= \frac{e_b}{r}\,P = \frac{" + fm(eb, 1) + r"}{" + fm(rr, 2) + r"}\," + f"({fm(P,2)}\\kN) = {fm(Vb,2)}\\kN",
       r"H_b &= \frac{\alpha}{r}\,P = \frac{" + fm(alpha, 2) + r"}{" + fm(rr, 2) + r"}\," + f"({fm(P,2)}\\kN) = {fm(Hb,2)}\\kN",
       r"M_b &= V_b\,(\alpha-\bar\alpha) = " + f"({fm(Vb,2)}\\kN)({fm(alpha,2)}-{fm(abar,2)})\\mm = {fm(Mb,3)}\\kNm"),
    "Manual AISC 15.ª, ec.~13-4, 13-5 y 13-17", r"$H_b$: corte a lo largo del cordón; $V_b$: fuerza normal a la cara."))
tx.append(r"""\begin{center}""" + dcl_g8() + r"""\end{center}
\vspace{-6pt}{\footnotesize Diagrama de cuerpo libre de G8, estado """ + est(Nc) + r""". Fuerzas que las uniones ejercen sobre la cartela (verde) y fuerza de la Pratt (rojo).}

\paso{Control de equilibrio}{}{""" + al(
    rf"H_b+H_c &= {fm(Hb,2)}+{fm(Hc,2)} = {fm(Hb+Hc,2)}\kN = P\sin\theta = {fm(P*math.sin(th),2)}\kN",
    rf"V_b+V_c &= {fm(Vb,2)}+{fm(Vc,2)} = {fm(Vb+Vc,2)}\kN = P\cos\theta = {fm(P*math.cos(th),2)}\kN",
    r"\textstyle\sum M_{P.T.} &= 0 \quad\text{(verificado por código)}") + r"""}{Estática}
""")

# ------------------------------------------------------------------ 6. verificaciones
tx.append(r"\section{Verificaciones}" + "\n")
# 6.1 Pratt fluencia
tx.append(chequeo("pr_y"))
tx.append(r"\tema{Área bruta del tubo}" + "\n")
tx.append(paso("Espesor de diseño de la pared",
    al(rf"t^{{PR}} &= 0{{,}}93\,t_{{nom}} = 0{{,}}93\,({fm(tPn,2)}\mm) = {fm(tP,2)}\mm"),
    "AISC 360-22 B4.2", "Tubo con costura, fuera de ASTM A1065 y A1085 (regla de Fede del 10 dic: 0,93 t en tubos con costura)."))
tx.append(paso("Área bruta",
    al(r"A_g^{PR} &= B^2-(B-2t)^2-(4-\pi)\,(r_o^2-r_i^2)",
       rf"&= {fm(bP,0)}^2-({fm(bP,0)}-2\cdot{fm(tP,2)})^2-(4-\pi)\,({fm(ro,1)}^2-{fm(ri_d,2)}^2) = {fm(Ag,0)}\mmc"),
    "AISC 360-22 B4.3a", r"Sección real del STEP: radio exterior de esquina $r_o=2\,t_{nom}={fm(ro,1)}\mm$; interior $r_i=r_o-t^{PR}$."))
tx.append(paso("Resistencia de diseño a fluencia",
    al(r"\phi_t P_n &= \phi_t\,F_y\,A_g^{PR}", rf"&= 0{{,}}90\,({fm(Fy,0)}\MPa)\,({fm(Ag,0)}\mmc) = {caja(fm(phiPy,1),'kN')}"),
    "AISC 360-22 D2(a), ec.~(D2-1)"))
# 6.2 Pratt rotura
tx.append(chequeo("pr_r"))
tx.append(r"\tema{Área neta efectiva en la ranura}" + "\n")
tx.append(paso("Área neta",
    al(r"A_n^{PR} &= A_g^{PR}-2\,s_r\,t^{PR}", rf"&= {fm(Ag,0)}-2\,({fm(ranura,2)})({fm(tP,2)}) = {fm(An,0)}\mmc"),
    "AISC 360-22 B4.3b (tubo ranurado soldado a una cartela)", r"Se descuenta el material que se saca para la ranura en las dos paredes; $s_r$ = ancho de la ranura (S-C3)."))
tx.append(paso("Excentricidad de la unión",
    al(r"b &= \tfrac12\,B^{PR}-\tfrac12\,t^{G8} = " + f"{fm(bP/2,1)}-{fm(t/2,3)} = {fm(bb,2)}\\mm",
       r"\bar x &= b-\frac{2b^2+t\,H-2t^2}{2H+4b-4t}",
       r"&= " + fm(bb, 2) + r"-\frac{" + f"{fm(2*bb**2,0)}+{fm(tP*bP,0)}-{fm(2*tP**2,0)}" + r"}{" + f"{fm(2*bP,0)}+{fm(4*bb,1)}-{fm(4*tP,1)}" + r"} = " + f"{fm(xb,2)}\\mm"),
    "AISC 360-22 tabla D3.1, caso 5", r"Distancia de la cara de la cartela al centroide de medio tubo.", pic_corte_tubo()))
tx.append(paso("Factor de retraso de cortante y área efectiva",
    al(r"U &= 1-\frac{\bar x}{l} = 1-\frac{" + fm(xb, 2) + r"}{" + fm(Lov, 1) + r"} = " + fm(U, 3),
       rf"A_e &= A_n^{{PR}}\,U = ({fm(An,0)})({fm(U,3)}) = {fm(Ae,0)}\mmc"),
    "AISC 360-22 ec.~(D3-1) y tabla D3.1, caso 5", r"$l$ = largo de la unión = $L_{ov}$."))
tx.append(paso("Resistencia de diseño a rotura",
    al(r"\phi_t P_n &= \phi_t\,F_u\,A_e", rf"&= 0{{,}}75\,({fm(Fu,0)}\MPa)\,({fm(Ae,0)}\mmc) = {caja(fm(phiPr,1),'kN')}"),
    "AISC 360-22 D2(b), ec.~(D2-2)"))
# 6.3 filetes Pratt–G8
tx.append(chequeo("pr_w"))
tx.append(r"\tema{Demanda por cordón}" + "\n")
tx.append(paso("Fuerza por unidad de largo",
    al(r"q^{PR} &= \frac{P}{n\,L_{ov}} = " + rf"\frac{{{fm(Nc['N'],2)}\cdot10^3\N}}{{{nfil}\,({fm(Lov,1)}\mm)}} = {fm(qP,1)}\,\mathrm{{N/mm}}"),
    "Estática", r"Cuatro cordones longitudinales, dos por cada pared ranurada, todos paralelos a la carga.", pic_lov()))
tx.append(r"\tema{Requisitos de AWS D1.1}" + "\n")
tx.append(paso("Cateto mínimo y largo",
    al(rf"h^w &= {fm(h_w,1)}\mm \ \ge\ 5\mm \quad (T={fm(t,2)}\mm,\ \text{{carga cíclica}})",
       rf"L_{{ov}} &= {fm(Lov,1)}\mm \ \ge\ 4\,h^w = {fm(4*h_w,0)}\mm; \qquad L_{{ov}}/h^w = {fm(Lov/h_w,1)} \le 100 \Rightarrow \beta = 1"),
    "AWS D1.1:2020 tabla 7.7, 4.4.2.3 y 4.4.2.5"))
tx.append(r"\tema{Capacidad por cordón}" + "\n")
tx.append(paso("Metal de soldadura",
    al(r"\phi R_{nw} &= \phi\,0{,}60\,F_{EXX}\,k_{ds}\,a^w",
       rf"&= 0{{,}}75\,(0{{,}}60)({fm(FEXX,0)}\MPa)(1{{,}}0)({fm(a_w,2)}\mm) = {fm(phiRw,1)}\,\mathrm{{N/mm}}"),
    "AISC 360-22 J2.4, ec.~(J2-4), tabla J2.5", r"$k_{ds}=1$: carga paralela al eje del cordón."))
tx.append(paso("Metal base: pared del tubo junto al cordón",
    al(r"\phi R_{nb} &= \min\left(1{,}00\cdot0{,}60\,F_y\,t^{PR};\ 0{,}75\cdot0{,}60\,F_u\,t^{PR}\right)",
       rf"&= \min\left({fm(0.6*Fy*tP,1)};\ {fm(0.45*Fu*tP,1)}\right) = {fm(phiRbm,1)}\,\mathrm{{N/mm}}",
       rf"\phi R_n &= \min(\phi R_{{nw}};\ \phi R_{{nb}}) = {caja(fm(phiRP,1),'N/mm')}"),
    "AISC 360-22 J2.4 y J4.2, ec.~(J4-3) y (J4-4)"))
# 6.4 Whitmore
tx.append(chequeo("g8_y"))
tx.append(r"\tema{Sección de Whitmore}" + "\n")
tx.append(paso("Ancho por difusión a 30°",
    al(r"b_{W,0} &= (B^{PR}-t^{PR})+2\,L_{ov}\tan30^\circ",
       rf"&= ({fm(bP,0)}-{fm(tP,2)})+2\,({fm(Lov,1)})\tan30^\circ = {fm(bW0,1)}\mm"),
    "Manual AISC 15.ª, parte 9, fig.~9-1",
    "La fuerza se abre 30° a cada lado desde el comienzo de la unión hasta su final.", pic_whit_local()))
tx.append(paso("Recorte en el borde de la cartela",
    al(rf"b_W &= b_{{W,sup}}+b_{{W,inf}} = {fm(kW2,1)}+{fm(-kW1,1)} = {fm(bW,1)}\mm"),
    "Manual AISC 15.ª, parte 9: la sección no puede pasar un borde libre",
    r"$b_{W,sup}$ y $b_{W,inf}$: mitades a cada lado del eje, hasta el borde de G8 o hasta $\tfrac12 b_{W,0}$. Del lado del cordón la sección de Whitmore saldría de la chapa (punto rojo): se corta en el borde. El cordón es perpendicular a G8, así que no se toma como continuación de la chapa. La Rev.~0 y el formato~B usaban $b_{W,0}$ sin recortar.", pic_whit()))
tx.append(paso("Resistencia de diseño a fluencia",
    al(r"\phi R_n &= \phi\,F_y\,b_W\,t^{G8}",
       rf"&= 0{{,}}90\,({fm(Fy,0)}\MPa)({fm(bW,1)}\mm)({fm(t,2)}\mm) = {caja(fm(phiRty,1),'kN')}"),
    "AISC 360-22 J4.1(a), ec.~(J4-1)"))
# 6.5 pandeo
tx.append(chequeo("g8_b"))
tx.append(r"\tema{Esbeltez de la cartela}" + "\n")
tx.append(paso("Largo sin arriostrar y radio de giro",
    al(rf"L &= s_W-\frac{{y_0}}{{\sin\theta^{{PR}}}} = {fm(sW,1)}-\frac{{{fm(y0,0)}}}{{\sin{fm(thH,1)}^\circ}} = {fm(Lfree,1)}\mm",
       rf"r &= \frac{{t^{{G8}}}}{{\sqrt{{12}}}} = \frac{{{fm(t,2)}\mm}}{{\sqrt{{12}}}} = {fm(r,3)}\mm"),
    "Geometría; I-B2", "Desde el centro de la sección de Whitmore, por el eje de la Pratt, hasta el borde soldado al cordón.", pic_lpandeo()))
tx.append(paso("Esbeltez efectiva",
    al(rf"\frac{{L_c}}{{r}} &= \frac{{K\,L}}{{r}} = \frac{{{fm(K,1)}\,({fm(Lfree,1)}\mm)}}{{{fm(r,3)}\mm}} = {fm(esb,1)} > 25"),
    "AISC 360-22 J4.4(b): rige el capítulo E"))
tx.append(r"\tema{Resistencia a pandeo por flexión}" + "\n")
tx.append(paso("Tensión de pandeo elástico",
    al(r"F_e &= \frac{\pi^2E}{(L_c/r)^2}", rf"&= \frac{{\pi^2\,(200\,000\MPa)}}{{({fm(esb,1)})^2}} = {fm(Fe,0)}\MPa"),
    "AISC 360-22 E3, ec.~(E3-4)"))
tx.append(paso("Tensión crítica",
    al(rf"\frac{{F_y}}{{F_e}} &= \frac{{{fm(Fy,0)}}}{{{fm(Fe,0)}}} = {fm(Fy/Fe,3)} \le 2{{,}}25",
       r"F_n &= 0{,}658^{F_y/F_e}\,F_y", rf"&= 0{{,}}658^{{{fm(Fy/Fe,3)}}}\,({fm(Fy,0)}\MPa) = {fm(Fn,1)}\MPa"),
    "AISC 360-22 E3, ec.~(E3-2)", "Pandeo inelástico."))
tx.append(paso("Resistencia de diseño a compresión",
    al(r"\phi_c P_n &= \phi_c\,F_n\,b_W\,t^{G8}",
       rf"&= 0{{,}}90\,({fm(Fn,1)}\MPa)({fm(bW,1)}\mm)({fm(t,2)}\mm) = {caja(fm(phiPn,1),'kN')}"),
    "AISC 360-22 E1 y E3, ec.~(E3-1)"))
# 6.6 bloque de corte
tx.append(chequeo("g8_s"))
tx.append(r"\tema{Áreas del bloque}" + "\n")
tx.append(paso("Corte y tracción",
    al(rf"A_{{gv}} &= A_{{nv}} = 2\,L_{{ov}}\,t^{{G8}} = 2\,({fm(Lov,1)})({fm(t,2)}) = {fm(Agv,0)}\mmc",
       rf"A_{{nt}} &= (B^{{PR}}-t^{{PR}})\,t^{{G8}} = ({fm(bP,0)}-{fm(tP,2)})({fm(t,2)}) = {fm(Ant,0)}\mmc"),
    "Geometría; unión soldada: área neta = área bruta",
    "El bloque se arranca por las dos líneas de soldadura y se corta en el extremo del tubo.", pic_bloque()))
tx.append(paso("Resistencia de diseño",
    al(r"R_n &= \min\left(0{,}60F_uA_{nv}+U_{bs}F_uA_{nt};\ 0{,}60F_yA_{gv}+U_{bs}F_uA_{nt}\right)",
       rf"&= \min\left({fm(bs1,1)};\ {fm(bs2,1)}\right)\kN = {fm(min(bs1,bs2),1)}\kN \qquad (U_{{bs}}=1)",
       rf"\phi R_n &= 0{{,}}75\,({fm(min(bs1,bs2),1)}\kN) = {caja(fm(phiRbs,1),'kN')}"),
    "AISC 360-22 J4.3, ec.~(J4-5)"))
# 6.7 y 6.8 filetes de interfaz
def chequeo_filete(cid, W, nom, N_, V_, M_, l, ln):
    s = chequeo(cid)
    s += r"\tema{Tensiones en el cordón de filete, por unidad de largo}" + "\n"
    lineas = [rf"f_a &= \frac{{{nom[0]}}}{{2\,{ln}}} = \frac{{{fm(N_*1000,0)}\N}}{{2\,({fm(l,2)}\mm)}} = {fm(W['fa'],1)}\,\mathrm{{N/mm}}",
              rf"f_v &= \frac{{{nom[1]}}}{{2\,{ln}}} = \frac{{{fm(V_*1000,0)}\N}}{{2\,({fm(l,2)}\mm)}} = {fm(W['fv'],1)}\,\mathrm{{N/mm}}"]
    if M_:
        lineas.append(rf"f_b &= \frac{{2\,{nom[2]}}}{{{ln}^2}} = \frac{{2\,({fm(M_*1e6,0)}\Nmm)}}{{({fm(l,2)}\mm)^2}} = {fm(W['fb'],1)}\,\mathrm{{N/mm}}")
    s += paso("Componentes", al(*lineas), "AISC DG 29, ejemplo 5.4 (Hewitt y Thornton, 2004)",
              "Dos cordones, uno a cada lado de la cartela. $f_a$: normal; $f_v$: corte; $f_b$: flexión.",
              pic_sold_int() if cid == "w_b" else None)
    s += paso("Tensión de diseño",
              al(r"f_{peak} &= \sqrt{(f_a+f_b)^2+f_v^2} = " + fm(W['fpk'], 1) + r"\,\mathrm{N/mm}",
                 r"f_{avg} &= \tfrac12\left[\sqrt{(f_a-f_b)^2+f_v^2}+f_{peak}\right] = " + fm(W['fav'], 1) + r"\,\mathrm{N/mm}",
                 r"f^w &= \max(f_{peak};\ 1{,}25\,f_{avg}) = " + rf"\max({fm(W['fpk'],1)};\ {fm(1.25*W['fav'],1)}) = {fm(W['f'],1)}\,\mathrm{{N/mm}}"),
              "AISC DG 29, §4.2 y ejemplo 5.4; factor de ductilidad 1,25 del Manual, parte 13",
              "El 1,25 permite que la tensión se redistribuya en el cordón antes de que falle.")
    s += r"\tema{Capacidad por unidad de largo}" + "\n"
    s += paso("Ángulo de la resultante y resistencia",
              al(r"\theta_w &= \tan^{-1}\frac{f_a+f_b}{f_v} = " + fm(W['ang'], 1) + r"^\circ",
                 r"k_{ds} &= 1+0{,}5\sin^{1,5}\theta_w = " + fm(W['kds'], 3),
                 r"\phi R_n &= \phi\,0{,}60\,F_{EXX}\,k_{ds}\,a^w",
                 rf"&= 0{{,}}75\,(0{{,}}60)({fm(FEXX,0)}\MPa)({fm(W['kds'],3)})({fm(a_w,2)}\mm) = {caja(fm(W['cap'],1),'N/mm')}"),
              "AISC 360-22 J2.4, ec.~(J2-4) y (J2-5), tabla J2.5")
    return s
tx.append(chequeo_filete("w_b", Wb, ("V_b", "H_b", "M_b"), Vb, Hb, abs(Mb), LG, "l_b"))
tx.append(chequeo_filete("w_c", Wc, ("H_c", "V_c", "M_c"), Hc, Vc, 0.0, HG, "l_c"))
# 6.9 y 6.10 bordes
def chequeo_borde(cid, Bd, Pr, Vr, Mr, l, nP, nV, nM):
    s = chequeo(cid)
    s += r"\tema{Resistencias de la sección del borde}" + "\n"
    s += paso("Tracción, corte y flexión en el plano",
              al(rf"P_c &= 0{{,}}90\,F_y\,l\,t^{{G8}} = 0{{,}}90\,({fm(Fy,0)})({fm(l,2)})({fm(t,2)}) = {fm(Bd['Pc'],1)}\kN",
                 rf"V_c &= 1{{,}}00\cdot0{{,}}60\,F_y\,l\,t^{{G8}} = {fm(Bd['Vc'],1)}\kN",
                 rf"M_c &= 0{{,}}90\,F_y\,\frac{{t^{{G8}}\,l^2}}{{4}} = 0{{,}}90\,({fm(Fy,0)})\,\frac{{({fm(t,2)})({fm(l,2)})^2}}{{4}} = {fm(Bd['Mc'],2)}\kNm"),
              "AISC 360-22 J4.1(a), J4.2(a), F1 y F11.1, ec.~(J4-1), (J4-3) y (F11-1)",
              r"$M_c$ con el módulo plástico $Z=t\,l^2/4=1{,}5\,S$, en el límite de F11-1. Sin pandeo lateral (I-C2).")
    s += paso("Interacción plástica",
              al(r"\frac{M_r}{M_c}+\left(\frac{P_r}{P_c}\right)^2+\left(\frac{V_r}{V_c}\right)^4",
                 rf"&= \frac{{{fm(Mr,3)}}}{{{fm(Bd['Mc'],2)}}}+\left(\frac{{{fm(Pr,2)}}}{{{fm(Bd['Pc'],1)}}}\right)^2+\left(\frac{{{fm(Vr,2)}}}{{{fm(Bd['Vc'],1)}}}\right)^4 = {caja(fm(Bd['ratio'],3),'')} \le 1"),
              "Manual AISC 15.ª, parte 9, ec.~9-1 (Neal 1961; Astaneh 1998)",
              rf"${nP}$: fuerza normal; ${nV}$: corte; ${nM}$: momento de la interfaz.")
    return s
tx.append(chequeo_borde("e_b", Bb, Vb, Hb, abs(Mb), LG, r"P_r=V_b", r"V_r=H_b", r"M_r=M_b"))
tx.append(chequeo_borde("e_c", Bc, Hc, Vc, 0.0, HG, r"P_r=H_c", r"V_r=V_c", r"M_r=0"))

# ------------------------------------------------------------------ 7. supuestos
tx.append(r"""
\section{Supuestos, interpretaciones y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
ID & Dato y valor & Estado\\\midrule
S-B1 & Cateto de los filetes $h^w=6\mm$ (Rev.~0) & a verificar\\
S-B2 & $F_u=370\MPa$ del F-24 (Rev.~0) & a verificar\\
S-12 & Electrodo E70, $F_{EXX}=480\MPa$ (Rev.~0) & a verificar\\
S-B3 & Solape de la Pratt: cerrado con el STEP del 7 dic ($L_{ov}=""" + fm(Lov, 1) + r"""\mm$) & cerrado\\\bottomrule
\end{tabularx}\end{center}
\textbf{Pendientes:} paredes del cordón y de la columna bajo G8 (AISC 360-22 cap.~K); esquema de factores ISO~5049-1 $\to$ AISC~360-22; control ISO~5049-1 de cada modo nuevo; revisión independiente.
""")

# =============================================================== documento
pre = PLANTILLA.read_text(encoding="utf-8").split(r"\begin{document}")[0]
vals = dict(titulo="Cartela G8 del nudo inferior A",
            subtitulo="Puente recuperador Scrapper --- propuesta de formato C",
            titulo_corto="Nudo A, cartela G8 (formato C)", rev="C", fecha="14 de diciembre de 2026")
for k_, v in vals.items():
    pre = pre.replace(rf"\VAR{{{k_}}}", v)
porta = r"""\begin{document}
\begin{titlepage}
\centering
\IfFileExists{marca/laurus-logo-sin-bajada.pdf}{\includegraphics[width=4.5cm]{marca/laurus-logo-sin-bajada.pdf}\\[0.6cm]}{\vspace*{2.0cm}}
{\color{grua}\rule{\linewidth}{3pt}}\\[10pt]
{\Huge\bfseries \TipoDoc}\\[6pt]
{\LARGE \Titulo}\\[4pt]
{\large \Subtitulo}\\[8pt]
{\color{grua}\rule{\linewidth}{3pt}}\\[1.0cm]
\small
\begin{tabular}{@{}p{7.2cm}cc@{}}\toprule
Verificación & DCR & Estado\\\midrule
""" + "".join(f"{('\\textbf{'+c[1]+'}') if i==gob else c[1]} & {fm(c[2]/c[3],2)} & \\cumple\\\\\n" for i, c in enumerate(chk)) + r"""\bottomrule\end{tabular}\\[0.8cm]
\normalsize
\begin{tabular}{rl}
Cargas & ISO 5049-1:1994 (RISA-3D V19\_V2, ya $\times\nu$)\\
Resistencias & ANSI/AISC 360-22 (LRFD)\\
Complementarias & Manual AISC 15.ª ed., DG 29, AWS D1.1:2020\\
Geometría & STEP 10.03 Scrapper, 7 dic 2026\\
Cálculo & \texttt{herramientas/calcbook/formato-memoria/g8c.py}\\
Elaboró & \Autor\\
Revisión & \Rev{} --- \FechaRev\\
\end{tabular}
\vfill
\fcolorbox{warn}{warn!8}{\begin{minipage}{0.88\linewidth}\small\raggedright
\textcolor{warn}{\textbf{CONTIENE SUPUESTOS A VERIFICAR}} (sección~\ref{sec:sup}): S-B1, S-B2 y S-12. Propuesta de formato: no reemplaza a la memoria del nudo A ni pasó revisión independiente.
\end{minipage}}
\end{titlepage}
\tableofcontents
\newpage
"""
doc = pre + CAB + porta + "".join(tx) + r"\end{document}" + "\n"

SAL.mkdir(exist_ok=True)
(SAL / "memoria-G8-formatoC.tex").write_text(doc, encoding="utf-8")
env = {**os.environ, "TEXINPUTS": f".:{REPO / 'plantillas'}:"}
for _ in range(2):
    rc = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "memoria-G8-formatoC.tex"],
                        cwd=SAL, env=env, stdout=subprocess.PIPE, text=True, errors="ignore")
log = rc.stdout
err = [l for l in log.splitlines() if l.startswith("!")]
print("pdflatex rc", rc.returncode, "| errores:", err[:3])
print("bW0 %.1f bW %.1f (k %.1f..%.1f) | U %.3f xb %.2f | phiPr %.1f phiPy %.1f" % (bW0, bW, kW1, kW2, U, xb, phiPr, phiPy))
print("UFM: alpha %.2f abar %.2f r %.2f Vc %.2f Hc %.2f Vb %.2f Hb %.2f Mb %.3f" % (alpha, abar, rr, Vc, Hc, Vb, Hb, Mb))
print("Wb", {k: round(v, 2) for k, v in Wb.items()}, "\nWc", {k: round(v, 2) for k, v in Wc.items()})
print("bordes", round(Bb["ratio"], 3), round(Bc["ratio"], 3))
print("DCR", [(c[0], round(c[2] / c[3], 3)) for c in chk])
