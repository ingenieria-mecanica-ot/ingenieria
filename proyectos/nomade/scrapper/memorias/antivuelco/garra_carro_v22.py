"""Garra antivuelco del carro bajo el ala superior del HEB 120 (HILOS §8). Aritmética de la memoria.
Cargas: RISA V22 (_cargas-v22/carro.json, vínculos de rueda M508-M511; heb.json.xz, esfuerzos del riel HEB), 14 corridas.
Todas las fuerzas de RISA ya traen ν (casos I-III) o ν_k (vuelco 69-93): se comparan contra Re = 235 MPa (ISO: σ/ν ≤ σa = Re/ν)."""
import json, lzma, math, os
H = os.path.dirname(os.path.abspath(__file__))
V = f'{H}/../_cargas-v22'
C = {p: {'carro': {b: {'xyz': [v['coord'][b]] * 2, 'E': v['E'][b]} for b in v['E']}} for p, v in json.load(open(f'{V}/carro.json')).items()}
HEB = json.load(lzma.open(f'{V}/heb.json.xz'))
grp = lambda lc: 'I' if lc <= 17 else 'II' if lc <= 53 or lc >= 97 else 'III' if lc <= 68 else 'VU'
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2, 'VU': 1.2}   # VU: solo para pasar a característico en el deslizamiento (T·ν casi constante)
Re = 235.0                                            # MPa, Fe 360 / F-24, e ≤ 16 mm (ISO 5049-1 tabla 5)
# HEB 120 de RISA (sin radios): A, I fuerte, I débil; fibras a 60 mm
A_H, W_S, W_W = 3277.0, 8.378e6 / 60, 3.17e6 / 60
# Geometría medida en el STEP 10.03 (7 dic): ala superior tf = 11, punta en x = 810, pie del radio (alma 6,5 + r 12) en x = 765,2
TF, X_TIP, X_ROOT = 11.0, 810.0, 765.25
# Garra (geometría esquemática, artefacto «Carro del redler» 26/11 actualizada): labio hasta x_in, juego lateral ±s
X_IN, S_LAT, X_LEG = 785.0, 3.9, 828.0                # s = (65 − 57,2)/2: juego de la pestaña de la DRS sobre la barra
DX_G = 260.0                                          # garra 260 mm por fuera de cada rueda (artefacto: |x| 1460–1560, rueda 1250)
SIDE = {'M508': ('M511',), 'M511': ('M508',), 'M509': ('M510',), 'M510': ('M509',)}

def tiro(c, b, lc):            # tracción en el vínculo de rueda [kN, positivo = tiro hacia arriba]
    e = c[b]['E'][lc]; return max(0.0, -min(e['I'][0], e['J'][0]))

def sx_heb(pos, x, z):
    """|σx| máxima en la punta del ala del HEB en la abscisa x (RISA), fibra peor: |N|/A + |Mz|/W_S + |My|/W_W.
    Momento en x reconstruido desde las dos estaciones vecinas con dM/ds = −V (memoria risa-v19-lectura)."""
    best = {}
    for b, v in HEB[pos].items():
        xi, xj = v['xyzI'][0], v['xyzJ'][0]
        if abs(v['xyzI'][2] - z) > 1 or not (min(xi, xj) - 1 <= x <= max(xi, xj) + 1): continue
        Lm = abs(xj - xi); s = abs(x - xi); st = [Lm * k / 4 for k in range(5)]
        for lc, F in v['F'].items():
            a = max(k for k in range(5) if st[k] <= s + 1e-6); bb = min(k for k in range(5) if st[k] >= s - 1e-6)
            Ma = F[a][5] - F[a][1] * (s - st[a]) / 1e3; Mb = F[bb][5] - F[bb][1] * (s - st[bb]) / 1e3   # kN·m; s en mm
            Mz = max(abs(Ma), abs(Mb))
            My = max(abs(F[a][4]) + abs(F[a][2]) * (s - st[a]) / 1e3, abs(F[bb][4]) + abs(F[bb][2]) * (st[bb] - s) / 1e3)
            N = max(abs(F[a][0]), abs(F[bb][0]))
            sx = N * 1e3 / A_H + Mz * 1e6 / W_S + My * 1e6 / W_W
            best[lc] = max(best.get(lc, 0), sx)
    return best

def chequeo(Lp, modo):
    """Lp: largo del patín [mm]; modo 'modelo' (tiro de cada vínculo) o '100' (una garra toma todo el lado)."""
    e_f = (X_IN + S_LAT + X_TIP) / 2 - X_ROOT          # brazo en el ala: centro de contacto con el carro corrido hacia afuera
    L_eff = Lp + 2 * e_f                               # reparto a 45° hasta el pie del radio (interpretación, a aprobar)
    peor = None
    for pos, v in C.items():
        c = v['carro']; xc = sum(c[b]['xyz'][0][0] for b in c) / 4
        for b in c:
            xw, z = c[b]['xyz'][0][0], c[b]['xyz'][0][2]
            xg = xw + math.copysign(DX_G, xw - xc)
            sxs = sx_heb(pos, xg, z)
            for lc in c[b]['E']:
                if 93 < int(lc) < 97: continue
                F = tiro(c, b, lc) + (tiro(c, SIDE[b][0], lc) if modo == '100' else 0)
                if F <= 0: continue
                sy = 6 * F * 1e3 * e_f / (L_eff * TF ** 2)
                sx = sxs.get(lc, 0)
                scp = math.sqrt(sx ** 2 + sy ** 2 + sx * sy)  # signos opuestos (peor caso): −σxσy = +|σx σy|
                r = dict(pos=pos, b=b, lc=int(lc), g=grp(int(lc)), F=F, sx=sx, sy=sy, scp=scp, u=scp / Re, xg=xg, e_f=e_f, L_eff=L_eff)
                if peor is None or r['u'] > peor['u']: peor = r
    return peor

# ---------------- Garra: patín de 150 mm y PL ½"; UNA garra toma el tiro de todo su lado (no hace falta igualar juegos)
LP, T_PL, X_ALMA = 150.0, 12.7, 828.7          # patín y espesor [mm]; cara exterior del alma de la testera (z 750 + 132/2 + 12,7)

def propuesta():
    r = chequeo(LP, '100')
    F, pos, b, lc = max((tiro(v['carro'], b, lc) + tiro(v['carro'], SIDE[b][0], lc), p, b, lc)
                        for p, v in C.items() for b in v['carro'] for lc in v['carro'][b]['E'] if not 93 < int(lc) < 97)
    xc = (X_IN + S_LAT + X_TIP) / 2                       # centro de contacto, carro corrido hacia afuera
    e_l = (X_ALMA + S_LAT) - xc; e_p = e_l + T_PL / 2     # brazos hasta la cara y el plano medio de la pierna
    return dict(ala=r, F=F, pos=pos, b=b, lc=lc, nu=NU[grp(int(lc))], xc=xc, e_l=e_l, e_p=e_p,
                labio=6 * F * 1e3 * e_l / (LP * T_PL ** 2), pierna=F * 1e3 / (LP * T_PL) + 6 * F * 1e3 * e_p / (LP * T_PL ** 2),
                patin_p=F * 1e3 / (LP * (X_TIP - X_IN - S_LAT)), luz_bulones=X_IN - S_LAT - 779.0, luz_punta=X_ALMA - S_LAT - X_TIP,
                servicio=max(tiro(v['carro'], b, lc) for v in C.values() for b in v['carro'] for lc in v['carro'][b]['E'] if int(lc) <= 68 or 94 <= int(lc)))

if __name__ == '__main__':
    p = propuesta(); print(p)
    assert p['ala']['u'] < 1 and p['luz_bulones'] > 0 and p['luz_punta'] > 0
