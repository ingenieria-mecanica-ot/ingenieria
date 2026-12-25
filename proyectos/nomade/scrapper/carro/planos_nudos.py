"""Planos D-74 del nudo del pivote (agarre inferior) y de la esquina viga transversal–columna del lado del contrapeso.
Geometría: contornos del STEP «10.04 - Carro Redler - Tensores» (19 dic) en datos-cad19/contornos_nudo.json
(cad_scripts/contornos_nudo.py). Vista de costado del pórtico desde +x (x = +612,5; el de x = −612,5 es simétrico).
En el dibujo: horizontal = −z del carro, vertical = y del STEP (y_RISA = y + 2300).
Uso: python planos_nudos.py [carpeta_salida]"""
import os, sys, json, math
from tikz_plano import P

H = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, '..', 'artefactos', 'carro-redler', 'planos')
C = json.load(open(os.path.join(H, 'datos-cad19', 'contornos_nudo.json')))
ESC = 20                                   # 1:5


def T(p):                                  # (y, z) del STEP -> (x, y) del dibujo
    return (-p[1], p[0])


def Ts(l):
    return [T(p) for p in l]


def f(v, d=0):
    return f'{v:.{d}f}'.replace('.', ',')


def area(l):
    return abs(0.5 * sum(l[i - 1][0] * l[i][1] - l[i][0] * l[i - 1][1] for i in range(len(l))))


D, N, PIE = C['diag']['eje_d'], C['diag']['normal'], C['diag']['pie']
YV0, YV1 = C['viga']['y']; ZC0, ZC1 = C['col_mas']['z']


def diag_pts(s0, s1, k=25.0):
    """Contorno de la diagonal 50×50 entre las abscisas s0 y s1 medidas desde su pie, en (y, z)."""
    q = lambda s, w: [PIE[0] + s * D[0] + w * N[0], PIE[1] + s * D[1] + w * N[1]]
    return [q(s0, -k), q(s1, -k), q(s1, k), q(s0, k)]


def base_pivote(p, z0, z1):
    """Viga transversal 80×80 y columna sobre la testera (z = +750), en vista; tramo z0..z1 de la viga."""
    p.pieza(Ts([[YV0, z0], [YV0, z1], [YV1, z1], [YV1, z0]]), 'ajena')
    p.pieza(Ts([[400, ZC0], [400, ZC1], [YV0, ZC1], [YV0, ZC0]]), 'ajena')
    p.linea(T([YV0 + 6.35, z0]), T([YV0 + 6.35, z1]), 'sg/oculta'); p.linea(T([YV1 - 6.35, z0]), T([YV1 - 6.35, z1]), 'sg/oculta')
    p.eje(T([700, z0 - 10]), T([700, z1 + 10])); p.eje(T([380, 750]), T([880, 750]))


def perno(p):
    y, z, r = C['perno']
    p.circ(T([y, z]), r); p.circ(T([y, z]), 20, 'sg/visible', 'black!35')


def nudo_pivote():
    """HOY (diagonal sobre la cartela G1) y PROPUESTA (chapa de nudo EN-30 agrandada, sin G1)."""
    p = P('nudo_pivote', ESC)
    for ox, prop in ((0.0, False), (650.0, True)):
        sh = lambda l: [(x + ox, y) for x, y in l]
        q = lambda pt: (T(pt)[0] + ox, T(pt)[1])
        # viga, columna y ejes
        p.pieza(sh(Ts([[YV0, 450], [YV0, 900], [YV1, 900], [YV1, 450]])), 'ajena')
        p.pieza(sh(Ts([[400, ZC0], [400, ZC1], [YV0, ZC1], [YV0, ZC0]])), 'ajena')
        p.eje(q([700, 440]), q([700, 910])); p.eje(q([390, 750]), q([890, 750]))
        if not prop:
            p.pieza(sh(Ts(C['en30'][0])), 'nueva'); p.pieza(sh(Ts(C['g1'][0])), 'corte fina')
            p.pieza(sh(Ts(diag_pts(0, 330))), 'nueva')
            p.rotulo('cartela G1 PL ¼″\\\\(30 kN ×ν entran por acá)', q([790, 600]), -1.6, 2.6)
            p.rotulo('oreja del pivote EN-30\\\\PL 22, pasante en viga y columna', q([600, 820]), -1.0, -1.6)
            p.rotulo('diagonal 50×50×3,2', q(diag_pts(250, 250)[0]), 1.2, -0.5)
            p.cotav(q([740, 641]), q([832, 641]), q([0, 520])[0], f(92), 'left')
            p.texto(q([375, 750]), '\\textbf{HOY}', 'north')
        else:
            nueva = C['en30_nueva']
            p.pieza(sh(Ts(nueva)), 'nueva')
            p.pieza(sh(Ts(diag_pts(0, 330))), 'nueva')
            p.pieza(sh(Ts(diag_pts(0, C['solape'], 11.5))), 'sg/oculta')          # ranura 23 en la diagonal
            # soldaduras: chapa a la cara de la columna y a la viga (ambos lados); diagonal a la chapa (4 filetes)
            p.sold(q([660, 640]), 1.6, -0.6, 'b', 'z6', cola='chapa a columna y viga (ambas caras)')
            p.sold(q(diag_pts(60, 60)[0]), 1.2, -1.4, 'b', 'z3', cola='4 filetes, L 130 (a verificar)')
            # cotas desde bordes
            p.cotav(q([460, 710]), q([660, 450]), q([0, 420])[0], f(200), 'right')
            zb = 710 + (nueva[1][1] - 710) * (660 - 460) / (nueva[1][0] - 460)
            p.cotah(q([460, 710]), q([660, zb]), 430, f(710 - zb), 'below')
            p.cota(q(diag_pts(0, 0, 37)[3]), q(diag_pts(C['solape'], 0, 37)[2]), 0.8, f(C['solape']))
            p.rotulo('EN-30 agrandada\\\\PL 22', q([560, 690]), 2.6, -1.6)
            p.rotulo('diagonal ranurada 23 × 140', q(diag_pts(200, 200)[3]), 1.0, 0.6)
            p.texto(q([375, 750]), '\\textbf{PROPUESTA}', 'north')
        y, z, r = C['perno']; p.circ(q([y, z]), r)
    a_hoy = area(C['en30'][0]) - area(C['en30'][1]); a_new = area(C['en30_nueva']) - area(C['en30'][1])
    kg = lambda a, t: a * t * 7.85e-6
    p.texto((25, 300), f'\\textbf{{Nudo del pivote}} (2, x = ±612,5) · PL F-24 · E70 · K3 · esc. 1:5 · '
             f'\\\\EN-30 agrandada (oreja + cartela de esquina + toma de la diagonal): {f(kg(a_hoy, 22.2), 1)} kg → {f(kg(a_new, 22.2), 1)} kg; la cartela G1 ({f(kg(area(C["g1"][0]), 6.35), 1)} kg) sale; diagonal ranurada 23 × 140', 'north')
    return p


def esquina_contrapeso():
    """Esquina interior viga–columna en z = −750: cartela G5 existente afuera; PROPUESTA: la misma G5 espejada adentro."""
    p = P('esquina_contrapeso', ESC)
    g5, g5e = C['g5'][0], C['g5_espejo']
    for ox, prop in ((0.0, False), (520.0, True)):
        sh = lambda l: [(x + ox, y) for x, y in l]
        q = lambda pt: (T(pt)[0] + ox, T(pt)[1])
        p.pieza(sh(Ts([[YV0, -980], [YV0, -520], [YV1, -520], [YV1, -980]])), 'ajena')
        p.pieza(sh(Ts([[400, -790], [400, -710], [YV0, -710], [YV0, -790]])), 'ajena')
        p.eje(q([700, -990]), q([700, -510])); p.eje(q([390, -750]), q([750, -750]))
        p.pieza(sh(Ts(g5)), 'nueva')
        if prop:
            p.pieza(sh(Ts(g5e)), 'nueva')
            p.sold(q([560, -710]), 2.2, -2.0, 'b', 'z5', cola='a viga y columna, como la G5')
            p.cotav(q([489.6, -618.8]), q([660, -618.8]), q([0, -595])[0], f(660 - 489.6), 'left')
            p.cotah(q([489.6, -710]), q([514.5, -618.8]), 455, f(91), 'below')
            p.rotulo('G5 espejada\\\\(misma pieza)', q([520, -660]), -1.6, -2.2)
            p.texto(q([375, -750]), '\\textbf{PROPUESTA}', 'north')
        else:
            p.rotulo('G5 existente\\\\(lado del canasto)', q([580, -835]), 1.2, -1.6)
            p.rotulo('esquina interior sin cartela\\\\Mz = −7,64 kN·m ×ν (V12, III-5a)', q([655, -705]), -2.4, -1.4)
            p.texto(q([375, -750]), '\\textbf{HOY}', 'north')
    p.texto((1010, 300), '\\textbf{Esquina viga transversal–columna, lado del contrapeso} (2, x = ±612,5) · esc. 1:5', 'north')
    return p


FIGS = [nudo_pivote, esquina_contrapeso]

if __name__ == '__main__':
    for fig in FIGS:
        print(fig.__name__, fig().compilar(OUT))
