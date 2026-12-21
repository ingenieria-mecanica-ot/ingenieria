"""Agarre superior carro–redler sin excentricidad (pedido de Fede, 20 dic 21:26 ART): HOY y PROPUESTA en corte horizontal
por los ojos (vista desde arriba). Horizontal: u = x − 612,5 (plano de la estructura); vertical: z del STEP «10.04 Tensores».
Cotas HOY: cajas de las piezas del STEP (cad20/T.json). La PROPUESTA repite la idea del agarre inferior: la carga entra
en el plano de la estructura por una lengua PL 1″ emparedada entre la EN-37 (afuera) y una chapa interior, debajo del
anclaje del redler, y la oreja de la torre EN-35 pasa por una ranura del tubo 50×50 (como la EN-30).
Uso: python3 agarre_superior.py [carpeta_salida]"""
import os, sys, math
from tikz_plano import P

H = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, '..', 'artefactos', 'carro-redler', 'planos')
X0 = 612.5
u = lambda x: x - X0
f = lambda v, d=0: f'{v:.{d}f}'.replace('.', ',')

# STEP (x en mm; z en mm)
TUBO = (587.5, 637.5, -375.0, -325.0)            # 50×50×3,2 del nudo de la torre
PLACA = (609.5, 625.4, 334.0, 628.0)             # placa ⅝″ del redler (Tercero)
ANCL = (509.5, 609.5, 334.0, 628.0)              # anclaje del redler hacia adentro
EN12 = (625.4, 638.1, 341.0, 614.0); EN37 = (638.1, 663.5, 233.0, 603.0); EN35 = (637.5, 662.9, -375.0, -219.0)
Z_OJO_HOY = 269.0                                 # perno móvil del cilindro y del tensor diagonal (visor_mecanismo)
# PROPUESTA
T1 = 25.4
LENG = (600.0, 625.4)                             # lengua PL 1″: eje en x 612,7
EN37N = (625.4, 650.8)                            # EN-37 directo sobre la placa del redler (sin la EN-12)
INT = (574.6, 600.0)                              # chapa interior PL 1″
Z_SAND = (290.0, 330.0)                           # franja emparedada, debajo del anclaje (z < 334)
Z_OJO = 210.0                                     # ojo nuevo: 80 debajo de la franja para la horquilla del tensor o del cilindro
FIJO = (1439.8, -254.8); MOVIL_Y = 1870.2         # cilindro y tensor diagonal (y, z) del STEP

assert LENG[0] >= INT[1] and EN37N[0] >= LENG[1]
assert Z_SAND[1] < PLACA[2] and Z_OJO + 50 < Z_SAND[0]          # lengua y chapas debajo del redler; lóbulo R50 libre
assert abs((LENG[0] + LENG[1]) / 2 - X0) < 1                    # sin excentricidad (0,2 mm)


def largo(z):
    return math.hypot(MOVIL_Y - FIJO[0], z - FIJO[1])


def r(p, b, est):
    p.rect(u(b[0]), b[2], b[1] - b[0], b[3] - b[2], est)


def vista(p, ox, prop):
    R = lambda b, est: p.rect(u(b[0]) + ox, b[2], b[1] - b[0], b[3] - b[2], est)
    q = lambda x, z: (u(x) + ox, z)
    R(TUBO, 'corte'); R((TUBO[0] + 3.2, TUBO[1] - 3.2, TUBO[2] + 3.2, TUBO[3] - 3.2), 'ajena')
    R(PLACA, 'ajena'); R(ANCL, 'ajena')
    p.eje(q(X0, -430), q(X0, 660))
    if not prop:
        R(EN35, 'nueva'); R(EN12, 'nueva'); R(EN37, 'nueva')
        xl = (EN37[0] + EN37[1]) / 2
        p.linea(q(xl, -300), q(xl, Z_OJO_HOY), 'sg/oculta')
        p.cotah(q(X0, -400), q(xl, -400), -415, f(xl - X0, 1), 'below')
        p.rotulo('EN-35 soldada a la cara\\\\exterior del tubo', q(EN35[0], -250), -2.2, -0.4)
        p.rotulo('EN-12 ½″ + EN-37 1″\\\\(solo del lado de afuera)', q(EN37[1], 300), 1.4, -0.6)
        p.rotulo('línea del tensor / cilindro', q(xl, 0), 1.4, 0.3)
        p.texto(q(X0, -470), '\\textbf{HOY}: excentricidad ' + f(xl - X0, 1) + ' mm', 'north')
    else:
        # oreja de la torre pasante por el tubo, en el plano de la estructura
        R((X0 - T1 / 2, X0 + T1 / 2, -395.0, -219.0), 'nueva')
        R(EN37N + (Z_SAND[0], 603.0), 'nueva')
        R(INT + Z_SAND, 'nueva')
        R(LENG + (Z_OJO - 50, Z_SAND[1]), 'nueva')
        p.linea(q(X0, -300), q(X0, Z_OJO), 'sg/oculta')
        p.circ(q(X0, Z_OJO), 1.5, 'sg/visible', 'black')
        p.filete(q(LENG[1], Z_SAND[0]), (1, 0), (0, -1), 8); p.filete(q(LENG[0], Z_SAND[0]), (-1, 0), (0, -1), 8)
        p.sold(q(LENG[1] + 2, Z_SAND[0] - 2), 1.6, -0.8, 'a', 'z8', cola='lengua a EN8 y a EN15, todo el largo')
        p.rotulo('oreja de la torre EN9 PL 1″ pasante\\\\(ranura 25,4 + 2 en el tubo 50×50)', q(X0 + T1 / 2, -260), 1.8, -0.2)
        p.rotulo('LENGUA EN13 PL 1″ con el ojo\\\\eje en x 612,7', q(LENG[1], Z_OJO - 30), 1.8, -1.2)
        p.rotulo('chapa interior EN15 PL 1″\\\\(debajo del anclaje)', q(INT[0], 310), -2.0, -2.4)
        p.rotulo('EN8 PL 1″ sobre la placa ⅝″ del redler\\\\4 M20 10.9 al anclaje', q(EN37N[1], 500), 1.6, 0.6)
        p.cotav(q(EN37N[1], Z_SAND[0]), q(EN37N[1], Z_SAND[1]), u(EN37N[1]) + ox + 40, f(Z_SAND[1] - Z_SAND[0]), 'right')
        p.cotav(q(LENG[1], Z_OJO), q(LENG[1], Z_SAND[0]), u(EN37N[1]) + ox + 80, f(Z_SAND[0] - Z_OJO), 'right')
        p.texto(q(X0, -470), '\\textbf{PROPUESTA}: carga en el plano de la estructura', 'north')
    p.rotulo('placa ⅝″ y anclaje\\\\del redler (Tercero)', q(ANCL[0] + 20, 600), -1.0, 0.6)
    p.rotulo('tubo 50×50×3,2\\\\del nudo', q(TUBO[0], -350), -1.4, -0.6)


def plano():
    p = P('agarre_superior', 12.5)                  # 1:8
    vista(p, 0.0, False)
    vista(p, 560.0, True)
    p.texto((280, -560), '\\textbf{Agarre superior carro–redler} · corte horizontal por los ojos, visto desde arriba (x hacia afuera, z del STEP) · '
                         'PL F-24 · E70 · K3 · esc. 1:8\\\\Ojo del cilindro y del tensor diagonal: z ' + f(Z_OJO_HOY) + ' → ' + f(Z_OJO)
            + f' (largo entre pernos {f(largo(Z_OJO_HOY), 1)} → {f(largo(Z_OJO), 1)} mm)', 'north')
    return p


if __name__ == '__main__':
    p = plano(); print(p.nombre, p.compilar(OUT))
    print('largos', round(largo(Z_OJO_HOY), 1), round(largo(Z_OJO), 1))


def verif_filete_lengua(F_nu=58.56, nu=1.2, L=315.0, a=0.7 * 8, y_ojo=1870.2, y_c=1991.5, z_w=290.0, ex=12.7):
    """Filete z8 lengua–EN-37 (línea a lo largo de y, en z 290), cilindro M131 de RISA V14, III-5a (peor caso).
    Largo = el de la EN-37 del STEP (y 1834–2149). Método elástico de la línea de soldadura."""
    dy, dz = MOVIL_Y - FIJO[0], Z_OJO - FIJO[1]           # dirección del cilindro en el plano y–z
    n = (dy * dy + dz * dz) ** 0.5
    Fy, Fz = F_nu * dy / n, F_nu * dz / n                 # kN ×ν
    ry, rz = y_ojo - y_c, Z_OJO - z_w                     # ojo respecto del baricentro del filete
    M = abs(ry * Fz - rz * Fy)                            # kN·mm, en el plano de la lengua
    A, S = a * L, a * L * L / 6
    f_t = Fz * 1e3 / A + M * 1e3 / S                      # transversal al filete, extremo más cargado
    f_l = Fy * 1e3 / A                                    # longitudinal
    f_x = Fz * ex / 40.0 * 1e3 / A                        # par por la excentricidad 12,7 contra el apoyo de 40 mm
    f = (f_t ** 2 + f_l ** 2 + f_x ** 2) ** 0.5
    return f, M


if __name__ == '__main__':
    import dim_v10
    f, M = verif_filete_lengua()
    cap = dim_v10.TAU_W[1.2] * 1.2
    assert 0 < f < 1000 and abs(cap - 169.2) < 1
    print(f'filete lengua: M {M/1e3:.2f} kN·m · f {f:.1f} MPa ×ν · cap {cap:.1f} · uso {f/cap:.2f}')
    print(f'HOY: momento por excentricidad {58.56 * 0.0383:.2f} kN·m ×ν (M131 pistón)')
