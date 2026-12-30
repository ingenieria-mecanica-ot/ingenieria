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
g={'__file__':p,'__name__':'calculo'}
exec(compile(s,p,'exec'),g)
print('UAR',g['U_AR'],'FZ',g['FZ'],g['FZ1'])
for r in g['R']:
    if True: print('%-100s %.2f %.2f %.2f'%(r[1][:100],r[2],r[3],r[5]))
