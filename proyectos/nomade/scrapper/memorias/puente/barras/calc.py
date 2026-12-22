"""Puente recuperador: barras a resistencia. AISC 360-22 (rige) e ISO 5049-1 §5.3 (control).

Esfuerzos: RISA-3D V23 (tensores y pistón), 7 posiciones del carro, contrapeso 35 kN, tal como salen del reporte (D-46, D-129).
Cada combinación, posición y variante por separado, sin envolventes (D-68). LC 8–17 caso I, 18–53 II, 54–68 III.

Capacidad AISC de los tubos: con el espesor de diseño 0,93·t (B4.2). El code check de RISA usa el espesor nominal y esquinas
vivas (φPnt = 370,4 kN en el 80×80 es A = 1871 mm²), así que se rehace la interacción H1/H3 con los mismos esfuerzos y con
la longitud del modelo entre nudos (K = 1). Riel HEB: se usan las capacidades del modelo (Fy 235: φPnt = 693 kN = 0,9·235·3277).
Diagonales en dos mitades: el cruce soldado las arriostra fuera del plano; U2 repite el uso con el largo completo.
Uso: PUENTE_V23=<carpeta> python3 calc.py -> datos.json"""
import csv, json, lzma, sys
from math import pi, sqrt
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'lib'))
import risa
import base as B

E, PHI, FY = 200e3, 0.90, B.FY_TUBO
E_RISA = 203.395e3                                                     # E del modelo [MPa]: deja Lc = L exacto en todas las barras
MITAD = {'1_Pratt C80': 1450, '1_Cruces C50': 1300, '1_Cruces Verticales C80': 1300}   # largo máximo de una media diagonal [mm]
IW = 11 * 120 ** 3 / 12 * 109 ** 2 / 2; JT = B.HEB120['Wt'] * 11       # HEB 120: alabeo [mm⁶] y torsión uniforme [mm⁴]


def scp(S, p):
    """σ = |N|/A + |My|/Sy + |Mz|/Sz;  τ = max(|Vy|/Avy, |Vz|/Avz) + |T|/Wt;  σcp = √(σ² + 3τ²) [MPa]."""
    N, Vy, Vz, T, My, Mz = (S[..., i] for i in range(6))
    sig = np.abs(N) * 1e3 / p['A'] + np.abs(My) * 1e6 / p['Sy'] + np.abs(Mz) * 1e6 / p['Sz']
    tau = np.maximum(np.abs(Vy) * 1e3 / p['Avy'], np.abs(Vz) * 1e3 / p['Avz']) + np.abs(T) * 1e6 / p['Wt']
    return np.sqrt(sig ** 2 + 3 * tau ** 2), sig, tau


def z_tubo(b, t, ro, ri):
    """Módulo plástico de un cuadrado hueco con esquinas de radio exterior ro e interior ri (0 = vivas) [mm³]."""
    def z(h, r):      # cuadrado macizo de lado h con esquinas redondeadas: Z = Σ A·|y|
        q = (1 - pi / 4) * r ** 2                                     # área que quita cada esquina
        yq = h / 2 - r * (1 - (5 / 6 - pi / 4) / (1 - pi / 4))        # su baricentro: a r·(5/6 − π/4)/(1 − π/4) del centro del arco
        yq = h / 2 - r + r * (5 / 6 - pi / 4) / (1 - pi / 4)
        return h ** 3 / 4 - 4 * q * yq
    return z(b, ro) - z(b - 2 * t, ri)


def capacidades(sh):
    """Tubo sh: capacidades de diseño con td = 0,93·t (radios 2t y t, S-046) y las nominales con esquinas vivas (las de RISA)."""
    b, tn = B.PERFIL[sh]
    s = B.SEC[sh]; t = s['t']
    Z = z_tubo(b, t, 2 * t, t)
    r = sqrt(s['I'] / s['A'])
    h = b - 3 * t                                                     # G4 y B4.1b: ancho plano
    An = b ** 2 - (b - 2 * tn) ** 2; In = (b ** 4 - (b - 2 * tn) ** 4) / 12
    c = dict(b=b, tn=tn, t=t, A=s['A'], r=r, Z=Z, S=s['Sy'], h=h, ht=h / t,
             lim_c=1.40 * sqrt(E / FY), lim_f=1.12 * sqrt(E / FY), lim_w=2.42 * sqrt(E / FY), lim_v=1.10 * sqrt(5 * E / FY),
             lim_t=2.45 * sqrt(E / FY),
             Pnt=PHI * FY * s['A'] / 1e3, Mn=PHI * FY * Z / 1e6, Vn=PHI * .6 * FY * 2 * h * t / 1e3,
             C=2 * (b - t) ** 2 * t - 4.5 * (4 - pi) * t ** 3, r_mod=sqrt(In / An), A_mod=An,
             Pnt_mod=PHI * FY * An / 1e3, Mn_mod=PHI * FY * z_tubo(b, tn, 0, 0) / 1e6)
    c['Tn'] = PHI * .6 * FY * c['C'] / 1e6
    c['Tn_mod'] = PHI * .6 * FY * (2 * (b - tn) ** 2 * tn - 4.5 * (4 - pi) * tn ** 3) / 1e6
    c['Vn_mod'] = PHI * .6 * FY * 2 * (b - 3 * tn) * tn / 1e3
    assert c['ht'] <= min(c['lim_c'], c['lim_f'], c['lim_w'], c['lim_v'], c['lim_t'])     # compacta: sin pandeo local
    return c


def Fn(lam):
    """AISC 360-22 E3: tensión nominal de pandeo flexional [MPa]."""
    if lam <= 0: return FY
    Fe = pi ** 2 * E / lam ** 2
    return .658 ** (FY / Fe) * FY if FY / Fe <= 2.25 else .877 * Fe


def lam_modelo(Pnc, Pnt):
    """Esbeltez Lc/r que usó RISA, despejada de φPnc/φPnt con E3."""
    q = min(Pnc / Pnt, 1.0)
    x = np.log(q) / np.log(.658)                                      # Fy/Fe
    if x > 2.25: x = .877 / q
    return float(pi * sqrt(E_RISA * x / FY)) if x > 1e-9 else 0.0


def cap_risa(pos):
    """{(lc, barra): (UC, UC corte, ec, φPnc, φPnt, φMny, φMnz)} del bloque de code check del reporte."""
    v = pos[pos.index('(') + 1:-1]; f = {'tensores': 'V23 Tensores', 'pistón': 'V23 Piston'}[v]
    import os
    ruta = Path(os.environ.get('PUENTE_V23', '/mnt/project-files/scrapper/datos-risa-V23')) / f"{pos.split(' (')[0]} - {f}.txt.xz"
    out = {}
    with lzma.open(ruta, 'rt', encoding='latin-1') as h:
        for l in h:
            if l.count(',') != 14: continue
            r = next(csv.reader([l], quotechar="'"))
            if not r[1].isdigit(): continue
            try:
                out[(int(r[1]), r[2])] = (float(r[4]), float(r[6]), r[14], *(float(x) for x in r[9:13]))
            except ValueError:
                pass
    return out


def h1(N, My, Mz, Pc, Mcy, Mcz, lim=.2):
    p = np.abs(N) / Pc; m = np.abs(My) / Mcy + np.abs(Mz) / Mcz
    return np.maximum(p, np.where(p >= lim, p + 8 / 9 * m, p / 2 + m)), p, m      # nunca menos que el axil solo (cap. E/D), como RISA


def h3(u, p, m, V, T, Vn, Tn):
    """H3.2: con Tr > 0,2·Tc rige H3-6; si no, H1."""
    kt = np.abs(T) / Tn; kv = V / Vn
    return np.where(kt > .2, p + m + (kv + kt) ** 2, u), kv, kt


def una(pos):
    d = risa.corrida(pos); cap = cap_risa(pos)
    res, iso, val, doble, alab = {}, {}, [], {}, {}
    ib = [(k, lc) for k, lc in enumerate(d['LC']) if B.caso(lc)]
    for m, (i, j, st) in d['M'].items():
        if st not in B.SHAPE or m not in d['S']: continue
        sh = B.SHAPE[st]; tubo = sh in B.PERFIL
        L = float(np.linalg.norm(np.array(d['N'][i]) - np.array(d['N'][j])))
        for k, lc in ib:
            f = d['S'][m][k]
            if np.isnan(f).any() or (lc, m) not in cap: continue
            uc, uv, ec, Pnc, Pnt, Mny, Mnz = cap[(lc, m)]
            N, Vy, Vz, T, My, Mz = f.T
            cs = B.caso(lc)
            base = dict(barra=m, pos=pos, lc=lc, caso=cs, uc=uc, ec_risa=ec, uv=uv)
            s, sg, ta = scp(f, B.SEC[sh]); e = int(s.argmax()); U = float(s[e] / B.SEC[sh]['Fy'])
            if U > iso.get(st, dict(U=-1))['U']:
                iso[st] = dict(base, U=U, est=e + 1, sig=float(sg[e]), tau=float(ta[e]), scp=float(s[e]), f=f[e].tolist(), n=B.NU[cs] / U)
            un, pn, mn = h1(N, My, Mz, np.where(N > 0, Pnc, Pnt), Mny, Mnz)            # con las capacidades del modelo
            if tubo:
                c = CAP[sh]; Lc = L; lr = Lc / c['r']
                if L > 100: assert abs(lam_modelo(Pnc, Pnt) * c['r_mod'] / L - 1) < 2e-3      # el modelo usa K = 1 y L entre nudos
                Pc = np.where(N > 0, PHI * Fn(lr) * c['A'] / 1e3, c['Pnt'])
                u, p, mm = h1(N, My, Mz, Pc, c['Mn'], c['Mn'])
                V = np.maximum(np.abs(Vy), np.abs(Vz))
                un, _, _ = h3(un, pn, mn, V, T, c['Vn_mod'], c['Tn_mod'])
                u, kv, kt = h3(u, p, mm, V, T, c['Vn'], c['Tn'])
                e = int(u.argmax()); ue = float(u[e])
                if L < MITAD.get(st, 0):
                    P2 = np.where(N > 0, PHI * Fn(2 * lr) * c['A'] / 1e3, c['Pnt'])
                    u2, p2, m2 = h1(N, My, Mz, P2, c['Mn'], c['Mn'])
                    u2, _, _ = h3(u2, p2, m2, V, T, c['Vn'], c['Tn'])
                    if u2.max() > doble.get(st, dict(U=-1))['U']:
                        q = int(u2.argmax()); doble[st] = dict(base, U=float(u2[q]), L=2 * L, N=float(N[q]), Pc=float(P2[q]))
                escala = max(1.0, uc / float(un.max())) if un.max() > 0 else 1.0     # máximo entre estaciones, si el modelo lo encontró mayor
                info = dict(base, est=e + 1, f=f[e].tolist(), Lc=Lc, lr=lr, Pc=float(Pc[e]), p=float(p[e]), m=float(mm[e]), kt=float(kt[e]),
                            kv=float(kv[e]), ec='H3-6' if kt[e] > .2 else ('H1-1a' if p[e] >= .2 else 'H1-1b'), u_est=ue, escala=escala,
                            U=ue * escala, Uv=float((kv + kt).max()))
            else:
                e = int(un.argmax())
                tv = np.maximum(np.abs(Vy) * 1e3 / B.HEB120['Avy'], np.abs(Vz) * 1e3 / B.HEB120['Avz']) + np.abs(T) * 1e6 / B.HEB120['Wt']
                ab = sqrt(E * IW / (E / 2.6 * JT)); sw = np.abs(T) * 1e6 * ab * np.tanh(L / 2 / ab) / IW * B.HEB120['b'] * 109 / 4
                q = int((sg + sw).argmax()); ua = float((sg + sw)[q] / (PHI * B.FY_F24))
                if ua > alab.get('U', -1): alab.update(base, U=ua, est=q + 1, sig=float(sg[q]), sw=float(sw[q]), T=float(abs(T[q])), a=ab, L=L)
                if np.abs(T).max() > alab.get('Tmax', -1):
                    q = int(np.abs(T).argmax()); alab.update(Tmax=float(abs(T[q])), swT=float(sw[q]), uT=float((sg + sw)[q] / (PHI * B.FY_F24)), bT=m, lcT=lc, posT=pos)
                alab['Mz'] = max(alab.get('Mz', 0), float(np.abs(Mz).max())); alab['Lmax'] = max(alab.get('Lmax', 0), L)
                N_ = N[e]; Pc = Pnc if N_ > 0 else Pnt
                info = dict(base, est=e + 1, f=f[e].tolist(), Pc=Pc, Mny=Mny, Mnz=Mnz, p=float(abs(N_) / Pc),
                            m=float(abs(My[e]) / Mny + abs(Mz[e]) / Mnz), ec=ec, u_est=float(un[e]), escala=max(1.0, uc / float(un[e])), U=max(uc, float(un[e])),
                            tau=float(tv.max()), Uv=max(uv, float(tv.max()) / (PHI * .6 * B.FY_F24)))
            val.append((uc, float(un.max())))
            r = res.setdefault(st, {})
            if info['U'] > r.get('U', dict(U=-1))['U']: r['U'] = info
            if info['Uv'] > r.get('Uv', dict(Uv=-1))['Uv']: r['Uv'] = info
            if uc > r.get('uc', dict(uc=-1))['uc']: r['uc'] = info
    return res, iso, val, rueda(d, pos), doble, alab


def rueda(d, pos):
    """Mayor reacción de una rueda del carro sobre el riel: axil de las barras rígidas carro–riel del modelo [kN, ×ν]."""
    ext = [d['N'][n] for i, j, s in d['M'].values() if s == '1_Larguero HEB120' for n in (i, j)]
    eje = {(round(q[1]), round(q[2])) for q in ext}; xm = max(abs(q[0]) for q in ext)
    riel = {n for n, q in d['N'].items() if (round(q[1]), round(q[2])) in eje and abs(q[0]) <= xm + 1}      # extremos y nudos intermedios
    ib = [(k, lc) for k, lc in enumerate(d['LC']) if B.caso(lc)]
    return max((dict(R=float(d['S'][m][k][e][0]), barra=m, nudo=n, lc=lc, caso=B.caso(lc), pos=pos, x=float(d['N'][n][0]))
                for m, (i, j, s) in d['M'].items() if s.startswith('RIGID') and m in d['S']
                for n, e in ((i, 0), (j, -1)) if n in riel for k, lc in ib), key=lambda r: r['R'], default=dict(R=-1.0))


CAP = {sh: capacidades(sh) for sh in B.PERFIL}


def main():
    # control de z_tubo y de las capacidades del modelo contra el reporte
    assert abs(CAP['80X80X6.35']['Pnt_mod'] - 370.401) < .01 and abs(CAP['80X80X6.35']['Mn_mod'] - 10.255) < .001
    assert abs(CAP['120X120X6.35']['Mn_mod'] - 24.385) < .001 and abs(CAP['50X50X4.75']['Mn_mod'] - 2.899) < .001
    from concurrent.futures import ProcessPoolExecutor
    res, iso, val, doble, alab = {}, {}, [], {}, {}; rd = dict(R=-1.0)
    with ProcessPoolExecutor(2) as ex:
        for r, i, v, w, d2, al in ex.map(una, risa.AMBAS):
            for st in d2:
                if d2[st]['U'] > doble.get(st, dict(U=-1))['U']: doble[st] = d2[st]
            T_ = ('Tmax', 'swT', 'uT', 'bT', 'lcT', 'posT'); viejo = dict(alab)
            if al['U'] > viejo.get('U', -1): alab.update({k: x for k, x in al.items() if k not in T_})
            if al['Tmax'] > viejo.get('Tmax', -1): alab.update({k: al[k] for k in T_})
            for k in ('Mz', 'Lmax'): alab[k] = max(al[k], viejo.get(k, 0))
            val += v; rd = max(rd, w, key=lambda x: x['R'])
            for st in r:
                R = res.setdefault(st, {})
                for k in r[st]:
                    if r[st][k][k] > R.get(k, {k: -1})[k]: R[k] = r[st][k]
                if i[st]['U'] > iso.get(st, dict(U=-1))['U']: iso[st] = i[st]
    v = np.array(val); g = v[:, 0] >= .10
    dif = v[g, 1] - v[g, 0]
    ctrl = dict(n=int(len(v)), dmin=float(dif.min()), dmax=float(dif.max()), p99=float(np.percentile(np.abs(dif), 99)))
    json.dump(dict(res=res, iso=iso, cap=CAP, ctrl=ctrl, rueda=rd, doble=doble, alabeo=alab), open(AQUI / 'datos.json', 'w'), indent=0, default=float)
    print('rueda:', rd); print('doble:', doble); print('alabeo:', alab)
    print('control interacción propia − UC RISA:', ctrl)
    for st, r in sorted(res.items(), key=lambda kv: -kv[1]['U']['U']):
        a = r['U']
        print(f"{B.NOMBRE[st][:26]:26s} U {a['U']:.3f} {a['ec']} {a['barra']} e{a['est']} LC{a['lc']} {a['pos'][-10:]} esc {a['escala']:.3f} uc {a['uc']:.3f} | V+T {r['Uv']['Uv']:.3f} | uc max {r['uc']['uc']:.3f} | ISO {iso[st]['U']:.3f} {iso[st]['barra']}")


if __name__ == '__main__':
    main()
