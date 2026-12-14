"""Junta del larguero inferior (lengüeta EI + horquilla HI, 8 M20 10.9) — Rev. 6: todas las cuentas.
calc.py arma la memoria con estos resultados. Cláusulas leídas el 9 dic 2026 (esta sesión): ISO 5049-1:1994 §5.3 y t.6,
§6.1 y t.10, §6.3 y t.12–16, §7.1–7.3, t.18 (W12, W21, 442, 443, 343), t.21 y t.24; CIRSOC 301-2018 J.3.1–J.3.10,
J.4.1, J.4.3; IRAM-IAS U 500-503:2012 t.1; Shigley (ed. en español) ec. 5-21 y §8-12 (ec. 8-53 a 8-57)."""
import json, sys
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from cargas import extremos, secciones
from ejes import tubo

NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}
def caso(lc): return 'I' if lc <= 17 else 'II' if lc <= 53 else 'III'
LCS = range(8, 69)                                   # casos I–III (criterios Rev. 1)

# ---------------- datos (STEP, criterios Rev. 1, normas)
t_EI, t_HI, b = 12.7, 6.35, 230.0                    # STEP
dh, d = 22.0, 20.0
U_COL = np.array([-27.5, 27.5]); V_FIL = np.array([-84., -28., 28., 84.])   # STEP, desde el centroide
XC = 11.5                                            # desplazamiento del centroide desde x = 0 (STEP); signo no verificado
PTS = np.array([(u, v) for u in U_COL for v in V_FIL])
SR2 = (PTS ** 2).sum(); SU2 = (PTS[:, 0] ** 2).sum(); SV2 = (PTS[:, 1] ** 2).sum()
SA = {'I': 160, 'II': 180, 'III': 200}; TA = {'I': 93, 'II': 104, 'III': 116}         # ISO t.6, Fe 360
WT = {'I': 113, 'II': 127, 'III': 141}; WC = {'I': 130, 'II': 145, 'III': 163}       # ISO t.10 filete trac./comp.
WV = WT                                                                               # t.10 corte en todo cordón
VT = {'I': 1.4, 'II': 1.25, 'III': 1.1}; MU = 0.30; RP = 900.; AS = 245.; FPRE = 155.0  # ISO t.12–14; Fede 9 dic
PHI_T15 = {0.5: .43, 1: .42, 1.5: .40, 2: .38, 2.5: .36, 3: .33, 3.5: .32, 4: .30}
lg = 2 * t_HI + t_EI + 2 * 4.0                       # agarre con arandelas de 4 mm (STEP)
phi15 = float(np.interp(lg / d, list(PHI_T15), list(PHI_T15.values())))
NA = {c: 0.12 * RP * AS / (NU[c] * phi15) / 1e3 for c in NU}
FY, FU = 235., 340.                                  # IRAM-IAS U 500-503 t.1, F-24, e <= 16
# chapas (EI, o las dos HI juntas: mismo espesor total)
t = t_EI
Ag = b * t; An = (b - 4 * dh) * t
In_z = t * b**3 / 12 - sum(t * dh**3 / 12 + t * dh * v**2 for v in V_FIL)
Wn_z = In_z / (b / 2); Wn_y = (b - 4 * dh) * t**2 / 6
Wg_z = t * b**2 / 6; Wg_y = b * t**2 / 6
# soldaduras de las chapas en las ranuras del larguero (4 filetes por mitad, L = solape)
L_sol = 300.0                                        # STEP: ranura hasta z = ±379, extremo del tubo en ±79
a_fil = 5.0 / np.sqrt(2)                             # SUPUESTO S-J1: cateto 5 mm
h_par = 120.0 - 6.35                                 # brazo entre los filetes de la cara superior y la inferior (ejes de pared)
TUBO = tubo(120, 6.35)
# CIRSOC 301
PHI_S, DU, TB_TABLA, HF, NS = 1.0, 1.0, 178.0, 1.0, 2   # J.3.8 (agujero normal), D_u = 1 con T_b = 155 (lado seguro)
FNV, AB = 414.0, np.pi * d**2 / 4                    # J.3.2, rosca incluida
Lc_EI = 35 - dh / 2; Lc_HI = 32 - dh / 2; Lc_in = 55 - dh  # J.3.10
CUR = json.loads((AQUI.parents[1] / 'fatiga-barras/rev-8/curvas_iso5049_t20_t21.json').read_text())
# t.24, clase C, Fe 360, corte en soldaduras (digitalizada en esta sesión, pág. 39; SUPUESTO S-025, ±3 MPa)
T24 = (np.array([-1, -.5, -.3, 0, .2, .22, 1.]), np.array([57.8, 74.8, 81.0, 98.6, 111.6, 113., 113.]))


def sD(det, kap, smax):
    """t.21 clase C Fe 360 (K3/K4) digitalizada (S-025); fuera del tramo leído se toma el último valor (lado seguro)."""
    rama = 't' if smax > 0 else 'c'
    v = np.abs(np.array(CUR[f'C_{rama}_{det}'], float)); k = np.array(CUR['kappa'])
    ok = ~np.isnan(v)
    return float(np.interp(kap, k[ok], v[ok]))


def ciclo(serie):
    """Igual que fatiga de barras Rev. 9: sigma_max = la de mayor valor absoluto; kappa = extremo opuesto / sigma_max."""
    i = int(np.argmax(np.abs(serie))); smax = float(serie[i])
    so = float(serie.min() if smax > 0 else serie.max())
    return smax, so, so / smax if smax else 1.0, i


# ---------------- cargas
E = extremos()
SEC = secciones(['M407', 'M408', 'M409', 'M410'])
LAT = {'+750': dict(izq='M639', der='M640', tE='M407', tH='M408'),
       '-750': dict(izq='M637', der='M638', tE='M410', tH='M409')}


def esf(run, lc, lat):
    """Esfuerzos internos (N, Vy, Vz, T, My, Mz) en x = -63, 0, +63 (ejes locales = globales en estas barras)."""
    e = E[run]; L = LAT[lat]
    return {-63: e[(lc, L['izq'], 'I')], 0: e[(lc, L['der'], 'I')], 63: e[(lc, L['der'], 'J')], '0b': e[(lc, L['izq'], 'J')]}


def bulones(f, sgn):
    """Acción de la mitad x<0 sobre la x>0 llevada al centroide (x = sgn*XC). Devuelve corte por bulón [kN] (8,) y tracción (8,)."""
    N, Vy, Vz, T, My, Mz = f
    xc = sgn * XC / 1e3
    Fx, Fy, Fz = -N, Vy, Vz                          # N > 0 compresión
    Mx, My_, Mz_ = T, My + xc * Fz, Mz - xc * Fy
    u, v = PTS[:, 0], PTS[:, 1]
    vx = Fx / 8 - Mz_ * 1e3 * v / SR2
    vy = Fy / 8 + Mz_ * 1e3 * u / SR2
    V = np.hypot(vx, vy)
    Nb = abs(Fz) / 8 + abs(Mx) * 1e3 * np.abs(v) / SV2 + abs(My_) * 1e3 * np.abs(u) / SU2
    return V, Nb


T_PAQ = t_EI + 2 * t_HI                              # paquete apretado (juego cerrado, Rev. 5 §gap)


def props(tp, n, neta, fibra=None):
    """Sección de chapas verticales (alto b, espesor tp, n chapas). neta: descuenta 4 agujeros (una columna).
    fibra: si se da, la flexión lateral (My) la toma el paquete apretado EI + 2 HI (espesor T_PAQ) y la tensión se
    toma en esa fibra [mm desde el plano medio]; la axial y Mz siguen en las n chapas que las llevan (interpretación I-J1)."""
    bb = b - 4 * dh if neta else b
    A = bb * tp * n
    Iz = n * (tp * b**3 / 12 - (sum(tp * dh**3 / 12 + tp * dh * v**2 for v in V_FIL) if neta else 0))
    Wy = (bb * T_PAQ**3 / 12) / fibra if fibra else n * bb * tp**2 / 6
    return dict(A=A, Wz=Iz / (b / 2), Wy=Wy)


# secciones de las chapas: (fuerzas de RISA que se usan, propiedades). Ver la memoria, sección «Chapas».
SECC = {
    'EI bruta (x = $-$63)': ((-63,), props(t_EI, 1, False)),
    'EI neta, columna a $-$39': ((-63, 0), props(t_EI, 1, True)),
    'HI neta, columna a +16': ((0, 63), props(t_HI, 2, True)),
    'HI bruta (x = +63)': ((63,), props(t_HI, 2, False)),
}
SECC_COMP = {'EI neta, columna a $-$39, paquete': ((-63, 0), props(t_EI, 1, True, fibra=t_EI / 2)),
             'HI neta, columna a +16, paquete': ((0, 63), props(t_HI, 2, True, fibra=T_PAQ / 2))}
# PROPUESTA: suplemento de 1/2" soldado entre las dos HI desde la punta de la EI hasta la boca del larguero
SECC_PROP = {'HI bruta (x = +63) con suplemento': ((63,), props(t_HI, 2, False, fibra=T_PAQ / 2))}


def tens(f, P):
    """Tensión normal máxima (con signo de la axial), en la esquina más cargada, y corte medio x 1,5 [MPa]."""
    N, Vy, Vz, T, My, Mz = f
    s0 = -N * 1e3 / P['A']; sf = abs(Mz) * 1e6 / P['Wz'] + abs(My) * 1e6 / P['Wy']
    return s0 + (sf if s0 >= 0 else -sf), 1.5 * abs(Vy) * 1e3 / P['A'], (s0, abs(Mz) * 1e6 / P['Wz'], abs(My) * 1e6 / P['Wy'])


def esquinas(f, P):
    """Las 4 esquinas (signos de My y Mz) para la fatiga [MPa]."""
    N, Vy, Vz, T, My, Mz = f
    return [-N * 1e3 / P['A'] + sy * My * 1e6 / P['Wy'] + sz * Mz * 1e6 / P['Wz'] for sy in (1, -1) for sz in (1, -1)]


def filetes(f):
    """Filetes de una mitad (4 x L_sol): corte longitudinal por N y Mz (par entre cara superior e inferior), transversal por Vy, Vz."""
    N, Vy, Vz, T, My, Mz = f
    Aw = a_fil * L_sol
    tpar = abs(N) * 1e3 / (4 * Aw) + abs(Mz) * 1e6 / h_par / (2 * Aw)
    sper = np.hypot(Vy, Vz) * 1e3 / (4 * Aw)
    return tpar, sper


def resultados():
    R = dict(iso_desl=[], iso_na=[], iso_fil=[], iso_pared=[], cir_desl=[], cir_corte=[], cir_apl=[],
             cir_trac=[], cir_bloque=[], shig=[])
    fat = {}                                        # (run, lat, pieza) -> serie caso I / 1,5
    for run in E:
        for lat in LAT:
            for lc in LCS:
                c = caso(lc); nu = NU[c]; S = esf(run, lc, lat)
                tag = dict(run=run, lat=lat, lc=lc, caso=c)
                # ---- bulones (corte en x = 0; centroide a ±11,5)
                for sgn in (1, -1):
                    V, Nb = bulones(S[0], sgn)
                    i = int(np.argmax(V)); Vc, Nc = V[i] / nu, Nb[i] / nu     # carga del caso
                    Ta = (FPRE - Nc) * MU * 1 / VT[c]                          # §6.3.1, n = 1 por plano
                    R['iso_desl'].append(dict(tag, U=(Vc / 2) / Ta, T=Vc / 2, Ta=Ta, N=Nc, sgn=sgn, i=i))
                    R['iso_na'].append(dict(tag, U=Nb.max() / nu / NA[c], N=Nb.max() / nu, Na=NA[c]))
                    # CIRSOC (combinación tal cual)
                    ksc = max(0, 1 - Nb[i] / (DU * FPRE * 1))
                    Rstr = PHI_S * DU * MU * HF * FPRE * NS * ksc
                    R['cir_desl'].append(dict(tag, U=V[i] / Rstr, Vu=V[i], phiR=Rstr, ksc=ksc))
                    phiRv = 0.75 * FNV * AB * 2 / 1e3
                    R['cir_corte'].append(dict(tag, U=V.max() / phiRv, Vu=V.max(), phiR=phiRv))
                    Rn_EI = min(1.2 * min(Lc_EI, Lc_in) * t_EI * FU, 2.4 * d * t_EI * FU) / 1e3
                    Rn_HI = min(1.2 * min(Lc_HI, Lc_in) * t_HI * FU, 2.4 * d * t_HI * FU) / 1e3
                    R['cir_apl'].append(dict(tag, U=max(V.max() / (0.75 * Rn_EI), V.max() / 2 / (0.75 * Rn_HI)),
                                             Vu=V.max(), phiR_EI=0.75 * Rn_EI, phiR_HI=0.75 * Rn_HI))
                    # Shigley (cargas del caso): corte del bulón si deslizara (8-53, 5-21), aplastamiento (8-55)
                    R['shig'].append(dict(tag, n_corte=0.577 * RP * AB * 2 / 1e3 / (V.max() / nu),
                                          n_apl=FY / (V.max() / nu * 1e3 / (min(t_EI, 2 * t_HI) * d))))
                # ---- chapas
                for nom, (xs, P) in list(SECC.items()) + list(SECC_COMP.items()) + list(SECC_PROP.items()):
                    mejor = None
                    for x in xs:
                        sg, tau, partes = tens(S[x], P)
                        scp = np.sqrt(sg**2 + 3 * tau**2)
                        r = dict(tag, sec=nom, x=x, U=scp / nu / SA[c], s=sg / nu, tau=tau / nu, scp=scp / nu,
                                 partes=tuple(p / nu for p in partes))
                        if mejor is None or r['U'] > mejor['U']:
                            mejor = r
                    R.setdefault('iso_chapa', []).append(mejor)
                    if True:
                        neta = 'neta' in nom
                        phiPn = (0.75 * FU * min(P['A'], 0.85 * b * t_EI) if neta else 0.9 * FY * P['A']) / 1e3
                        fM = (0.75 * FU if neta else 0.9 * FY) / 1e6        # tensión de diseño x W, lado seguro (elástico)
                        Uc = max(max(0, -S[x][0]) / phiPn + abs(S[x][5]) / (fM * P['Wz']) + abs(S[x][4]) / (fM * P['Wy'])
                                 for x in xs)
                        R['cir_trac'].append(dict(tag, sec=nom, U=Uc, phiPn=phiPn))
                for x in (-63, 63):
                    tp, spp = filetes(S[x])
                    sb = spp * SA[c] / WT[c]
                    sw = np.sqrt(sb**2 + 2 * tp**2)
                    R['iso_fil'].append(dict(tag, x=x, U=sw / nu / SA[c], tpar=tp / nu, sper=spp / nu))
                    R['iso_pared'].append(dict(tag, x=x, U=abs(S[x][0]) * 1e3 / (4 * L_sol * 6.35) / nu / TA[c]))
                # bloque de corte (J.4.3): hacia el extremo de EI y de las HI
                Nu = max(0, -S[0][0])
                R['cir_bloque'].append(dict(tag, U=Nu / bloque()))
                # ---- fatiga: series caso I
                if c == 'I':
                    for tb, key in ((LAT[lat]['tE'], 'tubo EI (x = $-$379)'), (LAT[lat]['tH'], 'tubo HI (x = +379)')):
                        st = [SEC[run][(lc, tb, k)] for k in (4, 5)]          # estaciones a x = ±575,5 y ±63
                        for j in range(4):
                            v = [(-q[0] * 1e3 / TUBO['A'] + (1 if j < 2 else -1) * q[4] * 1e6 / TUBO['S']
                                  + (1 if j % 2 == 0 else -1) * q[5] * 1e6 / TUBO['S']) / 1.5 for q in st]
                            fat.setdefault((run, lat, key, j), []).append(max(v, key=abs))
                    for nom, (xs, P) in list(SECC.items()) + list(SECC_COMP.items()) + list(SECC_PROP.items()):
                        x = xs[-1] if 'HI' in nom else xs[0]
                        for j, v in enumerate(esquinas(S[x], P)):
                            fat.setdefault((run, lat, nom, j), []).append(v / 1.5)
                    for x, nom in ((-63, 'filetes EI'), (63, 'filetes HI')):
                        tp, _ = filetes(S[x])
                        fat.setdefault((run, lat, nom, 0), []).append(tp * (1 if S[x][0] < 0 else -1) / 1.5)
    F = []
    for (run, lat, pieza, j), serie in fat.items():
        smax, so, kap, i = ciclo(np.array(serie))
        if pieza.startswith('tubo'):
            det, sd = '443 (K4)', sD('K4', kap, smax)
        elif 'bruta' in pieza:
            det, sd = '442 (K4)', sD('K4', kap, smax)
        elif 'neta' in pieza:
            det, sd = 'W21 (W2; se usa K3, menor)', sD('K3', kap, smax)
        else:
            det, sd = 't.24, cordón', float(np.interp(kap, *T24))
        F.append(dict(run=run, lat=lat, pieza=pieza, esq=j, det=det, smax=smax, so=so, kappa=kap, sD=sd, U=abs(smax) / sd, lc=8 + i))
    return R, F


def bloque():
    """J.4.3, U_bs = 1: líneas de corte por las filas extremas hasta el extremo de la chapa, tracción entre ellas.
    EI (t 12,7, extremo a 35 de la columna) y 2 HI (2 x 6,35, extremo a 32). Devuelve el menor phi*Rn [kN]."""
    out = []
    for tt, e in ((t_EI, 35.0), (2 * t_HI, 32.0)):
        Lv = e + 55.0
        Agv = 2 * Lv * tt; Anv = 2 * (Lv - 1.5 * dh) * tt; Ant = (168 - 3 * dh) * tt
        Rn = min(0.6 * FU * Anv + FU * Ant, 0.6 * FY * Agv + FU * Ant)
        out.append(0.75 * Rn / 1e3)
    return min(out)


def peor(L):
    return max(L, key=lambda r: r['U'])


if __name__ == '__main__':
    R, F = resultados()
    for k, L in R.items():
        if k == 'shig':
            print(k, 'n_corte min', round(min(r['n_corte'] for r in L), 2), 'n_apl min', round(min(r['n_apl'] for r in L), 2)); continue
        if k == 'iso_chapa' or k == 'cir_trac':
            for sec in {r['sec'] for r in L}:
                p = peor([r for r in L if r['sec'] == sec]); print(k, sec, round(p['U'], 3), p['run'], p['lat'], p['lc'], p.get('x'), [round(float(q), 1) for q in p.get('partes', ())])
            continue
        p = peor(L); print(k, {q: (round(w, 3) if isinstance(w, float) else w) for q, w in p.items()})
    por = {}
    for p in F:
        if p['pieza'] not in por or p['U'] > por[p['pieza']]['U']:
            por[p['pieza']] = p
    for p in por.values():
        print('FAT', p['pieza'], p['run'], p['lat'], p['det'], 'smax', round(p['smax'], 1), 'k', round(p['kappa'], 2), 'sD', round(p['sD'], 1), 'U', round(p['U'], 2), 'LC', p['lc'])
    # control: x = 0 desde las dos barras
    d0 = max(np.abs(E[r][(lc, LAT[l]['der'], 'I')] - E[r][(lc, LAT[l]['izq'], 'J')]).max() for r in E for l in LAT for lc in LCS)
    print('control x=0 (M637J vs M638I):', d0, 'phi15', phi15, 'lg', lg, 'NA', NA, 'bloque', bloque(), 'tubo', TUBO)
