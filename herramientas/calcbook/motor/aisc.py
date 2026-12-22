"""Motor de verificaciones de nudos: un modo de falla por función (AISC 360-22, Manual AISC 15.ª, DG 29).

Unidades: N, mm, MPa; fuerzas de salida en kN y momentos en kN·m donde se indica.
Cada función devuelve un dict con los valores intermedios que la memoria muestra paso a paso.
Las cláusulas citadas se leyeron el 13-14 dic 2026 (ver herramientas/calcbook/metodologia/README.md).
"""
import math
import numpy as np


# ---------------------------------------------------------------- secciones
def espesor_diseno(t_nom, costura=True):
    """AISC 360-22 B4.2: 0,93 t para tubos con costura (fuera de A1065/A1085)."""
    return 0.93 * t_nom if costura else t_nom


def area_tubo_cuadrado(B, t, ro):
    """Área bruta de un tubo cuadrado B×t con radio exterior de esquina ro (ri = ro − t)."""
    ri = ro - t
    return B**2 - (B - 2 * t)**2 - (4 - math.pi) * (ro**2 - ri**2)


# ---------------------------------------------------------------- tracción en la barra
def traccion_fluencia(Fy, Ag):
    """AISC 360-22 D2-1: φ = 0,90. Devuelve kN."""
    Rn = Fy * Ag / 1000
    return dict(Rn=Rn, phi=0.90, phiRn=0.90 * Rn)


def U_tubo_ranurado(B, t_tubo, t_chapa, l):
    """AISC 360-22 tabla D3.1, caso 5: tubo rectangular con una chapa concéntrica en ranuras.
    B perpendicular al plano de la chapa; b = B/2 − t_chapa/2 (cara de la chapa a cara exterior)."""
    b = B / 2 - t_chapa / 2
    H = B
    xb = b - (2 * b**2 + t_tubo * H - 2 * t_tubo**2) / (2 * H + 4 * b - 4 * t_tubo)
    return dict(b=b, xb=xb, U=1 - xb / l)


def traccion_rotura_ranurado(Fu, Ag, t_tubo, ranura, U):
    """AISC 360-22 B4.3b (An = Ag − 2·ranura·t), D3-1 (Ae = An·U), D2-2 (φ = 0,75). Devuelve kN."""
    An = Ag - 2 * ranura * t_tubo
    Ae = An * U
    Rn = Fu * Ae / 1000
    return dict(An=An, Ae=Ae, Rn=Rn, phi=0.75, phiRn=0.75 * Rn)


# ---------------------------------------------------------------- soldadura
def filete_resistencia(FEXX, a, ang_deg=0.0):
    """AISC 360-22 J2-4/J2-5: φ = 0,75, Fnw = 0,60 FEXX (1 + 0,5 sen^1,5 θ). Devuelve N/mm."""
    kds = 1 + 0.5 * math.sin(math.radians(ang_deg))**1.5
    return dict(kds=kds, phiRn=0.75 * 0.60 * FEXX * kds * a)


def metal_base_corte(Fy, Fu, t):
    """AISC 360-22 J4-3 (fluencia, φ 1,00) y J4-4 (rotura, φ 0,75) por mm de largo. Devuelve N/mm."""
    y, r = 1.00 * 0.60 * Fy * t, 0.75 * 0.60 * Fu * t
    return dict(fluencia=y, rotura=r, phiRn=min(y, r))


def filete_dg29(N, V, M, l, FEXX, a):
    """Filete doble de interfaz cartela (DG 29): fa = N/2l, fv = V/2l, fb = 2M/l²;
    fpeak = √((fa+fb)² + fv²), favg = ½[√((fa−fb)² + fv²) + fpeak], diseño = max(fpeak, 1,25 favg).
    N, V en kN; M en kN·m; l en mm. Devuelve N/mm."""
    fa, fv, fb = N * 1000 / (2 * l), V * 1000 / (2 * l), 2 * M * 1e6 / l**2
    fpk = math.hypot(fa + fb, fv)
    fav = 0.5 * (math.hypot(fa - fb, fv) + fpk)
    ang = math.degrees(math.atan2(fa + fb, fv))
    cap = filete_resistencia(FEXX, a, ang)
    return dict(fa=fa, fv=fv, fb=fb, fpk=fpk, fav=fav, f=max(fpk, 1.25 * fav),
                ang=ang, kds=cap["kds"], cap=cap["phiRn"])


# ---------------------------------------------------------------- cartela
def tramo_en_contorno(poligono, P0, d):
    """Tramo (kmin, kmax) de la recta P0 + k·d que queda dentro del polígono (lista de np.array)."""
    ks = []
    for i in range(len(poligono)):
        a, b = poligono[i], poligono[(i + 1) % len(poligono)]
        M = np.c_[d, a - b]
        if abs(np.linalg.det(M)) < 1e-9:
            continue
        k, tt = np.linalg.solve(M, a - P0)
        if 0 <= tt <= 1:
            ks.append(k)
    return min(ks), max(ks)


def whitmore(ancho_union, Lw, rango=None):
    """Manual AISC 15.ª parte 9: 30° desde el inicio de la unión; se corta en un borde libre.
    rango = (kmin, kmax) del contorno de la chapa en la sección de Whitmore, centrado en el eje."""
    b0 = ancho_union + 2 * Lw * math.tan(math.radians(30))
    k1, k2 = -b0 / 2, b0 / 2
    if rango:
        k1, k2 = max(k1, rango[0]), min(k2, rango[1])
    return dict(b0=b0, k1=k1, k2=k2, b=k2 - k1)


def fluencia_whitmore(Fy, bW, t):
    """AISC 360-22 J4-1: φ = 0,90. Devuelve kN."""
    Rn = Fy * bW * t / 1000
    return dict(Rn=Rn, phi=0.90, phiRn=0.90 * Rn)


def pandeo_chapa(E, Fy, t, K, L, A):
    """AISC 360-22 J4.4: KL/r ≤ 25 → Fn = Fy; si no, capítulo E (E3-2/E3-3, E3-4). φ = 0,90. kN."""
    r = t / math.sqrt(12)
    esb = K * L / r
    if esb <= 25:
        Fe, Fn, ec = float("inf"), Fy, "J4-6"
    else:
        Fe = math.pi**2 * E / esb**2
        if esb <= 4.71 * math.sqrt(E / Fy):
            Fn, ec = 0.658**(Fy / Fe) * Fy, "E3-2"
        else:
            Fn, ec = 0.877 * Fe, "E3-3"
    Rn = Fn * A / 1000
    return dict(r=r, esb=esb, Fe=Fe, Fn=Fn, ec=ec, Rn=Rn, phi=0.90, phiRn=0.90 * Rn)


def bloque_corte(Fy, Fu, Agv, Anv, Ant, Ubs=1.0):
    """AISC 360-22 J4-5: Rn = 0,6 Fu Anv + Ubs Fu Ant ≤ 0,6 Fy Agv + Ubs Fu Ant; φ = 0,75. kN."""
    r1 = (0.6 * Fu * Anv + Ubs * Fu * Ant) / 1000
    r2 = (0.6 * Fy * Agv + Ubs * Fu * Ant) / 1000
    return dict(rotura=r1, fluencia=r2, Rn=min(r1, r2), phi=0.75, phiRn=0.75 * min(r1, r2))


def borde_interaccion(Fy, t, l, Pr, Vr, Mr):
    """Manual AISC 15.ª ec. 9-1: Mr/Mc + (Pr/Pc)² + (Vr/Vc)⁴ ≤ 1.
    Pc = 0,90 Fy l t; Vc = 1,00·0,60 Fy l t; Mc = 0,90 Fy t l²/4. Pr, Vr en kN; Mr en kN·m."""
    Pc = 0.90 * Fy * l * t / 1000
    Vc = 1.00 * 0.60 * Fy * l * t / 1000
    Mc = 0.90 * Fy * t * l**2 / 4 / 1e6
    return dict(Pc=Pc, Vc=Vc, Mc=Mc, ratio=Mr / Mc + (Pr / Pc)**2 + (Vr / Vc)**4)


# ---------------------------------------------------------------- demanda
def ufm(P, theta_deg, eb, ec, beta_bar, alpha_bar, rigido='b'):
    """Método de fuerza uniforme, AISC Design Guide 29 §4.2 (ec. 4-1 y 4-2), con β = β̄.
    rigido: interfaz que toma el momento de cierre (Manual 15.ª, parte 13). 'b' = viga (β = β̄, ec. 13-15 a 13-17);
    'c' = columna (α = ᾱ, ec. 13-18 y 13-19); 'bc' = las dos, igual de rígidas (excentricidades mínimas, ec. 13-20 a 13-24);
    número entre 0 y 1 = punto intermedio entre 'b' (0) y 'bc' (1), que cumple la ec. 13-15 y cierra con Mb y Mc.
    θ: ángulo de la riostra con la vertical. P en kN. Momento Mb en la interfaz viga (cordón)–cartela, kN·m."""
    th = math.radians(theta_deg)
    K = eb * math.tan(th) - ec                     # 13-16
    if rigido == 'c':
        alpha = alpha_bar
        beta = (alpha - K) / math.tan(th)          # 13-18
    elif rigido != 'b':
        ab = alpha_bar / beta_bar
        D = math.tan(th) ** 2 + ab ** 2                            # 13-24
        Kp = alpha_bar * (math.tan(th) + ab)                       # 13-23
        alpha = (Kp * math.tan(th) + K * ab ** 2) / D              # 13-21
        beta = (Kp - K * math.tan(th)) / D                         # 13-22
        if rigido != 'bc':                                         # punto intermedio de la recta 13-15: mismo equilibrio
            beta = beta_bar + float(rigido) * (beta - beta_bar)
            alpha = K + beta * math.tan(th)
    else:
        beta = beta_bar
        alpha = K + beta * math.tan(th)            # 13-15
    r = math.hypot(alpha + ec, beta + eb)          # 13-6
    Vc, Hc, Vb, Hb = beta * P / r, ec * P / r, eb * P / r, alpha * P / r   # 13-2 a 13-5
    Mb = Vb * (alpha - alpha_bar) / 1000           # 13-17
    Mc = Hc * (beta - beta_bar) / 1000             # 13-19
    assert abs(Hb + Hc - P * math.sin(th)) < 1e-9 * max(P, 1)
    assert abs(Vb + Vc - P * math.cos(th)) < 1e-9 * max(P, 1)
    return dict(K=K, alpha=alpha, beta=beta, r=r, Vc=Vc, Hc=Hc, Vb=Vb, Hb=Hb, Mb=Mb, Mc=Mc)
