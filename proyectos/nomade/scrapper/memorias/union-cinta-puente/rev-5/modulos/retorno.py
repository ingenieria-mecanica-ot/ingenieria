# Soportes de retorno (bajo la UPN, |z| 455-555, 124 a lo largo) contra el asiento (±100 del eje del apoyo).
# Orden recomendado 14/12: 2-2-6(girado)-2-3-2-3 desde z -9086. Los soportes de retorno se pueden mover (Fede 14/12).
RET = {'6': [(2222, 2346), (5222, 5346)], '3': [(310, 434), (2560, 2684)], '2': [(310, 434), (1560, 1684)]}
LEN = {'6': 6010, '3': 3000, '2': 2000}
APOYOS = [-8319, -6269, -4219, -2169, -119, 119, 2169, 4219, 6269, 8319, 10369]
orden, flips, x, Z0 = '2262323', (0, 0, 1, 0, 0, 0, 0), 0, -9086
for m, f in zip(orden, flips):
    for a, b in RET[m]:
        lo, hi = (Z0 + x + LEN[m] - b, Z0 + x + LEN[m] - a) if f else (Z0 + x + a, Z0 + x + b)
        for za in APOYOS:
            if lo < za + 100 and hi > za - 100:
                print(f'apoyo {za}: soporte de retorno {lo}..{hi}; mover {min(za + 100 - lo, hi - (za - 100))} mm')
    x += LEN[m]
