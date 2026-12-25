"""Barras del puente a fatiga: metal base de cada barra en 5 estaciones y 4 esquinas, categoría E (casos 4.1 y 7.1). -> fatiga.json"""
import json, sys
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'lib'))
import base as B, fatiga as F

PORTICO = {'M232', 'M633'}                                                # cruces verticales del pórtico central: 50×50 en el modelo, con nombre de grupo de 80×80


def main():
    out = {}
    for var in F.VARS:
        E = F.estados(var); d0 = E[0][2]; ix = [d0['LC'].index(l) for l in F.LCS]
        assert all([d['LC'].index(l) for l in F.LCS] == ix for _, _, d in E)
        for m, (i, j, s) in d0['M'].items():
            if s not in B.SHAPE or m not in d0['S']: continue
            sh = '50X50X4.75' if m in PORTICO else B.SHAPE[s]
            v = np.stack([F.esquinas(d['S'][m][ix], sh) for _, _, d in E if m in d['S']])      # estado, LC, estación, esquina
            v = v.reshape(v.shape[0], len(ix), -1)
            f6 = np.stack([d['S'][m][ix] for _, _, d in E if m in d['S']])
            r = F.evaluar(v, 'E', fmax=.66 * B.SEC[sh]['Fy'], dat=lambda i, j, k: f6[i, j, k // 4, [0, 4, 5]])
            r.update(sec=sh, barra=m, set=s, var=var, est=r['punto'] // 4 + 1, espejo=v.shape[0] == 14, comp=r['smax'] <= 0)
            if r['U'] > out.get(m, dict(U=-1))['U']: out[m] = r
    json.dump(out, open(AQUI / 'fatiga.json', 'w'), indent=0)
    return out


if __name__ == '__main__':
    o = main()
    for s in B.SHAPE:
        L = sorted((r for r in o.values() if r['set'] == s), key=lambda r: -r['U'])
        if not L: continue
        r = L[0]
        print(f"{B.NOMBRE[s][:26]:26s} n={len(L):3d} >1: {sum(x['U'] > 1 for x in L):2d} | U {r['U']:.2f} {r['barra']} e{r['est']} {r['var'][4:]} dS {r['dS']:.0f} dQ {r['dQ']:.0f} n {r['n']:.3g} FSR {r['FSR']:.0f} máx {r['smax']:.0f} mín {r['smin']:.0f} pico {max(x['pico'] for x in L):.2f}", "E' %.2f" % max(x['UEp'] for x in L) if 'UEp' in r else '', [f"{x['barra']}:{x['U']:.2f}" for x in L[1:4]])
