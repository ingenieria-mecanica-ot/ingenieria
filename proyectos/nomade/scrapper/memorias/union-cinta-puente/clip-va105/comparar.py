"""Elección del clip (25 dic) sobre el STEP UCP-M del 24/12. A VERIFICAR.
Esfuerzos RISA por combinación (COMB de rev-6/grapa.py). x: eje del poste -> punta del ala; mm, N, MPa.
(d) = leído a escala del dibujo de la ficha: SUPUESTO a confirmar con la muestra."""
import json, os, pathlib, sys, numpy as np
AQ = pathlib.Path(__file__).resolve().parent; R6 = AQ.parent/'rev-6'
os.chdir(R6); sys.path.insert(0, str(R6))
src = (R6/'grapa.py').read_text(encoding='utf-8'); g = {'__file__': str(R6/'grapa.py'), '__name__': 'x'}
exec(src[:src.index('\nC = []')], g)
COMB, nu, t = g['COMB'], g['nu'], g['TAS']
CV = json.loads((g['DAT']/'curvas_iso5049_t20_t21.json').read_text(encoding='utf-8')); sD = float(np.interp(0, CV['kappa'], CV['C_t_K4']))
XT, XP, XE, HOLE, h, BP = 35.5, 40.0, 100.0, (59.0, 81.0), 14.0, 80.0   # agujero Ø22 en x = 70 (STEP 24/12)
f_ala = lambda x: 6.35 + 10 + .08*(5.5 - x)
# separación al ala, fondo y largo de base, garganta, ancho mínimo desde la punta, precio, [(goma, bajo tapa (d))], pisada de goma (d), punta de tapa (d)
K = {'VA 105': dict(e=7, a=45, b=71, g=4, L=59, eur=14.49, N=[(9, 27.7), (13, 27.7), (19, 27.7), (22, 27.7)], r=(8.3, 21.2), tip=24.2, lados=26),
     'VA K16': dict(e=7, a=36, b=110, g=5, L=61, eur=14.49, N=[(10, 26.8), (14, 26.8), (18, 26.8), (12, 32.8), (16, 32.8), (23, 32.8)], r=(11, 23), tip=27.5, lados=20),
     'VA 205': dict(e=8, a=40, b=143, g=4, L=55, eur=22.89, N=[], r=None, tip=30, lados=25)}
out = {}
for n, k in K.items():
    xf, xb = XT + k['e'], XT + k['e'] + k['a']; Ls = k['lados']; xn = XT - k['tip']
    Lw = k['b'] + 2*Ls; xc = (k['b']*xb + 2*Ls*(xb - Ls/2))/Lw
    I = k['b']*(xb - xc)**2 + 2*(Ls**3/12 + Ls*(xb - Ls/2 - xc)**2); c = max(xb - xc, xc - xb + Ls)
    fw = lambda q: float(np.hypot(q[4]/Lw + (q[4]*(xc - xn) + q[5]*h)*c/I, q[5]/Lw))
    M = lambda q: q[4]*(XP - xn) + q[5]*(h + t/2)
    F = max((q for q in COMB if q[0].startswith('V2') and q[3] == 'I'), key=M)
    Mu, Mf = max(map(M, COMB)), M(F)/1.5
    W0 = BP*t**2/6                                             # asiento solo, ancho del poste (80)
    A1, A2, hn = BP*t, 6.35*50, 50.0                           # con nervio 6,35 x 50 bajo el asiento
    y = (A1*t/2 + A2*(t + hn/2))/(A1 + A2); I2 = BP*t**3/12 + A1*(y - t/2)**2 + 6.35*hn**3/12 + A2*(t + hn/2 - y)**2
    out[n] = dict(ancho_libre=XE - XT, ancho=k['L'], entra=k['L'] <= XE - XT, tapa_agujero=xf <= HOLE[0] and xb >= HOLE[1],
        base=(xf, xb), goma={f'{N}': round(np.mean([f_ala(XT - r) for r in k['r']]) - (u - N), 1) for N, u in k['N']} if k['r'] else 'sin dato en ficha',
        U_cordon=round(max(map(fw, COMB))/(.75*.6*480*k['g']), 2), U_asiento_est=round(Mu/(.9*235*BP*t**2/4), 2),
        U_fat_sin_nervio=round(Mf/W0/sD, 2), U_fat_asiento_12_7=round(Mf/(BP*12.7**2/6)/sD, 2), U_fat_con_nervio=round(Mf*max(y, t + hn - y)/I2/sD, 2), eur_20=round(20*k['eur'], 2), eur_22=round(22*k['eur'], 2))
Fg = max((q for q in COMB if q[0].startswith('V2') and q[3] == 'I'), key=lambda q: q[4]*20 + q[5]*(h + t/2))
out['grapa actual'] = dict(U_fat_sin_nervio=round((Fg[4]*20 + Fg[5]*(h + t/2))/1.5/(BP*t**2/6)/sD, 2))
(AQ/'comparar.json').write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
for k, v in out.items(): print(k, v)
