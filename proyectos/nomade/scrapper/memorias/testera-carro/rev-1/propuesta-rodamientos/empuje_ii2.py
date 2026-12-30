# empuje lateral de la rueda. empujes(): traslación, caso II (LC 42-45 y 121-124): separa la oblicuidad del par de giro.
# El par X de la oblicuidad (BLC 21) ya equilibra al par lateral de la misma carga: sumarlo al giro (C-5) la cuenta dos veces.
import json
PAR = {42: 44, 44: 42, 43: 45, 45: 43}                               # misma combinación con la oblicuidad invertida
OTRA = {'M508': 'M509', 'M509': 'M508', 'M510': 'M511', 'M511': 'M510'}      # la otra rueda del mismo eje
def empujes(E, lc, m):                                               # kN sin nu: (hoy, sin doble cuenta, sin doble cuenta y el eje entero en una pestaña)
    b = PAR[lc % 79] + (79 if lc > 100 else 0); f = lambda r, l: E[r][str(l)]['I']
    fx = f('M509', lc)[1] + f('M510', lc)[1]; ob = (f('M509', lc)[1] - f('M509', b)[1]) / 2; r = .03 * (f('M509', lc)[0] + f('M510', lc)[0])
    hg = lambda x: (abs(x) + r) * 1.5 / 2.5; z = f(m, lc)[2]
    return tuple(q / 1.33 for q in (abs(z) + hg(fx), abs(z) + hg(fx - ob), abs(z + f(OTRA[m], lc)[2]) + hg(fx - ob)))
def lateral(E, lc, m, nu, mu=0.):                                     # kN sin nu, cualquier combinación: lo propio de la rueda, o todo el eje menos lo que la otra rueda retiene por rozamiento
    f = lambda r, l: E[r][str(l)]['I']; z, o = f(m, lc)[2], f(OTRA[m], lc); hg = 0.
    tr = lc in (14, 15, 42, 43, 44, 45, 121, 122, 123, 124)            # traslación: además del giro, la resistencia a rodar de las ruedas sin motor
    ob = (f('M509', lc)[1] - f('M509', PAR[lc % 79] + (79 if lc > 100 else 0))[1]) / 2 if tr and lc > 40 else 0.
    hg = (abs(f('M509', lc)[1] + f('M510', lc)[1] - ob) + (.03 * (f('M509', lc)[0] + f('M510', lc)[0]) if tr else 0.)) * 1.5 / 2.5      # giro: las ruedas sin motor no retienen a lo largo, también con el carro frenado
    return (max(abs(z), abs(z + o[2]) - mu * max(o[0], 0.)) + hg) / nu
if __name__ == '__main__':
    d = json.load(open('/mnt/project-files/scrapper/carro/testera-nueva/carro-v28.json'))
    for t, ms in (('con motor', ('M508', 'M511')), ('sin motor', ('M509', 'M510'))):
        q = [empujes(v['E'], l, m) for v in d.values() for l in (42, 43, 44, 45, 121, 122, 123, 124) for m in ms]
        print('rueda', t, [round(max(x[i] for x in q), 2) for i in range(3)])
