"""Larguero 80×80×6.35 entre el travesaño y el nudo del pivote (70 mm): corte horizontal en las caras ranuradas por EN1. AISC 360-22 G4, J2.4, J4.2, ap. 3.
El corte Vz es el de la sección 1 de M14 y M16 en la RISA V18 (con el argumento V27, dentro del puente). Las caras de arriba y de abajo lo llevan como almas; en la mitad de su ancho
están ranuradas y el flujo de corte pasa por los filetes z6 de EN1. Se suma lo que esos filetes ya llevan del pivote en la misma combinación.
Filetes: suma de usos. Pared: suma vectorial, con el mismo reparto del pivote que usan los filetes (pivotes.pv, ancho w). El larguero ya existe: límite 1.00 en H1; en lo demás 0.80.
En X = 680 la sección es la bruta: EN1 repone las dos ranuras. H1 sin pandeo (tramo de 70 mm); el pandeo de la barra va en el control de RISA. Uso: python3 corte_larguero.py"""
import re, numpy as np
import pivote as PV; QS = PV.QS
from travesano import J, C, F, SEC, junto
B, P = C.B, PV.P; V_ = P.V
t = SEC['t']; b = SEC['b']
g = np.arange(-40, 40, .1) + .05; yy, zz = np.meshgrid(g, g); dentro = lambda h, r: (np.hypot(np.maximum(abs(yy) - h + r, 0), np.maximum(abs(zz) - h + r, 0)) <= r)
mat = dentro(40, 12.7) & ~dentro(40 - t, 12.7 - t)                            # sección con radio exterior 12.7 (STEP)
Qm = (yy * mat)[yy > 0].sum() * .01; Zp = 2 * Qm                               # momento estático de media sección y módulo plástico [mm3]
W = 40 + 20 + 60 * np.tan(np.pi / 6)                                          # ancho de EN1 en la cara del larguero, el de pivotes.pv [mm]
flujo = lambda Vz: abs(Vz) * 1e3 * Qm / SEC['I'] / 2                          # por cara, en la mitad del ancho [N/mm]


def correr():
    PV.fijar(*PV.ELEGIDA); top = {}; fat = {}
    for q in QS:
        for c, L in J[q + '_larguero'].items():
            g = re.match(r'(?:VU-)?(I+)', c)
            if not g: continue
            for m, R in (('M14', 'RPI'), ('M16', 'RPD')):
                s = L[m][0]; Vz = s[2]; k = flujo(Vz); r = P.pv(*PV.fuerza(f'{c} {q}', R), g.group(1))
                f0 = max(r['filetes z6 de EN1 a la cara del larguero, con el empuje lateral'], r['filetes z6 de EN1 a los tubos'])
                X, Y, Z = np.abs(PV.fuerza(f'{c} {q}', R)) * 1e3; qp = np.hypot(k + X / (4 * W), np.hypot(Y * (1 + 60 / 80) / (2 * W), Z / (4 * W)))
                n = np.abs(junto(s)); pr = n[0] * 1e3 / (.9 * B.FY_TUBO * SEC['A']); mr = (n[4] + n[5]) * 1e6 / (.9 * B.FY_TUBO * Zp)
                u = {'larguero en el travesaño, N+M (H1-1)': pr + 8 / 9 * mr if pr >= .2 else pr / 2 + mr,
                     'corte del tubo, rotura neta en la ranura (J4-4)': abs(Vz) * 1e3 / (.75 * .6 * B.FU_TUBO * 2 * (b - 3 * t - 12.7) * t),
                     'corte del tubo (G4)': abs(Vz) * 1e3 / (.9 * .6 * B.FY_TUBO * 2 * (b - 3 * t) * t),
                     'filetes z6 de EN1, corte más pivote': V_.filete(k, 6, g.group(1), Fy_base=B.FY_TUBO)['dcr'] + f0,
                     'pared junto a la ranura, fluencia, más pivote': qp / (.6 * B.FY_TUBO * t),
                     'pared junto a la ranura, rotura, más pivote': qp / (.75 * .6 * B.FU_TUBO * t)}
                for n, x in u.items():
                    if x > top.get(n, (0,))[0]: top[n] = (round(float(x), 2), c, q, m, round(abs(Vz), 1))
                if c.startswith('I-'):
                    n = junto(s); a, w = SEC['A'], SEC['Sy']
                    fat.setdefault(('garganta de los filetes de EN1', 'F'), {}).setdefault((q, m), []).append([Vz / abs(Vz) * k / (.707 * 6) / 1.5])
                    fat.setdefault(('larguero, junto a EN1 y a la placa (caso 7.1, a = 229)', 'E'), {}).setdefault((q, m), []).append(
                        [(-n[0] * 1e3 / a + i * n[4] * 1e6 / w + j * n[5] * 1e6 / w) / 1.5 for i in (1, -1) for j in (1, -1)])
    fu = {n: max(round(float(F.evaluar(np.array(v)[None], cat)['U']), 2) for v in d.values()) for (n, cat), d in fat.items()}
    return top, fu


if __name__ == '__main__':
    top, fu = correr()
    for n, x in top.items(): print(x, n)
    print('fatiga', fu); assert max(x[0] for n, x in top.items() if 'H1' not in n) <= .8 and top['larguero en el travesaño, N+M (H1-1)'][0] <= 1 and max(fu.values()) <= .8
