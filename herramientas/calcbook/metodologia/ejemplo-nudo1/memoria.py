"""Memoria de ejemplo del procedimiento de verificación de uniones (skill verificacion-estructural):
cartela G8 del nudo NS-2 del puente recuperador (modelo «Nudo 1» de IDEA StatiCa), en formato C.

Esfuerzos: Modelo estructural (RISA-3D), leídos de proyectos/nomade/scrapper/memorias/puente/nudos/A/datos.json.
Geometría: STEP 10.03 del 7 dic 2026. Motor: herramientas/calcbook/motor/aisc.py.
Uso: python3 memoria.py  (escribe y compila salida/memoria-ejemplo-G8-NS2.tex)
"""
import json, math, os, re, subprocess
from pathlib import Path
import numpy as np
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "motor")); import aisc as mt

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[3]
PLANTILLA = REPO / "plantillas" / "plantilla_memoria.tex"
SAL = AQUI / "salida"


def fm(x, d=1):
    s = f"{x:,.{d}f}".replace(",", "\u2009").replace(".", "{,}")
    return s.replace("\u2009", "\\,")


def pc(u):
    return fm(100 * u, 0) + "\\,\\%"


# =============================================================== datos
E, Fy, Fu, FEXX = 200000.0, 235.0, 360.0, 480.0            # MPa: chapa F-24 (IRAM-IAS U 500-42 t.1), E70 (D-94)
FyP, FuP = 205.0, 310.0                                     # MPa: tubo sin costura grado I (IRAM-IAS U 500-218 t.2, D-94)
t, LG, HG = 6.35, 186.33, 144.47                            # cartela G8 1/4" (STEP 7 dic)
bP, tPn, Lov, thH = 80.0, 6.35, 79.7, 43.6                  # Pratt 80x80x6,35; solape (STEP); ángulo con la horizontal
ro, ri = 2 * tPn, tPn                                       # radios de esquina exterior e interior (STEP)
desp = 10.0                                                  # despunte de G8 en el rincón columna-cordón (STEP)
tP = 0.93 * tPn                                             # espesor de diseño (B4.2, S-C1)
bC, tC, BCh, tCh = 50.0, 4.75, 120.0, 6.35                   # columna y cordón
h_w = 6.0; a_w = 0.707 * h_w                                # filete (S-B1)
K = 1.2                                                     # pandeo de G8 (I-B2)
ranura = 8.35                                               # ancho de la ranura (STEP: t + 2)
nu = 1.5                                                    # caso I, ISO 5049-1
_E = json.loads((REPO / "proyectos/nomade/scrapper/memorias/puente/nudos/A/datos.json").read_text())["estatica"]
def _estado(k, barra):
    v = _E[k]
    return dict(N=abs(v["res"].get("dem", v["res"].get("R", 0.0))), lc=f"LC {v['lc']}", pos=v["pos"].capitalize(), nudo=v["nudo"], barra=barra)
Nt = _estado("G8+.rotura", "M266")                           # tracción que gobierna (Modelo estructural)
Nc = _estado("G8+.corte_pared", "M455")                      # compresión que gobierna (Modelo estructural)
est = lambda d: f"{d['pos']} · {d['lc']} · caso I"
iso_w = _E["G8+.filete_viga"]["res"]["Uiso"]                 # control ISO 5049-1 del filete G8--cordón
fop_b = _E["cordon_sup_G8+"]["res"]["fop"]                   # MPa: compresión de la cara del cordón en el estado de Nc
fop_c = _E["col_G8+"]["res"]["fop"]                          # MPa: compresión de la cara de la columna en el estado de Nt
assert _E["cordon_sup_G8+"]["nudo"] == Nc["nudo"] and _E["col_G8+"]["nudo"] == Nt["nudo"]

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

# =============================================================== verificaciones: motor (herramientas/calcbook/motor/aisc.py)
# Pratt: fluencia y rotura (D2, D3, tabla D3.1 caso 5)
ri_d = ro - tP                                              # radio interior con el espesor de diseño
Ag = mt.area_tubo_cuadrado(bP, tP, ro)
_U = mt.U_tubo_ranurado(bP, tP, t, Lov); bb, xb, U = _U["b"], _U["xb"], _U["U"]
_R = mt.traccion_rotura_ranurado(FuP, Ag, tP, ranura, U); An, Ae, phiPr = _R["An"], _R["Ae"], _R["phiRn"]
phiPy = mt.traccion_fluencia(FyP, Ag)["phiRn"]

# filetes Pratt–G8 (4 cordones longitudinales)
nfil = 4
qP = Nc["N"] * 1000 / (nfil * Lov)                          # N/mm por cordón
phiRw = mt.filete_resistencia(FEXX, a_w)["phiRn"]           # k_ds = 1 (carga paralela al eje)
phiRbm = mt.metal_base_corte(FyP, FuP, tP)["phiRn"]           # metal base: pared del tubo (J4-3, J4-4)
phiRP = min(phiRw, phiRbm)

# Whitmore recortado en el borde de G8
def rango_k(s):
    """Tramo de la recta s = cte (normal a la Pratt) que queda dentro del contorno de G8."""
    return mt.tramo_en_contorno(G8, gl(s, 0), n)
kmin, kmax = rango_k(sW)
_W = mt.whitmore(bP - tP, Lov, (kmin, kmax)); bW0, kW1, kW2, bW = _W["b0"], _W["k1"], _W["k2"], _W["b"]
Aw = bW * t
phiRty = mt.fluencia_whitmore(Fy, bW, t)["phiRn"]

# pandeo (J4.4 -> E3) con la misma área de Whitmore
_B = mt.pandeo_chapa(E, Fy, t, K, Lfree, Aw); r, esb, Fe, Fn, phiPn = _B["r"], _B["esb"], _B["Fe"], _B["Fn"], _B["phiRn"]

# bloque de corte en G8 (J4-5), sin agujeros: Anv = Agv
Agv = 2 * Lov * t; Ant = (bP - tP) * t
_S = mt.bloque_corte(Fy, Fu, Agv, Agv, Ant); bs1, bs2, phiRbs = _S["rotura"], _S["fluencia"], _S["phiRn"]

# demanda: método de fuerza uniforme (Manual 15.ª, parte 13)
P = Nc["N"]
th = math.radians(90 - thH)                                 # ángulo de la Pratt con la vertical
eb, ec = BCh / 2, bC / 2
abar, bbar = desp + lb / 2, desp + lc / 2
_F = mt.ufm(P, 90 - thH, eb, ec, bbar, abar)
Kufm, beta, alpha, rr = _F["K"], _F["beta"], _F["alpha"], _F["r"]
Vc, Hc, Vb, Hb, Mb = _F["Vc"], _F["Hc"], _F["Vb"], _F["Hb"], _F["Mb"]
# equilibrio de momentos de la cartela alrededor del punto de trabajo (fuerzas sobre la cartela)
mom = (x0 + abar) * Vb - y0 * Hb + x0 * Vc - (y0 + bbar) * Hc + Mb * 1000
assert abs(mom) < 1e-6 * P * 100, mom                      # la Pratt pasa por el P.T.: no aporta

# filetes de las interfaces (DG 29, fpeak / 1,25 favg)
interfaz = lambda N_, V_, M_, l: mt.filete_dg29(N_, V_, M_, l, FEXX, a_w)
Wb = interfaz(Vb, Hb, abs(Mb), lb)
Wc = interfaz(Hc, Vc, 0.0, lc)
# metal base junto a los filetes de interfaz (J4.2 ec. J4-4; Manual 15.ª parte 9, ec. 9-2 y 9-3), con f_peak
capG = 0.75 * 0.60 * Fu * t / 2                              # N/mm por filete: la cartela lleva un filete por cara
capPb = 0.75 * 0.60 * FuP * 0.93 * tCh                       # N/mm por filete: pared del cordón
capPc = 0.75 * 0.60 * FuP * 0.93 * tC                        # N/mm por filete: pared de la columna
def rige_filete(W, capP):
    return max([(W["f"], W["cap"]), (W["fpk"], capG), (W["fpk"], capP)], key=lambda x: x[0] / x[1])
Gb, Gc = rige_filete(Wb, capPb), rige_filete(Wc, capPc)

# bordes de la cartela: interacción plástica del Manual 15.ª, ec. 9-1
borde = lambda Pr, Vr, Mr, l: mt.borde_interaccion(Fy, t, l, Pr, Vr, Mr)
Bb = borde(Vb, Hb, abs(Mb), lb)
Bc = borde(Hc, Vc, 0.0, lc)

# paredes de los tubos bajo la cartela: chapa longitudinal (DG 24 tabla 7-2; Qf de AISC 360-22 K1.3)
def pared(R_kN, B_, tnom, N_, fop):
    td = 0.93 * tnom
    U_ = max(fop, 0.0) / FyP
    Qf = min(1.0, 1 - 0.3 * U_ * (1 + U_))
    Rn = FyP * td ** 2 / (1 - t / B_) * (2 * N_ / B_ + 4 * math.sqrt(1 - t / B_) * Qf) / 1000
    return dict(R=R_kN, B=B_, tnom=tnom, td=td, N=N_, fop=fop, U=U_, Qf=Qf, Rn=Rn)
_Ft = mt.ufm(Nt["N"], 90 - thH, eb, ec, bbar, abar)
Hc_t = _Ft["Hc"]
Pb = pared(Vb, BCh, tCh, lb, fop_b)
Pcw = pared(Hc_t, bC, tC, lc, fop_c)

# control con IDEA StatiCa «NUDO 1» (reporte del 20 nov 2026), estado LE8: diagonal a 84,0 kN
P_ID = 84.0
_Fi = mt.ufm(P_ID, 90 - thH, eb, ec, bbar, abar)
capw = 0.75 * 0.60 * FEXX * a_w
ID = [("Diagonal--G8", P_ID * 1e3 / (4 * 75.0) / capw, "0,30 a 0,37", "74 a 76"),
      ("G8--cordón", math.hypot(_Fi["Vb"], _Fi["Hb"]) * 1e3 / (2 * 154.0) / capw, "0,24 a 0,26", "154"),
      ("G8--columna", math.hypot(_Fi["Vc"], _Fi["Hc"]) * 1e3 / (2 * 124.0) / capw, "0,16", "124")]

# =============================================================== resumen
#  (id, título, demanda, capacidad, unidad, estado, Rn nominal o None, símbolo demanda, símbolo capacidad)
chk = [
    ("pr_y", "Pratt: fluencia en el área bruta", Nt["N"], phiPy, "kN", Nt, phiPy / 0.90, r"N_t^{PR}", r"\phi_t P_n"),
    ("pr_r", "Pratt: rotura en la ranura", Nt["N"], phiPr, "kN", Nt, phiPr / 0.75, r"N_t^{PR}", r"\phi_t P_n"),
    ("pr_w", "Filetes Pratt--G8", qP, phiRP, "N/mm", Nc, None, r"q^{PR}", r"\phi R_n"),
    ("g8_y", "G8: fluencia en Whitmore", Nt["N"], phiRty, "kN", Nt, phiRty / 0.90, r"N_t^{PR}", r"\phi R_n"),
    ("g8_b", "G8: pandeo", Nc["N"], phiPn, "kN", Nc, phiPn / 0.90, r"N_c^{PR}", r"\phi_c P_n"),
    ("g8_s", "G8: bloque de corte", Nt["N"], phiRbs, "kN", Nt, phiRbs / 0.75, r"N_t^{PR}", r"\phi R_n"),
    ("w_b", "Filetes G8--cordón y metal base", Gb[0], Gb[1], "N/mm", Nc, None, r"f^{w}_{b}", r"\phi R_n"),
    ("w_c", "Filetes G8--columna y metal base", Gc[0], Gc[1], "N/mm", Nc, None, r"f^{w}_{c}", r"\phi R_n"),
    ("e_b", "G8: borde contra el cordón", Bb["ratio"], 1.0, "", Nc, None, r"\textstyle\sum", "1"),
    ("e_c", "G8: borde contra la columna", Bc["ratio"], 1.0, "", Nc, None, r"\textstyle\sum", "1"),
    ("p_b", "Pared del cordón bajo G8", Pb["R"], Pb["Rn"], "kN", Nc, Pb["Rn"], r"V_b", r"\phi R_n"),
    ("p_c", "Pared de la columna bajo G8", Pcw["R"], Pcw["Rn"], "kN", Nt, Pcw["Rn"], r"H_c", r"\phi R_n"),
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
    g.append(r"\node[rotate=90,font=\scriptsize,fill=acero!14,inner sep=1pt] at (0,185) {columna $50\times50\times4{,}75$};")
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

def pic_pared(cordon=True):
    if cordon:
        s = rf"\draw[{ROJO},line width=2.2pt] ({x0+desp},{y0}) -- ({x1},{y0});"
        s += rf"\draw[{ROJO},-{{Latex[length=4pt]}},thick] ({(x0+x1)/2},{y0+2}) -- ({(x0+x1)/2},{y0+38}) node[right,inner sep=2pt] {{$V_b$}};"
        s += cota((x0 + desp, y0 - 14), (x1, y0 - 14), r"$N=l_b$", 0, "below", ROJO, ext=False)
    else:
        s = rf"\draw[{ROJO},line width=2.2pt] ({x0},{y0+desp}) -- ({x0},{y1});"
        s += rf"\draw[{ROJO},-{{Latex[length=4pt]}},thick] ({x0+2},{(y0+y1)/2}) -- ({x0+38},{(y0+y1)/2}) node[above,inner sep=2pt] {{$H_c$}};"
        s += cota((x0 - 12, y0 + desp), (x0 - 12, y1), r"$N=l_c$", 0, "above", ROJO, ext=False)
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
Esta memoria verifica la cartela G8 del nudo NS-2 del puente recuperador (Scrapper): la chapa de ¼″ que recibe la diagonal Pratt y la une al cordón inferior y a la columna, con todas sus uniones y con las paredes de los tubos que la reciben. Se presentan los datos y el resumen, la identificación de la unión, la demanda en cada interfaz y cada verificación paso a paso, con un esquema que muestra la magnitud que se calcula.

\textbf{Fuera del alcance:} las demás cartelas del nudo, las uniones directas entre tubos, la fatiga (ISO 5049-1 §7.3) y los cortes y momentos de extremo de la diagonal (menores que $0{,}3\kN$ y $0{,}05\kNm$). Se verifican en la memoria del nudo NS-2.

\begin{center}\small\begin{tabular}{@{}l l p{10cm}@{}}\toprule Rev. & Fecha & Cambio\\\midrule
0 & 16 dic 2026 & Emisión.\\\bottomrule
\end{tabular}\end{center}

\section{Normas y documentos de referencia}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Norma o documento & Uso & Estado\\\midrule
ISO 5049-1:1994 & Cargas, casos y factores $\nu$ (ya aplicados por RISA) & Rige cargas\\
ANSI/AISC 360-22 & Resistencias: B4, D2, D3, E3, F11, J2, J4, K1.3 & Rige resistencias\\
AISC Steel Construction Manual, 15.ª ed. & Parte 9: Whitmore, ec.~9-1, 9-2 y 9-3; parte 13: método de fuerza uniforme & Complemento\\
AISC Design Guide 29 (2014) & Filetes de interfaz: $f_{peak}$ y $1{,}25 f_{avg}$; $K$ de la cartela & Complemento\\
AISC Design Guide 24 (2010) & Tabla 7-2: chapa longitudinal sobre la pared de un tubo rectangular & Complemento\\
IRAM-IAS U 500-42:2000 & Chapa F-24 (tabla 1) & Material\\
IRAM-IAS U 500-218:2004 & Tubo sin costura, grado I (tabla 2) & Material\\
AWS D1.1/D1.1M:2020 & 4.4.2 (largo y garganta), tabla 7.7 (cateto mínimo) & Rige soldadura\\
RISA-3D V19 & Esfuerzos por barra, nudo y combinación, ya $\times\nu$ & Modelo estructural\\
IDEA StatiCa, modelo «NUDO 1» (20 nov 2026) & Control independiente de los filetes & Control\\\bottomrule
\end{tabularx}\end{center}
Del Manual AISC se usa la 15.ª edición.

\textbf{Interpretaciones de la norma (decisión interna):}
\begin{itemize}[leftmargin=1.3em,itemsep=1pt]
\item \textbf{I-B2}: pandeo de G8 con $K=1{,}2$ y $L=77\mm$, desde la sección de Whitmore hasta el borde soldado al cordón. La práctica del Manual y de la DG~29 es $K=0{,}5$ con el largo promedio; aquí se adopta $K=1{,}2$ por ser más conservador.
\item \textbf{I-C1} (D-91): en el método de fuerza uniforme, el borde contra el cordón se toma como el más rígido (más largo y sobre pared más gruesa). Por eso $\beta=\bar\beta$ y el momento por $\alpha\ne\bar\alpha$ queda en esa interfaz (Manual 15.ª, ec.~13-15 a 13-17).
\item \textbf{I-C2}: en los bordes de G8 no se considera pandeo lateral (F11.2), porque están soldados en todo su largo.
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
$F_u^{G8}$ & """ + fm(Fu, 0) + r""" & MPa\\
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
$F_y^{PR}$ / $F_u^{PR}$ & """ + fm(FyP, 0) + " / " + fm(FuP, 0) + r""" & MPa\\
despunte $d$ & """ + fm(desp, 0) + r""" & mm\\
\end{tabular}\end{minipage}\hfill
\begin{minipage}[t]{0.32\linewidth}\small\begin{tabular}{@{}l r l@{}}
\grupo{Soldadura y apoyos}
$h^{w}$ (cateto) & """ + fm(h_w, 1) + r""" & mm\\
$a^{w}=0{,}707\,h^w$ & """ + fm(a_w, 2) + r""" & mm\\
$F_{EXX}$ (E70) & """ + fm(FEXX, 0) + r""" & MPa\\
$e_b$ (cordón) & """ + fm(eb, 1) + r""" & mm\\
$e_c$ (columna) & """ + fm(ec, 1) + r""" & mm\\
\end{tabular}\end{minipage}

\smallskip{\footnotesize Superíndices: G8 = cartela; PR = diagonal Pratt; w = filete. Materiales (D-94): chapa F-24, IRAM-IAS U~500-42 tabla~1; tubo sin costura grado~I, IRAM-IAS U~500-218 tabla~2; electrodo E70.}

\subsection*{Nomenclatura}
{\small\begin{tabularx}{\linewidth}{@{}l X l l@{}}\toprule
Símbolo & Qué es & Unidad & Origen\\\midrule
$N_t^{PR}$, $N_c^{PR}$ & Fuerza axial de la Pratt a tracción y a compresión & kN & Modelo estructural: RISA-3D V19 (ya $\times\nu$)\\
$\nu$ & Factor de amplificación de cargas del caso & -- & ISO 5049-1, caso I: 1,5\\
$\phi$ & Factor de resistencia de cada modo de falla & -- & AISC 360-22, en cada cláusula\\
$F_y$, $F_u$ & Tensión de fluencia y de rotura del acero & MPa & IRAM-IAS U 500-42 y U 500-218\\
$F_{EXX}$ & Resistencia del metal de aporte & MPa & Electrodo E70\\
$t$, $B$ & Espesor y lado de chapa o tubo & mm & STEP 10.03\\
$h^w$, $a^w$ & Cateto y garganta efectiva del filete & mm & Decisión interna D-94; AWS D1.1\\
$A_g$, $A_n$, $A_e$ & Área bruta, neta y efectiva & mm$^2$ & AISC 360-22 B4.3, D3\\
$U$, $\bar x$ & Factor de retraso de cortante y excentricidad de la unión & --, mm & AISC 360-22 tabla D3.1\\
$b_W$ & Ancho de la sección de Whitmore & mm & Manual AISC 15.ª, parte 9\\
$K$, $L$ & Factor de longitud efectiva y longitud de pandeo & --, mm & Interpretación I-B2\\
$e_b$, $e_c$ & Distancia del punto de trabajo a la cara del cordón y de la columna & mm & STEP 10.03\\
$\alpha$, $\beta$ & Ubicación de los centroides de las interfaces según el método de fuerza uniforme & mm & Manual AISC 15.ª, parte 13\\
$\bar\alpha$, $\bar\beta$ & Ubicación real del centro de cada filete de interfaz & mm & STEP 10.03\\
$V$, $H$, $M$ & Fuerzas vertical, horizontal y momento en una interfaz ($b$: cordón, $c$: columna) & kN, kN·m & Manual AISC 15.ª, ec.~13-2 a 13-5\\
DCR & Relación demanda/capacidad; verifica si es $\le 1$ & -- & --\\\bottomrule
\end{tabularx}}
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
{\footnotesize DCR: relación demanda/capacidad (\emph{demand-to-capacity ratio}). En negrita, la que gobierna. Demanda de RISA, ya $\times\nu$; capacidad $\phi R_n$ de AISC 360-22 (LRFD). Control ISO 5049-1 del filete G8--cordón: """ + pc(iso_w) + r""".}

\subsection*{Desglose de factores}
\begin{center}\small\begin{tabular}{@{}l r r r r r r@{}}\toprule
Verificación & RISA $\times\nu$ & sin $\nu$ & $R_n$ & $\phi$ & DCR & FS global\\\midrule
""")
for cid, tit, d, c, un, e, Rn, *_ in chk:
    if Rn is None:
        continue
    tx.append(f"{tit} & {fm(d,1)} & {fm(d/nu,1)} & {fm(Rn,1)} & {fm(c/Rn,2)} & {fm(d/c,2)} & {fm(Rn/(d/nu),2)}\\\\\n")
tx.append(r"""\bottomrule\end{tabular}\end{center}
{\footnotesize kN. FS global $=R_n/(\text{RISA}/\nu)$, con $\nu=1{,}5$ (caso I). Cargas de ISO~5049-1 con $\nu$; resistencias de AISC~360-22 con $\phi$ (Decisión interna D-97).}
""")

# ------------------------------------------------------------------ 5. demanda
tx.append(r"""
\section{Cálculo de la demanda}
\subsection{Identificación de la unión}
Antes de calcular se identifica qué piezas hay, por dónde se tocan y a qué unión tipo del Manual AISC corresponde. De ahí sale cómo se reparte la fuerza.
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
Paso & Resultado & Origen\\\midrule
Barra que pasa & Cordón inferior $120\times120\times6{,}35$: continuo a través del nudo & CAD\\
Barras que terminan & Diagonal Pratt $80\times80\times6{,}35$, ranurada sobre G8; columna $50\times50\times4{,}75$, soldada sobre el cordón & CAD\\
Pieza de unión & Cartela G8 de ¼″, en el plano del reticulado & CAD\\
Interfaz 1 & Diagonal--G8: cuatro filetes longitudinales de largo $L_{ov}$ & CAD\\
Interfaz 2 & G8--cordón: dos filetes de largo $l_b$, sobre la cara superior del cordón & CAD\\
Interfaz 3 & G8--columna: dos filetes de largo $l_c$, sobre la cara de la columna & CAD\\
Unión tipo & Riostra con cartela en el rincón viga--columna (el cordón hace de viga) & Manual AISC 15.ª, parte 13\\
Reparto de la fuerza & Método de fuerza uniforme: la fuerza axial de la diagonal se divide entre las interfaces 2 y 3 & Manual AISC 15.ª, ec.~13-2 a 13-5\\
Dónde termina la fuerza & En la pared del cordón (fuerza normal $V_b$) y en la pared de la columna (fuerza normal $H_c$) & DG~24, tabla 7-2\\\bottomrule
\end{tabularx}\end{center}
El punto de trabajo es el nudo del modelo estructural: los ejes de la diagonal, del cordón y de la columna se cortan ahí, por lo que la diagonal no aporta momento al nudo.

\subsection{Estados de carga}
Esfuerzos de RISA tal como salen del reporte, ya multiplicados por $\nu$. Cada verificación usa un solo estado, sin mezclar combinaciones.
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l l l l l r X@{}}\toprule
Estado & Posición & Combinación & Nudo & Barra & $N^{PR}$ [kN] & Gobierna\\\midrule
""" + f"Tracción & {Nt['pos']} & {Nt['lc']} (caso I) & {Nt['nudo']} & {Nt['barra']} & {fm(Nt['N'],2)} & fluencia, rotura, Whitmore, bloque, pared de la columna\\\\\n"
      + f"Compresión & {Nc['pos']} & {Nc['lc']} (caso I) & {Nc['nudo']} & {Nc['barra']} & {fm(Nc['N'],2)} & pandeo, filetes, bordes, pared del cordón\\\\\n" + r"""\bottomrule\end{tabularx}\end{center}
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
    "AISC 360-22 B4.2", "Tubo sin costura IRAM-IAS U 500-218: no es ASTM A1065 ni A1085, por lo que se toma 0,93 veces el espesor nominal."))
tx.append(paso("Área bruta",
    al(r"A_g^{PR} &= B^2-(B-2t)^2-(4-\pi)\,(r_o^2-r_i^2)",
       rf"&= {fm(bP,0)}^2-({fm(bP,0)}-2\cdot{fm(tP,2)})^2-(4-\pi)\,({fm(ro,1)}^2-{fm(ri_d,2)}^2) = {fm(Ag,0)}\mmc"),
    "AISC 360-22 B4.3a", rf"Sección real del STEP: radio exterior de esquina $r_o=2\,t_{{nom}}={fm(ro,1)}\mm$; interior $r_i=r_o-t^{{PR}}$."))
tx.append(paso("Resistencia de diseño a fluencia",
    al(r"\phi_t P_n &= \phi_t\,F_y\,A_g^{PR}", rf"&= 0{{,}}90\,({fm(FyP,0)}\MPa)\,({fm(Ag,0)}\mmc) = {caja(fm(phiPy,1),'kN')}"),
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
    al(r"\phi_t P_n &= \phi_t\,F_u\,A_e", rf"&= 0{{,}}75\,({fm(FuP,0)}\MPa)\,({fm(Ae,0)}\mmc) = {caja(fm(phiPr,1),'kN')}"),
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
    al(r"\phi R_{nb} &= \min\left(1{,}00\cdot0{,}60\,F_y^{PR}\,t^{PR};\ 0{,}75\cdot0{,}60\,F_u^{PR}\,t^{PR}\right)",
       rf"&= \min\left({fm(0.6*FyP*tP,1)};\ {fm(0.45*FuP*tP,1)}\right) = {fm(phiRbm,1)}\,\mathrm{{N/mm}}",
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
    r"$b_{W,sup}$ y $b_{W,inf}$: mitades a cada lado del eje, hasta el borde de G8 o hasta $\tfrac12 b_{W,0}$. Del lado del cordón la sección de Whitmore saldría de la chapa (punto rojo): se corta en el borde. El cordón es perpendicular a G8, así que no se toma como continuación de la chapa.", pic_whit()))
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
def chequeo_filete(cid, W, nom, N_, V_, M_, l, ln, capP, tnomP, nomtP, pieza):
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
    s += r"\tema{Metal base junto a los filetes}" + "\n"
    s += paso("Cartela: rotura por corte entre los dos filetes",
              al(r"\phi R_{nb}^{G8} &= \tfrac12\,\phi\,0{,}60\,F_u^{G8}\,t^{G8}",
                 rf"&= \tfrac12\,(0{{,}}75)(0{{,}}60)({fm(Fu,0)}\MPa)({fm(t,2)}\mm) = {fm(capG,1)}\,\mathrm{{N/mm}}"),
              "AISC 360-22 J4.2(b), ec.~(J4-4); Manual AISC 15.ª, parte 9, ec.~9-3",
              "La cartela tiene un filete en cada cara: su espesor se reparte entre los dos.")
    s += paso(f"Pared {pieza}: rotura por corte junto a cada filete",
              al(rf"\phi R_{{nb}}^{{p}} &= \phi\,0{{,}}60\,F_u\,(0{{,}}93\,{nomtP})",
                 rf"&= 0{{,}}75\,(0{{,}}60)({fm(FuP,0)}\MPa)(0{{,}}93\cdot{fm(tnomP,2)}\mm) = {fm(capP,1)}\,\mathrm{{N/mm}}"),
              "AISC 360-22 J4.2(b), ec.~(J4-4), y B4.2; Manual AISC 15.ª, parte 9, ec.~9-2",
              "Cada filete carga su propia franja de pared.")
    s += paso("Relación demanda/capacidad",
              al(rf"\frac{{f^w}}{{\phi R_n}} &= \frac{{{fm(W['f'],1)}}}{{{fm(W['cap'],1)}}} = {fm(W['f']/W['cap'],2)} \qquad \text{{(soldadura)}}",
                 rf"\frac{{f_{{peak}}}}{{\phi R_{{nb}}^{{G8}}}} &= \frac{{{fm(W['fpk'],1)}}}{{{fm(capG,1)}}} = {fm(W['fpk']/capG,2)} \qquad \text{{(cartela)}}",
                 rf"\frac{{f_{{peak}}}}{{\phi R_{{nb}}^{{p}}}} &= \frac{{{fm(W['fpk'],1)}}}{{{fm(capP,1)}}} = {fm(W['fpk']/capP,2)} \qquad \text{{(pared {pieza})}}",
                 rf"\mathrm{{DCR}} &= {caja(fm(max(W['f']/W['cap'], W['fpk']/capG, W['fpk']/capP),2),'')}"),
              "Gobierna la mayor",
              "El factor 1,25 es de ductilidad de la soldadura: el metal base se compara con $f_{peak}$.")
    return s
tx.append(chequeo_filete("w_b", Wb, ("V_b", "H_b", "M_b"), Vb, Hb, abs(Mb), lb, "l_b", capPb, tCh, "t^{ch}_{nom}", "del cordón"))
tx.append(chequeo_filete("w_c", Wc, ("H_c", "V_c", "M_c"), Hc, Vc, 0.0, lc, "l_c", capPc, tC, "t^{col}_{nom}", "de la columna"))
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
tx.append(chequeo_borde("e_b", Bb, Vb, Hb, abs(Mb), lb, r"P_r=V_b", r"V_r=H_b", r"M_r=M_b"))
tx.append(chequeo_borde("e_c", Bc, Hc, Vc, 0.0, lc, r"P_r=H_c", r"V_r=V_c", r"M_r=0"))

# 6.11 y 6.12 paredes de los tubos
def chequeo_pared(cid, W, nomR, exprR, refR, nomB, nomT, cordon, estado):
    s = chequeo(cid)
    s += r"\tema{Fuerza normal a la cara del tubo}" + "\n"
    s += paso("Demanda", al(exprR), refR,
              "La cartela empuja o tira de la cara del tubo a lo largo de su filete. Es una chapa longitudinal sobre un tubo rectangular.", pic_pared(cordon))
    s += r"\tema{Resistencia de la pared a plastificación}" + "\n"
    s += paso("Espesor de diseño de la pared",
              al(rf"t &= 0{{,}}93\,{nomT} = 0{{,}}93\,({fm(W['tnom'],2)}\mm) = {fm(W['td'],2)}\mm"), "AISC 360-22 B4.2")
    if W["fop"] > 0:
        s += paso("Interacción con el esfuerzo del tubo",
                  al(rf"U &= \frac{{f_{{op}}}}{{F_y}} = \frac{{{fm(W['fop'],1)}\MPa}}{{{fm(FyP,0)}\MPa}} = {fm(W['U'],3)}",
                     rf"Q_f &= 1-0{{,}}3\,U\,(1+U) = 1-0{{,}}3\,({fm(W['U'],3)})(1+{fm(W['U'],3)}) = {fm(W['Qf'],3)} \le 1"),
                  "AISC 360-22 K1.3(c)(3), ec.~(K1-3) y (K1-6)",
                  rf"$f_{{op}}$: compresión en la cara del tubo donde apoya la cartela, estado {estado} (Modelo estructural).")
    else:
        s += paso("Interacción con el esfuerzo del tubo", al(r"Q_f &= 1"), "AISC 360-22 K1.3(a)",
                  rf"En el estado {estado} la cara del tubo donde apoya la cartela está traccionada (Modelo estructural).")
    s += paso("Resistencia de diseño",
              al(r"\phi R_n &= \phi\,\frac{F_y\,t^2}{1-t^{G8}/" + nomB + r"}\left(\frac{2N}{" + nomB + r"}+4\sqrt{1-\frac{t^{G8}}{" + nomB + r"}}\;Q_f\right)",
                 rf"&= 1{{,}}00\,\frac{{({fm(FyP,0)})({fm(W['td'],2)})^2}}{{1-{fm(t,2)}/{fm(W['B'],0)}}}\left(\frac{{2\,({fm(W['N'],1)})}}{{{fm(W['B'],0)}}}+4\sqrt{{1-\frac{{{fm(t,2)}}}{{{fm(W['B'],0)}}}}}\;({fm(W['Qf'],3)})\right) = {caja(fm(W['Rn'],1),'kN')}"),
              "AISC DG 24, tabla 7-2, ec.~(K1-9); $\\phi=1{,}00$",
              rf"$N$: largo apoyado de la cartela; ${nomB}$: ancho de la cara del tubo. La fuerza es perpendicular a la cara ($\sin\theta=1$).")
    return s
tx.append(chequeo_pared("p_b", Pb, "V_b", rf"V_b &= {fm(Vb,2)}\kN", "Sección de demanda, ec.~13-4", "B^{ch}", "t^{ch}_{nom}", True, est(Nc)))
tx.append(chequeo_pared("p_c", Pcw, "H_c",
    r"H_c &= \frac{e_c}{r}\,N_t^{PR} = \frac{" + fm(ec, 1) + r"}{" + fm(rr, 2) + r"}\," + rf"({fm(Nt['N'],2)}\kN) = {fm(Hc_t,2)}\kN",
    "Manual AISC 15.ª, ec.~13-3", "b^{col}", "t^{col}_{nom}", False, est(Nt)))

# ------------------------------------------------------------------ control IDEA
tx.append(r"""
\newpage
\section{Control con IDEA StatiCa}
El modelo «NUDO 1» de IDEA StatiCa resuelve el mismo nudo por elementos finitos. Se compara el uso uniforme de cada filete (columna \emph{Utc} del reporte) con el que da este procedimiento para la misma fuerza y los mismos largos de filete.
\begin{center}\small\begin{tabular}{@{}l r r r r@{}}\toprule
Filete & Fuerza de la diagonal & Largo en IDEA [mm] & Uso por este método & Uso en IDEA (\emph{Utc})\\\midrule
""" + "".join(f"{a} & {fm(P_ID,1)} kN & {L_} & {fm(u_,2)} & {i_}\\\\\n" for a, u_, i_, L_ in ID) + r"""\bottomrule\end{tabular}\end{center}
{\footnotesize Estado LE8 del reporte. Uso uniforme: fuerza resultante de la interfaz dividida por el largo total de filete y por $\phi R_n$ con $k_{ds}=1$. La diferencia es menor que 0,06 en los tres filetes. El pico por elemento del reporte (\emph{Ut}) es un efecto local y no se compara.}
""")

# ------------------------------------------------------------------ 7. supuestos
tx.append(r"""
\section{Supuestos, interpretaciones y pendientes}\label{sec:sup}
\begin{center}\small\begin{tabularx}{\linewidth}{@{}l X l@{}}\toprule
ID & Dato y valor & Estado\\\midrule
S-C5 & Tubos sin costura grado~I, $F_y=205$, $F_u=310\MPa$ (IRAM-IAS U~500-218, tabla~2): el más bajo de la norma, sin certificado (D-94) & decidido\\\bottomrule
\end{tabularx}\end{center}
\textbf{Pendientes:} control ISO~5049-1 de cada modo; revisión independiente.
""")

# =============================================================== documento
pre = PLANTILLA.read_text(encoding="utf-8").split(r"\begin{document}")[0]
vals = dict(titulo="Cartela G8 del nudo NS-2",
            subtitulo="Puente recuperador Scrapper",
            titulo_corto="Nudo NS-2, cartela G8", rev="0", fecha="16 de diciembre de 2026")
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
Cálculo & \texttt{herramientas/calcbook/metodologia/ejemplo-nudo1/memoria.py}\\
Elaboró & \Autor\\
Revisión & \Rev{} --- \FechaRev\\
\end{tabular}
\vfill
\fcolorbox{warn}{warn!8}{\begin{minipage}{0.88\linewidth}\small\raggedright
\textcolor{warn}{\textbf{CONTIENE SUPUESTOS A VERIFICAR}} (sección~\ref{sec:sup}): S-C5 (grado del tubo sin certificado). Pendiente de revisión independiente.
\end{minipage}}
\end{titlepage}
\tableofcontents
\newpage
"""
doc = pre + CAB + porta + "".join(tx) + r"\end{document}" + "\n"

SAL.mkdir(exist_ok=True)
(SAL / "memoria-ejemplo-G8-NS2.tex").write_text(doc, encoding="utf-8")
env = {**os.environ, "TEXINPUTS": f".:{REPO / 'plantillas'}:"}
for _ in range(2):
    rc = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "memoria-ejemplo-G8-NS2.tex"],
                        cwd=SAL, env=env, stdout=subprocess.PIPE, text=True, errors="ignore")
log = rc.stdout
err = [l for l in log.splitlines() if l.startswith("!")]
print("pdflatex rc", rc.returncode, "| errores:", err[:3])
print("bW0 %.1f bW %.1f (k %.1f..%.1f) | U %.3f xb %.2f | phiPr %.1f phiPy %.1f" % (bW0, bW, kW1, kW2, U, xb, phiPr, phiPy))
print("UFM: alpha %.2f abar %.2f r %.2f Vc %.2f Hc %.2f Vb %.2f Hb %.2f Mb %.3f" % (alpha, abar, rr, Vc, Hc, Vb, Hb, Mb))
print("Wb", {k: round(v, 2) for k, v in Wb.items()}, "\nWc", {k: round(v, 2) for k, v in Wc.items()})
print("bordes", round(Bb["ratio"], 3), round(Bc["ratio"], 3))
print("DCR", [(c[0], round(c[2] / c[3], 3)) for c in chk])
