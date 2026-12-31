"""AR3 · Travesaño entre los pivotes del redler. Cálculo paso a paso con RISA V28 -> resultados.json. Cada DCR se coteja con ../../pivote-v18/travesano.py y corte_larguero.py. Uso: python3 calc.py"""
import json, math, re, sys
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent; P18 = AQUI.parents[1] / 'pivote-v18'; sys.argv = ['calc.py', 'V28']; sys.path.insert(0, str(P18))
import travesano as T, corte_larguero as K
J, C, F = T.J, T.C, T.F; QS = T.QS; Fy, Fu, FEXX = 220., 310., 482.                    # tubos TE-20 (D-119); electrodo E70
L8, L5 = T.SEC, C.B.SEC['50X50X4.75']; t8, t5 = L8['t'], L5['t']; BR, LR, TR = T.BR, T.LR, T.TR; G = T.GARG; tw = .707 * 5
A = dict(posiciones=J['posiciones'], n=1.2e6, L8=L8, L5=L5)
caso = lambda c: (re.match(r'(?:VU-)?(I+)', c) or [0, ''])[1]
TP = [(q, c, e, np.array(v, float)) for q in QS for c, m, e, *v in J[q] if m == 'TP1' and caso(c)]
LA = [(q, c, m, L[m]) for q in QS for c, L in J[q + '_larguero'].items() if caso(c) for m in ('M14', 'M16')]
gmax = lambda S, f: max(((f(*s), s) for s in S), key=lambda x: x[0]['u'])
def larg(q, c, e):                                       # compresión en el larguero junto al travesaño [MPa]
    S = J[q + '_larguero'][c]['M14' if e == 'I' else 'M16']; return max([C.fcomp(s, L8) for s in S] + [C.fcomp(T.junto(S[0]), L8)])
def mom(q, c, e, v, a):                                  # momentos a la distancia a [mm] del eje del larguero, con el signo del extremo
    s = 1 if e == 'I' else -1; return abs(v[4] * 1e6 + s * v[2] * 1e3 * a), abs(v[5] * 1e6 - s * v[1] * 1e3 * a)
sig = lambda S, d: {'comb': f'{S[1]} {S[0]}', 'e': S[2], **{k: (float(x) if not isinstance(x, (str, list)) else x) for k, x in d.items()}}
# 1 filete del tubo a la placa: AISC K5
le = 2 * 50 + 2 * 25; Sip = tw / 3 * 50 ** 2 + tw * 25 * 50; Sop = tw * 50 * 50 + tw / 3 * 50 ** 2 - tw / 3 * 25 ** 3 / 50; k5 = .75 * .6 * FEXX
def filete(q, c, e, v):
    P = v[0] * 1e3; Mi, Mo = mom(q, c, e, v, 40); u = [P / (k5 * tw * le), Mi / (k5 * Sip), Mo / (k5 * Sop)]
    return dict(u=sum(u), u1=u[0], u2=u[1], u3=u[2], P=P / 1e3, Mi=Mi / 1e3, Mo=Mo / 1e3, V=math.hypot(v[1], v[2]))
r, S = gmax(TP, filete); A['fil'] = sig(S, r) | dict(tw=tw, le=le, Sip=Sip, Sop=Sop, Rn=k5 * tw * le / 1e3, Mci=k5 * Sip / 1e3, Mco=k5 * Sop / 1e3)
A['fil']['base'] = r['u'] * k5 * tw / (.9 * Fy * t5)     # pared del tubo a fuerza normal, con el mismo flujo que el filete
# 2 placa y su filete
Lp = 2 * (BR + LR); Sx = LR ** 2 / 3 + BR * LR; Sy = BR ** 2 / 3 + BR * LR
def flujo(q, c, e, v):
    P = v[0] * 1e3; V = 1e3 * math.hypot(v[1], v[2]); Mi, Mo = (m + V * TR for m in mom(q, c, e, v, 40)); qn = P / Lp + Mi / Sx + Mo / Sy; qr = math.hypot(qn, V / Lp)
    return dict(u=qr, q=qr, q1=P / Lp, q2=Mi / Sx, q3=Mo / Sy, qv=V / Lp, P=P / 1e3, Mi=Mi / 1e3, Mo=Mo / 1e3)
r, S = gmax(TP, flujo); q_ = r['q']; m = q_ * (LR - 50) / 2; mp = .9 * 235 * TR ** 2 / 4
A['pla'] = sig(S, r) | dict(L=Lp, Sx=Sx, Sy=Sy, m=m, mp=mp, uf=m / mp, Rf=.75 * .6 * FEXX * G, uw=q_ / (.75 * .6 * FEXX * G), Rb=min(.6 * Fy, .75 * .6 * Fu) * t8, ub=q_ / (min(.6 * Fy, .75 * .6 * Fu) * t8), g=G)
# 3 cara del larguero, líneas de fluencia
b, e_ = BR / 80, LR / 80
def pared(q, c, e, v, b=b):
    P = v[0] * 1e3; V = 1e3 * math.hypot(v[1], v[2]); Mi, Mo = (m + V * TR for m in mom(q, c, e, v, 40)); f = larg(q, c, e); Q = max(.4, min(1, 1.3 - .4 * min(f / Fy, 1) / b)); k = Fy * t8 ** 2 * Q; s = math.sqrt(1 - b)
    Pn = k * (2 * e_ / (1 - b) + 4 / s); Mn = k * LR * (1 / (2 * e_) + 2 / s + e_ / (1 - b)); Mo_ = k * (.5 * LR * (1 + b) / (1 - b) + math.sqrt(2 * 80 * BR * (1 + b) / (1 - b)))
    return dict(u=P / Pn + Mi / Mn + Mo / Mo_, u1=P / Pn, u2=Mi / Mn, u3=Mo / Mo_, P=P / 1e3, Mi=Mi / 1e3, Mo=Mo / 1e3, f=f, Q=Q, Pn=Pn / 1e3, Mn=Mn / 1e3, Mon=Mo_ / 1e3)
r, S = gmax(TP, pared); A['par'] = sig(S, r) | dict(b=b, e_=e_)
# 4 travesaño como barra: E3 y H1-1b/a
Ag, Sm, I = L5['A'], L5['Sy'], L5['I']; rg = math.sqrt(I / Ag); Lc = 1225.; Fe = math.pi ** 2 * 2e5 / (Lc / rg) ** 2; Fcr = .658 ** (Fy / Fe) * Fy; Pc = .9 * Fcr * Ag; Mc = .9 * Fy * Sm
def barra(q, c, e, v):
    pr = v[0] * 1e3 / Pc; mr = (abs(v[4]) + abs(v[5])) * 1e6 / Mc; return dict(u=pr + 8 / 9 * mr if pr >= .2 else pr / 2 + mr, pr=pr, mr=mr, N=v[0], My=abs(v[4]), Mz=abs(v[5]))
r, S = gmax(TP, barra); A['bar'] = sig(S, r) | dict(r=rg, L=Lc, esb=Lc / rg, Fe=Fe, Fcr=Fcr, Pc=Pc / 1e3, Mc=Mc / 1e6, A=Ag, S=Sm, I=I, ext={x[2]: x[3].tolist() for x in TP if x[:2] == S[:2]})
# 5 larguero entre el pivote y el travesaño
# La ranura de EN1 (13.7) cruza esta sección: se descuentan las dos tiras, sin contar a EN1 (I-AR3-03)
Zp, Qm = K.Zp, K.Qm; At = 13.7 * t8; rt = 40 - t8 / 2
An, Zv, Zh = L8['A'] - 2 * At, Zp - 2 * At * rt, Zp - 2 * t8 * 13.7 ** 2 / 4
Sv = (L8['I'] - 2 * At * rt ** 2) / 40; Sh = (L8['I'] - 2 * t8 * 13.7 ** 3 / 12) / 40
NC, MV, MH = .9 * Fy * An, .9 * Fy * Zv, .9 * Fy * Zh
def h1(n):
    pr = abs(n[0]) * 1e3 / NC; mr = abs(n[4]) * 1e6 / MH + abs(n[5]) * 1e6 / MV; return pr + 8 / 9 * mr if pr >= .2 else pr / 2 + mr
def fnet(n): return 1e3 * abs(n[0]) / An + 1e6 * (abs(n[4]) / Sh + abs(n[5]) / Sv)
def seccion(q, c, m, L):
    n = np.abs(T.junto(L[0])); pr = n[0] * 1e3 / NC; mr = n[4] * 1e6 / MH + n[5] * 1e6 / MV; return dict(u=pr + 8 / 9 * mr if pr >= .2 else pr / 2 + mr, pr=pr, mr=mr, s0=L[0], s1=L[1], j=[float(x) for x in T.junto(L[0])])
top_ = K.correr()[0]
r, S = gmax(LA, seccion); A['lar'] = sig(S, r) | dict(Zv=Zv, Zh=Zh, A=An, Sv=Sv, Sh=Sh, I=L8['I'], Q=Qm, Nc=NC / 1e3, Mv=MV / 1e6, Mh=MH / 1e6, fel=float(fnet(T.junto(S[3][0]))), upiv=float(max(h1(L[0]) for *_, L in LA)), ubr=float(top_['larguero en el travesaño, N+M (H1-1)'][0]))
h = 80 - 3 * t8
def corte(q, c, m, L):
    V = abs(L[0][2]); return dict(u=V * 1e3 / (.75 * .6 * Fu * 2 * (h - 13.7) * t8), V=V, s0=L[0], s1=L[1], ub=V * 1e3 / (.9 * .6 * Fy * 2 * h * t8))
r, S = gmax(LA, corte); fv = r['V'] * 1e3 * Qm / L8['I'] / 2
A['cor'] = sig(S, r) | dict(h=h, Rg=.9 * .6 * Fy * 2 * h * t8 / 1e3, Rn=.75 * .6 * Fu * 2 * (h - 13.7) * t8 / 1e3, fv=fv, tau=fv / t8, sn=r['s0'][0] * 1e3 / An, sm=abs(T.junto(r['s0'])[5]) * 1e6 / Sv)
top, fat = K.correr(); A['ran'] = {k: list(map(lambda x: x if isinstance(x, str) else float(x), v)) for k, v in top.items() if 'EN1' in k or 'ranura' in k and 'pivote' in k}
# detalle del filete de EN1 y de la pared con el pivote, en su combinación
import pivote as PV
PV.fijar(*PV.ELEGIDA)
for kk, n in (('fen', 'filetes z6 de EN1, corte más pivote'), ('pfl', 'pared junto a la ranura, fluencia, más pivote')):
    u, c, q, m, V = top[n]; R = 'RPI' if m == 'M14' else 'RPD'; X, Y, Z = (abs(x) for x in PV.fuerza(f'{c} {q}', R)); k = K.flujo(J[q + '_larguero'][c][m][0][2]); W = K.W
    qx, qy, qz = X * 1e3 / (4 * W), Y * 1e3 * (1 + 60 / 80) / (2 * W), Z * 1e3 / (4 * W); A[kk] = dict(u=float(u), comb=f'{c} {q}', e=m, V=float(V), X=X, Y=Y, Z=Z, k=float(k), W=float(W), qx=qx, qy=qy, qz=qz, qp=math.hypot(k + qx, qy, qz))
A['pfl'] |= dict(Rf=.6 * Fy * t8, Rr=.75 * .6 * Fu * t8); assert abs(A['pfl']['qp'] / A['pfl']['Rf'] - A['pfl']['u']) < .01
A['fen'] |= dict(uk=A['fen']['k'] / (.75 * .6 * FEXX * .707 * 6)); A['fen']['up'] = A['fen']['u'] - A['fen']['uk']
# 6 fatiga: caso I / 1.5, dentro de una posición
FT = {'F': lambda n: max(690 * (1.5 / n) ** (1 / 6), 55), 'E': lambda n: 6900 * (1.1 / n) ** (1 / 3), 'C': lambda n: 6900 * (4.4 / n) ** (1 / 3)}
def esq(N, Ma, Mb, ar, Sa, Sb): return [(-N / ar + i * Ma / Sa + j * Mb / Sb) for i in (1, -1) for j in (1, -1)]
D, EN = {}, {}
for q, c, e, v in TP:
    if caso(c) != 'I' or c.startswith('VU'): continue
    N, a_, b_ = v[0] * 1e3, v[4] * 1e6, v[5] * 1e6; S5 = 50 ** 2 / 3 + 50 * 50
    for n, cat, x in (('Garganta del filete del tubo', 'F', [s / tw for s in esq(N, a_, b_, 200, S5, S5)]), ('Tubo, pie del filete', 'E', esq(N, a_, b_, Ag, Sm, L5['Sz'])),
                      ('Placa, pie del filete del tubo', 'C', [s * 12.5 / (TR ** 2 / 6) for s in esq(N, a_, b_, Lp, Sx, Sy)]), ('Garganta del filete de la placa', 'F', [s / G for s in esq(N, a_, b_, Lp, Sx, Sy)])): D.setdefault((n, cat), {}).setdefault((q, e), []).append((c, [s / 1.5 for s in x]))
for q, c, m, L in LA:
    if caso(c) != 'I' or c.startswith('VU'): continue
    s = T.junto(L[0]); D.setdefault(('Larguero, junto a la placa', 'E'), {}).setdefault((q, m), []).append((c, [s_ / 1.5 for s_ in esq(s[0] * 1e3, s[4] * 1e6, s[5] * 1e6, An, Sh, Sv)]))
    X, Y, Z = (abs(x) for x in PV.fuerza(f'{c} {q}', 'RPI' if m == 'M14' else 'RPD'))
    EN.setdefault((q, m), []).append((c, [x / 1.5 / (.707 * 6) for x in (K.flujo(L[0][2]) + X * 1e3 / (4 * K.W), Y * 1e3 * 1.75 / (2 * K.W), Z * 1e3 / (4 * K.W))]))
A['fat'] = []
for (n, cat), d in D.items():
    best = max(((max(x[1][k] for x in s) - min(x[1][k] for x in s), qe, k, max(s, key=lambda x: x[1][k]), min(s, key=lambda x: x[1][k])) for qe, s in d.items() for k in range(len(s[0][1]))), key=lambda x: x[0])
    fr = FT[cat](A['n']); A['fat'].append(dict(n=n, cat=cat, Sr=best[0], pos=best[1][0], e=best[1][1], mx=best[3][1][best[2]], cmx=best[3][0], mn=best[4][1][best[2]], cmn=best[4][0], F=fr, u=best[0] / fr))
# filetes de EN1: corte del larguero y fuerza del pivote en la misma combinación; rango vectorial dentro de una posición
b_ = max(((math.dist(x[1], y[1]), qe, x[0], y[0]) for qe, s in EN.items() for x in s for y in s), key=lambda z: z[0])
A['fat'].append(dict(n='Garganta de los filetes de EN1', cat='F', Sr=b_[0], pos=b_[1][0], e=b_[1][1], mx=max(math.hypot(*x[1]) for x in EN[b_[1]]), mn=None, cmx=b_[2], cmn=b_[3], F=FT['F'](A['n']), u=b_[0] / FT['F'](A['n'])))
# tensión máxima del caso I sin ν contra 0.66 Fy (ap. 3, 3.1)
I1 = [x for x in TP if caso(x[1]) == 'I' and not x[1].startswith('VU')]; pm = max(I1, key=lambda x: flujo(*x)['q']); lm = max((x for x in LA if caso(x[1]) == 'I' and not x[1].startswith('VU')), key=lambda x: fnet(T.junto(x[3][0]))); tm = max(I1, key=lambda x: C.fcomp(x[3], L5))
A['pico'] = {'pla': [flujo(*pm)['q'] / 1.5 * 12.5 * 6 / TR ** 2, 235], 'lar': [float(max(fnet(T.junto(lm[3][0])), max(fnet(x[3][0]) for x in LA if caso(x[1]) == 'I' and not x[1].startswith('VU')))) / 1.5, 220], 'tub': [float(C.fcomp(tm[3], L5)) / 1.5, 220], 'cp': f'{pm[1]} {pm[0]}', 'ep': pm[2]}
_l0 = larg; _g = {(q, c): max(fnet(T.junto(LL[k_][0])) for k_ in LL) for q in QS for c, LL in J[q + '_larguero'].items()}
larg = lambda q, c, e: min(Fy, _g[(q, c)]); A['parn'] = float(max(pared(*x)['u'] for x in TP)); larg = _l0
A['par546'] = float(max(pared(*x, b=54.6 / 80)['u'] for x in TP))
A['rN'] = [min(v[0] for *_, v in TP), max(v[0] for *_, v in TP)]
if __name__ == '__main__':
    tt, ff = T.correr(5.); ok = lambda a, b, tol=.008: (print('  ', round(a, 3), b) if abs(a - b) > tol else None, abs(a - b) <= tol)[1]
    for n, a, b_ in (('filete', A['fil']['u'], tt['filete perimetral'][0]), ('pared', A['par']['u'], tt['pared del larguero con placa'][0]), ('placa', A['pla']['uf'], tt['placa de refuerzo'][0]), ('filete placa', A['pla']['uw'], tt['filete placa-larguero'][0]),
                     ('H1 bruta', max(p + 8 / 9 * k if p >= .2 else p / 2 + k for p, k in ((j[0] * 1e3 / (.9 * Fy * L8['A']), (j[4] + j[5]) * 1e6 / (.9 * Fy * Zp)) for j in (np.abs(T.junto(L[0])) for *_, L in LA))), top['larguero en el travesaño, N+M (H1-1)'][0]), ('corte neto con 12.7', A['cor']['u'] * (h - 13.7) / (h - 12.7), top['corte del tubo, rotura neta en la ranura (J4-4)'][0]), ('G4', A['cor']['ub'], top['corte del tubo (G4)'][0])): print(n, round(a, 3), b_, 'ok' if ok(a, b_) else 'DIFIERE')
    for x in A['fat']: print(x['n'], x['cat'], round(x['Sr'], 1), round(x['F'], 1), round(x['u'], 2), x['pos'], x['cmx'], x['cmn'])
    print(A['pico'], ff, fat); (AQUI / 'resultados.json').write_text(json.dumps(A, indent=1, ensure_ascii=False, default=float))
    print({k: (round(A[k]['u'], 3), A[k].get('comb')) for k in ('fil', 'par', 'bar', 'lar', 'cor', 'fen', 'pfl')}, A['fil']['base'], A['pla']['ub'], A['rN'], A['cor']['tau'], A['lar']['fel'])
