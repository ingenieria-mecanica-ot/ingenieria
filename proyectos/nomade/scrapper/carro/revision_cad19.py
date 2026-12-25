"""Revisión de los STEP del carro (Fede, 19 dic): pesos, cinemática de la regulación y sección de la testera.
Fuente: cad_scripts/inv_T.json e inv_P.json (cad_scripts/step_inventario.py sobre
'10.04 - Carro Redler - Tensores.STEP' y '- Pistones.STEP'). Acero 7850 kg/m3; hormigón 2500 kg/m3.
Uso: python revision_cad19.py"""
import json, math, collections, os
D = os.path.dirname(os.path.abspath(__file__))
def inv(k): return [p for p in json.load(open(f'{D}/cad_scripts/inv_{k}.json')) if not p['p'].startswith('10.06')]
def grupo(n):
    if 'DRS' in n: return 'Bloques DRS (Demag)'
    if 'LENTAX' in n: return 'Motorreductores Lentax'
    if 'Contrapeso' in n: return 'Contrapeso (hormigón)'
    if 'G6313' in n or 'Moro' in n: return 'Tensores o cilindros'
    if 'Testera' in n or 'Ejes_TE' in n: return 'Testeras (chapas y ejes)'
    if '80x80' in n: return 'Tubos 80x80x6,35'
    if '50x50' in n: return 'Tubos 50x50x3,2'
    if 'Cartela' in n: return 'Cartelas'
    if 'Enganche' in n: return 'Placas y pernos de enganche'
    if 'Bridas' in n: return 'Bridas'
    if 'Tolva' in n: return 'Tolva de descarga'
    return 'Otros'
def pesos(k):
    g = collections.defaultdict(float)
    for p in inv(k):
        rho = 2500 if 'Contrapeso' in p['n'] else 7850
        g[grupo(p['n'])] += p['vol'] * 1e-9 * rho
    return dict(g)
# --- cinemática (plano y-z del carro, mm; centros de perno medidos en la malla del STEP) ---
PIV, TIP = (800.0, 750.0), (-2608.0, 3375.0)
BAR = {'diagonal': ((1439.8, -254.8), (1870.2, 269.0)), 'horizontal': ((2140.2, -255.0), (2113.2, 433.0))}
LIM = {'cilindro Moro 70008': (520, 723), 'tensor G-6313 1 1/4 x 12': (641, 914)}
def rot(p, a):
    dy, dz = p[0] - PIV[0], p[1] - PIV[1]
    return (PIV[0] + dy * math.cos(a) - dz * math.sin(a), PIV[1] + dy * math.sin(a) + dz * math.cos(a))
def ang(d):  # giro que baja/sube la punta d mm (d>0 sube)
    a = 0.0
    for _ in range(30):
        f = rot(TIP, a)[0] - TIP[0] - d; fp = (rot(TIP, a + 1e-7)[0] - rot(TIP, a)[0]) / 1e-7; a -= f / fp
    return a
L = lambda F, M: math.hypot(M[0] - F[0], M[1] - F[1])
def brazo(F, M):  # brazo de palanca de la barra respecto del pivote (mm)
    u = ((M[0] - F[0]) / L(F, M), (M[1] - F[1]) / L(F, M)); r = (M[0] - PIV[0], M[1] - PIV[1])
    return abs(r[0] * u[1] - r[1] * u[0])
# --- sección de la testera (STEP TT-18 ala sup., TT-24/25 almas, TT-03 ala inf.) ---
def seccion(partes):  # (b, h, yc) rectángulos
    A = sum(b * h for b, h, y in partes); yc = sum(b * h * y for b, h, y in partes) / A
    I = sum(b * h ** 3 / 12 + b * h * (y - yc) ** 2 for b, h, y in partes)
    ymax = max(max(y + h / 2 - yc, yc - (y - h / 2)) for b, h, y in partes)
    return A, yc, I, I / ymax
tf, tw, hw, B, ti = 12.7, 4.76, 220.0, 180.0, 4.76
cerr = [(B, tf, hw + tf / 2), (tw, hw, hw / 2), (tw, hw, hw / 2), (B, ti, -ti / 2)]
abie = [(B, tf, hw + tf / 2), (tw, hw, hw / 2), (tw, hw, hw / 2)]
tubo = [(160, 4.8, 160 - 2.4), (4.8, 150.4, 80), (4.8, 150.4, 80), (160, 4.8, 2.4)]  # 160x160x4,8 de RISA V10 (esquinas vivas)
if __name__ == '__main__':
    for k in 'TP':
        g = pesos(k); ac = sum(v for kk, v in g.items() if 'hormig' not in kk and 'Demag' not in kk and 'Lentax' not in kk)
        print(k, {kk: round(v) for kk, v in sorted(g.items())}, 'acero propio', round(ac))
    for d in (65, -65):
        a = ang(d); print(f'punta {d:+} mm -> giro {math.degrees(a):.3f} grados')
        for nb, (F, M) in BAR.items():
            print(f'  {nb}: L0 {L(F, M):.1f}  L {L(F, rot(M, a)):.1f}  cambio {L(F, rot(M, a)) - L(F, M):+.1f}  brazo {brazo(F, M):.0f}')
    for nom, s in (('cajón cerrado (entre bloques)', cerr), ('cajón abierto (en los bloques)', abie), ('tubo 160x160x4,8 (RISA)', tubo)):
        A, yc, I, W = seccion(s); print(f'{nom}: A {A:.0f} mm2  {A*7.85e-3:.1f} kg/m  yc {yc:.1f}  I {I/1e4:.0f} cm4  W {W/1e3:.1f} cm3')


# --- números de la revisión con la V12 de Fede (RISA, ×ν tal cual) ---
def numeros():
    import csv, v10
    out = {}
    for v, k in (('T12', 'T'), ('P12', 'P')):
        R = v10.leer(v); lc = {x: i for i, x in R['lc'].items()}
        cc = sorted(R['cc'].items(), key=lambda kv: -kv[1]['uc'])
        out[k + '_ucmax'] = (cc[0][0], cc[0][1]['uc'], R['lc'][cc[0][1]['lc']])
        out[k + '_M16'] = R['cc']['M16']['uc']; out[k + '_test'] = max(R['cc'][m]['uc'] for m in ('M2', 'M4'))
        e = {x[1]: x for x in v10.esf(v, 'M16') if x[0] == lc['III-5a']}
        # momento de la viga transversal M16 en la punta de una cartela de 130 mm (lectura lineal del diagrama de RISA entre las secciones 4 y 5)
        Mz5, Vy5 = e[5][7], e[5][3]; out[k + '_M16_nodo'] = Mz5; out[k + '_M16_V'] = Vy5
        out[k + '_M16_cart'] = Mz5 + Vy5 * 0.130 * (1 if Mz5 < 0 else -1)
        out[k + '_M16_N'] = e[5][2]; out[k + '_M129_N'] = [x for x in v10.esf(v, 'M129') if x[0] == lc['III-5a']][0][2]
    D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resultados_v12_v20')
    for k, f in (('T', 'Tensores'), ('P', 'Piston')):
        A = list(csv.DictReader(open(f'{D}/carro_2_axial_regulacion_{f}.csv'), delimiter=';'))
        cols = [c for c in A[0] if c.endswith('_min')]
        mx = min(((float(r[c]), float(r['nu']), r['nombre'], c[:-4]) for r in A for c in cols if r[c]))
        out[k + '_reg'] = (-mx[0], -mx[0] / mx[1], mx[2], mx[3])
        mont = min(float(r[c]) for r in A for c in cols if r['nombre'].startswith('MONT') and r[c]); out[k + '_mont'] = -mont
        P = [r for r in csv.DictReader(open(f'{D}/carro_4_punta_{f}.csv'), delimiter=';') if r['nudo'] == 'N20']
        g = {r['nombre']: float(r['dY_mm']) for r in P}; out[k + '_punta'] = (g['III-5a'], g['III-5a'] / 1.2, g['S1'], g['MONT-2 pesos + incrustacion'])
        W = list(csv.DictReader(open(f'{D}/carro_5_ruedas_{f}.csv'), delimiter=';'))
        w = min(W, key=lambda r: float(r['Ry_kN'])); out[k + '_rmin'] = (w['nudo'], w['nombre'], float(w['Ry_kN']))
        out[k + '_rmax'] = max(float(r['Ry_kN']) for r in W)
    Aan = math.pi / 4 * (63.5 ** 2 - 38.1 ** 2); out['p_cil_bar'] = out['P_reg'][1] * 1e3 / Aan * 10; out['A_anular'] = Aan
    out['WLL_114'], out['WLL_1'] = 6.9 * 9.80665, 4.54 * 9.80665  # Green Pin G-6313, carga máxima de trabajo (t) a kN
    return out
