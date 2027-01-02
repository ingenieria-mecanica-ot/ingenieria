"""Control del bulon: compara fuerzas_<malla>.json con las respuestas conocidas y dibuja la figura. Uso: python leer.py <carpeta> <figura.png>"""
import json, math, sys
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
FI, MU, E, D, L = 179e3, .30, 200e3, 20., 25.4
kb = E * math.pi * D**2 / 4 / L                                                                   # cana lisa entre apoyos
km = .5774 * math.pi * E * D / (2 * math.log(5 * (.5774 * L + .5 * D) / (.5774 * L + 2.5 * D)))   # Shigley 8-22, cono de 30 grados, apoyo de 1.5 d
C = kb / (kb + km); P0 = FI / (1 - C)
F = lambda P, c: max(FI + c * P, P)
A = Path(sys.argv[1]); R = {h: json.load(open(A / f'fuerzas_{h}.json')) for h in '32' if (A / f'fuerzas_{h}.json').exists()}
print(f'Shigley: kb {kb/1e6:.3f} km {km/1e6:.3f} MN/mm C {C:.3f}, separa con P = {P0/1e3:.1f} kN'); ok = True
def c(nom, v, ref, tol):
    global ok
    b = abs(v - ref) <= tol; ok &= b; print(f'  {"CUMPLE" if b else "NO CUMPLE"} | {nom} | {v:.4g} | {ref:.4g}')
for h, r in R.items():
    print('malla', h); p = r['pre1']['r'][-1]; T, S = r['traccion'], r['corte']
    c('pretensado en la cabeza, N', p['C_APOYO.DZ'], FI, .01 * FI); c('junta = cabeza', p['S_JUNTA.DZ'] / p['C_APOYO.DZ'], 1, .01)
    PP = lambda q: FI * {1.: 0, 1.5: .25, 2.: .5, 2.5: .75, 3.: 1., 3.5: 1.375, 4.: 1.75}[round(q['t'], 3)]
    for q in T[1:]: c(f'equilibrio con P = {PP(q)/1e3:.1f} kN: cabeza - junta', q['C_APOYO.DZ'] - q['S_JUNTA.DZ'], PP(q), .01 * PP(q))
    c('separada: junta, N', T[-1]['S_JUNTA.DZ'], 0, .001 * FI); c('separada: bulon = P', T[-1]['C_APOYO.DZ'] / PP(T[-1]), 1, .01)
    CF = (T[1]['C_APOYO.DZ'] - T[0]['C_APOYO.DZ']) / PP(T[1]); print(f'  dato | C del FEA {CF:.3f}, Shigley {C:.3f}')
    q = S[-1]; mu = abs(q['S_JUNTA.DX']) / q['S_JUNTA.DZ']; c('deslizando: roce / normal en la junta', mu, MU, .02 * MU)
    for q in S: print(f"  dato | t {q['t']:.3f} corte total {abs(q['S_BORDE.DX'])/1e3:.1f} kN, junta {abs(q['S_JUNTA.DX'])/1e3:.1f}, cabeza {abs(q['C_APOYO.DX'])/1e3:.1f}, normal junta {q['S_JUNTA.DZ']/1e3:.1f}, bulon {q['C_APOYO.DZ']/1e3:.1f}")
if len(R) == 2:
    a, b = R['3'], R['2']
    for k, i, g in (('traccion', 2, 'C_APOYO.DZ'), ('traccion', 2, 'S_JUNTA.DZ'), ('corte', -1, 'S_JUNTA.DX')): c(f'gruesa / fina: {k} {g}', a[k][i][g] / b[k][i][g], 1, .02)
print('TODO CUMPLE' if ok else 'HAY FILAS QUE NO CUMPLEN')
f, x = plt.subplots(1, 2, figsize=(12, 4.8)); V, N = '#0a6836', '#d85a30'
r = R.get('2') or R['3']; X = [0, 44.75, 89.5, 134.25, 179, 246.125, 313.25]
xs = [i * 3.3 for i in range(96)]; x[0].plot(xs, [F(1e3 * i, C) / 1e3 for i in xs], color='#8a949e', lw=2, label=f'Bulón, Shigley (C = {C:.2f})'); x[0].plot(xs, xs, ':', color='#8a949e', lw=1.5, label='Bulón = carga (placas separadas)')
x[0].plot(X, [q['C_APOYO.DZ'] / 1e3 for q in r['traccion']], 'o', color=V, ms=8, label='Bulón, FEA'); x[0].plot(X, [q['S_JUNTA.DZ'] / 1e3 for q in r['traccion']], 's', color=N, ms=7, label='Apriete entre placas, FEA')
x[0].set(xlabel='Carga de tracción aplicada, kN', ylabel='Fuerza, kN', title='Tracción: el apriete baja hasta que las placas se separan', ylim=(0, 340))
d = [.30 * (q['t'] - 1) for q in r['corte']]; x[1].plot(d, [abs(q['S_JUNTA.DX']) / 1e3 for q in r['corte']], 'o-', color=V, label='Roce entre placas, FEA'); x[1].plot(d, [MU * q['S_JUNTA.DZ'] / 1e3 for q in r['corte']], '--', color='#8a949e', lw=2, label='0.30 × apriete entre placas')
x[1].set(xlabel='Desplazamiento impuesto entre placas, mm', ylabel='Fuerza, kN', title='Corte: la junta aguanta hasta 0.30 × apriete y desliza', ylim=(0, 65))
for k in x: k.grid(alpha=.25); k.legend(frameon=False); k.spines[['top', 'right']].set_visible(False)
f.tight_layout(); f.savefig(sys.argv[2], dpi=170)
