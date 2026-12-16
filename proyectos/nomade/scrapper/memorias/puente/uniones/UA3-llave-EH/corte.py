"""Fuerzas que cruzan el corte x = 0 del puente en cada reticulado (cordón inferior + riel), tal como las da RISA.
Fuerza que la mitad izquierda (x < 0) ejerce sobre el nudo del corte, por barra: extremo J de M639/M643 (z = +750) y
de M637/M641 (z = −750) (nudo.extremo: fuerza del extremo de la barra sobre el nudo, ejes globales x luz, y vertical, z lateral).
Se suman cordón y riel de un mismo reticulado, en una misma combinación y posición (equilibrio del corte, sin modelo)."""
import sys
from pathlib import Path
import numpy as np
LIB = Path(__file__).resolve().parents[2] / 'lib'
sys.path.insert(0, str(LIB))
import risa, nudo as ND, base as B

LADOS = {'+750': ('M639', 'M643'), '-750': ('M637', 'M641')}


def barra(d, m):
    i, j, s = d['M'][m]
    x, y, z, L = ND.ejes(d, m)
    return dict(m=m, set=s, e='J', dir=-x, ejes=(x, y, z), L=L)


def corte(d, lc, lado):
    out = {}
    for rol, m in zip(('cordon', 'riel'), LADOS[lado]):
        _, F, M = ND.extremo(d, lc, barra(d, m))
        out[rol] = F
    out['tot'] = out['cordon'] + out['riel']
    return out


def estatica():
    """[(pos, lc, caso, lado, F_tot, F_cordon, F_riel)] en todas las combinaciones de V19_Roz (LC 8–68, 97–132)."""
    R = []
    for p in risa.POS:
        d = risa.corrida(p, 'V19_Roz')
        for lc in d['LC']:
            cs = B.caso(lc)
            if cs is None:
                continue
            for lado in LADOS:
                c = corte(d, lc, lado)
                R.append((p, lc, cs, lado, c['tot'], c['cordon'], c['riel']))
    return R


def fatiga():
    """Serie de servicio (V19_V2, LC 8–17 ÷ 1,5) por lado: [(pos, lc, F_tot/1,5)]."""
    S = {l: [] for l in LADOS}
    for p in risa.POS:
        d = risa.corrida(p, 'V19_V2')
        for lc in range(8, 18):
            for lado in LADOS:
                S[lado].append((p, lc, corte(d, lc, lado)['tot'] / B.NU['I']))
    return S


if __name__ == '__main__':
    R = estatica()
    for k, nom in ((1, 'Fy'), (0, 'Fx'), (2, 'Fz')):
        r = max(R, key=lambda t: abs(t[4][k]))
        print(nom, 'max', r[0], r[1], r[2], r[3], np.round(r[4], 2), 'cord', np.round(r[5], 2), 'riel', np.round(r[6], 2))
    r = max(R, key=lambda t: np.hypot(t[4][0], t[4][1]) / B.NU[t[2]])
    print('R/nu max', r[:4], np.round(r[4], 2))
    r = max(R, key=lambda t: np.hypot(t[4][0], t[4][1]))
    print('R max', r[:4], np.round(r[4], 2))
    # control: suma de fuerzas sobre el nudo de corte = 0 (con la barra de la derecha)
    d = risa.corrida('CENTRADO', 'V19_Roz'); lc = 9
    b2 = dict(m='M640', set=d['M']['M640'][2], e='I', dir=ND.ejes(d, 'M640')[0], ejes=ND.ejes(d, 'M640')[:3], L=0)
    print('equilibrio N529', np.round(ND.extremo(d, lc, barra(d, 'M639'))[1] + ND.extremo(d, lc, b2)[1], 3))
