"""AR1 · Pivote inferior del redler: cálculo paso a paso para la memoria. Cada valor se coteja con carro/horquilla_inferior.py y pivote-v18/pivote.py (assert).
Fuerzas: RISA V28 Pistón, barras rígidas RPD y RPI, extremo I, ×ν, una combinación por verificación (esfuerzos_v28.json). Uso: python3 calc.py -> resultados.json"""
import sys, json, math
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent; SCR = AQUI.parents[3]
sys.path.insert(0, str(SCR / 'carro')); sys.argv = ['x', 'V28']
import horquilla_inferior as H, fatiga_horquillas as FH
sys.path.insert(0, str(SCR / 'memorias/puente/lib')); sys.path.insert(0, str(AQUI.parents[6] / 'plugin/skills/memoria-calculo'))
import esquemas as Z
V, Q, P = H.V, H.Q, H.P
AC = {'F-24 e ≤ 16': (235., 360.), 'F-24 e > 16': (225., 360.), 'F-36 e ≤ 16': (355., 490.)}
D, TR, T1, TS, W1T = 40., 15.88, 12.7, 22.23, 3.2                          # perno, rama interior y EN2, EN1, suplemento, arandela
AB = math.pi * 20 ** 2 / 4; FNV, PRE, MU, HF = 469., 179., .30, 1.0
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}; NT = {'I': 1.4, 'II': 1.25, 'III': 1.1}   # ISO 5049-1 ν y tabla 13
r = {}; clave = 'III-5a d', 'RPI'; f = V.fuerza(*clave); X, Y, Zf = map(float, f); F = math.hypot(X, Zf)
r['f'] = dict(X=X, Y=Y, Z=Zf, F=F, ang=math.degrees(math.atan2(Zf, X))); ok = lambda a, k, t=.006: (H.top[k][0] - a < t and a - H.top[k][0] < t) or sys.exit(f'{k}: {a} contra {H.top[k][0]}')
# perno
L, a, b = H.L, H.a, H.b; ri, ro = F * b / L, F * a / L; M = F * a * b / L; ZP = D ** 3 / 6; W = math.pi * D ** 3 / 32; A = math.pi * D ** 2 / 4; Mp = .9 * 225 * min(ZP, 1.6 * W) / 1e3
s = M * 1e3 / W; tau = 4 * max(ri, ro) * 1e3 / (3 * A)
r['perno'] = dict(L=L, a=a, b=b, ri=ri, ro=ro, M=M, Z=ZP, W=W, A=A, Mp=Mp, uf=M / Mp, Rv=.75 * .563 * 360 * A / 1e3, uv=max(ri, ro) / (.75 * .563 * 360 * A / 1e3), s=s, tau=tau)
ok(M / Mp, 'perno F-24, flexión'); ok(r['perno']['uv'], 'perno F-24, corte')
# agujero del perno (D5, J7): EN1 y rama interior
def oreja(P_, t, be_real, a_, Fy, Fu, uti=1.):
    be = min(2 * t + 16, be_real / uti); asf = a_ + D / 2; q = dict(P=P_, t=t, be=be, bmax=2 * t + 16, breal=be_real, asf=asf, Rt=.75 * Fu * 2 * t * be / 1e3, Rs=.75 * .6 * Fu * 2 * t * asf / 1e3, Rb=.75 * 1.8 * Fy * t * D / 1e3)
    return q | dict(ut=P_ / q['Rt'], us=P_ / q['Rs'], ub=P_ / q['Rb'])
r['en1'] = oreja(F, T1, 29.5, 29.5, 235, 360, 1.33); ok(r['en1']['ut'], 'EN1 F-24, rotura a tracción en el agujero (D5-1)'); assert r['en1']['us'] <= H.top['EN1 F-24, rotura a corte del borde (D5-2)'][0]   # allá la distancia al borde va reducida por 1.33 (conservador); D5-2 usa la distancia real
r['rag'] = oreja(ri, TR, 19.5, 19.5, 355, 490); r['e2ag'] = oreja(ro, TR, 29.5, 29.5, 355, 490, 1.33)
bh, ph = Z.hertz(F * 1e3, T1, D, -(D + 1)); r['hertz'] = dict(b=bh, p=ph, l=T1)
# EN1 sobre el larguero, con el empuje lateral
cl = 'II-1a3 d', 'RPI'; g = V.fuerza(*cl); e = 60.; w = 40 + 20 + e * math.tan(math.pi / 6)
Mx, Mz_ = abs(g[1]) * e, abs(g[0]) * e; cx, cz = .9 * 235 * w * T1 ** 2 / 4 / 1e3, .9 * 235 * T1 * w ** 2 / 4 / 1e3; cn, cv = .9 * 235 * w * T1 / 1e3, .6 * 235 * w * T1 / 1e3; vv = math.hypot(g[0], g[1])
u = Mx / cx + Mz_ / cz + (abs(g[2]) / cn) ** 2 + (vv / cv) ** 4
r['base'] = dict(X=float(g[0]), Y=float(g[1]), Z=float(g[2]), e=e, w=w, Mx=float(Mx), Mz=float(Mz_), cx=cx, cz=cz, cn=cn, cv=cv, v=float(vv), u=float(u), sN=float(g[2] * 1e3 / (w * T1)), sL=float(Mx * 1e3 / (w * T1 ** 2 / 6)), sP=float(Mz_ * 1e3 / (T1 * w ** 2 / 6)), t=float(1.5 * vv * 1e3 / (w * T1)))
V.fijar(12.7, 15.88, 'F-24', D); pvt = {}
for c in filter(V.caso, V.D):
    for R in ('RPD', 'RPI'):
        for k, x in P.pv(*V.fuerza(c, R), 'III').items():
            if k.startswith(('EN1, flex', 'filetes', 'pared')) and x > pvt.get(k, (0,))[0]: pvt[k] = (float(x), c, R)
assert abs(pvt['EN1, flexión lateral sobre el larguero'][0] - u) < .003, (pvt, u)
r['pv'] = pvt
kf = 'filetes z6 de EN1 a la cara del larguero, con el empuje lateral'; h = V.fuerza(*pvt[kf][1:]); q1 = abs(h[1]) * (1 + e / 80) * 1e3 / (2 * w); q2 = math.hypot(h[0], h[1]) * 1e3 / (4 * w); q3 = 0
q2 = math.hypot(h[0], h[2]) * 1e3 / (4 * w); q = math.hypot(q1, q2); Rw = .75 * .6 * 482 * .707 * 6
r['fil'] = dict(comb=pvt[kf][1:], X=float(h[0]), Y=float(h[1]), Z=float(h[2]), q1=float(q1), q2=float(q2), q=float(q), Rw=Rw, u=float(q / Rw), Rb1=.75 * .6 * 360 * T1 / 2, u1=float(q / (.75 * .6 * 360 * T1 / 2)))
FUT, TT_ = P.B.FU_TUBO, 6.35 * P.B.K_T; r['fil'] |= dict(Rt=.75 * .6 * FUT * TT_, ut=float(q / (.75 * .6 * FUT * TT_)), FUT=FUT, tt=TT_)
r['fil']['ref'] = pvt[kf][0]
# rama interior
gi = np.array([f @ Q.TT, f @ Q.AA]) * ri / F; gt, gu = map(float, gi); r['gi'] = dict(T=gt, U=gu, R=ri)
sec = max(((P.interp((abs(gt) * u_ + abs(gu) * abs(tc)) * 1e3 / (.9 * 355 * TR * w_ ** 2 / 4), abs(gu) * 1e3 / (.9 * 355 * TR * w_), abs(gt) * 1e3 / (.6 * 355 * TR * w_), 0, 0), u_, w_, tc) for u_, w_, tc in H.SECR))
uu, u_, w_, tc = map(float, sec); r['cue'] = dict(u=uu, U=u_, w=w_, tc=tc, M=abs(gt) * u_ + abs(gu) * abs(tc), cM=.9 * 355 * TR * w_ ** 2 / 4 / 1e3, cN=.9 * 355 * TR * w_ / 1e3, cV=.6 * 355 * TR * w_ / 1e3)
ok(uu, 'rama interior F-36, flexión en el plano con axil y corte (sección más exigida)')
u0, B1 = 222., 140.; An = (B1 - 48) * TR; ts = np.array([30., 110.]); xs = np.arange(0, B1, .1) + .05; xs = xs[np.all([abs(xs - t) > 12 for t in ts], 0)]; Zn = float(abs(xs - np.median(xs)).sum() * .1 * TR); Mn = abs(gt * u0 + gu * 56.); Zfp = (B1 - 48) * TR ** 2 / 4; Mf = ri * TR / 2
In = TR * (B1 ** 3 / 12 - 2 * (24 ** 3 / 12 + 24 * 40 ** 2)); m1, m2, m3 = Mn * 1e3 / (.75 * 490 * Zn), Mf * 1e3 / (.75 * 490 * Zfp), (abs(gu) * 1e3 / (.75 * 490 * An)) ** 2
r['neta'] = dict(M=Mn, Mf=Mf, An=An, Zn=Zn, Zf=Zfp, I=In, m1=m1, m2=m2, m3=m3, u=m1 + m2 + m3, sM=Mn * 1e3 * 70 / In, sN=abs(gu) * 1e3 / An, sF=Mf * 1e3 / ((B1 - 48) * TR ** 2 / 6), tau=1.5 * abs(gt) * 1e3 / An, cMn=.75 * 490 * Zn / 1e3, cMf=.75 * 490 * Zfp / 1e3, cN=.75 * 490 * An / 1e3, uel=Mn * 1e3 / (.75 * 490 * In / 70) )
ok(m1 + m2 + m3, [k for k in H.top if 'primera fila' in k and 'F-36' in k][0])
kl = 192 / (TR / 12 ** .5); fe = math.pi ** 2 * 2e5 / kl ** 2; fcr = .658 ** (355 / fe) * 355; cx = [k for k in H.top if 'pandeo' in k][0]; c = H.top[cx][1], H.top[cx][2]; n = abs(float(V.fuerza(*c) @ Q.AA)) * b / L
r['pan'] = dict(kl=kl, fe=fe, fcr=fcr, N=n, R=.9 * fcr * TR * 80 / 1e3, u=n / (.9 * fcr * TR * 80 / 1e3), comb=c); ok(r['pan']['u'], cx)
# bulones de la horquilla
def horq(ff):
    gg = np.array([ff @ Q.TT, ff @ Q.AA]) * b / L; cb = H.B.mean(0); rr = H.B - cb; J = float((rr ** 2).sum()); Mt = float(-cb[0] * gg[1] + cb[1] * gg[0]); v = np.c_[gg[0] / 4 - Mt * rr[:, 1] / J, gg[1] / 4 + Mt * rr[:, 0] / J]; vm = np.linalg.norm(v, axis=1)
    ex = H.XE - H.XI; t = ex * (abs(gg[0]) * 40 / (4 * 40 ** 2) + abs(gg[1]) * 70 / (4 * 70 ** 2)); Rn = MU * 1.13 * PRE * (1 - t / (1.13 * PRE)); i = int(vm.argmax())
    return dict(gT=float(gg[0]), gU=float(gg[1]), cT=float(cb[0]), cU=float(cb[1]), J=J, M=Mt, v=v.round(3).tolist(), vm=vm.round(3).tolist(), i=i, V=float(vm[i]), ex=ex, t=float(t), Rn=float(Rn), u=float(vm[i] / Rn), exT=float(abs(gg[0]) * ex), exU=float(abs(gg[1]) * ex))
def redl(ff):
    # EN2 toma su parte del perno; los 4 M20 al redler reciben la fuerza entera del pivote
    T, v = Q.bulones(np.array(ff), H.XE - H.XL); T = np.maximum(T, 0); Rn = MU * 1.13 * PRE * (1 - T / (1.13 * PRE)); i = int((v / Rn).argmax()); F_t, F_a = float(ff @ Q.TT), float(ff @ Q.AA)
    return dict(FT=F_t, FA=F_a, V=float(v[i]), T=float(T[i]), Rn=float(Rn[i]), u=float(v[i] / Rn[i]), vm=v.round(3).tolist(), i=i, cT=118.8, cU=201.8, M=float(-118.8 * F_a + 201.8 * F_t), ex=H.XE - H.XL)
r['hq'] = horq(f); r['rd'] = redl(f); ok(r['hq']['u'], '4 M20 de la horquilla, deslizamiento'); ok(r['rd']['u'], '4 M20 al redler, deslizamiento')
r['desl'] = {}
for nm, fn in (('hq', horq), ('rd', redl)):
    for k in ('I', 'II', 'III', 'VU'):
        cs = [(fn(V.fuerza(c, R)), c, R) for c in filter(V.caso, V.D) for R in ('RPD', 'RPI') if (c.startswith('VU') if k == 'VU' else c.startswith(k + '-'))]; m = max(cs, key=lambda x: x[0]['u']); o = dict(u=m[0]['u'], V=m[0]['V'], comb=m[1], R=m[2])
        if k != 'VU': o['iso'] = MU * PRE / max(x[0]['V'] for x in cs) * NU[k]; o['req'] = NT[k]
        r['desl'][nm + k] = o
Rv = .75 * FNV * AB / 1e3; r['bul'] = dict(Rv=Rv, Rf=.85 * Rv, uh=r['hq']['V'] / Rv, uhf=r['hq']['V'] / (.85 * Rv), ur=r['rd']['V'] / Rv)
def ag(v, lc, t, Fu): x = .75 * min(1.2 * lc, 2.4 * 20) * t * Fu / 1e3; return dict(lc=lc, R=x, u=v / x, Rd=.75 * 1.2 * lc * t * Fu / 1e3, Ra=.75 * 2.4 * 20 * t * Fu / 1e3)
r['ag'] = dict(rama=ag(r['hq']['V'], 30 - 11, TR, 490), en2=ag(r['rd']['V'], 24., TR, 490), anc=ag(r['rd']['V'], 24., 15.87, 360))
# EN2: línea del primer bulón al redler, con la fuerza entera
q = Q.en2(np.array(f), TR, [], H.XE - H.XL, H.SEC2, 355.); q = {k: float(x) for k, x in q.items()}; n_ = np.radians(q['th']); nn = math.cos(n_) * Q.TT + math.sin(n_) * Q.AA; tg = -math.sin(n_) * Q.TT + math.cos(n_) * Q.AA
q |= dict(Ft=float(f @ tg), e=q['e'], T=float(abs((f @ tg) * q['e']))); fy = 355
q |= dict(u1=q['M'] * 1e3 / (.9 * fy * q['Z']), u2=q['Mp'] * 1e3 / (.9 * fy * q['Zp']), u3=(abs(q['Fn']) * 1e3 / (.9 * fy * q['A'])) ** 2, u4=(abs(q['Ft']) * 1e3 / (.6 * fy * q['A']) + q['T'] * 1e3 / (.9 * .6 * fy * q['b'] * TR ** 2 / 2)) ** 2); r['e2l'] = q; assert abs(q['u1'] + q['u2'] + q['u3'] + q['u4'] - q['u']) < 1e-3, q
ok(q['u'], 'EN2 F-36, línea del primer bulón al redler')
# fatiga
FH.rangos(); r['fat'] = {k: list(v) for k, v in FH.top.items()}; tf = V.fatiga(12.7, 15.88, 'F-36', D); r['fat1'] = {k: [float(v[0]), float(v[1]), v[2]] for k, v in tf.items() if k.startswith(('EN1', 'EN2, lín', 'bulones'))}
# detalle del filete de EN1: tensiones en caso I sin ν de la posición que gobierna
best = None
for R in ('RPD', 'RPI'):
    for qq in V.QS:
        S = [(c, V.fuerza(c, R) / 1.5) for c in V.D if c.startswith('I-') and c[-1] == qq]
        for sa in (1, -1):
            for sb in (1, -1):
                v = [(float(sa * x[1] * 60e3 / (w * T1 ** 2 / 6) + sb * x[0] * 60e3 / (T1 * w ** 2 / 6) + x[2] * 1e3 / (w * T1)), c, x) for c, x in S]; mx, mn = max(v, key=lambda z: z[0]), min(v, key=lambda z: z[0]); d = mx[0] - mn[0]
                if best is None or d > best[0]: best = (d, mx, mn, R, qq)
r['ff'] = dict(d=best[0], mx=best[1][0], cmx=best[1][1], fmx=list(map(float, best[1][2])), mn=best[2][0], cmn=best[2][1], fmn=list(map(float, best[2][2])), R=best[3], pos=best[4])
# tensión máxima del caso I sin ν contra 0.66 Fy (ap. 3, 3.1) y rama interior en la sección bruta de la primera fila (t. A-3.1, caso 2.1: junta de deslizamiento crítico)
wr = 140.; SI = [(c, R, V.fuerza(c, R) / 1.5) for c in V.D if c.startswith('I-') for R in ('RPD', 'RPI')]
def rg(f_):                                                              # las cuatro esquinas de la sección bruta: axil, flexión en el plano y flexión por la excentricidad t/2
    g = np.array([f_ @ Q.TT, f_ @ Q.AA]) * H.b / H.L; u0 = H.B[:, 1].min(); tc = (H.SUP[0] + H.SUP[2]) / 2
    ax = g[1] * 1e3 / (TR * wr); mp = (g[0] * u0 - g[1] * tc) * 1e3 * 6 / (TR * wr ** 2); mf = 3 * math.hypot(*g) * 1e3 / (wr * TR); return ax, mp, mf
def esq(f_): ax, mp, mf = rg(f_); return [ax + i * mp + j * mf for i in (1, -1) for j in (1, -1)]
bs = max(((max(z) - min(z), qq, R, k) for qq in V.QS for R in ('RPD', 'RPI') for k in range(4) for z in [[esq(x[2])[k] for x in SI if x[0][-1] == qq and x[1] == R]]), key=lambda x: x[0]); pk = max(SI, key=lambda x: max(map(abs, esq(x[2]))))
zz = [(esq(x[2])[bs[3]], x[0]) for x in SI if x[0][-1] == bs[1] and x[1] == bs[2]]
r['rb'] = dict(Sr=bs[0], pos=bs[1], R=bs[2], hi=max(zz)[0], chi=max(zz)[1], lo=min(zz)[0], clo=min(zz)[1], pk=max(map(abs, esq(pk[2]))), cpk=pk[0], Rpk=pk[1], comp=[float(abs(x)) for x in rg(pk[2])])
sb = lambda f_: abs(f_[1]) * 60e3 / (w * T1 ** 2 / 6) + abs(f_[0]) * 60e3 / (T1 * w ** 2 / 6) + abs(f_[2]) * 1e3 / (w * T1); Ff = lambda f_: math.hypot(f_[0], f_[2])
pb = max(SI, key=lambda x: sb(x[2])); pF = max(SI, key=lambda x: Ff(x[2])); r['pico'] = dict(base=sb(pb[2]), cb=pb[0], Rb=pb[1], fb=list(map(float, pb[2])), en1=Ff(pF[2]) * 1e3 / (2 * FH.BO * T1), perno=Ff(pF[2]) * a * b / L * 1e3 / W, ramah=Ff(pF[2]) * b / L * 1e3 / (2 * FH.BO * TR), cF=pF[0], RF=pF[1])
# propuesta B: seis M20 al redler (una fila más a 100 mm, hacia arriba en U), mismo procedimiento
hr = np.vstack([Q.H[:4], [[68.8, 351.8], [168.8, 351.8]]]); c6 = hr.mean(0); r6 = hr - c6; J6 = float((r6 ** 2).sum()); gt6, gu6 = float(f @ Q.TT), float(f @ Q.AA); m6 = -c6[0] * gu6 + c6[1] * gt6
v6 = np.hypot(gt6 / 6 - m6 * r6[:, 1] / J6, gu6 / 6 + m6 * r6[:, 0] / J6).max(); r['seis'] = dict(V=float(v6), u=float(v6 / r['rd']['Rn']), iso=float(MU * PRE / v6 * 1.2))
r['n'] = 1.2e6; r['posiciones'] = V.J['posiciones'] if 'posiciones' in V.J else {}
r['geo'] = dict(EN2C=[list(map(float, p)) for p in H.EN2C], RAMA=[list(map(float, p)) for p in H.RAMA.exterior.coords[:-1]], SUP=list(H.SUP), B=H.B.tolist(), HR=Q.H[:4].tolist())
o = AQUI / 'resultados.json'; o.write_text(json.dumps(r, indent=1, ensure_ascii=False, default=float))
if __name__ == '__main__':
    for k in ('perno', 'en1', 'base', 'fil', 'cue', 'neta', 'pan', 'hq', 'rd', 'desl', 'bul', 'ag', 'e2l', 'ff', 'fat1', 'rb', 'pico', 'hertz', 'posiciones'): print(k, {a_: (round(b_, 3) if isinstance(b_, float) else b_) for a_, b_ in r[k].items()})
