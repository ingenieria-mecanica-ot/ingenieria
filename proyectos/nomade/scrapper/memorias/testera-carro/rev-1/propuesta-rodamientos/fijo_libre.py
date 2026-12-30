import sys,re; sys.path.insert(0,'.')
# compara fijo-libre con los dos rodamientos sujetos, cambiando solo el reparto de calculo.py; uso: libre | libre <corrimiento al apretar, mm> | dos
p=str(__import__('pathlib').Path(__file__).resolve().parents[1]/'calculo.py')
s=open(p,encoding='utf-8').read()
if sys.argv[1]=='libre':
    s=s.replace("r = fax(m - e / 2, F2, cl) + fax(m + e / 2, F1, cl) + ks * (m - u0) - H","r = fax(m, F1, cl) + ks * (m - u0) - H").replace("return ks * (m - u0) / 1e3, fax(m - e / 2, F2, cl) / 1e3, fax(m + e / 2, F1, cl) / 1e3","return ks * (m - u0) / 1e3, 0., fax(m, F1, cl) / 1e3")
    if len(sys.argv)>2 and sys.argv[2][0] in '.0': s=s.replace("U_AR = max(","U_AR = "+sys.argv[2]+" + 0 * max(")
    s=re.sub(r"\bassert ([^;\n#]*)",lambda m:"_=("+m[1].rstrip()+")  ",s)
MODO = next((q for q in sys.argv[2:] if q == 'eje' or q[:3] == 'roz'), None)
if MODO:                                                            # empuje sin contar dos veces la oblicuidad, con el eje entero en una pestaña, en todas las combinaciones; roz: la otra rueda retiene por rozamiento 0.25 N
    import pathlib; _rt = pathlib.Path.read_text
    def _lee(self, *a, **k):
        x = _rt(self, *a, **k)
        if self.name == 'numeros.py' and self.parent.name == 'rev-0':
            q = "N, H, mot, Lo = e[m][0], abs(e[m][2]) + hg, m in MOT, abs(e[m][1])"; assert x.count(q) == 1
            x = x.replace(q, "N, H, mot, Lo = e[m][0], _hl(d[p]['E'], lc, m) * nu(lc), m in MOT, abs(e[m][1])").replace("F = []\n", "F = []\nfrom empuje_ii2 import lateral\n_hl = lambda E, l, m: lateral(E, l, m, nu(l), %r)\n" % (0. if MODO == 'eje' else float(MODO[3:] or .25)), 1)
        return x
    pathlib.Path.read_text = _lee; sys.path.insert(0, str(pathlib.Path(__file__).parent))
    s=re.sub(r"\bassert ([^;\n#]*)",lambda m:"_=("+m[1].rstrip()+")  ",s)
if 'estados' in sys.argv:                                          # fatiga del soporte y de los M12 por estados que conviven: traslación (par ±TN) y carro frenado (par del freno), con el signo del empuje de RISA
    def cam(a, b):
        global s
        assert s.count(a) == 1, a; s = s.replace(a, b)
    cam("HSR = {m: _hs(m) for m in sorted({z['m'] for z in _mI})}", """def _ext(m, tr):
    o = []; OT = {'M508': 'M509', 'M511': 'M510'}
    for z in _mI:
        if z['m'] == m and (not tr or z['lc'] in (14, 15)):
            E_ = n.d[z['p']]['E']; q = E_[m][str(z['lc'])]['I'][2] / 1.5; t_ = q + E_[OT[m]][str(z['lc'])]['I'][2] / 1.5; t_ = float(np.sign(t_)) * max(abs(t_) - MUF * max(E_[OT[m]][str(z['lc'])]['I'][0], 0.) / 1.5, 0.); w_ = z['H'] / 1.5 - max(abs(q), abs(t_)); assert w_ > -1e-9; o += [q - w_, q + w_, t_ - w_, t_ + w_]
    return min(o), max(o)
_ms = sorted({z['m'] for z in _mI}); HSR = {m: _ext(m, False) for m in _ms}; HST = {m: _ext(m, True) for m in _ms}; TFR = max(100 * abs(sum(n.d[z['p']]['E'][r][str(z['lc'])]['I'][1] for r in ('M508', 'M509', 'M510', 'M511'))) / 1.5 for z in _mI if z['lc'] not in (14, 15)); print('extremos', HSR, HST, 'par del freno', TFR, 'TN', TN)""")
    cam("print('caso I, empuje con signo", "FRT = {k: max(abs(np.subtract(*(rueda(_zm, k, 1, i_, cl, er, u0, h)[0] for h in HST[m]))) for m in HST for i_ in (None, 0, 1) for cl in (.06, .12) for er in (-E_ARM, 0., E_ARM) for u0 in (-U_AR, U_AR)) for k in KK}; print('FR', FR, 'FRT', FRT)\nprint('caso I, empuje con signo")
    cam("for k_, m in (('R', 2.), ('H', 1.))", "for k_, m in (('R', 2.), ('R', 1 + TFR / TN), ('H', 1.))"); cam("(FR if m == 2 else FZ1)", "(FRT if m == 2 else FR if m > 1 else FZ1)")
    cam("print('caso I, empuje con signo por rueda'", "_z1 = [z for z in n.C12 if z['nu'] == 1.5]; print('M12 cat G, caso I con su parte', max(_v12(z['R'] / 1.5, a) + a / 6 for z in _top([z for z in _z1 if z['mot']], _q12, 4) + _top([z for z in _z1 if not z['mot']], _q12, 4) for k in (KK if z['mot'] else (1.,)) for a in [max(reparte(z, k)[3:])]) * 1e3 / AT12 / FSG(NC))\nprint('caso I, empuje con signo por rueda'")
if '8M12' in sys.argv:                                             # 8 M12 a 15 N·m en lugar de los 6 M12 a 20 de los alojamientos, en el mismo círculo, girados 22.5°
    for a_, b_, k_ in (('/ (3 * .093)', '/ (4 * .093)', 1), ("z['H'] / 6)", "z['H'] / 8)", 1), ("G12['H'] / 6 ", "G12['H'] / 8 ", 1), ("z['nu'] / 6;", "z['nu'] / 8;", 1), ('T12 = 20.', 'T12 = 15.', 1), ('6 * FI12', '8 * FI12', 1), ('6 * 6 * F12', '6 * 8 * F12', 1), ('4 * 6 * F12', '4 * 8 * F12', 1)):
        assert s.count(a_) == k_, (a_, s.count(a_)); s = s.replace(a_, b_)
    s = s.replace('a + a / 6', 'a + a / 8').replace('+ a / 6', '+ a / 8')
g={'__file__':p,'MUF':0. if MODO in (None,'eje') else float(MODO[3:] or .25),'__name__':'calculo'}
exec(compile(s,p,'exec'),g)
print('UAR',g['U_AR'],'FZ',g['FZ'],g['FZ1'])
for r in g['R']:
    if True: print('%-100s %.2f %.2f %.2f'%(r[1][:100],r[2],r[3],r[5]))
