"""Dimensionamiento aproximado del carro del redler con los esfuerzos de RISA V10 final (Tensores y Pistón), tal cual.
Las memorias completas se hacen después, en su hilo. Acá: un chequeo por modo de falla, cada uno con UNA combinación
(la que gobierna ese chequeo), desglosando valor ×ν (RISA), sin ν, capacidad, uso y factor de seguridad limpio.

Criterios (proyecto Nómade · Scrapper, CLAUDE.md):
- ISO 5049-1:1994 rige. Tensiones de RISA (×ν) contra la resistencia sin dividir (§5.3: σa = Rp0,2/ν).
- Soldaduras: tabla 10 (Fe 360 ≈ F-24): filete σw ×ν contra 113·ν_I... se usa la forma equivalente: τ_sinν ≤ 113 (I) / 127 (II) / 141 (III) MPa.
- Pernos de pivote y de horquilla: tabla 11, «fitted bolts, multiple shear»: τ ≤ 0,8·σa, σL ≤ 1,75·σa (σa = Rp0,2/ν).
- Bulones pretensados M20/M16 10.9 (HSFG): §6.3, tablas 12 a 16: T = (F − N)·μ/νT, μ 0,3 (superficies sin granallar), νT 1,4/1,25/1,1;
  N ≤ Na (tabla 16). Las cargas de RISA se dividen por ν (las tablas 13 y 16 ya traen su seguridad), como en la garra de Traslación.
- Chapas F-24 IRAM-IAS U 500-42 tabla 1: Fy 235 (e ≤ 16), 225 (16 < e ≤ 40); Fu 360. F-36: 355/335, Fu 490.
"""
import math, json, os
import numpy as np
import v10, demandas_v10 as D

H = os.path.dirname(os.path.abspath(__file__))
FY = lambda e, g='F-24': (235 if e <= 16 else 225) if g == 'F-24' else (355 if e <= 16 else 335)
NU_T = {1.5: 1.4, 1.33: 1.25, 1.2: 1.1}          # ISO tabla 13, por caso
NA_M20 = {1.5: 46.6, 1.33: 52.4, 1.2: 58.2}        # ISO tabla 16, M20, lg = 40 mm
NA_M16 = {1.5: 31.5, 1.33: 35.5, 1.2: 39.2}        # ISO tabla 16, M16, lg = 40 mm
F_M20, F_M16, MU = 155.0, 99.0, 0.3                # tabla 16 (F) y tabla 12 (μ, Fe 360 sin tratar)
TAU_W = {1.5: 113, 1.33: 127, 1.2: 141}
B_OREJA, B_HORQ, H_HORQ = 240.0, 240.0, 150.0      # base contra el tubo de oreja y horquilla, con contorno tangente al ojo (D-CR8)            # tabla 10, filete, corte, Fe 360
CASO = {1.5: 'I', 1.33: 'II', 1.2: 'III'}
FILAS = []


def fila(item, chequeo, var, comb, nu, dem_nu, cap, unidad, ref, nota=''):
    """dem_nu: demanda tal como sale de RISA (×ν). cap: resistencia sin dividir (Rp0,2, o tabla ISO × ν)."""
    uso = dem_nu / cap
    FILAS.append(dict(item=item, chequeo=chequeo, var=var, comb=comb, nu=nu, dem_nu=round(dem_nu, 2), dem=round(dem_nu / nu, 2),
                      cap=round(cap, 1), unidad=unidad, uso=round(uso, 3), fs=round(cap / (dem_nu / nu), 2) if dem_nu else None,
                      estado='verifica' if uso <= 1 else 'NO VERIFICA', ref=ref, nota=nota))
    return uso


def fila_hsfg(item, chequeo, var, comb, nu, V_nu, N_nu, d=20, ref='ISO 5049-1 §6.3, tablas 12, 13 y 16', nota=''):
    """Bulón pretensado 10.9: deslizamiento con la tracción que reduce el apriete, y tracción contra Na."""
    F, NA = (F_M20, NA_M20) if d == 20 else (F_M16, NA_M16)
    V, N = V_nu / nu, max(N_nu, 0) / nu
    T = (F - N) * MU / NU_T[nu]
    FILAS.append(dict(item=item, chequeo=chequeo + ' · deslizamiento', var=var, comb=comb, nu=nu, dem_nu=round(V_nu, 2), dem=round(V, 2),
                      cap=round(T, 1), unidad='kN', uso=round(V / T, 3), fs=None, estado='verifica' if V <= T else 'NO VERIFICA',
                      ref=ref, nota=f'T = (F − N)·μ/νT = ({F:g} − {N:.1f})·{MU}/{NU_T[nu]}' + ('; ' + nota if nota else '')))
    if N > 0:
        FILAS.append(dict(item=item, chequeo=chequeo + ' · tracción', var=var, comb=comb, nu=nu, dem_nu=round(N_nu, 2), dem=round(N, 2),
                          cap=NA[nu], unidad='kN', uso=round(N / NA[nu], 3), fs=None, estado='verifica' if N <= NA[nu] else 'NO VERIFICA',
                          ref='ISO 5049-1 §6.3.2, tabla 16 (lg 40 mm)', nota=''))
    return V / T


# ----------------------------------------------------------------------------- utilidades RISA
def unit(a, b):
    v = np.array(b, float) - np.array(a, float); return v / np.linalg.norm(v)


def nodo(var, n): return np.array(v10.leer(var)['nodos'][n], float)


def extremos(var, m):
    b = v10.leer(var)['barras'][m]; return nodo(var, b['i']), nodo(var, b['j'])


def fila_esf(var, m, lc, sec):
    return [r for r in v10.esf(var, m) if r[0] == lc and r[1] == sec][0]


def fuerza_sobre_nodo(var, m, lc, p):
    """Fuerza (kN, global) que la barra articulada m (solo axial) ejerce sobre el nodo p: tracción tira hacia el otro extremo."""
    a, b = extremos(var, m)
    sec = 1 if np.linalg.norm(a - p) < 2 else 5
    N = fila_esf(var, m, lc, sec)[2]                      # RISA: + compresión
    otro = b if sec == 1 else a
    return -N * unit(p, otro)


# ----------------------------------------------------------------------------- grupo de 4 bulones en la placa del fabricante
# Placa 200×200×⅝″ del fabricante del redler, 4 Ø22 en cuadrado de 100 (CAD del redler, 26/11). Plano de la placa ⟂ X.
R_B = 50 * math.sqrt(2)          # radio de cada bulón al centro del patrón (mm)
J_B = 4 * R_B ** 2               # Σ r² (mm²)


def grupo4(F, e_plano, lx):
    """Reparto elástico, conservador (Decisión de método a declarar):
    - corte por bulón = F_plano/4 + F_plano·|e|·r/Σr² (fuerza perpendicular al brazo, peor dirección);
    - tracción por bulón = |Fx|/4 + (lx·F_plano + |e|·|Fx|)·r/Σr² (eje de giro por el centro del patrón, sin efecto palanca).
    F: fuerza en el ojo (kN, global). e_plano: distancia del ojo al centro del patrón en el plano (mm). lx: distancia fuera del plano (mm)."""
    Fx = abs(F[0]); Fp = math.hypot(F[1], F[2])
    V = Fp / 4 + Fp * e_plano * R_B / J_B
    N = Fx / 4 + (lx * Fp + e_plano * Fx) * R_B / J_B
    return V, N


LX = 12.7         # placa de enganche PL 1″ apoyada contra la ⅝″ del fabricante: la fuerza del ojo actúa en su plano medio.
                  # (RISA separa los nudos 102,5 en X: es un desfase del modelo, no la geometría de la unión.)
E_INF = 200.0     # ojo del pivote a 200 del centro del patrón (placa de enganche inferior)
E_SUP = {'P': 200.0, 'T': math.hypot(25, 300)}   # ojo del cilindro; ojo más lejano de los tensores


def peor_lc(var, fun):
    """Recorre las combinaciones de tensión (I, II, III) y devuelve la de mayor uso según fun(lc, nu) -> (uso, datos)."""
    L = D.LC_TENSION(var); best = None
    for lc, nom in L.items():
        nu = D.NU(nom); u, dat = fun(lc, nu)
        if best is None or u > best[0]: best = (u, lc, nom, nu, dat)
    return best


VARN = {'T': 'Tensores', 'P': 'Pistón'}
PIV = {'T': ('M111', 'N_inf'), 'P': ('M111', 'N_inf')}


def item7():
    """Placas de enganche con los 4 M20 del fabricante + perno pivote Ø40 (inferior) y ojo del agarre superior."""
    for var in 'TP':
        vn = VARN[var]
        # --- agarre inferior: fuerza del rígido M111 en la sección del carro (pivote, momentos liberados)
        def f_inf(lc, nu):
            F, e = D.fuerza_global(var, 'M111', lc, 1)
            V, N = grupo4(F, E_INF, LX)
            T = (F_M20 - N / nu) * MU / NU_T[nu]
            return (V / nu) / T, (F, V, N)
        u, lc, nom, nu, (F, V, N) = peor_lc(var, f_inf)
        fila_hsfg('7', 'Agarre inferior: 4 M20 10.9 de la placa del fabricante', vn, nom, nu, V, N,
                  nota=f'|F| ojo = {np.linalg.norm(F):.1f} kN ×ν; ojo a 200 del centro y {LX:g} fuera del plano. NO verifica por rozamiento: se proponen topes de contacto (filas siguientes)')
        # PROPUESTA: 2 topes soldados a la placa de enganche, apoyados contra dos cantos opuestos de la placa ⅝″ del fabricante.
        # Toman el corte en el plano y la torsión F·e por contacto (cupla con brazo 200 = ancho de la placa); los 4 M20 quedan para la tracción.
        Fp = math.hypot(F[1], F[2]); Ft = Fp + Fp * E_INF / 200.0
        fila('7', 'Tope de contacto contra el canto ⅝″ del fabricante (150 de largo) · aplastamiento', vn, nom, nu, Ft * 1e3 / (15.9 * 150), FY(15.9), 'MPa',
             'ISO 5049-1 §5.3 (σ ≤ Rp0,2)', 'tope PL ¾″ × 150, ajustado con laina; cupla F·e / 200 más el corte directo en un tope (conservador)')
        fila('7', 'Tope: filete z8 a la placa de enganche (2 × 150)', vn, nom, nu, Ft * 1e3 / (2 * 150 * 0.7 * 8), TAU_W[nu] * nu, 'MPa',
             'ISO 5049-1 tabla 10 (filete, corte), resultante sobre la garganta')
        Fm = np.linalg.norm(F)
        # perno Ø40 en doble corte (horquilla 2 × PL 1″, placa de enganche PL 1″ al medio, luz 0,8 por lado)
        d = 40.0; A = math.pi * d * d / 4
        fila('7', 'Perno pivote Ø40 · corte doble', vn, nom, nu, Fm * 1e3 / (2 * A), 0.8 * FY(40), 'MPa',
             'ISO 5049-1 tabla 11 (perno ajustado, corte múltiple: 0,8·σa)', 'material del perno: SUPUESTO Rp0,2 ≥ 225 MPa')
        M = Fm * 1e3 * ((27 + 25.4) / 4 - 25.4 / 8)          # N·mm, viga simplemente apoyada en el centro de cada oreja
        fila('7', 'Perno pivote Ø40 · flexión', vn, nom, nu, M / (math.pi * d ** 3 / 32), FY(40), 'MPa',
             'ISO 5049-1 §5.3 (σ ≤ Rp0,2 con esfuerzos ×ν)', 'M = F·(L/4 − b/8), L = 52,4, b = 25,4')
        fila('7', 'Ojo Ø41 de la placa de enganche PL 1″ · aplastamiento', vn, nom, nu, Fm * 1e3 / (d * 25.4), 1.75 * FY(25.4), 'MPa',
             'ISO 5049-1 tabla 11 (σL = 1,75·σa)')
        # anillo alrededor del ojo: R exterior 60 (horquilla y placa), dos secciones netas
        R = 60.0
        fila('7', 'Ojo de la placa y de la horquilla · tracción en el anillo (R 60)', vn, nom, nu, Fm * 1e3 / (2 * 25.4 * (R - 20.5)), FY(25.4), 'MPa',
             'ISO 5049-1 §5.3 (σ ≤ Rp0,2); método simplificado, sin concentración de tensiones (memoria a desarrollar)')
        # horquilla: cada chapa PL 1″ lleva F/2 a 150 de la base; con F paralela al tubo la base trabaja a flexión.
        # Unión a la base con ½V de penetración completa: rige el metal base (ISO 5049-1 §5.3).
        Mh = Fm / 2 * 1e3 * H_HORQ
        fila('7', f'Horquilla PL 1″ · flexión en la base ({B_HORQ:g} de largo, ½V pen. completa)', vn, nom, nu,
             Mh / (25.4 * B_HORQ ** 2 / 6) + Fm / 2 * 1e3 / (25.4 * B_HORQ), FY(25.4), 'MPa',
             'ISO 5049-1 §5.3 (σ ≤ Rp0,2)', f'|F| entera paralela al tubo y además como tracción (conservador); con la base de 120 daba {(Mh / (25.4 * 120 ** 2 / 6) + Fm / 2 * 1e3 / (25.4 * 120)) / FY(25.4):.2f}')
        # --- agarre superior
        # ojos del lado del redler (x > 0) de los tensores o del cilindro: el extremo de mayor z (la torre queda atrás, z < 0)
        Rv = v10.leer(var)
        ojos = [(m, nodo(var, max((Rv['barras'][m]['i'], Rv['barras'][m]['j']), key=lambda n: Rv['nodos'][n][2])))
                for m, c in Rv['cc'].items() if c['shp'].startswith('D') and nodo(var, Rv['barras'][m]['i'])[0] > 0]
        mem = [m for m, _ in ojos]

        def f_sup(lc, nu):
            F = sum(fuerza_sobre_nodo(var, m, lc, p) for m, p in ojos)
            V, N = grupo4(F, E_SUP[var], LX)
            T = (F_M20 - N / nu) * MU / NU_T[nu]
            return (V / nu) / T, (F, V, N)
        u, lc, nom, nu, (F, V, N) = peor_lc(var, f_sup)
        fila_hsfg('7', 'Agarre superior: 4 M20 10.9 de la placa del fabricante', vn, nom, nu, V, N,
                  nota=f'|F| = {np.linalg.norm(F):.1f} kN ×ν ({" + ".join(mem)}); ojo a {E_SUP[var]:.0f} del centro')
        # mismos topes de contacto que en el agarre inferior (los 4 M20 quedan para la tracción)
        Fp = math.hypot(F[1], F[2]); Ft = Fp + Fp * E_SUP[var] / 200.0
        fila('7', 'Agarre superior: tope de contacto contra el canto ⅝″ (150 de largo) · aplastamiento', vn, nom, nu, Ft * 1e3 / (15.9 * 150), FY(15.9), 'MPa',
             'ISO 5049-1 §5.3 (σ ≤ Rp0,2)', 'mismo tope PL ¾″ × 150 con laina que en el agarre inferior')
        fila('7', 'Agarre superior: tope, filete z8 (2 × 150)', vn, nom, nu, Ft * 1e3 / (2 * 150 * 0.7 * 8), TAU_W[nu] * nu, 'MPa',
             'ISO 5049-1 tabla 10 (filete, corte), resultante sobre la garganta')


def item89():
    """Tensores (Green Pin G-6313) y cilindro con su traba; orejas de la torre y ojos de la placa superior."""
    WLL = {'1': 44.5, '3/4': 23.1}           # kN, catálogo Green Pin G-6313 (PDF de Fede 17/12)
    for var, mems in (('T', ['M104', 'M105', 'M131', 'M132']), ('P', ['M131', 'M132'])):
        vn = VARN[var]
        for m in mems:
            r = D.peor(var, m, lambda x: -x[2])
            Tn = -r['N']
            tmin = min(-x[2] for x in v10.esf(var, m) if x[0] in D.LC_TENSION(var))
            if var == 'T':
                tam = '1' if m in ('M104', 'M105') else '1'
                fila('8', f'Tensor {m} G-6313 {tam}″ · carga de trabajo (WLL)', vn, r['comb'], r['nu'], Tn, WLL[tam] * r['nu'], 'kN',
                     'Fabricante (Green Pin G-6313, WLL; ya incluye su coeficiente)',
                     f'tracción mínima en I/II/III: {tmin:.1f} kN ×ν (nunca se comprime)')
                d, t, gap = 22.0, 25.4, 31.0
            else:
                fila('9', f'Traba del cilindro {m}: 2 planchuelas 2½″ × ½″ · sección neta', vn, r['comb'], r['nu'], Tn * 1e3 / (2 * (63.5 - 22) * 12.7), FY(12.7),
                     'MPa', 'ISO 5049-1 §5.3', f'tracción mínima en I/II/III: {tmin:.1f} kN ×ν')
                fila_hsfg('9', f'Traba del cilindro {m}: 1 M20 por planchuela y extremo', vn, r['comb'], r['nu'], Tn / 2, 0,
                          nota='coliso 22 × 80 para regular: la tabla 12 no trata agujeros ovalados (a confirmar en la memoria)')
                d, t = 25.0, 25.4
            Ab = math.pi * d * d / 4
            num = '8' if var == 'T' else '9'
            fila(num, f'Oreja de la torre y ojo de la placa ({m}) · aplastamiento PL 1″', vn, r['comb'], r['nu'], Tn * 1e3 / (d * t), 1.75 * FY(t), 'MPa',
                 'ISO 5049-1 tabla 11 (σL = 1,75·σa)', f'perno Ø{d:g} del fabricante')
            R = 2 * d
            fila(num, f'Oreja ({m}) · anillo R {R:g}', vn, r['comb'], r['nu'], Tn * 1e3 / (2 * t * (R - d / 2 - 0.5)), FY(t), 'MPa',
                 'ISO 5049-1 §5.3; método simplificado (memoria a desarrollar)')
            Lo = 160.0 if var == 'T' else 400.0     # ojo a 160 de la base (tensor) o 400 (cilindro)
            Lw, a = 2 * B_OREJA, 0.7 * 8                 # filete 8 a los dos lados de la base
            fila(num, f'Oreja ({m}) · filete 8 a ambos lados, {B_OREJA:g} de largo', vn, r['comb'], r['nu'], Tn * 1e3 / (Lw * a), TAU_W[r['nu']] * r['nu'], 'MPa',
                 'ISO 5049-1 tabla 10 (filete, corte), resultante sobre la garganta',
                 f'conservador: toda la fuerza como corte en la garganta. La fuerza va en el eje de la oreja; una fuerza transversal en el ojo '
                 f'(a {Lo:g} de la base) se admite hasta {TAU_W[r["nu"]] * r["nu"] * 2 * a * B_OREJA ** 2 / 6 / Lo / 1e3:.0f} kN ×ν '
                 f'(con base 120: {TAU_W[r["nu"]] * r["nu"] * 2 * a * 120 ** 2 / 6 / Lo / 1e3:.0f} kN)')
        if var == 'P':
            r = D.peor(var, 'M131', lambda x: -x[2])
            FILAS.append(dict(item='9', chequeo='Cilindro Moro 70008 · tiro a 118 bar (solo regulación, sin carga de servicio)', var=vn, comb='montaje', nu=None,
                              dem_nu=None, dem=None, cap=23.9, unidad='kN', uso=None, fs=None, estado='falta combinación',
                              ref='Fabricante (Moro, área anular 2027 mm²)',
                              nota=f'En servicio la traba toma {-r["N"]:.1f} kN ×ν ({-r["N"] / r["nu"]:.1f} sin ν): el cilindro no puede sostenerlo. La fuerza de regulación pide una combinación de montaje (peso propio + redler vacío) que RISA no tiene.'))


def reacciones(var, lc): return {r[1]: r for r in v10.leer(var)['reac'] if r[0] == lc}


def item1_2():
    """Unión motor–testera (ménsula y patas del Lentax) y eje estriado. El par en la rueda motriz está acotado por la
    adherencia: T = μ·R·r (ISO 5049-1 §3.3.4, μ = 0,25; D-TR11/12). Se toma la reacción vertical máxima de las
    ruedas motrices (N1, N73, z = +750) en los casos I y II, sin ν, y el par resultante se trata como acción del caso I (×1,5)."""
    for var in 'TP':
        vn = VARN[var]; best = (0, None)
        for lc, nom in D.LC_TENSION(var).items():
            if not nom.startswith(('I-', 'II-')): continue
            R = reacciones(var, lc)
            for n in ('N1', 'N73'):
                if n in R and R[n][3] / D.NU(nom) > best[0]: best = (R[n][3] / D.NU(nom), nom, n)
        Rv, nom, n = best
        T = 0.25 * Rv * 0.100                               # kN·m, rueda Ø200
        nu = 1.5
        # patas del Lentax: STEP 4 × M12 en 155 × 160 (catálogo dice M16 en 140 × 240: se toma el STEP, el más chico)
        Fp = T / 0.160 / 2 + 0.72 / 4                          # kN por bulón: cupla en las 2 filas + peso del motorreductor (72 kg)
        A12 = 84.3                                             # mm², área resistente M12 (ISO 898-1)
        fila('1', 'Patas del Lentax: 4 M12 8.8 · corte (par de adherencia)', vn, f'{nom} (rueda {n}, R = {Rv:.1f} kN sin ν)', nu, Fp * nu * 1e3 / A12,
             0.5 * 640 * nu / nu, 'MPa', 'ISO 5049-1 tabla 11 (bulón no ajustado: τ = 0,5·σa); 8.8: Rp0,2 640 MPa (ISO 898-1, SUPUESTO de lectura)',
             f'T = 0,25·{Rv:.1f}·0,100 = {T:.2f} kN·m (> par nominal de la caja 0,432 kN·m)')
        # ménsula: respaldo soldado al alma de la testera con 2 filetes z6 verticales de 240 (cartelas aparte)
        Lw, a = 2 * 240, 0.7 * 6
        fila('1', 'Ménsula: respaldo al alma, filete z6 (2 × 240)', vn, nom, nu, (2 * T / 0.160 + 0.72) * nu * 1e3 / (Lw * a), TAU_W[1.5] * 1.5, 'MPa',
             'ISO 5049-1 tabla 10 (filete, corte), resultante sobre la garganta')
        # eje estriado: torsión en el fondo del estriado Ø46,1 y chaveta 14 × 9 × 200 en el eje hueco Ø50
        d = 46.1; tau = 16 * T * 1e6 / (math.pi * d ** 3)
        fila('2', 'Eje: torsión en el fondo del estriado Ø46,1', vn, nom, nu, tau * nu, 235 / math.sqrt(3), 'MPa',
             'ISO 5049-1 §5.3 (τ ≤ Rp0,2/√3)', 'material del eje: SUPUESTO Rp0,2 ≥ 235 MPa; fatiga en la memoria')
        Fk = 2 * T / 0.050                                     # kN en la chaveta
        fila('2', 'Chaveta 14 × 9 × 200 · corte', vn, nom, nu, Fk * nu * 1e3 / (14 * 200), 235 / math.sqrt(3), 'MPa', 'ISO 5049-1 §5.3')
        fila('2', 'Chaveta · aplastamiento en el cubo (h − t1 = 3,6)', vn, nom, nu, Fk * nu * 1e3 / (3.6 * 200), 235, 'MPa', 'ISO 5049-1 §5.3 (σ ≤ Rp0,2)',
             'altura de contacto en el cubo: 9 − 5,4 (DIN 6885, SUPUESTO de lectura)')


def item3_4():
    import detalle_componentes as DC
    Ac, Ic, Wc = DC.seccion(True); Aa, Ia, Wa = DC.seccion(False)
    for var in 'TP':
        vn = VARN[var]
        # vuelco: reacción vertical mínima en las combinaciones VU (despegue = garra trabaja)
        d = v10.leer(var); mn = (1e9, None, None)
        for lc, nom in d['lc'].items():
            if nom.startswith('VU'):
                for n, r in reacciones(var, lc).items():
                    if r[3] < mn[0]: mn = (r[3], nom, n)
        FILAS.append(dict(item='3', chequeo='Garra antivuelco · ¿despega alguna rueda en RISA (carro solo)?', var=vn, comb=mn[1], nu=None, dem_nu=round(mn[0], 2),
                          dem=None, cap=0.0, unidad='kN', uso=None, fs=None, estado='no despega' if mn[0] > 0 else 'DESPEGA',
                          ref='Modelo estructural RISA V10', nota=f'rueda {mn[2]}: Ry mínima {mn[0]:.2f} kN. Con D-CR7 (punta apoyada = 0, 20 dic) la demanda de la garra es este levantamiento (ver testera_cierre.py).'))
        # testera M2 / M4: flexión con la sección cerrada (entre ruedas) y abierta (en el bloque), corte en almas
        for m in ('M2', 'M4'):
            filas = [r for r in v10.esf(var, m) if r[0] in D.LC_TENSION(var)]
            L = D.LC_TENSION(var)
            r = max(filas, key=lambda x: math.hypot(x[6], x[7]))
            M = math.hypot(r[6], r[7]) * 1e6
            fila('4', f'Testera {m} · flexión, cajón cerrado (W = {Wc / 1e3:.0f} cm³)', vn, L[r[0]], D.NU(L[r[0]]), M / Wc, FY(12.7), 'MPa',
                 'ISO 5049-1 §5.3', f'M = {M / 1e6:.2f} kN·m, sección {r[1]}')
            ra = max([x for x in filas if x[1] in (1, 5)], key=lambda x: math.hypot(x[6], x[7]))
            Ma = math.hypot(ra[6], ra[7]) * 1e6
            fila('4', f'Testera {m} · flexión en la rueda, cajón abierto (W = {Wa / 1e3:.0f} cm³)', vn, L[ra[0]], D.NU(L[ra[0]]), Ma / Wa, FY(12.7), 'MPa',
                 'ISO 5049-1 §5.3', f'M = {Ma / 1e6:.2f} kN·m en el apoyo')
            rv = max(filas, key=lambda x: math.hypot(x[3], x[4]))
            V = math.hypot(rv[3], rv[4]) * 1e3
            fila('4', f'Testera {m} · corte en 2 almas PL 3/16″ × 220', vn, L[rv[0]], D.NU(L[rv[0]]), V / (2 * 4.76 * 220), FY(4.76) / math.sqrt(3), 'MPa',
                 'ISO 5049-1 §5.3 (τ ≤ Rp0,2/√3)')
        # unión K del bloque DRS: 4 M16 10.9 pretensados, fuerzas horizontales de la rueda (la vertical apoya por contacto)
        best = (0, None)
        for lc, nom in D.LC_TENSION(var).items():
            nu = D.NU(nom)
            for n, r in reacciones(var, lc).items():
                V = math.hypot(r[2], r[4]) / 4; N = max(-r[3], 0) / 4
                T = (F_M16 - N / nu) * MU / NU_T[nu]
                if (V / nu) / T > best[0]: best = ((V / nu) / T, (nom, nu, V, N, n))
        nom, nu, V, N, n = best[1]
        fila_hsfg('4', f'Bloque DRS a la testera: 4 M16 10.9 (unión K), rueda {n}', vn, nom, nu, V, N, d=16,
                  nota='la vertical llega por contacto tapa–ala; los centradores Ø34,6 no se cuentan')


def item5_6_10():
    for var in 'TP':
        vn = VARN[var]; d = v10.leer(var); L = D.LC_TENSION(var)
        # bridas tipo: 4 M16 10.9 pretensados en cuadrado p (80×80: p = 140; 50×50: p = 110), en cualquier extremo de barra
        for shp, p in (('80X80X4.75', 140.0), ('50X50X3.2', 110.0)):
            best = (0, None)
            for m, c in d['cc'].items():
                if not c['shp'].startswith(shp[:6]): continue      # 80X80X4.75 (V10) o 80X80X6.35 (V14)
                for r in v10.esf(var, m):
                    if r[0] not in L or r[1] not in (1, 5): continue
                    nu = D.NU(L[r[0]])
                    N = max(-r[2], 0) / 4 + (abs(r[6]) + abs(r[7])) * 1e3 / (2 * p)
                    V = math.hypot(r[3], r[4]) / 4 + abs(r[5]) * 1e3 / (4 * p / math.sqrt(2))
                    T = (F_M16 - N / nu) * MU / NU_T[nu]
                    u = max((V / nu) / T, (N / nu) / NA_M16[nu])
                    if u > best[0]: best = (u, (m, L[r[0]], nu, V, N))
            m, nom, nu, V, N = best[1]
            fila_hsfg('5', f'Brida tipo {shp[:5]}: 4 M16 10.9 en cuadrado de {p:g} (peor extremo: {m})', vn, nom, nu, V, N, d=16,
                      nota='tracción con brazo p entre filas, sin efecto palanca (chapa ≥ ¾″ a verificar en la memoria)')
        # cartelas: pie de las columnas 80×80 y de las diagonales sobre la testera, filete z6 todo alrededor
        a, b = 0.7 * 6, 80.0
        Aw = 4 * b * a; Iw = 2 * (b * a * (b / 2) ** 2) + 2 * (a * b ** 3 / 12); Ww = Iw / (b / 2)
        best = (0, None)
        for m in ('M21', 'M22', 'M5', 'M6', 'M169', 'M170', 'M171', 'M172'):
            if m not in d['barras']: continue
            for r in v10.esf(var, m):
                if r[0] not in L or r[1] not in (1, 5): continue
                nu = D.NU(L[r[0]])
                s = abs(r[2]) * 1e3 / Aw + (abs(r[6]) + abs(r[7])) * 1e6 / Ww
                t = math.hypot(r[3], r[4]) * 1e3 / Aw + abs(r[5]) * 1e6 / (2 * b * b * a)
                sr = math.hypot(s, t) / nu
                u = sr / TAU_W[nu]
                if u > best[0]: best = (u, (m, L[r[0]], nu, sr * nu))
        m, nom, nu, s = best[1]
        fila('6', f'Pie de columna o diagonal 80×80 sobre la testera: filete z6 todo alrededor, sin cartela (peor: {m})', vn, nom, nu, s, TAU_W[nu] * nu, 'MPa',
             'ISO 5049-1 tabla 10 (filete, corte), resultante sobre la garganta', 'conservador: suma directa de axial y flexión, resultante con el corte')
        # estructura: code check de RISA (AISC 360 con φ), por perfil
        u = {}
        for m, c in d['cc'].items():
            if c['shp'] not in u or c['uc'] > u[c['shp']][0]: u[c['shp']] = (c['uc'], m, c['lc'], c['ec'])
        for shp, (uc, m, lc, ec) in u.items():
            nom = d['lc'][lc]; nu = D.NU(nom) or 1.0
            FILAS.append(dict(item='10', chequeo=f'Barras {shp}: code check de RISA (peor: {m}, ec. {ec})', var=vn, comb=nom, nu=nu, dem_nu=None, dem=None,
                              cap=None, unidad='UC', uso=uc, fs=round(nu / (uc * 0.9), 2), estado='verifica' if uc <= 1 else 'NO VERIFICA',
                              ref='Modelo estructural RISA (AISC 360 con φ = 0,9; FS limpio = ν / (UC·0,9), D-68)',
                              nota='la barra del tensor (D16.6) es el tensor comercial: rige su WLL (ítem 8)' if shp.startswith('D') else ''))


def item11():
    """Peso del carro V10 contra el del modelo integrado del puente V19_V2 (barras «Redler», 733 kg de tubo, mismos ejes)."""
    import detalle_componentes as DC
    kgm = {'160X160X4.8': 4 * (160 - 4.8) * 4.8 * 7.85e-3, '80X80X4.75': 4 * (80 - 4.75) * 4.75 * 7.85e-3, '50X50X3.2': 4 * (50 - 3.2) * 3.2 * 7.85e-3}
    out = {}
    for var in 'TP':
        d = v10.leer(var); W = 0
        for m, b in d['barras'].items():
            s = d['cc'].get(m, {}).get('shp')
            if s in kgm: W += math.dist(d['nodos'][b['i']], d['nodos'][b['j']]) / 1e3 * kgm[s]
        caj = DC.seccion(True)[0] * 7.85e-3 * DC.L_TEST / 1e3 * 2
        tub_t = 5.0 * kgm['160X160X4.8']
        out[var] = dict(tubo=round(W), con_cajon=round(W - tub_t + caj), motores=2 * 72)
    return out


if __name__ == '__main__':
    import sys
    V = 'v14' if 'V14' in sys.argv else 'v10'   # V14: mismos chequeos con las corridas del 20 dic
    if V == 'v14':
        v10.VAR['T'], v10.VAR['P'] = v10.VAR['T14'], v10.VAR['P14']
    item7(); item89(); item1_2(); item3_4(); item5_6_10()
    pes = item11()
    json.dump(dict(filas=FILAS, peso=pes, integrado_kg=733), open(os.path.join(H, f'dim_{V}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for f in FILAS:
        print(f"{f['item']:>2} {f['var'][:4]:4} {f['chequeo'][:70]:70} {str(f['comb'])[:14]:14} {f['uso']!s:6} {f['estado']}")
    print(pes)
