"""Larguero 80×80×6.35 entre el travesaño y el nudo del pivote (70 mm): corte horizontal en las caras ranuradas por EN1. AISC 360-22 G4, J2.4, J4.2, ap. 3.
El corte Vz es el de la sección 1 de M14 y M16 en la RISA V18 (esfuerzos_v18.json). Las caras de arriba y de abajo lo llevan como almas; en la mitad de su ancho
están ranuradas y el flujo de corte pasa por los filetes z6 de EN1. Se suma lo que esos filetes ya llevan del pivote en la misma combinación.
La suma de usos es conservadora: los picos no coinciden en el punto ni en la dirección. Uso: python3 corte_larguero.py"""
import re, numpy as np
import pivote as PV
from travesano import J, C, F, SEC, junto
B, P = C.B, PV.P; V_ = P.V
t = SEC['t']; b = SEC['b']
Qm = b * t * (b - t) / 2 + 2 * (b / 2 - t) * t * (b / 2 - t) / 2             # momento estático de media sección [mm3]
flujo = lambda Vz: abs(Vz) * 1e3 * Qm / SEC['I'] / 2                          # por cara, en la mitad del ancho [N/mm]


def correr():
    PV.fijar(*PV.ELEGIDA); top = {}; fat = {}
    for q in 'RA':
        for c, L in J[q + '_larguero'].items():
            g = re.match(r'(?:VU-)?(I+)', c)
            if not g: continue
            for m, R in (('M14', 'RPI'), ('M16', 'RPD')):
                s = L[m][0]; Vz = s[2]; k = flujo(Vz); r = P.pv(*PV.fuerza(f'{c} {q}', R), g.group(1))
                f0 = max(r['filetes z6 de EN1 a la cara del larguero, con el empuje lateral'], r['filetes z6 de EN1 a los tubos'])
                u = {'corte del tubo (G4)': abs(Vz) * 1e3 / (.9 * .6 * B.FY_TUBO * 2 * (b - 3 * t) * t),
                     'filetes z6 de EN1, corte más pivote': V_.filete(k, 6, g.group(1), Fy_base=B.FY_TUBO)['dcr'] + f0,
                     'pared junto a la ranura, fluencia, más pivote': k / (.6 * B.FY_TUBO * t) + r['pared de los tubos junto al filete'],
                     'pared junto a la ranura, rotura, más pivote': k / (.75 * .6 * B.FU_TUBO * t) + r['pared de los tubos junto al filete']}
                for n, x in u.items():
                    if x > top.get(n, (0,))[0]: top[n] = (round(float(x), 2), c, q, m, round(abs(Vz), 1))
                if c.startswith('I-'):
                    n = junto(s); a, w = SEC['A'], SEC['Sy']
                    fat.setdefault(('garganta de los filetes de EN1', 'F'), {}).setdefault((q, m), []).append([Vz / abs(Vz) * k / (.707 * 6) / 1.5])
                    fat.setdefault(('larguero, pie de la placa de refuerzo', 'D'), {}).setdefault((q, m), []).append(
                        [(-n[0] * 1e3 / a + i * n[4] * 1e6 / w + j * n[5] * 1e6 / w) / 1.5 for i in (1, -1) for j in (1, -1)])
    fu = {n: max(round(float(F.evaluar(np.array(v)[None], cat)['U']), 2) for v in d.values()) for (n, cat), d in fat.items()}
    return top, fu


if __name__ == '__main__':
    top, fu = correr()
    for n, x in top.items(): print(x, n)
    print('fatiga', fu)
